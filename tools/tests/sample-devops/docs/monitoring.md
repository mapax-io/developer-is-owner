# Monitoring and reporting

## Diagram: Monitoring and alerts

```mermaid
---
title: Monitoring and alerts (built, 2026-01-12)
---
flowchart LR
  metrics[(Metrics)] --> person([On-call person])
```

## Targets

| Target | Measured as | Goal and period | REQ | When it is missed |
| --- | --- | --- | --- | --- |
| Availability | Good requests / all requests | 99.5% per month | REQ-002 | Reliability work comes first |

## Alerts

| Alert | Fires when | Page or ticket | Owner | Runbook |
| --- | --- | --- | --- | --- |
| Target at risk | Error budget burns fast | Page | Operations | Cluster is down |
