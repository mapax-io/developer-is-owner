# Module design

## Modules

| Module | Kind | Source | Justification (developer) |
| --- | --- | --- | --- |
| pipeline | Pipeline | UC-001 participant pipeline | not needed |
| network | Infrastructure module | UC-001 participant network | not needed |
| cluster | Infrastructure module | UC-001 participant cluster | not needed |
| naming | Shared module | Other | One place for names and tags |

## Dependencies

| From module | Relation | To module | Source |
| --- | --- | --- | --- |
| pipeline | uses | network, cluster | UC-001 steps 2, 5 |
| cluster | depends on | network | UC-001 step 5 |
| network, cluster | depends on | naming | Justification of naming |

## Operations and resources

| Resource | Purpose | From |
| --- | --- | --- |
| pipeline.run(env) | Start | UC-001 step 1 |
| network.create(env) -> network_id | Network of one environment | UC-001 step 2 |
| network.subnet | Private subnet | network.create |
| cluster.create(env, network_id) | Cluster of one environment | UC-001 step 5 |
