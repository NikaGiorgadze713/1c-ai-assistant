# 1C AI Assistant

An AI chat that answers accountants' questions with real numbers from a 1C base,
using the standard 1C OData interface. The AI understands the question and picks
the right function; the numbers are always calculated by 1C or Python, never by the AI.

Status: early development.

## Project structure

- `mock_1c/server.py`: a fake 1C OData server with test data (no real 1C needed)
- `test_mock.py`: reads data from the server and calculates September revenue

## How to run

1. Create the environment and install packages:
```
   python -m venv venv
   venv\Scripts\activate
   pip install requests fastapi uvicorn
```

2. Terminal 1: start the fake 1C server:
```
   uvicorn mock_1c.server:app --port 8181 --reload
```

3. Terminal 2: run the test:
```
   python test_mock.py
```

Expected result: 6 counterparty names and `September revenue: 54216.34 from 10 entries`.

Login for the fake server: `admin` / `admin`.