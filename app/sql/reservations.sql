-- 預約紀錄
SELECT v.ReservationID, m.FullName, r.Title, v.ReserveDate, v.ReserveStatus
FROM (Reservations AS v
      INNER JOIN Members AS m ON v.MemberID = m.MemberID)
      INNER JOIN Resources AS r ON v.ResourceID = r.ResourceID
ORDER BY v.ReserveDate DESC, v.ReservationID DESC
