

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

    print("Total

  
