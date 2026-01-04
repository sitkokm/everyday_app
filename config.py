"""
Configuration settings for the Everyday Stats App.
"""

# Debug mode
DEBUG = False

STYLES_PATH = "frontend/styles/"

# Google Sheets Configuration
SPREADSHEET_ID = "1KURnHLSlHprBAHpq-4H8row-o3NzjTR1iLaHNLfMzQQ"
WORKSHEET_NAME = "1"

# Google API Scopes
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# Default column headers for the Google Sheet
SHEET_HEADERS = ["Date", "Title", "Score", "Emotions", "Nice", "Bad", "Random", "People"]

# Available options
EMOTIONS = [
    "Happy", "Sad", "Angry", "Excited", "Anxious",
    "Content", "Lonely", "Motivated"
]

PEOPLE = [
    "Rodzice", "Maciek", "Magda", "Gosia", "Kamil", "Zdalnie", "Praca", "Inne"
]

# Timezone
TIMEZONE = "Europe/Warsaw"

