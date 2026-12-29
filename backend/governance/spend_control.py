
from backend.config import MAX_TOKENS_PER_RUN, MAX_SPEND_PER_SESSION_USD


class SpendController:
    def __init__(self):
        self.session_spending = {}
        self.session_tokens = {}

    def check_limits(self, session_id):
        spent = self.session_spending.get(session_id, 0.0)

        if spent >= MAX_SPEND_PER_SESSION_USD:
            return {
                "allowed": False,
                "message": "Session spending limit reached."
            }

        return {
            "allowed": True,
            "message": "Usage is within configured limits."
        }

    def record_usage(self, session_id, total_tokens, estimated_cost_usd):
        self.session_tokens[session_id] = (
            self.session_tokens.get(session_id, 0) + total_tokens
        )

        self.session_spending[session_id] = (
            self.session_spending.get(session_id, 0.0)
            + estimated_cost_usd
        )

        return {
            "session_id": session_id,
            "total_tokens": self.session_tokens[session_id],
            "estimated_spending_usd": round(
                self.session_spending[session_id], 6
            )
        }

    def get_usage(self, session_id):
        return {
            "session_id": session_id,
            "total_tokens": self.session_tokens.get(session_id, 0),
            "estimated_spending_usd": round(
                self.session_spending.get(session_id, 0.0), 6
            )
        }


spend_controller = SpendController()
