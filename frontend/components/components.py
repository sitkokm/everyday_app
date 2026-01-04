"""
Reusable UI components for the Everyday Stats App.
"""

import streamlit as st
import pandas as pd
from datetime import date
import utils
import backend.data_processor as data_processor
import config
from pathlib import Path

def load_css(path: str):
    css = Path(path).read_text()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

def render_week_calendar(selected_date: date, df: pd.DataFrame, on_date_click=None):
    """
    Render week calendar with navigation and clickable days.
    
    Args:
        selected_date: Currently selected date
        df: DataFrame with entries to check filled dates
        on_date_click: Optional callback function(date) when a day is clicked
    """
    from datetime import timedelta
    
    week_dates = utils.get_week_dates(selected_date)
    filled_dates = utils.get_filled_dates(df)
    today = utils.local_today()
    
    # Navigation buttons
    nav_col1, nav_col2, nav_col3, nav_col4 = st.columns([1, 1, 1, 5])
    
    with nav_col1:
        if st.button("◀ Prev", key="week_prev"):
            new_date = selected_date - timedelta(days=7)
            st.session_state['date_input'] = new_date
            st.session_state['date_picker'] = new_date
            st.rerun()
    
    with nav_col2:
        if st.button("Today", key="week_today"):
            today_week_start = utils.get_week_dates(today)[0]
            st.session_state['date_input'] = today_week_start
            st.session_state['date_picker'] = today
            st.rerun()
    
    with nav_col3:
        if st.button("Next ▶", key="week_next"):
            new_date = selected_date + timedelta(days=7)
            st.session_state['date_input'] = new_date
            st.session_state['date_picker'] = new_date
            st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Create columns for each day
    cols = st.columns(7)
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    
    for i, (col, date_val) in enumerate(zip(cols, week_dates)):
        with col:
            is_filled = date_val in filled_dates
            is_selected = date_val == selected_date
            is_today = date_val == today
            
            # Determine style based on priority: selected > today > filled > normal
            # Filled days: green background
            # Today: red border
            # Selected: blue border
            
            # Base style for all days
            base_style = "padding: 10px; border-radius: 10px; text-align: center; font-weight: bold; font-size: 16px;"
            
            if is_selected and is_today:
                # Selected AND today: blue border + red border (both)
                if is_filled:
                    day_style = f"{base_style} background-color: #4CAF50; color: white; border: 3px solid #2196F3; box-shadow: 0 0 0 2px #f44336;"
                else:
                    day_style = f"{base_style} background-color: #e3f2fd; border: 3px solid #2196F3; box-shadow: 0 0 0 2px #f44336;"
                day_text = f"{day_names[i]}\n{date_val.strftime('%d')}"
                if is_filled:
                    day_text = f"✅ {day_text}"
            elif is_selected:
                # Selected day: blue border
                if is_filled:
                    day_style = f"{base_style} background-color: #4CAF50; color: white; border: 3px solid #2196F3;"
                else:
                    day_style = f"{base_style} background-color: #e3f2fd; border: 3px solid #2196F3;"
                day_text = f"{day_names[i]}\n{date_val.strftime('%d')}"
                if is_filled:
                    day_text = f"✅ {day_text}"
            elif is_today:
                # Today: red border
                if is_filled:
                    day_style = f"{base_style} background-color: #4CAF50; color: white; border: 3px solid #f44336;"
                else:
                    day_style = f"{base_style} background-color: #ffebee; border: 3px solid #f44336;"
                day_text = f"{day_names[i]}\n{date_val.strftime('%d')}"
                if is_filled:
                    day_text = f"✅ {day_text}"
            elif is_filled:
                # Filled day: green background
                day_style = f"{base_style} background-color: #4CAF50; color: white; border: 2px solid #2E7D32;"
                day_text = f"✅ {day_names[i]}\n{date_val.strftime('%d')}"
            else:
                # Normal day
                day_style = f"{base_style} border: 1px solid #ddd; background-color: #fafafa;"
                day_text = f"{day_names[i]}\n{date_val.strftime('%d')}"
            
            # Create clickable button with proper styling
            day_key = f"day_click_{date_val.strftime('%Y%m%d')}"
            checkmark = "✅ " if is_filled else ""
            button_label = f"{checkmark}{day_names[i]}\n{date_val.strftime('%d')}"
            
            # Use button but apply styling via container
            # Streamlit buttons don't easily accept custom CSS, so we'll style the container
            button_clicked = st.button(
                button_label,
                key=day_key,
                use_container_width=True,
                help=f"Click to select {date_val.strftime('%B %d, %Y')}"
            )
            
            # Apply custom styling via CSS targeting the button
            # Note: Using a workaround with st.markdown to inject CSS
            # Streamlit generates keys, so we target by button text content or use JavaScript
            st.markdown(f"""
                <style>
                div[data-testid="column"]:has(button[data-testid="baseButton-{day_key}"]) button {{
                    {day_style}
                    width: 100% !important;
                    min-height: 60px !important;
                    white-space: pre-line !important;
                }}
                </style>
            """, unsafe_allow_html=True)
            
            if button_clicked:
                st.session_state['date_input'] = date_val
                st.session_state['date_picker'] = date_val
                if on_date_click:
                    on_date_click(date_val)
                st.rerun()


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
    """Render score inputs for selected emotions with step size of 5."""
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
                    step=5,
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

