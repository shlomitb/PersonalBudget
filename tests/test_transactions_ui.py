
from pathlib import Path

import pytest
from datetime import date
from streamlit.testing.v1 import AppTest

from personal_budget.categories import create_category
from personal_budget.configuration import load_config
from personal_budget.persistence.connection import connect
from personal_budget.persistence.migrations import migrate
from personal_budget.transactions import create_transaction


APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "personal_budget"
    / "app.py"
)


def run_transactions_app(monkeypatch, tmp_path):
    """Launch the Transactions page using an isolated test database."""

    data_dir = tmp_path / "personal_budget_data"
    data_dir.mkdir(exist_ok=True)

    monkeypatch.setenv("PERSONALBUDGET_DATA_DIR", str(data_dir))

    config = load_config(APP_PATH.parents[2])
    connection = connect(config.database_path)

    try:
        migrate(connection)
    finally:
        connection.close()

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=15,
    ).run()
    app.radio[0].set_value("Transactions").run()

    return app, data_dir


def create_test_category(data_dir, name, category_type="expense",
                         parent_id=None):
    """Create a category in the isolated test database."""

    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        return create_category(
            connection,
            name,
            category_type,
            parent_id,
        )
    finally:
        connection.close()


def create_test_transaction(
    data_dir,
    *,
    transaction_date,
    amount_minor,
    currency="ILS",
    transaction_type="expense",
    ownership="personal",
    payment_source="credit_card",
    category_id=None,
    billing_date=None,
    description="",
    notes="",
):
    """Create a transaction in the isolated test database."""

    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        return create_transaction(
            connection,
            transaction_date=transaction_date,
            amount_minor=amount_minor,
            currency=currency,
            transaction_type=transaction_type,
            ownership=ownership,
            payment_source=payment_source,
            category_id=category_id,
            billing_date=billing_date,
            description=description,
            notes=notes,
        )
    finally:
        connection.close()


def test_transactions_page_renders_without_exception(monkeypatch, tmp_path):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    assert not app.exception
    assert any("Transactions" in element.value for element in app.title)


def test_transaction_form_has_expected_fields(monkeypatch, tmp_path):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    assert app.selectbox(key="transaction_type")
    assert app.selectbox(key="transaction_ownership")
    assert app.selectbox(key="transaction_currency")
    assert app.text_input(key="transaction_amount")
    assert app.date_input(key="transaction_date")
    assert app.selectbox(key="transaction_payment_source")


def test_ils_is_default_and_usd_is_available(monkeypatch, tmp_path):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    currency = app.selectbox(key="transaction_currency")

    assert currency.value == "ILS"
    assert currency.options == ["ILS", "USD"]


def test_expense_transaction_offers_only_active_expense_categories(
    monkeypatch, tmp_path
):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    create_test_category(data_dir, "Groceries", "expense")
    create_test_category(data_dir, "Salary", "income")

    app.run()

    category_options = app.selectbox(key="transaction_category").options

    assert "Groceries" in category_options
    assert "Salary" not in category_options


def test_income_transaction_offers_only_income_categories(
    monkeypatch, tmp_path
):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    create_test_category(data_dir, "Groceries", "expense")
    create_test_category(data_dir, "Salary", "income")

    app.run()

    app.selectbox(key="transaction_type").set_value("Income").run()

    category_options = app.selectbox(key="transaction_category").options

    assert "Salary" in category_options
    assert "Groceries" not in category_options


@pytest.mark.parametrize(
    "transaction_type",
    ["Transfer", "Credit-card payment", "Excluded", "Unclassified"],
)
def test_transaction_types_without_categories_do_not_show_category_selector(
    monkeypatch, tmp_path, transaction_type
):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    app.selectbox(key="transaction_type").set_value(
        transaction_type
    ).run()

    selector_keys = {widget.key for widget in app.selectbox}

    assert "transaction_category" not in selector_keys


def test_household_allocation_field_is_conditional(
    monkeypatch, tmp_path
):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    text_input_keys = {widget.key for widget in app.text_input}

    # Personal is the default; allocation should not appear.
    assert "transaction_household_allocation" not in text_input_keys

    # Household transactions can have an allocation.
    app.selectbox(key="transaction_ownership").set_value(
        "Household"
    ).run()

    text_input_keys = {widget.key for widget in app.text_input}

    assert "transaction_household_allocation" in text_input_keys


def test_save_expense_transaction_stores_correct_amount_and_details(
    monkeypatch, tmp_path
):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Groceries")

    app.run()

    app.selectbox(key="transaction_category").set_value(
        "Groceries"
    )

    app.text_input(key="transaction_amount").set_value("42.75")
    app.selectbox(key="transaction_currency").set_value("USD")
    app.text_input(key="transaction_description").set_value(
        "Weekly groceries"
    )

    app.button(
        key="FormSubmitter:transaction_creation_form-Save Transaction"
    ).click().run()

    assert not app.exception
    assert len(app.success) > 0

    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        transaction = connection.execute(
            """
            SELECT
                amount_minor,
                currency,
                transaction_type,
                ownership,
                category_id,
                description
            FROM transactions
            """
        ).fetchone()
    finally:
        connection.close()

    assert transaction is not None
    assert transaction["amount_minor"] == 4275
    assert transaction["currency"] == "USD"
    assert transaction["transaction_type"] == "expense"
    assert transaction["ownership"] == "personal"
    assert transaction["category_id"] == category_id
    assert transaction["description"] == "Weekly groceries"


def test_invalid_amount_is_rejected(monkeypatch, tmp_path):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    create_test_category(data_dir, "Groceries")

    app.run()

    app.selectbox(key="transaction_category").set_value("Groceries")
    app.text_input(key="transaction_amount").set_value("abc")

    app.button(
        key="FormSubmitter:transaction_creation_form-Save Transaction"
    ).click().run()

    assert not app.exception
    assert len(app.error) > 0

    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        count = connection.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]
    finally:
        connection.close()

    assert count == 0

def test_billing_date_is_saved_and_reset_after_transaction(
    monkeypatch, tmp_path
):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    create_test_category(data_dir, "Groceries")
    app.run()

    # Select the transaction category.
    app.selectbox(key="transaction_category").set_value("Groceries")

    # Enable billing date and choose a date.
    app.checkbox(key="transaction_has_billing_date").check().run()

    billing_date = date(2026, 1, 15)

    app.date_input(key="transaction_billing_date").set_value(
        billing_date
    ).run()

    # Enter transaction details.
    app.text_input(key="transaction_amount").set_value("125.50")

    app.button(
        key="FormSubmitter:transaction_creation_form-Save Transaction"
    ).click().run()

    assert not app.exception
    assert len(app.success) > 0

    # Verify the billing date was saved.
    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        transaction = connection.execute(
            "SELECT billing_date FROM transactions"
        ).fetchone()
    finally:
        connection.close()

    assert transaction["billing_date"] == "2026-01-15"

    # Verify the billing-date controls were reset.
    assert app.checkbox(key="transaction_has_billing_date").value is False
    assert all(
        widget.key != "transaction_billing_date"
        for widget in app.date_input
    )


def test_transaction_list_shows_empty_message(monkeypatch, tmp_path):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    assert any(
        "No transactions recorded yet." in element.value
        for element in app.info
    )


def test_saved_transaction_appears_in_list(monkeypatch, tmp_path):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Groceries")

    create_test_transaction(
        data_dir,
        transaction_date="2026-12-20",
        amount_minor=4275,
        currency="USD",
        category_id=category_id,
        description="Weekly groceries",
        billing_date="2026-12-25",
    )

    app.run()

    assert not app.exception, app.exception
    assert len(app.dataframe) > 0, (
        f"No dataframe was rendered. "
        f"Info messages: {[item.value for item in app.info]}"
    )

    table = app.dataframe[0].value

    assert len(table) == 1
    assert table.iloc[0]["Date"] == "2026-12-20"
    assert table.iloc[0]["Description"] == "Weekly groceries"
    assert table.iloc[0]["Type"] == "Expense"
    assert table.iloc[0]["Category"] == "Groceries"
    assert table.iloc[0]["Ownership"] == "Personal"
    assert table.iloc[0]["Payment Source"] == "Credit card"
    assert table.iloc[0]["Amount"] == "$42.75"
    assert table.iloc[0]["Billing Date"] == "2026-12-25"


def test_transactions_are_sorted_newest_first(monkeypatch, tmp_path):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Groceries")

    create_test_transaction(
        data_dir,
        transaction_date="2026-12-10",
        amount_minor=5000,
        category_id=category_id,
        description="Older transaction",
    )

    create_test_transaction(
        data_dir,
        transaction_date="2026-12-20",
        amount_minor=7500,
        category_id=category_id,
        description="Newer transaction",
    )

    app.run()

    assert not app.exception, app.exception
    assert len(app.dataframe) > 0, (
        f"No dataframe was rendered. "
        f"Info messages: {[item.value for item in app.info]}"
    )

    table = app.dataframe[0].value

    assert list(table["Date"]) == [
        "2026-12-20",
        "2026-12-10",
    ]

    assert list(table["Description"]) == [
        "Newer transaction",
        "Older transaction",
    ]


@pytest.mark.parametrize(
    ("transaction_type", "expected_type"),
    [
        ("refund", "Refund"),
        ("reimbursement", "Reimbursement"),
    ],
)
def test_refunds_and_reimbursements_display_negative_amounts(
    monkeypatch,
    tmp_path,
    transaction_type,
    expected_type,
):
    app, data_dir = run_transactions_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Groceries")

    create_test_transaction(
        data_dir,
        transaction_date="2026-12-20",
        amount_minor=2500,
        currency="ILS",
        transaction_type=transaction_type,
        category_id=category_id,
        description="Money returned",
    )

    app.run()

    assert not app.exception, app.exception
    assert len(app.dataframe) > 0, (
        f"No dataframe was rendered. "
        f"Info messages: {[item.value for item in app.info]}"
    )

    table = app.dataframe[0].value

    assert table.iloc[0]["Type"] == expected_type
    assert table.iloc[0]["Amount"] == "-₪25.00"


@pytest.mark.parametrize(
    ("transaction_type", "expected_payment_source"),
    [
        ("Credit-card payment", "Credit card"),
        ("Transfer", "Bank transfer"),
    ],
)
def test_special_transaction_types_restrict_payment_source(
    monkeypatch,
    tmp_path,
    transaction_type,
    expected_payment_source,
):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    app.selectbox(key="transaction_type").set_value(
        transaction_type
    ).run()

    payment_source = app.selectbox(key="transaction_payment_source")

    assert payment_source.options == [expected_payment_source]
    assert payment_source.value == expected_payment_source

@pytest.mark.parametrize(
    "transaction_type",
    [
        "Expense",
        "Income",
        "Refund",
        "Reimbursement",
        "Excluded",
        "Unclassified",
    ],
)
def test_other_transaction_types_keep_all_payment_sources(
    monkeypatch,
    tmp_path,
    transaction_type,
):
    app, _ = run_transactions_app(monkeypatch, tmp_path)

    app.selectbox(key="transaction_type").set_value(
        transaction_type
    ).run()

    payment_source = app.selectbox(key="transaction_payment_source")

    assert payment_source.options == [
        "Credit card",
        "Cash",
        "Bank transfer",
        "Direct debit",
        "Other",
        "Unknown",
    ]