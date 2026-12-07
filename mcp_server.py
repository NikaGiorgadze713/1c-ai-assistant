from mcp.server.mcpserver import MCPServer
from onec.client import OneCClient
from tools.debt import get_contragent_debt
from tools.balance import get_account_balance
from tools.turnover import get_account_turnover
from tools.movements import get_account_movements
from tools.search import find_contragent
from tools.query import query_odata
from mcp.server.mcpserver.exceptions import ToolError


def run(func, *args):
    try:
        return func(client, *args)
    except Exception as e:
        raise ToolError(str(e)) from None


mcp = MCPServer(
    "1c-assistant",
    instructions=(
        "You answer accounting questions using data from 1C through these tools. "
        "Never calculate numbers yourself: no adding, subtracting or totals of your own. "
        "Only report numbers that a tool returned, and copy them exactly. "
        "If a total is needed that no tool gives, use query_1c with sum_field. "
        "Prefer the specific tools. Use query_1c only when no other tool fits, "
        "and then say the result is not from a verified report. "
        "If a tool returns an error, explain it to the user in simple words. "
        "Write for an accountant, not a developer: never mention tools, functions, filters, GUIDs or code. "
        "If totals would help the answer, get them from a tool and show them, without asking first. "
        "Never invent data."
    ),
)

client = OneCClient()


@mcp.tool()
def search_contragent(text: str) -> list:
    """Find contragents (customers and suppliers) by part of the name or by tax ID (INN).
    Use this FIRST when the user mentions a company, to get its exact name.
    Other tools need the exact name, e.g. "Alpha LLC", not "alpha".
    text: part of the name (any case) or the tax ID, e.g. "alpha" or "404111111".
    Returns a list of {name, inn}. Empty list = nothing found, ask the user.
    If several match, ask the user which one they mean."""
    return run(find_contragent,  text)


@mcp.tool()
def contragent_debt(name: str, code: str = "1410") -> float | None:
    """How much a contragent owes, all time (debit minus credit on one account).
    name: the EXACT contragent name. If unsure, call search_contragent first.
    code: account code. Default "1410" = what a customer owes us.
    Use "3110" for suppliers: a negative result means WE owe THEM that amount.
    Returns None if the contragent does not exist."""
    return run(get_contragent_debt, name, code)


@mcp.tool()
def account_balance(code: str, date: str) -> float | None:
    """Balance of a whole account (debit minus credit) on a date, all contragents together.
    code: account code, e.g. "1410" (customers owe us), "1210" (bank), "3110" (we owe suppliers).
    date: end of the day, format "2026-09-30T23:59:59".
    For liability and revenue accounts (3110, 6110) the result is negative; explain it in plain words.
    Returns None if the account does not exist."""
    return run(get_account_balance,  code, date)


@mcp.tool()
def account_turnover(code: str, date_from: str, date_to: str) -> dict | None:
    """Total debit and total credit on an account in a period.
    Use for "how much" questions about a period, e.g. "revenue in September" = credit of 6110.
    code: account code, e.g. "6110" (revenue), "1410" (customers), "1210" (bank).
    date_from: start, format "2026-09-01T00:00:00". date_to: end, format "2026-09-30T23:59:59".
    Returns {"debit": number, "credit": number}, or None if the account does not exist."""
    return run(get_account_turnover,  code, date_from, date_to)


@mcp.tool()
def account_movements(code: str, date_from: str, date_to: str) -> list | None:
    """List of all entries on an account in a period, sorted by date.
    Use when the user wants to SEE the movements/entries/transactions, not just a total.
    code: account code, e.g. "1410" (customers), "1210" (bank), "6110" (revenue).
    date_from: start, format "2026-09-01T00:00:00". date_to: end, format "2026-09-30T23:59:59".
    Each row has: date, side ("debit" or "credit"), amount, contragent, other_account.
    Returns None if the account does not exist."""
    return run(get_account_movements,  code, date_from, date_to)


@mcp.tool()
def query_1c(entity: str, filter: str | None = None, sum_field: str | None = None) -> dict:
    """General read-only query to 1C. Use ONLY when no other tool fits the question.
    The result is NOT verified: always tell the user "not from a verified report, please check".
    entity: one of
      "Catalog_Контрагенты" (contragents: Ref_Key, Description, ИНН),
      "ChartOfAccounts_Хозрасчетный" (accounts: Ref_Key, Code, Description),
      "AccountingRegister_Хозрасчетный_RecordType" (entries: Period, AccountDr_Key, AccountCr_Key,
       Сумма, Содержание, ExtDimensionDr1, ExtDimensionCr1).
    filter: OData filter, e.g. "AccountDr_Key eq guid'...' and Period ge datetime'2026-08-01T00:00:00'".
      Operators: eq ne gt ge lt le, joined with "and". Values: guid'...', datetime'...', 'text'.
      Keys are GUIDs: get them first, e.g. entity "ChartOfAccounts_Хозрасчетный" with filter
      "Code eq '3110'", or "Catalog_Контрагенты" with filter "Description eq 'Omega Supply'",
      and read Ref_Key from the sample.
      In entries, ExtDimensionDr1 / ExtDimensionCr1 hold the contragent key of the debit / credit side.
    sum_field: field to add up, usually "Сумма".
    Returns {rows_matched, sample (up to 10 rows), verified: false, sum}
    or {"error": ...}. If the error says too much data, ask the user to narrow the question."""
    return run(query_odata,  entity, filter, sum_field)


if __name__ == "__main__":
    mcp.run()
