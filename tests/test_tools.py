from onec.client import OneCClient
from tools.turnover import get_account_turnover
from tools.debt import get_contragent_debt
from tools.balance import get_account_balance
from tools.search import find_contragent
from tools.movements import get_account_movements
from tools.query import query_odata
client = OneCClient()

SEP_REVENUE = "AccountCr_Key eq guid'1a2a73ed-562b-0f79-c374-59eef50bea63' and Period ge datetime'2026-09-01T00:00:00' and Period le datetime'2026-09-30T23:59:59'"


def test_turnover_6110_september():
    assert get_account_turnover(client, "6110", "2026-09-01T00:00:00",
                                "2026-09-30T23:59:59") == {"debit": 0, "credit": 54216.34}


def test_turnover_1410_september():
    assert get_account_turnover(client, "1410", "2026-09-01T00:00:00",
                                "2026-09-30T23:59:59") == {"debit": 54216.34, "credit": 19267.83}


def test_turnover_unknown_account():
    assert get_account_turnover(
        client, "9999", "2026-09-01T00:00:00", "2026-09-30T23:59:59") == None


def test_debt_alpha():
    assert get_contragent_debt(client, "Alpha LLC") == 41482.48


def test_debt_unknown():
    assert get_contragent_debt(client, "None LLc") == None


def test_balance_1410_september():
    assert get_account_balance(
        client, "1410", "2026-09-30T23:59:59") == 90022.24


def test_get_account_balance():
    assert get_account_balance(
        client, "1410", "2026-07-31T23:59:59") == 35344.29


def test_balance_1210_september():
    assert get_account_balance(
        client, "1210", "2026-09-30T23:59:59") == 16191.07


def test_balance_unknown():
    assert get_account_balance(client, "9999", "2026-09-30T23:59:59") == None


def test_movements_count():
    result = get_account_movements(
        client, "1410", "2026-09-01T00:00:00", "2026-09-30T23:59:59")
    assert len(result) == 17


def test_movements_first_row():
    result = get_account_movements(
        client, "1410", "2026-09-01T00:00:00", "2026-09-30T23:59:59")
    assert result[0] == {"date": "2026-09-02T10:00:00", "side": "debit",
                         "amount": 7561.97, "contragent": "Alpha LLC", "other_account": "6110"}


def test_movements_unknown():
    assert get_account_movements(
        client, "9999", "2026-09-01T00:00:00", "2026-09-30T23:59:59") is None


def test_find_contragent_by_name():
    result = find_contragent(client, "alpha")
    assert result == [{"name": "Alpha LLC", "inn": "404111111"}]


def test_find_contragent_many():
    result = find_contragent(client, "llc")
    assert len(result) == 2


def test_query_odata():
    r = query_odata(client, "Catalog_Организации")
    assert r == {"error": "Table 'Catalog_Организации' is not allowed"}


def test_query_revenue_rows():
    r = query_odata(client, "AccountingRegister_Хозрасчетный_RecordType", SEP_REVENUE, "Сумма")
    assert r["rows_matched"] == 10


def test_query_revenue_sum():
    r = query_odata(client, "AccountingRegister_Хозрасчетный_RecordType", SEP_REVENUE, "Сумма")
    assert r["sum"] == 54216.34


def test_find_contragent_by_inn():
    result = find_contragent(client, "404111111")
    assert result[0]["name"] == "Alpha LLC"

def test_find_contragent_not_found():
    result = find_contragent(client, "xyz")
    assert result == []