-- 熱門資源：依借閱次數排序
SELECT r.ResourceID, r.Title, k.CategoryName, COUNT(l.LoanID) AS LoanCount
FROM ((Resources AS r
       INNER JOIN Copies AS c ON r.ResourceID = c.ResourceID)
       INNER JOIN Loans AS l ON c.CopyID = l.CopyID)
       INNER JOIN Categories AS k ON r.CategoryID = k.CategoryID
GROUP BY r.ResourceID, r.Title, k.CategoryName
ORDER BY COUNT(l.LoanID) DESC, r.ResourceID
