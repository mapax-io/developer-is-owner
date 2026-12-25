# Runbooks

## Runbooks

One section per alert or manual task, written so that someone who did not build the system can follow it. The heading is the name used in `monitoring.md`.

### <name>

- **When:** <alert or task>
- **Impact on users:**
- **Check first:**
- **Steps:**
- **It worked when:**
- **Otherwise:** <who to call, how to roll back>
- **Last tried:** YYYY-MM-DD by <someone who did not write it>

## Routine changes

Work the developer has approved in advance. It needs no change request, only a numbered commit and history entry. Anything not listed here is a normal change.

| Routine change | Runbook | Limits | Approved by, date |
| --- | --- | --- | --- |

## Operation log

| Date | What was done or checked (report sent, drift check, restore test, access review) | Result | Follow-up (BUG, CR, INC) |
| --- | --- | --- | --- |
