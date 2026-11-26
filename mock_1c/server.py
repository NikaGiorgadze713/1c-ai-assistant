import random
import uuid
from datetime import datetime, timedelta
import os
import secrets
import re



from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import PlainTextResponse

PREFIX = "/TestBase/odata/standard.odata"
EMPTY = "00000000-0000-0000-0000-000000000000"

app = FastAPI(title="Fake 1C OData")
rnd = random.Random(42)

MOCK_USER = os.getenv("MOCK_USER", "admin")
MOCK_PASSWORD = os.getenv("MOCK_PASSWORD", "admin")



MOCK_PASSWORD = os.getenv("MOCK_PASSWORD", "admin")
security = HTTPBasic()


def check_auth(credentials: HTTPBasicCredentials = Depends(security)):
    ok_user = secrets.compare_digest(credentials.username, MOCK_USER)
    ok_pass = secrets.compare_digest(credentials.password, MOCK_PASSWORD)
    if not (ok_user and ok_pass):
        raise HTTPException(401, "Wrong login", headers={"WWW-Authenticate": "Basic"})
    return credentials.username

def new_key():
    return str(uuid.UUID(int=rnd.getrandbits(128)))


# ---------- Catalogs ----------
ORG = {"Ref_Key": new_key(), "Description": "შპს ჩემი კომპანია",
       "DeletionMark": False}

CUSTOMERS = [
    {"Ref_Key": new_key(), "Description": name, "ИНН": inn, "DeletionMark": False}
    for name, inn in [
        ("Alpha LLC", "404111111"),
        ("Beta Trade", "404222222"),
        ("Gamma Group", "404333333"),
        ("Delta LLC", "404444444"),
    ]
]
SUPPLIERS = [
    {"Ref_Key": new_key(), "Description": name, "ИНН": inn, "DeletionMark": False}
    for name, inn in [
        ("Omega Supply", "405555555"),
        ("Sigma Import", "405666666"),
    ]
]

ACCOUNTS = [
    {"Ref_Key": new_key(), "Code": code, "Description": desc}
    for code, desc in [
        ("1110", "Cash in national currency"),
        ("1210", "Bank account in national currency"),
        ("1410", "Receivables from customers"),
        ("1610", "Goods"),
        ("3110", "Payables to suppliers"),
        ("6110", "Revenue from sales"),
    ]
]
ACC = {a["Code"]: a["Ref_Key"] for a in ACCOUNTS}

# ---------- Accounting register entries ----------
RECORDS = []


def add_entry(date, doc_type, dr, cr, amount, text, dr_sub=None, cr_sub=None):
    contragent_type = "StandardODATA.Catalog_Контрагенты"
    RECORDS.append({
        "Recorder": new_key(),
        "Recorder_Type": f"StandardODATA.Document_{doc_type}",
        "Period": date.strftime("%Y-%m-%dT%H:%M:%S"),
        "LineNumber": 1,
        "Active": True,
        "AccountDr_Key": ACC[dr],
        "AccountCr_Key": ACC[cr],
        "Организация_Key": ORG["Ref_Key"],
        "Сумма": amount,
        "Содержание": text,
        "ExtDimensionDr1": dr_sub or EMPTY,
        "ExtDimensionDr1_Type": contragent_type if dr_sub else "",
        "ExtDimensionCr1": cr_sub or EMPTY,
        "ExtDimensionCr1_Type": contragent_type if cr_sub else "",
    })


start = datetime(2026, 7, 1, 10, 0, 0)
for day in range(92):  # July to September
    d = start + timedelta(days=day)
    if day % 3 == 0:
        c = rnd.choice(CUSTOMERS)["Ref_Key"]
        add_entry(d, "РеализацияТоваровУслуг", "1410", "6110",
                  round(rnd.uniform(500, 8000), 2), "Sale", dr_sub=c)
    if day % 4 == 0:
        c = rnd.choice(CUSTOMERS)["Ref_Key"]
        add_entry(d, "ПоступлениеНаРасчетныйСчет", "1210", "1410",
                  round(rnd.uniform(300, 5000), 2), "Payment from customer", cr_sub=c)
    if day % 7 == 0:
        s = rnd.choice(SUPPLIERS)["Ref_Key"]
        add_entry(d, "ПоступлениеТоваровУслуг", "1610", "3110",
                  round(rnd.uniform(1000, 9000), 2), "Goods received", cr_sub=s)
    if day % 10 == 0:
        s = rnd.choice(SUPPLIERS)["Ref_Key"]
        add_entry(d, "СписаниеСРасчетногоСчета", "3110", "1210",
                  round(rnd.uniform(800, 6000), 2), "Payment to supplier", dr_sub=s)

ENTITIES = {
    "Catalog_Организации": [ORG],
    "Catalog_Контрагенты": CUSTOMERS + SUPPLIERS,
    "ChartOfAccounts_Хозрасчетный": ACCOUNTS,
    "AccountingRegister_Хозрасчетный_RecordType": RECORDS,
}



def parse_value(raw):
    raw = raw.strip()
    m = re.fullmatch(r"(guid|datetime)'(.*)'", raw)
    if m:
        return m.group(2)
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1]
    if raw in ("true", "false"):
        return raw == "true"
    return float(raw)


CONDITION = re.compile(r"^\s*(\w+)\s+(eq|ne|gt|ge|lt|le)\s+(.+?)\s*$")

OPS = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "gt": lambda a, b: a > b,
    "ge": lambda a, b: a >= b,
    "lt": lambda a, b: a < b,
    "le": lambda a, b: a <= b,
}


def apply_filter(rows, text):
    for part in re.split(r"\s+and\s+", text):
        m = CONDITION.match(part)
        if not m:
            raise HTTPException(400, f"Unsupported filter part: {part}")
        field, op, raw = m.groups()
        value = parse_value(raw)
        rows = [r for r in rows if field in r and OPS[op](r[field], value)]
    return rows


# ---------- Endpoints ----------
@app.get(PREFIX + "/")
def service_root(user: str = Depends(check_auth)):
    return {"value": [{"name": name, "url": name} for name in ENTITIES]}



@app.get(PREFIX + "/{entity}/$count", response_class=PlainTextResponse)
def count_entity_set(entity: str, request: Request, user: str = Depends(check_auth)):
    if entity not in ENTITIES:
        raise HTTPException(404, f"Entity set not found: {entity}")

    q = request.query_params
    rows = ENTITIES[entity]

    if "$filter" in q:
        rows = apply_filter(rows, q["$filter"])

    return str(len(rows))



@app.get(PREFIX + "/{entity}")
def get_entity_set(entity: str, request: Request, user: str = Depends(check_auth)):
    if entity not in ENTITIES:
        raise HTTPException(404, f"Entity set not found: {entity}")

    q = request.query_params
    rows = ENTITIES[entity]

    if "$filter" in q:
        rows = apply_filter(rows, q["$filter"])

    skip = int(q.get("$skip", 0))
    rows = rows[skip:]

    if "$top" in q:
        rows = rows[: int(q["$top"])]

    if "$select" in q:
        fields = [f.strip() for f in q["$select"].split(",")]
        rows = [{f: r.get(f) for f in fields} for r in rows]

    return {"odata.metadata": f"{PREFIX}/$metadata#{entity}", "value": rows}






