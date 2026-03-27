from google import genai
from dotenv import load_dotenv
import os
from google.genai import types
from prompts import prompt
from pydantic import BaseModel

def get_customer_history(id):
    return 

class SupportAgent:
    def __init__(self):
        self.last_id = None
        self.model = "gemini-3-flash-preview"
        self.config = types.GenerateContentConfig(
            system_instruction=prompt,
            tools=[get_customer_history]
        )

class CleanMessage(BaseModel):
    role: str
    text: str

def transform_raw_ticket_to_llm_format(raw_data):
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