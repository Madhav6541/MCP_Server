from typing import TypedDict, List, Optional, Annotated
import operator

class TeamState(TypedDict):
    """
    Represents the state of the engineering team's collaboration.
    """
    # Messages history
    messages: Annotated[List[str], operator.add]
    
    # Original user query
    user_query: str
    
    # Current active agent/phase
    next_agent: str
    
    # Artifacts produced by agents
    requirements: Optional[str]
    architecture_design: Optional[str]
    code_implementation: Optional[str]
    test_report: Optional[str]
    
    # Final response to the user
    final_response: Optional[str]
