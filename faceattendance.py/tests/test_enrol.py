import enrol


def test_pose_bins_for_enrolment():
    assert enrol.pose_bin(0.0) == "centre"
    assert enrol.pose_bin(0.11) == "centre"
    assert enrol.pose_bin(-0.11) == "centre"
    assert enrol.pose_bin(0.3) == "turn_left"
    assert enrol.pose_bin(-0.3) == "turn_right"


def test_pose_between_bins_is_not_collected():
    assert enrol.pose_bin(0.18) is None
    assert enrol.pose_bin(-0.18) is None


def test_spread_picks_evenly_from_a_long_list():
    picked = enrol._spread(list(range(100)), 5)
    assert picked == [0, 20, 40, 60, 80]


def test_spread_keeps_a_short_list_unchanged():
    assert enrol._spread([1, 2, 3], 10) == [1, 2, 3]
    assert enrol._spread([], 10) == []


def test_enrolment_plan_collects_enough_samples():
    assert sum(count for _name, count, _hint in enrol.STEPS) >= enrol.MIN_SAMPLES
