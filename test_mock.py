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