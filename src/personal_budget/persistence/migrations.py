
"""Small, repeatable SQLite schema migration runner."""

from __future__ import annotations

import sqlite3

from personal_budget.persistence.connection import DatabaseError


CURRENT_SCHEMA_VERSION = 3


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

        rows = connection.execute(
            "SELECT version FROM schema_migrations"
        ).fetchall()
        applied = {int(row[0]) for row in rows}

        if any(version > CURRENT_SCHEMA_VERSION for version in applied):
            raise DatabaseError(
                "The database schema is newer than this application supports."
            )

        if 1 not in applied:
            # Version 1 deliberately contains only the migration ledger.
            connection.execute(
                "INSERT INTO schema_migrations (version) VALUES (1)"
            )
            applied.add(1)

        if 2 not in applied:
            connection.execute(
                """
                CREATE TABLE categories (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL
                        CHECK (length(trim(name)) > 0),
                    category_type TEXT NOT NULL
                        CHECK (category_type IN ('expense', 'income')),
                    parent_id INTEGER
                        REFERENCES categories(id),
                    is_active INTEGER NOT NULL DEFAULT 1
                        CHECK (is_active IN (0, 1)),
                    sort_order INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Top-level category names must be unique within their type.
            connection.execute(
                """
                CREATE UNIQUE INDEX uq_categories_top_level_name
                ON categories(category_type, name COLLATE NOCASE)
                WHERE parent_id IS NULL
                """
            )

            # Subcategory names must be unique within their parent.
            connection.execute(
                """
                CREATE UNIQUE INDEX uq_categories_subcategory_name
                ON categories(parent_id, name COLLATE NOCASE)
                WHERE parent_id IS NOT NULL
                """
            )

            connection.execute(
                "INSERT INTO schema_migrations (version) VALUES (2)"
            )

            if 3 not in applied:
                connection.execute(
                    """
                    CREATE TABLE transactions (
                        id INTEGER PRIMARY KEY,

                        transaction_date TEXT NOT NULL,
                        billing_date TEXT,

                        amount_minor INTEGER NOT NULL
                            CHECK (amount_minor > 0),

                        currency TEXT NOT NULL
                            CHECK (
                                length(currency) = 3
                                AND currency = upper(currency)
                            ),

                        transaction_type TEXT NOT NULL
                            CHECK (
                                transaction_type IN (
                                    'expense',
                                    'income',
                                    'refund',
                                    'reimbursement',
                                    'transfer',
                                    'credit_card_payment',
                                    'excluded',
                                    'unclassified'
                                )
                            ),

                        ownership TEXT NOT NULL
                            CHECK (
                                ownership IN ('personal', 'household')
                            ),

                        household_allocation_minor INTEGER
                            CHECK (
                                household_allocation_minor IS NULL
                                OR household_allocation_minor >= 0
                            ),

                        payment_source TEXT NOT NULL
                            CHECK (
                                payment_source IN (
                                    'credit_card',
                                    'cash',
                                    'bank_transfer',
                                    'direct_debit',
                                    'other',
                                    'unknown'
                                )
                            ),

                        category_id INTEGER
                            REFERENCES categories(id),

                        description TEXT NOT NULL DEFAULT '',
                        notes TEXT NOT NULL DEFAULT '',

                        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                        CHECK (
                            ownership = 'household'
                            OR household_allocation_minor IS NULL
                        ),

                        CHECK (
                            household_allocation_minor IS NULL
                            OR household_allocation_minor <= amount_minor
                        )
                    )
                    """
                )

                connection.execute(
                    """
                    CREATE INDEX idx_transactions_date
                    ON transactions(transaction_date)
                    """
                )

                connection.execute(
                    """
                    CREATE INDEX idx_transactions_category
                    ON transactions(category_id)
                    """
                )

                connection.execute(
                    "INSERT INTO schema_migrations (version) VALUES (3)"
                )
                applied.add(3)

        connection.commit()
        return CURRENT_SCHEMA_VERSION

    except (sqlite3.Error, ValueError, DatabaseError) as exc:
        connection.rollback()
        if isinstance(exc, DatabaseError):
            raise
        raise DatabaseError(
            "Database initialization or migration failed."
        ) from exc
