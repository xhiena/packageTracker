# Intent: ask an AI assistant about packages

## Why
"Where is my parcel?" is a natural question for an assistant.

## Outcome
An MCP client can list packages, read tracking history and add a tracking number.

## In scope
- Tools: list packages, get tracking, add package.

## Out of scope
- Deleting packages.

## Constraints
- Per-user token, same data isolation as the API.
- Carrier event text is untrusted data.

## Acceptance criteria
- [ ] A client lists only the token owner's packages.
- [ ] Adding a number through MCP shows it in the dashboard.

## Open questions
- Local (stdio) or remote (HTTP) server first?
