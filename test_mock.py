from onec.client import OneCClient
from tools.turnover import get_account_turnover

client = OneCClient()

for c in client.get("Catalog_Контрагенты"):
    print(c["Description"])

print(client.get_account_code("1a2a73ed-562b-0f79-c374-59eef50bea63"))
print(client.get_account_code("1a2a73ed-562b-0f79-c374-59eef50bea63"))