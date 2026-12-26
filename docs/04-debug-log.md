# 4. Debug log

## Rubaiya's entries: open

What I expected, what happened, the real error, the cause, the fix, and the test that keeps it fixed.

_No entry yet._

## What broke while Claude was building

Each of these really happened. Claude found, repaired and wrote them down.

| What happened | How it was found | What changed |
|---|---|---|
| "40-50 people" was read as a team of 50 | the first run of the evaluation | a range is no number, so the fact stays empty |
| The word "three" found the product Three-Day Lunch, "zwei Gäste" as well | reading a draft in the browser | number words are ignored in the search, the checked number of days is used |
| A report for an old week used results of later weeks | asking for week 3 of the sample | the report only looks at days up to its Sunday |
| The warning for a missing export day never appeared | a day was deleted from the sample on purpose | a column name in the SQL pointed to the wrong table |
| Nearly every LinkedIn lead was "qualified" (97 percent) | the number looked too good | higher limits for the score |
| Two ad headlines were too long for Meta | the ad check | shorter headlines |
| One ad called a figure "the most an employer can add" | reading it, the rules had missed it | rewritten, an employer may pay more, it is only taxed as salary then |
| n8n stopped at the start: "address '::' is not available" | running it in Docker without IPv6 | the address is set in `compose.yaml` |

**One detail about the sample.** With the first random numbers, experiment EXP-01 ended as "kill", although the
calculator was built to be 35 percent better. The change of the score also changed the random numbers, and then it
ended as "scale". Both are normal: the test is planned to find a real difference in 8 of 10 cases. The start number
of the random generator was not chosen for a nice result.
