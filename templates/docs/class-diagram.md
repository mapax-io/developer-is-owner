# Class diagram

```mermaid
classDiagram
  class IExampleService {
    <<interface>>
    +do_thing(input: Input) Result
  }
  class ExampleService
  IExampleService <|.. ExampleService
  class ExampleServiceFactory {
    +create(config: Config) IExampleService
  }
```

## Method trace

| Method | Raises | From sequence steps |
| --- | --- | --- |
| IExampleService.do_thing(input: Input) -> Result | NotFoundError | UC-000 step 2 |
