import dash
from dash import html, dcc, Input, Output, State
import requests
import datetime
from dash import ctx
from dash import dash_table
import dash_bootstrap_components as dbc

API_URL = "http://localhost:8000"

def get_people():
    # Fetch all worksheet names except the global talking points worksheet
    try:
        r = requests.get(f"{API_URL}/people")
        return r.json()
    except Exception:
        return []

app = dash.Dash(
    __name__, 
    # suppress_callback_exceptions=True, 
    external_stylesheets=[dbc.themes.BOOTSTRAP]
)

# Add Inter font from Google Fonts
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
        <style>
            body, input, button, textarea, select, .dash-table-container * {
                font-family: 'Inter', sans-serif !important;
            }
            /* Fix Dash DataTable dropdown z-index and overflow */
            .dash-dropdown, .Select-menu-outer, .dash-table-dropdown {
                z-index: 9999 !important;
            }
            .dash-table-container {
                overflow: visible !important;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

app.layout = html.Div([
    html.H1("1:1 Notes POC", style={"textAlign": "center", "marginBottom": "30px", "color": "#2c3e50"}),
    # Top: Global Talking Points and Create New Sheet side by side
    html.Div([
        html.Div([
            html.H3("Global Talking Points", style={"color": "#2c3e50", "fontSize": "1.3em"}),
            html.Ul(id="talking-points-list", style={"marginBottom": "20px", "padding": 0, "listStyleType": "disc", "background": "none", "boxShadow": "none"}),
            dcc.Input(id="talking-point-input", type="text", placeholder="Add talking point...", style={"width": "70%", "marginRight": "10px", "borderRadius": "4px", "border": "1px solid #ccc", "padding": "8px"}),
            html.Button("Add Talking Point", id="add-talking-point-btn", style={"background": "#2980b9", "color": "white", "border": "none", "borderRadius": "4px", "padding": "8px 16px"}),
        ], style={"width": "48%", "display": "inline-block", "verticalAlign": "top", "marginRight": "2%", "background": "#fff", "borderRadius": "10px", "boxShadow": "0 2px 8px #e0e0e0", "padding": "20px"}),
        html.Div([
            html.H3("Create New Sheet", style={"color": "#2c3e50", "fontSize": "1.3em"}),
            dcc.Input(id="new-person-input", type="text", placeholder="New person name", style={"width": "70%", "marginRight": "10px", "borderRadius": "4px", "border": "1px solid #ccc", "padding": "8px"}),
            html.Button("Create New Sheet", id="create-person-btn", style={"background": "#8e44ad", "color": "white", "border": "none", "borderRadius": "4px", "padding": "8px 16px"}),
            html.Div(id="create-person-status", style={"marginTop": "10px", "color": "#16a085"}),
        ], style={"width": "48%", "display": "inline-block", "verticalAlign": "top", "background": "#fff", "borderRadius": "10px", "boxShadow": "0 2px 8px #e0e0e0", "padding": "20px"}),
    ], style={"width": "100%", "display": "flex", "flexDirection": "row", "justifyContent": "space-between", "marginBottom": "30px"}),
    # Names as panes
    html.Div([
        dcc.Tabs(
            id="people-tabs",
            value=None,
            children=[
                dcc.Tab(label=name, value=name, style={"padding": "10px 20px", "fontWeight": "bold"}) for name in get_people()
            ],
            style={"marginBottom": "20px", "background": "#f8f9fa", "borderRadius": "8px"}
        ),
        html.Div(id="selected-person", style={"margin": "10px 0", "fontWeight": "bold", "color": "#2980b9"}),
    ], style={"width": "100%", "background": "#fff", "borderRadius": "10px", "boxShadow": "0 2px 8px #e0e0e0", "padding": "20px", "marginBottom": "30px"}),
    # Note taking box
    html.Div([
        dcc.Textarea(id="note-input", placeholder="Add a note...", style={"width": "100%", "height": "120px", "fontSize": "16px", "borderRadius": "6px", "border": "1px solid #ccc", "padding": "10px", "marginBottom": "10px"}),
        html.Button("Add Note", id="add-note-btn", style={"background": "#27ae60", "color": "white", "border": "none", "borderRadius": "4px", "padding": "8px 16px"}),
    ], style={"width": "100%", "background": "#fff", "borderRadius": "10px", "boxShadow": "0 2px 8px #e0e0e0", "padding": "20px", "marginBottom": "30px"}),
    # Past notes and actions side by side
    html.Div([
        html.Div(id="notes-list", style={"width": "48%", "display": "inline-block", "verticalAlign": "top", "background": "#fff", "borderRadius": "10px", "boxShadow": "0 2px 8px #e0e0e0", "padding": "20px", "marginRight": "2%"}),
        html.Div([
            dash_table.DataTable(
                id="actions-table",
                columns=[
                    {"name": "Description", "id": "Description", "editable": True},
                    {"name": "Responsible", "id": "Responsible", "editable": True},
                    {"name": "Deadline", "id": "Deadline", "editable": True},
                    {"name": "Status", "id": "Status", "presentation": "dropdown", "editable": True},
                    {"name": "row_id", "id": "row_id", "hideable": True},
                ],
                data=[],
                editable=True,
                dropdown_conditional=[
                    {
                        "if": {"column_id": "Status"},
                        "options": [
                            {"label": s, "value": s} for s in ["Open", "In Progress", "Done"]
                        ]
                    }
                ],
                row_deletable=True,
                style_cell={"textAlign": "left", "padding": "6px"},
                style_header={"backgroundColor": "#f8f9fa", "fontWeight": "bold"},
                style_table={"marginBottom": "20px"},
            ),
            html.Div(id="add-action-status", style={"marginTop": "10px", "color": "#16a085"}),
        ], style={"width": "48%", "display": "inline-block", "verticalAlign": "top", "background": "#fff", "borderRadius": "10px", "boxShadow": "0 2px 8px #e0e0e0", "padding": "20px"}),
    ], style={"width": "100%", "display": "flex", "flexDirection": "row", "justifyContent": "space-between"}),
    dcc.Store(id="current-person"),
    dcc.Store(id="tbd-to-move", data=None),
    dcc.Store(id="actions-backend-store"),
], style={"background": "#f0f2f5", "minHeight": "100vh", "padding": "30px"})

# Removed the callback and all references to 'actions-list-pane' since it is no longer used.

@app.callback(
    Output("people-tabs", "children"),
    Output("people-tabs", "value"),
    Output("create-person-status", "children"),
    Output("new-person-input", "value"),
    Input("create-person-btn", "n_clicks"),
    State("new-person-input", "value"),
    prevent_initial_call=True
)
def create_person_and_update_tabs(n_clicks, name):
    people = get_people()
    status = ""
    new_value = None
    if n_clicks and name:
        r = requests.post(f"{API_URL}/people", json={"person": name})
        people = get_people()  # refresh after creation
        if r.status_code == 200:
            status = f"Created new sheet for {name}"
            new_value = name
        else:
            status = f"Error: {r.text}"
            new_value = None
        return [dcc.Tab(label=p, value=p, style={"padding": "10px 20px", "fontWeight": "bold"}) for p in people], new_value, status, ""
    return [dcc.Tab(label=p, value=p, style={"padding": "10px 20px", "fontWeight": "bold"}) for p in people], None, status, name

@app.callback(
    Output("current-person", "data"),
    Output("selected-person", "children"),
    Output("notes-list", "children"),
    Input("people-tabs", "value"),
)
def select_person(tab_value):
    if not tab_value:
        return None, "", ""
    r = requests.get(f"{API_URL}/notes/{tab_value}")
    notes = r.json()
    from collections import defaultdict
    grouped = defaultdict(list)
    for n in notes:
        grouped[n['date']].append(n['note'])
    def date_sort_key(date):
        if date == "TBD":
            return (0, "9999-99-99")
        return (1, -int(date.replace('-', '')) if date.replace('-', '').isdigit() else 0)
    sorted_dates = sorted(grouped.keys(), key=date_sort_key)
    sections = []
    for date in sorted_dates:
        if date == "TBD":
            sections.append(html.Div([
                html.H4(date, style={"marginBottom": "5px", "marginTop": "20px", "color": "#34495e"}),
                html.Ul([
                    html.Li([
                        note,
                        html.Button("Move to note input", id={"type": "move-tbd-btn", "index": i}, n_clicks=0, style={"marginLeft": "10px", "fontSize": "12px"})
                    ], style={"marginBottom": "3px"})
                    for i, note in enumerate(grouped[date])
                ])
            ], style={"background": "#fff", "borderRadius": "6px", "padding": "10px", "marginBottom": "10px", "boxShadow": "0 1px 4px #e0e0e0"}))
        else:
            sections.append(html.Div([
                html.H4(date, style={"marginBottom": "5px", "marginTop": "20px", "color": "#34495e"}),
                html.Ul([html.Li(note, style={"marginBottom": "3px"}) for note in grouped[date]])
            ], style={"background": "#fff", "borderRadius": "6px", "padding": "10px", "marginBottom": "10px", "boxShadow": "0 1px 4px #e0e0e0"}))
    return tab_value, f"Selected: {tab_value}", sections

@app.callback(
    Output("talking-points-list", "children"),
    Output("talking-point-input", "value"),
    Input("add-talking-point-btn", "n_clicks"),
    State("talking-point-input", "value"),
    prevent_initial_call=True
)
def add_talking_point(n_clicks, point):
    if n_clicks and point:
        r = requests.post(f"{API_URL}/talking-points", json={"point": point})
    r = requests.get(f"{API_URL}/talking-points")
    points = r.json()
    return html.Ul([html.Li(p["point"]) for p in points]), ""

# Add callback to move TBD note to note input
@app.callback(
    Output("note-input", "value"),
    Output("tbd-to-move", "data"),
    Input({"type": "move-tbd-btn", "index": dash.ALL}, "n_clicks"),
    Input("add-note-btn", "n_clicks"),
    Input("people-tabs", "value"),
    State("current-person", "data"),
    State("note-input", "value"),
    State("tbd-to-move", "data"),
    prevent_initial_call=True
)
def handle_note_input(move_tbd_clicks, add_note_clicks, selected_person, person, note, tbd_to_remove):
    triggered = ctx.triggered_id
    # If a person tab was selected, clear the note input and tbd-to-move
    if triggered == "people-tabs":
        return "", None
    # If a TBD move button was actually clicked (not just re-rendered)
    if isinstance(triggered, dict) and triggered.get("type") == "move-tbd-btn":
        i = triggered.get("index")
        if move_tbd_clicks and i is not None and move_tbd_clicks[i]:
            if person is not None:
                r = requests.get(f"{API_URL}/notes/{person}")
                notes = r.json()
                tbd_notes = [n['note'] for n in notes if n['date'] == 'TBD']
                if i < len(tbd_notes):
                    return tbd_notes[i], tbd_notes[i]
        return dash.no_update, dash.no_update
    # If add note button was clicked
    elif triggered == "add-note-btn":
        if add_note_clicks and person and note:
            today = datetime.date.today().isoformat()
            requests.post(
                f"{API_URL}/notes/{person}",
                json={"date": today, "note": note}
            )
            # Remove the TBD note if it was moved
            if tbd_to_remove:
                requests.post(f"{API_URL}/remove-tbd", json={"person": person, "note": tbd_to_remove})
            return "", None
        return note, tbd_to_remove
    return dash.no_update, dash.no_update

@app.callback(
    Output("actions-table", "data"),
    Output("actions-backend-store", "data"),
    Input("current-person", "data"),
)
def load_actions(person):
    if not person:
        return [], []
    r = requests.get(f"{API_URL}/actions/{person}")
    data = r.json() if r.status_code == 200 else []
    # Always append a blank row for new action entry
    data_with_blank = data + [{"Description": "", "Responsible": "", "Deadline": "", "Status": "", "row_id": ""}]
    return data_with_blank, data

def action_hash(row, person):
    # Create a unique hash for an action row based on all fields
    return f"{row.get('Description','')}|{row.get('Responsible','')}|{row.get('Deadline','')}|{row.get('Status','')}|{person}"

@app.callback(
    Output("add-action-status", "children"),
    Input("actions-table", "data_timestamp"),
    State("actions-table", "data"),
    State("actions-backend-store", "data"),
    State("current-person", "data"),
    prevent_initial_call=True
)
def sync_actions_table(_, frontend_actions_table, backend_actions_table, person):
    """
    Sync the actions table in the UI with the backend (Google Sheets) using row_id as unique identifier.
    Ignores the always-present blank row. Uses backend data from dcc.Store to avoid extra reads.
    """
    if not person:
        return dash.no_update

    # Remove the blank row (no Description and no row_id) before syncing
    filtered_table = [row for row in frontend_actions_table if row.get("Description") or row.get("row_id")]

    backend_row_ids = {str(row.get("row_id")): row for row in backend_actions_table if row.get("row_id")}
    frontend_row_ids = {str(row.get("row_id")): row for row in filtered_table if row.get("row_id")}

    # --- Delete actions that are no longer in the table ---
    for row_id in backend_row_ids:
        if row_id not in frontend_row_ids:
            requests.post(f"{API_URL}/actions/{person}/delete", json={"row_id": row_id})

    # --- Add or update actions from the table ---
    for row in filtered_table:
        row_id = str(row.get("row_id")) if row.get("row_id") else None
        if row_id and row_id in backend_row_ids:
            # Update if any field changed
            changed = False
            update_fields = {}
            for field in ["Description", "Responsible", "Deadline", "Status"]:
                if row.get(field) != backend_row_ids[row_id].get(field):
                    update_fields[field] = row.get(field)
                    changed = True
            if changed:
                update_fields["row_id"] = row_id
                requests.post(f"{API_URL}/actions/{person}/update", json=update_fields)
        elif not row_id and row.get("Description"):
            # New action (no row_id yet, but has Description)
            requests.post(f"{API_URL}/actions/{person}", json=row)

    return "Actions synced"

if __name__ == "__main__":
    app.run(debug=True, port=8050)
