# Discovery

What exists today and what limits us. Facts only; every unclear point becomes a query in `queries.md`. For a new system, list the applications that will run on it.

## Workloads

One row per application, database, integration or server, in every environment.

| Workload | What it does | Environment and place | Depends on | Owner | Criticality (high / medium / low) | Data sensitivity | Maintenance window |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Diagram: Current system

What runs today: servers, databases, storage and outside services, and how they talk to each other. Title it `(today, <date>)`. A new system has none yet.

```mermaid
---
title: Example, replace with "Current system (today, date)"
---
flowchart LR
  users([Users]) -->|HTTPS| web
  subgraph site [One data centre]
    web[Web server] -->|SQL| db[(Database)]
    web -->|files| disk[(Local disk)]
  end
  web -->|SMTP| mail[Mail provider]
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Load and cost today

| Workload | Normal load | Peak load | Storage and growth | Monthly cost |
| --- | --- | --- | --- | --- |

## People and access

| Person or team | Role | Access today | Skills that matter here |
| --- | --- | --- | --- |

## Limits

- **Budget:**
- **Deadlines:**
- **Fixed choices** (contracts, providers, tools that must stay):
- **Laws, standards and client rules:**

## Problems today

| Problem | How often | What it costs us | Source |
| --- | --- | --- | --- |
