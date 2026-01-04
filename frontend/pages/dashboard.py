import streamlit as st
import pandas as pd
from datetime import date
import utils
import backend.data_processor as data_processor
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