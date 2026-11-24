from onec.client import OneCClient


client = OneCClient()


def test_account_code():
    assert client.get_account_code("1a2a73ed-562b-0f79-c374-59eef50bea63") == "6110"

def test_contragent_name():
    assert client.get_contragent_name("23b8c1e9-3924-56de-3eb1-3b9046685257") == "Alpha LLC"

def test_contragent_name_unknown():
    assert client.get_contragent_name("00000000-0000-0000-0000-000000000000") == None

def test_account_key():
    assert client.get_account_key("6110") == "1a2a73ed-562b-0f79-c374-59eef50bea63"

def test_get_all_count():
    assert len(client.get_all("AccountingRegister_Хозрасчетный_RecordType", page_size=10)) == 78

