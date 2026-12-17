# Intent: import packages from shipping emails

## Why
Typing tracking numbers by hand is the main friction. The information already arrives by email.

## Outcome
A user forwards a shipping email to their private address and the package appears in the dashboard.

## In scope
- An inbound address per user.
- LLM extraction of tracking number, carrier and store name.
- Duplicate detection per user and tracking number.
- A visible "could not import" list for emails that failed.

## Out of scope
- Reading the user's mailbox. Full Gmail access needs restricted scopes, with Google verification and a recurring security assessment for a public app.

## Constraints
- Email content is untrusted: the extractor gets no tools, and its output is validated before saving.
- Do not keep the email body after extraction.

## Acceptance criteria
- [ ] Forwarding a real shipping email creates one package with the right number and carrier.
- [ ] Forwarding it again creates no duplicate.
- [ ] An email without a tracking number creates nothing and is listed as not imported.
- [ ] Mail to an unknown address is rejected.

## Open questions
- Inbound mail: hosted webhook service, or IMAP polling of one mailbox for self-hosters?
- Which model, and can it run locally?
