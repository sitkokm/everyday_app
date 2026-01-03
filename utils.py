"""
Utility functions for date handling and other common operations.
"""

from datetime import datetime
import pytz
import pandas as pd
import config


def local_today():
    """Get today's date in the configured timezone."""
    try:
        return datetime.now(pytz.timezone(config.TIMEZONE)).date()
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

