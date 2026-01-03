"""
Reusable UI components for the Everyday Stats App.
"""

import streamlit as st
import pandas as pd
from datetime import date
import utils
import backend.data_processor as data_processor
import config


def render_week_calendar(selected_date: date, df: pd.DataFrame):
    """Render week calendar with filled days and current day highlight."""
    week_dates = utils.get_week_dates(selected_date)
    filled_dates = utils.get_filled_dates(df)
    
    # Create columns for each day
    cols = st.columns(7)
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    
    for i, (col, date_val) in enumerate(zip(cols, week_dates)):
        with col:
            is_filled = date_val in filled_dates
            is_selected = date_val == selected_date
            is_today = date_val == utils.local_today()
            
            # Style based on state
            if is_selected:
                st.markdown(f"""
                    <div style="text-align: center; padding: 10px; background-color: #4CAF50; color: white; 
                                border-radius: 10px; font-weight: bold; font-size: 16px;">
                        {day_names[i]}<br>{date_val.strftime('%d')}
                    </div>
                """, unsafe_allow_html=True)
            elif is_filled:
                st.markdown(f"""
                    <div style="text-align: center; padding: 10px; background-color: #e8f5e9; 
                                border-radius: 10px; border: 2px solid #4CAF50;">
                        ✅ {day_names[i]}<br>{date_val.strftime('%d')}
                    </div>
                """, unsafe_allow_html=True)
            elif is_today:
                st.markdown(f"""
                    <div style="text-align: center; padding: 10px; background-color: #fff9c4; 
                                border-radius: 10px; border: 2px solid #fbc02d;">
                        {day_names[i]}<br>{date_val.strftime('%d')}
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div style="text-align: center; padding: 10px; border: 1px solid #ddd; 
                                border-radius: 10px;">
                        {day_names[i]}<br>{date_val.strftime('%d')}
                    </div>
                """, unsafe_allow_html=True)


def list_builder_input(key_prefix: str, label: str, default_value: str = ""):
    """Create a list builder input field."""
    # Initialize session state for the list
    list_key = f"{key_prefix}_list"
    input_key = f"{key_prefix}_input"
    clear_key = f"{key_prefix}_clear"
    
    if list_key not in st.session_state:
        # Parse default value
        if default_value:
            st.session_state[list_key] = data_processor.parse_list(default_value)
        else:
            st.session_state[list_key] = []
    
    # Initialize clear counter to force widget reset
    if clear_key not in st.session_state:
        st.session_state[clear_key] = 0
    
    # Display current items
    if st.session_state[list_key]:
        st.write(f"**{label}:**")
        for i, item in enumerate(st.session_state[list_key]):
            col1, col2 = st.columns([10, 1])
            with col1:
                st.write(f"• {item}")
            with col2:
                if st.button("🗑️", key=f"delete_{key_prefix}_{i}"):
                    st.session_state[list_key].pop(i)
                    st.rerun()
    
    # Use a form to enable Enter key submission
    with st.form(key=f"form_{key_prefix}_{st.session_state[clear_key]}", clear_on_submit=True):
        col1, col2 = st.columns([4, 1])
        with col1:
            new_item = st.text_input(
                f"Add new item to {label}",
                key=f"{input_key}_{st.session_state[clear_key]}",
                placeholder="Type and press Enter to add",
                label_visibility="collapsed"
            )
        with col2:
            submitted = st.form_submit_button("Add", use_container_width=True)
        
        if submitted:
            if new_item and new_item.strip():
                st.session_state[list_key].append(new_item.strip())
                # Increment clear counter to force widget reset on next render
                st.session_state[clear_key] += 1
                st.rerun()
    
    return st.session_state[list_key]


def render_emotion_buttons(selected_emotions: dict, date: date):
    """Render emotion selection buttons in a grid layout."""
    # Create button grid (2 rows)
    emotion_cols = st.columns(4)
    for idx, emotion in enumerate(config.EMOTIONS):
        col_idx = idx % 4
        with emotion_cols[col_idx]:
            is_selected = emotion in selected_emotions
            button_label = f"✓ {emotion}" if is_selected else emotion
            button_type = "primary" if is_selected else "secondary"
            
            if st.button(button_label, key=f"emotion_{emotion}", use_container_width=True, type=button_type):
                if emotion in selected_emotions:
                    del selected_emotions[emotion]
                else:
                    selected_emotions[emotion] = None
                st.rerun()


def render_emotion_scores(selected_emotions: dict):
    """Render score inputs for selected emotions."""
    if selected_emotions:
        st.markdown("**Emotion Scores (optional):**")
        score_cols = st.columns(min(len(selected_emotions), 4))
        for idx, (emotion, current_score) in enumerate(selected_emotions.items()):
            with score_cols[idx % len(score_cols)]:
                score_val = st.number_input(
                    f"{emotion} score",
                    min_value=0,
                    max_value=100,
                    value=int(current_score) if current_score else 50,
                    key=f"emotion_score_{emotion}"
                )
                selected_emotions[emotion] = score_val


def render_people_buttons(selected_people: list):
    """Render people selection buttons in a grid layout."""
    # Create button grid (2 rows)
    people_cols = st.columns(4)
    for idx, person in enumerate(config.PEOPLE):
        col_idx = idx % 4
        with people_cols[col_idx]:
            is_selected = person in selected_people
            button_label = f"✓ {person}" if is_selected else person
            button_type = "primary" if is_selected else "secondary"
            
            if st.button(button_label, key=f"people_{person}", use_container_width=True, type=button_type):
                if person in selected_people:
                    selected_people.remove(person)
                else:
                    selected_people.append(person)
                st.rerun()

