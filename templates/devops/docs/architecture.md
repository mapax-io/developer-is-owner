# Solution architecture

The solution the developer chose in [decisions.md](decisions.md), as one picture and the facts behind it.

## Overview

```mermaid
flowchart LR
  user([User]) --> entry[Entry point]
  entry --> app[Application]
  app --> data[(Database)]
  app -.-> mon[Monitoring]
```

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
