"""Shift summaries: what each run of each shift recorded.

One row per run of an active shift that starts on a site-local day in the
requested range and has begun. A run covers the workers it applies to: all
workers for a whole-site shift, else those assigned to the shift's zone.
For each it gives the workers with attendance evidence during the run,
their time on site, idle and break minutes, and the alerts raised during
it by type.

Worker figures come from ``timeline.window_activity`` clipped to the run,
the same computation as the daily timelines, so a run that lies within
one day never shows more than that day's timelines. Alerts exclude
simulated ones, and count under a zone shift when they happened in its
zone, with the same attribution as the safety-performance report: the
alert's own zone (a gas monitor), else its camera's zone, else the zone
containing its GPS position, else the identified worker's assigned zone.
Workers are matched to zones by their current assignment.
"""

from django.utils import timezone

from alerts.models import Alert, AlertSource, AlertType

from .models import Worker
from .timeline import active_shifts, day_bounds, fetch_logs, minutes, window_activity


def _runs(shifts, first, last, now, tz):
    start, end = day_bounds(first, tz)[0], day_bounds(last, tz)[1]
    return sorted(
        (
            (shift, day, begin, finish)
            for shift in shifts
            for day, begin, finish in shift.occurrences(start, end)
            if first <= day <= last and begin <= now
        ),
        key=lambda r: (r[2], r[0].name, r[0].pk),
    )


def _alert_zones(alerts):
    """{alert_id: zone_id or None}, attributed as the safety-performance report does."""
    from sitemap.geofence import zone_at
    from sitemap.models import Zone

    zones = list(Zone.objects.order_by("pk"))
    camera_zone = {}
    for zone in zones:
        for camera_id in zone.camera_ids or []:
            camera_zone.setdefault(camera_id, zone.pk)  # Zone.objects.for_camera(...).first()
    active = [z for z in zones if z.is_active]
    out = {}
    for alert in alerts:
        zone_id = alert.zone_id or camera_zone.get(alert.camera_id)
        loc = alert.location if isinstance(alert.location, dict) else None
        if zone_id is None and loc and loc.get("lat") is not None and loc.get("lng") is not None:
            found = zone_at(active, loc["lat"], loc["lng"])
            zone_id = found.pk if found else None
        if zone_id is None and alert.worker_id:
            zone_id = alert.worker.zone_id
        out[alert.pk] = zone_id
    return out


def shift_summary(first, last, now=None):
    """Rows for runs of active shifts starting on site-local days ``first`` to ``last``."""
    now = now or timezone.now()
    tz = timezone.get_default_timezone()
    shifts = active_shifts()
    runs = _runs(shifts, first, last, now, tz)
    if not runs:
        return []
    lo, hi = min(r[2] for r in runs), max(r[3] for r in runs)
    logs = fetch_logs(lo, hi)
    workers = list(Worker.objects.filter(pk__in=list(logs)).order_by("name", "pk"))
    alerts = list(
        Alert.objects.filter(timestamp__gte=lo, timestamp__lt=min(hi, now))
        .exclude(source=AlertSource.SIMULATED)
        .select_related("worker")
    )
    alert_zone = _alert_zones(alerts)

    rows = []
    for shift, day, begin, finish in runs:
        in_scope = [w for w in workers if shift.zone_id is None or w.zone_id == shift.zone_id]
        people = []
        for worker in in_scope:
            w = window_activity(worker, logs[worker.pk], begin, finish, now, shifts)
            if not w["sessions"]:
                continue
            people.append(
                {
                    "worker": worker.pk,
                    "worker_name": worker.name,
                    "attended_minutes": minutes(w["sessions"]),
                    "idle_minutes": minutes(w["idle"]),
                    "break_minutes": minutes(w["breaks"]),
                    "breaks": len(w["breaks"]),
                }
            )
        during = [
            a
            for a in alerts
            if begin <= a.timestamp < finish and (shift.zone_id is None or alert_zone[a.pk] == shift.zone_id)
        ]
        by_type = {t.value: 0 for t in AlertType}
        for alert in during:
            by_type[alert.alert_type] = by_type.get(alert.alert_type, 0) + 1
        rows.append(
            {
                "shift": shift.pk,
                "shift_name": shift.name,
                "zone": shift.zone_id,
                "zone_name": shift.zone.name if shift.zone_id else None,
                "date": day.isoformat(),
                "start": begin.isoformat(),
                "end": finish.isoformat(),
                "in_progress": finish > now,
                "break_threshold_minutes": shift.break_threshold_minutes,
                "workers_present": len(people),
                "attended_minutes": round(sum(p["attended_minutes"] for p in people), 1),
                "idle_minutes": round(sum(p["idle_minutes"] for p in people), 1),
                "break_minutes": round(sum(p["break_minutes"] for p in people), 1),
                "alerts_total": len(during),
                "alerts_by_type": by_type,
                "workers": people,
            }
        )
    return rows
