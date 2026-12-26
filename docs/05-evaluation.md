# 5. Evaluation

## How well are enquiries read?

24 invented enquiries in German and English, with an answer key. Claude wrote both the cases and the rules, so this
finds mistakes and proves little.

| Rules | First run | After one round of fixes |
|---|---|---|
| Team size right | 17 of 24 | 20 of 24 |
| Place right | 19 of 24 | 21 of 24 |
| Days a week right | 21 of 24 | 21 of 24 |
| Diets right | 23 of 24 | 23 of 24 |
| **Invented facts** | **2** | **1** |
| A right product among the first 3 | 14 of 21 | 18 of 21 |
| Nothing offered when nothing fits | 1 of 3 | 1 of 3 |

"Right" includes leaving a fact empty when the message does not state it. The second column uses the same cases that
showed me the mistakes, so it looks better than it is.

**What the rules cannot do:** "about sixty people", "Tuesdays and Thursdays", "we used to be 100, now we are 45", and
"no vegan food", which they read as a wish for vegan food. This is where a language model could help.

| | Status |
|---|---|
| Claude as the reader | built and tested with a stand-in. **Never run against the real service**, so there is no number |
| Held-out cases | **open**, to be written by Rubaiya, see [`evals/`](../evals/README.md) |
| Flagging missing facts | **open**, needs `qualify_lead()` |

## Other checks

| Check | Result |
|---|---|
| Calculator in Python and in the browser | equal to the cent in more than 1,000 cases |
| Ad drafts | 24 of 24 pass the rules, after 2 were refused at first |
| Wrong winners with two equal ads, judged once | 4.3 % of 20,000 invented experiments |
| Wrong winners when looking every week | 13.7 % |
| n8n 3.7.6, enquiry intake | 3 enquiries to a person, 1 empty one to the error branch |
| n8n, the two branches that wait for `qualify_lead()` | reached with a stand-in that gives fixed answers |

Run it yourself: `uv run lunchlever eval` and `uv run python scripts/peeking.py`
