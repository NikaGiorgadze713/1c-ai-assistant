from tools.common import sum_amount


def get_account_balance(client, code, date):
    account_key  =  client.get_account_key(code)
    if account_key == None:
        return None
    
   

  
    debit  = sum_amount(client, f"AccountDr_Key eq guid'{ account_key}' and Period le datetime'{date}'")
    credit = sum_amount(client, f"AccountCr_Key eq guid'{ account_key}' and Period le datetime'{date}'")

    
    return round(debit - credit, 2)