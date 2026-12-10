-- 各類別借閱次數
SELECT k.CategoryID, k.CategoryName, COUNT(l.LoanID) AS LoanCount
FROM ((Categories AS k
       INNER JOIN Resources AS r ON k.CategoryID = r.CategoryID)
       INNER JOIN Copies AS c ON r.ResourceID = c.ResourceID)
       INNER JOIN Loans AS l ON c.CopyID = l.CopyID
GROUP BY k.CategoryID, k.CategoryName
ORDER BY COUNT(l.LoanID) DESC
