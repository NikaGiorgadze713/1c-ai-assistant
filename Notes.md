## 2026-11-23
- Built: automatic tests, functions for getting account code and contragent name by GUID, with caching for both
- Learned: how to cache with a dictionary and write automatic tests in Python
- Remember: start the server first (uvicorn in terminal 1), run tests with `python -m pytest`, use 127.0.0.1 not localhost
- Next: Phase 3, counterparty debt ("how much does Alpha owe us?")


## 2026-11-24
- Built: get_contragent_debt (how much a customer owes) and get_account_balance (balance of any account on a date), reusing the GUID helpers; tests now 14
- Learned: 1410 = what customers owe us; debit = goes up, credit = goes down; debt = Dr 1410 (ExtDimensionDr1) - Cr 1410 (ExtDimensionCr1); for 3110 the result is negative because we owe them
- Remember: every test needs a unique name and an assert; 0 means "exists, nothing there", None means "doesn't exist"; client is an object made from the OneCClient class and is passed into every tool
- Next: Task 3.4, account movements (list of entries on an account in a period)



## 2026-11-25
- Built: get_account_movements (list of entries on an account in a period, sorted by date) and find_contragent (search by name or tax ID); tests now 21
- Learned: a new dict for every row in a loop; sort once after all rows are added, with sort(key=lambda row: row["date"]); constants like REGISTER go at the top in CAPITALS
- Remember: `==` needs the same type on both sides (list = list, number = number, text = text); if you type a name from another file, you need an import, otherwise NameError

## 2026-11-26
- Built: /$count endpoint in the fake 1C (returns how many rows match, as plain text)
- Learned: ENTITIES (capitals) = all tables of the fake 1C, a dict of drawers; entity (small) = the one table name someone asked for
- Remember: the filter runs on the 1C server, not in Python; Python only sends the filter text

## 2026-11-27
- Built: client.count(entity, filter=None) in OneCClient, turns the text answer into an int
- Learned: params is a dict that requests turns into the "?..." part of the address; filter=None makes a parameter optional
- Remember: the AI never adds numbers and never carries big data; Python counts, the app shows big tables, the AI gets a short summary

## 2026-11-28
- Built: query_odata fallback tool (whitelist, count + LIMIT, get_all + sum, 10 sample rows, verified False); tools/common.py with sum_amount helper used by turnover, balance and debt; debt now works for any account (code="1410" default). Tests now 24. PHASE 3 DONE
- Learned: specific tools = tested, AI gives simple values; fallback = AI writes the filter, Python still sums; clean up repeated code only after tests exist
- Remember: field names are case-sensitive, a wrong one (Accountcr_Key) gives a wrong number with NO error; use `pytest -v` to see which tests run
- Filter pattern: field  operator  value, joined with "and" (eq ne gt ge lt le; guid'...', datetime'...', '...')
- Next: Phase 4, connect the AI (MCP) so Claude uses the tools