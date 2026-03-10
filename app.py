import streamlit as st
import requests
from keys import EDESK_API_KEY
from llm_requests import gemini_call
FASTAPI_URL = "http://127.0.0.1:8000/tickets"
def get_open_list():
    token = EDESK_API_KEY.strip()
    headers = {
            "accept": "application/json",
            "authorization": token
        }
    url = "https://api.edesk.com/v1/tickets?filter_status_equals=Open"

    

    response = requests.get(url, headers=headers)

    return response.json

st.set_page_config(layout="wide") 

# --- 1. THE SIDEBAR (Selection) ---
with st.sidebar:
    st.title("Queue")
    #open_tickets = get_open_list()
    open_tickets = ["683926311", "683824469", "TCK-103"]
    ticket_id = st.selectbox("Select a ticket to review:", open_tickets)
    st.button("Refresh Queue")


st.header(f"Reviewing Ticket: {ticket_id}")


col_history, col_editor = st.columns([1, 1]) # Split screen 50/50

response = requests.get(f"{FASTAPI_URL}/{ticket_id}")

with col_history:
    st.subheader("Context")

    
    
    for message in response.json()["messages"]:
        st.chat_message(message["role"]).write(message["text"])

with col_editor:
    st.subheader("Proposed AI Response")
    
    draft_text = gemini_call(last_message=response.json()["messages"][-1]["text"], history=response.json()["messages"][:-1])

    corrected_text = st.text_area("Edit response here:", value=draft_text, height=300)
    
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("🚀 Approve & Send", use_container_width=True):
            st.success("Response sent to customer!")

    with c2:
        if st.button("🔄 Reprompt AI", use_container_width=True):
            st.info("Generating new version...")
    with c3:
        if st.button("👉 Go straight to Ticket", use_container_width=True):
            st.info("Generating new version...")

