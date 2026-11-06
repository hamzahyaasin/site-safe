"""Alert snapshot retention (FR-29).

Evidence images of workers are kept for ``ALERT_SNAPSHOT_RETENTION_DAYS``
(default 30) and then deleted; the alert itself, its confidence and model
version are kept. ``run_presence_monitor`` purges once a day on its own, so a
deployment needs no cron entry; ``purge_alert_snapshots`` runs the same purge
by hand (with ``--days`` and ``--dry-run``).
"""

from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import Alert


def expired_snapshots(days=None):
    """Alerts whose snapshot is older than ``days`` (default: the retention setting)."""
    days = settings.ALERT_SNAPSHOT_RETENTION_DAYS if days is None else days
    if days < 0:
        raise ValueError("days must be zero or greater")
    cutoff = timezone.now() - timedelta(days=days)
    return Alert.objects.filter(timestamp__lt=cutoff).exclude(snapshot="").exclude(snapshot__isnull=True)


def purge_expired_snapshots(days=None):
    """Delete expired snapshot files and clear the field; return how many were deleted."""
    deleted = []
    for alert in expired_snapshots(days).only("pk", "snapshot").iterator():
        alert.snapshot.delete(save=False)
        deleted.append(alert.pk)
    # A queryset update clears the field without re-broadcasting each alert.
    Alert.objects.filter(pk__in=deleted).update(snapshot="")
    return len(deleted)
