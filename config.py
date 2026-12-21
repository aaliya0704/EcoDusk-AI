"""Central configuration file for EcoDusk AI.

Every setting is read here, so all programs resolve the same values no matter
which folder they are launched from. Error messages never include the
configured value, because a value may be sensitive.
"""

# this file follows the idea of Centralised path

import os # we will use the .getenv() of os module to get the values of environment variables 
import unicodedata # Identifies whitespace and control characters.
from pathlib import Path # path handles file and folder paths
from urllib.parse import urlparse # breakes the url into components so that it can be validated

from dotenv import load_dotenv

# The folder that contains this file, found from the file's own location
# (not from the folder the program was started in).
PROJECT_ROOT = Path(__file__).resolve().parent 


# __file__ -> a special python variable that represents the locations of the current pytohon file. so here __file__ refers to the location of config.py in the project directory.
# Path(__File__) -> converts the file's location into a path object 
# .resolve() -> resolves the path into an absolute path, which gives a complete location of the file.
# .parent -> retrieves the parent directory of the config.py file
# so the result of this line is -> C:\EcoDusk-ai -> this is called path handling
# so now whether you launch EcoDusk AI from C:\EcoDusk-ai or launch it from C:\Users\Aaliya, The project root remains the same because it is calculated from config.py itself, not from the terminal's current directory.



# override=False: variables already set in the real environment win over .env.
# A missing .env file is not an error (for example, on the CI runner).
load_dotenv(PROJECT_ROOT / ".env", override=False) # we are telling python to load the .env file which is located inside your project folder

URL_VAR = "ECODUSK_CORE_API_URL"  
DB_PATH_VAR = "ECODUSK_DB_PATH"

DEFAULT_BACKEND_URL = "http://localhost:8000"
DEFAULT_DB_PATH = "data/ecodusk_audit.db"


# creating a custom exception named ConfigError
class ConfigError(Exception):
    """Raised when a setting is invalid. The message never contains the value."""


def _validated_url(name: str, raw: str) -> str: # name: The name of the environment variable. raw: The actual URL stored inside that variable.
    """Check a URL setting and return it without a trailing slash."""
    if not raw.strip(): # If the URL contains nothing but whitespace, the function raises ConfigError 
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


def get_backend_url() -> str: # when dashboard.py calls this function -> this function determines which backend url EcoDusk AI should use
    """Return the backend base URL, without a trailing slash.

    Reads ECODUSK_CORE_API_URL, or uses the default if it is not set. A
    variable that is set but invalid is an error, never silently replaced by
    the default.
    """
    raw = os.environ.get(URL_VAR)

    if raw is None:
        return DEFAULT_BACKEND_URL

    return _validated_url(URL_VAR, raw)


def get_db_path() -> Path:
    """Return the absolute path of the SQLite database file.

    A relative value is resolved against PROJECT_ROOT, not the current folder.
    Nothing is created here; database.py creates the folder when it connects.
    """
    raw = os.environ.get(DB_PATH_VAR) # DB_PATH_VAR = "ECODUSK_DB_PATH"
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