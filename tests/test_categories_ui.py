
import os
from pathlib import Path

from streamlit.testing.v1 import AppTest

from personal_budget.categories import create_category
from personal_budget.configuration import load_config
from personal_budget.persistence.connection import connect
from personal_budget.persistence.migrations import migrate


APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "personal_budget"
    / "app.py"
)



def run_app(monkeypatch, tmp_path, page="Categories"):
    data_dir = tmp_path / "personal_budget_data"
    data_dir.mkdir(exist_ok=True)

    monkeypatch.setenv("PERSONALBUDGET_DATA_DIR", str(data_dir))

    config = load_config(APP_PATH.parents[2])
    print("TEST DATABASE PATH:", config.database_path)
    connection = connect(config.database_path)

    try:
        migrate(connection)
    finally:
        connection.close()

    app = AppTest.from_file(str(APP_PATH)).run()

    if page != "Home":
        app.radio[0].set_value(page).run()

    return app, data_dir

def test_categories_page_renders_without_exception(monkeypatch, tmp_path):
    app, _ = run_app(monkeypatch, tmp_path)

    assert not app.exception
    assert any("Categories" in element.value for element in app.title)


def test_categories_page_displays_expense_and_income_sections(
    monkeypatch, tmp_path
):
    app, _ = run_app(monkeypatch, tmp_path)

    displayed_text = " ".join(element.value for element in app.subheader)

    assert "Expense Categories" in displayed_text
    assert "Income Categories" in displayed_text


def test_create_top_level_expense_category(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    app.text_input[0].set_value("Groceries")
    app.button[0].click().run()

    assert not app.exception

    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        category = connection.execute(
            """
            SELECT name, category_type, parent_id
            FROM categories
            WHERE name = 'Groceries'
            """
        ).fetchone()
    finally:
        connection.close()

    assert category is not None
    assert category["category_type"] == "expense"
    assert category["parent_id"] is None




def test_create_subcategory(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    # Create the parent category directly in the migrated test database.
    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        parent_id = create_category(
            connection,
            "Food",
            "expense",
        )
    finally:
        connection.close()

    # Select subcategory mode and submit the form to trigger a rerun.
    app.selectbox(key="category_level").set_value(
        "Subcategory"
    )

    app.button[0].click().run()

    # The parent selector should now be visible.
    assert len(app.selectbox) == 3

    app.selectbox[2].set_value("Food")
    app.text_input(key="category_name").set_value("Restaurants")

    app.button[0].click().run()

    assert not app.exception

    connection = connect(data_dir / "personalbudget.sqlite3")

    try:
        category = connection.execute(
            """
            SELECT name, parent_id
            FROM categories
            WHERE name = 'Restaurants'
            """
        ).fetchone()
    finally:
        connection.close()

    assert category is not None
    assert category["parent_id"] == parent_id




def test_blank_category_name_displays_validation_error(
    monkeypatch, tmp_path
):
    app, _ = run_app(monkeypatch, tmp_path)

    app.text_input[0].set_value("")
    app.button[0].click().run()

    assert not app.exception
    assert len(app.error) > 0


def test_new_category_appears_in_category_list(monkeypatch, tmp_path):
    app, _ = run_app(monkeypatch, tmp_path)

    app.text_input[0].set_value("Utilities")
    app.button[0].click().run()

    displayed_text = " ".join(
        element.value for element in app.markdown
    )

    assert "Utilities" in displayed_text
