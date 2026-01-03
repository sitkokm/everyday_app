"""
Main entry point for the Everyday Stats App.
This is the Streamlit application that ties everything together.
"""

import streamlit as st
import config
import backend.sheets as sheets
import frontend.pages as pages


def main():
    """Main application function."""
    # Load data
    df, ws = sheets.get_data()

    # Debug mode
    if config.DEBUG:
        st.write(df.head(5))

    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to...",
        ("Dashboard", "Record Today's Stats", "Previous Entries"),
        index=0
    )

    # Initialize session state
    if 'edit_data' not in st.session_state:
        st.session_state['edit_data'] = None

    # Route to appropriate page
    if page == "Dashboard":
        pages.main_dashboard(df)
        st.session_state['edit_data'] = None
    elif page == "Record Today's Stats":
        pages.entry_form(st.session_state.get('edit_data'))
        st.session_state['edit_data'] = None
    elif page == "Previous Entries":
        pages.previous_entries(df)
        st.session_state['edit_data'] = None


if __name__ == "__main__":
    main()

