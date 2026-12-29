
from backend.providers.claude_agent_sdk_provider import ClaudeAgentSDKProvider

print("Testing Claude Agent SDK...")

try:
    agent = ClaudeAgentSDKProvider()

    print("Claude Agent SDK provider initialized!")
    print("Configured model:", agent.model)

except Exception as error:
    print("ERROR:", error)
