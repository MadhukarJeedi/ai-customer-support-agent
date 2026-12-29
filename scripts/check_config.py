
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import GROQ_MODEL, GROQ_API_KEY
from groq import Groq

print("\nChecking Groq configuration...")

print("Model:", GROQ_MODEL)
print("API key loaded:", bool(GROQ_API_KEY))

client = Groq(api_key=GROQ_API_KEY)

try:
    models = client.models.list()

    available = [model.id for model in models.data]

    print("\nChecking selected model...")

    if GROQ_MODEL in available:
        print("SUCCESS: Model is available!")
    else:
        print("Model not found in available model list.")
        print("\nAvailable models:")

        for model in available:
            print("-", model)

except Exception as error:
    print("API Error:", error)
