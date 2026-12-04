
import sqlite3
import hashlib
import json
import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="NEXUS GUARD V11",
    page_icon="🛡️",
    layout="wide"
)

DB = "nexus_audit.db"


def connect():
    return sqlite3.connect(DB)


def setup():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                agent TEXT,
                action TEXT,
                decision TEXT,
                reason TEXT,
                previous_hash TEXT,
                record_hash TEXT
            )
        """)


def get_last_hash():
    with connect() as db:
        row = db.execute(
            "SELECT record_hash FROM audit_logs ORDER BY id DESC LIMIT 1"
        ).fetchone()

    return row[0] if row else "GENESIS"


def record_event(agent, action, decision, reason):

    timestamp = datetime.now().isoformat()
    previous_hash = get_last_hash()

    event = {
        "timestamp": timestamp,
        "agent": agent,
        "action": action,
        "decision": decision,
        "reason": reason
    }

    event_json = json.dumps(event, sort_keys=True)

    record_hash = hashlib.sha256(
        (previous_hash + event_json).encode()
    ).hexdigest()

    with connect() as db:
        db.execute("""
            INSERT INTO audit_logs (
                timestamp, agent, action, decision,
                reason, previous_hash, record_hash
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp, agent, action, decision,
            reason, previous_hash, record_hash
        ))


def verify_ledger():

    with connect() as db:
        rows = db.execute("""
            SELECT timestamp, agent, action, decision,
                   reason, previous_hash, record_hash
            FROM audit_logs ORDER BY id ASC
        """).fetchall()

    previous_hash = "GENESIS"

    for row in rows:

        timestamp, agent, action, decision, reason, stored_previous, stored_hash = row

        if stored_previous != previous_hash:
            return False

        event = {
            "timestamp": timestamp,
            "agent": agent,
            "action": action,
            "decision": decision,
            "reason": reason
        }

        event_json = json.dumps(event, sort_keys=True)

        expected_hash = hashlib.sha256(
            (previous_hash + event_json).encode()
        ).hexdigest()

        if expected_hash != stored_hash:
            return False

        previous_hash = stored_hash

    return True


setup()

st.title("🛡️ NEXUS GUARD")
st.subheader("V11.0 — Persistent Security Audit System")

st.success("SQLite audit database initialized.")

st.header("Record Security Event")

agent = st.text_input("AI Agent ID", "AGENT-001")
action = st.text_input("Requested Action", "read_document")

decision = st.selectbox(
    "Security Decision",
    ["ALLOWED", "BLOCKED", "PENDING APPROVAL"]
)

reason = st.text_input(
    "Reason",
    "Security policy evaluation"
)

if st.button("Save Security Event"):

    record_event(agent, action, decision, reason)
    st.success("Security event saved to database.")

st.divider()

with connect() as db:
    rows = db.execute("""
        SELECT id, timestamp, agent, action,
               decision, reason, record_hash
        FROM audit_logs ORDER BY id DESC
    """).fetchall()

st.header("Audit History")

if rows:
    st.dataframe(
        rows,
        use_container_width=True
    )
else:
    st.info("No audit records yet.")

st.metric("Total Audit Records", len(rows))

st.header("Ledger Integrity")

if st.button("Verify Audit Ledger"):

    if verify_ledger():
        st.success("LEDGER INTEGRITY VERIFIED")
    else:
        st.error("LEDGER INTEGRITY FAILED")

st.caption(
    "NEXUS GUARD V11.0 | Demonstration prototype. "
    "SQLite persistence depends on the hosting environment. "
    "Hash chaining detects modifications but does not make "
    "the database immutable."
)
