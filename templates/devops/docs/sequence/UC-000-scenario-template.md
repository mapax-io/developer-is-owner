# UC-000: <name>

Optional. Copy this file to `UC-<id>.md` only for a scenario in which several parts must act in a strict order and a wrong order causes harm, such as switching to a second site, restoring a database or replacing a secret. For the others the numbered steps in `scenarios.md` are enough. A `participant` is a module this project builds. People, cloud APIs and other outside systems are `actor`, because they do not become modules.

```mermaid
sequenceDiagram
  autonumber
  actor Operator
  participant pipeline
  participant network
  participant cluster
  actor CloudAPI
  Operator->>pipeline: run(env)
  pipeline->>network: create(env)
  network->>CloudAPI: create the network
  network-->>pipeline: network_id
  pipeline->>cluster: create(env, network_id)
  alt E1 cluster is not created
    cluster-->>pipeline: error
    pipeline-->>Operator: failed, network kept, safe to run again
  else main flow
    cluster-->>pipeline: endpoint
    pipeline-->>Operator: environment ready
  end
```
