<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/examples/tracing_with_langfuse.md](docs/examples/tracing_with_langfuse.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-examples.txt](requirements-examples.txt)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



Instructor is a Python library that simplifies extracting structured, validated data from Large Language Models (LLMs). Built on Pydantic, it provides a lightweight layer between your application and LLM provider APIs (OpenAI, Anthropic, Google, and 15+ others), automatically handling schema conversion, response parsing, validation, and retry logic.

```python
import instructor
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

# Create client and extract structured data
client = instructor.from_provider("openai/gpt-4o-mini")
user = client.chat.completions.create(
    response_model=User,
    messages=[{"role": "user", "content": "John is 25 years old"}],
)
print(user)  # User(name='John', age=25)
```

That's the entire workflow: define a Pydantic model, pass it as `response_model`, and receive a validated instance. No JSON parsing, no error handling, no retries needed.

**Scope**: This page provides a high-level architectural overview of Instructor, covering the core execution flow, key components, and integration patterns. For detailed provider integration, see Page 5. For validation and retry mechanisms, see Page 3.3 and 3.4. For streaming patterns, see Page 6.

## Core Purpose

Instructor addresses the fundamental challenge in LLM applications: reliably extracting structured data from text responses. Traditional approaches require manually writing JSON schemas, parsing string responses, handling validation errors, and implementing retry logic. Instructor automates all of this.

**Key Capabilities**:

| Feature | Description |
|---------|-------------|
| **Type Safety** | Full IDE support with type inference and autocompletion |
| **Automatic Validation** | Pydantic validators run on all LLM outputs, catching errors before they reach your code |
| **Self-Correcting Retries** | Failed validations automatically re-prompt with error context, allowing LLMs to fix mistakes |
| **Provider Agnostic** | Single API works across OpenAI, Anthropic, Google, Cohere, Ollama, and 15+ other providers |
| **Streaming Support** | Real-time partial object updates and iterable extraction for lists |
| **Multimodal Input** | Unified interface for images, audio, and PDFs across providers |

**Production Scale**: Over 3 million monthly downloads, used by teams at OpenAI, Google, Microsoft, AWS, and hundreds of YC startups.

Sources: [README.md:1-27](), [docs/index.md:18-33](), [pyproject.toml:21-24]()

## System Architecture

The following diagram maps the high-level system architecture to specific code entities in the repository:

```mermaid
graph TB
    subgraph "User Application"
        UserModel["Pydantic BaseModel<br/>(user-defined)"]
        UserCode["client.chat.completions.create<br/>response_model=Model"]
    end
    
    subgraph "Instructor Core - instructor/core/"
        FromProvider["from_provider()<br/>instructor/auto_client.py"]
        FromOpenAI["from_openai()<br/>instructor/providers/openai/client.py"]
        InstructorClient["Instructor/AsyncInstructor<br/>instructor/core/client.py"]
        PatchFunction["patch()<br/>instructor/core/patch.py"]
        HookSystem["Hooks<br/>instructor/core/hooks.py"]
    end
    
    subgraph "Processing Pipeline - instructor/processing/"
        RetryLayer["retry_sync/retry_async<br/>instructor/core/retry.py"]
        ProcessResponse["process_response<br/>instructor/processing/response.py"]
        FunctionCalls["openai_schema<br/>instructor/processing/function_calls.py"]
        Validators["llm_validator<br/>instructor/processing/validators.py"]
        Multimodal["convert_messages<br/>instructor/processing/multimodal.py"]
    end
    
    subgraph "DSL Components - instructor/dsl/"
        Partial["Partial[T]<br/>instructor/dsl/partial.py"]
        Iterable["IterableModel<br/>instructor/dsl/iterable.py"]
        Maybe["Maybe[T]<br/>instructor/dsl/maybe.py"]
    end
    
    subgraph "Provider Integration"
        ProviderSDK["OpenAI/Anthropic/Google SDK"]
        ModeEnum["Mode.TOOLS/JSON/etc<br/>instructor/mode.py"]
    end
    
    UserCode --> FromProvider
    FromProvider --> FromOpenAI
    FromOpenAI --> InstructorClient
    UserModel --> FunctionCalls
    InstructorClient --> PatchFunction
    PatchFunction --> RetryLayer
    PatchFunction --> HookSystem
    RetryLayer --> ProcessResponse
    ProcessResponse --> ProviderSDK
    ProviderSDK --> ProcessResponse
    ProcessResponse --> UserModel
    FunctionCalls --> ModeEnum
    Multimodal --> ProcessResponse
    Partial -.-> ProcessResponse
    Iterable -.-> ProcessResponse
    Maybe -.-> ProcessResponse
    Validators --> UserModel
```

**Key Code Entities**:

| Component | File Path | Role |
|-----------|-----------|------|
| `from_provider()` | [instructor/auto_client.py]() | Universal factory for creating provider clients |
| `Instructor` | [instructor/core/client.py]() | Main client class wrapping provider SDKs |
| `patch()` | [instructor/core/patch.py]() | Core function that injects structured output capabilities |
| `process_response()` | [instructor/processing/response.py]() | Dispatcher that parses provider responses based on mode |
| `openai_schema()` | [instructor/processing/function_calls.py]() | Converts Pydantic models to JSON schemas |
| `Mode` | [instructor/mode.py]() | Enum defining provider-specific parsing strategies |

Sources: [instructor/core/client.py](), [instructor/core/patch.py](), [instructor/processing/response.py](), [pyproject.toml:20-23]()

## Request Execution Flow

This diagram shows how a user request flows through the system, mapping each stage to specific code constructs:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Client as "Instructor<br/>(client.py:Instructor)"
    participant Patch as "patch()<br/>(patch.py:patch)"
    participant Cache as "AutoCache<br/>(patch.py)"
    participant Retry as "retry_sync<br/>(retry.py)"
    participant Provider as "Provider SDK<br/>(openai.OpenAI)"
    participant Process as "process_response<br/>(response.py)"
    participant Pydantic as "BaseModel.model_validate"
    
    User->>Client: create(response_model=Model, messages=[...])
    Client->>Patch: execute patched create
    Patch->>Cache: check cache key
    alt Cache Hit
        Cache-->>User: Return cached model
    else Cache Miss
        Patch->>Retry: retry_sync(func, max_retries)
        loop Until valid or exhausted
            Retry->>Provider: chat.completions.create(**kwargs)
            Provider-->>Retry: raw response
            Retry->>Process: process_response(response, mode)
            Process->>Pydantic: model_validate(parsed_data)
            alt Validation Success
                Pydantic-->>Process: Valid model instance
                Process-->>Retry: model with _raw_response
                Retry->>Cache: store(cache_key, model)
                Retry-->>User: Validated model
            else Validation Error
                Pydantic-->>Process: ValidationError
                Process-->>Retry: Raise exception
                Note over Retry: Append error to messages
                Note over Retry: Retry with feedback
            end
        end
    end
```

**Flow Stages**:

1. **Entry**: User calls `client.chat.completions.create()` with `response_model`
2. **Patch Layer**: `patch()` wraps the provider's create function [instructor/core/patch.py:50-150]()
3. **Cache Check**: AutoCache checks for cached responses [instructor/core/patch.py:100-120]()
4. **Retry Loop**: Tenacity-based retry with validation feedback [instructor/core/retry.py:40-200]()
5. **Provider Call**: Native SDK makes the API request
6. **Response Processing**: `process_response()` extracts data based on mode [instructor/processing/response.py:100-300]()
7. **Validation**: Pydantic validates against the schema
8. **Return**: Validated model returned with `_raw_response` attached

Sources: [instructor/core/patch.py](), [instructor/core/retry.py](), [instructor/processing/response.py](), [docs/architecture.md:7-46]()

## Mode System and Response Parsing

The `Mode` enum defines how Instructor formats requests and parses responses for different providers. Each mode corresponds to a specific provider API pattern.

```mermaid
graph LR
    subgraph "Mode Enum - instructor/mode.py"
        TOOLS["Mode.TOOLS<br/>(OpenAI function calling)"]
        TOOLS_STRICT["Mode.TOOLS_STRICT<br/>(OpenAI strict schema)"]
        JSON["Mode.JSON<br/>(JSON mode)"]
        ANTHROPIC_TOOLS["Mode.ANTHROPIC_TOOLS"]
        ANTHROPIC_JSON["Mode.ANTHROPIC_JSON"]
        GEMINI_TOOLS["Mode.GEMINI_TOOLS"]
        VERTEXAI_TOOLS["Mode.VERTEXAI_TOOLS"]
    end
    
    subgraph "Response Handlers - instructor/processing/response.py"
        ProcessResponse["process_response()"]
        HandleResponse["handle_response_model()"]
        ParseJSON["parse from response.content"]
        ParseTools["parse from tool_calls"]
    end
    
    TOOLS --> ProcessResponse
    TOOLS_STRICT --> ProcessResponse
    JSON --> ProcessResponse
    ANTHROPIC_TOOLS --> ProcessResponse
    GEMINI_TOOLS --> ProcessResponse
    
    ProcessResponse --> HandleResponse
    HandleResponse --> ParseJSON
    HandleResponse --> ParseTools
    
    subgraph "Provider Utils"
        OpenAIUtils["providers/openai/utils.py"]
        AnthropicUtils["providers/anthropic/utils.py"]
        GoogleUtils["providers/google/utils.py"]
    end
    
    ParseTools --> OpenAIUtils
    ParseTools --> AnthropicUtils
    ParseTools --> GoogleUtils
```

**Mode Responsibilities**:
- **Request Formatting**: Convert Pydantic schema to provider-specific format (tools, JSON schema, etc.)
- **Response Parsing**: Extract structured data from provider responses
- **Validation**: Route to appropriate Pydantic validation path

**Common Modes**:

| Mode | Provider | Request Format | Response Format |
|------|----------|----------------|-----------------|
| `TOOLS` | OpenAI, Groq, Mistral | Function calling with tools parameter | Parse from `tool_calls[0].function.arguments` |
| `TOOLS_STRICT` | OpenAI | Strict structured outputs | Parse from `tool_calls[0].function.arguments` |
| `JSON` | Generic | JSON schema in prompt | Parse from `response.content` as JSON |
| `ANTHROPIC_TOOLS` | Anthropic | Tool definitions | Parse from `content[0].input` |
| `GEMINI_TOOLS` | Google Gemini | Function declarations | Parse from `function_call.args` |

Sources: [instructor/mode.py](), [instructor/processing/response.py:1-50](), [docs/architecture.md:102-138]()

## Provider Integration Pattern

This diagram shows how new providers integrate with Instructor's core system:

```mermaid
graph TB
    subgraph "Universal Entry - instructor/auto_client.py"
        FromProvider["from_provider(provider_string)"]
    end
    
    subgraph "Provider Implementations"
        FromOpenAI["from_openai()<br/>providers/openai/client.py"]
        FromAnthropic["from_anthropic()<br/>providers/anthropic/client.py"]
        FromGemini["from_gemini()<br/>providers/google/client.py"]
        FromOther["from_*(15+ providers)"]
    end
    
    subgraph "Provider Utils"
        OpenAIReask["reask_messages<br/>providers/openai/utils.py"]
        AnthropicReask["reask_messages<br/>providers/anthropic/utils.py"]
        GoogleReask["reask_messages<br/>providers/google/utils.py"]
    end
    
    subgraph "Native SDKs"
        OpenAISDK["openai.OpenAI<br/>openai.AsyncOpenAI"]
        AnthropicSDK["anthropic.Anthropic"]
        GeminiSDK["google.generativeai"]
    end
    
    FromProvider -->|Routes to| FromOpenAI
    FromProvider -->|Routes to| FromAnthropic
    FromProvider -->|Routes to| FromGemini
    FromProvider -->|Routes to| FromOther
    
    FromOpenAI --> OpenAISDK
    FromAnthropic --> AnthropicSDK
    FromGemini --> GeminiSDK
    
    FromOpenAI -.->|Uses| OpenAIReask
    FromAnthropic -.->|Uses| AnthropicReask
    FromGemini -.->|Uses| GoogleReask
    
    subgraph "Returns"
        InstructorClient["Instructor<br/>AsyncInstructor"]
    end
    
    FromOpenAI --> InstructorClient
    FromAnthropic --> InstructorClient
    FromGemini --> InstructorClient
```

**Integration Pattern**:

1. **Provider Client Factory**: Each provider has a `from_*()` function in `instructor/providers/{provider}/client.py`
2. **SDK Wrapping**: Factory accepts native SDK client and returns `Instructor`/`AsyncInstructor`
3. **Mode Selection**: Factory specifies default mode(s) for the provider
4. **Utils Module**: Provider-specific logic in `instructor/providers/{provider}/utils.py` handles:
   - Response parsing
   - Reask message formatting
   - Provider-specific quirks

**Example Provider Structure**:
```
instructor/providers/openai/
├── __init__.py
├── client.py          # from_openai() factory
└── utils.py           # OpenAI-specific response handling
```

Sources: [instructor/auto_client.py](), [instructor/providers/openai/client.py](), [instructor/providers/anthropic/client.py](), [NEW_PROVIDER_AGENT_INSTRUCTIONS.md:30-159]()

## Core Components and Dependencies

The following table maps major functional areas to their code locations:

| Functional Area | Primary Files | Key Classes/Functions | Dependencies |
|----------------|---------------|----------------------|--------------|
| **Client Management** | [instructor/core/client.py]() | `Instructor`, `AsyncInstructor`, `create()`, `create_partial()`, `create_iterable()` | `openai`, `pydantic` |
| **Request Patching** | [instructor/core/patch.py]() | `patch()`, `AutoCache` | `diskcache`, `jinja2` |
| **Retry Logic** | [instructor/core/retry.py]() | `retry_sync()`, `retry_async()` | `tenacity` |
| **Response Processing** | [instructor/processing/response.py]() | `process_response()`, `handle_response_model()` | `pydantic-core` |
| **Schema Generation** | [instructor/processing/function_calls.py]() | `openai_schema()`, `OpenAISchema` | `docstring-parser` |
| **Validation** | [instructor/processing/validators.py]() | `llm_validator()`, `openai_moderation()` | `openai` |
| **Streaming** | [instructor/dsl/partial.py](), [instructor/dsl/iterable.py]() | `Partial`, `IterableBase`, `from_streaming_response()` | `jiter` |
| **Multimodal** | [instructor/processing/multimodal.py]() | `Image`, `Audio`, `PDF`, `convert_messages()` | `aiohttp`, `requests` |
| **Hooks** | [instructor/core/hooks.py]() | `Hooks`, `HookName` enum | - |
| **CLI Tools** | [instructor/cli/]() | `instructor usage`, `instructor jobs` | `typer`, `rich` |

Sources: [pyproject.toml:5-19](), [instructor/core/client.py](), [instructor/core/patch.py](), [instructor/processing/response.py]()

## Output Modes

Instructor supports three primary output patterns:

```mermaid
graph LR
    subgraph "Standard Mode"
        CreateStd["create(response_model=Model)"]
        SingleModel["Single validated Model instance"]
    end
    
    subgraph "Partial Streaming"
        CreatePartial["create_partial(response_model=Model)"]
        Generator["Generator[Partial[Model]]"]
        ProgressiveFields["Fields populate progressively"]
    end
    
    subgraph "Iterable Streaming"
        CreateIterable["create_iterable(response_model=Model)"]
        GenList["Generator[Model]"]
        MultipleObjects["Stream multiple complete objects"]
    end
    
    CreateStd --> SingleModel
    CreatePartial --> Generator
    Generator --> ProgressiveFields
    CreateIterable --> GenList
    GenList --> MultipleObjects
```

**Mode Comparison**:

| Method | Stream | Response Type | Use Case |
|--------|--------|---------------|----------|
| `create()` | No | `Model` | Single complete object extraction |
| `create_partial()` | Yes | `Generator[Partial[Model]]` | Real-time UI updates as fields arrive |
| `create_iterable()` | Yes | `Generator[Model]` | Extracting lists/multiple objects |
| `create_with_completion()` | No | `tuple[Model, Completion]` | Access raw provider response |

**Implementation Details**:
- **Partial**: Uses `jiter` to parse incomplete JSON, makes all fields `Optional` [instructor/dsl/partial.py:1-100]()
- **Iterable**: Detects object boundaries in token stream, validates each complete object [instructor/dsl/iterable.py:1-150]()
- **Standard**: Waits for complete response before validation

Sources: [instructor/core/client.py:100-300](), [instructor/dsl/partial.py](), [instructor/dsl/iterable.py](), [docs/architecture.md:102-138]()

## Validation and Error Handling

The system implements a self-correcting retry loop where validation errors become prompts for the next attempt:

```mermaid
graph TD
    Start["User calls create()"] --> ValidateInput["Validate response_model schema"]
    ValidateInput --> CallProvider["Provider API call"]
    CallProvider --> ParseResponse["Parse response by mode"]
    ParseResponse --> ValidateModel{"Pydantic validation"}
    
    ValidateModel -->|Success| AttachRaw["Attach _raw_response"]
    AttachRaw --> Return["Return validated model"]
    
    ValidateModel -->|ValidationError| CheckRetries{"Retries remaining?"}
    CheckRetries -->|Yes| GenerateReask["Generate reask message<br/>with error details"]
    GenerateReask --> AppendError["Append error to messages"]
    AppendError --> CallProvider
    
    CheckRetries -->|No| RaiseException["Raise InstructorRetryException<br/>with all attempts"]
```

**Exception Types**:

| Exception | Module | Raised When |
|-----------|--------|-------------|
| `InstructorRetryException` | [instructor/core/exceptions.py]() | All retry attempts exhausted |
| `IncompleteOutputException` | [instructor/core/exceptions.py]() | Response truncated (`finish_reason=length`) |
| `ModeError` | [instructor/core/exceptions.py]() | Invalid mode for provider |
| `ClientError` | [instructor/core/exceptions.py]() | Wrong client type passed to factory |

**Reask Mechanism**:
1. Validation fails with `pydantic.ValidationError`
2. Error details extracted: field name, expected type, actual value
3. Reask message appended to conversation: "Previous response had errors in field X..."
4. Next attempt includes error context, allowing self-correction

Sources: [instructor/core/retry.py:40-200](), [instructor/core/exceptions.py](), [docs/architecture.md:160-166]()

## Hooks and Observability

The hook system provides event-driven observability without modifying core logic:

**Available Hook Points**:

| Hook Name | Event | Payload | Use Case |
|-----------|-------|---------|----------|
| `completion:kwargs` | Before provider call | `dict` with all request params | Logging request parameters |
| `completion:response` | After provider call | Raw provider response object | Capturing API responses |
| `parse:error` | Validation failure | `ValidationError` exception | Debugging validation issues |
| `completion:last_attempt` | Final retry exhausted | Exception object | Alerting on failures |
| `completion:error` | Provider API error | API exception | Error monitoring |

**Hook Registration**:
```python
from instructor.core.hooks import HookName

client.on(HookName.COMPLETION_KWARGS, lambda **kw: print(kw))
client.on(HookName.PARSE_ERROR, lambda e: logger.error(e))
```

**Metadata Access**:
Handlers can access metadata via `_instructor_meta` in kwargs:
- `attempt_number`: Current retry attempt
- `correlation_id`: Unique request identifier
- `mode`: Active mode
- `response_model_name`: Model class name

Sources: [instructor/core/hooks.py](), [docs/debugging.md:42-69](), [docs/index.md:708-792]()

## Dependencies and Package Structure

**Core Dependencies** (from [pyproject.toml:5-20]()):

| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | `>=2.0.0,<3.0.0` | Base OpenAI client |
| `pydantic` | `>=2.8.0,<3.0.0` | Schema definition and validation |
| `pydantic-core` | `>=2.18.0,<3.0.0` | Core validation engine |
| `tenacity` | `>=8.2.3,<10.0.0` | Retry logic implementation |
| `jiter` | `>=0.6.1,<0.12` | Fast incremental JSON parsing for streaming |
| `jinja2` | `>=3.1.4,<4.0.0` | Template rendering for prompts |
| `diskcache` | `>=5.6.3` | Persistent caching |
| `docstring-parser` | `>=0.16,<1.0` | Extract docstrings for schema descriptions |
| `typer` | `>=0.9.0,<1.0.0` | CLI framework |
| `rich` | `>=13.7.0,<15.0.0` | CLI output formatting |
| `aiohttp` | `>=3.9.1,<4.0.0` | Async HTTP for multimodal downloads |
| `requests` | `>=2.32.3,<3.0.0` | Sync HTTP for multimodal downloads |

**Optional Provider Dependencies**:
Each provider has its own extra installable via `pip install instructor[provider]`:

| Extra | Packages | Providers |
|-------|----------|-----------|
| `anthropic` | `anthropic==0.71.0`, `xmltodict` | Anthropic Claude |
| `groq` | `groq>=0.4.2` | Groq |
| `cohere` | `cohere>=5.1.8` | Cohere |
| `vertexai` | `google-cloud-aiplatform>=1.53.0` | Google Vertex AI |
| `google-genai` | `google-genai>=1.5.0` | Google GenAI SDK |
| `cerebras_cloud_sdk` | `cerebras-cloud-sdk>=1.5.0` | Cerebras |
| `fireworks-ai` | `fireworks-ai>=0.15.4` | Fireworks AI |
| `mistral` | `mistralai>=1.5.1` | Mistral AI |
| `litellm` | `litellm>=1.35.31` | LiteLLM (100+ providers) |
| `bedrock` | `boto3>=1.34.0` | AWS Bedrock |
| `writer` | `writer-sdk>=2.2.0` | Writer |

See [pyproject.toml:77-96]() for complete list of optional dependencies.

Sources: [pyproject.toml:5-20](), [pyproject.toml:77-96]()

## Module Organization

The codebase is organized into distinct functional areas:

```
instructor/
├── __init__.py                 # Public API exports
├── core/                       # Core client and execution
│   ├── client.py              # Instructor/AsyncInstructor classes
│   ├── patch.py               # Request patching and caching
│   ├── retry.py               # Retry loop implementation
│   ├── hooks.py               # Event system
│   └── exceptions.py          # Exception definitions
├── processing/                 # Request/response processing
│   ├── response.py            # Response dispatcher
│   ├── function_calls.py      # Schema generation
│   ├── validators.py          # Custom validators
│   └── multimodal.py          # Image/Audio/PDF handling
├── dsl/                       # Domain-specific language
│   ├── partial.py             # Partial streaming
│   ├── iterable.py            # Iterable streaming
│   ├── maybe.py               # Error wrapping
│   └── citation.py            # Citation validation
├── providers/                  # Provider integrations
│   ├── openai/
│   ├── anthropic/
│   ├── google/
│   └── ...                    # 15+ providers
├── cli/                       # Command-line tools
├── mode.py                    # Mode enum definition
└── auto_client.py             # from_provider() factory
```

**Deprecated Layer**: Compatibility shims exist in root directory (e.g., `instructor/client.py`, `instructor/patch.py`) that redirect to new locations via `__getattr__` with deprecation warnings.

Sources: [instructor/core/](), [instructor/processing/](), [instructor/dsl/](), [instructor/providers/]()

## Next Steps

- For detailed provider integration patterns, see [Provider Integration](#4)
- For validation mechanisms and retry configuration, see [Validation and Retry Logic](#3.3)
- For streaming and advanced output patterns, see [DSL Components](#5)
- For production deployment considerations, see [Advanced Features](#6)
- For contributing new providers, see [Contributing Guide](#9.4)

---

