# -*- coding: utf-8 -*-
"""
校園圖書與學習資源借閱管理系統 — 後端 API（FastAPI）
資料庫：data/CampusResourceSystem.accdb（MS Access，經 ODBC 連線）
每個功能對應 sql/ 資料夾中的一個 .sql 檔，全部使用參數（?）傳值，避免 SQL injection。
"""
import os, re, time, datetime as dt
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = os.path.dirname(os.path.abspath(__file__))
SQL_DIR = os.path.join(BASE, "sql")
DB_PATH = os.environ.get("CRS_DB", os.path.normpath(os.path.join(BASE, "..", "database", "CampusResourceSystem.accdb")))
BACKEND = os.environ.get("CRS_BACKEND", "access")   # access（正式）/ sqlite（僅供開發測試）
MAX_RENEW = 2

# ---------------- 資料庫連線 ----------------
if BACKEND == "sqlite":
    import sqlite3
    def connect():
        c = sqlite3.connect(DB_PATH)
        return c
    def to_db_date(d): return d.isoformat()
    def from_db_date(v):
        if v is None or v == "": return None
        return dt.date.fromisoformat(str(v)[:10])
else:
    import pyodbc
    pyodbc.pooling = False   # Access 驅動程式在連線池＋多執行緒下不穩定，關閉連線池
    def connect():
        return pyodbc.connect(r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + DB_PATH + ";", autocommit=False)
    def to_db_date(d): return dt.datetime(d.year, d.month, d.day)
    def from_db_date(v):
        if v is None: return None
        if isinstance(v, dt.datetime): return v.date()
        return v

_sql_cache = {}
def load_sql(name):
    """讀取 sql/<name>.sql；去掉 -- 註解（Access SQL 不支援註解）。"""
    if name not in _sql_cache:
        path = os.path.join(SQL_DIR, name + ".sql")
        text = open(path, encoding="utf-8").read()
        body = "\n".join(l for l in text.splitlines() if not l.strip().startswith("--"))
        _sql_cache[name] = (text, body.strip())
    return _sql_cache[name][1]

import threading as _th
from concurrent.futures import ThreadPoolExecutor as _Pool
# Access 是檔案型資料庫：所有資料庫操作都交給同一條專用執行緒、共用一個連線，
# 依序處理（避免多執行緒同時存取、也省去每次重新連線的時間）
_db_pool = _Pool(max_workers=1, thread_name_prefix="access-db")
_db_conn = None

def _in_db_thread(fn):
    global _db_conn
    for attempt in (1, 2):
        try:
            if _db_conn is None:
                _db_conn = connect()
            return fn(_db_conn)
        except Exception:
            try:
                if _db_conn is not None: _db_conn.close()
            except Exception:
                pass
            _db_conn = None
            if attempt == 2:
                raise
            time.sleep(0.3)

def _run(fn):
    return _db_pool.submit(_in_db_thread, fn).result()

def query(name, params=()):
    def fn(cn):
        cur = cn.cursor()
        cur.execute(load_sql(name), params)
        cols = [c[0] for c in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
        cur.close()
        return rows
    return _run(fn)

def execute(name, params=()):
    def fn(cn):
        cur = cn.cursor()
        try:
            cur.execute(load_sql(name), params)
            n = cur.rowcount
            cn.commit()
            return n
        except Exception:
            cn.rollback()
            raise
        finally:
            cur.close()
    # 寫入不自動重試，避免重複寫入
    def once(cn_fn=fn):
        global _db_conn
        if _db_conn is None:
            _db_conn = connect()
        return cn_fn(_db_conn)
    return _db_pool.submit(once).result()

def today():
    return dt.date.today()

DATE_FIELDS = {"LoanDate", "DueDate", "ReturnDate", "ReserveDate", "AddedDate"}
def clean(rows):
    out = []
    for r in rows:
        o = {}
        for k, v in r.items():
            if k in DATE_FIELDS:
                d = from_db_date(v)
                o[k] = d.isoformat() if d else None
            elif isinstance(v, bool):
                o[k] = v
            else:
                o[k] = v
        out.append(o)
    return out

# ---------------- API ----------------
app = FastAPI(title="校園圖書與學習資源借閱管理系統 API")

APP_ID = "jieyuequ-library"

@app.get("/api/health")
def health():
    try:
        query("categories")
        return {"ok": True, "app": APP_ID, "backend": BACKEND, "db": DB_PATH}
    except Exception as e:
        return {"ok": False, "app": APP_ID, "backend": BACKEND, "db": DB_PATH, "error": repr(e)}

@app.post("/api/shutdown")
def shutdown():
    """由網頁的「結束系統」或「關閉系統.bat」呼叫：回應後結束後端程式"""
    import threading
    threading.Timer(0.6, lambda: os._exit(0)).start()
    return {"ok": True}

@app.get("/api/summary")
def summary():
    r = query("summary", (to_db_date(today()),))[0]
    r = {k: int(v) for k, v in r.items()}
    r["Today"] = today().isoformat()
    return r

@app.get("/api/categories")
def categories():
    return clean(query("categories"))

@app.get("/api/resources")
def resources(q: str = "", cat: int = 0):
    kw = f"%{q.strip()}%"
    lo, hi = (cat, cat) if cat else (0, 999999)
    return clean(query("search_resources", (kw, kw, lo, hi)))

@app.get("/api/resources/{rid}/copies")
def resource_copies(rid: int):
    return clean(query("resource_copies", (rid,)))

@app.get("/api/members")
def members():
    rows = clean(query("members"))
    for r in rows: r["IsActive"] = bool(r["IsActive"])
    return rows

@app.get("/api/copies/available")
def available_copies():
    return clean(query("available_copies"))

class LoanIn(BaseModel):
    member_id: int
    copy_id: int

@app.post("/api/loans")
def create_loan(body: LoanIn):
    m = query("check_member", (body.member_id,))
    if not m: raise HTTPException(400, "找不到這位讀者。")
    if not m[0]["IsActive"]: raise HTTPException(400, "這位讀者目前為停用狀態，不能借閱。")
    c = query("check_copy", (body.copy_id,))
    if not c: raise HTTPException(400, "找不到這個副本。")
    c = c[0]
    if c["CopyStatus"] != "在架": raise HTTPException(400, f"這個副本目前為「{c['CopyStatus']}」，不能借出。")
    if int(c["OpenLoans"]) > 0: raise HTTPException(400, "這個副本已被借出，尚未歸還。")
    days = int(c["LoanDays"] or 0)
    if days <= 0: raise HTTPException(400, "這個類別的資源不可外借。")
    loan_date = today(); due = loan_date + dt.timedelta(days=days)
    execute("create_loan", (body.member_id, body.copy_id, to_db_date(loan_date), to_db_date(due)))
    return {"ok": True, "title": c["Title"], "member": m[0]["FullName"], "loan_date": loan_date.isoformat(), "due_date": due.isoformat()}

@app.get("/api/loans/open")
def open_loans():
    rows = clean(query("open_loans"))
    t = today().isoformat()
    for r in rows: r["Overdue"] = r["DueDate"] < t
    return rows

@app.post("/api/loans/{loan_id}/return")
def return_loan(loan_id: int):
    n = execute("return_loan", (to_db_date(today()), loan_id))
    if n == 0: raise HTTPException(400, "找不到這筆未歸還的借閱。")
    return {"ok": True, "return_date": today().isoformat()}

@app.post("/api/loans/{loan_id}/renew")
def renew_loan(loan_id: int):
    d = query("loan_detail", (loan_id,))
    if not d: raise HTTPException(400, "找不到這筆借閱。")
    d = d[0]
    if d["ReturnDate"] is not None: raise HTTPException(400, "這筆借閱已歸還。")
    if int(d["RenewCount"]) >= MAX_RENEW: raise HTTPException(400, f"每筆借閱最多續借 {MAX_RENEW} 次。")
    due = from_db_date(d["DueDate"])
    if due < today(): raise HTTPException(400, "這筆借閱已逾期，請先歸還，不能續借。")
    new_due = due + dt.timedelta(days=int(d["LoanDays"]))
    n = execute("renew_loan", (to_db_date(new_due), loan_id))
    if n == 0: raise HTTPException(400, "續借失敗。")
    return {"ok": True, "old_due": due.isoformat(), "new_due": new_due.isoformat()}

@app.get("/api/loans/overdue")
def overdue():
    rows = clean(query("overdue_loans", (to_db_date(today()),)))
    for r in rows: r["DaysOverdue"] = (today() - dt.date.fromisoformat(r["DueDate"])).days
    return rows

@app.get("/api/members/{mid}/loans")
def member_loans(mid: int):
    rows = clean(query("member_loans", (mid,)))
    t = today().isoformat()
    for r in rows:
        r["Status"] = "已歸還" if r["ReturnDate"] else ("逾期未還" if r["DueDate"] < t else "借閱中")
    return rows

@app.get("/api/stats")
def stats():
    return {"top": clean(query("top_resources"))[:10],
            "categories": clean(query("category_stats")),
            "member_types": clean(query("member_type_stats"))}

@app.get("/api/reservations")
def reservations():
    return clean(query("reservations"))

@app.get("/api/sql/{name}")
def sql_text(name: str):
    if not re.fullmatch(r"[a-z_]+", name): raise HTTPException(404)
    path = os.path.join(SQL_DIR, name + ".sql")
    if not os.path.exists(path): raise HTTPException(404)
    return {"name": name + ".sql", "sql": open(path, encoding="utf-8").read()}

app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")

@app.get("/")
def index():
    return FileResponse(os.path.join(BASE, "static", "index.html"))
