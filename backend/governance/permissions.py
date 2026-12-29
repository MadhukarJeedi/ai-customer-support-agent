
# governance/permissions.py

# Backend governance permissions.


class PermissionManager:
    def __init__(self) -> None:
        self.permissions = {
            "customer": {
                "check_order",
                "get_all_orders",
                "check_refund_eligibility",
                "request_refund",
                "get_refund_request",
            },
            "admin": {
                "check_order",
                "get_all_orders",
                "check_refund_eligibility",
                "request_refund",
                "get_refund_request",
                "approve_refund",
            },
        }
        self.tool_allowlist = set().union(*self.permissions.values())
        self.model_allowlist = {
            "groq": {
                "openai/gpt-oss-120b",
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant",
            },
            "anthropic": set(),
            "claude-agent-sdk": set(),
        }

    @staticmethod
    def _normalize(value: str) -> str:
        return value.strip().lower()

    def check_permission(self, role: str, action: str) -> dict:
        normalized_role = self._normalize(role)
        normalized_action = self._normalize(action)

        if normalized_role not in self.permissions:
            return {
                "allowed": False,
                "role": normalized_role,
                "action": normalized_action,
                "message": "Permission denied: unknown role.",
            }

        if normalized_action not in self.tool_allowlist:
            return {
                "allowed": False,
                "role": normalized_role,
                "action": normalized_action,
                "message": "Permission denied: unknown or unauthorized tool.",
            }

        if normalized_action not in self.permissions[normalized_role]:
            return {
                "allowed": False,
                "role": normalized_role,
                "action": normalized_action,
                "message": "Permission denied for this role.",
            }

        return {
            "allowed": True,
            "role": normalized_role,
            "action": normalized_action,
            "message": "Permission granted.",
        }

    def validate_model(self, provider: str, model: str) -> dict:
        normalized_provider = self._normalize(provider)
        normalized_model = model.strip()
        allowed = self.model_allowlist.get(normalized_provider)

        if allowed is not None and allowed:
            permitted = normalized_model in allowed
        else:
            permitted = bool(normalized_model)

        if permitted:
            return {
                "allowed": True,
                "provider": normalized_provider,
                "model": normalized_model,
                "message": "Model is allowed.",
            }

        return {
            "allowed": False,
            "provider": normalized_provider,
            "model": normalized_model,
            "message": "Permission denied: model is not allow-listed.",
        }

    def add_permission(self, role: str, action: str) -> bool:
        normalized_role = self._normalize(role)
        normalized_action = self._normalize(action)

        if normalized_action not in self.tool_allowlist:
            return False

        if normalized_role not in self.permissions:
            self.permissions[normalized_role] = set()
        self.permissions[normalized_role].add(normalized_action)
        return True

    def approve_refund_permission(self, role: str) -> dict:
        normalized_role = self._normalize(role)
        if normalized_role != "admin":
            return {
                "allowed": False,
                "role": normalized_role,
                "action": "approve_refund",
                "message": "Refund approval requires an authenticated admin.",
            }
        return self.check_permission(normalized_role, "approve_refund")


permission_manager = PermissionManager()
