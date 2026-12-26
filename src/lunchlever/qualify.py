"""OPEN: this function is Rubaiya's to write. See docs/03-my-contribution.md.

Contract:

- `record` is a dictionary with the keys company_size, location and request. Any of them can be
  absent, None or an empty string, and all three cases count as missing.
- Return a dictionary with two keys:
    "status":  "needs_clarification" if something needed is missing, otherwise "ready_for_review"
    "missing": the list of the missing keys, empty if nothing is missing
- "Missing information" never means "rejected". A person decides about every enquiry.

First step: company_size and location are needed. Second step: request is needed too, and the test
for that comes before the change.

Until then the app labels every enquiry "not qualified yet" and still brings it to a person.
"""


def qualify_lead(record: dict) -> dict:
    raise NotImplementedError("qualify_lead() is still open")
