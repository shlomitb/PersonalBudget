
import sqlite3

import pytest

from personal_budget.persistence.migrations import migrate
from personal_budget.categories import create_category, deactivate_category, rename_category


@pytest.fixture
def connection():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    migrate(conn)

    yield conn

    conn.close()


def category_exists(connection, category_id):
    return connection.execute(
        "SELECT id FROM categories WHERE id = ?",
        (category_id,),
    ).fetchone() is not None


def get_category(connection, category_id):
    return connection.execute(
        "SELECT * FROM categories WHERE id = ?",
        (category_id,),
    ).fetchone()


# --------------------------------------------------
# Creating categories
# --------------------------------------------------


def test_create_expense_category(connection):
    category_id = create_category(
        connection,
        name="Groceries",
        category_type="expense",
    )

    category = get_category(connection, category_id)

    assert category["name"] == "Groceries"
    assert category["category_type"] == "expense"
    assert category["parent_id"] is None
    assert category["is_active"] == 1


def test_create_income_category(connection):
    category_id = create_category(
        connection,
        name="Salary",
        category_type="income",
    )

    category = get_category(connection, category_id)

    assert category["name"] == "Salary"
    assert category["category_type"] == "income"


def test_category_name_cannot_be_blank(connection):
    with pytest.raises(ValueError):
        create_category(
            connection,
            name="   ",
            category_type="expense",
        )


def test_invalid_category_type_is_rejected(connection):
    with pytest.raises(ValueError):
        create_category(
            connection,
            name="Something",
            category_type="other",
        )


# --------------------------------------------------
# Duplicate category names
# --------------------------------------------------


def test_duplicate_top_level_category_name_is_rejected(connection):
    create_category(connection, "Groceries", "expense")

    with pytest.raises(ValueError):
        create_category(connection, "groceries", "expense")


def test_same_name_allowed_for_different_category_types(connection):
    create_category(connection, "Other", "expense")
    create_category(connection, "Other", "income")


def test_duplicate_subcategory_under_same_parent_is_rejected(connection):
    parent_id = create_category(connection, "Home", "expense")

    create_category(
        connection,
        "Electricity",
        "expense",
        parent_id=parent_id,
    )

    with pytest.raises(ValueError):
        create_category(
            connection,
            "electricity",
            "expense",
            parent_id=parent_id,
        )


def test_same_subcategory_name_allowed_under_different_parents(connection):
    home_id = create_category(connection, "Home", "expense")
    car_id = create_category(connection, "Car", "expense")

    create_category(
        connection,
        "Repairs",
        "expense",
        parent_id=home_id,
    )

    create_category(
        connection,
        "Repairs",
        "expense",
        parent_id=car_id,
    )


# --------------------------------------------------
# Category hierarchy
# --------------------------------------------------


def test_subcategory_can_be_created(connection):
    parent_id = create_category(connection, "Home", "expense")

    child_id = create_category(
        connection,
        "Electricity",
        "expense",
        parent_id=parent_id,
    )

    child = get_category(connection, child_id)

    assert child["parent_id"] == parent_id


def test_subcategory_cannot_have_another_subcategory(connection):
    parent_id = create_category(connection, "Home", "expense")

    child_id = create_category(
        connection,
        "Electricity",
        "expense",
        parent_id=parent_id,
    )

    with pytest.raises(ValueError):
        create_category(
            connection,
            "Monthly bill",
            "expense",
            parent_id=child_id,
        )


def test_parent_and_child_must_have_same_category_type(connection):
    income_parent_id = create_category(
        connection,
        "Salary",
        "income",
    )

    with pytest.raises(ValueError):
        create_category(
            connection,
            "Bonus",
            "expense",
            parent_id=income_parent_id,
        )


def test_inactive_category_cannot_be_used_as_parent(connection):
    parent_id = create_category(connection, "Home", "expense")
    deactivate_category(connection, parent_id)

    with pytest.raises(ValueError):
        create_category(
            connection,
            "Electricity",
            "expense",
            parent_id=parent_id,
        )


# --------------------------------------------------
# Deactivating categories
# --------------------------------------------------


def test_deactivate_category_preserves_record(connection):
    category_id = create_category(
        connection,
        "Groceries",
        "expense",
    )

    deactivate_category(connection, category_id)

    category = get_category(connection, category_id)

    assert category is not None
    assert category["is_active"] == 0
    assert category["name"] == "Groceries"


def test_deactivate_category_does_not_delete_it(connection):
    category_id = create_category(
        connection,
        "Groceries",
        "expense",
    )

    deactivate_category(connection, category_id)

    assert category_exists(connection, category_id)


def test_deactivating_unknown_category_is_rejected(connection):
    with pytest.raises(ValueError):
        deactivate_category(connection, 9999)


def test_rename_category_updates_name(connection):
    category_id = create_category(connection, "Food", "expense")

    rename_category(connection, category_id, "Groceries")

    category = connection.execute(
        "SELECT name FROM categories WHERE id = ?",
        (category_id,),
    ).fetchone()

    assert category["name"] == "Groceries"


def test_rename_category_rejects_blank_name(connection):
    category_id = create_category(connection, "Food", "expense")

    with pytest.raises(ValueError, match="cannot be blank"):
        rename_category(connection, category_id, "   ")

    assert get_category(connection, category_id)["name"] == "Food"


def test_rename_category_strips_whitespace(connection):
    category_id = create_category(connection, "Food", "expense")

    rename_category(connection, category_id, "  Groceries  ")

    assert get_category(connection, category_id)["name"] == "Groceries"


def test_rename_category_rejects_duplicate_top_level_name(connection):
    create_category(connection, "Food", "expense")
    category_id = create_category(connection, "Shopping", "expense")

    with pytest.raises(ValueError):
        rename_category(connection, category_id, "Food")

    assert get_category(connection, category_id)["name"] == "Shopping"


def test_rename_category_rejects_duplicate_subcategory(connection):
    parent_id = create_category(connection, "Home", "expense")

    create_category(connection, "Electricity", "expense", parent_id)
    category_id = create_category(connection, "Water", "expense", parent_id)

    with pytest.raises(ValueError):
        rename_category(connection, category_id, "Electricity")

    assert get_category(connection, category_id)["name"] == "Water"


def test_rename_subcategory_preserves_parent_and_type(connection):
    parent_id = create_category(connection, "Home", "expense")
    category_id = create_category(
        connection, "Electricity", "expense", parent_id
    )

    rename_category(connection, category_id, "Utilities")

    category = get_category(connection, category_id)

    assert category["name"] == "Utilities"
    assert category["parent_id"] == parent_id
    assert category["category_type"] == "expense"
    assert category["id"] == category_id


def test_deactivate_parent_with_active_subcategory_is_rejected(connection):
    parent_id = create_category(connection, "Home", "expense")

    child_id = create_category(
        connection,
        "Electricity",
        "expense",
        parent_id,
    )

    with pytest.raises(
        ValueError,
        match="active subcategories",
    ):
        deactivate_category(connection, parent_id)

    # Neither category should have been deactivated.
    assert get_category(connection, parent_id)["is_active"] == 1
    assert get_category(connection, child_id)["is_active"] == 1


def test_deactivate_parent_after_deactivating_subcategory(connection):
    parent_id = create_category(connection, "Home", "expense")

    child_id = create_category(
        connection,
        "Electricity",
        "expense",
        parent_id,
    )

    deactivate_category(connection, child_id)
    deactivate_category(connection, parent_id)

    assert get_category(connection, parent_id)["is_active"] == 0
    assert get_category(connection, child_id)["is_active"] == 0