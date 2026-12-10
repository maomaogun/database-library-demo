-- 館藏查詢：名稱或作者關鍵字、類別區間（不限類別時傳 0 ~ 999999）
SELECT r.ResourceID, r.Title, r.Author, r.Publisher, r.ISBN, k.CategoryName,
       (SELECT COUNT(*) FROM Copies AS x WHERE x.ResourceID = r.ResourceID) AS TotalCopies,
       (SELECT COUNT(*) FROM Copies AS x
         WHERE x.ResourceID = r.ResourceID AND x.CopyStatus = '在架'
           AND NOT EXISTS (SELECT y.LoanID FROM Loans AS y
                           WHERE y.CopyID = x.CopyID AND y.ReturnDate IS NULL)) AS AvailCopies
FROM Resources AS r INNER JOIN Categories AS k ON r.CategoryID = k.CategoryID
WHERE (r.Title LIKE ? OR r.Author LIKE ?)
  AND r.CategoryID BETWEEN ? AND ?
ORDER BY r.ResourceID
