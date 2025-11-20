# One-to-One Notes — Engineering Manager Toolkit

After some experience as an Engineering Manager, I've started building small tools for things that bother me in my daily life. This is the first one, trying to address the issue of making efficient notes while talking to people. 

This is a lightweight one-to-one notes and actions tracker built with Dash (frontend) and FastAPI (backend), using Google Sheets as the datastore.
Example features:

- I have a generic discussion point for all upcomming one-to-one talks. Global talking points shared across upcoming meetings.
- Persistent meeting notes per person.
- Person A gives Kudos to Person B. Easy way of added a note to bring this to Person B the next time. 
- Actions tracking (description, responsible, deadline, status) stored in Google Sheets
- Simple Dash UI. 

## Architecture

- FastAPI backend (`app/api.py`) provides REST endpoints to read/write notes, talking points and actions.
- DataProvider (`app/data_provider.py`) implements Google Sheets access (via `gspread`) and translates sheet rows to JSON records.
- Dash frontend (`app/dash_app.py`) provides a modern, responsive UI for managing persons, notes and actions.
- `generate_test_data.py` can populate the backend with sample notes for testing.

## Quick start (development)

Prerequisites

- Python 3.10+
- Google service account credentials for Sheets API (JSON keyfile) and a spreadsheet prepared with the expected sheets and headers.

Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set up Google Sheets credentials

- Place your service account JSON key into `app/credentials.json` (or update `app/sheets_config.py` to point to your key).
- Share the spreadsheet with the service account email.

Run the backend (FastAPI + Uvicorn)

```bash
# from repo root
uvicorn app.api:app --reload --port 8000
```

Run the Dash frontend

```bash
python app/dash_app.py
# or use the VS Code debug configuration 'Python: Dash App (dash_app.py)'
```

Open the app: http://127.0.0.1:8050

## Generating test data

A helper script `app/generate_test_data.py` can create a sample person and populate 10 weekly meeting notes. Run it while the backend is running:

```bash
python app/generate_test_data.py
```

## Actions table behavior

- Each action row uses a `row_id` (the sheet row number) as a stable unique id. The frontend includes `row_id` as a hidden/hideable column and uses it for updates/deletes.
- The table always contains a blank row at the bottom for adding new actions. You must fill the `Description` to create a new action.
- Edits to existing rows update the sheet using the `row_id` to avoid duplicates.

## Notes on Google Sheets quota and performance

The Google Sheets API imposes read/write rate limits. To avoid hitting rate limits:

- The app now fetches actions only when the selected person changes (results are cached in a `dcc.Store`).
- The frontend sync callback uses the cached backend snapshot for comparisons, avoiding repeated reads.
- If you frequently run bulk operations, consider batching updates or requesting higher quota in Google Cloud Console.

If you see `gspread.exceptions.APIError: APIError: [429] Quota exceeded`:
- Wait a minute and retry
- Reduce refresh frequency
- Use a smaller test dataset while developing

## Dropdown/UI notes and troubleshooting

- Dash DataTable dropdowns can be sensitive to CSS and library versions. If the Status dropdown options do not appear, try:
  - Double-clicking the cell (sometimes required for the UI to open the dropdown)
  - Upgrading Dash and dash-table packages: `pip install --upgrade dash dash-table`
  - Testing a minimal DataTable example to isolate CSS or Bootstrap conflicts

- You may see a React warning in the browser console about `findDOMNode` being deprecated — this is a third-party warning from the dash-table component and does not necessarily break functionality.

## Debugging in VS Code

A `.vscode/launch.json` is included with configurations for:

- FastAPI backend (runs Uvicorn)
- Dash app (`app/dash_app.py`)
- Test data script

Use the "Run and Debug" panel in VS Code to start either service and set breakpoints.

## Development notes & next steps

- Add summary generation using an LLM for grouped meeting notes (planned)
- Improve error handling around Google Sheets operations and surface meaningful UI messages
- Add tests for synchronization logic (frontend <-> backend)

## File map

- `app/api.py` — FastAPI endpoints
- `app/data_provider.py` — Google Sheets integration
- `app/dash_app.py` — Dash frontend
- `app/sheets_config.py` — Sheets and credentials configuration
- `app/generate_test_data.py` — Utility to bootstrap example data

## License

MIT
