# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/extra/tweaks.css](docs/extra/tweaks.css)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/theme/main.html](docs/theme/main.html)
- [mkdocs.yml](mkdocs.yml)
- [pydantic-core/Cargo.lock](pydantic-core/Cargo.lock)
- [pydantic-core/Cargo.toml](pydantic-core/Cargo.toml)
- [pydantic-core/src/validators/uuid.rs](pydantic-core/src/validators/uuid.rs)
- [pydantic-core/tests/validators/test_uuid.py](pydantic-core/tests/validators/test_uuid.py)
- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/main.py](pydantic/main.py)
- [pydantic/version.py](pydantic/version.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to Pydantic, its architecture, and its core systems. It explains what Pydantic is, how it is structured internally, and how the major components interact to provide data validation and serialization capabilities.

For detailed information about specific subsystems and onboarding workflows:
- For installation, optional extras, contributing workflow, Makefile tasks, and repository layout, see [Getting Started](#1.1).
- For motivation, performance claims, ecosystem integrations, and documentation site plugins, see [Why Pydantic](#1.2).
- For detailed core model systems, see [Core Model System](#2).
- For type system details, see [Type System](#3).
- For validation and serialization mechanisms, see [Validation and Serialization](#4).
- For schema generation internals, see [Schema Generation](#5).

Sources: [README.md:1-16](), [docs/index.md:13-91]()

## What is Pydantic?

Pydantic is the most widely used data validation library for Python [docs/index.md:13-13](). According to [README.md:13-16](), it is described as "Data validation using Python type hints."

**Core Purpose**: Transform unvalidated input data into validated Python objects using type annotations, while providing serialization capabilities and JSON Schema generation [docs/index.md:81-86]().

**Key Characteristics**:
- **Type-hint driven**: Validation rules are expressed through Python type annotations [docs/why.md:7-14]().
- **High performance**: Core validation logic is implemented in Rust via `pydantic-core` [docs/why.md:54-58]().
- **Python 3.10+ support**: As specified in `pyproject.toml`.
- **Two validation modes**: Strict mode (no coercion) and lax mode (with type coercion) [docs/index.md:84-84]().
- **Monorepo Structure**: The `pydantic-core` codebase is integrated directly within the main `pydantic` repository structure [HISTORY.md:117-118]().

Sources: [README.md:1-16](), [docs/index.md:13-91](), [docs/why.md:7-58](), [HISTORY.md:117-118]()

## System Architecture

Pydantic consists of several layered components. The high-level architecture separates the Python-based schema definition and generation from the Rust-based validation engine.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "User Code"
        UserModels["BaseModel subclasses"]
        TypeAnnotations["int, str, List, etc."]
    end
    
    subgraph "API Layer - pydantic/"
        BaseModelCls["BaseModel (pydantic/main.py)"]
        TypeAdapterCls["TypeAdapter (pydantic/type_adapter.py)"]
        DataclassesCls["Dataclasses (@dataclass) (pydantic/dataclasses.py)"]
        ValidateCallCls["ValidateCall (@validate_call) (pydantic/validate_call_decorator.py)"]
        RootModelCls["RootModel (pydantic/root_model.py)"]
        FieldFunc["Field() (pydantic/fields.py)"]
    end
    
    subgraph "Schema Generation - pydantic/_internal/"
        GenerateSchemaCls["GenerateSchema (_generate_schema.py)"]
        FieldCollector["FieldCollector (_model_construction.py)"]
        TypeResolver["TypeResolver (_forward_ref.py)"]
        GenerateJsonSchemaCls["GenerateJsonSchema (json_schema.py)"]
    end
    
    subgraph "Validation Engine - pydantic-core (Rust/Python)"
        CoreSchemaDict["CoreSchema (dict representation)"]
        SchemaValidatorCls["SchemaValidator (pydantic-core)"]
        SchemaSerializerCls["SchemaSerializer (pydantic-core)"]
    end
    
    subgraph "Configuration"
        ConfigDictCls["ConfigDict (pydantic/config.py)"]
        FieldInfoCls["FieldInfo (pydantic/fields.py)"]
    end
    
    UserModels --> BaseModelCls
    UserModels --> TypeAdapterCls
    UserModels --> DataclassesCls
    UserModels --> ValidateCallCls
    TypeAnnotations --> FieldFunc
    
    BaseModelCls --> FieldCollector
    TypeAdapterCls --> GenerateSchemaCls
    DataclassesCls --> FieldCollector
    ValidateCallCls --> GenerateSchemaCls
    RootModelCls --> BaseModelCls
    
    FieldCollector --> TypeResolver
    TypeResolver --> GenerateSchemaCls
    FieldFunc --> FieldInfoCls
    FieldInfoCls --> GenerateSchemaCls
    ConfigDictCls --> GenerateSchemaCls
    
    GenerateSchemaCls --> CoreSchemaDict
    CoreSchemaDict --> SchemaValidatorCls
    CoreSchemaDict --> SchemaSerializerCls
    GenerateSchemaCls --> GenerateJsonSchemaCls
```

Sources: [pydantic/main.py:1-136](), [pydantic/_internal/_model_construction.py:87-135](), [pydantic/version.py:39-39]()

## Main Entry Points

Pydantic provides several primary entry points for data validation:

| Entry Point | File Location | Primary Use Case |
|-------------|---------------|------------------|
| `BaseModel` | [pydantic/main.py:136-157]() | Defining structured data models as classes |
| `TypeAdapter` | `pydantic/type_adapter.py` | Validating arbitrary types without defining a model |
| `@dataclass` | `pydantic/dataclasses.py` | Enhancing standard dataclasses with validation |
| `@validate_call` | `pydantic/validate_call_decorator.py` | Adding validation to function arguments |
| `RootModel` | `pydantic/root_model.py` | Wrapping a single value with validation |

### Data Flow: BaseModel Initialization

When a user initializes a `BaseModel`, the data is passed to the `SchemaValidator` generated during class construction.

```mermaid
graph LR
    UserCall["User calls User(**data)"]
    InitMethod["BaseModel.__init__ (pydantic/main.py)"]
    Validator["__pydantic_validator__ (SchemaValidator)"]
    Instance["Validated Instance (with __dict__)"]
    
    UserCall --> InitMethod
    InitMethod --> Validator
    Validator --> Instance
```

Sources: [pydantic/main.py:136-157](), [docs/index.md:97-133]()

## The Python-Rust Split (`pydantic-core`)

Pydantic V2 is split into two major parts: the Python frontend (`pydantic`) and the Rust backend (`pydantic-core`).

1. **`pydantic` (Python)**: Handles high-level logic, schema generation (translating Python types to a format Rust understands), configuration, and public APIs.
2. **`pydantic-core` (Rust)**: Contains the high-performance validation and serialization engine. It consumes a `CoreSchema` (a Python dictionary) to build a `SchemaValidator` [pydantic/version.py:7-7]().

### Monorepo Integration
The `pydantic-core` package is developed within the monorepo structure, ensuring tight synchronization between Python frontend releases and Rust core engine updates [HISTORY.md:117-118]().

Sources: [pydantic/version.py:7-22](), [HISTORY.md:117-118]()

## Core Dependencies

Pydantic relies on several core dependencies:
- **`pydantic-core`**: The underlying high-performance validation engine [pydantic/version.py:7-7]().
- **`typing-extensions`**: Backports and extensions of typing primitives.
- **`annotated-types`**: Reusable constraint types for `Annotated` annotations.

Sources: [pydantic/version.py:22-79]()

## Schema Generation and Validation Pipeline

The pipeline transforms Python annotations into a `CoreSchema`, which is then compiled by the Rust engine.

```mermaid
graph TB
    subgraph "Phase 1: Schema Generation (Python)"
        Annotations["Annotations (__annotations__)"] --> GenerateSchema["GenerateSchema (_internal/_generate_schema.py)"]
        FieldDefs["Field Definitions (FieldInfo)"] --> GenerateSchema
        GenerateSchema --> CoreSchema["CoreSchema (Dictionary)"]
    end
    
    subgraph "Phase 2: Compilation (Rust)"
        CoreSchema --> SchemaValidator["SchemaValidator (pydantic-core)"]
        CoreSchema --> SchemaSerializer["SchemaSerializer (pydantic-core)"]
    end
    
    subgraph "Phase 3: Execution"
        InputData["Input Data"] --> ValidatePython["SchemaValidator.validate_python()"]
        ValidatePython --> ValidatedObj["Validated Object"]
        ValidatedObj --> Serialize["SchemaSerializer.to_python() / to_json()"]
    end
```

Sources: [pydantic/_internal/_model_construction.py:87-135](), [pydantic/version.py:39-39]()

## Configuration and Versioning

### Configuration
Models are configured via `ConfigDict`, which controls behaviors such as `strict` mode, extra field handling (`extra`), and immutability (`frozen`) [docs/index.md:84-85]().

### Versioning
Pydantic checks the `pydantic-core` version at runtime to ensure compatibility between the Python package and the compiled Rust extension [pydantic/version.py:77-83]().
- **Current Pydantic Version**: `2.14.0b2` [pydantic/version.py:11-11]()
- **Required Core Version**: `2.49.0` [pydantic/version.py:22-22]()

Sources: [pydantic/version.py:11-83]()

## Development Infrastructure

The codebase uses modern Python packaging and tooling:
- **Build System**: `hatchling`
- **Dependency Management**: `uv` workspace integration
- **Linting & Formatting**: `ruff`
- **Testing**: `pytest`
- **Documentation**: `mkdocs` with the `material` theme and `mkdocstrings` [mkdocs.yml:6-10]()

Sources: [mkdocs.yml:6-10]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/extra/tweaks.css](docs/extra/tweaks.css)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/theme/main.html](docs/theme/main.html)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [release/README.md](release/README.md)
- [tests/conftest.py](tests/conftest.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document serves as the primary onboarding guide for newcomers joining the Pydantic codebase. It covers package installation options, optional extras, the local development workflow, Makefile automation tasks, and the repository layout. It bridges high-level user setup instructions with the underlying configuration files, dependency management systems (`uv`), and testing frameworks.

Sources: [pyproject.toml:1-216](), [docs/install.md:1-78](), [docs/contributing.md:1-165]()

---

## 1. Installation & Environment Setup

Pydantic can be installed via standard Python packaging tools like `pip` or `uv`, as well as through `conda`. Pydantic requires Python 3.10 or newer [pyproject.toml:45]() and relies on several core dependencies specified in `pyproject.toml` [pyproject.toml:46-52]():

* `pydantic-core`: The high-performance core validation and serialization engine written in Rust [docs/install.md:17]().
* `typing-extensions`: Backports of typing features for older Python versions [docs/install.md:18]().
* `annotated-types`: Reusable constraint types designed for `typing.Annotated` [docs/install.md:19]().
* `typing-inspection`: Runtime typing introspection utilities [docs/install.md:20]().

### Standard Installation

=== "pip"
    ```bash
    pip install pydantic
    ```

=== "uv"
    ```bash
    uv add pydantic
    ```

=== "conda"
    ```bash
    conda install pydantic -c conda-forge
    ```

### Optional Extras

Pydantic defines optional dependencies for specialized validation tasks [pyproject.toml:55-60](), [docs/install.md:31-37]():
* `email`: Enables robust email validation using the `email-validator` package.
* `timezone`: Installs the `tzdata` package to supply a fallback IANA time zone database on Windows systems.

To install Pydantic with optional extras [docs/install.md:40-56]():
```bash
pip install 'pydantic[email,timezone]'
# or using uv
uv add 'pydantic[email,timezone]'
```

Sources: [pyproject.toml:45-60](), [docs/install.md:1-78]()

---

## 2. Python-Rust Split & Workspace Architecture

Pydantic's high performance stems from a monorepo architecture combining a Python frontend package (`pydantic/`) with a Rust extension library (`pydantic-core/`). The project utilizes `uv` workspace configurations to manage these dependencies locally [pyproject.toml:204-216]().

```mermaid
graph TD
    UserCode["User Code"] --> BaseModel["BaseModel (pydantic/main.py)"]
    BaseModel --> GenerateSchema["Schema Generation (pydantic/_internal/_generate_schema.py)"]
    GenerateSchema --> CoreSchema["CoreSchema Dict Format"]
    CoreSchema --> PydanticCore["pydantic-core (Rust Engine)"]
    PydanticCore --> SchemaValidator["SchemaValidator Bindings"]
    PydanticCore --> SchemaSerializer["SchemaSerializer Bindings"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Architecture bridge from Python model definition down to the Rust `pydantic-core` execution engine.*

Sources: [pyproject.toml:204-216](), [docs/index.md:1-108]()

---

## 3. Contributing Workflow & Prerequisites

Contributing to Pydantic requires setting up a local development environment. Prerequisites include Python 3.10–3.14, `git`, `make`, `uv`, and a stable Rust toolchain [docs/contributing.md:56-65]().

### Setup Steps

1. Fork and clone the repository [docs/contributing.md:66-73]():
   ```bash
   git clone git@github.com:<your username>/pydantic.git
   cd pydantic
   ```
2. Install `uv` and pre-commit hooks [docs/contributing.md:75-80]():
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   uv tool install pre-commit
   ```
3. Run the installation Makefile target to sync dependencies and setup pre-commit hooks [Makefile:13-17](), [docs/contributing.md:83]():
   ```bash
   make install
   ```

Sources: [Makefile:13-17](), [docs/contributing.md:56-165]()

---

## 4. Makefile Development Tasks

The project root contains a `Makefile` that encapsulates common development, testing, linting, and building tasks [Makefile:1-148](). 

| Target | Description | Code Reference |
| :--- | :--- | :--- |
| `make install` | Syncs all workspace packages, test/lint groups, and pre-commit hooks | [Makefile:13-17]() |
| `make format` | Auto-formats Python files via Ruff and Rust files via Cargo | [Makefile:27-31]() |
| `make lint` | Runs Ruff checks and Rust linters | [Makefile:33-43]() |
| `make typecheck` | Executes type checking hooks via pre-commit | [Makefile:49-51]() |
| `make test` | Executes the test suite with coverage collection | [Makefile:73-75]() |
| `make testcov` | Generates HTML and LCOV coverage reports | [Makefile:81-86]() |
| `make docs` | Builds documentation via MkDocs in strict mode | [Makefile:131-133]() |
| `make clean` | Purges build artifacts, caches, and temporary files | [Makefile:110-130]() |

Sources: [Makefile:1-148]()

---

## 5. Repository Layout & Testing Infrastructure

The repository is structured into distinct directories handling source code, tests, documentation, and pre-commit configuration.

```mermaid
graph TD
    RepoRoot["Pydantic Repository Root"] --> PydanticPkg["pydantic/ (Python Frontend)"]
    RepoRoot --> PydanticCorePkg["pydantic-core/ (Rust Engine)"]
    RepoRoot --> TestsDir["tests/ (Pytest Suite)"]
    RepoRoot --> DocsDir["docs/ (MkDocs Material)"]
    RepoRoot --> PyProject["pyproject.toml (Build & Dependencies)"]
    RepoRoot --> MakefileTarget["Makefile (Automation Tasks)"]

    TestsDir --> Conftest["tests/conftest.py (Fixtures & Hooks)"]
    TestsDir --> MypyTests["tests/mypy/ (Type Checking Tests)"]
    TestsDir --> TypecheckingTests["tests/typechecking/ (Pyright/Pyrefly)"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Repository layout and testing infrastructure code entity map.*

### Testing Infrastructure

Tests are executed using `pytest` as configured in `pyproject.toml` [pyproject.toml:185-202]() and `tests/conftest.py` [tests/conftest.py:1-190](). Key test fixtures include:
* `create_module`: Dynamically writes, compiles, and loads temporary modules for test cases [tests/conftest.py:71-109]().
* `validate_json_schemas`: Automatically validates generated JSON schemas against the Draft 2020-12 specification during test execution [tests/conftest.py:173-190]().

Pre-commit configuration (.pre-commit-config.yaml) enforces formatting, YAML/TOML syntax checks, codespell, markdown linting, and local python/rust linting before commits are allowed [.pre-commit-config.yaml:1-54]().

Sources: [pyproject.toml:185-202](), [tests/conftest.py:1-190](), [.pre-commit-config.yaml:1-54]()

---

# Page: Why Pydantic

# Why Pydantic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/people/action.yml](.github/actions/people/action.yml)
- [.github/actions/people/people.py](.github/actions/people/people.py)
- [.github/actions/people/pylock.toml](.github/actions/people/pylock.toml)
- [.github/actions/people/requirements.in](.github/actions/people/requirements.in)
- [docs/help_with_pydantic.md](docs/help_with_pydantic.md)
- [docs/plugins/conversion_table.py](docs/plugins/conversion_table.py)
- [docs/plugins/main.py](docs/plugins/main.py)
- [docs/plugins/people.yml](docs/plugins/people.yml)
- [docs/pydantic_people.md](docs/pydantic_people.md)
- [docs/why.md](docs/why.md)
- [pydantic/_internal/_serializers.py](pydantic/_internal/_serializers.py)

</details>



## Purpose and Scope

This page documents the core motivations behind Pydantic, analyzing why it has become the standard data validation library for modern Python. It covers the architectural synergy between Python type hints and the high-performance Rust core (`pydantic-core`), comprehensive serialization and JSON schema generation capabilities, and the advanced MkDocs documentation plugins used to dynamically generate interactive conversion matrices and community contributor leaderboards (`docs/plugins/main.py`) [docs/plugins/main.py:41-78]().

---

## Type Hints Powering Schema Validation

Pydantic leverages standard Python [type hints](https://docs.python.org/3/glossary.html#term-type-hint) to define validation schemas [docs/why.md:7-15](). By utilizing built-in typing constructs alongside `Annotated` from the `typing` module, developers can declare complex constraints without learning a proprietary schema definition language [docs/why.md:16-48]().

```python
from typing import Annotated, Literal
from annotated_types import Gt
from pydantic import BaseModel

class Fruit(BaseModel):
    name: str
    color: Literal['red', 'green']
    weight: Annotated[float, Gt(0)]
    bazam: dict[str, list[tuple[int, bool, float]]]
```

This integration enables seamless interoperability with static analysis engines like `mypy` and `Pyright`, as well as modern IDEs (`PyCharm`, `VSCode`) [docs/why.md:12-14]().

```mermaid
title "TypeHintToValidationFlow"
graph TD
    A["UserPythonCode"] --> B["BaseModelSubclass"]
    B --> C["TypeHintParser"]
    C --> D["pydantic_core_schema"]
    D --> E["RustSchemaValidator"]
```

Sources: `docs/why.md:7-48()`, `docs/plugins/main.py:41-78()`

---

## Performance and the Rust Core Split

Pydantic achieves exceptional performance by delegating intensive data parsing, validation, and serialization routines to a compiled Rust extension package, `pydantic-core` [docs/why.md:52-58](). 

Rather than executing validation logic through standard interpreted Python dispatch loops, `pydantic-core` constructs optimized execution pipelines over input buffers, outperforming traditional pure-Python validation libraries by several orders of magnitude [docs/why.md:59-119](). Arbitrary types and complex structures are handled via `TypeAdapter`, which compiles validation schemas directly into low-level execution handlers [docs/why.md:101-113]().

```mermaid
title "ValidationEngineArchitecture"
graph TD
    subgraph PythonSpace
        A["BaseModel"] --> B["TypeAdapter"]
    end
    subgraph RustSpace
        B --> C["pydantic_core_SchemaValidator"]
        C --> D["src_validators_Dispatcher"]
        D --> E["FastPathByteParser"]
    end
```

Sources: `docs/why.md:52-126()`, `pydantic/_internal/_serializers.py:10-29()`

---

## Flexible Serialization Pipeline

Pydantic supports multi-target serialization modes, allowing models to be exported into standard Python data structures, JSON-compatible dictionaries, or raw JSON strings [docs/why.md:127-134](). Serialization options allow precise control over output structures via exclusion filters (`exclude_unset`, `exclude_defaults`, `exclude_none`, and explicit field sets) [docs/why.md:135-158]().

```mermaid
title "SerializationPipelineDataFlow"
graph LR
    A["BaseModelInstance"] --> B["model_dump"]
    A --> C["model_dump_json"]
    B --> D["PythonDictObjects"]
    B --> E["JsonablePythonDict"]
    C --> F["SerializedJsonString"]
```

Sources: `docs/why.md:127-162()`, `pydantic/_internal/_serializers.py:32-54()`

---

## Automated JSON Schema Generation

Every Pydantic model can automatically generate a compliant [JSON Schema](https://json-schema.org/), enabling self-documenting APIs and direct integration with OpenAPI specifications and downstream code-generation tooling [docs/why.md:163-193](). 

Sources: `docs/why.md:163-193()`

---

## Documentation Site Plugins and Conversion Tables

Pydantic’s documentation build pipeline utilizes custom MkDocs hooks located in `docs/plugins/main.py` [docs/plugins/main.py:41-78]() to transform raw documentation pages into rich, data-driven artifacts. 

### Conversion Table Generator

The conversion table plugin (`docs/plugins/conversion_table.py`) defines a structured `ConversionTable` and `Row` dataclass architecture [docs/plugins/conversion_table.py:23-57]() that parses `pydantic-core` schemas to render exhaustive type-coercion matrices directly into Markdown.

```python
@dataclass
class Row:
    field_type: type[Any] | str
    input_type: type[Any] | str
    python_input: bool = False
    json_input: bool = False
    strict: bool = False
    condition: str | None = None
    valid_examples: list[Any] | None = None
    invalid_examples: list[Any] | None = None
    core_schemas: list[type[CoreSchema]] | None = None
```

```mermaid
title "ConversionTablePipeline"
graph TD
    A["docs_plugins_conversion_table.py"] --> B["ConversionTableDataclass"]
    B --> C["RowObjectCollection"]
    C --> D["as_markdown_Serializer"]
    D --> E["MkDocsPageInsertion"]
```

Sources: `docs/plugins/main.py:68-69()`, `docs/plugins/conversion_table.py:23-90()`

---

## Community Contributor Integration ("Pydantic People")

Pydantic automatically tracks and publishes project contributors, maintainers, and top support experts via a dedicated GitHub GraphQL synchronization script (`.github/actions/people/people.py`) [docs/pydantic_people.md:36-41](). 

The script queries GitHub issues, pull requests, and discussions, serializing responses through strongly-typed Pydantic models [:.github/actions/people/people.py:153-214]() before writing out structured YAML data (`docs/plugins/people.yml`) [docs/plugins/people.yml:1-41]() which is subsequently injected into the `docs/pydantic_people.md` template [docs/pydantic_people.md:1-35]().

```mermaid
title "PydanticPeopleSyncPipeline"
graph TD
    A["GitHubGraphQLAPI"] --> B[".github_actions_people_people.py"]
    B --> C["Author_BaseModel"]
    C --> D["docs_plugins_people.yml"]
    D --> E["MkDocs_TemplateRenderer"]
    E --> F["docs_pydantic_people.md"]
```

Sources: `.github/actions/people/people.py:26-160()`, `docs/plugins/people.yml:1-41()`, `docs/pydantic_people.md:1-43()`

---

# Page: Core Model System

# Core Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/main.py](pydantic/main.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)

</details>



The Core Model System is the foundation of Pydantic, providing the `BaseModel` class [pydantic/main.py:136-136]() and its associated infrastructure for defining data models with validation and serialization capabilities. This system encompasses the model metaclass, field system, configuration mechanism, and the lifecycle from model definition to instantiation.

**Scope**: This document covers the fundamental model system components. For details on specific sub-topics, see the following child pages:
- [BaseModel](#2.1) — Methods, initialization, and construction patterns.
- [Field System](#2.2) — `Field` function, `FieldInfo`, and metadata.
- [Model Configuration](#2.3) — `ConfigDict` and `model_config` behavior.
- [Internal Architecture](#2.4) — `ModelMetaclass`, schema compilation, and lifecycle.

## System Overview

The Core Model System consists of four primary layers working together to transform Python class definitions into high-performance validation engines powered by `pydantic-core`.

### Model Entity Mapping
The following diagram bridges the natural language concepts of the model system to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Def["Model Definition"]
        Proc["Metaclass Processing"]
        Runtime["Runtime Validation"]
        Output["Data Output"]
    end

    subgraph "Code Entity Space"
        BM["BaseModel<br/>pydantic/main.py"]
        MMC["ModelMetaclass<br/>pydantic/_internal/_model_construction.py"]
        SV["SchemaValidator<br/>pydantic_core"]
        SS["SchemaSerializer<br/>pydantic_core"]
    end

    Def --- BM
    Proc --- MMC
    Runtime --- SV
    Output --- SS
```

**Key Components**:
- **`BaseModel`**: The primary user-facing base class for all Pydantic models [pydantic/main.py:136-136]().
- **`ModelMetaclass`**: Orchestrates field collection, decorators, and schema compilation [pydantic/_internal/_model_construction.py:87-88]().
- **`ConfigDict`**: Defines model-wide configuration and behavior options [pydantic/main.py:53-53]().

Sources: [pydantic/main.py:53-136](), [pydantic/_internal/_model_construction.py:87-88]()

## BaseModel Class Structure

`BaseModel` provides the interface for validation, serialization, copying, and programmatic construction. It maintains several internal attributes (prefixed with `__pydantic_`) that store compiled validation logic and metadata.

### Core Model Attributes
| Attribute | Type | Description |
|-----------|------|-------------|
| `model_config` | `ConfigDict` | Model-wide configuration dictionary. |
| `__pydantic_fields__` | `dict[str, FieldInfo]` | Metadata for all defined model fields. |
| `__pydantic_validator__` | `SchemaValidator` | The compiled Rust-based validation engine. |
| `__pydantic_serializer__` | `SchemaSerializer` | The compiled Rust-based serialization engine. |
| `__pydantic_core_schema__` | `CoreSchema` | The intermediate core schema representation. |

### Model Lifecycle
The lifecycle of a model spans from class definition time via metaclass processing to runtime instantiation and validation.

```mermaid
sequenceDiagram
    participant MMC as ModelMetaclass
    participant CF as collect_model_fields
    participant GS as GenerateSchema
    participant SV as SchemaValidator
    participant BM as BaseModel Instance

    Note over MMC, CF: Class Definition Time
    MMC->>CF: "Extract annotations and Field()"
    CF-->>MMC: "dict[str, FieldInfo]"
    MMC->>GS: "generate_schema(cls)"
    GS-->>MMC: "CoreSchema dict"
    MMC->>SV: "init(CoreSchema)"
    
    Note over BM, SV: Runtime
    BM->>SV: "validate_python(data)"
    SV-->>BM: "Validated __dict__"
```

For details on initialization and methods like `model_validate`, `model_dump`, and `create_model`, see [BaseModel](#2.1).

Sources: [pydantic/main.py:136-157](), [pydantic/_internal/_model_construction.py:87-162]()

## Field System

Fields are the individual attributes of Pydantic models, defined using standard type annotations optionally wrapped with the `Field()` function or `Annotated` metadata.

- **`FieldInfo`**: The internal container holding field metadata, default values, constraints, and alias definitions.
- **`Field()`**: The primary user-facing function used to configure `FieldInfo` instances.
- **Private Attributes**: Defined using `PrivateAttr` [tests/test_private_attributes.py:16-16]() or leading underscores, these are excluded from standard model fields and validation payloads.

For details on aliases (`AliasPath`, `AliasChoices`), constraints, metadata, and `PrivateAttr`, see [Field System](#2.2).

Sources: [tests/test_private_attributes.py:16-16](), [tests/test_construction.py:7-7]()

## Model Configuration

Configuration allows fine-grained control over model behavior, such as handling extra fields, enforcing immutability (`frozen`), or configuring alias generators.

- **`ConfigDict`**: A TypedDict defining all available configuration keys and their expected types.
- **`ConfigWrapper`**: An internal utility used by `ModelMetaclass` to merge and normalize configuration across inheritance hierarchies [pydantic/_internal/_model_construction.py:119-119]().

For a complete breakdown of configuration options and inheritance rules, see [Model Configuration](#2.3).

Sources: [pydantic/_internal/_model_construction.py:119-119]()

## Internal Architecture

The internal machinery of Pydantic bridges Python class definitions and the high-performance `pydantic-core` Rust engine.

1. **Metaclass Orchestration**: `ModelMetaclass` intercepts class creation to inspect namespaces and trigger schema building [pydantic/_internal/_model_construction.py:87-133]().
2. **Field Collection**: Parses type annotations and resolves `FieldInfo` objects [pydantic/_internal/_model_construction.py:117-125]().
3. **Namespace Resolution**: Managed via `NsResolver` to handle forward references and deferred evaluation [pydantic/_internal/_model_construction.py:39-39]().
4. **Mock Validation/Serialization**: Temporary mock validators are assigned during circular or deferred model builds until `model_rebuild()` is invoked [pydantic/_internal/_model_construction.py:38-38]().

For a deep dive into the internal compilation architecture and metaclass execution flow, see [Internal Architecture](#2.4).

Sources: [pydantic/_internal/_model_construction.py:38-133]()

---

# Page: BaseModel

# BaseModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/_internal/_signature.py](pydantic/_internal/_signature.py)
- [pydantic/main.py](pydantic/main.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_model_signature.py](tests/test_model_signature.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for `BaseModel`, the fundamental class underlying all data models in Pydantic. It covers the metaclass architecture (`ModelMetaclass`), instance initialization, validation pipelines (`model_validate`, `model_validate_json`), serialization (`model_dump`, `model_dump_json`), alternative construction and rebuilding patterns (`model_construct`, `create_model`, `model_rebuild`), attribute assignment handlers, and frozen model enforcement.

Sources: [pydantic/main.py:1-157](), [pydantic/_internal/_model_construction.py:87-162]()

---

## Overview and Code Entity Mapping

`BaseModel` acts as the root class for user-defined schemas, combining Python class mechanics with high-performance validation powered by `pydantic-core`. 

The following diagram bridges the natural language concepts of model execution to their concrete code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelDef["Model Definition"]
        Validation["Input Validation"]
        Serialization["Model Serialization"]
        Construction["Alternative Construction"]
    end

    subgraph "Code Entity Space"
        ModelMetaclass["ModelMetaclass (_model_construction.py:87)"]
        BaseModel["BaseModel class (main.py:136)"]
        SchemaVal["SchemaValidator (pydantic-core)"]
        SchemaSer["SchemaSerializer (pydantic-core)"]
        ModelConstruct["model_construct() (main.py:316)"]
        CreateModal["create_model() (main.py:1035)"]
    end

    ModelDef --> ModelMetaclass
    ModelDef --> BaseModel
    Validation --> SchemaVal
    Serialization --> SchemaSer
    Construction --> ModelConstruct
    Construction --> CreateModal
```
Sources: [pydantic/main.py:136-157](), [pydantic/_internal/_model_construction.py:87-162]()

---

## Metaclass Architecture and Field Collection

All Pydantic models use `ModelMetaclass` [pydantic/_internal/_model_construction.py:87-162]() as their metaclass. When a user defines a subclass of `BaseModel`, `ModelMetaclass.__new__` intercepts class creation to execute schema compilation, decorator binding, and namespace inspection.

```mermaid
graph TD
    SubClass["User Subclass of BaseModel"] --> MetaNew["ModelMetaclass.__new__()"]
    MetaNew --> CollectBases["_collect_bases_data()"]
    CollectBases --> ConfigWrap["ConfigWrapper.for_model()"]
    ConfigWrap --> InspectNS["inspect_namespace()"]
    InspectNS --> CollectFields["collect_model_fields()"]
    CollectFields --> Decorators["DecoratorInfos.build()"]
    Decorators --> CoreSchema["GenerateSchema.generate_schema()"]
    CoreSchema --> SchemaVal["create_schema_validator()"]
    SchemaVal --> FinalClass["Compiled BaseModel Subclass"]
```
Sources: [pydantic/_internal/_model_construction.py:87-162](), [pydantic/_internal/_fields.py:224-432]()

### Namespace and Attribute Interception

`ModelMetaclass` uses `_ModelNamespaceDict` [pydantic/_internal/_model_construction.py:57-70]() to intercept attribute assignments during class definition, warning developers if a newly assigned attribute overrides an existing Pydantic decorator proxy.

Sources: [pydantic/_internal/_model_construction.py:57-70]()

---

## Instance Initialization and Validation

When an instance of a `BaseModel` subclass is created via `__init__`, Pydantic passes input arguments to the underlying compiled `SchemaValidator` (`__pydantic_validator__`).

```mermaid
graph LR
    Init["Model(**kwargs)"] --> ValPy["__pydantic_validator__.validate_python()"]
    ValPy --> RustCore["pydantic-core Rust Engine"]
    RustCore --> PostInit["model_post_init()"]
    PostInit --> Instance["Initialized BaseModel Instance"]
```
Sources: [pydantic/main.py:136-157](), [pydantic/_internal/_model_construction.py:87-162]()

### Alternative Validation Methods

In addition to standard instantiation, `BaseModel` exposes several validation classmethods:

| Method | Purpose | Input Type | Source Reference |
|--------|---------|------------|------------------|
| `model_validate()` | Validates an arbitrary Python object against the model schema. | `Any` | [pydantic/main.py:691-738]() |
| `model_validate_json()` | Parses and validates a JSON string or bytes payload. | `str \| bytes` | [pydantic/main.py:740-782]() |
| `model_validate_strings()` | Validates inputs while coercing string-representations. | `Any` | [pydantic/main.py:784-819]() |

Sources: [pydantic/main.py:691-819]()

---

## Serialization Pipeline

Exporting model data is handled by high-performance methods backed by `pydantic-core`'s `SchemaSerializer`.

```mermaid
graph TD
    DumpCall["model.model_dump() / model_dump_json()"] --> FieldSer["Field Serializers (@field_serializer)"]
    FieldSer --> CoreSer["__pydantic_serializer__ (pydantic-core)"]
    CoreSer --> ModelSer["Model Serializers (@model_serializer)"]
    ModelSer --> Output["Python Dict or JSON String"]
```
Sources: [pydantic/main.py:431-557]()

- **`model_dump()`**: Serializes the model instance into a standard Python dictionary, supporting filtering via `include` and `exclude` parameters [pydantic/main.py:431-492]().
- **`model_dump_json()`**: Directly serializes the model instance into a JSON string using the Rust-based serializer for maximum throughput [pydantic/main.py:494-557]().

Sources: [pydantic/main.py:431-557]()

---

## Alternative Construction Patterns

### Trusted Construction with `model_construct`

`model_construct()` allows instantiation of a model without running validation checks [pydantic/main.py:316-395](). This is useful when performance is critical and input data is guaranteed to be valid (e.g., loaded directly from an internal database).

```mermaid
graph TD
    Construct["Model.model_construct(**values)"] --> ProcessAlias["Map Field Aliases"]
    ProcessAlias --> SetDefaults["Apply Default Values for Missing Fields"]
    SetDefaults --> AssignDict["Populate model.__dict__ Directly"]
    AssignDict --> ExtraCheck["Populate __pydantic_extra__ if extra='allow'"]
    ExtraCheck --> PostInit["Execute model_post_init(None)"]
    PostInit --> Instance["Raw Model Instance"]
```
Sources: [pydantic/main.py:316-395](), [tests/test_construction.py:15-21]()

### Dynamic Model Creation with `create_model`

The `create_model()` utility function allows dynamic generation of `BaseModel` subclasses at runtime [pydantic/main.py:1035-1193]().

```python
from pydantic import create_model

DynamicModel = create_model(
    'DynamicModel',
    field_a=(str, ...),
    field_b=(int, 42)
)
```
Sources: [pydantic/main.py:1035-1193](), [tests/test_create_model.py:21-27]()

---

## Schema Generation and Model Rebuilding

### JSON Schema Generation

`model_json_schema()` builds a JSON Schema (Draft 2020-12 compliant) representing the model structure by invoking `model_json_schema` [pydantic/main.py:559-596]() and `GenerateJsonSchema` [pydantic/json_schema.py]().

Sources: [pydantic/main.py:559-596]()

### Model Rebuilding with `model_rebuild`

When models rely on forward references or circular dependencies, `model_rebuild()` re-evaluates type annotations and finalizes core schemas [pydantic/main.py:630-689](). Rebuild operations are serialized across threads using a reentrant lock `_rebuild_lock` [pydantic/main.py:83-93]().

```mermaid
graph TD
    CallRebuild["Model.model_rebuild(force=False)"] --> LockAcquire["Acquire _rebuild_lock (threading.RLock)"]
    LockAcquire --> CheckComplete["Check __pydantic_complete__"]
    CheckComplete -->|"Incomplete or Force"| ClearSchema["Purge Cached Validators/Serializers"]
    ClearSchema --> ResolveNS["Resolve Parent Namespace (_namespace_utils)"]
    ResolveNS --> RebuildFields["rebuild_model_fields()"]
    RebuildFields --> GenSchema["Generate New CoreSchema"]
    GenSchema --> SetComplete["Set __pydantic_complete__ = True"]
```
Sources: [pydantic/main.py:83-93](), [pydantic/main.py:630-689](), [pydantic/_internal/_model_construction.py:553-651]()

---

## Attribute Access, Mutation, and Frozen Models

Model attribute assignment is managed by custom handlers mapped in `_SIMPLE_SETATTR_HANDLERS` [pydantic/main.py:127-133]().

```mermaid
graph TD
    SetAttr["model.field = value"] --> CheckFrozen["_check_frozen(model_cls, name, value)"]
    CheckFrozen -->|"Frozen Model / Field"| RaiseErr["Raise ValidationError (frozen_instance / frozen_field)"]
    CheckFrozen -->|"Mutable"| LookupHandler["Lookup Handler in __pydantic_setattr_handlers__"]
    LookupHandler -->|"model_field"| AssignField["_model_field_setattr_handler()"]
    LookupHandler -->|"validate_assignment"| ValAssign["model.__pydantic_validator__.validate_assignment()"]
    LookupHandler -->|"private"| AssignPrivate["_private_setattr_handler()"]
```
Sources: [pydantic/main.py:82-133]()

- **Frozen Models**: When `frozen=True` is configured in `model_config` or specified on an individual field via `Field(frozen=True)`, `_check_frozen` intercepts modifications and raises a `ValidationError` [pydantic/main.py:82-106]().

Sources: [pydantic/main.py:82-133]()

---

## Summary of Key Attributes

| Attribute Name | Type | Description |
|----------------|------|-------------|
| `__pydantic_validator__` | `SchemaValidator` | Rust-backed validator instance [pydantic/main.py:143]() |
| `__pydantic_serializer__` | `SchemaSerializer` | Rust-backed serializer instance [pydantic/main.py:142]() |
| `__pydantic_core_schema__` | `CoreSchema` | Compiled internal core schema dictionary [pydantic/main.py:131]() |
| `__pydantic_fields_set__` | `set[str]` | Tracks field names explicitly initialized by the caller [pydantic/main.py:150]() |
| `__pydantic_extra__` | `dict[str, Any]` | Stores extra attributes when `extra='allow'` [pydantic/main.py:148-149]() |
| `__pydantic_private__` | `dict[str, Any]` | Stores internal private attribute values [pydantic/main.py:151]() |

Sources: [pydantic/main.py:131-151]()

---

# Page: Field System

# Field System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/aliases.md](docs/api/aliases.md)
- [docs/api/fields.md](docs/api/fields.md)
- [docs/concepts/alias.md](docs/concepts/alias.md)
- [docs/errors/usage_errors.md](docs/errors/usage_errors.md)
- [pydantic/alias_generators.py](pydantic/alias_generators.py)
- [pydantic/aliases.py](pydantic/aliases.py)
- [pydantic/errors.py](pydantic/errors.py)
- [pydantic/fields.py](pydantic/fields.py)
- [pydantic/types.py](pydantic/types.py)
- [pydantic/validators.py](pydantic/validators.py)
- [tests/test_aliases.py](tests/test_aliases.py)
- [tests/test_types.py](tests/test_types.py)

</details>



This page documents Pydantic's field definition system, detailing how model fields are defined, configured, and stored via the [`Field`][pydantic.fields.Field] function and the [`FieldInfo`][pydantic.fields.FieldInfo] class. It covers constraint mapping, metadata collection through [`Annotated`](https://docs.python.org/3/library/typing.html#typing.Annotated), advanced alias resolution (`AliasPath`, `AliasChoices`, `AliasGenerator`), built-in alias conversion helpers (`to_camel`, `to_pascal`, `to_snake`), default validation behavior (`validate_default`), and private attributes (`PrivateAttr`).

For configuration parameters affecting fields, see [Model Configuration](#2.3). For core schema compilation from fields, see [Core Schema Generation](#5.1).

---

## 1. Field Definition Architecture & Core Entities

The field system bridges high-level user declarations (such as type annotations and `Field()` calls) to structured internal representations used during schema compilation. 

### Natural Language to Code Entity Space

```mermaid
graph TD
    UserFieldDefinition[""User Field Definition<br/>x: int = Field(gt=0, alias='X')""] --> UserAPI[""User-Facing Function<br/>pydantic.fields.Field()""]
    UserAPI --> Container[""Internal Metadata Container<br/>pydantic.fields.FieldInfo""]
    
    AnnotatedType[""Annotated Type<br/>Annotated[int, Gt(0)]""] --> AnnotationParser[""Annotation Introspection<br/>pydantic._internal._fields.from_annotation()""]
    AnnotationParser --> Container
    
    Container --> MergeEngine[""Metadata & Constraint Merger<br/>FieldInfo._construct()""]
    MergeEngine --> SchemaCompiler[""Core Schema Compiler<br/>pydantic._internal._generate_schema""]
```

Sources: [pydantic/fields.py:97-207](), [pydantic/fields.py:917-1044](), [pydantic/_internal/_fields.py:1-150]()

---

## 2. The `Field()` Function and `FieldInfo` Class

[`Field()`][pydantic.fields.Field] is a convenience factory function that instantiates [`FieldInfo`][pydantic.fields.FieldInfo]. Whether a field is defined with an explicit `Field()` call or a bare annotation, Pydantic normalizes every field into a `FieldInfo` instance stored in `BaseModel.model_fields`.

### Field Creation Pathways

```mermaid
graph TD
    BareAnnotation[""Bare Type Annotation<br/>x: int""] --> FromAnnot[""FieldInfo.from_annotation()<br/>[pydantic/fields.py:493-550]""]
    AssignedValue[""Assigned Default or Field()<br/>x: int = Field(gt=0)""] --> FromAttr[""FieldInfo.from_annotated_attribute()<br/>[pydantic/fields.py:553-651]""]
    AnnotatedWrapper[""Annotated Wrapper<br/>Annotated[int, Field(), Metadata()]""] --> Construct[""FieldInfo._construct()<br/>[pydantic/fields.py:653-743]""]
    
    FromAnnot --> FinalFieldInfo[""Finalized FieldInfo Instance""]
    FromAttr --> FinalFieldInfo
    Construct --> FinalFieldInfo
```

Sources: [pydantic/fields.py:493-743]()

### `FieldInfo` Attribute Categories

| Category | Attributes | Purpose |
|----------|-----------|---------|
| **Type & Defaults** | `annotation`, `default`, `default_factory` | Defines expected types, static defaults, or dynamic default factories. |
| **Aliasing** | `alias`, `validation_alias`, `serialization_alias`, `alias_priority` | Controls alternative names used for dictionary keys and input/output mapping. |
| **Documentation** | `title`, `description`, `examples`, `field_title_generator` | Populates JSON Schema metadata. |
| **Validation Flags** | `validate_default`, `discriminator`, `fail_fast`, `strict` | Governs validation runtime execution rules. |
| **Serialization** | `exclude`, `exclude_if`, `json_schema_extra` | Controls output serialization behavior. |
| **Metadata List** | `metadata` | Holds constraint instances (e.g., from `annotated_types`) and custom metadata. |

Sources: [pydantic/fields.py:107-207]()

---

## 3. Constraints and Metadata Integration

Constraints passed to `Field()` keyword arguments or embedded via `Annotated` are translated into constraint metadata objects stored within `FieldInfo.metadata`.

```mermaid
graph LR
    FieldKwargs[""Field(gt=0, le=10, min_length=2)<br/>[pydantic/fields.py:917-1044]""] --> LookupDict[""Metadata Lookup Mapping<br/>[pydantic/fields.py:210-226]""]
    LookupDict --> AnnotatedTypes[""annotated_types Classes<br/>annotated_types.Gt(0)<br/>annotated_types.Le(10)<br/>annotated_types.MinLen(2)""]
    AnnotatedTypes --> MetadataList[""FieldInfo.metadata List<br/>[pydantic/fields.py:137-142]""]
```

Sources: [pydantic/fields.py:210-226](), [pydantic/fields.py:838-899]()

---

## 4. Aliases, `AliasPath`, `AliasChoices`, and Alias Generators

Pydantic provides robust aliasing mechanisms to handle payloads whose key structures differ from internal model attribute names.

### Alias Components

- **`AliasPath`**: Represents a nested sequence of keys or indices for deep payload extraction (`[pydantic/aliases.py:15-53]()`).
- **`AliasChoices`**: Provides an ordered list of candidate validation aliases, trying each until a match succeeds (`[pydantic/aliases.py:56-85]()`).
- **`AliasGenerator`**: Encapsulates callables for generating `alias`, `validation_alias`, and `serialization_alias` dynamically (`[pydantic/aliases.py:87-136]()`).

```mermaid
graph TD
    InputData[""Input Payload Dictionary<br/>{'names': ['John', 'Doe']}""] --> AliasPathCheck[""AliasPath('names', 0)<br/>[pydantic/aliases.py:38-53]""]
    AliasPathCheck --> FieldValue[""Extracted Model Field Value<br/>first_name = 'John'""]
    
    PayloadChoice[""Input Payload Dictionary<br/>{'fname': 'John'}""] --> AliasChoicesCheck[""AliasChoices('first_name', 'fname')<br/>[pydantic/aliases.py:56-85]""]
    AliasChoicesCheck --> FieldValueChoice[""Extracted Model Field Value<br/>first_name = 'John'""]
```

Sources: [pydantic/aliases.py:15-136](), [docs/concepts/alias.md:16-98]()

### Built-in Alias Generators

Pydantic supplies conversion helpers in `pydantic.alias_generators` to automatically transform `snake_case` model attributes into standard external naming conventions:

- `to_pascal(snake)`: Converts `snake_case` to `PascalCase` (`[pydantic/alias_generators.py:12-23]()`).
- `to_camel(snake)`: Converts `snake_case` to `camelCase` (`[pydantic/alias_generators.py:25-41]()`).
- `to_snake(camel)`: Converts `PascalCase`, `camelCase`, or `kebab-case` to `snake_case` (`[pydantic/alias_generators.py:43-62]()`).

Sources: [pydantic/alias_generators.py:1-62](), [docs/concepts/alias.md:99-170]()

---

## 5. Default Validation (`validate_default`)

By default, static default values (`default=...`) or dynamic default factories (`default_factory=...`) bypass validation checks when an input field is missing from the payload. 

Setting `validate_default=True` on `Field()` forces Pydantic's underlying core schema validator to run validation logic against the assigned default or factory output.

```mermaid
graph TD
    ModelInst[""Model Initialization without Field<br/>Model()""] --> CheckValidateDefault[""Is validate_default=True?<br/>[pydantic/fields.py:83]""]
    CheckValidateDefault -- Yes --> RunValidator[""Run Schema Validator on Default Value<br/>pydantic_core.SchemaValidator""]
    CheckValidateDefault -- No --> AssignDefault[""Assign Default Value Directly Without Validation""]
    RunValidator --> FinalValue[""Initialized Model Field""]
    AssignDefault --> FinalValue
```

Sources: [pydantic/fields.py:83](), [tests/test_types.py:217-230]()

---

## 6. Private Attributes (`PrivateAttr`)

Attributes prefixed with an underscore or explicitly marked with `PrivateAttr` are treated as private instance attributes rather than public model fields.

- Defined via `PrivateAttr(default=...)` or `PrivateAttr(default_factory=...)` (`[pydantic/fields.py:38]()`).
- Stored in the model's `__private_attributes__` mapping during metaclass construction.
- Instantiated into `__pydantic_private__` dictionary at runtime.
- Excluded from standard model dumps (`model_dump()`) and JSON schema generation.

Sources: [pydantic/fields.py:38](), [docs/api/fields.md:1-17]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/config.md](docs/api/config.md)
- [pydantic/_internal/_config.py](pydantic/_internal/_config.py)
- [pydantic/config.py](pydantic/config.py)
- [pydantic/deprecated/config.py](pydantic/deprecated/config.py)
- [tests/test_config.py](tests/test_config.py)

</details>



## Purpose and Scope

This page documents Pydantic's model configuration system, which controls validation, serialization, and runtime behavior of models through the `ConfigDict` TypedDict [pydantic/config.py:34-35]() and the `model_config` class attribute [pydantic/_internal/_config.py:161](). Configuration settings apply to `BaseModel` subclasses and Pydantic dataclasses.

For field-level configuration, see [Field System](#2.2). For validator and serializer configuration, see [Validators](#4.1) and [Serializers](#4.2).

---

## Core Components

The configuration system consists of three primary components that work together to control model behavior.

### ConfigDict TypedDict

`ConfigDict` is a `TypedDict` defined in `pydantic/config.py` that lists all available configuration options [pydantic/config.py:34-35](). It serves as both a type hint and runtime dictionary for configuration values.

Title: "ConfigDict and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
    V_NL["Validation Rules"]
    S_NL["Serialization Rules"]
    B_NL["Model Behavior"]
    end

    subgraph "Code Entity Space"
    CDict["ConfigDict"]
    
    ValidationOpts["Validation Options<br/>'strict', 'validate_assignment',<br/>'validate_default', 'extra'"]
    SerializationOpts["Serialization Options<br/>'use_enum_values',<br/>'ser_json_timedelta'"]
    BehaviorOpts["Behavior Options<br/>'frozen', 'protected_namespaces',<br/>'arbitrary_types_allowed'"]
    GeneratorOpts["Generator Options<br/>'alias_generator',<br/>'field_title_generator'"]
    
    CDict --- ValidationOpts
    CDict --- SerializationOpts
    CDict --- BehaviorOpts
    CDict --- GeneratorOpts
    
    ValidationOpts --> CWrap["ConfigWrapper"]
    SerializationOpts --> CWrap
    BehaviorOpts --> CWrap
    GeneratorOpts --> CWrap
    end

    V_NL -.-> ValidationOpts
    S_NL -.-> SerializationOpts
    B_NL -.-> BehaviorOpts
```

Sources: [pydantic/config.py:34-602](), [pydantic/_internal/_config.py:34-91]()

### model_config Class Attribute

Models specify configuration via the `model_config` class attribute, which accepts a `ConfigDict`. This attribute is extracted during model construction by the metaclass and handled via `ConfigWrapper.for_model()` [pydantic/_internal/_config.py:133-174]().

```python
class MyModel(BaseModel):
    model_config = ConfigDict(
        strict=True,
        frozen=True,
        extra='forbid'
    )
    
    name: str
```

Sources: [pydantic/config.py:34-35](), [pydantic/_internal/_config.py:125-174]()

### ConfigWrapper Internal Processor

`ConfigWrapper` is the internal class defined in `pydantic/_internal/_config.py` that processes and validates configuration [pydantic/_internal/_config.py:62-63](). It exposes configuration items as attributes for efficient access during schema generation and validation.

Title: "ConfigWrapper Processing Lifecycle"
```mermaid
graph LR
    subgraph "Input Processing"
    Raw["ConfigDict or<br/>Config class"] --> ForModel["ConfigWrapper.for_model()"]
    end

    subgraph "Internal Lifecycle"
    ForModel --> Prepare["prepare_config()"]
    Prepare --> Merge["Merge bases via<br/>model_config.update()"]
    Merge --> Final["ConfigWrapper Instance"]
    end

    subgraph "Downstream Consumption"
    Final --> GenSchema["GenerateSchema<br/>(Core Schema Build)"]
    Final --> CoreConfig["core_config()<br/>(pydantic-core)"]
    end
```

Sources: [pydantic/_internal/_config.py:29-174]()

---

## Configuration Inheritance

Configuration is inherited from base classes and can be overridden in subclasses. The inheritance follows Python's standard MRO (Method Resolution Order) implemented in `ConfigWrapper.for_model()` [pydantic/_internal/_config.py:133-174]().

1. **Base Merging**: Iterates through base classes (`bases`), extracting and updating configurations from `model_config` [pydantic/_internal/_config.py:155-158]().
2. **Namespace Extraction**: Inspects the class namespace for `model_config` or legacy `Config` classes [pydantic/_internal/_config.py:160-166]().
3. **Keyword Priority**: Options passed as class keyword arguments or kwargs take highest priority [pydantic/_internal/_config.py:170-172]().

Sources: [pydantic/_internal/_config.py:133-174]()

---

## Key Configuration Options

### Validation and Behavior

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `frozen` | `bool` | `False` | Whether models are faux-immutable; generates `__hash__` and prevents `__setattr__`. [pydantic/config.py:177-185]() |
| `extra` | `Literal['allow', 'ignore', 'forbid']` | `'ignore'` | Controls handling of extra fields. `'allow'` stores them in `__pydantic_extra__`. [pydantic/config.py:61-175]() |
| `validate_assignment` | `bool` | `False` | Whether to perform validation when an item is assigned to the model. [pydantic/config.py:319-335]() |
| `protected_namespaces` | `tuple[str \| Pattern, ...]` | `('model_',)` | Prevents name collisions with internal Pydantic methods. [pydantic/config.py:513-533]() |
| `alias_generator` | `Callable \| AliasGenerator` | `None` | A function or `AliasGenerator` to transform field names into aliases. [pydantic/config.py:419-440]() |

### Extra Field Handling

The `extra` configuration has three distinct modes affecting the model's `__pydantic_extra__` and validation [pydantic/config.py:61-175]():

Title: "Extra Field Validation Flow"
```mermaid
graph TD
    Input["Input Data"] --> CheckExtra{extra setting?}
    
    CheckExtra -->|"'ignore'"| Ignore["Drop extra keys"]
    CheckExtra -->|"'forbid'"| Forbid["Raise ValidationError<br/>(type=extra_forbidden)"]
    CheckExtra -->|"'allow'"| Allow["Store in __pydantic_extra__"]
    
    Allow --> TypedExtra["Check __pydantic_extra__<br/>type annotation"]
```

Sources: [pydantic/config.py:61-175]()

---

## Internal Configuration Processing

### ConfigWrapper Implementation

`ConfigWrapper` uses `__slots__` for memory efficiency and attribute access [pydantic/_internal/_config.py:65](). 

- **`for_model`**: Class method that constructs a `ConfigWrapper` by combining parent configurations, namespace definitions, and keyword arguments [pydantic/_internal/_config.py:133-174]().
- **`core_config`**: Maps Pydantic configuration dictionary keys to pydantic-core `CoreConfig` counterparts using `_config_dict_to_core_config_key` [pydantic/_internal/_config.py:30-59]().

Sources: [pydantic/_internal/_config.py:29-189]()

### Namespace Protection

The `protected_namespaces` setting prevents users from defining fields that start with specific prefixes (defaulting to `model_`). This is enforced during model building and field collection to ensure internal Pydantic methods are not shadowed.

Sources: [pydantic/config.py:513-533](), [pydantic/_internal/_config.py:108]()

---

## Configuration Sources and Precedence

Configuration can be specified in multiple ways with a clear precedence order:

Title: "Configuration Precedence Hierarchy"
```mermaid
graph TB
    subgraph "Precedence (Low to High)"
    S1["1. Internal config_defaults"]
    S2["2. Parent model_config"]
    S3["3. Current model_config"]
    S4["4. Class Kwargs<br/>(e.g. class M(BaseModel, strict=True))"]
    S5["5. Runtime Overrides<br/>(e.g. model_validate(..., strict=True))"]
    end

    S1 --> S2 --> S3 --> S4 --> S5
```

Sources: [pydantic/_internal/_config.py:133-174](), [pydantic/config.py:155-174]()

---

## Configuration in Dataclasses

Pydantic dataclasses support configuration via the `__pydantic_config__` attribute or directly through the `@dataclass` decorator arguments [pydantic/dataclasses.py:100-120]().

```python
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

@dataclass(config=ConfigDict(str_to_lower=True))
class User:
    name: str
```

Internally, these are processed into a `ConfigWrapper` just like `BaseModel` to ensure consistent validation behavior.

Sources: [pydantic/dataclasses.py:100-120](), [pydantic/config.py:27-28]()

---

## Deprecated Configuration Patterns

V1-style class-based configuration (`class Config: ...`) is deprecated in favor of `ConfigDict` [pydantic/deprecated/config.py:29-35](). `ConfigWrapper` handles backward compatibility by checking for a legacy `Config` class and raising a `PydanticUserError` if both `Config` and `model_config` are present [pydantic/_internal/_config.py:160-164]().

Sources: [pydantic/_internal/_config.py:26](), [pydantic/_internal/_config.py:160-164](), [pydantic/deprecated/config.py:29-35]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_fields.py](pydantic/_internal/_fields.py)
- [pydantic/_internal/_generics.py](pydantic/_internal/_generics.py)
- [pydantic/_internal/_mock_val_ser.py](pydantic/_internal/_mock_val_ser.py)
- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/_internal/_namespace_utils.py](pydantic/_internal/_namespace_utils.py)
- [pydantic/_internal/_typing_extra.py](pydantic/_internal/_typing_extra.py)
- [pydantic/generics.py](pydantic/generics.py)
- [pydantic/main.py](pydantic/main.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_forward_ref.py](tests/test_forward_ref.py)
- [tests/test_freethreaded.py](tests/test_freethreaded.py)
- [tests/test_generics.py](tests/test_generics.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)
- [tests/test_typing.py](tests/test_typing.py)

</details>



## Purpose and Scope

This document details Pydantic's internal model construction architecture, focusing on `ModelMetaclass` [pydantic/_internal/_model_construction.py:88](), the field collection lifecycle, namespace management via `NsResolver` [pydantic/_internal/_namespace_utils.py](), core schema compilation, and the mock validator/serializer system for deferred builds [pydantic/_internal/_mock_val_ser.py](). It explains the mechanics of translating high-level Python class definitions into executable runtime structures powered by the Rust-based `pydantic-core` engine.

**Related Pages:**
- [BaseModel](../2.1/) - User-facing model API
- [Field System](../2.2/) - Field definitions and metadata
- [Model Configuration](../2.3/) - Configuration options
- [Core Schema Generation](../5.1/) - Schema generation details

Sources: `pydantic/_internal/_model_construction.py`, `pydantic/_internal/_namespace_utils.py`, `pydantic/_internal/_mock_val_ser.py`

---

## Architecture Overview

Pydantic maps user class definitions to native Rust execution structures (`SchemaValidator` and `SchemaSerializer`) through a pipeline managed by metaclasses and schema builders.

**Diagram: Pipeline from Natural Language Space to Code Entity Space**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCode["class MyModel(BaseModel):<br/>    x: int"]
    end

    subgraph "Code Entity Space"
        Metaclass["ModelMetaclass.__new__<br/>pydantic/_internal/_model_construction.py"]
        Namespace["inspect_namespace()<br/>pydantic/_internal/_model_construction.py"]
        Fields["collect_model_fields()<br/>pydantic/_internal/_fields.py"]
        Resolver["NsResolver<br/>pydantic/_internal/_namespace_utils.py"]
        Generator["GenerateSchema<br/>pydantic/_internal/_generate_schema.py"]
        CoreEngine["SchemaValidator / SchemaSerializer<br/>pydantic_core"]
    end

    UserCode --> Metaclass
    Metaclass --> Namespace
    Namespace --> Fields
    Fields --> Resolver
    Resolver --> Generator
    Generator --> CoreEngine
```

Sources: `pydantic/_internal/_model_construction.py`, `pydantic/_internal/_fields.py`, `pydantic/_internal/_namespace_utils.py`, `pydantic/_internal/_generate_schema.py`

---

## Metaclass System and `ModelMetaclass`

`ModelMetaclass` (inheriting from `ABCMeta`) acts as the central orchestrator during class creation [pydantic/_internal/_model_construction.py:88](). Whenever a subclass of `BaseModel` is defined, Python invokes `ModelMetaclass.__new__()` [pydantic/_internal/_model_construction.py:89]().

### Key Functions and Classes
- `ModelMetaclass.__new__()`: Intercepts class creation to resolve configuration, collect fields, build decorators, and generate the core schema [pydantic/_internal/_model_construction.py:89-162]().
- `_ModelNamespaceDict`: A subclass of `dict` that intercepts attribute assignments on model classes to detect and warn about overridden decorators [pydantic/_internal/_model_construction.py:57-70]().
- `ConfigWrapper.for_model()`: Resolves and merges configuration definitions across inheritance hierarchies [pydantic/_internal/_model_construction.py:119]().

Sources: `pydantic/_internal/_model_construction.py:57-133`

---

## Field Collection Lifecycle

Field collection transforms raw class annotations and default values into validated `FieldInfo` instances stored in `__pydantic_fields__`.

### Inspection and Collection Flow
1. **Namespace Inspection**: `inspect_namespace()` examines the raw class namespace dictionary, identifying explicit private attributes, ignored types, class variables, and potential field candidates [pydantic/_internal/_model_construction.py:120-125]().
2. **Protected Namespace Checks**: `_check_protected_namespaces()` ensures field names do not collide with reserved or protected base attributes [pydantic/_internal/_fields.py:109-150]().
3. **MRO Traversal**: `collect_model_fields()` traverses parent classes in MRO sequence to merge inherited fields [pydantic/_internal/_fields.py:30]().
4. **Alias & Docstring Application**: Alias generators and extracted docstrings are applied to individual `FieldInfo` objects [pydantic/_internal/_fields.py:152-180]().

**Diagram: Field Collection Lifecycle**

```mermaid
graph TD
    Start["ModelMetaclass.__new__()"] --> Inspect["inspect_namespace()<br/>_model_construction.py"]
    Inspect --> CheckNS["_check_protected_namespaces()<br/>_fields.py"]
    CheckNS --> Collect["collect_model_fields()<br/>_fields.py"]
    Collect --> ApplyAlias["_apply_alias_generator_to_field_info()<br/>_fields.py"]
    ApplyAlias --> FinalFields["model_fields dict populated"]
```

Sources: `pydantic/_internal/_model_construction.py:119-132`, `pydantic/_internal/_fields.py:30-180`

---

## Namespace Management with `NsResolver`

`NsResolver` manages scope and namespace resolution during schema compilation and type evaluation, particularly when dealing with forward references and string-based annotations [pydantic/_internal/_namespace_utils.py]().

- **Module and Local Resolution**: Captures module globals and parent frame locals to evaluate type annotations correctly [pydantic/_internal/_typing_extra.py:134-174]().
- **PEP 695 Support**: Handles modern generic type parameter syntax and deferred annotation evaluation [pydantic/_internal/_generics.py]().

Sources: `pydantic/_internal/_namespace_utils.py`, `pydantic/_internal/_typing_extra.py:134-174`

---

## Schema Compilation and Mock System

Once fields and namespaces are resolved, Pydantic builds a `CoreSchema` via `GenerateSchema` and compiles it into Rust-backed validators and serializers [pydantic/_internal/_generate_schema.py]().

### Deferred Builds and Mock Validators
When a model contains unresolved forward references (`PydanticUndefinedAnnotation`), immediate compilation fails. Pydantic handles this gracefully using the mock system [pydantic/_internal/_mock_val_ser.py]().

- `set_model_mocks()`: Assigns `MockCoreSchema` wrappers to `__pydantic_validator__` and `__pydantic_serializer__` when model building is incomplete [pydantic/_internal/_model_construction.py:38]().
- `model_rebuild()`: Triggers a rebuild of the model once missing annotations become available in the evaluation namespace [pydantic/main.py:653-685]().

**Diagram: Mock vs Real Validator Lifecycle in Code Space**

```mermaid
graph TB
    subgraph "Compilation Phase"
        Init["ModelMetaclass.__new__"] --> Complete{"Annotations Resolved?"}
        Complete -- No --> SetMocks["set_model_mocks()<br/>_mock_val_ser.py"]
        Complete -- Yes --> BuildSchema["GenerateSchema.generate_schema()<br/>_generate_schema.py"]
    end

    subgraph "Runtime Phase"
        SetMocks --> UserVal1["Model validation called"]
        UserVal1 --> RaiseError["Raises PydanticUserError<br/>Model not fully defined"]
        SetMocks --> RebuildCall["Model.model_rebuild() called"]
        RebuildCall --> Complete
        BuildSchema --> AttachRust["Instantiate SchemaValidator/Serializer<br/>pydantic_core"]
        AttachRust --> UserVal2["Model validation succeeds"]
    end
```

Sources: `pydantic/_internal/_model_construction.py:38-40`, `pydantic/_internal/_mock_val_ser.py`, `pydantic/_internal/_generate_schema.py`, `pydantic/main.py`

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/usage_errors.md](docs/errors/usage_errors.md)
- [pydantic/errors.py](pydantic/errors.py)
- [pydantic/fields.py](pydantic/fields.py)
- [pydantic/types.py](pydantic/types.py)
- [pydantic/validators.py](pydantic/validators.py)
- [tests/test_types.py](tests/test_types.py)

</details>



Pydantic's type system provides specialized types for data validation, offers constrainable versions of standard Python types, and implements network-related and other utility types. This document explains the architecture and components of Pydantic's type system, how to use built-in types, and how to extend the system with custom types.

For information about validation and serialization using these types, see [Validation and Serialization](#4). For details about the schema generation process, see [Schema Generation](#5).

## Type System Architecture

Pydantic's type system extends Python's built-in type system to provide additional validation capabilities. It consists of several key components:

### Type Hierarchy and Categorization
The following diagram maps high-level type categories to their primary implementation files and classes within the codebase.

```mermaid
graph TD
    subgraph "Pydantic Type System"
        CTypes["Constrained Types"] --> |extends| BaseTypes["Python Base Types"]
        NTypes["Network Types"] --> |extends| BaseTypes
        STypes["Special Types"] --> |extends| BaseTypes
        
        CTypes --> NumericTypes["Numeric Types\n(int, float, Decimal)"]
        CTypes --> StringTypes["String Types\n(str, bytes)"]
        CTypes --> CollectionTypes["Collection Types\n(list, set, frozenset)"]
        
        NTypes --> UrlTypes["URL Types\n(AnyUrl, HttpUrl, etc.)"]
        NTypes --> EmailTypes["Email Types\n(EmailStr, NameEmail)"]
        NTypes --> IpTypes["IP Types\n(IPvAnyAddress, etc.)"]
        NTypes --> DSNTypes["DSN Types\n(PostgresDsn, RedisDsn, etc.)"]
        
        STypes --> PathTypes["Path Types\n(FilePath, DirectoryPath)"]
        STypes --> SecretTypes["Secret Types\n(SecretStr, SecretBytes)"]
        STypes --> ImportStringType["ImportString Type"]
        STypes --> JsonType["Json Type"]
        
        TypeAdapter["TypeAdapter"] --> |uses| AllTypes["All Types"]
    end

    style CTypes stroke-dasharray: 5 5
    style NTypes stroke-dasharray: 5 5
    style STypes stroke-dasharray: 5 5

    %% Code Entity Mapping
    NumericTypes -.-> [pydantic/types.py:155-748]()
    StringTypes -.-> [pydantic/types.py:749-835]()
    UrlTypes -.-> [pydantic/networks.py:42-495]()
    EmailTypes -.-> [pydantic/networks.py:534-669]()
    TypeAdapter -.-> [pydantic/type_adapter.py:89-410]()
```

Sources: [pydantic/types.py:49-114](), [pydantic/networks.py:41-67](), [pydantic/type_adapter.py:89-110]()

## Core Type Concepts

### Constrained Types and Annotations

Pydantic supports two approaches for adding constraints to types:

1.  **Constrained Type Functions**: Legacy-style functions like `conint()`, `constr()`, and `conlist()` that return a type with metadata attached.
2.  **Annotated with Field Constraints**: The modern, recommended approach using Python's `Annotated` with `Field` or `annotated_types` metadata.

The transition from legacy functions to `Annotated` is handled internally by wrapping standard types with `Strict` or `annotated_types` metadata [pydantic/types.py:236-241]().

```mermaid
graph LR
    subgraph "Constraint Methods"
        ConstrainedFunctions["Constrained Type Functions\n(conint, constr, etc.)"]
        AnnotatedField["Annotated with Field Constraints"]
    end
    
    subgraph "Validation Flow"
        Input["Input Data"] --> TypeValidation["Type Validation"] --> ConstraintValidation["Constraint Validation"] --> ValidData["Valid Data"]
    end
    
    ConstrainedFunctions --> ConstraintValidation
    AnnotatedField --> ConstraintValidation
```

Sources: [pydantic/types.py:157-241](), [pydantic/types.py:690-748](), [pydantic/fields.py:99-142]()

### Strict Mode

Pydantic allows enforcing strict type checking using the `Strict` metadata class [pydantic/types.py:122-147](). When `strict=True`, Pydantic avoids type coercion (e.g., it won't convert a string "123" to an integer 123).

| Approach | Implementation |
| :--- | :--- |
| **Strict Metadata** | `Annotated[int, Strict()]` [pydantic/types.py:123-144]() |
| **Strict Aliases** | `StrictInt`, `StrictStr`, `StrictBool` [pydantic/types.py:51-88]() |
| **Field Level** | `Field(strict=True)` [pydantic/fields.py:71]() |

Sources: [pydantic/types.py:120-150](), [pydantic/fields.py:71]()

## Sub-Topic Overviews

### Built-in and Constrained Types
Covers standard Python types and their Pydantic counterparts. This includes numeric constraints (`gt`, `lt`, `multiple_of`), string constraints (`pattern`, `max_length`), and specialized types like `SecretStr` for sensitive data [pydantic/types.py:84-86]() and `ByteSize` for human-readable data sizes [pydantic/types.py:92]().
For details, see [Built-in and Constrained Types](#3.1).

### Network Types
Provides robust validation for internet-related data. This includes URL types and specialized variants like `PostgresDsn`, `RedisDsn`, as well as email validation via `EmailStr`, `NameEmail` [pydantic/types.py:63-63](), and IP address types.
For details, see [Network Types](#3.2).

### TypeAdapter
The `TypeAdapter` class [tests/test_types.py:90-90]() allows using Pydantic's validation and serialization logic on arbitrary types (like `list[int]` or `dict[str, Any]`) without requiring a `BaseModel` subclass.
For details, see [TypeAdapter](#3.3).

### Generics and Forward References
Explains how Pydantic handles generic models, `TypeVar` usage, forward reference resolution via `NsResolver`, `model_rebuild()`, and `PydanticUndefinedAnnotation` handling [pydantic/errors.py:104-126]().
For details, see [Generics and Forward References](#3.4).

### Annotated Metadata and Custom Types
Documents the extension points for the type system, including the `Annotated` pattern, custom type creation via `__get_pydantic_core_schema__`, the `PydanticMetadata` base class, and integration with `pydantic-core` schemas [pydantic/types.py:123-123]().
For details, see [Annotated Metadata and Custom Types](#3.5).

## System Integration Diagram

The following diagram illustrates how the type system interacts with the schema generation and validation engines.

```mermaid
graph TD
    subgraph "Input Space"
        UserAnnotation["Type Annotation\n(Annotated[int, Field(gt=0)])"]
    end

    subgraph "Pydantic Logic"
        GenerateSchema["GenerateSchema\n(pydantic/_internal/_generate_schema.py)"]
        TypeAdapter["TypeAdapter\n(pydantic/type_adapter.py)"]
    end

    subgraph "Core Engine (Rust/Python)"
        CoreSchema["CoreSchema Dict\n(pydantic_core.core_schema)"]
        Validator["SchemaValidator\n(pydantic_core)"]
    end

    UserAnnotation --> GenerateSchema
    UserAnnotation --> TypeAdapter
    GenerateSchema --> CoreSchema
    TypeAdapter --> CoreSchema
    CoreSchema --> Validator
```

Sources: [tests/test_types.py:90-90](), [pydantic/types.py:109-109]()

---

# Page: Built-in and Constrained Types

# Built-in and Constrained Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/standard_library_types.md](docs/api/standard_library_types.md)
- [docs/concepts/json_schema.md](docs/concepts/json_schema.md)
- [docs/errors/usage_errors.md](docs/errors/usage_errors.md)
- [pydantic-core/src/input/input_abstract.rs](pydantic-core/src/input/input_abstract.rs)
- [pydantic-core/src/input/input_json.rs](pydantic-core/src/input/input_json.rs)
- [pydantic-core/src/input/input_python.rs](pydantic-core/src/input/input_python.rs)
- [pydantic-core/src/input/input_string.rs](pydantic-core/src/input/input_string.rs)
- [pydantic-core/src/serializers/infer.rs](pydantic-core/src/serializers/infer.rs)
- [pydantic-core/src/serializers/ob_type.rs](pydantic-core/src/serializers/ob_type.rs)
- [pydantic/errors.py](pydantic/errors.py)
- [pydantic/fields.py](pydantic/fields.py)
- [pydantic/types.py](pydantic/types.py)
- [pydantic/validators.py](pydantic/validators.py)
- [tests/test_datetime.py](tests/test_datetime.py)
- [tests/test_types.py](tests/test_types.py)
- [tests/test_types_typeddict.py](tests/test_types_typeddict.py)

</details>



This page documents Pydantic's support for standard Python types, constrained type variants (`conint`, `constr`, `confloat`, `condecimal`, `conlist`, `conset`), specialized wrappers (`SecretStr`, `SecretBytes`, `ImportString`, `ByteSize`, `Json`), path type variants (`FilePath`, `DirectoryPath`, `NewPath`, `SocketPath`), and the underlying `annotated_types` integration.

Sources: [pydantic/types.py:1-116](), [docs/api/standard_library_types.md:1-20]()

## Overview: Built-in Type Support

Pydantic provides automatic validation and serialization support for standard Python types without requiring explicit configuration. When a field is annotated with a built-in type, Pydantic's schema generator [`_generate_schema.py`](pydantic/_internal/_generate_schema.py) compiles an appropriate core schema which is executed by `pydantic-core`.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        FieldAnnotation["Field Annotation<br/>x: int"]
        GenerateSchema["_generate_schema.py<br/>GenerateSchema.generate_schema()"]
        BuiltinHandlers["_generate_schema_inner()<br/>_list_schema(), _dict_schema()"]
        IntSchema["core_schema.int_schema()"]
        StrSchema["core_schema.str_schema()"]
        ListSchema["core_schema.list_schema()"]
        SchemaValidator["pydantic_core.SchemaValidator"]
    end
    
    FieldAnnotation --> GenerateSchema
    GenerateSchema --> BuiltinHandlers
    BuiltinHandlers --> IntSchema
    BuiltinHandlers --> StrSchema
    BuiltinHandlers --> ListSchema
    IntSchema --> SchemaValidator
    StrSchema --> SchemaValidator
    ListSchema --> SchemaValidator
```

**Diagram: Built-in Type Validation Pipeline**

Sources: [pydantic/_internal/_generate_schema.py:702-739](), [pydantic/_internal/_generate_schema.py:383-393]()

## Standard Type Categories

### Primitive Types

Pydantic validates primitive types with automatic type coercion in lax mode and strict validation when strict mode is enabled.

| Type | Validation Behavior | Schema Method |
|------|---------------------|---------------|
| `int` | Coerces from float, str, bool in lax mode | `core_schema.int_schema()` [pydantic/_internal/_generate_schema.py:1533-1694]() |
| `float` | Coerces from int, str in lax mode | `core_schema.float_schema()` [pydantic/_internal/_generate_schema.py:1533-1694]() |
| `str` | Coerces from bytes in lax mode | `core_schema.str_schema()` [pydantic/_internal/_generate_schema.py:1533-1694]() |
| `bytes` | Coerces from str in lax mode | `core_schema.bytes_schema()` [pydantic/_internal/_generate_schema.py:1533-1694]() |
| `bool` | Coerces from int, str in lax mode | `core_schema.bool_schema()` [pydantic/_internal/_generate_schema.py:1533-1694]() |

Sources: [pydantic/_internal/_generate_schema.py:1533-1694]()

### Collection Types

Pydantic supports standard Python collections with recursive element validation:

| Collection | Schema Generation Function | Core Schema |
|------------|----------------------------|-------------|
| `list[T]` | `_list_schema()` | `core_schema.list_schema(items_schema)` [pydantic/_internal/_generate_schema.py:383-393]() |
| `dict[K, V]` | `_dict_schema()` | `core_schema.dict_schema(keys, values)` [pydantic/_internal/_generate_schema.py:383-393]() |
| `set[T]` | `_set_schema()` | `core_schema.set_schema(items_schema)` [pydantic/_internal/_generate_schema.py:383-393]() |
| `tuple[T, ...]` | `_tuple_schema()` | `core_schema.tuple_schema([schemas])` [pydantic/_internal/_generate_schema.py:383-393]() |
| `frozenset[T]` | `_frozenset_schema()` | `core_schema.frozenset_schema(items_schema)` [pydantic/_internal/_generate_schema.py:383-393]() |

Sources: [pydantic/_internal/_generate_schema.py:383-393](), [pydantic/_internal/_generate_schema.py:131-160]()

## Constrained Types

Pydantic provides specialized factory functions and type annotations to enforce constraints on built-in types. These are defined in [pydantic/types.py]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        ConInt["conint()"]
        ConStr["constr()"]
        ConFloat["confloat()"]
        ConDecimal["condecimal()"]
        ConList["conlist()"]
        ConSet["conset()"]
        Annotated["typing.Annotated"]
        KnownMetadata["_known_annotated_metadata.py"]
        CoreSchema["core_schema"]
    end
    
    ConInt --> Annotated
    ConStr --> Annotated
    ConFloat --> Annotated
    ConDecimal --> Annotated
    ConList --> Annotated
    ConSet --> Annotated
    Annotated --> KnownMetadata
    KnownMetadata --> CoreSchema
```

**Diagram: Constrained Types Generation Flow**

Sources: [pydantic/types.py:155-241](), [pydantic/_internal/_known_annotated_metadata.py:106-144]()

### Constrained Integer, Float, and Decimal Types

* [`conint()`][pydantic.types.conint]: Generates an `Annotated[int, ...]` type supporting `strict`, `gt`, `ge`, `lt`, `le`, and `multiple_of` parameters [pydantic/types.py:157-241](). Predefined aliases include `PositiveInt`, `NegativeInt`, `NonNegativeInt`, `NonPositiveInt`, and `StrictInt` [pydantic/types.py:242-381]().
* [`confloat()`][pydantic.types.confloat]: Generates an `Annotated[float, ...]` type supporting `strict`, `gt`, `ge`, `lt`, `le`, `multiple_of`, and `allow_inf_nan` [pydantic/types.py:430-499](). Predefined aliases include `PositiveFloat`, `NegativeFloat`, `NonNegativeFloat`, `NonPositiveFloat`, and `FiniteFloat` [pydantic/types.py:500-580]().
* [`condecimal()`][pydantic.types.condecimal]: Generates an `Annotated[Decimal, ...]` type supporting precision constraints like `max_digits` and `decimal_places` alongside numeric bounds [pydantic/types.py:650-750]().

Sources: [pydantic/types.py:157-750]()

### Constrained String Types

* [`constr()`][pydantic.types.constr]: Generates an `Annotated[str, ...]` type supporting string length constraints (`min_length`, `max_length`), regex patterns (`pattern`), case transformations (`to_lower`, `to_upper`), and whitespace stripping (`strip_whitespace`) [pydantic/types.py:760-850]().
* [`StringConstraints`][pydantic.types.StringConstraints]: A declarative metadata class used inside `Annotated` to specify string constraints [pydantic/types.py:1100-1180]().

Sources: [pydantic/types.py:760-850](), [pydantic/types.py:1100-1180]()

### Constrained Collection Types (`conlist`, `conset`)

* [`conlist()`][pydantic.types.conlist]: Generates an `Annotated[list[T], ...]` type allowing constraints on collection length (`min_length`, `max_length`) and uniqueness (`unique_items`) [pydantic/types.py:900-980]().
* [`conset()`][pydantic.types.conset] and [`confrozenset()`][pydantic.types.confrozenset]: Generates constrained set types supporting `min_length` and `max_length` [pydantic/types.py:990-1060]().

Sources: [pydantic/types.py:900-1060]()

Sources: [pydantic/types.py:155-1060]()

## Specialized Wrappers and Types

### SecretStr and SecretBytes

`SecretStr` and `SecretBytes` inherit from `Secret[T]` [pydantic/types.py:1417-1517]() to prevent accidental exposure of sensitive information in logs, exceptions, and serialization outputs (`repr()` displays `**********`, and JSON dumps mask the value).

Sources: [pydantic/types.py:1417-1517]()

### ImportString

`ImportString` validates a string containing a dotted Python object path (e.g., `'math.cos'`) and imports it dynamically, returning the underlying Python object [pydantic/types.py:1305-1365]().

Sources: [pydantic/types.py:1305-1365]()

### Json Wrapper

The `Json` wrapper [pydantic/types.py:1368-1414]() parses an incoming JSON string and validates the decoded payload against a specified generic type parameter (e.g., `Json[list[int]]`).

Sources: [pydantic/types.py:1368-1414]()

### ByteSize

`ByteSize` is an `int` subclass [pydantic/types.py:1523-1583]() that parses human-readable memory size strings (such as `'10MB'`, `'2GiB'`, `'500KB'`) into integer byte values.

Sources: [pydantic/types.py:1523-1583]()

### Path Type Variants

Pydantic defines filesystem path types in [pydantic/types.py]():
* `FilePath`: Validates that a path exists and points to a file [pydantic/types.py:80-82]()
* `DirectoryPath`: Validates that a path exists and points to a directory [pydantic/types.py:80-82]()
* `NewPath`: Validates a path that may or may not exist yet [pydantic/types.py:80-82]()
* `SocketPath`: Validates Unix domain socket paths [pydantic/types.py:54]()

Sources: [pydantic/types.py:54-82]()

Sources: [pydantic/types.py:1305-1583]()

## Constraint Application and `annotated_types` Integration

Pydantic integrates deeply with the `annotated_types` library. Metadata classes like `annotated_types.Gt`, `annotated_types.MinLen`, and Pydantic's internal `Strict` and `StringConstraints` are processed during schema generation [pydantic/_internal/_known_annotated_metadata.py:106-334]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
        UserAnnotation["Annotated[int, Field(gt=0)]<br/>or Annotated[str, MinLen(2)]"]
    end

    subgraph "CodeEntitySpace"
    direction TB
        FieldInfo["fields.FieldInfo"]
        KnownMetadata["_known_annotated_metadata.py<br/>expand_grouped_metadata()"]
        ApplyMetadata["_known_annotated_metadata.py<br/>apply_known_metadata()"]
        CoreSchema["pydantic_core.core_schema"]
    end

    UserAnnotation --> FieldInfo
    FieldInfo --> KnownMetadata
    KnownMetadata --> ApplyMetadata
    ApplyMetadata --> CoreSchema
```

**Diagram: Metadata Parsing and Constraint Application Pipeline**

Sources: [pydantic/_internal/_known_annotated_metadata.py:106-144](), [pydantic/_internal/_known_annotated_metadata.py:169-334]()

Sources: [pydantic/_internal/_known_annotated_metadata.py:106-334]()

---

# Page: Network Types

# Network Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic-core/src/build_tools.rs](pydantic-core/src/build_tools.rs)
- [pydantic-core/src/validators/callable.rs](pydantic-core/src/validators/callable.rs)
- [pydantic-core/src/validators/complex.rs](pydantic-core/src/validators/complex.rs)
- [pydantic-core/src/validators/int.rs](pydantic-core/src/validators/int.rs)
- [pydantic-core/src/validators/string.rs](pydantic-core/src/validators/string.rs)
- [pydantic-core/src/validators/url.rs](pydantic-core/src/validators/url.rs)
- [pydantic/__init__.py](pydantic/__init__.py)
- [pydantic/color.py](pydantic/color.py)
- [pydantic/networks.py](pydantic/networks.py)
- [tests/test_color.py](tests/test_color.py)
- [tests/test_networks.py](tests/test_networks.py)
- [tests/test_types_payment_card_number.py](tests/test_types_payment_card_number.py)

</details>



The purpose of this page is to document Pydantic's specialized network types for validating and handling network-related data formats, including URLs, database connection strings (DSNs), email addresses, and IP address types. These types leverage `pydantic-core` for high-performance parsing and the Python standard library for IP address management.

## Core Network Types Overview

Pydantic categorizes network types based on their underlying data structure and validation requirements.

| Category | Key Types | Implementation Base |
| :--- | :--- | :--- |
| **URL Types** | `AnyUrl`, `HttpUrl`, `WebsocketUrl` | `_BaseUrl` wrapping `pydantic_core.Url` |
| **DSN Types** | `PostgresDsn`, `RedisDsn`, `MongoDsn` | `_BaseMultiHostUrl` wrapping `pydantic_core.MultiHostUrl` |
| **Email Types** | `EmailStr`, `NameEmail` | `email-validator` integration |
| **IP Types** | `IPvAnyAddress`, `IPvAnyInterface` | `ipaddress` standard library |

Sources: [pydantic/networks.py:41-67](), [pydantic/__init__.py:126-150]()

## URL Types Architecture

URL types are built using a wrapper pattern around `pydantic-core` primitives. `_BaseUrl` handles single-host URLs, while `_BaseMultiHostUrl` supports multiple hosts (e.g., for database clusters).

### URL Class Hierarchy

```mermaid
graph TD
    subgraph "Core Entities (pydantic_core)"
        CoreUrl["Url"]
        CoreMultiUrl["MultiHostUrl"]
    end

    subgraph "Pydantic Base Wrappers"
        BaseUrl["_BaseUrl"]
        BaseMultiUrl["_BaseMultiHostUrl"]
    end

    subgraph "Public URL Types"
        AnyUrl["AnyUrl"]
        HttpUrl["HttpUrl"]
        FileUrl["FileUrl"]
    end

    subgraph "Public DSN Types"
        PostgresDsn["PostgresDsn"]
        RedisDsn["RedisDsn"]
    end

    BaseUrl -->|"wraps"| CoreUrl
    BaseMultiUrl -->|"wraps"| CoreMultiUrl
    
    AnyUrl --|> BaseUrl
    HttpUrl --|> AnyUrl
    FileUrl --|> AnyUrl
    
    PostgresDsn --|> BaseMultiUrl
    RedisDsn --|> BaseMultiUrl
```

Sources: [pydantic/networks.py:126-131](), [pydantic/networks.py:351-356](), [pydantic/networks.py:534-540]()

### URL Components and Properties
The `_BaseUrl` class exposes several properties that delegate to the underlying `pydantic_core.Url` object:

*   **`scheme`**: The protocol (e.g., `https`) [pydantic/networks.py:165-172]().
*   **`username` / `password`**: Authentication credentials [pydantic/networks.py:173-188]().
*   **`host`**: The punycode-encoded host [pydantic/networks.py:189-197]().
*   **`unicode_host()`**: The decoded unicode host [pydantic/networks.py:198-207]().
*   **`port`**: The network port [pydantic/networks.py:208-213]().

Sources: [pydantic/networks.py:158-213]()

## Customization with UrlConstraints

`UrlConstraints` is a dataclass used to configure validation behavior for URL types. It is typically used with `Annotated`.

```python
from typing import Annotated
from pydantic import AnyUrl, UrlConstraints

CustomUrl = Annotated[AnyUrl, UrlConstraints(allowed_schemes=['https'], host_required=True)]
```

### Constraint Application Logic
The `UrlConstraints.__get_pydantic_core_schema__` method intercepts the schema generation process [pydantic/networks.py:142-156](). It extracts the inner `url` or `multi-host-url` schema and updates it with the defined constraints.

| Constraint | Role |
| :--- | :--- |
| `max_length` | Restricts the total character count of the URL [pydantic/networks.py:116-116](). |
| `allowed_schemes` | Whitelists specific protocols [pydantic/networks.py:117-117](). |
| `host_required` | Forces the presence of a host component [pydantic/networks.py:118-118](). |
| `default_port` | Injects a port if missing during validation [pydantic/networks.py:120-120](). |

Sources: [pydantic/networks.py:102-156]()

## Database Connection Strings (DSNs)

DSN types inherit from `_BaseMultiHostUrl`, allowing them to represent complex connection strings used by databases like PostgreSQL or MongoDB.

### Multi-Host Validation Data Flow

```mermaid
graph LR
    input["'postgres://h1:5432,h2:5432/db'"] --> adapter["TypeAdapter(PostgresDsn)"]
    adapter --> core["pydantic_core.MultiHostUrl"]
    core --> hosts["hosts() method"]
    hosts --> output["List[MultiHostHost]"]
    
    subgraph "Host Extraction"
        output --- h1["host: h1, port: 5432"]
        output --- h2["host: h2, port: 5432"]
    end
```

Sources: [pydantic/networks.py:389-406](), [tests/test_networks.py:628-647]()

### Supported DSN Types
Pydantic includes pre-configured DSNs with specific allowed schemes:
*   **`PostgresDsn`**: `postgres`, `postgresql`, and driver variants [pydantic/networks.py:690-708]().
*   **`MySQLDsn`**: `mysql`, `mysql+pymysql`, etc. [pydantic/networks.py:743-759]().
*   **`RedisDsn`**: `redis`, `rediss` [pydantic/networks.py:789-795]().
*   **`MongoDsn`**: `mongodb`, `mongodb+srv` [pydantic/networks.py:798-804]().

Sources: [pydantic/networks.py:87-99]()

## Email Validation

Email validation is handled by the `EmailStr` and `NameEmail` types, which require the `email-validator` library.

### Key Components
*   **`validate_email(value: str)`**: A utility function that parses an email string and returns a tuple of `(name, email)` [pydantic/networks.py:910-942]().
*   **`EmailStr`**: A string subtype that validates as a plain email address [pydantic/networks.py:868-886]().
*   **`NameEmail`**: A dataclass-like object storing both the display name and the email address [pydantic/networks.py:945-985]().

### Validation Implementation
The validation logic is encapsulated in `EmailStr.__get_pydantic_core_schema__`, which uses a `core_schema.with_info_plain_validator_function` referencing `validate_email` internally.

Sources: [pydantic/networks.py:877-886](), [pydantic/networks.py:924-942]()

## IP Address Types

Pydantic provides aliases for IP types that accept both string and native Python `ipaddress` objects.

| Pydantic Type | Underlying Union |
| :--- | :--- |
| `IPvAnyAddress` | `IPv4Address \| IPv6Address` |
| `IPvAnyInterface` | `IPv4Interface \| IPv6Interface` |
| `IPvAnyNetwork` | `IPv4Network \| IPv6Network` |

These types use `core_schema.union_schema` to attempt validation against IPv4 first, then IPv6.

Sources: [pydantic/networks.py:1021-1052]()

---

# Page: TypeAdapter

# TypeAdapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/type_adapter.md](docs/api/type_adapter.md)
- [docs/concepts/type_adapter.md](docs/concepts/type_adapter.md)
- [pydantic/functional_validators.py](pydantic/functional_validators.py)
- [pydantic/plugin/__init__.py](pydantic/plugin/__init__.py)
- [pydantic/root_model.py](pydantic/root_model.py)
- [pydantic/type_adapter.py](pydantic/type_adapter.py)
- [tests/test_root_model.py](tests/test_root_model.py)
- [tests/test_type_adapter.py](tests/test_type_adapter.py)

</details>



TypeAdapter provides a flexible interface for validating and serializing arbitrary Python types that do not have built-in validation methods like `BaseModel` does. It exposes similar functionality to `BaseModel` instance methods (`model_validate`, `model_dump`, etc.) but for types such as primitives, dataclasses, `TypedDict`, union types, and generic type aliases.

**Scope**: This document covers the `TypeAdapter` class, its initialization, validation/serialization methods, JSON schema generation, and internal architecture.

## Overview

`TypeAdapter` acts as a wrapper around arbitrary Python types to provide Pydantic validation and serialization capabilities. Unlike `BaseModel`, which requires class inheritance, `TypeAdapter` can work with any type annotation [docs/concepts/type_adapter.md:7-10]().

**Common use cases**:
- Validating primitive types with constraints (e.g., `list[int]`, `dict[str, float]`)
- Validating standard library dataclasses or `TypedDict` classes
- Working with union types and complex generic types
- Integrating Pydantic validation into systems that cannot use `BaseModel` inheritance

**Key distinction**: `TypeAdapter` instances are not types themselves and cannot be used as type annotations in field definitions [pydantic/type_adapter.py:78-79]().

Sources: [pydantic/type_adapter.py:70-164](), [docs/concepts/type_adapter.md:7-10]()

## Core Components

### TypeAdapter Class

The `TypeAdapter[T]` class is a generic container that wraps a type `T` and provides validation/serialization methods [pydantic/type_adapter.py:69-70]().

| Attribute | Type | Description |
|-----------|------|-------------|
| `core_schema` | `CoreSchema` | The pydantic-core schema for the type [pydantic/type_adapter.py:155-155]() |
| `validator` | `SchemaValidator \| PluggableSchemaValidator` | The schema validator instance [pydantic/type_adapter.py:156-156]() |
| `serializer` | `SchemaSerializer` | The schema serializer instance [pydantic/type_adapter.py:157-157]() |
| `pydantic_complete` | `bool` | Whether schema building completed successfully [pydantic/type_adapter.py:158-158]() |

Sources: [pydantic/type_adapter.py:69-159]()

### Architecture and Data Flow

```mermaid
graph TB
    TA["TypeAdapter[T]"]
    Type["Python Type T"]
    Config["ConfigDict"]
    CS["CoreSchema"]
    SV["SchemaValidator"]
    SS["SchemaSerializer"]
    
    TA -->|"wraps"| Type
    TA -->|"uses"| Config
    TA -->|"generates"| CS
    CS -->|"builds"| SV
    CS -->|"builds"| SS
    TA -->|"stores"| SV
    TA -->|"stores"| SS
    
    SV -->|"validates using"| PyCore["pydantic-core"]
    SS -->|"serializes using"| PyCore
```

**Diagram: TypeAdapter Core Architecture**

Sources: [pydantic/type_adapter.py:69-333]()

## Initialization and Configuration

### Constructor Parameters

`TypeAdapter` initialization occurs in the `__init__` method with the following parameters [pydantic/type_adapter.py:160-167]():

```python
TypeAdapter(
    type: TypeForm[T],
    *,
    config: ConfigDict | None = None,
    _parent_depth: int = 2,
    module: str | None = None,
)
```

| Parameter | Purpose |
|-----------|---------|
| `type` | The Python type to adapt for validation/serialization |
| `config` | Configuration settings (raises error if type already has config) |
| `_parent_depth` | Frame depth for resolving forward references (default: 2) |
| `module` | Module name passed to plugin system |

**Important constraint**: Cannot provide `config` when the type is a `BaseModel`, dataclass, or `TypedDict` that already has its own configuration [pydantic/type_adapter.py:86-90](), [pydantic/type_adapter.py:168-174]().

Sources: [pydantic/type_adapter.py:86-90](), [pydantic/type_adapter.py:160-174]()

### Configuration Validation

```mermaid
graph LR
    Init["TypeAdapter.__init__"]
    TypeCheck["_type_has_config()"]
    HasConfig{"Type has<br/>config?"}
    ConfigProvided{"Config<br/>provided?"}
    Error["Raise<br/>PydanticUserError"]
    Proceed["Continue<br/>initialization"]
    
    Init --> TypeCheck
    TypeCheck --> HasConfig
    HasConfig -->|"Yes"| ConfigProvided
    ConfigProvided -->|"Yes"| Error
    ConfigProvided -->|"No"| Proceed
    HasConfig -->|"No"| Proceed
```

**Diagram: Configuration Validation Flow**

The `_type_has_config` function checks if a type is a `BaseModel`, dataclass, or `TypedDict`, which have their own configuration mechanisms [pydantic/type_adapter.py:58-66]().

Sources: [pydantic/type_adapter.py:58-66](), [pydantic/type_adapter.py:168-174]()

## Validation Methods

### validate_python

Validates Python objects directly:

```python
def validate_python(
    self,
    object: Any,
    *,
    strict: bool | None = None,
    from_attributes: bool | None = None,
    context: dict[str, Any] | None = None,
    extra: ExtraValues | None = None,
) -> T:
```

### validate_json

Validates JSON strings or bytes:

```python
def validate_json(
    self,
    data: str | bytes | bytearray,
    *,
    strict: bool | None = None,
    context: dict[str, Any] | None = None,
    extra: ExtraValues | None = None,
) -> T:
```

### Validation Flow

```mermaid
graph TB
    Input["Input Data"]
    Method{"Validation<br/>Method"}
    VP["validate_python"]
    VJ["validate_json"]
    VS["validate_strings"]
    
    Build{"Schema<br/>Built?"}
    BuildNow["_init_core_attrs(force=True)"]
    
    Validator["self.validator"]
    CoreValidate["validator.validate_python()"]
    Context["Apply context,<br/>strict, extra"]
    Result["Validated T"]
    
    Input --> Method
    Method --> VP
    Method --> VJ
    Method --> VS
    
    VP --> Build
    VJ --> Build
    VS --> Build
    
    Build -->|"No or Mock"| BuildNow
    Build -->|"Yes"| Validator
    BuildNow --> Validator
    
    Validator --> CoreValidate
    CoreValidate --> Context
    Context --> Result
```

**Diagram: TypeAdapter Validation Flow**

Sources: [pydantic/type_adapter.py:69-776]()

## Serialization and Functional Integration

`TypeAdapter` integrates with functional serializers and validators defined via `Annotated`.

### Integration with Functional Components

| Component | Role in TypeAdapter |
|-----------|----------------------|
| `AfterValidator` | Applied after inner validation logic [pydantic/functional_validators.py:30-34]() |
| `BeforeValidator` | Applied before inner validation logic [pydantic/functional_validators.py:91-95]() |

### Serialization Methods

- **dump_python**: Serializes to Python objects. Supports `mode='json'` for JSON-compatible types.
- **dump_json**: Serializes directly to JSON bytes [docs/concepts/type_adapter.md:47-51]().

Sources: [pydantic/type_adapter.py:69-776](), [pydantic/functional_validators.py:30-156](), [docs/concepts/type_adapter.md:47-51]()

## JSON Schema Generation

`TypeAdapter` generates JSON schemas using the internal `GenerateJsonSchema` system [pydantic/type_adapter.py:28-34]().

```python
def json_schema(
    self,
    *,
    by_alias: bool = True,
    ref_template: str = DEFAULT_REF_TEMPLATE,
    schema_generator: type[GenerateJsonSchema] = GenerateJsonSchema,
    mode: JsonSchemaMode = 'validation',
) -> dict[str, Any]:
```

The class method `json_schemas` allows for bulk generation, which is more efficient when multiple types share definitions [tests/test_type_adapter.py:86-88]().

Sources: [pydantic/type_adapter.py:28-34](), [tests/test_type_adapter.py:86-88]()

## Internal Architecture

### Deferred Building and Mocks

If `defer_build` is set in the configuration, `TypeAdapter` uses mock validators and serializers from `_mock_val_ser` [pydantic/type_adapter.py:25-25](). The actual `SchemaValidator` and `SchemaSerializer` are built on the first call to a validation or serialization method [docs/concepts/type_adapter.md:113-115]().

### Namespace Resolution

`TypeAdapter` must resolve forward references without the benefit of a class-level `__module__`. It inspects the calling scope's globals and locals using namespace utilities [pydantic/type_adapter.py:25-25]().

```mermaid
graph TB
    Init["TypeAdapter.__init__"]
    FetchFrame["_fetch_parent_frame()"]
    NS["NsResolver"]
    GenSchema["_generate_schema.GenerateSchema"]
    CoreSchema["core_schema"]
    
    Init --> FetchFrame
    FetchFrame --> NS
    NS --> GenSchema
    GenSchema --> CoreSchema
```

**Diagram: Namespace and Schema Generation Flow**

Sources: [pydantic/type_adapter.py:25-25](), [docs/concepts/type_adapter.md:99-129]()

### Rebuilding Schemas

The `rebuild` method allows manual triggering of schema generation, useful for resolving circular dependencies or deferred annotations [docs/concepts/type_adapter.md:104-128]().

Sources: [docs/concepts/type_adapter.md:104-128]()

---

# Page: Generics and Forward References

# Generics and Forward References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/forward_annotations.md](docs/concepts/forward_annotations.md)
- [docs/examples/cyclic_references.md](docs/examples/cyclic_references.md)
- [docs/internals/resolving_annotations.md](docs/internals/resolving_annotations.md)
- [pydantic/_internal/_fields.py](pydantic/_internal/_fields.py)
- [pydantic/_internal/_generics.py](pydantic/_internal/_generics.py)
- [pydantic/_internal/_typing_extra.py](pydantic/_internal/_typing_extra.py)
- [pydantic/generics.py](pydantic/generics.py)
- [tests/test_deferred_annotations.py](tests/test_deferred_annotations.py)
- [tests/test_forward_ref.py](tests/test_forward_ref.py)
- [tests/test_generics.py](tests/test_generics.py)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)
- [tests/test_types_self.py](tests/test_types_self.py)
- [tests/test_typing.py](tests/test_typing.py)

</details>



## Purpose and Scope

This document details Pydantic's implementation of generic model support, type variable parametrization, forward reference resolution, namespace management, and deferred evaluation mechanisms. It covers how `BaseModel` interacts with `typing.Generic`, how `__class_getitem__` specializes generic models, how `NsResolver` resolves type annotations across scopes, and how Python 3.14+ deferred evaluation (`PEP 649` / `PEP 749`) is integrated.

---

## Generic Models and Specialization

Pydantic supports generic data models by inheriting from both `BaseModel` and `typing.Generic`. When a user instantiates a parametrized generic model (e.g., `Result[int]`), Pydantic intercepts the subscript operation via Python's metaclass machinery and dynamically creates a concrete submodel.

### Specialization Flow and Code Entities

```mermaid
graph TB
    UserCode["UserCode: Result[int]"] --> ClassGetItem["BaseModel.__class_getitem__"]
    ClassGetItem --> CreateSubmodel["pydantic/_internal/_generics.py:create_generic_submodel()"]
    CreateSubmodel --> ModelMeta["pydantic/_internal/_model_construction.py:ModelMetaclass.__new__()"]
    ModelMeta --> CacheCheck["pydantic/_internal/_generics.py:_GENERIC_TYPES_CACHE"]
    CacheCheck --> ConcreteModel["ConcreteSubmodel: Result[int]"]
```
*Diagram 1: Bridging generic parametrization syntax to internal dynamic model creation functions.*

Sources: [pydantic/_internal/_generics.py:104-161](), [tests/test_generics.py:69-89]()

### Dynamic Submodel Creation

When `Result[int]` is evaluated, `create_generic_submodel()` is invoked [pydantic/_internal/_generics.py:104-161](). It prepares a new class namespace, copies slots from the origin generic model, and constructs a new class via `ModelMetaclass`, embedding `__pydantic_generic_metadata__` into the class dictionary:

| Metadata Key | Type | Description |
|--------------|------|-------------|
| `origin` | `type[BaseModel] \| None` | The unparametrized base generic class |
| `args` | `tuple[Any, ...]` | Concrete type arguments (e.g., `(int,)`) |
| `parameters` | `tuple[TypeVar, ...]` | Declared type variables (e.g., `(T,)`) |

Sources: [pydantic/_internal/_generics.py:98-102](), [pydantic/_internal/_generics.py:139-150]()

---

## Type Variable Handling and Resolution

Pydantic traverses model fields and annotations to substitute `TypeVar` instances with concrete types using utility functions defined in `_generics.py`.

### Type Variable Substitution Flow

```mermaid
graph TB
    GenericDef["ModelField Annotation: T"] --> ReplaceTypes["pydantic/_internal/_generics.py:replace_types()"]
    TypeVarMap["TypeVar Mapping: {T: int}"] --> ReplaceTypes
    ReplaceTypes --> ResolvedAnnotation["Resolved Annotation: int"]
    
    NestedGeneric["Field Annotation: list[T]"] --> ReplaceTypes
    ReplaceTypes --> ResolvedNested["Resolved Annotation: list[int]"]
```
*Diagram 2: Type variable replacement mapping for nested and direct annotations.*

Sources: [pydantic/_internal/_generics.py:342-392](), [tests/test_generics.py:92-123]()

*   **`replace_types()`**: Recursively replaces `TypeVar` occurrences within complex generic aliases, unions, and annotated types using the provided type mapping dictionary [pydantic/_internal/_generics.py:342-392]().
*   **`iter_contained_typevars()`**: Scans annotations to locate all active `TypeVar` parameters, ensuring nested generics are fully tracked [pydantic/_internal/_generics.py:177-193]().
*   **Bounded TypeVars and Defaults**: Pydantic validates that provided concrete types respect `bound=` constraints on `TypeVar` declarations and supports type variable defaults introduced in modern Python versions [tests/test_generics.py:90-143]().

Sources: [pydantic/_internal/_generics.py:177-193](), [pydantic/_internal/_generics.py:342-392]()

---

## Forward Reference Resolution and Namespace Management

When type annotations contain string literals or `ForwardRef` objects, Pydantic delays final schema compilation if the referenced types are not yet defined in the local scope.

### Namespace Resolution Architecture

```mermaid
graph TB
    Annotation["Forward Annotation: 'Bar'"] --> NsResolver["pydantic/_internal/_namespace_utils.py:NsResolver"]
    NsResolver --> GetGlobals["Get Module Globals"]
    NsResolver --> GetLocals["Get Parent Frame Locals / Class Dict"]
    GetGlobals --> TryEval["pydantic/_internal/_typing_extra.py:try_eval_type()"]
    GetLocals --> TryEval
    TryEval -->|Success| CompleteField["Field marked complete"]
    TryEval -->|NameError| UndefinedAnno["pydantic/fields.py:PydanticUndefinedAnnotation"]
```
*Diagram 3: Namespace resolution flow utilizing `NsResolver` and `try_eval_type`.*

Sources: [pydantic/_internal/_namespace_utils.py:25-50](), [pydantic/_internal/_typing_extra.py:384-423]()

### Key Resolution Components

*   **`NsResolver`**: Manages global and local namespace lookup strategies [pydantic/_internal/_namespace_utils.py:25-50](). It inspects module dictionaries and parent frame locals via `parent_frame_namespace()` to resolve symbols defined inside functions [pydantic/_internal/_typing_extra.py:134-174]().
*   **`try_eval_type()`**: Attempts to evaluate a type annotation using standard `eval()`, returning the original expression wrapped or flagged as incomplete if a `NameError` occurs [pydantic/_internal/_typing_extra.py:384-423]().
*   **`PydanticUndefinedAnnotation`**: Raised or stored when an annotation cannot be resolved during initial class construction, capturing the missing identifier name and exception context [tests/test_lazy_imports.py:9-10]().

Sources: [pydantic/_internal/_namespace_utils.py:25-50](), [pydantic/_internal/_typing_extra.py:134-174](), [pydantic/_internal/_typing_extra.py:384-423]()

---

## Model Rebuilding (`model_rebuild`)

When forward references or circular imports prevent complete model initialization at class definition time, Pydantic marks the model incomplete (`__pydantic_complete__ = False`). 

*   **`model_rebuild(force=False, _types_namespace=None)`**: Manually forces re-evaluation of all deferred type annotations and recompiles the pydantic-core schema [pydantic/_internal/_fields.py:437-481]().
*   **Auto-rebuild**: If a model is instantiated or validated while incomplete, Pydantic automatically attempts to rebuild it on the fly [tests/test_forward_ref.py:71-77]().

Sources: [pydantic/_internal/_fields.py:437-481](), [tests/test_forward_ref.py:71-77]()

---

## Generic Caching System

To avoid redundant creation of identical parametrized generic models, Pydantic maintains an internal caching structure.

*   **`GenericTypesCache`**: Implemented as a `WeakValueDictionary` (`_GENERIC_TYPES_CACHE`) ensuring that dynamically created generic submodels are garbage-collected when no longer referenced externally [pydantic/_internal/_generics.py:57-96]().
*   **Cache Keys**: Caching uses composite keys combining the origin class, raw arguments, and fully mapped type variable substitutions to handle complex nested generic expressions [pydantic/_internal/_generics.py:28-28]().

Sources: [pydantic/_internal/_generics.py:28-28](), [pydantic/_internal/_generics.py:57-96]()

---

## Deferred Annotation Evaluation (Python 3.14+)

Starting with Python 3.14 (`PEP 649` and `PEP 749`), annotations are evaluated lazily by the interpreter runtime via `annotationlib`. 

*   Pydantic integrates with these deferred evaluation semantics, allowing models to reference names defined later in the module without requiring explicit forward reference string quotes or manual `model_rebuild()` calls [tests/test_deferred_annotations.py:27-38]().
*   `parent_frame_namespace()` coordinates with Python 3.14 frame inspection utilities to capture local scopes correctly whendeferred evaluation triggers [pydantic/_internal/_typing_extra.py:24-27]().

Sources: [pydantic/_internal/_typing_extra.py:24-27](), [tests/test_deferred_annotations.py:27-38]()

---

# Page: Annotated Metadata and Custom Types

# Annotated Metadata and Custom Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/pydantic/SKILL.md](.agents/skills/pydantic/SKILL.md)
- [docs/concepts/config.md](docs/concepts/config.md)
- [docs/concepts/experimental.md](docs/concepts/experimental.md)
- [docs/concepts/fields.md](docs/concepts/fields.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/concepts/types.md](docs/concepts/types.md)
- [docs/examples/dynamic_models.md](docs/examples/dynamic_models.md)
- [pydantic-core/python/pydantic_core/__init__.py](pydantic-core/python/pydantic_core/__init__.py)
- [pydantic/_internal/_core_utils.py](pydantic/_internal/_core_utils.py)
- [pydantic/_internal/_discriminated_union.py](pydantic/_internal/_discriminated_union.py)
- [pydantic/_internal/_known_annotated_metadata.py](pydantic/_internal/_known_annotated_metadata.py)
- [pydantic/_internal/_repr.py](pydantic/_internal/_repr.py)
- [pydantic/_internal/_schema_generation_shared.py](pydantic/_internal/_schema_generation_shared.py)
- [pydantic/_internal/_validators.py](pydantic/_internal/_validators.py)
- [pydantic/experimental/missing_sentinel.py](pydantic/experimental/missing_sentinel.py)
- [pydantic/warnings.py](pydantic/warnings.py)
- [tests/test_annotated.py](tests/test_annotated.py)
- [tests/test_fields.py](tests/test_fields.py)
- [tests/test_internal.py](tests/test_internal.py)
- [tests/test_missing_sentinel.py](tests/test_missing_sentinel.py)
- [tests/test_type_alias_type.py](tests/test_type_alias_type.py)

</details>



## Purpose and Scope

This page explains how Pydantic uses Python's `typing.Annotated` type to attach validation constraints, serialization metadata, and custom behavior to field types. It covers built-in metadata classes, integration with the `annotated_types` library, and the protocol for creating fully custom types via `__get_pydantic_core_schema__`.

For information about functional validators and serializers (which can also be used as Annotated metadata), see [Validators](#4.1) and [Serializers](#4.2). For basic type system features, see [Built-in and Constrained Types](#3.1).

Sources: [docs/concepts/types.md:1-15](), [docs/concepts/fields.md:31-64]()

## The Annotated Pattern

Pydantic extensively uses Python's `typing.Annotated` to attach metadata to types without changing their runtime behavior. The basic pattern is:

```python
Annotated[BaseType, metadata1, metadata2, ...]
```

The metadata items can be:
- Constraints from the `annotated_types` library (e.g., `Gt(0)`, `MaxLen(10)`) [pydantic/_internal/_known_annotated_metadata.py:143-164]()
- Pydantic-specific metadata classes [pydantic/_internal/_known_annotated_metadata.py:126-141]()
- `FieldInfo` instances from `Field(...)` [docs/concepts/fields.md:105-124]()
- Functional validators/serializers (e.g., `BeforeValidator(...)`) [docs/concepts/types.md:121-137]()
- Custom objects implementing `__get_pydantic_core_schema__` [tests/test_annotated.py:1-25]()

Sources: [docs/concepts/fields.md:31-64](), [pydantic/_internal/_known_annotated_metadata.py:126-141](), [tests/test_annotated.py:29-113]()

## Built-in Metadata Classes

### Strict

The `Strict` dataclass enforces strict validation mode, preventing type coercion:

```python
from typing import Annotated
from pydantic import Strict

StrictInt = Annotated[int, Strict()]
```

**Key implementation details:**
- Implements `PydanticMetadata` and `BaseMetadata` protocols [pydantic/_internal/_known_annotated_metadata.py:12-12]().
- Common pre-defined aliases include `StrictBool`, `StrictStr`, `StrictInt`, `StrictFloat`, and `StrictBytes`.

### StringConstraints

A grouped metadata class for applying multiple string constraints:

```python
from typing import Annotated
from pydantic.types import StringConstraints

Username = Annotated[str, StringConstraints(
    strip_whitespace=True,
    to_lower=True,
    min_length=3,
    max_length=50,
    pattern=r'^[a-z0-9_]+$'
)]
```

**Implementation:**
- Implements `GroupedMetadata` protocol [pydantic/_internal/_known_annotated_metadata.py:127-128]().
- Yields individual metadata items via `__iter__`: `MinLen`, `MaxLen`, `Strict`, and Pydantic-specific metadata.

### AllowInfNan

Controls whether `float` types accept infinity and NaN values:

```python
from typing import Annotated
from pydantic.types import AllowInfNan

FiniteFloat = Annotated[float, AllowInfNan(False)]
```

**Implementation:**
- Used to construct constrained floating-point types [pydantic/_internal/_known_annotated_metadata.py:44-44]().

Sources: [pydantic/_internal/_known_annotated_metadata.py:12-44](), [tests/test_annotated.py:115-125]()

## Integration with annotated_types

Pydantic integrates with the `annotated_types` library to support standard validation constraints.

| Constraint Class | Schema Key | Description |
|-----------------|------------|-------------|
| `Gt(value)` | `gt` | Greater than |
| `Ge(value)` | `ge` | Greater than or equal |
| `Lt(value)` | `lt` | Less than |
| `Le(value)` | `le` | Less than or equal |
| `MultipleOf(value)` | `multiple_of` | Must be a multiple of |
| `MinLen(length)` | `min_length` | Minimum length |
| `MaxLen(length)` | `max_length` | Maximum length |

### Metadata Processing Pipeline

This diagram shows how `Annotated` metadata is transformed into `pydantic-core` schema constraints.

Title: "Annotated Metadata to CoreSchema Pipeline"
```mermaid
graph TD
    Annotation["Annotated[int, Gt(0), Le(100)]"] --> Expand["expand_grouped_metadata()"]
    Expand --> Individual["Individual metadata items"]
    Individual --> Map["_get_at_to_constraint_map()"]
    Map --> Constraints["{'gt': 0, 'le': 100}"]
    Constraints --> Apply["apply_known_metadata()"]
    Apply --> Schema["CoreSchema with constraints"]
```

**Metadata expansion process:**

1. **Expansion** - `expand_grouped_metadata()` unwraps `GroupedMetadata` instances [pydantic/_internal/_known_annotated_metadata.py:103-142]().
   - Handles `GroupedMetadata`, `FieldInfo`, and other grouped metadata by yielding inner metadata items.

2. **Constraint mapping** - `_get_at_to_constraint_map()` maps annotation types (like `at.Gt`) to constraint keys (like `'gt'`) [pydantic/_internal/_known_annotated_metadata.py:143-164]().
   - Cached via `@lru_cache` for performance.

3. **Schema application** - `apply_known_metadata()` applies constraints to the core schema [pydantic/_internal/_known_annotated_metadata.py:165-203]().
   - Validates that constraints are compatible with the schema type.

Sources: [pydantic/_internal/_known_annotated_metadata.py:103-203](), [tests/test_annotated.py:29-113]()

## Custom Type Creation via `__get_pydantic_core_schema__`

### The GetCoreSchemaHandler Protocol

Custom types implement `__get_pydantic_core_schema__` to define their validation behavior. This is the primary entry point for integrating third-party types or complex custom logic into Pydantic's schema generation.

```python
class CustomType:
    @classmethod
    def __get_pydantic_core_schema__(
        cls, 
        source: Any, 
        handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        # Return a core schema
        pass
```

The `GetCoreSchemaHandler` protocol provides methods:
- `handler(type)` - Generate schema for another type [pydantic/_internal/_core_utils.py:38-42]()
- `generate_schema(type)` - Same as `handler(type)` but more explicit [pydantic/_internal/_core_utils.py:38-42]()

Sources: [tests/test_annotated.py:1-25](), [pydantic/_internal/_core_utils.py:38-48]()

## Metadata Processing in Schema Generation

### Collection and Processing Flow

This diagram bridges the high-level Python `Annotated` syntax to the internal functions that process it.

Title: "Metadata Extraction and Application Flow"
```mermaid
graph TD
    Field["Annotated[T, Metadata]"] --> ExtractMeta["GenerateSchema._generate_schema_from_property"]
    ExtractMeta --> ExpandGroup["expand_grouped_metadata()"]
    ExpandGroup --> SplitMeta["Split metadata types"]
    SplitMeta --> FieldInfo["FieldInfo instances"]
    SplitMeta --> KnownMeta["Known metadata (annotated_types)"]
    SplitMeta --> CustomMeta["Custom __get_pydantic_core_schema__"]
    
    FieldInfo --> BaseSchema["Generate base schema for inner type"]
    BaseSchema --> ApplyKnown["apply_known_metadata()"]
    KnownMeta --> ApplyKnown
    ApplyKnown --> ApplyCustom["Call __get_pydantic_core_schema__"]
    CustomMeta --> ApplyCustom
    ApplyCustom --> FinalSchema["Final CoreSchema"]
```

### Key Processing Functions

**1. Metadata Extraction**
- Extracts metadata from `Annotated` types and separates different metadata types (`FieldInfo`, validators, constraints) [pydantic/_internal/_known_annotated_metadata.py:126-141]().

**2. Known Metadata Application**
- Constraints are validated against schema types using the `CONSTRAINTS_TO_ALLOWED_SCHEMAS` mapping [pydantic/_internal/_known_annotated_metadata.py:67-96]().

Sources: [pydantic/_internal/_known_annotated_metadata.py:67-141](), [tests/test_annotated.py:29-113]()

## Functional Validators and Serializers as Metadata

### Validator Types

Pydantic provides functional validators that can be used as `Annotated` metadata:

```python
from typing import Annotated
from pydantic import BeforeValidator, AfterValidator, PlainValidator, WrapValidator

# Before validation (input coercion)
IntStr = Annotated[int, BeforeValidator(lambda x: int(x) if isinstance(x, str) else x)]

# After validation (post-processing)
PositiveEven = Annotated[int, AfterValidator(lambda x: x if x % 2 == 0 else x + 1)]
```

Sources: [docs/concepts/types.md:121-150](), [tests/test_annotated.py:1-25]()

## Metadata Ordering and Precedence

### Field Merging Rules

When multiple `Field()` instances appear in `Annotated`, they are merged. Later `Field()` instances override earlier ones for the same attribute, while metadata lists (like `gt`, `lt`) are combined [tests/test_annotated.py:29-113]().

### Validator Application Order

Validators and constraints are applied in a specific order during the validation lifecycle:
1. `BeforeValidator`
2. Core type schema validation
3. Known constraints (`gt`, `lt`, etc.)
4. `AfterValidator`
5. Serializers

Sources: [tests/test_annotated.py:29-113](), [pydantic/_internal/_known_annotated_metadata.py:165-203]()

## Advanced: Metadata in JSON Schema Generation

### JSON Schema Metadata Propagation

Metadata affects JSON schema generation through direct schema updates or custom JSON schema hooks (`__get_pydantic_json_schema__`) [tests/test_annotated.py:166-173]().

Title: "Metadata to JSON Schema keyword propagation"
```mermaid
graph LR
    Constraint["Annotated constraint (e.g., Gt(5))"] --> Validator["CoreSchema Validator/Constraint"]
    Validator --> Metadata["Schema metadata: pydantic_js_updates"]
    Metadata --> JSONSchema["JSON Schema keyword: exclusiveMinimum: 5"]
```

Sources: [tests/test_annotated.py:166-173](), [pydantic/_internal/_core_utils.py:92-120]()

---

# Page: Validation and Serialization

# Validation and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_decorators.py](pydantic/_internal/_decorators.py)
- [pydantic/functional_serializers.py](pydantic/functional_serializers.py)
- [tests/test_computed_fields.py](tests/test_computed_fields.py)
- [tests/test_serialize.py](tests/test_serialize.py)
- [tests/test_validators.py](tests/test_validators.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Pydantic's validation and serialization pipelines—the core mechanisms that transform raw input data into validated model instances and convert those instances back into output formats. The actual execution is handled by Rust-based components in `pydantic-core`, while Python decorators (`@field_validator`, `@model_validator`, `@field_serializer`, `@model_serializer`) and functional validators/serializers provide customization hooks.

As a parent page, this overview covers the architectural flow and links to detailed child pages:
- For field and model validators, validation modes (`before`/`after`/`wrap`/`plain`), and functional validators (`BeforeValidator`, `AfterValidator`, etc.), see [Validators](#4.1) [pydantic/_internal/_decorators.py:31-76](), [pydantic/functional_serializers.py]().
- For field and model serializers, computed fields (`@computed_field`), and conditional serialization (`exclude_if`), see [Serializers](#4.2) [pydantic/_internal/_decorators.py:92-132](), [tests/test_computed_fields.py:28-68]().
- For JSON dumping (`model_dump_json`), custom encoders, and `pydantic-core` JSON integration, see [JSON Conversion](#4.3).
- For `ValidationError` structures, error types (`PydanticCustomError`), and usage errors (`PydanticUserError`), see [Error Handling](#4.4) [tests/test_errors.py]().

Sources: [pydantic/_internal/_decorators.py:30-148](), [pydantic/functional_serializers.py:21-87]()

## System Architecture

Validation and serialization operate as a multi-stage pipeline. The system bridges Python-facing classes (`BaseModel`, `TypeAdapter`) with Rust execution engines (`SchemaValidator`, `SchemaSerializer`) via internal decorator metadata containers.

### Pipeline and Code Entity Mapping

The diagram below maps the architectural flow from Python entry points to core Rust execution engines and internal metadata classes defined in `pydantic/_internal/_decorators.py`.

```mermaid
graph TB
    subgraph "PythonEntryPoints"
        BM["BaseModel.__init__"]
        MV["BaseModel.model_validate"]
        TA["TypeAdapter.validate_python"]
    end
    
    subgraph "MetadataContainers"
        FVDI["FieldValidatorDecoratorInfo"]
        MVDI["ModelValidatorDecoratorInfo"]
        FSDI["FieldSerializerDecoratorInfo"]
        MSDI["ModelSerializerDecoratorInfo"]
    end
    
    subgraph "RustEngine"
        SV["SchemaValidator"]
        SS["SchemaSerializer"]
    end
    
    subgraph "OutputMethods"
        MD["BaseModel.model_dump"]
        MDJ["BaseModel.model_dump_json"]
    end
    
    BM --> FVDI
    MV --> FVDI
    TA --> FVDI
    FVDI --> SV
    SV --> MVDI
    
    MVDI --> SS
    SS --> FSDI
    FSDI --> MSDI
    MSDI --> MD
    MSDI --> MDJ
```

Sources: [pydantic/_internal/_decorators.py:31-147](), [tests/test_validators.py:50-130]()

## Validation Pipeline Overview

The validation pipeline processes incoming payloads through pre-validation, core parsing, post-validation, and model-level validation stages. 

- **Pre-validation**: Intercepts raw input before core parsing using `FieldValidatorDecoratorInfo(mode='before')` [pydantic/_internal/_decorators.py:55-76]().
- **Core Validation**: Executes type-checking, coercions, and constraints inside `SchemaValidator` (Rust engine).
- **Post-validation**: Refines parsed values via `FieldValidatorDecoratorInfo(mode='after')` or `mode='wrap'` [pydantic/_internal/_decorators.py:55-76](), [tests/test_validators.py:98-107]().
- **Model Validation**: Validates the assembled model state using `@model_validator` handlers [pydantic/_internal/_decorators.py:134-145]().

For deep dives into writing custom validation logic, see [Validators](#4.1).

Sources: [pydantic/_internal/_decorators.py:55-145](), [tests/test_validators.py:98-128]()

## Serialization Pipeline Overview

Serialization converts validated model instances into dictionaries, primitives, or JSON strings.

- **Field Serialization**: Customizes individual field outputs via `@field_serializer` or `PlainSerializer` / `WrapSerializer` [pydantic/_internal/_decorators.py:92-112](), [pydantic/functional_serializers.py:21-147]().
- **Core Serialization**: Traverses model attributes using `SchemaSerializer` to convert types into JSON-serializable structures.
- **Model Serialization**: Applies model-level overrides via `@model_serializer` [pydantic/_internal/_decorators.py:115-132]().
- **Computed Fields**: Evaluates properties decorated with `@computed_field` and injects them into the serialization dictionary [tests/test_computed_fields.py:28-68]().

For detailed configuration options, conditional serialization (`exclude_if`), and polymorphic serializers, see [Serializers](#4.2).

Sources: [pydantic/_internal/_decorators.py:92-132](), [pydantic/functional_serializers.py:21-147](), [tests/test_computed_fields.py:28-68]()

## JSON Conversion

Pydantic supports high-performance JSON parsing and generation via `pydantic-core`. Models can be serialized directly to JSON strings using `model_dump_json()` or validated from JSON via `model_validate_json()`.

For details on custom encoders, the `Json` type wrapper, and serialization options, see [JSON Conversion](#4.3).

Sources: [tests/test_serialize.py:35-44]()

## Error Handling

When validation fails, `pydantic-core` raises a `ValidationError` containing structured error details. Pydantic also defines custom errors like `PydanticCustomError` for use within validators and `PydanticUserError` for configuration issues.

For a complete reference on error structures, exception handling patterns, and custom error messages, see [Error Handling](#4.4).

Sources: [tests/test_validators.py:116-126](), [tests/test_errors.py:11-45]()

---

# Page: Validators

# Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_decorators.py](pydantic/_internal/_decorators.py)
- [pydantic/functional_serializers.py](pydantic/functional_serializers.py)
- [pydantic/functional_validators.py](pydantic/functional_validators.py)
- [pydantic/plugin/__init__.py](pydantic/plugin/__init__.py)
- [pydantic/root_model.py](pydantic/root_model.py)
- [pydantic/type_adapter.py](pydantic/type_adapter.py)
- [tests/test_computed_fields.py](tests/test_computed_fields.py)
- [tests/test_decorators.py](tests/test_decorators.py)
- [tests/test_model_validator.py](tests/test_model_validator.py)
- [tests/test_root_model.py](tests/test_root_model.py)
- [tests/test_serialize.py](tests/test_serialize.py)
- [tests/test_type_adapter.py](tests/test_type_adapter.py)
- [tests/test_validators.py](tests/test_validators.py)
- [tests/test_validators_dataclass.py](tests/test_validators_dataclass.py)

</details>



This document describes the validator system in Pydantic, which allows custom validation logic to be applied to model fields and entire models. Validators enable developers to enforce business rules, transform data, and perform complex validation beyond basic type checking.

For information about serialization logic, see [Serializers](#4.2). For information about error handling during validation, see [Error Handling](#4.4). For information about how validators integrate into schema generation, see [Core Schema Generation](#5.1).

## Overview

Pydantic provides multiple approaches to validation:

1.  **Field Validators**: Apply custom logic to individual fields using the `@field_validator` decorator.
2.  **Model Validators**: Apply custom logic to the entire model using the `@model_validator` decorator.
3.  **Functional Validators**: Use as `Annotated` metadata (`AfterValidator`, `BeforeValidator`, `PlainValidator`, `WrapValidator`).
4.  **V1 Validators**: Legacy decorators (`@validator`, `@root_validator`) maintained for backward compatibility.

All validators are collected during model construction and integrated into the `pydantic-core` schema for efficient validation.

Sources: [pydantic/functional_validators.py:1-27](), [pydantic/_internal/_decorators.py:1-30]()

## Validator Types and Hierarchy

The following diagram illustrates the relationship between user-facing validator decorators and the internal `pydantic-core` schema functions they generate.

Title: "Validator Type Hierarchy and Flow"
```mermaid
graph TB
    subgraph "User-Facing Validators"
        FV["@field_validator"]
        MV["@model_validator"]
        AV["AfterValidator"]
        BV["BeforeValidator"]
        PV["PlainValidator"]
        WV["WrapValidator"]
        V1["@validator (V1)"]
        RV["@root_validator (V1)"]
    end
    
    subgraph "Internal Decorator Info Classes"
        FVI["FieldValidatorDecoratorInfo"]
        MVI["ModelValidatorDecoratorInfo"]
        VDI["ValidatorDecoratorInfo (V1)"]
        RVDI["RootValidatorDecoratorInfo (V1)"]
    end
    
    subgraph "Decorator Collection System"
        DEC["Decorator[T]"]
        DINFOS["DecoratorInfos"]
    end
    
    subgraph "Core Schema Application"
        CS_BEFORE["before_validator_function"]
        CS_AFTER["after_validator_function"]
        CS_PLAIN["plain_validator_function"]
        CS_WRAP["wrap_validator_function"]
    end
    
    FV --> FVI
    MV --> MVI
    V1 --> VDI
    RV --> RVDI
    
    FVI --> DEC
    MVI --> DEC
    VDI --> DEC
    RVDI --> DEC
    
    DEC --> DINFOS
    
    AV --> CS_AFTER
    BV --> CS_BEFORE
    PV --> CS_PLAIN
    WV --> CS_WRAP
    
    DINFOS --> CS_BEFORE
    DINFOS --> CS_AFTER
    DINFOS --> CS_PLAIN
    DINFOS --> CS_WRAP
```

Sources: [pydantic/functional_validators.py:30-291](), [pydantic/_internal/_decorators.py:31-146]()

## Field Validators

Field validators are defined using the `@field_validator` decorator and are applied to specific fields. They can run in different modes relative to standard type validation.

### Field Validator Decorator

The `@field_validator` decorator creates a `FieldValidatorDecoratorInfo` instance. This metadata is stored in the model's `__pydantic_decorators__` attribute, which is a `DecoratorInfos` object.

Title: "Field Validator Collection and Application Flow"
```mermaid
graph LR
    subgraph "Field Validator Definition"
        USER["User Code: @field_validator('field_name')"]
        FUNC["Validator Function"]
    end
    
    subgraph "Decorator Info"
        FVI["FieldValidatorDecoratorInfo fields: tuple[str, ...], mode: FieldValidatorModes, check_fields: bool | None, json_schema_input_type: Any"]
    end
    
    subgraph "Decorator Storage"
        DEC["Decorator[FieldValidatorDecoratorInfo] cls_var_name: str, func: Callable, info: FieldValidatorDecoratorInfo"]
        DINFOS["DecoratorInfos.field_validators dict[str, Decorator]"]
    end
    
    subgraph "Schema Generation"
        APPLY["apply_field_validators() in _generate_schema.py"]
        SCHEMA["CoreSchema with validator functions"]
    end
    
    USER --> FUNC
    FUNC --> FVI
    FVI --> DEC
    DEC --> DINFOS
    DINFOS --> APPLY
    APPLY --> SCHEMA
```

Sources: [pydantic/functional_validators.py:288-394](), [pydantic/_internal/_decorators.py:55-76]()

### Field Validator Modes

Field validators support four modes that determine when and how validation logic is applied:

| Mode | Description | `pydantic_core` Schema Function |
| :--- | :--- | :--- |
| `before` | Runs before type validation. | `before_validator_function` |
| `after` | Runs after successful type validation. | `after_validator_function` |
| `plain` | Replaces standard type validation entirely. | `plain_validator_function` |
| `wrap` | Wraps validation; receives a handler to call the next step. | `wrap_validator_function` |

Sources: [pydantic/functional_validators.py:30-291](), [pydantic/_internal/_decorators.py:72]()

### Field Validator Signature

The function `inspect_validator` in `pydantic/_internal/_decorators.py` is used to determine if a validator function expects a `ValidationInfo` (or `ValidationHandler` for wrap mode) argument.

*   **No-Info**: `func(value)`
*   **With-Info**: `func(value, info)`

Sources: [pydantic/_internal/_decorators.py:764-859](), [pydantic/functional_validators.py:75-83]()

## Model Validators

Model validators apply validation logic to the entire model instance or input dictionary. They are defined using the `@model_validator` decorator.

### Model Validator Decorator Info

The metadata for model validators is encapsulated in `ModelValidatorDecoratorInfo` defined in `pydantic/_internal/_decorators.py`.

```python
@dataclass(slots=True)
class ModelValidatorDecoratorInfo:
    decorator_repr: ClassVar[str] = '@model_validator'
    mode: Literal['wrap', 'before', 'after']
```

Sources: [pydantic/_internal/_decorators.py:134-146]()

### Model Validator Application

Model validators are applied during schema generation. `mode='before'` validators receive the raw input (usually a `dict`), while `mode='after'` validators receive the initialized model instance.

Title: "Model Validator Pipeline"
```mermaid
graph TB
    subgraph "Input"
        RAW["Raw Input Data"]
    end
    
    subgraph "Model Validator Pipeline"
        BEFORE["Before Model Validators mode='before'"]
        FIELDS["Field Validation Standard CoreSchema"]
        AFTER["After Model Validators mode='after'"]
    end
    
    subgraph "Decorator Collection"
        DECS["DecoratorInfos.model_validators"]
    end
    
    RAW --> BEFORE
    BEFORE --> FIELDS
    FIELDS --> AFTER
    
    DECS -.-> BEFORE
    DECS -.-> AFTER
```

Sources: [pydantic/_internal/_decorators.py:134-146](), [tests/test_model_validator.py:16-105]()

## Functional Validators

Functional validators are implemented as metadata classes that can be used within `Annotated`. They implement `__get_pydantic_core_schema__` to modify the `CoreSchema` during build time.

### Validator Classes

*   **`AfterValidator`**: Applied after the inner validation logic. [pydantic/functional_validators.py:30-87]()
*   **`BeforeValidator`**: Applied before the inner validation logic. [pydantic/functional_validators.py:91-155]()
*   **`PlainValidator`**: Applied instead of the inner validation logic. [pydantic/functional_validators.py:158-243]()
*   **`WrapValidator`**: Wraps the inner validation logic, providing a `ValidatorFunctionWrapHandler`. [pydantic/functional_validators.py:245-291]()

### Schema Generation Logic

Each functional validator uses `_inspect_validator` to determine whether to use `with_info` or `no_info` variants of `pydantic-core` schema functions. For example, `AfterValidator` logic:

```python
def __get_pydantic_core_schema__(self, source_type: Any, handler: GetCoreSchemaHandler) -> core_schema.CoreSchema:
    schema = handler(source_type)
    info_arg = _inspect_validator(self.func, mode='after', type='field')
    if info_arg:
        func = cast(core_schema.WithInfoValidatorFunction, self.func)
        return core_schema.with_info_after_validator_function(func, schema=schema)
    else:
        func = cast(core_schema.NoInfoValidatorFunction, self.func)
        return core_schema.no_info_after_validator_function(func, schema=schema)
```

Sources: [pydantic/functional_validators.py:75-83]()

## Decorator Collection System

Pydantic uses a descriptor proxy system to identify and collect decorated methods during class creation via `_decorators.py`.

### PydanticDescriptorProxy

The `PydanticDescriptorProxy` wraps classmethods, staticmethods, or functions decorated with `@field_validator`, `@model_validator`, etc. This allows the `ModelMetaclass` to find these decorators by inspecting class attributes.

Sources: [pydantic/_internal/_decorators.py:156-189]()

### DecoratorInfos

The `DecoratorInfos` class acts as a container for all collected decorators on a model.

```python
@dataclass(slots=True)
class DecoratorInfos:
    validators: dict[str, Decorator[ValidatorDecoratorInfo]]
    field_validators: dict[str, Decorator[FieldValidatorDecoratorInfo]]
    root_validators: dict[str, Decorator[RootValidatorDecoratorInfo]]
    model_validators: dict[str, Decorator[ModelValidatorDecoratorInfo]]
    field_serializers: dict[str, Decorator[FieldSerializerDecoratorInfo]]
    model_serializers: dict[str, Decorator[ModelSerializerDecoratorInfo]]
    computed_fields: dict[str, ComputedFieldInfo]
```

Sources: [pydantic/_internal/_decorators.py:221-318]()

## Validator Execution Order

Within the validation pipeline, validators are executed in a specific sequence:

1.  **`BeforeValidator`** (from `Annotated` metadata).
2.  **`@field_validator(mode='before')`**.
3.  **Standard Type Validation** (e.g., converting a string to an `int`).
4.  **`@field_validator(mode='after')`**.
5.  **`AfterValidator`** (from `Annotated` metadata).

Note: Annotated validators typically run before field validators defined on the model if they are part of the type definition.

Sources: [tests/test_validators.py:156-168](), [pydantic/functional_validators.py:75-83]()

## V1 Compatibility

V1-style validators (`@validator` and `@root_validator`) are still supported but generate deprecation warnings. They are internally converted into V2-compatible `CoreSchema` structures using shims defined in `pydantic/_internal/_decorators.py`.

Sources: [pydantic/_internal/_decorators.py:31-52](), [pydantic/_internal/_decorators.py:78-89](), [tests/test_validators.py:46]()

---

# Page: Serializers

# Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic-core/src/serializers/computed_fields.rs](pydantic-core/src/serializers/computed_fields.rs)
- [pydantic-core/src/serializers/errors.rs](pydantic-core/src/serializers/errors.rs)
- [pydantic-core/src/serializers/extra.rs](pydantic-core/src/serializers/extra.rs)
- [pydantic-core/src/serializers/fields.rs](pydantic-core/src/serializers/fields.rs)
- [pydantic-core/src/serializers/type_serializers/dataclass.rs](pydantic-core/src/serializers/type_serializers/dataclass.rs)
- [pydantic-core/src/serializers/type_serializers/dict.rs](pydantic-core/src/serializers/type_serializers/dict.rs)
- [pydantic-core/src/serializers/type_serializers/enum_.rs](pydantic-core/src/serializers/type_serializers/enum_.rs)
- [pydantic-core/src/serializers/type_serializers/format.rs](pydantic-core/src/serializers/type_serializers/format.rs)
- [pydantic-core/src/serializers/type_serializers/function.rs](pydantic-core/src/serializers/type_serializers/function.rs)
- [pydantic-core/src/serializers/type_serializers/generator.rs](pydantic-core/src/serializers/type_serializers/generator.rs)
- [pydantic-core/src/serializers/type_serializers/list.rs](pydantic-core/src/serializers/type_serializers/list.rs)
- [pydantic-core/src/serializers/type_serializers/model.rs](pydantic-core/src/serializers/type_serializers/model.rs)
- [pydantic-core/src/serializers/type_serializers/tuple.rs](pydantic-core/src/serializers/type_serializers/tuple.rs)
- [pydantic-core/src/serializers/type_serializers/typed_dict.rs](pydantic-core/src/serializers/type_serializers/typed_dict.rs)
- [pydantic-core/tests/serializers/test_list_tuple.py](pydantic-core/tests/serializers/test_list_tuple.py)
- [pydantic/_internal/_decorators.py](pydantic/_internal/_decorators.py)
- [pydantic/functional_serializers.py](pydantic/functional_serializers.py)
- [tests/test_computed_fields.py](tests/test_computed_fields.py)
- [tests/test_serialize.py](tests/test_serialize.py)
- [tests/test_validators.py](tests/test_validators.py)

</details>



## Purpose and Scope

Serializers in Pydantic control how model data is converted during output operations such as `model_dump()`, `model_dump_json()`, and serialization to JSON schema. This page documents the `@field_serializer` and `@model_serializer` decorators, functional serializers via `Annotated` types, serialization modes, computed fields, and conditional serialization.

For input validation and transformation, see [Validators](4.1). For JSON-specific conversion options, see [JSON Conversion](4.3).

## Serializer Types Overview

Pydantic provides three primary mechanisms for customizing serialization, all of which ultimately interface with the `pydantic-core` `SchemaSerializer`.

### Serialization Architecture

Title: Serialization Data Flow
```mermaid
graph TD
    subgraph "Python Space"
        Input["BaseModel Instance"]
        FieldSer["@field_serializer<br/>Field-level logic"]
        ModelSer["@model_serializer<br/>Model-level logic"]
        CompField["@computed_field<br/>Property serialization"]
        FuncSer["Annotated Serializers<br/>Plain/WrapSerializer"]
    end
    
    subgraph "Core Engine"
        CoreSer["pydantic_core.SchemaSerializer"]
        CoreSchema["core_schema.CoreSchema"]
    end
    
    Input --> FieldSer
    Input --> ModelSer
    Input --> CompField
    Input --> FuncSer
    
    FieldSer --> CoreSchema
    ModelSer --> CoreSchema
    CompField --> CoreSchema
    FuncSer --> CoreSchema
    
    CoreSchema --> CoreSer
    CoreSer --> Output["Serialized Output<br/>(dict or JSON)"]
```

**Sources:** [pydantic/_internal/_decorators.py:92-132](), [tests/test_serialize.py:1-30]()

## Field Serializers

### Basic Usage

The `@field_serializer` decorator customizes serialization for specific fields. It is registered in the model's metadata and used during core schema generation via `FieldSerializerDecoratorInfo` [pydantic/_internal/_decorators.py:92-112]().

```python
from pydantic import BaseModel, field_serializer

class MyModel(BaseModel):
    x: int
    
    @field_serializer('x')
    def serialize_x(self, v: int) -> str:
        return f'{v:,}'
```

**Sources:** [pydantic/_internal/_decorators.py:92-112](), [tests/test_serialize.py:203-213]()

### Field Serializer Modes

Field serializers support two modes, defined in `FieldSerializerDecoratorInfo`:

| Mode | Description | Function Signature |
|------|-------------|-------------------|
| `plain` (default) | Replaces default serialization entirely. | `(self, value, [info]) -> Any` |
| `wrap` | Wraps default serialization, allowing manual invocation of the next handler. | `(self, value, handler, [info]) -> Any` |

**Sources:** [pydantic/_internal/_decorators.py:108-108](), [tests/test_serialize.py:394-403](), [tests/test_serialize.py:477-497]()

### Function Signatures and Info

Serializers can optionally accept a `FieldSerializationInfo` object (or `SerializationInfo` for model serializers), which provides metadata about the current serialization process (`info.mode`, `info.include`, `info.exclude`) [pydantic-core/src/serializers/extra.rs:23-36]().

Title: Serializer Signature Inspection
```mermaid
graph TD
    Func["Serializer Function"]
    Inspect["inspect_annotated_serializer()"]
    
    subgraph "Info Attributes"
        Mode["info.mode<br/>'python' | 'json'"]
        Exclude["info.exclude<br/>Set[int | str]"]
        Include["info.include<br/>Set[int | str]"]
    end
    
    Func --> Inspect
    Inspect -->|"Determines signature"| Core["core_schema.SerializerFunction"]
    Core --> Info["SerializationInfo"]
    Info --> Mode
    Info --> Exclude
    Info --> Include
```

**Sources:** [pydantic/_internal/_decorators.py:92-112](), [pydantic/functional_serializers.py:81-86](), [pydantic-core/src/serializers/type_serializers/function.rs:146-168]()

## Model Serializers

The `@model_serializer` decorator allows a single method to handle serialization for the entire model.

### Plain vs Wrap Mode
- **Plain**: The function returns the final serialized value. Default field serialization is skipped. [pydantic/_internal/_decorators.py:128-131]()
- **Wrap**: The function receives a `handler`. Calling `handler(self)` executes the default Pydantic serialization, which can then be modified. [pydantic/_internal/_decorators.py:128-131]()

**Sources:** [pydantic/_internal/_decorators.py:115-132](), [tests/test_serialize.py:428-497]()

## Computed Fields

The `@computed_field` decorator allows properties or cached properties to be included in the serialized output.

### Implementation Details
- Computed fields are compiled into `ComputedFields` structures inside `pydantic-core` during model schema generation [pydantic-core/src/serializers/computed_fields.rs:18-36]().
- They support `alias`, `title`, and `description` just like standard fields [tests/test_computed_fields.py:38-41]().
- In JSON Schema, they are marked as `readOnly: true` [tests/test_computed_fields.py:109-109]().

```python
from pydantic import BaseModel, computed_field

class Box(BaseModel):
    width: int
    height: int

    @computed_field
    @property
    def area(self) -> int:
        return self.width * self.height
```

**Sources:** [tests/test_computed_fields.py:28-68](), [pydantic-core/src/serializers/computed_fields.rs:17-36]()

## Functional Serializers (Annotated)

Serializers can be attached to types using `Annotated`. This is useful for reusable logic across different models.

- `PlainSerializer`: Replaces serialization for the type using `plain_serializer_function_ser_schema` [pydantic/functional_serializers.py:21-88]().
- `WrapSerializer`: Wraps serialization for the type via `WrapSerializerFunction` [pydantic/functional_serializers.py:90-173]().

**Sources:** [pydantic/functional_serializers.py:1-173](), [tests/test_serialize.py:84-131]()

## Advanced Serialization Features

### Conditional Serialization (`exclude_if`)
Fields and computed fields can be conditionally excluded from serialization based on a predicate callable via `serialization_exclude_if` [pydantic-core/src/serializers/fields.rs:35-82](), [pydantic-core/src/serializers/computed_fields.rs:58-65]().

### Polymorphic Serialization (`serialize_as_any`)
When using `serialize_as_any`, Pydantic forces the serializer to inspect the actual runtime type of the object rather than relying strictly on the declared field annotation type [pydantic-core/src/serializers/type_serializers/model.rs:162-167]().

### Serialization Conditions (`when_used`)
The `when_used` argument in decorators and functional serializers controls the context:
- `always`: Used for both `model_dump()` and `model_dump_json()` [pydantic/_internal/_decorators.py:110-110]().
- `json`: Only used for `model_dump_json()` [pydantic/_internal/_decorators.py:110-110]().
- `unless-none`: Skipped if the value is `None` [pydantic/_internal/_decorators.py:110-110]().
- `json-unless-none`: Only for JSON, and skipped if `None` [pydantic/_internal/_decorators.py:110-110]().

**Sources:** [pydantic/_internal/_decorators.py:110-110](), [pydantic-core/src/serializers/type_serializers/function.rs:122-129](), [tests/test_serialize.py:226-236]()

## Internal Implementation

### Decorator Registration
Decorators are collected by the metaclass system and stored as decorator info instances [pydantic/_internal/_decorators.py:92-147]().

Title: Decorator Metadata Classes
```mermaid
classDiagram
    class DecoratorInfos {
        +field_serializers: dict
        +model_serializers: dict
        +computed_fields: dict
    }
    class FieldSerializerDecoratorInfo {
        +fields: tuple
        +mode: str
        +when_used: str
        +return_type: Any
    }
    class ModelSerializerDecoratorInfo {
        +mode: str
        +return_type: Any
    }
    class ComputedFieldInfo {
        +wrapped_property: property
        +return_type: Any
    }
    DecoratorInfos *-- FieldSerializerDecoratorInfo
    DecoratorInfos *-- ModelSerializerDecoratorInfo
    DecoratorInfos *-- ComputedFieldInfo
```

**Sources:** [pydantic/_internal/_decorators.py:92-147]()

### Sequence Serialization
The internal Rust engine handles sequences, tuples, and general model fields by iterating through elements and dispatching to the appropriate `CombinedSerializer` instances, supporting exclusions and runtime options [pydantic-core/src/serializers/fields.rs:108-186](), [pydantic-core/src/serializers/type_serializers/tuple.rs:65-91]().

**Sources:** [pydantic-core/src/serializers/fields.rs:108-186](), [pydantic-core/src/serializers/type_serializers/tuple.rs:65-91]()

---

# Page: JSON Conversion

# JSON Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/pydantic_core.md](docs/api/pydantic_core.md)
- [docs/concepts/json.md](docs/concepts/json.md)
- [docs/examples/custom_validators.md](docs/examples/custom_validators.md)
- [docs/examples/files.md](docs/examples/files.md)
- [docs/examples/orms.md](docs/examples/orms.md)
- [docs/examples/queues.md](docs/examples/queues.md)
- [docs/examples/requests.md](docs/examples/requests.md)
- [docs/integrations/llms.md](docs/integrations/llms.md)
- [pydantic/json.py](pydantic/json.py)
- [tests/test_json.py](tests/test_json.py)
- [tests/test_parse.py](tests/test_parse.py)

</details>



This page covers JSON serialization and deserialization functionality in Pydantic. It explains how models and types are converted to and from JSON strings using methods like `model_dump_json()` and `model_validate_json()`, JSON encoding options for special values, custom encoders via `pydantic_encoder`, the `Json` type wrapper, `from_json`/`to_json` bindings from `pydantic-core`, and JSON-specific validation behavior.

## Overview

Pydantic provides JSON conversion through two primary mechanisms:

1.  **BaseModel methods**: `model_dump_json()` for serialization and `model_validate_json()` for deserialization.
2.  **TypeAdapter methods**: `dump_json()` and `validate_json()` for arbitrary types.

JSON parsing is handled by the Rust-based `pydantic-core` library using `jiter`, a fast and iterable JSON parser introduced in v2.5.0. This integration provides significant performance improvements and support for features like partial JSON parsing and `strict` mode validation.

Sources: [docs/concepts/json.md:10-15](), [docs/concepts/json.md:51-58](), [tests/test_json.py:1-58]()

## Core JSON Methods

### BaseModel JSON Methods

The `BaseModel` class provides the following JSON methods:

| Method | Purpose | Return Type |
| :--- | :--- | :--- |
| `model_dump_json()` | Serialize model instance to JSON string | `str` |
| `model_validate_json()` | Parse and validate JSON string to model instance | Model instance |

`model_dump_json()` accepts filtering parameters such as `exclude`, `include`, and `exclude_none`, along with JSON-specific encoding options defined in `ConfigDict`.

Sources: [tests/test_json.py:136-138](), [tests/test_json.py:234-236](), [docs/concepts/json.md:6-7]()

### TypeAdapter JSON Methods

For validating and serializing arbitrary types (like `list[Person]`) without a `BaseModel`, `TypeAdapter` provides:

```python
TypeAdapter[T].dump_json(instance: T) -> bytes
TypeAdapter[T].validate_json(data: str | bytes) -> T
```

Sources: [tests/test_json.py:93-94](), [docs/examples/files.md:123-129]()

## JSON Conversion Architecture

The following diagram bridges the high-level conversion concepts to the internal `pydantic-core` and Pydantic entities.

**JSON Conversion Entity Map**

```mermaid
graph TB
    subgraph "Python Space (pydantic)"
        MODEL["BaseModel"]
        TA["TypeAdapter"]
        CFG["ConfigDict"]
        WRAP["ConfigWrapper"]
        GEN["GenerateSchema"]
    end
    
    subgraph "Rust/Core Space (pydantic-core)"
        PV["pydantic_core.from_json"]
        PJ["pydantic_core.to_json"]
        SV["SchemaValidator"]
        SS["SchemaSerializer"]
        JITER["jiter (Rust Parser)"]
    end

    MODEL -- "model_validate_json()" --> SV
    TA -- "validate_json()" --> SV
    SV -- "calls" --> PV
    PV -- "uses" --> JITER

    MODEL -- "model_dump_json()" --> SS
    TA -- "dump_json()" --> SS
    SS -- "calls" --> PJ

    CFG -- "wrapped by" --> WRAP
    WRAP -- "informs" --> GEN
    GEN -- "produces" --> SV
    GEN -- "produces" --> SS
```

Sources: [docs/concepts/json.md:5-9](), [docs/concepts/json.md:51-58](), [tests/test_json.py:99-103](), [pydantic/_internal/_config.py:1-50]()

## Default JSON Encoding

Pydantic automatically converts Python types to JSON-compatible representations via `SchemaSerializer`.

| Python Type | JSON Representation | Example |
| :--- | :--- | :--- |
| `UUID` | String | `"ebcdab58-6eb8-46fb-a190-d07a33e9eac8"` |
| `datetime` | ISO 8601 string | `"2032-01-01T01:01:00Z"` |
| `timedelta` | ISO 8601 duration | `"P12DT34.000056S"` |
| `Decimal` | String | `"12.34"` |
| `bytes` | UTF-8 string (default) | `"this is bytes"` |
| `SecretStr` | Masked string | `"**********"` |
| `Enum` | Enum value | `"bar"` |
| `Color` | Name or Hex | `"black"` or `"#010c7b"` |

Sources: [tests/test_json.py:60-95]()

## JSON Specific Validation Behavior

### Strict Mode and JSON Parsing
When `strict=True` is set in `ConfigDict`, `model_validate()` (Python input) will reject types that aren't exact matches. However, `model_validate_json()` is "JSON-aware": it understands that JSON lacks types like `date` or `tuple`, and thus permits strings or arrays as valid inputs even in strict mode.

Sources: [docs/concepts/json.md:16-49]()

### Partial JSON Parsing
Introduced in v2.7.0, `pydantic_core.from_json` supports an `allow_partial` flag. This is useful for processing streaming outputs from LLMs where the JSON might be truncated.

```python
from pydantic_core import from_json
# Truncated JSON
partial_json = '{"name": "fluffy", "age'
data = from_json(partial_json, allow_partial=True)
# Result: {'name': 'fluffy'}
```

Sources: [docs/concepts/json.md:59-93]()

## Customization and Encoding Options

### ConfigDict Options
Pydantic provides several configuration options to control JSON behavior:

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `ser_json_inf_nan` | `'null'` | How to encode `inf` and `NaN` (can be `'strings'`) |
| `ser_json_bytes` | `'utf8'` | Encoding for bytes (`'base64'`, `'hex'`) |
| `ser_json_timedelta` | `'iso8601'` | Timedelta format (`'float'` for seconds) |
| `val_json_bytes` | `'utf8'` | How to parse bytes from JSON strings |

Sources: [tests/test_json.py:508-588]()

### Field Serializers
The `@field_serializer` decorator with `when_used='json'` allows overriding default serialization only for JSON output.

```python
class Model(BaseModel):
    a: datetime

    @field_serializer('a', when_used='json')
    def serialize_a(self, v: datetime, _info):
        return v.strftime('%Y-%m-%d')
```

Sources: [tests/test_json.py:179-189]()

### The Json Type Wrapper
The `Json` type (e.g., `Json[list[int]]`) can be used to describe a field that contains a JSON-encoded string which should be parsed and validated during model initialization.

Sources: [pydantic/types.py:1-50]()

### Legacy Encoders
The `pydantic_encoder` function remains available in `pydantic.deprecated.json` for use with standard library `json.dumps(obj, default=pydantic_encoder)`. This is primarily for backward compatibility or when using Pydantic types in non-Pydantic contexts.

Sources: [pydantic/deprecated/json.py:34](), [tests/test_json.py:120-121]()

## Data Flow: JSON Deserialization

**JSON Deserialization Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant BM as BaseModel.model_validate_json()
    participant SV as pydantic_core.SchemaValidator
    participant J as jiter (Rust)
    participant Core as pydantic_core.from_json()

    User->>BM: Raw JSON String
    BM->>SV: validate_json(data)
    SV->>Core: from_json(data)
    Core->>J: Parse Bytes/String
    J-->>Core: Python Dict/List
    Core-->>SV: Parsed Data
    SV->>SV: Validate against CoreSchema
    SV-->>BM: Validated Instance
    BM-->>User: Model Object
```

Sources: [docs/concepts/json.md:51-58](), [docs/api/pydantic_core.md:1-29](), [tests/test_json.py:101-103]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/validation_errors.md](docs/errors/validation_errors.md)
- [pydantic-core/python/pydantic_core/core_schema.py](pydantic-core/python/pydantic_core/core_schema.py)
- [pydantic-core/src/errors/types.rs](pydantic-core/src/errors/types.rs)
- [pydantic-core/src/serializers/shared.rs](pydantic-core/src/serializers/shared.rs)
- [pydantic-core/src/serializers/type_serializers/mod.rs](pydantic-core/src/serializers/type_serializers/mod.rs)
- [pydantic-core/src/validators/mod.rs](pydantic-core/src/validators/mod.rs)
- [pydantic-core/tests/test_errors.py](pydantic-core/tests/test_errors.py)
- [pydantic-core/tests/test_schema_functions.py](pydantic-core/tests/test_schema_functions.py)
- [pydantic/_internal/_schema_gather.py](pydantic/_internal/_schema_gather.py)
- [pydantic/error_wrappers.py](pydantic/error_wrappers.py)
- [tests/test_errors.py](tests/test_errors.py)

</details>



This page documents the error handling architecture of Pydantic, detailing the structure of `ValidationError` objects, Pydantic-specific error types (`PydanticCustomError`, `PydanticKnownError`, `PydanticUserError`), error customization, validation error references, and exception handling patterns.

---

## 1. Overview and Error Architecture

Pydantic's error handling is divided between runtime data validation, which is executed by the Rust-based core engine [pydantic-core/src/validators/mod.rs:115-182](), and model construction/configuration checks handled by the Python layer [pydantic/errors.py:82-102](). 

### System Error Flow

The following diagram bridges natural language error concepts to specific code entities within the Pydantic and `pydantic-core` codebase.

**Error Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        VE_CONCEPT["Validation Error (Data doesn't match type)"]
        UE_CONCEPT["Usage Error (Developer misconfigured model)"]
        CE_CONCEPT["Custom Error (Domain validation failure)"]
    end

    subgraph "Code Entity Space"
        VE_CODE["pydantic_core.ValidationError"]
        UE_CODE["pydantic.PydanticUserError"]
        CE_CODE["pydantic_core.PydanticCustomError"]
        KE_CODE["pydantic_core.PydanticKnownError"]
    end

    VE_CONCEPT -.-> VE_CODE
    UE_CONCEPT -.-> UE_CODE
    CE_CONCEPT -.-> CE_CODE
    
    VE_CODE --- CE_CODE
    VE_CODE --- KE_CODE

    style VE_CODE stroke-width:2px
    style UE_CODE stroke-width:2px
    style CE_CODE stroke-width:2px
```

Sources: [pydantic-core/tests/test_errors.py:14-23](), [tests/test_errors.py:7-13]()

---

## 2. ValidationError Structure and Location (`loc`)

`ValidationError` is the primary exception raised when input data fails to conform to a compiled schema [pydantic-core/src/validators/mod.rs:217](). It is defined in `pydantic-core` and re-exported across the Pydantic API [pydantic-core/tests/test_errors.py:14-23]().

### Error Detail Fields

Each `ValidationError` encapsulates one or more error items, each represented as a dictionary with specific metadata keys:

| Property | Type | Description |
| :--- | :--- | :--- |
| `type` | `str` | A machine-readable error identifier (e.g., `int_parsing`, `greater_than`) [pydantic-core/src/errors/types.rs:23-26](). |
| `loc` | `tuple[str \| int, ...]` | The path to the failing field or index within the input structure [docs/errors/validation_errors.md:43](). |
| `msg` | `str` | A human-readable explanation of the validation failure [pydantic-core/src/errors/types.rs:27-31](). |
| `input` | `Any` | The original input value that triggered the error [tests/test_errors.py:45](). |
| `ctx` | `dict` | Optional context dictionary providing parameter values (e.g., `{'gt': 5}`) [tests/test_errors.py:45](). |
| `url` | `str` | A documentation link reference for the error type. |

Sources: [pydantic-core/src/errors/types.rs:20-43](), [tests/test_errors.py:41-47]()

### Programmatic Access Methods

`ValidationError` instances provide Python methods to inspect and export errors:
- `errors(include_url=True)`: Returns a list of structured dictionaries [pydantic-core/tests/test_errors.py:101]().
- `error_count()`: Returns an integer count of all accumulated errors.
- `json(indent=None)`: Serializes the errors list into a JSON formatted string.

Sources: [pydantic-core/tests/test_errors.py:72-83](), [pydantic-core/tests/test_errors.py:101]()

---

## 3. Pydantic Error Types

### PydanticCustomError and PydanticKnownError

When writing functional validators (such as `@field_validator` or custom core functions), you can raise specialized exception classes provided by `pydantic-core`:

- **`PydanticCustomError`**: Instantiated with a custom error type string, a message template containing formatting keys, and an optional context dictionary [pydantic-core/tests/test_errors.py:28-35]().
- **`PydanticKnownError`**: Triggers a built-in error type from `pydantic-core` with optional contextual overrides [pydantic-core/tests/test_errors.py:151-158]().

```python
from pydantic_core import PydanticCustomError

def validate_positive(v):
    if v <= 0:
        raise PydanticCustomError('not_positive', 'Value {val} must be positive', {'val': v})
    return v
```

Sources: [pydantic-core/tests/test_errors.py:28-40](), [pydantic-core/tests/test_errors.py:151-158]()

### PydanticUserError and PydanticForbiddenQualifier

`PydanticUserError` is raised by Pydantic when a developer misuses the API or defines an invalid model configuration [tests/test_errors.py:11-22](). It inherits from `TypeError` and includes an error documentation code [tests/test_errors.py:17-19]().

`PydanticForbiddenQualifier` is raised when type qualifiers like `Required` or `NotRequired` are used outside of valid contexts [tests/test_errors.py:25-35]().

Sources: [tests/test_errors.py:11-22](), [tests/test_errors.py:25-35]()

---

## 4. Validation Error Reference and Customization

### Validation Error Reference

Pydantic-core maintains a registry of standard error types (`ErrorType`) that cover parsing, constraints, and structural validation [pydantic-core/src/errors/types.rs:20-43](). Common codes include:

| Error Type Code | Description |
| :--- | :--- |
| `arguments_type` | Function arguments input is not a tuple, list, or dict [docs/errors/validation_errors.md:10-12](). |
| `assertion_error` | An `assert` statement failed inside a validator [docs/errors/validation_errors.md:30-33](). |
| `bool_parsing` | String value cannot be coerced to boolean [docs/errors/validation_errors.md:55-58](). |
| `greater_than` | Numerical value is less than or equal to the `gt` limit [tests/test_errors.py:42](). |
| `missing` | A required field or dictionary key was not supplied [pydantic-core/src/errors/types.rs:178](). |

Sources: [docs/errors/validation_errors.md:1-54](), [pydantic-core/src/errors/types.rs:160-187]()

### Customizing Error Messages

Custom error messages can be achieved by catching `ValidationError`, iterating over `.errors()`, and mapping error types to user-friendly text or translating context variables.

Sources: [tests/test_errors.py:41-47]()

---

## 5. Exception Handling Patterns

### Pipeline and Exception Flow

The execution flow from user input through `SchemaValidator.validate_python()` to exception handling is structured as follows:

**Validation Pipeline and Exception Catching**

```mermaid
graph TD
    subgraph "Execution"
        START["Input Data"] --> MV["BaseModel.model_validate()"]
        MV --> VAL["SchemaValidator.validate_python()"]
    end

    subgraph "Exception Handling"
        VAL -- "Success" --> INST["Validated Model Instance"]
        VAL -- "ValidationError" --> VE_CATCH["except ValidationError as exc"]
        VE_CATCH --> LOG["exc.errors()"]
        
        MV -- "Configuration Error" --> UE_CATCH["except PydanticUserError"]
    end

    style VAL stroke-width:2px
    style VE_CATCH stroke-dasharray: 5 5
    style UE_CATCH stroke-dasharray: 5 5
```

Sources: [pydantic-core/src/validators/mod.rs:185-218](), [tests/test_errors.py:11-22]()

### Hiding Input Data in Errors

To prevent sensitive input data from appearing in logs or error representations [pydantic-core/python/pydantic_core/core_schema.py:75-77](), configure `hide_input_in_errors=True` in `CoreConfig` or use `hide_input=True` when constructing exceptions programmatically [tests/test_errors.py:37-47]().

Sources: [pydantic-core/python/pydantic_core/core_schema.py:75-77](), [tests/test_errors.py:37-47]()

### Raising Standard Exceptions in Validators

When writing validation functions, raising standard Python exceptions like `ValueError`, `TypeError`, or `AssertionError` is automatically caught by `pydantic-core` and transformed into structured validation errors [docs/errors/validation_errors.md:30-46]().

Sources: [docs/errors/validation_errors.md:30-46](), [pydantic-core/tests/test_errors.py:28-83]()

---

# Page: Schema Generation

# Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_core_metadata.py](pydantic/_internal/_core_metadata.py)
- [pydantic/_internal/_generate_schema.py](pydantic/_internal/_generate_schema.py)
- [pydantic/json_schema.py](pydantic/json_schema.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



## Purpose and Scope

This page documents Pydantic's schema generation system, which converts Python type annotations into executable validation schemas. The system transforms type hints, field definitions, and constraints into `pydantic-core` `CoreSchema` objects that drive validation and serialization, as well as generating JSON Schemas for documentation and client generation.

As a parent page, this overview outlines the high-level architecture. For detailed technical information, refer to the child pages:
- **Core Schema Generation**: Detailed look at the `GenerateSchema` class [pydantic/_internal/_generate_schema.py:335-368](), schema types, field processing, and the `clean_schema` finalization step. See [Core Schema Generation](#5.1).
- **JSON Schema Generation**: Documenting `GenerateJsonSchema` [pydantic/json_schema.py:137-160](), schema modes (`validation` vs `serialization`), customization via `__get_pydantic_json_schema__`, and ref configuration. See [JSON Schema Generation](#5.2).
- **Discriminated Unions**: Optimized union handling, the `Discriminator` class, `apply_discriminator`, and internal implementation in `_discriminated_union.py`. See [Discriminated Unions](#5.3).

Sources: [pydantic/_internal/_generate_schema.py:1-50](), [pydantic/json_schema.py:1-10]()

---

## Schema Generation Pipeline Architecture

The following diagram bridges the "Natural Language Space" of user-defined types to the "Code Entity Space" of internal Pydantic classes and modules.

**Schema Generation Pipeline Architecture**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TA["TypeAnnotations<br/>int, str, List, BaseModel"]
        FD["FieldDefinitions<br/>pydantic.fields.FieldInfo"]
        CT["CustomTypes<br/>__get_pydantic_core_schema__"]
    end
    
    subgraph "CodeEntitySpace"
        GS["GenerateSchema<br/>pydantic._internal._generate_schema"]
        NS["NsResolver<br/>pydantic._internal._namespace_utils"]
        TR["TypeResolution<br/>_typing_extra.eval_type_backport"]
        MD["MetadataProcessing<br/>pydantic._internal._known_annotated_metadata"]
        CS["CoreSchema<br/>pydantic_core.core_schema"]
    end
    
    TA --> GS
    FD --> GS
    CT --> GS
    
    GS --> NS
    GS --> TR
    TR --> MD
    MD --> CS
```

The transformation pipeline resolves type hints, evaluates forward references via `NsResolver`, and extracts metadata to build the underlying `CoreSchema` dictionaries.

Sources: [pydantic/_internal/_generate_schema.py:702-739](), [pydantic/_internal/_namespace_utils.py:1-20]()

---

## Core Schema Generation

The `GenerateSchema` class [pydantic/_internal/_generate_schema.py:335-368]() orchestrates the creation of `CoreSchema` dictionaries. It traverses type annotations, processes container types (`list`, `dict`, `set`), handles `BaseModel` structures, and coordinates with `_schema_gather.py` for recursive reference collection and cleanup.

For detailed information on schema types, field processing, definition gathering, and the `clean_schema` finalization step, see [Core Schema Generation](#5.1).

Sources: [pydantic/_internal/_generate_schema.py:335-368](), [pydantic/_internal/_schema_gather.py:1-30]()

---

## JSON Schema Generation and Consumption Architecture

The following diagram bridges user-facing schema consumption options to the underlying code entities responsible for JSON Schema and Rust engine bindings.

**Schema Consumption and Output Architecture**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CS["CoreSchema<br/>pydantic_core.core_schema"]
        GJS["GenerateJsonSchema<br/>pydantic.json_schema.GenerateJsonSchema"]
        SV["SchemaValidator<br/>pydantic_core.SchemaValidator"]
        SS["SchemaSerializer<br/>pydantic_core.SchemaSerializer"]
    end
    
    subgraph "ConsumerSpace"
        JS["model_json_schema()<br/>BaseModel.model_json_schema"]
        TAJS["TypeAdapter.json_schema()<br/>pydantic.type_adapter.TypeAdapter"]
        VAL["model_validate()<br/>Validation Execution"]
    end
    
    CS --> GJS
    CS --> SV
    CS --> SS
    
    GJS --> JS
    GJS --> TAJS
    SV --> VAL
```

Sources: [pydantic/json_schema.py:137-160](), [pydantic/_internal/_generate_schema.py:42-52]()

---

## JSON Schema Generation

Pydantic generates JSON Schemas directly from compiled `CoreSchema` objects using `GenerateJsonSchema` [pydantic/json_schema.py:137-160](). It supports customization via `__get_pydantic_json_schema__`, distinct validation and serialization modes (`JsonSchemaMode`), helper utilities like `models_json_schema` [pydantic/json_schema.py:74](), and customizable reference templates (`DEFAULT_REF_TEMPLATE`) [pydantic/json_schema.py:116]().

For detailed documentation, customization hooks, and configuration, see [JSON Schema Generation](#5.2).

Sources: [pydantic/json_schema.py:38-120]()

---

## Discriminated Unions

Discriminated (or tagged) unions allow Pydantic to efficiently validate union types by inspecting a specific discriminator field rather than attempting validation against every candidate schema sequentially. The logic is managed through the `Discriminator` class and implemented internally in `_discriminated_union.py`.

For details on union optimization, smart union behavior, and tag application, see [Discriminated Unions](#5.3).

Sources: [pydantic/_internal/_discriminated_union.py:1-50]()

---

## Child Pages

- [Core Schema Generation](#5.1)
- [JSON Schema Generation](#5.2)
- [Discriminated Unions](#5.3)

---

# Page: Core Schema Generation

# Core Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic-core/.mypy-stubtest-allowlist](pydantic-core/.mypy-stubtest-allowlist)
- [pydantic-core/README.md](pydantic-core/README.md)
- [pydantic-core/python/pydantic_core/_pydantic_core/__init__.pyi](pydantic-core/python/pydantic_core/_pydantic_core/__init__.pyi)
- [pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi](pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi)
- [pydantic-core/src/lib.rs](pydantic-core/src/lib.rs)
- [pydantic-core/src/schema_gather.rs](pydantic-core/src/schema_gather.rs)
- [pydantic/_internal/_core_metadata.py](pydantic/_internal/_core_metadata.py)
- [pydantic/_internal/_core_utils.py](pydantic/_internal/_core_utils.py)
- [pydantic/_internal/_discriminated_union.py](pydantic/_internal/_discriminated_union.py)
- [pydantic/_internal/_generate_schema.py](pydantic/_internal/_generate_schema.py)
- [pydantic/_internal/_known_annotated_metadata.py](pydantic/_internal/_known_annotated_metadata.py)
- [pydantic/_internal/_repr.py](pydantic/_internal/_repr.py)
- [pydantic/_internal/_validators.py](pydantic/_internal/_validators.py)
- [pydantic/json_schema.py](pydantic/json_schema.py)
- [tests/test_annotated.py](tests/test_annotated.py)
- [tests/test_fields.py](tests/test_fields.py)
- [tests/test_internal.py](tests/test_internal.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_schema_gather.py](tests/test_schema_gather.py)
- [tests/test_type_alias_type.py](tests/test_type_alias_type.py)

</details>



Core Schema Generation is the foundational system in Pydantic that converts Python type annotations into `CoreSchema` dictionaries. These dictionaries serve as the intermediate representation that `pydantic-core` (the Rust validation engine) compiles into high-performance validators and serializers.

Sources:
- [pydantic/_internal/_generate_schema.py:1-2]()

---

## The GenerateSchema Class

The `GenerateSchema` class located in `pydantic/_internal/_generate_schema.py` is the central orchestrator responsible for transforming Python types, annotations, and models into core schemas. It maintains the internal state required for resolving recursive references, managing generic type variables, and applying configuration rules.

### Class Architecture and Data Flow

```mermaid
graph TD
    subgraph "Input Space (Python)"
        T["TypeAnnotation"]
        C["ConfigDict"]
        NR["NsResolver"]
    end

    subgraph "GenerateSchema Entity [pydantic/_internal/_generate_schema.py]"
        GS["GenerateSchema"]
        GS_GEN["generate_schema"]
        GS_MATCH["_common_type_schema"]
        GS_DEFS["self.defs"]
    end

    subgraph "Logic Branches"
        B1["CustomSchema: __get_pydantic_core_schema__"]
        B2["StandardSchema: _model_schema / _list_schema"]
        B3["AnnotatedSchema: _annotated_schema"]
    end

    subgraph "Output Space (pydantic-core)"
        CS["CoreSchemaTypedDict"]
    end

    T --> GS_GEN
    C --> GS
    NR --> GS
    GS_GEN --> GS_MATCH
    GS_MATCH --> B1
    GS_MATCH --> B2
    GS_MATCH --> B3
    B1 --> GS_DEFS
    B2 --> GS_DEFS
    B3 --> GS_DEFS
    GS_DEFS --> CS
```
Sources:
- [pydantic/_internal/_generate_schema.py:318-342]()
- [pydantic/_internal/_generate_schema.py:679-716]()
- [pydantic/_internal/_generate_schema.py:843-889]()

### Key Initialization Components
- **`ConfigWrapper`**: Manages configuration inheritance and flags (e.g., `strict`, `from_attributes`) that alter schema generation behavior [pydantic/_internal/_generate_schema.py:321-325]().
- **`NsResolver`**: Manages namespace resolution for forward references and string type hints [pydantic/_internal/_generate_schema.py:326-328]().
- **`typevars_map`**: Maps generic `TypeVar` parameters to concrete types during generic specialization [pydantic/_internal/_generate_schema.py:329-331]().

Sources:
- [pydantic/_internal/_generate_schema.py:318-342]()

---

## Schema Traversal and Reference Collection

Generating schemas for complex, recursive, or mutually referencing types requires managing shared definitions and preventing infinite recursion during traversal.

### Reference Management and Gathering
The schema generation system utilizes utilities from `pydantic/_internal/_schema_gather.py` (via `gather_schemas_for_cleaning`) to identify and consolidate `definition-ref` schemas, ensuring all referenced types are correctly registered in definitions [pydantic/_internal/_schema_gather.py:49]().

```mermaid
sequenceDiagram
    participant GS as "GenerateSchema"
    participant SG as "_schema_gather.py"
    participant CS as "CoreSchema"

    GS->>GS: "generate_schema(MyModel)"
    GS->>GS: "Encounter Recursive Ref"
    GS->>GS: "Create definition-ref"
    GS->>SG: "gather_schemas_for_cleaning(schema)"
    SG->>SG: "Walk Schema Tree"
    SG->>SG: "Collect all ref keys"
    SG-->>GS: "List of Required Definitions"
    GS->>GS: "clean_schema(schema)"
```
Sources:
- [pydantic/_internal/_generate_schema.py:115-115]()
- [pydantic/_internal/_schema_gather.py:1-25]()

---

## Field Processing Logic

For `BaseModel` and Pydantic dataclasses, individual fields are processed via dedicated collection functions such as `rebuild_model_fields` and `collect_dataclass_fields` [pydantic/_internal/_generate_schema.py:104-109]().

### Field Schema Generation Steps
1. **Metadata Extraction**: Extracts validation constraints (e.g., `gt`, `max_length`) from `Annotated` metadata or `FieldInfo` objects [pydantic/_internal/_generate_schema.py:1654-1670]().
2. **Alias Application**: Configures `validation_alias`, `serialization_alias`, and alias priorities based on field settings or global generators [pydantic/_internal/_generate_schema.py:1720-1745]().
3. **Decorator Integration**: Wraps field schemas with validation handlers (`function-before`, `function-after`, `function-wrap`) when `@field_validator` decorators are attached [pydantic/_internal/_generate_schema.py:1020-1045]().

Sources:
- [pydantic/_internal/_generate_schema.py:104-109]()
- [pydantic/_internal/_generate_schema.py:1654-1745]()

---

## Discriminated Unions

Pydantic optimizes standard `Union` types into high-performance `tagged-union` schemas when a discriminator is specified. This translation is coordinated by `apply_discriminator` in `pydantic/_internal/_discriminated_union.py`.

- **Inference**: The system inspects union variants to match `Literal` type definitions on the discriminator field [pydantic/_internal/_discriminated_union.py:73-84]().
- **Validation**: Verifies that all union members contain the designated discriminator field with compatible types [pydantic/_internal/_discriminated_union.py:34-61]().

Sources:
- [pydantic/_internal/_discriminated_union.py:34-68]()
- [pydantic/_internal/_discriminated_union.py:73-138]()

---

## Finalization: clean_schema

The final step in core schema generation is `clean_schema`. This method prepares the generated schema structure prior to binding with `pydantic-core`:

1. **Reference Finalization**: Verifies that all `definition-ref` targets resolve to existing definitions [pydantic/_internal/_generate_schema.py:664-666]().
2. **Inlining and Simplification**: Flattens unnecessary wrapper layers and inlines single-use subschemas.
3. **Metadata Sanitization**: Strips transient internal metadata used during generation (such as JSON schema callbacks) [pydantic/_internal/_core_utils.py:112-136]().

### CoreSchema Structure
The resulting schema conforms to the `CoreSchema` definition provided by `pydantic-core`.

| Key | Purpose |
| :--- | :--- |
| `type` | Identifies the schema type (e.g., `'list'`, `'model'`, `'int'`). |
| `ref` | Optional unique identifier string used for recursive definitions. |
| `metadata` | Dictionary container for Pydantic extensions and JSON Schema metadata. |
| `schema` | Inner schema container for wrapper types (e.g., `'nullable'`). |

Sources:
- [tests/test_internal.py:28-34]()
- [pydantic/_internal/_core_utils.py:112-136]()
- [pydantic/_internal/_core_metadata.py:13-45]()

---

# Page: JSON Schema Generation

# JSON Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/standard_library_types.md](docs/api/standard_library_types.md)
- [docs/concepts/json_schema.md](docs/concepts/json_schema.md)
- [pydantic-core/src/input/input_abstract.rs](pydantic-core/src/input/input_abstract.rs)
- [pydantic-core/src/input/input_json.rs](pydantic-core/src/input/input_json.rs)
- [pydantic-core/src/input/input_python.rs](pydantic-core/src/input/input_python.rs)
- [pydantic-core/src/input/input_string.rs](pydantic-core/src/input/input_string.rs)
- [pydantic-core/src/serializers/infer.rs](pydantic-core/src/serializers/infer.rs)
- [pydantic-core/src/serializers/ob_type.rs](pydantic-core/src/serializers/ob_type.rs)
- [pydantic/_internal/_core_metadata.py](pydantic/_internal/_core_metadata.py)
- [pydantic/_internal/_generate_schema.py](pydantic/_internal/_generate_schema.py)
- [pydantic/json_schema.py](pydantic/json_schema.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)

</details>



**Purpose**: This page documents Pydantic's JSON Schema generation system, which produces JSON Schema (Draft 2020-12) compliant documents from Pydantic models, dataclasses, typed dicts, and arbitrary types via [`TypeAdapter`][pydantic.type_adapter.TypeAdapter].

**Scope**: This page covers the `GenerateJsonSchema` class, public entry points (`model_json_schema()`, `json_schema()`, `models_json_schema()`), schema modes (validation vs. serialization), customization mechanisms (`__get_pydantic_json_schema__`, `json_schema_extra`), and the reference management / `ref_template` configuration system.

---

## Overview & Architecture

Pydantic generates JSON Schema documents by traversing its internal core validation/serialization schema (`CoreSchema`) and translating each node into standard JSON Schema constructs. The primary engine driving this transformation is [`GenerateJsonSchema`][pydantic.json_schema.GenerateJsonSchema].

Title: JSON Schema Generation Flow
```mermaid
graph TB
    subgraph "Input Entities"
        BM["BaseModel<br/>pydantic/main.py"]
        TA["TypeAdapter<br/>pydantic/type_adapter.py"]
        DC["Pydantic Dataclass<br/>pydantic/dataclasses.py"]
    end
    
    subgraph "Core Schema Generation"
        GS["GenerateSchema<br/>pydantic/_internal/_generate_schema.py"]
        CS["CoreSchema<br/>pydantic_core.CoreSchema"]
    end
    
    subgraph "JSON Schema Layer"
        GJS["GenerateJsonSchema<br/>pydantic/json_schema.py"]
        HANDLER["GetJsonSchemaHandler<br/>pydantic/annotated_handlers.py"]
    end
    
    subgraph "Output Formats"
        VJS["Validation Schema (Input)"]
        SJS["Serialization Schema (Output)"]
    end
    
    BM --> GS
    TA --> GS
    DC --> GS
    GS --> CS
    CS --> GJS
    GJS --> HANDLER
    GJS --> VJS
    GJS --> SJS
```

Sources: [pydantic/json_schema.py:1-10](), [pydantic/_internal/_generate_schema.py:1-2]()

---

## Public Entry Points

### BaseModel.model_json_schema()
The [`BaseModel.model_json_schema`][pydantic.main.BaseModel.model_json_schema] method compiles and returns a jsonable dictionary representing the JSON schema of a model.

```python
from pydantic import BaseModel, Field

class ApplePie(BaseModel):
    snap: float = Field(alias='Snap')
    crackle: int = Field(10, alias='Crackle')

schema = ApplePie.model_json_schema(by_alias=True)
```

**Parameters**:
- `by_alias` (bool): Whether to use field aliases for property names. [pydantic/main.py:348-348]()
- `ref_template` (str): Template string for references (default: `'#/$defs/{model}'`). [pydantic/json_schema.py:116-117]()
- `schema_generator` (type[`GenerateJsonSchema`]): Custom generator class. [pydantic/main.py:350-350]()
- `mode` (`JsonSchemaMode`): `'validation'` or `'serialization'`. [pydantic/json_schema.py:79-87]()

Sources: [pydantic/main.py:340-375](), [tests/test_json_schema.py:126-143]()

### TypeAdapter.json_schema()
For non-model types, [`TypeAdapter.json_schema`][pydantic.type_adapter.TypeAdapter.json_schema] provides an equivalent interface.

```python
from pydantic import TypeAdapter

ta = TypeAdapter(list[int])
schema = ta.json_schema()
```

Sources: [pydantic/type_adapter.py:510-567](), [tests/test_json_schema.py:81-88]()

### models_json_schema()
When generating schemas for multiple distinct models or types simultaneously (ensuring shared definitions do not collide or duplicate), [`models_json_schema`][pydantic.json_schema.models_json_schema] is invoked.

Sources: [pydantic/json_schema.py:2441-2560]()

---

## Schema Modes: Validation vs. Serialization

Pydantic supports two distinct JSON Schema modes defined by [`JsonSchemaMode`][pydantic.json_schema.JsonSchemaMode]:

1. **`'validation'`**: Describes the structure of **input data** accepted by validators. Fields with defaults are optional in `required` but present in properties.
2. **`'serialization'`**: Describes the structure of **output data** produced after serialization. This includes computed fields (`@computed_field`) and respects serialization-specific serializers.

Title: Mode-Based Schema Resolution
```mermaid
graph TD
    START["GenerateJsonSchema.generate_inner(schema)"] --> CHECK_MODE{"mode == 'serialization'<br/>and has 'serialization' key?"}
    
    CHECK_MODE -->|Yes| SER_SCHEMA["Extract serialization core schema"]
    CHECK_MODE -->|No| STD_SCHEMA["Process standard core schema"]
    
    SER_SCHEMA --> CHECK_WHEN_USED{"when_used check"}
    CHECK_WHEN_USED -->|Adds Null| NULL_UNION["Wrap in union with null"]
    CHECK_WHEN_USED -->|Standard| DISPATCH["Dispatch to schema type handler"]
    
    STD_SCHEMA --> DISPATCH
    NULL_UNION --> DISPATCH
```

Sources: [pydantic/json_schema.py:79-87](), [pydantic/json_schema.py:498-512]()

---

## Customization Mechanisms

### __get_pydantic_json_schema__
Custom types and annotated wrappers can define a `__get_pydantic_json_schema__` method or handler function to take complete control over how they are represented in the JSON Schema.

```python
from pydantic import GetJsonSchemaHandler
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

class CustomType:
    @classmethod
    def __get_pydantic_json_schema__(
        cls, core_schema: CoreSchema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        field_schema = handler(core_schema)
        field_schema.update({'x-custom-property': True})
        return field_schema
```

Sources: [pydantic/json_schema.py:554-581](), [pydantic/annotated_handlers.py:1-50]()

### json_schema_extra
Both [`ConfigDict`][pydantic.config.ConfigDict] and [`Field`][pydantic.fields.Field] accept `json_schema_extra`, which can be a `dict` or a callable that mutates the generated JSON schema node in-place.

Sources: [pydantic/_internal/_core_metadata.py:42-45](), [pydantic/json_schema.py:2181-2246]()

### Custom GenerateJsonSchema Subclasses
For deep architectural overrides (e.g., custom title generation or modified keyword mappings), users can subclass [`GenerateJsonSchema`][pydantic.json_schema.GenerateJsonSchema] and pass it to `model_json_schema(schema_generator=MyCustomGenerator)`.

Sources: [pydantic/json_schema.py:223-348](), [tests/test_json_schema.py:64-75]()

---

## Reference System and `ref_template`

Pydantic manages definitions and references using three distinct reference layers:
1. `CoreRef`: Internal core schema references (e.g., fully qualified class paths or IDs). [pydantic/json_schema.py:122-122]()
2. `DefsRef`: Keys in the `$defs` definitions dictionary (e.g., `'ApplePie'`). [pydantic/json_schema.py:125-125]()
3. `JsonRef`: JSON pointer references used in properties (e.g., `'#/$defs/ApplePie'`). [pydantic/json_schema.py:128-128]()

### ref_template Configuration
The format of `$ref` values is governed by `ref_template`, which defaults to `DEFAULT_REF_TEMPLATE` (`'#/$defs/{model}'`).

```python
class ApplePie(BaseModel):
    model_config = ConfigDict(title='Apple Pie')

schema = ApplePie.model_json_schema(ref_template='foobar/{model}.json')
# Results in references formatted as: {'$ref': 'foobar/ApplePie.json'}
```

Title: Reference System Data Flow
```mermaid
graph LR
    subgraph "Core Representation"
        CS["CoreSchema<br/>with 'ref' key"]
    end
    
    subgraph "GenerateJsonSchema Mapping"
        CR["CoreRef"] --> DR["DefsRef"]
        DR --> JR["JsonRef<br/>using ref_template"]
    end
    
    subgraph "JSON Output"
        DEFS["$defs object"]
        PROP["Property with $ref"]
    end
    
    CS --> CR
    DR --> DEFS
    JR --> PROP
```

Sources: [pydantic/json_schema.py:116-133](), [tests/test_json_schema.py:178-213]()

---

Sources: [pydantic/json_schema.py:1-3217](), [pydantic/main.py:340-430](), [pydantic/type_adapter.py:510-567](), [tests/test_json_schema.py:1-213]()

---

# Page: Discriminated Unions

# Discriminated Unions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/dataclasses.md](docs/concepts/dataclasses.md)
- [docs/concepts/strict_mode.md](docs/concepts/strict_mode.md)
- [docs/concepts/unions.md](docs/concepts/unions.md)
- [docs/concepts/validation_decorator.md](docs/concepts/validation_decorator.md)
- [docs/errors/errors.md](docs/errors/errors.md)
- [docs/integrations/aws_lambda.md](docs/integrations/aws_lambda.md)
- [docs/integrations/datamodel_code_generator.md](docs/integrations/datamodel_code_generator.md)
- [pydantic-core/src/errors/value_exception.rs](pydantic-core/src/errors/value_exception.rs)
- [pydantic-core/src/input/return_enums.rs](pydantic-core/src/input/return_enums.rs)
- [pydantic-core/src/serializers/filter.rs](pydantic-core/src/serializers/filter.rs)
- [pydantic-core/src/serializers/type_serializers/literal.rs](pydantic-core/src/serializers/type_serializers/literal.rs)
- [pydantic-core/src/serializers/type_serializers/union.rs](pydantic-core/src/serializers/type_serializers/union.rs)
- [pydantic-core/src/validators/enum_.rs](pydantic-core/src/validators/enum_.rs)
- [pydantic-core/src/validators/literal.rs](pydantic-core/src/validators/literal.rs)
- [pydantic-core/src/validators/union.rs](pydantic-core/src/validators/union.rs)
- [pydantic/_internal/_core_utils.py](pydantic/_internal/_core_utils.py)
- [pydantic/_internal/_discriminated_union.py](pydantic/_internal/_discriminated_union.py)
- [pydantic/_internal/_known_annotated_metadata.py](pydantic/_internal/_known_annotated_metadata.py)
- [pydantic/_internal/_repr.py](pydantic/_internal/_repr.py)
- [pydantic/_internal/_validators.py](pydantic/_internal/_validators.py)
- [tests/test_annotated.py](tests/test_annotated.py)
- [tests/test_fields.py](tests/test_fields.py)
- [tests/test_internal.py](tests/test_internal.py)
- [tests/test_type_alias_type.py](tests/test_type_alias_type.py)

</details>



## Purpose and Scope

This page documents Pydantic's discriminated union system, which optimizes union validation by using a discriminator field to determine which union member to validate against. This page covers the internal implementation of discriminated unions in the schema generation pipeline, including the `Discriminator` class, `apply_discriminator` function, and the `_discriminated_union.py` internal logic.

For general information about union validation modes and user-facing APIs, see the [documentation on unions](../docs/concepts/unions.md). For broader schema generation concepts, see [Core Schema Generation](#5.1) and [JSON Schema Generation](#5.2).

Sources: [pydantic/_internal/_discriminated_union.py:33-70](), [docs/concepts/unions.md:1-23]()

## Overview

Discriminated unions (also called "tagged unions") provide an optimization for union validation by examining a specific discriminator field to determine which union member should be validated. This eliminates the need to attempt validation against multiple union members, improving both performance and error messages.

**Key Benefits:**
- **Performance**: Only one union motor/member is validated instead of potentially all members.
- **Better errors**: Validation errors are specific to the identified member, avoiding `anyOf` noise.
- **Type safety**: Guaranteed at validation time based on literal discriminator values.

### Union Validation Architecture

This diagram bridges natural language concepts of union validation to the underlying code entities in `pydantic-core` and Pydantic internals.

Title: "Union Validation Architecture Mapping"
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        StandardUnion["Standard Union Validation"]
        SmartLogic["Smart Mode Scoring"]
        DiscriminatedUnion["Discriminated Union Optimization"]
    end

    subgraph CodeEntity["Code Entity Space"]
        CoreUnion["core_schema.union_schema<br/>(pydantic-core/src/validators/union.rs)"]
        SmartValidator["core_schema.UnionValidator"]
        ApplyDisc["apply_discriminator()<br/>(pydantic/_internal/_discriminated_union.py:33-70)"]
        InferredDisc["_ApplyInferredDiscriminator<br/>(pydantic/_internal/_discriminated_union.py:72-137)"]
        TaggedUnion["core_schema.tagged_union_schema"]
    end

    StandardUnion --> CoreUnion
    SmartLogic --> SmartValidator
    DiscriminatedUnion --> ApplyDisc
    ApplyDisc --> InferredDisc
    InferredDisc --> TaggedUnion
```

Sources: [pydantic/_internal/_discriminated_union.py:33-137](), [pydantic/_internal/_discriminated_union.py:73-84]()

## Core Components

### Discriminator Class

The `Discriminator` class defines how to identify which union member to use. It supports both simple string discriminators and complex extraction logic via callables.

- **Definition**: Defined in `pydantic.types` and processed in `pydantic/_internal/_discriminated_union.py`.
- **Key Attributes**: 
  - `discriminator`: Either a string field name or a callable extracting the discriminator value.
  - `_convert_schema`: A method transforming a standard union schema into a tagged union schema using custom logic [pydantic/_internal/_discriminated_union.py:63-68]().

Sources: [pydantic/_internal/_discriminated_union.py:61-68]()

### apply_discriminator Function

The `apply_discriminator` function is the primary entry point for transforming a `CoreSchema` union into a discriminated union schema [pydantic/_internal/_discriminated_union.py:33-70]().

Title: "Data Flow of apply_discriminator"
```mermaid
graph TB
    InputSchema["core_schema.CoreSchema"]
    ParamDisc["discriminator: str | Discriminator"]
    ParamDefs["definitions: dict[str, CoreSchema]"]

    InputSchema --> ApplyFunc["apply_discriminator()<br/>(pydantic/_internal/_discriminated_union.py:33-70)"]
    ParamDisc --> ApplyFunc
    ParamDefs --> ApplyFunc

    ApplyFunc --> IsDiscriminatorObj{"isinstance(discriminator, Discriminator)?"}
    IsDiscriminatorObj -->|Yes| CheckStr{"isinstance(discriminator.discriminator, str)?"}
    CheckStr -->|Yes| ExtractStr["Extract string value"]
    CheckStr -->|No| CustomConvert["discriminator._convert_schema()<br/>(pydantic/_internal/_discriminated_union.py:67)"]
    IsDiscriminatorObj -->|No| UseDirect["Use string directly"]

    ExtractStr --> InitInferred["_ApplyInferredDiscriminator<br/>(pydantic/_internal/_discriminated_union.py:85)"]
    UseDirect --> InitInferred

    InitInferred --> RunApply["apply(schema)<br/>(pydantic/_internal/_discriminated_union.py:140)"]
    RunApply --> OutputSchema["CoreSchema<br/>(tagged-union)"]
    CustomConvert --> OutputSchema
```

Sources: [pydantic/_internal/_discriminated_union.py:33-70]()

### _ApplyInferredDiscriminator Class

The `_ApplyInferredDiscriminator` class performs the heavy lifting of introspecting union choices and building the `tagged_union` mapping [pydantic/_internal/_discriminated_union.py:72-137]().

**Internal State Attributes:**
- `_choices_to_handle`: A stack of choices to add to the tagged union [pydantic/_internal/_discriminated_union.py:133-135]().
- `_tagged_union_choices`: A dictionary mapping hashable tags to their corresponding `CoreSchema` [pydantic/_internal/_discriminated_union.py:133-135]().
- `_should_be_nullable`: Tracks if `None` is an allowed value in the union [pydantic/_internal/_discriminated_union.py:111-117]().

Sources: [pydantic/_internal/_discriminated_union.py:72-137]()

## Schema Transformation Process

### Extracting Discriminator Values

The transformation process relies on finding a `Literal` field in each union member that matches the discriminator name.

Title: "Discriminator Field Extraction Flow"
```mermaid
graph TB
    UnionChoice["Union Choice Schema"]
    UnionChoice --> FindField["_find_discriminator_field()<br/>(pydantic/_internal/_discriminated_union.py:344)"]

    FindField --> FieldExists{"Field found?"}
    FieldExists -->|No| RaiseErr1["Raise PydanticUserError:<br/>Missing discriminator field"]
    FieldExists -->|Yes| CheckLiteral{"Is field type Literal?"}

    CheckLiteral -->|No| RaiseErr2["Raise PydanticUserError:<br/>Discriminator must be Literal"]
    CheckLiteral -->|Yes| ExtractValues["Extract Literal values"]

    ExtractValues --> CheckAlias{"Validate Aliases"}
    CheckAlias -->|Mismatch| RaiseErr3["Raise PydanticUserError:<br/>Conflicting aliases"]
    CheckAlias -->|Match| RegisterTag["Register tag in _tagged_union_choices"]
```

**Key Implementation Details:**
- **Alias Consistency**: Pydantic enforces that all members of a discriminated union use the same alias for the discriminator field [pydantic/_internal/_discriminated_union.py:96-109]().
- **Multiple Tags**: A single choice can support multiple tags if defined as `Literal['a', 'b']` [pydantic/_internal/_discriminated_union.py:264-342]().
- **Field Discovery**: Searches through `model-field`, `dataclass-field`, and `typed-dict-field` schemas [pydantic/_internal/_core_utils.py:27-33](), [pydantic/_internal/_discriminated_union.py:344-410]().

Sources: [pydantic/_internal/_discriminated_union.py:264-410](), [pydantic/_internal/_core_utils.py:27-33]()

### Handling Edge Cases

| Edge Case | Implementation Strategy | Source Reference |
|-----------|-------------------------|------------------|
| **Nullable Unions** | If `None` is a union member, the tagged union is wrapped in a `nullable` schema. | [pydantic/_internal/_discriminated_union.py:111-122]() |
| **Definitions** | Definition references (`definition-ref`) are resolved using the `definitions` dictionary. | [pydantic/_internal/_discriminated_union.py:237-239]() |
| **Recursive Unions** | Raises `MissingDefinitionForUnionRef` if a reference is missing during traversal, triggering deferred resolution. | [pydantic/_internal/_discriminated_union.py:18-28]() |
| **Nested Unions** | Nested standard unions are flattened into the top-level tagged union choices. | [pydantic/_internal/_discriminated_union.py:246-247]() |

Sources: [pydantic/_internal/_discriminated_union.py:18-28](), [pydantic/_internal/_discriminated_union.py:111-122](), [pydantic/_internal/_discriminated_union.py:226-262]()

## Integration and Optimization

### Smart Union Logic and Optimization

Pydantic-core optimizes unions by grouping similar types. Discriminated unions represent the highest level of optimization, where the smart union logic (scoring matches) is bypassed entirely in favor of a direct O(1) map lookup on the tag value.

Sources: [pydantic-core/src/validators/union.rs:1-50](), [docs/concepts/unions.md:83-141]()

### JSON Schema Generation

The `GenerateJsonSchema` class handles `tagged_union` schemas by producing OpenAPI-compliant `discriminator` objects:
1. Identifies the discriminator property name.
2. Builds a mapping between tag values and the `$ref` paths of union members.
3. Ensures OpenAPI consumers (such as Swagger UI and Redoc) correctly render polymorphic models.

Sources: [pydantic/json_schema.py:1644-1704]()

### Error Handling

When validation fails in a discriminated union, `pydantic-core` raises specific error types:
- **`union_tag_not_found`**: The discriminator field was missing from the input data.
- **`union_tag_invalid`**: The tag value extracted does not match any registered union member.

Sources: [tests/test_discriminated_union.py:59-70](), [tests/test_discriminated_union.py:182-198]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_dataclasses.py](pydantic/_internal/_dataclasses.py)
- [pydantic/dataclasses.py](pydantic/dataclasses.py)
- [tests/test_dataclasses.py](tests/test_dataclasses.py)

</details>



This section covers Pydantic's advanced capabilities that extend beyond basic `BaseModel` usage. These features provide alternative validation interfaces, extensibility mechanisms, and specialized functionality for complex use cases.

**Scope**: This page introduces the advanced features available in Pydantic. For core model functionality, see [Core Model System](#2). For basic validation and serialization, see [Validation and Serialization](#4).

The advanced features include:
- **Dataclass Support** ([Dataclass Support](#6.1)): Validating standard and Pydantic dataclasses via `dataclass` [pydantic/dataclasses.py:66-79]().
- **Function Validation** ([Function Validation](#6.2)): The `@validate_call` decorator for function arguments.
- **RootModel and Computed Fields** ([RootModel and Computed Fields](#6.3)): Non-dict root types and computed properties.
- **Plugin System** ([Plugin System](#6.4)): Extensibility through `PydanticPluginProtocol` and `PluggableSchemaValidator` [pydantic/_internal/_dataclasses.py:24]().
- **Mypy Integration** ([Mypy Integration](#6.5)): Static type checking support via `pydantic.mypy`.
- **Experimental Features** ([Experimental Features](#6.6)): Early-access APIs and utilities.

## Overview of Advanced Features

```mermaid
graph TB
    subgraph "Core System"
        BM["BaseModel"]
        GS["GenerateSchema<br/>pydantic._internal._generate_schema"]
        VAL["SchemaValidator<br/>pydantic_core"]
        SER["SchemaSerializer<br/>pydantic_core"]
    end
    
    subgraph "Advanced Interfaces"
        DC["dataclass()<br/>pydantic.dataclasses"]
        TA["TypeAdapter"]
        VC["validate_call"]
        RM["RootModel"]
    end
    
    subgraph "Extensibility"
        PLUGIN["PydanticPluginProtocol"]
        PLUGVAL["PluggableSchemaValidator<br/>pydantic.plugin._schema_validator"]
        MYPY["pydantic.mypy"]
    end
    
    subgraph "Specialized Features"
        CF["computed_field"]
        DC_REBUILD["rebuild_dataclass<br/>pydantic.dataclasses"]
        TA_REBUILD["TypeAdapter.rebuild"]
    end
    
    DC --> GS
    TA --> GS
    VC --> GS
    RM --> BM
    
    GS --> VAL
    VAL --> PLUGVAL
    PLUGIN --> PLUGVAL
    
    CF --> SER
    
    DC_REBUILD --> DC
    TA_REBUILD --> TA
    
    MYPY -.static analysis.-> BM
    MYPY -.static analysis.-> DC
    
    style DC stroke-dasharray: 5 5
    style TA stroke-dasharray: 5 5
    style VC stroke-dasharray: 5 5
```

**Diagram: Advanced Features Architecture**

Sources: [pydantic/dataclasses.py:1-26](), [pydantic/_internal/_dataclasses.py:24-60]()

## Dataclass Support

Pydantic provides comprehensive support for Python dataclasses through the `@dataclass` decorator. This feature enables validation on dataclass instances while maintaining compatibility with the standard library's `dataclasses` module [pydantic/dataclasses.py:83-87](). Internal routines like `complete_dataclass` and `set_dataclass_fields` handle field collection and schema compilation [pydantic/_internal/_dataclasses.py:65-113]().

### Dataclass Creation Flow

```mermaid
graph TB
    USER["User Code:<br/>@pydantic.dataclasses.dataclass"]
    
    DECORATOR["dataclass()<br/>pydantic/dataclasses.py"]
    
    CREATE["create_dataclass()<br/>pydantic/dataclasses.py"]
    
    CHECK["is_model_class()<br/>pydantic/dataclasses.py"]
    
    CONFIG["ConfigWrapper<br/>pydantic/_internal/_config.py"]
    
    COMPLETE["complete_dataclass()<br/>pydantic/_internal/_dataclasses.py"]
    
    FIELDS["set_dataclass_fields()<br/>pydantic/_internal/_dataclasses.py"]
    
    SCHEMA["GenerateSchema.generate_schema()"]
    
    VALIDATOR["create_schema_validator()<br/>pydantic/plugin/_schema_validator.py"]
    
    INIT["Custom __init__<br/>validates with ArgsKwargs"]
    
    USER --> DECORATOR
    DECORATOR --> CREATE
    CREATE --> CHECK
    CHECK --> CONFIG
    CONFIG --> COMPLETE
    COMPLETE --> FIELDS
    COMPLETE --> SCHEMA
    SCHEMA --> VALIDATOR
    CREATE --> INIT
```

**Diagram: Dataclass Decorator Flow**

Sources: [pydantic/dataclasses.py:115-182](), [pydantic/_internal/_dataclasses.py:85-132]()

Pydantic dataclasses support `ConfigDict` options such as `validate_assignment` [tests/test_dataclasses.py:120-129](). For complete details, see [Dataclass Support](#6.1).

## Function Validation

The `@validate_call` decorator allows Pydantic to validate arguments and return values for any Python function, method, or lambda. It wraps functions using `ValidateCallWrapper` to enforce type safety and runtime parsing at call time.

For details, see [Function Validation](#6.2).

Sources: [pydantic/_internal/_dataclasses.py:1-182]()

## RootModel and Computed Fields

`RootModel` is used for models where the root value is not a dictionary (e.g., a list of strings or a single integer). The `@computed_field` decorator allows including properties in the model's serialized output.

- **RootModel**: Useful for defining custom root types that still benefit from Pydantic's validation and JSON schema generation [tests/test_dataclasses.py:37]().
- **Computed Fields**: Enables properties to be treated as fields during serialization, supporting features like `exclude_if` [tests/test_dataclasses.py:192-195]().

For details, see [RootModel and Computed Fields](#6.3).

Sources: [tests/test_dataclasses.py:37-208]()

## Plugin System

Pydantic's plugin system allows third-party libraries to hook into the validation lifecycle.

- **PluggableSchemaValidator**: Wraps the core validator to provide hooks like `on_validate_python` [pydantic/_internal/_dataclasses.py:24]().
- **PydanticPluginProtocol**: The interface that plugins must implement to receive validation events.

For details, see [Plugin System](#6.4).

Sources: [pydantic/_internal/_dataclasses.py:24-60]()

## Mypy Integration

The Pydantic Mypy plugin (`pydantic.mypy`) provides enhanced static type checking for Pydantic models and dataclasses. It handles dynamic behaviors like `create_model` and ensures that field types and configurations are correctly interpreted by Mypy.

For details, see [Mypy Integration](#6.5).

Sources: [pydantic/_internal/_dataclasses.py:1-60]()

## Experimental Features

Pydantic includes experimental APIs that are subject to change but provide early access to new functionality.

- **Pipeline API**: Advanced validation chaining using `validate_as`, `transform`, and constraints.
- **Arguments Schema**: The `generate_arguments_schema` utility for generating schemas directly from function signatures.

For details, see [Experimental Features](#6.6).

Sources: [pydantic/dataclasses.py:1-182](), [pydantic/_internal/_dataclasses.py:1-182](), [tests/test_dataclasses.py:1-211]()

---

# Page: Dataclass Support

# Dataclass Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic-core/src/common/union.rs](pydantic-core/src/common/union.rs)
- [pydantic-core/src/errors/location.rs](pydantic-core/src/errors/location.rs)
- [pydantic-core/src/lookup_key.rs](pydantic-core/src/lookup_key.rs)
- [pydantic-core/src/validators/arguments.rs](pydantic-core/src/validators/arguments.rs)
- [pydantic-core/src/validators/arguments_v3.rs](pydantic-core/src/validators/arguments_v3.rs)
- [pydantic-core/src/validators/dataclass.rs](pydantic-core/src/validators/dataclass.rs)
- [pydantic-core/src/validators/model_fields.rs](pydantic-core/src/validators/model_fields.rs)
- [pydantic-core/src/validators/typed_dict.rs](pydantic-core/src/validators/typed_dict.rs)
- [pydantic/_internal/_dataclasses.py](pydantic/_internal/_dataclasses.py)
- [pydantic/dataclasses.py](pydantic/dataclasses.py)
- [tests/test_dataclasses.py](tests/test_dataclasses.py)

</details>



This page documents Pydantic's enhanced dataclass functionality (`pydantic.dataclasses.dataclass`), which overlays runtime validation and serialization onto Python standard library dataclasses. For details on Pydantic's core model system, see [BaseModel](#2.1). For configuration dictionaries shared by models and dataclasses, see [Model Configuration](#2.3).

Sources: [pydantic/dataclasses.py:1-116](), [pydantic/_internal/_dataclasses.py:1-64]()

---

## The `@dataclass` Decorator

Pydantic provides a drop-in wrapper around `dataclasses.dataclass` exposed via `pydantic.dataclasses.dataclass`. Defined at [pydantic/dataclasses.py:31-119](), the decorator accepts standard dataclass arguments alongside Pydantic-specific configurations.

### Decorator Parameters

```python
@dataclass(
    _cls: type[_T] | None = None,
    *,
    init: Literal[False] = False,
    repr: bool = True,
    eq: bool = True,
    order: bool = False,
    unsafe_hash: bool = False,
    frozen: bool | None = None,
    config: ConfigDict | type[object] | None = None,
    validate_on_init: bool | None = None,
    kw_only: bool = False,
    slots: bool = False,
)
```

Key validation checks performed by `dataclass()`:
- `init` must be explicitly set to `False` (or left default) because Pydantic injects its own validating initialization routine [pydantic/dataclasses.py:117-117]().
- `validate_on_init` cannot be set to `False` as deferred or non-validating initialization is unsupported in V2 [pydantic/dataclasses.py:118-118]().
- If `cls` is already a subclass of `BaseModel`, a `PydanticUserError` with code `'dataclass-on-model'` is raised [pydantic/dataclasses.py:131-135]().

### Decorator Execution Flow

```mermaid
graph TD
    User["User applies @pydantic.dataclasses.dataclass"] --> CallDataclass["dataclass()"]
    CallDataclass --> CheckModel["is_model_class(cls)"]
    CheckModel -->|True| RaiseError["Raise PydanticUserError"]
    CheckModel -->|False| CheckStd["_pydantic_dataclasses.is_stdlib_dataclass(cls)"]
    CheckStd -->|True| MakeSubclass["Create Subclass via types.new_class()"]
    CheckStd -->|False| UseOriginal["Use Original Class"]
    MakeSubclass --> ProcDec["Process Decorators & ConfigWrapper"]
    UseOriginal --> ProcDec
    ProcDec --> StdDecorate["Apply stdlib dataclasses.dataclass()"]
    StdDecorate --> Complete["complete_dataclass(cls, config_wrapper)"]
```

Sources: [pydantic/dataclasses.py:31-171](), [pydantic/_internal/_dataclasses.py:85-132]()

---

## PydanticDataclass Protocol and Comparison

Classes decorated with `@pydantic.dataclasses.dataclass` implement the `PydanticDataclass` protocol, exposing runtime inspection attributes mirroring `BaseModel`.

### Protocol Attributes

Defined in [pydantic/_internal/_dataclasses.py:40-62](), `PydanticDataclass` mandates the following class attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `__pydantic_config__` | `ClassVar[ConfigDict]` | Resolved configuration dictionary |
| `__pydantic_complete__` | `ClassVar[bool]` | Boolean indicating successful schema compilation |
| `__pydantic_core_schema__` | `ClassVar[core_schema.CoreSchema]` | The compiled `pydantic-core` schema |
| `__pydantic_decorators__` | `ClassVar[_decorators.DecoratorInfos]` | Attached field and model validators/serializers |
| `__pydantic_fields__` | `ClassVar[dict[str, FieldInfo]]` | Mapping of field names to `FieldInfo` metadata |
| `__pydantic_serializer__` | `ClassVar[SchemaSerializer]` | Engine for dumping dataclass instances |
| `__pydantic_validator__` | `ClassVar[SchemaValidator \| PluggableSchemaValidator]` | Engine for validating dataclass inputs |

Sources: [pydantic/_internal/_dataclasses.py:40-62]()

### Architectural Comparison

```mermaid
graph LR
    subgraph "Standard Library Dataclass"
        Std["dataclasses.dataclass<br/>- No validation<br/>- Native __init__<br/>- Field metadata"]
    end
    subgraph "Pydantic Dataclass Implementation"
        PDC["PydanticDataclass<br/>- Validating __init__<br/>- Protocol compliant<br/>- SchemaValidator / SchemaSerializer<br/>- Subclasses stdlib dataclass if needed"]
    end
    subgraph "Pydantic BaseModel"
        BM["BaseModel<br/>- Metaclass based<br/>- model_* methods<br/>- No stdlib dataclass protocol"]
    end
    Std -->|"Enhanced by"| PDC
    PDC -.->|"Shares core validation engine"| BM
```

Sources: [pydantic/dataclasses.py:83-116](), [pydantic/_internal/_dataclasses.py:40-62]()

---

## The `complete_dataclass` Lifecycle

The `complete_dataclass()` function [pydantic/_internal/_dataclasses.py:85-172]() finalizes construction of a Pydantic dataclass after the standard library decorator has executed.

### Lifecycle Execution Steps

1. **Init Replacement**: Replaces `cls.__init__` with a validating wrapper that invokes `__pydantic_validator__.validate_python(ArgsKwargs(args, kwargs), self_instance=s)` [pydantic/_internal/_dataclasses.py:114-125]().
2. **Configuration Assignment**: Assigns `cls.__pydantic_config__` [pydantic/_internal/_dataclasses.py:126-126]().
3. **Field Collection**: Invokes `set_dataclass_fields()` to build `cls.__pydantic_fields__` [pydantic/_internal/_dataclasses.py:128-128]().
4. **Deferred Build Check**: If `defer_build=True` in config and `_force_build` is `False`, populates mock validators via `set_dataclass_mocks(cls)` and aborts building [pydantic/_internal/_dataclasses.py:130-132]().
5. **Schema Generation**: Instantiates `GenerateSchema` with type variable mappings and generates the `CoreSchema` [pydantic/_internal/_dataclasses.py:140-166]().
6. **Signature Generation**: Attaches `cls.__signature__` using `generate_pydantic_signature` [pydantic/_internal/_dataclasses.py:150-163]().

### Lifecycle Code-Entity Interaction

```mermaid
graph TD
    Complete["complete_dataclass(cls, config_wrapper)"] --> SetFields["set_dataclass_fields(cls, config_wrapper, ns_resolver)"]
    SetFields --> GenSchema["GenerateSchema.generate_schema(cls)"]
    GenSchema --> CatchUndef{"PydanticUndefinedAnnotation?"}
    CatchUndef -->|Yes| SetMock["set_dataclass_mocks(cls)"]
    CatchUndef -->|No| CreateVal["create_schema_validator()"]
    CreateVal --> AssignAttrs["Assign cls.__pydantic_validator__<br/>cls.__pydantic_serializer__<br/>cls.__pydantic_complete__"]
```

Sources: [pydantic/_internal/_dataclasses.py:85-191]()

---

## Field Management, `InitVar`, and Base Fields

Pydantic's dataclass support integrates cleanly with standard library field specifications (`dataclasses.field`), Pydantic's `Field()`, `PrivateAttr`, and `InitVar`.

### Field Collection via `set_dataclass_fields`

Field collection is handled by `set_dataclass_fields()` [pydantic/_internal/_dataclasses.py:65-84](), which delegates to `collect_dataclass_fields()` [pydantic/_internal/_fields.py:246-330]() to parse type hints, extract metadata, handle `InitVar` annotations, and map generic type parameters (`get_standard_typevars_map()`).

### `InitVar` Handling

Fields annotated with `dataclasses.InitVar` are processed specifically during dataclass arguments validation. In `pydantic-core`'s dataclass arguments validator (`pydantic-core/src/validators/dataclass.rs:38-135`), fields marked with `init_only: true` are collected into initialization arguments but omitted from the resulting instance dictionary stored on the main model.

Sources: [pydantic/_internal/_dataclasses.py:65-84](), [pydantic/_internal/_fields.py:246-330](), [pydantic-core/src/validators/dataclass.rs:38-135]()

---

## Rebuilding and Deferred Build (`rebuild_dataclass`)

When forward references are present or building is deferred (`defer_build=True`), dataclasses require explicit rebuilding via `rebuild_dataclass()`.

### Implementation and Usage

`rebuild_dataclass()` [pydantic/dataclasses.py:283-329]() forces re-running `complete_dataclass()` with `_force_build=True`. If annotations remain undefined, it catches `PydanticUndefinedAnnotation` and preserves mock validation states unless `raise_errors=True`.

```python
def rebuild_dataclass(
    cls: type[PydanticDataclass],
    *,
    force: bool = False,
    raise_errors: bool = True,
    _parent_namespace_depth: int = 2,
    _types_namespace: MappingNamespace | None = None,
) -> bool | None:
```

Sources: [pydantic/dataclasses.py:283-329](), [pydantic/_internal/_dataclasses.py:85-172]()

---

# Page: Function Validation

# Function Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/dataclasses.md](docs/concepts/dataclasses.md)
- [docs/concepts/strict_mode.md](docs/concepts/strict_mode.md)
- [docs/concepts/unions.md](docs/concepts/unions.md)
- [docs/concepts/validation_decorator.md](docs/concepts/validation_decorator.md)
- [docs/errors/errors.md](docs/errors/errors.md)
- [docs/integrations/aws_lambda.md](docs/integrations/aws_lambda.md)
- [docs/integrations/datamodel_code_generator.md](docs/integrations/datamodel_code_generator.md)
- [pydantic/_internal/_validate_call.py](pydantic/_internal/_validate_call.py)
- [pydantic/validate_call_decorator.py](pydantic/validate_call_decorator.py)
- [tests/test_validate_call.py](tests/test_validate_call.py)

</details>



## Purpose and Scope

Function validation in Pydantic provides runtime validation of function arguments and optionally return values using Python type hints. The `@validate_call` decorator transforms any function into a validated function where all arguments are type-checked and coerced according to Pydantic's validation rules.

This document covers the `@validate_call` decorator defined in [pydantic/validate_call_decorator.py:83-121](), the internal `ValidateCallWrapper` class defined in [pydantic/_internal/_validate_call.py:50-141](), supported function types, configuration options, and the experimental `generate_arguments_schema` utility.

Sources: [pydantic/validate_call_decorator.py:1-121](), [pydantic/_internal/_validate_call.py:1-141]()

---

## High-Level Architecture

```mermaid
graph TB
    subgraph "User Code"
        FUNC["Function Definition<br/>def foo(a: int, b: str)"]
        DEC["@validate_call decorator"]
    end
    
    subgraph "Decorator Layer"
        CHECK["_check_function_type()<br/>pydantic.validate_call_decorator"]
        VCW["ValidateCallWrapper<br/>pydantic._internal._validate_call"]
        UPDATE["update_wrapper_attributes()<br/>pydantic._internal._validate_call"]
    end
    
    subgraph "Schema Generation"
        GEN["GenerateSchema<br/>pydantic._internal._generate_schema"]
        SCHEMA["CoreSchema<br/>arguments-v3"]
        RET_SCHEMA["CoreSchema<br/>return-schema"]
    end
    
    subgraph "Validation"
        VAL["SchemaValidator<br/>pydantic_core.SchemaValidator"]
        RET_VAL["Return Validator<br/>pydantic_core.SchemaValidator"]
        ARGS["ArgsKwargs<br/>pydantic_core.ArgsKwargs"]
    end
    
    subgraph "Execution"
        CALL["Decorated Function Call<br/>foo(1, '2')"]
        VALIDATE["Validate arguments"]
        EXEC["Execute original function"]
        VALIDATE_RET["Validate return value"]
        RESULT["Return result"]
    end
    
    DEC --> CHECK
    CHECK --> VCW
    VCW --> GEN
    GEN --> SCHEMA
    GEN --> RET_SCHEMA
    SCHEMA --> VAL
    RET_SCHEMA --> RET_VAL
    VCW --> UPDATE
    UPDATE --> FUNC
    
    CALL --> ARGS
    ARGS --> VALIDATE
    VALIDATE --> VAL
    VAL --> EXEC
    EXEC --> VALIDATE_RET
    VALIDATE_RET --> RET_VAL
    VALIDATE_RET --> RESULT
```

**Diagram: validate_call Execution Flow** - Shows the complete lifecycle from decorator application to function execution with validation.

Sources: [pydantic/validate_call_decorator.py:83-121](), [pydantic/_internal/_validate_call.py:50-141]()

---

## The validate_call Decorator & Function Types

### Basic Usage

The `@validate_call` decorator [pydantic/validate_call_decorator.py:83-121]() can be applied directly to functions or with configuration parameters:

```python
# Simple usage
@validate_call
def foo(a: int, b: str) -> str:
    return f"{a}, {b}"

# With configuration
@validate_call(config={'strict': True}, validate_return=True)
def bar(x: int) -> int:
    return x * 2
```

Sources: [tests/test_validate_call.py:31-43](), [pydantic/validate_call_decorator.py:74-121]()

### Function Type Validation

```mermaid
graph TB
    INPUT["Input Function"]
    
    CHECK_TYPE{"_check_function_type()"}
    
    FUNCTION["Function/Lambda<br/>types.FunctionType"]
    METHOD["Method<br/>types.MethodType"]
    PARTIAL["Partial<br/>functools.partial"]
    BUILTIN["BuiltinFunctionType"]
    DECORATOR["classmethod/staticmethod"]
    CLASS["Class"]
    CALLABLE["Other Callable"]
    
    VALID["Valid<br/>Create ValidateCallWrapper"]
    ERROR["Raise PydanticUserError"]
    
    INPUT --> CHECK_TYPE
    
    CHECK_TYPE -->|"isinstance(function, VALIDATE_CALL_SUPPORTED_TYPES)"| FUNCTION
    CHECK_TYPE -->|"isinstance(function, VALIDATE_CALL_SUPPORTED_TYPES)"| METHOD
    CHECK_TYPE -->|"isinstance(function, partial)"| PARTIAL
    CHECK_TYPE --> BUILTIN
    CHECK_TYPE --> DECORATOR
    CHECK_TYPE --> CLASS
    CHECK_TYPE --> CALLABLE
    
    FUNCTION --> VALID
    METHOD --> VALID
    PARTIAL --> VALID
    
    BUILTIN --> ERROR
    DECORATOR --> ERROR
    CLASS --> ERROR
    CALLABLE --> ERROR
```

**Diagram: Function Type Validation Logic** - The `_check_function_type` function [pydantic/validate_call_decorator.py:25-70]() determines if a given function can be validated, raising a `PydanticUserError` [pydantic/validate_call_decorator.py:31-70]() if unsupported types (classes, builtins, misplaced decorators) are supplied.

Sources: [pydantic/validate_call_decorator.py:25-70]()

### Decorator Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `func` | `AnyCallableT \| None` | `None` | Function to decorate (positional-only) |
| `config` | `ConfigDict \| None` | `None` | Configuration dictionary for validation behavior |
| `validate_return` | `bool` | `False` | Whether to validate the function's return value |

Sources: [pydantic/validate_call_decorator.py:83-104]()

---

## ValidateCallWrapper Implementation & Data Flow

### Core Components

The `ValidateCallWrapper` class [pydantic/_internal/_validate_call.py:50-141]() manages deferred validation builds, schema compilation via `GenerateSchema` [pydantic/_internal/_validate_call.py:93-110](), and runtime argument wrapping via `pydantic_core.ArgsKwargs` [pydantic/_internal/_validate_call.py:137]().

```mermaid
graph TB
    subgraph "ValidateCallWrapper Slots"
        FUNC["function<br/>Original function"]
        VAL_RET["validate_return<br/>bool flag"]
        SCHEMA_TYPE["schema_type<br/>For schema generation"]
        MODULE["module<br/>Function module"]
        QUALNAME["qualname<br/>Qualified name"]
        NS_RESOLVER["ns_resolver<br/>NsResolver"]
        CONFIG["config_wrapper<br/>ConfigWrapper"]
        COMPLETE["__pydantic_complete__<br/>Build status flag"]
        VALIDATOR["__pydantic_validator__<br/>SchemaValidator"]
        RET_VALIDATOR["__return_pydantic_validator__<br/>Return validator"]
    end
    
    subgraph "Initialization"
        INIT["__init__()"]
        CREATE["_create_validators()"]
    end
    
    subgraph "Execution"
        CALL["__call__(*args, **kwargs)"]
        VALIDATE["validate_python(ArgsKwargs)"]
        EXEC["Execute function"]
        VALIDATE_RET["Validate return"]
    end
    
    INIT --> FUNC
    INIT --> CONFIG
    INIT --> NS_RESOLVER
    INIT --> CREATE
    
    CREATE --> VALIDATOR
    CREATE --> RET_VALIDATOR
    CREATE --> COMPLETE
    
    CALL --> COMPLETE
    COMPLETE -->|"False"| CREATE
    COMPLETE -->|"True"| VALIDATE
    VALIDATE --> EXEC
    EXEC --> VALIDATE_RET
```

**Diagram: ValidateCallWrapper Structure** - Internal components and execution flow of `ValidateCallWrapper` [pydantic/_internal/_validate_call.py:50-141]().

Sources: [pydantic/_internal/_validate_call.py:50-141]()

### Wrapper Attribute Preservation

The `update_wrapper_attributes` function [pydantic/_internal/_validate_call.py:29-47]() preserves metadata from the original function:

| Preserved Attribute | Description |
|---------------------|-------------|
| `__name__` | Function name (extracted via `extract_function_name` [pydantic/_internal/_validate_call.py:19-21]()) |
| `__qualname__` | Qualified name (extracted via `extract_function_qualname` [pydantic/_internal/_validate_call.py:24-26]()) |
| `__doc__` | Docstring (via `functools.wraps` [pydantic/_internal/_validate_call.py:33-38]()) |
| `__module__` | Module name (via `functools.wraps` [pydantic/_internal/_validate_call.py:33-38]()) |
| `raw_function` | Reference to original unwrapped function [pydantic/_internal/_validate_call.py:45]() |

The wrapper also detects async functions using `inspect.iscoroutinefunction` [pydantic/_internal/_validate_call.py:31]() and creates an async wrapper to preserve coroutine behavior [pydantic/_internal/_validate_call.py:31-35]().

Sources: [pydantic/_internal/_validate_call.py:19-47](), [tests/test_validate_call.py:31-43]()

---

## Return Value Validation and Async Support

### Return Value Validation

When `validate_return=True`, the function's return annotation is extracted via `signature_no_eval` [pydantic/_internal/_validate_call.py:107]() and validated using a second `SchemaValidator` [pydantic/_internal/_validate_call.py:111-119]().

### Async Return Validation

For async functions, `ValidateCallWrapper` creates a `return_val_wrapper` coroutine function that awaits the underlying awaitable before passing the result to the validator [pydantic/_internal/_validate_call.py:120-125](). For synchronous functions, `__return_pydantic_validator__` points directly to `validator.validate_python` [pydantic/_internal/_validate_call.py:127]().

Sources: [pydantic/_internal/_validate_call.py:106-130](), [tests/test_validate_call.py:1074-1093]()

---

## Error Handling

### Validation Errors

Validation failures raise `ValidationError` [pydantic_core.ValidationError]. Argument validation errors use specific locations like `(0,)` for positional arguments or `('arg_name',)` for keyword arguments [tests/test_validate_call.py:171-203]().

### User Errors

`PydanticUserError` with code `validate-call-type` [pydantic/validate_call_decorator.py:22-70]() is raised if:
- A class is decorated directly (instead of its `__init__` or `__new__`) [pydantic/validate_call_decorator.py:56-60]().
- A built-in function is decorated [pydantic/validate_call_decorator.py:47-48]().
- Decorators like `@staticmethod` or `@classmethod` are applied in the wrong order [pydantic/validate_call_decorator.py:49-54]().

Sources: [pydantic/validate_call_decorator.py:22-70](), [tests/test_validate_call.py:140-154]()

---

# Page: RootModel and Computed Fields

# RootModel and Computed Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_decorators.py](pydantic/_internal/_decorators.py)
- [pydantic/functional_serializers.py](pydantic/functional_serializers.py)
- [pydantic/functional_validators.py](pydantic/functional_validators.py)
- [pydantic/plugin/__init__.py](pydantic/plugin/__init__.py)
- [pydantic/root_model.py](pydantic/root_model.py)
- [pydantic/type_adapter.py](pydantic/type_adapter.py)
- [tests/test_computed_fields.py](tests/test_computed_fields.py)
- [tests/test_root_model.py](tests/test_root_model.py)
- [tests/test_serialize.py](tests/test_serialize.py)
- [tests/test_type_adapter.py](tests/test_type_adapter.py)
- [tests/test_validators.py](tests/test_validators.py)

</details>



This page explains Pydantic's `RootModel` for single-value and custom root models, and the `@computed_field` decorator for adding dynamic, read-only properties that participate in serialization and JSON schema generation.

For basic model functionality, see [BaseModel](2.1) [pydantic/main.py](). For field configuration, see [Field System](2.2) [pydantic/fields.py](). For serialization pipelines, see [Serializers](4.2) [pydantic/functional_serializers.py]().

---

## Overview

**RootModel** provides a way to validate and serialize top-level values that are not traditional record-like models with named fields (e.g., primitive types, lists, dictionaries, or custom types) [pydantic/root_model.py:34-53](). 

**Computed Fields** (`@computed_field`) bridge the gap between regular instance properties and model fields. They are evaluated dynamically on-access and automatically included in serialization outputs (`model_dump()`, `model_dump_json()`) and JSON schema generation [tests/test_computed_fields.py:28-66]().

---

## RootModel Architecture and Usage

### Purpose and Design

A `RootModel` is a specialized subclass of `BaseModel` designed to wrap a single root object stored under the `root` attribute [pydantic/root_model.py:34-53](). It inherits from `BaseModel` via `_RootModelMetaclass`, allowing single-value schemas to leverage the complete Pydantic validation, serialization, and schema-generation machinery [pydantic/root_model.py:23-34]().

Sources: [pydantic/root_model.py:23-53](), [tests/test_root_model.py:24-46]()

### Data Flow and Code Entity Mapping

The diagram below maps natural language concepts of root validation to the concrete classes and methods in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
        InputVal[""RawInputData""] --> ModelInit[""RootModelInstantiation""]
        ModelInit --> Validation[""ValueValidation""]
        Validation --> Storage[""RootStorage""]
    end

    subgraph "CodeEntitySpace"
    direction TB
        RawInputData["Any"] --> RootModelInit["RootModel.__init__(root, **data)<br/>pydantic/root_model.py:62-72"]
        RootModelInit --> SchemaValidator["SchemaValidator.validate_python()<br/>pydantic/root_model.py:70"]
        SchemaValidator --> RootAttr["self.root: RootModelRootType<br/>pydantic/root_model.py:52"]
    end

    InputVal --- RawInputData
    ModelInit --- RootModelInit
    Validation --- SchemaValidator
    Storage --- RootAttr
```

Sources: [pydantic/root_model.py:52-72]()

### Initialization and `model_fields_set` Tracking

When a `RootModel` is instantiated, validation executes against the inner type parameter [pydantic/root_model.py:62-70](). Unlike standard `BaseModel` instances which track multiple field names in `model_fields_set`, a `RootModel` always registers `root` in `__pydantic_fields_set__` [tests/test_root_model.py:68]():

```python
from pydantic import RootModel

Model = RootModel[int]
m = Model(42)
assert m.root == 42
assert m.__pydantic_fields_set__ == {'root'}
```

`RootModel` disallows setting `model_config['extra']`, raising a `PydanticUserError` if extra fields are configured at the subclass level [pydantic/root_model.py:54-60]().

Sources: [pydantic/root_model.py:54-72](), [tests/test_root_model.py:59-69]()

---

## Computed Fields

### Purpose and Design

Computed fields allow developers to expose methods or properties as part of the model's serialized representation. Decorated with `@computed_field`, these methods are treated as read-only fields during JSON schema generation and serialization [tests/test_computed_fields.py:28-121]().

Sources: [tests/test_computed_fields.py:28-66]()

### Core Components and Property Integration

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
        UserDecorator[""UserDecorator"@computed_field""] --> PropertyWrap[""PropertyWrapper""]
        PropertyWrap --> SerializationPipeline[""SerializationPipeline""]
    end

    subgraph "CodeEntitySpace"
    direction TB
        ComputedFieldDecorator["computed_field()<br/>pydantic/fields.py:1-10"] --> PydanticDescriptorProxy["PydanticDescriptorProxy<br/>pydantic/_internal/_decorators.py:156"]
        PydanticDescriptorProxy --> ComputedFieldInfo["ComputedFieldInfo<br/>Metadata Container"]
        ComputedFieldInfo --> ModelComputedFields["Model.model_computed_fields<br/>tests/test_computed_fields.py:49"]
    end

    UserDecorator --- ComputedFieldDecorator
    PropertyWrap --- PydanticDescriptorProxy
    SerializationPipeline --- ModelComputedFields
```

Sources: [pydantic/_internal/_decorators.py:156-175](), [tests/test_computed_fields.py:28-49]()

### Basic Usage and Setters

A computed field can wrap a standard method or a Python `property` [tests/test_computed_fields.py:33-41](). Computed fields also support setters and deleters for bidirectional transformations [tests/test_computed_fields.py:142-176]().

```python
from pydantic import BaseModel, computed_field

class Square(BaseModel):
    side: float

    @computed_field
    @property
    def area(self) -> float:
        return self.side**2

    @area.setter
    def area(self, new_area: float) -> None:
        self.side = new_area**0.5
```

Sources: [tests/test_computed_fields.py:124-152]()

### Cached Properties

Computed fields integrate seamlessly with `functools.cached_property`, ensuring expensive operations execute exactly once per instance and the result is cached in `__dict__` while remaining fully serializable [tests/test_computed_fields.py:179-214]().

```python
from functools import cached_property

class Model(BaseModel):
    minimum: int
    maximum: int

    @computed_field
    @cached_property
    def random_number(self) -> int:
        return self.minimum + 1
```

Sources: [tests/test_computed_fields.py:179-205]()

### JSON Schema Integration

When generating JSON schemas, computed fields automatically inject themselves into the `properties` mapping with `readOnly: true` [tests/test_computed_fields.py:69-121]().

Sources: [tests/test_computed_fields.py:69-121]()

---

## Storage and Access Reference

| Feature | BaseModel Field | RootModel `root` | Computed Field | Regular Property |
|---------|----------------|-----------------|----------------|------------------|
| Validated at init | Yes | Yes | No | No |
| Stored in `__dict__` | Yes | Yes (as `root`) | No (or cached) | No |
| Included in `model_dump()` | Yes | Yes (unwrapped) | Yes | No |
| Included in JSON Schema | Yes | Yes (inner type) | Yes (`readOnly: true`) | No |
| Supports Setters | Yes | Yes (`root` assignment) | Yes | Yes |

Sources: [pydantic/root_model.py:52-72](), [tests/test_computed_fields.py:28-176]()

---

## Code Entity Reference

### RootModel Classes and Functions

| Entity | Location | Role |
|--------|----------|------|
| `RootModel` | [pydantic/root_model.py:34]() | Generic base class for single-value models |
| `_RootModelMetaclass` | [pydantic/root_model.py:25]() | Metaclass ensuring `dataclass_transform` behavior |
| `RootModel.__init__` | [pydantic/root_model.py:62]() | Accepts single positional value or keyword args |
| `RootModel.model_construct` | [pydantic/root_model.py:75]() | Skips validation when instantiating root |

Sources: [pydantic/root_model.py:23-88]()

### Computed Field Classes and Functions

| Entity | Location | Role |
|--------|----------|------|
| `@computed_field` | [pydantic/fields.py:1-10]() | Decorator marking methods as computed fields |
| `ComputedFieldInfo` | [pydantic/fields.py:1-10]() | Stores metadata (title, description, alias) |
| `PydanticDescriptorProxy` | [pydantic/_internal/_decorators.py:156]() | Intercepts properties and methods during metaclass scan |

Sources: [pydantic/_internal/_decorators.py:156-175](), [tests/test_computed_fields.py:28-50]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic-core/src/validators/prebuilt.rs](pydantic-core/src/validators/prebuilt.rs)
- [pydantic-core/tests/test_prebuilt.py](pydantic-core/tests/test_prebuilt.py)
- [pydantic/plugin/_loader.py](pydantic/plugin/_loader.py)
- [pydantic/plugin/_schema_validator.py](pydantic/plugin/_schema_validator.py)
- [tests/plugin/example_plugin.py](tests/plugin/example_plugin.py)
- [tests/plugin/test_plugin.py](tests/plugin/test_plugin.py)
- [tests/test_plugin_loader.py](tests/test_plugin_loader.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



This page documents Pydantic's plugin system, which provides extension hooks for external code to observe and interact with validation events (`BaseModel`, `TypeAdapter`, `validate_call`, etc.). The plugin system intercepts validation calls to underlying `SchemaValidator` instances and wraps them using `PluggableSchemaValidator` and handler wrappers `[pydantic/plugin/_schema_validator.py:22-94]()`.

## Overview and Architecture

The plugin architecture dynamically substitutes the standard `SchemaValidator` with `PluggableSchemaValidator` when external plugins are discovered via `importlib.metadata` entry points `[pydantic/plugin/_schema_validator.py:22-54]`, `[pydantic/plugin/_loader.py:22-58]()`. 

The following diagram maps high-level validation concepts to concrete codebase entities:

```mermaid
graph TB
    subgraph "Natural Language Space"
        PluginDiscovery["Plugin Discovery System"]
        ValidatorCreation["Validator Factory"]
        ValidationPipeline["Validation Event Pipeline"]
    end

    subgraph "Code Entity Space"
        Loader["pydantic.plugin._loader.get_plugins()"]
        EnvCheck["os.getenv('PYDANTIC_DISABLE_PLUGINS')"]
        Factory["pydantic.plugin._schema_validator.create_schema_validator()"]
        PSV["pydantic.plugin._schema_validator.PluggableSchemaValidator"]
        SV["pydantic_core.SchemaValidator"]
        Wrapper["pydantic.plugin._schema_validator.build_wrapper()"]
    end

    PluginDiscovery --> Loader
    Loader --> EnvCheck
    ValidatorCreation --> Factory
    Factory -->|"plugins present"| PSV
    Factory -->|"no plugins"| SV
    PSV --> Wrapper
    PSV --> SV

    subgraph "Handler Protocol Space"
        Protocol["PydanticPluginProtocol"]
        PyHandler["ValidatePythonHandlerProtocol"]
        JsonHandler["ValidateJsonHandlerProtocol"]
        StrHandler["ValidateStringsHandlerProtocol"]
    end

    PSV --> Protocol
    Protocol -->|"new_schema_validator()"| PyHandler
    Protocol -->|"new_schema_validator()"| JsonHandler
    Protocol -->|"new_schema_validator()"| StrHandler
    PyHandler --> Wrapper
    JsonHandler --> Wrapper
    StrHandler --> Wrapper
```

Sources: `[pydantic/plugin/_schema_validator.py:22-94]()`, `[pydantic/plugin/_loader.py:22-58]()`

---

## Plugin Protocol and Handlers

Plugins implement `PydanticPluginProtocol`, exposing a `new_schema_validator` method that is invoked whenever a schema validator is initialized `[tests/test_plugins.py:57-67]()`. 

### Protocol Methods and Event Handlers

Each validator factory call queries installed plugins to return event handlers for specific validation execution pathways (`validate_python`, `validate_json`, `validate_strings`) `[pydantic/plugin/_schema_validator.py:77-93]()`.

```mermaid
classDiagram
    class PydanticPluginProtocol {
        +new_schema_validator(schema, schema_type, schema_type_path, schema_kind, config, plugin_settings)
    }

    class PluggableSchemaValidator {
        -_schema_validator: SchemaValidator
        +validate_python(...)
        +validate_json(...)
        +validate_strings(...)
        +__pydantic_schema_validator__
    }

    class ValidatePythonHandlerProtocol {
        +on_enter(input, strict, extra, from_attributes, context, self_instance, by_alias, by_name)
        +on_success(result)
        +on_error(error)
        +on_exception(exception)
    }

    class ValidateJsonHandlerProtocol {
        +on_enter(input, strict, extra, context, self_instance, by_alias, by_name)
        +on_success(result)
        +on_error(error)
        +on_exception(exception)
    }

    PydanticPluginProtocol ..> PluggableSchemaValidator : instantiates handlers
    PluggableSchemaValidator --> ValidatePythonHandlerProtocol : wraps python val
    PluggableSchemaValidator --> ValidateJsonHandlerProtocol : wraps json val
```

Sources: `[pydantic/plugin/_schema_validator.py:56-94]`, `[tests/test_plugins.py:35-157]()`

---

## Pluggable Schema Validator Internals

The `PluggableSchemaValidator` class wraps a `SchemaValidator` instance from `pydantic-core` and coordinates event dispatching through `build_wrapper` `[pydantic/plugin/_schema_validator.py:56-106]()`.

### Wrapper Construction and Interception

When `PluggableSchemaValidator.__init__` runs, it iterates over all loaded plugins, calls `new_schema_validator`, and filters out un-implemented or protocol-default methods using `filter_handlers` `[pydantic/plugin/_schema_validator.py:77-93]`, `[pydantic/plugin/_schema_validator.py:140-152]()`.

```mermaid
graph TD
    Init["PluggableSchemaValidator.__init__()"] --> GetHandlers["plugin.new_schema_validator()"]
    GetHandlers --> Categorize["Categorize Handlers<br/>(Python / JSON / Strings)"]
    Categorize --> Build["build_wrapper(func, event_handlers)"]
    
    subgraph "build_wrapper execution flow"
        Build --> Enter["Execute on_enter handlers"]
        Enter --> CallFunc["Call underlying SchemaValidator method"]
        CallFunc -->|"ValidationError"| OnError["Execute on_error handlers"]
        CallFunc -->|"Other Exception"| OnExc["Execute on_exception handlers"]
        CallFunc -->|"Success"| OnSucc["Execute on_success handlers"]
    end
```

To support performance optimizations in `pydantic-core` (such as `PrebuiltValidator`), `PluggableSchemaValidator` exposes the underlying `SchemaValidator` via the `__pydantic_schema_validator__` property `[pydantic/plugin/_schema_validator.py:96-103]`, `[pydantic-core/src/validators/prebuilt.rs:24-30]()`.

Sources: `[pydantic/plugin/_schema_validator.py:56-153]`, `[pydantic-core/src/validators/prebuilt.rs:18-40]()`

---

## Plugin Loading via Entry Points

Plugins are loaded dynamically via Python's `importlib.metadata` entry point system under the group name `'pydantic'` `[pydantic/plugin/_loader.py:13]`, `[pydantic/plugin/_loader.py:39-41]()`.

### Loading Lifecycle and Environment Controls

The `get_plugins()` function implements caching, recursion protection (`_loading_plugins`), and environment-based disabling (`PYDANTIC_DISABLE_PLUGINS`) `[pydantic/plugin/_loader.py:22-58]()`.

```mermaid
graph TD
    Start["get_plugins()"] --> CheckLoading{"_loading_plugins is True?"}
    CheckLoading -->|Yes| ReturnEmpty["Return empty tuple"]
    CheckLoading -->|No| CheckEnv["Check PYDANTIC_DISABLE_PLUGINS env var"]
    
    CheckEnv --> CheckCache{"_plugins cache is None?"}
    CheckCache -->|No| ReturnCached["Return cached _plugins.values()"]
    CheckCache -->|Yes| LoadEntryPoints["Iterate importlib_metadata.distributions()"]
    
    LoadEntryPoints --> FilterGroup{"entry_point.group == 'pydantic'?"}
    FilterGroup -->|Yes| LoadPlugin["entry_point.load()"]
    FilterGroup -->|No| Skip["Skip entry point"]
    
    LoadPlugin -->|"ImportError / AttributeError"| Warn["Emit UserWarning and continue"]
    LoadPlugin --> CachePlugin["Store in _plugins cache"]
```

Sources: `[pydantic/plugin/_loader.py:1-58]`, `[tests/test_plugin_loader.py:59-140]()`

---

## Example Plugin Structure

A concrete example of a working plugin structure can be found in the test suite `[tests/plugin/example_plugin.py:1-31]()`. Plugins define a `Plugin` class implementing `new_schema_validator` and handler classes implementing event methods like `on_enter` and `on_success` `[tests/plugin/example_plugin.py:15-31]()`.

Sources: `[tests/plugin/example_plugin.py:1-32]`, `[tests/plugin/test_plugin.py:8-24]()`

---

# Page: Mypy Integration

# Mypy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/mypy.md](docs/integrations/mypy.md)
- [docs/integrations/pycharm.md](docs/integrations/pycharm.md)
- [docs/integrations/rich.md](docs/integrations/rich.md)
- [docs/integrations/visual_studio_code.md](docs/integrations/visual_studio_code.md)
- [pydantic/mypy.py](pydantic/mypy.py)
- [tests/mypy/configs/mypy-default.ini](tests/mypy/configs/mypy-default.ini)
- [tests/mypy/configs/mypy-plugin-strict-no-any.ini](tests/mypy/configs/mypy-plugin-strict-no-any.ini)
- [tests/mypy/configs/mypy-plugin-strict.ini](tests/mypy/configs/mypy-plugin-strict.ini)
- [tests/mypy/configs/mypy-plugin.ini](tests/mypy/configs/mypy-plugin.ini)
- [tests/mypy/configs/pyproject-default.toml](tests/mypy/configs/pyproject-default.toml)
- [tests/mypy/configs/pyproject-plugin-bad-param.toml](tests/mypy/configs/pyproject-plugin-bad-param.toml)
- [tests/mypy/configs/pyproject-plugin-strict.toml](tests/mypy/configs/pyproject-plugin-strict.toml)
- [tests/mypy/configs/pyproject-plugin.toml](tests/mypy/configs/pyproject-plugin.toml)
- [tests/mypy/modules/create_model_var.py](tests/mypy/modules/create_model_var.py)
- [tests/mypy/modules/plugin_fail.py](tests/mypy/modules/plugin_fail.py)
- [tests/mypy/modules/plugin_success.py](tests/mypy/modules/plugin_success.py)
- [tests/mypy/modules/plugin_success_baseConfig.py](tests/mypy/modules/plugin_success_baseConfig.py)
- [tests/mypy/modules/root_models.py](tests/mypy/modules/root_models.py)
- [tests/mypy/outputs/mypy-plugin_ini/create_model_var.py](tests/mypy/outputs/mypy-plugin_ini/create_model_var.py)
- [tests/mypy/test_mypy.py](tests/mypy/test_mypy.py)
- [tests/typechecking/base_model.py](tests/typechecking/base_model.py)
- [tests/typechecking/json_schema_examples.py](tests/typechecking/json_schema_examples.py)
- [tests/typechecking/pyproject.toml](tests/typechecking/pyproject.toml)
- [tests/typechecking/with_config_decorator.py](tests/typechecking/with_config_decorator.py)

</details>



This document describes Pydantic's mypy plugin (`pydantic.mypy`), which provides enhanced type checking support for Pydantic models in mypy. The plugin modifies type information to make `BaseModel` subclasses work correctly with mypy's static type checker, generating accurate `__init__` signatures and handling Pydantic-specific features like field aliases, validators, and frozen models.

For information about the plugin system that allows extending validation behavior at runtime, see [Plugin System](#6.4). For general type system support, see [Type System](#3).

## Purpose and Scope

The mypy plugin (`pydantic.mypy`) integrates Pydantic with mypy's type checking infrastructure by:
- Generating type-aware `__init__` method signatures based on model fields [pydantic/mypy.py:849-950]().
- Handling field configuration including aliases, defaults, and frozen status [pydantic/mypy.py:250-395]().
- Validating usage patterns, such as ensuring `from_orm` usage matches model configuration [pydantic/mypy.py:224-247]().
- Supporting validators and serializers by treating them as implicit classmethods [pydantic/mypy.py:489-514]().
- Tracking model configuration across inheritance hierarchies via `TypeInfo` metadata [pydantic/mypy.py:481-486]().

The plugin operates during mypy's semantic analysis phase, modifying type information before type checking occurs.

## Plugin Architecture

### Plugin Entry Point and Hooks

The plugin is registered via the `plugin()` function [pydantic/mypy.py:117-129]() which returns the `PydanticPlugin` class. The plugin implements several mypy hooks from `mypy.plugin.Plugin` to intercept class and method definitions during semantic analysis.

**Plugin Registration Flow:**

```mermaid
graph TB
    Entry["plugin(version: str)<br/>Entry point function"]
    PydanticPlugin["PydanticPlugin(options: Options)<br/>Main plugin class"]
    
    BaseClassHook["get_base_class_hook(fullname)<br/>Hooks BaseModel subclasses"]
    MetaclassHook["get_metaclass_hook(fullname)<br/>Hooks ModelMetaclass"]
    MethodHook["get_method_hook(fullname)<br/>Hooks method calls"]
    DynamicClassHook["get_dynamic_class_hook(fullname)<br/>Hooks create_model() calls"]
    ConfigHook["report_config_data(ctx)<br/>Reports config for cache"]
    
    ModelCallback["_pydantic_model_class_maker_callback<br/>Transforms BaseModel classes"]
    MetaclassCallback["_pydantic_model_metaclass_marker_callback<br/>Resets dataclass_transform_spec"]
    FromOrmCallback["from_attributes_callback<br/>Validates from_orm usage"]
    CreateModelCallback["_pydantic_create_model_callback<br/>Handles dynamic models"]
    
    Transformer["PydanticModelTransformer<br/>Performs actual transformation"]
    
    Entry --> PydanticPlugin
    PydanticPlugin --> BaseClassHook
    PydanticPlugin --> MetaclassHook
    PydanticPlugin --> MethodHook
    PydanticPlugin --> DynamicClassHook
    PydanticPlugin --> ConfigHook
    
    BaseClassHook -->|"fullname has BASEMODEL_FULLNAME base"| ModelCallback
    MetaclassHook -->|"fullname == MODEL_METACLASS_FULLNAME"| MetaclassCallback
    MethodHook -->|"fullname.endswith('.from_orm')"| FromOrmCallback
    DynamicClassHook -->|"fullname == CREATE_MODEL_FULLNAME"| CreateModelCallback
    
    ModelCallback --> Transformer
```

**Sources:** [pydantic/mypy.py:111-185]()

### Key Plugin Components

| Component | Purpose | Line Reference |
|-----------|---------|----------------|
| `PydanticPlugin` | Main plugin class, registers hooks | [pydantic/mypy.py:132-173]() |
| `PydanticPluginConfig` | Holds plugin configuration settings | [pydantic/mypy.py:87-109]() |
| `PydanticModelTransformer` | Transforms BaseModel classes | [pydantic/mypy.py:453-950]() |
| `PydanticModelField` | Represents field metadata for mypy | [pydantic/mypy.py:250-395]() |
| `PydanticModelClassVar` | Represents ClassVar attributes | [pydantic/mypy.py:397-420]() |

**Sources:** [pydantic/mypy.py:126-420]()

## Configuration

### Plugin Settings

The plugin reads configuration from `mypy.ini`, `setup.cfg`, or `pyproject.toml` under the `[pydantic-mypy]` or `[tool.pydantic-mypy]` section [pydantic/mypy.py:87-88]().

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `init_forbid_extra` | `bool` | `False` | Whether to forbid extra kwargs in `__init__` |
| `init_typed` | `bool` | `False` | Whether to use typed signatures in `__init__` |
| `warn_required_dynamic_aliases` | `bool` | `False` | Whether to warn about dynamic aliases without `populate_by_name` |
| `debug_dataclass_transform` | `bool` | `False` | Disable dataclass_transform_spec reset (testing only) |

**Sources:** [pydantic/mypy.py:87-222](), [tests/mypy/test_mypy.py:64-119]()

### Configuration Loading

The `PydanticPluginConfig` initialization method loads configuration from either TOML or INI format config files:

```mermaid
graph LR
    Options["mypy.Options<br/>has config_file attribute"]
    Config["PydanticPluginConfig.__init__"]
    
    TOMLCheck{"File extension<br/>.toml?"}
    TOMLParse["parse_toml(config_file)<br/>from pydantic/mypy.py"]
    INIParse["ConfigParser()<br/>from configparser"]
    
    ToolSection["tool.pydantic-mypy section"]
    ConfigSection["pydantic-mypy section"]
    
    Slots["Set __slots__ attributes:<br/>init_forbid_extra<br/>init_typed<br/>warn_required_dynamic_aliases<br/>debug_dataclass_transform"]
    
    Options --> Config
    Config --> TOMLCheck
    TOMLCheck -->|"Yes"| TOMLParse
    TOMLCheck -->|"No"| INIParse
    TOMLParse --> ToolSection
    INIParse --> ConfigSection
    ToolSection --> Slots
    ConfigSection --> Slots
```

**Sources:** [pydantic/mypy.py:135-139]()

## Type Transformation Process

### Transformation Pipeline

When mypy encounters a `BaseModel` subclass, the plugin transforms it through several stages within `PydanticModelTransformer.transform()`.

```mermaid
graph TB
    ClassDef["ClassDef node<br/>BaseModel subclass"]
    Transform["transform()"]
    
    CollectConfig["collect_config()"]
    CollectFields["collect_fields_and_class_vars()"]
    
    AddInit["add_initializer()"]
    AddConstruct["add_model_construct_method()"]
    SetFrozen["set_frozen()"]
    AdjustDec["adjust_decorator_signatures()"]
    
    Metadata["Store in TypeInfo.metadata<br/>METADATA_KEY"]
    
    ClassDef --> Transform
    Transform --> CollectConfig
    Transform --> CollectFields
    CollectFields --> AddInit
    CollectFields --> AddConstruct
    CollectFields --> SetFrozen
    Transform --> AdjustDec
    Transform --> Metadata
```

**Sources:** [pydantic/mypy.py:453-488]()

### Model Configuration Collection

The `collect_config` method gathers configuration from multiple sources with proper precedence:

1.  **Class Keywords**: e.g., `class Model(BaseModel, frozen=True)`.
2.  **Model Config Attribute**: `model_config = ConfigDict(...)`.
3.  **Legacy Config Class**: `class Config: ...`.
4.  **Parent Metadata**: Inheritance from parent models via `METADATA_KEY`.

**Sources:** [pydantic/mypy.py:516-590]()

## Field Handling

### Field Collection and Processing

The `collect_fields_and_class_vars` method collects fields from the current class and all ancestors in the MRO. Fields are collected in reverse MRO order so parent fields appear first, but child fields can override them.

```mermaid
graph TB
    Collect["collect_fields_and_class_vars(model_config, is_root_model)"]
    
    ReverseMRO["for info in reversed(cls.info.mro[1:-1]):<br/>Skip index 0 (current) and -1 (object)"]
    CheckMeta{"METADATA_KEY<br/>in info.metadata?"}
    AddDep["api.add_plugin_dependency<br/>(make_wildcard_trigger(info.fullname))"]
    ParentFields["PydanticModelField.deserialize<br/>(info, data, api)"]
    ExpandTypes["field.expand_typevar_from_subtype<br/>(cls.info, api)"]
    
    CurrentStmts["_get_assignment_statements_from_block<br/>(cls.defs)"]
    CollectStmt["collect_field_or_class_var_from_stmt<br/>(stmt, model_config, found_class_vars)"]
    
    FieldDict["found_fields dict<br/>keyed by field name"]
    ClassVarDict["found_class_vars dict<br/>keyed by name"]
    
    Collect --> ReverseMRO
    ReverseMRO --> CheckMeta
    CheckMeta -->|"Yes"| AddDep
    AddDep --> ParentFields
    ParentFields --> ExpandTypes
    ExpandTypes --> FieldDict
    CheckMeta -->|"No"| ReverseMRO
    
    Collect --> CurrentStmts
    CurrentStmts --> CollectStmt
    CollectStmt --> FieldDict
    CollectStmt --> ClassVarDict
```

**Sources:** [pydantic/mypy.py:592-658]()

### Field Type Inference and Descriptors

The `_infer_dataclass_attr_init_type` method infers field types for `__init__`, with special handling for descriptors that define `__set__` methods, allowing the `__init__` argument type to match the setter's input rather than the attribute's type [pydantic/mypy.py:811-847]().

**Sources:** [pydantic/mypy.py:811-847]()

## Generated Method Signatures

### __init__ Method Generation

The `add_initializer` method generates a type-aware `__init__` signature based on collected fields [pydantic/mypy.py:849-950](). It handles `BaseSettings` specially by looking up its base signature.

**Argument Kind Logic**:
- `ARG_OPT`: Used for `RootModel` root fields.
- `ARG_NAMED_OPT`: Used if a field has a default or if `force_optional` is set (e.g., in `model_construct`).
- `ARG_NAMED`: Used for required fields.

**Sources:** [pydantic/mypy.py:849-950]()

### model_construct Method Generation

The `add_model_construct_method` generates a signature for `model_construct` where all fields are optional, and a `_fields_set` parameter is included [pydantic/mypy.py:951-1086]().

**Sources:** [pydantic/mypy.py:951-1086]()

## Validator and Serializer Support

### Implicit Classmethod Conversion

The `adjust_decorator_signatures` method automatically marks validators and serializers as classmethods based on their decorator [pydantic/mypy.py:489-514]().

**IMPLICIT_CLASSMETHOD_DECORATOR_FULLNAMES**:
- `field_validator`
- `model_validator` (except `mode='after'` which can be an instance method)
- `serializer`
- `validator` (deprecated)
- `root_validator` (deprecated)

**Sources:** [pydantic/mypy.py:489-514](), [pydantic/mypy.py:99-106]()

## Dynamic Models and PlaceholderNodes

The plugin supports `create_model()` via `_pydantic_create_model_callback` [pydantic/mypy.py:161-165](). This callback makes variables assigned from `create_model()` usable as types by mypy.

If a model's base class is not yet fully analyzed, the plugin may use a `PlaceholderNode` [pydantic/mypy.py:39]() to defer processing until the base class is ready.

**Sources:** [pydantic/mypy.py:39](), [pydantic/mypy.py:161-191]()

## Error Detection and Reporting

The plugin includes several helper functions for reporting Pydantic-specific errors:

| Error Function | Condition | Message |
|----------------|-----------|---------|
| `error_from_attributes` | `from_orm` without config | "from_attributes" must be True |
| `error_required_dynamic_aliases` | Dynamic alias without config | Use populate_by_name or validate_by_name |
| `error_untyped_fields` | Field without type annotation | Untyped fields disallowed |
| `error_extra_fields_on_root_model` | RootModel with non-root field | Only "root" field allowed |

**Sources:** [pydantic/mypy.py:1314-1376]()

## Testing Infrastructure

The mypy test suite [tests/mypy/test_mypy.py]() executes mypy against test modules and compares the output with expected results [tests/mypy/test_mypy.py:135-184]().

**Test Configuration Matrix**:
- **No plugin**: Tests default mypy behavior [tests/mypy/test_mypy.py:65-77]().
- **Default plugin**: Tests standard Pydantic plugin behavior [tests/mypy/test_mypy.py:78-89]().
- **Strict plugin**: Tests with `init_typed=True` and other strict settings [tests/mypy/test_mypy.py:90-100]().

**Sources:** [tests/mypy/test_mypy.py:54-184]()

## Metadata Storage

The plugin stores processed information in the `TypeInfo.metadata` dictionary under the `METADATA_KEY` (`'pydantic-mypy-metadata'`) [pydantic/mypy.py:88]().

**Metadata Structure**:
- `fields`: Serialized `PydanticModelField` data.
- `class_vars`: Serialized `PydanticModelClassVar` data.
- `config`: Tracked configuration values.

**Sources:** [pydantic/mypy.py:88](), [pydantic/mypy.py:366-438]()

---

# Page: Experimental Features

# Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/pydantic/SKILL.md](.agents/skills/pydantic/SKILL.md)
- [docs/api/experimental.md](docs/api/experimental.md)
- [docs/concepts/config.md](docs/concepts/config.md)
- [docs/concepts/experimental.md](docs/concepts/experimental.md)
- [docs/concepts/fields.md](docs/concepts/fields.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/concepts/types.md](docs/concepts/types.md)
- [docs/examples/dynamic_models.md](docs/examples/dynamic_models.md)
- [docs/version-policy.md](docs/version-policy.md)
- [pydantic-core/python/pydantic_core/__init__.py](pydantic-core/python/pydantic_core/__init__.py)
- [pydantic-core/src/serializers/type_serializers/missing_sentinel.rs](pydantic-core/src/serializers/type_serializers/missing_sentinel.rs)
- [pydantic-core/src/validators/missing_sentinel.rs](pydantic-core/src/validators/missing_sentinel.rs)
- [pydantic-core/tests/serializers/test_missing_sentinel.py](pydantic-core/tests/serializers/test_missing_sentinel.py)
- [pydantic-core/tests/validators/test_missing_sentinel.py](pydantic-core/tests/validators/test_missing_sentinel.py)
- [pydantic/experimental/__init__.py](pydantic/experimental/__init__.py)
- [pydantic/experimental/arguments_schema.py](pydantic/experimental/arguments_schema.py)
- [pydantic/experimental/missing_sentinel.py](pydantic/experimental/missing_sentinel.py)
- [pydantic/experimental/pipeline.py](pydantic/experimental/pipeline.py)
- [pydantic/warnings.py](pydantic/warnings.py)
- [tests/test_experimental_arguments_schema.py](tests/test_experimental_arguments_schema.py)
- [tests/test_exports.py](tests/test_exports.py)
- [tests/test_missing_sentinel.py](tests/test_missing_sentinel.py)
- [tests/test_pipeline.py](tests/test_pipeline.py)
- [tests/typechecking/pipeline_api.py](tests/typechecking/pipeline_api.py)
- [tests/typechecking/uv.lock](tests/typechecking/uv.lock)

</details>



This page documents the experimental features in Pydantic, including the experimental pipeline API (`validate_as`, `transform`, constraint chaining), the `MISSING` sentinel, the arguments schema generator, and partial validation. These features are subject to change or removal and do not follow standard semantic versioning stability guarantees [docs/concepts/experimental.md:3-5](), [docs/version-policy.md:48-56]().

Sources: [docs/concepts/experimental.md:1-5](), [docs/version-policy.md:48-56]()

---

## Experimental Policy and Lifecycle

Pydantic introduces experimental capabilities to gather feedback before stabilizing them as core features [docs/concepts/experimental.md:3](). Experimental features are recognized by two naming conventions [docs/version-policy.md:57-68]():
1. Location in the `pydantic.experimental` module (e.g., `from pydantic.experimental import ...`) [docs/version-policy.md:61-65]().
2. The `experimental_` prefix on arguments, methods, or parameters within main modules [docs/version-policy.md:67-68]().

### Lifecycle Stages
1. **Introduction**: Added to `pydantic.experimental` or prefixed with `experimental_` [docs/version-policy.md:73]().
2. **Iteration**: APIs and behaviors may change or break across patch/minor releases [docs/version-policy.md:74]().
3. **Promotion or Removal**: Successful features are promoted into the core API while retaining a deprecated experimental alias. Unsuccessful features are removed entirely with a stub error message [docs/version-policy.md:75-83]().

Sources: [docs/version-policy.md:48-86]()

---

## Pipeline API

Introduced in v2.8.0, the experimental pipeline API provides a type-safe, composable interface for chaining validation (`validate_as`), data transformation (`transform`), and constraint checks (`constrain`) within `Annotated` definitions [docs/concepts/experimental.md:13-20](), [pydantic/experimental/pipeline.py:125-129]().

### Core Components
* **`validate_as(tp, *, strict=False)`**: Runs Pydantic validation for type `tp`. Using `...` (Ellipsis) implicitly uses the annotated field's type [pydantic/experimental/pipeline.py:141-163]().
* **`transform(func)`**: Applies an arbitrary Python callable to transform data mid-pipeline [pydantic/experimental/pipeline.py:130-140]().
* **`constrain(constraint)`**: Applies conditions (such as `annotated_types.Ge`, `Le`, `Len`, or custom predicates like `_Eq`, `_In`) [pydantic/experimental/pipeline.py:82-108](), [pydantic/experimental/pipeline.py:173-217]().
* **Logical Combinators**: Supports `|` (OR) and `&` (AND) operators on pipeline segments [docs/concepts/experimental.md:54-59](), [pydantic/experimental/pipeline.py:51-60]().

**Pipeline to CoreSchema Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Data Stream"]
        B["Validation Step"]
        C["Data Transformation"]
        D["Constraint Evaluation"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["_Pipeline[_InT, _OutT]"] --> F["_Step"]
        F --> G["_ValidateAs"]
        F --> H["_Transform"]
        F --> I["_Constraint"]
        
        E -- "compiles to" --> J["cs.ChainSchema"]
        J -- "contains" --> K["cs.CoreSchema"]
    end

    A --> E
    B --> G
    C --> H
    D --> I
```
Sources: [pydantic/experimental/pipeline.py:109-168](), [docs/concepts/experimental.md:13-30]()

---

## The MISSING Sentinel

The `MISSING` sentinel is an experimental sentinel value used to strictly differentiate between a field explicitly provided as `None` versus a field omitted entirely from input data [tests/test_missing_sentinel.py:11-30]().

### Implementation Details
* **Export Source**: Exported via `pydantic_core` and wrapped in `pydantic.experimental.missing_sentinel` [tests/test_missing_sentinel.py:6-9]().
* **Model Field Usage**: Annotated as `field: type | MISSING = MISSING`. Omitted fields evaluate to `MISSING` rather than raising validation errors, and are excluded during `model_dump()` [tests/test_missing_sentinel.py:12-21]().
* **JSON Schema Generation**: Fields unioned with `MISSING` are correctly treated as optional properties in generated JSON Schemas [tests/test_missing_sentinel.py:63-72]().

Sources: [tests/test_missing_sentinel.py:11-73](), [pydantic/experimental/missing_sentinel.py:1-20]()

---

## Arguments Schema Generator

The `generate_arguments_schema` utility compiles Python function signatures into a `CoreSchema` capable of validating arbitrary function arguments (`*args` and `**kwargs`) [tests/test_experimental_arguments_schema.py:10-40](), [pydantic/experimental/arguments_schema.py:1-44](). This module powers the internal mechanism used by `@validate_call`.

### Key Features
* **Schema Generation**: Supports standard `'arguments'` and `'arguments-v3'` core schema layouts [tests/test_experimental_arguments_schema.py:20-40]().
* **Parameter Filtering**: Accepts `parameters_callback` hooks to filter or ignore parameters (such as `self` or `cls`) during schema construction [tests/test_experimental_arguments_schema.py:14-23]().
* **Unpack Support**: Validates `Unpack[TypedDict]` annotations against keyword arguments [tests/test_experimental_arguments_schema.py:143-154]().

**Function Argument Validation Flow**
```mermaid
graph LR
    subgraph "Python Function"
        FN["def func(p: bool, *args, **kwargs)"]
    end

    subgraph "Experimental Generator"
        GEN["generate_arguments_schema"]
        CB["parameters_callback"]
    end

    subgraph "pydantic-core Validation"
        SV["SchemaValidator"]
        RES["ArgsKwargs / (args, kwargs)"]
    end

    FN --> GEN
    GEN -- "filters with" --> CB
    GEN -- "produces" --> SV
    SV -- "outputs" --> RES
```
Sources: [tests/test_experimental_arguments_schema.py:11-33](), [pydantic/experimental/arguments_schema.py:1-40]()

---

## Partial Validation

Added in v2.10, partial validation enables validation of incomplete JSON payloads or Python dictionaries, specifically designed for streaming Large Language Model (LLM) responses [docs/concepts/experimental.md:139-147]().

### Configuration Modes
* `False` / `'off'`: Default behavior (strict completion required) [docs/concepts/experimental.md:151]().
* `True` / `'on'`: Enables partial parsing for missing nested structures [docs/concepts/experimental.md:152]().
* `'trailing-strings'`: Allows incomplete string tokens at the termination boundary of the payload [docs/concepts/experimental.md:153]().

Partial validation is invoked by supplying the `experimental_allow_partial` flag to validation methods on `TypeAdapter` or `BaseModel` [docs/concepts/experimental.md:151-160]().

Sources: [docs/concepts/experimental.md:139-160]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/dependencies-check.yml](.github/workflows/dependencies-check.yml)
- [.github/workflows/docs-update.yml](.github/workflows/docs-update.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/third-party.yml](.github/workflows/third-party.yml)
- [.github/workflows/update-pydantic-people.yml](.github/workflows/update-pydantic-people.yml)
- [.github/workflows/upload-previews.yml](.github/workflows/upload-previews.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build-docs.sh](build-docs.sh)
- [pyproject.toml](pyproject.toml)
- [release/README.md](release/README.md)
- [tests/conftest.py](tests/conftest.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides an overview of Pydantic's development infrastructure and deployment processes. It covers the project's configuration management, version control, release automation, and the integration of the Python-Rust monorepo. For detailed information about specific subsystems, see:

- Testing infrastructure and test organization: [Testing Framework](#7.1)
- Continuous integration and automated workflows: [CI/CD Pipeline](#7.2)
- Documentation generation and publishing: [Documentation System](#7.3)
- Dependency management and versioning: [Versioning and Dependencies](#7.4)
- Release scripts and PyPI publishing: [Release Process](#7.5)

## Overview

Pydantic uses a modern Python development toolchain centered around `uv` for dependency management and workspace orchestration. The project maintains both Pydantic (pure Python) and `pydantic-core` (Rust) in a single repository workspace [uv.lock:12-15](), with automated release processes and comprehensive testing across multiple Python versions (3.10–3.15) and platforms [.github/workflows/ci.yml:26]().

### Development Lifecycle

```mermaid
flowchart TB
    DEV["Developer<br/>Local Changes"]
    
    subgraph "Local Development"
        EDIT["Edit Code"]
        PRECOMMIT["pre-commit hooks<br/>ruff, pyright"]
        UNITTEST["Run Tests<br/>pytest"]
    end
    
    subgraph "Version Control"
        BRANCH["Feature Branch"]
        PR["Pull Request"]
        MAIN["main branch"]
    end
    
    subgraph "CI/CD"
        LINT["Lint Job"]
        TEST["Test Matrix (3.10-3.15)"]
        CORE_BUILD["pydantic-core Build"]
        DOCS["Docs Build"]
    end
    
    subgraph "Release Process"
        PREPARE["prepare.py"]
        PUSH["push.py"]
        TAG["Git Tag"]
        PUBLISH["Publish to PyPI"]
    end
    
    DEV --> EDIT
    EDIT --> PRECOMMIT
    PRECOMMIT --> UNITTEST
    UNITTEST --> BRANCH
    BRANCH --> PR
    
    PR --> LINT
    PR --> TEST
    PR --> CORE_BUILD
    PR --> DOCS
    
    LINT --> MAIN
    TEST --> MAIN
    CORE_BUILD --> MAIN
    DOCS --> MAIN
    
    MAIN --> PREPARE
    PREPARE --> PUSH
    PUSH --> TAG
    TAG --> PUBLISH
```

**Development Lifecycle Diagram**

Sources: [pyproject.toml:1-140](), [.github/workflows/ci.yml:1-111](), [uv.lock:1-15]()

## Project Configuration

### pyproject.toml Structure

The `pyproject.toml` file is the central configuration hub, defining build requirements via `hatchling` [pyproject.toml:1-3]() and tool configurations for the entire workspace.

| Section | Purpose | Key Contents |
|---------|---------|--------------|
| `[build-system]` | Build backend | `hatchling` with `hatch-fancy-pypi-readme` |
| `[project]` | Metadata | Name, authors, and strict `pydantic-core` versioning |
| `[dependency-groups]` | Dev tools | `dev`, `docs`, `linting`, `testing-extra`, `typechecking` |
| `[tool.uv]` | Workspace | Defines `pydantic-core` as a workspace member |
| `[tool.pytest]` | Testing | Markers like `skip_json_schema_validation` |

Sources: [pyproject.toml:1-216]()

### Dependency Groups and Workspace

The project uses `uv` workspaces to manage the relationship between the Python frontend and Rust backend.

```mermaid
graph TB
    subgraph "Workspace: pydantic"
        ROOT["pyproject.toml"]
        PY_SRC["pydantic/"]
        TESTS["tests/"]
    end
    
    subgraph "Workspace Member: pydantic-core"
        CORE_DIR["pydantic-core/"]
        RUST_SRC["src/"]
        MATURIN["Cargo.toml"]
    end
    
    subgraph "Dependency Groups"
        LINT["linting: ruff, pyright"]
        TEST["dev: pytest, coverage"]
        DOCS["docs: mkdocs, material"]
    end
    
    ROOT -- "workspace member" --> CORE_DIR
    LINT -- "checks" --> PY_SRC
    TEST -- "validates" --> PY_SRC
    TEST -- "validates" --> CORE_DIR
```

**Workspace Organization Diagram**

Sources: [pyproject.toml:204-216](), [uv.lock:1-16](), [Makefile:2]()

## Version Management

### Version Information System

Pydantic enforces strict compatibility between the Python package and the compiled Rust `pydantic-core` binary through version alignment and runtime checks. For details on how dependency versions and core compatibility requirements are maintained, see [Versioning and Dependencies](#7.4).

Sources: [pyproject.toml:46-52](), [uv.lock:1-16]()

## Release Process

The release process is semi-automated, moving from local preparation to GitHub-hosted CI builds and PyPI publishing. For comprehensive documentation on the release scripts (`prepare.py`, `push.py`), changelog generation (`HISTORY.md`), and the monorepo merge strategy, see [Release Process](#7.5).

Sources: [.github/workflows/ci.yml:70-74]()

## Tool Configuration

### Makefile
The `Makefile` provides a unified interface for local development tasks [Makefile:1-148]():
- `make install`: Sets up the `uv` environment and pre-commit hooks [Makefile:13-17]().
- `make lint`: Runs both Python (`ruff`) and Rust (`cargo fmt`) linters [Makefile:42-43]().
- `make test`: Executes the `pytest` suite with parallel thread support [Makefile:73-75]().
- `make test-mypy`: Specifically runs integration tests for the Mypy plugin [Makefile:53-55]().

### Linting and Type Checking
- **Ruff**: Configured via pre-commit and `Makefile` targets for automated formatting and linting [Makefile:27-36](), [.github/workflows/ci.yml:20-48]().
- **Pyright**: Used for static type analysis in pre-commit and CI checks [.pre-commit-config.yaml:49-54]().
- **CodSpeed**: Integrated via GitHub Actions for performance regression testing [.github/workflows/codspeed.yml:1-63]().

Sources: [Makefile:1-148](), [.pre-commit-config.yaml:1-54](), [.github/workflows/codspeed.yml:1-63]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [release/README.md](release/README.md)
- [tests/benchmarks/__init__.py](tests/benchmarks/__init__.py)
- [tests/benchmarks/generate_north_star_data.py](tests/benchmarks/generate_north_star_data.py)
- [tests/benchmarks/shared.py](tests/benchmarks/shared.py)
- [tests/benchmarks/test_fastapi_startup_generics.py](tests/benchmarks/test_fastapi_startup_generics.py)
- [tests/benchmarks/test_fastapi_startup_simple.py](tests/benchmarks/test_fastapi_startup_simple.py)
- [tests/benchmarks/test_model_schema_generation.py](tests/benchmarks/test_model_schema_generation.py)
- [tests/benchmarks/test_model_schema_generation_recursive.py](tests/benchmarks/test_model_schema_generation_recursive.py)
- [tests/benchmarks/test_model_serialization.py](tests/benchmarks/test_model_serialization.py)
- [tests/benchmarks/test_model_validation.py](tests/benchmarks/test_model_validation.py)
- [tests/benchmarks/test_north_star.py](tests/benchmarks/test_north_star.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_docs.py](tests/test_docs.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes Pydantic's testing infrastructure built on `pytest`. It covers the configuration, core test fixtures, utility classes, and benchmark infrastructure. The framework is designed to handle complex scenarios including dynamic module creation, subprocess isolation, JSON Schema validation, and performance monitoring.

For information about CI/CD workflows, see [CI/CD Pipeline](7.2). For documentation testing, see [Documentation System](7.3).

---

## Test Organization

The Pydantic test suite is distributed across several specialized directories to separate functional tests from integration and performance tests.

### Directory Structure

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `tests/` | Core library tests (BaseModel, Types, Validators) | `conftest.py`, `test_main.py` |
| `tests/mypy/` | Mypy plugin integration tests | `test_mypy.py` |
| `tests/typechecking/` | Static analysis tests (Pyright, Mypy, Pyrefly) | `pyproject.toml` |
| `tests/benchmarks/` | Performance regression and "North Star" benchmarks | `test_north_star.py`, `shared.py` |
| `pydantic-core/tests/` | Low-level Rust-engine tests | (In pydantic-core sub-repo) |

**Sources:** [Makefile:2-2]() | [Makefile:53-71]() | [.gitignore:27-34]()

---

## pytest Configuration

### Command-Line Options
The framework extends `pytest` with custom flags to control specialized test suites, particularly for static analysis.

- `--test-mypy`: Enables execution of mypy plugin tests. [tests/conftest.py:33-33]()
- `--update-mypy`: Updates the expected output files for mypy tests when changes occur in the plugin or mypy itself. [tests/conftest.py:34-34]()

Additionally, `pyproject.toml` defines `pytest` options:
- `testpaths = ['tests']`: Specifies the directories where tests are discovered. [pyproject.toml:187-187]()
- `strict = true`: Enforces strict pytest behavior. [pyproject.toml:188-188]()
- `filterwarnings = ['error', 'ignore:path is deprecated.*:DeprecationWarning:']`: Configures warning handling, treating most warnings as errors but ignoring specific deprecation warnings. [pyproject.toml:189-191]()
- `addopts`: Includes options for `pytest-benchmark` such as column display, grouping, and disabling by default. [pyproject.toml:192-197]()
- `markers`: Defines custom markers like `skip_json_schema_validation` and `timeout`. [pyproject.toml:198-202]()

### Environment and Global Setup
- **`disable_error_urls`**: An autouse session-scoped fixture that sets `PYDANTIC_ERRORS_INCLUDE_URL='false'`. This prevents Pydantic from appending version-specific documentation URLs to error messages, ensuring test output remains stable across releases. [tests/conftest.py:64-68]()
- **Parallel Execution**: The framework identifies "thread-unsafe" fixtures (like `benchmark`, `tmp_path`, or those using `monkeypatch`) and automatically applies the `thread_unsafe` marker via the `pytest_itemcollected` hook. [tests/conftest.py:204-221]()

**Sources:** [pyproject.toml:185-202]() | [tests/conftest.py:33-34]() | [tests/conftest.py:64-68]() | [tests/conftest.py:204-221]()

---

## Core Test Fixtures

### Dynamic Code Execution

#### `create_module`
This fixture allows tests to define a Python module dynamically. It is used extensively to test import-time logic, namespace resolution, and `model_rebuild` behavior.

1. **Source Extraction**: Uses `inspect.getsource` and `textwrap.dedent` to extract the body of a decorated function. [tests/conftest.py:37-51]()
2. **File Persistence**: Writes the code to a temporary file in `tmp_path` with a sanitized, unique name. [tests/conftest.py:54-61]()
3. **Assertion Rewriting**: Optionally uses `AssertionRewritingHook` to ensure `assert` statements within the dynamic module provide detailed pytest failure messages. [tests/conftest.py:98-100]()
4. **Importing**: Manually creates a module spec and executes it, making it available in `sys.modules`. [tests/conftest.py:104-106]()

#### `subprocess_run_code`
Executes a snippet of code in a completely isolated Python subprocess. This is critical for testing environment variable impacts or scenarios where global state (like `typing` caches) must be pristine. [tests/conftest.py:113-128]()

### Schema Monitoring

#### `generate_schema_calls`
Monitors how many times `GenerateSchema.generate_schema` is invoked. It uses a `CallCounter` and `monkeypatch` to track top-level (non-recursive) calls, allowing tests to verify that schema caching is working correctly. [tests/conftest.py:154-170]()

#### `validate_json_schemas`
An autouse fixture that intercepts calls to `GenerateJsonSchema.generate`. It validates the resulting JSON Schema against the **Draft 2020-12** specification using `jsonschema.Draft202012Validator`. Tests can opt-out using the `@pytest.mark.skip_json_schema_validation` marker. [tests/conftest.py:173-190]()

**Sources:** [tests/conftest.py:37-51]() | [tests/conftest.py:54-61]() | [tests/conftest.py:98-100]() | [tests/conftest.py:104-106]() | [tests/conftest.py:113-128]() | [tests/conftest.py:154-170]() | [tests/conftest.py:173-190]()

---

## Benchmark Infrastructure

Pydantic uses `pytest-benchmark` and `CodSpeed` for performance tracking. Benchmarks are located in `tests/benchmarks/`.

### Benchmark Categories

```mermaid
graph TD
    subgraph "Benchmark Suite"
        NS["North Star Benchmarks<br/>test_north_star.py"]
        VAL["Validation Benchmarks<br/>test_model_validation.py"]
        SER["Serialization Benchmarks<br/>test_model_serialization.py"]
        GEN["Schema Generation Benchmarks<br/>test_model_schema_generation.py"]
        FASTAPI_SIMPLE["FastAPI Startup Simple<br/>test_fastapi_startup_simple.py"]
        FASTAPI_GENERIC["FastAPI Startup Generics<br/>test_fastapi_startup_generics.py"]
    end

    subgraph "Entities"
        TA["TypeAdapter"]
        BM["BaseModel"]
        DC["Pydantic Dataclass"]
    end

    NS -->|uses| TA
    VAL -->|uses| BM
    SER -->|uses| BM
    GEN -->|uses| BM
    GEN -->|uses| DC
    FASTAPI_SIMPLE -->|uses| BM
    FASTAPI_SIMPLE -->|uses| TA
    FASTAPI_GENERIC -->|uses| BM
    FASTAPI_GENERIC -->|uses| TA
```

**Sources:** [tests/benchmarks/test_north_star.py:18-62]() | [tests/benchmarks/test_model_validation.py:13-45]() | [tests/benchmarks/test_model_schema_generation.py:35-232]() | [tests/benchmarks/test_fastapi_startup_simple.py:24-97]() | [tests/benchmarks/test_fastapi_startup_generics.py:48-121]()

### Key Performance Indicators
- **North Star**: A high-level integration benchmark simulating a "real-world" complex model (Profiles, Blogs, Persons) with nested unions and discriminators. It measures `validate_json`, `validate_python`, and `dump_json`. [tests/benchmarks/test_north_star.py:23-62]()
- **Schema Generation**: Measures the time to build `CoreSchema`. It utilizes `DeferredModel` (models with `defer_build: True`) to ensure the benchmark only measures the `model_rebuild` phase. [tests/benchmarks/shared.py:227-232]() | [tests/benchmarks/test_model_schema_generation.py:37-42]()
- **FastAPI Startup**: Benchmarks designed to simulate the startup performance of FastAPI applications, focusing on the overhead of `TypeAdapter` creation for various model structures, including generics. [tests/benchmarks/test_fastapi_startup_simple.py:24-97]() | [tests/benchmarks/test_fastapi_startup_generics.py:48-121]()

### Profiling and CI Integration
- **CodSpeed**: Integrated via GitHub Actions to provide performance regression checks on every PR. It runs benchmarks in `simulation` mode with `pydantic-core` compiled with profiling symbols. [.github/workflows/codspeed.yml:50-63]()
- **PGO (Profile Guided Optimization)**: The `Makefile` and CI workflows support building `pydantic-core` with PGO to maximize runtime performance. [.github/workflows/ci.yml:187-200]()

**Sources:** [tests/benchmarks/test_north_star.py:23-62]() | [tests/benchmarks/shared.py:227-232]() | [tests/benchmarks/test_model_schema_generation.py:37-42]() | [tests/benchmarks/test_fastapi_startup_simple.py:24-97]() | [tests/benchmarks/test_fastapi_startup_generics.py:48-121]() | [.github/workflows/codspeed.yml:50-63]() | [.github/workflows/ci.yml:187-200]()

---

## Static Analysis Testing

Pydantic maintains rigorous checks for various type checkers. These are invoked via the `Makefile` and run against the `tests/typechecking/` directory.

| Tool | Command | Purpose |
|------|---------|---------|
| **Mypy** | `make test-typechecking-mypy` | Validates Pydantic's PEP 484 compliance and plugin behavior. [Makefile:65-67]() |
| **Pyright** | `make test-typechecking-pyright` | Ensures compatibility with Pyright/Pylance. [Makefile:62-64]() |
| **Pyrefly** | `make test-typechecking-pyrefly` | Experimental static analysis testing. [Makefile:68-70]() |

**Sources:** [Makefile:62-70]()

---

## Documentation Example Tests

The `tests/test_docs.py` module is responsible for testing code examples embedded within the Pydantic documentation. This ensures that all code snippets in the documentation are correct and up-to-date.

- **`find_examples`**: Discovers code examples within the `docs/` and `pydantic/` directories. [tests/test_docs.py:20-20]()
- **`run_example`**: Executes each discovered example. It handles various settings specified in the example's prefix, such as `skip`, `xfail`, `requires` (Python version), and `group` (for shared state between examples). [tests/test_docs.py:86-165]()
- **`print_callback`**: Modifies error URLs in printed output to ensure consistency across versions. [tests/test_docs.py:82-83]()
- **`set_cwd` fixture**: Changes the current working directory to the project root before running documentation tests to resolve relative paths correctly. [tests/test_docs.py:178-188]()
- **`@pytest.mark.thread_unsafe`**: Marks these tests as thread-unsafe due to their interaction with file system and global state. [tests/test_docs.py:167-167]()

**Sources:** [tests/test_docs.py:20-20]() | [tests/test_docs.py:82-83]() | [tests/test_docs.py:86-165]() | [tests/test_docs.py:167-167]() | [tests/test_docs.py:178-188]()

---

## Data Flow: From Test to Result

The following diagram illustrates how a typical test interacts with the Pydantic testing utilities to produce a result.

```mermaid
sequenceDiagram
    participant T as Test Function
    participant CM as create_module
    participant GS as generate_schema_calls
    participant VJ as validate_json_schemas
    participant PC as pydantic-core

    T->>CM: Provide source string
    CM->>CM: _create_module_file()
    CM-->>T: Return dynamic module
    
    T->>GS: reset()
    T->>T: Instantiate BaseModel
    
    T->>PC: model_validate()
    PC-->>T: Validated Object
    
    T->>T: model_json_schema()
    activate VJ
    VJ->>VJ: Draft202012Validator.check_schema()
    VJ-->>T: Valid Schema
    deactivate VJ
    
    T->>GS: count
    Note over T,GS: Verify caching logic
```

**Sources:** [tests/conftest.py:66-103]() | [tests/conftest.py:145-182]() | [tests/benchmarks/shared.py:231-232]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/core-build-pgo-wheel/action.yml](.github/actions/core-build-pgo-wheel/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pyodide/pylock.314.toml](.github/pyodide/pylock.314.toml)
- [.github/pyodide/requirements.in](.github/pyodide/requirements.in)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/dependencies-check.yml](.github/workflows/dependencies-check.yml)
- [.github/workflows/docs-update.yml](.github/workflows/docs-update.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/third-party.yml](.github/workflows/third-party.yml)
- [.github/workflows/update-pydantic-people.yml](.github/workflows/update-pydantic-people.yml)
- [.github/workflows/upload-previews.yml](.github/workflows/upload-previews.yml)
- [.yamlfmt.yaml](.yamlfmt.yaml)
- [build-docs.sh](build-docs.sh)
- [pydantic-core/Makefile](pydantic-core/Makefile)
- [pydantic-core/pyproject.toml](pydantic-core/pyproject.toml)
- [tests/test_meta.py](tests/test_meta.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for Pydantic. The pipeline manages the lifecycle of both the Python `pydantic` package and the Rust-based `pydantic-core` library, including cross-platform compilation, PGO optimization, performance profiling, coverage reporting, and extensive third-party integration testing.

## Overview

Pydantic's CI/CD system is built on GitHub Actions and uses `uv` as the primary package and dependency manager [.github/workflows/ci.yml:32-35](). The system runs comprehensive checks on every pull request and push to `main`, including:
*   **Multi-runtime testing**: Python 3.10 through 3.15, including free-threaded variants (e.g., `3.14t`, `3.15t`) [.github/workflows/ci.yml:26-26]().
*   **Native compilation**: Cross-platform Rust builds for `pydantic-core` via `maturin` [.github/workflows/ci.yml:167-173]().
*   **Performance Engineering**: Profile-Guided Optimization (PGO) for production wheels [.github/workflows/ci.yml:187-210]() and CodSpeed profiling [.github/workflows/codspeed.yml:1-63]().
*   **Ecosystem Validation**: Daily testing against major downstream consumers like FastAPI, SQLModel, and Beanie [.github/workflows/third-party.yml:37-171]().

Sources: [.github/workflows/ci.yml:1-190](), [.github/workflows/codspeed.yml:1-63](), [.github/workflows/third-party.yml:1-171]()

## Main CI Workflow Architecture

The primary CI workflow orchestrates validation, compilation, and testing. Following the monorepo structure, this workflow handles both Python linting and the complex Rust build matrix.

### Build and Test Pipeline
The following diagram illustrates the flow from code change to release artifacts, highlighting the relationship between Python-side testing and Rust-side compilation.

```mermaid
graph TD
    subgraph "Triggers"
        A["PushToMain"]
        B["PullRequest"]
        C["Tags"]
    end

    subgraph "Validation"
        LINT["lint matrix<br/>python-version: 3.10-3.15"]
    end

    subgraph "Core Compilation"
        SDIST["core-build-sdist"]
        WHEELS["core-build<br/>matrix: os/target/interpreter"]
        PGO["core-build-pgo"]
    end

    subgraph "Publish and Coverage"
        PREVIEW["upload-previews<br/>smokeshow coverage"]
        COVCOMMENT["coverage.yml<br/>post-coverage-comment"]
    end

    A & B & C --> LINT
    LINT --> SDIST
    SDIST --> WHEELS
    WHEELS --> PGO
    PGO --> PREVIEW
    PREVIEW --> COVCOMMENT
```

Sources: [.github/workflows/ci.yml:1-188](), [.github/workflows/upload-previews.yml:1-38](), [.github/workflows/coverage.yml:1-25]()

**Key Job Definitions:**
*   **`lint`**: Runs `ruff` and `pre-commit` across Python versions `3.10` through `3.15` [.github/workflows/ci.yml:20-48]().
*   **`core-build-sdist`**: Builds the source distribution for `pydantic-core` using `maturin` [.github/workflows/ci.yml:49-69]().
*   **`core-build`**: Compiles `pydantic-core` across Linux, macOS, and Windows targets, including various interpreters and manylinux/musllinux variants [.github/workflows/ci.yml:70-185]().

Sources: [.github/workflows/ci.yml:20-185]()

## Rust Compilation and PGO

`pydantic-core` is compiled via `maturin` and `PyO3` [pydantic-core/pyproject.toml:1-3](). The CI utilizes Maturin actions to produce wheels for an extensive matrix of interpreters, supporting CPython, PyPy, and GraalPy.

### Profile-Guided Optimization (PGO)
To maximize runtime performance, Pydantic builds PGO-optimized wheels for supported architectures [pydantic-core/pyproject.toml:98-100](). 

**PGO Implementation Details:**
The configuration in `pydantic-core/pyproject.toml` defines the `pgo-command`:
```toml
pgo-command = "uv export --group testing-extra --no-emit-workspace --no-emit-package numpy --no-emit-package pandas --no-hashes --no-header --no-annotate -o target/pgo-requirements.txt && uv pip install -r target/pgo-requirements.txt && uv run --active --no-sync pytest tests/benchmarks"
```
[pydantic-core/pyproject.toml:99-99]()

### WASM and Emscripten Targets
The build system supports WASM environments through configuration and dependency groups like `wasm` defined in `pydantic-core/pyproject.toml` [pydantic-core/pyproject.toml:82-82]().

Sources: [pydantic-core/pyproject.toml:1-177](), [.github/workflows/ci.yml:1-200]()

## Performance and Memory Testing

Pydantic integrates specialized workflows for profiling performance and tracking code coverage.

### CodSpeed Profiling
The `codspeed` workflow runs performance benchmarks on push to `main` and pull requests [.github/workflows/codspeed.yml:1-11](). It installs Rust stable with llvm-tools, caches the workspace via `Swatinem/rust-cache`, builds `pydantic-core` with profiling symbols (`CARGO_PROFILE_RELEASE_DEBUG: 'line-tables-only'`, `CARGO_PROFILE_RELEASE_STRIP: 'false'`), and executes benchmarks via `pytest ./tests/benchmarks ./tests/pydantic_core/benchmarks --codspeed` [.github/workflows/codspeed.yml:38-63]().

### Coverage and Previews
Coverage reports are generated during testing and uploaded via `smokeshow` in the `upload-previews.yml` workflow, enforcing a coverage threshold [.github/workflows/upload-previews.yml:30-38](). Additionally, `coverage.yml` posts a coverage comment on pull requests using `py-cov-action/python-coverage-comment-action` [.github/workflows/coverage.yml:1-25]().

Sources: [.github/workflows/codspeed.yml:1-63](), [.github/workflows/upload-previews.yml:1-38](), [.github/workflows/coverage.yml:1-25]()

## Ecosystem and Integration Testing

Pydantic maintains comprehensive integration workflows to test downstream libraries and family packages.

### Third-Party Integration Matrix
The `third-party.yml` workflow runs daily cron jobs or manual dispatches (as well as PRs labeled `third-party-tests`) against major libraries [.github/workflows/third-party.yml:13-43]().

| Project | Target Repository | Python Versions | Key Steps |
| :--- | :--- | :--- | :--- |
| **FastAPI** | `fastapi/fastapi` | `3.10` to `3.14` [.github/workflows/third-party.yml:49-49]() | Install editable pydantic-latest / pydantic-core, run `pytest tests` [.github/workflows/third-party.yml:67-77]() |
| **SQLModel** | `fastapi/sqlmodel` | `3.10` to `3.14` [.github/workflows/third-party.yml:91-91]() | Install editable pydantic-latest, run `pytest tests` [.github/workflows/third-party.yml:109-121]() |
| **Beanie** | `BeanieODM/beanie` | `3.13` (with MongoDB 8.0) [.github/workflows/third-party.yml:136-158]() | Start MongoDB container, install via pip, run `pytest -v tests/` [.github/workflows/third-party.yml:154-170]() |

### Pydantic Family Integration & Dependencies Check
*   **`integration.yml`**: Tests `pydantic-settings` and `pydantic-extra-types` across Python `3.10` through `3.15` using [.github/workflows/integration.yml:1-46]().
*   **`dependencies-check.yml`**: Periodically checks compatibility across varying dependency version bounds using `samuelcolvin/list-python-dependencies` [.github/workflows/dependencies-check.yml:1-64]().

Sources: [.github/workflows/third-party.yml:1-176](), [.github/workflows/integration.yml:1-46](), [.github/workflows/dependencies-check.yml:1-64]()

## Code Entity Association for CI Workflows

The following diagram bridges CI workflow files and jobs to their underlying execution commands and tools.

```mermaid
graph LR
    subgraph "CIWorkflowFiles"
        CI_YML[".github/workflows/ci.yml"]
        CODSPEED_YML[".github/workflows/codspeed.yml"]
        THIRD_YML[".github/workflows/third-party.yml"]
        INTEG_YML[".github/workflows/integration.yml"]
    end

    subgraph "CodeEntitiesAndCommands"
        MATURIN["maturin-action"]
        PYTEST_BENCH["pytest --codspeed"]
        FASTAPI_TEST["pytest tests (FastAPI)"]
        MAKE_SETTINGS["make test-pydantic-settings"]
    end

    CI_YML --> MATURIN
    CODSPEED_YML --> PYTEST_BENCH
    THIRD_YML --> FASTAPI_TEST
    INTEG_YML --> MAKE_SETTINGS
```

Sources: [.github/workflows/ci.yml:1-188](), [.github/workflows/codspeed.yml:1-63](), [.github/workflows/third-party.yml:1-176](), [.github/workflows/integration.yml:1-46]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/api/pydantic_core.md](docs/api/pydantic_core.md)
- [docs/concepts/json.md](docs/concepts/json.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/examples/custom_validators.md](docs/examples/custom_validators.md)
- [docs/examples/files.md](docs/examples/files.md)
- [docs/examples/orms.md](docs/examples/orms.md)
- [docs/examples/queues.md](docs/examples/queues.md)
- [docs/examples/requests.md](docs/examples/requests.md)
- [docs/extra/tweaks.css](docs/extra/tweaks.css)
- [docs/favicon.png](docs/favicon.png)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/integrations/llms.md](docs/integrations/llms.md)
- [docs/logo-white.svg](docs/logo-white.svg)
- [docs/plugins/conversion_table.py](docs/plugins/conversion_table.py)
- [docs/plugins/main.py](docs/plugins/main.py)
- [docs/theme/announce.html](docs/theme/announce.html)
- [docs/theme/main.html](docs/theme/main.html)
- [docs/why.md](docs/why.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document describes the documentation system used by Pydantic. It covers the technical infrastructure, build tools, customizations, and workflow for maintaining and generating the Pydantic documentation found at [docs.pydantic.dev](https://docs.pydantic.dev/).

## Overview

Pydantic's documentation system is built using MkDocs with the Material theme, enhanced with custom plugins and extensions. The system provides comprehensive documentation including conceptual guides, API references, examples, error messages, and integration information. 

The documentation system provides:

1. Versioned documentation (latest/stable release, development, and previous versions) via `mike`.
2. API documentation generated from docstrings using `mkdocstrings`.
3. Integrated search with Algolia.
4. Interactive code examples and automatic Python version tabs.
5. Optimized presentation for both human readers and AI assistants (via `llms.txt`).

Sources: [mkdocs.yml:1-343](), [README.md:1-11](), [docs/index.md:1-15]()

## Documentation Architecture

### Documentation Build System

The build system relies on MkDocs hooks defined in `docs/plugins/main.py` to perform pre-processing of Markdown and integration of external data like the changelog.

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        MD["Markdown Files\n(docs/*.md)"]
        PY["Python Source Files\n(pydantic/*.py)"]
        YAML["MkDocs Config\n(mkdocs.yml)"]
        HIST["HISTORY.md"]
    end

    subgraph "Build Process"
        MkDocs["MkDocs Engine"]
        PreBuild["on_pre_build()\n(docs/plugins/main.py:44-52)"]
        PageMD["on_page_markdown()\n(docs/plugins/main.py:54-75)"]
        MkDocStrings["mkdocstrings\nPlugin"]
    end

    subgraph "Processing Functions"
        AddChangelog["add_changelog()\n(docs/plugins/main.py:81-91)"]
        AddRunDeps["add_mkdocs_run_deps()\n(docs/plugins/main.py:93-137)"]
        UpgradePython["upgrade_python()\n(docs/plugins/main.py:144-185)"]
        InsertJSON["insert_json_output()\n(docs/plugins/main.py:201-207)"]
        RenderIndex["render_index()\n(docs/plugins/main.py:60)"]
        RenderWhy["render_why()\n(docs/plugins/main.py:62)"]
        RenderPydanticSettings["render_pydantic_settings()\n(docs/plugins/main.py:64)"]
        BuildSchemaMappings["build_schema_mappings()\n(docs/plugins/main.py:66)"]
        BuildConversionTable["build_conversion_table()\n(docs/plugins/main.py:68)"]
        DevtoolsExample["devtools_example()\n(docs/plugins/main.py:70)"]
        PopulatePydanticPeople["populate_pydantic_people()\n(docs/plugins/main.py:72)"]
    end

    subgraph "Output"
        HTML["HTML Documentation\n(site/)"]
        Algolia["Algolia Search Index"]
        LLMs["llms.txt\n(docs/index.md:9)"]
        Redirects["URL Redirects\n(mkdocs.yml:260-333)"]
    end

    MD --> MkDocs
    PY --> MkDocStrings
    YAML --> MkDocs
    HIST --> AddChangelog
    
    MkDocs --> PreBuild
    PreBuild --> AddChangelog
    PreBuild --> AddRunDeps
    
    MkDocs --> PageMD
    PageMD --> UpgradePython
    PageMD --> InsertJSON
    PageMD --> RenderIndex
    PageMD --> RenderWhy
    PageMD --> RenderPydanticSettings
    PageMD --> BuildSchemaMappings
    PageMD --> BuildConversionTable
    PageMD --> DevtoolsExample
    PageMD --> PopulatePydanticPeople
    
    MkDocStrings --> HTML
    
    MkDocs --> LLMs
    MkDocs --> HTML
    MkDocs --> Redirects
```

Sources: [mkdocs.yml:189-211](), [docs/plugins/main.py:1-75](), [docs/index.md:9]()

### Documentation Structure

The documentation is organized into logical sections within the `nav` configuration of `mkdocs.yml`.

| Section | Content Type | File Location |
|:---|:---|:---|
| **Get Started** | Installation, Migration, Changelog | `docs/*.md` |
| **Concepts** | Deep dives into Models, Fields, JSON, etc. | `docs/concepts/*.md` |
| **API Documentation** | Generated reference for `pydantic` and `pydantic_core` | `docs/api/*.md` |
| **Internals** | Architecture and Annotation resolution | `docs/internals/*.md` |
| **Examples** | Real-world usage (DBs, Web, Queues) | `docs/examples/*.md` |
| **Error Messages** | Error handling and validation errors | `docs/errors/*.md` |
| **Integrations** | Mypy, PyCharm, Logfire, LLMs | `docs/integrations/*.md` |

Sources: [mkdocs.yml:90-184]()

## Documentation Generation Process

### Hooks and Plugins

Pydantic utilizes `mkdocs-material` features and custom Python logic to maintain high-quality docs.

*   **Changelog Sync**: `add_changelog()` reads the top-level `HISTORY.md`, processes GitHub handles into links using regex, and writes it to `docs/changelog.md` to ensure the documentation site is always up-to-date with releases [docs/plugins/main.py:81-91]().
*   **Browser-Run Dependencies**: `add_mkdocs_run_deps()` extracts versions for `pydantic-core` and `pydantic-extra-types` from `pyproject.toml` and `uv.lock`, injecting them into `docs/theme/mkdocs_run_deps.html` so interactive examples can run with correct versions [docs/plugins/main.py:93-137](). This HTML snippet is then included in the main theme template [docs/theme/main.html:10]().
*   **Python Version Tabs**: `upgrade_python()` automatically generates tabs for different Python versions (3.9 through 3.13) by applying `pyupgrade` to code blocks. This ensures users see syntax appropriate for their environment [docs/plugins/main.py:144-185](). The `MIN_MINOR_VERSION` and `MAX_MINOR_VERSION` constants control the range of Python versions [docs/plugins/main.py:140-141]().
*   **Conversion Table**: The `build_conversion_table()` function in `docs/plugins/main.py` renders a Markdown table based on data defined in `docs/plugins/conversion_table.py` [docs/plugins/main.py:68](). This table details type conversion behavior in Pydantic.

### API Documentation Generation

API reference pages are generated using `mkdocstrings`. The system extracts Google-style docstrings from the source code.

*   **Pydantic Core**: API docs for the Rust-backed core are found in `api/pydantic_core.md` [mkdocs.yml:141]().
*   **BaseModel**: Detailed reference for the primary class in `api/base_model.md` [mkdocs.yml:122]().

Sources: [docs/contributing.md:150-161](), [mkdocs.yml:120-159]()

## Documentation Versioning

Versioning is handled by `mike`, integrated into the `mkdocs.yml` configuration [mkdocs.yml:53-54]().

1.  **Development**: Commits to `main` update the `dev` path.
2.  **Latest**: The `latest` alias points to the most recent stable release.
3.  **Historical**: Specific versions (e.g., v2.9) are preserved.
4.  **Update Strategy**: For out-of-cycle documentation fixes, contributors cherry-pick changes from `main` to a `docs-update` branch, which triggers a deployment to the `latest` version [docs/contributing.md:125-139]().

## Search and AI Integration

### Algolia Search
The documentation uses Algolia for high-performance search. Configuration includes custom CSS for search result highlights and JavaScript for the search interface [mkdocs.yml:81-83](), [docs/extra/tweaks.css:196-217]().

### LLMs.txt
Pydantic generates an `llms.txt` file (and a full version `llms-full.txt`) to serve as a context source for Large Language Models. This is defined in the `llmstxt` section of the config, grouping key documentation areas like Concepts and API for easy ingestion by AI tools [mkdocs.yml:219-237](), [docs/index.md:9]().

## Code Examples and Testing

Code examples are a first-class citizen in Pydantic's documentation.

*   **Validation**: Documentation examples are tested using `pytest-examples` in `tests/test_docs.py`. This ensures that every snippet shown to users actually runs and produces the expected output [tests/test_docs.py:15-20]().
*   **Mocking**: Tests for documentation examples often mock `datetime.now()` to ensure reproducible output in the docs [tests/test_docs.py:67-70]().
*   **Symlink/Path Strategy**: The test suite sets the current working directory to the project root to ensure relative paths in examples (like loading files) work correctly during testing [tests/test_docs.py:174-184]().

Sources: [tests/test_docs.py:1-205](), [docs/contributing.md:110-119]()

## Styling and Theming

The system uses the Material theme with extensive overrides:

*   **Custom Palette**: Uses a "pink" primary and accent color with support for light, dark, and system preference modes [mkdocs.yml:9-29]().
*   **Admonitions**: Custom admonition styles are defined for `api` and `logfire` links, including custom SVG icons [docs/extra/tweaks.css:98-128]().
*   **Interactive UI**: Includes `extra/feedback.js` for page ratings and `extra/terminal.css` for terminal-like code blocks [mkdocs.yml:78-84]().

Sources: [mkdocs.yml:6-47](), [docs/extra/tweaks.css:1-152]()

## Redirects

To prevent broken links after restructuring (especially during the V1 to V2 transition), `mkdocs.yml` maintains a large `redirect_maps` section. This maps legacy paths like `usage/models.md` to their new locations in `concepts/models.md` [mkdocs.yml:260-333]().

Sources: [mkdocs.yml:260-333]()

---

# Page: Versioning and Dependencies

# Versioning and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.cff](CITATION.cff)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [pydantic-core/Cargo.lock](pydantic-core/Cargo.lock)
- [pydantic-core/Cargo.toml](pydantic-core/Cargo.toml)
- [pydantic-core/src/validators/uuid.rs](pydantic-core/src/validators/uuid.rs)
- [pydantic-core/tests/validators/test_uuid.py](pydantic-core/tests/validators/test_uuid.py)
- [pydantic/_internal/_docs_extraction.py](pydantic/_internal/_docs_extraction.py)
- [pydantic/_internal/_git.py](pydantic/_internal/_git.py)
- [pydantic/version.py](pydantic/version.py)
- [pyproject.toml](pyproject.toml)
- [release/README.md](release/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_docs_extraction.py](tests/test_docs_extraction.py)
- [tests/test_version.py](tests/test_version.py)
- [uv.lock](uv.lock)

</details>



This document covers Pydantic's version management system, dependency compatibility checking, and version information utilities. It focuses on the tight coupling between `pydantic` and `pydantic-core`, the version enforcement mechanisms, and tools for debugging version-related issues.

For information about the overall development infrastructure and CI/CD, see [CI/CD Pipeline](). For release automation and documentation deployment, see [Documentation System]().

## Overview

Pydantic enforces strict version compatibility between the pure Python `pydantic` package and the Rust-based `pydantic-core` package. This ensures that the schema generation logic in Python remains synchronized with the validation engine in Rust. Since version 2.13.0, `pydantic-core` has been merged into the main `pydantic` repository as a monorepo, though they remain separate packages on PyPI.

The version management system includes:
- A single source of truth for the current version in `pydantic/version.py`.
- Runtime checks to prevent version mismatches with the binary core.
- Dependency specification via `pyproject.toml` using `hatchling` and `uv`.
- Optional extras for extended functionality (email, timezone).

Sources: [pydantic/version.py:1-113](), [pyproject.toml:1-216](), [HISTORY.md:1-94]()

## Version Constants

### VERSION Constant

The `VERSION` constant in [pydantic/version.py:11]() holds the current version string and serves as the single source of truth for Pydantic's version:

```python
VERSION = '2.14.0b2'
```

This string follows the [PEP 440](https://peps.python.org/pep-0440/) version specifier format. The version constant is also synchronized with [CITATION.cff:47]() for academic citations and metadata.

Sources: [pydantic/version.py:11-19](), [CITATION.cff:47]()

### Compatible Pydantic-Core Version

The `_COMPATIBLE_PYDANTIC_CORE_VERSION` constant defines the exact `pydantic-core` version required:

```python
_COMPATIBLE_PYDANTIC_CORE_VERSION = '2.49.0'
```

This constant must be kept in sync with the dependency constraint in `pyproject.toml`. A comment in [pydantic/version.py:21]() and [pyproject.toml:48]() emphasizes this synchronization requirement.

Sources: [pydantic/version.py:21-22](), [pyproject.toml:48-50]()

## Version Compatibility System

Pydantic performs a runtime check to ensure the loaded `pydantic-core` binary matches the expected version defined in the Python source.

**Version Verification Flow**

```mermaid
graph TB
    subgraph "Initialization Phase"
        Import["pydantic import"]
        EnsureCheck["_ensure_pydantic_core_version()"]
        CheckFunc["check_pydantic_core_version()"]
    end

    subgraph "Validation Logic"
        GetInstalledVersion["__pydantic_core_version__ from pydantic_core"]
        GetRequiredVersion["_COMPATIBLE_PYDANTIC_CORE_VERSION from version.py"]
        CompareVersions{"Versions match?"}
    end

    subgraph "Exception Handling"
        CheckEditable{"Is editable install?"}
        DistMetadata["importlib.metadata.distribution('pydantic')"]
        Success["Pydantic loads successfully"]
        RaiseError["Raise SystemError"]
    end
    
    Import --> EnsureCheck
    EnsureCheck --> CheckFunc
    CheckFunc --> GetInstalledVersion
    CheckFunc --> GetRequiredVersion
    GetInstalledVersion & GetRequiredVersion --> CompareVersions
    
    CompareVersions -->|"Yes"| Success
    CompareVersions -->|"No"| CheckEditable
    
    CheckEditable -->|"Python 3.13+"| DistMetadata
    CheckEditable -->|"Python < 3.13"| RaiseError
    
    DistMetadata -->|"dist.origin.dir_info.editable == True"| Success
    DistMetadata -->|"Not editable"| RaiseError
```

Sources: [pydantic/version.py:77-99]()

### Runtime Version Checking

The `check_pydantic_core_version()` function performs a simple equality check:

```python
def check_pydantic_core_version() -> bool:
    """Check that the installed `pydantic-core` dependency is compatible."""
    return __pydantic_core_version__ == _COMPATIBLE_PYDANTIC_CORE_VERSION
```

This is called by `_ensure_pydantic_core_version()` during module initialization. If the versions do not match, a `SystemError` is raised to prevent subtle validation bugs caused by schema/engine drift [pydantic/version.py:94-98]().

### Development and Editable Installs

The version check is relaxed for development environments to allow contributors to work on the Python and Rust code simultaneously without constant version bumping. 

For Python 3.13+, the system uses `importlib.metadata.distribution('pydantic').origin.dir_info.editable` to detect if Pydantic was installed in editable mode [pydantic/version.py:86-91](). If detected as an editable install, the `SystemError` is suppressed.

Sources: [pydantic/version.py:77-99]()

## Version Information Utilities

### version_short() and version_info()

Pydantic provides utilities to retrieve version strings for logging and debugging.

| Function | Output Example | Implementation |
|----------|----------------|----------------|
| `version_short()` | `2.14` | Returns `major.minor` from `VERSION` [pydantic/version.py:25-30]() |
| `version_info()` | (Multi-line string) | Collects Pydantic, Core, Python, Platform, and Related Package versions [pydantic/version.py:33-74]() |

The `version_info()` utility is particularly useful for issue reporting. It gathers data from `importlib.metadata` for related packages such as `email-validator`, `fastapi`, and `mypy` [pydantic/version.py:44-59]().

### Mypy Version Parsing

The `parse_mypy_version()` utility converts Mypy version strings (including development suffixes like `1.11.0+dev...`) into a comparable 3-tuple of integers [pydantic/version.py:101-113]().

Sources: [pydantic/version.py:25-113]()

## Dependency Specification

### Build System and Workspace

Pydantic uses `hatchling` as the build backend [pyproject.toml:1-3](). The project uses a `uv` workspace to manage the monorepo structure.

**Workspace Architecture**

```mermaid
graph TD
    subgraph "uv Workspace"
        Root["pydantic/ (Root)"]
        CoreMember["pydantic-core/ (Member)"]
    end

    subgraph "Dependency Resolution"
        Pyproject["pyproject.toml"]
        UvLock["uv.lock"]
        CoreSource["pydantic-core source"]
    end

    Root --> Pyproject
    Pyproject -->|"tool.uv.workspace.members"| CoreMember
    Pyproject -->|"tool.uv.sources.pydantic-core"| CoreMember
    UvLock -->|"Locks workspace state"| Root
```

The `pyproject.toml` specifies `pydantic-core` as a workspace member and source [pyproject.toml:208-215](). The `uv.lock` file then records the resolved dependencies for the entire workspace [uv.lock:11-15]().

Sources: [pyproject.toml:1-3](), [pyproject.toml:208-215](), [uv.lock:11-15]()

### Core and Optional Dependencies

Dependencies are categorized into core requirements and optional extras.

**Core Dependencies ([pyproject.toml:46-52]()):**
- `typing-extensions>=4.16.0`: Backports for typing features.
- `annotated-types>=0.6.0`: Support for `Annotated` metadata.
- `pydantic-core==2.49.0`: The Rust validation engine (pinned exactly).
- `typing-inspection>=0.4.4`: Utilities for runtime type analysis.

**Optional Extras ([pyproject.toml:55-60]()):**
- `email`: `email-validator>=2.0.0` for `EmailStr` support.
- `timezone`: `tzdata` on Windows systems for time zone data sources.

### Dependency Groups

The project uses `dependency-groups` to organize tools for different development stages [pyproject.toml:69-150]():
- `dev`: Base testing tools (`pytest`, `coverage`, `faker`).
- `docs`: Documentation stack (`mkdocs`, `mike`, `pydantic-docs`).
- `linting`: Quality tools (`ruff`, `pyright`).
- `typechecking`: Static analysis (`mypy`, `pyright`).
- `all`: A meta-group including all the above for a full environment.

Sources: [pyproject.toml:46-150]()

## Release and Update Workflow

Updating the project version or core dependency follows a strict sequence to maintain the runtime compatibility checks.

**Version Update Lifecycle**

```mermaid
graph LR
    Step1["Update VERSION in version.py"]
    Step2["Update _COMPATIBLE_PYDANTIC_CORE_VERSION"]
    Step3["Update dependencies in pyproject.toml"]
    Step4["Run 'uv lock -P pydantic'"]
    Step5["Update HISTORY.md"]

    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
```

The release process is semi-automated via scripts in `release/prepare.py` and `release/push.py` [release/README.md:10-27]().
1. `prepare.py` updates `version.py`, runs `uv lock`, and generates `HISTORY.md` entries [release/README.md:12-14]().
2. `push.py` creates the PR and draft GitHub release [release/README.md:22-25]().

Sources: [release/README.md:1-49](), [pydantic/version.py:11-22](), [pyproject.toml:48-52]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug-v1.yml](.github/ISSUE_TEMPLATE/bug-v1.yml)
- [.github/ISSUE_TEMPLATE/bug-v2.yml](.github/ISSUE_TEMPLATE/bug-v2.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CITATION.cff](CITATION.cff)
- [HISTORY.md](HISTORY.md)
- [LICENSE](LICENSE)
- [pydantic-core/Cargo.lock](pydantic-core/Cargo.lock)
- [pydantic-core/Cargo.toml](pydantic-core/Cargo.toml)
- [pydantic-core/src/validators/uuid.rs](pydantic-core/src/validators/uuid.rs)
- [pydantic-core/tests/validators/test_uuid.py](pydantic-core/tests/validators/test_uuid.py)
- [pydantic/version.py](pydantic/version.py)

</details>



This page documents the automated and semi-automated processes for creating and publishing new versions of Pydantic. This includes version bumping, changelog generation, and the publishing workflow following the merge of `pydantic-core` into the Pydantic monorepo (v2.13.0).

## Overview

The Pydantic release process is managed via specialized scripts in the `release/` directory and GitHub Actions. As of version 2.13.0, the process also accounts for the `pydantic-core` monorepo structure where both projects reside in the same repository but may require coordinated versioning.

The process consists of three main phases:
1.  **Preparation**: Version bumping and `HISTORY.md` generation.
2.  **Review and Merge**: Pull request creation and manual curation.
3.  **Publication**: Automated building and publishing to PyPI via Trusted Publishing.

## Release Workflow

The following diagram illustrates the flow from a developer initiating a release to the final PyPI publication and announcement.

### Natural Language to Code Entity Mapping: Release Flow
```mermaid
graph TB
    Start["Developer initiates release"]
    Prepare["run release/prepare.py"]
    UpdateVersion["Update pydantic/version.py:VERSION"]
    UpdateLock["Run uv lock -P pydantic"]
    FetchNotes["Fetch release notes from GitHub API"]
    UpdateHistory["Update HISTORY.md"]
    UpdateCitation["Update CITATION.cff"]
    
    Curate["Manually curate HISTORY.md"]
    
    Push["run release/push.py"]
    CreateBranch["Create release/v{VERSION} branch"]
    Commit["Commit changes"]
    CreatePR["Create GitHub PR"]
    CreateTag["Create git tag v{VERSION}"]
    CreateDraft["Create draft GitHub release"]
    
    Review["Review and merge PR"]
    
    Publish["Publish GitHub release"]
    CITrigger["CI Workflow (ci.yml) detects tag push"]
    CheckVersion["check-python-version action"]
    Build["python -m build"]
    PyPI["Publish to PyPI via Trusted Publishing"]
    Tweet["Send release tweet (send-tweet job)"]
    
    Start --> Prepare
    Prepare --> UpdateVersion
    UpdateVersion --> UpdateLock
    UpdateLock --> FetchNotes
    FetchNotes --> UpdateHistory
    UpdateHistory --> UpdateCitation
    
    UpdateCitation --> Curate
    
    Curate --> Push
    Push --> CreateBranch
    CreateBranch --> Commit
    Commit --> CreatePR
    CreatePR --> CreateTag
    CreateTag --> CreateDraft
    
    CreateDraft --> Review
    
    Review --> Publish
    Publish --> CITrigger
    CITrigger --> CheckVersion
    CheckVersion --> Build
    Build --> PyPI
    PyPI --> Tweet
```
Sources: [release/README.md:1-27](), [pydantic/version.py:11-12](), [pyproject.toml:141-142]()

## Version Management

### Version Storage and Format
The canonical version is stored in `pydantic/version.py`. This file serves as the single source of truth for the package version, which is then dynamically read by the build system.

*   **Pydantic Version**: Defined as `VERSION` [pydantic/version.py:11]().
*   **Core Compatibility**: The required version of `pydantic-core` is defined in `_COMPATIBLE_PYDANTIC_CORE_VERSION` [pydantic/version.py:22]().
*   **Validation**: The `check_pydantic_core_version` function ensures that the installed `pydantic-core` matches the required version [pydantic/version.py:77-79]().

### Monorepo Integration (v2.13.0+)
With the merge of `pydantic-core` into the main repository, the `uv.lock` file now manages both as workspace members [pydantic-core/Cargo.lock:1-3](). The `pyproject.toml` defines `pydantic-core` as a workspace dependency [pydantic-core/Cargo.toml:1-25]().

Sources: [pydantic/version.py:11-79](), [pydantic-core/Cargo.lock:1-3](), [pydantic-core/Cargo.toml:1-25]()

## Release Scripts

### prepare.py: Preparation and Changelog
The `prepare.py` script automates the initial steps of a release.

| Step | Implementation |
| :--- | :--- |
| **Version Update** | Updates `VERSION` in `pydantic/version.py` and syncs `uv.lock`. |
| **Note Generation** | Fetches PR titles and authors from the GitHub API to populate `HISTORY.md`. |
| **History Update** | Prepends a new version section to `HISTORY.md` with the current date. |
| **Citation Update** | Updates `version` and `date-released` in `CITATION.cff`. |

**Usage:**
```bash
uv run release/prepare.py 2.13.0
```
This script will update the version string and generate a draft of the changelog entries based on merged PRs [release/README.md:12-15]().

### push.py: Pull Request and Draft Release
Once `HISTORY.md` is curated, `push.py` handles the Git and GitHub API interactions.

| Step | Implementation |
| :--- | :--- |
| **Branching** | Creates a new branch named `release/v{VERSION}`. |
| **Committing** | Commits all changes (version, lockfile, history, citation). |
| **PR Creation** | Opens a PR to `main` and applies release labels. |
| **Draft Release** | Creates a draft release on GitHub containing the curated notes. |

Sources: [release/README.md:22-25](), [CITATION.cff:47-48]()

## HISTORY.md and Changelog Generation

The `HISTORY.md` file is the source for the "Changelog" section of the PyPI readme and the documentation site.

*   **Structure**: Versions are listed in descending order with the format `## v{version} ({date})` [HISTORY.md:5]().
*   **Curation Requirements**: Maintainers must manually mark breaking changes with `**Breaking Change:**` and deduplicate `pydantic-core` update entries [release/README.md:16-21]().
*   **PyPI Integration**: `hatch-fancy-pypi-readme` uses fragments from `HISTORY.md` (up to the `<!-- package description limit -->` comment) to build the PyPI description [pyproject.toml:158-166]().

Sources: [HISTORY.md:1-41](), [pyproject.toml:158-172](), [release/README.md:16-21]()

## PyPI Publishing via Trusted Publishing

Pydantic uses GitHub's **Trusted Publishing** (OIDC) to securely publish to PyPI without long-lived API tokens.

### Build and Publish Flow
```mermaid
graph LR
    subgraph "GitHub Actions (ci.yml)"
        Check["check-python-version"]
        Build["python -m build"]
        Publish["pypa/gh-action-pypi-publish"]
    end
    
    subgraph "PyPI"
        OIDC["OIDC Trust Verification"]
        Package["Package Hosted"]
    end

    Check --> Build
    Build --> Publish
    Publish -- "Identity Token" --> OIDC
    OIDC -- "Authorized" --> Package
```

*   **Build System**: Hatchling is used as the build backend [pyproject.toml:1-3]().
*   **SDIST Inclusion**: The source distribution includes `README.md`, `HISTORY.md`, `Makefile`, the `pydantic` package, and `tests` [pyproject.toml:147-156]().
*   **Trusted Publishing**: Enabled via the `id-token: write` permission in the release job (typically defined in `.github/workflows/ci.yml`).

Sources: [pyproject.toml:1-3](), [pyproject.toml:147-156](), [release/README.md:27]()

## Issue and Pull Request Templates

Pydantic utilizes GitHub issue and pull request templates to streamline contributions and ensure necessary information is provided.

### Pull Request Template
The `.github/PULL_REQUEST_TEMPLATE.md` [.github/PULL_REQUEST_TEMPLATE.md:1-18]() template guides contributors to provide:
*   A summary of changes.
*   Related issue numbers (using "fix #123" format for automatic closing).
*   A checklist for unit tests, CI pass, documentation updates, and readiness for review.

### Issue Templates
Pydantic provides distinct templates for different types of issues:
*   **Feature Request**: `.github/ISSUE_TEMPLATE/feature_request.yml` [.github/ISSUE_TEMPLATE/feature_request.yml:1-55]() for suggesting new features for Pydantic V2. It includes initial checks, a detailed description section, and a list of affected components.
*   **Bug Report (V1)**: `.github/ISSUE_TEMPLATE/bug-v1.yml` [.github/ISSUE_TEMPLATE/bug-v1.yml:1-91]() for reporting bugs in Pydantic V1.X. It requires initial checks, a description, example code, and version information (Python, Pydantic, OS).
*   **Bug Report (V2)**: `.github/ISSUE_TEMPLATE/bug-v2.yml` [.github/ISSUE_TEMPLATE/bug-v2.yml:1-60]() for reporting bugs in Pydantic V2. Similar to the V1 bug report, it includes initial checks, description, example code, and version information.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-18](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-55](), [.github/ISSUE_TEMPLATE/bug-v1.yml:1-91](), [.github/ISSUE_TEMPLATE/bug-v2.yml:1-60]()

## Integration and Third-Party Testing

Before a release is finalized, integration tests ensure compatibility with the broader ecosystem.

*   **Daily Integration**: Cron jobs run tests against `pydantic-settings` and `pydantic-extra-types` [.github/workflows/integration.yml:1-46]().
*   **Third-Party Regressions**: The `third-party.yml` workflow runs tests for major consumers like FastAPI, SQLModel, and Beanie [.github/workflows/third-party.yml:1-171]().
*   **Dependency Checks**: Validates Pydantic against the first and last supported versions of its dependencies [.github/workflows/dependencies-check.yml:1-64]().

Sources: [.github/workflows/integration.yml:1-46](), [.github/workflows/third-party.yml:1-13](), [.github/workflows/dependencies-check.yml:1-64]()

---

# Page: Migration and Compatibility

# Migration and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/models.md](docs/concepts/models.md)
- [docs/concepts/performance.md](docs/concepts/performance.md)
- [docs/concepts/pydantic_settings.md](docs/concepts/pydantic_settings.md)
- [docs/concepts/validators.md](docs/concepts/validators.md)
- [docs/errors/troubleshooting.md](docs/errors/troubleshooting.md)
- [docs/integrations/logfire.md](docs/integrations/logfire.md)
- [docs/migration.md](docs/migration.md)

</details>



This document covers the migration process from Pydantic V1 to V2, key breaking changes, and backward compatibility mechanisms. It provides guidance on upgrading existing codebases and using compatibility layers when needed.

For information about version management and dependencies, see [Versioning and Dependencies](#7.4). For details on configuring Pydantic behavior, see [Model Configuration](#2.3).

## Migration Overview

Pydantic V2 represents a major rewrite with significant API changes and performance improvements. The migration process involves updating method names, configuration patterns, and validation behavior to align with V2's design.

### Migration Process Flow

```mermaid
flowchart TB
    V1["Pydantic V1 Codebase"]
    BP["bump-pydantic Tool"]
    Manual["Manual Changes"]
    V1NS["pydantic.v1 Namespace"]
    V2["Pydantic V2 Codebase"]
    
    V1 --> BP
    BP --> Manual
    Manual --> V2
    
    V1 -.->|"Temporary Bridge"| V1NS
    V1NS -.-> V2
    
    BP -.->|"Automated Transformations"| CodeChanges["- Method renames\n- Config migration\n- Import updates"]
    Manual -.->|"Required Review"| ManualChanges["- Validator signatures\n- Error handling\n- Type changes"]
```

Sources: [docs/migration.md:1-127]()

### Installation and Tool Support

**Install Pydantic V2:**
```bash
pip install -U pydantic
```

**Install migration tool:**
```bash
pip install bump-pydantic
```

**Use migration tool:**
```bash
cd /path/to/repo_folder
bump-pydantic my_package
```

The `bump-pydantic` tool automates common transformations but requires manual review for complex changes [docs/migration.md:25-47]().

Sources: [docs/migration.md:10-47]()

## Backward Compatibility Layer

Pydantic V2 includes a `pydantic.v1` namespace that provides access to Pydantic V1 APIs, enabling gradual migration.

### V1 Namespace Architecture

```mermaid
graph TB
    subgraph "Pydantic V2 Package"
        V2API["V2 API<br/>pydantic.BaseModel<br/>pydantic.Field"]
        V1NS["V1 Namespace<br/>pydantic.v1"]
        
        subgraph "V1 Compatibility Layer"
            V1BM["pydantic.v1.BaseModel"]
            V1Utils["pydantic.v1.utils"]
            V1Fields["pydantic.v1.fields.ModelField"]
            V1Settings["pydantic.v1.env_settings"]
        end
    end
    
    UserV2["V2 User Code"] --> V2API
    UserV1["V1 User Code"] --> V1NS
    V1NS --> V1BM
    V1NS --> V1Utils
    V1NS --> V1Fields
    V1NS --> V1Settings
```

Sources: [docs/migration.md:49-124]()

### Using the V1 Namespace

The `pydantic.v1` namespace is available in Pydantic V1 versions >= 1.10.17 and all Pydantic V2 versions [docs/migration.md:78-81]().

**Import pattern (V2 or V1 >= 1.10.17):**
```python
from pydantic.v1 import BaseModel
from pydantic.v1.utils import lenient_isinstance
```

**Import pattern (compatible with all versions):**
```python
try:
    from pydantic.v1.fields import ModelField
except ImportError:
    from pydantic.fields import ModelField
```

**Important notes:**
- In V1 >= 1.10.17, `pydantic.v1.fields is not pydantic.fields` (different module objects) [docs/migration.md:118-123]().
- However, `pydantic.v1.fields.ModelField is pydantic.fields.ModelField` (same class) [docs/migration.md:121-122]().

Sources: [docs/migration.md:78-124]()

## Key Breaking Changes

### BaseModel Method Renames

All non-deprecated `BaseModel` methods now follow the `model_.*` or `__.*pydantic.*__` naming pattern [docs/migration.md:131-132]().

| Pydantic V1 | Pydantic V2 | Purpose |
|-------------|-------------|---------|
| `__fields__` | `model_fields` | Field definitions mapping [docs/migration.md:137]() |
| `__private_attributes__` | `__pydantic_private__` | Private attributes storage [docs/migration.md:138]() |
| `__validators__` | `__pydantic_validator__` | Validator functions [docs/migration.md:139]() |
| `construct()` | `model_construct()` | Create without validation [docs/migration.md:140]() |
| `copy()` | `model_copy()` | Copy model instance [docs/migration.md:141]() |
| `dict()` | `model_dump()` | Export to dictionary [docs/migration.md:142]() |
| `json_schema()` | `model_json_schema()` | Generate JSON schema [docs/migration.md:143]() |
| `json()` | `model_dump_json()` | Export to JSON string [docs/migration.md:144]() |
| `parse_obj()` | `model_validate()` | Validate Python object [docs/migration.md:145]() |
| `parse_raw()` | Deprecated | Use `model_validate_json()` [docs/migration.md:149]() |
| `parse_file()` | Deprecated | Load data manually, then validate [docs/migration.md:149]() |
| `from_orm()` | Use `model_validate()` | Set `from_attributes=True` in config [docs/migration.md:150-151]() |
| `update_forward_refs()` | `model_rebuild()` | Rebuild forward references [docs/migration.md:146]() |

Sources: [docs/migration.md:129-147]()

### Configuration Changes

Configuration moved from a nested `Config` class to the `model_config` attribute using `ConfigDict` [docs/concepts/models.md:71-72]().

**V2 Pattern:**
```python
from pydantic import ConfigDict, BaseModel

class Model(BaseModel):
    model_config = ConfigDict(extra='allow', frozen=True)
```

#### Removed and Renamed Config Options

Many configuration options were removed or renamed for clarity. For example, `allow_mutation` was replaced by `frozen` [docs/migration.md:323](). Options like `orm_mode` were renamed to `from_attributes` [docs/migration.md:354]().

Sources: [docs/migration.md:319-357](), [docs/concepts/models.md:71-75]()

### Validator Changes

#### Decorator Migration

V1 `@validator` and `@root_validator` are deprecated in favor of `@field_validator` and `@model_validator` [docs/migration.md:358-360]().

```mermaid
graph LR
    subgraph "V1 Validators"
        V1V["@validator"]
        V1RV["@root_validator"]
    end
    
    subgraph "V2 Validators"
        V2FV["@field_validator"]
        V2MV["@model_validator"]
    end
    
    V1V -->|"Deprecated<br/>Use instead"| V2FV
    V1RV -->|"Deprecated<br/>Use instead"| V2MV
    
    V2FV --> Modes["Modes:<br/>- before<br/>- after<br/>- wrap<br/>- plain"]
```

Sources: [docs/migration.md:358-404](), [docs/concepts/validators.md:31-44]()

### Field Changes

V2 discourages the use of `f: str = Field(...)` for required fields in favor of the `Annotated` pattern [docs/concepts/fields.md:31-48](). Constraints like `regex` have been renamed to `pattern` [docs/api/standard_library_types.md:76]().

Sources: [docs/concepts/fields.md:31-64](), [docs/api/standard_library_types.md:74-84]()

## Type System Changes

### RootModel Replaces `__root__`

V2 introduces `RootModel` to replace the `__root__` field pattern for custom root types [docs/migration.md:163-166]().

```mermaid
graph TB
    subgraph "V1 Custom Root"
        V1Root["class Model(BaseModel):<br/>    __root__: list[int]"]
    end
    
    subgraph "V2 RootModel"
        V2Root["class Model(RootModel[list[int]]):<br/>    pass"]
        V2Access["Access via .root"]
    end
    
    V1Root -->|"Migrates to"| V2Root
    V2Root --> V2Access
```

Sources: [docs/migration.md:163-166](), [docs/concepts/serialization.md:179]()

### Generic Models

Generic models no longer require the `GenericModel` base class; they can inherit directly from `BaseModel` [docs/migration.md:255-260]().

Sources: [docs/migration.md:255-274]()

### Union Validation (Smart Mode)

Pydantic V2 defaults to `union_mode='smart'`, which attempts to find the "best" match rather than just the first successful match [docs/concepts/unions.md:83-88]().

Sources: [docs/concepts/unions.md:1-15](), [docs/concepts/unions.md:83-140]()

## TypeAdapter Introduction

`TypeAdapter` is a new core class in V2 used to validate and serialize arbitrary types that are not `BaseModel` subclasses [docs/concepts/json_schema.md:161-164](). It replaces V1 functions like `parse_obj_as` and `schema_of` [docs/migration.md:736-745]().

```mermaid
graph LR
    V1["V1 Functions"]
    V2["V2 TypeAdapter"]
    
    V1 --> POA["parse_obj_as()"]
    V1 --> SO["schema_of()"]
    
    POA -->|"Replaced by"| V2
    SO -->|"Replaced by"| V2
    
    V2 --> Methods["Methods:<br/>- validate_python()<br/>- validate_json()<br/>- json_schema()<br/>- dump_python()<br/>- dump_json()"]
```

Sources: [docs/migration.md:736-769](), [docs/concepts/json_schema.md:161-174](), [docs/concepts/performance.md:18-46]()

## Internal Redirects and Backports

The `pydantic._migration` module contains mapping logic for symbols that were moved, renamed, or removed in V2 [pydantic/_migration.py:9-183]().

- **MOVED_IN_V2**: Maps old paths to new V2 paths (e.g., `pydantic.utils:to_camel` to `pydantic.alias_generators:to_camel`) [pydantic/_migration.py:9-17]().
- **REDIRECT_TO_V1**: Redirects legacy utility imports to the `pydantic.v1` namespace [pydantic/_migration.py:34-49]().
- **REMOVED_IN_V2**: A comprehensive list of symbols that no longer exist in V2 [pydantic/_migration.py:52-183]().

Sources: [pydantic/_migration.py:1-183]()

## Child Pages

For more detailed information, please refer to the following sub-pages:

- [V1 to V2 Migration](#8.1) — Detailed migration guide, breaking changes, and `bump-pydantic` usage.
- [Backported Modules](#8.2) — Technical details on `pydantic.v1`, backported stubs, and the `getattr_migration` mechanism.

---

# Page: V1 to V2 Migration

# V1 to V2 Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/models.md](docs/concepts/models.md)
- [docs/concepts/performance.md](docs/concepts/performance.md)
- [docs/concepts/pydantic_settings.md](docs/concepts/pydantic_settings.md)
- [docs/concepts/validators.md](docs/concepts/validators.md)
- [docs/errors/troubleshooting.md](docs/errors/troubleshooting.md)
- [docs/integrations/logfire.md](docs/integrations/logfire.md)
- [docs/migration.md](docs/migration.md)
- [pydantic/v1/__init__.py](pydantic/v1/__init__.py)
- [pydantic/v1/_hypothesis_plugin.py](pydantic/v1/_hypothesis_plugin.py)
- [pydantic/v1/annotated_types.py](pydantic/v1/annotated_types.py)
- [pydantic/v1/class_validators.py](pydantic/v1/class_validators.py)
- [pydantic/v1/color.py](pydantic/v1/color.py)
- [pydantic/v1/config.py](pydantic/v1/config.py)
- [pydantic/v1/dataclasses.py](pydantic/v1/dataclasses.py)
- [pydantic/v1/datetime_parse.py](pydantic/v1/datetime_parse.py)
- [pydantic/v1/decorator.py](pydantic/v1/decorator.py)
- [pydantic/v1/env_settings.py](pydantic/v1/env_settings.py)
- [pydantic/v1/error_wrappers.py](pydantic/v1/error_wrappers.py)
- [pydantic/v1/fields.py](pydantic/v1/fields.py)
- [pydantic/v1/generics.py](pydantic/v1/generics.py)
- [pydantic/v1/main.py](pydantic/v1/main.py)
- [pydantic/v1/mypy.py](pydantic/v1/mypy.py)
- [pydantic/v1/networks.py](pydantic/v1/networks.py)
- [pydantic/v1/schema.py](pydantic/v1/schema.py)
- [pydantic/v1/tools.py](pydantic/v1/tools.py)
- [pydantic/v1/types.py](pydantic/v1/types.py)
- [pydantic/v1/typing.py](pydantic/v1/typing.py)
- [pydantic/v1/utils.py](pydantic/v1/utils.py)
- [pydantic/v1/validators.py](pydantic/v1/validators.py)
- [pydantic/v1/version.py](pydantic/v1/version.py)
- [tests/test_v1.py](tests/test_v1.py)
- [update_v1.sh](update_v1.sh)

</details>



## Purpose and Scope

Pydantic V2 introduces significant architectural changes, moving the core validation logic to a Rust-based engine (`pydantic-core`). This document details the migration path from V1 to V2, including the automated `bump-pydantic` tool, the `pydantic.v1` compatibility layer, and the internal `getattr_migration` mechanism that handles legacy import paths.

For technical details on the new model system, see [BaseModel](2.1). For field definition changes, see [Field System](2.2).

---

## Migration Architecture Overview

The migration system is designed to allow both "big bang" migrations using automated tools and gradual transitions using a full V1 namespace.

```mermaid
graph TB
    subgraph "User_Space"
        V1Code["V1 Codebase"]
        V2Code["V2 Codebase"]
    end
    
    subgraph "Pydantic_V2_Package"
        V2API["pydantic.* (V2 Native)"]
        V1Namespace["pydantic.v1.* (V1 Compatibility)"]
        MigrationMod["pydantic._migration"]
        Deprecated["pydantic.deprecated.*"]
    end
    
    subgraph "Tools"
        BumpPydantic["bump-pydantic tool"]
        Warnings["PydanticDeprecatedSince20"]
    end
    
    V1Code -->|"import from"| V1Namespace
    V1Code -->|"transformed by"| BumpPydantic
    BumpPydantic -->|"outputs"| V2Code
    V2Code -->|"import from"| V2API
    
    V2API -->|"trigger"| MigrationMod
    MigrationMod -->|"warn & redirect"| Deprecated
    MigrationMod -->|"warn & redirect"| V1Namespace
```

**Migration Data Flow**

Sources: [docs/migration.md:5-34]()

---

## The V1 Compatibility Layer

Pydantic V2 includes a complete copy of the V1 code under the `pydantic.v1` namespace. This is not a shim; it is the actual V1 code (specifically V1.10) bundled with the V2 package.

### Installation
To continue using Pydantic V1 features, you can install it explicitly:
```bash
pip install "pydantic==1.*"
```
Alternatively, the Pydantic V2 package provides access to the Pydantic V1 API by importing through `pydantic.v1`.

### Usage
Users can unpin `pydantic<2` and use `pydantic>=1.10.17` or `pydantic>=2.0` by simply updating their import statements.

| Import Type | V1 Syntax | V2 Compatibility Syntax |
| :--- | :--- | :--- |
| **Model** | `from pydantic import BaseModel` | `from pydantic.v1 import BaseModel` |
| **Fields** | `from pydantic import Field` | `from pydantic.v1 import Field` |
| **Utils** | `from pydantic.utils import lenient_isinstance` | `from pydantic.v1.utils import lenient_isinstance` |

For example, to import `BaseModel` from V1:
```python {test="skip" lint="skip" upgrade="skip"}
from pydantic.v1 import BaseModel
```
Or to import a removed function like `lenient_isinstance`:
```python {test="skip" lint="skip" upgrade="skip"}
from pydantic.v1.utils import lenient_isinstance
```

For environments where the Pydantic version is unknown, a `try-except` block can be used:
```python {test="skip" lint="skip" upgrade="skip"}
try:
    from pydantic.v1.fields import ModelField
except ImportError:
    from pydantic.fields import ModelField
```

It's important to note that when importing modules using `pydantic>=1.10.17,<2` with the `.v1` namespace, these modules will not be the *same* module as the same import without the `.v1` namespace, but the symbols imported *will* be. For example, `pydantic.v1.fields is not pydantic.fields` but `pydantic.v1.fields.ModelField is pydantic.fields.ModelField`. [docs/migration.md:118-123]()

Sources: [docs/migration.md:50-123](), [pydantic/v1/fields.py:57]()

---

## Automated Migration: bump-pydantic

The `bump-pydantic` tool is a separate package designed to automate the heavy lifting of code transformation. It can be installed via pip:
```bash
pip install bump-pydantic
```
To use it, navigate to your project's root directory and run `bump-pydantic` on your package:
```bash
cd /path/to/repo_folder
bump-pydantic my_package
```

### Key Transformations
The tool applies `LibCST` transformations to handle the following renames and structural changes:

| V1 Entity | V2 Entity | Change Type |
| :--- | :--- | :--- |
| `__fields__` | `model_fields` | Attribute Rename |
| `__private_attributes__` | `__pydantic_private__` | Attribute Rename |
| `__validators__` | `__pydantic_validator__` | Attribute Rename |
| `construct()` | `model_construct()` | Method Rename |
| `copy()` | `model_copy()` | Method Rename |
| `dict()` | `model_dump()` | Method Rename |
| `json_schema()` | `model_json_schema()` | Method Rename |
| `json()` | `model_dump_json()` | Method Rename |
| `parse_obj()` | `model_validate()` | Method Rename |
| `update_forward_refs()` | `model_rebuild()` | Method Rename |
| `class Config:` | `model_config = ConfigDict(...)` | Structural Change |
| `@validator` | `@field_validator` | Decorator Change |
| `@root_validator` | `@model_validator` | Decorator Change |
| `from_orm` | `model_validate` with `from_attributes=True` | Method Replacement |
| `parse_raw`, `parse_file` | `model_validate_json` or manual loading | Method Deprecation |
| `__root__` field | `RootModel` | Type Replacement |

Sources: [docs/migration.md:25-47](), [docs/migration.md:131-165]()

---

## The `getattr_migration` Mechanism

To prevent immediate breakage when users import legacy paths from the main `pydantic` namespace, V2 implements a dynamic `__getattr__` redirector in `pydantic._migration`. This mechanism is primarily used by the `pydantic` package's `__init__.py` to handle imports from modules that have been moved, renamed, or deprecated.

### Logic Flow
When an attribute is missing from a module (e.g., `pydantic.utils`), the `getattr_migration` function is called to check if the item moved, was renamed, or was deprecated.

```mermaid
graph TD
    A[Module.__getattr__(name)] --> B{Is 'name' in MOVED_IN_V2?};
    B -- Yes --> C[Return new V2 entity];
    B -- No --> D{Is 'name' in DEPRECATED_MOVED_IN_V2?};
    D -- Yes --> E[Emit PydanticDeprecatedSince20 Warning];
    E --> F[Return entity from pydantic.deprecated];
    D -- No --> G{Is 'name' in REDIRECT_TO_V1?};
    G -- Yes --> H[Return entity from pydantic.v1];
    G -- No --> I{Is 'name' in REMOVED_IN_V2?};
    I -- Yes --> J[Raise AttributeError with migration hint];
    I -- No --> K[Raise original AttributeError];

    subgraph pydantic._migration
        MOVED_IN_V2["MOVED_IN_V2 (dict)"]
        DEPRECATED_MOVED_IN_V2["DEPRECATED_MOVED_IN_V2 (dict)"]
        REDIRECT_TO_V1["REDIRECT_TO_V1 (dict)"]
        REMOVED_IN_V2["REMOVED_IN_V2 (set)"]
    end
```

**getattr_migration Logic**

### Mapping Categories
The `pydantic._migration` module defines several dictionaries and sets to manage these redirects:

1.  **`MOVED_IN_V2`**: Maps legacy paths to new V2 locations. For example, `pydantic.utils.to_camel` is redirected to `pydantic.alias_generators.to_camel`. [pydantic/_migration.py:9-17]()
2.  **`DEPRECATED_MOVED_IN_V2`**: Maps items to the `pydantic.deprecated` subpackage, emitting a `PydanticDeprecatedSince20` warning. An example is `pydantic.tools.parse_obj_as`. [pydantic/_migration.py:19-32]()
3.  **`REDIRECT_TO_V1`**: Maps items that have no direct V2 equivalent to the `pydantic.v1` namespace. For instance, `pydantic.utils.lenient_isinstance` is redirected here. [pydantic/_migration.py:34-49]()
4.  **`REMOVED_IN_V2`**: A set of names that, if imported, trigger a specific `AttributeError` with a migration hint, indicating that the feature has been removed. [pydantic/_migration.py:52-183]()

Sources: [pydantic/_migration.py:1-200]()

---

## Breaking Changes: Core Components

### BaseModel Method Mapping
The most visible change is the `model_` prefixing of all `BaseModel` methods to avoid collisions with user fields. This change ensures that Pydantic's internal methods do not clash with field names defined by users.

| Feature | V1 Method | V2 Method | Notes |
| :--- | :--- | :--- | :--- |
| **Export Dict** | `dict()` | `model_dump()` | `exclude_unset` etc. remain. [docs/concepts/models.md:111]() |
| **Export JSON** | `json()` | `model_dump_json()` | Direct Rust-based serialization. [docs/migration.md:144]() |
| **Validation** | `parse_obj()` | `model_validate()` | Works with `from_attributes`. [docs/concepts/models.md:152]() |
| **JSON Load** | `parse_raw()` | `model_validate_json()` | Skips Python `json.loads`. [docs/migration.md:148-149](), [docs/concepts/performance.md:8-13]() |
| **Schema** | `json_schema()` | `model_json_schema()` | Compliant with 2020-12. [docs/migration.md:143]() |
| **Copy** | `copy()` | `model_copy()` | [docs/migration.md:141]() |
| **Construct** | `construct()` | `model_construct()` | [docs/migration.md:140]() |
| **Rebuild** | `update_forward_refs()` | `model_rebuild()` | [docs/migration.md:146]() |

Sources: [docs/migration.md:131-147](), [docs/concepts/models.md:111](), [docs/concepts/models.md:152](), [docs/concepts/performance.md:8-13]()

### Model Configuration
In V1, model configuration was defined using a nested `class Config`. In V2, this has been replaced by a `model_config` attribute, which is an instance of `ConfigDict`.

```python
# V1 Style
class User(BaseModel):
    class Config:
        frozen = True

# V2 Style
from pydantic import BaseModel, ConfigDict

class User(BaseModel):
    model_config = ConfigDict(frozen=True)
```

Sources: [docs/concepts/models.md:64-72]()

### Required vs. Optional Fields
In V1, `Optional[str]` was implicitly treated as allowing `None` and having a default value of `None`. In V2, `Optional[str]` means the field *can* be `None`, but it is still a required field unless an explicit default value (like `None`) is provided.

| Annotation | V1 Default Behavior | V2 Default Behavior |
| :--- | :--- | :--- |
| `x: Optional[str]` | `None` (implicitly optional) | **Required** (error if missing, but `None` is a valid input) |
| `x: Optional[str] = None` | `None` (explicitly optional) | `None` (explicitly optional) |

Sources: [docs/migration.md:166-169]()

---

## Validator System Overhaul

V1's `@validator` and `@root_validator` are replaced by `@field_validator` and `@model_validator` respectively. These new decorators offer more explicit control over validation modes (e.g., `before`, `after`, `wrap`, `plain`).

### Comparison Table

| Feature | V1 | V2 |
| :--- | :--- | :--- |
| **Field Level (After)** | `@validator('f')` | `@field_validator('f', mode='after')` |
| **Field Level (Before)** | `@validator('f', pre=True)` | `@field_validator('f', mode='before')` |
| **Field Level (Wrap)** | N/A | `@field_validator('f', mode='wrap')` |
| **Field Level (Plain)** | N/A | `@field_validator('f', mode='plain')` |
| **Model (Before)** | `@root_validator(pre=True)` | `@model_validator(mode='before')` |
| **Model (After)** | `@root_validator(pre=False)` | `@model_validator(mode='after')` |
| **Model (Wrap)** | N/A | `@model_validator(mode='wrap')` |

Sources: [docs/concepts/validators.md:29-44](), [docs/concepts/validators.md:160-165]()

---

## Summary of Migration Path

1.  **Big-Bang**: Use the `bump-pydantic` tool to automatically convert your entire project. This is suitable for projects with comprehensive test suites.
2.  **Incremental**: Update your `pydantic` imports to `pydantic.v1` and then migrate module-by-module, replacing V1 constructs with their V2 equivalents.
3.  **Hybrid**: Utilize `TypeAdapter` for validating arbitrary types with V2's core engine, while keeping existing `BaseModel` classes in the `pydantic.v1` namespace.

Sources: [docs/migration.md:1-100]()

---

# Page: Backported Modules

# Backported Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic/_internal/_utils.py](pydantic/_internal/_utils.py)
- [pydantic/_migration.py](pydantic/_migration.py)
- [pydantic/class_validators.py](pydantic/class_validators.py)
- [pydantic/datetime_parse.py](pydantic/datetime_parse.py)
- [pydantic/decorator.py](pydantic/decorator.py)
- [pydantic/deprecated/class_validators.py](pydantic/deprecated/class_validators.py)
- [pydantic/deprecated/copy_internals.py](pydantic/deprecated/copy_internals.py)
- [pydantic/deprecated/decorator.py](pydantic/deprecated/decorator.py)
- [pydantic/deprecated/json.py](pydantic/deprecated/json.py)
- [pydantic/deprecated/parse.py](pydantic/deprecated/parse.py)
- [pydantic/deprecated/tools.py](pydantic/deprecated/tools.py)
- [pydantic/env_settings.py](pydantic/env_settings.py)
- [pydantic/schema.py](pydantic/schema.py)
- [pydantic/tools.py](pydantic/tools.py)
- [pydantic/typing.py](pydantic/typing.py)
- [pydantic/utils.py](pydantic/utils.py)
- [tests/test_deprecated.py](tests/test_deprecated.py)
- [tests/test_migration.py](tests/test_migration.py)
- [tests/test_tools.py](tests/test_tools.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document covers the V1 compatibility layer provided by Pydantic V2 through backported modules and deprecated subpackages. These components (`pydantic.schema`, `pydantic.utils`, `pydantic.typing`, `pydantic.env_settings`, `pydantic.datetime_parse`, and `pydantic.deprecated.*`) serve as migration shims that redirect imports from their V1 locations to appropriate V2 equivalents or provide legacy implementations while issuing deprecation warnings.

For information about broader migration strategies and API changes between V1 and V2, see [V1 to V2 Migration](8.1).

---

## Migration Architecture

Pydantic V2 reorganized its internal structure significantly compared to V1. To ease the transition, several commonly-imported V1 modules were preserved as "backported modules" that use the `getattr_migration` mechanism to provide backwards compatibility.

### Import Resolution Flow

The backported modules use a dynamic attribute resolution mechanism to intercept imports and redirect them to their new V2 locations.

```mermaid
graph TD
    UserCode["User Code<br/>import from V1 module"]
    BackportModule["Backport Module<br/>(schema.py, utils.py, etc.)"]
    GetattrMigration["getattr_migration()<br/>from _migration"]
    DeprecationWarning["DeprecationWarning<br/>issued to user"]
    NewLocation["New V2 Location<br/>(actual implementation)"]
    
    UserCode --> BackportModule
    BackportModule --> GetattrMigration
    GetattrMigration --> DeprecationWarning
    GetattrMigration --> NewLocation
    NewLocation --> UserCode
```

**Implementation Detail:**
1. User imports from a V1 module location (e.g., `from pydantic.schema import schema_of`).
2. Python invokes `__getattr__` on the module because the attribute is not explicitly defined in the file [pydantic/schema.py:5]().
3. `getattr_migration` function intercepts the attribute lookup [pydantic/schema.py:3-5]().
4. A deprecation warning is issued, and the attribute is resolved from its new V2 location.

**Sources:** [pydantic/schema.py:1-5](), [pydantic/utils.py:1-5](), [pydantic/typing.py:1-5](), [pydantic/env_settings.py:1-5]()

---

## Backported Module List

All backported modules follow the same pattern: they import `getattr_migration` and assign it as their module-level `__getattr__` function.

| V1 Module | Status | Role in V2 |
|-----------|--------|------------|
| `pydantic.schema` | Backported | Redirects to `pydantic.json_schema` or `TypeAdapter` logic [pydantic/schema.py:1-5]() |
| `pydantic.utils` | Backported | Redirects to `pydantic._internal._utils` or `pydantic.alias_generators` [pydantic/utils.py:1-5]() |
| `pydantic.typing` | Backported | Redirects to `pydantic._internal._typing_extra` [pydantic/typing.py:1-5]() |
| `pydantic.env_settings` | Backported | Redirects to `pydantic-settings` package (external) [pydantic/env_settings.py:1-5]() |
| `pydantic.datetime_parse` | Backported | Redirects to `pydantic_core` datetime parsing logic [pydantic/datetime_parse.py:1-5]() |

### Implementation Pattern

Each backported module uses an identical implementation pattern:

```mermaid
graph LR
    subgraph "BackportModule_pydantic.utils"
        Import["from ._migration import<br/>getattr_migration"]
        Assignment["__getattr__ =<br/>getattr_migration(__name__)"]
    end
    
    Import --> Assignment
```

**Sources:** [pydantic/schema.py:1-5](), [pydantic/utils.py:1-5](), [pydantic/typing.py:1-5](), [pydantic/env_settings.py:1-5](), [pydantic/datetime_parse.py:1-5]()

---

## Deprecated Subpackage (`pydantic.deprecated.*`)

While backported modules redirect to new V2 locations, the `pydantic.deprecated` subpackage contains actual Python code that provides V1-compatible wrappers around V2 logic. These are explicitly marked with the `@deprecated` decorator.

### Key Deprecated Components

| Entity | Location | Purpose | V2 Replacement |
|--------|----------|---------|----------------|
| `@validator` | [pydantic/deprecated/class_validators.py:83]() | V1 field validator | `@field_validator` |
| `@root_validator` | [pydantic/deprecated/class_validators.py:160]() | V1 model-level validator | `@model_validator` |
| `validate_arguments` | [pydantic/deprecated/decorator.py:43]() | V1 function validation | `validate_call` |
| `parse_obj_as` | [pydantic/deprecated/tools.py:31]() | Arbitrary type validation | `TypeAdapter.validate_python` |
| `pydantic_encoder` | [pydantic/deprecated/json.py:87]() | Legacy JSON encoding | `pydantic_core.to_jsonable_python` |

### Legacy Validator Shim

The V1 `@validator` is implemented as a shim that converts V1 arguments (`pre`, `always`, `each_item`) into V2 `ValidatorDecoratorInfo` and wraps the function using `_decorators_v1.make_generic_v1_field_validator` [pydantic/deprecated/class_validators.py:137-154]().

**Sources:** [pydantic/deprecated/class_validators.py:1-156](), [pydantic/deprecated/decorator.py:40-62](), [pydantic/deprecated/tools.py:27-43]()

---

## V1 Compatibility Shims

### Function Validation Shim (`ValidatedFunction`)
The `validate_arguments` decorator in V2 is a thin wrapper around `ValidatedFunction` [pydantic/deprecated/decorator.py:51-62](). It dynamically creates a Pydantic model using `create_model` to validate the arguments of the decorated function [pydantic/deprecated/decorator.py:143]().

```mermaid
graph TD
    VF_Init["ValidatedFunction.__init__"]
    Inspect["inspect.signature(function)"]
    FieldMap["Map params to<br/>BaseModel fields"]
    CM["create_model(fields, ...)"]
    Call["ValidatedFunction.call(*args, **kwargs)"]
    InitModel["init_model_instance"]
    Exec["execute(m)"]

    VF_Init --> Inspect
    Inspect --> FieldMap
    FieldMap --> CM
    Call --> InitModel
    InitModel --> Exec
```

**Sources:** [pydantic/deprecated/decorator.py:76-151]()

### JSON Parsing and Tools
- **`load_str_bytes`**: Provides legacy support for loading JSON or Pickle data with specific content types [pydantic/deprecated/parse.py:27-58]().
- **`schema_of`**: A shim that internally uses `TypeAdapter(type_).json_schema()` to maintain the V1 API for generating schemas [pydantic/deprecated/tools.py:50-79]().

**Sources:** [pydantic/deprecated/parse.py:26-58](), [pydantic/deprecated/tools.py:46-79]()

---

## Utility Backports and Testing

The `pydantic.utils` backport provides access to core internal utilities that have been moved to `pydantic._internal`.

### Common Utility Mappings

| Utility | V2 Internal Location | Purpose |
|---------|----------------------|---------|
| `import_string` | `pydantic._internal._validators.import_string` | Dynamically imports a module or attribute from a string [tests/test_utils.py:25]() |
| `lenient_issubclass` | `pydantic._internal._utils.lenient_issubclass` | Subclass check that doesn't raise on non-class arguments [tests/test_utils.py:21]() |
| `to_camel` | `pydantic.alias_generators.to_camel` | Converts snake_case to camelCase [pydantic/alias_generators.py:25]() |
| `ValueItems` | `pydantic._internal._utils.ValueItems` | Manages inclusion/exclusion sets for recursive data [tests/test_utils.py:18]() |

### Alias Generators
The alias generators `to_pascal`, `to_camel`, and `to_snake` are now officially located in `pydantic.alias_generators` but remain accessible via the `pydantic.utils` backport [pydantic/alias_generators.py:1-62]().

**Sources:** [pydantic/alias_generators.py:12-62](), [tests/test_utils.py:15-26](), [tests/test_utils.py:35-47]()

---

## Summary of Backport Strategy

1.  **Redirects**: Simple modules (`schema.py`, `utils.py`) use `getattr_migration` to point to new V2 internal locations [pydantic/schema.py:5]().
2.  **Deprecation Warnings**: All backported and deprecated entities issue a `PydanticDeprecatedSince20` warning when accessed [pydantic/deprecated/class_validators.py:113-119](), [pydantic/deprecated/decorator.py:45-49]().
3.  **Shim Layers**: Complex V1 features like `@validator` and `parse_obj_as` are implemented as wrappers around V2's `TypeAdapter` or `field_validator` systems to ensure functional parity during migration [pydantic/deprecated/tools.py:43](), [pydantic/deprecated/class_validators.py:154]().

**Sources:** [pydantic/schema.py:1-5](), [pydantic/deprecated/class_validators.py:77-156](), [pydantic/deprecated/tools.py:27-43]()

---

# Page: Type System Internals

# Type System Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic-core/.mypy-stubtest-allowlist](pydantic-core/.mypy-stubtest-allowlist)
- [pydantic-core/README.md](pydantic-core/README.md)
- [pydantic-core/python/pydantic_core/_pydantic_core/__init__.pyi](pydantic-core/python/pydantic_core/_pydantic_core/__init__.pyi)
- [pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi](pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi)
- [pydantic-core/src/lib.rs](pydantic-core/src/lib.rs)
- [pydantic-core/src/schema_gather.rs](pydantic-core/src/schema_gather.rs)
- [pydantic/_internal/_fields.py](pydantic/_internal/_fields.py)
- [pydantic/_internal/_generics.py](pydantic/_internal/_generics.py)
- [pydantic/_internal/_typing_extra.py](pydantic/_internal/_typing_extra.py)
- [pydantic/generics.py](pydantic/generics.py)
- [tests/test_forward_ref.py](tests/test_forward_ref.py)
- [tests/test_generics.py](tests/test_generics.py)
- [tests/test_schema_gather.py](tests/test_schema_gather.py)
- [tests/test_typing.py](tests/test_typing.py)

</details>



## Purpose and Scope

This section documents the internal utilities and low-level implementation details that power Pydantic's type system. These internals handle the complex task of inspecting, resolving, and transforming Python type annotations into structures that can be processed by the schema generation pipeline.

The type system internals layer sits between user-facing type annotations and the schema generation layer. It provides utilities for:
- Inspecting and analyzing Python type hints.
- Resolving forward references and generic type parameters.
- Detecting special type constructs (named tuples, `ClassVar`, `Final`, `Annotated`).
- Managing namespace resolution for type evaluation via `NsResolver` [pydantic/_internal/_fields.py:26]().
- Integrating with the **pydantic-core** Rust engine for high-performance validation [pydantic-core/README.md:9]().

For information about how these internals are used to generate validation schemas, see [Core Schema Generation](#5.1). For details about generic models and forward references from a user perspective, see [Generics and Forward References](#3.4). For information about custom types and annotated metadata, see [Annotated Metadata and Custom Types](#3.5).

## Architecture Overview

The type system internals form a critical bridge between Python's typing system and Pydantic's validation engine. These utilities are primarily located in the `pydantic._internal` package and are used throughout the schema generation process.

Title: Type System Internals Architecture
```mermaid
graph TB
    subgraph "User Code"
        ANNOT["Type Annotations<br/>(int, str, List[T], ForwardRef)"]
        TYPED["TypedDict, NamedTuple"]
        CUSTOM["Custom Types<br/>(__get_pydantic_core_schema__)"]
    end
    
    subgraph "Type System Internals"
        INSPECT["Type Inspection<br/>(_typing_extra)"]
        GENERICS["Generic Resolution<br/>(_generics)"]
        FWDREF["Forward Reference<br/>Resolution"]
        NAMESPACE["Namespace Resolution<br/>(NsResolver)"]
    end
    
    subgraph "Rust Engine (pydantic-core)"
        VALIDATOR["SchemaValidator"]
        SERIALIZER["SchemaSerializer"]
        RUST_VAL["src/validators/"]
    end
    
    subgraph "Schema Generation"
        GEN_SCHEMA["GenerateSchema"]
        CORE_SCHEMA["CoreSchema Dict"]
    end
    
    ANNOT --> INSPECT
    TYPED --> INSPECT
    CUSTOM --> INSPECT
    
    INSPECT --> GEN_SCHEMA
    GENERICS --> GEN_SCHEMA
    FWDREF --> GEN_SCHEMA
    NAMESPACE --> FWDREF
    NAMESPACE --> GENERICS
    
    GEN_SCHEMA --> CORE_SCHEMA
    CORE_SCHEMA --> VALIDATOR
    CORE_SCHEMA --> SERIALIZER
    VALIDATOR --> RUST_VAL
```

Sources: [pydantic/_internal/_typing_extra.py:1-24](), [pydantic/_internal/_fields.py:26](), [pydantic-core/src/lib.rs:29]()

## Core Components

The type system internals consist of several specialized modules, each handling different aspects of type processing:

| Module | Primary Purpose | Key Functions/Classes |
|--------|----------------|----------------------|
| `_typing_extra` | Type inspection and utilities | `is_namedtuple`, `is_classvar_annotation`, `parent_frame_namespace` [pydantic/_internal/_typing_extra.py:104-112](), [pydantic/_internal/_typing_extra.py:66-101](), [pydantic/_internal/_typing_extra.py:134-174]() |
| `_namespace_utils` | Namespace management | `NsResolver` for tracking local/global scopes [pydantic/_internal/_fields.py:26]() |
| `_generics` | Generic type resolution | TypeVar mapping and parameter resolution [pydantic/_internal/_generics.py:1-65]() |
| `_fields` | Field metadata and Annotated logic | `PydanticMetadata`, `FieldInfo` processing [pydantic/_internal/_fields.py:39-44](), [pydantic/_internal/_fields.py:152-157]() |
| `pydantic-core` | Rust-based validation engine | `SchemaValidator`, `CoreSchema` [pydantic-core/src/lib.rs:43]() |

## Type Resolution and Forward References

One of the critical challenges in type resolution is determining the correct namespace for evaluating string annotations (forward references). Pydantic uses `parent_frame_namespace` to inspect the call stack and `NsResolver` to manage these namespaces during model building [pydantic/_internal/_typing_extra.py:134-174](), [pydantic/_internal/_fields.py:26]().

Title: Forward Reference Resolution Flow
```mermaid
flowchart TD
    START["Raw Type Annotation<br/>(e.g., 'Model')"]
    
    IS_FWD{"Is ForwardRef?"}
    GET_NS["parent_frame_namespace<br/>(depth=2)"]
    NS_RESOLVE["NsResolver.resolve_ns"]
    
    TRY_EVAL["try_eval_type"]
    
    SUCCESS{"Evaluation<br/>Success?"}
    GEN_SCHEMA["GenerateSchema"]
    DEFER["Defer with<br/>PydanticUndefinedAnnotation"]
    
    START --> IS_FWD
    IS_FWD -->|Yes| GET_NS
    GET_NS --> NS_RESOLVE
    NS_RESOLVE --> TRY_EVAL
    TRY_EVAL --> SUCCESS
    
    SUCCESS -->|Yes| GEN_SCHEMA
    SUCCESS -->|No| DEFER
    
    IS_FWD -->|No| GEN_SCHEMA
```

Sources: [pydantic/_internal/_typing_extra.py:134-174](), [tests/test_forward_ref.py:45-78](), [pydantic/_internal/_fields.py:13]()

### Typing Utilities
Pydantic provides a suite of utilities in `_typing_extra.py` to handle edge cases in Python's typing module:
- **`is_classvar_annotation`**: Detects `ClassVar` even when wrapped in `Annotated` or string forward references [pydantic/_internal/_typing_extra.py:66-101]().
- **`is_namedtuple`**: Distinguishes `NamedTuple` from regular tuples by checking for `_fields` [pydantic/_internal/_typing_extra.py:104-112]().

For details, see [Typing Utilities](#9.1).

## pydantic-core Rust Engine

The final output of Pydantic's Python-side type processing is a `CoreSchema` dictionary. This dictionary is passed to the Rust-based `pydantic-core` engine, which constructs a high-performance `SchemaValidator` or `SchemaSerializer`.

### Rust Validator Implementation
The `pydantic-core` library provides the core functionality for validation and serialization [pydantic-core/README.md:9](). It includes modules for validators, serializers, and input processing [pydantic-core/src/lib.rs:17-29](). The `SchemaValidator` and `SchemaSerializer` are the primary Python bindings to this Rust functionality [pydantic-core/src/lib.rs:43]().

Title: pydantic-core Rust Engine Overview
```mermaid
graph TD
    PY_CODE["Python Code"]
    PY_SCHEMA_VAL["pydantic.SchemaValidator"]
    PY_SCHEMA_SER["pydantic.SchemaSerializer"]
    
    CORE_SCHEMA_DICT["CoreSchema Dictionary<br/>(Python dict)"]
    
    RUST_LIB["pydantic-core (Rust Library)"]
    RUST_VALIDATORS["src/validators/"]
    RUST_SERIALIZERS["src/serializers/"]
    RUST_INPUT["src/input/"]
    
    PY_CODE -- "Generates" --> CORE_SCHEMA_DICT
    CORE_SCHEMA_DICT -- "Passed to" --> PY_SCHEMA_VAL
    CORE_SCHEMA_DICT -- "Passed to" --> PY_SCHEMA_SER
    
    PY_SCHEMA_VAL -- "Binds to" --> RUST_LIB
    PY_SCHEMA_SER -- "Binds to" --> RUST_LIB
    
    RUST_LIB -- "Uses" --> RUST_VALIDATORS
    RUST_LIB -- "Uses" --> RUST_SERIALIZERS
    RUST_LIB -- "Uses" --> RUST_INPUT
```

For details, see [pydantic-core Rust Engine](#9.2).

## Summary

The type system internals provide the foundational utilities that enable Pydantic to work with Python's complex and evolving type system. By abstracting away the complexity of type inspection, resolution, and namespace management, these internals allow higher-level components to focus on schema generation and validation logic.

Key characteristics:
- **Namespace-aware**: Uses `NsResolver` and `parent_frame_namespace` to resolve types in the correct context [pydantic/_internal/_fields.py:26](), [pydantic/_internal/_typing_extra.py:134-174]().
- **High Performance**: Offloads heavy validation logic to Rust validators [pydantic-core/README.md:9]().
- **Defensive**: Handles cross-version compatibility (e.g., PEP 695, PEP 585) and provides clear errors for missing backports [pydantic/_internal/_typing_extra.py:24](), [tests/test_typing.py:86-103]().

---

# Page: Typing Utilities

# Typing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/forward_annotations.md](docs/concepts/forward_annotations.md)
- [docs/examples/cyclic_references.md](docs/examples/cyclic_references.md)
- [docs/internals/resolving_annotations.md](docs/internals/resolving_annotations.md)
- [pydantic/_internal/_fields.py](pydantic/_internal/_fields.py)
- [pydantic/_internal/_generics.py](pydantic/_internal/_generics.py)
- [pydantic/_internal/_mock_val_ser.py](pydantic/_internal/_mock_val_ser.py)
- [pydantic/_internal/_namespace_utils.py](pydantic/_internal/_namespace_utils.py)
- [pydantic/_internal/_typing_extra.py](pydantic/_internal/_typing_extra.py)
- [pydantic/generics.py](pydantic/generics.py)
- [tests/test_forward_ref.py](tests/test_forward_ref.py)
- [tests/test_freethreaded.py](tests/test_freethreaded.py)
- [tests/test_generics.py](tests/test_generics.py)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)
- [tests/test_typing.py](tests/test_typing.py)

</details>



## Purpose and Scope

This document covers the internal typing utilities provided by the `pydantic/_internal/_typing_extra.py`, `pydantic/_internal/_namespace_utils.py`, and `pydantic/_internal/_fields.py` modules. These utilities are low-level helpers used throughout Pydantic's codebase to inspect, analyze, and manipulate Python type annotations. The utilities handle tasks such as identifying special types (namedtuples, NoneType, ClassVar), extracting type hints from functions, managing complex namespaces for forward reference resolution, and handling PEP 695 type parameters.

For information about high-level type handling and custom types, see [Annotated Metadata and Custom Types](#3.5). For schema generation that uses these utilities, see [Core Schema Generation](#5.1).

## Overview

The typing utilities abstract away version-specific differences in Python's typing system (supporting Python 3.10 through 3.14+) and provide consistent APIs for type analysis. A key component is the `NsResolver`, which manages a stack of namespaces during schema generation to ensure that forward references are resolved in the correct scope.

```mermaid
graph TB
    subgraph "Schema Generation Layer"
        GS["GenerateSchema"]
        CF["collect_model_fields"]
        TA["TypeAdapter"]
    end
    
    subgraph "Namespace Management"
        NR["NsResolver"]
        LN["LazyLocalNamespace"]
        PFN["parent_frame_namespace()"]
    end
    
    subgraph "Typing Utilities (_typing_extra.py)"
        INT["is_namedtuple()"]
        INONE["is_none_type()"]
        ICV["is_classvar_annotation()"]
        GFTH["get_function_type_hints()"]
        ETB["eval_type_backport()"]
    end
    
    GS --> NR
    CF --> ICV
    TA --> NR
    NR --> PFN
    NR --> LN
    
    GS --> INT
    GS --> INONE
    GS --> ETB
```

**Diagram: Typing Utilities and Namespace Resolution Flow**

Sources: [pydantic/_internal/_typing_extra.py:1-24](), [pydantic/_internal/_namespace_utils.py:143-160]()

## Namespace Resolution and `NsResolver`

Pydantic uses `NsResolver` to handle the complex logic of resolving type annotations, especially when models are defined inside functions or involve forward references.

### `NsResolver` Implementation
The `NsResolver` maintains a stack of classes currently being inspected. It exposes a `types_namespace` property which provides the merged `globals` and `locals` for `eval()` calls [pydantic/_internal/_namespace_utils.py:143-157]().

- **`parent_namespace`**: An optional namespace added to `locals` with the lowest priority, typically capturing the scope where a class was defined [pydantic/_internal/_namespace_utils.py:163-176]().
- **`LazyLocalNamespace`**: A mapping that merges multiple namespaces (like class locals and function locals) lazily, performing lookups only when needed [pydantic/_internal/_namespace_utils.py:66-84](). This class uses a `cached_property` for its `data` attribute to optimize repeated access to the merged namespace [pydantic/_internal/_namespace_utils.py:90-97]().

### `parent_frame_namespace()`
This function extracts the local namespace of the parent frame. It is critical for resolving forward references to members defined in the same scope as the model [pydantic/_internal/_typing_extra.py:134-174]().
- It filters out standard module globals like `__name__` and `__builtins__` to keep the namespace clean [tests/test_typing.py:71-81]().
- It returns `None` if the parent frame is at the module global level, unless `force=True` is passed [pydantic/_internal/_typing_extra.py:168-171]().

### PEP 695 and Type Parameters
Pydantic supports PEP 695 (Python 3.12+) type parameter scopes. The `ns_for_function` utility fetches `__type_params__` and injects them into the local namespace for evaluation [pydantic/_internal/_namespace_utils.py:112-147]().

Sources: [pydantic/_internal/_namespace_utils.py:66-180](), [pydantic/_internal/_typing_extra.py:134-174](), [tests/test_typing.py:71-81]()

## Type Inspection Utilities

### Special Form Detection
Pydantic provides robust detection for typing "special forms" which often require different validation logic than standard classes.

| Function | Logic / Behavior |
|----------|-----------------|
| `is_annotated(tp)` | Checks if `get_origin(tp)` is `typing.Annotated` or `typing_extensions.Annotated` [pydantic/_internal/_typing_extra.py:42-51](). |
| `is_namedtuple(tp)` | Verifies `issubclass(tp, tuple)` and presence of `_fields` attribute [pydantic/_internal/_typing_extra.py:104-113](). |
| `is_none_type(tp)` | Checks against `None`, `NoneType`, and `Literal[None]` variants [pydantic/_internal/_typing_extra.py:159-172](). |
| `is_classvar_annotation(tp)` | Uses `typing_inspection` and a regex fallback for string forward references to detect `ClassVar` [pydantic/_internal/_typing_extra.py:63-101](). |
| `is_finalvar(tp)` | Detects `typing.Final` or `typing_extensions.Final`, even if not parameterized [pydantic/_internal/_typing_extra.py:140-153](). |

### `try_eval_type` and Backports
When evaluating string annotations, Pydantic uses `eval_type_backport` to support newer syntax (like `X | Y` unions) on older Python versions [pydantic/_internal/_typing_extra.py:243-255]().
- If evaluation fails because of a missing dependency or invalid syntax, Pydantic raises a `PydanticUndefinedAnnotation` or a helpful `TypeError` suggesting the installation of `eval_type_backport` [pydantic/_internal/_typing_extra.py:270-274]().

Sources: [pydantic/_internal/_typing_extra.py:38-192](), [tests/test_typing.py:59-76](), [pydantic/_internal/_typing_extra.py:243-274]()

## Field and Annotation Handling

The `pydantic/_internal/_fields.py` module uses these typing utilities to process `Annotated` metadata and manage field-level constraints.

### `Annotated` and Metadata Extraction
Pydantic traverses `Annotated` types to extract:
1. The base type.
2. `FieldInfo` objects.
3. Metadata markers (subclasses of `PydanticMetadata`) [pydantic/_internal/_fields.py:38-41]().

### Protected Namespaces
The `_check_protected_namespaces` utility prevents users from defining fields that conflict with internal Pydantic attributes (e.g., fields starting with `model_`) unless explicitly allowed in `ConfigDict` [pydantic/_internal/_fields.py:109-150]().

```mermaid
graph LR
    subgraph "Field Collection"
        AN["Annotation: Annotated[int, Field(gt=0)]"]
        UP["unpack_type()"]
        GM["pydantic_general_metadata()"]
    end
    
    subgraph "Validation"
        CPN["_check_protected_namespaces()"]
    end
    
    AN --> UP
    AN --> GM
    UP --> CPN
    CPN -->|"Conflict"| W["Warning / ValueError"]
```

**Diagram: Field Annotation Processing**

Sources: [pydantic/_internal/_fields.py:1-150](), [pydantic/_internal/_typing_extra.py:54-61]()

## Deferred Evaluation and Mocking

When a model is not fully defined (e.g., circular dependencies or missing forward references), Pydantic uses a mocking system defined in `pydantic/_internal/_mock_val_ser.py`.

### `MockCoreSchema` and `MockValSer`
These classes act as placeholders for `pydantic-core` objects. They trigger an automatic call to `model_rebuild()` the first time any of their methods (like validation or serialization) are accessed [pydantic/_internal/_mock_val_ser.py:21-38]().

- **`set_model_mocks`**: Replaces `__pydantic_validator__` and `__pydantic_serializer__` with mock objects if the model is incomplete [pydantic/_internal/_mock_val_ser.py:151-183]().
- **`attempt_rebuild_fn`**: A closure that attempts to rebuild the model and returns the real validator/serializer if successful [pydantic/_internal/_mock_val_ser.py:165-171]().

Sources: [pydantic/_internal/_mock_val_ser.py:21-183](), [tests/test_forward_ref.py:45-78]()

## Summary Table of Key Functions

| Module | Function/Class | Role |
|--------|----------------|------
| `_typing_extra` | `parent_frame_namespace` | Captures local scope for forward ref resolution. |
| `_typing_extra` | `is_classvar_annotation` | Identifies fields that should be ignored by Pydantic models. |
| `_typing_extra` | `get_function_type_hints` | Extracts type hints from a function, handling `NoneType` [tests/test_typing.py:64-68](). |
| `_namespace_utils` | `NsResolver` | Manages the stack of namespaces during schema building. |
| `_namespace_utils` | `ns_for_function` | Extracts PEP 695 type parameters for generic functions/methods. |
| `_fields` | `_check_protected_namespaces` | Validates field names against protected prefixes (e.g., `model_`). |
| `_mock_val_ser` | `MockCoreSchema` | Defers schema generation until types are fully defined. |

Sources: [pydantic/_internal/_typing_extra.py](), [pydantic/_internal/_namespace_utils.py](), [pydantic/_internal/_fields.py](), [pydantic/_internal/_mock_val_ser.py](), [tests/test_typing.py:64-68]()

---

# Page: pydantic-core Rust Engine

# pydantic-core Rust Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/validation_errors.md](docs/errors/validation_errors.md)
- [pydantic-core/.mypy-stubtest-allowlist](pydantic-core/.mypy-stubtest-allowlist)
- [pydantic-core/README.md](pydantic-core/README.md)
- [pydantic-core/python/pydantic_core/_pydantic_core/__init__.pyi](pydantic-core/python/pydantic_core/_pydantic_core/__init__.pyi)
- [pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi](pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi)
- [pydantic-core/python/pydantic_core/core_schema.py](pydantic-core/python/pydantic_core/core_schema.py)
- [pydantic-core/src/common/union.rs](pydantic-core/src/common/union.rs)
- [pydantic-core/src/errors/location.rs](pydantic-core/src/errors/location.rs)
- [pydantic-core/src/errors/types.rs](pydantic-core/src/errors/types.rs)
- [pydantic-core/src/lib.rs](pydantic-core/src/lib.rs)
- [pydantic-core/src/lookup_key.rs](pydantic-core/src/lookup_key.rs)
- [pydantic-core/src/schema_gather.rs](pydantic-core/src/schema_gather.rs)
- [pydantic-core/src/serializers/computed_fields.rs](pydantic-core/src/serializers/computed_fields.rs)
- [pydantic-core/src/serializers/errors.rs](pydantic-core/src/serializers/errors.rs)
- [pydantic-core/src/serializers/fields.rs](pydantic-core/src/serializers/fields.rs)
- [pydantic-core/src/serializers/shared.rs](pydantic-core/src/serializers/shared.rs)
- [pydantic-core/src/serializers/type_serializers/bytes.rs](pydantic-core/src/serializers/type_serializers/bytes.rs)
- [pydantic-core/src/serializers/type_serializers/complex.rs](pydantic-core/src/serializers/type_serializers/complex.rs)
- [pydantic-core/src/serializers/type_serializers/dataclass.rs](pydantic-core/src/serializers/type_serializers/dataclass.rs)
- [pydantic-core/src/serializers/type_serializers/decimal.rs](pydantic-core/src/serializers/type_serializers/decimal.rs)
- [pydantic-core/src/serializers/type_serializers/enum_.rs](pydantic-core/src/serializers/type_serializers/enum_.rs)
- [pydantic-core/src/serializers/type_serializers/float.rs](pydantic-core/src/serializers/type_serializers/float.rs)
- [pydantic-core/src/serializers/type_serializers/format.rs](pydantic-core/src/serializers/type_serializers/format.rs)
- [pydantic-core/src/serializers/type_serializers/mod.rs](pydantic-core/src/serializers/type_serializers/mod.rs)
- [pydantic-core/src/serializers/type_serializers/model.rs](pydantic-core/src/serializers/type_serializers/model.rs)
- [pydantic-core/src/serializers/type_serializers/simple.rs](pydantic-core/src/serializers/type_serializers/simple.rs)
- [pydantic-core/src/serializers/type_serializers/string.rs](pydantic-core/src/serializers/type_serializers/string.rs)
- [pydantic-core/src/serializers/type_serializers/typed_dict.rs](pydantic-core/src/serializers/type_serializers/typed_dict.rs)
- [pydantic-core/src/serializers/type_serializers/url.rs](pydantic-core/src/serializers/type_serializers/url.rs)
- [pydantic-core/src/serializers/type_serializers/uuid.rs](pydantic-core/src/serializers/type_serializers/uuid.rs)
- [pydantic-core/src/tools.rs](pydantic-core/src/tools.rs)
- [pydantic-core/src/url.rs](pydantic-core/src/url.rs)
- [pydantic-core/src/validators/any.rs](pydantic-core/src/validators/any.rs)
- [pydantic-core/src/validators/arguments.rs](pydantic-core/src/validators/arguments.rs)
- [pydantic-core/src/validators/arguments_v3.rs](pydantic-core/src/validators/arguments_v3.rs)
- [pydantic-core/src/validators/dataclass.rs](pydantic-core/src/validators/dataclass.rs)
- [pydantic-core/src/validators/decimal.rs](pydantic-core/src/validators/decimal.rs)
- [pydantic-core/src/validators/function.rs](pydantic-core/src/validators/function.rs)
- [pydantic-core/src/validators/generator.rs](pydantic-core/src/validators/generator.rs)
- [pydantic-core/src/validators/mod.rs](pydantic-core/src/validators/mod.rs)
- [pydantic-core/src/validators/model.rs](pydantic-core/src/validators/model.rs)
- [pydantic-core/src/validators/model_fields.rs](pydantic-core/src/validators/model_fields.rs)
- [pydantic-core/src/validators/typed_dict.rs](pydantic-core/src/validators/typed_dict.rs)
- [pydantic-core/src/validators/validation_state.rs](pydantic-core/src/validators/validation_state.rs)
- [pydantic-core/src/validators/with_default.rs](pydantic-core/src/validators/with_default.rs)
- [pydantic-core/tests/test_errors.py](pydantic-core/tests/test_errors.py)
- [pydantic-core/tests/test_garbage_collection.py](pydantic-core/tests/test_garbage_collection.py)
- [pydantic-core/tests/test_schema_functions.py](pydantic-core/tests/test_schema_functions.py)
- [pydantic-core/tests/validators/test_dataclasses.py](pydantic-core/tests/validators/test_dataclasses.py)
- [pydantic-core/tests/validators/test_decimal.py](pydantic-core/tests/validators/test_decimal.py)
- [pydantic-core/tests/validators/test_model_init.py](pydantic-core/tests/validators/test_model_init.py)
- [pydantic-core/tests/validators/test_nullable.py](pydantic-core/tests/validators/test_nullable.py)
- [pydantic-core/tests/validators/test_typed_dict.py](pydantic-core/tests/validators/test_typed_dict.py)
- [pydantic-core/tests/validators/test_with_default.py](pydantic-core/tests/validators/test_with_default.py)
- [pydantic/_internal/_schema_gather.py](pydantic/_internal/_schema_gather.py)
- [tests/test_schema_gather.py](tests/test_schema_gather.py)

</details>





`pydantic-core` is the high-performance Rust validation and serialization engine that powers Pydantic V2. It is implemented as a Python extension module using `pyo3`, providing a bridge between Python's dynamic type system and Rust's safety and speed.

### Architecture Overview

The library is structured into three primary functional areas: validation, serialization, and input handling. Since version 2.13.0, `pydantic-core` has been integrated into the Pydantic monorepo to streamline development and release cycles.

#### Key Components
- **SchemaValidator**: The primary entry point for validation. It compiles a `CoreSchema` (a Python dictionary) into a tree of Rust validators.
- **SchemaSerializer**: The entry point for serialization, converting Python objects or JSON data into Python-compatible formats or JSON strings.
- **Input Trait**: An abstraction layer that allows the same validator logic to operate on Python objects, JSON data (via `jiter`), or URL/Query parameters.

### 1. The Validation Engine (`src/validators/`)

Validation in `pydantic-core` is performed by a tree of objects implementing the `Validator` trait. The `SchemaValidator` class [pydantic-core/src/validators/mod.rs:112-124]() manages this tree.

#### Validation Data Flow
The following diagram illustrates how a Python dictionary (Schema) is transformed into a functional validator and then used to process input.

**Diagram: Schema Compilation and Validation Flow**
```mermaid
graph TD
    subgraph "Python Space"
        CS["CoreSchema (dict)"]
        PV["validate_python()"]
        JV["validate_json()"]
    end

    subgraph "Rust Engine (pydantic-core)"
        BV["build_validator()"]
        CV["CombinedValidator (enum)"]
        SV["SchemaValidator (struct)"]
        
        subgraph "Validator Tree"
            MV["ModelFieldsValidator"]
            UV["UnionValidator"]
            IV["IntValidator"]
        end
    end

    CS -->|passed to| SV
    SV -->|calls| BV
    BV -->|recursively builds| CV
    CV -->|stored in| SV
    
    PV -->|Input::Python| SV
    JV -->|Input::Json| SV
    SV -->|dispatch| CV
    CV -->|validate()| MV
    MV -->|validate()| UV
    UV -->|validate()| IV
```
Sources: [pydantic-core/src/validators/mod.rs:135-177](), [pydantic-core/src/validators/mod.rs:181-213]()

#### Core Validator Implementations
The `src/validators/` directory contains individual modules for each validator type [pydantic-core/src/validators/mod.rs:23-76]().
- **ModelFieldsValidator**: Handles the validation of fields for Pydantic models. It manages `extra_behavior` (ignore, allow, forbid) and maps input keys to model attributes using a `LookupTree` [pydantic-core/src/validators/model_fields.rs:39-51]().
- **TypedDictValidator**: Validates input against a `TypedDict` schema, handling required/optional fields and extra fields behavior [pydantic-core/src/validators/typed_dict.rs]().
- **DataclassValidator**: Validates input against a `dataclass` schema, supporting both standard and Pydantic dataclasses [pydantic-core/src/validators/dataclass.rs]().
- **UnionValidator**: Implements "smart" union logic, attempting to find the best match among choices based on `Exactness` and `fields_set_count` [pydantic-core/src/common/union.rs]().
- **ArgumentsValidator**: Specifically designed for validating function arguments, supporting positional-only, keyword-only, and var-args/var-kwargs [pydantic-core/src/validators/arguments.rs:55-65](). A `v3` variant exists for Pydantic V3 specific argument validation [pydantic-core/src/validators/arguments_v3.rs]().
- **EnumValidator**: Validates input against Python `Enum` members, supporting plain enums as well as `int`, `str`, and `float` subclasses [pydantic-core/src/serializers/type_serializers/enum_.rs]().
- **GeneratorValidator**: Handles validation for generator types, applying an item validator to each yielded value and enforcing length constraints [pydantic-core/src/validators/generator.rs:22-29]().

Sources: [pydantic-core/src/validators/mod.rs:23-76](), [pydantic-core/src/validators/model_fields.rs:39-51](), [pydantic-core/src/validators/typed_dict.rs](), [pydantic-core/src/validators/dataclass.rs](), [pydantic-core/src/common/union.rs](), [pydantic-core/src/validators/arguments.rs:55-65](), [pydantic-core/src/validators/arguments_v3.rs](), [pydantic-core/src/serializers/type_serializers/enum_.rs](), [pydantic-core/src/validators/generator.rs:22-29]()

### 2. The Serialization Engine (`src/serializers/`)

The `SchemaSerializer` handles the conversion of Python types back into serialized formats. It supports two primary modes: `python` (returning dicts/lists of primitives) and `json` (returning a JSON string). The `src/serializers/` directory contains the implementation for various serializer types [pydantic-core/src/serializers/type_serializers/mod.rs]().

#### Serialization Components
- **CombinedSerializer**: An enum that wraps all specific serializer types, allowing for static dispatch during the recursive serialization process [pydantic-core/src/serializers/shared.rs:53-56]().
- **GeneralFieldsSerializer**: A general-purpose serializer used by dataclasses, models, and typed_dicts to handle field serialization, including computed fields and extra items [pydantic-core/src/serializers/fields.rs:110-118]().
- **ComputedFields**: Manages the serialization of computed fields, which are dynamically generated values [pydantic-core/src/serializers/computed_fields.rs]().
- **Include/Exclude Logic**: Managed via `SchemaFilter` [pydantic-core/src/serializers/filter.rs:15-18](), which handles the complex logic of filtering fields at runtime based on user-provided sets or dictionaries.
- **LiteralSerializer**: Optimized for `Literal` types, using `AHashSet` for fast lookups of expected integers or strings [pydantic-core/src/serializers/type_serializers/literal.rs:23-28]().
- **DecimalSerializer**: Handles serialization of `Decimal` types [pydantic-core/src/serializers/type_serializers/decimal.rs]().
- **FloatSerializer**: Handles serialization of `float` types [pydantic-core/src/serializers/type_serializers/float.rs]().
- **BytesSerializer**: Handles serialization of `bytes` types [pydantic-core/src/serializers/type_serializers/bytes.rs]().
- **StringSerializer**: Handles serialization of `str` types [pydantic-core/src/serializers/type_serializers/string.rs]().
- **URLSerializer**: Handles serialization of URL types [pydantic-core/src/serializers/type_serializers/url.rs]().
- **ComplexSerializer**: Handles serialization of complex numbers [pydantic-core/src/serializers/type_serializers/complex.rs]().

Sources: [pydantic-core/src/serializers/type_serializers/mod.rs](), [pydantic-core/src/serializers/shared.rs:53-56](), [pydantic-core/src/serializers/fields.rs:110-118](), [pydantic-core/src/serializers/computed_fields.rs](), [pydantic-core/src/serializers/filter.rs:15-18](), [pydantic-core/src/serializers/type_serializers/literal.rs:23-28](), [pydantic-core/src/serializers/type_serializers/decimal.rs](), [pydantic-core/src/serializers/type_serializers/float.rs](), [pydantic-core/src/serializers/type_serializers/bytes.rs](), [pydantic-core/src/serializers/type_serializers/string.rs](), [pydantic-core/src/serializers/type_serializers/url.rs](), [pydantic-core/src/serializers/type_serializers/complex.rs]()

### 3. Input Handling (`src/input/`)

The `Input` trait is the abstraction that allows `pydantic-core` to be "input agnostic." It defines methods for accessing data from various input sources, enabling the same validation logic to be applied regardless of the origin of the data.

| Input Source | Rust Implementation | Description |
| :--- | :--- | :--- |
| **Python** | `&Bound<'_, PyAny>` | Standard Python objects passed from the interpreter. |
| **JSON** | `JsonValue` (via `jiter`) | Raw JSON bytes parsed into a Rust-native format for speed. |
| **URL/Dict** | `ValidatedDict` | Specialized handling for query parameters and form data. |

Sources: [pydantic-core/src/input/mod.rs](), [pydantic-core/src/validators/model_fields.rs:146-156]()

### 4. CoreSchema Format

The `CoreSchema` is the contract between the Pydantic Python library and the Rust engine. It is a recursive dictionary structure where the `type` key determines which Rust validator is built. The `pydantic_core.core_schema` module [pydantic-core/python/pydantic_core/core_schema.py:1-4943]() defines the Python-side representation of these schemas.

**Diagram: CoreSchema Structure and Mapping**
```mermaid
graph TD
    subgraph "Python (pydantic_core.core_schema)"
        PythonCoreSchema["CoreSchema (TypedDict)"]
        AnySchema["any_schema()"]
        IntSchema["int_schema()"]
        StrSchema["str_schema()"]
        UnionSchema["union_schema()"]
        ModelFieldsSchema["model_fields_schema()"]
        CoreConfigDict["CoreConfig (TypedDict)"]
    end

    subgraph "Rust (pydantic-core)"
        CombinedValidatorEnum["CombinedValidator (enum)"]
        AnyValidator["any::AnyValidator"]
        IntValidator["int::IntValidator"]
        StringValidator["string::StringValidator"]
        UnionValidator["union::UnionValidator"]
        ModelFieldsValidator["model_fields::ModelFieldsValidator"]
        CoreConfigStruct["config::CoreConfig"]
    end

    PythonCoreSchema -- "type: 'any'" --> AnySchema
    PythonCoreSchema -- "type: 'int'" --> IntSchema
    PythonCoreSchema -- "type: 'str'" --> StrSchema
    PythonCoreSchema -- "type: 'union'" --> UnionSchema
    PythonCoreSchema -- "type: 'model-fields'" --> ModelFieldsSchema

    AnySchema --> AnyValidator
    IntSchema --> IntValidator
    StrSchema --> StringValidator
    UnionSchema --> UnionValidator
    ModelFieldsSchema --> ModelFieldsValidator

    CoreConfigDict --> CoreConfigStruct
```
Sources: [pydantic-core/python/pydantic_core/core_schema.py:1-4943](), [pydantic-core/tests/test_schema_functions.py:55-179](), [pydantic-core/src/validators/mod.rs:23-76](), [pydantic-core/src/validators/model_fields.rs:39-51]()

**Example: Union Schema Mapping**
When Pydantic sees `Union[int, str]`, it generates a schema like:
```python
{
    "type": "union",
    "choices": [
        {"type": "int"},
        {"type": "str"}
    ],
    "mode": "smart"
}
```
In Rust, this is handled by `UnionValidator::build` [pydantic-core/src/common/union.rs](), which extracts the `choices` list and recursively calls `build_validator` for each element.

The `CoreConfig` TypedDict [pydantic-core/python/pydantic_core/core_schema.py:46-129]() defines configuration options that influence both validation and serialization behavior, such as `strict`, `extra_fields_behavior`, `str_max_length`, `ser_json_timedelta`, and `regex_engine`. These options are passed to the Rust engine to configure the validators and serializers.

Sources: [pydantic-core/python/pydantic_core/core_schema.py:46-129](), [pydantic-core/src/common/union.rs]()

### 5. Python Bindings and Exports

The `pydantic_core` package exports the following primary classes and functions, which are defined in `pydantic-core/src/lib.rs` and exposed via `pyo3`:

- **`SchemaValidator`**: The core validation class [pydantic-core/src/validators/mod.rs:112]().
- **`SchemaSerializer`**: The core serialization class.
- **`ValidationError`**: Raised when validation fails, containing a list of errors with locations and types [pydantic-core/src/errors/types.rs:92-101]().
- **`PydanticCustomError`**: Allows Python code to raise errors that `pydantic-core` understands and formats correctly [pydantic-core/tests/test_errors.py:29-39]().
- **`PydanticKnownError`**: Represents a known validation error type with a predefined message template and context [pydantic-core/tests/test_errors.py:151-157]().
- **`Some`**: A wrapper used to distinguish between a value being `None` and a value being missing [pydantic-core/src/validators/mod.rs:75-79]().
- **`list_all_errors`**: A function to list all known error types and their message templates [pydantic-core/src/errors/types.rs:21-43]().
- **`gather_schemas_for_cleaning`**: A utility function used internally for schema traversal and reference collection [pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi](), [pydantic-core/_internal/_schema_gather.py:32-49]().

Sources: [pydantic-core/src/lib.rs](), [pydantic-core/src/validators/mod.rs:112](), [pydantic-core/src/errors/types.rs:92-101](), [pydantic-core/tests/test_errors.py:29-39](), [pydantic-core/tests/test_errors.py:151-157](), [pydantic-core/src/validators/mod.rs:75-79](), [pydantic-core/src/errors/types.rs:21-43](), [pydantic-core/python/pydantic_core/_pydantic_core/_schema_gather.pyi](), [pydantic-core/_internal/_schema_gather.py:32-49]()

### 6. Performance Optimizations

- **AHash**: Uses the `ahash` crate for high-performance hashing in `LiteralLookup` and `ModelFieldsValidator` [pydantic-core/src/validators/model_fields.rs:9]().
- **SmallVec**: Utilized in unions and error collection to avoid heap allocations for small numbers of elements [pydantic-core/src/lookup_key.rs:12]().
- **Jiter**: A custom JSON parser designed specifically for Pydantic's needs, providing faster-than-standard-library JSON validation [pydantic-core/Cargo.toml:48]().
- **LookupTree**: A specialized structure for field resolution that handles aliases and multiple lookup paths efficiently [pydantic-core/src/validators/model_fields.rs:108]().
- **StringCacheMode**: Configurable string caching to optimize string handling during validation [pydantic-core/src/validators/mod.rs:128]().
- **Regex Engine**: Allows selection between Rust's `regex` crate and Python's `re` module for regex validation, with Rust being the default for performance [pydantic-core/python/pydantic_core/core_schema.py:79]().
- **PyGcTraverse**: Custom garbage collection traversal for `pyo3` objects to prevent reference cycles and memory leaks [pydantic-core/src/py_gc.rs]().

Sources: [pydantic-core/Cargo.toml:30-52](), [pydantic-core/src/validators/model_fields.rs:9](), [pydantic-core/src/lookup_key.rs:12](), [pydantic-core/src/validators/model_fields.rs:108](), [pydantic-core/src/validators/mod.rs:128](), [pydantic-core/python/pydantic_core/core_schema.py:79](), [pydantic-core/src/py_gc.rs]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/usage_errors.md](docs/errors/usage_errors.md)
- [pydantic/_internal/_core_metadata.py](pydantic/_internal/_core_metadata.py)
- [pydantic/_internal/_generate_schema.py](pydantic/_internal/_generate_schema.py)
- [pydantic/_internal/_model_construction.py](pydantic/_internal/_model_construction.py)
- [pydantic/errors.py](pydantic/errors.py)
- [pydantic/fields.py](pydantic/fields.py)
- [pydantic/json_schema.py](pydantic/json_schema.py)
- [pydantic/main.py](pydantic/main.py)
- [pydantic/types.py](pydantic/types.py)
- [pydantic/validators.py](pydantic/validators.py)
- [tests/test_construction.py](tests/test_construction.py)
- [tests/test_create_model.py](tests/test_create_model.py)
- [tests/test_edge_cases.py](tests/test_edge_cases.py)
- [tests/test_json_schema.py](tests/test_json_schema.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_private_attributes.py](tests/test_private_attributes.py)
- [tests/test_types.py](tests/test_types.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Pydantic repository. It is intended to help onboarding engineers navigate the intersection of Python type hints, Pydantic's internal logic, and the Rust-based `pydantic-core` engine.

## Core Concepts

### CoreSchema
The fundamental data structure that defines how a type should be validated and serialized. It is a dictionary-like structure that is passed from the Python layer to `pydantic-core`.
*   **Implementation**: Defined as a type alias in `pydantic_core`.
*   **Generation**: The `GenerateSchema` class in `pydantic/_internal/_generate_schema.py` is responsible for traversing Python types and producing these dictionaries. [pydantic/_internal/_generate_schema.py:1-50]()
*   **Sources**: [pydantic/_internal/_generate_schema.py:1-50](), [pydantic/main.py:63]()

### FieldInfo
A container for metadata about a specific field on a `BaseModel` or Pydantic dataclass. It stores information such as default values, aliases, and validation constraints (e.g., `gt`, `max_length`).
*   **Implementation**: `pydantic.fields.FieldInfo` [pydantic/fields.py:99-142]().
*   **Usage**: Accessed via `BaseModel.model_fields` [pydantic/main.py:145-145]().
*   **Sources**: [pydantic/fields.py:107-150](), [pydantic/main.py:145-145]()

### ConfigDict
A TypedDict used to configure model-level behavior, such as whether to allow extra fields, if the model is frozen, or the naming strategy for aliases.
*   **Implementation**: `pydantic.config.ConfigDict` [pydantic/config.py:1-50]().
*   **Internal Wrapper**: The `ConfigWrapper` class is used internally to resolve configuration with inheritance [pydantic/_internal/_config.py:82-82]().
*   **Sources**: [pydantic/config.py:1-50](), [pydantic/_internal/_config.py:82-82]()

---

## System Architecture Diagrams

### From Python Type to Core Schema
The following diagram illustrates how Pydantic bridges the "Natural Language Space" (Python Type Hints) to the "Code Entity Space" (CoreSchema).

```mermaid
graph TD
    subgraph "Natural Language Space (Python Definitions)"
        UserType["User Defined Type (e.g. str, int, BaseModel)"]
    end

    subgraph "Code Entity Space (Pydantic Internals)"
        GS["GenerateSchema (pydantic/_internal/_generate_schema.py)"]
        FI["FieldInfo (pydantic/fields.py)"]
        CS["CoreSchema (pydantic_core.CoreSchema)"]
    end

    UserType -->|Inspected by| GS
    FI -->|Metadata provided to| GS
    GS -->|Produces| CS
    CS -->|Consumed by| SV["SchemaValidator (pydantic_core.SchemaValidator)"]
```
**Sources**: [pydantic/_internal/_generate_schema.py:1-100](), [pydantic/fields.py:107-120]()

### Validation Execution Flow
This diagram shows the relationship between the Python `BaseModel` and the Rust `pydantic-core` engine during validation.

```mermaid
graph LR
    subgraph "Python Space"
        BM["BaseModel (pydantic/main.py)"]
        VAL["model_validate() (pydantic/main.py)"]
    end

    subgraph "Rust Space (pydantic-core)"
        SV["SchemaValidator (pydantic_core.SchemaValidator)"]
        Input["Input Data (Dict/JSON)"]
    end

    BM -->|Holds reference to| SV
    VAL -->|Calls| SV
    Input --> SV
    SV -->|Returns validated data or| VE["ValidationError (pydantic_core.ValidationError)"]
```
**Sources**: [pydantic/main.py:143-144](), [pydantic/main.py:530-550]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Alias** | An alternative name for a field, used during validation or serialization. | [pydantic/fields.py:125-128]() |
| **Computed Field** | A property decorated with `@computed_field` that is included in the model's serialized output. | [pydantic/fields.py:38-38](), [pydantic/main.py:69]() |
| **Discriminated Union** | A union type where a specific field (the "discriminator") is used to determine which variant to validate against. | [pydantic/_internal/_discriminated_union.py:1-20]() |
| **ForwardRef** | A reference to a type that has not yet been defined, usually resolved using `NsResolver`. | [pydantic/_internal/_forward_ref.py:1-23]() |
| **IncEx** | Internal type alias for "Include/Exclude" sets or mappings used in `model_dump`. | [pydantic/main.py:77-79]() |
| **Mock Validator** | A placeholder validator used when a model is not yet fully built (e.g., due to circular references). | [pydantic/_internal/_mock_val_ser.py:114-114]() |
| **NsResolver** | Namespace Resolver; a utility to handle scope and resolve type names in different modules. | [pydantic/_internal/_namespace_utils.py:115-115]() |
| **Strict Mode** | A validation mode where Pydantic does not attempt to coerce types (e.g., "123" will not be converted to `int`). | [pydantic/types.py:121-141]() |
| **TypeAdapter** | A tool to validate and serialize types that are not `BaseModel` subclasses. | [pydantic/type_adapter.py:1-50]() |

---

## Internal Attributes
Pydantic uses several "dunder-like" attributes prefixed with `__pydantic_` to store internal state on classes and instances.

*   `__pydantic_complete__`: Whether model building is completed, or if there are still undefined fields. [pydantic/main.py:147]()
*   `__pydantic_core_schema__`: The core schema of the model. [pydantic/main.py:148]()
*   `__pydantic_custom_init__`: Whether the model has a custom `__init__` function. [pydantic/main.py:149]()
*   `__pydantic_decorators__`: Metadata containing the decorators defined on the model. [pydantic/main.py:150-152]()
*   `__pydantic_extra__`: A dictionary holding extra fields if `model_config['extra'] == 'allow'`. [pydantic/main.py:148-149]()
*   `__pydantic_fields__`: A mapping of field names to `FieldInfo` objects. [pydantic/main.py:145]()
*   `__pydantic_fields_set__`: A set containing the names of fields that were explicitly set during initialization. [pydantic/main.py:111]()
*   `__pydantic_generic_metadata__`: A dictionary containing metadata about generic Pydantic models. [pydantic/main.py:153-156]()
*   `__pydantic_parent_namespace__`: Parent namespace of the model, used for automatic rebuilding of models. [pydantic/main.py:157]()
*   `__pydantic_post_init__`: The name of the post-init method for the model, if defined. [pydantic/main.py:158]()
*   `__pydantic_private__`: A dictionary holding values for `PrivateAttr` fields. [pydantic/main.py:121]()
*   `__pydantic_serializer__`: The `SchemaSerializer` instance from `pydantic-core`. [pydantic/main.py:142-142]()
*   `__pydantic_validator__`: The `SchemaValidator` instance from `pydantic-core`. [pydantic/main.py:143-143]()

**Sources**: [pydantic/main.py:119-158]()

## Abbreviations

*   **AD**: Annotated Dataclass (internal reference to Pydantic-enhanced dataclasses).
*   **JSON Schema**: The standard schema format generated via `GenerateJsonSchema`. [pydantic/json_schema.py:64-64]()
*   **PEP 440**: The Python versioning specification Pydantic follows. [pydantic/version.py:11-19]()
*   **V1 Namespace**: Refers to the legacy Pydantic V1 code maintained under `pydantic.v1`. [pydantic/main.py:53-53]()

**Sources**: [pydantic/version.py:1-20](), [pydantic/json_schema.py:1-10]()