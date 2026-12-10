-- 續借：續借次數加一、延後應還日（最多 2 次）
UPDATE Loans SET RenewCount = RenewCount + 1, DueDate = ?
WHERE LoanID = ? AND ReturnDate IS NULL AND RenewCount < 2
