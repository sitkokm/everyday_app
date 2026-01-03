"""
Page views for the Everyday Stats App.
Contains dashboard, entry form, and previous entries pages.
"""

import streamlit as st
import pandas as pd
from datetime import date
import utils
import backend.sheets as sheets
import backend.data_processor as data_processor
import frontend.components as components
import config


def main_dashboard(df: pd.DataFrame):
    """Render the main dashboard page."""
    st.title("Everyday Stats Dashboard")
    st.write("A quick overview of your stats.")
    
    if df.empty:
        st.info("No stats recorded yet.")
        return

    # Check if required columns exist
    required_columns = ['Date', 'Title', 'Score', 'Emotions', 'People']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        st.error(f"Missing required columns: {', '.join(missing_columns)}")
        st.info("Please make sure your Google Sheet has the correct column headers.")
        return

    latest = df.iloc[-1].to_dict()  # Convert Series to dict for safe access
    date_val = latest.get('Date', 'N/A')
    title_val = latest.get('Title', 'N/A')
    score_val = latest.get('Score', 'N/A')
    emotions_val = latest.get('Emotions', 'N/A')
    people_val = latest.get('People', 'N/A')
    
    st.markdown(f"### Latest Entry: {date_val} - {title_val}")
    st.write(f"**Score:** {score_val}/100")
    st.write(f"**Emotions:** {emotions_val}")
    st.write(f"**People Interacted:** {people_val}")

    # Trend: Line graph of scores
    st.subheader("Score Trend")
    try:
        if 'Score' in df.columns:
            df_copy = df.copy()
            df_copy['Date'] = pd.to_datetime(df_copy['Date'])
            # Convert Score to numeric, handling any non-numeric values
            df_copy['Score'] = pd.to_numeric(df_copy['Score'], errors='coerce')
            df_copy = df_copy.dropna(subset=['Score', 'Date'])
            if not df_copy.empty:
                st.line_chart(df_copy.set_index('Date')['Score'])
            else:
                st.info("No valid score data to display.")
        else:
            st.warning("Score column not found in data.")
    except Exception as e:
        st.warning(f"Could not display score trend: {str(e)}")

    # Average score/Emotion count:
    st.subheader("Emotions Frequency")
    emo_counts = {}
    if 'Emotions' in df.columns:
        for row in df['Emotions']:
            if pd.notna(row):  # Check for NaN values
                for emo in data_processor.parse_checkbox(row):
                    emo_counts[emo] = emo_counts.get(emo, 0) + 1
    if emo_counts:
        emo_df = pd.DataFrame({'Emotion': list(emo_counts.keys()), 'Count': list(emo_counts.values())})
        st.bar_chart(emo_df.set_index('Emotion'))
    else:
        st.info("No emotions recorded yet.")


def entry_form(edit_data: dict = None):
    """Render the entry form page."""
    st.title("Record Today's Stats")
    today = utils.local_today()
    
    # Load existing data to check filled dates
    df, _ = sheets.get_data()
    
    # Parse preset data if editing
    if edit_data is not None:
        preset = {k: edit_data.get(k, "") for k in edit_data}
        preset['Emotions'] = data_processor.parse_emotions_with_scores(preset.get('Emotions', ""))
        preset['People'] = data_processor.parse_checkbox(preset.get('People'))
        try:
            preset['Score'] = int(float(preset.get('Score', 50)))
        except (ValueError, TypeError):
            preset['Score'] = 50
        # Handle date conversion
        preset_date = preset.get("Date", today)
        if isinstance(preset_date, str):
            try:
                preset_date = pd.to_datetime(preset_date).date()  # type: ignore
            except:
                preset_date = today
        preset['Nice'] = data_processor.parse_list(preset.get('Nice', ""))
        preset['Bad'] = data_processor.parse_list(preset.get('Bad', ""))
    else:
        preset = {}
        preset_date = today
    
    # Date display on top with week calendar
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Date picker - centered and bigger
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        date_input = st.date_input("Select Date", value=preset_date, key="date_picker")
        
        # Display selected date prominently
        st.markdown(f"""
            <div style="text-align: center; font-size: 32px; font-weight: bold; 
                        margin: 20px 0; color: #1f77b4;">
                {date_input.strftime('%A, %B %d, %Y')}
            </div>
        """, unsafe_allow_html=True)
    
    # Week calendar visualization
    components.render_week_calendar(date_input, df)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Initialize session state for emotions and people (outside form)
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
    
    # Nice Things - list builder (OUTSIDE form - uses buttons)
    st.markdown("### Nice Things That Happened")
    nice_list = components.list_builder_input("nice", "Nice Things", preset.get('Nice', ""))
    
    # Bad Things - list builder (OUTSIDE form - uses buttons)
    st.markdown("### Bad Things That Happened")
    bad_list = components.list_builder_input("bad", "Bad Things", preset.get('Bad', ""))
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Form starts here - only for text inputs and submission
    with st.form("day_stat_form"):
        # Title - middle aligned and bigger
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            title = st.text_input(
                "Title of the Day",
                value=preset.get("Title", ""),
                help="Enter the title for this day"
            )
            
            # Display title prominently (centered)
            display_title = title if title else "Enter Title Above"
            st.markdown(f"""
                <div style="text-align: center; font-size: 28px; font-weight: bold; margin: 20px 0;">
                    {display_title}
                </div>
            """, unsafe_allow_html=True)
        
        # Score - alone in a row
        st.markdown("### Score")
        score = st.slider(
            "Overall Score (0-100)",
            0,
            100,
            value=preset.get('Score', 50),
            help="Rate your overall day from 0 to 100"
        )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Random Thoughts - regular text area
        st.markdown("### Random Thoughts")
        random_text = st.text_area(
            "Random Thoughts",
            key="thought_box",
            height=100,
            value=preset.get('Random', "")
        )
        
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


def previous_entries(df: pd.DataFrame):
    """Render the previous entries page."""
    st.title("Previous Entries")
    if df.empty:
        st.info("No stats recorded yet.")
        return
    
    # Check if required columns exist
    required_columns = ['Date', 'Title', 'Score', 'Emotions', 'People']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        st.error(f"Missing required columns: {', '.join(missing_columns)}")
        st.info("Please make sure your Google Sheet has the correct column headers.")
        return
    
    try:
        df_shown = df.sort_values('Date', ascending=False).reset_index(drop=True)
        display_columns = ['Date', 'Title', 'Score', 'Emotions', 'People']
        available_display_columns = [col for col in display_columns if col in df_shown.columns]
        st.dataframe(df_shown[available_display_columns], use_container_width=True)

        chosen = st.selectbox("Select date to view / edit", options=df_shown['Date'].tolist())
        if chosen:
            entry = df_shown[df_shown['Date'] == chosen].iloc[0].to_dict()
            st.markdown("#### Full Entry")
            st.markdown(f"**Title:** {entry.get('Title', 'N/A')}")
            st.markdown(f"**Score:** {entry.get('Score', 'N/A')}")
            
            # Format emotions with scores
            emotions_data = data_processor.parse_emotions_with_scores(entry.get('Emotions', ''))
            if emotions_data:
                emo_text = ", ".join([
                    f"{emo}({score})" if score else emo
                    for emo, score in emotions_data.items()
                ])
                st.markdown(f"**Emotions:** {emo_text}")
            else:
                st.markdown(f"**Emotions:** N/A")
            
            # Format Nice and Bad as lists
            nice_list = data_processor.parse_list(entry.get('Nice', ''))
            if nice_list:
                st.markdown("**Nice Things:**")
                for item in nice_list:
                    st.markdown(f"• {item}")
            else:
                st.markdown(f"**Nice Things:** N/A")
            
            bad_list = data_processor.parse_list(entry.get('Bad', ''))
            if bad_list:
                st.markdown("**Bad Things:**")
                for item in bad_list:
                    st.markdown(f"• {item}")
            else:
                st.markdown(f"**Bad Things:** N/A")
            
            st.markdown(f"**Random Thoughts:** {entry.get('Random', 'N/A')}")
            st.markdown(f"**People Interacted:** {entry.get('People', 'N/A')}")

            if st.button("Edit this entry"):
                st.session_state['edit_data'] = entry
                st.rerun()
    except Exception as e:
        st.error(f"Error displaying entries: {str(e)}")

