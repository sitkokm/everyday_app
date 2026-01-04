import streamlit as st
import pandas as pd
from datetime import date, timedelta
import utils
import backend.sheets as sheets
import backend.data_processor as data_processor
import frontend.components.components as components
import frontend.components.calendar as calendar


def entry_form(edit_data: dict = None):
    # load data
    today = utils.local_today()
    df, _ = sheets.get_data()

    # Parse preset data
    if edit_data is not None:
        # preset date
        preset = {k: edit_data.get(k, "") for k in edit_data}
        preset_date = preset.get("Date", today)
        if isinstance(preset_date, str):
            try:
                preset_date = pd.to_datetime(preset_date).date()  # type: ignore
            except:
                preset_date = today
        # preset checkboxes
        preset['Emotions'] = data_processor.parse_emotions_with_scores(preset.get('Emotions', ""))
        preset['People'] = data_processor.parse_checkbox(preset.get('People'))
        try:
            preset['Score'] = int(float(preset.get('Score', 50)))
        except (ValueError, TypeError):
            preset['Score'] = 50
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

    # ------------- CHECKBOXES  -------------
    # Initialize session state for emotions and people (outside form)
    date_input = st.session_state['date_input']

    emotion_init_key = f"emotions_init_{str(date_input)}"
    if emotion_init_key not in st.session_state or edit_data is not None:
        st.session_state['selected_emotions'] = preset.get('Emotions', {})
        if isinstance(st.session_state['selected_emotions'], list):
            # Convert old format to new format
            st.session_state['selected_emotions'] = {
                e: None for e in st.session_state['selected_emotions']
            }
        st.session_state[emotion_init_key] = True

    people_init_key = f"people_init_{str(date_input)}"
    if people_init_key not in st.session_state or edit_data is not None:
        st.session_state['selected_people'] = preset.get('People', [])
        if not isinstance(st.session_state['selected_people'], list):
            st.session_state['selected_people'] = data_processor.parse_checkbox(
                st.session_state['selected_people']
            )
        st.session_state[people_init_key] = True

    # Emotions - button grid with optional scores (OUTSIDE form)
    st.markdown("### Emotions Felt")
    components.render_emotion_buttons(st.session_state['selected_emotions'], date_input)
    components.render_emotion_scores(st.session_state['selected_emotions'])

    st.markdown("<br>", unsafe_allow_html=True)

    # People - button grid (OUTSIDE form)
    st.markdown("### People Interacted With")
    components.render_people_buttons(st.session_state['selected_people'])

    st.markdown("<br>", unsafe_allow_html=True)

    # Nice / Bad
    st.markdown("### Nice Things")
    nice_list = components.list_builder_input("nice", "Nice Things", preset.get("Nice", ""))

    st.markdown("### Bad Things")
    bad_list = components.list_builder_input("bad", "Bad Things", preset.get("Bad", ""))

    st.markdown("### Random Thoughts")
    random_text = st.text_area("Random Thoughts", key="thought_box", height=100)

    st.markdown("<br>", unsafe_allow_html=True)

    # Form starts here - only for text inputs and submission
    with st.form("day_stat_form"):
        submitted = st.form_submit_button("Save Entry", use_container_width=True)

        if submitted:
            # Prepare data with new formats
            emotions_str = data_processor.to_str_emotions_with_scores(
                st.session_state.get('selected_emotions', {})
            )
            people_str = data_processor.to_str_checkbox(st.session_state.get('selected_people', []))
            nice_str = data_processor.to_str_list(nice_list)
            bad_str = data_processor.to_str_list(bad_list)

            row = [
                str(date_input),
                title,
                score,
                emotions_str,
                nice_str,
                bad_str,
                random_text,
                people_str
            ]

            try:
                df, ws = sheets.get_data()

                # Check for duplication (only for new entries, not when editing)
                if edit_data is None and not df.empty:
                    date_str = str(date_input)
                    # Handle both string and date comparisons
                    existing = df[df['Date'].astype(str).str[:10] == date_str]
                    if not existing.empty:
                        st.warning("Entry for this date exists. To edit, use Previous Entries tab.")
                        return None

                if edit_data is not None:
                    # Update existing entry
                    date_str = str(date_input)
                    idx = df[df['Date'].astype(str).str[:10] == date_str].index
                    if len(idx):
                        df.loc[idx[0]] = row
                        if sheets.update_sheet_all_records_config(df):
                            st.balloons()
                            st.success("✅ Entry updated successfully!")
                            st.rerun()
                else:
                    # Add new entry
                    if sheets.append_row_to_sheet(row):
                        st.balloons()
                        st.success("✅ Entry saved successfully!")
                        # Clear session state for next entry
                        st.session_state['selected_emotions'] = {}
                        st.session_state['selected_people'] = []
                        if 'nice_list' in st.session_state:
                            st.session_state['nice_list'] = []
                        if 'bad_list' in st.session_state:
                            st.session_state['bad_list'] = []
                        st.rerun()
            except Exception as e:
                st.error(f"Error saving entry: {str(e)}")

            return None

        return None