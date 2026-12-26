# Operational scenarios

## UC-001: Provision an environment

- **Who needs it and why:** the operator, to have a place to deploy to
- **Covers:** REQ-001
- **Strict order:** yes, the cluster cannot start without its network

**Main flow**
1. The operator starts the pipeline for an environment.
2. The pipeline creates the network and the cluster.

**Error flows**
- E1 (at step 2): the cluster is not created -> the pipeline fails and can be run again

## UC-002: Roll back a version

- **Who needs it and why:** the operator, to undo a bad release
- **Covers:** REQ-002
- **Strict order:** no

**Main flow**
1. The operator asks the pipeline for the last version.

**Error flows**
- E1 (at step 1): the last version is gone -> the pipeline says so and changes nothing
