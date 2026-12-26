# How well are enquiries read?

`cases.jsonl` has 24 invented enquiries with an answer key: 12 or so are easy, the others contain
ranges, numbers as words, a company that moved, a negation, or an attack.

**Claude wrote these cases and also wrote the rules.** They are good for finding mistakes. They do
not prove how the rules do on enquiries from somebody else.

| File in `results/` | What it is |
|---|---|
| `rules-first-run.json` | the first run, before anything was improved |
| `rules-after-one-round.json` | the same 24 cases after one round of fixes, so expect it to look better than it is |

There is no result for the Claude reader yet. It needs an API key and costs a little money:

```bash
uv run lunchlever eval --reader claude --save evals/results/claude.json
```

## Open: Rubaiya's held-out cases

A fair test needs cases that nobody used while building.

1. Write 10 to 15 enquiries in `held_out.jsonl`, in the same format, before running anything.
2. Fill in the answer key yourself.
3. Run `uv run lunchlever eval --cases evals/held_out.jsonl` once, and keep that number.
