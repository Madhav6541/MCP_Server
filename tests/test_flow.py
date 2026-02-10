import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from src.agents.graph import create_team_graph
from src.agents.state import TeamState
from dotenv import load_dotenv

load_dotenv()

async def test_team_flow():
    graph = create_team_graph()
    
    initial_state = TeamState(
        messages=[],
        user_query="Create a simple Python script to calculate the factorial of a number.",
        next_agent="",
        requirements=None,
        architecture_design=None,
        code_implementation=None,
        test_report=None,
        final_response=None
    )
    
    print("Running team flow...")
    result = await graph.ainvoke(initial_state)
    
    print("\n\n=== FINAL RESULT ===")
    print(result.get("final_response"))
    print("\n=== MESSAGES ===")
    for msg in result.get("messages", []):
        print(msg)

if __name__ == "__main__":
    asyncio.run(test_team_flow())
