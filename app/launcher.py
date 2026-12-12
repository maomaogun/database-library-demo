# -*- coding: utf-8 -*-
"""
借閱趣｜校園圖書與學習資源借閱管理系統 — 啟動／關閉／還原工具
由「啟動系統.bat」「關閉系統.bat」「還原原始資料.bat」呼叫：
    python launcher.py start   檢查環境 → 啟動後端 → 自動開啟瀏覽器
    python launcher.py stop    關閉正在執行的後端
    python launcher.py reset   把資料庫還原成原始資料
"""
import os, sys, json, time, shutil, socket, threading, webbrowser, urllib.request, subprocess, struct

APP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(APP_DIR)
DB_DIR = os.path.join(ROOT, "database")
DB = os.path.join(DB_DIR, "CampusResourceSystem.accdb")
DB_BACKUP = os.path.join(DB_DIR, "CampusResourceSystem_原始備份.accdb")
STATE = os.path.join(APP_DIR, "server_state.json")
DEMO = os.path.join(APP_DIR, "demo_offline.html")
APP_ID = "jieyuequ-library"
PORTS = range(8000, 8020)
DRIVER = "Microsoft Access Driver (*.mdb, *.accdb)"
ACE_URL = "https://www.microsoft.com/zh-tw/download/details.aspx?id=54920"

def line(c="─"): print(c * 56)
def info(msg): print("  " + msg, flush=True)

# ---------- 小工具 ----------
def disable_quick_edit():
    """關閉命令列視窗的「快速編輯」：避免不小心點到黑色視窗時，後端被暫停"""
    if os.name != "nt":
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-10)
        mode = ctypes.c_uint()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, (mode.value & ~0x0040) | 0x0080)
    except Exception:
        pass

def health(port, timeout=1.0):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None

def port_free(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", port)); return True
    except OSError:
        return False
    finally:
        s.close()

def read_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return None

def running_port():
    """回傳本系統正在使用的埠號；沒有在執行則回傳 None"""
    st = read_state()
    cands = ([st["port"]] if st and "port" in st else []) + list(PORTS)
    for p in cands:
        h = health(p, 0.4)
        if h and h.get("app") == APP_ID:
            return p
    return None

def pause():
    try: input("\n按 Enter 鍵關閉此視窗…")
    except Exception: pass

# ---------- 環境檢查 ----------
def check_env():
    ok = True
    bits = struct.calcsize("P") * 8
    info(f"[1/4] Python {sys.version.split()[0]}（{bits} 位元，已內附，免安裝）")
    lower = ROOT.lower()
    if "\\temp\\" in lower or "\\tmp\\" in lower or ".zip" in lower:
        info("[!] 看起來是直接在壓縮檔裡執行。請先「解壓縮全部」，再從解壓縮後的資料夾執行。")
        return "zip"
    try:
        import pyodbc
        pyodbc.pooling = False
    except Exception as e:
        info(f"[!] 無法載入資料庫連線套件 pyodbc：{e}")
        return "fail"
    drivers = [d for d in pyodbc.drivers() if "Access" in d]
    if DRIVER not in drivers:
        info("[2/4] Access 資料庫連線元件（64 位元）……找不到")
        return "nodriver"
    info("[2/4] Access 資料庫連線元件（64 位元）……OK")
    if not os.path.exists(DB):
        info(f"[!] 找不到資料庫檔案：{DB}")
        return "fail"
    if not os.access(DB, os.W_OK) or not os.access(DB_DIR, os.W_OK):
        info("[!] 資料庫所在資料夾是唯讀的（例如光碟或受保護的資料夾），無法寫入。請把整個資料夾複製到桌面再執行。")
        return "fail"
    try:
        cn = pyodbc.connect("DRIVER={%s};DBQ=%s;" % (DRIVER, DB))
        n = cn.cursor().execute("SELECT COUNT(*) FROM Loans").fetchone()[0]
        cn.close()
        info(f"[3/4] 連線 Access 資料庫……OK（借閱紀錄 {n} 筆）")
    except Exception as e:
        info(f"[!] 無法開啟資料庫：{e}")
        info("    如果 Access 正以「獨佔」方式開著這個檔案，請先關閉 Access 再試一次。")
        return "fail"
    return "ok"

def no_driver_menu():
    line()
    info("這台電腦沒有 64 位元的「Microsoft Access 資料庫連線元件」，")
    info("網頁無法讀寫 Access 資料庫。常見原因：沒有安裝 Office／Access，或安裝的是 32 位元 Office。")
    line()
    info("請選擇：")
    info("  1  開啟微軟官方下載頁面，安裝「Microsoft Access Database Engine 2016（x64）」")
    info("     （下載 accessdatabaseengine_X64.exe；若因已裝 32 位元 Office 而無法安裝，")
    info("       請在命令提示字元輸入：accessdatabaseengine_X64.exe /quiet）安裝後再執行「啟動系統.bat」")
    info("  2  先開啟「展示版」（畫面與功能相同，但資料不會寫回資料庫）")
    info("  0  離開")
    try:
        c = input("\n請輸入 1、2 或 0，再按 Enter：").strip()
    except Exception:
        c = "0"
    if c == "1":
        webbrowser.open(ACE_URL)
    elif c == "2":
        webbrowser.open("file:///" + DEMO.replace("\\", "/"))

# ---------- start ----------
def start():
    disable_quick_edit()
    os.system("title 借閱趣 校園借閱系統（執行中，請勿關閉此視窗）" if os.name == "nt" else "")
    line("═")
    info("借閱趣｜校園圖書與學習資源借閱管理系統")
    info("網頁前端 × FastAPI 後端 × Microsoft Access 資料庫")
    line("═")
    p = running_port()
    if p:
        info(f"系統已經在執行中，直接開啟網頁：http://127.0.0.1:{p}")
        webbrowser.open(f"http://127.0.0.1:{p}/")
        time.sleep(2); return 0
    st = "ok" if os.environ.get("CRS_BACKEND") == "sqlite" else check_env()
    if st == "nodriver":
        no_driver_menu(); return 0
    if st != "ok":
        pause(); return 1
    port = next((x for x in PORTS if port_free(x)), None)
    if port is None:
        info("[!] 8000～8019 埠都被占用，無法啟動。請關閉其他程式後再試。")
        pause(); return 1
    url = f"http://127.0.0.1:{port}/"
    json.dump({"port": port, "pid": os.getpid()}, open(STATE, "w", encoding="utf-8"))
    info(f"[4/4] 啟動後端……網址 {url}")
    line()
    info("✔ 系統啟動後會自動開啟瀏覽器。")
    info("✔ 在網頁上新增、借閱、歸還的資料會直接寫入：")
    info("    database\\CampusResourceSystem.accdb")
    info("✔ 結束系統：按網頁右下角「結束系統」，或執行「關閉系統.bat」，或直接關閉此視窗。")
    line()

    def open_when_ready():
        for _ in range(60):
            h = health(port, 0.5)
            if h and h.get("app") == APP_ID:
                webbrowser.open(url); return
            time.sleep(0.25)
        info(f"[!] 瀏覽器沒有自動開啟，請手動輸入網址：{url}")
    threading.Thread(target=open_when_ready, daemon=True).start()

    os.environ.setdefault("CRS_DB", DB)
    sys.path.insert(0, APP_DIR)
    os.chdir(APP_DIR)
    try:
        import uvicorn
        from backend import app
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
    except KeyboardInterrupt:
        pass
    finally:
        try: os.remove(STATE)
        except Exception: pass
    return 0

# ---------- stop ----------
def stop(quiet=False):
    p = running_port()
    if not p:
        if not quiet: info("系統目前沒有在執行。")
        return True
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{p}/api/shutdown", data=b"", method="POST")
        urllib.request.urlopen(req, timeout=3).read()
    except Exception:
        pass
    for _ in range(20):
        if not health(p, 0.3): break
        time.sleep(0.25)
    if health(p, 0.3):
        st = read_state()
        if st and os.name == "nt":
            subprocess.call(["taskkill", "/PID", str(st["pid"]), "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)
    alive = bool(health(p, 0.3))
    try: os.remove(STATE)
    except Exception: pass
    if not quiet: info("系統已關閉。" if not alive else "[!] 無法關閉，請直接關閉執行中的黑色視窗。")
    return not alive

# ---------- reset ----------
def reset(assume_yes=False):
    line("═"); info("還原原始資料"); line("═")
    info("這會把 database\\CampusResourceSystem.accdb 還原成原始資料，")
    info("所有在網頁上新增的借閱、續借、歸還紀錄都會被清除。")
    if not assume_yes:
        try: ans = input("\n確定要還原嗎？請輸入 Y 再按 Enter（其他鍵取消）：").strip().lower()
        except Exception: ans = ""
        if ans != "y":
            info("已取消，資料沒有變更。"); return 0
    if not stop(quiet=True):
        info("[!] 系統還在執行且無法關閉，請先關閉黑色視窗再試。"); return 1
    if not os.path.exists(DB_BACKUP):
        info(f"[!] 找不到備份檔：{DB_BACKUP}"); return 1
    try:
        shutil.copyfile(DB_BACKUP, DB)
    except Exception as e:
        info(f"[!] 還原失敗：{e}")
        info("    如果 Access 正開著這個資料庫，請先關閉 Access 再試一次。"); return 1
    info("✔ 已還原成原始資料。執行「啟動系統.bat」即可重新使用。")
    return 0

if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try: _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception: pass
    cmd = sys.argv[1] if len(sys.argv) > 1 else "start"
    yes = "--yes" in sys.argv
    if cmd == "start":
        code = start()
    elif cmd == "stop":
        line("═"); info("關閉系統"); line("═"); code = 0 if stop() else 1
    elif cmd == "reset":
        code = reset(yes)
    else:
        print(__doc__); code = 1
    sys.exit(code)
