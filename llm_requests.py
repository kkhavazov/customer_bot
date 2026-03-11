from google import genai
from dotenv import load_dotenv
import os
from google.genai import types
from prompts import prompt

def gemini_call(last_message, history, reprompt_instruction=None):
    load_dotenv()
    api_key = "AIzaSyBwCgNr0M2iZqS14WxCNtzvk1fJbRmyjm0"
    client = genai.Client(api_key=api_key)
    history_context = []
    for msg in history:
        if msg["role"] == "Customer":
            role = "user"
        else:
            role = "model"
        history_context.append(types.Content(role=role, parts=[types.Part(text=msg["text"])]))
    chat = client.chats.create(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        system_instruction=prompt
    ),
    history=history_context
)
    response = chat.send_message(last_message)
    return response.text
    