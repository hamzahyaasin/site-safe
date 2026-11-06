from django.conf import settings
from django.db import models
from django.utils import timezone


class ZoneQuerySet(models.QuerySet):
    def for_camera(self, camera_id):
        """Zones that list the given camera_id as one of their assigned cameras."""
        if not camera_id:
            return self.none()
        from django.db import connections

        if connections[self.db].features.supports_json_field_contains:
            return self.filter(camera_ids__contains=[camera_id])
        # SQLite (used by the test settings) has no JSON containment lookup.
        ids = [pk for pk, cams in self.values_list("pk", "camera_ids") if camera_id in (cams or [])]
        return self.filter(pk__in=ids)


class Zone(models.Model):
    class RiskLevel(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        RESTRICTED = "RESTRICTED", "Restricted"

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    risk_level = models.CharField(
        max_length=16,
        choices=RiskLevel.choices,
        default=RiskLevel.MEDIUM,
    )
    boundaries = models.JSONField(
        default=list,
        help_text="List of {lat, lng} polygon vertices",
    )
    camera_ids = models.JSONField(
        default=list,
        blank=True,
        help_text="Identifiers of cameras assigned to monitor this zone",
    )
    max_occupancy = models.IntegerField(default=0, help_text="0 = unlimited")
    camera_views_overlap = models.BooleanField(
        default=True,
        help_text=(
            "Whether this zone's cameras can see the same people. If they can, the zone's head count is "
            "the largest single-camera count (never double-counts); if not, the counts are added."
        ),
    )
    # Over-capacity state with hysteresis (workers.location.check_capacity):
    # alert once the zone has been over its limit for ZONE_CAPACITY_CONFIRM_SECONDS,
    # re-arm once it has been back within it for ZONE_CAPACITY_CLEAR_SECONDS.
    over_capacity_since = models.DateTimeField(
        null=True, blank=True, help_text="Start of the current over-capacity period"
    )
    capacity_alerted_at = models.DateTimeField(
        null=True, blank=True, help_text="When the current over-capacity period raised its alert"
    )
    within_capacity_since = models.DateTimeField(
        null=True, blank=True, help_text="When an alerted zone came back within its limit"
    )
    hot_work_allowed = models.BooleanField(
        default=False,
        help_text=(
            "Zone tagged for hot work (welding, cutting, grinding): a standing permission, so fire/smoke here "
            "is treated like fire under a hot-work permit unless the fire is growing"
        ),
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ZoneQuerySet.as_manager()

    def __str__(self):
        return f"{self.name} ({self.risk_level})"


class Camera(models.Model):
    """What each camera last reported about its view, and where it is on the
    site map. Rows are created on the first report or when an Admin places
    the camera; zone assignment stays in Zone.camera_ids."""

    camera_id = models.CharField(max_length=64, unique=True)
    people_count = models.PositiveIntegerField(default=0, help_text="People in view at counted_at")
    counted_at = models.DateTimeField(null=True, blank=True)
    # Placement on the site map; a camera without a position is not drawn.
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    heading = models.PositiveSmallIntegerField(default=0, help_text="Direction it faces, degrees clockwise from north")
    field_of_view = models.PositiveSmallIntegerField(default=70, help_text="Horizontal view angle, degrees")
    view_range_m = models.PositiveSmallIntegerField(default=30, help_text="How far it usefully sees, metres")

    @property
    def is_placed(self):
        return self.latitude is not None and self.longitude is not None

    def __str__(self):
        return self.camera_id


class CameraArea(models.Model):
    """A danger area drawn on one camera's picture, such as a crane's swing radius.

    ``polygon`` holds [x, y] vertices as fractions of the image width and
    height (0-1), so it does not depend on the camera's resolution. The
    camera raises a DANGER_AREA alert when a person's feet are inside an
    active area (ai-module/danger_areas.py).
    """

    class Severity(models.TextChoices):
        CRITICAL = "CRITICAL", "Critical"
        HIGH = "HIGH", "High"
        MEDIUM = "MEDIUM", "Medium"

    camera_id = models.CharField(max_length=64, db_index=True)
    name = models.CharField(max_length=60)
    polygon = models.JSONField(help_text="[[x, y], ...] as fractions (0-1) of the image width and height")
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.HIGH)
    is_active = models.BooleanField(default=True, help_text="Switch off while the hazard is not present")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["camera_id", "name"]
        constraints = [models.UniqueConstraint(fields=["camera_id", "name"], name="unique_area_name_per_camera")]

    def __str__(self):
        return f"{self.camera_id}: {self.name}"


class HotWorkPermitQuerySet(models.QuerySet):
    def active_at(self, when=None):
        when = when or timezone.now()
        return self.filter(revoked_at__isnull=True, starts_at__lte=when, ends_at__gt=when)


class HotWorkPermit(models.Model):
    """Authorises welding, cutting or other flame work in one zone for a time window.

    Fire or smoke seen in that zone during the window is still recorded and
    shown, but at LOW severity, linked to the permit and not pushed or
    e-mailed; outside a permit it is a critical alert, and so is a growing
    fire (alerts/fire_policy.py). A permit never hides fire.
    """

    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name="hot_work_permits")
    description = models.CharField(max_length=200)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    objects = HotWorkPermitQuerySet.as_manager()

    class Meta:
        ordering = ["-starts_at"]

    def __str__(self):
        return f"{self.zone.name}: {self.description} ({self.starts_at:%d %b %H:%M}–{self.ends_at:%H:%M})"

    @property
    def is_active(self):
        now = timezone.now()
        return self.revoked_at is None and self.starts_at <= now < self.ends_at


class GasMonitor(models.Model):
    """A fixed gas monitor installed in a zone: an ESP32 with an MQ-2 sensor.

    Gas is a hazard of the place, not of a worker, so a monitor belongs to a
    zone and its GAS alerts name that zone. It reports its reading over
    Wi-Fi with a GAS_MONITOR device token (sitemap/gas.py).
    """

    monitor_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100, blank=True, default="", help_text="Where it is, e.g. 'Basement pump room'")
    zone = models.ForeignKey(
        Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="gas_monitors",
        help_text="Zone it is installed in; its GAS alerts name this zone",
    )
    # Placement on the site map; a monitor without a position is listed but not drawn.
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    gas_ppm = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Gas level as last reported (MQ-2, LPG-equivalent ppm estimated by the monitor); null if none",
    )
    # One GAS alert per exposure: set when it is raised, cleared once the
    # level has stayed below the limit for GAS_CLEAR_SECONDS.
    gas_alerted_at = models.DateTimeField(null=True, blank=True)
    gas_below_since = models.DateTimeField(null=True, blank=True)
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["monitor_id"]

    def __str__(self):
        return self.monitor_id
