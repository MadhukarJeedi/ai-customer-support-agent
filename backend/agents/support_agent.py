
import re

from backend.providers.groq_provider import GroqProvider
from backend.skills.customer_support_skill import customer_support_skill
from backend.memory.session_manager import session_manager
from backend.governance.permissions import permission_manager
from backend.governance.spend_control import spend_controller

from backend.tools.order_tools import get_order
from backend.tools.refund_tools import (
    check_refund_eligibility,
    request_refund
)


class SupportAgent:
    def __init__(self):
        self.ai_provider = GroqProvider()
        self.skill = customer_support_skill
        self.memory = session_manager
        self.permissions = permission_manager
        self.spend = spend_controller
        self.system_prompt = self.skill.get_instructions()

    def process_message(self, session_id, user_message, role="customer"):

        limit_check = self.spend.check_limits(session_id)

        if not limit_check["allowed"]:
            return {
                "success": False,
                "message": limit_check["message"]
            }

        self.memory.create_session(session_id)

        order_match = re.search(
            r"\bORD\d+\b",
            user_message.upper()
        )

        message_lower = user_message.lower()

        tool_result = None
        tool_name = None

        if order_match:
            order_id = order_match.group(0)

            refund_request_words = [
                "request a refund",
                "request refund",
                "want a refund",
                "want refund",
                "get a refund",
                "process a refund",
                "process refund"
            ]

            refund_check_words = [
                "refund eligible",
                "check refund",
                "refund eligibility",
                "eligible for a refund"
            ]

            is_refund_request = any(
                phrase in message_lower
                for phrase in refund_request_words
            )

            is_refund_check = any(
                phrase in message_lower
                for phrase in refund_check_words
            )

            if is_refund_request or is_refund_check:

                permission = self.permissions.check_permission(
                    role,
                    "check_refund_eligibility"
                )

                if not permission["allowed"]:
                    return {
                        "success": False,
                        "message": "You do not have permission to check refund eligibility."
                    }

                eligibility = check_refund_eligibility(order_id)

                if is_refund_request:
                    if not eligibility.get("success"):
                        tool_result = eligibility
                        tool_name = "check_refund_eligibility"

                    elif not eligibility.get("eligible"):
                        tool_result = eligibility
                        tool_name = "check_refund_eligibility"

                    else:
                        request_permission = self.permissions.check_permission(
                            role,
                            "request_refund"
                        )

                        if not request_permission["allowed"]:
                            return {
                                "success": False,
                                "message": "You do not have permission to request a refund."
                            }

                        tool_result = request_refund(
                            order_id,
                            user_message
                        )
                        tool_name = "request_refund"

                else:
                    tool_result = eligibility
                    tool_name = "check_refund_eligibility"

            else:
                permission = self.permissions.check_permission(
                    role,
                    "check_order"
                )

                if not permission["allowed"]:
                    return {
                        "success": False,
                        "message": "You do not have permission to check orders."
                    }

                tool_result = get_order(order_id)
                tool_name = "check_order"

        previous_history = self.memory.get_history(session_id)

        conversation = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in previous_history
        )

        full_prompt = f"""
Customer support instructions:
{self.system_prompt}

Previous conversation:
{conversation}

Executed Python tool:
{tool_name or "No tool executed"}

Actual tool result:
{tool_result or "No tool result available"}

Current customer message:
{user_message}

Respond politely and accurately.

If the tool result contains a refund request ID and
Pending Approval status, tell the customer that the
request was created and is awaiting human approval.

If the refund is not eligible, explain the actual result.

Never claim a refund has been paid or completed.
Never invent order details or refund policies.
Do not call tools.
"""

        result = self.ai_provider.generate_response(
            user_message=full_prompt,
            system_prompt=(
                "You are a customer support assistant. "
                "Use only the supplied information. "
                "Do not call tools."
            )
        )

        if not result["success"]:
            return result

        self.memory.add_message(
            session_id,
            "user",
            user_message
        )

        self.memory.add_message(
            session_id,
            "assistant",
            result["answer"]
        )

        usage = result.get("usage", {})

        self.spend.record_usage(
            session_id,
            usage.get("total_tokens", 0),
            0.0
        )

        return {
            "success": True,
            "session_id": session_id,
            "provider": result["provider"],
            "answer": result["answer"],
            "usage": usage,
            "tool_name": tool_name,
            "tool_result": tool_result
        }


support_agent = SupportAgent()
