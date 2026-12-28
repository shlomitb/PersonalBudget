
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
    # print("TEST DATABASE PATH:", config.database_path)
    connection = connect(config.database_path)

    try:
        migrate(connection)
    finally:
        connection.close()

    app = AppTest.from_file(str(APP_PATH)).run()

    if page != "Home":
        app.radio[0].set_value(page).run()

    return app, data_dir


def create_test_category(data_dir, name, category_type="expense", parent_id=None):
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

    # Select Subcategory mode.
    # The parent selector should now appear immediately because
    # the category level selector is outside the form.
    app.selectbox(key="category_level").set_value(
        "Subcategory"
    ).run()

    # Verify that the parent selector is visible.
    assert app.selectbox(key="parent_category")

    # Select the parent and enter the new subcategory name.
    app.selectbox(key="parent_category").set_value("Food")
    app.text_input(key="category_name").set_value("Restaurants")

    # Submit the form.
    app.button(
        key="FormSubmitter:category_creation_form-Add Category"
    ).click().run()

    assert not app.exception

    # Verify that the subcategory was saved with the correct parent.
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



def test_rename_top_level_category_through_ui(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Food")

    # Reload the app so the new category appears in the selector.
    app.run()

    app.selectbox(key="rename_category_selection").set_value(
        "Expense: Food"
    ).run()

    app.text_input(
        key=f"rename_category_name_{category_id}"
    ).set_value("Groceries")

    app.button(
        key="FormSubmitter:rename_category_form-Rename Category"
    ).click().run()

    assert not app.exception

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT name FROM categories WHERE id = ?",
            (category_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["name"] == "Groceries"


def test_rename_subcategory_through_ui(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    parent_id = create_test_category(data_dir, "Home")
    child_id = create_test_category(
        data_dir, "Electricity", parent_id=parent_id
    )

    app.run()

    app.selectbox(key="rename_category_selection").set_value(
        "Expense: Home → Electricity"
    ).run()

    app.text_input(
        key=f"rename_category_name_{child_id}"
    ).set_value("Utilities")

    app.button(
        key="FormSubmitter:rename_category_form-Rename Category"
    ).click().run()

    assert not app.exception

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT name, parent_id FROM categories WHERE id = ?",
            (child_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["name"] == "Utilities"
    assert category["parent_id"] == parent_id


def test_rename_duplicate_category_displays_error(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    create_test_category(data_dir, "Food")
    shopping_id = create_test_category(data_dir, "Shopping")

    app.run()

    app.selectbox(key="rename_category_selection").set_value(
        "Expense: Shopping"
    ).run()

    app.text_input(
        key=f"rename_category_name_{shopping_id}"
    ).set_value("Food")

    app.button(
        key="FormSubmitter:rename_category_form-Rename Category"
    ).click().run()

    assert not app.exception
    assert len(app.error) > 0

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT name FROM categories WHERE id = ?",
            (shopping_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["name"] == "Shopping"


def test_rename_blank_category_displays_error(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Food")

    app.run()

    app.selectbox(key="rename_category_selection").set_value(
        "Expense: Food"
    ).run()

    app.text_input(
        key=f"rename_category_name_{category_id}"
    ).set_value("   ")

    app.button(
        key="FormSubmitter:rename_category_form-Rename Category"
    ).click().run()

    assert not app.exception
    assert len(app.error) > 0

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT name FROM categories WHERE id = ?",
            (category_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["name"] == "Food"


def test_deactivate_category_through_ui(monkeypatch, tmp_path):
    app, data_dir = run_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Food")

    app.run()

    app.selectbox(key="deactivate_category_selection").set_value(
        "Expense: Food"
    )

    app.checkbox(key="confirm_deactivate_category").check()

    app.button(
        key="FormSubmitter:deactivate_category_form-Deactivate Category"
    ).click().run()

    assert not app.exception

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT is_active FROM categories WHERE id = ?",
            (category_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["is_active"] == 0


def test_deactivate_parent_with_active_subcategory_through_ui(
    monkeypatch, tmp_path
):
    app, data_dir = run_app(monkeypatch, tmp_path)

    parent_id = create_test_category(data_dir, "Home")

    create_test_category(
        data_dir, "Electricity", parent_id=parent_id
    )

    app.run()

    app.selectbox(key="deactivate_category_selection").set_value(
        "Expense: Home"
    )

    app.checkbox(key="confirm_deactivate_category").check()

    app.button(
        key="FormSubmitter:deactivate_category_form-Deactivate Category"
    ).click().run()

    assert not app.exception
    assert len(app.error) > 0

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT is_active FROM categories WHERE id = ?",
            (parent_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["is_active"] == 1


def test_deactivate_category_requires_confirmation(
    monkeypatch, tmp_path
):
    app, data_dir = run_app(monkeypatch, tmp_path)

    category_id = create_test_category(data_dir, "Food")

    app.run()

    app.selectbox(key="deactivate_category_selection").set_value(
        "Expense: Food"
    )

    # Do not check the confirmation checkbox.
    app.button(
        key="FormSubmitter:deactivate_category_form-Deactivate Category"
    ).click().run()

    assert not app.exception
    assert len(app.error) > 0

    connection = connect(data_dir / "personalbudget.sqlite3")
    try:
        category = connection.execute(
            "SELECT is_active FROM categories WHERE id = ?",
            (category_id,),
        ).fetchone()
    finally:
        connection.close()

    assert category["is_active"] == 1
