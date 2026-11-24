REGISTER = "AccountingRegister_Хозрасчетный_RecordType"


def get_contragent_debt(client, name):
    customer_key = client.get_contragent_key(name)
    if customer_key is None:
        return None
    
    account_key  =  client.get_account_key("1410")

    debit_sum  = 0
    credit_sum = 0

    debit  = client.get("AccountingRegister_Хозрасчетный_RecordType", {"$filter": f"AccountDr_Key eq guid'{account_key}' and ExtDimensionDr1 eq guid'{customer_key}'"})
    credit = client.get("AccountingRegister_Хозрасчетный_RecordType", {"$filter": f"AccountCr_Key eq guid'{account_key}' and ExtDimensionCr1 eq guid'{customer_key}'"})
    
    for i in debit:
        debit_sum  += i["Сумма"]
    for i in credit:
        credit_sum += i["Сумма"]
    return round(debit_sum - credit_sum, 2)




