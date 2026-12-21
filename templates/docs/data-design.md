# Data design

## Entity diagram

```mermaid
erDiagram
  ENTITY_A ||--o{ ENTITY_B : has
```

## Entity specs

### entity_a

Classification: internal · Access policy: ...

| Field | Type | Null | Key / index | PII | Notes |
| --- | --- | --- | --- | --- | --- |
| id | uuid | no | PK | no | |

## CRUD matrix

| Use case | entity_a | entity_b |
| --- | --- | --- |
| UC-001 | C R | R |

## Other stores

| Store | Name | Shape | Read by | Written by |
| --- | --- | --- | --- | --- |
