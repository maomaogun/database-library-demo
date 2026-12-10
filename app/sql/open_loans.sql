-- 尚未歸還的借閱
SELECT l.LoanID, m.MemberID, m.FullName, r.Title, c.Barcode,
       l.LoanDate, l.DueDate, l.RenewCount
FROM ((Loans AS l
       INNER JOIN Members AS m ON l.MemberID = m.MemberID)
       INNER JOIN Copies AS c ON l.CopyID = c.CopyID)
       INNER JOIN Resources AS r ON c.ResourceID = r.ResourceID
WHERE l.ReturnDate IS NULL
ORDER BY l.DueDate, l.LoanID
