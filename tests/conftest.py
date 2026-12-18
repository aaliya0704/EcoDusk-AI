"""Shared test setup. pytest loads this file automatically.

It makes sure tests never use the real database in data/ or the real backend
URL settings from your .env file.
"""

import atexit # stexit is used to run a file when python exits.
import os
import shutil
import tempfile
from pathlib import Path

import pytest

# Everything below runs once, before any test file is imported.
# database.py runs init_db() when it is imported, so the database location
# must already point at a temporary folder by then.
_TMP_DIR = tempfile.mkdtemp(prefix="ecodusk-tests-") # -> mkdtemp creates a brand-new folder with ransom name in your template area and returns its path
# prefix="ecodusk-tests- -> puts the text "ecodusk-tests" at the start of the folder name so we can recognize it.
# that folder is put inside the TMP_DIR file

atexit.register(shutil.rmtree, _TMP_DIR, ignore_errors=True)
# atexit runs "shutil.rmtree, _TMP_DIR, ignore_errors=True" file , when python exits. This file deletes the temporary folders and its contents.
# if an error occurs in the file, the error is ignored using ignore_errors=True

os.environ["ECODUSK_DB_PATH"] = str(Path(_TMP_DIR) / "import_time.db")

# Import config now, while the temporary path is already set. config.py reads
# your real .env file at import time; doing it here means that happens once,
# before the fixture below clears the URL variables for each test.
import config  # noqa: E402,F401


@pytest.fixture(autouse=True)
def clean_url_env(monkeypatch):
    """Start every test with no backend-URL variables set."""
    monkeypatch.delenv("ECODUSK_CORE_API_URL", raising=False)
    monkeypatch.delenv("ECOOPS_CORE_API_URL", raising=False)