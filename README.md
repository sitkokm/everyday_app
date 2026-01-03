# Everyday Stats App

A Streamlit application for tracking daily statistics, emotions, and activities using Google Sheets as the backend.

## Project Structure

```
everyday_app/
├── app.py                 # Main entry point
├── config.py              # Configuration settings
├── utils.py               # Utility functions
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── backend/              # Backend logic
│   ├── __init__.py
│   ├── sheets.py         # Google Sheets operations
│   └── data_processor.py # Data parsing and utilities
└── frontend/             # Frontend UI
    ├── __init__.py
    ├── components.py     # Reusable UI components
    └── pages.py          # Page views
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up Google Sheets API credentials:
   - Create a Google Cloud Project
   - Enable Google Sheets API
   - Create a service account
   - Download credentials JSON file
   - Share your Google Sheet with the service account email

3. Configure Streamlit secrets:
   Create a `.streamlit/secrets.toml` file with:
```toml
[gcp_service_account]
type = "service_account"
project_id = "your-project-id"
private_key_id = "..."
private_key = "..."
client_email = "..."
client_id = "..."
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
...
```

4. Update `config.py` with your Google Sheet ID and worksheet name.

## Running the App

```bash
streamlit run app.py
```

## Features

- **Dashboard**: View latest entries and trends
- **Entry Form**: Record daily stats with:
  - Date selection with week calendar visualization
  - Title and overall score
  - Emotions with optional scores
  - People interactions
  - Nice/Bad things lists
  - Random thoughts
- **Previous Entries**: View and edit past entries

## Configuration

Edit `config.py` to customize:
- Google Sheet ID and worksheet name
- Available emotions and people
- Timezone settings
- Debug mode

## Development

The project is structured with clear separation of concerns:
- **Backend**: Google Sheets operations and data processing
- **Frontend**: UI components and page views
- **Config**: Centralized configuration
- **Utils**: Common utility functions

