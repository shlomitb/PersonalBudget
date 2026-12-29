from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "personal_budget"
    / "app.py"
)


def run_app():
    return AppTest.from_file(str(APP_PATH)).run(timeout=10)


def test_app_renders_without_exception():
    app = run_app()

    assert not app.exception


def test_app_displays_title():
    app = run_app()

    assert "PersonalBudget" in [
        element.value for element in app.title
    ]


def test_app_initializes_database():
    app = run_app()

    assert not app.exception
    assert any(
        "Database schema version" in element.value
        for element in app.caption
    )

def test_home_is_default_page():
    app = run_app()

    assert not app.exception
    assert any(
        "Welcome to PersonalBudget" in element.value
        for element in app.title
    )


def test_navigation_has_three_sections():
    app = run_app()

    assert len(app.radio) == 1
    assert app.radio[0].options == [
        "Home",
        "Transactions",
        "Categories",
    ]


def test_transactions_page_displays_transaction_entry_form():
    app = run_app()

    app.radio[0].set_value("Transactions").run()

    assert not app.exception

    assert any(
        "Transactions" in element.value
        for element in app.title
    )

    assert any(
        "Add Transaction" in element.value
        for element in app.subheader
    )

    assert app.selectbox(key="transaction_type")


def test_categories_page_displays_management_heading():
    app = run_app()
    app.radio[0].set_value("Categories").run()

    assert not app.exception
    assert any("Categories" in element.value for element in app.title)