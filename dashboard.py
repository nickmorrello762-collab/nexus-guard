
import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="NEXUS GUARD",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ NEXUS GUARD")
st.subheader("Universal AI Action Accountability Platform")
st.caption("Version 8.0 | Security Monitoring Dashboard")

if "agents" not in st.session_state:
    st.session_state.agents = {
        "AGENT-001": {
            "name": "Finance AI",
            "trust": 100,
            "status": "ACTIVE"
        },
        "AGENT-002": {
            "name": "Office AI",
            "trust": 55,
            "status": "ACTIVE"
        }
    }

if "logs" not in st.session_state:
    st.session_state.logs = []

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choose dashboard",
    ["Overview", "AI Agents", "Security Logs"]
)

agents = st.session_state.agents
logs = st.session_state.logs

if page == "Overview":

    st.header("Security Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Registered Agents", len(agents))
    col2.metric(
        "Active Agents",
        sum(a["status"] == "ACTIVE" for a in agents.values())
    )
    col3.metric(
        "Blocked Actions",
        sum(x["decision"] == "BLOCKED" for x in logs)
    )

    st.success("NEXUS GUARD monitoring dashboard is running.")

    st.subheader("Agent Trust Scores")

    for agent_id, agent in agents.items():
        st.write(agent["name"])
        st.progress(max(0, min(100, agent["trust"])) / 100)

elif page == "AI Agents":

    st.header("AI Agent Management")

    for agent_id, agent in agents.items():

        with st.container(border=True):

            st.subheader(agent["name"])
            st.write("Agent ID:", agent_id)
            st.write("Trust score:", agent["trust"])
            st.write("Status:", agent["status"])

            if agent["status"] == "ACTIVE":

                if st.button("Emergency Stop", key=agent_id):
                    agent["status"] = "DISABLED"

                    logs.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "agent": agent["name"],
                        "action": "Emergency Stop",
                        "decision": "BLOCKED",
                        "risk": 100
                    })

                    st.rerun()

            else:

                if st.button("Reactivate Agent", key="reactivate_" + agent_id):
                    agent["status"] = "ACTIVE"

                    logs.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "agent": agent["name"],
                        "action": "Agent Reactivation",
                        "decision": "ALLOWED",
                        "risk": 0
                    })

                    st.rerun()

elif page == "Security Logs":

    st.header("Security Audit History")

    if logs:

        st.dataframe(logs, use_container_width=True)

    else:

        st.info("No dashboard events recorded yet.")

    if st.button("Clear Dashboard Logs"):
        st.session_state.logs = []
        st.rerun()

st.divider()

st.caption(
    "NEXUS GUARD V8.0 | Demonstration Prototype | "
    "Dashboard events are simulated and stored in session memory."
)
