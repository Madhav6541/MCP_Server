import asyncio
import os
import sys

# Add the project root to sys.path to allow importing from 'src'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from contextlib import asynccontextmanager
from typing import Optional

from mcp.server import FastMCP
import uvicorn

from src.agents.graph import create_team_graph
from src.agents.state import TeamState

# Initialize the team graph
team_graph = create_team_graph()

# Create MCP Server
mcp = FastMCP("Engineering Team")

@mcp.tool()
async def consult_team(query: str) -> str:
    """
    Consults the simulated software engineering team (Lead, PM, Architect, Dev, Tester) 
    to handle a complex software request.
    
    Args:
        query: The user's request (e.g., "Build a Python web scraper")
    """
    initial_state = TeamState(
        messages=[],
        user_query=query,
        next_agent="",
        requirements=None,
        architecture_design=None,
        code_implementation=None,
        test_report=None,
        final_response=None
    )
    
    print(f"Starting consultation for: {query}")
    
    # Run the graph
    # LangGraph's .invoke is synchronous or async depending on setup, but typically async safe or blocking
    # We'll use invoke for simplicity, assuming LLM calls handle async internally or we block 
    # (FastAPI handles blocking code if we don't await, but better to be async usually)
    # Using ainvoke if available is better for async
    result = await team_graph.ainvoke(initial_state)
    # The compiled graph returns the final state; return the final_response string
    final = result.get("final_response") if isinstance(result, dict) else None
    if not final:
        # If final_response is missing, return a textual dump for visibility
        return str(result)
    return final
    
    final_response = result.get("final_response")
    if not final_response:
        return "The team could not complete the request."
    
    return final_response

if __name__ == "__main__":
    # mcp.run() handles starting the server
    mcp.run()
