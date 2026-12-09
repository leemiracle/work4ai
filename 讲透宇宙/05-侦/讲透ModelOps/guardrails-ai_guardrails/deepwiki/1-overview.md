<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



This document provides a high-level introduction to the Guardrails AI framework, explaining its purpose, core architecture, and key subsystems. It serves as the entry point for understanding how Guardrails enables reliable AI applications through validation and structured output generation.

For detailed implementation guides, see [Getting Started](#1.1). For in-depth architectural details, see [Architecture Overview](#1.2). For information about the validation engine, see [Core Validation System](#2).

---

## Purpose and Scope

Guardrails is a Python framework (version 0.7.2) that adds reliability to Large Language Model (LLM) applications by performing two primary functions:

1. **Input/Output Validation**: Detects, quantifies, and mitigates specific types of risks through validators that can be composed into Guards
2. **Structured Data Generation**: Converts unstructured LLM outputs into validated, typed data structures

The framework supports Python >=3.10 and integrates with multiple LLM providers including OpenAI, LiteLLM, HuggingFace, and Anthropic.

**Sources:** [pyproject.toml:1-49](), [README.md:25-30]()

---

## Core Concepts

### Guards

The `Guard` class is the central orchestration point that combines validators, manages LLM interactions, and enforces validation policies. Guards can be instantiated directly or created from schema definitions (RAIL, Pydantic models, or JSON Schema).

```python
# Basic guard creation
from guardrails import Guard
guard = Guard()

# Guard with validators
from guardrails.hub import RegexMatch
guard = Guard().use(RegexMatch, regex=r"\d{3}-\d{3}-\d{4}")

# Guard from Pydantic model
guard = Guard.for_pydantic(output_class=MyModel)
```

**Sources:** [README.md:69-89]()

### Validators

Validators are reusable validation components that check LLM inputs or outputs against specific criteria. Each validator implements a `validate()` method and can specify failure handling strategies through `OnFailAction` (exception, reask, fix, filter, noop, refrain).

The framework includes:
- **Hub Validators**: Pre-built validators from Guardrails Hub (e.g., `hub://guardrails/regex_match`)
- **Custom Validators**: User-defined validation logic registered with `@register_validator`

**Sources:** [README.md:56-126]()

### Execution Modes

Guardrails supports four execution patterns:
- **Synchronous**: `Guard.__call__()` for blocking execution
- **Asynchronous**: `AsyncGuard.__call__()` for async/await patterns
- **Synchronous Streaming**: `Guard.__call__(stream=True)` for incremental validation
- **Asynchronous Streaming**: `AsyncGuard.__call__(stream=True)` for async streaming

**Sources:** High-level system diagrams (Diagram 5)

---

## System Architecture

The following diagram shows how the major components of Guardrails interact, using actual code entity names from the codebase:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Commands<br/>guardrails.cli:cli"]
        PythonAPI["Python API<br/>Guard/AsyncGuard"]
        Server["Server API<br/>Flask REST"]
    end
    
    subgraph "Core Orchestration"
        GuardClass["Guard<br/>guardrails.guard.Guard"]
        AsyncGuardClass["AsyncGuard<br/>guardrails.async_guard.AsyncGuard"]
    end
    
    subgraph "Execution Layer"
        Runner["Runner<br/>guardrails.run.runner.Runner"]
        StreamRunner["StreamRunner<br/>guardrails.run.stream_runner.StreamRunner"]
        AsyncRunner["AsyncRunner<br/>guardrails.run.async_runner.AsyncRunner"]
        AsyncStreamRunner["AsyncStreamRunner<br/>guardrails.run.async_stream_runner"]
    end
    
    subgraph "Validation System"
        ValidatorRegistry["Validator Registry<br/>guardrails.validator_base"]
        ValidatorBase["ValidatorBase<br/>register_validator decorator"]
        HubValidators["Hub Validators<br/>guardrails.hub.*"]
    end
    
    subgraph "Schema Processing"
        RAILParser["RAIL Parser<br/>guardrails.rail.Rail"]
        PydanticParser["Pydantic Parser<br/>guardrails.utils.pydantic_utils"]
        ProcessedSchema["ProcessedSchema<br/>output_schema property"]
    end
    
    subgraph "LLM Integration"
        LiteLLMCallable["LiteLLMCallable<br/>guardrails.llm_providers"]
        OpenAICallable["OpenAICallable<br/>guardrails.llm_providers"]
        ArbitraryCallable["ArbitraryCallable<br/>guardrails.llm_providers"]
    end
    
    subgraph "Tracking & Config"
        History["History<br/>Call/Iteration objects"]
        RC["RC<br/>guardrails.settings.RC"]
        Context["Context<br/>guardrails.stores.context"]
    end
    
    CLI --> GuardClass
    PythonAPI --> GuardClass
    PythonAPI --> AsyncGuardClass
    Server --> GuardClass
    
    GuardClass --> Runner
    GuardClass --> StreamRunner
    AsyncGuardClass --> AsyncRunner
    AsyncGuardClass --> AsyncStreamRunner
    
    Runner --> ValidatorRegistry
    StreamRunner --> ValidatorRegistry
    AsyncRunner --> ValidatorRegistry
    
    ValidatorBase --> ValidatorRegistry
    HubValidators --> ValidatorRegistry
    
    GuardClass --> RAILParser
    GuardClass --> PydanticParser
    RAILParser --> ProcessedSchema
    PydanticParser --> ProcessedSchema
    
    Runner --> LiteLLMCallable
    Runner --> OpenAICallable
    Runner --> ArbitraryCallable
    
    GuardClass --> History
    Runner --> History
    GuardClass --> RC
    GuardClass --> Context
```

**Sources:** High-level system diagrams (Diagram 1), [pyproject.toml:116-117]()

---

## Key Components

### Guard and AsyncGuard Classes

The `Guard` class (and its async counterpart `AsyncGuard`) serves as the primary interface for validation. Located in the main module, it orchestrates:
- Schema initialization from various formats
- Validator composition and configuration
- LLM provider selection and invocation
- Execution runner instantiation
- History tracking and telemetry

**Key Methods:**
- `__call__()`: Main entry point for validation execution
- `use()`: Attach a single validator
- `use_many()`: Attach multiple validators
- `for_rail()`: Create Guard from RAIL specification
- `for_pydantic()`: Create Guard from Pydantic model
- `for_string()`: Create Guard for simple string validation

**Sources:** High-level system diagrams (Diagram 1), [README.md:69-162]()

### Validator Registry

The validator registry maintains a mapping of validator names to their implementations. Validators are registered using the `@register_validator` decorator and can be:
- Loaded from the Hub via `hub://` URIs
- Defined inline as custom validators
- Imported from site-packages after Hub installation

The registry supports dynamic imports through `guardrails.hub.__init__.py` which auto-discovers installed validators.

**Sources:** High-level system diagrams (Diagram 3)

### Runners

Four runner implementations handle different execution patterns:

| Runner Class | Location | Execution Mode | Streaming |
|-------------|----------|----------------|-----------|
| `Runner` | `guardrails.run.runner` | Synchronous | No |
| `AsyncRunner` | `guardrails.run.async_runner` | Asynchronous | No |
| `StreamRunner` | `guardrails.run.stream_runner` | Synchronous | Yes |
| `AsyncStreamRunner` | `guardrails.run.async_stream_runner` | Asynchronous | Yes |

Runners manage:
- LLM prompt construction and invocation
- Output parsing to structured format
- Validator execution across all applicable fields
- Reask loop coordination (up to `num_reasks` iterations)
- Result aggregation into `ValidationOutcome`

**Sources:** High-level system diagrams (Diagram 2, Diagram 5)

### Schema Processing Pipeline

The following diagram illustrates how different schema formats are unified into a common internal representation:

```mermaid
graph LR
    subgraph "Input Formats"
        RAILString["RAIL String/File<br/>.rail format"]
        PydanticModel["Pydantic BaseModel<br/>from pydantic import BaseModel"]
        StringDesc["String + Validators<br/>Guard.for_string()"]
        JSONSchema["JSON Schema Dict<br/>Standard JSON Schema"]
    end
    
    subgraph "Parsers"
        rail_string_to_schema["rail_string_to_schema()<br/>guardrails.utils.rail_utils"]
        pydantic_to_schema["pydantic_model_to_schema()<br/>guardrails.utils.pydantic_utils"]
        string_to_schema["primitive_to_schema()<br/>guardrails.utils.schema_utils"]
    end
    
    subgraph "Unified Schema"
        ProcessedSchemaObj["ProcessedSchema<br/>json_schema: dict<br/>validators: List<br/>validator_map: dict<br/>output_type: Type"]
    end
    
    subgraph "Output Formats"
        JSONSchemaOut["JSON Schema<br/>For validation"]
        OpenAITools["OpenAI Tools<br/>For function calling"]
        PromptSuffix["Prompt Suffixes<br/>complete_json_suffix_v2"]
    end
    
    RAILString --> rail_string_to_schema
    PydanticModel --> pydantic_to_schema
    StringDesc --> string_to_schema
    JSONSchema --> ProcessedSchemaObj
    
    rail_string_to_schema --> ProcessedSchemaObj
    pydantic_to_schema --> ProcessedSchemaObj
    string_to_schema --> ProcessedSchemaObj
    
    ProcessedSchemaObj --> JSONSchemaOut
    ProcessedSchemaObj --> OpenAITools
    ProcessedSchemaObj --> PromptSuffix
```

**Sources:** High-level system diagrams (Diagram 4), [README.md:131-162]()

### LLM Provider Integration

Guardrails abstracts LLM providers through a unified interface with implementations for:

- **LiteLLM**: `LiteLLMCallable` - Supports 100+ LLM providers through the LiteLLM library
- **OpenAI**: `OpenAICallable` - Direct OpenAI API integration
- **Manifest**: `ManifestCallable` - Integration with the Manifest ML library
- **Arbitrary**: `ArbitraryCallable` - Wrapper for any callable that returns text

Each provider implementation handles:
- API authentication and configuration
- Request formatting
- Response parsing
- Streaming support (where applicable)
- Error handling and retries

**Sources:** [pyproject.toml:19-29](), High-level system diagrams (Diagram 1)

---

## Validation Execution Lifecycle

The following sequence diagram shows how a validation request flows through the system using concrete class and method names:

```mermaid
sequenceDiagram
    participant User
    participant Guard["Guard.__call__()"]
    participant Runner["Runner.step()"]
    participant LLM["LiteLLMCallable.invoke()"]
    participant Validator["ValidatorBase.validate()"]
    participant History["Call.iterations"]
    
    User->>Guard: guard(llm_api, messages, ...)
    Guard->>Guard: _call_init()
    Note over Guard: Create Call object<br/>Initialize metadata
    
    Guard->>Runner: step(iteration_index)
    Note over Runner: iteration_index starts at 1
    
    loop "For each iteration (up to num_reasks)"
        Runner->>Runner: _prepare_msg_history()
        Runner->>LLM: invoke(prompt, **kwargs)
        LLM-->>Runner: LLM response
        
        Runner->>Runner: _parse_llm_output()
        Note over Runner: Convert to structured format
        
        loop "For each field with validators"
            Runner->>Validator: validate(value, metadata)
            Validator-->>Runner: ValidationResult
            Note over Validator: Pass/Fail/Reask
        end
        
        Runner->>Runner: _aggregate_validation_results()
        
        alt "All validations pass"
            Runner->>History: append(Iteration)
            Runner-->>Guard: ValidationOutcome
        else "Has failures with on_fail=reask"
            Runner->>History: append(Iteration)
            Runner->>Runner: _construct_reask_prompt()
            Note over Runner: Continue loop
        else "Has failures with other on_fail"
            Runner->>Runner: _apply_on_fail_action()
            Runner->>History: append(Iteration)
            Runner-->>Guard: ValidationOutcome
        end
    end
    
    Guard->>History: Call.history.push(call)
    Guard-->>User: Return ValidationOutcome
```

**Sources:** High-level system diagrams (Diagram 2)

---

## Configuration and Context Management

Guardrails uses a multi-layered configuration system:

### Configuration Sources

| Source | Location | Purpose | Priority |
|--------|----------|---------|----------|
| Environment Variables | System env | API keys, service URLs | Lowest |
| `.guardrailsrc` | `~/.guardrailsrc` | User preferences, tokens | Medium |
| Programmatic Settings | `settings.use_server`, etc. | Runtime configuration | Highest |

**Key Configuration Classes:**
- `RC` ([guardrails.settings.RC]()): Runtime configuration singleton managing `.guardrailsrc` file
- `Settings` ([guardrails.settings]()): Global settings object
- `Credentials` ([guardrails.settings]()): Deprecated wrapper for backwards compatibility

**Sources:** [guardrails/stores/context.py:1-78](), High-level system diagrams (Diagram 6)

### Context Management

Thread-safe state is maintained using Python's `contextvars` module:

- `GUARD_NAME_KEY`: Current guard identifier for telemetry
- `TRACER_KEY`: OpenTelemetry tracer instance
- `TRACER_CONTEXT_KEY`: OpenTelemetry context for span propagation
- `CALL_KWARGS_KEY`: LLM call parameters passed through the stack

**Key Functions:**
- `set_guard_name()` / `get_guard_name()`: Guard identification
- `set_tracer()` / `get_tracer()`: Telemetry tracer management
- `set_call_kwargs()` / `get_call_kwargs()`: Parameter passing

**Sources:** [guardrails/stores/context.py:8-78]()

---

## Hub Ecosystem

The Guardrails Hub provides a package ecosystem for validators:

```mermaid
graph TB
    subgraph "Remote Infrastructure"
        HubAPI["Hub API<br/>hub.api.guardrailsai.com"]
        Registry["Validator Registry<br/>Published packages"]
        Manifests["Validator Manifests<br/>Metadata + exports"]
    end
    
    subgraph "Local CLI Operations"
        ConfigureCmd["guardrails configure<br/>Set token"]
        InstallCmd["guardrails hub install<br/>hub://org/validator"]
        ListCmd["guardrails hub list<br/>Show installed"]
        UninstallCmd["guardrails hub uninstall"]
    end
    
    subgraph "Local Storage"
        RCFile[".guardrailsrc<br/>Token storage"]
        SitePackages["site-packages/<br/>Installed validators"]
        HubInit["guardrails/hub/__init__.py<br/>Dynamic imports"]
    end
    
    subgraph "Runtime"
        GuardUse["Guard.use()<br/>Validator instantiation"]
        ValidatorCache["Validator Registry<br/>In-memory cache"]
    end
    
    ConfigureCmd --> RCFile
    InstallCmd --> HubAPI
    HubAPI --> Manifests
    Manifests --> InstallCmd
    InstallCmd --> SitePackages
    SitePackages --> HubInit
    
    RCFile -.-> InstallCmd
    HubInit --> ValidatorCache
    GuardUse --> ValidatorCache
    
    ListCmd --> SitePackages
    UninstallCmd --> SitePackages
```

**Hub Operations:**
1. **Installation**: `guardrails hub install hub://namespace/validator` fetches manifests and installs via pip
2. **Discovery**: `guardrails hub list` shows locally installed validators
3. **Usage**: `from guardrails.hub import ValidatorName` imports installed validators
4. **Removal**: `guardrails hub uninstall hub://namespace/validator` removes package

**Sources:** [README.md:58-68](), High-level system diagrams (Diagram 3)

---

## Deployment Modes

### Embedded Library Mode

Guardrails runs as an imported Python library with synchronous or asynchronous execution:

```python
from guardrails import Guard
import openai

guard = Guard.for_pydantic(output_class=MyModel)
result = guard(llm_api=openai.completions.create, engine="gpt-4")
```

### Server Mode

Guardrails can be deployed as a standalone Flask service:

```bash
guardrails start --config=./config.py
```

Server mode provides:
- REST API endpoints for guard execution
- OpenAI-compatible API routes at `/guards/{guard_name}/openai/v1/`
- Centralized guard configuration and management

**Client Usage:**
```python
import guardrails as gr
gr.settings.use_server = True
guard = gr.Guard(name='my-guard')
```

**Sources:** [README.md:172-208]()

---

## Dependencies and Integration

### Core Dependencies

From [pyproject.toml:17-49]():

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `pydantic` | >=2.0.0, <3.0 | Schema validation and type system |
| `openai` | >=1.30.1, <2.0.0 | OpenAI API integration |
| `litellm` | >=1.37.14, <2.0.0 | Multi-provider LLM support |
| `lxml` | >=4.9.3, <7.0.0 | RAIL XML parsing |
| `typer` | >=0.9.0, <0.20 | CLI framework |
| `tenacity` | >=8.1.0, <10.0.0 | Retry logic |
| `opentelemetry-sdk` | >=1.24.0, <2.0.0 | Observability and tracing |
| `langchain-core` | >=1.0.0, <2.0 | LangChain integration |
| `tiktoken` | >=0.5.1, <1.0.0 | Token counting |

### Optional Dependencies

- `dev`: Testing and development tools (pytest, ruff, pyright)
- `sql`: SQL validation support (sqlalchemy, sqlglot)
- `vectordb`: Vector database support (faiss-cpu)
- `huggingface`: HuggingFace model support (transformers, torch)
- `api`: Guardrails Server deployment (guardrails-api, boto3)
- `anthropic`: Anthropic API integration
- `docs`: Documentation building (mkdocs, mkdocstrings)

**Sources:** [pyproject.toml:51-114]()

---

## Testing and Quality Assurance

The project maintains comprehensive CI/CD pipelines:

### CI Workflows

From [.github/workflows/ci.yml:1-156]():

1. **LicenseChecks**: Validates dependency licenses using `liccheck`
2. **Linting**: Runs `ruff` for code style enforcement
3. **Typing**: Runs `pyright` for static type checking
4. **Pytests**: Executes test suite with coverage reporting to Codecov

All workflows run on Python 3.10, 3.11, 3.12, and 3.13.

### CLI Compatibility Testing

From [.github/workflows/cli-compatibility.yml:1-80]():

Tests CLI commands across:
- Python versions: 3.10, 3.11, 3.12, 3.13
- Typer versions: 0.16.0, 0.17.0, 0.18.0, 0.19.2
- Click versions: 8.1.0, 8.2.0

Validated commands: `configure`, `validate`, `hub install/list/uninstall`

### Example Validation

From [.github/workflows/examples_check.yml:1-71]():

Daily cron job executes 23 example notebooks to ensure examples remain functional with latest dependencies.

**Sources:** [.github/workflows/ci.yml:1-156](), [.github/workflows/cli-compatibility.yml:1-80](), [.github/workflows/examples_check.yml:1-71]()

---

## Related Documentation

- [Getting Started](#1.1): Installation and first Guard implementation
- [Architecture Overview](#1.2): Detailed architectural patterns
- [Core Validation System](#2): Deep dive into validation engine
- [Schema System](#3): RAIL, Pydantic, and JSON Schema usage
- [Guardrails Hub Ecosystem](#4): Hub validators and custom validator creation
- [CLI and Server](#5): Command-line interface and server deployment
- [API Reference](#9): Auto-generated API documentation

---

