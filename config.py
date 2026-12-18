"""Central configuration for EcoDusk AI.

Every setting is read here, so all programs resolve the same values no matter
which folder they are launched from. Error messages never include the
configured value, because a value may be sensitive.
"""

# this file follows the idea of Centralised path

import os # we will use the .getenv() of os module to get the values of environment variables 
import unicodedata
import warnings
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

# The folder that contains this file, found from the file's own location
# (not from the folder the program was started in).
PROJECT_ROOT = Path(__file__).resolve().parent


# __file__ -> a special python variable that represents the locations of the current pytohon file. so here __file__ refers to the location of cong=fig in the project directory.
# Path(__File__) -> converts the file's location into a path object 
# .resolve() -> resolves the path into an absolute path, which gives a complete location of the file.
# .parent -> retrieves the parent directory of the file
# so the result of this line is -> C:\EcoDusk-ai -> this is called path handling



# override=False: variables already set in the real environment win over .env.
# A missing .env file is not an error (for example, on the CI runner).
load_dotenv(PROJECT_ROOT / ".env", override=False) # we are telling python to load the .env file whcih is in the same location as the config.py file.

NEW_URL_VAR = "ECODUSK_CORE_API_URL"
OLD_URL_VAR = "ECOOPS_CORE_API_URL"  # deprecated; remove in a later PR
DB_PATH_VAR = "ECODUSK_DB_PATH"

DEFAULT_BACKEND_URL = "http://localhost:8000"
DEFAULT_DB_PATH = "data/ecodusk_audit.db"


# creating a custom exception named ConfigError
class ConfigError(Exception):
    """Raised when a setting is invalid. The message never contains the value."""


def _validated_url(name: str, raw: str) -> str:
    """Check a URL setting and return it without a trailing slash."""
    if not raw.strip(): # if the url passed to this is not empty then 
        raise ConfigError(f"{name} is set but empty. Give it a URL or remove it.")

    # Reject whitespace and control characters up front. Python's URL parser
    # silently removes some of them (tabs, line breaks), which would let a
    # malformed value look valid.
    if any(ch.isspace() or unicodedata.category(ch).startswith("C") for ch in raw):
        raise ConfigError(
            f"{name} must not contain spaces, tabs, line breaks or control characters."
        )

    try:
        parsed = urlparse(raw)
        _ = parsed.port  # raises ValueError if the port is malformed or out of range
    except ValueError:
        raise ConfigError(f"{name} is not a valid URL.") from None

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ConfigError(
            f"{name} must start with http:// or https:// and include a host."
        )
    if parsed.username or parsed.password:
        raise ConfigError(f"{name} must not contain a username or password.")
    if parsed.query or parsed.fragment:
        raise ConfigError(f"{name} must not contain a query string or fragment.")

    return raw.rstrip("/")


def get_backend_url() -> str: # when dashboard.py calls this function
    """Return the backend base URL, without a trailing slash.

    Precedence: ECODUSK_CORE_API_URL, then the deprecated ECOOPS_CORE_API_URL
    (with a warning), then the default. A variable that is set but invalid is
    an error, never silently replaced by a fallback.
    """
    new_raw = os.environ.get(NEW_URL_VAR)  # retrieves the value of NEW_URL_VAR from the environment file into new variable called "new_raw"
    old_raw = os.environ.get(OLD_URL_VAR)

    if new_raw is not None:  # if the new_raw contains a value, execute this block:
        url = _validated_url(NEW_URL_VAR, new_raw) # get_backend_url() is calling the _validated_url() function 
        if old_raw is not None and old_raw.strip().rstrip("/") != url:
            warnings.warn(
                f"Both {NEW_URL_VAR} and {OLD_URL_VAR} are set with different "
                f"values. Using {NEW_URL_VAR}; remove {OLD_URL_VAR}.",
                FutureWarning,
                stacklevel=2,
            )
        return url

    if old_raw is not None:
        url = _validated_url(OLD_URL_VAR, old_raw)
        warnings.warn(
            f"{OLD_URL_VAR} is deprecated. Rename it to {NEW_URL_VAR}.",
            FutureWarning,
            stacklevel=2,
        )
        return url

    return DEFAULT_BACKEND_URL


def get_db_path() -> Path:
    """Return the absolute path of the SQLite database file.

    A relative value is resolved against PROJECT_ROOT, not the current folder.
    Nothing is created here; database.py creates the folder when it connects.
    """
    raw = os.environ.get(DB_PATH_VAR)
    if raw is None:
        raw = DEFAULT_DB_PATH
    raw = raw.strip()

    if not raw:
        raise ConfigError(f"{DB_PATH_VAR} is set but empty. Give it a path or remove it.")
    if any(unicodedata.category(ch) == "Cc" for ch in raw):
        raise ConfigError(f"{DB_PATH_VAR} must not contain control characters.")

    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()