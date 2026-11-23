from onec.client import OneCClient
from tools.turnover import get_account_turnover

client = OneCClient()

for c in client.get("Catalog_Контрагенты"):
    print(c["Description"])

print(client.get_account_key("6110"))
print(client.get_contragent_key("Alpha LLC"))

print(get_account_turnover(client, "6110", "2026-09-01T00:00:00", "2026-09-30T23:59:59"))
print(get_account_turnover(client, "1410", "2026-09-01T00:00:00", "2026-09-30T23:59:59"))



all_entries = client.get_all("AccountingRegister_Хозрасчетный_RecordType", page_size=10)
print("Entries with paging:", len(all_entries))
print("Entries without paging:", len(client.get("AccountingRegister_Хозрасчетный_RecordType")))


print(client.get_contragent_name("23b8c1e9-3924-56de-3eb1-3b9046685257"))
print(client.get_contragent_name("00000000-0000-0000-0000-000000000000"))