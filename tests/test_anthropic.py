
print("Starting Anthropic configuration test...")

try:
    from backend.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL

    print("\nANTHROPIC CONFIGURATION CHECK")
    print("=" * 40)

    print(
        "API key configured:",
        bool(
            ANTHROPIC_API_KEY
            and ANTHROPIC_API_KEY != "your_anthropic_key_here"
        )
    )

    print(
        "Model configured:",
        bool(ANTHROPIC_MODEL)
    )

    if not ANTHROPIC_API_KEY:
        print("\nAnthropic API key is missing.")

    elif ANTHROPIC_API_KEY == "your_anthropic_key_here":
        print("\nWaiting for your real Anthropic API key.")

    elif not ANTHROPIC_MODEL:
        print("\nAnthropic model is missing.")

    else:
        print("\nConfiguration values are present.")
        print("A live API test is still required.")

except Exception as error:
    print("\nCONFIGURATION ERROR:")
    print(error)
