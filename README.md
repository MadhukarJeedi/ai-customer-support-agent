# AI Customer Support Agent

A domain-specific customer support assistant using Groq for development and
optional Anthropic Claude providers for Claude SDK workflows.

## Project Structure

```text
ai-customer-support-agent/
├── app.py                  # Backward-compatible entry point
├── frontend/
│   ├── terminal_app.py     # Terminal user interface
│   └── README.md
├── backend/
│   ├── config.py
│   ├── agents/
│   ├── providers/
│   ├── tools/
│   ├── skills/
│   ├── memory/
│   └── governance/
├── tests/
├── scripts/
├── data/
├── logs/
├── .env.example
├── requirements.txt
└── README.md
```

## Run the Project

```powershell
cd "C:\Users\Madhukar\Downloads\AI LAB\ai-customer-support-agent"
.\.venv\Scripts\python.exe app.py
```

Or use the frontend entry point directly:

```powershell
.\.venv\Scripts\python.exe frontend\terminal_app.py
```

Type `exit` to leave the application.

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

## Groq Development

Configure `GROQ_API_KEY` in `.env`. Groq is the working development provider.
Anthropic and Claude SDK execution remain optional and require their own API
credentials.