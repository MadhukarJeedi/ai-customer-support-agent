import unittest

from backend.governance.permissions import PermissionManager
from backend.tools.refund_tools import (
    REFUND_REQUESTS,
    approve_refund,
    request_refund,
)


class GovernanceTests(unittest.TestCase):
    def setUp(self) -> None:
        REFUND_REQUESTS.clear()

    def test_customer_cannot_approve_refund(self) -> None:
        refund = request_refund(
            "ORD1003",
            "Defective headphones",
            requester_id="CUSTOMER001",
        )

        approval = approve_refund(
            refund["request_id"],
            approved_by="CUSTOMER001",
            role="customer",
        )

        self.assertFalse(approval["success"])
        self.assertEqual(approval["status"], "Rejected")

    def test_admin_can_approve_refund(self) -> None:
        refund = request_refund(
            "ORD1003",
            "Defective headphones",
            requester_id="CUSTOMER001",
        )

        approval = approve_refund(
            refund["request_id"],
            approved_by="Admin",
            role="admin",
        )

        self.assertTrue(approval["success"])
        self.assertEqual(approval["status"], "Approved")

    def test_requester_cannot_approve_own_refund_as_admin(self) -> None:
        refund = request_refund(
            "ORD1003",
            "Defective headphones",
            requester_id="Rahul",
        )

        approval = approve_refund(
            refund["request_id"],
            approved_by="Rahul",
            role="admin",
        )

        self.assertFalse(approval["success"])

    def test_tool_allowlist_rejects_unknown_tool(self) -> None:
        permissions = PermissionManager()
        result = permissions.check_permission("customer", "delete_customer")
        self.assertFalse(result["allowed"])

    def test_model_allowlist_rejects_unknown_model(self) -> None:
        permissions = PermissionManager()
        result = permissions.validate_model("groq", "not-a-real-model")
        self.assertFalse(result["allowed"])


if __name__ == "__main__":
    unittest.main()
