-- 借出前檢查：副本狀態、可借天數、是否已被借出
SELECT c.CopyStatus, k.LoanDays, r.Title,
       (SELECT COUNT(*) FROM Loans AS l
         WHERE l.CopyID = c.CopyID AND l.ReturnDate IS NULL) AS OpenLoans
FROM (Copies AS c
      INNER JOIN Resources AS r ON c.ResourceID = r.ResourceID)
      INNER JOIN Categories AS k ON r.CategoryID = k.CategoryID
WHERE c.CopyID = ?
