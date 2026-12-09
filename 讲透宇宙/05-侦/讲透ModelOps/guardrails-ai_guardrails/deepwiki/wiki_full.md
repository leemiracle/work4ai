# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/classes/__init__.py](guardrails/classes/__init__.py)
- [guardrails/classes/credentials.py](guardrails/classes/credentials.py)
- [guardrails/cli/configure.py](guardrails/cli/configure.py)
- [guardrails/cli/server/__init__.py](guardrails/cli/server/__init__.py)
- [guardrails/cli/server/hub_client.py](guardrails/cli/server/hub_client.py)
- [guardrails/cli/server/module_manifest.py](guardrails/cli/server/module_manifest.py)
- [guardrails/hub_token/token.py](guardrails/hub_token/token.py)
- [guardrails/remote_inference/remote_inference.py](guardrails/remote_inference/remote_inference.py)
- [tests/unit_tests/cli/test_configure.py](tests/unit_tests/cli/test_configure.py)

</details>



This page guides you through installing Guardrails, configuring it with the Hub, and creating your first Guard to validate LLM outputs. By the end, you will understand how to install validators from the Guardrails Hub and apply them to validate text.

For deploying Guardrails as a standalone server, see [Guardrails Server](#5.3). For detailed architecture concepts, see [Architecture Overview](#1.2). For comprehensive Guard configuration options, see [Guard and AsyncGuard](#2.1).

## Prerequisites

Guardrails requires:
- Python 3.9 or greater
- pip package manager
- Internet connection to access Guardrails Hub

Sources: [README.md:46-50]()

## Installation

Install the `guardrails-ai` package via pip:

```bash
pip install guardrails-ai
```

This installs:
- The `guardrails` Python package containing the `Guard` class and core validation engine
- The `guardrails` CLI for hub management and server operations
- Core dependencies including Pydantic, LiteLLM, and OpenTelemetry integrations

Sources: [README.md:46-50](), [docs/getting_started/quickstart.md:13-17]()

### Alternative Installation Methods

| Method | Command | Use Case |
|--------|---------|----------|
| Specific Version | `pip install guardrails-ai==0.5.0a13` | Pin to a specific release |
| From GitHub | `pip install git+https://github.com/guardrails-ai/guardrails.git@main` | Use unreleased features from a branch |
| JavaScript | `npm i @guardrails-ai/core` | Node.js integration (requires Python backend) |

Sources: [docs/getting_started/quickstart.md:147-205]()

## Configuration Workflow

**Diagram: Initial Setup Flow**

```mermaid
flowchart TD
    Install["pip install guardrails-ai"]
    GetKey["Get API Key from<br/>hub.guardrailsai.com/keys"]
    Configure["guardrails configure"]
    InstallValidator["guardrails hub install<br/>hub://namespace/validator"]
    CreateGuard["Create Guard()<br/>in Python code"]
    
    Install --> GetKey
    GetKey --> Configure
    Configure --> InstallValidator
    InstallValidator --> CreateGuard
    
    Configure --> RCFile["~/.guardrailsrc<br/>Stores token + settings"]
    InstallValidator --> SitePackages["site-packages/<br/>Installed validator modules"]
```

Sources: [README.md:58-68](), [docs/getting_started/quickstart.md:19-43](), [docs/getting_started/guardrails_server.md:16-21]()

### Step 1: Generate Hub API Key

Navigate to [https://hub.guardrailsai.com/keys](https://hub.guardrailsai.com/keys) and generate a free API key. This key authenticates your CLI to install validators from the Guardrails Hub.

Sources: [docs/getting_started/quickstart.md:19-20]()

### Step 2: Configure the CLI

Run the configuration command:

```bash
guardrails configure
```

The CLI will prompt for three settings:

| Prompt | Purpose | Default |
|--------|---------|---------|
| Enable metrics reporting | Anonymous usage telemetry | Enabled |
| Enable remote inferencing | Use hosted inference for ML-based validators | Enabled |
| API Key | Hub authentication token | (Required) |

The configuration is persisted to `~/.guardrailsrc`. The `RC` class in [guardrails/cli/guardrails_rc.py]() manages this file.

**Headless Configuration:**

```bash
guardrails configure --token <your_token> --enable-metrics --enable-remote-inferencing
```

Sources: [docs/getting_started/quickstart.md:22-35](), [docs/cli.md:22-36](), [README.md:58-63]()

### Step 3: Install Validators from Hub

Validators are installed using Hub URIs with the format `hub://namespace/validator_name`:

```bash
guardrails hub install hub://guardrails/regex_match
```

This command:
1. Fetches the validator manifest from the Hub API
2. Downloads the validator package from PyPI
3. Installs it into your Python environment's `site-packages`
4. Runs any post-install scripts (e.g., downloading ML models)

The `HubTelemetry` class in [guardrails/hub/install.py]() manages the installation lifecycle.

Sources: [docs/getting_started/quickstart.md:37-42](), [README.md:64-68](), [docs/cli.md:97-113]()

## Creating Your First Guard

**Diagram: Guard Creation and Execution Flow**

```mermaid
flowchart LR
    Import["from guardrails import Guard<br/>from guardrails.hub import RegexMatch"]
    Create["guard = Guard().use(<br/>  RegexMatch(regex=pattern))"]
    Validate["guard.validate(text)"]
    
    Import --> Create
    Create --> Validate
    
    Validate --> ValidationOutcome["ValidationOutcome<br/>validated_output<br/>validation_passed"]
    
    Create -.-> Registry["validators_registry<br/>Dict[str, Validator]"]
    Validate -.-> Runner["Runner.run()<br/>Executes validation"]
```

Sources: [README.md:71-89](), [docs/getting_started/quickstart.md:44-68]()

### Basic Validation Example

After installing a validator, import it from `guardrails.hub` and attach it to a `Guard`:

```python
from guardrails import Guard
from guardrails.hub import RegexMatch

# Create Guard with regex validator
guard = Guard().use(
    RegexMatch(regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}")
)

# Validate passing input
result = guard.validate("123-456-7890")
print(result.validation_passed)  # True

# Validate failing input
result = guard.validate("invalid-phone")
print(result.validation_passed)  # False
```

The `Guard.use()` method in [guardrails/guard.py]() adds validators to the internal validation pipeline. The `validate()` method returns a `ValidationOutcome` object containing the validated output and status.

Sources: [README.md:71-89](), [docs/getting_started/quickstart.md:44-68]()

### Configuring Failure Behavior

Validators support different failure handling strategies via the `on_fail` parameter:

```python
from guardrails import Guard, OnFailAction
from guardrails.hub import RegexMatch

guard = Guard().use(
    RegexMatch(
        regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}",
        on_fail=OnFailAction.EXCEPTION
    )
)

try:
    guard.validate("invalid-phone")
except Exception as e:
    print(e)  # Raises validation exception
```

| OnFailAction | Behavior |
|--------------|----------|
| `EXCEPTION` | Raises `ValidationError` on failure |
| `FIX` | Applies validator's fix value |
| `REASK` | Triggers re-asking loop with LLM |
| `FILTER` | Removes invalid portions |
| `NOOP` | Continues without modification |

The `OnFailAction` enum is defined in [guardrails/classes/validation/validation_result.py](). For detailed behavior, see [Validator On-Fail Actions](#2.2).

Sources: [README.md:71-89](), [docs/getting_started/quickstart.md:44-68]()

### Composing Multiple Validators

Use `use_many()` to apply multiple validators in sequence:

```bash
# Install validators
guardrails hub install hub://guardrails/competitor_check
guardrails hub install hub://guardrails/toxic_language
```

```python
from guardrails import Guard, OnFailAction
from guardrails.hub import CompetitorCheck, ToxicLanguage

guard = Guard().use_many(
    CompetitorCheck(
        ["Apple", "Microsoft", "Google"],
        on_fail=OnFailAction.EXCEPTION
    ),
    ToxicLanguage(
        threshold=0.5,
        validation_method="sentence",
        on_fail=OnFailAction.EXCEPTION
    )
)

# Both validators must pass
guard.validate("This is great advice.")  # Passes

# Either validator failing causes overall failure
try:
    guard.validate("Shut up! Apple released a new iPhone.")
except Exception as e:
    print(e)  # Reports both failures
```

Validators execute sequentially through the `Runner` class in [guardrails/run/runner.py]().

Sources: [README.md:90-126](), [docs/getting_started/quickstart.md:69-96]()

## Understanding Guard Execution

**Diagram: Guard.validate() Execution Path**

```mermaid
flowchart TD
    Validate["guard.validate(value)"]
    
    Validate --> ValidateCall["_validate()<br/>in Guard class"]
    ValidateCall --> RunnerInit["Runner.run()"]
    
    RunnerInit --> ValidatorLoop["For each validator<br/>in sequence"]
    ValidatorLoop --> ValidatorRun["validator.validate(value)"]
    
    ValidatorRun --> PassResult{"PassResult<br/>or FailResult?"}
    PassResult -->|Pass| NextValidator["Next validator"]
    PassResult -->|Fail| OnFailHandler["Apply on_fail strategy"]
    
    OnFailHandler --> CheckReask{"on_fail ==<br/>REASK?"}
    CheckReask -->|Yes| ReaskLoop["Store ReAsk<br/>for LLM retry"]
    CheckReask -->|No| ApplyFix["Apply FIX/FILTER/etc"]
    
    NextValidator --> MoreValidators{"More<br/>validators?"}
    MoreValidators -->|Yes| ValidatorLoop
    MoreValidators -->|No| BuildOutcome["Build ValidationOutcome"]
    
    ApplyFix --> MoreValidators
    ReaskLoop --> BuildOutcome
    
    BuildOutcome --> Return["Return ValidationOutcome"]
```

Sources: [guardrails/guard.py](), [guardrails/run/runner.py]()

### ValidationOutcome Structure

The `validate()` method returns a `ValidationOutcome` object:

```python
result = guard.validate("some text")

# Key attributes
result.validation_passed  # bool: Overall pass/fail
result.validated_output   # str/dict: Validated (possibly fixed) output
result.error_spans_in_output  # List of error locations
```

The `ValidationOutcome` class in [guardrails/classes/validation_outcome.py]() aggregates results from all validators in the pipeline.

Sources: [guardrails/classes/validation_outcome.py]()

## Structured Data Generation

Guardrails can enforce structured output from LLMs using Pydantic models:

```python
from pydantic import BaseModel, Field
from guardrails import Guard

class Pet(BaseModel):
    pet_type: str = Field(description="Species of pet")
    name: str = Field(description="a unique pet name")

# Create Guard from Pydantic model
guard = Guard.for_pydantic(output_class=Pet)

# Call LLM with structured output
result = guard(
    model="gpt-3.5-turbo",
    messages=[{
        "role": "user",
        "content": "What kind of pet should I get and what should I name it?"
    }]
)

print(result.validated_output)
# Output: {"pet_type": "dog", "name": "Buddy"}
```

The `Guard.for_pydantic()` factory method in [guardrails/guard.py]() creates a Guard configured to validate against the Pydantic schema. Under the hood:
- For function-calling LLMs: Uses OpenAI function calling format
- For other LLMs: Injects JSON schema into the prompt

For detailed schema handling, see [Schema Overview](#3.1) and [Pydantic Integration](#3.3).

Sources: [README.md:128-170](), [docs/getting_started/quickstart.md:98-146]()

## CLI Command Reference

**Common CLI Commands:**

| Command | Purpose | Example |
|---------|---------|---------|
| `configure` | Set up Hub credentials | `guardrails configure` |
| `hub install` | Install validator | `guardrails hub install hub://guardrails/regex_match` |
| `hub uninstall` | Remove validator | `guardrails hub uninstall hub://guardrails/regex_match` |
| `create` | Generate server config | `guardrails create --validators hub://guardrails/two_words` |
| `start` | Launch Guardrails server | `guardrails start --config config.py` |
| `validate` | CLI-based validation | `guardrails validate spec.rail "output text"` |

For complete CLI documentation, see [CLI Commands](#5.1).

Sources: [docs/cli.md:1-202]()

## Common Issues and Troubleshooting

### Unauthorized Error During Install

If `guardrails hub install` returns "Unauthorized":
1. Verify your API key at [https://hub.guardrailsai.com/keys](https://hub.guardrailsai.com/keys)
2. Reconfigure: `guardrails configure --token <new_token>`
3. Check `~/.guardrailsrc` contains the correct token

Sources: [docs/faq.md:3-17]()

### Windows PowerShell Token Paste Issue

On Windows PowerShell, use **right-click to paste** the API token instead of `Ctrl+V`, which may insert caret characters.

Sources: [docs/faq.md:118-124]()

### PromptCallableException

This error occurs when calling an LLM through a Guard. Common causes:
- Missing or invalid LLM API key
- Unsupported arguments passed to LLM API
- LLM API service downtime
- Custom LLM callable with incorrect signature

Verify the LLM works independently before debugging Guard integration.

Sources: [docs/faq.md:19-33]()

### Distutils Import Error (Python ≤3.11 with CUDA)

If installing validators with ML models on CUDA devices in Python 3.11:

```bash
export SETUPTOOLS_USE_DISTUTILS="stdlib"
```

Sources: [docs/faq.md:133-153]()

## Next Steps

After completing this guide, explore:

- **[Architecture Overview](#1.2)**: Understand the core components and data flow
- **[Guard and AsyncGuard](#2.1)**: Learn advanced Guard configuration and async usage
- **[Validators and Validation Pipeline](#2.2)**: Deep dive into validator mechanics
- **[Guardrails Hub Ecosystem](#4)**: Browse available validators and create custom ones
- **[Guardrails Server](#5.3)**: Deploy Guardrails as a standalone service with OpenAI-compatible endpoints
- **[Common Use Cases](#6.1)**: See practical examples for entity extraction, PII detection, etc.

## Quick Reference Card

```mermaid
flowchart LR
    subgraph "Setup (One Time)"
        S1["pip install<br/>guardrails-ai"]
        S2["guardrails<br/>configure"]
        S3["guardrails hub install<br/>hub://namespace/validator"]
    end
    
    subgraph "Development Loop"
        D1["from guardrails.hub<br/>import ValidatorName"]
        D2["guard = Guard().use(<br/>ValidatorName())"]
        D3["result = guard.validate(text)"]
        D4["Check result.validation_passed"]
    end
    
    S1 --> S2 --> S3 --> D1 --> D2 --> D3 --> D4
    D4 -.-> D2
```

Sources: All sections above

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the Guardrails architecture, explaining how the core components interact to provide LLM output validation and structured data generation. It covers the orchestration layer (`Guard`/`AsyncGuard`), the validator execution system, the runner pipeline, and schema processing.

For detailed information about specific components:
- Guard initialization and configuration patterns: see [Guard and AsyncGuard](#2.1)
- Validator implementation details: see [Validators and Validation Pipeline](#2.2)
- Schema definition approaches: see [Schema System](#3)
- CLI tools and server deployment: see [CLI and Server](#5)

## System Architecture Overview

The Guardrails framework consists of six major architectural layers:

### High-Level System Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>configure, create, hub, validate"]
        API["Python API<br/>Guard, AsyncGuard"]
        Server["Guardrails Server<br/>Flask REST API"]
    end
    
    subgraph "Core Validation Engine"
        Guard["Guard Class<br/>guardrails/guard.py:103"]
        Validator["Validator System<br/>guardrails/validator_base.py:94"]
        Runner["Execution Runners<br/>Runner, StreamRunner, Async"]
        History["History Tracking<br/>Call, Iteration, Outcomes"]
    end
    
    subgraph "Schema & Type System"
        RAIL["RAIL Spec Parser<br/>rail_file_to_schema()"]
        Pydantic["Pydantic Integration<br/>pydantic_model_to_schema()"]
        TypeRegistry["Type Registry<br/>SimpleTypes + RailTypes"]
        JSONSchema["JSON Schema<br/>Conversion utilities"]
    end
    
    subgraph "LLM Integration Layer"
        Providers["LLM Providers<br/>OpenAI, LiteLLM, HuggingFace"]
        Streaming["Streaming Support<br/>Chunk validation"]
        FunctionCall["Function Calling<br/>Tool integration"]
    end
    
    subgraph "Validator Hub System"
        HubCLI["Hub CLI<br/>install, uninstall, list"]
        HubClient["Hub API Client<br/>Manifest fetching"]
        PackageService["Package Service<br/>pip integration"]
        LocalCache["Local Validator Cache<br/>~/.guardrails/"]
    end
    
    subgraph "Configuration & Telemetry"
        RC["Runtime Config<br/>.guardrailsrc"]
        Telemetry["OpenTelemetry<br/>Tracing & metrics"]
        Context["Context Management<br/>Guard names, tracers"]
    end
    
    CLI --> Guard
    API --> Guard
    Server --> Guard
    
    Guard --> Validator
    Guard --> Runner
    Guard --> History
    Guard --> Providers
    
    Validator --> TypeRegistry
    Runner --> Streaming
    Runner --> History
    
    Guard --> RAIL
    Guard --> Pydantic
    RAIL --> JSONSchema
    Pydantic --> JSONSchema
    
    Providers --> FunctionCall
    
    HubCLI --> HubClient
    HubCLI --> PackageService
    HubClient --> LocalCache
    PackageService --> LocalCache
    LocalCache --> Validator
    
    Guard --> RC
    Guard --> Telemetry
    Telemetry --> Context
    
    CLI --> RC
    CLI --> HubCLI
```

**Sources:** [guardrails/guard.py:103-1005](), [guardrails/validator_base.py:94-533](), [guardrails/run/runner.py:40-526](), [guardrails/schema/rail_schema.py](), [guardrails/schema/pydantic_schema.py](), [guardrails/llm_providers.py]()

### Core Component Interactions

```mermaid
graph TB
    subgraph "Guard Initialization"
        GuardInit["Guard.__init__()<br/>guardrails/guard.py:130"]
        FillValidatorMap["_fill_validator_map()<br/>line 331"]
        FillValidators["_fill_validators()<br/>line 357"]
    end
    
    subgraph "Execution Path"
        GuardCall["Guard.__call__()<br/>line 882"]
        GuardExecute["Guard._execute()<br/>line 689"]
        GuardExec["Guard._exec()<br/>line 814"]
    end
    
    subgraph "Runner Selection"
        RunnerClass["Runner<br/>guardrails/run/runner.py:40"]
        StreamRunnerClass["StreamRunner<br/>guardrails/run/stream_runner.py:23"]
        AsyncRunnerClass["AsyncRunner<br/>guardrails/run/async_runner.py:29"]
        AsyncStreamRunnerClass["AsyncStreamRunner<br/>guardrails/run/async_stream_runner.py:36"]
    end
    
    subgraph "Schema Processing"
        ProcessedSchema["ProcessedSchema<br/>json_schema + validators"]
        RailParser["rail_file_to_schema()"]
        PydanticParser["pydantic_model_to_schema()"]
        PrimitiveParser["primitive_to_schema()"]
    end
    
    subgraph "Validator System"
        ValidatorBase["Validator<br/>guardrails/validator_base.py:94"]
        ValidatorsRegistry["validators_registry<br/>line 536"]
        ValidatorMap["ValidatorMap<br/>Dict[str, List[Validator]]"]
    end
    
    subgraph "LLM Providers"
        GetLLMAsk["get_llm_ask()<br/>guardrails/llm_providers.py:506"]
        LiteLLMCallable["LiteLLMCallable<br/>line 146"]
        ArbitraryCallable["ArbitraryCallable<br/>line 435"]
    end
    
    GuardInit --> ProcessedSchema
    ProcessedSchema --> FillValidatorMap
    FillValidatorMap --> ValidatorMap
    FillValidators --> ValidatorBase
    
    GuardCall --> GuardExecute
    GuardExecute --> FillValidatorMap
    GuardExecute --> FillValidators
    GuardExecute --> GuardExec
    
    GuardExec --> RunnerClass
    GuardExec --> StreamRunnerClass
    
    AsyncRunnerClass -.async.-> RunnerClass
    AsyncStreamRunnerClass -.async.-> StreamRunnerClass
    
    RunnerClass --> ValidatorMap
    RunnerClass --> GetLLMAsk
    
    RailParser --> ProcessedSchema
    PydanticParser --> ProcessedSchema
    PrimitiveParser --> ProcessedSchema
    
    ValidatorsRegistry --> ValidatorBase
    ValidatorMap --> ValidatorBase
    
    GetLLMAsk --> LiteLLMCallable
    GetLLMAsk --> ArbitraryCallable
```

**Sources:** [guardrails/guard.py:130-878](), [guardrails/run/runner.py:40-526](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_runner.py:29-379](), [guardrails/validator_base.py:94-621](), [guardrails/llm_providers.py:146-579]()

### Guard Orchestration Layer

The `Guard` class serves as the primary entry point and orchestrator for all validation operations. It is responsible for:

- **Initialization and Configuration**: The `Guard.__init__()` method [guardrails/guard.py:129-243]() accepts validator references and an output schema (JSON Schema format), initializing internal state including `_validator_map`, `_validators`, `_output_type`, and execution options.

- **Factory Methods**: Multiple class methods provide different initialization patterns:
  - `Guard.for_rail()` [guardrails/guard.py:418-464]() - Initialize from RAIL XML files
  - `Guard.for_pydantic()` [guardrails/guard.py:537-610]() - Initialize from Pydantic models
  - `Guard.for_string()` [guardrails/guard.py:627-686]() - Initialize for string validation

- **Execution Coordination**: The `Guard.__call__()` method [guardrails/guard.py:881-931]() orchestrates the full validation pipeline, delegating to `Guard._execute()` [guardrails/guard.py:688-811]() which handles metadata verification, context setup, and runner selection.

The `AsyncGuard` class [guardrails/async_guard.py:48-498]() extends `Guard` to support asynchronous LLM APIs, overriding key methods to use `async`/`await` patterns.

**Sources:** [guardrails/guard.py:102-1005](), [guardrails/async_guard.py:48-498]()

### Validator System

The validator system is built around a registry-based architecture:

```mermaid
graph LR
    subgraph "Validator Registration"
        RegisterDecorator["@register_validator()<br/>validator_base.py:552-592"]
        ValidatorsRegistry["validators_registry<br/>Dict[str, Type[Validator]]<br/>line 536"]
        TypesToValidators["types_to_validators<br/>defaultdict[str, List[str]]<br/>line 537"]
    end
    
    subgraph "Validator Base"
        ValidatorClass["Validator base class<br/>line 94-533"]
        ValidateMethod["validate(value, metadata)<br/>line 234-242"]
        ValidateStreamMethod["validate_stream(chunk, metadata)<br/>line 292-367"]
        OnFailDescriptor["on_fail_descriptor<br/>OnFailAction enum<br/>line 135"]
    end
    
    subgraph "Validator Lifecycle"
        ParseValidatorRef["parse_validator_reference()<br/>utils/validator_utils.py"]
        GetValidatorClass["get_validator_class()<br/>validator_base.py:606-621"]
        ValidatorInit["Validator.__init__()<br/>line 104-165"]
    end
    
    subgraph "Validation Execution"
        ValidatorService["validator_service.validate()"]
        ValidationResult["ValidationResult<br/>PassResult | FailResult"]
        ErrorSpan["ErrorSpan<br/>start, end, reason"]
    end
    
    RegisterDecorator --> ValidatorsRegistry
    RegisterDecorator --> TypesToValidators
    ValidatorsRegistry --> GetValidatorClass
    GetValidatorClass --> ValidatorInit
    ParseValidatorRef --> ValidatorInit
    ValidatorInit --> ValidatorClass
    
    ValidatorClass --> ValidateMethod
    ValidatorClass --> ValidateStreamMethod
    ValidatorClass --> OnFailDescriptor
    
    ValidateMethod --> ValidationResult
    ValidateStreamMethod --> ValidationResult
    ValidationResult --> ErrorSpan
    ValidatorService --> ValidateMethod
```

**Key Classes and Functions:**

- **`Validator` base class** [guardrails/validator_base.py:94-533](): Abstract base for all validators with `validate()` and `validate_stream()` methods
- **`validators_registry`** [guardrails/validator_base.py:536](): Global dictionary mapping validator names to validator classes
- **`@register_validator` decorator** [guardrails/validator_base.py:552-592](): Registers validators with specific data types
- **`ValidationResult`** types [guardrails/classes/validation/validation_result.py](): `PassResult` or `FailResult` with optional `ErrorSpan` objects

**Sources:** [guardrails/validator_base.py:94-621]()

### Runner Execution Engine

The Runner subsystem executes the validation pipeline in different modes:

```mermaid
graph TB
    subgraph "Runner Types"
        RunnerClass["Runner<br/>run/runner.py:40-526"]
        StreamRunnerClass["StreamRunner<br/>run/stream_runner.py:23-336"]
        AsyncRunnerClass["AsyncRunner<br/>run/async_runner.py:29-379"]
        AsyncStreamRunnerClass["AsyncStreamRunner<br/>run/async_stream_runner.py:36-341"]
    end
    
    subgraph "Execution Flow"
        RunnerCall["Runner.__call__(call_log, prompt_params)<br/>line 143-201"]
        RunnerStep["Runner.step(index, output_schema, call_log)<br/>line 205-285"]
        Prepare["prepare(call_log, messages)<br/>line 378-401"]
        Call["call(messages, api, output)<br/>line 405-434"]
        Parse["parse(output, output_schema)<br/>line 436-441"]
        Validate["validate(iteration, parsed_output)<br/>line 444-480"]
        Introspect["introspect(validated_output)<br/>line 482-491"]
    end
    
    subgraph "Iteration Management"
        DoLoop["do_loop(attempt_number, reasks)<br/>line 493-497"]
        PrepareToLoop["prepare_to_loop(reasks, output_schema)<br/>line 499-525"]
        NumReasks["num_reasks: int<br/>Maximum reask attempts"]
    end
    
    subgraph "History Tracking"
        CallLog["Call object<br/>classes/history/call.py"]
        Iteration["Iteration object<br/>classes/history/iteration.py"]
        Inputs["Inputs<br/>llm_api, messages, prompt_params"]
        Outputs["Outputs<br/>raw_output, parsed_output, validated_output"]
    end
    
    RunnerCall --> RunnerStep
    RunnerStep --> Prepare
    RunnerStep --> Call
    RunnerStep --> Parse
    RunnerStep --> Validate
    RunnerStep --> Introspect
    
    RunnerStep --> Iteration
    Iteration --> Inputs
    Iteration --> Outputs
    RunnerCall --> CallLog
    CallLog --> Iteration
    
    Introspect --> DoLoop
    DoLoop --> PrepareToLoop
    PrepareToLoop --> RunnerStep
    NumReasks --> DoLoop
```

**Core Execution Methods:**

1. **`Runner.__call__()`** [guardrails/run/runner.py:143-201](): Main execution loop that calls `step()` up to `num_reasks + 1` times
2. **`Runner.step()`** [guardrails/run/runner.py:205-285](): Executes a single validation iteration:
   - `prepare()` - Format messages and run input validation
   - `call()` - Invoke LLM API
   - `parse()` - Parse LLM output to expected type
   - `validate()` - Run validators on parsed output
   - `introspect()` - Check for reask conditions
3. **`Runner.do_loop()`** [guardrails/run/runner.py:493-497](): Determines if another iteration is needed
4. **`Runner.prepare_to_loop()`** [guardrails/run/runner.py:499-525](): Prepares schema and messages for reasking

**Streaming Variants:**

- **`StreamRunner`** [guardrails/run/stream_runner.py:23-336](): Processes streaming LLM responses chunk-by-chunk
- **`AsyncStreamRunner`** [guardrails/run/async_stream_runner.py:36-341](): Async variant with `ContextVar` support for thread-safe chunk accumulation

**Sources:** [guardrails/run/runner.py:40-526](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_runner.py:29-379](), [guardrails/run/async_stream_runner.py:36-341]()

## Validation Execution Flow

The following diagram illustrates the complete data flow from Guard initialization through validation:

```mermaid
sequenceDiagram
    participant User
    participant Guard["Guard<br/>(guard.py)"]
    participant Runner["Runner<br/>(runner.py)"]
    participant LLM["LLM API<br/>(via PromptCallable)"]
    participant ValidatorService["validator_service"]
    participant Validator["Validator instances"]
    
    User->>Guard: guard(llm_api, messages=..., num_reasks=1)
    Guard->>Guard: _fill_validator_map()<br/>_fill_validators()
    Guard->>Guard: _execute()
    Guard->>Guard: _exec()
    Guard->>Runner: Runner(output_schema, validation_map, ...)
    Guard->>Runner: runner(call_log, prompt_params)
    
    loop for each reask attempt (0 to num_reasks)
        Runner->>Runner: step(index, output_schema, call_log)
        Runner->>Runner: prepare(messages)
        Note over Runner: Input validation on messages
        Runner->>LLM: call(messages, api)
        LLM-->>Runner: LLMResponse(output)
        Runner->>Runner: parse(output, output_schema)
        Note over Runner: Parse JSON/string output
        Runner->>ValidatorService: validate(parsed_output, validator_map)
        ValidatorService->>Validator: validator.validate(value, metadata)
        Validator-->>ValidatorService: ValidationResult (Pass/Fail)
        ValidatorService->>ValidatorService: post_process_validation()
        ValidatorService-->>Runner: validated_output
        Runner->>Runner: introspect(validated_output)
        Note over Runner: Check for ReAsk objects
        
        alt has reasks and attempt < num_reasks
            Runner->>Runner: prepare_to_loop(reasks)
            Note over Runner: Prepare reask messages/schema
        else no reasks or exhausted attempts
            Runner-->>Guard: Call with iterations
        end
    end
    
    Guard->>Guard: ValidationOutcome.from_guard_history(call)
    Guard-->>User: ValidationOutcome(validated_output, ...)
```

**Key Steps:**

1. **Guard Setup** [guardrails/guard.py:688-811](): `_fill_validator_map()` instantiates validators from references, `_fill_validators()` flattens them into a list
2. **Runner Initialization** [guardrails/guard.py:813-878](): Creates `Runner` or `StreamRunner` based on `stream` kwarg
3. **Iteration Loop** [guardrails/run/runner.py:143-201](): Executes up to `num_reasks + 1` iterations
4. **LLM Call** [guardrails/run/runner.py:405-434](): Invokes `PromptCallableBase` wrapper around LLM API
5. **Validation** [guardrails/run/runner.py:444-480](): Calls `validator_service.validate()` which iterates through `validator_map`
6. **Introspection** [guardrails/run/runner.py:482-491](): Uses `introspect()` from [guardrails/actions/reask.py]() to detect `ReAsk` objects
7. **Outcome Generation** [guardrails/guard.py:878](): Constructs `ValidationOutcome` from final `Call` history

**Sources:** [guardrails/guard.py:688-878](), [guardrails/run/runner.py:143-480]()

## Schema Processing Pipeline

Guardrails supports three schema input formats that are transformed into a unified internal representation:

```mermaid
graph LR
    subgraph "Input Formats"
        RAIL["RAIL XML<br/>&lt;rail&gt; specification"]
        Pydantic["Pydantic BaseModel<br/>Type annotations + validators"]
        StringSchema["String Schema<br/>List of Validators"]
    end
    
    subgraph "Parser Functions"
        RailFileToSchema["rail_file_to_schema()<br/>schema/rail_schema.py"]
        RailStringToSchema["rail_string_to_schema()<br/>schema/rail_schema.py"]
        PydanticModelToSchema["pydantic_model_to_schema()<br/>schema/pydantic_schema.py"]
        PrimitiveToSchema["primitive_to_schema()<br/>schema/primitive_schema.py"]
    end
    
    subgraph "Unified Representation"
        ProcessedSchema["ProcessedSchema<br/>schema/processed_schema.py"]
        JSONSchema["json_schema: Dict<br/>JSON Schema specification"]
        ValidatorsList["validators: List[ValidatorReference]<br/>Serialized validator configs"]
        ValidatorMapField["validator_map: ValidatorMap<br/>Dict[path, List[Validator]]"]
        OutputType["output_type: OutputTypes<br/>STRING | DICT | LIST"]
    end
    
    subgraph "Guard Consumption"
        GuardForRail["Guard.for_rail()<br/>guard.py:418-464"]
        GuardForPydantic["Guard.for_pydantic()<br/>guard.py:537-610"]
        GuardForString["Guard.for_string()<br/>guard.py:627-686"]
        GuardInit["Guard.__init__()<br/>Stores output_schema, validators"]
    end
    
    RAIL --> RailFileToSchema
    RAIL --> RailStringToSchema
    Pydantic --> PydanticModelToSchema
    StringSchema --> PrimitiveToSchema
    
    RailFileToSchema --> ProcessedSchema
    RailStringToSchema --> ProcessedSchema
    PydanticModelToSchema --> ProcessedSchema
    PrimitiveToSchema --> ProcessedSchema
    
    ProcessedSchema --> JSONSchema
    ProcessedSchema --> ValidatorsList
    ProcessedSchema --> ValidatorMapField
    ProcessedSchema --> OutputType
    
    ProcessedSchema --> GuardForRail
    ProcessedSchema --> GuardForPydantic
    ProcessedSchema --> GuardForString
    GuardForRail --> GuardInit
    GuardForPydantic --> GuardInit
    GuardForString --> GuardInit
```

**Schema Transformation Flow:**

1. **Input Parsing**: Schema parsers convert format-specific definitions to `ProcessedSchema`:
   - RAIL: [guardrails/schema/rail_schema.py]() parses XML elements and extracts validators
   - Pydantic: [guardrails/schema/pydantic_schema.py]() introspects model fields and their validators
   - String: [guardrails/schema/primitive_schema.py]() creates simple string schema with validators

2. **ProcessedSchema Contents** [guardrails/classes/schema/processed_schema.py]():
   - `json_schema`: Standard JSON Schema dict for output structure
   - `validators`: List of `ValidatorReference` objects (serializable)
   - `validator_map`: Maps JSON paths (e.g., `"$.name"`) to instantiated `Validator` objects
   - `output_type`: Enum indicating STRING, DICT, or LIST output
   - `exec_opts`: `GuardExecutionOptions` for messages/reask configuration

3. **Guard Integration**: The `Guard._for_rail_schema()` class method [guardrails/guard.py:380-408]() consumes `ProcessedSchema` and sets:
   - `Guard.output_schema`: `ModelSchema` wrapper around JSON Schema
   - `Guard.validators`: List of `ValidatorReference` objects
   - `Guard._validator_map`: Internal validator mapping
   - `Guard._output_type`: Output type enum

**Sources:** [guardrails/guard.py:380-686](), [guardrails/schema/rail_schema.py](), [guardrails/schema/pydantic_schema.py](), [guardrails/schema/primitive_schema.py](), [guardrails/classes/schema/processed_schema.py]()

## LLM Provider Integration

The LLM provider abstraction decouples Guard from specific LLM APIs:

```mermaid
graph TB
    subgraph "Abstraction Layer"
        GetLLMAsk["get_llm_ask(llm_api, **kwargs)<br/>llm_providers.py:506-579"]
        PromptCallableBase["PromptCallableBase<br/>Abstract base class"]
        InvokeLLM["_invoke_llm(*args, **kwargs)<br/>Abstract method"]
    end
    
    subgraph "Concrete Implementations"
        LiteLLMCallable["LiteLLMCallable<br/>line 146-257"]
        ManifestCallable["ManifestCallable<br/>line 89-143"]
        HuggingFaceModelCallable["HuggingFaceModelCallable<br/>line 260-362"]
        HuggingFacePipelineCallable["HuggingFacePipelineCallable<br/>line 365-432"]
        ArbitraryCallable["ArbitraryCallable<br/>line 435-503"]
    end
    
    subgraph "Async Variants"
        AsyncLiteLLMCallable["AsyncLiteLLMCallable<br/>line 613-724"]
        AsyncManifestCallable["AsyncManifestCallable<br/>line 727-792"]
        AsyncArbitraryCallable["AsyncArbitraryCallable<br/>line 795-856"]
    end
    
    subgraph "LLM Response"
        LLMResponse["LLMResponse<br/>classes/llm/llm_response.py"]
        OutputField["output: str"]
        StreamOutputField["stream_output: Iterator[str]"]
        AsyncStreamOutputField["async_stream_output: AsyncIterator[str]"]
        TokenCounts["prompt_token_count<br/>response_token_count"]
    end
    
    GetLLMAsk --> PromptCallableBase
    PromptCallableBase --> InvokeLLM
    
    InvokeLLM --> LiteLLMCallable
    InvokeLLM --> ManifestCallable
    InvokeLLM --> HuggingFaceModelCallable
    InvokeLLM --> HuggingFacePipelineCallable
    InvokeLLM --> ArbitraryCallable
    
    InvokeLLM --> AsyncLiteLLMCallable
    InvokeLLM --> AsyncManifestCallable
    InvokeLLM --> AsyncArbitraryCallable
    
    LiteLLMCallable --> LLMResponse
    AsyncLiteLLMCallable --> LLMResponse
    ArbitraryCallable --> LLMResponse
    
    LLMResponse --> OutputField
    LLMResponse --> StreamOutputField
    LLMResponse --> AsyncStreamOutputField
    LLMResponse --> TokenCounts
```

**Provider Selection Logic** [guardrails/llm_providers.py:506-579]():

1. **LiteLLM Detection**: If `llm_api == completion` from litellm or `model` kwarg provided
2. **Manifest Detection**: If `llm_api` is instance of `manifest.Manifest`
3. **HuggingFace Model**: If `llm_api.__self__` is a PreTrainedModel with `generate` method
4. **HuggingFace Pipeline**: If `llm_api` is a Pipeline with task `"text-generation"`
5. **Arbitrary Callable**: Fallback for any custom callable with `**kwargs` support

**Callable Interface:**

- All callables implement `__call__(*args, **kwargs) -> LLMResponse`
- Support for `messages` kwarg (list of dicts with `role` and `content`)
- Optional `stream=True` kwarg returns generator in `LLMResponse.stream_output`
- Async variants implement `async def invoke_llm()` returning `LLMResponse`

**Sources:** [guardrails/llm_providers.py:89-856](), [guardrails/classes/llm/llm_response.py]()

## Execution Modes and Runner Selection

### Runner Selection Matrix

The Guard selects the appropriate runner based on execution parameters:

| Sync/Async | Streaming | Runner Class | File Location | Return Type |
|------------|-----------|--------------|---------------|-------------|
| Synchronous | No | `Runner` | [guardrails/run/runner.py:40-526]() | `ValidationOutcome` |
| Synchronous | Yes | `StreamRunner` | [guardrails/run/stream_runner.py:23-336]() | `Iterator[ValidationOutcome]` |
| Asynchronous | No | `AsyncRunner` | [guardrails/run/async_runner.py:29-379]() | `Awaitable[ValidationOutcome]` |
| Asynchronous | Yes | `AsyncStreamRunner` | [guardrails/run/async_stream_runner.py:36-341]() | `AsyncIterator[ValidationOutcome]` |

### Execution Modes Architecture

```mermaid
graph TB
    subgraph "User Code Choices"
        SyncCall["guard.__call__<br/>sync, non-streaming"]
        AsyncCall["async_guard.__call__<br/>async, non-streaming"]
        SyncStream["guard.__call__<br/>sync, stream=True"]
        AsyncStream["async_guard.__call__<br/>async, stream=True"]
    end
    
    subgraph "Runner Selection"
        Runner["Runner<br/>guardrails/run/runner.py:40"]
        AsyncRunner["AsyncRunner<br/>guardrails/run/async_runner.py:29"]
        StreamRunner["StreamRunner<br/>guardrails/run/stream_runner.py:23"]
        AsyncStreamRunner["AsyncStreamRunner<br/>guardrails/run/async_stream_runner.py:36"]
    end
    
    subgraph "LLM Provider Layer"
        SyncProviders["Sync Providers<br/>LiteLLMCallable<br/>ArbitraryCallable<br/>ManifestCallable"]
        AsyncProviders["Async Providers<br/>AsyncLiteLLMCallable<br/>AsyncArbitraryCallable<br/>AsyncManifestCallable"]
    end
    
    subgraph "Validation Modes"
        BatchValidation["Batch Validation<br/>Complete output validated"]
        StreamValidation["Stream Validation<br/>Chunked validation<br/>validate_stream method"]
    end
    
    subgraph "Output Types"
        BatchOutput["ValidationOutcome<br/>Single result"]
        StreamOutput["Iterator[ValidationOutcome]<br/>Yielded results"]
        AsyncStreamOutput["AsyncIterator[ValidationOutcome]<br/>Async yielded results"]
    end
    
    SyncCall --> Runner
    AsyncCall --> AsyncRunner
    SyncStream --> StreamRunner
    AsyncStream --> AsyncStreamRunner
    
    Runner --> SyncProviders
    AsyncRunner --> AsyncProviders
    StreamRunner --> SyncProviders
    AsyncStreamRunner --> AsyncProviders
    
    Runner --> BatchValidation
    AsyncRunner --> BatchValidation
    StreamRunner --> StreamValidation
    AsyncStreamRunner --> StreamValidation
    
    BatchValidation --> BatchOutput
    StreamValidation --> StreamOutput
    StreamValidation --> AsyncStreamOutput
```

**Sources:** [guardrails/guard.py:836-876](), [guardrails/async_guard.py:329-376](), [guardrails/run/runner.py:40-526](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_runner.py:29-379](), [guardrails/run/async_stream_runner.py:36-341]()

### Selection Logic

**Synchronous Guard** [guardrails/guard.py:836-876]():

```python
if kwargs.get("stream", False):
    runner = StreamRunner(...)
    return runner(call_log=call_log, prompt_params=prompt_params)
else:
    runner = Runner(...)
    call = runner(call_log=call_log, prompt_params=prompt_params)
    return ValidationOutcome.from_guard_history(call)
```

**Asynchronous Guard** [guardrails/async_guard.py:329-376]():

```python
if kwargs.get("stream", False):
    runner = AsyncStreamRunner(...)
    async_generator = runner.async_run(call_log=call_log, prompt_params=prompt_params)
    return async_generator  # AsyncIterator[ValidationOutcome]
else:
    runner = AsyncRunner(...)
    call = await runner.async_run(call_log=call_log, prompt_params=prompt_params)
    return ValidationOutcome.from_guard_history(call)
```

### Streaming Implementation Details

**Chunk Processing:**
- `StreamRunner.get_chunk_text()` [guardrails/run/stream_runner.py:254-311]() extracts text from OpenAI-compatible chunk objects or raw strings
- Supports both `chunk.choices[0].delta.content` (chat completions) and `chunk.choices[0].text` (completions)

**Fragment Accumulation:**
- Chunks are concatenated into a `fragment` variable
- For structured output (JSON), parsing is attempted after each chunk
- For string output, `_chunking_function()` determines when accumulated text forms a complete sentence

**Incremental Validation:**
- `Validator.validate_stream()` [guardrails/validator_base.py:292-367]() processes chunks as they become available
- Uses `_chunking_function()` (default: `split_sentence_word_tokenizers_jl_separator()`) to determine validation boundaries
- Accumulates chunks in `Validator.accumulated_chunks` until sufficient text is present

**Thread-Safe State Management:**
- `AsyncStreamRunner` uses `ContextVar[List[str]]` [guardrails/run/async_stream_runner.py:126-140]() to maintain per-validator chunk accumulation state
- Each validator instance gets a dedicated `ContextVar` keyed by `f"{property_path}_{validator.rail_alias}"`
- Context is copied and passed to async validation functions to ensure proper isolation

**Sources:** [guardrails/guard.py:836-876](), [guardrails/async_guard.py:329-376](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_stream_runner.py:36-341](), [guardrails/validator_base.py:292-367]()

## Data Structures and State Management

### Call History

Every Guard execution creates a `Call` object that tracks the complete lifecycle:

```mermaid
graph TB
    subgraph "Call Hierarchy"
        Call["Call<br/>classes/history/call.py"]
        CallInputs["inputs: CallInputs<br/>Initial parameters"]
        Iterations["iterations: Stack[Iteration]<br/>Each reask attempt"]
    end
    
    subgraph "Iteration Structure"
        Iteration["Iteration<br/>classes/history/iteration.py"]
        IterationInputs["inputs: Inputs<br/>llm_api, messages, prompt_params"]
        IterationOutputs["outputs: Outputs<br/>Raw/parsed/validated output"]
        ReAsks["reasks: List[ReAsk]<br/>Validation failures"]
    end
    
    subgraph "Outputs Detail"
        RawOutput["raw_output: str<br/>Direct LLM response"]
        ParsedOutput["parsed_output: Dict|List|str<br/>Type-coerced output"]
        ValidationResponse["validation_response: Any<br/>After validator processing"]
        GuardedOutput["guarded_output: Any<br/>Final safe output"]
        LLMResponseInfo["llm_response_info: LLMResponse<br/>Token counts, metadata"]
    end
    
    subgraph "Validation Tracking"
        ValidatorLogs["validator_logs: List[ValidatorLog]<br/>Per-validator results"]
        ErrorSpans["error_spans: List[ErrorSpan]<br/>Precise failure locations"]
        Status["status: str<br/>pass/fail"]
    end
    
    Call --> CallInputs
    Call --> Iterations
    Iterations --> Iteration
    Iteration --> IterationInputs
    Iteration --> IterationOutputs
    Iteration --> ReAsks
    
    IterationOutputs --> RawOutput
    IterationOutputs --> ParsedOutput
    IterationOutputs --> ValidationResponse
    IterationOutputs --> GuardedOutput
    IterationOutputs --> LLMResponseInfo
    IterationOutputs --> ValidatorLogs
    
    ValidatorLogs --> ErrorSpans
    ValidatorLogs --> Status
```

**Key Components:**

- **`Call`** [guardrails/classes/history/call.py](): Top-level container with:
  - `inputs`: `CallInputs` with initial LLM API, messages, num_reasks, metadata
  - `iterations`: `Stack[Iteration]` containing each validation attempt
  - Computed properties: `validation_response`, `guarded_output`, `status`

- **`Iteration`** [guardrails/classes/history/iteration.py](): Single validation cycle with:
  - `index`: Attempt number (0 to num_reasks)
  - `inputs`: `Inputs` with messages sent to LLM this iteration
  - `outputs`: `Outputs` with raw, parsed, and validated results
  - `reasks`: List of `ReAsk` objects if validation failed

- **`Outputs`** [guardrails/classes/history/outputs.py](): Tracks transformation stages:
  - `raw_output`: Unparsed LLM response string
  - `parsed_output`: Parsed to expected type (dict/list/str)
  - `validation_response`: After running validators
  - `guarded_output`: Final output after corrections/filtering

**Sources:** [guardrails/classes/history/call.py](), [guardrails/classes/history/iteration.py](), [guardrails/classes/history/outputs.py]()

### ValidationOutcome

The final result returned to users:

```mermaid
classDiagram
    class ValidationOutcome {
        +call_id: str
        +raw_llm_output: str
        +validated_output: OT
        +validation_passed: bool
        +error: Optional[str]
        +from_guard_history(call: Call) ValidationOutcome
    }
    
    class Call {
        +iterations: Stack[Iteration]
        +validation_response: Any
        +guarded_output: Any
        +status: str
    }
    
    ValidationOutcome --> Call: constructed from
```

**Construction** [guardrails/classes/validation_outcome.py]():

- `ValidationOutcome.from_guard_history(call)`: Extracts final iteration's outputs
- `validated_output`: Maps to `call.validation_response` or `call.guarded_output`
- `validation_passed`: Derived from `call.status == "pass"`
- Generic type `OT`: Parameterized as `str`, `Dict`, or `List` based on schema

**Sources:** [guardrails/classes/validation_outcome.py](), [guardrails/guard.py:878]()

## Integration with External Systems

### Guardrails Hub Ecosystem

Validators are distributed through the Hub, enabling package discovery, installation, and management:

```mermaid
graph TB
    subgraph "Remote Hub Service"
        HubAPI["Hub API Server<br/>hub.api.guardrailsai.com"]
        Registry["Validator Registry<br/>Published validators"]
        Manifests["Validator Manifests<br/>Metadata & exports"]
    end
    
    subgraph "Local Development"
        Dev["Developer"]
        CreateCmd["guardrails create-validator"]
        SubmitCmd["guardrails submit"]
        CustomValidator["Custom Validator Code"]
    end
    
    subgraph "User Installation"
        User["End User"]
        ConfigCmd["guardrails configure<br/>Set token"]
        InstallCmd["guardrails hub install<br/>hub://org/validator"]
        ListCmd["guardrails hub list"]
        UninstallCmd["guardrails hub uninstall"]
    end
    
    subgraph "Local System"
        RC[".guardrailsrc<br/>Config file"]
        SitePackages["site-packages/<br/>Installed validators"]
        HubInit["guardrails/hub/__init__.py<br/>Dynamic imports"]
        ValidatorCache["Validator instances<br/>In-memory registry"]
    end
    
    subgraph "Guard Usage"
        Guard["Guard Instance"]
        UseMethod["guard.use(ValidatorName)"]
    end
    
    Dev->>CreateCmd
    CreateCmd->>CustomValidator
    CustomValidator->>SubmitCmd
    SubmitCmd->>HubAPI
    HubAPI->>Registry
    Registry->>Manifests
    
    User->>ConfigCmd
    ConfigCmd->>RC
    User->>InstallCmd
    InstallCmd->>HubAPI
    HubAPI->>Manifests
    Manifests->>InstallCmd
    InstallCmd->>SitePackages
    InstallCmd->>HubInit
    SitePackages->>ValidatorCache
    
    User->>ListCmd
    ListCmd->>SitePackages
    User->>UninstallCmd
    UninstallCmd->>SitePackages
    UninstallCmd->>HubInit
    
    Guard->>UseMethod
    UseMethod->>ValidatorCache
    RC-.->InstallCmd
    RC-.->Guard
```

**Sources:** [guardrails/validator_base.py:595-621](), [guardrails/cli/hub/]()

**Hub Integration Points:**

**Installation Flow:**
1. User runs `guardrails hub install hub://namespace/validator` [guardrails/cli/hub/install.py]()
2. CLI fetches validator manifest from Hub API at `hub.api.guardrailsai.com`
3. Manifest contains PyPI package name and version
4. CLI invokes pip to install package to `site-packages/guardrails/hub/`
5. Package imports trigger `@register_validator` decorator, populating `validators_registry`

**Lazy Loading:**
- `get_validator_class()` [guardrails/validator_base.py:606-621]() first checks `validators_registry`
- If not found, calls `try_to_import_hub()` [guardrails/validator_base.py:595-602]() which imports `guardrails.hub`
- Hub `__init__.py` dynamically imports all installed validator packages
- Registration decorators execute, populating the registry

**Remote Inference:**
- Validators can set `use_local=False` in `__init__()` [guardrails/validator_base.py:104-165]()
- `_inference()` method [guardrails/validator_base.py:257-278]() routes to `_inference_remote()`
- `_hub_inference_request()` [guardrails/validator_base.py:378-412]() sends validation payload to Hub-hosted ML endpoints
- Requires Hub JWT token from `.guardrailsrc` file

**Sources:** [guardrails/validator_base.py:104-412](), [guardrails/validator_base.py:595-621]()

### Guardrails Server

Server mode enables Guard deployment as a REST API:

```mermaid
graph TB
    subgraph "Server Initialization"
        GuardrailsStart["guardrails start<br/>--config=config.py"]
        ConfigPy["config.py<br/>Guard definitions"]
        FlaskApp["Flask application<br/>guardrails/cli/server/start.py"]
    end
    
    subgraph "API Endpoints"
        ValidateEndpoint["/guards/{guard_name}/validate<br/>POST"]
        OpenAIEndpoint["/guards/{guard_name}/openai/v1/chat/completions<br/>POST"]
        HealthEndpoint["/health<br/>GET"]
    end
    
    subgraph "Client Integration"
        SettingsUseServer["settings.use_server = True"]
        GuardrailsApiClient["GuardrailsApiClient<br/>api_client.py"]
        GuardCallServer["Guard._call_server()"]
        HTTPRequest["HTTP POST with ValidatePayload"]
    end
    
    subgraph "Server-Side Execution"
        GuardLookup["Load Guard from config"]
        ServerValidation["guard.parse(llm_output, ...)"]
        IValidationOutcome["Return IValidationOutcome JSON"]
    end
    
    GuardrailsStart --> ConfigPy
    ConfigPy --> FlaskApp
    FlaskApp --> ValidateEndpoint
    FlaskApp --> OpenAIEndpoint
    FlaskApp --> HealthEndpoint
    
    SettingsUseServer --> GuardrailsApiClient
    GuardrailsApiClient --> GuardCallServer
    GuardCallServer --> HTTPRequest
    HTTPRequest --> ValidateEndpoint
    
    ValidateEndpoint --> GuardLookup
    GuardLookup --> ServerValidation
    ServerValidation --> IValidationOutcome
    IValidationOutcome --> GuardrailsApiClient
```

**Server Architecture:**

- **Configuration**: `config.py` file defines Guards that are loaded by server
- **Endpoints**: OpenAI-compatible `/chat/completions` endpoint and native `/validate` endpoint
- **Client Detection**: `settings.use_server` flag causes Guard to use `GuardrailsApiClient` instead of local execution
- **Model Support**: `model_is_supported_server_side()` checks if LLM API can be executed server-side

**Sources:** [guardrails/guard.py:209-242](), [guardrails/api_client.py](), [guardrails/cli/server/start.py]()

## Key Configuration Objects

### GuardExecutionOptions

Encapsulates execution-time configuration:

```python
class GuardExecutionOptions:
    messages: Optional[List[Dict]]        # Message history for LLM
    reask_messages: Optional[List[Dict]]  # Messages template for reasks
    num_reasks: Optional[int]             # Max reask attempts
```

Stored in `Guard._exec_opts` [guardrails/guard.py:197]() and passed to Runners.

**Sources:** [guardrails/classes/execution/guard_execution_options.py]()

### ValidatorMap

Type alias for validator organization:

```python
ValidatorMap = Dict[str, List[Validator]]
```

Maps JSON paths (e.g., `"$"`, `"$.name"`, `"$.items[*]"`) to lists of `Validator` instances. Built during schema processing and used by `validator_service.validate()`.

**Sources:** [guardrails/types/__init__.py](), [guardrails/guard.py:194]()

### Context Storage

Thread-safe state management using `contextvars`:

- **Tracer**: `set_tracer()`, `get_tracer_context()` [guardrails/stores/context.py]() manage OpenTelemetry tracer
- **Call Kwargs**: `set_call_kwargs()`, `get_call_kwarg()` store execution parameters
- **Guard Name**: `set_guard_name()` for telemetry tagging
- **Stream Context**: `ContextVar[Dict[str, ContextVar[List[str]]]]` for async streaming chunk accumulation [guardrails/run/async_stream_runner.py:126-140]()

**Sources:** [guardrails/stores/context.py](), [guardrails/run/async_stream_runner.py:126-140]()

---

# Page: Core Validation System

# Core Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)

</details>



This document describes the central validation engine of Guardrails, including the Guard orchestration layer, the Validator system, execution runners, and the validation lifecycle. The Core Validation System is responsible for calling LLMs, parsing their outputs, executing validators, handling validation failures, and managing re-asks when validation fails.

For information about schema definition and type systems, see [Schema System](#3). For details on the Validator Hub and package management, see [Guardrails Hub Ecosystem](#4). For advanced history tracking and telemetry, see [Advanced Topics](#8).

---

## System Architecture Overview

The Core Validation System is built around three primary components: **Guards** (orchestration), **Validators** (validation logic), and **Runners** (execution engines). Guards coordinate the entire validation workflow, Validators implement validation rules, and Runners manage the LLM call and validation iteration loops.

### Core Components Mapping

```mermaid
graph TB
    subgraph "User Entry Points"
        GuardClass["Guard<br/>(guardrails/guard.py)"]
        AsyncGuardClass["AsyncGuard<br/>(guardrails/async_guard.py)"]
    end
    
    subgraph "Validation Logic"
        ValidatorBase["Validator<br/>(guardrails/validator_base.py)"]
        ValidatorRegistry["validators_registry<br/>(validator_base.py:536)"]
        ValidatorService["validator_service<br/>(guardrails/validator_service/)"]
    end
    
    subgraph "Execution Engines"
        RunnerClass["Runner<br/>(guardrails/run/runner.py)"]
        StreamRunnerClass["StreamRunner<br/>(guardrails/run/stream_runner.py)"]
        AsyncRunnerClass["AsyncRunner<br/>(guardrails/run/async_runner.py)"]
        AsyncStreamRunnerClass["AsyncStreamRunner<br/>(guardrails/run/async_stream_runner.py)"]
    end
    
    subgraph "LLM Integration"
        LLMProviders["LLM Provider Callables<br/>(guardrails/llm_providers.py)"]
        PromptCallableBase["PromptCallableBase<br/>(llm_providers.py:23)"]
        AsyncPromptCallableBase["AsyncPromptCallableBase<br/>(llm_providers.py:587)"]
    end
    
    subgraph "Validation Results"
        ValidationOutcome["ValidationOutcome<br/>(classes/validation_outcome.py)"]
        ValidationResult["ValidationResult<br/>(classes/validation/)"]
        ReAsk["ReAsk / FieldReAsk / SkeletonReAsk<br/>(actions/reask.py)"]
    end
    
    GuardClass --> RunnerClass
    GuardClass --> StreamRunnerClass
    AsyncGuardClass --> AsyncRunnerClass
    AsyncGuardClass --> AsyncStreamRunnerClass
    
    RunnerClass --> ValidatorService
    StreamRunnerClass --> ValidatorService
    AsyncRunnerClass --> ValidatorService
    AsyncStreamRunnerClass --> ValidatorService
    
    ValidatorService --> ValidatorBase
    ValidatorBase --> ValidatorRegistry
    
    RunnerClass --> LLMProviders
    StreamRunnerClass --> LLMProviders
    AsyncRunnerClass --> LLMProviders
    AsyncStreamRunnerClass --> LLMProviders
    
    LLMProviders --> PromptCallableBase
    LLMProviders --> AsyncPromptCallableBase
    
    RunnerClass --> ValidationOutcome
    ValidatorBase --> ValidationResult
    ValidationResult --> ReAsk
```

**Sources:** [guardrails/guard.py](), [guardrails/async_guard.py](), [guardrails/validator_base.py](), [guardrails/run/runner.py](), [guardrails/run/stream_runner.py](), [guardrails/llm_providers.py]()

---

## Guard: The Orchestration Layer

The `Guard` class is the primary user-facing interface for Guardrails. It encapsulates the validation configuration, manages the execution lifecycle, and provides factory methods for different schema types.

### Guard Initialization Patterns

The Guard class supports multiple initialization patterns:

| Pattern | Factory Method | Purpose |
|---------|---------------|---------|
| RAIL File | `Guard.for_rail(rail_file)` | Load schema from `.rail` XML file |
| RAIL String | `Guard.for_rail_string(rail_string)` | Parse schema from RAIL XML string |
| Pydantic Model | `Guard.for_pydantic(output_class)` | Use Pydantic BaseModel as schema |
| String Validation | `Guard.for_string(validators)` | Validate string outputs |
| Programmatic | `Guard().use(validator)` | Build schema by chaining validators |

**Sources:** [guardrails/guard.py:418-687]()

### Guard Internal State

```mermaid
graph LR
    subgraph "Guard State"
        OutputSchema["output_schema: ModelSchema<br/>(guard.py:124)"]
        Validators["validators: List[ValidatorReference]<br/>(guard.py:123)"]
        ValidatorMap["_validator_map: ValidatorMap<br/>(guard.py:195)"]
        ValidatorList["_validators: List[Validator]<br/>(guard.py:196)"]
        OutputType["_output_type: OutputTypes<br/>(guard.py:197)"]
        ExecOpts["_exec_opts: GuardExecutionOptions<br/>(guard.py:198)"]
        History["history: Stack[Call]<br/>(guard.py:125)"]
    end
    
    subgraph "Configuration"
        NumReasks["_num_reasks: Optional[int]<br/>(guard.py:190)"]
        Tracer["_tracer: Optional[Tracer]<br/>(guard.py:199)"]
        BaseModel["_base_model: Optional[ModelOrListOfModels]<br/>(guard.py:192)"]
    end
    
    Validators --> ValidatorMap
    ValidatorMap --> ValidatorList
    OutputSchema --> OutputType
```

The Guard maintains two representations of validators:
- **`validators`**: Serialized `ValidatorReference` objects for persistence and API transport
- **`_validator_map`**: Runtime validator instances organized by the field path they validate
- **`_validators`**: Flattened list of all validator instances

**Sources:** [guardrails/guard.py:123-208]()

### Guard Execution Flow

The `__call__` method is the main execution entry point:

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant _execute
    participant _exec
    participant Runner
    participant ValidationOutcome
    
    User->>Guard: __call__(llm_api, messages, num_reasks)
    Guard->>Guard: trace_guard_execution wrapper
    Guard->>_execute: Execute with context isolation
    _execute->>_execute: _fill_validator_map()
    _execute->>_execute: _fill_validators()
    _execute->>_execute: verify_metadata_requirements()
    
    alt Server-side execution
        _execute->>_execute: _call_server()
    else Local execution
        _execute->>_execute: Create Call log
        _execute->>_exec: Execute locally
        _exec->>_exec: get_llm_ask() to wrap LLM
        
        alt Streaming enabled
            _exec->>Runner: Create StreamRunner
        else Batch mode
            _exec->>Runner: Create Runner
        end
        
        Runner-->>_exec: Call log
        _exec-->>_execute: ValidationOutcome
    end
    
    _execute-->>Guard: Result
    Guard-->>User: ValidationOutcome
```

**Sources:** [guardrails/guard.py:881-932](), [guardrails/guard.py:689-812](), [guardrails/guard.py:814-879]()

### Key Guard Methods

| Method | Line Reference | Purpose |
|--------|---------------|---------|
| `__call__()` | [guard.py:882-932]() | Main execution entry point with LLM API |
| `parse()` | [guard.py:935-988]() | Parse and validate known LLM output without calling LLM |
| `configure()` | [guard.py:258-282]() | Set runtime options (num_reasks, tracer, metrics) |
| `use()` | [guard.py:1146-1192]() | Add a validator to the Guard |
| `use_many()` | [guard.py:1194-1238]() | Add multiple validators at once |
| `_fill_validator_map()` | [guard.py:331-355]() | Instantiate validators from references |

**Sources:** [guardrails/guard.py]()

---

## AsyncGuard: Asynchronous Validation

`AsyncGuard` extends `Guard` to support asynchronous LLM APIs and validation. It inherits most Guard functionality but overrides execution methods to use async/await patterns.

### AsyncGuard Execution Model

```mermaid
graph TB
    AsyncGuardCall["AsyncGuard.__call__()<br/>(async_guard.py:386)"]
    AsyncExecute["async _execute()<br/>(async_guard.py:165)"]
    AsyncExec["async _exec()<br/>(async_guard.py:295)"]
    
    AsyncGuardCall --> AsyncExecute
    AsyncExecute --> AsyncExec
    
    AsyncExec --> ServerCall["_call_server()<br/>(async_guard.py:240)"]
    AsyncExec --> AsyncRunnerChoice{"Streaming?"}
    
    AsyncRunnerChoice -->|Yes| AsyncStreamRunner["AsyncStreamRunner<br/>(async_guard.py:337)"]
    AsyncRunnerChoice -->|No| AsyncRunner["AsyncRunner<br/>(async_guard.py:361)"]
    
    AsyncStreamRunner --> AsyncIterator["AsyncIterator[ValidationOutcome]<br/>(async_guard.py:359)"]
    AsyncRunner --> AwaitableOutcome["Awaitable[ValidationOutcome]<br/>(async_guard.py:380)"]
```

Key differences from synchronous Guard:
- Uses `async def` for all execution methods
- Returns `Awaitable[ValidationOutcome]` or `AsyncIterator[ValidationOutcome]`
- Delegates to `AsyncRunner` or `AsyncStreamRunner`
- Supports async LLM APIs like `litellm.acompletion`

**Sources:** [guardrails/async_guard.py:48-503]()

---

## Validator System

The Validator system provides the core validation logic. Every validator inherits from the `Validator` base class and implements the `_validate()` method.

### Validator Base Class Structure

```mermaid
classDiagram
    class Validator {
        +str rail_alias
        +bool run_in_separate_process
        +bool override_value_on_pass
        +List[str] required_metadata_keys
        +Union[OnFailAction, Callable] on_fail_descriptor
        +Optional[Callable] on_fail_method
        
        +__init__(on_fail, **kwargs)
        +validate(value, metadata) ValidationResult
        +async_validate(value, metadata) ValidationResult
        +validate_stream(chunk, metadata) Optional[ValidationResult]
        +async_validate_stream(chunk, metadata) Optional[ValidationResult]
        
        #_validate(value, metadata) ValidationResult
        #_inference(model_input) Any
        #_inference_local(model_input) Any
        #_inference_remote(model_input) Any
        #_chunking_function(chunk) List[str]
    }
    
    class ValidationResult {
        <<abstract>>
    }
    
    class PassResult {
        +Optional[Any] validated_chunk
        +Optional[Any] value_override
    }
    
    class FailResult {
        +Optional[Any] validated_chunk
        +str error_message
        +Optional[List[ErrorSpan]] error_spans
        +Optional[str] fix_value
    }
    
    ValidationResult <|-- PassResult
    ValidationResult <|-- FailResult
    Validator --> ValidationResult
```

**Sources:** [guardrails/validator_base.py:94-533]()

### Validator Registration

Validators are registered using the `@register_validator` decorator, which adds them to the global `validators_registry`:

```python
@register_validator(name="my-validator", data_type=["string", "list"])
class MyValidator(Validator):
    def _validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
        # Implementation
        pass
```

The registration system:
- Maps validator names (rail_alias) to validator classes
- Associates validators with supported data types
- Enables dynamic validator loading from the Hub

**Sources:** [guardrails/validator_base.py:552-592](), [guardrails/validator_base.py:536-537]()

### OnFail Actions

Validators support multiple failure handling strategies via the `on_fail` parameter:

| OnFailAction | Behavior | Implementation |
|--------------|----------|----------------|
| `EXCEPTION` | Raise exception immediately | Default behavior |
| `NOOP` | Return failed value unchanged | Pass through |
| `FIX` | Apply automatic correction | Use `fix_value` from FailResult |
| `FILTER` | Remove failed value from output | Filter out field/element |
| `REFRAIN` | Stop generation entirely | Return empty response |
| `REASK` | Re-prompt LLM with failure info | Trigger re-ask iteration |
| `CUSTOM` | Execute custom function | Call user-provided callable |

**Sources:** [guardrails/validator_base.py:142-158](), [guardrails/types/on_fail.py]()

### Streaming Validation

Validators can validate streaming LLM outputs chunk-by-chunk using `validate_stream()`:

```mermaid
sequenceDiagram
    participant StreamRunner
    participant Validator
    participant ChunkBuffer
    
    loop For each LLM chunk
        StreamRunner->>Validator: validate_stream(chunk, metadata)
        Validator->>ChunkBuffer: accumulated_chunks.append(chunk)
        Validator->>Validator: _chunking_function(accumulated_text)
        
        alt Enough chunks accumulated
            Validator->>Validator: validate(chunk_to_validate, metadata)
            Validator-->>StreamRunner: ValidationResult
        else Not enough chunks
            Validator-->>StreamRunner: None (continue accumulating)
        end
    end
```

The chunking strategy (controlled by `_chunking_function()`) determines when enough text has accumulated for validation. The default implementation splits on sentence boundaries.

**Sources:** [guardrails/validator_base.py:292-367](), [guardrails/validator_base.py:41-90]()

---

## Execution Pipeline: Runners

Runners orchestrate the complete validation lifecycle: preparing inputs, calling the LLM, parsing outputs, executing validators, and managing re-asks. There are four runner implementations:

| Runner | File | Async | Streaming | Purpose |
|--------|------|-------|-----------|---------|
| `Runner` | [run/runner.py]() | No | No | Synchronous batch validation |
| `StreamRunner` | [run/stream_runner.py]() | No | Yes | Synchronous streaming validation |
| `AsyncRunner` | [run/async_runner.py]() | Yes | No | Asynchronous batch validation |
| `AsyncStreamRunner` | [run/async_stream_runner.py]() | Yes | Yes | Asynchronous streaming validation |

### Runner Architecture

```mermaid
graph TB
    subgraph "Runner State"
        OutputSchema["output_schema: Dict"]
        OutputType["output_type: OutputTypes"]
        ValidationMap["validation_map: ValidatorMap"]
        Messages["messages: List[Dict]"]
        API["api: PromptCallableBase"]
        NumReasks["num_reasks: int"]
    end
    
    subgraph "Execution Methods"
        Call["__call__(call_log, prompt_params)<br/>(runner.py:143)"]
        Step["step(index, output_schema, call_log)<br/>(runner.py:205)"]
        Prepare["prepare(call_log, attempt_number)<br/>(runner.py:377)"]
        CallLLM["call(messages, api, output)<br/>(runner.py:403)"]
        Parse["parse(output, output_schema)<br/>(runner.py:436)"]
        Validate["validate(iteration, attempt_number)<br/>(runner.py:443)"]
        Introspect["introspect(validated_output)<br/>(runner.py:482)"]
        PrepareToLoop["prepare_to_loop(reasks, output_schema)<br/>(runner.py:499)"]
    end
    
    Call --> Step
    Step --> Prepare
    Step --> CallLLM
    Step --> Parse
    Step --> Validate
    Step --> Introspect
    Call --> PrepareToLoop
```

**Sources:** [guardrails/run/runner.py:40-526]()

### Validation Lifecycle

The complete lifecycle for a single iteration:

```mermaid
sequenceDiagram
    participant Guard
    participant Runner
    participant LLMProvider
    participant ValidatorService
    participant Validator
    participant Call as Call Log
    
    Guard->>Runner: __call__(call_log, prompt_params)
    
    loop For each reask (0 to num_reasks)
        Runner->>Runner: step(index, output_schema, call_log)
        
        Note over Runner: 1. PREPARE
        Runner->>Runner: prepare(call_log, attempt_number)
        Runner->>Runner: prepare_messages(messages, prompt_params)
        Runner->>ValidatorService: validate messages (if configured)
        
        Note over Runner: 2. CALL
        Runner->>LLMProvider: call(messages, api)
        LLMProvider-->>Runner: LLMResponse
        Runner->>Call: Record LLM response
        
        Note over Runner: 3. PARSE
        Runner->>Runner: parse(raw_output, output_schema)
        Runner->>Call: Record parsed output
        
        Note over Runner: 4. VALIDATE
        Runner->>ValidatorService: validate(parsed_output, validator_map)
        ValidatorService->>Validator: validate(value, metadata)
        Validator-->>ValidatorService: ValidationResult
        ValidatorService-->>Runner: Validated output
        Runner->>Call: Record validation response
        
        Note over Runner: 5. INTROSPECT
        Runner->>Runner: introspect(validated_output)
        Runner->>Call: Record reasks
        
        alt Has reasks and budget remaining
            Runner->>Runner: prepare_to_loop(reasks, output_schema)
            Note over Runner: Generate reask prompt and continue
        else No reasks or budget exhausted
            Runner-->>Guard: Call log
        end
    end
```

**Sources:** [guardrails/run/runner.py:143-201](), [guardrails/run/runner.py:205-285]()

### Step Execution Details

Each `step()` execution records detailed information in an `Iteration` object:

```mermaid
graph LR
    subgraph "Iteration Inputs"
        LLMApi["llm_api: PromptCallableBase"]
        LLMOutput["llm_output: Optional[str]"]
        Messages["messages: List[Dict]"]
        PromptParams["prompt_params: Dict"]
        NumReasks["num_reasks: int"]
        Metadata["metadata: Dict"]
    end
    
    subgraph "Iteration Outputs"
        LLMResponseInfo["llm_response_info: LLMResponse"]
        RawOutput["raw_output: str"]
        ParsedOutput["parsed_output: Any"]
        ValidationResponse["validation_response: Any"]
        GuardedOutput["guarded_output: Any"]
        Reasks["reasks: List[ReAsk]"]
        Exception["exception: Optional[Exception]"]
    end
    
    Inputs["Inputs(...)"] --> LLMApi
    Inputs --> LLMOutput
    Inputs --> Messages
    Inputs --> PromptParams
    
    Outputs["Outputs(...)"] --> LLMResponseInfo
    Outputs --> RawOutput
    Outputs --> ParsedOutput
    Outputs --> ValidationResponse
    Outputs --> GuardedOutput
    Outputs --> Reasks
```

**Sources:** [guardrails/run/runner.py:218-285](), [guardrails/classes/history/iteration.py]()

---

## LLM Provider Integration

The LLM provider layer abstracts different LLM APIs behind a common interface. Guards work with any callable that returns text or implements the expected streaming interface.

### Provider Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        PromptCallableBase["PromptCallableBase<br/>(llm_providers.py:23)"]
        AsyncPromptCallableBase["AsyncPromptCallableBase<br/>(llm_providers.py:587)"]
    end
    
    subgraph "Synchronous Providers"
        LiteLLMCallable["LiteLLMCallable<br/>(llm_providers.py:146)"]
        ManifestCallable["ManifestCallable<br/>(llm_providers.py:89)"]
        HuggingFaceModelCallable["HuggingFaceModelCallable<br/>(llm_providers.py:260)"]
        HuggingFacePipelineCallable["HuggingFacePipelineCallable<br/>(llm_providers.py:365)"]
        ArbitraryCallable["ArbitraryCallable<br/>(llm_providers.py:435)"]
    end
    
    subgraph "Asynchronous Providers"
        AsyncLiteLLMCallable["AsyncLiteLLMCallable<br/>(llm_providers.py:613)"]
        AsyncManifestCallable["AsyncManifestCallable<br/>(llm_providers.py:727)"]
        AsyncArbitraryCallable["AsyncArbitraryCallable<br/>(llm_providers.py:795)"]
    end
    
    PromptCallableBase --> LiteLLMCallable
    PromptCallableBase --> ManifestCallable
    PromptCallableBase --> HuggingFaceModelCallable
    PromptCallableBase --> HuggingFacePipelineCallable
    PromptCallableBase --> ArbitraryCallable
    
    AsyncPromptCallableBase --> AsyncLiteLLMCallable
    AsyncPromptCallableBase --> AsyncManifestCallable
    AsyncPromptCallableBase --> AsyncArbitraryCallable
```

**Sources:** [guardrails/llm_providers.py]()

### Provider Detection and Wrapping

The `get_llm_ask()` function automatically detects and wraps LLM APIs:

```mermaid
flowchart TD
    Start["get_llm_ask(llm_api, **kwargs)<br/>(llm_providers.py:506)"]
    
    Start --> CheckLiteLLM{"Is litellm.completion<br/>or model= provided?"}
    CheckLiteLLM -->|Yes| LiteLLM["Return LiteLLMCallable<br/>(llm_providers.py:518)"]
    
    CheckLiteLLM -->|No| CheckManifest{"Is manifest.Manifest?"}
    CheckManifest -->|Yes| Manifest["Return ManifestCallable<br/>(llm_providers.py:536)"]
    
    CheckManifest -->|No| CheckHFModel{"Is HuggingFace<br/>PreTrainedModel.generate?"}
    CheckHFModel -->|Yes| HFModel["Return HuggingFaceModelCallable<br/>(llm_providers.py:559)"]
    
    CheckHFModel -->|No| CheckHFPipeline{"Is HuggingFace<br/>Pipeline?"}
    CheckHFPipeline -->|Yes| HFPipeline["Return HuggingFacePipelineCallable<br/>(llm_providers.py:570)"]
    
    CheckHFPipeline -->|No| Arbitrary["Return ArbitraryCallable<br/>(llm_providers.py:579)"]
```

**Sources:** [guardrails/llm_providers.py:506-579]()

### LLMResponse Structure

All provider callables return an `LLMResponse` object:

```python
class LLMResponse:
    output: str                                    # For batch calls
    stream_output: Optional[Iterator[str]]         # For sync streaming
    async_stream_output: Optional[AsyncIterator[str]]  # For async streaming
    prompt_token_count: Optional[int]
    response_token_count: Optional[int]
```

This unified response format enables the runner to handle different provider types uniformly.

**Sources:** [guardrails/classes/llm/llm_response.py]()

---

## Re-asking and Iteration Management

When validators fail with `on_fail=OnFailAction.REASK`, the system generates a modified prompt that includes information about the validation failures and asks the LLM to correct its output.

### ReAsk Types

```mermaid
classDiagram
    class ReAsk {
        <<abstract>>
        +str incorrect_value
        +str error_message
    }
    
    class FieldReAsk {
        +str field_name
        +str path
    }
    
    class SkeletonReAsk {
        +Dict incomplete_schema
    }
    
    class NonParseableReAsk {
        +str raw_output
        +str parsing_error
    }
    
    ReAsk <|-- FieldReAsk
    ReAsk <|-- SkeletonReAsk
    ReAsk <|-- NonParseableReAsk
```

**ReAsk Types:**
- **`FieldReAsk`**: Specific field failed validation (e.g., value too long)
- **`SkeletonReAsk`**: Entire schema structure invalid
- **`NonParseableReAsk`**: Output couldn't be parsed as expected format

**Sources:** [guardrails/actions/reask.py]()

### Re-ask Loop Flow

```mermaid
sequenceDiagram
    participant Runner
    participant LLM
    participant Validator
    participant ReaskSetup as get_reask_setup
    
    Note over Runner: Initial call (iteration 0)
    Runner->>LLM: Call with original messages
    LLM-->>Runner: Raw output
    Runner->>Runner: Parse and validate
    Runner->>Validator: validate(output)
    Validator-->>Runner: FailResult with on_fail=REASK
    
    Note over Runner: Introspect: extract reasks
    Runner->>Runner: introspect(validated_output)
    Runner->>Runner: Check: has reasks and budget?
    
    alt Has reasks and attempts remaining
        Runner->>ReaskSetup: prepare_to_loop(reasks, output_schema)
        ReaskSetup->>ReaskSetup: get_reask_setup()
        
        alt Full schema reask
            ReaskSetup->>ReaskSetup: Generate full schema with errors
        else Pruned schema reask
            ReaskSetup->>ReaskSetup: Prune schema to failed fields only
        end
        
        ReaskSetup-->>Runner: Modified output_schema, reask_messages
        
        Note over Runner: Next iteration (iteration 1)
        Runner->>LLM: Call with reask messages
        Note over Runner: Repeat validation process
    else No reasks or budget exhausted
        Runner-->>Runner: Return final result
    end
```

**Sources:** [guardrails/run/runner.py:168-191](), [guardrails/run/runner.py:499-525](), [guardrails/actions/reask.py]()

### Full Schema vs Pruned Reask

The `full_schema_reask` parameter controls reask behavior:

| Mode | Setting | Behavior |
|------|---------|----------|
| Full Schema | `full_schema_reask=True` | LLM regenerates entire output structure |
| Pruned | `full_schema_reask=False` | LLM only regenerates failed fields |

Full schema reask is enabled by default when using Pydantic models, as it maintains better type consistency.

**Sources:** [guardrails/guard.py:734-735](), [guardrails/actions/reask.py]()

---

## Streaming Validation

Streaming validation processes LLM output chunks incrementally rather than waiting for the complete response. This enables real-time validation and early stopping on validation failures.

### StreamRunner Flow

```mermaid
sequenceDiagram
    participant Guard
    participant StreamRunner
    participant LLM
    participant Validator
    participant User
    
    Guard->>StreamRunner: __call__(call_log, prompt_params)
    StreamRunner->>StreamRunner: step(index=0, ...)
    StreamRunner->>LLM: Call API with stream=True
    
    LLM-->>StreamRunner: Return generator
    
    loop For each chunk
        StreamRunner->>StreamRunner: get_chunk_text(chunk, api)
        StreamRunner->>StreamRunner: fragment += chunk_text
        
        Note over StreamRunner: Parsing
        StreamRunner->>StreamRunner: parse(fragment, output_schema)
        
        alt Parsing incomplete
            Note over StreamRunner: Continue to next chunk
        else Parsing successful
            Note over StreamRunner: Validation
            StreamRunner->>Validator: validate_stream(chunk, metadata)
            
            alt Enough accumulated for validation
                Validator->>Validator: validate(accumulated_chunk)
                Validator-->>StreamRunner: ValidationResult
                
                alt Validation passed
                    StreamRunner->>User: yield ValidationOutcome(validated_output)
                else Validation failed (no reask in streaming)
                    StreamRunner->>User: yield ValidationOutcome(with errors)
                end
            else Not enough accumulated
                Validator-->>StreamRunner: None (continue)
            end
        end
    end
    
    StreamRunner-->>Guard: Generator exhausted
```

**Sources:** [guardrails/run/stream_runner.py:32-240]()

### Chunk Processing

The `get_chunk_text()` method extracts text from various chunk formats:

```python
def get_chunk_text(chunk: Any, api: PromptCallableBase) -> str:
    # Handles:
    # - Plain strings: return directly
    # - ChatCompletionChunk: extract from chunk.choices[0].delta.content
    # - Completion chunks: extract from chunk.choices[0].text
```

This abstraction supports different LLM provider response formats.

**Sources:** [guardrails/run/stream_runner.py:254-311]()

### Streaming Limitations

Current streaming implementation limitations:
- **No re-asking**: Re-asks require the complete output and are not supported in streaming mode
- **Structured output only**: JSON/Dict schemas parse incrementally; complex nesting may have issues
- **String validation**: Supported via chunk accumulation and sentence-based validation

When reask validators are used with streaming, an error is raised:

```python
if reasks:
    raise ValueError(
        "Reasks are not yet supported with streaming. Please "
        "remove reasks from schema or disable streaming."
    )
```

**Sources:** [guardrails/run/stream_runner.py:171-174](), [guardrails/run/stream_runner.py:217-220]()

---

## Validation Outcome

The `ValidationOutcome` class encapsulates the complete result of a Guard execution, including raw LLM output, validated output, validation status, and detailed history.

### ValidationOutcome Structure

```python
@dataclass
class ValidationOutcome(Generic[OT]):
    call_id: str
    raw_llm_output: Optional[str]
    validated_output: Optional[OT]
    validation_passed: bool
    error: Optional[str] = None
```

The generic type parameter `OT` (Output Type) is determined by the Guard's schema:
- `ValidationOutcome[str]` for string schemas
- `ValidationOutcome[Dict]` for object/Pydantic schemas
- `ValidationOutcome[List]` for list schemas

**Sources:** [guardrails/classes/validation_outcome.py]()

### Creating ValidationOutcome from History

```mermaid
graph LR
    Call["Call<br/>(History log)"]
    LastIteration["Last Iteration"]
    ValidationResponse["validation_response"]
    GuardedOutput["guarded_output"]
    
    Call --> LastIteration
    LastIteration --> ValidationResponse
    LastIteration --> GuardedOutput
    
    ValidationResponse --> ValidatedOutput["validated_output"]
    GuardedOutput --> ValidatedOutputFallback["validated_output<br/>(if validation_response is ReAsk)"]
    
    ValidationOutcome["ValidationOutcome.from_guard_history()"]
    ValidatedOutput --> ValidationOutcome
    ValidatedOutputFallback --> ValidationOutcome
```

The `from_guard_history()` factory method constructs a ValidationOutcome from the call history, selecting the appropriate output based on validation status.

**Sources:** [guardrails/classes/validation_outcome.py]()

---

## Server-Side Validation (Guardrails as a Service)

When `settings.use_server=True`, Guards delegate validation to a remote Guardrails server instead of executing locally.

### Server Call Flow

```mermaid
sequenceDiagram
    participant Guard
    participant ApiClient as GuardrailsApiClient
    participant Server as Guardrails Server
    
    Guard->>Guard: Check settings.use_server
    Guard->>Guard: Check model_is_supported_server_side()
    
    alt Server-side execution enabled
        Guard->>ApiClient: _call_server(llm_api, num_reasks, ...)
        ApiClient->>ApiClient: Prepare ValidatePayload
        ApiClient->>Server: POST /guards/{name}/validate
        Server-->>ApiClient: ValidationOutcome
        ApiClient-->>Guard: ValidationOutcome
    else Local execution
        Guard->>Guard: Local validation flow
    end
```

**Sources:** [guardrails/guard.py:761-773](), [guardrails/api_client.py:66-84]()

### Server-Side Streaming

Streaming validation can also be delegated to the server:

```python
response = self._api_client.stream_validate(
    guard=self,
    payload=ValidatePayload.from_dict(payload),
    openai_api_key=get_call_kwarg("api_key"),
)

for fragment in response:
    validation_output = fragment
    yield ValidationOutcome(...)
```

**Sources:** [guardrails/api_client.py:86-117](), [guardrails/async_guard.py:505-535]()

---

## Summary: Validation System Data Flow

The complete data flow through the Core Validation System:

```mermaid
graph TB
    UserCode["User Code<br/>guard(llm_api, messages)"]
    
    subgraph "Guard Layer"
        GuardCall["Guard.__call__()"]
        GuardExecute["Guard._execute()"]
        GuardExec["Guard._exec()"]
    end
    
    subgraph "Runner Layer"
        RunnerCall["Runner.__call__()"]
        RunnerStep["Runner.step()"]
        Prepare["prepare()"]
        CallLLM["call()"]
        Parse["parse()"]
        Validate["validate()"]
        Introspect["introspect()"]
    end
    
    subgraph "LLM Integration"
        PromptCallable["PromptCallableBase"]
        LLMProvider["LLM API"]
    end
    
    subgraph "Validation Layer"
        ValidatorService["validator_service"]
        Validators["Validator.validate()"]
    end
    
    subgraph "Results"
        Call["Call History"]
        ValidationOutcome["ValidationOutcome"]
    end
    
    UserCode --> GuardCall
    GuardCall --> GuardExecute
    GuardExecute --> GuardExec
    GuardExec --> RunnerCall
    
    RunnerCall --> RunnerStep
    RunnerStep --> Prepare
    RunnerStep --> CallLLM
    RunnerStep --> Parse
    RunnerStep --> Validate
    RunnerStep --> Introspect
    
    CallLLM --> PromptCallable
    PromptCallable --> LLMProvider
    LLMProvider --> CallLLM
    
    Validate --> ValidatorService
    ValidatorService --> Validators
    Validators --> ValidatorService
    ValidatorService --> Validate
    
    RunnerStep --> Call
    Call --> ValidationOutcome
    ValidationOutcome --> UserCode
    
    Introspect -.->|Has reasks?| RunnerStep
```

**Sources:** All files in Core Validation System

---

# Page: Guard and AsyncGuard

# Guard and AsyncGuard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [tests/integration_tests/applications/test_text2sql.py](tests/integration_tests/applications/test_text2sql.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/test_async_guard.py](tests/unit_tests/test_async_guard.py)
- [tests/unit_tests/test_guard.py](tests/unit_tests/test_guard.py)
- [tests/unit_tests/test_llm_providers.py](tests/unit_tests/test_llm_providers.py)

</details>



## Purpose and Scope

`Guard` and `AsyncGuard` are the primary entry points for using the Guardrails validation framework. These classes orchestrate the entire validation lifecycle: they accept LLM API calls or raw outputs, apply validators, manage re-asking when validation fails, and track execution history. This page documents the Guard class interface, initialization patterns, configuration options, and execution methods.

For information about validators and validation logic, see [Validators and Validation Pipeline](#2.2). For details about re-asking mechanisms, see [Re-asking and Iteration Management](#2.3). For streaming execution, see [Streaming Validation](#2.5).

---

## Class Structure and Inheritance

Both `Guard` and `AsyncGuard` inherit from the shared interface `IGuard` (from `guardrails_api_client`) and are generic over an output type `OT` that represents the expected structure of validated output (string, dict, or list).

```mermaid
classDiagram
    class IGuard {
        +str id
        +str name
        +str description
        +List[ValidatorReference] validators
        +ModelSchema output_schema
        +Stack[Call] history
    }
    
    class Guard~OT~ {
        -ValidatorMap _validator_map
        -List[Validator] _validators
        -OutputTypes _output_type
        -GuardExecutionOptions _exec_opts
        -Tracer _tracer
        -HubTelemetry _hub_telemetry
        -GuardrailsApiClient _api_client
        +__init__(id, name, description, validators, output_schema)
        +configure(num_reasks, tracer, allow_metrics_collection)
        +__call__(llm_api, messages, num_reasks, metadata)
        +parse(llm_output, metadata, llm_api, num_reasks)
        +validate(llm_output, metadata)
        +use(validator, on)
        +use_many(*validators, on)
    }
    
    class AsyncGuard~OT~ {
        +async __call__(llm_api, messages, num_reasks, metadata)
        +async parse(llm_output, metadata, llm_api, num_reasks)
    }
    
    IGuard <|-- Guard
    IGuard <|-- AsyncGuard
```

**Sources:** [guardrails/guard.py:103-256](), [guardrails/guard.py:1337-1364]()

---

## Guard Initialization Patterns

`Guard` provides multiple initialization patterns to accommodate different schema definition approaches.

### Empty Guard with `.use()` and `.use_many()`

Create an empty `Guard` and programmatically add validators:

```python
guard = Guard().use(ValidatorA()).use(ValidatorB(), on="output")
guard = Guard().use_many(ValidatorA(), ValidatorB(), on="output")
```

The `.use()` method adds a single validator, while `.use_many()` adds multiple validators at once. The `on` parameter specifies where validators apply: `"output"` (default), `"prompt"`, `"instructions"`, `"messages"`, or `"msg_history"`.

### Guard.for_rail() and Guard.for_rail_string()

Initialize from RAIL (Reliable AI Language) specifications:

```python
# From file
guard = Guard.for_rail("path/to/spec.rail", num_reasks=1, name="my-guard")

# From string
guard = Guard.for_rail_string(rail_string, num_reasks=1, name="my-guard")
```

RAIL specs define output schemas, validators, prompts, and instructions in an XML-like format. The methods parse the RAIL spec into a `ProcessedSchema` containing JSON schema, validators, and execution options.

### Guard.for_pydantic()

Initialize from Pydantic models:

```python
guard = Guard.for_pydantic(
    output_class=MyModel,
    messages=[{"role": "user", "content": "prompt"}],
    num_reasks=1,
    output_formatter="jsonformer"
)
```

This method converts the Pydantic model into a JSON schema and extracts validators from field metadata. Supports both single models and lists of models.

### Guard.for_string()

Initialize for string output validation:

```python
guard = Guard.for_string(
    validators=[ValidatorA(), ValidatorB()],
    string_description="A description of the expected string",
    messages=[{"role": "user", "content": "prompt"}]
)
```

This creates a Guard specifically for validating string outputs.

```mermaid
graph TB
    subgraph "Initialization Methods"
        EmptyGuard["Guard()"]
        ForRail["Guard.for_rail(file)"]
        ForRailString["Guard.for_rail_string(string)"]
        ForPydantic["Guard.for_pydantic(model)"]
        ForString["Guard.for_string(validators)"]
    end
    
    subgraph "Schema Parsers"
        RAILParser["rail_file_to_schema()"]
        RAILStringParser["rail_string_to_schema()"]
        PydanticParser["pydantic_model_to_schema()"]
        StringParser["primitive_to_schema()"]
    end
    
    subgraph "Unified Representation"
        ProcessedSchema["ProcessedSchema<br/>json_schema<br/>validators<br/>validator_map<br/>output_type<br/>exec_opts"]
    end
    
    subgraph "Guard Instance"
        GuardInstance["Guard Instance<br/>output_schema: ModelSchema<br/>validators: List[ValidatorReference]<br/>_validator_map: ValidatorMap<br/>_validators: List[Validator]<br/>_output_type: OutputTypes"]
    end
    
    EmptyGuard --> GuardInstance
    ForRail --> RAILParser
    ForRailString --> RAILStringParser
    ForPydantic --> PydanticParser
    ForString --> StringParser
    
    RAILParser --> ProcessedSchema
    RAILStringParser --> ProcessedSchema
    PydanticParser --> ProcessedSchema
    StringParser --> ProcessedSchema
    
    ProcessedSchema --> GuardInstance
```

**Sources:** [guardrails/guard.py:380-410](), [guardrails/guard.py:418-466](), [guardrails/guard.py:480-527](), [guardrails/guard.py:537-611](), [guardrails/guard.py:627-687](), [guardrails/guard.py:989-1074](), [guardrails/guard.py:1076-1161]()

---

## Configuration

After initialization, configure the Guard using the `.configure()` method:

```python
guard.configure(
    num_reasks=2,
    tracer=my_tracer,
    allow_metrics_collection=True
)
```

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_reasks` | `Optional[int]` | Maximum number of times to re-ask the LLM when validation fails. Defaults to 1 if not set. |
| `tracer` | `Optional[Tracer]` | OpenTelemetry tracer for sending traces to observability sinks. **Deprecated**: Configure TracerProvider instead. |
| `allow_metrics_collection` | `Optional[bool]` | Whether to allow anonymous metrics collection. Falls back to `.guardrailsrc` configuration. |

The `configure()` method internally:
1. Sets `num_reasks` via `_set_num_reasks()` [guardrails/guard.py:284-292]()
2. Sets the tracer in the context store via `_set_tracer()` [guardrails/guard.py:294-306]()
3. Loads runtime configuration from `.guardrailsrc` via `_load_rc()` [guardrails/guard.py:308-310]()
4. Initializes Hub telemetry via `_configure_hub_telemtry()` [guardrails/guard.py:312-329]()

**Note:** `num_reasks` and `tracer` can also be set during initialization (for backward compatibility), but this is deprecated. Set them via `configure()` or pass them to `__call__()` / `parse()`.

**Sources:** [guardrails/guard.py:258-282](), [guardrails/guard.py:284-329]()

---

## Execution Methods

Guard provides three primary execution methods: `__call__()`, `parse()`, and `validate()`.

### __call__() - LLM Invocation with Validation

The main execution path that calls an LLM API and validates the output:

```python
outcome = guard(
    llm_api=completion_function,
    messages=[{"role": "user", "content": "prompt"}],
    prompt_params={"key": "value"},
    num_reasks=1,
    metadata={"meta_key": "meta_value"},
    full_schema_reask=True,
    stream=False
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `llm_api` | `Optional[Callable]` | LLM API function (e.g., `litellm.completion`, `openai.chat.completions.create`). |
| `messages` | `Optional[List[Dict]]` | Message history to pass to the LLM. |
| `prompt_params` | `Optional[Dict]` | Parameters to format into prompts. |
| `num_reasks` | `Optional[int]` | Max re-ask attempts. Defaults to 1. |
| `metadata` | `Optional[Dict]` | Metadata passed to validators. |
| `full_schema_reask` | `Optional[bool]` | Whether to regenerate the full schema on re-ask (True) or just incorrect values (False). Defaults to True for Pydantic guards. |
| `stream` | `bool` | Whether to use streaming validation. Defaults to False. |

The `__call__()` method:
1. Validates that `messages` are provided [guardrails/guard.py:911-917]()
2. Delegates to `_execute()` which creates a `Call` object and pushes it to history [guardrails/guard.py:775-777]()
3. Invokes `_exec()` which selects `Runner` or `StreamRunner` based on the `stream` parameter [guardrails/guard.py:837-857]()
4. Returns a `ValidationOutcome[OT]` containing the validated output and execution metadata [guardrails/guard.py:879]()

### parse() - Validate Pre-Existing Output

Validate output that was already generated by an LLM:

```python
outcome = guard.parse(
    llm_output="raw LLM output string",
    metadata={"meta_key": "value"},
    llm_api=completion_function,  # Optional, for re-asking
    num_reasks=0
)
```

The `parse()` method is similar to `__call__()` but accepts `llm_output` directly. If `llm_api` is provided and validation fails, it can re-ask the LLM. If `llm_api` is `None`, `num_reasks` defaults to 0.

### validate() - Validation Only

Perform validation without LLM interaction:

```python
outcome = guard.validate(
    llm_output="output to validate",
    metadata={"meta_key": "value"}
)
```

This method validates the output against the configured validators without calling any LLM. It always sets `num_reasks=0` and uses `parse()` internally with no `llm_api`.

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant _execute
    participant _exec
    participant Runner
    participant LLM as LLM Provider
    participant Validator
    participant History
    
    User->>Guard: guard(llm_api, messages, ...)
    Guard->>Guard: Validate messages provided
    Guard->>_execute: Call _execute
    _execute->>_execute: Create Call object
    _execute->>History: Push Call to history
    _execute->>_exec: Delegate execution
    _exec->>_exec: get_llm_ask() to wrap LLM API
    _exec->>_exec: Select Runner or StreamRunner
    _exec->>Runner: runner(call_log, prompt_params)
    
    loop For each iteration (up to num_reasks)
        Runner->>LLM: Invoke LLM with messages
        LLM-->>Runner: Raw LLM output
        Runner->>Runner: Parse output to structured data
        Runner->>Validator: Validate each field
        Validator-->>Runner: ValidationResult
        
        alt All validations pass
            Runner-->>_exec: Return Call with outcome
        else Has failures with on_fail=reask
            Runner->>Runner: Generate reask messages
            Note over Runner: Loop continues
        else Has failures with other actions
            Runner->>Runner: Apply fix/filter/noop/refrain
            Runner-->>_exec: Return Call with outcome
        end
    end
    
    _exec->>_exec: ValidationOutcome.from_guard_history()
    _exec-->>Guard: Return ValidationOutcome
    Guard-->>User: Return ValidationOutcome
```

**Sources:** [guardrails/guard.py:881-932](), [guardrails/guard.py:934-988](), [guardrails/guard.py:1163-1189](), [guardrails/guard.py:689-812](), [guardrails/guard.py:814-879]()

---

## ValidationOutcome Return Type

All execution methods return a `ValidationOutcome[OT]` object containing:

| Property | Type | Description |
|----------|------|-------------|
| `validated_output` | `Optional[OT]` | The validated and potentially fixed output. `None` if validation failed with filter/refrain. |
| `raw_llm_output` | `Optional[str]` | The raw string output from the LLM. |
| `validation_passed` | `bool` | Whether validation passed without failures. |
| `error` | `Optional[str]` | Error message if validation failed. |
| `validation_summary` | `ValidationSummary` | Summary of all validation results. |

For streaming execution, `__call__()` returns `Iterator[ValidationOutcome[OT]]` (sync) or `AsyncIterator[ValidationOutcome[OT]]` (async).

**Sources:** [guardrails/classes/validation_outcome.py]()

---

## Synchronous vs Asynchronous Execution

### Guard (Synchronous)

`Guard` uses synchronous execution patterns:
- `__call__()` returns `ValidationOutcome[OT]` or `Iterator[ValidationOutcome[OT]]`
- Uses `Runner` and `StreamRunner` [guardrails/guard.py:839-878]()
- LLM providers wrapped in `PromptCallableBase` subclasses like `LiteLLMCallable`, `ArbitraryCallable` [guardrails/llm_providers.py:146-258]()

### AsyncGuard (Asynchronous)

`AsyncGuard` provides async equivalents:
- `async __call__()` returns `ValidationOutcome[OT]` or `AsyncIterator[ValidationOutcome[OT]]`
- Uses `AsyncRunner` and `AsyncStreamRunner` [guardrails/guard.py:1472-1518]()
- LLM providers wrapped in `AsyncPromptCallableBase` subclasses like `AsyncLiteLLMCallable`, `AsyncArbitraryCallable` [guardrails/llm_providers.py:613-724]()

The initialization patterns are identical for both classes:
- `AsyncGuard.for_rail()`, `AsyncGuard.for_pydantic()`, `AsyncGuard.for_string()`, etc.

```mermaid
graph LR
    subgraph "Sync Execution"
        SyncGuard["Guard"]
        SyncCall["__call__()"]
        SyncRunner["Runner"]
        SyncStreamRunner["StreamRunner"]
        SyncProvider["LiteLLMCallable<br/>ArbitraryCallable"]
    end
    
    subgraph "Async Execution"
        AsyncGuard["AsyncGuard"]
        AsyncCall["async __call__()"]
        AsyncRunner["AsyncRunner"]
        AsyncStreamRunner["AsyncStreamRunner"]
        AsyncProvider["AsyncLiteLLMCallable<br/>AsyncArbitraryCallable"]
    end
    
    SyncGuard --> SyncCall
    SyncCall --> SyncRunner
    SyncCall --> SyncStreamRunner
    SyncRunner --> SyncProvider
    SyncStreamRunner --> SyncProvider
    
    AsyncGuard --> AsyncCall
    AsyncCall --> AsyncRunner
    AsyncCall --> AsyncStreamRunner
    AsyncRunner --> AsyncProvider
    AsyncStreamRunner --> AsyncProvider
```

**Sources:** [guardrails/guard.py:1337-1518](), [guardrails/llm_providers.py:587-881](), [guardrails/run/async_runner.py](), [guardrails/run/async_stream_runner.py]()

---

## Internal Components and Data Flow

### Validator Map and Validator List

Guard maintains two validator collections:

1. **`_validator_map: ValidatorMap`** - Maps validator attachment points (`"$"` for root, `"$.field"` for fields, `"prompt"`, `"instructions"`, `"messages"`) to lists of validators [guardrails/guard.py:195]()
2. **`_validators: List[Validator]`** - Flattened list of all validator instances [guardrails/guard.py:196]()

The `_fill_validator_map()` method populates the validator map from the `validators` (list of `ValidatorReference`) by instantiating actual `Validator` objects [guardrails/guard.py:331-355](). The `_fill_validators()` method flattens the map into a list [guardrails/guard.py:357-362]().

### Output Schema and Type

Guard stores output schema information:

1. **`output_schema: ModelSchema`** - The JSON schema representation [guardrails/guard.py:124]()
2. **`_output_type: OutputTypes`** - Enum indicating STRING, LIST, or DICT [guardrails/guard.py:197]()
3. **`_base_model: Optional[ModelOrListOfModels]`** - The original Pydantic model if initialized via `for_pydantic()` [guardrails/guard.py:192]()

### Execution Options

`_exec_opts: GuardExecutionOptions` stores execution configuration like `messages`, `reask_messages`, and other options that may be set during initialization (e.g., from RAIL or Pydantic guards) [guardrails/guard.py:198]().

### History Tracking

`history: Stack[Call]` maintains a stack of all guard executions [guardrails/guard.py:125](). Each `__call__()` or `parse()` invocation creates a new `Call` object containing iterations, inputs, outputs, and validation results. See [History and Call Tracking](#8.1) for details.

```mermaid
graph TB
    subgraph "Guard Instance State"
        OutputSchema["output_schema: ModelSchema"]
        Validators["validators: List[ValidatorReference]"]
        ValidatorMap["_validator_map: ValidatorMap<br/>{<br/>  '$': [Validator, ...],<br/>  '$.field': [Validator, ...],<br/>  'prompt': [Validator, ...]<br/>}"]
        ValidatorList["_validators: List[Validator]"]
        OutputType["_output_type: OutputTypes"]
        ExecOpts["_exec_opts: GuardExecutionOptions"]
        History["history: Stack[Call]"]
    end
    
    subgraph "Initialization"
        InitMethod["for_rail() / for_pydantic() / etc"]
        ProcessedSchema["ProcessedSchema"]
    end
    
    subgraph "Runtime Population"
        FillValidatorMap["_fill_validator_map()"]
        FillValidators["_fill_validators()"]
    end
    
    InitMethod --> ProcessedSchema
    ProcessedSchema --> OutputSchema
    ProcessedSchema --> Validators
    ProcessedSchema --> OutputType
    ProcessedSchema --> ExecOpts
    
    Validators --> FillValidatorMap
    FillValidatorMap --> ValidatorMap
    ValidatorMap --> FillValidators
    FillValidators --> ValidatorList
```

**Sources:** [guardrails/guard.py:123-208](), [guardrails/guard.py:331-362](), [guardrails/classes/execution/guard_execution_options.py]()

---

## Guardrails as a Service Integration

When `settings.use_server` is `True`, Guard integrates with the Guardrails API server:

1. On initialization, if a `name` is provided, Guard attempts to fetch the guard configuration from the server [guardrails/guard.py:218-240]()
2. If not found, it creates a new guard on the server via `_save()` [guardrails/guard.py:242]()
3. During execution, if the LLM model is supported server-side, `_call_server()` sends validation requests to the remote API [guardrails/guard.py:761-773]()

The `GuardrailsApiClient` handles communication with the server [guardrails/api_client.py:23-121]().

**Sources:** [guardrails/guard.py:210-244](), [guardrails/guard.py:1191-1253](), [guardrails/api_client.py:23-121]()

---

## Context Management and Telemetry

Guard manages execution context using Python's `contextvars` for thread-safe state tracking:

- `set_guard_name()` stores the guard name [guardrails/guard.py:740]()
- `set_call_kwargs()` stores call parameters [guardrails/guard.py:737]()
- `set_tracer()` and `set_tracer_context()` manage OpenTelemetry tracers [guardrails/guard.py:738-739]()

The execution wraps the guard call with `wrap_with_otel_context()` to preserve OpenTelemetry context across framework boundaries [guardrails/guard.py:798]().

```mermaid
graph TB
    subgraph "Context Management"
        GuardContext["contextvars.Context"]
        GuardName["GUARD_NAME_KEY"]
        CallKwargs["CALL_KWARGS_KEY"]
        TracerKey["TRACER_KEY"]
        TracerCtx["TRACER_CONTEXT_KEY"]
    end
    
    subgraph "Guard Execution"
        Execute["_execute()"]
        SetContext["set_guard_name()<br/>set_call_kwargs()<br/>set_tracer()<br/>set_tracer_context()"]
        WrapOtel["wrap_with_otel_context()"]
        ActualExec["__exec()"]
    end
    
    subgraph "Telemetry"
        HubTelemetry["HubTelemetry"]
        TraceGuard["trace_guard_execution()"]
    end
    
    Execute --> SetContext
    SetContext --> GuardContext
    GuardContext --> GuardName
    GuardContext --> CallKwargs
    GuardContext --> TracerKey
    GuardContext --> TracerCtx
    
    Execute --> WrapOtel
    WrapOtel --> ActualExec
    
    Execute --> TraceGuard
    TraceGuard --> HubTelemetry
```

**Sources:** [guardrails/guard.py:737-740](), [guardrails/guard.py:792-812](), [guardrails/stores/context.py](), [guardrails/telemetry/__init__.py]()

---

## Key File References

- **Guard class definition:** [guardrails/guard.py:103-1335]()
- **AsyncGuard class definition:** [guardrails/guard.py:1337-1518]()
- **LLM provider integration:** [guardrails/llm_providers.py]()
- **Runner implementations:** [guardrails/run/runner.py](), [guardrails/run/stream_runner.py](), [guardrails/run/async_runner.py](), [guardrails/run/async_stream_runner.py]()
- **Schema parsing:** [guardrails/schema/rail_schema.py](), [guardrails/schema/pydantic_schema.py](), [guardrails/schema/primitive_schema.py]()
- **API client:** [guardrails/api_client.py]()
- **Context management:** [guardrails/stores/context.py]()

---

# Page: Validators and Validation Pipeline

# Validators and Validation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/datatypes.py](guardrails/datatypes.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [guardrails/validators/__init__.py](guardrails/validators/__init__.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)
- [tests/unit_tests/test_datatypes.py](tests/unit_tests/test_datatypes.py)
- [tests/unit_tests/test_skeleton.py](tests/unit_tests/test_skeleton.py)

</details>



This document covers the core validation system in Guardrails, including the `Validator` base class, the validation pipeline architecture, and the runner system that orchestrates validation execution. This covers how individual validators work, how they're organized into validation maps, and how the validation pipeline processes LLM outputs through multiple validation stages.

For information about creating custom validators, see [Creating Custom Validators](#3.2). For details about the Guardrails Hub validator ecosystem, see [Guardrails Hub Ecosystem](#3). For information about Guard classes that coordinate validation execution, see [Guard and AsyncGuard](#2.1).

## Core Validation Architecture

The Guardrails validation system is built around a layered architecture where validators are organized into validation maps, executed by runners, and coordinated through a validation pipeline.

### Validation System Overview

```mermaid
graph TB
    subgraph "Validation Input"
        LLMOutput["LLM Raw Output"]
        ParsedOutput["Parsed Output"]
        ValidationMap["Validator Map"]
    end
    
    subgraph "Validation Orchestration"
        Runner["Runner/AsyncRunner"]
        StreamRunner["StreamRunner/AsyncStreamRunner"]
        ValidatorService["validator_service"]
    end
    
    subgraph "Validator Execution"
        ValidatorBase["Validator Base Class"]
        ValidatorRegistry["validators_registry"]
        ValidatorInstances["Validator Instances"]
    end
    
    subgraph "Validation Output"
        ValidationResult["ValidationResult"]
        ValidationOutcome["ValidationOutcome"]
        ReaskLogic["ReAsk Logic"]
    end
    
    LLMOutput --> Runner
    ParsedOutput --> ValidatorService
    ValidationMap --> ValidatorService
    Runner --> ValidatorService
    StreamRunner --> ValidatorService
    
    ValidatorService --> ValidatorBase
    ValidatorRegistry --> ValidatorInstances
    ValidatorBase --> ValidatorInstances
    
    ValidatorInstances --> ValidationResult
    ValidationResult --> ValidationOutcome
    ValidationResult --> ReaskLogic
    
    style ValidatorService fill:#e1f5fe
    style ValidatorBase fill:#f3e5f5
    style ValidationResult fill:#fff3e0
```

Sources: [guardrails/validator_base.py:1-622](), [guardrails/run/runner.py:1-526](), [guardrails/run/stream_runner.py:1-336]()

### Validation Pipeline Flow

The validation pipeline processes LLM outputs through multiple stages, with each stage handling different aspects of validation and error recovery.

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant Parser as "Output Parser"
    participant ValidatorService as "validator_service"
    participant ValidatorMap as "Validator Map"
    participant ValidatorInstance as "Validator Instance"
    participant ValidationResult as "ValidationResult"
    
    Runner->>Parser: "parse(raw_output)"
    Parser->>Runner: "parsed_output"
    
    Runner->>ValidatorService: "validate(parsed_output, validator_map)"
    ValidatorService->>ValidatorMap: "get_validators_for_path($)"
    ValidatorMap->>ValidatorService: "validator_instances[]"
    
    loop For each validator
        ValidatorService->>ValidatorInstance: "validate(value, metadata)"
        ValidatorInstance->>ValidatorService: "ValidationResult"
        ValidatorService->>ValidatorService: "process_validation_result()"
    end
    
    ValidatorService->>Runner: "validated_output"
    Runner->>Runner: "introspect(validated_output)"
    
    alt Has ReAsk
        Runner->>Runner: "prepare_to_loop(reasks)"
        Runner->>Runner: "step(attempt_number + 1)"
    else Validation Complete
        Runner->>Runner: "return ValidationOutcome"
    end
```

Sources: [guardrails/run/runner.py:443-481](), [guardrails/validator_base.py:234-243]()

## Validator Base Class

The `Validator` class serves as the foundation for all validation logic in Guardrails. It defines the interface for validation execution, supports both synchronous and asynchronous validation, and provides streaming validation capabilities.

### Validator Class Structure

```mermaid
classDiagram
    class Validator {
        +rail_alias: str
        +run_in_separate_process: bool
        +override_value_on_pass: bool
        +required_metadata_keys: List[str]
        +on_fail_descriptor: OnFailAction
        +validation_endpoint: str
        +use_local: bool
        
        +validate(value, metadata) ValidationResult
        +async_validate(value, metadata) ValidationResult
        +validate_stream(chunk, metadata) ValidationResult
        +async_validate_stream(chunk, metadata) ValidationResult
        +_validate(value, metadata) ValidationResult
        +_inference(model_input) Any
        +_inference_local(model_input) Any
        +_inference_remote(model_input) Any
        +to_prompt(with_keywords) str
        +get_args() Dict
    }
    
    class ValidationResult {
        <<abstract>>
    }
    
    class PassResult {
        +validated_chunk: Any
        +metadata: Dict
    }
    
    class FailResult {
        +validated_chunk: Any
        +error_message: str
        +error_spans: List[ErrorSpan]
        +metadata: Dict
    }
    
    Validator --> ValidationResult
    ValidationResult <|-- PassResult
    ValidationResult <|-- FailResult
```

Sources: [guardrails/validator_base.py:94-533](), [guardrails/classes/validation/validation_result.py]()

### Validator Registry System

The validator registry manages the mapping between validator names and their corresponding classes, enabling dynamic validator discovery and instantiation.

```mermaid
graph TB
    subgraph "Validator Registration"
        RegisterDecorator["@register_validator(name, data_type)"]
        ValidatorsRegistry["validators_registry: Dict[str, Type[Validator]]"]
        TypesToValidators["types_to_validators: Dict[str, List[str]]"]
    end
    
    subgraph "Validator Discovery"
        GetValidatorClass["get_validator_class(name)"]
        TryImportHub["try_to_import_hub()"]
        HubValidators["guardrails.hub validators"]
    end
    
    subgraph "Validator Instantiation"
        ValidatorFactory["validator_factory(name, validate_fn)"]
        ValidatorInstance["Validator Instance"]
        ValidatorUtils["validator_utils.get_validator()"]
    end
    
    RegisterDecorator --> ValidatorsRegistry
    RegisterDecorator --> TypesToValidators
    
    GetValidatorClass --> ValidatorsRegistry
    GetValidatorClass --> TryImportHub
    TryImportHub --> HubValidators
    HubValidators --> ValidatorsRegistry
    
    ValidatorFactory --> ValidatorInstance
    ValidatorUtils --> GetValidatorClass
    ValidatorUtils --> ValidatorInstance
    
    style ValidatorsRegistry fill:#e1f5fe
    style GetValidatorClass fill:#f3e5f5
```

Sources: [guardrails/validator_base.py:536-622](), [guardrails/utils/validator_utils.py:111-149]()

## Validation Pipeline Execution

The validation pipeline coordinates multiple validators and handles complex validation scenarios including re-asking, streaming, and error recovery.

### Validation Map Structure

Validation maps organize validators by their target paths in the output schema, enabling targeted validation of specific parts of the LLM output.

| Path | Validators | Purpose |
|------|------------|---------|
| `$` | Root-level validators | Validate entire output |
| `$.field_name` | Field-specific validators | Validate individual fields |
| `messages` | Message validators | Validate input messages |
| `prompt` | Prompt validators | Validate prompt content |

### Validation Execution Flow

```mermaid
graph TB
    subgraph "Input Processing"
        RawOutput["Raw LLM Output"]
        ParsedOutput["parse_llm_output()"]
        PruneExtraKeys["prune_extra_keys()"]
        CoerceTypes["coerce_types()"]
    end
    
    subgraph "Validation Execution"
        ValidatorService["validator_service.validate()"]
        ValidatorMap["Validator Map Lookup"]
        ValidatorLoop["For Each Validator"]
        ValidatorExecute["validator.validate()"]
    end
    
    subgraph "Result Processing"
        ValidationResult["ValidationResult"]
        PostProcess["post_process_validation()"]
        ValidatedOutput["Validated Output"]
        ReaskIntrospection["introspect(validated_output)"]
    end
    
    RawOutput --> ParsedOutput
    ParsedOutput --> PruneExtraKeys
    PruneExtraKeys --> CoerceTypes
    CoerceTypes --> ValidatorService
    
    ValidatorService --> ValidatorMap
    ValidatorMap --> ValidatorLoop
    ValidatorLoop --> ValidatorExecute
    ValidatorExecute --> ValidationResult
    
    ValidationResult --> PostProcess
    PostProcess --> ValidatedOutput
    ValidatedOutput --> ReaskIntrospection
    
    style ValidatorService fill:#e1f5fe
    style ValidationResult fill:#f3e5f5
```

Sources: [guardrails/run/runner.py:443-481](), [guardrails/utils/parsing_utils.py]()

## Runner System

The runner system orchestrates validation execution across different execution modes: synchronous, asynchronous, and streaming. Each runner type handles specific execution patterns while sharing common validation logic.

### Runner Class Hierarchy

```mermaid
classDiagram
    class Runner {
        +output_type: OutputTypes
        +output_schema: Dict
        +validation_map: ValidatorMap
        +num_reasks: int
        +api: PromptCallableBase
        
        +__call__(call_log, prompt_params) Call
        +step(index, output_schema, call_log) Iteration
        +prepare(call_log, messages, prompt_params) MessageHistory
        +call(messages, api, output) LLMResponse
        +parse(output, output_schema) Tuple
        +validate(iteration, parsed_output) Any
        +introspect(validated_output) Tuple
    }
    
    class AsyncRunner {
        +api: AsyncPromptCallableBase
        +async_run(call_log, prompt_params) Call
        +async_step(index, output_schema, call_log) Iteration
        +async_prepare(call_log, messages, prompt_params) MessageHistory
        +async_call(messages, api, output) LLMResponse
        +async_validate(iteration, parsed_output) Any
    }
    
    class StreamRunner {
        +step(index, api, messages) Iterator[ValidationOutcome]
        +get_chunk_text(chunk, api) str
        +is_last_chunk(chunk, api) bool
        +parse(output, output_schema, verified) Tuple
    }
    
    class AsyncStreamRunner {
        +async_step(index, output_schema, call_log) AsyncIterator[ValidationOutcome]
        +async_run(call_log, prompt_params) AsyncIterator[ValidationOutcome]
    }
    
    Runner <|-- AsyncRunner
    Runner <|-- StreamRunner
    AsyncRunner <|-- AsyncStreamRunner
    StreamRunner <|-- AsyncStreamRunner
```

Sources: [guardrails/run/runner.py:40-526](), [guardrails/run/async_runner.py:29-379](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_stream_runner.py:36-341]()

### Validation Step Execution

Each runner executes validation through a structured step process that handles preparation, LLM calling, parsing, validation, and introspection.

```mermaid
graph TB
    subgraph "Step Execution"
        StepStart["step(index, output_schema, call_log)"]
        CreateIteration["Create Iteration"]
        PreparePhase["prepare(messages, prompt_params)"]
        CallPhase["call(messages, api, output)"]
        ParsePhase["parse(raw_output, output_schema)"]
        ValidatePhase["validate(parsed_output, output_schema)"]
        IntrospectPhase["introspect(validated_output)"]
        StepComplete["Return Iteration"]
    end
    
    subgraph "Validation Details"
        ValidatorService["validator_service.validate()"]
        ValidatorMap["validation_map lookup"]
        ValidatorExecution["validator.validate() for each"]
        PostProcessing["post_process_validation()"]
    end
    
    subgraph "Error Handling"
        ParsingError["Parsing Error → ReAsk"]
        ValidationError["Validation Error → ReAsk"]
        ExceptionHandling["Exception → Iteration.error"]
    end
    
    StepStart --> CreateIteration
    CreateIteration --> PreparePhase
    PreparePhase --> CallPhase
    CallPhase --> ParsePhase
    ParsePhase --> ValidatePhase
    ValidatePhase --> IntrospectPhase
    IntrospectPhase --> StepComplete
    
    ValidatePhase --> ValidatorService
    ValidatorService --> ValidatorMap
    ValidatorMap --> ValidatorExecution
    ValidatorExecution --> PostProcessing
    
    ParsePhase --> ParsingError
    ValidatePhase --> ValidationError
    StepStart --> ExceptionHandling
    
    style ValidatorService fill:#e1f5fe
    style ValidatorExecution fill:#f3e5f5
```

Sources: [guardrails/run/runner.py:203-285](), [guardrails/run/async_runner.py:128-211]()

## Streaming Validation

Streaming validation enables real-time validation of LLM outputs as they are generated, supporting both synchronous and asynchronous streaming patterns.

### Streaming Validation Architecture

```mermaid
graph TB
    subgraph "Stream Input"
        LLMStream["LLM Stream Output"]
        ChunkExtraction["get_chunk_text(chunk, api)"]
        ChunkAccumulation["Fragment Accumulation"]
        ChunkingStrategy["_chunking_function(chunk)"]
    end
    
    subgraph "Streaming Validation"
        ValidateStream["validate_stream(chunk, metadata)"]
        AccumulatedChunks["accumulated_chunks"]
        ChunkValidation["validate(chunk_to_validate)"]
        ContextVars["Context Variables (Async)"]
    end
    
    subgraph "Stream Output"
        ValidationOutcome["ValidationOutcome"]
        StreamGenerator["Iterator/AsyncIterator"]
        ChunkResults["Chunk-by-chunk Results"]
    end
    
    LLMStream --> ChunkExtraction
    ChunkExtraction --> ChunkAccumulation
    ChunkAccumulation --> ChunkingStrategy
    ChunkingStrategy --> ValidateStream
    
    ValidateStream --> AccumulatedChunks
    AccumulatedChunks --> ChunkValidation
    ChunkValidation --> ValidationOutcome
    ValidationOutcome --> StreamGenerator
    StreamGenerator --> ChunkResults
    
    ContextVars --> AccumulatedChunks
    
    style ValidateStream fill:#e1f5fe
    style ChunkValidation fill:#f3e5f5
```

Sources: [guardrails/run/stream_runner.py:125-185](), [guardrails/run/async_stream_runner.py:142-276](), [guardrails/validator_base.py:292-367]()

### Streaming Validation Flow

The streaming validation process handles partial content validation and chunk accumulation strategies.

```mermaid
sequenceDiagram
    participant Stream as "LLM Stream"
    participant StreamRunner as "StreamRunner"
    participant ValidatorService as "validator_service"
    participant Validator as "Validator"
    participant ChunkAccumulator as "Chunk Accumulator"
    
    loop For each chunk
        Stream->>StreamRunner: "yield chunk"
        StreamRunner->>StreamRunner: "get_chunk_text(chunk)"
        StreamRunner->>ChunkAccumulator: "accumulate_chunk(text)"
        ChunkAccumulator->>ChunkAccumulator: "_chunking_function(accumulated)"
        
        alt Sufficient content for validation
            ChunkAccumulator->>ValidatorService: "validate_stream(chunk, context_vars)"
            ValidatorService->>Validator: "validate_stream(chunk, metadata)"
            Validator->>ValidatorService: "ValidationResult"
            ValidatorService->>StreamRunner: "ValidationResult"
            StreamRunner->>StreamRunner: "yield ValidationOutcome"
        else Insufficient content
            ChunkAccumulator->>StreamRunner: "None (continue accumulating)"
        end
    end
    
    StreamRunner->>StreamRunner: "validate_remainder()"
    StreamRunner->>StreamRunner: "yield final ValidationOutcome"
```

Sources: [guardrails/run/stream_runner.py:125-185](), [guardrails/validator_base.py:292-367]()

## Validation Execution Modes

The validation system supports multiple execution modes to handle different use cases and performance requirements.

### Execution Mode Comparison

| Mode | Class | Use Case | Key Features |
|------|-------|----------|-------------|
| Synchronous | `Runner` | Standard validation | Simple, blocking execution |
| Asynchronous | `AsyncRunner` | Concurrent validation | Non-blocking, async/await |
| Streaming | `StreamRunner` | Real-time validation | Chunk-by-chunk processing |
| Async Streaming | `AsyncStreamRunner` | Concurrent streaming | Non-blocking + streaming |

### Validation Context Management

```mermaid
graph TB
    subgraph "Synchronous Context"
        SyncValidator["Validator.validate()"]
        SyncMetadata["metadata: Dict"]
        SyncValidationMap["validation_map"]
    end
    
    subgraph "Asynchronous Context"
        AsyncValidator["Validator.async_validate()"]
        AsyncMetadata["metadata: Dict"]
        AsyncValidationMap["validation_map"]
        AsyncContext["Context Variables"]
    end
    
    subgraph "Streaming Context"
        StreamValidator["Validator.validate_stream()"]
        StreamMetadata["metadata: Dict"]
        StreamAccumulation["accumulated_chunks"]
        StreamContextVars["stream_context_vars"]
    end
    
    subgraph "Shared Validation Infrastructure"
        ValidatorService["validator_service"]
        ValidationResults["ValidationResult Processing"]
        PostProcessing["post_process_validation()"]
    end
    
    SyncValidator --> ValidatorService
    AsyncValidator --> ValidatorService
    StreamValidator --> ValidatorService
    
    ValidatorService --> ValidationResults
    ValidationResults --> PostProcessing
    
    AsyncContext --> AsyncValidator
    StreamContextVars --> StreamValidator
    
    style ValidatorService fill:#e1f5fe
    style ValidationResults fill:#f3e5f5
```

Sources: [guardrails/validator_base.py:234-376](), [guardrails/run/async_stream_runner.py:125-141]()

---

# Page: Re-asking and Iteration Management

# Re-asking and Iteration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/actions/reask.py](guardrails/actions/reask.py)
- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/classes/history/call.py](guardrails/classes/history/call.py)
- [guardrails/classes/history/call_inputs.py](guardrails/classes/history/call_inputs.py)
- [guardrails/classes/history/inputs.py](guardrails/classes/history/inputs.py)
- [guardrails/classes/history/iteration.py](guardrails/classes/history/iteration.py)
- [guardrails/classes/history/outputs.py](guardrails/classes/history/outputs.py)
- [guardrails/classes/llm/llm_response.py](guardrails/classes/llm/llm_response.py)
- [guardrails/classes/validation/validation_result.py](guardrails/classes/validation/validation_result.py)
- [guardrails/classes/validation/validator_logs.py](guardrails/classes/validation/validator_logs.py)
- [guardrails/classes/validation_outcome.py](guardrails/classes/validation_outcome.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)

</details>



This document covers Guardrails' re-asking and iteration management system, which handles validation failures by automatically generating follow-up prompts to the LLM and tracking multiple validation rounds within a single Guard execution.

For information about the core validation pipeline, see [Validators and Validation Pipeline](#2.2). For LLM provider integration details, see [LLM Provider Integration](#2.4).

## Core Architecture

### Call and Iteration Hierarchy

The system uses a hierarchical structure to track Guard executions and validation rounds:

```mermaid
graph TB
    subgraph "Guard Execution"
        GuardCall["Guard.__call__<br/>or Guard.parse"]
        RunnerCall["Runner.__call__(call_log, prompt_params)"]
    end
    
    subgraph "Call Tracking"
        Call["Call<br/>guardrails/classes/history/call.py"]
        CallInputs["CallInputs<br/>(llm_api, messages, prompt_params, num_reasks)"]
        IterationStack["iterations: Stack&lt;Iteration&gt;<br/>(Validation rounds)"]
        
        Call --> CallInputs
        Call --> IterationStack
    end
    
    subgraph "Individual Iterations"
        Iteration1["Iteration 0<br/>(Initial attempt, index=0)"]
        Iteration2["Iteration 1<br/>(First reask, index=1)"]
        IterationN["Iteration N<br/>(Final reask, index=num_reasks)"]
        
        IterationStack --> Iteration1
        IterationStack --> Iteration2  
        IterationStack --> IterationN
    end
    
    subgraph "Iteration Data"
        Inputs["Inputs<br/>(llm_api, messages, prompt_params, metadata)"]
        Outputs["Outputs<br/>(llm_response_info, parsed_output,<br/>validation_response, reasks)"]
        
        Iteration1 --> Inputs
        Iteration1 --> Outputs
    end
    
    GuardCall --> RunnerCall
    RunnerCall --> Call
```

#### Key Classes

| Class | Responsibility | Key Properties | Location |
|-------|----------------|----------------|----------|
| `Call` | Tracks complete Guard execution | `iterations`, `validation_response`, `guarded_output`, `status` | [guardrails/classes/history/call.py:31-44]() |
| `Iteration` | Tracks single validation round | `inputs`, `outputs`, `reasks`, `validation_response` | [guardrails/classes/history/iteration.py:21-32]() |
| `Inputs` | LLM call parameters | `llm_api`, `messages`, `prompt_params`, `num_reasks` | [guardrails/classes/history/inputs.py:13-32]() |
| `Outputs` | Validation results | `llm_response_info`, `parsed_output`, `validation_response`, `reasks` | [guardrails/classes/history/outputs.py:22-43]() |

**Sources**: [guardrails/classes/history/call.py:31-73](), [guardrails/classes/history/iteration.py:21-62](), [guardrails/classes/history/call_inputs.py:10-40](), [guardrails/classes/history/inputs.py:13-45](), [guardrails/classes/history/outputs.py:22-82]()

### ReAsk Types and Trigger Conditions

The system generates different types of reask objects based on validation failure modes:

```mermaid
graph TD
    ValidationFailure["Validation Failure"]
    
    ParseError["JSON Parse Error"]
    SchemaError["Schema Validation Error"] 
    FieldError["Field Validation Error"]
    
    NonParseableReAsk["NonParseableReAsk<br/>guardrails/actions/reask.py:94"]
    SkeletonReAsk["SkeletonReAsk<br/>guardrails/actions/reask.py:84"]
    FieldReAsk["FieldReAsk<br/>guardrails/actions/reask.py:70"]
    
    ValidationFailure --> ParseError
    ValidationFailure --> SchemaError
    ValidationFailure --> FieldError
    
    ParseError --> NonParseableReAsk
    SchemaError --> SkeletonReAsk
    FieldError --> FieldReAsk
    
    NonParseableReAsk --> FullSchemaReask["Full Schema Re-ask"]
    SkeletonReAsk --> FullSchemaReask
    FieldReAsk --> FieldLevelReask["Field-Level Re-ask"]
```

**Sources**: [guardrails/actions/reask.py:94-101](), [guardrails/actions/reask.py:84-91](), [guardrails/actions/reask.py:70-82](), [guardrails/actions/reask.py:31-67]()

## Iteration Management System

### Call Execution Flow

The `Call` class manages the complete execution lifecycle and aggregates results across all iterations:

| Property | Description | Source Location |
|----------|-------------|-----------------|
| `iterations` | Stack of all validation rounds | [guardrails/classes/history/call.py:46-49]() |
| `validation_response` | Merged validation results | [guardrails/classes/history/call.py:210-252]() |
| `guarded_output` | Final validated output | [guardrails/classes/history/call.py:264-294]() |
| `reasks` | Unresolved reask objects | [guardrails/classes/history/call.py:297-305]() |
| `status` | Overall execution status | [guardrails/classes/history/call.py:364-373]() |

#### Runner Iteration Loop

The `Runner.__call__` method manages the iteration loop, executing up to `num_reasks + 1` iterations:

```mermaid
flowchart TD
    RunnerCall["Runner.__call__(call_log, prompt_params)"]
    InitLoop["for index in range(num_reasks + 1)"]
    
    StepExec["Runner.step(index, api, messages, prompt_params, output_schema, output, call_log)"]
    
    DoLoop["Runner.do_loop(index, iteration.reasks)"]
    HasReasks{"Has Reasks AND<br/>index < num_reasks?"}
    
    PrepareToLoop["Runner.prepare_to_loop(reasks, output_schema, parsed_output, validated_output, prompt_params)"]
    UpdateSchema["Returns: (new_output_schema, new_messages)"]
    
    ReturnCall["Return call_log"]
    
    RunnerCall --> InitLoop
    InitLoop --> StepExec
    StepExec --> DoLoop
    DoLoop --> HasReasks
    HasReasks -->|Yes| PrepareToLoop
    PrepareToLoop --> UpdateSchema
    UpdateSchema --> InitLoop
    HasReasks -->|No| ReturnCall
```

The iteration control logic:

| Method | Purpose | Key Logic | Location |
|--------|---------|-----------|----------|
| `Runner.do_loop()` | Determines if another iteration is needed | `if reasks and attempt_number < self.num_reasks: return True` | [guardrails/run/runner.py:493-497]() |
| `Runner.prepare_to_loop()` | Prepares prompt and schema for next iteration | Calls `get_reask_setup()` to generate reask prompt | [guardrails/run/runner.py:499-522]() |
| `Runner.step()` | Executes a single validation iteration | Calls prepare, call, parse, validate, introspect | [guardrails/run/runner.py:203-285]() |

**Sources**: [guardrails/run/runner.py:143-201](), [guardrails/run/runner.py:493-522](), [guardrails/run/runner.py:203-285](), [guardrails/classes/history/call.py:46-49]()

### Output Merging and Aggregation

The system merges outputs from multiple iterations using the `merge_reask_output` function:

```mermaid
graph LR
    subgraph "Iteration 1"
        Response1["Initial Response<br/>{user: 'John', age: ReAsk}"]
        ValidationResult1["ValidationResult<br/>age field fails"]
    end
    
    subgraph "Iteration 2" 
        ReaskPrompt["Reask Prompt<br/>'Fix the age field'"]
        Response2["Reask Response<br/>{age: 25}"]
        ValidationResult2["ValidationResult<br/>age passes"]
    end
    
    subgraph "Merged Output"
        MergedResponse["merge_reask_output()<br/>{user: 'John', age: 25}"]
    end
    
    Response1 --> ReaskPrompt
    ReaskPrompt --> Response2
    Response1 --> MergedResponse
    Response2 --> MergedResponse
```

#### Merge Logic

The `Call.validation_response` property automatically merges validation responses from all iterations:

```python
# From guardrails/classes/history/call.py:237-251
current_index = 1
merged_validation_responses = self.iterations.first.validation_response
while current_index < number_of_iterations:
    current_validation_output = self.iterations.at(current_index).validation_response
    merged_validation_responses = merge_reask_output(
        merged_validation_responses, current_validation_output
    )
    current_index = current_index + 1
```

The `merge_reask_output` function handles three cases:

| Current Value | New Value | Result | Behavior |
|---------------|-----------|--------|----------|
| `FieldReAsk` | Valid value | Valid value | Replaces reask with fixed value |
| Valid value | `FieldReAsk` | Valid value | Keeps existing valid value |
| `FieldReAsk` | `FieldReAsk` | `FieldReAsk` | Keeps the reask (still invalid) |

**Sources**: [guardrails/actions/reask.py:615-670](), [guardrails/classes/history/call.py:216-252](), [guardrails/actions/reask.py:589-612]()

## Reask Prompt Generation

### get_reask_setup Function

The `get_reask_setup` function is called by `Runner.prepare_to_loop` to generate the next iteration's prompt and schema:

```mermaid
flowchart TB
    PrepareToLoop["Runner.prepare_to_loop(reasks, output_schema, ...)"]
    GetReaskSetup["get_reask_setup(output_type, output_schema, validation_map, reasks, ...)"]
    
    CheckFullSchema{"use_full_schema?"}
    
    FullSchema["Use complete output_schema"]
    PruneSchema["get_reask_subschema(reasks, output_schema)"]
    
    GenerateMessages["_get_reask_messages(output_type, reasks, ...)"]
    BuildPrompts["Build reask messages with error context"]
    
    ReturnSetup["Return: (output_schema, messages)"]
    
    PrepareToLoop --> GetReaskSetup
    GetReaskSetup --> CheckFullSchema
    CheckFullSchema -->|Yes| FullSchema
    CheckFullSchema -->|No| PruneSchema
    FullSchema --> GenerateMessages
    PruneSchema --> GenerateMessages
    GenerateMessages --> BuildPrompts
    BuildPrompts --> ReturnSetup
```

### Prompt Template Selection

The system selects different prompt templates based on output type and reask type:

| Reask Type | Output Type | Template Function | Location |
|------------|-------------|-------------------|----------|
| `NonParseableReAsk` | JSON | `_get_reask_prompt_for_json_parsing` | [guardrails/actions/reask.py:354-384]() |
| `SkeletonReAsk` | JSON | `_get_reask_prompt_for_skeleton_reask` | [guardrails/actions/reask.py:409-417]() |
| `FieldReAsk` | JSON | `_get_reask_prompt_for_field_reask` | [guardrails/actions/reask.py:241-284]() |
| Any | String | `_get_reask_prompt_for_string` | [guardrails/actions/reask.py:288-315]() |

### Full Schema vs Field-Level Reask

The `full_schema_reask` parameter controls reask granularity:

| Setting | Behavior | Schema Sent | Typical Use Case |
|---------|----------|-------------|------------------|
| `True` | Send complete schema | Entire original schema | Pydantic models, complex dependencies |
| `False` | Prune to failed fields only | Pruned schema via `get_reask_subschema()` | Large schemas, specific field failures |

#### Schema Pruning Process

For `FieldReAsk` objects when `full_schema_reask=False`:

```mermaid
graph TD
    OriginalSchema["Original JSON Schema<br/>{user: str, age: int, email: str}"]
    FieldReasks["FieldReAsk Objects<br/>[FieldReAsk(path=['age']), FieldReAsk(path=['email'])]"]
    
    PruneSchema["get_reask_subschema(reasks, output_schema)<br/>guardrails/actions/reask.py:105"]
    ExtractPaths["Extract JSON paths from reasks"]
    BuildSubschema["Build schema containing only failed fields"]
    PrunedSchema["Pruned Schema<br/>{age: int, email: str}"]
    
    GeneratePrompt["_get_reask_prompt_for_field_reask()<br/>Uses pruned schema"]
    
    OriginalSchema --> PruneSchema
    FieldReasks --> PruneSchema
    PruneSchema --> ExtractPaths
    ExtractPaths --> BuildSubschema
    BuildSubschema --> PrunedSchema
    PrunedSchema --> GeneratePrompt
```

**Sources**: [guardrails/actions/reask.py:484-522](), [guardrails/actions/reask.py:105-164](), [guardrails/actions/reask.py:395-407](), [guardrails/actions/reask.py:241-315](), [guardrails/run/runner.py:499-522]()

## Integration with Validation Pipeline

### Runner.step Execution

Each iteration executes through the `Runner.step` method which orchestrates the complete validation pipeline:

```mermaid
sequenceDiagram
    participant RC as "Runner.__call__"
    participant Step as "Runner.step"
    participant Prepare as "Runner.prepare"
    participant Call as "Runner.call"
    participant Parse as "Runner.parse"
    participant Validate as "Runner.validate"
    participant Introspect as "Runner.introspect"
    participant Iter as "Iteration"
    
    RC->>Step: step(index, output_schema, call_log, api, messages, prompt_params, output)
    Step->>Iter: Create Iteration(call_id, index, inputs, outputs)
    
    alt output is None
        Step->>Prepare: prepare(call_log, messages, prompt_params, api, attempt_number)
        Prepare-->>Step: formatted messages
        Step->>Call: call(messages, api, output=None)
        Call-->>Step: LLMResponse
    else output provided
        Step->>Call: call(messages=None, api, output)
        Call-->>Step: LLMResponse
    end
    
    Step->>Parse: parse(llm_output, output_schema)
    Parse-->>Step: (parsed_output, parsing_error)
    
    alt No parsing error
        Step->>Validate: validate(iteration, index, parsed_output, output_schema)
        Validate-->>Step: validated_output
        Step->>Introspect: introspect(validated_output)
        Introspect-->>Step: (reasks, valid_output)
    else Parsing error
        Step->>Introspect: introspect(NonParseableReAsk)
        Introspect-->>Step: (reasks, None)
    end
    
    Step->>Iter: outputs.reasks = reasks
    Step->>Iter: outputs.guarded_output = valid_output
    Step-->>RC: Return iteration
```

### Validation Result Processing

The `Runner.introspect` method calls the `introspect` function to extract reasks from validation results:

```python
# From guardrails/actions/reask.py:229-238
def introspect(validated_output: Any) -> Tuple[Sequence[ReAsk], Optional[Union[str, Dict, List]]]:
    """Introspect the validated output to extract reasks and valid output."""
    if validated_output is None:
        return [], None
    reasks, valid_output = introspect(validated_output)
    return reasks, valid_output
```

The `gather_reasks` function recursively traverses the validated output structure to collect all `ReAsk` objects:

| Structure Type | Processing | Example |
|----------------|------------|---------|
| `ReAsk` instance | Add to reask list | `FieldReAsk(path=['age'])` |
| Dictionary | Recursively check each value | `{'user': 'John', 'age': ReAsk}` |
| List | Recursively check each element | `[ReAsk, 'valid', ReAsk]` |
| Primitive | Skip | `'string'`, `42`, `True` |

**Sources**: [guardrails/run/runner.py:203-285](), [guardrails/actions/reask.py:229-238](), [guardrails/actions/reask.py:523-586](), [guardrails/run/runner.py:482-491]()

### Status Determination

The final status of a `Call` is determined by checking for unresolved failures:

```mermaid
flowchart TD
    CheckStatus["Call.status property<br/>guardrails/classes/history/call.py:364"]
    
    EmptyIterations{"iterations.empty()?"}
    HasError{"self.error exists?"}
    HasUnresolvedFailures{"_has_unresolved_failures()?"}
    
    NotRunStatus["return 'not run'"]
    ErrorStatus["return 'error'"] 
    FailStatus["return 'fail'"]
    PassStatus["return 'pass'"]
    
    CheckStatus --> EmptyIterations
    EmptyIterations -->|Yes| NotRunStatus
    EmptyIterations -->|No| HasError
    HasError -->|Yes| ErrorStatus
    HasError -->|No| HasUnresolvedFailures
    HasUnresolvedFailures -->|Yes| FailStatus
    HasUnresolvedFailures -->|No| PassStatus
```

#### Unresolved Failure Detection

The `Call._has_unresolved_failures` method checks three conditions:

```python
# From guardrails/classes/history/call.py:340-361
def _has_unresolved_failures(self) -> bool:
    # Check for unresolved ReAsks
    if len(self.reasks) > 0:
        return True
    
    # Check for scenario where no specified on-fail's produced an unfixed ReAsk,
    # but validation still failed (i.e. Refrain or NoOp).
    output = self.fixed_output
    for failure in self.failed_validations:
        value = get_value_from_path(output, failure.property_path)
        if (
            # NOTE: this means on_fail="fix" was applied to a Validator without a programmatic fix
            (value is None and failure.value_before_validation is not None)
            or value == failure.value_before_validation
            or isinstance(failure.value_after_validation, Refrain)
            or isinstance(failure.value_after_validation, Filter)
        ):
            return True
    
    return False
```

The method detects:

| Failure Type | Detection Logic | Example |
|--------------|-----------------|---------|
| Unresolved `ReAsk` | `len(self.reasks) > 0` | Ran out of reask attempts with pending fixes |
| `Refrain` action | `isinstance(value_after_validation, Refrain)` | Validator chose to refrain from providing output |
| `Filter` action | `isinstance(value_after_validation, Filter)` | Validator filtered out the field |
| Unfixed failure | `value == value_before_validation` | Validator failed but no fix was available |

**Sources**: [guardrails/classes/history/call.py:364-373](), [guardrails/classes/history/call.py:340-361](), [guardrails/classes/history/call.py:297-305]()

## Token and Performance Tracking

The system aggregates token consumption and performance metrics across all iterations:

| Metric | Calculation | Source |
|--------|-------------|---------|
| `tokens_consumed` | Sum across all iterations | [guardrails/classes/history/call.py:155-163]() |
| `prompt_tokens_consumed` | Sum of prompt tokens | [guardrails/classes/history/call.py:166-176]() |
| `completion_tokens_consumed` | Sum of completion tokens | [guardrails/classes/history/call.py:179-189]() |

Each `Iteration` tracks individual token usage from the `LLMResponse`:

**Sources**: [guardrails/classes/history/iteration.py:73-95](), [guardrails/classes/llm/llm_response.py:35-39](), [guardrails/classes/history/call.py:155-189]()

---

# Page: LLM Provider Integration

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/utils/naming_utils.py](guardrails/utils/naming_utils.py)
- [guardrails/utils/openai_utils/base.py](guardrails/utils/openai_utils/base.py)
- [guardrails/utils/openai_utils/v1.py](guardrails/utils/openai_utils/v1.py)
- [guardrails/utils/prompt_utils.py](guardrails/utils/prompt_utils.py)
- [guardrails/utils/structured_data_utils.py](guardrails/utils/structured_data_utils.py)
- [guardrails/utils/validator_utils.py](guardrails/utils/validator_utils.py)
- [tests/integration_tests/applications/test_text2sql.py](tests/integration_tests/applications/test_text2sql.py)
- [tests/unit_tests/test_async_guard.py](tests/unit_tests/test_async_guard.py)
- [tests/unit_tests/test_guard.py](tests/unit_tests/test_guard.py)
- [tests/unit_tests/test_llm_providers.py](tests/unit_tests/test_llm_providers.py)
- [tests/unit_tests/utils/test_structured_data_utils.py](tests/unit_tests/utils/test_structured_data_utils.py)

</details>



This document covers how Guardrails integrates with different Large Language Model (LLM) providers and APIs through the `PromptCallable` abstraction layer defined in [guardrails/llm_providers.py](). The system provides a unified interface for wrapping any LLM API while supporting provider-specific features like function calling, streaming, and token counting.

For information about the core Guard classes that consume these integrations, see [Guard and AsyncGuard](#2.1). For details about how validation works after LLM responses are received, see [Validators and Validation Pipeline](#2.2).

## Provider Integration Architecture

Guardrails uses a factory pattern that automatically detects and wraps LLM providers in a standardized `PromptCallableBase` interface. The `get_llm_ask()` and `get_async_llm_ask()` functions inspect the provided callable and return the appropriate wrapper implementation.

**Provider Integration Flow**

```mermaid
graph TB
    subgraph "Guard Execution"
        Guard["Guard._exec()"]
        get_llm_ask["get_llm_ask(llm_api, **kwargs)"]
        Runner["Runner / StreamRunner"]
    end
    
    subgraph "Factory Pattern"
        detect_litellm["Detect LiteLLM?"]
        detect_manifest["Detect Manifest?"]
        detect_hf_model["Detect HF Model?"]
        detect_hf_pipeline["Detect HF Pipeline?"]
        fallback_arbitrary["ArbitraryCallable"]
    end
    
    subgraph "PromptCallable Implementations"
        LiteLLMCallable["LiteLLMCallable"]
        ManifestCallable["ManifestCallable"]
        HuggingFaceModelCallable["HuggingFaceModelCallable"]
        HuggingFacePipelineCallable["HuggingFacePipelineCallable"]
        ArbitraryCallable["ArbitraryCallable"]
    end
    
    subgraph "LLM Providers"
        LiteLLM["litellm.completion"]
        Manifest["manifest.Manifest"]
        HFModel["transformers.PreTrainedModel.generate"]
        HFPipeline["transformers.Pipeline"]
        CustomLLM["Custom Function"]
    end
    
    Guard --> get_llm_ask
    get_llm_ask --> detect_litellm
    detect_litellm -->|Yes| LiteLLMCallable
    detect_litellm -->|No| detect_manifest
    detect_manifest -->|Yes| ManifestCallable
    detect_manifest -->|No| detect_hf_model
    detect_hf_model -->|Yes| HuggingFaceModelCallable
    detect_hf_model -->|No| detect_hf_pipeline
    detect_hf_pipeline -->|Yes| HuggingFacePipelineCallable
    detect_hf_pipeline -->|No| fallback_arbitrary
    fallback_arbitrary --> ArbitraryCallable
    
    LiteLLMCallable --> LiteLLM
    ManifestCallable --> Manifest
    HuggingFaceModelCallable --> HFModel
    HuggingFacePipelineCallable --> HFPipeline
    ArbitraryCallable --> CustomLLM
    
    LiteLLMCallable --> Runner
    ManifestCallable --> Runner
    HuggingFaceModelCallable --> Runner
    HuggingFacePipelineCallable --> Runner
    ArbitraryCallable --> Runner
```

Sources: [guardrails/guard.py:828-833](), [guardrails/llm_providers.py:506-580](), [guardrails/llm_providers.py:860-881]()

## PromptCallable Base Classes

All LLM provider wrappers inherit from `PromptCallableBase` or `AsyncPromptCallableBase`, which define the standard interface for invoking LLMs and handling responses.

**PromptCallableBase Structure**

```mermaid
classDiagram
    class PromptCallableBase {
        +init_args: tuple
        +init_kwargs: dict
        +__init__(*args, **kwargs)
        +_invoke_llm(*args, **kwargs) LLMResponse
        +__call__(*args, **kwargs) LLMResponse
    }
    
    class AsyncPromptCallableBase {
        +init_args: tuple
        +init_kwargs: dict
        +__init__(*args, **kwargs)
        +invoke_llm(*args, **kwargs) LLMResponse
        +__call__(*args, **kwargs) LLMResponse
    }
    
    class LiteLLMCallable {
        +_invoke_llm(text, model, messages, **kwargs) LLMResponse
    }
    
    class ManifestCallable {
        +_invoke_llm(text, client, instructions, **kwargs) LLMResponse
    }
    
    class HuggingFaceModelCallable {
        +_invoke_llm(model_generate, messages, **kwargs) LLMResponse
    }
    
    class HuggingFacePipelineCallable {
        +_invoke_llm(pipeline, messages, **kwargs) LLMResponse
    }
    
    class ArbitraryCallable {
        +llm_api: Callable
        +_invoke_llm(*args, **kwargs) LLMResponse
    }
    
    class AsyncLiteLLMCallable {
        +invoke_llm(text, instructions, messages, **kwargs) LLMResponse
    }
    
    class AsyncManifestCallable {
        +invoke_llm(text, client, instructions, **kwargs) LLMResponse
    }
    
    class AsyncArbitraryCallable {
        +llm_api: Callable
        +invoke_llm(*args, **kwargs) LLMResponse
    }
    
    PromptCallableBase <|-- LiteLLMCallable
    PromptCallableBase <|-- ManifestCallable
    PromptCallableBase <|-- HuggingFaceModelCallable
    PromptCallableBase <|-- HuggingFacePipelineCallable
    PromptCallableBase <|-- ArbitraryCallable
    
    AsyncPromptCallableBase <|-- AsyncLiteLLMCallable
    AsyncPromptCallableBase <|-- AsyncManifestCallable
    AsyncPromptCallableBase <|-- AsyncArbitraryCallable
```

Sources: [guardrails/classes/llm/prompt_callable.py](), [guardrails/llm_providers.py:89-144](), [guardrails/llm_providers.py:146-258](), [guardrails/llm_providers.py:587-611]()

## LLMResponse Standardization

All provider implementations return a standardized `LLMResponse` object that normalizes the output from different LLM APIs:

| Field | Type | Description |
|-------|------|-------------|
| `output` | `str` | The generated text content |
| `prompt_token_count` | `Optional[int]` | Number of tokens in the prompt |
| `response_token_count` | `Optional[int]` | Number of tokens in the response |
| `stream_output` | `Optional[Iterator[str]]` | Streaming response iterator (sync) |
| `async_stream_output` | `Optional[AsyncIterator]` | Streaming response iterator (async) |

Each provider wrapper extracts and formats the response appropriately:

```python
# LiteLLMCallable example
return LLMResponse(
    output=output,
    prompt_token_count=prompt_tokens,
    response_token_count=completion_tokens,
)
```

For streaming responses, the `output` field is set to an empty string and the iterator is provided in `stream_output` or `async_stream_output`.

Sources: [guardrails/classes/llm/llm_response.py](), [guardrails/llm_providers.py:253-257](), [guardrails/llm_providers.py:720-724]()

## Provider Detection and Wrapping

The `get_llm_ask()` function implements a detection chain that identifies the LLM provider type and returns the appropriate wrapper. The detection order is important as it determines which wrapper is used for ambiguous cases.

**Provider Detection Chain**

```mermaid
graph TD
    start["get_llm_ask(llm_api, *args, **kwargs)"]
    
    check_temp["Set temperature=0 if not provided"]
    
    check_litellm["Is llm_api == litellm.completion<br/>or model kwarg provided?"]
    return_litellm["Return LiteLLMCallable"]
    
    check_manifest["Is llm_api instance of<br/>manifest.Manifest?"]
    return_manifest["Return ManifestCallable"]
    
    check_hf_model["Is llm_api a method of<br/>PreTrainedModel/TFPreTrainedModel/<br/>FlaxPreTrainedModel?"]
    check_generate["Is method<br/>GenerationMixin.generate?"]
    return_hf_model["Return HuggingFaceModelCallable"]
    raise_hf_error["Raise ValueError:<br/>Only text generation models supported"]
    
    check_hf_pipeline["Is llm_api instance of<br/>transformers.Pipeline?"]
    check_task["Is task ==<br/>'text-generation'?"]
    return_hf_pipeline["Return HuggingFacePipelineCallable"]
    raise_pipeline_error["Raise ValueError:<br/>Only text generation pipelines supported"]
    
    check_none["Is llm_api None?"]
    return_none["Return None"]
    
    return_arbitrary["Return ArbitraryCallable"]
    
    start --> check_temp
    check_temp --> check_litellm
    
    check_litellm -->|Yes| return_litellm
    check_litellm -->|No| check_manifest
    
    check_manifest -->|Yes| return_manifest
    check_manifest -->|No| check_hf_model
    
    check_hf_model -->|Yes| check_generate
    check_generate -->|Yes| return_hf_model
    check_generate -->|No| raise_hf_error
    check_hf_model -->|No| check_hf_pipeline
    
    check_hf_pipeline -->|Yes| check_task
    check_task -->|Yes| return_hf_pipeline
    check_task -->|No| raise_pipeline_error
    check_hf_pipeline -->|No| check_none
    
    check_none -->|Yes| return_none
    check_none -->|No| return_arbitrary
```

Sources: [guardrails/llm_providers.py:506-580]()

### LiteLLM Integration

The `LiteLLMCallable` wrapper provides integration with LiteLLM, which offers a unified interface to 100+ LLM providers. It is the default provider when the `model` parameter is provided without an explicit `llm_api`.

**Key Features:**
- Automatic message formatting via `litellm_messages()`
- Support for function calling and tool usage
- Token counting from response usage statistics
- Streaming support for both sync and async

**Function Calling Support:**

The wrapper detects and traces function calling tools:
```python
function_calling_tools = [
    tool.get("function")
    for tool in kwargs.get("tools", [])
    if isinstance(tool, Dict) and tool.get("type") == "function"
]
```

**Response Parsing:**

The wrapper handles multiple response formats:
1. Standard message content: `response.choices[0].message.content`
2. Function call arguments: `response.choices[0].message.function_call.arguments`
3. Tool call arguments: `response.choices[0].message.tool_calls[-1].function.arguments`

Sources: [guardrails/llm_providers.py:146-258](), [guardrails/llm_providers.py:613-724]()

### Manifest Integration

The `ManifestCallable` wrapper integrates with the Manifest library for LLM access. It formats prompts using `nonchat_prompt()` which concatenates instructions and prompt text.

**Sync Usage:**
```python
from manifest import Manifest

client = Manifest(client_name="openai", client_connection=...)
guard(client, prompt_params={...})
```

**Async Usage:**
Uses `arun_batch()` method with a list of prompts. Note that async streaming is not yet supported by Manifest.

Sources: [guardrails/llm_providers.py:89-144](), [guardrails/llm_providers.py:727-793]()

### HuggingFace Integration

Guardrails supports two HuggingFace integration patterns:

**1. HuggingFaceModelCallable** - Direct model generation

Wraps the `model.generate()` method of HuggingFace `PreTrainedModel`, `TFPreTrainedModel`, or `FlaxPreTrainedModel` instances.

Key parameters:
- `tokenizer`: Required for encoding input and decoding output
- `return_tensors`: Defaults to `"pt"` for PyTorch tensors
- `skip_special_tokens`: Defaults to `True` for clean output
- `do_sample`, `temperature`: Control generation randomness

**2. HuggingFacePipelineCallable** - Pipeline generation

Wraps HuggingFace `Pipeline` instances with task type `"text-generation"`.

Key parameters:
- `content_key`: Defaults to `"generated_text"` for extracting output
- Converts messages to prompt string via `messages_to_prompt_string()`

Sources: [guardrails/llm_providers.py:260-363](), [guardrails/llm_providers.py:365-433]()

### ArbitraryCallable - Custom LLM Functions

The `ArbitraryCallable` wrapper provides a catch-all for any custom LLM function that follows these requirements:

**Function Requirements:**
1. Must accept `**kwargs` for flexibility
2. Should accept `messages` as a keyword-only argument (recommended, generates warning if missing)
3. Must return either a `str` or `Iterator[str]` (for streaming)

**Example Custom LLM:**
```python
def my_llm(*, messages, **kwargs) -> str:
    # Your custom LLM logic here
    return "Generated text"

guard(my_llm, messages=[...])
```

The wrapper validates these requirements during initialization and raises appropriate errors if they are not met.

Sources: [guardrails/llm_providers.py:435-504](), [guardrails/llm_providers.py:795-858]()

## Message Formatting Helpers

The `llm_providers` module provides helper functions for formatting messages and prompts according to different provider conventions.

**Message Formatting Functions**

| Function | Purpose | Usage |
|----------|---------|-------|
| `nonchat_prompt()` | Formats prompts for completion APIs | Concatenates instructions and prompt with `\n\n` |
| `chat_prompt()` | Formats prompts for chat APIs | Creates system + user message structure |
| `litellm_messages()` | Formats messages for LiteLLM | Merges instructions into prompt if needed |

**Example: chat_prompt() Output**

```python
# Input: prompt="Hello", instructions="You are helpful"
# Output:
[
    {"role": "system", "content": "You are helpful"},
    {"role": "user", "content": "Hello"}
]

# Default instructions if none provided:
[
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello"}
]
```

These functions handle the conditional logic of whether to use provided messages or construct them from prompt text and instructions.

Sources: [guardrails/llm_providers.py:41-68](), [guardrails/llm_providers.py:70-87]()

## Streaming Support

Provider wrappers support streaming responses through the `stream` parameter. The implementation differs between synchronous and asynchronous callables.

**Streaming Response Flow**

```mermaid
graph TB
    subgraph "Sync Streaming"
        sync_call["LiteLLMCallable._invoke_llm(stream=True)"]
        sync_api["litellm.completion(stream=True)"]
        sync_check["Check kwargs.get('stream')"]
        sync_cast["Cast response to Iterator[str]"]
        sync_return["LLMResponse(output='', stream_output=iterator)"]
    end
    
    subgraph "Async Streaming"
        async_call["AsyncLiteLLMCallable.invoke_llm(stream=True)"]
        async_api["litellm.acompletion(stream=True)"]
        async_check["Check kwargs.get('stream')"]
        async_extract["Extract completion_stream"]
        async_return["LLMResponse(output='', async_stream_output=stream)"]
    end
    
    sync_call --> sync_api
    sync_api --> sync_check
    sync_check -->|True| sync_cast
    sync_cast --> sync_return
    
    async_call --> async_api
    async_api --> async_check
    async_check -->|True| async_extract
    async_extract --> async_return
```

**Sync Streaming:**
Returns the generator directly in the `stream_output` field with an empty `output` string.

**Async Streaming:**
Returns the async iterator from `response.completion_stream` in the `async_stream_output` field.

**ArbitraryCallable Streaming:**
Custom functions should return an `Iterator[str]` when `stream=True` is passed. The wrapper detects this and packages it appropriately.

Sources: [guardrails/llm_providers.py:215-223](), [guardrails/llm_providers.py:682-691](), [guardrails/llm_providers.py:486-495](), [guardrails/llm_providers.py:842-850]()

## Telemetry and Observability

The OpenAI integration includes comprehensive telemetry support for monitoring LLM calls and performance.

### Telemetry Integration Flow

```mermaid
graph TB
    subgraph "LLM Call Lifecycle"
        trace_operation_input["trace_operation(input)"]
        trace_llm_call_input["trace_llm_call(invocation_params)"]
        llm_api_call["LLM API Call"]
        trace_operation_output["trace_operation(output)"]
        trace_llm_call_output["trace_llm_call(output_messages, tokens)"]
    end
    
    subgraph "Telemetry Data"
        InvocationParams["Invocation Parameters"]
        InputMessages["Input Messages"]
        OutputMessages["Output Messages"]
        TokenCounts["Token Counts"]
        FunctionCalls["Function Calls"]
    end
    
    trace_operation_input --> llm_api_call
    trace_llm_call_input --> llm_api_call
    llm_api_call --> trace_operation_output
    llm_api_call --> trace_llm_call_output
    
    trace_llm_call_input --> InvocationParams
    trace_llm_call_input --> InputMessages
    trace_llm_call_input --> FunctionCalls
    trace_llm_call_output --> OutputMessages
    trace_llm_call_output --> TokenCounts
```

Sources: [guardrails/utils/openai_utils/v1.py:99-115](), [guardrails/utils/openai_utils/v1.py:153-160](), [guardrails/utils/openai_utils/v1.py:184-191](), [guardrails/utils/openai_utils/v1.py:245-250]()

The telemetry system captures:
- **Input tracing**: Request parameters, model name, messages
- **Output tracing**: Response content, token usage, function calls
- **Function calling**: Detected function calls and tool usage
- **Performance metrics**: Token counts and API response times

Sources: [guardrails/utils/openai_utils/v1.py:170-196]()

---

# Page: Streaming Validation

# Streaming Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)

</details>



## Purpose and Scope

Streaming Validation enables Guardrails to validate LLM outputs as they are generated, rather than waiting for the complete response. This allows for real-time validation and incremental output delivery when using streaming LLM APIs. This document explains the streaming validation architecture, chunk accumulation mechanisms using `ContextVar`, and the execution flow through `StreamRunner` and `AsyncStreamRunner`.

For information about non-streaming validation execution, see [LLM Provider Integration](#2.4). For re-asking mechanisms that are not supported in streaming mode, see [Re-asking and Iteration Management](#2.3).

Sources: [guardrails/run/stream_runner.py:1-336](), [guardrails/run/async_stream_runner.py:1-341]()

---

## Architecture Overview

### StreamRunner vs Runner

Streaming validation uses specialized runner classes that inherit from the base `Runner` class but implement generator-based execution. When the `stream=True` parameter is passed to a Guard call, the system instantiates either `StreamRunner` or `AsyncStreamRunner` instead of the standard synchronous or async runners.

**Key Architectural Differences:**

| Aspect | Standard Runner | StreamRunner |
|--------|----------------|--------------|
| Execution Model | Synchronous/async single call | Generator-based iteration |
| Output Processing | Complete output at once | Incremental chunks |
| Validation Timing | After full LLM response | During LLM generation |
| Return Type | `ValidationOutcome` | `Iterator[ValidationOutcome]` or `AsyncIterator[ValidationOutcome]` |
| Re-ask Support | Full re-ask loop | Not supported (raises `ValueError`) |

Sources: [guardrails/run/stream_runner.py:23-29](), [guardrails/run/runner.py:40-56](), [guardrails/run/async_stream_runner.py:36-63]()

### Streaming Decision Point in Guard

```mermaid
graph TD
    GuardCall["Guard.__call__ or AsyncGuard.__call__"]
    CheckStream{"kwargs.get('stream') == True?"}
    CreateStreamRunner["Create StreamRunner/AsyncStreamRunner"]
    CreateRunner["Create Runner/AsyncRunner"]
    StreamExec["Execute streaming with generators"]
    StandardExec["Execute standard validation"]
    
    GuardCall --> CheckStream
    CheckStream -->|Yes| CreateStreamRunner
    CheckStream -->|No| CreateRunner
    CreateStreamRunner --> StreamExec
    CreateRunner --> StandardExec
    
    StreamExec --> IteratorOutput["Return Iterator[ValidationOutcome]"]
    StandardExec --> SingleOutput["Return ValidationOutcome"]
```

**Streaming Instantiation in Guard**

Sources: [guardrails/guard.py:836-856](), [guardrails/async_guard.py:329-352]()

---

## Execution Flow

### Triggering Streaming Mode

Streaming is activated by passing `stream=True` as a keyword argument to the Guard:

```python
# From test examples
generator = guard(
    llm_api=openai.chat.completions.create,
    messages=[{"role": "user", "content": prompt}],
    model="gpt-3.5-turbo",
    stream=True,  # Triggers streaming mode
)
```

The Guard's `_exec` method detects the `stream` parameter and creates a `StreamRunner` instance instead of the standard `Runner`:

[guardrails/guard.py:836-856]()
- Line 836: Checks `kwargs.get("stream", False)`
- Lines 838-856: Instantiates `StreamRunner` with validation map and output schema
- Returns generator from `runner(call_log=call_log, prompt_params=prompt_params)`

Sources: [guardrails/guard.py:836-856](), [tests/integration_tests/test_streaming.py:246-279]()

### StreamRunner Execution Lifecycle

```mermaid
graph TB
    subgraph "StreamRunner.__call__"
        Start["__call__(call_log, prompt_params)"]
        Step["step() - Execute single streaming step"]
        GenerateOutcomes["Yield ValidationOutcome objects"]
    end
    
    subgraph "step() Method"
        CreateIteration["Create Iteration with Inputs/Outputs"]
        Prepare["prepare() - Format messages"]
        CallLLM["call() - Get LLM stream generator"]
        GetStream["Extract stream from LLMResponse"]
        LoopChunks["Loop over stream chunks"]
    end
    
    subgraph "Chunk Processing"
        GetChunkText["get_chunk_text() - Extract text from chunk"]
        AccumulateFragment["Accumulate into fragment"]
        ParseFragment["parse() - Parse accumulated fragment"]
        ValidateFragment["validate() - Run validators on fragment"]
        Introspect["introspect() - Check for reasks"]
        YieldOutcome["Yield ValidationOutcome"]
    end
    
    Start --> Step
    Step --> CreateIteration
    CreateIteration --> Prepare
    Prepare --> CallLLM
    CallLLM --> GetStream
    GetStream --> LoopChunks
    
    LoopChunks --> GetChunkText
    GetChunkText --> AccumulateFragment
    AccumulateFragment --> ParseFragment
    ParseFragment --> ValidateFragment
    ValidateFragment --> Introspect
    Introspect --> YieldOutcome
    YieldOutcome -.Next Chunk.-> GetChunkText
```

Sources: [guardrails/run/stream_runner.py:31-63](), [guardrails/run/stream_runner.py:65-240]()

### Chunk Text Extraction

The `get_chunk_text` method handles different chunk formats from various LLM providers:

[guardrails/run/stream_runner.py:254-311]()
- Lines 268-270: Plain string chunks (custom callables)
- Lines 271-304: OpenAI-style `ChatCompletionChunk` with `choices[0].delta.content` or `choices[0].text`
- Lines 306-311: Raises error for unrecognized formats

Sources: [guardrails/run/stream_runner.py:254-311]()

---

## Chunk Accumulation Strategy

### Why Accumulation is Necessary

Validators often need complete semantic units (sentences, JSON objects) to validate properly. LLM streams emit arbitrary-sized chunks (tokens or partial tokens), so chunks must be accumulated until they form a validatable unit.

**Chunking Function Contract:**

Each validator implements a `_chunking_function` that returns:
- Empty list `[]`: Not enough content accumulated yet
- Two-element list `[chunk_to_validate, remaining_incomplete_text]`: Ready to validate

[guardrails/validator_base.py:280-290]()
- Default implementation uses `split_sentence_word_tokenizers_jl_separator`
- Detects sentence boundaries using regex patterns
- Returns first complete sentence and remainder

Sources: [guardrails/validator_base.py:280-290](), [guardrails/validator_base.py:49-90]()

### ContextVar-Based State Management

For thread-safe and async-safe chunk accumulation, streaming validation uses Python's `contextvars.ContextVar` to maintain validator-specific state across chunks.

#### Synchronous Streaming (STRING Output)

For string outputs, `StreamRunner` uses the validator service's `validate_stream` function:

[guardrails/run/stream_runner.py:128-158]()
- Lines 130-147: Prepares chunk generator that accumulates fragments
- Line 149: Calls `validator_service.validate_stream` with metadata and validation map
- Generators yield parsed chunks as they become available

Sources: [guardrails/run/stream_runner.py:128-158]()

#### Async Streaming with ContextVars

`AsyncStreamRunner` uses `ContextVar` to maintain per-validator accumulated chunks:

```mermaid
graph TB
    subgraph "ContextVar Initialization"
        CreateContext["copy_context() - Get execution context"]
        CreateCVMap["stream_context_vars = ContextVar('stream_context')"]
        InitPerValidator["For each validator in validation_map"]
        CreateCV["property_validation_chunks = ContextVar(f'{property_path}_{validator.rail_alias}_chunks')"]
        SetEmpty["context.run(property_validation_chunks.set, [])"]
        StoreInMap["context_vars[key] = property_validation_chunks"]
        SetMapCV["context.run(stream_context_vars.set, context_vars)"]
    end
    
    subgraph "During Chunk Processing"
        GetCV["Retrieve ContextVar from context_vars"]
        GetAccumulated["accumulated_chunks = context.run(context_var.get)"]
        AppendChunk["accumulated_chunks.append(chunk)"]
        UpdateCV["context.run(context_var.set, accumulated_chunks)"]
    end
    
    subgraph "Cleanup"
        ResetCVs["For each context_var in context_vars"]
        ResetToken["token = context.run(context_var.set, [])"]
        DoReset["context.run(context_var.reset, token)"]
    end
    
    CreateContext --> CreateCVMap
    CreateCVMap --> InitPerValidator
    InitPerValidator --> CreateCV
    CreateCV --> SetEmpty
    SetEmpty --> StoreInMap
    StoreInMap --> SetMapCV
    
    SetMapCV --> GetCV
    GetCV --> GetAccumulated
    GetAccumulated --> AppendChunk
    AppendChunk --> UpdateCV
    
    UpdateCV --> ResetCVs
    ResetCVs --> ResetToken
    ResetToken --> DoReset
```

[guardrails/run/async_stream_runner.py:125-141]()
- Line 125: Creates isolated context with `copy_context()`
- Lines 126-128: Creates `ContextVar` to hold map of validator-specific `ContextVar` instances
- Lines 130-140: Initializes empty list `ContextVar` for each validator
- Context ensures state isolation between concurrent async operations

Sources: [guardrails/run/async_stream_runner.py:125-141](), [guardrails/run/async_stream_runner.py:256-261]()

### Validator validate_stream Method

The `validate_stream` method on validators handles incremental validation:

[guardrails/validator_base.py:292-367]()

**Key Steps:**
1. **Retrieve Accumulated Chunks** (lines 315-325): Get from instance or ContextVar
2. **Append Current Chunk** (line 327): Add to accumulated list
3. **Join and Check** (lines 328-330): Concatenate and check if ready to validate
4. **Validate or Continue** (lines 332-367):
   - If empty split, not ready yet - update state and return `None`
   - If two elements returned, validate first element
   - Update accumulated state with remainder

**Example:**
```python
# From validator_base.py validate_stream implementation
accumulated_chunks.append(chunk)
accumulated_text = "".join(accumulated_chunks)
split_contents = self._chunking_function(accumulated_text)

if len(split_contents) == 0:
    # Not ready yet - save state and return None
    self.accumulated_chunks = accumulated_chunks
    return None
    
[chunk_to_validate, new_accumulated_chunks] = split_contents
# Validate chunk_to_validate, save new_accumulated_chunks
validation_result = self.validate(chunk_to_validate, metadata)
```

Sources: [guardrails/validator_base.py:292-367]()

---

## String vs Structured Output Processing

### String Output Type (OutputTypes.STRING)

For string outputs, validation happens through the `validator_service.validate_stream` function, which processes chunks through validators as they arrive:

[guardrails/run/stream_runner.py:128-185]()

**Processing Flow:**
1. Lines 130-147: Creates chunk generator that accumulates and parses fragments
2. Line 149-157: Calls `validator_service.validate_stream` with the prepared generator
3. Lines 159-184: Iterates over validation results and yields `ValidationOutcome` objects

The async version uses a similar approach with `async_partial_validate`:

[guardrails/run/async_stream_runner.py:142-275]()
- Lines 154-164: Calls `validator_service.async_partial_validate` for each chunk
- Lines 169-219: Processes validation results and accumulates validated chunks
- Lines 221-247: Merges multiple validator outputs and yields outcome

Sources: [guardrails/run/stream_runner.py:128-185](), [guardrails/run/async_stream_runner.py:142-275]()

### Structured Output Types (OutputTypes.LIST, OutputTypes.DICT)

For JSON schema outputs, the runner accumulates chunks until they form valid JSON fragments:

[guardrails/run/stream_runner.py:186-234]()

**Key Differences:**
1. **No Pre-streaming to Validators**: Chunks accumulate into `fragment` variable directly
2. **JSON Parsing**: `parse()` method checks if fragment is valid JSON subset (lines 194-199)
3. **Schema Validation**: `validate()` runs with `validate_subschema=True` to allow partial schemas
4. **Move-to-Next Logic**: Parser returns `move_to_next` flag when fragment is incomplete

**Parsing with Verification Set:**

[guardrails/run/stream_runner.py:313-335]()
- Line 318: `parse_llm_output` called with `stream=True` and `verified` set
- `verified` set tracks which JSON properties have been successfully parsed
- Prevents re-parsing already validated portions

**Async Structured Processing:**

[guardrails/run/async_stream_runner.py:276-335]()
- Similar logic to sync version
- Lines 284-296: Accumulates fragments and passes `verified` set to parser
- Lines 289-297: Async validation with `validate_subschema=True`

Sources: [guardrails/run/stream_runner.py:186-234](), [guardrails/run/stream_runner.py:313-335](), [guardrails/run/async_stream_runner.py:276-335]()

---

## Validator Integration

### Multiple Validators in Streaming

When multiple validators are applied to streaming output, each validator maintains its own accumulated state. The async implementation demonstrates this clearly:

[guardrails/run/async_stream_runner.py:130-140]()
```python
# Pseudo-code from async_stream_runner.py
for k, v in self.validation_map.items():
    if isinstance(v, list):
        for validator in v:
            # Create unique ContextVar per validator
            property_validation_chunks = ContextVar(
                f"{k}_{validator.rail_alias}_chunks"
            )
            context.run(property_validation_chunks.set, [])
            context_vars[f"{k}_{validator.rail_alias}"] = property_validation_chunks
```

Each validator gets its own `ContextVar` with a unique key combining the property path and validator's `rail_alias`.

Sources: [guardrails/run/async_stream_runner.py:130-140]()

### OnFailAction Behaviors in Streaming

Different failure actions produce different streaming behaviors:

| OnFailAction | Behavior | Implementation |
|--------------|----------|----------------|
| `NOOP` | Passes through original chunk | Returns original validated_chunk |
| `FIX` | Applies correction to chunk | Returns fix_value from FailResult |
| `FILTER` | Emits empty string for failed chunks | Returns empty string, continues stream |
| `REFRAIN` | Stops streaming on first failure | Returns empty string, sets refrain_triggered flag |
| `EXCEPTION` | Not supported | Raises ValueError |

[guardrails/run/async_stream_runner.py:182-219]()
- Lines 182-188: Checks for FILTER/REFRAIN actions
- Lines 200-214: Applies correction for FailResult
- Lines 205-207: Sets `refrain_triggered=True` for FILTER/REFRAIN
- Lines 216-219: Accumulates validated chunks per validator

Sources: [guardrails/run/async_stream_runner.py:182-219](), [tests/integration_tests/test_streaming.py:225-336]()

### Merging Multiple Validator Outputs

When multiple validators run on the same chunk, their outputs must be merged:

[guardrails/run/async_stream_runner.py:221-247]()
```python
# If there is an entry for every validator, merge and emit
if len(validation_progress) == len(validators) or len(validators) == 0:
    if refrain_triggered:
        current = ""
    else:
        merge_chunks = []
        for piece in validation_progress:
            merge_chunks.append(validation_progress[piece])
        current = validator_service.multi_merge(fragment, merge_chunks)
    
    yield ValidationOutcome(
        call_id=call_log.id,
        raw_llm_output=fragment,
        validated_output=current,
        validation_passed=True,
    )
```

The `multi_merge` function combines the individual validator outputs into a single coherent result.

Sources: [guardrails/run/async_stream_runner.py:221-247]()

---

## Limitations and Constraints

### Reasks Not Supported

Streaming validation does not support re-asking the LLM when validation fails:

[guardrails/run/stream_runner.py:169-174]()
```python
reasks, valid_op = self.introspect(chunk)
if reasks:
    raise ValueError(
        "Reasks are not yet supported with streaming. Please "
        "remove reasks from schema or disable streaming."
    )
```

This limitation exists because:
1. Cannot "undo" already-streamed output
2. Re-ask requires full context not available in streaming
3. Would break generator contract

Sources: [guardrails/run/stream_runner.py:169-174](), [guardrails/run/stream_runner.py:216-221](), [guardrails/run/async_stream_runner.py:194-198]()

### Schema Validation Considerations

For structured outputs, partial schemas must be valid sub-schemas:

[guardrails/run/stream_runner.py:209-213]()
```python
if isinstance(validated_fragment, SkeletonReAsk):
    raise ValueError(
        "Received fragment schema is an invalid sub-schema "
        "of the expected output JSON schema."
    )
```

This means incomplete JSON must still conform to the expected schema structure, not arbitrary partial JSON.

Sources: [guardrails/run/stream_runner.py:209-213](), [guardrails/run/async_stream_runner.py:298-302]()

---

## Usage Examples

### Basic Streaming with Pydantic Model

```python
# From test_streaming.py
class LowerCaseFix(BaseModel):
    statement: str = Field(
        validators=[LowerCase(on_fail=OnFailAction.FIX)]
    )

guard = gd.Guard.for_pydantic(
    output_class=LowerCaseFix, 
    messages=MESSAGES
)

generator = guard(
    openai.chat.completions.create,
    model="gpt-3.5-turbo",
    stream=True,
)

for outcome in generator:
    # Each outcome contains incrementally validated output
    print(outcome.validated_output)
```

Sources: [tests/integration_tests/test_streaming.py:156-279]()

### String Output Streaming

```python
# From test_streaming.py
guard = gd.Guard.for_string(
    validators=[
        MinSentenceLengthValidator(26, 30, on_fail=OnFailAction.NOOP)
    ],
    messages=STR_MESSAGES,
)

generator = guard(
    openai.chat.completions.create,
    model="gpt-3.5-turbo",
    stream=True,
)

accumulated_output = ""
for outcome in generator:
    accumulated_output += outcome.raw_llm_output
    # Check validation status
    print(outcome.validation_passed)
```

Sources: [tests/integration_tests/test_streaming.py:353-420]()

### Multiple Validators with Different Actions

```python
# From test_streaming.py
guard = gd.Guard().use_many(
    MockDetectPII(
        on_fail=OnFailAction.FIX,
        pii_entities="pii",
        replace_map={"John": "<PERSON>"}
    ),
    LowerCase(on_fail=OnFailAction.FIX),
)

gen = guard(
    llm_api=openai.chat.completions.create,
    messages=[{"role": "user", "content": prompt}],
    model="gpt-4",
    stream=True,
)

text = ""
for res in gen:
    text += res.validated_output
```

This example shows two validators running in sequence, each applying fixes to the streaming output.

Sources: [tests/integration_tests/test_streaming.py:526-570]()

---

## Implementation Summary

**Key Classes and Methods:**

| Component | File | Key Methods | Purpose |
|-----------|------|-------------|---------|
| `StreamRunner` | [guardrails/run/stream_runner.py]() | `__call__`, `step`, `get_chunk_text`, `parse` | Synchronous streaming execution |
| `AsyncStreamRunner` | [guardrails/run/async_stream_runner.py]() | `async_run`, `async_step` | Asynchronous streaming execution |
| `Validator.validate_stream` | [guardrails/validator_base.py:292-367]() | `validate_stream`, `_chunking_function` | Per-validator streaming logic |
| `Guard._exec` | [guardrails/guard.py:836-856]() | Checks `stream` parameter | Streaming detection point |
| `AsyncGuard._exec` | [guardrails/async_guard.py:329-352]() | Creates `AsyncStreamRunner` | Async streaming entry |

**State Management:**
- **Synchronous**: Direct instance variables on validator objects
- **Asynchronous**: `ContextVar` for thread-safe, async-safe state isolation
- **Cleanup**: Context variables reset in `finally` blocks after each chunk

**Output Patterns:**
- **Generator-based**: Returns `Iterator[ValidationOutcome]` or `AsyncIterator[ValidationOutcome]`
- **Incremental**: Each yielded outcome contains partial validated output
- **Accumulation**: Consumer must accumulate results if full output needed

Sources: [guardrails/run/stream_runner.py:1-336](), [guardrails/run/async_stream_runner.py:1-341](), [guardrails/validator_base.py:292-367](), [guardrails/guard.py:836-856](), [guardrails/async_guard.py:329-352]()

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/datatypes.py](guardrails/datatypes.py)
- [guardrails/schema/__init__.py](guardrails/schema/__init__.py)
- [guardrails/utils/pydantic_utils.py](guardrails/utils/pydantic_utils.py)
- [tests/unit_tests/test_datatypes.py](tests/unit_tests/test_datatypes.py)
- [tests/unit_tests/test_skeleton.py](tests/unit_tests/test_skeleton.py)

</details>



The Schema System defines the structure and constraints for LLM outputs in guardrails-ai. It accepts schema definitions in three formats (RAIL XML, Pydantic models, or string-based schemas) and transforms them into a unified internal representation used by the validation pipeline. This system bridges user-facing schema declarations with the runtime validation engine.

For information about how schemas are used during validation execution, see [Core Validation System](#2). For schema-based prompt generation, see [Guard and AsyncGuard](#2.1).

---

## Schema System Architecture

The Schema System follows a multi-stage transformation pipeline that converts various input formats into a standardized internal representation.

```mermaid
graph TB
    subgraph "Input Formats"
        RAIL["RAIL XML<br/>Declarative schema"]
        Pydantic["Pydantic BaseModel<br/>Python type hints"]
        String["String Schema<br/>Simple validators"]
    end
    
    subgraph "Parsing Layer"
        RAILParser["rail_string_to_schema()<br/>XML parsing"]
        PydanticInspector["Pydantic introspection<br/>Model analysis"]
        StringCompiler["String compilation<br/>Direct mapping"]
    end
    
    subgraph "Internal Representation"
        ProcessedSchema["ProcessedSchema<br/>Unified format"]
        JSONSchema["json_schema<br/>Type structure"]
        ValidatorMap["validator_map<br/>property_path -> validators"]
        OutputSchema["output_schema<br/>Type definitions"]
    end
    
    subgraph "Consumers"
        PromptGen["Prompt Generation<br/>LLM instructions"]
        ValidationPipeline["Validation Pipeline<br/>Runtime checks"]
        OpenAIFunc["OpenAI Functions<br/>Function calling"]
        TypeCoercion["coerce_types()<br/>Type conversion"]
    end
    
    RAIL --> RAILParser
    Pydantic --> PydanticInspector
    String --> StringCompiler
    
    RAILParser --> ProcessedSchema
    PydanticInspector --> ProcessedSchema
    StringCompiler --> ProcessedSchema
    
    ProcessedSchema --> JSONSchema
    ProcessedSchema --> ValidatorMap
    ProcessedSchema --> OutputSchema
    
    JSONSchema --> PromptGen
    ValidatorMap --> ValidationPipeline
    OutputSchema --> OpenAIFunc
    JSONSchema --> TypeCoercion
```

**Sources:** [guardrails/schema/:1-10](), [tests/unit_tests/test_skeleton.py:280-290]()

---

## Type System and Registry

The Schema System maintains a unified type registry that combines simple types from the API client with RAIL-specific types.

### Types Registry

The `types_registry` aggregates all supported data types from two sources:

| Source | Types Included | Purpose |
|--------|---------------|---------|
| `SimpleTypes` | Basic JSON types | Standard data types from guardrails-api-client |
| `RailTypes` | RAIL-specific types | Extended types for RAIL schema definitions |

```python
# From guardrails/datatypes.py
types_registry: List[str] = [
    *[st.value for st in SimpleTypes],
    *[rt.value for rt in RailTypes],
]
```

This registry is used throughout the system to validate type specifications in schemas and ensure type consistency during validation.

**Sources:** [guardrails/datatypes.py:1-11]()

---

## RAIL Schema Format

RAIL (Reliable AI Markup Language) provides an XML-based declarative syntax for defining output schemas with inline validation rules.

### RAIL Element Types

```mermaid
graph LR
    subgraph "Primitive Types"
        StringElem["&lt;string&gt;<br/>Text data"]
        IntegerElem["&lt;integer&gt;<br/>Whole numbers"]
        FloatElem["&lt;float&gt;<br/>Decimal numbers"]
        BooleanElem["&lt;boolean&gt;<br/>True/false"]
    end
    
    subgraph "Container Types"
        ObjectElem["&lt;object&gt;<br/>Key-value pairs"]
        ListElem["&lt;list&gt;<br/>Ordered sequences"]
    end
    
    subgraph "Advanced Types"
        ChoiceElem["&lt;choice&gt;<br/>Discriminated unions"]
        CaseElem["&lt;case&gt;<br/>Union variants"]
    end
    
    ObjectElem --> StringElem
    ObjectElem --> IntegerElem
    ObjectElem --> ObjectElem
    
    ListElem --> StringElem
    ListElem --> ObjectElem
    
    ChoiceElem --> CaseElem
    CaseElem --> ObjectElem
    CaseElem --> ListElem
```

**Sources:** [tests/unit_tests/test_skeleton.py:13-290]()

### RAIL Syntax Elements

#### Basic Structure

```xml
<rail version="0.1">
    <output>
        <string name="field_name" />
        <integer name="count" />
        <float name="score" />
    </output>
</rail>
```

#### Objects and Nesting

Objects define structured data with named properties:

```xml
<object name="user">
    <string name="username" />
    <integer name="age" />
</object>
```

**Sources:** [tests/unit_tests/test_skeleton.py:22-25]()

#### Lists

Lists define sequences of elements. They can contain primitives or complex objects:

```xml
<!-- List of primitives -->
<list name="tags">
    <string />
</list>

<!-- List of objects -->
<list name="users">
    <object>
        <string name="name" />
        <integer name="age" />
    </object>
</list>
```

**Sources:** [tests/unit_tests/test_skeleton.py:15-19](), [tests/unit_tests/test_skeleton.py:26-32]()

#### Choice Elements (Discriminated Unions)

Choice elements represent discriminated unions where one of several cases is selected based on a discriminator field:

```xml
<choice name="action" discriminator="action_type" on-fail-choice="exception">
    <case name="fight">
        <string name="fight_move" 
                validators="valid-choices: {['punch','kick','headbutt']}" />
    </case>
    <case name="flight">
        <string name="flight_direction" 
                validators="valid-choices: {['north','south','east','west']}" />
        <integer name="flight_speed" />
    </case>
</choice>
```

The discriminator field (`action_type` in this example) determines which case structure to validate against.

**Sources:** [tests/unit_tests/test_skeleton.py:86-108]()

### Validator Attachment in RAIL

Validators are attached to fields using the `validators` attribute with a specific syntax:

```xml
<string name="email"
        validators="valid-email on-fail-email=exception" />

<integer name="age"
         validators="valid-range: {[0, 120]} on-fail-valid-range=fix" />

<string name="category"
        validators="valid-choices: {['a','b','c']}"
        on-fail-valid-choices="exception" />
```

The validator string format is: `validator-name: args on-fail-validator=action`

Complex arguments (lists, dicts, numbers) are enclosed in braces `{}`:

```xml
validators="test-validator: {[1, 2, 3]} a b"
validators="test-validator: {{'key': 'value'}} arg1 arg2"
```

**Sources:** [tests/unit_tests/test_datatypes.py:19-43](), [tests/unit_tests/test_skeleton.py:91-105]()

### Field Attributes

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `name` | Field identifier | `name="username"` |
| `required` | Optional field flag | `required="false"` |
| `validators` | Validation rules | `validators="valid-email"` |
| `on-fail-*` | Per-validator failure action | `on-fail-valid-email="fix"` |
| `discriminator` | Choice discriminator field | `discriminator="type"` |
| `on-fail-choice` | Choice validation failure action | `on-fail-choice="exception"` |

**Sources:** [tests/unit_tests/test_skeleton.py:210-232]()

---

## Schema Transformation Pipeline

### RAIL to Internal Schema

The transformation from RAIL XML to internal representation follows this flow:

```mermaid
graph TB
    RAILString["RAIL XML String"]
    
    subgraph "rail_string_to_schema()"
        Parse["XML Parsing"]
        Extract["Element Extraction"]
        BuildSchema["Schema Building"]
    end
    
    ProcessedSchema["ProcessedSchema"]
    
    subgraph "ProcessedSchema Components"
        JSONSchema["json_schema:<br/>Type structure"]
        ValidatorMap["validator_map:<br/>Field validators"]
        OutputSchema["output_schema:<br/>Type definitions"]
    end
    
    RAILString --> Parse
    Parse --> Extract
    Extract --> BuildSchema
    BuildSchema --> ProcessedSchema
    
    ProcessedSchema --> JSONSchema
    ProcessedSchema --> ValidatorMap
    ProcessedSchema --> OutputSchema
```

The `rail_string_to_schema()` function parses RAIL XML and produces a `ProcessedSchema` object containing:
- **json_schema**: JSON Schema representation of the structure
- **validator_map**: Mapping from property paths to validator instances
- **output_schema**: Type definitions for output structure

**Sources:** [tests/unit_tests/test_skeleton.py:282-283]()

---

## Schema Validation

### Payload Validation

The `validate_payload()` function validates data against a JSON schema:

```python
# Validation process
processed_schema = rail_string_to_schema(rail_xml)
json_schema = processed_schema.json_schema
validate_payload(payload, json_schema)
```

On validation failure, `SchemaValidationError` is raised with details about the constraint violation.

**Sources:** [tests/unit_tests/test_skeleton.py:288-290]()

### Type Coercion

The `coerce_types()` function attempts to convert payload values to match the schema's expected types:

```python
from guardrails.utils.parsing_utils import coerce_types

# Coerce payload types to match schema
coerced_payload = coerce_types(payload, json_schema)
```

This is particularly useful when LLM outputs have correct values but incorrect types (e.g., string `"42"` instead of integer `42`).

**Sources:** [tests/unit_tests/test_skeleton.py:284-285]()

### Validation Flow

```mermaid
sequenceDiagram
    participant Guard
    participant Schema["ProcessedSchema"]
    participant Validator["validate_payload()"]
    participant Coercion["coerce_types()"]
    
    Guard->>Schema: Get json_schema
    Schema-->>Guard: Return schema
    
    alt Type coercion enabled
        Guard->>Coercion: coerce_types(payload, schema)
        Coercion-->>Guard: Coerced payload
    end
    
    Guard->>Validator: validate_payload(payload, schema)
    
    alt Validation passes
        Validator-->>Guard: Success
    else Validation fails
        Validator-->>Guard: SchemaValidationError
    end
```

**Sources:** [tests/unit_tests/test_skeleton.py:280-290]()

---

## JSON Extraction and Parsing

The Schema System includes utilities for extracting JSON from LLM outputs that may contain additional text or formatting.

### JSON Extraction Strategies

The `extract_json_from_ouput()` function handles multiple formats:

| Input Format | Example | Extraction Method |
|--------------|---------|-------------------|
| Code block with language | ` ```json\n{...}\n``` ` | Extract between markers |
| Anonymous code block | ` ```\n{...}\n``` ` | Extract between markers |
| Inline JSON | `{...}` | Direct parsing |
| Text with embedded JSON | `Here is data: {...}` | Pattern matching |

```python
from guardrails.utils.parsing_utils import extract_json_from_ouput

output, error = extract_json_from_ouput(llm_response)
if error:
    # Handle parsing error
    pass
else:
    # Use extracted JSON
    pass
```

**Sources:** [tests/unit_tests/utils/test_json_utils.py:1-126]()

### Error Handling

The extraction function returns a tuple `(output, error)`:
- **output**: Parsed JSON object if successful, `None` otherwise
- **error**: Exception message if parsing failed, `None` otherwise

This allows callers to distinguish between malformed JSON and missing JSON.

**Sources:** [tests/unit_tests/utils/test_json_utils.py:79-125]()

---

## Complex Schema Examples

### Nested Objects and Lists

Complex nested structures combine objects, lists, and primitives:

```xml
<rail version="0.1"><output>
    <list name="items">
        <object>
            <string name="name" />
            <list name="tags">
                <string />
            </list>
        </object>
    </list>
    <object name="metadata">
        <list name="scores">
            <float />
        </list>
    </object>
</output></rail>
```

**Sources:** [tests/unit_tests/test_skeleton.py:34-49]()

### Choice Within Lists

Choice elements can be nested within lists to represent sequences of discriminated unions:

```xml
<list name="actions">
    <choice discriminator="action_type">
        <case name="fight">
            <list name="fight">
                <string validators="valid-choices: {['punch','kick']}" />
            </list>
        </case>
        <case name="flight">
            <string name="direction" />
            <integer name="speed" />
        </case>
    </choice>
</list>
```

This allows payloads like:

```json
{
    "actions": [
        {"action_type": "fight", "fight": ["punch", "kick"]},
        {"action_type": "flight", "direction": "north", "speed": 1}
    ]
}
```

**Sources:** [tests/unit_tests/test_skeleton.py:120-163]()

### Choice Within Objects

Choice elements can also be embedded in objects alongside other fields:

```xml
<object name="response">
    <string name="id" />
    <choice name="result" discriminator="status">
        <case name="success">
            <string name="data" />
        </case>
        <case name="error">
            <string name="message" />
            <integer name="code" />
        </case>
    </choice>
</object>
```

**Sources:** [tests/unit_tests/test_skeleton.py:165-206]()

---

## Schema Validation Edge Cases

### Optional Fields

Fields marked with `required="false"` are optional and may be omitted from the payload:

```xml
<string name="optional_field" required="false" />
```

An empty payload `{}` is valid when all fields are optional.

**Sources:** [tests/unit_tests/test_skeleton.py:210-232]()

### Type Mismatches

Type coercion is attempted before validation. However, fundamentally incompatible types will fail:

| Schema Type | Payload Value | Coercible? |
|-------------|---------------|------------|
| `string` | `["array"]` | ❌ No |
| `string` | `{"obj": "val"}` | ❌ No |
| `integer` | `"42"` | ✅ Yes (with coercion) |
| `float` | `42` | ✅ Yes |

**Sources:** [tests/unit_tests/test_skeleton.py:248-277]()

### Missing Required Fields

When required fields are missing, validation fails with `SchemaValidationError`:

```python
# Schema requires "my_dict2" field
schema_with_required_field = rail_string_to_schema(rail)

# Payload missing "my_dict2"
incomplete_payload = {
    "my_list": [{"my_string": "value"}],
    "my_integer": 1
}

# Raises SchemaValidationError
validate_payload(incomplete_payload, schema_with_required_field.json_schema)
```

**Sources:** [tests/unit_tests/test_skeleton.py:51-83]()

---

## Integration with Validation Pipeline

The Schema System feeds into the validation pipeline through several touch points:

```mermaid
graph LR
    Schema["ProcessedSchema"]
    
    subgraph "Schema Outputs"
        JSONSchema["json_schema"]
        ValidatorMap["validator_map"]
        OutputSchema["output_schema"]
    end
    
    subgraph "Pipeline Stages"
        PreValidation["Pre-validation<br/>Type checking"]
        ValidatorExec["Validator Execution<br/>Constraint checking"]
        PostValidation["Post-validation<br/>Type coercion"]
    end
    
    Schema --> JSONSchema
    Schema --> ValidatorMap
    Schema --> OutputSchema
    
    JSONSchema --> PreValidation
    ValidatorMap --> ValidatorExec
    OutputSchema --> PostValidation
```

- **json_schema**: Used for structural validation before validators run
- **validator_map**: Maps property paths to validator instances for execution
- **output_schema**: Defines expected types for final output formatting

**Sources:** [tests/unit_tests/test_skeleton.py:280-290]()

---

## Summary

The Schema System provides a flexible, multi-format approach to defining LLM output structures:

1. **Three Input Formats**: RAIL XML for declarative schemas, Pydantic for Python-native definitions, and strings for simple cases
2. **Unified Representation**: All formats compile to `ProcessedSchema` with JSON Schema, validator mappings, and type definitions
3. **Type Registry**: Centralized type system combining simple and RAIL-specific types
4. **Validation Pipeline**: Integrated with payload validation, type coercion, and JSON extraction
5. **Complex Structures**: Support for nested objects, lists, and discriminated unions (choice elements)

The Schema System bridges user-facing schema declarations with the runtime validation engine, enabling precise control over LLM output structure and constraints.

**Sources:** [guardrails/datatypes.py:1-11](), [guardrails/schema/:1-10](), [tests/unit_tests/test_skeleton.py:1-291](), [tests/unit_tests/test_datatypes.py:1-44](), [tests/unit_tests/utils/test_json_utils.py:1-126]()

---

# Page: Schema Overview and Type Registry

# Schema Overview and Type Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/datatypes.py](guardrails/datatypes.py)
- [guardrails/schema/__init__.py](guardrails/schema/__init__.py)
- [guardrails/utils/pydantic_utils.py](guardrails/utils/pydantic_utils.py)
- [tests/unit_tests/test_datatypes.py](tests/unit_tests/test_datatypes.py)
- [tests/unit_tests/test_skeleton.py](tests/unit_tests/test_skeleton.py)

</details>



## Purpose and Scope

This document explains the type system that underpins Guardrails' schema processing. It covers the two type categories (`SimpleTypes` and `RailTypes`), the unified type registry, and how types are registered and referenced throughout the system. For information about specific schema formats (RAIL, Pydantic, JSON Schema), see sections [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4). For information about how validators are associated with types, see [2.2](#2.2).

---

## Type System Architecture

Guardrails maintains a unified type registry that combines two distinct type hierarchies: `SimpleTypes` (imported from the Guardrails API client) and `RailTypes` (defined internally for RAIL-specific constructs). This registry serves as the vocabulary for all schema definitions, whether they originate from RAIL specifications, Pydantic models, or string descriptions.

### Type Registry Implementation

The type registry is implemented as a simple list that aggregates type values from both hierarchies:

| Component | Source | Purpose |
|-----------|--------|---------|
| `types_registry` | [guardrails/datatypes.py:7-10]() | Master list of all supported types |
| `SimpleTypes` | `guardrails_api_client` | Standard primitive and collection types |
| `RailTypes` | `guardrails.types.rail` | RAIL-specific structural types |

```mermaid
graph TB
    subgraph "External Dependencies"
        APIClient["guardrails_api_client<br/>SimpleTypes enum"]
    end
    
    subgraph "Internal Type Definitions"
        RailTypesModule["guardrails.types.rail<br/>RailTypes enum"]
    end
    
    subgraph "Unified Registry"
        TypeRegistry["types_registry<br/>(List[str])"]
    end
    
    subgraph "Type Consumers"
        RAILParser["RAIL Parser<br/>rail_string_to_schema"]
        PydanticParser["Pydantic Parser<br/>pydantic_model_to_schema"]
        ValidatorRegistry["Validator Registration<br/>@register_validator"]
        SchemaValidator["Schema Validation<br/>validate_payload"]
    end
    
    APIClient -->|"[st.value for st in SimpleTypes]"| TypeRegistry
    RailTypesModule -->|"[rt.value for rt in RailTypes]"| TypeRegistry
    
    TypeRegistry --> RAILParser
    TypeRegistry --> PydanticParser
    TypeRegistry --> ValidatorRegistry
    TypeRegistry --> SchemaValidator
```

**Sources:** [guardrails/datatypes.py:1-11]()

---

## Type Categories

### SimpleTypes

`SimpleTypes` represents standard JSON-compatible data types that map directly to JSON Schema primitives. These types are defined in the `guardrails_api_client` package and include:

- **Primitive types**: `string`, `integer`, `float`, `boolean`
- **Collection types**: `list`, `object`
- **Null type**: `null`

These types form the foundation of all schema definitions and are universally understood across schema formats. When a RAIL specification declares `<string name="field"/>` or a Pydantic model uses `str`, both ultimately map to the `string` SimpleType.

### RailTypes

`RailTypes` represents RAIL-specific structural constructs that enable advanced schema patterns:

| RailType | Purpose | Usage Context |
|----------|---------|---------------|
| `choice` | Discriminated unions | Polymorphic output structures |
| `case` | Choice variants | Individual branches in a choice |

The `choice`/`case` pattern enables RAIL to express discriminated unions—structures where the presence of a discriminator field determines the schema for the remaining fields. This is particularly useful for modeling actions or events where different types require different data.

**Example RAIL pattern:**
```xml
<choice name="action" discriminator="action_type">
    <case name="fight">
        <string name="fight_move" />
    </case>
    <case name="flight">
        <string name="flight_direction" />
        <integer name="flight_speed" />
    </case>
</choice>
```

**Sources:** [guardrails/datatypes.py:4](), [tests/unit_tests/test_skeleton.py:87-108](), [tests/unit_tests/test_skeleton.py:120-163]()

---

## Type Usage in Schema Processing

### Type Validation During Parsing

When schemas are parsed (from RAIL, Pydantic, or strings), the type system validates that all referenced types exist in the registry. This prevents typos and ensures consistency across schema formats.

```mermaid
graph LR
    subgraph "Schema Input"
        RAILString["RAIL String<br/>&lt;integer name='count'/&gt;"]
        PydanticModel["Pydantic Model<br/>count: int"]
        StringDesc["String Description<br/>'An integer count'"]
    end
    
    subgraph "Type Resolution"
        TypeLookup["Type Lookup<br/>in types_registry"]
    end
    
    subgraph "Validated Schema"
        JSONSchema["JSON Schema<br/>{type: 'integer'}"]
    end
    
    RAILString -->|"'integer' type"| TypeLookup
    PydanticModel -->|"'integer' type"| TypeLookup
    StringDesc -->|"'integer' type"| TypeLookup
    
    TypeLookup -->|"Type exists"| JSONSchema
    TypeLookup -->|"Type missing"| ValidationError["ValidationError"]
```

**Sources:** [tests/unit_tests/test_skeleton.py:10-73]()

### Type Coercion

The type system also supports coercion between compatible types. For example, when validating payloads against schemas, the `coerce_types` utility function attempts to convert values to match the expected type from the schema:

- String to integer/float (if numeric)
- Integer to float
- Single value to list (when list expected)

This coercion occurs after parsing but before validation, ensuring that minor type mismatches don't cause validation failures.

**Sources:** [tests/unit_tests/test_skeleton.py:5](), [tests/unit_tests/test_skeleton.py:280-290]()

---

## Validator Type Registration

Validators can specify which types they apply to when registering. The `@register_validator` decorator accepts a type parameter that can be:

- A specific type string (e.g., `"string"`, `"integer"`)
- `"all"` to apply to all types

```mermaid
graph TB
    subgraph "Validator Definition"
        ValidatorClass["@register_validator('test-validator', 'all')<br/>class TestValidator(Validator)"]
    end
    
    subgraph "Type Registry Integration"
        TypeRegistry["types_registry"]
        ValidatorMap["validator_map<br/>(type → List[Validator])"]
    end
    
    subgraph "Schema Field Assignment"
        StringField["&lt;string name='field'<br/>validators='test-validator: args'/&gt;"]
        IntegerField["&lt;integer name='count'<br/>validators='test-validator: args'/&gt;"]
    end
    
    ValidatorClass -->|"type='all'"| ValidatorMap
    TypeRegistry -.->|"Type validation"| ValidatorMap
    
    ValidatorMap --> StringField
    ValidatorMap --> IntegerField
```

When a schema field declares validators, the system looks up applicable validators based on the field's type. Validators registered with `"all"` are available for any type, while type-specific validators are only available for their designated types.

**Sources:** [tests/unit_tests/test_datatypes.py:10-16]()

---

## Type-to-JSON-Schema Mapping

The type registry enables consistent translation to JSON Schema across all schema input formats:

| Guardrails Type | JSON Schema Type | Additional Properties |
|-----------------|------------------|----------------------|
| `string` | `"string"` | May include `format`, `pattern` |
| `integer` | `"integer"` | May include `minimum`, `maximum` |
| `float` | `"number"` | May include `minimum`, `maximum` |
| `boolean` | `"boolean"` | None |
| `list` | `"array"` | Requires `items` schema |
| `object` | `"object"` | May include `properties`, `required` |
| `choice` | `"object"` | Uses `oneOf` or discriminator mapping |
| `case` | Individual variant schema | Part of parent `choice` |

This mapping is used by:
- RAIL parser to convert RAIL specs to JSON Schema ([3.2](#3.2))
- Pydantic parser to extract JSON Schema from `BaseModel.model_json_schema()` ([3.3](#3.3))
- OpenAI function calling to generate tool schemas ([3.4](#3.4))

**Sources:** [guardrails/utils/pydantic_utils.py:16-61](), [tests/unit_tests/test_skeleton.py:280-290]()

---

## Schema Validation Against Type System

```mermaid
sequenceDiagram
    participant User
    participant SchemaParser
    participant TypeRegistry
    participant JSONSchemaValidator
    participant PayloadValidator
    
    User->>SchemaParser: Parse schema (RAIL/Pydantic/string)
    SchemaParser->>TypeRegistry: Lookup type for each field
    
    alt Type exists
        TypeRegistry-->>SchemaParser: Type metadata
        SchemaParser->>JSONSchemaValidator: Convert to JSON Schema
        JSONSchemaValidator-->>SchemaParser: Validated JSON Schema
    else Type not found
        TypeRegistry-->>SchemaParser: Type not in registry
        SchemaParser-->>User: ValidationError
    end
    
    SchemaParser-->>User: ProcessedSchema
    
    User->>PayloadValidator: validate_payload(data, schema)
    PayloadValidator->>PayloadValidator: coerce_types(data, schema)
    PayloadValidator->>PayloadValidator: Validate structure
    
    alt Validation passes
        PayloadValidator-->>User: Success
    else Validation fails
        PayloadValidator-->>User: SchemaValidationError
    end
```

The type system enforces two levels of validation:

1. **Schema validation**: Ensures all type references in the schema are valid
2. **Payload validation**: Ensures data conforms to the schema's type requirements

**Sources:** [tests/unit_tests/test_skeleton.py:280-290](), [guardrails/datatypes.py:7-10]()

---

## Type System Integration Points

### Integration with RAIL Parsing

When parsing RAIL specifications, element tags map directly to type names:
- `<string>` → `"string"` type
- `<integer>` → `"integer"` type
- `<list>` → `"list"` type
- `<object>` → `"object"` type
- `<choice>` → `"choice"` RailType

For details on RAIL parsing, see [3.2](#3.2).

### Integration with Pydantic Models

When converting Pydantic models to schemas, Python type hints map to Guardrails types:
- `str` → `"string"` type
- `int` → `"integer"` type
- `float` → `"float"` type
- `bool` → `"boolean"` type
- `List[T]` → `"list"` type with item schema
- `BaseModel` subclass → `"object"` type

The conversion uses Pydantic's `model_json_schema()` method, which already produces JSON Schema. Guardrails then validates this schema against its type registry.

For details on Pydantic integration, see [3.3](#3.3).

### Integration with OpenAI Function Calling

When generating OpenAI function calling schemas, the type system ensures that the resulting JSON Schema is compatible with OpenAI's requirements:
- Top-level must be `"object"` type
- All types must map to valid JSON Schema types
- Nested structures are properly represented

The `convert_pydantic_model_to_openai_fn` function wraps the schema in an OpenAI function parameter structure.

For details on OpenAI function calling, see [3.4](#3.4).

**Sources:** [guardrails/utils/pydantic_utils.py:16-61]()

---

## Summary

The type system in Guardrails provides:

1. **Unified vocabulary**: `types_registry` combines `SimpleTypes` and `RailTypes`
2. **Cross-format consistency**: Same types work in RAIL, Pydantic, and string schemas
3. **Validation foundation**: Type checking occurs during schema parsing and payload validation
4. **Extensibility**: Validators register against specific types or `"all"` types
5. **Standard mapping**: Consistent translation to JSON Schema primitives

This type system enables Guardrails to support multiple schema input formats while maintaining a single validation and processing pipeline.

---

# Page: RAIL Specifications

# RAIL Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/datatypes.py](guardrails/datatypes.py)
- [guardrails/schema/__init__.py](guardrails/schema/__init__.py)
- [guardrails/utils/pydantic_utils.py](guardrails/utils/pydantic_utils.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/test_datatypes.py](tests/unit_tests/test_datatypes.py)
- [tests/unit_tests/test_skeleton.py](tests/unit_tests/test_skeleton.py)

</details>



RAIL (Reliable AI Language) specifications provide an XML-based declarative format for defining validation schemas, prompts, and instructions in Guardrails. RAIL specifications enable you to define validation rules, data types, and failure handling strategies in a structured format that integrates with the core validation engine.

For information about using Pydantic models for structured validation, see page 3.3. For details about the core validation system that processes RAIL specifications, see page 2.

## RAIL XML Structure

RAIL specifications use XML syntax to define validation schemas with three main components: the root `<rail>` element, output specifications, and prompt definitions. The RAIL format is parsed by `rail_string_to_schema` and processed into an internal schema representation.

### Basic RAIL Structure

**RAIL Document Structure**
```mermaid
graph TD
    RailElement["&lt;rail version='0.1'&gt;"]
    OutputElement["&lt;output&gt;"]
    PromptElement["&lt;prompt&gt;"]
    DataTypes["Data Type Elements"]
    ValidatorAttrs["validators attribute"]
    OnFailAttrs["on-fail-* attributes"]
    
    RailElement --> OutputElement
    RailElement --> PromptElement
    OutputElement --> DataTypes
    DataTypes --> ValidatorAttrs
    DataTypes --> OnFailAttrs
    
    DataTypes --> StringType["&lt;string&gt;"]
    DataTypes --> IntegerType["&lt;integer&gt;"]
    DataTypes --> ObjectType["&lt;object&gt;"]
    DataTypes --> ListType["&lt;list&gt;"]
    DataTypes --> ChoiceType["&lt;choice&gt;"]
```

Sources: [tests/integration_tests/test_guard.py:37-64](), [tests/unit_tests/test_skeleton.py:13-33]()

### Core RAIL Elements

| Element | Purpose | Required Attributes | Optional Attributes |
|---------|---------|---------------------|---------------------|
| `<rail>` | Root container | `version` (currently "0.1") | None |
| `<output>` | Defines output schema container | None | `type` (for string outputs) |
| `<prompt>` | Contains prompt template with variable substitution | None | None |
| Data type elements | Define structured schema fields | `name` (except in lists) | `description`, `required`, `validators`, `on-fail-*` |

The `<output>` element can either contain nested data type elements for structured JSON output, or use the `type="string"` attribute for simple string validation.

Sources: [tests/integration_tests/test_guard.py:37-64](), [tests/integration_tests/test_async.py:324-336](), [tests/unit_tests/test_skeleton.py:13-33]()

## RAIL Data Types

RAIL supports a comprehensive set of data types for schema definition, derived from `SimpleTypes` and `RailTypes` in the types registry.

### Primitive Data Types

**Supported Primitive Types**
```mermaid
graph LR
    PrimitiveTypes["RAIL Primitive Types"]
    
    PrimitiveTypes --> string["&lt;string&gt;"]
    PrimitiveTypes --> integer["&lt;integer&gt;"]
    PrimitiveTypes --> float["&lt;float&gt;"]
    PrimitiveTypes --> bool["&lt;bool&gt;"]
    
    PrimitiveTypes --> email["&lt;email&gt;"]
    PrimitiveTypes --> url["&lt;url&gt;"]
    PrimitiveTypes --> date["&lt;date&gt;"]
    PrimitiveTypes --> time["&lt;time&gt;"]
```

Sources: [tests/integration_tests/test_guard.py:37-52](), [guardrails/datatypes.py:1-11]()

| Type | XML Element | Python Type | Example |
|------|-------------|-------------|---------|
| String | `<string>` | `str` | `<string name="title" description="Movie title" />` |
| Integer | `<integer>` | `int` | `<integer name="count" />` |
| Float | `<float>` | `float` | `<float name="price" />` |
| Boolean | `<bool>` | `bool` | `<bool name="is_active" />` |
| Email | `<email>` | `str` | `<email name="contact" />` |
| URL | `<url>` | `str` | `<url name="website" />` |
| Date | `<date>` | `str` | `<date name="release_date" />` |
| Time | `<time>` | `str` | `<time name="start_time" />` |

Sources: [tests/integration_tests/test_guard.py:42-50]()

### Container Data Types

RAIL provides container types for structured data: `<object>` for dictionaries and `<list>` for arrays.

**Container Type Structure**
```mermaid
graph TD
    ObjectElement["&lt;object name='my_object'&gt;"]
    ListElement["&lt;list name='my_list'&gt;"]
    
    ObjectElement --> ObjectChildren["Named child elements"]
    ListElement --> ListChild["Single type definition"]
    
    ObjectChildren --> StringChild["&lt;string name='field1'/&gt;"]
    ObjectChildren --> IntChild["&lt;integer name='field2'/&gt;"]
    
    ListChild --> ListItemType["&lt;string /&gt; or &lt;object&gt;"]
```

Sources: [tests/unit_tests/test_skeleton.py:14-33]()

**Object Example:**
```xml
<object name="person">
    <string name="name" />
    <integer name="age" />
    <email name="contact" />
</object>
```

**List Example:**
```xml
<list name="items">
    <object>
        <string name="name" />
        <float name="price" />
    </object>
</list>
```

Lists contain a single child element that defines the type of all list items. For lists of primitives, use unnamed elements (e.g., `<string />`). For lists of objects, define the object structure.

Sources: [tests/unit_tests/test_skeleton.py:14-47](), [tests/integration_tests/test_guard.py:1027-1032]()

### Choice Elements with Discriminators

The `<choice>` element enables polymorphic schemas where different cases can have different structures, selected by a discriminator field.

**Choice Element Architecture**
```mermaid
graph TD
    ChoiceElement["&lt;choice name='action' discriminator='action_type'&gt;"]
    Case1["&lt;case name='fight'&gt;"]
    Case2["&lt;case name='flight'&gt;"]
    
    ChoiceElement --> Case1
    ChoiceElement --> Case2
    
    Case1 --> Case1Fields["Case-specific fields"]
    Case2 --> Case2Fields["Case-specific fields"]
    
    Case1Fields --> FightMove["&lt;string name='fight_move'/&gt;"]
    Case2Fields --> FlightDir["&lt;string name='flight_direction'/&gt;"]
    Case2Fields --> FlightSpeed["&lt;integer name='flight_speed'/&gt;"]
```

Sources: [tests/unit_tests/test_skeleton.py:85-108]()

**Choice Element Example:**
```xml
<choice name="action" discriminator="action_type" on-fail-choice="exception">
    <case name="fight">
        <string name="fight_move" 
                validators="valid-choices: {['punch','kick','headbutt']}"
                on-fail-valid-choices="exception" />
    </case>
    <case name="flight">
        <string name="flight_direction" 
                validators="valid-choices: {['north','south','east','west']}"
                on-fail-valid-choices="exception" />
        <integer name="flight_speed" 
                 validators="valid-choices: {[1,2,3,4]}"
                 on-fail-valid-choices="exception" />
    </case>
</choice>
```

The discriminator field (`action_type` in this example) determines which case schema to validate against. The LLM output must include this field with a value matching one of the case names.

Sources: [tests/unit_tests/test_skeleton.py:85-108](), [tests/unit_tests/test_skeleton.py:120-163]()

## Validator Attachment

RAIL specifications attach validators to data type elements using the `validators` attribute and configure failure handling with `on-fail-*` attributes.

### Validator Syntax

**Validator Attachment Methods**
```mermaid
graph TD
    DataTypeElement["Data Type Element"]
    ValidatorsAttr["validators attribute"]
    OnFailAttr["on-fail-validator-name attribute"]
    
    DataTypeElement --> ValidatorsAttr
    DataTypeElement --> OnFailAttr
    
    ValidatorsAttr --> SingleValidator["validators='validator-name'"]
    ValidatorsAttr --> MultipleValidators["validators='val1 val2'"]
    ValidatorsAttr --> WithArgs["validators='validator: arg1 arg2'"]
    ValidatorsAttr --> WithStructuredArgs["validators='validator: {[1,2,3]}'"]
    
    OnFailAttr --> ReaskAction["on-fail-validator='reask'"]
    OnFailAttr --> FixAction["on-fail-validator='fix'"]
    OnFailAttr --> FilterAction["on-fail-validator='filter'"]
    OnFailAttr --> NoopAction["on-fail-validator='noop'"]
    OnFailAttr --> ExceptionAction["on-fail-validator='exception'"]
    OnFailAttr --> RefAction["on-fail-validator='refrain'"]
```

Sources: [tests/unit_tests/test_datatypes.py:19-43](), [tests/unit_tests/test_skeleton.py:85-108]()

### Validator Argument Syntax

Validators can accept arguments using colon-separated syntax with structured data:

| Syntax Pattern | Example | Parsed As |
|----------------|---------|-----------|
| Simple args | `validator: arg1 arg2` | `["arg1", "arg2"]` |
| List argument | `validator: {[1,2,3]}` | `[[1, 2, 3]]` |
| Dict argument | `validator: {{'a': 1, 'b': 2}}` | `[{"a": 1, "b": 2}]` |
| Mixed arguments | `validator: {3} {{'a': 1}} c` | `[3, {"a": 1}, "c"]` |

The curly braces `{}` denote structured arguments that are parsed as Python literals.

Sources: [tests/unit_tests/test_datatypes.py:19-43]()

### On-Fail Actions

Each validator can specify a failure handling action using the `on-fail-<validator-name>` attribute:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `reask` | Re-prompt LLM with validation feedback | When LLM can likely fix the issue |
| `fix` | Apply validator's fix_value if available | When programmatic fix is possible |
| `filter` | Remove the invalid value | When optional fields can be omitted |
| `noop` | Continue with invalid value | When validation is advisory only |
| `exception` | Raise an exception | When invalid output is unacceptable |
| `refrain` | Set field to special refrain value | When LLM should acknowledge inability |

Sources: [tests/integration_tests/test_guard.py:254-310]()

**Example with Multiple Validators:**
```xml
<string name="description"
        validators="valid-length lower-case"
        on-fail-valid-length="reask"
        on-fail-lower-case="fix" />
```

Sources: [tests/integration_tests/test_assets/validators.py](), [tests/integration_tests/test_guard.py:20-26]()

## Integration with Guard Classes

RAIL specifications integrate with the Guard system through factory methods that parse the XML and construct the validation pipeline.

### Guard Factory Methods

**RAIL to Guard Conversion Flow**
```mermaid
graph LR
    RailString["RAIL XML String"]
    ForRailString["Guard.for_rail_string()"]
    RailParser["rail_string_to_schema()"]
    ProcessedSchema["ProcessedSchema"]
    GuardInit["Guard.__init__()"]
    GuardInstance["Guard instance"]
    
    RailString --> ForRailString
    ForRailString --> RailParser
    RailParser --> ProcessedSchema
    ProcessedSchema --> GuardInit
    GuardInit --> GuardInstance
    
    ProcessedSchema --> JSONSchema["json_schema"]
    ProcessedSchema --> ValidatorMap["validator_map"]
    ProcessedSchema --> OutputSchema["output_schema"]
```

Sources: [tests/integration_tests/test_guard.py:106-113](), [guardrails/schema/rail_schema.py]()

The `Guard.for_rail_string()` method performs the following steps:
1. Parses the RAIL XML using `rail_string_to_schema()`
2. Extracts the JSON schema, validator mappings, and output type
3. Constructs prompt from `<prompt>` element
4. Initializes a Guard instance with the processed schema

The `AsyncGuard.for_rail_string()` method provides identical functionality for asynchronous execution.

Sources: [tests/integration_tests/test_guard.py:110](), [tests/integration_tests/test_async.py:38]()

### String Output Type

For simple string validation (non-JSON), the `<output>` element uses `type="string"` and validators are attached directly to the output element:

```xml
<rail version="0.1">
<output
  type="string"
  validators="two-words"
  on-fail-two-words="fix"
/>
<prompt>
Generate a two-word pizza name
</prompt>
</rail>
```

Sources: [tests/integration_tests/test_async.py:324-336](), [tests/integration_tests/test_python_rail.py:187-226]()

### Structured Output Type

For JSON validation, the `<output>` element contains nested data type elements:

```xml
<rail version="0.1">
<output>
    <string name="dummy_string" description="Any dummy string" />
    <integer name="dummy_integer" description="Any dummy integer" />
    <list name="dummy_list" description="Any dummy list" />
    <object name="dummy_object" description="Any dummy object" />
</output>
<prompt>
Generate a JSON of dummy data
${gr.complete_json_suffix}
</prompt>
</rail>
```

The `${gr.complete_json_suffix}` variable is a prompt helper that instructs the LLM to generate valid JSON.

Sources: [tests/integration_tests/test_guard.py:37-64]()

## Prompt Template Integration

RAIL specifications include prompt templates that support variable substitution and integration with Guardrails prompt helpers.

### Prompt Variables and Substitution

**Prompt Compilation Process**
```mermaid
graph TD
    PromptElement["&lt;prompt&gt; element"]
    PromptTemplate["Prompt template string"]
    Variables["Variable placeholders"]
    GuardCall["guard() call"]
    PromptParams["prompt_params dict"]
    CompiledPrompt["Compiled prompt"]
    
    PromptElement --> PromptTemplate
    PromptTemplate --> Variables
    GuardCall --> PromptParams
    Variables --> Substitution["Variable substitution"]
    PromptParams --> Substitution
    Substitution --> CompiledPrompt
    
    Variables --> UserVar["${user_var}"]
    Variables --> GRHelper["${gr.helper}"]
```

Sources: [tests/integration_tests/test_guard.py:175-184]()

The `<prompt>` element supports two types of variables:

| Variable Type | Syntax | Purpose | Example |
|---------------|--------|---------|---------|
| User variables | `${variable_name}` | Runtime parameter substitution | `${document}`, `${director}` |
| Guardrails helpers | `${gr.helper_name}` | Built-in prompt templates | `${gr.complete_json_suffix}` |

**Example with Variable Substitution:**
```xml
<prompt>
Extract information from the following document:

${document}

${gr.complete_json_suffix}
</prompt>
```

When calling the guard:
```python
guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)
```

Sources: [tests/integration_tests/test_guard.py:175-184](), [tests/integration_tests/test_guard.py:280-286]()

### Guardrails Prompt Helpers

Built-in prompt helpers assist with common prompt patterns:

| Helper | Purpose | Usage |
|--------|---------|-------|
| `${gr.complete_json_suffix}` | Instructs LLM to output valid JSON | Add at end of JSON prompts |
| `${gr.xml_suffix_prompt_examples}` | Provides XML examples for schema | Use in system messages |
| `${gr.xml_suffix_without_examples}` | Schema without examples | Use in user messages |
| `${gr.complete_string_suffix}` | Instructs LLM for string output | Add at end of string prompts |

Sources: [tests/integration_tests/test_guard.py:58-59](), [tests/integration_tests/test_python_rail.py:119-133]()

## Re-asking with RAIL

RAIL specifications integrate with the re-asking system to handle validation failures through iterative correction. The `on-fail` attributes determine how validation failures trigger re-asks.

### Re-ask Execution Flow

**Re-ask Process with RAIL**
```mermaid
sequenceDiagram
    participant Guard as "Guard"
    participant LLM as "LLM"
    participant Validators as "RAIL Validators"
    participant ReAsk as "ReAsk System"
    
    Guard->>LLM: Initial prompt
    LLM->>Guard: Raw output
    Guard->>Validators: Validate with RAIL schema
    
    alt Validation passes
        Validators->>Guard: PassResult
    else on-fail="reask"
        Validators->>ReAsk: FailResult + FieldReAsk
        ReAsk->>Guard: Reask prompt
        Guard->>LLM: Reask prompt
        LLM->>Guard: Corrected output
        Guard->>Validators: Re-validate
    else on-fail="fix"
        Validators->>Guard: Apply fix_value
    else on-fail="filter"
        Validators->>Guard: Remove invalid field
    end
```

Sources: [tests/integration_tests/test_guard.py:138-252](), [tests/integration_tests/test_async.py:17-90]()

### Full Schema vs Field-Level Reask

RAIL supports two reask modes controlled by the `full_schema_reask` parameter:

**Field-Level Reask** (`full_schema_reask=False`):
- Only failed fields are included in reask prompt
- More efficient token usage
- Preserves passing fields from previous iteration

**Full Schema Reask** (`full_schema_reask=True`):
- Entire schema included in reask prompt
- LLM regenerates all fields
- Used when failures may affect multiple fields

Sources: [tests/integration_tests/test_guard.py:121-184](), [tests/integration_tests/test_pydantic.py:103-183]()

### Reask Iteration Tracking

The Call history tracks each reask iteration:

```python
call = guard.history.first
assert call.iterations.length == 2  # Initial + 1 reask

# First iteration (initial attempt)
first_iteration = call.iterations.first
assert first_iteration.raw_output == initial_llm_output
assert first_iteration.validation_response  # Contains FieldReAsk objects

# Second iteration (reask)
reask_iteration = call.iterations.at(1)
assert reask_iteration.raw_output == reask_llm_output
assert call.guarded_output  # Final validated output
```

Sources: [tests/integration_tests/test_guard.py:189-251]()

### Skeleton Reask

When validation fails catastrophically (e.g., unparseable output), Guardrails generates a skeleton example:

```python
# On catastrophic failure
reask = SkeletonReAsk(
    fail_results=[...],
    skeleton=generated_example
)
```

The skeleton example guides the LLM toward the expected structure.

Sources: [tests/integration_tests/test_guard.py:707-783](), [tests/integration_tests/test_parsing.py:14-63]()

## Validation History Integration

RAIL-based Guards integrate with the call history system to track validation iterations and outcomes.

### History Tracking with RAIL

```mermaid
graph TD
    GuardCall["Guard Call"]
    IterationTracking["Iteration Tracking"]
    ValidationResults["Validation Results"]
    CallHistory["Call History"]
    
    GuardCall --> IterationTracking
    IterationTracking --> ValidationResults
    ValidationResults --> CallHistory
    
    IterationTracking --> FirstIteration["First Iteration"]
    IterationTracking --> ReaskIteration["Re-ask Iterations"]
    IterationTracking --> FinalIteration["Final Iteration"]
    
    CallHistory --> CompiledMessages["call.compiled_messages"]
    CallHistory --> RawOutputs["call.raw_outputs"]
    CallHistory --> ValidationResponses["call.validation_response"]
```

The history system tracks each iteration's compiled messages, raw outputs, and validation responses, providing complete visibility into the RAIL-driven validation process.

Sources: [tests/integration_tests/test_async.py:50-89](), [tests/integration_tests/test_multi_reask.py:40-75]()

## Parsing and Error Handling

RAIL specifications participate in the parsing pipeline where LLM outputs are validated against the defined schema.

### Parsing Flow with RAIL

```mermaid
sequenceDiagram
    participant Guard as "Guard Instance"
    participant Parser as "Output Parser"
    participant Validator as "RAIL Validators"
    participant ReaskSystem as "Re-ask System"
    
    Guard->>Parser: Parse LLM output
    Parser->>Validator: Apply RAIL validators
    
    alt Validation Passes
        Validator->>Guard: Return validated output
    else Validation Fails
        Validator->>ReaskSystem: Trigger on-fail action
        ReaskSystem->>Guard: Generate re-ask prompt
        Guard->>Parser: Parse new LLM output
        Parser->>Validator: Re-validate
    end
```

When parsing fails or validation fails, the RAIL specification's on-fail configuration determines the response strategy, potentially triggering re-asking with corrective prompts.

Sources: [tests/integration_tests/test_parsing.py](), [tests/integration_tests/test_async.py]()

---

# Page: Pydantic Integration

# Pydantic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/schema/__init__.py](guardrails/schema/__init__.py)
- [guardrails/utils/pydantic_utils.py](guardrails/utils/pydantic_utils.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/utils/pydantic_utils/v2.py](tests/unit_tests/utils/pydantic_utils/v2.py)

</details>



This page explains how to use Pydantic `BaseModel` classes as output schemas in Guardrails, including the `Guard.for_pydantic()` initialization method, how Pydantic models are converted to internal schemas, and integration with Guardrails validators. For information about RAIL specifications, see [RAIL Specifications](#3.2). For details on JSON schema generation and OpenAI function calling, see [JSON Schema and OpenAI Function Calling](#3.4).

## Overview

Guardrails supports Pydantic v2 `BaseModel` classes as an alternative to RAIL XML-like specifications for defining output schemas. This integration allows developers to leverage Pydantic's type system, validation decorators, and field definitions while benefiting from Guardrails' validation framework and re-asking capabilities.

The integration works by converting Pydantic models into Guardrails' internal `ProcessedSchema` representation, which maintains both the JSON schema structure and the validator mappings needed for validation execution.

Sources: [tests/integration_tests/test_guard.py:106-113](), [tests/integration_tests/test_python_rail.py:40-96]()

## Basic Pydantic Guard Initialization

### Guard.for_pydantic() Method

The primary entry point for using Pydantic models is `Guard.for_pydantic()`, which accepts a Pydantic `BaseModel` class and optional messages:

```python
from pydantic import BaseModel, Field
import guardrails as gd

class Movie(BaseModel):
    title: str
    director: str
    release_year: int

guard = gd.Guard.for_pydantic(
    output_class=Movie,
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Give me information about Inception."}
    ]
)

result = guard(model="gpt-3.5-turbo")
```

The `output_class` parameter accepts either a single `BaseModel` class or `List[BaseModel]` for top-level list outputs. The `messages` parameter defines the prompt structure, following the same pattern as described in [LLM Provider Integration](#2.4).

Sources: [tests/integration_tests/test_guard.py:862-866](), [tests/integration_tests/test_guard.py:1001-1006]()

### AsyncGuard Support

Pydantic models work identically with `AsyncGuard.for_pydantic()`:

```python
guard = gd.AsyncGuard.for_pydantic(
    output_class=Movie,
    messages=[{"role": "user", "content": "..."}]
)

result = await guard(llm_api=my_async_llm)
```

Sources: [tests/integration_tests/test_async.py:152-160]()

## Pydantic Models with Guardrails Validators

### Attaching Validators to Fields

Guardrails validators can be attached to Pydantic fields using the `Field()` function's `json_schema_extra` parameter or directly in custom field definitions:

```python
from pydantic import BaseModel, Field
from guardrails.validators import ValidLength
from guardrails.types import OnFailAction

class Details(BaseModel):
    website: str = Field(
        json_schema_extra={
            "validators": [
                ValidLength(min=9, max=100, on_fail=OnFailAction.REASK)
            ]
        }
    )
```

Custom validators can also be registered and used:

```python
from guardrails import Validator, register_validator

@register_validator(name="is-valid-director", data_type="string")
class IsValidDirector(Validator):
    def validate(self, value, metadata):
        valid_names = ["Christopher Nolan", "Steven Spielberg"]
        if value not in valid_names:
            return FailResult(
                error_message=f"Value {value} is not a valid director."
            )
        return PassResult()

class Director(BaseModel):
    name: str = Field(validators=[IsValidDirector()])
```

Sources: [tests/integration_tests/test_python_rail.py:22-37](), [tests/integration_tests/test_python_rail.py:64-68](), [tests/integration_tests/test_python_rail.py:94]()

### Pydantic Native Validation vs Guardrails Validation

Pydantic's native validation decorators (`@field_validator`, `@model_validator`) execute **after** Guardrails validation and do **not** trigger re-asking. They are useful for final validation but cannot leverage Guardrails' correction mechanisms:

```python
from pydantic import BaseModel, field_validator, model_validator

class BoxOfficeRevenue(BaseModel):
    gross: float
    
    # This runs AFTER Guardrails validation
    # Failures here raise ValueError, not trigger reask
    @field_validator("gross")
    def validate_gross(cls, gross):
        if gross <= 0:
            raise ValueError("Gross must be positive")
        return gross

class Details(BaseModel):
    budget: float
    revenue: BoxOfficeRevenue
    
    # Model-level validation also runs AFTER Guardrails
    @model_validator(mode="before")
    def validate_budget_and_gross(cls, values):
        if values["budget"] >= values["revenue"]["gross"]:
            raise ValueError("Budget must be less than gross")
        return values
```

The validation order is:
1. LLM generates output
2. Output is parsed to structured data
3. **Guardrails validators execute** (can trigger reask)
4. Pydantic field/model validators execute (raises exceptions)

Sources: [tests/integration_tests/test_python_rail.py:46-50](), [tests/integration_tests/test_python_rail.py:72-79](), [tests/integration_tests/test_python_rail.py:178-184]()

## Schema Conversion Pipeline

### Pydantic to ProcessedSchema Flow

```mermaid
graph TB
    PydanticModel["Pydantic BaseModel<br/>(e.g., Movie)"]
    ForPydantic["Guard.for_pydantic()<br/>method call"]
    PydanticParser["pydantic_model_to_schema()<br/>conversion function"]
    JSONSchema["model.model_json_schema()<br/>Pydantic's JSON schema"]
    ValidatorExtraction["Extract validators from<br/>json_schema_extra"]
    ProcessedSchema["ProcessedSchema<br/>json_schema<br/>validators<br/>validator_map<br/>output_type"]
    
    PydanticModel --> ForPydantic
    ForPydantic --> PydanticParser
    PydanticParser --> JSONSchema
    PydanticParser --> ValidatorExtraction
    JSONSchema --> ProcessedSchema
    ValidatorExtraction --> ProcessedSchema
    
    ProcessedSchema --> ValidationEngine["Validation Engine<br/>executes validators"]
    ProcessedSchema --> PromptGeneration["Prompt Generation<br/>complete_json_suffix"]
    ProcessedSchema --> OpenAITools["OpenAI Function Tools<br/>convert_pydantic_model_to_openai_fn"]
```

**Schema Conversion Pipeline**

The conversion process extracts:
- **JSON Schema**: Generated via Pydantic's `model_json_schema()` method
- **Validators**: Extracted from `Field(..., json_schema_extra={"validators": [...]})` annotations
- **Validator Map**: Maps JSON paths to validator instances
- **Output Type**: Determines if output is object, list, or string

Sources: [guardrails/utils/pydantic_utils.py:16-61](), [tests/integration_tests/test_python_rail.py:98-134]()

## Message Handling with Pydantic Models

### Message Structure

When using `Guard.for_pydantic()`, messages can be provided during initialization or at call time:

```python
# Messages at initialization
guard = gd.Guard.for_pydantic(
    output_class=Movie,
    messages=[
        {"role": "system", "content": "System instructions"},
        {"role": "user", "content": "User prompt with ${param}"}
    ]
)

# Messages at call time (overrides initialization messages)
result = guard(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Different prompt"}],
    prompt_params={"param": "value"}
)
```

### Prompt Parameter Substitution

Prompt parameters are substituted using `${variable}` syntax, similar to RAIL specifications. The `prompt_params` argument in the guard call provides the substitution values:

```python
guard = gd.Guard.for_pydantic(
    output_class=Director,
    messages=[{
        "role": "user",
        "content": "Give me info about ${director}'s movies"
    }]
)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"director": "Christopher Nolan"}
)
```

Sources: [tests/integration_tests/test_python_rail.py:115-142](), [tests/integration_tests/test_guard.py:862-890]()

### Message History Support

Pydantic guards support full message histories, including system messages, user messages, and assistant responses:

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Tell me about a movie."},
    {"role": "assistant", "content": "Sure, which one?"},
    {"role": "user", "content": "Inception"}
]

guard = gd.Guard.for_pydantic(
    output_class=Movie,
    messages=messages
)
```

Sources: [tests/integration_tests/test_guard.py:862-890]()

## OpenAI Function Calling Integration

### convert_pydantic_model_to_openai_fn

Pydantic models are automatically converted to OpenAI function calling format using the `convert_pydantic_model_to_openai_fn()` utility:

```mermaid
graph LR
    PydanticModel["Pydantic Model"]
    JSONSchema["model_json_schema()"]
    FunctionParams["OpenAI Function<br/>{<br/>name: title<br/>parameters: schema<br/>description?: desc<br/>}"]
    
    PydanticModel --> JSONSchema
    JSONSchema --> FunctionParams
    
    ListCheck{"Is List[Model]?"}
    PydanticModel --> ListCheck
    ListCheck -->|Yes| ArrayWrapper["Wrap in array schema<br/>{type: 'array', items: schema}"]
    ListCheck -->|No| JSONSchema
    ArrayWrapper --> FunctionParams
```

**OpenAI Function Parameter Generation**

The conversion process:
1. Calls `model.model_json_schema()` to get JSON schema
2. If the model is wrapped in `List[...]`, creates an array schema wrapper
3. Extracts title and description fields
4. Formats as OpenAI function parameters

Example conversion:

```python
from pydantic import BaseModel, Field
from guardrails.utils.pydantic_utils import convert_pydantic_model_to_openai_fn

class Foo(BaseModel):
    bar: str = Field(description="some string value")

fn_params = convert_pydantic_model_to_openai_fn(Foo)
# Returns:
# {
#     "name": "Foo",
#     "parameters": {
#         "title": "Foo",
#         "type": "object",
#         "properties": {
#             "bar": {
#                 "title": "Bar",
#                 "description": "some string value",
#                 "type": "string"
#             }
#         },
#         "required": ["bar"]
#     }
# }
```

Sources: [guardrails/utils/pydantic_utils.py:16-61](), [tests/unit_tests/utils/pydantic_utils/v2.py:12-48]()

### List Type Handling

For `List[BaseModel]` types, the schema is wrapped in an array container:

```python
from typing import List

fn_params = convert_pydantic_model_to_openai_fn(List[Foo])
# Returns:
# {
#     "name": "Array<Foo>",
#     "parameters": {
#         "title": "Array<Foo>",
#         "type": "array",
#         "items": {
#             "title": "Foo",
#             "type": "object",
#             "properties": {...}
#         }
#     }
# }
```

Sources: [guardrails/utils/pydantic_utils.py:30-49](), [tests/unit_tests/utils/pydantic_utils/v2.py:50-70]()

## Complex Type Support

### Union Types and Discriminators

Pydantic's discriminated unions are fully supported:

```python
from typing import Union, Literal
from pydantic import BaseModel, Field

class BoxOfficeRevenue(BaseModel):
    revenue_type: Literal["box_office"]
    gross: float
    opening_weekend: float

class StreamingRevenue(BaseModel):
    revenue_type: Literal["streaming"]
    subscriptions: int
    subscription_fee: float

class Details(BaseModel):
    revenue: Union[BoxOfficeRevenue, StreamingRevenue] = Field(
        ..., 
        discriminator="revenue_type"
    )
```

The discriminator field (`revenue_type`) guides the parser to select the correct union member during validation.

Sources: [tests/integration_tests/test_python_rail.py:40-84]()

### Container Types

Guardrails supports annotated and non-annotated container types:

```python
from typing import List, Dict
from pydantic import BaseModel

class ContainerModel(BaseModel):
    # Annotated containers
    annotated_dict: Dict[str, str] = {}
    annotated_list: List[str] = []
    
    # Non-annotated containers
    dict_: Dict = {}
    list_: List = []
    
    # Nested containers
    annotated_dict_in_list: List[Dict[str, str]] = []
    annotated_list_in_dict: Dict[str, List[str]] = {}
```

All container types are validated according to their type annotations. Empty defaults are supported.

Sources: [tests/integration_tests/test_pydantic.py:185-227]()

### Top-Level List Return Types

Guards can return lists directly by passing `List[BaseModel]` to `for_pydantic()`:

```python
from typing import List
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

guard = gd.Guard.for_pydantic(
    output_class=List[Item],
    messages=[{
        "role": "user",
        "content": "List grocery items."
    }]
)

# Returns: [{"name": "apple", "price": 1.0}, ...]
```

Sources: [tests/integration_tests/test_guard.py:1034-1057]()

## Reask Behavior with Pydantic Models

### Field-Level Reask

When a validator on a Pydantic field fails with `on_fail=OnFailAction.REASK`, the system generates a reask prompt targeting that specific field:

```mermaid
sequenceDiagram
    participant Guard
    participant LLM
    participant Validator
    participant PydanticParser
    
    Guard->>LLM: Initial prompt with full schema
    LLM-->>Guard: JSON response
    Guard->>PydanticParser: Parse to Pydantic model
    PydanticParser-->>Guard: Parsed dict
    Guard->>Validator: Validate field values
    Validator-->>Guard: FailResult(on_fail=REASK)
    Guard->>Guard: Generate reask prompt<br/>with failing field
    Guard->>LLM: Reask prompt (pruned schema)
    LLM-->>Guard: Corrected JSON
    Guard->>Validator: Re-validate
    Validator-->>Guard: PassResult
```

**Pydantic Field Reask Flow**

The reask mechanism creates a new prompt that:
1. Includes the original prompt context
2. Shows the failing field path (e.g., `$.details.website`)
3. Provides the error message from the validator
4. Requests only the failing field(s) in the response

Sources: [tests/integration_tests/test_guard.py:139-251](), [tests/integration_tests/test_pydantic.py:15-101]()

### Full Schema Reask

The `full_schema_reask` parameter determines whether reask prompts include the entire schema or just failing fields:

```python
# Full schema reask - LLM must regenerate entire object
result = guard(
    model="gpt-3.5-turbo",
    num_reasks=2,
    full_schema_reask=True
)

# Field-level reask - LLM only regenerates failing fields
result = guard(
    model="gpt-3.5-turbo",
    num_reasks=2,
    full_schema_reask=False
)
```

Full schema reask is useful when:
- Fields have complex interdependencies
- Model-level validation requires complete context
- Field pruning might lose important information

Sources: [tests/integration_tests/test_guard.py:124-184](), [tests/integration_tests/test_pydantic.py:103-183]()

## Validator Execution Order

### Validation Sequence

```mermaid
graph TB
    LLMOutput["LLM Raw Output"]
    Parse["Parse JSON"]
    TypeCheck["Type Checking<br/>(Pydantic types)"]
    GuardrailsVal["Guardrails Validators<br/>(from json_schema_extra)"]
    PydanticField["Pydantic @field_validator"]
    PydanticModel["Pydantic @model_validator"]
    Success["Validated Output"]
    Reask{"Reask?"}
    
    LLMOutput --> Parse
    Parse --> TypeCheck
    TypeCheck --> GuardrailsVal
    GuardrailsVal --> Reask
    Reask -->|on_fail=REASK| LLMOutput
    Reask -->|Pass/Fix/Filter/Noop| PydanticField
    PydanticField --> PydanticModel
    PydanticModel --> Success
```

**Complete Validation Order with Pydantic**

1. **Parsing**: JSON string parsed to dict
2. **Type Checking**: Pydantic enforces field types
3. **Guardrails Validators**: Execute validators from `json_schema_extra`
4. **Reask Decision**: If validators fail with `REASK`, loop back
5. **Pydantic Field Validators**: `@field_validator` decorators execute
6. **Pydantic Model Validators**: `@model_validator` decorators execute
7. **Final Output**: Validated Pydantic model instance

Note: Pydantic validators (steps 5-6) **cannot trigger reask**. They raise `ValidationError` which fails the guard call.

Sources: [tests/integration_tests/test_python_rail.py:98-184]()

## Comparison: Pydantic vs RAIL

| Feature | Pydantic | RAIL |
|---------|----------|------|
| **Schema Definition** | Python classes with type hints | XML-like specification |
| **Validator Attachment** | `Field(json_schema_extra={"validators": [...]})` | `validators="name"` attribute on elements |
| **Type System** | Python typing + Pydantic types | SimpleTypes + RailTypes |
| **Native Validation** | `@field_validator`, `@model_validator` | Not available |
| **IDE Support** | Full autocomplete and type checking | Limited (XML/string) |
| **Learning Curve** | Requires Pydantic knowledge | Custom syntax to learn |
| **Prompt Definition** | Separate `messages` parameter | Inline `<prompt>` element |
| **Reusability** | Standard Python imports | Rail string or file |
| **Complex Types** | Union, Literal, discriminators | Limited union support |

Both approaches convert to the same internal `ProcessedSchema` representation and support identical validation features.

Sources: [tests/integration_tests/test_guard.py:106-113](), [tests/integration_tests/test_guard.py:121-136]()

## Common Patterns and Examples

### Entity Extraction with Nested Models

```python
from typing import List
from pydantic import BaseModel

class Fee(BaseModel):
    index: int
    name: str
    explanation: str
    value: float

class InterestRate(BaseModel):
    index: int
    name: str
    explanation: str
    value: float

class CardAgreement(BaseModel):
    fees: List[Fee]
    interest_rates: List[InterestRate]

guard = gd.Guard.for_pydantic(
    output_class=CardAgreement,
    messages=[{
        "role": "user",
        "content": "Extract fees and rates from ${document}"
    }]
)
```

Sources: [tests/integration_tests/test_guard.py:139-251]()

### String Outputs with Validators

For string-only outputs, use `Guard.from_string()` with validators:

```python
from guardrails.validators import TwoWords

guard = gd.Guard.from_string(
    validators=[TwoWords(on_fail=OnFailAction.REASK)],
    string_description="A pizza name",
    messages=[
        {"role": "system", "content": "Generate pizza names."},
        {"role": "user", "content": "Name for ${ingredients}"}
    ]
)
```

Sources: [tests/integration_tests/test_python_rail.py:187-232]()

### Enum Types

Pydantic enums are validated automatically:

```python
import enum
from pydantic import BaseModel

class TaskStatus(enum.Enum):
    not_started = "not started"
    on_hold = "on hold"
    in_progress = "in progress"

class Task(BaseModel):
    status: TaskStatus

guard = gd.Guard.for_pydantic(Task)
```

Invalid enum values trigger schema validation errors with helpful messages indicating valid choices.

Sources: [tests/integration_tests/test_guard.py:980-1028]()

## Summary

The Pydantic integration provides a Pythonic, type-safe way to define output schemas in Guardrails. It leverages Pydantic's robust type system while maintaining full access to Guardrails' validation and re-asking capabilities. The conversion pipeline ensures that Pydantic models are transparently transformed into the internal schema representation used throughout the validation engine.

Key classes and functions:
- `Guard.for_pydantic(output_class, messages=None)` - [guards initialization]
- `AsyncGuard.for_pydantic(output_class, messages=None)` - [async initialization]
- `convert_pydantic_model_to_openai_fn(model)` - [guardrails/utils/pydantic_utils.py:16-61]()
- `Field(..., json_schema_extra={"validators": [...]})` - [validator attachment pattern]

Sources: [tests/integration_tests/test_guard.py:106-522](), [tests/integration_tests/test_python_rail.py:1-256](), [guardrails/utils/pydantic_utils.py:1-62]()

---

# Page: JSON Schema and OpenAI Function Calling

# JSON Schema and OpenAI Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/utils/naming_utils.py](guardrails/utils/naming_utils.py)
- [guardrails/utils/openai_utils/base.py](guardrails/utils/openai_utils/base.py)
- [guardrails/utils/openai_utils/v1.py](guardrails/utils/openai_utils/v1.py)
- [guardrails/utils/prompt_utils.py](guardrails/utils/prompt_utils.py)
- [guardrails/utils/structured_data_utils.py](guardrails/utils/structured_data_utils.py)
- [guardrails/utils/validator_utils.py](guardrails/utils/validator_utils.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/utils/pydantic_utils/v2.py](tests/unit_tests/utils/pydantic_utils/v2.py)
- [tests/unit_tests/utils/test_structured_data_utils.py](tests/unit_tests/utils/test_structured_data_utils.py)

</details>



## Purpose and Scope

This document explains how Guardrails converts output schemas into JSON Schema format and integrates with OpenAI's function calling and structured output features. It covers the schema-to-tool conversion pipeline, response extraction mechanisms, and the relationship between Guardrails' `ProcessedSchema` and OpenAI's API formats.

For information about how schemas are initially created from RAIL specs or Pydantic models, see [Schema Overview and Type Registry](#3.1), [RAIL Specifications](#3.2), and [Pydantic Integration](#3.3).

## JSON Schema Generation

Guardrails maintains a unified schema representation through the `ProcessedSchema` class, which contains a `json_schema` attribute that stores the standard JSON Schema representation of the expected output structure. This schema is generated regardless of the input format (RAIL, Pydantic, or string description) and serves as the foundation for OpenAI integration.

```mermaid
graph LR
    subgraph "Input Formats"
        RAIL["RAIL Spec"]
        Pydantic["Pydantic Model"]
        String["String Description"]
    end
    
    subgraph "Schema Processing"
        ProcessedSchema["ProcessedSchema<br/>json_schema: Dict"]
    end
    
    subgraph "OpenAI Formats"
        FunctionTool["Function Calling Tool<br/>type: function"]
        StructuredOutput["Structured Output<br/>type: json_schema"]
    end
    
    RAIL --> ProcessedSchema
    Pydantic --> ProcessedSchema
    String --> ProcessedSchema
    
    ProcessedSchema --> FunctionTool
    ProcessedSchema --> StructuredOutput
```

**Sources:** [guardrails/classes/schema/processed_schema.py](), [guardrails/utils/structured_data_utils.py:1-76]()

## OpenAI Function Calling Tool Format

Guardrails converts schemas into OpenAI's function calling tool format, which allows the LLM to return structured data as function arguments. The conversion is handled by the `schema_to_tool` and `json_function_calling_tool` functions.

### Tool Structure

The function calling tool format wraps the JSON schema in a specific structure:

| Field | Value | Purpose |
|-------|-------|---------|
| `type` | `"function"` | Indicates this is a function tool |
| `function.name` | `"gd_response_tool"` | Fixed name for the Guardrails response function |
| `function.description` | Standard text | Instructs the LLM to call this tool last |
| `function.parameters` | JSON Schema | The actual output schema |
| `function.required` | List of required fields | Derived from schema's required fields |

**Implementation:**

[guardrails/utils/structured_data_utils.py:8-19]() implements the tool structure:

```python
def schema_to_tool(schema) -> dict:
    tool = {
        "type": "function",
        "function": {
            "name": "gd_response_tool",
            "description": "A tool for generating responses to guardrails."
            " It must be called last in every response.",
            "parameters": schema,
            "required": schema["required"] or [],
        },
    }
    return tool
```

### Schema Modifications for OpenAI Compatibility

Before converting to tool format, Guardrails applies several modifications to ensure OpenAI API compatibility:

[guardrails/utils/structured_data_utils.py:22-51]() applies these transformations:

- Sets `additionalProperties: false` on all object types
- Marks all properties as required (populates `required` arrays)
- Removes `maximum`, `minimum`, and `default` fields (not supported by the API)
- Processes nested structures iteratively

**Sources:** [guardrails/utils/structured_data_utils.py:8-61](), [tests/unit_tests/utils/test_structured_data_utils.py:124-147]()

## Structured Output Format

OpenAI's structured output feature (distinct from function calling) uses a different format. Guardrails supports this via `output_format_json_schema`:

[guardrails/utils/structured_data_utils.py:63-76]() generates the structured output format:

```python
def output_format_json_schema(schema: ModelOrListOfModels) -> dict:
    parsed_schema = schema.model_json_schema()
    set_additional_properties_false_iteratively(parsed_schema)
    
    return {
        "type": "json_schema",
        "json_schema": {
            "name": parsed_schema["title"],
            "schema": parsed_schema,
            "strict": True,
        },
    }
```

This format enables OpenAI's strict schema adherence mode, ensuring outputs match the schema exactly.

**Sources:** [guardrails/utils/structured_data_utils.py:63-76](), [tests/unit_tests/utils/test_structured_data_utils.py:150-233]()

## Pydantic to OpenAI Function Conversion

For Pydantic models, Guardrails provides direct conversion to OpenAI function format through `convert_pydantic_model_to_openai_fn`:

```mermaid
graph TB
    subgraph "Pydantic Model"
        Model["BaseModel class<br/>with Fields"]
    end
    
    subgraph "Conversion Process"
        Schema["model_json_schema()"]
        Transform["Schema transformation"]
    end
    
    subgraph "OpenAI Function"
        FnParams["function parameters:<br/>name, parameters"]
    end
    
    Model --> Schema
    Schema --> Transform
    Transform --> FnParams
```

The conversion extracts the model's JSON schema and wraps it in the OpenAI function parameters structure with the model's title as the function name.

**Sources:** [guardrails/utils/pydantic_utils.py](), [tests/unit_tests/utils/pydantic_utils/v2.py:35-70]()

## Response Extraction from Function Calls

When OpenAI returns a function call, Guardrails extracts the structured output from the response. The extraction logic handles multiple response formats:

```mermaid
graph TD
    Response["OpenAI Response"]
    
    HasContent{"Has message.content?"}
    HasFunctionCall{"Has function_call?"}
    HasToolCalls{"Has tool_calls?"}
    
    ContentOutput["Return message.content"]
    FunctionOutput["Return function_call.arguments"]
    ToolOutput["Return tool_calls[-1].function.arguments"]
    Error["Raise ValueError"]
    
    Response --> HasContent
    HasContent -->|Yes| ContentOutput
    HasContent -->|No| HasFunctionCall
    HasFunctionCall -->|Yes| FunctionOutput
    HasFunctionCall -->|No| HasToolCalls
    HasToolCalls -->|Yes| ToolOutput
    HasToolCalls -->|No| Error
```

[guardrails/utils/openai_utils/v1.py:231-244]() implements this extraction logic:

```python
if openai_response.choices[0].message.content is not None:
    output = openai_response.choices[0].message.content
else:
    try:
        output = openai_response.choices[0].message.function_call.arguments
    except AttributeError:
        try:
            choice = openai_response.choices[0]
            output = choice.message.tool_calls[-1].function.arguments
        except AttributeError as ae_tools:
            raise ValueError(
                "No message content or function call arguments returned from OpenAI"
            ) from ae_tools
```

This cascading approach ensures compatibility with both legacy function calling and newer tool calling APIs.

**Sources:** [guardrails/utils/openai_utils/v1.py:203-255](), [guardrails/utils/openai_utils/v1.py:350-421]()

## Integration with Guard Execution

The schema-to-tool conversion integrates seamlessly with Guard execution flow:

### Tool Parameter Injection

[guardrails/utils/openai_utils/v1.py:179-191]() shows how tools are passed to OpenAI:

```python
function_calling_tools = [
    tool.get("function")
    for tool in kwargs.get("tools", [])
    if isinstance(tool, Dict) and tool.get("type") == "function"
]
trace_llm_call(
    input_messages=messages,
    model_name=model,
    invocation_parameters={**kwargs, "model": model, "messages": messages},
    function_call=kwargs.get(
        "function_call", safe_get(function_calling_tools, 0)
    ),
)
```

The `tools` parameter is extracted from kwargs and passed directly to the OpenAI API call.

### Complete Pipeline Example

```mermaid
sequenceDiagram
    participant Guard
    participant Schema["ProcessedSchema"]
    participant Converter["schema_to_tool()"]
    participant OpenAI["OpenAI API"]
    participant Extractor["Response Extraction"]
    
    Guard->>Schema: Get json_schema
    Schema-->>Guard: JSON Schema dict
    Guard->>Converter: schema_to_tool(json_schema)
    Converter-->>Guard: Tool definition
    Guard->>OpenAI: create_chat_completion(tools=[tool])
    OpenAI-->>Guard: Response with function_call
    Guard->>Extractor: Extract output from response
    Extractor-->>Guard: Function arguments (JSON string)
    Guard->>Guard: Parse and validate output
```

**Sources:** [guardrails/utils/openai_utils/v1.py:167-201](), [guardrails/utils/structured_data_utils.py:54-60]()

## Usage Patterns

### Pattern 1: Pydantic Model with Function Calling

[tests/integration_tests/test_guard.py:980-1028]() demonstrates basic Pydantic function calling:

```python
class TaskStatus(enum.Enum):
    not_started = "not started"
    on_hold = "on hold"
    in_progress = "in progress"

class Task(BaseModel):
    status: TaskStatus

guard = gd.Guard.for_pydantic(Task)
result = guard(
    custom_llm,
    messages=[{"role": "user", "content": "What is the status of this task?"}],
)
```

The Guard automatically converts the Pydantic model to JSON Schema and function calling tools.

### Pattern 2: Complex Nested Structures

[tests/unit_tests/utils/test_structured_data_utils.py:13-29]() shows handling of nested models:

```python
class Delivery(BaseModel):
    customer: str = Field(description="customer name")
    pickup_time: str = Field(description="date and time of pickup")
    # ... more fields

class Schedule(BaseModel):
    deliveries: List[Delivery] = Field(description="deliveries for messenger")

schema = pydantic_model_to_schema(Schedule)
tool = schema_to_tool(schema.json_schema)
```

The conversion handles nested definitions using JSON Schema's `$defs` mechanism.

### Pattern 3: Container Types

[tests/integration_tests/test_pydantic.py:185-228]() demonstrates handling of dictionaries and lists:

```python
class ContainerModel(BaseModel):
    annotated_dict: Dict[str, str] = {}
    annotated_dict_in_list: List[Dict[str, str]] = []
    annotated_list: List[str] = []
    annotated_list_in_dict: Dict[str, List[str]] = {}

guard = gd.Guard.for_pydantic(ContainerModel)
out = guard.parse(output_str)
```

These generic container types are properly serialized to JSON Schema with appropriate type constraints.

**Sources:** [tests/integration_tests/test_guard.py:980-1028](), [tests/unit_tests/utils/test_structured_data_utils.py:37-122](), [tests/integration_tests/test_pydantic.py:185-228]()

## Key Implementation Files

| File | Purpose |
|------|---------|
| [guardrails/utils/structured_data_utils.py:8-76]() | Core schema-to-tool conversion functions |
| [guardrails/utils/pydantic_utils.py]() | Pydantic-specific conversion utilities |
| [guardrails/utils/openai_utils/v1.py:167-255]() | OpenAI client integration and response extraction |
| [guardrails/classes/schema/processed_schema.py]() | Unified schema representation |

**Sources:** [guardrails/utils/structured_data_utils.py:1-76](), [guardrails/utils/pydantic_utils.py](), [guardrails/utils/openai_utils/v1.py:1-422]()

---

# Page: Guardrails Hub Ecosystem

# Guardrails Hub Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [guardrails/cli/hub/__init__.py](guardrails/cli/hub/__init__.py)
- [guardrails/cli/hub/create_validator.py](guardrails/cli/hub/create_validator.py)
- [guardrails/cli/hub/install.py](guardrails/cli/hub/install.py)
- [guardrails/cli/hub/list.py](guardrails/cli/hub/list.py)
- [guardrails/cli/hub/submit.py](guardrails/cli/hub/submit.py)
- [guardrails/cli/hub/uninstall.py](guardrails/cli/hub/uninstall.py)
- [guardrails/cli/hub/utils.py](guardrails/cli/hub/utils.py)
- [guardrails/cli/validate.py](guardrails/cli/validate.py)
- [guardrails/hub/__init__.py](guardrails/hub/__init__.py)
- [guardrails/hub/install.py](guardrails/hub/install.py)
- [guardrails/hub/validator_package_service.py](guardrails/hub/validator_package_service.py)
- [tests/unit_tests/classes/test_rc.py](tests/unit_tests/classes/test_rc.py)
- [tests/unit_tests/cli/hub/test_install.py](tests/unit_tests/cli/hub/test_install.py)
- [tests/unit_tests/cli/hub/test_submit.py](tests/unit_tests/cli/hub/test_submit.py)
- [tests/unit_tests/cli/hub/test_uninstall.py](tests/unit_tests/cli/hub/test_uninstall.py)
- [tests/unit_tests/cli/server/test_hub_client.py](tests/unit_tests/cli/server/test_hub_client.py)
- [tests/unit_tests/hub/test_hub_install.py](tests/unit_tests/hub/test_hub_install.py)
- [tests/unit_tests/hub/test_validator_package_service.py](tests/unit_tests/hub/test_validator_package_service.py)

</details>



The Guardrails Hub Ecosystem is a centralized system for sharing, discovering, and managing validators across the Guardrails community. It provides a package management system similar to PyPI, allowing developers to publish custom validators and users to easily install and use them in their validation workflows.

This document covers the Hub's architecture, package management system, CLI interface, and integration with the core Guardrails framework. For information about creating custom validators, see [Creating Custom Validators](#3.2). For details about the validator registry and types system, see [Validator Registry and Types](#3.3).

## Hub Architecture Overview

The Hub ecosystem consists of several interconnected components that work together to provide a seamless validator sharing experience:

```mermaid
graph TB
    subgraph "Remote Hub Service"
        HubAPI["Hub REST API"]
        ValidatorRegistry["Validator Registry"]
        PyPIServer["PyPI Server<br/>pypi.guardrailsai.com"]
        HubAPI --> ValidatorRegistry
        HubAPI --> PyPIServer
    end
    
    subgraph "Local CLI Interface"
        HubCLI["hub_command"]
        InstallCLI["install_cli"]
        UninstallCLI["uninstall"]
        HubCLI --> InstallCLI
        HubCLI --> UninstallCLI
    end
    
    subgraph "Package Management"
        ValidatorPackageService["ValidatorPackageService"]
        InstallModule["install.py"]
        PipUtils["pip_process"]
        ValidatorPackageService --> InstallModule
        InstallModule --> PipUtils
    end
    
    subgraph "Local Environment"
        SitePackages["site-packages"]
        HubInit["guardrails/hub/__init__.py"]
        ValidatorImports["Imported Validators"]
        SitePackages --> HubInit
        HubInit --> ValidatorImports
    end
    
    InstallCLI --> InstallModule
    UninstallCLI --> ValidatorPackageService
    ValidatorPackageService --> HubAPI
    PipUtils --> PyPIServer
    InstallModule --> SitePackages
```

**Hub Service Components:**
- **Hub REST API**: Central service for validator metadata and discovery
- **Validator Registry**: Stores validator manifests and metadata
- **PyPI Server**: Hosts packaged validators as pip-installable packages

**Local Components:**
- **CLI Interface**: User-facing commands for hub operations
- **Package Management**: Core logic for installing/uninstalling validators
- **Local Environment**: Integration with Python import system

Sources: [guardrails/cli/hub/install.py:1-73](), [guardrails/hub/validator_package_service.py:1-307](), [guardrails/hub/install.py:1-222]()

## Package Installation System

The Hub uses a sophisticated installation system that combines pip package management with custom post-installation steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI["install_cli"]
    participant Install["install()"]
    participant VPS["ValidatorPackageService"]
    participant HubAPI["Hub REST API"]
    participant PipServer["PyPI Server"]
    participant LocalEnv["Local Environment"]
    
    User->>CLI: "guardrails hub install hub://org/validator"
    CLI->>Install: "install(package_uri)"
    Install->>VPS: "get_validator_id(package_uri)"
    VPS-->>Install: "validator_id, version"
    
    Install->>VPS: "get_manifest_and_site_packages()"
    VPS->>HubAPI: "get_validator_manifest()"
    HubAPI-->>VPS: "manifest"
    VPS-->>Install: "manifest, site_packages"
    
    Install->>VPS: "install_hub_module()"
    VPS->>PipServer: "pip install validator-package"
    PipServer-->>VPS: "package installed"
    
    Install->>VPS: "run_post_install()"
    VPS->>LocalEnv: "execute post_install.py"
    
    Install->>VPS: "add_to_hub_inits()"
    VPS->>LocalEnv: "update guardrails/hub/__init__.py"
    
    Install-->>CLI: "ValidatorModuleType"
    CLI-->>User: "Installation complete"
```

**Installation Flow:**
1. **URI Parsing**: Extract validator ID and version from `hub://` URI
2. **Manifest Retrieval**: Fetch validator metadata from Hub API
3. **Package Installation**: Use pip to install from private PyPI server
4. **Post-Installation**: Run custom setup scripts if defined
5. **Import Registration**: Add imports to hub `__init__.py` for easy access

Sources: [guardrails/hub/install.py:37-186](), [guardrails/hub/validator_package_service.py:243-307](), [guardrails/cli/hub/install.py:18-72]()

## CLI Interface

The Hub CLI provides a comprehensive interface for managing validators:

```mermaid
graph TB
    subgraph "Hub CLI Commands"
        MainHub["hub_command<br/>(typer.Typer)"]
        Install["install_cli"]
        Uninstall["uninstall"]
        Submit["submit"]
        CreateValidator["create-validator"]
    end
    
    subgraph "Installation Options"
        LocalModels["--install-local-models"]
        Quiet["--quiet"]
        Upgrade["--upgrade"]
    end
    
    subgraph "Core Functions"
        InstallMultiple["install_multiple()"]
        InstallSingle["install()"]
        ValidatorService["ValidatorPackageService"]
    end
    
    MainHub --> Install
    MainHub --> Uninstall
    MainHub --> Submit
    MainHub --> CreateValidator
    
    Install --> LocalModels
    Install --> Quiet
    Install --> Upgrade
    Install --> InstallMultiple
    InstallMultiple --> InstallSingle
    InstallSingle --> ValidatorService
```

**Key CLI Commands:**

| Command | Purpose | Key Options |
|---------|---------|------------|
| `guardrails hub install` | Install validators from Hub | `--install-local-models`, `--quiet`, `--upgrade` |
| `guardrails hub uninstall` | Remove installed validators | None |
| `guardrails hub submit` | Publish validators to Hub | Authentication required |
| `guardrails hub create-validator` | Scaffold new validator | Template generation |

**Installation Options:**
- `--install-local-models`: Controls whether to download model files for local inference
- `--quiet`: Suppresses verbose output during installation
- `--upgrade`: Updates to latest version of validator

Sources: [guardrails/cli/hub/install.py:18-72](), [guardrails/cli/hub/uninstall.py:56-94](), [tests/unit_tests/cli/hub/test_install.py:8-280]()

## Package Management Implementation

The `ValidatorPackageService` class handles the core package management operations:

```mermaid
classDiagram
    class ValidatorPackageService {
        +get_manifest_and_site_packages(module_name) tuple
        +get_site_packages_location() str
        +reload_module(module_path) ModuleType
        +get_validator_from_manifest(manifest) ModuleType
        +add_to_hub_inits(manifest, site_packages)
        +get_validator_id(validator_uri) tuple
        +run_post_install(manifest, site_packages)
        +get_normalized_package_name(validator_id) str
        +get_import_path_from_validator_id(validator_id) str
        +install_hub_module(validator_id, version, quiet, upgrade)
    }
    
    class Manifest {
        +id str
        +name str
        +exports List[str]
        +post_install str
        +tags dict
    }
    
    class ValidatorModuleType {
        +__validator_exports__ List[str]
    }
    
    ValidatorPackageService --> Manifest : uses
    ValidatorPackageService --> ValidatorModuleType : returns
```

**Core Methods:**

- **`get_validator_id()`**: Parses `hub://org/validator>=1.0` URIs into ID and version
- **`install_hub_module()`**: Handles pip installation with Hub PyPI server authentication
- **`add_to_hub_inits()`**: Modifies `guardrails/hub/__init__.py` to enable imports
- **`run_post_install()`**: Executes validator-specific setup scripts
- **`get_normalized_package_name()`**: Converts validator IDs to PEP 503 package names

**Package Naming Convention:**
```
hub://org/validator -> org-grhub-validator (PEP 503 normalized)
```

Sources: [guardrails/hub/validator_package_service.py:49-307](), [guardrails_hub_types:Manifest](), [tests/unit_tests/hub/test_validator_package_service.py:17-578]()

## Pip Integration and Error Handling

The Hub system integrates deeply with pip for package management:

```mermaid
graph TB
    subgraph "Pip Integration Layer"
        PipProcess["pip_process()"]
        PipProcessCustom["pip_process_with_custom_exception()"]
        PipProcessError["PipProcessError"]
    end
    
    subgraph "Hub Package Server"
        HubPyPI["pypi.guardrailsai.com"]
        PublicPyPI["pypi.org"]
        TokenAuth["--index-url with token"]
    end
    
    subgraph "Installation Strategy"
        TryValidators["Try package[validators]"]
        FallbackBase["Fallback to base package"]
        ErrorHandling["PipProcessError handling"]
    end
    
    PipProcessCustom --> TryValidators
    TryValidators --> HubPyPI
    TryValidators --> TokenAuth
    FallbackBase --> PublicPyPI
    PipProcessError --> ErrorHandling
```

**Installation Strategy:**
1. **Primary Attempt**: Install `package[validators]` extra with model dependencies
2. **Fallback**: Install base package without extras if first attempt fails
3. **Error Handling**: Capture detailed pip output for debugging

**Authentication:**
- Uses token-based authentication: `https://__token__:{token}@pypi.guardrailsai.com/simple`
- Falls back to public PyPI for standard dependencies

Sources: [guardrails/cli/hub/utils.py:52-166](), [guardrails/hub/validator_package_service.py:243-307]()

## Validator Import System

The Hub maintains a dynamic import system that allows validators to be imported directly from `guardrails.hub`:

```mermaid
graph LR
    subgraph "Installation Process"
        Install["install()"]
        AddImports["add_to_hub_inits()"]
        HubInit["guardrails/hub/__init__.py"]
    end
    
    subgraph "Import Resolution"
        UserImport["from guardrails.hub import Validator"]
        PythonImport["Python Import System"]
        ValidatorModule["validator_module"]
    end
    
    subgraph "Package Structure"
        SitePackages["site-packages/"]
        ValidatorPkg["org_grhub_validator/"]
        ValidatorClass["ValidatorClass"]
    end
    
    Install --> AddImports
    AddImports --> HubInit
    HubInit --> UserImport
    UserImport --> PythonImport
    PythonImport --> ValidatorPkg
    ValidatorPkg --> ValidatorClass
```

**Import Generation Process:**
1. Extract validator exports from manifest
2. Generate import statement: `from org_grhub_validator import ValidatorClass`
3. Append to `guardrails/hub/__init__.py`
4. Enable direct imports: `from guardrails.hub import ValidatorClass`

**Import Statement Format:**
```python
# Generated in guardrails/hub/__init__.py
from org_grhub_validator import ValidatorClass, HelperClass
```

Sources: [guardrails/hub/validator_package_service.py:107-131](), [tests/unit_tests/hub/test_validator_package_service.py:48-152]()

## Types Registry Integration

The Hub ecosystem integrates with Guardrails' type system through the types registry:

```mermaid
graph TB
    subgraph "Type System"
        TypesRegistry["types_registry"]
        SimpleTypes["SimpleTypes"]
        RailTypes["RailTypes"]
    end
    
    subgraph "Validator Integration"
        ValidatorUtils["validator_utils.py"]
        ParseRailValidator["parse_rail_validator()"]
        GetValidatorClass["get_validator_class()"]
    end
    
    subgraph "Hub Validators"
        HubValidator["hub:org/validator"]
        InstalledValidator["Local Validator Class"]
        ValidatorRegistry["Validator Registry"]
    end
    
    TypesRegistry --> SimpleTypes
    TypesRegistry --> RailTypes
    ValidatorUtils --> ParseRailValidator
    ParseRailValidator --> GetValidatorClass
    GetValidatorClass --> ValidatorRegistry
    HubValidator --> InstalledValidator
    InstalledValidator --> ValidatorRegistry
```

**Type Registration:**
- Hub validators are registered in the global validator registry upon installation
- Support for RAIL spec parsing: `validators="hub:org/validator: arg1 arg2"`
- Integration with Pydantic validation workflows

Sources: [guardrails/datatypes.py:1-11](), [guardrails/utils/validator_utils.py:47-182](), [tests/unit_tests/test_datatypes.py:10-44]()

---

# Page: Installing and Managing Hub Validators

# Installing and Managing Hub Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [guardrails/cli/hub/__init__.py](guardrails/cli/hub/__init__.py)
- [guardrails/cli/hub/create_validator.py](guardrails/cli/hub/create_validator.py)
- [guardrails/cli/hub/install.py](guardrails/cli/hub/install.py)
- [guardrails/cli/hub/list.py](guardrails/cli/hub/list.py)
- [guardrails/cli/hub/submit.py](guardrails/cli/hub/submit.py)
- [guardrails/cli/hub/uninstall.py](guardrails/cli/hub/uninstall.py)
- [guardrails/cli/hub/utils.py](guardrails/cli/hub/utils.py)
- [guardrails/cli/validate.py](guardrails/cli/validate.py)
- [guardrails/hub/__init__.py](guardrails/hub/__init__.py)
- [guardrails/hub/install.py](guardrails/hub/install.py)
- [guardrails/hub/validator_package_service.py](guardrails/hub/validator_package_service.py)
- [tests/unit_tests/classes/test_rc.py](tests/unit_tests/classes/test_rc.py)
- [tests/unit_tests/cli/hub/test_install.py](tests/unit_tests/cli/hub/test_install.py)
- [tests/unit_tests/cli/hub/test_submit.py](tests/unit_tests/cli/hub/test_submit.py)
- [tests/unit_tests/cli/hub/test_uninstall.py](tests/unit_tests/cli/hub/test_uninstall.py)
- [tests/unit_tests/cli/server/test_hub_client.py](tests/unit_tests/cli/server/test_hub_client.py)
- [tests/unit_tests/hub/test_hub_install.py](tests/unit_tests/hub/test_hub_install.py)
- [tests/unit_tests/hub/test_validator_package_service.py](tests/unit_tests/hub/test_validator_package_service.py)

</details>



## Overview

The Guardrails Hub provides a centralized repository of validators that can be installed and managed through CLI commands. This page covers the `hub install`, `hub uninstall`, and `hub list` commands, package URI formats, local vs remote inferencing options, and the complete validator lifecycle from installation to usage.

The Hub system allows users to:
- Install validators from the Guardrails Hub using `hub://` URIs
- Manage installed validators (list, uninstall)
- Control whether validators run locally or via remote inference endpoints
- Specify version constraints for validators

For creating custom validators, see page 4.2. For how validators are registered and imported, see page 4.3.

## Package URI Format

Validators are identified using Hub URIs with the format:

```
hub://namespace/validator_name[version_spec]
```

**Examples:**
- `hub://guardrails/regex_match` - Latest version
- `hub://guardrails/regex_match>=1.4` - Version constraint
- `hub://guardrails/toxic_language~=1.0.0` - Compatible release

### URI Parsing and Package Naming

**URI to Package Name Transformation:**

```mermaid
graph TB
    URI["hub://guardrails/regex_match>=1.4"]
    URI --> Parse["ValidatorPackageService.get_validator_id()"]
    Parse --> ValidatorId["validator_id: 'guardrails/regex_match'"]
    Parse --> Version["version: '>=1.4'"]
    ValidatorId --> Normalize["get_normalized_package_name()"]
    Normalize --> PEP503["PEP 503 canonicalization"]
    PEP503 --> PackageName["'guardrails-grhub-regex-match'"]
    PackageName --> ImportPath["get_import_path_from_validator_id()"]
    ImportPath --> ImportName["'guardrails_grhub_regex_match'"]
```

Sources: [guardrails/hub/validator_package_service.py:154-176](), [guardrails/hub/validator_package_service.py:227-240](), [guardrails/hub/validator_package_service.py:236-241]()

The URI parsing extracts the validator ID and optional version specifier, then converts them to PEP 503 compliant package names for pip installation. The package name format is `{namespace}-grhub-{validator_name}`, which gets normalized and converted to an underscore-separated import path.

## Installing Validators

### Basic Installation

**Command:**
```bash
guardrails hub install hub://namespace/validator_name
```

**Multiple Validators:**
```bash
guardrails hub install hub://guardrails/regex_match hub://guardrails/toxic_language
```

**With Version Constraints:**
```bash
guardrails hub install hub://guardrails/regex_match>=1.4
```

Sources: [guardrails/cli/hub/install.py:18-72]()

### Installation Options

| Option | Description | Default |
|--------|-------------|---------|
| `--install-local-models` | Install local models for validator | Prompted if endpoint available |
| `--no-install-local-models` | Skip local model installation | - |
| `--quiet, -q` | Reduce output verbosity | `False` |
| `--upgrade` | Upgrade to latest version | `False` |

Sources: [guardrails/cli/hub/install.py:25-38]()

### Installation Flow

**Installation Sequence Diagram:**

```mermaid
sequenceDiagram
    participant User
    participant install_cli["install_cli()"]
    participant install_multiple["install_multiple()"]
    participant install["install()"]
    participant VPS["ValidatorPackageService"]
    participant HubAPI["Hub API"]
    participant pip["pip_process_with_custom_exception()"]
    
    User->>install_cli: "guardrails hub install hub://ns/validator"
    install_cli->>install_multiple: "install_multiple(package_uris)"
    
    loop "For each package_uri"
        install_multiple->>install: "install(package_uri)"
        install->>VPS: "get_validator_id(package_uri)"
        VPS-->>install: "validator_id, version"
        
        install->>HubAPI: "get_validator_manifest(validator_id)"
        HubAPI-->>install: "Manifest"
        
        install->>VPS: "install_hub_module(validator_id, version)"
        VPS->>pip: "pip install {package}[validators]"
        pip-->>VPS: "Installation complete"
        
        alt "Local models needed"
            install->>VPS: "run_post_install(manifest)"
            VPS->>VPS: "Execute post_install.py script"
        end
        
        install->>VPS: "add_to_hub_inits(manifest)"
        VPS->>VPS: "Append import to hub/__init__.py"
        
        install-->>install_multiple: "ValidatorModuleType"
    end
    
    install_multiple-->>install_cli: "List[ValidatorModuleType]"
    install_cli-->>User: "Success message"
```

Sources: [guardrails/cli/hub/install.py:20-72](), [guardrails/hub/install.py:37-186](), [guardrails/hub/install.py:189-221](), [guardrails/hub/validator_package_service.py:243-307]()

### Installation Steps Breakdown

| Step | Function | Purpose |
|------|----------|---------|
| 1. Parse URI | `ValidatorPackageService.get_validator_id()` | Extract validator ID and version |
| 2. Fetch Manifest | `get_validator_manifest()` | Retrieve metadata from Hub |
| 3. Install Package | `ValidatorPackageService.install_hub_module()` | Install via pip from Hub PyPI |
| 4. Post-Install | `ValidatorPackageService.run_post_install()` | Execute setup scripts |
| 5. Register Import | `ValidatorPackageService.add_to_hub_inits()` | Add to `hub/__init__.py` |
| 6. Load Module | `ValidatorPackageService.get_validator_from_manifest()` | Import validator class |

Sources: [guardrails/hub/install.py:70-143]()

### Pip Installation Process

The system installs validators from a private PyPI index hosted by Guardrails:

```mermaid
graph TB
    InstallModule["install_hub_module()"]
    InstallModule --> Token["Get token from settings.rc.token"]
    InstallModule --> BuildFlags["Build pip flags"]
    BuildFlags --> IndexURL["--index-url=https://__token__:{token}@pypi.guardrailsai.com/simple"]
    BuildFlags --> ExtraIndex["--extra-index-url=https://pypi.org/simple"]
    BuildFlags --> Upgrade["--upgrade (if specified)"]
    BuildFlags --> Quiet["--quiet (if specified)"]
    
    BuildFlags --> TryValidators["Try: pip install {package}[validators]"]
    TryValidators --> |"Success"| Done["Installation complete"]
    TryValidators --> |"PipProcessError"| Fallback["Try: pip install {package}"]
    Fallback --> |"Success"| Done
    Fallback --> |"PipProcessError"| Error["Raise error"]
```

Sources: [guardrails/hub/validator_package_service.py:243-307]()

The system first attempts to install with the `[validators]` extras group, which may include additional dependencies. If that fails, it falls back to installing the base package without extras.

## Uninstalling Validators

### Basic Uninstallation

**Command:**
```bash
guardrails hub uninstall hub://namespace/validator_name
```

Sources: [guardrails/cli/hub/uninstall.py:56-94]()

### Uninstallation Flow

**Uninstallation Sequence Diagram:**

```mermaid
sequenceDiagram
    participant User
    participant uninstall["uninstall()"]
    participant HubAPI["Hub API"]
    participant VPS["ValidatorPackageService"]
    participant pip["pip_process()"]
    participant remove["remove_from_hub_inits()"]
    
    User->>uninstall: "guardrails hub uninstall hub://ns/validator"
    
    uninstall->>uninstall: "Validate URI starts with 'hub://'"
    
    uninstall->>HubAPI: "get_validator_manifest(module_name)"
    HubAPI-->>uninstall: "Manifest"
    
    uninstall->>VPS: "get_site_packages_location()"
    VPS-->>uninstall: "site_packages path"
    
    uninstall->>uninstall: "uninstall_hub_module(manifest)"
    uninstall->>VPS: "get_normalized_package_name(validator_id)"
    VPS-->>uninstall: "package_name"
    uninstall->>pip: "pip uninstall {package_name} -y"
    
    uninstall->>remove: "remove_from_hub_inits(manifest, site_packages)"
    remove->>remove: "Build import line from manifest.exports"
    remove->>remove: "remove_line() from hub/__init__.py"
    
    uninstall-->>User: "Successfully uninstalled"
```

Sources: [guardrails/cli/hub/uninstall.py:56-94](), [guardrails/cli/hub/uninstall.py:48-54](), [guardrails/cli/hub/uninstall.py:31-46]()

### Cleanup Operations

The uninstallation process performs two cleanup operations:

1. **Remove Package via pip:** Uses `pip uninstall` to remove the package from site-packages
2. **Remove Import Statement:** Removes the import line from `guardrails/hub/__init__.py`

Sources: [guardrails/cli/hub/uninstall.py:48-54](), [guardrails/cli/hub/uninstall.py:21-46]()

## Listing Installed Validators

### List Command

**Command:**
```bash
guardrails hub list
```

**Output Example:**
```
Installed Validators:
- RegexMatch
- ToxicLanguage
- ValidLength
```

Sources: [guardrails/cli/hub/list.py:9-32]()

### List Implementation

**List Detection Flow:**

```mermaid
graph TB
    ListCmd["list()"]
    ListCmd --> GetSitePackages["ValidatorPackageService.get_site_packages_location()"]
    GetSitePackages --> HubInitPath["site_packages + '/guardrails/hub/__init__.py'"]
    HubInitPath --> CheckExists{"File exists?"}
    CheckExists --> |"Yes"| ReadFile["Read file content"]
    CheckExists --> |"No"| NoValidators["'No validators installed'"]
    ReadFile --> FindImports["regex: from .* import (\\w+)"]
    FindImports --> ExtractNames["Extract validator names"]
    ExtractNames --> Display["Display list of validators"]
```

Sources: [guardrails/cli/hub/list.py:9-32]()

The `list` command reads the `guardrails/hub/__init__.py` file and extracts validator names from import statements using a regular expression pattern.

## Package Uninstallation Workflow

The uninstallation process reverses the installation by removing packages and cleaning up the Python environment.

### Uninstallation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant UninstallCLI["uninstall()"]
    participant ValidatorService["ValidatorPackageService"]
    participant HubClient["get_validator_manifest()"]
    participant PipUtils["pip_process()"]
    participant HubInit["remove_from_hub_inits()"]
    
    User->>UninstallCLI: "guardrails hub uninstall hub://ns/validator"
    UninstallCLI->>HubClient: "get_validator_manifest()"
    HubClient-->>UninstallCLI: "manifest"
    UninstallCLI->>ValidatorService: "get_site_packages_location()"
    ValidatorService-->>UninstallCLI: "site_packages"
    UninstallCLI->>UninstallCLI: "uninstall_hub_module()"
    UninstallCLI->>PipUtils: "pip uninstall package_name"
    UninstallCLI->>HubInit: "remove_from_hub_inits()"
    HubInit->>HubInit: "remove import line from __init__.py"
    UninstallCLI-->>User: "uninstallation complete"
```

Sources: [guardrails/cli/hub/uninstall.py:56-94](), [guardrails/cli/hub/uninstall.py:48-54](), [guardrails/cli/hub/uninstall.py:31-46]()

## Local vs Remote Inferencing

Many validators support both local execution and remote inference via Guardrails AI endpoints. The installation system provides control over whether to install local models.

### Local Models Installation Decision

**Decision Flow:**

```mermaid
flowchart TD
    Install["install() called"]
    Install --> RCExists{"~/.guardrailsrc exists?"}
    
    RCExists --> |"Yes"| LoadRC["RC.load()"]
    RCExists --> |"No"| CheckFlag{"install_local_models set?"}
    
    LoadRC --> CheckRemote{"use_remote_inferencing<br/>AND has_guardrails_endpoint?"}
    CheckRemote --> |"True"| SkipLocal["Skip local models<br/>(use_remote_endpoint=True)"]
    CheckRemote --> |"False"| CheckFlagFromRC{"install_local_models set?"}
    
    CheckFlagFromRC --> |"None"| DefaultTrue["Default to True"]
    CheckFlagFromRC --> |"True"| InstallLocal["Install local models"]
    CheckFlagFromRC --> |"False"| SkipLocal
    
    CheckFlag --> |"True"| InstallLocal
    CheckFlag --> |"False"| SkipLocal
    CheckFlag --> |"None AND has_endpoint"| Confirm["install_local_models_confirm()"]
    CheckFlag --> |"None AND no endpoint"| DefaultTrue
    
    Confirm --> |"User confirms"| InstallLocal
    Confirm --> |"User declines"| SkipLocal
    
    InstallLocal --> PostInstall["run_post_install()"]
    SkipLocal --> SkipPost["Skip post_install"]
    
    PostInstall --> AddImports["add_to_hub_inits()"]
    SkipPost --> AddImports
```

Sources: [guardrails/hub/install.py:102-138]()

### Installation Modes

| Scenario | Result |
|----------|--------|
| `.guardrailsrc` has `use_remote_inferencing=true` + validator has endpoint | Skip local models, use remote endpoint |
| `.guardrailsrc` has `use_remote_inferencing=false` | Install local models |
| `--install-local-models` flag passed | Install local models |
| `--no-install-local-models` flag passed | Skip local models |
| No config, validator has endpoint | Prompt user for confirmation |
| No config, validator has no endpoint | Install local models by default |

Sources: [guardrails/hub/install.py:108-138]()

### Post-Install Scripts

When local models are installed, the system executes the validator's `post_install` script if defined in the manifest:

**Post-Install Execution:**

```mermaid
graph TB
    RunPostInstall["run_post_install(manifest, site_packages)"]
    RunPostInstall --> CheckScript{"manifest.post_install<br/>defined?"}
    CheckScript --> |"No"| Skip["Return early"]
    CheckScript --> |"Yes"| BuildPath["Build script path"]
    BuildPath --> ScriptPath["site_packages + import_path + post_install"]
    ScriptPath --> CheckExists{"os.path.isfile()?"}
    CheckExists --> |"No"| Skip
    CheckExists --> |"Yes"| Execute["subprocess.check_output([sys.executable, script_path])"]
    Execute --> |"Success"| Done["Post-install complete"]
    Execute --> |"CalledProcessError"| Error["FailedPackageInstallationPostInstall"]
```

Sources: [guardrails/hub/validator_package_service.py:179-225]()

Post-install scripts typically download ML models, set up configuration files, or perform other initialization tasks required for local execution.

## Local Models vs Remote Inference

The installation system provides flexibility between local and remote execution of validators:

### Decision Logic

```mermaid
flowchart TD
    Install["install()"] --> RCExists{"RC file exists?"}
    RCExists -->|Yes| CheckRemote["RC.use_remote_inferencing"]
    RCExists -->|No| CheckFlag{"install_local_models flag set?"}
    
    CheckRemote --> |True + has_endpoint| SkipLocal["Skip local models"]
    CheckRemote --> |False| InstallLocal["Install local models"]
    
    CheckFlag --> |True| InstallLocal
    CheckFlag --> |False| SkipLocal
    CheckFlag --> |None + has_endpoint| Confirm["install_local_models_confirm()"]
    
    Confirm --> |True| InstallLocal
    Confirm --> |False| SkipLocal
    
    InstallLocal --> PostInstall["run_post_install()"]
    SkipLocal --> AddImports["add_to_hub_inits()"]
    PostInstall --> AddImports
```

Sources: [guardrails/hub/install.py:102-138](), [guardrails/hub/validator_package_service.py:179-225]()

## Validator Lifecycle

### Complete Lifecycle from Installation to Usage

**Validator Lifecycle Flow:**

```mermaid
graph TB
    subgraph "Installation Phase"
        CLI["guardrails hub install hub://ns/validator"]
        CLI --> FetchManifest["Fetch manifest from Hub API"]
        FetchManifest --> PipInstall["pip install from Hub PyPI"]
        PipInstall --> PostInstall["Execute post_install.py (if needed)"]
        PostInstall --> AddImport["Add import to hub/__init__.py"]
    end
    
    subgraph "Storage"
        SitePackages["site-packages/namespace_grhub_validator/"]
        HubInit["guardrails/hub/__init__.py"]
        AddImport --> SitePackages
        AddImport --> HubInit
    end
    
    subgraph "Usage Phase"
        UserImport["from guardrails.hub import ValidatorName"]
        UserImport --> HubInit
        HubInit --> LoadModule["Import from site-packages"]
        LoadModule --> ValidatorClass["Validator class instance"]
        ValidatorClass --> GuardUse["guard.use(ValidatorName(...))"]
    end
    
    subgraph "Cleanup Phase"
        Uninstall["guardrails hub uninstall hub://ns/validator"]
        Uninstall --> PipRemove["pip uninstall package"]
        Uninstall --> RemoveImport["Remove from hub/__init__.py"]
        PipRemove --> CleanSite["Remove from site-packages"]
        RemoveImport --> CleanInit["Clean hub/__init__.py"]
    end
```

Sources: [guardrails/hub/install.py:37-186](), [guardrails/hub/validator_package_service.py:107-131](), [guardrails/cli/hub/uninstall.py:56-94]()

### Package Integration Details

**Hub Init Integration:**

When a validator is installed, the system adds an import line to `guardrails/hub/__init__.py`:

```python
from namespace_grhub_validator import ValidatorClass, HelperClass
```

**Add to Hub Inits Flow:**

```mermaid
graph TB
    AddToHubInits["add_to_hub_inits(manifest, site_packages)"]
    AddToHubInits --> GetExports["Get manifest.exports (sorted reverse)"]
    GetExports --> BuildImport["Build import line:<br/>'from {import_path} import {exports}'"]
    BuildImport --> OpenFile["Open hub/__init__.py in 'a+' mode"]
    OpenFile --> SeekStart["Seek to start and read content"]
    SeekStart --> CheckExists{"Import line<br/>already in file?"}
    CheckExists --> |"Yes"| Close["Close file (no changes)"]
    CheckExists --> |"No"| SeekEnd["Seek to end"]
    SeekEnd --> AddNewline{"File has content?"}
    AddNewline --> |"Yes"| WriteNewline["Write '\\n'"]
    AddNewline --> |"No"| WriteImport["Write import line"]
    WriteNewline --> WriteImport
    WriteImport --> Close
```

Sources: [guardrails/hub/validator_package_service.py:107-131]()

### Module Loading Mechanism

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `reload_module()` | Import or reload module from path | Checks `sys.modules`, uses `importlib.reload()` or `importlib.import_module()` |
| `get_validator_from_manifest()` | Get module from manifest | Extracts import path from validator ID, calls `reload_module()` |
| `get_import_path_from_validator_id()` | Convert validator ID to import path | Normalizes package name, replaces `-` with `_` |

Sources: [guardrails/hub/validator_package_service.py:64-82](), [guardrails/hub/validator_package_service.py:84-104](), [guardrails/hub/validator_package_service.py:236-241]()

## Advanced Installation Options

### Upgrade Flag

The `--upgrade` flag upgrades an installed validator to the latest version:

```bash
guardrails hub install --upgrade hub://guardrails/regex_match
```

This passes the `--upgrade` flag to pip, which upgrades the package and its dependencies.

Sources: [guardrails/cli/hub/install.py:36-38](), [guardrails/hub/validator_package_service.py:262-263]()

### Quiet Mode

The `--quiet` flag reduces output verbosity:

```bash
guardrails hub install --quiet hub://guardrails/regex_match
```

This suppresses most installation output, useful for scripting.

Sources: [guardrails/cli/hub/install.py:30-35]()

### Multiple Validators

Install multiple validators in a single command:

```bash
guardrails hub install hub://guardrails/validator1 hub://guardrails/validator2
```

The `install_multiple()` function iterates through each URI and calls `install()` for each one.

Sources: [guardrails/hub/install.py:189-221]()

### Programmatic Installation

Validators can also be installed programmatically:

```python
from guardrails.hub.install import install

# Install and get module
module = install("hub://guardrails/regex_match")
RegexMatch = module.RegexMatch

# Or install and import separately
install("hub://guardrails/toxic_language")
from guardrails.hub import ToxicLanguage
```

Sources: [guardrails/hub/install.py:37-63]()

### Pip Process Utilities

The system uses two pip wrapper functions:

| Function | Error Handling | Use Case |
|----------|----------------|----------|
| `pip_process()` | Logs error and exits | Standard CLI operations |
| `pip_process_with_custom_exception()` | Raises `PipProcessError` | Installation with fallback logic |

Sources: [guardrails/cli/hub/utils.py:104-166](), [guardrails/cli/hub/utils.py:52-102]()

The `pip_process_with_custom_exception()` function is used during installation to allow fallback from `package[validators]` to `package` if the extras group doesn't exist.

## CLI Commands Reference

### Install Command

```bash
guardrails hub install [OPTIONS] PACKAGE_URIS...
```

**Options:**
- `--install-local-models/--no-install-local-models`: Control local model installation
- `--quiet, -q`: Reduce output verbosity
- `--upgrade`: Upgrade to latest version

**Implementation:** [guardrails/cli/hub/install.py:18-72]()

### Uninstall Command

```bash
guardrails hub uninstall PACKAGE_URI
```

**Implementation:** [guardrails/cli/hub/uninstall.py:56-94]()

### Pip Process Utilities

The system uses specialized pip utilities for package operations:

| Function | Purpose | Error Handling |
|----------|---------|----------------|
| `pip_process()` | Standard pip operations | Logs errors and exits |
| `pip_process_with_custom_exception()` | Pip with custom exceptions | Raises `PipProcessError` |

Sources: [guardrails/cli/hub/utils.py:104-166](), [guardrails/cli/hub/utils.py:52-102]()

The Hub package management system provides a comprehensive solution for extending Guardrails functionality through third-party validators, with robust error handling, authentication, and environment integration.

---

# Page: Creating and Publishing Custom Validators

# Creating Custom Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [guardrails/cli/create.py](guardrails/cli/create.py)
- [guardrails/cli/hub/__init__.py](guardrails/cli/hub/__init__.py)
- [guardrails/cli/hub/create_validator.py](guardrails/cli/hub/create_validator.py)
- [guardrails/cli/hub/install.py](guardrails/cli/hub/install.py)
- [guardrails/cli/hub/list.py](guardrails/cli/hub/list.py)
- [guardrails/cli/hub/submit.py](guardrails/cli/hub/submit.py)
- [guardrails/cli/hub/template.py](guardrails/cli/hub/template.py)
- [guardrails/cli/hub/template_config.py.template](guardrails/cli/hub/template_config.py.template)
- [guardrails/cli/hub/uninstall.py](guardrails/cli/hub/uninstall.py)
- [guardrails/cli/hub/utils.py](guardrails/cli/hub/utils.py)
- [guardrails/cli/validate.py](guardrails/cli/validate.py)
- [guardrails/types/on_fail.py](guardrails/types/on_fail.py)
- [guardrails/validators/__init__.py](guardrails/validators/__init__.py)
- [server_ci/config.py](server_ci/config.py)
- [server_ci/guard-template.json](server_ci/guard-template.json)
- [tests/unit_tests/cli/hub/test_submit.py](tests/unit_tests/cli/hub/test_submit.py)
- [tests/unit_tests/cli/hub/test_uninstall.py](tests/unit_tests/cli/hub/test_uninstall.py)

</details>



This page provides a comprehensive guide for creating custom validators in the Guardrails AI framework. It covers the validator architecture, implementation patterns, testing approaches, and submission process to the Guardrails Hub.

For information about using existing validators from the Hub, see [Hub Package Management](#3.1). For details about the validator type system and registry internals, see [Validator Registry and Types](#3.3).

## Validator Architecture Overview

The Guardrails validator system is built around a base `Validator` class that provides a consistent interface for validation logic. All custom validators inherit from this base class and implement specific validation methods.

### Validator Class Hierarchy

```mermaid
classDiagram
    class Validator {
        +rail_alias: str
        +on_fail_descriptor: OnFailAction
        +validation_endpoint: str
        +use_local: bool
        +__init__(on_fail, **kwargs)
        +validate(value, metadata) ValidationResult
        +async_validate(value, metadata) ValidationResult
        +validate_stream(chunk, metadata, **kwargs) ValidationResult
        +_validate(value, metadata) ValidationResult*
        +_inference(model_input) Any
        +_inference_local(model_input) Any*
        +_inference_remote(model_input) Any*
    }
    
    class CustomValidator {
        +rail_alias: str
        +validate(value, metadata) ValidationResult
        +_validate(value, metadata) ValidationResult
    }
    
    class ValidationResult {
        <<abstract>>
    }
    
    class PassResult {
        +validated_chunk: Any
        +value_override: Any
    }
    
    class FailResult {
        +error_message: str
        +fix_value: Any
        +error_spans: List[ErrorSpan]
        +validated_chunk: Any
    }
    
    Validator <|-- CustomValidator
    ValidationResult <|-- PassResult
    ValidationResult <|-- FailResult
    Validator --> ValidationResult : returns
    CustomValidator --> ValidationResult : returns
```

Sources: [guardrails/validator_base.py:94-533]()

### Validator Registration System

```mermaid
flowchart TD
    A["@register_validator decorator"] --> B["validators_registry Dict"]
    B --> C["Validator class registration"]
    C --> D["types_to_validators mapping"]
    D --> E["get_validator_class lookup"]
    
    F["Custom Validator Class"] --> A
    G["Validator instantiation"] --> E
    E --> H["ValidationMap creation"]
    H --> I["Guard execution"]
    
    J["Hub Import"] --> K["try_to_import_hub()"]
    K --> B
```

Sources: [guardrails/validator_base.py:552-622]()

## Creating a Basic Validator

### Minimal Validator Implementation

The simplest custom validator requires implementing the `_validate` method and using the `@register_validator` decorator:

```python
from guardrails.validator_base import (
    Validator,
    ValidationResult,
    PassResult,
    FailResult,
    register_validator
)

@register_validator(name="my_custom_validator", data_type="string")
class MyCustomValidator(Validator):
    def __init__(self, threshold: int = 10, on_fail=None):
        super().__init__(on_fail=on_fail, threshold=threshold)
        self._threshold = threshold
    
    def _validate(self, value: Any, metadata: Dict) -> ValidationResult:
        if len(str(value)) >= self._threshold:
            return PassResult()
        else:
            return FailResult(
                error_message=f"Value must be at least {self._threshold} characters",
                fix_value=str(value).ljust(self._threshold, 'x')
            )
```

Sources: [guardrails/cli/hub/create_validator.py:34-129](), [tests/integration_tests/test_streaming.py:32-89]()

### Validator Registration Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `name` | Unique identifier for the validator | `"my_validator"` |
| `data_type` | Supported data types as string or list | `["string", "list"]` or `"all"` |
| `has_guardrails_endpoint` | Whether validator has remote inference | `False` |

The registration system maps validators to data types and maintains a global registry for lookup during Guard execution.

Sources: [guardrails/validator_base.py:552-592]()

## Validation Results and Error Handling

### ValidationResult Types

Validators must return one of two result types:

**PassResult**: Indicates successful validation
```python
PassResult(
    validated_chunk=processed_value,  # Optional: modified value
    value_override=replacement_value   # Optional: complete replacement
)
```

**FailResult**: Indicates validation failure
```python
FailResult(
    error_message="Descriptive error message",
    fix_value=corrected_value,        # Optional: suggested fix
    error_spans=[ErrorSpan(...)],     # Optional: error locations
    validated_chunk=original_value
)
```

Sources: [guardrails/validator_base.py:24-26]()

### Error Spans for Precise Error Reporting

`ErrorSpan` objects provide precise error location information:

```python
from guardrails.classes import ErrorSpan

error_spans = [
    ErrorSpan(
        start=index,
        end=index + len(problematic_text),
        reason="Specific reason for failure"
    )
]
```

Sources: [tests/integration_tests/test_streaming.py:57-75]()

### OnFail Actions

Validators support different failure handling strategies through the `on_fail` parameter:

| OnFailAction | Behavior |
|--------------|----------|
| `EXCEPTION` | Raise an exception (default) |
| `FIX` | Apply the `fix_value` automatically |
| `FILTER` | Remove the failing content |
| `REFRAIN` | Stop processing and return empty |
| `NOOP` | Continue without modification |
| `REASK` | Trigger LLM re-generation |

Sources: [guardrails/validator_base.py:142-158]()

## Registration and Metadata

### Required Metadata Keys

Validators can specify required metadata keys that must be provided during validation:

```python
class MyValidator(Validator):
    required_metadata_keys = ["api_key", "model_name"]
    
    def _validate(self, value: Any, metadata: Dict) -> ValidationResult:
        api_key = metadata["api_key"]  # Guaranteed to exist
        # ... validation logic
```

The Guard system validates metadata requirements before execution and raises helpful error messages for missing keys.

Sources: [guardrails/validator_base.py:101](), [guardrails/async_guard.py:186-192]()

### Validator Configuration

Validators store initialization parameters in `_kwargs` for serialization and prompt generation:

```python
def __init__(self, min_length: int, max_length: int, on_fail=None):
    super().__init__(on_fail=on_fail, min_length=min_length, max_length=max_length)
    self._min_length = min_length
    self._max_length = max_length
```

The `to_prompt()` method automatically generates string representations from these kwargs for LLM prompt inclusion.

Sources: [guardrails/validator_base.py:160-161](), [guardrails/validator_base.py:414-437]()

## Streaming Validation Support

### Stream Validation Architecture

```mermaid
sequenceDiagram
    participant "StreamRunner" as SR
    participant "Validator" as V
    participant "_chunking_function" as CF
    participant "validate_stream" as VS
    
    SR->>V: validate_stream(chunk, metadata)
    V->>V: accumulated_chunks.append(chunk)
    V->>CF: _chunking_function(accumulated_text)
    CF->>V: [chunk_to_validate, remainder] or []
    
    alt "Chunk ready for validation"
        V->>V: validate(chunk_to_validate, metadata)
        V->>SR: ValidationResult
    else "Not enough accumulated"
        V->>SR: None
    end
```

Sources: [guardrails/validator_base.py:292-367]()

### Implementing Stream Support

Validators automatically support streaming through the base `validate_stream` method, but can override chunking behavior:

```python
class StreamingValidator(Validator):
    def _chunking_function(self, chunk: str) -> List[str]:
        # Custom chunking logic
        if "." in chunk:
            parts = chunk.split(".", 1)
            return [parts[0] + ".", parts[1]]
        return []  # Not ready for validation
    
    def validate_stream(self, chunk: Any, metadata: Dict, **kwargs) -> Optional[ValidationResult]:
        # Can override for custom streaming behavior
        return super().validate_stream(chunk, metadata, **kwargs)
```

The streaming system maintains context across chunks using `ContextVar` for async operations and instance variables for sync operations.

Sources: [guardrails/validator_base.py:280-291](), [guardrails/validator_base.py:292-367](), [guardrails/run/async_stream_runner.py:125-141]()

## Testing Custom Validators

### Basic Test Structure

The validator template includes a test class structure:

```python
class TestMyValidator:
    def test_success_case(self):
        validator = MyValidator(threshold=5)
        result = validator.validate("hello world", {})
        assert isinstance(result, PassResult)
    
    def test_failure_case(self):
        validator = MyValidator(threshold=10)
        result = validator.validate("short", {})
        assert isinstance(result, FailResult)
        assert "must be at least 10 characters" in result.error_message
    
    def test_streaming_behavior(self):
        validator = MyValidator(threshold=5)
        # Test chunked validation
        result1 = validator.validate_stream("hel", {})
        assert result1 is None  # Not enough content
        
        result2 = validator.validate_stream("lo world", {})
        assert isinstance(result2, ValidationResult)
```

Sources: [guardrails/cli/hub/create_validator.py:131-146]()

### Integration Testing Patterns

For complex validators, test integration with the Guard system:

```python
def test_validator_in_guard():
    from guardrails import Guard
    
    guard = Guard.for_string([MyValidator(threshold=10)])
    result = guard.parse("This is a test string that is long enough")
    assert result.validation_passed
```

Sources: [tests/integration_tests/test_streaming.py:246-279]()

## Hub Submission Process

### CLI Validator Creation

The Guardrails CLI provides tools for creating and submitting validators:

```bash
# Create validator template
guardrails hub create-validator my_validator ./my_validator.py

# Submit for review
guardrails hub submit my_validator ./my_validator.py
```

### Submission Workflow

```mermaid
flowchart TD
    A["guardrails hub create-validator"] --> B["Validator template generation"]
    B --> C["Developer implementation"]
    C --> D["Local testing"]
    D --> E["guardrails hub submit"]
    E --> F["POST to Hub API"]
    F --> G["Review process"]
    G --> H["Publication to Hub"]
    H --> I["Available via hub install"]
    
    J["Template variables"] --> B
    K["File content reading"] --> F
    L["Authentication token"] --> F
```

Sources: [guardrails/cli/hub/create_validator.py:150-205](), [guardrails/cli/hub/submit.py:14-55]()

### Validator Template Structure

The CLI generates a comprehensive template with:

- Class docstring with metadata and usage examples
- Initialization method with proper parameter handling
- `_validate` method stub with example logic
- Test class with success and failure cases
- Proper imports and registration decorator

Sources: [guardrails/cli/hub/create_validator.py:13-147]()

## Advanced Validator Features

### Remote Inference Support

Validators can implement remote inference for ML-based validation:

```python
class MLValidator(Validator):
    def _inference_local(self, model_input: Any) -> Any:
        # Local ML model inference
        return self.local_model.predict(model_input)
    
    def _inference_remote(self, model_input: Any) -> Any:
        # Remote API call
        return self._hub_inference_request(model_input, self.validation_endpoint)
    
    def _validate(self, value: Any, metadata: Dict) -> ValidationResult:
        prediction = self._inference(value)
        # Process prediction into ValidationResult
```

The `_inference` method automatically routes to local or remote based on configuration.

Sources: [guardrails/validator_base.py:213-279](), [guardrails/validator_base.py:378-412]()

### Async Validation

Validators support async operations through `async_validate`:

```python
class AsyncValidator(Validator):
    async def async_validate(self, value: Any, metadata: Dict) -> ValidationResult:
        # Custom async logic
        result = await self.async_operation(value)
        return PassResult() if result else FailResult(error_message="Async validation failed")
```

The base implementation runs sync validation in an executor, but can be overridden for true async operations.

Sources: [guardrails/validator_base.py:244-255]()

### LangChain Integration

Validators can be used as Runnable components in LangChain pipelines:

```python
validator = MyValidator()
runnable = validator.to_runnable()

# Use in LangChain chain
chain = prompt | model | runnable | output_parser
```

Sources: [guardrails/validator_base.py:527-532]()

---

# Page: Validator Registry and Import System

# Validator Registry and Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/datatypes.py](guardrails/datatypes.py)
- [guardrails/hub/__init__.py](guardrails/hub/__init__.py)
- [guardrails/hub/install.py](guardrails/hub/install.py)
- [guardrails/hub/validator_package_service.py](guardrails/hub/validator_package_service.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)
- [tests/unit_tests/classes/test_rc.py](tests/unit_tests/classes/test_rc.py)
- [tests/unit_tests/cli/hub/test_install.py](tests/unit_tests/cli/hub/test_install.py)
- [tests/unit_tests/cli/server/test_hub_client.py](tests/unit_tests/cli/server/test_hub_client.py)
- [tests/unit_tests/hub/test_hub_install.py](tests/unit_tests/hub/test_hub_install.py)
- [tests/unit_tests/hub/test_validator_package_service.py](tests/unit_tests/hub/test_validator_package_service.py)
- [tests/unit_tests/test_datatypes.py](tests/unit_tests/test_datatypes.py)
- [tests/unit_tests/test_skeleton.py](tests/unit_tests/test_skeleton.py)

</details>



This document covers the validator registration mechanism, dynamic import system, and how validators from the Guardrails Hub are loaded into the runtime. The registry provides the core infrastructure for registering, discovering, and instantiating validators at runtime.

For information about installing hub validators, see [Installing and Managing Hub Validators](#4.1). For details about creating custom validators, see [Creating and Publishing Custom Validators](#4.2).

## Validator Registry Architecture

The validator registry is a global dictionary that maps validator names (their `rail_alias`) to validator class objects. This enables dynamic discovery and instantiation of validators at runtime.

**Registry Core: `validators_registry`**

```mermaid
graph TB
    subgraph "guardrails/validator_base.py"
        VR["validators_registry: Dict[str, Type[Validator]]<br/>Line 536"]
        TTV["types_to_validators: defaultdict(list)<br/>Line 537"]
    end
    
    subgraph "guardrails/datatypes.py"
        TR["types_registry: List[str]<br/>Lines 7-10"]
    end
    
    subgraph "Registration Sources"
        BuiltIn["Built-in Validators<br/>(imported at startup)"]
        HubVals["Hub Validators<br/>(lazy loaded)"]
        CustomVals["Custom Validators<br/>(@register_validator)"]
    end
    
    subgraph "Key Functions"
        RegDec["@register_validator()<br/>Lines 552-592"]
        GetValClass["get_validator_class()<br/>Lines 606-621"]
        TryImport["try_to_import_hub()<br/>Lines 595-602"]
    end
    
    BuiltIn --> RegDec
    HubVals --> RegDec
    CustomVals --> RegDec
    
    RegDec --> VR
    RegDec --> TTV
    
    GetValClass --> VR
    GetValClass -->|"Not found"| TryImport
    TryImport -->|"import guardrails.hub"| HubVals
    
    TR --> TTV
```

**Core Registry Components**

The registry maintains three primary data structures defined in [guardrails/validator_base.py:536-537]():

| Structure | Type | Purpose |
|-----------|------|---------|
| `validators_registry` | `Dict[str, Type[Validator]]` | Maps validator names to class objects |
| `types_to_validators` | `defaultdict(list)` | Maps data types to applicable validator names |
| `types_registry` | `List[str]` | Defines all supported data types (defined in [guardrails/datatypes.py:7-10]()) |

Sources: [guardrails/validator_base.py:536-537](), [guardrails/datatypes.py:7-10]()

## Data Types System

The data types system defines the supported data types and their relationships to validators. It combines simple types from the API client with RAIL-specific types.

```mermaid
graph LR
    subgraph "Type Sources"
        ST["SimpleTypes<br/>from guardrails_api_client"]
        RT["RailTypes<br/>from guardrails.types.rail"]
    end
    
    subgraph "Types Registry"
        TR["types_registry<br/>List[str]"]
    end
    
    subgraph "Validator Mapping"
        TTV["types_to_validators<br/>defaultdict(list)"]
        RV["@register_validator<br/>data_type parameter"]
    end
    
    subgraph "Supported Types"
        StringType["string"]
        IntType["integer"]
        FloatType["float"]
        BoolType["boolean"]
        ListType["list"]
        ObjectType["object"]
        ChoiceType["choice"]
        AllType["all"]
    end
    
    ST --> TR
    RT --> TR
    
    TR --> TTV
    RV --> TTV
    
    TR --> StringType
    TR --> IntType
    TR --> FloatType
    TR --> BoolType
    TR --> ListType
    TR --> ObjectType
    TR --> ChoiceType
    TR --> AllType
```

**Type Registration Process**

When a validator is registered, it specifies which data types it supports. The `data_type` parameter can be:
- A single type string (e.g., `"string"`)
- A list of type strings (e.g., `["string", "list"]`)
- The special value `"all"` to support all types

Sources: [guardrails/datatypes.py:1-10](), [guardrails/validator_base.py:552-565]()

## The `@register_validator` Decorator

The `@register_validator` decorator is the primary mechanism for adding validators to the global registry. It handles both class-based and function-based validators, automatically generating wrapper classes for functions.

**Decorator Signature and Registration Flow**

```mermaid
sequenceDiagram
    participant Code as "Validator Definition"
    participant Dec as "@register_validator(name, data_type)"
    participant TypesReg as "types_registry"
    participant Factory as "validator_factory()"
    participant ValReg as "validators_registry"
    participant TypeMap as "types_to_validators"
    
    Code->>Dec: Decorator called at import time
    Dec->>Dec: Parse data_type parameter
    
    alt data_type == "all"
        Dec->>TypesReg: Get all types
    else data_type is string
        Dec->>Dec: Convert to list [data_type]
    end
    
    Dec->>TypesReg: Validate each type exists
    
    alt Class-based validator (isinstance(type))
        Dec->>Dec: Set cls.rail_alias = name
        Dec->>ValReg: validators_registry[name] = cls
    else Function-based validator (callable)
        Dec->>Dec: Validate function signature (2 args)
        Dec->>Factory: Create Validator subclass
        Factory->>ValReg: validators_registry[name] = generated_cls
    end
    
    loop For each data_type
        Dec->>TypeMap: types_to_validators[dt].append(name)
    end
    
    Dec-->>Code: Return registered class
```

**Registration Implementation Details**

The decorator performs several key operations from [guardrails/validator_base.py:552-592]():

1. **Data Type Validation**: Ensures all specified data types exist in `types_registry`
2. **Class Detection**: Checks if input is a `Validator` subclass or callable function
3. **Rail Alias Assignment**: Sets the `rail_alias` attribute on the validator class
4. **Function Wrapping**: For function validators, calls `validator_factory()` [guardrails/validator_base.py:540-549]() to generate a class
5. **Registry Storage**: Adds the validator to `validators_registry` dictionary
6. **Type Mapping**: Updates `types_to_validators` for each supported type

**Registration Examples**

Class-based registration:
```python
@register_validator("lowercase", "string")
class LowerCase(Validator):
    def _validate(self, value, metadata):
        # Implementation
```

Function-based registration (dynamically creates Validator subclass):
```python
@register_validator("custom-check", ["string", "list"])
def custom_validator(value, metadata):
    # Implementation: Must have exactly 2 parameters
```

Sources: [guardrails/validator_base.py:552-592](), [guardrails/validator_base.py:540-549](), [guardrails/validator_base.py:559-565]()

## Dynamic Validator Discovery with `get_validator_class()`

The `get_validator_class()` function implements lazy loading of validators from the Guardrails Hub. It first checks the registry, and if the validator is not found, attempts to import it from the hub.

**Lazy Import Mechanism**

```mermaid
sequenceDiagram
    participant Caller as "Guard/Runner"
    participant GVC as "get_validator_class(name)"
    participant VR as "validators_registry"
    participant TryHub as "try_to_import_hub()"
    participant HubModule as "guardrails.hub module"
    participant Logger as "logger.error()"
    
    Caller->>GVC: get_validator_class("hub://org/validator")
    GVC->>GVC: Strip "hub://" prefix
    GVC->>VR: Check if "org/validator" exists
    
    alt Validator found in registry
        VR-->>GVC: Return validator class
        GVC-->>Caller: Return validator class
    else Validator not found
        GVC->>TryHub: Call try_to_import_hub()
        TryHub->>HubModule: import guardrails.hub
        
        alt Import successful
            HubModule->>HubModule: Execute __init__.py imports
            Note over HubModule: Triggers @register_validator decorators
            HubModule-->>TryHub: Import complete
            TryHub-->>GVC: Return
            GVC->>VR: Check registry again
            
            alt Now found in registry
                VR-->>GVC: Return validator class
                GVC-->>Caller: Return validator class
            else Still not found
                GVC->>Logger: warn("Validator not found")
                GVC-->>Caller: Return None
            end
        else Import failed
            HubModule-->>TryHub: ImportError
            TryHub->>Logger: error("Could not import hub")
            TryHub-->>GVC: Return
            GVC-->>Caller: Return None
        end
    end
```

**Implementation Details**

The function at [guardrails/validator_base.py:606-621]() performs:

1. **Name Normalization**: Strips the `hub://` prefix if present
2. **Initial Registry Check**: Looks up validator in `validators_registry`
3. **Lazy Hub Import**: Calls `try_to_import_hub()` [guardrails/validator_base.py:595-602]() if not found
4. **Second Registry Check**: Re-checks registry after import (validators register during import)
5. **Warning on Failure**: Logs warning if validator remains unregistered

**Hub Import Trigger**

The `try_to_import_hub()` function simply imports the `guardrails.hub` module:

```python
def try_to_import_hub():
    try:
        import guardrails.hub  # Executes guardrails/hub/__init__.py
    except ImportError:
        logger.error("Could not import hub. Validators may not work properly.")
```

When `guardrails.hub` is imported, Python executes [guardrails/hub/__init__.py](), which contains auto-generated import statements added during validator installation (see next section).

Sources: [guardrails/validator_base.py:606-621](), [guardrails/validator_base.py:595-602](), [guardrails/hub/__init__.py:1-2]()

## Hub Validator Installation and Import Path Management

When a validator is installed from the Guardrails Hub, it is added as a Python package and an import statement is appended to `guardrails/hub/__init__.py`. This enables automatic registration when the hub module is imported.

**Installation and Import Path Flow**

```mermaid
graph TB
    subgraph "Installation Process"
        CLI["CLI: guardrails hub install"]
        Install["install(package_uri)<br/>guardrails/hub/install.py:37-186"]
        GetManifest["get_manifest_and_site_packages()<br/>Lines 51-54"]
        InstallModule["install_hub_module()<br/>Lines 243-307"]
        AddToInit["add_to_hub_inits()<br/>Lines 107-130"]
    end
    
    subgraph "Package Service"
        GetValidatorId["get_validator_id(uri)<br/>Lines 154-176"]
        GetNormalizedName["get_normalized_package_name(id)<br/>Lines 227-233"]
        GetImportPath["get_import_path_from_validator_id(id)<br/>Lines 236-240"]
    end
    
    subgraph "Module Resolution"
        ValidatorId["Validator ID<br/>'guardrails/regex-match'"]
        PackageName["PEP 503 Package Name<br/>'guardrails-grhub-regex-match'"]
        ImportPath["Import Path<br/>'guardrails_grhub_regex_match'"]
    end
    
    subgraph "Hub Init Update"
        HubInit["guardrails/hub/__init__.py"]
        ImportLine["from guardrails_grhub_regex_match import RegexMatch"]
    end
    
    subgraph "Runtime Import"
        ImportHub["import guardrails.hub"]
        ExecInit["Execute __init__.py"]
        TriggerReg["@register_validator decorators fire"]
        PopRegistry["validators_registry populated"]
    end
    
    CLI --> Install
    Install --> GetManifest
    Install --> GetValidatorId
    GetValidatorId --> ValidatorId
    ValidatorId --> GetNormalizedName
    GetNormalizedName --> PackageName
    Install --> InstallModule
    PackageName --> InstallModule
    
    Install --> GetImportPath
    GetImportPath --> ImportPath
    Install --> AddToInit
    ImportPath --> AddToInit
    AddToInit --> HubInit
    HubInit --> ImportLine
    
    ImportHub --> ExecInit
    ImportLine --> ExecInit
    ExecInit --> TriggerReg
    TriggerReg --> PopRegistry
```

**Package Naming Convention**

Hub validators follow a specific naming convention through the installation pipeline:

| Stage | Example Value | Function |
|-------|---------------|----------|
| Validator URI | `hub://guardrails/regex-match` | User input |
| Validator ID | `guardrails/regex-match` | Extracted from URI [guardrails/hub/validator_package_service.py:154-176]() |
| PEP 503 Package Name | `guardrails-grhub-regex-match` | Normalized for PyPI [guardrails/hub/validator_package_service.py:227-233]() |
| Import Path | `guardrails_grhub_regex_match` | Replace dashes with underscores [guardrails/hub/validator_package_service.py:236-240]() |

**Hub `__init__.py` Management**

The `add_to_hub_inits()` function at [guardrails/hub/validator_package_service.py:107-130]() appends import statements to `guardrails/hub/__init__.py`:

1. **Generate Import Line**: Creates `from {import_path} import {exports}`
2. **Check for Duplicates**: Reads existing file content to avoid duplicate imports
3. **Append Import**: Adds the import line to the end of the file
4. **Trigger on Import**: When `guardrails.hub` is imported, these statements execute and trigger `@register_validator` decorators

**Example Hub Init File**

After installing several validators, `guardrails/hub/__init__.py` might contain:

```python
# Should contain imports for all validators
# Will be auto-populated by the installation script

from guardrails_grhub_regex_match import RegexMatch
from guardrails_ai_grhub_detect_pii import DetectPII
from guardrails_ai_grhub_valid_length import ValidLength
```

Sources: [guardrails/hub/validator_package_service.py:107-130](), [guardrails/hub/validator_package_service.py:227-240](), [guardrails/hub/install.py:37-186]()

## Dynamic Module Loading with `reload_module()`

The hub installation system uses dynamic module loading to import validator classes after installation. This allows validators to be used immediately without restarting the Python interpreter.

**Module Reload Mechanism**

```mermaid
sequenceDiagram
    participant Install as "install()"
    participant GetValidator as "get_validator_from_manifest()"
    participant ReloadMod as "reload_module(module_path)"
    participant SysModules as "sys.modules"
    participant Importlib as "importlib"
    
    Install->>GetValidator: After pip install complete
    GetValidator->>GetValidator: get_import_path_from_validator_id()
    GetValidator->>ReloadMod: reload_module(import_path)
    
    ReloadMod->>SysModules: Check if "guardrails.hub" in sys.modules
    
    alt Hub module already loaded
        ReloadMod->>Importlib: importlib.reload(sys.modules["guardrails.hub"])
        Importlib-->>ReloadMod: Module reloaded (re-executes __init__.py)
    end
    
    ReloadMod->>SysModules: Check if module_path in sys.modules
    
    alt Module not yet imported
        ReloadMod->>Importlib: importlib.import_module(module_path)
        Importlib-->>ReloadMod: New module object
        ReloadMod->>SysModules: sys.modules[module_path] = module
    else Module already imported
        ReloadMod->>SysModules: Get existing module
    end
    
    ReloadMod-->>GetValidator: Return module object
    GetValidator-->>Install: Return ValidatorModuleType
```

**Implementation Details**

The `reload_module()` function at [guardrails/hub/validator_package_service.py:64-81]() handles three scenarios:

1. **Hub Module Reload**: If `guardrails.hub` is already in `sys.modules`, reload it to pick up new imports from `__init__.py`
2. **First Import**: If the validator module hasn't been imported, use `importlib.import_module()` and add to `sys.modules`
3. **Existing Import**: If already imported, return the existing module from `sys.modules`

**Complete Installation to Import Flow**

```mermaid
graph LR
    subgraph "Installation Phase"
        PipInstall["pip install<br/>guardrails-grhub-validator"]
        SitePackages["Installed to<br/>site-packages/"]
        UpdateInit["add_to_hub_inits()<br/>Append import line"]
    end
    
    subgraph "Module Loading Phase"
        GetValidator["get_validator_from_manifest()"]
        ReloadModule["reload_module()"]
        ImportModule["importlib.import_module()"]
        SysModules["sys.modules cache"]
    end
    
    subgraph "Registration Phase"
        ModuleExec["Module code executes"]
        DecoratorFires["@register_validator fires"]
        AddToRegistry["Add to validators_registry"]
    end
    
    subgraph "Usage Phase"
        UserCode["guard.use(ValidatorName)"]
        GetClass["get_validator_class()"]
        RegistryLookup["validators_registry[name]"]
        InstantiateValidator["Validator instance created"]
    end
    
    PipInstall --> SitePackages
    SitePackages --> UpdateInit
    UpdateInit --> GetValidator
    GetValidator --> ReloadModule
    ReloadModule --> ImportModule
    ImportModule --> SysModules
    SysModules --> ModuleExec
    ModuleExec --> DecoratorFires
    DecoratorFires --> AddToRegistry
    
    UserCode --> GetClass
    GetClass --> RegistryLookup
    RegistryLookup --> InstantiateValidator
```

Sources: [guardrails/hub/validator_package_service.py:64-104](), [guardrails/hub/validator_package_service.py:107-130](), [guardrails/hub/install.py:138-144]()

## Validator Utility Functions

The validator system includes comprehensive utilities for parsing, instantiation, and management of validators from various sources.

| Function | Purpose | Input Types | Output |
|----------|---------|-------------|--------|
| `get_validator()` | Parse and instantiate validators | `Validator`, `Type[Validator]`, `Tuple`, `str` | `Validator` instance |
| `parse_rail_validator()` | Parse RAIL string specifications | `str` (e.g., "validator: arg1 arg2") | `Validator` instance |
| `parse_use_many_validator()` | Parse useMany tuple syntax | `UseManyValidatorTuple` | `Validator` instance |
| `parse_pydantic_validator()` | Parse Pydantic field validators | `PydanticValidatorTuple` | `Validator` instance |
| `verify_metadata_requirements()` | Check required metadata | `dict`, `List[Validator]` | `List[str]` (missing keys) |

**Parsing Examples**

RAIL string parsing:
```python
# "validator-name: arg1 {complex_arg} arg2"
parse_rail_validator("length: 5 {[1,2,3]} text")
```

UseMany tuple parsing:
```python
# (ValidatorClass, args, kwargs)
parse_use_many_validator((LengthValidator, [5, 10], {"strict": True}))
```

Sources: [guardrails/utils/validator_utils.py:111-148](), [guardrails/utils/validator_utils.py:47-79](), [guardrails/utils/validator_utils.py:81-95]()

---

# Page: CLI and Server

# CLI and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/classes/__init__.py](guardrails/classes/__init__.py)
- [guardrails/classes/credentials.py](guardrails/classes/credentials.py)
- [guardrails/cli/configure.py](guardrails/cli/configure.py)
- [guardrails/cli/server/__init__.py](guardrails/cli/server/__init__.py)
- [guardrails/cli/server/hub_client.py](guardrails/cli/server/hub_client.py)
- [guardrails/cli/server/module_manifest.py](guardrails/cli/server/module_manifest.py)
- [guardrails/hub_token/token.py](guardrails/hub_token/token.py)
- [guardrails/remote_inference/remote_inference.py](guardrails/remote_inference/remote_inference.py)
- [tests/unit_tests/cli/test_configure.py](tests/unit_tests/cli/test_configure.py)

</details>



This document covers the command-line interface (CLI) and server deployment components of Guardrails. The CLI provides commands for configuration, validator management, and guard creation, while the server enables REST API access to Guardrails functionality.

For detailed reference of individual CLI commands, see [CLI Commands Reference](#5.1). For configuration file format and authentication details, see [Configuration and Authentication](#5.2). For server deployment patterns, see [Guardrails Server Deployment](#5.3).

## Purpose and Scope

The CLI and Server subsystems provide two of the three primary entry points into Guardrails (alongside the Python API). The CLI enables:
- Configuration management via `guardrails configure`
- Validator discovery and installation via `guardrails hub install/uninstall/list`
- Guard creation via `guardrails create`
- Server deployment via `guardrails start`

The server component wraps Guard execution in a Flask REST API, enabling language-agnostic access to validation functionality and OpenAI-compatible endpoints.

Sources: [README.md:56-206](), [guardrails/cli/configure.py:1-141]()

## System Architecture

```mermaid
graph TB
    subgraph "CLI Commands"
        ConfigureCmd["configure<br/>(cli/configure.py)"]
        CreateCmd["create<br/>(cli/create.py)"]
        HubInstallCmd["hub install<br/>(cli/hub/install.py)"]
        HubUninstallCmd["hub uninstall<br/>(cli/hub/uninstall.py)"]
        HubListCmd["hub list<br/>(cli/hub/list.py)"]
        ValidateCmd["validate<br/>(cli/validate.py)"]
        StartCmd["start<br/>(cli/start.py)"]
    end
    
    subgraph "Configuration Layer"
        GuardrailsRC[".guardrailsrc<br/>(home directory)"]
        RCClass["RC Class<br/>(classes/rc.py)"]
        SettingsSingleton["settings<br/>(settings.py)"]
    end
    
    subgraph "Hub Client"
        HubClient["Hub API Client<br/>(cli/server/hub_client.py)"]
        TokenValidator["JWT Token Validator<br/>(hub_token/token.py)"]
        ManifestFetcher["fetch_module_manifest()<br/>(cli/server/hub_client.py:80-88)"]
    end
    
    subgraph "Server Components"
        FlaskServer["Flask Application<br/>(cli/server/start.py)"]
        GuardEndpoints["Guard Endpoints<br/>/validate, /guards/{name}/openai/v1/"]
    end
    
    subgraph "Core System"
        Guard["Guard<br/>(guard.py)"]
        ValidatorRegistry["Validator Registry<br/>(hub/__init__.py)"]
    end
    
    ConfigureCmd --> GuardrailsRC
    ConfigureCmd --> HubClient
    GuardrailsRC --> RCClass
    RCClass --> SettingsSingleton
    
    HubInstallCmd --> HubClient
    HubUninstallCmd --> HubClient
    HubListCmd --> ValidatorRegistry
    
    HubClient --> TokenValidator
    HubClient --> ManifestFetcher
    TokenValidator --> RCClass
    
    StartCmd --> FlaskServer
    FlaskServer --> GuardEndpoints
    GuardEndpoints --> Guard
    
    CreateCmd --> Guard
    ValidateCmd --> Guard
    
    Guard --> ValidatorRegistry
```

**CLI and Server Architecture Overview**

This diagram illustrates the primary entry points and their relationships. CLI commands in [guardrails/cli/]() interact with the configuration layer via the RC class, the Hub client for validator management, and the core Guard system for validation. The server wraps Guard execution in Flask endpoints.

Sources: [README.md:56-206](), [guardrails/cli/configure.py:1-141](), [guardrails/cli/server/hub_client.py:1-208]()

## CLI Command Structure

The CLI is built using Typer and provides the following command hierarchy:

| Command | Subcommands | Purpose | Implementation |
|---------|-------------|---------|----------------|
| `configure` | - | Set up credentials and preferences | [guardrails/cli/configure.py:57-141]() |
| `create` | - | Generate Guard configurations | CLI commands (not in provided files) |
| `hub` | `install`, `uninstall`, `list` | Manage Hub validators | [guardrails/cli/hub/]() |
| `validate` | - | Run validation on input data | CLI commands (not in provided files) |
| `start` | - | Launch Guardrails server | CLI commands (not in provided files) |

### Configure Command Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigureCLI["configure.py<br/>configure()"]
    participant SaveConfig["save_configuration_file()"]
    participant GuardrailsRC[".guardrailsrc"]
    participant HubClient["hub_client.py<br/>get_auth()"]
    participant HubAPI["Hub API Server"]
    participant Settings["settings singleton"]
    
    User->>ConfigureCLI: "guardrails configure"
    ConfigureCLI->>User: "Prompt for enable_metrics"
    User->>ConfigureCLI: "y/n"
    ConfigureCLI->>User: "Prompt for token"
    User->>ConfigureCLI: "API key"
    ConfigureCLI->>User: "Prompt for remote_inferencing"
    User->>ConfigureCLI: "y/n"
    
    ConfigureCLI->>SaveConfig: "save_configuration_file(token, metrics, remote)"
    SaveConfig->>GuardrailsRC: "Write config lines"
    Note over GuardrailsRC: "id=uuid<br/>token=...<br/>enable_metrics=...<br/>use_remote_inferencing=..."
    SaveConfig->>Settings: "settings._initialize()"
    
    alt Token provided
        ConfigureCLI->>HubClient: "get_auth()"
        HubClient->>HubAPI: "GET /auth with token"
        HubAPI-->>HubClient: "Authentication response"
        HubClient-->>ConfigureCLI: "Success/Failure"
        ConfigureCLI->>User: "Login successful" or "AuthenticationError"
    else No token
        ConfigureCLI->>User: "No token provided. Skipping authentication."
    end
```

**Configure Command Execution Flow**

This sequence shows how `guardrails configure` collects user input, persists configuration to `.guardrailsrc`, and validates credentials with the Hub API. The command supports `--clear-token` to remove existing tokens and `--enable-metrics/--disable-metrics` flags.

Sources: [guardrails/cli/configure.py:57-141](), [tests/unit_tests/cli/test_configure.py:1-103]()

## Configuration File Structure

The `.guardrailsrc` file is written to the user's home directory and contains:

```
id=<uuid>
token=<jwt_token>
enable_metrics=<true|false>
use_remote_inferencing=<true|false>
```

### Configuration File Management

The [save_configuration_file()]() function at [guardrails/cli/configure.py:22-47]() handles file creation:

1. Resolves home directory via `expanduser("~")`
2. Constructs path: `~/.guardrailsrc`
3. Generates UUID for anonymous user identification
4. Writes configuration key-value pairs
5. Calls `settings._initialize()` to reload settings

Default values:
- `token`: Empty string (`DEFAULT_TOKEN` at [guardrails/cli/configure.py:17]())
- `enable_metrics`: `True` (`DEFAULT_ENABLE_METRICS` at [guardrails/cli/configure.py:18]())
- `use_remote_inferencing`: `True` (`DEFAULT_USE_REMOTE_INFERENCING` at [guardrails/cli/configure.py:19]())

Sources: [guardrails/cli/configure.py:22-47](), [tests/unit_tests/cli/test_configure.py:63-103]()

### RC Class Loading

The `RC` class in [guardrails/classes/rc.py]() manages configuration access:

```mermaid
graph LR
    subgraph "Configuration Sources"
        FileSystem[".guardrailsrc file"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "RC Class Methods"
        Exists["RC.exists()<br/>Check if .guardrailsrc exists"]
        Load["RC.load(logger)<br/>Parse file into RC instance"]
    end
    
    subgraph "RC Instance Fields"
        ID["id: Optional[str]"]
        Token["token: Optional[str]"]
        Metrics["enable_metrics: Optional[bool]"]
        RemoteInf["use_remote_inferencing: Optional[bool]"]
    end
    
    subgraph "Consumers"
        Settings["settings.rc<br/>Global singleton"]
        HubClient["Hub client<br/>Authentication"]
        RemoteInference["Remote inference<br/>Feature flag"]
    end
    
    FileSystem --> Load
    Load --> ID
    Load --> Token
    Load --> Metrics
    Load --> RemoteInf
    
    Exists --> Load
    
    ID --> Settings
    Token --> Settings
    Metrics --> Settings
    RemoteInf --> Settings
    
    Settings --> HubClient
    Settings --> RemoteInference
```

**RC Class Configuration Flow**

The RC class provides a type-safe interface to `.guardrailsrc` configuration. The deprecated `Credentials` class at [guardrails/classes/credentials.py:12-46]() wraps RC for backward compatibility.

Sources: [guardrails/classes/rc.py](), [guardrails/classes/credentials.py:1-46](), [guardrails/classes/__init__.py:1-24]()

## Hub Authentication System

Authentication for Hub operations uses JWT tokens validated on both client and server sides.

### JWT Token Validation Flow

```mermaid
sequenceDiagram
    participant CLI["CLI Command"]
    participant GetToken["get_jwt_token(rc)"]
    participant JWTLib["jwt.decode()"]
    participant HubClient["Hub Client"]
    participant HubAPI["Hub API"]
    
    CLI->>GetToken: "Authenticate for Hub operation"
    GetToken->>GetToken: "token = rc.token"
    
    alt Token exists
        GetToken->>JWTLib: "jwt.decode(token, verify_exp=True)"
        
        alt Token expired
            JWTLib-->>GetToken: "ExpiredSignatureError"
            GetToken->>CLI: "raise ExpiredTokenError"
            Note over CLI: "TOKEN_EXPIRED_MESSAGE<br/>Please run guardrails configure"
        else Token invalid
            JWTLib-->>GetToken: "DecodeError"
            GetToken->>CLI: "raise InvalidTokenError"
            Note over CLI: "TOKEN_INVALID_MESSAGE"
        else Token valid
            JWTLib-->>GetToken: "Decoded payload"
            GetToken->>HubClient: "Return token"
            HubClient->>HubAPI: "Request with Authorization header"
            HubAPI-->>HubClient: "Response"
        end
    else No token
        GetToken->>HubClient: "Return None"
    end
```

**JWT Token Validation Sequence**

Token validation occurs in [get_jwt_token()]() at [guardrails/cli/server/hub_client.py:91-102]() and [guardrails/hub_token/token.py:40-51](). The function uses PyJWT to verify expiration without signature validation (signature is checked server-side).

Sources: [guardrails/cli/server/hub_client.py:91-102](), [guardrails/hub_token/token.py:1-52]()

### Hub API Client

The Hub client at [guardrails/cli/server/hub_client.py]() provides functions for Hub communication:

| Function | Purpose | Endpoint | Lines |
|----------|---------|----------|-------|
| `fetch()` | Generic HTTP GET with auth headers | Any | [52-78]() |
| `fetch_module_manifest()` | Retrieve validator manifest | `/validator/{namespace}/{name}/manifest` | [80-88]() |
| `fetch_module()` | Get complete validator manifest object | Calls `fetch_module_manifest()` | [105-109]() |
| `get_auth()` | Validate authentication | `/auth` | [165-179]() |
| `post_validator_submit()` | Submit validator to Hub | `/validator/submit` | [182-207]() |
| `fetch_template()` | Retrieve guard template | `/guard-templates/{namespace}/{name}` | [112-120]() |
| `get_guard_template()` | Get complete template with error handling | Calls `fetch_template()` | [124-139]() |
| `get_validator_manifest()` | Get validator manifest with error handling | Calls `fetch_module()` | [143-161]() |

All requests include headers:
- `Authorization: Bearer {token}` - JWT authentication
- `x-anonymous-user-id: {rc.id}` - Anonymous usage tracking
- `x-guardrails-version: {GUARDRAILS_VERSION}` - Version compatibility

The Hub service URL defaults to `https://hub.api.guardrailsai.com` but can be overridden via `GR_VALIDATOR_HUB_SERVICE` environment variable ([guardrails/cli/server/hub_client.py:27-29]()).

Sources: [guardrails/cli/server/hub_client.py:1-208]()

### Module Manifest Structure

Validator metadata is represented by the `ModuleManifest` dataclass at [guardrails/cli/server/module_manifest.py:40-71]():

```mermaid
classDiagram
    class ModuleManifest {
        +str id
        +str name
        +Contributor author
        +List~Contributor~ maintainers
        +Repository repository
        +str namespace
        +str package_name
        +str module_name
        +List~str~ exports
        +Optional~ModuleTags~ tags
        +Optional~bool~ requires_auth
        +Optional~str~ post_install
        +Optional~str~ index
        +List~ModelAuth~ required_model_auth
        +from_dict(data) ModuleManifest
    }
    
    class Contributor {
        +str name
        +str email
    }
    
    class Repository {
        +str url
        +Optional~str~ branch
    }
    
    class ModuleTags {
        +List~str~ content_type
        +List~str~ validation_category
        +List~str~ process_requirements
        +bool has_guardrails_endpoint
    }
    
    class ModelAuth {
        +str type
        +str name
        +Optional~str~ displayName
    }
    
    ModuleManifest --> Contributor
    ModuleManifest --> Repository
    ModuleManifest --> ModuleTags
    ModuleManifest --> ModelAuth
```

**Module Manifest Class Structure**

The manifest contains metadata needed for validator installation, including package name for pip installation, module name for imports, exports for validator class names, and authentication requirements.

Sources: [guardrails/cli/server/module_manifest.py:1-72]()

## Server Deployment

The Guardrails server provides REST API access to Guard functionality. Basic usage from [README.md:172-206]():

```bash
# Start development server
guardrails start --config=./config.py

# Server runs on http://localhost:8000 by default
```

### Server Integration Patterns

The server supports two primary integration patterns:

**1. Guardrails Client Pattern**

```python
import guardrails as gr

# Configure to use server
gr.settings.use_server = True

# Create guard by name (references server-side config)
guard = gr.Guard(name='two-word-guard')

# Validation runs on server
guard.validate('this is more than two words')
```

**2. OpenAI SDK Pattern**

```python
import openai

# Point OpenAI client to Guardrails server endpoint
openai.base_url = "http://localhost:8000/guards/two-word-guard/openai/v1/"
os.environ["OPENAI_API_KEY"] = "youropenaikey"

# Use standard OpenAI SDK calls
completion = openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "tell me about an apple"}],
)
```

The OpenAI-compatible endpoint allows Guardrails to intercept and validate LLM calls without modifying existing OpenAI SDK code.

Sources: [README.md:172-206]()

### Server Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        GRClient["Guardrails Client<br/>gr.settings.use_server = True"]
        OpenAIClient["OpenAI SDK Client<br/>base_url override"]
        DirectHTTP["Direct HTTP Client<br/>requests/curl"]
    end
    
    subgraph "Flask Server Layer"
        FlaskApp["Flask Application<br/>(cli/server/start.py)"]
        ValidateEndpoint["/validate<br/>POST"]
        GuardEndpoint["/guards/{name}<br/>GET, POST"]
        OpenAIEndpoint["/guards/{name}/openai/v1/*<br/>OpenAI-compatible"]
    end
    
    subgraph "Server-Side Execution"
        GuardFactory["Guard Factory<br/>Load from config"]
        GuardInstance["Guard Instance<br/>Server-managed state"]
        ValidationRunner["Validation Execution<br/>Same as local"]
    end
    
    subgraph "Configuration"
        ServerConfig["config.py<br/>Guard definitions"]
        RCFile[".guardrailsrc<br/>Credentials"]
    end
    
    GRClient --> ValidateEndpoint
    OpenAIClient --> OpenAIEndpoint
    DirectHTTP --> GuardEndpoint
    
    ValidateEndpoint --> GuardFactory
    GuardEndpoint --> GuardFactory
    OpenAIEndpoint --> GuardFactory
    
    GuardFactory --> ServerConfig
    GuardFactory --> RCFile
    GuardFactory --> GuardInstance
    
    GuardInstance --> ValidationRunner
```

**Server Deployment Architecture**

The server wraps Guard execution in Flask endpoints. Guards are defined in a configuration file and instantiated server-side. The server handles authentication, LLM calls, and validation, returning results to clients.

Sources: [README.md:172-206](), [guardrails/cli/server/__init__.py:1-2]()

## Error Handling and Messages

The CLI provides user-friendly error messages for common issues:

### Authentication Errors

**Token Expired:**
```
Your token has expired. Please run `guardrails configure` to update your token.
You can find a new token at https://hub.guardrailsai.com/keys
```
Source: [guardrails/cli/server/hub_client.py:19-21](), [guardrails/hub_token/token.py:10-12]()

**Token Invalid:**
```
Your token is invalid. Please run `guardrails configure` to update your token. 
The token is only required to install validators and run remote inference. 
It is not needed for local validation.
You can find a new token at https://hub.guardrailsai.com/keys
```
Source: [guardrails/cli/server/hub_client.py:22-25](), [guardrails/hub_token/token.py:13-15]()

### Configuration Error Handling

The `configure` command implements error handling at [guardrails/cli/configure.py:109-140]():

1. Wraps `save_configuration_file()` in try-except
2. Logs "Configuration saved" on success
3. Exits with code 1 on unexpected errors
4. Attempts authentication only if token provided
5. Catches `AuthenticationError` and logs without exit

Sources: [guardrails/cli/configure.py:109-141](), [guardrails/cli/server/hub_client.py:35-44]()

## Environment Variables

The CLI and server respect the following environment variables:

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `GR_VALIDATOR_HUB_SERVICE` | Hub API base URL | `https://hub.api.guardrailsai.com` | Override for testing/private hubs |
| `OPENAI_API_KEY` | OpenAI authentication | None | Passed through to LLM providers |

The Hub service URL is accessed at:
- [guardrails/cli/server/hub_client.py:27-29]()
- [guardrails/hub_token/token.py:35-37]()

Sources: [guardrails/cli/server/hub_client.py:27-29](), [guardrails/hub_token/token.py:35-37]()

## Remote Inference Settings

The `use_remote_inferencing` configuration flag controls whether validators execute locally or via Hub endpoints. The function [get_use_remote_inference()]() at [guardrails/remote_inference/remote_inference.py:6-25]() reads this setting from the RC instance:

- Returns `True` if explicitly enabled
- Returns `False` if explicitly disabled  
- Returns `None` if not configured
- Handles both string (`"true"`/`"false"`) and boolean values

Remote inference allows validators to execute on Guardrails Hub infrastructure rather than locally, useful for:
- Validators requiring GPU resources
- Validators with large model downloads
- Reducing local compute requirements

Sources: [guardrails/remote_inference/remote_inference.py:1-26](), [guardrails/cli/configure.py:70-76]()

## CLI Testing Patterns

The CLI test suite demonstrates testing approaches for command-line interfaces:

**Mocking Approach** ([tests/unit_tests/cli/test_configure.py:16-61]()):
- Patch `save_configuration_file()` to avoid filesystem I/O
- Patch `logger.info()` to verify output messages
- Patch `get_auth()` to avoid network calls
- Use `typer.prompt` patches for user input simulation
- Verify call counts and arguments with `assert_has_calls()`

**Test Runner Usage:**
```python
from guardrails.cli.guardrails import guardrails

result = runner.invoke(
    guardrails,
    ["configure"],
    input="y\n"  # Simulated user input
)
assert result.exit_code == 0
```

**File I/O Mocking** ([tests/unit_tests/cli/test_configure.py:63-103]()):
- Mock `expanduser()` to control home directory
- Mock `open()` with custom `MockFile` class
- Spy on `writelines()` to verify file contents
- Verify exact line format including line separators

Sources: [tests/unit_tests/cli/test_configure.py:1-103]()

---

# Page: CLI Commands Reference

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [guardrails/classes/__init__.py](guardrails/classes/__init__.py)
- [guardrails/classes/credentials.py](guardrails/classes/credentials.py)
- [guardrails/cli/configure.py](guardrails/cli/configure.py)
- [guardrails/cli/create.py](guardrails/cli/create.py)
- [guardrails/cli/hub/__init__.py](guardrails/cli/hub/__init__.py)
- [guardrails/cli/hub/create_validator.py](guardrails/cli/hub/create_validator.py)
- [guardrails/cli/hub/install.py](guardrails/cli/hub/install.py)
- [guardrails/cli/hub/list.py](guardrails/cli/hub/list.py)
- [guardrails/cli/hub/submit.py](guardrails/cli/hub/submit.py)
- [guardrails/cli/hub/template.py](guardrails/cli/hub/template.py)
- [guardrails/cli/hub/template_config.py.template](guardrails/cli/hub/template_config.py.template)
- [guardrails/cli/hub/uninstall.py](guardrails/cli/hub/uninstall.py)
- [guardrails/cli/hub/utils.py](guardrails/cli/hub/utils.py)
- [guardrails/cli/server/__init__.py](guardrails/cli/server/__init__.py)
- [guardrails/cli/server/hub_client.py](guardrails/cli/server/hub_client.py)
- [guardrails/cli/server/module_manifest.py](guardrails/cli/server/module_manifest.py)
- [guardrails/cli/validate.py](guardrails/cli/validate.py)
- [guardrails/hub_token/token.py](guardrails/hub_token/token.py)
- [guardrails/remote_inference/remote_inference.py](guardrails/remote_inference/remote_inference.py)
- [guardrails/types/on_fail.py](guardrails/types/on_fail.py)
- [server_ci/config.py](server_ci/config.py)
- [server_ci/guard-template.json](server_ci/guard-template.json)
- [tests/unit_tests/cli/hub/test_submit.py](tests/unit_tests/cli/hub/test_submit.py)
- [tests/unit_tests/cli/hub/test_uninstall.py](tests/unit_tests/cli/hub/test_uninstall.py)
- [tests/unit_tests/cli/test_configure.py](tests/unit_tests/cli/test_configure.py)

</details>



This page documents the Guardrails command-line interface (CLI) tools, which provide functionality for configuring the system, managing validators, creating guard configurations, and running the Guardrails server. For information about configuration options and environment variables, see [Configuration Options](#4.2).

## Overview

The Guardrails CLI offers a suite of commands for interacting with the Guardrails system without writing code. These commands enable users to configure their environment, manage validators from the Guardrails Hub, create guard configurations, and run validation servers.

CLI Command Structure
```mermaid
flowchart TD
    CLI["guardrails CLI entry"] --> configure_cmd["configure"]
    CLI --> create_cmd["create"]
    CLI --> hub_cmd["hub_command"]
    CLI --> start_cmd["start"]
    CLI --> validate_cmd["validate"]
    CLI --> watch_cmd["watch"]
    
    hub_cmd --> install_cmd["@hub_command.command('install')"]
    hub_cmd --> uninstall_cmd["@hub_command.command('uninstall')"]
    hub_cmd --> list_cmd["@hub_command.command('list')"]
    hub_cmd --> create_validator_cmd["@hub_command.command('create-validator')"]
    hub_cmd --> submit_cmd["@hub_command.command('submit')"]
    
    configure_cmd --> rc_file["~/.guardrailsrc"]
    create_cmd --> config_py["config.py Guard instances"]
    start_cmd --> server["GuardrailsServer"]
    validate_cmd --> validate_llm_output["validate_llm_output()"]
    
    install_cmd --> ValidatorPackageService["ValidatorPackageService"]
    uninstall_cmd --> pip_uninstall["pip subprocess"]
    list_cmd --> hub_init["guardrails/hub/__init__.py"]
    create_validator_cmd --> validator_template["validator_template"]
    submit_cmd --> post_validator_submit["post_validator_submit()"]
```

Sources: [docs/cli.md:1-201](), [guardrails/cli/hub/create_validator.py:150-205](), [guardrails/cli/validate.py:11-16](), [guardrails/cli/hub/submit.py:14-32](), [guardrails/cli/hub/list.py:9-32]()

## Configuration Commands

### `guardrails configure`

The `configure` command sets up your Guardrails environment with necessary settings and API keys.

**Usage:**
```bash
guardrails configure [OPTIONS]
```

**Options:**
- `--enable-metrics/--disable-metrics`: Toggle anonymous metrics collection
- `--token TEXT`: API Key for Guardrails (if not provided, you'll be prompted)
- `--enable-remote-inferencing/--disable-remote-inferencing`: Opt in/out of remote inferencing
- `--clear-token`: Clear the existing token from the configuration file

This command creates or updates the `~/.guardrailsrc` file with your settings.

**Example:**
```bash
guardrails configure --token your_api_key_here
```

Sources: [docs/cli.md:22-37](), [docs/faq.md:5-19](), [docs/getting_started/quickstart.md:22-36]()

## Guard Management Commands

### `guardrails create`

Creates a guard configuration file with specified validators.

**Usage:**
```bash
guardrails create [OPTIONS]
```

**Options:**
- `--validators TEXT`: A comma-separated list of validator hub URIs
- `--guard-name TEXT`: The name of the guard to define in the file
- `--filepath TEXT`: The path to which the configuration file should be saved (default: `config.py`)
- `--template TEXT`: Specify a template to base the configuration on
- `--install-local-models/--no-install-local-models`: Toggle installation of local models
- `--dry-run`: Print out the validators to be installed without making any changes

```mermaid
flowchart TD
    A["guardrails create"] --> B{"Template provided?"}
    B -->|Yes| C["Get template from Hub or file"]
    B -->|No| D{"Validators provided?"}
    
    C --> E["Extract validators from template"]
    E --> F["Install validators"]
    
    D -->|Yes| G["Parse validator list"]
    D -->|No| H["Show error & exit"]
    
    G --> I["Install validators"]
    
    F --> J["Generate config from template"]
    I --> K["Generate standard config"]
    
    J --> L["Write config to file"]
    K --> L
    
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    classDef decision fill:#fff,stroke:#333,stroke-width:1px,shape:diamond;
    classDef terminal fill:#fff,stroke:#333,stroke-width:1px,shape:stadium;
    
    class A,C,E,F,G,I,J,K,L process;
    class B,D decision;
    class H terminal;
```

**Example:**
```bash
# Create config with specific validators
guardrails create --validators hub://guardrails/regex_match,hub://guardrails/valid_length --guard-name my_guard

# Create config from a template
guardrails create --template hub:template://guardrails/chatbot
```

The command generates a Python file with guard configurations that can be used with the Guardrails server.

Sources: [guardrails/cli/create.py:1-237](), [docs/cli.md:38-52](), [docs/getting_started/guardrails_server.md:31-56]()

### `guardrails start`

Starts the Guardrails server using a specified configuration file.

**Usage:**
```bash
guardrails start [OPTIONS]
```

**Options:**
- `--env TEXT`: An env file to load environment variables from
- `--config TEXT`: A config file to load Guards from
- `--port INTEGER`: The port to run the server on (default: 8000)

**Example:**
```bash
export OPENAI_API_KEY=your_openai_api_key
guardrails start --config config.py
```

This command starts a server with OpenAI SDK-compatible endpoints at `http://localhost:8000/guards/{guard_name}/openai/v1/`.

Sources: [docs/cli.md:153-166](), [docs/getting_started/guardrails_server.md:54-62](), [server_ci/entry.sh:1-10]()

### `guardrails validate`

Validates the output of an LLM against a RAIL specification.

**Usage:**
```bash
guardrails validate [OPTIONS] RAIL LLM_OUTPUT
```

**Arguments:**
- `RAIL`: Path to the rail spec
- `LLM_OUTPUT`: String of LLM output to validate

**Options:**
- `--out TEXT`: Path to the compiled output directory (default: `.rail_output`)

**Example:**
```bash
guardrails validate my_spec.rail "This is the LLM output to validate"
```

Sources: [guardrails/cli/validate.py:1-42](), [docs/cli.md:168-186]()

## Validator Hub Commands

The `guardrails hub` subcommand provides tools for managing validators from the Guardrails Hub.

### `guardrails hub install`

Installs a validator from the Guardrails Hub.

**Usage:**
```bash
guardrails hub install [OPTIONS] PACKAGE_URI
```

**Arguments:**
- `PACKAGE_URI`: URI to the package to install (e.g., `hub://guardrails/regex_match`)

**Options:**
- `--install-local-models/--no-install-local-models`: Toggle installation of local models
- `--quiet`: Run the command in quiet mode to reduce output verbosity

**Example:**
```bash
guardrails hub install hub://guardrails/detect_pii
```

Sources: [docs/cli.md:97-113](), [docs/getting_started/quickstart.md:45-50]()

### `guardrails hub uninstall`

Uninstalls a validator from the Guardrails Hub.

**Usage:**
```bash
guardrails hub uninstall [OPTIONS] PACKAGE_URI
```

**Arguments:**
- `PACKAGE_URI`: URI to the package to uninstall (e.g., `hub://guardrails/regex_match`)

**Example:**
```bash
guardrails hub uninstall hub://guardrails/detect_pii
```

The command performs the following steps:
1. Validates the URI format
2. Fetches the validator manifest
3. Uninstalls the package using pip
4. Cleans up references in the hub's `__init__.py` file

Sources: [guardrails/cli/hub/uninstall.py:1-105](), [tests/unit_tests/cli/hub/test_uninstall.py:1-105](), [docs/cli.md:135-151]()

### `guardrails hub list`

Lists all installed validators.

**Usage:**
```bash
guardrails hub list
```

**Example output:**
```
Installed Validators:
- RegexMatch
- ValidLength
- DetectPII
```

Sources: [guardrails/cli/hub/list.py:1-32](), [tests/unit_tests/cli/hub/test_list.py:1-53](), [docs/cli.md:56-74]()

### `guardrails hub create-validator`

Creates a template for a new validator.

**Usage:**
```bash
guardrails hub create-validator [OPTIONS] NAME [FILEPATH]
```

**Arguments:**
- `NAME`: The name for your validator
- `FILEPATH`: The location to write your validator template to (default: `./{validator_name}.py`)

**Example:**
```bash
guardrails hub create-validator custom_validator
```

This generates a Python file with a template for implementing a validator, including docstrings, validation logic placeholder, and test cases.

Sources: [guardrails/cli/hub/create_validator.py:1-205](), [docs/cli.md:75-96]()

### `guardrails hub submit`

Submits a validator to the Guardrails AI team for review and publishing.

**Usage:**
```bash
guardrails hub submit [OPTIONS] PACKAGE_NAME [FILEPATH]
```

**Arguments:**
- `PACKAGE_NAME`: The package name for your validator
- `FILEPATH`: The location to your validator file (default: `./{package_name}.py`)

**Example:**
```bash
guardrails hub submit custom_validator
```

Sources: [guardrails/cli/hub/submit.py:1-56](), [tests/unit_tests/cli/hub/test_submit.py:1-39](), [docs/cli.md:115-134]()

## Validator Management Workflow

```mermaid
flowchart LR
    A["Developer"] --> B["hub create-validator"]
    B --> C["Implement Validator"]
    C --> D["hub submit"]
    D --> E["Guardrails Hub Review"]
    
    F["User"] --> G["hub install"]
    E --> G
    
    G --> H["Use in Guards"]
    H --> I["hub list"]
    H --> J["hub uninstall"]
    
    subgraph "Developer Workflow"
    A
    B
    C
    D
    E
    end
    
    subgraph "User Workflow"
    F
    G
    H
    I
    J
    end
```

Sources: [guardrails/cli/hub/__init__.py:1-7](), [docs/cli.md:54-151]()

## Utility Commands

### `guardrails watch`

Watches and displays the Guardrails log file.

**Usage:**
```bash
guardrails watch [OPTIONS]
```

**Options:**
- `--plain/--no-plain`: Do not use any rich formatting (default: no-plain)
- `--num-lines INTEGER`: Print the last n most recent lines (default: 0, all history)
- `--follow/--no-follow`: Continuously read the last output commands (default: follow)
- `--log-path-override TEXT`: Specify a path to the log output file

Sources: [docs/cli.md:188-201]()

## CLI Components and System Integration

```mermaid
classDiagram
    class GuardrailsCLI {
        configure()
        create()
        validate()
        start()
        watch()
    }
    
    class HubCLI {
        install()
        uninstall()
        list()
        create_validator()
        submit()
    }
    
    class Guard {
        validators: List
        validator_map: Dict
        for_rail(rail_file)
        for_rail_string(rail_string)
        for_pydantic(output_class)
        __call__(llm_api, prompt_params, messages)
    }
    
    class ValidatorPackageService {
        get_site_packages_location()
        get_import_path_from_validator_id()
        get_normalized_package_name()
    }
    
    class HubClient {
        get_validator_manifest()
        post_validator_submit()
    }
    
    class OnFailAction {
        REASK
        FIX
        FILTER
        REFRAIN
        NOOP
        EXCEPTION
        FIX_REASK
        CUSTOM
    }
    
    GuardrailsCLI --> HubCLI: contains
    GuardrailsCLI --> Guard: creates/uses
    HubCLI --> ValidatorPackageService: uses
    HubCLI --> HubClient: calls
    Guard --> OnFailAction: configures
```

Sources: [guardrails/cli/create.py:1-237](), [guardrails/cli/hub/uninstall.py:1-105](), [guardrails/cli/hub/utils.py:1-166](), [guardrails/types/on_fail.py:1-46]()

## Example Usage: Creating and Running a Guardrails Server

The following example demonstrates how to use the CLI to create a guard with a validator, and then run a Guardrails server:

1. Configure Guardrails with your API key:
   ```bash
   guardrails configure
   ```

2. Create a guard configuration with the GibberishText validator:
   ```bash
   guardrails create --validators hub://guardrails/gibberish_text --guard-name gibberish_guard
   ```

3. Edit the generated `config.py` file to configure the validator:
   ```python
   from guardrails import Guard
   from guardrails.hub import GibberishText
   guard = Guard(name='gibberish_guard')
   guard.use(GibberishText(on_fail='exception'))
   ```

4. Start the Guardrails server:
   ```bash
   export OPENAI_API_KEY=your_openai_api_key
   guardrails start --config config.py
   ```

5. Use the guard via the OpenAI SDK-compatible endpoint:
   ```python
   from openai import OpenAI
   
   client = OpenAI(
     base_url='http://127.0.0.1:8000/guards/gibberish_guard/openai/v1',
   )
   
   response = client.chat.completions.create(
       model="gpt-3.5-turbo",
       messages=[{"role": "user", "content": "Write a detailed explanation"}]
   )
   
   print(response.choices[0].message.content)
   print(response.guardrails['validation_passed'])
   ```

Sources: [docs/getting_started/guardrails_server.md:14-155](), [server_ci/tests/test_server.py:1-152]()

## Troubleshooting

### Authentication Issues

If you encounter "Unauthorized" errors when installing validators:

1. Generate a new API key from [Guardrails Hub](https://hub.guardrailsai.com/keys)
2. Configure the CLI with the new key:
   ```bash
   guardrails configure
   ```
   Or with direct token:
   ```bash
   guardrails configure --token <your_token>
   ```

### Windows PowerShell Issues

When using Windows PowerShell, paste tokens by right-clicking instead of using `CTRL+V` to avoid caret character issues.

Sources: [docs/faq.md:3-19](), [docs/faq.md:102-109]()

### Python distutils Error

If you encounter errors related to distutils when installing validators on Python 3.11 or below:

```bash
export SETUPTOOLS_USE_DISTUTILS="stdlib"
```

Sources: [docs/faq.md:133-153]()

### Getting Help

For more assistance:
- Join the [Discord server](https://discord.gg/U9RKkZSBgx)
- Open an issue on [GitHub](https://github.com/guardrails-ai/guardrails/issues/new)

Sources: [docs/faq.md:127-132](), [docs/getting_started/help.md:1-4]()

---

# Page: Configuration and Authentication

# Configuration and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/classes/__init__.py](guardrails/classes/__init__.py)
- [guardrails/classes/credentials.py](guardrails/classes/credentials.py)
- [guardrails/cli/configure.py](guardrails/cli/configure.py)
- [guardrails/cli/server/__init__.py](guardrails/cli/server/__init__.py)
- [guardrails/cli/server/hub_client.py](guardrails/cli/server/hub_client.py)
- [guardrails/cli/server/module_manifest.py](guardrails/cli/server/module_manifest.py)
- [guardrails/hub_token/token.py](guardrails/hub_token/token.py)
- [guardrails/remote_inference/remote_inference.py](guardrails/remote_inference/remote_inference.py)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)
- [tests/unit_tests/cli/test_configure.py](tests/unit_tests/cli/test_configure.py)

</details>



This document describes the configuration system in guardrails-ai, including the `.guardrailsrc` configuration file, the `guardrails configure` command, API key management, and authentication with the Guardrails Hub. For details on other CLI commands, see [CLI Commands](#5.1). For information on server-specific configuration, see [Guardrails Server](#5.3).

## Overview

Guardrails uses a configuration file located at `~/.guardrailsrc` to store user settings, authentication tokens, and feature flags. The configuration system consists of three main components:

1. **Configuration File** - A simple key-value file stored in the user's home directory
2. **RC Class** - A runtime configuration class that loads and provides access to settings
3. **Authentication System** - JWT token validation for accessing the Guardrails Hub

The `guardrails configure` command provides an interactive workflow for setting up the configuration file and authenticating with the Hub.

## Configuration File Format

The `.guardrailsrc` file is a plain text file stored in the user's home directory at `~/.guardrailsrc`. It uses a simple key-value format with one setting per line.

### File Structure

```
id=<unique-uuid>
token=<jwt-token>
enable_metrics=<true|false>
use_remote_inferencing=<true|false>
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `id` | UUID | Auto-generated | Unique anonymous user identifier for telemetry |
| `token` | String | Empty string | JWT authentication token for Guardrails Hub |
| `enable_metrics` | Boolean | `true` | Enables anonymous metrics collection |
| `use_remote_inferencing` | Boolean | `true` | Enables remote validator execution via Hub |

**Sources:** [guardrails/cli/configure.py:22-44]()

### Configuration File Creation

The configuration file is created or updated by the `save_configuration_file` function, which:

1. Generates a unique UUID for the `id` field if creating a new file
2. Writes configuration values in key=value format
3. Applies line separators appropriate to the operating system
4. Re-initializes the settings singleton to load the new configuration

```mermaid
flowchart TD
    save["save_configuration_file(token, enable_metrics, use_remote_inferencing)"]
    expand["expanduser('~')"]
    join["os.path.join(home, '.guardrailsrc')"]
    uuid["str(uuid.uuid4())"]
    open["open(guardrails_rc, 'w', encoding='utf-8')"]
    writelines["rc_file.writelines(lines)"]
    close["rc_file.close()"]
    init["settings._initialize()"]
    
    save --> expand
    save --> uuid
    expand --> join
    join --> open
    uuid --> writelines
    open --> writelines
    writelines --> close
    close --> init
    
    writelines --> line1["id={uuid}{os.linesep}"]
    writelines --> line2["token={token}{os.linesep}"]
    writelines --> line3["enable_metrics={bool}{os.linesep}"]
    writelines --> line4["use_remote_inferencing={bool}"]
```

**Diagram: Configuration File Creation Process**
</thinking>

**Sources:** [guardrails/cli/configure.py:22-47]()

**Sources:** [guardrails/cli/configure.py:22-47]()

## The guardrails configure Command

The `guardrails configure` command provides an interactive setup workflow for configuring Guardrails and authenticating with the Hub.

### Command Syntax

```bash
guardrails configure [OPTIONS]
```

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--enable-metrics/--disable-metrics` | Boolean | `true` | Enable or disable anonymous metrics reporting |
| `--token TEXT` | String | None (prompts) | API key for Guardrails Hub |
| `--enable-remote-inferencing/--disable-remote-inferencing` | Boolean | `true` | Enable or disable remote validator execution |
| `--clear-token` | Flag | `false` | Clear the existing token from configuration |

**Sources:** [guardrails/cli/configure.py:57-82]()

### Interactive Configuration Workflow

```mermaid
flowchart LR
    start["@guardrails.command() configure()"]
    check["settings.rc.exists()"]
    get_token["_get_default_token()"]
    prompt_metrics["typer.Option(enable_metrics)"]
    show_last4["console.print(last4)"]
    prompt_token["typer.prompt('API Key')"]
    prompt_remote["typer.Option(remote_inferencing)"]
    save["save_configuration_file(token, enable_metrics, remote_inferencing)"]
    validate["get_auth()"]
    success["logger.log(SUCCESS)"]
    skip_auth["logger.info('Skipping authentication')"]
    
    start --> check
    check --> get_token
    get_token --> prompt_metrics
    prompt_metrics --> show_last4
    show_last4 --> prompt_token
    prompt_token --> prompt_remote
    prompt_remote --> save
    save --> |"token != '' and token is not None"| validate
    save --> |"token == '' or None"| skip_auth
    validate --> success
```

**Diagram: Interactive Configuration Flow**

**Sources:** [guardrails/cli/configure.py:57-141]()

The configure command follows this workflow:

1. **Check for Existing Configuration** - Loads the current `.guardrailsrc` if it exists and displays the last 4 characters of the existing token
2. **Prompt for Metrics** - Asks whether to enable anonymous metrics collection
3. **Prompt for API Key** - Requests the Guardrails Hub API key, with an option to keep the existing token
4. **Prompt for Remote Inferencing** - Asks whether to enable remote validator execution
5. **Save Configuration** - Writes settings to `~/.guardrailsrc`
6. **Validate Credentials** - If a token is provided, validates it against the Hub API

**Sources:** [guardrails/cli/configure.py:57-141]()

### Token Management

The command provides two token management workflows:

**Updating a Token:**
```bash
guardrails configure --token <new-token>
```

**Clearing a Token:**
```bash
guardrails configure --clear-token
```

When clearing a token, authentication is skipped, but other configuration options (metrics, remote inferencing) are still saved.

**Sources:** [guardrails/cli/configure.py:77-82](), [guardrails/cli/configure.py:118-140]()

### Authentication Messages

After saving the configuration, the command attempts to authenticate with the Hub and displays appropriate messages:

**Success Message:**
```
Login successful.

Get started by installing our RegexMatch validator:
https://hub.guardrailsai.com/validator/guardrails_ai/regex_match

You can install it by running:
guardrails hub install hub://guardrails/regex_match

Find more validators at https://hub.guardrailsai.com
```

**Error Handling:**
- Invalid or expired tokens trigger `AuthenticationError`
- Configuration is still saved even if authentication fails
- Users are directed to https://hub.guardrailsai.com/keys to obtain a new token

**Sources:** [guardrails/cli/configure.py:118-140]()

## RC Class and Configuration Loading

The `RC` class (Runtime Configuration) is the programmatic interface for accessing configuration settings throughout the codebase.

### RC Class Structure

```mermaid
classDiagram
    class RC {
        +Optional~str~ id
        +Optional~str~ token
        +Optional~bool~ enable_metrics
        +Optional~bool~ use_remote_inferencing
        +from_dict(dict) RC$
        +load(logger) RC$
        +exists() bool$
    }
    
    class Settings {
        +RC rc
        +_initialize() void
    }
    
    class Credentials {
        <<deprecated>>
        +Optional~bool~ no_metrics
        +from_rc_file() Credentials$
    }
    
    RC <|-- Credentials
    Settings --> RC : contains
```

**Diagram: Configuration Class Hierarchy**

**Sources:** [guardrails/classes/rc.py](), [guardrails/classes/credentials.py:12-46]()

### Configuration Loading

The RC class provides static methods for loading configuration:

**`RC.load(logger)`** - Loads configuration from `~/.guardrailsrc`:
1. Expands `~` to the user's home directory
2. Opens `~/.guardrailsrc` for reading
3. Parses key=value pairs into a dictionary
4. Handles backward compatibility for deprecated `no_metrics` setting
5. Returns an `RC` instance

**`RC.exists()`** - Checks if the configuration file exists

**`RC.from_dict(dict)`** - Creates an RC instance from a dictionary of configuration values

**Sources:** [tests/unit_tests/classes/test_rc.py:6-76]()

### Settings Singleton

The `settings` singleton in `guardrails.settings` provides global access to configuration throughout the codebase:

```python
from guardrails.settings import settings

# Access configuration
token = settings.rc.token
enable_metrics = settings.rc.enable_metrics
use_remote_inferencing = settings.rc.use_remote_inferencing
user_id = settings.rc.id
```

**Initialization Behavior:**
- The `settings` singleton is initialized automatically when the `guardrails.settings` module is imported
- The `_initialize()` method reloads configuration from `~/.guardrailsrc` after changes
- This method is called by `save_configuration_file()` to ensure the singleton reflects the updated configuration
- Multiple subsystems access `settings.rc` for authentication tokens, telemetry settings, and remote inference flags

**Usage Throughout Codebase:**
- Hub client operations: `get_jwt_token(settings.rc)` [guardrails/cli/server/hub_client.py:106]()
- Configure command: `settings.rc.exists()`, `settings.rc.token` [guardrails/cli/configure.py:84-86]()
- Remote inference: `get_use_remote_inference(settings.rc)` [guardrails/remote_inference/remote_inference.py:6-26]()

**Sources:** [guardrails/cli/configure.py:9](), [guardrails/cli/configure.py:46](), [guardrails/cli/server/hub_client.py:12]()

### Deprecated Credentials Class

The `Credentials` class is deprecated and will be removed in version 0.6.x. It extends `RC` and adds a `no_metrics` field for backward compatibility. New code should use `RC` directly.

**Sources:** [guardrails/classes/credentials.py:12-46]()

## Authentication and JWT Token Validation

Authentication with the Guardrails Hub uses JWT (JSON Web Token) tokens. The system validates tokens before making API requests to ensure they are valid and not expired.

### JWT Token Validation Flow

```mermaid
flowchart TD
    start["get_jwt_token(rc: RC)"]
    get_token["token = rc.token"]
    check_exists{"if token:"}
    decode["jwt.decode(token, options={'verify_signature': False, 'verify_exp': True})"]
    valid["return token"]
    expired["ExpiredSignatureError"]
    invalid["DecodeError"]
    expired_error["raise ExpiredTokenError(TOKEN_EXPIRED_MESSAGE)"]
    invalid_error["raise InvalidTokenError(TOKEN_INVALID_MESSAGE)"]
    return_token["return token"]
    
    start --> get_token
    get_token --> check_exists
    check_exists -->|"True"| decode
    check_exists -->|"False"| return_token
    decode -->|"Success"| valid
    decode -->|"Exception"| expired
    decode -->|"Exception"| invalid
    expired --> expired_error
    invalid --> invalid_error
```

**Diagram: JWT Token Validation**

**Sources:** [guardrails/cli/server/hub_client.py:91-103](), [guardrails/hub_token/token.py:40-52]()

**Sources:** [guardrails/cli/server/hub_client.py:91-103](), [guardrails/hub_token/token.py:40-52]()

### Token Validation Function

The `get_jwt_token` function performs token validation:

```python
def get_jwt_token(rc: RC) -> Optional[str]:
    token = rc.token
    if token:
        try:
            jwt.decode(token, options={"verify_signature": False, "verify_exp": True})
        except ExpiredSignatureError:
            raise ExpiredTokenError(TOKEN_EXPIRED_MESSAGE)
        except DecodeError:
            raise InvalidTokenError(TOKEN_INVALID_MESSAGE)
    return token
```

The function:
1. Retrieves the token from the RC instance
2. Decodes the JWT without signature verification (signature is verified server-side)
3. Checks the expiration time (`exp` claim)
4. Raises `ExpiredTokenError` if the token has expired
5. Raises `InvalidTokenError` if the token is malformed
6. Returns the valid token or `None` if no token exists

**Sources:** [guardrails/cli/server/hub_client.py:91-103](), [guardrails/hub_token/token.py:40-52]()

### Authentication Exceptions

| Exception | Raised When | Message |
|-----------|-------------|---------|
| `ExpiredTokenError` | JWT expiration time has passed | "Your token has expired. Please run `guardrails configure` to update your token." |
| `InvalidTokenError` | JWT format is invalid | "Your token is invalid. Please run `guardrails configure` to update your token." |
| `AuthenticationError` | Hub API authentication fails | "Failed to authenticate!" |

All error messages direct users to obtain a new token at https://hub.guardrailsai.com/keys.

**Sources:** [guardrails/cli/server/hub_client.py:17-26](), [guardrails/hub_token/token.py:8-16]()

### Hub API Authentication

The `get_auth` function validates credentials against the Hub API:

```mermaid
sequenceDiagram
    participant Client as configure command
    participant JWT as get_jwt_token(settings.rc)
    participant Fetch as fetch(auth_url, token, rc.id)
    participant API as VALIDATOR_HUB_SERVICE/auth
    
    Client->>JWT: Validate token
    JWT->>JWT: jwt.decode() with verify_exp
    JWT-->>Client: Return valid token or raise Error
    Client->>Fetch: GET request with headers
    Fetch->>API: GET /auth<br/>Authorization: Bearer token<br/>x-anonymous-user-id: rc.id<br/>x-guardrails-version: VERSION
    API-->>Fetch: 200 OK or 401/error
    Fetch-->>Client: response body or HttpError
    Client->>Client: raise AuthenticationError if not ok
```

**Diagram: Hub Authentication Flow**

**Sources:** [guardrails/cli/server/hub_client.py:52-78](), [guardrails/cli/server/hub_client.py:165-180]()

The authentication process:

1. **Token Validation** - Validates the JWT token locally using `get_jwt_token`
2. **API Request** - Sends a GET request to `{VALIDATOR_HUB_SERVICE}/auth` with the token in the Authorization header
3. **Response Handling** - Raises `AuthenticationError` if the response is not successful

**Sources:** [guardrails/cli/server/hub_client.py:165-180]()

### Hub API Headers

All Hub API requests include the following headers:

| Header | Value | Purpose |
|--------|-------|---------|
| `Authorization` | `Bearer <token>` | JWT authentication |
| `x-anonymous-user-id` | `{rc.id}` | Anonymous user tracking for telemetry |
| `x-guardrails-version` | `{GUARDRAILS_VERSION}` | Version compatibility checking |

**Sources:** [guardrails/cli/server/hub_client.py:56-60]()

## Configuration Settings

### enable_metrics

Controls anonymous metrics collection for usage analytics.

**Type:** Boolean (default: `true`)

**Behavior:**
- When enabled, Guardrails collects anonymous usage metrics via OpenTelemetry
- Metrics include validator usage, execution patterns, and system telemetry
- No personally identifiable information is collected
- Uses the anonymous `id` from `.guardrailsrc` for tracking

**Configuration:**
```bash
guardrails configure --enable-metrics
guardrails configure --disable-metrics
```

**Programmatic Access:**
```python
from guardrails.settings import settings
if settings.rc.enable_metrics:
    # Metrics collection is enabled
```

**Sources:** [guardrails/cli/configure.py:59-64]()

### use_remote_inferencing

Controls whether validators can execute on remote infrastructure hosted by Guardrails Hub.

**Type:** Boolean (default: `true`)

**Behavior:**
- When enabled, validators can be executed remotely via the Hub API
- Requires a valid authentication token
- Reduces local compute requirements for complex validators
- May introduce network latency

**Configuration:**
```bash
guardrails configure --enable-remote-inferencing
guardrails configure --disable-remote-inferencing
```

**Programmatic Access:**
```python
from guardrails.remote_inference.remote_inference import get_use_remote_inference
from guardrails.settings import settings

use_remote = get_use_remote_inference(settings.rc)
```

**Sources:** [guardrails/cli/configure.py:70-76](), [guardrails/remote_inference/remote_inference.py:6-26]()

### Backward Compatibility

The system maintains backward compatibility with the deprecated `no_metrics` setting:

- When loading configuration, `no_metrics=true` is converted to `enable_metrics=false`
- When loading configuration, `no_metrics=false` is converted to `enable_metrics=true`
- The `Credentials` class provides a `no_metrics` field that mirrors the inverse of `enable_metrics`

**Sources:** [tests/unit_tests/classes/test_rc.py:39-76](), [guardrails/classes/credentials.py:9]()

## Environment Variables

The Guardrails Hub service URL can be overridden via environment variable:

**`GR_VALIDATOR_HUB_SERVICE`**
- **Default:** `https://hub.api.guardrailsai.com`
- **Purpose:** Allows pointing to alternate Hub instances for development or testing
- **Defined in:** [guardrails/cli/server/hub_client.py:27-29](), [guardrails/hub_token/token.py:35-37]()
- **Used by:** `fetch()`, `fetch_module_manifest()`, `fetch_template()`, `get_auth()`, `post_validator_submit()`

**Usage:**
```bash
export GR_VALIDATOR_HUB_SERVICE=https://dev.hub.api.guardrailsai.com
guardrails configure
```

The `VALIDATOR_HUB_SERVICE` constant is read using `os.getenv()` and defaults to the production Hub URL if not set.

**Sources:** [guardrails/cli/server/hub_client.py:27-29](), [guardrails/hub_token/token.py:35-37]()

## Integration Points

The configuration and authentication system is used throughout the codebase:

```mermaid
graph TD
    RCFile["~/.guardrailsrc<br/>Plain text file"]
    RCClass["RC.load()<br/>guardrails.classes.rc"]
    Settings["settings.rc<br/>guardrails.settings"]
    
    Configure["configure()<br/>guardrails/cli/configure.py"]
    SaveConfig["save_configuration_file()<br/>Writes to ~/.guardrailsrc"]
    Initialize["settings._initialize()<br/>Reloads RC"]
    
    HubClient["fetch_module_manifest()<br/>guardrails/cli/server/hub_client.py:80-89"]
    GetJWT["get_jwt_token(rc)<br/>hub_client.py:91-103"]
    FetchAPI["fetch(url, token, id)<br/>hub_client.py:52-78"]
    
    RemoteInf["get_use_remote_inference(rc)<br/>remote_inference.py:6-26"]
    
    RCFile --> RCClass
    RCClass --> Settings
    Configure --> SaveConfig
    SaveConfig --> RCFile
    SaveConfig --> Initialize
    Initialize --> Settings
    
    Settings --> HubClient
    HubClient --> GetJWT
    GetJWT --> FetchAPI
    
    Settings --> RemoteInf
    
    GetJWT -.->|"Uses rc.token"| Settings
    FetchAPI -.->|"Uses rc.id"| Settings
    RemoteInf -.->|"Uses rc.use_remote_inferencing"| Settings
```

**Diagram: Configuration System Integration**

**Sources:** [guardrails/cli/configure.py:22-47](), [guardrails/cli/server/hub_client.py:52-110](), [guardrails/remote_inference/remote_inference.py:6-26]()

**Key Integration Points:**

1. **Hub Client** - Uses tokens for all Hub API requests ([guardrails/cli/server/hub_client.py:52-78]())
2. **Validator Installation** - Requires authentication to download validators ([guardrails/cli/server/hub_client.py:105-110]())
3. **Telemetry** - Respects `enable_metrics` setting for usage tracking
4. **Remote Inferencing** - Checks `use_remote_inferencing` setting before offloading execution ([guardrails/remote_inference/remote_inference.py:6-26]())

**Sources:** [guardrails/cli/server/hub_client.py:52-110](), [guardrails/remote_inference/remote_inference.py:6-26]()

---

# Page: Guardrails Server Deployment

# Guardrails Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)

</details>



The Guardrails Server enables deployment of Guardrails validation as a standalone service with OpenAI-compatible API endpoints. This allows teams to centralize validation logic, support multiple programming languages, and scale validation independently from application code.

This document covers server deployment, configuration, and client integration. For information about creating Guards and validators, see [Core Validation System](#2). For CLI command details, see [CLI Commands](#4.1).

## Architecture Overview

The Guardrails Server transforms locally-defined Guards into HTTP API endpoints that can be consumed by any OpenAI-compatible client. The server loads Guard configurations on startup and exposes them through both native Guardrails endpoints and OpenAI-compatible interfaces.

### Server Components

```mermaid
graph TB
    subgraph "Client Applications"
        OpenAIClient["OpenAI SDK Client"]
        GuardClient["Guardrails Guard Client"]
        CustomClient["Custom HTTP Client"]
    end
    
    subgraph "Guardrails Server"
        ServerApp["guardrails_api.app"]
        OpenAIEndpoints["/guards/{guard_name}/openai/v1/*"]
        NativeEndpoints["/guards/{guard_name}/validate"]
        GuardLoader["Guard Configuration Loader"]
    end
    
    subgraph "Configuration Layer"
        ConfigPy["config.py"]
        GuardInstances["Guard Instances"]
        ValidatorHub["Installed Hub Validators"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        LocalModels["Local Models"]
    end
    
    OpenAIClient --> OpenAIEndpoints
    GuardClient --> NativeEndpoints
    CustomClient --> OpenAIEndpoints
    
    OpenAIEndpoints --> GuardLoader
    NativeEndpoints --> GuardLoader
    GuardLoader --> GuardInstances
    
    ConfigPy --> GuardInstances
    ValidatorHub --> GuardInstances
    
    GuardInstances --> OpenAI
    GuardInstances --> Anthropic
    GuardInstances --> LocalModels
```

Sources: [docs/getting_started/guardrails_server.md:1-158](), [server_ci/tests/test_server.py:1-152](), [guardrails/cli/create.py:1-237]()

## Server Deployment

### Starting the Server

The server is started using the `guardrails start` command, which launches a web server that loads Guard configurations and exposes validation endpoints.

```bash
guardrails start --config config.py --port 8000
```

The `start` command accepts several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--config` | Path to configuration file containing Guard definitions | None (required) |
| `--port` | Port number for the server | 8000 |
| `--env` | Environment file for loading variables | None |

Sources: [docs/cli.md:153-167]()

### Configuration File Structure

Guard configurations are defined in Python files that instantiate `Guard` objects. The server loads these configurations on startup to create the available validation endpoints.

```python
# Example config.py structure
from guardrails import Guard
from guardrails.hub import GibberishText, ValidLength

# Define individual guards
gibberish_guard = Guard(name='gibberish_guard')
gibberish_guard.use(GibberishText(on_fail='exception'))

length_guard = Guard().use_many(
    ValidLength(min=1, max=100),
    GibberishText()
)
```

Sources: [docs/getting_started/guardrails_server.md:47-52](), [server_ci/config.py:1-15]()

### Template-Based Configuration

Guards can be created from JSON templates using the `guardrails create` command with the `--template` parameter. This approach supports standardized Guard definitions and easier deployment workflows.

```mermaid
sequenceDiagram
    participant CLI as "guardrails create"
    participant Template as "Guard Template JSON"
    participant HubClient as "Hub Client"
    participant ConfigGen as "Config Generator"
    participant ConfigFile as "config.py"
    
    CLI->>Template: Load template specification
    Template->>HubClient: Extract validator dependencies
    HubClient->>CLI: Install required validators
    CLI->>ConfigGen: Generate configuration code
    ConfigGen->>ConfigFile: Write Guard instantiation
    ConfigFile->>CLI: Configuration ready for server
```

The template structure defines guards with their validators and configurations:

```json
{
    "guards": [
        {
            "id": "test-guard",
            "name": "test-guard", 
            "validators": [
                {
                    "id": "guardrails/two_words",
                    "on": "$",
                    "onFail": "fix"
                }
            ]
        }
    ]
}
```

Sources: [guardrails/cli/create.py:54-68](), [server_ci/guard-template.json:1-19](), [guardrails/cli/hub/template.py:7-27]()

### Production Deployment

For production deployment, the server runs under a WSGI server like Gunicorn with multiple workers and threads for concurrent request handling.

```bash
gunicorn \
    --workers 3 \
    --threads 2 \
    --bind 0.0.0.0:8000 \
    --worker-class gthread \
    --timeout 30 \
    --keep-alive 20 \
    --preload \
    --graceful-timeout 60 \
    "guardrails_api.app:create_app()"
```

Sources: [server_ci/entry.sh:1-10](), [server_ci/Dockerfile:1-56]()

## Client Integration

### OpenAI SDK Integration

The primary integration method uses OpenAI SDK clients pointed at Guardrails server endpoints. This approach provides seamless validation without changing existing OpenAI client code.

```python
from openai import OpenAI

client = OpenAI(
    base_url='http://127.0.0.1:8000/guards/gibberish_guard/openai/v1'
)

response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Generate some text"}]
)

# Validation results available in response
print(response.guardrails['validation_passed'])
```

The server adds a `guardrails` key to the response object containing validation metadata:

| Field | Description |
|-------|-------------|
| `validation_passed` | Boolean indicating overall validation success |
| `validated_output` | The validated and potentially corrected output |
| `validation_errors` | List of any validation failures |

Sources: [docs/getting_started/guardrails_server.md:66-91](), [server_ci/tests/test_server.py:133-152]()

### Native Guardrails Client

For Python applications, Guards can be configured to use server-side validation while maintaining the standard Guard interface.

```python
from guardrails import Guard

# Fetch remote guard configuration
guard = Guard.fetch_guard(
    name="gibberish_guard", 
    base_url="http://myserver.com",
    api_key="exampleKey"
)

# Use guard as normal - validation happens server-side
validation_outcome = guard.validate("some text to validate")
```

Sources: [docs/getting_started/guardrails_server.md:122-133]()

### Endpoint Structure

The server exposes guards through predictable URL patterns that mirror the OpenAI API structure:

```mermaid
graph LR
    subgraph "Guard Endpoints"
        ChatCompletions["/guards/{guard_name}/openai/v1/chat/completions"]
        Completions["/guards/{guard_name}/openai/v1/completions"]
        Validate["/guards/{guard_name}/validate"]
    end
    
    subgraph "Request Flow"
        OpenAIRequest["OpenAI Request Format"]
        GuardValidation["Guard Validation Pipeline"]
        LLMCall["LLM API Call"]
        ValidationResponse["Response + Validation Results"]
    end
    
    ChatCompletions --> OpenAIRequest
    Completions --> OpenAIRequest
    OpenAIRequest --> GuardValidation
    GuardValidation --> LLMCall
    LLMCall --> ValidationResponse
    
    Validate --> GuardValidation
```

Sources: [docs/getting_started/guardrails_server.md:67-68](), [server_ci/tests/test_server.py:7-8]()

## Streaming and Async Support

The server supports both synchronous and asynchronous operations, including streaming responses for real-time validation feedback.

### Streaming Validation

```python
# Async streaming example
async def stream_with_validation():
    guard = AsyncGuard(name="test-guard")
    
    async_iterator = await guard(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Tell me a story"}],
        stream=True
    )
    
    async for chunk in async_iterator:
        print(chunk.validated_output)
```

### Concurrent Request Handling

The server architecture supports concurrent validation requests through worker processes and threading:

```mermaid
graph TB
    subgraph "Request Processing"
        LoadBalancer["Load Balancer"]
        Worker1["Gunicorn Worker 1"]
        Worker2["Gunicorn Worker 2"] 
        Worker3["Gunicorn Worker 3"]
    end
    
    subgraph "Guard Execution"
        GuardInstance1["Guard Instance"]
        GuardInstance2["Guard Instance"]
        GuardInstance3["Guard Instance"]
        ValidatorPool["Validator Thread Pool"]
    end
    
    subgraph "External Services"
        LLMAPIs["LLM APIs"]
        ValidatorModels["Validator Models"]
    end
    
    LoadBalancer --> Worker1
    LoadBalancer --> Worker2
    LoadBalancer --> Worker3
    
    Worker1 --> GuardInstance1
    Worker2 --> GuardInstance2
    Worker3 --> GuardInstance3
    
    GuardInstance1 --> ValidatorPool
    GuardInstance2 --> ValidatorPool
    GuardInstance3 --> ValidatorPool
    
    ValidatorPool --> LLMAPIs
    ValidatorPool --> ValidatorModels
```

Sources: [server_ci/tests/test_server.py:50-86](), [server_ci/entry.sh:1-10]()

## Configuration Management

### Environment Variables

The server supports environment-based configuration for API keys and runtime settings:

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication |
| `GUARDRAILS_BASE_URL` | Default server URL for clients |
| `GUARDRAILS_API_KEY` | Server API key for authentication |
| `GUARDRAILS_LOG_LEVEL` | Logging verbosity level |

### Guard Discovery and Loading

The server automatically discovers and loads Guard instances from the configuration file at startup:

```mermaid
flowchart TD
    ServerStart["Server Startup"]
    LoadConfig["Load config.py"]
    DiscoverGuards["Discover Guard Instances"] 
    ValidateConfig["Validate Guard Configurations"]
    RegisterEndpoints["Register HTTP Endpoints"]
    ServerReady["Server Ready"]
    
    ServerStart --> LoadConfig
    LoadConfig --> DiscoverGuards
    DiscoverGuards --> ValidateConfig
    ValidateConfig --> RegisterEndpoints
    RegisterEndpoints --> ServerReady
    
    DiscoverGuards --> GuardInstance1["guard1 = Guard(name='guard1')"]
    DiscoverGuards --> GuardInstance2["guard2 = Guard(name='guard2')"]
    
    RegisterEndpoints --> Endpoint1["/guards/guard1/openai/v1/*"]
    RegisterEndpoints --> Endpoint2["/guards/guard2/openai/v1/*"]
```

Sources: [server_ci/config.py:1-15](), [guardrails/cli/hub/template_config.py.template:1-16]()

---

# Page: Usage Examples and Patterns

# Usage Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)

</details>



This page provides practical examples and common patterns for using Guardrails in real-world applications. It demonstrates how to initialize Guards, configure validators, handle different validation outcomes, and integrate with LLM APIs. The examples are drawn from production patterns and the test suite.

**Scope:** This page covers practical usage patterns and code examples. For detailed API reference, see [API Reference](#9). For specific validator documentation, see [Validators and Validation Pipeline](#2.2). For integration with specific LLM frameworks, see [LLM Framework Integrations](#6.2). For production deployment considerations, see [Best Practices](#6.3).

---

## Guard Initialization Patterns

Guardrails provides multiple ways to initialize a `Guard` depending on your schema definition approach. Each initialization method creates a `Guard` instance that orchestrates validation.

```mermaid
graph TB
    subgraph "Schema Definition Methods"
        RAIL["RAIL String/File<br/>XML-like schema"]
        Pydantic["Pydantic BaseModel<br/>Python classes"]
        String["String validators<br/>Primitive types"]
        JSON["JSON Schema<br/>Standard format"]
    end
    
    subgraph "Guard Factory Methods"
        ForRailString["Guard.for_rail_string()"]
        ForRailFile["Guard.for_rail()"]
        ForPydantic["Guard.for_pydantic()"]
        FromString["Guard.from_string()"]
        Constructor["Guard()"]
    end
    
    subgraph "Guard Instance"
        GuardObj["Guard object<br/>validation orchestrator"]
        AsyncGuardObj["AsyncGuard object<br/>async validation"]
    end
    
    RAIL --> ForRailString
    RAIL --> ForRailFile
    Pydantic --> ForPydantic
    String --> FromString
    JSON --> Constructor
    
    ForRailString --> GuardObj
    ForRailFile --> GuardObj
    ForPydantic --> GuardObj
    FromString --> GuardObj
    Constructor --> GuardObj
    
    GuardObj -.async variant.-> AsyncGuardObj
    
    style GuardObj fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Sources:** [README.md:69-86](), [README.md:131-170](), [tests/integration_tests/test_guard.py:106-113]()

### Pattern 1: Pydantic Model Schema

The most common pattern for structured output generation. Uses Python type hints and Pydantic models to define the expected schema.

**Code Pattern:**
```python
from pydantic import BaseModel, Field
from guardrails import Guard

class Pet(BaseModel):
    pet_type: str = Field(description="Species of pet")
    name: str = Field(description="a unique pet name")

# Initialize Guard with Pydantic model
guard = Guard.for_pydantic(
    output_class=Pet,
    messages=[{"role": "user", "content": "What kind of pet should I get?"}]
)
```

**When to use:** Structured data extraction, JSON generation, type-safe outputs.

**Test example:** [tests/integration_tests/test_guard.py:136-139](), [tests/integration_tests/test_python_rail.py:98-134]()

**Sources:** [README.md:133-170](), [tests/integration_tests/test_python_rail.py:86-96]()

### Pattern 2: RAIL String Schema

XML-like declarative schema definition. Useful for complex validation rules and legacy compatibility.

**Code Pattern:**
```python
from guardrails import Guard

rail_spec = """
<rail version="0.1">
<output>
    <string name="dummy_string" description="Any dummy string" />
    <integer name="dummy_integer" description="Any dummy integer" />
</output>
<prompt>
Generate a JSON of dummy data.
${gr.complete_json_suffix}
</prompt>
</rail>
"""

guard = Guard.for_rail_string(rail_spec)
```

**When to use:** Complex nested schemas, migration from older Guardrails versions, declarative configuration.

**Test example:** [tests/integration_tests/test_guard.py:38-64]()

**Sources:** [tests/integration_tests/test_guard.py:115-118]()

### Pattern 3: String Validation

Validates and constrains string outputs without structured JSON.

**Code Pattern:**
```python
from guardrails import Guard
from guardrails.hub import TwoWords

validators = [TwoWords(on_fail=OnFailAction.REASK)]

guard = Guard.from_string(
    validators=validators,
    string_description="Name for the pizza",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Given ${ingredients}, name this pizza."}
    ]
)
```

**When to use:** Simple string validation, non-structured outputs, text generation tasks.

**Test example:** [tests/integration_tests/test_python_rail.py:187-232]()

**Sources:** [tests/integration_tests/test_python_rail.py:205-226]()

---

## Validator Configuration Patterns

Validators are attached to Guards using the `.use()` or `.use_many()` methods. Each validator specifies an `on_fail` action that determines behavior when validation fails.

```mermaid
graph TB
    subgraph "Validator Attachment"
        SingleValidator["guard.use(Validator)"]
        MultipleValidators["guard.use_many(V1, V2, V3)"]
    end
    
    subgraph "OnFailAction Options"
        EXCEPTION["OnFailAction.EXCEPTION<br/>Raise exception immediately"]
        REASK["OnFailAction.REASK<br/>Generate new LLM call"]
        FIX["OnFailAction.FIX<br/>Apply validator fix"]
        FILTER["OnFailAction.FILTER<br/>Remove invalid value"]
        NOOP["OnFailAction.NOOP<br/>Keep invalid value"]
        REFRAIN["OnFailAction.REFRAIN<br/>Return None"]
    end
    
    subgraph "Validation Flow"
        ValidateValue["Validate LLM output"]
        CheckResult["Check ValidationResult"]
        
        Pass["PassResult<br/>Continue"]
        Fail["FailResult<br/>Apply on_fail action"]
    end
    
    SingleValidator --> ValidateValue
    MultipleValidators --> ValidateValue
    
    ValidateValue --> CheckResult
    CheckResult --> Pass
    CheckResult --> Fail
    
    Fail --> EXCEPTION
    Fail --> REASK
    Fail --> FIX
    Fail --> FILTER
    Fail --> NOOP
    Fail --> REFRAIN
    
    EXCEPTION -.raises.-> Exception["ValidationError"]
    REASK -.triggers.-> NewIteration["New LLM call with reask prompt"]
    FIX -.applies.-> FixedValue["FailResult.fix_value"]
    FILTER -.returns.-> NullValue["None or filtered object"]
    NOOP -.returns.-> OriginalValue["Original invalid value"]
    REFRAIN -.returns.-> RefainValue["guard.refrain_sentinel"]
    
    style Fail fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Pass fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:71-89](), [tests/integration_tests/test_guard.py:139-187]()

### Pattern 1: Single Validator with Exception

Simplest pattern for strict validation. Raises an exception if validation fails.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import RegexMatch

guard = Guard().use(
    RegexMatch,
    regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}",
    on_fail=OnFailAction.EXCEPTION
)

try:
    guard.validate("123-456-7890")  # Passes
    guard.validate("invalid")        # Raises ValidationError
except Exception as e:
    print(f"Validation failed: {e}")
```

**When to use:** Critical validations where failure should halt execution, simple validation workflows.

**Test example:** [README.md:71-89]()

**Sources:** [README.md:71-89]()

### Pattern 2: Multiple Validators with use_many

Combines multiple validators that run in sequence. Each validator can have different `on_fail` actions.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import CompetitorCheck, ToxicLanguage

guard = Guard().use_many(
    CompetitorCheck(
        competitors=["Apple", "Microsoft", "Google"],
        on_fail=OnFailAction.EXCEPTION
    ),
    ToxicLanguage(
        threshold=0.5,
        validation_method="sentence",
        on_fail=OnFailAction.EXCEPTION
    )
)

result = guard.validate("An apple a day keeps the doctor away.")
```

**When to use:** Multi-dimensional validation (toxicity, competitors, PII), complex validation requirements.

**Test example:** [README.md:100-126]()

**Sources:** [README.md:100-126]()

### Pattern 3: Reask for Self-Correction

Uses `OnFailAction.REASK` to automatically retry with the LLM when validation fails. The reask prompt includes information about what failed.

**Code Pattern:**
```python
from guardrails import Guard
from pydantic import BaseModel, Field
from guardrails.hub import ValidLength

class Details(BaseModel):
    website: str = Field(
        json_schema_extra={
            "validators": [ValidLength(min=9, max=100, on_fail=OnFailAction.REASK)]
        }
    )

guard = Guard.for_pydantic(Details)

# If website is too short/long, LLM is called again with reask prompt
result = guard(
    llm_api=openai.chat.completions.create,
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Generate website details"}],
    num_reasks=2  # Maximum 2 reask attempts
)
```

**When to use:** Self-correcting validation, iterative refinement, recoverable validation errors.

**Test examples:** [tests/integration_tests/test_guard.py:139-252](), [tests/integration_tests/test_async.py:16-90]()

**Sources:** [tests/integration_tests/test_python_rail.py:59-68](), [tests/integration_tests/test_guard.py:139-187]()

### Pattern 4: Fix Action for Automatic Correction

Validators with `on_fail=OnFailAction.FIX` automatically correct invalid values using the validator's `fix_value`.

**Code Pattern:**
```python
# Example: TwoWords validator with FIX
# Input: "my chase plan" (3 words)
# Fixed: "my chase" (2 words, last word removed)

guard = Guard.for_pydantic(
    output_class=MyModel,
    messages=[{"role": "user", "content": prompt}]
)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    num_reasks=1
)

# If validation fails, fix_value is applied automatically
# result.validated_output contains the fixed value
```

**When to use:** Deterministic corrections, truncation/formatting fixes, non-critical validation failures.

**Test examples:** [tests/integration_tests/test_guard.py:365-411](), [tests/integration_tests/test_async.py:232-270]()

**Sources:** [tests/integration_tests/test_guard.py:372-410]()

### Pattern 5: Filter to Remove Invalid Data

`OnFailAction.FILTER` removes invalid values from collections or sets fields to `None`.

**Code Pattern:**
```python
# Filter invalid entries from a list
# If an item fails validation, it's removed from the list
# If all items fail, the entire field becomes None

guard = Guard.for_rail_string(rail_spec_with_filter)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)

# result.validated_output may have fewer items than raw output
# result.validation_passed will be False if anything was filtered
```

**When to use:** List validation where some failures are acceptable, cleaning noisy data.

**Test examples:** [tests/integration_tests/test_guard.py:312-363](), [tests/integration_tests/test_async.py:189-230]()

**Sources:** [tests/integration_tests/test_guard.py:322-362]()

### Pattern 6: Noop to Flag Without Blocking

`OnFailAction.NOOP` logs validation failures but doesn't modify the output.

**Code Pattern:**
```python
guard = Guard.for_rail_string(rail_spec_with_noop)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)

# result.validation_passed = False
# result.validated_output contains original (invalid) value
# Use for monitoring/logging without blocking
```

**When to use:** Soft validation, monitoring mode, gradual rollout of validators.

**Test examples:** [tests/integration_tests/test_guard.py:254-310](), [tests/integration_tests/test_async.py:92-137]()

**Sources:** [tests/integration_tests/test_guard.py:261-309]()

### Pattern 7: Refrain to Signal Uncertainty

`OnFailAction.REFRAIN` returns a sentinel value indicating the LLM should not have generated output.

**Code Pattern:**
```python
guard = Guard.for_rail_string(rail_spec_with_refrain)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)

# result.validated_output contains guard.refrain_sentinel for failed fields
# Useful when LLM should admit uncertainty rather than hallucinate
```

**When to use:** Preventing hallucinations, uncertain outputs, safety-critical applications.

**Test examples:** [tests/integration_tests/test_guard.py:413-462](), [tests/integration_tests/test_async.py:272-310]()

**Sources:** [tests/integration_tests/test_guard.py:423-461]()

---

## Execution Patterns

```mermaid
graph LR
    subgraph "Guard Call Methods"
        Call["guard(llm_api, ...)"]
        Parse["guard.parse(llm_output)"]
        Validate["guard.validate(value)"]
    end
    
    subgraph "Execution Modes"
        SyncBatch["Sync + Batch<br/>guard()"]
        AsyncBatch["Async + Batch<br/>await async_guard()"]
        SyncStream["Sync + Stream<br/>guard(stream=True)"]
        AsyncStream["Async + Stream<br/>await async_guard(stream=True)"]
    end
    
    subgraph "LLM Provider Support"
        OpenAISync["openai.chat.completions.create"]
        OpenAIAsync["await openai.chat.completions.create"]
        LiteLLM["litellm.completion"]
        CustomSync["Custom callable"]
        CustomAsync["Async custom callable"]
    end
    
    Call --> SyncBatch
    Call --> AsyncBatch
    Call --> SyncStream
    Call --> AsyncStream
    
    Parse -.no LLM call.-> ValidationOnly["Validation only"]
    Validate -.no LLM call.-> ValidationOnly
    
    SyncBatch --> OpenAISync
    SyncBatch --> LiteLLM
    SyncBatch --> CustomSync
    
    AsyncBatch --> OpenAIAsync
    AsyncBatch --> CustomAsync
    
    SyncStream --> OpenAISync
    AsyncStream --> OpenAIAsync
```

**Sources:** [tests/integration_tests/test_guard.py:176-184](), [tests/integration_tests/test_async.py:16-48]()

### Pattern 1: Standard Guard Call with LLM

The primary pattern for validating LLM outputs. The Guard calls the LLM, validates the response, and handles reasks automatically.

**Code Pattern:**
```python
from guardrails import Guard
import openai

guard = Guard.for_pydantic(Pet, prompt=prompt)

# Guard orchestrates: LLM call -> validation -> reask loop
result = guard(
    llm_api=openai.completions.create,
    engine="gpt-3.5-turbo-instruct",
    prompt_params={"context": "..."},
    num_reasks=1,
    max_tokens=500
)

# Access results
raw_llm_output = result.raw_llm_output
validated_output = result.validated_output
validation_passed = result.validation_passed
```

**Key parameters:**
- `llm_api`: LLM function to call (OpenAI, LiteLLM, custom)
- `model` or `engine`: Model identifier
- `prompt_params`: Template variable substitution
- `num_reasks`: Maximum reask iterations (default 0)
- `max_tokens`, `temperature`, etc.: LLM parameters

**Test examples:** [tests/integration_tests/test_guard.py:176-187](), [tests/integration_tests/test_python_rail.py:137-142]()

**Sources:** [README.md:146-162](), [tests/integration_tests/test_guard.py:106-113]()

### Pattern 2: Parse Pre-existing LLM Output

Validates LLM output that was generated outside of Guardrails. Useful for integrating with existing LLM pipelines.

**Code Pattern:**
```python
guard = Guard.for_pydantic(Pet)

# LLM output from elsewhere
llm_output = '{"pet_type": "dog", "name": "Buddy"}'

# Validate without calling LLM
result = guard.parse(
    llm_output=llm_output,
    num_reasks=0  # Parse doesn't support reask
)

# Or with reask capability
result = guard.parse(
    llm_output=llm_output,
    llm_api=openai.completions.create,
    model="gpt-3.5-turbo",
    num_reasks=1  # Will call LLM if validation fails
)
```

**When to use:** Integrating with existing LLM wrappers, batch processing pre-generated outputs.

**Test examples:** [tests/integration_tests/test_guard.py:115-118](), [tests/integration_tests/test_async.py:313-360]()

**Sources:** [tests/integration_tests/test_async.py:313-320]()

### Pattern 3: Validate Without LLM

Pure validation without any LLM interaction. Used for input validation or validating data from other sources.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import RegexMatch

guard = Guard().use(
    RegexMatch,
    regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}",
    on_fail=OnFailAction.EXCEPTION
)

# Validate a value without LLM
guard.validate("123-456-7890")  # Returns ValidationOutcome

# Can also validate Python objects
guard.validate({"pet_type": "dog", "name": "Buddy"})
```

**When to use:** Input validation, non-LLM data validation, testing validators.

**Test example:** [README.md:79-89]()

**Sources:** [README.md:79-80]()

### Pattern 4: Async Execution

Use `AsyncGuard` for async/await patterns. Essential for async frameworks like FastAPI, async batch processing.

**Code Pattern:**
```python
from guardrails import AsyncGuard

async def validate_llm_output():
    guard = AsyncGuard.for_rail_string(rail_spec)
    
    result = await guard(
        llm_api=async_llm_function,
        prompt_params={"document": content},
        num_reasks=1
    )
    
    return result.validated_output

# Also supports async parse
async def parse_existing_output():
    guard = AsyncGuard.for_pydantic(Pet)
    result = await guard.parse(llm_output)
    return result.validated_output
```

**When to use:** Async web servers, concurrent validation, async LLM APIs.

**Test examples:** [tests/integration_tests/test_async.py:16-48](), [tests/integration_tests/test_async.py:92-137]()

**Sources:** [tests/integration_tests/test_async.py:38-48](), [tests/integration_tests/test_async.py:313-320]()

### Pattern 5: Message History and Chat Context

Pass conversation history to maintain context across turns.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=Pet)

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What's a good pet?"},
    {"role": "assistant", "content": "Dogs are loyal companions."},
    {"role": "user", "content": "Give me a specific dog name."}
]

result = guard(
    llm_api=openai.chat.completions.create,
    model="gpt-3.5-turbo",
    messages=messages  # Full conversation context
)
```

**When to use:** Multi-turn conversations, maintaining context, chat applications.

**Test examples:** [tests/integration_tests/test_guard.py:787-832](), [tests/integration_tests/test_guard.py:835-891]()

**Sources:** [tests/integration_tests/test_guard.py:808-814](), [tests/integration_tests/test_guard.py:862-867]()

---

## Reask Patterns

Reask is Guardrails' mechanism for self-correction. When validation fails with `on_fail=OnFailAction.REASK`, the Guard generates a new prompt explaining the failure and calls the LLM again.

```mermaid
graph TB
    subgraph "Reask Types"
        FieldReask["FieldReAsk<br/>Specific field failed"]
        SkeletonReask["SkeletonReAsk<br/>Parsing failed"]
        FullSchemaReask["Full Schema Reask<br/>Retry entire schema"]
    end
    
    subgraph "Reask Flow"
        InitialCall["Initial LLM call"]
        Validate["Run validators"]
        CheckFailures["Check for failures"]
        
        NoFailures["No failures<br/>Return validated output"]
        HasFailures["Has failures with REASK"]
        
        GenerateReaskPrompt["Generate reask prompt<br/>Include failure info"]
        ReaskCall["New LLM call with reask prompt"]
        ReaskValidate["Validate reask output"]
        CheckIterations["Check num_reasks limit"]
        
        MaxReached["Max reasks reached<br/>Return with failures"]
        ContinueReask["Continue reask loop"]
    end
    
    InitialCall --> Validate
    Validate --> CheckFailures
    CheckFailures --> NoFailures
    CheckFailures --> HasFailures
    
    HasFailures --> FieldReask
    HasFailures --> SkeletonReask
    
    FieldReask --> GenerateReaskPrompt
    SkeletonReask --> GenerateReaskPrompt
    
    GenerateReaskPrompt --> ReaskCall
    ReaskCall --> ReaskValidate
    ReaskValidate --> CheckIterations
    
    CheckIterations --> MaxReached
    CheckIterations --> ContinueReask
    ContinueReask --> CheckFailures
    
    FullSchemaReask -.configuration.-> GenerateReaskPrompt
    
    style HasFailures fill:#ffe1e1,stroke:#333,stroke-width:2px
    style NoFailures fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [tests/integration_tests/test_guard.py:139-252](), [tests/integration_tests/test_guard.py:707-785]()

### Pattern 1: Field-Level Reask (Default)

When `full_schema_reask=False` (default), only failed fields are included in the reask prompt. More efficient but requires LLM to understand partial schema.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=EntityModel)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    num_reasks=1,
    full_schema_reask=False  # Default: only reask failed fields
)

# Reask prompt includes:
# - Original prompt context
# - Which fields failed validation
# - Error messages from validators
# - Request to fix only those fields
```

**Reask prompt structure:**
- Original system/user messages
- Validation failure details: `"The following fields failed validation: fees.1.name - must be exactly two words"`
- Instructions to correct only failed fields

**Test examples:** [tests/integration_tests/test_guard.py:139-187](), [tests/integration_tests/test_guard.py:612-705]()

**Sources:** [tests/integration_tests/test_guard.py:180-184]()

### Pattern 2: Full Schema Reask

When `full_schema_reask=True`, the entire schema is requested again. More robust but uses more tokens.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=EntityModel)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    num_reasks=1,
    full_schema_reask=True  # Request complete output again
)

# Reask prompt includes:
# - Original prompt
# - Complete schema
# - Validation failure information
# - Request to generate entire output again
```

**When to use:** Complex interdependent fields, LLMs that struggle with partial updates, critical accuracy requirements.

**Test examples:** [tests/integration_tests/test_guard.py:122-136](), [tests/integration_tests/test_pydantic.py:103-183]()

**Sources:** [tests/integration_tests/test_guard.py:183]()

### Pattern 3: Skeleton Reask for Parsing Failures

When the LLM output can't be parsed (e.g., invalid JSON), a `SkeletonReAsk` is generated with an example structure.

**Code Pattern:**
```python
guard = Guard.for_rail_string(rail_spec)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    max_tokens=1000,
    num_reasks=1
)

# If LLM returns unparseable output:
# 1. SkeletonReAsk is created with example structure
# 2. Reask prompt includes correct JSON structure
# 3. LLM tries again with the example
```

**Test examples:** [tests/integration_tests/test_guard.py:707-785](), [tests/integration_tests/test_parsing.py:14-63]()

**Sources:** [tests/integration_tests/test_guard.py:707-751](), [tests/integration_tests/test_parsing.py:32-41]()

### Pattern 4: Multi-Iteration Reask

Control maximum reask attempts with `num_reasks` parameter. Each iteration validates and potentially triggers another reask.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=ComplexModel)

result = guard(
    model="gpt-3.5-turbo",
    num_reasks=3  # Up to 3 reask iterations
)

# Access iteration history
call = guard.history.first
print(f"Total iterations: {call.iterations.length}")

for i, iteration in enumerate(call.iterations):
    print(f"Iteration {i}:")
    print(f"  Raw output: {iteration.raw_output}")
    print(f"  Validation: {iteration.validation_response}")
```

**Test examples:** [tests/integration_tests/test_pydantic.py:15-101](), [tests/integration_tests/test_multi_reask.py:9-76]()

**Sources:** [tests/integration_tests/test_guard.py:180-184](), [tests/integration_tests/test_pydantic.py:46]()

---

## Common Use Cases

### Use Case 1: Entity Extraction from Documents

Extract structured information from unstructured text like PDFs or web pages.

**Code Pattern:**
```python
from guardrails import Guard
from pydantic import BaseModel
from typing import List

class Fee(BaseModel):
    name: str
    value: float
    explanation: str

class FinancialData(BaseModel):
    fees: List[Fee]
    interest_rates: dict

guard = Guard.for_pydantic(
    output_class=FinancialData,
    messages=[{
        "role": "user",
        "content": "Extract all fees from this document: ${document}"
    }]
)

# Read document
content = docs_utils.read_pdf("agreement.pdf")

# Extract entities with validation
result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content[:6000]},
    num_reasks=1
)

fees = result.validated_output["fees"]
```

**Test examples:** [tests/integration_tests/test_guard.py:139-187](), [tests/integration_tests/test_guard.py:254-310]()

**Sources:** [tests/integration_tests/test_guard.py:175-187]()

### Use Case 2: Text Generation with Constraints

Generate text that meets specific criteria like length, format, or content restrictions.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import TwoWords, ValidLength

guard = Guard.from_string(
    validators=[
        TwoWords(on_fail=OnFailAction.REASK),
        ValidLength(min=5, max=50, on_fail=OnFailAction.FIX)
    ],
    string_description="A creative pizza name",
    messages=[{
        "role": "user",
        "content": "Create a name for a pizza with ${ingredients}"
    }]
)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"ingredients": "pepperoni, mushrooms"},
    num_reasks=2
)

pizza_name = result.validated_output  # Guaranteed to be 2 words, 5-50 chars
```

**Test examples:** [tests/integration_tests/test_python_rail.py:187-232](), [tests/integration_tests/test_guard.py:787-832]()

**Sources:** [tests/integration_tests/test_python_rail.py:205-232]()

### Use Case 3: Multi-Validator Content Filtering

Apply multiple validation criteria simultaneously (toxicity, competitors, PII, etc.).

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import CompetitorCheck, ToxicLanguage, PIIFilter

guard = Guard().use_many(
    CompetitorCheck(
        competitors=["Apple", "Microsoft"],
        on_fail=OnFailAction.FILTER
    ),
    ToxicLanguage(
        threshold=0.5,
        on_fail=OnFailAction.EXCEPTION
    ),
    PIIFilter(
        pii_entities=["EMAIL", "PHONE"],
        on_fail=OnFailAction.FIX
    )
)

# Validate user-generated content
result = guard.validate(user_content)

if result.validation_passed:
    publish(result.validated_output)
else:
    log_failures(result.reask)
```

**Test example:** [README.md:100-126]()

**Sources:** [README.md:100-119]()

### Use Case 4: Enum and Literal Validation

Ensure outputs match specific allowed values.

**Code Pattern:**
```python
from pydantic import BaseModel
from typing import Literal
import enum

class TaskStatus(enum.Enum):
    not_started = "not started"
    on_hold = "on hold"
    in_progress = "in progress"

class Task(BaseModel):
    status: TaskStatus  # Must be one of the enum values
    priority: Literal["low", "medium", "high"]  # Literal type

guard = Guard.for_pydantic(Task)

result = guard(
    llm_api=custom_llm,
    messages=[{"role": "user", "content": "What is the task status?"}],
    num_reasks=1  # Reask if invalid enum value
)
```

**Test example:** [tests/integration_tests/test_guard.py:980-1028]()

**Sources:** [tests/integration_tests/test_guard.py:980-1028]()

### Use Case 5: List and Collection Validation

Validate lists of structured objects with per-item validators.

**Code Pattern:**
```python
from pydantic import BaseModel
from typing import List

class Item(BaseModel):
    name: str
    price: float

# List[Item] as top-level type
guard = Guard.for_pydantic(
    output_class=List[Item],
    messages=[{
        "role": "user",
        "content": "List grocery items with prices"
    }]
)

result = guard(model="gpt-3.5-turbo")

# result.validated_output is a list of validated Item objects
for item in result.validated_output:
    print(f"{item['name']}: ${item['price']}")
```

**Test example:** [tests/integration_tests/test_guard.py:1030-1058]()

**Sources:** [tests/integration_tests/test_guard.py:1040-1057]()

---

## Validation Outcomes and History

Every Guard execution returns a `ValidationOutcome` and stores detailed history.

```mermaid
graph TB
    subgraph "Guard Execution"
        CallGuard["guard(llm_api, ...)"]
    end
    
    subgraph "ValidationOutcome"
        RawOutput["raw_llm_output<br/>Original LLM response"]
        ValidatedOutput["validated_output<br/>Validated/fixed output"]
        ValidationPassed["validation_passed<br/>bool"]
        Reask["reask<br/>FieldReAsk or SkeletonReAsk"]
        ErrorMsg["error<br/>Exception message if any"]
    end
    
    subgraph "Guard History"
        History["guard.history<br/>Stack of Calls"]
        Call["Call object<br/>Single guard execution"]
        Iterations["iterations<br/>Stack of Iteration objects"]
        
        Iteration["Iteration<br/>Single LLM call + validation"]
        IterRawOutput["raw_output"]
        IterValidation["validation_response"]
        IterTokens["token counts"]
        IterLogs["validator_logs"]
    end
    
    CallGuard --> ValidationOutcome
    CallGuard --> History
    
    ValidationOutcome --> RawOutput
    ValidationOutcome --> ValidatedOutput
    ValidationOutcome --> ValidationPassed
    ValidationOutcome --> Reask
    ValidationOutcome --> ErrorMsg
    
    History --> Call
    Call --> Iterations
    Iterations --> Iteration
    
    Iteration --> IterRawOutput
    Iteration --> IterValidation
    Iteration --> IterTokens
    Iteration --> IterLogs
    
    style ValidationOutcome fill:#e1f5ff,stroke:#333,stroke-width:3px
    style History fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [tests/integration_tests/test_guard.py:186-252]()

### Accessing Validation Results

**Code Pattern:**
```python
result = guard(llm_api=openai.chat.completions.create, model="gpt-4")

# Primary outputs
raw_output = result.raw_llm_output          # Original LLM response
validated = result.validated_output         # Validated/corrected output
passed = result.validation_passed           # bool: all validations passed

# Failure information
if not passed:
    reask_info = result.reask               # FieldReAsk or SkeletonReAsk
    error_message = result.error            # Exception message if any

# Utility properties
call_id = result.call_id                    # Unique identifier
validated_dict = result.validated_output_dict  # Dict representation
```

**Test examples:** [tests/integration_tests/test_guard.py:186-187](), [tests/integration_tests/test_pydantic.py:50-100]()

**Sources:** [tests/integration_tests/test_guard.py:187](), [tests/integration_tests/test_pydantic.py:51-52]()

### Accessing Guard History

The history provides full execution trace for debugging and analysis.

**Code Pattern:**
```python
guard = Guard.for_pydantic(MyModel)
result = guard(model="gpt-3.5-turbo", num_reasks=2)

# Access last call
call = guard.history.first  # Most recent call
call = guard.history.last   # Oldest call

# Call-level information
compiled_messages = call.compiled_messages  # Prompts sent to LLM
reask_prompts = call.reask_messages        # Reask prompts if any
all_raw_outputs = call.raw_outputs         # All LLM responses
final_output = call.guarded_output         # Final validated output
status = call.status                       # "pass", "fail", or "error"

# Iteration-level details
num_iterations = call.iterations.length
first_iteration = call.iterations.first
last_iteration = call.iterations.last

# Per-iteration information
iteration = call.iterations.first
iteration.raw_output                       # LLM response
iteration.validation_response              # Validation result
iteration.prompt_tokens_consumed           # Token usage
iteration.completion_tokens_consumed       
iteration.validator_logs                   # Individual validator results
```

**Test examples:** [tests/integration_tests/test_guard.py:189-251](), [tests/integration_tests/test_pydantic.py:54-100]()

**Sources:** [tests/integration_tests/test_guard.py:189-251]()

### Validator Logs

Detailed per-validator execution logs for debugging.

**Code Pattern:**
```python
call = guard.history.first
iteration = call.iterations.first

# Filter validator logs
two_words_logs = [
    log for log in iteration.validator_logs
    if log.registered_name == "two-words"
]

for log in two_words_logs:
    print(f"Validator: {log.validator_name}")
    print(f"Property: {log.property_path}")
    print(f"Before: {log.value_before_validation}")
    print(f"After: {log.value_after_validation}")
    print(f"Passed: {log.validation_result}")
```

**Test examples:** [tests/integration_tests/test_guard.py:203-226](), [tests/integration_tests/test_guard.py:673-691]()

**Sources:** [tests/integration_tests/test_guard.py:203-226]()

---

## Integration with LLM Providers

Guardrails supports multiple LLM providers through a unified interface.

### OpenAI SDK

**Code Pattern:**
```python
import openai
from guardrails import Guard

guard = Guard.for_pydantic(MyModel)

# Completion API (deprecated models)
result = guard(
    llm_api=openai.completions.create,
    engine="gpt-3.5-turbo-instruct",
    max_tokens=500
)

# Chat Completions API
result = guard(
    llm_api=openai.chat.completions.create,
    model="gpt-4",
    messages=[{"role": "user", "content": "Generate data"}]
)
```

**Test examples:** [README.md:146-162]()

**Sources:** [README.md:156-159]()

### LiteLLM (Multiple Providers)

**Code Pattern:**
```python
import litellm
from guardrails import Guard

guard = Guard.for_pydantic(MyModel)

# Works with any LiteLLM-supported provider
result = guard(
    llm_api=litellm.completion,
    model="claude-2",  # Anthropic
    # model="gpt-4",   # OpenAI
    # model="command-nightly",  # Cohere
    messages=[{"role": "user", "content": prompt}]
)
```

**Sources:** [tests/integration_tests/test_guard.py:1060-1108]()

### Custom Callables

**Code Pattern:**
```python
from guardrails import Guard

def my_custom_llm(messages, **kwargs):
    """Custom LLM function."""
    # Your LLM logic here
    response = call_my_model(messages)
    return response  # Return string

guard = Guard.for_pydantic(MyModel)

result = guard(
    llm_api=my_custom_llm,
    messages=[{"role": "user", "content": prompt}],
    custom_param="value"  # Passed to your function
)
```

**Test examples:** [tests/integration_tests/test_guard.py:980-1006]()

**Sources:** [tests/integration_tests/test_guard.py:991-1005]()

### Async Callables

**Code Pattern:**
```python
from guardrails import AsyncGuard

async def my_async_llm(messages, **kwargs):
    """Async LLM function."""
    response = await call_async_model(messages)
    return response

guard = AsyncGuard.for_pydantic(MyModel)

result = await guard(
    llm_api=my_async_llm,
    messages=[{"role": "user", "content": prompt}]
)
```

**Test examples:** [tests/integration_tests/test_async.py:16-48]()

**Sources:** [tests/integration_tests/test_async.py:40-44]()

---

This page covered the core usage patterns. For framework-specific integrations (LangChain, etc.), see [LLM Framework Integrations](#6.2). For production deployment patterns, see [Best Practices](#6.3). For implementation details of the validation system, see [Validators and Validation Pipeline](#2.2).

---

# Page: Common Validation Patterns

# Common Validation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/integration_tests/applications/test_text2sql.py](tests/integration_tests/applications/test_text2sql.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/test_async_guard.py](tests/unit_tests/test_async_guard.py)
- [tests/unit_tests/test_guard.py](tests/unit_tests/test_guard.py)
- [tests/unit_tests/test_llm_providers.py](tests/unit_tests/test_llm_providers.py)

</details>



This page demonstrates practical validation patterns for common use cases in Guardrails. It shows how to validate string outputs, structured data, extracted entities, and combine multiple validators with different failure handling strategies. For LLM framework integration examples, see [LLM Framework Integrations](#6.2). For production best practices, see [Best Practices](#6.3).

## Overview of Validation Approaches

Guardrails supports validation at multiple levels:

| Validation Level | Use Case | Example |
|-----------------|----------|---------|
| **Output-only** | Validate LLM responses without calling LLM | `guard.validate(llm_output)` |
| **Guard with LLM** | Call LLM and validate response with re-asking | `guard(llm_api=openai.chat.completions.create)` |
| **Field-level** | Apply validators to specific fields in structured output | Pydantic Field with `validators=[]` |
| **Schema-level** | Apply validators to entire output or message inputs | `Guard().use(validator, on="output")` |

Sources: [tests/unit_tests/test_guard.py:486-559](), [tests/integration_tests/test_guard.py:106-113]()

## Simple String Validation

String validation applies validators to unstructured text outputs. This is useful for content moderation, format enforcement, and text quality checks.

### Basic String Validation Pattern

```python
from guardrails import Guard
from guardrails.hub import RegexMatch, TwoWords, ValidLength
from guardrails.types import OnFailAction

# Validate phone number format
guard = Guard().use(
    RegexMatch(regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}", on_fail=OnFailAction.EXCEPTION)
)

result = guard.validate("123-456-7890")  # Passes
```

### Multi-Validator String Pattern

```python
# Combine multiple validators with different failure strategies
guard = (
    Guard()
    .use(OneLine, on_fail=OnFailAction.EXCEPTION)  # Must be single line
    .use(LowerCase, on_fail=OnFailAction.FIX)      # Auto-fix to lowercase
    .use(TwoWords, on_fail=OnFailAction.REASK)     # Re-ask if not two words
    .use(ValidLength, 0, 12, on_fail=OnFailAction.REFRAIN)  # Drop if too long
)

response = guard.validate("Oh Canada")  # Passes all validators
# Output: "oh canada" (fixed to lowercase)
```

**String Validation Flow**

```mermaid
graph TD
    Input["LLM Output String"]
    V1["Validator 1<br/>OneLine"]
    V2["Validator 2<br/>LowerCase<br/>on_fail=FIX"]
    V3["Validator 3<br/>TwoWords<br/>on_fail=REASK"]
    V4["Validator 4<br/>ValidLength<br/>on_fail=REFRAIN"]
    Fix["Apply Fix"]
    Pass["Validation Passed"]
    Fail["Validation Failed"]
    
    Input --> V1
    V1 -->|Pass| V2
    V1 -->|Fail| Fail
    V2 -->|Pass| V3
    V2 -->|Fail| Fix
    Fix --> V3
    V3 -->|Pass| V4
    V3 -->|Fail + Reask Available| Fail
    V4 -->|Pass| Pass
    V4 -->|Fail| Fail
```

Sources: [tests/unit_tests/test_guard.py:195-278](), [tests/unit_tests/test_guard.py:486-559](), [README.md:69-90]()

## Structured Data Validation with Pydantic

Pydantic models define the expected structure of LLM outputs. Guardrails validates both the schema conformance and applies custom validators to fields.

### Basic Pydantic Validation

```python
from pydantic import BaseModel, Field
from guardrails import Guard
from guardrails.hub import ValidLength
from guardrails.types import OnFailAction

class Pet(BaseModel):
    pet_type: str = Field(description="Species of pet")
    name: str = Field(
        description="A unique pet name",
        validators=[ValidLength(min=2, max=20, on_fail=OnFailAction.REASK)]
    )

guard = Guard.for_pydantic(output_class=Pet)

# Structured output with validation
result = guard(
    llm_api=openai.completions.create,
    messages=[{"role": "user", "content": "What pet should I get?"}],
    num_reasks=1
)
```

### Nested Structure with Discriminated Unions

```python
from typing import Union, Literal, List
from pydantic import BaseModel, Field

class BoxOfficeRevenue(BaseModel):
    revenue_type: Literal["box_office"]
    gross: float
    opening_weekend: float

class StreamingRevenue(BaseModel):
    revenue_type: Literal["streaming"]
    subscriptions: int
    subscription_fee: float

class MovieDetails(BaseModel):
    release_date: date
    budget: float
    revenue: Union[BoxOfficeRevenue, StreamingRevenue] = Field(
        discriminator="revenue_type"
    )

class Movie(BaseModel):
    title: str
    details: MovieDetails

guard = Guard.for_pydantic(output_class=Movie)
```

**Pydantic Validation Architecture**

```mermaid
graph TB
    subgraph "Guard.for_pydantic"
        Schema["Pydantic Model Definition"]
        Converter["pydantic_model_to_schema"]
        ProcessedSchema["ProcessedSchema<br/>json_schema<br/>validator_map"]
    end
    
    subgraph "Validation Execution"
        LLMOutput["LLM JSON Output"]
        SchemaVal["JSON Schema Validation"]
        FieldVal["Field-level Validators"]
        PydanticVal["Pydantic Validators<br/>@field_validator<br/>@model_validator"]
    end
    
    Schema --> Converter
    Converter --> ProcessedSchema
    ProcessedSchema --> SchemaVal
    
    LLMOutput --> SchemaVal
    SchemaVal -->|Valid JSON| FieldVal
    FieldVal -->|Pass| PydanticVal
    FieldVal -->|Fail + REASK| Reask["Generate ReAsk"]
    PydanticVal -->|Pass| Output["Validated Output"]
    PydanticVal -->|Fail| Error["Validation Error"]
```

Sources: [tests/integration_tests/test_guard.py:115-119](), [tests/integration_tests/test_python_rail.py:40-96](), [README.md:131-170]()

## Entity Extraction from Documents

Entity extraction validates and structures information extracted from unstructured documents. This pattern is common for extracting fees, dates, names, and other entities from legal documents, contracts, or reports.

### Entity Extraction Pattern

```python
from pydantic import BaseModel, Field
from typing import List
from guardrails import Guard
from guardrails.hub import TwoWords
from guardrails.types import OnFailAction

class Fee(BaseModel):
    name: str = Field(validators=[TwoWords(on_fail=OnFailAction.REASK)])
    explanation: str
    value: float

class ExtractedEntities(BaseModel):
    fees: List[Fee]
    interest_rates: dict

# Extract from document
guard = Guard.for_pydantic(
    output_class=ExtractedEntities,
    messages=[{
        "role": "user",
        "content": "Extract fees and interest rates from: ${document}"
    }]
)

result = guard(
    llm_api=openai.chat.completions.create,
    prompt_params={"document": pdf_content},
    num_reasks=1
)
```

### Skeleton Re-Ask for Missing Fields

When the LLM fails to provide required fields, Guardrails uses skeleton re-asking to prompt for missing data:

```python
# If LLM output is incomplete, Guard generates example structure
# and asks LLM to fill in missing values
guard(
    llm_api=openai.chat.completions.create,
    prompt_params={"document": content},
    num_reasks=1,
    full_schema_reask=True  # Re-ask with full schema for context
)
```

**Entity Extraction with Re-Asking Flow**

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant LLM
    participant Validators
    
    User->>Guard: guard(llm_api, document)
    Guard->>LLM: Extract entities from document
    LLM-->>Guard: JSON with fees and interest_rates
    
    Guard->>Validators: Validate each fee.name (TwoWords)
    Validators-->>Guard: Fail: "my chase plan" (3 words)
    
    Note over Guard: Create FieldReAsk for fees[1].name
    
    Guard->>LLM: Re-ask prompt with failure context
    Note over LLM: "Previous value 'my chase plan'<br/>failed: must be exactly two words"
    
    LLM-->>Guard: Corrected JSON
    Guard->>Validators: Validate corrected output
    Validators-->>Guard: Pass
    Guard-->>User: ValidationOutcome with validated entities
```

Sources: [tests/integration_tests/test_guard.py:139-251](), [tests/integration_tests/test_guard.py:707-785]()

## Multi-Validator Patterns

Multiple validators can be combined using `.use()` or `.use_many()` methods. Validators execute sequentially, and their on-fail actions determine how failures are handled.

### Using Individual Validators

```python
guard = (
    Guard()
    .use(EndsWith, end="a", on_fail=OnFailAction.FIX)
    .use(OneLine, on_fail=OnFailAction.EXCEPTION)
    .use(TwoWords, on_fail=OnFailAction.REASK)
)
```

### Using Many Validators at Once

```python
# Instance syntax
guard = Guard().use_many(
    EndsWith("a"),
    OneLine(),
    TwoWords(on_fail=OnFailAction.REASK),
    ValidLength(0, 12, on_fail=OnFailAction.REFRAIN)
)

# Tuple syntax for parameterization
from guardrails.utils import args, kwargs, on_fail

guard = Guard().use_many(
    OneLine,
    (EndsWith, ["a"], {"on_fail": OnFailAction.EXCEPTION}),
    (ValidLength, args(0, 12), kwargs(on_fail=OnFailAction.REFRAIN))
)
```

### Hub Validators Pattern

```python
# Install validators from Guardrails Hub
# $ guardrails hub install hub://guardrails/competitor_check
# $ guardrails hub install hub://guardrails/toxic_language

from guardrails import Guard, OnFailAction
from guardrails.hub import CompetitorCheck, ToxicLanguage

guard = Guard().use_many(
    CompetitorCheck(
        competitors=["Apple", "Microsoft", "Google"],
        on_fail=OnFailAction.EXCEPTION
    ),
    ToxicLanguage(
        threshold=0.5,
        validation_method="sentence",
        on_fail=OnFailAction.EXCEPTION
    )
)

result = guard.validate("An apple a day keeps the doctor away.")
```

**Validator Execution Order**

| Order | Validator | On Fail | Behavior |
|-------|-----------|---------|----------|
| 1 | `EndsWith("a")` | FIX | Modifies value, continues |
| 2 | `OneLine()` | EXCEPTION | Raises exception on failure |
| 3 | `TwoWords()` | REASK | Triggers re-ask if LLM API available |
| 4 | `ValidLength(0, 12)` | REFRAIN | Returns None on failure |

Sources: [tests/unit_tests/test_guard.py:195-278](), [tests/unit_tests/test_guard.py:289-411](), [tests/unit_tests/test_guard.py:413-483](), [README.md:90-127]()

## On-Fail Action Strategies

Each validator can specify how to handle validation failures using the `on_fail` parameter. The strategy affects whether validation continues, triggers re-asking, or modifies the output.

### On-Fail Action Comparison

```mermaid
graph TB
    Input["Validation Failure"]
    
    Exception["OnFailAction.EXCEPTION"]
    Fix["OnFailAction.FIX"]
    Reask["OnFailAction.REASK"]
    Filter["OnFailAction.FILTER"]
    Refrain["OnFailAction.REFRAIN"]
    Noop["OnFailAction.NOOP"]
    FixReask["OnFailAction.FIX_REASK"]
    
    Input --> Exception
    Input --> Fix
    Input --> Reask
    Input --> Filter
    Input --> Refrain
    Input --> Noop
    Input --> FixReask
    
    Exception -->|Immediate| ExceptionResult["Raise ValidationError"]
    Fix -->|Applies fix_value| FixResult["Modified Output<br/>Continue Validation"]
    Reask -->|If num_reasks > 0| ReaskResult["Generate ReAsk Prompt<br/>Call LLM Again"]
    Filter -->|Field Level| FilterResult["Remove Field<br/>Continue Validation"]
    Filter -->|Root Level| FilterFail["Set Output to None<br/>Validation Failed"]
    Refrain -->|Field Level| RefrainField["Remove Field<br/>Continue Validation"]
    Refrain -->|Root Level| RefrainRoot["Set Output to None<br/>Validation Failed"]
    Noop -->|Log Only| NoopResult["Keep Original Value<br/>Mark as Failed"]
    FixReask -->|Try Fix| FixReaskFlow["Apply fix_value<br/>If Still Fails: REASK"]
```

### On-Fail Implementation Examples

**REASK - Re-prompt LLM with failure context**
```python
guard = Guard().use(TwoWords, on_fail=OnFailAction.REASK)

# First attempt fails -> Guard generates re-ask prompt
result = guard(
    llm_api=openai.chat.completions.create,
    messages=[{"role": "user", "content": "Name a pizza"}],
    num_reasks=1
)
# LLM sees: "Previous value 'Margherita Pizza Napoletana' failed: must be exactly two words"
```

**FIX - Apply validator's fix_value**
```python
guard = Guard().use(LowerCase, on_fail=OnFailAction.FIX)

result = guard.validate("HELLO WORLD")
# Output: "hello world" (automatically fixed)
```

**FILTER - Remove failing field**
```python
guard = Guard().use(
    TwoWords,
    on_fail=OnFailAction.FILTER
)

result = guard.validate("too many words here")
# Output: None (filtered at root level)
```

**NOOP - Log failure but keep value**
```python
guard = Guard().use(TwoWords, on_fail=OnFailAction.NOOP)

result = guard.validate("three words here")
# validation_passed: False
# validated_output: "three words here" (kept despite failure)
```

**REFRAIN - Return None**
```python
guard = Guard().use(
    ValidLength(0, 12),
    on_fail=OnFailAction.REFRAIN
)

result = guard.validate("this is way too long")
# Output: None (refrained from returning invalid output)
```

Sources: [tests/integration_tests/test_guard.py:254-310](), [tests/integration_tests/test_guard.py:312-363](), [tests/integration_tests/test_guard.py:365-411](), [tests/integration_tests/test_guard.py:413-462]()

## Field-Level vs Schema-Level Validation

Validators can be applied at different scopes using the `on` parameter, allowing you to validate inputs (messages, prompt, instructions) separately from outputs.

### Field-Level Validation (Pydantic)

```python
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str = Field(
        validators=[TwoWords(on_fail=OnFailAction.REASK)]
    )
    email: str = Field(
        validators=[ValidLength(min=5, max=100)]
    )

# Validators apply only to specific fields
guard = Guard.for_pydantic(output_class=Person)
```

### Schema-Level Validation with `on` Parameter

```python
# Validate different parts of the conversation
guard = (
    Guard()
    .use(LowerCase, on="prompt")           # Validate user prompt
    .use(OneLine, on="instructions")       # Validate system instructions
    .use(ToxicLanguage, on="messages")     # Validate entire message history
    .use(TwoWords, on="output")            # Validate LLM output (default)
)

result = guard(
    llm_api=openai.chat.completions.create,
    messages=[
        {"role": "system", "content": "Be helpful"},
        {"role": "user", "content": "Say something nice"}
    ]
)
```

### Validation Scope Table

| `on` Parameter | Validates | Use Case |
|----------------|-----------|----------|
| `"output"` (default) | LLM response | Output quality, format, safety |
| `"prompt"` | User prompt in messages | Input validation, PII detection |
| `"instructions"` | System instructions | Instruction quality |
| `"messages"` | All messages in conversation | Conversation-level validation |

**Multi-Scope Validation Flow**

```mermaid
graph LR
    subgraph "Input Validation"
        Prompt["User Prompt"]
        Instructions["System Instructions"]
        Messages["Message History"]
        
        PromptVal["Prompt Validators"]
        InstructVal["Instruction Validators"]
        MsgVal["Message Validators"]
        
        Prompt --> PromptVal
        Instructions --> InstructVal
        Messages --> MsgVal
    end
    
    subgraph "LLM Call"
        PromptVal --> LLM["LLM API Call"]
        InstructVal --> LLM
        MsgVal --> LLM
    end
    
    subgraph "Output Validation"
        LLM --> Output["LLM Response"]
        Output --> OutputVal["Output Validators"]
        OutputVal --> Result["ValidationOutcome"]
    end
```

Sources: [tests/unit_tests/test_guard.py:250-287](), [tests/unit_tests/test_guard.py:370-404](), [tests/unit_tests/test_guard.py:523-559]()

## List and Top-Level Collection Validation

Guardrails supports validation of collections as the root output type, not just nested within objects.

### Top-Level List Pattern

```python
from typing import List
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

# Guard returns a list directly
guard = Guard.for_pydantic(output_class=List[Item])

result = guard(
    llm_api=openai.chat.completions.create,
    messages=[{"role": "user", "content": "List grocery items"}]
)

# Output: [{"name": "apple", "price": 1.0}, {"name": "banana", "price": 0.5}]
```

### RAIL Spec for Lists

```xml
<rail version="0.1">
<output>
    <list name="items" description="List of items">
        <object>
            <string name="name" />
            <float name="price" />
        </object>
    </list>
</output>
</rail>
```

Sources: [tests/integration_tests/test_guard.py:1030-1058]()

## Async Validation Patterns

All validation patterns support async execution using `AsyncGuard`.

### Async Guard Pattern

```python
from guardrails import AsyncGuard

async def my_async_llm(messages, **kwargs):
    # Your async LLM call
    return "response"

guard = AsyncGuard().use(
    TwoWords(on_fail=OnFailAction.REASK)
)

result = await guard(
    llm_api=my_async_llm,
    messages=[{"role": "user", "content": "Generate text"}],
    num_reasks=1
)
```

All patterns shown in this document work identically with `AsyncGuard`, including:
- Pydantic model validation
- Entity extraction
- Multi-validator chains
- On-fail actions
- Field-level and schema-level validation

Sources: [tests/integration_tests/test_async.py:16-90](), [tests/unit_tests/test_async_guard.py:91-109]()

## Validation Without LLM Calls

The `.validate()` and `.parse()` methods validate pre-existing outputs without calling an LLM.

### Validate Pre-Existing Output

```python
guard = Guard().use(RegexMatch(regex=r"\d{3}-\d{3}-\d{4}"))

# Validate without LLM call
result = guard.validate("123-456-7890")  # Passes

try:
    guard.validate("invalid-format")  # Fails
except Exception as e:
    print(e)
```

### Parse LLM Output

```python
guard = Guard.for_pydantic(output_class=Pet)

# Parse and validate existing JSON
result = guard.parse('{"pet_type": "dog", "name": "Buddy"}')
print(result.validated_output)
# {"pet_type": "dog", "name": "Buddy"}
```

The key difference:
- **`.validate()`** - Validates raw output (string, dict, etc.)
- **`.parse()`** - Parses and validates (includes JSON parsing for structured outputs)
- **`.__call__()`** - Calls LLM, then validates with re-asking support

Sources: [tests/unit_tests/test_guard.py:486-559](), [tests/integration_tests/test_guard.py:115-119]()

---

# Page: LLM Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/utils/naming_utils.py](guardrails/utils/naming_utils.py)
- [guardrails/utils/openai_utils/base.py](guardrails/utils/openai_utils/base.py)
- [guardrails/utils/openai_utils/v1.py](guardrails/utils/openai_utils/v1.py)
- [guardrails/utils/prompt_utils.py](guardrails/utils/prompt_utils.py)
- [guardrails/utils/structured_data_utils.py](guardrails/utils/structured_data_utils.py)
- [guardrails/utils/validator_utils.py](guardrails/utils/validator_utils.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/utils/test_structured_data_utils.py](tests/unit_tests/utils/test_structured_data_utils.py)

</details>



## Purpose and Scope

This document describes how Guardrails integrates with popular LLM frameworks and application platforms. It covers integration patterns for LangChain, LlamaIndex, OpenAI SDK, and direct LLM integration through custom callables. For information about deployment patterns and server configuration, see [Guardrails Server](#5.3). For telemetry integrations (Arize AI, Grafana, OpenLIT, etc.), see [Telemetry and Tracing](#8.2).

## Integration Approaches

Guardrails provides multiple integration mechanisms to accommodate different application architectures and framework preferences:

| Integration Type | Use Case | Requires Server | Language Support |
|-----------------|----------|-----------------|------------------|
| OpenAI SDK Compatible | Drop-in replacement for OpenAI API calls | Yes | Python, JavaScript, and any language with OpenAI SDK |
| Direct Python API | Embedded in Python applications | No | Python only |
| LangChain Wrapper | Integration with LangChain chains | No | Python only |
| LlamaIndex Callback | Integration with LlamaIndex agents | No | Python only |
| Custom Callable | Any LLM provider | No | Python only |

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        LangChainApp["LangChain Application"]
        LlamaIndexApp["LlamaIndex Application"]
        OpenAIApp["OpenAI SDK Application"]
    end
    
    subgraph "Integration Layer"
        DirectAPI["Guard.use()"]
        LangChainWrapper["LangChain Integration"]
        LlamaIndexCallback["LlamaIndex Callback"]
        ServerAPI["Guardrails Server<br/>/guards/{name}/openai/v1"]
    end
    
    subgraph "Guardrails Core"
        Guard["Guard Class<br/>guardrails.guard.Guard"]
        Runner["Runner/AsyncRunner"]
        Validators["Validator Pipeline"]
    end
    
    App --> DirectAPI
    LangChainApp --> LangChainWrapper
    LlamaIndexApp --> LlamaIndexCallback
    OpenAIApp --> ServerAPI
    
    DirectAPI --> Guard
    LangChainWrapper --> Guard
    LlamaIndexCallback --> Guard
    ServerAPI --> Guard
    
    Guard --> Runner
    Runner --> Validators
    
    style ServerAPI fill:#f9f9f9
    style Guard fill:#f9f9f9
```

**Sources:** [docusaurus/sidebars.js:105-134](), [docs/getting_started/guardrails_server.md:1-158]()

## OpenAI SDK Integration

Guardrails Server provides OpenAI-compatible REST API endpoints that allow any application using the OpenAI SDK to integrate Guardrails with minimal code changes. This approach enables validation without modifying the core application logic.

### Endpoint Structure

The Guardrails Server exposes OpenAI-compatible endpoints at:
```
http://localhost:8000/guards/{guard_name}/openai/v1/
```

Where `{guard_name}` corresponds to a Guard defined in the server's configuration file.

### Integration Pattern

```mermaid
sequenceDiagram
    participant Client as "OpenAI SDK Client"
    participant Server as "Guardrails Server<br/>localhost:8000"
    participant Guard as "Guard Instance<br/>config.py"
    participant LLM as "LLM Provider<br/>(OpenAI/Anthropic/etc)"
    participant Validators as "Validator Pipeline"
    
    Client->>Server: POST /guards/my_guard/openai/v1/chat/completions
    Server->>Guard: Load Guard('my_guard')
    Guard->>LLM: Forward request with messages
    LLM->>Guard: Return completion
    Guard->>Validators: Validate output
    Validators->>Guard: ValidationOutcome
    Guard->>Server: Add 'guardrails' field to response
    Server->>Client: OpenAI-compatible response + validation results
```

### Python Example

The client code routes the OpenAI SDK base URL to the Guardrails Server endpoint:

[docs/getting_started/guardrails_server.md:73-90]()

The server responds with a standard OpenAI-compatible response object augmented with a `guardrails` field containing validation results:

[docs/getting_started/guardrails_server.md:117-120]()

### JavaScript Example

The same pattern works in JavaScript using the OpenAI Node.js SDK:

[docs/getting_started/guardrails_server.md:95-111]()

### Response Schema

The OpenAI SDK integration adds a `guardrails` key to the standard OpenAI response format:

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "choices": [...],
  "guardrails": {
    "validation_passed": true,
    "validator_logs": [...],
    "reasks": []
  }
}
```

**Sources:** [docs/getting_started/guardrails_server.md:66-120](), [README.md:189-205]()

## LangChain Integration

LangChain is a framework for building applications with LLMs through composable chains. Guardrails integrates with LangChain by wrapping chain outputs with validation logic.

### Integration Architecture

```mermaid
graph LR
    subgraph "LangChain Components"
        Chain["LangChain Chain"]
        LLM["LangChain LLM<br/>ChatOpenAI/etc"]
        Parser["Output Parser"]
    end
    
    subgraph "Guardrails Integration"
        GuardWrapper["Guardrails Wrapper"]
        Guard["Guard Instance"]
        Validators["Validators"]
    end
    
    Chain --> LLM
    LLM --> Parser
    Parser --> GuardWrapper
    GuardWrapper --> Guard
    Guard --> Validators
    Validators --> GuardWrapper
    GuardWrapper --> Chain
    
    style GuardWrapper fill:#f9f9f9
```

### Usage Pattern

The integration allows Guardrails to validate LangChain chain outputs before they are returned to the application. This can be done by:

1. **Post-chain validation**: Apply a Guard to the chain's output
2. **In-chain validation**: Integrate Guard as a step in the chain
3. **Custom output parser**: Use a Guardrails-aware output parser

The LangChain integration documentation provides detailed examples for each pattern.

**Sources:** [docusaurus/sidebars.js:107]()

## LlamaIndex Integration

LlamaIndex (formerly GPT Index) is a data framework for connecting LLMs with external data sources. Guardrails integrates with LlamaIndex through callback handlers and query engine wrappers.

### Integration Architecture

```mermaid
graph TB
    subgraph "LlamaIndex Components"
        QueryEngine["Query Engine"]
        Agent["Agent"]
        ResponseSynthesizer["Response Synthesizer"]
    end
    
    subgraph "Guardrails Integration"
        CallbackHandler["Guardrails Callback<br/>Handler"]
        Guard["Guard Instance"]
        Validators["Validator Chain"]
    end
    
    subgraph "Validation Points"
        InputValidation["Input Validation<br/>Query text"]
        OutputValidation["Output Validation<br/>Response text"]
    end
    
    QueryEngine --> ResponseSynthesizer
    Agent --> ResponseSynthesizer
    ResponseSynthesizer --> CallbackHandler
    CallbackHandler --> InputValidation
    CallbackHandler --> OutputValidation
    InputValidation --> Guard
    OutputValidation --> Guard
    Guard --> Validators
    
    style CallbackHandler fill:#f9f9f9
```

### Usage Pattern

LlamaIndex integration typically uses callback handlers to intercept:
- Query inputs before they reach the LLM
- Generated responses before they are returned to the user
- Intermediate agent steps for multi-step validation

The callback pattern allows validation without modifying LlamaIndex's internal logic.

**Sources:** [docusaurus/sidebars.js:108]()

## Direct LLM Integration

For applications not using a specific framework, Guardrails provides direct integration through the `Guard` class with custom LLM callables.

### Custom Callable Pattern

```mermaid
graph LR
    subgraph "Application Code"
        App["Application"]
        CustomLLM["Custom LLM Function"]
    end
    
    subgraph "Guardrails Core"
        Guard["Guard()"]
        PromptCallable["PromptCallable<br/>Wrapper"]
        Runner["Runner"]
    end
    
    subgraph "LLM Provider"
        LLMAPI["LLM API<br/>Anthropic/Cohere/etc"]
    end
    
    App --> Guard
    Guard --> PromptCallable
    PromptCallable --> CustomLLM
    CustomLLM --> LLMAPI
    LLMAPI --> CustomLLM
    CustomLLM --> PromptCallable
    PromptCallable --> Runner
    
    style PromptCallable fill:#f9f9f9
```

### Implementation Requirements

Custom LLM callables must conform to one of two signatures:

**Standard Signature (LiteLLM Compatible):**
```python
def custom_llm(messages: List[Dict], **kwargs) -> str:
    # messages: List of message dicts with 'role' and 'content'
    # Returns: String response from LLM
    pass
```

**Legacy Signature (Deprecated):**
```python
def custom_llm(prompt: str, **kwargs) -> str:
    # prompt: Single prompt string
    # Returns: String response from LLM
    pass
```

The Guard class wraps the callable and handles:
- Message formatting
- Streaming support detection
- Error handling and retries
- Token counting

### Error Handling

When a custom callable fails, Guardrails raises a `PromptCallableException`:

[docs/faq.md:19-33]()

Common failure causes:
1. Missing or invalid API keys
2. Incorrect argument signatures
3. Provider API downtime
4. Signature mismatch with expected format

**Sources:** [docs/faq.md:19-33](), [docs/guardrails_ai/faq.md:3-17](), [README.md:216-217]()

## Integration with LiteLLM

Guardrails supports LiteLLM as a unified interface for multiple LLM providers. LiteLLM provides a consistent API across OpenAI, Anthropic, Cohere, and other providers.

### LiteLLM Integration Flow

```mermaid
graph TB
    subgraph "Guard Execution"
        Guard["Guard Instance"]
        Runner["Runner.step()"]
    end
    
    subgraph "LLM Abstraction"
        LiteLLM["LiteLLM Interface<br/>litellm.completion()"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Cohere["Cohere API"]
        Custom["Custom Provider"]
    end
    
    Guard --> Runner
    Runner --> LiteLLM
    LiteLLM --> OpenAI
    LiteLLM --> Anthropic
    LiteLLM --> Cohere
    LiteLLM --> Custom
    
    style LiteLLM fill:#f9f9f9
```

### Usage Pattern

When using LiteLLM with Guardrails, the Guard can accept LiteLLM's standard arguments:

```python
# The Guard forwards arguments to LiteLLM
guard(
    llm_api=litellm.completion,
    model="gpt-4",
    messages=[...],
    temperature=0.7,
    # Any LiteLLM-compatible arguments
)
```

The benefit of LiteLLM integration is provider portability—the same Guard can work with different LLM backends by changing only the `model` parameter.

**Sources:** [docs/faq.md:30](), [README.md:216-217]()

## Server-Based Remote Integration

For production deployments, Guardrails can run as a standalone service that applications interact with via REST API or through a client library.

### Remote Guard Architecture

```mermaid
graph TB
    subgraph "Client Application"
        ClientCode["Application Code"]
        GuardShim["Guard.fetch_guard()<br/>Client Shim"]
    end
    
    subgraph "Network"
        HTTP["HTTP/HTTPS<br/>REST API"]
    end
    
    subgraph "Guardrails Server"
        ServerAPI["Flask API<br/>guardrails.cli.server"]
        ConfigPy["config.py<br/>Guard Definitions"]
        GuardInstance["Guard Instances"]
    end
    
    subgraph "Infrastructure"
        EnvVars["Environment Variables<br/>GUARDRAILS_BASE_URL<br/>GUARDRAILS_API_KEY"]
    end
    
    ClientCode --> GuardShim
    GuardShim --> EnvVars
    GuardShim --> HTTP
    HTTP --> ServerAPI
    ServerAPI --> ConfigPy
    ConfigPy --> GuardInstance
    
    style GuardShim fill:#f9f9f9
    style ServerAPI fill:#f9f9f9
```

### Client Configuration

For Python clients in versions >= 0.6.5:

[docs/getting_started/guardrails_server.md:123-132]()

For older versions (< 0.6.5), configuration uses environment variables:

[docs/getting_started/guardrails_server.md:135-138]()

For versions < 0.5.9, the `settings.use_server` flag is required:

[docs/getting_started/guardrails_server.md:140-148]()

### Remote Validation Benefits

Running Guardrails as a remote service provides:
- **Language independence**: Any language with HTTP client can use Guardrails
- **Centralized configuration**: Guards defined once, used by multiple applications
- **Independent scaling**: Scale validation infrastructure separately from application servers
- **Reduced client dependencies**: Clients don't need to install validators or models

**Sources:** [docs/getting_started/guardrails_server.md:123-148]()

## Integration Best Practices

### Choosing an Integration Pattern

| Scenario | Recommended Approach | Rationale |
|----------|---------------------|-----------|
| Multi-language stack | OpenAI SDK + Server | Language-agnostic HTTP interface |
| Existing LangChain app | LangChain integration | Minimal code changes, native chain support |
| LlamaIndex agent | Callback handler | Validates queries and responses |
| Custom Python app | Direct Guard API | Full control, no external dependencies |
| High-throughput API | Server + OpenAI SDK | Centralized scaling, caching |
| Prototyping | Direct Guard API | Fastest iteration cycle |

### Performance Considerations

When integrating Guardrails:

1. **Use streaming for user-facing applications**: Streaming allows validators to run on partial outputs while the LLM continues generation
2. **Consider server mode for production**: Centralized validation reduces per-request overhead
3. **Monitor validator latency**: Use telemetry to track which validators impact performance
4. **Cache validator models**: Pre-load ML-based validators to avoid cold start penalties

[docs/faq.md:43-58]()

### Error Handling Patterns

Integrations should handle validation failures based on the OnFailAction strategy:

- **EXCEPTION**: Catch validation exceptions and handle at application level
- **FIX**: Validator automatically repairs output, check `validation_passed`
- **FILTER**: Validator removes invalid content, verify completeness
- **REASK**: Guard automatically retries with feedback, monitor iteration count

**Sources:** [docs/faq.md:43-58](), [docs/guardrails_ai/faq.md:26-41]()

---

# Page: Best Practices

# Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)

</details>



**Purpose and Scope**: This page provides practical guidance on error handling, performance optimization, testing strategies, and production deployment patterns for Guardrails applications. For general usage examples, see [Common Validation Patterns](#6.1). For integration with specific LLM frameworks, see [LLM Framework Integrations](#6.2). For production server deployment details, see [Guardrails Server Deployment](#5.3).

---

## Error Handling and Validation Failures

### Understanding Validation Outcomes

Every Guard execution returns a `ValidationOutcome` object that contains comprehensive information about the validation process. Proper error handling begins with inspecting this outcome.

```mermaid
graph TB
    subgraph "Guard Execution Flow"
        GuardCall["guard(llm_api, messages)"]
        ValidationOutcome["ValidationOutcome[OT]"]
    end
    
    subgraph "ValidationOutcome Properties"
        ValidationPassed["validation_passed: bool"]
        ValidatedOutput["validated_output: Optional[OT]"]
        RawLLMOutput["raw_llm_output: Optional[str]"]
        ValidationSummary["validation_summaries: List[ValidationSummary]"]
        ErrorSpans["error_spans_in_output: List[ErrorSpan]"]
        History["call_history: Stack[Call]"]
    end
    
    subgraph "Inspection Methods"
        ErrorSpansMethod["error_spans_in_output()"]
        ToDict["to_dict()"]
        GuardedOutput["guarded_output"]
    end
    
    GuardCall --> ValidationOutcome
    ValidationOutcome --> ValidationPassed
    ValidationOutcome --> ValidatedOutput
    ValidationOutcome --> RawLLMOutput
    ValidationOutcome --> ValidationSummary
    ValidationOutcome --> ErrorSpans
    ValidationOutcome --> History
    
    ValidationOutcome --> ErrorSpansMethod
    ValidationOutcome --> ToDict
    ValidationOutcome --> GuardedOutput
```

**Sources**: [guardrails/guard.py:39](), [guardrails/guard.py:882-932](), [guardrails/guard.py:934-988]()

### OnFailAction Strategies

The `OnFailAction` enum defines how validators handle failures. Choose the appropriate strategy based on your use case:

| OnFailAction | Behavior | Use Case | Token Cost |
|-------------|----------|----------|------------|
| `EXCEPTION` | Raises `ValidationError` immediately | Critical validations; fail-fast scenarios | Low (stops immediately) |
| `REASK` | Prompts LLM to fix the failure | Self-correctable errors; when LLM can improve | High (requires additional LLM calls) |
| `FIX` | Applies validator's fix method | Deterministic fixes (e.g., truncation) | None (local fix) |
| `FILTER` | Removes invalid field/value | Non-critical fields; graceful degradation | None (local filter) |
| `NOOP` | Returns value with validation failure flag | Monitoring/logging; non-blocking validation | None (continues with invalid data) |
| `REFRAIN` | Returns sentinel value | When invalid output should be explicitly marked | None (returns special marker) |

**Key Decision Points**:

```mermaid
graph TD
    Start["Validation Failure"]
    Critical{Is validation<br/>critical?}
    CanFix{Can validator<br/>fix locally?}
    CanLLMFix{Can LLM<br/>self-correct?}
    NeedData{Need field<br/>in output?}
    
    Start --> Critical
    Critical -->|Yes| EXCEPTION["OnFailAction.EXCEPTION"]
    Critical -->|No| CanFix
    CanFix -->|Yes| FIX["OnFailAction.FIX"]
    CanFix -->|No| CanLLMFix
    CanLLMFix -->|Yes| REASK["OnFailAction.REASK"]
    CanLLMFix -->|No| NeedData
    NeedData -->|No| FILTER["OnFailAction.FILTER"]
    NeedData -->|Yes, track failure| NOOP["OnFailAction.NOOP"]
    NeedData -->|Yes, mark invalid| REFRAIN["OnFailAction.REFRAIN"]
```

**Sources**: [guardrails/guard.py:70](), [tests/integration_tests/test_guard.py:256-310](), [tests/integration_tests/test_guard.py:312-362]()

### Exception Handling Pattern

Always wrap Guard calls in try-except blocks when using `OnFailAction.EXCEPTION`:

```python
from guardrails import Guard, OnFailAction
from guardrails.errors import ValidationError

guard = Guard().use(
    SomeValidator, 
    on_fail=OnFailAction.EXCEPTION
)

try:
    outcome = guard.validate("input data")
    if outcome.validation_passed:
        # Use outcome.validated_output
        process_valid_data(outcome.validated_output)
except ValidationError as e:
    # Handle validation failure
    logger.error(f"Validation failed: {e}")
    # Fallback logic
```

**Sources**: [guardrails/guard.py:882-932](), [tests/integration_tests/test_guard.py:21-26]()

### Inspecting Validation Failures

For non-exception failures, inspect the `ValidationOutcome` to understand what failed:

```python
outcome = guard(llm_api=openai.chat.completions.create, messages=messages)

if not outcome.validation_passed:
    # Get specific error details
    for summary in outcome.validation_summaries:
        print(f"Field: {summary.property_path}")
        print(f"Validator: {summary.registered_name}")
        print(f"Error: {summary.error_message}")
    
    # Get error locations in output
    error_spans = outcome.error_spans_in_output()
    for span in error_spans:
        print(f"Error at: {span.start}-{span.end}")
        print(f"Reason: {span.reason}")
```

**Key Properties**:
- `validation_passed`: Boolean indicating overall success
- `validated_output`: Corrected output (may differ from raw output)
- `raw_llm_output`: Original LLM response before validation
- `validation_summaries`: Per-field validation results
- `error_spans_in_output()`: Locations of errors in the output string

**Sources**: [guardrails/guard.py:36-40](), [tests/integration_tests/test_guard.py:286-310]()

---

## Performance Optimization

### Configuring Re-asking Limits

The `num_reasks` parameter controls the maximum number of re-asking iterations. Each re-ask involves an additional LLM call, so set this carefully:

```mermaid
graph LR
    subgraph "num_reasks Configuration"
        Initial["Initial LLM Call"]
        Reask1["Reask 1"]
        Reask2["Reask 2"]
        ReaskN["Reask N"]
        
        Initial -->|"validation fails<br/>on_fail=REASK"| Reask1
        Reask1 -->|"validation fails"| Reask2
        Reask2 -->|"..."| ReaskN
        
        Initial -.->|"num_reasks=0"| Stop1["Stop after initial"]
        Reask1 -.->|"num_reasks=1"| Stop2["Stop after 1 reask"]
        ReaskN -.->|"num_reasks=N"| Stop3["Stop after N reasks"]
    end
    
    subgraph "Token Cost"
        InitialCost["~1000 tokens"]
        ReaskCost["~1000 tokens each"]
        TotalCost["Total = (1 + num_reasks) × ~1000"]
    end
```

**Recommendations**:
- **Development**: `num_reasks=2-3` for testing re-asking logic
- **Production (strict validation)**: `num_reasks=1` for critical fields
- **Production (best effort)**: `num_reasks=0` with `OnFailAction.FIX` or `OnFailAction.NOOP`
- **Cost-sensitive**: Use `Guard.parse()` with `num_reasks=0` for pre-validated output

**Configuration Locations**:

```python
# Method 1: At Guard level (deprecated, but still works)
guard.configure(num_reasks=1)

# Method 2: At call time (recommended)
guard(llm_api=..., num_reasks=1)

# Method 3: At parse time (for pre-generated output)
guard.parse(llm_output, num_reasks=0)
```

**Sources**: [guardrails/guard.py:258-282](), [guardrails/guard.py:882-932](), [guardrails/guard.py:934-988]()

### Full Schema Re-asking vs. Field-Level Re-asking

When re-asking, you can choose between regenerating the entire output or just the failed fields:

```python
# Full schema reask (default for Pydantic models)
guard(
    llm_api=...,
    num_reasks=1,
    full_schema_reask=True  # LLM regenerates entire output
)

# Field-level reask (more efficient)
guard(
    llm_api=...,
    num_reasks=1,
    full_schema_reask=False  # LLM only fixes failed fields
)
```

**Trade-offs**:

| Approach | Token Cost | Context Preservation | Use Case |
|----------|-----------|---------------------|----------|
| `full_schema_reask=True` | High (entire output regenerated) | Poor (LLM may change valid fields) | Complex interdependent fields |
| `full_schema_reask=False` | Low (only failed fields) | Good (valid fields preserved) | Independent field validation |

**Default Behavior**:
- Pydantic models: `full_schema_reask=True` (preserves model consistency)
- RAIL specs: `full_schema_reask=False` (more efficient)

**Sources**: [guardrails/guard.py:689-812](), [tests/integration_tests/test_guard.py:121-252]()

### Validator Metadata Requirements

Validators may require metadata (e.g., reference documents, API keys). Guardrails verifies metadata requirements before calling the LLM, failing fast if requirements are missing:

```python
# Validator declares metadata requirements
@register_validator(name="semantic-similarity")
class SemanticSimilarity(Validator):
    def get_args(self):
        return {"threshold": 0.8}
    
    # Declares required metadata
    _required_metadata_keys = ["reference_text"]

# Guard verifies metadata before LLM call
guard = Guard().use(SemanticSimilarity)

try:
    # This fails immediately (before LLM call) if metadata is missing
    guard.validate("output", metadata={"reference_text": "..."})
except ValueError as e:
    print(f"Missing metadata: {e}")
```

**Best Practice**: Always check metadata requirements in development to avoid runtime failures:

```python
from guardrails.utils.validator_utils import verify_metadata_requirements

missing = verify_metadata_requirements(metadata, guard._validators)
if missing:
    raise ValueError(f"Missing required metadata: {missing}")
```

**Sources**: [guardrails/guard.py:713-718](), [guardrails/utils/validator_utils.py]()

### Streaming for Large Outputs

For long-form text generation, use streaming to validate chunks as they arrive rather than waiting for the complete response:

```python
# Enable streaming
outcome_iterator = guard(
    llm_api=openai.chat.completions.create,
    messages=messages,
    stream=True  # Returns iterator instead of single outcome
)

# Process chunks as they arrive
for partial_outcome in outcome_iterator:
    if partial_outcome.validation_passed:
        # Stream validated chunks to user
        yield partial_outcome.validated_output
```

**Streaming Execution Path**:

```mermaid
graph TB
    GuardCall["guard(stream=True)"]
    StreamRunner["StreamRunner / AsyncStreamRunner"]
    LLMStream["LLM Streaming API"]
    ChunkValidation["validate_stream() on each chunk"]
    ValidationOutcome["yield ValidationOutcome"]
    
    GuardCall --> StreamRunner
    StreamRunner --> LLMStream
    LLMStream -->|"chunk 1"| ChunkValidation
    ChunkValidation --> ValidationOutcome
    LLMStream -->|"chunk 2"| ChunkValidation
    LLMStream -->|"chunk N"| ChunkValidation
```

**Key Classes**:
- Sync streaming: `StreamRunner` at [guardrails/run/stream_runner.py]()
- Async streaming: `AsyncStreamRunner` at [guardrails/run/async_stream_runner.py]()
- Validators must implement `validate_stream()` method for chunk-based validation

**Sources**: [guardrails/guard.py:837-857](), [guardrails/llm_providers.py:215-223]()

### Async Execution

For concurrent validation of multiple inputs, use `AsyncGuard`:

```python
from guardrails import AsyncGuard

guard = AsyncGuard.for_pydantic(OutputModel)

# Validate multiple inputs concurrently
async def validate_batch(inputs):
    tasks = [
        guard(llm_api=async_llm, messages=msg)
        for msg in inputs
    ]
    return await asyncio.gather(*tasks)
```

**Performance Gains**:
- I/O-bound operations: ~10x improvement with 10 concurrent requests
- CPU-bound validation: Minimal improvement (use multiprocessing instead)

**Sources**: [tests/integration_tests/test_async.py:16-90]()

---

## Testing Custom Validators

### Unit Testing Validators

Test validators in isolation by calling their `validate()` method directly:

```python
import pytest
from guardrails import register_validator, Validator
from guardrails.classes.validation.validation_result import PassResult, FailResult

@register_validator(name="two-words", data_type="string")
class TwoWords(Validator):
    def validate(self, value: str, metadata: dict):
        if len(value.split()) != 2:
            return FailResult(error_message="must be exactly two words")
        return PassResult()

# Unit test
def test_two_words_validator():
    validator = TwoWords()
    
    # Test passing case
    result = validator.validate("hello world", {})
    assert isinstance(result, PassResult)
    
    # Test failing case
    result = validator.validate("hello world foo", {})
    assert isinstance(result, FailResult)
    assert "two words" in result.error_message
```

**Test Coverage Checklist**:
- ✅ Valid inputs return `PassResult`
- ✅ Invalid inputs return `FailResult` with descriptive error messages
- ✅ Edge cases (empty strings, special characters, etc.)
- ✅ Metadata requirements (if applicable)
- ✅ `to_prompt()` method returns appropriate reask instructions

**Sources**: [tests/integration_tests/test_assets/validators.py]()

### Integration Testing with Mock LLM

Mock LLM responses to test Guard behavior without API calls:

```python
from guardrails import Guard
from guardrails.classes.llm.llm_response import LLMResponse

def test_guard_with_reask(mocker):
    # Mock the LLM invocation
    mock_invoke_llm = mocker.patch(
        "guardrails.llm_providers.LiteLLMCallable._invoke_llm"
    )
    
    # Define mock responses for each call
    mock_invoke_llm.side_effect = [
        LLMResponse(
            output='{"name": "too many words here"}',  # Fails validation
            prompt_token_count=100,
            response_token_count=50,
        ),
        LLMResponse(
            output='{"name": "valid output"}',  # Passes validation
            prompt_token_count=100,
            response_token_count=50,
        ),
    ]
    
    guard = Guard.for_pydantic(OutputModel)
    outcome = guard(model="gpt-3.5-turbo", messages=[...], num_reasks=1)
    
    # Assert LLM was called twice (initial + 1 reask)
    assert mock_invoke_llm.call_count == 2
    
    # Assert final output is valid
    assert outcome.validation_passed
    assert outcome.validated_output == {"name": "valid output"}
```

**Mock Targets by LLM Type**:

```mermaid
graph TB
    subgraph "LLM Provider Mocking"
        LiteLLM["LiteLLM (OpenAI, etc)"]
        Arbitrary["Custom Callable"]
        AsyncLiteLLM["Async LiteLLM"]
        AsyncArbitrary["Async Custom"]
    end
    
    subgraph "Mock Patch Targets"
        LiteLLMTarget["guardrails.llm_providers.LiteLLMCallable._invoke_llm"]
        ArbitraryTarget["guardrails.llm_providers.ArbitraryCallable._invoke_llm"]
        AsyncLiteLLMTarget["guardrails.llm_providers.AsyncLiteLLMCallable.invoke_llm"]
        AsyncArbitraryTarget["guardrails.llm_providers.AsyncArbitraryCallable.invoke_llm"]
    end
    
    LiteLLM --> LiteLLMTarget
    Arbitrary --> ArbitraryTarget
    AsyncLiteLLM --> AsyncLiteLLMTarget
    AsyncArbitrary --> AsyncArbitraryTarget
```

**Sources**: [tests/integration_tests/test_guard.py:138-252](), [tests/integration_tests/test_async.py:16-49]()

### Testing Re-asking Logic

Verify that your Guard correctly handles re-asking by inspecting the call history:

```python
def test_reask_flow(mocker):
    mock_invoke_llm = mocker.patch(...)
    mock_invoke_llm.side_effect = [
        LLMResponse(output="invalid"),
        LLMResponse(output="valid"),
    ]
    
    guard = Guard.for_pydantic(Model)
    outcome = guard(model="gpt-3.5-turbo", messages=[...], num_reasks=1)
    
    # Inspect history
    call = guard.history.first
    assert call.iterations.length == 2  # Initial + 1 reask
    
    # Check first iteration failed
    first_iter = call.iterations.first
    assert not first_iter.validation_response.get("validation_passed")
    
    # Check reask prompt was generated
    reask_prompt = call.reask_messages.first[1]["content"]
    assert "fix" in reask_prompt.lower()
    
    # Check final output is valid
    assert outcome.validation_passed
```

**Key History Properties**:
- `guard.history`: Stack of all Guard calls
- `call.iterations`: Stack of iterations within a single call
- `call.reask_messages`: List of re-ask prompts generated
- `call.raw_outputs`: List of raw LLM responses
- `call.validation_response`: Final merged validation result

**Sources**: [tests/integration_tests/test_guard.py:186-252](), [guardrails/guard.py:42]()

### Testing Parsing Failures

Test how your Guard handles unparseable LLM output:

```python
def test_parsing_reask(mocker):
    mock_invoke_llm = mocker.patch(...)
    mock_invoke_llm.side_effect = [
        LLMResponse(output="Not valid JSON!"),  # Unparseable
        LLMResponse(output='{"valid": "json"}'),  # Valid
    ]
    
    guard = Guard.for_pydantic(Model)
    outcome = guard(model="gpt-3.5-turbo", messages=[...], num_reasks=1)
    
    # First iteration should have None for guarded_output
    assert guard.history.first.iterations.first.guarded_output is None
    
    # Final output should be valid
    assert outcome.validated_output == {"valid": "json"}
```

**Sources**: [tests/integration_tests/test_parsing.py:14-63]()

---

## Production Deployment Considerations

### Configuration Management

Guardrails uses multiple configuration sources with the following precedence:

```mermaid
graph TB
    subgraph "Configuration Sources (Highest to Lowest Priority)"
        CodeConfig["1. Programmatic Configuration<br/>Guard.configure(), guard() parameters"]
        EnvVars["2. Environment Variables<br/>GUARDRAILS_BASE_URL, OPENAI_API_KEY"]
        ConfigFile["3. .guardrailsrc File<br/>~/.guardrailsrc or project root"]
        Defaults["4. Default Values<br/>Hardcoded in settings"]
    end
    
    subgraph "Configuration Classes"
        SettingsSingleton["settings (global singleton)"]
        RCClass["RC (runtime config)"]
        ContextVars["ContextVar (thread-safe)"]
    end
    
    CodeConfig --> SettingsSingleton
    EnvVars --> SettingsSingleton
    ConfigFile --> RCClass
    Defaults --> SettingsSingleton
    
    RCClass --> SettingsSingleton
    SettingsSingleton --> ContextVars
```

**Production Configuration Pattern**:

```python
# 1. Set global configuration via environment variables
# GUARDRAILS_BASE_URL=https://api.guardrailsai.com
# OPENAI_API_KEY=sk-...

# 2. Initialize Guard with explicit configuration
guard = Guard(
    name="production-guard",
    base_url=os.getenv("GUARDRAILS_BASE_URL"),
    api_key=os.getenv("GUARDRAILS_API_KEY"),
)

# 3. Configure runtime settings
guard.configure(
    num_reasks=1,
    allow_metrics_collection=True,  # Enable telemetry
)

# 4. Use settings.use_server for server-side execution
from guardrails.settings import settings
settings.use_server = True  # Route calls through Guardrails server
```

**Key Configuration Options**:
- `settings.use_server`: Route Guard execution through Guardrails server
- `settings.rc.enable_metrics`: Allow anonymous metrics collection
- `settings.rc.id`: Unique user ID for telemetry
- `settings.rc.token`: Hub authentication token

**Sources**: [guardrails/guard.py:258-282](), [guardrails/guard.py:308-329](), [guardrails/settings.py]()

### Server Deployment with Docker

For production deployments, use the Guardrails server with Docker and Gunicorn:

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
RUN pip install "guardrails-ai[server]"

# Copy guard configurations
COPY guards/ /app/guards/

# Expose server port
EXPOSE 8000

# Run with Gunicorn for production
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "guardrails.server:app"]
```

**Server Architecture**:

```mermaid
graph TB
    subgraph "Client Applications"
        PythonClient["Python Client<br/>settings.use_server=True"]
        OpenAIClient["OpenAI SDK<br/>base_url override"]
        HTTPClient["Direct HTTP Client"]
    end
    
    subgraph "Guardrails Server"
        Gunicorn["Gunicorn WSGI Server<br/>4 workers"]
        Flask["Flask Application<br/>guardrails.server:app"]
        GuardAPI["GuardApi<br/>/guards/:name"]
        ValidateAPI["ValidateApi<br/>/guards/:name/validate"]
    end
    
    subgraph "Backend"
        GuardRegistry["Guard Registry<br/>in-memory or database"]
        ValidatorHub["Validator Hub<br/>site-packages"]
        LLMProviders["LLM Providers<br/>OpenAI, LiteLLM, etc."]
    end
    
    PythonClient -->|"REST API"| Gunicorn
    OpenAIClient -->|"OpenAI-compatible"| Gunicorn
    HTTPClient -->|"HTTP"| Gunicorn
    
    Gunicorn --> Flask
    Flask --> GuardAPI
    Flask --> ValidateAPI
    
    GuardAPI --> GuardRegistry
    ValidateAPI --> GuardRegistry
    ValidateAPI --> ValidatorHub
    ValidateAPI --> LLMProviders
```

**Deployment Steps**:

1. **Configure guards in server**:
```python
# guards/my_guard.py
from guardrails import Guard

guard = Guard(name="my-guard")
guard.use(SomeValidator)
```

2. **Start server**:
```bash
guardrails start --config=./guards/
```

3. **Client configuration**:
```python
# Client application
from guardrails import Guard
from guardrails.settings import settings

settings.use_server = True

guard = Guard(
    name="my-guard",
    base_url="https://your-guardrails-server.com",
    api_key="your-api-key"
)
```

**Sources**: [guardrails/api_client.py:23-121](), [README.md:172-208]()

### Monitoring and Telemetry

Guardrails integrates with OpenTelemetry for distributed tracing:

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# Configure OpenTelemetry
trace.set_tracer_provider(TracerProvider())
tracer_provider = trace.get_tracer_provider()

# Add exporter (e.g., to Jaeger, DataDog, etc.)
otlp_exporter = OTLPSpanExporter(
    endpoint="http://your-collector:4317"
)
tracer_provider.add_span_processor(
    BatchSpanProcessor(otlp_exporter)
)

# Guardrails automatically uses the configured tracer
guard = Guard.for_pydantic(Model)
outcome = guard(...)  # Automatically traced
```

**Traced Operations**:

```mermaid
graph TB
    subgraph "Span Hierarchy"
        GuardCallSpan["guard.__call__<br/>Span: /guard_call"]
        RunnerSpan["Runner.step<br/>Span: /step"]
        LLMCallSpan["LLM Invocation<br/>Span: /llm_call"]
        ValidatorSpan["Validator.validate<br/>Span: /validator"]
        ReaskSpan["Reask Generation<br/>Span: /reask"]
    end
    
    GuardCallSpan --> RunnerSpan
    RunnerSpan --> LLMCallSpan
    RunnerSpan --> ValidatorSpan
    ValidatorSpan --> ReaskSpan
    ReaskSpan --> RunnerSpan
```

**Key Metrics to Track**:
- `guard.call.duration`: Total Guard execution time
- `guard.llm.tokens.prompt`: Prompt tokens consumed
- `guard.llm.tokens.completion`: Completion tokens consumed
- `guard.validation.failures`: Number of validation failures
- `guard.reasks.count`: Number of re-asks performed

**Sources**: [guardrails/telemetry/](), [guardrails/guard.py:76-79]()

### Security Best Practices

**1. API Key Management**:

```python
# ❌ Bad: Hardcoded API keys
guard = Guard(api_key="sk-hardcoded-key")

# ✅ Good: Environment variables
guard = Guard(api_key=os.getenv("GUARDRAILS_API_KEY"))

# ✅ Good: Secrets management system
import boto3
secrets = boto3.client('secretsmanager')
api_key = secrets.get_secret_value(SecretId="guardrails-api-key")
guard = Guard(api_key=api_key)
```

**2. Input Sanitization**:

Always validate user inputs before passing to validators:

```python
import html

def sanitize_input(user_input: str) -> str:
    # Remove HTML/script tags
    sanitized = html.escape(user_input)
    # Limit length
    sanitized = sanitized[:10000]
    return sanitized

# Use sanitized input
outcome = guard.validate(sanitize_input(user_input))
```

**3. Rate Limiting**:

Implement rate limiting for user-facing Guard endpoints:

```python
from functools import wraps
from flask import request
from flask_limiter import Limiter

limiter = Limiter(key_func=lambda: request.remote_addr)

@app.route("/validate")
@limiter.limit("10 per minute")
def validate_endpoint():
    # Guard execution
    pass
```

**4. Validator Isolation**:

Run untrusted validators in separate processes:

```python
from guardrails.validator_base import Validator

# Enable multiprocessing for validators
Validator.run_in_separate_process = True

# Now validators run in isolated processes
guard = Guard().use(UntrustedValidator)
```

**5. Metadata Validation**:

Validate metadata before passing to validators:

```python
from guardrails.utils.validator_utils import verify_metadata_requirements

# Check required metadata
missing_keys = verify_metadata_requirements(metadata, guard._validators)
if missing_keys:
    raise ValueError(f"Missing required metadata: {missing_keys}")

# Sanitize metadata values
safe_metadata = {
    key: sanitize_value(value)
    for key, value in metadata.items()
}

outcome = guard.validate(llm_output, metadata=safe_metadata)
```

**Sources**: [guardrails/guard.py:713-718](), [guardrails/utils/validator_utils.py]()

### Handling LLM Provider Failures

Implement retry logic and fallback strategies for LLM failures:

```python
import backoff
from guardrails.classes.llm.llm_response import LLMResponse
from guardrails.llm_providers import PromptCallableException

@backoff.on_exception(
    backoff.expo,
    (PromptCallableException, ConnectionError),
    max_tries=3
)
def call_guard_with_retry(guard, messages):
    return guard(
        model="gpt-3.5-turbo",
        messages=messages,
        num_reasks=1,
    )

# Use with fallback
try:
    outcome = call_guard_with_retry(guard, messages)
except PromptCallableException as e:
    # Fallback to simpler model or cached response
    outcome = guard.parse(cached_response, num_reasks=0)
```

**LLM Provider Error Handling**:

```mermaid
graph TB
    GuardCall["guard(llm_api, messages)"]
    LLMProvider["LLM Provider Wrapper"]
    ErrorCheck{LLM Call<br/>Successful?}
    RetryLogic["Retry with<br/>Exponential Backoff"]
    FallbackModel["Fallback to<br/>Different Model"]
    CachedResponse["Use Cached<br/>Response"]
    RaiseException["Raise<br/>PromptCallableException"]
    
    GuardCall --> LLMProvider
    LLMProvider --> ErrorCheck
    ErrorCheck -->|No| RetryLogic
    RetryLogic -->|Retry exhausted| FallbackModel
    FallbackModel -->|Also fails| CachedResponse
    CachedResponse -->|No cache| RaiseException
    ErrorCheck -->|Yes| Success["Continue Validation"]
```

**Sources**: [guardrails/llm_providers.py:19-25](), [guardrails/llm_providers.py:146-257]()

---

## Summary

This page covered four key areas for production-ready Guardrails applications:

1. **Error Handling**: Understanding `ValidationOutcome`, choosing appropriate `OnFailAction` strategies, and implementing robust exception handling
2. **Performance Optimization**: Configuring re-asking limits, choosing between full and field-level re-asks, and using streaming/async execution
3. **Testing**: Unit testing validators, mocking LLM responses, and verifying re-asking behavior through call history
4. **Production Deployment**: Managing configuration, deploying with Docker/Gunicorn, implementing monitoring with OpenTelemetry, and following security best practices

For specific validator implementations, see [Creating and Publishing Custom Validators](#4.2). For advanced history tracking and debugging, see [History and Call Tracking](#8.1).

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)
- [tests/integration_tests/applications/test_text2sql.py](tests/integration_tests/applications/test_text2sql.py)
- [tests/unit_tests/test_async_guard.py](tests/unit_tests/test_async_guard.py)
- [tests/unit_tests/test_guard.py](tests/unit_tests/test_guard.py)
- [tests/unit_tests/test_llm_providers.py](tests/unit_tests/test_llm_providers.py)

</details>



This document provides technical information for contributors about the Guardrails AI development workflow, testing practices, and release processes. It covers project structure, dependency management, testing frameworks, CI/CD pipelines, and contribution guidelines.

For information about the system architecture, see [Architecture Overview](#1.2). For API documentation, see [API Reference](#9).

## Project Structure and Dependencies

The Guardrails AI project is structured as a modern Python package using Poetry for dependency management and build orchestration. The codebase follows standard Python packaging conventions with comprehensive tooling for testing and development.

### Repository Structure

**Directory Layout**
```mermaid
graph TD
    subgraph "Root Configuration"
        pyproject["pyproject.toml<br/>Package metadata & dependencies"]
        poetry_lock["poetry.lock<br/>Dependency lock file"]
        makefile["Makefile<br/>Development commands"]
    end
    
    subgraph "Source Code: guardrails/"
        guard_module["guard.py<br/>Guard class"]
        async_guard["async_guard.py<br/>AsyncGuard class"]
        validators_dir["validators/<br/>Built-in validators"]
        llm_providers["llm_providers.py<br/>LLM integrations"]
        cli_module["cli/<br/>CLI commands"]
        hub_dir["hub/<br/>Validator hub"]
    end
    
    subgraph "Tests: tests/"
        unit_tests["unit_tests/<br/>Unit test suite"]
        integration_tests["integration_tests/<br/>Integration test suite"]
        test_assets["test_assets/<br/>Test fixtures & mocks"]
    end
    
    subgraph "CI/CD: .github/workflows/"
        ci_workflow["ci.yml<br/>Main CI pipeline"]
        cli_compat["cli-compatibility.yml<br/>CLI version testing"]
        examples_check["examples_check.yml<br/>Notebook validation"]
    end
    
    pyproject --> poetry_lock
    makefile --> pyproject
```

**Sources:** [pyproject.toml:1-201](), [Makefile:1-73](), [.github/workflows/ci.yml:1-156](), [.github/workflows/cli-compatibility.yml:1-80]()

### Dependency Management

The project uses Poetry for dependency management with multiple optional extras for different use cases. Dependencies are declared in [pyproject.toml:17-114]() with exact versions locked in [poetry.lock]().

**Package Configuration**

| Configuration | Value |
|--------------|-------|
| Package Name | `guardrails-ai` |
| Python Version | `>=3.10,<4.0` |
| Build Backend | `poetry.core.masonry.api` |
| CLI Entry Point | `guardrails = "guardrails.cli:cli"` |
| License | Apache License 2.0 |

**Core Dependencies**
```mermaid
graph LR
    subgraph "Required Dependencies"
        lxml["lxml>=4.9.3<br/>XML parsing for RAIL"]
        openai["openai>=1.30.1<br/>OpenAI integration"]
        pydantic["pydantic>=2.0<br/>Schema validation"]
        typer["typer>=0.9.0<br/>CLI framework"]
        litellm["litellm>=1.37.14<br/>Multi-LLM support"]
        langchain["langchain-core>=1.0<br/>LangChain integration"]
        opentelemetry["opentelemetry-sdk>=1.24<br/>Telemetry"]
    end
```

**Optional Dependency Groups**

| Extra | Dependencies | Use Case |
|-------|-------------|----------|
| `dev` | pytest, pytest-asyncio, pytest-cov, pyright, ruff, pre-commit | Development and testing |
| `sql` | sqlvalidator, sqlalchemy, sqlglot | SQL validation features |
| `vectordb` | faiss-cpu, numpy | Vector database validators |
| `manifest` | manifest-ml | Manifest LLM integration |
| `anthropic` | anthropic | Anthropic/Claude support |
| `huggingface` | transformers, torch, guardrails-jsonformer | HuggingFace models |
| `api` | guardrails-api, boto3 | Server deployment |
| `docs` | mkdocs, mkdocstrings, mkdocs-material | Documentation building |

**Installing Dependencies**

```bash
# Core dependencies only
poetry install

# Development dependencies
make dev  # Equivalent to: poetry install --extras "dev"

# All dependencies including optional extras
make full  # Equivalent to: poetry install --all-extras
```

**Sources:** [pyproject.toml:1-49](), [pyproject.toml:51-114](), [Makefile:39-44]()

## Testing Framework

The Guardrails test suite is organized into unit tests and integration tests, with comprehensive mocking patterns and fixtures. Tests are executed using pytest with support for async testing, coverage reporting, and parameterization.

### Test Organization

**Test Directory Structure**
```mermaid
graph TD
    subgraph "tests/"
        unit_tests_dir["unit_tests/"]
        integration_tests_dir["integration_tests/"]
        test_assets_dir["test_assets/"]
    end
    
    subgraph "Unit Tests: tests/unit_tests/"
        test_guard["test_guard.py<br/>Guard class tests"]
        test_async_guard["test_async_guard.py<br/>AsyncGuard tests"]
        test_llm_providers["test_llm_providers.py<br/>LLM provider mocking"]
        test_validators["test_validators.py<br/>Validator logic"]
    end
    
    subgraph "Integration Tests: tests/integration_tests/"
        test_assets_validators["test_assets/validators.py<br/>Test validator implementations"]
        test_assets_custom_llm["test_assets/custom_llm.py<br/>Mock LLM implementations"]
        test_applications["applications/<br/>End-to-end scenarios"]
    end
    
    subgraph "Test Configuration"
        pytest_ini["pyproject.toml<br/>[tool.pytest.ini_options]"]
        conftest["conftest.py<br/>Shared fixtures"]
    end
    
    unit_tests_dir --> test_guard
    unit_tests_dir --> test_async_guard
    unit_tests_dir --> test_llm_providers
    integration_tests_dir --> test_assets_validators
    integration_tests_dir --> test_assets_custom_llm
    test_assets_dir --> conftest
```

**Sources:** [tests/unit_tests/test_guard.py:1-619](), [tests/unit_tests/test_async_guard.py:1-576](), [tests/unit_tests/test_llm_providers.py:1-514](), [tests/integration_tests/applications/test_text2sql.py:1-47]()

### Test Configuration

The pytest configuration is defined in [pyproject.toml:140-147]():

```toml
[tool.pytest.ini_options]
python_classes = ["Test"]
python_functions = ["test_"]
python_files = ["test_*.py"]
testpaths = ["tests"]
markers = [
    "no_hub_telemetry_mock"
]
```

**Key Testing Patterns**

| Pattern | Implementation | Example |
|---------|---------------|----------|
| **Unit Tests** | Test individual classes/functions in isolation | [tests/unit_tests/test_guard.py:195-246]() |
| **Async Testing** | Use `@pytest.mark.asyncio` decorator | [tests/unit_tests/test_async_guard.py:448-465]() |
| **Mocking** | Use `pytest-mock` for external dependencies | [tests/unit_tests/test_llm_providers.py:23-37]() |
| **Fixtures** | Use `@pytest.fixture` for reusable test data | [tests/unit_tests/test_llm_providers.py:56-82]() |
| **Parameterization** | Use `@pytest.mark.parametrize` for test variations | [tests/unit_tests/test_guard.py:37-92]() |

### Mocking Patterns

**LLM Provider Mocking**

The test suite provides mock implementations for LLM providers to enable testing without real API calls:

```mermaid
graph LR
    subgraph "Mock LLM Implementations"
        MockOpenAILlm["MockOpenAILlm<br/>tests/unit_tests/mocks.py"]
        MockAsyncOpenAILlm["MockAsyncOpenAILlm<br/>Async variant"]
        mock_llm["mock_llm()<br/>Synchronous mock"]
        mock_async_llm["mock_async_llm()<br/>Async mock"]
    end
    
    subgraph "Test Usage"
        test_guard["test_guard.py"]
        test_async_guard["test_async_guard.py"]
        test_llm_providers["test_llm_providers.py"]
    end
    
    MockOpenAILlm --> test_llm_providers
    MockAsyncOpenAILlm --> test_llm_providers
    mock_llm --> test_guard
    mock_async_llm --> test_async_guard
```

**Example: Mocking OpenAI Responses**
```python
# From tests/unit_tests/test_llm_providers.py:23-37
def test_openai_callable_does_not_retry_on_success(mocker):
    llm = MockOpenAILlm()
    succeed_spy = mocker.spy(llm, "succeed")
    
    arbitrary_callable = ArbitraryCallable(
        llm.succeed, messages=[{"role": "user", "content": "Hello"}]
    )
    response = arbitrary_callable()
    
    assert succeed_spy.call_count == 1
    assert isinstance(response, LLMResponse) is True
    assert response.output == "Hello world!"
```

**Validator Mocking**

Custom test validators are defined in [tests/integration_tests/test_assets/validators.py]() for testing validation logic:

- `EndsWith` - Validates string endings
- `LowerCase` - Validates lowercase text
- `OneLine` - Validates single-line strings
- `TwoWords` - Validates two-word strings
- `ValidLength` - Validates string length

**Sources:** [tests/unit_tests/test_llm_providers.py:20-54](), [tests/unit_tests/test_guard.py:11-18](), [tests/unit_tests/test_async_guard.py:9-17]()

### Running Tests

**Makefile Targets**

The [Makefile:16-31]() provides convenient test commands:

```bash
# Run all tests
make test

# Run tests with coverage reporting
make test-cov

# View coverage report in browser
make view-test-cov

# Run basic import tests
make test-basic
```

**Direct pytest Commands**

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/unit_tests/test_guard.py

# Run with coverage
pytest tests/ --cov=./guardrails/ --cov-report=xml

# Run async tests only
pytest tests/ -k "async"

# Run with verbose output
pytest tests/ -v
```

**Test Markers**

Use pytest markers to control test execution:
```bash
# Skip tests marked with no_hub_telemetry_mock
pytest tests/ -m "not no_hub_telemetry_mock"
```

**Sources:** [Makefile:16-31](), [pyproject.toml:140-147](), [.github/workflows/ci.yml:138-147]()

## CI/CD and Release Process

The project implements comprehensive CI/CD pipelines using GitHub Actions with multiple workflows for quality assurance, testing, and release management. All workflows use Poetry for dependency management and run across multiple Python versions.

### CI Pipeline Overview

**Main CI Workflow Architecture**
```mermaid
graph TB
    subgraph "Triggers: .github/workflows/ci.yml"
        push_trigger["Push to main/dev"]
        pr_trigger["Pull Request"]
        manual_trigger["workflow_dispatch"]
    end
    
    subgraph "Quality Jobs (Python 3.10-3.13)"
        license_job["LicenseChecks<br/>liccheck"]
        lint_job["Linting<br/>ruff check/format"]
        type_job["Typing<br/>pyright"]
    end
    
    subgraph "Test Job (Python 3.10-3.13)"
        pytest_job["Pytests<br/>pytest with coverage"]
        codecov_upload["Upload to codecov.io"]
    end
    
    push_trigger --> license_job
    push_trigger --> lint_job
    push_trigger --> type_job
    push_trigger --> pytest_job
    
    pytest_job --> codecov_upload
```

**Sources:** [.github/workflows/ci.yml:1-17](), [.github/workflows/ci.yml:18-156]()

### Quality Gates

The CI system runs four parallel jobs for each Python version (3.10, 3.11, 3.12, 3.13):

**1. License Checks**

Validates that all dependencies use approved licenses:

```yaml
# From .github/workflows/ci.yml:19-46
LicenseChecks:
  runs-on: ubuntu-latest
  strategy:
    matrix:
      python-version: ["3.10", "3.11", "3.12", "3.13"]
  steps:
    - uses: actions/checkout@v4
    - name: Set up Python
    - name: Install Poetry
    - name: Install Dependencies
      run: make dev
    - name: Check license
      run: .venv/bin/liccheck
```

License configuration in [pyproject.toml:154-194]() defines authorized licenses (Apache, MIT, BSD, etc.) and unauthorized licenses (GPL v3).

**2. Linting**

Uses Ruff for code quality and formatting checks:

```yaml
# From .github/workflows/ci.yml:47-72
Linting:
  runs-on: ubuntu-latest
  steps:
    - name: Install Dependencies
      run: make dev
    - name: Lint with ruff
      run: make lint
```

Ruff configuration in [pyproject.toml:133-138]() selects specific error codes:
```toml
[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "E501"]
ignore = ["E731", "E203", "E741"]
```

**3. Type Checking**

Uses Pyright for static type analysis:

```yaml
# From .github/workflows/ci.yml:74-100
Typing:
  runs-on: ubuntu-latest
  steps:
    - name: Install Dependencies
      run: make full
    - name: Static analysis with pyright
      run: make type
```

**4. Test Suite**

Runs comprehensive test suite with coverage reporting:

```yaml
# From .github/workflows/ci.yml:101-156
Pytests:
  runs-on: LargeBois
  steps:
    - name: Create .guardrailsrc
      run: |
        echo 'id="SYSTEM TESTING"' > ~/.guardrailsrc
        echo 'enable_metrics=false' >> ~/.guardrailsrc
    
    - name: Install Dependencies
      run: make full
    
    - name: Run Pytests
      run: make test-cov
    
    - name: Upload to codecov.io
      uses: codecov/codecov-action@v3
      with:
        token: ${{ secrets.CODECOV_TOKEN }}
        file: ./coverage.xml
```

**Sources:** [.github/workflows/ci.yml:19-156](), [pyproject.toml:133-147](), [pyproject.toml:154-194]()

### CLI Compatibility Testing

A dedicated workflow tests CLI commands across different dependency versions to ensure backward compatibility:

**CLI Compatibility Matrix**
```mermaid
graph TD
    subgraph "Test Matrix: .github/workflows/cli-compatibility.yml"
        python_versions["Python: 3.10, 3.11, 3.12, 3.13"]
        typer_versions["Typer: 0.16.0, 0.17.0, 0.18.0, 0.19.2"]
        click_versions["Click: 8.1.0, 8.2.0"]
    end
    
    subgraph "Tested CLI Commands"
        help_cmd["guardrails --help"]
        validate_help["guardrails validate --help"]
        hub_help["guardrails hub --help"]
        configure_help["guardrails configure --help"]
        hub_list["guardrails hub list"]
        validate_rail["guardrails validate spec.rail"]
    end
    
    python_versions --> help_cmd
    typer_versions --> help_cmd
    click_versions --> help_cmd
```

The workflow creates a test RAIL spec and validates it end-to-end:

```bash
# From .github/workflows/cli-compatibility.yml:64-77
cat > test_spec.rail << 'EOF'
<rail version="0.1">
<output>
    <string name="answer" description="A simple answer"/>
</output>
<prompt>
Answer the question: What is 2+2?
</prompt>
</rail>
EOF

echo '{"answer": "4"}' | guardrails validate test_spec.rail -
```

**Sources:** [.github/workflows/cli-compatibility.yml:1-80](), [test_spec.rail:1-8]()

### Example Notebook Validation

A daily workflow validates all example notebooks to ensure they remain functional:

**Notebook Validation Pipeline**
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Matrix as Dynamic Matrix Generator
    participant Notebooks as Example Notebooks
    participant APIs as External APIs
    
    GHA->>Matrix: Run update_notebook_matrix.sh
    Matrix->>Matrix: Scan docs/examples/*.ipynb
    Matrix->>GHA: Generate test matrix (23+ notebooks)
    
    loop For each notebook
        GHA->>Notebooks: jupyter nbconvert --execute
        Notebooks->>APIs: Call OpenAI, Cohere, etc.
        APIs->>Notebooks: Return responses
        Notebooks->>GHA: Report success/failure
    end
```

**Environment Setup**

The notebook validation workflow sets up comprehensive environment:

```yaml
# From .github/workflows/examples_check.yml:19-25
env:
  COHERE_API_KEY: ${{ secrets.COHERE_API_KEY }}
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  HUGGINGFACE_API_KEY: ${{ secrets.HUGGINGFACE_API_KEY }}
  MISTRAL_API_KEY: ${{ secrets.MISTRAL_API_KEY }}
  GUARDRAILS_API_KEY: ${{ secrets.GUARDRAILS_API_KEY }}
  NLTK_DATA: /tmp/nltk_data
```

**Sources:** [.github/workflows/examples_check.yml:1-70](), [.github/workflows/examples_check.yml:17-18]()

### Development Commands

The [Makefile:1-73]() provides standardized development commands:

**Code Quality Commands**
```bash
# Auto-format code with ruff and docformatter
make autoformat

# Run linting checks
make lint

# Run type checking with pyright
make type
```

**Testing Commands**
```bash
# Run all tests
make test

# Run tests with coverage
make test-cov

# View coverage in browser
make view-test-cov

# Run basic import tests
make test-basic
```

**Environment Setup**
```bash
# Install dev dependencies
make dev

# Install all dependencies including extras
make full

# Create fresh environment
make refresh

# Update lock file
make update-lock
```

**Documentation Commands**
```bash
# Serve documentation locally
make docs-serve

# Deploy documentation
make docs-deploy

# Generate API documentation
make docs-gen
```

**Pre-commit Workflow**
```bash
# Run all pre-commit checks
make precommit
# Runs: pyright, make lint, update_notebook_matrix.sh
```

**Sources:** [Makefile:3-73]()

### Release Process

The release process is automated through GitHub Actions when version tags are pushed:

```mermaid
graph LR
    subgraph "Release Trigger"
        tag_push["Push version tag<br/>(e.g., v0.7.2)"]
    end
    
    subgraph "Build Process"
        poetry_build["poetry build<br/>Create wheel & sdist"]
    end
    
    subgraph "Publish"
        poetry_publish["poetry publish<br/>Upload to PyPI"]
        pypi["PyPI Package<br/>guardrails-ai"]
    end
    
    tag_push --> poetry_build
    poetry_build --> poetry_publish
    poetry_publish --> pypi
```

Version number is maintained in [pyproject.toml:3]():
```toml
version = "0.7.2"
```

**Sources:** [pyproject.toml:1-6](), [Makefile:51-52]()

## Documentation and Example Management

The project maintains comprehensive documentation with executable examples that are automatically validated through CI processes.

### Documentation System Architecture

```mermaid
graph TB
    subgraph "Documentation Infrastructure"
        docs_dir["docs/"]
        examples_dir["docs/examples/"]
        overrides_dir["docs/overrides/"]
        main_html["main.html"]
    end
    
    subgraph "Example Notebooks"
        notebook_files["*.ipynb files"]
        competitors_check["competitors_check.ipynb"]
        check_pii["check_for_pii.ipynb"]
        other_examples["22+ other example notebooks"]
    end
    
    subgraph "Automation Scripts"
        run_notebooks["run_notebooks.sh"]
        update_matrix["update_notebook_matrix.sh"]
        notebook_validation["Notebook Execution Validation"]
    end
    
    subgraph "Documentation Tools"
        mkdocs_config["MkDocs configuration"]
        jupyter_integration["Jupyter notebook integration"]
        material_theme["Material theme customization"]
    end
    
    docs_dir --> examples_dir
    docs_dir --> overrides_dir
    overrides_dir --> main_html
    
    examples_dir --> notebook_files
    notebook_files --> competitors_check
    notebook_files --> check_pii
    notebook_files --> other_examples
    
    run_notebooks --> notebook_validation
    update_matrix --> notebook_validation
    
    mkdocs_config --> jupyter_integration
    mkdocs_config --> material_theme
```

**Sources:** [docs/examples/competitors_check.ipynb:1-343](), [docs/examples/check_for_pii.ipynb:1-343](), [docs/overrides/main.html:1-25](), [.github/workflows/scripts/run_notebooks.sh:1-26](), [.github/workflows/scripts/update_notebook_matrix.sh:1-19]()

### Example Notebook Validation Pipeline

The system automatically validates all example notebooks to ensure they remain functional as the codebase evolves. This process uses dynamic matrix generation and comprehensive environment setup.

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant UpdateScript as "update_notebook_matrix.sh"
    participant RunScript as "run_notebooks.sh"
    participant JupyterNB as "Jupyter Notebooks"
    participant GuardrailsAPI as "Guardrails API"
    
    GHA->>UpdateScript: "Generate notebook matrix"
    UpdateScript->>UpdateScript: "Scan docs/examples/*.ipynb"
    UpdateScript->>GHA: "Update workflow matrix"
    
    GHA->>RunScript: "Execute notebook validation"
    RunScript->>JupyterNB: "jupyter nbconvert --execute"
    JupyterNB->>GuardrailsAPI: "Execute validation examples"
    GuardrailsAPI->>JupyterNB: "Return validation results"
    JupyterNB->>RunScript: "Execution status"
    RunScript->>GHA: "Success/failure status"
```

**Sources:** [.github/workflows/examples_check.yml:16-18](), [.github/workflows/scripts/update_notebook_matrix.sh:5-12](), [.github/workflows/scripts/run_notebooks.sh:10-24]()

## Observability and Monitoring

The Guardrails system implements comprehensive observability through context management, telemetry collection, and integration with standard observability tools.

### Telemetry and Tracing Integration

```mermaid
graph TB
    subgraph "Telemetry Collection"
        telemetry_utils_mod["telemetry_utils.py"]
        otel_collector["default_otel_collector_tracer"]
        otlp_tracer["default_otlp_tracer"]
    end
    
    subgraph "Context Tracking"
        context_vars["Context Variables"]
        guard_context["Guard Name Context"]
        tracer_context["Tracer Context"]
        call_context["Call Arguments Context"]
    end
    
    subgraph "OpenTelemetry Integration"
        otel_sdk["opentelemetry-sdk"]
        otlp_grpc["opentelemetry-exporter-otlp-proto-grpc"]
        otlp_http["opentelemetry-exporter-otlp-proto-http"]
    end
    
    subgraph "Documentation Utilities"
        docs_utils_mod["docs_utils.py"]
        text_splitter_cls["TextSplitter class"]
        tiktoken_integration["tiktoken integration"]
        nltk_integration["NLTK integration"]
    end
    
    telemetry_utils_mod --> otel_collector
    telemetry_utils_mod --> otlp_tracer
    
    context_vars --> guard_context
    context_vars --> tracer_context
    context_vars --> call_context
    
    otel_sdk --> otlp_grpc
    otel_sdk --> otlp_http
    
    docs_utils_mod --> text_splitter_cls
    text_splitter_cls --> tiktoken_integration
    docs_utils_mod --> nltk_integration
```

**Sources:** [guardrails/utils/telemetry_utils.py:2-7](), [guardrails/stores/context.py:4-6](), [pyproject.toml:52-54](), [guardrails/utils/docs_utils.py:7-22](), [guardrails/utils/docs_utils.py:41-88]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/docs_utils.py](guardrails/utils/docs_utils.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [guardrails/version.py](guardrails/version.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



This document describes the organization of the guardrails-ai repository, its dependency management approach, and the build system configuration. It provides a technical reference for developers setting up their development environment and understanding how the project's dependencies are structured.

For information about the testing framework and test organization, see [Testing Framework](#7.2). For details about the CI/CD pipeline and release process, see [CI/CD and Release Process](#7.3).

---

## Repository Organization

The guardrails-ai repository follows a standard Python package structure with Poetry-based dependency management. The core package code resides in the `guardrails/` directory, with tests in `tests/`, documentation in `docs/`, and configuration at the root level.

### Top-Level Structure

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Guardrails["guardrails/<br/>Core Package"]
    Root --> Tests["tests/<br/>Test Suite"]
    Root --> Docs["docs/<br/>Documentation"]
    Root --> Config["Configuration Files"]
    Root --> Workflows[".github/workflows/<br/>CI/CD Pipeline"]
    
    Guardrails --> CLI["cli/<br/>CLI Commands"]
    Guardrails --> Validators["validators/<br/>Validator System"]
    Guardrails --> Stores["stores/<br/>Context & History"]
    Guardrails --> Telemetry["telemetry/<br/>Observability"]
    Guardrails --> Utils["utils/<br/>Utilities"]
    
    Config --> PyProject["pyproject.toml"]
    Config --> PoetryLock["poetry.lock"]
    Config --> Makefile["Makefile"]
    Config --> PreCommit[".pre-commit-config.yaml"]
    
    Tests --> Unit["unit_tests/"]
    Tests --> Integration["integration_tests/"]
```

**Sources:** Repository structure inferred from [pyproject.toml:138-140](), [Makefile:1-73](), [.github/workflows/ci.yml:1-177]()

### Core Package Structure

The `guardrails/` directory contains the primary Python package with several key subdirectories:

| Directory | Purpose |
|-----------|---------|
| `cli/` | Command-line interface implementation using Typer |
| `validators/` | Built-in validators and validator base classes |
| `stores/` | Context management and call history storage |
| `telemetry/` | OpenTelemetry integration and metrics collection |
| `utils/` | Shared utility functions and helper modules |
| `classes/` | Core classes like Guard, AsyncGuard, Validator |
| `llm_providers/` | LLM provider integrations and wrappers |
| `schema/` | RAIL, Pydantic, and JSON Schema processing |

**Sources:** [pyproject.toml:138-140](), [guardrails/stores/context.py:1-78]()

---

## Dependency Management with Poetry

The project uses [Poetry](https://python-poetry.org/) as its dependency management and build tool. Poetry provides deterministic builds through lock files and supports both standard PEP 517/518 configuration via `pyproject.toml` and its own extended format.

### Build System Configuration

```mermaid
graph LR
    PyProject["pyproject.toml"]
    PoetryLock["poetry.lock"]
    VirtualEnv[".venv/<br/>Virtual Environment"]
    
    PyProject -->|"poetry lock"| PoetryLock
    PyProject -->|"poetry install"| VirtualEnv
    PoetryLock -->|"poetry install"| VirtualEnv
    
    PyProject -.->|"[build-system]"| Backend["poetry-core>=2.0.0"]
    PyProject -.->|"[project]"| Metadata["Project Metadata"]
    PyProject -.->|"[project.dependencies]"| CoreDeps["Core Dependencies"]
    PyProject -.->|"[project.optional-dependencies]"| OptionalDeps["Optional Dependencies"]
```

The build system is configured in [pyproject.toml:132-134]():

```toml
[build-system]
requires = ["poetry-core>=2.0.0"]
build-backend = "poetry.core.masonry.api"
```

**Sources:** [pyproject.toml:132-140]()

### Poetry vs PEP 621 Dependency Specification

The project uses a hybrid approach, specifying most dependencies in PEP 621 format under `[project.dependencies]` while using Poetry-specific configuration for version-dependent dependencies:

```mermaid
graph TB
    subgraph "PEP 621 Format"
        ProjectDeps["[project.dependencies]<br/>Main dependencies"]
        OptionalDeps["[project.optional-dependencies]<br/>Extra features"]
    end
    
    subgraph "Poetry Format"
        PoetryDeps["[tool.poetry.dependencies]<br/>Version-specific overrides"]
    end
    
    ProjectDeps -->|"Used by pip"| Pip["pip install"]
    OptionalDeps -->|"Used by pip"| Pip
    
    ProjectDeps -->|"Read by Poetry"| Poetry["poetry install"]
    OptionalDeps -->|"Read by Poetry"| Poetry
    PoetryDeps -->|"Version markers"| Poetry
```

The `[tool.poetry.dependencies]` section [pyproject.toml:51-62]() handles special cases like Python version-dependent packages:

```toml
[tool.poetry.dependencies]
python = "^3.10"
urllib3 = [
    { version = ">=1.25.4,<1.27", markers = "python_version < '3.10'" },
    { version = ">=1.25.4,!=2.2.0,<3", markers = "python_version < '3.10'" },
]
```

**Sources:** [pyproject.toml:1-62]()

---

## Core Dependencies

Core dependencies are required for all installations and provide fundamental functionality for the validation framework.

### Dependency Categories

```mermaid
graph TD
    CoreDeps["Core Dependencies"]
    
    CoreDeps --> LLM["LLM Integration"]
    CoreDeps --> Schema["Schema Processing"]
    CoreDeps --> CLI["CLI Framework"]
    CoreDeps --> Utils["Utilities"]
    CoreDeps --> Telemetry["Telemetry"]
    
    LLM --> OpenAI["openai>=1.30.1"]
    LLM --> LiteLLM["litellm>=1.37.14"]
    LLM --> Tiktoken["tiktoken>=0.5.1"]
    
    Schema --> Pydantic["pydantic>=2.0.0"]
    Schema --> LXML["lxml>=4.9.3"]
    Schema --> JSONSchema["jsonschema>=4.22.0"]
    Schema --> JSONRef["jsonref>=1.1.0"]
    
    CLI --> Typer["typer>=0.9.0"]
    CLI --> Click["click>=8.1.0"]
    CLI --> Rich["rich>=13.6.0"]
    
    Utils --> Tenacity["tenacity>=8.1.0"]
    Utils --> Requests["requests>=2.31.0"]
    Utils --> DateUtil["python-dateutil>=2.8.2"]
    Utils --> Faker["faker>=25.2.0"]
    
    Telemetry --> OTEL["opentelemetry-sdk>=1.24.0"]
    Telemetry --> OTLP["opentelemetry-exporter-otlp"]
```

**Sources:** [pyproject.toml:17-49]()

### Key Dependencies by Function

| Dependency | Version | Purpose |
|------------|---------|---------|
| `openai` | >=1.30.1, <2.0.0 | OpenAI API client for LLM integration |
| `litellm` | >=1.37.14, <2.0.0 | Unified interface for multiple LLM providers |
| `pydantic` | >=2.0.0, <3.0 | Schema validation and model definition |
| `lxml` | >=4.9.3, <7.0.0 | RAIL XML parsing |
| `typer` | >=0.9.0, <0.20 | CLI framework (built on Click) |
| `rich` | >=13.6.0, <15.0.0 | Terminal output formatting |
| `tenacity` | >=8.1.0, <10.0.0 | Retry logic for LLM calls |
| `tiktoken` | >=0.5.1, <1.0.0 | Token counting for OpenAI models |
| `jsonschema` | >=4.22.0, <5.0.0 | JSON Schema validation |
| `opentelemetry-sdk` | >=1.24.0, <2.0.0 | Distributed tracing and metrics |
| `guardrails-hub-types` | >=0.0.4, <0.1.0 | Type definitions for Hub validators |
| `guardrails-api-client` | >=0.4.0, <0.5.0 | Client for Guardrails API server |

**Sources:** [pyproject.toml:17-49]()

---

## Optional Dependencies

Optional dependencies extend the core functionality with additional features. They are organized into named "extras" that can be installed as needed.

### Optional Dependency Groups

```mermaid
graph TB
    Optional["Optional Dependencies"]
    
    Optional --> Dev["dev<br/>Development Tools"]
    Optional --> SQL["sql<br/>SQL Validation"]
    Optional --> VectorDB["vectordb<br/>Vector Database"]
    Optional --> LLM["LLM Providers"]
    Optional --> Docs["docs/docs-build<br/>Documentation"]
    Optional --> Server["api<br/>Server Mode"]
    
    Dev --> Pytest["pytest>=7.4.3"]
    Dev --> Pyright["pyright==1.1.334"]
    Dev --> Ruff["ruff>=0.4.1"]
    Dev --> PreCommit["pre-commit>=2.9.3"]
    
    SQL --> SQLValidator["sqlvalidator"]
    SQL --> SQLAlchemy["sqlalchemy>=2.0.9"]
    SQL --> SQLGlot["sqlglot>=19.0.3"]
    
    VectorDB --> FAISS["faiss-cpu>=1.7.4"]
    VectorDB --> NumPy["numpy>=1.25"]
    
    LLM --> Anthropic["anthropic>=0.7.2"]
    LLM --> HuggingFace["transformers>=4.38.0"]
    LLM --> Manifest["manifest-ml>=0.1.8"]
    LLM --> Databricks["mlflow>=2.0.1"]
    
    Server --> API["guardrails-api>=0.1.0a1"]
    Server --> Boto3["boto3>1"]
```

**Sources:** [pyproject.toml:64-127]()

### Extra Installation Commands

The optional dependency groups can be installed using Poetry or pip:

```bash
# Development dependencies
poetry install --extras "dev"
make dev

# All optional dependencies
poetry install --all-extras
make full

# Specific extras
pip install "guardrails-ai[sql,vectordb,anthropic]"
```

### Development Dependencies Detail

The `dev` extra [pyproject.toml:65-78]() includes:

| Package | Purpose |
|---------|---------|
| `pytest` + `pytest-asyncio` + `pytest-cov` + `pytest-mock` | Testing framework and extensions |
| `pyright` | Static type checking (version pinned to 1.1.334) |
| `ruff` | Fast Python linter and formatter |
| `pre-commit` | Git hook framework for code quality |
| `docformatter` | Docstring formatter |
| `twine` | Package upload to PyPI |
| `liccheck` | License compliance checking |
| `lxml-stubs` | Type stubs for lxml |

**Sources:** [pyproject.toml:65-78]()

---

## Python Version Support

The project supports Python 3.9 through 3.12, with special handling for version-specific dependencies.

### Version Support Matrix

```mermaid
graph TB
    Versions["Python Version Support"]
    
    Versions --> Py39["Python 3.9"]
    Versions --> Py310["Python 3.10"]
    Versions --> Py311["Python 3.11"]
    Versions --> Py312["Python 3.12"]
    
    Py39 -.->|"Special handling"| URLLib3_39["urllib3<1.27"]
    Py39 -.->|"Special handling"| Client_39["guardrails-api-client<br/>0.4.0a1"]
    
    Py310 --> Standard["Standard dependencies"]
    Py311 --> Standard
    Py312 --> Standard
    
    Standard --> Client_310["guardrails-api-client>=0.4.0"]
```

The minimum Python version is defined in [pyproject.toml:15]():

```toml
requires-python = ">=3.9,<4.0"
```

Python 3.9 requires special dependency versions due to package compatibility constraints:

```toml
[tool.poetry.dependencies]
python = "^3.10"  # For Poetry annotations
urllib3 = [
    { version = ">=1.25.4,<1.27", markers = "python_version < '3.10'" },
]
guardrails-api-client = [
    { version = ">=0.4.0a1,<0.5.0", markers = "python_version < '3.10'" },
    { version = ">=0.4.0,<0.5.0", markers = "python_version >= '3.10'" },
]
```

**Sources:** [pyproject.toml:15](), [pyproject.toml:51-62]()

---

## Build and Development Configuration

The repository includes several configuration files and tools for development workflow management.

### Development Tools Configuration

```mermaid
graph TB
    Config["Development Configuration"]
    
    Config --> Ruff["tool.ruff<br/>Linting & Formatting"]
    Config --> Pytest["tool.pytest<br/>Test Configuration"]
    Config --> Liccheck["tool.liccheck<br/>License Checking"]
    Config --> Poetry["tool.poetry<br/>Packaging"]
    
    Ruff --> RuffLint["Lint Rules:<br/>E4, E7, E9, F, E501"]
    Ruff --> RuffIgnore["Ignore: E731, E203, E741"]
    
    Pytest --> TestPaths["testpaths = tests/"]
    Pytest --> Markers["Markers:<br/>no_hub_telemetry_mock"]
    
    Liccheck --> Authorized["Authorized Licenses:<br/>Apache, MIT, BSD, etc."]
    Liccheck --> Unauthorized["Unauthorized: GPL v3"]
    
    Poetry --> Packages["Package:<br/>guardrails/"]
    Poetry --> Sources["PyPI Source"]
```

**Sources:** [pyproject.toml:146-210]()

### Makefile Commands

The [Makefile:1-73]() provides convenient shortcuts for common development tasks:

| Command | Purpose |
|---------|---------|
| `make dev` | Install development dependencies and set up pre-commit hooks |
| `make full` | Install all optional dependencies |
| `make lint` | Run ruff linting and format checking |
| `make type` | Run pyright type checking |
| `make test` | Run pytest test suite |
| `make test-cov` | Run tests with coverage reporting |
| `make autoformat` | Auto-format code with ruff and docformatter |
| `make docs-serve` | Serve documentation locally (mkdocs) |
| `make refresh` | Remove and recreate virtual environment |

Example workflow:

```bash
# Initial setup
make dev

# Development cycle
make autoformat  # Format code
make type        # Type check
make lint        # Lint check
make test-cov    # Run tests with coverage
```

**Sources:** [Makefile:1-73]()

---

## CLI Entry Points

The project defines a CLI entry point that makes the `guardrails` command available after installation.

### CLI Entry Point Configuration

```mermaid
graph LR
    Entry["[project.scripts]"]
    Command["guardrails command"]
    Module["guardrails.cli:cli"]
    
    Entry -->|"Defines"| Command
    Command -->|"Maps to"| Module
    
    Module --> Typer["Typer CLI App"]
    Typer --> Subcommands["Subcommands:<br/>configure, hub,<br/>start, validate, etc."]
```

The entry point is defined in [pyproject.toml:129-130]():

```toml
[project.scripts]
guardrails = "guardrails.cli:cli"
```

This configuration makes the `guardrails` command available in the shell after running `pip install guardrails-ai` or `poetry install`.

**Sources:** [pyproject.toml:129-130]()

---

## License Compliance

The project includes automated license checking to ensure all dependencies use approved licenses.

### License Configuration

```mermaid
graph TB
    Liccheck["tool.liccheck"]
    
    Liccheck --> Authorized["Authorized Licenses"]
    Liccheck --> Unauthorized["Unauthorized Licenses"]
    Liccheck --> Level["Level: Paranoid"]
    Liccheck --> Deps["Check Dependencies: True"]
    
    Authorized --> Apache["Apache 2.0"]
    Authorized --> MIT["MIT"]
    Authorized --> BSD["BSD variants"]
    Authorized --> PSF["Python Software Foundation"]
    Authorized --> ISC["ISC"]
    Authorized --> MPL["Mozilla Public License 2.0"]
    
    Unauthorized --> GPL["GPL v3"]
```

The license configuration in [pyproject.toml:164-210]() defines:

- **Authorized licenses**: Apache 2.0, MIT, BSD (various forms), ISC, PSF, MPL 2.0, and others
- **Unauthorized licenses**: GPL v3
- **Level**: Paranoid (strictest checking)
- **Dependencies**: True (checks transitive dependencies)

Special packages with non-standard licenses are explicitly allowed:

```toml
[tool.liccheck.authorized_packages]
aiocache = "0.12.3"        # BSD 3-Clause
aiohappyeyeballs = "2.4.3" # Python Software Foundation
guardrails-api = "*"        # Modified ELASTIC
pondpond = "1.4.1"         # Apache 2.0
```

License checking is run in CI via [.github/workflows/ci.yml:19-52]().

**Sources:** [pyproject.toml:164-210](), [.github/workflows/ci.yml:19-52]()

---

## Context Management

The project uses Python's `contextvars` for thread-safe state management across async boundaries.

### Context Variable System

```mermaid
graph TB
    ContextVars["Context Variables"]
    
    ContextVars --> GuardName["GUARD_NAME_KEY<br/>gr.reserved.guard.name"]
    ContextVars --> Tracer["TRACER_KEY<br/>gr.reserved.tracer"]
    ContextVars --> TracerCtx["TRACER_CONTEXT_KEY<br/>gr.reserved.tracer.context"]
    ContextVars --> DocStore["DOCUMENT_STORE_KEY<br/>gr.reserved.document_store"]
    ContextVars --> CallKwargs["CALL_KWARGS_KEY<br/>gr.reserved.call_kwargs"]
    
    GuardName -->|"Stores"| GName["Active Guard name"]
    Tracer -->|"Stores"| OTel["OpenTelemetry Tracer"]
    TracerCtx -->|"Stores"| Context["OpenTelemetry Context"]
    CallKwargs -->|"Stores"| Kwargs["Call parameters"]
```

The context management system is implemented in [guardrails/stores/context.py:1-78]() and provides functions like:

- `set_guard_name(guard_name)` / `get_guard_name()` - Track the active Guard instance
- `set_tracer(tracer)` / `get_tracer()` - Manage OpenTelemetry tracer
- `set_call_kwargs(kwargs)` / `get_call_kwargs()` - Store call parameters
- `set_context_var(key, value)` / `get_context_var(key)` - Generic context variable access

This system ensures state is properly isolated across async tasks and threads, which is critical for concurrent validation operations.

**Sources:** [guardrails/stores/context.py:1-78](), [guardrails/utils/telemetry_utils.py:1-8]()

---

## CI/CD Integration

The project uses GitHub Actions for continuous integration, with workflows that test against multiple Python versions and dependency combinations.

### CI Workflow Structure

```mermaid
graph TB
    CI["GitHub Actions CI"]
    
    CI --> License["LicenseChecks<br/>Python 3.9-3.12"]
    CI --> Linting["Linting<br/>Python 3.9-3.12"]
    CI --> Typing["Typing<br/>Python 3.9-3.12"]
    CI --> Tests["Pytests<br/>Python 3.9-3.12"]
    CI --> CLI["CLI Compatibility<br/>Matrix Testing"]
    CI --> Notebooks["Notebook Execution<br/>Daily + On Push"]
    
    License -->|"Checks"| Liccheck["liccheck"]
    Linting -->|"Runs"| Ruff["ruff check"]
    Typing -->|"Runs"| Pyright["pyright"]
    Tests -->|"Runs"| Pytest["pytest + coverage"]
    
    CLI -->|"Tests"| TyperVersions["Typer: 0.16-0.19"]
    CLI -->|"Tests"| ClickVersions["Click: 8.1-8.2"]
    
    Notebooks -->|"Executes"| Examples["docs/examples/*.ipynb"]
```

The main CI workflow [.github/workflows/ci.yml:1-177]() runs:

1. **LicenseChecks**: Validates all dependencies use approved licenses
2. **Linting**: Runs `ruff check` and `ruff format --check`
3. **Typing**: Runs `pyright` static type analysis
4. **Pytests**: Executes test suite with coverage reporting to codecov.io

Additional workflows:
- [.github/workflows/cli-compatibility.yml:1-87](): Tests CLI with different Typer/Click version combinations
- [.github/workflows/examples_check.yml:1-70](): Executes example notebooks to ensure they work

**Sources:** [.github/workflows/ci.yml:1-177](), [.github/workflows/cli-compatibility.yml:1-87](), [.github/workflows/examples_check.yml:1-70]()

---

## Dependency Version Constraints

Understanding the version constraints helps maintain compatibility and avoid breaking changes.

### Version Constraint Strategy

The project uses conservative version constraints to balance stability and feature access:

```mermaid
graph TB
    Strategy["Version Constraint Strategy"]
    
    Strategy --> Core["Core Dependencies<br/>Relaxed upper bounds"]
    Strategy --> LLM["LLM Clients<br/>Major version caps"]
    Strategy --> Tooling["Development Tools<br/>Pinned versions"]
    Strategy --> Transitive["Transitive Deps<br/>Poetry lock"]
    
    Core -->|"Example"| Rich["rich>=13.6.0,<15.0.0"]
    Core -->|"Example"| Tenacity["tenacity>=8.1.0,<10.0.0"]
    
    LLM -->|"Example"| OpenAI["openai>=1.30.1,<2.0.0"]
    LLM -->|"Example"| LiteLLM["litellm>=1.37.14,<2.0.0"]
    
    Tooling -->|"Example"| PyrightPin["pyright==1.1.334"]
    
    Transitive -->|"Locked in"| Lock["poetry.lock"]
```

### Key Constraint Rationale

| Package | Constraint | Rationale |
|---------|------------|-----------|
| `pydantic` | >=2.0.0, <3.0 | Major version 2 required, avoid v3 breaking changes |
| `openai` | >=1.30.1, <2.0.0 | Ensure compatibility with modern API, avoid v2 breaks |
| `litellm` | >=1.37.14, <2.0.0 | Recent version for provider support, cap at major |
| `pyright` | ==1.1.334 | Exact pin to ensure consistent type checking |
| `langchain-core` | >=0.1, <0.4 | Broad range for integration flexibility |

The `poetry.lock` file [poetry.lock:1-904096]() contains exact versions for all transitive dependencies, ensuring reproducible builds across environments.

**Sources:** [pyproject.toml:17-127](), [poetry.lock:1-904096]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)
- [tests/integration_tests/applications/test_text2sql.py](tests/integration_tests/applications/test_text2sql.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)
- [tests/unit_tests/test_async_guard.py](tests/unit_tests/test_async_guard.py)
- [tests/unit_tests/test_guard.py](tests/unit_tests/test_guard.py)
- [tests/unit_tests/test_llm_providers.py](tests/unit_tests/test_llm_providers.py)

</details>



## Purpose and Scope

This document covers the testing framework used in Guardrails AI, including test organization, patterns, utilities, and key testing workflows. The framework supports both unit and integration testing of the validation system, LLM integrations, and async workflows.

For information about the core validation system being tested, see [Core Validation System](#2). For deployment and CI/CD processes, see [CI/CD and Release Process](#6.3).

## Test Organization and Structure

The testing framework is organized into two main categories with supporting utilities and mock infrastructure:

```mermaid
graph TB
    subgraph "Test Organization"
        UnitTests["tests/unit_tests/"]
        IntegrationTests["tests/integration_tests/"]
        TestAssets["tests/integration_tests/test_assets/"]
    end
    
    subgraph "Core Test Modules"
        GuardTests["test_guard.py"]
        AsyncGuardTests["test_async_guard.py"] 
        LLMProviderTests["test_llm_providers.py"]
        PythonRailTests["test_python_rail.py"]
        AsyncFlowTests["test_async.py"]
        ParsingTests["test_parsing.py"]
    end
    
    subgraph "Test Infrastructure"
        MockLLMs["Mock LLM Classes"]
        TestFixtures["Pytest Fixtures"]
        ValidationAssets["Validator Test Assets"]
        MockData["Mock Response Data"]
    end
    
    UnitTests --> GuardTests
    UnitTests --> AsyncGuardTests
    UnitTests --> LLMProviderTests
    IntegrationTests --> PythonRailTests
    IntegrationTests --> AsyncFlowTests
    IntegrationTests --> ParsingTests
    TestAssets --> MockLLMs
    TestAssets --> TestFixtures
    TestAssets --> ValidationAssets
    TestAssets --> MockData
```

**Sources:** [tests/unit_tests/test_guard.py:1-619](), [tests/unit_tests/test_async_guard.py:1-576](), [tests/integration_tests/test_python_rail.py:1-256](), [tests/integration_tests/test_async.py:1-361]()

### Unit Tests

Unit tests focus on individual components and are located in `tests/unit_tests/`:

| Test Module | Purpose | Key Classes Tested |
|-------------|---------|-------------------|
| `test_guard.py` | Core Guard functionality | `Guard`, validator configuration |
| `test_async_guard.py` | Async Guard functionality | `AsyncGuard`, async validation flows |
| `test_llm_providers.py` | LLM provider integrations | `ArbitraryCallable`, `AsyncArbitraryCallable` |

### Integration Tests

Integration tests verify end-to-end workflows and are located in `tests/integration_tests/`:

| Test Module | Purpose | Key Workflows Tested |
|-------------|---------|---------------------|
| `test_python_rail.py` | Pydantic model validation | Full validation pipeline with re-asking |
| `test_async.py` | Async validation workflows | Entity extraction with various failure modes |
| `test_parsing.py` | Output parsing and re-asking | JSON parsing failures and recovery |
| `test_pydantic.py` | Pydantic integration | Complex nested model validation |

**Sources:** [tests/integration_tests/test_python_rail.py:98-185](), [tests/integration_tests/test_async.py:16-91](), [tests/integration_tests/test_parsing.py:14-153]()

## Mock Infrastructure and Test Utilities

The testing framework provides comprehensive mocking capabilities to isolate tests from external dependencies:

```mermaid
graph TB
    subgraph "Mock LLM Infrastructure"
        MockOpenAILlm["MockOpenAILlm"]
        MockAsyncOpenAILlm["MockAsyncOpenAILlm"]
        LLMResponse["LLMResponse"]
    end
    
    subgraph "Mocker Patches"
        InvokeLLMPatch["_invoke_llm patches"]
        ArbitraryCallablePatch["ArbitraryCallable patches"]
        AsyncCallablePatch["AsyncArbitraryCallable patches"]
    end
    
    subgraph "Test Data"
        FixtureData["Fixture responses"]
        ValidationResults["Expected validation outputs"]
        ReaskPrompts["Re-ask prompt expectations"]
    end
    
    MockOpenAILlm --> LLMResponse
    MockAsyncOpenAILlm --> LLMResponse
    InvokeLLMPatch --> MockOpenAILlm
    ArbitraryCallablePatch --> FixtureData
    AsyncCallablePatch --> ValidationResults
    LLMResponse --> ReaskPrompts
```

**Sources:** [tests/unit_tests/test_llm_providers.py:20-54](), [tests/integration_tests/test_python_rail.py:99-113](), [tests/integration_tests/test_async.py:19-35]()

### LLM Response Mocking

Tests extensively use the `mocker.patch` mechanism to mock LLM API calls:

```python
# Example pattern from test_python_rail.py
mock_invoke_llm = mocker.patch("guardrails.llm_providers.LiteLLMCallable._invoke_llm")
mock_invoke_llm.side_effect = [
    LLMResponse(
        output=python_rail.LLM_OUTPUT_1_FAIL_GUARDRAILS_VALIDATION,
        prompt_token_count=123,
        response_token_count=1234,
    ),
    LLMResponse(
        output=python_rail.LLM_OUTPUT_2_SUCCEED_GUARDRAILS_BUT_FAIL_PYDANTIC_VALIDATION,
        prompt_token_count=123,
        response_token_count=1234,
    ),
]
```

**Sources:** [tests/integration_tests/test_python_rail.py:99-113](), [tests/integration_tests/test_async.py:19-35](), [tests/integration_tests/test_parsing.py:16-30]()

### Mock LLM Classes

The framework provides dedicated mock LLM implementations:

- `MockOpenAILlm` - Synchronous mock with configurable responses
- `MockAsyncOpenAILlm` - Asynchronous mock for async testing
- Custom callable mocks for different LLM provider patterns

**Sources:** [tests/unit_tests/test_llm_providers.py:23-54](), [tests/unit_tests/mocks.py]()

## Core Testing Patterns

### Guard Configuration Testing

Tests verify Guard initialization and configuration across different input modes:

```mermaid
graph LR
    subgraph "Guard Test Patterns"
        RAILString["for_rail_string()"]
        RAILFile["for_rail()"] 
        PydanticModel["for_pydantic()"]
        StringValidators["from_string()"]
    end
    
    subgraph "Configuration Tests"
        ValidatorChaining["use() and use_many()"]
        OnFailBehavior["OnFailAction testing"]
        MetadataValidation["Required metadata keys"]
        NumReasks["Re-ask limit configuration"]
    end
    
    RAILString --> ValidatorChaining
    RAILFile --> OnFailBehavior
    PydanticModel --> MetadataValidation
    StringValidators --> NumReasks
```

**Sources:** [tests/unit_tests/test_guard.py:195-288](), [tests/unit_tests/test_guard.py:289-411](), [tests/unit_tests/test_async_guard.py:147-249]()

### Validation Pipeline Testing

The framework tests the complete validation pipeline including success and failure paths:

```mermaid
sequenceDiagram
    participant "Test" as T
    participant "MockLLM" as M
    participant "Guard" as G
    participant "Validator" as V
    participant "Assertions" as A
    
    T->>M: Configure mock responses
    T->>G: guard(llm_api=mock_llm)
    G->>M: First LLM call
    M->>G: Invalid response
    G->>V: Validate output
    V->>G: Validation fails
    G->>M: Re-ask LLM call
    M->>G: Valid response
    G->>V: Validate output
    V->>G: Validation passes
    G->>T: Final validated output
    T->>A: Assert validation results
    T->>A: Assert call history
    T->>A: Assert iteration count
```

**Sources:** [tests/integration_tests/test_python_rail.py:136-185](), [tests/integration_tests/test_async.py:40-90](), [tests/integration_tests/test_parsing.py:37-63]()

### Re-asking Flow Testing

Tests verify the re-asking mechanism when validation fails:

- **Initial Response Validation**: Test validation of first LLM response
- **Re-ask Prompt Generation**: Verify correct re-ask prompts are generated
- **Iteration Tracking**: Ensure proper tracking of validation attempts
- **Final Output Validation**: Confirm final validated output correctness

**Sources:** [tests/integration_tests/test_python_rail.py:150-177](), [tests/integration_tests/test_async.py:74-89](), [tests/integration_tests/test_multi_reask.py:9-76]()

## Test Categories and Coverage

### Async Testing Patterns

Async tests use `@pytest.mark.asyncio` and async mock patterns:

```python
@pytest.mark.asyncio
async def test_entity_extraction_with_reask(mocker):
    mock_invoke_llm = mocker.patch(
        "guardrails.llm_providers.AsyncArbitraryCallable.invoke_llm",
    )
    # Configure mock side effects
    guard = AsyncGuard.for_rail_string(entity_extraction.RAIL_SPEC_WITH_REASK)
    final_output = await guard(llm_api=mock_async_llm, num_reasks=1)
    # Assertions on async results
```

**Sources:** [tests/integration_tests/test_async.py:16-49](), [tests/unit_tests/test_async_guard.py:90-109]()

### LLM Provider Testing

Tests cover various LLM provider integrations:

| Provider Type | Test Coverage | Mock Strategy |
|---------------|---------------|---------------|
| OpenAI | Chat and completion APIs | Mock response objects |
| Arbitrary Callable | Custom LLM functions | Function mocking |
| HuggingFace | Model and pipeline APIs | Component mocking |
| LiteLLM | Multi-provider wrapper | Response standardization |
| Manifest | ML infrastructure | Client mocking |

**Sources:** [tests/unit_tests/test_llm_providers.py:161-426](), [tests/unit_tests/test_llm_providers.py:322-356]()

### Validator Testing

Custom validators are tested for:

- **Registration**: Proper validator registration with `@register_validator`
- **Validation Logic**: Core validation functionality
- **Failure Handling**: Different `OnFailAction` behaviors
- **Metadata Requirements**: Required metadata key validation

**Sources:** [tests/unit_tests/test_guard.py:21-102](), [tests/integration_tests/test_python_rail.py:22-37](), [tests/integration_tests/test_parsing.py:134-153]()

## Test Execution and Utilities

### Pytest Configuration and Fixtures

The framework uses pytest fixtures for common test data and configurations:

```python
@pytest.fixture(scope="module")
def openai_chat_mock():
    return ChatCompletion(
        id="",
        choices=[Choice(...)],
        created=0,
        model="",
        object="chat.completion",
        usage=CompletionUsage(...)
    )
```

**Sources:** [tests/unit_tests/test_llm_providers.py:56-83](), [tests/integration_tests/test_async.py:323-347]()

### Assertion Patterns

Tests follow consistent assertion patterns:

- **Validation Results**: Assert `validation_passed` and `validated_output`
- **Call History**: Verify `guard.history` structure and content
- **Iteration Tracking**: Check `call.iterations.length` and individual iterations
- **Token Consumption**: Validate prompt and response token counts
- **Re-ask Messages**: Confirm proper re-ask prompt generation

**Sources:** [tests/integration_tests/test_python_rail.py:144-185](), [tests/integration_tests/test_async.py:46-89](), [tests/integration_tests/test_pydantic.py:50-101]()

### Test Data Management

Test data is organized in `test_assets` modules with structured response data:

- **Mock Responses**: Pre-defined LLM responses for different scenarios
- **Expected Outputs**: Expected validation results for assertions
- **RAIL Specifications**: Test RAIL XML configurations
- **Pydantic Models**: Test model definitions

**Sources:** [tests/integration_tests/test_assets/python_rail.py](), [tests/integration_tests/test_assets/pydantic.py](), [tests/integration_tests/test_assets/string.py]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



This document outlines the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Guardrails AI project. It covers the automated build, test, and deployment processes that ensure code quality and facilitate reliable releases.

## Overview of CI/CD Components

The Guardrails project employs a comprehensive CI/CD pipeline implemented through GitHub Actions workflows. This pipeline automates testing, validation, and release procedures to maintain code quality and streamline deployment.

### CI/CD Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Code Changes"
        commit["Git Commit"]
        PR["Pull Request"]
    end

    subgraph "CI Pipeline"
        CI["GitHub Actions CI Workflow"]
        LicenseChecks["License Compliance Checks"]
        Linting["Code Linting"]
        TypeChecking["Static Type Analysis"]
        UnitTests["Unit Tests & Coverage"]
        ExamplesTest["Example Notebooks Testing"]
    end

    subgraph "Release Process"
        ManualTrigger["Manual Workflow Trigger"]
        BuildPackage["Build Package with Poetry"]
        PublishPyPI["Publish to PyPI"]
    end

    commit --> CI
    PR --> CI
    CI --> LicenseChecks
    CI --> Linting
    CI --> TypeChecking
    CI --> UnitTests
    CI --> ExamplesTest
    
    ManualTrigger --> BuildPackage
    BuildPackage --> PublishPyPI
```

Sources:
- [.github/workflows/ci.yml:1-156]()
- [.github/workflows/examples_check.yml:1-72]()
- [.github/workflows/release_version.yml:1-34]()

## CI Workflow

The continuous integration workflow is defined in the GitHub Actions configuration and runs automatically on code changes.

### Workflow Triggers

```mermaid
flowchart LR
    subgraph "Trigger Events"
        push["Push to main/dev"]
        PR["Pull Request to main/dev/feat/version branches"]
        manual["Manual Trigger"]
    end
    
    push --> CI["CI Workflow"]
    PR --> CI
    manual --> CI
```

The CI workflow triggers on:
- Push events to `main` and `dev` branches
- Pull requests targeting `main`, `dev`, `feat/*`, and version branches (`0.*.*`)
- Manual workflow dispatch

Sources:
- [.github/workflows/ci.yml:3-16]()

### CI Jobs

The CI workflow consists of multiple parallel jobs that run across different Python versions:

| Job | Description | Command | File Reference |
|-----|-------------|---------|---------------|
| License Checks | Validates dependency licenses against allowed list | `liccheck` | [pyproject.toml:139-171]() |
| Linting | Checks code style and format | `make lint` (runs `ruff check` and `ruff format`) | [Makefile:12-14]() |
| Type Checking | Performs static type analysis | `make type` (runs `pyright`) | [Makefile:8-10]() |
| Unit Tests | Runs tests with coverage | `make test-cov` | [Makefile:24-25]() |

Each job runs on multiple Python versions (3.9, 3.10, 3.11, 3.12) to ensure compatibility.

```mermaid
flowchart TD
    CI["CI Workflow"] --> Setup["Setup Actions Runner"]
    Setup --> PyVersions["Python Version Matrix"]
    PyVersions --> py39["Python 3.9"]
    PyVersions --> py310["Python 3.10"]
    PyVersions --> py311["Python 3.11"]
    PyVersions --> py312["Python 3.12"]
    
    py39 & py310 & py311 & py312 --> Install["Install Dependencies"]
    Install --> RunJobs["Execute Jobs"]
    RunJobs --> License["License Checks"]
    RunJobs --> Lint["Linting"]
    RunJobs --> Type["Type Checking"]
    RunJobs --> Test["Unit Tests"]
    
    Test --> Coverage["Generate Coverage Report"]
    Coverage --> UploadCoverage["Upload to Codecov"]
```

Sources:
- [.github/workflows/ci.yml:19-156]()

## Examples Notebook Testing

The CI/CD pipeline includes automatic testing of example notebooks to ensure they run without errors. This helps maintain working documentation and examples for users.

```mermaid
flowchart TD
    Trigger["Trigger\n(Daily Schedule/Push/Manual)"] --> Setup["Setup Environment"]
    Setup --> GuardrailsRC["Create .guardrailsrc Configuration"]
    GuardrailsRC --> InstallDeps["Install Dependencies"]
    InstallDeps --> CreateMatrix["Generate Notebook Matrix"]
    CreateMatrix --> ExecuteNotebooks["Execute Notebooks in Parallel"]
    ExecuteNotebooks --> CheckErrors["Validate No Errors"]
```

The notebook testing uses a matrix strategy where each notebook is tested in parallel:

```mermaid
flowchart LR
    Matrix["Notebook Matrix"] --> NB1["Notebook 1"]
    Matrix --> NB2["Notebook 2"]
    Matrix --> NBN["..."]
    
    NB1 & NB2 & NBN --> Execute["Run jupyter nbconvert"]
    Execute --> Check["Check Exit Code"]
```

Sources:
- [.github/workflows/examples_check.yml:1-72]()
- [.github/workflows/scripts/run_notebooks.sh:1-25]()
- [.github/workflows/scripts/update_notebook_matrix.sh:1-19]()

## Release Process

The release process is triggered manually when ready to publish a new version to PyPI.

```mermaid
flowchart TD
    ManualTrigger["Manual Workflow Dispatch"] --> Checkout["Checkout Repository"]
    Checkout --> SetupPython["Setup Python 3.11.x"]
    SetupPython --> InstallPoetry["Install Poetry"]
    InstallPoetry --> InstallDeps["Install Dependencies (make full)"]
    InstallDeps --> BuildPublish["poetry publish --build"]
    BuildPublish --> PyPI["Package on PyPI"]
```

Sources:
- [.github/workflows/release_version.yml:1-34]()
- [pyproject.toml:1-4]()

## Version Management

The Guardrails version is defined in `pyproject.toml` and accessed programmatically through `guardrails/version.py`:

```mermaid
flowchart LR
    PyProject["pyproject.toml\nversion = \"0.6.6\""] --> ImportLib["importlib.metadata.version"]
    ImportLib --> VersionPy["guardrails/version.py\nGUARDRAILS_VERSION"]
    VersionPy --> CodeUsage["Code Usage"]
```

Sources:
- [pyproject.toml:1-4]()
- [guardrails/version.py:1-4]()

## Documentation Build and Deployment

Documentation generation is part of the CI/CD process, with content being generated from source code, examples, and markdown files.

```mermaid
flowchart TD
    SourceCode["Source Code"] --> DocGeneration["Documentation Generation"]
    Examples["Example Notebooks"] --> DocGeneration
    Markdown["Markdown Files"] --> DocGeneration
    
    DocGeneration --> PyDocs["Generate API Reference"]
    PyDocs --> ProcessNotebooks["Process Notebooks"]
    ProcessNotebooks --> BuildDocs["Build Documentation"]
    BuildDocs --> DeployDocs["Deploy Documentation"]
```

The documentation build process uses several tools:
- PyDocs for API reference generation
- MkDocs for site generation
- Docusaurus for building the final documentation site

Sources:
- [Makefile:33-38]()
- [Makefile:46-49]()
- [package.json:5-17]()
- [docs/pydocs/generate_pydocs.py:1-106]()
- [docusaurus/prebuild.js:1-223]()

## Dependency Management

The project uses Poetry for dependency management, which ensures consistent environments across development and CI/CD.

```mermaid
flowchart TD
    PyProject["pyproject.toml"] --> Dependencies["Dependency Specifications"]
    Dependencies --> Poetry["Poetry"]
    Poetry --> Lock["poetry.lock"]
    Lock --> Install["CI Install Process"]
```

The `pyproject.toml` file defines:
- Core dependencies
- Development dependencies
- Optional extras (e.g., `sql`, `vectordb`, `manifest`, etc.)
- Build system configuration

Sources:
- [pyproject.toml:17-76]()
- [poetry.lock]()

## Testing Infrastructure

The testing infrastructure uses multiple Python tools and frameworks:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| pytest | Unit testing | [pyproject.toml:125-137]() |
| pytest-cov | Coverage reporting | [Makefile:24-25]() |
| ruff | Linting and formatting | [pyproject.toml:121-123]() |
| pyright | Static type checking | [Makefile:8-10]() |
| liccheck | License compliance | [pyproject.toml:139-171]() |

The CI runs tests on a custom runner called "LargeBois" for improved performance:

```mermaid
flowchart LR
    Test["Test Job"] --> Runner["LargeBois Runner"]
    Runner --> Setup["Setup Environment"]
    Setup --> Execute["Execute Tests"]
    Execute --> Coverage["Generate Coverage"]
    Coverage --> Upload["Upload to Codecov"]
```

Sources:
- [.github/workflows/ci.yml:104]()
- [.github/workflows/ci.yml:139-156]()

## Best Practices for Contributors

When contributing to the Guardrails project, developers should follow these practices to ensure their changes pass the CI/CD pipeline:

1. **Run Local Tests**: Before submitting a PR, run the following commands:
   ```
   make lint
   make type
   make test
   ```
   
2. **Format Code**: Use the autoformat command to ensure consistent code style:
   ```
   make autoformat
   ```
   
3. **Check Dependencies**: If adding new dependencies, verify they have compatible licenses as defined in `pyproject.toml`.

4. **Update Documentation**: For new features, update or create documentation and example notebooks.

5. **Version Updates**: When making significant changes, coordinate with maintainers on version updates in `pyproject.toml`.

6. **Follow Branching Strategy**: Create feature branches from `dev` rather than `main`.

Sources:
- [Makefile:3-26]()
- [Makefile:54]()

## CI/CD Telemetry

The Guardrails CI/CD pipeline integrates with OpenTelemetry for monitoring build and test processes:

```mermaid
flowchart TD
    CI["CI Process"] --> Telemetry["OpenTelemetry Tracing"]
    Telemetry --> Context["Context Propagation"]
    Context --> Monitoring["Monitoring and Metrics"]
```

Sources:
- [guardrails/utils/telemetry_utils.py:1-7]()
- [guardrails/stores/context.py:1-77]()

## Common CI Issues and Troubleshooting

| Issue | Possible Causes | Resolution |
|-------|----------------|------------|
| License check failures | New dependency with incompatible license | Review `pyproject.toml` license allowlist |
| Type check errors | Missing type annotations | Add proper type hints |
| Test failures | Breaking changes, environment issues | Run tests locally, check error logs |
| Notebook execution errors | API changes, environment differences | Test notebooks locally |
| Dependency conflicts | Incompatible version requirements | Check `poetry.lock`, update dependencies |

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/actions/reask.py](guardrails/actions/reask.py)
- [guardrails/classes/history/call.py](guardrails/classes/history/call.py)
- [guardrails/classes/history/call_inputs.py](guardrails/classes/history/call_inputs.py)
- [guardrails/classes/history/inputs.py](guardrails/classes/history/inputs.py)
- [guardrails/classes/history/iteration.py](guardrails/classes/history/iteration.py)
- [guardrails/classes/history/outputs.py](guardrails/classes/history/outputs.py)
- [guardrails/classes/llm/llm_response.py](guardrails/classes/llm/llm_response.py)
- [guardrails/classes/validation/validation_result.py](guardrails/classes/validation/validation_result.py)
- [guardrails/classes/validation/validator_logs.py](guardrails/classes/validation/validator_logs.py)
- [guardrails/classes/validation_outcome.py](guardrails/classes/validation_outcome.py)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



This section covers advanced features and internal architecture for power users who need deep integration with Guardrails, performance tuning, observability, or detailed execution tracking. These topics are not required for basic usage but provide critical capabilities for production deployments and debugging complex validation scenarios.

For information about basic Guard usage and validation, see [Core Validation System](#2). For deployment and server configuration, see [CLI and Server](#5).

## Overview

Guardrails provides several advanced subsystems that extend beyond basic validation:

1. **History and Call Tracking** - Detailed execution history including token consumption, validator results, and serialization for persistence
2. **Telemetry and Tracing** - OpenTelemetry integration for distributed tracing and anonymous metrics collection
3. **Context Management** - Thread-safe state propagation using Python's `ContextVar` for async execution
4. **Text Processing Utilities** - Utility functions for text manipulation, chunking, sentence splitting, and prompt generation

These systems work together to provide observability, debugging capabilities, and production-ready performance characteristics.

## Advanced Architecture Overview

```mermaid
graph TB
    subgraph "Execution Layer"
        Guard["Guard/AsyncGuard"]
        Runner["Runner/StreamRunner"]
    end
    
    subgraph "History Tracking"
        Call["Call<br/>guardrails/classes/history/call.py"]
        Iteration["Iteration<br/>guardrails/classes/history/iteration.py"]
        Outputs["Outputs<br/>guardrails/classes/history/outputs.py"]
        ValidatorLogs["ValidatorLogs<br/>guardrails/classes/validation/validator_logs.py"]
    end
    
    subgraph "Context Management"
        ContextStore["ContextVar Store<br/>guardrails/stores/context.py"]
        GuardName["GUARD_NAME_KEY"]
        TracerContext["TRACER_CONTEXT_KEY"]
        CallKwargs["CALL_KWARGS_KEY"]
    end
    
    subgraph "Telemetry"
        Tracer["OpenTelemetry Tracer"]
        Metrics["Metrics Collection"]
        TelemetryUtils["guardrails/utils/telemetry_utils.py"]
    end
    
    subgraph "Serialization"
        ICall["ICall Interface<br/>guardrails_api_client"]
        ApiClient["GuardrailsApiClient<br/>guardrails/api_client.py"]
        RemoteHistory["Remote History Storage"]
    end
    
    Guard --> Runner
    Runner --> Call
    Call --> Iteration
    Iteration --> Outputs
    Outputs --> ValidatorLogs
    
    Guard --> ContextStore
    ContextStore --> GuardName
    ContextStore --> TracerContext
    ContextStore --> CallKwargs
    
    Guard --> Tracer
    Tracer --> Metrics
    Tracer --> TelemetryUtils
    
    Call --> ICall
    ICall --> ApiClient
    ApiClient --> RemoteHistory
```

**Diagram: Advanced Guardrails Architecture**

This diagram shows how advanced subsystems integrate with the core execution layer. The `Call` object serves as the central tracking mechanism, aggregating `Iteration` objects that each contain `Outputs` and `ValidatorLogs`. Context management uses `ContextVar` to propagate state across async boundaries. Telemetry integrates via OpenTelemetry, and serialization enables persistence through the API client.

Sources: [guardrails/classes/history/call.py:1-435](), [guardrails/classes/history/iteration.py:1-266](), [guardrails/stores/context.py:1-78](), [guardrails/api_client.py:1-121]()

---

## History and Call Tracking System

The history tracking system maintains comprehensive records of every Guard execution through a three-tier hierarchy:

```mermaid
graph LR
    subgraph "Call Hierarchy"
        Call["Call<br/>One per Guard.__call__"]
        Iterations["Stack&lt;Iteration&gt;<br/>One per LLM call"]
        Outputs["Outputs<br/>Validation results"]
        ValidatorLogs["List&lt;ValidatorLogs&gt;<br/>Per-validator execution"]
    end
    
    subgraph "Inputs"
        CallInputs["CallInputs<br/>User-provided params"]
        IterationInputs["Inputs<br/>LLM call params"]
    end
    
    subgraph "Token Tracking"
        PromptTokens["prompt_tokens_consumed"]
        CompletionTokens["completion_tokens_consumed"]
        TotalTokens["tokens_consumed"]
    end
    
    subgraph "Status Propagation"
        ValidationResult["ValidationResult<br/>pass/fail"]
        OutputsStatus["Outputs.status<br/>pass/fail/error/not_run"]
        CallStatus["Call.status<br/>Aggregated status"]
    end
    
    Call --> Iterations
    Iterations --> Outputs
    Outputs --> ValidatorLogs
    
    CallInputs --> Call
    IterationInputs --> Iterations
    
    Iterations --> PromptTokens
    Iterations --> CompletionTokens
    Call --> TotalTokens
    
    ValidatorLogs --> ValidationResult
    Outputs --> OutputsStatus
    Call --> CallStatus
```

**Diagram: History Tracking Data Flow**

The `Call` object ([guardrails/classes/history/call.py:31-435]()) is the root of the execution history. It contains a `Stack[Iteration]` where each `Iteration` ([guardrails/classes/history/iteration.py:21-266]()) represents one LLM interaction. Each `Iteration` contains `Outputs` ([guardrails/classes/history/outputs.py:22-244]()) with the raw LLM response, parsed output, validation results, and a list of `ValidatorLogs` ([guardrails/classes/validation/validator_logs.py:14-106]()).

### Key Components

**Call Object Properties:**
- `iterations: Stack[Iteration]` - All validation rounds including reasks
- `inputs: CallInputs` - User-provided parameters from `Guard.__call__`
- `tokens_consumed: Optional[int]` - Total tokens across all iterations
- `status: str` - One of `pass`, `fail`, `error`, `not_run`
- `guarded_output: Optional[Union[str, List, Dict]]` - Final validated output
- `reasks: Stack[ReAsk]` - Unresolved validation failures

**Token Counting:**
Token consumption is aggregated at the `Call` level:
```python
# Call.tokens_consumed aggregates from iterations
iteration_tokens = [i.tokens_consumed for i in self.iterations 
                   if i.tokens_consumed is not None]
return sum(iteration_tokens) if len(iteration_tokens) > 0 else None
```

**Status Propagation:**
Status flows from individual validators → outputs → iterations → call:
1. Each `ValidatorLogs` contains a `ValidationResult` with outcome `"pass"` or `"fail"`
2. `Outputs.status` ([guardrails/classes/history/outputs.py:142-166]()) aggregates validator results
3. `Call.status` ([guardrails/classes/history/call.py:364-373]()) checks for unresolved failures and errors

### Serialization

The history system supports serialization for persistence and remote execution:

```mermaid
graph LR
    subgraph "In-Memory"
        Call["Call"]
        Iteration["Iteration"]
        Outputs["Outputs"]
    end
    
    subgraph "API Interface"
        ICall["ICall<br/>guardrails_api_client"]
        IIteration["IIteration"]
        IOutputs["IOutputs"]
    end
    
    subgraph "Storage"
        JSON["JSON Dict"]
        RemoteAPI["Remote API<br/>GET /guards/{name}/history/{id}"]
    end
    
    Call -->|to_interface| ICall
    Iteration -->|to_interface| IIteration
    Outputs -->|to_interface| IOutputs
    
    ICall -->|to_dict| JSON
    JSON -->|from_dict| ICall
    
    ICall -->|HTTP| RemoteAPI
    RemoteAPI -->|HTTP| ICall
    
    ICall -->|from_interface| Call
```

**Diagram: History Serialization Pipeline**

Each history class implements `to_interface()`, `to_dict()`, `from_interface()`, and `from_dict()` methods ([guardrails/classes/history/call.py:403-434]()) to convert between in-memory objects and API-compatible representations. The `GuardrailsApiClient.get_history()` method ([guardrails/api_client.py:119-120]()) retrieves serialized history from remote Guard deployments.

Sources: [guardrails/classes/history/call.py:31-435](), [guardrails/classes/history/iteration.py:21-266](), [guardrails/classes/history/outputs.py:22-244](), [guardrails/classes/validation/validator_logs.py:14-106](), [guardrails/api_client.py:23-121]()

---

## Telemetry and Observability

Guardrails integrates with OpenTelemetry for distributed tracing and metrics collection. The telemetry system is optional and respects user privacy through anonymous metrics and opt-out mechanisms.

```mermaid
graph TB
    subgraph "Tracer Setup"
        TelemetryUtils["guardrails/utils/telemetry_utils.py"]
        DefaultOTLP["default_otlp_tracer"]
        DefaultCollector["default_otel_collector_tracer"]
    end
    
    subgraph "Context Storage"
        SetTracer["set_tracer<br/>guardrails/stores/context.py"]
        GetTracer["get_tracer"]
        TracerContextVar["TRACER_KEY ContextVar"]
        TracerContext["TRACER_CONTEXT_KEY"]
    end
    
    subgraph "Execution Points"
        Guard["Guard.__call__"]
        Runner["Runner.step"]
        Validators["Validator.validate"]
    end
    
    subgraph "Telemetry Backends"
        OTLP["OTLP Exporter<br/>opentelemetry-exporter-otlp"]
        Collector["OpenTelemetry Collector"]
        MetricsBackend["Metrics Service"]
    end
    
    TelemetryUtils --> DefaultOTLP
    TelemetryUtils --> DefaultCollector
    
    DefaultOTLP --> SetTracer
    SetTracer --> TracerContextVar
    TracerContextVar --> GetTracer
    
    Guard --> GetTracer
    Runner --> GetTracer
    Validators --> GetTracer
    
    GetTracer --> OTLP
    GetTracer --> Collector
    OTLP --> MetricsBackend
    Collector --> MetricsBackend
```

**Diagram: Telemetry Integration Architecture**

Tracers are configured using `default_otlp_tracer()` or `default_otel_collector_tracer()` functions ([guardrails/utils/telemetry_utils.py:1-8]()). The tracer is stored in a `ContextVar` ([guardrails/stores/context.py:23-31]()) and retrieved during execution to create spans.

### OpenTelemetry Configuration

The telemetry system uses the OpenTelemetry SDK with OTLP exporters:

**Dependencies:**
- `opentelemetry-sdk>=1.24.0,<2.0.0` ([pyproject.toml:41]())
- `opentelemetry-exporter-otlp-proto-grpc>=1.24.0,<2.0.0` ([pyproject.toml:42]())
- `opentelemetry-exporter-otlp-proto-http>=1.24.0,<2.0.0` ([pyproject.toml:43]())

**Tracer Setup:**
Tracers are set at the Guard level and propagated through context:
```python
# Store tracer in context
set_tracer(tracer)  # guardrails/stores/context.py:23-24

# Retrieve during execution
tracer = get_tracer()  # guardrails/stores/context.py:27-31
if tracer:
    with tracer.start_as_current_span("validation"):
        # Execute validation
```

**Context Propagation:**
The tracer context is stored separately from the tracer instance:
```python
set_tracer_context(tracer_context)  # guardrails/stores/context.py:34-40
current_context = get_tracer_context()  # guardrails/stores/context.py:43-44
```

This enables distributed tracing across async boundaries and remote API calls.

### Metrics Collection

Guardrails collects anonymous usage metrics when enabled. Configuration is managed through the `.guardrailsrc` file:

**Configuration Options:**
- `enable_metrics=false` - Disables metrics collection ([.github/workflows/ci.yml:131]())
- `no_metrics=false` - Alternative flag for disabling metrics ([.github/workflows/examples_check.yml:35]())

The metrics system respects user privacy by:
1. Collecting only aggregate usage statistics
2. Providing clear opt-out mechanisms
3. Not transmitting sensitive data like prompts or outputs

Sources: [guardrails/utils/telemetry_utils.py:1-8](), [guardrails/stores/context.py:1-78](), [pyproject.toml:41-43](), [.github/workflows/ci.yml:128-131]()

---

## Context Management

Guardrails uses Python's `ContextVar` to maintain thread-safe state across synchronous and asynchronous execution boundaries. This is critical for tracking execution context in multi-threaded or async environments.

```mermaid
graph TB
    subgraph "Context Variables"
        GuardName["GUARD_NAME_KEY<br/>'gr.reserved.guard.name'"]
        Tracer["TRACER_KEY<br/>'gr.reserved.tracer'"]
        TracerCtx["TRACER_CONTEXT_KEY<br/>'gr.reserved.tracer.context'"]
        DocStore["DOCUMENT_STORE_KEY<br/>'gr.reserved.document_store'"]
        CallKwargs["CALL_KWARGS_KEY<br/>'gr.reserved.call_kwargs'"]
    end
    
    subgraph "Setter Functions"
        SetGuardName["set_guard_name"]
        SetTracer["set_tracer"]
        SetTracerContext["set_tracer_context"]
        SetCallKwargs["set_call_kwargs"]
    end
    
    subgraph "Getter Functions"
        GetGuardName["get_guard_name"]
        GetTracer["get_tracer"]
        GetTracerContext["get_tracer_context"]
        GetCallKwargs["get_call_kwargs"]
    end
    
    subgraph "Internal Operations"
        GetContextVar["_get_contextvar"]
        SetContextVar["set_context_var"]
        GetContextVarValue["get_context_var"]
    end
    
    SetGuardName --> SetContextVar
    SetTracer --> SetContextVar
    SetTracerContext --> SetContextVar
    SetCallKwargs --> SetContextVar
    
    SetContextVar --> GuardName
    SetContextVar --> Tracer
    SetContextVar --> TracerCtx
    SetContextVar --> CallKwargs
    
    GetGuardName --> GetContextVarValue
    GetTracer --> GetContextVarValue
    GetTracerContext --> GetContextVarValue
    GetCallKwargs --> GetContextVarValue
    
    GetContextVarValue --> GetContextVar
```

**Diagram: Context Variable Management**

The context store ([guardrails/stores/context.py:1-78]()) defines constants for reserved context keys and provides getter/setter functions for accessing them safely. The internal `_get_contextvar()` function ([guardrails/stores/context.py:60-67]()) looks up `ContextVar` instances by name from the current context.

### ContextVar Implementation

**Core Functions:**
```python
# Set a context variable
def set_context_var(key, value):
    context_var = _get_contextvar(key) or ContextVar(key)
    context_var.set(value)

# Get a context variable
def get_context_var(key):
    context_var = _get_contextvar(key)
    return context_var.get() if context_var else None

# Internal: Find ContextVar by name
def _get_contextvar(key):
    context = copy_context()
    for c_key in context.keys():
        if c_key.name == key:
            return c_key
    return None
```

Sources: [guardrails/stores/context.py:60-77]()

### Reserved Context Keys

| Key | Type | Purpose |
|-----|------|---------|
| `GUARD_NAME_KEY` | `str` | Identifies which Guard instance is executing |
| `TRACER_KEY` | `Optional[Tracer]` | OpenTelemetry tracer for the current execution |
| `TRACER_CONTEXT_KEY` | `Optional[Context]` | OpenTelemetry context for distributed tracing |
| `DOCUMENT_STORE_KEY` | - | Reserved for document storage |
| `CALL_KWARGS_KEY` | `Dict[str, Any]` | Additional keyword arguments from Guard call |

Sources: [guardrails/stores/context.py:8-12]()

### Usage Pattern

Context variables are set at the beginning of Guard execution:
```python
# At Guard initialization or execution start
set_guard_name("my_guard")
set_tracer(tracer_instance)
set_tracer_context(context.get_current())
set_call_kwargs(kwargs)

# During execution, anywhere in the call stack
guard_name = get_guard_name()
tracer = get_tracer()
kwargs = get_call_kwargs()
```

This pattern works across:
- Synchronous function calls
- Asynchronous coroutines
- Thread pool executors
- Multiprocessing (with limitations - contexts don't cross process boundaries)

Sources: [guardrails/stores/context.py:15-57]()

---

## Performance and Optimization

The Guardrails system provides several mechanisms for optimizing performance in production deployments. Key strategies include streaming validation, remote inferencing, and careful management of LLM calls.

### Streaming Validation

Streaming validation processes LLM output as it arrives rather than waiting for complete responses:

```mermaid
graph LR
    subgraph "Stream Source"
        LLMStream["LLM Streaming API"]
        AsyncIterator["AsyncIterator[str]"]
    end
    
    subgraph "Accumulation"
        ContextVarAccum["ContextVar Accumulator"]
        ChunkBuffer["Chunk Buffer"]
    end
    
    subgraph "Validation"
        StreamValidator["Validator.validate_stream"]
        PassResult["PassResult with chunks"]
        FailResult["FailResult with error_spans"]
    end
    
    subgraph "Output"
        StreamRunner["StreamRunner/AsyncStreamRunner"]
        PartialOutput["Partial validated output"]
    end
    
    LLMStream --> AsyncIterator
    AsyncIterator --> ContextVarAccum
    ContextVarAccum --> ChunkBuffer
    
    ChunkBuffer --> StreamValidator
    StreamValidator --> PassResult
    StreamValidator --> FailResult
    
    PassResult --> StreamRunner
    FailResult --> StreamRunner
    StreamRunner --> PartialOutput
```

**Diagram: Streaming Validation Pipeline**

Streaming uses `ContextVar` to maintain state across async chunk processing. The `StreamRunner` passes chunks through validators that implement `validate_stream()` methods. Results include `ErrorSpan` objects ([guardrails/classes/validation/validation_result.py:173-189]()) indicating precise failure locations within the stream.

### Token Optimization

Token consumption tracking helps optimize costs:

**Token Tracking Hierarchy:**
1. `LLMResponse` captures raw token counts from providers ([guardrails/classes/llm/llm_response.py:35-36]())
2. `Iteration` exposes `prompt_tokens_consumed` and `completion_tokens_consumed` ([guardrails/classes/history/iteration.py:82-95]())
3. `Call` aggregates total consumption across reasks ([guardrails/classes/history/call.py:155-189]())

**Example Usage:**
```python
outcome = guard(llm_api, ...)
print(f"Total tokens: {outcome.call.tokens_consumed}")
print(f"Prompt tokens: {outcome.call.prompt_tokens_consumed}")
print(f"Completion tokens: {outcome.call.completion_tokens_consumed}")
```

### Remote Inferencing

The `GuardrailsApiClient` ([guardrails/api_client.py:23-121]()) enables remote validation execution:

**Benefits:**
- Offload compute to dedicated validation servers
- Centralize validator management
- Share validation history across clients

**API Methods:**
```python
client = GuardrailsApiClient(base_url="...", api_key="...")

# Synchronous validation
outcome = client.validate(guard, payload, openai_api_key="...")

# Streaming validation
for chunk in client.stream_validate(guard, payload, openai_api_key="..."):
    process_chunk(chunk)

# Retrieve history
history = client.get_history(guard_name="my_guard", call_id="...")
```

Sources: [guardrails/api_client.py:54-120]()

### Validation Outcome Serialization

The `ValidationOutcome` class ([guardrails/classes/validation_outcome.py:19-136]()) provides the final output with serialization support:

**Key Properties:**
- `validated_output: Optional[OT]` - Final validated output after all stages
- `validation_passed: bool` - Whether validation succeeded
- `reask: Optional[ReAsk]` - Final reask if validation failed
- `validation_summaries: Optional[List[ValidationSummary]]` - Summary of validation results
- `error: Optional[str]` - Error message if validation was interrupted

**Usage:**
```python
outcome = guard(...)

# Iterate over fields
raw, validated, reask, passed, error = outcome

# Access specific fields
if outcome.validation_passed:
    use_output(outcome.validated_output)
else:
    handle_reask(outcome.reask)

# Serialize for transmission
outcome_dict = outcome.to_dict()
```

Sources: [guardrails/classes/validation_outcome.py:19-136](), [guardrails/classes/history/call.py:155-189](), [guardrails/classes/llm/llm_response.py:16-105]()

---

## Integration with Build and Test Systems

Advanced features integrate with the CI/CD pipeline:

### Testing Infrastructure

**Test Coverage:**
- `pytest tests/ --cov=./guardrails/ --cov-report=xml` generates coverage reports ([Makefile:24-25]())
- Coverage uploaded to codecov.io ([.github/workflows/ci.yml:170-177]())
- Matrix testing across Python 3.9-3.12 ([.github/workflows/ci.yml:121]())

**Notebook Validation:**
Example notebooks are executed daily to verify advanced features work end-to-end ([.github/workflows/examples_check.yml:1-70]()). This includes:
- History tracking in interactive environments
- Streaming validation examples
- Remote API integration examples

### CLI Compatibility Testing

Advanced features maintain compatibility across CLI dependency versions:
- Typer versions 0.16.0-0.19.2
- Click versions 8.1.0-8.2.0
- Python versions 3.9-3.12

Sources: [.github/workflows/cli-compatibility.yml:10-87](), [.github/workflows/ci.yml:117-177](), [.github/workflows/examples_check.yml:13-70]()

---

## Summary

The advanced Guardrails subsystems provide production-ready capabilities:

1. **History Tracking** - Complete execution audit trail with token counting and serialization
2. **Telemetry** - OpenTelemetry integration for distributed tracing and metrics
3. **Context Management** - Thread-safe state propagation using `ContextVar`
4. **Performance** - Streaming validation, remote inferencing, and optimization strategies

These systems work together to enable sophisticated use cases like multi-stage validation pipelines, cost tracking, debugging production issues, and integration with enterprise observability platforms.

For detailed documentation on each subsystem, see the individual subsection pages: [History and Call Tracking](#8.1), [Telemetry and Tracing](#8.2), [Context Management](#8.3), and [Performance and Optimization](#8.4).

Sources: [guardrails/classes/history/call.py:1-435](), [guardrails/classes/history/iteration.py:1-266](), [guardrails/stores/context.py:1-78](), [guardrails/utils/telemetry_utils.py:1-8](), [guardrails/api_client.py:1-121](), [guardrails/classes/validation_outcome.py:1-136]()

---

# Page: History and Call Tracking

# History and Call Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/actions/reask.py](guardrails/actions/reask.py)
- [guardrails/classes/history/call.py](guardrails/classes/history/call.py)
- [guardrails/classes/history/call_inputs.py](guardrails/classes/history/call_inputs.py)
- [guardrails/classes/history/inputs.py](guardrails/classes/history/inputs.py)
- [guardrails/classes/history/iteration.py](guardrails/classes/history/iteration.py)
- [guardrails/classes/history/outputs.py](guardrails/classes/history/outputs.py)
- [guardrails/classes/llm/llm_response.py](guardrails/classes/llm/llm_response.py)
- [guardrails/classes/validation/validation_result.py](guardrails/classes/validation/validation_result.py)
- [guardrails/classes/validation/validator_logs.py](guardrails/classes/validation/validator_logs.py)
- [guardrails/classes/validation_outcome.py](guardrails/classes/validation_outcome.py)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)

</details>



## Purpose and Scope

This document describes Guardrails' history and call tracking system, which records detailed information about each Guard execution including LLM calls, validation results, reasks, and outputs. This system is essential for debugging validation failures, analyzing token usage, and understanding the full execution lifecycle of a Guard.

For information about the Guard orchestration layer that creates these history objects, see [Guard and AsyncGuard](#2.1). For details about the validation process itself, see [Validators and Validation Pipeline](#2.2).

## Overview

The history tracking system captures a complete audit trail of every Guard execution. Each time a user invokes `Guard.__call__()`, `Guard.parse()`, or `Guard.validate()`, a new `Call` object is created and stored in the Guard's history. This `Call` contains one or more `Iteration` objects representing the initial validation and any subsequent reasks.

### History Architecture

```mermaid
graph TB
    subgraph "Guard Instance"
        History["guard.history<br/>Stack[Call]"]
    end
    
    subgraph "Call Object"
        Call["Call<br/>id, inputs, exception"]
        Iterations["call.iterations<br/>Stack[Iteration]"]
        CallInputs["call.inputs<br/>CallInputs"]
    end
    
    subgraph "Iteration Object"
        Iteration["Iteration<br/>id, call_id, index"]
        IterInputs["iteration.inputs<br/>Inputs"]
        IterOutputs["iteration.outputs<br/>Outputs"]
    end
    
    subgraph "Outputs Structure"
        RawOutput["raw_output<br/>str"]
        ParsedOutput["parsed_output<br/>Dict/List/str"]
        ValidationResponse["validation_response<br/>Dict/List/str/ReAsk"]
        GuardedOutput["guarded_output<br/>Dict/List/str"]
        ValidatorLogs["validator_logs<br/>List[ValidatorLogs]"]
        LLMResponse["llm_response_info<br/>LLMResponse"]
    end
    
    History --> Call
    Call --> Iterations
    Call --> CallInputs
    Iterations --> Iteration
    Iteration --> IterInputs
    Iteration --> IterOutputs
    IterOutputs --> RawOutput
    IterOutputs --> ParsedOutput
    IterOutputs --> ValidationResponse
    IterOutputs --> GuardedOutput
    IterOutputs --> ValidatorLogs
    IterOutputs --> LLMResponse
```

**Sources:** [guardrails/classes/history/call.py:31-73](), [guardrails/classes/history/iteration.py:21-62](), [guardrails/classes/history/outputs.py:22-82]()

## Data Structures

### Call

The `Call` class represents a single Guard execution and is the top-level container for all execution data.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique identifier for the Call |
| `iterations` | `Stack[Iteration]` | Stack of iterations for each validation step/reask |
| `inputs` | `CallInputs` | User-provided inputs to `Guard.__call__()` or `Guard.parse()` |
| `exception` | `Optional[Exception]` | Exception that interrupted execution, if any |

**Sources:** [guardrails/classes/history/call.py:31-73]()

### Iteration

The `Iteration` class represents a single pass through the validation loop, including one LLM call if applicable.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique identifier for the Iteration |
| `call_id` | `str` | ID of the parent Call |
| `index` | `int` | Index of this iteration within the Call (0-based) |
| `inputs` | `Inputs` | Inputs for this specific iteration |
| `outputs` | `Outputs` | Outputs from this iteration |

**Sources:** [guardrails/classes/history/iteration.py:21-62]()

### Inputs and CallInputs

`Inputs` stores data passed into the validation loop for each iteration. `CallInputs` extends `Inputs` with additional user-provided parameters.

**CallInputs Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm_api` | `Optional[Callable]` | LLM function provided by user |
| `messages` | `Optional[List[Dict]]` | Message history for chat models |
| `prompt_params` | `Optional[Dict]` | Parameters for prompt formatting |
| `num_reasks` | `Optional[int]` | Total number of reasks allowed |
| `metadata` | `Optional[Dict]` | User-provided validation metadata |
| `full_schema_reask` | `Optional[bool]` | Whether to reask with full schema |
| `stream` | `Optional[bool]` | Whether streaming was used |
| `args` | `List[Any]` | Additional LLM arguments |
| `kwargs` | `Dict[str, Any]` | Additional LLM keyword arguments |

**Sources:** [guardrails/classes/history/call_inputs.py:10-40](), [guardrails/classes/history/inputs.py:13-69]()

### Outputs

The `Outputs` class stores all data produced by a validation iteration.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm_response_info` | `Optional[LLMResponse]` | Token counts and streaming info |
| `raw_output` | `Optional[str]` | Exact output from the LLM |
| `parsed_output` | `Optional[Union[str, List, Dict]]` | Output after parsing, before validation |
| `validation_response` | `Optional[Union[str, ReAsk, List, Dict]]` | Response from validation process |
| `guarded_output` | `Optional[Union[str, List, Dict]]` | Valid values after validation with fixes |
| `reasks` | `List[ReAsk]` | Information for constructing reasks |
| `validator_logs` | `List[ValidatorLogs]` | Individual validation results |
| `error` | `Optional[str]` | Error message from exceptions |

**Sources:** [guardrails/classes/history/outputs.py:22-82]()

## Accessing History Data

### Basic Access Patterns

```python
# Access the most recent Call
last_call = guard.history.last

# Access the first Call
first_call = guard.history.first

# Access a specific Call by index
second_call = guard.history.at(1)

# Iterate over all Calls
for call in guard.history:
    print(f"Call {call.id}: {call.status}")
```

**Sources:** [tests/integration_tests/test_guard.py:189-252]()

### Call Properties

The `Call` class provides numerous computed properties for convenient data access:

```mermaid
graph LR
    Call["Call"]
    
    Call --> MessageProps["Message Properties"]
    Call --> OutputProps["Output Properties"]
    Call --> ValidationProps["Validation Properties"]
    Call --> TokenProps["Token Properties"]
    Call --> StatusProps["Status Properties"]
    
    MessageProps --> CompiledMessages["compiled_messages"]
    MessageProps --> ReaskMessages["reask_messages"]
    MessageProps --> Messages["messages"]
    
    OutputProps --> RawOutputs["raw_outputs"]
    OutputProps --> ParsedOutputs["parsed_outputs"]
    OutputProps --> ValidationResponse["validation_response"]
    OutputProps --> FixedOutput["fixed_output"]
    OutputProps --> GuardedOutput["guarded_output"]
    
    ValidationProps --> Reasks["reasks"]
    ValidationProps --> ValidatorLogs["validator_logs"]
    ValidationProps --> FailedValidations["failed_validations"]
    
    TokenProps --> TokensConsumed["tokens_consumed"]
    TokenProps --> PromptTokens["prompt_tokens_consumed"]
    TokenProps --> CompletionTokens["completion_tokens_consumed"]
    
    StatusProps --> Status["status"]
    StatusProps --> Error["error"]
```

**Sources:** [guardrails/classes/history/call.py:74-373]()

#### Message Properties

| Property | Type | Description |
|----------|------|-------------|
| `messages` | `Optional[List[Dict]]` | Original messages provided by user |
| `compiled_messages` | `Optional[List[Dict]]` | Initial messages passed to LLM (formatted) |
| `reask_messages` | `Stack[Messages]` | Compiled messages for each reask iteration |

**Sources:** [guardrails/classes/history/call.py:81-144]()

#### Output Properties

| Property | Type | Description |
|----------|------|-------------|
| `raw_outputs` | `Stack[str]` | Exact outputs from all LLM calls |
| `parsed_outputs` | `Stack[Union[str, List, Dict]]` | Outputs after parsing, before validation |
| `validation_response` | `Optional[Union[str, List, Dict, ReAsk]]` | Aggregated validation responses across iterations |
| `fixed_output` | `Optional[Union[str, List, Dict]]` | Validation response with automatic fixes applied |
| `guarded_output` | `Optional[Union[str, List, Dict]]` | Complete validated output (only if passing or noop) |

**Sources:** [guardrails/classes/history/call.py:192-294]()

#### Validation Properties

| Property | Type | Description |
|----------|------|-------------|
| `reasks` | `Stack[ReAsk]` | ReAsks that could not be automatically fixed |
| `validator_logs` | `Stack[ValidatorLogs]` | Results of all validations across iterations |
| `failed_validations` | `Stack[ValidatorLogs]` | Logs for validations that failed |

**Sources:** [guardrails/classes/history/call.py:297-338]()

#### Token Properties

| Property | Type | Description |
|----------|------|-------------|
| `tokens_consumed` | `Optional[int]` | Total tokens consumed (prompt + completion) |
| `prompt_tokens_consumed` | `Optional[int]` | Total prompt tokens consumed |
| `completion_tokens_consumed` | `Optional[int]` | Total completion tokens consumed |

**Sources:** [guardrails/classes/history/call.py:155-189]()

#### Status and Error Properties

| Property | Type | Description |
|----------|------|-------------|
| `status` | `str` | Call status: "pass", "fail", "error", or "not run" |
| `error` | `Optional[str]` | Error message from exceptions |

The `status` property is computed based on validation results:
- `"pass"`: All validations passed
- `"fail"`: Some validations failed and couldn't be fixed
- `"error"`: An exception occurred during execution
- `"not run"`: No iterations were executed

**Sources:** [guardrails/classes/history/call.py:316-373]()

## Iteration Properties

The `Iteration` class provides convenient access to iteration-specific data:

| Property | Type | Description |
|----------|------|-------------|
| `raw_output` | `Optional[str]` | Exact output from the LLM for this iteration |
| `parsed_output` | `Optional[Union[str, List, Dict]]` | Output after parsing |
| `validation_response` | `Optional[Union[ReAsk, str, List, Dict]]` | Validation response for this iteration |
| `guarded_output` | `Optional[Union[str, List, Dict]]` | Valid values after validation |
| `reasks` | `Sequence[ReAsk]` | ReAsks generated during this iteration |
| `validator_logs` | `List[ValidatorLogs]` | Validation results for this iteration |
| `failed_validations` | `List[ValidatorLogs]` | Failed validations for this iteration |
| `tokens_consumed` | `Optional[int]` | Total tokens for this iteration |
| `prompt_tokens_consumed` | `Optional[int]` | Prompt tokens for this iteration |
| `completion_tokens_consumed` | `Optional[int]` | Completion tokens for this iteration |
| `status` | `str` | Status of this iteration |
| `error` | `Optional[str]` | Error from this iteration |

**Sources:** [guardrails/classes/history/iteration.py:64-187]()

## ValidationOutcome

The `ValidationOutcome` class is the final output returned from Guard execution. It provides a high-level summary of the execution result.

### ValidationOutcome Structure

```mermaid
graph TB
    Guard["Guard.__call__()"]
    
    subgraph "ValidationOutcome"
        CallId["call_id: str"]
        RawLLMOutput["raw_llm_output: Optional[str]"]
        ValidatedOutput["validated_output: Optional[OT]"]
        Reask["reask: Optional[ReAsk]"]
        ValidationPassed["validation_passed: bool"]
        Error["error: Optional[str]"]
        ValidationSummaries["validation_summaries: List[ValidationSummary]"]
    end
    
    Guard --> CallId
    Guard --> RawLLMOutput
    Guard --> ValidatedOutput
    Guard --> Reask
    Guard --> ValidationPassed
    Guard --> Error
    Guard --> ValidationSummaries
```

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `call_id` | `str` | ID of the Call that produced this outcome |
| `raw_llm_output` | `Optional[str]` | Raw, unchanged output from the final LLM call |
| `validated_output` | `Optional[OT]` | Validated and potentially fixed output |
| `reask` | `Optional[ReAsk]` | Final reask if validation continuously failed |
| `validation_passed` | `bool` | Whether the LLM output passed validation |
| `error` | `Optional[str]` | Error message if validation failed |
| `validation_summaries` | `List[ValidationSummary]` | Summaries of validation results |

The `ValidationOutcome` is constructed from the final `Call` state using `ValidationOutcome.from_guard_history()`.

**Sources:** [guardrails/classes/validation_outcome.py:19-99](), [tests/integration_tests/test_guard.py:178-187]()

## ValidatorLogs

The `ValidatorLogs` class records the execution of a single validator on a specific value.

### ValidatorLogs Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `validator_name` | `str` | Class name of the validator |
| `registered_name` | `str` | Snake-cased ID of the validator |
| `property_path` | `str` | JSON path to the property being validated |
| `value_before_validation` | `Any` | Value before validation |
| `value_after_validation` | `Optional[Any]` | Value after validation (may differ if fixed) |
| `validation_result` | `Optional[ValidationResult]` | Result of the validation (PassResult or FailResult) |
| `start_time` | `Optional[datetime]` | Time validation started |
| `end_time` | `Optional[datetime]` | Time validation ended |
| `instance_id` | `Optional[int]` | Unique ID for this validator instance |

**Sources:** [guardrails/classes/validation/validator_logs.py:14-38]()

## Debugging with History

### Example: Inspecting a Failed Validation

```python
# Get the most recent call
call = guard.history.last

# Check the status
print(f"Status: {call.status}")  # "fail"

# Examine what went wrong
for failed_validation in call.failed_validations:
    print(f"Validator: {failed_validation.registered_name}")
    print(f"Property: {failed_validation.property_path}")
    print(f"Value: {failed_validation.value_before_validation}")
    print(f"Error: {failed_validation.validation_result.error_message}")

# View all iterations
for i, iteration in enumerate(call.iterations):
    print(f"\n--- Iteration {i} ---")
    print(f"Raw output: {iteration.raw_output}")
    print(f"Validation response: {iteration.validation_response}")
    print(f"Status: {iteration.status}")
```

**Sources:** [tests/integration_tests/test_guard.py:189-251]()

### Example: Tracking Reasks

```python
call = guard.history.first

# Check how many reasks occurred
print(f"Number of iterations: {call.iterations.length}")
print(f"Initial attempt + {call.iterations.length - 1} reasks")

# View the original prompt
print("Original prompt:")
print(call.compiled_messages[0]["content"])

# View reask prompts
for i, reask_msg in enumerate(call.reask_messages):
    print(f"\nReask {i+1} prompt:")
    print(reask_msg[1]["content"])  # [1] is the user message

# View what triggered each reask
for i, iteration in enumerate(call.iterations):
    if iteration.reasks:
        print(f"\nIteration {i} generated {len(iteration.reasks)} reasks:")
        for reask in iteration.reasks:
            for fail_result in reask.fail_results:
                print(f"  - {fail_result.error_message}")
```

**Sources:** [tests/integration_tests/test_guard.py:192-252](), [tests/integration_tests/test_python_rail.py:150-176]()

### Example: Token Usage Analysis

```python
# Total tokens across all iterations
total_tokens = call.tokens_consumed
prompt_tokens = call.prompt_tokens_consumed
completion_tokens = call.completion_tokens_consumed

print(f"Total tokens: {total_tokens}")
print(f"Prompt tokens: {prompt_tokens}")
print(f"Completion tokens: {completion_tokens}")

# Per-iteration breakdown
for i, iteration in enumerate(call.iterations):
    print(f"\nIteration {i}:")
    print(f"  Prompt tokens: {iteration.prompt_tokens_consumed}")
    print(f"  Completion tokens: {iteration.completion_tokens_consumed}")
    print(f"  Total: {iteration.tokens_consumed}")
```

**Sources:** [guardrails/classes/history/call.py:155-189](), [guardrails/classes/history/iteration.py:73-95](), [tests/integration_tests/test_guard.py:197-199]()

## Validation Response Merging

When multiple reasks occur, Guardrails merges the validation responses from each iteration to create a comprehensive view of the validated output.

### Merge Flow

```mermaid
graph TB
    Iter0["Iteration 0<br/>validation_response"]
    Iter1["Iteration 1<br/>validation_response"]
    Iter2["Iteration 2<br/>validation_response"]
    
    Merge1["merge_reask_output()"]
    Merge2["merge_reask_output()"]
    
    Final["call.validation_response<br/>Merged result"]
    
    Iter0 --> Merge1
    Iter1 --> Merge1
    Merge1 --> Merge2
    Iter2 --> Merge2
    Merge2 --> Final
    
    Note["Note: Only applies when<br/>full_schema_reask=False<br/>and output is Dict/List"]
```

The merging process:
1. Starts with the first iteration's validation response
2. For each subsequent iteration, calls `merge_reask_output()` to combine responses
3. Field-level reasks are replaced with corrected values from later iterations
4. Top-level ReAsks (SkeletonReAsk, NonParseableReAsk) are not merged

**When merging does NOT occur:**
- `full_schema_reask=True` (full schema is reasked each time)
- Only one iteration exists
- Output is a top-level `ReAsk` (SkeletonReAsk or NonParseableReAsk)
- Output is a string

**Sources:** [guardrails/classes/history/call.py:210-252](), [guardrails/actions/reask.py:1-102]()

## History Persistence

The history system supports serialization to and from dictionaries for persistence:

```python
# Serialize Call to dict
call_dict = call.to_dict()

# Deserialize Call from dict
restored_call = Call.from_dict(call_dict)

# Same for Iteration, Outputs, etc.
iteration_dict = iteration.to_dict()
restored_iteration = Iteration.from_dict(iteration_dict)
```

All history classes implement `to_dict()` and `from_dict()` methods for persistence and transmission over APIs.

**Sources:** [guardrails/classes/history/call.py:411-434](), [guardrails/classes/history/iteration.py:234-265](), [guardrails/classes/history/outputs.py:197-243]()

## Summary

The history tracking system provides comprehensive observability into Guard execution:

- **Call**: Top-level container representing a single Guard execution
- **Iteration**: Individual validation passes, including LLM calls and validation
- **Outputs**: Detailed validation outputs including logs and token counts
- **ValidationOutcome**: High-level summary returned to users
- **ValidatorLogs**: Granular logs for each validator execution

This data enables debugging, performance analysis, and audit trails for production LLM applications.

**Sources:** [guardrails/classes/history/call.py:31-434](), [guardrails/classes/history/iteration.py:21-265](), [guardrails/classes/history/outputs.py:22-243](), [guardrails/classes/validation_outcome.py:19-136]()

---

# Page: Telemetry and Tracing

# Telemetry and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



This document covers the telemetry and tracing infrastructure in Guardrails, which provides observability into Guard execution, validator performance, and system usage. The system captures distributed traces of validation workflows and collects usage analytics for continuous improvement.

For information about call history and execution tracking, see [History and Call Tracking](#7.2).

## System Architecture

Guardrails implements two parallel telemetry systems that serve different purposes and can operate independently:

```mermaid
graph TB
    subgraph "Guard Execution Flow"
        GuardCall["Guard.__call__()"]
        RunnerStep["Runner.step()"]
        ValidatorCall["Validator.validate()"]
        LLMCall["LLM API Call"]
        
        GuardCall --> RunnerStep
        RunnerStep --> ValidatorCall
        RunnerStep --> LLMCall
    end
    
    subgraph "OpenTelemetry Tracing"
        OTELTracer["trace.get_tracer()"]
        GuardSpan["guard span"]
        StepSpan["step span"]
        ValidatorSpan["validator span"]
        CallSpan["call span"]
        
        OTELTracer --> GuardSpan
        GuardSpan --> StepSpan
        StepSpan --> ValidatorSpan
        StepSpan --> CallSpan
    end
    
    subgraph "Hub Telemetry System"
        HubTelemetry["HubTelemetry singleton"]
        HubTracer["hub._tracer"]
        GuardCallSpan["/guard_call span"]
        ValidatorUsageSpan["/validator_usage span"]
        
        HubTelemetry --> HubTracer
        HubTracer --> GuardCallSpan
        HubTracer --> ValidatorUsageSpan
    end
    
    subgraph "External Systems"
        OTELCollector["OTEL Collector"]
        AWSEndpoint["AWS Lambda Endpoint"]
        MLFlowBackend["MLFlow Backend"]
    end
    
    GuardCall -.-> GuardSpan
    RunnerStep -.-> StepSpan
    ValidatorCall -.-> ValidatorSpan
    LLMCall -.-> CallSpan
    
    GuardCall -.-> GuardCallSpan
    ValidatorCall -.-> ValidatorUsageSpan
    
    GuardSpan --> OTELCollector
    GuardCallSpan --> AWSEndpoint
    
    GuardSpan -.-> MLFlowBackend
```

Sources: [guardrails/telemetry/guard_tracing.py:178-208](), [guardrails/utils/hub_telemetry_utils.py:21-100](), [guardrails/hub_telemetry/hub_tracing.py:123-154]()

The system consists of two independent tracing infrastructures:

| System | Purpose | Backend | Configuration |
|--------|---------|---------|---------------|
| **OpenTelemetry Tracing** | Distributed tracing of validation workflows | Configurable OTEL collectors | `settings.disable_tracing` |
| **Hub Telemetry** | Usage analytics and metrics collection | AWS Lambda endpoint | `settings.rc.enable_metrics` |

## OpenTelemetry Integration

The primary tracing system uses OpenTelemetry to capture detailed execution traces across the validation pipeline. Traces are organized hierarchically with spans for different execution levels.

### Span Hierarchy

```mermaid
graph TD
    GuardSpan["guard span<br/>name: 'guard'<br/>type: 'guardrails/guard'"]
    StepSpan["step span<br/>name: 'step'<br/>type: 'guardrails/guard/step'"]
    CallSpan["call span<br/>name: 'call'<br/>type: 'guardrails/guard/step/call'"]
    ValidatorSpan["validator span<br/>name: '{validator_name}.validate'<br/>type: 'guardrails/guard/step/validator'"]
    
    GuardSpan --> StepSpan
    StepSpan --> CallSpan
    StepSpan --> ValidatorSpan
    
    subgraph "Span Attributes"
        GuardAttrs["• guardrails.version<br/>• guard.name<br/>• validation_passed<br/>• number_of_reasks<br/>• token_consumption"]
        StepAttrs["• step.index<br/>• input.value<br/>• output.value"]
        ValidatorAttrs["• validator.name<br/>• validator.on_fail<br/>• validator.instance_id"]
    end
    
    GuardSpan -.-> GuardAttrs
    StepSpan -.-> StepAttrs
    ValidatorSpan -.-> ValidatorAttrs
```

Sources: [guardrails/telemetry/guard_tracing.py:41-88](), [guardrails/telemetry/runner_tracing.py:46-77](), [guardrails/telemetry/validator_tracing.py:28-87]()

### Trace Collection Points

The system automatically instruments key execution points using decorators and context managers:

**Instrumentation Decorators and Functions:**

| Execution Point | Instrumentation | Source Location | Span Type |
|----------------|-----------------|-----------------|-----------|
| Guard Execution | `trace_guard_execution()` | Guard `_execute` methods | `guardrails/guard` |
| Runner Steps | `@trace_step` | `Runner.step()`, `StreamRunner.step()` | `guardrails/guard/step` |
| Validator Calls | `@trace_validator` | `Validator.validate()` | `guardrails/guard/step/validator` |
| LLM Calls | `@trace_call` | `Runner.call()` | `guardrails/guard/step/call` |
| LLM Operations | `trace_operation()` | LLM provider wrappers | generic operation span |
| LLM-Specific Data | `trace_llm_call()` | LLM provider wrappers | adds LLM semantic attributes |

**LLM Provider Instrumentation Example:**

The `trace_operation()` and `trace_llm_call()` functions are used throughout LLM provider implementations to capture invocation details:

```python
# In LiteLLMCallable._invoke_llm
trace_operation(
    input_mime_type="application/json",
    input_value={**kwargs, "model": model}
)

trace_llm_call(
    input_messages=kwargs.get("messages"),
    invocation_parameters={**kwargs, "model": model},
    function_call=kwargs.get("function_call")
)

# ... LLM call ...

trace_llm_call(
    output_messages=[choice.message for choice in response.choices],
    token_count_completion=completion_tokens,
    token_count_prompt=prompt_tokens
)
```

Sources: [guardrails/telemetry/guard_tracing.py:169-208](), [guardrails/telemetry/runner_tracing.py:79-108](), [guardrails/telemetry/validator_tracing.py:89-153](), [guardrails/llm_providers.py:182-252]()

### OpenInference Semantic Conventions

The system integrates with OpenInference semantic conventions to provide standardized span attributes for LLM applications:

**OpenInference Attribute Functions**

```mermaid
graph TB
    TraceOperation["trace_operation()"]
    TraceLLMCall["trace_llm_call()"]
    CurrentSpan["get_span()"]
    
    subgraph "Generic Operation Attributes"
        InputValue["input.value"]
        InputMime["input.mime_type"]
        OutputValue["output.value"]
        OutputMime["output.mime_type"]
    end
    
    subgraph "LLM-Specific Attributes"
        ModelName["llm.model_name"]
        InputMessages["llm.input_messages.{idx}.message.content"]
        OutputMessages["llm.output_messages.{idx}.message.content"]
        TokenCountPrompt["llm.token_count.prompt"]
        TokenCountCompletion["llm.token_count.completion"]
        TokenCountTotal["llm.token_count.total"]
        FunctionCall["llm.function_call"]
    end
    
    TraceOperation --> CurrentSpan
    TraceLLMCall --> CurrentSpan
    CurrentSpan --> InputValue
    CurrentSpan --> OutputValue
    CurrentSpan --> ModelName
    CurrentSpan --> InputMessages
    CurrentSpan --> OutputMessages
    CurrentSpan --> TokenCountPrompt
```

**Standard Attributes Set by `trace_operation()`:**
- `input.value` - JSON-serialized input data
- `input.mime_type` - MIME type of input (e.g., "application/json")
- `output.value` - JSON-serialized output data
- `output.mime_type` - MIME type of output

**LLM-Specific Attributes Set by `trace_llm_call()`:**
- `llm.model_name` - Model identifier
- `llm.input_messages.{idx}.message.role` - Message role (system, user, assistant)
- `llm.input_messages.{idx}.message.content` - Message content
- `llm.output_messages.{idx}.message.role` - Response message role
- `llm.output_messages.{idx}.message.content` - Response content
- `llm.token_count.prompt` - Input token count
- `llm.token_count.completion` - Output token count
- `llm.token_count.total` - Total token count
- `llm.function_call` - Function calling tool definition (if applicable)

These conventions ensure traces are compatible with OpenInference-aware observability tools like Phoenix and MLFlow.

Sources: [guardrails/telemetry/open_inference.py:18-47](), [guardrails/telemetry/open_inference.py:49-164]()

## Hub Telemetry System

The Hub telemetry system operates independently to collect usage analytics and metrics for the Guardrails Hub ecosystem. It uses a singleton pattern and separate AWS infrastructure.

### Hub Telemetry Architecture

```mermaid
graph TB
    HubTelemetry["HubTelemetry (singleton)"]
    TracerProvider["TracerProvider"]
    OTLPExporter["OTLPSpanExporter"]
    AWSEndpoint["AWS Lambda Endpoint<br/>hty0gc1ok3.execute-api.us-east-1.amazonaws.com"]
    
    subgraph "Instrumentation Decorators"
        TraceDecorator["@trace(name='/guard_call')"]
        AsyncTraceDecorator["@async_trace(name='/reasks')"]
        StreamTraceDecorator["@trace_stream(name='/validator_usage')"]
    end
    
    subgraph "Traced Operations"
        GuardCall["Guard.__call__()"]
        ValidatorInference["Validator remote inference"]
        ReaskOperations["Re-ask iterations"]
    end
    
    HubTelemetry --> TracerProvider
    TracerProvider --> OTLPExporter
    OTLPExporter --> AWSEndpoint
    
    TraceDecorator -.-> GuardCall
    AsyncTraceDecorator -.-> ReaskOperations
    StreamTraceDecorator -.-> ValidatorInference
```

Sources: [guardrails/utils/hub_telemetry_utils.py:54-100](), [guardrails/hub_telemetry/hub_tracing.py:123-258]()

### Collected Metrics

The Hub telemetry system captures specific usage patterns and performance metrics:

| Span Name | Purpose | Key Attributes |
|-----------|---------|----------------|
| `/guard_call` | Guard execution metrics | `guard_id`, `output_type`, `llm_api`, `stream` |
| `/reasks` | Re-asking behavior | `reask_count` |
| `/validator_inference` | Validator usage patterns | `validator_name`, `used_remote_inference` |
| `/validator_usage` | Validator performance | `validator_result`, `validator_on_fail` |

Sources: [guardrails/hub_telemetry/hub_tracing.py:19-93]()

## Data Collection and Redaction

The telemetry system implements comprehensive data redaction to protect sensitive information in traces while maintaining observability.

### Redaction Implementation

```mermaid
graph TB
    RecursiveKeyOperation["recursive_key_operation()"]
    RedactFunction["redact()"]
    IsMatchingKey["ismatchingkey()"]
    
    subgraph "Sensitive Keys"
        Keys["'key', 'token', 'password'"]
    end
    
    subgraph "Redaction Process"
        DetectKey["Detect sensitive key"]
        ApplyRedaction["Apply redaction function"]
        PreserveLast4["Preserve last 4 characters"]
    end
    
    RecursiveKeyOperation --> IsMatchingKey
    IsMatchingKey --> Keys
    IsMatchingKey --> DetectKey
    DetectKey --> ApplyRedaction
    ApplyRedaction --> RedactFunction
    RedactFunction --> PreserveLast4
    
    subgraph "Example"
        Original["'sk-1234567890abcdef'"]
        Redacted["'*************cdef'"]
        Original --> Redacted
    end
```

Sources: [guardrails/telemetry/common.py:129-142](), [guardrails/telemetry/common.py:144-162](), [guardrails/telemetry/common.py:185-228]()

### Serialization and Data Handling

The system provides robust serialization utilities that handle various data types while maintaining trace integrity:

- **JSON Serialization**: `serialize()` function with fallback handling
- **Dictionary Conversion**: `to_dict()` for complex objects  
- **Recursive Processing**: Handles nested data structures
- **Error Handling**: Graceful degradation for unsupported types

Sources: [guardrails/telemetry/common.py:45-73]()

## Integration Options

### MLFlow Integration

Guardrails provides a specialized instrumentor for MLFlow integration that replaces the default OpenTelemetry tracing:

```mermaid
graph TB
    MlFlowInstrumentor["MlFlowInstrumentor"]
    ExperimentSetup["mlflow.set_experiment()"]
    
    subgraph "Instrumented Methods"
        GuardExecute["Guard._execute"]
        AsyncGuardExecute["AsyncGuard._execute"]
        RunnerStep["Runner.step"]
        ValidatorValidate["Validator.validate"]
    end
    
    subgraph "MLFlow Spans"
        GuardSpan["mlflow.start_span('guardrails/guard')"]
        StepSpan["mlflow.start_span('guardrails/guard/step')"]
        ValidatorSpan["mlflow.start_span('{validator}.validate')"]
    end
    
    MlFlowInstrumentor --> ExperimentSetup
    MlFlowInstrumentor --> GuardExecute
    GuardExecute --> GuardSpan
    RunnerStep --> StepSpan
    ValidatorValidate --> ValidatorSpan
```

Sources: [guardrails/integrations/databricks/ml_flow_instrumentor.py:48-110]()

The MLFlow instrumentor:
- Disables default OpenTelemetry tracing (`settings.disable_tracing = True`)
- Wraps all major execution points with MLFlow spans
- Maintains the same span hierarchy and attributes
- Supports both synchronous and asynchronous execution patterns

## Configuration and Settings

### Telemetry Control

The telemetry systems can be controlled through configuration settings:

| Setting | System | Default | Purpose |
|---------|--------|---------|---------|
| `settings.disable_tracing` | OpenTelemetry | `False` | Disable distributed tracing |
| `settings.rc.enable_metrics` | Hub Telemetry | `False` | Enable usage analytics |

Sources: [guardrails/telemetry/guard_tracing.py:179](), [guardrails/utils/hub_telemetry_utils.py:64]()

### Custom Tracer Configuration

Users can configure custom OpenTelemetry tracers to send traces to their own backends. The Guard class accepts a `tracer` parameter during initialization or via the `configure()` method:

```mermaid
graph TB
    UserCode["User Code"]
    TracerProvider["TracerProvider<br/>(configured with custom exporter)"]
    CustomTracer["tracer = provider.get_tracer()"]
    GuardInit["Guard.configure(tracer=tracer)"]
    
    subgraph "Context Storage"
        SetTracer["set_tracer(tracer)"]
        TRACER_KEY["TRACER_KEY ContextVar"]
        SetContext["set_tracer_context()"]
        TRACER_CONTEXT_KEY["TRACER_CONTEXT_KEY ContextVar"]
    end
    
    subgraph "Guard Execution"
        TraceGuardExecution["@trace_guard_execution"]
        GetTracer["get_tracer()"]
        CreateSpan["tracer.start_as_current_span()"]
    end
    
    UserCode --> TracerProvider
    TracerProvider --> CustomTracer
    CustomTracer --> GuardInit
    GuardInit --> SetTracer
    SetTracer --> TRACER_KEY
    GuardInit --> SetContext
    SetContext --> TRACER_CONTEXT_KEY
    
    TraceGuardExecution --> GetTracer
    GetTracer --> TRACER_KEY
    GetTracer --> CreateSpan
```

**Context Variable Management: Context-Based Tracer Isolation**

Sources: [guardrails/guard.py:258-306](), [guardrails/stores/context.py:1-78]()

The telemetry system uses Python's `contextvars` module to maintain thread-safe, execution-context-specific tracer instances. This ensures that different Guard instances or concurrent executions maintain separate trace contexts:

**Key Context Variables:**

| Context Variable | Key | Purpose |
|-----------------|-----|---------|
| Guard Name | `gr.reserved.guard.name` | Identifies the Guard instance in traces |
| Tracer | `gr.reserved.tracer` | Stores the OpenTelemetry tracer instance |
| Tracer Context | `gr.reserved.tracer.context` | Preserves OpenTelemetry context across async boundaries |
| Call Kwargs | `gr.reserved.call_kwargs` | Stores LLM call parameters for trace attributes |

**Context Management Functions:**
- `set_tracer(tracer)` / `get_tracer()` - Manage tracer instances
- `set_tracer_context(context)` / `get_tracer_context()` - Manage OpenTelemetry contexts
- `set_guard_name(name)` / `get_guard_name()` - Track Guard identity
- `set_call_kwargs(kwargs)` / `get_call_kwargs()` - Store call parameters for instrumentation

Sources: [guardrails/stores/context.py:8-78]()

### Context Preservation Across Async Boundaries

The system provides utilities for managing trace context across different execution environments:

- **Context Wrapping**: `wrap_with_otel_context()` preserves trace context across threads and async tasks
- **Context Extraction**: `get_current_context()` retrieves active OpenTelemetry context
- **Span Management**: `get_span()` provides access to current span for attribute setting

Sources: [guardrails/telemetry/common.py:76-106](), [guardrails/telemetry/common.py:21-42]()

### Testing and Development

The telemetry system includes comprehensive mocking for testing environments to prevent trace pollution during test execution:

- **Mock Tracer**: `mock_tracer()` fixture disables tracer creation
- **Mock Spans**: `mock_span()` fixture prevents span creation  
- **Hub Telemetry Mocking**: Separate mocks for Hub telemetry components

Sources: [tests/conftest.py:9-61]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



## Purpose and Scope

This document describes Guardrails' context management system, which provides thread-safe, execution-scoped state management using Python's `contextvars` module. The system maintains execution context for guard names, OpenTelemetry tracers, and LLM call parameters across synchronous, asynchronous, and streaming execution modes.

For information about OpenTelemetry tracing configuration, see [Telemetry and Tracing](#8.2). For information about the Guard class that uses this context management, see [Guard and AsyncGuard](#2.1).

## Overview

The context management system uses Python's `contextvars.ContextVar` to maintain isolated state per execution context. This approach ensures that concurrent Guard executions (whether in threads, async tasks, or multiprocessing contexts) do not interfere with each other's state.

**Key Design Principles:**
- **Thread-safe**: Each execution context maintains its own isolated state
- **Async-compatible**: Context variables propagate correctly through `async`/`await` calls
- **Zero-configuration**: Context is automatically managed during Guard execution
- **Scoped lifetime**: Context values are only accessible within their execution scope

```mermaid
graph TB
    subgraph "Context Variable System"
        ContextVars["ContextVar Storage<br/>Thread-local, async-safe"]
        
        GuardName["GUARD_NAME_KEY<br/>gr.reserved.guard.name<br/>Type: str"]
        Tracer["TRACER_KEY<br/>gr.reserved.tracer<br/>Type: Tracer | None"]
        TracerContext["TRACER_CONTEXT_KEY<br/>gr.reserved.tracer.context<br/>Type: Context | None"]
        CallKwargs["CALL_KWARGS_KEY<br/>gr.reserved.call_kwargs<br/>Type: Dict[str, Any]"]
        DocumentStore["DOCUMENT_STORE_KEY<br/>gr.reserved.document_store<br/>Type: Any"]
    end
    
    subgraph "Access Functions"
        Setters["set_guard_name<br/>set_tracer<br/>set_tracer_context<br/>set_call_kwargs"]
        Getters["get_guard_name<br/>get_tracer<br/>get_tracer_context<br/>get_call_kwargs<br/>get_call_kwarg"]
    end
    
    subgraph "Internal Utilities"
        GetContextVar["_get_contextvar<br/>Find ContextVar by key"]
        SetContextVar["set_context_var<br/>Create or update"]
        GetContextVarValue["get_context_var<br/>Retrieve value"]
    end
    
    ContextVars --> GuardName
    ContextVars --> Tracer
    ContextVars --> TracerContext
    ContextVars --> CallKwargs
    ContextVars --> DocumentStore
    
    Setters --> SetContextVar
    Getters --> GetContextVarValue
    SetContextVar --> GetContextVar
    GetContextVarValue --> GetContextVar
```

**Diagram: Context Management Architecture**

Sources: [guardrails/stores/context.py:1-78]()

## Context Variable Keys

The system defines five reserved context variable keys, each serving a specific purpose during Guard execution:

| Key Constant | String Value | Type | Purpose |
|--------------|--------------|------|---------|
| `GUARD_NAME_KEY` | `"gr.reserved.guard.name"` | `str` | Identifies the currently executing Guard instance |
| `TRACER_KEY` | `"gr.reserved.tracer"` | `Tracer \| None` | OpenTelemetry tracer for metrics and traces |
| `TRACER_CONTEXT_KEY` | `"gr.reserved.tracer.context"` | `Context \| None` | OpenTelemetry context for span propagation |
| `CALL_KWARGS_KEY` | `"gr.reserved.call_kwargs"` | `Dict[str, Any]` | LLM call parameters for the current execution |
| `DOCUMENT_STORE_KEY` | `"gr.reserved.document_store"` | `Any` | Reserved for document storage (future use) |

**Guard Name Context:**
The guard name is stored in the context to enable telemetry and debugging features. It allows traces and logs to be associated with specific Guard configurations even when multiple Guards execute concurrently.

**Tracer Context:**
The tracer and tracer context work together to support OpenTelemetry distributed tracing. The tracer generates spans, while the tracer context maintains the current span hierarchy across async boundaries.

**Call Kwargs Context:**
LLM call parameters (temperature, model, max_tokens, etc.) are stored in context to make them available throughout the execution pipeline without explicit parameter passing.

Sources: [guardrails/stores/context.py:8-12]()

## Core Functions

### Setting Context Values

```mermaid
graph LR
    UserCode["User Code<br/>Guard.__call__"]
    
    SetGuardName["set_guard_name(name: str)"]
    SetTracer["set_tracer(tracer: Tracer | None)"]
    SetTracerContext["set_tracer_context(context: Context | None)"]
    SetCallKwargs["set_call_kwargs(kwargs: Dict)"]
    
    SetContextVar["set_context_var(key, value)"]
    GetContextVar["_get_contextvar(key)"]
    ContextVarSet["ContextVar.set(value)"]
    
    UserCode --> SetGuardName
    UserCode --> SetTracer
    UserCode --> SetTracerContext
    UserCode --> SetCallKwargs
    
    SetGuardName --> SetContextVar
    SetTracer --> SetContextVar
    SetTracerContext --> SetContextVar
    SetCallKwargs --> SetContextVar
    
    SetContextVar --> GetContextVar
    GetContextVar --> ContextVarSet
```

**Diagram: Context Value Setting Flow**

**`set_guard_name(guard_name: str)`**
- Sets the name of the currently executing Guard
- Called by Guard during initialization and execution
- Enables guard identification in logs and traces

**`set_tracer(tracer: Optional[Tracer])`**
- Stores the OpenTelemetry tracer instance
- Can be set to `None` to disable tracing
- Typically configured via `Guard.configure(tracer=...)`

**`set_tracer_context(tracer_context: Optional[Context])`**
- Stores the OpenTelemetry context for span propagation
- Defaults to `context.get_current()` if not provided
- Essential for maintaining trace hierarchy in async code

**`set_call_kwargs(kwargs: Dict[str, Any])`**
- Stores LLM call parameters for the current execution
- Includes model name, temperature, max_tokens, etc.
- Accessible throughout the execution pipeline

Sources: [guardrails/stores/context.py:15-58]()

### Retrieving Context Values

```mermaid
graph LR
    Pipeline["Execution Pipeline<br/>Runner, Validators, Telemetry"]
    
    GetGuardName["get_guard_name() -> str"]
    GetTracer["get_tracer() -> Tracer | None"]
    GetTracerContext["get_tracer_context() -> Context | None"]
    GetCallKwargs["get_call_kwargs() -> Dict"]
    GetCallKwarg["get_call_kwarg(key: str) -> Any | None"]
    
    GetContextVar["get_context_var(key)"]
    FindContextVar["_get_contextvar(key)"]
    ContextVarGet["ContextVar.get()"]
    
    Pipeline --> GetGuardName
    Pipeline --> GetTracer
    Pipeline --> GetTracerContext
    Pipeline --> GetCallKwargs
    Pipeline --> GetCallKwarg
    
    GetGuardName --> GetContextVar
    GetTracer --> GetContextVar
    GetTracerContext --> GetContextVar
    GetCallKwargs --> GetContextVar
    GetCallKwarg --> GetCallKwargs
    
    GetContextVar --> FindContextVar
    FindContextVar --> ContextVarGet
```

**Diagram: Context Value Retrieval Flow**

**`get_guard_name() -> str`**
- Returns the current Guard's name, or empty string if not set
- Used by telemetry systems to tag traces and metrics

**`get_tracer() -> Union[Tracer, None]`**
- Returns the current OpenTelemetry tracer
- Returns `None` if tracing is disabled
- Used by telemetry wrapper functions

**`get_tracer_context() -> Union[Context, None]`**
- Returns the current OpenTelemetry context
- Used for span propagation in async execution

**`get_call_kwargs() -> Dict[str, Any]`**
- Returns all LLM call parameters as a dictionary
- Returns empty dict if not set

**`get_call_kwarg(kwarg_key: str) -> Union[Any, None]`**
- Retrieves a specific call parameter by key
- Returns `None` if the key doesn't exist
- More convenient than retrieving the entire kwargs dict

Sources: [guardrails/stores/context.py:19-57]()

## Internal Implementation

### ContextVar Lookup and Management

The system uses three internal utility functions to manage the underlying `ContextVar` objects:

```mermaid
graph TB
    subgraph "Public API"
        PublicSet["set_guard_name()<br/>set_tracer()<br/>set_tracer_context()<br/>set_call_kwargs()"]
        PublicGet["get_guard_name()<br/>get_tracer()<br/>get_tracer_context()<br/>get_call_kwargs()"]
    end
    
    subgraph "Internal Utilities"
        SetCtxVar["set_context_var(key, value)"]
        GetCtxVar["get_context_var(key)"]
        FindCtxVar["_get_contextvar(key)"]
    end
    
    subgraph "Python contextvars"
        CopyCtx["copy_context()"]
        CtxKeys["context.keys()"]
        CtxVarCreate["ContextVar(key)"]
        CtxVarSet["context_var.set(value)"]
        CtxVarGet["context_var.get()"]
    end
    
    PublicSet --> SetCtxVar
    PublicGet --> GetCtxVar
    
    SetCtxVar --> FindCtxVar
    GetCtxVar --> FindCtxVar
    
    FindCtxVar --> CopyCtx
    CopyCtx --> CtxKeys
    
    SetCtxVar --> CtxVarCreate
    SetCtxVar --> CtxVarSet
    GetCtxVar --> CtxVarGet
```

**Diagram: Internal ContextVar Management**

**`_get_contextvar(key)`** [guardrails/stores/context.py:60-67]()
- Searches for an existing `ContextVar` by name in the current context
- Uses `copy_context()` to iterate over all context variables
- Returns the `ContextVar` object if found, `None` otherwise
- This allows the system to reuse existing context variables

**`set_context_var(key, value)`** [guardrails/stores/context.py:70-72]()
- Creates a new `ContextVar` if one doesn't exist for the given key
- Sets the value on the `ContextVar` using `.set(value)`
- Thread-safe due to `ContextVar`'s built-in isolation

**`get_context_var(key)`** [guardrails/stores/context.py:75-77]()
- Retrieves the `ContextVar` for the given key
- Returns the value using `.get()`, or `None` if not set
- Returns `None` if the `ContextVar` doesn't exist

Sources: [guardrails/stores/context.py:60-77]()

## Usage in Guard Execution

### Context Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant Configure
    participant Context as ContextVars
    participant OTel as OpenTelemetry
    
    User->>Guard: Guard(name="my-guard")
    Guard->>Guard: __init__()
    Guard->>Configure: self.configure()
    
    alt Has tracer parameter
        Configure->>Configure: _set_tracer(tracer)
        Configure->>Context: set_tracer(tracer)
        Configure->>Context: set_tracer_context()
        Configure->>OTel: context.get_current()
        OTel-->>Configure: current_context
        Configure->>Context: set_tracer_context(current_context)
    end
    
    User->>Guard: guard(llm_api, ...)
    Guard->>Guard: _execute()
    Guard->>Context: set_guard_name(self.name)
    Guard->>Context: set_call_kwargs(kwargs)
    Guard->>Guard: Execute validation pipeline
    Guard-->>User: ValidationOutcome
```

**Diagram: Context Setup During Guard Execution**

During Guard initialization and execution, the context is populated in several phases:

**Initialization Phase** [guardrails/guard.py:130-244]()
1. Guard is created with a name (defaults to `"gr-" + id`)
2. `configure()` is called automatically if not using server mode
3. If a tracer is provided, it's stored via `_set_tracer()`

**Configuration Phase** [guardrails/guard.py:258-283]()
1. `_set_tracer()` is called if a tracer parameter is provided
2. This internally calls `set_tracer()` and `set_tracer_context()`
3. The tracer context defaults to the current OpenTelemetry context

**Execution Phase** [guardrails/guard.py:689-1021]()
1. When `guard()` or `guard.parse()` is called, `_execute()` begins
2. Guard name is stored via `set_guard_name(self.name)`
3. LLM call parameters are stored via `set_call_kwargs(kwargs)`
4. Context is available throughout validation pipeline

Sources: [guardrails/guard.py:1-100](), [guardrails/guard.py:258-306]()

### Context Access in Execution Pipeline

The stored context values are accessed by various subsystems during execution:

| Component | Context Variable | Usage |
|-----------|------------------|--------|
| **Runner** | `CALL_KWARGS_KEY` | Retrieve LLM parameters for prompt construction |
| **Telemetry** | `TRACER_KEY`, `TRACER_CONTEXT_KEY` | Create spans and propagate trace context |
| **Hub Telemetry** | `GUARD_NAME_KEY` | Tag metrics with guard identifier |
| **LLM Providers** | `CALL_KWARGS_KEY` | Access model, temperature, and other params |
| **Logging** | `GUARD_NAME_KEY` | Include guard name in log messages |

```mermaid
graph TB
    subgraph "Context Store"
        GuardNameVar["GUARD_NAME_KEY<br/>my-guard"]
        TracerVar["TRACER_KEY<br/>OTel Tracer"]
        CallKwargsVar["CALL_KWARGS_KEY<br/>{model, temperature, ...}"]
    end
    
    subgraph "Consuming Components"
        Runner["Runner<br/>get_call_kwarg('model')"]
        Telemetry["Telemetry<br/>get_tracer()<br/>get_tracer_context()"]
        HubTelemetry["HubTelemetry<br/>get_guard_name()"]
        LLMProvider["LiteLLMCallable<br/>get_call_kwargs()"]
    end
    
    GuardNameVar -.->|read| HubTelemetry
    TracerVar -.->|read| Telemetry
    CallKwargsVar -.->|read| Runner
    CallKwargsVar -.->|read| LLMProvider
```

**Diagram: Context Access Patterns**

Sources: [guardrails/guard.py:59-68](), [guardrails/llm_providers.py:1-40]()

## Thread Safety and Async Compatibility

### How ContextVars Provide Isolation

Python's `contextvars` module provides automatic context isolation across different execution contexts. This is critical for Guardrails because Guards may execute concurrently in multiple scenarios:

1. **Threading**: Multiple threads calling different Guards
2. **Asyncio**: Multiple async tasks executing Guards concurrently
3. **Multiprocessing**: Child processes with inherited contexts

```mermaid
graph TB
    subgraph "Main Thread / Task"
        MainGuard["Guard A<br/>name='guard-a'"]
        MainContext["Context A<br/>GUARD_NAME='guard-a'<br/>TRACER=tracer_a"]
    end
    
    subgraph "Thread 1 / Async Task 1"
        Thread1Guard["Guard B<br/>name='guard-b'"]
        Thread1Context["Context B<br/>GUARD_NAME='guard-b'<br/>TRACER=tracer_b"]
    end
    
    subgraph "Thread 2 / Async Task 2"
        Thread2Guard["Guard C<br/>name='guard-c'"]
        Thread2Context["Context C<br/>GUARD_NAME='guard-c'<br/>TRACER=tracer_c"]
    end
    
    MainGuard --> MainContext
    Thread1Guard --> Thread1Context
    Thread2Guard --> Thread2Context
    
    style MainContext fill:#f0f0f0
    style Thread1Context fill:#f0f0f0
    style Thread2Context fill:#f0f0f0
```

**Diagram: Isolated Contexts Across Execution Contexts**

**Key Properties:**
- Each thread/task maintains its own context variable values
- Context is automatically copied when spawning new async tasks
- No locks or synchronization primitives needed
- Zero overhead in single-threaded execution

Sources: [guardrails/stores/context.py:1-2]()

### Context Propagation in Async Execution

When using `AsyncGuard`, context variables automatically propagate through async call chains:

```mermaid
sequenceDiagram
    participant User
    participant AsyncGuard
    participant AsyncRunner
    participant Context as ContextVars
    participant AsyncLLM as AsyncLiteLLMCallable
    
    User->>AsyncGuard: await async_guard(...)
    AsyncGuard->>Context: set_guard_name("async-guard")
    AsyncGuard->>Context: set_call_kwargs({model: "gpt-4", ...})
    
    AsyncGuard->>AsyncRunner: _execute_async()
    Note over AsyncRunner,Context: Context propagates to awaited coroutines
    
    AsyncRunner->>Context: get_call_kwargs()
    Context-->>AsyncRunner: {model: "gpt-4", ...}
    
    AsyncRunner->>AsyncLLM: await invoke_llm(...)
    AsyncLLM->>Context: get_call_kwargs()
    Context-->>AsyncLLM: {model: "gpt-4", ...}
    
    AsyncLLM-->>AsyncRunner: LLMResponse
    AsyncRunner-->>AsyncGuard: ValidationOutcome
    AsyncGuard-->>User: ValidationOutcome
```

**Diagram: Context Propagation in Async Execution**

The automatic propagation happens because Python's `contextvars` are designed to work seamlessly with `asyncio`:
- When an async task is created, it inherits the current context
- Context modifications in one task don't affect other concurrent tasks
- The context is available in all `await`ed coroutines

Sources: [guardrails/guard.py:1](), [guardrails/llm_providers.py:587-611]()

## Integration with OpenTelemetry

The context management system is tightly integrated with OpenTelemetry tracing:

### Tracer and Context Setup

[guardrails/guard.py:294-306]() shows how the tracer is configured:

```python
def _set_tracer(self, tracer: Optional[Tracer] = None) -> None:
    if tracer is not None:
        warnings.warn(...)  # Deprecation warning
    self._tracer = tracer
    set_tracer(tracer)  # Store in context
    set_tracer_context()  # Store OTel context
    self._tracer_context = get_tracer_context()
```

The `set_tracer_context()` function [guardrails/stores/context.py:34-40]() automatically captures the current OpenTelemetry context:

```python
def set_tracer_context(tracer_context: Optional[Context] = None) -> None:
    tracer_context = (
        tracer_context
        if tracer_context
        else (context.get_current() if context is not None else None)
    )
    set_context_var(TRACER_CONTEXT_KEY, tracer_context)
```

### Usage in Telemetry Wrappers

The telemetry module retrieves the tracer and context from the ContextVars to create spans:

```mermaid
graph LR
    TelemetryFunc["trace_guard_execution()"]
    GetTracer["get_tracer()"]
    GetTracerCtx["get_tracer_context()"]
    StartSpan["tracer.start_span()"]
    ContextAttach["context.attach()"]
    
    TelemetryFunc --> GetTracer
    TelemetryFunc --> GetTracerCtx
    GetTracer --> StartSpan
    GetTracerCtx --> ContextAttach
    StartSpan --> ContextAttach
```

**Diagram: OpenTelemetry Integration Flow**

This design ensures that:
1. Spans created during Guard execution are properly nested
2. Distributed tracing works across async boundaries
3. Multiple concurrent Guards maintain separate trace hierarchies
4. Tracer configuration is isolated per execution context

Sources: [guardrails/stores/context.py:23-44](), [guardrails/guard.py:294-306]()

## Usage Patterns

### Basic Usage (Automatic)

In most cases, users don't interact with context management directly. It happens automatically:

```python
# Context is automatically managed
guard = Guard.for_pydantic(MyModel, name="my-guard")
result = guard(model="gpt-4-turbo", ...)  # Context set internally
```

### Custom Tracer Configuration

Users can configure a custom tracer, which is stored in context:

```python
from opentelemetry import trace

tracer_provider = TracerProvider()
tracer = tracer_provider.get_tracer(__name__)

guard = Guard.for_pydantic(MyModel)
guard.configure(tracer=tracer)  # Stored via set_tracer()

# The tracer is now available throughout execution via get_tracer()
result = guard(...)
```

### Accessing Call Parameters in Custom Validators

Validators can access LLM call parameters from context:

```python
from guardrails.stores.context import get_call_kwargs, get_call_kwarg

class MyValidator(Validator):
    def validate(self, value, metadata):
        # Access all kwargs
        all_params = get_call_kwargs()
        model = all_params.get("model")
        
        # Or access specific param directly
        temperature = get_call_kwarg("temperature")
        
        # Validation logic using these params...
        return ValidationResult(...)
```

Sources: [guardrails/guard.py:258-283](), [guardrails/stores/context.py:47-57]()

## Design Rationale

### Why ContextVars Instead of Thread-Local Storage?

The system uses `contextvars` rather than `threading.local` for several reasons:

**Async Compatibility:**
- `threading.local` doesn't work correctly with async/await
- `contextvars` automatically propagate through async call chains
- Essential for `AsyncGuard` and async validators

**Task Isolation:**
- Multiple async tasks in the same thread need separate contexts
- `contextvars` provide per-task isolation
- `threading.local` only provides per-thread isolation

**Zero Overhead:**
- `contextvars` have minimal overhead in synchronous code
- No need for locks or synchronization primitives
- Clean API that doesn't require manual context management

**Future-Proof:**
- Python 3.7+ standard library feature
- Designed for modern concurrent Python code
- Better aligned with Python's direction

Sources: [guardrails/stores/context.py:1-2]()

### Reserved Key Namespace

All context keys use the `"gr.reserved."` prefix to avoid collisions with user code or other libraries. This namespace convention ensures that:
- User code can safely use contextvars without conflicts
- Future expansions won't break existing code
- The system's internal state is clearly demarcated

Sources: [guardrails/stores/context.py:8-12]()

---

# Page: Text Processing Utilities

# Text Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codecov.yml](codecov.yml)
- [guardrails/utils/docs_utils.py](guardrails/utils/docs_utils.py)
- [guardrails/utils/naming_utils.py](guardrails/utils/naming_utils.py)
- [guardrails/utils/openai_utils/base.py](guardrails/utils/openai_utils/base.py)
- [guardrails/utils/openai_utils/v1.py](guardrails/utils/openai_utils/v1.py)
- [guardrails/utils/prompt_utils.py](guardrails/utils/prompt_utils.py)
- [guardrails/utils/structured_data_utils.py](guardrails/utils/structured_data_utils.py)
- [guardrails/utils/validator_utils.py](guardrails/utils/validator_utils.py)
- [guardrails/version.py](guardrails/version.py)
- [tests/unit_tests/utils/test_structured_data_utils.py](tests/unit_tests/utils/test_structured_data_utils.py)

</details>



## Purpose and Scope

This document covers utility functions and classes for text processing in the Guardrails system. These utilities support text chunking, sentence splitting, PDF reading, prompt generation, message formatting, schema transformations, and token counting. The utilities are primarily located in the `guardrails/utils/` directory and are used throughout the codebase for processing inputs, generating prompts, and transforming schemas.

For validator-related utilities, see [Validators and Validation Pipeline](#2.2). For schema processing, see [Schema System](#3). For prompt construction in Guard execution, see [LLM Provider Integration](#2.4).

---

## Text Chunking and Splitting

### TextSplitter Class

The `TextSplitter` class provides token-aware text splitting using the tiktoken tokenizer. This is useful for breaking long documents into manageable chunks that fit within LLM context windows.

**Text Splitting Architecture:**

```mermaid
graph TB
    Input["Input Text"]
    TextSplitter["TextSplitter"]
    Tokenizer["tiktoken.get_encoding('gpt2')"]
    Encode["tokenizer.encode(text)"]
    ChunkLoop["Chunk Loop<br/>tokens_per_chunk - token_overlap"]
    Decode["tokenizer.decode(chunk_tokens)"]
    Chunks["List[str] chunks"]
    
    Input --> TextSplitter
    TextSplitter --> Tokenizer
    Tokenizer --> Encode
    Encode --> ChunkLoop
    ChunkLoop --> Decode
    Decode --> Chunks
```

**Class Interface:**

The `TextSplitter` class is defined in [guardrails/utils/docs_utils.py:41-88]() with the following key methods:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__()` | Initialize with tiktoken tokenizer | None |
| `split()` | Split text into token-bounded chunks | `text`, `tokens_per_chunk`, `token_overlap`, `buffer`, `prompt_template` |
| `prompt_template_token_length()` | Calculate tokens used by prompt template | `prompt_template` |

**Usage Example:**

```python
from guardrails.utils.docs_utils import TextSplitter

splitter = TextSplitter()
chunks = splitter.split(
    text="Long document text...",
    tokens_per_chunk=2048,
    token_overlap=512,
    buffer=128
)
```

**Chunking Algorithm:**

1. Subtract buffer from `tokens_per_chunk` to leave room for safety margin
2. If `prompt_template` provided, subtract its token length from available space
3. Encode text to tokens using tiktoken
4. Loop through tokens with overlap: `range(0, len(tokens), tokens_per_chunk - token_overlap)`
5. Decode each chunk back to text (lossy but acceptable)

Sources: [guardrails/utils/docs_utils.py:41-88]()

### sentence_split Function

The `sentence_split()` function uses NLTK's punkt tokenizer to split text into sentences. It handles downloading the required NLTK data automatically.

**Implementation:**

[guardrails/utils/docs_utils.py:90-109]()

**Sentence Splitting Flow:**

```mermaid
graph TB
    Input["Text String"]
    CheckNLTK{"nltk available?"}
    ImportError["Raise ImportError"]
    CheckPunkt{"punkt downloaded?"}
    Download["nltk.download('punkt')"]
    Tokenize["sent_tokenize(text)"]
    Output["List[str] sentences"]
    
    Input --> CheckNLTK
    CheckNLTK -->|No| ImportError
    CheckNLTK -->|Yes| CheckPunkt
    CheckPunkt -->|No| Download
    CheckPunkt -->|Yes| Tokenize
    Download --> Tokenize
    Tokenize --> Output
```

**Usage:**

```python
from guardrails.utils.docs_utils import sentence_split

sentences = sentence_split("First sentence. Second sentence.")
# Returns: ["First sentence.", "Second sentence."]
```

Sources: [guardrails/utils/docs_utils.py:90-109]()

### get_chunks_from_text Function

The `get_chunks_from_text()` function provides flexible text chunking with multiple strategies: sentence, word, character, token, or full document.

**Function Signature:**

[guardrails/utils/docs_utils.py:127-179]()

**Chunking Strategies:**

| Strategy | Atomic Unit | Use Case | Requires |
|----------|-------------|----------|----------|
| `"sentence"` | Sentences | Semantic coherence | `nltk` |
| `"word"` | Words | Word-level processing | `nltk` |
| `"char"` | Characters | Fixed-size chunks | None |
| `"token"` | Tokens | Token budget management | `tiktoken` |
| `"full"` | Entire text | No chunking | None |

**Chunking Strategy Selection:**

```mermaid
graph TB
    Input["text, chunk_strategy, chunk_size, chunk_overlap"]
    CheckStrategy{"chunk_strategy"}
    Sentence["nltk.sent_tokenize(text)"]
    Word["nltk.word_tokenize(text)"]
    Char["list(text)"]
    Token["tiktoken(text)"]
    Full["[text]"]
    Loop["Loop with overlap<br/>range(0, len, size-overlap)"]
    Join["' '.join(atomic_chunks[i:i+size])"]
    Output["List[str] chunks"]
    
    Input --> CheckStrategy
    CheckStrategy -->|"sentence"| Sentence
    CheckStrategy -->|"word"| Word
    CheckStrategy -->|"char"| Char
    CheckStrategy -->|"token"| Token
    CheckStrategy -->|"full"| Full
    Sentence --> Loop
    Word --> Loop
    Char --> Loop
    Token --> Loop
    Full --> Output
    Loop --> Join
    Join --> Output
```

**Usage Example:**

```python
from guardrails.utils.docs_utils import get_chunks_from_text

# Sentence-based chunking
chunks = get_chunks_from_text(
    text="Long document...",
    chunk_strategy="sentence",
    chunk_size=5,  # 5 sentences per chunk
    chunk_overlap=1  # 1 sentence overlap
)

# Character-based chunking
chunks = get_chunks_from_text(
    text="Long document...",
    chunk_strategy="char",
    chunk_size=1000,  # 1000 characters per chunk
    chunk_overlap=100  # 100 character overlap
)
```

Sources: [guardrails/utils/docs_utils.py:127-179]()

---

## Message and Prompt Processing

### messages_to_prompt_string Function

The `messages_to_prompt_string()` function converts message history objects into plain text strings. This function has two implementations in the codebase with identical functionality.

**Function Locations:**

1. [guardrails/utils/docs_utils.py:24-38]()
2. [guardrails/utils/prompt_utils.py:55-68]()

**Message Conversion Flow:**

```mermaid
graph TB
    Input["messages: List[Dict] or MessageHistory"]
    Loop["For each message"]
    CheckType{"content type?"}
    Prompt["Prompt.source"]
    Instructions["Instructions.source"]
    String["message['content']"]
    Concat["Concatenate to output string"]
    Output["Combined prompt string"]
    
    Input --> Loop
    Loop --> CheckType
    CheckType -->|"Prompt"| Prompt
    CheckType -->|"Instructions"| Instructions
    CheckType -->|"str"| String
    Prompt --> Concat
    Instructions --> Concat
    String --> Concat
    Concat --> Loop
    Loop -->|"Done"| Output
```

**Usage:**

```python
from guardrails.utils.docs_utils import messages_to_prompt_string
from guardrails.prompt import Prompt

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": Prompt("Tell me about {topic}", topic="AI")}
]

prompt_string = messages_to_prompt_string(messages)
# Returns: "You are a helpful assistant.Tell me about AI"
```

The function extracts `.source` from `Prompt` and `Instructions` objects, concatenating all message content into a single string.

Sources: [guardrails/utils/docs_utils.py:24-38](), [guardrails/utils/prompt_utils.py:55-68]()

### Prompt Content Generation

#### prompt_uses_xml Function

The `prompt_uses_xml()` function detects whether a prompt string contains XML-related constants or schema references.

**Implementation:**

[guardrails/utils/prompt_utils.py:13-18]()

**Detection Logic:**

```mermaid
graph TB
    Prompt["prompt: str"]
    RegexCheck["Regex: gr\..*xml_.*"]
    SchemaCheck["Contains 'xml_output_schema'"]
    Or["Boolean OR"]
    Result["Returns bool"]
    
    Prompt --> RegexCheck
    Prompt --> SchemaCheck
    RegexCheck --> Or
    SchemaCheck --> Or
    Or --> Result
```

The function checks for:
1. Pattern `gr..*xml_.*` (e.g., `gr.xml_output_schema`)
2. String `"xml_output_schema"` anywhere in prompt

Sources: [guardrails/utils/prompt_utils.py:13-18]()

#### prompt_content_for_string_schema Function

Generates natural language prompt content for string output schemas, incorporating validator descriptions.

**Implementation:**

[guardrails/utils/prompt_utils.py:20-41]()

**Content Generation Flow:**

```mermaid
graph TB
    Schema["output_schema: Dict"]
    ValidatorMap["validator_map: ValidatorMap"]
    JsonPath["json_path: str"]
    GetDesc["schema.get('description')"]
    CheckDesc{"description exists?"}
    AddDesc["Add description to prompt"]
    GetValidators["validator_map.get(json_path)"]
    CheckValidators{"validators exist?"}
    AddHeader["Add properties header"]
    Loop["For each validator"]
    ToPrompt["validator.to_prompt()"]
    AddBullet["Add '- ' + prompt"]
    AddSuffix["Add 'Don't talk; just go.'"]
    Output["prompt_content: str"]
    
    Schema --> GetDesc
    ValidatorMap --> GetValidators
    GetDesc --> CheckDesc
    CheckDesc -->|Yes| AddDesc
    CheckDesc -->|No| GetValidators
    AddDesc --> GetValidators
    GetValidators --> CheckValidators
    CheckValidators -->|Yes| AddHeader
    CheckValidators -->|No| AddSuffix
    AddHeader --> Loop
    Loop --> ToPrompt
    ToPrompt --> AddBullet
    AddBullet --> Loop
    Loop -->|Done| AddSuffix
    AddSuffix --> Output
```

**Example Output:**

```
Here's a description of what I want you to generate: A summary of the document

Your generated response should satisfy the following properties:
- Length should be between 100 and 500 characters
- Must not contain toxic language
- Must be in English

Don't talk; just go.
```

Sources: [guardrails/utils/prompt_utils.py:20-41]()

#### prompt_content_for_schema Function

Routes schema prompt content generation based on output type.

**Implementation:**

[guardrails/utils/prompt_utils.py:44-53]()

```python
def prompt_content_for_schema(
    output_type: OutputTypes,
    output_schema: Dict[str, Any],
    validator_map: ValidatorMap,
    json_path: str = "$",
) -> str:
    if output_type == OutputTypes.STRING:
        return prompt_content_for_string_schema(output_schema, validator_map, json_path)
    return json.dumps(output_schema)
```

For `OutputTypes.STRING`, generates natural language prompt. For structured types (JSON, Pydantic), returns JSON schema directly.

Sources: [guardrails/utils/prompt_utils.py:44-53]()

---

## Schema Transformation Utilities

### OpenAI Function Tool Generation

The schema transformation utilities convert Guardrails schemas into formats required by LLM providers, particularly OpenAI's function calling and structured output APIs.

#### schema_to_tool Function

The `schema_to_tool()` function converts a JSON schema into an OpenAI function tool specification.

**Implementation:**

[guardrails/utils/structured_data_utils.py:8-19]()

**Tool Structure:**

```mermaid
graph TB
    InputSchema["JSON Schema"]
    ToolWrapper["Tool Wrapper"]
    TypeField["type: 'function'"]
    FunctionObj["function object"]
    Name["name: 'gd_response_tool'"]
    Description["description: 'A tool for...'"]
    Parameters["parameters: schema"]
    Required["required: schema['required']"]
    Output["OpenAI Tool Dict"]
    
    InputSchema --> ToolWrapper
    ToolWrapper --> TypeField
    ToolWrapper --> FunctionObj
    FunctionObj --> Name
    FunctionObj --> Description
    FunctionObj --> Parameters
    FunctionObj --> Required
    TypeField --> Output
    FunctionObj --> Output
```

**Output Format:**

```json
{
  "type": "function",
  "function": {
    "name": "gd_response_tool",
    "description": "A tool for generating responses to guardrails. It must be called last in every response.",
    "parameters": {/* JSON schema */},
    "required": [/* required fields */]
  }
}
```

Sources: [guardrails/utils/structured_data_utils.py:8-19]()

#### json_function_calling_tool Function

Wraps a `ProcessedSchema` into a list of OpenAI function calling tools.

**Implementation:**

[guardrails/utils/structured_data_utils.py:54-61]()

```python
def json_function_calling_tool(
    schema: ProcessedSchema,
    tools: Optional[List] = None,
) -> List:
    tools = tools or []
    tools.append(schema_to_tool(schema))
    return tools
```

**Usage Example:**

```python
from guardrails.schema.pydantic_schema import pydantic_model_to_schema
from guardrails.utils.structured_data_utils import json_function_calling_tool

schema = pydantic_model_to_schema(MyPydanticModel)
tools = json_function_calling_tool(schema.json_schema)
# Pass tools to OpenAI API
```

Sources: [guardrails/utils/structured_data_utils.py:54-61](), [tests/unit_tests/utils/test_structured_data_utils.py:124-148]()

#### output_format_json_schema Function

Converts a Pydantic model into OpenAI's structured output format with strict schema validation.

**Implementation:**

[guardrails/utils/structured_data_utils.py:63-76]()

**Structured Output Format:**

```mermaid
graph TB
    PydanticModel["Pydantic BaseModel"]
    ModelSchema["model.model_json_schema()"]
    ModifySchema["set_additional_properties_false_iteratively()"]
    WrapFormat["Wrap in output format"]
    TypeField["type: 'json_schema'"]
    JsonSchemaObj["json_schema object"]
    NameField["name: schema['title']"]
    SchemaField["schema: modified_schema"]
    StrictField["strict: True"]
    Output["Output Format Dict"]
    
    PydanticModel --> ModelSchema
    ModelSchema --> ModifySchema
    ModifySchema --> WrapFormat
    WrapFormat --> TypeField
    WrapFormat --> JsonSchemaObj
    JsonSchemaObj --> NameField
    JsonSchemaObj --> SchemaField
    JsonSchemaObj --> StrictField
    TypeField --> Output
    JsonSchemaObj --> Output
```

**Output Structure:**

```json
{
  "type": "json_schema",
  "json_schema": {
    "name": "ModelName",
    "schema": {/* modified JSON schema */},
    "strict": true
  }
}
```

Sources: [guardrails/utils/structured_data_utils.py:63-76](), [tests/unit_tests/utils/test_structured_data_utils.py:150-234]()

### set_additional_properties_false_iteratively Function

Modifies JSON schema to ensure compatibility with OpenAI's structured output API by setting `additionalProperties: false` on all object types and removing unsupported fields.

**Implementation:**

[guardrails/utils/structured_data_utils.py:22-52]()

**Schema Modification Algorithm:**

```mermaid
graph TB
    InputSchema["JSON Schema"]
    Stack["Stack: [schema]"]
    PopItem["Pop item from stack"]
    CheckType{"Type?"}
    IsDict["Dictionary"]
    IsList["List"]
    ProcessDict["Process dict properties"]
    AddRequired["Add 'required' field"]
    RemoveUnsupported["Remove maximum/minimum/default"]
    CheckObject{"type == 'object' and<br/>no additionalProperties?"}
    SetAdditional["additionalProperties = False"]
    PushChildren["Push children to stack"]
    StackEmpty{"Stack empty?"}
    Done["Modified Schema"]
    
    InputSchema --> Stack
    Stack --> PopItem
    PopItem --> CheckType
    CheckType -->|Dict| IsDict
    CheckType -->|List| IsList
    IsDict --> ProcessDict
    ProcessDict --> AddRequired
    AddRequired --> RemoveUnsupported
    RemoveUnsupported --> CheckObject
    CheckObject -->|Yes| SetAdditional
    CheckObject -->|No| PushChildren
    SetAdditional --> PushChildren
    IsList --> PushChildren
    PushChildren --> StackEmpty
    StackEmpty -->|No| PopItem
    StackEmpty -->|Yes| Done
```

**Modifications Applied:**

| Field | Action | Reason |
|-------|--------|--------|
| `properties` | Add `required` with all property keys | OpenAI requires explicit required fields |
| `maximum` | Remove | Not supported by OpenAI API |
| `minimum` | Remove | Not supported by OpenAI API |
| `default` | Remove | Not supported by OpenAI API |
| `additionalProperties` | Set to `false` on objects | Required by OpenAI API |

Sources: [guardrails/utils/structured_data_utils.py:22-52]()

---

## Production Best Practices

### Server Deployment for Performance

Running Guardrails as a dedicated server enables better resource utilization and scaling:

**Architecture:**

```mermaid
graph TB
    Client["Client Application"]
    OpenAI["OpenAI SDK"]
    GuardServer["Guardrails Server<br/>localhost:8000"]
    ProcessPool["Process Pool<br/>GUARDRAILS_PROCESS_COUNT"]
    Validators["Validator Instances"]
    LLM["LLM API"]
    RemoteInference["Remote Inference<br/>Hub Endpoints"]
    
    Client --> OpenAI
    OpenAI -->|base_url override| GuardServer
    GuardServer --> ProcessPool
    ProcessPool --> Validators
    Validators -->|use_local=False| RemoteInference
    GuardServer --> LLM
    
    style GuardServer fill:#f9f9f9
    style ProcessPool fill:#f9f9f9
```

**Server Benefits:**
1. **Resource Isolation**: Dedicated compute for validation
2. **Horizontal Scaling**: Multiple server instances behind load balancer
3. **Independent Updates**: Update validators without client changes
4. **Centralized Monitoring**: Single telemetry collection point

Sources: [docs/getting_started/guardrails_server.md:1-157](), [docs/faq.md:34-58]()

### GPU Hosting for ML Validators

ML-based validators benefit significantly from GPU acceleration:

**Performance Comparison:**

| Environment | Cold Start | Warm Execution | Best For |
|-------------|-----------|----------------|----------|
| CPU (local) | 2-5 seconds | 100-500ms | Development |
| GPU (local) | 1-2 seconds | 10-50ms | Local production |
| GPU (remote) | None | 50-100ms | Scalable production |

**Deployment Options:**

1. **Local GPU**:
   - Set `use_local=True`
   - Install validator dependencies with GPU support
   - Manage model loading and memory

2. **Remote GPU (Hub)**:
   - Set `use_local=False` or use `guardrails configure`
   - Hub handles GPU infrastructure
   - Elastic scaling with no cold starts

**Configuration:**

```python
from guardrails.hub import RestrictToTopic

# Local GPU execution
validator_local = RestrictToTopic(
    valid_topics=["finance"],
    use_local=True  # Run on local GPU
)

# Remote GPU execution (Hub)
validator_remote = RestrictToTopic(
    valid_topics=["finance"],
    use_local=False  # Use Hub GPU endpoint
)
```

Sources: [docs/faq.md:42-58](), [docs/guardrails_ai/faq.md:26-42](), [guardrails/validator_base.py:113-134]()

### Streaming for User-Facing Applications

Streaming dramatically improves perceived latency in user-facing applications:

**Latency Comparison:**

| Mode | First Token | Complete Response | User Experience |
|------|------------|-------------------|-----------------|
| Non-streaming | N/A | 2-10 seconds | Blocking |
| Streaming | 100-300ms | 2-10 seconds | Progressive |

**Implementation Example:**

```python
from guardrails import Guard
from guardrails.hub import ToxicLanguage

guard = Guard().use(ToxicLanguage(on_fail="filter"))

# Streaming call
generator = guard(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True  # Enable streaming
)

# Progressive output
for validation_outcome in generator:
    print(validation_outcome.validated_output, end="", flush=True)
```

**Streaming Best Practices:**
1. Use `OnFailAction.FILTER` or `OnFailAction.FIX` (not `REASK`)
2. Choose validators with fast execution (<50ms)
3. Avoid validators requiring full context
4. Test chunk accumulation with representative data

Sources: [tests/integration_tests/test_streaming.py:225-279](), [docs/faq.md:53-54]()

### Production Monitoring

**Key Metrics to Track:**

```mermaid
graph TB
    Metrics["Production Metrics"]
    Latency["Validator Latency"]
    Success["Validation Success Rate"]
    Tokens["Token Consumption"]
    Failures["Failure Patterns"]
    
    Metrics --> Latency
    Metrics --> Success
    Metrics --> Tokens
    Metrics --> Failures
    
    Latency --> PerValidator["Per-validator timing"]
    Latency --> Percentiles["P50/P95/P99"]
    
    Success --> PassRate["Pass rate by validator"]
    Success --> ReaskRate["Re-ask frequency"]
    
    Tokens --> PromptTokens["Prompt tokens"]
    Tokens --> CompletionTokens["Completion tokens"]
    
    Failures --> ErrorTypes["Error types by validator"]
    Failures --> TimeOfDay["Failure time patterns"]
```

**Telemetry Integration:**

Guardrails supports OpenTelemetry for distributed tracing (see [Telemetry and Tracing](#8.2)):

- Use telemetry to identify slow validators
- Track validation pass/fail rates over time
- Monitor re-ask frequency for prompt optimization
- Correlate failures with LLM provider issues

Sources: [docs/faq.md:57-58](), [docs/guardrails_ai/faq.md:39-41]()

### Optimization Checklist

**Pre-Production:**
- [ ] Profile validators to identify bottlenecks
- [ ] Enable multiprocessing for CPU-intensive validators
- [ ] Configure remote inference for ML validators
- [ ] Test streaming with representative traffic patterns
- [ ] Disable telemetry in performance-critical paths

**Production:**
- [ ] Deploy Guardrails as dedicated server
- [ ] Use GPU hosting for ML validators (local or remote)
- [ ] Enable streaming for user-facing applications
- [ ] Monitor validator latency via telemetry
- [ ] Scale horizontally based on load

**Continuous Optimization:**
- [ ] Review validator execution times monthly
- [ ] Update slow validators or migrate to remote inference
- [ ] Adjust `GUARDRAILS_PROCESS_COUNT` based on usage
- [ ] A/B test streaming vs non-streaming latency
- [ ] Optimize re-ask prompts to reduce iteration count

Sources: [docs/faq.md:42-58](), [docs/getting_started/guardrails_server.md:1-157]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pydocs/generate_pydocs.py](docs/pydocs/generate_pydocs.py)
- [docs/pydocs/pydocs_to_md.py](docs/pydocs/pydocs_to_md.py)
- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)

</details>



This page provides comprehensive documentation of the core classes, methods, and utilities in the guardrails-ai framework. For architectural overview and design patterns, see [Architecture Overview](#1.2). For usage examples and integration patterns, see [Usage Examples and Integration Patterns](#6).

## Core Entry Points

The primary way to interact with Guardrails is through the `Guard` and `AsyncGuard` classes, which orchestrate validation workflows.

### Guard Class Hierarchy

```mermaid
graph TB
    IGuard["IGuard<br/>(guardrails_api_client)"]
    Guard["Guard[OT]<br/>guardrails/guard.py"]
    AsyncGuard["AsyncGuard[OT]<br/>guardrails/async_guard.py"]
    
    IGuard --> Guard
    Guard --> AsyncGuard
    
    Guard --> use["use(validator)"]
    Guard --> use_many["use_many(*validators)"]
    Guard --> for_rail["for_rail(rail_file)"]
    Guard --> for_rail_string["for_rail_string(rail_string)"]
    Guard --> for_pydantic["for_pydantic(output_class)"]
    Guard --> for_string["for_string(validators)"]
    Guard --> call["__call__(llm_api, ...)"]
    Guard --> parse["parse(llm_output, ...)"]
    Guard --> configure["configure(num_reasks, tracer, ...)"]
```

**Sources:** [guardrails/guard.py:102-1965](), [guardrails/async_guard.py:48-516]()

### Guard Initialization Patterns

#### Constructor

```python
Guard(
    id: Optional[str] = None,
    name: Optional[str] = None,
    description: Optional[str] = None,
    validators: Optional[List[ValidatorReference]] = None,
    output_schema: Optional[Dict[str, Any]] = None,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None
)
```

Creates a Guard with serialized validator references and a JSON Schema output schema.

**Sources:** [guardrails/guard.py:129-244]()

#### Class Methods for Schema-Based Initialization

| Method | Purpose | Returns |
|--------|---------|---------|
| `for_rail(rail_file, ...)` | Load from RAIL XML file | `Guard[str\|Dict\|List]` |
| `for_rail_string(rail_string, ...)` | Load from RAIL XML string | `Guard[str\|Dict\|List]` |
| `for_pydantic(output_class, ...)` | Use Pydantic model as schema | `Guard[Dict\|List]` |
| `for_string(validators, ...)` | Validate string outputs | `Guard[str]` |

**Sources:** [guardrails/guard.py:417-686]()

#### Fluent Validator Attachment

```python
guard = Guard()
guard = guard.use(ValidatorClass, arg1=val1, on="output")
guard = guard.use_many(
    (ValidatorClass1, {"arg": "value"}, "output"),
    (ValidatorClass2, {"arg": "value"}, "$.field"),
)
```

**Sources:** [guardrails/guard.py:1043-1174]()

### Guard Execution Methods

#### Primary Execution: `__call__`

```python
guard(
    llm_api: Optional[Callable] = None,
    prompt_params: Optional[Dict] = None,
    num_reasks: Optional[int] = 1,
    messages: Optional[List[Dict]] = None,
    metadata: Optional[Dict] = None,
    full_schema_reask: Optional[bool] = None,
    **kwargs
) -> Union[ValidationOutcome[OT], Iterator[ValidationOutcome[OT]]]
```

Calls the LLM API and validates the output. Returns an iterator if `stream=True` is passed in `kwargs`.

**Parameters:**
- `llm_api`: LLM callable (e.g., `openai.completions.create`, `litellm.completion`)
- `prompt_params`: Variables for prompt templating
- `num_reasks`: Maximum re-ask attempts on validation failure
- `messages`: Message history for chat models
- `metadata`: Additional data for validators
- `full_schema_reask`: Whether to regenerate entire schema or just invalid parts on reask

**Sources:** [guardrails/guard.py:880-931]()

#### Parse Pre-Existing Output: `parse`

```python
guard.parse(
    llm_output: str,
    metadata: Optional[Dict] = None,
    llm_api: Optional[Callable] = None,
    num_reasks: Optional[int] = None,
    prompt_params: Optional[Dict] = None,
    full_schema_reask: Optional[bool] = None,
    **kwargs
) -> ValidationOutcome[OT]
```

Validates output that has already been generated, without calling an LLM. Useful for validating cached or pre-generated responses.

**Sources:** [guardrails/guard.py:933-987]()

#### Configuration: `configure`

```python
guard.configure(
    num_reasks: Optional[int] = None,
    tracer: Optional[Tracer] = None,
    allow_metrics_collection: Optional[bool] = None
)
```

Configure Guard-level settings. This method modifies the Guard instance in place.

**Sources:** [guardrails/guard.py:257-281]()

### AsyncGuard

`AsyncGuard` extends `Guard` to support asynchronous LLM APIs. All `for_*` class methods are available and return `AsyncGuard` instances.

```python
# Async execution
outcome = await guard(
    llm_api=async_llm_function,
    messages=[{"role": "user", "content": "..."}],
    ...
)

# Async streaming
async_generator = await guard(
    llm_api=async_llm_function,
    stream=True,
    ...
)
async for outcome in async_generator:
    print(outcome.validated_output)
```

**Sources:** [guardrails/async_guard.py:48-496]()

## Validator System

### Validator Base Class

```mermaid
graph TB
    Validator["Validator<br/>guardrails/validator_base.py"]
    
    Validator --> validate["validate(value, metadata)<br/>Returns ValidationResult"]
    Validator --> async_validate["async_validate(value, metadata)<br/>Async version"]
    Validator --> validate_stream["validate_stream(chunk, metadata)<br/>For streaming"]
    Validator --> _inference["_inference(model_input)<br/>Local or remote ML"]
    
    validate --> PassResult["PassResult"]
    validate --> FailResult["FailResult"]
    
    FailResult --> ErrorSpan["ErrorSpan<br/>(start, end, reason)"]
    
    Validator --> on_fail_descriptor["on_fail_descriptor: OnFailAction<br/>(EXCEPTION, FIX, FILTER, REFRAIN, NOOP, CUSTOM)"]
    Validator --> required_metadata_keys["required_metadata_keys: List[str]"]
    Validator --> rail_alias["rail_alias: str"]
```

**Sources:** [guardrails/validator_base.py:94-533]()

### Validator Methods

#### Core Validation: `validate`

```python
def validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
    """Validate a value and return PassResult or FailResult."""
```

This is the main method you override when creating custom validators. Do not override the wrapper method; instead, implement `_validate()`.

**Sources:** [guardrails/validator_base.py:234-242]()

#### Async Validation: `async_validate`

```python
async def async_validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
    """Asynchronous validation for use with AsyncGuard."""
```

**Sources:** [guardrails/validator_base.py:244-255]()

#### Streaming Validation: `validate_stream`

```python
def validate_stream(
    self,
    chunk: Any,
    metadata: Dict[str, Any],
    *,
    property_path: Optional[str] = "$",
    context_vars: Optional[ContextVar[Dict[str, ContextVar[List[str]]]]] = None,
    context: Optional[Context] = None,
    **kwargs
) -> Optional[ValidationResult]:
    """Validates chunks from streaming LLM output."""
```

Accumulates chunks until sufficient text is available based on `_chunking_function()`, then validates. Returns `None` if more accumulation is needed.

**Sources:** [guardrails/validator_base.py:292-367]()

#### ML Model Inference: `_inference`

```python
def _inference(self, model_input: Any) -> Any:
    """Routes to local or remote ML model inference."""
```

Calls either `_inference_local()` or `_inference_remote()` based on the `use_local` flag.

**Sources:** [guardrails/validator_base.py:257-278]()

### Validation Results

```mermaid
graph LR
    ValidationResult["ValidationResult<br/>(base class)"]
    PassResult["PassResult<br/>validated_chunk<br/>value_override"]
    FailResult["FailResult<br/>validated_chunk<br/>error_message<br/>fix_value<br/>error_spans"]
    ErrorSpan["ErrorSpan<br/>start: int<br/>end: int<br/>reason: str"]
    
    ValidationResult --> PassResult
    ValidationResult --> FailResult
    FailResult --> ErrorSpan
```

**Sources:** [guardrails/classes/validation/validation_result.py:1-200]()

#### PassResult

```python
PassResult(
    validated_chunk: Optional[Any] = None,
    value_override: Optional[Any] = None,
    metadata: Optional[Dict] = None
)
```

Returned when validation succeeds. `value_override` can replace the validated value if the validator's `override_value_on_pass` is `True`.

#### FailResult

```python
FailResult(
    validated_chunk: Optional[Any] = None,
    error_message: str = "",
    fix_value: Optional[Any] = None,
    error_spans: Optional[List[ErrorSpan]] = None,
    metadata: Optional[Dict] = None
)
```

Returned when validation fails. The `error_spans` field provides precise locations of errors within the text.

#### ErrorSpan

```python
ErrorSpan(
    start: int,
    end: int,
    reason: str
)
```

Identifies a specific substring that failed validation.

**Sources:** [guardrails/classes/validation/validation_result.py:1-200]()

### OnFailAction Enum

```python
class OnFailAction(str, Enum):
    EXCEPTION = "exception"  # Raise ValidationError
    FIX = "fix"             # Attempt automatic correction
    FILTER = "filter"       # Remove invalid values
    REFRAIN = "refrain"     # Skip/omit invalid values
    NOOP = "noop"           # Pass through unchanged
    CUSTOM = "custom"       # Use custom on_fail callable
```

**Sources:** [guardrails/types/on_fail.py:1-50]()

### Validator Registration

```python
from guardrails.validator_base import register_validator, Validator

@register_validator(name="my_validator", data_type=["string", "object"])
class MyValidator(Validator):
    def __init__(self, arg1: str, on_fail: Optional[Callable] = None, **kwargs):
        super().__init__(on_fail=on_fail, arg1=arg1, **kwargs)
        self._arg1 = arg1
    
    def _validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
        if self.is_valid(value):
            return PassResult()
        return FailResult(error_message="Validation failed")
```

The `@register_validator` decorator adds the validator to the global `validators_registry`.

**Sources:** [guardrails/validator_base.py:552-592]()

## LLM Provider Integration

### PromptCallable Architecture

```mermaid
graph TB
    PromptCallableBase["PromptCallableBase<br/>guardrails/llm_providers.py"]
    
    LiteLLMCallable["LiteLLMCallable<br/>litellm.completion"]
    ManifestCallable["ManifestCallable<br/>manifest.Manifest"]
    HuggingFaceModelCallable["HuggingFaceModelCallable<br/>model.generate"]
    HuggingFacePipelineCallable["HuggingFacePipelineCallable<br/>Pipeline"]
    ArbitraryCallable["ArbitraryCallable<br/>Custom functions"]
    
    AsyncPromptCallableBase["AsyncPromptCallableBase"]
    AsyncLiteLLMCallable["AsyncLiteLLMCallable"]
    AsyncManifestCallable["AsyncManifestCallable"]
    AsyncArbitraryCallable["AsyncArbitraryCallable"]
    
    PromptCallableBase --> LiteLLMCallable
    PromptCallableBase --> ManifestCallable
    PromptCallableBase --> HuggingFaceModelCallable
    PromptCallableBase --> HuggingFacePipelineCallable
    PromptCallableBase --> ArbitraryCallable
    
    AsyncPromptCallableBase --> AsyncLiteLLMCallable
    AsyncPromptCallableBase --> AsyncManifestCallable
    AsyncPromptCallableBase --> AsyncArbitraryCallable
```

**Sources:** [guardrails/llm_providers.py:1-900]()

### LLM Callable Detection: `get_llm_ask`

```python
get_llm_ask(
    llm_api: Optional[Callable] = None,
    *args,
    **kwargs
) -> Optional[PromptCallableBase]
```

Automatically detects the LLM API type and returns the appropriate wrapper. Supports:
- LiteLLM (`litellm.completion`)
- Manifest (`manifest.Manifest` instances)
- Hugging Face models (`transformers.PreTrainedModel.generate`)
- Hugging Face pipelines (`transformers.Pipeline`)
- Arbitrary callables (fallback)

**Sources:** [guardrails/llm_providers.py:506-580]()

### LLMResponse

```python
@dataclass
class LLMResponse:
    output: str
    stream_output: Optional[Iterator[str]] = None
    async_stream_output: Optional[AsyncIterator[str]] = None
    prompt_token_count: Optional[int] = None
    response_token_count: Optional[int] = None
```

Standardized response format from all LLM providers.

**Sources:** [guardrails/classes/llm/llm_response.py:1-50]()

## Runner System

### Runner Class Relationships

```mermaid
graph TB
    Runner["Runner<br/>guardrails/run/runner.py<br/>Synchronous execution"]
    AsyncRunner["AsyncRunner<br/>guardrails/run/async_runner.py<br/>Async execution"]
    StreamRunner["StreamRunner<br/>guardrails/run/stream_runner.py<br/>Streaming execution"]
    AsyncStreamRunner["AsyncStreamRunner<br/>guardrails/run/async_stream_runner.py<br/>Async streaming"]
    
    Runner --> AsyncRunner
    Runner --> StreamRunner
    StreamRunner --> AsyncStreamRunner
    AsyncRunner --> AsyncStreamRunner
    
    Runner --> __call__["__call__(call_log, prompt_params)<br/>Returns Call"]
    Runner --> step["step(index, output_schema, call_log)<br/>Returns Iteration"]
    Runner --> prepare["prepare(call_log, messages, ...)<br/>Input validation"]
    Runner --> call["call(messages, api, output)<br/>LLM invocation"]
    Runner --> parse["parse(output, output_schema)<br/>Parse response"]
    Runner --> validate["validate(iteration, parsed_output)<br/>Validate response"]
    Runner --> introspect["introspect(validated_output)<br/>Check for reasks"]
```

**Sources:** [guardrails/run/runner.py:40-520](), [guardrails/run/async_runner.py:29-320](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_stream_runner.py:36-341]()

### Runner Initialization

```python
Runner(
    output_type: OutputTypes,
    output_schema: Dict[str, Any],
    num_reasks: int,
    validation_map: ValidatorMap,
    *,
    messages: Optional[List[Dict]] = None,
    api: Optional[PromptCallableBase] = None,
    metadata: Optional[Dict[str, Any]] = None,
    output: Optional[str] = None,
    base_model: Optional[ModelOrListOfModels] = None,
    full_schema_reask: bool = False,
    disable_tracer: Optional[bool] = True,
    exec_options: Optional[GuardExecutionOptions] = None
)
```

Runners are internal execution engines typically created by `Guard._exec()`. Users rarely instantiate them directly.

**Sources:** [guardrails/run/runner.py:81-140]()

### Runner Execution Flow

```mermaid
sequenceDiagram
    participant Guard
    participant Runner
    participant API as LLM API
    participant Validator
    
    Guard->>Runner: __call__(call_log, prompt_params)
    
    loop num_reasks + 1 times
        Runner->>Runner: step(index, ...)
        Runner->>Runner: prepare(messages)
        Note over Runner: Input validation
        
        Runner->>API: call(messages)
        API-->>Runner: LLMResponse
        
        Runner->>Runner: parse(raw_output)
        Note over Runner: Parse JSON/string
        
        Runner->>Validator: validate(parsed_output)
        Validator-->>Runner: ValidationResult
        
        Runner->>Runner: introspect(validated_output)
        Note over Runner: Check for ReAsks
        
        alt No ReAsks
            Runner-->>Guard: Call (success)
        else Has ReAsks & Budget Remaining
            Runner->>Runner: prepare_to_loop()
            Note over Runner: Setup reask messages
        end
    end
    
    Runner-->>Guard: Call (final)
```

**Sources:** [guardrails/run/runner.py:142-201](), [guardrails/run/runner.py:203-285]()

### Streaming Execution

#### StreamRunner.step

For streaming execution, the Runner processes chunks incrementally:

```python
def step(
    self,
    index: int,
    api: Optional[PromptCallableBase],
    messages: Optional[List[Dict]],
    prompt_params: Dict,
    output_schema: Dict[str, Any],
    call_log: Call,
    output: Optional[str] = None
) -> Iterator[ValidationOutcome[OT]]:
    """Yields ValidationOutcome for each validated chunk."""
```

**Sources:** [guardrails/run/stream_runner.py:65-240]()

## Validation Outcome

### ValidationOutcome Structure

```mermaid
graph TB
    ValidationOutcome["ValidationOutcome[OT]<br/>guardrails/classes/validation_outcome.py"]
    
    ValidationOutcome --> call_id["call_id: str"]
    ValidationOutcome --> raw_llm_output["raw_llm_output: Optional[str]"]
    ValidationOutcome --> validated_output["validated_output: Optional[OT]"]
    ValidationOutcome --> reask["reask: Optional[ReAsk]"]
    ValidationOutcome --> validation_passed["validation_passed: Optional[bool]"]
    ValidationOutcome --> error["error: Optional[str]"]
    
    ValidationOutcome --> from_guard_history["from_guard_history(call: Call)<br/>Factory method"]
```

**Sources:** [guardrails/classes/validation_outcome.py:1-350]()

### Creating ValidationOutcome

The primary factory method creates outcomes from execution history:

```python
ValidationOutcome.from_guard_history(call: Call) -> ValidationOutcome[OT]
```

This extracts the most recent iteration's results and creates a ValidationOutcome with:
- `raw_llm_output`: Original LLM response
- `validated_output`: Validated/corrected output
- `validation_passed`: Whether validation succeeded
- `error`: Error message if validation failed
- `reask`: ReAsk details if validation failed

**Sources:** [guardrails/classes/validation_outcome.py:100-250]()

## History Tracking

### Call and Iteration Hierarchy

```mermaid
graph TB
    Call["Call<br/>guardrails/classes/history/call.py"]
    Iteration["Iteration<br/>guardrails/classes/history/iteration.py"]
    Inputs["Inputs<br/>guardrails/classes/history/inputs.py"]
    Outputs["Outputs<br/>guardrails/classes/history/outputs.py"]
    
    Call --> iterations["iterations: Stack[Iteration]"]
    Call --> status["status: str"]
    Call --> error["error: Optional[str]"]
    
    Iteration --> inputs["inputs: Inputs"]
    Iteration --> outputs["outputs: Outputs"]
    
    Inputs --> llm_api["llm_api: Callable"]
    Inputs --> messages["messages: List[Dict]"]
    Inputs --> prompt_params["prompt_params: Dict"]
    Inputs --> metadata["metadata: Dict"]
    
    Outputs --> llm_response_info["llm_response_info: LLMResponse"]
    Outputs --> raw_output["raw_output: str"]
    Outputs --> parsed_output["parsed_output: Any"]
    Outputs --> validation_response["validation_response: Any"]
    Outputs --> guarded_output["guarded_output: Any"]
    Outputs --> reasks["reasks: List[ReAsk]"]
    Outputs --> validator_logs["validator_logs: List[ValidatorLog]"]
```

**Sources:** [guardrails/classes/history/call.py:1-250](), [guardrails/classes/history/iteration.py:1-150](), [guardrails/classes/history/inputs.py:1-100](), [guardrails/classes/history/outputs.py:1-200]()

### Call Object

```python
@dataclass
class Call:
    """Represents a complete Guard execution."""
    id: str
    inputs: CallInputs
    iterations: Stack[Iteration]
    
    # Computed properties
    @property
    def status(self) -> str:
        """Overall status: 'pass', 'fail', 'not run', 'error'"""
    
    @property
    def validation_response(self) -> Any:
        """Final validated output from last iteration"""
    
    @property
    def guarded_output(self) -> Any:
        """Final corrected output"""
```

**Sources:** [guardrails/classes/history/call.py:1-250]()

### Iteration Object

```python
@dataclass
class Iteration:
    """Represents a single LLM call + validation cycle."""
    call_id: str
    index: int
    inputs: Inputs
    outputs: Outputs
    
    @property
    def status(self) -> str:
        """Status for this iteration"""
    
    @property
    def reasks(self) -> Sequence[ReAsk]:
        """ReAsks generated during this iteration"""
```

**Sources:** [guardrails/classes/history/iteration.py:1-150]()

## Configuration and Settings

### RC (Runtime Configuration)

```mermaid
graph TB
    RC["RC<br/>guardrails/classes/rc.py"]
    
    RC --> id["id: Optional[str]<br/>Anonymous user ID"]
    RC --> token["token: Optional[str]<br/>Hub API key"]
    RC --> enable_metrics["enable_metrics: Optional[bool]<br/>Telemetry opt-in"]
    RC --> use_remote_inferencing["use_remote_inferencing: Optional[bool]<br/>Remote validation"]
    
    RC --> load["load(logger) -> RC<br/>Load from ~/.guardrailsrc"]
    RC --> exists["exists() -> bool<br/>Check if config exists"]
    RC --> from_dict["from_dict(obj) -> RC<br/>Create from dict"]
```

**Sources:** [guardrails/classes/rc.py:1-150]()

### Loading Configuration

```python
from guardrails.classes.rc import RC

# Load from ~/.guardrailsrc
rc = RC.load()

# Access properties
api_key = rc.token
metrics_enabled = rc.enable_metrics
```

The `.guardrailsrc` file format:
```
id=<uuid>
token=<jwt-token>
enable_metrics=true
use_remote_inferencing=true
```

**Sources:** [guardrails/classes/rc.py:50-120]()

### CLI Configuration: `guardrails configure`

```python
guardrails configure [OPTIONS]

Options:
  --enable-metrics / --disable-metrics
  --token TEXT
  --enable-remote-inferencing / --disable-remote-inferencing
  --clear-token
```

Creates or updates `~/.guardrailsrc` with Hub credentials and preferences.

**Sources:** [guardrails/cli/configure.py:57-141]()

## Schema Types

### OutputTypes Enum

```python
class OutputTypes(str, Enum):
    STRING = "str"
    LIST = "list"
    DICT = "dict"
```

**Sources:** [guardrails/classes/output_type.py:1-50]()

### ModelSchema

```python
@dataclass
class ModelSchema:
    """JSON Schema with validation."""
    type: ValidationType
    properties: Optional[Dict[str, Any]]
    items: Optional[Any]
    # ... other JSON Schema fields
    
    @classmethod
    def from_dict(cls, obj: Dict[str, Any]) -> "ModelSchema":
        """Create from JSON Schema dict"""
```

**Sources:** [guardrails/classes/schema/model_schema.py:1-250]()

## ReAsk System

### ReAsk Types

```mermaid
graph TB
    ReAsk["ReAsk<br/>(base)"]
    FieldReAsk["FieldReAsk<br/>Specific field failed"]
    SkeletonReAsk["SkeletonReAsk<br/>Schema mismatch"]
    NonParseableReAsk["NonParseableReAsk<br/>Parsing failed"]
    
    ReAsk --> FieldReAsk
    ReAsk --> SkeletonReAsk
    ReAsk --> NonParseableReAsk
    
    FieldReAsk --> incorrect_value["incorrect_value: Any"]
    FieldReAsk --> fail_results["fail_results: List[FailResult]"]
    FieldReAsk --> path["path: List[str]"]
    
    SkeletonReAsk --> incomplete_schema["incomplete_schema: Dict"]
    
    NonParseableReAsk --> error_message["error_message: str"]
```

**Sources:** [guardrails/actions/reask.py:1-400]()

### FieldReAsk

```python
@dataclass
class FieldReAsk(ReAsk):
    """Indicates a specific field failed validation."""
    incorrect_value: Any
    fail_results: List[FailResult]
    path: List[str]  # JSON path to failed field
```

Used when individual validators fail on specific fields.

### SkeletonReAsk

```python
@dataclass
class SkeletonReAsk(ReAsk):
    """Indicates the output schema doesn't match expected structure."""
    incomplete_schema: Dict[str, Any]
```

Used when JSON structure is malformed or missing required fields.

### NonParseableReAsk

```python
@dataclass
class NonParseableReAsk(ReAsk):
    """Indicates the output couldn't be parsed."""
    error_message: str
```

Used when JSON parsing fails entirely.

**Sources:** [guardrails/actions/reask.py:50-350]()

## Utility Functions

### Schema Utilities

#### JSON Function Calling Schema

```python
from guardrails.utils.structured_data_utils import json_function_calling_tool

tool = json_function_calling_tool(
    output_schema: Dict[str, Any],
    strict: bool = False
) -> Dict[str, Any]
```

Converts a JSON Schema into OpenAI function calling format.

**Sources:** [guardrails/utils/structured_data_utils.py:1-300]()

#### Output Format JSON Schema

```python
from guardrails.utils.structured_data_utils import output_format_json_schema

schema_str = output_format_json_schema(json_schema: Dict[str, Any]) -> str
```

Formats JSON Schema for inclusion in prompts.

**Sources:** [guardrails/utils/structured_data_utils.py:1-300]()

### Validator Utilities

#### Parse Validator Reference

```python
from guardrails.utils.validator_utils import parse_validator_reference

validator = parse_validator_reference(
    validator_reference: ValidatorReference
) -> Optional[Validator]
```

Instantiates a Validator from a ValidatorReference.

**Sources:** [guardrails/utils/validator_utils.py:1-250]()

#### Verify Metadata Requirements

```python
from guardrails.utils.validator_utils import verify_metadata_requirements

missing_keys = verify_metadata_requirements(
    metadata: Dict[str, Any],
    validators: List[Validator]
) -> List[str]
```

Checks if required metadata keys are present for all validators.

**Sources:** [guardrails/utils/validator_utils.py:1-250]()

### Error Handling

#### ValidationError

```python
from guardrails.errors import ValidationError

raise ValidationError("Validation failed for field X")
```

Raised when validation fails and `on_fail=OnFailAction.EXCEPTION`.

**Sources:** [guardrails/errors.py:1-100]()

## Type Definitions

### Common Type Aliases

```python
from guardrails.types import ValidatorMap, MessageHistory

# ValidatorMap: property path -> list of validators
ValidatorMap = Dict[str, List[Validator]]

# MessageHistory: list of chat messages
MessageHistory = List[Dict[str, Union[str, Prompt]]]
```

**Sources:** [guardrails/types/__init__.py:1-100](), [guardrails/types/validator.py:1-100](), [guardrails/types/inputs.py:1-50]()

## Complete Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant Runner
    participant PromptCallable
    participant LLM
    participant Validator
    
    User->>Guard: guard = Guard.for_pydantic(MyModel)
    User->>Guard: guard.use(MyValidator)
    User->>Guard: guard(llm_api, messages=[...])
    
    Guard->>Guard: _fill_validator_map()
    Guard->>Guard: _execute(...)
    Guard->>Runner: Runner.__call__(call_log)
    
    loop num_reasks + 1
        Runner->>Runner: step(index, ...)
        Runner->>PromptCallable: call(messages)
        PromptCallable->>LLM: API request
        LLM-->>PromptCallable: Response
        PromptCallable-->>Runner: LLMResponse
        
        Runner->>Runner: parse(raw_output)
        
        loop For each validator
            Runner->>Validator: validate(parsed_output, metadata)
            Validator-->>Runner: PassResult/FailResult
        end
        
        Runner->>Runner: introspect(validated_output)
        
        alt Validation Passed
            Runner-->>Guard: Call (success)
            Guard-->>User: ValidationOutcome
        else Validation Failed & Budget Remains
            Runner->>Runner: prepare_to_loop()
            Note over Runner: Prepare reask messages
        else Validation Failed & No Budget
            Runner-->>Guard: Call (with failures)
            Guard-->>User: ValidationOutcome (errors)
        end
    end
```

**Sources:** [guardrails/guard.py:688-878](), [guardrails/run/runner.py:142-520]()