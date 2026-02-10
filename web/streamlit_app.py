import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000/consult"

st.set_page_config(page_title="MCP Team", layout="centered")
st.title("Welcome to your Software Engineering team")
st.write("Enter a request and consult the simulated engineering team.")

query = st.text_area("Request", value="Create a simple Python script to calculate the factorial of a number.", height=150)

col1, col2 = st.columns([3,1])
with col2:
    run = st.button("Run")

if run:
    if not query.strip():
        st.error("Please enter a request.")
    else:
        with st.spinner("Consulting the team..."):
            try:
                resp = requests.post(BACKEND_URL, json={"query": query}, timeout=120)
                resp.raise_for_status()
                data = resp.json()
            except Exception as e:
                st.error(f"Request failed: {e}")
                st.stop()

        # Show final response prominently (render markdown/code if present)
        final = data.get("final_response") if isinstance(data, dict) else None
        if final:
            st.markdown("## Final Response")
            # Render markdown so code blocks show nicely
            st.markdown(final)
        else:
            st.markdown("## Result")
            st.json(data)

        # Compact per-agent outputs: show preview and expandable full text
        agent_outputs = data.get("agent_outputs") if isinstance(data, dict) else None
        if agent_outputs:
            st.markdown("---")
            st.markdown("#### Agent outputs (click to expand)")
            for agent, txt in agent_outputs.items():
                preview = (str(txt).strip().replace('\n', ' '))
                if len(preview) > 180:
                    short = preview[:180].rstrip() + '…'
                else:
                    short = preview
                # show small inline preview and an expander for full content
                st.write(f"**{agent}** — _{short}_")
                with st.expander(f"Show full {agent} output", expanded=False):
                    # Preserve formatting for code blocks
                    st.markdown('''```
''' + str(txt) + '\n```')

        # Collapsed concise message log (deduplicated, last 8 entries)
        msgs = data.get("messages") if isinstance(data, dict) else None
        if msgs:
            seen = set()
            dedup = []
            for m in msgs:
                if m not in seen:
                    dedup.append(m)
                    seen.add(m)
            recent = dedup[-8:]
            with st.expander("Conversation log (compact)", expanded=False):
                for m in recent:
                    st.text(m)
