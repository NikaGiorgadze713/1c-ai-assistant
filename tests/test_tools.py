from onec.client import OneCClient
from tools.turnover import get_account_turnover

client = OneCClient()

def test_turnover_6110_september():
    assert get_account_turnover(client, "6110", "2026-09-01T00:00:00", "2026-09-30T23:59:59") == {"debit": 0, "credit": 54216.34}

def test_turnover_1410_september():
    assert get_account_turnover(client, "1410", "2026-09-01T00:00:00", "2026-09-30T23:59:59") == {"debit": 54216.34, "credit": 19267.83}

def test_turnover_unknown_account():
    assert get_account_turnover(client, "9999", "2026-09-01T00:00:00", "2026-09-30T23:59:59") == None


