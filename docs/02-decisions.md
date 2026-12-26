# 2. Decisions

## Rubaiya's three decisions: open

The questions are ready. The answers have to be Rubaiya's own.

| | Question | Options to think about | Answer |
|---|---|---|---|
| A | Which facts must be there before a lead is ready? | place and size; also the request; also a start date | _open_ |
| B | When may a draft be approved without a change? | never; if all facts have a quote; if a second person looks | _open_ |
| C | What should happen to an enquiry nobody has decided for two days? | nothing; a reminder; back to the top of the list | _open_ |

For each one: my choice and reason, the trade-off, when I would think again, and the commit.

## Design choices Claude made

Not yet reviewed by Rubaiya.

| Choice | Why | The price |
|---|---|---|
| Every fact needs a quote, and code checks the quote | a language model can invent a number that sounds right | a true fact with a sloppy quote is lost |
| The reply is a template, not written by a model | no sentence can promise something new | it sounds plain |
| Rules first, Claude optional | the app runs for free and without a key | the rules miss everything unusual, see [evaluation](05-evaluation.md) |
| Word search (BM25) for 8 products | nothing to host, and it can show which words matched | it does not know that two words mean the same |
| The sender gives the ID | the same enquiry sent twice is stored once | the sender has to keep IDs unique |
| No code that sends | the safest rule is one nobody can switch off by mistake | somebody copies the reply by hand |
| An experiment is judged once, when its budget is spent | looking every week makes wrong winners [three times as often](../scripts/peeking.py) | good news waits |
| Money in whole cents, the same formula in Python and JavaScript | a test compares over 1,000 cases to the cent | the formula exists twice |

## Two functions that sound alike

`leads.score()` and `qualify_lead()` do not overlap:

| | `leads.score()` | `qualify_lead()` |
|---|---|---|
| Input | a complete form: people, city, role, start | facts from a free text, some may be missing |
| Question | whom do I call first? | do I know enough to answer? |
| Answer | A, B or C, with reasons | ready for review or needs clarification, with the missing facts |
| Written by | Claude | open, Rubaiya |
