
from anthropic import Anthropic
from backend.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL


class AnthropicProvider:

    def __init__(self):

        if not ANTHROPIC_API_KEY:
            raise ValueError(
                "ANTHROPIC_API_KEY is missing. "
                "Add your key to the .env file."
            )

        if not ANTHROPIC_MODEL:
            raise ValueError(
                "ANTHROPIC_MODEL is missing. "
                "Configure an available Claude model."
            )

        self.client = Anthropic(
            api_key=ANTHROPIC_API_KEY
        )

        self.model = ANTHROPIC_MODEL

    def generate_response(
        self,
        user_message: str,
        max_tokens: int = 1000
    ):

        try:

            response = self.client.messages.create(

                model=self.model,

                max_tokens=max_tokens,

                system=(
                    "You are a helpful AI customer support agent. "
                    "Answer customers politely and accurately. "
                    "Never invent order details or claim that a "
                    "refund was processed without confirmation."
                ),

                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ]
            )

            answer = "\n".join(
                block.text
                for block in response.content
                if block.type == "text"
            )

            return {
                "success": True,
                "provider": "anthropic",
                "model": self.model,
                "answer": answer,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            }

        except Exception as error:

            return {
                "success": False,
                "provider": "anthropic",
                "error": str(error)
            }
