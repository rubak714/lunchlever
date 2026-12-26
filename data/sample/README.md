# Sample data

**Everything in this folder is invented** by [`sample.py`](../../src/lunchlever/sample.py). There is no company,
no campaign and no person behind it, and all addresses end in `.example`.

| File | One row is |
|---|---|
| `ads_daily.csv` | one ad on one day: spend in cents, impressions, clicks, leads the platform claims |
| `leads.csv` | one sent form: team size, role, start, the ad it came from, the score, the meeting |
| `budgets.csv` | the planned budget of a channel in a month, in cents |

Some dirt is in there on purpose: lost ad tags, people who send the form twice, test entries, and one day
that is missing in the export.
