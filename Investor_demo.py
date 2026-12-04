
import streamlit as st

st.set_page_config(
    page_title="NEXUS GUARD | Investor Demo",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ NEXUS GUARD")
st.subheader("Universal AI Action Accountability")

st.markdown("""
### The problem
AI agents can perform actions with real-world consequences.
Organizations need visibility, permission controls and accountability.

### Our proposed solution
NEXUS GUARD is a security and accountability layer
designed to monitor AI-agent actions before they are executed.

### Core capabilities
""")

features = [
    ("AI Identity", "Identify registered AI agents."),
    ("Permission Control", "Check whether an agent is authorized."),
    ("Risk Assessment", "Evaluate the risk of requested actions."),
    ("Human Approval", "Request human authorization for sensitive actions."),
    ("Emergency Stop", "Disable an agent in the demonstration."),
    ("Audit Trail", "Record events in a hash-linked audit log."),
    ("Monitoring", "Display agent activity and security events.")
]

for name, description in features:
    st.markdown(f"**{name}** — {description}")

st.divider()

st.header("How it works")

steps = [
    "1. An AI agent requests an action.",
    "2. NEXUS GUARD checks the agent's identity.",
    "3. Permissions and risk are evaluated.",
    "4. Sensitive actions require human approval.",
    "5. The decision is recorded in an audit trail."
]

for step in steps:
    st.write(step)

st.divider()

st.header("Demonstration status")

st.info(
    "This is an experimental prototype. "
    "The current demonstration uses simulated AI-agent activity."
)

st.header("Development roadmap")

st.write("""
- Connect to real AI agents.
- Test unauthorized actions.
- Add authenticated human administrators.
- Strengthen audit integrity.
- Conduct independent security testing.
- Prepare for pilot deployments.
""")

st.caption("NEXUS GUARD | Experimental AI Security Prototype")
