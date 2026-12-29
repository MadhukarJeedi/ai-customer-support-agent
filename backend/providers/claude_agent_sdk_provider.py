
import asyncio

from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AssistantMessage,
    ResultMessage,
    TextBlock,
)

from backend.config import ANTHROPIC_MODEL


class ClaudeAgentSDKProvider:
    def __init__(self):
        if not ANTHROPIC_MODEL:
            raise ValueError(
                "ANTHROPIC_MODEL is missing in your .env file."
            )

        self.model = ANTHROPIC_MODEL

    async def _generate_response(self, user_message: str):
        options = ClaudeAgentOptions(
            model=self.model,
            system_prompt=(
                "You are a professional AI customer support agent. "
                "Be polite, helpful, and accurate. "
                "Never invent order details. "
                "Never claim a refund was processed without confirmation."
            ),
            max_turns=1,
            disallowed_tools=["Bash", "Write", "Edit"],
        )

        answer_parts = []
        usage = {}

        async for message in query(
            prompt=user_message,
            options=options,
        ):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        answer_parts.append(block.text)

            elif isinstance(message, ResultMessage):
                usage = {
                    "total_cost_usd": message.total_cost_usd,
                    "duration_ms": message.duration_ms,
                }

        return {
            "success": True,
            "provider": "claude-agent-sdk",
            "model": self.model,
            "answer": "\n".join(answer_parts),
            "usage": usage,
        }

    def generate_response(self, user_message: str):
        try:
            result = asyncio.run(
                self._generate_response(user_message)
            )
            return result

        except Exception as error:
            return {
                "success": False,
                "provider": "claude-agent-sdk",
                "error": str(error),
            }
