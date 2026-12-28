
"""Local Streamlit application for PersonalBudget."""

from pathlib import Path

import streamlit as st

from personal_budget.categories import (
    create_category,
    deactivate_category,
    rename_category,
)
from personal_budget.configuration import ConfigurationError, load_config
from personal_budget.persistence.connection import DatabaseError, connect
from personal_budget.persistence.migrations import migrate


PROJECT_DIR = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="PersonalBudget", page_icon="💰")

try:
    config = load_config(PROJECT_DIR)
    connection = connect(config.database_path)

    try:
        schema_version = migrate(connection)
    finally:
        connection.close()

except (ConfigurationError, DatabaseError):
    st.error(
        "PersonalBudget could not initialize its local data storage. "
        "Check the configured data directory and its permissions, then restart the app."
    )
    st.stop()


st.sidebar.title("PersonalBudget")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Transactions", "Categories"],
)

if page == "Home":
    st.title("Welcome to PersonalBudget")
    st.write(
        "Your local application for managing personal "
        "and household expenses."
    )
    st.success("Local application foundation is operational.")
    st.caption(f"Database schema version: {schema_version}")
    st.info(
        "Use the sidebar to navigate. Transaction and "
        "category management will be added next."
    )

elif page == "Transactions":
    st.title("Transactions")
    st.info("Transaction management is not implemented yet.")

elif page == "Categories":
    st.title("Categories")
    st.write("Manage your expense and income categories.")

    connection = connect(config.database_path)

    try:
        categories = connection.execute(
            """
            SELECT
                id,
                name,
                category_type,
                parent_id,
                is_active
            FROM categories
            ORDER BY category_type, parent_id, sort_order, name
            """
        ).fetchall()

        active_parents = connection.execute(
            """
            SELECT id, name, category_type
            FROM categories
            WHERE parent_id IS NULL
              AND is_active = 1
            ORDER BY category_type, sort_order, name
            """
        ).fetchall()

    except DatabaseError:
        st.error("Could not load categories from the database.")
        st.stop()

    finally:
        connection.close()

    for category_type, heading in [
        ("expense", "Expense Categories"),
        ("income", "Income Categories"),
    ]:
        st.subheader(heading)

        top_level_categories = [
            category
            for category in categories
            if category["category_type"] == category_type
            and category["parent_id"] is None
        ]

        if not top_level_categories:
            st.caption("No categories yet.")

        for parent in top_level_categories:
            status = "" if parent["is_active"] else " (Inactive)"
            st.markdown(f"- **{parent['name']}**{status}")

            children = [
                category
                for category in categories
                if category["parent_id"] == parent["id"]
            ]

            for child in children:
                child_status = "" if child["is_active"] else " (Inactive)"
                st.markdown(f"  - {child['name']}{child_status}")



    st.divider()
    st.subheader("Rename Category")

    category_options = [
        {
            "id": category["id"],
            "name": category["name"],
            "category_type": category["category_type"],
            "parent_id": category["parent_id"],
        }
        for category in categories
    ]

    if not category_options:
        st.caption("Create a category first before renaming one.")
    else:
        def format_category(category):
            category_type_label = category["category_type"].title()

            if category["parent_id"] is None:
                return f"{category_type_label}: {category['name']}"

            parent = next(
                (
                    item
                    for item in categories
                    if item["id"] == category["parent_id"]
                ),
                None,
            )

            parent_name = parent["name"] if parent else "Unknown parent"

            return (
                f"{category_type_label}: "
                f"{parent_name} → {category['name']}"
            )

        selected_category = st.selectbox(
            "Select Category to Rename:",
            category_options,
            format_func=format_category,
            key="rename_category_selection",
        )

        with st.form("rename_category_form"):
            new_category_name = st.text_input(
                "New Category Name:",
                value=selected_category["name"],
                key=f"rename_category_name_{selected_category['id']}",
            )

            rename_submitted = st.form_submit_button("Rename Category")

            if rename_submitted:
                connection = connect(config.database_path)

                try:
                    rename_category(
                        connection,
                        selected_category["id"],
                        new_category_name,
                    )

                    st.success("Category renamed successfully.")
                    st.rerun()

                except ValueError as exc:
                    st.error(str(exc))

                except DatabaseError:
                    st.error("Could not rename the category.")

                finally:
                    connection.close()


    st.divider()


    st.divider()
    st.subheader("Deactivate Category")

    active_category_options = [
        {
            "id": category["id"],
            "name": category["name"],
            "category_type": category["category_type"],
            "parent_id": category["parent_id"],
        }
        for category in categories
        if category["is_active"]
    ]

    if not active_category_options:
        st.caption("There are no active categories to deactivate.")

    else:

        def format_deactivation_category(category):
            category_type_label = category["category_type"].title()

            if category["parent_id"] is None:
                return f"{category_type_label}: {category['name']}"

            parent = next(
                (
                    item
                    for item in categories
                    if item["id"] == category["parent_id"]
                ),
                None,
            )

            parent_name = parent["name"] if parent else "Unknown parent"

            return (
                f"{category_type_label}: "
                f"{parent_name} → {category['name']}"
            )

        selected_category = st.selectbox(
            "Select category to deactivate",
            active_category_options,
            format_func=format_deactivation_category,
            key="deactivate_category_selection",
        )

        with st.form("deactivate_category_form"):
            confirmed = st.checkbox(
                "I understand this category will no longer "
                "be available for new transactions.",
                key="confirm_deactivate_category",
            )

            submitted = st.form_submit_button("Deactivate Category")

            if submitted:
                if not confirmed:
                    st.error("Please confirm before deactivating the category.")

                else:
                    connection = connect(config.database_path)

                    try:
                        deactivate_category(
                            connection,
                            selected_category["id"],
                        )

                        st.success("Category deactivated successfully.")
                        st.rerun()

                    except ValueError as exc:
                        st.error(str(exc))

                    except DatabaseError:
                        st.error("Could not deactivate the category.")

                    finally:
                        connection.close()


    st.divider()
    st.subheader("Add Category")

    # These selectors are outside the form so changes trigger
    # an immediate rerun and can show/hide the parent selector.
    category_type = st.selectbox(
        "Category Type:",
        ["Expense", "Income"],
        key="category_type",
    )

    category_level = st.selectbox(
        "Category Level:",
        ["Top-level category", "Subcategory"],
        key="category_level",
    )

    # Only active top-level categories of the selected type
    # can be used as parents.
    parent_options = [
        {
            "id": category["id"],
            "name": category["name"],
            "category_type": category["category_type"],
        }
        for category in active_parents
        if category["category_type"] == category_type.lower()
    ]

    parent_id = None

    if category_level == "Subcategory":
        if parent_options:
            parent_selection = st.selectbox(
                "Parent Category:",
                parent_options,
                format_func=lambda category: category["name"],
                key="parent_category",
            )
            parent_id = parent_selection["id"]
        else:
            st.warning(
                "Create an active top-level category first "
                "before adding a subcategory."
            )

    # The form contains only the name and submit button.
    # clear_on_submit clears the name after submission.
    with st.form("category_creation_form", clear_on_submit=True):
        category_name = st.text_input(
            "Category Name:",
            key="category_name",
        )

        submitted = st.form_submit_button("Add Category")

        if submitted:
            if category_level == "Subcategory" and not parent_options:
                st.error("No active parent category is available.")
            else:
                connection = connect(config.database_path)

                try:
                    create_category(
                        connection,
                        category_name,
                        category_type.lower(),
                        parent_id,
                    )
                    st.success("Category created successfully.")
                    st.rerun()

                except ValueError as exc:
                    st.error(str(exc))

                except DatabaseError:
                    st.error("Could not save the category.")

                finally:
                    connection.close()
