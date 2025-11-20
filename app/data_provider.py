import gspread
from google.oauth2.service_account import Credentials
import os
import logging
from .sheets_config import SHEET_NAME, GLOBAL_TALKING_POINTS_WS, NOTE_HEADERS, TALKING_POINT_HEADER, ACTIONS_SHEET, ACTIONS_HEADERS, ACTIONS_STATUS_OPTIONS

class DataProvider:
    """
    Google Sheets integration for notes and talking points.
    """
    def __init__(self):
        # Path to your service account credentials
        creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "app/credentials.json")
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        self.creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        self.gc = gspread.authorize(self.creds)
        # Set your sheet name here
        self.sheet = self.gc.open(SHEET_NAME)

    def get_notes(self, person: str):
        # Each direct report has a worksheet named after them
        try:
            ws = self.sheet.worksheet(person)
            headers = ws.row_values(1)
            if not headers or headers != NOTE_HEADERS:
                logging.warning(f"Worksheet '{person}' missing or has incorrect headers: {headers}")
                return []
            records = ws.get_all_records()
            logging.info(f"Fetched records for {person}: {records}")
            return records
        except gspread.exceptions.WorksheetNotFound:
            logging.warning(f"Worksheet '{person}' not found.")
            return []
        except Exception as e:
            logging.error(f"Error fetching notes for {person}: {e}")
            return []

    def add_note(self, person: str, note: dict):
        try:
            ws = self.sheet.worksheet(person)
        except gspread.exceptions.WorksheetNotFound:
            ws = self.sheet.add_worksheet(title=person, rows=100, cols=5)
            ws.append_row(NOTE_HEADERS)
        headers = ws.row_values(1)
        if not headers or headers != NOTE_HEADERS:
            ws.update('A1', [NOTE_HEADERS])
        ws.append_row([note.get("date"), note.get("note")])

    def get_global_talking_points(self):
        try:
            ws = self.sheet.worksheet(GLOBAL_TALKING_POINTS_WS)
            records = ws.col_values(1)[1:]  # skip header
            return [{"point": p} for p in records]
        except gspread.exceptions.WorksheetNotFound:
            return []

    def add_global_talking_point(self, point: dict):
        try:
            ws = self.sheet.worksheet(GLOBAL_TALKING_POINTS_WS)
        except gspread.exceptions.WorksheetNotFound:
            ws = self.sheet.add_worksheet(title=GLOBAL_TALKING_POINTS_WS, rows=100, cols=2)
            ws.append_row(TALKING_POINT_HEADER)
        ws.append_row([point.get("point")])

    def get_actions(self, person: str):
        try:
            ws = self.sheet.worksheet(ACTIONS_SHEET)
            records = ws.get_all_records()
            actions = []
            for idx, r in enumerate(records, start=2):  # start=2 because row 1 is header
                if r.get("Person") == person:
                    r_with_id = dict(r)
                    r_with_id["row_id"] = idx
                    actions.append(r_with_id)
            return actions
        except gspread.exceptions.WorksheetNotFound:
            return []

    def add_action(self, person: str, action: dict):
        try:
            ws = self.sheet.worksheet(ACTIONS_SHEET)
        except gspread.exceptions.WorksheetNotFound:
            ws = self.sheet.add_worksheet(title=ACTIONS_SHEET, rows=100, cols=10)
            ws.append_row(ACTIONS_HEADERS)
        ws.append_row([
            person,
            action.get("Action"),
            action.get("Responsible"),
            action.get("Deadline"),
            action.get("Status", "Open")
        ])

    def update_action_status(self, person: str, row_id: int, update: dict):
        try:
            ws = self.sheet.worksheet(ACTIONS_SHEET)
            for field, value in update.items():
                if field == "row_id":
                    continue
                ws.update_cell(row_id, ACTIONS_HEADERS.index(field.capitalize()) + 1, value)
            return True
        except Exception:
            return False

    def delete_action(self, person: str, row_id: int):
        try:
            ws = self.sheet.worksheet(ACTIONS_SHEET)
            ws.delete_rows(row_id)
            return True
        except Exception:
            return False
