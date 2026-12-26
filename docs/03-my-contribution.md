# 3. My contribution

**Status: open.** Nothing on this page is done yet. I fill it in, in my own words, after I have done it.

## The exercise: `qualify_lead()`

The file [`src/lunchlever/qualify.py`](../src/lunchlever/qualify.py) contains the contract and no solution. The
app already calls it, and shows "not qualified yet" until it works.

1. Read the contract. Write down what you expect for these three records, before any code:

   | company_size | location | request | I expect |
   |---|---|---|---|
   | 80 | "Bonn" | "lunch" | |
   | absent | "Bonn" | "lunch" | |
   | 80 | "" | "lunch" | |

2. Create `tests/test_my_core_logic.py` with two tests: one complete record, one incomplete one.
3. Run `uv run pytest tests/test_my_core_logic.py` and watch them fail.
4. Write the function until both pass. A list, a loop, an `if` and a `return` are enough.
5. Add a third test, for the empty string.
6. Now `request` is needed too. Change the test first, then the function.
7. Run `uv run lunchlever site` and `uv run lunchlever serve`, and look at the labels in the desk.
8. Run the whole suite, commit, and fill in the card below.

If you are stuck, ask for a hint and not for the solution.

## Contribution card

| | |
|---|---|
| Date and commit | _open_ |
| What goes in, what comes out | _open_ |
| My two tests | _open_ |
| What I expected | _open_ |
| Command and real output | _open_ |
| What I changed, and why | _open_ |
| Why "missing" does not mean "rejected" | _open_ |

## Also open

- [ ] My three [decisions](02-decisions.md)
- [ ] My held-out cases for the [evaluation](05-evaluation.md)
- [ ] One bug I found or a limit I checked, in the [debug log](04-debug-log.md)
- [ ] My own screenshot of the desk on my own computer
- [ ] What I read and tested, in [AI assistance](AI_ASSISTANCE.md)
