"""End-to-end check of the 6 Nov features against the running API (port 8010) and report service."""
import json
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

API = "http://127.0.0.1:8010"
KEY = json.loads(open(sys.argv[1]).read().strip().splitlines()[-1])["key"]
log = []


def call(method, path, body=None, token=None, device=False, raw=False):
    req = urllib.request.Request(API + path, method=method)
    if body is not None:
        req.data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    if device:
        req.add_header("Authorization", f"Device {KEY}")
    elif token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req) as r:
            data = r.read()
            return r.status, (data if raw else json.loads(data or b"null"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"null")


def check(name, ok, detail=""):
    log.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def event(camera, alert_type, **extra):
    body = {"event_id": str(uuid.uuid4()), "camera_id": camera, "alert_type": alert_type,
            "severity": "CRITICAL", "description": f"{alert_type} e2e", **extra}
    return call("POST", "/api/v1/camera-events/", body, device=True)


def iso(dt):
    return dt.astimezone(timezone.utc).isoformat()


_, tok = call("POST", "/api/token/", {"email": "admin@e2e.io", "password": "E2e-pass-123"})
admin = tok["access"]
_, tok = call("POST", "/api/token/", {"email": "officer@e2e.io", "password": "E2e-pass-123"})
officer = tok["access"]
lst = lambda x: x["results"] if isinstance(x, dict) and "results" in x else x
zones = {z["name"]: z for z in lst(call("GET", "/api/v1/zones/", token=admin)[1])}

# --- Fire: permit, zone tag, growth escalation -------------------------------------------
now = datetime.now(timezone.utc)
s, permit = call("POST", "/api/v1/hot-work-permits/", {"zone": zones["Bay A"]["id"], "description": "Welding e2e",
                 "starts_at": iso(now - timedelta(minutes=1)), "ends_at": iso(now + timedelta(hours=2))}, token=officer)
check("Officer issues hot-work permit", s == 201, s)
s, a1 = event("CAM-A", "FIRE")
check("Permitted fire stored LOW, covered, linked", s == 201 and a1["severity"] == "LOW" and a1["hot_work_covered"]
      and a1["hot_work_permit"] == permit["id"], a1.get("description"))
s, a2 = event("CAM-A", "FIRE", growing=True, growth_ratio=1.7, escalation=True)
check("Growing permitted fire escalates to new CRITICAL alert", s == 201 and a2["severity"] == "CRITICAL"
      and f"escalates alert #{a1['id']}" in a2["description"], a2.get("description"))
s, b1 = event("CAM-B", "FIRE")
check("Unpermitted fire CRITICAL", s == 201 and b1["severity"] == "CRITICAL", b1.get("severity"))
s, b2 = event("CAM-B", "FIRE", growing=True, growth_ratio=1.8, escalation=True)
check("Escalation of an already-CRITICAL fire not stored twice", s == 202, b2)
s, z = call("PATCH", f"/api/v1/zones/{zones['Workshop']['id']}/", {"hot_work_allowed": True}, token=admin)
check("Admin tags Workshop as hot-work area", s == 200 and z["hot_work_allowed"], s)
s, w1 = event("CAM-W", "SMOKE")
check("Smoke in tagged zone LOW and covered", s == 201 and w1["severity"] == "LOW" and w1["hot_work_covered"], w1.get("description"))

# --- Notification routing and zone rules -------------------------------------------------
rules = lst(call("GET", "/api/v1/alert-config/", token=admin)[1])
fall = next(r for r in rules if r["alert_type"] == "FALL" and r["zone"] is None)
s, r = call("PATCH", f"/api/v1/alert-config/{fall['id']}/", {"notify_roles": ["SAFETY_OFFICER"]}, token=admin)
check("Admin routes FALL notifications to Safety Officers", s == 200 and r["notify_roles"] == ["SAFETY_OFFICER"], r)
s, r = call("PATCH", f"/api/v1/alert-config/{fall['id']}/", {"notify_roles": ["SAFETY_OFFICER"]}, token=officer)
check("Officer cannot change routing", s == 403, s)
s, r = call("POST", "/api/v1/alert-config/", {"zone": zones["Bay B"]["id"], "alert_type": "INACTIVITY",
            "threshold_seconds": 120}, token=admin)
check("Zone-specific rule created through the API", s == 201, r)

# --- Shifts and monitoring windows -------------------------------------------------------
s, sh_b = call("POST", "/api/v1/shifts/", {"name": "Bay B day", "days_of_week": [0, 1, 2, 3, 4, 5, 6],
               "start_time": "00:00", "end_time": "00:01", "zone": zones["Bay B"]["id"]}, token=admin)
check("Admin creates a Bay B shift", s == 201, s)
s, r = event("CAM-A", "PPE_VIOLATION")
check("PPE in Bay A outside every shift not stored (202)", s == 202, r)
s, r = event("CAM-A", "FALL")
check("FALL in Bay A outside shifts still stored", s == 201, s)
s, sh_all = call("POST", "/api/v1/shifts/", {"name": "Whole site 24 h", "days_of_week": [0, 1, 2, 3, 4, 5, 6],
                 "start_time": "00:00", "end_time": "00:00", "break_threshold_minutes": 15}, token=admin)
check("Admin creates a 24-hour whole-site shift", s == 201 and sh_all.get("is_running"), sh_all)
s, r = event("CAM-A", "PPE_VIOLATION")
check("PPE in Bay A inside the shift stored", s == 201, s)
s, r = call("POST", "/api/v1/shifts/", {"name": "x", "days_of_week": [0]}, token=officer)
check("Officer cannot create shifts", s == 403, s)

# --- Attendance, breaks, zone utilisation, shift summary --------------------------------
s, worker = call("POST", "/api/workers/", {"name": "Ali E2E", "role": "Mason", "zone": zones["Bay A"]["id"]}, token=admin)
check("Worker registered", s == 201, s)
badge = call("GET", f"/api/workers/{worker['id']}/badge/", token=admin)[1]
code = badge["payload"].split(":", 1)[1]  # the QR payload is SSW1:<code>


def activity(kind, at):
    return call("POST", "/api/v1/camera-activity/", {"event_id": str(uuid.uuid4()), "camera_id": "CAM-A",
                "badge_code": code, "kind": kind, "occurred_at": iso(at)}, device=True)


t0 = now - timedelta(hours=3)
for m in range(0, 11, 5):
    activity("SIGHTING", t0 + timedelta(minutes=m))
subprocess.run(sys.argv[2:], check=True, capture_output=True)  # presence monitor --once closes the first session
t1 = now - timedelta(minutes=60)
for m in range(0, 61, 5):
    activity("SIGHTING", t1 + timedelta(minutes=m))
activity("IDLE_START", t1 + timedelta(minutes=10))
activity("IDLE_END", t1 + timedelta(minutes=30))
today = now.date().isoformat()
s, tl = call("GET", f"/api/v1/activity/timeline/?worker_id={worker['id']}&date={today}", token=officer)
kinds = sorted(b["kind"] for b in tl.get("breaks", []))
check("Timeline shows an away break and an idle break", s == 200 and "away" in kinds and "idle" in kinds,
      f"breaks={[(b['kind'], b['start'][11:16], b['end'][11:16] if b['end'] else None) for b in tl.get('breaks', [])]}, "
      f"break_minutes={tl.get('break_minutes')}")
s, zu = call("GET", f"/api/v1/activity/zone-utilisation/?start_date={today}&end_date={today}", token=officer)
bay_a = next((z for z in zu.get("zones", []) if z["zone_name"] == "Bay A"), {})
check("Zone utilisation reports Bay A worker-minutes", s == 200 and bay_a.get("worker_minutes", 0) > 0,
      f"Bay A {bay_a.get('worker_minutes')} min, {bay_a.get('workers')} worker(s)")
s, ss = call("GET", f"/api/v1/shifts/summary/?start_date={today}&end_date={today}", token=officer)
rows = ss if isinstance(ss, list) else ss.get("results", ss.get("runs", []))
run = next((r for r in rows if r["shift_name"] == "Whole site 24 h"), {})
check("Shift summary counts the worker, minutes, breaks and alerts", s == 200 and run.get("workers_present") == 1
      and run.get("break_minutes", 0) > 0 and run.get("alerts_total", 0) > 0,
      {k: run.get(k) for k in ("workers_present", "attended_minutes", "idle_minutes", "break_minutes", "alerts_total")})
check("Shift totals equal the timeline", run.get("break_minutes") == tl.get("break_minutes")
      and run.get("attended_minutes") == tl.get("on_site_minutes"),
      f"shift {run.get('attended_minutes')}/{run.get('break_minutes')} vs timeline {tl.get('on_site_minutes')}/{tl.get('break_minutes')}")

# --- Report with shift summaries ----------------------------------------------------------
s, pdf = call("POST", "/api/v1/reports/generate/", {"report_type": "COMPLIANCE", "file_format": "PDF",
              "date_from": today, "date_to": today}, token=officer, raw=True)
check("Safety-performance PDF generated", s in (200, 201), s)
if s in (200, 201):
    open("/private/tmp/claude-501/ss-report/e2e/compliance.pdf", "wb").write(pdf)
    text = subprocess.run(["pdftotext", "-layout", "/private/tmp/claude-501/ss-report/e2e/compliance.pdf", "-"],
                          capture_output=True, text=True).stdout
    open("/private/tmp/claude-501/ss-report/e2e/compliance.txt", "w").write(text)
    check("PDF contains the shift summary and breaks", "Shift Summar" in text and "Break" in text, f"{len(pdf)} bytes")

print(f"\n{sum(ok for _, ok, _ in log)}/{len(log)} checks passed")
json.dump(log, open("/private/tmp/claude-501/ss-report/e2e/result.json", "w"), indent=1, default=str)
