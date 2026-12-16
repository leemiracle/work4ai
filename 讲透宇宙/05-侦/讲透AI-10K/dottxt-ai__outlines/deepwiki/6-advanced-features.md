<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 6 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/applications.py](outlines/applications.py)
- [outlines/grammars.py](outlines/grammars.py)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/test_applications.py](tests/test_applications.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



This page covers advanced functionality in Outlines for power users, including custom type registration, sophisticated schema processing, and the `Application` class for building reusable generation components.

## Custom Types and Schema Processing

Outlines provides a comprehensive system for processing various schema formats and converting them into constraints that can guide text generation. This system handles multiple input formats and converts them to a unified representation via the Regular Expression DSL.

### Type System and DSL Architecture

The core of the advanced type system is the `Term` class, which serves as the base for all structured generation constraints. These terms can be combined using Python operators like `+` for sequences and `|` for alternatives.

```mermaid
classDiagram
    class Term {
        +validate(value)
        +matches(value)
        +to_regex()
        +__add__(other)
        +__or__(other)
    }
    class Regex {
        +pattern: str
    }
    class String {
        +value: str
    }
    class JsonSchema {
        +schema: str
    }
    class CFG {
        +definition: str
    }
    class Alternatives {
        +terms: List[Term]
    }
    class Sequence {
        +terms: List[Term]
    }

    Term <|-- Regex
    Term <|-- String
    Term <|-- JsonSchema
    Term <|-- CFG
    Term <|-- Alternatives
    Term <|-- Sequence
```
**Title: Outlines Term DSL Hierarchy**

Sources: [outlines/types/dsl.py:82-240](), [outlines/types/dsl.py:343-410]()

### Schema Conversion Utilities

Outlines includes utilities to bridge the gap between JSON schemas and Python code entities. The `schema_type_to_python` function can dynamically generate Pydantic models, `TypedDict` classes, or dataclasses from a JSON schema dictionary.

| Function | Output Entity | Source |
|----------|---------------|--------|
| `json_schema_dict_to_pydantic` | `type[BaseModel]` | [outlines/types/json_schema_utils.py:100-131]() |
| `json_schema_dict_to_typeddict` | `_TypedDictMeta` | [outlines/types/json_schema_utils.py:67-97]() |
| `json_schema_dict_to_dataclass` | `type` (dataclass) | [outlines/types/json_schema_utils.py:134-175]() |

For details, see [Custom Types and Schema Processing](#6.1).

## Application Class

The `Application` class encapsulates a prompt template and an output type into a reusable, callable object. This abstraction allows developers to define the "logic" of a generation task once and apply it across different models.

### Lifecycle and Lazy Initialization

The `Application` class manages the lifecycle of `Generator` instances. It performs lazy initialization, creating a `SteerableGenerator` or `BlackBoxGenerator` only when the application is first called with a specific model.

```mermaid
sequenceDiagram
    participant User
    participant App as Application
    participant Gen as Generator
    participant Model as Model Instance

    User->>App: __call__(model, vars)
    Note over App: Check if model changed
    App->>Gen: Generator(model, output_type)
    Gen-->>App: generator_instance
    App->>App: format template(vars)
    App->>Gen: __call__(prompt)
    Gen->>Model: generate
    Model-->>Gen: logits/tokens
    Gen-->>App: structured_output
    App-->>User: result
```
**Title: Application Call and Generator Initialization**

Sources: [outlines/applications.py:14-107](), [outlines/applications.py:98-103]()

### Key Features of Application
- **Model Switching**: If a different `Model` is passed to the same `Application` instance, it automatically invalidates the old generator and creates a new one compatible with the new model [outlines/applications.py:101-103]().
- **Template Integration**: Supports both Outlines `Template` objects and standard Python callables for prompt construction [outlines/applications.py:55-59]().
- **State Persistence**: Saves the generator to avoid the overhead of re-building Finite State Machines (FSMs) on every call [outlines/applications.py:98-100]().

For details, see [Application Class](#6.2).

## Specialized Type Modules

Outlines includes pre-defined specialized types for common domains, available in the `outlines.types` namespace:

- **Locale**: Types for languages and locales [outlines/types/__init__.py:21]().
- **Geography**: Support for `countries` (via `iso3166`) and `airports` (via `airportsdata`) [outlines/types/__init__.py:23-47]().
- **Common Patterns**: Built-in regex terms for `zip_codes`, `phone_numbers`, `isbn`, and `email` [outlines/types/__init__.py:128-140]().

Sources: [outlines/types/__init__.py:49-91]()

---

