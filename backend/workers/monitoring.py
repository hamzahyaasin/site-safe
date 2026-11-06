"""Monitoring windows: when routine camera alerts are recorded.

Admins define shifts (``workers.models.Shift``), the hours a zone or the
whole site is staffed. Once at least one active shift exists, a *routine*
compliance alert from a camera (a PPE violation, a person near a vehicle,
or an inactive person) is recorded only while a shift covers the alert's
zone: a shift for that zone, or a whole-site shift. Outside every shift no
one is meant to be working there, so these are not stored; the camera is
answered 202 like an event suppressed by a disabled rule, which clears it
from the camera's outbox.

Safety-critical alerts are always recorded, whatever the shifts: SOS,
fire, smoke, gas, falls, zone breaches and danger-area entries. Someone in
a restricted zone at night matters most when no one is meant to be there.

With no active shift defined, every alert is recorded, as before shifts
existed.

The alert's zone is the one its rule is resolved for
(``alerts.rules.zone_for_alert``: the camera's zone, else the identified
worker's assigned zone); an alert with no zone is covered only by
whole-site shifts. Camera events carry no time of their own and an alert
is dated when it is stored, so the window is judged at that time.
"""

from django.db.models import Q
from django.utils import timezone

from alerts.models import AlertType

from .models import Shift

# Recorded only inside a shift once shifts exist; every other type always is.
ROUTINE_TYPES = frozenset({AlertType.PPE_VIOLATION, AlertType.VEHICLE_PROXIMITY, AlertType.INACTIVITY})


def is_monitored(alert_type, zone, when=None) -> bool:
    """Whether an ``alert_type`` alert in ``zone`` (or None) is recorded at ``when``."""
    if alert_type not in ROUTINE_TYPES:
        return True
    shifts = Shift.objects.filter(is_active=True)
    if not shifts.exists():
        return True
    when = when or timezone.now()
    scope = Q(zone__isnull=True) | Q(zone=zone) if zone is not None else Q(zone__isnull=True)
    return any(shift.covers(when) for shift in shifts.filter(scope))


def is_alert_monitored(alert, when=None) -> bool:
    """``is_monitored`` for an unsaved alert, in the zone its rule applies to."""
    from alerts.rules import zone_for_alert

    return is_monitored(alert.alert_type, zone_for_alert(alert), when)
