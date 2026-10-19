import os

import requests
from dotenv import load_dotenv

load_dotenv()


class OneCClient:
    def __init__(self):
        self.base = os.environ["ONEC_URL"]
        self.auth = (os.environ["ONEC_USER"], os.environ["ONEC_PASSWORD"])

    def get(self, entity, params=None):
        r = requests.get(f"{self.base}/{entity}", params=params, auth=self.auth, timeout=20)
        r.raise_for_status()
        return r.json()["value"]

    def get_account_key(self, code):
        accounts = self.get("ChartOfAccounts_Хозрасчетный", {"$filter": f"Code eq '{code}'"})
        if not accounts:
            return None
        return accounts[0]["Ref_Key"]

    def get_contragent_key(self, name):
        contragents = self.get("Catalog_Контрагенты", {"$filter": f"Description eq '{name}'"})
        if not contragents:
            return None
        return contragents[0]["Ref_Key"]