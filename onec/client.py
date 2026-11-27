import os

import requests
from dotenv import load_dotenv

load_dotenv()


class OneCClient:
    def __init__(self):
        self.base = os.environ["ONEC_URL"]
        self.auth = (os.environ["ONEC_USER"], os.environ["ONEC_PASSWORD"])
        self.name_cache = {}
        self.account_cache = {}

    def get(self, entity, params=None):
        try:
            r = requests.get(f"{self.base}/{entity}",
                             params=params, auth=self.auth, timeout=20)
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Can't connect to 1C at {self.base}. Is the server running?") from None
        if r.status_code == 401:
            raise PermissionError(
                "1C login failed. Check ONEC_USER and ONEC_PASSWORD in .env")
        if r.status_code == 404:
            raise LookupError(f"1C has no object called '{entity}'")
        r.raise_for_status()
        return r.json()["value"]

    def get_account_key(self, code):
        accounts = self.get("ChartOfAccounts_Хозрасчетный", {
                            "$filter": f"Code eq '{code}'"})
        if not accounts:
            return None
        return accounts[0]["Ref_Key"]

    def get_contragent_key(self, name):
        contragents = self.get("Catalog_Контрагенты", {
                               "$filter": f"Description eq '{name}'"})
        if not contragents:
            return None
        return contragents[0]["Ref_Key"]

    def get_all(self, entity, params=None, page_size=1000):
        params = dict(params or {})
        rows = []
        skip = 0
        while True:
            params["$top"] = page_size
            params["$skip"] = skip
            page = self.get(entity, params)
            rows.extend(page)
            if len(page) < page_size:
                break
            skip += page_size
        return rows

    def get_contragent_name(self, key):
        if key in self.name_cache:
            return self.name_cache[key]
        

        contragents = self.get("Catalog_Контрагенты", {"$filter": f"Ref_Key eq guid'{key}'"})

        if not contragents:
            return None

        if key not in self.name_cache:
            self.name_cache[key] = contragents[0]["Description"]

        
        return contragents[0]["Description"]


    def get_account_code(self, key):

        if key in self.account_cache:
            return self.account_cache[key]
        accounts = self.get("ChartOfAccounts_Хозрасчетный", {"$filter": f"Ref_Key eq guid'{key}'"})

        if not accounts:
            return None

        if key not in self.account_cache:
            self.account_cache[key] = accounts[0]["Code"]

        return accounts[0]["Code"]       


    def count(self, entity, filter=None):
        params = {}
        if filter:
            params["$filter"] = filter

        r = requests.get(f"{self.base}/{entity}/$count", params=params, auth=self.auth, timeout=20)
        r.raise_for_status()
        return int(r.text)