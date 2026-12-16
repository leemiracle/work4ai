<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 5 HTTP API Server · fetched 2026-11-19 -->

# HTTP API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/template/OpenaiTemplate.py](g4f/Provider/template/OpenaiTemplate.py)
- [g4f/api/__init__.py](g4f/api/__init__.py)
- [g4f/gui/server/api.py](g4f/gui/server/api.py)
- [g4f/gui/server/backend_api.py](g4f/gui/server/backend_api.py)
- [g4f/providers/base_provider.py](g4f/providers/base_provider.py)

</details>



The HTTP API Server provides programmatic access to g4f through a FastAPI-based REST API that implements OpenAI-compatible endpoints. The server is defined in [g4f/api/__init__.py:1-106]() and can be started via the CLI or embedded in other applications. It includes a built-in request logger [g4f/api/__init__.py:141-158]() for debugging API interactions and a visual log viewer [g4f/api/__init__.py:177-212]().

The API server operates independently from the Web GUI, though both can be served together when `AppConfig.gui` is enabled. For client library usage, see [Client Libraries](#4).

## Application Architecture

The FastAPI application is created through the `run_api()` or `create_app()` factory functions [g4f/api/__init__.py:1260-1306](), which initialize middleware, register routes, and optionally mount the Flask-based GUI using `WSGIMiddleware` [g4f/api/__init__.py:1298-1299]().

### Application Initialization Flow

```mermaid
graph TD
    subgraph "Entry Point Space"
        RunApi["run_api()"]
    end
    
    subgraph "Code Entity Space"
        CreateApp["create_app()"]
        Lifespan["@asynccontextmanager lifespan()"]
        FastAPIInit["app = FastAPI(lifespan=lifespan)"]
        CORSAdd["app.add_middleware(CORSMiddleware)"]
        ApiInit["api = Api(app)"]
        RegisterRoutes["api.register_routes()"]
        RegisterAuth["api.register_authorization()"]
        RegisterValidation["api.register_validation_exception_handler()"]
        GuiCheck{"AppConfig.gui?"}
        GUIMount["app.mount('/', WSGIMiddleware(get_gui_app()))"]
        StartupRead["read_cookie_files()"]
        StartupEnv["AppConfig.load_from_env()"]
        ShutdownBrowser["Stop nodriver instances"]
    end
    
    RunApi --> CreateApp
    CreateApp --> Lifespan
    Lifespan --> StartupRead
    Lifespan --> StartupEnv
    
    CreateApp --> FastAPIInit
    FastAPIInit --> CORSAdd
    CORSAdd --> ApiInit
    
    ApiInit --> RegisterRoutes
    ApiInit --> RegisterAuth
    ApiInit --> RegisterValidation
    
    RegisterValidation --> GuiCheck
    GuiCheck -->|Yes| GUIMount
    
    Lifespan -.->|shutdown| ShutdownBrowser
```

**Sources:** [g4f/api/__init__.py:1231-1258](), [g4f/api/__init__.py:1260-1306]()

### Api Class Architecture

The `Api` class [g4f/api/__init__.py:278-300]() is initialized with a FastAPI app instance and manages route registration, authentication, and conversation state.

| Component | Type | Purpose |
|-----------|------|---------|
| `app` | `FastAPI` | FastAPI application instance |
| `client` | `AsyncClient` | g4f client for API calls [g4f/api/__init__.py:281]() |
| `get_g4f_api_key` | `APIKeyHeader` | API key header extraction [g4f/api/__init__.py:282]() |
| `conversations` | `dict[str, dict[str, BaseConversation]]` | Conversation state storage [g4f/api/__init__.py:283]() |
| `security` | `HTTPBearer` | Bearer token authentication [g4f/api/__init__.py:285]() |
| `basic_security` | `HTTPBasic` | Basic authentication [g4f/api/__init__.py:286]() |

**Sources:** [g4f/api/__init__.py:278-300]()

## Child Pages Reference

This section provides a high-level overview of the API server's sub-modules. For deep technical details, refer to the following child pages:

### [FastAPI Application](#5.1)
Covers the implementation details of the `FastAPI` server, including OpenAI compatibility layers, the `lifespan` event handler [g4f/api/__init__.py:1231-1258](), and the `Api` class logic. For details, see [FastAPI Application](#5.1).

### [API Endpoints](#5.2)
A complete reference of all REST endpoints registered in `register_routes()`. This includes:
- **Models:** `/v1/models` [g4f/api/__init__.py:427]()
- **Chat:** `/v1/chat/completions` [g4f/api/__init__.py:540]()
- **Images:** `/v1/images/generations` [g4f/api/__init__.py:650]()
- **Audio:** `/v1/audio/transcriptions` [g4f/api/__init__.py:736]() and `/v1/audio/speech` [g4f/api/__init__.py:783]()
- **Files:** `/v1/files` [g4f/api/__init__.py:833]()
For details, see [API Endpoints](#5.2).

### [Backend API (Flask)](#5.3)
Details the `Backend_Api` class [g4f/gui/server/backend_api.py:108-120]() which serves the Web GUI. It handles specialized streaming for the web interface, manages provider-specific conversation endpoints like `/backend-api/v2/conversation` [g4f/gui/server/backend_api.py:276-318](), and integrates with `MarkItDown` for document processing [g4f/gui/server/backend_api.py:31-35](). For details, see [Backend API (Flask)](#5.3).

### [Authentication & Security](#5.4)
Explains the security mechanisms including `G4F_API_KEY` validation [g4f/api/__init__.py:288-300](), request signing, and the `has_crypto` session key management used for encrypting sensitive data in the GUI [g4f/gui/server/backend_api.py:131-182](). For details, see [Authentication & Security](#5.4).

### [Domain Routing & CDP Relay](#5.5)
Covers the domain router, local gateway proxy, and browser extension CDP relay exposed by the API server. For details, see [Domain Routing & CDP Relay](#5.5).

## Configuration

The `AppConfig` class stores global configuration for the API server, often loaded from environment variables during the lifespan startup [g4f/api/__init__.py:1237]().

| Configuration Option | Default | Environment Variable | Purpose |
|---------------------|---------|---------------------|---------|
| `g4f_api_key` | `None` | `G4F_API_KEY` | API key for authentication [g4f/api/__init__.py:292]() |
| `gui` | `False` | - | Mount GUI app at root path [g4f/api/__init__.py:1295]() |
| `demo` | `False` | - | Enable demo mode with specific auth constraints [g4f/api/__init__.py:247]() |
| `timeout` | 600 | `G4F_TIMEOUT` | Request timeout in seconds [g4f/config.py:85]() |

**Sources:** [g4f/api/__init__.py:1231-1238](), [g4f/api/__init__.py:1295-1300](), [g4f/config.py:85]()

## Request Processing Pipeline

The API server translates incoming HTTP requests into calls for the `AsyncClient` [g4f/api/__init__.py:281]().

```mermaid
graph LR
    subgraph "Request Entry"
        Request["HTTP Request<br/>(v1/chat/completions)"]
    end
    
    subgraph "FastAPI Code Entity Space"
        Config["ChatCompletionsConfig<br/>(Pydantic Stub)"]
        Auth["Api.authorization()"]
    end
    
    subgraph "Client Code Entity Space"
        AClient["AsyncClient.chat.completions.create()"]
        IterRes["iter_response() / async_iter_response()"]
    end
    
    subgraph "Provider Layer"
        AnyP["AnyProvider"]
        BaseP["BaseProvider.create_async_generator()"]
    end
    
    Request --> Auth
    Auth --> Config
    Config --> AClient
    AClient --> AnyP
    AnyP --> BaseP
    BaseP --> IterRes
    IterRes --> Request
```

**Sources:** [g4f/api/__init__.py:540-642](), [g4f/api/__init__.py:281](), [g4f/api/stubs.py:59-71]()

## API Data Structures

The server uses Pydantic models (stubs) to validate incoming requests and structure outgoing responses, ensuring compatibility with OpenAI-style integrations.

| Model Name | Source | Purpose |
|------------|--------|---------|
| `ChatCompletionsConfig` | [g4f/api/stubs.py:59-71]() | Validates chat request body (messages, model, stream, tools). |
| `ImageGenerationConfig` | [g4f/api/stubs.py:114-131]() | Validates image generation requests (prompt, size, quality). |
| `AudioSpeechConfig` | [g4f/api/stubs.py:195-204]() | Configuration for Text-to-Speech (TTS) requests. |
| `ErrorResponseModel` | [g4f/api/stubs.py:175-179]() | Standardized error format for API failures. |
| `FileResponseModel` | [g4f/api/stubs.py:181-186]() | Metadata structure for uploaded files. |

**Sources:** [g4f/api/stubs.py:1-204]()

---

