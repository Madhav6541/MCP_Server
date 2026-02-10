MCP Server — Simulated Engineering Team

What it is
- A small prototype that simulates a software engineering team (Team Lead, Product Manager, Architect, Developer, Tester) as a stateful graph. Given a user request, the system routes work between agent nodes, collects their outputs and returns a final consolidated response.

Key features
- Graph-based workflow using `langgraph`.
- Pluggable LLM provider with a safe Mock LLM for offline/testing use.
- FastAPI backend exposing a `/consult` endpoint.
- Streamlit UI that shows the final response prominently and each agent's outputs as compact expandable "thoughts".

Tech stack
- Python 3.10+
- FastAPI (backend)
- Uvicorn (ASGI server)
- Streamlit (frontend)
- langgraph + langchain-core (workflow & LLM glue)
- MCP

Setup
1. Create and activate a virtual environment, then install project and UI deps:

```bash
python -m pip install -e .
python -m pip install fastapi uvicorn streamlit requests langchain-core langgraph
```

2. Create a `.env` file at the repo root with any provider keys you want to use. Example keys supported by the project:

```
GROQ_API_KEY=your_groq_key_here
```

Behavior: if a valid provider is available the server will try to use it; otherwise the built-in `MockTeamLLM` is used (no keys needed).

Run the app
1) Start the backend API:

```bash
uvicorn src.app:app --reload
```

2) Start the Streamlit UI in another terminal:

```bash
streamlit run web/streamlit_app.py
```

3) Open the URL printed by Streamlit (usually http://localhost:8501). Enter a request and click Run.

API usage
- POST /consult with JSON {"query": "..."} returns a JSON state including `final_response`, `agent_outputs` and `messages`.

Quick troubleshooting
- If you see Groq 401 errors: your `GROQ_API_KEY` is invalid. Remove/clear it to force mock mode.
- If you see Groq 404 model errors: set `GROQ_MODEL` to one of the supported models (e.g. `groq/compound-mini`, `llama-3.1-8b-instant`).
- To force mock behavior for testing, unset provider keys in `.env` and restart the server.

Security note
- Do not commit `.env` to version control. Add `.env` to `.gitignore` if it isn't already ignored.

Usage Examples
![alt text](image.png)

![alt text](image-1.png)

![alt text](image-2.png)