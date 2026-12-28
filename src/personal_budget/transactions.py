
"""Transaction validation, financial effects, and persistence."""

from __future__ import annotations

import sqlite3
from datetime import date

from personal_budget.persistence.connection import DatabaseError


TRANSACTION_TYPES = {
    "expense",
    "income",
    "refund",
    "reimbursement",
    "transfer",
    "credit_card_payment",
    "excluded",
    "unclassified",
}

PAYMENT_SOURCES = {
    "credit_card",
    "cash",
    "bank_transfer",
    "direct_debit",
    "other",
    "unknown",
}

OWNERSHIP_TYPES = {"personal", "household"}

EXPENSE_TYPES = {"expense", "refund", "reimbursement"}


def financial_effects(
    transaction_type: str,
    amount_minor: int,
) -> tuple[int, int]:
    """Return (expense effect, income effect) in minor currency units."""

    if transaction_type not in TRANSACTION_TYPES:
        raise ValueError("Invalid transaction type.")

    if not isinstance(amount_minor, int) or isinstance(amount_minor, bool):
        raise ValueError("Amount must be an integer in minor units.")

    if amount_minor <= 0:
        raise ValueError("Amount must be positive.")

    if transaction_type == "expense":
        return amount_minor, 0

    if transaction_type in {"refund", "reimbursement"}:
        return -amount_minor, 0

    if transaction_type == "income":
        return 0, amount_minor

    return 0, 0


def create_transaction(
    connection: sqlite3.Connection,
    *,
    transaction_date: str,
    amount_minor: int,
    currency: str,
    transaction_type: str,
    ownership: str,
    payment_source: str,
    category_id: int | None = None,
    billing_date: str | None = None,
    household_allocation_minor: int | None = None,
    description: str = "",
    notes: str = "",
) -> int:
    """Validate and persist a transaction; return its database ID."""

    if not isinstance(amount_minor, int) or isinstance(amount_minor, bool):
        raise ValueError("Amount must be an integer in minor units.")

    if amount_minor <= 0:
        raise ValueError("Amount must be positive.")

    if transaction_type not in TRANSACTION_TYPES:
        raise ValueError("Invalid transaction type.")

    if ownership not in OWNERSHIP_TYPES:
        raise ValueError("Invalid ownership.")

    if payment_source not in PAYMENT_SOURCES:
        raise ValueError("Invalid payment source.")

    if (
            transaction_type == "credit_card_payment"
            and payment_source != "credit_card"
    ):
        raise ValueError(
            "Credit-card payments must use credit card as the payment source."
        )

    if (
            transaction_type == "transfer"
            and payment_source != "bank_transfer"
    ):
        raise ValueError(
            "Transfers must use bank transfer as the payment source."
        )

    if (
        not isinstance(currency, str)
        or len(currency) != 3
        or not currency.isalpha()
        or currency != currency.upper()
    ):
        raise ValueError("Currency must be a 3-letter uppercase code.")

    try:
        date.fromisoformat(transaction_date)
        if billing_date is not None:
            date.fromisoformat(billing_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid transaction date.") from exc

    if transaction_type in EXPENSE_TYPES and category_id is None:
        raise ValueError("Expense, refund, and reimbursement require a category.")

    if transaction_type == "income" and category_id is None:
        raise ValueError("Income requires a category.")

    if ownership == "personal" and household_allocation_minor is not None:
        raise ValueError("Personal transactions cannot have household allocation.")

    if household_allocation_minor is not None:
        if (
            not isinstance(household_allocation_minor, int)
            or isinstance(household_allocation_minor, bool)
            or household_allocation_minor < 0
            or household_allocation_minor > amount_minor
        ):
            raise ValueError("Invalid household allocation amount.")

    try:
        connection.execute("BEGIN IMMEDIATE")

        if category_id is not None:
            category = connection.execute(
                """
                SELECT category_type, is_active
                FROM categories
                WHERE id = ?
                """,
                (category_id,),
            ).fetchone()

            if category is None:
                raise ValueError("Category does not exist.")

            if not category["is_active"]:
                raise ValueError("Inactive categories cannot be assigned.")

            expected_type = (
                "income" if transaction_type == "income" else "expense"
            )

            if transaction_type in EXPENSE_TYPES | {"income"}:
                if category["category_type"] != expected_type:
                    raise ValueError("Category type does not match transaction.")

        cursor = connection.execute(
            """
            INSERT INTO transactions (
                transaction_date,
                billing_date,
                amount_minor,
                currency,
                transaction_type,
                ownership,
                household_allocation_minor,
                payment_source,
                category_id,
                description,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                transaction_date,
                billing_date,
                amount_minor,
                currency,
                transaction_type,
                ownership,
                household_allocation_minor,
                payment_source,
                category_id,
                description.strip(),
                notes.strip(),
            ),
        )

        transaction_id = cursor.lastrowid
        connection.commit()
        return transaction_id

    except ValueError:
        connection.rollback()
        raise

    except sqlite3.IntegrityError as exc:
        connection.rollback()
        raise ValueError("Transaction violates a database constraint.") from exc

    except sqlite3.Error as exc:
        connection.rollback()
        raise DatabaseError("Failed to create transaction.") from exc


def delete_transaction(
    connection: sqlite3.Connection,
    transaction_id: int,
) -> None:
    """Permanently delete a transaction."""

    try:
        cursor = connection.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,),
        )

        if cursor.rowcount == 0:
            raise ValueError("Transaction does not exist.")

    except ValueError:
        raise

    except sqlite3.Error as exc:
        raise DatabaseError("Failed to delete transaction.") from exc
