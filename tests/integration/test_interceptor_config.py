"""Runs the real interceptor script as a separate program."""

import os
import socket
import subprocess
import sys

import config

SCRIPT = config.PROJECT_ROOT / "ecodusk_interceptor.py"


def free_port():
    """Find a local port that nothing is listening on."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_interceptor(cwd, **settings):
    """Run the script in `cwd` with extra environment settings."""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env.update(settings)
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )


def test_unreachable_backend_exits_zero_and_does_not_leak_the_url(tmp_path):
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    result = run_interceptor(
        tmp_path, ECODUSK_CORE_API_URL=url, ECOOPS_CORE_API_URL=url
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0
    assert "Could not reach the core engine" in result.stdout
    assert "Fallback Guardrail" in result.stdout
    assert url not in output
    assert str(port) not in output


def test_result_is_the_same_from_different_launch_folders(tmp_path):
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    settings = {"ECODUSK_CORE_API_URL": url, "ECOOPS_CORE_API_URL": url}
    from_project = run_interceptor(config.PROJECT_ROOT, **settings)
    from_elsewhere = run_interceptor(tmp_path, **settings)
    assert from_project.returncode == from_elsewhere.returncode == 0
    assert from_project.stdout == from_elsewhere.stdout


def test_invalid_setting_still_exits_zero_with_a_clear_message(tmp_path):
    result = run_interceptor(tmp_path, ECODUSK_CORE_API_URL="ftp://secret-host")
    output = result.stdout + result.stderr
    assert result.returncode == 0
    assert "Config Error" in result.stdout
    assert "Fallback Guardrail" in result.stdout
    assert "secret-host" not in output 