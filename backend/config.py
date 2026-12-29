
import os
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)

AI_PROVIDER = os.getenv("AI_PROVIDER", "groq")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Updated Groq model
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL")

MAX_TOKENS_PER_RUN = int(
    os.getenv("MAX_TOKENS_PER_RUN", "1000")
)

MAX_SPEND_PER_SESSION_USD = float(
    os.getenv("MAX_SPEND_PER_SESSION_USD", "0.10")
)

MAX_TOOL_CALLS_PER_RUN = int(
    os.getenv("MAX_TOOL_CALLS_PER_RUN", "5")
)

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    str(PROJECT_ROOT / "data" / "sessions.db")
)
