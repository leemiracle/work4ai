<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/examples/tracing_with_langfuse.md](docs/examples/tracing_with_langfuse.md)
- [docs/index.md](docs/index.md)
- [instructor/__init__.py](instructor/__init__.py)
- [instructor/function_calls.py](instructor/function_calls.py)
- [instructor/mode.py](instructor/mode.py)
- [instructor/patch.py](instructor/patch.py)
- [instructor/process_response.py](instructor/process_response.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-examples.txt](requirements-examples.txt)
- [requirements.txt](requirements.txt)
- [tests/test_patch.py](tests/test_patch.py)
- [uv.lock](uv.lock)

</details>



This page introduces the fundamental concepts that underpin Instructor's functionality. It explains how Instructor transforms LLM clients to produce structured, validated outputs through patching, response models, validation, and provider-specific modes.

For detailed information about specific topics, see:
- Patching mechanism and provider wrappers: [Patching Mechanism](#3.1)
- Schema generation and `OpenAISchema`: [Response Models and Schemas](#3.2)
- Retry logic and reasking: [Validation and Retry Logic](#3.3)
- Provider-specific API handling: [Modes and Provider Compatibility](#3.4)

---

## Overview: Four Core Components

Instructor is built on four foundational concepts that work together to extract structured data from LLMs:

1. **Client Patching**: Wrapping native LLM clients to add structured output capabilities
2. **Response Models**: Using Pydantic models to define output schemas
3. **Validation and Retry**: Automatic validation with intelligent retry logic
4. **Mode System**: Provider-specific handling of API requests and responses

---

## Client Patching and Initialization

### The Patching Concept

Instructor enhances existing LLM client libraries by "patching" them with additional functionality. This approach means Instructor does not introduce new API standards but instead extends existing ones from providers like OpenAI, Anthropic, and Google.

The patching process injects three new parameters into the client's completion methods:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `response_model` | `type[T]` or `Pydantic BaseModel` | Defines the expected output structure |
| `max_retries` | `int` | Controls retry attempts on validation failures |
| `context` | `dict` | Provides runtime data to validators and templates |

### Initialization Patterns

**Modern Approach (v1.0.0+)**: Use `from_provider` or provider-specific factories

```python
# Universal factory
client = instructor.from_provider("openai/gpt-4")

# Provider-specific factories
client = instructor.from_openai(openai.OpenAI())
client = instructor.from_anthropic(anthropic.Anthropic())
```

**Legacy Approach**: Direct patching with `patch()` or `apatch()`

```python
# Synchronous
client = instructor.patch(openai.OpenAI())

# Asynchronous
client = instructor.apatch(openai.AsyncOpenAI())
```

The modern approach returns an `Instructor` or `AsyncInstructor` client that wraps the native provider client, preserving the original API while adding structured output capabilities.

### Client Wrapper Architecture

```mermaid
graph TB
    UserCode["User Application Code"]
    
    subgraph "Initialization Layer"
        FromProvider["from_provider(provider_string)"]
        FromOpenAI["from_openai(OpenAI())"]
        FromAnthropic["from_anthropic(Anthropic())"]
        FromGemini["from_gemini(genai)"]
    end
    
    subgraph "Instructor Client Wrapper"
        InstructorClient["Instructor / AsyncInstructor"]
        CreateMethod["create()"]
        CreateWithCompletion["create_with_completion()"]
        CreatePartial["create_partial()"]
        CreateIterable["create_iterable()"]
    end
    
    subgraph "Native Provider Clients"
        OpenAIClient["openai.OpenAI"]
        AnthropicClient["anthropic.Anthropic"]
        GeminiClient["google.generativeai"]
    end
    
    subgraph "Core Processing"
        PatchLayer["instructor.core.patch.patch()"]
        ResponseHandler["instructor.processing.response"]
        Validator["Pydantic Validation"]
    end
    
    UserCode --> FromProvider
    UserCode --> FromOpenAI
    UserCode --> FromAnthropic
    
    FromProvider --> InstructorClient
    FromOpenAI --> InstructorClient
    FromAnthropic --> InstructorClient
    FromGemini --> InstructorClient
    
    InstructorClient --> OpenAIClient
    InstructorClient --> AnthropicClient
    InstructorClient --> GeminiClient
    
    InstructorClient --> CreateMethod
    InstructorClient --> CreateWithCompletion
    InstructorClient --> CreatePartial
    InstructorClient --> CreateIterable
    
    CreateMethod --> PatchLayer
    PatchLayer --> ResponseHandler
    ResponseHandler --> Validator
    Validator --> UserCode
```

Sources: [instructor/__init__.py:1-148](), [instructor/auto_client.py](), [instructor/core/client.py](), [docs/concepts/patching.md:1-187]()

---

## Response Models as Type-Safe Schemas

### Pydantic Models as the Interface

Instructor uses Pydantic `BaseModel` classes to define the structure of LLM outputs. The model serves multiple purposes:

1. **Schema Definition**: Converted to JSON Schema for the LLM
2. **Type Hints**: Enables IDE autocomplete and type checking
3. **Validation**: Enforces constraints on LLM outputs
4. **Documentation**: Field descriptions guide the LLM

### Basic Response Model Usage

```python
from pydantic import BaseModel, Field

class User(BaseModel):
    name: str = Field(description="Full name of the user")
    age: int = Field(ge=0, le=150, description="Age in years")
    email: str

client = instructor.from_openai(openai.OpenAI())

user = client.chat.completions.create(
    model="gpt-4",
    response_model=User,  # The Pydantic model defines the output
    messages=[{"role": "user", "content": "Extract: John Doe is 30"}]
)
# user is a fully validated User instance
```

### Schema Generation Flow

```mermaid
graph LR
    subgraph "User Definition"
        PydanticModel["Pydantic BaseModel<br/>(User, Report, etc.)"]
        FieldConstraints["Field Constraints<br/>(ge, le, pattern, etc.)"]
    end
    
    subgraph "instructor.processing.schema"
        GenerateOpenAI["generate_openai_schema()"]
        GenerateAnthropic["generate_anthropic_schema()"]
        GenerateGemini["generate_gemini_schema()"]
    end
    
    subgraph "Schema Formats"
        OpenAISchema["OpenAI Function Schema<br/>{name, parameters, description}"]
        AnthropicSchema["Anthropic Tool Schema<br/>{name, input_schema}"]
        GeminiSchema["Gemini Function Declaration"]
    end
    
    subgraph "API Request"
        OpenAITools["tools=[{type: function, function: schema}]"]
        AnthropicTools["tools=[{type: function, input_schema}]"]
        GeminiTools["tools=[FunctionDeclaration(...)]"]
    end
    
    PydanticModel --> GenerateOpenAI
    PydanticModel --> GenerateAnthropic
    PydanticModel --> GenerateGemini
    
    FieldConstraints --> GenerateOpenAI
    FieldConstraints --> GenerateAnthropic
    FieldConstraints --> GenerateGemini
    
    GenerateOpenAI --> OpenAISchema
    GenerateAnthropic --> AnthropicSchema
    GenerateGemini --> GeminiSchema
    
    OpenAISchema --> OpenAITools
    AnthropicSchema --> AnthropicTools
    GeminiSchema --> GeminiTools
```

Sources: [instructor/__init__.py:15-19](), [instructor/processing/schema.py](), [instructor/processing/function_calls.py:1-9]()

### The `OpenAISchema` Base Class

While not required, the `OpenAISchema` class (exported from `instructor.processing.function_calls`) extends Pydantic models with OpenAI-specific functionality. Most users work directly with standard Pydantic models, which are automatically converted.

---

## The Request Lifecycle

### Complete Flow with Validation

The request lifecycle involves multiple stages from user input to validated output:

```mermaid
sequenceDiagram
    participant User
    participant InstructorClient["Instructor.create()"]
    participant Hooks["instructor.core.hooks"]
    participant Cache["Cache Layer"]
    participant Retry["Tenacity Retry"]
    participant Provider["LLM Provider API"]
    participant Dispatcher["Response Dispatcher"]
    participant Pydantic["Pydantic Validator"]
    
    User->>InstructorClient: create(response_model=Model,<br/>messages=[...], max_retries=3)
    
    InstructorClient->>Hooks: emit(HookName.COMPLETION_KWARGS)
    Note over Hooks: Log request parameters
    
    InstructorClient->>Cache: check(cache_key)
    alt Cache Hit
        Cache-->>User: Return cached model
    else Cache Miss
        InstructorClient->>Retry: retry_sync(max_attempts=max_retries)
        
        loop Up to max_retries
            Retry->>Provider: API call with schema
            Provider-->>Retry: Raw response (JSON/tool call)
            
            Retry->>Hooks: emit(HookName.COMPLETION_RESPONSE)
            
            Retry->>Dispatcher: process_response(response, mode)
            Note over Dispatcher: Extract based on mode:<br/>TOOLS, JSON, ANTHROPIC_TOOLS, etc.
            
            Dispatcher->>Pydantic: model_validate_json(extracted_json)
            
            alt Validation Success
                Pydantic-->>Dispatcher: Valid Model Instance
                Dispatcher-->>Retry: Success
                Retry->>Cache: store(cache_key, model)
                Retry-->>User: Validated Model
            else ValidationError
                Pydantic-->>Dispatcher: ValidationError
                Dispatcher->>Hooks: emit(HookName.PARSE_ERROR)
                
                alt Retries Remaining
                    Dispatcher->>Retry: Raise with error details
                    Note over Retry: Append error to messages:<br/>"Previous response had errors: ..."
                else Max Retries Exhausted
                    Retry->>Hooks: emit(HookName.COMPLETION_LAST_ATTEMPT)
                    Retry-->>User: InstructorRetryException
                end
            end
        end
    end
```

Sources: [instructor/core/patch.py](), [instructor/processing/response.py](), [instructor/core/hooks.py](), [docs/examples/exact_citations.md:1-206]()

### Key Request Parameters

**`response_model`**: Defines the expected output type

- Accepts Pydantic `BaseModel` classes
- Also accepts `Partial[T]`, `Iterable[T]`, and `Maybe[T]` wrappers
- Determines the schema sent to the LLM

**`max_retries`**: Controls automatic retry behavior

- Default varies by implementation
- On validation failure, error details are sent back to the LLM
- Creates a self-correcting loop

**`context`**: Provides runtime data to validators and templates

- Dictionary passed to Pydantic validators via `ValidationInfo.context`
- Also used for Jinja2 template rendering in message content
- Enables context-aware validation

---

## The Mode System

### Purpose of Modes

Different LLM providers have different APIs for structured outputs. The `Mode` enumeration defines how Instructor formats requests and parses responses for each provider.

### Mode Categories

```mermaid
graph TB
    subgraph "Mode Enum"
        ModeClass["instructor.mode.Mode"]
    end
    
    subgraph "Tool-Based Modes"
        TOOLS["Mode.TOOLS<br/>(OpenAI function calling)"]
        PARALLEL_TOOLS["Mode.PARALLEL_TOOLS<br/>(Multiple tool calls)"]
        TOOLS_STRICT["Mode.TOOLS_STRICT<br/>(OpenAI strict mode)"]
        ANTHROPIC_TOOLS["Mode.ANTHROPIC_TOOLS<br/>(Claude tool use)"]
        GEMINI_TOOLS["Mode.GEMINI_TOOLS<br/>(Gemini function calling)"]
        VERTEXAI_TOOLS["Mode.VERTEXAI_TOOLS<br/>(Vertex AI tools)"]
        MISTRAL_TOOLS["Mode.MISTRAL_TOOLS"]
        COHERE_TOOLS["Mode.COHERE_TOOLS"]
    end
    
    subgraph "JSON-Based Modes"
        JSON["Mode.JSON<br/>(response_format=json_object)"]
        MD_JSON["Mode.MD_JSON<br/>(Markdown-wrapped JSON)"]
        JSON_SCHEMA["Mode.JSON_SCHEMA<br/>(OpenAI JSON schema)"]
        ANTHROPIC_JSON["Mode.ANTHROPIC_JSON"]
        GEMINI_JSON["Mode.GEMINI_JSON"]
        VERTEXAI_JSON["Mode.VERTEXAI_JSON"]
    end
    
    subgraph "Structured Output Modes"
        MISTRAL_STRUCTURED["Mode.MISTRAL_STRUCTURED_OUTPUTS"]
        GENAI_STRUCTURED["Mode.GENAI_STRUCTURED_OUTPUTS"]
    end
    
    ModeClass --> TOOLS
    ModeClass --> PARALLEL_TOOLS
    ModeClass --> TOOLS_STRICT
    ModeClass --> ANTHROPIC_TOOLS
    ModeClass --> GEMINI_TOOLS
    ModeClass --> VERTEXAI_TOOLS
    ModeClass --> MISTRAL_TOOLS
    ModeClass --> COHERE_TOOLS
    
    ModeClass --> JSON
    ModeClass --> MD_JSON
    ModeClass --> JSON_SCHEMA
    ModeClass --> ANTHROPIC_JSON
    ModeClass --> GEMINI_JSON
    ModeClass --> VERTEXAI_JSON
    
    ModeClass --> MISTRAL_STRUCTURED
    ModeClass --> GENAI_STRUCTURED
```

Sources: [instructor/mode.py:1-138](), [docs/concepts/patching.md:1-187]()

### Mode Selection

Modes are typically set automatically based on the provider:

```python
# Mode auto-selected based on provider
client = instructor.from_openai(openai.OpenAI())  # Mode.TOOLS (default)
client = instructor.from_anthropic(anthropic.Anthropic())  # Mode.ANTHROPIC_TOOLS

# Explicit mode override
client = instructor.from_openai(
    openai.OpenAI(),
    mode=instructor.Mode.JSON  # Use JSON mode instead
)
```

### Tool Modes vs JSON Modes

**Tool Modes** (`Mode.tool_modes()`):
- Use provider's function/tool calling APIs
- More reliable for complex schemas
- Support `tool_choice` for deterministic calls
- Examples: `TOOLS`, `ANTHROPIC_TOOLS`, `GEMINI_TOOLS`

**JSON Modes** (`Mode.json_modes()`):
- Request JSON in `response_format` or equivalent
- Simpler but less structured
- May require prompt engineering
- Examples: `JSON`, `MD_JSON`, `GEMINI_JSON`

---

## Validation and Context

### Validation Flow

Instructor automatically validates LLM outputs against the Pydantic model. On validation failure, it:

1. Captures the `ValidationError` with specific error details
2. Appends the error to the conversation history
3. Re-prompts the LLM with the error message
4. Repeats until validation succeeds or `max_retries` is exhausted

### Context-Based Validation

The `context` parameter enables validators to access runtime data:

```mermaid
graph TB
    subgraph "User Code"
        ContextDict["context = {<br/>  'source_text': '...',<br/>  'allowed_tags': [...],<br/>  'user_id': 123<br/>}"]
        CreateCall["client.create(<br/>  response_model=Model,<br/>  context=context<br/>)"]
    end
    
    subgraph "Validation Layer"
        ValidationInfo["Pydantic ValidationInfo"]
        ContextAccess["info.context.get('source_text')"]
        
        FieldValidator["@field_validator('citation')<br/>def check(cls, v, info):<br/>  text = info.context['source_text']<br/>  if v not in text:<br/>    raise ValueError(...)"]
        
        ModelValidator["@model_validator(mode='after')<br/>def check(self, info):<br/>  tags = info.context['allowed_tags']<br/>  if self.tag not in tags:<br/>    raise ValueError(...)"]
    end
    
    subgraph "Template Rendering"
        JinjaTemplates["Message content with {{ variable }}"]
        RenderedMessages["Rendered with context values"]
    end
    
    ContextDict --> CreateCall
    CreateCall --> ValidationInfo
    CreateCall --> JinjaTemplates
    
    ValidationInfo --> ContextAccess
    ContextAccess --> FieldValidator
    ContextAccess --> ModelValidator
    
    JinjaTemplates --> RenderedMessages
    ContextDict --> RenderedMessages
```

Sources: [docs/examples/exact_citations.md:1-206](), [docs/examples/bulk_classification.md:1-532](), [docs/llms.txt:767-856]()

### Dual Purpose of Context

The `context` parameter serves two distinct purposes:

1. **Validation Context**: Available in Pydantic validators via `ValidationInfo.context`
2. **Template Variables**: Used to render Jinja2 templates in message content

This enables patterns where the same data is used to both construct prompts and validate responses.

---

## Cross-Cutting Concerns

### Hook System

The `instructor.core.hooks` module provides event hooks at key lifecycle points:

| Hook Event | When Emitted | Use Case |
|------------|--------------|----------|
| `HookName.COMPLETION_KWARGS` | Before API call | Log request parameters |
| `HookName.COMPLETION_RESPONSE` | After API response | Log raw responses |
| `HookName.COMPLETION_ERROR` | On API error | Error monitoring |
| `HookName.PARSE_ERROR` | On validation failure | Debug validation issues |
| `HookName.COMPLETION_LAST_ATTEMPT` | On final retry | Alert on retry exhaustion |

Hooks are registered on the client and called automatically:

```python
client.on("completion:kwargs", lambda **kwargs: print(f"Request: {kwargs}"))
client.on("parse:error", lambda error: logger.error(f"Validation failed: {error}"))
```

### Caching Layer

Instructor supports caching validated responses to reduce API calls and costs. The cache key is a SHA-256 hash of:
- Response model schema
- Messages
- Mode
- Other request parameters

Schema changes automatically bust the cache, ensuring type safety.

### Backwards Compatibility

The codebase maintains backwards compatibility through lazy import modules:

- [instructor/patch.py:1-26]() redirects to `instructor.core.patch`
- [instructor/function_calls.py:1-9]() re-exports from `instructor.processing.function_calls`
- [instructor/process_response.py:1-26]() redirects to `instructor.processing.response`

These modules issue `DeprecationWarning` when imported, guiding users to the new module structure.

Sources: [instructor/patch.py:1-26](), [instructor/function_calls.py:1-9](), [instructor/process_response.py:1-26](), [docs/concepts/hooks.md:1-722]()

---

## Summary: The Core Workflow

The typical Instructor workflow follows this pattern:

1. **Define**: Create a Pydantic model with the desired output structure
2. **Patch**: Initialize an Instructor client from a provider client
3. **Request**: Call `create()` with `response_model` and messages
4. **Process**: Instructor converts the model to a provider-specific schema
5. **Validate**: The LLM response is parsed and validated against the model
6. **Retry**: On validation failure, retry with error details (up to `max_retries`)
7. **Return**: Return a fully validated Pydantic model instance

This workflow is consistent across all supported providers, with the Mode system abstracting provider-specific differences.

For detailed information on each component, see the child pages of this section:
- [Patching Mechanism](#3.1)
- [Response Models and Schemas](#3.2)
- [Validation and Retry Logic](#3.3)
- [Modes and Provider Compatibility](#3.4)

Sources: [instructor/__init__.py:1-148](), [instructor/core/client.py](), [instructor/processing/response.py](), [docs/blog/posts/version-1.md:1-281]()

---

