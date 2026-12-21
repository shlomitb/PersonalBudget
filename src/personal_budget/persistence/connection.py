"""SQLite connection setup with verified foreign-key enforcement."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class DatabaseError(Exception):
    """Raised when the local database cannot be opened safely."""


def connect(database_path: Path) -> sqlite3.Connection:
    """Open a database connection and verify SQLite foreign keys are enabled."""
    try:
        connection = sqlite3.connect(database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        enabled = connection.execute("PRAGMA foreign_keys").fetchone()[0]
        if enabled != 1:
            connection.close()
            raise DatabaseError("SQLite foreign-key enforcement could not be enabled.")
        return connection
    except sqlite3.Error as exc:
        raise DatabaseError("The local database could not be opened.") from exc
