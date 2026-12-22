# Class diagram

Extract the classes and relations first, starting from `docs/sequence/`, then draw the diagram from the two tables. Every row names its source: a sequence diagram, the data design, the module structure, or any other reason.

## Extracted classes

Every class that does not come from a sequence diagram needs a justification from the developer: a short text saying why it is needed.

| Class | Kind | Source | Justification (developer) |
| --- | --- | --- | --- |
| Router | Class | UC-000 participant Router | not needed |
| IExampleService | Interface | UC-000 participant IExampleService | not needed |
| IExampleRepository | Interface | UC-000 participant IExampleRepository | not needed |
| Input | DTO | UC-000 steps 1, 2 | not needed |
| Result | DTO | UC-000 steps 8, 9 | not needed |
| Entity | Data model | Data design | <example: stored record that UC-000 reads> |
| ExampleService, ExampleRepository | Implementation | Module structure | <example: each interface needs one working implementation> |
| ExampleServiceFactory, ExampleRepositoryFactory | Factory | Module structure | <example: lets an implementation be swapped without changing its callers> |
| Config | DTO | Other | <example: factories need settings that differ per environment> |

Not classes: User (actor).

## Extracted relations

| From class | Relation | To class | Source |
| --- | --- | --- | --- |
| Router | uses | IExampleService | UC-000 step 2 |
| ExampleService | uses | IExampleRepository | UC-000 step 3 |
| Router | depends on | Input, Result | UC-000 steps 1, 9 |
| IExampleService | depends on | Input, Result | UC-000 steps 2, 8 |
| IExampleRepository | depends on | Entity | UC-000 step 7 |
| ExampleService | realizes | IExampleService | Module structure |
| ExampleRepository | realizes | IExampleRepository | Module structure |
| ExampleServiceFactory | creates | IExampleService | Module structure |
| ExampleRepositoryFactory | creates | IExampleRepository | Module structure |
| ExampleServiceFactory, ExampleRepositoryFactory | depends on | Config | Justification of Config |

## Diagram

```mermaid
classDiagram
  class Router {
    +request(input: Input) Result
  }
  class IExampleService {
    <<interface>>
    +do_thing(input: Input) Result
  }
  class ExampleService
  class ExampleServiceFactory {
    +create(config: Config) IExampleService
  }
  class IExampleRepository {
    <<interface>>
    +get(id: str) Entity
  }
  class ExampleRepository
  class ExampleRepositoryFactory {
    +create(config: Config) IExampleRepository
  }
  class Input {
    <<DTO>>
  }
  class Result {
    <<DTO>>
  }
  class Entity {
    <<data model>>
  }
  class Config {
    <<DTO>>
  }
  Router --> IExampleService
  ExampleService --> IExampleRepository
  Router ..> Input
  Router ..> Result
  IExampleService ..> Input
  IExampleService ..> Result
  IExampleRepository ..> Entity
  IExampleService <|.. ExampleService
  IExampleRepository <|.. ExampleRepository
  ExampleServiceFactory ..> IExampleService
  ExampleRepositoryFactory ..> IExampleRepository
  ExampleServiceFactory ..> Config
  ExampleRepositoryFactory ..> Config
```

## Method trace

| Method | Raises | From |
| --- | --- | --- |
| Router.request(input: Input) -> Result | 404 | UC-000 step 1 |
| IExampleService.do_thing(input: Input) -> Result | NotFoundError | UC-000 step 2 |
| IExampleRepository.get(id: str) -> Entity | NotFoundError | UC-000 step 3 |
| ExampleServiceFactory.create(config: Config) -> IExampleService | none | Module structure |
| ExampleRepositoryFactory.create(config: Config) -> IExampleRepository | none | Module structure |
