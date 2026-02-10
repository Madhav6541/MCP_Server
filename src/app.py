import os
import sys

# Allow imports from repo root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

from src.agents.graph import create_team_graph
from src.agents.state import TeamState

app = FastAPI()

# This backend exposes only the API for a Streamlit frontend.
# Static HTML UI removed; use Streamlit app at web/streamlit_app.py instead.

# Initialize graph
team_graph = create_team_graph()


@app.post("/consult")
async def consult(request: Request):
    data = await request.json()
    query = data.get("query")
    if not query:
        return JSONResponse({"error": "Missing 'query' in JSON body."}, status_code=400)

    initial_state = TeamState(
        messages=[],
        user_query=query,
        next_agent="",
        requirements=None,
        architecture_design=None,
        code_implementation=None,
        test_report=None,
        final_response=None,
    )

    result = await team_graph.ainvoke(initial_state)

    # Ensure we return a JSON-serializable dict
    if isinstance(result, dict):
        return JSONResponse(result)
    return JSONResponse({"result": str(result)})


if __name__ == "__main__":
    uvicorn.run("src.app:app", host="127.0.0.1", port=8000, reload=False)
