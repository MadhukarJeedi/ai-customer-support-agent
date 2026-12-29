# AI Customer Support Agent

A Python terminal-based customer support agent for a small mock online store.
It can look up sample orders, check refund eligibility, create refund requests,
and respond through Groq. It also includes SQLite-backed conversation history,
an optional Claude Agent SDK provider module, permission checks, and automated
tests.

> **Implementation status:** Groq is the provider currently wired into the
> terminal application. The Claude Agent SDK module is optional and is not yet
> integrated with the application's custom order/refund tools. Spend-control
> settings exist, but token and cost limits are not fully enforced. See
> [Current limitations](#current-limitations) before using or submitting this
> project.

## Project Objectives

- Build a domain-specific AI customer-support assistant.
- Use local Python functions for sample order and refund workflows.
- Preserve conversation messages in SQLite across restarts.
- Demonstrate role-based tool permissions and a human refund approval step.
- Keep Groq available as the development provider; make Claude execution
  optional until Anthropic credentials are configured.

## Features

- Groq-powered multi-turn terminal conversation.
- Sample order lookup and refund eligibility checking.
- Refund request creation with `Pending Approval` status.
- An approval function that checks the admin role and prevents requester
  self-approval.
- SQLite persistence for user and assistant messages.
- A reusable `CustomerSupportSkill` class and exported instance.
- Permission checks for customer/admin actions and a configured Groq model
  allow-list.
- Credential-free tests for session persistence and governance.

All order records are mock demonstration data. This project does not make
payments or send refunds.

## Architecture

```text
Terminal user
    |
    v
frontend/terminal_app.py
    |
    v
backend/agents/support_agent.py
    |-- GroqProvider ----------------------> Groq API
    |-- tools/order_tools.py                -> mock order records
    |-- tools/refund_tools.py               -> in-memory mock refund requests
    |-- memory/session_manager.py           -> SQLite session/message history
    |-- skills/customer_support_skill.py    -> support instructions/workflows
    `-- governance/                         -> role checks and spend tracker
```

The agent detects order IDs in the user's message and invokes the matching
Python function before asking Groq to phrase a response using the tool result.
This is application-side tool dispatch; the current Groq setup does not use
provider-native tool calling.

## Technology Stack

- Python 3.11 or later
- Groq Python SDK
- Anthropic Python SDK and Claude Agent SDK (optional)
- SQLite (Python standard library)
- `python-dotenv`
- `unittest` (Python standard library)

## Project Structure

```text
ai-customer-support-agent/
├── app.py                         # Backward-compatible run entry point
├── frontend/
│   └── terminal_app.py            # Terminal interface
├── backend/
│   ├── config.py                  # Environment-based configuration
│   ├── agents/
│   │   └── support_agent.py
│   ├── providers/
│   │   ├── groq_provider.py
│   │   ├── anthropic_provider.py
│   │   └── claude_agent_sdk_provider.py
│   ├── tools/
│   │   ├── order_tools.py
│   │   └── refund_tools.py
│   ├── skills/
│   │   └── customer_support_skill.py
│   ├── memory/
│   │   └── session_manager.py
│   └── governance/
│       ├── permissions.py
│       └── spend_control.py
├── tests/
├── scripts/
├── data/                          # Local SQLite database (ignored by Git)
├── logs/                          # Local runtime logs
├── .env.example                   # Safe configuration template
├── requirements.txt
└── README.md
```

## Installation

Open PowerShell in the cloned project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell prevents virtual-environment activation, run commands using the
environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Never commit `.env`. The `.gitignore` excludes it, local virtual environments,
SQLite database files, and generated logs.

## Environment Configuration

Edit `.env` locally. Do not paste API keys into source code, issues, or commits.

| Variable | Purpose | Example/default |
|---|---|---|
| `AI_PROVIDER` | Provider selection setting | `groq` |
| `GROQ_API_KEY` | Groq credential | Add your own key |
| `GROQ_MODEL` | Groq model ID | `openai/gpt-oss-120b` |
| `ANTHROPIC_API_KEY` | Optional Anthropic credential | Leave unset for Groq |
| `ANTHROPIC_MODEL` | Optional Claude model ID | Configure only for Claude use |
| `MAX_TOKENS_PER_RUN` | Intended per-run token limit | `1000` |
| `MAX_SPEND_PER_SESSION_USD` | Intended session spending limit | `0.10` |
| `MAX_TOOL_CALLS_PER_RUN` | Tool-call limit setting | `5` |
| `DATABASE_PATH` | SQLite session database location | `data/sessions.db` |

These are configuration defaults; see [Spend control](#spend-control-and-usage)
for the limits that are currently enforced versus pending.

## Groq Setup and Run

1. Configure `GROQ_API_KEY` in `.env`.
2. Keep `AI_PROVIDER=groq`.
3. Run the application from the project root:

```powershell
.\.venv\Scripts\python.exe app.py
```

Alternatively, run the terminal frontend directly:

```powershell
.\.venv\Scripts\python.exe frontend\terminal_app.py
```

Enter a customer message at the prompt. Type `exit` to stop. A successful
provider response reports the token usage returned by Groq.

Groq service availability, rate limits, and pricing are set by Groq and can
change. Check the provider's current terms; this project does not guarantee
that any hosted API will always be free.

## Optional Claude Agent SDK Setup

The repository includes `backend/providers/claude_agent_sdk_provider.py`, which
uses the Claude Agent SDK's `query()` interface and accepts a configured model.
Claude use requires an Anthropic credential and may incur charges under the
applicable Anthropic plan.

To try the provider module separately:

1. Configure `ANTHROPIC_API_KEY` and a valid `ANTHROPIC_MODEL` in `.env`.
2. Run the provider initialization check:

```powershell
.\.venv\Scripts\python.exe tests\test_claude_sdk.py
```

This check only initializes the provider; it does not verify a live Claude
request. Do not add a real credential to a test fixture or commit it.

**Important:** Selecting `AI_PROVIDER=claude-agent-sdk` does not currently
switch the terminal application's provider. The support agent constructs
`GroqProvider` directly. Also, the SDK provider has no registered custom
order/refund tools or tool hooks yet. Thus the current app must not be described
as an end-to-end Claude Agent SDK tool-using agent.

## Custom Tools

Implemented Python functions are in `backend/tools/`:

### Orders

- `get_order(order_id)` returns details for a known mock order or a structured
  not-found result.
- `get_all_orders()` returns the available mock order set.

### Refunds

- `check_refund_eligibility(order_id)` currently considers delivered mock
  orders eligible.
- `request_refund(order_id, reason, requester_id="")` creates an in-memory
  request with `Pending Approval` status.
- `approve_refund(request_id, approved_by, role="")` requires the `admin` role,
  rejects self-approval when the requester identity is present, and marks the
  mock request approved.
- `get_refund_request(request_id)` retrieves a request created during the
  current process.

The support agent automatically dispatches order lookup, refund eligibility,
and refund request calls when it recognizes a supported order-ID query. The
terminal interface does not currently provide an authenticated admin login or
an interactive refund-approval workflow. Refund requests are in memory and do
not persist across restarts.

## Reusable Skill

`backend/skills/customer_support_skill.py` defines `CustomerSupportSkill` and
exports `customer_support_skill`. It provides reusable instructions and helper
methods for order lookup, refund eligibility, and refund-request creation. The
skill currently imports this application's tool functions directly.

## Session State and Persistence

`backend/memory/session_manager.py` stores session and message records in
SQLite:

- `sessions`: session ID and creation timestamp.
- `messages`: ordered user/assistant messages with UTC timestamps.

The default database path is `data/sessions.db`; override it with
`DATABASE_PATH`. SQL values are parameterized. Session history is loaded when
handling later messages, and deleting a session removes its messages.

The database contains local conversation data and is intentionally excluded
from Git. Refund request state is not stored in this database.

## Governance and User Checks

`backend/governance/permissions.py` defines customer/admin tool permissions,
checks the Groq model allow-list, and rejects unknown roles/actions. Refund
approval additionally checks for the admin role inside `approve_refund()`.

The role system is a demonstration authorization layer, not authentication.
The terminal app currently assigns the customer role by default; there is no
production identity provider, login, or proof of the caller's role. Do not
deploy it as an authorization boundary without real authentication and
server-side identity binding.

The governance test suite demonstrates blocked actions:

- A customer cannot approve a refund.
- The requester cannot approve their own request.
- Unknown tools and unapproved Groq models are rejected.

## Spend Control and Usage

Groq usage values (prompt, completion, and total tokens) are returned and shown
by the terminal app. `backend/governance/spend_control.py` tracks totals in
memory and reads configured limit values.

Current limitations:

- `MAX_TOKENS_PER_RUN` is configured but not enforced.
- Session spending is not persistent and the application currently records a
  zero estimated cost for Groq usage.
- The current implementation does not calculate documented model prices, so
  the displayed spending value is **not a real cost estimate**.
- The current controller checks the session spend threshold, but this does not
  constitute reliable per-run token or cost capping.

Treat these controls as incomplete. Do not rely on them to prevent API charges.

## Sample Queries and Outputs

Available mock orders:

| Order | Customer | Item | Status | Amount | Estimated delivery |
|---|---|---|---|---:|---|
| `ORD1001` | Rahul | Laptop | Shipped | ₹55,000 | 2026-12-31 |
| `ORD1002` | Priya | Smartphone | Processing | ₹25,000 | 2027-01-02 |
| `ORD1003` | Arjun | Headphones | Delivered | ₹3,000 | 2026-12-25 |

Example customer query:

```text
What is the status of ORD1001?
```

Example response (wording can vary by model):

```text
Your order ORD1001 is currently Shipped.
The estimated delivery date is 31 December 2026.
```

The application also reports the called Python function (`check_order`) and
structured mock tool result. A refund request for delivered order `ORD1003`
creates a request with `Pending Approval`; this does not issue a payment.

## Tests

Run the credential-free session and governance tests:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_session_manager tests.test_governance -v
```

Run test discovery:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

The automated session/governance tests use mock data and do not require a live
Anthropic API key. Live Groq conversations do call the Groq API.

## Current Limitations

The following items from the Module 3 reference brief are not fully completed:

1. The Claude Agent SDK provider is not selected by the application and does
   not register typed custom tools or SDK hooks.
2. Groq tool selection uses application-side message matching, not
   provider-native custom tool calling.
3. Refund records are process-local rather than persistent.
4. The terminal program has no authenticated admin approval flow.
5. Per-run token limits and reliable per-session cost limits are not enforced;
   real provider pricing is not calculated.
6. Structured application logging is not implemented.

These are documented explicitly so the repository does not overstate its
current behavior. They should be addressed before claiming the PDF's full
success criteria are met or deploying the application.

## GitHub Submission

The project repository is:

<https://github.com/MadhukarJeedi/ai-customer-support-agent>

Before pushing future changes, verify that `.env`, `.venv`, database files, and
logs are not staged:

```powershell
git status --short
git diff --cached --name-only
```

Then commit and push:

```powershell
git add README.md
git commit -m "Document project and Module 3 requirements"
git push origin main
```
