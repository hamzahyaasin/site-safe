"""Per-worker activity built from ActivityLog: daily timelines, breaks and zone time.

A day runs midnight to midnight in the requested time zone. Intervals that
began before the day (a night shift, a long idle period) are clipped to its
start; intervals still open are clipped to now (today) or to the end of the
day (past days) and marked ``open``. Totals are computed from the clipped
intervals, so per-day figures add up across days.

Every figure (timelines, daily totals, zone utilisation, shift summaries in
``workers.shifts``) comes from ``window_activity``, which pairs the logs
and clips them to the window asked for, so they all reconcile.

Breaks (proposal §3.3.4) are derived here from the logs, not stored:

* **Idle break**: an idle period at least the break threshold long.
* **Away break**: a gap between two attendance sessions, at least the
  threshold long, where the worker's last sighting and their return both
  fall within one run of a shift that applies to them: they left site, or
  every camera's view, and came back during the same shift.

A shift applies to a worker when it covers the whole site or their
assigned zone. The threshold is that of the shift run under way (the
smallest, if several are); with no run, idle breaks use the default of
``Shift.DEFAULT_BREAK_MINUTES`` and there are no away breaks, since no
return is expected outside a shift. Length is judged on the whole interval
before clipping, so a break across midnight counts on both days. A session
only closes after ``CHECKOUT_AFTER_MINUTES`` without evidence, so a shorter
absence is never a gap. Idle breaks are also idle time; away breaks are
time off site, not part of time on site.

Zone visits placed by a simulated vest are listed with ``simulated`` set
and left out of zone minutes, like simulated alerts are left out of
reports.
"""

from collections import defaultdict, namedtuple
from datetime import datetime, time, timedelta, timezone as dt_tz

from django.utils import timezone

from .models import ActivityLog, Shift

A = ActivityLog.Action
# How far around a window to read logs: back, to know what was already open
# at its start; ahead, to know how long an interval open at its end lasted.
LOOKBACK = timedelta(days=2)
LOOKAHEAD = timedelta(days=1)

# One run of a shift: ``day`` is the site-local date it starts on.
Run = namedtuple("Run", "shift day start end")


def day_bounds(day, tz):
    """Local midnight to the next local midnight, in UTC (a DST day is 23 or 25 hours)."""
    start = datetime.combine(day, time.min, tzinfo=tz)
    end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=tz)
    return start.astimezone(dt_tz.utc), end.astimezone(dt_tz.utc)


def _iso(dt):
    return dt.isoformat() if dt else None


def _pairs(logs, open_action, close_action, now, key=lambda log: None):
    """Pair open/close actions (per ``key``) into whole intervals ``(begin, end, unclosed, first_log)``.

    An interval with no close yet is ``unclosed`` and ends at ``now``.
    """
    opened = {}
    out = []
    for log in logs:
        k = key(log)
        if log.action == open_action:
            opened.setdefault(k, (log.timestamp, log))
        elif log.action == close_action and k in opened:
            began, first = opened.pop(k)
            out.append((began, log.timestamp, False, first))
    for began, first in opened.values():
        out.append((began, max(began, now), True, first))
    return sorted(out, key=lambda iv: iv[0])


def _clip(intervals, start, cap):
    """Intervals within [start, cap); ``open`` when one carries on past ``cap``."""
    out = []
    for begin, end, unclosed, *rest in intervals:
        b, e = max(begin, start), min(end, cap)
        if e > b:
            out.append((b, e, unclosed or end > cap, *rest))
    return sorted(out, key=lambda iv: iv[0])


def minutes(intervals):
    return round(sum((end - begin).total_seconds() for begin, end, *_ in intervals) / 60, 1)


def active_shifts():
    return list(Shift.objects.filter(is_active=True).select_related("zone"))


def shifts_for(worker, shifts):
    """The shifts that apply to ``worker``: whole-site ones and those for their assigned zone."""
    return [s for s in shifts if s.zone_id is None or s.zone_id == worker.zone_id]


def shift_runs(shifts, start, end):
    """Runs of ``shifts`` overlapping [start, end), earliest first."""
    runs = [Run(s, day, b, f) for s in shifts for day, b, f in s.occurrences(start, end)]
    return sorted(runs, key=lambda r: (r.start, r.shift.pk))


def _strictest(runs):
    return min(runs, key=lambda r: r.shift.break_threshold_minutes, default=None)


def _breaks(sessions, idle, runs):
    """Whole break intervals ``(begin, end, unclosed, kind, run)`` from whole sessions and idle periods."""
    out = []
    for begin, end, unclosed, _ in idle:
        run = _strictest(r for r in runs if r.start <= begin < r.end)
        limit = run.shift.break_threshold_minutes if run else Shift.DEFAULT_BREAK_MINUTES
        if end - begin >= timedelta(minutes=limit):
            out.append((begin, end, unclosed, "idle", run))
    for (_, left, unclosed, _), (back, *_) in zip(sessions, sessions[1:]):
        if unclosed or back <= left:
            continue
        run = _strictest(r for r in runs if r.start <= left and back <= r.end)
        if run and back - left >= timedelta(minutes=run.shift.break_threshold_minutes):
            out.append((left, back, False, "away", run))
    return sorted(out, key=lambda iv: iv[0])


def fetch_logs(start, end, workers=None):
    """{worker_id: logs, oldest first} with everything needed to describe [start, end)."""
    qs = ActivityLog.objects.filter(timestamp__gte=start - LOOKBACK, timestamp__lt=end + LOOKAHEAD)
    if workers is not None:
        qs = qs.filter(worker__in=workers)
    out = defaultdict(list)
    for log in qs.select_related("zone").order_by("timestamp", "id"):
        out[log.worker_id].append(log)
    return out


def window_activity(worker, logs, start, end, now, shifts):
    """``worker``'s sessions, idle periods, zone visits and breaks within [start, end).

    ``logs`` are the worker's logs oldest first, covering at least
    ``LOOKBACK`` before ``start`` to ``LOOKAHEAD`` after ``end`` (wider is
    fine: only that span is used, so every window is computed alike).
    ``shifts`` are the active shifts; those applying to the worker set break
    thresholds. Intervals are clipped to [start, min(end, now)); ``runs``
    are the applying shift runs overlapping the window, unclipped.
    """
    cap = min(end, now)
    logs = [log for log in logs if start - LOOKBACK <= log.timestamp < end + LOOKAHEAD]
    sessions = _pairs(logs, A.CHECK_IN, A.CHECK_OUT, now)
    idle = _pairs(logs, A.IDLE_START, A.IDLE_END, now)
    zones = _pairs(logs, A.ZONE_ENTER, A.ZONE_EXIT, now, key=lambda log: log.zone_id)
    runs = shift_runs(shifts_for(worker, shifts), start - LOOKBACK, end + LOOKAHEAD)
    return {
        "sessions": _clip(sessions, start, cap),
        "idle": _clip(idle, start, cap),
        "zones": _clip(zones, start, cap),
        "breaks": _clip(_breaks(sessions, idle, runs), start, cap),
        "runs": [r for r in runs if r.start < end and r.end > start],
    }


def is_simulated(log):
    return bool((log.metadata or {}).get("simulated"))


def build_timeline(worker, day, tz, now=None, logs=None, shifts=None):
    """One worker's day. ``logs`` ({worker_id: logs} from ``fetch_logs``) and
    ``shifts`` can be passed in when many timelines are built at once."""
    now = now or timezone.now()
    start, end = day_bounds(day, tz)
    if logs is None:
        logs = fetch_logs(start, end, [worker])
    if shifts is None:
        shifts = active_shifts()
    w = window_activity(worker, logs.get(worker.pk, []), start, end, now, shifts)

    zone_minutes = {}
    for begin, finish, _, first in w["zones"]:
        if is_simulated(first):
            continue
        name = first.zone.name if first.zone_id else "Unknown zone"
        zone_minutes[name] = round(zone_minutes.get(name, 0) + (finish - begin).total_seconds() / 60, 1)

    in_day = [log for log in logs.get(worker.pk, []) if start <= log.timestamp < end]
    check_ins = [log.timestamp for log in in_day if log.action == A.CHECK_IN]
    check_outs = [log.timestamp for log in in_day if log.action == A.CHECK_OUT]
    sources = sorted({(log.metadata or {}).get("source") for log in in_day if (log.metadata or {}).get("source")})

    return {
        "worker": worker.pk,
        "worker_name": worker.name,
        "date": day.isoformat(),
        "timezone": str(tz),
        "sessions": [{"start": _iso(b), "end": _iso(e), "open": o} for b, e, o, _ in w["sessions"]],
        "idle": [{"start": _iso(b), "end": _iso(e), "open": o} for b, e, o, _ in w["idle"]],
        "breaks": [
            {
                "start": _iso(b),
                "end": _iso(e),
                "open": o,
                "kind": kind,
                "shift": run.shift.pk if run else None,
                "shift_name": run.shift.name if run else None,
                "threshold_minutes": run.shift.break_threshold_minutes if run else Shift.DEFAULT_BREAK_MINUTES,
            }
            for b, e, o, kind, run in w["breaks"]
        ],
        "zones": [
            {
                "zone": f.zone_id,
                "zone_name": f.zone.name if f.zone_id else None,
                "start": _iso(b),
                "end": _iso(e),
                "open": o,
                "simulated": is_simulated(f),
            }
            for b, e, o, f in w["zones"]
        ],
        # Runs of the shifts that apply to this worker, clipped to the day.
        "shifts": [
            {
                "shift": r.shift.pk,
                "shift_name": r.shift.name,
                "zone": r.shift.zone_id,
                "start": _iso(max(r.start, start)),
                "end": _iso(min(r.end, end)),
            }
            for r in w["runs"]
        ],
        "first_check_in": _iso(min(check_ins)) if check_ins else None,
        "last_check_out": _iso(max(check_outs)) if check_outs else None,
        "on_site_minutes": minutes(w["sessions"]),
        "idle_minutes": minutes(w["idle"]),
        "break_minutes": minutes(w["breaks"]),
        "zone_minutes": zone_minutes,
        "evidence_sources": sources,
        "has_activity": bool(w["sessions"] or w["idle"] or w["zones"]),
    }


def daily_timelines(first, last, tz, now=None):
    """Timelines with activity for every worker and day from ``first`` to ``last``, by worker name then day."""
    from .models import Worker

    now = now or timezone.now()
    start, end = day_bounds(first, tz)[0], day_bounds(last, tz)[1]
    logs = fetch_logs(start, end)
    shifts = active_shifts()
    out = []
    for worker in Worker.objects.filter(pk__in=list(logs)).select_related("zone").order_by("name", "pk"):
        day = first
        while day <= last:
            t = build_timeline(worker, day, tz, now, logs, shifts)
            if t["has_activity"]:
                out.append(t)
            day += timedelta(days=1)
    return out


def zone_utilisation(first, last, tz, now=None):
    """Worker-minutes each zone held over the days ``first`` to ``last`` in ``tz``.

    Summed from the same zone visits, clipped day by day, as the workers'
    daily timelines. Simulated visits are left out; time in a zone that has
    since been deleted is returned as ``unknown_zone_minutes``.
    """
    from django.db.models import Q

    from sitemap.models import Zone

    from .models import Worker

    now = now or timezone.now()
    logs = fetch_logs(day_bounds(first, tz)[0], day_bounds(last, tz)[1])
    seconds = defaultdict(float)
    workers = defaultdict(set)
    for worker in Worker.objects.filter(pk__in=list(logs)):
        day = first
        while day <= last:
            start, end = day_bounds(day, tz)
            for begin, finish, _, first_log in window_activity(worker, logs[worker.pk], start, end, now, [])["zones"]:
                if not is_simulated(first_log):
                    seconds[first_log.zone_id] += (finish - begin).total_seconds()
                    workers[first_log.zone_id].add(worker.pk)
            day += timedelta(days=1)
    unknown = seconds.pop(None, 0.0)
    total = sum(seconds.values()) + unknown
    zones = Zone.objects.filter(Q(pk__in=list(seconds)) | Q(is_active=True)).order_by("name", "pk")
    return {
        "start_date": first.isoformat(),
        "end_date": last.isoformat(),
        "timezone": str(tz),
        "total_worker_minutes": round(total / 60, 1),
        "unknown_zone_minutes": round(unknown / 60, 1),
        "zones": [
            {
                "zone": zone.pk,
                "zone_name": zone.name,
                "risk_level": zone.risk_level,
                "is_active": zone.is_active,
                "worker_minutes": round(seconds.get(zone.pk, 0.0) / 60, 1),
                "workers": len(workers.get(zone.pk, ())),
                # Of all recorded worker-minutes in the period.
                "share": round(seconds.get(zone.pk, 0.0) / total, 4) if total else 0.0,
            }
            for zone in zones
        ],
    }
