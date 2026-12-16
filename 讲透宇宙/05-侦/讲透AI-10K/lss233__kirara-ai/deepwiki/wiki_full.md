# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [pyproject.toml](pyproject.toml)

</details>



Kirara AI is a multi-platform chatbot framework that integrates large language models (LLMs) with instant messaging platforms through a flexible workflow-based automation system [README.md:1-266](). The system provides a unified interface for deploying AI-powered conversational agents across platforms like Telegram, QQ, Discord, and WeChat, while supporting multiple LLM providers including OpenAI, Claude, Gemini, and local models [README.md:1-266](). 

This document provides a high-level summary of the system purpose, capabilities, and architecture. For installation, configuration, and setup, see [Getting Started](#1.1). For system design details, see [Architecture](#1.2). For bootstrap sequences and container initialization using `DependencyContainer` and `ScopedContainer`, see [Application Bootstrap and Dependency Injection](#1.3).

Sources: [README.md:1-266](), [kirara_ai/ioc/container.py:6-141]()

## System Purpose

Kirara AI serves as a comprehensive chatbot framework that abstracts the complexity of integrating multiple chat platforms with various AI models [README.md:1-266](). The system enables users to:

- Deploy conversational AI agents across multiple messaging platforms simultaneously [README.md:82]()
- Configure custom workflows for automated message processing and response generation [README.md:92]()
- Manage AI model providers through a unified adapter architecture [README.md:84]()
- Handle multimedia content including images, audio, and documents via `MediaManager` [README.md:78-89]()
- Maintain conversational context and memory across sessions [README.md:90]()
- Administer the entire system through a web management interface [README.md:93]()

Sources: [README.md:77-95](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()

## High-Level Architecture & Code Mapping

The system relies on an Inversion of Control (IoC) container (`DependencyContainer` and `ScopedContainer`) defined in `kirara_ai/ioc/container.py` to manage global and scoped services [kirara_ai/ioc/container.py:6-141](). The following diagram maps high-level system functions to their respective code entities.

Diagram: System Architecture Component Mapping
```mermaid
graph TB
    subgraph "External Interfaces"
        TG["TelegramBot"]
        QQ["QQBot"] 
        HTTP["HttpLegacyServer"]
        WEB["WebUI"]
    end
    
    subgraph "IoC and Bootstrap"
        DC["DependencyContainer"]
        SC["ScopedContainer"]
    end
    
    subgraph "Core Engines"
        WD["WorkflowDispatcher"]
        WE["WorkflowExecutor"]
        MM["MediaManager"]
        MEM["MemoryManager"]
    end
    
    subgraph "Backend Adapters"
        LLMA["LLMBackendAdapter"]
        CA["ClaudeAdapter"]
        OA["OpenAIAdapter"]
    end
    
    TG --> WD
    QQ --> WD
    HTTP --> WD
    WEB --> DC
    
    DC --> SC
    SC --> WD
    SC --> WE
    SC --> MM
    SC --> MEM
    
    WE --> LLMA
    LLMA --> CA
    LLMA --> OA
```
Sources: [kirara_ai/ioc/container.py:6-141](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()

## Message Processing Flow

When an incoming message arrives from an instant messaging platform, it is routed through platform-specific adapters, matched against dispatch rules, and executed via the workflow engine [README.md:1-266]().

Diagram: Message Processing Execution Flow
```mermaid
sequenceDiagram
    participant User as "ChatUser"
    participant IM as "IMAdapter"
    participant Dispatcher as "WorkflowDispatcher"
    participant Executor as "WorkflowExecutor"
    participant LLM as "LLMBackendAdapter"
    participant Memory as "MemoryManager"
    
    User->>IM: "SendMessage"
    IM->>Dispatcher: "IMMessage"
    Dispatcher->>Executor: "ExecuteWorkflow"
    Executor->>Memory: "QueryChatHistory"
    Memory-->>Executor: "ContextData"
    Executor->>LLM: "LLMChatRequest"
    LLM-->>Executor: "LLMChatResponse"
    Executor-->>Dispatcher: "WorkflowResults"
    Dispatcher-->>IM: "ResponseIMMessage"
    IM-->>User: "FormattedReply"
```
Sources: [README.md:1-266](), [kirara_ai/llm/format/request.py:11-37]()

## Key Capabilities

### Multi-Platform Support

The system supports major messaging platforms through dedicated adapter implementations [README.md:96-108]():

| Platform | Group Chat | Private Chat | Media Support | Voice Reply |
|----------|------------|--------------|---------------|-------------|
| Telegram | Supported | Supported | Supported | Supported |
| QQ Bot | Supported | Supported | Supported | Unsupported |
| Discord | Refactoring | Refactoring | Refactoring | Refactoring |
| WeChat Enterprise | Supported | Supported | Supported | Supported |
| WeChat Public | Supported | Supported | Supported | Supported |

Sources: [README.md:100-108]()

### LLM Provider Support

The system integrates with multiple AI model providers through the `LLMBackendAdapter` protocol [README.md:84](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]():
- **OpenAI GPT Models** [README.md:84]()
- **Anthropic Claude** [README.md:84](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()
- **Google Gemini** [README.md:84]()
- **Local Models (Ollama)** [README.md:84]()
- **Chinese Providers** (DeepSeek, Qwen, Minimax, Kimi, Doubao) [README.md:84]()

Sources: [README.md:84](), [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-154]()

### Workflow Automation

Workflows are managed via declarative configurations and executed by the workflow engine, supporting conditional routing, variable stores, and block-based processing [README.md:77-95]().

Sources: [README.md:77-95]()

## Core Subsystems Overview

For deep technical dives into specific areas, consult the child pages:
- **[Getting Started](#1.1)** — Installation, data directory layouts, and first run.
- **[Architecture](#1.2)** — High-level system design and subsystem boundaries.
- **[Application Bootstrap and Dependency Injection](#1.3)** — Startup sequence, configuration loading, and IoC containers (`DependencyContainer`, `ScopedContainer`).

Sources: [README.md:1-266](), [kirara_ai/ioc/container.py:6-141]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml.example](config.yaml.example)
- [data/.gitkeep](data/.gitkeep)
- [data/dispatch_rules/rules.yaml](data/dispatch_rules/rules.yaml)
- [data/workflows/chat/dsr_thinking.yaml](data/workflows/chat/dsr_thinking.yaml)
- [data/workflows/chat/normal_multimodal.yaml](data/workflows/chat/normal_multimodal.yaml)
- [data/workflows/chat/talk_break.yaml](data/workflows/chat/talk_break.yaml)
- [kirara_ai/__init__.py](kirara_ai/__init__.py)
- [kirara_ai/__main__.py](kirara_ai/__main__.py)
- [kirara_ai/internal.py](kirara_ai/internal.py)
- [kirara_ai/plugin_manager/plugin_loader.py](kirara_ai/plugin_manager/plugin_loader.py)
- [kirara_ai/web/api/plugin/routes.py](kirara_ai/web/api/plugin/routes.py)
- [kirara_ai/workflow/implementations/factories/default_factory.py](kirara_ai/workflow/implementations/factories/default_factory.py)

</details>



## Purpose and Scope
This page covers the setup, configuration layout, and initialization workflow for `kirara-ai`. It details the directory structure, configuration parameters (`config.yaml.example`), runtime startup sequence via `python -m kirara_ai`, and WebUI access points.

Sources: `config.yaml.example:1-61`, `kirara_ai/__main__.py:1-37`

---

## Installation and Startup Sequence

The `kirara-ai` application is packaged as an installable Python module and executed via the `-m` flag. The entry point script `kirara_ai/__main__.py` handles command-line argument parsing, dependency container bootstrapping, application execution, and automatic restarts when triggered by internal flags.

### CLI Arguments and Process Lifecycle
When running `python -m kirara_ai`, the CLI parser accepts host override (`-H`, `--host`) and port override (`-p`, `--port`) options [kirara_ai/__main__.py:11-15](). These parameters are registered directly into the dependency injection container as `"cli_args"` [kirara_ai/__main__.py:18-19]().

```mermaid
graph TD
    A["User Command: python -m kirara_ai"] --> B["Parser: kirara_ai/__main__.py:main()"]
    B --> C["Bootstrap: kirara_ai/entry.py:init_application()"]
    C --> D["Container: kirara_ai/ioc/container.py:DependencyContainer"]
    D --> E["Execution: kirara_ai/entry.py:run_application()"]
    E --> F{"Restart Flag Set?"}
    F -->|Yes| G["Subprocess Spawn: kirara_ai/internal.py:set_restart_flag()"]
    F -->|No| H["Process Exit"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.1.1: Application Bootstrap and Execution Flow bridging CLI invocation to core entry functions.*

Sources: `kirara_ai/__main__.py:10-37`, `kirara_ai/internal.py:1-17`

---

## Configuration and Data Directory Layout

The application relies on a YAML configuration file (typically `config.yaml`) and a data storage directory (`data/`) for workflows, dispatch rules, memory files, and media assets.

### Configuration (`config.yaml.example`)
The configuration file is divided into distinct operational blocks:
* **`ims`**: Instant messaging platform connections (e.g., Telegram, QQ, WeChat) with individual adapters and configuration tokens [config.yaml.example:3-10]().
* **`plugins`**: Lists of enabled plugin package names [config.yaml.example:11-14]().
* **`web`**: FastAPI/Quart web server binding address, port, and security secrets [config.yaml.example:15-20]().
* **`llms`**: API backends, adapters, endpoint URLs, and supported model lists for providers like OpenAI and DeepSeek [config.yaml.example:21-45]().
* **`memory`**: Persistence settings supporting file-based or Redis backends, storage directories, entry limits, and default scopes [config.yaml.example:50-61]().

### Data Directory Structure
The data directory structure governs workflow definitions, routing rules, and contextual persistence:
```
data/
├── workflows/         # YAML-serialized workflow graphs (e.g., chat/dsr_thinking.yaml)
├── dispatch_rules/    # Rule definitions routing IM events (e.g., rules.yaml)
├── memory/            # Persistent conversation memory logs
└── media/             # Managed media assets and carriers
```

```mermaid
graph TD
    SubConfig["config.yaml.example"] -->|Loaded By| ConfigLoader["kirara_ai/config/config_loader.py:ConfigLoader"]
    ConfigLoader --> GlobalConfig["kirara_ai/config/global_config.py:GlobalConfig"]
    
    SubData["data/ directory"] --> Workflows["data/workflows/"]
    SubData --> Rules["data/dispatch_rules/rules.yaml"]
    SubData --> Memory["data/memory/"]
    
    Workflows --> WorkflowBuilder["kirara_ai/workflow/core/workflow/builder.py:WorkflowBuilder"]
    Rules --> DispatchRegistry["Dispatch Rule Registry"]
    Memory --> MemoryPersistence["Memory Persistence Backend"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.1.2: Configuration and Data Layout mapping files to internal loader entities.*

Sources: `config.yaml.example:1-61`, `data/dispatch_rules/rules.yaml:1-111`

---

## First Run and WebUI Access

Upon launching the application for the first time via `python -m kirara_ai`, the web server starts according to the host and port specified in `config.yaml` (defaulting to `127.0.0.1:8080`) [config.yaml.example:16-18]().

### Accessing the Web Management Interface
1. Open a web browser and navigate to `http://127.0.0.1:8080` (or the custom host/port configured).
2. Use the WebUI to manage workflows, inspect diagnostics via the Python LSP integration, install plugins via the plugin marketplace API (`kirara_ai/web/api/plugin/routes.py`), and monitor LLM execution traces.

Sources: `config.yaml.example:15-20`, `kirara_ai/web/api/plugin/routes.py:36-47`

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kirara_ai/entry.py](kirara_ai/entry.py)
- [kirara_ai/web/api/system/routes.py](kirara_ai/web/api/system/routes.py)
- [kirara_ai/web/app.py](kirara_ai/web/app.py)
- [kirara_ai/web/utils.py](kirara_ai/web/utils.py)

</details>



This document provides a comprehensive technical overview of the Kirara AI architecture, detailing the system's structural organization, component interactions, dependency injection, and core subsystems. It explains how chat platforms (`IMManager`), language models (`LLMManager`), the workflow automation engine (`WorkflowDispatcher`, `WorkflowRegistry`), and the web management interface (`WebServer`, `QUART` / `FastAPI`) fit together.

For installation and configuration details, see [Overview](#1).

## High-Level System Architecture

Kirara AI implements a layered, modular architecture with clear separation between external interfaces, core processing layers, and backend services. The `DependencyContainer` acts as the central coordination point (`[kirara_ai/ioc/container.py]()`), managing component lifecycles and dependencies across all layers.

### Overall System Architecture

```mermaid
graph TB
    subgraph "External Interfaces"
        TG["Telegram"]
        QQ["QQ Bot"]
        WC["WeChat/WeChat Enterprise"]
        DC["Discord"]
        HTTP["HTTP API v1/v2"]
        WEB["WebUI Dashboard"]
    end
    
    subgraph "Core Kirara AI System"
        subgraph "IM Layer"
            IMA["IM Adapters"]
            IMM["IMManager"]
        end
        
        subgraph "Orchestration Layer" 
            WD["WorkflowDispatcher"]
            WE["WorkflowEngine"]
            WR["WorkflowRegistry"]
        end
        
        subgraph "AI/LLM Layer"
            LLMM["LLMManager"]
            LLMA["LLM Adapters"]
        end
        
        subgraph "Core Services"
            MM["MediaManager"]
            MEM["MemoryManager"]
            PM["PluginLoader"]
            DC_SYS["DependencyContainer"]
        end
        
        subgraph "Web Management"
            WS["WebServer"]
            API["REST APIs"]
        end
    end
    
    subgraph "LLM Providers"
        OPENAI["OpenAI/GPT"]
        CLAUDE["Anthropic Claude"]
        GEMINI["Google Gemini"]
        LOCAL["Ollama/Local Models"]
    end
    
    subgraph "Storage & Config"
        YAML["YAML Configurations"]
        MEDIA["Media Files"]
        MEM_STORE["Memory Store"]
        DB["DatabaseManager"]
    end
    
    TG <--> IMA
    QQ <--> IMA
    WC <--> IMA
    DC <--> IMA
    HTTP <--> WS
    WEB <--> WS
    
    IMA --> IMM
    IMM --> WD
    WD --> WE
    WE --> WR
    WD --> LLMM
    LLMM --> LLMA
    
    LLMA <--> OPENAI
    LLMA <--> CLAUDE
    LLMA <--> GEMINI
    LLMA <--> LOCAL
    
    WE --> MM
    WE --> MEM
    DC_SYS --> IMM
    DC_SYS --> LLMM
    DC_SYS --> MM
    DC_SYS --> MEM
    DC_SYS --> PM
    
    WS --> API
    API --> IMM
    API --> LLMM
    API --> PM
    API --> WR
    
    MM --> MEDIA
    MEM --> MEM_STORE
    WR --> YAML
    PM --> YAML
    MEM --> DB
```

Sources:
- [kirara_ai/entry.py:115-227]()
- [kirara_ai/web/app.py:69-192]()
- [README.md:96-108]()

## Initialization and Startup Flow

The application bootstrap sequence is managed by `init_application()` and related startup hooks in `[kirara_ai/entry.py]()` and `[kirara_ai/__main__.py]()`.

### Application Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "__main__.py"
    participant Entry as "init_application()"
    participant Container as "DependencyContainer"
    participant Subsystems as "Core Subsystems"
    participant PluginLoader as "PluginLoader"
    participant Runners as "run_application()"
    
    Main->>Entry: init_application()
    Entry->>Entry: ConfigLoader.load_config()
    Entry->>Container: init_container()
    Entry->>Container: register(GlobalConfig, EventBus, etc.)
    
    Entry->>Subsystems: DatabaseManager.initialize()
    Entry->>Container: register(MediaManager, WorkflowRegistry, etc.)
    Entry->>Subsystems: init_memory_system()
    Entry->>Subsystems: init_tracing_system()
    
    Entry->>Container: register_system_blocks()
    Entry->>PluginLoader: discover_internal_plugins()
    Entry->>PluginLoader: discover_external_plugins()
    Entry->>PluginLoader: load_plugins()
    
    Entry->>Subsystems: workflow_registry.load_workflows()
    Entry->>Subsystems: dispatch_registry.load_rules()
    Entry->>Subsystems: llm_manager.load_config()
    Entry->>Subsystems: mcp_manager.load_servers()
    
    Main->>Runners: run_application(container)
    Runners->>Runners: web_server.start()
    Runners->>Runners: plugin_loader.start_plugins()
    Runners->>Runners: im_manager.start_adapters()
    Runners->>Runners: mcp_manager.connect_all_servers()
    
    Runners->>Runners: shutdown_event.wait()
    
    Note over Runners: Graceful shutdown
    Runners->>Runners: Stop all services
```

Sources:
- [kirara_ai/entry.py:115-305]()

## Message Processing Flow

Incoming IM messages enter through `IMManager` adapters, which normalize them and route them to `WorkflowDispatcher`. The dispatcher evaluates rule sets against `DispatchRuleRegistry` and triggers workflow execution via `WorkflowRegistry`.

### Core Message Processing Flow

```mermaid
sequenceDiagram
    participant User as "Chat User"
    participant IM as "IM Adapter"
    participant Dispatcher as "WorkflowDispatcher"
    participant Engine as "WorkflowEngine"
    participant LLM as "LLMManager"
    participant Provider as "LLM Provider"
    participant Media as "MediaManager"
    participant Memory as "MemoryManager"
    
    User->>IM: "Send Message"
    IM->>IM: "convert_to_message()"
    IM->>Dispatcher: "IMMessage"
    
    Dispatcher->>Dispatcher: "Match Dispatch Rules"
    Dispatcher->>Engine: "Execute Workflow"
    
    Engine->>Memory: "Query Chat History"
    Memory-->>Engine: "Previous Messages"
    
    Engine->>Media: "Process Media Content"
    Media-->>Engine: "Media References"
    
    Engine->>LLM: "LLMChatRequest"
    LLM->>Provider: "API Call"
    Provider-->>LLM: "Response"
    LLM-->>Engine: "LLMChatResponse"
    
    Engine->>Memory: "Store Conversation"
    Engine->>Media: "Register Response Media"
    
    Engine-->>Dispatcher: "Workflow Results"
    Dispatcher-->>IM: "Response IMMessage"
    IM-->>User: "Formatted Response"
```

Sources:
- [kirara_ai/workflow/core/dispatch.py:1-50]()
- [kirara_ai/llm/llm_manager.py:1-100]()

## Web Server Architecture

The web server (`[kirara_ai/web/app.py]()`) uses a dual-framework architecture: **FastAPI** handles static assets, single-page application (SPA) routing, and CORS middleware (`create_app`), while **Quart** (`create_web_api_app`) manages asynchronous REST APIs and WebSockets.

### Web Application Structure

```mermaid
graph TD
    subgraph "WebServer Class"
        WebServer["WebServer"] --> FastAPIApp["create_app() -> FastAPI"]
        WebServer --> QuartApp["create_web_api_app() -> Quart"]
        
        FastAPIApp --> SPAMiddleware["spa_middleware()"]
        FastAPIApp --> StaticAssets["custom_static_assets"]
        FastAPIApp --> CORSMiddleware["CORSMiddleware"]
        
        WebServer --> Mount["/backend-api mount"]
        Mount --> QuartApp
        
        QuartApp --> Blueprints["API Blueprints"]
    end
    
    subgraph "API Blueprint Registration"
        Blueprints --> auth_bp["/api/auth"]
        Blueprints --> im_bp["/api/im"] 
        Blueprints --> llm_bp["/api/llm"]
        Blueprints --> dispatch_bp["/api/dispatch"]
        Blueprints --> block_bp["/api/block"]
        Blueprints --> workflow_bp["/api/workflow"]
        Blueprints --> plugin_bp["/api/plugin"]
        Blueprints --> system_bp["/api/system"]
        Blueprints --> media_bp["/api/media"]
        Blueprints --> tracing_bp["/api/tracing"]
        Blueprints --> mcp_bp["/api/mcp"]
    end
```

Sources:
- [kirara_ai/web/app.py:69-192]()
- [kirara_ai/web/api/system/routes.py:29-63]()

## Plugin System Architecture

The plugin manager (`[kirara_ai/plugin_manager/plugin_loader.py]()`) discovers, loads, and executes internal and external plugin packages via entry points (`kirara_ai_plugins`).

### Plugin System Components

```mermaid
graph TD
    subgraph "Plugin Discovery & Loading"
        PluginLoader["PluginLoader"] --> discover_internal_plugins["discover_internal_plugins()"]
        PluginLoader --> discover_external_plugins["discover_external_plugins()"]
        PluginLoader --> load_plugins["load_plugins()"]
        PluginLoader --> start_plugins["start_plugins()"]
    end
    
    subgraph "Plugin Types"
        InternalPlugins["Internal Plugins"] --> llm_preset_adapters["llm_preset_adapters/*"]
        InternalPlugins --> im_adapters["telegram_adapter, qq_bot_adapter, etc."]
        
        ExternalPlugins["External Plugins"] --> EntryPoints["Entry Points"]
        EntryPoints --> ENTRY_POINT_GROUP["kirara_ai_plugins"]
    end
    
    subgraph "Registry System"
        IMRegistry["IMRegistry"]
        LLMBackendRegistry["LLMBackendRegistry"] 
        BlockRegistry["BlockRegistry"]
        
        PluginLoader --> IMRegistry
        PluginLoader --> LLMBackendRegistry
        PluginLoader --> BlockRegistry
    end
```

Sources:
- [kirara_ai/plugin_manager/plugin_loader.py:1-100]()
- [kirara_ai/entry.py:178-208]()

---

# Page: Application Bootstrap and Dependency Injection

# Application Bootstrap and Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [alembic.ini](alembic.ini)
- [kirara_ai/alembic/README](kirara_ai/alembic/README)
- [kirara_ai/alembic/env.py](kirara_ai/alembic/env.py)
- [kirara_ai/alembic/script.py.mako](kirara_ai/alembic/script.py.mako)
- [kirara_ai/alembic/versions/4a364dbb8dab_initial_migration.py](kirara_ai/alembic/versions/4a364dbb8dab_initial_migration.py)
- [kirara_ai/config/__init__.py](kirara_ai/config/__init__.py)
- [kirara_ai/config/config_loader.py](kirara_ai/config/config_loader.py)
- [kirara_ai/database/__init__.py](kirara_ai/database/__init__.py)
- [kirara_ai/database/manager.py](kirara_ai/database/manager.py)
- [kirara_ai/events/event_bus.py](kirara_ai/events/event_bus.py)
- [kirara_ai/events/im.py](kirara_ai/events/im.py)
- [kirara_ai/events/llm.py](kirara_ai/events/llm.py)
- [kirara_ai/events/tracing/__init__.py](kirara_ai/events/tracing/__init__.py)
- [kirara_ai/events/tracing/base.py](kirara_ai/events/tracing/base.py)
- [kirara_ai/events/tracing/llm.py](kirara_ai/events/tracing/llm.py)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/ioc/inject.py](kirara_ai/ioc/inject.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/logger.py](kirara_ai/logger.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [kirara_ai/workflow/core/dispatch/__init__.py](kirara_ai/workflow/core/dispatch/__init__.py)
- [kirara_ai/workflow/core/dispatch/exceptions.py](kirara_ai/workflow/core/dispatch/exceptions.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope
This page documents the initialization sequence, dependency injection container, configuration loading, event bus, logging infrastructure, and database migration mechanics of the `kirara-ai` framework. It details how the application boots from entry scripts to fully realized runtime services.

Sources: `pyproject.toml:63-63`, `kirara_ai/ioc/container.py:6-158`, `kirara_ai/config/config_loader.py:17-63`

---

## 1. Startup Sequence and Entry Points
The framework defines its primary command-line entry point in `pyproject.toml` via the `kirara_ai` script mapping to `kirara_ai.__main__:main` [pyproject.toml:62-64]. 

During startup, the bootstrap sequence executes the following phases:
1. **Environment Setup**: Resolves the root data directory (`DATA_PATH`) from environment variables or defaults to `./data` [kirara_ai/config/__init__.py:4-6], ensuring standard directory trees (`plugins`, `logs`) exist [kirara_ai/config/__init__.py:10-14].
2. **Logging Initialization**: Configures `loguru`-based sinks for console output and daily rotated, compressed file logs in `logs/` [kirara_ai/logger.py:13-46]. Initializes the `LogBroadcaster` singleton for real-time WebSocket distribution [kirara_ai/logger.py:56-110, 193-197].
3. **Configuration Loading**: Uses `ConfigLoader` to read `config.yaml` using `ruamel.yaml` to preserve inline comments, validating structures against Pydantic models [kirara_ai/config/config_loader.py:17-39].
4. **Database Initialization**: Sets up SQLAlchemy engines and executes Alembic database migrations.
5. **Container Registration**: Instantiates the global `DependencyContainer` and registers core managers (e.g., `IMManager`, `LLMManager`, `MediaManager`).
6. **Server Startup**: Binds the FastAPI/Quart web application via Hypercorn using a wrapped logging interface (`HypercornLoggerWrapper`) [kirara_ai/logger.py:208-231].

```mermaid
graph TD
    A["MainEntryPoint[kirara_ai.__main__:main]"] --> B["InitEnvironment[kirara_ai/config/__init__.py]"]
    B --> C["SetupLogging[kirara_ai/logger.py]"]
    C --> D["LoadConfig[kirara_ai/config/config_loader.py]"]
    D --> E["RunMigrations[kirara_ai/database/manager.py]"]
    E --> F["PopulateContainer[kirara_ai/ioc/container.py]"]
    F --> G["StartWebServer[Hypercorn]"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1.3.1: Application Bootstrap Sequence bridging entry scripts to service binding.*

Sources: `pyproject.toml:62-64`, `kirara_ai/config/__init__.py:4-14`, `kirara_ai/logger.py:13-46`, `kirara_ai/config/config_loader.py:17-39`, `kirara_ai/ioc/container.py:6-54`

---

## 2. IoC Container and Dependency Injection
The framework implements a lightweight Inversion of Control (IoC) container inside `kirara_ai/ioc/container.py` and an automatic injection decorator module in `kirara_ai/ioc/inject.py`.

### DependencyContainer and ScopedContainer
The `DependencyContainer` class provides type-safe registration, resolution, and destruction of services [kirara_ai/ioc/container.py:6-54]. It supports hierarchical container scopes through parent references [kirara_ai/ioc/container.py:52-54]:
* `register(key, value)`: Binds an object instance or type to a key (typically class types like `IMManager`) [kirara_ai/ioc/container.py:56-66].
* `resolve(key)`: Resolves an instance by type, recursively falling back to parent containers if missing locally [kirara_ai/ioc/container.py:74-95].
* `scoped()`: Generates a child `ScopedContainer` instance [kirara_ai/ioc/container.py:133-140].

`ScopedContainer` integrates with Python's `contextvars` to maintain thread-safe and async-safe request contexts via `current_container` [kirara_ai/ioc/container.py:143-158].

```mermaid
graph TD
    RootContainer["DependencyContainer[GlobalRoot]"] -->|scoped()| ScopeA["ScopedContainer[RequestContextA]"]
    RootContainer -->|scoped()| ScopeB["ScopedContainer[RequestContextB]"]
    ScopeA -->|resolve()| ServiceInstance["IMManager/LLMManager Instance"]
    RootContainer -->|contextvars| ContextVar["current_container[ContextVar]"]

    style RootContainer fill:#fff,stroke:#333,stroke-width:2px
    style ScopeA fill:#fff,stroke:#333,stroke-width:2px
    style ContextVar fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1.3.2: Container Hierarchies and Context Propagation.*

### The `Inject` Decorator
The `Inject` class automates dependency resolution for functions, classes, and properties [kirara_ai/ioc/inject.py:19-28]:
* **Class Injection (`inject_class`)**: Iterates over class annotations, transforming properties into dynamically resolved getters backed by the active container [kirara_ai/ioc/inject.py:41-46, 77-115].
* **Function Injection (`inject_function`)**: Inspects function signatures (`inspect.signature`), extracts any explicit `DependencyContainer` instances from arguments, and auto-resolves type-annotated parameters [kirara_ai/ioc/inject.py:48-75].

Sources: `kirara_ai/ioc/container.py:6-158`, `kirara_ai/ioc/inject.py:19-126`

---

## 3. Configuration Management
Configuration loading is handled by `ConfigLoader` in `kirara_ai/config/config_loader.py`. It utilizes `ruamel.yaml` to parse and serialize configuration structures while maintaining file comments [kirara_ai/config/config_loader.py:8-20].

* `load_config(config_path, config_class)`: Reads a YAML file from disk and instantiates a Pydantic configuration model of type `T`, raising descriptive validation errors on mismatch [kirara_ai/config/config_loader.py:25-39].
* `save_config_with_backup(config_path, config_object)`: Creates a `.bak` copy of the target configuration file before overwriting it with serialized Pydantic model data [kirara_ai/config/config_loader.py:52-62].
* `pydantic_validation_wrapper`: A decorator utility that intercepts Pydantic `ValidationError` exceptions, logging detailed path contexts via `loguru` before propagating or failing safely [kirara_ai/config/config_loader.py:65-84].

Sources: `kirara_ai/config/config_loader.py:17-84`

---

## 4. Event Bus Subsystem
The event bus coordinates decoupled communication between core subsystems, IM adapters, and workflow execution engines. Events are modeled as hierarchical data structures (e.g., base tracing events in `kirara_ai/events/tracing/base.py` and specialized LLM events in `kirara_ai/events/tracing/llm.py`) [kirara_ai/events/tracing/__init__.py:1-12]. Subscribers register callbacks to listen to specific event classes, allowing plugins and background workers to react to system lifecycle events, incoming messages, and LLM completions asynchronously.

Sources: `kirara_ai/events/tracing/__init__.py:1-12`

---

## 5. Logging and Observability Infrastructure
Logging is centralized through `loguru` configured in `kirara_ai/logger.py` [kirara_ai/logger.py:10-46]. 

Key components include:
* `LogBroadcaster`: A singleton event broadcaster that intercepts log records through a custom sink, appending recent log entries to an in-memory `deque` (up to 500 items) and broadcasting them to active subscribers [kirara_ai/logger.py:56-110].
* `WebSocketLogHandler`: Manages active WebSocket client bindings, automatically flushing historical logs upon connection and pushing live logs downstream [kirara_ai/logger.py:155-190].
* `HypercornLoggerWrapper`: Adapts `loguru` loggers to match Hypercorn's expected WSGI/ASGI logging protocol interface [kirara_ai/logger.py:208-231].

Sources: `kirara_ai/logger.py:10-231`

---

## 6. Database Management and Alembic Migrations
State persistence is managed via SQLAlchemy alongside Alembic for schema migrations (defined in `kirara_ai/alembic/`) [MANIFEST.in:5]. The database manager initializes engine sessions, connects with models, and applies initial schema migrations (e.g., `4a364dbb8dab_initial_migration.py`) during the bootstrap sequence.

Sources: `MANIFEST.in:5`

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/entry.py](kirara_ai/entry.py)
- [kirara_ai/llm/llm_manager.py](kirara_ai/llm/llm_manager.py)
- [kirara_ai/llm/model_types.py](kirara_ai/llm/model_types.py)
- [kirara_ai/plugins/im_http_legacy_adapter/adapter.py](kirara_ai/plugins/im_http_legacy_adapter/adapter.py)
- [kirara_ai/plugins/im_http_legacy_adapter/tests/api_test.py](kirara_ai/plugins/im_http_legacy_adapter/tests/api_test.py)
- [kirara_ai/web/api/llm/routes.py](kirara_ai/web/api/llm/routes.py)
- [kirara_ai/web/api/system/routes.py](kirara_ai/web/api/system/routes.py)
- [kirara_ai/web/app.py](kirara_ai/web/app.py)
- [kirara_ai/web/utils.py](kirara_ai/web/utils.py)

</details>



This page provides an overview of the main functional components that make up the `kirara-ai` system (`[kirara_ai/entry.py:115-180]()`). Each component handles specific aspects of the chatbot framework, from message processing to LLM integration, media management, and workflow execution.

For detailed information about individual subsystems, follow the links provided in each subsection.

Sources: [`kirara_ai/entry.py:115-180`]()

## System Architecture Overview

The `kirara-ai` system follows a modular architecture where core services are orchestrated via an Inversion of Control container (`[kirara_ai/ioc/container.py]()`) and communicate across well-defined managers and registries.

**System Architecture Overview Diagram**
```mermaid
graph TB
    subgraph "External Interfaces"
        WebUI["WebUI Dashboard"]
        HttpAPI["HTTP API v1/v2"]
        TelegramPlatform["Telegram Bot API"]
    end
    
    subgraph "Web Management Layer [kirara_ai/web/app.py]"
        FastAPIApp["FastAPIApp"]
        QuartAPIApp["QuartApp"]
    end
    
    subgraph "IM Adapter Layer [kirara_ai/im/manager.py]"
        IMManager["IMManager"]
        IMRegistry["IMRegistry"]
        HttpLegacyAdapter["HttpLegacyAdapter"]
    end
    
    subgraph "Orchestration Layer [kirara_ai/workflow/core/]"
        WorkflowDispatcher["WorkflowDispatcher"]
        WorkflowExecutor["WorkflowExecutor"]
        WorkflowRegistry["WorkflowRegistry"]
        BlockRegistry["BlockRegistry"]
    end
    
    subgraph "AI/LLM Layer [kirara_ai/llm/llm_manager.py]"
        LLMManager["LLMManager"]
        LLMBackendRegistry["LLMBackendRegistry"]
    end
    
    subgraph "Core Services Layer"
        DependencyContainer["DependencyContainer"]
        MediaManager["MediaManager"]
        MemoryManager["MemoryManager"]
        TracingManager["TracingManager"]
    end
    
    WebUI --> FastAPIApp
    HttpAPI --> QuartAPIApp
    FastAPIApp --> DependencyContainer
    QuartAPIApp --> DependencyContainer
    IMManager --> WorkflowDispatcher
    WorkflowDispatcher --> WorkflowExecutor
    WorkflowExecutor --> BlockRegistry
    BlockRegistry --> LLMManager
    LLMManager --> LLMBackendRegistry
    DependencyContainer --> MediaManager
    DependencyContainer --> MemoryManager
    DependencyContainer --> TracingManager
```
Sources: [`kirara_ai/entry.py:66-290`](), [`kirara_ai/web/app.py:68-105`]()

---

## 2.1. Web Server and APIs

The web server component provides both the management WebUI and comprehensive REST APIs for system interaction. Implemented using a dual-application architecture, `FastAPI` handles static file hosting and Single Page Application (SPA) routing (`[kirara_ai/web/app.py:107-191]()`), while `Quart` manages asynchronous REST API blueprints and WebSocket connections (`[kirara_ai/web/app.py:69-105]()`).

For detailed information on REST endpoints, authentication middleware, and web UI integration, see [Web Server and APIs](#2.1).

### 2.1.1. Block Editor and Diagnostics API

The system provides dedicated REST endpoints and code diagnostics integration (`[kirara_ai/web/app.py:79]()`) to power the visual workflow block editor in the WebUI, integrating static analysis and mandatory function checks.

For details, see [Web Server and APIs](#2.1).

Sources: [`kirara_ai/web/app.py:69-191`]()

---

## 2.2. IM Adapters

The Instant Messaging adapter system (`[kirara_ai/im/manager.py]()`) normalizes inbound and outbound messages across different chat platforms into unified `IMMessage` and `ChatSender` models (`[kirara_ai/plugins/im_http_legacy_adapter/adapter.py:93-117]()`). The `IMManager` coordinates registration via `IMRegistry` (`[kirara_ai/entry.py:170-174]()`) and dispatches messages to the workflow engine.

For detailed platform implementations (Telegram, WeChat, QQ, HTTP legacy), see [IM Adapters](#2.2).

Sources: [`kirara_ai/entry.py:170-174`](), [`kirara_ai/plugins/im_http_legacy_adapter/adapter.py:93-117`]()

---

## 2.3. LLM Backends

The LLM integration system (`[kirara_ai/llm/llm_manager.py:17-45]()`) abstracts various language model providers through `LLMBackendAdapter` protocols, managed centrally by `LLMManager` and `LLMBackendRegistry` (`[kirara_ai/entry.py:171-177]()`). It supports multiple model types and capabilities such as chat, embedding, and function calling (`[kirara_ai/llm/model_types.py:5-64]()`).

For detailed backend configurations and bundled provider adapters, see [LLM Backends](#2.3).

### 2.3.1. Preset Provider Adapters

The framework bundles pre-configured adapters for major LLM providers including OpenAI, Gemini, Ollama, Claude, DeepSeek, and others, supporting embeddings and reranking (`[kirara_ai/llm/llm_manager.py:46-100]()`).

For details, see [LLM Backends](#2.3).

Sources: [`kirara_ai/entry.py:171-177`](), [`kirara_ai/llm/llm_manager.py:17-100`](), [`kirara_ai/llm/model_types.py:5-64`]()

---

## 2.4. Media Management

The media asset management system (`[kirara_ai/entry.py:156-160]()`) handles media carriers, MIME type detection, reference counting, metadata extraction, and automatic file cleanup across workflow executions and carrier services.

For detailed information, see [Media Management](#2.4).

Sources: [`kirara_ai/entry.py:156-160`]()

---

## 2.5. Workflow System

The workflow system provides a graph-based execution engine (`[kirara_ai/entry.py:149-168]()`) utilizing `WorkflowBuilder`, `WorkflowRegistry`, `BlockRegistry`, and `DispatchRuleRegistry` to route incoming IM messages through block pipelines.

For detailed documentation, see [Workflow System](#2.5).

### 2.5.1. Workflow Builder and Execution Engine
Covers the DSL, wire/node graph structures, YAML serialization, and executor runtime exceptions. For details, see [Workflow System](#2.5).

### 2.5.2. Built-in Blocks
Catalogs bundled blocks including LLM chat/tools, IM messages, memory queries, and system utilities. For details, see [Workflow System](#2.5).

### 2.5.3. Dispatch Rules
Covers rule registries and types (message, sender, system) routing incoming messages. For details, see [Workflow System](#2.5).

Sources: [`kirara_ai/entry.py:149-168`]()

---

## 2.6. Memory System

The conversational memory system (`[kirara_ai/entry.py:73-88]()`) manages conversation history across `MemberScope`, `GroupScope`, and `GlobalScope` (`[kirara_ai/entry.py:78-80]()`), using composers and decomposers (`[kirara_ai/entry.py:82-85]()`) with file and Redis persistence backends.

For detailed information, see [Memory System](#2.6).

Sources: [`kirara_ai/entry.py:73-88`]()

---

## 2.7. Tracing and Observability

The tracing subsystem (`[kirara_ai/entry.py:96-113]()`) captures LLM interactions, workflow execution steps, and system events via `TracingManager` and `LLMTracer` (`[kirara_ai/entry.py:101-107]()`), supporting WebSocket log streaming and REST APIs (`[kirara_ai/web/api/system/routes.py:37-63]()`).

For detailed information, see [Tracing and Observability](#2.7).

Sources: [`kirara_ai/entry.py:96-113`](), [`kirara_ai/web/api/system/routes.py:37-63`]()

---

# Page: Web Server and APIs

# Web Server and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/entry.py](kirara_ai/entry.py)
- [kirara_ai/media/utils/mime.py](kirara_ai/media/utils/mime.py)
- [kirara_ai/system/__init__.py](kirara_ai/system/__init__.py)
- [kirara_ai/system/updater.py](kirara_ai/system/updater.py)
- [kirara_ai/web/__init__.py](kirara_ai/web/__init__.py)
- [kirara_ai/web/api/system/models.py](kirara_ai/web/api/system/models.py)
- [kirara_ai/web/api/system/routes.py](kirara_ai/web/api/system/routes.py)
- [kirara_ai/web/api/system/utils.py](kirara_ai/web/api/system/utils.py)
- [kirara_ai/web/app.py](kirara_ai/web/app.py)
- [kirara_ai/web/auth/utils.py](kirara_ai/web/auth/utils.py)
- [kirara_ai/web/utils.py](kirara_ai/web/utils.py)
- [tests/web/api/system/test_system.py](tests/web/api/system/test_system.py)

</details>



This page documents the web server implementation and API endpoints provided by the Kirara AI framework. The web server serves as the central management interface for the entire system, providing both a web-based UI and HTTP API endpoints for programmatic interaction.

> [!NOTE]
> This is a parent page. For detailed documentation on the visual block registry REST API, Python LSP integration, and diagnostics checks, see [Block Editor and Diagnostics API](#2.1.1).

## Overview

The Kirara AI framework includes a comprehensive web server implemented with FastAPI for static assets/SPA routing and Quart for backend REST APIs, driven by Hypercorn [kirara_ai/web/app.py:7-13](). 

Key capabilities include:
1. Serving a web-based management UI (SPA) with automated download/fallback logic [kirara_ai/web/app.py:145-158](), [kirara_ai/web/utils.py:83-140]()
2. Providing a modular REST API via Quart Blueprints mounted under `/backend-api` [kirara_ai/web/app.py:74-85]()
3. Real-time logging and event streaming over WebSockets [kirara_ai/web/api/system/routes.py:37-63]()
4. Token-based authentication middleware securing sensitive operations [kirara_ai/web/auth/routes.py:30](), [kirara_ai/web/auth/middleware.py]()

Sources: [kirara_ai/web/app.py:7-105](), [kirara_ai/web/utils.py:83-140]()

## Web Server Architecture

The following diagram bridges the natural language conceptual space to the underlying code entities (`create_app`, `create_web_api_app`, and Hypercorn) that comprise the web subsystem.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Entry["kirara_ai/entry.py"] --> |"calls"| WebServer["kirara_ai/web/app.py:WebServer"]
        WebServer --> FastAPIApp["create_app(container) FastAPI"]
        WebServer --> QuartApp["create_web_api_app(container) Quart"]
        FastAPIApp --> SPAMiddleware["spa_middleware()"]
        QuartApp --> Blueprints["Quart Blueprints (auth_bp, system_bp, etc.)"]
        WebServer --> HypercornServer["hypercorn.asyncio.serve()"]
    end
    
    subgraph "External Clients"
        Browser["Web Browser"] --> |"HTTP / WS"| FastAPIApp
    end

    FastAPIApp --> |"Forward /backend-api"| QuartApp
```
Sources: [kirara_ai/web/app.py:69-105](), [kirara_ai/web/app.py:107-192](), [kirara_ai/entry.py:29]()

### Request Flow and Middleware

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant FastAPI as "create_app (FastAPI)"
    participant Quart as "create_web_api_app (Quart)"
    participant Auth as "require_auth"
    participant Blueprint as "system_bp / auth_bp"
    
    Client->>FastAPI: "HTTP Request"
    alt Static File / SPA Route
        FastAPI->>FastAPI: "spa_middleware() / FileResponse"
        FastAPI-->>Client: "Static Asset / index.html"
    else API Route (/backend-api/*)
        FastAPI->>Quart: "Forward request"
        Quart->>Auth: "Check @require_auth decorator"
        alt Authorized
            Auth->>Blueprint: "Execute route handler"
            Blueprint-->>Client: "JSON Response"
        else Unauthorized
            Auth-->>Client: "401 Unauthorized"
        end
    end
```
Sources: [kirara_ai/web/app.py:159-192](), [kirara_ai/web/api/system/routes.py:64-91]()

## API Endpoints Organization

The backend API is structured around Quart Blueprints mapped under the `/api` prefix (exposed via FastAPI proxying or direct mounting) [kirara_ai/web/app.py:74-85]().

```mermaid
graph LR
    subgraph "Quart Blueprints"
        BP1["auth_bp (/api/auth)"]
        BP2["system_bp (/api/system)"]
        BP3["im_bp (/api/im)"]
        BP4["llm_bp (/api/llm)"]
        BP5["block_bp (/api/block)"]
        BP6["workflow_bp (/api/workflow)"]
        BP7["plugin_bp (/api/plugin)"]
        BP8["media_bp (/api/media)"]
        BP9["tracing_bp (/api/tracing)"]
        BP10["dispatch_bp (/api/dispatch)"]
        BP11["mcp_bp (/api/mcp)"]
    end
```
Sources: [kirara_ai/web/app.py:74-85]()

### Key System API Endpoints

| Endpoint | Method | Description | Source |
|----------|--------|-------------|--------|
| `/backend-api/api/system/status` | `GET` | Returns system resource usage, uptime, active adapter/backend counts. | [kirara_ai/web/api/system/routes.py:188-246]() |
| `/backend-api/api/system/config` | `GET` | Retrieves system configuration segments (`GlobalConfig`). | [kirara_ai/web/api/system/routes.py:64-91]() |
| `/backend-api/api/system/config/web` | `POST` | Updates web host and port parameters. | [kirara_ai/web/api/system/routes.py:92-108]() |
| `/backend-api/api/system/check-update` | `GET` | Compares running vs latest PyPI/NPM versions. | [tests/web/api/system/test_system.py:130-140]() |
| `/backend-api/api/system/logs` | `WebSocket` | Real-time log streaming channel protected by token validation. | [kirara_ai/web/api/system/routes.py:37-63]() |

Sources: [kirara_ai/web/api/system/routes.py:37-246](), [tests/web/api/system/test_system.py:130-140]()

## Authentication Middleware

The web backend enforces security via JWT tokens and bcrypt password verification functions defined in `kirara_ai/web/auth/utils.py` and enforced via `require_auth` [kirara_ai/web/auth/utils.py:8-14](), [kirara_ai/web/auth/utils.py:40-48]().

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant AuthRoutes as "auth_bp (/api/auth)"
    participant AuthService as "AuthService"
    
    Client->>AuthRoutes: "POST /login (password)"
    AuthRoutes->>AuthService: "Verify password hash"
    AuthService-->>AuthRoutes: "JWT Access Token"
    AuthRoutes-->>Client: "Token Response"
    
    Client->>AuthRoutes: "Protected API Request (Bearer Token)"
    AuthRoutes->>AuthService: "verify_jwt_token(token, secret_key)"
    alt Valid
        AuthService-->>AuthRoutes: "True"
        AuthRoutes-->>Client: "Operation Result"
    else Invalid
        AuthService-->>AuthRoutes: "False / Exception"
        AuthRoutes-->>Client: "401 Unauthorized"
    end
```
Sources: [kirara_ai/web/auth/utils.py:40-48](), [tests/web/auth/test_auth.py:46-131]()

## Web UI Integration and Static Assets

The FastAPI application handles static assets from the `web` directory. If the WebUI is missing, it injects an error message or automatically invokes the installation routine (`install_webui`) [kirara_ai/web/app.py:145-158](), [kirara_ai/web/utils.py:83-140]().

- **SPA Fallback**: Any path not matched by API routes or static files falls back to `index.html` with cache-control headers (`create_no_cache_response`) [kirara_ai/web/app.py:159-192](), [kirara_ai/web/utils.py:17-32]().
- **Registry Speed Testing**: `test_npm_registry_speed` evaluates mirror latency when downloading front-end artifacts [kirara_ai/web/utils.py:34-81]().

Sources: [kirara_ai/web/app.py:145-192](), [kirara_ai/web/utils.py:17-140]()

## Related Child Pages

- For details on block registry endpoints, LSP diagnostics, and type checking, see [Block Editor and Diagnostics API](#2.1.1).

---

# Page: Block Editor and Diagnostics API

# Block Editor and Diagnostics API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/web/api/block/diagnostics/base_diagnostic.py](kirara_ai/web/api/block/diagnostics/base_diagnostic.py)
- [kirara_ai/web/api/block/diagnostics/import_check.py](kirara_ai/web/api/block/diagnostics/import_check.py)
- [kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py](kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py)
- [kirara_ai/web/api/block/diagnostics/mandatory_function.py](kirara_ai/web/api/block/diagnostics/mandatory_function.py)
- [kirara_ai/web/api/block/diagnostics/pyflakes_check.py](kirara_ai/web/api/block/diagnostics/pyflakes_check.py)
- [kirara_ai/web/api/block/python_lsp.py](kirara_ai/web/api/block/python_lsp.py)
- [kirara_ai/web/api/block/routes.py](kirara_ai/web/api/block/routes.py)
- [kirara_ai/workflow/core/block/type_system.py](kirara_ai/workflow/core/block/type_system.py)

</details>



## Purpose and Scope
This page details the implementation of the Block Editor and Diagnostics API within the `kirara-ai` web subsystem. It covers the block registry REST API endpoints, the real-time Python Language Server Protocol (LSP) integration over WebSockets using `pygls`, and the multi-layered diagnostic checking system (comprising Jedi syntax checks, Pyflakes semantic analysis, import validation, and mandatory function enforcement) that empowers the visual workflow block editor.

Sources: `[kirara_ai/web/api/block/routes.py:1-147]()`, `[kirara_ai/web/api/block/python_lsp.py:1-158]()`

---

## 1. Block Registry REST API

The block registry REST API exposes workflow block metadata, type configurations, and compatibility matrices to the frontend visual editor. Defined under the `block_bp` Quart Blueprint (`[kirara_ai/web/api/block/routes.py:14-17]()`), all endpoints require authentication via the `require_auth` decorator (`[kirara_ai/web/api/block/routes.py:19]()`).

### Key Endpoints and Handlers

| Route | Method | Handler Function | Description |
| :--- | :--- | :--- | :--- |
| `/types` | `GET` | `list_block_types()` | Resolves all block types from `BlockRegistry`, extracts inputs/outputs/configs, and executes dynamic options providers (`[kirara_ai/web/api/block/routes.py:18-47]()`). |
| `/types/<type_name>` | `GET` | `get_block_type()` | Retrieves detailed metadata, configuration schemas, and options for a specific block type (`[kirara_ai/web/api/block/routes.py:50-77]()`). |
| `/types/compatibility` | `GET` | `get_type_compatibility()` | Returns the type compatibility map computed by `TypeSystem` (`[kirara_ai/web/api/block/routes.py:80-85]()`, `[kirara_ai/workflow/core/block/type_system.py:109-124]()`). |

```mermaid
graph TD
    Client["Client WebUI"] -->|GET /types| ListRoute["list_block_types()"]
    Client -->|GET /types/<type_name>| GetRoute["get_block_type()"]
    Client -->|GET /types/compatibility| CompatRoute["get_type_compatibility()"]
    
    ListRoute --> Container["g.container"]
    GetRoute --> Container
    CompatRoute --> Container
    
    Container --> Reg["BlockRegistry"]
    Reg --> TS["TypeSystem"]
    TS --> Map["get_compatibility_map()"]
```
*Figure 1: Block Registry REST API Data Flow*

Sources: `[kirara_ai/web/api/block/routes.py:18-86]()`, `[kirara_ai/workflow/core/block/type_system.py:109-124]()`

---

## 2. Python LSP Integration & WebSocket Transport

To support inline Python editing inside custom script blocks, `kirara-ai` embeds a lightweight Python Language Server (`PythonLanguageServer`) communicating over Quart WebSockets (`[kirara_ai/web/api/block/routes.py:87-147]()`).

### Transport Architecture

Because `pygls` expects synchronous transport write operations while Quart WebSockets are asynchronous, `QuartWsTransport` bridges the gap by routing messages through an `asyncio.Queue` (`[kirara_ai/web/api/block/python_lsp.py:29-44]()`).

```mermaid
graph TD
    Client["Frontend Monaco Editor"] -->|WebSocket /code/lsp| QuartWs["Quart Websocket Handler"]
    QuartWs -->|receiver() json.loads| LSP["PythonLanguageServer"]
    LSP -->|QuartWsTransport.write| Queue["asyncio.Queue"]
    Queue -->|sender() websocket.send| QuartWs
    QuartWs --> Client
```
*Figure 2: WebSocket LSP Transport Architecture*

### Handled LSP Features
`PythonLanguageServer` registers standard LSP features configured via `pygls` decorators (`[kirara_ai/web/api/block/python_lsp.py:93-158]()`):
* `TEXT_DOCUMENT_COMPLETION`: Contextual autocompletion powered by Jedi (`[kirara_ai/web/api/block/python_lsp.py:97-101]()`).
* `TEXT_DOCUMENT_HOVER`: Type and documentation tooltips (`[kirara_ai/web/api/block/python_lsp.py:103-107]()`).
* `TEXT_DOCUMENT_SIGNATURE_HELP`: Parameter help on trigger characters (`[kirara_ai/web/api/block/python_lsp.py:109-113]()`).
* `TEXT_DOCUMENT_DEFINITION`: Jump-to-definition support (`[kirara_ai/web/api/block/python_lsp.py:115-119]()`).
* `TEXT_DOCUMENT_DOCUMENT_SYMBOL`: Symbol indexing (`[kirara_ai/web/api/block/python_lsp.py:121-125]()`).
* Lifecycle Hooks (`did_open`, `did_change`, `did_save`) which trigger diagnostic publishers (`[kirara_ai/web/api/block/python_lsp.py:127-148]()`).

Sources: `[kirara_ai/web/api/block/routes.py:87-148]`, `[kirara_ai/web/api/block/python_lsp.py:1-158]()`

---

## 3. Diagnostics Engine & Checkers

The diagnostics subsystem performs static analysis on user-written block scripts. All checkers inherit from `BaseDiagnostic` (`[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:13-91]()`), which provides utility methods like `_create_diagnostic()` and AST type stringification (`_ast_node_to_string()`).

```mermaid
graph TD
    Doc["Workspace Document"] --> LS["PythonLanguageServer"]
    LS --> Imp["ImportDiagnostic"]
    LS --> Jed["JediSyntaxErrorDiagnostic"]
    LS --> Pyf["PyflakesDiagnostic"]
    LS --> Man["MandatoryFunctionDiagnostic"]
    
    Imp --> |"ast & importlib.util"| Diags["List[Diagnostic]"]
    Jed --> |"jedi.Script"| Diags
    Pyf --> |"pyflakes_api.check"| Diags
    Man --> |"ast.FunctionDef"| Diags
```
*Figure 3: Diagnostic Checkers Execution Architecture*

### Checker Modules

1. **Base Diagnostic (`BaseDiagnostic`)**:
   Defines the abstract `check(doc)` interface and code action registration hooks (`[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:13-46]()`). Also contains robust helpers to map AST node positions to LSP `Range` structures (`[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:47-91]()`).

2. **Jedi Syntax Error Diagnostic (`JediSyntaxErrorDiagnostic`)**:
   Leverages `jedi.Script(code=source, path=path)` to extract syntax errors even in incomplete code snippets, mapping Jedi's 1-based coordinates to LSP 0-based ranges (`[kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py:14-86]()`).

3. **Pyflakes Code Check (`PyflakesDiagnostic`)**:
   Uses a custom `_LspReporter` to capture warnings, unused imports, undefined names, and syntax problems reported by `pyflakes` (`[kirara_ai/web/api/block/diagnostics/pyflakes_check.py:17-127]()`). It also populates diagnostic `data` fields to support quick fixes such as removing unused imports (`[kirara_ai/web/api/block/diagnostics/pyflakes_check.py:112-174]()`).

4. **Import Check (`ImportDiagnostic`)**:
   Parses import statements using `ast` and validates module resolution via `importlib.util.find_spec()` and `importlib.util.resolve_name()` for relative imports within the file package context (`[kirara_ai/web/api/block/diagnostics/import_check.py:16-145]()`).

5. **Mandatory Function Diagnostic (`MandatoryFunctionDiagnostic`)**:
   Ensures that script blocks implement specific required function signatures (such as main execution entry points) by comparing expected name, parameter lists, parameter type hints, and return annotations against AST function definitions (`[kirara_ai/web/api/block/diagnostics/mandatory_function.py:15-158]()`).

Sources: `[kirara_ai/web/api/block/diagnostics/base_diagnostic.py:1-157]()`, `[kirara_ai/web/api/block/diagnostics/jedi_syntax_check.py:1-86]()`, `[kirara_ai/web/api/block/diagnostics/import_check.py:1-145]()`, `[kirara_ai/web/api/block/diagnostics/pyflakes_check.py:1-174]()`, `[kirara_ai/web/api/block/diagnostics/mandatory_function.py:1-158]()`, `[kirara_ai/web/api/block/python_lsp.py:45-92]()`

---

# Page: IM Adapters

# IM Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/media/.gitignore](data/media/.gitignore)
- [kirara_ai/im/__init__.py](kirara_ai/im/__init__.py)
- [kirara_ai/im/adapter.py](kirara_ai/im/adapter.py)
- [kirara_ai/im/im_registry.py](kirara_ai/im/im_registry.py)
- [kirara_ai/im/manager.py](kirara_ai/im/manager.py)
- [kirara_ai/im/message.py](kirara_ai/im/message.py)
- [kirara_ai/im/profile.py](kirara_ai/im/profile.py)
- [kirara_ai/media/__init__.py](kirara_ai/media/__init__.py)
- [kirara_ai/media/media_object.py](kirara_ai/media/media_object.py)
- [kirara_ai/memory/persistences/codecs.py](kirara_ai/memory/persistences/codecs.py)
- [kirara_ai/plugins/im_http_legacy_adapter/__init__.py](kirara_ai/plugins/im_http_legacy_adapter/__init__.py)
- [kirara_ai/plugins/im_qqbot_adapter/adapter.py](kirara_ai/plugins/im_qqbot_adapter/adapter.py)
- [kirara_ai/plugins/im_telegram_adapter/__init__.py](kirara_ai/plugins/im_telegram_adapter/__init__.py)
- [kirara_ai/plugins/im_telegram_adapter/adapter.py](kirara_ai/plugins/im_telegram_adapter/adapter.py)
- [kirara_ai/plugins/im_wecom_adapter/__init__.py](kirara_ai/plugins/im_wecom_adapter/__init__.py)
- [kirara_ai/plugins/im_wecom_adapter/adapter.py](kirara_ai/plugins/im_wecom_adapter/adapter.py)
- [kirara_ai/plugins/im_wecom_adapter/delegates.py](kirara_ai/plugins/im_wecom_adapter/delegates.py)
- [kirara_ai/web/api/im/routes.py](kirara_ai/web/api/im/routes.py)
- [kirara_ai/workflow/core/dispatch/rules/message_rules.py](kirara_ai/workflow/core/dispatch/rules/message_rules.py)
- [kirara_ai/workflow/implementations/blocks/memory/chat_memory.py](kirara_ai/workflow/implementations/blocks/memory/chat_memory.py)
- [tests/resources/test_image.txt](tests/resources/test_image.txt)
- [tests/test_media.py](tests/test_media.py)
- [tests/test_media_element.py](tests/test_media_element.py)

</details>



The instant messaging (IM) adapter system provides the communication layer for `kirara-ai`, enabling bidirectional integration with messaging platforms such as Telegram, WeChat, QQ, and HTTP legacy APIs [kirara_ai/im/manager.py:19-22](). It acts as a bridge between external chat platforms and internal execution components like the `WorkflowDispatcher` [kirara_ai/plugins/im_telegram_adapter/adapter.py:47-75]() and `IMManager` [kirara_ai/im/manager.py:19-44]().

## Architecture and Core Interfaces

The IM subsystem is structured around adapter contracts, lifecycle management via `IMManager` [kirara_ai/im/manager.py:19-22](), and dynamic registration via `IMRegistry` [kirara_ai/im/im_registry.py:18-21]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Message"] --> Platform["Chat Platform API"]
    end

    subgraph "CodeEntitySpace"
        Platform --> |"Update / Webhook"| TelegramAdapter["TelegramAdapter [kirara_ai/plugins/im_telegram_adapter/adapter.py]"]
        Platform --> |"Webhook"| WecomAdapter["WecomAdapter [kirara_ai/plugins/im_wecom_adapter/adapter.py]"]
        Platform --> |"Webhook"| QQBotAdapter["QQBotAdapter [kirara_ai/plugins/im_qqbot_adapter/adapter.py]"]
        
        TelegramAdapter --> |"convert_to_message()"| IMMessage["IMMessage [kirara_ai/im/message.py]"]
        WecomAdapter --> |"convert_to_message()"| IMMessage
        QQBotAdapter --> |"convert_to_message()"| IMMessage

        IMManager["IMManager [kirara_ai/im/manager.py]"] --> |"manages"| TelegramAdapter
        IMManager --> |"manages"| WecomAdapter
        IMManager --> |"manages"| QQBotAdapter
        
        IMRegistry["IMRegistry [kirara_ai/im/im_registry.py]"] --> |"registers"| TelegramAdapter
        IMRegistry --> |"registers"| WecomAdapter
        IMRegistry --> |"registers"| QQBotAdapter
        
        IMMessage --> WorkflowDispatcher["WorkflowDispatcher [kirara_ai/workflow/core/dispatch/dispatcher.py]"]
    end
```

Title: "IM Adapter Architecture and Dispatch Flow"

Sources: [kirara_ai/im/manager.py:19-44](), [kirara_ai/im/im_registry.py:18-21](), [kirara_ai/plugins/im_telegram_adapter/adapter.py:42-75](), [kirara_ai/plugins/im_wecom_adapter/adapter.py:114-143](), [kirara_ai/plugins/im_qqbot_adapter/adapter.py:80-101]()

## Registry and Lifecycle Management

The `IMRegistry` class maintains a dynamic registry of available adapter classes and their corresponding Pydantic configuration models [kirara_ai/im/im_registry.py:8-47](). Adapters can be registered, unregistered, and queried at runtime [kirara_ai/im/im_registry.py:25-84]().

The `IMManager` class orchestrates the lifecycle of all configured adapters [kirara_ai/im/manager.py:19-22](). It resolves dependencies through the `DependencyContainer`, instantiates adapters with scoped configurations, and coordinates startup/shutdown routines while posting lifecycle events to the `EventBus` [kirara_ai/im/manager.py:32-197]().

```mermaid
classDiagram
    class IMRegistry {
        -_registry: Dict[str, IMAdapterInfo]
        +register(name, adapter_class, config_class, ...) void
        +unregister(name) void
        +get(name) Type[IMAdapter]
        +get_config_class(name) Type[BaseModel]
        +get_all_adapters() Dict
    }

    class IMManager {
        -container: DependencyContainer
        -config: GlobalConfig
        -im_registry: IMRegistry
        -event_bus: EventBus
        -adapters: Dict[str, IMAdapter]
        +start_adapters(loop) void
        +stop_adapters(loop) void
        +create_adapter(name, adapter_class, adapter_config) IMAdapter
        +start_adapter(adapter_id, loop) Task
        +stop_adapter(adapter_id, loop) Task
        +is_adapter_running(key) bool
    }

    class IMAdapterInfo {
        +name: str
        +config_class: Type[BaseModel]
        +adapter_class: Type[IMAdapter]
    }

    IMRegistry --> IMAdapterInfo : "stores"
    IMManager --> IMRegistry : "uses"
```

Title: "IMRegistry and IMManager Class Relations"

Sources: [kirara_ai/im/im_registry.py:8-84](), [kirara_ai/im/manager.py:19-197]()

## Message Models and Elements

Incoming and outgoing payloads are structured using a hierarchy of message elements built on top of `MessageElement` [kirara_ai/im/message.py:16-20]().

- **`TextMessage`**: Represents plain or formatted text content [kirara_ai/im/message.py:27-39]().
- **`MediaMessage`**: Base class for media assets (images, audio, video, files), handling automatic registration with the `MediaManager`, format detection, and reference caching [kirara_ai/im/message.py:42-120]().
- **`VoiceMessage`**: Specialized `MediaMessage` for audio resources [kirara_ai/im/message.py:223-233]().
- **`ImageMessage`**: Specialized `MediaMessage` for image assets [kirara_ai/im/message.py:236-241]().

```mermaid
classDiagram
    class MessageElement {
        <<abstract>>
        +to_dict() Dict
        +to_plain() str
    }

    class TextMessage {
        +text: str
        +to_dict() Dict
        +to_plain() str
    }

    class MediaMessage {
        +resource_type: Literal
        +media_id: str
        +url: Optional[str]
        +path: Optional[str]
        +data: Optional[bytes]
        +format: Optional[str]
        +get_url() str
        +get_path() str
        +get_data() bytes
        +get_base64_url() str
    }

    class VoiceMessage {
        +resource_type: str
    }

    class ImageMessage {
        +resource_type: str
    }

    MessageElement <|-- TextMessage
    MessageElement <|-- MediaMessage
    MediaMessage <|-- VoiceMessage
    MediaMessage <|-- ImageMessage
```

Title: "Message Element Class Hierarchy"

Sources: [kirara_ai/im/message.py:16-241]()

## Platform-Specific Implementations

### Telegram Adapter

`TelegramAdapter` inherits from `IMAdapter`, `UserProfileAdapter`, `EditStateAdapter`, and `BotProfileAdapter` [kirara_ai/plugins/im_telegram_adapter/adapter.py:42-45](). It leverages the `python-telegram-bot` library to manage application handlers, process updates, parse rich entity tags (such as mentions), and dispatch messages through `WorkflowDispatcher` [kirara_ai/plugins/im_telegram_adapter/adapter.py:47-148]().

Sources: [kirara_ai/plugins/im_telegram_adapter/adapter.py:30-148]()

### WeChat / Enterprise WeChat Adapter

`WecomAdapter` handles webhook validation, signature checks, and event routing for both Enterprise WeChat (`CorpWechatApiDelegate`) and WeChat Public Accounts (`PublicWechatApiDelegate`) [kirara_ai/plugins/im_wecom_adapter/adapter.py:41-155](). It includes `WeComUtils` for downloading and caching media files locally [kirara_ai/plugins/im_wecom_adapter/adapter.py:74-111]().

Sources: [kirara_ai/plugins/im_wecom_adapter/adapter.py:41-155]()

### QQ Bot Adapter

`QQBotAdapter` extends `botpy.WebHookClient` from `ymbotpy` to process C2C and group messages, supporting patched file uploads and automated URL punctuation adjustments for compliance with platform messaging restrictions [kirara_ai/plugins/im_qqbot_adapter/adapter.py:37-185]().

Sources: [kirara_ai/plugins/im_qqbot_adapter/adapter.py:37-185]()

## Web API and Management Integration

Management of IM adapters is exposed via Quart REST endpoints in `kirara_ai/web/api/im/routes.py` (`im_bp`) [kirara_ai/web/api/im/routes.py:16-190](). 

- `GET /types`: Retrieves all registered adapter types and metadata [kirara_ai/web/api/im/routes.py:28-36]().
- `GET /adapters`: Lists all configured adapters and their operational status [kirara_ai/web/api/im/routes.py:38-54]().
- `POST /adapters`: Instantiates and optionally starts a new adapter instance, persisting changes to global configuration [kirara_ai/web/api/im/routes.py:84-123]().
- `PUT /adapters/<adapter_id>`: Updates or renames an existing adapter configuration, restarting services as necessary [kirara_ai/web/api/im/routes.py:126-190]().

Sources: [kirara_ai/web/api/im/routes.py:16-190]()

---

# Page: LLM Backends

# LLM Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/llm/adapter.py](kirara_ai/llm/adapter.py)
- [kirara_ai/llm/format/message.py](kirara_ai/llm/format/message.py)
- [kirara_ai/llm/format/rerank.py](kirara_ai/llm/format/rerank.py)
- [kirara_ai/llm/format/tool.py](kirara_ai/llm/format/tool.py)
- [kirara_ai/llm/llm_manager.py](kirara_ai/llm/llm_manager.py)
- [kirara_ai/llm/llm_registry.py](kirara_ai/llm/llm_registry.py)
- [kirara_ai/llm/model_types.py](kirara_ai/llm/model_types.py)
- [kirara_ai/plugins/im_http_legacy_adapter/adapter.py](kirara_ai/plugins/im_http_legacy_adapter/adapter.py)
- [kirara_ai/plugins/im_http_legacy_adapter/tests/api_test.py](kirara_ai/plugins/im_http_legacy_adapter/tests/api_test.py)
- [kirara_ai/tracing/manager.py](kirara_ai/tracing/manager.py)
- [kirara_ai/web/api/llm/routes.py](kirara_ai/web/api/llm/routes.py)
- [kirara_ai/web/api/tracing/routes.py](kirara_ai/web/api/tracing/routes.py)
- [kirara_ai/workflow/core/workflow/registry.py](kirara_ai/workflow/core/workflow/registry.py)
- [kirara_ai/workflow/implementations/blocks/llm/chat.py](kirara_ai/workflow/implementations/blocks/llm/chat.py)
- [tests/llm_adapters/mock_app/__init__.py](tests/llm_adapters/mock_app/__init__.py)
- [tests/llm_adapters/mock_app/app.py](tests/llm_adapters/mock_app/app.py)

</details>



The LLM Backends component provides a unified adapter system for integrating AI model providers into the `kirara-ai` framework. It abstracts provider-specific APIs behind common protocols and manages model lifecycles, configuration loading, capability-based routing, and standardized request/response/tool formatting.

For details on bundled provider implementations, see [Preset Provider Adapters](#2.3.1).

## Architecture and Manager

The subsystem is centered around `LLMManager` [kirara_ai/llm/llm_manager.py:17-229]() and `LLMBackendRegistry` [kirara_ai/llm/llm_registry.py:11-78](). `LLMBackendRegistry` tracks available adapter types and configuration schemas. `LLMManager` handles runtime loading, unloading, and reloading of backends from global configuration, mapping model IDs to active adapter instances.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        Config["GlobalConfig\nkirara_ai/config/global_config.py"] --> Manager["LLMManager\nkirara_ai/llm/llm_manager.py"]
        Registry["LLMBackendRegistry\nkirara_ai/llm/llm_registry.py"] --> Manager
        Manager --> ActiveBackends["active_backends\nkirara_ai/llm/llm_manager.py:25"]
        Manager --> ModelInfo["model_info\nkirara_ai/llm/llm_manager.py:26"]
    end
    subgraph "NaturalLanguageSpace"
        NL_Config["Global Settings"] -.-> Config
        NL_Registry["Adapter Registry"] -.-> Registry
        NL_Manager["Backend Scheduler"] -.-> Manager
    end
```

Sources:
- [kirara_ai/llm/llm_manager.py:17-229]()
- [kirara_ai/llm/llm_registry.py:11-78]()

## Adapter Protocols and Model Types

Backends implement specific capability protocols defined in `kirara_ai/llm/adapter.py` [kirara_ai/llm/adapter.py:1-29](), such as `LLMChatProtocol`, `LLMEmbeddingProtocol`, `LLMReRankProtocol`, and `AutoDetectModelsProtocol`. Models are classified using `ModelType` and capability bitmasks in `LLMAbility` [kirara_ai/llm/model_types.py:5-117]().

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        Adapter["LLMBackendAdapter\nkirara_ai/llm/adapter.py:29"] --> ChatProtocol["LLMChatProtocol\nkirara_ai/llm/adapter.py:18"]
        Adapter --> EmbedProtocol["LLMEmbeddingProtocol\nkirara_ai/llm/adapter.py:22"]
        Adapter --> RerankProtocol["LLMReRankProtocol\nkirara_ai/llm/adapter.py:26"]
        Adapter --> DetectProtocol["AutoDetectModelsProtocol\nkirara_ai/llm/adapter.py:14"]
        ModelTypeEnum["ModelType\nkirara_ai/llm/model_types.py:5"] --> AbilityEnum["LLMAbility\nkirara_ai/llm/model_types.py:38"]
    end
    subgraph "NaturalLanguageSpace"
        NL_Adapter["Base Adapter Interface"] -.-> Adapter
        NL_Chat["Chat Capability"] -.-> ChatProtocol
        NL_Ability["Capability Bitmasks"] -.-> AbilityEnum
    end
```

Sources:
- [kirara_ai/llm/adapter.py:1-29]()
- [kirara_ai/llm/model_types.py:5-117]()

## Request, Response, and Tool Formats

Interactions with models use strict Pydantic structures defined in `kirara_ai/llm/format/` [kirara_ai/llm/format/message.py:1-59](). `LLMChatMessage` validates role-specific content parts like `LLMChatTextContent`, `LLMChatImageContent`, `LLMToolCallContent`, and `LLMToolResultContent`.

For details on bundled provider implementations and configuration schemas, see [Preset Provider Adapters](#2.3.1).

Sources:
- [kirara_ai/llm/format/message.py:1-59]()
- [kirara_ai/workflow/implementations/blocks/llm/chat.py:1-170]()

---

# Page: Preset Provider Adapters

# Preset Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/llm/format/embedding.py](kirara_ai/llm/format/embedding.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/memory/persistences/base.py](kirara_ai/memory/persistences/base.py)
- [kirara_ai/plugins/llm_preset_adapters/__init__.py](kirara_ai/plugins/llm_preset_adapters/__init__.py)
- [kirara_ai/plugins/llm_preset_adapters/alibabacloud_adapter.py](kirara_ai/plugins/llm_preset_adapters/alibabacloud_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/deepseek_adapter.py](kirara_ai/plugins/llm_preset_adapters/deepseek_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/gemini_adapter.py](kirara_ai/plugins/llm_preset_adapters/gemini_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/minimax_adapter.py](kirara_ai/plugins/llm_preset_adapters/minimax_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/mistral_adapter.py](kirara_ai/plugins/llm_preset_adapters/mistral_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/moonshot_adapter.py](kirara_ai/plugins/llm_preset_adapters/moonshot_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/ollama_adapter.py](kirara_ai/plugins/llm_preset_adapters/ollama_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/openai_adapter.py](kirara_ai/plugins/llm_preset_adapters/openai_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/openrouter_adapter.py](kirara_ai/plugins/llm_preset_adapters/openrouter_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/setup.py](kirara_ai/plugins/llm_preset_adapters/setup.py)
- [kirara_ai/plugins/llm_preset_adapters/siliconflow_adapter.py](kirara_ai/plugins/llm_preset_adapters/siliconflow_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/tencentcloud_adapter.py](kirara_ai/plugins/llm_preset_adapters/tencentcloud_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/volcengine_adapter.py](kirara_ai/plugins/llm_preset_adapters/volcengine_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/voyage_adapter.py](kirara_ai/plugins/llm_preset_adapters/voyage_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/llm_adapters/test_ollama_adapter.py](tests/llm_adapters/test_ollama_adapter.py)

</details>



## Purpose and Scope
The `LLMPresetAdaptersPlugin` provides concrete implementations of LLM backend adapters for major commercial and open-source model providers. It implements chat completion, embedding, and re-ranking protocols by translating unified framework-level data structures (`LLMChatRequest`, `LLMEmbeddingRequest`, `LLMReRankRequest`) into provider-specific API payloads.

Sources: `[kirara_ai/plugins/llm_preset_adapters/__init__.py:22-66]()`

---

## Plugin Registration and Architecture

The preset adapters are bundled inside a plugin module that registers all available backends into the global LLM registry during application initialization (`on_load`). 

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Plugin Initialization"] --> B["Register OpenAI Provider"]
      A --> C["Register Claude Provider"]
      A --> D["Register Voyage Embedding/Rerank"]
    end

    subgraph "Code Entity Space"
      E["LLMPresetAdaptersPlugin.on_load"] --> F["llm_registry.register('OpenAI', OpenAIAdapter, OpenAIConfig)"]
      E --> G["llm_registry.register('Claude', ClaudeAdapter, ClaudeConfig)"]
      E --> H["llm_registry.register('Voyage', VoyageAdapter, VoyageConfig)"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: `[kirara_ai/plugins/llm_preset_adapters/__init__.py:22-66]()`

---

## OpenAI-Compatible Base Adapters and Derivatives

The OpenAI adapter architecture serves as the foundation for multiple OpenAI-compatible APIs (including DeepSeek, Moonshot, SiliconFlow, TencentCloud, AlibabaCloud, and OpenRouter). The core implementation resides in `OpenAIAdapterChatBase`.

### Core Classes and Functions
- `OpenAIConfig`: Pydantic configuration model defining `api_key` and `api_base` parameters.
- `OpenAIAdapterChatBase`: Inherits from `LLMBackendAdapter`, `AutoDetectModelsProtocol`, and `LLMChatProtocol`. Implements synchronous `chat()` requests.
- `convert_llm_chat_message_to_openai_message`: Converts internal multi-modal parts (text, image, tool calls/results) into OpenAI message structures using `MediaManager` to resolve media references.
- `convert_tools_to_openai_format`: Maps framework `Tool` declarations into OpenAI function definitions.

Derivatives such as `DeepSeekAdapter` and `MoonshotAdapter` subclass `OpenAIAdapterChatBase` with preset `api_base` URLs.

```mermaid
graph TD
    subgraph "Natural Language Space"
      Req["User Chat Request"] --> Conv["Convert Messages & Tools"]
      Conv --> Post["HTTP POST /chat/completions"]
      Post --> Resp["Parse OpenAI Response"]
    end

    subgraph "Code Entity Space"
      ReqCs["LLMChatRequest"] --> ConvCs["convert_llm_chat_message_to_openai_message()"]
      ConvCs --> BaseCs["OpenAIAdapterChatBase.chat()"]
      BaseCs --> PostCs["requests.post()"]
      PostCs --> RespCs["LLMChatResponse"]
    end

    Req -.-> ReqCs
    Conv -.-> ConvCs
    Post -.-> BaseCs
    Resp -.-> RespCs
```

Sources: `[kirara_ai/plugins/llm_preset_adapters/openai_adapter.py:25-161]()`, `[kirara_ai/plugins/llm_preset_adapters/deepseek_adapter.py:4-10](), [kirara_ai/plugins/llm_preset_adapters/moonshot_adapter.py:6-12]()`

---

## Native and Special Protocol Adapters

Adapters for Claude, Gemini, and Ollama implement distinct wire protocols that diverge from the OpenAI specification.

### Claude Adapter (`Anthropic`)
- **Configuration:** Defined by `ClaudeConfig` with default `api_base` pointing to `https://api.anthropic.com/v1`.
- **Implementation:** `ClaudeAdapter` handles system prompts separately from chat messages, translates tool definitions via `convert_tools_to_claude_format()`, and parses `tool_use` blocks from the response content array.

Sources: `[kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:22-155]()`

### Gemini Adapter (`Google Generative AI`)
- **Configuration:** Defined by `GeminiConfig` using Google Generative Language endpoints.
- **Implementation:** `GeminiAdapter` structures requests around `generateContent` endpoints, translates parts into `inline_data` or `functionCall` blocks, and handles safety settings (`SAFETY_SETTINGS`) to prevent content blocking during agentic interactions.

Sources: `[kirara_ai/plugins/llm_preset_adapters/gemini_adapter.py:24-173]()`

### Ollama Adapter (`Local Execution`)
- **Configuration:** Defined by `OllamaConfig` targeting local endpoints (`http://localhost:11434`).
- **Implementation:** `OllamaAdapter` converts messages and tool definitions for local model inference via `/api/chat` and supports local embedding computation via `/api/embeddings`.

Sources: `[kirara_ai/plugins/llm_preset_adapters/ollama_adapter.py:25-172]()`

---

## Embedding and Rerank Support

Specialized providers like Voyage handle dense vector embeddings and cross-encoder re-ranking.

### Voyage Adapter
- **Protocols:** Implements `LLMEmbeddingProtocol` and `LLMReRankProtocol`.
- **Methods:**
  - `embed()`: Automatically dispatches between text embedding (`_text_embedding`) and multi-modal embedding (`_multi_modal_embedding`) depending on whether image contents are present in the request payload.
  - `rerank()`: Calls `/v1/rerank` to score document relevance against a query string.

Sources: `[kirara_ai/plugins/llm_preset_adapters/voyage_adapter.py:70-177]()`

---

# Page: Media Management

# Media Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/config/global_config.py](kirara_ai/config/global_config.py)
- [kirara_ai/media/carrier/__init__.py](kirara_ai/media/carrier/__init__.py)
- [kirara_ai/media/carrier/provider.py](kirara_ai/media/carrier/provider.py)
- [kirara_ai/media/carrier/registry.py](kirara_ai/media/carrier/registry.py)
- [kirara_ai/media/carrier/service.py](kirara_ai/media/carrier/service.py)
- [kirara_ai/media/manager.py](kirara_ai/media/manager.py)
- [kirara_ai/media/types/media_type.py](kirara_ai/media/types/media_type.py)
- [kirara_ai/memory/composes/builtin_composes.py](kirara_ai/memory/composes/builtin_composes.py)
- [kirara_ai/web/api/media/README.md](kirara_ai/web/api/media/README.md)
- [kirara_ai/web/api/media/__init__.py](kirara_ai/web/api/media/__init__.py)
- [kirara_ai/web/api/media/models.py](kirara_ai/web/api/media/models.py)
- [kirara_ai/web/api/media/routes.py](kirara_ai/web/api/media/routes.py)
- [kirara_ai/web/auth/middleware.py](kirara_ai/web/auth/middleware.py)
- [tests/web/api/media/test_media.py](tests/web/api/media/test_media.py)

</details>



The Media Management system in the Kirara AI framework provides robust functionality for handling images, audio, videos, and arbitrary file attachments. It handles unified media registration, cryptographic content-addressable storage (SHA-1 hashing), multi-format retrieval, mime-type detection, extensible media carriers, reference counting, automated cleanup mechanisms, and a dedicated Quart-based Web API [kirara_ai/media/manager.py:25-44](), [kirara_ai/media/carrier/service.py:10-125](), [kirara_ai/web/api/media/routes.py:21-190]().

This page documents the internal architecture of the media asset system, including `MediaManager`, `MediaCarrierService`, reference tracking, and system integration.

## 1. Overview & System Architecture

The media subsystem ingests assets from external URLs, local file paths, or raw binary payloads (`bytes`), storing them persistently under a configured media directory (`data/media/files/` and `data/media/metadata/`) [kirara_ai/media/manager.py:28-39](). It abstracts retrieval so that downstream components (such as IM adapters, LLM chat messages, and memory components) can consume media uniformly via multiple representations (`get_data()`, `get_url()`, `get_path()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserUploads["User Uploads"] --> Ingest["Media Ingestion"]
        ExternalURLs["External URLs"] --> Ingest
        ChatMessages["Chat Messages"] --> Ingest
    end

    subgraph "Code Entity Space"
        Ingest --> MM["MediaManager (kirara_ai/media/manager.py)"]
        MM --> Detect["detect_mime_type (kirara_ai/media/utils/mime.py)"]
        MM --> Meta["MediaMetadata (kirara_ai/media/metadata.py)"]
        MM --> Store["Filesystem Storage (data/media/)"]
        
        CS["MediaCarrierService (kirara_ai/media/carrier/service.py)"] --> Reg["MediaCarrierRegistry (kirara_ai/media/carrier/registry.py)"]
        CS --> Prov["MediaReferenceProvider (kirara_ai/media/carrier/provider.py)"]
    end

    Sources: [kirara_ai/media/manager.py:25-188](), [kirara_ai/media/carrier/service.py:10-47]()
```

Sources: [kirara_ai/media/manager.py:25-188](), [kirara_ai/media/carrier/service.py:10-47]()

## 2. Core Components

The media subsystem is organized around several key classes responsible for storage, carrier mapping, metadata persistence, and content detection.

### 2.1 MediaManager

`MediaManager` (`kirara_ai/media/manager.py`) coordinates the core lifecycle of media assets. It initializes local storage directories, loads JSON metadata files into memory cache (`metadata_cache`), computes content hashes, and triggers asynchronous file saves or downloads [kirara_ai/media/manager.py:25-62]().

```mermaid
classDiagram
    class MediaManager {
        +Path media_dir
        +Path metadata_dir
        +Path files_dir
        +Dict metadata_cache
        +register_media(...)
        +_save_metadata(metadata)
        +_get_file_path(media_id, format)
        +add_reference(media_id, reference_key)
        +remove_reference(media_id, reference_key)
        +get_media(media_id)
        +get_metadata(media_id)
    }
```

Sources: [kirara_ai/media/manager.py:25-62]()

### 2.2 Media Carriers and Reference Services

To track which components are utilizing specific media assets, `MediaCarrierService` (`kirara_ai/media/carrier/service.py`) maintains an in-memory reference index (`_reference_index`) mapping reference strings to their respective owners via `MediaCarrierRegistry` (`kirara_ai/media/carrier/registry.py`) and `MediaReferenceProvider` (`kirara_ai/media/carrier/provider.py`) [kirara_ai/media/carrier/service.py:10-32]().

```mermaid
classDiagram
    class MediaReferenceProvider {
        <<interface>>
        +get_reference_owner(reference_key)
    }
    class MediaCarrierRegistry {
        +register(provider_name, provider_instance)
        +get_provider(provider_name)
    }
    class MediaCarrierService {
        +register_reference(media_id, provider_name, reference_key)
        +remove_reference(media_id, provider_name, reference_key)
        +get_reference_owner(reference_key)
        +cleanup_orphaned_references()
    }
    MediaCarrierRegistry --> MediaReferenceProvider : manages
    MediaCarrierService --> MediaCarrierRegistry : resolves providers
```

Sources: [kirara_ai/media/carrier/provider.py:6-11](), [kirara_ai/media/carrier/registry.py:8-32](), [kirara_ai/media/carrier/service.py:10-47]()

Sources: [kirara_ai/media/carrier/provider.py:6-11](), [kirara_ai/media/carrier/registry.py:8-32](), [kirara_ai/media/carrier/service.py:10-47]()

## 3. Media Registration and Storage

### 3.1 Registration Workflow

When `register_media()` is invoked, the system accepts sources as a URL, a file path, or raw binary `bytes` [kirara_ai/media/manager.py:109-142]().

```mermaid
sequenceDiagram
    participant Caller
    participant MediaManager as MediaManager (manager.py)
    participant MimeUtil as detect_mime_type (mime.py)
    participant Storage as FileSystem (data/media/)

    Caller->>MediaManager: register_media(url/path/data)
    alt Path provided
        MediaManager->>Storage: Read file bytes
    else URL provided
        MediaManager->>MediaManager: _download_file_async(url)
    end
    MediaManager->>MediaManager: Compute SHA1 hash -> media_id
    MediaManager->>MimeUtil: detect_mime_type(data)
    MimeUtil-->>MediaManager: mime_type, media_type, format
    MediaManager->>Storage: Save data to files/[media_id].[format]
    MediaManager->>Storage: Dump JSON metadata to metadata/[media_id].json
    MediaManager-->>Caller: return media_id
```

Sources: [kirara_ai/media/manager.py:145-188]()

Sources: [kirara_ai/media/manager.py:145-188]()

### 3.2 Storage Directory Layout

The storage layout separates immutable media payloads from mutable metadata records:

```
data/media/
├── files/
│   ├── <media_id>.jpg
│   └── <media_id>.mp3
└── metadata/
    ├── <media_id>.json
    └── <media_id>.json
```

Sources: [kirara_ai/media/manager.py:28-39]()

## 4. Reference Counting and Carriers

Media files are reference-counted to prevent dangling assets and facilitate cleanup. Each media metadata record contains a set of references.

### 4.1 Reference Indexing

`MediaCarrierService` indexes references in the form `provider_name:reference_key` [kirara_ai/media/carrier/service.py:17-32]():
- **Registration**: Calls `media_manager.add_reference(media_id, full_reference_key)` and records the mapping in `_reference_index` [kirara_ai/media/carrier/service.py:33-47]().
- **Removal**: Calls `media_manager.remove_reference(...)` and drops index entries [kirara_ai/media/carrier/service.py:48-63]().
- **Orphan Cleanup**: `cleanup_orphaned_references()` scans registered reference providers and purges references whose provider is missing [kirara_ai/media/carrier/service.py:104-125]().

Sources: [kirara_ai/media/carrier/service.py:17-125]()

## 5. Web API and Management Interface

The media subsystem exposes a Quart blueprint (`media_bp` in `kirara_ai/web/api/media/routes.py`) secured by `@require_auth` middleware [kirara_ai/web/api/media/routes.py:18-21]().

| Endpoint | Method | Description | Source |
|----------|--------|-------------|--------|
| `/backend-api/api/media/list` | POST | Search and paginate media items by query, content type, tags, and date ranges | [kirara_ai/web/api/media/routes.py:77-157]() |
| `/backend-api/api/media/file/<media_id>` | GET | Stream raw binary file contents with correct MIME type | [kirara_ai/web/api/media/routes.py:159-168]() |
| `/backend-api/api/media/preview/<media_id>` | GET | Generate and return optimized WebP thumbnails via `PIL.Image` | [kirara_ai/web/api/media/routes.py:26-48](), [170-190]() |

Sources: [kirara_ai/web/api/media/routes.py:26-190]()

## 6. Configuration and Cleanup Mechanisms

Media cleanup behavior is governed by `MediaConfig` defined in `kirara_ai/config/global_config.py` [kirara_ai/config/global_config.py:153-158]():

```python
class MediaConfig(BaseModel):
    cleanup_duration: int = Field(default=30, description="间隔多少天清理一次媒体文件")
    auto_remove_unreferenced: bool = Field(default=True, description="是否自动删除未引用的媒体文件")
    last_cleanup_time: int = Field(default=0, description="上次清理时间")
```

When triggered, unreferenced media files and their corresponding metadata records exceeding the `cleanup_duration` threshold are purged from disk.

Sources: [kirara_ai/config/global_config.py:153-158]()

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/web/api/workflow/models.py](kirara_ai/web/api/workflow/models.py)
- [kirara_ai/web/api/workflow/routes.py](kirara_ai/web/api/workflow/routes.py)
- [kirara_ai/workflow/core/dispatch/dispatcher.py](kirara_ai/workflow/core/dispatch/dispatcher.py)
- [kirara_ai/workflow/core/execution/exceptions.py](kirara_ai/workflow/core/execution/exceptions.py)
- [kirara_ai/workflow/core/execution/executor.py](kirara_ai/workflow/core/execution/executor.py)
- [kirara_ai/workflow/core/workflow/__init__.py](kirara_ai/workflow/core/workflow/__init__.py)
- [kirara_ai/workflow/core/workflow/base.py](kirara_ai/workflow/core/workflow/base.py)
- [kirara_ai/workflow/core/workflow/builder.py](kirara_ai/workflow/core/workflow/builder.py)

</details>



The Workflow System is the core orchestration layer of `kirara-ai` that enables users to define, manage, and execute automated conversation flows. It provides a graph-based block architecture, a fluent DSL workflow builder, a runtime execution engine, and a flexible message dispatch system that routes incoming messages from instant messaging platforms to designated workflows.

For details on related components, see [Plugin System](#3) for block registration, [IM Adapters](#2.2) for message ingestion, and [LLM Backends](#2.3) for chat generation.

## Architecture Overview

The workflow subsystem integrates definition parsers, the block registry, the execution engine, and message dispatching into a unified orchestration pipeline.

Title: "Workflow System Architecture"
```mermaid
graph TB
    subgraph "Definition & Registry"
        WB["WorkflowBuilder\n(kirara_ai/workflow/core/workflow/builder.py)"]
        WR["WorkflowRegistry\n(kirara_ai/workflow/core/workflow/registry.py)"]
        BR["BlockRegistry\n(kirara_ai/workflow/core/block/registry.py)"]
    end
    
    subgraph "Execution & Dispatch"
        WD["WorkflowDispatcher\n(kirara_ai/workflow/core/dispatch/dispatcher.py)"]
        WE["WorkflowExecutor\n(kirara_ai/workflow/core/execution/executor.py)"]
        DR["DispatchRuleRegistry\n(kirara_ai/workflow/core/dispatch/registry.py)"]
    end
    
    subgraph "Management APIs"
        WF_API["workflow_bp\n(kirara_ai/web/api/workflow/routes.py)"]
    end
    
    WB -->|"Serializes/Parses"| WR
    WR -->|"Provides Workflows"| WD
    DR -->|"Matches Rules"| WD
    WD -->|"Spawns"| WE
    WE -->|"Uses Blocks from"| BR
    WF_API -->|"Reads/Writes"| WB
    WF_API -->|"Queries"| WR
```

Sources: [kirara_ai/workflow/core/workflow/builder.py:1-619](), [kirara_ai/workflow/core/execution/executor.py:1-291](), [kirara_ai/workflow/core/dispatch/dispatcher.py:1-62](), [kirara_ai/web/api/workflow/routes.py:1-236]()

---

## 2.5.1 Workflow Builder and Execution Engine

The `WorkflowBuilder` class provides a fluent Domain-Specific Language (DSL) to define nodes, wires, control flow structures (conditionals and loops), and metadata. Workflows are serialized into YAML format and managed at runtime via the `WorkflowRegistry`.

The runtime execution is handled by `WorkflowExecutor`, which builds an execution graph, checks type safety via the type system, handles parallel or conditional evaluation within a `ThreadPoolExecutor`, and respects execution timeouts.

For details, see [Workflow Builder and Execution Engine](#2.5.1).

Sources: [kirara_ai/workflow/core/workflow/builder.py:95-174](), [kirara_ai/workflow/core/execution/executor.py:18-97]()

---

## 2.5.2 Built-in Blocks

Blocks serve as the fundamental computational building blocks within workflows, encapsulating discrete units of logic such as text manipulation, LLM requests, memory retrieval, and IM message handling. The `BlockRegistry` maintains all available block implementations and enforces type compatibility across connected ports.

For details, see [Built-in Blocks](#2.5.2).

Sources: [kirara_ai/workflow/core/block/registry.py:1-100]()

---

## 2.5.3 Dispatch Rules

The `WorkflowDispatcher` inspects incoming messages from IM adapters and matches them against active rules stored in the `DispatchRuleRegistry`. When a rule matches, the dispatcher initializes a scoped container and triggers the corresponding workflow execution via the executor.

For details, see [Dispatch Rules](#2.5.3).

Sources: [kirara_ai/workflow/core/dispatch/dispatcher.py:16-62]()

---

# Page: Workflow Builder and Execution Engine

# Workflow Builder and Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/web/api/workflow/models.py](kirara_ai/web/api/workflow/models.py)
- [kirara_ai/web/api/workflow/routes.py](kirara_ai/web/api/workflow/routes.py)
- [kirara_ai/workflow/core/block/base.py](kirara_ai/workflow/core/block/base.py)
- [kirara_ai/workflow/core/block/param.py](kirara_ai/workflow/core/block/param.py)
- [kirara_ai/workflow/core/dispatch/dispatcher.py](kirara_ai/workflow/core/dispatch/dispatcher.py)
- [kirara_ai/workflow/core/execution/exceptions.py](kirara_ai/workflow/core/execution/exceptions.py)
- [kirara_ai/workflow/core/execution/executor.py](kirara_ai/workflow/core/execution/executor.py)
- [kirara_ai/workflow/core/workflow/__init__.py](kirara_ai/workflow/core/workflow/__init__.py)
- [kirara_ai/workflow/core/workflow/base.py](kirara_ai/workflow/core/workflow/base.py)
- [kirara_ai/workflow/core/workflow/builder.py](kirara_ai/workflow/core/workflow/builder.py)
- [tests/workflow_executor/test_block.py](tests/workflow_executor/test_block.py)
- [tests/workflow_executor/test_executor.py](tests/workflow_executor/test_executor.py)
- [tests/workflow_executor/test_input_output.py](tests/workflow_executor/test_input_output.py)

</details>



## Purpose and Scope
This document details the workflow building DSL, the wire and node graph model, YAML serialization routines, workflow registries, and the execution engine runtime (`WorkflowExecutor`) within the `kirara-ai` framework. It covers how workflows are constructed, verified, serialized, and asynchronously executed with robust type checking and exception management.

---

## 1. Wire and Node Graph Model

Workflows in `kirara-ai` are modeled as directed graphs consisting of blocks (`Block`), nodes (`Node`), and connecting wires (`Wire`) [kirara_ai/workflow/core/workflow/builder.py:47-84] [kirara_ai/workflow/core/workflow/base.py:11-34]().

- `BlockSpec`: A dataclass defining the execution configuration for a block, referencing its `block_class`, optional `name`, constructor parameters (`kwargs`), and input wire mappings (`wire_from`) [kirara_ai/workflow/core/workflow/builder.py:33-45]().
- `Node`: Represents an instantiation within the graph builder, holding references to its `spec`, `name`, `next_nodes`, `parallel_nodes`, `condition` functions, control-flow flags (`is_parallel`, `is_conditional`, `is_loop`), and structural ancestry (`parent`) [kirara_ai/workflow/core/workflow/builder.py:47-84]().
- `Wire`: Defines the edge between two blocks by mapping a `source_output` from `source_block` to a `target_input` on `target_block` [kirara_ai/workflow/core/workflow/base.py:20-32]().
- `Workflow`: Contains the top-level collection of initialized `blocks`, `wires`, an optional `id`, and a `WorkflowConfig` governing execution limits [kirara_ai/workflow/core/workflow/base.py:8-18]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["WorkflowBuilder"] -->|"creates"| B["Node"]
    B -->|"wraps"| C["BlockSpec"]
    C -->|"instantiates"| D["Block"]
    E["Workflow"] -->|"contains"| D
    E -->|"contains"| F["Wire"]
    F -->|"connects"| D
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `kirara_ai/workflow/core/workflow/builder.py:33-84`, `kirara_ai/workflow/core/workflow/base.py:8-35`

---

## 2. WorkflowBuilder DSL and YAML Serialization

The `WorkflowBuilder` provides a fluent Domain Specific Language (DSL) for programmatic workflow creation, supporting chaining, parallel branching, conditional checks (`if_then`), and loops (`loop`) [kirara_ai/workflow/core/workflow/builder.py:95-174]().

### Fluent DSL Operations

| Method | Description |
| :--- | :--- |
| `use(block_spec, ...)` | Initializes the head node of the workflow graph [kirara_ai/workflow/core/workflow/builder.py:103]() |
| `chain(block_spec, ...)` | Appends a sequential node linked to the current context [kirara_ai/workflow/core/workflow/builder.py:104]() |
| `parallel([...])` | Registers multiple parallel execution branches [kirara_ai/workflow/core/workflow/builder.py:105]() |
| `if_then(condition)` / `else_then()` | Establishes conditional branching blocks [kirara_ai/workflow/core/workflow/builder.py:117-118]() |
| `loop(condition)` / `end_loop()` | Sets up iterative execution nodes [kirara_ai/workflow/core/workflow/builder.py:120-121]() |

### YAML Serialization & REST Mapping

Workflows serialize to and from YAML using `ruamel.yaml` via builder utilities and are exposed over the web management API using Pydantic models (`WorkflowDefinition`, `BlockInstance`, `Wire`) [kirara_ai/web/api/workflow/models.py:8-37]() [kirara_ai/web/api/workflow/routes.py:137-139]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    A["WorkflowBuilder"] -->|"serializes/deserializes"| B["ruamel.yaml"]
    C["WorkflowDefinition"] -->|"maps to"| A
    D["BlockInstance"] -->|"defines"| E["Node"]
    F["Wire"] -->|"maps to"| G["WireSpec"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `kirara_ai/workflow/core/workflow/builder.py:95-174`, `kirara_ai/web/api/workflow/models.py:8-37`, `kirara_ai/web/api/workflow/routes.py:137-139`

---

## 3. Workflow Registry

The `WorkflowRegistry` manages loaded workflow definitions across different group identifiers (`group_id:workflow_id`). It tracks file storage locations, registers `WorkflowBuilder` instances, and serves requests coming from the `WorkflowDispatcher` [kirara_ai/workflow/core/workflow/registry.py]() [kirara_ai/workflow/core/dispatch/dispatcher.py:24]().

- Path Resolution: `registry.get_workflow_path(group_id, workflow_id)` determines the YAML file system path [kirara_ai/web/api/workflow/routes.py:137]()
- Registration: Binds builder instances to full identifiers for execution and editing through Quart endpoints [kirara_ai/web/api/workflow/routes.py:142]()

Sources: `kirara_ai/workflow/core/workflow/registry.py`, `kirara_ai/workflow/core/dispatch/dispatcher.py:24`, `kirara_ai/web/api/workflow/routes.py:137-142`

---

## 4. Execution Engine Runtime and Type Safety

The `WorkflowExecutor` coordinates the asynchronous runtime execution of a `Workflow` [kirara_ai/workflow/core/execution/executor.py:18-40]().

### Execution Graph Construction and Type Compatibility

During initialization, `_build_execution_graph()` maps all workflow wires and validates input/output data types using the `BlockRegistry` type system [kirara_ai/workflow/core/execution/executor.py:41-68](). If a type mismatch occurs between a source output and target input, a `TypeError` is raised immediately:

```python
# Type validation snippet from kirara_ai/workflow/core/execution/executor.py
source_type = self.registry._type_system.get_type_name(source_output.data_type)
target_type = self.registry._type_system.get_type_name(target_input.data_type)

if not self.registry.is_type_compatible(source_type, target_type):
    raise TypeError(error_msg)
```
[kirara_ai/workflow/core/execution/executor.py:55-65]()

### Runtime Flow and Event Hooks

1. **Event Dispatch**: Posts `WorkflowExecutionBegin` on start and `WorkflowExecutionEnd` upon completion via the `EventBus` [kirara_ai/workflow/core/execution/executor.py:76-77, 92, 96]().
2. **Execution Timeout**: Enforces execution limits governed by `WorkflowConfig.max_execution_time` using `asyncio.timeout()` [kirara_ai/workflow/core/execution/executor.py:80-93]().
3. **Block Execution**: Runs blocking block logic inside a `ThreadPoolExecutor` while maintaining asynchronous control flow for special blocks like `ConditionBlock` and `LoopBlock` [kirara_ai/workflow/core/execution/executor.py:84, 105-110, 118, 146]().

Sources: `kirara_ai/workflow/core/execution/executor.py:18-153`

---

## 5. Exception Handling

The execution engine defines custom exceptions within `kirara_ai/workflow/core/execution/exceptions.py` to handle workflow faults cleanly [kirara_ai/workflow/core/execution/exceptions.py:1-5]():

- `BlockExecutionFailedException`: Raised when an individual block's `execute()` method fails during runtime [tests/workflow_executor/test_executor.py:66]() [kirara_ai/workflow/core/execution/exceptions.py:1-2]().
- `WorkflowExecutionTimeoutException`: Raised when execution exceeds `max_execution_time` constraints [kirara_ai/workflow/core/execution/executor.py:93]() [kirara_ai/workflow/core/execution/exceptions.py:4-5]().

These exceptions are caught and logged by the `WorkflowDispatcher`, ensuring messaging pipelines fail gracefully without crashing the core server [kirara_ai/workflow/core/dispatch/dispatcher.py:55-60]().

Sources: `kirara_ai/workflow/core/execution/exceptions.py:1-5`, `kirara_ai/workflow/core/dispatch/dispatcher.py:55-60`, `tests/workflow_executor/test_executor.py:66`

---

# Page: Built-in Blocks

# Built-In Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_review.yml](.github/workflows/pr_review.yml)
- [.github/workflows/project_check.yml](.github/workflows/project_check.yml)
- [data/workflows/chat/dsr_thinking.yaml](data/workflows/chat/dsr_thinking.yaml)
- [data/workflows/chat/normal_multimodal.yaml](data/workflows/chat/normal_multimodal.yaml)
- [data/workflows/chat/talk_break.yaml](data/workflows/chat/talk_break.yaml)
- [kirara_ai/__init__.py](kirara_ai/__init__.py)
- [kirara_ai/llm/format/message.py](kirara_ai/llm/format/message.py)
- [kirara_ai/media/metadata.py](kirara_ai/media/metadata.py)
- [kirara_ai/workflow/implementations/blocks/game/dice.py](kirara_ai/workflow/implementations/blocks/game/dice.py)
- [kirara_ai/workflow/implementations/blocks/im/messages.py](kirara_ai/workflow/implementations/blocks/im/messages.py)
- [kirara_ai/workflow/implementations/blocks/im/user_profile.py](kirara_ai/workflow/implementations/blocks/im/user_profile.py)
- [kirara_ai/workflow/implementations/blocks/llm/chat.py](kirara_ai/workflow/implementations/blocks/llm/chat.py)
- [kirara_ai/workflow/implementations/blocks/system/basic.py](kirara_ai/workflow/implementations/blocks/system/basic.py)
- [kirara_ai/workflow/implementations/blocks/system_blocks.py](kirara_ai/workflow/implementations/blocks/system_blocks.py)
- [kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py](kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py)
- [kirara_ai/workflow/implementations/factories/default_factory.py](kirara_ai/workflow/implementations/factories/default_factory.py)

</details>



This page catalogs the bundled workflow blocks available within the `kirara-ai` system (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:20-79]()`). Built-in blocks provide the primary primitives for constructing conversational bots, handling instant messaging payloads, interacting with LLM providers, manipulating short-term memory, managing execution variables, running utility code, and executing games or system diagnostics.

---

## 1. LLM Chat and Tool Blocks

The LLM block family translates raw IM messages and contextual histories into structured chat request objects, executes model completion calls through backends, and converts model outputs back into messaging elements.

### Key LLM Classes
- **`ChatMessageConstructor`**: Assembles a list of `LLMChatMessage` objects (`[kirara_ai/workflow/implementations/blocks/llm/chat.py:26-126]()`). It substitutes template variables (e.g., `{current_date_time}`, `{user_name}`, `{user_msg}`) into system and user prompt formats, attaches image payloads from `IMMessage.images`, and aggregates historical dialog memories.
- **`ChatCompletion`**: Resolves an active LLM provider via `LLMManager` (`[kirara_ai/workflow/implementations/blocks/llm/chat.py:129-170]()`), constructs an `LLMChatRequest`, and invokes synchronous or asynchronous model inference.
- **`ChatResponseConverter`**: Translates an `LLMChatResponse` back into an `IMMessage` structure for downstream dispatching (`[kirara_ai/workflow/implementations/blocks/llm/chat.py:172-181]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ChatMessageConstructorBlock"] --> B["ChatCompletionBlock"]
        B --> C["ChatResponseConverterBlock"]
    end
    subgraph "Code Entity Space"
        D["kirara_ai/workflow/implementations/blocks/llm/chat.py:ChatMessageConstructor"] --> E["kirara_ai/workflow/implementations/blocks/llm/chat.py:ChatCompletion"]
        E --> F["kirara_ai/workflow/implementations/blocks/llm/chat.py:ChatResponseConverter"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Mapping LLM Workflow Concept Names to Python Implementation Classes*

Sources: `[kirara_ai/workflow/implementations/blocks/llm/chat.py:26-181]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:43-61]()`

---

## 2. IM Message and User Profile Blocks

Instant Messaging (IM) blocks integrate platform adapters into workflows, allowing message acquisition, platform routing, editing state toggles, and metadata/profile lookups.

### Key IM Classes
- **`GetIMMessage`**: Injects the active `IMMessage` and its associated `ChatSender` from the scoped dependency container (`[kirara_ai/workflow/implementations/blocks/im/messages.py:15-28]()`).
- **`SendIMMessage`**: Dispatches an `IMMessage` to a target `ChatSender` via an resolved `IMAdapter` instance (`[kirara_ai/workflow/implementations/blocks/im/messages.py:30-65]()`).
- **`QueryUserProfileBlock`**: Fetches user profile data (`UserProfile`) using platforms supporting the `UserProfileAdapter` protocol (`[kirara_ai/workflow/implementations/blocks/im/user_profile.py:12-42]()`).
- **`ToggleEditState`**: Signals typing or editing indicators on supported IM chat channels (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:34]()`).

Sources: `[kirara_ai/workflow/implementations/blocks/im/messages.py:1-113]()`, `[kirara_ai/workflow/implementations/blocks/im/user_profile.py:1-42]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:30-42]()`

---

## 3. Memory and Variable Blocks

Workflows manage conversation context and state via memory retention blocks and general variable store/retrieve nodes.

### Key Memory & Variable Classes
- **`ChatMemoryQuery` / `ChatMemoryStore`**: Retrieve and persist dialogue histories across scopes (e.g., group or private scopes) (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:44,59]()`).
- **`ClearMemory`**: Flushes conversational memory records for a given session (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:76]()`).
- **`SetVariableBlock` / `GetVariableBlock`**: Store and fetch arbitrary typed values within the `WorkflowExecutor` scope (`[kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py:11-48]()`).

Sources: `[kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py:1-48]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:44-76]()`

---

## 4. System, Help, and Game Blocks

Utility blocks handle text transformations, custom sandboxed code execution, built-in games (dice, gacha simulations), and dynamic help generation.

### Key System & Game Classes
- **`TextBlock` / `TextConcatBlock` / `TextReplaceBlock` / `TextExtractByRegexBlock`**: Manipulate strings and parse tokens using regular expressions (`[kirara_ai/workflow/implementations/blocks/system/basic.py:10-76]()`).
- **`CodeBlock`**: Dynamically executes arbitrary user-defined Python code snippets by evaluating an `execute(**kwargs)` function inside a controlled scope (`[kirara_ai/workflow/implementations/blocks/system/basic.py:87-139]()`).
- **`DiceRoll` / `GachaSimulator`**: Provide interactive game simulations (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:71-72]()`).
- **`GenerateHelp`**: Compiles workflow command documentation and help instructions (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:75]()`).

Sources: `[kirara_ai/workflow/implementations/blocks/system/basic.py:1-139]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:70-79]()`

---

## 5. Default Workflow Factories and YAML Presets

Workflows can be declared via Python builder factories or serialized YAML templates. The `DefaultWorkflowFactory` provides a production-ready conversational pipeline setup out-of-the-box (`[kirara_ai/workflow/implementations/factories/default_factory.py:11-123]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        WFactory["DefaultWorkflowFactory"] --> WBuilder["WorkflowBuilder DSL"]
        YAMLFile["dsr_thinking.yaml"] --> YAMLParser["Workflow Parser"]
    end
    subgraph "Code Entity Space"
        CP1["kirara_ai/workflow/implementations/factories/default_factory.py:DefaultWorkflowFactory"] --> CP2["kirara_ai/workflow/core/workflow/builder.py:WorkflowBuilder"]
        CP2 --> CP3["kirara_ai/workflow/core/execution/executor.WorkflowExecutor"]
    end
    WFactory -.-> CP1
    WBuilder -.-> CP2
    YAMLParser -.-> CP3
```
*Diagram 2: Bridging Workflow Factories and DSL Builders to Execution Runtime Code Entities*

### Workflow Definition Example
Complex behavioral workflows, such as DeepSeek thought-tag filtering (`[data/workflows/chat/dsr_thinking.yaml:1-164]()`), wire together `get_message`, `query_memory`, `ChatMessageConstructor`, `chat_completion`, regex extraction (`text_extract_by_regex_block`), and message splitting (`text_to_im_message`) to clean reasoning artifacts before posting back to the IM adapter.

Sources: `[data/workflows/chat/dsr_thinking.yaml:1-164]()`, `[kirara_ai/workflow/implementations/factories/default_factory.py:11-123]()`

---

# Page: Dispatch Rules

# Dispatch Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/logger.py](kirara_ai/logger.py)
- [kirara_ai/workflow/core/dispatch/__init__.py](kirara_ai/workflow/core/dispatch/__init__.py)
- [kirara_ai/workflow/core/dispatch/dispatcher.py](kirara_ai/workflow/core/dispatch/dispatcher.py)
- [kirara_ai/workflow/core/dispatch/exceptions.py](kirara_ai/workflow/core/dispatch/exceptions.py)
- [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py](kirara_ai/workflow/core/dispatch/models/dispatch_rules.py)
- [kirara_ai/workflow/core/dispatch/registry.py](kirara_ai/workflow/core/dispatch/registry.py)
- [kirara_ai/workflow/core/dispatch/rules/base.py](kirara_ai/workflow/core/dispatch/rules/base.py)
- [kirara_ai/workflow/core/dispatch/rules/sender_rules.py](kirara_ai/workflow/core/dispatch/rules/sender_rules.py)
- [kirara_ai/workflow/core/dispatch/rules/system_rules.py](kirara_ai/workflow/core/dispatch/rules/system_rules.py)
- [kirara_ai/workflow/core/execution/executor.py](kirara_ai/workflow/core/execution/executor.py)

</details>



This page documents the dispatching subsystem in `kirara-ai`, which is responsible for routing incoming instant messaging (IM) messages from various platforms to the appropriate automation workflows.

---

## 1. Purpose and Scope
The dispatch system acts as the bridge between the IM adapter layer (`kirara_ai.im`) and the workflow execution engine (`kirara_ai.workflow`). When a message arrives from Telegram, WeChat, QQ, or another supported IM source, the dispatcher evaluates registered rules against the message context, metadata, and system states. Once a matching rule is found, the associated workflow is instantiated and executed via the `WorkflowExecutor`.

Sources:
- `kirara_ai/workflow/core/dispatch/dispatcher.py:16-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]()

---

## 2. Architecture and Data Flow
The message dispatch workflow involves the `WorkflowDispatcher`, `DispatchRuleRegistry`, `CombinedDispatchRule`, and a scoped IoC container. 

### Data Flow Diagram

```mermaid
graph TD
    A["IMAdapter"] -->|IMMessage| B["WorkflowDispatcher.dispatch"]
    B -->|Creates| C["ScopedContainer"]
    C -->|Queries active rules| D["DispatchRuleRegistry"]
    D -->|Returns sorted active rules| E["CombinedDispatchRule.match"]
    E -->|Evaluates conditions| F{"Match Successful?"}
    F -->|Yes| G["CombinedDispatchRule.get_workflow"]
    G -->|Returns Workflow| H["WorkflowExecutor.run"]
    F -->|No| I["Next Rule"]
```
Sources:
- `kirara_ai/workflow/core/dispatch/dispatcher.py:32-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]()
- `kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:34-86` [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]()

---

## 3. Core Components

### 3.1 WorkflowDispatcher
`WorkflowDispatcher` is defined in `kirara_ai/workflow/core/dispatch/dispatcher.py`. It is responsible for orchestrating the matching process and handling execution scoping.

- **`__init__(self, container: DependencyContainer)`**: Resolves `WorkflowRegistry` and `DispatchRuleRegistry` from the dependency container `kirara_ai/workflow/core/dispatch/dispatcher.py:19-26` [kirara_ai/workflow/core/dispatch/dispatcher.py]().
- **`dispatch(self, source: IMAdapter, message: IMMessage)`**: Creates a scoped container, injects the `IMAdapter` and `IMMessage`, fetches active rules sorted by priority, evaluates matches, and triggers workflow execution upon success `kirara_ai/workflow/core/dispatch/dispatcher.py:32-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]().

Sources:
- `kirara_ai/workflow/core/dispatch/dispatcher.py:16-62` [kirara_ai/workflow/core/dispatch/dispatcher.py]()

### 3.2 DispatchRuleRegistry
`DispatchRuleRegistry` manages the storage, file persistence, and lifecycle states of dispatch rules.

- **Storage Path**: Rules are stored under `data/dispatch_rules` as YAML files (`kirara_ai/workflow/core/dispatch/registry.py:25`) [kirara_ai/workflow/core/dispatch/registry.py]().
- **Active Rules Selection**: `get_active_rules()` filters enabled rules and sorts them descending by their `priority` integer property (`kirara_ai/workflow/core/dispatch/registry.py:42-46`) [kirara_ai/workflow/core/dispatch/registry.py]().
- **Backward Compatibility**: Supports automatic conversion of legacy flat rule definitions into the modern `CombinedDispatchRule` structure via `_convert_old_rule()` (`kirara_ai/workflow/core/dispatch/registry.py:89-115`) [kirara_ai/workflow/core/dispatch/registry.py]().

Sources:
- `kirara_ai/workflow/core/dispatch/registry.py:17-184` [kirara_ai/workflow/core/dispatch/registry.py]()

---

## 4. Rule Models and Structure

Rules are structured hierarchically using Pydantic models in `kirara_ai.workflow.core.dispatch.models.dispatch_rules`:

- **`SimpleDispatchRule`**: Represents an individual atomic condition type and its config mapping (`kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:13-17`) [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]().
- **`RuleGroup`**: Contains a list of `SimpleDispatchRule` objects combined with a logical operator (`"and"` or `"or"`, defaulting to `"or"`) (`kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:18-22`) [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]().
- **`CombinedDispatchRule`**: The top-level entity containing rule metadata (`rule_id`, `name`, `priority`, `enabled`) and a collection of `rule_groups` connected by an implicit `AND` relation (`kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:23-86`) [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]().

### Rule Evaluation Logic

```mermaid
graph TD
    A["CombinedDispatchRule.match"] -->|Check enabled| B{"Is Enabled?"}
    B -->|No| C["Return False"]
    B -->|Yes| D["Iterate rule_groups (AND)"]
    D -->|For each group| E["Evaluate group.rules"]
    E -->|Apply operator: AND / OR| F{"Group Matched?"}
    F -->|No| G["Return False"]
    F -->|Yes| H["Next Group"]
    H -->|All groups pass| I["Return True"]
```
Sources:
- `kirara_ai/workflow/core/dispatch/models/dispatch_rules.py:23-86` [kirara_ai/workflow/core/dispatch/models/dispatch_rules.py]()

---

## 5. Built-in Rule Types

All rule types inherit from the abstract base class `DispatchRule` (`kirara_ai.workflow.core.dispatch.rules.base.DispatchRule`) and are registered via `DispatchRule.register_rule_type()` (`kirara_ai/workflow/core/dispatch/registry.py:175-184`) [kirara_ai/workflow/core/dispatch/registry.py]().

| Category | Rule Class Name | Type Identifier (`type_name`) | Description | Source File |
| :--- | :--- | :--- | :--- | :--- |
| **Message** | `RegexMatchRule` | `regex` | Matches message text against a regular expression pattern. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Message** | `PrefixMatchRule` | `prefix` | Checks if the message content starts with a specified prefix. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Message** | `KeywordMatchRule` | `keyword` | Determines if specific keywords appear within the message text. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Message** | `BotMentionMatchRule` | `mention` | Verifies whether the bot identifier was mentioned in the message. | `kirara_ai/workflow/core/dispatch/rules/message_rules.py` |
| **Sender** | `ChatSenderMatchRule` | `sender` | Filters messages by specific user ID or group chat ID. | `kirara_ai/workflow/core/dispatch/rules/sender_rules.py` |
| **Sender** | `ChatSenderMismatchRule`| `sender_mismatch` | Ensures the message sender is *not* a specific user or group. | `kirara_ai/workflow/core/dispatch/rules/sender_rules.py` |
| **Sender** | `ChatTypeMatchRule` | `chat_type` | Matches the interaction scope (e.g., `"私聊"` / private or `"群聊"` / group). | `kirara_ai/workflow/core/dispatch/rules/sender_rules.py` |
| **System** | `RandomChanceMatchRule` | `random` | Evaluates a random probability percentage (`0` to `100`). | `kirara_ai/workflow/core/dispatch/rules/system_rules.py` |
| **System** | `IMInstanceMatchRule` | `im_instance` | Restricts triggering to messages originating from a named IM adapter instance. | `kirara_ai/workflow/core/dispatch/rules/system_rules.py` |
| **System** | `FallbackMatchRule` | `fallback` | Always matches (`priority = 0`), acting as a default catch-all rule. | `kirara_ai/workflow/core/dispatch/rules/system_rules.py` |

Sources:
- `kirara_ai/workflow/core/dispatch/rules/base.py:15-68` [kirara_ai/workflow/core/dispatch/rules/base.py]()
- `kirara_ai/workflow/core/dispatch/rules/sender_rules.py:20-127` [kirara_ai/workflow/core/dispatch/rules/sender_rules.py]()
- `kirara_ai/workflow/core/dispatch/rules/system_rules.py:20-90` [kirara_ai/workflow/core/dispatch/rules/system_rules.py]()
- `kirara_ai/workflow/core/dispatch/registry.py:175-184` [kirara_ai/workflow/core/dispatch/registry.py]()

---

## 6. Exceptions

When a dispatch rule matches but the targeted workflow cannot be resolved, a `WorkflowNotFoundException` is raised (`kirara_ai/workflow/core/dispatch/exceptions.py:1-6`) [kirara_ai/workflow/core/dispatch/exceptions.py](). Timeout errors during execution are caught and wrapped by `WorkflowExecutionTimeoutException` from the workflow execution layer (`kirara_ai/workflow/core/dispatch/dispatcher.py:55-57`) [kirara_ai/workflow/core/dispatch/dispatcher.py]().

Sources:
- `kirara_ai/workflow/core/dispatch/exceptions.py:1-6` [kirara_ai/workflow/core/dispatch/exceptions.py]()
- `kirara_ai/workflow/core/dispatch/dispatcher.py:55-57` [kirara_ai/workflow/core/dispatch/dispatcher.py]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/media/manager.py](kirara_ai/media/manager.py)
- [kirara_ai/memory/composes/__init__.py](kirara_ai/memory/composes/__init__.py)
- [kirara_ai/memory/composes/base.py](kirara_ai/memory/composes/base.py)
- [kirara_ai/memory/composes/builtin_composes.py](kirara_ai/memory/composes/builtin_composes.py)
- [kirara_ai/memory/composes/composer_strategy.py](kirara_ai/memory/composes/composer_strategy.py)
- [kirara_ai/memory/memory_manager.py](kirara_ai/memory/memory_manager.py)
- [kirara_ai/memory/persistences/redis_persistence.py](kirara_ai/memory/persistences/redis_persistence.py)
- [kirara_ai/memory/registry.py](kirara_ai/memory/registry.py)
- [tests/memory/test_composer_decomposer.py](tests/memory/test_composer_decomposer.py)
- [tests/memory/test_persistence.py](tests/memory/test_persistence.py)
- [tests/memory/test_scope.py](tests/memory/test_scope.py)

</details>



The Memory System manages conversational memory for the `kirara-ai` chatbot framework, providing storage, retrieval, and transformation of chat messages across different contexts and scopes (`[kirara_ai/memory/memory_manager.py:19-20]()`). It handles conversions between message formats (`IMMessage`, `LLMChatMessage`, etc.) and maintains persistent history via `FileMemoryPersistence` and `RedisMemoryPersistence` (`[kirara_ai/memory/memory_manager.py:53-58]()`).

---

## Architecture Overview

The memory system uses composers and decomposers for message transformation, a registry pattern for component management (`[kirara_ai/memory/registry.py:9-27]()`), and pluggable persistence backends (`[kirara_ai/memory/memory_manager.py:49-62]()`).

### Core Memory Flow

```mermaid
flowchart TD
    IMMessage["IMMessage"] --> Composer["DefaultMemoryComposer"]
    LLMChatMessage["LLMChatMessage"] --> Composer
    StringMsg["str"] --> Composer
    
    Composer --> MemoryEntry["MemoryEntry"]
    MemoryEntry --> MemoryManager["MemoryManager.store"]
    MemoryManager --> Persistence["AsyncMemoryPersistence"]
    
    MemoryManager --> Decomposer["DefaultMemoryDecomposer"]
    Decomposer --> IMMessage2["IMMessage"]
    Decomposer --> LLMChatMessage2["LLMChatMessage"]
    
    subgraph "Code Entity Space"
        Composer
        Decomposer
        MemoryManager
        Persistence
    end
    
    subgraph "Natural Language Space"
        IMMessage
        LLMChatMessage
        MemoryEntry
    end
```
Sources: `[kirara_ai/memory/composes/base.py:11-12]()`, `[kirara_ai/memory/memory_manager.py:19-29]()`, `[kirara_ai/memory/registry.py:29-56]()`

### Component Relationships

```mermaid
classDiagram
    class MemoryManager {
        +store(scope, entry, extra_identifier)
        +query(scope, sender, extra_identifier)
        +clear_memory(scope, sender)
        +shutdown()
        -memories: Dict[str, List[MemoryEntry]]
        -persistence: MemoryPersistence
    }
    
    class MemoryComposer {
        <<abstract>>
        +compose(sender, message) MemoryEntry
    }
    
    class MemoryDecomposer {
        <<abstract>>
        +decompose(entries) List[ComposableMessageType]
    }
    
    class DefaultMemoryComposer {
        -processor_factory: ProcessorFactory
        +compose(sender, message) MemoryEntry
    }
    
    class DefaultMemoryDecomposer {
        -strategy: DefaultDecomposerStrategy
        +decompose(entries) List[ComposableMessageType]
    }
    
    class MultiElementDecomposer {
        -strategy: MultiElementDecomposerStrategy
        +decompose(entries) List[ComposableMessageType]
    }
    
    class ComposerRegistry {
        +get_composer(name) MemoryComposer
        +register(name, cls)
    }
    
    class DecomposerRegistry {
        +get_decomposer(name) MemoryDecomposer
        +register(name, cls)
    }
    
    MemoryManager --> ComposerRegistry
    MemoryManager --> DecomposerRegistry
    ComposerRegistry --> MemoryComposer
    DecomposerRegistry --> MemoryDecomposer
    MemoryComposer <|-- DefaultMemoryComposer
    MemoryDecomposer <|-- DefaultMemoryDecomposer
    MemoryDecomposer <|-- MultiElementDecomposer
```
Sources: `[kirara_ai/memory/memory_manager.py:19-75]()`, `[kirara_ai/memory/composes/base.py:15-39]()`, `[kirara_ai/memory/composes/builtin_composes.py:16-94]()`, `[kirara_ai/memory/registry.py:39-56]()`

---

## Message Composition and Decomposition

The system transforms messages between different formats using `MemoryComposer` and `MemoryDecomposer` implementations (`[kirara_ai/memory/composes/base.py:15-35]()`).

### Composition Process

`DefaultMemoryComposer` converts incoming messages into `MemoryEntry` structures using `ProcessorFactory` and specific `MessageProcessor` strategies (`[kirara_ai/memory/composes/builtin_composes.py:16-56]`, `[kirara_ai/memory/composes/composer_strategy.py:179-192]()`):

| Message Type | Processor Class | Context Data Collected |
|--------------|-----------------|------------------------|
| `TextMessage` | `TextMessageProcessor` | `None` (`[kirara_ai/memory/composes/composer_strategy.py:31-35]`) |
| `MediaMessage` | `MediaMessageProcessor` | `media_ids` (`[kirara_ai/memory/composes/composer_strategy.py:38-47]`) |
| `LLMChatTextContent` | `LLMChatTextContentProcessor` | `None` (`[kirara_ai/memory/composes/composer_strategy.py:50-54]`) |
| `LLMChatImageContent` | `LLMChatImageContentProcessor` | `media_ids` (`[kirara_ai/memory/composes/composer_strategy.py:57-69]`) |
| `LLMToolCallContent` | `LLMToolCallContentProcessor` | `tool_calls` (`[kirara_ai/memory/composes/composer_strategy.py:72-83]`) |
| `LLMToolResultContent` | `LLMToolResultContentProcessor` | `tool_results`, `media_ids` (`[kirara_ai/memory/composes/composer_strategy.py:86-119]`) |

Sources: `[kirara_ai/memory/composes/builtin_composes.py:20-56]()`, `[kirara_ai/memory/composes/composer_strategy.py:20-192]()`

### Decomposition Strategies

- **`DefaultMemoryDecomposer`**: Delegates to `DefaultDecomposerStrategy` to parse entries into plain string lines (`[kirara_ai/memory/composes/builtin_composes.py:59-75]()`).
- **`MultiElementDecomposer`**: Delegates to `MultiElementDecomposerStrategy` to reconstruct rich message structures like `LLMChatMessage` and `IMMessage` (`[kirara_ai/memory/composes/builtin_composes.py:77-94]()`).

Sources: `[kirara_ai/memory/composes/builtin_composes.py:59-94]()`

---

## Memory Scopes and Persistence

### Scope Isolation

Scopes determine how conversation identifiers are resolved via `MemoryScope.get_scope_key()` and whether messages intersect via `MemoryScope.is_in_scope()` (`[tests/memory/test_scope.py:42-129]()`):
- `MemberScope`: Isolated per user within a specific group or chat (`[tests/memory/test_scope.py:42-81]()`).
- `GroupScope`: Isolated per group chat channel (`[tests/memory/test_scope.py:83-116]()`).
- `GlobalScope`: Shared globally across all users and chats (`[tests/memory/test_scope.py:118-129]()`).

### Persistence Backends

`MemoryManager._init_persistence()` initializes backend storage based on `GlobalConfig`:
- **File Backend**: `FileMemoryPersistence` reads and writes JSON files inside `storage_dir` (`[kirara_ai/memory/memory_manager.py:53-55]`, `[tests/memory/test_persistence.py:78-103]()`).
- **Redis Backend**: `RedisMemoryPersistence` serializes and stores conversation entries via `redis-py` (`[kirara_ai/memory/memory_manager.py:56-58]`, `[tests/memory/test_persistence.py:105-150]()`).
- **Async Wrapper**: Wrapped via `AsyncMemoryPersistence` for non-blocking I/O (`[kirara_ai/memory/memory_manager.py:62]()`).

Sources: `[kirara_ai/memory/memory_manager.py:49-62]()`, `[tests/memory/test_scope.py:42-129]()`, `[tests/memory/test_persistence.py:78-150]()`

---

## Registry System

`MemoryManager` instantiates and registers component registries during startup (`[kirara_ai/memory/memory_manager.py:31-38]()`):

```mermaid
flowchart TD
    MemoryManager["MemoryManager"] --> ScopeReg["ScopeRegistry"]
    MemoryManager --> ComposerReg["ComposerRegistry"]
    MemoryManager --> DecomposerReg["DecomposerRegistry"]
    
    ScopeReg --> MemberScope["MemberScope"]
    ScopeReg --> GroupScope["GroupScope"]
    ScopeReg --> GlobalScope["GlobalScope"]
    
    ComposerReg --> DefaultComposer["DefaultMemoryComposer"]
    
    DecomposerReg --> DefaultDecomposer["DefaultMemoryDecomposer"]
    DecomposerReg --> MultiDecomposer["MultiElementDecomposer"]
    
    subgraph "Registry Classes"
        ScopeReg
        ComposerReg
        DecomposerReg
    end
    
    subgraph "Implementations"
        MemberScope
        GroupScope
        GlobalScope
        DefaultComposer
        DefaultDecomposer
        MultiDecomposer
    end
```
Sources: `[kirara_ai/memory/memory_manager.py:31-38]`, `[kirara_ai/memory/registry.py:9-56]()`

---

## Media Reference Management

`MemoryManager` implements `MediaReferenceProvider` to coordinate media asset lifecycles via `MediaCarrierService` (`[kirara_ai/media/manager.py:25]()`, `[kirara_ai/memory/memory_manager.py:19]()`):
1. **Reference Registration**: When storing a `MemoryEntry`, `_register_media_reference()` registers any internal `_media_ids` with `MediaCarrierService` (`[kirara_ai/memory/memory_manager.py:154-159]()`).
2. **Pruning & Unreferencing**: When entries exceed `max_entries`, `_remove_media_references()` unbinds references for expired entries not present in retained history (`[kirara_ai/memory/memory_manager.py:160-169]()`).

Sources: `[kirara_ai/memory/memory_manager.py:154-169]()`, `[kirara_ai/media/manager.py:25]()`

---

# Page: Tracing and Observability

# Tracing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/database/__init__.py](kirara_ai/database/__init__.py)
- [kirara_ai/events/event_bus.py](kirara_ai/events/event_bus.py)
- [kirara_ai/events/im.py](kirara_ai/events/im.py)
- [kirara_ai/events/llm.py](kirara_ai/events/llm.py)
- [kirara_ai/events/tracing/__init__.py](kirara_ai/events/tracing/__init__.py)
- [kirara_ai/events/tracing/base.py](kirara_ai/events/tracing/base.py)
- [kirara_ai/events/tracing/llm.py](kirara_ai/events/tracing/llm.py)
- [kirara_ai/llm/llm_registry.py](kirara_ai/llm/llm_registry.py)
- [kirara_ai/tracing/core.py](kirara_ai/tracing/core.py)
- [kirara_ai/tracing/llm_tracer.py](kirara_ai/tracing/llm_tracer.py)
- [kirara_ai/tracing/manager.py](kirara_ai/tracing/manager.py)
- [kirara_ai/tracing/models.py](kirara_ai/tracing/models.py)
- [kirara_ai/web/api/tracing/routes.py](kirara_ai/web/api/tracing/routes.py)
- [kirara_ai/workflow/core/workflow/registry.py](kirara_ai/workflow/core/workflow/registry.py)
- [tests/tracing/test_base.py](tests/tracing/test_base.py)
- [tests/tracing/test_manager.py](tests/tracing/test_manager.py)

</details>



## Purpose and Scope
The tracing and observability subsystem in `kirara-ai` captures, records, persists, and broadcasts operational telemetry—principally focused on Large Language Model (LLM) requests, prompt/completion payloads, token utilization, latency metrics, and execution states. It decouples telemetry producers from storage via the event bus (`EventBus`), manages lifecycle persistence via SQLAlchemy models, and exposes diagnostic data through a REST and WebSocket API.

Sources: `[kirara_ai/tracing/core.py:1-209]()`, `[kirara_ai/tracing/manager.py:1-95]()`, `[kirara_ai/tracing/llm_tracer.py:1-190]()`

---

## 1. Core Tracing Abstractions (`kirara_ai/tracing/core.py`)

The tracing subsystem is built upon abstract base classes that establish common data structures for trace entities and state management.

### `TraceRecord` and `generate_trace_id`
`TraceRecord` is an abstract SQLAlchemy declarative base `[kirara_ai/tracing/core.py:19-40]()` that defines common telemetry fields across all trace types:
- `trace_id`: A unique string identifier (`String(64)`) generated via `generate_trace_id()` (`uuid.uuid4()`) `[kirara_ai/tracing/core.py:24]()`, `[kirara_ai/tracing/core.py:42-44]()`.
- `status`: Execution state defaulting to `"pending"` (`String(20)`) `[kirara_ai/tracing/core.py:25]()`.
- `request_time`: Timestamp marking the start of the traced operation (`DateTime`) `[kirara_ai/tracing/core.py:27]()`.

Concrete subclasses must implement `update_from_event()`, `to_dict()`, and `to_detail_dict()` `[kirara_ai/tracing/core.py:29-40]()`.

### `TracerBase[R]`
`TracerBase` is a generic base class parameterized by a `TraceRecord` subclass `[kirara_ai/tracing/core.py:51-68]()`. It coordinates:
- **Event Handler Registration**: Enforces implementation of `_register_event_handlers()` and `_unregister_event_handlers()` `[kirara_ai/tracing/core.py:91-97]()`.
- **Database Operations**: Provides standardized CRUD helpers (`get_traces`, `get_recent_traces`, `get_trace_by_id`, `save_trace_record`, `update_trace_record`) utilizing `DatabaseManager` sessions `[kirara_ai/tracing/core.py:99-180]()`.
- **WebSocket Client Streaming**: Manages active asynchronous queues (`_ws_queues`) for broadcasting trace updates to connected WebUI dashboard clients (`register_ws_client`, `unregister_ws_client`, `broadcast_ws_message`) `[kirara_ai/tracing/core.py:182-209]()`.

Sources: `[kirara_ai/tracing/core.py:1-209]()`

---

## 2. Tracing Manager (`kirara_ai/tracing/manager.py`)

`TracingManager` acts as the central registry and coordinator for all diagnostic tracers in the application `[kirara_ai/tracing/manager.py:14-15]()`.

### Key Methods and Responsibilities
- **Dependency Injection**: Injected with `DependencyContainer`, `DatabaseManager`, and `EventBus` `[kirara_ai/tracing/manager.py:17-21()()`.
- **Lifecycle Management**: The `initialize()` method iterates over registered tracers, calling their respective `initialize()` hooks; `shutdown()` tears them down cleanly `[kirara_ai/tracing/manager.py:25-45]()`.
- **Tracer Registry**: `register_tracer()` maps string identifiers (e.g., `"llm"`) to `TracerBase` instances, preventing duplicate registrations `[kirara_ai/tracing/manager.py:46-51]()`.
- **WebSocket Multiplexing**: Proxies client subscription requests (`register_ws_client`, `unregister_ws_client`) to specific named tracers `[kirara_ai/tracing/manager.py:68-80]()`.

Sources: `[kirara_ai/tracing/manager.py:1-95]()`

---

## 3. LLM Tracer Implementation (`kirara_ai/tracing/llm_tracer.py` & `models.py`)

### `LLMRequestTrace` Model
The database representation for LLM requests is defined by `LLMRequestTrace` (`llm_request_traces` table) `[kirara_ai/tracing/models.py:11-45]()`:
- Tracks model identifiers (`model_id`), backend provider names (`backend_name`), execution durations (`duration`), and token counts (`prompt_tokens`, `completion_tokens`, `total_tokens`, `cached_tokens`) `[kirara_ai/tracing/models.py:17-34]()`.
- Serializes full request and response structures into `request_json` and `response_json` text columns, exposed via Python properties with automatic JSON conversion `[kirara_ai/tracing/models.py:27-28](), [kirara_ai/tracing/models.py:108-128]()`.
- Defines compound indexes (`idx_request_model`, `idx_backend_time`, `idx_status_time`) to optimize filtered queries `[kirara_ai/tracing/models.py:41-45]()`.

### `LLMTracer` Logic
`LLMTracer` extends `TracerBase[LLMRequestTrace]` with `name = "llm"` `[kirara_ai/tracing/llm_tracer.py:37-41]`:
- **Startup Cleanup (`initialize`)**: On startup, calls `_mark_pending_as_failed()` to transition orphaned `"pending"` traces to `"failed"`, and `_clean_old_traces(days=30)` to purge historical records older than 30 days `[kirara_ai/tracing/llm_tracer.py:48-80]()`.
- **Event Binding**: Listens to `LLMRequestStartEvent`, `LLMRequestCompleteEvent`, and `LLMRequestFailEvent` on the `EventBus` `[kirara_ai/tracing/llm_tracer.py:82-92]()`.
- **Privacy Masking**: If `GlobalConfig.tracing.llm_tracing_content` is disabled, replaces request message contents with `UNRECORD_REQUEST` placeholders (`*** 内容未记录 ***`) `[kirara_ai/tracing/llm_tracer.py:173-175]()`.
- **Real-time Broadcast**: Upon receiving request starts, completions, or failures, persists the record to the database and immediately pushes WebSocket payloads (`broadcast_ws_message`) to connected frontends `[kirara_ai/tracing/llm_tracer.py:183-187]()`.

Sources: `[kirara_ai/tracing/llm_tracer.py:1-190](), [kirara_ai/tracing/models.py:1-128]()`

---

## 4. Tracing REST API and WebSocket Streaming (`kirara_ai/web/api/tracing/routes.py`)

The Quart Blueprint `tracing_bp` exposes endpoints under `/api/tracing` for management consoles and debugging dashboards `[kirara_ai/web/api/tracing/routes.py:14-16]()`.

### Endpoints Table

| Route | Method | Handler Function | Description |
| :--- | :--- | :--- | :--- |
| `/api/tracing/types` | `GET` | `get_trace_types()` | Returns all available tracer identifiers registered in `TracingManager` `[kirara_ai/tracing/routes.py:19-28]()`. |
| `/api/tracing/llm/traces` | `POST` | `get_llm_traces()` | Queries paginated LLM trace records with filters (`model_id`, `backend_name`, `status`) `[kirara_ai/tracing/routes.py:31-72]()`. |
| `/api/tracing/llm/detail/<trace_id>` | `GET` | `get_llm_trace_detail()` | Fetches detailed request/response payload dictionary for a specific trace `[kirara_ai/tracing/routes.py:75-90]()`. |
| `/api/tracing/llm/statistics` | `GET` | `get_llm_statistics()` | Aggregated token and latency statistics for LLM calls `[kirara_ai/tracing/routes.py:93-105]()`. |
| `/api/tracing/ws` | `WEBSOCKET` | `tracing_ws()` | Live WebSocket stream requiring authentication (`AuthService`) and subscription commands (`action: subscribe`) `[kirara_ai/tracing/routes.py:108-179]()`. |

Sources: `[kirara_ai/web/api/tracing/routes.py:1-178]()`

---

## 5. Architectural Diagrams

### Diagram 1: Tracing Subsystem Architecture (Natural Language to Code Space)

Title: Tracing Subsystem Component Architecture

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Client_Dashboard["WebUI Management Console"]
        LLM_Execution["LLM Provider Call"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        API_Route["Quart Blueprint: kirara_ai/web/api/tracing/routes.py"]
        Tracing_Mgr["TracingManager: kirara_ai/tracing/manager.py"]
        Event_Bus["EventBus: kirara_ai/events/event_bus.py"]
        LLM_Tracer["LLMTracer: kirara_ai/tracing/llm_tracer.py"]
        Trace_Model["LLMRequestTrace: kirara_ai/tracing/models.py"]
        DB_Mgr["DatabaseManager: kirara_ai/database/manager.py"]
    end

    Client_Dashboard -->|"GET/POST /api/tracing/*"| API_Route
    Client_Dashboard -->|"WS /api/tracing/ws"| API_Route
    LLM_Execution -->|"Publish LLMRequestStartEvent"| Event_Bus
    Event_Bus -->|"Dispatch Event"| LLM_Tracer
    API_Route -->|"Resolve Tracers"| Tracing_Mgr
    LLM_Tracer -->|"Persist Record"| Trace_Model
    Trace_Model -->|"Execute SQL Session"| DB_Mgr

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef space fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Natural_Language_Space,Code_Entity_Space space;
```

Sources: `[kirara_ai/tracing/core.py:1-209]()`, `[kirara_ai/tracing/manager.py:1-95]()`, `[kirara_ai/tracing/llm_tracer.py:1-190](), [kirara_ai/web/api/tracing/routes.py:1-178]()`

---

### Diagram 2: LLM Request Tracking Lifecycle & Event Flow

Title: LLM Request Tracking Lifecycle Event Flow

```mermaid
sequenceDiagram
    participant Code as "LLMBackendAdapter"
    participant Bus as "EventBus (kirara_ai/events/event_bus.py)"
    participant Tracer as "LLMTracer (kirara_ai/tracing/llm_tracer.py)"
    participant Model as "LLMRequestTrace (kirara_ai/tracing/models.py)"
    participant DB as "DatabaseManager (kirara_ai/database)"
    participant WS as "WebSocket Clients (kirara_ai/web/api/tracing/routes.py)"

    Code->>Bus: "start_request_tracking() -> LLMRequestStartEvent"
    Bus->>Tracer: "_on_request_start(event)"
    Tracer->>Model: "update_from_event(event) [status=pending]"
    Model->>DB: "save_trace_record(trace)"
    Tracer->>WS: "broadcast_ws_message(type=new)"

    alt Request Complete
        Code->>Bus: "complete_request_tracking() -> LLMRequestCompleteEvent"
        Bus->>Tracer: "_on_request_complete(event)"
        Tracer->>Model: "update_from_event(event) [status=success]"
        Model->>DB: "Commit changes"
    else Request Fail
        Code->>Bus: "fail_request_tracking() -> LLMRequestFailEvent"
        Bus->>Tracer: "_on_request_fail(event)"
        Tracer->>Model: "update_from_event(event) [status=failed]"
        Model->>DB: "Commit changes"
    end
```

Sources: `[kirara_ai/tracing/llm_tracer.py:82-190](), [kirara_ai/tracing/models.py:50-82](), [kirara_ai/web/api/tracing/routes.py:108-178]()`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dispatch_rules/rules.yaml](data/dispatch_rules/rules.yaml)
- [kirara_ai/__main__.py](kirara_ai/__main__.py)
- [kirara_ai/internal.py](kirara_ai/internal.py)
- [kirara_ai/plugin_manager/plugin_loader.py](kirara_ai/plugin_manager/plugin_loader.py)
- [kirara_ai/plugin_manager/utils.py](kirara_ai/plugin_manager/utils.py)
- [kirara_ai/web/api/plugin/routes.py](kirara_ai/web/api/plugin/routes.py)

</details>



The Plugin System provides a flexible, modular architecture for extending `kirara-ai` functionality through internal and external components. It manages plugin discovery, installation from registries, enable/disable lifecycles, and specialized extensions such as the Model Context Protocol (MCP) and bundled intranet penetration tools.

For details on plugin discovery, package installation, lifecycle hooks, and management APIs, see [Plugin Loader and Lifecycle](#3.1). For information on external context servers and tools, see [MCP Integration](#3.2). For details on the built-in tunneling module, see [Bundled FRPC Plugin](#3.3).

## Plugin Architecture Overview

The plugin subsystem bridges core application registries (`IMRegistry`, `LLMBackendRegistry`, `BlockRegistry`) with modular extensions via `PluginLoader` and `DependencyContainer` [kirara_ai/plugin_manager/plugin_loader.py:18-35]().

```mermaid
graph TB
    subgraph "Core Framework"
        DC["DependencyContainer"]
        EB["EventBus"]
    end
    
    subgraph "Plugin Management"
        PL["PluginLoader"]
        PI["PluginInfo"]
    end
    
    subgraph "Child Modules"
        L["3.1 Plugin Loader & Lifecycle"]
        M["3.2 MCP Integration"]
        F["3.3 Bundled FRPC Plugin"]
    end
    
    DC --> PL
    PL --> PI
    PL --> L
    PL --> M
    PL --> F
```
Sources: [kirara_ai/plugin_manager/plugin_loader.py:18-35](), [kirara_ai/web/api/plugin/routes.py:113-199]()

## Sub-Topics and Child Links

| Topic ID | Module / Area | Description | Child Page Link |
|----------|--------------|-------------|-----------------|
| 3.1 | Plugin Loader & Lifecycle | Discovery, PyPI installation, enable/disable triggers, and management API | [Plugin Loader and Lifecycle](#3.1) |
| 3.2 | MCP Integration | Model Context Protocol servers, managers, models, and REST endpoints | [MCP Integration](#3.2) |
| 3.3 | Bundled FRPC Plugin | Intranet-penetration manager, models, and configuration routes | [Bundled FRPC Plugin](#3.3) |

Sources: [kirara_ai/plugin_manager/plugin_loader.py:51-171](), [kirara_ai/web/api/plugin/routes.py:135-199]()

### 3.1 Plugin Loader and Lifecycle Overview

The `PluginLoader` discovers internal plugins via filesystem directory scanning [kirara_ai/plugin_manager/plugin_loader.py:51-70]() and external plugins via package entry points [kirara_ai/plugin_manager/plugin_loader.py:110-121](). It coordinates runtime instantiation utilizing dependency injection scopes and posts lifecycle events to the event bus [kirara_ai/plugin_manager/plugin_loader.py:151-171]().

For detailed documentation on installation workflows, configuration persistence, and REST endpoints (`/plugins`), see [Plugin Loader and Lifecycle](#3.1).
Sources: [kirara_ai/plugin_manager/plugin_loader.py:51-171](), [kirara_ai/web/api/plugin/routes.py:135-199]()

### 3.2 MCP Integration Overview

The Model Context Protocol (MCP) subsystem enables `kirara-ai` to interface with external context providers, servers, and standardized tool blocks. It incorporates dedicated management utilities and RESTful routes for configuring MCP connections.

For detailed documentation on MCP servers, manager structures, data models, and tool blocks, see [MCP Integration](#3.2).
Sources: [kirara_ai/plugin_manager/plugin_loader.py:18-35]()

### 3.3 Bundled FRPC Plugin Overview

The bundled FRPC plugin supplies native intranet-penetration capabilities directly within the application suite, allowing users to expose local instances via configured tunnels.

For detailed documentation on the FRPC manager, configuration models, and API routes, see [Bundled FRPC Plugin](#3.3).
Sources: [kirara_ai/plugin_manager/plugin_loader.py:18-35]()

---

# Page: Plugin Loader and Lifecycle

# Plugin Loader and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dispatch_rules/rules.yaml](data/dispatch_rules/rules.yaml)
- [kirara_ai/__main__.py](kirara_ai/__main__.py)
- [kirara_ai/events/__init__.py](kirara_ai/events/__init__.py)
- [kirara_ai/events/application.py](kirara_ai/events/application.py)
- [kirara_ai/events/listen.py](kirara_ai/events/listen.py)
- [kirara_ai/events/plugin.py](kirara_ai/events/plugin.py)
- [kirara_ai/events/workflow.py](kirara_ai/events/workflow.py)
- [kirara_ai/internal.py](kirara_ai/internal.py)
- [kirara_ai/plugin_manager/plugin_loader.py](kirara_ai/plugin_manager/plugin_loader.py)
- [kirara_ai/plugin_manager/utils.py](kirara_ai/plugin_manager/utils.py)
- [kirara_ai/web/api/plugin/routes.py](kirara_ai/web/api/plugin/routes.py)

</details>



The purpose and scope of this document is to detail the plugin architecture within `kirara-ai`, covering internal and external plugin discovery, entry point resolution, dependency injection scoping via `PluginLoader`, the lifecycle event sequence (`PluginLoaded`, `PluginStarted`, `PluginStopped`), and the REST API endpoints supporting market search, installation, and management.

---

## 1. Plugin Discovery and Loading Architecture

The plugin system supports two modes of discovery: **internal plugins** located within a designated local directory (`plugin_dir`), and **external plugins** packaged as standard Python distributions utilizing entry points under `Plugin.ENTRY_POINT_GROUP`.

The core component responsible for managing this subsystem is `PluginLoader` (`[kirara_ai/plugin_manager/plugin_loader.py:18-50]`). During application startup, internal plugins are scanned via `discover_internal_plugins()` (`[kirara_ai/plugin_manager/plugin_loader.py:51-70]`), which adds the directory to `sys.path` and attempts to load every subdirectory as a module. External plugins are resolved using `importlib.metadata.entry_points()` (`[kirara_ai/plugin_manager/plugin_loader.py:113-116]`).

### Natural Language to Code Entity Mapping: Plugin Discovery

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Internal Plugin Folder"]
        B["Python Package Registry"]
        C["Dependency Container"]
    end

    subgraph "Code Entity Space"
        D["PluginLoader.discover_internal_plugins()"]:::code
        E["PluginLoader._load_external_plugin()"]:::code
        F["DependencyContainer & ScopedContainer"]:::code
        G["PluginLoader.instantiate_plugin()"]:::code
    end

    A -->|"Scans directories"| D
    B -->|"Resolves entry points"| E
    C -->|"Provides services"| F
    F -->|"Creates scoped instances"| G

    classDef code font-family:monospace;
```

**Sources:** `[kirara_ai/plugin_manager/plugin_loader.py:18-158]()`

---

## 2. Plugin Instantiation and Scoped Dependency Injection

When a plugin class is loaded, `PluginLoader.instantiate_plugin()` (`[kirara_ai/plugin_manager/plugin_loader.py:151-158]`) creates an instance using a scoped dependency container. It wraps the global `EventBus` into a `PluginEventBus` to restrict or isolate event propagation for that specific plugin scope.

```mermaid
sequenceDiagram
    participant PL as "PluginLoader"
    participant DC as "DependencyContainer"
    participant SC as "ScopedContainer"
    participant PEB as "PluginEventBus"
    participant P as "Plugin"

    PL->>DC: resolve(EventBus)
    PL->>DC: scoped()
    DC-->>SC: return scoped_container
    SC->>PEB: register(EventBus, PluginEventBus)
    PL->>P: Inject(scoped_container).create(plugin_class)()
    P-->>PL: plugin instance
```

**Sources:** `[kirara_ai/plugin_manager/plugin_loader.py:151-158]`, `[kirara_ai/ioc/container.py]()`

---

## 3. Plugin Lifecycle Events

Plugins transition through various lifecycle states managed by `PluginLoader`. Once instantiated, the loader invokes lifecycle hooks and dispatches corresponding events onto the system's `EventBus`.

The key event classes defined in the event subsystem include:
- `PluginLoaded` (`[kirara_ai/events/plugin.py:18-19]()`)
- `PluginStarted` (`[kirara_ai/events/plugin.py:12-13]()`)
- `PluginStopped` (`[kirara_ai/events/plugin.py:15-16]()`)

### Lifecycle Execution Flow

```mermaid
graph TD
    subgraph "Lifecycle Flow"
        S1["Discover Plugin"] --> S2["Load Module & Verify Subclass"]
        S2 --> S3["Instantiate via Scoped Container"]
        S3 --> S4["Invoke plugin.on_load()"]
        S4 --> S5["Post PluginLoaded Event"]
    end

    subgraph "Code Symbols"
        S1_C["PluginLoader.discover_internal_plugins()"]:::code
        S2_C["PluginLoader._load_external_plugin()"]:::code
        S3_C["PluginLoader.instantiate_plugin()"]:::code
        S4_C["Plugin.on_load()"]:::code
        S5_C["EventBus.post(PluginLoaded)"]:::code
    end

    classDef code font-family:monospace;
```

**Sources:** `[kirara_ai/plugin_manager/plugin_loader.py:71-171]`, `[kirara_ai/events/plugin.py:1-19]()`

---

## 4. Plugin Management API and Registry Integration

The web management subsystem exposes REST API endpoints via `plugin_bp` (`[kirara_ai/web/api/plugin/routes.py:16]`) to interact with the plugin ecosystem, query the Kirara plugin market, install/uninstall packages, and modify configuration settings.

### API Route Overview

| Endpoint | Method | Function | Description |
| :--- | :--- | :--- | :--- |
| `/v1/search` | `GET` | `search_plugins()` | Queries the remote plugin market with pagination and version enrichment (`[kirara_ai/web/api/plugin/routes.py:75-94]()`). |
| `/v1/info/<plugin_name>` | `GET` | `get_market_plugin_info()` | Retrieves detailed metadata for a specific market plugin (`[kirara_ai/web/api/plugin/routes.py:97-111]()`). |
| `/plugins` | `GET` | `list_plugins()` | Lists all installed plugins via `PluginLoader.get_all_plugin_infos()` (`[kirara_ai/web/api/plugin/routes.py:113-120]()`). |
| `/plugins` | `POST` | `install_plugin()` | Installs a plugin package, updates `GlobalConfig`, and loads it (`[kirara_ai/web/api/plugin/routes.py:135-164]()`). |
| `/plugins/<plugin_name>` | `DELETE` | `uninstall_plugin()` | Uninstalls an external plugin and updates configuration (`[kirara_ai/web/api/plugin/routes.py:166-194]()`). |

**Sources:** `[kirara_ai/web/api/plugin/routes.py:1-199]()`

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/mcp_module/__init__.py](kirara_ai/mcp_module/__init__.py)
- [kirara_ai/mcp_module/manager.py](kirara_ai/mcp_module/manager.py)
- [kirara_ai/mcp_module/models.py](kirara_ai/mcp_module/models.py)
- [kirara_ai/mcp_module/server.py](kirara_ai/mcp_module/server.py)
- [kirara_ai/web/api/mcp/README.md](kirara_ai/web/api/mcp/README.md)
- [kirara_ai/web/api/mcp/routes.py](kirara_ai/web/api/mcp/routes.py)
- [kirara_ai/workflow/implementations/blocks/mcp/tool.py](kirara_ai/workflow/implementations/blocks/mcp/tool.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



The Model Context Protocol (MCP) module integrates external tools, resources, and prompt servers into the `kirara-ai` ecosystem. This page details the implementation of the MCP module, covering the `MCPServer` client, `MCPServerManager`, the `MCPToolProvider` workflow block, and the Quart-based MCP REST API.

---

## 1. Core Architecture and Models

The MCP subsystem bridges external server processes (communicating over `stdio` or Server-Sent Events `sse`) with the LLM tool invocation system. 

### Connection States and Server Lifecycle
Each server is represented by `MCPServer` (`[kirara_ai/mcp_module/server.py:19-341]()`), tracking connection states via `MCPConnectionState` (`[kirara_ai/mcp_module/models.py:4-9]()`).

```mermaid
graph TD
    A["DISCONNECTED"] -->|"connect()"| B["CONNECTING"]
    B -->|"Initialization Success"| C["CONNECTED"]
    B -->|"Timeout / Error"| D["ERROR"]
    C -->|"disconnect()"| E["DISCONNECTING"]
    E -->|"Cleanup Complete"| A
    C -->|"Unexpected Failure"| D
    D -->|"connect()"| B

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    end
```
*Sources: [kirara_ai/mcp_module/models.py:4-9](), [kirara_ai/mcp_module/server.py:48-121]()*

---

## 2. MCP Server Manager (`MCPServerManager`)

`MCPServerManager` (`[kirara_ai/mcp_module/manager.py:25-453]`) handles server lifecycle aggregation, configuration loading from `GlobalConfig`, and tool/prompt/resource caching.

```mermaid
graph TD
    subgraph "Manager & Container Space"
    Manager["MCPServerManager\n[kirara_ai/mcp_module/manager.py:25]()"]
    Config["GlobalConfig\n[kirara_ai/config/global_config.py]()"]
    end

    subgraph "Server Instances"
    Server1["MCPServer (stdio)\n[kirara_ai/mcp_module/server.py:19]()"]
    Server2["MCPServer (sse)\n[kirara_ai/mcp_module/server.py:19]()"]
    end

    Manager -->|"reads mcp.servers"| Config
    Manager -->|"instantiates"| Server1
    Manager -->|"instantiates"| Server2
    Manager -->|"caches tools_cache"| ToolCache["ToolCacheEntry\n[kirara_ai/mcp_module/manager.py:19]()"]
```
*Sources: [kirara_ai/mcp_module/manager.py:25-52](), [kirara_ai/config/global_config.py]()*

---

## 3. Workflow Integration: `MCPToolProvider`

The `MCPToolProvider` block (`[kirara_ai/workflow/implementations/blocks/mcp/tool.py:23-103]()`) exposes enabled MCP tools to LLM workflows as standard `Tool` objects, handling argument passing, remote execution, and media asset registration.

```mermaid
sequenceDiagram
    participant LLM as LLM Backend
    participant Block as MCPToolProvider<br/>[kirara_ai/workflow/implementations/blocks/mcp/tool.py:23]
    participant Manager as MCPServerManager<br/>[kirara_ai/mcp_module/manager.py:25]
    participant Server as MCPServer<br/>[kirara_ai/mcp_module/server.py:19]
    participant Media as MediaManager<br/>[kirara_ai/media/manager.py:15]

    LLM->>Block: ToolCall (tool_name, arguments)
    Block->>Manager: get_tool_server(tool_name)
    Manager-->>Block: (MCPServer, original_name)
    Block->>Server: call_tool(original_name, arguments)
    Server-->>Block: CallToolResult (content)
    Note over Block: Parses TextContent / ImageContent
    Block->>Media: register_from_data(decoded_bytes)
    Media-->>Block: media_id
    Block-->>LLM: LLMToolResultContent
```
*Sources: [kirara_ai/workflow/implementations/blocks/mcp/tool.py:38-103](), [kirara_ai/mcp_module/manager.py:25](), [kirara_ai/mcp_module/server.py:19]() *

---

## 4. MCP REST API

The Quart blueprint (`[kirara_ai/web/api/mcp/routes.py:19]`) provides management and diagnostic endpoints for MCP servers under the `/mcp` prefix, secured by authentication middleware.

| Endpoint | Method | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `/mcp/servers` | `GET` | List all configured MCP servers with pagination and filtering | `[kirara_ai/web/api/mcp/routes.py:37-95]()` |
| `/mcp/statistics` | `GET` | Retrieve aggregate server connection counts and total tool count | `[kirara_ai/web/api/mcp/routes.py:97-125]()` |
| `/mcp/servers/{server_id}` | `GET` | Get details for a specific server instance | `[kirara_ai/web/api/mcp/routes.py:127-148]()` |
| `/mcp/servers/{server_id}/tools` | `GET` | List available tools provided by a connected server | `[kirara_ai/web/api/mcp/routes.py:150-185]()` |
| `/mcp/servers/check/{server_id}` | `GET` | Verify whether a server ID is available for creation | `[kirara_ai/web/api/mcp/routes.py:187-202]()` |

*Sources: [kirara_ai/web/api/mcp/routes.py:37-202]()*

---

# Page: Bundled FRPC Plugin

# Bundled FRPC Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/plugins/bundled_frpc/__init__.py](kirara_ai/plugins/bundled_frpc/__init__.py)
- [kirara_ai/plugins/bundled_frpc/frpc_manager.py](kirara_ai/plugins/bundled_frpc/frpc_manager.py)
- [kirara_ai/plugins/bundled_frpc/models.py](kirara_ai/plugins/bundled_frpc/models.py)
- [kirara_ai/plugins/bundled_frpc/routes.py](kirara_ai/plugins/bundled_frpc/routes.py)
- [kirara_ai/plugins/im_qqbot_adapter/__init__.py](kirara_ai/plugins/im_qqbot_adapter/__init__.py)
- [kirara_ai/plugins/im_qqbot_adapter/utils.py](kirara_ai/plugins/im_qqbot_adapter/utils.py)

</details>



## Purpose and Scope

The bundled FRPC plugin (`FrpcPlugin`) integrates Fast Reverse Proxy (`frpc`) into `kirara-ai`, providing intranet-penetration capabilities [kirara_ai/plugins/bundled_frpc/__init__.py:14-19](). This allows self-hosted instances running behind NAT or firewalls to securely expose their local web server ports (such as WebUI interfaces or IM webhook endpoints like QQ/Telegram adapters) to the public internet. 

This document covers the plugin lifecycle management, the `FrpcManager` binary and process controller, Pydantic state models, and the Quart REST API endpoints including Server-Sent Events (SSE) for download progress.

---

## 1. Plugin Lifecycle and Architecture

The FRPC plugin is implemented as a subclass of the core `Plugin` base class [kirara_ai/plugins/bundled_frpc/__init__.py:5-14](). It hooks into the application bootstrap sequence to instantiate the manager, inject request-level references, register HTTP blueprints, and manage background process lifecycles.

### Lifecycle Methods
* **`on_load()`**: Initializes the `FrpcManager` instance using the global configuration and registers a request hook on `frpc_bp` to inject `frpc_manager` into Quart's `g` context [kirara_ai/plugins/bundled_frpc/__init__.py:26-33]().
* **`on_start()`**: Registers the blueprint onto the Quart web application at `/api/frpc`. If `global_config.frpc.enable` is set to true, it attempts to boot up the `frpc` subprocess [kirara_ai/plugins/bundled_frpc/__init__.py:35-44]().
* **`on_stop()`**: Ensures any active `frpc` subprocess is terminated cleanly [kirara_ai/plugins/bundled_frpc/__init__.py:46-49]().

```mermaid
graph TD
    A["FrpcPlugin"] -->|"on_load"| B["FrpcManager"]
    A -->|"on_load"| C["frpc_bp"]
    A -->|"on_start"| D["WebServer"]
    C -->|"register_blueprint"| D
    A -->|"on_start (if enabled)"| B
    B -->|"start_frpc"| E["Subprocess (frpc)"]
    A -->|"on_stop"| B
    B -->|"stop_frpc"| E
```
*Sources: [kirara_ai/plugins/bundled_frpc/__init__.py:1-51]()*

---

## 2. FRPC Manager Implementation

The `FrpcManager` class (`kirara_ai/plugins/bundled_frpc/frpc_manager.py`) handles binary acquisition, cross-platform architecture resolution, file extraction, configuration generation, and process execution.

### Storage and Binary Management
* **Storage Path**: Binaries, configuration (`frpc.ini`), and state are stored under `./data/frpc` [kirara_ai/plugins/bundled_frpc/frpc_manager.py:21-37]().
* **Platform Detection**: Uses `platform.system()` and `platform.machine()` to target the correct `v0.51.3` release archive from GitHub for Windows, Linux, or macOS across `amd64`, `arm64`, and `arm` architectures [kirara_ai/plugins/bundled_frpc/frpc_manager.py:40-101]().
* **Download and Extraction**: Downloads releases via `aiohttp` with chunked streaming [kirara_ai/plugins/bundled_frpc/frpc_manager.py:108-127](), reports progress asynchronously, and unpacks `.zip` or `.tar.gz` archives using Python's standard `zipfile` and `tarfile` modules into a temporary directory before moving the executable to its destination [kirara_ai/plugins/bundled_frpc/frpc_manager.py:130-162]().

```mermaid
graph TD
    A["FrpcManager"] -->|"detect platform"| B["Platform/Machine Check"]
    B -->|"download v0.51.3"| C["aiohttp ClientSession"]
    C -->|"stream chunks"| D["Progress Callback / SSE"]
    C -->|"extract archive"| E["zipfile / tarfile"]
    E -->|"deploy binary"| F["./data/frpc/frpc"]
    F -->|"spawn process"| G["subprocess.Popen"]
```
*Sources: [kirara_ai/plugins/bundled_frpc/frpc_manager.py:24-162]()*

---

## 3. Data Models

The plugin uses Pydantic models defined in `kirara_ai/plugins/bundled_frpc/models.py` for input validation and state serialization.

| Model Name | Purpose | Key Fields |
| --- | --- | --- |
| `FrpcStatus` | Represents current runtime, installation, and configuration state. | `is_running`, `is_installed`, `config`, `version`, `remote_url`, `error_message`, `download_progress` [kirara_ai/plugins/bundled_frpc/models.py:8-16]() |
| `FrpcConfigUpdate` | Handles partial updates to FRPC settings via REST API. | `enable`, `server_addr`, `server_port`, `token`, `remote_port` [kirara_ai/plugins/bundled_frpc/models.py:19-26]() |
| `FrpcDownloadProgress` | Streams binary download progress events. | `progress`, `status` ("downloading", "completed", "error"), `error_message` [kirara_ai/plugins/bundled_frpc/models.py:28-32]() |

*Sources: [kirara_ai/plugins/bundled_frpc/models.py:1-32]()*

---

## 4. REST API Routes and SSE

The Quart blueprint `frpc_bp` (`kirara_ai/plugins/bundled_frpc/routes.py`) exposes authenticated endpoints under `/api/frpc` for monitoring, updating configurations, controlling process state, and streaming download progress.

### Endpoint Catalog

* **`GET /status`**: Retrieves the current status, installation flag, version, and global configuration [kirara_ai/plugins/bundled_frpc/routes.py:15-33]().
* **`POST /config`**: Updates FRPC configuration fields, saves changes with backup via `ConfigLoader`, and automatically adjusts process execution (starting, stopping, or restarting) [kirara_ai/plugins/bundled_frpc/routes.py:36-84]().
* **`POST /start`**: Marks FRPC as enabled in global configuration and starts the background process [kirara_ai/plugins/bundled_frpc/routes.py:86-115]().
* **`POST /stop`**: Disables FRPC in configuration and terminates the running process [kirara_ai/plugins/bundled_frpc/routes.py:117-146]().
* **`GET /download`**: Initiates binary downloads asynchronously and streams progress updates using Server-Sent Events (SSE) [kirara_ai/plugins/bundled_frpc/routes.py:147-224]().

```mermaid
sequenceDiagram
    participant Client as WebUI Client
    participant Route as frpc_bp (/download)
    participant Manager as FrpcManager
    participant Queue as asyncio.Queue

    Client->>Route: GET /download (SSE)
    Route->>Manager: download_frpc(progress_callback)
    loop Binary Download Chunks
        Manager->>Queue: put(FrpcDownloadProgress)
        Queue->>Route: get() message
        Route->>Client: data: {json}\n\n
    end
    Manager-->>Route: return success
    Route->>Queue: put(None)
    Queue->>Route: close stream
```
*Sources: [kirara_ai/plugins/bundled_frpc/routes.py:1-224]()*

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/quickstarts/windows/scripts/启动.cmd](.github/quickstarts/windows/scripts/启动.cmd)
- [.github/workflows/docker-latest.yml](.github/workflows/docker-latest.yml)
- [.github/workflows/docker-tag.yml](.github/workflows/docker-tag.yml)
- [.github/workflows/quickstart-windows.yml](.github/workflows/quickstart-windows.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [Dockerfile](Dockerfile)
- [docker/start.sh](docker/start.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



This document provides an overview of deployment strategies and system requirements for the `kirara-ai` chatbot framework. It covers the fundamental deployment patterns, environment setup, and configuration management needed to run `kirara-ai` in production environments.

For detailed containerized deployment instructions, see [Docker Deployment](#4.1). For Windows-specific deployment using pre-built executables, see [Windows Quickstart](#4.2).

## Deployment Architecture

The `kirara-ai` system follows a modular deployment architecture that can be configured for various runtime environments. The core application consists of a web server, plugin system, and data management layer that can be deployed as a single container or distributed across multiple instances.

```mermaid
graph TB
    subgraph "Deployment Environment"
        subgraph "Container Runtime"
            APP["kirara-ai Application"]
            VENV["Python Virtual Environment"]
            WEBUI["Web UI Assets"]
        end
        
        subgraph "System Dependencies"
            WKHTML["wkhtmltopdf"]
            FFMPEG["ffmpeg"]
            MAGIC["libmagic1"]
            FONTS["Sarasa Mono Font"]
        end
        
        subgraph "Data Layer"
            CONFIG["config.yaml"]
            DATA_DIR["data/"]
            PLUGINS["plugins/"]
            MEDIA["media/"]
        end
    end
    
    subgraph "External Services"
        LLM_APIS["LLM APIs\n(OpenAI, Claude, etc.)"]
        CHAT_PLATFORMS["Chat Platforms\n(Telegram, WeChat, QQ)"]
        NPM_REGISTRY["NPM Registry\n(kirara-ai-webui)"]
    end
    
    APP --> VENV
    APP --> CONFIG
    APP --> DATA_DIR
    VENV --> WEBUI
    
    APP --> WKHTML
    APP --> FFMPEG
    APP --> MAGIC
    APP --> FONTS
    
    APP <--> LLM_APIS
    APP <--> CHAT_PLATFORMS
    WEBUI <-- NPM_REGISTRY
```

Sources: [Dockerfile:1-58](), [docker/start.sh:1-36]()

## Deployment Options

### Containerized Deployment

The primary deployment method uses Docker containers with a multi-stage build process. The `Dockerfile` implements a two-stage build that separates the build environment from the runtime environment to minimize the final image size.

| Stage | Purpose | Base Image | Key Components |
|-------|---------|------------|----------------|
| Builder | Package Creation | `python:3.11-slim` | Build tools, wheel generation [Dockerfile:1-8]() |
| Runtime | Application Execution | `python:3.11-slim-bullseye` | System dependencies, web UI, application [Dockerfile:10-58]() |

### Native Installation

The system can also be deployed directly on host systems with Python 3.11+ installed. This approach requires manual installation of system dependencies and virtual environment management.

### Platform-Specific Packages

Windows deployments are supported through pre-built executables and quickstart workflows that bundle the Python runtime and dependencies into a single distribution package [.github/workflows/quickstart-windows.yml:15-117]().

Sources: [Dockerfile:1-11](), [.github/workflows/run-tests.yml:42-55]()

## System Requirements

### Runtime Dependencies

The application requires specific system-level dependencies for media processing and document generation:

```mermaid
graph LR
    subgraph "Core Dependencies"
        PYTHON["Python 3.11+"]
        PIP["pip"]
    end
    
    subgraph "System Libraries"
        WKHTML["wkhtmltopdf\n(PDF generation)"]
        FFMPEG["ffmpeg\n(Media processing)"]
        LIBMAGIC["libmagic1\n(File type detection)"]
    end
    
    subgraph "Utility Tools"
        CURL["curl\n(HTTP downloads)"]
        JQ["jq\n(JSON processing)"]
        UNZIP["unzip\n(Archive extraction)"]
    end
    
    subgraph "Fonts"
        SARASA["sarasa-mono-sc-regular.ttf\n(Chinese text rendering)"]
    end
    
    PYTHON --> PIP
    PIP --> WKHTML
    PIP --> FFMPEG
    PIP --> LIBMAGIC
    
    CURL --> JQ
    JQ --> UNZIP
```

Sources: [Dockerfile:18-28]()

### Web UI Integration

The deployment process automatically downloads and integrates the latest Web UI from the NPM registry. The `kirara-ai-webui` package is fetched dynamically during the build process and integrated into the application's web directory [Dockerfile:37-45]().

Sources: [Dockerfile:37-48]()

## Environment Configuration

### Data Directory Structure

The application uses a standardized data directory structure that is initialized during startup via scripts like `docker/start.sh`:

```mermaid
graph TD
    subgraph "Application Structure"
        APP_ROOT["/app"]
        
        subgraph "Data Directory"
            DATA_DIR["/app/data"]
            CONFIG_FILE["config.yaml"]
            VENV_DIR["venv/"]
            PLUGINS_DIR["plugins/"]
            MEDIA_DIR["media/"]
        end
        
        subgraph "Web Assets"
            WEB_DIR["/app/web"]
            WEBUI_FILES["dist/*"]
        end
    end
    
    APP_ROOT --> DATA_DIR
    DATA_DIR --> CONFIG_FILE
    DATA_DIR --> VENV_DIR
    DATA_DIR --> PLUGINS_DIR
    DATA_DIR --> MEDIA_DIR
    
    APP_ROOT --> WEB_DIR
    WEB_DIR --> WEBUI_FILES
```

Sources: [docker/start.sh:6-15]()

### Configuration Management

The startup process handles configuration initialization automatically. If no configuration exists, a minimal `config.yaml` is created with essential web server settings [docker/start.sh:18-26]():

| Configuration Key | Default Value | Purpose |
|-------------------|---------------|---------|
| `web.host` | `0.0.0.0` | Web server bind address [docker/start.sh:23]() |
| `web.port` | `8080` | Web server port [docker/start.sh:24]() |

Sources: [docker/start.sh:18-26]()

### Virtual Environment Setup

Each deployment maintains an isolated Python virtual environment with system site packages access. This environment is created and activated automatically during startup [docker/start.sh:29-35]().

Sources: [docker/start.sh:29-35]()

## Startup Process

The application startup follows a structured initialization sequence implemented in the `docker/start.sh` script:

```mermaid
sequenceDiagram
    participant CONTAINER as "Container Runtime"
    participant STARTUP as "start.sh"
    participant FILESYSTEM as "File System"
    participant VENV as "Virtual Environment"
    participant APP as "kirara_ai Module"
    
    CONTAINER->>STARTUP: "Execute start.sh"
    STARTUP->>FILESYSTEM: "Check /app/data exists"
    alt Data directory missing
        STARTUP->>FILESYSTEM: "Create data directory"
        STARTUP->>FILESYSTEM: "Copy default data"
    end
    
    alt Config file missing
        STARTUP->>FILESYSTEM: "Create config.yaml"
    end
    
    alt Venv missing
        STARTUP->>VENV: "Create virtual environment"
    end
    
    STARTUP->>VENV: "Activate virtual environment"
    STARTUP->>APP: "Execute python -m kirara_ai"
```

Sources: [docker/start.sh:1-36]()

## Cross-Platform Support

The deployment system supports multiple operating systems through platform-specific build and test processes. The CI/CD pipeline validates deployment on both Ubuntu and Windows environments to ensure cross-platform compatibility [.github/workflows/run-tests.yml:14-55]().

### Platform Testing Matrix

| Platform | Test Environment | Python Version | Deployment Method |
|----------|------------------|----------------|------------------|
| Linux | Ubuntu Latest | 3.11+ | Docker Container [.github/workflows/run-tests.yml:21-31]() |
| Windows | Windows Latest | 3.13 | Native Installation [.github/workflows/run-tests.yml:42-55]() |

Sources: [.github/workflows/run-tests.yml:14-17](), [.github/workflows/run-tests.yml:42-46]()

## Port and Network Configuration

The default deployment configuration exposes the web interface on port 8080 and binds to all network interfaces (`0.0.0.0`) to support container networking scenarios. This configuration can be customized through the `config.yaml` file.

Sources: [Dockerfile:56](), [docker/start.sh:22-24]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/quickstarts/windows/scripts/启动.cmd](.github/quickstarts/windows/scripts/启动.cmd)
- [.github/workflows/docker-latest.yml](.github/workflows/docker-latest.yml)
- [.github/workflows/docker-tag.yml](.github/workflows/docker-tag.yml)
- [.github/workflows/quickstart-windows.yml](.github/workflows/quickstart-windows.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [Dockerfile](Dockerfile)
- [docker/start.sh](docker/start.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



This document covers the Docker containerization approach for `kirara-ai`, including the multi-stage build process, runtime environment configuration via `docker/start.sh`, container initialization, environment setup, volume mapping, and image publishing workflows.

For information about other deployment methods, see [Windows Quickstart](#4.2).

## Overview

The `kirara-ai` Docker deployment utilizes a multi-stage `Dockerfile` to produce optimized production images. The container automatically fetches and unpacks the web UI from the npm registry, manages necessary system dependencies (`wkhtmltopdf`, `ffmpeg`, etc.), sets up a runtime virtual environment, and launches the application via `python -m kirara_ai` [Dockerfile:1-58](), [docker/start.sh:1-36]().

Sources: [Dockerfile:1-58](), [docker/start.sh:1-36]()

## Multi-Stage Build Process

The build process is divided into two distinct stages in the `Dockerfile` to keep image footprints small while retaining compiler and builder toolchains only where needed.

### Build Process Architecture

```mermaid
graph TD
    subgraph "BuilderStage"
        SRC["SourceCode"] --> BUILD["python -m build"]
        BUILD --> WHEEL["dist/*.whl"]
    end
    
    subgraph "RuntimeStage"
        BASE["python:3.11-slim-bullseye"] --> DEPS["apt-get install wkhtmltopdf ffmpeg curl jq libmagic1 unzip"]
        DEPS --> FONTS["sarasa-mono-sc-regular.ttf"]
        FONTS --> WEBUI["kirara-ai-webui npm registry"]
        WEBUI --> WHEEL_INSTALL["pip install *.whl"]
        WHEEL_INSTALL --> CLEANUP["apt-get remove curl jq unzip"]
    end
    
    WHEEL --> WHEEL_INSTALL
```

Sources: [Dockerfile:1-52]()

### Builder Stage

The first stage uses `python:3.11-slim` to compile the Python source code into a standard wheel distribution package.

| Component | Code Entity / Command | Purpose |
|-----------|----------------------|---------|
| Base Image | `python:3.11-slim` | Minimal Python environment for building |
| Build Tool | `python -m build` | Generates the wheel package |
| Output Artifact | `/build/dist/*.whl` | Compiled installable package |

Sources: [Dockerfile:1-8]()

### Runtime Stage

The second stage uses `python:3.11-slim-bullseye` to establish the production runtime environment, installing system utilities and fetching the web UI assets dynamically.

Sources: [Dockerfile:10-48]()

## System Dependencies and Optimization

The container installs critical binary dependencies required for media processing, PDF generation, and mime-type detection:

| Dependency | Purpose |
|------------|---------|
| `wkhtmltopdf` | HTML-to-PDF rendering support |
| `ffmpeg` | Audio/video processing and multimedia handling |
| `curl` / `jq` | Fetching and parsing npm registry metadata for the Web UI |
| `libmagic1` | File type detection (`python-magic`) |
| `unzip` | Archive extraction utilities |

Font support is added by copying `sarasa-mono-sc-regular.ttf` to `/usr/share/fonts/` [Dockerfile:14-28](). To optimize image size, build-time packages like `curl`, `jq`, and `unzip` are purged after installation, and caches are cleaned [Dockerfile:46-51]().

Sources: [Dockerfile:14-51]()

## Web UI Integration

During the runtime image construction, the container queries the npm registry to fetch the latest distribution tarball of `kirara-ai-webui`, extracts it, and mounts it into `/app/web/` [Dockerfile:36-45]().

```mermaid
sequenceDiagram
    participant Docker as "Dockerfile"
    participant NPM as "npm-registry"
    participant FS as "ContainerFileSystem"
    
    Docker->>NPM: "GET registry.npmjs.org/kirara-ai-webui"
    NPM-->>Docker: "PackageMetadataJSON"
    Docker->>NPM: "DownloadTarballURL"
    NPM-->>Docker: "webui.tgz"
    Docker->>FS: "Extract to /app/web/"
    Docker->>FS: "pip install *.whl & cleanup"
```

Sources: [Dockerfile:36-48]()

## Container Initialization and Start Script

When the container launches, execution is handed over to `docker/start.sh` via the `CMD` instruction [Dockerfile:58](), [docker/start.sh:1-36]().

### Startup Script Flow

```mermaid
graph TD
    subgraph "InitializationFlow"
        START["start.sh ENTRYPOINT"] --> CHK_DATA["check /app/data"]
        CHK_DATA --> MK_DATA["mkdir /app/data"]
        MK_DATA --> CHK_EMPTY["check if empty"]
        CHK_EMPTY --> CP_DEF["cp -r /tmp/data/. /app/data"]
        CP_DEF --> CHK_CFG["check config.yaml"]
        CHK_CFG --> GEN_CFG["generate default config.yaml"]
        GEN_CFG --> CHK_VENV["check data/venv"]
        CHK_VENV --> MK_VENV["python -m venv --system-site-packages"]
        MK_VENV --> ACT_VENV["source data/venv/bin/activate"]
        ACT_VENV --> RUN_APP["python -m kirara_ai"]
    end
```

Sources: [docker/start.sh:1-36]()

### Default Configuration Generation

If no `config.yaml` exists in the persistent `/app/data/` directory, `docker/start.sh` automatically seeds a minimal configuration binding the web server to all network interfaces on port `8080`:

```yaml
web:
    host: 0.0.0.0
    port: 8080
```

Sources: [docker/start.sh:17-26]()

### Virtual Environment Isolation

The startup sequence provisions or reuses a local virtual environment located at `/app/data/venv` with system site packages enabled (`--system-site-packages`), then activates it to run `python -m kirara_ai` [docker/start.sh:28-36]().

Sources: [docker/start.sh:28-36]()

## Volume Mapping and Ports

For persistent deployments, external volumes should be mounted to retain data across container updates:

| Container Path | Purpose |
|----------------|---------|
| `/app/data` | Configuration (`config.yaml`), databases, presets, workflows, and logs |
| `/app/data/venv` | Persistent Python virtual environment |

The container exposes port `8080` for HTTP access to the web management interface and REST APIs [Dockerfile:56](), [docker/start.sh:22-25]().

Sources: [Dockerfile:56](), [docker/start.sh:22-25]()

## Image Publishing Workflows

Automated CI/CD pipelines handle multi-architecture image builds and publishing to Docker Hub (`lss233/kirara-agent-framework`) for both latest snapshots and version tags.

### Docker Build Workflows

| Workflow File | Trigger | Platforms | Target Tag |
|---------------|---------|-----------|------------|
| `.github/workflows/docker-latest.yml` | Workflow Dispatch | `linux/amd64,linux/arm64` | `lss233/kirara-agent-framework:latest` |
| `.github/workflows/docker-tag.yml` | Git Tag Push / Dispatch | `linux/amd64,linux/arm64` | `lss233/kirara-agent-framework:${{tag}}` |

Both workflows utilize QEMU and Docker Buildx to build cross-platform images with GitHub Actions caching (`type=gha`) [.github/workflows/docker-latest.yml:1-37](), [.github/workflows/docker-tag.yml:1-49]().

Sources: [.github/workflows/docker-latest.yml:1-37](), [.github/workflows/docker-tag.yml:1-49]()

---

# Page: Windows Quickstart

# Windows Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/quickstarts/windows/scripts/启动.cmd](.github/quickstarts/windows/scripts/启动.cmd)
- [.github/workflows/docker-latest.yml](.github/workflows/docker-latest.yml)
- [.github/workflows/docker-tag.yml](.github/workflows/docker-tag.yml)
- [.github/workflows/quickstart-windows.yml](.github/workflows/quickstart-windows.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [Dockerfile](Dockerfile)
- [docker/start.sh](docker/start.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



This document covers the Windows quickstart distribution system for `kirara-ai`, which provides a self-contained, portable Windows package that includes all necessary dependencies. This automated packaging system creates ready-to-run distributions for Windows x64 systems without requiring users to set up Python environments or install dependencies manually.

For Docker-based deployment, see [Docker Deployment](#4.1). For development setup information, see [Development](#5).

## Overview

The Windows quickstart system uses GitHub Actions to automatically build a complete Windows distribution package containing WinPython, the `kirara-ai` application, FFmpeg binaries, Visual C++ redistributables, and a web management interface [.github/workflows/quickstart-windows.yml:1-117](). This approach eliminates the need for users to install Python or manage dependencies on Windows systems.

Sources: [.github/workflows/quickstart-windows.yml:1-117]()

## Build Pipeline Architecture

The automated build system follows a multi-stage process to create the Windows distribution:

```mermaid
flowchart TD
    subgraph "Build Environment"
        checkout["Checkout repository"]
        setup_py["Set up Python 3.11"]
        build_wheel["Build wheel package"]
    end
    
    subgraph "Distribution Preparation"
        create_dirs["Create DIST_DIR and BUILD_DIR"]
        download_winpy["Download WinPython 3.13.2"]
        extract_winpy["Extract WinPython to DIST_DIR"]
    end
    
    subgraph "Dependency Installation"
        install_wheel["Install wheel to WinPython"]
        download_ffmpeg["Download FFmpeg essentials"]
        extract_ffmpeg["Extract FFmpeg binaries"]
        download_vcredist["Download VC++ Runtime"]
    end
    
    subgraph "Web UI Setup"
        fetch_webui["Fetch latest WebUI release"]
        extract_webui["Extract WebUI to web/ directory"]
    end
    
    subgraph "Final Assembly"
        copy_scripts["Copy startup scripts"]
        copy_data["Copy data/ directory"]
        create_artifact["Create workflow artifact"]
        create_release["Create release archive (on tags)"]
    end
    
    checkout --> setup_py
    setup_py --> build_wheel
    build_wheel --> create_dirs
    create_dirs --> download_winpy
    download_winpy --> extract_winpy
    extract_winpy --> install_wheel
    install_wheel --> download_ffmpeg
    download_ffmpeg --> extract_ffmpeg
    extract_ffmpeg --> download_vcredist
    download_vcredist --> fetch_webui
    fetch_webui --> extract_webui
    extract_webui --> copy_scripts
    copy_scripts --> copy_data
    copy_data --> create_artifact
    create_artifact --> create_release
```

Sources: [.github/workflows/quickstart-windows.yml:27-116]()

## Package Structure and Components

The final Windows distribution contains several key components organized in a specific directory structure:

### Distribution Components

```mermaid
graph TD
    subgraph "Windows Distribution Package"
        winpython["WPy64-31320/"]
        python_exe["WPy64-31320/python/python.exe"]
        kirara_pkg["Installed kirara-ai wheel package"]
        
        ffmpeg_dir["ffmpeg/bin/"]
        ffmpeg_exe["FFmpeg binaries"]
        
        vcredist["vc_redist.x64.exe"]
        
        web_dir["web/"]
        webui_assets["WebUI static assets"]
        
        scripts_dir["startup scripts (.github/quickstarts/windows/scripts/)"]
        data_dir["data/"]
        config_templates["Configuration templates"]
    end
    
    subgraph "Runtime Dependencies"
        winpython --> python_exe
        python_exe --> kirara_pkg
        
        ffmpeg_dir --> ffmpeg_exe
        web_dir --> webui_assets
        data_dir --> config_templates
    end
```

### Key Environment Variables

The build process uses several important configuration values:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PYTHON_VERSION` | `3.13.2.0` | WinPython version to download [.github/workflows/quickstart-windows.yml:16-16]() |
| `WINPYTHON_URL` | WinPython release URL | Source for portable Python environment [.github/workflows/quickstart-windows.yml:17-17]() |
| `DIST_DIR` | `C:/dist` | Final distribution directory [.github/workflows/quickstart-windows.yml:18-18]() |
| `BUILD_DIR` | `C:/build` | Temporary build directory [.github/workflows/quickstart-windows.yml:19-19]() |
| `PACKAGE_NAME` | `quickstart-windows-kirara-ai-amd64` | Output package name [.github/workflows/quickstart-windows.yml:20-20]() |

Sources: [.github/workflows/quickstart-windows.yml:15-21]()

## WinPython Integration

The system uses WinPython as the portable Python runtime, which provides several advantages:

### WinPython Setup Process

1. **Download**: Fetches WinPython 3.13.2 from the official release repository [.github/workflows/quickstart-windows.yml:51-52]()
2. **Extract**: Unpacks the portable Python environment to the distribution directory [.github/workflows/quickstart-windows.yml:53-53]()
3. **Install**: Uses the embedded `python.exe` to install the `kirara-ai` wheel package [.github/workflows/quickstart-windows.yml:58-58]()
4. **Upgrade**: Updates pip within the WinPython environment [.github/workflows/quickstart-windows.yml:59-59]()

The installation command structure follows this pattern:
```
./WPy64-31320/python/python.exe -m pip install <wheel_file>
```

Sources: [.github/workflows/quickstart-windows.yml:51-60]()

## Media Processing Dependencies

### FFmpeg Integration

The build process automatically downloads and configures FFmpeg for media processing capabilities [.github/workflows/quickstart-windows.yml:61-66]():

- **Source**: Downloads FFmpeg 7.0.2 essentials build from `gyan.dev` [.github/workflows/quickstart-windows.yml:63-63]()
- **Format**: `7z` compressed archive requiring extraction [.github/workflows/quickstart-windows.yml:64-64]()
- **Installation**: Extracts to `ffmpeg/bin/` directory structure [.github/workflows/quickstart-windows.yml:64-65]()
- **Purpose**: Enables audio/video processing features in `kirara-ai` [.github/workflows/quickstart-windows.yml:61-66]()

### Visual C++ Runtime

Downloads the latest Visual C++ Redistributable (`x64`) to ensure compatibility with native dependencies [.github/workflows/quickstart-windows.yml:67-70](). The file is renamed to include Chinese characters indicating its purpose for voice functionality [.github/workflows/quickstart-windows.yml:69-69]().

Sources: [.github/workflows/quickstart-windows.yml:61-70]()

## Web UI Integration

The build system automatically integrates the latest web management interface:

### Web UI Setup Process

```mermaid
sequenceDiagram
    participant "BuildSystem" as BS
    participant "GitHubAPI" as API
    participant "WebUIRepository" as REPO
    participant "DistributionPackage" as DIST
    
    BS->>API: "Fetch latest release info"
    API-->>BS: "Release metadata with asset URLs"
    BS->>REPO: "Download latest WebUI zip"
    REPO-->>BS: "WebUI distribution archive"
    BS->>BS: "Extract to temporary directory"
    BS->>DIST: "Copy dist/* to web/ directory"
```

The web UI integration uses the GitHub API to fetch the latest release from the `DarkSkyTeam/chatgpt-for-bot-webui` repository and extracts the distribution assets to the `web/` directory [.github/workflows/quickstart-windows.yml:71-90]().

Sources: [.github/workflows/quickstart-windows.yml:71-90]()

## Startup Scripts and Configuration

The build process copies startup scripts from `.github/quickstarts/windows/scripts/` and the default `data/` directory containing configuration templates [.github/workflows/quickstart-windows.yml:91-96](). These files provide:

- Batch scripts like `启动.cmd` for easy application startup [.github/quickstarts/windows/scripts/启动.cmd:3-32]()
- Default configuration files and templates
- Initial setup guidance for Windows users

Sources: [.github/workflows/quickstart-windows.yml:91-96](), [.github/quickstarts/windows/scripts/启动.cmd:3-32]()

## Release Distribution

### Artifact Creation

For all builds, the system creates a workflow artifact named using the `PACKAGE_NAME` environment variable, containing the complete distribution directory structure [.github/workflows/quickstart-windows.yml:97-101]().

### Tagged Release Processing

When building from git tags, the system additionally:

1. Creates a compressed archive of the distribution [.github/workflows/quickstart-windows.yml:103-106]()
2. Uploads the archive as a release asset [.github/workflows/quickstart-windows.yml:108-116]()
3. Names the release file: `Windows-quickstart-kirara-ai-<tag>.zip` [.github/workflows/quickstart-windows.yml:114-114]()
4. Includes Chinese description: "Windows x64 用户的快速启动包" [.github/workflows/quickstart-windows.yml:116-116]()

Sources: [.github/workflows/quickstart-windows.yml:97-117]()

## Trigger Conditions

The Windows quickstart build activates under several conditions:

- **Manual dispatch**: Can be triggered manually via GitHub Actions UI [.github/workflows/quickstart-windows.yml:4-4]()
- **Push to master**: Builds on commits to the master branch [.github/workflows/quickstart-windows.yml:5-6]()  
- **Tag pushes**: Builds and creates releases for any git tag [.github/workflows/quickstart-windows.yml:7-7]()
- **Pull requests**: Builds for PRs targeting master branch [.github/workflows/quickstart-windows.yml:8-9]()

The build uses concurrency controls to cancel in-progress builds when new commits are pushed to the same branch [.github/workflows/quickstart-windows.yml:11-13]().

Sources: [.github/workflows/quickstart-windows.yml:3-13]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_review.yml](.github/workflows/pr_review.yml)
- [.github/workflows/project_check.yml](.github/workflows/project_check.yml)
- [kirara_ai/media/metadata.py](kirara_ai/media/metadata.py)
- [kirara_ai/workflow/implementations/blocks/im/user_profile.py](kirara_ai/workflow/implementations/blocks/im/user_profile.py)
- [kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py](kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py)
- [tests/test_system_blocks.py](tests/test_system_blocks.py)
- [tests/tracing/test_decorator.py](tests/tracing/test_decorator.py)
- [tests/utils/auth_test_utils.py](tests/utils/auth_test_utils.py)
- [tests/web/api/im/test_im.py](tests/web/api/im/test_im.py)
- [tests/web/api/llm/test_llm.py](tests/web/api/llm/test_llm.py)
- [tests/web/api/plugin/test_plugin.py](tests/web/api/plugin/test_plugin.py)
- [tests/web/api/workflow/test_workflow.py](tests/web/api/workflow/test_workflow.py)
- [tests/web/auth/test_auth.py](tests/web/auth/test_auth.py)

</details>



## Purpose and Scope

This page serves as the high-level guide for developers working on or extending the `kirara-ai` codebase. It outlines the development environment setup, the overarching project workflows, and links to detailed child pages covering automation pipelines, testing procedures, and contribution guidelines.

For deployment documentation, see [Deployment](#4).

Sources: [.github/workflows/pr_review.yml:24-38](), [.github/workflows/project_check.yml:28-38]()

---

## Development Environment Setup

To begin developing with `kirara-ai`, developers need a Python environment configured with the required dependencies and type-checking tools. 

### Prerequisites

- Python 3.10 or higher (Python 3.12 recommended for MyPy type checking compatibility)
- Git for version control

### Quick Setup

1. Clone the repository and navigate to the root directory:
   ```bash
   git clone https://github.com/lss233/kirara-ai
   cd kirara-ai
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install the project in editable mode along with required development packages:
   ```bash
   pip install -e .
   pip install mypy types-requests types-setuptools
   ```

Sources: [.github/workflows/pr_review.yml:24-38](), [.github/workflows/project_check.yml:28-38]()

---

## CI/CD Pipeline

The `kirara-ai` repository utilizes GitHub Actions to automate pull request code reviews, static type checking via `mypy`, project analysis, stale handling, and release builds. 

For comprehensive details on workflow configurations, branch protection rules, and automated issue reporting, see [CI/CD Pipeline](#5.1).

### CI/CD Workflow Overview

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["pull_request_target"] --> MyPyReview["mypy-review job (.github/workflows/pr_review.yml)"]
        Push["push / merge_group"] --> ProjectCheck["analyze job (.github/workflows/project_check.yml)"]
    end
    
    subgraph "Execution"
        MyPyReview --> RunMypyChanged["Run mypy on changed python files"]
        ProjectCheck --> RunMypyAll["Run full mypy check on kirara_ai/"]
        
        RunMypyChanged --> DiffAnalysis["Parse git diff and filter line errors"]
        RunMypyAll --> IssueGeneration["Generate JSON error statistics"]
        
        DiffAnalysis --> GHReview["Post line-level PR review comments"]
        IssueGeneration --> GHIssue["Create automated type-check GitHub Issue"]
    end
```

Sources: [.github/workflows/pr_review.yml:1-181](), [.github/workflows/project_check.yml:1-180]()

---

## Testing Guide

The testing suite for `kirara-ai` is built on `pytest` and covers LLM adapter mock applications, FastAPI web API endpoints (`WebServer`), conversational memory, tracing subsystems (`LLMTracer`), system workflow blocks, and execution runtimes (`WorkflowExecutor`).

For instructions on running tests, configuring test fixtures, and writing new test cases, see [Testing Guide](#5.2).

### Test Suite Architecture

```mermaid
flowchart TD
    subgraph "Test Suite Layout"
        PyTest["pytest root"] --> WebAPITests["tests/web/api/ - FastAPI TestClient"]
        PyTest --> TracingTests["tests/tracing/ - Tracing Subsystem & Decorators"]
        PyTest --> SystemBlockTests["tests/ - System & Block Execution Tests"]
    end
    
    subgraph "Core Test Components"
        WebAPITests --> TestClient["TestClient(WebServer.app)"]
        TracingTests --> TracingTestBase["TracingTestBase & LLMTracer"]
        SystemBlockTests --> DependencyContainer["DependencyContainer & DispatchRuleRegistry"]
    end
```

Sources: [tests/web/api/llm/test_llm.py:1-106](), [tests/tracing/test_decorator.py:25-37](), [tests/test_system_blocks.py:11-16]()

---

## Contributing Guide

Contributions to `kirara-ai` are welcome via pull requests. Contributors are expected to follow established code styles, maintain strict type-checking compliance using `mypy`, and include appropriate tests for new features.

For guidelines on code formatting, issue templates, pull request workflows, and extension development (such as adding custom `IMAdapter`, `LLMBackendAdapter`, or `Block` implementations), see [Contributing Guide](#5.3).

### Contribution & Extension Workflow

```mermaid
flowchart LR
    Dev["Developer"] --> FeatureBranch["Create Feature Branch"]
    FeatureBranch --> LocalImpl["Implement Adapter / Block / Plugin"]
    LocalImpl --> LocalTest["Run pytest & mypy locally"]
    LocalTest --> PushPR["Push & Open Pull Request"]
    PushPR --> CIValidation["Automated CI/CD Validation"]
    CIValidation --> Merge["Merge to master"]
```

Sources: [.github/workflows/pr_review.yml:1-327](), [.github/workflows/project_check.yml:1-180]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/quickstarts/windows/scripts/启动.cmd](.github/quickstarts/windows/scripts/启动.cmd)
- [.github/workflows/pr_review.yml](.github/workflows/pr_review.yml)
- [.github/workflows/project_check.yml](.github/workflows/project_check.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [Dockerfile](Dockerfile)
- [docker/start.sh](docker/start.sh)
- [kirara_ai/media/metadata.py](kirara_ai/media/metadata.py)
- [kirara_ai/workflow/implementations/blocks/im/user_profile.py](kirara_ai/workflow/implementations/blocks/im/user_profile.py)
- [kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py](kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py)
- [tests/__init__.py](tests/__init__.py)

</details>



This document provides technical documentation for the continuous integration and continuous deployment (CI/CD) pipelines utilized in the `kirara-ai` project. For deployment runtime details, refer to [Deployment](#4).

## 1. Overview

The repository utilizes GitHub Actions to automate testing, static type analysis, stale issue/PR housekeeping, container builds, and quickstart artifact distribution. The configuration files reside under `.github/workflows/`.

Key components of the automation suite include:
- Multi-platform test execution via `run-tests.yml`
- Pull request type checking and line-level comment posting via `pr_review.yml`
- Master branch codebase analysis and automated GitHub issue generation via `project_check.yml`
- Inactive issue/PR management via `stale.yml`
- Multi-architecture container packaging via `Dockerfile`

Sources: [.github/workflows/run-tests.yml](), [.github/workflows/pr_review.yml](), [.github/workflows/project_check.yml](), [.github/workflows/stale.yml](), [Dockerfile]()

## 2. Continuous Integration & Testing

### 2.1 Test Suite Execution (`run-tests.yml`)

The test suite runs across multiple operating systems (`ubuntu-latest` and `windows-latest`) using `pytest` and `coverage`. On Linux, tests execute inside a container built from `[Dockerfile]()` to mirror production runtime constraints.

```yaml
# Excerpt from run-tests.yml job configuration
runs-on: ${{ matrix.os }}
strategy:
  matrix:
    os: [ubuntu-latest, windows-latest]
```

Sources: [.github/workflows/run-tests.yml:1-55](), [Dockerfile:1-58]()

### 2.2 Pull Request Type Review (`pr_review.yml`)

The pull request workflow triggers on `pull_request_target` against the `master` branch. It filters changed Python files, executes `mypy`, correlates errors with the git diff hunk ranges, and comments on the precise lines.

```python
# Matching changed lines from pr_diff.txt
BASE_SHA = git.merge_base(...)
CHANGED_FILES = git.diff(...)
```

Sources: [.github/workflows/pr_review.yml:1-181]()

### 2.3 Project Code Analysis (`project_check.yml`)

The project check workflow executes on push or merge events into `master`, performing a full static type scan using `mypy`. If violations are found, an automated report is generated and filed as a GitHub issue.

Sources: [.github/workflows/project_check.yml:1-180]()

### 2.4 Stale Handling (`stale.yml`)

The stale management workflow runs on a daily cron schedule (`0 0 * * *`) utilizing `actions/stale@v8` to label and auto-close inactive issues and pull requests lacking activity for 60 days, excluding specific exempt labels like `planned`, `documentation`, `WIP`, or `long-term-task`.

Sources: [.github/workflows/stale.yml:1-69]()

## 3. Pipeline Architecture & Code Mapping

The following diagram bridges the workflow file entities to the execution mechanisms and target environments in the repository.

```mermaid
flowchart TD
    subgraph "Code Entity Space (.github/workflows/)"
        TestWorkflow["run-tests.yml\n(pytest & coverage)"]
        PRReview["pr_review.yml\n(mypy diff validation)"]
        ProjCheck["project_check.yml\n(full codebase mypy & issue gen)"]
        StaleHandler["stale.yml\n(actions/stale)"]
    end

    subgraph "Build & Container Space"
        DockerBuild["Dockerfile\n(python:3.11-slim & ffmpeg)"]
        StartScript["docker/start.sh\n(venv initialization)"]
    end

    subgraph "Execution & Output"
        TestEnv["Test Execution\n(Ubuntu & Windows)"]
        PRComments["GitHub PR Line Comments"]
        CodeIssues["Automated GitHub Issues"]
        ContainerRegistry["Container Registry Image"]
    end

    TestWorkflow --> TestEnv
    PRReview --> PRComments
    ProjCheck --> CodeIssues
    DockerBuild --> ContainerRegistry
    StartScript --> ContainerRegistry
```

Sources: [.github/workflows/run-tests.yml](), [.github/workflows/pr_review.yml](), [.github/workflows/project_check.yml](), [.github/workflows/stale.yml](), [Dockerfile](), [docker/start.sh]()

## 4. Type Checking and Validation Workflow

The validation mechanics focus on strict static typing using `mypy` with custom stub packages and ignore flags.

```mermaid
flowchart TD
    subgraph "Validation Pipeline"
        Step1["Setup Python Environment\n(setup-python@v5)"]
        Step2["Install Dependencies & Stubs\n(mypy, types-requests, types-setuptools)"]
        Step3["Execute MyPy Scan\n(mypy --ignore-missing-imports)"]
        Step4{"Event Type?"}
        Step5["PR Diff Analysis\n(pr_review.yml)"]
        Step6["Issue Generation\n(project_check.yml)"]

        Step1 --> Step2 --> Step3 --> Step4
        Step4 -->|"Pull Request"| Step5
        Step4 -->|"Push / Merge Group"| Step6
    end
```

Sources: [.github/workflows/pr_review.yml:23-64](), [.github/workflows/project_check.yml:27-42]()

## 5. Deployment and Containerization

The container build process relies on `[Dockerfile]()`, utilizing a multi-stage build pattern that first creates a Python wheel package and subsequently prepares a runtime image containing system tools like `ffmpeg`, `wkhtmltopdf`, and `libmagic1`. Initialization inside the container is governed by `[docker/start.sh]()`, which establishes the virtual environment and starts `python -m kirara_ai`.

Sources: [Dockerfile:1-58](), [docker/start.sh:1-36]()

---

# Page: Testing Guide

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kirara_ai/workflow/implementations/blocks/llm/basic.py](kirara_ai/workflow/implementations/blocks/llm/basic.py)
- [pytest.ini](pytest.ini)
- [tests/llm_adapters/__init__.py](tests/llm_adapters/__init__.py)
- [tests/llm_adapters/conftest.py](tests/llm_adapters/conftest.py)
- [tests/llm_adapters/mock_app/gemini.py](tests/llm_adapters/mock_app/gemini.py)
- [tests/llm_adapters/mock_app/models/gemini.py](tests/llm_adapters/mock_app/models/gemini.py)
- [tests/llm_adapters/mock_app/models/openai.py](tests/llm_adapters/mock_app/models/openai.py)
- [tests/llm_adapters/mock_app/ollama.py](tests/llm_adapters/mock_app/ollama.py)
- [tests/llm_adapters/mock_app/openai.py](tests/llm_adapters/mock_app/openai.py)
- [tests/llm_adapters/mock_app/voyage.py](tests/llm_adapters/mock_app/voyage.py)
- [tests/llm_adapters/test_gemini_adapter.py](tests/llm_adapters/test_gemini_adapter.py)
- [tests/llm_adapters/test_openai_adapter.py](tests/llm_adapters/test_openai_adapter.py)
- [tests/llm_adapters/test_voyage_adapter.py](tests/llm_adapters/test_voyage_adapter.py)
- [tests/system_blocks/llm/test_basic.py](tests/system_blocks/llm/test_basic.py)
- [tests/system_blocks/llm/test_chat.py](tests/system_blocks/llm/test_chat.py)
- [tests/test_system_blocks.py](tests/test_system_blocks.py)
- [tests/test_workflow_builder.py](tests/test_workflow_builder.py)
- [tests/tracing/test_decorator.py](tests/tracing/test_decorator.py)
- [tests/utils/auth_test_utils.py](tests/utils/auth_test_utils.py)
- [tests/web/api/im/test_im.py](tests/web/api/im/test_im.py)
- [tests/web/api/llm/test_llm.py](tests/web/api/llm/test_llm.py)
- [tests/web/api/plugin/test_plugin.py](tests/web/api/plugin/test_plugin.py)
- [tests/web/api/workflow/test_workflow.py](tests/web/api/workflow/test_workflow.py)
- [tests/web/auth/test_auth.py](tests/web/auth/test_auth.py)

</details>



## Purpose and Scope
This document details the layout, execution mechanisms, and patterns of the `kirara-ai` test suite. It covers offline LLM adapter mock applications, FastAPI web API integration tests, system workflow blocks, memory/tracing components, and test execution procedures.

Sources: `tests/web/api/llm/test_llm.py:1-205` [tests/web/api/llm/test_llm.py:1-205](), `tests/llm_adapters/conftest.py:1-88` [tests/llm_adapters/conftest.py:1-88]()

---

## 1. Test Suite Layout and Organization

The `kirara-ai` test suite is organized into functional categories under the `tests/` directory:
- `tests/web/`: FastAPI-based route and API tests (`test_llm.py` [tests/web/api/llm/test_llm.py:1-205](), `test_plugin.py` [tests/web/api/plugin/test_plugin.py:1-198](), auth, im, workflow).
- `tests/llm_adapters/`: Integration tests for bundled LLM providers (`test_openai_adapter.py` [tests/llm_adapters/test_openai_adapter.py:1-84](), `test_voyage_adapter.py` [tests/llm_adapters/test_voyage_adapter.py:1-99](), `test_gemini_adapter.py` [tests/llm_adapters/test_gemini_adapter.py:1-56]()) backed by an in-process mock server framework (`mock_app/`).
- `tests/system_blocks/`: Isolated component tests for workflow blocks, such as chat completion blocks (`test_chat.py` [tests/system_blocks/llm/test_chat.py:1-217]()).
- `tests/tracing/` & `tests/utils/`: Subsystem decorators, trace managers, and test utilities (e.g., `auth_test_utils.py`).

Sources: `tests/web/api/llm/test_llm.py:1-19` [tests/web/api/llm/test_llm.py:1-19](), `tests/llm_adapters/conftest.py:1-9` [tests/llm_adapters/conftest.py:1-9]()

---

## 2. LLM Adapter Mock Apps and Integration Tests

To test concrete LLM adapters without making live external API calls, `tests/llm_adapters/` utilizes a dedicated test fixture setup that boots an asynchronous FastAPI mock server in a background thread using `uvicorn` [tests/llm_adapters/conftest.py:11-38]().

### Background Mock Server Architecture
- `tests/llm_adapters/conftest.py`: Defines the `mock_endpoint` fixture with `scope="module"` and `autouse=True`, launching a `uvicorn.Server` instance running the `app` instance on port `9000` [tests/llm_adapters/conftest.py:11-38]().
- `tests/llm_adapters/mock_app/`: Contains modular FastAPI routers for providers like OpenAI (`openai.py:9-45` [tests/llm_adapters/mock_app/openai.py:9-45]()), Gemini (`gemini.py:14-38` [tests/llm_adapters/mock_app/gemini.py:14-38]()), Voyage (`voyage.py:38-73` [tests/llm_adapters/mock_app/voyage.py:38-73]()), and Ollama (`ollama.py:13-21` [tests/llm_adapters/mock_app/ollama.py:13-21]()).

```mermaid
graph TD
    sub5["TestOpenAIAdapter"] -->|invokes chat()| sub6["OpenAIAdapter"]
    sub6 -->|HTTP POST /chat/completions| sub7["uvicorn.Server (Port 9000)"]
    sub7 -->|routes to| sub8["completions() in openai.py"]
    sub8 -->|returns mock response| sub6
```
Sources: `tests/llm_adapters/conftest.py:11-38` [tests/llm_adapters/conftest.py:11-38](), `tests/llm_adapters/mock_app/openai.py:9-45` [tests/llm_adapters/mock_app/openai.py:9-45](), `tests/llm_adapters/test_openai_adapter.py:10-34` [tests/llm_adapters/test_openai_adapter.py:10-34]()

---

## 3. Web API and FastAPI Test Architecture

Web API tests validate FastAPI routes under `kirara-ai.web.app.WebServer` by isolating the Dependency Injection container (`DependencyContainer`) and leveraging FastAPI's `TestClient` [tests/web/api/llm/test_llm.py:61-105]().

### Key Patterns in Web Tests
1. **Container Isolation**: A `DependencyContainer` session fixture registers core components (`GlobalConfig`, `EventBus`, `LLMBackendRegistry`, `LLMManager`, and `WebServer`) [tests/web/api/llm/test_llm.py:61-100]().
2. **Authentication Injection**: `setup_auth_service(container)` and `auth_headers` fixtures simulate authorized admin contexts [tests/web/api/llm/test_llm.py:18]().
3. **Mocking External Persistence**: File saving and configuration side-effects are intercepted using `unittest.mock.patch` on `ConfigLoader.save_config_with_backup` [tests/web/api/llm/test_llm.py:161-163]().

```mermaid
graph TD
    sub1["TestClient"] -->|HTTP GET /backend-api/api/llm/backends| sub2["WebServer.app"]
    sub2 -->|resolves dependencies via| sub3["DependencyContainer"]
    sub3 -->|provides| sub4["LLMManager"]
    sub4 -->|queries| sub5["LLMBackendRegistry"]
```
Sources: `tests/web/api/llm/test_llm.py:61-105` [tests/web/api/llm/test_llm.py:61-105](), `tests/web/api/plugin/test_plugin.py:101-142` [tests/web/api/plugin/test_plugin.py:101-142]()

---

## 4. System Block and Workflow Executor Tests

System block tests evaluate individual workflow processing units (such as LLM chat blocks and message constructors) without initializing a full HTTP server.

- **Mock LLM Providers**: `MockLLM`, `MockLLMManager`, and `MockLLMManagerWithToolCalls` stub LLM responses and multi-turn tool calling behaviors [tests/system_blocks/llm/test_chat.py:58-131]().
- **Event Loops in Threads**: `container` fixtures initialize a dedicated background thread running an `asyncio` event loop to handle asynchronous execution contexts required by workflow blocks [tests/system_blocks/llm/test_chat.py:162-178]().
- **Block Assertions**: `ChatMessageConstructor` and `ChatCompletion` blocks are tested by passing mock `IMMessage` payloads and verifying structure and prompt construction [tests/system_blocks/llm/test_chat.py:181-217]().

Sources: `tests/system_blocks/llm/test_chat.py:58-178` [tests/system_blocks/llm/test_chat.py:58-178]()

---

## 5. Tracing and Memory Subsystem Tests

Tracing and telemetry features are tested by substituting live tracers with light test doubles.
- **Mock Tracers**: Classes like `MockTracer` implement minimal tracing protocols (`start_request_tracking`, `fail_request_tracking`, `complete_request_tracking`) to verify decorators and handlers [tests/llm_adapters/conftest.py:76-85]().
- **Media Manager Mocks**: `MockMedia` provides base64 image strings and url resolutions for multi-modal embedding and prompt tests [tests/llm_adapters/conftest.py:53-63]().

Sources: `tests/llm_adapters/conftest.py:76-88` [tests/llm_adapters/conftest.py:76-88]()

---

## 6. Running the Test Suite

To run the full test suite or target specific modules, use `pytest` from the repository root:

```bash
# Run all tests
pytest

# Run specific test file with verbose logging
pytest tests/web/api/llm/test_llm.py -v
```

Configuration parameters such as asyncio mode and warning filters are defined in `pytest.ini` at the root directory.

Sources: `pytest.ini:1-1` [pytest.ini:1-1]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/create-workflow.mdc](.cursor/rules/create-workflow.mdc)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/dependabot.yml](.github/dependabot.yml)

</details>



## Purpose and Scope
This page serves as the comprehensive guide for developers contributing to the `kirara-ai` codebase. It details issue templates, code style expectations, static type checking standards, testing practices with `pytest`, and the development workflow.

Sources: [.github/ISSUE_TEMPLATE/bug-report.md](), [.github/ISSUE_TEMPLATE/feature-request.md]()

## Issue Templates and Contribution Process
Contributors can submit bug reports and feature requests using predefined templates located in `.github/ISSUE_TEMPLATE/`. These templates ensure that necessary environment details, steps to reproduce, and expected behaviors are captured.

```mermaid
graph TD
    subgraph "Issue_And_PR_Flow"
        IssueTemplate["".github/ISSUE_TEMPLATE/bug-report.md""] --> SubmitIssue["Submit_GitHub_Issue"]
        FeatureTemplate["".github/ISSUE_TEMPLATE/feature-request.md""] --> SubmitFeature["Submit_Feature_Request"]
        SubmitIssue --> DevBranch["Create_Feature_Branch"]
        SubmitFeature --> DevBranch
        DevBranch --> RunTests["Run_pytest_Tests"]
        RunTests --> MypyCheck["Run_mypy_Type_Checking"]
        MypyCheck --> PR["Open_Pull_Request"]
    end
```
Sources: [.github/ISSUE_TEMPLATE/bug-report.md](), [.github/ISSUE_TEMPLATE/feature-request.md]()

## Development Environment Setup and Architecture Context
Developers should understand the core application entrypoints and dependency injection containers when setting up their local environments. The system relies heavily on dependency injection and modular workflow execution.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        Main["main.py"] --> Container["framework/ioc/container.py"]
        Container --> Inject["framework/ioc/inject.py"]
        Container --> Executor["framework/workflow/core/execution/executor.py"]
        Executor --> Blocks["framework/workflow/core/block/base.py"]
        Executor --> Registry["framework/workflow/core/block/registry.py"]
        Dispatcher["framework/workflow/core/dispatch/dispatcher.py"] --> Rule["framework/workflow/core/dispatch/rule.py"]
        Memory["framework/memory/memory_manager.py"] --> ChatMemory["framework/workflow/implementations/blocks/memory/chat_memory.py"]
    end
```
Sources: [.cursor/rules/create-workflow.mdc:1-18]()

## Code Style and Standards
Kirara AI enforces specific coding conventions to maintain consistency across the codebase:
- Follow PEP 8 guidelines with 4 spaces for indentation.
- Use type hints for all function signatures and prefer Pydantic v2 models over raw dictionaries for input validation [.cursor/rules/create-workflow.mdc:30-47].
- Use the Receive an Object, Return an Object (RORO) pattern [.cursor/rules/create-workflow.mdc:26].
- Rely on the application's dependency injection container (`framework/ioc/container.py`) for managing state and shared resources [.cursor/rules/create-workflow.mdc:58].

Sources: [.cursor/rules/create-workflow.mdc:20-59]()

## Testing Guide
The project uses `pytest` for executing unit, integration, and API tests. Tests should be independent and located under the `tests/` directory mirroring the core modules.

Sources: [.github/dependabot.yml:1-11]()

## Pull Request Workflow
Submitting code changes requires passing all automated checks, including static type checking with `mypy` and running the test suite via `pytest`. PRs are reviewed against codebase standards before merging into the main branch.

Sources: [.github/ISSUE_TEMPLATE/bug-report.md](), [.github/ISSUE_TEMPLATE/feature-request.md]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/media/manager.py](kirara_ai/media/manager.py)
- [kirara_ai/memory/composes/__init__.py](kirara_ai/memory/composes/__init__.py)
- [kirara_ai/memory/composes/base.py](kirara_ai/memory/composes/base.py)
- [kirara_ai/memory/composes/builtin_composes.py](kirara_ai/memory/composes/builtin_composes.py)
- [kirara_ai/memory/memory_manager.py](kirara_ai/memory/memory_manager.py)
- [kirara_ai/memory/registry.py](kirara_ai/memory/registry.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [kirara_ai/web/api/workflow/models.py](kirara_ai/web/api/workflow/models.py)
- [kirara_ai/web/api/workflow/routes.py](kirara_ai/web/api/workflow/routes.py)
- [kirara_ai/workflow/core/execution/exceptions.py](kirara_ai/workflow/core/execution/exceptions.py)
- [kirara_ai/workflow/core/workflow/__init__.py](kirara_ai/workflow/core/workflow/__init__.py)
- [kirara_ai/workflow/core/workflow/base.py](kirara_ai/workflow/core/workflow/base.py)
- [kirara_ai/workflow/core/workflow/builder.py](kirara_ai/workflow/core/workflow/builder.py)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as a comprehensive reference manual defining codebase-specific terms, architectural entities, classes, protocols, and conceptual identifiers used throughout the `kirara-ai` framework, complete with direct code pointers and structural relationships.

---

## 1. Core Architecture & Dependency Injection

### DependencyContainer & ScopedContainer
The `DependencyContainer` is the core Inversion of Control (IoC) container responsible for registering, managing, and resolving component dependencies across the application lifecycle. `ScopedContainer` extends or scopes container resolution for request-specific or session-specific contexts (such as web requests or workflow executions).
- Code pointers: `kirara_ai/ioc/container.py` [kirara_ai/ioc/container.py:1-50]()

### GlobalConfig
The top-level configuration aggregate class loaded from `config.yaml`, holding sub-configurations for memory (`GlobalConfig.memory`), LLM backends, web server settings, and logging.
- Code pointers: `kirara_ai/config/global_config.py:1-50]`, `kirara_ai/memory/memory_manager.py:28-28`

### Kirara Registry
A generalized pattern of registries (`BlockRegistry`, `WorkflowRegistry`, `ScopeRegistry`, `ComposerRegistry`, `DecomposerRegistry`) used throughout the framework to dynamically discover, register, and instantiate components by string keys or types.
- Code pointers: `kirara_ai/workflow/core/block/registry.py:1-40]`, `kirara_ai/memory/registry.py:1-30]()`

```mermaid
tocrt
title "Architecture and IoC Mapping"
graph TD
    subgraph "IoC & Config Space"
    A["DependencyContainer"] -->|manages| B["GlobalConfig"]
    A -->|resolves| C["Kirara Registry"]
    end
    subgraph "Registry Space"
    C -->|contains| D["BlockRegistry"]
    C -->|contains| E["WorkflowRegistry"]
    C -->|contains| F["ScopeRegistry"]
    end
```
Sources: `kirara_ai/ioc/container.py:1-50]`, `kirara_ai/config/global_config.py:1-50]`, `kirara_ai/workflow/core/block/registry.py:1-40]()`

---

## 2. Workflow & Execution Engine

### Block
The atomic unit of execution in a workflow. Every node in a workflow graph inherits from `Block`, defining input/output ports and executing specific business logic (e.g., LLM generation, message parsing, conditioning).
- Code pointers: `kirara_ai/workflow/core/block/__init__.py:1-20]`, `kirara_ai/workflow/core/workflow/builder.py:11-12]()`

### Wire
Represents a directed data connection between an output port of a source block (`source_block`, `source_output`) and an input port of a target block (`target_block`, `target_input`).
- Code pointers: `kirara_ai/workflow/core/workflow/base.py:20-32]()`

### WorkflowBuilder
A fluent domain-specific language (DSL) builder used to programmatically construct, configure, chain, parallelize, and serialize workflow graph structures into YAML definitions.
- Code pointers: `kirara_ai/workflow/core/workflow/builder.py:95-174]()`

### DispatchRule
Configuration rules and matching logic that evaluate incoming instant messaging (IM) events (such as keywords, sender IDs, or platform types) to automatically route messages to appropriate target workflows.
- Code pointers: `kirara_ai/workflow/core/workflow/builder.py:1-100]()`

```mermaid
tocrt
title "Workflow Entity Space"
graph LR
    A["WorkflowBuilder"] -->|builds| B["Workflow"]
    B -->|contains| C["Block"]
    B -->|contains| D["Wire"]
    E["DispatchRule"] -->|routes to| B
```
Sources: `kirara_ai/workflow/core/workflow/base.py:11-32]`, `kirara_ai/workflow/core/workflow/builder.py:95-174]()`

---

## 3. Instant Messaging & LLM Abstraction

### IMAdapter
The abstract protocol and manager layer (`IMManager`) responsible for integrating various instant messaging platforms (Telegram, WeChat, QQ, HTTP legacy) into a unified message format (`IMMessage`).
- Code pointers: `README.md:96-109]`, `kirara_ai/im/message.py:1-30]()`

### LLMBackendAdapter
The unified protocol interface that wraps different Large Language Model providers. It handles chat requests (`LLMChatRequest`), responses (`LLMChatResponse`), tool declarations, and streaming.
- Code pointers: `kirara_ai/llm/adapter.py:1-40]`, `kirara_ai/llm/format/request.py:11-38]()`

### Preset
Pre-bundled provider adapters and configurations (such as OpenAI, Claude, Gemini, Ollama, DeepSeek) residing in the plugin preset system that implement specific vendor API payloads and response parsing.
- Code pointers: `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-115]()`

### session_id
A unique string identifier used to partition and scope conversations, memory persistence, and client states across different platforms and chats (e.g., `friend-default_session`, `friend-123456`).
- Code pointers: `README.md:131-142]()`

```mermaid
tocrt
title "IM and LLM Integration Space"
graph TD
    A["IMManager"] -->|drives| B["IMAdapter"]
    B -->|produces| C["IMMessage"]
    C -->|triggers| D["Workflow"]
    D -->|invokes| E["LLMBackendAdapter"]
    E -->|uses| F["Preset"]
```
Sources: `README.md:96-142]`, `kirara_ai/llm/adapter.py:1-40]`, `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-115]()`

---

## 4. Media & Memory Management

### MediaManager
The subsystem responsible for registering, downloading, storing, and tracking media assets (images, audio, files) across local storage (`data/media/files`) and metadata files (`data/media/metadata`).
- Code pointers: `kirara_ai/media/manager.py:25-44]()`

### media_id
A unique content-addressable identifier generated via SHA-1 hashing of the binary media content, serving as the primary key in the media registry.
- Code pointers: `kirara_ai/media/manager.py:162-168]()`

### MemoryEntry
The structured record representation of a conversational turn or event stored within the memory subsystem, holding a sender (`ChatSender`), content string, timestamp, and metadata dictionary (such as `_media_ids` and tool calls).
- Code pointers: `kirara_ai/memory/composes/builtin_composes.py:47-56]()`

### Composer / Decomposer
Components responsible for serializing raw conversational objects (IM messages, LLM responses) into unified `MemoryEntry` instances (`MemoryComposer`), and reconstructing them back into model-consumable message lists (`MemoryDecomposer`).
- Code pointers: `kirara_ai/memory/composes/builtin_composes.py:16-95]`, `kirara_ai/memory/memory_manager.py:13-38]()`

```mermaid
tocrt
title "Media and Memory Flow"
graph LR
    A["MediaManager"] -->|generates| B["media_id"]
    C["MemoryComposer"] -->|produces| D["MemoryEntry"]
    D -->|managed by| E["MemoryManager"]
    E -->|uses| F["MemoryDecomposer"]
```
Sources: `kirara_ai/media/manager.py:25-168]`, `kirara_ai/memory/memory_manager.py:13-38]`, `kirara_ai/memory/composes/builtin_composes.py:16-95]()`

---

## 5. Plugins, Observability, and UI

### WebUI
The web-based management interface powered by Quart/FastAPI backend routes and frontend assets, providing workflow editing, model management, plugin marketplaces, and diagnostics.
- Code pointers: `README.md:58-75]`, `kirara_ai/web/api/workflow/routes.py:1-40]()`

### MCP (Model Context Protocol)
The integration module supporting MCP servers, managers, and tools that allow LLMs to dynamically interact with external contexts and execution capabilities.
- Code pointers: `pyproject.toml:55-55]()`

### Tracer
The observability subsystem (`LLMTracer`, tracing manager, and decorators) that records, logs, and exposes LLM execution telemetry, token usage, and latency metrics via REST APIs.
- Code pointers: `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:17-17]`

### frpc
The bundled intranet-penetration plugin that manages `frpc` binaries, configurations, and administrative routes to expose local development instances to external webhook platforms.
- Code pointers: `.gitignore:24-24]`

```mermaid
tocrt
title "WebUI, Plugins, and Tracing Space"
graph TD
    A["WebUI"] -->|calls REST API| B["Workflow Routes"]
    C["MCP"] -->|provides tools| D["LLMBackendAdapter"]
    E["Tracer"] -->|monitors| D
    F["frpc"] -->|exposes| A
```
Sources: `README.md:58-94]`, `pyproject.toml:55-59]`, `kirara_ai/web/api/workflow/routes.py:1-40]`, `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:17-17]`