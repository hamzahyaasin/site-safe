from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from alerts.retention import expired_snapshots, purge_expired_snapshots


class Command(BaseCommand):
    help = (
        "Delete alert snapshot images older than the retention period (FR-29). "
        "The alert, its confidence and model version are kept. run_presence_monitor "
        "already does this once a day; use this command to purge by hand."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=None,
            help="Keep snapshots this many days (default: ALERT_SNAPSHOT_RETENTION_DAYS).",
        )
        parser.add_argument("--dry-run", action="store_true", help="Report what would be deleted.")

    def handle(self, *args, days, dry_run, **options):
        days = settings.ALERT_SNAPSHOT_RETENTION_DAYS if days is None else days
        if days < 0:
            raise CommandError("--days must be zero or greater.")
        if dry_run:
            count = expired_snapshots(days).count()
            self.stdout.write(f"{count} snapshot(s) older than {days} day(s) would be deleted.")
            return
        deleted = purge_expired_snapshots(days)
        self.stdout.write(self.style.SUCCESS(f"Deleted {deleted} snapshot(s) older than {days} day(s)."))
