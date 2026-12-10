-- 借出前檢查：讀者是否有效
SELECT FullName, IsActive FROM Members WHERE MemberID = ?
