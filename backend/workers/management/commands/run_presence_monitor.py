import logging
import time

from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections

from alerts.retention import purge_expired_snapshots
from sitemap.gas import sweep_stale_monitors
from workers.activity import sweep_checkouts
from workers.location import sweep_camera_exits, sweep_zone_counts
from workers.presence import sweep_stale_vests

logger = logging.getLogger(__name__)

# A purge that fails (e.g. storage unavailable) is retried after this long
# rather than waiting a whole purge interval.
PURGE_RETRY_SECONDS = 3600.0


class Command(BaseCommand):
    help = (
        "Periodically mark silent vests and gas monitors offline, record zone exits of workers cameras no longer see, "
        "update zone head counts and check out workers no longer seen. Also deletes alert snapshots older than "
        "ALERT_SNAPSHOT_RETENTION_DAYS on start-up and then once a day, so retention needs no cron entry."
    )

    def add_arguments(self, parser):
        parser.add_argument("--interval", type=float, default=30.0, help="Seconds between sweeps")
        parser.add_argument("--once", action="store_true", help="Run a single sweep (including a snapshot purge) and exit")
        parser.add_argument(
            "--snapshot-purge-hours",
            type=float,
            default=24.0,
            help="Hours between alert snapshot retention purges (default 24)",
        )

    def handle(self, *args, interval, once, snapshot_purge_hours, **options):
        if snapshot_purge_hours <= 0:
            raise CommandError("--snapshot-purge-hours must be greater than zero.")
        next_purge = time.monotonic()  # purge on start-up, then every snapshot_purge_hours
        while True:
            close_old_connections()
            changed = sweep_stale_vests()
            if changed:
                self.stdout.write(f"Marked {changed} vest(s) offline")
            monitors = sweep_stale_monitors()
            if monitors:
                self.stdout.write(f"Marked {monitors} gas monitor(s) offline")
            exited = sweep_camera_exits()
            if exited:
                self.stdout.write(f"Recorded zone exits in {len(exited)} zone(s)")
            sweep_zone_counts()
            closed = sweep_checkouts()
            if closed:
                self.stdout.write(f"Checked out {closed} worker(s)")
            if time.monotonic() >= next_purge:
                next_purge = time.monotonic() + self.purge_snapshots(snapshot_purge_hours * 3600)
            if once:
                return
            time.sleep(interval)

    def purge_snapshots(self, every_seconds):
        """Run the retention purge; return seconds until the next one."""
        try:
            purged = purge_expired_snapshots()
        except Exception:  # noqa: BLE001 - a failed purge must not stop presence monitoring
            logger.exception("Alert snapshot purge failed; retrying in %.0f s", PURGE_RETRY_SECONDS)
            return min(PURGE_RETRY_SECONDS, every_seconds)
        if purged:
            self.stdout.write(f"Deleted {purged} expired alert snapshot(s)")
        return every_seconds
