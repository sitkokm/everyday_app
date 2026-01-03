"""
Google Sheets backend operations.
Handles all interactions with Google Sheets API.
"""

import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
import config


@st.cache_resource
def get_gspread_client():
    """Get authenticated gspread client."""
    creds_info = st.secrets["gcp_service_account"]
    creds = Credentials.from_service_account_info(creds_info, scopes=config.SCOPES)
    return gspread.authorize(creds)


def load_sheet_as_df(spreadsheet_id: str, worksheet_name: str):
    """
    Load a Google Sheet worksheet as a pandas DataFrame.
    
    Args:
        spreadsheet_id: The Google Sheets spreadsheet ID
        worksheet_name: The name or ID of the worksheet/tab
        
    Returns:
        pandas.DataFrame: The loaded data
    """
    import pandas as pd
    
    client = get_gspread_client()
    sh = client.open_by_key(spreadsheet_id)
    ws = sh.worksheet(worksheet_name)
    data = ws.get_all_records()  # list of dicts
    return pd.DataFrame(data)


def append_row(spreadsheet_id: str, worksheet_name: str, row: list):
    """
    Append a row to a Google Sheet worksheet.
    
    Args:
        spreadsheet_id: The Google Sheets spreadsheet ID
        worksheet_name: The name or ID of the worksheet/tab
        row: List of values to append
    """
    client = get_gspread_client()
    sh = client.open_by_key(spreadsheet_id)
    ws = sh.worksheet(worksheet_name)
    ws.append_row(row)


def update_sheet_all_records(spreadsheet_id: str, worksheet_name: str, df):
    """
    Update entire worksheet with DataFrame data.
    
    Args:
        spreadsheet_id: The Google Sheets spreadsheet ID
        worksheet_name: The name or ID of the worksheet/tab
        df: pandas.DataFrame to write
        
    Returns:
        bool: True if successful, False otherwise
    """
    import pandas as pd
    
    try:
        client = get_gspread_client()
        sh = client.open_by_key(spreadsheet_id)
        ws = sh.worksheet(worksheet_name)
        
        # Clear existing data
        ws.clear()
        
        # Add headers and data
        if not df.empty:
            headers = df.columns.values.tolist()
            values = df.values.tolist()
            ws.append_rows([headers] + values)
        else:
            # If empty, just add headers
            ws.append_row(config.SHEET_HEADERS)
        return True
    except Exception as e:
        if st:
            st.error(f"Error updating sheet: {str(e)}")
        return False


@st.cache_data(show_spinner="Loading data from Google Sheets...")
def get_data():
    """
    Get data from the configured Google Sheet.
    
    Returns:
        tuple: (DataFrame, None) - The loaded data
    """
    df = load_sheet_as_df(config.SPREADSHEET_ID, config.WORKSHEET_NAME)
    return df, None


def append_row_to_sheet(row: list) -> bool:
    """
    Append a new row to the configured Google Sheet.
    
    Args:
        row: List of values to append
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        append_row(config.SPREADSHEET_ID, config.WORKSHEET_NAME, row)
        return True
    except Exception as e:
        st.error(f"Error appending row: {str(e)}")
        return False


def update_sheet_all_records_config(df) -> bool:
    """
    Update the entire configured Google Sheet with DataFrame.
    
    Args:
        df: pandas.DataFrame to write
        
    Returns:
        bool: True if successful, False otherwise
    """
    return update_sheet_all_records(config.SPREADSHEET_ID, config.WORKSHEET_NAME, df)

