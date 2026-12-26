-- Money and results by the city an ad was made for, over several weeks because one is too few.
WITH money AS (
    SELECT city, SUM(spend) AS spend
    FROM ads_daily
    WHERE day BETWEEN :first AND :sunday
    GROUP BY city
),
results AS (
    SELECT ads.city,
           COUNT(*) AS leads,
           SUM(tier IN ('A', 'B')) AS qualified,
           SUM(meeting_on <> '') AS meetings
    FROM people_leads
    JOIN (SELECT DISTINCT ad_id, city FROM ads_daily) AS ads USING (ad_id)
    WHERE created BETWEEN :first AND :sunday
    GROUP BY ads.city
)
SELECT city, spend,
       COALESCE(leads, 0) AS leads,
       COALESCE(qualified, 0) AS qualified,
       COALESCE(meetings, 0) AS meetings
FROM money LEFT JOIN results USING (city)
ORDER BY city
