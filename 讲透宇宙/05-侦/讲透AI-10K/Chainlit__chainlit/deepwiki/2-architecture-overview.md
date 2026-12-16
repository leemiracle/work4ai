<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [frontend/index.html](frontend/index.html)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [libs/copilot/package.json](libs/copilot/package.json)
- [libs/copilot/pnpm-lock.yaml](libs/copilot/pnpm-lock.yaml)
- [libs/react-client/package.json](libs/react-client/package.json)
- [libs/react-client/pnpm-lock.yaml](libs/react-client/pnpm-lock.yaml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level overview of Chainlit's system architecture, describing how the backend, frontend, data layer, and integration subsystems fit together to support conversational AI applications. As a parent architecture page, this section introduces major subsystems and links to detailed child pages for deeper technical dives.

For detailed information about specific subsystems, refer to the child pages:
- Python backend architecture: see [Backend Architecture](#2.1)
- React/TypeScript frontend architecture: see [Frontend Architecture](#2.2)
- WebSocket-based real-time communication: see [Real-time Communication](#2.3)

Sources: `[backend/chainlit/server.py:90-196]`, `[backend/chainlit/config.py:24-27]`

## Three-Layer Architecture

Chainlit follows a three-tier architecture separating presentation, application logic, and data persistence:

Title: System Architecture Layers
```mermaid
graph TB
    subgraph "Presentation Layer"
        FrontendApp["@chainlit/app<br/>(React Application)"]
        CopilotWidget["@chainlit/copilot<br/>(Embeddable Widget)"]
        ReactClient["@chainlit/react-client<br/>(WebSocket Client Library)"]
    end
    
    subgraph "Application Layer"
        FastAPIApp["FastAPI Application<br/>(chainlit.server.app)"]
        SocketIOServer["socketio.AsyncServer<br/>(chainlit.server.sio)"]
        ConfigSystem["ChainlitConfig<br/>(chainlit.config.config)"]
        CallbackRegistry["CodeSettings<br/>(config.code)"]
        SessionManager["WebsocketSession<br/>(chainlit.session.WebsocketSession)"]
    end
    
    subgraph "Data Persistence Layer"
        DataLayerInterface["BaseDataLayer<br/>(chainlit.data.base.BaseDataLayer)"]
        ChainlitDB["ChainlitDataLayer<br/>(PostgreSQL + asyncpg)"]
        SQLAlchemyDB["SQLAlchemyDataLayer<br/>(Multi-DB via SQLAlchemy)"]
        DynamoDB["DynamoDBDataLayer<br/>(AWS DynamoDB)"]
        StorageClient["BaseStorageClient<br/>(S3, GCS, Azure)"]
    end
    
    subgraph "Integration Layer"
        LangChainTracer["LangchainTracer<br/>(chainlit.langchain.callbacks)"]
        LlamaIndexHandler["LlamaIndexCallbackHandler<br/>(chainlit.llama_index.callbacks)"]
        OpenAIInstrument["instrument_openai()<br/>(chainlit.openai)"]
        MistralAIInstrument["instrument_mistralai()<br/>(chainlit.mistralai)"]
    end
    
    ReactClient -->|"Socket.IO Client"| SocketIOServer
    FrontendApp --> ReactClient
    CopilotWidget --> ReactClient
    
    SocketIOServer --> SessionManager
    FastAPIApp --> ConfigSystem
    FastAPIApp --> SessionManager
    CallbackRegistry -->|"@cl.on_message<br/>@cl.on_chat_start"| SessionManager
    
    FastAPIApp --> DataLayerInterface
    DataLayerInterface --> ChainlitDB
    DataLayerInterface --> SQLAlchemyDB
    DataLayerInterface --> DynamoDB
    ChainlitDB -.optional.-> StorageClient
    SQLAlchemyDB -.optional.-> StorageClient
    
    CallbackRegistry --> LangChainTracer
    CallbackRegistry --> LlamaIndexHandler
    CallbackRegistry --> OpenAIInstrument
    CallbackRegistry --> MistralAIInstrument
```
Sources: `[backend/chainlit/server.py:228-232]`, `[backend/chainlit/config.py:24-27]`, `[frontend/package.json:1-14]`, `[libs/react-client/package.json:1-31]`

## Package Structure

Chainlit is organized as a monorepo combining Python backend packages and TypeScript/JavaScript frontend packages.

Title: Monorepo Package Structure
```mermaid
graph TB
    subgraph "Repository Root"
        BackendPkg["backend/<br/>(Python Package)"]
        FrontendPkg["frontend/<br/>(@chainlit/app)"]
        ReactClientPkg["libs/react-client/<br/>(@chainlit/react-client)"]
        CopilotPkg["libs/copilot/<br/>(@chainlit/copilot)"]
    end
    
    subgraph "Backend Distribution"
        PyPIPackage["chainlit on PyPI"]
        EmbeddedFrontend["Embedded: frontend/dist/"]
        EmbeddedCopilot["Embedded: copilot/dist/"]
    end
    
    subgraph "Frontend Distribution"
        NPMReactClient["@chainlit/react-client on npm"]
    end
    
    BackendPkg -->|"uv build / hatchling"| PyPIPackage
    FrontendPkg -->|"pnpm build → embedded"| EmbeddedFrontend
    CopilotPkg -->|"pnpm build → embedded"| EmbeddedCopilot
    EmbeddedFrontend --> PyPIPackage
    EmbeddedCopilot --> PyPIPackage
    
    ReactClientPkg -->|"tsup build"| NPMReactClient
    FrontendPkg -.workspace dependency.-> ReactClientPkg
    CopilotPkg -.workspace dependency.-> ReactClientPkg
```
Sources: `[backend/chainlit/server.py:198-216]`, `[frontend/package.json:1-14]`, `[libs/react-client/package.json:1-31]`

## Backend Architecture

The Python backend is powered by FastAPI for HTTP endpoints and `python-socketio` for asynchronous real-time event distribution. It manages application startup/shutdown via `lifespan` [backend/chainlit/server.py:90-95](), loads project configuration from `config.toml`, and maps incoming requests to user-defined decorators like `@cl.on_message` [backend/chainlit/callbacks.py:145-166]() and `@cl.on_chat_start`.

For detailed information on FastAPI routing, session management, and request flows, see [Backend Architecture](#2.1).

Sources: `[backend/chainlit/server.py:90-196]`, `[backend/chainlit/callbacks.py:145-166]`

## Frontend Architecture

The frontend layer is built with React, TypeScript, Vite, and Tailwind CSS. State management across components relies heavily on Recoil atoms. The `@chainlit/react-client` library acts as the bridge between React components and the backend WebSocket server, providing hooks such as `useChatSession`, `useChatInteract`, and `useChatMessages`.

For detailed information about component hierarchies and state flows, see [Frontend Architecture](#2.2).

Sources: `[frontend/package.json:1-78]`, `[libs/react-client/package.json:1-60]`

## Real-time Communication

Real-time interaction relies entirely on WebSockets via Socket.IO. Connection lifecycles, session identification (`sid`), and event serialization between the Python backend (`sio`) and the React client are handled asynchronously. Events such as token streaming, step execution updates, and action callbacks flow over this persistent channel.

For detailed information about event schemas and session lifecycle, see [Real-time Communication](#2.3).

Sources: `[backend/chainlit/server.py:228-232]`, `[libs/react-client/package.json:56]`

## Data Layer Abstraction

The data persistence layer uses the Strategy pattern through the `BaseDataLayer` interface to support multiple database backends, including PostgreSQL, SQLAlchemy-compatible databases, and DynamoDB. Storage clients handle binary attachments such as images, documents, and audio files.

Title: Data Layer Abstraction Hierarchy
```mermaid
graph TB
    subgraph "Abstract Interface"
        BaseDataLayer["BaseDataLayer<br/>chainlit.data.base.BaseDataLayer"]
        Methods["create_step()<br/>update_step()<br/>get_thread()<br/>update_thread()"]
    end
    
    subgraph "Implementations"
        ChainlitDataLayer["ChainlitDataLayer<br/>(PostgreSQL + asyncpg)"]
        SQLAlchemyDataLayer["SQLAlchemyDataLayer<br/>(SQLAlchemy)"]
        DynamoDBDataLayer["DynamoDBDataLayer<br/>(AWS DynamoDB)"]
    end
    
    BaseDataLayer --> Methods
    BaseDataLayer --> ChainlitDataLayer
    BaseDataLayer --> SQLAlchemyDataLayer
    BaseDataLayer --> DynamoDBDataLayer
```
Sources: `[backend/chainlit/config.py:24]`, `[backend/chainlit/server.py:57-58]`

## Configuration System

Configuration is loaded from `config.toml` at application startup using Pydantic models (`ChainlitConfig`) to validate project settings, feature flags, UI properties, and integration rules.

Title: Configuration System Structure
```mermaid
graph TB
    subgraph "Configuration Sections"
        ProjectSettings["[project]<br/>user_env, session_timeout"]
        FeaturesSettings["[features]<br/>audio, mcp, spontaneous_file_upload"]
        UISettings["[UI]<br/>name, theme, cot"]
    end
    
    ConfigInstance["ChainlitConfig<br/>chainlit.config.config"]
    TOMLFile["config.toml"]
    
    TOMLFile --> ConfigInstance
    ConfigInstance --> ProjectSettings
    ConfigInstance --> FeaturesSettings
    ConfigInstance --> UISettings
```
Sources: `[backend/chainlit/config.py:68-221]`, `[backend/chainlit/config.py:52]`

---

