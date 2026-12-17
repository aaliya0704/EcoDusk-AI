"""Tests for the database path setting in config.py."""

import pytest

import config


def test_default_path_is_inside_the_project_data_folder(monkeypatch):
    monkeypatch.delenv("ECODUSK_DB_PATH", raising=False) # removes ECODUSK_DB_PATH from the environment for this test.
    # raising=False -> means do not raise an error if the ECODUSK_DB_PATH Environment variable does not exist 
    expected = config.PROJECT_ROOT / "data" / "ecodusk_audit.db" # this is the path we are expecting the function to return -> / is used to join the PROJECT_ROOT (Path component) to other components
    assert config.get_db_path() == expected
# this test checks whether EcoDusk AI uses the correct default database location when ECODUSK_DB_PATH is not configured.
# to check this, it temporarily deletes the enviromnment variable and constructs the expected path (PROJECT_ROOT/data/ecodusk_audit.db) and calls the config.get_db_path().
# if the config.get_db_path() returns the same path as in the "expected" variable -> TEST PASSES
# This test is to ensure that If no custom database path is provided, EcoDusk AI must use data/ecodusk_audit.db inside the project folder

def test_relative_path_resolves_against_project_root(monkeypatch):
    monkeypatch.setenv("ECODUSK_DB_PATH", "data/custom.db")
    expected = config.PROJECT_ROOT / "data" / "custom.db"
    assert config.get_db_path() == expected
# This test checks whether EcoDusk AI correctly handles a custom database location given as a relative path.
# It sets the database location to data/custom.db and verifies that EcoDusk AI looks for that file inside the project's main folder, rather than somewhere else.


def test_relative_path_ignores_the_current_folder(monkeypatch, tmp_path):
    monkeypatch.setenv("ECODUSK_DB_PATH", "data/custom.db")
    before = config.get_db_path()
    monkeypatch.chdir(tmp_path)
    after = config.get_db_path()
    assert before == after
    assert config.PROJECT_ROOT in after.parents
# This test checks whether EcoDusk AI finds the database in the correct project folder even when the application is run from a different folder.
# The test passes if the database path remains unchanged and still points inside the EcoDusk AI project folder.


def test_absolute_path_is_used_as_supplied(monkeypatch, tmp_path):
    target = tmp_path / "somewhere" / "x.db"
    monkeypatch.setenv("ECODUSK_DB_PATH", str(target))
    assert config.get_db_path() == target.resolve()
# This test checks whether EcoDusk AI respects a database location when the user provides a complete, absolute path.
# In simple terms: If you provide the full database location, EcoDusk AI should use it as given, without changing it.



def test_spaces_in_the_path_are_allowed(monkeypatch):
    monkeypatch.setenv("ECODUSK_DB_PATH", "data/my folder/x.db")
    expected = config.PROJECT_ROOT / "data" / "my folder" / "x.db"
    assert config.get_db_path() == expected
# This test checks whether EcoDusk AI accepts database paths that contain spaces in folder names.
# In simple terms: EcoDusk AI should allow spaces in database folder names instead of treating them as invalid paths.
# It sets the database location to data/my folder/x.db and verifies that the function correctly identifies that location.




@pytest.mark.parametrize("bad_value", ["", "   "])
def test_empty_path_is_rejected(monkeypatch, bad_value):
    monkeypatch.setenv("ECODUSK_DB_PATH", bad_value)
    with pytest.raises(config.ConfigError):
        config.get_db_path()
# This test checks whether EcoDusk AI rejects a database path that is empty or contains only spaces.
# EcoDusk AI must not accept a blank database path. It should report an error if the user provides no usable location.
# It tests both situations and verifies that the application raises an error instead of accepting an invalid database location.



@pytest.mark.parametrize("bad_value", ["data/a\x07b.db", "data/a\x1fb.db"])
def test_control_characters_are_rejected(monkeypatch, bad_value):
    monkeypatch.setenv("ECODUSK_DB_PATH", bad_value) # sets the DB path to the defined bad value to see if python raises a configurationError on identifying that
    with pytest.raises(config.ConfigError):
        config.get_db_path()
# This test checks whether EcoDusk AI rejects database paths containing unusual, invisible control characters that could make the path invalid or problematic.
# EcoDusk AI should reject database locations containing hidden or invalid characters rather than accepting potentially problematic paths.
# It tests two such paths and verifies that the application raises an error for both.



def test_getting_the_path_creates_nothing(monkeypatch, tmp_path):
    target = tmp_path / "not" / "created" / "x.db" # definng a database location
    monkeypatch.setenv("ECODUSK_DB_PATH", str(target)) # temporarily sets "ECODUSK_DB_PATH" to the database location stored in target. 
    config.get_db_path() # calls the get_db_path() function which determines the database's location
    assert not (tmp_path / "not").exists()
# This test checks whether simply asking EcoDusk AI for the database location creates any new folders or files. That responsibility of creating files or folders belongs to the database-handling code, not the configuration function.
# The key idea: config.py is responsible for telling the application where the database belongs. Creating directories and connecting to the database are responsibilities of database.py
# This test ensures those responsibilities remain separate.



def test_error_message_does_not_contain_the_value(monkeypatch):
    monkeypatch.setenv("ECODUSK_DB_PATH", "\x07secretdir")
    with pytest.raises(config.ConfigError) as exc_info:
        config.get_db_path()
    assert "secretdir" not in str(exc_info.value)