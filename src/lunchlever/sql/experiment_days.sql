-- Spend of both arms together, day by day.
SELECT day, SUM(spend) AS spend
FROM ads_daily
WHERE ad_id IN (:control, :variant) AND day >= :start
GROUP BY day
ORDER BY day
