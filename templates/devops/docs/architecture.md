# Solution architecture

The solution the developer chose in [decisions.md](decisions.md): the drawings first, then the facts behind them. Use the same names here, in the tables and in `module-design.md`.

Every drawing has a title that says what it is: `Name (proposed, 2026-01-31)` before it is built, `Name (built, v1.2.0)` once it is. Draw one part per picture, label each arrow with what flows, and put no secret or real address in it. An image works too, with the same text as its description: `![Name (built, v1.2.0)](file.svg)`.

## Diagram: Cloud and network

Where everything runs and how traffic reaches it: providers, regions, DNS, load balancers, firewalls, public and private networks.

```mermaid
---
title: Example, replace with "Cloud and network (proposed, date)"
---
flowchart TB
  users([Users]) --> dns[DNS]
  dns -->|HTTPS 443| lb
  subgraph region [Provider, region 1]
    subgraph public [Public network]
      lb[Load balancer]
    end
    subgraph private [Private network]
      app[Platform]
      db[(Database)]
    end
  end
  lb -->|HTTP 8080| app
  app -->|SQL 5432| db
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Diagram: Platform

What runs where. On Kubernetes: node pools, namespaces, workloads, entry point and volumes. With Docker Compose: the server, its containers, networks and volumes. On plain servers: which service runs on which server.

```mermaid
---
title: Example, replace with "Platform (proposed, date)"
---
flowchart TB
  entry[Gateway] --> web
  subgraph cluster [Kubernetes cluster]
    subgraph apps [Namespace: apps, general node pool]
      web[Deployment: web, 3 copies] --> api[Deployment: api, 2 copies]
      worker[Deployment: worker]
    end
    subgraph system [Namespace: monitoring, system node pool]
      metrics[Metrics collector]
    end
  end
  worker --> volume[(Volume: uploads)]
  api --> queue[(Queue)]
  queue --> worker
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Diagram: Data and backups

Where the data is and how it is copied: databases, file storage, replication, backups, and how long each is kept.

```mermaid
---
title: Example, replace with "Data and backups (proposed, date)"
---
flowchart LR
  app[Application] -->|writes| main[(Main database)]
  main -->|replication, seconds behind| copy[(Read copy, zone 2)]
  main -->|every night, kept 30 days| backup[(Backup storage, other region)]
  app -->|uploads| files[(File storage)]
  files -->|versions, kept 90 days| files2[(Copy, other region)]
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Diagram: Failover and recovery

What happens when the main site or part fails: the trigger, who decides, the order of steps, the time limit, and the way back. Show how only one place accepts writes at any time.

```mermaid
---
title: Example, replace with "Failover and recovery (proposed, date)"
---
flowchart TB
  fault[Main site does not answer for 5 minutes] --> decide{On-call lead decides}
  decide -->|wait| fault
  decide -->|switch| stop[1. Stop writes at the main site]
  stop --> promote[2. Make the copy the main database]
  promote --> dns[3. Point DNS at the second site]
  dns --> check[4. Run the smoke checks, within 30 minutes of the fault]
  check --> back[Way back: copy the data home, then the same steps in reverse]
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Environments

| Environment | Purpose | Runs on | How it differs from production | Who may change it | Monthly cost |
| --- | --- | --- | --- | --- | --- |

## Network

| From | To | Port and protocol | Why | Public |
| --- | --- | --- | --- | --- |

## State and secrets

Everything that would be lost or leaked: infrastructure state, databases, volumes, images, secrets, certificates.

| Name | Kept in | Classification | Who may read and change it | Backup |
| --- | --- | --- | --- | --- |

## Capacity and recovery

| Part | Normal size | Grows to | What happens when it fails | Recovery time and data loss (REQ) |
| --- | --- | --- | --- | --- |
