-- 單筆借閱與其類別可借天數（續借用）
SELECT l.LoanID, l.DueDate, l.ReturnDate, l.RenewCount, k.LoanDays
FROM ((Loans AS l
       INNER JOIN Copies AS c ON l.CopyID = c.CopyID)
       INNER JOIN Resources AS r ON c.ResourceID = r.ResourceID)
       INNER JOIN Categories AS k ON r.CategoryID = k.CategoryID
WHERE l.LoanID = ?
