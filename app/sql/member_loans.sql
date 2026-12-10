-- 個人借閱紀錄
SELECT l.LoanID, r.Title, c.Barcode, l.LoanDate, l.DueDate, l.ReturnDate, l.RenewCount
FROM (Loans AS l
      INNER JOIN Copies AS c ON l.CopyID = c.CopyID)
      INNER JOIN Resources AS r ON c.ResourceID = r.ResourceID
WHERE l.MemberID = ?
ORDER BY l.LoanDate DESC, l.LoanID DESC
