# Monitoring and reporting

## Diagram: Monitoring and alerts

How a problem is noticed and who is told: signals, where they are kept, alerts, dashboards and readers.

```mermaid
---
title: Example, replace with "Monitoring and alerts (proposed, date)"
---
flowchart LR
  app[Application] -->|metrics| metrics[(Metrics store)]
  platform[Platform] -->|metrics| metrics
  app -->|logs| logs[(Log store)]
  metrics --> alerts{Alert rules}
  alerts -->|page| oncall([On-call person])
  alerts -->|ticket| team([Team])
  metrics --> board[Dashboards] --> operators([Operators, developers])
  metrics --> report[Monthly report] --> management([Management])
  outside[Outside check] -->|monitoring is silent| oncall
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Targets

What users notice, usually availability and latency first.

| Target | Measured as | Goal and period | REQ | When it is missed |
| --- | --- | --- | --- | --- |

## Signals

| Signal (metrics, logs, traces, audit log) | From | Kept in | Kept for | Who may read it |
| --- | --- | --- | --- | --- |

## Alerts

Page a person only when a target is seriously at risk; everything slower is a ticket. Every alert has an owner and a runbook, a heading in `runbooks.md`. `tools/dio_knowledge.py gaps` reports an alert without them.

| Alert | Fires when | Page or ticket | Owner | Runbook |
| --- | --- | --- | --- | --- |

## Dashboards

| Dashboard | Reader | Question it answers | Shows |
| --- | --- | --- | --- |

## Reports

| Report | Reader | Shows | How often | Made by |
| --- | --- | --- | --- | --- |
