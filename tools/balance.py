REGISTER = "AccountingRegister_Хозрасчетный_RecordType"


def get_account_balance(client, code, date):
    account_key  =  client.get_account_key(code)
    if account_key == None:
        return None
    
    debit_sum  = 0
    credit_sum = 0

    debit  = client.get("AccountingRegister_Хозрасчетный_RecordType", {"$filter": f"AccountDr_Key eq guid'{ account_key}' and Period le datetime'{date}'"})
    credit = client.get("AccountingRegister_Хозрасчетный_RecordType", {"$filter": f"AccountCr_Key eq guid'{ account_key}' and Period le datetime'{date}'"})

    for i in debit:
        debit_sum += i["Сумма"]
    for i in credit:
        credit_sum += i["Сумма"]
    return round(debit_sum - credit_sum, 2)