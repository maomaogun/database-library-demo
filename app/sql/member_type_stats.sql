-- 各身分別借閱次數
SELECT m.MemberType, COUNT(l.LoanID) AS LoanCount
FROM Members AS m INNER JOIN Loans AS l ON m.MemberID = l.MemberID
GROUP BY m.MemberType
ORDER BY COUNT(l.LoanID) DESC
