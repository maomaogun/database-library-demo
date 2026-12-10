-- 逾期未還：尚未歸還且應還日早於今天
SELECT l.LoanID, m.FullName, m.Phone, m.Email, r.Title, c.Barcode, l.DueDate
FROM ((Loans AS l
       INNER JOIN Members AS m ON l.MemberID = m.MemberID)
       INNER JOIN Copies AS c ON l.CopyID = c.CopyID)
       INNER JOIN Resources AS r ON c.ResourceID = r.ResourceID
WHERE l.ReturnDate IS NULL AND l.DueDate < ?
ORDER BY l.DueDate
