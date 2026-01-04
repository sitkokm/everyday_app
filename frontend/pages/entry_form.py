import streamlit as st
import pandas as pd
from datetime import date, timedelta
import utils
import backend.sheets as sheets
import backend.data_processor as data_processor
import frontend.components.components as components
import frontend.components.calendar as calendar


def entry_form(edit_data: dict = None):

    today = utils.local_today()
    df, _ = sheets.get_data()

    # Parse preset data
    if edit_data is not None:
        preset = {k: edit_data.get(k, "") for k in edit_data}
        preset_date = pd.to_datetime(preset.get("Date", today)).date()
    else:
        preset = {}
        preset_date = today

    # Initialize selected date
    if "date_input" not in st.session_state:
        st.session_state["date_input"] = preset_date

    # Initialize week start
    if "week_start" not in st.session_state:
        d = st.session_state["date_input"]
        st.session_state["week_start"] = d - timedelta(days=d.weekday())

    # Render calendar
    calendar.render_week_calendar(
        week_date=st.session_state["week_start"],
        df=df,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Toggle manual picker
    show_picker = st.checkbox("Enable manual date picker", value=False)

    if show_picker:
        new_date = st.date_input("Select Date", key="date_picker")
        st.session_state["date_input"] = new_date

    # Title
    st.markdown(
        f"""
        <div style="text-align:center; font-size:32px; font-weight:bold; margin:20px 0; color:#1f77b4;">
            {st.session_state['date_input'].strftime('%A, %B %d')}
        </div>
        """,
        unsafe_allow_html=True
    )

    # Title input
    title = st.text_input("Title of the Day", value=preset.get("Title", ""))

    # Score
    st.markdown("### Score")
    score = st.slider("Overall Score (0-100)", 0, 100, value=preset.get("Score", 50))

    # Emotions
    st.markdown("### Emotions Felt")
    components.render_emotion_buttons({}, st.session_state["date_input"])

    # People
    st.markdown("### People Interacted With")
    components.render_people_buttons([])

    # Nice / Bad
    st.markdown("### Nice Things")
    nice_list = components.list_builder_input("nice", "Nice Things", preset.get("Nice", ""))

    st.markdown("### Bad Things")
    bad_list = components.list_builder_input("bad", "Bad Things", preset.get("Bad", ""))

    # Form
    with st.form("day_stat_form"):
        st.markdown("### Random Thoughts")
        random_text = st.text_area("Random Thoughts", key="thought_box", height=100)

        submitted = st.form_submit_button("Save Entry", use_container_width=True)

        if submitted:
            row = [
                str(st.session_state["date_input"]),
                title,
                score,
                "",
                "",
                "",
                random_text,
                "",
            ]

            sheets.append_row_to_sheet(row)
            st.success("Saved!")
            st.rerun()
