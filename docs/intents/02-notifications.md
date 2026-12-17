# Intent: notify when a package changes status

## Why
Today tracking only refreshes when someone opens a package.

## Outcome
Users hear about "out for delivery", "delivered" and "exception" without opening the app.

## In scope
- A scheduled job that refreshes packages not yet delivered.
- One notification per status change, over email or a webhook.

## Out of scope
- Native mobile push.

## Constraints
- Stay within the KeyDelivery rate limits and price; check both before choosing the polling interval.
- Stop polling delivered and expired packages.

## Acceptance criteria
- [ ] A status change sends exactly one notification.
- [ ] A provider error sends none and is retried later.
- [ ] A restart does not resend old notifications.

## Open questions
- Which channel first?
