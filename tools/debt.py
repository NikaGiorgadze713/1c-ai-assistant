from tools.common import sum_amount


def get_contragent_debt(client, name, code="1410"):
    customer_key = client.get_contragent_key(name)
    if customer_key is None:
        return None
    
    account_key = client.get_account_key(code)

   

    debit  = sum_amount(client, f"AccountDr_Key eq guid'{account_key}' and ExtDimensionDr1 eq guid'{customer_key}'")
    
    credit = sum_amount(client, f"AccountCr_Key eq guid'{account_key}' and ExtDimensionCr1 eq guid'{customer_key}'")
    
    
    return round(debit - credit, 2)




