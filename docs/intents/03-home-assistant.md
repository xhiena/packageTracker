# Intent: show packages in Home Assistant

## Why
A self-hosted, private tracker that fits the smart home is what could set this project apart.

## Outcome
Active packages appear as Home Assistant entities, and automations can react to them.

## In scope
- Entities for active packages and a count of those out for delivery.
- A blueprint: "out for delivery and nobody home".

## Out of scope
- A custom dashboard card.

## Constraints
- A revocable long-lived API token; the 30 minute login token is not suitable.
- Each self-hoster supplies their own KeyDelivery key.

## Acceptance criteria
- [ ] A new package appears in Home Assistant without a restart.
- [ ] A delivered package leaves the active list.
- [ ] Revoking the token stops access.

## Open questions
- MQTT discovery or a custom integration?
