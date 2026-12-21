"""Initial localhost-only Streamlit application screen."""

from pathlib import Path

import streamlit as st

from personal_budget.configuration import ConfigurationError, load_config
from personal_budget.persistence.connection import DatabaseError, connect
from personal_budget.persistence.migrations import migrate


PROJECT_DIR = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="PersonalBudget", page_icon="💰")
st.title("PersonalBudget")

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

st.success("Local application foundation is operational.")
st.caption(f"Database schema version: {schema_version}")
st.info("Transaction, import, reporting, and budgeting features will be added in later phases.")
