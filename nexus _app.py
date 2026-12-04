
import streamlit as st
import sqlite3
import hashlib
import json
from datetime import datetime

DB = "nexus_guard_v12.db"

st.set_page_config(
    page_title="NEXUS GUARD V12",
    page_icon="🛡️",
    layout="wide"
)


# DATABASE
def connect():
    return sqlite3.connect(DB)


def setup():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS agents (
                agent_id TEXT PRIMARY KEY,
                name TEXT,
                key_hash TEXT,
                permissions TEXT,
                trust INTEGER DEFAULT 100,
                active INTEGER DEFAULT 1
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                action TEXT,
                risk INTEGER,
                status TEXT,
                reason TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event TEXT,
                previous_hash TEXT,
                record_hash TEXT
            )
        """)

        db.execute("""
            INSERT OR IGNORE INTO agents
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            "AGENT-001",
            "Finance AI",
            hashlib.sha256(
                b"FINANCE-DEMO-KEY"
            ).hexdigest(),
            json.dumps(["read_document", "transfer_money"]),
            100,
            1
        ))

        db.execute("""
            INSERT OR IGNORE INTO agents
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            "AGENT-002",
            "Office AI",
            hashlib.sha256(
                b"OFFICE-DEMO-KEY"
            ).hexdigest(),
            json.dumps(["read_document", "send_email"]),
            100,
            1
        ))


# AUDIT SYSTEM
def record_event(event):

    with connect() as db:
        row = db.execute("""
            SELECT record_hash FROM audit
            ORDER BY id DESC LIMIT 1
        """).fetchone()

        previous = row[0] if row else "GENESIS"

        event_text = json.dumps(event, sort_keys=True)

        new_hash = hashlib.sha256(
            (previous + event_text).encode()
        ).hexdigest()

        db.execute("""
            INSERT INTO audit (event, previous_hash, record_hash)
            VALUES (?, ?, ?)
        """, (event_text, previous, new_hash))


def verify_audit():

    with connect() as db:
        records = db.execute("""
            SELECT event, previous_hash, record_hash
            FROM audit ORDER BY id
        """).fetchall()

    previous = "GENESIS"

    for event_text, stored_previous, stored_hash in records:

        if stored_previous != previous:
            return False

        expected = hashlib.sha256(
            (previous + event_text).encode()
        ).hexdigest()

        if expected != stored_hash:
            return False

        previous = stored_hash

    return True


# SECURITY ENGINE
def risk_score(action):
    scores = {
        "read_document": 5,
        "send_email": 25,
        "transfer_money": 95,
        "delete_data": 90,
        "change_permissions": 85,
        "export_customer_data": 90
    }

    return scores.get(action, 70)


def submit_action(agent_id, secret, action):

    with connect() as db:
        agent = db.execute("""
            SELECT name, key_hash, permissions, trust, active
            FROM agents WHERE agent_id = ?
        """, (agent_id,)).fetchone()

        if not agent:
            decision = "BLOCKED"
            reason = "Unknown agent identity"

        elif not agent[4]:
            decision = "BLOCKED"
            reason = "Emergency shutdown active"

        else:
            name, stored_key, permissions, trust, active = agent

            supplied_key = hashlib.sha256(
                secret.encode()
            ).hexdigest()

            if not hashlib.compare_digest if False else False:
                pass

            if supplied_key != stored_key:
                decision = "BLOCKED"
                reason = "Invalid agent credentials"

            elif action not in json.loads(permissions):
                decision = "BLOCKED"
                reason = "Permission denied"

                db.execute("""
                    UPDATE agents SET trust = MAX(0, trust - 15)
                    WHERE agent_id = ?
                """, (agent_id,))

            elif risk_score(action) >= 85:
                db.execute("""
                    INSERT INTO requests
                    (agent_id, action, risk, status, reason)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    agent_id, action, risk_score(action),
                    "PENDING", "Requires human approval"
                ))

                decision = "PENDING APPROVAL"
                reason = "Critical action requires human review"

            else:
                decision = "ALLOWED"
                reason = "Identity and permission checks passed"

        record_event({
            "time": datetime.now().isoformat(),
            "agent": agent_id,
            "action": action,
            "decision": decision,
            "reason": reason
        })

    return decision, reason


setup()

# NAVIGATION
st.title("🛡️ NEXUS GUARD")
st.caption("V12.0 | Integrated AI Security Demonstration")

page = st.sidebar.radio(
    "SECURITY CONSOLE",
    [
        "Overview",
        "Identity & Actions",
        "Human Approval",
        "Agent Control",
        "Audit Ledger"
    ]
)


# OVERVIEW
if page == "Overview":

    st.header("Security Overview")

    with connect() as db:
        agents = db.execute(
            "SELECT * FROM agents"
        ).fetchall()

        total_requests = db.execute(
            "SELECT COUNT(*) FROM requests"
        ).fetchone()[0]

        pending = db.execute(
            "SELECT COUNT(*) FROM requests WHERE status='PENDING'"
        ).fetchone()[0]

        audit_count = db.execute(
            "SELECT COUNT(*) FROM audit"
        ).fetchone()[0]

    active = sum(agent[5] == 1 for agent in agents)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Registered Agents", len(agents))
    c2.metric("Active Agents", active)
    c3.metric("Pending Approvals", pending)
    c4.metric("Audit Events", audit_count)

    st.divider()

    st.subheader("Registered AI Agents")

    for agent in agents:
        st.write(
            f"**{agent[1]}** — {agent[0]} | "
            f"Trust: {agent[4]} | "
            f"{'ACTIVE' if agent[5] else 'DISABLED'}"
        )


# IDENTITY AND ACTIONS
elif page == "Identity & Actions":

    st.header("AI Identity Verification")

    agent_id = st.text_input("Agent ID")

    secret = st.text_input(
        "Agent Secret Key",
        type="password"
    )

    action = st.selectbox(
        "Requested Action",
        [
            "read_document",
            "send_email",
            "transfer_money",
            "delete_data",
            "change_permissions",
            "export_customer_data"
        ]
    )

    st.write("Risk score:", risk_score(action))

    if st.button("Verify Identity & Submit Action"):

        decision, reason = submit_action(
            agent_id, secret, action
        )

        if decision == "ALLOWED":
            st.success(decision)
        elif decision == "PENDING APPROVAL":
            st.warning(decision)
        else:
            st.error(decision)

        st.write("Reason:", reason)


# HUMAN APPROVAL
elif page == "Human Approval":

    st.header("Human Approval Center")

    with connect() as db:
        requests = db.execute("""
            SELECT id, agent_id, action, risk
            FROM requests WHERE status='PENDING'
            ORDER BY id
        """).fetchall()

    if not requests:
        st.info("No pending approval requests.")

    for request in requests:

        request_id, agent_id, action, risk = request

        with st.container(border=True):

            st.subheader(f"Request #{request_id}")
            st.write("Agent:", agent_id)
            st.write("Action:", action)
            st.metric("Risk score", risk)

            reviewer = st.text_input(
                "Reviewer name",
                key=f"reviewer_{request_id}"
            )

            reason = st.text_input(
                "Decision reason",
                key=f"reason_{request_id}"
            )

            c1, c2 = st.columns(2)

            def decide(status):
                if not reviewer.strip() or not reason.strip():
                    st.error("Enter reviewer and reason.")
                    return

                with connect() as db:
                    db.execute("""
                        UPDATE requests SET status=?, reason=?
                        WHERE id=?
                    """, (status, reason, request_id))

                record_event({
                    "time": datetime.now().isoformat(),
                    "event": "HUMAN_DECISION",
                    "request": request_id,
                    "reviewer": reviewer,
                    "decision": status,
                    "reason": reason
                })

                st.rerun()

            with c1:
                if st.button("Approve", key=f"a{request_id}"):
                    decide("APPROVED")

            with c2:
                if st.button("Reject", key=f"r{request_id}"):
                    decide("REJECTED")


# AGENT CONTROL
elif page == "Agent Control":

    st.header("Emergency Agent Control")

    with connect() as db:
        agents = db.execute(
            "SELECT agent_id, name, active FROM agents"
        ).fetchall()

    for agent_id, name, active in agents:

        with st.container(border=True):

            st.subheader(name)
            st.write("Agent ID:", agent_id)
            st.write("Status:", "ACTIVE" if active else "DISABLED")

            if active:
                if st.button("Emergency Stop", key=agent_id):

                    with connect() as db:
                        db.execute("""
                            UPDATE agents SET active=0
                            WHERE agent_id=?
                        """, (agent_id,))

                    record_event({
                        "time": datetime.now().isoformat(),
                        "event": "EMERGENCY_STOP",
                        "agent": agent_id
                    })

                    st.rerun()

            else:
                if st.button(
                    "Reactivate",
                    key="reactivate_" + agent_id
                ):

                    with connect() as db:
                        db.execute("""
                            UPDATE agents SET active=1
                            WHERE agent_id=?
                        """, (agent_id,))

                    record_event({
                        "time": datetime.now().isoformat(),
                        "event": "AGENT_REACTIVATED",
                        "agent": agent_id
                    })

                    st.rerun()


# AUDIT LEDGER
elif page == "Audit Ledger":

    st.header("Security Audit Ledger")

    with connect() as db:
        records = db.execute("""
            SELECT id, event, previous_hash, record_hash
            FROM audit ORDER BY id DESC
        """).fetchall()

    if records:
        st.dataframe(
            [
                {
                    "ID": r[0],
                    "Event": r[1],
                    "Previous Hash": r[2],
                    "Record Hash": r[3]
                }
                for r in records
            ],
            use_container_width=True
        )
    else:
        st.info("No audit events recorded.")

    st.metric("Total Records", len(records))

    if st.button("Verify Ledger Integrity"):
        if verify_audit():
            st.success("LEDGER INTEGRITY VERIFIED")
        else:
            st.error("LEDGER INTEGRITY FAILED")


st.divider()

st.caption(
    "NEXUS GUARD V12.0 | Integrated demonstration prototype. "
    "Human reviewer names are not authenticated. "
    "Demo credentials are not production secrets. "
    "Approval records do not execute real external actions. "
    "SQLite hash chaining is tamper-evident, not immutable."
  )
  
