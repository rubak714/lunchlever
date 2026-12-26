-- Spend of the month so far, next to its plan.
SELECT channel, planned,
       COALESCE((SELECT SUM(spend) FROM ads_daily
                 WHERE ads_daily.channel = budgets.channel
                   AND day BETWEEN budgets.month || '-01' AND :sunday), 0) AS spent
FROM budgets
WHERE month = substr(:sunday, 1, 7)
ORDER BY channel
