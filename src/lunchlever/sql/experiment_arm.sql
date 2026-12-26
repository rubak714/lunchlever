-- One arm of an experiment, from its first to its last counted day.
SELECT
    (SELECT COALESCE(SUM(spend), 0) FROM ads_daily
     WHERE ad_id = :ad_id AND day BETWEEN :start AND :end) AS spend,
    COUNT(*) AS leads,
    COALESCE(SUM(tier IN ('A', 'B')), 0) AS qualified,
    COALESCE(SUM(meeting_on <> ''), 0) AS meetings
FROM people_leads
WHERE ad_id = :ad_id AND created BETWEEN :start AND :end
