
"""Category management and validation for PersonalBudget."""

from __future__ import annotations

import sqlite3

from personal_budget.persistence.connection import DatabaseError


VALID_CATEGORY_TYPES = {"expense", "income"}


def create_category(
    connection: sqlite3.Connection,
    name: str,
    category_type: str,
    parent_id: int | None = None,
) -> int:
    """Create a category or subcategory and return its ID."""

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Category name cannot be blank.")

    name = name.strip()

    if category_type not in VALID_CATEGORY_TYPES:
        raise ValueError("Invalid category type.")

    try:
        connection.execute("BEGIN IMMEDIATE")

        if parent_id is not None:
            parent = connection.execute(
                """
                SELECT id, category_type, parent_id, is_active
                FROM categories
                WHERE id = ?
                """,
                (parent_id,),
            ).fetchone()

            if parent is None:
                raise ValueError("Parent category does not exist.")

            if not parent["is_active"]:
                raise ValueError("Parent category is inactive.")

            if parent["parent_id"] is not None:
                raise ValueError(
                    "A subcategory cannot have another subcategory."
                )

            if parent["category_type"] != category_type:
                raise ValueError(
                    "Parent and child must have the same category type."
                )

        cursor = connection.execute(
            """
            INSERT INTO categories (
                name,
                category_type,
                parent_id
            )
            VALUES (?, ?, ?)
            """,
            (name, category_type, parent_id),
        )

        category_id = cursor.lastrowid
        connection.commit()

        return category_id

    except ValueError:
        connection.rollback()
        raise

    except sqlite3.IntegrityError as exc:
        connection.rollback()
        raise ValueError(
            "Category name already exists at this level, "
            "or the category violates a database constraint."
        ) from exc

    except sqlite3.Error as exc:
        connection.rollback()
        raise DatabaseError("Failed to create category.") from exc


def deactivate_category(
    connection: sqlite3.Connection,
    category_id: int,
) -> None:
    """Deactivate a category without deleting its historical record."""

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Prevent deactivating a parent that has active subcategories.
        active_children = connection.execute(
            """
            SELECT id
            FROM categories
            WHERE parent_id = ?
              AND is_active = 1
            LIMIT 1
            """,
            (category_id,),
        ).fetchone()

        if active_children is not None:
            raise ValueError(
                "Cannot deactivate a category while it has active subcategories."
            )

        cursor = connection.execute(
            """
            UPDATE categories
            SET is_active = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (category_id,),
        )

        if cursor.rowcount == 0:
            raise ValueError("Category does not exist.")

        connection.commit()

    except ValueError:
        connection.rollback()
        raise

    except sqlite3.Error as exc:
        connection.rollback()
        raise DatabaseError("Failed to deactivate category.") from exc


def rename_category(
    connection: sqlite3.Connection,
    category_id: int,
    new_name: str,
) -> None:
    """Rename a category while preserving its historical associations."""

    if not isinstance(new_name, str) or not new_name.strip():
        raise ValueError("Category name cannot be blank.")

    new_name = new_name.strip()

    try:
        connection.execute("BEGIN IMMEDIATE")

        cursor = connection.execute(
            """
            UPDATE categories
            SET name = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_name, category_id),
        )

        if cursor.rowcount == 0:
            raise ValueError("Category does not exist.")

        connection.commit()

    except ValueError:
        connection.rollback()
        raise

    except sqlite3.IntegrityError as exc:
        connection.rollback()
        raise ValueError(
            "Category name already exists at this level, "
            "or the category violates a database constraint."
        ) from exc

    except sqlite3.Error as exc:
        connection.rollback()
        raise DatabaseError("Failed to rename category.") from exc
