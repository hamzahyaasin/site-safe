"""Shifts: schedule API, monitoring windows, breaks, zone utilisation and shift summaries."""

import uuid
from datetime import date, datetime, time, timedelta, timezone as dt_tz

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import Role, ServiceToken, User
from alerts.models import Alert, AlertSource, AlertType
from sitemap.models import Zone

from .models import ActivityLog, Shift, Worker
from .monitoring import is_monitored
from .shifts import shift_summary
from .timeline import build_timeline, zone_utilisation

UTC = dt_tz.utc
WEEKDAYS = [0, 1, 2, 3, 4]
ALL_DAYS = [0, 1, 2, 3, 4, 5, 6]


def at(h, m=0, day=15):
    # 2026-10-15 is a Thursday.
    return datetime(2026, 10, day, h, m, tzinfo=UTC)


def shift(name="Day", start=time(8), end=time(17), days=WEEKDAYS, **kw):
    return Shift.objects.create(name=name, start_time=start, end_time=end, days_of_week=days, **kw)


def user(role, email):
    u = User.objects.create_user(email=email, password="pw12345678")
    u.role = role
    u.save()
    return u


class ShiftModelTests(TestCase):
    def test_day_shift_runs_on_its_days_only(self):
        s = shift()
        runs = s.occurrences(at(0, day=12), at(0, day=19))  # Mon 12 – Sun 18
        self.assertEqual([d.day for d, _, _ in runs], [12, 13, 14, 15, 16])
        self.assertEqual(runs[0][1:], (at(8, day=12), at(17, day=12)))
        self.assertFalse(s.crosses_midnight)
        self.assertEqual(s.duration_minutes, 540)

    def test_night_shift_ends_next_day_and_covers_after_midnight(self):
        s = shift("Night", time(22), time(6), days=[3])  # starts Thursdays
        self.assertTrue(s.crosses_midnight)
        self.assertEqual(s.duration_minutes, 480)
        self.assertEqual(s.occurrences(at(0, day=16), at(12, day=16)), [(date(2026, 10, 15), at(22), at(6, day=16))])
        self.assertTrue(s.covers(at(3, day=16)))  # Friday 03:00 belongs to Thursday's run
        self.assertFalse(s.covers(at(6, day=16)))  # end is exclusive
        self.assertFalse(s.covers(at(23, day=16)))  # no Friday run

    def test_equal_times_are_a_24_hour_shift(self):
        s = shift("Round the clock", time(6), time(6), days=[3])
        self.assertEqual(s.duration_minutes, 1440)
        self.assertTrue(s.covers(at(5, 59, day=16)))

    @override_settings(TIME_ZONE="Asia/Karachi")
    def test_times_are_site_local(self):
        s = shift()  # 08:00–17:00 PKT = 03:00–12:00 UTC
        self.assertTrue(s.covers(at(3)))
        self.assertFalse(s.covers(at(12)))

    @override_settings(TIME_ZONE="Europe/London")
    def test_run_across_dst_change_has_its_real_length(self):
        # Clocks go back at 02:00 BST on Sunday 25 Oct 2026: 22:00–06:00 lasts 9 hours.
        s = shift("Night", time(22), time(6), days=[5])
        (_, begin, finish), = s.occurrences(at(0, day=24), at(12, day=25))
        self.assertEqual(finish - begin, timedelta(hours=9))


class ShiftApiTests(APITestCase):
    url = "/api/v1/shifts/"

    def setUp(self):
        self.admin = user(Role.ADMIN, "a@x.io")
        self.officer = user(Role.SAFETY_OFFICER, "o@x.io")
        self.viewer = user(Role.VIEWER, "v@x.io")
        self.zone = Zone.objects.create(name="Bay 1")

    def body(self, **over):
        return {"name": "Day", "days_of_week": [4, 0, 1, 0], "start_time": "08:00", "end_time": "17:00", **over}

    def test_admin_creates_and_everyone_reads(self):
        self.client.force_authenticate(self.admin)
        r = self.client.post(self.url, self.body(zone=self.zone.pk), format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["days_of_week"], [0, 1, 4])  # sorted, deduplicated
        self.assertEqual(r.data["break_threshold_minutes"], 15)
        self.assertEqual(r.data["zone_name"], "Bay 1")
        self.assertFalse(r.data["crosses_midnight"])
        self.assertEqual(r.data["timezone"], "UTC")
        self.client.force_authenticate(self.viewer)
        self.assertEqual(len(self.client.get(self.url).data), 1)

    def test_only_admin_writes(self):
        for who in (self.officer, self.viewer):
            self.client.force_authenticate(who)
            self.assertEqual(self.client.post(self.url, self.body(), format="json").status_code, 403)
        s = shift()
        self.client.force_authenticate(self.officer)
        self.assertEqual(self.client.patch(f"{self.url}{s.pk}/", {"is_active": False}, format="json").status_code, 403)

    def test_overnight_and_deactivate(self):
        self.client.force_authenticate(self.admin)
        r = self.client.post(self.url, self.body(name="Night", start_time="22:00", end_time="06:00"), format="json")
        self.assertTrue(r.data["crosses_midnight"])
        self.assertEqual(r.data["duration_minutes"], 480)
        r = self.client.patch(f"{self.url}{r.data['id']}/", {"is_active": False}, format="json")
        self.assertFalse(r.data["is_active"])
        self.assertEqual(self.client.get(self.url, {"is_active": "true"}).data, [])

    def test_validation(self):
        self.client.force_authenticate(self.admin)
        cases = {
            "name": self.body(name="  "),
            "days_of_week": self.body(days_of_week=[]),
            "break_threshold_minutes": self.body(break_threshold_minutes=0),
        }
        cases["zone"] = self.body(zone=Zone.objects.create(name="Old", is_active=False).pk)
        for field, body in cases.items():
            r = self.client.post(self.url, body, format="json")
            self.assertEqual(r.status_code, 400, field)
            self.assertIn(field, r.data)
        for bad in ([7], ["1"], [True]):
            r = self.client.post(self.url, self.body(days_of_week=bad), format="json")
            self.assertIn("days_of_week", r.data)


class MonitoringTests(TestCase):
    def setUp(self):
        self.bay = Zone.objects.create(name="Bay 1", camera_ids=["CAM-01"])
        self.yard = Zone.objects.create(name="Yard", camera_ids=["CAM-02"])

    def test_no_shifts_monitors_everything(self):
        self.assertTrue(is_monitored(AlertType.PPE_VIOLATION, self.bay, at(3)))
        shift(is_active=False)
        self.assertTrue(is_monitored(AlertType.PPE_VIOLATION, self.bay, at(3)))

    def test_routine_alerts_only_inside_a_covering_shift(self):
        shift()
        for t in (AlertType.PPE_VIOLATION, AlertType.VEHICLE_PROXIMITY, AlertType.INACTIVITY):
            self.assertTrue(is_monitored(t, self.bay, at(9)))
            self.assertFalse(is_monitored(t, self.bay, at(3)))
            self.assertFalse(is_monitored(t, None, at(3)))

    def test_safety_critical_alerts_always_monitored(self):
        shift()
        for t in ("SOS", "FIRE", "SMOKE", "GAS", "FALL", "ZONE_BREACH", "DANGER_AREA"):
            self.assertTrue(is_monitored(t, self.bay, at(3)), t)

    def test_zone_shift_covers_only_its_zone(self):
        shift(zone=self.bay)
        self.assertTrue(is_monitored(AlertType.PPE_VIOLATION, self.bay, at(9)))
        self.assertFalse(is_monitored(AlertType.PPE_VIOLATION, self.yard, at(9)))
        self.assertFalse(is_monitored(AlertType.PPE_VIOLATION, None, at(9)))


class CameraEventWindowTests(APITestCase):
    url = "/api/v1/camera-events/"

    def setUp(self):
        _, key = ServiceToken.issue("cam", ServiceToken.Kind.CAMERA)
        self.client.credentials(HTTP_AUTHORIZATION=f"Device {key}")
        Zone.objects.create(name="Bay 1", camera_ids=["CAM-01"])
        now = timezone.localtime()
        # A shift that is not under way now: it starts in two hours.
        self.off = shift("Later", (now + timedelta(hours=2)).time(), (now + timedelta(hours=3)).time(), days=ALL_DAYS)

    def post(self, alert_type):
        body = {"event_id": str(uuid.uuid4()), "camera_id": "CAM-01", "alert_type": alert_type, "severity": "HIGH"}
        return self.client.post(self.url, body, format="json")

    def test_routine_alert_outside_shift_is_answered_but_not_stored(self):
        r = self.post("PPE_VIOLATION")
        self.assertEqual(r.status_code, 202)
        self.assertEqual(r.data["status"], "suppressed")
        self.assertFalse(Alert.objects.exists())

    def test_safety_critical_alert_outside_shift_is_stored(self):
        self.assertEqual(self.post("FALL").status_code, 201)
        self.assertEqual(self.post("DANGER_AREA").status_code, 201)

    def test_routine_alert_inside_shift_is_stored(self):
        now = timezone.localtime()
        shift("Now", (now - timedelta(hours=1)).time(), (now + timedelta(hours=1)).time(), days=ALL_DAYS)
        self.assertEqual(self.post("PPE_VIOLATION").status_code, 201)

    def test_without_active_shifts_behaviour_is_unchanged(self):
        self.off.is_active = False
        self.off.save()
        self.assertEqual(self.post("PPE_VIOLATION").status_code, 201)


class BreakTests(TestCase):
    def setUp(self):
        self.bay = Zone.objects.create(name="Bay 1")
        self.w = Worker.objects.create(name="Ali", zone=self.bay)

    def log(self, action, when, zone=None, **meta):
        ActivityLog.objects.create(worker=self.w, action=action, timestamp=when, zone=zone, metadata=meta or None)

    def day(self, d=15, now=None):
        return build_timeline(self.w, date(2026, 10, d), UTC, now=now or at(23, day=20))

    def test_idle_break_uses_default_threshold_without_shifts(self):
        self.log("CHECK_IN", at(8))
        self.log("IDLE_START", at(9))
        self.log("IDLE_END", at(9, 14))  # 14 min: idle, not a break
        self.log("IDLE_START", at(10))
        self.log("IDLE_END", at(10, 15))  # 15 min: a break
        self.log("CHECK_OUT", at(12))
        t = self.day()
        self.assertEqual(t["idle_minutes"], 29)
        self.assertEqual(t["break_minutes"], 15)
        (b,) = t["breaks"]
        self.assertEqual((b["start"], b["kind"], b["shift"], b["threshold_minutes"]), (at(10).isoformat(), "idle", None, 15))

    def test_shift_threshold_applies(self):
        s = shift(break_threshold_minutes=10)
        self.log("CHECK_IN", at(8))
        self.log("IDLE_START", at(9))
        self.log("IDLE_END", at(9, 12))
        self.log("CHECK_OUT", at(12))
        (b,) = self.day()["breaks"]
        self.assertEqual((b["shift"], b["threshold_minutes"]), (s.pk, 10))

    def test_away_break_between_sessions_within_a_shift(self):
        s = shift()
        self.log("CHECK_IN", at(8))
        self.log("CHECK_OUT", at(12))
        self.log("CHECK_IN", at(12, 40))
        self.log("CHECK_OUT", at(17))
        t = self.day()
        self.assertEqual(t["breaks"], [{
            "start": at(12).isoformat(), "end": at(12, 40).isoformat(), "open": False,
            "kind": "away", "shift": s.pk, "shift_name": "Day", "threshold_minutes": 15,
        }])
        self.assertEqual(t["break_minutes"], 40)
        self.assertEqual(t["on_site_minutes"], 540 - 40)
        self.assertEqual(t["shifts"], [{"shift": s.pk, "shift_name": "Day", "zone": None, "start": at(8).isoformat(), "end": at(17).isoformat()}])

    def test_gaps_that_are_not_breaks(self):
        shift(break_threshold_minutes=30)
        self.log("CHECK_IN", at(8))
        self.log("CHECK_OUT", at(10))
        self.log("CHECK_IN", at(10, 20))  # 20 min < 30
        self.log("CHECK_OUT", at(16))
        self.log("CHECK_IN", at(18))  # left before the end of the shift: not a return within it
        self.log("CHECK_OUT", at(19))
        self.assertEqual(self.day()["breaks"], [])

    def test_no_away_breaks_without_an_applying_shift(self):
        shift(zone=Zone.objects.create(name="Yard"))  # not this worker's zone
        self.log("CHECK_IN", at(8))
        self.log("CHECK_OUT", at(10))
        self.log("CHECK_IN", at(11))
        self.log("CHECK_OUT", at(12))
        self.assertEqual(self.day()["breaks"], [])
        shift(zone=self.bay)
        self.assertEqual(self.day()["break_minutes"], 60)

    def test_break_across_midnight_counts_on_both_days(self):
        shift("Night", time(22), time(6), days=ALL_DAYS)
        self.log("CHECK_IN", at(22))
        self.log("IDLE_START", at(23, 50))
        self.log("IDLE_END", at(0, 10, day=16))  # 20 min, 10 on each day
        self.log("CHECK_OUT", at(6, day=16))
        first, second = self.day(15), self.day(16)
        self.assertEqual((first["break_minutes"], second["break_minutes"]), (10, 10))
        self.assertTrue(first["breaks"][0]["open"])  # carries on past midnight

    def test_open_idle_today_is_an_open_break_once_long_enough(self):
        self.log("CHECK_IN", at(8))
        self.log("IDLE_START", at(9))
        self.assertEqual(self.day(now=at(9, 10))["breaks"], [])
        (b,) = self.day(now=at(9, 20))["breaks"]
        self.assertTrue(b["open"])

    def test_simulated_zone_visits_listed_but_not_counted(self):
        self.log("ZONE_ENTER", at(8), self.bay, simulated=True)
        self.log("ZONE_EXIT", at(9), self.bay)
        t = self.day()
        self.assertTrue(t["zones"][0]["simulated"])
        self.assertEqual(t["zone_minutes"], {})


class UtilisationAndSummaryTests(APITestCase):
    def setUp(self):
        self.bay = Zone.objects.create(name="Bay 1", camera_ids=["CAM-01"])
        self.yard = Zone.objects.create(name="Yard", camera_ids=["CAM-02"])
        self.ali = Worker.objects.create(name="Ali", zone=self.bay)
        self.sara = Worker.objects.create(name="Sara", zone=self.yard)
        self.now = at(23, day=20)

    def log(self, worker, action, when, zone=None, **meta):
        ActivityLog.objects.create(worker=worker, action=action, timestamp=when, zone=zone, metadata=meta or None)

    def alert(self, alert_type, when, **kw):
        a = Alert.objects.create(alert_type=alert_type, severity="HIGH", **kw)
        Alert.objects.filter(pk=a.pk).update(timestamp=when)

    def test_zone_utilisation_matches_timelines(self):
        self.log(self.ali, "ZONE_ENTER", at(8), self.bay)
        self.log(self.ali, "ZONE_EXIT", at(10), self.bay)
        self.log(self.ali, "ZONE_ENTER", at(10), self.yard)
        self.log(self.ali, "ZONE_EXIT", at(11), self.yard)
        self.log(self.sara, "ZONE_ENTER", at(23), self.bay)
        self.log(self.sara, "ZONE_EXIT", at(1, day=16), self.bay)  # 60 min on the 15th, 60 on the 16th
        self.log(self.sara, "ZONE_ENTER", at(12), self.yard, simulated=True)
        self.log(self.sara, "ZONE_EXIT", at(14), self.yard)
        u = zone_utilisation(date(2026, 10, 15), date(2026, 10, 15), UTC, now=self.now)
        by_name = {z["zone_name"]: z for z in u["zones"]}
        self.assertEqual((by_name["Bay 1"]["worker_minutes"], by_name["Bay 1"]["workers"]), (180, 2))
        self.assertEqual((by_name["Yard"]["worker_minutes"], by_name["Yard"]["workers"]), (60, 1))
        self.assertEqual(u["total_worker_minutes"], 240)
        self.assertEqual(by_name["Bay 1"]["share"], 0.75)
        timelines = [build_timeline(w, date(2026, 10, 15), UTC, now=self.now) for w in (self.ali, self.sara)]
        self.assertEqual(sum(t["zone_minutes"].get("Bay 1", 0) for t in timelines), 180)

    def test_zone_utilisation_api(self):
        self.client.force_authenticate(user(Role.VIEWER, "v@x.io"))
        r = self.client.get("/api/v1/activity/zone-utilisation/", {"tz": "Asia/Karachi"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["timezone"], "Asia/Karachi")
        self.assertEqual([z["worker_minutes"] for z in r.data["zones"]], [0, 0])  # active zones, nothing recorded
        bad = self.client.get("/api/v1/activity/zone-utilisation/", {"start_date": "2026-01-01", "end_date": "2026-03-01"})
        self.assertEqual(bad.status_code, 400)

    def test_shift_summary_reconciles_with_timelines(self):
        day_shift = shift(zone=self.bay)
        shift("Site", time(8), time(17), days=[3])
        self.log(self.ali, "CHECK_IN", at(8))
        self.log(self.ali, "IDLE_START", at(9))
        self.log(self.ali, "IDLE_END", at(9, 20))
        self.log(self.ali, "CHECK_OUT", at(12))
        self.log(self.ali, "CHECK_IN", at(13))
        self.log(self.ali, "CHECK_OUT", at(16))
        self.log(self.sara, "CHECK_IN", at(10))
        self.log(self.sara, "CHECK_OUT", at(11))
        self.alert("PPE_VIOLATION", at(9), camera_id="CAM-01")
        self.alert("PPE_VIOLATION", at(9, 30), camera_id="CAM-02")  # Yard
        self.alert("FALL", at(10), worker=self.ali)  # no camera: Ali's assigned zone
        self.alert("PPE_VIOLATION", at(11), camera_id="CAM-01", source=AlertSource.SIMULATED)
        self.alert("PPE_VIOLATION", at(18), camera_id="CAM-01")  # after the shift
        rows = shift_summary(date(2026, 10, 15), date(2026, 10, 15), now=self.now)
        bay = next(r for r in rows if r["shift"] == day_shift.pk)
        site = next(r for r in rows if r["shift_name"] == "Site")
        self.assertEqual(bay["workers_present"], 1)  # Sara is assigned to the Yard
        self.assertEqual(site["workers_present"], 2)
        t = build_timeline(self.ali, date(2026, 10, 15), UTC, now=self.now)
        self.assertEqual(
            (bay["attended_minutes"], bay["idle_minutes"], bay["break_minutes"]),
            (t["on_site_minutes"], t["idle_minutes"], t["break_minutes"]),
        )
        self.assertEqual((t["on_site_minutes"], t["idle_minutes"], t["break_minutes"]), (420, 20, 80))  # 20 idle + 60 away
        self.assertEqual(bay["alerts_by_type"]["PPE_VIOLATION"], 1)
        self.assertEqual(bay["alerts_by_type"]["FALL"], 1)
        self.assertEqual(bay["alerts_total"], 2)
        self.assertEqual(site["alerts_total"], 3)
        self.assertEqual(site["attended_minutes"], 480)

    def test_shift_summary_dates_runs_by_start_and_skips_future_runs(self):
        shift("Night", time(22), time(6), days=ALL_DAYS)
        self.log(self.ali, "CHECK_IN", at(23))
        self.log(self.ali, "CHECK_OUT", at(2, day=16))
        rows = shift_summary(date(2026, 10, 15), date(2026, 10, 16), now=at(23, 30, day=16))
        self.assertEqual([(r["date"], r["in_progress"]) for r in rows], [("2026-10-15", False), ("2026-10-16", True)])
        self.assertEqual(rows[0]["attended_minutes"], 180)
        self.assertEqual(shift_summary(date(2026, 10, 17), date(2026, 10, 17), now=at(23, 30, day=16)), [])

    def test_shift_summary_api(self):
        self.client.force_authenticate(user(Role.VIEWER, "v@x.io"))
        r = self.client.get("/api/v1/shifts/summary/", {"start_date": "2026-10-15", "end_date": "2026-10-15"})
        self.assertEqual((r.status_code, r.data), (200, []))
        bad = self.client.get("/api/v1/shifts/summary/", {"start_date": "2026-10-15", "end_date": "2026-10-01"})
        self.assertEqual(bad.status_code, 400)

    def test_daily_rows_carry_break_totals(self):
        today = timezone.now().date()
        base = datetime.combine(today - timedelta(days=1), time(8), tzinfo=UTC)
        self.log(self.ali, "CHECK_IN", base)
        self.log(self.ali, "IDLE_START", base + timedelta(hours=1))
        self.log(self.ali, "IDLE_END", base + timedelta(hours=1, minutes=30))
        self.log(self.ali, "CHECK_OUT", base + timedelta(hours=4))
        self.client.force_authenticate(user(Role.VIEWER, "v@x.io"))
        params = {"start_date": (today - timedelta(days=1)).isoformat(), "end_date": today.isoformat(), "tz": "UTC"}
        rows = self.client.get("/api/v1/activity/daily/", params).data
        self.assertEqual([(r["break_minutes"], r["break_count"]) for r in rows], [(30, 1)])
