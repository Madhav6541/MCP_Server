from langgraph.graph import StateGraph, END
from .state import TeamState
from .nodes import (
    team_lead_node,
    product_manager_node,
    architect_node,
    developer_node,
    tester_node
)

def create_team_graph():
    workflow = StateGraph(TeamState)

    # Add nodes
    workflow.add_node("Team Lead", team_lead_node)
    workflow.add_node("Product Manager", product_manager_node)
    workflow.add_node("Architect", architect_node)
    workflow.add_node("Developer", developer_node)
    workflow.add_node("Tester", tester_node)

    # Set entry point
    workflow.set_entry_point("Team Lead")

    # Conditional routing based on Team Lead's decision
    def router(state: TeamState):
        return state["next_agent"]

    workflow.add_conditional_edges(
        "Team Lead",
        router,
        {
            "Product Manager": "Product Manager",
            "Architect": "Architect",
            "Developer": "Developer",
            "Tester": "Tester",
            "FINISH": END
        }
    )

    # Return edges (Everyone reports back to Team Lead)
    workflow.add_edge("Product Manager", "Team Lead")
    workflow.add_edge("Architect", "Team Lead")
    workflow.add_edge("Developer", "Team Lead")
    workflow.add_edge("Tester", "Team Lead")

    return workflow.compile()
