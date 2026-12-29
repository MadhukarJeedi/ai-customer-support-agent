
from groq import Groq

from backend.config import GROQ_API_KEY, GROQ_MODEL


class GroqProvider:

    def __init__(self):

        if not GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        self.client = Groq(
            api_key=GROQ_API_KEY
        )

        self.model = GROQ_MODEL

    def generate_response(
        self,
        user_message: str,
        system_prompt: str = (
            "You are a helpful AI customer support agent. "
            "Answer customers politely and clearly. "
            "Never invent order information or claim a refund "
            "has been processed unless the tool confirms it."
        ),
        max_tokens: int = 1000
    ):

        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],

                max_tokens=max_tokens,

                temperature=0.3
            )

            answer = response.choices[0].message.content

            usage = response.usage

            return {
                "success": True,
                "provider": "groq",
                "model": self.model,
                "answer": answer,
                "usage": {
                    "prompt_tokens": usage.prompt_tokens,
                    "completion_tokens": usage.completion_tokens,
                    "total_tokens": usage.total_tokens
                }
            }

        except Exception as error:

            return {
                "success": False,
                "provider": "groq",
                "error": str(error)
            }
