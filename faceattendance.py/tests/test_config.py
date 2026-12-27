import config


def test_env_int_reads_a_valid_number(monkeypatch):
    monkeypatch.setenv("FA_TEST_NUMBER", "25")
    assert config.env_int("FA_TEST_NUMBER", 10) == 25


def test_env_helpers_fall_back_on_bad_or_missing_values(monkeypatch):
    monkeypatch.setenv("FA_TEST_NUMBER", "not-a-number")
    assert config.env_int("FA_TEST_NUMBER", 10) == 10
    assert config.env_float("FA_TEST_NUMBER", 0.45) == 0.45
    monkeypatch.delenv("FA_TEST_NUMBER")
    assert config.env_int("FA_TEST_NUMBER", 7) == 7


def test_defaults_are_sensible():
    assert 0 < config.MATCH_THRESHOLD < 1
    assert 0 <= config.MATCH_MARGIN < 0.5
    assert config.LATE_AFTER_MIN >= 0
    assert 0 < config.MIN_PERCENT <= 100


def test_working_folders_live_next_to_the_program():
    for folder in (config.DATA_DIR, config.MODELS_DIR, config.EXPORT_DIR, config.LOG_DIR, config.BACKUP_DIR):
        assert folder.startswith(config.BASE_DIR)
