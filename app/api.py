from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from .data_provider import DataProvider
from .sheets_config import SHEET_NAME, GLOBAL_TALKING_POINTS_WS, ACTIONS_STATUS_OPTIONS, ACTIONS_SHEET

app = FastAPI()

# Allow Dash frontend to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

data_provider = DataProvider()

@app.get("/notes/{person}")
def get_notes(person: str):
    return data_provider.get_notes(person)

@app.post("/notes/{person}")
def add_note(person: str, note: dict):
    try:
        data_provider.add_note(person, note)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/talking-points")
def get_talking_points():
    return data_provider.get_global_talking_points()

@app.post("/talking-points")
def add_talking_point(point: dict):
    try:
        # Add to global talking points sheet
        data_provider.add_global_talking_point(point)
        # Add to each person's sheet as a note for the next meeting (date='TBD')
        ws_names = [ws.title for ws in data_provider.sheet.worksheets()]
        from .sheets_config import GLOBAL_TALKING_POINTS_WS
        people = [name for name in ws_names if name != GLOBAL_TALKING_POINTS_WS]
        for person in people:
            # Insert as a note for the next meeting (date='TBD')
            data_provider.add_note(person, {"date": "TBD", "note": point.get("point")})
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/people")
def get_people():
    # Return all worksheet names except the global talking points and actions worksheet
    ws_names = [ws.title for ws in data_provider.sheet.worksheets()]
    people = [name for name in ws_names if name not in (GLOBAL_TALKING_POINTS_WS, ACTIONS_SHEET)]
    return people

@app.post("/people")
def create_person(person: str = Body(..., embed=True)):
    try:
        data_provider.add_note(person, {"date": "", "note": ""})  # This will create the sheet with headers if not exists
        return {"status": "created", "person": person}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/remove-tbd")
def remove_tbd_note(data: dict):
    person = data.get("person")
    note = data.get("note")
    if not person or not note:
        raise HTTPException(status_code=400, detail="Missing person or note")
    try:
        ws = data_provider.sheet.worksheet(person)
        # Find the first row with date == 'TBD' and note == note
        records = ws.get_all_records()
        for idx, row in enumerate(records, start=2):  # 2 because get_all_records skips header
            if row.get("date") == "TBD" and row.get("note") == note:
                ws.delete_rows(idx)
                return {"status": "removed"}
        return {"status": "not found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/actions/{person}")
def get_actions(person: str):
    return data_provider.get_actions(person)

@app.post("/actions/{person}")
def add_action(person: str, action: dict):
    try:
        data_provider.add_action(person, action)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/actions/{person}/update")
def update_action_status(person: str, update: dict):
    row_id = update.get("row_id")
    if not row_id:
        raise HTTPException(status_code=400, detail="Missing row_id")
    ok = data_provider.update_action_status(person, int(row_id), update)
    return {"status": "success" if ok else "not found"}

@app.post("/actions/{person}/delete")
def delete_action(person: str, delete: dict):
    row_id = delete.get("row_id")
    if not row_id:
        raise HTTPException(status_code=400, detail="Missing row_id")
    ok = data_provider.delete_action(person, int(row_id))
    return {"status": "success" if ok else "not found"}

@app.get("/actions-status-options")
def get_action_status_options():
    return ACTIONS_STATUS_OPTIONS
