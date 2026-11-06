import secrets

from django.db import models
from django.utils import timezone

# Printed on worker QR badges as "SSW1:<code>". The code is random and
# carries no personal data; reissuing a badge replaces it, which revokes
# the old printout.
BADGE_PREFIX = "SSW1:"


def new_badge_code():
    return secrets.token_urlsafe(9)


class Worker(models.Model):
    """A site worker. Their vest, if any, is ``smart_vest`` (SmartVest.worker),
    the single source of truth for which vest a worker wears; ``zone`` is the
    zone they are assigned to work in, not where they currently are."""

    name = models.CharField(max_length=100)
    zone = models.ForeignKey(
        "sitemap.Zone",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="workers",
    )
    role = models.CharField(max_length=50, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    badge_code = models.CharField(
        max_length=32,
        unique=True,
        default=new_badge_code,
        help_text="Random identifier encoded in the worker's QR badge",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last time a vest report or QR sighting placed this worker on site",
    )
    last_seen_source = models.CharField(max_length=80, blank=True, default="")
    # Last known location: the zone a camera badge sighting or vest GPS last
    # placed the worker in (None: outside every zone, or a camera with no zone).
    location_zone = models.ForeignKey(
        "sitemap.Zone",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    location_at = models.DateTimeField(null=True, blank=True)
    location_source = models.CharField(
        max_length=8,
        blank=True,
        default="",
        choices=[("camera", "Camera"), ("vest", "Vest GPS")],
    )
    location_device = models.CharField(max_length=64, blank=True, default="", help_text="Camera id or vest id")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def badge_payload(self):
        return f"{BADGE_PREFIX}{self.badge_code}"

    def reissue_badge(self):
        self.badge_code = new_badge_code()
        self.save(update_fields=["badge_code"])

    @classmethod
    def from_badge(cls, value):
        """Active worker for a badge code or full ``SSW1:`` payload, else None."""
        if not value:
            return None
        code = value[len(BADGE_PREFIX):] if value.startswith(BADGE_PREFIX) else value
        return cls.objects.filter(badge_code=code, is_active=True).first()

    @property
    def vest_id(self):
        vest = getattr(self, "smart_vest", None)
        return vest.vest_id if vest else None


class SmartVest(models.Model):
    vest_id = models.CharField(max_length=50, unique=True, db_index=True)
    worker = models.OneToOneField(
        "Worker",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="smart_vest",
    )
    firmware_version = models.CharField(max_length=20, blank=True, default="")
    battery_level = models.IntegerField(
        null=True,
        blank=True,
        help_text="0-100 percent as last reported; null until the vest reports it",
    )
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    sos_active = models.BooleanField(default=False)
    sos_presses = models.PositiveIntegerField(
        default=0,
        help_text="SOS presses the vest has counted since it started; a change while SOS is active is a new press",
    )
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(null=True, blank=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]

    def __str__(self):
        return self.vest_id


class ActivityLog(models.Model):
    class Action(models.TextChoices):
        CHECK_IN = "CHECK_IN", "Check In"
        CHECK_OUT = "CHECK_OUT", "Check Out"
        IDLE_START = "IDLE_START", "Idle Start"
        IDLE_END = "IDLE_END", "Idle End"
        ZONE_ENTER = "ZONE_ENTER", "Zone Enter"
        ZONE_EXIT = "ZONE_EXIT", "Zone Exit"

    worker = models.ForeignKey(
        "Worker",
        on_delete=models.CASCADE,
        related_name="activity_logs",
    )
    action = models.CharField(max_length=32, choices=Action.choices)
    zone = models.ForeignKey(
        "sitemap.Zone",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    # When it happened, not when it was stored: camera events can arrive late
    # through the outbox, and check-outs are dated to the last sighting.
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    metadata = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["-timestamp", "-id"]

    def __str__(self):
        return f"{self.worker} — {self.action} @ {self.timestamp}"


class Shift(models.Model):
    """A recurring work shift: the hours a zone (or the whole site) is staffed.

    Times are wall-clock times in the site's time zone (``TIME_ZONE``). A
    shift whose end is not after its start crosses midnight and ends the
    next day; ``days_of_week`` are the days it *starts* on (0 = Monday).

    Shifts decide when routine camera alerts are recorded
    (workers.monitoring) and which absences from site count as breaks
    (workers.timeline). A shift with no zone covers the whole site.
    """

    DEFAULT_BREAK_MINUTES = 15

    name = models.CharField(max_length=60)
    days_of_week = models.JSONField(default=list, help_text="Days the shift starts on, 0 = Monday … 6 = Sunday")
    start_time = models.TimeField()
    end_time = models.TimeField(help_text="Not after start_time: the shift ends the next day")
    zone = models.ForeignKey(
        "sitemap.Zone",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="shifts",
        help_text="Zone the shift staffs; empty for the whole site",
    )
    break_threshold_minutes = models.PositiveSmallIntegerField(
        default=DEFAULT_BREAK_MINUTES,
        help_text="Idle time, or time away from site between sessions, that counts as a break",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_time", "name"]

    def __str__(self):
        return f"{self.name} ({self.start_time:%H:%M}–{self.end_time:%H:%M})"

    @property
    def crosses_midnight(self):
        return self.end_time <= self.start_time

    @property
    def duration_minutes(self):
        start = self.start_time.hour * 60 + self.start_time.minute
        end = self.end_time.hour * 60 + self.end_time.minute
        return (end - start) % (24 * 60) or 24 * 60

    def occurrences(self, start, end):
        """``(day, begin, finish)`` for each run of this shift overlapping [start, end).

        ``day`` is the site-local date the run starts on; ``begin`` and
        ``finish`` are UTC, so they compare correctly across DST changes.
        """
        from datetime import datetime, timedelta, timezone as dt_tz

        tz = timezone.get_default_timezone()
        days = set(self.days_of_week or [])
        day = start.astimezone(tz).date() - timedelta(days=1)  # a run from the evening before
        last = end.astimezone(tz).date()
        out = []
        while day <= last:
            if day.weekday() in days:
                begin = datetime.combine(day, self.start_time, tzinfo=tz).astimezone(dt_tz.utc)
                ends_on = day + timedelta(days=1) if self.crosses_midnight else day
                finish = datetime.combine(ends_on, self.end_time, tzinfo=tz).astimezone(dt_tz.utc)
                if begin < end and finish > start:
                    out.append((day, begin, finish))
            day += timedelta(days=1)
        return out

    def covers(self, when):
        """Whether a run of this shift is under way at ``when``."""
        from datetime import timedelta

        return any(begin <= when < finish for _, begin, finish in self.occurrences(when, when + timedelta(seconds=1)))
