校園圖書與學習資源借閱管理系統 — 網頁版（前端網頁 + FastAPI 後端 + MS Access）

【啟動方式】（任何一台 Windows 電腦都可以，不用安裝、不用網路）
1. 把「整個資料夾」複製到要用的電腦（USB、雲端下載後解壓縮都可以）
2. 雙擊 start.bat
3. 瀏覽器會自動開啟 http://127.0.0.1:8000 ，左下角出現綠點「已連線 Access 資料庫」就成功了
4. 黑色視窗不要關，關掉就等於關閉後端；結束時直接關閉它即可
※ 使用時請不要用 Access 開著 data\CampusResourceSystem.accdb
※ 如果那台電腦沒有 Access 的 64 位元連線元件，會自動改開 demo_offline.html（展示版：
   畫面與功能相同，資料為快照、操作不會寫回資料庫，重新整理即還原）

【架構】
瀏覽器（static\index.html）
   │  fetch 呼叫 /api/...（JSON）
FastAPI 後端（backend.py）
   │  讀取 sql\*.sql，以 ? 參數代入（防止 SQL injection）
pyodbc ＋ Microsoft Access ODBC Driver（python 資料夾內附 Python 3.13，免安裝）
   │
data\CampusResourceSystem.accdb（後端第二版資料庫的副本，6 張資料表）

【功能與對應 SQL】（網頁每一頁右上角的「SQL」按鈕可直接顯示該頁用到的 SQL）
總覽            summary.sql、open_loans.sql、overdue_loans.sql
館藏查詢        search_resources.sql、resource_copies.sql、categories.sql
借閱登記        available_copies.sql、check_member.sql、check_copy.sql、create_loan.sql (INSERT)
歸還／續借      open_loans.sql、return_loan.sql (UPDATE)、loan_detail.sql、renew_loan.sql (UPDATE)
逾期清單        overdue_loans.sql
讀者借閱紀錄    members.sql、member_loans.sql
借閱統計        top_resources.sql、category_stats.sql、member_type_stats.sql（COUNT + GROUP BY）
預約紀錄        reservations.sql

【商業規則（後端檢查）】
- 停用的讀者不能借閱
- 只有「在架」且沒有未歸還紀錄的副本可以借出
- 應還日 = 借出日 + 該類別的可借天數（Categories.LoanDays）
- 續借最多 2 次，每次延長一個可借天數；已逾期不可續借
- 「今天」的日期由後端計算後當作參數傳入 SQL

【若自動開了展示版，但想用正式版】
那台電腦需要 64 位元的 Access 連線元件：安裝 Microsoft Access Database Engine 2016
Redistributable（AccessDatabaseEngine_X64.exe）後，再雙擊 start.bat。

【還原資料】
示範時新增的借閱、歸還會直接寫入 data\CampusResourceSystem.accdb。
要恢復原始資料，把 data\CampusResourceSystem_原始備份.accdb 複製一份覆蓋回 CampusResourceSystem.accdb 即可。
