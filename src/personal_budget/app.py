
"""Local Streamlit application for PersonalBudget."""


from decimal import Decimal, InvalidOperation
from pathlib import Path

import streamlit as st

from personal_budget.configuration import ConfigurationError, load_config
from personal_budget.persistence.connection import DatabaseError, connect
from personal_budget.persistence.migrations import migrate
from personal_budget.ui.pages.categories import render_categories
from personal_budget.ui.pages.home import render_home
from personal_budget.ui.pages.transactions import render_transactions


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
    render_home(schema_version)


elif page == "Transactions":
    render_transactions(config)

elif page == "Categories":
    render_categories(config)

