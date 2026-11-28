
from tools.common import sum_amount


def get_account_turnover(client, code, date_from, date_to):
    account_key = client.get_account_key(code)
    if account_key is None:
        return None

    period = f"Period ge datetime'{date_from}' and Period le datetime'{date_to}'"

    

    debit  = sum_amount(client, f"AccountDr_Key eq guid'{account_key}' and {period}")
    credit = sum_amount(client, f"AccountCr_Key eq guid'{account_key}' and {period}")

   

    return {"debit": round(debit, 2), "credit": round(credit, 2)}