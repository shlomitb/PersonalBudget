"""Small, repeatable SQLite schema migration runner."""

from __future__ import annotations

import sqlite3

from personal_budget.persistence.connection import DatabaseError


CURRENT_SCHEMA_VERSION = 1


def migrate(connection: sqlite3.Connection) -> int:
    """Apply pending migrations atomically and return the current version."""
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            """CREATE TABLE IF NOT EXISTS schema_migrations (
                   version INTEGER PRIMARY KEY,
                   applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
               )"""
        )
        rows = connection.execute("SELECT version FROM schema_migrations").fetchall()
        applied = {int(row[0]) for row in rows}
        if any(version > CURRENT_SCHEMA_VERSION for version in applied):
            raise DatabaseError("The database schema is newer than this application supports.")

        if 1 not in applied:
            # Version 1 deliberately contains only the migration ledger. Feature
            # tables are added with their owning workflow in later phases.
            connection.execute(
                "INSERT INTO schema_migrations (version) VALUES (1)"
            )
        connection.commit()
        return CURRENT_SCHEMA_VERSION
    except (sqlite3.Error, ValueError, DatabaseError) as exc:
        connection.rollback()
        if isinstance(exc, DatabaseError):
            raise
        raise DatabaseError("Database initialization or migration failed.") from exc
