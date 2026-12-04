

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


  
