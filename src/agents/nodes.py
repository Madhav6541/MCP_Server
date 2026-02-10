from langchain_core.messages import SystemMessage, HumanMessage
from .state import TeamState
from ..utils.llm import get_llm

# Initialize LLM
llm = get_llm()

def team_lead_node(state: TeamState) -> TeamState:
    """
    Team Lead: Decides the next step or aggregates the final response.
    """
    new_state = dict(state)
    messages = list(new_state.get("messages", []))
    user_query = new_state.get("user_query")

    # If we just started, route to PM
    if not new_state.get("requirements"):
        messages.append(f"Team Lead: Routing to Product Manager to refine requirements for: {user_query}")
        new_state["messages"] = messages
        new_state["next_agent"] = "Product Manager"
        return new_state

    # If requirements exist but no architecture, route to Architect
    if new_state.get("requirements") and not new_state.get("architecture_design"):
        messages.append("Team Lead: Routing to Architect for system design.")
        new_state["messages"] = messages
        new_state["next_agent"] = "Architect"
        return new_state

    # If design exists but no code, route to Developer
    if new_state.get("architecture_design") and not new_state.get("code_implementation"):
        messages.append("Team Lead: Routing to Developer for implementation.")
        new_state["messages"] = messages
        new_state["next_agent"] = "Developer"
        return new_state

    # If code exists but not tested, route to Tester
    if new_state.get("code_implementation") and not new_state.get("test_report"):
        messages.append("Team Lead: Routing to Tester for verification.")
        new_state["messages"] = messages
        new_state["next_agent"] = "Tester"
        return new_state

    # If all done, formulate final response
    if new_state.get("test_report"):
        final_summary = (
            f"Here is the complete solution for your request: '{user_query}'\n\n"
            f"--- REQUIREMENTS ---\n{new_state.get('requirements')}\n\n"
            f"--- ARCHITECTURE ---\n{new_state.get('architecture_design')}\n\n"
            f"--- CODE ---\n{new_state.get('code_implementation')}\n\n"
            f"--- TEST REPORT ---\n{new_state.get('test_report')}"
        )
        messages.append("Team Lead: Project complete. Delivering to user.")
        new_state["messages"] = messages
        new_state["final_response"] = final_summary
        new_state["next_agent"] = "FINISH"
        return new_state

    messages.append("Team Lead: Unknown state, terminating.")
    new_state["messages"] = messages
    new_state["next_agent"] = "FINISH"
    return new_state


def product_manager_node(state: TeamState) -> TeamState:
    """
    Product Manager: Refines requirements based on user query.
    """
    user_query = state["user_query"]
    prompt = f"""
    You are an expert Product Manager. Analyze the following user request and create a clear, concise requirements document.
    
    User Request: {user_query}
    
    Output format:
    - Core Features
    - User Stories
    - Constraints
    """
    try:
        response = llm.invoke([SystemMessage(content="You are a Product Manager."), HumanMessage(content=prompt)])
    except Exception as e:
        print("LLM invoke failed in product_manager_node, falling back to MockTeamLLM:", e)
        from ..utils.llm import MockTeamLLM
        mock = MockTeamLLM()
        # Use the same messages to generate a mock response and extract text
        cr = mock._generate([SystemMessage(content="You are a Product Manager."), HumanMessage(content=prompt)])
        response_text = cr.generations[0].message.content
        class _R: pass
        response = _R()
        response.content = response_text
    new_state = dict(state)
    new_state["requirements"] = response.content
    # store agent output for UI
    agent_outputs = dict(new_state.get("agent_outputs", {}))
    agent_outputs["Product Manager"] = response.content
    new_state["agent_outputs"] = agent_outputs
    msgs = list(new_state.get("messages", []))
    msgs.append("Product Manager: Requirements defined.")
    new_state["messages"] = msgs
    new_state["next_agent"] = "Team Lead"
    return new_state


def architect_node(state: TeamState) -> TeamState:
    """
    Architect: Creates technical design based on requirements.
    """
    requirements = state["requirements"]
    prompt = f"""
    You are a Senior Software Architect. Create a high-level technical design and file structure based on these requirements.
    Use Mermaid logic for diagrams if needed (but return as text code blocks).
    
    Requirements:
    {requirements}
    """
    try:
        response = llm.invoke([SystemMessage(content="You are a Software Architect."), HumanMessage(content=prompt)])
    except Exception as e:
        print("LLM invoke failed in architect_node, falling back to MockTeamLLM:", e)
        from ..utils.llm import MockTeamLLM
        mock = MockTeamLLM()
        cr = mock._generate([SystemMessage(content="You are a Software Architect."), HumanMessage(content=prompt)])
        response_text = cr.generations[0].message.content
        class _R: pass
        response = _R()
        response.content = response_text
    new_state = dict(state)
    new_state["architecture_design"] = response.content
    agent_outputs = dict(new_state.get("agent_outputs", {}))
    agent_outputs["Architect"] = response.content
    new_state["agent_outputs"] = agent_outputs
    msgs = list(new_state.get("messages", []))
    msgs.append("Architect: Design created.")
    new_state["messages"] = msgs
    new_state["next_agent"] = "Team Lead"
    return new_state


def developer_node(state: TeamState) -> TeamState:
    """
    Developer: Writes code based on design.
    """
    design = state["architecture_design"]
    requirements = state["requirements"]
    prompt = f"""
    You are a Senior Python Developer. Write the code implementation based on the design and requirements.
    Provide the code in a single block or multiple blocks with filenames.
    
    Requirements:
    {requirements}
    
    Design:
    {design}
    """
    try:
        response = llm.invoke([SystemMessage(content="You are a Python Developer."), HumanMessage(content=prompt)])
    except Exception as e:
        print("LLM invoke failed in developer_node, falling back to MockTeamLLM:", e)
        from ..utils.llm import MockTeamLLM
        mock = MockTeamLLM()
        cr = mock._generate([SystemMessage(content="You are a Python Developer."), HumanMessage(content=prompt)])
        response_text = cr.generations[0].message.content
        class _R: pass
        response = _R()
        response.content = response_text
    new_state = dict(state)
    new_state["code_implementation"] = response.content
    agent_outputs = dict(new_state.get("agent_outputs", {}))
    agent_outputs["Developer"] = response.content
    new_state["agent_outputs"] = agent_outputs
    msgs = list(new_state.get("messages", []))
    msgs.append("Developer: Code implemented.")
    new_state["messages"] = msgs
    new_state["next_agent"] = "Team Lead"
    return new_state


def tester_node(state: TeamState) -> TeamState:
    """
    Tester: Reviews code and suggests tests.
    """
    code = state["code_implementation"]
    prompt = f"""
    You are a QA Engineer. Review the following code for bugs, security issues, and completeness.
    Suggest a test plan or specific test cases.
    
    Code:
    {code}
    """
    try:
        response = llm.invoke([SystemMessage(content="You are a QA Engineer."), HumanMessage(content=prompt)])
    except Exception as e:
        print("LLM invoke failed in tester_node, falling back to MockTeamLLM:", e)
        from ..utils.llm import MockTeamLLM
        mock = MockTeamLLM()
        cr = mock._generate([SystemMessage(content="You are a QA Engineer."), HumanMessage(content=prompt)])
        response_text = cr.generations[0].message.content
        class _R: pass
        response = _R()
        response.content = response_text
    new_state = dict(state)
    new_state["test_report"] = response.content
    agent_outputs = dict(new_state.get("agent_outputs", {}))
    agent_outputs["Tester"] = response.content
    new_state["agent_outputs"] = agent_outputs
    msgs = list(new_state.get("messages", []))
    msgs.append("Tester: Tests reviewed.")
    new_state["messages"] = msgs
    new_state["next_agent"] = "Team Lead"
    return new_state
