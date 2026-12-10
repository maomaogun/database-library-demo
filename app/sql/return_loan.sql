-- 歸還：填入歸還日期
UPDATE Loans SET ReturnDate = ?
WHERE LoanID = ? AND ReturnDate IS NULL
