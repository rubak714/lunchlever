-- Qualified leads and spend of each channel, week by week. Weeks begin on a Monday.
WITH money AS (
    SELECT date(day, 'weekday 0', '-6 days') AS week, channel, SUM(spend) AS spend
    FROM ads_daily
    WHERE day <= :sunday
    GROUP BY week, channel
),
results AS (
    SELECT date(created, 'weekday 0', '-6 days') AS week, ads.channel,
           SUM(tier IN ('A', 'B')) AS qualified
    FROM people_leads
    JOIN (SELECT DISTINCT ad_id, channel FROM ads_daily) AS ads USING (ad_id)
    GROUP BY week, ads.channel
)
SELECT week, channel, spend, COALESCE(qualified, 0) AS qualified
FROM money LEFT JOIN results USING (week, channel)
ORDER BY week, channel
