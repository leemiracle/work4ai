<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 14 Architecture and Internals · fetched 2026-11-19 -->

# Architecture and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/concepts/error_handling.md](docs/concepts/error_handling.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/examples/tracing_with_langfuse.md](docs/examples/tracing_with_langfuse.md)
- [docs/index.md](docs/index.md)
- [instructor/__init__.py](instructor/__init__.py)
- [instructor/core/__init__.py](instructor/core/__init__.py)
- [instructor/core/exceptions.py](instructor/core/exceptions.py)
- [instructor/core/retry.py](instructor/core/retry.py)
- [instructor/exceptions.py](instructor/exceptions.py)
- [instructor/function_calls.py](instructor/function_calls.py)
- [instructor/mode.py](instructor/mode.py)
- [instructor/patch.py](instructor/patch.py)
- [instructor/process_response.py](instructor/process_response.py)
- [instructor/processing/function_calls.py](instructor/processing/function_calls.py)
- [instructor/processing/multimodal.py](instructor/processing/multimodal.py)
- [instructor/processing/response.py](instructor/processing/response.py)
- [instructor/providers/__init__.py](instructor/providers/__init__.py)
- [instructor/providers/cohere/client.py](instructor/providers/cohere/client.py)
- [instructor/providers/cohere/utils.py](instructor/providers/cohere/utils.py)
- [instructor/providers/fireworks/client.py](instructor/providers/fireworks/client.py)
- [instructor/providers/openai/utils.py](instructor/providers/openai/utils.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-examples.txt](requirements-examples.txt)
- [requirements.txt](requirements.txt)
- [tests/test_exception_backwards_compat.py](tests/test_exception_backwards_compat.py)
- [tests/test_json_extraction.py](tests/test_json_extraction.py)
- [tests/test_patch.py](tests/test_patch.py)
- [tests/test_retry_json_mode.py](tests/test_retry_json_mode.py)
- [uv.lock](uv.lock)

</details>



This document provides internal architecture documentation for contributors and advanced users of the instructor library. It covers the system architecture, execution flow, module organization, error handling patterns, testing strategy, and contribution guidelines.

For end-user documentation, see [Overview](#1) and [Installation and Setup](#2). For debugging techniques, see the debugging sections below.

## System Architecture Overview

The Instructor library acts as an intelligent middleware layer between user applications and LLM providers, providing structured output extraction with validation and retry capabilities.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User_Application_Layer"
        UserCode["User Application Code"]
        PydanticModels["Pydantic BaseModel<br/>Definitions"]
    end
    
    subgraph "Instructor_Core_Library"
        FromProvider["from_provider()<br/>Factory"]
        ProviderClients["Provider-Specific<br/>Clients"]
        InstructorClient["Instructor/<br/>AsyncInstructor"]
        
        subgraph "Request_Processing_Pipeline"
            Patch["Patch Layer"]
            Retry["Retry Layer<br/>(Tenacity)"]
            Validation["Pydantic Validation"]
            Dispatcher["Response Dispatcher"]
        end
        
        subgraph "DSL_Components"
            Partial["Partial<br/>Streaming Types"]
            Iterable["IterableModel<br/>Multiple Objects"]
            Maybe["Maybe<br/>Error Handling"]
        end
        
        subgraph "Cross_Cutting_Concerns"
            Hooks["Hooks System"]
            Cache["Caching Layer"]
            Logging["Logging/<br/>Observability"]
        end
    end
    
    subgraph "LLM_Provider_APIs"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Google["Google GenAI/<br/>Vertex AI"]
        Others["15+ Other<br/>Providers"]
    end
    
    UserCode -->|"1. Define response_model"| PydanticModels
    UserCode -->|"2. Initialize"| FromProvider
    FromProvider -->|"Creates"| InstructorClient
    InstructorClient -->|"Wraps"| ProviderClients
    
    PydanticModels -->|"Schema Generation"| InstructorClient
    
    InstructorClient -->|"3. create()"| Patch
    Patch -->|"Check Cache"| Cache
    Patch -->|"Apply Retry Logic"| Retry
    
    Retry -->|"API Call"| ProviderClients
    ProviderClients --> OpenAI
    ProviderClients --> Anthropic
    ProviderClients --> Google
    ProviderClients --> Others
    
    OpenAI -->|"Response"| Dispatcher
    Anthropic -->|"Response"| Dispatcher
    Google -->|"Response"| Dispatcher
    Others -->|"Response"| Dispatcher
    
    Dispatcher -->|"Emit Hooks"| Hooks
    Dispatcher -->|"Mode-based Parsing"| Validation
    Validation -->|"Success"| UserCode
    Validation -->|"Failure + Retries"| Retry
    
    Cache -.->|"Cache Hit"| UserCode
    Logging -.->|"Observes All Stages"| Patch
```

**Key Components:**

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| `from_provider()` | `instructor/auto_client.py` | Universal provider factory |
| `Instructor` / `AsyncInstructor` | `instructor/core/client.py` | Main client classes |
| `patch()` | `instructor/core/patch.py` | Request/response patching |
| Response Dispatcher | `instructor/processing/response.py` | Mode-based parsing |
| Hooks System | `instructor/core/hooks.py` | Event-based observability |

**Sources:** [docs/architecture.md:1-173](), [instructor/core/client.py](), [instructor/core/patch.py](), [instructor/auto_client.py]()

### Provider Integration Architecture

```mermaid
graph TB
    subgraph "Universal_Entry_Point"
        FP["from_provider()<br/>String-based factory"]
    end
    
    subgraph "Provider_Specific_Wrappers"
        FO["from_openai()"]
        FA["from_anthropic()"]
        FG["from_gemini()"]
        FM["from_mistral()"]
        FC["from_cohere()"]
        FOTH["12+ other<br/>from_* functions"]
    end
    
    subgraph "Native_Provider_SDKs"
        OAISDK["openai.OpenAI/<br/>AsyncOpenAI"]
        ANTSDK["anthropic.Anthropic"]
        GENSDK["google.generativeai"]
        MISSDK["mistralai.client"]
        COHSDK["cohere.Client"]
    end
    
    subgraph "Mode_System"
        TM["Tool Modes:<br/>TOOLS, PARALLEL_TOOLS,<br/>ANTHROPIC_TOOLS,<br/>GEMINI_TOOLS, etc."]
        JM["JSON Modes:<br/>JSON, MD_JSON,<br/>ANTHROPIC_JSON, etc."]
        SM["Structured Output:<br/>TOOLS_STRICT,<br/>MISTRAL_STRUCTURED_OUTPUTS"]
    end
    
    subgraph "Unified_Client_Interface"
        IC["Instructor/<br/>AsyncInstructor"]
        CR["create()"]
        CRP["create_partial()"]
        CRI["create_iterable()"]
    end
    
    FP -->|"Routes to"| FO
    FP -->|"Routes to"| FA
    FP -->|"Routes to"| FG
    FP -->|"Routes to"| FM
    FP -->|"Routes to"| FC
    FP -->|"Routes to"| FOTH
    
    FO --> OAISDK
    FA --> ANTSDK
    FG --> GENSDK
    FM --> MISSDK
    FC --> COHSDK
    
    FO -->|"+ mode"| IC
    FA -->|"+ mode"| IC
    FG -->|"+ mode"| IC
    
    IC --> CR
    IC --> CRP
    IC --> CRI
    
    TM -.->|"Determines parsing"| IC
    JM -.->|"Determines parsing"| IC
    SM -.->|"Determines parsing"| IC
```

The provider integration system uses a factory pattern with provider-specific wrappers that all produce the same unified client interface. The Mode system determines how requests are formatted and responses are parsed for each provider.

**Sources:** [instructor/auto_client.py](), [instructor/providers/openai/client.py](), [instructor/providers/anthropic/client.py](), [instructor/mode.py]()

## Execution Flow

The request lifecycle follows a well-defined path through patching, caching, retry, validation, and response processing.

### Request Lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant User
    participant Client as "Instructor Client"
    participant Hooks as "Hook System"
    participant Cache
    participant Retry as "Retry Layer<br/>(Tenacity)"
    participant Provider as "LLM Provider"
    participant Dispatcher
    participant Validator as "Pydantic Validator"
    
    User->>Client: "create(response_model=Model,<br/>messages=[...],<br/>max_retries=3)"
    
    Client->>Hooks: "emit('completion:kwargs',<br/>kwargs)"
    
    Client->>Cache: "check(cache_key)"
    alt "Cache Hit"
        Cache-->>Client: "Return cached model"
        Client-->>User: "Validated Model"
    else "Cache Miss"
        Client->>Retry: "retry_sync(create_fn,<br/>max_retries)"
        
        loop "Retry Attempts (up to max_retries)"
            Retry->>Provider: "API Call with<br/>messages + schema"
            Provider-->>Retry: "Raw Response<br/>(JSON/Tool Call)"
            
            Retry->>Hooks: "emit('completion:response',<br/>response)"
            
            Retry->>Dispatcher: "process_response(response,<br/>mode)"
            Dispatcher->>Dispatcher: "Extract JSON based<br/>on mode"
            Dispatcher->>Validator: "model_validate_json<br/>(json_data)"
            
            alt "Validation Success"
                Validator-->>Dispatcher: "Valid Model Instance"
                Dispatcher-->>Retry: "Success"
                Retry->>Cache: "store(cache_key, model)"
                Retry-->>Client: "Validated Model"
            else "Validation Error"
                Validator-->>Dispatcher: "ValidationError"
                Dispatcher-->>Retry: "Raise ValidationError"
                Retry->>Hooks: "emit('parse:error', error)"
                
                alt "Retries Remaining"
                    Retry->>Retry: "Append error to messages"
                else "Max Retries Exhausted"
                    Retry->>Hooks: "emit('completion:last_attempt',<br/>error)"
                    Retry-->>Client: "Raise InstructorRetryException"
                    Client-->>User: "Exception with all attempts"
                end
            end
        end
    end
```

**Key Steps:**

1. **Request Preparation** - `patch()` wraps the provider's `create()` method
2. **Cache Check** - Deterministic cache key from model+messages+mode+schema
3. **Retry Loop** - Tenacity-backed retry with validation feedback
4. **Response Parsing** - Mode-based extraction (tool calls, JSON fields, or text)
5. **Validation** - Pydantic model validation with field validators
6. **Reask on Error** - Error messages appended to conversation for LLM self-correction

**Sources:** [instructor/core/patch.py](), [docs/architecture.md:7-44](), [instructor/processing/response.py]()

### Streaming Architecture

```mermaid
graph TB
    subgraph "User_Request_Types"
        A1["response_model:<br/>BaseModel"]
        A2["response_model:<br/>Partial[BaseModel]"]
        A3["response_model:<br/>Iterable[BaseModel]"]
    end
    
    subgraph "Client_Methods"
        B1["create()<br/>stream=False"]
        B2["create_partial()<br/>stream=True"]
        B3["create_iterable()<br/>stream=True"]
    end
    
    subgraph "Streaming_Strategies"
        C1["Non-Streaming:<br/>Wait for Complete<br/>Response"]
        C2["Partial Streaming:<br/>Progressive Field<br/>Population"]
        C3["Iterable Streaming:<br/>Multiple Complete<br/>Objects"]
    end
    
    subgraph "Processing_Layer"
        D1["Accumulate<br/>Full Response"]
        D2["Parse Incomplete<br/>JSON with jiter"]
        D3["Detect Object<br/>Boundaries"]
    end
    
    subgraph "Validation_Layer"
        E1["Standard<br/>Validation"]
        E2["Partial Model<br/>Validation<br/>(All fields Optional)"]
        E3["Per-Object<br/>Validation"]
    end
    
    subgraph "Output_to_User"
        F1["Single Complete<br/>Model"]
        F2["Generator[Partial Models]<br/>Fields fill over time"]
        F3["Generator[Complete Models]<br/>One at a time"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    
    C1 --> D1
    C2 --> D2
    C3 --> D3
    
    D1 --> E1
    D2 --> E2
    D3 --> E3
    
    E1 --> F1
    E2 --> F2
    E3 --> F3
```

**Streaming Modes:**

| Mode | Implementation | Use Case |
|------|----------------|----------|
| Standard `create()` | Waits for complete response | Single complete object |
| `create_partial()` | Uses `jiter` for incomplete JSON parsing | Real-time UI updates |
| `create_iterable()` | Detects object boundaries `[`, `]` | Multiple objects streaming |

**Sources:** [instructor/dsl/partial.py](), [instructor/dsl/iterable.py](), [docs/architecture.md:104-139]()

## Module Organization

The codebase is organized into a modular structure with a backwards compatibility layer to support gradual migration.

### Package Structure

```mermaid
graph TB
    subgraph "Public_API"
        INIT["instructor/__init__.py<br/>Main Exports"]
        INIT_FROM["from_provider,<br/>from_openai,<br/>from_anthropic, etc."]
        INIT_DSL["Partial, Iterable,<br/>Maybe, Citation"]
        INIT_CORE["Instructor,<br/>AsyncInstructor,<br/>Mode"]
    end
    
    subgraph "Core_Implementation"
        CORE_CLIENT["instructor/core/client.py<br/>Instructor/AsyncInstructor"]
        CORE_PATCH["instructor/core/patch.py<br/>patch()"]
        CORE_HOOKS["instructor/core/hooks.py<br/>Hook system"]
        CORE_EXCEPT["instructor/core/exceptions.py<br/>Exception classes"]
    end
    
    subgraph "Processing_Layer"
        PROC_FUNC["instructor/processing/<br/>function_calls.py"]
        PROC_SCHEMA["instructor/processing/<br/>schema.py"]
        PROC_RESP["instructor/processing/<br/>response.py"]
        PROC_MULTI["instructor/processing/<br/>multimodal.py"]
    end
    
    subgraph "DSL_Components"
        DSL_PARTIAL["instructor/dsl/partial.py"]
        DSL_ITER["instructor/dsl/iterable.py"]
        DSL_MAYBE["instructor/dsl/maybe.py"]
        DSL_CITE["instructor/dsl/citation.py"]
    end
    
    subgraph "Provider_Implementations"
        PROV_OPENAI["instructor/providers/<br/>openai/"]
        PROV_ANTH["instructor/providers/<br/>anthropic/"]
        PROV_GOOGLE["instructor/providers/<br/>google/"]
        PROV_MISC["instructor/providers/<br/>.../"]
    end
    
    subgraph "Compatibility_Layer"
        COMPAT_CLIENT["instructor/client.py<br/>__getattr__ redirect"]
        COMPAT_PATCH["instructor/patch.py<br/>__getattr__ redirect"]
        COMPAT_PROCESS["instructor/process_response.py<br/>__getattr__ redirect"]
    end
    
    INIT --> INIT_FROM
    INIT --> INIT_DSL
    INIT --> INIT_CORE
    
    INIT_FROM --> PROV_OPENAI
    INIT_FROM --> PROV_ANTH
    INIT_FROM --> PROV_GOOGLE
    
    INIT_CORE --> CORE_CLIENT
    INIT_CORE --> CORE_PATCH
    
    INIT_DSL --> DSL_PARTIAL
    INIT_DSL --> DSL_ITER
    INIT_DSL --> DSL_MAYBE
    
    CORE_CLIENT --> CORE_PATCH
    CORE_CLIENT --> CORE_HOOKS
    CORE_PATCH --> PROC_RESP
    
    PROC_RESP --> PROC_FUNC
    PROC_RESP --> PROC_SCHEMA
    PROC_RESP --> PROC_MULTI
    
    COMPAT_CLIENT -.->|"__getattr__<br/>redirect"| CORE_CLIENT
    COMPAT_PATCH -.->|"__getattr__<br/>redirect"| CORE_PATCH
    COMPAT_PROCESS -.->|"__getattr__<br/>redirect"| PROC_RESP
```

**Module Responsibilities:**

| Module | Purpose |
|--------|---------|
| `instructor/core/` | Core client, patching, hooks, exceptions |
| `instructor/processing/` | Response processing, schema generation, multimodal |
| `instructor/dsl/` | Domain-specific language components (Partial, Iterable, Maybe) |
| `instructor/providers/` | Provider-specific implementations |
| `instructor/utils/` | Utility functions and provider registry |

### Backwards Compatibility Layer

The deprecated compatibility layer uses `__getattr__` to lazily import from new locations and issue deprecation warnings:

**Pattern:**
```python
# In instructor/client.py (deprecated)
def __getattr__(name: str):
    if name in ["Instructor", "AsyncInstructor"]:
        import warnings
        warnings.warn(
            f"Importing {name} from instructor.client is deprecated. "
            f"Import from instructor.core.client instead.",
            DeprecationWarning
        )
        from instructor.core.client import ...
        return ...
```

This allows gradual migration until v2.0.0 when the old imports will be removed.

**Sources:** [instructor/__init__.py](), [instructor/core/client.py](), [instructor/core/patch.py](), [instructor/processing/response.py](), [instructor/dsl/partial.py]()

## Error Handling and Debugging

The library implements a comprehensive error handling system with specific exception types and debugging capabilities.

### Exception Hierarchy

```mermaid
graph TB
    subgraph "Exception_Types"
        VE["ValidationError<br/>(Pydantic)"]
        ICE["IncompleteOutputException<br/>finish_reason=length"]
        IRE["InstructorRetryException<br/>Retry exhaustion"]
        CE["ConfigurationError<br/>Setup issues"]
        ME["ModeError<br/>Invalid mode"]
    end
    
    subgraph "Retry_Decision_Tree"
        VALIDATE{"Validate"}
        CHECK_RETRIES{"Retries<br/>Remaining?"}
        REASK["Generate Reask<br/>Message"]
        RETRY_API["Retry API Call"]
        FAIL["Raise Exception"]
        SUCCESS["Return Model"]
        
        VALIDATE -->|"Pass"| SUCCESS
        VALIDATE -->|"Fail"| VE
        VE --> CHECK_RETRIES
        CHECK_RETRIES -->|"Yes"| REASK
        REASK --> RETRY_API
        RETRY_API --> VALIDATE
        CHECK_RETRIES -->|"No"| IRE
        IRE --> FAIL
    end
    
    subgraph "Error_Context"
        IRE_CTX["InstructorRetryException<br/>Properties:"]
        N_ATT["n_attempts"]
        LAST_COMP["last_completion"]
        CREATE_KW["create_kwargs"]
        FAILED_ATT["failed_attempts"]
        
        IRE_CTX --> N_ATT
        IRE_CTX --> LAST_COMP
        IRE_CTX --> CREATE_KW
        IRE_CTX --> FAILED_ATT
    end
```

**Exception Classes:**

| Exception | Location | Purpose |
|-----------|----------|---------|
| `InstructorRetryException` | `instructor/core/exceptions.py` | Raised when max retries exhausted, contains full context |
| `IncompleteOutputException` | `instructor/core/exceptions.py` | Raised when LLM output is truncated |
| `ModeError` | `instructor/core/exceptions.py` | Raised when invalid mode for provider |
| `ConfigurationError` | `instructor/core/exceptions.py` | Raised for configuration issues |

### Debugging Strategies

**Enable Debug Logging:**

```bash
# Quick debug mode with correlation IDs
export INSTRUCTOR_DEBUG=1
python your_script.py
```

**Hook System for Observability:**

The hook system provides event-based observability at key points:

| Hook Name | When Fired | Data Provided |
|-----------|------------|---------------|
| `completion:kwargs` | Before provider call | Request parameters |
| `completion:response` | After provider call | Raw response object |
| `parse:error` | On parse failure | Exception details |
| `completion:last_attempt` | Final retry | Error context |
| `completion:error` | API error | Exception details |

**Inspect Raw Responses:**

```python
model = client.chat.completions.create(...)
raw = getattr(model, "_raw_response", None)  # Provider-specific response
```

**Capture Retry Context:**

```python
from instructor.core.exceptions import InstructorRetryException

try:
    client.chat.completions.create(...)
except InstructorRetryException as e:
    print("Attempts:", e.n_attempts)
    print("Last completion:", e.last_completion)
    print("Create kwargs:", e.create_kwargs)  # Reproducible input
    print("Failed attempts:", e.failed_attempts)
```

**Sources:** [instructor/core/exceptions.py](), [instructor/core/hooks.py](), [docs/debugging.md:1-193]()

## Testing Strategy

The testing strategy uses a provider testing matrix with parametrized tests and CI/CD workflows.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "GitHub_Actions_Workflows"
        TEST["test.yml<br/>Main Test Workflow"]
        DOCS["test_docs.yml<br/>Documentation Tests"]
        EVALS["evals.yml<br/>Weekly Evaluations"]
    end
    
    subgraph "test_yml_Jobs"
        CORE["core-tests<br/>(No LLM providers)"]
        PROVIDER["provider-tests<br/>(Parallel matrix)"]
        AUTO["auto-client-test<br/>(Multiple providers)"]
    end
    
    subgraph "Provider_Matrix"
        OPENAI["OpenAI Tests"]
        ANTHROPIC["Anthropic Tests"]
        GEMINI["Gemini Tests"]
        GENAI["Google GenAI Tests"]
        COHERE["Cohere Tests"]
        XAI["XAI Tests"]
    end
    
    subgraph "Test_Execution"
        SETUP["Setup:<br/>uv python install 3.11<br/>uv sync --all-extras"]
        RUN["Run:<br/>uv run pytest"]
    end
    
    TEST --> CORE
    TEST --> PROVIDER
    TEST --> AUTO
    
    PROVIDER --> OPENAI
    PROVIDER --> ANTHROPIC
    PROVIDER --> GEMINI
    PROVIDER --> GENAI
    PROVIDER --> COHERE
    PROVIDER --> XAI
    
    CORE --> SETUP
    PROVIDER --> SETUP
    AUTO --> SETUP
    
    SETUP --> RUN
```

**Workflow Details:**

The main test workflow in [.github/workflows/test.yml:1-101]() uses a matrix strategy:

1. **Core Tests** (Lines 10-33): Tests without LLM providers
   - Excludes provider-specific tests with `-k` filter
   - Uses environment variable `INSTRUCTOR_ENV=CI`
   
2. **Provider Tests** (Lines 35-76): Parallel matrix of provider-specific tests
   - Each provider runs independently with `fail-fast: false`
   - Uses `pytest -n auto` for parallel execution
   - API keys passed as secrets
   
3. **Auto Client Tests** (Lines 78-101): Tests requiring multiple providers
   - Validates `from_provider()` factory with multiple providers

**Sources:** [.github/workflows/test.yml:1-101]()

### Provider Testing Matrix

```mermaid
graph TB
    subgraph "Test_Organization"
        TESTS["tests/llm/"]
        OPENAI_DIR["test_openai/"]
        PERP_DIR["test_perplexity/"]
        ANTH_DIR["test_anthropic/"]
        GEMINI_DIR["test_gemini/"]
    end
    
    subgraph "Standard_Test_Files"
        CONFTEST["conftest.py<br/>API key checks<br/>Skip if missing"]
        UTIL["util.py<br/>models list<br/>modes list"]
        TEST_SIMPLE["test_simple.py<br/>Basic functionality"]
        TEST_MODES["test_modes.py<br/>Mode variations"]
        TEST_STREAM["test_stream.py<br/>Streaming tests"]
    end
    
    subgraph "Test_Patterns"
        PARAM["@pytest.mark.parametrize<br/>product(models, modes)"]
        ASYNC["@pytest.mark.asyncio<br/>async tests"]
        SKIP["@pytest.mark.skip<br/>conditional tests"]
    end
    
    TESTS --> OPENAI_DIR
    TESTS --> PERP_DIR
    TESTS --> ANTH_DIR
    TESTS --> GEMINI_DIR
    
    OPENAI_DIR --> CONFTEST
    OPENAI_DIR --> UTIL
    OPENAI_DIR --> TEST_SIMPLE
    OPENAI_DIR --> TEST_MODES
    OPENAI_DIR --> TEST_STREAM
    
    TEST_MODES --> PARAM
    TEST_SIMPLE --> ASYNC
    TEST_MODES --> SKIP
```

**Provider Test Structure:**

Each provider test directory follows this pattern from [tests/llm/test_perplexity/test_modes.py:1-98]():

1. **conftest.py**: API key validation and client fixtures
2. **util.py**: Supported models and modes lists
3. **test_*.py**: Parametrized tests with `product(models, modes)`

**Example Test Pattern:**
```python
@pytest.mark.parametrize("model, mode", product(models, modes))
def test_nested(model: str, mode: instructor.Mode, client: OpenAI):
    instructor_client = instructor.from_perplexity(client, mode=mode)
    # Test structured extraction with nested models
```

**Sources:** [tests/llm/test_perplexity/test_modes.py:1-98](), [.github/workflows/test.yml:35-76]()

## Quality Assurance

The instructor project implements multiple layers of quality assurance to maintain reliability across its extensive provider ecosystem.

### Quality Assurance Framework

```mermaid
graph TB
    subgraph "Automated Testing"
        A["Unit Tests"] --> B["pytest Framework"]
        C["Integration Tests"] --> D["Provider Testing"]
        E["Documentation Tests"] --> F["Live API Validation"]
        G["Weekly Evaluations"] --> H["Comprehensive Coverage"]
    end
    
    subgraph "Code Quality"
        I["Type Checking"] --> J["Pydantic Models"]
        K["API Validation"] --> L["OpenAI Schema"]
        M["Error Handling"] --> N["Retry Logic"]
        O["Performance"] --> P["Async Support"]
    end
    
    subgraph "Continuous Integration"
        Q["Pull Request Checks"] --> R["test_docs.yml"]
        S["Scheduled Testing"] --> T["evals.yml"]
        U["Multi-Provider Support"] --> V["Matrix Testing"]
        W["Environment Isolation"] --> X["Poetry & UV"]
    end
```

### Testing Best Practices

The codebase demonstrates several testing best practices:

1. **Parametrized Testing**: Using `@pytest.mark.parametrize` with `product(models, modes)` for comprehensive coverage
2. **Conditional Testing**: Using `@pytest.mark.skip()` for tests that need special conditions
3. **Structured Assertions**: Validating both individual fields and collection properties
4. **Environment Configuration**: Using environment variables for API keys and sensitive data

**Sources:** [tests/llm/test_perplexity/test_modes.py:1-98](), [.github/workflows/test_docs.yml:36-38](), [.github/workflows/evals.yml:32-35]()

---

