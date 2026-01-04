import streamlit as st
import pandas as pd
from datetime import date
import utils
import backend.sheets as sheets
import backend.data_processor as data_processor
import frontend.components.components as components
import config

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