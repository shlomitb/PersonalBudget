
"""Initial localhost-only Streamlit application screen."""

from pathlib import Path

import streamlit as st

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
    st.info("Category management is not implemented yet.")
