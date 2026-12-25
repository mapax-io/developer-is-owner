# Operational scenarios

## UC-001: Provision an environment

- **Who needs it and why:** the operator, to have a place to deploy to
- **Covers:** REQ-001

**Main flow**
1. The operator starts the pipeline for an environment.
2. The pipeline creates the network and the cluster.

**Error flows**
- E1 (at step 2): the cluster is not created -> the pipeline fails and can be run again
