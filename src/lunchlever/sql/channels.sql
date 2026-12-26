-- Money and results of each channel in one week. A lead without a tag has no channel.
WITH money AS (
    SELECT channel, SUM(spend) AS spend, SUM(platform_leads) AS claimed
    FROM ads_daily
    WHERE day BETWEEN :monday AND :sunday
    GROUP BY channel
),
results AS (
    SELECT ads.channel,
           COUNT(*) AS leads,
           SUM(tier IN ('A', 'B')) AS qualified,
           SUM(meeting_on <> '') AS meetings
    FROM people_leads
    JOIN (SELECT DISTINCT ad_id, channel FROM ads_daily) AS ads USING (ad_id)
    WHERE created BETWEEN :monday AND :sunday
    GROUP BY ads.channel
)
SELECT channel, spend, claimed,
       COALESCE(leads, 0) AS leads,
       COALESCE(qualified, 0) AS qualified,
       COALESCE(meetings, 0) AS meetings
FROM money LEFT JOIN results USING (channel)
ORDER BY channel
