
# app.py

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.agents.support_agent import SupportAgent


def configure_terminal_output() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def main():
    configure_terminal_output()

    print("=" * 55)
    print("       AI CUSTOMER SUPPORT AGENT")
    print("=" * 55)

    try:
        agent = SupportAgent()

        print("\nAI Customer Support Agent is ready!")
        print("Provider: Groq")
        print("\nType 'exit' to close the application.")

        session_id = "CUSTOMER001"

        while True:

            question = input("\nCustomer: ").strip()

            if question.lower() == "exit":
                print("\nThank you for contacting customer support!")
                break

            if not question:
                print("Please enter a question.")
                continue

            result = agent.process_message(
                session_id=session_id,
                user_message=question,
                role="customer"
            )

            if result["success"]:

                print("\nAI AGENT:")
                print("-" * 45)
                print(result["answer"])

                print("\nTOKEN USAGE:")
                print(result.get("usage", {}))

                if result.get("tool_name"):
                    print("\nEXECUTED TOOL:")
                    print(result["tool_name"])

                if result.get("tool_result"):
                    print("\nTOOL RESULT:")
                    print(result["tool_result"])

            else:
                print("\nERROR:")
                print(result.get("message", result.get("error")))

    except Exception as error:
        print("\nAPPLICATION ERROR:")
        print(error)


if __name__ == "__main__":
    main()
