
import sqlite3

import pytest

from personal_budget.persistence.migrations import migrate
from personal_budget.categories import create_category
from personal_budget.transactions import (
    create_transaction,
    delete_transaction,
    financial_effects,
)


@pytest.fixture
def connection():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    migrate(conn)
    yield conn
    conn.close()


def make_expense_category(connection):
    return create_category(connection, "Groceries", "expense")


def make_income_category(connection):
    return create_category(connection, "Salary", "income")


def create_expense(connection, category_id):
    return create_transaction(
        connection,
        transaction_date="2026-12-27",
        amount_minor=20000,
        currency="ILS",
        transaction_type="expense",
        ownership="personal",
        payment_source="credit_card",
        category_id=category_id,
        description="Test purchase",
    )


def test_expense_effect(connection):
    assert financial_effects("expense", 20000) == (20000, 0)


def test_income_effect(connection):
    assert financial_effects("income", 500000) == (0, 500000)


def test_refund_reduces_expense(connection):
    assert financial_effects("refund", 5000) == (-5000, 0)


def test_reimbursement_reduces_expense(connection):
    assert financial_effects("reimbursement", 5000) == (-5000, 0)


@pytest.mark.parametrize(
    "transaction_type",
    ["transfer", "credit_card_payment", "excluded", "unclassified"],
)
def test_non_expense_types_have_no_financial_effect(
    connection,
    transaction_type,
):
    assert financial_effects(transaction_type, 10000) == (0, 0)


def test_amount_must_be_positive(connection):
    with pytest.raises(ValueError):
        financial_effects("expense", -100)


def test_create_transaction_persists_fields(connection):
    category_id = make_expense_category(connection)
    transaction_id = create_expense(connection, category_id)

    row = connection.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,),
    ).fetchone()

    assert row["amount_minor"] == 20000
    assert row["currency"] == "ILS"
    assert row["transaction_type"] == "expense"
    assert row["ownership"] == "personal"
    assert row["category_id"] == category_id


def test_expense_requires_category(connection):
    with pytest.raises(ValueError):
        create_transaction(
            connection,
            transaction_date="2026-12-27",
            amount_minor=1000,
            currency="ILS",
            transaction_type="expense",
            ownership="personal",
            payment_source="cash",
        )


def test_income_requires_income_category(connection):
    expense_category = make_expense_category(connection)

    with pytest.raises(ValueError):
        create_transaction(
            connection,
            transaction_date="2026-12-27",
            amount_minor=1000,
            currency="ILS",
            transaction_type="income",
            ownership="personal",
            payment_source="bank_transfer",
            category_id=expense_category,
        )


def test_inactive_category_cannot_be_assigned(connection):
    category_id = make_expense_category(connection)
    connection.execute(
        "UPDATE categories SET is_active = 0 WHERE id = ?",
        (category_id,),
    )

    connection.commit()

    with pytest.raises(ValueError):
        create_expense(connection, category_id)


def test_household_allocation_is_optional(connection):
    category_id = make_expense_category(connection)

    transaction_id = create_transaction(
        connection,
        transaction_date="2026-12-27",
        amount_minor=20000,
        currency="ILS",
        transaction_type="expense",
        ownership="household",
        payment_source="credit_card",
        category_id=category_id,
        household_allocation_minor=8000,
    )

    row = connection.execute(
        "SELECT household_allocation_minor FROM transactions WHERE id = ?",
        (transaction_id,),
    ).fetchone()

    assert row[0] == 8000


def test_household_allocation_cannot_exceed_amount(connection):
    category_id = make_expense_category(connection)

    with pytest.raises(ValueError):
        create_transaction(
            connection,
            transaction_date="2026-12-27",
            amount_minor=20000,
            currency="ILS",
            transaction_type="expense",
            ownership="household",
            payment_source="credit_card",
            category_id=category_id,
            household_allocation_minor=25000,
        )


def test_personal_transaction_cannot_have_household_allocation(connection):
    category_id = make_expense_category(connection)

    with pytest.raises(ValueError):
        create_transaction(
            connection,
            transaction_date="2026-12-27",
            amount_minor=20000,
            currency="ILS",
            transaction_type="expense",
            ownership="personal",
            payment_source="credit_card",
            category_id=category_id,
            household_allocation_minor=5000,
        )


def test_delete_transaction(connection):
    category_id = make_expense_category(connection)
    transaction_id = create_expense(connection, category_id)

    delete_transaction(connection, transaction_id)

    row = connection.execute(
        "SELECT id FROM transactions WHERE id = ?",
        (transaction_id,),
    ).fetchone()

    assert row is None


def test_delete_unknown_transaction_is_rejected(connection):
    with pytest.raises(ValueError):
        delete_transaction(connection, 9999)


@pytest.mark.parametrize(
    ("transaction_type", "payment_source"),
    [
        ("credit_card_payment", "cash"),
        ("credit_card_payment", "bank_transfer"),
        ("credit_card_payment", "direct_debit"),
        ("transfer", "credit_card"),
        ("transfer", "cash"),
        ("transfer", "direct_debit"),
    ],
)


def test_special_transaction_types_reject_invalid_payment_sources(
    connection,
    transaction_type,
    payment_source,
):
    with pytest.raises(ValueError):
        create_transaction(
            connection,
            transaction_date="2026-12-27",
            amount_minor=10000,
            currency="ILS",
            transaction_type=transaction_type,
            ownership="personal",
            payment_source=payment_source,
        )


@pytest.mark.parametrize(
    ("transaction_type", "payment_source"),
    [
        ("credit_card_payment", "credit_card"),
        ("transfer", "bank_transfer"),
    ],
)
def test_special_transaction_types_accept_correct_payment_sources(
    connection,
    transaction_type,
    payment_source,
):
    transaction_id = create_transaction(
        connection,
        transaction_date="2026-12-27",
        amount_minor=10000,
        currency="ILS",
        transaction_type=transaction_type,
        ownership="personal",
        payment_source=payment_source,
    )

    row = connection.execute(
        "SELECT payment_source FROM transactions WHERE id = ?",
        (transaction_id,),
    ).fetchone()

    assert row["payment_source"] == payment_source