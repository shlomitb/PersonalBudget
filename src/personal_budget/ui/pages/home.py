
"""Home page for PersonalBudget."""

import streamlit as st


def render_home(schema_version: int) -> None:
    """Display the PersonalBudget home page."""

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
