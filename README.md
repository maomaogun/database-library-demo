# 借閱趣｜校園圖書與學習資源借閱管理系統

資料庫與管理系統期末專題（第 1 組）。網頁前端 × Python FastAPI 後端 × Microsoft Access 資料庫。

## 線上展示版（免安裝）

開啟 GitHub Pages 網址即可操作：`https://maomaogun.github.io/database-library-demo/`

> 展示版的資料是 Access 資料庫的快照，所有操作在瀏覽器內模擬，**不會寫回資料庫**，重新整理即還原。

## 正式版（讀寫 Access 資料庫）

1. 按右上角 **Code → Download ZIP**，下載後**先解壓縮**
2. 進入 `app` 資料夾，雙擊 `start.bat`
3. 瀏覽器會自動開啟 `http://127.0.0.1:8000`，左下角顯示「已連線 Access 資料庫」即成功

- 已附免安裝 Python（`app/python`），不需要安裝任何東西、不需要網路
- 需要 Windows 與 64 位元 Microsoft Access 連線元件（裝有 64 位元 Office 的電腦通常已有）；若沒有，會自動改開展示版
- 黑色視窗不要關閉，關閉即停止後端
- 還原資料：把 `app/data/CampusResourceSystem_原始備份.accdb` 複製並覆蓋 `CampusResourceSystem.accdb`

## 架構

```
瀏覽器（app/static/index.html）
   │  fetch /api/...（JSON）
FastAPI 後端（app/backend.py）
   │  讀取 app/sql/*.sql，以 ? 參數代入（防止 SQL injection）
pyodbc ＋ Microsoft Access ODBC Driver
   │
app/data/CampusResourceSystem.accdb（6 張資料表）
```

## 功能與 SQL

| 頁面 | 使用的 SQL |
|---|---|
| 首頁 | summary.sql、open_loans.sql、overdue_loans.sql、top_resources.sql |
| 館藏查詢 | search_resources.sql、resource_copies.sql、categories.sql |
| 借閱登記 | available_copies.sql、check_member.sql、check_copy.sql、create_loan.sql |
| 歸還／續借 | open_loans.sql、return_loan.sql、loan_detail.sql、renew_loan.sql |
| 逾期未還 | overdue_loans.sql |
| 讀者紀錄 | members.sql、member_loans.sql |
| 借閱統計 | top_resources.sql、category_stats.sql、member_type_stats.sql |
| 預約紀錄 | reservations.sql |

每個頁面右上角的「SQL」按鈕可直接顯示該頁使用的查詢。
