# 1C AI Assistant

An AI assistant that answers accountants' questions ("How much does Alpha LLC owe us?", "What was revenue in September?") with real numbers from a 1C:Enterprise 8.3 base, through the standard 1C OData interface. Read-only: it never changes data in 1C.

The AI only understands the question and picks a tool. All numbers are calculated in Python from 1C data, and the AI is instructed to report them exactly and never calculate on its own.

<img width="580" height="579" alt="image" src="https://github.com/user-attachments/assets/fb65ed89-55a8-481f-8e85-c8263b543f9a" />


The fallback tool answered this one, so the assistant marks the result as unverified and asks the user to check it.


## Tech stack

Python 3.13, FastAPI, requests, 1C OData, MCP (Model Context Protocol), Claude API (tool use), pytest

## How it works

Question → Claude (tool use) → Python tools → 1C OData → answer

- **6 tools:** contragent search, debt, account balance, turnover, movements, and a fallback `query_1c` tool
- **Fallback safety:** `query_1c` only allows whitelisted entities, counts rows before reading (limit 50,000), and marks its answers as "not verified, please check"
- **Two ways to use it:** an MCP server for Claude Desktop (`mcp_server.py`) and a Claude API agent loop (`app/agent.py`)
- **Fake 1C server** (`mock_1c/`) with fixed test data, so it runs without a real 1C base

## Testing

- 24 pytest tests for the OData client and the tools, checked against numbers calculated by hand
- `tests/questions.md`: 20 real accountant questions with the expected tool and exact answer, including unknown names, ambiguous names and questions in Georgian

## What went wrong and what I learned

- A wrong field name in an OData filter returns a wrong number with no error, so every tool has tests with known answers
- The AI sometimes added numbers itself, so tools return finished totals and the AI is instructed to only report them
- Debit/credit signs: for supplier accounts the result is negative because we owe them, and the AI explains this in plain words
- On Windows, `localhost` first tried IPv6, so each request took 29 seconds; switching to `127.0.0.1` brought it down to 0.5 seconds
- Errors from tools reached Claude only as "Error executing tool", so they are now caught and passed on as clear messages

## Run it

    pip install -r requirements.txt
    uvicorn mock_1c.server:app --port 8181      # terminal 1: fake 1C
    python -m pytest -v                          # terminal 2: tests

Create a `.env` file:

    ONEC_URL=http://127.0.0.1:8181/TestBase/odata/standard.odata
    ONEC_USER=admin
    ONEC_PASSWORD=admin
    ANTHROPIC_API_KEY=your-key   # only needed for app/agent.py

### Use it in Claude Desktop

Add `mcp_server.py` to `claude_desktop_config.json` under `mcpServers` (command: your venv's `python.exe`, args: the full path to `mcp_server.py`), restart Claude Desktop, and ask a question.

## Status and roadmap

- [x] OData client, 6 tools, tests
- [x] MCP server, tested in Claude Desktop in English and Georgian
- [ ] Claude API agent loop (written, testing in progress; adding a step limit so it can't call tools forever)
- [ ] Remote MCP server (HTTP) so it works as a connector in Claude
- [ ] Live operational tools: stock, orders, sales by product
- [ ] Testing on a real 1C base
