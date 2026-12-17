# Feature intents

Each file describes one feature: why, what done looks like, and what is still open.
Pick one, resolve its open questions, then implement it against its acceptance criteria.

| # | Intent | Status | Depends on |
|---|--------|--------|------------|
| 1 | [Email import](01-email-import.md) | Proposed | - |
| 2 | [Status notifications](02-notifications.md) | Proposed | - |
| 3 | [Home Assistant integration](03-home-assistant.md) | Proposed | 2 |
| 4 | [MCP server](04-mcp-server.md) | Proposed | - |
| 5 | [Spanish carriers](05-spain-carriers.md) | Proposed | - |

Suggested first version: 1, 2, 3.

## Not pursued: pulling orders from stores

Big retailers generally don't let third-party apps read a buyer's orders, so order data comes from email (intent 1).

## Known follow-ups (bugs, not features)

- The password reset email links to `/reset-password`, which the frontend does not serve.
- Calls to KeyDelivery have no timeout.
- `npm audit` reports vulnerabilities in frontend dependencies.
- Compose sets `REACT_APP_API_URL`, but the Vite app reads `VITE_API_URL`.
