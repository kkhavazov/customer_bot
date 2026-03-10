import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from prompts import prompt

def gemini_call(user_input, reprompt_instruction=None):
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    if reprompt_instruction:
        user_input = f"{user_input}\nCorrection: {reprompt_instruction}"
    return model.generate_content(user_input)

st.set_page_config(page_title="API Response Manager", layout="wide")

st.title("API Response Reviewer (MVP)")
from dotenv import load_dotenv
st.info("Simulate an incoming API call, review the AI draft, and approve the final version.")

if "draft_response" not in st.session_state:
    st.session_state.draft_response = ""
if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Incoming Request")
    user_input = st.text_area("User Message:", "Write a short email explaining a 10% delay in shipping.")
    if st.button("Generate Draft"):
        response = model.generate_content(prompt+user_input)
        st.session_state.draft_response = response.text
        st.success("Draft Generated!")

st.subheader("Review Conversation")
for msg in st.session_state.history:
    st.write(f"**{msg['role']}:** {msg['content']}")

if st.session_state.draft_response:
    st.divider()
    st.subheader("Edit Draft Response")
    
    final_output = st.text_area("Live Editor:", value=st.session_state.draft_response, height=300)

    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✅ Approve & Send to API", type="primary"):
            # In the real version, this would trigger your FastAPI webhook
            st.success("Sent to Client!")
            st.session_state.history.append({"role": "User", "content": user_input})
            st.session_state.history.append({"role": "AI (Edited)", "content": final_output})
            st.session_state.draft_response = "" # Clear for next one

    with col2:
        reprompt_instruction = st.text_input("Feedback for AI (Reprompt):", placeholder="Make it shorter...")
        if st.button("🔄 Regenerate"):
            new_prompt = f"Original: {user_input}\nCorrection: {reprompt_instruction}"
            response = model.generate_content(new_prompt)
            st.session_state.draft_response = response.text
            st.rerun()