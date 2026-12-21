"""Local application data path configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DATA_DIRECTORY_ENV = "PERSONALBUDGET_DATA_DIR"


class ConfigurationError(Exception):
    """Raised when local application data cannot be safely configured."""


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path

    @property
    def database_path(self) -> Path:
        return self.data_dir / "personalbudget.sqlite3"


def _default_data_dir(environ: dict[str, str]) -> Path:
    if os.name == "nt":
        local_app_data = environ.get("LOCALAPPDATA")
        if not local_app_data:
            raise ConfigurationError("Windows local application data is not configured.")
        return Path(local_app_data) / "PersonalBudget"

    # This fallback supports development and tests on non-Windows systems.
    xdg_data_home = environ.get("XDG_DATA_HOME")
    if xdg_data_home:
        return Path(xdg_data_home) / "personal-budget"
    home = environ.get("USERPROFILE") or environ.get("HOME")
    if not home:
        raise ConfigurationError("A local user data directory is not configured.")
    return Path(home) / ".local" / "share" / "personal-budget"


def load_config(
    project_dir: Path,
    environ: dict[str, str] | None = None,
) -> AppConfig:
    """Resolve and create the configured data directory outside the project."""
    values = os.environ if environ is None else environ
    configured = values.get(DATA_DIRECTORY_ENV)
    path = Path(configured).expanduser() if configured else _default_data_dir(values)
    try:
        data_dir = path.resolve()
        project = project_dir.resolve()
    except OSError as exc:
        raise ConfigurationError("The application data location is invalid or unavailable.") from exc

    try:
        data_dir.relative_to(project)
    except ValueError:
        pass
    else:
        raise ConfigurationError("The application data directory must be outside the project directory.")

    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        if not data_dir.is_dir():
            raise OSError("Configured data path is not a directory.")
        probe = data_dir / ".personalbudget-write-check"
        probe.touch(exist_ok=False)
        probe.unlink()
    except OSError as exc:
        raise ConfigurationError("The application data directory is unavailable or not writable.") from exc

    return AppConfig(data_dir=data_dir)
