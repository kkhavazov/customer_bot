import requests
from keys import EDESK_API_KEY
from llm_requests import gemini_call
import html
from utils import get_open_list
FASTAPI_URL = "http://127.0.0.1:8000/tickets"
open_tickets = get_open_list()
for ticket_id in open_tickets:
    response = requests.get(f"{FASTAPI_URL}/{ticket_id}")
    if response.status_code != 200:
        print(f"Failed to fetch ticket {ticket_id}: {response.status_code}")
        continue
    draft_text = gemini_call(last_message=response.json()["messages"][-1]["text"], history=response.json()["messages"][:-1])
    clean_text = draft_text
    response = requests.post(f"{FASTAPI_URL}/{ticket_id}/response", json={"text": clean_text, "type": "Note"})