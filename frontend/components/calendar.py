import streamlit as st
from datetime import date, timedelta
import pandas as pd
import utils


def render_week_calendar(week_date: date, df: pd.DataFrame, on_date_click=None):
    today = date.today()
    # filled_dates = utils.get_filled_dates(df)

    # Convert df["Date"] to date objects safely
    if not df.empty:
        df = df.copy()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.date
        filled_dates = set(df["Date"])
    else:
        filled_dates = set()

    # Compute week dates from selected_date
    week_start = week_date - timedelta(days=week_date.weekday())
    week_dates = [week_start + timedelta(days=i) for i in range(7)]

    # --- WEEK NAVIGATION ---
    nav1, nav2, nav3, _ = st.columns([1, 1, 1, 5])

    with nav1:
        if st.button("◀ Prev"):
            st.session_state["week_start"] = week_start - timedelta(days=7)
            st.rerun()

    with nav2:
        if st.button("Today"):
            st.session_state["week_start"] = today - timedelta(days=7)
            st.rerun()

    with nav3:
        if st.button("Next ▶"):
            st.session_state["week_start"] = week_start + timedelta(days=7)
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # --- WEEK GRID ---
    cols = st.columns(7)
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    for i, col in enumerate(cols):
        with col:
            d = week_dates[i]

            # Weekday name above button
            st.markdown(f"**{day_names[i]}**")

            # Button label: <emoji> day.month
            label = f"{d.day} {d.strftime("%B")[:3]}"

            if d == st.session_state["date_input"]:
                label = f"⭐\n{label}"
            if d in filled_dates:
                label = f"✅\n{label}"

            # Safe key
            key = f"day_{d.strftime('%Y%m%d')}"

            if st.button(label, key=key, use_container_width=True):
                st.session_state["date_input"] = d
                if on_date_click:
                    on_date_click(d)
                st.rerun()
