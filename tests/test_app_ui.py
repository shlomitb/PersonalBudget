from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "personal_budget"
    / "app.py"
)


def run_app():
    return AppTest.from_file(str(APP_PATH)).run()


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


def test_transactions_page_shows_placeholder():
    app = run_app()

    app.radio[0].set_value("Transactions").run()

    assert not app.exception
    assert any(
        "Transaction management is not implemented yet."
        in element.value
        for element in app.info
    )


def test_categories_page_shows_placeholder():
    app = run_app()

    app.radio[0].set_value("Categories").run()

    assert not app.exception
    assert any(
        "Category management is not implemented yet."
        in element.value
        for element in app.info
    )