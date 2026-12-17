"""Safety checks for the committed .env.example template."""

from dotenv import dotenv_values

import config

EXAMPLE_FILE = config.PROJECT_ROOT / ".env.example"
EXPECTED_KEYS = {"ECODUSK_CORE_API_URL", "ECODUSK_DB_PATH"}


def test_example_file_exists():
    assert EXAMPLE_FILE.is_file()


def test_example_contains_exactly_the_expected_settings():
    values = dotenv_values(EXAMPLE_FILE)
    assert set(values) == EXPECTED_KEYS


def test_example_values_are_the_safe_defaults():
    values = dotenv_values(EXAMPLE_FILE)
    assert values["ECODUSK_CORE_API_URL"] == config.DEFAULT_BACKEND_URL
    assert values["ECODUSK_DB_PATH"] == config.DEFAULT_DB_PATH


def test_example_url_passes_our_own_validator():
    values = dotenv_values(EXAMPLE_FILE)
    config._validated_url("ECODUSK_CORE_API_URL", values["ECODUSK_CORE_API_URL"])


def test_example_has_no_stray_lines():
    for line in EXAMPLE_FILE.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        assert any(stripped.startswith(key + "=") for key in EXPECTED_KEYS)