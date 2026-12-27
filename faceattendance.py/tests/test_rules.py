from datetime import datetime, timedelta

import numpy as np

import rules


def unit(*values):
    v = np.array(values, dtype=np.float32)
    return v / np.linalg.norm(v)


def test_status_present_then_late():
    start = datetime(2026, 1, 5, 9, 0)
    assert rules.status_for(start, start + timedelta(minutes=10), 10) == "Present"
    assert rules.status_for(start, start + timedelta(minutes=10, seconds=1), 10) == "Late"


def test_percentages_count_late_as_attended_and_skip_excused():
    rows = [("1", "A", "Present"), ("1", "A", "Late"), ("1", "A", "Absent"), ("1", "A", "Excused"),
            ("2", "B", "Absent")]
    result = rules.student_percentages(rows)
    assert result["1"] == ("A", 2, 3, 66.7)
    assert result["2"] == ("B", 0, 1, 0.0)


def test_student_with_only_excused_has_no_percentage():
    assert rules.student_percentages([("1", "A", "Excused")])["1"][3] is None


def test_below_threshold_sorted_lowest_first():
    pct = rules.student_percentages([("1", "A", "Present"), ("2", "B", "Absent"),
                                     ("3", "C", "Present"), ("3", "C", "Absent")])
    low = rules.below_threshold(pct, 75)
    assert [r[0] for r in low] == ["2", "3"]


def test_identify_accepts_clear_match():
    templates = {"1": np.vstack([unit(1, 0, 0)] * 3), "2": np.vstack([unit(0, 1, 0)] * 3)}
    sid, best, second = rules.identify(templates, unit(1, 0.05, 0), 0.45, 0.08)
    assert sid == "1" and best > 0.9 and second < 0.2


def test_identify_rejects_stranger():
    templates = {"1": np.vstack([unit(1, 0, 0)]), "2": np.vstack([unit(0, 1, 0)])}
    assert rules.identify(templates, unit(0, 0, 1), 0.45, 0.08)[0] is None


def test_identify_rejects_ambiguous_face():
    templates = {"1": np.vstack([unit(1, 0.05, 0)]), "2": np.vstack([unit(1, -0.05, 0)])}
    assert rules.identify(templates, unit(1, 0, 0), 0.45, 0.08)[0] is None


def test_identify_with_no_templates():
    assert rules.identify({}, unit(1, 0, 0), 0.45, 0.08) == (None, 0.0, 0.0)


def test_yaw_from_landmarks():
    straight = np.array([[40, 50], [80, 50], [60, 70], [45, 90], [75, 90]], dtype=float)
    turned = straight.copy()
    turned[2][0] = 72
    assert abs(rules.yaw_from_landmarks(straight)) < 0.01
    assert rules.yaw_from_landmarks(turned) > 0.25
    assert rules.yaw_from_landmarks(np.zeros((5, 2))) == 0.0


def test_liveness_static_photo_fails_moving_head_passes():
    still = rules.LivenessTracker()
    assert not any(still.update("s", t, 0.01 + 0.005 * (t % 2)) for t in range(10))
    moving = rules.LivenessTracker()
    results = [moving.update("s", t * 0.5, y) for t, y in enumerate([0.0, 0.1, 0.2, 0.3])]
    assert results[-1] is True


def test_liveness_forgets_old_movement():
    tracker = rules.LivenessTracker(window=5.0)
    tracker.update("s", 0, -0.2)
    tracker.update("s", 1, 0.2)
    assert tracker.update("s", 20, 0.0) is False     # the earlier turn is outside the window
