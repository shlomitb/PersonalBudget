
from __future__ import annotations

import pytest
import sqlite3
from pathlib import Path

from personal_budget.persistence.connection import connect
from personal_budget.persistence.migrations import migrate


def test_phase2_migration_creates_categories_table(
    tmp_path: Path,
) -> None:
    with connect(tmp_path / "phase2.sqlite3") as connection:
        migrate(connection)

        tables = {
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            ).fetchall()
        }

    assert "categories" in tables


def test_categories_table_has_required_columns(
    tmp_path: Path,
) -> None:
    with connect(tmp_path / "phase2.sqlite3") as connection:
        migrate(connection)

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(categories)"
            ).fetchall()
        }

    assert {
        "id",
        "name",
        "category_type",
        "parent_id",
        "is_active",
        "sort_order",
        "created_at",
        "updated_at",
    } <= columns


def test_categories_table_rejects_blank_names(
    tmp_path: Path,
) -> None:
    with connect(tmp_path / "phase2.sqlite3") as connection:
        migrate(connection)

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO categories (name, category_type)
                VALUES ('', 'expense')
                """
            )


def test_categories_table_rejects_invalid_category_type(
    tmp_path: Path,
) -> None:
    with connect(tmp_path / "phase2.sqlite3") as connection:
        migrate(connection)

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO categories (name, category_type)
                VALUES ('Invalid', 'transfer')
                """
            )


def test_subcategory_must_reference_existing_parent(
    tmp_path: Path,
) -> None:
    with connect(tmp_path / "phase2.sqlite3") as connection:
        migrate(connection)

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO categories
                    (name, category_type, parent_id)
                VALUES ('Subcategory', 'expense', 999)
                """
            )
