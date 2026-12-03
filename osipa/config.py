from pathlib import Path
import os

APP_NAME = "OSIPA"

# Default: %LOCALAPPDATA%\OSIPA
LOCAL_APP_DATA = Path(
    os.environ.get(
        "LOCALAPPDATA",
        str(Path.home() / "AppData" / "Local")
    )
)

DEFAULT_DATA_DIR = LOCAL_APP_DATA / APP_NAME

# Bisa dioverride melalui environment variable OSIPA_DATA_DIR
APP_DIR = Path(
    os.environ.get("OSIPA_DATA_DIR", str(DEFAULT_DATA_DIR))
).expanduser()

DB_PATH = APP_DIR / "osipa.db"

GITHUB_API = "https://api.github.com"
