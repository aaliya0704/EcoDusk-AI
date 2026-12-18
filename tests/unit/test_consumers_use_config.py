"""Checks that the programs read their backend URL from config.py only."""

import config

DASHBOARD = (config.PROJECT_ROOT / "dashboard.py").read_text(encoding="utf-8")
INTERCEPTOR = (config.PROJECT_ROOT / "ecodusk_interceptor.py").read_text(encoding="utf-8")
FORBIDDEN = ["127.0.0.1:8000", "ECOOPS_CORE_API_URL", "os.getenv", "load_dotenv"]


def test_no_hardcoded_url_or_old_setting_in_the_consumers():
    for name, text in (("dashboard.py", DASHBOARD), ("ecodusk_interceptor.py", INTERCEPTOR)):
        for forbidden in FORBIDDEN:
            assert forbidden not in text, f"{name} still contains {forbidden}"


def test_both_consumers_get_the_url_from_config():
    assert "config.get_backend_url()" in DASHBOARD
    assert "config.get_backend_url()" in INTERCEPTOR


def test_dashboard_never_prints_the_backend_url():
    assert 'f"Could not connect' not in DASHBOARD
    assert "({e})" not in DASHBOARD