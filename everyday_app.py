import streamlit as st
import pandas as pd
from datetime import datetime
import pytz
import gspread
from google.oauth2.service_account import (Credentials)

DEBUG = True

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

@st.cache_resource
def get_gspread_client():
    creds_info = st.secrets["gcp_service_account"]
    creds = Credentials.from_service_account_info(creds_info, scopes=SCOPES)
    return gspread.authorize(creds)

def load_sheet_as_df(spreadsheet_id: str, worksheet_name: str) -> pd.DataFrame:
    client = get_gspread_client()
    sh = client.open_by_key(spreadsheet_id)
    ws = sh.worksheet(worksheet_name)
    data = ws.get_all_records()  # list of dicts
    return pd.DataFrame(data)

def append_row(spreadsheet_id: str, worksheet_name: str, row: list):
    client = get_gspread_client()
    sh = client.open_by_key(spreadsheet_id)
    ws = sh.worksheet(worksheet_name)
    ws.append_row(row)


# ----------- CONFIG: Google Sheet -----------
SPREADSHEET_ID = "1KURnHLSlHprBAHpq-4H8row-o3NzjTR1iLaHNLfMzQQ"
WORKSHEET_NAME = "1"  # or whatever tab name

@st.cache_data(show_spinner="Loading data from Google Sheets...")
def get_data():
    df = load_sheet_as_df(SPREADSHEET_ID, WORKSHEET_NAME)
    return df, None

def append_row_to_sheet(row):
    """Appends a new row to the Google Sheet."""
    try:
        append_row(SPREADSHEET_ID, WORKSHEET_NAME, row)
        return True
    except Exception as e:
        st.error(f"Error appending row: {str(e)}")
        return False

def update_sheet_all_records(df):
    """Updates the entire Google Sheet with the DataFrame."""
    try:
        client = get_gspread_client()
        sh = client.open_by_key(SPREADSHEET_ID)
        ws = sh.worksheet(WORKSHEET_NAME)
        
        # Clear existing data
        ws.clear()
        
        # Add headers and data
        if not df.empty:
            headers = df.columns.values.tolist()
            values = df.values.tolist()
            ws.append_rows([headers] + values)
        else:
            # If empty, just add headers
            headers = ["Date", "Title", "Score", "Emotions", "Nice", "Bad", "Random", "People"]
            ws.append_row(headers)
        return True
    except Exception as e:
        st.error(f"Error updating sheet: {str(e)}")
        return False

# ----------- UTILITIES -----------
EMOTIONS = [
    "Happy", "Sad", "Angry", "Excited", "Anxious",
    "Content", "Lonely", "Motivated"
]
PEOPLE = [
    "Rodzice", "Maciek", "Magda", "Gosia", "Kamil", "Zdalnie", "Praca", "Inne"
]

def to_str_checkbox(list_val):
    return ", ".join(list_val)

def parse_checkbox(cell_val):
    if isinstance(cell_val, list): return cell_val
    if not cell_val: return []
    return [x.strip() for x in cell_val.split(",") if x.strip()]

def parse_list(cell_val):
    """Parse a list stored as string using a special delimiter."""
    if isinstance(cell_val, list): return cell_val
    if not cell_val: return []
    # Use a special delimiter that's unlikely to appear in text
    if "|||" in str(cell_val):
        return [x.strip() for x in str(cell_val).split("|||") if x.strip()]
    # Fallback to comma if old format
    return [x.strip() for x in str(cell_val).split(",") if x.strip()]

def to_str_list(list_val):
    """Convert list to string using special delimiter."""
    if isinstance(list_val, list):
        return "|||".join(str(x) for x in list_val)
    return str(list_val) if list_val else ""

def parse_emotions_with_scores(cell_val):
    """Parse emotions with optional scores. Format: 'Emotion1:score1, Emotion2:score2' or 'Emotion1, Emotion2'"""
    if isinstance(cell_val, dict): return cell_val
    if not cell_val: return {}
    result = {}
    emotions = parse_checkbox(cell_val)
    for emo_str in emotions:
        if ":" in emo_str:
            parts = emo_str.split(":", 1)
            emotion = parts[0].strip()
            try:
                score = int(float(parts[1].strip()))
            except:
                score = None
            result[emotion] = score
        else:
            result[emo_str.strip()] = None
    return result

def to_str_emotions_with_scores(emotions_dict):
    """Convert emotions dict to string format."""
    if isinstance(emotions_dict, dict):
        result = []
        for emotion, score in emotions_dict.items():
            if score is not None:
                result.append(f"{emotion}:{score}")
            else:
                result.append(emotion)
        return ", ".join(result)
    return ""

def key_for_entry(date_val):
    # key by date string yyyy-mm-dd
    if isinstance(date_val, str): return date_val[:10]
    return date_val.strftime('%Y-%m-%d')

def local_today():
    try:
        return datetime.now(pytz.timezone('Europe/Warsaw')).date()
    except Exception:
        return datetime.now().date()

def get_week_dates(date):
    """Get all dates in the week containing the given date (Monday to Sunday)."""
    # Get Monday of the week
    days_since_monday = date.weekday()
    monday = date - pd.Timedelta(days=days_since_monday)
    week_dates = [monday + pd.Timedelta(days=i) for i in range(7)]
    return week_dates

def get_filled_dates(df):
    """Get set of dates that have entries."""
    if df.empty or 'Date' not in df.columns:
        return set()
    dates = set()
    for date_str in df['Date']:
        try:
            if isinstance(date_str, str):
                date_val = pd.to_datetime(date_str).date()
            else:
                date_val = pd.to_datetime(date_str).date()
            dates.add(date_val)
        except:
            continue
    return dates

# ----------- UI COMPONENTS -----------
def main_dashboard(df):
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
                for emo in parse_checkbox(row):
                    emo_counts[emo] = emo_counts.get(emo, 0) + 1
    if emo_counts:
        emo_df = pd.DataFrame({'Emotion':list(emo_counts.keys()), 'Count':list(emo_counts.values())})
        st.bar_chart(emo_df.set_index('Emotion'))
    else:
        st.info("No emotions recorded yet.")

def render_week_calendar(selected_date, df):
    """Render week calendar with filled days and current day highlight."""
    week_dates = get_week_dates(selected_date)
    filled_dates = get_filled_dates(df)
    
    # Create columns for each day
    cols = st.columns(7)
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    
    for i, (col, date_val) in enumerate(zip(cols, week_dates)):
        with col:
            is_filled = date_val in filled_dates
            is_selected = date_val == selected_date
            is_today = date_val == local_today()
            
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

def list_builder_input(key_prefix, label, default_value="", height=100):
    """Create a list builder input field."""
    # Initialize session state for the list
    list_key = f"{key_prefix}_list"
    input_key = f"{key_prefix}_input"
    
    if list_key not in st.session_state:
        # Parse default value
        if default_value:
            st.session_state[list_key] = parse_list(default_value)
        else:
            st.session_state[list_key] = []
    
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
    
    # Input field
    new_item = st.text_input(f"Add new item to {label}", key=input_key, 
                            placeholder="Type and press Enter or Tab, then click 'Add'")
    
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("Add", key=f"add_{key_prefix}"):
            if new_item and new_item.strip():
                st.session_state[list_key].append(new_item.strip())
                st.session_state[input_key] = ""  # Clear input
                st.rerun()
    
    return st.session_state[list_key]

def entry_form(edit_data=None):
    st.title("Record Today's Stats")
    today = local_today()
    
    # Load existing data to check filled dates
    df, _ = get_data()
    
    if edit_data is not None:
        preset = {k:edit_data.get(k, "") for k in edit_data}
        preset['Emotions'] = parse_emotions_with_scores(preset.get('Emotions', ""))
        preset['People'] = parse_checkbox(preset.get('People'))
        try:
            preset['Score'] = int(float(preset.get('Score', 50)))
        except (ValueError, TypeError):
            preset['Score'] = 50
        # Handle date conversion
        preset_date = preset.get("Date", today)
        if isinstance(preset_date, str):
            try:
                preset_date = pd.to_datetime(preset_date).date()
            except:
                preset_date = today
        preset['Nice'] = parse_list(preset.get('Nice', ""))
        preset['Bad'] = parse_list(preset.get('Bad', ""))
    else:
        preset = {}
        preset_date = today
    
    # Date display on top with week calendar
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Date picker - centered and bigger
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        date = st.date_input("Select Date", value=preset_date, key="date_picker")
        
        # Display selected date prominently
        st.markdown(f"""
            <div style="text-align: center; font-size: 32px; font-weight: bold; 
                        margin: 20px 0; color: #1f77b4;">
                {date.strftime('%A, %B %d, %Y')}
            </div>
        """, unsafe_allow_html=True)
    
    # Week calendar visualization
    render_week_calendar(date, df)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    with st.form("day_stat_form"):
        # Title - middle aligned and bigger
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            title = st.text_input("Title of the Day", value=preset.get("Title", ""), 
                                 help="Enter the title for this day")
            
            # Display title prominently (centered)
            display_title = title if title else "Enter Title Above"
            st.markdown(f"""
                <div style="text-align: center; font-size: 28px; font-weight: bold; margin: 20px 0;">
                    {display_title}
                </div>
            """, unsafe_allow_html=True)
        
        # Score - alone in a row
        st.markdown("### Score")
        score = st.slider("Overall Score (0-100)", 0, 100, value=preset.get('Score', 50), 
                         help="Rate your overall day from 0 to 100")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Emotions - button grid with optional scores
        st.markdown("### Emotions Felt")
        # Initialize session state for emotions
        emotion_init_key = f"emotions_init_{str(date)}"
        if emotion_init_key not in st.session_state or edit_data is not None:
            st.session_state['selected_emotions'] = preset.get('Emotions', {})
            if isinstance(st.session_state['selected_emotions'], list):
                # Convert old format to new format
                st.session_state['selected_emotions'] = {e: None for e in st.session_state['selected_emotions']}
            st.session_state[emotion_init_key] = True
        
        # Create button grid (2 rows)
        emotion_cols = st.columns(4)
        for idx, emotion in enumerate(EMOTIONS):
            col_idx = idx % 4
            with emotion_cols[col_idx]:
                is_selected = emotion in st.session_state['selected_emotions']
                button_label = f"✓ {emotion}" if is_selected else emotion
                button_type = "primary" if is_selected else "secondary"
                
                if st.button(button_label, key=f"emotion_{emotion}", use_container_width=True, type=button_type):
                    if emotion in st.session_state['selected_emotions']:
                        del st.session_state['selected_emotions'][emotion]
                    else:
                        st.session_state['selected_emotions'][emotion] = None
                    st.rerun()
        
        # Show score inputs for selected emotions
        if st.session_state['selected_emotions']:
            st.markdown("**Emotion Scores (optional):**")
            score_cols = st.columns(min(len(st.session_state['selected_emotions']), 4))
            for idx, (emotion, current_score) in enumerate(st.session_state['selected_emotions'].items()):
                with score_cols[idx % len(score_cols)]:
                    score_val = st.number_input(f"{emotion} score", min_value=0, max_value=100, 
                                              value=int(current_score) if current_score else 50, 
                                              key=f"emotion_score_{emotion}")
                    st.session_state['selected_emotions'][emotion] = score_val
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # People - button grid
        st.markdown("### People Interacted With")
        # Initialize session state for people
        people_init_key = f"people_init_{str(date)}"
        if people_init_key not in st.session_state or edit_data is not None:
            st.session_state['selected_people'] = preset.get('People', [])
            if not isinstance(st.session_state['selected_people'], list):
                st.session_state['selected_people'] = parse_checkbox(st.session_state['selected_people'])
            st.session_state[people_init_key] = True
        
        # Create button grid (2 rows)
        people_cols = st.columns(4)
        for idx, person in enumerate(PEOPLE):
            col_idx = idx % 4
            with people_cols[col_idx]:
                is_selected = person in st.session_state['selected_people']
                button_label = f"✓ {person}" if is_selected else person
                button_type = "primary" if is_selected else "secondary"
                
                if st.button(button_label, key=f"people_{person}", use_container_width=True, type=button_type):
                    if person in st.session_state['selected_people']:
                        st.session_state['selected_people'].remove(person)
                    else:
                        st.session_state['selected_people'].append(person)
                    st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Nice Things - list builder
        st.markdown("### Nice Things That Happened")
        nice_list = list_builder_input("nice", "Nice Things", preset.get('Nice', ""))
        
        # Bad Things - list builder
        st.markdown("### Bad Things That Happened")
        bad_list = list_builder_input("bad", "Bad Things", preset.get('Bad', ""))
        
        # Random Thoughts - regular text area
        st.markdown("### Random Thoughts")
        random_text = st.text_area("Random Thoughts", key="thought_box", height=100, 
                                  value=preset.get('Random', ""))
        
        submitted = st.form_submit_button("Save Entry", use_container_width=True)
        if submitted:
            # Prepare data with new formats
            emotions_str = to_str_emotions_with_scores(st.session_state.get('selected_emotions', {}))
            people_str = to_str_checkbox(st.session_state.get('selected_people', []))
            nice_str = to_str_list(nice_list)
            bad_str = to_str_list(bad_list)
            
            row = [
                str(date),
                title,
                score,
                emotions_str,
                nice_str,
                bad_str,
                random_text,
                people_str
            ]
            try:
                df, ws = get_data()
                
                # Check for duplication (only for new entries, not when editing)
                if edit_data is None and not df.empty:
                    date_str = str(date)
                    # Handle both string and date comparisons
                    existing = df[df['Date'].astype(str).str[:10] == date_str]
                    if not existing.empty:
                        st.warning("Entry for this date exists. To edit, use Previous Entries tab.")
                        return None
                        
                if edit_data is not None:
                    # Update existing entry
                    date_str = str(date)
                    idx = df[df['Date'].astype(str).str[:10] == date_str].index
                    if len(idx):
                        df.loc[idx[0]] = row
                        if update_sheet_all_records(df):
                            st.balloons()
                            st.success("✅ Entry updated successfully!")
                            st.rerun()
                else:
                    # Add new entry
                    if append_row_to_sheet(row):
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


def previous_entries(df):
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
        display_columns = ['Date','Title','Score','Emotions','People']
        available_display_columns = [col for col in display_columns if col in df_shown.columns]
        st.dataframe(df_shown[available_display_columns], use_container_width=True)

        chosen = st.selectbox("Select date to view / edit", options=df_shown['Date'].tolist())
        if chosen:
            entry = df_shown[df_shown['Date']==chosen].iloc[0].to_dict()
            st.markdown("#### Full Entry")
            st.markdown(f"**Title:** {entry.get('Title', 'N/A')}")
            st.markdown(f"**Score:** {entry.get('Score', 'N/A')}")
            
            # Format emotions with scores
            emotions_data = parse_emotions_with_scores(entry.get('Emotions', ''))
            if emotions_data:
                emo_text = ", ".join([f"{emo}({score})" if score else emo 
                                     for emo, score in emotions_data.items()])
                st.markdown(f"**Emotions:** {emo_text}")
            else:
                st.markdown(f"**Emotions:** N/A")
            
            # Format Nice and Bad as lists
            nice_list = parse_list(entry.get('Nice', ''))
            if nice_list:
                st.markdown("**Nice Things:**")
                for item in nice_list:
                    st.markdown(f"• {item}")
            else:
                st.markdown(f"**Nice Things:** N/A")
            
            bad_list = parse_list(entry.get('Bad', ''))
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

def app():
    # DataFrame of records  
    df, ws = get_data()

    if DEBUG:
        st.write(df.head(5))

    # Note: With scraping method, the sheet must already exist and be publicly accessible
    # or shared with "Anyone with the link can view" permission

    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to...",
        ("Dashboard", "Record Today's Stats", "Previous Entries"),
        index=0
    )

    if 'edit_data' not in st.session_state:
        st.session_state['edit_data'] = None

    if page == "Dashboard":
        main_dashboard(df)
        st.session_state['edit_data'] = None
    elif page == "Record Today's Stats":
        entry_form(st.session_state.get('edit_data'))
        st.session_state['edit_data'] = None
    elif page == "Previous Entries":
        previous_entries(df)
        st.session_state['edit_data'] = None

if __name__ == "__main__":
    app()
