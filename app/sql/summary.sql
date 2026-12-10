-- 總覽數字
SELECT (SELECT COUNT(*) FROM Resources) AS Resources,
       (SELECT COUNT(*) FROM Copies) AS Copies,
       (SELECT COUNT(*) FROM Members WHERE IsActive <> 0) AS ActiveMembers,
       (SELECT COUNT(*) FROM Loans WHERE ReturnDate IS NULL) AS OpenLoans,
       (SELECT COUNT(*) FROM Loans WHERE ReturnDate IS NULL AND DueDate < ?) AS Overdue,
       (SELECT COUNT(*) FROM Reservations WHERE ReserveStatus = '等待中') AS Waiting
FROM Categories
WHERE CategoryID = (SELECT MIN(CategoryID) FROM Categories)
