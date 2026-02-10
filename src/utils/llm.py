import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, AIMessage
from langchain_core.language_models import BaseChatModel
from dotenv import load_dotenv

load_dotenv()

class MockTeamLLM(BaseChatModel):
    """
    A Mock LLM that simulates responses for the engineering team agents.
    """
    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        # Extract the prompt to determine which agent is being simulated
        # In our nodes.py, we set system messages like "You are a Product Manager."
        
        last_message = messages[-1].content if hasattr(messages[-1], "content") else str(messages[-1])
        system_role = ""
        # Robustly inspect message contents for role hints
        for m in messages:
            content = getattr(m, "content", str(m))
            text = str(content)
            if "Product Manager" in text or "You are a Product Manager" in text:
                system_role = "Product Manager"
            elif "Software Architect" in text or "You are a Software Architect" in text:
                system_role = "Architect"
            elif "Python Developer" in text or "You are a Python Developer" in text:
                system_role = "Developer"
            elif "QA Engineer" in text or "You are a QA Engineer" in text or "Tester" in text:
                system_role = "Tester"

        response_content = "I am a mocked response."
        
        if system_role == "Product Manager":
            response_content = (
                "## Requirements Document (MOCK)\n"
                "- Core Feature: A script to satisfy the user request.\n"
                "- User Stories: User runs script, script produces output.\n"
                "- Constraints: Must be written in Python."
            )
        elif system_role == "Architect":
            response_content = (
                "## Architecture Design (MOCK)\n"
                "Diagram:\n"
                "```mermaid\n"
                "graph TD;\n"
                "  A[User] --> B[Script];\n"
                "```\n"
                "File Structure:\n"
                "- `main.py`: Entry point."
            )
        elif system_role == "Developer":
            response_content = (
                "## Implementation (MOCK)\n"
                "```python\n"
                "def main():\n"
                "    print('Hello from the mock developer!')\n\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
                "```"
            )
        elif system_role == "Tester":
            response_content = (
                "## Test Report (MOCK)\n"
                "- Status: Passed\n"
                "- Review: Code looks good and meets requirements."
            )
        else:
             # Default generic response
             response_content = f"Mock response to: {last_message[:50]}..."

        from langchain_core.outputs import ChatResult, ChatGeneration
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=response_content))])

    @property
    def _llm_type(self) -> str:
        return "mock-team-llm"

from langchain_google_genai import ChatGoogleGenerativeAI

# ... imports ...

def get_llm(model_name: str = "gpt-4o"):
    """
    Returns a configured ChatOpenAI or ChatGoogleGenerativeAI instance.
    Falls back to MockTeamLLM if no API keys are found.
    """
    openai_api_key = os.getenv("OPENAI_API_KEY")
    google_api_key = os.getenv("GOOGLE_API_KEY")
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_model = os.getenv("GROQ_MODEL", "groq/compound-mini")

    # Prefer Groq if provided
    if groq_api_key and groq_api_key != "your_groq_api_key_here":
        print("Using Groq LLM")
        try:
            # Attempt to use a LangChain Groq wrapper if available
            from langchain_groq import ChatGroq
            print(f"Attempting Groq model: {groq_model}")
            return ChatGroq(model=groq_model, temperature=0, api_key=groq_api_key)
        except Exception as e:
            try:
                # Fallback to a generic groq client if present
                from groq import GroqClient
                print("langchain_groq not available; using groq client (may not integrate with langchain interfaces).")
                return GroqClient(api_key=groq_api_key)
            except Exception:
                print("Groq client not installed. Install 'langchain-groq' or 'groq' to use Groq. Falling back to Mock LLM.")

    if google_api_key and google_api_key != "your_google_api_key_here":
        print("Using Google Gemini LLM")
        # Use Gemini-1.5-flash as default free tier model if not specified, 
        # or map generic "gpt-4o" request to a capable Gemini model.
        gemini_model = "gemini-1.5-flash" if model_name == "gpt-4o" else model_name
        return ChatGoogleGenerativeAI(
            model=gemini_model,
            temperature=0,
            google_api_key=google_api_key
        )

    if openai_api_key and openai_api_key != "your_openai_api_key_here":
        print("Using OpenAI LLM")
        return ChatOpenAI(model=model_name, temperature=0, api_key=openai_api_key)

    print("WARNING: No valid API keys found (OpenAI or Google). Using Mock LLM.")
    return MockTeamLLM()
