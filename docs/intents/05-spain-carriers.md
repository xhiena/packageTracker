# Intent: handle Spanish carriers well

## Why
Correos, SEUR, MRW, GLS and pickup points are where generic trackers are likely to fall short.

## Outcome
A package waiting at a pickup point shows where it is, its code and the collection deadline.

## In scope
- Test detection and tracking with real numbers per carrier.
- Pickup point, code and deadline, when the carrier data or email includes them.

## Out of scope
- Scraping carrier websites.

## Constraints
- Pickup codes are private: never log them.

## Acceptance criteria
- [ ] A results table per carrier: detected, tracked, what was missing.
- [ ] A reminder before a collection deadline (needs intent 2).

## Open questions
- Does KeyDelivery return pickup details at all?
