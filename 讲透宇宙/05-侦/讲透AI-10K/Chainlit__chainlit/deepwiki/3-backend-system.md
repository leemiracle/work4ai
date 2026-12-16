<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 3 Backend System · fetched 2026-11-19 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)

</details>



## Purpose and Scope

The Backend System encompasses all server-side Python components that power Chainlit applications. This includes the FastAPI/Socket.IO server infrastructure, configuration management, session handling, lifecycle callbacks, and HTTP/WebSocket communication layers. 

For information about specific HTTP endpoints and routing, see [FastAPI Server](#3.1). For configuration details, see [Configuration System](#3.2). For WebSocket event handling, see [WebSocket System](#3.3). For state persistence across connections, see [Session Management](#3.4). For event hooks and decorators, see [Callback System](#3.5). For command-line execution, see [CLI Interface](#3.6). For server-to-client messaging patterns, see [Emitter System](#3.7). For thread CRUD and file uploads, see [Thread and File Management](#3.8).

## Server Architecture

The Chainlit backend is built on FastAPI with Socket.IO for real-time bidirectional communication. The server combines traditional HTTP endpoints with WebSocket connections, allowing both stateless API calls and stateful chat sessions.

### Core Application Structure

Title: Application Initialization and Routing Architecture
```mermaid
graph TB
    subgraph "Application Initialization"
        lifespan["lifespan()"]
        app["FastAPI"]
        sio["socketio.AsyncServer"]
        asgi_app["socketio.ASGIApp"]
    end
    
    subgraph "Lifecycle Hooks"
        on_app_startup["config.code.on_app_startup"]
        on_app_shutdown["config.code.on_app_shutdown"]
        watch_task["watch_files_for_changes()"]
        discord_task["Discord Bot Task"]
        slack_task["Slack Socket Mode Task"]
    end
    
    subgraph "Middleware Stack"
        cors["CORSMiddleware"]
        gzip["GZipMiddleware"]
    end
    
    subgraph "Routing"
        router["APIRouter"]
        socket_mount["/ws/socket.io"]
    end
    
    lifespan --> on_app_startup
    lifespan --> watch_task
    lifespan --> discord_task
    lifespan --> slack_task
    lifespan --> on_app_shutdown
    
    app --> cors
    cors --> gzip
    app --> router
    app --> socket_mount
    
    socket_mount --> asgi_app
    asgi_app --> sio
```
Sources: [backend/chainlit/server.py:1-216]()

The server initialization follows this sequence:
1. **Application Instance**: Created at module level with a `lifespan` context manager [backend/chainlit/server.py:90-91]().
2. **Socket.IO Server**: Instantiated with `async_mode="asgi"` and configured with CORS settings [backend/chainlit/server.py:230]().
3. **ASGI Mounting**: Socket.IO ASGI app mounted at `{root_path}/ws/socket.io` [backend/chainlit/server.py:232-236]().
4. **Middleware**: CORS and custom GZip middleware [backend/chainlit/server.py:238-254]().

### Lifespan Management

The `lifespan` async context manager handles application startup and shutdown:
* **Startup Phase** [backend/chainlit/server.py:91-165](): Executes user-defined `on_app_startup` callbacks [backend/chainlit/server.py:93-94](), opens browser windows unless headless [backend/chainlit/server.py:108-111](), starts file watchers [backend/chainlit/server.py:116-149](), and initiates optional Discord/Slack socket tasks [backend/chainlit/server.py:153-164]().
* **Shutdown Phase** [backend/chainlit/server.py:168-195](): Executes `on_app_shutdown` [backend/chainlit/server.py:170-171](), cancels background tasks [backend/chainlit/server.py:173-184](), closes data layer connections [backend/chainlit/server.py:186-187](), cleans up temporary files [backend/chainlit/server.py:191-192](), and exits with `os._exit(0)` [backend/chainlit/server.py:195]().

For details, see [FastAPI Server](#3.1).

Sources: [backend/chainlit/server.py:90-196]()

## Configuration System

Configuration is managed through the `ChainlitConfig` class and loaded from `config.toml` files. The system supports hot-reloading and profile-specific overrides.

### Configuration Structure

| Component | Class | Description |
| :--- | :--- | :--- |
| **Project Settings** | `ProjectSettings` | User environment, session timeouts, cache settings, CORS origins [backend/chainlit/config.py:269-312]() |
| **UI Settings** | `UISettings` | Name, theme, layout, custom CSS/JS, meta tags [backend/chainlit/config.py:383-467]() |
| **Feature Flags** | `FeaturesSettings` | Audio, MCP, file upload, thread sharing [backend/chainlit/config.py:314-381]() |
| **Code Settings** | `CodeSettings` | Registered callbacks, action handlers, data layer [backend/chainlit/config.py:243-267]() |
| **Run Settings** | `RunSettings` | Host, port, SSL, headless mode, watch mode [backend/chainlit/config.py:229-241]() |

Sources: [backend/chainlit/config.py:229-467]()

### Configuration Loading Flow

Title: Configuration Initialization and Loading Pipeline
```mermaid
sequenceDiagram
    participant App as "Application"
    participant init_config as "init_config()"
    participant load_settings as "load_settings()"
    participant config_file as "config.toml"
    participant ChainlitConfig as "ChainlitConfig"
    
    App->>init_config: "init_config()"
    init_config->>config_file: "Check existence"
    alt File doesn't exist
        init_config->>config_file: "Write DEFAULT_CONFIG_STR"
    end
    
    App->>load_settings: "load_settings()"
    load_settings->>config_file: "Read with tomli.load()"
    load_settings->>ChainlitConfig: "Instantiate config object"
    ChainlitConfig-->>App: "Return config"
```
Sources: [backend/chainlit/config.py:588-644]()

For details, see [Configuration System](#3.2).

## WebSocket System

Chainlit uses Socket.IO for bidirectional communication. The server handles connection lifecycles and maps incoming events to user-defined callbacks.

### Event Flow Pattern

Title: WebSocket Event Dispatching
```mermaid
sequenceDiagram
    participant Client as "Frontend"
    participant SIO as "socketio.AsyncServer"
    participant Session as "WebsocketSession"
    participant Callback as "@cl.on_message"
    
    Client->>SIO: "ui_message"
    SIO->>Session: "Lookup session by socket ID"
    SIO->>Callback: "Invoke user handler"
    Callback->>SIO: "emit('new_message')"
    SIO->>Client: "new_message"
```
Sources: [backend/chainlit/server.py:15](), [backend/chainlit/callbacks.py:145-166]()

For details, see [WebSocket System](#3.3).

## Session Management

Chainlit maintains stateful sessions via `WebsocketSession` and `HTTPSession`. The `user_session` object provides a developer-facing dictionary interface to store data scoped to the active chat session.

For details, see [Session Management](#3.4).

Sources: [backend/chainlit/user_session.py:10-34]()

## Callback System

The callback system uses decorators to register user-defined handlers for events. All callbacks are wrapped using `wrap_user_function` to ensure consistent execution context and async compatibility.

### Key Callbacks
* `@cl.on_chat_start`: Triggered when a new chat session begins [backend/chainlit/callbacks.py:194-208]().
* `@cl.on_message`: Triggered when a user sends a message [backend/chainlit/callbacks.py:145-166]().
* `@cl.on_audio_chunk`: Handles incoming audio data chunks [backend/chainlit/callbacks.py:304-315]().
* `@cl.action_callback`: Handles custom UI action buttons [backend/chainlit/callbacks.py:389-401]().

For details, see [Callback System](#3.5).

Sources: [backend/chainlit/callbacks.py:21-40](), [backend/chainlit/callbacks.py:145-166]()

## CLI Interface

The `chainlit` command-line interface provides tools for running applications, managing configurations, and development workflows. It uses `click` to define commands and `uvicorn` to serve the application.

* `chainlit run`: Starts the FastAPI server [backend/chainlit/cli/__init__.py:120-218]().
* `chainlit hello`: Runs a demo application [backend/chainlit/cli/__init__.py:220-224]().
* `chainlit init`: Initializes a default `config.toml` [backend/chainlit/cli/__init__.py:227-230]().

For details, see [CLI Interface](#3.6).

Sources: [backend/chainlit/cli/__init__.py:120-230]()

## Emitter System

The `ChainlitEmitter` is responsible for sending events from the backend to the frontend. It supports both standard emits and `emit_call` patterns that await a response from the UI. It is initialized within the `ChainlitContext` [backend/chainlit/context.py:45-55]().

For details, see [Emitter System](#3.7).

Sources: [backend/chainlit/context.py:45-55]()

## Thread and File Management

Chainlit handles the lifecycle of chat threads and file uploads, including persistence to the configured data layer and cloud storage.

* **File Upload**: Validates MIME types and file sizes against limits specified in `config.toml` [backend/chainlit/config.py:126-140]().
* **Thread Sharing**: Manages access control for shared thread views via `on_shared_thread_view` [backend/chainlit/callbacks.py:277-290]().

For details, see [Thread and File Management](#3.8).

Sources: [backend/chainlit/config.py:126-140](), [backend/chainlit/callbacks.py:277-290]()

---

