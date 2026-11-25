REGISTER = "AccountingRegister_Хозрасчетный_RecordType"


def get_account_movements(client, code, date_from, date_to):
    account_key = client.get_account_key(code)
    if account_key is None:
        return None
    
    moovments = []

    debit  = client.get(REGISTER, {"$filter": f"AccountDr_Key eq guid'{account_key}' and Period ge datetime'{date_from}' and  Period le datetime'{date_to}'"})
    credit = client.get(REGISTER, {"$filter": f"AccountCr_Key eq guid'{account_key}' and Period ge datetime'{date_from}' and  Period le datetime'{date_to}'"})

    for entry in debit:
        
        row = {"date": entry["Period"], "side": "debit", "amount": entry["Сумма"], "contragent": client.get_contragent_name(entry["ExtDimensionDr1"]), "other_account": client.get_account_code(entry["AccountCr_Key"])}

        
        moovments.append(row)


    for entry in credit:
        row = {"date": entry["Period"], "side": "credit", "amount": entry["Сумма"], "contragent": client.get_contragent_name(entry["ExtDimensionCr1"]), "other_account": client.get_account_code(entry["AccountDr_Key"])}
        
        moovments.append(row)

    moovments.sort(key=lambda row: row["date"])

    return moovments



    
