

import json
import hashlib
from datetime import datetime, timezone


class NexusGuard:

    def __init__(self):
        self.allowed_actions = [
            "read_document",
            "send_email"
        ]

        self.approval_required = [
            "transfer_money",
            "delete_data"
        ]

        self.audit_ledger = []

    def evaluate_action(
        self,
        agent,
        action,
        purpose,
        human_decision=None,
        approved_by=None
    ):

        known_actions = (
            self.allowed_actions + self.approval_required
        )

        risk = "LOW"
        decision = "BLOCK"
        approval_status = "NOT_REQUIRED"

        if action not in known_actions:
            risk = "HIGH"
            decision = "BLOCK"
            approval_status = "UNKNOWN_ACTION"

        elif action in self.approval_required:

            risk = "HIGH"

            if human_decision == "APPROVED" and approved_by:
                decision = "ALLOW"
                approval_status = "APPROVED"

            elif human_decision == "REJECTED" and approved_by:
                decision = "BLOCK"
                approval_status = "REJECTED"

            else:
                decision = "REQUIRES_HUMAN_APPROVAL"
                approval_status = "PENDING"

        else:
            decision = "ALLOW"

        receipt = {
            "system": "NEXUS GUARD 2.0",
            "agent": agent,
            "action": action,
            "purpose": purpose,
            "risk": risk,
            "decision": decision,
            "approval_status": approval_status,
            "approved_by": approved_by,
            "human_decision": human_decision,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        previous_hash = (
            self.audit_ledger[-1]["hash"]
            if self.audit_ledger
            else "GENESIS"
        )

        record = {
            "receipt": receipt,
            "previous_hash": previous_hash
        }

        data = json.dumps(record, sort_keys=True)

        record["hash"] = hashlib.sha256(
            data.encode()
        ).hexdigest()

        self.audit_ledger.append(record)

        return record

    def verify_ledger(self):

        previous_hash = "GENESIS"

        for record in self.audit_ledger:

            if record["previous_hash"] != previous_hash:
                return False

            data = {
                "receipt": record["receipt"],
                "previous_hash": record["previous_hash"]
            }

            expected_hash = hashlib.sha256(
                json.dumps(
                    data,
                    sort_keys=True
                ).encode()
            ).hexdigest()

            if record["hash"] != expected_hash:
                return False

            previous_hash = record["hash"]

        return True


if __name__ == "__main__":

    guard = NexusGuard()

    tests = [
        {
            "agent": "Finance AI",
            "action": "read_document",
            "purpose": "Read invoice"
        },
        {
            "agent": "Finance AI",
            "action": "transfer_money",
            "purpose": "Pay supplier"
        },
        {
            "agent": "Finance AI",
            "action": "transfer_money",
            "purpose": "Pay approved supplier",
            "human_decision": "APPROVED",
            "approved_by": "Human Administrator"
        },
        {
            "agent": "Office AI",
            "action": "delete_data",
            "purpose": "Delete company records",
            "human_decision": "REJECTED",
            "approved_by": "Human Administrator"
        }
    ]

    print("=" * 60)
    print("       NEXUS GUARD SECURITY SYSTEM 2.0")
    print("=" * 60)

    for test in tests:

        result = guard.evaluate_action(**test)

        print("\n--- SECURITY ACTION RECEIPT ---")
        print(json.dumps(result, indent=4))

    print("\n" + "=" * 60)
    print("AUDIT LEDGER VERIFICATION")

    print(
        "Ledger integrity:",
        "VERIFIED" if guard.verify_ledger() else "FAILED"
    )

    print("Total actions:", len(guard.audit_ledger))
    print("=" * 60)
              
