-- 某資源的所有副本與目前借閱狀況
SELECT c.CopyID, c.Barcode, c.Location, c.CopyStatus,
       (SELECT l.DueDate FROM Loans AS l
         WHERE l.CopyID = c.CopyID AND l.ReturnDate IS NULL) AS DueDate
FROM Copies AS c
WHERE c.ResourceID = ?
ORDER BY c.CopyID
