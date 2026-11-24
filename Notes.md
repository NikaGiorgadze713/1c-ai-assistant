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