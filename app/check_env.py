# -*- coding: utf-8 -*-
"""啟動前檢查：Access ODBC 驅動程式與資料庫檔案"""
import os, sys, struct
base = os.path.dirname(os.path.abspath(__file__))
db = os.path.join(base, "data", "CampusResourceSystem.accdb")
print("Python", sys.version.split()[0], f"({struct.calcsize('P')*8}-bit)")
import pyodbc
drv = [d for d in pyodbc.drivers() if "Access" in d]
print("ODBC drivers:", drv or "none")
if "Microsoft Access Driver (*.mdb, *.accdb)" not in drv:
    print()
    print("[!] Microsoft Access ODBC driver (64-bit) not found.")
    print("    Install 'Microsoft Access Database Engine 2016 Redistributable' (AccessDatabaseEngine_X64.exe):")
    print("    https://www.microsoft.com/en-us/download/details.aspx?id=54920")
    sys.exit(2)
if not os.path.exists(db):
    print("[!] Database not found:", db); sys.exit(1)
try:
    cn = pyodbc.connect(r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + db + ";")
    n = cn.cursor().execute("SELECT COUNT(*) FROM Loans").fetchone()[0]
    cn.close()
    print("Database OK, Loans =", n)
except Exception as e:
    print("[!] Cannot open database:", e)
    print("    Close Access if the .accdb is open, then try again.")
    sys.exit(1)
