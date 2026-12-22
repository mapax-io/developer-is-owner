# UC-000: <name>

Copy this file to `UC-<id>.md` for each use case.

```mermaid
sequenceDiagram
  autonumber
  actor User
  participant API as Router
  participant S as IExampleService
  participant R as IExampleRepository
  User->>API: request(input: Input)
  API->>S: do_thing(input: Input)
  S->>R: get(id: str)
  alt E1 not found
    R-->>S: raises NotFoundError
    S-->>API: raises NotFoundError
    API-->>User: 404
  else main flow
    R-->>S: Entity
    S-->>API: Result
    API-->>User: 200 Result
  end
```
