# Profile: Data and ML

Use for data pipelines, analytics, and model training and serving.

## Artifacts

- **Requirements:** freshness, completeness and accuracy targets, model quality thresholds, fairness and privacy constraints, cost.
- **Use cases:** pipeline runs and their consumers. Examples: UC-001 Ingest daily events, UC-002 Rebuild features, UC-003 Train and evaluate model, UC-004 Promote model, UC-005 Serve prediction. Error flows cover late data, schema drift, quality failures, metric regressions.
- **Data design:** source and target schemas, datasets and their owners, lineage, PII columns and how they are masked, retention.
- **Sequence diagrams:** participants are sources, orchestrator (Airflow, Dagster, Temporal, Prefect), transforms, stores, model registry, serving layer.
- **Class extraction → stage extraction:** each transform, training or serving participant becomes a stage; sources, the orchestrator, stores and the registry do not, but the datasets and models they hold become typed inputs and outputs. Data passed from one stage to another gives a dependency. Components no sequence shows (shared validators, configuration) need the developer's justification.
- **Class diagram → stage diagram:** each pipeline stage or model component with typed inputs, outputs and parameters.

## Infrastructure commits

Before the skeleton, tagged `[INFRA]`: repository layout, environment and lock files, orchestrator, empty storage, compute, experiment tracking and model registry, CI, credential wiring. `Fills:` and `Changes:` then list pipeline stages, such as `features.build`.

## Skeleton

Stages with signatures and schema contracts, bodies raising "not implemented".

## Tests

| Level | Tool examples |
| --- | --- |
| Unit | pytest on transforms |
| Schema and quality | Great Expectations, Soda, dbt tests, pandera |
| Model | evaluation thresholds from the requirements; a regression vs the current model blocks G6 |
| Use case | an end-to-end run on a small fixture dataset |

## Project knowledge

`tools/dio_knowledge.py` reads the same tables for every project type. Stages take the place of classes and their operations the place of methods, such as `features.build`. A quality or evaluation check is linked to a stage only when it is named `test_<operation>__<case>`; otherwise it is linked to its use case.

## Release

A dataset version or a model version promoted in the registry; the evidence pack adds the evaluation report and the data used.
