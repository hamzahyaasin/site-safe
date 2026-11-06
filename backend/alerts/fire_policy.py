"""Hot-work policy for fire and smoke alerts.

The server, not the camera, decides severity, from the camera's zone, any
hot-work cover there and whether the camera saw the fire growing:

* No hot-work cover: FIRE is CRITICAL, SMOKE is HIGH, notified per the rules.
* Hot-work cover — an active hot-work permit for the camera's zone, or the
  zone's standing ``hot_work_allowed`` tag: FIRE and SMOKE are LOW and
  ``hot_work_covered``, so they are stored, broadcast live and (for a permit)
  linked to it, but not pushed or e-mailed (see notify.py). Supervisors still
  see flame work happening under the permit on the dashboard.
* A growing fire (the camera measured its flame area rising by more than 50%
  across its growth window) is not welding: it is CRITICAL and notified
  whatever the cover, and still linked to the permit for audit. A fire first
  reported as covered and then seen growing arrives as a new event, so it is
  a new CRITICAL alert that names the covered alert it escalates.
* An unzoned camera, or a deactivated zone's tag, never covers.

Fire is never suppressed: FIRE alerts cannot be disabled (see rules.py), and
hot-work cover only lowers severity and silences notification.
"""

from django.utils import timezone

from .models import Alert, AlertType, Severity

FIRE_TYPES = frozenset({AlertType.FIRE, AlertType.SMOKE})

UNPERMITTED = {AlertType.FIRE: Severity.CRITICAL, AlertType.SMOKE: Severity.HIGH}
PERMITTED = {AlertType.FIRE: Severity.LOW, AlertType.SMOKE: Severity.LOW}


def apply(alert, zone, when=None, growing=False, growth_ratio=None):
    """Set severity, description, permit and cover on an unsaved FIRE/SMOKE alert.

    ``growing`` and ``growth_ratio`` come from the camera's fire tracker; only
    a growing FIRE escalates (smoke drifts without the fire spreading).
    """
    from sitemap.models import HotWorkPermit

    if alert.alert_type not in FIRE_TYPES:
        return alert
    permit = None
    tagged = False
    if zone is not None:
        permit = HotWorkPermit.objects.filter(zone=zone).active_at(when or timezone.now()).first()
        # A deactivated zone's tag gives no standing permission.
        tagged = zone.is_active and zone.hot_work_allowed
    alert.hot_work_permit = permit
    alert.hot_work_covered = False

    if alert.alert_type == AlertType.FIRE and growing:
        alert.severity = Severity.CRITICAL
        grew = f" (flame area up {(growth_ratio - 1) * 100:.0f}%)" if growth_ratio else ""
        text = f"{alert.description} — fire is growing{grew}"
        if permit:
            text += f", so hot-work permit #{permit.pk} ({permit.description}) does not cover it"
        elif tagged:
            text += f", so the hot-work tag on {zone.name} does not cover it"
        elif zone is not None:
            text += f"; no active hot-work permit in {zone.name}"
        escalates = _covered_alert_escalated(alert)
        if escalates:
            text += f"; escalates alert #{escalates.pk}"
        alert.description = text
    elif permit:
        alert.severity = PERMITTED[alert.alert_type]
        alert.hot_work_covered = True
        alert.description = (
            f"{alert.description} — within hot-work permit #{permit.pk} ({permit.description}), "
            f"valid until {timezone.localtime(permit.ends_at):%H:%M %Z}; logged without notification"
        )
    elif tagged:
        alert.severity = PERMITTED[alert.alert_type]
        alert.hot_work_covered = True
        alert.description = (
            f"{alert.description} — {zone.name} is tagged for hot work (standing zone permission, "
            f"not a time-bound permit); logged without notification"
        )
    else:
        alert.severity = UNPERMITTED[alert.alert_type]
        if zone is not None:
            alert.description = f"{alert.description} — no active hot-work permit in {zone.name}"
    return alert


def redundant_escalation(alert):
    """True when a camera's growth escalation adds nothing: the fire's first
    alert, this camera's newest FIRE alert, was already uncovered and so
    already CRITICAL and notified. A covered (LOW) or missing first alert
    still escalates."""
    if not alert.camera_id:
        return False
    first = Alert.objects.filter(alert_type=AlertType.FIRE, camera_id=alert.camera_id).order_by("-timestamp").first()
    return first is not None and not first.hot_work_covered and first.severity == Severity.CRITICAL


def _covered_alert_escalated(alert):
    """The open, hot-work-covered FIRE alert from the same camera that this growing fire escalates."""
    if not alert.camera_id:
        return None
    return (
        Alert.objects.filter(
            alert_type=AlertType.FIRE, camera_id=alert.camera_id, hot_work_covered=True, is_resolved=False
        )
        .order_by("-timestamp")
        .first()
    )
