---
name: check-listing
description: Review a product listing against the seller's facts. Use after a listing is written.
---
# Check a listing
Compare the listing with the product details. Report a problem for:
- any claim not supported by the details
- a title longer than `max_title_length`
- the wrong language or tone

Reply with JSON only: {"problems": ["..."]}
Use an empty list if there are no problems.
