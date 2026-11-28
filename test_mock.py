from onec.client import OneCClient
from tools.turnover import get_account_turnover
from tools.movements import get_account_movements

client = OneCClient()

for c in client.get("Catalog_Контрагенты"):
    print(c["Description"])

print(client.get_account_code("1a2a73ed-562b-0f79-c374-59eef50bea63"))
print(client.get_account_code("1a2a73ed-562b-0f79-c374-59eef50bea63"))

rows = get_account_movements(client, "1410", "2026-09-01T00:00:00", "2026-09-30T23:59:59")
print(len(rows))
for r in rows[:4]:
    print(r)

from tools.search import find_contragent
print(find_contragent(client, "alpha"))
print(find_contragent(client, "llc"))
print(find_contragent(client, "404111111"))
print(find_contragent(client, "xyz"))
print(client.count("Catalog_Контрагенты"))
print(client.count("Catalog_Контрагенты", "Description eq 'Alpha LLC'"))

from tools.query import query_odata

print(query_odata(client, "Catalog_Организации"))

r = query_odata(client, "AccountingRegister_Хозрасчетный_RecordType", "AccountCr_Key eq guid'1a2a73ed-562b-0f79-c374-59eef50bea63' and Period ge datetime'2026-09-01T00:00:00' and Period le datetime'2026-09-30T23:59:59'","Сумма")
print(r["rows_matched"], r["sum"], len(r["sample"]), r["verified"])

from tools.debt import get_contragent_debt
print(get_contragent_debt(client, "Omega Supply", "3110"))