CREATE TABLE ads_daily (
    day TEXT NOT NULL,              -- 2026-10-05
    channel TEXT NOT NULL,          -- LinkedIn or Meta
    ad_id TEXT NOT NULL,
    city TEXT NOT NULL,
    spend INTEGER NOT NULL,         -- cents
    impressions INTEGER NOT NULL,
    clicks INTEGER NOT NULL,
    platform_leads INTEGER NOT NULL, -- what the ad platform claims
    PRIMARY KEY (day, ad_id)
);

CREATE TABLE leads (
    id INTEGER PRIMARY KEY,
    created TEXT NOT NULL,
    email TEXT NOT NULL,
    company TEXT NOT NULL,
    city TEXT NOT NULL,
    people INTEGER NOT NULL,
    lang TEXT NOT NULL,
    role TEXT NOT NULL,
    start TEXT NOT NULL,
    consent INTEGER NOT NULL,
    ad_id TEXT NOT NULL,            -- empty when the link lost its tag
    tier TEXT NOT NULL,
    meeting_on TEXT NOT NULL        -- empty when there was no meeting
);

CREATE TABLE budgets (
    month TEXT NOT NULL,            -- 2026-10
    channel TEXT NOT NULL,
    planned INTEGER NOT NULL,       -- cents
    PRIMARY KEY (month, channel)
);

-- Free-text enquiries. The id comes from the sender, so sending one twice changes nothing.
CREATE TABLE enquiries (
    id TEXT PRIMARY KEY,
    message TEXT NOT NULL,
    result TEXT NOT NULL,           -- JSON: facts, matches, draft
    state TEXT NOT NULL CHECK (state IN ('waiting', 'approved', 'rejected'))
);

-- What happened to an enquiry, and when. Rows are only ever added.
CREATE TABLE audit (
    id INTEGER PRIMARY KEY,
    enquiry_id TEXT NOT NULL REFERENCES enquiries (id),
    at TEXT NOT NULL,
    action TEXT NOT NULL,
    note TEXT NOT NULL
);

-- One row per real person: no test entries, and only the first time somebody fills in the form.
CREATE VIEW people_leads AS
SELECT * FROM leads
WHERE email NOT LIKE '%@test.example'
  AND id = (SELECT MIN(id) FROM leads same WHERE same.email = leads.email);
