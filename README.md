# Customer Bot — AI Drafts for Customer Support

Customer Bot is a Python prototype that helps support agents draft replies to pending eDesk tickets. It brings the conversation history and a Gemini-generated draft into the same workspace, so an agent can check the context, edit the wording, and save the approved text as an internal eDesk note.

**Stack:** Python 3.12 · Streamlit · FastAPI · Google Gemini · Redis · Docker

## How it works

1. **Pick a ticket.** The password-protected Streamlit workspace lists pending eDesk tickets in a sidebar.
2. **Get a draft with context.** The FastAPI backend retrieves the ticket and its messages, labels incoming and outgoing messages by speaker, and passes the conversation to Gemini 2.5 Flash. The [system prompt](backend/prompts.py) asks for concise replies in Sedatech’s support voice and a French translation note for messages written in languages other than French or English.
3. **Review and approve.** The agent edits the draft alongside the original conversation. The approval action submits the edited text to eDesk as an internal note.

## Engineering highlights

- **Separate UI and API.** Streamlit handles the queue and review workspace. FastAPI handles ticket history, draft generation, and note submission. The frontend fetches the pending queue directly from eDesk and uses a shared `X-API-Key` header for backend requests.
- **Conversation-aware drafting.** eDesk messages are normalized into a speaker and text before being mapped to Gemini chat history. The final ticket message is sent as the prompt for the next reply.
- **Draft caching.** The draft endpoint uses Redis-backed response caching with a 24-hour expiration to reuse generated drafts across repeated requests.
- **Independent service builds.** The [frontend](frontend/Dockerfile) and [backend](backend/Dockerfile) each have a Dockerfile and their own dependency list.

### Where to start in the code

| File | What to look for |
| --- | --- |
| [`frontend/app.py`](frontend/app.py) | Login, pending ticket queue, conversation view, and draft editor |
| [`backend/main.py`](backend/main.py) | eDesk integration, message normalization, API routes, and cache setup |
| [`backend/llm_requests.py`](backend/llm_requests.py) | Mapping ticket messages to Gemini chat history and generating a draft |
| [`backend/prompts.py`](backend/prompts.py) | Support tone, signature, and translation instructions |

## Run locally

You’ll need Python 3.12, a running Redis instance, an eDesk API key with access to a test queue, and a Gemini API key. This flow uses live integrations: ticket content is sent to Gemini, and approval writes a note to eDesk. Use test tickets for a demo.

From the repository root, create a virtual environment and install both services’ dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt -r frontend/requirements.txt
```

Create `backend/.env`:

```dotenv
EDESK_API_KEY=your-edesk-api-key
GEMINI_API_KEY=your-gemini-api-key
INTERNAL_API_KEY=your-shared-backend-key
REDIS_URL=redis://localhost:6379
```

Create `frontend/.env`:

```dotenv
EDESK_API_KEY=your-edesk-api-key
INTERNAL_API_KEY=your-shared-backend-key
APP_PASSWORD=your-local-login-password
FASTAPI_INTERNAL_URL=http://127.0.0.1:8000/tickets
```

Use the same `INTERNAL_API_KEY` in both files. Keep the `/tickets` suffix in `FASTAPI_INTERNAL_URL`: the frontend appends the ticket ID to that URL.

From the repository root, start the backend and frontend in separate terminals:

```bash
source .venv/bin/activate
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

```bash
source .venv/bin/activate
cd frontend
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open <http://127.0.0.1:8501>, sign in with `APP_PASSWORD`, and select a pending test ticket.

## Prototype status

The main workflow covers ticket review, AI drafting, manual editing, and internal note submission. The **Approve & Send** label currently refers to saving an internal note; public replies are not implemented. **Reprompt AI** and **Go straight to Ticket** are visible in the interface but are not functional end to end.
