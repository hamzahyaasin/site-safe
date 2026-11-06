"""Fire policy: hot-work cover (permits and zone tags) is LOW and silent; a growing fire escalates."""

import uuid
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import Role, ServiceToken, User
from sitemap.models import HotWorkPermit, Zone

from . import notify
from .models import Alert


class FireGrowthTests(APITestCase):
    url = "/api/v1/camera-events/"

    def setUp(self):
        notify.RUN_INLINE = True
        self.addCleanup(setattr, notify, "RUN_INLINE", False)
        self.officer = User.objects.create_user(email="o@x.io", password="pw12345678")
        self.zone = Zone.objects.create(name="Bay 2", camera_ids=["CAM-02"])
        self.tagged = Zone.objects.create(name="Workshop", camera_ids=["CAM-05"], hot_work_allowed=True)
        Zone.objects.create(name="Bay 3", camera_ids=["CAM-03"])
        now = timezone.now()
        self.permit = HotWorkPermit.objects.create(
            zone=self.zone, description="Welding", starts_at=now - timedelta(minutes=5), ends_at=now + timedelta(hours=1)
        )
        _, key = ServiceToken.issue("cam", ServiceToken.Kind.CAMERA)
        self.client.credentials(HTTP_AUTHORIZATION=f"Device {key}")

    def event(self, camera, alert_type="FIRE", **extra):
        body = {
            "event_id": str(uuid.uuid4()),
            "camera_id": camera,
            "alert_type": alert_type,
            "severity": "CRITICAL",
            "description": "Fire detected for 2.0s in camera view",
        }
        body.update(extra)
        with mock.patch("sitesafe.notifications.send_push_notification") as push:
            with self.captureOnCommitCallbacks(execute=True):
                r = self.client.post(self.url, body, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        return r.data, push

    def test_permitted_fire_and_smoke_are_low_logged_and_not_notified(self):
        for alert_type in ("FIRE", "SMOKE"):
            data, push = self.event("CAM-02", alert_type)
            self.assertEqual(data["severity"], "LOW")
            self.assertTrue(data["hot_work_covered"])
            self.assertEqual(data["hot_work_permit"], self.permit.id)
            self.assertIn("logged without notification", data["description"])
            push.assert_not_called()
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(Alert.objects.filter(hot_work_covered=True).count(), 2)

    def test_unpermitted_fire_is_critical_and_notified(self):
        data, push = self.event("CAM-03")
        self.assertEqual(data["severity"], "CRITICAL")
        self.assertFalse(data["hot_work_covered"])
        push.assert_called_once()
        self.assertEqual(mail.outbox[0].to, ["o@x.io"])

    def test_growing_fire_ignores_permit_but_stays_linked(self):
        data, push = self.event("CAM-02", growing=True, growth_ratio=1.8)
        self.assertEqual(data["severity"], "CRITICAL")
        self.assertFalse(data["hot_work_covered"])
        self.assertEqual(data["hot_work_permit"], self.permit.id)
        self.assertIn("fire is growing (flame area up 80%)", data["description"])
        self.assertIn(f"hot-work permit #{self.permit.id} (Welding) does not cover it", data["description"])
        push.assert_called_once()
        self.assertEqual(push.call_args.args[3]["severity"], "CRITICAL")
        self.assertEqual(len(mail.outbox), 1)

    def test_fire_that_grows_after_a_covered_alert_escalates_with_a_new_alert(self):
        first, _ = self.event("CAM-02")
        second, push = self.event("CAM-02", growing=True, growth_ratio=1.62)
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual(second["severity"], "CRITICAL")
        self.assertIn(f"escalates alert #{first['id']}", second["description"])
        push.assert_called_once()
        # The covered alert stays as the record of the permitted phase.
        original = Alert.objects.get(pk=first["id"])
        self.assertEqual((original.severity, original.hot_work_covered), ("LOW", True))

    def test_escalation_of_an_uncovered_critical_fire_is_not_stored_again(self):
        first, _ = self.event("CAM-03")
        self.assertEqual(first["severity"], "CRITICAL")
        body = {"event_id": str(uuid.uuid4()), "camera_id": "CAM-03", "alert_type": "FIRE", "severity": "CRITICAL",
                "description": "Fire growing", "growing": True, "growth_ratio": 1.9, "escalation": True}
        with mock.patch("sitesafe.notifications.send_push_notification") as push:
            r = self.client.post(self.url, body, format="json")
        self.assertEqual(r.status_code, 202, r.data)
        push.assert_not_called()
        self.assertEqual(Alert.objects.filter(alert_type="FIRE", camera_id="CAM-03").count(), 1)

    def test_escalation_of_a_covered_fire_is_stored(self):
        self.event("CAM-02")
        second, push = self.event("CAM-02", growing=True, growth_ratio=1.6, escalation=True)
        self.assertEqual(second["severity"], "CRITICAL")
        push.assert_called_once()

    def test_resolved_covered_alert_is_not_named_as_escalated(self):
        first, _ = self.event("CAM-02")
        Alert.objects.filter(pk=first["id"]).update(is_resolved=True)
        second, _ = self.event("CAM-02", growing=True, growth_ratio=2.0)
        self.assertNotIn("escalates alert", second["description"])

    def test_growing_fire_without_cover_is_critical(self):
        data, _ = self.event("CAM-03", growing=True, growth_ratio=1.7)
        self.assertEqual(data["severity"], "CRITICAL")
        self.assertIsNone(data["hot_work_permit"])
        self.assertIn("fire is growing (flame area up 70%); no active hot-work permit in Bay 3", data["description"])

    def test_only_fire_growth_escalates(self):
        data, push = self.event("CAM-02", "SMOKE", growing=True, growth_ratio=3.0)
        self.assertEqual(data["severity"], "LOW")
        self.assertTrue(data["hot_work_covered"])
        push.assert_not_called()

    def test_zone_hot_work_tag_is_a_standing_permit(self):
        data, push = self.event("CAM-05")
        self.assertEqual(data["severity"], "LOW")
        self.assertTrue(data["hot_work_covered"])
        self.assertIsNone(data["hot_work_permit"])
        self.assertIn("Workshop is tagged for hot work", data["description"])
        push.assert_not_called()
        self.assertEqual(len(mail.outbox), 0)

    def test_growing_fire_in_tagged_zone_escalates(self):
        data, push = self.event("CAM-05", growing=True, growth_ratio=1.9)
        self.assertEqual(data["severity"], "CRITICAL")
        self.assertFalse(data["hot_work_covered"])
        self.assertIn("the hot-work tag on Workshop does not cover it", data["description"])
        push.assert_called_once()

    def test_inactive_tagged_zone_gives_no_cover(self):
        self.tagged.is_active = False
        self.tagged.save()
        data, _ = self.event("CAM-05")
        self.assertEqual(data["severity"], "CRITICAL")
        self.assertFalse(data["hot_work_covered"])

    def test_growth_ratio_must_not_be_negative(self):
        body = {
            "event_id": str(uuid.uuid4()),
            "camera_id": "CAM-02",
            "alert_type": "FIRE",
            "severity": "CRITICAL",
            "growing": True,
            "growth_ratio": -1,
        }
        self.assertEqual(self.client.post(self.url, body, format="json").status_code, 400)


class ZoneHotWorkTagApiTests(APITestCase):
    def test_admin_sets_tag_viewer_cannot(self):
        zone = Zone.objects.create(name="Bay 2")
        viewer = User.objects.create_user(email="v@x.io", password="pw12345678", role=Role.VIEWER)
        admin = User.objects.create_user(email="a@x.io", password="pw12345678", role=Role.ADMIN)
        self.client.force_authenticate(viewer)
        self.assertFalse(self.client.get(f"/api/v1/zones/{zone.id}/").data["hot_work_allowed"])
        r = self.client.patch(f"/api/v1/zones/{zone.id}/", {"hot_work_allowed": True}, format="json")
        self.assertEqual(r.status_code, 403)
        self.client.force_authenticate(admin)
        r = self.client.patch(f"/api/v1/zones/{zone.id}/", {"hot_work_allowed": True}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data["hot_work_allowed"])
