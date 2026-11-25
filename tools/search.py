


def find_contragent(client, text):
    found_contragents = []

    contragents = client.get_all("Catalog_Контрагенты")
    
    for contragent in contragents:
        row = {"name": contragent["Description"], "inn": contragent["ИНН"]}

        if text.lower() in row["name"].lower() or row["inn"] in text:
            found_contragents.append(row)
    return found_contragents

