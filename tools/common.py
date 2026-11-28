REGISTER = "AccountingRegister_Хозрасчетный_RecordType"


def sum_amount(client, filter):
    rows = client.get_all(REGISTER, {"$filter": filter})
    total = 0
    for row in rows:
        total += row["Сумма"]
    return round(total, 2)