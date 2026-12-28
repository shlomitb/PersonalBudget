
"""Local Streamlit application for PersonalBudget."""

from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
import streamlit as st

from personal_budget.categories import (
    create_category,
    deactivate_category,
    rename_category,
)
from personal_budget.configuration import ConfigurationError, load_config
from personal_budget.persistence.connection import DatabaseError, connect
from personal_budget.persistence.migrations import migrate
from personal_budget.transactions import create_transaction


PROJECT_DIR = Path(__file__).resolve().parents[2]

def amount_to_minor_units(value: str, allow_zero: bool = False) -> int:
    """Convert a decimal amount into integer minor currency units."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError("Please enter an amount.")

    try:
        amount = Decimal(value.strip())
    except InvalidOperation as exc:
        raise ValueError("Amount must be a valid number.") from exc

    if not amount.is_finite():
        raise ValueError("Amount must be a valid finite number.")

    if amount < 0 or (amount == 0 and not allow_zero):
        raise ValueError("Amount must be positive.")

    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount cannot have more than two decimal places.")

    return int(amount * 100)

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
    st.subheader("Add Transaction")

    # Load active categories for the transaction form.
    connection = connect(config.database_path)

    try:
        category_rows = connection.execute(
            """
            SELECT
                c.id,
                c.name,
                c.category_type,
                c.parent_id,
                p.name AS parent_name
            FROM categories AS c
            LEFT JOIN categories AS p
                ON p.id = c.parent_id
            WHERE c.is_active = 1
            ORDER BY c.category_type, c.parent_id, c.name
            """
        ).fetchall()

    except DatabaseError:
        st.error("Could not load categories.")
        st.stop()

    finally:
        connection.close()

    # Transaction type and ownership are outside the form
    # so the other fields can respond immediately.
    transaction_type_options = {
        "Expense": "expense",
        "Income": "income",
        "Refund": "refund",
        "Reimbursement": "reimbursement",
        "Transfer": "transfer",
        "Credit-card payment": "credit_card_payment",
        "Excluded": "excluded",
        "Unclassified": "unclassified",
    }

    transaction_type_label = st.selectbox(
        "Transaction Type:",
        list(transaction_type_options),
        key="transaction_type",
    )

    transaction_type = transaction_type_options[transaction_type_label]

    ownership_options = {
        "Personal": "personal",
        "Household": "household",
    }

    ownership_label = st.selectbox(
        "Ownership:",
        list(ownership_options),
        key="transaction_ownership",
    )

    ownership = ownership_options[ownership_label]

    # Determine whether this transaction requires a category.
    category_type = None

    if transaction_type in {"expense", "refund", "reimbursement"}:
        category_type = "expense"
    elif transaction_type == "income":
        category_type = "income"

    selected_category = None
    category_options = []

    if category_type is not None:
        category_options = [
            {
                "id": category["id"],
                "name": category["name"],
                "parent_id": category["parent_id"],
                "parent_name": category["parent_name"],
            }
            for category in category_rows
            if category["category_type"] == category_type
        ]

        if category_options:
            def format_transaction_category(category):
                if category["parent_id"] is None:
                    return category["name"]

                return (
                    f"{category['parent_name']} → "
                    f"{category['name']}"
                )

            selected_category = st.selectbox(
                "Category:",
                category_options,
                format_func=format_transaction_category,
                key="transaction_category",
            )
        else:
            st.warning(
                f"No active {category_type} categories are available. "
                "Create a category before entering this transaction."
            )

    # Reset billing date controls after a successful save.
    # This runs before the widgets are created.
    if st.session_state.pop("reset_transaction_billing_date", False):
        st.session_state["transaction_has_billing_date"] = False
        st.session_state["transaction_billing_date"] = date.today()

    # Display the success message after the page reruns.
    if st.session_state.pop("transaction_saved_message", False):
        st.success("Transaction saved successfully.")

    # Optional billing date.
    has_billing_date = st.checkbox(
        "Enter a billing date",
        key="transaction_has_billing_date",
    )

    billing_date = None

    if has_billing_date:
        billing_date = st.date_input(
            "Billing Date:",
            value=date.today(),
            key="transaction_billing_date",
        )

    # Payment source options depend on transaction type.
    payment_source_options = {
        "Credit card": "credit_card",
        "Cash": "cash",
        "Bank transfer": "bank_transfer",
        "Direct debit": "direct_debit",
        "Other": "other",
        "Unknown": "unknown",
    }

    if transaction_type == "credit_card_payment":
        allowed_payment_sources = ["Credit card"]

    elif transaction_type == "transfer":
        allowed_payment_sources = ["Bank transfer"]

    else:
        allowed_payment_sources = list(payment_source_options)

    # Reset the selection if it is no longer valid.
    current_payment_source = st.session_state.get(
        "transaction_payment_source"
    )

    if current_payment_source not in allowed_payment_sources:
        st.session_state["transaction_payment_source"] = (
            allowed_payment_sources[0]
        )

    payment_source_label = st.selectbox(
        "Payment Source:",
        allowed_payment_sources,
        key="transaction_payment_source",
    )

    payment_source = payment_source_options[payment_source_label]

    # The amount and remaining fields are inside the form.
    with st.form("transaction_creation_form", clear_on_submit=True):

        transaction_date = st.date_input(
            "Transaction Date:",
            value=date.today(),
            key="transaction_date",
        )

        amount_text = st.text_input(
            "Amount:",
            key="transaction_amount",
            placeholder="For example: 125.50",
        )

        currency = st.selectbox(
            "Currency:",
            ["ILS", "USD"],
            key="transaction_currency",
        )

        household_allocation_text = None

        if ownership == "household":
            household_allocation_text = st.text_input(
                "Household Allocation:",
                key="transaction_household_allocation",
                placeholder="Optional amount",
            )

        description = st.text_input(
            "Description:",
            key="transaction_description",
        )

        notes = st.text_area(
            "Notes:",
            key="transaction_notes",
        )

        submitted = st.form_submit_button("Save Transaction")

        if submitted:
            try:
                amount_minor = amount_to_minor_units(amount_text)

                household_allocation_minor = None

                if (
                    ownership == "household"
                    and household_allocation_text
                    and household_allocation_text.strip()
                ):
                    household_allocation_minor = amount_to_minor_units(
                        household_allocation_text,
                        allow_zero=True,
                    )

                if category_type is not None and selected_category is None:
                    raise ValueError(
                        f"An active {category_type} category is required."
                    )

                connection = connect(config.database_path)

                try:
                    create_transaction(
                        connection,
                        transaction_date=transaction_date.isoformat(),
                        billing_date=(
                            billing_date.isoformat()
                            if billing_date is not None
                            else None
                        ),
                        amount_minor=amount_minor,
                        currency=currency,
                        transaction_type=transaction_type,
                        ownership=ownership,
                        payment_source=payment_source,
                        category_id=(
                            selected_category["id"]
                            if selected_category is not None
                            else None
                        ),
                        household_allocation_minor=household_allocation_minor,
                        description=description,
                        notes=notes,
                    )

                finally:
                    connection.close()

                st.session_state["reset_transaction_billing_date"] = True
                st.session_state["transaction_saved_message"] = True
                st.rerun()

            except ValueError as exc:
                st.error(str(exc))

            except DatabaseError:
                st.error("Could not save the transaction.")


    # --------------------------------------------------
    # Display saved transactions
    # --------------------------------------------------

    st.divider()
    st.subheader("Recorded Transactions")

    connection = connect(config.database_path)

    try:
        transaction_rows = connection.execute(
            """
            SELECT
                t.id,
                t.transaction_date,
                t.billing_date,
                t.amount_minor,
                t.currency,
                t.transaction_type,
                t.ownership,
                t.payment_source,
                t.description,
                c.name AS category_name,
                c.parent_id,
                p.name AS parent_name
            FROM transactions AS t
            LEFT JOIN categories AS c
                ON t.category_id = c.id
            LEFT JOIN categories AS p
                ON c.parent_id = p.id
            ORDER BY t.transaction_date DESC, t.id DESC
            """
        ).fetchall()

    except DatabaseError:
        st.error("Could not load transactions.")
        st.stop()

    finally:
        connection.close()

    if not transaction_rows:
        st.info("No transactions recorded yet.")

    else:
        transaction_type_labels = {
            "expense": "Expense",
            "income": "Income",
            "refund": "Refund",
            "reimbursement": "Reimbursement",
            "transfer": "Transfer",
            "credit_card_payment": "Credit-card payment",
            "excluded": "Excluded",
            "unclassified": "Unclassified",
        }

        payment_source_labels = {
            "credit_card": "Credit card",
            "cash": "Cash",
            "bank_transfer": "Bank transfer",
            "direct_debit": "Direct debit",
            "other": "Other",
            "unknown": "Unknown",
        }

        display_rows = []

        for transaction in transaction_rows:
            # Format the category, including its parent when applicable.
            if transaction["category_name"] is None:
                category_display = "—"

            elif transaction["parent_id"] is not None:
                category_display = (
                    f"{transaction['parent_name']} → "
                    f"{transaction['category_name']}"
                )

            else:
                category_display = transaction["category_name"]

            # Format the amount without converting currencies.
            amount = (
                Decimal(transaction["amount_minor"])
                / Decimal(100)
            )

            amount_text = f"{amount:,.2f}"

            currency_symbol = {
                "ILS": "₪",
                "USD": "$",
            }.get(transaction["currency"], transaction["currency"] + " ")

            if transaction["transaction_type"] in {
                "refund",
                "reimbursement",
            }:
                formatted_amount = f"-{currency_symbol}{amount_text}"
            else:
                formatted_amount = f"{currency_symbol}{amount_text}"

            display_rows.append(
                {
                    "Date": transaction["transaction_date"],
                    "Description": transaction["description"] or "",
                    "Type": transaction_type_labels[
                        transaction["transaction_type"]
                    ],
                    "Category": category_display,
                    "Ownership": transaction["ownership"].title(),
                    "Payment Source": payment_source_labels[
                        transaction["payment_source"]
                    ],
                    "Amount": formatted_amount,
                    "Billing Date": transaction["billing_date"] or "—",
                }
            )

        columns = [
            "Date",
            "Amount",
            "Type",
            "Description",
            "Category",
            "Ownership",
            "Payment Source",
            "Billing Date",
        ]

        transactions_df = pd.DataFrame(
            display_rows,
            columns=columns,
        )

        st.dataframe(
            transactions_df,
            key="transactions_table",
            hide_index=True,
            use_container_width=True,
        )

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
