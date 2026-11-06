"""Automatic snapshot retention: run_presence_monitor purges on start-up and then daily."""

import io
from datetime import timedelta
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone

from .models import Alert
from .retention import purge_expired_snapshots
from .test_evidence import EvidenceTestCase

MONITOR = "workers.management.commands.run_presence_monitor"


class _Stop(Exception):
    pass


class AutomaticRetentionTests(EvidenceTestCase):
    def setUp(self):
        super().setUp()
        # The monitor drops stale connections each sweep; inside a test's
        # transaction that would close the test's own connection.
        patcher = mock.patch(f"{MONITOR}.close_old_connections")
        patcher.start()
        self.addCleanup(patcher.stop)

    def age(self, alert, days):
        Alert.objects.filter(pk=alert.pk).update(timestamp=timezone.now() - timedelta(days=days))

    def test_shared_purge_deletes_only_expired(self):
        self.post(self.payload())
        self.post(self.payload())
        old, recent = Alert.objects.order_by("pk")
        self.age(old, 31)
        self.assertEqual(purge_expired_snapshots(), 1)  # default ALERT_SNAPSHOT_RETENTION_DAYS = 30
        old.refresh_from_db()
        recent.refresh_from_db()
        self.assertFalse(old.snapshot)
        self.assertTrue(recent.snapshot)
        self.assertEqual(purge_expired_snapshots(), 0)

    def test_presence_monitor_purges_expired_snapshots(self):
        self.post(self.payload())
        alert = Alert.objects.get()
        self.age(alert, 31)
        out = io.StringIO()
        call_command("run_presence_monitor", "--once", stdout=out)
        alert.refresh_from_db()
        self.assertFalse(alert.snapshot)
        self.assertEqual(self.stored_files(), [])
        self.assertIn("Deleted 1 expired alert snapshot(s)", out.getvalue())

    def run_monitor(self, hours, *args, purge=None):
        """Run the monitor loop for ``hours`` of simulated time, one sweep per hour; return purge calls."""
        clock = [0.0]

        def sleep(seconds):
            clock[0] += seconds
            if clock[0] >= hours * 3600:
                raise _Stop

        purge = purge or mock.Mock(return_value=0)
        with (
            mock.patch(f"{MONITOR}.time.monotonic", side_effect=lambda: clock[0]),
            mock.patch(f"{MONITOR}.time.sleep", side_effect=sleep),
            mock.patch(f"{MONITOR}.purge_expired_snapshots", purge),
        ):
            with self.assertRaises(_Stop):
                call_command("run_presence_monitor", "--interval", "3600", *args, stdout=io.StringIO())
        return purge

    def test_purges_on_start_up_then_once_a_day(self):
        purge = self.run_monitor(72)
        self.assertEqual(purge.call_count, 3)  # hours 0, 24 and 48

    def test_purge_interval_is_configurable(self):
        self.assertEqual(self.run_monitor(24, "--snapshot-purge-hours", "6").call_count, 4)
        with self.assertRaises(CommandError):
            call_command("run_presence_monitor", "--once", "--snapshot-purge-hours", "0", stdout=io.StringIO())

    def test_failed_purge_is_retried_and_does_not_stop_the_monitor(self):
        purge = mock.Mock(side_effect=[OSError("storage down"), 2, 0])
        with self.assertLogs(MONITOR, "ERROR"):
            self.run_monitor(26, purge=purge)
        # Fails at hour 0, retried at hour 1, then next due at hour 25.
        self.assertEqual(purge.call_count, 3)
