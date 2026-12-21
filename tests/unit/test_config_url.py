"""Tests for the backend URL setting in config.py."""

import pytest

import config

# We are testing whether the functions in config.py behave correctly when different backend URL configurations are provided.

# Test 1 — New environment variable only
def test_new_variable_only(monkeypatch, recwarn):
    monkeypatch.setenv("ECODUSK_CORE_API_URL", "http://example.test:9000/") # temporarily setting the environment variable ECODUSK_CORE_API_URL to  "http://example.test:9000/" using monkeypatch.
    # once the test finishes monkeypatch restores the original env variables 
    # passing this variable name abd the set url to the backend_url() -> this function further calls the validate_url() to validate the set url
    assert config.get_backend_url() == "http://example.test:9000" # returns a value -> if that value matches "http://example.test:9000" -> test passes
    assert len(recwarn) == 0  #len(recwarn) tells us how many warnings were collected.

# Test 2 — Old environment variable still works
def test_old_variable_only_works_and_warns(monkeypatch):
    monkeypatch.setenv("ECOOPS_CORE_API_URL", "http://old.test:8000")
    with pytest.warns(FutureWarning, match="deprecated"):
        url = config.get_backend_url()
    assert url == "http://old.test:8000"

# Test 3 — Both variables exist, but their values differ
def test_both_set_with_different_values_new_wins_and_warns(monkeypatch):
    monkeypatch.setenv("ECODUSK_CORE_API_URL", "http://new.test:9000")
    monkeypatch.setenv("ECOOPS_CORE_API_URL", "http://old.test:8000")
    with pytest.warns(FutureWarning, match="Both"):
        url = config.get_backend_url()
    assert url == "http://new.test:9000"

# Test 4 — Both variables have the same value
def test_both_set_with_same_value_gives_no_warning(monkeypatch, recwarn):
    monkeypatch.setenv("ECODUSK_CORE_API_URL", "http://same.test:8000")
    monkeypatch.setenv("ECOOPS_CORE_API_URL", "http://same.test:8000/")
    assert config.get_backend_url() == "http://same.test:8000"
    assert len(recwarn) == 0


def test_neither_variable_gives_the_default():
    assert config.get_backend_url() == "http://localhost:8000"


@pytest.mark.parametrize(
    "bad_value",
    [
        "",
        "   ",
        "ftp://x",
        "localhost:8000",
        "http://",
        "http://user:pw@host",
        "http://host:99999",
        "http://host/?q=1",
        "http://host/#frag",
        "http://ho st",
        "http://host\n",
        "http://ho\tst",
    ],
)
def test_invalid_new_variable_is_rejected(monkeypatch, bad_value):
    monkeypatch.setenv("ECODUSK_CORE_API_URL", bad_value)
    with pytest.raises(config.ConfigError):
        config.get_backend_url()


def test_invalid_old_variable_is_rejected(monkeypatch):
    monkeypatch.setenv("ECOOPS_CORE_API_URL", "ftp://x")
    with pytest.raises(config.ConfigError):
        config.get_backend_url()


def test_empty_new_variable_does_not_fall_back_to_old(monkeypatch):
    monkeypatch.setenv("ECODUSK_CORE_API_URL", "")
    monkeypatch.setenv("ECOOPS_CORE_API_URL", "http://old.test:8000")
    with pytest.raises(config.ConfigError):
        config.get_backend_url()


def test_error_message_does_not_contain_the_value(monkeypatch):
    monkeypatch.setenv("ECODUSK_CORE_API_URL", "http://user:secretpw@host")
    with pytest.raises(config.ConfigError) as exc_info:
        config.get_backend_url()
    message = str(exc_info.value)
    assert "secretpw" not in message
    assert "http://user" not in message