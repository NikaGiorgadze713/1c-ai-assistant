from onec.client import OneCClient
from tools.debt import get_contragent_debt
from tools.balance import get_account_balance
from tools.movements import get_account_movements
from tools.query import query_odata
from tools.search import find_contragent
from tools.turnover import get_account_turnover
import anthropic 
from dotenv import load_dotenv

load_dotenv()


client = OneCClient()


TOOLS = [
    {
        "name": "contragent_debt",
        "description": "How much a contragent owes, all time (debit minus credit on one account). Returns None if the contragent does not exist.",
        "input_schema": {"type": "object", "required": ["name"], "properties": {
            "name": {"type": "string", "description": "The EXACT contragent name, e.g. 'Alpha LLC'. If unsure, call search_contragent first."},
            "code": {"type": "string", "description": "Account code. Default '1410' = what a customer owes us. Use '3110' for suppliers: a negative result means WE owe THEM that amount."},
        }},
    },




    {
        "name": "account_balance",
        "description": "Balance of a whole account (debit minus credit) on a date, all contragents together. For 3110 and 6110 the result is negative; explain it in plain words. Returns None if the account does not exist.",
        "input_schema": {"type": "object", "required": ["code", "date"], "properties": {
            "code": {"type": "string", "description": "Account code, e.g. '1410' (customers owe us), '1210' (bank), '3110' (we owe suppliers)."},
            "date": {"type": "string", "description": "End of the day, format '2026-09-30T23:59:59'."},
        }},
    },


    
    {
        "name": "account_movements",
        "description": "List of all entries on an account in a period, sorted by date. Use when the user wants to SEE the movements/entries/transactions, not just a total. Each row has: date, side ('debit' or 'credit'), amount, contragent, other_account. Returns None if the account does not exist.",
        "input_schema": {"type": "object", "required": ["code", "date_from", "date_to"], "properties": {
            "code":      {"type": "string", "description": "account code, e.g. '1410' (customers), '1210' (bank), '6110' (revenue)."},
            "date_from": {"type": "string", "description": "Start of the period, format '2026-09-01T00:00:00'."},
            "date_to":   {"type": "string", "description": "end, format '2026-09-30T23:59:59'"},
        }},
    },



    {
        "name": "query_1c",
        "description": "General read-only query to 1C. Use ONLY when no other tool fits the question. The result is NOT verified: always tell the user 'not from a verified report, please check'. Returns {rows_matched, sample (up to 10 rows), verified: false, sum} or {error}. If the error says too much data, ask the user to narrow the question.",
        "input_schema": {"type": "object", "required": ["entity"], "properties": {
            "entity":    {"type": "string", "description": "One of: 'Catalog_Контрагенты' (contragents: Ref_Key, Description, ИНН), 'ChartOfAccounts_Хозрасчетный' (accounts: Ref_Key, Code, Description), 'AccountingRegister_Хозрасчетный_RecordType' (entries: Period, AccountDr_Key, AccountCr_Key, Сумма, Содержание, ExtDimensionDr1, ExtDimensionCr1)."},
            "filter":    {"type": "string", "description": "OData filter, e.g. AccountDr_Key eq guid'...' and Period ge datetime'2026-08-01T00:00:00'. Operators: eq ne gt ge lt le, joined with 'and'. Keys are GUIDs: get them first, e.g. entity 'ChartOfAccounts_Хозрасчетный' with filter Code eq '3110', or 'Catalog_Контрагенты' with filter Description eq 'Omega Supply', and read Ref_Key from the sample. In entries, ExtDimensionDr1 / ExtDimensionCr1 hold the contragent key of the debit / credit side."},
            "sum_field": {"type": "string", "description": "Field to add up, usually 'Сумма'. Use it when the user asks for a total ('how much'). Leave it out when only rows are needed."},
        }},
    },


    {
        "name": "search_contragent",
        "description": "Find contragents by part of the name or by tax ID (INN). Case does not matter. Returns a list of {name, inn}, or an empty list if nothing matches. Use it before other tools when you are not sure of the exact name.",
        "input_schema": {"type": "object", "required": ["text"], "properties": {
            "text": {"type": "string", "description": "Part of the name, e.g. 'alpha', or a tax ID, e.g. '404111111'."},
        }},
    },

    {
        "name": "account_turnover",
        "description": "Total debit and credit on an account in a period. Returns {debit, credit}. Use for questions like 'revenue in September' (credit of 6110) or 'how much came into the bank' (debit of 1210). Returns None if the account does not exist.",
        "input_schema": {"type": "object", "required": ["code", "date_from", "date_to"], "properties": {
            "code":      {"type": "string", "description": "Account code, e.g. '6110' (revenue), '1410' (customers), '1210' (bank)."},
            "date_from": {"type": "string", "description": "Start of the period, format '2026-09-01T00:00:00'."},
            "date_to":   {"type": "string", "description": "End of the period, format '2026-09-30T23:59:59'."},
        }},
    },

    
]








TOOL_FUNCTIONS = {"contragent_debt": get_contragent_debt,
                  "account_balance": get_account_balance,
                  "account_movements": get_account_movements,
                  "query_1c": query_odata,
                  "search_contragent": find_contragent,
                  "account_turnover": get_account_turnover}


def run_tool(name, tool_input):
    func = TOOL_FUNCTIONS[name]
    return func(client, **tool_input)
    

    



def ask(question):
    ai = anthropic.Anthropic()
    messages = [{"role": "user", "content": question}]

    while True:
        response = ai.messages.create(model="claude-sonnet-5-5",
                                      max_tokens=1024,
                                      tools=TOOLS,
                                      messages=messages,
                                    )

        if response.stop_reason != "tool_use":
            return response.content[0].text

        results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": str(result)})

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": results})