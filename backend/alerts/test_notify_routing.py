"""Notification routing by role: AlertConfig.notify_roles, its API and its use in delivery."""

from unittest import mock

from django.core import mail
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Role, User, UserPreferences
from sitemap.models import Zone

from . import notify
from .models import Alert, AlertConfig, AlertType


class RoleRoutingDeliveryTests(APITestCase):
    def setUp(self):
        notify.RUN_INLINE = True
        self.addCleanup(setattr, notify, "RUN_INLINE", False)
        self.admin = User.objects.create_user(email="admin@x.io", password="pw12345678", role=Role.ADMIN)
        self.officer = User.objects.create_user(email="officer@x.io", password="pw12345678", role=Role.SAFETY_OFFICER)
        self.viewer = User.objects.create_user(email="viewer@x.io", password="pw12345678", role=Role.VIEWER)
        self.zone = Zone.objects.create(name="Bay 1", camera_ids=["CAM-01"])

    def deliver(self, alert_type=AlertType.FALL, camera_id="CAM-01"):
        mail.outbox.clear()
        with mock.patch("sitesafe.notifications.send_push_notification") as push:
            with self.captureOnCommitCallbacks(execute=True):
                Alert.objects.create(alert_type=alert_type, severity="HIGH", camera_id=camera_id)
        pushed = sorted(push.call_args.args[0]) if push.called else []
        emailed = sorted(mail.outbox[0].to) if mail.outbox else []
        return pushed, emailed

    def set_roles(self, roles, zone=None, alert_type=AlertType.FALL):
        AlertConfig.objects.update_or_create(alert_type=alert_type, zone=zone, defaults={"notify_roles": roles})

    def test_empty_list_notifies_every_role(self):
        self.set_roles([])
        pushed, emailed = self.deliver()
        self.assertEqual(pushed, sorted([self.admin.id, self.officer.id, self.viewer.id]))
        self.assertEqual(emailed, ["admin@x.io", "officer@x.io", "viewer@x.io"])

    def test_listed_roles_only(self):
        self.set_roles([Role.SAFETY_OFFICER])
        pushed, emailed = self.deliver()
        self.assertEqual(pushed, [self.officer.id])
        self.assertEqual(emailed, ["officer@x.io"])

    def test_preferences_still_apply_within_routed_roles(self):
        self.set_roles([Role.ADMIN, Role.SAFETY_OFFICER])
        UserPreferences.objects.create(user=self.officer, notify_push=False, notify_email=True)
        pushed, emailed = self.deliver()
        self.assertEqual(pushed, [self.admin.id])
        self.assertEqual(emailed, ["admin@x.io", "officer@x.io"])

    def test_channel_switch_still_applies(self):
        AlertConfig.objects.update_or_create(
            alert_type=AlertType.FALL, zone=None, defaults={"notify_roles": [Role.ADMIN], "notify_email": False}
        )
        pushed, emailed = self.deliver()
        self.assertEqual((pushed, emailed), ([self.admin.id], []))

    def test_legacy_admin_flags_count_as_admin(self):
        boss = User.objects.create_user(email="boss@x.io", password="pw12345678", role=Role.VIEWER, is_admin=True)
        root = User.objects.create_superuser(email="root@x.io", password="pw12345678")
        root.role = Role.VIEWER
        root.save()
        self.set_roles([Role.ADMIN])
        pushed, _ = self.deliver()
        self.assertEqual(pushed, sorted([self.admin.id, boss.id, root.id]))

    def test_zone_rule_routing_overrides_global(self):
        self.set_roles([Role.ADMIN])
        self.set_roles([Role.VIEWER], zone=self.zone)
        self.assertEqual(self.deliver(camera_id="CAM-01")[0], [self.viewer.id])
        self.assertEqual(self.deliver(camera_id="CAM-99")[0], [self.admin.id])


class NotifyRolesApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="admin@x.io", password="pw12345678", role=Role.ADMIN)
        self.viewer = User.objects.create_user(email="viewer@x.io", password="pw12345678", role=Role.VIEWER)
        self.cfg = AlertConfig.objects.get(alert_type=AlertType.FALL, zone=None)
        self.url = f"/api/v1/alert-config/{self.cfg.id}/"

    def test_defaults_to_every_role(self):
        self.client.force_authenticate(self.viewer)
        self.assertEqual(self.client.get(self.url).data["notify_roles"], [])

    def test_admin_sets_roles_stored_once_in_role_order(self):
        self.client.force_authenticate(self.admin)
        r = self.client.patch(self.url, {"notify_roles": ["VIEWER", "ADMIN", "VIEWER"]}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertEqual(r.data["notify_roles"], ["ADMIN", "VIEWER"])
        self.cfg.refresh_from_db()
        self.assertEqual(self.cfg.notify_roles, ["ADMIN", "VIEWER"])
        r = self.client.patch(self.url, {"notify_roles": []}, format="json")
        self.assertEqual(r.data["notify_roles"], [])

    def test_invalid_roles_rejected(self):
        self.client.force_authenticate(self.admin)
        for bad in (["BOSS"], "ADMIN", [["ADMIN"]], {"ADMIN": True}, None):
            r = self.client.patch(self.url, {"notify_roles": bad}, format="json")
            self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST, bad)
        self.cfg.refresh_from_db()
        self.assertEqual(self.cfg.notify_roles, [])

    def test_viewer_cannot_change_routing(self):
        self.client.force_authenticate(self.viewer)
        r = self.client.patch(self.url, {"notify_roles": ["VIEWER"]}, format="json")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)


class ZoneRuleApiTests(APITestCase):
    """Zone rules can be created through the API beside the global rule of the same type."""

    def setUp(self):
        self.admin = User.objects.create_user(email="admin@x.io", password="pw12345678", role=Role.ADMIN)
        self.zone = Zone.objects.create(name="Bay 1", camera_ids=["CAM-01"])
        self.client.force_authenticate(self.admin)
        self.url = "/api/v1/alert-config/"

    def test_zone_rule_created_beside_global_rule(self):
        r = self.client.post(self.url, {"zone": self.zone.id, "alert_type": AlertType.FALL,
                                        "notify_roles": ["SAFETY_OFFICER"]}, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        self.assertEqual(AlertConfig.objects.filter(alert_type=AlertType.FALL).count(), 2)

    def test_second_rule_for_same_zone_or_site_rejected(self):
        self.client.post(self.url, {"zone": self.zone.id, "alert_type": AlertType.FALL}, format="json")
        again = self.client.post(self.url, {"zone": self.zone.id, "alert_type": AlertType.FALL}, format="json")
        self.assertEqual(again.status_code, status.HTTP_400_BAD_REQUEST)
        site = self.client.post(self.url, {"alert_type": AlertType.FALL}, format="json")
        self.assertEqual(site.status_code, status.HTTP_400_BAD_REQUEST)

    def test_editing_a_rule_does_not_clash_with_itself(self):
        cfg = AlertConfig.objects.get(alert_type=AlertType.FALL, zone=None)
        r = self.client.patch(f"{self.url}{cfg.id}/", {"threshold_seconds": 5}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
