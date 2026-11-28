ALLOWED = [
    "Catalog_Контрагенты",
    "ChartOfAccounts_Хозрасчетный",
    "AccountingRegister_Хозрасчетный_RecordType",
]
LIMIT = 50000


def query_odata(client, entity, filter=None):
    # check 1: is this table allowed?
    if entity not in ALLOWED:
        return {"error": f"Table '{entity}' is not allowed"}

    # check 2: how many rows match?
    rows_matched = client.count(entity, filter)

    # check 3: too many?
    if rows_matched > LIMIT:
        return {"error": "Too much data. Please narrow the question (period, account or contragent)."}

    return {"rows_matched": rows_matched}