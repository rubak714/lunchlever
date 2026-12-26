-- What was removed from the count of the week, and what could not be matched to an ad.
SELECT
    (SELECT COUNT(*) FROM leads WHERE created BETWEEN :monday AND :sunday) AS forms,
    (SELECT COUNT(*) FROM people_leads WHERE created BETWEEN :monday AND :sunday) AS people,
    (SELECT COUNT(*) FROM people_leads
     WHERE created BETWEEN :monday AND :sunday
       AND ad_id NOT IN (SELECT ad_id FROM ads_daily)) AS no_ad
