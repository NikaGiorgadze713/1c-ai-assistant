from onec.client import OneCClient
from tools.turnover import get_account_turnover

client = OneCClient()

for c in client.get("Catalog_Контрагенты"):
    print(c["Description"])

print(client.get_account_key("6110"))
print(client.get_contragent_key("Alpha LLC"))

print(get_account_turnover(client, "6110", "2026-09-01T00:00:00", "2026-09-30T23:59:59"))
print(get_account_turnover(client, "1410", "2026-09-01T00:00:00", "2026-09-30T23:59:59"))