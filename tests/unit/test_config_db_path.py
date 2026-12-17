"""Tests for the database path setting in config.py."""

import pytest

import config


def test_default_path_is_inside_the_project_data_folder(monkeypatch):
    monkeypatch.delenv("ECODUSK_DB_PATH", raising=False)
    expected = config.PROJECT_ROOT / "data" / "ecodusk_audit.db"
    assert config.get_db_path() == expected


def test_relative_path_resolves_against_project_root(monkeypatch):
    monkeypatch.setenv("ECODUSK_DB_PATH", "data/custom.db")
    expected = config.PROJECT_ROOT / "data" / "custom.db"
    assert config.get_db_path() == expected


def test_relative_path_ignores_the_current_folder(monkeypatch, tmp_path):
    monkeypatch.setenv("ECODUSK_DB_PATH", "data/custom.db")
    before = config.get_db_path()
    monkeypatch.chdir(tmp_path)
    after = config.get_db_path()
    assert before == after
    assert config.PROJECT_ROOT in after.parents


def test_absolute_path_is_used_as_supplied(monkeypatch, tmp_path):
    target = tmp_path / "somewhere" / "x.db"
    monkeypatch.setenv("ECODUSK_DB_PATH", str(target))
    assert config.get_db_path() == target.resolve()


def test_spaces_in_the_path_are_allowed(monkeypatch):
    monkeypatch.setenv("ECODUSK_DB_PATH", "data/my folder/x.db")
    expected = config.PROJECT_ROOT / "data" / "my folder" / "x.db"
    assert config.get_db_path() == expected


@pytest.mark.parametrize("bad_value", ["", "   "])
def test_empty_path_is_rejected(monkeypatch, bad_value):
    monkeypatch.setenv("ECODUSK_DB_PATH", bad_value)
    with pytest.raises(config.ConfigError):
        config.get_db_path()


@pytest.mark.parametrize("bad_value", ["data/a\x07b.db", "data/a\x1fb.db"])
def test_control_characters_are_rejected(monkeypatch, bad_value):
    monkeypatch.setenv("ECODUSK_DB_PATH", bad_value)
    with pytest.raises(config.ConfigError):
        config.get_db_path()


def test_getting_the_path_creates_nothing(monkeypatch, tmp_path):
    target = tmp_path / "not" / "created" / "x.db"
    monkeypatch.setenv("ECODUSK_DB_PATH", str(target))
    config.get_db_path()
    assert not (tmp_path / "not").exists()


def test_error_message_does_not_contain_the_value(monkeypatch):
    monkeypatch.setenv("ECODUSK_DB_PATH", "\x07secretdir")
    with pytest.raises(config.ConfigError) as exc_info:
        config.get_db_path()
    assert "secretdir" not in str(exc_info.value)