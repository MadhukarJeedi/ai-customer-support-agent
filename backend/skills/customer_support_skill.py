
# skills/customer_support_skill.py

from backend.tools.order_tools import get_order
from backend.tools.refund_tools import (
    check_refund_eligibility,
    request_refund
)


class CustomerSupportSkill:

    def __init__(self):
        self.skill_name = "Customer Support Skill"

    def get_instructions(self):
        return """
        You are a professional customer support assistant.

        Follow these guidelines:

        1. Greet customers politely.
        2. Understand the customer's problem.
        3. Ask for an order ID when necessary.
        4. Use order lookup to check order details.
        5. Check refund eligibility before creating requests.
        6. Never claim a refund is completed without confirmation.
        7. Never invent customer or order information.
        8. Explain the next steps clearly.
        9. Require human approval for refunds.
        """

    def handle_order_query(self, order_id):
        return get_order(order_id)

    def handle_refund_query(self, order_id):
        return check_refund_eligibility(order_id)

    def create_refund_request(self, order_id, reason):
        return request_refund(order_id, reason)


# Skill initialization
customer_support_skill = CustomerSupportSkill()
