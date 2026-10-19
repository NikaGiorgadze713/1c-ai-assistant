REGISTER = "AccountingRegister_Хозрасчетный_RecordType"


def get_account_turnover(client, code, date_from, date_to):
    account_key = client.get_account_key(code)
    if account_key is None:
        return None

    period = f"Period ge datetime'{date_from}' and Period le datetime'{date_to}'"

    debit_entries = client.get(REGISTER, {"$filter": f"AccountDr_Key eq guid'{account_key}' and {period}"})
    credit_entries = client.get(REGISTER, {"$filter": f"AccountCr_Key eq guid'{account_key}' and {period}"})

    debit = sum(e["Сумма"] for e in debit_entries)
    credit = sum(e["Сумма"] for e in credit_entries)

    return {"debit": round(debit, 2), "credit": round(credit, 2)}