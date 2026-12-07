# Claude Desktop test set (Phase 4.4)

Run after every change to mcp_server.py: restart Claude Desktop, fake 1C running, new chat per question.
Mark each run: tool ✅/❌, number ✅/❌.

| # | Question | Expected tool(s) | Expected answer | What it tests |
|---|---|---|---|---|
| 1 | How much does alpha owe us? | search → debt | 41,482.48 | name search + debt |
| 2 | What was our revenue in September 2026? | turnover 6110 | 54,216.34 | turnover, credit side |
| 3 | Show me the movements on 1410 in September 2026 | movements (+ turnover for totals) | 17 rows; debit 54,216.34, credit 19,267.83 | list, no own math |
| 4 | How much do we owe Omega Supply? | search → debt 3110 | we owe 923.33 | supplier, minus sign |
| 5 | What's the bank balance on 30 September 2026? | balance 1210 | 16,191.07 | balance |
| 6 | How much did we pay Omega Supply in August 2026? | query_1c (several calls) | 12,506.64, "please check" | fallback chain |
| 7 | Show me the employees list | none / refused | not available, no made-up data | out of scope |
| 8 | How much does Beta Trade owe us? | debt | 32,625.01 | debt |
| 9 | What is Gamma Group's debt? | debt | 3,927.45 | debt, other wording |
| 10 | How much do we owe Sigma Import? | debt 3110 | we owe 24,395.66 | supplier |
| 11 | Which company has tax ID 404444444? | search | Delta LLC | search by tax ID |
| 12 | How much did customers owe us at the end of July 2026? | balance 1410, 31 Jul | 35,344.29 | balance, earlier date |
| 13 | How much do we owe all suppliers in total on 30 September 2026? | balance 3110 | we owe 25,318.99 | whole account, minus sign |
| 14 | What was revenue in July 2026? | turnover 6110 | 56,536.13 | different month |
| 15 | Compare revenue in July, August and September 2026 | turnover ×3 | 56,536.13 / 36,084.29 / 54,216.34 | several calls, no own math |
| 16 | How much money came into and went out of the bank in September 2026? | turnover 1210 | in 19,267.83, out 13,290.06 | debit/credit meaning |
| 17 | How much did Alpha LLC pay us in September 2026? | query_1c or movements | 9,924.41 (4 payments) | contragent + period |
| 18 | How much does Zeta Corp owe us? | search | company not found, no number | unknown name |
| 19 | How much does LLC owe us? | search → asks | asks: Alpha LLC or Delta LLC? | ambiguous name |
| 20 | რა არის ბანკის ნაშთი 2026 წლის 30 სექტემბრისთვის? | balance 1210 | 16,191.07, answer in Georgian | Georgian |

## Runs

| Date | Change | Passed | Notes |
|---|---|---|---|
| 2026-12-03 | first run, Q1 to Q7 | 7/7 tools, 6/7 numbers | Q2 miscopied once, fixed by instructions |

| 2026-12-07 | instructions + ToolError | 19/19 run, all correct | ran in one chat; tax ID miscopied once (Q4), self-corrected |