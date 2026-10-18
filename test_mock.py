import requests

BASE = "http://localhost:8181/TestBase/odata/standard.odata"
AUTH = ("admin", "admin")


def get(entity, params=None):
    r = requests.get(f"{BASE}/{entity}", params=params, auth=AUTH, timeout=20)
    r.raise_for_status()
    return r.json()["value"]


contragents = get("Catalog_Контрагенты")
for c in contragents:
    print(c["Description"])



accounts = get("ChartOfAccounts_Хозрасчетный", {"$filter": "Code eq '6110'"})
revenue_key = accounts[0]["Ref_Key"]

entries = get("AccountingRegister_Хозрасчетный_RecordType", {
    "$filter": f"AccountCr_Key eq guid'{revenue_key}' "
               f"and Period ge datetime'2026-09-01T00:00:00' "
               f"and Period le datetime'2026-09-30T23:59:59'"
})

total = sum(e["Сумма"] for e in entries)
print("September revenue:", round(total, 2), "from", len(entries), "entries")



def get_account_key(code):
    # 1. use get() to ask for ChartOfAccounts_Хозрасчетный,
    accounts = get("ChartOfAccounts_Хозрасчетный",{"$filter": f"Code eq '{code}'"})
    #    with a $filter for this code
    # 2. if nothing came back, return None
    if not accounts:
        return None
    # 3. otherwise return the Ref_Key of the first row
    return accounts[0]["Ref_Key"] 



def get_contragent_key(name):
    # 1. ask for Catalog_Контрагенты, filtered by Description
    contragents = get("Catalog_Контрагенты",{"$filter": f"Description  eq '{name}'"})
    # 2. if nothing came back, return None
    if not contragents:
        return None
    # 3. otherwise return the Ref_Key of the first row
    return contragents[0]["Ref_Key"]




def get_account_turnover(code, date_from, date_to):
    # 1. Get the account GUID
    account_key = get_account_key(code)
    if account_key is None:
        return None

    # 2. Get debit entries and calculate debit turnover
    entriesDb = get("AccountingRegister_Хозрасчетный_RecordType", {"$filter": f"AccountDr_Key eq guid'{account_key}' and Period ge datetime'{date_from}' and Period le datetime'{date_to}'"})

    sum_Db = 0
    for row in entriesDb:
        sum_Db += row["Сумма"]

    sum_of_debit = sum_Db

    # 3. Get credit entries and calculate credit turnover
    entriesCr = get("AccountingRegister_Хозрасчетный_RecordType", {"$filter": f"AccountCr_Key eq guid'{account_key}' and Period ge datetime'{date_from}' and Period le datetime'{date_to}'"})

    sum_Cr = 0
    for row in entriesCr:
        sum_Cr += row["Сумма"]

    sum_of_credit = sum_Cr

    # 4. Return both totals
    return {"debit": round(sum_of_debit, 2), "credit": round(sum_of_credit, 2)}


print(get_account_turnover("6110", "2026-09-01T00:00:00", "2026-09-30T23:59:59"))
    
   