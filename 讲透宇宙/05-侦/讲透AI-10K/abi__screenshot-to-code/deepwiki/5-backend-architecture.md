<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 5 Backend Architecture · fetched 2026-11-19 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/main.py](backend/main.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)

</details>



This page describes the FastAPI backend server architecture, including its application structure, dependency management, process model, and core design patterns. For detailed information about specific subsystems, see:
- [Code Generation Pipeline](#5.1) - The middleware-based WebSocket pipeline for code generation
- [LLM Provider Integration](#5.2) - Multi-provider model selection and streaming
- [Prompt Engineering](#5.3) - Prompt assembly and templating
- [API Endpoints](#5.4) - REST API endpoints for evaluations and configuration

---

## Overview

The backend is a Python FastAPI application that serves as the intermediary between the React frontend and multiple LLM providers (OpenAI, Anthropic, Google GenAI). It runs as an ASGI server on port 7001 and handles both WebSocket connections for real-time code generation streaming and REST API endpoints for configuration and evaluation management.

The architecture employs a pipeline pattern with composable middleware stages, enabling clean separation of concerns and extensibility. Each code generation request flows through a series of processing stages—from parameter validation to parallel LLM invocation to post-processing—with comprehensive error handling at each level.

**Sources:** [backend/main.py:1-27](), [backend/routes/generate_code.py:1-960]()

---

## Application Structure

### FastAPI Application Setup

```mermaid
graph TB
    subgraph "Application Bootstrap"
        DotEnv["load_dotenv()<br/>.env file loading"]
        FastAPIApp["FastAPI()<br/>Main application instance"]
        CORS["CORSMiddleware<br/>Cross-origin configuration"]
    end
    
    subgraph "Router Registration"
        GenerateCodeRouter["generate_code.router<br/>/generate-code WebSocket"]
        ScreenshotRouter["screenshot.router<br/>/screenshot endpoint"]
        HomeRouter["home.router<br/>/ root endpoint"]
        EvalsRouter["evals.router<br/>/evals/* endpoints"]
    end
    
    DotEnv --> FastAPIApp
    FastAPIApp --> CORS
    CORS --> GenerateCodeRouter
    CORS --> ScreenshotRouter
    CORS --> HomeRouter
    CORS --> EvalsRouter
```

**Application Initialization Flow**

The backend initialization follows a specific order defined in [backend/main.py:1-27]():

1. **Environment Loading** - `load_dotenv()` loads API keys and configuration from `backend/.env`
2. **Application Creation** - `FastAPI()` instantiates the application with OpenAPI documentation disabled
3. **CORS Configuration** - Middleware allows all origins, credentials, methods, and headers
4. **Router Registration** - Four routers are included for different endpoint groups

The application intentionally disables built-in API documentation (`openapi_url=None, docs_url=None, redoc_url=None`) as it's not needed for production use.

**Sources:** [backend/main.py:1-27]()

---

## Server Process Model

### ASGI Server Architecture

```mermaid
graph LR
    subgraph "Server Layer"
        Uvicorn["uvicorn<br/>ASGI Server<br/>Port 7001"]
    end
    
    subgraph "Application Layer"
        FastAPI["FastAPI<br/>Application"]
    end
    
    subgraph "Concurrent Handling"
        AsyncioEventLoop["asyncio Event Loop<br/>Async/await concurrency"]
        WebSocketTask["WebSocket Tasks<br/>Code generation streams"]
        HTTPTask["HTTP Tasks<br/>REST endpoint handlers"]
    end
    
    Uvicorn --> FastAPI
    FastAPI --> AsyncioEventLoop
    AsyncioEventLoop --> WebSocketTask
    AsyncioEventLoop --> HTTPTask
```

**Key Characteristics:**

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Server** | Uvicorn | ASGI server implementation for async Python applications |
| **Framework** | FastAPI | Modern async web framework with automatic validation |
| **Concurrency** | asyncio | Python's native async/await event loop for concurrent I/O |
| **Port** | 7001 | Default backend listening port |

The server uses Python's `asyncio` for concurrency, enabling efficient handling of multiple simultaneous WebSocket connections and HTTP requests without threading overhead. This is critical for streaming responses from multiple LLM providers in parallel.

**Sources:** [backend/pyproject.toml:11-12](), [backend/main.py:1-27]()

---

## Dependency Management

### Core Dependencies

The backend uses **Poetry** for deterministic dependency resolution and lockfile management. Key dependencies are organized by function:

**Web Framework Stack**

```mermaid
graph TB
    Application["Application Code"]
    
    subgraph "Web Layer"
        FastAPI["fastapi ^0.115.6<br/>Web framework"]
        Uvicorn["uvicorn ^0.25.0<br/>ASGI server"]
        WebSockets["websockets ^14.1<br/>WebSocket protocol"]
        Pydantic["pydantic ^2.10<br/>Data validation"]
    end
    
    subgraph "HTTP Clients"
        HTTPX["httpx ^0.28.1<br/>Async HTTP client"]
        AIOHTTP["aiohttp ^3.9.5<br/>Alternative async client"]
    end
    
    Application --> FastAPI
    FastAPI --> Pydantic
    FastAPI --> Uvicorn
    FastAPI --> WebSockets
    Application --> HTTPX
    Application --> AIOHTTP
```

**LLM Provider SDKs**

```mermaid
graph TB
    CodeGeneration["Code Generation Logic"]
    
    subgraph "LLM Provider SDKs"
        OpenAI["openai ^1.2.4<br/>GPT models"]
        Anthropic["anthropic ^0.51.0<br/>Claude models"]
        GoogleGenAI["google-genai ^1.16.1<br/>Gemini models"]
    end
    
    subgraph "Observability"
        Langfuse["langfuse ^3.0.2<br/>LLM observability"]
    end
    
    CodeGeneration --> OpenAI
    CodeGeneration --> Anthropic
    CodeGeneration --> GoogleGenAI
    CodeGeneration --> Langfuse
```

**Utility Libraries**

| Library | Version | Purpose |
|---------|---------|---------|
| `beautifulsoup4` | ^4.12.2 | HTML parsing and content extraction |
| `pillow` | ^10.3.0 | Image processing and manipulation |
| `moviepy` | ^1.0.3 | Video frame extraction for video mode |
| `python-dotenv` | ^1.0.0 | Environment variable loading |

**Sources:** [backend/pyproject.toml:9-27]()

---

## Core Architecture Patterns

### Pipeline Pattern

The backend employs a **middleware-based pipeline pattern** for code generation requests. This pattern provides:
- Separation of concerns across processing stages
- Composable middleware components
- Consistent error handling and logging
- Easy extension with new stages

```mermaid
graph LR
    Request["WebSocket<br/>Connection"] --> Pipeline["Pipeline"]
    
    subgraph "Middleware Chain Execution"
        Pipeline --> M1["WebSocketSetupMiddleware"]
        M1 --> M2["ParameterExtractionMiddleware"]
        M2 --> M3["StatusBroadcastMiddleware"]
        M3 --> M4["PromptCreationMiddleware"]
        M4 --> M5["CodeGenerationMiddleware"]
        M5 --> M6["PostProcessingMiddleware"]
    end
    
    M6 --> Response["WebSocket<br/>Close"]
```

**Pipeline Class Structure**

The `Pipeline` class ([backend/routes/generate_code.py:116-151]()) implements a composable middleware chain:

- **Middleware Registration** - `use(middleware)` adds middleware to the chain
- **Chain Building** - Middleware are wrapped in reverse order to create a nested execution chain
- **Context Passing** - `PipelineContext` carries state through all stages
- **Async Execution** - Each middleware can perform async operations

**Middleware Base Class**

All middleware inherit from `Middleware` ([backend/routes/generate_code.py:105-113]()):

```python
class Middleware(ABC):
    @abstractmethod
    async def process(
        self, context: PipelineContext, next_func: Callable[[], Awaitable[None]]
    ) -> None:
        pass
```

Each middleware receives the shared context and a `next_func` callable to continue the chain. This allows middleware to execute logic before and after downstream stages.

**Sources:** [backend/routes/generate_code.py:105-151]()

### Context Object Pattern

```mermaid
graph TB
    subgraph "PipelineContext Dataclass"
        WebSocket["websocket: WebSocket<br/>Connection instance"]
        WSComm["ws_comm: WebSocketCommunicator<br/>Communication helper"]
        Params["params: Dict[str, str]<br/>Raw request parameters"]
        ExtractedParams["extracted_params: ExtractedParams<br/>Validated parameters"]
        PromptMessages["prompt_messages: List[ChatCompletionMessageParam]<br/>LLM prompt"]
        ImageCache["image_cache: Dict[str, str]<br/>Base64 image cache"]
        VariantModels["variant_models: List[Llm]<br/>Selected models"]
        Completions["completions: List[str]<br/>Generated code"]
        VariantCompletions["variant_completions: Dict[int, str]<br/>Per-variant code"]
        Metadata["metadata: Dict[str, Any]<br/>Additional data"]
    end
    
    WebSocket -.-> WSComm
    Params -.-> ExtractedParams
    ExtractedParams -.-> PromptMessages
    ExtractedParams -.-> VariantModels
    VariantModels -.-> VariantCompletions
    VariantCompletions -.-> Completions
```

The `PipelineContext` ([backend/routes/generate_code.py:79-103]()) is a dataclass that carries state through the entire pipeline:

**Progressive Population:**
1. **WebSocketSetupMiddleware** - Initializes `websocket` and `ws_comm`
2. **ParameterExtractionMiddleware** - Populates `params` and `extracted_params`
3. **PromptCreationMiddleware** - Builds `prompt_messages` and `image_cache`
4. **CodeGenerationMiddleware** - Selects `variant_models`, generates `variant_completions`
5. **PostProcessingMiddleware** - Processes `completions` for logging

This pattern eliminates the need to pass numerous parameters between functions and provides a single source of truth for request state.

**Sources:** [backend/routes/generate_code.py:79-103]()

---

## Component Overview

### WebSocket Communication

```mermaid
graph TB
    subgraph "WebSocketCommunicator Class"
        Accept["accept()<br/>Accept connection"]
        SendMessage["send_message(type, value, variantIndex)<br/>Send typed messages"]
        ThrowError["throw_error(message)<br/>Send error and close"]
        ReceiveParams["receive_params()<br/>Receive parameters"]
        Close["close()<br/>Close connection"]
    end
    
    subgraph "Message Types"
        Chunk["chunk - Streaming code tokens"]
        Status["status - Generation status"]
        SetCode["setCode - Complete code"]
        Error["error - Global error"]
        VariantComplete["variantComplete - Variant done"]
        VariantError["variantError - Variant error"]
        VariantCount["variantCount - Number of variants"]
    end
    
    SendMessage --> Chunk
    SendMessage --> Status
    SendMessage --> SetCode
    SendMessage --> Error
    SendMessage --> VariantComplete
    SendMessage --> VariantError
    SendMessage --> VariantCount
    ThrowError --> Error
```

The `WebSocketCommunicator` class ([backend/routes/generate_code.py:154-206]()) encapsulates WebSocket protocol handling:

- **Consistent Interface** - Unified methods for sending different message types
- **Debug Logging** - Prints all messages to console for backend debugging
- **Error Handling** - Tracks connection state to prevent double-close errors
- **Type Safety** - Uses `MessageType` literal for valid message types

**Message Format:** All messages are JSON objects with `type`, `value`, and `variantIndex` fields, enabling the frontend to route messages to the correct variant UI component.

**Sources:** [backend/routes/generate_code.py:49-58, 154-206]()

### Model Management

```mermaid
graph TB
    subgraph "llm.py Model Registry"
        LlmEnum["Llm(Enum)<br/>Model identifier enum"]
        ModelProvider["MODEL_PROVIDER: dict[Llm, str]<br/>Model to provider mapping"]
        OpenAIModels["OPENAI_MODELS: set[Llm]<br/>OpenAI model set"]
        AnthropicModels["ANTHROPIC_MODELS: set[Llm]<br/>Anthropic model set"]
        GeminiModels["GEMINI_MODELS: set[Llm]<br/>Gemini model set"]
    end
    
    subgraph "Supported Models"
        GPT["GPT_4_1_2025_04_14<br/>GPT_4O_2024_11_20<br/>O1_2024_12_17"]
        Claude["CLAUDE_3_7_SONNET_2025_02_19<br/>CLAUDE_4_5_SONNET_2025_09_29<br/>CLAUDE_4_SONNET_2025_05_14"]
        Gemini["GEMINI_2_0_FLASH<br/>GEMINI_2_0_FLASH_EXP<br/>GEMINI_2_5_FLASH_PREVIEW_05_20"]
    end
    
    LlmEnum --> ModelProvider
    ModelProvider --> OpenAIModels
    ModelProvider --> AnthropicModels
    ModelProvider --> GeminiModels
    
    OpenAIModels --> GPT
    AnthropicModels --> Claude
    GeminiModels --> Gemini
```

The `Llm` enum ([backend/llm.py:6-29]()) serves as the single source of truth for supported models:

**Design Benefits:**
- **Type Safety** - Enum prevents typos and invalid model names
- **Provider Mapping** - `MODEL_PROVIDER` dictionary explicitly maps each model to its provider
- **Convenience Sets** - Pre-computed sets (`OPENAI_MODELS`, `ANTHROPIC_MODELS`, `GEMINI_MODELS`) enable fast membership checks
- **Version Tracking** - Full model version strings (e.g., `gpt-4.1-2025-04-14`) ensure reproducibility

**Sources:** [backend/llm.py:1-71]()

### Stage Classes

```mermaid
graph TB
    subgraph "Processing Stages"
        ParameterExtraction["ParameterExtractionStage<br/>Validates and extracts params"]
        ModelSelection["ModelSelectionStage<br/>Selects variant models"]
        PromptCreation["PromptCreationStage<br/>Assembles prompts"]
        MockResponse["MockResponseStage<br/>Debug mock responses"]
        VideoGeneration["VideoGenerationStage<br/>Video input handling"]
        ParallelGeneration["ParallelGenerationStage<br/>Parallel LLM invocation"]
        PostProcessing["PostProcessingStage<br/>Logging and cleanup"]
    end
    
    subgraph "Stage Responsibilities"
        Validation["Parameter validation<br/>API key resolution<br/>Type casting"]
        Selection["Model cycling<br/>API key checks<br/>Input mode handling"]
        Assembly["Prompt template selection<br/>History integration<br/>Image encoding"]
        Mocking["Test data generation<br/>Mock streaming"]
        VideoProc["Claude Opus invocation<br/>Video frame processing"]
        Parallel["Task creation<br/>Concurrent execution<br/>Image generation<br/>Error isolation"]
        Logging["HTML extraction<br/>Log writing<br/>Cleanup"]
    end
    
    ParameterExtraction --> Validation
    ModelSelection --> Selection
    PromptCreation --> Assembly
    MockResponse --> Mocking
    VideoGeneration --> VideoProc
    ParallelGeneration --> Parallel
    PostProcessing --> Logging
```

Each stage class encapsulates a specific responsibility in the code generation process:

| Stage Class | Key Methods | Purpose |
|-------------|-------------|---------|
| `ParameterExtractionStage` | `extract_and_validate()` | Validates request parameters, resolves API keys from env/settings |
| `ModelSelectionStage` | `select_models()` | Cycles through available models based on API keys and input mode |
| `PromptCreationStage` | `create_prompt()` | Assembles LLM prompts from stack templates and history |
| `ParallelGenerationStage` | `process_variants()` | Creates and executes parallel async tasks for each variant |
| `PostProcessingStage` | `process_completions()` | Extracts HTML content and writes logs |

**Isolation Benefits:** Stage classes are instantiated with only the dependencies they need (e.g., `throw_error` callback), preventing tight coupling and making testing easier.

**Sources:** [backend/routes/generate_code.py:222-535]()

---

## Configuration Management

### Environment Variables

The backend reads configuration from environment variables, with fallback support for client-supplied values:

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>Backend environment"]
        EnvVars["Environment Variables<br/>System/container config"]
        ClientSettings["Client Settings<br/>Settings dialog values"]
    end
    
    subgraph "Configuration Loading"
        LoadDotEnv["load_dotenv()<br/>Loads .env file"]
        ConfigModule["config.py<br/>Imports from os.environ"]
        ParamExtraction["ParameterExtractionStage<br/>_get_from_settings_dialog_or_env()"]
    end
    
    EnvFile --> LoadDotEnv
    EnvVars --> ConfigModule
    LoadDotEnv --> ConfigModule
    ClientSettings --> ParamExtraction
    ConfigModule --> ParamExtraction
```

**Priority Order:**
1. **Client Settings** - Values from frontend settings dialog (highest priority)
2. **Environment Variables** - System/container environment
3. **`.env` File** - Local development file

**Key Configuration Values:**

| Variable | Type | Purpose |
|----------|------|---------|
| `OPENAI_API_KEY` | Optional[str] | OpenAI API authentication |
| `ANTHROPIC_API_KEY` | Optional[str] | Anthropic API authentication |
| `GEMINI_API_KEY` | Optional[str] | Google GenAI authentication |
| `OPENAI_BASE_URL` | Optional[str] | Custom OpenAI endpoint (disabled in prod) |
| `REPLICATE_API_KEY` | Optional[str] | Replicate image generation |
| `NUM_VARIANTS` | int | Number of parallel code variants to generate |
| `IS_PROD` | bool | Production environment flag |
| `SHOULD_MOCK_AI_RESPONSE` | bool | Enable mock responses for testing |

The `_get_from_settings_dialog_or_env()` method ([backend/routes/generate_code.py:297-310]()) implements the priority resolution, preferring client-supplied values over environment variables.

**Sources:** [backend/routes/generate_code.py:9-17, 297-310](), [backend/main.py:1-4]()

---

## Error Handling Strategy

### Per-Variant Error Isolation

```mermaid
graph TB
    subgraph "Parallel Variant Processing"
        V1["Variant 1<br/>Task"]
        V2["Variant 2<br/>Task"]
        V3["Variant 3<br/>Task"]
    end
    
    subgraph "Error Scenarios"
        V1Success["Success<br/>Code generated"]
        V2Error["OpenAI Auth Error<br/>variantError sent"]
        V3Success["Success<br/>Code generated"]
    end
    
    subgraph "Result Aggregation"
        PartialSuccess["2/3 variants complete<br/>variantCompletions: {0: code1, 2: code3}"]
        NoTotalFailure["Not treated as total failure"]
    end
    
    V1 --> V1Success
    V2 --> V2Error
    V3 --> V3Success
    
    V1Success --> PartialSuccess
    V2Error --> PartialSuccess
    V3Success --> PartialSuccess
    PartialSuccess --> NoTotalFailure
```

The backend implements **independent error handling per variant**:

**Error Types:**
- **`variantError`** - Sent for individual variant failures (e.g., API authentication error)
- **`error`** - Sent only for catastrophic failures affecting all variants

**Key Implementation Details:**

1. **Parallel Task Execution** - `asyncio.gather(*variant_processors, return_exceptions=True)` prevents one task's exception from cancelling others ([backend/routes/generate_code.py:582]())

2. **VariantErrorAlreadySent Exception** - Special exception class that signals an error message was already sent to prevent duplicate error messages ([backend/routes/generate_code.py:71-76, 670, 774]())

3. **Partial Success Handling** - If at least one variant succeeds, the request is considered successful. Empty string is stored for failed variants ([backend/routes/generate_code.py:916-921]())

**OpenAI-Specific Error Handling:**

The code distinguishes between different OpenAI error types:
- `openai.AuthenticationError` - Invalid API key
- `openai.NotFoundError` - Model not available
- `openai.RateLimitError` - Quota exceeded

Each produces a user-friendly error message with guidance for resolution ([backend/routes/generate_code.py:658-697]()).

**Sources:** [backend/routes/generate_code.py:71-76, 537-776]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Container/Host"
        DotEnv[".env file<br/>API keys and config"]
        PythonRuntime["Python 3.11+<br/>Runtime environment"]
        BackendCode["Backend Code<br/>FastAPI application"]
    end
    
    subgraph "Process"
        UvicornServer["Uvicorn Server<br/>Port 7001"]
        AsyncWorkers["Asyncio Event Loop<br/>Concurrent request handling"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API<br/>GPT models"]
        AnthropicAPI["Anthropic API<br/>Claude models"]
        GeminiAPI["Google GenAI API<br/>Gemini models"]
    end
    
    DotEnv --> BackendCode
    PythonRuntime --> UvicornServer
    BackendCode --> UvicornServer
    UvicornServer --> AsyncWorkers
    
    AsyncWorkers --> OpenAIAPI
    AsyncWorkers --> AnthropicAPI
    AsyncWorkers --> GeminiAPI
```

**Deployment Characteristics:**

| Aspect | Details |
|--------|---------|
| **Runtime** | Python 3.11 or higher required |
| **Dependency Manager** | Poetry creates virtual environment with locked dependencies |
| **Process Model** | Single Uvicorn process with asyncio concurrency |
| **Port** | 7001 (configurable) |
| **Concurrency** | Async/await enables high concurrent connection count |
| **Stateless** | No session state; all state in WebSocket context |
| **External Dependencies** | LLM provider APIs (OpenAI, Anthropic, Google) |

**Production Considerations:**
- Environment variables must be configured before server start
- API keys can be provided via environment or client settings dialog
- OpenAI Base URL customization is disabled in production (`IS_PROD=true`)
- CORS is configured to allow all origins for development flexibility

**Sources:** [backend/main.py:1-27](), [backend/pyproject.toml:9-27](), [backend/routes/generate_code.py:257-264]()

---

