-- Days on which an ad ran before and after, but the export has no row for its channel.
WITH RECURSIVE days(day) AS (
    SELECT :monday
    UNION ALL
    SELECT date(day, '+1 day') FROM days WHERE day < :sunday
)
SELECT days.day, running.channel
FROM days
CROSS JOIN (SELECT channel, MIN(day) AS first, MAX(day) AS last FROM ads_daily GROUP BY channel)
    AS running
WHERE days.day BETWEEN first AND last
  AND NOT EXISTS (SELECT 1 FROM ads_daily
                  WHERE ads_daily.day = days.day AND ads_daily.channel = running.channel)
ORDER BY 1, 2
