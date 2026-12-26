# 1. Problem and pilot

> Draft by Claude. Rubaiya has not reviewed it yet. Every benefit here is a guess, not a measurement.

**Who:** a small sales team at an invented lunch supplier, BrightLunch.

**Repeated pain:** enquiries arrive as free text. Somebody reads each one, looks for team size and city, searches
the catalogue and writes nearly the same reply.

**What the workbench does:** it prepares the reply and shows where every fact comes from. A person decides.

## What a real pilot would measure

| Question | How | Stop if |
|---|---|---|
| Are the facts right? | compare 50 real enquiries with what a person read | a wrong team size reaches a draft more than once |
| Does it save time? | time from arrival to decision, two weeks before and after | no difference |
| Do people trust it? | share of drafts approved without a change | under half after two weeks |

## Before real enquiries go in

- They contain personal data, so somebody has to settle legal basis, storage time and access first.
- The desk has no login. It belongs on one computer until it has one.
- The Claude reader sends the message to an outside service. That needs a contract and a decision.

## Left out on purpose

Sending messages, prices, invoice checks (they are in
[invoice-review-desk](https://github.com/rubak714/invoice-review-desk)), and an agent that picks its own steps.
The steps are always the same, so a fixed order is easier to test.
