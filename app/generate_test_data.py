import requests
import datetime
import random

API_URL = "http://localhost:8000"
PERSON = "Testuser"

topics = [
    "Project Alpha progress",
    "Team collaboration",
    "Technical debt",
    "Upcoming deadlines",
    "Personal development",
    "Feedback on last sprint",
    "New feature ideas",
    "Work-life balance",
    "Customer feedback",
    "Process improvements"
]

notes = [
    "Discussed {topic}. Agreed on next steps and assigned action items.",
    "Reviewed {topic}. Identified blockers and planned mitigation.",
    "Brainstormed around {topic}. Several good ideas emerged.",
    "Followed up on {topic}. Progress is on track.",
    "Addressed concerns about {topic}. Action plan created.",
    "Shared updates on {topic}. No major issues reported.",
    "Explored improvements for {topic}. Will revisit next meeting.",
    "Analyzed feedback regarding {topic}. Adjustments proposed.",
    "Checked in on {topic}. Team morale is good.",
    "Set new goals for {topic}. Everyone aligned."
]

def create_person(person):
    r = requests.post(f"{API_URL}/people", json={"person": person})
    print(f"Create person: {r.status_code} {r.text}")

def add_meeting_notes(person, n=10):
    today = datetime.date.today()
    for i in range(n):
        date = (today - datetime.timedelta(days=7*i)).isoformat()
        topic = topics[i % len(topics)]
        note = random.choice(notes).format(topic=topic)
        payload = {"date": date, "note": note}
        r = requests.post(f"{API_URL}/notes/{person}", json=payload)
        print(f"Add note for {date}: {r.status_code} {r.text}")

if __name__ == "__main__":
    create_person(PERSON)
    add_meeting_notes(PERSON, n=10)
