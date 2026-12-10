-- 可借閱的副本：狀態為「在架」且沒有未歸還的借閱
SELECT c.CopyID, c.Barcode, r.Title, k.CategoryName, c.Location, k.LoanDays
FROM (Copies AS c
      INNER JOIN Resources AS r ON c.ResourceID = r.ResourceID)
      INNER JOIN Categories AS k ON r.CategoryID = k.CategoryID
WHERE c.CopyStatus = '在架'
  AND NOT EXISTS (SELECT l.LoanID FROM Loans AS l
                  WHERE l.CopyID = c.CopyID AND l.ReturnDate IS NULL)
ORDER BY c.CopyID
