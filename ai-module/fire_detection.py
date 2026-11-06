"""Fire and smoke confirmation for the camera pipeline.

A detector flags fire or smoke per frame; flames flicker and reflections
cause single-frame false positives, so an event is confirmed only when the
class keeps appearing for ``persistence_seconds`` with at most short gaps.
After an alert the class is latched: it re-arms only once the scene has been
clear for ``clear_seconds``, so a burning area raises one alert, not one per
frame, and a new fire after it is out raises a new one.

Growth: a welding torch is a small, steady flame; an uncontrolled fire
spreads. While fire is in view the tracker keeps the flame area (union of the
fire boxes, as a fraction of the frame) of the last ``growth_window`` samples.
It is growing when the area has risen by more than ``growth_ratio`` - 1 (50%
by default) across that window. Growth is reported on the event (``growing``,
``growth_ratio``), and a fire that starts growing after it was first reported
raises one further ``escalation`` event, so a fire first seen as permitted hot
work is re-raised once it spreads.

Severity is decided by the server from hot-work permits and growth; the
camera reports what it saw and how confident it was.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from statistics import median

CLASSES = ("fire", "smoke")
DEFAULT_CONF = 0.45
DEFAULT_PERSISTENCE_SECONDS = 2.0
DEFAULT_MAX_GAP_SECONDS = 1.0
DEFAULT_CLEAR_SECONDS = 30.0
DEFAULT_MIN_BOX_FRACTION = 0.0005  # ignore specks smaller than 0.05% of the frame
# The proposal specifies growth "over a rolling window of 30 frames". The fire
# model runs on every FIRE_FRAME_INTERVAL-th frame (5, see inference.py), so
# the window is 30 fire-model samples: about 150 camera frames, 5-6 s at
# 25-30 fps, long enough for real spread to show and to smooth flicker.
DEFAULT_GROWTH_WINDOW = 30
DEFAULT_GROWTH_RATIO = 1.5  # area up by more than 50% across the window
# Flames flicker, so the window's start and end areas are each the median of
# this many samples (a third of the default window) rather than one sample: a
# torch flickering between two sizes, or a one-sample reflection, then does
# not read as growth. Growth is measured once the window holds twice this many
# samples; a rise within fewer than 30 samples is still a rise within the window.
GROWTH_SMOOTHING = 10
# Only flame growth escalates; smoke drifts and spreads without the fire doing so.
GROWTH_CLASSES = frozenset({"fire"})


def normalise_class(name: str) -> str | None:
    n = name.strip().lower()
    if "fire" in n or "flame" in n:
        return "fire"
    if "smoke" in n:
        return "smoke"
    return None


@dataclass
class _State:
    first_seen: float | None = None
    last_seen: float | None = None
    peak_conf: float = 0.0
    largest_box: tuple[float, float, float, float] | None = None
    latched: bool = False
    # Flame area (fraction of the frame) of recent samples in which the class was seen.
    areas: deque = field(default_factory=deque)
    escalated: bool = False  # growth already reported for this latched event


class FireTracker:
    def __init__(
        self,
        persistence_seconds: float = DEFAULT_PERSISTENCE_SECONDS,
        max_gap_seconds: float = DEFAULT_MAX_GAP_SECONDS,
        clear_seconds: float = DEFAULT_CLEAR_SECONDS,
        min_box_fraction: float = DEFAULT_MIN_BOX_FRACTION,
        growth_window: int = DEFAULT_GROWTH_WINDOW,
        growth_ratio: float = DEFAULT_GROWTH_RATIO,
    ):
        if persistence_seconds <= 0:
            raise ValueError("persistence_seconds must be greater than zero")
        if growth_window < 2 * GROWTH_SMOOTHING:
            raise ValueError(f"growth_window must be at least {2 * GROWTH_SMOOTHING} samples")
        if growth_ratio <= 1:
            raise ValueError("growth_ratio must be greater than one")
        self.persistence_seconds = persistence_seconds
        self.max_gap_seconds = max_gap_seconds
        self.clear_seconds = clear_seconds
        self.min_box_fraction = min_box_fraction
        self.growth_window = growth_window
        self.growth_ratio = growth_ratio
        self.states = {c: _State() for c in CLASSES}

    def reset(self) -> None:
        self.states = {c: _State() for c in CLASSES}

    def update(
        self,
        detections: list[tuple[str, float, tuple[float, float, float, float]]],
        frame_area: float,
        now: float,
    ) -> list[dict]:
        """Feed one sampled frame's (class, conf, box) detections; return confirmed events.

        An event is either the first confirmation of a class (``escalation``
        False) or, for fire, the one later report that a confirmed fire has
        started growing (``escalation`` True).
        """
        seen: dict[str, tuple[float, tuple]] = {}
        boxes: dict[str, list[tuple]] = {}
        for name, conf, box in detections:
            cls = normalise_class(name)
            if cls is None:
                continue
            area = _area(box)
            if frame_area > 0 and area / frame_area < self.min_box_fraction:
                continue
            boxes.setdefault(cls, []).append(box)
            if cls not in seen or conf > seen[cls][0]:
                seen[cls] = (conf, box)

        events = []
        for cls, state in self.states.items():
            if cls in seen:
                conf, box = seen[cls]
                if state.last_seen is None or now - state.last_seen > self.max_gap_seconds:
                    # Growth is measured over continuous observation only.
                    state.areas.clear()
                    if not state.latched:
                        state.first_seen, state.peak_conf, state.largest_box = now, 0.0, None
                state.last_seen = now
                if conf > state.peak_conf:
                    state.peak_conf = conf
                if state.largest_box is None or _area(box) > _area(state.largest_box):
                    state.largest_box = box
                if cls in GROWTH_CLASSES and frame_area > 0:
                    state.areas.append(min(1.0, _union_area(boxes[cls]) / frame_area))
                    while len(state.areas) > self.growth_window:
                        state.areas.popleft()
                ratio = self._growth(state)
                growing = ratio is not None and ratio > self.growth_ratio
                if not state.latched and now - state.first_seen >= self.persistence_seconds:
                    state.latched = True
                    state.escalated = growing
                    events.append(self._event(cls, state, now, frame_area, ratio, growing, escalation=False))
                elif state.latched and growing and not state.escalated:
                    state.escalated = True
                    events.append(self._event(cls, state, now, frame_area, ratio, growing, escalation=True))
            elif state.last_seen is not None:
                gap = now - state.last_seen
                if state.latched and gap >= self.clear_seconds:
                    self.states[cls] = _State()  # scene clear: re-arm
                elif not state.latched and gap > self.max_gap_seconds:
                    self.states[cls] = _State()  # candidate broke off before confirming
        return events

    def _growth(self, state: _State) -> float | None:
        """Ratio of the window's latest flame area to its earliest, or None if too few samples."""
        if len(state.areas) < 2 * GROWTH_SMOOTHING:
            return None
        samples = list(state.areas)
        start = median(samples[:GROWTH_SMOOTHING])
        end = median(samples[-GROWTH_SMOOTHING:])
        return end / start if start > 0 else None

    def _event(self, cls, state, now, frame_area, ratio, growing, escalation) -> dict:
        return {
            "class": cls,
            "confidence": state.peak_conf,
            "seen_seconds": now - state.first_seen,
            "box": state.largest_box,
            "box_fraction": _area(state.largest_box) / frame_area if frame_area else 0.0,
            "growing": growing,
            "growth_ratio": ratio,
            "flame_fraction": state.areas[-1] if state.areas else None,
            "escalation": escalation,
        }


def _area(box) -> float:
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def _union_area(boxes) -> float:
    """Area covered by the boxes together; overlapping boxes on one flame count once."""
    if len(boxes) == 1:
        return _area(boxes[0])
    xs = sorted({b[0] for b in boxes} | {b[2] for b in boxes})
    ys = sorted({b[1] for b in boxes} | {b[3] for b in boxes})
    total = 0.0
    for x1, x2 in zip(xs, xs[1:]):
        for y1, y2 in zip(ys, ys[1:]):
            if any(b[0] <= x1 and x2 <= b[2] and b[1] <= y1 and y2 <= b[3] for b in boxes):
                total += (x2 - x1) * (y2 - y1)
    return total


def describe(event: dict) -> str:
    what = "Fire" if event["class"] == "fire" else "Smoke"
    if event.get("escalation"):
        text = f"{what} growing after it was first reported, seen for {event['seen_seconds']:.1f}s in camera view"
    else:
        text = f"{what} detected for {event['seen_seconds']:.1f}s in camera view"
    text += f" (peak conf {event['confidence']:.2f}, {event['box_fraction'] * 100:.1f}% of frame)"
    if event.get("growing"):
        text += f"; flame area up {(event['growth_ratio'] - 1) * 100:.0f}% across the growth window"
    return text


def alert_payload(event: dict, camera_id: str) -> dict:
    payload = {
        "alert_type": "FIRE" if event["class"] == "fire" else "SMOKE",
        # Provisional: the server sets the final severity from hot-work
        # permits and growth.
        "severity": "CRITICAL" if event["class"] == "fire" else "HIGH",
        "description": describe(event),
        "camera_id": camera_id,
        "confidence": round(float(event["confidence"]), 4),
        "growing": bool(event.get("growing")),
        # A follow-up to an alert already sent for this fire; the server
        # stores it only if that alert was covered by hot work.
        "escalation": bool(event.get("escalation")),
    }
    if event.get("growth_ratio") is not None:
        payload["growth_ratio"] = round(float(event["growth_ratio"]), 3)
    return payload
