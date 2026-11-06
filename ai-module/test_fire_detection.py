"""Fire/smoke confirmation: persistence, gap tolerance, latching, re-arming and growth."""

from __future__ import annotations

import unittest

import fire_detection as fd
import inference

AREA = 640 * 480
BIG = (100.0, 100.0, 200.0, 220.0)


def run(tracker, frames):
    """frames: list of (t, detections). Returns all events."""
    events = []
    for t, dets in frames:
        events += tracker.update(dets, AREA, now=t)
    return events


class FireTrackerTests(unittest.TestCase):
    def test_single_frame_flash_is_ignored(self):
        t = fd.FireTracker(persistence_seconds=2)
        self.assertEqual(run(t, [(0, [("fire", 0.9, BIG)]), (0.5, []), (2.0, []), (3.0, [])]), [])

    def test_sustained_fire_confirms_once(self):
        t = fd.FireTracker(persistence_seconds=2)
        frames = [(i * 0.5, [("fire", 0.6 + i * 0.01, BIG)]) for i in range(20)]
        events = run(t, frames)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["class"], "fire")
        self.assertGreaterEqual(events[0]["seen_seconds"], 2)
        self.assertAlmostEqual(events[0]["confidence"], 0.6 + 4 * 0.01, places=3)

    def test_short_gaps_tolerated_long_gap_restarts(self):
        t = fd.FireTracker(persistence_seconds=2, max_gap_seconds=1)
        # flicker with 0.5s gaps still confirms
        self.assertEqual(len(run(t, [(0, [("fire", 0.8, BIG)]), (0.5, []), (1.0, [("fire", 0.8, BIG)]), (2.0, [("fire", 0.8, BIG)])])), 1)
        t2 = fd.FireTracker(persistence_seconds=2, max_gap_seconds=1)
        # a 1.5s gap restarts the clock
        self.assertEqual(run(t2, [(0, [("fire", 0.8, BIG)]), (1.5, [("fire", 0.8, BIG)]), (3.0, [])]), [])

    def test_rearms_only_after_scene_clear(self):
        t = fd.FireTracker(persistence_seconds=1, clear_seconds=10)
        burn = [(i, [("fire", 0.8, BIG)]) for i in range(5)]
        self.assertEqual(len(run(t, burn)), 1)
        # brief disappearance does not re-alert
        self.assertEqual(run(t, [(6, []), (8, [("fire", 0.8, BIG)]), (9.5, [("fire", 0.8, BIG)])]), [])
        # clear for 10s, then a new fire alerts again
        again = run(t, [(12, []), (20, []), (21, [("fire", 0.8, BIG)]), (21.6, [("fire", 0.8, BIG)]), (22.2, [("fire", 0.8, BIG)])])
        self.assertEqual([e["class"] for e in again], ["fire"])

    def test_fire_and_smoke_independent(self):
        t = fd.FireTracker(persistence_seconds=1)
        both = lambda fire_name: [("smoke", 0.5, BIG), (fire_name, 0.7, BIG)]  # noqa: E731
        events = run(t, [(0, both("Fire")), (0.6, both("flame")), (1.2, both("fire"))])
        self.assertEqual(sorted(e["class"] for e in events), ["fire", "smoke"])

    def test_tiny_boxes_and_other_classes_ignored(self):
        t = fd.FireTracker(persistence_seconds=1)
        tiny = (0.0, 0.0, 5.0, 5.0)
        self.assertEqual(run(t, [(0, [("fire", 0.9, tiny), ("person", 0.9, BIG)]), (2, [("fire", 0.9, tiny)])]), [])

    def test_payload(self):
        event = {"class": "smoke", "confidence": 0.71234, "seen_seconds": 2.4, "box": BIG, "box_fraction": 0.04}
        p = fd.alert_payload(event, "CAM-02")
        self.assertEqual((p["alert_type"], p["severity"], p["confidence"]), ("SMOKE", "HIGH", 0.7123))
        self.assertIn("Smoke detected for 2.4s", p["description"])
        self.assertFalse(p["growing"])
        self.assertFalse(p["escalation"])
        self.assertNotIn("growth_ratio", p)

    def test_growing_payload(self):
        event = {
            "class": "fire", "confidence": 0.8, "seen_seconds": 9.0, "box": BIG, "box_fraction": 0.1,
            "growing": True, "growth_ratio": 1.83456, "escalation": True,
        }
        p = fd.alert_payload(event, "CAM-02")
        self.assertEqual((p["alert_type"], p["growing"], p["growth_ratio"]), ("FIRE", True, 1.835))
        self.assertTrue(p["escalation"])
        self.assertIn("Fire growing after it was first reported", p["description"])
        self.assertIn("flame area up 83%", p["description"])


def box_of(fraction):
    """A square box covering ``fraction`` of the 640x480 frame."""
    side = (fraction * AREA) ** 0.5
    return (10.0, 10.0, 10.0 + side, 10.0 + side)


def samples(fractions, start=0.0, step=0.2):
    """One fire-model sample per ``step`` seconds (every 5th frame at 25 fps)."""
    return [(start + i * step, [("fire", 0.8, box_of(f))]) for i, f in enumerate(fractions)]


class FireGrowthTests(unittest.TestCase):
    def test_steady_flame_never_grows(self):
        t = fd.FireTracker(persistence_seconds=2)
        # A welding torch: about 1% of the frame, flickering +-30% every sample.
        events = run(t, samples([0.01 * (1.3 if i % 2 else 0.7) for i in range(120)]))
        self.assertEqual(len(events), 1)
        self.assertFalse(events[0]["growing"])
        self.assertFalse(events[0]["escalation"])

    def test_fire_growing_from_the_start_is_reported_growing_once(self):
        t = fd.FireTracker(persistence_seconds=5)
        # Area grows 10% per sample; confirmation at 5 s is the 26th sample,
        # by when the window is long enough to measure growth.
        events = run(t, samples([0.005 * 1.1**i for i in range(40)]))
        self.assertEqual(len(events), 1)
        self.assertTrue(events[0]["growing"])
        self.assertGreater(events[0]["growth_ratio"], 1.5)
        self.assertFalse(events[0]["escalation"])

    def test_fire_that_starts_growing_later_escalates_once(self):
        t = fd.FireTracker(persistence_seconds=2)
        steady = [0.01] * 40
        spreading = [0.01 * 1.05**i for i in range(1, 60)]
        events = run(t, samples(steady + spreading))
        self.assertEqual([e["escalation"] for e in events], [False, True])
        first, escalation = events
        self.assertFalse(first["growing"])
        self.assertTrue(escalation["growing"])
        self.assertGreater(escalation["growth_ratio"], 1.5)
        self.assertGreater(escalation["flame_fraction"], 0.015)
        self.assertEqual(escalation["class"], "fire")

    def test_growth_needs_more_than_the_threshold(self):
        # +40% across the window is not growth; +60% is.
        t = fd.FireTracker(persistence_seconds=1)
        self.assertEqual([e["escalation"] for e in run(t, samples([0.01] * 20 + [0.014] * 30))], [False])
        t = fd.FireTracker(persistence_seconds=1)
        self.assertEqual([e["escalation"] for e in run(t, samples([0.01] * 20 + [0.016] * 30))], [False, True])

    def test_growth_measured_within_the_rolling_window(self):
        # 1% growth per sample is 35% across 30 samples: never "growing", even
        # though the fire ends far larger than it started.
        t = fd.FireTracker(persistence_seconds=1)
        events = run(t, samples([0.01 * 1.01**i for i in range(200)]))
        self.assertEqual(len(events), 1)
        self.assertFalse(events[0]["growing"])

    def test_gap_restarts_growth_measurement(self):
        t = fd.FireTracker(persistence_seconds=1, max_gap_seconds=1, clear_seconds=30)
        before = samples([0.01] * 20)
        # The camera loses the flame for 5 s, then sees it at 2x: not measured
        # as growth, because the window restarts after a gap.
        after = samples([0.02] * 25, start=10.0)
        self.assertEqual([e["escalation"] for e in run(t, before + after)], [False])

    def test_smoke_spreading_does_not_escalate(self):
        t = fd.FireTracker(persistence_seconds=1)
        frames = [(i * 0.2, [("smoke", 0.7, box_of(0.01 * 1.1**i))]) for i in range(60)]
        events = run(t, frames)
        self.assertEqual([(e["class"], e["growing"]) for e in events], [("smoke", False)])

    def test_rearmed_fire_can_escalate_again(self):
        t = fd.FireTracker(persistence_seconds=5, clear_seconds=5)
        grow = [0.005 * 1.1**i for i in range(30)]
        first = run(t, samples(grow))
        second = run(t, [(20.0, []), (30.0, [])] + samples(grow, start=40.0))
        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 1)
        self.assertTrue(second[0]["growing"])

    def test_overlapping_boxes_count_once(self):
        a = (0.0, 0.0, 100.0, 100.0)
        b = (50.0, 0.0, 150.0, 100.0)
        self.assertEqual(fd._union_area([a, b]), 15000.0)
        self.assertEqual(fd._union_area([a, a]), 10000.0)
        self.assertEqual(fd._union_area([a, (200.0, 200.0, 210.0, 210.0)]), 10100.0)

    def test_split_flame_is_not_growth(self):
        # The detector splitting one flame into two overlapping boxes must not
        # double its measured area.
        t = fd.FireTracker(persistence_seconds=1)
        whole = (100.0, 100.0, 180.0, 180.0)
        halves = [("fire", 0.8, (100.0, 100.0, 170.0, 180.0)), ("fire", 0.8, (110.0, 100.0, 180.0, 180.0))]
        frames = [(i * 0.2, [("fire", 0.8, whole)]) for i in range(15)]
        frames += [(3.0 + i * 0.2, halves) for i in range(30)]
        self.assertEqual([e["escalation"] for e in run(t, frames)], [False])

    def test_invalid_growth_settings(self):
        with self.assertRaises(ValueError):
            fd.FireTracker(growth_window=15)
        with self.assertRaises(ValueError):
            fd.FireTracker(growth_ratio=1.0)

    def test_cli_flags(self):
        import sys
        from unittest.mock import patch

        with patch.object(sys, "argv", ["inference.py", "--fire-conf", "0.6", "--no-fire"]):
            args = inference.parse_args()
        self.assertEqual((args.fire_conf, args.no_fire), (0.6, True))


if __name__ == "__main__":
    unittest.main()
