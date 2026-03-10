import requests
from fastapi import FastAPI, HTTPException
import httpx
from keys import EDESK_API_KEY
from pydantic import BaseModel

app = FastAPI()
token = EDESK_API_KEY.strip()
headers = {
        "accept": "application/json",
        "authorization": token
    }
class CleanMessage(BaseModel):
    role: str
    text: str

def transform_raw_ticket_to_llm_format(raw_data):
    print(f"DEBUG: Hit the route with ID ")
    clean_history = []

    for message_id in raw_data["messages_ids"]:
        url = f"https://api.edesk.com/v1/messages/{message_id}"
        response = requests.get(url, headers=headers)
        direction = response.json()["data"]["direction"]
        if direction == "Incoming":
            clean_history.append(CleanMessage(
                    role="Customer", 
                    text=response.json()["data"]["body"]
                ))
        elif direction == "Outgoing":
            clean_history.append(CleanMessage(
                    role="Sedatech Support", 
                    text=response.json()["data"]["body"]
                ))
        else:
            continue
    return clean_history





@app.get("/tickets/{ticket_id}")
async def get_processed_ticket(ticket_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.edesk.com/v1/tickets/{ticket_id}", headers = headers)
        
    if response.status_code != 200:
        raise HTTPException(status_code=404, detail="Internal API Errors")

    raw_json = response.json()
    formatted_messages = transform_raw_ticket_to_llm_format(raw_json["data"])
    
    return {"ticket_id": ticket_id, "messages": formatted_messages}