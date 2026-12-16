# Page: Introduction to Chainlit

# Introduction to Chainlit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [backend/README.md](backend/README.md)
- [backend/chainlit/version.py](backend/chainlit/version.py)
- [backend/pyproject.toml](backend/pyproject.toml)
- [images/quick-start.png](images/quick-start.png)

</details>



## Purpose and Scope

Chainlit is a full-stack Python framework for building production-ready conversational AI applications. It provides a bridge between complex LLM logic and a polished user interface, offering:

- A **Python backend** (`fastapi`, `python-socketio`) for defining conversational logic via decorator-based callbacks [backend/pyproject.toml:38-41]().
- A **React/TypeScript frontend** with real-time message streaming, multimodal support, and interactive elements.
- **Pluggable integrations** with major LLM frameworks including LangChain, LlamaIndex, OpenAI, and MistralAI [backend/pyproject.toml:80-83]().
- **Data persistence** via a flexible data layer supporting PostgreSQL, SQLAlchemy, and cloud storage providers (S3, GCS, Azure) [backend/pyproject.toml:103-111]().
- **Enterprise features** such as OAuth authentication, multi-platform deployment (Slack, Discord, Teams), and Model Context Protocol (MCP) support [backend/pyproject.toml:45](), [backend/pyproject.toml:88-90]().

For detailed setup, see [Getting Started](#1.1). For fundamental building blocks, see [Core Concepts](#1.2).

Sources: [backend/pyproject.toml:1-60](), [README.md:1-119](), [CHANGELOG.md:1-100]()

---

## System Overview

### High-Level Architecture
The following diagram illustrates how Chainlit bridges the gap between Python code entities and the Natural Language interface.

```mermaid
graph TB
    subgraph "Natural Language Space (UI)"
        ChatUI["Chat Interface<br/>React Frontend"]
        Composer["MessageComposer<br/>Input & Attachments"]
        ThreadList["Thread History<br/>Sidebar"]
        ModePicker["Mode Selection<br/>Model/Approach Picker"]
    end
    
    subgraph "Code Entity Space (Backend)"
        Server["chainlit.server<br/>FastAPI App"]
        Socket["AsyncServer<br/>Socket.IO Handler"]
        Session["WebsocketSession<br/>Session State"]
        CLI["chainlit.cli<br/>Command Line Interface"]
        
        subgraph "Logic Hooks"
            OnMsg["@cl.on_message"]
            OnStart["@cl.on_chat_start"]
            OnStep["@cl.step"]
            OnAudio["@cl.on_audio_chunk"]
        end
        
        subgraph "Data Persistence"
            CDL["ChainlitDataLayer<br/>asyncpg / PostgreSQL"]
            SDL["SQLAlchemyDataLayer<br/>SQLAlchemy"]
            Storage["S3StorageClient<br/>Boto3"]
        end
    end
    
    CLI -->|runs| Server
    ChatUI <-->|WebSocket| Socket
    Socket <--> Session
    Session <--> OnMsg
    Session <--> OnStart
    OnStep <--> Session
    ModePicker -->|sets| Session
    
    OnMsg --> CDL
    OnMsg --> SDL
    CDL --> Storage
```

**Architecture Layers:**

1. **Application Layer**: Developer-defined Python logic using decorators like `@cl.on_message` [README.md:77-78]() and `@cl.step` [README.md:70-71]().
2. **Framework Layer**: A FastAPI server instance managing WebSocket connections via `python-socketio` [backend/pyproject.toml:38-41]().
3. **UI Layer**: A React-based frontend that communicates via the `@chainlit/react-client` library [CHANGELOG.md:57]().
4. **Storage Layer**: Abstracted data access supporting multiple backends like `asyncpg` or `SQLAlchemy` [backend/pyproject.toml:104-105]().

Sources: [backend/pyproject.toml:34-59](), [README.md:61-104](), [CHANGELOG.md:24-54]()

---

## Core Concepts

### Message and Element Abstractions
Chainlit uses a structured hierarchy to manage the flow of information between the LLM and the user.

```mermaid
graph LR
    subgraph "Core Objects"
        Message["cl.Message<br/>Final User/AI Text"]
        Step["cl.Step<br/>Intermediate Logic/Tools"]
        Element["cl.Element<br/>Files/Images/Charts"]
        TaskList["cl.TaskList<br/>Execution Progress"]
    end

    subgraph "Code Definitions"
        MsgClass["chainlit.message.Message"]
        StepClass["chainlit.step.Step"]
        ElemClass["chainlit.element.Element"]
        TaskClass["chainlit.tasklist.TaskList"]
    end

    Message --- MsgClass
    Step --- StepClass
    Element --- ElemClass
    TaskList --- TaskClass

    Message -->|contains| Step
    Step -->|references| Element
    TaskList -->|tracks| Step
```

- **Message**: The primary unit of communication. Sent to the UI using `await cl.Message(content=...).send()` [README.md:94]().
- **Step**: Represents intermediate operations (e.g., tool calls). Supports an `auto_collapse` parameter.
- **Element**: Non-textual content such as `Audio`, `Image`, or `Dataframe` (supporting `polars.DataFrame`).
- **TaskList**: A specialized UI component to track the status of multiple tasks.

Sources: [README.md:67-96]()

---

## Key Features (v2.12.0)

Based on the latest updates in `CHANGELOG.md`:

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **Security Hardening** | Critical command injection and SSRF fixes in the `/mcp` endpoint, requiring config changes for MCP users. | [CHANGELOG.md:9-29]() |
| **MCP Configuration** | Breaking changes to MCP configuration, requiring `[[features.mcp.servers]]` for stdio servers and explicit `enabled = true` for user-provided SSE/HTTP connections. | [CHANGELOG.md:92-106]() |
| **Dependency Updates** | Backend minimum versions raised for `mcp`, `pydantic`, `pydantic-settings`, `pyjwt`, `python-multipart`, and numerous vulnerable JS dependencies pinned to patched ranges. | [CHANGELOG.md:48-56]() |
| **OAuth Improvements** | Redirect OAuth login failures to the login page with a friendly error. | [CHANGELOG.md:76-77]() |
| **Element Handling** | Improved rendering of file elements with `null` mime and reconstruction of uploaded PDFs as `Pdf` elements. | [CHANGELOG.md:78-79]() |
| **Localized Tooltips** | Added localized tooltips to the settings icon. | [CHANGELOG.md:60]() |
| **Azure Bot Support** | Support for single-tenant Azure Bot registrations for Teams via `TEAMS_APP_TENANT_ID`. | [CHANGELOG.md:62]() |

Sources: [CHANGELOG.md:7-130](), [backend/pyproject.toml:34-59]()

---

## Technology Stack

### Backend (Python)
- **Server**: FastAPI, Starlette, and Uvicorn [backend/pyproject.toml:38-40]().
- **Real-time**: `python-socketio` [backend/pyproject.toml:41]().
- **CLI**: Click-based interface for running and managing apps [backend/pyproject.toml:47](), [backend/pyproject.toml:73]().
- **Data**: `pydantic` for validation and `asyncpg`/`SQLAlchemy` for persistence [backend/pyproject.toml:49](), [backend/pyproject.toml:104-105]().

### Frontend (TypeScript/React)
- **Client Library**: `@chainlit/react-client` for custom UI implementations [CHANGELOG.md:57]().
- **State**: Recoil-based state management.

Sources: [backend/pyproject.toml:1-60](), [CHANGELOG.md:24-54]()

---

## Next Steps

- [Getting Started](#1.1) — Learn how to install Chainlit using `pip` and run your first application.
- [Core Concepts](#1.2) — Deep dive into the event-driven model, message lifecycles, and the element system.

Sources: [README.md:40-104]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/uv-python-install/action.yaml](.github/actions/uv-python-install/action.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/README.md](backend/README.md)
- [backend/build.py](backend/build.py)
- [backend/chainlit/sample/hello.py](backend/chainlit/sample/hello.py)
- [cypress/support/run.ts](cypress/support/run.ts)

</details>



This page guides you through initial setup, installation, and the basic development workflow for Chainlit. It covers both standard user installation and the environment configuration required for contributors working on the framework itself.

---

## Purpose and Scope

Chainlit is a conversational AI framework designed to bridge the gap between Python-based LLM logic and interactive web interfaces. This guide focuses on the initial environment setup using modern tooling like `uv` and `pnpm`, running a basic application, and understanding the high-level code execution flow.

Sources: [backend/README.md:1-6](), [CONTRIBUTING.md:1-3]()

---

## Prerequisites

Developing or running Chainlit requires the following minimum tool versions:

| Requirement | Minimum Version | Notes |
|------------|-----------------|-------|
| Python | 3.10 | Framework supports up to recent Python versions. [CONTRIBUTING.md:30]() |
| Node.js | 20+ (24 recommended) | Required for frontend builds and UI development. [CONTRIBUTING.md:32](), [.github/copilot-instructions.md:192]() |
| uv | Latest | Recommended Python package manager. [CONTRIBUTING.md:31]() |
| pnpm | Latest / 9+ | Required for managing Node.js packages in the workspace. [CONTRIBUTING.md:33]() |

Sources: [CONTRIBUTING.md:28-34](), [.github/copilot-instructions.md:189-194]()

---

## Installation

### User Installation
For developers building applications with Chainlit, install the core package via `pip` or `uv`:

```bash
# Using uv (recommended)
uv pip install chainlit

# Using standard pip
pip install chainlit
```
Sources: [backend/README.md:43-44]()

### Optional Dependencies
Chainlit provides extras for advanced data layers and storage providers:

```bash
# Install with all data layer and storage providers
uv pip install chainlit[custom-data]
```
Sources: [.github/copilot-instructions.md:26]()

### Development Version
To install the latest in-development version directly from GitHub:
```sh
pip install git+https://github.com/Chainlit/chainlit.git#subdirectory=backend/
```
*(This requires Node.js and pnpm installed on your system to build the frontend assets).*

Sources: [backend/README.md:52-58]()

---

## Creating Your First Application

### Hello World Example
Create a file named `app.py`. Chainlit uses decorators to register event-driven callbacks for session initialization and user messages.

```python
import chainlit as cl

@cl.on_chat_start
async def start():
    await cl.Message(content="Hello! I am your Chainlit assistant.").send()

@cl.on_message
async def main(message: cl.Message):
    await cl.Message(content=f"You said: {message.content}").send()
```
Sources: [backend/chainlit/sample/hello.py:1-12](), [.github/copilot-instructions.md:146-156]()

### Running the App
Execute the app using the CLI runner with hot-reloading (`-w`):

```bash
chainlit run app.py -w
```

The application will launch and be accessible at `http://127.0.0.1:8000`.

Sources: [backend/README.md:97-102]()

---

## Natural Language to Code Entity Space: CLI Execution

When you run `chainlit run`, the CLI routes execution through Python entry points to boot the FastAPI server and watch for file modifications.

### CLI Execution Flow
```mermaid
graph TD
    User[""TerminalCommand: chainlit run app.py""] --> CLI[""Function: main() in backend/chainlit/cli/__init__.py""]
    CLI --> RunCmd[""Function: run_chainlit() in cypress/support/run.ts""]
    RunCmd --> Server[""FastAPI App: backend/chainlit/server.py""]
    Server --> UserCode[""User Script: app.py""]
    Server --> Assets[""Static Assets: backend/chainlit/frontend/dist""]
```
Sources: [backend/README.md:100](), [.github/copilot-instructions.md:60](), [cypress/support/run.ts:9-44]()

---

## Basic Development Workflow

### Real-Time Session Event Flow
Chainlit manages real-time communication over a Socket.IO connection. The underlying session state is tracked by `WebsocketSession`.

### WebSocket Lifecycle
```mermaid
sequenceDiagram
    participant UI as ReactFrontend
    participant SIO as SocketIOServer
    participant Session as WebsocketSession
    participant App as UserCode

    UI->>SIO: "connect"
    SIO->>Session: "init_session()"
    Session->>App: "Trigger @cl.on_chat_start"
    UI->>SIO: "ui_message"
    SIO->>App: "Trigger @cl.on_message"
    App->>UI: "cl.Message().send() via Emitter"
```
Sources: [.github/copilot-instructions.md:150-156](), [backend/chainlit/sample/hello.py:6-12]()

---

## Development Setup (For Contributors)

If you are contributing directly to Chainlit source code, follow these steps to set up a local development environment.

### 1. Set up the Repository
Fork and clone the repository, then add the upstream remote:
```bash
git clone https://github.com/YOUR_USERNAME/chainlit.git
cd chainlit
git remote add upstream https://github.com/Chainlit/chainlit.git
```
Sources: [CONTRIBUTING.md:43-61]()

### 2. Install Dependencies
Install Python dependencies using `uv` and Node.js dependencies using `pnpm`:
```bash
# Install Python dependencies and extras
uv sync --all-packages --all-extras --dev

# Install Node.js monorepo dependencies
pnpm install --frozen-lockfile
```
*(The build system uses `backend/build.py` via Hatchling to compile the frontend assets during package installation).*

Sources: [CONTRIBUTING.md:73-79](), [backend/build.py:108-110]()

### 3. Running from Source
Start a sample app in headless mode (`-h`) so it can connect to a separate frontend dev server:
```bash
cd backend
uv run chainlit run chainlit/sample/hello.py -h
```
Sources: [CONTRIBUTING.md:83-89](), [.github/copilot-instructions.md:60]()

### 4. Starting the UI from Source
In a separate terminal, launch the Vite-powered React frontend dev server:
```bash
cd frontend
pnpm run dev
```
The frontend runs at `http://localhost:5173/` and communicates with the backend server at `http://localhost:8000`.

Sources: [CONTRIBUTING.md:99-104](), [.github/copilot-instructions.md:64-66]()

---

## Testing Workflow

### Backend Unit Tests
Run backend tests using `pytest` inside the `backend/` directory:
```bash
cd backend
uv run pytest --cov=chainlit/
```
Sources: [CONTRIBUTING.md:151-153](), [.github/copilot-instructions.md:39-42]()

### Frontend Unit Tests
Run frontend tests using `pnpm`:
```bash
cd frontend
pnpm test
```
Sources: [CONTRIBUTING.md:161](), [.github/copilot-instructions.md:46-48]()

### End-to-End (E2E) Tests
E2E testing uses Cypress to test the integrated stack. The `runChainlit` helper utility manages server lifecycles during test execution.
```bash
# Run headless E2E tests
pnpm test:e2e

# Run interactive Cypress UI
pnpm test:e2e:interactive
```
Sources: [CONTRIBUTING.md:172-185](), [cypress/support/run.ts:9-11]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [backend/chainlit/types.py](backend/chainlit/types.py)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



This page details the fundamental building blocks of Chainlit applications: Messages, Steps, Elements, Threads, Chat Profiles, Callbacks, Modes, and the event-driven architecture model. These concepts form the core infrastructure developers use to build conversational AI applications.

---

## The Event-Driven Model

Chainlit operates on an asynchronous, event-driven model powered by Socket.IO and FastAPI. The backend reacts to client-side actions and lifecycle events by dispatching decorated Python callback functions.

### Core Lifecycle Management
The event system routes client connection, message submission, audio streaming, and thread resumption events to registered handlers. Data persistence and emitter operations run asynchronously within these event loops.

**Sources:** [backend/chainlit/data/__init__.py:14-111]()

---

## Messages

Messages represent textual or structured interactions sent between the user and the assistant. All message classes inherit from `MessageBase` [backend/chainlit/message.py:31-49]().

### Message Hierarchy
```mermaid
graph TD
    MessageBase["MessageBase"]
    Message["Message"]
    AskUserMessage["AskUserMessage"]
    AskFileMessage["AskFileMessage"]
    AskActionMessage["AskActionMessage"]
    
    MessageBase --> Message
    MessageBase --> AskUserMessage
    MessageBase --> AskFileMessage
    MessageBase --> AskActionMessage
```
**Sources:** [backend/chainlit/message.py:31-210]()

### Key Message Methods and Flow
- **Streaming Tokens**: `msg.stream_token(token)` streams incremental text updates to the frontend via `context.emitter.stream_start` and `context.emitter.send_token` [backend/chainlit/message.py:177-200]().
- **Persistence**: Messages are saved through the data layer interface via `_create()` and `update()` methods [backend/chainlit/message.py:100-124](), [backend/chainlit/message.py:145-157]().

**Sources:** [backend/chainlit/message.py:1-210]()

---

## Steps

Steps represent discrete logical operations or execution phases (such as tool calls, LLM generation, or data retrieval), providing a hierarchical reasoning tree (Chain of Thought).

### Natural Language Space to Code Entity Space: Steps
This diagram bridges user-facing UI elements with the backend Python classes and React client types.

```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        UINode["'Assistant is thinking...'"]
        UIStepDisplay["Step Component (Accordion / Status)"]
    end

    subgraph "Code Entity Space (backend/chainlit/step.py)"
        StepClass["class Step"]
        StepDecorator["@step"]
        StepDictType["StepDict (TypedDict)"]
    end

    subgraph "Frontend Space (libs/react-client/src/types/step.ts)"
        IStepInterface["interface IStep"]
        StepReactComponent["<Step /> (Step.tsx)"]
    end

    UINode --> StepClass
    StepDecorator --> StepClass
    StepClass --> StepDictType
    StepDictType --> IStepInterface
    IStepInterface --> StepReactComponent
    UIStepDisplay --> StepReactComponent
```
**Sources:** [backend/chainlit/step.py:79-170](), [backend/chainlit/step.py:173-218](), [libs/react-client/src/types/step.ts:1-40](), [frontend/src/components/chat/Messages/Message/Step.tsx:1-108]()

### Step Lifecycle and Decorator
- Functions wrapped with `@step` automatically create a `Step` context, capturing arguments as `step.input` and results as `step.output` [backend/chainlit/step.py:79-170]().
- Parameters like `auto_collapse` control UI behavior when execution completes [backend/chainlit/step.py:212](), [frontend/src/components/chat/Messages/Message/Step.tsx:37-41]().

**Sources:** [backend/chainlit/step.py:1-218](), [frontend/src/components/chat/Messages/Message/Step.tsx:1-108]()

---

## Elements

Elements represent rich attachments (such as files, images, PDFs, or custom views) associated with messages or steps.

### Natural Language Space to Code Entity Space: Elements
```mermaid
graph LR
    subgraph "UI Space"
        UIElement["Element Side View / PDF Viewer"]
    end

    subgraph "Code Entity Space (backend/chainlit/element.py)"
        ElementBase["Element Base Classes"]
        TextElement["Text (LlamaIndex sources)"]
    end

    subgraph "Frontend Space"
        ElementSideView["ElementSideView.tsx"]
    end

    UIElement --> ElementSideView
    ElementBase --> ElementSideView
    TextElement --> ElementBase
```
**Sources:** [backend/chainlit/llama_index/callbacks.py:119-144](), [frontend/src/pages/Page.tsx:1-77]()

---

## Threads and Data Layers

Chainlit tracks session state and persistent conversation history via threads and data layers.

### Data Layer Initialization
The `get_data_layer()` factory function initializes the active persistence layer based on configuration files (`config.toml`), environment variables (`DATABASE_URL`, `LITERAL_API_KEY`), or cloud storage options (AWS S3, GCS, Azure Blob Storage) [backend/chainlit/data/__init__.py:14-111]().

```mermaid
graph TD
    GetDL["get_data_layer()"] --> CheckConfig["config.code.data_layer"]
    GetDL --> CheckDB["DATABASE_URL env"]
    GetDL --> CheckLiteral["LITERAL_API_KEY env"]
    
    CheckDB --> ChainlitDL["ChainlitDataLayer + StorageClient"]
    CheckLiteral --> LiteralDL["LiteralDataLayer"]
```
**Sources:** [backend/chainlit/data/__init__.py:14-111]()

---

## Chat Profiles and Configuration

Chat Profiles and project settings configure user interaction options, authentication requirements, UI layouts, and starter prompts.

### Configuration Schema
The `IChainlitConfig` and `ChatProfile` interfaces define UI features, audio settings, and profile lists sent to the frontend client [libs/react-client/src/types/config.ts:1-106]().

| Configuration Property | Type | Description |
|------------------------|------|-------------|
| `chatProfiles` | `ChatProfile[]` | Available model or prompt configurations for new chats [libs/react-client/src/types/config.ts:14-21]() |
| `features` | `object` | Feature flags including audio, MCP servers, and file uploads [libs/react-client/src/types/config.ts:69-94]() |
| `ui` | `object` | Theme settings, layouts, and custom header links [libs/react-client/src/types/config.ts:39-68]() |

**Sources:** [libs/react-client/src/types/config.ts:1-106](), [frontend/src/components/header/index.tsx:1-130]()

---

## Callbacks and Framework Integrations

Chainlit integrates directly with LLM orchestration frameworks to map execution traces to Chainlit Steps and Generations.

### LangChain Integration
`FinalStreamHelper` and `GenerationHelper` manage final answer token extraction and chat/completion generation serialization [backend/chainlit/langchain/callbacks.py:22-143]().

### LlamaIndex Integration
`LlamaIndexCallbackHandler` extends LlamaIndex token counters, translating events like `CBEventType.LLM`, `CBEventType.FUNCTION_CALL`, and `CBEventType.RETRIEVE` into asynchronous Chainlit `Step` creation and updates [backend/chainlit/llama_index/callbacks.py:23-145]().

**Sources:** [backend/chainlit/langchain/callbacks.py:1-184](), [backend/chainlit/llama_index/callbacks.py:1-185]()

---

# Page: Architecture Overview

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

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/chainlit/session.py](backend/chainlit/session.py)
- [backend/chainlit/socket.py](backend/chainlit/socket.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [backend/tests/test_socket.py](backend/tests/test_socket.py)
- [cypress/e2e/header_auth/spec.cy.ts](cypress/e2e/header_auth/spec.cy.ts)
- [libs/react-client/README.md](libs/react-client/README.md)

</details>



## Purpose and Scope

This document details the Python backend architecture of Chainlit, covering the FastAPI HTTP server, Socket.IO real-time WebSocket communication layer, session management (`WebsocketSession`), configuration system (`ChainlitConfig`), callback registration (`callbacks.py`), and the request processing flow.

---

## Core Server Components

The backend is built on **FastAPI** for HTTP endpoints and asset serving, combined with **Socket.IO** (`socketio.AsyncServer`) for bi-directional WebSocket communication. Both servers run within a single ASGI application.

### Server Initialization & ASGI Mounting

```mermaid
graph TB
    subgraph "Code Entity Space: backend/chainlit/server.py"
        app["FastAPI(lifespan=lifespan)"]
        sio["socketio.AsyncServer"]
        asgi_app["socketio.ASGIApp(socketio_server=sio)"]
        mount["app.mount(SOCKET_IO_PATH, asgi_app)"]
        router["APIRouter(prefix=config.run.root_path)"]
        
        app --> sio
        sio --> asgi_app
        asgi_app --> mount
        app --> router
    end
    
    subgraph "Lifespan Events & Tasks"
        startup["lifespan(app) Startup"]
        shutdown["lifespan(app) Shutdown"]
        
        startup --> config_startup["config.code.on_app_startup()"]
        startup --> browser["webbrowser.open(url)"]
        startup --> watch["awatch(config.root)"]
        startup --> discord["client.start(DISCORD_BOT_TOKEN)"]
        startup --> slack["start_socket_mode()"]
        
        shutdown --> config_shutdown["config.code.on_app_shutdown()"]
        shutdown --> cleanup["data_layer.close()"]
        shutdown --> rmtree["shutil.rmtree(FILES_DIRECTORY)"]
    end
    
    app -.-> startup
    app -.-> shutdown
```

**Server Setup and Lifespan Flow**

Sources: [backend/chainlit/server.py:91-197]()

The FastAPI application initializes with a custom `lifespan` asynchronous context manager [backend/chainlit/server.py:91-197]() that handles application-level startup and teardown hooks. Socket.IO is integrated by mounting `socketio.ASGIApp` onto the FastAPI app instance.

**Startup sequence:**
1. Executes `config.code.on_app_startup()` if defined [backend/chainlit/server.py:93-94]().
2. Resolves host and port from configuration settings [backend/chainlit/server.py:96-104]().
3. Opens a browser window if `config.run.headless` is false [backend/chainlit/server.py:108-111]().
4. Starts file-watching via `watchfiles.awatch` if `config.run.watch` is enabled, monitoring `.py`, `config.toml`, and `chainlit.md` files [backend/chainlit/server.py:116-149]().
5. Initializes Discord and Slack background bot tasks if respective environment variables (`DISCORD_BOT_TOKEN`, `SLACK_BOT_TOKEN`) are present [backend/chainlit/server.py:151-164]().

**Shutdown sequence:**
1. Executes `config.code.on_app_shutdown()` if defined [backend/chainlit/server.py:170-171]().
2. Cancels active background tasks (watch, discord, slack) [backend/chainlit/server.py:173-185]().
3. Closes data layer persistence connections via `await data_layer.close()` [backend/chainlit/server.py:186-187]().
4. Cleans up temporary uploaded files in `FILES_DIRECTORY` [backend/chainlit/server.py:191-192]().
5. Forces process termination with `os._exit(0)` to prevent lingering AnyIO worker threads [backend/chainlit/server.py:195]().

---

## Configuration System

### ChainlitConfig Hierarchy

```mermaid
graph LR
    ChainlitConfig["ChainlitConfig"]
    RunSettings["RunSettings"]
    UISettings["UISettings"]
    FeaturesSettings["FeaturesSettings"]
    ProjectSettings["ProjectSettings"]
    CodeSettings["CodeSettings"]
    
    ChainlitConfig --> RunSettings
    ChainlitConfig --> UISettings
    ChainlitConfig --> FeaturesSettings
    ChainlitConfig --> ProjectSettings
    ChainlitConfig --> CodeSettings
    
    RunSettings --> module_name["module_name"]
    CodeSettings --> on_chat_start["on_chat_start"]
    CodeSettings --> on_message["on_message"]
    CodeSettings --> action_callbacks["action_callbacks"]
```

**Configuration Class Structure**

Sources: [backend/chainlit/config.py:436-505]()

The `ChainlitConfig` class aggregates system settings using Pydantic models:
- **RunSettings**: Controls runtime options like server host, port, headless mode, and file watching.
- **UISettings**: Defines UI appearance, assistant name, custom build paths, and themes.
- **FeaturesSettings**: Toggles feature flags (e.g., audio, MCP servers, file upload limits, markdown rendering).
- **ProjectSettings**: Manages session timeouts (`session_timeout`, `user_session_timeout`) and environment masking [backend/chainlit/config.py:70-93]().
- **CodeSettings**: Stores registered callbacks (`on_message`, `on_chat_start`, `action_callbacks`) [backend/chainlit/config.py:356-405]().

Sources: [backend/chainlit/config.py:436-505]()

---

## Session Management

### Session Class Hierarchy

```mermaid
classDiagram
    class BaseSession {
        +str id
        +str thread_id
        +str thread_id_to_resume
        +ClientType client_type
        +User user
        +Dict user_env
        +persist_file()
    }
    
    class WebsocketSession {
        +str socket_id
        +Callable emit
        +Callable emit_call
        +Dict mcp_sessions
        +restore(new_socket_id)
        +get_by_id(session_id)$
    }
    
    BaseSession <|-- WebsocketSession
```

**Session Class Inheritance**

Sources: [backend/chainlit/session.py:121-201](), [backend/chainlit/session.py:203-355]()

### WebsocketSession Lifecycle and Authentication

The `WebsocketSession` class tracks active WebSocket connections, mapping socket IDs to session data. 

1. **Connection & Authentication**: When a client connects (`@sio.on("connect")`), `_authenticate_connection()` validates the user token from cookies [backend/chainlit/socket.py:134-143]() and checks thread authorization if a `threadId` is supplied [backend/chainlit/socket.py:161-167]().
2. **Session Restoration**: `restore_existing_session()` checks if a `sessionId` matches an active or recently timed-out session [backend/chainlit/socket.py:53-72](). If valid and owned by the same user identifier, the session is restored with a new Socket.IO socket ID [backend/chainlit/socket.py:62-71]().
3. **User Environment**: Client environment variables are parsed and validated against `config.project.user_env` [backend/chainlit/socket.py:104-118]().

Sources: [backend/chainlit/socket.py:134-205](), [backend/chainlit/session.py:203-355]()

---

## Callback System

Chainlit provides a decorator-based API in `callbacks.py` to register application event handlers.

```mermaid
graph TB
    decorator["@cl.on_message"]
    user_func["async def handle_message(msg)"]
    wrap["wrap_user_function()"]
    config_code["config.code.on_message"]
    
    decorator --> user_func
    user_func --> wrap
    wrap --> config_code
```

**Callback Registration Flow**

Sources: [backend/chainlit/callbacks.py:145-166](), [backend/chainlit/utils.py:18]()

Decorators wrap user-supplied functions via `wrap_user_function()` and register them onto `config.code` [backend/chainlit/callbacks.py:1-489](). For instance, `@cl.on_message` wraps user message handling logic inside an automatic execution `Step` named `"on_message"` [backend/chainlit/callbacks.py:157-165](). Other decorators include `@cl.password_auth_callback`, `@cl.oauth_callback`, `@cl.action_callback`, and `@cl.on_settings_update`.

Sources: [backend/chainlit/callbacks.py:1-553]()

---

## Request Processing Flow

The end-to-end request processing flow from WebSocket message ingestion to user callback execution and frontend response is structured as follows:

```mermaid
sequenceDiagram
    actor User
    participant Frontend as "Frontend (React / Socket.IO)"
    participant Backend as "backend/chainlit/socket.py"
    participant Context as "backend/chainlit/context.py"
    participant AppCode as "User Chainlit App Code"
    
    User->>Frontend: Submits message
    Frontend->>Backend: WebSocket "message" event
    Backend->>Backend: process_message(sid, payload)
    Backend->>Context: init_ws_context()
    Backend->>Backend: emitter.process_message() & persistence
    Backend->>AppCode: config.code.on_message(message)
    AppCode->>Backend: cl.Message().send() / Step().send()
    Backend->>Frontend: WebSocket "new_message" / "update_message"
    Backend->>Context: context_var.reset()
```

**WebSocket Message Processing Sequence**

Sources: [backend/chainlit/socket.py:260-318](), [backend/chainlit/context.py:64-71](), [backend/chainlit/emitter.py:259-306]()

1. **Ingestion**: Socket.IO receives the message event in `socket.py` [backend/chainlit/socket.py:260-279]().
2. **Context Initialization**: `init_ws_context()` binds the request-scoped `ChainlitContext` (holding session and emitter references) to context variables [backend/chainlit/context.py:64-71]().
3. **Persistence**: `emitter.process_message()` parses the payload into a `Message` entity and saves it via the active data layer [backend/chainlit/emitter.py:259-306]().
4. **Callback Invocation**: The backend executes the registered `config.code.on_message` handler [backend/chainlit/socket.py:269]().
5. **Real-time Emission**: As the user's code executes LLMs or tools, calls to `.send()` or `.update()` emit WebSocket events back to the frontend via `ChainlitEmitter` [backend/chainlit/emitter.py:186-252]().
6. **Cleanup**: Context variables are reset upon completion to ensure request isolation.

Sources: [backend/chainlit/socket.py:260-318](), [backend/chainlit/emitter.py:259-306](), [backend/chainlit/context.py:64-71]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/blinking_cursor/main.py](cypress/e2e/blinking_cursor/main.py)
- [frontend/index.html](frontend/index.html)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/AppWrapper.tsx](frontend/src/AppWrapper.tsx)
- [frontend/src/components/QuiltedGrid.tsx](frontend/src/components/QuiltedGrid.tsx)
- [frontend/src/components/chat/Messages/Message/UserMessage.tsx](frontend/src/components/chat/Messages/Message/UserMessage.tsx)
- [frontend/src/components/chat/Messages/index.tsx](frontend/src/components/chat/Messages/index.tsx)
- [frontend/src/state/project.ts](frontend/src/state/project.ts)
- [libs/copilot/package.json](libs/copilot/package.json)
- [libs/copilot/pnpm-lock.yaml](libs/copilot/pnpm-lock.yaml)
- [libs/react-client/package.json](libs/react-client/package.json)
- [libs/react-client/pnpm-lock.yaml](libs/react-client/pnpm-lock.yaml)
- [libs/react-client/src/utils/message.ts](libs/react-client/src/utils/message.ts)
- [uv.lock](uv.lock)

</details>



This document covers the React-based frontend architecture of Chainlit, including the monorepo structure, package dependencies, build system, runtime state management, and component hierarchy. For backend communication patterns, see [Real-time Communication](#2.3). For specific UI component implementations, see [Frontend System](#5).

## Monorepo Structure

The Chainlit frontend is organized as a pnpm monorepo with three distinct packages serving different deployment scenarios and distribution channels.

Title: Frontend Package Relationships
```mermaid
graph TD
    subgraph "Chainlit Frontend Monorepo"
        subgraph "packages"
            MainApp["@chainlit/app<br/>frontend/"]
            ReactClient["@chainlit/react-client<br/>libs/react-client/"]
            Copilot["@chainlit/copilot<br/>libs/copilot/"]
        end
        
        subgraph "Build Outputs"
            StandaloneApp["Standalone Web App"]
            NPMPackage["NPM Package<br/>@chainlit/react-client"]
            CopilotWidget["Embeddable Widget"]
        end
        
        MainApp --> StandaloneApp
        ReactClient --> NPMPackage
        Copilot --> CopilotWidget
        
        MainApp --> ReactClient
        Copilot --> ReactClient
        Copilot --> MainApp
    end
```

Sources: [frontend/package.json:14-14](), [libs/react-client/package.json:2-4](), [libs/copilot/package.json:16-17]()

### Package Responsibilities

| Package | Purpose | Build Output | Deployment Target |
|---------|---------|--------------|-------------------|
| `@chainlit/app` | Main web application with full UI | Static assets via Vite | Served by Python backend |
| `@chainlit/react-client` | WebSocket client and state management | ESM/CJS library via tsup | NPM registry |
| `@chainlit/copilot` | Embeddable chat widget | Widget bundle via Vite | CDN distribution |

Sources: [frontend/package.json:2-8](), [libs/react-client/package.json:2-7](), [libs/copilot/package.json:2-8]()

## Package Architecture & Dependencies

The frontend follows a layered dependency architecture where application packages consume the client library, which in turn wraps external primitives like Socket.IO, Recoil, and React.

Title: Dependency Layers
```mermaid
graph TB
    subgraph "Layer 3: Applications"
        App["@chainlit/app<br/>Main React Application"]
        Copilot["@chainlit/copilot<br/>Embeddable Widget"]
    end
    
    subgraph "Layer 2: Client Library"
        ReactClient["@chainlit/react-client<br/>WebSocket Client & State"]
    end
    
    subgraph "Layer 1: External Dependencies"
        React["React 18"]
        SocketIO["socket.io-client"]
        Recoil["Recoil"]
        TailwindCSS["TailwindCSS"]
        RadixUI["Radix UI"]
    end
    
    App --> ReactClient
    Copilot --> ReactClient
    Copilot --> App
    
    ReactClient --> React
    ReactClient --> SocketIO  
    ReactClient --> Recoil
    
    App --> RadixUI
    App --> TailwindCSS
    App --> React
    
    Copilot --> TailwindCSS
    Copilot --> React
```

Sources: [frontend/package.json:14-77](), [libs/react-client/package.json:47-60](), [libs/copilot/package.json:15-32]()

### Core Dependencies

The `@chainlit/react-client` package provides state and network primitives using:
- `socket.io-client`: Real-time bidirectional WebSocket communication [libs/react-client/package.json:56-56]()
- `recoil`: State management for chat sessions and UI atoms [libs/react-client/package.json:51-51]()
- `swr`: Remote data fetching and caching [libs/react-client/package.json:58-58]()
- `jwt-decode`: Authentication token decoding [libs/react-client/package.json:54-54]()

Sources: [libs/react-client/package.json:53-60]()

## Build System

The frontend build pipeline uses pnpm workspaces alongside Vite for application bundling and `tsup` for library compilation.

Title: Build Pipeline
```mermaid
graph LR
    subgraph "Development"
        DevServer["vite dev<br/>Dev Server"]
        HMR["Hot Module<br/>Replacement"]
    end
    
    subgraph "Build Tools"
        Vite["Vite<br/>frontend/ & copilot/"]
        Tsup["tsup<br/>react-client/"]
        TypeScript["TypeScript<br/>Type Checking"]
        ESLint["ESLint<br/>Code Linting"]
    end
    
    subgraph "Outputs"
        StaticAssets["Static Assets<br/>dist/"]
        ESMPackage["ESM/CJS Library<br/>dist/"]
        WidgetBundle["Widget Bundle<br/>dist/"]
    end
    
    DevServer --> HMR
    
    Vite --> StaticAssets
    Vite --> WidgetBundle
    Tsup --> ESMPackage
    
    TypeScript --> Vite
    TypeScript --> Tsup
    ESLint --> Vite
    ESLint --> Tsup
```

Sources: [frontend/package.json:7-8](), [libs/react-client/package.json:6-7](), [libs/copilot/package.json:7-8](), [frontend/pnpm-lock.yaml:1-32](), [libs/react-client/pnpm-lock.yaml:1-28](), [libs/copilot/pnpm-lock.yaml:1-37]()

## State Management and Session Orchestration

State management across the frontend relies heavily on Recoil atoms and client hooks. The root component orchestrates session establishment and chat profile selection.

Title: FrontendSessionOrchestration
```mermaid
graph TD
    subgraph "Code Entity Space"
        App["App.tsx"]
        UseConfig["useConfig()<br/>@chainlit/react-client"]
        UseAuth["useAuth()<br/>@chainlit/react-client"]
        UseChatSession["useChatSession()<br/>@chainlit/react-client"]
        UserEnvState["userEnvState<br/>frontend/src/state/user.ts"]
        ChatSettingsState["chatSettingsOpenState<br/>frontend/src/state/project.ts"]
    end
    
    App --> UseConfig
    App --> UseAuth
    App --> UseChatSession
    App --> UserEnvState
    UseChatSession -->|connect| WebSocketServer["Socket.IO Server"]
```

Sources: [frontend/src/App.tsx:27-51](), [frontend/src/state/project.ts:3-6](), [frontend/src/state/user.ts:3-3]()

The root `App` component located at [frontend/src/App.tsx:27-96]() executes the session setup loop:
1. It validates configuration readiness using `useConfig` [frontend/src/App.tsx:28-34]().
2. It verifies user authentication state via `useAuth` [frontend/src/App.tsx:30-30]().
3. It triggers socket connection via `connect` from `useChatSession` once chat profiles and environment variables (`userEnvState`) are fully loaded [frontend/src/App.tsx:32-51]().

Sources: [frontend/src/App.tsx:27-73]()

## Message Nesting and Processing

Incoming messages and steps are processed via tree-building utility functions in `@chainlit/react-client` to structure parent-child step relationships and child tool calls.

Title: MessageNestingPipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        MessagesComponent["Messages<br/>frontend/src/components/chat/Messages/index.tsx"]
        UserMessageComponent["UserMessage<br/>frontend/src/components/chat/Messages/Message/UserMessage.tsx"]
        NestMessages["nestMessages()<br/>libs/react-client/src/utils/message.ts"]
        AddMessage["addMessage()<br/>libs/react-client/src/utils/message.ts"]
        UpdateMessage["updateMessageById()<br/>libs/react-client/src/utils/message.ts"]
    end
    
    MessagesComponent -->|renders list| UserMessageComponent
    NestMessages -->|invokes| AddMessage
    AddMessage -->|updates via ID| UpdateMessage
```

Sources: [frontend/src/components/chat/Messages/index.tsx:44-127](), [frontend/src/components/chat/Messages/Message/UserMessage.tsx:27-143](), [libs/react-client/src/utils/message.ts:5-10](), [libs/react-client/src/utils/message.ts:33-43](), [libs/react-client/src/utils/message.ts:133-158]()

The message list rendering tree is driven by `Messages` [frontend/src/components/chat/Messages/index.tsx:44-45]() and individual item handlers such as `UserMessage` [frontend/src/components/chat/Messages/Message/UserMessage.tsx:27-27](). Tree structuring is handled by recursive utility functions (`nestMessages`, `addMessage`, `updateMessageById`) defined in `libs/react-client/src/utils/message.ts` [libs/react-client/src/utils/message.ts:5-245]().

Sources: [frontend/src/components/chat/Messages/index.tsx:44-127](), [frontend/src/components/chat/Messages/Message/UserMessage.tsx:27-143](), [libs/react-client/src/utils/message.ts:5-245]()

## UI Component Architecture

The frontend UI components rely on Radix UI primitives, styled with TailwindCSS utilities and compiled using `class-variance-authority`.

Title: Component Hierarchy and Styling
```mermaid
graph TD
    subgraph "UI Component Layers"
        subgraph "Application Components"
            App["App.tsx<br/>Root Application"]
            Page["Page.tsx<br/>Layout Wrapper"]
            Header["Header/index.tsx"]
            ChatSettings["ChatSettingsModal"]
            Messages["Messages/index.tsx"]
            UserMessage["Messages/Message/UserMessage.tsx"]
        end
        
        subgraph "Radix UI Primitives"
            Dialog["@radix-ui/react-dialog"]
            Accordion["@radix-ui/react-accordion"]
            Tooltip["@radix-ui/react-tooltip"]
            Slider["@radix-ui/react-slider"]
            Switch["@radix-ui/react-switch"]
            Select["@radix-ui/react-select"]
        end
        
        subgraph "Styling System"
            TailwindCSS["TailwindCSS Classes"]
            CVA["class-variance-authority"]
            TailwindMerge["tailwind-merge"]
        end
    end
    
    App --> Page
    Page --> Header
    Page --> Messages
    Header --> Tooltip
    
    ChatSettings --> Dialog
    ChatSettings --> Slider
    ChatSettings --> Switch
    ChatSettings --> Select

    Messages --> UserMessage
    
    Dialog --> TailwindCSS
    TailwindCSS --> CVA
    TailwindCSS --> TailwindMerge
```

Sources: [frontend/package.json:16-35](), [frontend/package.json:42-59](), [frontend/src/App.tsx:9-12]()

### Layout and Theme Management

- **Sidebar Configuration**: Controlled at the root layout level, reflecting default configurations from `config.ui`.
- **Theme Provider**: Managed by `ThemeProvider` within [frontend/src/App.tsx:77-80](), adjusting light/dark mode variables based on user preferences and project configs.
- **Modals and Overlays**: Modals such as `ChatSettingsModal` [frontend/src/App.tsx:83-83]() leverage Radix primitives wrapped in custom Tailwind styling.

Sources: [frontend/src/App.tsx:77-84]()

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/emitter.py](backend/chainlit/emitter.py)
- [backend/chainlit/session.py](backend/chainlit/session.py)
- [backend/chainlit/socket.py](backend/chainlit/socket.py)
- [backend/tests/test_socket.py](backend/tests/test_socket.py)
- [cypress/e2e/header_auth/spec.cy.ts](cypress/e2e/header_auth/spec.cy.ts)
- [libs/react-client/README.md](libs/react-client/README.md)
- [libs/react-client/src/state.ts](libs/react-client/src/state.ts)
- [libs/react-client/src/useChatInteract.ts](libs/react-client/src/useChatInteract.ts)
- [libs/react-client/src/useChatSession.ts](libs/react-client/src/useChatSession.ts)

</details>



## Purpose and Scope

This document describes the WebSocket-based real-time communication layer in Chainlit, which enables bidirectional communication between the frontend client and backend server. It covers the Socket.IO protocol implementation, connection lifecycle, event flow, and session restoration mechanisms.

For details on the backend server architecture, see [Backend Architecture](). For frontend state management and Recoil atoms, see [State Management](). For implementation details of WebSocket event handlers, see [WebSocket System](). For session persistence and management, see [Session Management]().

Sources: [backend/chainlit/socket.py:1-25](), [libs/react-client/src/useChatSession.ts:1-65]()

---

## Architecture Overview

Chainlit uses **Socket.IO** for real-time bidirectional communication. The architecture consists of a Python Socket.IO server on the backend and a JavaScript Socket.IO client in the frontend React application.

### Socket.IO Server Setup

The backend creates a Socket.IO server instance (`sio`) that integrates with the FastAPI application. Event handlers are registered using the `@sio.on()` decorator pattern in `backend/chainlit/socket.py`.

Sources: [backend/chainlit/socket.py:145-146]()

### Client Library

The frontend uses the `@chainlit/react-client` package, which wraps Socket.IO client functionality in React hooks. The main hook `useChatSession` manages the WebSocket connection lifecycle and event listeners.

Sources: [libs/react-client/src/useChatSession.ts:61-133]()

### Connection & Session Initialization Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant BrowserClient as Browser Client
    participant UseChatSession as useChatSession.ts
    participant SocketServer as socket.py
    participant AuthLayer as _authenticate_connection
    participant SessionClass as WebsocketSession
    participant DataLayer as data_layer
    
    BrowserClient->>UseChatSession: "_connect({userEnv, chatProfile})"
    UseChatSession->>SocketServer: "Socket.IO connect (sid, environ, auth)"
    SocketServer->>AuthLayer: "_authenticate_connection(environ)"
    AuthLayer-->>SocketServer: "User/Token or None"
    
    alt "Authentication Failed"
        SocketServer-->>UseChatSession: "ConnectionRefusedError"
    else "Authentication Passed"
        SocketServer->>SessionClass: "restore_existing_session() or WebsocketSession()"
        SessionClass-->>SocketServer: "Active Session"
        SocketServer-->>UseChatSession: "Connection Accepted"
    end
    
    UseChatSession->>SocketServer: "emit('connection_successful')"
    SocketServer->>DataLayer: "resume_thread(session)"
    DataLayer-->>SocketServer: "Thread Data (if resumed)"
    
    alt "Thread Resumed"
        SocketServer->>UseChatSession: "emit('resume_thread', thread)"
    end
```

Sources: [backend/chainlit/socket.py:53-205](), [libs/react-client/src/useChatSession.ts:101-143]()

---

## Connection Lifecycle

The connection lifecycle follows a specific sequence of authentication, initialization, and event registration.

### Connection Parameters

The client provides several parameters during connection establishment via the `auth` object:

| Parameter | Type | Source | Purpose |
|-----------|------|--------|---------|
| `sessionId` | string | `sessionIdState` | Unique session identifier (UUID v4) [libs/react-client/src/useChatSession.ts:128-128]() |
| `threadId` | string | `threadIdToResumeState` | Thread ID to resume, if any [libs/react-client/src/useChatSession.ts:129-129]() |
| `userEnv` | JSON string | User-provided | Environment variables (API keys, etc.) [libs/react-client/src/useChatSession.ts:130-130]() |
| `chatProfile` | string | `chatProfileState` | Selected chat profile [libs/react-client/src/useChatSession.ts:131-131]() |
| `clientType` | string | `ChainlitContext` | Client type (webapp, copilot, etc.) [libs/react-client/src/useChatSession.ts:127-127]() |

Sources: [backend/chainlit/socket.py:33-39](), [libs/react-client/src/useChatSession.ts:122-133]()

### Authentication Flow

If authentication is required (`require_login()` returns `True`), the connection handler performs authentication:

1. Extract token from HTTP cookie using `_get_token_from_cookie(environ)` [backend/chainlit/socket.py:121-125]()
2. Validate token with `get_current_user(token)` [backend/chainlit/socket.py:138-139]()
3. If authentication fails, raise `ConnectionRefusedError` [backend/chainlit/socket.py:158-159]()
4. If a `threadId` is provided, verify the authenticated user is the author of the thread [backend/chainlit/socket.py:161-167]()

Sources: [backend/chainlit/socket.py:134-142](), [backend/chainlit/socket.py:151-167]()

### Session Creation and Restoration

The server attempts to restore an existing session before creating a new one:

1. Check if `sessionId` exists via `WebsocketSession.get_by_id(session_id)` [backend/chainlit/socket.py:62-62]()
2. If found, call `session.restore(new_socket_id=sid)` and update emit functions [backend/chainlit/socket.py:67-69]()
3. If not found, create a new `WebsocketSession` instance [backend/chainlit/socket.py:191-203]()

Sources: [backend/chainlit/socket.py:53-72](), [backend/chainlit/socket.py:177-180]()

Sources for Connection Lifecycle: [backend/chainlit/socket.py:33-205](), [libs/react-client/src/useChatSession.ts:122-133]()

---

## Bidirectional Event Communication

Events flow bidirectionally between client and server. The server uses the `ChainlitEmitter` to send events, while the client uses the Socket.IO client's `emit()` method.

### Event Communication Architecture (Code Entity Space)

```mermaid
graph TD
    subgraph "Frontend Client"
        ReactHooks["useChatInteract.ts"]
        SessionAtom["sessionState"]
        SocketEmit["socket.emit()"]
        SocketOn["socket.on()"]
    end
    
    subgraph "Socket.IO Layer"
        WSRoute["/ws/socket.io"]
    end
    
    subgraph "Backend Server"
        SioHandler["socket.py (@sio.on)"]
        EmitterClass["ChainlitEmitter<br/>(emitter.py)"]
        SessionClass["WebsocketSession<br/>(session.py)"]
    end
    
    ReactHooks --> SessionAtom
    SessionAtom --> SocketEmit
    SessionAtom --> SocketOn
    
    SocketEmit -->|"emit('client_message')"| WSRoute
    WSRoute -->|"Route to handler"| SioHandler
    
    SioHandler --> SessionClass
    SioHandler --> EmitterClass
    
    EmitterClass -->|"emit('new_message')"| WSRoute
    WSRoute -->|"Event callback"| SocketOn
    SocketOn --> ReactHooks
```

Sources: [libs/react-client/src/useChatSession.ts:142-214](), [backend/chainlit/socket.py:145-403](), [backend/chainlit/emitter.py:163-451]()

### Client-to-Server Events

These events are emitted by the frontend client via `useChatInteract`:

| Event Name | Payload | Purpose |
|------------|---------|---------|
| `client_message` | `MessagePayload` | User sends a message [libs/react-client/src/useChatInteract.ts:81-81]() |
| `edit_message` | `{message: IStep}` | User edits a previous message [libs/react-client/src/useChatInteract.ts:88-88]() |
| `window_message` | `any` | Host window message (for copilot) [libs/react-client/src/useChatInteract.ts:131-131]() |
| `audio_start` | None | Start audio streaming [libs/react-client/src/useChatInteract.ts:137-137]() |
| `audio_chunk` | `InputAudioChunk` | Audio data chunk [libs/react-client/src/useChatInteract.ts:147-152]() |
| `audio_end` | None | End audio streaming [libs/react-client/src/useChatInteract.ts:158-158]() |
| `chat_settings_change`| `object` | Update chat settings [libs/react-client/src/useChatInteract.ts:173-173]() |
| `chat_settings_edit`| `object` | Edit chat settings [libs/react-client/src/useChatInteract.ts:181-181]() |
| `stop` | None | Stop current task [libs/react-client/src/useChatInteract.ts:196-196]() |
| `message_favorite` | `{message: IStep}` | Toggle message favorite status [libs/react-client/src/useChatInteract.ts:125-125]() |
| `connection_successful` | None | Client confirms successful connection [libs/react-client/src/useChatSession.ts:143-143]() |
| `fetch_favorites` | None | Request favorite messages [libs/react-client/src/useChatSession.ts:145-145]() |
| `clear_session` | None | Clear current session [libs/react-client/src/useChatInteract.ts:53-53]() |

Sources: [libs/react-client/src/useChatInteract.ts:68-221](), [libs/react-client/src/useChatSession.ts:143-145]()

### Server-to-Client Events

These events are emitted by the `ChainlitEmitter` on the backend:

| Event Name | Payload | Purpose |
|------------|---------|---------|
| `task_start` | None | Signal task started (sets loading) [backend/chainlit/emitter.py:123-124]() |
| `task_end` | None | Signal task ended [backend/chainlit/emitter.py:127-128]() |
| `audio_connection` | `'on' \| 'off'` | Audio connection state [backend/chainlit/emitter.py:66-67]() |
| `audio_chunk` | `OutputAudioChunk` | Audio data chunk [backend/chainlit/emitter.py:70-71]() |
| `new_message` | `StepDict` | New message created [backend/chainlit/emitter.py:215-217]() |
| `update_message` | `StepDict` | Message updated [backend/chainlit/emitter.py:219-221]() |
| `stream_start` | `StepDict` | Streaming started [backend/chainlit/emitter.py:130-131]() |
| `stream_token` | `{id, token, ...}` | Streaming token [backend/chainlit/emitter.py:134-135]() |
| `ask` | `{msg, spec}` | Prompt user for input [backend/chainlit/emitter.py:104-108]() |
| `toast` | `{message, type}` | Display toast message [backend/chainlit/emitter.py:154-155]() |
| `resume_thread` | `ThreadDict` | Send a thread to the UI to resume it [backend/chainlit/emitter.py:195-197]() |
| `resume_thread_error` | `str` | Send a thread resume error to the UI [backend/chainlit/emitter.py:199-201]() |
| `reload` | None | Reload the client application [libs/react-client/src/useChatSession.ts:207-210]() |
| `set_chat_settings` | `dict` | Set chat settings [backend/chainlit/emitter.py:138-139]() |
| `set_commands` | `List[CommandDict]` | Send available commands to UI [backend/chainlit/emitter.py:142-143]() |
| `set_modes` | `List[Mode]` | Send available modes to UI [backend/chainlit/emitter.py:146-147]() |
| `send_window_message` | `Any` | Send custom data to host window [backend/chainlit/emitter.py:150-151]() |
| `set_favorites` | `List[StepDict]` | Send favorite messages to UI [backend/chainlit/emitter.py:158-159]() |

Sources: [backend/chainlit/emitter.py:163-451](), [libs/react-client/src/useChatSession.ts:207-210]()

---

## Session Management

### WebsocketSession Object

The `WebsocketSession` class maintains the connection state and provides emit functions for sending events to the client.

#### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `str` | Session ID (from client) [backend/chainlit/session.py:162-162]() |
| `socket_id` | `str` | Current socket ID [backend/chainlit/socket.py:192-192]() |
| `emit` | `Callable` | Function to emit events to client [backend/chainlit/socket.py:193-193]() |
| `emit_call` | `Callable` | Function to emit and wait for response [backend/chainlit/socket.py:194-194]() |
| `user` | `User \| PersistedUser \| None` | Authenticated user [backend/chainlit/session.py:151-151]() |
| `token` | `Optional[str]` | Logged-in user token [backend/chainlit/session.py:154-154]() |
| `thread_id` | `str` | Current thread ID [backend/chainlit/session.py:149-149]() |
| `thread_id_to_resume` | `Optional[str]` | Thread ID to resume [backend/chainlit/session.py:124-124]() |
| `chat_profile` | `str \| None` | Selected chat profile [backend/chainlit/session.py:158-158]() |
| `chat_settings` | `Dict[str, Any]` | Current chat settings [backend/chainlit/session.py:164-164]() |
| `client_type` | `ClientType` | Type of client (webapp, copilot, etc.) [backend/chainlit/session.py:125-125]() |
| `user_env` | `Optional[Dict[str, str]]` | User-specific environment variables [backend/chainlit/session.py:155-155]() |
| `environ` | `Optional[dict[str, Any]]` | WSGI environment variables [backend/chainlit/session.py:156-156]() |

Sources: [backend/chainlit/session.py:102-165](), [backend/chainlit/socket.py:191-203]()

### Session Restoration Mechanism

Session restoration allows users to reconnect after network interruptions without losing state.

Session Restoration Flow
```mermaid
sequenceDiagram
    participant Client as Client
    participant Server as Socket.IO Server
    participant Session as WebsocketSession
    
    Client->>Server: "connect(sessionId: 'abc')"
    Server->>Session: "Create new WebsocketSession"
    Client--xServer: "disconnect"
    Client->>Server: "connect(sessionId: 'abc')"
    Server->>Session: "WebsocketSession.get_by_id('abc')"
    Session-->>Server: "existing session found"
    Server->>Session: "session.restore(new_socket_id='def')"
    Server-->>Client: "Connection Restored"
```

Sources: [backend/chainlit/socket.py:53-72](), [backend/chainlit/socket.py:177-180]()

### Thread Resumption

When connecting with a `threadId` parameter, the server attempts to resume the thread metadata and settings:

1. Fetch thread from data layer: `data_layer.get_thread(thread_id)` [backend/chainlit/socket.py:84-84]()
2. Verify user is the thread author [backend/chainlit/socket.py:89-89]()
3. Restore metadata (`chat_profile`, `chat_settings`) to the session [backend/chainlit/socket.py:96-99]()

Sources: [backend/chainlit/socket.py:80-101]()

---

## Message Processing Flow

When a user sends a message, it follows a specific processing pipeline.

Client Message Handling Flow
```mermaid
sequenceDiagram
    participant UI as User Interface
    participant Hook as useChatInteract.ts
    participant Socket as Socket.IO Client
    participant Server as socket.py (@sio.on)
    participant Emitter as ChainlitEmitter
    participant Callback as @cl.on_message
    
    UI->>Hook: "sendMessage(message)"
    Hook->>Socket: "emit('client_message', payload)"
    Socket->>Server: "client_message event"
    Server->>Emitter: "process_message(payload)"
    Emitter->>Callback: "await on_message(message)"
    Callback->>Emitter: "message.send() / step.send()"
    Emitter->>Socket: "emit('new_message', step_dict)"
    Socket->>UI: "Render new message"
```

Sources: [libs/react-client/src/useChatInteract.ts:68-84](), [backend/chainlit/socket.py:260-279](), [backend/chainlit/emitter.py:163-174]()

---

## Streaming and Token Updates

Chainlit supports streaming responses token-by-token for real-time user feedback.

### Streaming Flow

The server emits `stream_start` followed by multiple `stream_token` events:

1. **Stream Start**: Server calls `emitter.stream_start(step_dict)` which emits `stream_start` event [backend/chainlit/emitter.py:130-131]().
2. **Token Streaming**: Server calls `emitter.send_token(id, token, ...)` which emits `stream_token` events [backend/chainlit/emitter.py:134-135]().
3. **Client Update**: Frontend's `useChatSession` hook listens for these events and updates the Recoil state [libs/react-client/src/useChatSession.ts:27-31]().

Sources: [backend/chainlit/emitter.py:130-136](), [libs/react-client/src/useChatSession.ts:75-80]()

---

## Audio Streaming

Chainlit supports bidirectional audio streaming for voice-based interactions.

Audio Connection Flow
```mermaid
sequenceDiagram
    participant UI as User UI
    participant Client as useChatSession.ts
    participant Recorder as WavRecorder
    participant Player as WavStreamPlayer
    participant Server as socket.py
    
    UI->>Client: "startAudioStream()"
    Client->>Server: "emit('audio_start')"
    Server->>Client: "emit('audio_connection', 'on')"
    Client->>Recorder: "wavRecorder.begin()"
    Client->>Player: "wavStreamPlayer.connect()"
    loop "Continuous Recording"
        Recorder->>Client: "data chunk"
        Client->>Server: "emit('audio_chunk', chunk)"
    end
```

Sources: [libs/react-client/src/useChatInteract.ts:137-138](), [libs/react-client/src/useChatSession.ts:212-213](), [backend/chainlit/socket.py:333-345]()

### Audio Chunk Processing

The server receives audio chunks via the `audio_chunk` event and invokes the `on_audio_chunk` callback.

Sources: [backend/chainlit/socket.py:347-362](), [libs/react-client/src/useChatInteract.ts:147-155]()

---

## Summary

Chainlit's real-time communication layer provides:

1. **Persistent Sessions**: Sessions survive reconnections via `WebsocketSession` restoration [backend/chainlit/socket.py:53-72]().
2. **Bidirectional Events**: Rich event system for messages, streaming, and UI updates [backend/chainlit/emitter.py:163-451]().
3. **Authentication**: Integrated token-based authentication for WebSocket connections [backend/chainlit/socket.py:134-142]().
4. **Thread Resumption**: Restores thread metadata and settings from the data layer [backend/chainlit/socket.py:80-101]().
5. **Audio Streaming**: Bidirectional PCM16 audio support [libs/react-client/src/useChatInteract.ts:137-158]().

Sources: [backend/chainlit/socket.py:1-403](), [libs/react-client/src/useChatSession.ts:1-516](), [backend/chainlit/emitter.py:163-451](), [backend/chainlit/session.py:102-214]()

---

# Page: Backend System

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

# Page: FastAPI Server

# FastAPI Server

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



The FastAPI Server (`backend/chainlit/server.py`) is the core HTTP application that serves REST API endpoints, static frontend assets, and handles the application lifecycle. It integrates with Socket.IO for real-time communication and provides a layered middleware stack for security and performance.

For WebSocket event handling, see [WebSocket System](3.3). For configuration loading and structure, see [Configuration System](3.2). For authentication endpoints, see [Authentication](8). For file and thread management, see [Thread and File Management](3.8).

## FastAPI Application Structure

The server initializes the FastAPI application with a lifespan context manager and mounts Socket.IO as a sub-application.

**FastAPI Application Setup and Socket.IO Integration**

```mermaid
graph TB
    subgraph "Application Initialization"
        AppInit["app = FastAPI(lifespan=lifespan)"]
        SIOInit["sio = socketio.AsyncServer(cors_allowed_origins=[])"]
        ASGIApp["asgi_app = socketio.ASGIApp(socketio_server=sio)"]
    end
    
    subgraph "Mounting and Routing"
        SOCKETIOPath["SOCKET_IO_PATH = f'{config.run.root_path}/ws/socket.io'"]
        Mount["app.mount(SOCKET_IO_PATH, asgi_app)"]
        Router["router = APIRouter(prefix=config.run.root_path)"]
        IncludeRouter["app.include_router(router)"]
    end
    
    subgraph "Middleware Stack"
        CORS["CORSMiddleware"]
        GZip["SafariWebSocketsCompatibleGZipMiddleware"]
    end
    
    AppInit --> SIOInit
    SIOInit --> ASGIApp
    ASGIApp --> SOCKETIOPath
    SOCKETIOPath --> Mount
    Router --> IncludeRouter
    AppInit --> CORS
    CORS --> GZip
```

| Component | Implementation | Location |
|-----------|----------------|----------|
| `app` | `FastAPI(lifespan=lifespan)` | [backend/chainlit/server.py:19-27]() |
| `sio` | `socketio.AsyncServer(cors_allowed_origins=[], async_mode="asgi")` | [backend/chainlit/server.py:15-15]() |
| `asgi_app` | `socketio.ASGIApp(socketio_server=sio, socketio_path="")` | [backend/chainlit/server.py:15-15]() |
| `SOCKET_IO_PATH` | `f"{config.run.root_path}/ws/socket.io"` | [backend/chainlit/server.py:98-98]() |
| `router` | `APIRouter(prefix=config.run.root_path)` | [backend/chainlit/server.py:17-27]() |

The Socket.IO server is mounted as a separate ASGI application at `SOCKET_IO_PATH`, allowing WebSocket connections to be handled independently while sharing the same FastAPI application context.

Sources: [backend/chainlit/server.py:15-27](), [backend/chainlit/server.py:98-98]()

## Lifespan Context Manager

The `lifespan()` async context manager handles application startup and shutdown, including user-defined callbacks, optional platform integrations, and file watching for hot reload.

**Lifespan Execution Flow**

```mermaid
graph TD
    Start["FastAPI Application Start"]
    LifespanEnter["async with lifespan(app):"]
    
    subgraph "Startup Phase"
        OnStartup["if config.code.on_app_startup:<br/>await config.code.on_app_startup()"]
        BuildURL["Build application URL from config.run.host/port"]
        LogURL["logger.info('Your app is available at {url}')"]
        OpenBrowser["if not config.run.headless:<br/>webbrowser.open(url)"]
        CreateWatch["if config.run.watch:<br/>watch_task = watch_files_for_changes()"]
        StartDiscord["if DISCORD_BOT_TOKEN:<br/>discord_task = client.start()"]
        StartSlack["if SLACK_BOT_TOKEN + SLACK_WEBSOCKET_TOKEN:<br/>slack_task = start_socket_mode()"]
    end
    
    Yield["yield (app runs)"]
    
    subgraph "Shutdown Phase"
        OnShutdown["if config.code.on_app_shutdown:<br/>await config.code.on_app_shutdown()"]
        StopWatch["if watch_task:<br/>stop_event.set(), watch_task.cancel()"]
        StopDiscord["if discord_task:<br/>discord_task.cancel()"]
        StopSlack["if slack_task:<br/>slack_task.cancel()"]
        CloseData["if data_layer:<br/>await data_layer.close()"]
        CleanupFiles["shutil.rmtree(FILES_DIRECTORY)"]
        ForceExit["os._exit(0)"]
    end
    
    Start --> LifespanEnter
    LifespanEnter --> OnStartup
    OnStartup --> BuildURL
    BuildURL --> LogURL
    LogURL --> OpenBrowser
    OpenBrowser --> CreateWatch
    CreateWatch --> StartDiscord
    StartDiscord --> StartSlack
    StartSlack --> Yield
    
    Yield --> OnShutdown
    OnShutdown --> StopWatch
    StopWatch --> StopDiscord
    StopDiscord --> StopSlack
    StopSlack --> CloseData
    CloseData --> CleanupFiles
    CleanupFiles --> ForceExit
```

### Startup Sequence Details

| Step | Condition | Action | Code Location |
|------|-----------|--------|---------------|
| User Startup Hook | `config.code.on_app_startup` exists | `await config.code.on_app_startup()` | [backend/chainlit/server.py:93-94]() |
| URL Construction | Always | Build URL from host/port/root_path | [backend/chainlit/server.py:96-104]() |
| Browser Launch | `not config.run.headless` | `webbrowser.open(url)` after 1s delay | [backend/chainlit/server.py:108-111]() |
| File Watcher | `config.run.watch` | `watch_files_for_changes()` background task | [backend/chainlit/server.py:116-149]() |
| Discord Bot | `DISCORD_BOT_TOKEN` env var set | `client.start(discord_bot_token)` | [backend/chainlit/server.py:153-156]() |
| Slack Bot | `SLACK_BOT_TOKEN` + `SLACK_WEBSOCKET_TOKEN` | `start_socket_mode()` | [backend/chainlit/server.py:161-164]() |

### File Watcher Implementation

The file watcher monitors `.py`, `chainlit.md`, and `config.toml` files for changes and triggers a reload:

```mermaid
graph LR
    WatchTask["watch_files_for_changes()"]
    AWatchLoop["async for changes in awatch(config.root)"]
    CheckExt["File extension in ['.py'] or<br/>filename in ['chainlit.md', 'config.toml']?"]
    ReloadConfig["reload_config()"]
    ReloadModule["load_module(config.run.module_name)"]
    EmitReload["await sio.emit('reload', {})"]
    
    WatchTask --> AWatchLoop
    AWatchLoop --> CheckExt
    CheckExt -->|Yes| ReloadConfig
    ReloadConfig --> ReloadModule
    ReloadModule --> EmitReload
    CheckExt -->|No| AWatchLoop
```

Sources: [backend/chainlit/server.py:91-164](), [backend/chainlit/server.py:118-149]()

### Shutdown Sequence Details

| Step | Condition | Action | Code Location |
|------|-----------|--------|---------------|
| User Shutdown Hook | `config.code.on_app_shutdown` exists | `await config.code.on_app_shutdown()` | [backend/chainlit/server.py:170-171]() |
| Stop File Watcher | `watch_task` exists | Cancel task and set stop event | [backend/chainlit/server.py:173-176]() |
| Stop Discord Bot | `discord_task` exists | Cancel task | [backend/chainlit/server.py:178-180]() |
| Stop Slack Bot | `slack_task` exists | Cancel task | [backend/chainlit/server.py:182-184]() |
| Close Data Layer | Data layer configured | `await data_layer.close()` | [backend/chainlit/server.py:186-187]() |
| Cleanup Files | Always | `shutil.rmtree(FILES_DIRECTORY)` | [backend/chainlit/server.py:191-192]() |
| Force Exit | Always | `os._exit(0)` to avoid hanging threads | [backend/chainlit/server.py:195-195]() |

Sources: [backend/chainlit/server.py:168-195]()

## HTTP Router and Endpoint Organization

The `router` object is an `APIRouter` with a configurable prefix that organizes all HTTP endpoints.

**Router Initialization and Structure**

```python
# Configurable root path prefix for all routes
router = APIRouter(prefix=config.run.root_path)

# Router is included in the main app
# app.include_router(router) happens implicitly
```

### Endpoint Category Overview

```mermaid
graph TB
    Router["router = APIRouter(prefix=config.run.root_path)"]
    
    subgraph "Static Asset Routes"
        Public["@router.get('/public/{filename:path}')<br/>serve_public_file()"]
        Assets["@router.get('/assets/{filename:path}')<br/>serve_asset_file()"]
        Copilot["@router.get('/copilot/{filename:path}')<br/>serve_copilot_file()"]
        Favicon["@router.get('/favicon')<br/>serve_favicon()"]
        Logo["@router.get('/logo')<br/>get_logo()"]
        Avatars["@router.get('/avatars/{identifier}')<br/>get_avatar()"]
    end
    
    subgraph "Authentication Routes"
        AuthConfig["@router.get('/auth/config')<br/>auth()"]
        Login["@router.post('/login')<br/>login()"]
        Logout["@router.post('/logout')<br/>logout()"]
        JWTAuth["@router.post('/auth/jwt')<br/>jwt_auth()"]
        HeaderAuth["@router.post('/auth/header')<br/>header_auth()"]
        OAuthLogin["@router.get('/auth/oauth/{provider_id}')<br/>oauth_login()"]
        OAuthCallback["@router.get('/auth/oauth/{provider_id}/callback')<br/>oauth_callback()"]
    end
    
    subgraph "Project & Settings Routes"
        ProjectSettings["@router.get('/project/settings')<br/>project_settings()"]
        ProjectTranslations["@router.get('/project/translations')<br/>project_translations()"]
    end
    
    subgraph "Thread & File Routes"
        GetThreads["@router.post('/project/threads')<br/>get_user_threads()"]
        UploadFile["@router.post('/project/file')<br/>upload_file()"]
        GetFile["@router.get('/project/file/{file_id}')<br/>get_file()"]
    end

    subgraph "MCP Routes"
        ConnectMCP["@router.post('/mcp')<br/>connect_mcp()"]
        DisconnectMCP["@router.delete('/mcp')<br/>disconnect_mcp()"]
    end
    
    Router --> Public
    Router --> AuthConfig
    Router --> ProjectSettings
    Router --> GetThreads
    Router --> ConnectMCP
```

Sources: [backend/chainlit/server.py:262-1685]()

### Static File Serving with Path Traversal Protection

Static file routes use `is_path_inside()` to prevent path traversal attacks:

```mermaid
graph TD
    Request["HTTP Request for /public/../secret.txt"]
    ServeFn["serve_public_file(filename)"]
    BasePath["base_path = Path(public_dir)"]
    FilePath["file_path = (base_path / filename).resolve()"]
    PathCheck["is_path_inside(file_path, base_path)?"]
    FileCheck["file_path.is_file()?"]
    Return["FileResponse(file_path)"]
    Error400["HTTPException(status_code=400)"]
    Error404["HTTPException(status_code=404)"]
    
    Request --> ServeFn
    ServeFn --> BasePath
    BasePath --> FilePath
    FilePath --> PathCheck
    PathCheck -->|No| Error400
    PathCheck -->|Yes| FileCheck
    FileCheck -->|No| Error404
    FileCheck -->|Yes| Return
```

Sources: [backend/chainlit/server.py:265-316](), [backend/chainlit/_utils.py:8]()

## Middleware Stack

### CORS Middleware
The application allows configurable origins via `config.project.allow_origins` [backend/chainlit/config.py:91-91]().

### SafariWebSocketsCompatibleGZipMiddleware
A custom middleware that extends `GZipMiddleware` to prevent compression for Socket.IO paths, avoiding Safari WebSocket compatibility issues [backend/chainlit/server.py:247-259]().

```python
class SafariWebSocketsCompatibleGZipMiddleware(GZipMiddleware):
    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        if URL(scope=scope).path.startswith(SOCKET_IO_PATH):
            await self.app(scope, receive, send)
        else:
            await super().__call__(scope, receive, send)
```

Sources: [backend/chainlit/server.py:247-259]()

## Build Directory Resolution

The `get_build_dir()` function implements a fallback strategy for locating frontend build assets.

| Priority | Check | Path |
|----------|-------|------|
| 1 | `config.ui.custom_build` exists | `APP_ROOT / config.ui.custom_build` |
| 2 | Local dev build exists | `PACKAGE_ROOT / local_target / dist` |
| 3 | Packaged build exists | `BACKEND_ROOT / packaged_target / dist` |

Sources: [backend/chainlit/server.py:198-226]()

## HTML Template Generation

The `get_html_template()` function generates the main UI HTML with dynamic meta tags and custom CSS/JS injection.

**HTML Template Generation Flow**

```mermaid
graph TD
    Call["get_html_template(root_path)"]
    CustomTheme["Load custom theme.json from public_dir"]
    IndexHTML["Load index.html from build_dir"]
    MetaTags["Build meta tags from config.ui.*"]
    JSInjection["Build JS: window.theme, window.transports"]
    
    Call --> CustomTheme
    Call --> IndexHTML
    IndexHTML --> MetaTags
    MetaTags --> JSInjection
    JSInjection --> Return["return modified HTML"]
```

Sources: [backend/chainlit/server.py:367-436]()

## UI Catch-All Route

The catch-all route serves the main UI for all non-API paths, enabling client-side routing.

```python
@router.get("/{full_path:path}")
async def serve_ui(full_path: str, request: Request):
    html_template = get_html_template(config.run.root_path)
    return HTMLResponse(html_template)
```

Sources: [backend/chainlit/server.py:1687-1695]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_config.py](backend/tests/test_config.py)
- [backend/tests/test_mcp.py](backend/tests/test_mcp.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [backend/tests/test_session.py](backend/tests/test_session.py)
- [cypress/e2e/config_overrides/main.py](cypress/e2e/config_overrides/main.py)

</details>



## Purpose and Scope

The Configuration System manages all application settings for Chainlit, including UI appearance, feature toggles, project-level settings, and user-defined callbacks. It provides a TOML-based configuration file (`config.toml`) that is loaded at startup and can be dynamically overridden per chat profile.

For authentication configuration, see [Authentication](#8). For data layer configuration, see [Data Layer Abstraction](#6.1). For callback registration, see [Callback System](#3.5).

Sources: `[backend/chainlit/config.py:1-221]()`, `[backend/chainlit/server.py:90-196]()`

---

## Configuration Architecture

The configuration system consists of four layers: file-based configuration, Pydantic models, runtime overrides, and exposure to the frontend.

### Configuration Data Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        TomlFile["config.toml<br/>.chainlit/config.toml"]
        EnvVars["Environment Variables<br/>CHAINLIT_*"]
        DefaultConfig["DEFAULT_CONFIG_STR<br/>Template"]
    end
    
    subgraph "Configuration Models (Pydantic)"
        ChainlitConfig["ChainlitConfig<br/>Root Configuration"]
        
        UISettings["UISettings<br/>name, theme, cot, etc"]
        FeaturesSettings["FeaturesSettings<br/>audio, mcp, file_upload"]
        ProjectSettings["ProjectSettings<br/>user_env, timeout, cache"]
        CodeSettings["CodeSettings<br/>Callback Functions"]
        RunSettings["RunSettings<br/>host, port, watch, debug"]
        
        ChainlitConfig --> UISettings
        ChainlitConfig --> FeaturesSettings
        ChainlitConfig --> ProjectSettings
        ChainlitConfig --> CodeSettings
        ChainlitConfig --> RunSettings
    end
    
    subgraph "Override System"
        ChatProfile["ChatProfile<br/>config_overrides field"]
        ChainlitConfigOverrides["ChainlitConfigOverrides<br/>Partial Configuration"]
        WithOverrides["config.with_overrides()<br/>Merge Logic"]
        
        ChatProfile --> ChainlitConfigOverrides
        ChainlitConfigOverrides --> WithOverrides
    end
    
    subgraph "Runtime Access"
        GlobalConfig["config<br/>Global Singleton"]
        ProjectSettingsEndpoint["/project/settings<br/>HTTP Endpoint"]
        UserCode["User Application Code<br/>@cl.on_message, etc"]
        
        GlobalConfig --> ProjectSettingsEndpoint
        GlobalConfig --> UserCode
    end
    
    TomlFile --> ChainlitConfig
    EnvVars --> ChainlitConfig
    DefaultConfig --> TomlFile
    
    ChainlitConfig --> GlobalConfig
    WithOverrides --> ProjectSettingsEndpoint
```

Sources: `[backend/chainlit/config.py:436-505]()`, `[backend/chainlit/server.py:797-859]()`

---

## Configuration File Structure

### File Locations

The configuration system uses these file paths:

| Path | Purpose | Defined At |
|------|---------|------------|
| `.chainlit/config.toml` | Main configuration file | `[backend/chainlit/config.py:66]()` |
| `.chainlit/translations/` | Translation JSON files | `[backend/chainlit/config.py:67]()` |
| `public/` | Static assets directory | `[backend/chainlit/config.py:65]()` |

Sources: `[backend/chainlit/config.py:56-67]()`

### Configuration Initialization

When Chainlit starts, `init_config()` ensures the necessary directory structure exists and populates it with defaults if missing.

```mermaid
sequenceDiagram
    participant App as Application Startup
    participant InitConfig as init_config()
    participant TomlFile as config.toml
    participant TransDir as translations/
    
    App->>InitConfig: First run
    InitConfig->>TomlFile: Check existence
    alt File does not exist
        InitConfig->>TomlFile: Write DEFAULT_CONFIG_STR
        Note over TomlFile: Created with defaults
    end
    
    InitConfig->>TransDir: Check existence
    alt Directory does not exist
        InitConfig->>TransDir: Create directory
    end
    
    loop For each translation file
        InitConfig->>TransDir: Copy from TRANSLATIONS_DIR
        Note over TransDir: en-US.json, fr-FR.json, etc.
    end
```

Sources: `[backend/chainlit/config.py:507-533]`, `[backend/chainlit/config.py:68-221]()`

### Default Configuration Template

The `DEFAULT_CONFIG_STR` template defines the structure of a new project's configuration, including project metadata, feature flags, and UI settings.

Sources: `[backend/chainlit/config.py:68-221]()`

---

## Configuration Models

### ChainlitConfig Class Hierarchy

The root configuration class `ChainlitConfig` aggregates several specialized Pydantic models.

```mermaid
classDiagram
    class ChainlitConfig {
        +str root
        +str chainlit_server
        +RunSettings run
        +FeaturesSettings features
        +UISettings ui
        +ProjectSettings project
        +CodeSettings code
        +load_translation(language) dict
        +with_overrides(overrides) ChainlitConfig
    }
    
    class RunSettings {
        +str module_name
        +str host
        +int port
        +str ssl_cert
        +str ssl_key
        +str root_path
        +bool headless
        +bool watch
        +bool no_cache
        +bool debug
        +bool ci
    }
    
    class UISettings {
        +str name
        +str description
        +Literal cot
        +Literal default_theme
        +Literal layout
        +str custom_css
        +str custom_js
        +List~HeaderLink~ header_links
    }
    
    class FeaturesSettings {
        +SpontaneousFileUploadFeature spontaneous_file_upload
        +AudioFeature audio
        +McpFeature mcp
        +SlackFeature slack
        +bool latex
        +bool unsafe_allow_html
        +bool edit_message
        +bool allow_thread_sharing
    }
    
    class ProjectSettings {
        +List~str~ allow_origins
        +List~str~ user_env
        +int session_timeout
        +int user_session_timeout
        +bool cache
        +bool persist_user_env
        +bool mask_user_env
    }
    
    class CodeSettings {
        +Dict action_callbacks
        +Callable on_app_startup
        +Callable on_app_shutdown
        +Callable on_chat_start
        +Callable on_chat_resume
        +Callable on_message
        +Callable set_chat_profiles
        +Callable password_auth_callback
        +Callable oauth_callback
        +Callable data_layer
    }
    
    ChainlitConfig --> RunSettings
    ChainlitConfig --> UISettings
    ChainlitConfig --> FeaturesSettings
    ChainlitConfig --> ProjectSettings
    ChainlitConfig --> CodeSettings
```

Sources: `[backend/chainlit/config.py:300-435]()`, `[backend/chainlit/config.py:436-505]()`

### Feature Settings Breakdown

Feature settings control optional functionality and constraints:

| Feature | Type | Purpose |
|---------|------|---------|
| `spontaneous_file_upload` | `SpontaneousFileUploadFeature` | Configures MIME types, max files, and size limits for uploads |
| `audio` | `AudioFeature` | Enables bidirectional audio streaming and sets sample rate |
| `mcp` | `McpFeature` | Configures Model Context Protocol (SSE, stdio, streamable-http) |
| `latex` | `bool` | Enables rendering of mathematical expressions |
| `unsafe_allow_html` | `bool` | Allows rendering raw HTML in messages |

Sources: `[backend/chainlit/config.py:262-311]()`

---

## Configuration Loading Lifecycle

### Loading Process

Chainlit loads configuration during module initialization. The `load_config()` function triggers the full chain from file discovery to Pydantic instantiation.

```mermaid
sequenceDiagram
    participant Main as main.py / CLI
    participant LoadConfig as load_config()
    participant InitConfig as init_config()
    participant LoadSettings as load_settings()
    participant Tomli as tomli.load()
    participant GlobalConfig as config (global)
    
    Main->>LoadConfig: Import chainlit
    LoadConfig->>InitConfig: Ensure config exists
    InitConfig->>InitConfig: Create config.toml if missing
    
    LoadConfig->>LoadSettings: Read settings
    LoadSettings->>Tomli: Parse config.toml
    Tomli-->>LoadSettings: Return dict
    
    LoadSettings->>LoadSettings: Validate with Pydantic
    LoadSettings-->>LoadConfig: Settings dict
    
    LoadConfig->>GlobalConfig: Instantiate ChainlitConfig
    Note over GlobalConfig: Available as chainlit.config.config
```

Sources: `[backend/chainlit/config.py:507-609]()`, `[backend/chainlit/config.py:634-639]()`

### Hot Reload

When the CLI is run with the `--watch` flag, the server monitors `config.toml` and Python files.

```mermaid
sequenceDiagram
    participant Watcher as watch_files_for_changes()
    participant FileSystem as File System
    participant ReloadConfig as reload_config()
    participant Config as config (global)
    participant LoadModule as load_module()
    participant SocketIO as sio.emit()
    
    loop Watch Loop
        Watcher->>FileSystem: Monitor changes
        FileSystem-->>Watcher: config.toml modified
        
        Watcher->>ReloadConfig: Reload configuration
        ReloadConfig->>Config: Update settings in-place
        
        Watcher->>LoadModule: Reload Python module
        Note over LoadModule: force_refresh=True
        
        Watcher->>SocketIO: emit("reload", {})
        Note over SocketIO: Notify connected clients
    end
```

Sources: `[backend/chainlit/server.py:113-149]`, `[backend/chainlit/config.py:611-632]()`

---

## Chat Profile Configuration Overrides

### Override Mechanism

`ChatProfile` entities can contain a `config_overrides` field of type `ChainlitConfigOverrides`. This allows developers to change UI or feature settings based on the user's selected profile.

Sources: `[backend/chainlit/config.py:428-434]()`, `[cypress/e2e/config_overrides/main.py:46-60]()`

### Merge Algorithm

The `ChainlitConfig.with_overrides()` method uses a recursive dictionary merge to apply partial configuration updates.

Sources: `[backend/chainlit/config.py:489-505]()`

---

## Configuration Access Patterns

### Global Configuration Object

The `chainlit.config.config` singleton is the primary access point for backend logic.

```python
from chainlit.config import config

# Access UI settings
app_name = config.ui.name

# Check feature flags
if config.features.audio.enabled:
    pass
```

Sources: `[backend/chainlit/config.py:659-659]`, `[backend/chainlit/server.py:93-100]()`

### Configuration in HTTP Endpoints

The frontend retrieves its configuration via the `/project/settings` endpoint. This endpoint dynamically calculates the configuration by merging the base `config` with any active `ChatProfile` overrides.

```mermaid
sequenceDiagram
    participant Frontend as Frontend
    participant Endpoint as /project/settings
    participant Config as config (global)
    participant SetChatProfiles as set_chat_profiles callback
    participant Merge as with_overrides()
    
    Frontend->>Endpoint: GET ?chat_profile=mcp-enabled
    Endpoint->>SetChatProfiles: Get available profiles
    SetChatProfiles-->>Endpoint: List[ChatProfile]
    
    Endpoint->>Endpoint: Find profile by name
    alt Profile has config_overrides
        Endpoint->>Merge: config.with_overrides(overrides)
        Merge-->>Endpoint: Merged ChainlitConfig
    else No overrides
        Endpoint->>Config: Use base config
    end
    
    Endpoint-->>Frontend: JSON response with merged config
```

Sources: `[backend/chainlit/server.py:797-859]()`

---

## Translation System

### Translation Loading

Translations are managed by the `ChainlitConfig.load_translation()` method. It implements a fallback mechanism to ensure a language is always provided.

1. **Exact Match**: Looks for `{language}.json` in `.chainlit/translations/`.
2. **Parent Match**: If `fr-CA` is requested, it tries `fr.json`.
3. **Default**: Falls back to `en-US.json`.

Sources: `[backend/chainlit/config.py:445-487]()`

### Project Translations Endpoint

The `/project/translations` endpoint serves the merged translation dictionary to the React frontend.

Sources: `[backend/chainlit/server.py:779-794]`, `[backend/tests/test_server.py:35-82]()`

---

## Configuration Security

### Path Traversal Prevention

When loading translations or serving avatars, Chainlit uses `is_path_inside` to ensure requested files are within the authorized `config_dir` or `public_dir`.

Sources: `[backend/chainlit/config.py:460-461]`, `[backend/tests/test_server.py:119-160]()`

### Environment Variable Masking

If `config.project.mask_user_env` is set to `true`, the UI will render required user environment variables (like API keys) as password input types.

Sources: `[backend/chainlit/config.py:87-89]`, `[backend/chainlit/config.py:425]()`

---

# Page: WebSocket System

# WebSocket System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/session.py](backend/chainlit/session.py)
- [backend/chainlit/socket.py](backend/chainlit/socket.py)
- [backend/tests/test_socket.py](backend/tests/test_socket.py)
- [cypress/e2e/header_auth/spec.cy.ts](cypress/e2e/header_auth/spec.cy.ts)
- [libs/react-client/README.md](libs/react-client/README.md)

</details>



## Purpose and Scope

This document details the WebSocket communication layer that enables real-time bidirectional communication between the Chainlit backend and frontend. The WebSocket system is built on **Socket.IO** and handles connection establishment, authentication, event routing, session management, and message streaming.

The system bridges the "Natural Language Space" (user messages and AI responses) to the "Code Entity Space" by mapping socket events to specific Python functions (`connect`, `_authenticate_connection`, `resume_thread` in [backend/chainlit/socket.py]()) and React hooks (`useChatSession`, `useChatInteract` in [libs/react-client/README.md]()).

---

## Architecture Overview

The WebSocket system uses Socket.IO to provide reliable, bidirectional communication with automatic reconnection and fallback transport mechanisms. The server (`backend/chainlit/socket.py`) defines event handlers that process client events, while the client (`libs/react-client/README.md`) establishes connections and listens for server events.

**WebSocket Communication Architecture**

```mermaid
graph TB
    subgraph "Natural Language & UI Space"
        UserMsg["User Message / Prompt"]
        AIResp["AI Streamed Response"]
    end

    subgraph "Frontend (React)"
        useChatSession["useChatSession<br/>libs/react-client/README.md"]
        socketio_client["socket.io-client<br/>Socket instance"]
        RecoilState["Recoil State Atoms<br/>messagesState, sessionState"]
        
        useChatSession --> socketio_client
        socketio_client --> RecoilState
    end
    
    subgraph "Backend Code Entity Space"
        sio["sio (AsyncServer)<br/>chainlit.server.sio"]
        event_handlers["Event Handlers<br/>@sio.on connect<br/>backend/chainlit/socket.py"]
        WebsocketSession["WebsocketSession<br/>backend/chainlit/session.py"]
        emitter["ChainlitEmitter<br/>backend/chainlit/emitter.py"]
        
        sio --> event_handlers
        event_handlers --> WebsocketSession
        event_handlers --> emitter
    end
    
    UserMsg --> socketio_client
    socketio_client <-->|"WebSocket connection<br/>/ws/socket.io"| sio
    emitter -->|"Emit events"| socketio_client
    socketio_client --> AIResp
```

Sources: [backend/chainlit/socket.py:145-205](), [libs/react-client/README.md:39-72]()

---

## Connection Lifecycle

The WebSocket connection follows a multi-step lifecycle from initial handshake through authentication to active session management.

**Connection Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant Client as socket.io-client
    participant Server as @sio Event Handlers
    participant Session as WebsocketSession
    participant Auth as Auth Layer
    participant Callbacks as User Callbacks
    
    Client->>Server: connect(auth=WebSocketSessionAuth)
    Server->>Auth: _authenticate_connection()
    Auth-->>Server: User, token
    
    alt Session Restoration
        Server->>Session: WebsocketSession.get_by_id(sessionId)
        Session-->>Server: Existing session
        Server->>Session: session.restore(new_socket_id)
    else New Session
        Server->>Session: WebsocketSession.__init__(...)
    end
    
    Server-->>Client: connection established
    
    Client->>Server: emit('connection_successful')
    
    alt Thread Resume
        Server->>Server: resume_thread()
        Server->>Callbacks: on_chat_resume()
        Server-->>Client: emit('resume_thread', ThreadDict)
    else Fresh Start
        Server->>Callbacks: on_chat_start()
    end
    
    Client->>Server: emit('disconnect')
    Server->>Callbacks: on_chat_end()
    Server->>Server: persist_user_session()
```

Sources: [backend/chainlit/socket.py:145-204](), [backend/chainlit/socket.py:208-245](), [libs/react-client/README.md:58-63]()

### Connection Establishment

The client initiates connection with authentication parameters passed in the `auth` object of type `WebSocketSessionAuth` [backend/chainlit/socket.py:33-39]():

```python
class WebSocketSessionAuth(TypedDict):
    sessionId: str
    userEnv: str | None
    clientType: ClientType
    chatProfile: str | None
    threadId: str | None
```
[backend/chainlit/socket.py:33-39]()

Key parameters:
- `sessionId`: UUID for session persistence across reconnections.
- `userEnv`: JSON-stringified user environment variables.
- `chatProfile`: The selected chat profile name.
- `threadId`: Thread ID to resume (if any).
- `clientType`: One of `webapp`, `copilot`, `teams`, `slack`, `discord`.

The server's `@sio.on("connect")` handler [backend/chainlit/socket.py:145-204]() performs authentication, restores existing sessions via `restore_existing_session` [backend/chainlit/socket.py:53-72](), or creates new `WebsocketSession` instances [backend/chainlit/session.py:121-165]().

### Session Restoration

When a client reconnects with an existing `sessionId`, the server restores the session [backend/chainlit/socket.py:53-72]() by:
1. Looking up the session from the internal registry using `WebsocketSession.get_by_id(session_id)` [backend/chainlit/socket.py:62-62]().
2. Calling `session.restore(new_socket_id=sid)` [backend/chainlit/socket.py:67-67]().
3. Reassigning `emit` and `emit_call` functions to the new socket ID [backend/chainlit/socket.py:68-69]().

Sources: [backend/chainlit/socket.py:53-72](), [backend/chainlit/session.py:121-165]()

---

## Event Reference

The WebSocket system defines a protocol of events exchanged between client and server.

### Client to Server Events (Inbound)

| Event Name | Handler Function | Purpose |
|------------|------------------|---------|
| `connection_successful` | `connection_successful(sid)` [backend/chainlit/socket.py:208-245]() | Signals connection ready, triggers startup callbacks. |
| `client_message` | `client_message(sid, payload)` | User sends a message via `MessagePayload`. |
| `edit_message` | `edit_message(sid, payload)` | User edits an existing message. |
| `stop` | `stop(sid)` | User stops current task execution. |
| `audio_chunk` | `audio_chunk(sid, payload)` | Stream audio data from user. |
| `chat_settings_change` | `chat_settings_change(sid, settings)` | User updates settings in the UI. |

Sources: [backend/chainlit/socket.py:208-245]()

### Server to Client Events (Outbound)

These events are primarily managed by the `ChainlitEmitter` class [backend/chainlit/emitter.py:163-173]().

| Event Name | Emitter Method | Purpose |
|------------|----------------|---------|
| `resume_thread` | `resume_thread(thread_dict)` [backend/chainlit/emitter.py:195-197]() | Send a thread to the UI to resume it. |
| `audio_connection` | `update_audio_connection(state)` [backend/chainlit/emitter.py:203-205]() | Signal audio connection status. |
| `audio_chunk` | `send_audio_chunk(chunk)` [backend/chainlit/emitter.py:207-209]() | Send an audio chunk to the UI. |
| `task_start` | `task_start()` [backend/chainlit/emitter.py:122-124]() | Signal backend processing has started. |
| `task_end` | `task_end()` [backend/chainlit/emitter.py:126-128]() | Signal backend processing has finished. |
| `stream_start` | `stream_start(step_dict)` [backend/chainlit/emitter.py:130-132]() | Begin streaming a message/step. |

Sources: [backend/chainlit/emitter.py:163-213]()

---

## Authentication and Authorization

WebSocket connections require authentication when `require_login()` is enabled [backend/chainlit/socket.py:151-159]().

**Authentication Flow**

```mermaid
graph LR
    subgraph "Handshake"
        environ["WSGI Environ"] --> get_token["_get_token(environ)<br/>backend/chainlit/socket.py"]
        get_token --> cookie_parser["cookie_parser(HTTP_COOKIE)<br/>starlette.requests"]
        cookie_parser --> get_user["get_current_user(token)<br/>chainlit.auth"]
    end
    subgraph "Validation"
        get_user --> check_user{"User found?"}
        check_user -->|No| reject["ConnectionRefusedError"]
        check_user -->|Yes| accept["Create WebsocketSession"]
    end
```

Sources: [backend/chainlit/socket.py:9-13](), [backend/chainlit/socket.py:120-141](), [backend/chainlit/socket.py:150-159]()

### Token Extraction
The server extracts tokens from cookies during the initial handshake [backend/chainlit/socket.py:120-132](). The `_get_token_from_cookie` function parses the `HTTP_COOKIE` header from the WSGI environment [backend/chainlit/socket.py:121-125]().

### User Environment Validation
The server validates via `load_user_env` that all required environment variables defined in `config.project.user_env` are provided by the client in the `userEnv` auth field [backend/chainlit/socket.py:104-118]().

Sources: [backend/chainlit/socket.py:104-118](), [backend/chainlit/socket.py:120-132]()

---

## Emit and Emit Call Patterns

The system distinguishes between fire-and-forget signals and blocking requests.

### Standard Emit
Uses `sio.emit(event, data, to=sid)` [backend/chainlit/socket.py:168-170](). This is wrapped by `WebsocketSession.emit` and used for asynchronous updates where no client response is required.

### Emit Call (Request-Response)
Uses `sio.call(event, data, timeout=timeout, to=sid)` [backend/chainlit/socket.py:173-174](). This is a blocking operation on the server that waits for the client to acknowledge or respond.
- **Usage**: Implementing `AskUserMessage` or calling client-side functions.
- **Timeout**: Managed via the `timeout` parameter in `sio.call` [backend/chainlit/socket.py:173-174]().

Sources: [backend/chainlit/socket.py:168-174]()

---

## Thread Resumption

When a client connects with a `threadId`, the system attempts to restore the conversation context via `resume_thread` [backend/chainlit/socket.py:80-101]().

1. **Retrieval**: The `resume_thread` function calls `data_layer.get_thread(thread_id)` [backend/chainlit/socket.py:84-84]().
2. **Authorization**: It verifies the current `session.user.identifier` matches the thread's `userIdentifier` [backend/chainlit/socket.py:88-89]().
3. **State Restoration**: Metadata from the thread (like `chat_profile` and `chat_settings`) is loaded back into `user_sessions` [backend/chainlit/socket.py:92-99]().
4. **UI Update**: The server emits a `resume_thread` event containing the thread data [backend/chainlit/emitter.py:195-197]().

Sources: [backend/chainlit/socket.py:80-101](), [backend/chainlit/emitter.py:195-197]()

---

## Audio System Integration

The WebSocket system facilitates bidirectional audio streaming.

- **Client to Server**: The `useChatInteract` hook provides methods which emit the `audio_chunk` event [libs/react-client/README.md:140-155]().
- **Server to Client**: The `ChainlitEmitter` uses `send_audio_chunk` to emit `audio_chunk` events containing audio payload data [backend/chainlit/emitter.py:207-209]().
- **Signaling**: The `audio_connection` event toggles audio stream states.

Sources: [libs/react-client/README.md:140-155](), [backend/chainlit/emitter.py:203-209]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/context.py](backend/chainlit/context.py)
- [backend/chainlit/session.py](backend/chainlit/session.py)
- [backend/chainlit/socket.py](backend/chainlit/socket.py)
- [backend/chainlit/user_session.py](backend/chainlit/user_session.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/llama_index/test_callbacks.py](backend/tests/llama_index/test_callbacks.py)
- [backend/tests/test_context.py](backend/tests/test_context.py)
- [backend/tests/test_socket.py](backend/tests/test_socket.py)
- [backend/tests/test_step.py](backend/tests/test_step.py)
- [backend/tests/test_user_session.py](backend/tests/test_user_session.py)
- [cypress/e2e/header_auth/spec.cy.ts](cypress/e2e/header_auth/spec.cy.ts)
- [libs/react-client/README.md](libs/react-client/README.md)

</details>



Session Management in Chainlit handles user session lifecycle, state persistence, and context management across WebSocket and HTTP connections. This system maintains stateful conversations, user authentication, file uploads, and chat configurations throughout the user's interaction with the application.

For information about WebSocket communication patterns, see **2.3 Real-time Communication**. For details about user authentication and authorization, see **8. Authentication**.

## Session Architecture

Chainlit implements a hierarchical session system supporting both WebSocket and HTTP-based interactions through a common base class (`BaseSession`) and specialized implementations (`WebsocketSession`, `HTTPSession`).

### Session Class Hierarchy

```mermaid
graph TD
    BaseSession["BaseSession<br/>backend/chainlit/session.py"]
    WebsocketSession["WebsocketSession<br/>backend/chainlit/session.py"]
    HTTPSession["HTTPSession<br/>backend/chainlit/session.py"]
    
    BaseSession --> WebsocketSession
    BaseSession --> HTTPSession
    
    SessionStorage["Session Storage<br/>ws_sessions_sid<br/>ws_sessions_id"]
    ContextVar["ChainlitContext<br/>backend/chainlit/context.py"]
    
    WebsocketSession --> SessionStorage
    WebsocketSession --> ContextVar
    HTTPSession --> ContextVar
```
Sources: [backend/chainlit/session.py:121-122](), [backend/chainlit/context.py:58-61]()

The `BaseSession` class (`backend/chainlit/session.py`) provides core session functionality including file handling, user management, and metadata persistence. `WebsocketSession` extends this for real-time chat applications, while `HTTPSession` supports API-only integrations.

### Session Storage and Lookup

```mermaid
graph LR
    subgraph "Session Registration"
        NewSession["WebsocketSession()"] --> RegisterSID["ws_sessions_sid[socket_id] = session"]
        NewSession --> RegisterID["ws_sessions_id[session_id] = session"]
    end
    
    subgraph "Session Lookup"
        GetBySID["WebsocketSession.get(socket_id)"] --> LookupSID["ws_sessions_sid[socket_id]"]
        GetByID["WebsocketSession.get_by_id(session_id)"] --> LookupID["ws_sessions_id[session_id]"]
    end
    
    subgraph "Session Restoration"
        RestoreFlow["restore_existing_session()"] --> CheckID["WebsocketSession.get_by_id()"]
        CheckID --> RestoreMethod["session.restore()"]
    end
```
Sources: [backend/chainlit/session.py:340-358](), [backend/chainlit/socket.py:53-72]()

Sessions are stored in two global dictionaries for different lookup patterns. The `ws_sessions_sid` dictionary maps ephemeral socket IDs to sessions, while `ws_sessions_id` maps persistent session IDs to sessions, enabling session restoration across reconnections via `restore_existing_session` (`backend/chainlit/socket.py`).

## Session Lifecycle

### Connection and Creation

Session creation occurs during WebSocket connection establishment in the `@sio.on("connect")` handler (`backend/chainlit/socket.py`). The system first attempts to authenticate the connection using `_authenticate_connection` (`backend/chainlit/socket.py`). If authentication is required and fails, a `ConnectionRefusedError` is raised. Then, `restore_existing_session` checks if a session with the provided `sessionId` already exists and belongs to the authenticated user. If restoration is successful, the existing session's `socket_id`, `emit` functions, and `environ` are updated. If no session is restored, a new `WebsocketSession` is instantiated.

Sources: [backend/chainlit/context.py:64-71](), [backend/chainlit/session.py:121-158](), [backend/chainlit/socket.py:145-204](), [backend/chainlit/socket.py:53-72]()

### Session State Management

| State Component | Type | Purpose |
|-----------------|------|---------|
| `user` | `User \| PersistedUser` | Authentication and user identity |
| `token` | `str` | JWT or OAuth token for API access |
| `thread_id` | `str` | Unique identifier for conversation thread |
| `chat_profile` | `str` | Selected chat profile configuration |
| `chat_settings` | `Dict[str, Any]` | User-configured chat parameters |
| `user_env` | `Dict[str, str]` | Environment variables specific to user |
| `files` | `Dict[str, FileDict]` | Uploaded files cached in session |
| `current_task` | `asyncio.Task` | Currently executing async task |
| `mcp_sessions` | `Dict[str, McpSession]` | Model Context Protocol connections |

Sources: [backend/chainlit/session.py:121-158](), [backend/chainlit/session.py:236-271]()

Sessions maintain comprehensive state including user identity, conversation context, file uploads, and runtime configuration. `WebsocketSession` extends this with WebSocket-specific functionality like emit functions and `McpSession` lifecycle wrappers for MCP connections.

### MCP Session Lifecycle

`McpSession` (`backend/chainlit/session.py`) is a specialized lifecycle wrapper for Model Context Protocol connections. Each connection runs in its own `asyncio.Task` to prevent cross-task cancel-scope corruption. The `stop_mcp_task` function (`backend/chainlit/session.py`) handles signaling the background task to shut down and waiting for its completion, with a timeout to prevent hangs.

Sources: [backend/chainlit/session.py:61-94](), [backend/chainlit/session.py:25-59]()

### Thread Resume and Persistence

When a client connects with a `thread_id`, the system attempts to resume the existing conversation thread. The `BaseSession` stores `thread_id_to_resume` (`backend/chainlit/session.py`) to signal that the conversation should be reloaded from the data layer.

The `resume_thread` function (`backend/chainlit/socket.py`) is called during connection to retrieve the thread from the data layer. It verifies that the connecting user is the author of the thread and then populates `user_sessions` with the thread's metadata, including `chat_profile` and `chat_settings`.

The `persist_user_session` function (`backend/chainlit/socket.py`) is responsible for saving session metadata to the data layer by updating the associated thread.

Sources: [backend/chainlit/session.py:124](), [backend/chainlit/socket.py:80-101](), [backend/chainlit/socket.py:75-77]()

## Context Integration

### Context Variable System

```mermaid
graph LR
    subgraph "Context Variables"
        ContextVar["context_var<br/>backend/chainlit/context.py"]
        LocalSteps["local_steps<br/>backend/chainlit/context.py"]
    end
    
    subgraph "Context Initialization"
        InitWS["init_ws_context()"]
        InitHTTP["init_http_context()"]
    end
    
    subgraph "Context Access"
        GetContext["get_context()"]
        LazyProxy["context (LazyProxy)"]
    end
    
    InitWS --> ContextVar
    InitHTTP --> ContextVar
    ContextVar --> GetContext
    GetContext --> LazyProxy
```
Sources: [backend/chainlit/context.py:58-61](), [backend/chainlit/context.py:64-112]()

The context system uses Python's `ContextVar` (`backend/chainlit/context.py`) to provide thread-local access to the current session and execution state. This enables session access from any part of the application without explicit parameter passing via the `context` lazy proxy (`backend/chainlit/context.py`). `init_ws_context` and `init_http_context` set up the `ChainlitContext` for WebSocket and HTTP requests, respectively.

### Developer-Facing User Session

The `UserSession` class (`backend/chainlit/user_session.py`) provides a high-level API for developers to store and retrieve data within the current session context via the global `user_sessions` dictionary (`backend/chainlit/user_session.py`). When `user_session.get()` is called, it ensures the dictionary contains an entry for the current session ID and populates it with important session fields.

```python
# Example usage of UserSession
from chainlit.user_session import user_session

user_session.set("my_key", "my_value")
value = user_session.get("my_key")
```
Sources: [backend/chainlit/user_session.py:5-44]()

### Session Accessors

For type-safe session management, Chainlit provides `SessionAccessor` (`backend/chainlit/user_session.py`). This allows defining a key and default value once, then using `.get()`, `.set()`, and `.apply()` methods. The `create_accessor` method on `UserSession` is used to instantiate these accessors.

Sources: [backend/chainlit/user_session.py:46-86](), [backend/chainlit/user_session.py:92-153]()

## File Management

### File Persistence and Storage

Sessions manage file uploads through the `persist_file` method (`backend/chainlit/session.py`). Files are stored in a directory named after the session ID within the global `FILES_DIRECTORY`. The method creates the session-specific directory if it doesn't exist and writes file content to a unique path within that directory.

```mermaid
graph LR
    subgraph "File Persistence Flow"
        PersistCall["persist_file()"]
        Mkdir["files_dir.mkdir()"]
        UUID["Generate file_id"]
        Write["Write to disk"]
        Cache["Update session.files"]
    end
    
    PersistCall --> Mkdir
    Mkdir --> UUID
    UUID --> Write
    Write --> Cache
```
Sources: [backend/chainlit/session.py:167-200]()

### File Metadata

The `session.files` dictionary stores `FileDict` objects, including the generated ID, local path, original name, MIME type, and file size.

Sources: [backend/chainlit/session.py:159]()

## Session Metadata and Persistence

### Metadata Serialization

Session metadata is cleaned before persistence using `clean_metadata` (`backend/chainlit/session.py`). This function ensures all data is JSON-serializable and enforces a maximum size (default 1MB) to prevent database bloat, utilizing `JSONEncoderIgnoreNonSerializable` to skip unsupported objects.

Sources: [backend/chainlit/session.py:98-119]()

### Persistence Logic

The `to_persistable` method merges current session state (such as `chat_settings` and `chat_profile`) into the metadata dictionary before it is saved by the data layer via `persist_user_session` (`backend/chainlit/socket.py`).

Sources: [backend/chainlit/session.py:203-217](), [backend/chainlit/socket.py:75-77]()

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [cypress/e2e/edit_message/spec.cy.ts](cypress/e2e/edit_message/spec.cy.ts)
- [cypress/e2e/llama_index_cb/spec.cy.ts](cypress/e2e/llama_index_cb/spec.cy.ts)
- [cypress/e2e/on_chat_start/main.py](cypress/e2e/on_chat_start/main.py)
- [cypress/e2e/on_chat_start/spec.cy.ts](cypress/e2e/on_chat_start/spec.cy.ts)

</details>



The Callback System provides a decorator-based API for developers to hook into Chainlit's lifecycle events. Callbacks allow applications to respond to user interactions, manage authentication, handle messages, configure profiles, and customize behavior without modifying Chainlit's core code. All callbacks are registered as Python decorators that store function references in `config.code` for later invocation by the server.

---

## Callback Registration Architecture

### Decorator Pattern and Storage

Chainlit callbacks use Python decorators to register user-defined functions. When a decorator like `@cl.on_message` is applied, it stores the wrapped function in `config.code` and returns the original function unchanged.

Title: Callback Registration and Invocation Flow
```mermaid
flowchart TB
    UserCode["User Application Code<br/>@cl.on_message<br/>async def handle()"]
    Decorator["Callback Decorator<br/>on_message()"]
    WrapUser["wrap_user_function()<br/>Async compatibility wrapper"]
    CodeSettings["config.code<br/>on_message: Callable"]
    Server["Server Components<br/>server.py"]
    Invoke["Callback Invocation<br/>await config.code.on_message(msg)"]
    
    UserCode --> Decorator
    Decorator --> WrapUser
    WrapUser --> CodeSettings
    Server --> CodeSettings
    CodeSettings --> Invoke
```
Sources: [backend/chainlit/callbacks.py:145-166](), [backend/chainlit/config.py:1-50]()

### The wrap_user_function Utility

The `wrap_user_function` helper ensures compatibility between the framework and user-defined code by normalizing synchronous and asynchronous calls.

| Feature | Purpose | Controlled By |
|---------|---------|---------------|
| **Async Conversion** | Converts sync functions to async using `make_async` | [backend/chainlit/utils.py:1-20]() |
| **Task Creation** | Runs callback as background task vs blocking | `with_task` parameter |
| **Context Injection** | Ensures `ChainlitContext` is available | [backend/chainlit/context.py:1-20]() |

When `with_task=True`, the callback runs in the background. When `with_task=False`, execution blocks until completion, which is critical for authentication hooks where a return value is required immediately.

Sources: [backend/chainlit/callbacks.py:18-19](), [backend/chainlit/callbacks.py:39](), [backend/chainlit/callbacks.py:82]()

---

## CodeSettings Schema

All callbacks are stored in the `CodeSettings` class within `ChainlitConfig`. This class acts as the registry for all user-defined logic.

Title: Code Entity Space - Callback Storage
```mermaid
classDiagram
    class CodeSettings {
        +Dict~str,Callable~ action_callbacks
        +Callable on_app_startup
        +Callable on_app_shutdown
        +Callable on_chat_start
        +Callable on_chat_end
        +Callable on_chat_resume
        +Callable on_message
        +Callable on_stop
        +Callable on_feedback
        +Callable password_auth_callback
        +Callable header_auth_callback
        +Callable oauth_callback
        +Callable on_logout
        +Callable on_audio_start
        +Callable on_audio_chunk
        +Callable on_audio_end
        +Callable on_settings_update
        +Callable set_chat_profiles
        +Callable set_starters
        +Callable author_rename
        +Callable data_layer
        +Callable on_window_message
        +Callable on_shared_thread_view
        +Callable on_mcp_connect
        +Callable on_mcp_disconnect
    }
    
    class ChainlitConfig {
        +CodeSettings code
    }
    
    ChainlitConfig --> CodeSettings
```
Sources: [backend/chainlit/config.py:1-50]()

---

## Callback Categories

### Application Lifecycle Callbacks

These hooks run during the FastAPI lifespan, allowing for resource initialization and cleanup.

| Callback | Signature | Invocation Point |
|----------|-----------|------------------|
| `@on_app_startup` | `() -> None \| Awaitable[None]` | `lifespan` startup [backend/chainlit/server.py:93-94]() |
| `@on_app_shutdown` | `() -> None \| Awaitable[None]` | `lifespan` cleanup [backend/chainlit/server.py:170-171]() |

Sources: [backend/chainlit/callbacks.py:21-62](), [backend/chainlit/server.py:90-196]()

### Authentication Callbacks

Authentication callbacks validate user identity and return a `User` or `PersistedUser`. These are blocking calls invoked during the HTTP request lifecycle.

| Callback | Parameters | Return | Invoked By |
|----------|------------|--------|------------|
| `@password_auth_callback` | `username, password` | `Optional[User]` | `/login` [backend/chainlit/callbacks.py:65-83]() |
| `@header_auth_callback` | `headers` | `Optional[User]` | `/auth/header` [backend/chainlit/callbacks.py:86-104]() |
| `@oauth_callback` | `provider_id, token, ...` | `Optional[User]` | OAuth flow [backend/chainlit/callbacks.py:107-132]() |

Sources: [backend/chainlit/callbacks.py:65-132](), [backend/tests/test_callbacks.py:13-102]()

### Message and Chat Lifecycle

The `@on_message` callback is the primary entry point for user interaction. It is automatically wrapped in a `Step` for observability, ensuring that the processing logic appears as a nested "run" in the UI.

Title: on_message Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Server as server.py
    participant Callback as @on_message
    participant StepEntity as Step(name="on_message")
    participant UserFunc as User Handler
    
    User->>Server: WebSocket Message
    Server->>Callback: Invoke config.code.on_message(msg)
    Callback->>StepEntity: Create Step(parent_id=msg.id)
    StepEntity->>UserFunc: Call user function
    UserFunc-->>StepEntity: Process/Respond
    StepEntity-->>Callback: Close Step
```
Sources: [backend/chainlit/callbacks.py:145-166]()

| Callback | Parameters | Wrapped with Step |
|----------|------------|-------------------|
| `@on_chat_start` | None | Yes (`on_chat_start`) [backend/chainlit/callbacks.py:194-224]() |
| `@on_chat_resume` | `thread: ThreadDict` | No [backend/chainlit/callbacks.py:280-292]() |
| `@on_chat_end` | None | No [backend/chainlit/callbacks.py:332-343]() |
| `@on_stop` | None | No [backend/chainlit/callbacks.py:361-379]() |

Sources: [backend/chainlit/callbacks.py:194-379]()

### Specialized Callbacks

- **`@action_callback(name)`**: Responds to specific button clicks. Stored in `action_callbacks` dictionary within `CodeSettings` [backend/chainlit/callbacks.py:361-379]().
- **`@author_rename`**: A transformation hook that modifies the `author` field of a `Message` or `Step` before it is sent to the UI [backend/chainlit/callbacks.py:395-411]().
- **`@on_feedback`**: Triggered when a user provides feedback (thumbs up/down) on a message [backend/chainlit/callbacks.py:345-359]().
- **`@on_window_message`**: Handles `postMessage` events coming from a host window, enabling bidirectional communication for Copilot integrations [backend/chainlit/callbacks.py:179-192]().
- **`@on_shared_thread_view`**: Controls authorization logic when a user attempts to view a shared thread [backend/chainlit/callbacks.py:423-436]().
- **`@on_settings_edit`**: Triggered when a user edits chat settings in the UI [backend/chainlit/callbacks.py:307-319]().
- **`@on_settings_update`**: Triggered when a user updates chat settings in the UI [backend/chainlit/callbacks.py:321-330]().
- **`@set_chat_profiles`**: Allows dynamic definition of chat profiles [backend/chainlit/callbacks.py:465-476]().
- **`@set_starters`**: Allows dynamic definition of chat starters [backend/chainlit/callbacks.py:478-489]().
- **`@set_starter_categories`**: Allows dynamic definition of starter categories [backend/chainlit/callbacks.py:491-502]().
- **`@data_layer`**: Registers a custom data layer implementation [backend/chainlit/callbacks.py:504-515]().
- **`@on_audio_start`**: Triggered when audio streaming starts [backend/chainlit/callbacks.py:517-528]().
- **`@on_audio_chunk`**: Triggered for each incoming audio chunk [backend/chainlit/callbacks.py:530-541]().
- **`@on_audio_end`**: Triggered when audio streaming ends [backend/chainlit/callbacks.py:543-553]().

Sources: [backend/chainlit/callbacks.py:179-553]()

---

## MCP (Model Context Protocol) Callbacks

MCP callbacks manage the lifecycle of connections to MCP servers, allowing developers to respond when tools or resources become available via the protocol.

| Callback | Parameters | Purpose |
|----------|------------|---------|
| `@on_mcp_connect` | `session, connection` | Logic to run when a new MCP session is established |
| `@on_mcp_disconnect` | `connection` | Cleanup logic on MCP disconnection |

Sources: [backend/chainlit/callbacks.py:438-463]()

---

## Utility Functions

### send_window_message
Sends arbitrary JSON-serializable data from the backend to the host window via a `window.postMessage` event.
```python
await cl.send_window_message({"type": "navigation", "url": "/settings"})
```
Sources: [backend/chainlit/callbacks.py:169-177]()

### author_rename Integration
This callback is integrated directly into the `send()` methods of core message entities.
- **Message**: [backend/chainlit/__init__.py:1-225]()
- **Step**: [backend/chainlit/__init__.py:1-225]()

Sources: [backend/chainlit/callbacks.py:395-411]()

---

## Error Handling and Resilience

Callback execution is designed to be resilient to prevent user-defined logic from crashing the entire server. For example, in feedback handling, if the `@on_feedback` callback raises an exception, the error is logged, but the server still returns a successful response to the client to ensure UI consistency.

Sources: [backend/chainlit/server.py:1-2206]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/cli/__init__.py](backend/chainlit/cli/__init__.py)
- [backend/chainlit/logger.py](backend/chainlit/logger.py)
- [backend/chainlit/utils.py](backend/chainlit/utils.py)

</details>



The Chainlit CLI provides command-line tools for running, initializing, and managing Chainlit applications. The CLI serves as the primary entry point for developers to interact with the framework from the terminal.

The CLI entry point is defined in `pyproject.toml` as:
```toml
[project.scripts]
chainlit = "chainlit.cli:cli"
```
This maps the `chainlit` command to the `cli()` function in the `chainlit.cli` module, enabling users to run commands like `chainlit run app.py` directly from their terminal after installing the package.

For information about the FastAPI server that the CLI starts, see page 3.1. For details about configuration management, see page 3.2.

Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py), [`backend/chainlit/utils.py`](backend/chainlit/utils.py)

## Command Structure

The Chainlit CLI is built using the `click` library and exposes several commands for different development and deployment scenarios. The main CLI function is decorated with `@click.group()` to support multiple subcommands [backend/chainlit/cli/__init__.py:51-54]().

**CLI Command Architecture**
```mermaid
graph TB
    CliEntry["cli()"]
    
    subgraph "CLI Commands"
        RunCmd["chainlit run<br/>chainlit_run()"]
        HelloCmd["chainlit hello<br/>chainlit_hello()"]
        InitCmd["chainlit init<br/>chainlit_init()"]
        SecretCmd["chainlit create-secret<br/>chainlit_create_secret()"]
        LintCmd["chainlit lint-translations<br/>chainlit_lint_translations()"]
    end
    
    subgraph "Core Implementation Functions"
        RunChainlit["run_chainlit()"]
        CheckFile["check_file()"]
        LoadModule["load_module()"]
        AssertApp["assert_app()"]
    end
    
    subgraph "Server Infrastructure"
        UvicornConfig["uvicorn.Config"]
        UvicornServer["uvicorn.Server"]
        ChainlitServer["chainlit.server:app"]
    end
    
    CliEntry --> RunCmd
    CliEntry --> HelloCmd
    CliEntry --> InitCmd
    CliEntry --> SecretCmd
    CliEntry --> LintCmd
    
    RunCmd --> RunChainlit
    HelloCmd --> RunChainlit
    
    RunChainlit --> CheckFile
    RunChainlit --> LoadModule
    RunChainlit --> AssertApp
    RunChainlit --> UvicornConfig
    
    UvicornConfig --> UvicornServer
    UvicornServer --> ChainlitServer
```
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py), [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py)

## Main Commands

### Run Command

The `chainlit run` command starts a Chainlit application. It accepts a target Python file and various configuration options [backend/chainlit/cli/__init__.py:120-121]().

**Command Signature:**
```bash
chainlit run [OPTIONS] TARGET
```

| Option | Environment Variable | Default | Description |
|--------|---------------------|---------|-------------|
| `--watch / -w` | `WATCH` | False | Reload app when the module changes [backend/chainlit/cli/__init__.py:123-129]() |
| `--headless / -h` | `HEADLESS` | False | Prevent auto-opening the app in the browser [backend/chainlit/cli/__init__.py:130-137]() |
| `--debug / -d` | `DEBUG` | False | Set the log level to debug [backend/chainlit/cli/__init__.py:138-145]() |
| `--ci / -c` | `CI` | False | Flag to run in CI mode (disables cache, sets fake OpenAI key) [backend/chainlit/cli/__init__.py:146-153]() |
| `--no-cache` | `NO_CACHE` | False | Disable third-party caches, such as LangChain [backend/chainlit/cli/__init__.py:154-160]() |
| `--ssl-cert` | `CHAINLIT_SSL_CERT` | None | Specify the file path for the SSL certificate [backend/chainlit/cli/__init__.py:161-165]() |
| `--ssl-key` | `CHAINLIT_SSL_KEY` | None | Specify the file path for the SSL key [backend/chainlit/cli/__init__.py:166-172]() |
| `--host` | `CHAINLIT_HOST` | 127.0.0.1 | Specify a different host to run the server on [backend/chainlit/cli/__init__.py:173-173]() |
| `--port` | `CHAINLIT_PORT` | 8000 | Specify a different port to run the server on [backend/chainlit/cli/__init__.py:174-174]() |
| `--root-path` | `CHAINLIT_ROOT_PATH` | "" | Specify a different root path to run the server on [backend/chainlit/cli/__init__.py:175-175]() |

**Run Command Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant CliRun["chainlit_run()"]
    participant CheckFile["check_file()"]
    participant LoadModule["load_module()"]
    participant AssertApp["assert_app()"]
    participant RunChainlit["run_chainlit()"]
    participant Uvicorn["uvicorn.Server"]
    
    User->>CliRun: chainlit run app.py
    CliRun->>CheckFile: validate target file exists
    CheckFile-->>CliRun: file path validated
    CliRun->>LoadModule: import user module
    LoadModule-->>CliRun: module loaded
    CliRun->>AssertApp: verify callbacks defined
    AssertApp-->>CliRun: validation passed
    CliRun->>RunChainlit: execute with config
    RunChainlit->>Uvicorn: start ASGI server
    Uvicorn-->>User: server running
```
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py), [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py), [`backend/chainlit/utils.py`](backend/chainlit/utils.py)

### Hello Command

The `chainlit hello` command runs a built-in demo application to showcase Chainlit features [backend/chainlit/cli/__init__.py:220-221](). This command uses the same `run_chainlit()` function as the run command, but targets the built-in sample file `backend/chainlit/sample/hello.py` [backend/chainlit/cli/__init__.py:223-224]().

**Command Signature:**
```bash
chainlit hello
```
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py)

### Init Command

The `chainlit init` command initializes a new Chainlit project by creating a default `config.toml` file in the current directory [backend/chainlit/cli/__init__.py:227-228]().

**Command Signature:**
```bash
chainlit init
```

This command calls the `init_config(log=True)` function which creates the configuration file with default settings [backend/chainlit/cli/__init__.py:230-230]().
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py)

### Create Secret Command

The `chainlit create-secret` command generates a random JWT secret key for authentication [backend/chainlit/cli/__init__.py:233-234](). This secret is used to sign authentication tokens.

**Command Signature:**
```bash
chainlit create-secret
```

The command outputs a randomly generated secret string using `random_secret()` that should be set as the `CHAINLIT_AUTH_SECRET` environment variable [backend/chainlit/cli/__init__.py:236-238]().
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py)

### Lint Translations Command

The `chainlit lint-translations` command validates internationalization translation files to ensure they are correctly formatted and complete [backend/chainlit/cli/__init__.py:241-242]().

**Command Signature:**
```bash
chainlit lint-translations
```
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py)

## Server Startup Process

The `run_chainlit()` function in [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py) orchestrates the complete application startup sequence.

**Startup Sequence Steps:**

1.  **Environment Configuration**: Reads host, port, SSL settings, and WebSocket configuration (`UVICORN_WS_PER_MESSAGE_DEFLATE`) from environment variables [backend/chainlit/cli/__init__.py:59-80]().
2.  **File Validation**: Uses `check_file()` to ensure the target Python file exists and has a `.py` or `.py3` extension [backend/chainlit/utils.py:111-130]().
3.  **Module Loading**: Dynamically imports the user's Python module using `load_module()` [backend/chainlit/cli/__init__.py:86-86]().
4.  **Application Validation**: Confirms at least one required callback (`on_chat_start`, `on_message`, or `on_audio_chunk`) is defined via `assert_app()` [backend/chainlit/cli/__init__.py:39-47]().
5.  **Security Setup**: Ensures JWT secret exists for authentication via `ensure_jwt_secret()` [backend/chainlit/cli/__init__.py:88-88]().
6.  **Content Initialization**: Creates `chainlit.md` if missing via `init_markdown()` and initializes LangChain cache if enabled via `init_lc_cache()` [backend/chainlit/cli/__init__.py:92-95]().
7.  **Server Launch**: Configures and starts the Uvicorn ASGI server using `asyncio.run()` with a nested event loop provided by `nest_asyncio` [backend/chainlit/cli/__init__.py:100-115]().

**Server Startup Flow**
```mermaid
graph TD
    Start["run_chainlit()"]
    
    subgraph "Pre-flight Checks"
        CheckFile["check_file(target)"]
        LoadMod["load_module(target)"]
        Assert["assert_app()"]
        JWT["ensure_jwt_secret()"]
    end
    
    subgraph "Initialization"
        Markdown["init_markdown()"]
        Cache["init_lc_cache()"]
        ConfigRun["config.run setup"]
    end
    
    subgraph "Server Launch"
        UvConfig["uvicorn.Config<br/>(app, host, port, ssl)"]
        UvServer["uvicorn.Server"]
        Serve["asyncio.run(server.serve())"]
    end
    
    Start --> CheckFile
    CheckFile --> LoadMod
    LoadMod --> Assert
    Assert --> JWT
    JWT --> Markdown
    Markdown --> Cache
    Cache --> ConfigRun
    ConfigRun --> UvConfig
    UvConfig --> UvServer
    UvServer --> Serve
```
Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py), [`backend/chainlit/utils.py`](backend/chainlit/utils.py)

## Embedding Applications

The `mount_chainlit()` function in [`backend/chainlit/utils.py`](backend/chainlit/utils.py) enables embedding Chainlit applications as sub-applications within existing FastAPI applications.

**Function Signature:**
```python
def mount_chainlit(app: FastAPI, target: str, path="/chainlit")
```

**Mounting Process**
```mermaid
graph TD
    MountCall["mount_chainlit(app, target, path)"]
    
    subgraph "Validation & Setup"
        CheckFile["check_file(target)"]
        LoadModule["load_module(target)"]
        EnsureJWT["ensure_jwt_secret()"]
    end
    
    subgraph "Middleware Layer"
        Middleware["ChainlitMiddleware"]
        PathCheck["Check request.url.path"]
        Match["forward to Chainlit"]
        NotMatch["return 404 Response"]
    end
    
    subgraph "Application Integration"
        ChainlitApp["chainlit.server:app"]
        AddMiddleware["chainlit_app.add_middleware()"]
        Mount["app.mount(path, chainlit_app)"]
    end
    
    MountCall --> CheckFile
    CheckFile --> LoadModule
    LoadModule --> EnsureJWT
    EnsureJWT --> ChainlitApp
    ChainlitApp --> Middleware
    Middleware --> AddMiddleware
    AddMiddleware --> Mount
    
    PathCheck --> Match
    PathCheck --> NotMatch
```

The `ChainlitMiddleware` class prevents routing conflicts by validating that incoming requests match the mount path. If a request's path doesn't start with the configured subpath, the middleware returns a 404 response instead of forwarding to Chainlit's default route [backend/chainlit/utils.py:153-171]().
Sources: [`backend/chainlit/utils.py`](backend/chainlit/utils.py)

## Configuration and Environment Variables

The CLI system supports extensive configuration through environment variables, which are parsed during `run_chainlit()`:

| Variable | Purpose |
|----------|---------|
| `CHAINLIT_HOST` | Server binding address [backend/chainlit/cli/__init__.py:59-59]() |
| `CHAINLIT_PORT` | Server port [backend/chainlit/cli/__init__.py:60-60]() |
| `CHAINLIT_ROOT_PATH` | Server root path [backend/chainlit/cli/__init__.py:61-61]() |
| `CHAINLIT_SSL_CERT` | Path to SSL certificate [backend/chainlit/cli/__init__.py:63-63]() |
| `CHAINLIT_SSL_KEY` | Path to SSL key [backend/chainlit/cli/__init__.py:64-64]() |
| `UVICORN_WS_PROTOCOL` | WebSocket protocol (auto, h11, etc.) [backend/chainlit/cli/__init__.py:75-75]() |
| `UVICORN_WS_PER_MESSAGE_DEFLATE` | Enable/disable WS compression [backend/chainlit/cli/__init__.py:66-73]() |

Sources: [`backend/chainlit/cli/__init__.py`](backend/chainlit/cli/__init__.py)

---

# Page: Emitter System

# Emitter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/emitter.py](backend/chainlit/emitter.py)
- [backend/tests/test_emitter.py](backend/tests/test_emitter.py)
- [cypress/e2e/step_icon/main.py](cypress/e2e/step_icon/main.py)
- [cypress/e2e/step_icon/spec.cy.ts](cypress/e2e/step_icon/spec.cy.ts)
- [frontend/src/components/chat/Messages/Message/Avatar.tsx](frontend/src/components/chat/Messages/Message/Avatar.tsx)
- [frontend/src/lib/message.ts](frontend/src/lib/message.ts)
- [libs/react-client/src/state.ts](libs/react-client/src/state.ts)
- [libs/react-client/src/useChatInteract.ts](libs/react-client/src/useChatInteract.ts)
- [libs/react-client/src/useChatSession.ts](libs/react-client/src/useChatSession.ts)

</details>



The Chainlit emitter system provides bidirectional communication between the Python backend and the React frontend through Socket.IO events. The `ChainlitEmitter` class serves as the primary interface for sending real-time updates to the UI, including messages, streaming tokens, interactive prompts, and UI state changes.

The emitter is attached to each `WebsocketSession` [backend/chainlit/session.py:186-202]() and is accessible through the `chat_context.emitter` within user callback functions [backend/chainlit/chat_context.py:7-25](). It integrates with the Socket.IO WebSocket system to deliver events to the frontend client.

## Emitter Architecture Overview

The emitter system consists of two main classes: `BaseChainlitEmitter` (a stub for testing) [backend/chainlit/emitter.py:33-161]() and `ChainlitEmitter` (the production implementation) [backend/chainlit/emitter.py:163-450](). The emitter obtains `emit` and `emit_call` functions from the `WebsocketSession` and uses them to send Socket.IO events to the connected client.

### Emitter Class Hierarchy and Session Integration

The following diagram illustrates how the `ChainlitEmitter` interacts with the `WebsocketSession` and the underlying Socket.IO server.

**Emitter System Architecture**
```mermaid
graph TD
    BaseChainlitEmitter["BaseChainlitEmitter<br/>[backend/chainlit/emitter.py:33]"]
    ChainlitEmitter["ChainlitEmitter<br/>[backend/chainlit/emitter.py:163]"]
    WebsocketSession["WebsocketSession<br/>[backend/chainlit/session.py:219]"]
    ReactClient["useChatSession.ts<br/>[libs/react-client/src/useChatSession.ts:61]"]
    RecoilState["state.ts<br/>[libs/react-client/src/state.ts]"]
    
    BaseChainlitEmitter -->|"inherits"| ChainlitEmitter
    WebsocketSession -->|"provides emit/emit_call"| ChainlitEmitter
    ChainlitEmitter -->|"sends events"| ReactClient
    ReactClient -->|"updates"| RecoilState
    
    subgraph "Backend Space"
        BaseChainlitEmitter
        ChainlitEmitter
        WebsocketSession
    end
    
    subgraph "Frontend Space"
        ReactClient
        RecoilState
    end
```

Sources: [backend/chainlit/emitter.py:33-52](), [backend/chainlit/emitter.py:163-174](), [libs/react-client/src/useChatSession.ts:61-140](), [libs/react-client/src/state.ts:57-61]()

## BaseChainlitEmitter and ChainlitEmitter Classes

### BaseChainlitEmitter
The `BaseChainlitEmitter` class is a stub implementation used for testing and as a base interface [backend/chainlit/emitter.py:33-40](). It defines the signature for all communication methods but performs no operations [backend/chainlit/emitter.py:46-161]().

### ChainlitEmitter
The `ChainlitEmitter` class is the production implementation. It requires a `WebsocketSession` instance during initialization [backend/chainlit/emitter.py:171-173]().

| Property/Method | Purpose | Implementation Detail |
|----------------|---------|-----------------------|
| `emit` | Property for fire-and-forget events | Returns `session.emit` [backend/chainlit/emitter.py:185-189]() |
| `emit_call` | Property for request-response events | Returns `session.emit_call` [backend/chainlit/emitter.py:191-193]() |
| `session` | The active websocket session | Typed as `WebsocketSession` [backend/chainlit/emitter.py:169]() |

Sources: [backend/chainlit/emitter.py:33-193]()

## Communication Patterns: Emit vs Emit Call

The system distinguishes between asynchronous notifications and synchronous requests that require user feedback.

### Emit Pattern (Fire and Forget)
Used for updates where the backend does not wait for a client acknowledgment.

**Emit Event Flow**
```mermaid
sequenceDiagram
    participant B as "Chainlit Backend"
    participant E as "ChainlitEmitter [backend/chainlit/emitter.py]"
    participant S as "WebsocketSession [backend/chainlit/session.py]"
    participant F as "Frontend [libs/react-client/src/useChatSession.ts]"
    
    B->>E: send_step(step_dict)
    E->>S: emit("new_message", step_dict)
    S->>F: socket.on("new_message", ...)
    F->>F: setMessages(addMessage(...))
```

Sources: [backend/chainlit/emitter.py:236-238](), [libs/react-client/src/useChatSession.ts:316-324](), [backend/tests/test_emitter.py:42-54]()

### Emit Call Pattern (Request and Response)
Used when the backend needs to "ask" the user something or call a frontend function and wait for the result. This pattern uses Socket.IO's acknowledgment mechanism.

**Emit Call Event Flow**
```mermaid
sequenceDiagram
    participant B as "Chainlit Backend"
    participant E as "ChainlitEmitter [backend/chainlit/emitter.py]"
    participant S as "WebsocketSession [backend/chainlit/session.py]"
    participant F as "Frontend [libs/react-client/src/useChatSession.ts]"
    
    B->>E: send_ask_user(step_dict, spec)
    E->>S: emit_call("ask", payload, timeout)
    S->>F: socket.on("ask", (payload, callback) => ...)
    Note over F: User inputs text/file
    F-->>S: callback(response_data)
    S-->>E: return response_data
    E-->>B: return response_data
```

Sources: [backend/chainlit/emitter.py:308-383](), [libs/react-client/src/useChatSession.ts:431-445]()

## Core Emitter Methods

The `ChainlitEmitter` provides specialized methods for various UI interactions.

### Message and Step Lifecycle
These methods manage the visibility and content of steps/messages in the UI.

| Method | Socket Event | Description |
|--------|--------------|-------------|
| `send_step` | `new_message` | Renders a new message or step in the chat [backend/chainlit/emitter.py:236-238]() |
| `update_step` | `update_message` | Updates an existing message by ID [backend/chainlit/emitter.py:240-242]() |
| `delete_step` | `delete_message` | Removes a message from the UI [backend/chainlit/emitter.py:244-246]() |

Sources: [backend/chainlit/emitter.py:236-246]()

### Streaming and Tokens
Used for real-time LLM output display.

*   `stream_start(step_dict)`: Signals the start of a streaming sequence [backend/chainlit/emitter.py:443-448]().
*   `send_token(id, token, is_sequence, is_input)`: Sends a single token or a sequence update to a specific message ID [backend/chainlit/emitter.py:450-455]().

Sources: [backend/chainlit/emitter.py:443-455]()

### Audio System
Handles bidirectional audio communication.

*   `update_audio_connection(state)`: Signals if audio is "on" or "off" [backend/chainlit/emitter.py:203-205]().
*   `send_audio_chunk(chunk)`: Sends a PCM16 audio chunk to the client [backend/chainlit/emitter.py:207-209]().
*   `send_audio_interrupt()`: Stops the current audio playback on the client [backend/chainlit/emitter.py:211-213]().

Sources: [backend/chainlit/emitter.py:203-213]()

### Interactive Prompts (AskUser)
The `send_ask_user` method is the primary way to halt backend execution until a user provides input [backend/chainlit/emitter.py:308-383](). It accepts an `AskSpec` which defines the expected input type (text, file, action, or element).

Sources: [backend/chainlit/emitter.py:186-455]()

## Integration with the Data Layer

The emitter often acts as the final step in a lifecycle that includes persistence. For example, in `Message.send()`, the message is typically persisted via the data layer before the emitter is called to update the UI.

The `ChainlitEmitter` also handles thread resumption by emitting the `resume_thread` event [backend/chainlit/emitter.py:195-197](), which allows the frontend to populate the chat history from the data layer.

Sources: [backend/chainlit/emitter.py:195-197](), [backend/chainlit/message.py:12-30]()

## Frontend Event Handling

On the React side, `useChatSession` sets up listeners for these events and updates the Recoil state, which triggers component re-renders.

| Event | Frontend State Updated | Component Affected |
|-------|-----------------------|--------------------|
| `new_message` | `messagesState` [libs/react-client/src/useChatSession.ts:316]() | `MessageAvatar` [frontend/src/components/chat/Messages/Message/Avatar.tsx:28]() |
| `task_start` | `loadingState` [libs/react-client/src/useChatSession.ts:202]() | Loading spinners / Chat Input |
| `audio_chunk` | `wavStreamPlayer` [libs/react-client/src/useChatSession.ts:241]() | Audio playback |
| `ask` | `askUserState` [libs/react-client/src/useChatSession.ts:431]() | Interactive Action/File/Element Prompt UI |

Sources: [libs/react-client/src/useChatSession.ts:195-466](), [libs/react-client/src/state.ts:68-124](), [frontend/src/components/chat/Messages/Message/Avatar.tsx:28]()

---

# Page: Thread and File Management

# Thread and File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [cypress/e2e/ask_custom_element/main.py](cypress/e2e/ask_custom_element/main.py)
- [cypress/e2e/ask_custom_element/public/elements/JiraTicket.jsx](cypress/e2e/ask_custom_element/public/elements/JiraTicket.jsx)
- [cypress/e2e/ask_custom_element/spec.cy.ts](cypress/e2e/ask_custom_element/spec.cy.ts)
- [libs/react-client/src/types/file.ts](libs/react-client/src/types/file.ts)
- [libs/react-client/src/useChatData.ts](libs/react-client/src/useChatData.ts)

</details>



This document describes how Chainlit manages conversation threads and file uploads/downloads, including thread sharing, permissions, and file validation. For information about the broader session lifecycle and WebSocket connection management, see [Session Management](). For details on how threads are persisted to storage backends, see [Data Layer]().

---

## Thread Structure and Lifecycle

### ThreadDict Data Model

Threads in Chainlit represent conversation sessions that can be persisted, resumed, and shared. The canonical thread structure is defined by the `ThreadDict` type.

**Thread Data Structure**
```mermaid
graph LR
    ThreadDict["ThreadDict (chainlit.types)"]
    ThreadDict --> id["id: str"]
    ThreadDict --> createdAt["createdAt: str"]
    ThreadDict --> name["name: Optional[str]"]
    ThreadDict --> userId["userId: Optional[str]"]
    ThreadDict --> userIdentifier["userIdentifier: Optional[str]"]
    ThreadDict --> tags["tags: Optional[List[str]]"]
    ThreadDict --> metadata["metadata: Optional[Dict]"]
    ThreadDict --> steps["steps: List[StepDict]"]
    ThreadDict --> elements["elements: Optional[List[ElementDict]]"]
```
Sources: [backend/chainlit/types.py:39-49](), [backend/chainlit/server.py:1146-1182]()

The `metadata` field is a flexible dictionary that stores:
- `chat_profile`: The active chat profile when the thread was created [backend/chainlit/server.py:814-815]().
- `chat_settings`: User chat settings at thread creation [backend/chainlit/server.py:816-817]().
- `env`: User environment variables (if `persist_user_env` is enabled) [backend/chainlit/server.py:818-820]().
- `is_shared`: Boolean flag indicating if the thread is publicly shareable [backend/chainlit/server.py:1162-1163]().
- `shared_at`: Timestamp when the thread was shared (optional) [backend/chainlit/server.py:1164-1165]().
- Custom application-specific metadata.

Sources: [backend/chainlit/types.py:39-49](), [backend/chainlit/server.py:1146-1182]()

### Thread Creation

Threads are created implicitly during WebSocket connection or via the data layer. When a user connects without a `threadId`, a new thread is created automatically. If a `threadId` is provided, the existing thread is resumed instead. The `auto_tag_thread` feature can automatically tag threads with the current chat profile name.

Sources: [backend/chainlit/server.py:797-859](), [backend/chainlit/config.py:109-110]()

---

## Thread Management Operations

### Listing Threads

**Endpoint**: `POST /project/threads` [backend/chainlit/server.py:915]()

Returns a paginated list of threads for the authenticated user. The request uses cursor-based pagination.

| Request Parameter | Type | Description |
|------------------|------|-------------|
| `pagination.first` | int | Number of threads to fetch |
| `pagination.cursor` | Optional[str] | Cursor for next page |
| `filter.feedback` | Literal[0, 1] \| None | Filter by feedback value |
| `filter.userId` | str \| None | Filter by user ID (auto-set) |
| `filter.search` | str \| None | Search query |

**Response Structure**:
```json
{
  "pageInfo": {
    "hasNextPage": true,
    "startCursor": "cursor_string",
    "endCursor": "cursor_string"
  },
  "data": [/* ThreadDict objects */]
}
```

The implementation automatically restricts threads to the current user by resolving the `user.id` from the data layer if only an identifier is present [backend/chainlit/server.py:928-932]().

Sources: [backend/chainlit/server.py:915-941](), [backend/chainlit/types.py:51-117]()

### Getting a Specific Thread

**Endpoint**: `GET /project/thread/{thread_id}` [backend/chainlit/server.py:943]()

Retrieves a specific thread. This endpoint requires:
1. User authentication via `get_current_user` [backend/chainlit/server.py:946]().
2. Thread author verification via `is_thread_author` [backend/chainlit/server.py:953]().

The `is_thread_author` function checks that the requesting user's identifier matches the thread's `userIdentifier` stored in the database [backend/chainlit/data/acl.py:7-19]().

Sources: [backend/chainlit/server.py:943-962](), [backend/chainlit/data/acl.py:7-19]()

### Renaming a Thread

**Endpoint**: `PUT /project/thread` [backend/chainlit/server.py:1121]()

Updates the thread name after verifying thread authorship. The operation delegates to `data_layer.update_thread(thread_id, name=payload.name)`.

Sources: [backend/chainlit/server.py:1121-1144](), [backend/chainlit/types.py:217-220]()

### Deleting a Thread

**Endpoint**: `DELETE /project/thread` [backend/chainlit/server.py:2053]()

Permanently deletes a thread after verifying authorship. It calls `data_layer.delete_thread(payload.threadId)`. The frontend component `ThreadList` handles the UI logic for deleting a thread, including clearing the current chat session if the deleted thread is active [frontend/src/components/LeftSidebar/ThreadList.tsx:207-215]().

Sources: [backend/chainlit/server.py:2053-2072](), [backend/chainlit/types.py:227-229]()

---

## Thread Sharing System

### Share/Unshare Mechanism

**Endpoint**: `PUT /project/thread/share` [backend/chainlit/server.py:1146]()

**Thread Sharing Flow**
```mermaid
sequenceDiagram
    participant User as Thread Author
    participant API as PUT /project/thread/share
    participant DL as BaseDataLayer (get_data_layer)
    participant Meta as Thread Metadata

    User->>API: share_thread(threadId, isShared)
    API->>DL: get_thread(thread_id)
    DL-->>API: ThreadDict
    API->>API: is_thread_author(thread_id, user)
    API->>Meta: metadata.is_shared = isShared
    alt isShared == true
        API->>Meta: metadata.shared_at = timestamp
    else isShared == false
        API->>Meta: remove shared_at
    end
    API->>DL: update_thread(thread_id, metadata=updated)
    DL-->>API: Success
    API-->>User: {"success": true}
```
Sources: [backend/chainlit/server.py:1146-1182](), [backend/chainlit/types.py:222-225]()

The implementation strips sensitive metadata (`chat_profile`, `chat_settings`, `env`) from the thread metadata if sharing is disabled, or preserves non-sensitive fields when enabling sharing [backend/chainlit/server.py:1162-1175](). 

Sources: [backend/chainlit/server.py:1146-1182](), [backend/chainlit/types.py:222-225]()

### Viewing Shared Threads

**Endpoint**: `GET /project/share/{thread_id}` [backend/chainlit/server.py:964]()

This endpoint allows viewing a thread if:
1. The `metadata.is_shared` flag is `True` [backend/chainlit/server.py:996]().
2. The `on_shared_thread_view` callback returns `True` [backend/chainlit/server.py:990-992]().

**Shared Thread Authorization Logic**
```mermaid
graph TD
    Request["GET /project/share/{thread_id}"]
    Request --> GetThread["data_layer.get_thread(thread_id)"]
    GetThread --> ThreadExists{"Thread exists?"}
    ThreadExists -->|No| Return404["Return 404"]
    ThreadExists -->|Yes| ParseMeta["Parse metadata"]
    ParseMeta --> CheckCallback{"on_shared_thread_view<br/>callback defined?"}
    CheckCallback -->|Yes| CallCallback["user_can_view =<br/>await config.code.on_shared_thread_view(thread, user)"]
    CheckCallback -->|No| DefaultFalse["user_can_view = False"]
    CallCallback --> ExtractFlag["is_shared =<br/>metadata.get('is_shared')"]
    DefaultFalse --> ExtractFlag
    ExtractFlag --> BothCheck{"user_can_view OR<br/>is_shared?"}
    BothCheck -->|No| Return404_2["Return 404<br/>(hide existence)"]
    BothCheck -->|Yes| StripSensitive["Remove chat_profile,<br/>chat_settings, env"]
    StripSensitive --> ReturnThread["Return ThreadDict"]
```
Sources: [backend/chainlit/server.py:964-1016]()

### Custom Authorization with `on_shared_thread_view`

Applications can implement fine-grained sharing control using the `@cl.on_shared_thread_view` decorator. This is useful for allowing admins or specific roles to view threads regardless of the public share flag.

Sources: [backend/chainlit/callbacks.py:456-467](), [backend/tests/test_callbacks.py:520-614]()

---

## Thread Resumption

When a user reconnects with an existing `thread_id`, the thread is restored. The resume operation:

1. Fetches the thread from the data layer [backend/chainlit/server.py:804]().
2. Restores session state from thread metadata, including `chat_profile` and `user_env` [backend/chainlit/server.py:814-825]().
3. Calls the `@on_chat_resume` callback with the full `ThreadDict` [backend/chainlit/server.py:840]().
4. Emits `resume_thread` event to the UI with existing steps and elements [backend/chainlit/server.py:851-857]().

Sources: [backend/chainlit/server.py:797-859](), [backend/chainlit/callbacks.py:211-224]()

---

## File Management

### File Upload System

Chainlit supports two file upload mechanisms:

1. **Spontaneous File Upload**: Users attach files to messages at any time. Configured in `config.toml` under `[features.spontaneous_file_upload]` [backend/chainlit/config.py:126-140]().
2. **Ask-Based Upload**: Application explicitly requests files via `AskFileMessage` [backend/chainlit/message.py:45-49](). 

Sources: [backend/chainlit/config.py:126-140](), [backend/chainlit/message.py:45-49]()

### Validation and MIME Handling

The `_validate_mime` function (internal to `server.py`) handles validation against the `accept` configuration [backend/chainlit/server.py:1936]().

| Pattern | Example | Description |
|---------|---------|-------------|
| Exact match | `"image/png"` | Matches specific MIME type |
| Wildcard | `"image/*"` | Matches any subtype of image |
| Catch-all | `"*/*"` | Allows any file (not recommended) |
| Extension map | `{"application/octet-stream": [".xyz"]}` | Matches files ending in `.xyz` even if MIME is generic |

Sources: [backend/chainlit/server.py:1936-2051](), [backend/chainlit/config.py:126-140]()

### File Storage and Elements

When a file is uploaded, it is initially stored in the session's temporary `.files` directory [backend/chainlit/config.py:60-61](). If a data layer is present, the file is persisted as an `Element`.

**File to Element Flow**
```mermaid
graph TD
    Upload["POST /project/file"] --> PersistTemp["Save to .files/temp"]
    PersistTemp --> CreateElement["cl.Element(path=temp_path)"]
    CreateElement --> DataLayer["ChainlitDataLayer.create_element(element)"]
    DataLayer --> StorageClient["BaseStorageClient.upload_file()"]
    StorageClient --> SignedURL["Get Signed URL"]
    SignedURL --> UI["Display Element in UI"]
```
Sources: [backend/chainlit/element.py:70-128](), [backend/chainlit/data/chainlit_data_layer.py:155-236]()

### File Download

**Endpoint**: `GET /project/file/{file_id}` [backend/chainlit/server.py:1866]()

**Access Control Rules**:
- User must be authenticated [backend/chainlit/server.py:1870]().
- The session associated with the file must belong to the current user [backend/chainlit/server.py:1879-1884]().
- The file must exist in the session's `files` registry [backend/chainlit/server.py:1886]().

Sources: [backend/chainlit/server.py:1866-1934](), [backend/tests/test_server.py:254-436]()

---

## Configuration Reference

### config.toml Settings

```toml
[project]
# Whether to persist user environment variables (API keys) to the database
persist_user_env = false
# Whether to mask user environment variables in the UI
mask_user_env = false

[features]
# Allow users to share threads
allow_thread_sharing = false

[features.spontaneous_file_upload]
    enabled = true
    accept = ["*/*"]
    max_files = 20
    max_size_mb = 500
```
Sources: [backend/chainlit/config.py:82-140]()

---

# Page: Step and Message System

# Step and Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



## Purpose and Scope

This document describes the core Step and Message abstractions that form the foundation of Chainlit's execution tracking and UI display system. Steps represent individual units of execution (LLM calls, tool usage, chains, etc.), while Messages are specialized Steps for user-facing communication.

As a parent page, this section provides a high-level overview. For deep technical details, see the following child pages:
- [Step Lifecycle](#4.1) — Detailed documentation on Step creation, `send()`, `update()`, `remove()`, streaming, `auto_collapse`, and the `@step` decorator.
- [Message Types](#4.2) — Reference for `Message`, Ask-style interactive messages (`AskUserMessage`, `AskFileMessage`, `AskActionMessage`, `AskElementMessage`), and `ErrorMessage`.
- [Element System](#4.3) — Explanation of element types, attachment mechanisms, rendering, `ElementSidebar`, and scoped vs global elements.

---

## Overview: Step and Message Abstractions

Steps and Messages form a tree structure representing the execution flow of a Chainlit application. Each node in this tree can contain input/output data, timing information, LLM generation metadata, and attached elements like images or files.

### Code Entity Space to Natural Language Space

Title: Code and UI Abstraction Mapping

```mermaid
graph TB
    subgraph "Backend Code Entities (Code Space)"
        StepClass["Step class<br/>[backend/chainlit/step.py:173-200]"]
        MessageClass["Message class<br/>[backend/chainlit/message.py:202-225]"]
        StepDecorator["@step decorator<br/>[backend/chainlit/step.py:79-170]"]
        Emitter["ChainlitEmitter<br/>[backend/chainlit/emitter.py]"]
    end

    subgraph "Frontend Components (UI Space)"
        StepComponent["Step component<br/>[frontend/src/components/chat/Messages/Message/Step.tsx:19-108]"]
        MessageDisplay["Message display<br/>Markdown/Elements"]
        Loader["Task Loader<br/>stream_start / send_token"]
    end

    StepClass -- "serialized to StepDict" --> StepComponent
    MessageClass -- "renders as" --> MessageDisplay
    StepDecorator -- "wraps function as" --> StepClass
    Emitter -- "sends stream events" --> Loader
```
Sources: [backend/chainlit/step.py:173-200](), [backend/chainlit/message.py:202-225](), [frontend/src/components/chat/Messages/Message/Step.tsx:19-108](), [backend/chainlit/message.py:192-199]()

---

## Step Class Architecture

The `Step` class is the fundamental building block for tracking execution units. Each step represents a discrete operation with timing, input/output, and metadata.

### Core Properties

| Property | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique identifier (UUID v4) [backend/chainlit/step.py:173-200]() |
| `name` | `str` | Display name in the UI [backend/chainlit/step.py:173-200]() |
| `type` | `TrueStepType` | Category: `llm`, `tool`, `run`, `assistant_message`, etc. [backend/chainlit/step.py:173-200]() |
| `parent_id` | `Optional[str]` | ID of the parent step for nested display [backend/chainlit/step.py:173-200]() |
| `input` | `str` | Input data, automatically serialized [backend/chainlit/step.py:173-200]() |
| `output` | `str` | Output data, automatically serialized [backend/chainlit/step.py:173-200]() |
| `generation` | `BaseGeneration` | LLM-specific metadata (tokens, model, etc.) [backend/chainlit/step.py:173-200]() |
| `auto_collapse` | `bool` | If true, the step collapses in UI after execution [backend/chainlit/step.py:173-200]() |

For details on step states and lifecycle management, see [Step Lifecycle](#4.1).

Sources: [backend/chainlit/step.py:173-200](), [libs/react-client/src/types/step.ts:15-40]()

---

## Step Usage Patterns

Chainlit provides multiple ways to instrument code to create steps.

### 1. Decorator Pattern
The `@step` decorator wraps functions to automatically capture inputs (via `inspect.signature`), outputs, and execution time [backend/chainlit/step.py:79-170]().
```python
@cl.step(type="tool", name="Search")
async def search_tool(query: str):
    return "Results for " + query
```

### 2. Context Manager Pattern
Used for manual instrumentation within a block of code, supporting both `async with` and `with` syntax [backend/chainlit/step.py:79-170]().

For comprehensive usage examples, see [Step Lifecycle](#4.1).

Sources: [backend/chainlit/step.py:79-170](), [backend/chainlit/step.py:72-76]()

---

## Message System

Messages extend the `Step` abstraction but are specialized for user-assistant interaction. They include support for interactive "Ask" patterns that pause execution for user feedback.

### Interaction Flow: Code to Socket

Title: Ask Message Interaction Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Msg as "AskUserMessage [backend/chainlit/message.py]"
    participant Emit as "ChainlitEmitter [backend/chainlit/context.py]"
    participant SIO as "Socket.IO Handler"
    participant UI as "Frontend UI"

    App->>Msg: "send()"
    Msg->>Emit: "send_ask_user(step_dict, spec)"
    Emit->>SIO: "emit_call('ask', data)"
    SIO-->>UI: "WebSocket Event: 'ask'"
    UI-->>SIO: "User Response"
    SIO-->>Emit: "Return Response"
    Emit-->>Msg: "Return Dict"
    Msg-->>App: "Return User Input"
```
Sources: [backend/chainlit/message.py:159-175]()

For details on all message classes and interactive prompts, see [Message Types](#4.2).

---

## Element System

Elements are non-textual attachments (Images, Files, PDF, Plotly, etc.) that can be associated with any Step or Message via attachment mechanisms.

**Key Features:**
- **Inferred Types:** The system can infer element types from MIME types.
- **Pluggable Storage:** Elements are persisted via the data layer abstractions [backend/chainlit/data/__init__.py:14-111]().
- **Display Modes:** Supports inline, side sidebar, and page display modes.

For implementation details and supported types, see [Element System](#4.3).

Sources: [backend/chainlit/data/__init__.py:14-111](), [libs/react-client/src/types/element.ts:1-13]()

---

## Performance and Observability

Steps with `type="llm"` capture generation objects which track critical metrics for LLM monitoring.

- **Token Counts:** Tracked via `token_count` in generation objects.
- **Time to First Token (TTFT):** Captured to measure streaming latency.
- **Generation Metadata:** Includes model name and provider-specific details.

Sources: [backend/chainlit/langchain/callbacks.py:94-106](), [backend/chainlit/llama_index/callbacks.py:146-193]()

---

## Chain of Thought (CoT) Control

The visibility of intermediate steps (non-messages) is controlled by the `config.ui.cot` parameter [backend/chainlit/step.py:22-31](). Intermediate steps are filtered out if CoT is hidden unless they are explicit run steps.

Sources: [backend/chainlit/step.py:22-31](), [frontend/src/components/chat/Messages/Message/Step.tsx:24-68]()

---

# Page: Step Lifecycle

# Step Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/context.py](backend/chainlit/context.py)
- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [backend/chainlit/user_session.py](backend/chainlit/user_session.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/llama_index/test_callbacks.py](backend/tests/llama_index/test_callbacks.py)
- [backend/tests/test_context.py](backend/tests/test_context.py)
- [backend/tests/test_step.py](backend/tests/test_step.py)
- [backend/tests/test_user_session.py](backend/tests/test_user_session.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



## Purpose and Scope

This document describes the lifecycle of `Step` objects in Chainlit, from creation to persistence. Steps are the fundamental execution units that represent discrete operations in a conversational AI application, including LLM calls, tool invocations, and intermediate processing stages. This page covers:

- Step creation patterns (direct instantiation, decorators, context managers)
- Lifecycle phases (initialization, send, update, remove, streaming)
- Parent-child relationships and automatic hierarchy construction via context variables
- Token streaming mechanics and content serialization
- Chain of Thought (CoT) visibility control, step stubbing, and `auto_collapse` behavior

For information about Message-specific behavior and interactive messages, see [Message Types](). For Element attachment to Steps, see [Element System]().

---

## Step Creation Patterns

Steps can be created through multiple mechanisms, each suited to different use cases.

### Direct Instantiation

The `Step` class can be instantiated directly with configuration parameters:

```python
step = Step(
    name="my_operation",
    type="tool",
    parent_id=optional_parent_id,
    metadata={"key": "value"}
)
```

**Key Parameters:**
- `name`: Display name in the UI. Defaults to `config.ui.name` [backend/chainlit/step.py:202-202]().
- `type`: One of `TrueStepType` values (`llm`, `tool`, `embedding`, `run`, `undefined`, etc.) [backend/chainlit/step.py:203-203]().
- `id`: Auto-generated UUID if not provided [backend/chainlit/step.py:222-222]().
- `parent_id`: ID of parent step (auto-detected if not provided via `local_steps`) [backend/chainlit/step.py:227-227]().
- `metadata`: Arbitrary dictionary for custom data [backend/chainlit/step.py:207-207]().
- `tags`: List of string tags [backend/chainlit/step.py:208-208]().
- `show_input`: Controls input visibility (bool or `"json"`) [backend/chainlit/step.py:213-213]().
- `language`: Syntax highlighting language for content [backend/chainlit/step.py:209-209]().
- `auto_collapse`: Whether the step should be collapsed in the UI once finished [backend/chainlit/step.py:212-212]().

Sources: [backend/chainlit/step.py:200-215]()

### Decorator Pattern

The `@step` decorator automatically wraps functions to create Steps. It supports both sync and async functions [backend/chainlit/step.py:94-164]().

```python
@step(name="process_data", type="tool", auto_collapse=True)
async def process_data(input_text: str):
    # Function body becomes step execution
    result = perform_processing(input_text)
    return result
```

The decorator:
1. Creates a Step with the specified configuration [backend/chainlit/step.py:107-119]().
2. Captures function arguments as step input using `flatten_args_kwargs` [backend/chainlit/step.py:121-121]().
3. Captures the return value as step output [backend/chainlit/step.py:127-127]().
4. Handles exceptions by setting `is_error=True` and capturing the error message [backend/chainlit/step.py:129-130]().

Sources: [backend/chainlit/step.py:79-170]()

### Context Manager Pattern

Steps implement both async and sync context manager protocols.

Title: Step Context Manager Execution Flow
```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant Step as "chainlit.step.Step"
    participant local_steps as "chainlit.context.local_steps"
    participant Emitter as "chainlit.emitter.ChainlitEmitter"
    participant DataLayer as "chainlit.data.BaseDataLayer"

    Code->>Step: __aenter__()
    Step->>Step: Set start = utc_now()
    Step->>local_steps: Get previous_steps
    local_steps-->>Step: Returns parent stack
    Step->>Step: Set parent_id from stack top
    Step->>local_steps: Push self to stack
    Step->>Step: call send()
    Step->>DataLayer: create_step(StepDict)
    Step->>Emitter: send_step(StepDict)
    Step-->>Code: Returns self
    
    Note over Code: Function body executes
    
    Code->>Step: __aexit__(exc_type, exc_val, ...)
    Step->>Step: Set end = utc_now()
    alt Exception occurred
        Step->>Step: Set output = str(exc_val)
        Step->>Step: Set is_error = True
    end
    Step->>local_steps: Remove self from stack
    Step->>DataLayer: update_step(StepDict)
    Step->>Emitter: update_step(StepDict)
```

Sources: [backend/chainlit/step.py:438-491]()

---

## Lifecycle Phases

### State Overview

Title: Step State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created: "chainlit.step.Step.__init__()"
    Created --> Started: "send() or __aenter__()"
    Started --> Streaming: "stream_token()"
    Started --> Executing: Normal execution
    Streaming --> Executing: Tokens accumulated
    Executing --> Ended: "update() or __aexit__()"
    Ended --> Persisted: "BaseDataLayer.update_step()"
    Persisted --> [*]
    
    Executing --> Removed: "remove()"
    Removed --> [*]
```

Sources: [backend/chainlit/step.py:173-491]()

### Initialization Phase

When a `Step` is instantiated:

1. **ID Assignment**: Generate UUID or use provided ID [backend/chainlit/step.py:222-222]().
2. **Thread Context**: Capture `context.session.thread_id` [backend/chainlit/step.py:219-219]().
3. **Timestamp**: Set `created_at = utc_now()` [backend/chainlit/step.py:189-189]().
4. **Initial State**: Set `streaming=False`, `persisted=False` [backend/chainlit/step.py:180-181]().
5. **Content Initialization**: Set `_input=""` and `_output=""` [backend/chainlit/step.py:217-218]().

Sources: [backend/chainlit/step.py:173-235]()

### Start Phase (`send`)

The start phase occurs when `send()` is called explicitly or via context manager entry [backend/chainlit/step.py:359-359]().

**Start Actions:**

Title: Step Start Logic
```mermaid
graph TD
    A["Start Phase Triggered"] --> B["Set start = utc_now()"]
    B --> C["Determine parent_id"]
    C --> D{"parent_id set?"}
    D -- No --> E["Check local_steps stack"]
    E --> F["Set parent_id from stack top"]
    D -- Yes --> G["Keep existing parent_id"]
    F --> G
    G --> H["Update local_steps stack"]
    H --> I["Call author_rename callback"]
    I --> J["Create StepDict"]
    J --> K["Persist to DataLayer (asyncio.create_task)"]
    J --> L["Send to UI via ChainlitEmitter"]
    K --> M["Set persisted=True"]
    L --> M
    M --> N["Return self"]
```

Sources: [backend/chainlit/step.py:359-390](), [backend/chainlit/step.py:438-448]()

### Execution and Content Phase

During execution, content properties are processed via getters and setters:

- **Input/Output Processing**: The `_process_content()` method handles serialization [backend/chainlit/step.py:237-237]().
  1. Strips binary data (replaces `bytes` with `"STRIPPED_BINARY_DATA"`) [backend/chainlit/step.py:246-246]().
  2. Converts dict/list/tuple to formatted JSON [backend/chainlit/step.py:250-250]().
  3. Automatically sets `language="json"` for structured data [backend/chainlit/step.py:251-251]().
- **Metadata**: Arbitrary data stored in `self.metadata` [backend/chainlit/step.py:186-186]().
- **Generation**: Attaches `BaseGeneration` (LLM metadata) to the step [backend/chainlit/step.py:192-192]().

Sources: [backend/chainlit/step.py:237-288]()

### Streaming Phase

Steps support token-by-token streaming via `stream_token()` [backend/chainlit/step.py:392-392]().

Title: Streaming Sequence
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Step as "chainlit.step.Step"
    participant Emitter as "chainlit.emitter.ChainlitEmitter"
    participant UI as "React Frontend (Step.tsx)"

    App->>Step: stream_token("Hello", is_sequence=False)
    Step->>Step: Append to output
    alt First token (streaming=False)
        Step->>Step: Set streaming=True
        Step->>Emitter: stream_start(StepDict)
        Emitter->>UI: Socket.IO 'stream_start'
    else Subsequent tokens
        Step->>Emitter: send_token(id, token, ...)
        Emitter->>UI: Socket.IO 'stream_token'
    end
```

Sources: [backend/chainlit/step.py:392-425](), [frontend/src/components/chat/Messages/Message/Step.tsx:19-41]()

### Update Phase (`update`)

The `update()` method allows modifying a step that has already been sent to the UI [backend/chainlit/message.py:100-100]().

1. **Streaming Flag**: Sets `self.streaming = False` if it was streaming [backend/chainlit/message.py:107-109]().
2. **Chat Context**: Adds the updated message/step to `chat_context` [backend/chainlit/message.py:111-111]().
3. **Data Layer**: Asynchronously calls `data_layer.update_step(step_dict)` [backend/chainlit/message.py:114-116]().
4. **UI Emitter**: Sends `update_step` event to the frontend [backend/chainlit/message.py:122-122]().

Sources: [backend/chainlit/message.py:100-124]()

### Removal Phase (`remove`)

The `remove()` method deletes a step from the UI and persistence layer [backend/chainlit/message.py:126-126]().

1. **Context Cleanup**: Removes step from `chat_context` [backend/chainlit/message.py:130-130]().
2. **Data Layer**: Asynchronously calls `data_layer.delete_step(step_dict["id"])` [backend/chainlit/message.py:132-135]().
3. **UI Emitter**: Sends `delete_step` event to the frontend [backend/chainlit/message.py:141-141]().

Sources: [backend/chainlit/message.py:126-143]()

---

## Parent-Child Relationships

Chainlit maintains a hierarchy using the `local_steps` `ContextVar` [backend/chainlit/context.py:59-61]().

- **Stack Management**: When a step starts, it pushes itself onto the `local_steps` stack [backend/chainlit/step.py:446-446]().
- **Auto-Detection**: New steps check the stack to find their `parent_id` [backend/chainlit/step.py:443-443]().
- **Popping**: When a step ends (context manager exit), it removes itself from the stack [backend/chainlit/step.py:488-488]().

Sources: [backend/chainlit/step.py:438-489]()

---

## Visibility and CoT Control

### Chain of Thought (CoT) Filtering

The `config.ui.cot` setting in configuration determines step visibility [backend/chainlit/step.py:28-30]().

- **Full**: All steps visible.
- **Hidden**: Only messages and top-level runs are visible.
- **Filtering Logic**: `check_add_step_in_cot()` identifies if a step should be hidden based on its type and name [backend/chainlit/step.py:22-31]().

### Step Stubbing

If a step is filtered out, a "stub" is sent to the UI instead of the full data [backend/chainlit/step.py:33-42]().

```python
def stub_step(step: "Step") -> "StepDict":
    return {
        "type": step.type,
        "name": step.name,
        "id": step.id,
        "parentId": step.parent_id,
        "threadId": step.thread_id,
        "input": "",
        "output": "",
    }
```

Sources: [backend/chainlit/step.py:22-42]()

### Auto-Collapse Behavior

The `auto_collapse` parameter allows steps to be automatically closed in the UI once they finish executing. The React frontend monitors the `using` state (active execution) and resets the accordion open value when `autoCollapse` is true and execution ends [frontend/src/components/chat/Messages/Message/Step.tsx:37-41]().

Sources: [backend/chainlit/step.py:212-212](), [frontend/src/components/chat/Messages/Message/Step.tsx:37-41]()

---

## Data Layer Persistence

Persistence is asynchronous and handled via `asyncio.create_task` [backend/chainlit/message.py:116-116, 135-135]().

| Operation | Trigger | Data Layer Method |
|-----------|---------|-------------------|
| Create | `send()` / `__aenter__` | `create_step(step_dict)` |
| Update | `update()` / `__aexit__` | `update_step(step_dict)` |
| Delete | `remove()` | `delete_step(id)` |

Sources: [backend/chainlit/step.py:312-357, 359-390](), [backend/chainlit/message.py:114-114], [backend/chainlit/message.py:134-134]()

---

# Page: Message Types

# Message Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/Elements/Text.tsx](frontend/src/components/Elements/Text.tsx)
- [frontend/src/components/Markdown.tsx](frontend/src/components/Markdown.tsx)
- [frontend/src/components/chat/Messages/Message/Content/index.tsx](frontend/src/components/chat/Messages/Message/Content/index.tsx)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [frontend/src/components/chat/Messages/Message/index.tsx](frontend/src/components/chat/Messages/Message/index.tsx)
- [frontend/src/components/chat/WelcomeScreen.tsx](frontend/src/components/chat/WelcomeScreen.tsx)
- [frontend/src/components/header/ChatProfiles.tsx](frontend/src/components/header/ChatProfiles.tsx)
- [frontend/src/components/header/Readme.tsx](frontend/src/components/header/Readme.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



## Purpose and Scope

This document covers the various message types in Chainlit that represent user-visible chat interactions. Messages are distinct from Steps (see [Step Lifecycle](4.1)) in that they are specifically designed for chat UI display and user interaction, while Steps represent execution units that may or may not be visible to users. Messages appear in the main chat thread and can include actions, elements, and interactive prompts.

For information about attaching visual content to messages, see [Element System](4.3). For action callbacks triggered by message buttons, see [Action Callbacks](10.1).

Sources: [backend/chainlit/message.py:31-626](), [backend/chainlit/step.py:173-511]()

## Message Class Hierarchy

The following diagram shows the inheritance structure of message classes in Chainlit. All messages eventually inherit from `MessageBase`, which defines the core communication protocol with the frontend.

**Message Class Inheritance**
```mermaid
classDiagram
    class MessageBase {
        +str id
        +str thread_id
        +str author
        +str content
        +MessageStepType type
        +bool streaming
        +str created_at
        +Optional~str~ parent_id
        +Optional~str~ language
        +Optional~Dict~ metadata
        +Optional~List[str]~ tags
        +bool wait_for_answer
        +send()
        +update()
        +remove()
        +stream_token(token)
        #_create()
    }
    
    class Message {
        +List~Action~ actions
        +List~ElementBased~ elements
        +send()
        +update()
        +remove_actions()
    }
    
    class ErrorMessage {
        +bool is_error
        +send()
    }
    
    class AskMessageBase {
        +remove()
    }
    
    class AskUserMessage {
        +int timeout
        +bool raise_on_timeout
        +send() Union~StepDict, None~
    }
    
    class AskFileMessage {
        +Union~List[str], Dict~ accept
        +int max_size_mb
        +int max_files
        +int timeout
        +bool raise_on_timeout
        +send() Union~List~AskFileResponse~, None~
    }
    
    class AskActionMessage {
        +List~Action~ actions
        +int timeout
        +bool raise_on_timeout
        +send() Union~AskActionResponse, None~
    }
    
    class AskElementMessage {
        +CustomElement element
        +int timeout
        +bool raise_on_timeout
        +send() Union~AskElementResponse, None~
    }
    
    MessageBase <|-- Message
    MessageBase <|-- ErrorMessage
    MessageBase <|-- AskMessageBase
    AskMessageBase <|-- AskUserMessage
    AskMessageBase <|-- AskFileMessage
    AskMessageBase <|-- AskActionMessage
    AskMessageBase <|-- AskElementMessage
```
Sources: [backend/chainlit/message.py:31-626]()

## MessageBase: Common Foundation

`MessageBase` is the abstract base class providing core functionality for all message types. It handles common properties, serialization, persistence, and communication with the UI via the `ChainlitEmitter`.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `str` | Unique identifier, auto-generated if not provided [backend/chainlit/message.py:58-59]() |
| `thread_id` | `str` | Associated conversation thread [backend/chainlit/message.py:51-51]() |
| `author` | `str` | Display name shown in UI (defaults to `config.ui.name`) [backend/chainlit/message.py:69-69]() |
| `content` | `str` | Message text or content [backend/chainlit/message.py:35-35]() |
| `type` | `MessageStepType` | Display type: `"assistant_message"`, `"user_message"`, or `"system_message"` [backend/chainlit/message.py:36-36]() |
| `streaming` | `bool` | Whether message is currently streaming [backend/chainlit/message.py:37-37]() |
| `created_at` | `str` | ISO timestamp of creation [backend/chainlit/message.py:38-38]() |
| `parent_id` | `Optional[str]` | Parent step ID for nesting, determined from `local_steps` [backend/chainlit/message.py:53-56]() |
| `language` | `Optional[str]` | Code language for syntax highlighting [backend/chainlit/message.py:45-45]() |
| `metadata` | `Optional[Dict]` | Additional metadata for observability [backend/chainlit/message.py:46-46]() |
| `wait_for_answer` | `bool` | Whether message is waiting for user response [backend/chainlit/message.py:48-48]() |

Sources: [backend/chainlit/message.py:31-48](), [libs/react-client/src/types/step.ts:3-13]()

### Core Methods

#### send()
Sends the message to the UI and persists it to the data layer. It applies `author_rename` if configured in `config.code.author_rename` [backend/chainlit/message.py:165-166]().

**Message Send Sequence**
```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant MessageBase
    participant Emitter as "ChainlitEmitter"
    participant DataLayer as "BaseDataLayer"
    
    Code->>MessageBase: send()
    MessageBase->>MessageBase: Set created_at via utc_now() [backend/chainlit/message.py:160-161]()
    MessageBase->>MessageBase: _create() [backend/chainlit/message.py:171-171]()
    MessageBase->>DataLayer: create_step(step_dict) [backend/chainlit/message.py:150-150]()
    MessageBase->>Emitter: send_step(step_dict) [backend/chainlit/message.py:173-173]()
    MessageBase-->>Code: Return self
```
Sources: [backend/chainlit/message.py:159-175](), [backend/chainlit/step.py:15-19]()

#### update()
Updates an existing message in the UI and persistence layer. If the message is currently streaming, it stops streaming before updating [backend/chainlit/message.py:107-108]().

#### stream_token()
Streams individual tokens to the UI. It triggers `stream_start` on the first token [backend/chainlit/message.py:192-195]() and subsequent `send_token` events [backend/chainlit/message.py:197-199]().

Sources: [backend/chainlit/message.py:100-201]()

## Message: Primary Chat Message

The `Message` class is the primary message type for displaying assistant and user messages. It extends `MessageBase` with support for actions and elements.

### Content Processing
The constructor automatically processes content. If a dictionary is provided, it attempts to JSON-serialize it and sets the language to `"json"`.

### Actions and Elements
Messages can include interactive buttons (`Action`) and visual content (`ElementBased`). These are sent asynchronously after the message itself.

Sources: [backend/chainlit/message.py:202-300]()

## ErrorMessage: Error Display

`ErrorMessage` is a specialized message type that marks `is_error = True`. In the UI, this triggers specific styling, handled in components like `Step.tsx` to display an error indicator.

Sources: [backend/chainlit/message.py:301-335](), [frontend/src/components/chat/Messages/Message/Step.tsx:29-83]()

## Ask Messages: Interactive User Prompts

Ask messages implement the request-response pattern, blocking execution until the user responds or a timeout occurs. They utilize `context.emitter.emit_call` to wait for a socket response.

**Ask Message Interaction**
```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant AskMessage as "AskUserMessage"
    participant Emitter as "ChainlitEmitter"
    participant Socket as "Socket.IO"
    participant UI as "React UI"
    
    Code->>AskMessage: send()
    AskMessage->>Emitter: send_ask_user(step_dict, spec)
    Emitter->>Socket: emit_call("ask", payload)
    Socket->>UI: Receive Ask Payload
    UI->>Socket: Emit "ask_reply" (User Input)
    Socket->>Emitter: Return Response
    Emitter->>AskMessage: Return StepDict
    AskMessage-->>Code: Return Result
```
Sources: [backend/chainlit/message.py:336-341]()

### Specific Ask Types

1. **AskUserMessage**: Prompts for text input. Returns the user's text in the `output` field of the returned `StepDict`.
2. **AskFileMessage**: Prompts for file uploads. Uses `AskFileSpec` to define constraints like `accept` (MIME types), `max_files`, and `max_size_mb`.
3. **AskActionMessage**: Prompts the user to select one of multiple `Action` buttons. Returns an `AskActionResponse` containing the `payload` of the clicked button.
4. **AskElementMessage**: Prompts the user to interact with a `CustomElement`. Returns an `AskElementResponse`.

Sources: [backend/chainlit/message.py:342-626]()

## Step vs Message Comparison

While both represent items in the execution trace, they serve different roles.

| Feature | Message | Step |
|---------|---------|------|
| **Class** | `Message` [backend/chainlit/message.py:202]() | `Step` [backend/chainlit/step.py:173]() |
| **Visibility** | Always visible in chat | Visibility can be hidden via `config.ui.cot` [backend/chainlit/step.py:22-30]() |
| **Content** | Primary `content` field | Both `input` and `output` [backend/chainlit/step.py:217-218]() |
| **Interaction** | Actions and Elements supported | Focused on execution logic/LLM calls |
| **Auto-Collapse** | N/A | Supported via `auto_collapse` [backend/chainlit/step.py:212]() |

Sources: [backend/chainlit/message.py:31-49](), [backend/chainlit/step.py:173-231]()

## Natural Language to Code Entity Mapping

This diagram bridges user-facing concepts to the underlying backend and frontend implementation entities.

**Conceptual Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg[""The User sent a message""]
        BotMsg[""The Bot replied""]
        Prompt[""The Bot asked for a file""]
        CustomElementInteraction[""User interacted with a custom element""]
    end

    subgraph "Code Entity Space (Backend)"
        B_Msg["Message [backend/chainlit/message.py:202]"]
        B_AskFile["AskFileMessage [backend/chainlit/message.py:401]"]
        B_AskElement["AskElementMessage [backend/chainlit/message.py:558]"]
        B_Step["Step [backend/chainlit/step.py:173]"]
        Emitter["ChainlitEmitter [backend/chainlit/emitter.py]"]
    end

    subgraph "Code Entity Space (Frontend)"
        F_StepComp["Step Component [frontend/src/components/chat/Messages/Message/Step.tsx:19]"]
        F_IStep["IStep Interface [libs/react-client/src/types/step.ts:15]"]
        F_MessageContent["MessageContent [frontend/src/components/chat/Messages/Message/Content/index.tsx:33]"]
    end

    UserMsg --> B_Step
    BotMsg --> B_Msg
    Prompt --> B_AskFile
    CustomElementInteraction --> B_AskElement
    
    B_Msg --> F_IStep
    B_Step --> F_IStep
    F_IStep --> F_StepComp
    F_IStep --> F_MessageContent
```
Sources: [backend/chainlit/message.py:31-202](), [libs/react-client/src/types/step.ts:15-40](), [frontend/src/components/chat/Messages/Message/Step.tsx:19-23](), [frontend/src/components/chat/Messages/Message/Content/index.tsx:33-38]()

---

# Page: Element System

# Element System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/element.py](backend/chainlit/element.py)
- [backend/chainlit/sidebar.py](backend/chainlit/sidebar.py)
- [backend/tests/test_element.py](backend/tests/test_element.py)
- [cypress/e2e/custom_element_command/main.py](cypress/e2e/custom_element_command/main.py)
- [cypress/e2e/custom_element_command/public/elements/Commander.jsx](cypress/e2e/custom_element_command/public/elements/Commander.jsx)
- [cypress/e2e/custom_element_command/spec.cy.ts](cypress/e2e/custom_element_command/spec.cy.ts)
- [cypress/e2e/sidebar/main.py](cypress/e2e/sidebar/main.py)
- [frontend/src/components/Elements/CustomElement/Renderer.tsx](frontend/src/components/Elements/CustomElement/Renderer.tsx)
- [frontend/src/components/Elements/CustomElement/index.tsx](frontend/src/components/Elements/CustomElement/index.tsx)
- [frontend/src/components/Elements/File.tsx](frontend/src/components/Elements/File.tsx)
- [frontend/src/components/Elements/Image.tsx](frontend/src/components/Elements/Image.tsx)
- [frontend/src/components/chat/MessageComposer/Attachment.tsx](frontend/src/components/chat/MessageComposer/Attachment.tsx)
- [frontend/src/components/chat/Messages/Message/Content/InlinedElements/index.tsx](frontend/src/components/chat/Messages/Message/Content/InlinedElements/index.tsx)
- [libs/copilot/src/components/ElementSideView.tsx](libs/copilot/src/components/ElementSideView.tsx)

</details>



The Element System handles multimedia content creation, storage, and retrieval within Chainlit applications. It provides a unified interface for managing various file types (images, videos, documents, Plotly charts, custom React components, etc.) and integrates with storage layers for persistence and real-time rendering.

## Architecture Overview

The Element System manages file and media content through a layered architecture connecting Python element dataclasses, backend session context, emitter routines, and frontend React components.

### Element System Architecture (Code Entity Mapping)

```mermaid
graph TB
    subgraph "Python Element Classes"
        Element["Element"]
        Image["Image"]
        Text["Text"]
        Pdf["Pdf"]
        Audio["Audio"]
        Video["Video"]
        File["File"]
        Plotly["Plotly"]
        Dataframe["Dataframe"]
        CustomElement["CustomElement"]
    end

    subgraph "Backend Control & Session"
        WebSocketSession["context.session"]
        ElementSidebar["ElementSidebar"]
        ChainlitEmitter["ChainlitEmitter"]
    end

    subgraph "Data & Storage Layer"
        ChainlitDataLayer["ChainlitDataLayer"]
        BaseStorageClient["BaseStorageClient"]
    end

    Element --> Image
    Element --> Text
    Element --> Pdf
    Element --> Audio
    Element --> Video
    Element --> File
    Element --> Plotly
    Element --> Dataframe
    Element --> CustomElement

    Element --> WebSocketSession
    Element --> ChainlitDataLayer
    ChainlitDataLayer --> BaseStorageClient

    Element --> ChainlitEmitter
    ElementSidebar --> ChainlitEmitter
```
Sources: [backend/chainlit/element.py:69-190](), [backend/chainlit/sidebar.py:8-55]()

## Element Types and Properties

Elements are defined using Pydantic-enhanced dataclasses [backend/chainlit/element.py:69-99](). Each element type inherits from the base `Element` class and provides specialized attributes for different content types.

| Element Type | Class | Primary Use Case | Key Properties |
|--------------|-------|------------------|----------------|
| `image` | `Image` | Image files | `size: ElementSize` |
| `text` | `Text` | Text content | `language: Optional[str]` |
| `pdf` | `Pdf` | PDF documents | `page: Optional[int]`, `mime: "application/pdf"` |
| `audio` | `Audio` | Audio files | `auto_play: bool` |
| `video` | `Video` | Video files | `player_config: Optional[dict]` |
| `file` | `File` | Generic files | Base file handling |
| `plotly` | `Plotly` | Plotly charts | `figure: Any`, `size: ElementSize` |
| `dataframe` | `Dataframe` | Pandas DataFrames | `data: Any` |
| `custom` | `CustomElement` | Custom UI elements | `props: Dict` |

### Scoped vs Global Elements

Elements in Chainlit are typically scoped to a specific thread or message, but can also be managed globally via the `ElementSidebar` [backend/chainlit/sidebar.py:8-55]().

1. **Scoped Elements**: Associated with a `thread_id` and often a `for_id` (pointing to a `Message` or `Step`). These are persisted in the context of a specific conversation [backend/chainlit/element.py:71-94]().
2. **Global/Sidebar Elements**: These can be sent to the UI independently of a specific message to appear in the side panel [backend/chainlit/sidebar.py:28-55]().

### Element Base Properties

All elements inherit core properties from the `Element` base class [backend/chainlit/element.py:69-99]():

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `id` | `str` | `uuid.uuid4()` | Unique element identifier |
| `name` | `str` | `""` | Display name for the element |
| `thread_id` | `str` | `context.session.thread_id` | Associated thread ID |
| `url` | `Optional[str]` | `None` | External URL (hosted elsewhere) |
| `path` | `Optional[str]` | `None` | Local file path |
| `content` | `Optional[Union[bytes, str]]` | `None` | Direct content data |
| `display` | `ElementDisplay` | `"inline"`, `"side"`, `"page"` | Display mode |
| `for_id` | `Optional[str]` | `None` | Associated message/step ID |

Sources: [backend/chainlit/element.py:33-99](), [backend/chainlit/sidebar.py:8-55]()

## Element Sidebar (Server-Side Control)

The `ElementSidebar` class allows the backend to control the visibility and content of the element sidebar in the frontend UI [backend/chainlit/sidebar.py:8-55](). This is useful for displaying documents, reference texts, or charts that persist across multiple messages.

The frontend tracks elements with `display: 'side'` and updates the `sideViewState` Recoil atom [libs/copilot/src/components/ElementSideView.tsx:10-13]().

### Sidebar Control Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant Dev as "DeveloperCode"
    participant Sidebar as "ElementSidebar"
    participant Emitter as "ChainlitEmitter"
    participant UI as "ElementSideView"

    Dev->>Sidebar: "set_elements(elements, key)"
    loop For each element
        Sidebar->>Sidebar: "element.send(for_id, persist=False)"
    end
    Sidebar->>Emitter: "emit('set_sidebar_elements', ...)"
    Emitter->>UI: "WebSocket: set_sidebar_elements"
    
    Dev->>Sidebar: "set_title(title)"
    Sidebar->>Emitter: "emit('set_sidebar_title', title)"
    Emitter->>UI: "WebSocket: set_sidebar_title"
```
Sources: [backend/chainlit/sidebar.py:8-55](), [libs/copilot/src/components/ElementSideView.tsx:1-34]()

- `set_elements(elements, key)`: Sends elements to the UI. Passing an empty list `[]` closes the sidebar [backend/chainlit/sidebar.py:28-55]().
- `set_title(title)`: Sets the title and automatically opens the sidebar [backend/chainlit/sidebar.py:13-25]().

Sources: [backend/chainlit/sidebar.py:8-55](), [libs/copilot/src/components/ElementSideView.tsx:1-34](), [cypress/e2e/sidebar/main.py:21-22]()

## Element Persistence and Rendering

Elements are persisted in the database with metadata while actual file content is stored via configured data layers and storage clients.

### Element Creation and Sending Workflow

```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant Element as "Element"
    participant Session as "WebsocketSession"
    participant DataLayer as "ChainlitDataLayer"
    participant Emitter as "ChainlitEmitter"

    App->>Element: "Element(content/path/url)"
    App->>Element: "await element.send(for_id)"
    Element->>Session: "persist_file(...) if local"
    Element->>DataLayer: "create_element(self)"
    Element->>Emitter: "send_element(self)"
```
Sources: [backend/chainlit/element.py:69-128](), [backend/tests/test_element.py:85-94]()

### Specialized Element Handling

- **Plotly**: Accepts a Plotly figure and serializes it to JSON, supporting `small`, `medium`, and `large` display sizes [backend/chainlit/element.py:179-180]().
- **CustomElement**: Allows developers to pass a `props` dictionary to a custom React component fetched from `/public/elements/{name}.jsx` and executed via `react-runner` [backend/chainlit/element.py:182-183](), [frontend/src/components/Elements/CustomElement/index.tsx:39-44]().

### Custom Element Data Flow

The `CustomElement` component in the frontend provides a scope to the React runner that includes several key functions for interactivity [frontend/src/components/Elements/CustomElement/index.tsx:114-130]():
- `updateElement`: Updates the element's props via API [frontend/src/components/Elements/CustomElement/index.tsx:46-53]().
- `deleteElement`: Deletes the element [frontend/src/components/Elements/CustomElement/index.tsx:54-58]().
- `callAction`: Triggers a server-side action [frontend/src/components/Elements/CustomElement/index.tsx:60-66]().
- `sendUserMessage`: Sends a message as the user [frontend/src/components/Elements/CustomElement/index.tsx:68-82]().
- `submitElement`/`cancelElement`: Interacts with `AskElementMessage` flows [frontend/src/components/Elements/CustomElement/index.tsx:84-103]().

Sources: [backend/chainlit/element.py:179-190](), [frontend/src/components/Elements/CustomElement/index.tsx:39-130]()

---

# Page: Frontend System

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/chat/MessageComposer/Attachments.tsx](frontend/src/components/chat/MessageComposer/Attachments.tsx)
- [frontend/src/components/chat/ScrollContainer.tsx](frontend/src/components/chat/ScrollContainer.tsx)
- [frontend/src/components/chat/index.tsx](frontend/src/components/chat/index.tsx)
- [frontend/src/state/chat.ts](frontend/src/state/chat.ts)
- [libs/copilot/src/chat/body.tsx](libs/copilot/src/chat/body.tsx)

</details>



## Purpose and Scope

This page documents the architecture and components of Chainlit's frontend system, which provides the user interface for conversational AI applications. The frontend is built as a React/TypeScript monorepo consisting of three main packages: the core chat application (`@chainlit/app`), a reusable WebSocket client library (`@chainlit/react-client`), and an embeddable widget (`@chainlit/copilot`) [frontend/package.json:14](), [libs/copilot/package.json:16-17](), [package.json:46]().

For detailed information on specific subsystems, see:
- WebSocket client implementation and hooks: [React Client Library](#5.1)
- User input handling and file attachments: [Message Composition](#5.2)
- Slash commands and command palette: [Command System](#5.3)
- State management with Recoil: [State Management](#5.4)
- Message rendering and streaming: [Message Display](#5.5)
- Embeddable chat widget: [Copilot Widget](#5.6)
- Bidirectional audio streaming: [Audio System](#5.7)
- Model and approach selection: [Modes System](#5.8)
- Chat settings and input widgets: [Chat Settings and Input Widgets](#5.9)
- Navigation, threads UI, and starters: [Navigation, Threads UI and Starters](#5.10)

Sources: [frontend/package.json:14](), [libs/copilot/package.json:16-17](), [package.json:46]()

## Monorepo Structure

The frontend is organized as a pnpm workspace with three packages that share dependencies and enable code reuse.

```mermaid
graph TB
    subgraph "pnpm-Workspace"
        ReactClient["@chainlit/react-client<br/>libs/react-client/"]
        App["@chainlit/app<br/>frontend/"]
        Copilot["@chainlit/copilot<br/>libs/copilot/"]
    end
    
    subgraph "Python-Backend"
        FastAPI["FastAPI-Server<br/>FastAPI()"]
    end
    
    ReactClient -->|"workspace-dependency"| App
    ReactClient -->|"workspace-dependency"| Copilot
    App -->|"Vite-build-dist/"| FastAPI
    Copilot -->|"Vite-build-dist/"| FastAPI
```

Sources: [frontend/package.json:14](), [libs/copilot/package.json:16-17](), [package.json:46]()

### Package Roles

| Package | Purpose | Published | Main Exports |
|---------|---------|-----------|--------------|
| `@chainlit/react-client` | WebSocket client, state management hooks, API utilities | Yes (npm) | `useChatSession`, `useChatInteract`, `useChatData` |
| `@chainlit/app` | Full-featured chat UI with all components | No (private) | React application entry point |
| `@chainlit/copilot` | Lightweight embeddable widget using Shadow DOM | No (private) | Widget bundle for embedding |

Sources: [libs/react-client/package.json:1-4](), [frontend/package.json:2-3](), [libs/copilot/package.json:2-3]()

## Technology Stack

### Core Dependencies

The frontend uses modern React tooling and libraries:

```mermaid
graph LR
    subgraph "Build-Development"
        Vite["Vite<br/>vite.config.ts"]
        TypeScript["TypeScript<br/>tsconfig.json"]
        pnpm["pnpm<br/>pnpm-workspace.yaml"]
    end
    
    subgraph "UI-Framework"
        React["React<br/>react"]
        RadixUI["Radix-UI<br/>@radix-ui/react-*"]
        Tailwind["Tailwind-CSS<br/>tailwindcss"]
    end
    
    subgraph "State-Data"
        Recoil["Recoil<br/>recoil"]
        SWR["SWR<br/>swr"]
        SocketIO["socket.io-client<br/>socket.io-client"]
    end
```

Sources: [frontend/package.json:47,64,100](), [libs/react-client/package.json:56](), [package.json:46]()

### Key Library Choices

- **Recoil**: Chosen for fine-grained reactivity and atom-based state management [frontend/package.json:64]().
- **Socket.IO Client**: Provides reliable WebSocket communication with automatic reconnection [libs/react-client/package.json:56]().
- **SWR**: Implements stale-while-revalidate pattern for HTTP API calls like project translations [frontend/src/AppWrapper.tsx:25]().
- **Radix UI**: Unstyled, accessible component primitives for dialogs and popovers [frontend/package.json:16-35]().

Sources: [frontend/package.json:16-35](), [frontend/package.json:64](), [frontend/src/AppWrapper.tsx:25](), [libs/react-client/package.json:56]()

## Application Architecture

### Entry Point and Initialization

The `Chat` component (`[frontend/src/components/chat/index.tsx]()` and `[libs/copilot/src/chat/body.tsx]()`) handles initial connection, file upload specifications, and container rendering. It integrates hooks like `useChatData`, `useChatInteract`, and `useConfig` to manage session state and file attachments via `attachmentsState` [frontend/src/components/chat/index.tsx:32-66](), [libs/copilot/src/chat/body.tsx:26-43](), [frontend/src/state/chat.ts:18-21]().

```mermaid
graph TD
    subgraph "Chat Initialization & File Handling [frontend/src/components/chat/index.tsx]"
        Chat["Chat() component"] --> UseConfig["useConfig()"]
        Chat --> UseChatData["useChatData()"]
        Chat --> UseChatInteract["useChatInteract()"]
        Chat --> UseUpload["useUpload()"]
        UseUpload --> OnFileUpload["onFileUpload()<br/>Creates IAttachment[]"]
        OnFileUpload --> SetAttachments["setAttachments()<br/>recoil: attachmentsState"]
    end
```

Sources: [frontend/src/components/chat/index.tsx:32-158](), [frontend/src/state/chat.ts:18-21](), [libs/copilot/src/chat/body.tsx:26-125]()

### State Management & Components Overview

Chainlit uses Recoil atoms such as `attachmentsState` and `persistentCommandState` to manage UI and interaction state across components (`[frontend/src/state/chat.ts:18-26]()`). The layout relies heavily on container components like `ScrollContainer` (`[frontend/src/components/chat/ScrollContainer.tsx:23-29]()`) which manages automatic scrolling, spacer sizing for messages, and user scroll position tracking.

For specific subsystem details, consult the following child pages:
- **React Client Library**: See [React Client Library](#5.1).
- **Message Composition**: See [Message Composition](#5.2).
- **Command System**: See [Command System](#5.3).
- **State Management**: See [State Management](#5.4).
- **Message Display**: See [Message Display](#5.5).
- **Copilot Widget**: See [Copilot Widget](#5.6).
- **Audio System**: See [Audio System](#5.7).
- **Modes System**: See [Modes System](#5.8).
- **Chat Settings and Input Widgets**: See [Chat Settings and Input Widgets](#5.9).
- **Navigation, Threads UI and Starters**: See [Navigation, Threads UI and Starters](#5.10).

Sources: [frontend/src/components/chat/ScrollContainer.tsx:23-29](), [frontend/src/state/chat.ts:18-26]()

---

# Page: React Client Library

# React Client Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/emitter.py](backend/chainlit/emitter.py)
- [backend/chainlit/mode.py](backend/chainlit/mode.py)
- [backend/tests/test_modes.py](backend/tests/test_modes.py)
- [cypress/e2e/modes/main.py](cypress/e2e/modes/main.py)
- [cypress/e2e/modes/spec.cy.ts](cypress/e2e/modes/spec.cy.ts)
- [frontend/src/components/chat/MessageComposer/ModePicker.tsx](frontend/src/components/chat/MessageComposer/ModePicker.tsx)
- [libs/react-client/src/state.ts](libs/react-client/src/state.ts)
- [libs/react-client/src/types/mode.ts](libs/react-client/src/types/mode.ts)
- [libs/react-client/src/useChatInteract.ts](libs/react-client/src/useChatInteract.ts)
- [libs/react-client/src/useChatSession.ts](libs/react-client/src/useChatSession.ts)
- [libs/react-client/src/useConfig.ts](libs/react-client/src/useConfig.ts)

</details>



## Purpose and Scope

The `@chainlit/react-client` package is a standalone React library that provides hooks and state management for connecting any React application to a Chainlit backend server. It abstracts WebSocket communication, message handling, and session management through a clean hooks-based API, featuring core hooks such as `useChatSession`, `useChatInteract`, `useChatData`, and `useChatMessages`. This library enables developers to build custom chat interfaces or embed Chainlit functionality into existing React applications without using the full `@chainlit/app` frontend.

For information about the full frontend application that uses this library, see [Frontend Architecture](2.2). For details on the embeddable copilot widget that also leverages this library, see [Copilot Widget](5.6).

Sources: [libs/react-client/src/useChatSession.ts:61-62](), [libs/react-client/src/useChatInteract.ts:29-30]()

## Architecture Overview

The library follows a layered architecture, bridging the "Natural Language Space" of the chat interface to the "Code Entity Space" of React hooks and Recoil state.

### System Mapping: Interface to Code Entities

```mermaid
graph TB
    subgraph "ConsumerApplications"
        CustomApp["CustomReactApp"]
        ChainlitApp["ChainlitApp"]
        CopilotWidget["CopilotWidget"]
    end
    
    subgraph "ReactClientLibrary"
        ChainlitAPI["ChainlitAPI"]
        ChainlitContext["ChainlitContext"]
        
        subgraph "ReactHooks"
            useChatSession["useChatSession"]
            useChatInteract["useChatInteract"]
            useChatData["useChatData"]
            useChatMessages["useChatMessages"]
        end
        
        subgraph "StateManagement"
            sessionState["sessionState"]
            messagesState["messagesState"]
            elementState["elementState"]
            loadingState["loadingState"]
            askUserState["askUserState"]
            modesState["modesState"]
        end
        
        SocketIO["socket.io-client"]
    end
    
    subgraph "BackendServer"
        FastAPI["FastAPIServer"]
        SocketIOServer["SocketIOServer"]
    end
    
    CustomApp --> ChainlitContext
    ChainlitApp --> ChainlitContext
    CopilotWidget --> ChainlitContext
    
    ChainlitContext --> ChainlitAPI
    ChainlitContext --> useChatSession
    ChainlitContext --> useChatInteract
    ChainlitContext --> useChatData
    ChainlitContext --> useChatMessages
    
    useChatSession --> sessionState
    useChatSession --> SocketIO
    
    useChatInteract --> sessionState
    useChatInteract --> messagesState
    
    useChatData --> messagesState
    useChatData --> elementState
    
    SocketIO <-->|"WebSocket events"| SocketIOServer
    ChainlitAPI <-->|"HTTP requests"| FastAPI
```

Sources: [libs/react-client/src/useChatSession.ts:61-90](), [libs/react-client/src/state.ts:57-82](), [libs/react-client/src/useConfig.ts:8-41]()

## Core Hooks API

### useChatSession

This hook manages the lifecycle of the WebSocket connection and synchronizes server events with the local Recoil state [libs/react-client/src/useChatSession.ts:61-100](). It handles everything from the initial connection and sticky session cookies to complex events like Model Context Protocol (MCP) tool synchronization and audio connection signaling [libs/react-client/src/useChatSession.ts:101-193]().

#### Connection Lifecycle

```mermaid
sequenceDiagram
    participant App as ReactComponent
    participant Hook as useChatSession
    participant State as sessionState
    participant Socket as socket.io-client
    participant Server as SocketIOServer

    App->>Hook: "_connect({userEnv})"
    Hook->>Hook: "client.stickyCookie(sessionId)"
    Hook->>Socket: "io(uri, {auth})"
    Socket->>Server: "connect event"
    Server-->>Socket: "Connection Ack"
    Socket->>Hook: "connect listener"
    Hook->>State: "setSession({socket})"
    Hook->>Socket: "emit('connection_successful')"
    Hook->>Socket: "emit('fetch_favorites')"
    
    Note over Socket,Server: "Event listeners registered"
    
    Server->>Socket: "task_start"
    Socket->>Hook: "setLoading(true)"
    Server->>Socket: "new_message"
    Socket->>Hook: "setMessages(addMessage)"
    Server->>Socket: "stream_token"
    Socket->>Hook: "updateMessageContentById"
    Server->>Socket: "set_modes"
    Socket->>Hook: "setModes(modes)"
```

**Key Event Handlers:**

| Event | Handler Action | State Target |
|-------|----------------|--------------|
| `connect` | Emits `connection_successful` [libs/react-client/src/useChatSession.ts:142-143]() | `sessionState` (error: false) [libs/react-client/src/useChatSession.ts:144]() |
| `task_start` | Indicates backend processing [libs/react-client/src/useChatSession.ts:199-201]() | `loadingState` (true) [libs/react-client/src/useChatSession.ts:200]() |
| `task_end` | Indicates processing finished [libs/react-client/src/useChatSession.ts:203-205]() | `loadingState` (false) [libs/react-client/src/useChatSession.ts:204]() |
| `audio_connection` | Signals audio availability [libs/react-client/src/useChatSession.ts:212-213]() | `audioConnectionState` [libs/react-client/src/useChatSession.ts:67]() |

Sources: [libs/react-client/src/useChatSession.ts:61-213]()

### useChatInteract

Provides methods for the UI to send data back to the server or manipulate the local session [libs/react-client/src/useChatInteract.ts:29-222]().

| Method | Implementation | Backend Target |
|--------|----------------|----------------|
| `sendMessage` | `emit('client_message', {message, fileReferences})` [libs/react-client/src/useChatInteract.ts:81]() | `ChainlitEmitter.process_message` [backend/chainlit/emitter.py:100]() |
| `editMessage` | `emit('edit_message', {message})` [libs/react-client/src/useChatInteract.ts:88]() | `@cl.on_message` (edited) |
| `replyMessage` | `askUser.callback(message)` [libs/react-client/src/useChatInteract.ts:166]() | `ChainlitEmitter.send_ask_user` [backend/chainlit/emitter.py:104]() |
| `stopTask` | `emit('stop')` [libs/react-client/src/useChatInteract.ts:196]() | Interrupts current `asyncio` task |
| `uploadFile` | `client.uploadFile(...)` [libs/react-client/src/useChatInteract.ts:201]() | Upload endpoint |
| `toggleMessageFavorite`| `emit('message_favorite', {message})` [libs/react-client/src/useChatInteract.ts:124]() | Persists favorite status |
| `updateChatSettings` | `emit('chat_settings_change', values)` [libs/react-client/src/useChatInteract.ts:174]() | `@cl.on_settings_edit` |

Sources: [libs/react-client/src/useChatInteract.ts:68-221]()

### useChatData

This hook provides read-only access to various pieces of chat-related state managed by Recoil. It allows components to reactively consume data without directly interacting with the WebSocket or state mutations [libs/react-client/src/useChatSession.ts:63-90](), [libs/react-client/src/state.ts:40-240]().

Sources: [libs/react-client/src/useChatSession.ts:63-90](), [libs/react-client/src/state.ts:40-240]()

### useChatMessages

This hook provides utility functions for manipulating the `messagesState` Recoil atom, which stores the chat history. It abstracts common operations like adding, updating, or deleting messages [libs/react-client/src/useChatSession.ts:50-54]().

Sources: [libs/react-client/src/useChatSession.ts:50-54]()

## Data Flow: Message Persistence and Streaming

The library handles the transition from transient WebSocket tokens to persisted message objects.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserMsg["UserMessage"]
        TokenStream["TokenStream"]
    end

    subgraph "ReactClientLibrary"
        IStep["IStepInterface"]
        MsgState["messagesStateAtom"]
        StreamHandler["updateMessageContentByIdFn"]
    end

    subgraph "BackendEntitySpace"
        MessageClass["MessageClass"]
        Emitter["ChainlitEmitter"]
    end

    UserMsg --> IStep
    IStep --> MsgState
    MsgState --"emit('client_message')"--> MessageClass
    MessageClass --"send_token()"--> Emitter
    Emitter --"emit('stream_token')"--> StreamHandler
    StreamHandler --> MsgState
    TokenStream --> StreamHandler
```

Sources: [libs/react-client/src/useChatInteract.ts:68-84](), [backend/chainlit/emitter.py:134-136](), [libs/react-client/src/useChatSession.ts:50-54]()

## Modes System

The Modes system allows developers to define multiple picker categories (e.g., Model selection, Reasoning Effort) that users can select from in the chat composer [backend/chainlit/mode.py:1-6]().

### Mode Data Model
The system is built on two primary dataclasses defined in the backend and mirrored in the React client:
- **ModeOption**: A single selectable item (e.g., "GPT-4") [backend/chainlit/mode.py:14-31]().
- **Mode**: A category containing multiple options (e.g., "Model") [backend/chainlit/mode.py:34-49]().

### Frontend Interaction
The `ModePicker` component uses these types to render dropdowns [frontend/src/components/chat/MessageComposer/ModePicker.tsx:32-52](). When a user selects an option, it is persisted in the local UI state and sent to the backend with subsequent messages via the `modes` field in the message payload [cypress/e2e/modes/main.py:65-70]().

Sources: [libs/react-client/src/types/mode.ts:4-20](), [backend/chainlit/mode.py:14-49](), [frontend/src/components/chat/MessageComposer/ModePicker.tsx:32-52]()

## Session Management Detail

### WebSocket Session Auth
When connecting, the client provides an authentication object via the Socket.IO `auth` property. This includes the `sessionId`, environment variables, and optionally a `threadId` for resumption [libs/react-client/src/useChatSession.ts:126-132]().

Sources: [libs/react-client/src/useChatSession.ts:126-132](), [backend/chainlit/emitter.py:169-172]()

### Thread Resumption
If a `threadId` is provided, the backend attempts to restore the conversation history. If successful, it emits a `resume_thread` event. The client hook listens for this and populates the local state with the historical messages and elements [libs/react-client/src/useChatSession.ts:95-99]().

Sources: [backend/chainlit/emitter.py:195-197](), [libs/react-client/src/state.ts:30-33]()

## Audio System Integration

The library supports bidirectional audio streaming using `WavRecorder` (for capturing user input) and `WavStreamPlayer` (for playing AI responses) [libs/react-client/src/state.ts:99-109]().

1. **Outbound**: `useChatInteract.sendAudioChunk` emits `audio_chunk` events containing `Int16Array` data [libs/react-client/src/useChatInteract.ts:140-155]().
2. **Inbound**: `useChatSession` listens for `audio_chunk` from the server and feeds the PCM16 data into the `wavStreamPlayer` [libs/react-client/src/useChatSession.ts:212-215]().

Sources: [libs/react-client/src/state.ts:99-114](), [libs/react-client/src/useChatInteract.ts:140-155](), [libs/react-client/src/useChatSession.ts:212-215]()

---

# Page: Message Composition

# Message Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/chat_prefill/main.py](cypress/e2e/chat_prefill/main.py)
- [cypress/e2e/chat_prefill/spec.cy.ts](cypress/e2e/chat_prefill/spec.cy.ts)
- [cypress/e2e/command/main.py](cypress/e2e/command/main.py)
- [cypress/e2e/command/spec.cy.ts](cypress/e2e/command/spec.cy.ts)
- [frontend/src/components/AutoResizeTextarea.tsx](frontend/src/components/AutoResizeTextarea.tsx)
- [frontend/src/components/CodeSnippet.tsx](frontend/src/components/CodeSnippet.tsx)
- [frontend/src/components/chat/MessageComposer/CommandButtons.tsx](frontend/src/components/chat/MessageComposer/CommandButtons.tsx)
- [frontend/src/components/chat/MessageComposer/Input.tsx](frontend/src/components/chat/MessageComposer/Input.tsx)
- [frontend/src/components/chat/MessageComposer/index.tsx](frontend/src/components/chat/MessageComposer/index.tsx)
- [frontend/src/components/ui/command.tsx](frontend/src/components/ui/command.tsx)
- [frontend/src/components/ui/tooltip.tsx](frontend/src/components/ui/tooltip.tsx)
- [libs/react-client/src/types/command.ts](libs/react-client/src/types/command.ts)

</details>



## Purpose and Scope

This document describes the message composition interface in Chainlit's frontend, which handles user text input, command selection, file attachments, and message submission. The `MessageComposer` component ([frontend/src/components/chat/MessageComposer/index.tsx:61]()) serves as the primary entry point for all user message input.

## Component Architecture

The message composition system consists of a hierarchy of React components that work together to provide a rich input experience with command support, attachments, and real-time validation.

Title: Message Composition Component Hierarchy
```mermaid
graph TB
    MC["MessageComposer<br/>(index.tsx)"]
    Input["Input<br/>(Input.tsx)"]
    ART["AutoResizeTextarea<br/>(AutoResizeTextarea.tsx)"]
    Attachments["Attachments<br/>(Attachments.tsx)"]
    CPB["CommandPopoverButton<br/>(CommandPopoverButton.tsx)"]
    CB["CommandButtons<br/>(CommandButtons.tsx)"]
    Submit["SubmitButton<br/>(SubmitButton.tsx)"]
    Upload["UploadButton<br/>(UploadButton.tsx)"]
    Voice["VoiceButton<br/>(VoiceButton.tsx)"]
    MCP["McpButton<br/>(Mcp.tsx)"]
    MP["ModePicker<br/>(ModePicker.tsx)"]
    
    MC --> Input
    MC --> Attachments
    MC --> CPB
    MC --> CB
    MC --> Submit
    MC --> Upload
    MC --> Voice
    MC --> MCP
    MC --> MP
    Input --> ART
    
    subgraph "State Management (Recoil)"
        attachmentsState["attachmentsState<br/>(chat.ts)"]
        persistentCommandState["persistentCommandState<br/>(chat.ts)"]
        commandsState["commandsState<br/>(react-client)"]
        modesState["modesState<br/>(react-client)"]
    end
    
    MC -.-> attachmentsState
    MC -.-> persistentCommandState
    MC -.-> modesState
    Input -.-> commandsState
    CPB -.-> commandsState
    CB -.-> commandsState
```

Sources: [frontend/src/components/chat/MessageComposer/index.tsx:37-52](), [frontend/src/components/chat/MessageComposer/Input.tsx:11-20](), [frontend/src/state/chat.ts:18-26]()

## MessageComposer Component

The `MessageComposer` component coordinates all message composition features. It manages the submission flow, integrates with various input methods, and maintains the overall composition state.

### Key Responsibilities

| Responsibility | Implementation | Code Reference |
|---------------|----------------|----------------|
| Text input management | Controlled input via `value` state | [frontend/src/components/chat/MessageComposer/index.tsx:68]() |
| Command selection | `persistentCommandState` Recoil atom | [frontend/src/components/chat/MessageComposer/index.tsx:69-71]() |
| Attachment handling | `attachmentsState` Recoil atom | [frontend/src/components/chat/MessageComposer/index.tsx:82]() |
| Mode selection | `modesState` Recoil atom and `handleModeSelect` | [frontend/src/components/chat/MessageComposer/index.tsx:99-117]() |
| Message submission | `onSubmit` and `onReply` callbacks | [frontend/src/components/chat/MessageComposer/index.tsx:161-218]() |
| Disable state | Based on attachments and chat data | [frontend/src/components/chat/MessageComposer/index.tsx:87-89]() |

### Props Interface

```typescript
interface Props {
  fileSpec: FileSpec;                           // Allowed file types/sizes
  onFileUpload: (payload: File[]) => void;      // File upload handler
  onFileUploadError: (error: string) => void;   // Error handler
  autoScrollRef: MutableRefObject<boolean>;     // Controls auto-scroll behavior
}
```

Sources: [frontend/src/components/chat/MessageComposer/index.tsx:54-59]()

## Text Input System

The text input system uses a two-layer architecture: `AutoResizeTextarea` provides the base auto-resizing functionality, while `Input` adds command detection and keyboard navigation.

### AutoResizeTextarea Component

`AutoResizeTextarea` is a wrapper around the native textarea that automatically adjusts height based on content, with configurable max height constraints.

Title: AutoResizeTextarea Data Flow
```mermaid
graph LR
    User["User Types"]
    ART["AutoResizeTextarea"]
    Native["HTMLTextAreaElement"]
    Height["Height Calculation<br/>scrollHeight vs maxHeight"]
    
    User -->|onChange| ART
    ART --> Native
    ART --> Height
    Height -->|style.height| Native
    
    subgraph "Composition Handling"
        CompStart["onCompositionStart<br/>isComposing = true"]
        CompEnd["onCompositionEnd<br/>isComposing = false"]
    end
    
    ART --> CompStart
    ART --> CompEnd
```

Sources: [frontend/src/components/AutoResizeTextarea.tsx:19-104]()

#### Height Management

The component automatically adjusts its height on value changes using an effect:

```typescript
// From AutoResizeTextarea.tsx:44-50
useEffect(() => {
  const textarea = textareaRef.current;
  if (!textarea || !maxHeight) return;
  textarea.style.height = '40px';
  const newHeight = Math.min(textarea.scrollHeight, maxHeight);
  textarea.style.height = `${newHeight}px`;
}, [props.value, maxHeight]);
```

Sources: [frontend/src/components/AutoResizeTextarea.tsx:44-50]()

### Input Component with Command Detection

The `Input` component wraps `AutoResizeTextarea` and adds slash command detection, displaying a filterable command menu when the user types `/`.

#### Command Detection Logic

The component analyzes input to determine when to show the command menu:

```typescript
// From Input.tsx:114-128
const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
  const newValue = e.target.value;
  setValue(newValue);
  onChange(newValue);

  // Command detection for dropdown
  const words = newValue.split(' ');
  if (words.length === 1 && words[0].startsWith('/')) {
    setShowCommands(true);
    setCommandInput(words[0]);
  } else {
    setShowCommands(false);
    setCommandInput('');
  }
};
```

Sources: [frontend/src/components/chat/MessageComposer/Input.tsx:114-128]()

## Command Integration

The message composer integrates commands through three UI mechanisms: inline slash menu, popover button, and command pills.

### Command Selection Mechanisms

| Mechanism | Trigger | Commands Shown | Component |
|-----------|---------|----------------|-----------|
| Inline Menu | Type `/` in input | Filtered commands | `Input` inline dropdown |
| Popover Menu | Click Tools button | Non-button commands | `CommandPopoverButton` |
| Command Pills | Always visible | Button commands + selected | `CommandButtons` |

Title: Command Entity Mapping
```mermaid
graph LR
    UI["UI Command Element"] -- "maps to" --> ICommand["ICommand (types/command.ts)"]
    ICommand -- "stored in" --> CS["commandsState (Recoil)"]
    ICommand -- "selected in" --> PCS["persistentCommandState (Recoil)"]
    
    subgraph "ICommand Fields"
        id["id: string"]
        icon["icon: string"]
        button["button?: boolean"]
        persistent["persistent?: boolean"]
    end
    
    ICommand --> id
    ICommand --> icon
    ICommand --> button
    ICommand --> persistent
```

Sources: [libs/react-client/src/types/command.ts:1-8](), [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:123-132]()

### Mode Selection

Chainlit supports selectable "modes" (e.g., model selection, reasoning intensity). These are tracked in `modesState` and managed via the `ModePicker` component.

*   **State**: Tracked in `modesState` atom ([frontend/src/components/chat/MessageComposer/index.tsx:99]()).
*   **Selection**: Updated via `handleModeSelect` which toggles the `default` flag on the selected option within a mode ([frontend/src/components/chat/MessageComposer/index.tsx:101-117]()).
*   **Submission**: Selected modes are converted into a `Record<string, string>` and attached to the `IStep` object ([frontend/src/components/chat/MessageComposer/index.tsx:168-179]()).

Sources: [frontend/src/components/chat/MessageComposer/index.tsx:99-117](), [frontend/src/components/chat/MessageComposer/index.tsx:168-186]()

## Attachment Handling

Attachments are managed via `attachmentsState` and can be added via the upload button, drag-and-drop, or clipboard paste.

### Data Flow

1.  **Detection**: `useUpload` hook or `onPaste` handler detects files ([frontend/src/components/chat/MessageComposer/index.tsx:142-159]()).
2.  **Upload**: `uploadFile` from `useChatInteract` is called, returning a promise and XHR object.
3.  **State Update**: An `IAttachment` object is added to `attachmentsState`. Progress is updated via the XHR progress callback.
4.  **Server Sync**: Once the promise resolves, the `serverId` is stored in the attachment object.

Sources: [frontend/src/components/chat/MessageComposer/index.tsx:142-159]()

## Message Submission Flow

Title: Message Submission Sequence
```mermaid
sequenceDiagram
    participant User
    participant MC as MessageComposer
    participant Input
    participant CI as useChatInteract
    
    User->>Input: Press Enter
    Input->>MC: submit()
    MC->>MC: Construct IStep
    Note over MC: Include text, command, modes, and metadata
    MC->>MC: Map attachments to serverId references
    alt is askUser
        MC->>CI: replyMessage(message)
    else normal message
        MC->>CI: sendMessage(message, fileReferences)
    end
    MC->>MC: reset()
```

Sources: [frontend/src/components/chat/MessageComposer/index.tsx:161-240]()

### Message Construction
Messages are constructed as `IStep` objects with type `user_message` ([frontend/src/components/chat/MessageComposer/index.tsx:182]()). The output contains the raw text, and `fileReferences` contains an array of objects with `id` matching the `serverId` of uploaded attachments ([frontend/src/components/chat/MessageComposer/index.tsx:188-190]()).

Sources: [frontend/src/components/chat/MessageComposer/index.tsx:161-218]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/command/main.py](cypress/e2e/command/main.py)
- [cypress/e2e/command/spec.cy.ts](cypress/e2e/command/spec.cy.ts)
- [frontend/src/components/AutoResizeTextarea.tsx](frontend/src/components/AutoResizeTextarea.tsx)
- [frontend/src/components/CodeSnippet.tsx](frontend/src/components/CodeSnippet.tsx)
- [frontend/src/components/chat/MessageComposer/CommandButtons.tsx](frontend/src/components/chat/MessageComposer/CommandButtons.tsx)
- [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx](frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx)
- [frontend/src/components/ui/command.tsx](frontend/src/components/ui/command.tsx)
- [frontend/src/components/ui/tooltip.tsx](frontend/src/components/ui/tooltip.tsx)

</details>



## Purpose and Scope

The Command System enables developers to define custom commands (similar to slash commands) that users can select to modify message behavior. Commands appear in the UI as slash-triggered dropdowns, button pills, or dropdown menu items, allowing users to specify how their messages should be processed before submission.

This document covers the command definition interface, backend command management, frontend rendering, state management, and the message submission flow.

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](), [cypress/e2e/command/main.py:3-24]()

---

## Command Definition

Commands are defined via the `ICommand` interface, which specifies the metadata and behavior of each command option.

Title: "Command Interface Structure"
```mermaid
graph LR
    "ICommand"["ICommand Interface"]
    
    "ICommand" --> "id"["id: string<br/>Command identifier"]
    "ICommand" --> "icon"["icon: string<br/>Icon name"]
    "ICommand" --> "description"["description: string<br/>User-facing description"]
    "ICommand" --> "button"["button?: boolean<br/>Render as button pill"]
    "ICommand" --> "persistent"["persistent?: boolean<br/>Stay selected after send"]
    "ICommand" --> "selected"["selected?: boolean<br/>Pre-selected by backend"]
```

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](), [cypress/e2e/command/main.py:3-24]()

### Command Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | `string` | Yes | Unique identifier for the command, displayed to users. |
| `icon` | `string` | Yes | Icon name for visual representation. |
| `description` | `string` | Yes | User-facing description shown in menus and tooltips. |
| `button` | `boolean` | No | If `true`, renders as a button pill below the input field [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:124](). |
| `persistent` | `boolean` | No | If `true`, remains selected after message submission [cypress/e2e/command/main.py:15](). |
| `selected` | `boolean` | No | If `true`, the command is automatically selected on load. |

Sources: [cypress/e2e/command/main.py:3-24](), [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:124]()

---

## Backend Command Management

The backend manages commands through the `set_commands` method of the emitter, which transmits command structures to the client via WebSocket.

### Setting Commands

Commands are typically configured inside the `@cl.on_chat_start` callback or updated dynamically during chat interactions via `@cl.on_message` [cypress/e2e/command/main.py:27-38]().

Sources: [cypress/e2e/command/main.py:27-38]()

---

## Frontend Command State

Commands received from the backend are stored in Recoil state management atoms [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12]().

### State Atoms

| Atom / Hook | File Path | Purpose |
|-------------|-----------|---------|
| `commandsState` | `@chainlit/react-client` | Stores the array of available `ICommand` objects received from the backend server [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](). |

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](), [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:6]()

---

## Command Selection UI Patterns

The frontend provides three distinct interaction patterns for invoking commands:

### 1. Slash Command Dropdown
Typing `/` at the beginning of the chat input filters available commands and opens a searchable `Command` menu list [cypress/e2e/command/spec.cy.ts:11-13]().

Title: "Slash Command Flow"
```mermaid
graph TD
    "Input"["Chat Input Field"] --> "Check"{"Starts with / ?"}
    "Check" -- "Yes" --> "Filter"["Filter commands by text"]
    "Filter" --> "Render"["Render CommandListScrollable"]
    "Render" --> "Select"["User selects via Mouse/Keyboard"]
```

Sources: [cypress/e2e/command/spec.cy.ts:11-13](), [frontend/src/components/ui/command.tsx:68-83]()

### 2. Command Button Pills
Commands marked with `button: true` are rendered as interactive pills beneath the message composer via `CommandButtons` [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:118-124]().

Sources: [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:118-163]()

### 3. Tools Dropdown (Popover)
Commands without the `button` attribute are grouped inside a popover menu triggered by `CommandPopoverButton` using a `Settings2` icon [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:39-181]().

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:39-181]()

---

## Message Submission and Persistence

When a message is submitted, any active command context (such as a persistent tool or selected command) is passed along with the message payload. Persistent commands retain their active state across subsequent message submissions [cypress/e2e/command/main.py:15]().

Title: "Command Submission Entity Mapping"
```mermaid
graph TD
    "CommandPopoverButton"["CommandPopoverButton.tsx"] --> "ICommand"["ICommand Interface"]
    "CommandButtons"["CommandButtons.tsx"] --> "ICommand"
    "CypressTest"["spec.cy.ts"] --> "CommandPopoverButton"
    "CypressTest" --> "CommandButtons"
```

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](), [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:6](), [cypress/e2e/command/spec.cy.ts:1-45]()

---

## Keyboard Navigation

Accessibility and keyboard traversal (ArrowUp, ArrowDown, Enter, Escape) within command menus are managed through custom navigation hooks [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:67-77]().

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:67-77](), [frontend/src/components/AutoResizeTextarea.tsx:52-69]()

---

## Summary of Key Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `ICommand` | `frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx` | TypeScript interface defining command attributes [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](). |
| `CommandPopoverButton` | `frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx` | Popover trigger component for non-button commands [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:39-43](). |
| `CommandButtons` | `frontend/src/components/chat/MessageComposer/CommandButtons.tsx` | Component rendering interactive button command pills [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:118-124](). |
| `commandsState` | `frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx` | Recoil state atom holding available commands [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](). |
| `CommandListScrollable` | `frontend/src/components/ui/command.tsx` | UI component wrapping scrollable command lists [frontend/src/components/ui/command.tsx:68-83](). |

Sources: [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:12](), [frontend/src/components/chat/MessageComposer/CommandPopoverButton.tsx:39-43](), [frontend/src/components/chat/MessageComposer/CommandButtons.tsx:118-124](), [frontend/src/components/ui/command.tsx:68-83]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/emitter.py](backend/chainlit/emitter.py)
- [frontend/src/AppWrapper.tsx](frontend/src/AppWrapper.tsx)
- [frontend/src/state/project.ts](frontend/src/state/project.ts)
- [libs/react-client/src/state.ts](libs/react-client/src/state.ts)
- [libs/react-client/src/useChatInteract.ts](libs/react-client/src/useChatInteract.ts)
- [libs/react-client/src/useChatSession.ts](libs/react-client/src/useChatSession.ts)

</details>



This page documents the Recoil-based state management system in Chainlit's React frontend (`@chainlit/react-client` and the Chainlit UI). The state layer manages WebSocket connections, message flow, UI elements, and user interactions through atomic state that React components can subscribe to.

For backend session management, see [3.4 Session Management](). For thread persistence, see [3.8 Thread and File Management]().

## Overview

Chainlit's frontend uses [Recoil](https://recoiljs.org/) for state management, with all state atoms defined in `libs/react-client/src/state.ts`. The state layer coordinates between:
- WebSocket events from the backend via Socket.IO.
- React components that render the UI.
- User interactions via hooks like `useChatInteract`.
- Browser persistence via `localStorage` for select atoms.

The primary hook that orchestrates state updates is `useChatSession` (`libs/react-client/src/useChatSession.ts:61`), which establishes the WebSocket connection and registers event listeners that update Recoil atoms based on server events.

Sources: `libs/react-client/src/useChatSession.ts:61-61]`, `libs/react-client/src/state.ts:1-279]`, `backend/chainlit/emitter.py:163-173`

## State Architecture

**State Flow Architecture Diagram**

```mermaid
graph TB
    subgraph "React Hooks API"
        useChatSession["useChatSession<br/>(libs/react-client/src/useChatSession.ts)"]
        useChatInteract["useChatInteract<br/>(libs/react-client/src/useChatInteract.ts)"]
        useChatData["useChatData<br/>(libs/react-client/src/useChatData.ts)"]
    end
    
    subgraph "Recoil Atoms (state.ts)"
        sessionState["sessionState<br/>(ISession)"]
        messagesState["messagesState<br/>(IStep[])"]
        elementState["elementState<br/>(IMessageElement[])"]
        loadingState["loadingState<br/>(boolean)"]
        askUserState["askUserState<br/>(IAsk)"]
        commandsState["commandsState<br/>(ICommand[])"]
        mcpState["mcpState<br/>(IMcp[])"]
    end
    
    subgraph "Socket.IO Client"
        socket_io["socket.io-client"]
        socket_events["Event Listeners:<br/>connect, new_message,<br/>update_message,<br/>stream_token, etc."]
    end
    
    subgraph "Backend Events"
        ChainlitEmitter["ChainlitEmitter<br/>(backend/chainlit/emitter.py)"]
        socket_handlers["Socket Handlers<br/>(backend/chainlit/socket.py)"]
    end
    
    useChatSession --> sessionState
    useChatSession --> messagesState
    useChatSession --> loadingState
    useChatSession --> socket_io
    
    socket_io --> socket_events
    socket_events --> messagesState
    socket_events --> elementState
    socket_events --> askUserState
    socket_events --> mcpState
    
    useChatInteract --> messagesState
    useChatInteract --> sessionState
    
    socket_handlers --> ChainlitEmitter
    ChainlitEmitter --> socket_events
```

Sources: `libs/react-client/src/useChatSession.ts:61-61]`, `libs/react-client/src/state.ts:1-279]`, `backend/chainlit/emitter.py:163-173`

## Recoil State Atoms

All state atoms are defined in `libs/react-client/src/state.ts`. Each atom represents an independent piece of state that React components can subscribe to.

### Session Management Atoms

| Atom | Type | File Location | Purpose |
|------|------|---------------|---------|
| `sessionState` | `ISession \| undefined` | `libs/react-client/src/state.ts:57-61` | Contains Socket.IO client and connection error flag. |
| `sessionIdState` | `string` | `libs/react-client/src/state.ts:50-55` | UUID v4 session identifier, managed via a selector for default value generation. |
| `currentThreadIdState` | `string \| undefined` | `libs/react-client/src/state.ts:238-241` | Currently active thread ID, synced to WebSocket auth headers. |
| `threadIdToResumeState` | `string \| undefined` | `libs/react-client/src/state.ts:30-33` | Thread ID passed to resume an existing conversation. |
| `chatProfileState` | `string \| undefined` | `libs/react-client/src/state.ts:40-43` | Active chat profile identifier. |

### Message and Content Atoms

| Atom | Type | File Location | Purpose |
|------|------|---------------|---------|
| `messagesState` | `IStep[]` | `libs/react-client/src/state.ts:68-72` | All chat steps/messages in hierarchical structure. Uses `dangerouslyAllowMutability`. |
| `elementState` | `IMessageElement[]` | `libs/react-client/src/state.ts:168-171` | Display elements (images, PDFs, text files, etc.). |
| `tasklistState` | `ITasklistElement[]` | `libs/react-client/src/state.ts:173-176` | Tasklist elements for the execution tracking UI. |
| `actionState` | `IAction[]` | `libs/react-client/src/state.ts:63-66` | Available interactive buttons (actions). |
| `commandsState` | `ICommand[]` | `libs/react-client/src/state.ts:74-77` | Available slash commands for the message composer. |
| `favoriteMessagesState` | `IStep[]` | `libs/react-client/src/state.ts:275-278` | Messages marked as favorites by the user. |

### Interactive State Atoms

| Atom | Type | File Location | Purpose |
|------|------|---------------|---------|
| `askUserState` | `IAsk \| undefined` | `libs/react-client/src/state.ts:94-97` | Active user input prompt (text, file, action, or element). |
| `callFnState` | `ICallFn \| undefined` | `libs/react-client/src/state.ts:121-124` | Function call requests from the backend to the frontend. |
| `loadingState` | `boolean` | `libs/react-client/src/state.ts:89-92` | Global loading indicator for backend tasks. |
| `sideViewState` | `ISideView \| undefined` | `libs/react-client/src/state.ts:231-236` | Content displayed in the right sidebar. |

### MCP State Atoms

| Atom | Type | File Location | Purpose |
|------|------|---------------|---------|
| `mcpState` | `IMcp[]` | `libs/react-client/src/state.ts:269-273` | Model Context Protocol connections. Persisted to `localStorage`. |

Sources: `libs/react-client/src/state.ts:30-278`

## WebSocket Event Handling

The `useChatSession` hook establishes a Socket.IO connection and registers event listeners that map server events to Recoil state updates.

### Connection Setup

```mermaid
graph TB
    subgraph "Frontend Connection (useChatSession.ts)"
        connect_fn["_connect()"]
        io_client["io(uri, options)"]
        auth_obj["auth: {<br/>sessionId,<br/>threadId,<br/>userEnv,<br/>chatProfile<br/>}"]
    end
    
    subgraph "Backend Auth (emitter.py)"
        ChainlitEmitter["ChainlitEmitter"]
        emit_call["emit_call()"]
    end
    
    connect_fn --> io_client
    io_client --> auth_obj
    auth_obj --> ChainlitEmitter
```

The connection process (`libs/react-client/src/useChatSession.ts:101-140`) includes:
1. Setting a sticky cookie for session affinity (`libs/react-client/src/useChatSession.ts:117-117`).
2. Creating the Socket.IO client with the `auth` payload containing `sessionId`, `threadId`, and `chatProfile` (`libs/react-client/src/useChatSession.ts:122-133`).
3. Cleaning up old socket listeners before establishing a new one (`libs/react-client/src/useChatSession.ts:134-140`).

Sources: `libs/react-client/src/useChatSession.ts:101-140`, `backend/chainlit/emitter.py:163-193`

### Event Mapping to State

The `_connect` function registers handlers that update Recoil state:

| Event | Handler Action | Target Atom |
|-------|----------------|-------------|
| `new_message` | `addMessage(old, message)` | `messagesState` |
| `update_message` | `updateMessageById(old, id, update)` | `messagesState` |
| `stream_token` | `updateMessageContentById(old, id, token...)` | `messagesState` |
| `element` | Updates elements/tasklists | `elementState`, `tasklistState` |
| `task_start` | `setLoading(true)` | `loadingState` |
| `task_end` | `setLoading(false)` | `loadingState` |
| `chat_settings` | Sets schema and values | `chatSettingsInputsState`, `chatSettingsValueState` |
| `audio_connection` | Sets audio connection status | `audioConnectionState` |
| `set_commands` | Sets available commands | `commandsState` |
| `set_modes` | Sets available modes | `modesState` |
| `set_chat_profiles` | Sets available chat profiles | `chatProfileState` |
| `set_favorites` | Sets favorite messages | `favoriteMessagesState` |

Sources: `libs/react-client/src/useChatSession.ts:142-467`

## Message State Management

Messages are stored in `messagesState` (`libs/react-client/src/state.ts:68-72`) as an array of `IStep` objects. This atom uses `dangerouslyAllowMutability: true` to allow in-place modifications during streaming.

### Hierarchy and Nesting

Chainlit supports hierarchical messages (Steps). The `messagesState` is managed by utility functions in `libs/react-client/src/utils/message.ts`:

- **`addMessage`**: Handles parent-child relationships using `parentId`. If a parent is found, the message is added to the parent's `steps` array; otherwise, it is appended to the root (`libs/react-client/src/utils/message.ts:33-43`).
- **`updateMessageContentById`**: Appends tokens during streaming. It can replace the entire content (`isSequence: true`) or append a single token (`libs/react-client/src/utils/message.ts:181-234`).

```mermaid
graph LR
    subgraph "Message Tree"
        M1["Message 1 (Root)"]
        M1 --> S1["Step 1.1 (Child)"]
        M1 --> S2["Step 1.2 (Child)"]
        S2 --> S21["Step 1.2.1 (Grandchild)"]
    end
    
    subgraph "Code Entity (libs/react-client/src/types/index.ts)"
        IStep["IStep {<br/>id: string,<br/>parentId?: string,<br/>steps?: IStep[],<br/>content: string<br/>}"]
    end
    
    M1 -.-> IStep
    S1 -.-> IStep
```

Sources: `libs/react-client/src/utils/message.ts:33-234`, `libs/react-client/src/state.ts:68-72`

## MCP State Flow

The Model Context Protocol (MCP) state is managed across the `mcpState` atom and the `useChatSession` connection logic.

1. **Initialization**: On WebSocket connection, the client iterates through `mcpState` (`libs/react-client/src/useChatSession.ts:146-195`).
2. **Connection**: Depending on `clientType` (`sse`, `streamable-http`, or `stdio`), it calls the corresponding client methods like `connectUserMcp` or `connectMcp` (`libs/react-client/src/useChatSession.ts:150-161`).
3. **Status Update**: Upon success or failure, the `mcpState` atom is updated with the new status and available tools (`libs/react-client/src/useChatSession.ts:167-192`).
4. **Persistence**: The `mcpState` uses `localStorageEffect` to persist server configurations across browser sessions (`libs/react-client/src/state.ts:269-273`).

Sources: `libs/react-client/src/useChatSession.ts:146-195`, `libs/react-client/src/state.ts:269-273`, `libs/react-client/src/state.ts:243-267`

## State Synchronization with Backend

The frontend `currentThreadIdState` is synchronized with the WebSocket authentication headers to ensure the backend is aware of the active thread context (`libs/react-client/src/useChatSession.ts:95-99`):

```typescript
useEffect(() => {
  if (session?.socket) {
    session.socket.auth['threadId'] = currentThreadId || '';
  }
}, [currentThreadId]);
```

When a user selects a Chat Profile, it is encoded and passed during the initial connection handshake (`libs/react-client/src/useChatSession.ts:131-131`).

The `useChatInteract` hook (`libs/react-client/src/useChatInteract.ts:29-29`) provides functions to interact with the backend, such as `sendMessage` (`libs/react-client/src/useChatInteract.ts:68-84`), `editMessage` (`libs/react-client/src/useChatInteract.ts:86-91`), `toggleMessageFavorite` (`libs/react-client/src/useChatInteract.ts:93-127`), and `updateChatSettings` (`libs/react-client/src/useChatInteract.ts:172-177`). These functions emit specific Socket.IO events to the backend, which then processes the request and potentially emits events back to the frontend to update the state.

Sources: `libs/react-client/src/useChatSession.ts:95-131`, `libs/react-client/src/useChatInteract.ts:29-29`, `libs/react-client/src/useChatInteract.ts:68-127`, `libs/react-client/src/useChatInteract.ts:172-177`

---

# Page: Message Display

# Message Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/remove_elements/spec.cy.ts](cypress/e2e/remove_elements/spec.cy.ts)
- [cypress/e2e/streaming/main.py](cypress/e2e/streaming/main.py)
- [cypress/e2e/streaming/spec.cy.ts](cypress/e2e/streaming/spec.cy.ts)
- [cypress/e2e/update_step/spec.cy.ts](cypress/e2e/update_step/spec.cy.ts)
- [frontend/src/components/Elements/Text.tsx](frontend/src/components/Elements/Text.tsx)
- [frontend/src/components/Markdown.tsx](frontend/src/components/Markdown.tsx)
- [frontend/src/components/MarkdownAlert.tsx](frontend/src/components/MarkdownAlert.tsx)
- [frontend/src/components/ReadOnlyThread.tsx](frontend/src/components/ReadOnlyThread.tsx)
- [frontend/src/components/chat/Footer.tsx](frontend/src/components/chat/Footer.tsx)
- [frontend/src/components/chat/Messages/Message/Content/index.tsx](frontend/src/components/chat/Messages/Message/Content/index.tsx)
- [frontend/src/components/chat/Messages/Message/index.tsx](frontend/src/components/chat/Messages/Message/index.tsx)
- [frontend/src/components/chat/MessagesContainer/index.tsx](frontend/src/components/chat/MessagesContainer/index.tsx)
- [frontend/src/components/chat/WelcomeScreen.tsx](frontend/src/components/chat/WelcomeScreen.tsx)
- [frontend/src/components/header/ChatProfiles.tsx](frontend/src/components/header/ChatProfiles.tsx)
- [frontend/src/components/header/Readme.tsx](frontend/src/components/header/Readme.tsx)
- [frontend/src/contexts/MessageContext.tsx](frontend/src/contexts/MessageContext.tsx)
- [frontend/src/types/messageContext.ts](frontend/src/types/messageContext.ts)

</details>



This page describes how messages and steps are rendered in the Chainlit frontend. It covers the data flow from the backend, the component hierarchy for rendering, streaming token display, markdown support, syntax highlighting, and the handling of tool calls.

**Scope**: This page focuses on the React-based frontend display logic. For the backend lifecycle of these entities, see [Step Lifecycle](4.1). For the state management of messages, see [State Management](5.4).

---

## Message Rendering Architecture

Chainlit uses a recursive component structure to render nested steps and messages. The primary entry point is the `Messages` component, which iterates through a list of `IStep` objects and delegates rendering to the `Message` component [frontend/src/components/chat/Messages/Message/index.tsx:34-43]().

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "State Layer"
        MS["messagesState"]
    end

    subgraph "Component Hierarchy Space"
        M["Messages"]
        MI["Message"]
        UM["UserMessage"]
        S["Step"]
        MC["MessageContent"]
        MD["Markdown"]
        IE["InlinedElements"]
        MA["MessageAvatar"]
        
        M --> MI
        MI --> UM
        MI --> S
        MI --> MC
        MI --> MA
        MC --> MD
        MC --> IE
        S --> M
    end

    MS -->|"IStep[]"| M
    MI -- "Recursion" --> M
```

**Sources**: [frontend/src/components/chat/Messages/Message/index.tsx:34-210]()

### Key Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `Messages` | [frontend/src/components/chat/Messages/index.tsx:44]() | Maps over an array of steps; handles recursive nesting of child steps. |
| `Message` | [frontend/src/components/chat/Messages/Message/index.tsx:34]() | Decides whether to render a `UserMessage`, an assistant message, or a `Step`. |
| `MessageAvatar` | [frontend/src/components/chat/Messages/Message/Avatar.tsx:28]() | Resolves and displays the author's avatar or icon. |
| `UserMessage` | [frontend/src/components/chat/Messages/Message/UserMessage.tsx:27]() | Specialized layout for user input, supporting message editing and attachments. |
| `Step` | [frontend/src/components/chat/Messages/Message/Step.tsx]() | Renders intermediate steps (e.g., tool calls) with collapsible headers. |
| `MessageContent` | [frontend/src/components/chat/Messages/Message/Content/index.tsx:33]() | Prepares raw text for markdown rendering and handles inlined elements. |
| `Markdown` | [frontend/src/components/Markdown.tsx:92]() | Core engine for parsing markdown, LaTeX, and code snippets. |

**Sources**: [frontend/src/components/chat/Messages/Message/index.tsx:13-20](), [frontend/src/components/Markdown.tsx:92-140]()

---

## Data Flow and State Transformation

Before rendering, messages are often nested to reflect their parent-child relationships (e.g., a tool call belonging to an assistant message).

### Natural Language Space to Code Entity Space: Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Step["User/Assistant Message"]
        NL_Tool["Tool Execution"]
    end

    subgraph "CodeEntitySpace"
        B_Step["cl.Step / cl.Message"]
        B_Emit["ChainlitEmitter.send_step()"]
        F_Step["IStep (Interface)"]
        F_Nest["nestMessages()"]
        F_Comp["Messages Component"]
    end

    NL_Step --> B_Step
    NL_Tool --> B_Step
    B_Step --> B_Emit
    B_Emit -->|"Socket.IO"| F_Step
    F_Step --> F_Nest
    F_Nest --> F_Comp
```

**Sources**: [frontend/src/components/ReadOnlyThread.tsx:154](), [frontend/src/components/chat/Messages/Message/index.tsx:23]()

---

## Streaming Token Display

Streaming tokens are appended to the `output` or `input` fields of an `IStep`. The frontend identifies an active stream via the `streaming` boolean on the step object [frontend/src/components/chat/Messages/Message/Content/index.tsx:39-43]().

### The Blinking Cursor
When a message is streaming, a `CURSOR_PLACEHOLDER` (Unicode `\u200B`) is appended to the content in `MessageContent` [frontend/src/components/chat/Messages/Message/Content/index.tsx:40-42](). The `Markdown` component uses a custom `cursorPlugin` to detect this placeholder and replace it with a `BlinkingCursor` component [frontend/src/components/Markdown.tsx:46-90]().

```mermaid
graph TD
    A["IStep.streaming == true"] --> B["MessageContent: Append \u200B"]
    B --> C["Markdown: cursorPlugin detects \u200B"]
    C --> D["Render BlinkingCursor Component"]
```

**Sources**: [frontend/src/components/chat/Messages/Message/Content/index.tsx:39-43](), [frontend/src/components/Markdown.tsx:46-90]()

---

## Markdown Support, Syntax Highlighting, and Alerts

The `Markdown` component is the primary renderer for text content. It utilizes a robust plugin system:

*   **Remark Plugins**: `remark-gfm` (GitHub Flavored Markdown), `remark-math` (LaTeX support), and `remarkDirective` [frontend/src/components/Markdown.tsx:124-136]().
*   **Rehype Plugins**: `rehypeRaw` (allows HTML if enabled via `unsafe_allow_html`) and `rehypeKatex` [frontend/src/components/Markdown.tsx:113-122]().
*   **Custom Components**: Overrides default markdown tags to use Chainlit-specific components like `CodeSnippet` for `<pre>` tags and `ElementRef` for links pointing to attached files [frontend/src/components/Markdown.tsx:153-172]().
*   **Markdown Alerts**: The `MarkdownAlert` plugin and `alertComponents` allow for rendering custom alert blocks using `::: alert` syntax [frontend/src/components/Markdown.tsx:129-144](). These alerts support various `AlertVariant` types, each with distinct styling and icons [frontend/src/components/MarkdownAlert.tsx:25-170]().

### Syntax Highlighting
Syntax highlighting is handled by the `CodeSnippet` component, which wraps code blocks in a stylized container with copy-to-clipboard functionality [frontend/src/components/Markdown.tsx:153-155]().

**Sources**: [frontend/src/components/Markdown.tsx:113-220](), [frontend/src/components/MarkdownAlert.tsx:25-170]()

---

## Tool Calls, Chain of Thought (CoT), and Step Filtering

The visibility of intermediate steps (like tool calls) is controlled by the `cot` (Chain of Thought) setting provided via `MessageContext` [frontend/src/types/messageContext.ts:14]() and configured in project settings.

| CoT Setting | Behavior | Implementation |
| :--- | :--- | :--- |
| `hidden` | Only assistant messages are shown. | `isStep && cot === 'hidden'` returns null or skips to children [frontend/src/components/chat/Messages/Message/index.tsx:54-87](). |
| `tool_call` | Only tool calls are shown; other intermediate steps are hidden. | `cot === 'tool_call' && message.type !== 'tool'` logic [frontend/src/components/chat/Messages/Message/index.tsx:51-53](). |
| `full` | All steps and intermediate thoughts are rendered. | Default behavior when no skip conditions are met [frontend/src/components/chat/Messages/Message/index.tsx:34-210](). |

### Natural Language Space to Code Entity Space: Tool Filtering Logic

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Thought["LLM Reasoning / Thoughts"]
        NL_Tool["Tool Execution"]
    end

    subgraph "CodeEntitySpace"
        CP_Context["MessageContext.cot"]
        F_Message["Message Component"]
        F_Skip["toolCallSkip / hiddenSkip"]
    end

    NL_Thought --> CP_Context
    NL_Tool --> CP_Context
    CP_Context --> F_Message
    F_Message --> F_Skip
    F_Skip -->|"If hidden or tool_call filter matches"| F_Result["Skip or Render Step"]
```

**Sources**: [frontend/src/components/chat/Messages/Message/index.tsx:51-87](), [frontend/src/types/messageContext.ts:14]()

---

## Specialized Message Display

### Avatars and Profiles
Avatars are resolved in `MessageAvatar` based on the author name or the selected chat profile [frontend/src/components/chat/Messages/Message/Avatar.tsx:28]() [frontend/src/components/chat/Messages/Message/index.tsx:113]().
*   If a `chatProfile` is selected and it has an icon, that icon is used for assistant messages [frontend/src/components/header/ChatProfiles.tsx:48-78]().
*   Otherwise, it falls back to author initials or default iconography.

### User Messages and Inlined Elements
User messages support **Inlined Elements** (e.g., uploaded images or files) displayed via `InlinedElements` inside `MessageContent` [frontend/src/components/chat/Messages/Message/Content/index.tsx:125-127](). The `prepareContent` utility separates elements that should be displayed inline from those referenced via markdown links [frontend/src/components/chat/Messages/Message/Content/index.tsx:44-53]().

**Sources**: [frontend/src/components/header/ChatProfiles.tsx:48-78](), [frontend/src/components/chat/Messages/Message/Content/index.tsx:33-128]()

---

# Page: Copilot Widget

# Copilot Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/copilot/spec.cy.ts](cypress/e2e/copilot/spec.cy.ts)
- [frontend/tests/displayModePrecedence.spec.ts](frontend/tests/displayModePrecedence.spec.ts)
- [libs/copilot/index.tsx](libs/copilot/index.tsx)
- [libs/copilot/src/api.ts](libs/copilot/src/api.ts)
- [libs/copilot/src/app.tsx](libs/copilot/src/app.tsx)
- [libs/copilot/src/appWrapper.tsx](libs/copilot/src/appWrapper.tsx)
- [libs/copilot/src/chat/index.tsx](libs/copilot/src/chat/index.tsx)
- [libs/copilot/src/components/Header.tsx](libs/copilot/src/components/Header.tsx)
- [libs/copilot/src/hooks/index.ts](libs/copilot/src/hooks/index.ts)
- [libs/copilot/src/hooks/useSidebarResize.ts](libs/copilot/src/hooks/useSidebarResize.ts)
- [libs/copilot/src/resolveDisplayMode.ts](libs/copilot/src/resolveDisplayMode.ts)
- [libs/copilot/src/types.ts](libs/copilot/src/types.ts)
- [libs/copilot/src/widget.tsx](libs/copilot/src/widget.tsx)

</details>



## Purpose and Scope

The Copilot Widget (`@chainlit/copilot`) is an embeddable version of the Chainlit chat interface designed to be integrated into third-party websites and applications. It provides a conversational interface that can exist as a floating chat bubble or a sidebar. The widget is built to be isolated from the host page using Shadow DOM, preventing CSS leaks and JS conflicts.

Key features include:
- **Shadow DOM Isolation**: Complete style and DOM encapsulation.
- **Display Modes**: Supports `floating` (popover) and `sidebar` (side panel) layouts.
- **Bidirectional Communication**: Interaction with the host page via `window` methods and custom events.
- **State Persistence**: Thread ID management and session restoration across page reloads.
- **Customization**: Support for custom themes, CSS injection, and configurable button icons.

**Sources:** [libs/copilot/src/widget.tsx:1-131](), [libs/copilot/src/types.ts:1-19](), [libs/copilot/index.tsx:39-60]()

---

## Package Architecture

### Monorepo Dependency Graph

The copilot widget leverages the modular nature of the Chainlit monorepo, consuming both the core logic and the UI components.

```mermaid
graph TB
    subgraph "Monorepo Workspace"
        ReactClient["@chainlit/react-client<br/>(Core Logic)"]
        App["@chainlit/app<br/>(UI Components)"]
        Copilot["@chainlit/copilot<br/>(Embeddable Widget)"]
    end
    
    Copilot -- "Uses useChatSession, useChatInteract" --> ReactClient
    Copilot -- "Imports Logo, NewChatButton, Alert" --> App
    App -- "Uses state atoms" --> ReactClient
    
    style Copilot stroke-width:4px
```

The widget specifically imports components like `Button`, `Popover`, and `Alert` from `@chainlit/app` [libs/copilot/src/widget.tsx:5-11]() and hooks like `useChatSession` or `useChatInteract` from `@chainlit/react-client` [libs/copilot/src/chat/index.tsx:4-8]().

**Sources:** [libs/copilot/src/widget.tsx:5-16](), [libs/copilot/src/chat/index.tsx:4-10]()

---

## Shadow DOM Implementation

### Isolation Mechanism

To ensure the widget looks consistent regardless of the host website's styling, Chainlit mounts the React application inside a Shadow Root.

```mermaid
graph TD
    subgraph "Browser Window"
        HostDOM["Host Document Body"]
        subgraph "Chainlit Container (#chainlit-copilot)"
            SR["#shadow-root (open)"]
            subgraph "Isolated Scope"
                Styles["Injected &lt;style&gt; tags<br/>(Tailwind, Sonner, HLJS)"]
                AppRoot["div#cl-shadow-root"]
                ReactTree["React Component Tree"]
            end
        end
    end

    HostDOM --> SR
    SR --> Styles
    SR --> AppRoot
    AppRoot --> ReactTree
```

The initialization logic in `libs/copilot/index.tsx` performs the following steps:
1. Creates a container `div` with ID `chainlit-copilot` and appends it to `document.body` [libs/copilot/index.tsx:40-42]().
2. Attaches a shadow root in `open` mode [libs/copilot/index.tsx:44]().
3. Injects the bundled CSS (Tailwind, Sonner, and Highlight.js) directly into the shadow root as stringified style tags [libs/copilot/index.tsx:54-56]().
4. Sets `window.cl_shadowRootElement` to allow UI components to anchor portals (like dropdowns) correctly within the shadow scope [libs/copilot/index.tsx:49](), [libs/copilot/src/components/Header.tsx:78]().

**Sources:** [libs/copilot/index.tsx:39-60](), [libs/copilot/src/components/Header.tsx:76-79]()

---

## Display Modes and Layout

The widget supports two primary display modes defined in `DisplayMode` [libs/copilot/src/types.ts:1]().

### 1. Floating Mode
The default mode where the widget appears as a floating button in the bottom-right corner. Clicking it opens a `Popover` [libs/copilot/src/widget.tsx:126-163](). It supports an `expanded` state that increases the width from `400px` to `80vw` [libs/copilot/src/widget.tsx:171-184]().

### 2. Sidebar Mode
The widget appears as a fixed panel on the right side of the screen [libs/copilot/src/widget.tsx:109-112](). 
- **Resizing**: Users can drag a handle to adjust the sidebar width [libs/copilot/src/widget.tsx:113-117](). This is handled by the `useSidebarResize` hook [libs/copilot/src/hooks/useSidebarResize.ts:1-50]().
- **Layout Impact**: In sidebar mode, the widget can be configured to push the host page's content by adjusting the body margin [cypress/e2e/copilot/spec.cy.ts:166-175]().

**Sources:** [libs/copilot/src/widget.tsx:80-191](), [libs/copilot/src/types.ts:1](), [libs/copilot/src/hooks/useSidebarResize.ts:1-10]()

---

## Data Flow and Integration

### Host Window API

The widget exposes several functions to the global `window` object to allow the host application to control the copilot programmatically.

```mermaid
sequenceDiagram
    participant Host as Host Website (window)
    participant Widget as Copilot Widget
    participant ReactClient as @chainlit/react-client
    
    Host->>Widget: mountChainlitWidget(config)
    Widget->>ReactClient: Initialize API Client
    Host->>Widget: sendChainlitMessage(step)
    Widget->>ReactClient: sendMessage(step)
    Host->>Widget: clearChainlitCopilotThreadId(newId)
    Widget->>Widget: startNewChat(newId)
```

The following methods are attached to `window`:
- `mountChainlitWidget`: Initializes the Shadow DOM and mounts React [libs/copilot/index.tsx:39]().
- `toggleChainlitCopilot`: Toggles the visibility state (`isOpen`) [libs/copilot/src/widget.tsx:43]().
- `getChainlitCopilotThreadId`: Returns the current active thread ID from local storage/state [libs/copilot/src/state.ts:1-25]().
- `clearChainlitCopilotThreadId`: Resets the conversation or switches to a specific `newThreadId` [libs/copilot/src/app.tsx:30]().
- `sendChainlitMessage`: Allows the host to inject a message (Step) directly into the chat [libs/copilot/src/chat/index.tsx:64]().

**Sources:** [libs/copilot/index.tsx:23-37](), [libs/copilot/src/widget.tsx:42-54](), [libs/copilot/src/chat/index.tsx:62-65]()

### Configuration (`IWidgetConfig`)

The widget is configured via an interface that defines server connection and UI behavior.

| Property | Type | Description |
| :--- | :--- | :--- |
| `chainlitServer` | `string` | The URL of the Chainlit backend [libs/copilot/src/types.ts:4](). |
| `accessToken` | `string` | Optional JWT for authenticated sessions [libs/copilot/src/types.ts:6](). |
| `theme` | `'light' \| 'dark'` | Overrides the default theme [libs/copilot/src/types.ts:7](). |
| `displayMode` | `DisplayMode` | `'floating'` or `'sidebar'` [libs/copilot/src/types.ts:18](). |
| `language` | `string` | Sets the UI language (e.g., 'fr-FR') [libs/copilot/src/types.ts:16](). |
| `button` | `object` | Configures `imageUrl`, `className`, or `containerId` [libs/copilot/src/types.ts:8-12](). |

**Sources:** [libs/copilot/src/types.ts:1-19]()

---

## Authentication and Initialization

The `App` component handles the initial handshake, including translation fetching and JWT authentication.

1. **Translations**: Fetches translation files from `/project/translations` based on the configured language or browser settings [libs/copilot/src/app.tsx:43-54]().
2. **Custom CSS/Fonts**: The `AppWrapper` fetches `theme.json` from the server and injects custom fonts or stylesheets into the Shadow Root [libs/copilot/src/appWrapper.tsx:34-67]().
3. **JWT Auth**: If an `accessToken` is provided, it calls `apiClient.jwtAuth()` to establish the session [libs/copilot/src/app.tsx:60-71]().
4. **Session Connection**: `ChatWrapper` manages the WebSocket connection using `useChatSession`. It ensures the connection is synchronized with the `copilotThreadId` [libs/copilot/src/chat/index.tsx:21-60]().

**Sources:** [libs/copilot/src/app.tsx:34-95](), [libs/copilot/src/appWrapper.tsx:16-78](), [libs/copilot/src/chat/index.tsx:13-68]()

---

## Testing and Verification

The widget's functionality is verified via Cypress E2E tests, covering:

- **Mounting**: Ensuring the `#chainlit-copilot` element exists after `mountChainlitWidget` [cypress/e2e/copilot/spec.cy.ts:16-19]().
- **Thread Management**: Verifying that `getChainlitCopilotThreadId` returns valid IDs and that `clearChainlitCopilotThreadId` correctly resets the UI state [cypress/e2e/copilot/spec.cy.ts:52-123]().
- **Internationalization**: Checking if the input placeholder updates based on the `language` config [cypress/e2e/copilot/spec.cy.ts:125-148]().
- **Function Calling**: Testing the `chainlit-call-fn` event which allows the backend to trigger functions in the host window [cypress/e2e/copilot/spec.cy.ts:20-33]().

**Sources:** [cypress/e2e/copilot/spec.cy.ts:1-160]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/emitter.py](backend/chainlit/emitter.py)
- [docs/plans/2026-03-31-eslint-v9-migration.md](docs/plans/2026-03-31-eslint-v9-migration.md)
- [eslint.config.mjs](eslint.config.mjs)
- [frontend/tests/setup-tests.ts](frontend/tests/setup-tests.ts)
- [libs/react-client/src/state.ts](libs/react-client/src/state.ts)
- [libs/react-client/src/useChatInteract.ts](libs/react-client/src/useChatInteract.ts)
- [libs/react-client/src/useChatSession.ts](libs/react-client/src/useChatSession.ts)
- [libs/react-client/src/wavtools/wav_recorder.js](libs/react-client/src/wavtools/wav_recorder.js)
- [libs/react-client/src/wavtools/wav_stream_player.js](libs/react-client/src/wavtools/wav_stream_player.js)

</details>



## Purpose and Scope

The Audio System provides bidirectional audio streaming capabilities in Chainlit, enabling voice-based interactions between users and AI assistants. This document covers the WebSocket-based audio transmission protocol, frontend recording/playback components using the `wavtools` library, and backend audio event handlers.

For general message handling, see [Message Types](4.2). For WebSocket event infrastructure, see [WebSocket System](3.3). For callback system integration, see [Callback System](3.5).

Sources: [backend/chainlit/emitter.py:33-213](), [libs/react-client/src/useChatSession.ts:61-213]()

---

## Architecture Overview

The audio system implements real-time bidirectional streaming using WebSocket events with separate data flows for input (user audio) and output (AI audio).

### System Architecture

```mermaid
graph TB
    subgraph "Frontend Audio Layer"
        WavRecorder["WavRecorder<br/>(libs/react-client/src/wavtools/wav_recorder.js)"]
        WavStreamPlayer["WavStreamPlayer<br/>(libs/react-client/src/wavtools/wav_stream_player.js)"]
        AudioState["Recoil State<br/>wavRecorderState<br/>wavStreamPlayerState<br/>audioConnectionState<br/>isAiSpeakingState"]
    end
    
    subgraph "Frontend Hooks"
        UseChatSession["useChatSession.ts<br/>socket.on('audio_connection')<br/>socket.on('audio_chunk')"]
        UseChatInteract["useChatInteract.ts<br/>startAudioStream()<br/>sendAudioChunk()<br/>endAudioStream()"]
    end
    
    subgraph "WebSocket Events"
        ClientEvents["Client → Server<br/>audio_start<br/>audio_chunk<br/>audio_end"]
        ServerEvents["Server → Client<br/>audio_connection<br/>audio_chunk<br/>audio_interrupt"]
    end
    
    subgraph "Backend Socket Handlers"
        AudioStart["@sio.on('audio_start')"]
        AudioChunk["@sio.on('audio_chunk')"]
        AudioEnd["@sio.on('audio_end')"]
    end
    
    subgraph "Backend Emitter"
        UpdateConnection["update_audio_connection()<br/>emitter.py"]
        SendChunk["send_audio_chunk()<br/>emitter.py"]
        SendInterrupt["send_audio_interrupt()<br/>emitter.py"]
    end
    
    subgraph "User Callbacks"
        OnAudioStart["@cl.on_audio_start"]
        OnAudioChunk["@cl.on_audio_chunk"]
        OnAudioEnd["@cl.on_audio_end"]
    end
    
    WavRecorder -->|"record(callback)"| UseChatSession
    UseChatSession -->|"socket.emit"| ClientEvents
    ClientEvents --> AudioStart
    ClientEvents --> AudioChunk
    ClientEvents --> AudioEnd
    
    AudioStart --> OnAudioStart
    AudioChunk --> OnAudioChunk
    AudioEnd --> OnAudioEnd
    
    OnAudioStart -->|"Return bool"| UpdateConnection
    UpdateConnection --> ServerEvents
    
    SendChunk --> ServerEvents
    SendInterrupt --> ServerEvents
    
    ServerEvents -->|"socket.on"| UseChatSession
    UseChatSession -->|"add16BitPCM()"| WavStreamPlayer
    WavStreamPlayer -->|"onStop"| AudioState
    
    UseChatInteract --> ClientEvents
```

Sources: [backend/chainlit/emitter.py:203-213](), [libs/react-client/src/useChatSession.ts:61-213](), [libs/react-client/src/useChatInteract.ts:136-160](), [libs/react-client/src/state.ts:99-119]()

---

## Backend Audio Event Handlers

The backend handles three primary audio events on the WebSocket connection, invoking user-defined callbacks to process audio data.

### Audio Start Handler

The `audio_start` event initializes the audio connection. The backend invokes the `@cl.on_audio_start` callback and sends the connection state to the frontend.

```mermaid
graph LR
    Client["Client emits<br/>audio_start"] --> Handler["@sio.on('audio_start')"]
    Handler --> GetConfig["Get ChainlitConfig<br/>session.get_config()"]
    GetConfig --> CheckEnabled["Check features.audio.enabled"]
    CheckEnabled -->|"Enabled"| InvokeCallback["await config.code.on_audio_start()"]
    InvokeCallback --> GetConnected["connected = bool(result)"]
    GetConnected --> UpdateState["update_audio_connection()<br/>state='on'/'off'"]
    UpdateState --> EmitConnection["Emit 'audio_connection'<br/>to client"]
```

Key behaviors:
- Requires `session.get_config().features.audio.enabled` to be `True`.
- Invokes `config.code.on_audio_start()` callback which should return a boolean.
- Converts callback result to connection state: `"on"` if truthy, `"off"` otherwise.
- Emits `audio_connection` event to frontend with the state via `emitter.update_audio_connection`.

Sources: [backend/chainlit/emitter.py:203-205](), [libs/react-client/src/useChatInteract.ts:136-138]()

### Audio Chunk Handler

The `audio_chunk` event processes incoming audio data from the user's microphone. Each chunk contains PCM16 audio data with metadata.

The handler:
1. Retrieves the session using `WebsocketSession.require(sid)`.
2. Initializes the WebSocket context.
3. Checks if audio is enabled in configuration.
4. Asynchronously invokes `config.code.on_audio_chunk(chunk)` if defined.

**InputAudioChunkPayload structure (Frontend emit):**
- `isStart` (boolean): Whether this is the first chunk in the stream.
- `mimeType` (string): Audio format, typically `"pcm16"`.
- `elapsedTime` (number): Seconds since recording started.
- `data` (Int16Array): Raw audio samples.

Sources: [libs/react-client/src/useChatInteract.ts:140-155](), [backend/chainlit/types.py:25-25]()

### Audio End Handler

The `audio_end` event signals the completion of the user's audio input and triggers processing.

The handler:
1. Starts the task with `context.emitter.task_start()`.
2. If this is the first interaction, initializes the thread with interaction type `"audio"`.
3. Invokes `config.code.on_audio_end()` if audio is enabled.
4. Ends the task with `context.emitter.task_end()`.

Sources: [backend/chainlit/emitter.py:122-128](), [libs/react-client/src/useChatInteract.ts:157-159]()

---

## Frontend Audio Components

The frontend manages audio recording and playback through core classes `WavRecorder` and `WavStreamPlayer`.

### Recoil State Atoms

The audio state is managed through Recoil atoms defined in `libs/react-client/src/state.ts`:

| Atom | Type | Purpose |
|------|------|---------|
| `wavRecorderState` | `WavRecorder` | Singleton instance for capturing user audio. [libs/react-client/src/state.ts:99-103]() |
| `wavStreamPlayerState` | `WavStreamPlayer` | Singleton instance for playing AI audio. [libs/react-client/src/state.ts:105-109]() |
| `audioConnectionState` | `'connecting' \| 'on' \| 'off'` | Current audio connection status. [libs/react-client/src/state.ts:111-114]() |
| `isAiSpeakingState` | `boolean` | Whether AI is currently playing audio. [libs/react-client/src/state.ts:116-119]() |

Sources: [libs/react-client/src/state.ts:99-119]()

### WavRecorder

The `WavRecorder` class captures audio from the user's microphone as PCM16 data.

When audio connection is established:
1. `await wavRecorder.begin()` - Initializes microphone access.
2. `await wavStreamPlayer.connect()` - Connects the player.
3. `await wavRecorder.record(async (data) => { ... })` - Starts recording with a callback for each audio chunk.

Sources: [libs/react-client/src/wavtools/wav_recorder.js:18-54](), [libs/react-client/src/useChatSession.ts:61-213]()

### WavStreamPlayer

The `WavStreamPlayer` class plays raw PCM16 chunks received from the browser.

1. `await wavStreamPlayer.connect()` - Connects the audio context and enables output to speakers. [libs/react-client/src/wavtools/wav_stream_player.js:29-47]()
2. `wavStreamPlayer.add16BitPCM(chunk.data, chunk.track)` - Queues audio for playback. [libs/react-client/src/wavtools/wav_stream_player.js:107-126]()
3. Updates `isAiSpeakingState` to true when data is added.

**Interrupt handling:**
- `await wavStreamPlayer.interrupt()` - Stops current playback immediately and returns sample offset. [libs/react-client/src/wavtools/wav_stream_player.js:159-161]()

Sources: [libs/react-client/src/wavtools/wav_stream_player.js:8-161](), [libs/react-client/src/useChatSession.ts:61-213]()

### Audio Event Handlers in useChatSession

The `useChatSession` hook registers Socket.IO event handlers for audio:

1. **`audio_connection` handler**:
   - If state is `'on'`: Begins recording and connects stream player.
   - If state is `'off'`: Ends recording and interrupts playback.
   - Updates `audioConnectionState` atom.
2. **`audio_chunk` handler**:
   - Receives `OutputAudioChunk` from backend and calls `wavStreamPlayer.add16BitPCM`.
3. **`audio_interrupt` handler**:
   - Stops playback when backend signals interruption via `wavStreamPlayer.interrupt()`.

Sources: [libs/react-client/src/useChatSession.ts:61-213]()

---

## Audio Connection Lifecycle

The complete lifecycle from user interaction to audio streaming follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant WavRecorder
    participant Socket
    participant Backend
    participant Callback as "@cl.on_audio_start"
    participant Emitter
    participant WavStreamPlayer
    
    User->>Socket: startAudioStream()
    Socket->>Backend: emit('audio_start')
    Backend->>Callback: await on_audio_start()
    Callback-->>Backend: return True/False
    Backend->>Emitter: update_audio_connection(state)
    Emitter->>Socket: emit('audio_connection', 'on'/'off')
    
    alt Connection established (state='on')
        Socket->>WavRecorder: await begin()
        Socket->>WavStreamPlayer: await connect()
        Socket->>WavRecorder: await record(callback)
        
        loop While recording
            WavRecorder->>Socket: callback with audio chunk
            Socket->>Backend: emit('audio_chunk', payload)
            Backend->>Callback: await on_audio_chunk(chunk)
        end
        
        User->>Socket: endAudioStream()
        Socket->>Backend: emit('audio_end')
        Backend->>Callback: await on_audio_end()
        Callback->>Emitter: send_audio_chunk(output)
        Emitter->>Socket: emit('audio_chunk', chunk)
        Socket->>WavStreamPlayer: add16BitPCM(chunk.data)
        WavStreamPlayer-->>User: Play audio
    end
```

Sources: [backend/chainlit/emitter.py:203-213](), [libs/react-client/src/useChatSession.ts:61-213](), [libs/react-client/src/useChatInteract.ts:136-160]()

---

## Audio Interaction Methods

The `useChatInteract` hook provides methods for controlling audio streams from React components.

| Method | Parameters | Socket Event | Purpose |
|--------|-----------|--------------|---------|
| `startAudioStream()` | None | `audio_start` | Initiates audio connection. [libs/react-client/src/useChatInteract.ts:136-138]() |
| `sendAudioChunk()` | `isStart`, `mimeType`, `elapsedTime`, `data` | `audio_chunk` | Sends audio data to server. [libs/react-client/src/useChatInteract.ts:140-155]() |
| `endAudioStream()` | None | `audio_end` | Terminates recording and triggers processing. [libs/react-client/src/useChatInteract.ts:157-159]() |

Sources: [libs/react-client/src/useChatInteract.ts:136-160]()

---

## Backend Emitter Methods

The `ChainlitEmitter` class provides methods for sending audio data to the frontend.

### update_audio_connection

```python
async def update_audio_connection(self, state: Literal["on", "off"]):
    """Audio connection signaling."""
    await self.emit("audio_connection", state)
```

### send_audio_chunk

```python
async def send_audio_chunk(self, chunk: OutputAudioChunk):
    """Send an audio chunk to the UI."""
    await self.emit("audio_chunk", chunk)
```

### send_audio_interrupt

```python
async def send_audio_interrupt(self):
    """Send an audio interrupt to the UI."""
    await self.emit("audio_interrupt", {})
```

Sources: [backend/chainlit/emitter.py:66-76]()

---

## Audio Data Types

### OutputAudioChunk (Backend)

Represents audio data sent from backend to frontend:
- `data` (bytes): Raw samples.
- `track` (Optional[str]): Track identifier for the stream player.
- `mimeType` (str): Audio format (e.g., `"pcm16"`).

Sources: [backend/chainlit/emitter.py:25-26](), [libs/react-client/src/useChatSession.ts:56-56]()

---

# Page: Modes System

# Modes System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/mode.py](backend/chainlit/mode.py)
- [backend/tests/test_modes.py](backend/tests/test_modes.py)
- [cypress/e2e/modes/main.py](cypress/e2e/modes/main.py)
- [cypress/e2e/modes/spec.cy.ts](cypress/e2e/modes/spec.cy.ts)
- [frontend/src/components/chat/MessageComposer/ModePicker.tsx](frontend/src/components/chat/MessageComposer/ModePicker.tsx)
- [libs/react-client/src/types/mode.ts](libs/react-client/src/types/mode.ts)
- [libs/react-client/src/useConfig.ts](libs/react-client/src/useConfig.ts)

</details>



The Modes system allows developers to present users with configurable selections for model types, reasoning approaches, or specific processing behaviors directly within the chat interface. These selections are integrated into the message lifecycle and can be used to dynamically adjust LLM parameters or logic flow in the backend.

### Purpose and Scope
The Modes system provides a structured way to handle model-specific configurations (e.g., selecting between "Gemini 3 Pro" and "Gemini 3 Flash") or feature toggles (e.g., "Reasoning Effort") [backend/chainlit/mode.py:1-6](). This system places these controls prominently in the message composer using the `ModePicker` component [frontend/src/components/chat/MessageComposer/ModePicker.tsx:28-31](), ensuring that user preferences are captured at the moment of message composition and sent to the backend.

---

## Core Data Entities

The system is built on two primary structures defined in both Python and TypeScript: `Mode` and `ModeOption`.

### Entity Definitions
In the backend, these are defined as dataclasses with JSON serialization support via `DataClassJsonMixin` [backend/chainlit/mode.py:11-34]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `id` | `str` | Unique identifier used for selection logic (e.g., "model", "gpt-4") [backend/chainlit/mode.py:26,46](). |
| `name` | `str` | Display name shown in the UI (e.g., "Model", "GPT-4") [backend/chainlit/mode.py:27,47](). |
| `description` | `Optional[str]` | Optional text shown in the dropdown to explain the option [backend/chainlit/mode.py:28](). |
| `icon` | `Optional[str]` | Supports Lucide names, local public paths, or remote URLs [backend/chainlit/mode.py:29](). |
| `default` | `bool` | Whether this is the default selected option for its mode [backend/chainlit/mode.py:30](). |

Sources: [backend/chainlit/mode.py:14-48](), [libs/react-client/src/types/mode.ts:4-20]()

---

## Mode Selection Workflow

The following diagram illustrates how modes move from backend definition to user selection and finally back to the message processing logic.

### Mode Data Flow Diagram
"This diagram maps the transition from the backend callback space to the frontend UI components and back into the Step/Message system."

```mermaid
graph TD
    subgraph "Backend Space [chainlit/mode.py]"
        A["@cl.on_chat_start"] --> B["ChainlitEmitter.set_modes()"]
    end

    subgraph "Frontend Space [libs/react-client/src/state.ts]"
        B -- "Socket.IO: 'set_modes'" --> D["configState (Recoil)"]
        D --> E["ModePicker Component"]
    end

    subgraph "Message Submission [frontend/src/components/chat/MessageComposer]"
        E -- "onOptionSelect" --> F["MessageComposer Local State"]
        F -- "onSubmit" --> G["IStep.modes {mode_id: option_id}"]
        G -- "Socket.IO: 'send_message'" --> H["Backend Receiver"]
    end

    subgraph "Execution Space [backend/chainlit/message.py]"
        H --> I["cl.Message.from_dict()"]
        I --> J["@cl.on_message(message)"]
        J --> K["message.modes Access"]
    end
```
Sources: [backend/chainlit/mode.py:1-62](), [frontend/src/components/chat/MessageComposer/ModePicker.tsx:21-51](), [backend/tests/test_modes.py:152-204](), [libs/react-client/src/useConfig.ts:8-41]()

---

## Backend Implementation

### Setting Modes
Developers configure available modes using the `set_modes` method of the `ChainlitEmitter`, typically within an `@cl.on_chat_start` callback [cypress/e2e/modes/main.py:6-59]().

```python
import chainlit as cl

@cl.on_chat_start
async def start():
    await cl.context.emitter.set_modes([
        cl.Mode(
            id="model",
            name="Model",
            options=[
                cl.ModeOption(id="gpt-4", name="GPT-4", icon="sparkles", default=True),
                cl.ModeOption(id="gpt-3.5", name="GPT-3.5", icon="bolt")
            ]
        )
    ])
```
Sources: [backend/chainlit/mode.py:46-62](), [cypress/e2e/modes/main.py:6-59]()

### Accessing Modes in Messages
When a user sends a message, the selected mode IDs are attached to the `modes` attribute of the `cl.Message` object as a dictionary of `{mode_id: option_id}` [backend/tests/test_modes.py:155-162]().

```python
@cl.on_message
async def main(message: cl.Message):
    # message.modes is a Dict[str, str] or None
    selected_model = message.modes.get("model") if message.modes else "default"
    await cl.Message(content=f"Using model: {selected_model}").send()
```
Sources: [backend/tests/test_modes.py:155-198](), [cypress/e2e/modes/main.py:62-70]()

---

## Frontend Components

### ModePicker Component
The `ModePicker` component is a specialized UI element that renders a single mode category and its options using a Radix UI Popover [frontend/src/components/chat/MessageComposer/ModePicker.tsx:32-37]().

- **Icon Rendering**: The `renderIcon` helper dynamically handles three types of icons: Lucide icons via the `Icon` component, local paths starting with `/public`, and remote `http/https` URLs [frontend/src/components/chat/MessageComposer/ModePicker.tsx:96-123]().
- **Keyboard Navigation**: Supports `ArrowDown`, `ArrowUp`, `Enter`, and `Escape` for accessibility [frontend/src/components/chat/MessageComposer/ModePicker.tsx:54-85]().
- **State Selection**: When an option is clicked, it triggers `onOptionSelect(mode.id, option.id)`, which propagates the selection up to the `MessageComposer` [frontend/src/components/chat/MessageComposer/ModePicker.tsx:48-51]().

### Message Composition
The `MessageComposer` maintains the current selection for all modes. When a message is submitted, the current state of all mode pickers is bundled into the message payload sent over the WebSocket [cypress/e2e/modes/spec.cy.ts:162-180]().

Sources: [frontend/src/components/chat/MessageComposer/ModePicker.tsx:1-214](), [libs/react-client/src/useConfig.ts:27-38]()

---

## Technical Details and Testing

### Persistence and Serialization
Modes are serialized into the `Step` data structure. The `cl.Message` class (which inherits from `Step`) includes a `modes` field that is included in `to_dict()` and restored in `from_dict()` [backend/tests/test_modes.py:164-189]().

### Code Entity to Schema Mapping
This diagram shows how the `Mode` definitions in code relate to the message payload.

```mermaid
classDiagram
    class Mode {
        +String id
        +String name
        +List~ModeOption~ options
        +get_default_option()
    }
    class ModeOption {
        +String id
        +String name
        +String description
        +String icon
        +Boolean default
    }
    class Message {
        +String content
        +Dict~String, String~ modes
    }
    Mode "1" *-- "many" ModeOption : contains
    Message ..> Mode : selection values match Mode.id and ModeOption.id
```
Sources: [backend/chainlit/mode.py:33-62](), [backend/tests/test_modes.py:155-189]()

### Verification
The system is verified via E2E tests that ensure:
1. Default options are correctly displayed in the UI [cypress/e2e/modes/spec.cy.ts:17-24]().
2. Selections persist across multiple messages in a session [cypress/e2e/modes/spec.cy.ts:80-160]().
3. Independent mode pickers do not interfere with each other [cypress/e2e/modes/spec.cy.ts:25-78]().

Sources: [backend/chainlit/mode.py:50-62](), [backend/tests/test_modes.py:100-150](), [cypress/e2e/modes/spec.cy.ts:1-210]()

---

# Page: Chat Settings and Input Widgets

# Chat Settings and Input Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/chat_settings.py](backend/chainlit/chat_settings.py)
- [backend/chainlit/input_widget.py](backend/chainlit/input_widget.py)
- [backend/tests/test_chat_settings.py](backend/tests/test_chat_settings.py)
- [backend/tests/test_input_widget.py](backend/tests/test_input_widget.py)
- [cypress/e2e/chat_settings/main.py](cypress/e2e/chat_settings/main.py)
- [cypress/e2e/chat_settings/spec.cy.ts](cypress/e2e/chat_settings/spec.cy.ts)
- [cypress/e2e/elements/spec.cy.ts](cypress/e2e/elements/spec.cy.ts)
- [cypress/e2e/sidebar/spec.cy.ts](cypress/e2e/sidebar/spec.cy.ts)
- [cypress/e2e/starters/spec.cy.ts](cypress/e2e/starters/spec.cy.ts)
- [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx](frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx)
- [frontend/src/components/ChatSettings/DatePickerInput.tsx](frontend/src/components/ChatSettings/DatePickerInput.tsx)
- [frontend/src/components/ChatSettings/MultiSelectInput.tsx](frontend/src/components/ChatSettings/MultiSelectInput.tsx)
- [frontend/src/components/ChatSettings/RadioButtonGroup.tsx](frontend/src/components/ChatSettings/RadioButtonGroup.tsx)
- [frontend/src/components/ChatSettings/SliderInput.tsx](frontend/src/components/ChatSettings/SliderInput.tsx)
- [frontend/src/components/ChatSettings/TagsInput.tsx](frontend/src/components/ChatSettings/TagsInput.tsx)
- [frontend/src/components/ChatSettings/index.tsx](frontend/src/components/ChatSettings/index.tsx)
- [frontend/src/components/ChatSettings/useChatSettingsSnapshotAtOpen.ts](frontend/src/components/ChatSettings/useChatSettingsSnapshotAtOpen.ts)
- [frontend/src/components/ui/slider.tsx](frontend/src/components/ui/slider.tsx)
- [frontend/src/components/ui/tabs.tsx](frontend/src/components/ui/tabs.tsx)

</details>



This page details Chainlit's chat settings panel, the various input widget types available for user configuration, the `@cl.on_settings_update` callback, and the implementation of the `ChatSettings` sidebar and modal UI. These features allow developers to expose configurable parameters to users directly within the chat interface, enhancing interactivity and customization.

## Chat Settings Panel

The chat settings panel provides a user interface for users to adjust parameters that influence the behavior of the Chainlit application. These settings are defined by the developer using Python classes and are rendered dynamically in the frontend.

### Defining Chat Settings

Developers define chat settings using the `ChatSettings` class (`backend/chainlit/chat_settings.py`), which takes a list of `InputWidget` instances or `Tab` instances as its `inputs` parameter [backend/chainlit/chat_settings.py:14-20](). Each `InputWidget` represents a configurable parameter, while `Tab` allows for organizing related settings into separate tabs within the UI.

To make the settings available to the user, an instance of `ChatSettings` is created and sent to the frontend, typically within the `@cl.on_chat_start` callback [cypress/e2e/chat_settings/main.py:5-61]().

```python
import chainlit as cl
from chainlit.input_widget import Select, Slider, Switch, Tab, TextInput

@cl.on_chat_start
async def start():
    settings = cl.ChatSettings(
        [
            Select(
                id="model_name",
                label="Model",
                values=["gpt-3.5-turbo", "gpt-4"],
                initial_index=0,
            ),
            Switch(id="streaming", label="Stream Tokens", initial=True),
            Slider(
                id="temperature",
                label="Temperature",
                initial=0.7,
                min=0,
                max=1,
                step=0.1,
            ),
            Tab(
                id="advanced_settings",
                label="Advanced",
                inputs=[
                    TextInput(id="api_key", label="API Key", initial=""),
                    Switch(id="debug_mode", label="Debug Mode", initial=False),
                ],
            ),
        ]
    )
    await settings.send()
```

The `ChatSettings` object collects the `initial` values of all its `InputWidget`s and `Tab`s into a dictionary via its `settings()` method [backend/chainlit/chat_settings.py:22-34](). This dictionary represents the current state of the chat settings. When `send()` is called, these settings are emitted to the frontend and stored in the session [backend/chainlit/chat_settings.py:46-49](). The `refresh()` method emits the UI without updating the session's chat settings [backend/chainlit/chat_settings.py:39-43]().

Sources:
- [backend/chainlit/chat_settings.py:14-20]()
- [backend/chainlit/chat_settings.py:22-34]()
- [backend/chainlit/chat_settings.py:39-43]()
- [backend/chainlit/chat_settings.py:46-49]()
- [cypress/e2e/chat_settings/main.py:5-61]()

### Chat Settings UI Flow

The frontend component `ChatSettingsModal` [frontend/src/components/ChatSettings/index.tsx:31-178]() (or `ChatSettingsSidebar` [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx:35-211]() for sidebar display) is responsible for rendering the chat settings. It uses `useChatData()` to retrieve the current `chatSettingsValue` and `chatSettingsInputs` [frontend/src/components/ChatSettings/index.tsx:32-33](). The `chatSettingsInputs` are an array of dictionaries representing each input widget or tab, generated by the `_inputs_as_dicts()` method [backend/chainlit/chat_settings.py:36-37]().

The UI uses `react-hook-form` for managing form state [frontend/src/components/ChatSettings/index.tsx:45-47](). When a user confirms changes, `handleConfirm` processes the form data and calls `updateChatSettings` from `useChatInteract()` [frontend/src/components/ChatSettings/index.tsx:68-75]().

Title: "Chat Settings UI Flow"
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        A["User Interaction"]
    end
    subgraph "Code Entity Space - Frontend"
        B["ChatSettingsModal / ChatSettingsSidebar"]
        C["chatSettingsInputsState"]
        D["chatSettingsValueState"]
        E["useForm() (react-hook-form)"]
        F["FormInput"]
        H["updateChatSettings (useChatInteract)"]
    end
    subgraph "Code Entity Space - Backend"
        I["WebSocket Session Handler"]
        J["@cl.on_settings_update Callback"]
        K["cl.ChatSettings.send()"]
    end

    A --> B
    B -- "useChatData()" --> C
    B -- "useChatData()" --> D
    B -- "useForm()" --> E
    E -- "watch()" --> F
    F -- "setField()" --> E
    B -- "handleConfirm()" --> H
    H --> I
    I --> J
    J --> K
    K --> I
    I -- "emit('chat_settings')" --> B
    B -- "setChatSettingsValue()" --> D
    B -- "setChatSettingsInputs()" --> C
```
Sources:
- [backend/chainlit/chat_settings.py:36-37]()
- [frontend/src/components/ChatSettings/index.tsx:31-178]()
- [frontend/src/components/ChatSettings/index.tsx:32-33]()
- [frontend/src/components/ChatSettings/index.tsx:45-47]()
- [frontend/src/components/ChatSettings/index.tsx:68-75]()
- [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx:35-211]()

## Input Widget Types

Chainlit provides several input widget types to cater to different configuration needs. All input widgets inherit from the `InputWidget` base dataclass [backend/chainlit/input_widget.py:11-19](), which defines common properties like `id`, `label`, `initial`, `tooltip`, `description`, and `disabled`.

### Switch
The `Switch` widget represents a boolean toggle input [backend/chainlit/input_widget.py:31-47]().
```python
cl.Switch(id="streaming", label="Stream Tokens", initial=True, tooltip="Enable token streaming")
```

### Slider
The `Slider` widget allows users to select a numerical value within a range [backend/chainlit/input_widget.py:51-72](). It is rendered via `SliderInput` [frontend/src/components/ChatSettings/SliderInput.tsx:27-80]() using Radix UI primitives [frontend/src/components/ui/slider.tsx:9-21]().
```python
cl.Slider(id="temperature", label="Temperature", initial=0.7, min=0, max=1, step=0.1)
```

### Select
The `Select` widget provides a dropdown menu for selecting a single option from a list or dictionary [backend/chainlit/input_widget.py:76-126]().
```python
cl.Select(id="model_name", label="Model", values=["gpt-3.5-turbo", "gpt-4"], initial_index=0)
```

### TextInput & NumberInput
`TextInput` provides single-line or multi-line text configuration [backend/chainlit/input_widget.py:130-149](), while `NumberInput` is scoped to numeric inputs [backend/chainlit/input_widget.py:153-170]().
```python
cl.TextInput(id="user_name", label="Name", initial="John", multiline=False)
cl.NumberInput(id="max_tokens", label="Max Tokens", initial=500)
```

### Tags & MultiSelect
`Tags` allows managing lists of string tags [backend/chainlit/input_widget.py:174-190]() via `TagsInput` [frontend/src/components/ChatSettings/TagsInput.tsx:18-83](). `MultiSelect` enables choosing multiple options [backend/chainlit/input_widget.py:193-227]().

### DatePicker
The `DatePicker` widget supports single dates or date ranges [backend/chainlit/input_widget.py:231-355]() using `DatePickerInput` [frontend/src/components/ChatSettings/DatePickerInput.tsx:146-212]().

Sources:
- [backend/chainlit/input_widget.py:11-227]()
- [frontend/src/components/ChatSettings/SliderInput.tsx:27-80]()
- [frontend/src/components/ui/slider.tsx:9-21]()
- [frontend/src/components/ChatSettings/TagsInput.tsx:18-83]()
- [frontend/src/components/ChatSettings/DatePickerInput.tsx:146-212]()

## `@cl.on_settings_update` Callback

The `@cl.on_settings_update` decorator registers an asynchronous function called whenever a user updates chat settings in the UI [cypress/e2e/chat_settings/main.py:64-66](). The function receives a dictionary containing the updated settings values.

```python
import chainlit as cl

@cl.on_settings_update
async def setup_agent(settings):
    await cl.Message(content=f"Settings updated: {settings}").send()
```

Sources:
- [cypress/e2e/chat_settings/main.py:64-66]()

## ChatSettings Sidebar UI

The `ChatSettingsSidebar` component [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx:35-211]() provides an alternative, persistent UI for chat settings displayed as a collapsible sidebar. Its visibility is driven by the `chatSettingsSidebarOpenState` Recoil atom [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx:39-41]().

Title: "Chat Settings Sidebar Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Clicks Sidebar Toggle"]
    end
    subgraph "Code Entity Space - Frontend State"
        B["chatSettingsSidebarOpenState (Recoil Atom)"]
        C["ChatSettingsSidebar Component"]
        D["chatSettingsInputsState"]
        E["chatSettingsValueState"]
    end
    subgraph "Code Entity Space - Form & Interaction"
        F["useForm() (react-hook-form)"]
        G["FormInput"]
        H["updateChatSettings (useChatInteract)"]
    end
    subgraph "Code Entity Space - Backend"
        I["WebSocket Server Connection"]
        J["@cl.on_settings_update Function"]
    end

    A --> B
    B -- "true" --> C
    C -- "useChatData()" --> D
    C -- "useChatData()" --> E
    C -- "useForm()" --> F
    F -- "watch()" --> G
    G -- "setField()" --> F
    C -- "handleConfirm()" --> H
    H --> I
    I --> J
    J --> I
    I -- "emit('chat_settings')" --> C
    C -- "handleClose()" --> B
```
Sources:
- [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx:35-211]()
- [frontend/src/components/ChatSettings/ChatSettingsSidebar.tsx:39-41]()

---

# Page: Navigation, Threads UI and Starters

# Navigation, Threads UI and Starters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/sample/starters_demo.py](backend/chainlit/sample/starters_demo.py)
- [cypress/e2e/starters_categories/main.py](cypress/e2e/starters_categories/main.py)
- [cypress/e2e/starters_categories/spec.cy.ts](cypress/e2e/starters_categories/spec.cy.ts)
- [frontend/src/components/LeftSidebar/Search.tsx](frontend/src/components/LeftSidebar/Search.tsx)
- [frontend/src/components/LeftSidebar/ThreadHistory.tsx](frontend/src/components/LeftSidebar/ThreadHistory.tsx)
- [frontend/src/components/LeftSidebar/ThreadList.tsx](frontend/src/components/LeftSidebar/ThreadList.tsx)
- [frontend/src/components/chat/Messages/Message/AskFileButton.tsx](frontend/src/components/chat/Messages/Message/AskFileButton.tsx)
- [frontend/src/components/chat/Messages/Message/Buttons/Actions/ActionButton.tsx](frontend/src/components/chat/Messages/Message/Buttons/Actions/ActionButton.tsx)
- [frontend/src/components/chat/StarterCategory.tsx](frontend/src/components/chat/StarterCategory.tsx)
- [frontend/src/components/chat/Starters.tsx](frontend/src/components/chat/Starters.tsx)
- [frontend/src/components/header/ApiKeys.tsx](frontend/src/components/header/ApiKeys.tsx)
- [frontend/src/components/header/NewChat.tsx](frontend/src/components/header/NewChat.tsx)
- [frontend/src/components/header/SidebarTrigger.tsx](frontend/src/components/header/SidebarTrigger.tsx)
- [frontend/src/components/header/UserNav.tsx](frontend/src/components/header/UserNav.tsx)
- [frontend/src/components/share/ShareDialog.tsx](frontend/src/components/share/ShareDialog.tsx)
- [frontend/src/pages/Env.tsx](frontend/src/pages/Env.tsx)
- [frontend/src/pages/Thread.tsx](frontend/src/pages/Thread.tsx)
- [frontend/tests/NewChat.spec.tsx](frontend/tests/NewChat.spec.tsx)
- [libs/react-client/src/utils/group.ts](libs/react-client/src/utils/group.ts)

</details>



This page details the frontend architecture, components, and data flow responsible for navigation, managing left sidebar thread history and search functionality, rendering the welcome screen with starters and categories, managing header components, and handling routed pages such as the chat thread view and environment variable configuration.

## Left Sidebar: Thread History and Search

The left sidebar provides users with access to their conversation history, thread management operations (sharing, deleting, renaming), and a command-palette style search mechanism.

### Thread History

The `ThreadHistory` component [frontend/src/components/LeftSidebar/ThreadHistory.tsx:23-175]() manages the fetching, rendering, and infinite scrolling of historical chat threads. It coordinates with Recoil state atoms and the `ChainlitContext` API client.

#### Data Flow and State Management

1. **Initial Fetch**: Upon mounting, `ThreadHistory` evaluates `threadHistoryState` [frontend/src/components/LeftSidebar/ThreadHistory.tsx:28]() and triggers `fetchThreads()` [frontend/src/components/LeftSidebar/ThreadHistory.tsx:140-144]() if no threads are loaded.
2. **Infinite Scroll**: The `handleScroll()` function [frontend/src/components/LeftSidebar/ThreadHistory.tsx:93-100]() calculates whether the container is near the bottom of the `SidebarContent`. When `shouldLoadMore` is triggered and `hasNextPage` is true, the next batch is fetched using `pageInfo.endCursor` [frontend/src/components/LeftSidebar/ThreadHistory.tsx:147-154]().
3. **Thread Reordering**: A `useEffect` hook [frontend/src/components/LeftSidebar/ThreadHistory.tsx:65-91]() monitors changes in message counts. When a new user message is sent in the active thread, its local timestamp in `threadHistoryState` is updated to push it to the top of the list.
4. **Duplicate Prevention**: Responses from `apiClient.listThreads()` [frontend/src/components/LeftSidebar/ThreadHistory.tsx:110-113]() are passed through `uniqBy(..., 'id')` [frontend/src/components/LeftSidebar/ThreadHistory.tsx:118]() to prevent entry duplication across cursor pagination boundaries.

```mermaid
graph TD
    subgraph "Code Entity Space"
        TH["ThreadHistory.tsx"]
        TL["ThreadList.tsx"]
        THState["threadHistoryState (Recoil)"]
        API["ChainlitContext (apiClient)"]
        
        TH -->|Calls fetchThreads| API
        API -->|Returns IThread[] & pageInfo| TH
        TH -->|Updates| THState
        THState -->|Renders items via| TL
        TL -->|Handles delete/share/rename| API
    end

    style TH fill:none,stroke:#333,stroke-width:2px
    style TL fill:none,stroke:#333,stroke-width:2px
    style THState fill:none,stroke:#333,stroke-width:2px
    style API fill:none,stroke:#333,stroke-width:2px
```
Title: Thread History Data Flow
Sources:
- [frontend/src/components/LeftSidebar/ThreadHistory.tsx:23-175]()
- [frontend/src/components/LeftSidebar/ThreadList.tsx:70-227]()

### Thread Search

The `SearchChats` component [frontend/src/components/LeftSidebar/Search.tsx:31-159]() renders an interactive search dialog using Shadcn UI's command primitives.

* **Trigger**: Bound to global keydown events checking for `Cmd+k` or `Ctrl+k` [frontend/src/components/LeftSidebar/Search.tsx:72-81](), as well as an explicit button trigger [frontend/src/components/LeftSidebar/Search.tsx:95-103]().
* **Debounced Execution**: Input values change `searchQuery`, which fires a debounced wrapper (`_.debounce`) [frontend/src/components/LeftSidebar/Search.tsx:42-59]() calling `apiClient.listThreads` with a search filter [frontend/src/components/LeftSidebar/Search.tsx:47-50]().
* **Date Grouping**: Results are grouped by calendar month and year via `_.groupBy` [frontend/src/components/LeftSidebar/Search.tsx:62-69]() and rendered inside `CommandGroup` components [frontend/src/components/LeftSidebar/Search.tsx:133-136]().

Sources:
- [frontend/src/components/LeftSidebar/Search.tsx:31-159]()

---

## Welcome Screen and Starters

When an active chat session is empty, Chainlit renders welcome elements including chat profile descriptions and interactive starter prompts.

### Starters Component

The `Starters` component [frontend/src/components/chat/Starters.tsx:13-78]() evaluates configuration parameters to display predefined prompts.

* **Data Resolution**: It retrieves configuration via `useConfig()` and active session info via `useChatSession()` [frontend/src/components/chat/Starters.tsx:4](). If a `chatProfile` is selected, it extracts profile-specific starters (`selectedChatProfile.starters`), falling back to global `config.starters` [frontend/src/components/chat/Starters.tsx:18-28]().
* **Starter Categories**: If `config.starterCategories` is defined, the component renders interactive category selection buttons (`StarterCategory`) [frontend/src/components/chat/Starters.tsx:32-55](). Clicking a category filters the visible `Starter` buttons [frontend/src/components/chat/Starters.tsx:56-62]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        SC["Starters.tsx"] -->|Reads config & session| UC["useConfig() / useChatSession()"]
        SC -->|Checks categories| CAT["StarterCategory.tsx"]
        CAT -->|Filters list| ST["Starter.tsx"]
        ST -->|Triggers message dispatch| CI["Chat Input"]
    end

    style SC fill:none,stroke:#333,stroke-width:2px
    style CAT fill:none,stroke:#333,stroke-width:2px
    style ST fill:none,stroke:#333,stroke-width:2px
    style CI fill:none,stroke:#333,stroke-width:2px
```
Title: Starters Resolution and Rendering Flow
Sources:
- [frontend/src/components/chat/Starters.tsx:13-78]()
- [frontend/src/components/chat/StarterCategory.tsx:11-26]()

Sources:
- [frontend/src/components/chat/Starters.tsx:13-78]()
- [frontend/src/components/chat/StarterCategory.tsx:11-26]()

---

## Header Components

The application header houses navigation controls, user authentication menus, and utility triggers.

### New Chat Button

The `NewChatButton` component [frontend/src/components/header/NewChat.tsx:75-130]() controls resetting conversation sessions.

* **Confirmation Dialog**: Unless `config.ui.confirm_new_chat` is set to `false`, clicking the button opens `NewChatDialog` [frontend/src/components/header/NewChat.tsx:80-86]().
* **Action Handling**: Upon confirmation, `useChatInteract().clear()` is invoked, and the router navigates back to root (`/`) [frontend/src/components/header/NewChat.tsx:92-100]().

Sources:
- [frontend/src/components/header/NewChat.tsx:75-130]()
- [frontend/tests/NewChat.spec.tsx:1-112]()

---

## Routed Pages

Chainlit leverages `react-router-dom` to map specific URLs to structural layouts and views.

### Thread Page (`/thread/:id`)

The `ThreadPage` component [frontend/src/pages/Thread.tsx:18-64]() manages historical thread inspection and resumption.

* **Parameter Extraction**: Extracts the thread identifier using `useParams()` [frontend/src/pages/Thread.tsx:19]() and updates `currentThreadId` in `threadHistoryState` [frontend/src/pages/Thread.tsx:29-34]().
* **Route Branching**: 
  * If the path begins with `/share/`, it renders a `ReadOnlyThread` [frontend/src/pages/Thread.tsx:36-41]().
  * If `config.threadResumable` is enabled and it is not the active thread, it loads `AutoResumeThread` [frontend/src/pages/Thread.tsx:42-44](). Otherwise, it mounts the `Chat` component [frontend/src/pages/Thread.tsx:45-53]().

### Environment Variables Page (`/env`)

The `Env` component [frontend/src/pages/Env.tsx:21-114]() renders a dynamic form for collecting runtime user environment variables specified by backend configurations.

* **Dynamic Schema Generation**: Utilizes `react-hook-form` and `zod` schema resolvers (`zodResolver`) constructed dynamically from `config.userEnv` keys [frontend/src/pages/Env.tsx:27, 35-52]().
* **Persistence**: Saved values are committed to browser `localStorage` under `userEnv` and pushed into `userEnvState` Recoil atom before navigating to `/` [frontend/src/pages/Env.tsx:54-58]().

Sources:
- [frontend/src/pages/Thread.tsx:18-64]()
- [frontend/src/pages/Env.tsx:21-114]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/chainlit_data_layer.py](backend/chainlit/data/chainlit_data_layer.py)
- [backend/chainlit/data/sql_alchemy.py](backend/chainlit/data/sql_alchemy.py)
- [backend/tests/data/conftest.py](backend/tests/data/conftest.py)
- [backend/tests/data/test_chainlit_data_layer.py](backend/tests/data/test_chainlit_data_layer.py)
- [backend/tests/data/test_sql_alchemy.py](backend/tests/data/test_sql_alchemy.py)

</details>



The Data Layer provides persistent storage and retrieval capabilities for Chainlit applications, abstracting over multiple storage backends including SQL databases, NoSQL databases, and cloud storage providers. This layer handles user sessions, conversation threads, message steps, file elements, and user feedback with a pluggable system.

For implementation details and deep dives, see the child pages:
- [Data Layer Abstraction](#6.1) — BaseDataLayer interface, @queue_until_user_message, and the data layer factory
- [Database Implementations](#6.2) — ChainlitDataLayer, SQLAlchemyDataLayer, DynamoDBDataLayer, LiteralDataLayer
- [Storage Providers](#6.3) — BaseStorageClient, S3/GCS/Azure clients, and signed URLs
- [Data Model](#6.4) — Entity relationship model: User, Thread, Step, Element, Feedback schema

## Architecture Overview

The data layer follows a provider pattern with a common interface defined in `BaseDataLayer` [backend/chainlit/data/base.py:20-21]() and multiple backend implementations. The global data layer instance is initialized via `get_data_layer()` [backend/chainlit/data/__init__.py:14-111](), which detects configuration from environment variables like `DATABASE_URL` or `LITERAL_API_KEY`.

The system bridges natural language conversation flows to concrete code entities and database connectors through specific classes:

Title: DataLayerArchitectureAndEntityFlow
```mermaid
graph TB
    subgraph ApplicationAndContext
        Session["WebsocketSession"]
        Context["ChainlitContext"]
        Emitter["ChainlitEmitter"]
    end
    
    subgraph DataLayerAbstraction
        BaseDataLayer["BaseDataLayer"]
        Factory["get_data_layer()"]
    end
    
    subgraph ConcreteImplementations
        CPG["ChainlitDataLayer"]
        SQLA["SQLAlchemyDataLayer"]
        DDB["DynamoDBDataLayer"]
        LAI["LiteralDataLayer"]
    end
    
    subgraph StorageAndPersistence
        DB["DATABASE_URL"]
        Storage["BaseStorageClient"]
    end
    
    Session --> Factory
    Context --> BaseDataLayer
    Emitter --> BaseDataLayer
    
    Factory --> BaseDataLayer
    BaseDataLayer <|-- CPG
    BaseDataLayer <|-- SQLA
    BaseDataLayer <|-- DDB
    BaseDataLayer <|-- LAI
    
    CPG --> DB
    SQLA --> DB
    DDB --> DB
    
    CPG --> Storage
    SQLA --> Storage
    DDB --> Storage
```

Sources: [backend/chainlit/data/base.py:20-111](), [backend/chainlit/data/__init__.py:14-111](), [backend/chainlit/data/chainlit_data_layer.py:40-50](), [backend/chainlit/data/sql_alchemy.py:37-46]()

## Base Interface and Core Operations

The `BaseDataLayer` abstract class defines the standard interface for all persistence operations. It ensures that the rest of the framework can interact with data without knowing the underlying storage technology.

Title: DataLayerApiToCodeEntitiesMapping
```mermaid
graph LR
    subgraph CodeEntities
        User["PersistedUser"]
        Thread["ThreadDict"]
        Step["StepDict"]
        Element["ElementDict"]
        Feedback["Feedback"]
    end

    subgraph BaseDataLayerAPI
        U_Ops["get_user() / create_user()"]
        T_Ops["get_thread() / update_thread() / list_threads()"]
        S_Ops["create_step() / update_step() / delete_step()"]
        E_Ops["create_element() / get_element()"]
        F_Ops["upsert_feedback() / delete_feedback()"]
    end

    U_Ops -.-> User
    T_Ops -.-> Thread
    S_Ops -.-> Step
    E_Ops -.-> Element
    F_Ops -.-> Feedback
```

| Category | Key Methods | Purpose |
| :--- | :--- | :--- |
| **Users** | `get_user`, `create_user` | Persist and retrieve `PersistedUser` objects [backend/chainlit/user.py:24-30]() |
| **Threads** | `get_thread`, `update_thread`, `list_threads` | Manage the conversation container [backend/chainlit/data/base.py:85-103]() |
| **Steps** | `create_step`, `update_step`, `delete_step` | Handle the lifecycle of `StepDict` (messages/logs) [backend/chainlit/data/base.py:61-74]() |
| **Elements** | `create_element`, `get_element` | Store file attachments and media [backend/chainlit/data/base.py:45-54]() |
| **Feedback** | `upsert_feedback`, `delete_feedback` | Manage user ratings and comments [backend/chainlit/data/base.py:31-43]() |

For details on the abstraction and factory, see [Data Layer Abstraction](#6.1).

Sources: [backend/chainlit/user.py:24-30](), [backend/chainlit/data/base.py:31-103]()

## Persistence Lifecycle

Chainlit employs a unique "Queue-Until-User-Message" pattern. Operations that create data (like steps or elements) are often decorated with `@queue_until_user_message()` [backend/chainlit/data/utils.py:11-12]().

1.  **Session Start**: User connects via WebSocket.
2.  **Early Interaction**: The bot might generate steps or elements before the user speaks (e.g., in `on_chat_start`).
3.  **Queuing**: These operations are held in a local queue to avoid polluting the database with abandoned sessions where a user never interacts.
4.  **First Message**: Once the user sends their first message, the queue is flushed to the configured `BaseDataLayer` [backend/chainlit/data/utils.py:19-29]().

Sources: [backend/chainlit/data/base.py:45-73](), [backend/chainlit/data/utils.py:11-29](), [backend/chainlit/data/chainlit_data_layer.py:154-155]()

## Implementation Varieties

Chainlit supports several built-in implementations:

*   **ChainlitDataLayer**: Uses `asyncpg` for high-performance direct PostgreSQL access [backend/chainlit/data/chainlit_data_layer.py:40-49](). This implementation handles database queries directly using `execute_query` [backend/chainlit/data/chainlit_data_layer.py:59-76]().
*   **SQLAlchemyDataLayer**: A flexible SQL backend supporting multiple dialects like SQLite and PostgreSQL via `AsyncEngine` [backend/chainlit/data/sql_alchemy.py:37-60](). It uses `execute_sql` for database interactions [backend/chainlit/data/sql_alchemy.py:78-103]().
*   **DynamoDBDataLayer**: A NoSQL implementation for AWS environments.
*   **LiteralDataLayer**: (Deprecated) Integration with the Literal AI platform [backend/chainlit/data/literalai.py:43-52]().

For deep dives into these backends, see [Database Implementations](#6.2).

Sources: [backend/chainlit/data/chainlit_data_layer.py:40-76](), [backend/chainlit/data/sql_alchemy.py:37-103]()

## Storage and Files

While databases store metadata (IDs, timestamps, names), actual file bytes (images, PDFs) are handled by `BaseStorageClient` implementations.

*   **S3StorageClient**: AWS S3 integration [backend/chainlit/data/__init__.py:67-75]().
*   **GCSStorageClient**: Google Cloud Storage integration [backend/chainlit/data/__init__.py:77-84]().
*   **AzureBlobStorageClient**: Azure Blob Storage integration [backend/chainlit/data/__init__.py:86-94]().

When an `Element` is created, the data layer uploads the file to the storage provider and saves the resulting `url` or `objectKey` in the database [backend/chainlit/data/chainlit_data_layer.py:180-205](). Elements can be initialized from a `path`, `content` (bytes/str), or an existing `url` [backend/chainlit/element.py:104-105]().

For details, see [Storage Providers](#6.3).

Sources: [backend/chainlit/data/__init__.py:67-94](), [backend/chainlit/data/chainlit_data_layer.py:180-205](), [backend/chainlit/element.py:104-105]()

## Data Schema

The system operates on five primary entities:
1.  **User**: Authentication and identity, stored as `PersistedUser` [backend/chainlit/user.py:24-30]().
2.  **Thread**: A conversation session containing steps and elements [backend/chainlit/types.py:21-22]().
3.  **Step**: An individual message, tool call, or logic step, represented by `StepDict` [backend/chainlit/step.py:14-15]().
4.  **Element**: A file attachment (Image, PDF, etc.) represented by `ElementDict` [backend/chainlit/element.py:49-66]().
5.  **Feedback**: User-provided ratings (upvote/downvote) and comments [backend/chainlit/types.py:15-17]().

For the full schema and relationships, see [Data Model](#6.4).

Sources: [backend/chainlit/user.py:24-30](), [backend/chainlit/types.py:15-22](), [backend/chainlit/step.py:14-15](), [backend/chainlit/element.py:49-66]()

---

# Page: Data Layer Abstraction

# Data Layer Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/data/base.py](backend/chainlit/data/base.py)
- [backend/chainlit/data/dynamodb.py](backend/chainlit/data/dynamodb.py)
- [backend/chainlit/data/literalai.py](backend/chainlit/data/literalai.py)
- [backend/chainlit/data/utils.py](backend/chainlit/data/utils.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [backend/tests/data/test_literalai.py](backend/tests/data/test_literalai.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



The data layer abstraction provides a pluggable persistence interface for Chainlit applications, enabling storage of threads, messages, user data, elements, and feedback across different database backends. The abstraction is built around the `BaseDataLayer` abstract base class, which defines the interface that all implementations must provide.

This design allows applications to switch between storage backends (PostgreSQL, SQLite, DynamoDB, cloud services) by changing configuration without modifying application code.

**Sources:** [backend/chainlit/data/base.py:20-112]()

## Core Architecture

The data layer abstraction is defined by `BaseDataLayer` in [backend/chainlit/data/base.py:20-112](). All concrete implementations must inherit from this abstract base class and implement its abstract methods.

**Architecture Diagram: Data Layer Abstraction**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        WebsocketSession["WebsocketSession<br/>session.py"]
        ChainlitContext["ChainlitContext<br/>context.py"]
        DataLayerDecorator["@cl.data_layer<br/>decorator"]
    end
    
    subgraph "AbstractionInterface"
        BaseDataLayer["BaseDataLayer<br/>data/base.py"]
        QueueDecorator["@queue_until_user_message<br/>data/utils.py"]
    end
    
    subgraph "Implementations"
        ChainlitDataLayer["ChainlitDataLayer<br/>asyncpg + PostgreSQL"]
        SQLAlchemyDataLayer["SQLAlchemyDataLayer<br/>PostgreSQL/SQLite ORM"]
        DynamoDBDataLayer["DynamoDBDataLayer<br/>boto3 + DynamoDB"]
        LiteralDataLayer["LiteralDataLayer<br/>AsyncLiteralClient<br/>(DEPRECATED)"]
    end
    
    subgraph "StorageLayer"
        BaseStorageClient["BaseStorageClient<br/>storage_clients/base.py"]
        S3StorageClient["S3StorageClient<br/>boto3"]
        GCSStorageClient["GCSStorageClient<br/>google-cloud-storage"]
        AzureBlobStorageClient["AzureBlobStorageClient<br/>azure-storage-blob"]
    end
    
    WebsocketSession --> BaseDataLayer
    ChainlitContext --> BaseDataLayer
    DataLayerDecorator --> BaseDataLayer
    
    BaseDataLayer --> QueueDecorator
    BaseDataLayer --> ChainlitDataLayer
    BaseDataLayer --> SQLAlchemyDataLayer
    BaseDataLayer --> DynamoDBDataLayer
    BaseDataLayer --> LiteralDataLayer
    
    ChainlitDataLayer --> BaseStorageClient
    SQLAlchemyDataLayer --> BaseStorageClient
    DynamoDBDataLayer --> BaseStorageClient
    
    BaseStorageClient --> S3StorageClient
    BaseStorageClient --> GCSStorageClient
    BaseStorageClient --> AzureBlobStorageClient
```

**Sources:** [backend/chainlit/data/base.py:20-112](), [backend/chainlit/data/dynamodb.py:43-60](), [backend/chainlit/data/literalai.py:55-107](), [backend/chainlit/data/__init__.py:14-111]()

## Data Entity Model

The data layer manages core entity types that represent the complete state of a conversational AI session.

```mermaid
graph TB
    subgraph "CoreEntities"
        User["User / PersistedUser<br/>user.py"]
        Thread["ThreadDict<br/>types.py"]
        Step["StepDict<br/>step.py"] 
        Element["Element / ElementDict<br/>element.py"]
        Feedback["Feedback<br/>types.py"]
    end
    
    subgraph "Relationships"
        User --> Thread
        Thread --> Step
        Step --> Element
        Step --> Feedback
        Thread --> Element
    end
    
    subgraph "BaseDataLayerOperations"
        Create["create_user<br/>create_step<br/>create_element"]
        Read["get_user<br/>get_thread<br/>get_element"] 
        Update["update_thread<br/>update_step<br/>upsert_feedback"]
        Delete["delete_thread<br/>delete_step<br/>delete_feedback"]
        List["list_threads"]
    end
    
    User -.-> Create
    Thread -.-> Read
    Step -.-> Create
    Element -.-> Create
    Feedback -.-> Update
```

**Sources:** [backend/chainlit/data/base.py:24-107](), [backend/chainlit/message.py:31-48](), [backend/chainlit/step.py:45-70](), [libs/react-client/src/types/step.ts:15-37]()

## BaseDataLayer Interface

The `BaseDataLayer` abstract base class defines the contract for persistence [backend/chainlit/data/base.py:20-112](). Each method is marked with `@abstractmethod` and must be implemented by concrete subclasses.

| Method | Signature | Queued | Purpose |
|---|---|---|---|
| `get_user()` | `async def get_user(identifier: str) -> Optional[PersistedUser]` | No | Retrieve user by identifier [backend/chainlit/data/base.py:24-25]() |
| `create_user()` | `async def create_user(user: User) -> Optional[PersistedUser]` | No | Create or update user record [backend/chainlit/data/base.py:27-29]() |
| `get_thread()` | `async def get_thread(thread_id: str) -> Optional[ThreadDict]` | No | Fetch complete thread with steps and elements [backend/chainlit/data/base.py:91-92]() |
| `update_thread()` | `async def update_thread(thread_id, name, user_id, metadata, tags)` | No | Update thread metadata [backend/chainlit/data/base.py:95-103]() |
| `delete_thread()` | `async def delete_thread(thread_id: str)` | No | Delete thread and all related data [backend/chainlit/data/base.py:81-82]() |
| `list_threads()` | `async def list_threads(pagination, filters) -> PaginatedResponse` | No | List threads with pagination and filters [backend/chainlit/data/base.py:85-88]() |
| `get_thread_author()` | `async def get_thread_author(thread_id: str) -> str` | No | Get thread owner identifier for ACL [backend/chainlit/data/base.py:77-78]() |
| `create_step()` | `async def create_step(step_dict: StepDict)` | Yes | Persist step (message/action) [backend/chainlit/data/base.py:63-64]() |
| `update_step()` | `async def update_step(step_dict: StepDict)` | Yes | Update existing step [backend/chainlit/data/base.py:67-69]() |
| `delete_step()` | `async def delete_step(step_id: str)` | Yes | Remove step from storage [backend/chainlit/data/base.py:72-74]() |
| `create_element()` | `async def create_element(element: Element)` | Yes | Upload file and persist metadata [backend/chainlit/data/base.py:46-48]() |
| `get_element()` | `async def get_element(thread_id, element_id) -> Optional[ElementDict]` | No | Retrieve element metadata [backend/chainlit/data/base.py:51-54]() |
| `delete_element()` | `async def delete_element(element_id, thread_id)` | Yes | Delete element and file [backend/chainlit/data/base.py:56-59]() |
| `upsert_feedback()` | `async def upsert_feedback(feedback: Feedback) -> str` | No | Create or update user feedback [backend/chainlit/data/base.py:39-43]() |
| `delete_feedback()` | `async def delete_feedback(feedback_id: str) -> bool` | No | Remove feedback record [backend/chainlit/data/base.py:31-36]() |
| `get_favorite_steps()`| `async def get_favorite_steps(user_id: str) -> List[StepDict]` | No | Get steps marked as favorites [backend/chainlit/data/base.py:114-115]() |

Methods marked "Yes" in the "Queued" column are decorated with `@queue_until_user_message()` in the base class definition, meaning operations are deferred until the first user message arrives.

**Sources:** [backend/chainlit/data/base.py:20-112]()

## Operation Queuing System

The `@queue_until_user_message()` decorator implements atomic persistence by deferring write operations until the first user message arrives [backend/chainlit/data/utils.py:8-29](). This prevents partial state from being persisted if a user connects but never sends a message.

**Queue Mechanism Diagram**

```mermaid
graph TB
    subgraph "DecoratorLogic"
        QueueDecorator["@queue_until_user_message()<br/>data/utils.py"]
        CheckInteraction["Check context.session.has_first_interaction"]
    end
    
    subgraph "ExecutionPath"
        QueueOperation["Add to context.session.thread_queues"]
        ExecuteImmediately["Execute BaseDataLayer method"]
    end
    
    subgraph "Trigger"
        FirstMessage["First User Message Received"]
        FlushQueue["Flush thread_queues"]
    end
    
    QueueDecorator --> CheckInteraction
    CheckInteraction -->|False| QueueOperation
    CheckInteraction -->|True| ExecuteImmediately
    FirstMessage --> FlushQueue
    FlushQueue --> ExecuteImmediately
```

The decorator checks `context.session.has_first_interaction`. If `False`, operations are appended to `context.session.thread_queues`. When the first user message is processed, all queued operations are executed in order.

**Sources:** [backend/chainlit/data/utils.py:8-29](), [backend/chainlit/data/base.py:45-74]()

## Implementation Patterns

### DynamoDBDataLayer (NoSQL)

The `DynamoDBDataLayer` uses AWS DynamoDB with a single-table design pattern [backend/chainlit/data/dynamodb.py:43-60](). It uses composite keys (`PK` and `SK`) to store different entity types in the same table.

**DynamoDB Schema Mapping**

| Entity | Partition Key (PK) | Sort Key (SK) |
|---|---|---|
| **User** | `USER#{identifier}` | `USER` [backend/chainlit/data/dynamodb.py:131-132]() |
| **Thread** | `THREAD#{thread_id}` | `THREAD` [backend/chainlit/data/dynamodb.py:186-187]() |
| **Step** | `THREAD#{thread_id}` | `STEP#{step_id}` [backend/chainlit/data/dynamodb.py:186-187]() |

The implementation automatically converts `float` to `Decimal` during serialization via `_serialize_item` and `Decimal` back to `float` during deserialization via `_deserialize_item` to satisfy DynamoDB requirements [backend/chainlit/data/dynamodb.py:67-97]().

**Sources:** [backend/chainlit/data/dynamodb.py:43-97](), [backend/chainlit/data/dynamodb.py:125-217]()

### LiteralDataLayer (Deprecated)

The `LiteralDataLayer` integrates with the LiteralAI platform [backend/chainlit/data/literalai.py:43-52](). **This implementation is deprecated and will be removed on October 31st, 2025 [backend/chainlit/data/literalai.py:43-52]().** It uses `LiteralToChainlitConverter` to map between LiteralAI objects (like `LiteralStep`, `LiteralThread`) and Chainlit types [backend/chainlit/data/literalai.py:55-107]().

**Sources:** [backend/chainlit/data/literalai.py:43-52](), [backend/chainlit/data/literalai.py:55-107]()

## Data Layer Factory

The `get_data_layer()` function in [backend/chainlit/data/__init__.py:14-111]() acts as a factory. It determines which implementation to use based on configuration and environment variables:

1.  **Manual Configuration**: If `@cl.data_layer` is used, it calls the decorated function [backend/chainlit/data/__init__.py:29-31]().
2.  **Environment Variables**:
    *   If `DATABASE_URL` is present, it initializes `ChainlitDataLayer` (asyncpg) [backend/chainlit/data/__init__.py:32-34]().
    *   It also checks for storage provider credentials (S3, GCS, Azure) to initialize the appropriate `storage_client` [backend/chainlit/data/__init__.py:40-95]().
    *   If `LITERAL_API_KEY` is present, it initializes `LiteralDataLayer` [backend/chainlit/data/__init__.py:99-107]().

**Sources:** [backend/chainlit/data/__init__.py:14-111]()

---

# Page: Database Implementations

# Database Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/base.py](backend/chainlit/data/base.py)
- [backend/chainlit/data/chainlit_data_layer.py](backend/chainlit/data/chainlit_data_layer.py)
- [backend/chainlit/data/dynamodb.py](backend/chainlit/data/dynamodb.py)
- [backend/chainlit/data/literalai.py](backend/chainlit/data/literalai.py)
- [backend/chainlit/data/sql_alchemy.py](backend/chainlit/data/sql_alchemy.py)
- [backend/chainlit/data/utils.py](backend/chainlit/data/utils.py)
- [backend/tests/data/conftest.py](backend/tests/data/conftest.py)
- [backend/tests/data/test_chainlit_data_layer.py](backend/tests/data/test_chainlit_data_layer.py)
- [backend/tests/data/test_literalai.py](backend/tests/data/test_literalai.py)
- [backend/tests/data/test_sql_alchemy.py](backend/tests/data/test_sql_alchemy.py)
- [cypress/e2e/custom_data_layer/sql_alchemy.py](cypress/e2e/custom_data_layer/sql_alchemy.py)

</details>



This document describes the concrete implementations of the `BaseDataLayer` interface provided by Chainlit. Each implementation provides persistent storage for conversation threads, steps, elements, users, and feedback using different database technologies.

For the abstract interface definition and the `@queue_until_user_message` decorator, see [6.1 Data Layer Abstraction](). For storage of binary file data (images, PDFs, etc.), see [6.3 Storage Providers](). For the entity relationship model, see [6.4 Data Model]().

## Overview

Chainlit provides four data layer implementations, each optimized for different deployment scenarios:

| Implementation | Technology | Best For | Production Ready | Status |
|---|---|---|---|---|
| `ChainlitDataLayer` | asyncpg + PostgreSQL | High-performance PostgreSQL deployments | ✅ Yes | Active |
| `SQLAlchemyDataLayer` | SQLAlchemy (PostgreSQL/SQLite) | Development, flexible deployments | ✅ Yes | Active |
| `DynamoDBDataLayer` | AWS DynamoDB | Serverless AWS architectures | ✅ Yes | Active |
| `LiteralDataLayer` | Literal AI API | Managed cloud service | ⚠️ Legacy | Deprecated (EOL: Oct 2025) |

All implementations:
- Extend `BaseDataLayer` abstract class [backend/chainlit/data/base.py:20-20]()
- Support the `@queue_until_user_message()` decorator for atomic operations [backend/chainlit/data/utils.py:8-29]()
- Can be paired with any storage provider for binary file data [backend/chainlit/data/base.py:10-10]()
- Are fully async using `asyncio`

Sources: [backend/chainlit/data/chainlit_data_layer.py:40-40](), [backend/chainlit/data/sql_alchemy.py:37-37](), [backend/chainlit/data/dynamodb.py:43-43](), [backend/chainlit/data/literalai.py:55-55]()

## Implementation Architecture

```mermaid
classDiagram
    class BaseDataLayer {
        <<abstract>>
        +get_user(identifier)
        +create_user(user)
        +create_element(element)*
        +create_step(step_dict)*
        +update_step(step_dict)*
        +delete_step(step_id)*
        +get_thread(thread_id)
        +update_thread(...)
        +delete_thread(thread_id)
        +list_threads(pagination, filters)
        +upsert_feedback(feedback)
        +close()
    }
    
    class ChainlitDataLayer {
        -pool: asyncpg.Pool
        -database_url: str
        -storage_client: BaseStorageClient
        +execute_query(query, params)
        +connect()
    }
    
    class SQLAlchemyDataLayer {
        -engine: AsyncEngine
        -async_session: sessionmaker
        -storage_provider: BaseStorageClient
        +execute_sql(query, parameters)
        +clean_result(obj)
    }
    
    class DynamoDBDataLayer {
        -client: DynamoDBClient
        -table_name: str
        -storage_provider: BaseStorageClient
        -_type_serializer: TypeSerializer
        -_type_deserializer: TypeDeserializer
        +_serialize_item(item)
        +_deserialize_item(item)
        +_update_item(key, updates)
    }
    
    class LiteralDataLayer {
        -client: AsyncLiteralClient
        +safely_send_steps(steps)
    }
    
    BaseDataLayer <|-- ChainlitDataLayer
    BaseDataLayer <|-- SQLAlchemyDataLayer
    BaseDataLayer <|-- DynamoDBDataLayer
    BaseDataLayer <|-- LiteralDataLayer
    
    ChainlitDataLayer --> "0..1" BaseStorageClient
    SQLAlchemyDataLayer --> "0..1" BaseStorageClient
    DynamoDBDataLayer --> "0..1" BaseStorageClient
    
    note for ChainlitDataLayer "Direct asyncpg\nConnection Pool"
    note for SQLAlchemyDataLayer "ORM with\nPostgreSQL/SQLite"
    note for DynamoDBDataLayer "NoSQL with\nSingle Table Design"
    note for LiteralDataLayer "DEPRECATED\nCloud API"
```

**Diagram:** Class hierarchy showing all data layer implementations extending `BaseDataLayer`. Methods marked with `*` use the `@queue_until_user_message()` decorator.

Sources: [backend/chainlit/data/base.py:20-112](), [backend/chainlit/data/chainlit_data_layer.py:40-50](), [backend/chainlit/data/sql_alchemy.py:37-73](), [backend/chainlit/data/dynamodb.py:43-63](), [backend/chainlit/data/literalai.py:55-55]()

## ChainlitDataLayer (asyncpg)

The `ChainlitDataLayer` implementation uses `asyncpg` for direct, high-performance asynchronous access to PostgreSQL. This is the recommended implementation for production PostgreSQL deployments.

### Architecture

```mermaid
graph TB
    subgraph "ChainlitDataLayer"
        DataLayer["ChainlitDataLayer<br/>(chainlit_data_layer.py)"]
        Pool["asyncpg.Pool<br/>Connection Pool"]
        ExecuteQuery["execute_query()<br/>Query Execution"]
    end
    
    subgraph "Database Schema"
        UserTable[("User Table")]
        ThreadTable[("Thread Table")]
        StepTable[("Step Table")]
        ElementTable[("Element Table")]
        FeedbackTable[("Feedback Table")]
    end
    
    subgraph "Storage Layer"
        StorageClient["BaseStorageClient<br/>(optional)"]
        S3["S3/GCS/Azure"]
    end
    
    DataLayer --> Pool
    DataLayer --> StorageClient
    Pool --> ExecuteQuery
    ExecuteQuery --> UserTable
    ExecuteQuery --> ThreadTable
    ExecuteQuery --> StepTable
    ExecuteQuery --> ElementTable
    ExecuteQuery --> FeedbackTable
    StorageClient --> S3
    
    ElementTable -.->|"objectKey reference"| S3
```

**Diagram:** ChainlitDataLayer architecture showing connection pooling and separation between database and blob storage.

Sources: [backend/chainlit/data/chainlit_data_layer.py:40-84]()

### Key Features

**Connection Management:**
- Uses `asyncpg.create_pool()` for efficient connection pooling [backend/chainlit/data/chainlit_data_layer.py:54-54]()
- Automatic connection recovery on `ConnectionDoesNotExistError` or `InterfaceError` [backend/chainlit/data/chainlit_data_layer.py:76-83]()
- Cleanup handling via `cleanup()` and `close()` methods.

**Query Execution:**
All database operations go through `execute_query()`, which:
- Acquires connections from the pool [backend/chainlit/data/chainlit_data_layer.py:66-66]()
- Executes parameterized queries to prevent SQL injection [backend/chainlit/data/chainlit_data_layer.py:69-71]()
- Returns results as a list of dictionaries [backend/chainlit/data/chainlit_data_layer.py:72-72]()

**Element Persistence:**
The `create_element()` method demonstrates the two-phase persistence pattern:
1. **Upload to storage:** If `storage_client` is configured, uploads file content to blob storage [backend/chainlit/data/chainlit_data_layer.py:181-222]()
2. **Persist metadata:** Stores element metadata in PostgreSQL with an `objectKey` reference [backend/chainlit/data/chainlit_data_layer.py:224-258]()

For GCS storage, it handles specific logic for `content_disposition` due to library limitations [backend/chainlit/data/chainlit_data_layer.py:198-212]().

Sources: [backend/chainlit/data/chainlit_data_layer.py:52-84](), [backend/chainlit/data/chainlit_data_layer.py:155-258]()

## SQLAlchemyDataLayer

The `SQLAlchemyDataLayer` uses SQLAlchemy's async ORM capabilities, providing flexibility to work with both PostgreSQL and SQLite.

### Architecture

```mermaid
graph TB
    subgraph "SQLAlchemyDataLayer"
        DataLayer["SQLAlchemyDataLayer<br/>(sql_alchemy.py)"]
        Engine["AsyncEngine<br/>create_async_engine()"]
        SessionMaker["sessionmaker<br/>AsyncSession"]
        ExecuteSQL["execute_sql()<br/>Query Execution"]
    end
    
    subgraph "Database Support"
        PostgreSQL[("PostgreSQL<br/>postgresql+asyncpg://")]
        SQLite[("SQLite<br/>sqlite+aiosqlite://")]
    end
    
    subgraph "Query Processing"
        TextQuery["text()<br/>Parameterized Query"]
        ResultMapping["Row Mapping<br/>row._mapping"]
        CleanResult["clean_result()<br/>UUID → str conversion"]
    end
    
    DataLayer --> Engine
    DataLayer --> SessionMaker
    SessionMaker --> ExecuteSQL
    Engine --> PostgreSQL
    Engine --> SQLite
    ExecuteSQL --> TextQuery
    TextQuery --> ResultMapping
    ResultMapping --> CleanResult
```

**Diagram:** SQLAlchemyDataLayer architecture showing dual database support and query processing pipeline.

Sources: [backend/chainlit/data/sql_alchemy.py:37-104]()

### Key Features

**Database Engine Configuration:**
Supports connection parameters including SSL context creation [backend/chainlit/data/sql_alchemy.py:52-57](). It uses `create_async_engine` and `sessionmaker` for transaction management [backend/chainlit/data/sql_alchemy.py:58-63]().

**Query Execution Pattern:**
Uses SQLAlchemy's `text()` for parameterized queries with transaction management [backend/chainlit/data/sql_alchemy.py:78-103](). It explicitly handles commits and rollbacks on error.

**Result Cleaning:**
The `clean_result()` method recursively converts UUIDs to strings for JSON serialization compatibility, especially important for cross-database consistency [backend/chainlit/data/sql_alchemy.py:108-116]().

**JSON Metadata Handling:**
SQLite returns JSON columns as strings, requiring explicit parsing when retrieving user or thread metadata [backend/chainlit/data/sql_alchemy.py:128-133]().

Sources: [backend/chainlit/data/sql_alchemy.py:38-73](), [backend/chainlit/data/sql_alchemy.py:78-116](), [backend/chainlit/data/sql_alchemy.py:128-133]()

## DynamoDBDataLayer

The `DynamoDBDataLayer` implements a NoSQL approach using AWS DynamoDB with a single-table design pattern.

### Single Table Design

```mermaid
graph TB
    subgraph "DynamoDB Table Structure"
        Table["Single Table<br/>(table_name)"]
        
        subgraph "Partition Key Patterns"
            UserPK["PK: USER#{identifier}<br/>SK: USER"]
            ThreadPK["PK: THREAD#{thread_id}<br/>SK: THREAD"]
            StepPK["PK: THREAD#{thread_id}<br/>SK: STEP#{step_id}"]
            ElementPK["PK: THREAD#{thread_id}<br/>SK: ELEMENT#{element_id}"]
        end
        
        subgraph "Global Secondary Index"
            GSI["UserThread Index<br/>PK: USER#{user_id}<br/>SK: TS#{timestamp}"]
        end
    end
    
    Table --> UserPK
    Table --> ThreadPK
    Table --> StepPK
    Table --> ElementPK
    Table --> GSI
```

**Diagram:** DynamoDB single-table design with partition key patterns and GSI for thread listing.

Sources: [backend/chainlit/data/dynamodb.py:125-174](), [backend/chainlit/data/dynamodb.py:455-509]()

### Key Features

**Type Serialization:**
DynamoDB requires special handling for Python types. The layer uses `TypeSerializer` and `TypeDeserializer` [backend/chainlit/data/dynamodb.py:61-62](). It specifically converts `float` to `Decimal` during serialization to satisfy DynamoDB requirements [backend/chainlit/data/dynamodb.py:67-81]().

**Feedback Storage:**
In the DynamoDB implementation, feedback is stored directly as an attribute on the Step item using `UpdateExpression` [backend/chainlit/data/dynamodb.py:208-222]().

**Batch Deletion:**
Thread deletion requires a two-step process: querying all items associated with the thread partition key, then performing a `batch_write_item` to delete them in chunks of 25 [backend/chainlit/data/dynamodb.py:410-453]().

Sources: [backend/chainlit/data/dynamodb.py:67-97](), [backend/chainlit/data/dynamodb.py:208-222](), [backend/chainlit/data/dynamodb.py:410-453]()

## LiteralDataLayer (Deprecated)

The `LiteralDataLayer` integrates with Literal AI. **This implementation is deprecated and will be shut down on October 31, 2025.** [backend/chainlit/data/literalai.py:43-52]()

### Architecture

```mermaid
graph LR
    subgraph "Chainlit Application"
        App["Application Code"]
        DataLayer["LiteralDataLayer"]
        Converter["LiteralToChainlitConverter"]
    end
    
    subgraph "Literal AI Cloud"
        API["Literal AI API<br/>(AsyncLiteralClient)"]
        Storage["Cloud Storage"]
        Database[("Cloud Database")]
    end
    
    App --> DataLayer
    DataLayer --> Converter
    DataLayer --> API
    API --> Storage
    API --> Database
```

**Diagram:** LiteralDataLayer architecture showing cloud API integration and type conversion.

Sources: [backend/chainlit/data/literalai.py:43-52](), [backend/chainlit/data/literalai.py:220-226]()

### Type Conversion

The `LiteralToChainlitConverter` class [backend/chainlit/data/literalai.py:55-218]() handles the translation between Literal AI's internal models and Chainlit's dictionaries. This includes converting `LiteralStep` to `StepDict` [backend/chainlit/data/literalai.py:75-114]() and `LiteralAttachment` to `Element` objects [backend/chainlit/data/literalai.py:139-168]().

### Error Handling

The layer implements `safely_send_steps` which wraps API calls in try-except blocks to log `HTTPStatusError` or `RequestError` without crashing the application flow [backend/chainlit/data/literalai.py:295-302]().

Sources: [backend/chainlit/data/literalai.py:55-218](), [backend/chainlit/data/literalai.py:295-302]()

## Implementation Comparison

### Performance Characteristics

| Operation | ChainlitDataLayer | SQLAlchemyDataLayer | DynamoDBDataLayer |
|---|---|---|---|
| Single thread read | ⚡ Fast (1-2 queries) | ⚡ Fast (1-2 queries) | 🔄 Moderate (pagination loop) |
| List threads | 🔄 Moderate (3 queries) | 🚀 Very Fast (bulk query) | ⚡ Fast (GSI query) |
| Write operations | ⚡ Fast (direct insert) | ⚡ Fast (ORM insert) | ⚡ Fast (single item) |

### Code Entity Cross-Reference

| Concept | ChainlitDataLayer | SQLAlchemyDataLayer | DynamoDBDataLayer |
|---|---|---|---|
| Connection | `asyncpg.Pool` | `AsyncEngine` + `sessionmaker` | `boto3.client('dynamodb')` |
| Query method | `execute_query()` [backend/chainlit/data/chainlit_data_layer.py:59-61]() | `execute_sql()` [backend/chainlit/data/sql_alchemy.py:78-80]() | `client.query()` / `client.get_item()` |
| Thread fetch | `get_thread()` [backend/chainlit/data/chainlit_data_layer.py:505-559]() | `get_thread()` [backend/chainlit/data/sql_alchemy.py:554-572]() | `get_thread()` [backend/chainlit/data/dynamodb.py:511-573]() |
| Element upload | `create_element()` [backend/chainlit/data/chainlit_data_layer.py:155-258]() | `create_element()` [backend/chainlit/data/sql_alchemy.py:486-552]() | `create_element()` [backend/chainlit/data/dynamodb.py:224-302]()

Sources: [backend/chainlit/data/chainlit_data_layer.py](), [backend/chainlit/data/sql_alchemy.py](), [backend/chainlit/data/dynamodb.py]()

---

# Page: Storage Providers

# Storage Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/storage_clients/azure.py](backend/chainlit/data/storage_clients/azure.py)
- [backend/chainlit/data/storage_clients/azure_blob.py](backend/chainlit/data/storage_clients/azure_blob.py)
- [backend/chainlit/data/storage_clients/base.py](backend/chainlit/data/storage_clients/base.py)
- [backend/chainlit/data/storage_clients/gcs.py](backend/chainlit/data/storage_clients/gcs.py)
- [backend/chainlit/data/storage_clients/s3.py](backend/chainlit/data/storage_clients/s3.py)
- [backend/tests/data/storage_clients/test_gcs.py](backend/tests/data/storage_clients/test_gcs.py)
- [backend/tests/test_action.py](backend/tests/test_action.py)

</details>



This document covers Chainlit's cloud storage abstraction system for persisting files and media elements. Storage providers enable uploading, deleting, and managing binary content like images, documents, and other file attachments in Chainlit applications through signed URLs.

## Overview

Chainlit's storage provider system provides a unified interface for integrating with various cloud storage services. The system supports AWS S3, Google Cloud Storage (GCS), Azure Blob Storage, and Azure Data Lake Storage (ADLS) Gen2 through a common abstraction layer.

## Storage Client Architecture

The storage system follows an abstract base class pattern that defines the interface for all storage providers.

### Code Entity Mapping: Storage Hierarchy

The following diagram associates the abstract system components with their specific implementation classes in the codebase.

```mermaid
classDiagram
    class BaseStorageClient {
        <<abstract>>
        [backend/chainlit/data/storage_clients/base.py]
        +upload_file(object_key, data, mime, overwrite) Dict
        +delete_file(object_key) bool
        +get_read_url(object_key) str
        +close() None
    }
    
    class S3StorageClient {
        [backend/chainlit/data/storage_clients/s3.py]
        +bucket: str
        +client: boto3.client
        +sync_get_read_url(object_key) str
        +sync_upload_file(object_key, data, mime, overwrite) Dict
    }
    
    class GCSStorageClient {
        [backend/chainlit/data/storage_clients/gcs.py]
        +client: storage.Client
        +bucket: storage.Bucket
        +sync_get_read_url(object_key) str
    }
    
    class AzureBlobStorageClient {
        [backend/chainlit/data/storage_clients/azure_blob.py]
        +container_name: str
        +storage_account: str
        +service_client: AsyncBlobServiceClient
    }
    
    class AzureStorageClient {
        [backend/chainlit/data/storage_clients/azure.py]
        +data_lake_client: DataLakeServiceClient
        +container_client: FileSystemClient
    }
    
    BaseStorageClient <|-- S3StorageClient
    BaseStorageClient <|-- GCSStorageClient
    BaseStorageClient <|-- AzureBlobStorageClient
    BaseStorageClient <|-- AzureStorageClient
```

Sources: [backend/chainlit/data/storage_clients/base.py:8-32](), [backend/chainlit/data/storage_clients/s3.py:11-19](), [backend/chainlit/data/storage_clients/gcs.py:12-41](), [backend/chainlit/data/storage_clients/azure_blob.py:11-28](), [backend/chainlit/data/storage_clients/azure.py:21-54]()

## Base Storage Interface

The `BaseStorageClient` abstract class defines the core operations required for any storage provider [backend/chainlit/data/storage_clients/base.py:8-32]().

| Method | Parameters | Purpose | Return Type |
|--------|-----------|---------|-------------|
| `upload_file()` | `object_key`, `data`, `mime`, `overwrite`, `content_disposition` | Store file data with specified object key | `Dict[str, Any]` |
| `delete_file()` | `object_key` | Remove file from storage | `bool` |
| `get_read_url()` | `object_key` | Generate signed URL for file access | `str` |
| `close()` | - | Clean up storage client resources | `None` |

### Signed URLs and Expiration
All clients use a `storage_expiry_time` constant to determine how long generated URLs remain valid. This defaults to 3600 seconds (1 hour) but can be overridden via the `STORAGE_EXPIRY_TIME` environment variable [backend/chainlit/data/storage_clients/base.py:5]().

Sources: [backend/chainlit/data/storage_clients/base.py:1-32]()

## Storage Provider Implementations

### AWS S3 Storage Client
The `S3StorageClient` uses the `boto3` library to interact with Amazon S3 [backend/chainlit/data/storage_clients/s3.py:4]().

- **Implementation**: It wraps synchronous `boto3` calls using `make_async` to maintain an asynchronous interface [backend/chainlit/data/storage_clients/s3.py:37](), [backend/chainlit/data/storage_clients/s3.py:75-77]().
- **Signed URLs**: Uses `client.generate_presigned_url` with the `get_object` operation [backend/chainlit/data/storage_clients/s3.py:26-30]().
- **Uploads**: Supports `ContentDisposition` headers to control browser download behavior [backend/chainlit/data/storage_clients/s3.py:48-55]().
- **Endpoint**: Defaults to `amazonaws.com` but can be overridden via `DEV_AWS_ENDPOINT` for local testing (e.g., LocalStack) [backend/chainlit/data/storage_clients/s3.py:60-61]().

Sources: [backend/chainlit/data/storage_clients/s3.py:11-91]()

### Google Cloud Storage Client
The `GCSStorageClient` supports both service account keys and Application Default Credentials (ADC) [backend/chainlit/data/storage_clients/gcs.py:13-37]().

- **Authentication**: If `client_email`, `private_key`, and `project_id` are provided, it initializes a `service_account.Credentials` object [backend/chainlit/data/storage_clients/gcs.py:20-31](). Otherwise, it calls `google.auth.default()` [backend/chainlit/data/storage_clients/gcs.py:35]().
- **Signed URLs**: Uses V4 signing via `blob.generate_signed_url` [backend/chainlit/data/storage_clients/gcs.py:44-46]().
- **Uploads**: Uses `blob.upload_from_string` and automatically encodes string data to UTF-8 if necessary [backend/chainlit/data/storage_clients/gcs.py:66-69]().

Sources: [backend/chainlit/data/storage_clients/gcs.py:12-104]()

### Azure Blob Storage Client
The `AzureBlobStorageClient` utilizes the `azure-storage-blob` asynchronous SDK [backend/chainlit/data/storage_clients/azure_blob.py:5]().

- **Connection**: Initialized via a connection string constructed from `storage_account` and `storage_key` [backend/chainlit/data/storage_clients/azure_blob.py:16-24]().
- **Signed URLs**: Generates Shared Access Signature (SAS) tokens using `generate_blob_sas` with `read` permissions [backend/chainlit/data/storage_clients/azure_blob.py:34-46]().
- **Uploads**: Returns extended metadata including `size`, `etag`, and `last_modified` after a successful `upload_blob` call [backend/chainlit/data/storage_clients/azure_blob.py:74-82]().

Sources: [backend/chainlit/data/storage_clients/azure_blob.py:11-98]()

### Azure Data Lake Storage Client
The `AzureStorageClient` (distinct from AzureBlob) is designed for ADLS Gen2 using `DataLakeServiceClient` [backend/chainlit/data/storage_clients/azure.py:21-49]().

- **Functionality**: This client is primarily focused on `upload_file`. It does not currently implement `delete_file` or `get_read_url` from the base interface [backend/chainlit/data/storage_clients/azure.py:58-81]().
- **Credentials**: Supports multiple credential types including `AzureNamedKeyCredential` and `TokenCredential` [backend/chainlit/data/storage_clients/azure.py:35-43]().

Sources: [backend/chainlit/data/storage_clients/azure.py:21-88]()

## Data Flow: Uploading an Element

The following diagram illustrates how a file moves from the Chainlit application through the storage client to a cloud provider.

```mermaid
sequenceDiagram
    participant App as "ChainlitAppDataLayer"
    participant Client as "S3StorageClient"
    participant SDK as "boto3Client"
    participant Cloud as "AWSS3"

    App->>Client: upload_file(object_key, data, mime)
    Note over Client: wrap sync call in make_async()
    Client->>SDK: put_object(Bucket, Key, Body, ContentType)
    SDK->>Cloud: HTTP PUT Request
    Cloud-->>SDK: 200 OK
    SDK-->>Client: Response Object
    Client->>Client: sync_get_read_url(object_key)
    Client-->>App: {"object_key": "...", "url": "signed_url"}
```

Sources: [backend/chainlit/data/storage_clients/s3.py:39-77](), [backend/chainlit/data/storage_clients/gcs.py:51-90](), [backend/chainlit/data/storage_clients/azure_blob.py:50-82]()

## Usage in Data Layers

Storage clients are injected into a `DataLayer` implementation to handle non-text persistence. When an `Element` (Image, PDF, etc.) is created, the Data Layer uses the configured storage client to persist the physical file.

- **ChainlitDataLayer**: Integrates with the storage client to handle file persistence for steps and elements.
- **SQLAlchemyDataLayer**: Uses the storage provider to upload files before persisting the metadata and `object_key` in the relational database.

Sources: [backend/chainlit/data/storage_clients/base.py:8-9](), [backend/chainlit/data/storage_clients/s3.py:11-14]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/chainlit_data_layer.py](backend/chainlit/data/chainlit_data_layer.py)
- [backend/chainlit/data/sql_alchemy.py](backend/chainlit/data/sql_alchemy.py)
- [backend/chainlit/user.py](backend/chainlit/user.py)
- [backend/tests/data/conftest.py](backend/tests/data/conftest.py)
- [backend/tests/data/test_chainlit_data_layer.py](backend/tests/data/test_chainlit_data_layer.py)
- [backend/tests/data/test_sql_alchemy.py](backend/tests/data/test_sql_alchemy.py)
- [libs/react-client/src/types/element.ts](libs/react-client/src/types/element.ts)
- [libs/react-client/src/types/user.ts](libs/react-client/src/types/user.ts)

</details>



This document describes the entity relationship model and data structures used by Chainlit's data persistence layer. It covers the core entities (Users, Threads, Steps, Elements, Feedbacks), their relationships, and the structures used to represent them across different database implementations.

For information about the data layer abstraction and factory, see [Data Layer Abstraction](6.1). For storage provider implementations, see [Storage Providers](6.3). For database-specific implementation details, see [Database Implementations](6.2).

## Overview

Chainlit's data model follows a hierarchical structure where:
- **Users** own **Threads**
- **Threads** contain **Steps**
- **Steps** can have **Elements** (file attachments) and **Feedbacks** (user ratings)

This model is implemented consistently across all database backends (PostgreSQL, SQLAlchemy-compatible databases, and DynamoDB) through a common set of `TypedDict` structures and an abstract interface.

Sources: [backend/chainlit/data/base.py:20-124](), [backend/chainlit/data/chainlit_data_layer.py:40-51]()

## Core Entities

### Users

The User entity stores identity and profile information.

| Field | Type | Description |
|--------|------|-------------|
| `id` | UUID/String | Primary key |
| `identifier` | String | Unique username/email (unique constraint) |
| `display_name` | Optional[String] | Display name for the user |
| `metadata` | JSON | User profile data and custom attributes |
| `createdAt` | Timestamp | Account creation time |

**Key Operations:**
- `get_user(identifier)`: Retrieve user by identifier [backend/chainlit/data/chainlit_data_layer.py:85-100]()
- `create_user(user)`: Create or update user with conflict resolution [backend/chainlit/data/chainlit_data_layer.py:102-126]()

Sources: [backend/chainlit/user.py:20-43](), [backend/chainlit/data/sql_alchemy.py:119-144]()

### Threads

The Thread represents a conversation session.

| Field | Type | Description |
|--------|------|-------------|
| `id` | UUID/String | Primary key |
| `userId` | UUID/String | Foreign key to User |
| `userIdentifier` | String | Denormalized user identifier for queries |
| `name` | String | Thread display name |
| `metadata` | JSON | Custom thread data and session state |
| `tags` | List[String] | Thread categorization tags |
| `createdAt` | Timestamp | Thread creation time |

**Key Operations:**
- `get_thread(thread_id)`: Retrieve thread with nested steps and elements [backend/chainlit/data/chainlit_data_layer.py:505-559]()
- `update_thread(...)`: Upsert thread metadata [backend/chainlit/data/chainlit_data_layer.py:561-612]()
- `list_threads(...)`: Paginated thread listing with filters [backend/chainlit/data/chainlit_data_layer.py:441-503]()

Sources: [backend/chainlit/types.py:42-51](), [backend/chainlit/data/sql_alchemy.py:194-217](), [backend/tests/data/test_chainlit_data_layer.py:10-43]()

### Steps

The Step stores individual messages and execution steps (tool calls, assistant responses) within threads.

| Field | Type | Description |
|--------|------|-------------|
| `id` | UUID/String | Primary key |
| `threadId` | UUID/String | Foreign key to Thread |
| `parentId` | UUID/String | Foreign key to parent Step (nullable) |
| `name` | String | Step display name |
| `type` | String | Step type (e.g., `user_message`, `assistant_message`, `run`) |
| `input` | Text/JSON | Step input content |
| `output` | Text/JSON | Step output content |
| `metadata` | JSON | Step metadata (language, showInput, etc.) |
| `generation` | JSON | LLM generation details (model, tokens) |
| `start` | Timestamp | Step start time |
| `end` | Timestamp | Step end time |

**Key Operations:**
- `create_step(step_dict)`: Persist a new step [backend/chainlit/data/chainlit_data_layer.py:321-366]()
- `update_step(step_dict)`: Update existing step content or metadata [backend/chainlit/data/chainlit_data_layer.py:368-410]()

Sources: [backend/chainlit/step.py:14-36](), [backend/chainlit/data/sql_alchemy.py:367-417]()

### Elements

The Element entity stores file attachments and UI elements associated with steps or threads. Elements can be created from a `path`, `content`, or a `url` [backend/chainlit/element.py:104-105]().

| Field | Type | Description |
|--------|------|-------------|
| `id` | UUID/String | Primary key |
| `threadId` | UUID/String | Foreign key to Thread |
| `forId` | UUID/String | Foreign key to Step (stepId) |
| `type` | String | Element type (image, pdf, text, audio, video, file, plotly, custom) |
| `name` | String | Element display name |
| `url` | String | Direct or signed URL |
| `objectKey` | String | Storage provider object key |
| `display` | String | Display mode (`inline`, `side`, `page`) |
| `mime` | String | MIME type of the content |

**Key Operations:**
- `create_element(element)`: Upload to storage (if configured) and persist record [backend/chainlit/data/chainlit_data_layer.py:155-274]()
- `get_element(thread_id, element_id)`: Retrieve element with signed URL [backend/chainlit/data/chainlit_data_layer.py:276-293]()

Sources: [backend/chainlit/element.py:33-128](), [libs/react-client/src/types/element.ts:1-40](), [backend/chainlit/data/sql_alchemy.py:450-482]()

### Feedbacks

The Feedback entity stores user ratings on specific steps.

| Field | Type | Description |
|--------|------|-------------|
| `id` | UUID/String | Primary key |
| `forId` | UUID/String | Foreign key to Step |
| `value` | Float | Rating value (typically 0 or 1) |
| `comment` | String | Optional user comment |

**Key Operations:**
- `upsert_feedback(feedback)`: Create or update rating [backend/chainlit/data/chainlit_data_layer.py:135-152]()
- `delete_feedback(feedback_id)`: Remove feedback [backend/chainlit/data/chainlit_data_layer.py:128-133]()

Sources: [backend/chainlit/types.py:16-24](), [backend/chainlit/data/sql_alchemy.py:418-449]()

## Entity Relationship Diagram

Entity Relationship Diagram for Chainlit data structures.

```mermaid
erDiagram
    "PersistedUser" ||--o{ "ThreadDict" : "owns"
    "ThreadDict" ||--o{ "StepDict" : "contains"
    "StepDict" ||--o{ "StepDict" : "parent-child"
    "StepDict" ||--o{ "ElementDict" : "has"
    "StepDict" ||--o| "FeedbackDict" : "has"
    
    "PersistedUser" {
        string id PK
        string identifier UK
        string display_name
        json metadata
        string createdAt
    }
    
    "ThreadDict" {
        string id PK
        string userId FK
        string userIdentifier
        string name
        json metadata
        list tags
        string createdAt
    }
    
    "StepDict" {
        string id PK
        string threadId FK
        string parentId FK
        string name
        string type
        string input
        string output
        json metadata
        json generation
        string start
        string end
        boolean isError
    }
    
    "ElementDict" {
        string id PK
        string threadId FK
        string forId FK "stepId"
        string type
        string name
        string url
        string objectKey
        string display
        string mime
    }
    
    "FeedbackDict" {
        string id PK
        string forId FK "stepId"
        float value
        string comment
    }
```

Sources: [backend/chainlit/types.py:16-52](), [backend/chainlit/element.py:49-67](), [backend/chainlit/user.py:35-43](), [backend/chainlit/data/sql_alchemy.py:25-30]()

## Natural Language to Code Entity Space

Mapping from high-level domain concepts to concrete backend classes and methods.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Identity"]
        ChatThread["Conversation Thread"]
        Message["Message / Execution Step"]
        Attachment["File / UI Element"]
        Rating["User Feedback"]
    end

    subgraph "Code Entity Space (backend/chainlit/)"
        CUser["PersistedUser (user.py)"]
        CThread["ThreadDict (types.py)"]
        CStep["StepDict (step.py)"]
        CElement["ElementDict (element.py)"]
        CFeedback["FeedbackDict (types.py)"]
    end

    User -.-> CUser
    ChatThread -.-> CThread
    Message -.-> CStep
    Attachment -.-> CElement
    Rating -.-> CFeedback

    subgraph "Data Layer Methods (BaseDataLayer)"
        M1["get_user()"]
        M2["get_thread()"]
        M3["create_step()"]
        M4["create_element()"]
        M5["upsert_feedback()"]
    end

    CUser --- M1
    CThread --- M2
    CStep --- M3
    CElement --- M4
    CFeedback --- M5
```

Sources: [backend/chainlit/data/base.py:20-112](), [backend/chainlit/types.py:16-52](), [backend/chainlit/user.py:28-43]()

## Data Persistence Mapping

Chainlit supports multiple database implementations. The following table shows how entities are mapped in different providers.

| Entity | PostgreSQL (`ChainlitDataLayer`) | SQLAlchemy (`SQLAlchemyDataLayer`) | DynamoDB (`DynamoDBDataLayer`) |
| :--- | :--- | :--- | :--- |
| **User** | Table `"User"` [87]() | Table `users` [122]() | PK `USER#{id}`, SK `USER` [131]() |
| **Thread** | Table `"Thread"` [445]() | Table `threads` [203]() | PK `THREAD#{id}`, SK `THREAD` [214]() |
| **Step** | Table `"Step"` [325]() | Table `steps` [376]() | PK `THREAD#{id}`, SK `STEP#{id}` [215]() |
| **Element** | Table `"Element"` [297]() | Table `elements` [485]() | PK `THREAD#{id}`, SK `ELEMENT#{id}` [258]() |
| **Feedback** | Table `"Feedback"` [137]() | Table `feedbacks` [422]() | Attribute `feedback` on Step item [189]() |

Sources: [backend/chainlit/data/chainlit_data_layer.py:40-50](), [backend/chainlit/data/sql_alchemy.py:37-45](), [backend/chainlit/data/dynamodb.py:43-59]()

## Data Flow: Message Persistence

When a message is sent, the following flow occurs to ensure data consistency across the model:

1. **Step Creation**: The `Emitter` calls `data_layer.create_step(step_dict)`.
2. **Queueing**: If `@queue_until_user_message()` is active, the step is held in memory until a user message is received to prevent orphan threads [backend/chainlit/data/utils.py:12-17]().
3. **Thread Validation**: The data layer checks if the `threadId` exists. If not, it calls `update_thread` to initialize the thread record [backend/chainlit/data/chainlit_data_layer.py:326-330]().
4. **Database Write**: The step is persisted to the database.
5. **Element Association**: If the step has attachments, `create_element` is called, linking the element to both the `threadId` and the `stepId` (`forId`) [backend/chainlit/data/chainlit_data_layer.py:155-178]().

Sources: [backend/chainlit/data/chainlit_data_layer.py:321-410](), [backend/chainlit/data/base.py:45-75](), [backend/chainlit/data/utils.py:7-11]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



This page provides an architectural overview of how Chainlit integrates with LLM frameworks and providers to capture observability data automatically. The integration layer transparently intercepts framework events, API calls, and tool invocations, mapping them into Chainlit's core `Step` [backend/chainlit/step.py:173-218]() and `Message` [backend/chainlit/message.py:202-210]() abstractions for visualization in the UI [frontend/src/components/chat/Messages/Message/Step.tsx:1-108]().

As a parent page, this section summarizes the available integrations and links to dedicated child pages for deep technical details.

## Integration Architecture

The integration subsystem bridges external frameworks and SDKs with Chainlit's core step and emitter systems.

```mermaid
graph TB
    subgraph "Application Space"
        OnMessage["@cl.on_message handler"]
    end
    
    subgraph "Integration Layer Code Entities"
        LCTracer["LangchainTracer<br/>backend/chainlit/langchain/callbacks.py"]
        LIHandler["LlamaIndexCallbackHandler<br/>backend/chainlit/llama_index/callbacks.py"]
        OpenAIInst["instrument_openai()<br/>backend/chainlit/openai/__init__.py"]
    end
    
    subgraph "External Frameworks & SDKs"
        LangChain["LangChain chains.invoke()"]
        LlamaIndex["LlamaIndex query_engine.query()"]
        OpenAI["OpenAI SDK chat.completions.create()"]
    end
    
    subgraph "Chainlit Core System"
        StepClass["Step<br/>backend/chainlit/step.py"]
        GenMeta["ChatGeneration<br/>backend/chainlit/langchain/callbacks.py"]
        Emitter["ChainlitEmitter<br/>backend/chainlit/emitter.py"]
    end
    
    OnMessage --> LangChain
    OnMessage --> LlamaIndex
    OnMessage --> OpenAI
    
    LangChain --> LCTracer
    LlamaIndex --> LIHandler
    OpenAI --> OpenAIInst
    
    LCTracer --> StepClass
    LIHandler --> StepClass
    OpenAIInst --> StepClass
    
    StepClass --> GenMeta
    StepClass --> Emitter
    Emitter --> UI["Frontend Step Component<br/>frontend/src/components/chat/Messages/Message/Step.tsx"]
```

**Diagram: Integration Architecture Mapping**

Sources: [backend/chainlit/langchain/callbacks.py:1-200](), [backend/chainlit/llama_index/callbacks.py:23-206](), [backend/chainlit/step.py:173-218](), [frontend/src/components/chat/Messages/Message/Step.tsx:1-108]()

---

## 7.1 LangChain Integration

Chainlit provides a native tracer (`LangchainTracer`) inheriting from LangChain's `AsyncBaseTracer` [backend/chainlit/langchain/callbacks.py:9](). It captures callbacks such as `on_llm_start`, `on_chain_start`, and `on_tool_start`, mapping them directly to Chainlit `Step` objects. It also features `FinalStreamHelper` [backend/chainlit/langchain/callbacks.py:22-93]() to parse answer prefixes (`answer_prefix_tokens`) [backend/chainlit/langchain/callbacks.py:43-45]() and isolate final answers from intermediate agent thoughts during LangChain Expression Language (LCEL) executions.

For complete details on event mapping, streaming helpers, and chain run filtering, see [LangChain Integration](#7.1).

Sources: [backend/chainlit/langchain/callbacks.py:1-93]()

---

## 7.2 LlamaIndex Integration

The `LlamaIndexCallbackHandler` extends LlamaIndex's `TokenCountingHandler` [backend/chainlit/llama_index/callbacks.py:23]() to track framework execution stages like `CBEventType.LLM`, `CBEventType.RETRIEVE`, and `CBEventType.QUERY` [backend/chainlit/llama_index/callbacks.py:14-20](). Retrieved nodes (`NodeWithScore`) are automatically extracted and translated into sidebar `Text` elements attached to the corresponding step [backend/chainlit/llama_index/callbacks.py:111-145]().

For detailed information on callback event handling and node rendering, see [LlamaIndex Integration](#7.2).

Sources: [backend/chainlit/llama_index/callbacks.py:23-145]()

---

## 7.3 Direct LLM Instrumentation

For direct API usage without heavy orchestrators, Chainlit provides helper wrappers such as `instrument_openai()` and `instrument_mistralai()`. These functions intercept client SDK calls to record request payloads, token counts, latency, and response generation text, automatically packaging them into `Step` objects of type `llm`.

For configuration parameters and implementation specifics, see [Direct LLM Instrumentation](#7.3).

Sources: [backend/chainlit/step.py:79-171]()

---

## 7.4 Generation Metadata

LLM calls tracked across all integrations populate standardized generation metadata classes, specifically `ChatGeneration` and `CompletionGeneration` [backend/chainlit/langchain/callbacks.py:11](). These store structured role-based message inputs, model names, token counts, and timing metrics like time-to-first-token (`tt_first_token`) [backend/chainlit/langchain/callbacks.py:98]().

For full schema definitions and metadata attributes, see [Generation Metadata](#7.4).

Sources: [backend/chainlit/langchain/callbacks.py:94-116](), [backend/chainlit/llama_index/callbacks.py:175-185]()

---

## 7.5 Semantic Kernel Integration

Semantic Kernel interactions are observed via `SemanticKernelFilter`, which intercepts Microsoft Semantic Kernel function and kernel invocations. It wraps kernel execution steps as Chainlit `Step` items, allowing developers to filter out unwanted utility functions and integrate custom plugins seamlessly.

For configuration options and filter usage, see [Semantic Kernel Integration](#7.5).

Sources: [backend/chainlit/step.py:173-218]()

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [backend/tests/langchain/__init__.py](backend/tests/langchain/__init__.py)
- [backend/tests/langchain/test_async_callback.py](backend/tests/langchain/test_async_callback.py)
- [backend/tests/langchain/test_chain_types.py](backend/tests/langchain/test_chain_types.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



This section covers Chainlit's integration with LangChain through callback handlers that automatically convert LangChain execution traces into Chainlit steps (`backend/chainlit/langchain/callbacks.py`) [backend/chainlit/langchain/callbacks.py:1](). This integration enables seamless observability for LangChain applications without requiring manual step creation.

For LlamaIndex integration, see page 7.2. For direct LLM provider instrumentation, see page 7.3.

## Architecture Overview

The LangChain integration is built around a callback handler system that intercepts LangChain execution events and translates them into Chainlit's step-based observability model (`LangchainTracer`) [backend/tests/langchain/test_async_callback.py:10]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LC_APP["LangChain Application Execution"]
        LC_RUNS["LangChain Run Events"]
    end
    
    subgraph "CodeEntitySpace"
        TRACER["LangchainTracer"]
        HELPER_STREAM["FinalStreamHelper"]
        HELPER_GEN["GenerationHelper"]
        ON_CHAT_START["on_chat_model_start()"]
        ON_LLM_TOKEN["on_llm_new_token()"]
        START_TRACE["_start_trace()"]
        ON_UPDATE["_on_run_update()"]
        STEP_CLASS["Step"]
        MESSAGE_CLASS["Message"]
        CONTEXT_EMITTER["context.emitter"]
    end
    
    LC_APP --> LC_RUNS
    LC_RUNS --> START_TRACE
    START_TRACE --> STEP_CLASS
    ON_CHAT_START --> HELPER_GEN
    ON_LLM_TOKEN --> HELPER_STREAM
    ON_UPDATE --> STEP_CLASS
    
    HELPER_STREAM --> MESSAGE_CLASS
    HELPER_GEN --> STEP_CLASS
    
    STEP_CLASS --> CONTEXT_EMITTER
    MESSAGE_CLASS --> CONTEXT_EMITTER
    
    TRACER --> ON_CHAT_START
    TRACER --> ON_LLM_TOKEN
    TRACER --> START_TRACE  
    TRACER --> ON_UPDATE
```

**LangChain Integration Architecture bridging Natural Language Space to Code Entity Space**

Sources: [backend/chainlit/langchain/callbacks.py:317-362](), [backend/tests/langchain/test_async_callback.py:10]()

## Core Components

### LangchainTracer Class

The `LangchainTracer` is the main integration point, inheriting from LangChain's `AsyncBaseTracer` (`backend/chainlit/langchain/callbacks.py`) [backend/chainlit/langchain/callbacks.py:9]() and implementing Chainlit-specific functionality through multiple mixins (`GenerationHelper`, `FinalStreamHelper`) [backend/chainlit/langchain/callbacks.py:22]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        AsyncBaseTracer["AsyncBaseTracer"]
        GenerationHelper["GenerationHelper"]
        FinalStreamHelper["FinalStreamHelper"]
        LangchainTracer["LangchainTracer"]
        STEPS["steps: Dict[str, Step]"]
        PARENT_MAP["parent_id_map: Dict[str, str]"]
        IGNORED["ignored_runs: set"]
        TO_IGNORE["to_ignore: List[str]"]
        TO_KEEP["to_keep: List[str]"]
    end
    
    AsyncBaseTracer --> LangchainTracer
    GenerationHelper --> LangchainTracer
    FinalStreamHelper --> LangchainTracer
    
    LangchainTracer --> STEPS
    LangchainTracer --> PARENT_MAP
    LangchainTracer --> IGNORED
    LangchainTracer --> TO_IGNORE
    LangchainTracer --> TO_KEEP
```

**LangchainTracer Component Structure**

Sources: [backend/chainlit/langchain/callbacks.py:22-117](), [backend/tests/langchain/test_async_callback.py:46-53]()

### Helper Classes

| Component | Purpose | Key Methods / Attributes |
|-----------|---------|--------------------------|
| `FinalStreamHelper` | Manages streaming of final answers from chains | `_check_if_answer_reached()`, `_append_to_last_tokens()` [backend/chainlit/langchain/callbacks.py:22-92]() |
| `GenerationHelper` | Converts LangChain generations to Chainlit format | `_convert_message_dict()`, `ensure_values_serializable()` [backend/chainlit/langchain/callbacks.py:108-143]() |
| `ChatGenerationStart` | Tracks chat model execution start state | TypedDict (`input_messages`, `start`, `token_count`) [backend/chainlit/langchain/callbacks.py:94-99]() |
| `CompletionGenerationStart` | Tracks completion model execution start state | TypedDict (`prompt`, `start`, `token_count`) [backend/chainlit/langchain/callbacks.py:101-106]() |

Sources: [backend/chainlit/langchain/callbacks.py:22-143]()

### Callback Method Lifecycle

The `LangchainTracer` processes execution events via structured callback hooks:

```mermaid
sequenceDiagram
    participant LC as "LangChain Runtime"
    participant Tracer as "LangchainTracer"
    participant Step as "Step"
    participant Emitter as "context.emitter"
    
    LC->>Tracer: _start_trace(run)
    Tracer->>Step: Step(name, type, parent_id)
    Step->>Emitter: send_step()
    
    LC->>Tracer: on_chat_model_start()
    Note over Tracer: Store in chat_generations[run_id]
    
    LC->>Tracer: on_llm_new_token(token)
    Tracer->>Tracer: _append_to_last_tokens()
    Tracer->>Emitter: send_token() 
    
    LC->>Tracer: _on_run_update()
    Tracer->>Step: generation = ChatGeneration/CompletionGeneration
    Step->>Emitter: update_step()
```

**LangChain Callback Lifecycle Execution Flow**

Sources: [backend/chainlit/langchain/callbacks.py:22-92](), [backend/tests/langchain/test_async_callback.py:55-149]()

## Step Conversion Process and Run Filtering

The integration maps LangChain run types (`run_type`, `name`) to Chainlit step types (`Step`) and filters out utility sequences (`RunnableSequence`, `RunnableParallel`) using `to_ignore` and `to_keep` configurations [backend/tests/langchain/test_chain_types.py:35-134]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RUN["run: Run"]
        NAME_CHECK{"run.name in to_ignore?"}
        PARENT_CHECK{"Parent Ignored?"}
        KEEP_CHECK{"run.run_type in to_keep?"}
        IGNORE_RUN["Add to ignored_runs"]
        START_TRACE["_start_trace() creates Step"]
    end
    
    RUN --> NAME_CHECK
    NAME_CHECK -->|Yes| IGNORE_RUN
    NAME_CHECK -->|No| PARENT_CHECK
    PARENT_CHECK -->|Yes| KEEP_CHECK
    PARENT_CHECK -->|No| START_TRACE
    KEEP_CHECK -->|Yes| START_TRACE
    KEEP_CHECK -->|No| IGNORE_RUN
```

**Run Filtering Decision Tree**

Sources: [backend/tests/langchain/test_chain_types.py:100-134]()

## LLM Generation Tracking

LLM invocations are tracked via `GenerationHelper`, extracting message roles (`_convert_message_role()`) and serializing Pydantic models (`ensure_values_serializable()`) into LiteralAI generation structures (`ChatGeneration`, `CompletionGeneration`) [backend/chainlit/langchain/callbacks.py:108-184]().

Sources: [backend/chainlit/langchain/callbacks.py:108-184]()

## Streaming Support

`FinalStreamHelper` inspects tokens sequentially against `answer_prefix_tokens` (defaulting to `["Final", "Answer", ":"]`) [backend/chainlit/langchain/callbacks.py:19-57](). When `_check_if_answer_reached()` evaluates to `True`, the final answer stream is activated on the `Message` instance [backend/chainlit/langchain/callbacks.py:22-92]().

Sources: [backend/chainlit/langchain/callbacks.py:1-92]()

## Integration Usage

`LangchainCallbackHandler` (alias for `LangchainTracer`) is passed into LangChain's configuration dictionary under the `callbacks` key during `.invoke()` or `.stream()` calls [backend/tests/langchain/test_async_callback.py:43-168]().

Sources: [backend/chainlit/langchain/callbacks.py:1](), [backend/tests/langchain/test_async_callback.py:43-168]()

---

# Page: LlamaIndex Integration

# LlamaIndex Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [cypress/e2e/ask_file/main.py](cypress/e2e/ask_file/main.py)
- [cypress/e2e/dataframe/main.py](cypress/e2e/dataframe/main.py)
- [cypress/e2e/elements/main.py](cypress/e2e/elements/main.py)
- [cypress/e2e/llama_index_cb/main.py](cypress/e2e/llama_index_cb/main.py)
- [cypress/e2e/plotly/main.py](cypress/e2e/plotly/main.py)
- [cypress/e2e/pyplot/main.py](cypress/e2e/pyplot/main.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



This document describes how Chainlit integrates with LlamaIndex to provide automatic observability for LlamaIndex applications. The integration captures query engine operations, retrieval steps, LLM calls, and tool executions, automatically creating `Step` objects in the Chainlit UI. For LangChain integration, see [LangChain Integration](7.1). For direct OpenAI/MistralAI instrumentation without a framework, see [Direct LLM Instrumentation](7.3).

**Scope**: This page covers the `LlamaIndexCallbackHandler` implementation, event type mapping, step creation, `NodeWithScore` handling for retrieval sources, and generation metadata capture.

---

## Integration Architecture

The LlamaIndex integration works by implementing a custom callback handler (`LlamaIndexCallbackHandler`) that extends LlamaIndex's `TokenCountingHandler`. This handler intercepts LlamaIndex events and translates them into Chainlit `Step` objects displayed in the UI.

Title: LlamaIndex to Chainlit Data Flow
```mermaid
graph TB
    subgraph "Developer Application"
        App["User Application Code"]
        QueryEngine["LlamaIndex QueryEngine"]
        Retriever["LlamaIndex Retriever"]
        LLM["LlamaIndex LLM"]
    end
    
    subgraph "LlamaIndex Core"
        EventBus["LlamaIndex Event Bus"]
        CBEventType["CBEventType<br/>RETRIEVE, QUERY, LLM, FUNCTION_CALL"]
    end
    
    subgraph "Chainlit Integration"
        Handler["LlamaIndexCallbackHandler<br/>extends TokenCountingHandler"]
        EventStart["on_event_start()"]
        EventEnd["on_event_end()"]
    end
    
    subgraph "Chainlit Core"
        StepObj["Step"]
        TextElement["Text<br/>for Sources"]
        Generation["Generation<br/>ChatGeneration/CompletionGeneration"]
    end
    
    subgraph "UI Layer"
        ChainlitUI["Chainlit UI<br/>Step Display"]
        SourceSidebar["Source Sidebar"]
    end
    
    App --> QueryEngine
    App --> Handler
    
    QueryEngine --> EventBus
    Retriever --> EventBus
    LLM --> EventBus
    
    EventBus --> CBEventType
    CBEventType --> EventStart
    CBEventType --> EventEnd
    
    EventStart --> StepObj
    EventEnd --> StepObj
    EventEnd --> TextElement
    EventEnd --> Generation
    
    StepObj --> ChainlitUI
    TextElement --> SourceSidebar
    Generation --> ChainlitUI
    
    Handler --> EventStart
    Handler --> EventEnd
```

Sources: [backend/chainlit/llama_index/callbacks.py:1-206]()

---

## LlamaIndexCallbackHandler Class

The `LlamaIndexCallbackHandler` class is the main integration point defined in `backend/chainlit/llama_index/callbacks.py`. It maintains a dictionary of active steps indexed by LlamaIndex event IDs.

Title: LlamaIndex Integration Class Relationships
```mermaid
classDiagram
    class TokenCountingHandler {
        <<LlamaIndex>>
        +total_llm_token_count
    }
    
    class LlamaIndexCallbackHandler {
        -steps: Dict[str, Step]
        +__init__(event_starts_to_ignore, event_ends_to_ignore)
        +on_event_start() str
        +on_event_end() None
        -_get_parent_id() Optional[str]
    }
    
    class Step {
        <<Chainlit>>
        +id: str
        +name: str
        +type: StepType
        +input: Dict
        +output: str
        +elements: List[Element]
        +generation: BaseGeneration
        +send()
        +update()
    }
    
    class Text {
        <<Chainlit>>
        +name: str
        +content: str
        +display: ElementDisplay
    }
    
    TokenCountingHandler <|-- LlamaIndexCallbackHandler
    LlamaIndexCallbackHandler --> Step : creates
    Step --> Text : attaches
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `steps` | `Dict[str, Step]` | Maps LlamaIndex event IDs to Chainlit `Step` objects [backend/chainlit/llama_index/callbacks.py:26-39]() |
| `event_starts_to_ignore` | `List[CBEventType]` | Event types to skip on start (default: `CHUNKING`, `SYNTHESIZE`, `EMBEDDING`, `NODE_PARSING`, `TREE`) [backend/chainlit/llama_index/callbacks.py:14-20]() |
| `event_ends_to_ignore` | `List[CBEventType]` | Event types to skip on end (default: same as starts) [backend/chainlit/llama_index/callbacks.py:14-20]() |

Sources: [backend/chainlit/llama_index/callbacks.py:23-39]()

---

## Event Type Mapping

LlamaIndex events are mapped to Chainlit step types (`StepType`). Not all LlamaIndex events are tracked; only those relevant for user-facing observability are captured.

Title: LlamaIndex Event to Chainlit Step Mapping
```mermaid
graph LR
    subgraph "LlamaIndex CBEventType"
        FuncCall["CBEventType.FUNCTION_CALL"]
        Retrieve["CBEventType.RETRIEVE"]
        Query["CBEventType.QUERY"]
        LLMEvent["CBEventType.LLM"]
        Chunking["CBEventType.CHUNKING"]
        Synthesize["CBEventType.SYNTHESIZE"]
        Embedding["CBEventType.EMBEDDING"]
    end
    
    subgraph "Chainlit StepType"
        ToolStep["tool"]
        LLMStep["llm"]
        Ignored["(ignored)"]
    end
    
    FuncCall --> ToolStep
    Retrieve --> ToolStep
    Query --> ToolStep
    LLMEvent --> LLMStep
    Chunking -.-> Ignored
    Synthesize -.-> Ignored
    Embedding -.-> Ignored
```

**Mapping Logic**:

| LlamaIndex Event | Chainlit Step Type | Step Name | Additional Processing |
|------------------|-------------------|-----------|----------------------|
| `CBEventType.FUNCTION_CALL` | `tool` | Tool name from `ToolMetadata` | Extracts function call from payload [backend/chainlit/llama_index/callbacks.py:61-67]() |
| `CBEventType.RETRIEVE` | `tool` | `"retrieve"` | Creates `Text` elements for each source node [backend/chainlit/llama_index/callbacks.py:68-69]() |
| `CBEventType.QUERY` | `tool` | `"query"` | Creates `Text` elements for `source_nodes` [backend/chainlit/llama_index/callbacks.py:70-71]() |
| `CBEventType.LLM` | `llm` | `"llm"` | Captures `ChatGeneration` or `CompletionGeneration` [backend/chainlit/llama_index/callbacks.py:72-73]() |

Sources: [backend/chainlit/llama_index/callbacks.py:14-20](), [backend/chainlit/llama_index/callbacks.py:49-88]()

---

## Step Creation Process

When a LlamaIndex event starts via `on_event_start`, the callback handler creates a Chainlit `Step` and immediately sends it asynchronously using `context_var.get().loop.create_task(step.send())`.

Title: LlamaIndex Step Lifecycle Sequence
```mermaid
sequenceDiagram
    participant LI as LlamaIndex Engine
    participant Handler as LlamaIndexCallbackHandler
    participant CV as context_var
    participant Step as Step Object
    participant UI as Chainlit UI
    
    LI->>Handler: on_event_start(event_type, payload, event_id, parent_id)
    Handler->>Handler: Map event_type to step_type
    Handler->>Handler: Extract step_name and step_input
    Handler->>CV: Get current context
    Handler->>Handler: _get_parent_id(parent_id)
    Handler->>Step: Create Step(name, type, parent_id, id)
    Handler->>Step: Set start time (utc_now)
    Handler->>Step: Set input from payload
    Handler->>Handler: Store in steps[event_id]
    Handler->>Step: send()
    Step->>UI: Display step in UI
    Handler-->>LI: Return event_id
```

**Parent ID Resolution**:
- If `parent_id` exists and corresponds to a tracked step in `self.steps`, use it [backend/chainlit/llama_index/callbacks.py:41-43]()
- Otherwise, use `context_var.get().current_step.id` if available [backend/chainlit/llama_index/callbacks.py:44-45]()
- Otherwise, return `None` (root level) [backend/chainlit/llama_index/callbacks.py:46-47]()

Sources: [backend/chainlit/llama_index/callbacks.py:41-88]()

---

## Retrieval Event and NodeWithScore Handling

The `CBEventType.RETRIEVE` and `CBEventType.QUERY` events process retrieved documents. The handler inspects `EventPayload.NODES` (which contain `NodeWithScore` instances) or `response.source_nodes` and creates `Text` elements for each retrieved source.

Title: NodeWithScore and Source Handling Logic
```mermaid
graph TB
    subgraph "on_event_end for RETRIEVE/QUERY"
        EventEnd["on_event_end()"]
        ExtractPayload["Extract payload"]
        CheckType{Event Type?}
        
        ExtractPayload --> CheckType
    end
    
    subgraph "RETRIEVE Processing"
        GetNodes["Get EventPayload.NODES"]
        CreateElements["Create Text element<br/>for each NodeWithScore"]
        SetOutput["Set step.output with<br/>source references"]
    end
    
    subgraph "QUERY Processing"
        GetResponse["Get EventPayload.RESPONSE"]
        GetSourceNodes["Get response.source_nodes"]
        CreateQueryElements["Create Text element<br/>for each source node"]
        SetQueryOutput["Set step.output with<br/>source references"]
    end
    
    subgraph "Step Update"
        AttachElements["Attach elements to step.elements"]
        UpdateStep["step.update()"]
        SendUI["Send to UI via Emitter"]
    end
    
    EventEnd --> ExtractPayload
    
    CheckType -->|RETRIEVE| GetNodes
    CheckType -->|QUERY| GetResponse
    
    GetNodes --> CreateElements
    CreateElements --> SetOutput
    
    GetResponse --> GetSourceNodes
    GetSourceNodes --> CreateQueryElements
    CreateQueryElements --> SetQueryOutput
    
    SetOutput --> AttachElements
    SetQueryOutput --> AttachElements
    
    AttachElements --> UpdateStep
    UpdateStep --> SendUI
```

**Text Element Structure** for retrieval sources:

```python
Text(
    name=f"Source {idx}",
    content=source.node.get_text() or "Empty node",
    display="side"
)
```

**Output Format**: `"Retrieved the following sources: Source 0, Source 1, Source 2"` [backend/chainlit/llama_index/callbacks.py:115-144]()

Sources: [backend/chainlit/llama_index/callbacks.py:111-144]()

---

## LLM Event Handling

LLM events capture language model invocations (`CBEventType.LLM`) and create generation metadata objects (`ChatGeneration` or `CompletionGeneration`) that include model identifiers, message lists, token counts, and completion text.

Title: LlamaIndex LLM Metadata Extraction
```mermaid
graph TB
    subgraph "LLM Event End Processing"
        GetPayload["Get LLM event payload"]
        ExtractMessages["Extract EventPayload.MESSAGES<br/>(List[ChatMessage])"]
        ExtractPrompt["Extract EventPayload.PROMPT<br/>(string)"]
        ExtractResponse["Extract EventPayload.RESPONSE<br/>(ChatResponse or CompletionResponse)"]
        ExtractTokens["Get total_llm_token_count"]
    end
    
    subgraph "Response Type Processing"
        CheckResponse{Response Type?}
        ChatResp["ChatResponse"]
        CompResp["CompletionResponse"]
        ExtractChatContent["content = response.message.content"]
        ExtractCompContent["content = response.text"]
    end
    
    subgraph "Generation Object Creation"
        CheckMessages{Has Messages?}
        CreateChat["Create ChatGeneration"]
        CreateComp["Create CompletionGeneration"]
        
        SetChatData["Set messages, message_completion,<br/>model, token_count"]
        SetCompData["Set prompt, completion,<br/>model, token_count"]
    end
    
    subgraph "Step Finalization"
        SetOutput["Set step.output = content"]
        AttachGen["Attach generation to step"]
        UpdateStep["step.update()"]
    end
    
    GetPayload --> ExtractMessages
    GetPayload --> ExtractPrompt
    GetPayload --> ExtractResponse
    GetPayload --> ExtractTokens
    
    ExtractResponse --> CheckResponse
    CheckResponse -->|ChatResponse| ChatResp
    CheckResponse -->|CompletionResponse| CompResp
    
    ChatResp --> ExtractChatContent
    CompResp --> ExtractCompContent
    
    ExtractMessages --> CheckMessages
    ExtractChatContent --> CheckMessages
    ExtractCompContent --> CheckMessages
    
    CheckMessages -->|Has messages| CreateChat
    CheckMessages -->|Has prompt only| CreateComp
    
    CreateChat --> SetChatData
    CreateComp --> SetCompData
    
    SetChatData --> SetOutput
    SetCompData --> SetOutput
    
    SetOutput --> AttachGen
    AttachGen --> UpdateStep
```

**ChatGeneration Structure**:

| Field | Source | Description |
|-------|--------|-------------|
| `model` | `response.raw.model` | Model identifier (e.g., `"gpt-4"`) [backend/chainlit/llama_index/callbacks.py:173]() |
| `messages` | `EventPayload.MESSAGES` | List of `GenerationMessage` instances [backend/chainlit/llama_index/callbacks.py:151-158]() |
| `message_completion` | `response.message` | Assistant's response message [backend/chainlit/llama_index/callbacks.py:180-183]() |
| `token_count` | `self.total_llm_token_count` | Total token count [backend/chainlit/llama_index/callbacks.py:171]() |

Sources: [backend/chainlit/llama_index/callbacks.py:146-194]()

---

## Usage Example

The integration is used by instantiating `cl.LlamaIndexCallbackHandler` and passing it to the LlamaIndex `CallbackManager`.

```python
import chainlit as cl
from llama_index.core.callbacks import CallbackManager
from llama_index.core.schema import NodeWithScore, TextNode

@cl.on_chat_start
async def start():
    # Create the callback handler
    cb_handler = cl.LlamaIndexCallbackHandler()
    
    # Pass callback handler to query engine or workflow
    # query_engine = index.as_query_engine(
    #     callback_manager=CallbackManager([cb_handler])
    # )
```

Sources: [cypress/e2e/llama_index_cb/main.py:8-14]()

---

## Event Lifecycle Management

The handler manages step state dynamically across start and end hooks:

| Phase | Action | Implementation Code |
|-------|--------|---------------------|
| Event Start | Create `Step`, send to UI, store in internal mapping | `self.steps[event_id] = step` [backend/chainlit/llama_index/callbacks.py:84-87]() |
| Event End | Retrieve from `self.steps`, attach elements/generations, update UI, finalize | `step.end = utc_now()` [backend/chainlit/llama_index/callbacks.py:98-144]() |

Sources: [backend/chainlit/llama_index/callbacks.py:49-206]()

---

# Page: Direct LLM Instrumentation

# DirectLLMInstrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [backend/chainlit/cache.py](backend/chainlit/cache.py)
- [backend/chainlit/mistralai/__init__.py](backend/chainlit/mistralai/__init__.py)
- [backend/chainlit/openai/__init__.py](backend/chainlit/openai/__init__.py)
- [backend/tests/langchain/test_sync_callback.py](backend/tests/langchain/test_sync_callback.py)
- [backend/tests/test_cache.py](backend/tests/test_cache.py)

</details>



This document describes how Chainlit directly instruments LLM provider SDKs (`openai` and `mistralai`) to automatically capture generation metadata and create `Step` objects without manual intervention. For framework-level callback integrations, see [7.1 LangChain Integration]() and [7.2 LlamaIndex Integration]().

## Overview

Direct LLM instrumentation wraps native SDK calls from LLM providers to intercept API requests and responses. This mechanism allows Chainlit to:

- Capture generation metadata (models, token counts, execution timing) transparently.
- Automatically construct `Step` objects for every LLM invocation.
- Maintain robust parent-child step relationships via execution context.
- Support both chat and text completion endpoints.

This functionality is implemented via two primary modules:
- OpenAI instrumentation: `instrument_openai()` [backend/chainlit/openai/__init__.py:11-53]()
- Mistral AI instrumentation: `instrument_mistralai()` [backend/chainlit/mistralai/__init__.py:11-50]()

Both functions rely on the underlying `literalai` instrumentation library to intercept SDK calls and supply a custom callback function that formats and dispatches Chainlit `Step` instances.

Sources: [backend/chainlit/openai/__init__.py:1-53](), [backend/chainlit/mistralai/__init__.py:1-50]()

## Architecture

The diagram below maps user application code and native SDK calls to the internal Chainlit instrumentation and context management entities.

### Instrumentation Flow

```mermaid
graph TB
    subgraph "User Code Space"
        UserApp["User Application<br/>@cl.on_message"]
        OpenAICall["openai.chat.completions.create()"]
        MistralCall["mistralai.chat.complete()"]
    end
    
    subgraph "Chainlit Instrumentation Layer"
        InstrumentOpenAI["instrument_openai()"]
        InstrumentMistral["instrument_mistralai()"]
        OnNewGenOpenAI["on_new_generation (OpenAI)"]
        OnNewGenMistral["on_new_generation (Mistral)"]
    end
    
    subgraph "LiteralAI Instrumentation"
        LiteralOpenAI["literalai.instrumentation.openai"]
        LiteralMistral["literalai.instrumentation.mistralai"]
    end
    
    subgraph "Context Management"
        LocalSteps["local_steps ContextVar"]
        GetContext["get_context()"]
    end
    
    subgraph "Step Creation"
        StepClass["Step class"]
        GenerationObj["ChatGeneration / CompletionGeneration"]
        StepSend["step.send()"]
    end
    
    UserApp --> InstrumentOpenAI
    UserApp --> InstrumentMistral
    
    InstrumentOpenAI --> LiteralOpenAI
    InstrumentMistral --> LiteralMistral
    
    LiteralOpenAI --> OnNewGenOpenAI
    LiteralMistral --> OnNewGenMistral
    
    OnNewGenOpenAI --> LocalSteps
    OnNewGenMistral --> GetContext
    
    OnNewGenOpenAI --> GenerationObj
    OnNewGenMistral --> GenerationObj
    
    GenerationObj --> StepClass
    StepClass --> StepSend
    
    OpenAICall -.-> LiteralOpenAI
    MistralCall -.-> LiteralMistral
```

Sources: [backend/chainlit/openai/__init__.py:11-53](), [backend/chainlit/mistralai/__init__.py:11-50](), [backend/chainlit/context.py:1-20]()

## OpenAI Instrumentation

### Activation

The `instrument_openai()` function must be invoked during application startup. It validates that the installed OpenAI SDK is version `1.0.0` or greater using `check_module_version` [backend/chainlit/openai/__init__.py:11-15]().

```python
import chainlit as cl

cl.instrument_openai()

@cl.on_message
async def main(message: cl.Message):
    from openai import AsyncOpenAI
    client = AsyncOpenAI()
    response = await client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": message.content}]
    )
    await cl.Message(content=response.choices[0].message.content).send()
```

### Implementation Details

When an OpenAI call finishes, the `literalai` package invokes an internal `on_new_generation` callback [backend/chainlit/openai/__init__.py:19-53]() containing the `generation` payload and execution `timing` metrics [backend/chainlit/openai/__init__.py:19-20](). 

The callback retrieves any preceding steps from `local_steps.get()` to assign the `parent_id` [backend/chainlit/openai/__init__.py:22-24](), instantiates a `Step` of type `"llm"` [backend/chainlit/openai/__init__.py:26-30](), maps inputs and outputs [backend/chainlit/openai/__init__.py:44-49](), and schedules step persistence asynchronously [backend/chainlit/openai/__init__.py:51-51]().

Sources: [backend/chainlit/openai/__init__.py:11-53]()

## Mistral AI Instrumentation

### Activation

Similarly, `instrument_mistralai()` activates interception for Mistral AI API calls [backend/chainlit/mistralai/__init__.py:11-50]().

```python
import chainlit as cl

cl.instrument_mistralai()

@cl.on_message
async def main(message: cl.Message):
    from mistralai.client import MistralClient
    client = MistralClient()
    response = client.chat(
        model="mistral-tiny",
        messages=[{"role": "user", "content": message.content}]
    )
    await cl.Message(content=response.choices[0].message.content).send()
```

### Implementation Differences

Mistral instrumentation follows an identical pattern for generation processing and step creation, but resolves parent step hierarchy by inspecting `get_context().current_step` instead of `local_steps` [backend/chainlit/mistralai/__init__.py:17-21]().

Sources: [backend/chainlit/mistralai/__init__.py:11-50]()

## Context Management and Step Hierarchy

### Automatic Parent Resolution

The sequence below details how parent steps are identified and bound during direct instrumentation callbacks.

```mermaid
sequenceDiagram
    participant UC as "User Code"
    participant SDK as "Patched LLM SDK"
    participant CB as "on_new_generation"
    participant LS as "local_steps (ContextVar)"
    participant CTX as "get_context()"
    participant ST as "Step"
    
    UC->>SDK: "API Request"
    SDK->>CB: "on_new_generation(generation, timing)"
    
    alt OpenAI Instrumentation
        CB->>LS: "local_steps.get()"
        LS-->>CB: "previous_steps list"
        CB->>CB: "parent_id = previous_steps[-1].id"
    else Mistral AI Instrumentation
        CB->>CTX: "get_context()"
        CTX-->>CB: "Context object"
        CB->>CB: "parent_id = context.current_step.id"
    end
    
    CB->>ST: "Step(name, type='llm', parent_id=parent_id)"
    CB->>ST: "asyncio.create_task(step.send())"
```

Sources: [backend/chainlit/openai/__init__.py:22-24](), [backend/chainlit/openai/__init__.py:51-51](), [backend/chainlit/mistralai/__init__.py:17-21]()

## Generation Metadata Capture

Instrumentation extracts structured data from `literalai` generation objects, populating step inputs, outputs, and timings.

| Generation Type | Source Attributes | Step Mapping | Source Reference |
|-----------------|-------------------|--------------|------------------|
| `ChatGeneration` | `messages`, `message_completion` | `step.input`, `step.output` | [backend/chainlit/openai/__init__.py:44-46]() |
| `CompletionGeneration` | `prompt`, `completion` | `step.input`, `step.output` | [backend/chainlit/openai/__init__.py:47-49]() |

Timestamps (`timing` dictionary containing start/end floats) are converted to UTC strings via `timestamp_utc()` before assignment to `step.start` and `step.end` [backend/chainlit/openai/__init__.py:33-42](), [backend/chainlit/utils.py:8-8]().

Sources: [backend/chainlit/openai/__init__.py:19-52](), [backend/chainlit/mistralai/__init__.py:14-49]()

---

# Page: Generation Metadata

# Generation Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



## Purpose and Scope

Generation Metadata refers to the structured data captured during Large Language Model (LLM) interactions in Chainlit. This metadata includes model information, token counts, timing metrics, provider details, and invocation parameters. The system records this information for both chat-based and completion-based generations, enabling observability, debugging, and analytics of LLM calls.

For information about the Step abstraction that contains generation metadata, see [Step and Message System](). For LLM integration mechanisms, see [LLM Integration]().

## Generation Data Types

Chainlit uses two primary data structures from the `literalai` library to represent LLM generation metadata:

### ChatGeneration

`ChatGeneration` represents chat-based LLM interactions where the input consists of a sequence of messages and the output is a single message completion. This structure captures:

| Field | Type | Description |
|-------|------|-------------|
| `provider` | `str` | LLM provider name (e.g., "openai", "anthropic") |
| `model` | `str` | Model identifier (e.g., "gpt-4", "claude-3") |
| `messages` | `List[GenerationMessage]` | Input message sequence |
| `message_completion` | `GenerationMessage` | Generated response message |
| `tools` | `List[Dict]` | Available tools/functions |
| `settings` | `Dict` | Model invocation parameters |
| `variables` | `Dict[str, str]` | Template variables used |
| `duration` | `float` | Total generation time in seconds |
| `token_count` | `int` | Total tokens processed |
| `token_throughput_in_s` | `float` | Tokens per second |
| `tt_first_token` | `float` | Time to first token in milliseconds |
| `prompt_id` | `str` | Prompt template identifier (optional) |

### CompletionGeneration

`CompletionGeneration` represents completion-based LLM interactions where the input is a single prompt string:

| Field | Type | Description |
|-------|-------------------|
| `provider` | `str` | LLM provider name |
| `model` | `str` | Model identifier |
| `prompt` | `str` | Input prompt text |
| `completion` | `str` | Generated completion text |
| `settings` | `Dict` | Model invocation parameters |
| `variables` | `Dict[str, str]` | Template variables used |
| `duration` | `float` | Total generation time in seconds |
| `token_count` | `int` | Total tokens processed |
| `token_throughput_in_s` | `float` | Tokens per second |
| `tt_first_token` | `float` | Time to first token in milliseconds |

Sources: [backend/chainlit/langchain/callbacks.py:11-12](), [backend/chainlit/langchain/callbacks.py:94-106](), [backend/chainlit/llama_index/callbacks.py:3-4]()

## Generation Metadata in Step Objects

### Step.generation Field

The `Step` class includes an optional `generation` field that stores generation metadata using the `BaseGeneration` type from Literal AI:

```python
generation: Optional[BaseGeneration]
```
[backend/chainlit/step.py:192-192]()

This field is populated by LLM integration handlers and persisted as part of the step dictionary.

Title: Step Generation Serialization Flow
```mermaid
graph TB
    subgraph "Step[backend/chainlit/step.py]"
        StepFields["Step Fields<br/>name, type, input, output"]
        Generation["generation: BaseGeneration"]
    end
    
    subgraph "Serialization"
        ToDict["Step.to_dict()"]
        StepDict["StepDict[backend/chainlit/step.py]"]
        GenDict["generation: Dict"]
    end
    
    subgraph "Persistence & Display"
        DataLayer["BaseDataLayer[backend/chainlit/data/__init__.py]<br/>create_step/update_step"]
        Emitter["ChainlitEmitter[backend/chainlit/emitter.py]<br/>send_step/update_step"]
        UI["Frontend UI[frontend/src/components/chat/Messages/Message/Step.tsx]<br/>Generation Display"]
    end
    
    StepFields --> ToDict
    Generation --> ToDict
    ToDict --> StepDict
    StepDict --> GenDict
    
    StepDict --> DataLayer
    StepDict --> Emitter
    Emitter --> UI
```

Sources: [backend/chainlit/step.py:192](), [backend/chainlit/step.py:308](), [backend/chainlit/message.py:78-96]()

## Generation Capture by Integration

### LangChain Integration

The `LangchainTracer` class (which extends `GenerationHelper`) tracks generation metadata throughout LangChain execution:

Title: LangChain Generation Lifecycle
```mermaid
graph TB
    subgraph "Generation Tracking Initialization"
        OnChatStart["on_chat_model_start()[backend/chainlit/langchain/callbacks.py]"]
        OnLLMStart["on_llm_start()[backend/chainlit/langchain/callbacks.py]"]
        ChatGenStart["chat_generations[run_id]<br/>start, token_count, tt_first_token"]
        CompGenStart["completion_generations[run_id]<br/>start, token_count, tt_first_token"]
    end
    
    subgraph "Token Streaming"
        OnNewToken["on_llm_new_token()[backend/chainlit/langchain/callbacks.py]"]
        UpdateCount["token_count += 1"]
        CalcTTFT["tt_first_token = time - start"]
    end
    
    subgraph "Generation Finalization"
        OnRunUpdate["_on_run_update()[backend/chainlit/langchain/callbacks.py]"]
        BuildSettings["_build_llm_settings()[backend/chainlit/langchain/callbacks.py]"]
        CreateGen["ChatGeneration or<br/>CompletionGeneration"]
        AttachToStep["step.generation = gen"]
    end
    
    OnChatStart --> ChatGenStart
    OnLLMStart --> CompGenStart
    
    ChatGenStart --> OnNewToken
    CompGenStart --> OnNewToken
    OnNewToken --> UpdateCount
    UpdateCount --> CalcTTFT
    
    OnNewToken --> OnRunUpdate
    OnRunUpdate --> BuildSettings
    BuildSettings --> CreateGen
    CreateGen --> AttachToStep
```

Sources: [backend/chainlit/langchain/callbacks.py:108-116](), [backend/chainlit/langchain/callbacks.py:364-656]()

### LlamaIndex Integration

The `LlamaIndexCallbackHandler` captures generation metadata during LLM events:

Title: LlamaIndex Generation Extraction
```mermaid
graph LR
    subgraph "Event Flow"
        OnStart["on_event_start()[backend/chainlit/llama_index/callbacks.py]<br/>CBEventType.LLM"]
        CreateStep["Step(type='llm')[backend/chainlit/step.py]"]
        OnEnd["on_event_end()[backend/chainlit/llama_index/callbacks.py]<br/>CBEventType.LLM"]
    end
    
    subgraph "Metadata Extraction"
        GetMessages["payload[EventPayload.MESSAGES]"]
        GetPrompt["payload[EventPayload.PROMPT]"]
        GetResponse["payload[EventPayload.RESPONSE]"]
        GetModel["response.raw.model"]
    end
    
    subgraph "Generation Object"
        BuildChat["ChatGeneration[literalai]"]
        BuildComp["CompletionGeneration[literalai]"]
        TokenCount["token_count from<br/>TokenCountingHandler"]
    end
    
    OnStart --> CreateStep
    CreateStep --> OnEnd
    OnEnd --> GetMessages
    OnEnd --> GetPrompt
    OnEnd --> GetResponse
    GetResponse --> GetModel
    
    GetMessages --> BuildChat
    GetPrompt --> BuildComp
    TokenCount --> BuildChat
    TokenCount --> BuildComp
    
    BuildChat --> StepGen["step.generation"]
    BuildComp --> StepGen
```

Sources: [backend/chainlit/llama_index/callbacks.py:23-201]()

## Timing and Performance Metrics

### Time to First Token (TTFT)

Time to First Token measures the latency between request submission and the first response token. This metric is critical for perceived responsiveness in streaming scenarios.

Sources: [backend/chainlit/langchain/callbacks.py:445-447]()

### Token Throughput

Token throughput measures tokens generated per second, indicating generation speed. The throughput is calculated only if both duration and token_count are non-zero, preventing division by zero errors.

Sources: [backend/chainlit/langchain/callbacks.py:377-382](), [backend/chainlit/langchain/callbacks.py:425-447](), [backend/chainlit/langchain/callbacks.py:592-611]()

Title: Duration Calculation Logic
```mermaid
graph LR
    Start["Generation Start<br/>time.time()"]
    TokenStream["Token Streaming<br/>token_count++"]
    End["Generation End<br/>time.time()"]
    
    CalcDuration["duration = end - start"]
    CalcThroughput["throughput = tokens / duration"]
    
    Start --> TokenStream
    TokenStream --> End
    End --> CalcDuration
    CalcDuration --> CalcThroughput
```

Sources: [backend/chainlit/langchain/callbacks.py:377-382](), [backend/chainlit/langchain/callbacks.py:425-447](), [backend/chainlit/langchain/callbacks.py:592-611]()

## Settings and Variables

### Model Settings Extraction

The `_build_llm_settings()` method extracts comprehensive invocation parameters, normalizing model names and formatting tool definitions uniformly.

Sources: [backend/chainlit/langchain/callbacks.py:256-295](), [backend/chainlit/langchain/callbacks.py:588-589]()

## Message Conversion

### LangChain Message to GenerationMessage

Messages are mapped from LangChain message types to standardized roles (`user`, `system`, `function`, `tool`, `assistant`) and handles complex multi-part content structures including `tool_use`.

Sources: [backend/chainlit/langchain/callbacks.py:144-200]()

## Generation Serialization and Persistence

When a `Step` is serialized via `to_dict()`, the generation field is mapped to its dictionary representation and routed to the data layer and UI emitters.

Sources: [backend/chainlit/step.py:289-310](), [backend/chainlit/step.py:322-338](), [backend/chainlit/step.py:373-380]()

## Generation Metadata Flow Summary

Title: System-wide Metadata Data Flow
```mermaid
graph TB
    subgraph "LLM Call (Natural Language Space)"
        Invoke["LLM Invocation<br/>(LangChain/LlamaIndex)"]
        StreamTokens["Token Streaming<br/>Track: count, timing"]
        Complete["Generation Complete<br/>Calculate: duration, throughput"]
    end
    
    subgraph "Metadata Construction (Code Entity Space)"
        ExtractSettings["GenerationHelper._build_llm_settings()[backend/chainlit/langchain/callbacks.py]"]
        ConvertMessages["GenerationHelper._convert_message_dict()[backend/chainlit/langchain/callbacks.py]"]
        BuildGen["ChatGeneration or<br/>CompletionGeneration[literalai]"]
    end
    
    subgraph "Step Integration"
        CreateUpdateStep["Step Object[backend/chainlit/step.py]"]
        AttachGen["step.generation = gen"]
        SerializeDict["Step.to_dict()<br/>generation: Dict"]
    end
    
    subgraph "Persistence & Display"
        DataLayer["BaseDataLayer.create_step()[backend/chainlit/data/__init__.py]"]
        EmitToUI["ChainlitEmitter.send_step()[backend/chainlit/emitter.py]"]
        RenderUI["React Step Component[frontend/src/components/chat/Messages/Message/Step.tsx]"]
    end
    
    Invoke --> StreamTokens
    StreamTokens --> Complete
    Complete --> ExtractSettings
    Complete --> ConvertMessages
    ExtractSettings --> BuildGen
    ConvertMessages --> BuildGen
    
    BuildGen --> AttachGen
    CreateUpdateStep --> AttachGen
    AttachGen --> SerializeDict
    
    SerializeDict --> DataLayer
    SerializeDict --> EmitToUI
    EmitToUI --> RenderUI
```

Sources: [backend/chainlit/langchain/callbacks.py:571-656](), [backend/chainlit/llama_index/callbacks.py:90-199](), [backend/chainlit/step.py:289-338](), [backend/chainlit/message.py:146-159]()

---

# Page: Semantic Kernel Integration

# Semantic Kernel Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



The Semantic Kernel integration in Chainlit provides automated observability for Microsoft's Semantic Kernel framework. It allows developers to monitor kernel function invocations, tool calls, and plugin executions by automatically wrapping them as Chainlit `Step` entities. This provides a clear visual trace of the agent's reasoning and execution flow in the Chainlit UI.

## Overview

The integration primarily relies on the `SemanticKernelFilter` class, which hooks into the Semantic Kernel's function invocation lifecycle. When a function (native or semantic) is called by the Kernel, the filter captures the input, execution time, and output, then transmits this data to the Chainlit backend to be rendered as a nested step.

### Key Features
- **Automated Step Creation**: Every kernel function call is automatically wrapped in a `cl.Step` [backend/chainlit/step.py:173-215]().
- **Nesting Support**: Correctly handles parent-child relationships between steps when functions call other functions [backend/chainlit/step.py:107-133]().
- **Selective Instrumentation**: Options to exclude specific plugins or functions from being traced via `excluded_plugins` and `excluded_functions`.
- **Metadata Capture**: Captures function arguments as step inputs [backend/chainlit/step.py:121-123]() and return values as step outputs [backend/chainlit/step.py:126-128]().

Sources:
- `backend/chainlit/step.py`: Implementation of the `Step` class and decorator logic [backend/chainlit/step.py:173-300]().
- `backend/chainlit/message.py`: Logic for sending and updating steps via the emitter [backend/chainlit/message.py:100-175]().

---

## Technical Implementation

The integration is designed to be added to a Semantic Kernel `Kernel` instance using the `add_to_kernel` utility function.

### SemanticKernelFilter

The `SemanticKernelFilter` acts as middleware for the Semantic Kernel, implementing the necessary logic to intercept function calls and manage the Chainlit context.

#### Data Flow
1. **Invocation Start**: When a function is invoked, the filter creates a new `cl.Step` [backend/chainlit/step.py:200-215](). The step name is derived from the function or plugin name.
2. **Input Capture**: The arguments passed to the kernel function are flattened and assigned to `step.input` [backend/chainlit/step.py:72-76]().
3. **Execution**: The original kernel function executes.
4. **Output Capture**: The result of the function is captured and assigned to `step.output` [backend/chainlit/step.py:126-128]().
5. **Step Finalization**: The step is sent to the UI via the `ChainlitEmitter` [backend/chainlit/message.py:173]().

### Configuration Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `excluded_plugins` | `List[str]` | A list of plugin names that should not be wrapped as steps. |
| `excluded_functions` | `List[str]` | A list of specific function names to ignore. |

Sources:
- `backend/chainlit/step.py`: `Step` creation and input flattening [backend/chainlit/step.py:72-123]().
- `backend/chainlit/message.py`: Step emission and persistence logic [backend/chainlit/message.py:145-175]().

---

## Architecture Diagrams

### Entity Mapping: Semantic Kernel to Chainlit
This diagram illustrates how Semantic Kernel concepts are mapped to Chainlit code entities during an execution cycle.

```mermaid
graph TD
    subgraph "Semantic_Kernel_Space"
        SK_Kernel["Kernel_Instance"]
        SK_Function["KernelFunction.invoke()"]
        SK_Plugin["KernelPlugin"]
    end

    subgraph "Chainlit_Code_Entity_Space"
        CL_Filter["SemanticKernelFilter"]
        CL_Step["chainlit.step.Step"]
        CL_Emitter["chainlit.context.context.emitter"]
        CL_Context["chainlit.context.context"]
        CL_LocalSteps["chainlit.context.local_steps"]
    end

    SK_Kernel -- "add_to_kernel()" --> CL_Filter
    SK_Function -- "Triggers" --> CL_Filter
    CL_Filter -- "Instantiates" --> CL_Step
    CL_Step -- "Reads_parent_from" --> CL_LocalSteps
    CL_Step -- "Uses" --> CL_Context
    CL_Step -- "send()_/_update()" --> CL_Emitter
```
Sources:
- `backend/chainlit/step.py`: `Step` class definition [backend/chainlit/step.py:173]().
- `backend/chainlit/context.py`: Context management for sessions [backend/chainlit/context.py:14]().

### Sequence of Instrumentation
The following sequence shows how a function call is intercepted and converted into a UI Step.

```mermaid
sequenceDiagram
    participant K as "Semantic_Kernel"
    participant F as "SemanticKernelFilter"
    participant S as "chainlit.step.Step"
    participant E as "chainlit.context.context.emitter"
    participant UI as "Chainlit_UI"
    participant LS as "chainlit.context.local_steps"

    K->>F: "on_function_invocation(context)"
    activate F
    F->>LS: "Get_current_parent_step_id"
    F->>S: "Step(name=func_name, type='tool', parent_id=parent_step_id)"
    S->>E: "send_step(step_dict)"
    E->>UI: "step_start" event
    
    F->>K: "Execute original function"
    K-->>F: "Return Result"
    
    F->>S: "step.output = Result"
    F->>S: "step.end = utc_now()"
    F->>S: "step.update()"
    S->>E: "update_step(step_dict)"
    E->>UI: "step_update" event
    deactivate F
```
Sources:
- `backend/chainlit/step.py`: `Step` lifecycle and context manager [backend/chainlit/step.py:107-164]().
- `backend/chainlit/message.py`: `update()` and `send()` methods for persisting steps [backend/chainlit/message.py:100-175]().

---

## Usage Patterns

### add_to_kernel
The recommended way to integrate is using the `add_to_kernel` function, which automatically registers the `SemanticKernelFilter` with the provided Kernel instance.

### Context Management
The integration automatically handles the `ChainlitContext`, ensuring that steps created by the Semantic Kernel are associated with the correct `thread_id` [backend/chainlit/message.py:51]().

If a kernel function is invoked within an existing `cl.Step` (e.g., inside a function decorated with `@cl.step`), the Semantic Kernel steps will automatically be nested under that parent step using the `local_steps` context variable [backend/chainlit/context.py:13](). This relationship is established during the `Step` initialization [backend/chainlit/message.py:50-56]().

Sources:
- `backend/chainlit/context.py`: Definition of `local_steps` and `context` [backend/chainlit/context.py:13-14]().
- `backend/chainlit/message.py`: Post-init logic for parent-child relationship [backend/chainlit/message.py:50-56]().
- `libs/react-client/src/types/step.ts`: Frontend representation of the `IStep` interface including nesting [libs/react-client/src/types/step.ts:15-40]().

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/auth/__init__.py](backend/chainlit/auth/__init__.py)
- [backend/chainlit/auth/cookie.py](backend/chainlit/auth/cookie.py)
- [backend/tests/auth/__init__.py](backend/tests/auth/__init__.py)
- [backend/tests/auth/test_cookie.py](backend/tests/auth/test_cookie.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Chainlit's authentication architecture, which manages user identity and secure session lifecycles. The system is designed to be pluggable, supporting OAuth providers, password-based credentials, and custom header-based authentication.

As a parent page, this section introduces the core concepts and links to detailed child pages:
- **[OAuth Authentication](#8.1)**: Implementation details for `OAuthProvider` classes, supported third-party providers, and the complete OAuth authorization code flow.
- **[Password and JWT Authentication](#8.2)**: Guide to `@cl.password_auth_callback`, JSON Web Token (JWT) encoding/decoding, and cookie-based sessions.
- **[Custom Authentication](#8.3)**: Documentation for `@cl.header_auth_callback`, custom auth logic, and `GenericOAuthProvider`.
- **[Authorization and Permissions](#8.4)**: Access control patterns, thread ownership validation via `is_thread_author`, and the `@cl.on_shared_thread_view` callback.

## Authentication Architecture Overview

Chainlit's authentication system bridges external identity providers and internal session management. When authentication is enabled, Chainlit uses JSON Web Tokens stored in HTTP-only cookies to maintain state across requests.

### Code Entity Relationship: Auth & Session
The following diagram illustrates how authentication entities in the codebase interact with core session management and the data layer.

```mermaid
graph TD
    subgraph "chainlit.auth"
        authenticate_user["authenticate_user()"] --> decode_jwt["decode_jwt()"]
        get_current_user["get_current_user()"] --> authenticate_user
    end

    subgraph "chainlit.auth.cookie"
        OAuth2PasswordBearerWithCookie["OAuth2PasswordBearerWithCookie"] --> get_token_from_cookies["get_token_from_cookies()"]
        set_auth_cookie["set_auth_cookie()"] --> Response_set_cookie["Response.set_cookie()"]
        clear_auth_cookie["clear_auth_cookie()"] --> Response_delete_cookie["Response.delete_cookie()"]
    end

    subgraph "chainlit.data"
        get_data_layer["get_data_layer()"] --> BaseDataLayer["BaseDataLayer"]
        BaseDataLayer --> get_user["get_user()"]
        BaseDataLayer --> create_user["create_user()"]
    end

    authenticate_user -- "Fetch/Create" --> BaseDataLayer
    OAuth2PasswordBearerWithCookie -- "Extract Token" --> authenticate_user
    get_current_user -- "Depends" --> reuseable_oauth["reuseable_oauth"]
    reuseable_oauth -- "is" --> OAuth2PasswordBearerWithCookie
```
**Sources:** [backend/chainlit/auth/__init__.py:18-90](), [backend/chainlit/auth/cookie.py:37-81](), [backend/chainlit/auth/jwt.py:1-40](), [backend/chainlit/data/__init__.py:1-20]()

## Authentication Mechanisms

Chainlit determines if login is required by inspecting the configuration callbacks and environment variables via `require_login()` [backend/chainlit/auth/__init__.py:32-38](). 

### 1. OAuth Authentication
Chainlit supports popular identity providers using the `OAuthProvider` abstraction [backend/chainlit/oauth_providers.py:15-50](). 
*   **Details:** For provider configuration, redirect endpoints, and flow execution, see [OAuth Authentication](#8.1).

### 2. Password and JWT Authentication
For username/password credentials, developers implement `@cl.password_auth_callback` [backend/chainlit/callbacks.py:65-83](). Validated users receive a signed JWT generated via `create_jwt()` [backend/chainlit/auth/jwt.py:19-35]().
*   **Details:** For callback implementation, token encoding, and validation rules, see [Password and JWT Authentication](#8.2).

### 3. Custom Authentication
Environments utilizing proxy-based authentication (such as Cloudflare Access or AWS ALB) can ingest identity headers using `@cl.header_auth_callback` [backend/chainlit/callbacks.py:86-105]().
*   **Details:** For custom header parsing and generic OAuth providers, see [Custom Authentication](#8.3).

## Identity Persistence

When a user successfully authenticates via a token, `authenticate_user()` resolves or creates a persistent record if a data layer is configured [backend/chainlit/auth/__init__.py:58-81]().

```mermaid
sequenceDiagram
    participant Auth as "authenticate_user()"
    participant DL as "BaseDataLayer"
    participant DB as "Database"

    Auth->>Auth: decode_jwt(token)
    Auth->>DL: get_user(user.identifier)
    DL->>DB: Query User
    alt User Not Found
        Auth->>DL: create_user(user)
        DL->>DB: Insert User
    end
    Auth-->>Auth: Return PersistedUser
```
**Sources:** [backend/chainlit/auth/__init__.py:58-81](), [backend/chainlit/user.py:5-15]()

## Cookie Management

The `chainlit.auth.cookie` module handles browser cookie persistence, security attributes, and large token chunking [backend/chainlit/auth/cookie.py:1-209](). Because JWTs can occasionally exceed standard cookie size limits, tokens longer than 3,000 characters are automatically split across numbered cookies (`access_token_0`, `access_token_1`, etc.) and reconstructed upon retrieval [backend/chainlit/auth/cookie.py:121-169]().

```mermaid
graph TD
    subgraph "CookieManagement"
        A[Request] --> B["get_token_from_cookies()"]
        B --> C[Token]
        D[Response] --> E["set_auth_cookie()"]
        E --> F["access_token or access_token_i"]
        D --> G["clear_auth_cookie()"]
        G --> H[Delete Cookies]
        D --> I["set_oauth_state_cookie()"]
        I --> J["oauth_state"]
        A --> K["validate_oauth_state_cookie()"]
        K --> L[State Validation]
    end

    subgraph "CookieSecurity"
        F -- "HttpOnly" --> Sec1[HttpOnly]
        F -- "Secure" --> Sec2[Secure]
        F -- "SameSite" --> Sec3["SameSite=lax/strict/none"]
        F -- "Path" --> Sec4["Path=_cookie_path"]
    end
```
**Sources:** [backend/chainlit/auth/cookie.py:37-169](), [backend/tests/auth/test_cookie.py:47-135]()

## Configuration and Secrets

Authentication requires a shared secret key to sign and verify JWT tokens. This requirement is enforced by `ensure_jwt_secret()` [backend/chainlit/auth/__init__.py:21-25]().

| Environment Variable / Setting | Description | Default / Source |
| :--- | :--- | :--- |
| `CHAINLIT_AUTH_SECRET` | Secret key used for JWT signing and verification | [backend/chainlit/auth/jwt.py:10-17]() |
| `CHAINLIT_AUTH_COOKIE_NAME` | Base name for authentication cookies | `access_token` [backend/chainlit/auth/cookie.py:35]() |
| `CHAINLIT_STATE_COOKIE_LIFETIME` | Expiration window for OAuth state verification cookies | `180` seconds [backend/chainlit/auth/cookie.py:32]() |
| `CHAINLIT_COOKIE_SAMESITE` | SameSite cookie policy (`lax`, `strict`, or `none`) | `lax` [backend/chainlit/auth/cookie.py:15-18]() |
| `CHAINLIT_ROOT_PATH` | Base path used for cookie path restrictions | `/` [backend/chainlit/auth/cookie.py:28-31]() |

**Sources:** [backend/chainlit/auth/jwt.py:10-17](), [backend/chainlit/auth/cookie.py:12-35](), [backend/tests/auth/test_cookie.py:137-163]()

---

# Page: OAuth Authentication

# OAuth Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/oauth_providers.py](backend/chainlit/oauth_providers.py)
- [backend/tests/test_oauth_providers.py](backend/tests/test_oauth_providers.py)

</details>



This document describes Chainlit's OAuth 2.0 authentication system, which enables user login through third-party identity providers. The system supports multiple OAuth providers including GitHub, Google, Azure AD, Okta, Auth0, AWS Cognito, and others through a pluggable architecture.

For password-based and JWT authentication, see [Password and JWT Authentication](8.2). For custom authentication implementations, see [Custom Authentication](8.3). For thread access control, see [Authorization and Permissions](8.4).

## Purpose and Scope

The OAuth authentication system allows Chainlit applications to delegate user authentication to external OAuth 2.0 providers. The system handles the complete OAuth flow: authorization URL generation, token exchange, and user information retrieval. Each provider implementation translates provider-specific responses into a standardized `User` object [backend/chainlit/user.py:6-23]().

Sources: [backend/chainlit/oauth_providers.py:15-50](), [backend/tests/test_oauth_providers.py:28-104]()

---

## OAuth Flow Architecture

The following diagram illustrates the complete OAuth 2.0 authorization code flow as implemented in Chainlit, bridging the frontend React components with the backend FastAPI routes and provider logic.

### Natural Language to Code Entity Mapping: OAuth Flow
```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Frontend as "Login.tsx"
    participant FastAPI as "FastAPI Server"
    participant Provider as "OAuthProvider<br/>(oauth_providers.py)"
    participant IdentityProvider as "External Identity Provider<br/>(GitHub/Google/etc)"

    Browser->>Frontend: "User clicks ProviderButton"
    Frontend->>Frontend: "onOAuthSignIn(provider)"
    Note over Frontend: "window.location.href = <br/>apiClient.getOAuthEndpoint(provider)"
    
    Frontend->>FastAPI: "GET /auth/oauth/{provider}"
    FastAPI->>Provider: "get_oauth_provider(provider)"
    Provider->>Provider: "is_configured()"
    
    Provider->>Provider: "Build authorize_url + authorize_params"
    FastAPI-->>Browser: "HTTP 302: Redirect to authorize_url"
    
    Browser->>IdentityProvider: "GET authorize_url"
    IdentityProvider-->>Browser: "HTTP 302: redirect_uri?code=AUTH_CODE"
    
    Browser->>FastAPI: "GET /auth/oauth/{provider}/callback?code=AUTH_CODE"
    FastAPI->>Provider: "get_token(code, redirect_uri)"
    Provider->>Provider: "get_raw_token_response(code, url)"
    Provider->>IdentityProvider: "POST token_url"
    IdentityProvider-->>Provider: "access_token"
    
    FastAPI->>Provider: "get_user_info(access_token)"
    Provider->>IdentityProvider: "GET userinfo_url"
    IdentityProvider-->>Provider: "User profile JSON"
    Provider->>Provider: "Transform to User object"
    Provider-->>FastAPI: "(raw_user, User)"
    
    FastAPI->>FastAPI: "_authenticate_user(request, user)"
    Note over FastAPI: "Calls create_jwt(user)"
    FastAPI-->>Browser: "Set-Cookie: access_token=JWT"
    
    Note over Browser, Frontend: "Frontend refreshes or redirects"
    Frontend->>FastAPI: "GET /user (via setUserFromAPI)"
    FastAPI-->>Frontend: "IUser object"
```

Sources: [backend/chainlit/oauth_providers.py:15-35]()

---

## OAuthProvider Base Class

The `OAuthProvider` abstract base class defines the interface that all OAuth provider implementations must follow.

### Code Entity Hierarchy
```mermaid
classDiagram
    class OAuthProvider {
        <<interface>>
        +str id
        +List[str] env
        +str client_id
        +str client_secret
        +str authorize_url
        +Dict authorize_params
        +is_configured() bool
        +get_token(code, url) str
        +get_user_info(token) Tuple[Dict, User]
        +get_prompt() Optional[str]
    }
    
    class GithubOAuthProvider {
        +token_url
        +user_info_url
    }
    
    class GoogleOAuthProvider {
        +authorize_url
    }
    
    class AzureADOAuthProvider {
        +token_url
    }
    
    OAuthProvider <|-- GithubOAuthProvider
    OAuthProvider <|-- GoogleOAuthProvider
    OAuthProvider <|-- AzureADOAuthProvider
```

### Core Methods

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `is_configured()` | Checks if all required environment variables are set | [backend/chainlit/oauth_providers.py:24-25]() |
| `get_raw_token_response(code, url)` | Exchanges authorization code for tokens | Abstract; implemented per provider [backend/chainlit/oauth_providers.py:27-28]() |
| `get_token(code, url)` | Extracts access token from raw response | Abstract; implemented per provider [backend/chainlit/oauth_providers.py:30-31]() |
| `get_user_info(token)` | Fetches and maps user profile to `User` class | Abstract; implemented per provider [backend/chainlit/oauth_providers.py:33-34]() |
| `get_prompt()` | Retrieves OAuth prompt parameter from environment | [backend/chainlit/oauth_providers.py:41-49]() |

Sources: [backend/chainlit/oauth_providers.py:15-50](), [backend/tests/test_oauth_providers.py:31-42]()

---

## Supported OAuth Providers

Chainlit provides pre-built implementations. The `providers` list contains the instances available to the server.

| Provider | ID | Key Environment Variables |
|----------|----|---------------------------|
| GitHub | `github` | `OAUTH_GITHUB_CLIENT_ID`, `OAUTH_GITHUB_CLIENT_SECRET` |
| Google | `google` | `OAUTH_GOOGLE_CLIENT_ID`, `OAUTH_GOOGLE_CLIENT_SECRET` |
| Azure AD | `azure-ad` | `OAUTH_AZURE_AD_CLIENT_ID`, `OAUTH_AZURE_AD_CLIENT_SECRET`, `OAUTH_AZURE_AD_TENANT_ID` |

Sources: [backend/chainlit/oauth_providers.py:52-189](), [backend/tests/test_oauth_providers.py:8-24]()

---

## Provider Discovery and Registration

The backend uses discovery functions to manage active providers based on the environment configuration, evaluating `is_configured()` across the registered provider list.

Sources: [backend/chainlit/oauth_providers.py:24-26]()

---

## Token Exchange and User Retrieval

Each provider implements `get_token` and `get_user_info` to handle provider-specific response formats.

### GitHub Implementation
GitHub returns tokens as a query string rather than JSON, requiring `urllib.parse.parse_qs` [backend/chainlit/oauth_providers.py:87](). It also requires a secondary request to `/emails` to retrieve the user's email address [backend/chainlit/oauth_providers.py:105-112]().

### Google Implementation
The Google provider uses `https://oauth2.googleapis.com/token` for exchange and `https://www.googleapis.com/userinfo/v2/me` for user profile retrieval [backend/chainlit/oauth_providers.py:147-163](). It maps the `email` field to the `User` identifier [backend/chainlit/oauth_providers.py:169]().

### Azure AD Implementation
Azure AD supports both multi-tenant (`common`) and single-tenant endpoints based on the `OAUTH_AZURE_AD_ENABLE_SINGLE_TENANT` flag [backend/chainlit/oauth_providers.py:182-189](). It attempts to fetch the user's profile picture from the Microsoft Graph API if available.

Sources: [backend/chainlit/oauth_providers.py:75-189]()

---

## Frontend Integration

The frontend handles OAuth by redirecting the browser to the backend's OAuth initiation endpoint.

1. **Provider Discovery**: The frontend receives the list of configured providers from the server.
2. **Login Interaction**: When a user selects a provider, the frontend initiates a redirect to `/auth/oauth/{provider}`.
3. **Authentication Persistence**: Once the OAuth callback completes, the server calls `_authenticate_user` which sets the `access_token` cookie containing the JWT.
4. **User State**: The frontend verifies the session by calling the `/user` endpoint, which returns the `User` object populated by the OAuth provider.

Sources: [backend/chainlit/oauth_providers.py:113-117]()

---

# Page: Password and JWT Authentication

# Password and JWT Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/auth/__init__.py](backend/chainlit/auth/__init__.py)
- [backend/chainlit/auth/cookie.py](backend/chainlit/auth/cookie.py)
- [backend/tests/auth/__init__.py](backend/tests/auth/__init__.py)
- [backend/tests/auth/test_cookie.py](backend/tests/auth/test_cookie.py)
- [frontend/src/components/LoginForm.tsx](frontend/src/components/LoginForm.tsx)
- [frontend/src/pages/Login.tsx](frontend/src/pages/Login.tsx)
- [libs/react-client/src/api/hooks/auth/config.ts](libs/react-client/src/api/hooks/auth/config.ts)
- [libs/react-client/src/api/hooks/auth/index.ts](libs/react-client/src/api/hooks/auth/index.ts)
- [libs/react-client/src/api/hooks/auth/sessionManagement.ts](libs/react-client/src/api/hooks/auth/sessionManagement.ts)
- [libs/react-client/src/api/hooks/auth/state.ts](libs/react-client/src/api/hooks/auth/state.ts)
- [libs/react-client/src/api/hooks/auth/types.ts](libs/react-client/src/api/hooks/auth/types.ts)
- [libs/react-client/src/api/hooks/auth/userManagement.ts](libs/react-client/src/api/hooks/auth/userManagement.ts)

</details>



This document covers Chainlit's password-based and JWT authentication systems, including user authentication flows, token management, and cookie-based session persistence.

## Overview

Chainlit provides two primary authentication mechanisms for user login:

1.  **Password Authentication**: Traditional username/password login validated via a developer-defined callback (`@cl.password_auth_callback`).
2.  **JWT Authentication**: Token-based authentication used for programmatic access and session management, stored in HTTP-only cookies.

Both methods integrate with Chainlit's user session system and data persistence layer, creating JWT tokens for authenticated sessions and managing user state across requests.

## Authentication Architecture

The following diagram bridges the Natural Language concepts to the specific Code Entities that manage the authentication lifecycle.

```mermaid
graph TB
    subgraph "Frontend (Code Space)"
        LoginForm["LoginForm.tsx"]
        LoginHook["useAuth (auth/index.ts)"]
        ChainlitAPI["ChainlitContext (api/index.ts)"]
    end
    
    subgraph "Backend Auth Layer (Code Space)"
        LoginEndpoint["POST /login"]
        AuthMiddleware["authenticate_user()"]
        PasswordCallback["@cl.password_auth_callback"]
        Bearer["OAuth2PasswordBearerWithCookie"]
    end
    
    subgraph "Token & Cookie Logic (Code Space)"
        CreateJWT["create_jwt()"]
        DecodeJWT["decode_jwt()"]
        SetCookie["set_auth_cookie()"]
        Chunking["_get_chunked_cookie()"]
    end
    
    subgraph "Data & Persistence (Code Space)"
        DataLayer["BaseDataLayer.get_user()"]
        UserSession["user_sessions dict"]
    end
    
    LoginForm -- "apiClient.passwordAuth()" --> ChainlitAPI
    ChainlitAPI -- "Fetch" --> LoginEndpoint
    
    LoginEndpoint -- "calls" --> PasswordCallback
    LoginEndpoint -- "calls" --> SetCookie
    
    SetCookie -- "manages" --> Chunking
    
    Bearer -- "uses" --> DecodeJWT
    AuthMiddleware -- "depends on" --> Bearer
    AuthMiddleware -- "syncs with" --> DataLayer
```

Sources: [backend/chainlit/auth/__init__.py:58-90](), [backend/chainlit/auth/cookie.py:37-81](), [frontend/src/pages/Login.tsx:56-63](), [frontend/src/components/LoginForm.tsx:33-195]()

## Password Authentication Flow

### Frontend Implementation
The `LoginForm` component collects user credentials and invokes the `onPasswordSignIn` handler [frontend/src/components/LoginForm.tsx:61-76](). This calls `apiClient.passwordAuth`, which sends a `FormData` object containing `username` and `password` to the backend [frontend/src/pages/Login.tsx:56-63]().

### Backend Implementation
The backend processes the login request and relies on the `password_auth_callback` to verify credentials.

| Component | Location | Purpose |
| :--- | :--- | :--- |
| `OAuth2PasswordBearerWithCookie` | [backend/chainlit/auth/cookie.py:37-81]() | FastAPI security dependency that checks cookies first, then Authorization headers. |
| `authenticate_user` | [backend/chainlit/auth/__init__.py:58-83]() | Decodes tokens and interacts with the Data Layer to get or create users. |
| `set_auth_cookie` | [backend/chainlit/auth/cookie.py:121-160]() | Securely stores the JWT in the browser, handling chunking if necessary. |

The authentication process verifies the user and, if a `DataLayer` is present, ensures the user is persisted:

```mermaid
sequenceDiagram
    participant U as React Frontend
    participant C as FastAPI Server
    participant CB as @cl.password_auth_callback
    participant DL as DataLayer
    
    U->>C: POST /login (username, password)
    C->>CB: Execute developer logic
    CB-->>C: Return User object
    C->>C: create_jwt(user)
    C->>DL: get_user(identifier)
    alt User Not Found
        C->>DL: create_user(user)
    end
    C->>U: set_auth_cookie (HTTP Only)
```

Sources: [backend/chainlit/auth/__init__.py:58-83](), [backend/chainlit/auth/cookie.py:121-160](), [libs/react-client/src/api/hooks/auth/userManagement.ts:7-29]()

## JWT Management and Security

Chainlit uses JSON Web Tokens (JWT) to maintain stateless authentication. 

### Token Creation and Decoding
Tokens are signed using the `HS256` algorithm. The secret key is retrieved via `get_jwt_secret()`, which requires the `CHAINLIT_AUTH_SECRET` environment variable [backend/chainlit/auth/jwt.py:10-16](). When a token is decoded, it is converted back into a `User` or `PersistedUser` object [backend/chainlit/auth/jwt.py:19-42]().

### Cookie Chunking
To bypass browser limits on cookie size (typically 4KB), Chainlit implements a chunking mechanism in `backend/chainlit/auth/cookie.py`:
*   **Splitting**: If a token exceeds 3000 characters, it is split into multiple cookies named `access_token_0`, `access_token_1`, etc [backend/chainlit/auth/cookie.py:134-149]().
*   **Reconstruction**: The function `_get_chunked_cookie` gathers all parts sorted by index to reconstruct the full token [backend/chainlit/auth/cookie.py:91-106]().
*   **Cleanup**: When setting a new (potentially smaller) token, `set_auth_cookie` identifies and deletes any "leftover" chunks from previous larger tokens to prevent state corruption [backend/chainlit/auth/cookie.py:164-169]().

Sources: [backend/chainlit/auth/cookie.py:91-106](), [backend/chainlit/auth/cookie.py:121-169](), [backend/tests/auth/test_cookie.py:65-134]()

## Frontend Auth State Management

The frontend uses Recoil for managing authentication state and hooks for interaction.

| Hook | File | Purpose |
| :--- | :--- | :--- |
| `useAuth` | [libs/react-client/src/api/hooks/auth/index.ts:7-34]() | Main entry point for auth state, providing `user`, `isAuthenticated`, and `logout`. |
| `useUserManagement` | [libs/react-client/src/api/hooks/auth/userManagement.ts:7-29]() | Synchronizes user data from the `/user` endpoint to the Recoil state. |
| `useSessionManagement` | [libs/react-client/src/api/hooks/auth/sessionManagement.ts:6-21]() | Handles logout by calling the API and clearing local state. |

Sources: [libs/react-client/src/api/hooks/auth/state.ts:4-16](), [libs/react-client/src/api/hooks/auth/config.ts:7-20]()

## Security Configuration

Authentication requirements are determined by the `require_login()` function. It returns `True` if any of the following are configured:
*   `CHAINLIT_CUSTOM_AUTH` environment variable is set [backend/chainlit/auth/__init__.py:34]().
*   `password_auth_callback` is defined [backend/chainlit/auth/__init__.py:35]().
*   `header_auth_callback` is defined [backend/chainlit/auth/__init__.py:36]().
*   OAuth providers are configured via `is_oauth_enabled()` [backend/chainlit/auth/__init__.py:28-38]().

### Cookie Settings
Cookie behavior is controlled via environment variables:
*   `CHAINLIT_COOKIE_SAMESITE`: Defaults to `lax`. Options: `lax`, `strict`, `none` [backend/chainlit/auth/cookie.py:15-18]().
*   `CHAINLIT_AUTH_COOKIE_NAME`: Defaults to `access_token` [backend/chainlit/auth/cookie.py:35]().
*   `CHAINLIT_STATE_COOKIE_LIFETIME`: Defaults to 180 seconds (3 minutes) [backend/chainlit/auth/cookie.py:32-34]().
*   `CHAINLIT_ROOT_PATH`: If set, this value is used as the cookie path. Otherwise, `CHAINLIT_AUTH_COOKIE_PATH` (defaulting to `/`) is used [backend/chainlit/auth/cookie.py:28-31](). This ensures correct cookie deletion, especially in reverse proxy setups [backend/tests/auth/test_cookie.py:137-163]().

Sources: [backend/chainlit/auth/__init__.py:32-38](), [backend/chainlit/auth/cookie.py:15-35](), [backend/tests/auth/test_cookie.py:137-163]()

---

# Page: Custom Authentication

# Custom Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/oauth_providers.py](backend/chainlit/oauth_providers.py)
- [cypress/e2e/chat_profiles/main.py](cypress/e2e/chat_profiles/main.py)
- [cypress/e2e/chat_profiles/spec.cy.ts](cypress/e2e/chat_profiles/spec.cy.ts)
- [cypress/e2e/header_auth/main.py](cypress/e2e/header_auth/main.py)
- [cypress/e2e/password_auth/main.py](cypress/e2e/password_auth/main.py)

</details>



This page documents custom authentication mechanisms in Chainlit beyond the built-in OAuth providers and password authentication. Custom authentication enables integration with proprietary identity systems, API key validation, JWT token verification, and custom header-based authentication schemes.

For standard OAuth providers (GitHub, Google, Azure AD, etc.), see [OAuth Authentication](#8.1). For password and JWT-based sessions, see [Password and JWT Authentication](#8.2).

---

## Overview

Chainlit provides three custom authentication extension points:

1.  **Header-based authentication** - Authenticate users based on HTTP headers (e.g., API keys, custom tokens).
2.  **JWT authentication endpoint** - Accept pre-signed JWT tokens from external identity providers.
3.  **Custom OAuth providers** - Extend the `OAuthProvider` base class or use `GenericOAuthProvider` for proprietary OAuth implementations.

All custom authentication methods ultimately produce a `cl.User` object that is persisted to the data layer and associated with the WebSocket session.

Sources: [backend/chainlit/callbacks.py:86-104](), [backend/chainlit/server.py:561-602](), [backend/chainlit/user.py:10-24]()

---

## Header-Based Authentication

### Purpose and Use Cases

Header-based authentication validates users by inspecting HTTP request headers. Common scenarios include:

*   API key authentication (`X-API-Key` header).
*   Bearer token validation from external auth services.
*   Custom authentication schemes (e.g., HMAC signatures).
*   Service-to-service authentication.

### Implementation

Developers implement the `@cl.header_auth_callback` decorator to define custom header validation logic. The callback receives a `starlette.datastructures.Headers` object containing all HTTP headers from the authentication request.

```python
@cl.header_auth_callback
async def header_auth_callback(headers: Headers) -> Optional[cl.User]:
    # Custom validation logic
    if headers.get("test-header"):
        return cl.User(identifier="admin")
    return None
```

Sources: [backend/chainlit/callbacks.py:86-104](), [cypress/e2e/header_auth/main.py:9-14]()

### HTTP Endpoint and Data Flow

The header authentication callback is invoked via the `/auth/header` POST endpoint.

**Header Auth Data Flow**
```mermaid
sequenceDiagram
    participant Client
    participant FastAPI["FastAPI /auth/header"]
    participant Callback["header_auth_callback"]
    participant Auth["_authenticate_user"]
    participant DataLayer["BaseDataLayer"]
    participant Response

    Client->>FastAPI: POST /auth/header<br/>Headers: {Authorization, X-API-Key, ...}
    FastAPI->>Callback: header_auth_callback(headers)
    
    alt Valid Credentials
        Callback-->>FastAPI: User(identifier="...")
        FastAPI->>Auth: _authenticate_user(user)
        Auth->>DataLayer: create_user(user)
        Auth->>Auth: create_jwt(user)
        Auth->>Response: set_auth_cookie(token)
        Response-->>Client: 200 OK + auth cookie
    else Invalid Credentials
        Callback-->>FastAPI: None
        FastAPI-->>Client: 401 Unauthorized
    end
```

The endpoint implementation checks if `config.code.header_auth_callback` is defined before processing the request.
Sources: [backend/chainlit/server.py:590-602](), [backend/chainlit/config.py:356-400]()

---

## JWT Authentication Endpoint

### Purpose

The `/auth/jwt` endpoint accepts pre-signed JWT tokens from external identity providers, enabling single sign-on (SSO) integration with existing authentication systems.

### Authentication Flow

**JWT Integration Flow**
```mermaid
graph TB
    ExtAuth["External Auth System"]
    Client["Client Application"]
    JWTEndpoint["/auth/jwt Endpoint"]
    DecodeJWT["decode_jwt()"]
    AuthUser["_authenticate_user()"]
    CreateJWT["create_jwt()"]
    Cookie["Set Auth Cookie"]
    
    ExtAuth -->|"1. Issues JWT"| Client
    Client -->|"2. POST /auth/jwt<br/>Authorization: Bearer <jwt>"| JWTEndpoint
    JWTEndpoint -->|"3. Extract token"| DecodeJWT
    DecodeJWT -->|"4. Validate & decode"| AuthUser
    AuthUser -->|"5. Create User"| CreateJWT
    CreateJWT -->|"6. Generate Chainlit JWT"| Cookie
    Cookie -->|"7. Set cookie & return"| Client
```

Sources: [backend/chainlit/server.py:561-587]()

---

## Custom OAuth Providers

### OAuthProvider Base Class

Chainlit's OAuth system is built on an extensible `OAuthProvider` base class. While the framework includes many built-in providers (GitHub, Google, Azure AD, etc.), developers can implement custom providers for proprietary OAuth servers by extending the base class.

**OAuth Provider Hierarchy**
```mermaid
classDiagram
    class OAuthProvider {
        +str id
        +List[str] env
        +str client_id
        +str client_secret
        +str authorize_url
        +Dict authorize_params
        +Optional[str] default_prompt
        +is_configured() bool
        +get_raw_token_response(code, url) dict
        +get_token(code, url) str
        +get_user_info(token) Tuple[Dict, User]
        +get_env_prefix() str
        +get_prompt() Optional[str]
    }
    
    class GithubOAuthProvider {
        +id = "github"
        +env = ["OAUTH_GITHUB_CLIENT_ID", ...]
        +authorize_url = "https://github.com/..."
    }
    
    class GoogleOAuthProvider {
        +id = "google"
        +env = ["OAUTH_GOOGLE_CLIENT_ID", ...]
        +authorize_url = "https://accounts.google.com/..."
    }

    class AzureADOAuthProvider {
        +id = "azure-ad"
        +env = ["OAUTH_AZURE_AD_CLIENT_ID", ...]
        +authorize_url = "https://login.microsoftonline.com/..."
    }
    
    class GenericOAuthProvider {
        +id = "generic"
        +env = ["OAUTH_GENERIC_CLIENT_ID", ...]
    }
    
    OAuthProvider <|-- GithubOAuthProvider
    OAuthProvider <|-- GoogleOAuthProvider
    OAuthProvider <|-- AzureADOAuthProvider
    OAuthProvider <|-- GenericOAuthProvider
```

Sources: [backend/chainlit/oauth_providers.py:15-50](), [backend/chainlit/oauth_providers.py:52-63](), [backend/chainlit/oauth_providers.py:120-125](), [backend/chainlit/oauth_providers.py:175-186](), [backend/chainlit/oauth_providers.py:657-665]()

### Required Methods

To implement a custom OAuth provider, extend `OAuthProvider` and implement these methods:

| Method | Purpose | Return Type |
| :--- | :--- | :--- |
| `get_raw_token_response(code, url)` | Exchange authorization code for raw token response | `dict` |
| `get_token(code, url)` | Extract access token from response | `str` |
| `get_user_info(token)` | Fetch user data using access token | `Tuple[Dict[str, str], User]` |

Sources: [backend/chainlit/oauth_providers.py:27-35]()

### Generic OAuth Provider

The `GenericOAuthProvider` allows for quick integration with standard OAuth2 servers by specifying URLs via environment variables without writing custom Python code. It expects the following environment variables:

*   `OAUTH_GENERIC_CLIENT_ID`
*   `OAUTH_GENERIC_CLIENT_SECRET`
*   `OAUTH_GENERIC_AUTHORIZE_URL`
*   `OAUTH_GENERIC_TOKEN_URL`
*   `OAUTH_GENERIC_USER_INFO_URL`

Sources: [backend/chainlit/oauth_providers.py:657-700]()

---

## Authentication Response Flow

### Common Authentication Pattern

All authentication methods (header, JWT, OAuth) converge on the `_authenticate_user()` helper function defined in `server.py`.

**Auth Convergence Flow**
```mermaid
graph TB
    AuthMethods["Authentication Methods<br/>• /auth/header<br/>• /auth/jwt<br/>• /auth/oauth/.../callback"]
    ValidateUser["Validate User Credentials"]
    CheckUser{"User valid?"}
    PersistUser["Persist User to DataLayer"]
    CreateJWT["create_jwt(user)"]
    SetCookie["set_auth_cookie(response, token)"]
    ReturnResponse["Return Response<br/>{success: true}"]
    Return401["HTTPException(401)"]
    
    AuthMethods --> ValidateUser
    ValidateUser --> CheckUser
    CheckUser -->|Yes| PersistUser
    CheckUser -->|No| Return401
    PersistUser --> CreateJWT
    CreateJWT --> SetCookie
    SetCookie --> ReturnResponse
```

The `_authenticate_user()` function performs these operations:

1.  **Validation**: Raises `HTTPException(401)` if the user is `None`.
2.  **Persistence**: Calls `data_layer.create_user(user)` if a data layer is configured.
3.  **JWT Generation**: Creates a session JWT using `create_jwt(user)`.
4.  **Cookie Setting**: Sets an `httponly` auth cookie with `set_auth_cookie()`.
5.  **Response**: Returns a success response or a redirect.

Sources: [backend/chainlit/server.py:500-527](), [backend/chainlit/server.py:462-487]()

### Configuration Summary

All custom authentication callbacks are registered in the global `config.code` object via decorators:

| Callback | Decorator | Signature |
| :--- | :--- | :--- |
| `header_auth_callback` | `@cl.header_auth_callback` | `async (headers: Headers) -> Optional[User]` |
| `oauth_callback` | `@cl.oauth_callback` | `async (provider_id: str, token: str, raw_user_data: dict, default_user: User, id_token: Optional[str]) -> Optional[User]` |

Sources: [backend/chainlit/config.py:356-400](), [backend/chainlit/callbacks.py:86-133]()

---

# Page: Authorization and Permissions

# Authorization and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [cypress/e2e/custom_element_auth/main.py](cypress/e2e/custom_element_auth/main.py)
- [cypress/e2e/custom_element_auth/spec.cy.ts](cypress/e2e/custom_element_auth/spec.cy.ts)
- [cypress/e2e/custom_element_auth/test.txt](cypress/e2e/custom_element_auth/test.txt)

</details>



## Purpose and Scope

This document describes the authorization and access control mechanisms in Chainlit for protecting user data and resources. It covers thread authorship validation, session-based file access, shared thread authorization, and the customizable permission system through the `@cl.on_shared_thread_view` callback.

For information about authentication (OAuth, password, JWT), see [Authentication](#8). For user identity management, see [Password and JWT Authentication](#8.2).

---

## Overview

Chainlit implements a role-based access control system where:

1.  **Thread Authorship**: Users can only access, modify, or delete threads they created.
2.  **Session-Based Permissions**: Files and elements are scoped to the session that created them.
3.  **Shared Thread Access**: Threads can be explicitly shared with others through metadata flags or custom callbacks.
4.  **Feature Flags**: Access control features can be enabled/disabled via configuration.

The primary enforcement points are HTTP endpoints in the FastAPI server, with authorization checks performed before any data layer operations.

**Sources**: [backend/chainlit/server.py:943-1188]()

---

## Core Authorization Components

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual authorization entities to their specific implementations in the codebase.

**Authorization Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConcept["User Identity"]
        ThreadOwnership["Thread Ownership"]
        SharingPolicy["Sharing Policy"]
        FileAccess["File Access"]
    end

    subgraph "Code Entity Space"
        UserClass["PersistedUser / User<br/>(chainlit.user)"]
        ACLFunc["is_thread_author()<br/>(chainlit.data.acl)"]
        SharedCallback["@cl.on_shared_thread_view<br/>(chainlit.callbacks)"]
        WebSession["WebsocketSession<br/>(chainlit.session)"]
        DataLayer["BaseDataLayer.get_thread()<br/>(chainlit.data.base)"]
    end

    UserConcept -.-> UserClass
    ThreadOwnership -.-> ACLFunc
    ThreadOwnership -.-> DataLayer
    SharingPolicy -.-> SharedCallback
    FileAccess -.-> WebSession

    ACLFunc -->|"validates"| UserClass
    SharedCallback -->|"authorizes"| DataLayer
    WebSession -->|"scopes"| UserClass
```

**Sources**: [backend/chainlit/user.py:1-40](), [backend/chainlit/server.py:58](), [backend/chainlit/callbacks.py:245-256](), [backend/chainlit/user_session.py:1-50]()

---

## Thread Authorship ACL

### The `is_thread_author` Function

The `is_thread_author` function is the primary access control mechanism for thread operations. It verifies that a user identifier matches the thread's owner.

**Import and Usage**:
- Imported from: [backend/chainlit/server.py:58]() as `from chainlit.data.acl import is_thread_author`
- Signature: `async def is_thread_author(user_identifier: str, thread_id: str)`
- Raises `HTTPException(status_code=401)` if the user is not the thread author.

### Endpoints Protected by Thread Authorship

| Endpoint | Method | Purpose | Authorization Check |
|----------|--------|---------|-------------------|
| `/project/thread/{thread_id}` | GET | Retrieve thread | `is_thread_author` |
| `/project/thread/{thread_id}/element/{element_id}` | GET | Retrieve element | `is_thread_author` |
| `/project/thread` | PUT | Rename thread | `is_thread_author` |
| `/project/thread/share` | PUT | Share/unshare thread | `is_thread_author` |
| `/project/thread` | DELETE | Delete thread | `is_thread_author` |

**Example from `get_thread` endpoint**:
```python
# backend/chainlit/server.py:943-962
@router.get("/project/thread/{thread_id}")
async def get_thread(
    request: Request,
    thread_id: str,
    current_user: UserParam,
):
    # ...
    await is_thread_author(current_user.identifier, thread_id)
    # ...
```

**Sources**: [backend/chainlit/server.py:943-962](), [backend/chainlit/server.py:1018-1038](), [backend/chainlit/server.py:1121-1144](), [backend/chainlit/server.py:1146-1175](), [backend/chainlit/server.py:1177-1188]()

---

## Session-Based File and Element Access

### File Access Control

Files uploaded during a session are only accessible by the user who owns that session. This prevents cross-user file access.

**File Retrieval Flow**
```mermaid
sequenceDiagram
    participant Client
    participant HTTPEndpoint as "FastAPI /project/file/{file_id}"
    participant Session as WebsocketSession
    participant Auth as get_current_user()
    
    Client->>HTTPEndpoint: GET /project/file/{file_id}?session_id=...
    HTTPEndpoint->>Session: WebsocketSession.get_by_id(session_id)
    
    alt Session not found
        HTTPEndpoint-->>Client: 401 Unauthorized
    end
    
    HTTPEndpoint->>Auth: get_current_user()
    HTTPEndpoint->>HTTPEndpoint: Check current_user.identifier<br/>== session.user.identifier
    
    alt User mismatch
        HTTPEndpoint-->>Client: 401 Unauthorized
    end
    
    HTTPEndpoint->>Session: Retrieve file from session.files
    HTTPEndpoint-->>Client: 200 OK + File Content
```

**Implementation**:
[backend/chainlit/server.py:1230-1276]() implements file access control:
- Line 1245: `session = WebsocketSession.get_by_id(session_id)`
- Lines 1259-1266: Checks `current_user.identifier == session.user.identifier`

**Sources**: [backend/chainlit/server.py:1230-1276]()

### Element Modification Access Control

Custom elements can only be updated or deleted by the session owner.

**Update Element Authorization** [backend/chainlit/server.py:1040-1073]():
- Validates `context.session.user.identifier == current_user.identifier`.
- Only custom elements support deletion through HTTP endpoints.

**Sources**: [backend/chainlit/server.py:1040-1073](), [backend/chainlit/server.py:1075-1119]()

---

## Thread Sharing Authorization

Thread sharing allows users to grant read-only access to their threads. This is implemented through a combination of metadata flags and customizable callbacks.

### Components of Thread Sharing

1.  **Feature Flag**: `config.features.allow_thread_sharing` [backend/chainlit/config.py:116]()
2.  **Metadata Flag**: `thread.metadata.is_shared` (boolean).
3.  **Callback**: `@cl.on_shared_thread_view` for custom authorization logic [backend/chainlit/callbacks.py:245]().
4.  **Endpoint**: `/project/share/{thread_id}` for viewing shared threads [backend/chainlit/server.py:964]().

### Shared Thread Access Decision Logic

**Shared Thread Authorization Flow**
```mermaid
graph TB
    Request["GET /project/share/{thread_id}"]
    FetchThread["DataLayer.get_thread(thread_id)"]
    
    subgraph AuthLogic["Authorization Checks"]
        CheckCallback{"on_shared_thread_view<br/>defined?"}
        CallCallback["await on_shared_thread_view()"]
        CheckSharedFlag{"metadata.is_shared == True?"}
    end
    
    StripSensitive["Strip sensitive metadata:<br/>chat_profile, chat_settings, env"]
    Return200["200 OK + Thread Data"]
    Return404["404: Thread not found"]
    
    Request --> FetchThread
    FetchThread --> CheckCallback
    CheckCallback -->|"Yes"| CallCallback
    CheckCallback -->|"No"| CheckSharedFlag
    CallCallback --> CheckSharedFlag
    CheckSharedFlag -->|"Either True"| StripSensitive
    CheckSharedFlag -->|"Both False"| Return404
    StripSensitive --> Return200
```

**Key Implementation Details**:
-   **Anonymous Access**: The shared thread endpoint does not require the caller to be authenticated [backend/chainlit/server.py:982]().
-   **Metadata Stripping**: Sensitive fields like `chat_profile`, `chat_settings`, and `env` are removed before the thread is returned [backend/chainlit/server.py:1011-1013]().

**Sources**: [backend/chainlit/server.py:964-1016](), [backend/chainlit/config.py:116]()

---

## Custom Authorization with `@cl.on_shared_thread_view`

The `@cl.on_shared_thread_view` decorator allows developers to implement custom authorization logic for shared threads.

**Callback Definition** [backend/chainlit/callbacks.py:245-256]():
```python
def on_shared_thread_view(
    func: Callable[[ThreadDict, Optional[User]], Awaitable[bool]],
) -> Callable[[ThreadDict, Optional[User]], Awaitable[bool]]:
    """Hook to authorize viewing a shared thread."""
    config.code.on_shared_thread_view = wrap_user_function(func)
    return func
```

**Exception Handling**:
If the callback raises an exception, the server catches it and treats it as `user_can_view = False` [backend/chainlit/server.py:997-1003]().

**Sources**: [backend/chainlit/callbacks.py:245-256](), [backend/chainlit/server.py:997-1003]()

---

## Feature Flags for Authorization

### `allow_thread_sharing` Feature Flag

Thread sharing can be enabled or disabled via configuration [backend/chainlit/config.py:116]().

**Config TOML**:
```toml
[features]
allow_thread_sharing = false
```

The feature is enabled in the UI only when **both** the flag is `true` and the `@cl.on_shared_thread_view` callback is defined [backend/chainlit/server.py:848-853]().

**Sources**: [backend/chainlit/config.py:116](), [backend/chainlit/server.py:848-853]()

---

## Authorization Flow Summary

```mermaid
graph TB
    Request["Incoming HTTP Request"]
    Authenticate["get_current_user()"]
    
    subgraph "Thread Operations"
        CheckAuthor["is_thread_author()"]
    end
    
    subgraph "File Access"
        SessionCheck["session.user.identifier<br/>== current_user.identifier"]
    end
    
    Request --> Authenticate
    Authenticate --> CheckAuthor
    Authenticate --> SessionCheck
```

**Sources**: [backend/chainlit/server.py:943-1188]()

---

## HTTP Status Codes for Authorization

| Status Code | Meaning | When Used |
|-------------|---------|-----------|
| 401 Unauthorized | Authentication failure | User not authenticated or identifier mismatch [backend/chainlit/server.py:956]() |
| 404 Not Found | Resource not found | Thread/file doesn't exist or access denied (deliberately ambiguous) [backend/chainlit/server.py:1009]() |

**Sources**: [backend/chainlit/server.py:943-1188]()

---

# Page: Platform Integrations

# Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/discord/app.py](backend/chainlit/discord/app.py)
- [backend/chainlit/slack/app.py](backend/chainlit/slack/app.py)
- [backend/chainlit/teams/app.py](backend/chainlit/teams/app.py)
- [backend/tests/test_teams_adapter.py](backend/tests/test_teams_adapter.py)

</details>



## Purpose and Scope

This document describes how Chainlit integrates with external platforms and protocols to extend conversational AI applications beyond the web UI. Platform integrations enable Chainlit applications to be deployed as bots on messaging platforms (Slack, Discord, Teams) and to connect with external services via the Model Context Protocol (MCP).

For information about authentication with OAuth providers, see [Authentication](#8). For details on the data layer and storage providers, see [Data Layer](#6).

---

## Integration Architecture Overview

Chainlit supports two categories of platform integrations:

| Integration Category | Platforms/Protocols | Deployment Model |
|---------------------|---------------------|------------------|
| **Messaging Platforms** | Slack, Discord, Microsoft Teams | Bot-based, bidirectional messaging |
| **Model Context Protocol** | stdio, SSE, streamable-http transports | Service connection for tool/resource access |

**Sources:** [backend/chainlit/slack/app.py:124-137](), [backend/chainlit/discord/app.py:127-131](), [backend/chainlit/teams/app.py:129-134]()

---

## Platform Integration Lifecycle

The following diagram illustrates how external platform events are bridged into the Chainlit internal execution context.

### Platform Event Flow

```mermaid
graph TB
    subgraph "External Platforms"
        Slack["Slack API / Socket Mode"]
        Discord["Discord Gateway"]
        Teams["Bot Framework"]
    end
    
    subgraph "Platform Emitters (Code Entity Space)"
        SE["SlackEmitter"]
        DE["DiscordEmitter"]
        TE["TeamsEmitter"]
    end

    subgraph "Chainlit Core"
        CC["ChainlitContext"]
        US["user_session"]
        OM["@cl.on_message"]
    end
    
    Slack -->|"AsyncSocketModeHandler"| SE
    Discord -->|"discord.Client"| DE
    Teams -->|"BotFrameworkAdapter"| TE
    
    SE -->|"init_slack_context()"| CC
    DE -->|"init_discord_context()"| CC
    TE -->|"init_teams_context()"| CC
    
    CC -->|"user_session.set()"| US
    US -->|"Trigger"| OM
```

**Sources:** [backend/chainlit/slack/app.py:130-163](), [backend/chainlit/discord/app.py:130-143](), [backend/chainlit/teams/app.py:133-144]()

---

## Messaging Platform Integrations

Chainlit provides built-in support for integrating with popular messaging platforms, allowing Chainlit applications to function as bots. These integrations handle the specifics of each platform's API, message formats, and interactive elements, translating them into Chainlit's internal `Message` and `Step` abstractions. Each platform integration includes a dedicated `Emitter` class responsible for sending Chainlit events back to the respective messaging platform.

For details, see [Messaging Platform Integrations](#9.1).

### Slack Integration

Chainlit uses the `slack_bolt` library to interface with Slack. It provides a `SlackEmitter` [backend/chainlit/slack/app.py:26-40]() that translates Chainlit steps and elements into Slack blocks and files.

*   **Socket Mode:** Uses `AsyncSocketModeHandler` [backend/chainlit/slack/app.py:130-137]() for real-time communication without a public HTTP endpoint.
*   **Feedback:** Supports thumbs up/down via Slack actions [backend/chainlit/slack/app.py:81-110]().
*   **Context:** `init_slack_context` [backend/chainlit/slack/app.py:140-163]() sets up the `ChainlitContext` with the specific `SlackEmitter`.

**Sources:** [backend/chainlit/slack/app.py:9-11](), [backend/chainlit/slack/app.py:147-154]()

### Discord Integration

The Discord integration utilizes `discord.py`. It features a `DiscordEmitter` [backend/chainlit/discord/app.py:59-62]() and a `FeedbackView` [backend/chainlit/discord/app.py:29-57]() for interactive components.

*   **File Handling:** Supports downloading files from Discord [backend/chainlit/discord/app.py:183-203]() and sending elements back as `discord.File` objects [backend/chainlit/discord/app.py:64-94]().
*   **User Mapping:** Maps Discord users to Chainlit `User` objects with a `discord_` prefix [backend/chainlit/discord/app.py:148-171]().

**Sources:** [backend/chainlit/discord/app.py:12-15](), [backend/chainlit/discord/app.py:133-143]()

### Microsoft Teams Integration

Teams integration is built on the `botbuilder` SDK.

*   **Emitter:** `TeamsEmitter` [backend/chainlit/teams/app.py:44-48]() handles message delivery using `TurnContext`.
*   **Interactive Cards:** Uses `HeroCard` and `CardAction` to provide feedback buttons (👍/👎) [backend/chainlit/teams/app.py:98-118]().
*   **File Persistence:** Downloads attachments from Teams and persists them in the Chainlit session [backend/chainlit/teams/app.py:184-210]().
*   **Adapter Settings:** The `BotFrameworkAdapterSettings` [backend/chainlit/teams/app.py:129-133]() can be configured with `TEAMS_APP_ID`, `TEAMS_APP_PASSWORD`, and optionally `TEAMS_APP_TENANT_ID` for multi-tenant applications [backend/tests/test_teams_adapter.py:18-34]().

**Sources:** [backend/chainlit/teams/app.py:16-30](), [backend/chainlit/teams/app.py:136-144](), [backend/tests/test_teams_adapter.py:18-34]()

---

## Model Context Protocol (MCP)

The Model Context Protocol (MCP) allows Chainlit applications to interact with external services that provide tools or resources. This enables Chainlit to extend its capabilities by integrating with custom backend services.

For details, see [Model Context Protocol (MCP)](#9.2).

Chainlit supports three transport types for MCP, defined in `backend/chainlit/mcp.py`:

1.  **stdio:** Facilitates communication with local subprocesses using standard input/output [backend/chainlit/mcp.py:9-14](). Commands are validated against an allowed list configured in `config.features.mcp.stdio.allowed_executables`.
2.  **SSE (Server-Sent Events):** Provides a unidirectional HTTP-based streaming mechanism from the server to the client [backend/chainlit/mcp.py:16-20]().
3.  **streamable-http:** Offers a bidirectional HTTP transport for more complex interactions [backend/chainlit/mcp.py:23-27]().

### MCP Frontend Integration

The frontend provides a UI for managing MCP connections:
*   **AddForm:** `McpAddForm` allows users to input connection details for different protocols.
*   **API Client:** `ExtendedChainlitAPI` includes methods like `connectStreamableHttpMCP` to initiate backend connections.
*   **State:** Connection statuses (connecting, connected, failed) are tracked in the `mcpState` Recoil atom.

### MCP System Diagram

```mermaid
graph LR
    subgraph "Frontend (React)"
        McpButton["McpButton Component"]
        McpAddForm["McpAddForm"]
        API["ExtendedChainlitAPI"]
    end

    subgraph "Backend (Python)"
        MCP_Validator["validate_mcp_command()"]
        StdioConn["StdioMcpConnection"]
        SseConn["SseMcpConnection"]
        HttpConn["HttpMcpConnection"]
    end

    McpButton --> McpAddForm
    McpAddForm --> API
    API -->|"POST /mcp"| MCP_Validator
    MCP_Validator --> StdioConn
    MCP_Validator --> SseConn
    MCP_Validator --> HttpConn
```

**Sources:** [backend/chainlit/mcp.py:9-30]()

---

## Platform Configuration Reference

### Environment Variables

| Variable | Platform | Purpose |
|----------|----------|---------|
| `SLACK_BOT_TOKEN` | Slack | Bot authentication token [backend/chainlit/slack/app.py:125]() |
| `SLACK_WEBSOCKET_TOKEN` | Slack | Token for Socket Mode connections [backend/chainlit/slack/app.py:136]() |
| `DISCORD_BOT_TOKEN` | Discord | Bot authentication token [backend/chainlit/discord/app.py:130]() |
| `TEAMS_APP_ID` | Teams | Microsoft Teams application ID [backend/chainlit/teams/app.py:130]() |
| `TEAMS_APP_PASSWORD` | Teams | Microsoft Teams application password [backend/chainlit/teams/app.py:131]() |
| `TEAMS_APP_TENANT_ID` | Teams | Optional: Tenant ID for single-tenant Teams applications [backend/chainlit/teams/app.py:132]() |

### MCP Connection Schema

```mermaid
classDiagram
    class McpConnection {
        <<Union>>
    }
    class StdioMcpConnection {
        +str name
        +str command
        +list[str] args
        +Literal clientType = "stdio"
    }
    class SseMcpConnection {
        +str name
        +str url
        +dict headers
        +Literal clientType = "sse"
    }
    class HttpMcpConnection {
        +str name
        +str url
        +dict headers
        +Literal clientType = "streamable-http"
    }
    McpConnection <|-- StdioMcpConnection
    McpConnection <|-- SseMcpConnection
    McpConnection <|-- HttpMcpConnection
```

**Sources:** [backend/chainlit/mcp.py:9-30]()

---

# Page: Messaging Platform Integrations

# Messaging Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/discord/app.py](backend/chainlit/discord/app.py)
- [backend/chainlit/slack/app.py](backend/chainlit/slack/app.py)
- [backend/chainlit/teams/app.py](backend/chainlit/teams/app.py)
- [backend/tests/test_teams_adapter.py](backend/tests/test_teams_adapter.py)

</details>



## Purpose and Scope

This page documents how Chainlit integrates with messaging platforms (Slack, Discord, Microsoft Teams) to serve conversational AI applications as bots. These integrations allow Chainlit applications to run natively within messaging platforms, enabling users to interact with AI assistants through their existing communication tools.

## Architecture Overview

Chainlit supports three messaging platforms through distinct architectural patterns, leveraging a custom `BaseChainlitEmitter` implementation for each to map Chainlit `Step` and `Element` objects to platform-specific message formats.

```mermaid
graph TB
    subgraph "Messaging Platforms"
        SlackAPI["Slack API"]
        DiscordAPI["Discord API"]
        TeamsAPI["Teams Bot Framework"]
    end
    
    subgraph "Chainlit Server Lifespan"
        Lifespan["lifespan() context manager"]
        HTTPServer["FastAPI HTTP Server"]
        
        Lifespan -->|"starts tasks"| DiscordTask["discord_task<br/>asyncio.create_task()"]
        Lifespan -->|"starts tasks"| SlackTask["slack_task<br/>asyncio.create_task()"]
    end
    
    subgraph "Integration Modules"
        SlackApp["chainlit.slack.app<br/>SlackEmitter"]
        DiscordApp["chainlit.discord.app<br/>DiscordEmitter"]
        TeamsApp["chainlit.teams.app<br/>TeamsEmitter"]
    end
    
    subgraph "Environment Configuration"
        SlackEnv["SLACK_BOT_TOKEN<br/>SLACK_WEBSOCKET_TOKEN<br/>SLACK_SIGNING_SECRET"]
        DiscordEnv["DISCORD_BOT_TOKEN"]
        TeamsEnv["TEAMS_APP_ID<br/>TEAMS_APP_PASSWORD<br/>TEAMS_APP_TENANT_ID"]
    end
    
    SlackEnv -->|"Socket Mode"| SlackTask
    SlackEnv -->|"HTTP Mode"| HTTPServer
    DiscordEnv --> DiscordTask
    TeamsEnv --> HTTPServer
    
    SlackTask --> SlackApp
    HTTPServer --> SlackApp
    HTTPServer --> TeamsApp
    DiscordTask --> DiscordApp
    
    SlackApp <-->|"WebSocket/HTTP"| SlackAPI
    DiscordApp <-->|"Gateway WebSocket"| DiscordAPI
    TeamsApp <-->|"HTTP POST"| TeamsAPI
```

**Sources:** [backend/chainlit/slack/app.py:26-40](), [backend/chainlit/discord/app.py:59-63](), [backend/chainlit/teams/app.py:44-48]()

## Slack Integration

The Slack integration uses `slack_bolt` and supports both Socket Mode and HTTP Mode. It utilizes a `SlackEmitter` to translate Chainlit actions into Slack Block Kit components.

### SlackEmitter Implementation
The `SlackEmitter` handles the conversion of Chainlit steps into Slack messages. It specifically targets `assistant_message` types for output [backend/chainlit/slack/app.py:68-71]().

- **Message Sending**: Uses Slack's `say` method with `mrkdwn` blocks [backend/chainlit/slack/app.py:75-80]().
- **Feedback**: If a data layer is active, it appends "thumbup" and "thumbdown" buttons to the message blocks [backend/chainlit/slack/app.py:81-110]().
- **File Handling**: `send_element` uploads files to Slack using `files_upload_v2` if the element display is set to "inline" [backend/chainlit/slack/app.py:41-64]().

### Socket Mode
Activated via `start_socket_mode()`, which initializes an `AsyncSocketModeHandler` using `SLACK_WEBSOCKET_TOKEN` [backend/chainlit/slack/app.py:130-137]().

### Context Initialization
The `init_slack_context` function sets up the `ChainlitContext` with a `SlackEmitter` and stores the raw Slack event in the `user_session` [backend/chainlit/slack/app.py:140-163]().

**Sources:** [backend/chainlit/slack/app.py:26-127](), [backend/chainlit/slack/app.py:130-137](), [backend/chainlit/slack/app.py:140-163]()

## Discord Integration

Discord integration runs as a persistent client using `discord.py`. It uses a `DiscordEmitter` and a `FeedbackView` for interactivity.

### DiscordEmitter and Feedback
- **Feedback**: Implements a `FeedbackView` (subclass of `discord.ui.View`) that provides 👍/👎 buttons. Upon interaction, it calls `data_layer.upsert_feedback` [backend/chainlit/discord/app.py:29-57]().
- **Message Logic**: Only `assistant_message` types are sent to the Discord channel [backend/chainlit/discord/app.py:96-103]().
- **Attachments**: `send_element` detects the MIME type and uses `discord.File` to send media to the channel [backend/chainlit/discord/app.py:64-94]().

### Session & User Mapping
Discord users are mapped to Chainlit users with a `discord_` prefix. The integration attempts to persist the user via the data layer upon first contact [backend/chainlit/discord/app.py:151-171]().

**Sources:** [backend/chainlit/discord/app.py:29-57](), [backend/chainlit/discord/app.py:64-94](), [backend/chainlit/discord/app.py:96-103](), [backend/chainlit/discord/app.py:151-171]()

## Microsoft Teams Integration

The Teams integration utilizes the `botbuilder-core` SDK and processes activities through an `adapter`.

### TeamsEmitter Implementation
- **Message Creation**: Uses `MessageFactory.text` to generate replies [backend/chainlit/teams/app.py:97]().
- **Interactive Cards**: For feedback, it constructs a `HeroCard` with `CardAction` buttons of type `message_back` [backend/chainlit/teams/app.py:102-118]().
- **Inline Elements**: Converts local persisted files into Base64 data URIs for Teams `Attachment` objects [backend/chainlit/teams/app.py:64-71]().

### Authentication & Routing
The integration requires `TEAMS_APP_ID` and `TEAMS_APP_PASSWORD` to initialize the `BotFrameworkAdapterSettings` [backend/chainlit/teams/app.py:129-133](). The `TEAMS_APP_TENANT_ID` environment variable can also be provided to configure the `channel_auth_tenant` for multi-tenant applications [backend/chainlit/teams/app.py:132](), [backend/tests/test_teams_adapter.py:30-34]().

**Sources:** [backend/chainlit/teams/app.py:64-71](), [backend/chainlit/teams/app.py:97](), [backend/chainlit/teams/app.py:102-118](), [backend/chainlit/teams/app.py:129-133](), [backend/tests/test_teams_adapter.py:30-34]()

## Technical Entity Mapping

The following diagram bridges the platform-specific concepts to the internal Chainlit code entities.

```mermaid
classDiagram
    class BaseChainlitEmitter {
        <<abstract>>
        +send_step(step_dict)
        +send_element(element_dict)
    }
    class SlackEmitter {
        +say
        +app: AsyncApp
        +send_step()
    }
    class DiscordEmitter {
        +channel: MessageableChannel
        +send_step()
    }
    class TeamsEmitter {
        +turn_context: TurnContext
        +send_step()
    }
    class HTTPSession {
        +files: Dict
        +user: User
    }

    BaseChainlitEmitter <|-- SlackEmitter
    BaseChainlitEmitter <|-- DiscordEmitter
    BaseChainlitEmitter <|-- TeamsEmitter
    
    SlackEmitter --> HTTPSession : uses session.files
    DiscordEmitter --> HTTPSession : uses session.files
    TeamsEmitter --> HTTPSession : uses session.files
```

**Sources:** [backend/chainlit/slack/app.py:26-35](), [backend/chainlit/discord/app.py:59-62](), [backend/chainlit/teams/app.py:44-47]()

## Platform Comparison

| Feature | Slack (`slack_bolt`) | Discord (`discord.py`) | Teams (`botbuilder`) |
| :--- | :--- | :--- | :--- |
| **User Prefix** | `slack_` | `discord_` | `teams_` |
| **Feedback UI** | Block Kit Buttons | Discord UI Buttons | HeroCard Buttons |
| **File Upload** | `files_upload_v2` | `discord.File` | Base64 Attachment |
| **Auth** | Bot Token / Secret | Bot Token | App ID / Password |
| **Emitter** | `SlackEmitter` | `DiscordEmitter` | `TeamsEmitter` |

**Sources:** [backend/chainlit/slack/app.py:170](), [backend/chainlit/discord/app.py:148](), [backend/chainlit/teams/app.py:149]()

## Configuration Summary

| Variable | Platform | Description |
| :--- | :--- | :--- |
| `SLACK_BOT_TOKEN` | Slack | OAuth token (xoxb-) |
| `SLACK_WEBSOCKET_TOKEN` | Slack | App-level token for Socket Mode (xapp-) |
| `SLACK_SIGNING_SECRET` | Slack | Signing secret for verifying requests |
| `DISCORD_BOT_TOKEN` | Discord | Token from Discord Developer Portal |
| `TEAMS_APP_ID` | Teams | Microsoft App ID |
| `TEAMS_APP_PASSWORD` | Teams | Microsoft App Password |
| `TEAMS_APP_TENANT_ID` | Teams | Optional: Tenant ID for multi-tenant applications |

**Sources:** [backend/chainlit/slack/app.py:125-136](), [backend/chainlit/teams/app.py:129-133]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/chainlit/mcp.py](backend/chainlit/mcp.py)
- [backend/chainlit/version.py](backend/chainlit/version.py)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/src/api/index.ts](frontend/src/api/index.ts)
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx](frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx)
- [frontend/src/components/chat/MessageComposer/Mcp/List.tsx](frontend/src/components/chat/MessageComposer/Mcp/List.tsx)
- [frontend/src/components/chat/MessageComposer/Mcp/index.tsx](frontend/src/components/chat/MessageComposer/Mcp/index.tsx)
- [libs/react-client/src/api/index.tsx](libs/react-client/src/api/index.tsx)
- [libs/react-client/src/types/mcp.ts](libs/react-client/src/types/mcp.ts)

</details>



## Purpose and Scope

This document provides a technical overview of the Model Context Protocol (MCP) integration in Chainlit. MCP is a protocol for connecting external model servers or agents to Chainlit applications using standardized transports such as stdio, Server-Sent Events (SSE), and streamable HTTP. This page covers:

- Supported MCP transports and their configuration in `config.toml`.
- Server-side configuration for `features.mcp.servers` and `features.mcp.user_servers` allowlists.
- Developer hooks for MCP events (`@cl.on_mcp_connect`, `@cl.on_mcp_disconnect`).
- Security hardening introduced in Chainlit 2.12.
- How MCP fits into the Chainlit backend architecture and frontend state.

For information about messaging platform integrations, see [9.1 Messaging Platform Integrations](). For details on the backend WebSocket system, see [3.3 WebSocket System]().

Sources:
- [CHANGELOG.md:7-29]()

## Overview of MCP in Chainlit

MCP enables Chainlit to communicate with external model servers or agents using a standardized protocol. This allows developers to:

- Connect to models running as separate processes (via stdio).
- Connect to remote model servers (via SSE or streamable HTTP).
- Manage multiple concurrent MCP connections per user session.

MCP is designed to be transport-agnostic and extensible, supporting new connection types as needed.

### Diagram: MCP in Chainlit Backend Architecture

The following diagram shows how MCP requests flow from the FastAPI server to the internal connection managers and developer callbacks.

```mermaid
flowchart TD
    subgraph "Chainlit_Backend"
        FastAPI["FastAPI (backend/chainlit/server.py)"]
        MCPConnectRoute["POST /mcp/connect"]
        MCPDisconnectRoute["POST /mcp/disconnect"]
        OnMcpConnect["@cl.on_mcp_connect (backend/chainlit/callbacks.py)"]
        OnMcpDisconnect["@cl.on_mcp_disconnect (backend/chainlit/callbacks.py)"]
        McpSession["McpSession (backend/chainlit/session.py)"]
        McpConnectionModels["McpConnection (backend/chainlit/mcp.py)"]
    end

    subgraph "External_MCP_Servers"
        StdioProc["stdio process"]
        SseServer["SSE server"]
        HttpServer["streamable HTTP server"]
    end

    FastAPI -- "User Request" --> MCPConnectRoute
    FastAPI -- "User Request" --> MCPDisconnectRoute
    MCPConnectRoute -- "Create/Update" --> McpSession
    MCPDisconnectRoute -- "Remove" --> McpSession
    McpSession -- "Manages" --> McpConnectionModels
    McpConnectionModels <--> StdioProc
    McpConnectionModels <--> SseServer
    McpConnectionModels <--> HttpServer
    McpSession -- "Triggers" --> OnMcpConnect
    McpSession -- "Triggers" --> OnMcpDisconnect
```
**Sources:**
- [backend/chainlit/mcp.py:29]()
- [backend/chainlit/session.py:14]()
- [backend/chainlit/callbacks.py:352-371]()
- [backend/tests/test_mcp.py:18-26]()

## Supported MCP Transports

Chainlit supports three main MCP transport types, represented by Pydantic models in `backend/chainlit/mcp.py`.

| Transport Type | Description | Code Entity / Type |
| :------------- | :---------- | :----------------- |
| `stdio` | Launches a subprocess and communicates via stdio | `StdioMcpConnection` [backend/chainlit/mcp.py:8-13]() |
| `sse` | Connects to a remote server using SSE | `SseMcpConnection` [backend/chainlit/mcp.py:15-19]() |
| `streamable-http` | Connects to a remote server using HTTP streaming | `HttpMcpConnection` [backend/chainlit/mcp.py:21-26]() |

**Sources:**
- [backend/chainlit/mcp.py:8-26]()

### Diagram: MCP Connection Model Hierarchy

This diagram bridges the natural language transport types to the specific Pydantic models used in the backend.

```mermaid
classDiagram
    direction LR
    class McpConnection {
        <<Union>>
    }
    class StdioMcpConnection {
        +name: str
        +command: str
        +args: list[str]
        +clientType: "stdio"
    }
    class SseMcpConnection {
        +name: str
        +url: str
        +headers: Optional~Dict~
        +clientType: "sse"
    }
    class HttpMcpConnection {
        +name: str
        +url: str
        +headers: Optional~Dict~
        +clientType: "streamable-http"
    }
    McpConnection <|-- StdioMcpConnection
    McpConnection <|-- SseMcpConnection
    McpConnection <|-- HttpMcpConnection
```
**Sources:**
- [backend/chainlit/mcp.py:8-29]()
- [backend/tests/test_mcp.py:40-181]()

## Server-Side Configuration

MCP servers are configured in the `config.toml` file under the `[features.mcp]` section. Chainlit 2.12 introduced significant changes to this configuration for security hardening.

### `[[features.mcp.servers]]`

This array defines developer-configured MCP servers. These servers are pre-defined by the application developer and are available to users by name.

```toml
# config.toml
[features.mcp]
enabled = true

[[features.mcp.servers]]
name = "my-stdio-agent"
type = "stdio"
command = "python"
args = ["-m", "my_agent_module"]
env = { "AGENT_ENV_VAR" = "value" } # Optional environment variables

[[features.mcp.servers]]
name = "my-sse-service"
type = "sse"
url = "https://api.example.com/sse/agent"
headers = { "Authorization" = "Bearer my-token" } # Optional headers

[[features.mcp.servers]]
name = "my-http-service"
type = "streamable-http"
url = "https://api.example.com/http/agent"
```
- `name`: A unique identifier for the server.
- `type`: Must be `"stdio"`, `"sse"`, or `"streamable-http"`. This is now required.
- `command`, `args`, `env`: Specific to `stdio` servers. `command` is the executable, `args` are its arguments, and `env` provides environment variables. Client-supplied `fullCommand` is rejected.
- `url`, `headers`: Specific to `sse` and `streamable-http` servers.

Sources:
- [CHANGELOG.md:97-104]()
- [CHANGELOG.md:111-112]()
- [backend/tests/test_config.py:142-170]()

### `[features.mcp.user_servers]`

This section controls whether users can connect to their own arbitrary SSE/HTTP MCP servers and defines an allowlist for URLs.

```toml
# config.toml
[features.mcp.user_servers]
enabled = true
allowed_urls = [
    "https://*.example.com/mcp/*",
    "http://localhost:8000/mcp/local"
]
```
- `enabled`: Set to `true` to allow users to provide their own server URLs.
- `allowed_urls`: A list of URL patterns that user-provided servers must match. This is crucial for security. If `allowed_urls` is empty and `enabled` is true, no user-provided URLs will be allowed.

Sources:
- [CHANGELOG.md:104-106]()
- [backend/chainlit/mcp.py:134-138]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:37]()

### Security Hardening in 2.12

Chainlit version 2.12 introduced critical security fixes and breaking changes related to MCP:

- **Command Injection and SSRF Fixes**: Addressed CVE-2026-45018 (command injection) and CVE-2026-45019 (SSRF) in the `/mcp` endpoint.
- **Server-Side Definition for Stdio**: Stdio MCP servers must now be defined server-side in `[[features.mcp.servers]]` with a `command`. Client-supplied `fullCommand` is rejected.
- **User Server Allowlist**: User-provided SSE/HTTP connections require explicit `[features.mcp.user_servers] enabled = true` and a non-empty `allowed_urls`.
- **Restricted Headers**: Several sensitive headers (e.g., `Cookie`, `Host`, `X-Forwarded-*`) are filtered from user-provided MCP connections to prevent information leakage and spoofing. The `_RESTRICTED_HEADERS` set in `backend/chainlit/mcp.py` defines these headers [backend/chainlit/mcp.py:36-65]().
- **URL Validation**: MCP URLs are now strictly validated to reject paths containing `.`/`..` segments, encoded separators (`%2f`), backslashes, double-encoded sequences, or non-ASCII characters. The `_has_ambiguous_path` function performs this check [backend/chainlit/mcp.py:90-127]().
- **No HTTP Redirects**: MCP connections no longer follow HTTP redirects, forcing direct configuration of the final URL.
- **Configuration Migration**: Legacy MCP config keys (`[features.mcp.sse]`, `[features.mcp.stdio]`, `[features.mcp.streamable-http]`, `allowed_executables`) now abort startup if MCP is enabled, requiring migration to the new `[[features.mcp.servers]]` and `[features.mcp.user_servers]` format.

Sources:
- [CHANGELOG.md:7-29]()
- [CHANGELOG.md:37-57]()
- [CHANGELOG.md:92-112]()
- [backend/chainlit/mcp.py:36-65]()
- [backend/chainlit/mcp.py:90-127]()
- [backend/chainlit/mcp.py:129-177]()
- [backend/chainlit/mcp.py:180-184]()
- [backend/tests/test_config.py:142-170]()

## MCP Connection Lifecycle

### 1. Connection Initiation (Frontend)
The frontend client initiates an MCP connection.
- For developer-configured (named) servers, `apiClient.connectMcp(sessionId, name)` is called [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:65-66]().
- For user-provided servers, `apiClient.connectUserMcp(sessionId, serverName, serverType, serverUrl, headersObj)` is called [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:100-106]().
These methods send a POST request to the `/mcp/connect` endpoint on the backend.

### 2. Backend Processing
The FastAPI server receives the connection request.
- It validates the `sessionId` and checks if MCP is enabled.
- For named servers, it retrieves the server configuration from `config.features.mcp.servers`.
- For user-provided servers, it validates the `url` against `config.features.mcp.user_servers.allowed_urls` using `validate_mcp_url` [backend/chainlit/mcp.py:129-177]() and filters headers using `validate_mcp_headers` [backend/chainlit/mcp.py:180-184]().
- A new `McpSession` is created or an existing one is updated, managing the underlying `McpConnection` [backend/chainlit/session.py:14]().

### 3. Session Synchronization
When a WebSocket connection is established, the `useChatSession` hook iterates through existing MCP configurations in `mcpState` and attempts to reconnect them to ensure the model context is available for the current session. This involves calling `apiClient.connectMcp` or `apiClient.connectUserMcp` for each stored MCP [libs/react-client/src/api/hooks/api.ts:89]().

### 4. Developer Hooks
Chainlit provides decorators to react to MCP lifecycle events:

- **`@cl.on_mcp_connect`**: Triggered when a new MCP connection is successfully established. It provides the `McpConnection` and the underlying `ClientSession` [backend/chainlit/callbacks.py:352-361]().
- **`@cl.on_mcp_disconnect`**: Triggered when a connection is closed, providing the connection `name` and the `ClientSession` [backend/chainlit/callbacks.py:363-371]().

```python
import chainlit as cl
from chainlit.session import McpSession
from chainlit.mcp import McpConnection

@cl.on_mcp_connect
async def handle_mcp_connect(connection: McpConnection, mcp_session: McpSession):
    print(f"Connected to MCP server: {connection.name}")

@cl.on_mcp_disconnect
async def handle_mcp_disconnect(name: str, mcp_session: McpSession):
    print(f"Disconnected from MCP server: {name}")
```

Sources:
- [backend/chainlit/callbacks.py:352-371]()
- [backend/chainlit/mcp.py:129-184]()
- [backend/chainlit/session.py:14]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:65-66]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:100-106]()
- [libs/react-client/src/api/hooks/api.ts:89]()

## Frontend Integration

The frontend manages MCP connections through the `@chainlit/react-client` library and Recoil state.

- **API Client**: The `ChainlitAPI` class (extended by `ExtendedChainlitAPI` in the main frontend) provides methods like `connectMcp` and `connectUserMcp` to interact with the backend MCP endpoints [libs/react-client/src/api/index.tsx:174]().
- **State Management**: The `mcpState` Recoil atom stores the list of MCP servers and their current status (`connecting`, `connected`, `failed`) [libs/react-client/src/types/mcp.ts:10-15](). This state is used to render the MCP UI.
- **UI Interaction**: The `McpButton` component [frontend/src/components/chat/MessageComposer/Mcp/index.tsx:31]() and its sub-components (`McpAddForm` [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:30](), `McpList` [frontend/src/components/chat/MessageComposer/Mcp/List.tsx:30]()) allow users to add, connect, disconnect, and view their MCP servers.

```typescript
// Example frontend call to connect a named MCP server
apiClient.connectMcp(sessionId, "my-stdio-agent")
  .then((resp) => {
    if (resp.success && resp.mcp) {
      setMcps((prev) => [...prev, { ...resp.mcp, status: 'connected' }]);
    }
  });
```

Sources:
- [frontend/src/api/index.ts:27-38]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:30]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:65-75]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:100-127]()
- [frontend/src/components/chat/MessageComposer/Mcp/List.tsx:30]()
- [frontend/src/components/chat/MessageComposer/Mcp/index.tsx:31]()
- [libs/react-client/src/api/index.tsx:174]()
- [libs/react-client/src/types/mcp.ts:10-15]()

## Summary of Code Entities

| Entity | File | Role |
| :--- | :--- | :--- |
| `McpConnection` | `backend/chainlit/mcp.py` | Union type for all MCP connection models. |
| `StdioMcpConnection` | `backend/chainlit/mcp.py` | Pydantic model for stdio MCP connections. |
| `SseMcpConnection` | `backend/chainlit/mcp.py` | Pydantic model for SSE MCP connections. |
| `HttpMcpConnection` | `backend/chainlit/mcp.py` | Pydantic model for streamable HTTP MCP connections. |
| `_RESTRICTED_HEADERS` | `backend/chainlit/mcp.py` | Set of headers that must not be forwarded from the browser to the MCP transport. |
| `_has_ambiguous_path` | `backend/chainlit/mcp.py` | Internal function to check for ambiguous path segments in URLs. |
| `validate_mcp_url` | `backend/chainlit/mcp.py` | Function to validate user-provided MCP URLs against allowlist. |
| `validate_mcp_headers` | `backend/chainlit/mcp.py` | Function to strip restricted headers from user-provided headers. |
| `McpSession` | `backend/chainlit/session.py` | Manages active MCP connections for a user session. |
| `on_mcp_connect` | `backend/chainlit/callbacks.py` | Decorator to register connection hooks. |
| `on_mcp_disconnect` | `backend/chainlit/callbacks.py` | Decorator to register disconnection hooks. |
| `ChainlitAPI` | `libs/react-client/src/api/index.tsx` | Base class for frontend API interactions, including MCP. |
| `mcpState` | `libs/react-client/src/types/mcp.ts` | Recoil atom for persisting MCP server list and status. |
| `IMcp` | `libs/react-client/src/types/mcp.ts` | Interface defining the structure of an MCP object in the frontend state. |
| `McpButton` | `frontend/src/components/chat/MessageComposer/Mcp/index.tsx` | Frontend UI component for MCP management. |
| `McpAddForm` | `frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx` | Frontend form for connecting new MCP servers. |
| `McpList` | `frontend/src/components/chat/MessageComposer/Mcp/List.tsx` | Frontend component to display and manage connected MCPs. |

Sources:
- [backend/chainlit/callbacks.py:352-371]()
- [backend/chainlit/mcp.py:8-29]()
- [backend/chainlit/mcp.py:36-65]()
- [backend/chainlit/mcp.py:90-127]()
- [backend/chainlit/mcp.py:129-184]()
- [backend/chainlit/session.py:14]()
- [frontend/src/components/chat/MessageComposer/Mcp/AddForm.tsx:30]()
- [frontend/src/components/chat/MessageComposer/Mcp/List.tsx:30]()
- [frontend/src/components/chat/MessageComposer/Mcp/index.tsx:31]()
- [libs/react-client/src/api/index.tsx:174]()
- [libs/react-client/src/types/mcp.ts:1-15]()

---

# Page: Actions and Interactivity

# Actions and Interactivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/action/main.py](cypress/e2e/action/main.py)
- [cypress/e2e/action/spec.cy.ts](cypress/e2e/action/spec.cy.ts)
- [cypress/e2e/ask_user/spec.cy.ts](cypress/e2e/ask_user/spec.cy.ts)
- [cypress/e2e/pyplot/spec.cy.ts](cypress/e2e/pyplot/spec.cy.ts)
- [cypress/support/e2e.ts](cypress/support/e2e.ts)

</details>



This document provides a high-level overview of the systems in Chainlit that enable interactive user experiences beyond simple message exchanges. It covers interactive buttons, file uploads, window messaging, and task list reporting.

For deep technical details, please refer to the following child pages:
- **[Action Callbacks](#10.1)**: Documenting `cl.Action` and the `@cl.action_callback` decorator for button handling.
- **[File Upload System](#10.2)**: Explaining `AskFileSpec`, `@cl.on_file_upload`, and MIME validation.
- **[Window Messaging](#10.3)**: Documenting `@cl.on_window_message` and `cl.send_window_message` for host window communication.
- **[Task Lists and Progress](#10.4)**: Documenting `cl.TaskList`, Task statuses, and the Tasklist UI components for reporting long-running progress.

---

## System Architecture

Chainlit's interactivity is built on a multi-layered architecture that bridges the Python execution environment with the React-based frontend.

1.  **Python API Layer**: Decorators and classes like `@cl.action_callback` [cypress/e2e/action/main.py:4-6](), `cl.Action` [cypress/e2e/action/main.py:31-57](), and specialized message types like `AskActionMessage` [cypress/e2e/action/main.py:63-79]().
2.  **Transport Layer**: A combination of WebSocket (Socket.IO) events for real-time signaling and FastAPI HTTP endpoints for data-heavy operations.
3.  **Frontend Layer**: React components that render buttons, file pickers, and handle user events.

### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level interactive concepts to their specific code implementations and handlers within the Chainlit ecosystem.

```mermaid
graph TB
    subgraph "Natural Language / UI Space"
        Btn["'Click a Button'"]
        Upl["'Upload a PDF'"]
        Ask["'Pick an Option'"]
        Progress["'See Task Progress'"]
    end

    subgraph "Code Entity Space (Backend)"
        ActionCls["cl.Action Class<br/>[cypress/e2e/action/main.py:31-57]"]
        ActionCB["@cl.action_callback<br/>[cypress/e2e/action/main.py:4-6]"]
        AskAction["cl.AskActionMessage<br/>[cypress/e2e/action/main.py:63-79]"]
        TaskListCls["cl.TaskList Class"]
        TaskStatus["Task Status Enum"]
    end

    subgraph "Code Entity Space (Frontend)"
        UI_Btn["DOM Element #id-action<br/>[cypress/e2e/action/spec.cy.ts:4-5]"]
        UI_Upl["File Input Component"]
        UI_Task["Task List UI Component"]
    end

    Btn --> UI_Btn
    UI_Btn --> ActionCB
    ActionCB --> ActionCls
    Ask --> AskAction
    AskAction --> UI_Btn
    Upl --> UI_Upl
    Progress --> TaskListCls
    TaskListCls --> TaskStatus
    TaskStatus --> UI_Task
```

**Sources:**
[cypress/e2e/action/main.py:4-79]()
[cypress/e2e/action/spec.cy.ts:4-5]()

---

## Interaction Flow

When a user interacts with the UI, the system follows a specific sequence to resolve the interaction in the Python backend.

### Action Callback and Removal Lifecycle

```mermaid
sequenceDiagram
    participant App as "Python App (@cl.on_chat_start)"
    participant UI as "React Frontend"
    
    Note over App,UI: Action Creation
    App->>UI: cl.Message(actions=[cl.Action(id='test-action')]).send()
    UI->>UI: Render button with id='test-action'
    
    Note over App,UI: Execution & Removal
    UI->>App: User clicks button (e.g., #test-action)
    App->>App: @cl.action_callback("test action") is triggered
    App->>App: on_test_action() logic executes
    App->>App: await action.remove() (if applicable)
    UI->>UI: Button removed from DOM (if action.remove() was called)
```

**Sources:**
[cypress/e2e/action/main.py:4-6]()
[cypress/e2e/action/main.py:10-13]()
[cypress/e2e/action/main.py:31-57]()
[cypress/e2e/action/spec.cy.ts:12-13]()

---

## Core Interactivity Features

### 1. Action System
Actions are interactive buttons attached to messages. They allow users to trigger specific Python functions without typing text.
- **Implementation**: Defined via `cl.Action` [cypress/e2e/action/main.py:31-57]() and handled by `@cl.action_callback` [cypress/e2e/action/main.py:4-6]().
- **Functionality**: Actions can carry a `payload` [cypress/e2e/action/main.py:31-57](), be removed after use via `action.remove()` [cypress/e2e/action/main.py:12-13]().
- **For details, see [Action Callbacks](#10.1)**.

### 2. File Upload System
Chainlit supports both prompted file uploads (using `AskFileMessage`) and spontaneous uploads.
- **Validation**: The backend ensures files meet specific criteria before processing.
- **Integration**: Works alongside the message system to allow users to provide context to the LLM.
- **For details, see [File Upload System](#10.2)**.

### 3. Window Messaging
For integrations where Chainlit is embedded (e.g., Copilot), bidirectional communication with the host website is possible via `postMessage`.
- **Events**: Use `cl.send_window_message` to send data to the host and `@cl.on_window_message` to listen for incoming events.
- **For details, see [Window Messaging](#10.3)**.

### 4. Task Lists and Progress
The `cl.TaskList` component allows developers to report the progress of long-running operations to the user.
- **Functionality**: Tasks can have various statuses (e.g., `RUNNING`, `SUCCESS`, `FAILED`) and provide real-time updates in the UI.
- **For details, see [Task Lists and Progress](#10.4)**.

---

## Interactive Message Types

Chainlit provides specialized message classes that pause execution until the user provides input.

| Message Type | Purpose | Return Value |
| :--- | :--- | :--- |
| `AskUserMessage` | Requests text input from the user | `str` |
| `AskFileMessage` | Requests one or more files | `List[File]` |
| `AskActionMessage` | Requests a choice from a set of buttons | `Dict` (containing action payload) |

**Sources:**
[cypress/e2e/action/main.py:63-79]()
[cypress/e2e/ask_user/spec.cy.ts:4-11]()

---

## Configuration Reference

Interactive features are governed by settings in `config.toml`, specifically under the `[features]` and `[ui]` sections.

| Setting | Purpose |
| :--- | :--- |
| `spontaneous_file_upload` | Enables/disables drag-and-drop uploads |
| `max_size_mb` | Global limit for file uploads |
| `icon` | The Lucide icon name for an action button |

**Sources:**
[cypress/e2e/action/main.py:31-57]()

---

**Summary:**
The interactivity system transforms Chainlit from a passive chat interface into an an active application framework. By leveraging WebSockets for real-time actions, structured `Ask` messages, and progress reporting, developers can create complex, multi-modal workflows where the user is an active participant in the process.

**Sources:**
[cypress/e2e/action/main.py]()
[cypress/e2e/action/spec.cy.ts]()
[cypress/e2e/ask_user/spec.cy.ts]()

---

# Page: Action Callbacks

# Action Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/action.py](backend/chainlit/action.py)
- [backend/chainlit/langflow/__init__.py](backend/chainlit/langflow/__init__.py)
- [cypress/e2e/action/main.py](cypress/e2e/action/main.py)
- [cypress/e2e/action/spec.cy.ts](cypress/e2e/action/spec.cy.ts)
- [cypress/e2e/ask_user/spec.cy.ts](cypress/e2e/ask_user/spec.cy.ts)
- [cypress/e2e/pyplot/spec.cy.ts](cypress/e2e/pyplot/spec.cy.ts)
- [cypress/support/e2e.ts](cypress/support/e2e.ts)

</details>



This document explains the Action Callback system in Chainlit, focusing on how developers can define, register, and handle interactive actions (such as buttons) in the user interface. It covers the `cl.Action` class, the `@cl.action_callback` decorator, and the data flow between the frontend and backend.

---

## Purpose and Scope

- **Purpose:** To document how Chainlit enables developers to define custom actions (e.g., buttons) in the UI and handle their execution on the backend using the action callback system.
- **Scope:** 
    - The `cl.Action` class and its attributes.
    - The `@cl.action_callback` decorator and its usage.
    - The `AskActionMessage` for blocking user input.
    - The event flow from the React UI to the FastAPI/Socket.IO backend.

---

## Overview: What Are Action Callbacks?

Action Callbacks in Chainlit allow developers to define interactive UI elements (typically buttons) that, when triggered by the user, invoke a Python function on the backend. This enables dynamic, user-driven workflows such as approving a plan, selecting a tool, or performing custom operations in response to an AI message.

- **Action**: An object representing a user-triggered event, containing a name, payload, and UI metadata like labels or tooltips.
- **Action Callback**: A Python function registered to handle a specific action name using the `@cl.action_callback` decorator.

### Diagram: Action Callback Flow in Chainlit

```mermaid
sequenceDiagram
    participant "User" as "User"
    participant "Frontend" as "React UI (@chainlit/app)"
    participant "Emitter" as "ChainlitEmitter (emitter.py)"
    participant "Backend" as "Chainlit Backend"
    participant "Handler" as "@cl.action_callback"

    "User"->>"Frontend": Clicks action button
    "Frontend"->>"Emitter": emit("call_action", action_data)
    "Emitter"->>"Backend": Process via context.emitter
    "Backend"->>"Handler": Lookup in action_callbacks[name]
    "Handler"->>"Backend": Executes logic (e.g. action.remove())
    "Backend"->>"Emitter": emit("remove_action", self.to_dict())
    "Emitter"->>"Frontend": Update UI State (Remove Button)
```
**Sources:** [backend/chainlit/action.py:28-33](), [cypress/e2e/action/main.py:4-26]()

---

## Defining and Registering Action Callbacks

### The `cl.Action` Class

The `cl.Action` class defines the properties of the interactive element displayed in the UI. It inherits from `DataClassJsonMixin` for easy serialization.

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | The unique name used to map the button to a callback. [backend/chainlit/action.py:14-14]() |
| `payload` | `dict` | Arbitrary data passed to the callback function. [backend/chainlit/action.py:16-16]() |
| `label` | `str` | The text displayed on the button in the UI. [backend/chainlit/action.py:18-18]() |
| `tooltip` | `str` | Text shown when hovering over the button. [backend/chainlit/action.py:20-20]() |
| `icon` | `Optional[str]` | The Lucide icon name for this action. [backend/chainlit/action.py:22-22]() |
| `id` | `str` | Unique identifier (UUID v4 by default). [backend/chainlit/action.py:26-26]() |

**Relevant Code:** [backend/chainlit/action.py:11-26]()

### The `@cl.action_callback` Decorator

To handle an action, define a function and decorate it with `@cl.action_callback("action_name")`. The function receives the `cl.Action` instance as its first argument.

**Example Usage:**
```python
@cl.action_callback("removable action")
async def on_removable_action(action: cl.Action):
    await cl.Message(content="Executed removable action!").send()
    await action.remove()
```
**Sources:** [cypress/e2e/action/main.py:9-13]()

---

## Interactive Patterns

### 1. Persistent Actions
Actions can be attached to any `cl.Message` via the `actions` parameter. These buttons remain available in the chat until the message is deleted or `action.remove()` is called.

```python
actions = [
    cl.Action(id="test-action", name="test action", payload={"value": "test"}),
]
message = cl.Message("Hello!", actions=actions)
cl.user_session.set("to_remove", message) # Example of storing message for later action removal
await message.send()
```
**Sources:** [cypress/e2e/action/main.py:30-61]()

### 2. Blocking Actions (AskActionMessage)
The `cl.AskActionMessage` class is used to pause execution and wait for a user to select one of the provided actions. It returns the selected action's payload or `None`.

```python
result = await cl.AskActionMessage(
    content="Please, pick an action!",
    actions=[
        cl.Action(
            id="first-action",
            name="first_action",
            payload={"value": "first-action"},
            label="First action",
        ),
    ],
).send()

if result is not None:
    await cl.Message(f"Thanks for pressing: {result['payload']['value']}").send()
```
**Sources:** [cypress/e2e/action/main.py:63-82]()

### 3. Removing Actions
Actions can be removed individually or collectively:
- `action.remove()`: Removes the specific action instance. [backend/chainlit/action.py:32-33]()
- `message.remove_actions()`: Removes all actions associated with a specific message. This is demonstrated in the `on_all_actions_removed` callback. [cypress/e2e/action/main.py:25-25]()

---

## Action Event Flow: From UI to Backend

When a user interacts with an action button, the frontend triggers a sequence that identifies the registered callback on the backend.

### Diagram: Code Entities for Action Dispatching

```mermaid
flowchart TD
    "UI_Button[\"AskActionButton (AskActionButtons.tsx)\"]" -->|"onClick event"| "askUser.callback(action)"
    "askUser.callback(action)" -->|"Socket.IO Client"| "Backend[\"Chainlit Backend\"]"
    "Backend" -->|"Lookup in action_callbacks[name]"| "Handler[\"on_test_action (main.py)\"]"
    "Handler" -->|"Calls cl.Action.remove()"| "ActionObj[\"cl.Action\"]"
    "ActionObj" -->|"context.emitter.emit(\"remove_action\")"| "Frontend[\"React UI\"]"
    "Frontend" -->|"Updates UI State"| "UI_Button"
```
**Sources:** [backend/chainlit/action.py:32-33](), [cypress/e2e/action/main.py:4-26]()

---

## Testing and Validation

The action callback system is validated through end-to-end Cypress tests to ensure that button clicks correctly trigger backend logic and update the UI state.

- **E2E Testing**: Cypress tests verify that clicking an action button (e.g., `#first-action`) results in the expected number of steps and content updates in the DOM. [cypress/e2e/action/spec.cy.ts:4-9]()
- **Dynamic Removal**: Tests confirm that calling `action.remove()` successfully hides the button from the user interface. For example, the "removable action" button disappears after being clicked. [cypress/e2e/action/spec.cy.ts:19-23]()
- **Multiple Actions**: Tests also cover scenarios where multiple actions with the same `name` but different `id`s are present, ensuring that `action.remove()` only removes the specific action instance. [cypress/e2e/action/spec.cy.ts:27-41]()
- **Removing All Actions**: The `remove_actions()` method on a message is tested to ensure all associated actions are removed. [cypress/e2e/action/spec.cy.ts:42-47]()

**Relevant Tests:** [cypress/e2e/action/spec.cy.ts:1-48]()

---

## Summary Table: Key Code Entities

| Entity / Symbol | Description | Location |
|-----------------|-------------|----------|
| `cl.Action` | Data class representing an interactive button. | [backend/chainlit/action.py:11-26]() |
| `@cl.action_callback` | Decorator for registering action handlers. | [cypress/e2e/action/main.py:4-26]() |
| `cl.AskActionMessage` | Message type that waits for user action selection. | [cypress/e2e/action/main.py:63-79]() |
| `action.send()` | Internal method to emit the action to the UI. | [backend/chainlit/action.py:28-30]() |
| `action.remove()` | Method to emit a removal event to the UI. | [backend/chainlit/action.py:32-33]() |
| `cl.user_session.get("to_remove")` | Accesses a message stored in the user session to remove its actions. | [cypress/e2e/action/main.py:24-24]()

---

## Related Topics

- **File Uploads**: For handling interactive file selection, see [File Upload System](10.2).
- **Step Lifecycle**: For understanding how actions integrate into the execution flow, see [Step Lifecycle](4.1).
- **Session Management**: For persisting data across action triggers, see [Session Management](3.4).

**Sources:** [backend/chainlit/action.py:1-33](), [cypress/e2e/action/main.py:1-82](), [cypress/e2e/action/spec.cy.ts:1-49]()

---

# Page: File Upload System

# File Upload System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/element.py](backend/chainlit/element.py)
- [backend/tests/test_element.py](backend/tests/test_element.py)
- [cypress/e2e/ask_custom_element/main.py](cypress/e2e/ask_custom_element/main.py)
- [cypress/e2e/ask_custom_element/public/elements/JiraTicket.jsx](cypress/e2e/ask_custom_element/public/elements/JiraTicket.jsx)
- [cypress/e2e/ask_custom_element/spec.cy.ts](cypress/e2e/ask_custom_element/spec.cy.ts)
- [cypress/e2e/file_element/main.py](cypress/e2e/file_element/main.py)
- [cypress/e2e/file_element/spec.cy.ts](cypress/e2e/file_element/spec.cy.ts)
- [frontend/src/components/Elements/File.tsx](frontend/src/components/Elements/File.tsx)
- [frontend/src/components/Elements/Image.tsx](frontend/src/components/Elements/Image.tsx)
- [frontend/src/components/chat/MessageComposer/Attachment.tsx](frontend/src/components/chat/MessageComposer/Attachment.tsx)
- [frontend/src/components/chat/Messages/Message/Content/InlinedElements/index.tsx](frontend/src/components/chat/Messages/Message/Content/InlinedElements/index.tsx)
- [libs/react-client/src/types/file.ts](libs/react-client/src/types/file.ts)
- [libs/react-client/src/useChatData.ts](libs/react-client/src/useChatData.ts)

</details>



This document describes the File Upload System in Chainlit, covering how files are uploaded, validated, stored, and accessed. It details the backend HTTP endpoints, the `AskFileSpec` configuration, the `@cl.on_file_upload` decorator, and the logic governing spontaneous file uploads.

---

## Purpose and Scope

- **Purpose:** To explain the technical implementation of file handling, from the frontend request to backend persistence and session association.
- **Scope:**
    - `AskFileSpec` and `AskFileMessage` for prompted uploads.
    - `@cl.on_file_upload` for reacting to user-initiated uploads.
    - Spontaneous file upload configuration and MIME validation.
    - Data flow between FastAPI routes and `WebsocketSession`.

---

## System Overview

The File Upload System operates primarily through FastAPI endpoints that interface with the active `WebsocketSession`. Files are either uploaded spontaneously (if enabled in config) or in response to a specific request from the assistant.

### Diagram: Natural Language Space to Code Entity Space (Upload Flow)

This diagram maps the conceptual "User Upload" action to specific code entities and data structures used in the backend.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
    "User_attaches_file"["User attaches file"] --> "System_validates_type"["System validates type"]
    "System_validates_type" --> "Assistant_processes_file"["Assistant processes file"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
    "POST_project_file"["POST /project/file (server.py)"]
    "UploadFile"["UploadFile (FastAPI)"]
    "WebsocketSession"["WebsocketSession (session.py)"]
    "SpontaneousFileUploadFeature"["SpontaneousFileUploadFeature (config.py)"]
    "on_file_upload"["@cl.on_file_upload (callbacks.py)"]
    "AskFileSpec"["AskFileSpec (libs/react-client/src/types/file.ts)"]

    "POST_project_file" --> "UploadFile"
    "UploadFile" --> "WebsocketSession"
    "WebsocketSession" --> "SpontaneousFileUploadFeature"
    "WebsocketSession" --> "on_file_upload"
    "WebsocketSession" --> "AskFileSpec"
    end

    "User_attaches_file" -.-> "POST_project_file"
    "System_validates_type" -.-> "SpontaneousFileUploadFeature"
    "Assistant_processes_file" -.-> "on_file_upload"
```

**Sources:**
- [backend/chainlit/server.py:1120-1200]()
- [backend/chainlit/config.py:126-140]()
- [libs/react-client/src/types/file.ts:9-13]()

---

## Prompted vs. Spontaneous Uploads

Chainlit distinguishes between two modes of uploading:

### 1. Prompted Uploads (`AskFileMessage`)
The assistant explicitly requests a file using `cl.AskFileMessage`. This uses the `AskFileSpec` to define constraints.
- **Data Entity:** `FileSpec` (aliased as `AskFileSpec` in context) [libs/react-client/src/types/file.ts:9-13]()
- **Usage Example:** In E2E tests, `cl.AskFileMessage` is used to prompt for `.py` or `.txt` files with specific MIME requirements [cypress/e2e/ask_file/main.py:8-28]().

### 2. Spontaneous Uploads
Users can upload files at any time if `[features.spontaneous_file_upload]` is enabled in `config.toml`.
- **Configuration:** Controlled by `SpontaneousFileUploadFeature` [backend/chainlit/config.py:126-140]().
- **Default Path:** Files are temporarily stored in `FILES_DIRECTORY` (`.files/`) [backend/chainlit/config.py:60-61]().

---

## Configuration and MIME Validation

File validation occurs at the FastAPI route level before the file is persisted to the session.

### MIME Validation Logic
The system supports three formats for the `accept` parameter in `config.toml` or `AskFileSpec`:
1. **List of MIME types:** `["image/jpeg", "application/pdf"]`
2. **Wildcards:** `["image/*", "audio/*"]`
3. **MIME to Extension mapping:** `{ "application/octet-stream" = [".py"] }`

**Sources:**
- [backend/chainlit/config.py:128-137]()
- [backend/chainlit/server.py:1120-1200]()
- [cypress/e2e/ask_file/main.py:21-27]()

### Spontaneous Upload Settings
| Option | Code Reference | Description |
| :--- | :--- | :--- |
| `enabled` | `config.features.spontaneous_file_upload.enabled` | Global toggle for spontaneous uploads. [backend/chainlit/config.py:127-127]() |
| `accept` | `config.features.spontaneous_file_upload.accept` | Defines allowed MIME types/extensions. [backend/chainlit/config.py:137-137]() |
| `max_files` | `config.features.spontaneous_file_upload.max_files` | Limits number of files per message. [backend/chainlit/config.py:138-138]() |
| `max_size_mb` | `config.features.spontaneous_file_upload.max_size_mb` | Size limit per file. [backend/chainlit/config.py:139-139]() |

---

## Implementation Detail: The Upload Flow

When a file is sent to the `POST /project/file` endpoint, the following sequence occurs:

1. **Session Retrieval:** The backend fetches the `WebsocketSession` using the provided `session_id`.
2. **Validation:** The file is checked against `SpontaneousFileUploadFeature` or the active `AskFileSpec` stored in the session.
3. **Persistence:** The file is saved using `session.persist_file()`.
4. **Callback Execution:** If a `@cl.on_file_upload` decorator is defined, it is triggered for spontaneous uploads.

### Diagram: Sequence of File Persistence

```mermaid
sequenceDiagram
    participant U as "User (Frontend)"
    participant S as "FastAPI Server"
    participant WS as "WebsocketSession"
    participant CL as "@cl.on_file_upload"

    U->>S: "POST /project/file (Multipart)"
    S->>WS: "get_by_id(session_id)"
    Note over S,WS: "Validate MIME/Size"
    S->>WS: "persist_file(file)"
    WS-->>S: "File Metadata (ID, Path)"
    S->>CL: "Execute Callback (if spontaneous)"
    S-->>U: "200 OK (File Metadata)"
```

**Sources:**
- [backend/chainlit/server.py:1120-1200]()
- [backend/chainlit/session.py:14-14]()
- [backend/chainlit/callbacks.py:145-166]()

---

## Key Code Entities

### `FileSpec`
Defines the requirements for an explicit file request.
- **Path:** [libs/react-client/src/types/file.ts:9-13]()
- **Fields:** `accept`, `max_size_mb`, `max_files`.

### `cl.on_file_upload`
A decorator used to register a function that runs when a user spontaneously uploads a file.
- **Definition:** Managed via the callback system [backend/chainlit/callbacks.py]().
- **Context:** The function receives the file metadata and runs within the user's session context.

### `Element` and `File`
The `Element` class [backend/chainlit/element.py:70-99]() is the base class for all elements displayed in the UI, including files. The `File` class [backend/chainlit/element.py:188-189]() is a specific type of `Element` used for general files.
- **`Element.infer_type_from_mime`**: This class method [backend/chainlit/element.py:191-203]() infers the appropriate `ElementType` (e.g., "image", "pdf", "audio", "video", "file") based on the MIME type of the uploaded file. This is crucial for the frontend to render the file correctly.
- **`Element.from_dict`**: This class method [backend/chainlit/element.py:130-190]() reconstructs an `Element` instance from a dictionary, allowing the system to handle various element types dynamically.
- **Frontend Rendering**: The `Attachment` component [frontend/src/components/chat/MessageComposer/Attachment.tsx:19-97]() is used to display file attachments in the message composer. For displaying files within messages, `FileElement` [frontend/src/components/Elements/File.tsx:5-20]() renders `File` elements, while `InlinedElements` [frontend/src/components/chat/Messages/Message/Content/InlinedElements/index.tsx:20-77]() categorizes and renders different element types, including files, images, audio, and video.

### `FILES_DIRECTORY`
The default location for local file storage.
- **Path:** [backend/chainlit/config.py:60-61]()
- **Cleanup:** This directory is recursively deleted on application shutdown in the `lifespan` context manager [backend/chainlit/server.py:191-192]().

**Sources:**
- [backend/chainlit/element.py:70-99]()
- [backend/chainlit/element.py:188-189]()
- [backend/chainlit/element.py:191-203]()
- [backend/chainlit/element.py:130-190]()
- [frontend/src/components/chat/MessageComposer/Attachment.tsx:19-97]()
- [frontend/src/components/Elements/File.tsx:5-20]()
- [frontend/src/components/chat/Messages/Message/Content/InlinedElements/index.tsx:20-77]()
- [backend/chainlit/config.py:60-61]()
- [backend/chainlit/server.py:191-192]()
- [libs/react-client/src/types/file.ts:9-13]()

---

## Security and Permissions

1. **Path Traversal:** The server uses `is_path_inside` to ensure requested files for download are within allowed directories [backend/chainlit/server.py:80-80]().
2. **Session Isolation:** Files are keyed to specific `WebsocketSession` instances. A user cannot download a file belonging to another session [backend/chainlit/server.py:1120-1200]().
3. **Cleanup:** Chainlit automatically removes the `.files` directory on exit to prevent local storage bloat [backend/chainlit/server.py:191-192]().

**Sources:**
- [backend/chainlit/server.py:80-80, 191-192, 1120-1200]()
- [backend/chainlit/config.py:60-61]()

---

# Page: Window Messaging

# Window Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/window_message/main.py](cypress/e2e/window_message/main.py)
- [cypress/e2e/window_message/public/iframe.html](cypress/e2e/window_message/public/iframe.html)
- [cypress/e2e/window_message/spec.cy.ts](cypress/e2e/window_message/spec.cy.ts)

</details>



Window messaging in Chainlit enables bidirectional, real-time communication between the Chainlit backend and the host application where a Chainlit Copilot or embedded instance is running. This mechanism leverages the standard Web `postMessage` API to bridge the isolation of the iframe or shadow DOM, allowing the AI assistant to interact with the parent website's UI and vice versa.

## Overview

The system consists of two primary operations:
1.  **Backend to Host**: Sending data from the Python backend to the host window using `cl.send_window_message`.
2.  **Host to Backend**: Receiving and reacting to data sent from the host window using the `@cl.on_window_message` decorator.

This is particularly useful for "Copilot" integrations where the AI needs to trigger actions in the host application (e.g., navigating to a page, filling a form) or receive context from the host (e.g., the current URL or user selection).

## Data Flow Architecture

The following diagrams illustrate the flow of messages between the host environment and the Chainlit backend logic.

### Host to Backend Flow
"Natural Language Space" to "Code Entity Space"

```mermaid
sequenceDiagram
    participant HW as "Host Window (iframe.html)"
    participant CI as "Chainlit Iframe (App)"
    participant RC as "useChatInteract (react-client)"
    participant WS as "Socket.IO (Websocket)"
    participant EM as "ChainlitEmitter (backend/chainlit/emitter.py)"
    participant CB as "Callback Dispatcher"
    participant UC as "User Code (@cl.on_window_message)"

    Note over HW, UC: Message Reception Flow
    HW->>CI: window.postMessage("Client: Hello", "*")
    CI->>RC: "window.addEventListener('message')"
    RC->>WS: socket.emit("window_message", data)
    WS->>EM: "socket.on('window_message')"
    EM->>CB: "config.code.on_window_message.call()"
    CB->>UC: window_message(message: str)
```
Sources: [cypress/e2e/window_message/public/iframe.html:16-22](), [cypress/e2e/window_message/main.py:9-12](), [cypress/e2e/window_message/spec.cy.ts:23-25]()

### Backend to Host Flow

```mermaid
sequenceDiagram
    participant UC as "User Code (cl.send_window_message)"
    participant EM as "ChainlitEmitter (backend/chainlit/emitter.py)"
    participant WS as "Socket.IO (Websocket)"
    participant RC as "useChatSession (react-client)"
    participant CI as "Chainlit Iframe (App)"
    participant HW as "Host Window (iframe.html)"

    Note over UC, HW: Message Transmission Flow
    UC->>EM: cl.send_window_message(data)
    EM->>WS: self.emit("window_message", data)
    WS->>RC: socket.on("window_message", (data) => ...)
    RC->>CI: window.parent.postMessage(data, "*")
    CI->>HW: "window.addEventListener('message')"
    Note right of HW: document.getElementById('message').innerText = event.data
```
Sources: [cypress/e2e/window_message/main.py:12-12](), [cypress/e2e/window_message/public/iframe.html:17-21](), [cypress/e2e/window_message/spec.cy.ts:27-27]()

## Backend Implementation

The backend implementation is exposed via the main `chainlit` module and handled within the session context.

### Receiving Messages
The `@cl.on_window_message` decorator registers a callback function that is triggered whenever the frontend receives a message from the host window and forwards it via WebSockets.

| Function/Decorator | Description | Signature |
| :--- | :--- | :--- |
| `@cl.on_window_message` | Registers a hook to react to `postMessage` events. | `(func: Callable[[Any], Any]) -> Callable` |

In practice, the payload passed to the decorated function matches the data sent via `postMessage` from the host [cypress/e2e/window_message/main.py:9-10]().

Sources: [cypress/e2e/window_message/main.py:9-10]()

### Sending Messages
The `cl.send_window_message` function allows the backend to push data to the UI, which then broadcasts it to the parent window.

| Function | Description | Implementation |
| :--- | :--- | :--- |
| `cl.send_window_message(data)` | Sends custom data to the host window. | Dispatched via the current session's emitter. |

Sources: [cypress/e2e/window_message/main.py:12-12](), [cypress/e2e/window_message/spec.cy.ts:27-27]()

## Frontend Implementation

The frontend, specifically the `@chainlit/react-client` library, manages the Socket.IO connection and the `postMessage` API interactions.

### Receiving Messages from Host
The `useChatInteract` hook provides the `windowMessage` function which emits the `window_message` event to the backend via the Socket.IO connection. This function is typically called by an event listener in the Chainlit iframe that captures `postMessage` events from the host.

Sources: []()

### Sending Messages to Host
The `useChatSession` hook listens for `window_message` events from the backend via Socket.IO. When such an event is received, it uses `window.parent.postMessage` to forward the data to the host window.

Sources: []()

## Integration Details

### Iframe Communication
When Chainlit is embedded in an `<iframe>`, the host window communicates by targeting the iframe's `contentWindow`.

1.  **From Host to Chainlit**: The host calls `iframe.contentWindow.postMessage(data, '*')` [cypress/e2e/window_message/spec.cy.ts:23-25]().
2.  **From Chainlit to Host**: Chainlit calls `window.parent.postMessage(data, '*')`. The host listens for these events using `window.addEventListener('message', ...)` [cypress/e2e/window_message/public/iframe.html:17-22]().

Sources: [cypress/e2e/window_message/spec.cy.ts:23-25](), [cypress/e2e/window_message/public/iframe.html:17-22]()

### Copilot Widget
In the `@chainlit/copilot` integration, the communication is similar but often abstracted. The widget handles the bridge between the host's Shadow DOM/Iframe and the Chainlit WebSocket connection.

## Example Usage

### Python Backend
The following example demonstrates how to verify a specific prefix from the host and respond accordingly.

```python
import chainlit as cl

@cl.on_chat_start
async def on_chat_start():
    await cl.Message(content="Window message test ready").send()


@cl.on_window_message
async def window_message(message: str):
    # Check if the message comes from our expected client logic
    if message.startswith("Client: "):
        # Respond back to the host window
        await cl.send_window_message("Server: World")


@cl.on_message
async def message(message: str):
    await cl.Message(content="ok").send()
```
Sources: [cypress/e2e/window_message/main.py:4-17]()

### Host HTML/JavaScript (iframe)
The host must implement a listener to capture the "Server" responses.

```html
<!doctype html>
<html>
  <head>
    <title>Chainlit iframe</title>
  </head>
  <body>
    <h1>Chainlit iframe</h1>
    <iframe
      src="http://127.0.0.1:8000/"
      id="the-frame"
      data-cy="the-frame"
      width="100%"
      height="500px"
    ></iframe>
    <div id="message">No message received</div>
    <script>
      window.addEventListener('message', function (event) {
        if (event.data.startsWith('Server: ')) {
          document.getElementById('message').innerText = event.data;
        }
      });
    </script>
  </body>
</html>
```
Sources: [cypress/e2e/window_message/public/iframe.html:1-24]()

---

# Page: Task Lists and Progress

# Task Lists and Progress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/audio_element/main.py](cypress/e2e/audio_element/main.py)
- [cypress/e2e/audio_element/spec.cy.ts](cypress/e2e/audio_element/spec.cy.ts)
- [cypress/e2e/remove_elements/main.py](cypress/e2e/remove_elements/main.py)
- [cypress/e2e/tasklist/main.py](cypress/e2e/tasklist/main.py)
- [cypress/e2e/tasklist/spec.cy.ts](cypress/e2e/tasklist/spec.cy.ts)
- [cypress/fixtures/cat.jpeg](cypress/fixtures/cat.jpeg)
- [cypress/fixtures/example.mp3](cypress/fixtures/example.mp3)
- [frontend/src/components/Tasklist/Task.tsx](frontend/src/components/Tasklist/Task.tsx)
- [frontend/src/components/Tasklist/index.tsx](frontend/src/components/Tasklist/index.tsx)

</details>



This page details Chainlit's `cl.TaskList` and `cl.Task` components, which provide a structured way to report the progress of long-running operations to the user interface. It covers their implementation, how to use them in a Chainlit application, and how the frontend renders these components.

## `cl.TaskList` and `cl.Task` Overview

Chainlit offers `cl.TaskList` and `cl.Task` to visualize a sequence of operations or steps in the UI. This is particularly useful for processes that involve multiple stages, such as complex AI agent workflows, data processing pipelines, or multi-step API calls. Each `cl.Task` represents an individual step within a `cl.TaskList`, and its status can be updated to reflect its current state (e.g., `READY`, `RUNNING`, `DONE`, `FAILED`).

The `cl.TaskList` is displayed in the Chainlit UI, providing real-time feedback on the progress of the backend operations.

### Key Classes and Enums

*   `cl.TaskList`: Represents a collection of tasks.
*   `cl.Task`: Represents an individual task within a `cl.TaskList`.
*   `cl.TaskStatus`: An enum defining the possible states of a `cl.Task`.

Sources:
* [cypress/e2e/tasklist/main.py:40-47]()

## Backend Implementation

The backend uses `cl.TaskList` and `cl.Task` objects to manage and send task information to the frontend.

### Creating and Managing Task Lists

A `cl.TaskList` is instantiated and can have its overall `status` set. Individual `cl.Task` objects are created with a `title` and added to the `cl.TaskList` using `add_task()`.

```python
# cypress/e2e/tasklist/main.py:40-47
task_list = cl.TaskList()
task_list.status = "Running..."
for i in range(17):
    task = cl.Task(title=fake_tasks[i])
    await cl.sleep(0.2)
    await task_list.add_task(task)
await task_list.send()
```

The `send()` method on `cl.TaskList` is crucial as it transmits the current state of the task list to the UI. This allows for real-time updates.

### Updating Task Status

The status of individual tasks can be updated by accessing them through the `tasks` attribute of the `cl.TaskList` and setting their `status` attribute to one of the `cl.TaskStatus` values.

```python
# cypress/e2e/tasklist/main.py:50-52
task_list.tasks[0].status = cl.TaskStatus.RUNNING
await task_list.send()
```

The `cl.TaskStatus` enum includes:
*   `READY`
*   `RUNNING`
*   `DONE`
*   `FAILED`

### Removing a Task List

A `cl.TaskList` can be removed from the UI using its `remove()` method. This is typically done once all tasks are completed or the task list is no longer relevant.

```python
# cypress/e2e/tasklist/main.py:33-34
await task_list.remove()
```

### Example Workflow

The `cypress/e2e/tasklist/main.py` file demonstrates a complete workflow:
1.  A `cl.TaskList` is initialized.
2.  Multiple `cl.Task` objects are added to it.
3.  The `cl.TaskList` is sent to the UI.
4.  Individual task statuses are updated sequentially, with `send()` calls after each update to reflect changes in the UI.
5.  Finally, the `cl.TaskList` is removed.

Sources:
* [cypress/e2e/tasklist/main.py:29-64]()

## Frontend UI Components

The Chainlit frontend renders `cl.TaskList` objects using React components.

### `TaskList` Component

The `TaskList` component (`frontend/src/components/Tasklist/index.tsx`) is responsible for fetching and displaying the task list data.

```typescript
// frontend/src/components/Tasklist/index.tsx:32-35
const { tasklists } = useChatData();
const tasklist = tasklists[tasklists.length - 1];
const { config } = useConfig();
```

It uses the `useChatData()` hook to access the `tasklists` array, which contains the data for all active task lists. It typically displays the most recent task list. The `useSWR` hook is used to fetch the detailed task list data from the provided `url`.

The `TaskList` component adapts its rendering based on whether it's displayed on a mobile device (`isMobile` prop). On mobile, it shows only a single "highlighted" task (the first running or ready task, or the latest one). On desktop, it displays all tasks in a `Card` component.

```typescript
// frontend/src/components/Tasklist/index.tsx:91-107
return (
  <aside className="hidden tasklist max-w-[21rem] flex-grow md:block overflow-y-auto mr-3 mb-3">
    <Card className="overflow-y-auto h-full">
      <Header status={content?.status} />
      <CardContent className="flex flex-col gap-1 p-2.5">
        {tasks?.map((task, index) => (
          <Task
            key={index}
            index={index + 1}
            task={task}
            allowHtml={allowHtml}
            latex={latex}
          />
        ))}
      </CardContent>
    </Card>
  </aside>
);
```

### `Task` Component

The `Task` component (`frontend/src/components/Tasklist/Task.tsx`) is responsible for rendering an individual task within the `TaskList`.

```typescript
// frontend/src/components/Tasklist/Task.tsx:5-7
export interface ITask {
  title: string;
  status: 'ready' | 'running' | 'done' | 'failed';
  forId?: string;
}
```

Each `ITask` has a `title`, a `status`, and an optional `forId`. The `forId` is used to link a task to a specific step in the chat history, allowing the UI to scroll to and highlight the associated step when the task is clicked.

```typescript
// frontend/src/components/Tasklist/Task.tsx:31-48
const handleClick = () => {
  if (task.forId) {
    const parent = document.getElementById(`step-${task.forId}`);
    if (parent) {
      // Find the child div below the main step container
      const child = parent.querySelector('div');
      if (child) {
        child.classList.add('bg-card', 'rounded');
        parent.scrollIntoView({
          behavior: 'smooth',
          block: 'start',
          inline: 'start'
        });
        setTimeout(() => {
          child.classList.remove('bg-card', 'rounded');
        }, 600); // 2 blinks at 0.3s each
      }
    }
  }
};
```

The `Task` component displays an icon representing its status (`TaskStatusIcon`) and its title, rendered using the `Markdown` component. Different CSS classes are applied based on the task's status to provide visual cues (e.g., `font-semibold` for `running`, `text-muted-foreground` for `done` or `failed`).

Sources:
* [frontend/src/components/Tasklist/Task.tsx:1-78]()
* [frontend/src/components/Tasklist/index.tsx:1-111]()

## Data Flow and UI Interaction

The following diagram illustrates the data flow for task lists and progress reporting.

```mermaid
graph TD
    subgraph Backend
        A[cl.on_chat_start / cl.on_message] --> B{cl.TaskList.add_task(cl.Task)};
        B --> C{cl.Task.status = cl.TaskStatus.X};
        C --> D[cl.TaskList.send()];
        D -- WebSocket Event --> E(ChainlitEmitter);
        E -- "emit_call('update_task_list')" --> F[WebSocket Server];
    end

    subgraph Frontend
        F -- "WebSocket Message (update_task_list)" --> G[React Client Library];
        G -- "useChatData() hook" --> H[Recoil State (tasklistsState)];
        H --> I[<TaskList /> Component];
        I -- "Fetches data via SWR" --> J(Backend API Endpoint for TaskList data);
        J -- "Returns ITaskList JSON" --> I;
        I --> K[<Task /> Component (for each task)];
        K -- "Displays Task Status Icon and Title" --> L[UI Render];
        K -- "Click on Task (if forId exists)" --> M{Scroll to Step};
        M --> N[Highlight Step in Chat History];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Task List Data Flow

1.  **Backend Initialization**: When a chat starts (`@cl.on_chat_start`) or a message is received (`@cl.on_message`), a `cl.TaskList` is created.
2.  **Task Creation and Update**: `cl.Task` objects are added to the `cl.TaskList`, and their `status` is updated as operations progress.
3.  **Sending Updates**: The `cl.TaskList.send()` method is called to push the current state of the task list to the frontend. This triggers a WebSocket event via the `ChainlitEmitter`.
4.  **WebSocket Communication**: The WebSocket server receives the event and forwards it to the connected frontend client.
5.  **Frontend State Management**: The `useChatData()` hook in the React client library receives the update, which then updates the `tasklistsState` in Recoil.
6.  **UI Rendering**: The `<TaskList />` component, subscribed to `tasklistsState`, re-renders. It fetches the detailed task list data from a backend API endpoint using `useSWR`.
7.  **Individual Task Display**: For each task in the `ITaskList` data, a `<Task />` component is rendered, displaying its title and status icon.
8.  **Interactive Linking**: If a task has a `forId` (linking it to a specific step), clicking the task in the UI will scroll the chat history to that step and temporarily highlight it.

Sources:
* [cypress/e2e/tasklist/main.py:29-64]()
* [frontend/src/components/Tasklist/index.tsx:32-42]()
* [frontend/src/components/Tasklist/Task.tsx:31-48]()
* [frontend/src/components/Tasklist/Task.tsx:5-7]()

## Testing Task Lists

The `cypress/e2e/tasklist/spec.cy.ts` file contains end-to-end tests for the task list functionality. These tests verify:
*   The presence and visibility of the task list component.
*   The correct number of tasks displayed.
*   The accurate rendering of task statuses (`ready`, `running`, `done`, `failed`).
*   The removal of the task list after a message is submitted.

```typescript
// cypress/e2e/tasklist/spec.cy.ts:4-15
it('should display the tasklist ', () => {
  cy.get('.step').should('have.length', 0);
  cy.get('.tasklist').should('have.length', 1);
  cy.get('.tasklist.tasklist-mobile').should('not.exist');

  cy.get('.tasklist').should('be.visible');
  cy.get('.tasklist .task').should('have.length', 17);

  cy.get('.tasklist .task.task-status-ready').should('have.length', 7);
  cy.get('.tasklist .task.task-status-running').should('have.length', 0);
  cy.get('.tasklist .task.task-status-failed').should('have.length', 1);
  cy.get('.tasklist .task.task-status-done').should('have.length', 9);
```

Sources:
* [cypress/e2e/tasklist/spec.cy.ts:1-21]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/uv-python-install/action.yaml](.github/actions/uv-python-install/action.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/build.py](backend/build.py)
- [backend/chainlit/sample/hello.py](backend/chainlit/sample/hello.py)
- [cypress/support/run.ts](cypress/support/run.ts)

</details>



This document provides technical guidance for developers contributing to the Chainlit framework. It covers local development setup, testing strategies, build system internals, CI/CD workflows, and release procedures.

## Overview

Chainlit uses a monorepo structure with a Python backend (`backend/`) and TypeScript frontend packages (`frontend/`, `libs/`). The development workflow requires coordinating between both ecosystems using `uv` for Python dependency management and `pnpm` for JavaScript/TypeScript packages.

**Key Development Tools:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `uv` | Python package manager | [backend/pyproject.toml:1-100]() |
| `pnpm` | JavaScript package manager | [package.json:1-50](), [pnpm-workspace.yaml:1-4]() |
| `ruff` | Python linting/formatting | [CONTRIBUTING.md:132-140]() |
| `mypy` | Python type checking | [CONTRIBUTING.md:139-140]() |
| `eslint` | TypeScript linting | [package.json:28-29]() |
| `cypress` | E2E testing | [cypress/support/run.ts:9-74]() |

### Developer Workflow

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["git clone"]
    Setup["uv sync + pnpm install"]
    Develop["Code Changes"]
    
    subgraph "Local Testing"
        PytestLocal["uv run pytest"]
        CypressLocal["pnpm test:e2e:interactive"]
        BuildLocal["pnpm build"]
    end
    
    subgraph "Code Quality"
        FormatPy["uv run scripts/format.py"]
        LintPy["uv run scripts/lint.py"]
        LintUI["pnpm lint"]
    end
    
    PR["Create Pull Request"]
    
    subgraph "CI Pipeline"
        CIWorkflow[".github/workflows/ci.yaml"]
        CheckBackend["check-backend.yaml"]
        CheckFrontend["check-frontend.yaml"]
        TestsCI["tests.yaml"]
        E2ECI["e2e-tests.yaml"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Develop
    Develop --> PytestLocal
    Develop --> CypressLocal
    Develop --> BuildLocal
    
    Develop --> FormatPy
    FormatPy --> LintPy
    Develop --> LintUI
    
    Develop --> PR
    
    PR --> CIWorkflow
    CIWorkflow --> CheckBackend
    CIWorkflow --> CheckFrontend
    CIWorkflow --> TestsCI
    CIWorkflow --> E2ECI
```
Sources: [CONTRIBUTING.md:1-188](), [.github/workflows/ci.yaml:1-42](), [.github/copilot-instructions.md:9-105]()

## Repository Structure

Chainlit uses a monorepo with the Python backend in `backend/` and TypeScript frontend packages managed by `pnpm` workspaces.

### Monorepo Layout

```mermaid
graph TB
    Root["/"]
    
    Backend["backend/"]
    ChainlitPkg["backend/chainlit/"]
    BackendTests["backend/tests/"]
    PyprojectToml["backend/pyproject.toml"]
    
    Frontend["frontend/"]
    
    Libs["libs/"]
    ReactClient["libs/react-client/"]
    Copilot["libs/copilot/"]
    
    Cypress["cypress/"]
    
    GitHub[".github/"]
    Workflows[".github/workflows/"]
    Actions[".github/actions/"]
    
    Config["Configuration"]
    PnpmLock["pnpm-lock.yaml"]
    PackageJson["package.json"]
    
    Root --> Backend
    Root --> Frontend
    Root --> Libs
    Root --> Cypress
    Root --> GitHub
    Root --> Config
    
    Backend --> ChainlitPkg
    Backend --> BackendTests
    Backend --> PyprojectToml
    
    Libs --> ReactClient
    Libs --> Copilot
    
    GitHub --> Workflows
    GitHub --> Actions
    
    Config --> PnpmLock
    Config --> PackageJson
```

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `backend/chainlit/` | Python package source | `server.py`, `socket.py` |
| `backend/tests/` | Python unit/integration tests | `test_*.py` |
| `frontend/` | Main React application | `src/`, `package.json` |
| `libs/react-client/` | WebSocket client library | `src/`, `package.json` |
| `libs/copilot/` | Embeddable widget | `src/`, `package.json` |
| `cypress/` | End-to-end test specs | `e2e/`, `support/` |
| `.github/workflows/` | CI/CD pipelines | `ci.yaml`, `publish.yaml` |

Sources: [.github/copilot-instructions.md:106-125](), [CONTRIBUTING.md:147-178]()

## Package Management

### Python Dependencies (uv)

Python dependencies are managed with `uv`. The `backend/pyproject.toml` defines core dependencies and development extras.

**Installation Extras:**
* `tests`: Testing frameworks (pytest, pytest-cov)
* `mypy`: Type checking tools
* `dev`: Development utilities
* `custom-data`: Database backends (SQLAlchemy, DynamoDB)

Sources: [.github/copilot-instructions.md:26-27](), [CONTRIBUTING.md:78-79]()

### JavaScript Dependencies (pnpm)

Frontend packages use `pnpm` workspaces. Dependencies are installed from the root to ensure workspace linking.

**Installation Command:**
```bash
pnpm install --frozen-lockfile
```
Sources: [CONTRIBUTING.md:33-36](), [.github/actions/pnpm-node-install/action.yaml:24-26](), [.github/copilot-instructions.md:30-31]()

## Build System

Chainlit's build system embeds frontend assets into the Python package distribution. The `CustomBuildHook` in `backend/build.py` orchestrates the frontend build and asset copying during the Python package build process.

### Build Process Flow

```mermaid
graph TD
    A[Python Package Build Triggered] --> B{Hatchling CustomBuildHook};
    B --> C[backend/build.py::build() called];
    C --> D{Check for package.json};
    D -- If not found --> E[Skip Frontend Build (sdist)];
    D -- If found --> F[Find pnpm executable];
    F --> G[pnpm install --frozen-lockfile];
    G --> H[pnpm build];
    H --> I[copy_frontend(project_root)];
    H --> J[copy_copilot(project_root)];
    I --> K[Copy frontend/dist to backend/chainlit/frontend/dist];
    J --> L[Copy libs/copilot/dist to backend/chainlit/copilot/dist];
    K --> M[Frontend assets embedded];
    L --> M;
    M --> N[Python Package Finalized];

    subgraph "Frontend Build Details"
        H --> H1["pnpm build (root script)"];
        H1 --> H2["pnpm --filter @chainlit/react-client build"];
        H1 --> H3["cd frontend && pnpm run build"];
    end
```

**Key Build Commands:**
* `pnpm build`: Root script to build all UI components.
* `uv build`: Packages the backend and triggers the `CustomBuildHook` to include the built frontend assets.

For details, see [Build System](#11.3).

Sources: [backend/build.py:1-110](), [.github/workflows/publish.yaml:55-65](), [.github/workflows/publish-libs.yaml:47-49]()

## Testing

Chainlit uses `pytest` for Python unit/integration tests and `cypress` for end-to-end testing.

### Backend Tests (pytest)

Backend tests verify the FastAPI server and core logic.

**Running Backend Tests:**
```bash
cd backend
uv run pytest --cov=chainlit/
```
Sources: [CONTRIBUTING.md:151-154](), [.github/copilot-instructions.md:39-43]()

### End-to-End Tests (Cypress)

E2E tests verify the interaction between the React frontend and the Python backend by spawning real Chainlit processes. The `cypress/support/run.ts` script is responsible for starting the Chainlit backend for E2E tests.

**Running E2E Tests:**
```bash
# From root
pnpm test:e2e # will do cypress run
pnpm test:e2e:interactive # runs `cypress open` for debugging
```
Sources: [CONTRIBUTING.md:171-186](), [cypress/support/run.ts:9-74]()

For details, see [Testing](#11.2).

## CI/CD Pipeline

Chainlit uses GitHub Actions for continuous integration and deployment.

### Workflow Architecture

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `ci.yaml` | Main CI gate; aggregates all checks | PR, Push to main/dev |
| `tests.yaml` | Runs backend unit tests | Workflow Call |
| `e2e-tests.yaml` | Runs Cypress tests across OS matrix | Workflow Call |
| `publish.yaml` | Builds and uploads to PyPI | Release, Manual |
| `publish-libs.yaml` | Publishes libraries to npm | Release, Manual |

Sources: [.github/workflows/ci.yaml:1-35](), [.github/workflows/publish.yaml:1-12](), [.github/workflows/e2e-tests.yaml:1-41]()

For details, see [CI/CD Pipeline](#11.4).

## Release Process

The release process involves semantic versioning and automated publishing.

**Release Steps:**
1. **Bump version**: Update `backend/chainlit/version.py` and `libs/*/package.json`.
2. **Update Changelog**: Merge a PR with `CHANGELOG.md` updates.
3. **Draft Release**: Use GitHub UI to create a new tag and release.
4. **Automated Publish**: The `publish.yaml` workflow handles PyPI upload via Trusted Publishing.

For details, see [Release Process](#11.5).

Sources: [RELENG.md:1-43](), [.github/workflows/publish.yaml:43-46]()

## AI Agent Tooling and Internal Docs

The repository includes configurations and documentation to support AI agent-assisted development. This includes specific files for different agents and internal notes.

**Key Files:**
* `.claude/`: Configuration for Claude AI agent.
* `.cursor/`: Configuration for Cursor AI agent.
* `.shared/`: Shared configurations for AI agents.
* `AGENTS.md`: General documentation for AI agents.
* `CLAUDE.md`: Specific documentation for Claude AI agent usage.
* `docs/`: Contains research and plan notes.
* `.github/ISSUE_TEMPLATE/`: Issue templates for consistent bug reports and feature requests.
* `.github/CODEOWNERS`: Defines code owners for different parts of the codebase, facilitating review processes.

For details, see [AI Agent Tooling and Internal Docs](#11.6).

## Child Pages
- [Development Setup](#11.1) — Guide for setting up local development environment with uv, pnpm, and running from source
- [Testing](#11.2) — Document pytest setup, Cypress E2E tests, test organization, and running tests
- [Build System](#11.3) — Explain the build pipeline: pnpm buildUi, uv build, CustomBuildHook, tsconfig/vite/tailwind setup, and frontend asset integration
- [CI/CD Pipeline](#11.4) — Document GitHub Actions workflows (tests, check-backend, check-frontend, e2e-tests), matrix testing, lint-staged hooks, and quality gates
- [Release Process](#11.5) — Explain the release workflow: version bumping, changelog updates, GitHub releases, and publishing to PyPI/npm
- [AI Agent Tooling and Internal Docs](#11.6) — Document the repository's agent-assist configuration (.claude, .cursor, .shared, AGENTS.md, CLAUDE.md), docs/ research and plan notes, and issue templates/CODEOWNERS conventions

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/uv-python-install/action.yaml](.github/actions/uv-python-install/action.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/README.md](backend/README.md)
- [backend/build.py](backend/build.py)
- [backend/chainlit/sample/hello.py](backend/chainlit/sample/hello.py)
- [cypress/support/run.ts](cypress/support/run.ts)

</details>



This document provides a comprehensive guide for setting up a local development environment for contributing to Chainlit itself. It covers repository setup, dependency installation with `uv` and `pnpm`, building from source, and running tests.

## Prerequisites

Chainlit development requires the following tools installed on your local machine:

| Tool | Minimum Version | Purpose | Installation Guide |
|------|----------------|---------|-------------------|
| Python | 3.10+ | Backend runtime | [python.org](https://www.python.org/downloads/) |
| uv | | Python package and project manager | [docs.astral.sh](https://docs.astral.sh/uv/getting-started/installation/) |
| Node.js | 24+ | Frontend tooling | [nodejs.org](https://nodejs.org/en/download) |
| pnpm | | Node package manager and monorepo tool | [pnpm.io](https://pnpm.io/installation) |

**Windows Users**: Some pnpm commands may not work with the default shell. Configure pnpm to use bash: `pnpm config set script-shell "C:\\Program Files\\git\\bin\\bash.exe"` [CONTRIBUTING.md:35-36]().

Sources: [CONTRIBUTING.md:28-36](), [.github/copilot-instructions.md:191-194]()

## Repository Setup

### Forking and Cloning

The development workflow uses a fork-based model to keep your changes separate while allowing you to sync with the main repository.

```mermaid
graph LR
    Upstream["upstream<br/>Chainlit/chainlit"]
    Fork["origin<br/>YOUR_USERNAME/YOUR_FORK"]
    Local["Local Repository"]
    
    Upstream -->|"1. Fork on GitHub"| Fork
    Fork -->|"2. git clone"| Local
    Local -.->|"3. git remote add upstream"| Upstream
    Local -->|"4. git push"| Fork
    Fork -->|"5. Pull Request"| Upstream
```

1. **Fork the repository** on GitHub: [https://github.com/Chainlit/chainlit/fork](https://github.com/Chainlit/chainlit/fork) [CONTRIBUTING.md:42-42]().
2. **Clone your fork**: `git clone https://github.com/YOUR_USERNAME/YOUR_FORK.git` [CONTRIBUTING.md:45-47]().
3. **Add upstream remote**: `git remote add upstream https://github.com/Chainlit/chainlit.git` [CONTRIBUTING.md:60-60]().

Sources: [CONTRIBUTING.md:38-71]()

## Project Structure

Chainlit is organized as a monorepo containing the Python package, React frontend, and supporting libraries.

```mermaid
graph TB
    Root["/ (Repository Root)"]
    
    Backend["backend/ (Python Package)"]
    Frontend["frontend/ (React App)"]
    Libs["libs/ (Shared Libraries)"]
    Cypress["cypress/ (E2E Tests)"]
    Github["`.github/` (CI/CD)"]
    
    BackendCode["backend/chainlit/ (Core Logic)"]
    BackendSample["backend/chainlit/sample/ (Examples)"]
    
    LibsReact["libs/react-client/"]
    LibsCopilot["libs/copilot/"]
    
    Root --> Backend
    Root --> Frontend
    Root --> Libs
    Root --> Cypress
    Root --> Github
    
    Backend --> BackendCode
    Backend --> BackendSample
    
    Libs --> LibsReact
    Libs --> LibsCopilot
```

**Key Code Entities:**
- **`backend/chainlit/server.py`**: The main FastAPI/Socket.IO server implementation [.github/copilot-instructions.md:182-182]().
- **`frontend/src/App.tsx`**: The main React application entry point [.github/copilot-instructions.md:183-183]().
- **`libs/react-client/`**: Published npm package containing React hooks and state management [.github/copilot-instructions.md:121-122]().
- **`backend/chainlit/sample/hello.py`**: The default "Hello World" application used for testing [backend/chainlit/sample/hello.py:1-12]().

Sources: [.github/copilot-instructions.md:108-125](), [backend/chainlit/sample/hello.py:1-12]()

## Dependency Installation

### Python Dependencies (uv)

The Python backend uses `uv` for high-performance dependency management. Use the following command to install all development and test dependencies.

```bash
uv sync --all-packages --all-extras --dev
```

This command should be run from the repository root. The `uv sync` command ensures that the Python environment is synchronized with the `pyproject.toml` file, installing all specified dependencies, including those for development and testing. The `CustomBuildHook` [backend/build.py:108-110]() is invoked during the `uv` build process to handle frontend asset compilation and copying [backend/build.py:70-71]().

Sources: [CONTRIBUTING.md:78-79](), [.github/copilot-instructions.md:26-26](), [backend/build.py:70-71](), [backend/build.py:108-110]()

### Node Dependencies (pnpm)

The frontend and libraries are managed via `pnpm` workspaces.

```bash
# From repository root
pnpm install --frozen-lockfile
```

The `pnpm install --frozen-lockfile` command ensures that dependencies are installed exactly as specified in `pnpm-lock.yaml` [pnpm-lock.yaml:1-58](), which is crucial for consistent builds across environments. The `packageManager` field in `package.json` specifies `pnpm@9.15.9` [package.json:57-57](), enforcing the use of a specific pnpm version. A `preinstall` script `npx only-allow pnpm` [package.json:26-26]() is configured to prevent other package managers from being used.

The `scripts/check-pnpm-overrides.mjs` [scripts/check-pnpm-overrides.mjs:1-463]() script is used to validate that `pnpm.overrides` defined in `package.json` [package.json:41-55]() are correctly applied in the `pnpm-lock.yaml` [pnpm-lock.yaml:7-19](). This script ensures that security pins or other dependency overrides are actually reflected in the installed packages, preventing vulnerable versions from being used.

Sources: [package.json:26-26](), [package.json:41-55](), [package.json:57-57](), [pnpm-lock.yaml:1-58](), [scripts/check-pnpm-overrides.mjs:1-463](), [.github/copilot-instructions.md:31-31]()

## Running from Source

### 1. Start the Backend Server

Run the "Hello World" sample directly from the source code. The `-h` (headless) flag is used when you intend to run the UI development server separately.

```bash
uv run chainlit run backend/chainlit/sample/hello.py -h
```

This command uses `uv run` to execute the `chainlit` CLI, specifically the `run` command, targeting the `hello.py` sample application [backend/chainlit/sample/hello.py:1-12](). The `-h` flag ensures the backend runs without serving its own frontend, allowing a separate frontend development server to connect. The `uv run` command ensures that the Python script is executed within the project's virtual environment managed by `uv`.

Sources: [CONTRIBUTING.md:86-88](), [.github/copilot-instructions.md:60-60](), [backend/chainlit/sample/hello.py:1-12]()

### 2. Start the UI Development Server

For active UI development with Hot Module Replacement (HMR), run the Vite dev server. It connects to the backend at `localhost:8000` by default.

```bash
cd frontend
pnpm run dev
```

This command navigates into the `frontend` directory and executes the `dev` script defined in `frontend/package.json`. This script typically starts a Vite development server, which provides features like hot module reloading for a smooth development experience. The frontend will attempt to connect to the backend server, which should be running on `http://localhost:8000`.

Sources: [CONTRIBUTING.md:101-103](), [.github/copilot-instructions.md:65-66]()

## Linting and Formatting

Chainlit uses wrapper scripts and `pnpm` tasks to ensure code quality across Python and TypeScript.

| Target | Task | Command (from root) |
|--------|------|---------------------|
| JS/TS | Lint | `pnpm lint` |
| JS/TS | Lint Fix | `pnpm lint:fix` |
| JS/TS | Format Check | `pnpm format-check` |
| JS/TS | Format Fix | `pnpm format` |
| JS/TS | Type Check | `pnpm type-check` |
| Python | Lint | `uv run scripts/lint.py` |
| Python | Lint Fix | `uv run scripts/lint.py --fix` |
| Python | Format | `uv run scripts/format.py` |
| Python | Format Check | `uv run scripts/format.py --check` |
| Python | Type Check | `uv run scripts/type_check.py` |

The `package.json` [package.json:29-34]() defines top-level `lint`, `lint:fix`, `format-check`, and `format` scripts that operate recursively across the pnpm workspace. For Python, dedicated scripts like `scripts/lint.py` and `scripts/format.py` are used, which are executed via `uv run` to ensure they use the correct environment. The `lint-staged.config.js` [lint-staged.config.js:1-27]() configuration ensures that these checks are run on staged files before commits, maintaining code quality.

Sources: [CONTRIBUTING.md:110-140](), [package.json:29-34](), [lint-staged.config.js:1-27](), [.github/copilot-instructions.md:80-98]()

## Testing

### Backend Unit Tests

Unit tests use `pytest` and should be run with coverage enabled.

```bash
cd backend
uv run pytest --cov=chainlit/
```

This command navigates to the `backend` directory and uses `uv run` to execute `pytest`. The `--cov=chainlit/` flag enables code coverage reporting for the `chainlit` package.

Sources: [CONTRIBUTING.md:153-153](), [.github/copilot-instructions.md:42-42]()

### Frontend Unit Tests

Frontend tests are executed using Vitest via pnpm.

```bash
pnpm test
```

This command, run from the repository root, executes the `test` script defined in the root `package.json` [package.json:37-37](). This script is configured to run tests recursively across all workspace packages, including the frontend.

Sources: [CONTRIBUTING.md:161-161](), [package.json:37-37](), [.github/copilot-instructions.md:47-47]()

### End-to-End (E2E) Tests

E2E tests use Cypress to validate the interaction between the React frontend and the Python backend.

```mermaid
sequenceDiagram
    participant Cypress as "Cypress Runner"
    participant RunHelper as "cypress/support/run.ts"
    participant Uv as "uv run chainlit"
    
    Cypress->>RunHelper: runChainlit(spec)
    RunHelper->>Uv: spawn("uv", ["--project", CHAILIT_DIR, "run", "chainlit", "run", entryPointPath, "-h", "--ci"])
    Uv-->>RunHelper: stdout: "Your app is available at"
    RunHelper-->>Cypress: Resolve Promise (Server Ready)
    Cypress->>Cypress: Execute E2E specs
    Cypress->>Uv: Process Exit
```

**Execution Commands:**
- `pnpm test:e2e`: Runs all Cypress tests in headless mode [CONTRIBUTING.md:172-172]().
- `pnpm test:e2e:interactive`: Opens the Cypress UI for debugging [CONTRIBUTING.md:185-185]().

The `runChainlit` utility in `cypress/support/run.ts` [cypress/support/run.ts:9-74]() is responsible for starting the Chainlit backend server for each E2E test. It dynamically determines the entry point Python file (e.g., `main_async.py`, `main_sync.py`, or `main.py`) based on the Cypress spec name [cypress/support/run.ts:17-23]() and executes it using `uv run chainlit run ... -h --ci` [cypress/support/run.ts:34-44](). This ensures that each test runs against a fresh instance of the backend.

Sources: [CONTRIBUTING.md:168-185](), [cypress/support/run.ts:9-74](), [.github/copilot-instructions.md:50-51]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [backend/chainlit/context.py](backend/chainlit/context.py)
- [backend/chainlit/user_session.py](backend/chainlit/user_session.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/llama_index/test_callbacks.py](backend/tests/llama_index/test_callbacks.py)
- [backend/tests/test_context.py](backend/tests/test_context.py)
- [backend/tests/test_step.py](backend/tests/test_step.py)
- [backend/tests/test_user_session.py](backend/tests/test_user_session.py)
- [cypress.config.ts](cypress.config.ts)
- [cypress/e2e/auth/main.py](cypress/e2e/auth/main.py)
- [cypress/e2e/auth/spec.cy.ts](cypress/e2e/auth/spec.cy.ts)
- [cypress/e2e/data_layer/main.py](cypress/e2e/data_layer/main.py)
- [cypress/e2e/data_layer/spec.cy.ts](cypress/e2e/data_layer/spec.cy.ts)
- [cypress/support/testUtils.ts](cypress/support/testUtils.ts)
- [frontend/src/components/Icon.tsx](frontend/src/components/Icon.tsx)
- [frontend/tests/icon.spec.tsx](frontend/tests/icon.spec.tsx)

</details>



This page documents the testing framework and methodologies used in the Chainlit project. It explains the testing architecture, implementation details of backend unit tests, and the Cypress-based end-to-end (E2E) suite.

## Testing Architecture Overview

Chainlit's testing architecture consists of multiple layers to ensure comprehensive test coverage across both backend and frontend components.

1.  **Backend Testing**: Python unit and integration tests using `pytest`. These tests utilize a sophisticated fixture system to mock the `ChainlitContext`, `WebsocketSession`, and `BaseDataLayer`.
2.  **Frontend Unit Testing**: React component and logic tests using `vitest` and `@testing-library/react` [frontend/tests/icon.spec.tsx:1-53]().
3.  **End-to-End Testing**: Cross-platform browser testing with Cypress. These tests run real Chainlit apps (defined in `cypress/e2e/<test_name>/main.py`) and verify behavior via the UI.
4.  **Linting & Static Analysis**: Code quality checks for both frontend (ESLint v9 flat config) and backend (Ruff/Mypy via wrapper scripts) [docs/plans/2026-03-31-eslint-v9-migration.md:5-16](), [CONTRIBUTING.md:106-140]().

### Natural Language to Code Entity Mapping: Test Infrastructure

The following diagram bridges high-level testing concepts to the specific code entities that implement them.

**Testing Entity Map**
```mermaid
graph LR
    subgraph "Backend Testing Space"
        PY["pytest"] -- "uses" --> CF["backend/tests/conftest.py"]
        CF -- "provides" --> MCC["mock_chainlit_context"]
        CF -- "provides" --> MDL["mock_data_layer"]
        TC["test_config"] -- "overrides" --> C["chainlit.config.ChainlitConfig"]
    end

    subgraph "E2E Testing Space"
        CY["Cypress"] -- "executes" --> SPEC["cypress/e2e/*/spec.cy.ts"]
        SPEC -- "interacts with" --> APP["cypress/e2e/*/main.py"]
        SPEC -- "utilizes" --> UTILS["cypress/support/testUtils.ts"]
        CY_RUN["runChainlit"] -- "spawns" --> UV["uv run chainlit run"]
    end

    MCC -- "wraps" --> CTX["chainlit.context.ChainlitContext"]
    MDL -- "mocks" --> BDL["chainlit.data.base.BaseDataLayer"]
    APP -- "imports" --> CL["chainlit/__init__.py"]
    CY_RUN -- "uses" --> RUN_TS["cypress/support/run.ts"]
```
Sources: [backend/tests/conftest.py:10-129](), [cypress/support/testUtils.ts:1-136](), [cypress/e2e/data_layer/main.py:6-25](), [cypress/support/run.ts:9-53]()

## Backend Testing with Pytest

The backend test suite focuses on validating core logic, including callback registration, session management, and server endpoints.

### Mocking the Chainlit Context
Because most Chainlit functions rely on a global context (e.g., to send messages or access user sessions), the test suite uses a `mock_chainlit_context` fixture. This fixture sets up a `ChainlitContext` with a `BaseChainlitEmitter` that has `AsyncMock` methods for `send_step`, `stream_start`, and `send_element` [backend/tests/conftest.py:55-82]().

### Key Backend Test Files
| File | Purpose |
|------|---------|
| `backend/tests/test_callbacks.py` | Verifies decorators like `@cl.on_message`, `@cl.password_auth_callback`, and `@cl.action_callback` correctly register functions into `chainlit.config.config.code` [backend/tests/test_callbacks.py:1-207](). |
| `backend/tests/test_server.py` | Uses `fastapi.testclient.TestClient` to test REST endpoints like `/project/settings` and `/project/translations` [backend/tests/test_server.py:22-117](). |
| `backend/tests/conftest.py` | Defines shared fixtures including `test_config`, `mock_session`, and `mock_data_layer` [backend/tests/conftest.py:19-129](). |
| `backend/tests/test_context.py` | Tests the `ChainlitContext` and its initialization functions `init_ws_context` and `init_http_context` [backend/tests/test_context.py:1-55](). |
| `backend/tests/test_user_session.py` | Verifies the functionality of `UserSession` for setting and retrieving user-specific data [backend/tests/test_user_session.py:1-14](). |

### Backend Component Interaction Diagram
This diagram shows how the test fixtures interact with the core backend classes during a unit test.

**Backend Test Data Flow**
```mermaid
sequenceDiagram
    participant T as Pytest Function
    participant C as conftest:mock_chainlit_context
    participant S as chainlit.session:WebsocketSession
    participant E as chainlit.emitter:BaseChainlitEmitter
    participant CL as chainlit.callbacks:on_message

    T->>C: Enter async context
    C->>S: Create Mock(spec=WebsocketSession)
    C->>E: Create Mock(spec=BaseChainlitEmitter)
    C->>C: context_var.set(ChainlitContext)
    T->>CL: Execute decorated handle_message
    CL->>E: call send_step (AsyncMock)
    T->>E: assert_called_with(...)
    C->>C: context_var.reset()
```
Sources: [backend/tests/conftest.py:55-82](), [backend/tests/test_callbacks.py:104-130](), [backend/callbacks.py:145-166]()

## End-to-End Testing with Cypress

Chainlit's E2E tests verify the integration between the React frontend and the Python backend.

### Test Organization
E2E tests are organized into directories under `cypress/e2e/`. Each directory typically contains:
*   `main.py`: A complete Chainlit application tailored for the specific test case [cypress/e2e/data_layer/main.py:6-25]().
*   `spec.cy.ts`: The Cypress test script that performs actions in the browser [cypress/e2e/data_layer/spec.cy.ts:1-190]().
*   Supporting files (e.g., `test.txt` for upload tests).

### Cypress Utilities
The `cypress/support/testUtils.ts` file provides high-level commands to interact with the Chainlit UI:
*   `submitMessage(message)`: Types into `#chat-input` and clicks `#chat-submit` [cypress/support/testUtils.ts:11-17]().
*   `setupWebSocketListener(eventType, callback)`: Stubs the browser's `WebSocket` to intercept and validate Socket.IO events (prefixed with `42`) [cypress/support/testUtils.ts:104-136]().
*   `mountCopilotWidget(config)`: Programmatically mounts the Chainlit Copilot widget for integration testing [cypress/support/testUtils.ts:46-57]().

### Data Layer Testing Example
The Data Layer E2E test demonstrates how Chainlit handles persistence. It uses a `TestDataLayer` class that inherits from `cl_data.BaseDataLayer` and mocks operations like `get_user`, `create_step`, and `list_threads` [cypress/e2e/data_layer/main.py:95-225]().

**Data Layer Test Flow**
```mermaid
graph TD
    subgraph "Python Backend (main.py)"
        DL["TestDataLayer"]
        DL -- "persists to" --> P["thread_history.pickle"]
        DL -- "implements" --> CS["create_step"]
        DL -- "implements" --> LT["list_threads"]
    end

    subgraph "Cypress Browser (spec.cy.ts)"
        UI["UI Selectors"]
        UI -- "clicks" --> FB["POSITIVE_FEEDBACK"]
        UI -- "verifies" --> TH["THREAD_HISTORY"]
    end

    UI -- "WebSocket / HTTP" --> DL
```
Sources: [cypress/e2e/data_layer/main.py:95-170](), [cypress/e2e/data_layer/spec.cy.ts:7-26]()

## Running Tests

### Backend Tests
To run the backend suite, navigate to the `backend` directory and use `uv` [CONTRIBUTING.md:151-154]().
```bash
cd backend
uv run pytest --cov=chainlit
```
The `test_config` fixture ensures that a temporary root path is used, preventing tests from modifying the developer's local `.chainlit` folder [backend/tests/conftest.py:120-129]().

### Frontend Tests
Frontend unit tests use `vitest` and are executed via `pnpm` [CONTRIBUTING.md:156-162]().
```bash
# From repo root
pnpm test
```

### E2E Tests
E2E tests require the Chainlit server to be spawned for each spec. The `cypress.config.ts` handles the lifecycle of the Chainlit server, using `fkill` to ensure the port (default `8000`) is clear before starting a new test spec via `runChainlit()` [cypress.config.ts:8-53](), [cypress/support/run.ts:9-74]().

```bash
# Run all E2E tests
pnpm test:e2e

# Run specific spec
pnpm test:e2e --spec cypress/e2e/copilot
```

## CI Integration
Chainlit uses GitHub Actions to automate testing via `.github/workflows/tests.yaml` [github/workflows/tests.yaml:1-29]():
*   **Matrix Testing**: Runs backend tests against Python versions 3.10, 3.11, 3.12, and 3.13 [github/workflows/tests.yaml:11-13]().
*   **Backend Step**: Executes `uv run pytest --cov=chainlit/` [github/workflows/tests.yaml:25-26]().
*   **Frontend Step**: Executes `pnpm run test` [github/workflows/tests.yaml:27-28]().
*   **E2E Workflow**: Executes the Cypress suite on both Ubuntu and Windows runners to ensure cross-platform compatibility [CONTRIBUTING.md:164-188]().

Sources: [backend/tests/conftest.py:120-129](), [cypress.config.ts:1-75](), [CONTRIBUTING.md:145-188](), [.github/workflows/tests.yaml:1-28]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/tailwind.config.js](frontend/tailwind.config.js)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [libs/copilot/package.json](libs/copilot/package.json)
- [libs/copilot/pnpm-lock.yaml](libs/copilot/pnpm-lock.yaml)
- [libs/copilot/tsconfig.json](libs/copilot/tsconfig.json)
- [libs/react-client/package.json](libs/react-client/package.json)
- [libs/react-client/pnpm-lock.yaml](libs/react-client/pnpm-lock.yaml)
- [libs/react-client/tsconfig.build.json](libs/react-client/tsconfig.build.json)
- [libs/react-client/tsconfig.json](libs/react-client/tsconfig.json)
- [tsconfig.json](tsconfig.json)
- [uv.lock](uv.lock)

</details>



This document describes the build system for the Chainlit project. It covers how the frontend and backend are built, how assets are integrated, and the custom build logic that ensures the Python package includes all necessary frontend artifacts.

---

## Purpose and Scope

The Chainlit build system orchestrates a multi-language monorepo. It ensures that the React-based frontend and the Python-based backend are synchronized, particularly when distributing the framework via PyPI.

This page explains:
- The coordinated build process for the frontend (React/TypeScript) and backend (Python/FastAPI).
- The use of `pnpm` for frontend dependency management and asset generation.
- The integration of a custom `Hatchling` build hook in the Python packaging process.
- How frontend and copilot widget assets are embedded into the Python package.

---

## High-Level Build Flow

The build process is designed to be "frontend-first" during packaging. When a Python build is triggered (e.g., via `uv build`), the system automatically builds the TypeScript libraries and the React frontend before bundling the backend.

### Build Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Frontend & Libs Build (pnpm)"
        A["package.json: build"] --> B["@chainlit/react-client"]
        A --> C["@chainlit/copilot"]
        A --> D["@chainlit/app (frontend)"]
        B -- "tsup" --> B_DIST["libs/react-client/dist"]
        C -- "vite build" --> C_DIST["libs/copilot/dist"]
        D -- "vite build" --> D_DIST["frontend/dist"]
    end

    subgraph "Backend Build Hook (Python)"
        F["uv build / pip install"] --> G["Hatchling Build System"]
        G --> H["CustomBuildHook (backend/build.py)"]
        H --> I["run_subprocess('pnpm install')"]
        I --> J["run_subprocess('pnpm build')"]
        J --> K["copy_frontend()"]
        J --> L["copy_copilot()"]
    end

    subgraph "Final Distribution"
        K --> M["backend/chainlit/frontend/dist"]
        N --> O["backend/chainlit/copilot/dist"]
        M & O --> P["Python Wheel (.whl)"]
    end
```

Sources:
[libs/react-client/package.json:7](), [frontend/package.json:8](), [libs/copilot/package.json:8]()

---

## Frontend Build: pnpm and Vite

The frontend build is managed by `pnpm` at the project root using recursive script execution.

### Key Build Scripts
The root `package.json` defines the entry point for the entire workspace build:

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `build` | `pnpm run --recursive build` | Triggers the build script in every workspace package (libs and frontend). |
| `type-check` | `pnpm run --parallel type-check` | Runs TypeScript validation across all packages simultaneously. |

#### Package-Specific Build Commands
1.  **@chainlit/react-client**: Uses `tsup` to bundle the core WebSocket client into ESM and CJS formats [libs/react-client/package.json:7](). The `tsconfig.build.json` is used for this specific build [libs/react-client/tsconfig.build.json]().
2.  **@chainlit/app (frontend)**: Uses `vite build` to generate the main React application bundle [frontend/package.json:8](). The `vite.config.ts` configures this build, including plugins like `@vitejs/plugin-react-swc` and `vite-plugin-svgr` [frontend/vite.config.ts](). Tailwind CSS is configured via `frontend/tailwind.config.js` [frontend/tailwind.config.js]().
3.  **@chainlit/copilot**: Uses `vite build` to bundle the embeddable widget [libs/copilot/package.json:8](). Its `tsconfig.json` specifies `target: ESNext` and `moduleResolution: Node` [libs/copilot/tsconfig.json:2-3,19]().

Sources:
[libs/react-client/package.json:5-10](), [frontend/package.json:5-11](), [libs/copilot/package.json:5-14](), [libs/react-client/tsconfig.build.json](), [frontend/vite.config.ts](), [frontend/tailwind.config.js](), [libs/copilot/tsconfig.json:2-3,19]()

---

## Backend Build: uv and CustomBuildHook

Chainlit uses `hatchling` as its build backend. To automate the inclusion of frontend assets during the Python packaging process, a custom build hook is implemented in `backend/build.py`.

### CustomBuildHook Implementation
The `CustomBuildHook` class inherits from `BuildHookInterface` [backend/build.py:108-109](). Its `initialize` method calls the `build()` function, which performs the following:

1.  **Environment Check**: It identifies the `project_root` and checks for a `package.json` to ensure it is building from source rather than an sdist [backend/build.py:81-86]().
2.  **Dependency Installation**: Runs `pnpm install --frozen-lockfile` to ensure a consistent build environment [backend/build.py:30-31]().
3.  **UI Generation**: Executes `pnpm build` (which maps to the recursive build script) [backend/build.py:34-35]().
4.  **Asset Integration**: Moves the generated static files into the Python package structure using `copy_frontend()` and `copy_copilot()` [backend/build.py:56-68](), [backend/build.py:94-95]().

### Asset Mapping

| Source Directory | Destination in Package | Description |
| :--- | :--- | :--- |
| `frontend/dist` | `backend/chainlit/frontend/dist` | The main Chat UI application assets. |
| `libs/copilot/dist` | `backend/chainlit/copilot/dist` | The embeddable Copilot widget assets. |

Sources:
[backend/build.py:56-68](), [backend/build.py:108-110]()

---

## Code Entity Mapping

The following diagram bridges the gap between the conceptual build stages and the specific Python/Node entities responsible for them.

```mermaid
flowchart LR
    subgraph "Python Entities (backend/build.py)"
        CBH["class CustomBuildHook"]
        B_FUNC["def build()"]
        CF["def copy_frontend()"]
        CC["def copy_copilot()"]
        RS["def run_subprocess()"]
        PNPM_INST["def pnpm_install()"]
        PNPM_BUILDUI["def pnpm_buildui()"]
    end

    subgraph "Node Entities (package.json)"
        PNPM_CLI["pnpm executable"]
        B_SCR["script: build"]
        F_VITE["vite build (frontend/package.json)"]
        C_VITE["vite build (libs/copilot/package.json)"]
        R_TSUP["tsup (libs/react-client/package.json)"]
    end

    CBH -- "calls" --> B_FUNC
    B_FUNC -- "invokes" --> PNPM_INST
    PNPM_INST -- "calls" --> RS
    B_FUNC -- "invokes" --> PNPM_BUILDUI
    PNPM_BUILDUI -- "calls" --> RS
    RS -- "executes" --> PNPM_CLI
    PNPM_CLI -- "runs" --> B_SCR
    B_SCR -- "recursive" --> F_VITE
    B_SCR -- "recursive" --> C_VITE
    B_SCR -- "recursive" --> R_TSUP
    B_FUNC -- "finalizes with" --> CF
    B_FUNC -- "finalizes with" --> CC
```

Sources:
[backend/build.py:17-110](), [frontend/package.json:8](), [libs/copilot/package.json:8](), [libs/react-client/package.json:7]()

---

## TypeScript Configuration

The project utilizes TypeScript for its frontend components and libraries. Each package has its own `tsconfig.json` or `tsconfig.build.json` to manage compilation settings.

### Frontend (`@chainlit/app`)
The main frontend application's `tsconfig.json` is implicitly used by Vite. It defines `target: ESNext`, `lib: ["DOM", "DOM.Iterable", "ESNext"]`, and `jsx: react-jsx`. It also sets `baseUrl: ./src` and `paths: { "@/*": ["./*"] }` for module resolution [libs/copilot/tsconfig.json:2-9]().

### React Client Library (`@chainlit/react-client`)
The `@chainlit/react-client` library uses `tsconfig.build.json` for its `tsup` build process. Key settings include `composite: true`, `declaration: true`, `module: system`, and `target: es5` [libs/react-client/tsconfig.json:2,12,17,29](). It also defines `baseUrl: .` and `rootDir: .` [libs/react-client/tsconfig.json:4-5]().

### Copilot Widget (`@chainlit/copilot`)
The `copilot` widget's `tsconfig.json` is similar to the main frontend, with `target: ESNext`, `lib: ["DOM", "DOM.Iterable", "ESNext"]`, and `jsx: react-jsx` [libs/copilot/tsconfig.json:2-5,23](). It also uses `baseUrl: ./src` and `paths: { "@/*": ["./*"] }` [libs/copilot/tsconfig.json:7-9]().

Sources:
[libs/copilot/tsconfig.json:2-9,23](), [libs/react-client/tsconfig.json:2,4-5,12,17,29]()

---

## Vite and Tailwind CSS Setup

Vite is used as the build tool for the main frontend application and the Copilot widget, providing fast development and optimized production builds. Tailwind CSS is integrated for styling.

### Vite Configuration
The `frontend/vite.config.ts` file configures the Vite build for the main application. It includes:
- `@vitejs/plugin-react-swc`: For fast React compilation using SWC.
- `vite-plugin-svgr`: To import SVG files as React components.
- `vite-tsconfig-paths`: To enable TypeScript path aliases in Vite.

### Tailwind CSS
Tailwind CSS is configured in `frontend/tailwind.config.js`. It specifies:
- `darkMode: ['class']`: Enables dark mode based on a class.
- `content: ['./index.html', './src/**/*.{ts,tsx,js,jsx}']`: Defines files to scan for Tailwind classes.
- `theme.extend`: Customizes colors, border radii, keyframes, and animations, including specific colors for `sidebar` and `command` [frontend/tailwind.config.js:55-65]().
- `plugins: [animate]`: Integrates `tailwindcss-animate` for animations [frontend/tailwind.config.js:127]().

Sources:
[frontend/vite.config.ts](), [frontend/tailwind.config.js:1-128]()

---

## Build Robustness and Error Handling

The build script `backend/build.py` implements specific measures to handle failures during the build process:

-   **Signal Propagation**: `run_subprocess` uses `subprocess.run(..., check=True)` to ensure that any failure in the frontend build process immediately halts the Python build and raises an exception [backend/build.py:17-27]().
-   **Directory Cleanup**: The `copy_directory` function ensures that the destination is cleared before copying. If a `KeyboardInterrupt` occurs, it cleans up partial copies to prevent a corrupted package state [backend/build.py:38-54]().
-   **Custom Exceptions**: A `BuildError` class is used to wrap and report failures in a user-friendly manner [backend/build.py:11-14]().

Sources:
[backend/build.py:11-14](), [backend/build.py:27](), [backend/build.py:38-54]()

---

## Summary Table: Build System Components

| Component | Responsibility | Primary Files |
| :--- | :--- | :--- |
| **Package Manager** | Node.js dependency and script orchestration | `package.json`, `pnpm-lock.yaml` |
| **Python Build Backend** | Python packaging and distribution | `pyproject.toml` (hatchling) |
| **Build Hook** | Orchestrating UI build during Python package creation | `backend/build.py` |
| **Bundlers** | Compiling TS/React into browser-ready assets | `vite.config.ts`, `tsup` |
| **CI Integration** | Automated dependency installation and sync | `.github/actions/uv-python-install/action.yaml` |

Sources:
[libs/react-client/package.json:1-86](), [frontend/package.json:1-134](), [libs/copilot/package.json:1-92](), [libs/react-client/pnpm-lock.yaml:1-107](), [frontend/pnpm-lock.yaml:1-158](), [libs/copilot/pnpm-lock.yaml:1-161](), [uv.lock:1-10]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitattributes](.gitattributes)
- [.github/actions/pnpm-node-install/action.yaml](.github/actions/pnpm-node-install/action.yaml)
- [.github/workflows/check-frontend.yaml](.github/workflows/check-frontend.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/close_stale.yml](.github/workflows/close_stale.yml)
- [.github/workflows/copilot-setup-steps.yaml](.github/workflows/copilot-setup-steps.yaml)
- [.github/workflows/e2e-tests.yaml](.github/workflows/e2e-tests.yaml)
- [.github/workflows/publish-libs.yaml](.github/workflows/publish-libs.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.prettierignore](.prettierignore)
- [RELENG.md](RELENG.md)
- [SECURITY.md](SECURITY.md)
- [lint-staged.config.js](lint-staged.config.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/check-pnpm-overrides.mjs](scripts/check-pnpm-overrides.mjs)

</details>



This page documents the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Chainlit monorepo. The pipeline is implemented using GitHub Actions and is responsible for testing, linting, building, and publishing both the Python backend and the TypeScript/React frontend packages.

For local development and testing, see [Development Setup](11.1) and [Testing](11.2).

## Pipeline Overview

The Chainlit CI/CD pipeline is composed of modular GitHub Actions workflows, custom composite actions, and a build system that coordinates both backend and frontend assets. The pipeline ensures code quality, cross-platform compatibility, and reliable publishing to PyPI and npm.

The pipeline follows a three-stage pattern:
1.  **Pre-commit hooks** - Local quality gates using `husky` and `lint-staged`.
2.  **CI workflows** - Automated testing and linting on GitHub Actions.
3.  **Publishing workflows** - Package distribution to PyPI and npm.

### CI/CD Pipeline High-Level Flow

```mermaid
flowchart TD
    subgraph "LocalDevelopment"
        GitCommit["git commit"]
        Husky[".husky/pre-commit"]
        LintStaged["lint-staged"]
    end

    subgraph "TriggerEvents"
        PR["pull_request"]
        Push["push to main/dev/release/*"]
        MergeGroup["merge_group"]
        Release["release:published"]
        Manual["workflow_dispatch"]
    end

    subgraph "WorkflowFiles"
        CI["ci.yaml"]
        Tests["tests.yaml"]
        E2E["e2e-tests.yaml"]
        CheckBackend["check-backend.yaml"]
        CheckFrontend["check-frontend.yaml"]
        Publish["publish.yaml"]
        PublishLibs["publish-libs.yaml"]
    end

    subgraph "CustomActions"
        PnpmNodeInstall["pnpm-node-install"]
        UVPythonInstall["uv-python-install"]
    end

    subgraph "BuildSystem"
        UvBuild["uv build"]
        CustomBuildHook["CustomBuildHook"]
    end

    GitCommit --> Husky
    Husky --> LintStaged
    
    PR --> CI
    Push --> CI
    MergeGroup --> CI
    Release --> Publish
    Release --> PublishLibs
    Manual --> Publish
    Manual --> PublishLibs

    CI --> Tests
    CI --> CheckBackend
    CI --> E2E
    CI --> CheckFrontend

    Publish --> CI
    PublishLibs --> CI

    Tests --> UVPythonInstall
    CheckBackend --> UVPythonInstall
    E2E --> PnpmNodeInstall
    E2E --> UVPythonInstall

    Publish --> UvBuild
    UvBuild --> CustomBuildHook
```

**Sources:**  
[.github/workflows/ci.yaml:1-31](), [.github/workflows/publish.yaml:1-12](), [.github/workflows/publish-libs.yaml:1-12](), [.github/workflows/e2e-tests.yaml:1-4](), [.github/actions/pnpm-node-install/action.yaml:1-2]()

## Continuous Integration Workflows

### Main CI Workflow: `ci.yaml`

The main CI workflow is defined in [.github/workflows/ci.yaml:1-42](). It is triggered by `pull_request` and `push` events to `main`, `dev`, or `release/**` branches, as well as `merge_group` and `workflow_dispatch` [.github/workflows/ci.yaml:3-10]().

The workflow orchestrates the following jobs:

| Job Name         | Purpose                        | Workflow File                    |
|------------------|-------------------------------|----------------------------------|
| `check-backend`  | Python linting and type check  | `check-backend.yaml`             |
| `check-frontend` | Frontend linting and formatting| `check-frontend.yaml`            |
| `tests`          | Unit and integration tests     | `tests.yaml`                     |
| `e2e-tests`      | End-to-end Cypress tests       | `e2e-tests.yaml`                 |
| `ci`             | Final status aggregator        | Inline in `ci.yaml`              |

The `ci` job uses the pattern `if: always()` to ensure it runs even if dependencies fail, then propagates failure if any dependent job failed [.github/workflows/ci.yaml:31-42]().

**Sources:**  
[.github/workflows/ci.yaml:19-42]()

### Testing Matrix

The `tests` job defined in `tests.yaml` uses a matrix strategy to test the backend on multiple Python versions.
Each matrix job:
1.  Installs Node.js and pnpm via the `pnpm-node-install` action.
2.  Installs Python and uv via the `uv-python-install` action, including `tests` and `custom-data` extras.
3.  Runs backend tests: `uv run --no-project pytest --cov=chainlit/`.
4.  Runs frontend tests: `pnpm run test`.

**Sources:**  
[.github/workflows/ci.yaml:25-27]()

## End-to-End Testing Pipeline

The E2E workflow uses Cypress to test the full stack on both `ubuntu-latest` and `windows-latest` runners [.github/workflows/e2e-tests.yaml:39]().

### E2E Sharding and Execution

To optimize execution time, E2E tests are parallelized across shards. The `prepare` job validates the shard count and generates an index matrix [.github/workflows/e2e-tests.yaml:14-32]().

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Prepare as "Prepare Job"
    participant Matrix as "E2E Matrix Job"
    participant Cypress as "pnpm test:e2e"
    
    GHA->>Prepare: workflow_call
    Prepare->>Prepare: "Compute shard indexes (jq)"
    Prepare-->>Matrix: "outputs.indexes"
    Matrix->>Matrix: "Checkout Code"
    Matrix->>Matrix: "Cache Cypress Binary"
    Matrix->>Matrix: "uv-python-install (--extra tests)"
    Matrix->>Cypress: "Execute Shard (SPLIT_INDEX1)"
    Cypress->>GHA: "Upload screenshots (if failed)"
```

The workflow caches the Cypress binary to speed up execution [.github/workflows/e2e-tests.yaml:48-52]() and uploads screenshots as artifacts if the tests fail [.github/workflows/e2e-tests.yaml:71-75]().

**Sources:**  
[.github/workflows/e2e-tests.yaml:14-75]()

## Pre-commit Hooks and Quality Gates

The project uses `husky` and `lint-staged` for local pre-commit hooks to enforce code quality standards before changes are committed. The `prepare` script in `package.json` ensures `husky` is installed, which then manages the pre-commit hook [package.json:27-28]().

The `lint-staged.config.js` file defines the actions to run on staged files:
-   **Prettier**: Formats all files, with specific exclusions for `.cursor` and `.claude` directories [lint-staged.config.js:3-4]().
-   **ESLint**: Fixes linting issues for JavaScript/TypeScript files [lint-staged.config.js:6]().
-   **TypeScript Type Checking**: Runs `pnpm type-check` for `frontend` and `libs/react-client` [lint-staged.config.js:8-12]().
-   **Python Linting/Formatting/Type Checking**: Uses `uv run scripts/lint.py --fix`, `uv run scripts/format.py`, and `uv run scripts/type_check.py` for Python files [lint-staged.config.js:20-24]().
-   **Actionlint**: Lints GitHub Actions workflow files [lint-staged.config.js:26]().

```mermaid
graph TD
    A[Git Add] --> B{Staged Files};
    B --> C[Git Commit];
    C --> D[Husky Pre-commit Hook];
    D --> E[lint-staged];

    subgraph "lint-staged.config.js Actions"
        F{Prettier: `pnpm format:files`}
        G{ESLint: `pnpm lint:fix`}
        H{TypeScript Type Check: `pnpm --filter @chainlit/app type-check`}
        I{Python Lint/Format/Type Check: `uv run scripts/lint.py`, `uv run scripts/format.py`, `uv run scripts/type_check.py`}
        J{Actionlint: `uv run actionlint`}
        E --> F;
        E --> G;
        E --> H;
        E --> I;
        E --> J;
    end

    F --> K{All checks pass?};
    G --> K;
    H --> K;
    I --> K;
    J --> K;

    K -- Yes --> L[Commit Successful];
    K -- No --> M[Commit Aborted];
```

**Sources:**  
[package.json:27-28](), [lint-staged.config.js:1-27]()

## Publishing Pipeline

### Python Package Publishing: `publish.yaml`

The `publish.yaml` workflow [.github/workflows/publish.yaml:1-80]() automates distribution to PyPI or TestPyPI.

#### Validation and Security
The `validate` job ensures that only builds from the `main` branch or release tags are published to the production PyPI registry [.github/workflows/publish.yaml:17-30](). It uses Trusted Publishing via OIDC, requiring the `id-token: write` permission [.github/workflows/publish.yaml:43-45]().

#### Build and Verification
The `build-n-publish` job performs the following:
1.  Builds the distribution: `uv build` in the `backend` directory [.github/workflows/publish.yaml:55-57]().
2.  **Verification**: Unpacks the generated wheel to ensure the `frontend/dist` and `copilot/dist` folders are correctly bundled within the package [.github/workflows/publish.yaml:59-64]().
3.  Publishes to the target repository using `pypa/gh-action-pypi-publish` [.github/workflows/publish.yaml:66-80]().

### Frontend Library Publishing: `publish-libs.yaml`

The `publish-libs.yaml` workflow [.github/workflows/publish-libs.yaml:1-52]() handles the npm registry publication for workspace libraries.
1.  **Build**: It builds the `@chainlit/react-client` library [.github/workflows/publish-libs.yaml:47-48]().
2.  **Publish**: Publishes packages recursively using `pnpm publish --recursive --no-git-checks` [.github/workflows/publish-libs.yaml:50-52]().

**Sources:**  
[.github/workflows/publish.yaml:1-80](), [.github/workflows/publish-libs.yaml:1-52]()

## Release Process

The release process is documented in `RELENG.md`. It involves manual version bumping in `backend/chainlit/version.py` and `libs/*/package.json` [RELENG.md:16-19](), followed by creating a GitHub Release [RELENG.md:25-31]().

### Build and Release Entity Association

```mermaid
flowchart LR
    subgraph "Code Entities"
        VersionFile["backend/chainlit/version.py"]
        PackageJson["libs/*/package.json"]
        BuildHook["CustomBuildHook"]
    end

    subgraph "CI/CD Actions"
        UvBuild["uv build"]
        PnpmPublish["pnpm publish"]
        PypiPublish["pypa/gh-action-pypi-publish"]
    end

    subgraph "Distribution"
        PyPI["PyPI / TestPyPI"]
        NPM["NPM Registry"]
    end

    VersionFile -- "Sets version for" --> UvBuild
    PackageJson -- "Sets version for" --> PnpmPublish
    UvBuild -- "Invokes" --> BuildHook
    UvBuild -- "Uploads to" --> PypiPublish
    PypiPublish --> PyPI
    PnpmPublish --> NPM
```

**Sources:**  
[RELENG.md:16-19](), [.github/workflows/publish.yaml:56-77](), [.github/workflows/publish-libs.yaml:48-52]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/pnpm-node-install/action.yaml](.github/actions/pnpm-node-install/action.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/copilot-setup-steps.yaml](.github/workflows/copilot-setup-steps.yaml)
- [.github/workflows/e2e-tests.yaml](.github/workflows/e2e-tests.yaml)
- [.github/workflows/publish-libs.yaml](.github/workflows/publish-libs.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [RELENG.md](RELENG.md)
- [SECURITY.md](SECURITY.md)
- [backend/chainlit/version.py](backend/chainlit/version.py)
- [backend/pyproject.toml](backend/pyproject.toml)

</details>



This document describes the official release process for the Chainlit project. It covers versioning policy, changelog management, release candidate (RC) handling, and the automation that connects GitHub releases to package publishing on PyPI and npm. The intended audience is maintainers and contributors responsible for preparing, reviewing, and publishing new releases.

For information about the continuous integration and deployment pipeline, see [CI/CD Pipeline](#11.4). For details on the build system, see [Build System](#11.3).

---

## Purpose and Scope

This page provides a step-by-step guide to:

- Determining and updating the project version.
- Maintaining the changelog.
- Drafting and publishing releases on GitHub.
- Triggering automated publishing to PyPI and npm registries.
- Handling release candidates (RCs) and stable releases.

It also documents the code entities and configuration files involved in the release process.

---

## Semantic Versioning Policy

Chainlit follows [Semantic Versioning](https://semver.org/) (SemVer) for all published packages:

- **Major** version: Incremented for breaking changes.
- **Minor** version: Incremented for new features that are backward compatible.
- **Patch** version: Incremented for bug fixes and backward-compatible improvements.

Release candidates (RCs) are denoted by appending `-rc` to the version (e.g., `2.11.1-rc`).

**Version sources:**
- Python backend: `backend/chainlit/version.py` [backend/chainlit/version.py:1-1]()
- Frontend libraries: `libs/*/package.json` [RELENG.md:18-18]()

**Sources:**  
[RELENG.md:11-15](), [backend/chainlit/version.py:1-1](), [CHANGELOG.md:5]()

---

## Changelog Maintenance

All notable changes must be documented in `CHANGELOG.md` using the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format. Each release entry should include:

- Version number and release date [CHANGELOG.md:7]().
- Sections for Added, Changed, Fixed, and Breaking changes [CHANGELOG.md:9-23]().
- Clear marking of breaking changes [RELENG.md:22-22]().

Changelog updates are submitted as pull requests and must be reviewed before merging. Recent entries include security fixes [CHANGELOG.md:35-57](), new features like `SECURITY.md` [CHANGELOG.md:61-61](), and library publishing updates [CHANGELOG.md:54-57]().

**Sources:**  
[RELENG.md:20-24](), [CHANGELOG.md:1-24, 35-57, 61]()

---

## Release Preparation Steps

The following table summarizes the main steps in the release process:

| Step | Description | Code/Config Location |
|------|-------------|---------------------|
| 1    | Determine new version (major/minor/patch) | `backend/chainlit/version.py`, `libs/*/package.json` |
| 2    | Update version in code | [backend/chainlit/version.py:1-1]() |
| 3    | Update `CHANGELOG.md` | `CHANGELOG.md` |
| 4    | Create PR for changelog and version bump | GitHub Pull Request |
| 5    | Draft and publish GitHub release | GitHub Releases UI |
| 6    | Automated publishing to PyPI/npm | GitHub Actions workflows |
| 7    | Update documentation/examples if needed | Docs, example code |

**Sources:**  
[RELENG.md:9-35](), [backend/chainlit/version.py:1-1](), [CHANGELOG.md:1-7]()

---

### Detailed Steps

#### 1. Determine the New Version

- Use SemVer rules to decide if the release is major, minor, or patch [RELENG.md:11-14]().
- Discuss with maintainers if unsure [RELENG.md:14-14]().

#### 2. Bump the Version

- Update the version string in `backend/chainlit/version.py` [backend/chainlit/version.py:1-1]().
- Update versions in `libs/*/package.json` if frontend libraries have changed [RELENG.md:18-18]().

#### 3. Update the Changelog

- Add a new section to `CHANGELOG.md` for the upcoming version [RELENG.md:20-21]().
- List all changes, marking breaking changes clearly [RELENG.md:22-22]().

#### 4. Create and Merge PR

- Submit a pull request with the version and changelog updates [RELENG.md:21-21]().
- Get the PR reviewed and merged [RELENG.md:23-23]().

#### 5. Draft and Publish GitHub Release

- Go to the "Releases" page on GitHub [RELENG.md:26-26]().
- Click "Draft a new release".
- Set the tag to the new version (e.g., `2.11.1`) [RELENG.md:27-27]().
- Use the "Generate release notes" button to auto-populate from the changelog [RELENG.md:28-28]().
- Edit as needed and publish the release [RELENG.md:31-31]().

#### 6. Automated Publishing

- Publishing to PyPI and npm is triggered by the GitHub release event [.github/workflows/publish.yaml:11-12](), [.github/workflows/publish-libs.yaml:11-12]().
- The automation ensures only releases from the `main` branch or release tags are published to production registries [.github/workflows/publish.yaml:23-29]().

#### 7. Update Documentation and Examples

- If there are breaking changes or new features, update documentation and example code to match the new version [RELENG.md:33-35]().

**Sources:**  
[RELENG.md:11-35](), [backend/chainlit/version.py:1-1](), [CHANGELOG.md:1-7](), [.github/workflows/publish.yaml:23-29]()

---

## Release Candidate (RC) Handling

- RC releases are used for pre-release testing [RELENG.md:39-39]().
- RC versions are suffixed with `-rc` (e.g., `2.11.1-rc`) [RELENG.md:40-40]().
- Normally only bug fixes should be added between an RC and the final release [RELENG.md:41-41]().
- When publishing the final release, remove the `-rc` suffix [RELENG.md:30-30]().

**Sources:**  
[RELENG.md:37-42]()

---

## Code Entities and Automation

### Diagram: Release Process—File Changes to Package Registries

This diagram maps natural language steps to the specific code entities and CI/CD scripts that execute the release.

```mermaid
flowchart TD
    VersionPy["backend/chainlit/version.py<br/>__version__ = 'X.Y.Z'"] --> CommitPR["GitHub Pull Request"]
    PackageJson["libs/*/package.json<br/>version: 'X.Y.Z'"] --> CommitPR
    Changelog["CHANGELOG.md<br/>[X.Y.Z] - YYYY-MM-DD"] --> CommitPR
    CommitPR --> MainBranch["main branch"]
    MainBranch --> DraftRelease["GitHub Release UI<br/>Create tag: X.Y.Z"]
    DraftRelease --> PublishRelease["Publish Release"]
    PublishRelease --> ReleaseEvent["release:published event"]
    ReleaseEvent --> PublishYaml[".github/workflows/publish.yaml"]
    ReleaseEvent --> PublishLibsYaml[".github/workflows/publish-libs.yaml"]
    
    PublishYaml --> ValidateJob["validate job<br/>Check branch == main"]
    ValidateJob --> CIJob["ci job<br/>(.github/workflows/ci.yaml)"]
    CIJob --> BuildNPublish["build-n-publish job"]
    BuildNPublish --> UvBuild["uv build<br/>in backend/"]
    UvBuild --> WheelFile["backend/dist/chainlit-X.Y.Z-py3-none-any.whl"]
    WheelFile --> CheckStep["Check frontend/copilot<br/>artifacts in wheel"]
    CheckStep --> PyPIAction["pypa/gh-action-pypi-publish<br/>with OIDC Trusted Publishing"]
    PyPIAction --> PyPIRegistry["PyPI: pip install chainlit==X.Y.Z"]

    PublishLibsYaml --> CIJobLibs["ci job"]
    CIJobLibs --> BuildLibs["pnpm --filter @chainlit/react-client build"]
    BuildLibs --> PublishNpm["pnpm publish --recursive"]
    PublishNpm --> NpmRegistry["npm registry"]
```

**Sources:**  
[RELENG.md:9-42](), [backend/chainlit/version.py:1-1](), [CHANGELOG.md:1-7](), [.github/workflows/publish.yaml:1-80](), [.github/workflows/publish-libs.yaml:1-52]()

---

### Diagram: Release Automation—Code to Registry

This diagram shows the relationship between the `hatchling` build system and the GitHub Actions workflows.

```mermaid
flowchart TD
    GitHubRelease["GitHub Release (tag)"] -->|Triggers| PublishWorkflow[".github/workflows/publish.yaml"]
    ManualDispatch["workflow_dispatch input"] -->|Triggers| PublishWorkflow
    PublishWorkflow -->|"needs: ci"| CIWorkflow[".github/workflows/ci.yaml (all checks)"]
    CIWorkflow -->|All pass| BuildStep["uv build in backend/"]
    BuildStep -->|hatchling.build| BackendDist["backend/dist/chainlit-*.whl"]
    BackendDist --> CheckArtifacts["Check frontend/copilot in wheel"]
    CheckArtifacts -->|Verify| FrontendDist["chainlit/frontend/dist/*"]
    CheckArtifacts -->|Verify| CopilotDist["chainlit/copilot/dist/*"]
    CheckArtifacts --> PublishAction["pypa/gh-action-pypi-publish"]
    PublishAction -->|use_testpypi=true| TestPyPI["TestPyPI Registry"]
    PublishAction -->|use_testpypi=false| PyPI["PyPI Registry"]
```

**Sources:**  
[.github/workflows/publish.yaml:1-80](), [.github/workflows/ci.yaml:1-42](), [backend/pyproject.toml:113-139]()

---

## Key Files and Configuration

| File/Path | Purpose | Key Content |
|-----------|---------|-------------|
| `backend/chainlit/version.py` | Python backend version string | `__version__ = "2.12.0"` [backend/chainlit/version.py:1-1]() |
| `libs/*/package.json` | Library version | `"version": "X.Y.Z"` |
| `CHANGELOG.md` | Human-readable changelog | Keep a Changelog format |
| `RELENG.md` | Maintainer release instructions | Step-by-step release guide |
| `.github/workflows/publish.yaml` | PyPI/TestPyPI publishing workflow | Triggers on `release: [published]` |
| `.github/workflows/publish-libs.yaml` | npm publishing workflow | Uses OIDC Trusted Publishing |
| `.github/workflows/ci.yaml` | CI orchestrator (pytest, lint, e2e) | Required by publish workflows |
| `backend/pyproject.toml` | Python build configuration | hatchling build system, version path, artifacts |

### Build System Configuration

The Python package build is configured via `backend/pyproject.toml` [backend/pyproject.toml:1-139]():

```toml
[tool.hatch.version]
path = "chainlit/version.py"

[tool.hatch.build.targets.sdist]
artifacts = [
    "chainlit/frontend/dist/**/*",
    "chainlit/copilot/dist/**/*"
]

[tool.hatch.build.targets.wheel]
packages = ["chainlit"]
artifacts = [
    "chainlit/frontend/dist/**/*",
    "chainlit/copilot/dist/**/*"
]
```

This ensures:
- Version is read from `backend/chainlit/version.py` [backend/pyproject.toml:139]().
- A custom build hook at `backend/build.py` runs during build [backend/pyproject.toml:123-124]().
- Wheel and source distribution include `chainlit/frontend/dist/` and `chainlit/copilot/dist/` [backend/pyproject.toml:126-137]().

**Sources:**  
[backend/chainlit/version.py:1-1](), [CHANGELOG.md:1-7](), [RELENG.md:1-43](), [.github/workflows/publish.yaml:1-80](), [backend/pyproject.toml:1-139](), [.github/workflows/ci.yaml:1-42]()

---

## Automation Details

### PyPI Publishing Workflow

The `.github/workflows/publish.yaml` workflow handles Python package publishing:

| Step | Action | Implementation |
|------|--------|----------------|
| Trigger | GitHub release published or manual dispatch | `on: release: [published]` / `on: workflow_dispatch` [.github/workflows/publish.yaml:3-12]() |
| Validation | Check branch is `main` or event is `release` | [.github/workflows/publish.yaml:22-29]() |
| CI Gate | Require all CI checks to pass | `needs: [ci]` at line 38 [.github/workflows/publish.yaml:38-38]() |
| Build | Build Python distribution with `uv` | `uv build` in `backend/` directory [.github/workflows/publish.yaml:56-57]() |
| Verify | Check frontend/copilot artifacts in wheel | Unpack wheel and verify paths exist [.github/workflows/publish.yaml:59-64]() |
| Publish | Upload to PyPI or TestPyPI | Uses `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/publish.yaml:66-80]() |

**Key features:**
- Supports publishing to TestPyPI for pre-release testing via `use_testpypi` input [.github/workflows/publish.yaml:6-10]().
- Validates that the wheel includes `chainlit/frontend/dist` and `chainlit/copilot/dist` [backend/pyproject.toml:126-137]().
- Uses OIDC Trusted Publishing (permission `id-token: write`) [.github/workflows/publish.yaml:45-45]().
- Only publishes after all CI workflows pass (pytest, lint-backend, e2e-tests, lint-ui) [.github/workflows/ci.yaml:35-42]().

### npm Publishing Workflow

The `.github/workflows/publish-libs.yaml` workflow handles frontend library publishing:

- Triggers on `release: [published]` or manual dispatch [.github/workflows/publish-libs.yaml:3-12]().
- Validates branch and uses OIDC for trusted publishing [.github/workflows/publish-libs.yaml:22-41]().
- Builds `@chainlit/react-client` using `pnpm` [.github/workflows/publish-libs.yaml:48-48]().
- Publishes recursively with `--no-git-checks` to allow publishing from release tags [.github/workflows/publish-libs.yaml:52-52]().

**Sources:**  
[.github/workflows/publish.yaml:1-80](), [.github/workflows/publish-libs.yaml:1-52](), [.github/workflows/ci.yaml:1-42](), [RELENG.md:9-42]()

---

# Page: AI Agent Tooling and Internal Docs

# AI Agent Tooling and Internal Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.cursor/settings.json](.cursor/settings.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.serena/.gitignore](.serena/.gitignore)
- [.serena/project.yml](.serena/project.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/README.md](docs/README.md)
- [docs/context7.md](docs/context7.md)
- [docs/research/ci-cache-optimization.md](docs/research/ci-cache-optimization.md)
- [docs/research/copilot-type-checking.md](docs/research/copilot-type-checking.md)
- [docs/research/e2e-parallel-execution.md](docs/research/e2e-parallel-execution.md)

</details>



This page details the configuration and conventions used within the Chainlit repository to support AI agent development, internal documentation, and project management. It covers agent-assist configurations for tools like Claude and Cursor, internal research and planning notes, and standard issue templates and CODEOWNERS conventions.

## AI Agent Configuration

The repository includes specific configuration files to guide AI agents in understanding the project structure, allowed operations, and preferred tools.

### Claude Agent Configuration

The `.claude/settings.json` file [`.claude/settings.json:1-20`]() defines permissions and enabled plugins for the Claude AI agent. This configuration restricts the agent's shell command execution to a predefined set of commands, primarily related to project building, testing, linting, and formatting.

```json
{
  "permissions": {
    "allow": [
      "Bash(tsc --noEmit)",
      "Bash(uv run mypy*)",
      "Bash(uv run pytest*)",
      "Bash(uv run ruff*)",
      "Bash(uv run scripts/*)",
      "Bash(pnpm install*)",
      "Bash(pnpm run build*)",
      "Bash(pnpm run lint*)",
      "Bash(pnpm run format*)",
      "Bash(pnpm test*)",
      "Bash(pnpm run test*)"
    ]
  },
  "enabledPlugins": {
    "superpowers@claude-plugins-official": true
  }
}
```

The `permissions.allow` array [`.claude/settings.json:3-14`]() explicitly lists shell commands that Claude is permitted to execute. This is a security measure to prevent unintended operations and guide the agent towards standard development workflows. The `enabledPlugins` section [`.claude/settings.json:17-19`]() enables the `superpowers` plugin, which likely provides enhanced capabilities for code understanding and manipulation.

Sources:
- [.claude/settings.json]()

### Cursor Agent Configuration

The `.cursor/settings.json` file [`.cursor/settings.json:1-7`]() configures the Cursor AI agent, primarily by enabling its `superpowers` plugin.

```json
{
  "plugins": {
    "superpowers": {
      "enabled": true
    }
  }
}
```

This simple configuration indicates that the Cursor agent is intended to operate with its full set of advanced capabilities within the repository.

Sources:
- [.cursor/settings.json]()

### Serena Agent Configuration

The `.serena/project.yml` file [`.serena/project.yml:1-113`]() provides detailed configuration for the Serena AI agent, including project name, supported languages, encoding, and excluded tools.

```yaml
project_name: 'chainlit'
languages:
  - typescript
  - python
  - bash
  - markdown
  - toml
  - yaml
encoding: 'utf-8'
ignore_all_files_in_gitignore: true
excluded_tools: []
```

Key configurations include:
- `project_name`: Identifies the project as 'chainlit' within Serena [`.serena/project.yml:2-2`]()
- `languages`: Specifies the programming languages Serena should support with language servers, including `typescript`, `python`, `bash`, `markdown`, `toml`, and `yaml` [`.serena/project.yml:28-34`]()
- `encoding`: Sets the text file encoding to `utf-8` [`.serena/project.yml:37-37`]()
- `ignore_all_files_in_gitignore`: Ensures that files specified in `.gitignore` are also ignored by Serena [`.serena/project.yml:52-52`]()
- `excluded_tools`: A list of tools that Serena should not use. The provided example shows an empty list, implying all tools are enabled by default [`.serena/project.yml:111-111`]()

The file also lists a comprehensive set of available tools for Serena, such as `execute_shell_command`, `read_file`, `write_memory`, and various symbol/code navigation tools [`.serena/project.yml:73-110`]()

Sources:
- [.serena/project.yml]()

### Shared Agent Guidance

The `AGENTS.md` file [AGENTS.md:1-195]() provides general guidance for all AI agents interacting with the Chainlit codebase. It emphasizes backward compatibility, a "MCP-First Approach," and outlines the project's overview, prerequisites, quick start commands, tech stack, and architecture.

#### Backward Compatibility

A critical directive is that all changes **MUST** be backward-compatible [AGENTS.md:6-6](). If breaking changes are unavoidable, agents are instructed to notify the user and stop, preferring a compatibility layer over retaining legacy code [AGENTS.md:7-8]().

#### MCP-First Approach

Agents are strongly encouraged to use Model Context Protocol (MCP) servers when available [AGENTS.md:10-11](). Specific MCP tools mentioned include:
- **Context7**: For documentation and API references [AGENTS.md:11-11]()
- **Serena**: For code navigation, refactoring, and memory [AGENTS.md:11-12]()
- **GitHub MCP**: For issues, PRs, actions, commits, releases, and code search [AGENTS.md:12-12]()

Fallback to CLI tools, direct file reads, or web searches is only permitted if the corresponding MCP is unavailable or cannot fulfill the request [AGENTS.md:12-13]().

#### Overview and Prerequisites

The document describes Chainlit as a Python framework for conversational AI applications, comprising a Python/FastAPI backend and a React frontend within a pnpm monorepo [AGENTS.md:15-17]().

Prerequisites for development are specified:
- Python: **3.13** (with 3.10+ as minimum) [AGENTS.md:19-19]()
- Node.js: **24+** [AGENTS.md:20-20]()
- `uv`: Python package manager [AGENTS.md:21-21]()
- `pnpm 9`: Node.js package manager [AGENTS.md:22-22]()

#### Quick Start Commands

The `AGENTS.md` provides a comprehensive table of commands for common development tasks:

| Task | Command | Directory | Notes |
| :---------------- | :------------------------------------------------ | :---------- | :------------------------------------------------------------------------------------------------ |
| **Install** | `uv sync --all-extras` | `backend/` | Python dependencies |
| | `pnpm install` | repo root | Node.js dependencies |
| **Build** | `pnpm build` | repo root | All JS packages |
| | `uv build` | `backend/` | Python package (bundles JS assets) |
| | `pnpm --filter @chainlit/react-client build` | repo root | Single JS package |
| **Dev Servers** | `uv run chainlit run chainlit/sample/hello.py -h` | `backend/` | Backend (http://localhost:8000) |
| | `pnpm run dev` | `frontend/` | Frontend (http://localhost:5173, proxies to :8000) |
| **Tests** | `uv run pytest --cov=chainlit/` | `backend/` | All backend tests |
| | `uv run pytest tests/test_file.py` | `backend/` | Single backend test file |
| | `pnpm test` | `frontend/` | Frontend unit tests |
| | `pnpm test` | repo root | E2E (Cypress) |
| **Lint & Format** | `pnpm lint` / `pnpm lint:fix` | repo root | JS/TS linting |
| | `pnpm format-check` / `pnpm format` | repo root | JS/TS formatting |
| | `uv run scripts/lint.py` / `--fix` | repo root | Python linting |
| | `uv run scripts/format.py` / `--check` | repo root | Python formatting |
| **Type Checking** | `uv run scripts/type_check.py` | repo root | Python type checking |
| | `pnpm type-check` | repo root | TypeScript type checking |

Sources:
- [AGENTS.md:25-78]()

#### Commits

The project uses [Conventional Commits](https://www.conventionalcommits.org/) with the format `<type>(<optional scope>): <description>` [AGENTS.md:84-85](). Common types include `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `ci` [AGENTS.md:86-86]().

Crucially, all commits made with AI assistance **must** include a `Co-Authored-By` trailer in the commit message body, identifying the AI agent [AGENTS.md:88-99]().

#### Tech Stack and Architecture

The document provides a detailed breakdown of the project's tech stack across different layers, including Frontend, Backend, LLM integrations, Infra/persistence, and Developer Experience (DX) [AGENTS.md:101-112]().

It also outlines the monorepo structure:
- `backend/`: Python package (published to PyPI) [AGENTS.md:118-118]()
- `frontend/`: React app (built output served by backend) [AGENTS.md:119-119]()
- `libs/react-client/`: `@chainlit/react-client` npm package with React hooks [AGENTS.md:120-121]()

Sources:
- [AGENTS.md:101-121]()

The `CLAUDE.md` file is not provided in the prompt, but its existence suggests it might contain Claude-specific instructions or context beyond the general `AGENTS.md`.

### Diagram: AI Agent Tooling Overview

```mermaid
graph TD
    subgraph "AI Agent Tooling"
        A[".claude/settings.json"] --> B{Claude Agent}
        C[".cursor/settings.json"] --> D{Cursor Agent}
        E[".serena/project.yml"] --> F{Serena Agent}
        G["AGENTS.md"] --> B
        G --> D
        G --> F
    end

    subgraph "Chainlit Repository"
        H[Python Backend]
        I[React Frontend]
        J[JS Libraries]
        K[CI/CD Workflows]
        L[Tests]
    end

    B -- "Allowed Bash Commands" --> K
    B -- "Code Understanding" --> H
    B -- "Code Understanding" --> I
    B -- "Code Understanding" --> J

    D -- "Enhanced Capabilities" --> H
    D -- "Enhanced Capabilities" --> I
    D -- "Enhanced Capabilities" --> J

    F -- "Language Servers" --> H
    F -- "Language Servers" --> I
    F -- "Code Navigation" --> H
    F -- "Code Navigation" --> I
    F -- "Refactoring" --> H
    F -- "Refactoring" --> I

    G -- "Backward Compatibility" --> H
    G -- "Backward Compatibility" --> I
    G -- "MCP-First Approach" --> H
    G -- "MCP-First Approach" --> I
    G -- "Quick Start Commands" --> L
    G -- "Quick Start Commands" --> K
    G -- "Conventional Commits" --> K
```
Sources:
- [.claude/settings.json]()
- [.cursor/settings.json]()
- [.serena/project.yml]()
- [AGENTS.md]()

## Internal Documentation and Research Notes

The `docs/` directory contains internal documentation and research notes crucial for developers and AI coding assistants.

### `docs/README.md`

This file serves as an entry point for Chainlit developers, contributors, and AI coding assistants, linking to contribution guidelines (`CONTRIBUTING.md`), release history (`CHANGELOG.md`), and internal research notes [docs/README.md:1-14]().

The "Research" section specifically points to:
- `research/ci-cache-optimization.md`
- `research/copilot-type-checking.md`
- `research/e2e-parallel-execution.md`

Sources:
- [docs/README.md]()

### `docs/context7.md`

This document lists pre-resolved library IDs for the Context7 MCP, which is used for looking up documentation via the `query-docs` tool [docs/context7.md:1-5](). It categorizes various libraries and frameworks used in Chainlit by their Context7 Library ID, along with notes on their purpose.

Examples include:
- **Language**: Python 3.13 (`/websites/python_3_13`), TypeScript (`/websites/typescriptlang`) [docs/context7.md:6-10]()
- **Backend**: Pydantic (`/websites/pydantic_dev`), FastAPI (`/websites/fastapi_tiangolo`), `python-socketio` (`/miguelgrinberg/python-socketio`) [docs/context7.md:12-19]()
- **LLM integrations**: MCP Python SDK (`/modelcontextprotocol/python-sdk`), LangChain (`/websites/langchain_oss_python_langchain`), LlamaIndex (`/websites/developers_llamaindex_ai_python`) [docs/context7.md:21-32]()
- **Persistence**: SQLAlchemy (`/websites/sqlalchemy_en_20`), `asyncpg` (`/websites/magicstack_github_io_asyncpg_current`), `boto3` (`/boto/boto3`) [docs/context7.md:34-43]()
- **Frontend**: React (`/websites/react_dev`), Vite (`/websites/vite_dev`), Tailwind CSS (`/websites/v3_tailwindcss`), Recoil (planned migration to Zustand `/websites/zustand_pmnd_rs`), `socket.io-client` (`/websites/socket_io_v4_client-api`) [docs/context7.md:54-78]()
- **Testing**: `pytest` (`/websites/pytest_en_stable`), Cypress (`/cypress-io/cypress-documentation`) [docs/context7.md:100-104]()

This document is critical for AI agents to efficiently access external documentation relevant to the Chainlit codebase.

Sources:
- [docs/context7.md]()

### Research Notes

The `docs/research/` directory contains detailed investigations into specific technical challenges and proposed solutions.

#### `docs/research/ci-cache-optimization.md`

This document analyzes the Chainlit CI pipeline to identify bottlenecks and propose cache optimizations [docs/research/ci-cache-optimization.md:1-309]().

**Timing Findings**:
- The critical path is **Windows E2E shards** (13m 12s), with 60% of the time spent on setup [docs/research/ci-cache-optimization.md:9-11]().
- Redundant work includes `pnpm run buildUi` running in 7 jobs, totaling ~8 minutes of cumulative runner time [docs/research/ci-cache-optimization.md:43-49]().

**Current Cache Configuration**:
- `pnpm store`: ✅ Working via `actions/setup-node` [docs/research/ci-cache-optimization.md:59-60]()
- `uv download cache`: ✅ Working via `astral-sh/setup-uv` [docs/research/ci-cache-optimization.md:61-62]()
- `Cypress binary`: ✅ Working on Ubuntu, ⚠️ on Windows via `cypress-io/github-action` [docs/research/ci-cache-optimization.md:63-64]()
- `Python installation`: ✅ Fast on Ubuntu via `actions/setup-python` [docs/research/ci-cache-optimization.md:65-66]()
- `UI build output`: ❌ **Not cached**, rebuilt 14 times per run [docs/research/ci-cache-optimization.md:67-68]()

**Recommended Approaches**:
- **pnpm**: Current configuration is correct [docs/research/ci-cache-optimization.md:83-83]().
- **Cypress binary**: The `cypress-io/github-action` is redundant for installation; `actions/cache` for `~/.cache/Cypress` is recommended [docs/research/ci-cache-optimization.md:119-120]().

Sources:
- [docs/research/ci-cache-optimization.md]()

#### `docs/research/e2e-parallel-execution.md`

This document investigates the feasibility of parallelizing E2E tests, identifying current limitations and proposing solutions [docs/research/e2e-parallel-execution.md:1-110]().

**Current Architecture: Strictly Sequential**:
- **Single Hardcoded Port**: All test backends use port `8000` [docs/research/e2e-parallel-execution.md:9-13]().
- **Kill-Restart Lifecycle Per Spec File**: `cypress.config.ts` orchestrates a kill-start-test-kill cycle using `fkill(:8000)`, which prevents parallel execution [docs/research/e2e-parallel-execution.md:20-30]().
- **Each Spec Has Its Own Chainlit App**: Each test directory contains a unique `main.py` and `.chainlit/config.toml`, requiring server restarts between specs [docs/research/e2e-parallel-execution.md:34-41]().
- **Cypress Runs Specs Sequentially**: Standard `cypress run` processes specs one at a time [docs/research/e2e-parallel-execution.md:44-46]().

**What Would It Take to Parallelize**:
- **Bottlenecks and Solutions**:
    - Hardcoded port `8000`: Assign unique port per worker.
    - Port-based kill: Switch to PID-based process management.
    - Single Cypress browser: Use Cypress Cloud, `sorry-cypress`, `cypress-split`, or CI matrix sharding.
- **Strategy A: CI Matrix Sharding (Simplest)**: Split spec files across GitHub Actions matrix jobs using `--spec` [docs/research/e2e-parallel-execution.md:98-104]().
- **Strategy B: Same-Machine Parallelism (More Work)**: Make `CHAINLIT_APP_PORT` dynamic, use PID tracking, and distribute specs across multiple Cypress processes [docs/research/e2e-parallel-execution.md:106-110]().

Sources:
- [docs/research/e2e-parallel-execution.md]()

#### `docs/research/copilot-type-checking.md`

This document addresses a type-checking issue in the `libs/copilot/` package, where it fails due to direct imports from `@chainlit/app` (the frontend) that rely on path aliases not available in copilot's `tsconfig.json` [docs/research/copilot-type-checking.md:1-916]().

**Problem Statement**: `tsc --noemit` in `libs/copilot/` fails because copilot imports source files from `@chainlit/app`, which uses path aliases defined in the frontend's `tsconfig.json` that are not recognized by copilot's `tsconfig.json` [docs/research/copilot-type-checking.md:4-8]().

**Architecture Summary**:
- **Monorepo Workspace**: Describes the pnpm workspace structure with `frontend/`, `libs/react-client/`, and `libs/copilot/` [docs/research/copilot-type-checking.md:14-20]().
- **Dependency Graph**: `@chainlit/copilot` imports source files from `@chainlit/app` and `dist/` files from `@chainlit/react-client` [docs/research/copilot-type-checking.md:24-28]().
- **How Copilot Imports from `@chainlit/app`**: Copilot uses deep path imports directly into frontend source files, e.g., `import Alert from '@chainlit/app/src/components/Alert'` [docs/research/copilot-type-checking.md:31-47]().
- **Import Categories**: Copilot imports UI components, composite chat views, hooks, Recoil state, utilities, and i18n configuration from the frontend [docs/research/copilot-type-checking.md:61-73]().
- **Contrasted with `@chainlit/react-client`**: `react-client` is a properly published library with `main` and `types` fields in `package.json`, allowing correct imports from its package root [docs/research/copilot-type-checking.md:75-81]().

**How Copilot Is Used**: Copilot is not a published npm package but a self-contained IIFE bundle embedded into the Python backend and served as a drop-in embeddable widget [docs/research/copilot-type-checking.md:85-87]().

Sources:
- [docs/research/copilot-type-checking.md]()

### Diagram: Internal Documentation Flow

```mermaid
graph TD
    subgraph "Chainlit Documentation"
        A["docs/README.md"] --> B["CONTRIBUTING.md"]
        A --> C["CHANGELOG.md"]
        A --> D["docs/research/ci-cache-optimization.md"]
        A --> E["docs/research/copilot-type-checking.md"]
        A --> F["docs/research/e2e-parallel-execution.md"]
        G["docs/context7.md"]
    end

    subgraph "AI Agents & Developers"
        H[AI Agents]
        I[Developers]
    end

    A -- "Entry Point" --> H
    A -- "Entry Point" --> I

    D -- "CI Optimization Insights" --> H
    D -- "CI Optimization Insights" --> I

    E -- "Type Checking Solutions" --> H
    E -- "Type Checking Solutions" --> I

    F -- "E2E Parallelization Plan" --> H
    F -- "E2E Parallelization Plan" --> I

    G -- "External Library IDs" --> H
    G -- "External Library IDs" --> I
```
Sources:
- [docs/README.md]()
- [docs/context7.md]()
- [docs/research/ci-cache-optimization.md]()
- [docs/research/copilot-type-checking.md]()
- [docs/research/e2e-parallel-execution.md]()

## Issue Templates and CODEOWNERS

The repository uses standard GitHub features for issue management and code ownership.

### Issue Templates

The `.github/ISSUE_TEMPLATE/` directory contains templates for creating new issues, ensuring consistency and completeness of information.

#### `feature_request.md`

This template is used for suggesting new features [`.github/ISSUE_TEMPLATE/feature_request.md:1-20`](). It prompts users to describe the problem, the desired solution, considered alternatives, and any additional context.

```markdown
---
name: Feature request
about: Suggest an idea for this project
title: ''
labels: needs-triage
assignees: ''
type: 'Feature'
---

**Is your feature request related to a problem? Please describe.**
A clear and concise description of what the problem is. Ex. I'm always frustrated when [...]

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.
```

Sources:
- [.github/ISSUE_TEMPLATE/feature_request.md]()

#### `bug_report.md`

This template is for reporting bugs [`.github/ISSUE_TEMPLATE/bug_report.md:1-42`](). It guides users to describe the bug, steps to reproduce, expected behavior, screenshots, and environment details (Desktop/Smartphone OS, browser, version).

```markdown
---
name: Bug report
about: Create a report to help us improve
title: ''
labels: needs-triage
assignees: ''
type: 'Bug'
---

**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:

1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Desktop (please complete the following information):**

- OS: [e.g. iOS]
- Browser [e.g. chrome, safari]
- Version [e.g. 22]

**Smartphone (please complete the following information):**

- Device: [e.g. iPhone6]
- OS: [e.g. iOS8.1]
- Browser [e.g. stock browser, safari]
- Version [e.g. 22]

**Additional context**
Add any other context about the problem here.
```

Sources:
- [.github/ISSUE_TEMPLATE/bug_report.md]()

### CODEOWNERS

The `.github/CODEOWNERS` file [`.github/CODEOWNERS:1-1`]() specifies individuals or teams responsible for code in the repository. In this case, `* @hayescode @asvishnyakov @sandangel` indicates that all files (`*`) are owned by these three GitHub users. This ensures that pull requests affecting any part of the codebase will require their review.

Sources:
- [.github/CODEOWNERS]()

### Diagram: Issue Management and Code Ownership

```mermaid
graph TD
    subgraph "GitHub Repository Features"
        A[".github/ISSUE_TEMPLATE/feature_request.md"] --> B{New Feature Request}
        C[".github/ISSUE_TEMPLATE/bug_report.md"] --> D{New Bug Report}
        E[".github/CODEOWNERS"] --> F{Pull Request Review}
    end

    subgraph "Users & Maintainers"
        G[Community User]
        H[Core Maintainers]
    end

    G -- "Submits" --> B
    G -- "Submits" --> D

    B -- "Standardized Info" --> H
    D -- "Standardized Info" --> H

    F -- "Requires Review From" --> H
    H -- "@hayescode" --> F
    H -- "@asvishnyakov" --> F
    H -- "@sandangel" --> F
```
Sources:
- [.github/ISSUE_TEMPLATE/feature_request.md]()
- [.github/ISSUE_TEMPLATE/bug_report.md]()
- [.github/CODEOWNERS]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/types.py](backend/chainlit/types.py)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)

</details>



This document provides a comprehensive reference for all configuration options in Chainlit, including the structure and semantics of the `config.toml` file, the `ChainlitConfig` object, configuration overrides, and relevant environment variables. It is intended for developers and operators who need to understand, customize, or troubleshoot the configuration system of Chainlit.

- For details on the configuration system's architecture and dynamic loading, see [Backend Architecture](#2.1) and [Configuration System](#3.2).
- For UI-specific customization, see [UI Configuration](#12.3).
- For environment variable details, see [Environment Variables](#12.4).
- For project-level settings, see [Project Settings](#12.1).
- For feature toggles, see [Feature Flags](#12.2).

---

## Purpose and Scope

This page covers:
- The structure and fields of `config.toml` [backend/chainlit/config.py:68-221]()
- The `ChainlitConfig` object and its subcomponents [backend/chainlit/config.py:436-444]()
- How configuration is loaded, reloaded, and overridden [backend/chainlit/config.py:611-660]()
- The mapping between configuration options and their effects in the system [backend/chainlit/server.py:797-860]()
- Supported environment variables and their precedence [backend/chainlit/__init__.py:7-8]()

It does **not** cover:
- The implementation of the configuration loader itself (see [Configuration System](#3.2))
- The runtime behavior of the backend or frontend (see [Frontend Architecture](#2.2))

---

## Configuration System Overview

Chainlit uses a layered configuration system, with the following main components:

- `config.toml`: The primary static configuration file, located in `.chainlit/config.toml` in the project root [backend/chainlit/config.py:65]().
- `ChainlitConfig`: The in-memory representation of the configuration, loaded at startup and hot-reloaded on file changes [backend/chainlit/config.py:436]().
- Environment variables: Used for secrets, runtime overrides, and integration credentials [backend/chainlit/__init__.py:7-8]().
- Dynamic overrides: Applied per chat profile or at runtime [backend/chainlit/config.py:489-505]().

### Diagram: Configuration Flow in Chainlit

```mermaid
flowchart TD
    subgraph "File System"
        A[".chainlit/config.toml"]
        B[".chainlit/translations/*.json"]
    end
    subgraph "Python Backend"
        C["chainlit.config.load_config()"]
        D["ChainlitConfig"]
        E["reload_config()"]
        F["config: ChainlitConfig"]
        G["CodeSettings"]
    end
    subgraph "Environment"
        H["Environment Variables"]
    end
    subgraph "Frontend"
        I["/project/settings API"]
        J["UI Customization"]
    end

    A --> C
    B --> C
    H --> C
    C --> D
    D --> F
    E --> D
    F --> G
    F --> I
    I --> J
```

**Sources:**  
- [backend/chainlit/config.py:55-660]()
- [backend/chainlit/server.py:797-860]()

---

## 1. `config.toml` Structure

The `config.toml` file is the main configuration file for a Chainlit project. It is located at `.chainlit/config.toml` in the project root. If it does not exist, it is generated with default values via `DEFAULT_CONFIG_STR` [backend/chainlit/config.py:69-221]().

### Main Sections

| Section         | Purpose                                                      |
|-----------------|-------------------------------------------------------------|
| `[project]`     | Project-level settings (env vars, session, cache, etc.)     |
| `[features]`    | Feature flags and sub-features (audio, MCP, uploads, etc.)  |
| `[UI]`          | UI customization (theme, layout, branding, etc.)            |
| `[meta]`        | Metadata (auto-generated, do not edit)                      |

**Sources:**  
- [backend/chainlit/config.py:68-221]()

---

## 2. `ChainlitConfig` Object and Subcomponents

The `ChainlitConfig` object is the in-memory representation of the configuration. It is composed of several sub-models, each corresponding to a section in `config.toml` [backend/chainlit/config.py:436-444]().

### Diagram: Mapping of `config.toml` Sections to Python Classes

```mermaid
classDiagram
    class ChainlitConfig {
        +str root
        +RunSettings run
        +FeaturesSettings features
        +UISettings ui
        +ProjectSettings project
        +CodeSettings code
    }
    class RunSettings
    class FeaturesSettings
    class UISettings
    class ProjectSettings
    class CodeSettings

    ChainlitConfig --> RunSettings : "run"
    ChainlitConfig --> FeaturesSettings : "features"
    ChainlitConfig --> UISettings : "ui"
    ChainlitConfig --> ProjectSettings : "project"
    ChainlitConfig --> CodeSettings : "code"
```

**Sources:**  
- [backend/chainlit/config.py:436-444]()

### Key Subcomponents

| Class Name           | Section in config.toml | Description                                      |
|----------------------|-----------------------|--------------------------------------------------|
| `ProjectSettings`    | `[project]`           | Project-level settings [backend/chainlit/config.py:407]() |
| `FeaturesSettings`   | `[features]`          | Feature flags and sub-features [backend/chainlit/config.py:254]() |
| `UISettings`         | `[UI]`                | UI customization [backend/chainlit/config.py:321]() |
| `CodeSettings`       | (not in TOML)         | Registered Python callbacks and hooks [backend/chainlit/config.py:229]() |

---

## 3. Configuration Loading and Reloading

- **Initial Load:** On startup, `load_config()` loads `config.toml` and translation files, merges with environment variables, and instantiates `ChainlitConfig` [backend/chainlit/config.py:634-660]().
- **Hot Reload:** When `config.toml` or relevant files change, `reload_config()` is called by the `lifespan` watcher in `server.py` to update the in-memory config without restarting the server [backend/chainlit/server.py:116-143]().
- **Overrides:** Dynamic overrides can be applied per chat profile using the `with_overrides()` method [backend/chainlit/config.py:489-505]().

---

## 4. Configuration Reference Tables

### 4.1 `[project]` Section

The `[project]` section in `config.toml` defines project-wide settings. For detailed information, see [Project Settings](#12.1).

| Key                  | Type      | Default      | Description                                                                 |
|----------------------|-----------|--------------|-----------------------------------------------------------------------------|
| `user_env`           | list      | `[]`         | List of env vars to request from user (e.g., API keys)                      |
| `session_timeout`    | int       | `3600`       | Session save duration (seconds) on disconnect                               |
| `user_session_timeout`| int      | `1296000`    | User session expiry (seconds)                                               |
| `cache`              | bool      | `false`      | Enable third-party caching (e.g., LangChain)                                |
| `persist_user_env`   | bool      | `false`      | Persist user env vars in DB                                                 |
| `mask_user_env`      | bool      | `false`      | Mask user env vars in UI                                                    |

**Sources:**  
- [backend/chainlit/config.py:68-91, 407-426]()

### 4.2 `[features]` Section

The `[features]` section controls various functionalities within Chainlit. For more details, refer to [Feature Flags](#12.2).

| Key                        | Type      | Default      | Description                                         |
|----------------------------|-----------|--------------|-----------------------------------------------------|
| `unsafe_allow_html`        | bool      | `false`      | Allow HTML in messages (security risk)              |
| `latex`                    | bool      | `false`      | Enable math rendering                               |
| `user_message_autoscroll`  | bool      | `true`       | Autoscroll new user messages                        |
| `edit_message`             | bool      | `true`       | Allow users to edit their own messages              |
| `allow_thread_sharing`     | bool      | `false`      | Enable thread sharing (requires callback)           |
| `user_message_markdown`    | bool      | `true`       | Enable markdown rendering for user messages [libs/react-client/src/types/config.ts:81]() |
| `favorites`                | bool      | `false`      | Enable favorite threads feature [libs/react-client/src/types/config.ts:83]() |

**Sources:**  
- [backend/chainlit/config.py:300-311]()
- [libs/react-client/src/types/config.ts:69-94]()

#### 4.2.1 `[features.spontaneous_file_upload]`

This sub-section configures spontaneous file uploads.

| Key            | Type                      | Default    | Description                                         |
|----------------|---------------------------|------------|-----------------------------------------------------|
| `enabled`      | bool                      | `true`     | Enable spontaneous file uploads                     |
| `accept`       | list or dict              | `["*/*"]`  | Accepted MIME types or file extensions              |
| `max_files`    | int                       | `20`       | Maximum number of files per upload                  |
| `max_size_mb`  | int                       | `500`      | Maximum file size in MB                             |

**Sources:**  
- [backend/chainlit/config.py:126-140, 262-267]()
- [libs/react-client/src/types/config.ts:70-74]()

#### 4.2.2 `[features.audio]`

This sub-section configures audio features.

| Key            | Type      | Default    | Description                                         |
|----------------|-----------|------------|-----------------------------------------------------|
| `enabled`      | bool      | `false`    | Enable audio features                               |
| `sample_rate`  | int       | `24000`    | Audio sample rate in Hz                             |

**Sources:**  
- [backend/chainlit/config.py:141-146, 269-272]()
- [libs/react-client/src/types/config.ts:23-26]()

#### 4.2.3 `[features.mcp]`

Controls Model Context Protocol (MCP) integration [backend/chainlit/config.py:147-163]().

| Key            | Type      | Default    | Description                                         |
|----------------|-----------|------------|-----------------------------------------------------|
| `enabled`      | bool      | `false`    | Enable MCP features                                 |
| `stdio.allowed_executables` | list | `["npx", "uvx"]` | Allowed executables for stdio servers |
| `servers`      | list      | `[]`       | List of named MCP servers [libs/react-client/src/types/config.ts:87-89]() |
| `user_servers.enabled` | bool | `false` | Allow users to provide MCP server connections [libs/react-client/src/types/config.ts:91-93]() |

**Sources:**  
- [backend/chainlit/config.py:274-297]()
- [libs/react-client/src/types/config.ts:86-93]()

### 4.3 `[ui]` Section

The `[ui]` section allows extensive customization of the Chainlit user interface. For a complete guide, see [UI Configuration](#12.3).

| Key                        | Type      | Default      | Description                                         |
|----------------------------|-----------|--------------|-----------------------------------------------------|
| `name`                     | string    | `"Chainlit"` | Application name displayed in the UI [libs/react-client/src/types/config.ts:40]() |
| `description`              | string    | `null`       | Application description [libs/react-client/src/types/config.ts:41]() |
| `default_theme`            | `"light"` or `"dark"` | `"dark"` | Default UI theme [libs/react-client/src/types/config.ts:42]() |
| `layout`                   | `"default"` or `"wide"` | `"default"` | UI layout style [libs/react-client/src/types/config.ts:43]() |
| `default_sidebar_state`    | `"open"`, `"closed"`, `"hidden"` | `"open"` | Initial state of the left sidebar [libs/react-client/src/types/config.ts:44]() |
| `chat_settings_location`   | `"message_composer"` or `"sidebar"` | `"message_composer"` | Location of chat settings [libs/react-client/src/types/config.ts:45]() |
| `default_chat_settings_open` | bool    | `false`      | Whether chat settings are open by default [libs/react-client/src/types/config.ts:46]() |
| `confirm_new_chat`         | bool      | `false`      | Prompt user to confirm new chat [libs/react-client/src/types/config.ts:47]() |
| `cot`                      | `"hidden"`, `"tool_call"`, `"full"` | `"hidden"` | Control display of Chain of Thought [libs/react-client/src/types/config.ts:48]() |
| `github`                   | string    | `null`       | Link to GitHub repository [libs/react-client/src/types/config.ts:49]() |
| `custom_css`               | string    | `null`       | Path to custom CSS file [libs/react-client/src/types/config.ts:50]() |
| `custom_js`                | string    | `null`       | Path to custom JS file [libs/react-client/src/types/config.ts:51]() |
| `custom_font`              | string    | `null`       | Custom font family [libs/react-client/src/types/config.ts:52]() |
| `alert_style`              | `"classic"` or `"modern"` | `"classic"` | Style of alerts [libs/react-client/src/types/config.ts:53]() |
| `login_page_image`         | string    | `null`       | URL for login page background image [libs/react-client/src/types/config.ts:54]() |
| `login_page_image_filter`  | string    | `null`       | CSS filter for login page image (light theme) [libs/react-client/src/types/config.ts:55]() |
| `login_page_image_dark_filter` | string | `null`      | CSS filter for login page image (dark theme) [libs/react-client/src/types/config.ts:56]() |
| `custom_meta_image_url`    | string    | `null`       | URL for custom meta image (social sharing) [libs/react-client/src/types/config.ts:57]() |
| `logo_file_url`            | string    | `null`       | URL for custom logo [libs/react-client/src/types/config.ts:58]() |
| `default_avatar_file_url`  | string    | `null`       | URL for default avatar [libs/react-client/src/types/config.ts:59]() |
| `avatar_size`              | number    | `null`       | Size of avatars in pixels [libs/react-client/src/types/config.ts:60]() |
| `header_links`             | list      | `[]`         | Custom links in the header [libs/react-client/src/types/config.ts:61-67]() |

**Sources:**  
- [backend/chainlit/config.py:92-125, 321-399]()
- [libs/react-client/src/types/config.ts:39-67]()
- [frontend/src/pages/Page.tsx:57-58]()
- [frontend/src/components/header/index.tsx:49-51]()
- [frontend/src/components/ButtonLink.tsx:13-19]()

---

## 5. Environment Variables

Chainlit supports a range of environment variables for runtime configuration. These are loaded using `load_dotenv` in `backend/chainlit/__init__.py:8`(). For a comprehensive list and usage, see [Environment Variables](#12.4).

| Variable Name                | Purpose                                              |
|------------------------------|-----------------------------------------------------|
| `CHAINLIT_APP_ROOT`          | Sets the project root directory [backend/chainlit/config.py:57]() |
| `CHAINLIT_ENV_FILE`          | Specifies which `.env` file to load [backend/chainlit/__init__.py:7]() |
| `CHAINLIT_ROOT_PATH`         | Sets the root path for submounting [backend/chainlit/server.py:98]() |
| `DISCORD_BOT_TOKEN`          | Discord bot token [backend/chainlit/server.py:153]() |
| `SLACK_BOT_TOKEN`            | Slack bot token [backend/chainlit/server.py:161]() |
| `DATABASE_URL`               | Database connection string (e.g., for SQLAlchemyDataLayer) |
| `CHAINLIT_AUTH_SECRET`       | Secret key for JWT authentication |
| `CHAINLIT_OAUTH_CLIENT_ID_<PROVIDER>` | OAuth client ID for a specific provider |
| `CHAINLIT_OAUTH_CLIENT_SECRET_<PROVIDER>` | OAuth client secret for a specific provider |
| `CHAINLIT_COOKIE_LIFETIME`   | Lifetime of authentication cookies in seconds |

**Sources:**  
- [backend/chainlit/config.py:57]()
- [backend/chainlit/server.py:98, 153, 161]()
- [backend/chainlit/__init__.py:7-8]()

---

## 6. Configuration Overrides

Dynamic configuration overrides are supported via `ChainlitConfigOverrides` [backend/chainlit/config.py:428](). These are primarily used in `ChatProfile` definitions to allow per-profile settings [libs/react-client/src/types/config.ts:14-21]().

### Diagram: Configuration Entity Space

```mermaid
flowchart LR
    subgraph "Code Entities"
        C["ChainlitConfig"]
        P["ProjectSettings"]
        F["FeaturesSettings"]
        U["UISettings"]
        O["ChainlitConfigOverrides"]
        CP["ChatProfile"]
    end
    subgraph "Natural Language"
        NC["Global Config"]
        NP["Project Settings"]
        NF["Feature Flags"]
        NU["UI Branding"]
        NO["Profile Overrides"]
        NCP["Chat Profile Definition"]
    end
    C --- NC
    P --- NP
    F --- NF
    U --- NU
    O --- NO
    CP --- NCP
    CP -- overrides --> O
```

**Sources:**  
- [backend/chainlit/config.py:229-444, 489-505]()
- [libs/react-client/src/types/config.ts:14-21]()

---

## 7. Internationalization and Translations

Chainlit supports internationalization (i18n) through locale JSON files. The `translation` field in `IChainlitConfig` [libs/react-client/src/types/config.ts:105]() holds the loaded translations. For detailed information on how to add new languages and manage translations, see [Internationalization and Translations](#12.5).

**Sources:**
- [libs/react-client/src/types/config.ts:105]()

---

## Summary

The Chainlit configuration system is designed for flexibility, security, and dynamic customization. Understanding the mapping between `config.toml`, the `ChainlitConfig` object, and the runtime environment is essential for advanced usage.

For further details on specific configuration areas, see:
- [Project Settings](#12.1)
- [Feature Flags](#12.2)
- [UI Configuration](#12.3)
- [Environment Variables](#12.4)
- [Internationalization and Translations](#12.5)

**Sources (all sections):**  
- [backend/chainlit/config.py:55-660]()
- [backend/chainlit/server.py:91-196, 797-860]()
- [backend/chainlit/__init__.py:7-8]()
- [libs/react-client/src/types/config.ts:37-106]()
- [backend/chainlit/types.py:1-288]()
- [frontend/src/pages/Page.tsx:1-77]()
- [frontend/src/components/header/index.tsx:1-132]()
- [frontend/src/components/ButtonLink.tsx:1-62]()

---

# Page: Project Settings

# Project Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)
- [cypress/e2e/custom_build/.chainlit/config.toml](cypress/e2e/custom_build/.chainlit/config.toml)
- [cypress/e2e/custom_build/.gitignore](cypress/e2e/custom_build/.gitignore)
- [cypress/e2e/user_env/.chainlit/config.toml](cypress/e2e/user_env/.chainlit/config.toml)
- [cypress/e2e/user_env/.gitignore](cypress/e2e/user_env/.gitignore)

</details>



This document provides a comprehensive reference for the `[project]` section of the Chainlit configuration system. It covers the available project-level settings, their purposes, and how they affect the behavior of a Chainlit application. This includes environment variable prompts, session management, caching, user environment persistence, and language configuration.

---

## Purpose and Scope

The `[project]` section in `config.toml` defines the core identity and operational parameters of a Chainlit application. These settings are loaded into the `ProjectSettings` Pydantic model and govern the backend's lifecycle, session persistence, and security posture regarding user-provided environment variables.

This page documents:
- The `[project]` section schema in `config.toml`.
- The `ProjectSettings` class and its role in the `ChainlitConfig` hierarchy.
- Implementation details of session timeouts and user environment handling.
- The data flow from `config.toml` to the `/project/settings` API endpoint.

**Sources:**
[backend/chainlit/config.py:68-91]()
[backend/chainlit/config.py:407-426]()

---

## Overview: Project Settings in Chainlit

Project settings are initialized during the application startup. The `load_config()` function reads the `config.toml` file, parses the `[project]` section, and populates the global `config` object.

### Diagram: Project Configuration Lifecycle

This diagram shows how configuration moves from the static `config.toml` file into the active `ChainlitContext` used by the server.

```mermaid
flowchart TD
    subgraph "Storage"
        TOML["config.toml [project]"]
    end

    subgraph "Initialization"
        LC["load_config()"]
        PC["ProjectSettings Class"]
        CONF["Global config object"]
    end

    subgraph "Runtime"
        SRV["FastAPI /project/settings"]
        SESS["WebsocketSession"]
    end

    TOML --> LC
    LC --> PC
    PC --> CONF
    CONF --> SRV
    CONF --> SESS
```
**Sources:**
[backend/chainlit/config.py:576-609]()
[backend/chainlit/server.py:91-149]()

---

## `[project]` Section: Configuration Options

The following table details the keys available under the `[project]` header in `config.toml`.

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `user_env` | `List[str]` | `[]` | Environment variables the UI will prompt the user to provide (e.g., `["OPENAI_API_KEY"]`). |
| `session_timeout` | `int` | `3600` | Duration (seconds) a session is saved in `user_sessions` after a websocket disconnect. |
| `user_session_timeout` | `int` | `1296000` | Expiry (seconds) for the user's authentication session (default 15 days). |
| `cache` | `bool` | `false` | Enables third-party caching mechanisms (e.g., LangChain's `SQLAlchemyCache`). |
| `persist_user_env` | `bool` | `false` | Whether to store user-provided keys in the database via the `BaseDataLayer`. |
| `mask_user_env` | `bool` | `false` | If true, user environment variables are rendered as password inputs (`***`) in the UI. |
| `allow_origins` | `List[str]` | `["*"]` | Allowed CORS origins for the FastAPI server. |
| `transports` | `List[str]` | `["websocket", "polling"]` | Allowed Socket.IO transports. |

**Example Implementation:**
```toml
[project]
user_env = ["ANTHROPIC_API_KEY"]
session_timeout = 600
cache = true
persist_user_env = false
mask_user_env = true
```

**Sources:**
[backend/chainlit/config.py:69-91]()
[backend/chainlit/config.py:407-426]()
[cypress/e2e/custom_build/.chainlit/config.toml:1-15]()
[cypress/e2e/user_env/.chainlit/config.toml:1-16]()

---

## Technical Implementation

### The `ProjectSettings` Class
The configuration is strictly typed using Pydantic. The `ProjectSettings` class ensures that values provided in `config.toml` match the expected types before the server starts.

```python
class ProjectSettings(BaseModel):
    user_env: List[str] = []
    session_timeout: int = 3600
    user_session_timeout: int = 1296000
    cache: bool = False
    persist_user_env: bool = False
    mask_user_env: bool = False
    allow_origins: List[str] = ["*"]
    transports: Optional[List[str]] = None
    lc_cache_path: Optional[str] = None
```

**Sources:**
[backend/chainlit/config.py:407-426]()

### Session Management Flow
The `session_timeout` setting directly impacts the `WebsocketSession` lifecycle managed in `backend/chainlit/session.py`. When a user disconnects, the session is not immediately destroyed; it remains in the `user_sessions` dictionary until the `session_timeout` is reached.

**Sources:**
[backend/chainlit/config.py:74-76]()

### User Environment Persistence
When `persist_user_env` is enabled, the backend attempts to save keys provided by the user through the `BaseDataLayer.set_user_env` method. If disabled, these keys exist only in the volatile `WebsocketSession.user_env` dictionary.

**Sources:**
[backend/chainlit/config.py:82-84]()
[backend/chainlit/config.py:413]()

---

## API Integration: `/project/settings`

The frontend retrieves the project configuration via the `/project/settings` endpoint. This endpoint dynamically builds a response based on the current `ChainlitConfig` and any active `ChatProfile` overrides.

### Diagram: Setting Retrieval and Overrides

This diagram associates the API route with the internal configuration merging logic and associated entities.

```mermaid
flowchart LR
    REQ["GET /project/settings"] --> ROUTE["server.py: project_settings()"]
    ROUTE --> CONF["ChainlitConfig.project"]
    ROUTE --> OVER["ChainlitConfig.with_overrides()"]
    ROUTE --> DATA["get_data_layer()"]
    OVER --> RES["JSON Response"]

    subgraph "Code Entity Space"
        ROUTE
        CONF
        OVER
        DATA
    end
```

**Key Response Fields in `/project/settings`:**
- `userEnv`: Mapped from `config.project.user_env`. [backend/chainlit/server.py:843]()
- `maskUserEnv`: Mapped from `config.project.mask_user_env`. [backend/chainlit/server.py:844]()
- `dataPersistence`: Boolean indicating if `get_data_layer()` returns a valid instance. [backend/chainlit/server.py:845]()
- `markdown`: The localized content of `chainlit.md` fetched via `get_markdown_str`. [backend/chainlit/server.py:850]()

**Sources:**
[backend/chainlit/server.py:797-860]()
[backend/chainlit/config.py:489-505]()
[backend/tests/test_server.py:98-118]()

---

## Language and Translation Configuration

While the `[project]` section handles core logic, language settings are defined in the `[UI]` section but interact closely with project assets like `chainlit.md`.

- **Default Language:** If `UI.language` is not set, the system defaults to `en-US`. [backend/chainlit/config.py:190-192]()
- **Translation Loading:** The server uses `ChainlitConfig.load_translation(language)` to fetch localized strings from the `.chainlit/translations` directory. [backend/tests/test_server.py:35-43]()
- **Markdown Localization:** The `/project/settings` endpoint calls `get_markdown_str(language)` to serve the correct version of the project's greeting text. [backend/chainlit/server.py:850-853]()

### Diagram: Translation and Localization Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        LANG["User Browser Language (e.g. 'fr-FR')"]
        MD_CONTENT["Localized Welcome Text"]
    end

    subgraph "Code Entity Space"
        API["server.py: project_translations()"]
        LOADER["ChainlitConfig.load_translation()"]
        MARKDOWN["markdown.py: get_markdown_str()"]
        DIR["backend/translations/"]
    end

    LANG --> API
    API --> LOADER
    LOADER --> DIR
    API --> MARKDOWN
    MARKDOWN --> MD_CONTENT
```

**Sources:**
[backend/chainlit/server.py:850-853]()
[backend/chainlit/markdown.py:10-30]()
[backend/tests/test_server.py:35-55]()

---

## Security and Persistence Summary

| Feature | Logic Location | Impact |
| :--- | :--- | :--- |
| **CORS** | `backend/chainlit/server.py` | Uses `config.project.allow_origins` in `CORSMiddleware`. [backend/chainlit/server.py:240-255]() |
| **User Keys** | `backend/chainlit/config.py` | `user_env` determines what fields the UI shows. [backend/chainlit/config.py:69-71]() |
| **DB Storage** | `backend/chainlit/data/__init__.py` | `persist_user_env` toggles calls to `data_layer.set_user_env`. [backend/chainlit/config.py:82-84]() |
| **App Startup** | `backend/chainlit/server.py` | `lifespan` context manager handles `on_app_startup` and `on_app_shutdown`. [backend/chainlit/server.py:91-149]() |

**Sources:**
[backend/chainlit/server.py:91-149]()
[backend/chainlit/config.py:423-426]()
[backend/chainlit/server.py:240-255]()
[backend/chainlit/callbacks.py:21-62]()

---
**End of Page 12.1**

---

# Page: Feature Flags

# Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/chainlit/types.py](backend/chainlit/types.py)
- [backend/chainlit/version.py](backend/chainlit/version.py)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)

</details>



This document describes the feature flags system in Chainlit, which allows fine-grained control over application capabilities through the `[features]` section in `config.toml`. Feature flags enable or disable specific functionality, configure integrations, and control UI behavior.

For UI-specific configuration options, see [UI Configuration](#12.3). For general project settings, see [Project Settings](#12.1).

---

## Overview

Feature flags in Chainlit control:
- **Media handling**: File uploads, audio streaming
- **External integrations**: Model Context Protocol (MCP)
- **UI behavior**: Message editing, autoscroll, HTML rendering, favorites
- **Thread management**: Sharing, tagging

All feature flags are defined in the `[features]` section of `config.toml` and loaded into the `FeaturesSettings` class during application startup.

**Sources**: [backend/chainlit/config.py:262-310](), [backend/chainlit/config.py:93-162]()

---

## Configuration Architecture

The following diagram shows how feature flag configuration flows from `config.toml` through the application:

```mermaid
graph TB
    ConfigTOML["config.toml<br/>[features] section"]
    LoadConfig["load_config()<br/>backend/chainlit/config.py:123"]
    FeaturesSettings["FeaturesSettings<br/>Pydantic Model"]
    ChainlitConfig["ChainlitConfig<br/>Global config object"]
    
    ServerEndpoint["/project/settings<br/>HTTP GET endpoint<br/>backend/chainlit/server.py:97"]
    SocketHandler["WebSocket sio.on('connect')<br/>backend/chainlit/server.py:461"]
    Components["React Components<br/>frontend/src/pages/Page.tsx"]
    
    ConfigTOML --> LoadConfig
    LoadConfig --> FeaturesSettings
    FeaturesSettings --> ChainlitConfig
    
    ChainlitConfig --> ServerEndpoint
    ChainlitConfig --> SocketHandler
    ServerEndpoint --> Components
    
    ProfileOverrides["ChatProfile.config_overrides<br/>Dynamic overrides"]
    ProfileOverrides -.->|"ChainlitConfig.with_overrides()"| ChainlitConfig
```

**Sources**: [backend/chainlit/config.py:123-130](), [backend/chainlit/server.py:97-106](), [frontend/src/pages/Page.tsx:21-32]()

---

## Feature Flag Definitions

### Core Feature Flags Model

The `FeaturesSettings` class is the primary container for all toggles and sub-feature configurations.

```mermaid
classDiagram
    class FeaturesSettings {
        +SpontaneousFileUploadFeature spontaneous_file_upload
        +AudioFeature audio
        +McpFeature mcp
        +bool latex
        +bool user_message_autoscroll
        +bool assistant_message_autoscroll
        +bool unsafe_allow_html
        +bool auto_tag_thread
        +bool edit_message
        +bool allow_thread_sharing
        +bool favorites
    }
    
    class SpontaneousFileUploadFeature {
        +bool enabled
        +Union[List[str], Dict[str, List[str]]] accept
        +int max_files
        +int max_size_mb
    }
    
    class AudioFeature {
        +int sample_rate
        +bool enabled
    }
    
    class McpFeature {
        +bool enabled
        +List<McpServer> servers
        +McpUserServers user_servers
    }
    
    class McpServer {
        +str name
        +Literal["stdio", "sse", "streamable-http"] type
        +Optional[str] command
        +Optional[Dict[str, str]] env
    }

    class McpUserServers {
        +bool enabled
        +List[str] allowed_urls
    }
    
    FeaturesSettings --> SpontaneousFileUploadFeature
    FeaturesSettings --> AudioFeature
    FeaturesSettings --> McpFeature
    McpFeature --> McpServer
    McpFeature --> McpUserServers
```

**Sources**: [backend/chainlit/config.py:262-310](), [libs/react-client/src/types/config.ts:69-96]()

---

## Boolean Feature Flags

### Simple Toggles

| Flag | Default | Description |
|------|---------|-------------|
| `unsafe_allow_html` | `false` | Render HTML in messages (security risk) |
| `latex` | `false` | Process mathematical expressions with LaTeX |
| `user_message_autoscroll` | `true` | Auto-scroll new user messages to top |
| `assistant_message_autoscroll` | `true` | Auto-scroll new assistant messages |
| `auto_tag_thread` | `true` | Automatically tag threads with chat profile |
| `edit_message` | `true` | Allow users to edit their messages |
| `allow_thread_sharing` | `false` | Enable thread sharing (requires `on_shared_thread_view` callback) |
| `favorites` | `false` | Enable the ability to favorite messages |

**Configuration Example**:
```toml
[features]
unsafe_allow_html = false
latex = false
user_message_autoscroll = true
assistant_message_autoscroll = true
auto_tag_thread = true
edit_message = true
allow_thread_sharing = false
favorites = false
```

**Sources**: [backend/chainlit/config.py:93-120](), [libs/react-client/src/types/config.ts:77-83]()

---

## File Upload Configuration

The `spontaneous_file_upload` feature controls whether users can upload files with messages without an explicit `AskFileMessage` prompt.

### Structure

```mermaid
graph TB
    SpontaneousUpload["[features.spontaneous_file_upload]<br/>backend/chainlit/config.py:126"]
    
    Enabled["enabled = true/false"]
    Accept["accept<br/>MIME types or extensions"]
    MaxFiles["max_files = 20"]
    MaxSize["max_size_mb = 500"]
    
    SpontaneousUpload --> Enabled
    SpontaneousUpload --> Accept
    SpontaneousUpload --> MaxFiles
    SpontaneousUpload --> MaxSize
    
    AcceptList["List format:<br/>['image/*', 'text/*']"]
    AcceptDict["Dict format:<br/>{'application/octet-stream': ['.xyz', '.pdb']}"]
    
    Accept --> AcceptList
    Accept --> AcceptDict
```

**Sources**: [backend/chainlit/config.py:126-140](), [libs/react-client/src/types/config.ts:70-75]()

---

## Audio Features

The `audio` feature flag enables bidirectional audio streaming capabilities. This allows the frontend to capture audio and the backend to process it via specific callbacks.

### Structure

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | `bool` | `false` | Enable audio streaming |
| `sample_rate` | `int` | `24000` | Audio sample rate in Hz |

**Sources**: [backend/chainlit/config.py:141-145](), [libs/react-client/src/types/config.ts:23-26]()

### Audio Callbacks

When `audio.enabled = true`, the application can respond to audio events using the following decorators in `backend/chainlit/callbacks.py`:

- `@cl.on_audio_start`: Triggered when the audio stream begins.
- `@cl.on_audio_chunk`: Receives `InputAudioChunk` objects containing raw bytes.
- `@cl.on_audio_end`: Triggered when the stream is closed.

**Sources**: [backend/chainlit/callbacks.py:74-76](), [backend/chainlit/types.py:185-190]()

---

## Model Context Protocol (MCP)

The `mcp` feature enables Model Context Protocol support, allowing Chainlit to connect to external tool servers via different transports.

### MCP Feature Structure

The MCP configuration has been significantly updated for security reasons in v2.12.0. Legacy configuration keys (`[features.mcp.sse]`, `[features.mcp.stdio]`, `[features.mcp.streamable-http]`, `allowed_executables`) are now deprecated and will abort startup if present when MCP is enabled.

The new configuration uses a unified `[[features.mcp.servers]]` array for developer-configured servers and an optional `[features.mcp.user_servers]` section for user-provided connections.

```mermaid
graph TD
    McpRoot["[features.mcp]<br/>backend/chainlit/config.py:147"]
    
    Enabled["enabled = false"]
    ServersArray["[[features.mcp.servers]]<br/>List of pre-defined servers"]
    UserServers["[features.mcp.user_servers]<br/>Configuration for user-provided servers"]
    
    McpRoot --> Enabled
    McpRoot --> ServersArray
    McpRoot --> UserServers

    ServersArray --> McpServerConfig["McpServerConfig<br/>(name, type, command, env)"]
    UserServers --> UserServersConfig["McpUserServersConfig<br/>(enabled, allowed_urls)"]

    McpServerConfig --> StdioServer["type = 'stdio'<br/>command = ['python', 'my_script.py']<br/>env = { 'VAR': 'value' }"]
    McpServerConfig --> SseServer["type = 'sse'"]
    McpServerConfig --> StreamableHttpServer["type = 'streamable-http'"]
```

**Sources**: [backend/chainlit/config.py:147-162](), [libs/react-client/src/types/config.ts:84-95](), [CHANGELOG.md:91-101]()

### Server-Side Defined MCP Servers

Developer-configured MCP servers are now defined in the `[[features.mcp.servers]]` array. Each entry must specify a `name` and `type`. For `stdio` servers, a `command` and optional `env` mapping are required. Client-supplied `fullCommand` for stdio servers is no longer supported.

**Configuration Example**:
```toml
[features.mcp]
enabled = true

[[features.mcp.servers]]
name = "my-stdio-server"
type = "stdio"
command = ["python", "my_mcp_app.py"]
env = { "MY_ENV_VAR" = "some_value" }

[[features.mcp.servers]]
name = "my-sse-server"
type = "sse"
```

**Sources**: [CHANGELOG.md:97-101](), [CHANGELOG.md:134-136]()

### User-Provided MCP Servers

User-provided SSE/HTTP connections are now explicitly controlled by the `[features.mcp.user_servers]` section. They require `enabled = true` and a non-empty `allowed_urls` list.

**Configuration Example**:
```toml
[features.mcp.user_servers]
enabled = true
allowed_urls = ["https://example.com/mcp", "http://localhost:8000/mcp"]
```

**Sources**: [CHANGELOG.md:104-106]()

### Security Hardening

The v2.12.0 release introduced significant security enhancements for MCP:
- **Command Injection Fix**: Stdio MCP servers are now defined server-side, and the client only provides a name, preventing arbitrary command execution.
- **SSRF Fix**: User-provided URLs are strictly validated and filtered.
- **Header Filtering**: Sensitive headers (`Cookie`, `Host`, `X-Forwarded-*`, etc.) are filtered from user-provided MCP connections.
- **URL Validation**: MCP URLs are rejected if they contain directory traversal segments (`.`, `..`), encoded separators, double-encoded sequences, backslashes, or non-ASCII characters.
- **Allowlist Disclosure**: The `user_servers` allowlist and server details are no longer disclosed via `/project/settings`.

**Sources**: [CHANGELOG.md:10-16](), [CHANGELOG.md:36-47]()

---

## Chat Profile Overrides

Feature flags can be customized for different chat profiles using `config_overrides`. This allows a single Chainlit application to serve multiple modes (e.g., a "Voice Mode" with audio enabled and a "Tool Mode" with MCP enabled).

### Merging Logic

When a user selects a chat profile, the server merges the base configuration with the profile's overrides before sending the settings to the UI.

```mermaid
graph TD
    BaseConfig["config.toml<br/>Base FeaturesSettings"]
    
    ChatProfile["ChatProfile<br/>backend/chainlit/types.py:313"]
    Overrides["config_overrides"]
    
    GetSettings["GET /project/settings"]
    
    WithOverrides["ChainlitConfig.with_overrides()"]
    
    MergedConfig["Merged Config"]
    
    BaseConfig --> WithOverrides
    ChatProfile --> Overrides
    Overrides --> WithOverrides
    WithOverrides --> MergedConfig
    GetSettings --> WithOverrides
```

**Sources**: [backend/chainlit/server.py:97-106](), [libs/react-client/src/types/config.ts:14-21]()

---

## Summary of Feature Flags

| Category | Flag | Default | Code Entity |
|----------|------|---------|-------------|
| **HTML** | `unsafe_allow_html` | `false` | `FeaturesSettings.unsafe_allow_html` |
| **Math** | `latex` | `false` | `FeaturesSettings.latex` |
| **UX** | `user_message_autoscroll` | `true` | `FeaturesSettings.user_message_autoscroll` |
| **UX** | `assistant_message_autoscroll` | `true` | `FeaturesSettings.assistant_message_autoscroll` |
| **UX** | `edit_message` | `true` | `FeaturesSettings.edit_message` |
| **Threads** | `auto_tag_thread` | `true` | `FeaturesSettings.auto_tag_thread` |
| **Threads** | `allow_thread_sharing` | `false` | `FeaturesSettings.allow_thread_sharing` |
| **Threads** | `favorites` | `false` | `FeaturesSettings.favorites` |
| **Uploads** | `spontaneous_file_upload.enabled` | `true` | `SpontaneousFileUploadFeature.enabled` |
| **Audio** | `audio.enabled` | `false` | `AudioFeature.enabled` |
| **MCP** | `mcp.enabled` | `false` | `McpFeature.enabled` |
| **MCP** | `mcp.servers` | `[]` | `McpFeature.servers` |
| **MCP** | `mcp.user_servers.enabled` | `false` | `McpUserServers.enabled` |
| **MCP** | `mcp.user_servers.allowed_urls` | `[]` | `McpUserServers.allowed_urls` |

**Sources**: [backend/chainlit/config.py:93-162](), [libs/react-client/src/types/config.ts:69-96]()

---

# Page: UI Configuration

# UI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/types.py](backend/chainlit/types.py)
- [cypress/e2e/blinking_cursor/spec.cy.ts](cypress/e2e/blinking_cursor/spec.cy.ts)
- [frontend/src/components/BlinkingCursor.tsx](frontend/src/components/BlinkingCursor.tsx)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/WaterMark.tsx](frontend/src/components/WaterMark.tsx)
- [frontend/src/components/chat/Messages/Message/Buttons/FeedbackButtons.tsx](frontend/src/components/chat/Messages/Message/Buttons/FeedbackButtons.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/components/icons/Stop.tsx](frontend/src/components/icons/Stop.tsx)
- [frontend/src/components/ui/alert-dialog.tsx](frontend/src/components/ui/alert-dialog.tsx)
- [frontend/src/components/ui/dialog.tsx](frontend/src/components/ui/dialog.tsx)
- [frontend/src/components/ui/dropdown-menu.tsx](frontend/src/components/ui/dropdown-menu.tsx)
- [frontend/src/components/ui/popover.tsx](frontend/src/components/ui/popover.tsx)
- [frontend/src/components/ui/select.tsx](frontend/src/components/ui/select.tsx)
- [frontend/src/components/ui/sheet.tsx](frontend/src/components/ui/sheet.tsx)
- [frontend/src/index.css](frontend/src/index.css)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/copilot/src/index.css](libs/copilot/src/index.css)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)

</details>



This document provides a comprehensive reference for configuring the Chainlit user interface (UI) via the `[UI]` section of the `config.toml` file. It covers all available UI customization options, their effects, and how they are loaded and applied at runtime. This includes theme selection, layout, branding, custom CSS/JS, and accessibility features like auto-scroll and markdown rendering.

---

## Purpose and Scope

This page documents:
- All `[UI]` section options in `config.toml`.
- The `UISettings` model and its interaction with `IChainlitConfig`.
- Configuration for message behavior: `user_message_autoscroll`, `assistant_message_autoscroll`, and `user_message_markdown`.
- Mechanisms for custom branding, including `avatar_size` and custom CSS/JS injection.
- How the frontend React application consumes these settings.

It does **not** cover:
- Backend logic for message processing (see [Step and Message System](#4)).
- Authentication flow details (see [Authentication](#8)).

---

## Overview: UI Configuration Flow

The UI configuration is defined in the backend but primarily consumed by the frontend. The backend parses `config.toml`, populates an `IChainlitConfig` object, and serves it to the React client via a specialized endpoint.

### Diagram: Natural Language to Code Entity Space (UI Config)

This diagram maps configuration concepts to the specific classes and files that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Assistant Name"]
        B["Theme & Style"]
        C["Message Behavior"]
        D["Custom Assets"]
        E["Header Links"]
        F["Login Page Customization"]
    end

    subgraph "Code Entity Space"
        A --> IChainlitConfig_ui_name["IChainlitConfig.ui.name"]
        B --> IChainlitConfig_ui_default_theme["IChainlitConfig.ui.default_theme"]
        B --> IChainlitConfig_ui_cot["IChainlitConfig.ui.cot"]
        C --> IChainlitConfig_features_user_message_markdown["IChainlitConfig.features.user_message_markdown"]
        C --> IChainlitConfig_features_assistant_message_autoscroll["IChainlitConfig.features.assistant_message_autoscroll"]
        D --> IChainlitConfig_ui_custom_css["IChainlitConfig.ui.custom_css"]
        D --> IChainlitConfig_ui_custom_js["IChainlitConfig.ui.custom_js"]
        E --> IChainlitConfig_ui_header_links["IChainlitConfig.ui.header_links"]
        F --> IChainlitConfig_ui_login_page_image["IChainlitConfig.ui.login_page_image"]
    end

    IChainlitConfig_ui_name & IChainlitConfig_ui_default_theme & IChainlitConfig_ui_cot & IChainlitConfig_features_user_message_markdown & IChainlitConfig_features_assistant_message_autoscroll & IChainlitConfig_ui_custom_css & IChainlitConfig_ui_custom_js & IChainlitConfig_ui_header_links & IChainlitConfig_ui_login_page_image --- IChainlitConfig_Interface["IChainlitConfig interface (libs/react-client/src/types/config.ts)"]
```

**Sources:**
[libs/react-client/src/types/config.ts:37-68](), [libs/react-client/src/types/config.ts:69-94]()

---

## [UI] Section: Detailed Options

The `[UI]` section in `config.toml` defines visual and structural preferences. These are represented in the frontend by the `IChainlitConfig['ui']` interface.

### Table: Core UI Options

| Option | Type / Values | Description |
| :--- | :--- | :--- |
| `name` | `string` | Name of the assistant (default: "Assistant"). [libs/react-client/src/types/config.ts:40]() |
| `description` | `string` | A description displayed in the UI. [libs/react-client/src/types/config.ts:41]() |
| `default_theme` | `"light"`, `"dark"` | Sets the initial theme for users. [libs/react-client/src/types/config.ts:42]() |
| `layout` | `"default"`, `"wide"` | Toggle between standard and wide layouts. [libs/react-client/src/types/config.ts:43]() |
| `default_sidebar_state` | `"open"`, `"closed"`, `"hidden"` | Controls the initial state of the left sidebar. [libs/react-client/src/types/config.ts:44]() |
| `chat_settings_location` | `"message_composer"`, `"sidebar"` | Where to display the chat settings UI. [libs/react-client/src/types/config.ts:45]() |
| `default_chat_settings_open` | `boolean` | Whether the chat settings panel should be open by default. [libs/react-client/src/types/config.ts:46]() |
| `confirm_new_chat` | `boolean` | If `true`, prompts user to confirm starting a new chat. [libs/react-client/src/types/config.ts:47]() |
| `cot` | `"hidden"`, `"tool_call"`, `"full"` | Chain of Thought display mode. [libs/react-client/src/types/config.ts:48]() |
| `github` | `string` | URL to a GitHub repository, displayed as a link. [libs/react-client/src/types/config.ts:49]() |
| `custom_css` | `string` | Path or URL to a CSS file to be injected. [libs/react-client/src/types/config.ts:50]() |
| `custom_js` | `string` | Path or URL to a JS file to be injected. [libs/react-client/src/types/config.ts:51]() |
| `custom_font` | `string` | URL to a custom font to be used. [libs/react-client/src/types/config.ts:52]() |
| `alert_style` | `"classic"`, `"modern"` | Style for alerts displayed in the UI. [libs/react-client/src/types/config.ts:53]() |
| `login_page_image` | `string` | URL for a custom image on the login page. [libs/react-client/src/types/config.ts:54]() |
| `login_page_image_filter` | `string` | CSS filter for the login page image in light mode. [libs/react-client/src/types/config.ts:55]() |
| `login_page_image_dark_filter` | `string` | CSS filter for the login page image in dark mode. [libs/react-client/src/types/config.ts:56]() |
| `custom_meta_image_url` | `string` | URL for the meta image used in social media previews. [libs/react-client/src/types/config.ts:57]() |
| `logo_file_url` | `string` | URL for a custom logo file. [libs/react-client/src/types/config.ts:58]() |
| `default_avatar_file_url` | `string` | URL for the default avatar image. [libs/react-client/src/types/config.ts:59]() |
| `avatar_size` | `number` | Size of avatars in pixels (default: 32). [libs/react-client/src/types/config.ts:60]() |
| `header_links` | `array` | List of objects defining custom links in the header. [libs/react-client/src/types/config.ts:61-67]() |

**Sources:**
[libs/react-client/src/types/config.ts:39-68]()

---

## Message and Content Configuration

While some settings reside in `[UI]`, behavior-related flags live in the `features` block of the configuration.

### Auto-Scroll and Markdown
- **`user_message_autoscroll`**: If `true`, the UI scrolls when a new user message is sent. [libs/react-client/src/types/config.ts:78]()
- **`assistant_message_autoscroll`**: If `true`, the UI automatically scrolls as the assistant streams tokens. [libs/react-client/src/types/config.ts:79]()
- **`user_message_markdown`**: Controls whether markdown is rendered in user messages. [libs/react-client/src/types/config.ts:81]()

### Default Collapse Content and CoT
Chainlit allows collapsing intermediate steps or tool calls.
- **`cot` (Chain of Thought)**: 
    - `hidden`: No intermediate steps are shown.
    - `tool_call`: Only steps identified as tool calls are shown.
    - `full`: All steps are shown. [libs/react-client/src/types/config.ts:48]()
- **Blinking Cursor**: During streaming or processing, the UI displays a `loading-cursor` to indicate activity. This cursor is implemented as a `span` element with the `loading-cursor` class. Its appearance and animation are defined in `frontend/src/index.css`. [frontend/src/components/BlinkingCursor.tsx:9-13](), [frontend/src/index.css:188-205]()

**Sources:**
[libs/react-client/src/types/config.ts:48](), [libs/react-client/src/types/config.ts:78-81](), [frontend/src/components/BlinkingCursor.tsx:9-13](), [frontend/src/index.css:188-205]()

---

## Custom CSS and JS Injection

Chainlit provides a mechanism to inject custom styles and scripts.

### Data Flow for Custom Assets
1. The frontend `useConfig` hook retrieves the `custom_css` and `custom_js` paths from the configuration. [frontend/src/pages/Page.tsx:21]()
2. The `Page.tsx` component and `Header` component utilize these settings to determine the layout and visibility of elements like the sidebar. [frontend/src/pages/Page.tsx:49](), [frontend/src/components/header/index.tsx:49]()
3. CSS variables defined in `frontend/src/index.css` (like `--primary`, `--background`) can be overridden via `custom_css` to brand the application. [frontend/src/index.css:18-55]()

### Diagram: UI Configuration Application
```mermaid
graph TD
    A[config.toml] --> B{Backend Configuration Loader};
    B --> C[IChainlitConfig Object];
    C -- "Served via API" --> D[Frontend React App];
    D -- "useConfig() hook" --> E[Page.tsx];
    D -- "useConfig() hook" --> F[Header.tsx];
    E -- "config.ui.default_sidebar_state" --> G[LeftSidebar Component];
    E -- "config.ui.chat_settings_location" --> H[ChatSettingsSidebar Component];
    F -- "config.ui.header_links" --> I[ButtonLink Components];
    C -- "config.ui.custom_css" --> J[Dynamically loaded CSS];
    C -- "config.ui.custom_js" --> K[Dynamically loaded JS];
    J & K --> D;
```

**Sources:**
[frontend/src/pages/Page.tsx:20-75](), [frontend/src/components/header/index.tsx:35-130](), [frontend/src/index.css:17-89]()

---

## Header Links and Branding

The `header_links` configuration allows adding external navigation directly into the top bar.

### Implementation
- **Configuration**: Defined as an array of objects in the `ui` section. Each object specifies the link's properties. [libs/react-client/src/types/config.ts:61-67]()
- **Frontend Component**: The `ButtonLink` component renders these links. It handles icons, tooltips, and link targets. The `iconUrl` can be a relative path starting with `/public`, in which case the `apiClient` builds the full endpoint. [frontend/src/components/ButtonLink.tsx:21-62]()

### Table: Header Link Attributes
| Attribute | Description |
| :--- | :--- |
| `name` | Internal identifier and tooltip content. [libs/react-client/src/types/config.ts:62]() |
| `display_name` | Visible text next to the icon. [libs/react-client/src/types/config.ts:63]() |
| `icon_url` | URL to the icon image. If it starts with `/public`, the API client builds the full endpoint. [frontend/src/components/ButtonLink.tsx:46-50]() |
| `url` | The destination URL. [libs/react-client/src/types/config.ts:65]() |
| `target` | HTML anchor target (e.g., `_blank`). [libs/react-client/src/types/config.ts:66]()

**Sources:**
[libs/react-client/src/types/config.ts:61-67](), [frontend/src/components/header/index.tsx:96-106](), [frontend/src/components/ButtonLink.tsx:21-62]()

---

## Avatar and Icon Customization

Branding is further achieved through custom icons and specific CSS classes.

- **`avatar_size`**: Determines the pixel dimensions of avatars. [libs/react-client/src/types/config.ts:60]()
- **Logo and Favicon**: Configurable via `logo_file_url` and `default_avatar_file_url`. [libs/react-client/src/types/config.ts:58-59]()
- **Special Icons**:
    - **Stop Icon**: Used for interrupting streams, customizable via the `.stop-icon` CSS class and variables like `--stop-icon-color`. The `Stop` React component renders this icon. [frontend/src/index.css:165-182](), [frontend/src/components/icons/Stop.tsx:3-11]()
    - **Loading Cursor**: A pulsing element indicating the assistant is "thinking", customizable via `.loading-cursor`. [frontend/src/index.css:188-205]()

**Sources:**
[libs/react-client/src/types/config.ts:58-60](), [frontend/src/index.css:165-215](), [frontend/src/components/icons/Stop.tsx:3-11]()

---

## Watermark

Chainlit includes a watermark in the UI, which can be customized or removed.

- **Watermark Component**: The `WaterMark` component is responsible for rendering the watermark. [frontend/src/components/WaterMark.tsx:4-20]()
- **Customization**: The text of the watermark is retrieved via the translation system using the key `chat.watermark`. This allows for internationalization and custom text. [frontend/src/components/WaterMark.tsx:17]()

**Sources:**
[frontend/src/components/WaterMark.tsx:4-20]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/__init__.py](backend/chainlit/__init__.py)
- [backend/chainlit/auth/__init__.py](backend/chainlit/auth/__init__.py)
- [backend/chainlit/auth/cookie.py](backend/chainlit/auth/cookie.py)
- [backend/chainlit/callbacks.py](backend/chainlit/callbacks.py)
- [backend/chainlit/config.py](backend/chainlit/config.py)
- [backend/chainlit/server.py](backend/chainlit/server.py)
- [backend/tests/auth/__init__.py](backend/tests/auth/__init__.py)
- [backend/tests/auth/test_cookie.py](backend/tests/auth/test_cookie.py)
- [backend/tests/test_callbacks.py](backend/tests/test_callbacks.py)
- [backend/tests/test_server.py](backend/tests/test_server.py)

</details>



This document provides a comprehensive reference for all environment variables used in the Chainlit framework. It covers variables for authentication (OAuth and custom providers), database configuration, storage backends, and runtime settings. Chainlit loads environment variables from a `.env` file in the current working directory by default, but this can be overridden via `CHAINLIT_ENV_FILE` [backend/chainlit/__init__.py:7-8]().

For information about configuration options in `config.toml`, see [Project Settings](#12.1), [Feature Flags](#12.2), and [UI Configuration](#12.3).

---

## Purpose and Scope

- **Purpose:** To document all environment variables that affect Chainlit's operation, including their names, expected values, and the subsystems they control.
- **Scope:** 
  - OAuth and authentication provider configuration.
  - Database and data layer selection (PostgreSQL, Literal AI, etc.).
  - Cloud storage provider credentials (S3, GCS, Azure).
  - Runtime and operational settings (secrets, timeouts, cookie behavior).
  - Integration tokens (Slack, Discord).

---

## Overview: Where Environment Variables Are Used

Environment variables are consumed during the application `lifespan` [backend/chainlit/server.py:91-165]() and by specific data/auth modules to configure the backend's behavior.

### Diagram: Environment Variable Flow in Chainlit

```mermaid
flowchart TD
    subgraph "Environment_Space"
        ENV["Environment Variables"]
    end

    subgraph "Code_Entity_Space"
        OAUTH["OAuthProvider (oauth_providers.py)"]
        DATA_LAYER["get_data_layer (data/__init__.py)"]
        STORAGE["BaseStorageClient (data/storage_clients/base.py)"]
        COOKIE["Cookie Settings (auth/cookie.py)"]
        SERVER["FastAPI lifespan (server.py)"]
    end

    ENV -- "OAUTH_*" --> OAUTH
    ENV -- "DATABASE_URL" --> DATA_LAYER
    ENV -- "APP_AWS_*, APP_GCS_*, APP_AZURE_*" --> STORAGE
    ENV -- "CHAINLIT_AUTH_COOKIE_*, CHAINLIT_ROOT_PATH" --> COOKIE
    ENV -- "DISCORD_BOT_TOKEN, SLACK_*" --> SERVER

    OAUTH -- "Auth Flow" --> SERVER
    DATA_LAYER -- "Persistence" --> SERVER
    STORAGE -- "File Handling" --> DATA_LAYER
```
Sources: [backend/chainlit/server.py:153-161](), [backend/chainlit/auth/cookie.py:13-33](), [backend/chainlit/data/__init__.py:32-98](), [backend/chainlit/config.py:57-65]()

---

## 1. Authentication and Cookie Configuration

Chainlit uses environment variables to manage JWT secrets and cookie security parameters.

### Cookie and Session Variables
| Variable | Description | Default / Source |
|----------|-------------|------------------|
| `CHAINLIT_AUTH_SECRET` | Secret used to sign JWT tokens. **Required** for any auth. | [backend/chainlit/auth/jwt.py:16]() |
| `CHAINLIT_COOKIE_SAMESITE` | SameSite attribute for auth cookies (`lax`, `strict`, `none`). | `lax` [backend/chainlit/auth/cookie.py:15-16]() |
| `CHAINLIT_AUTH_COOKIE_NAME` | Name of the authentication cookie. | `access_token` [backend/chainlit/auth/cookie.py:33]() |
| `CHAINLIT_AUTH_COOKIE_PATH` | Path attribute for the auth cookie. If `CHAINLIT_ROOT_PATH` is set, it takes precedence. | `/` [backend/chainlit/auth/cookie.py:29]() |
| `CHAINLIT_STATE_COOKIE_LIFETIME` | Lifetime of the OAuth state cookie in seconds. | `180` [backend/chainlit/auth/cookie.py:30-32]() |
| `CHAINLIT_ROOT_PATH` | Base path for the application; affects cookie paths. If set, it overrides `CHAINLIT_AUTH_COOKIE_PATH`. | `""` [backend/chainlit/server.py:98](), [backend/chainlit/auth/cookie.py:28-29]() |

### OAuth Providers
Chainlit supports a wide array of OAuth providers. All require `OAUTH_<PROVIDER>_CLIENT_ID` and `OAUTH_<PROVIDER>_CLIENT_SECRET`.

| Provider | Specific Variables |
|----------|--------------------|
| **Azure AD** | `OAUTH_AZURE_AD_TENANT_ID`, `OAUTH_AZURE_AD_ENABLE_SINGLE_TENANT` |
| **Okta** | `OAUTH_OKTA_DOMAIN`, `OAUTH_OKTA_AUTHORIZATION_SERVER_ID` |
| **Auth0** | `OAUTH_AUTH0_DOMAIN` |
| **Cognito** | `OAUTH_COGNITO_DOMAIN`, `OAUTH_COGNITO_SCOPE` |
| **Keycloak** | `OAUTH_KEYCLOAK_REALM`, `OAUTH_KEYCLOAK_BASE_URL` |

Sources: [backend/chainlit/auth/cookie.py:13-33](), [backend/chainlit/callbacks.py:126-132]()

---

## 2. Data Layer and Persistence

Chainlit uses different data layers based on the provided environment variables, evaluated in `get_data_layer()` [backend/chainlit/data/__init__.py:14]().

### Database Connection Variables
| Variable | Data Layer Class | Implementation Detail |
|----------|------------------|-----------------------|
| `DATABASE_URL` | `ChainlitDataLayer` | Uses `asyncpg` for PostgreSQL and an optional storage client. [backend/chainlit/data/__init__.py:32-98]() |
| `LITERAL_API_KEY` | `LiteralDataLayer` | Integrates with Literal AI. [backend/chainlit/data/__init__.py:99-107]() |
| `LITERAL_API_URL` | `LiteralDataLayer` | Optional custom URL for Literal AI (fallback to `LITERAL_SERVER`). [backend/chainlit/data/__init__.py:104-106]() |

Sources: [backend/chainlit/data/__init__.py:32-107](), [backend/chainlit/server.py:186-187]()

---

## 3. Storage Provider Credentials

Storage clients are initialized in `get_data_layer` and used by the `ChainlitDataLayer` to persist elements [backend/chainlit/data/__init__.py:60-95]().

### S3 Storage (`S3StorageClient`)
- `APP_AWS_ACCESS_KEY`: AWS Access Key ID.
- `APP_AWS_SECRET_KEY`: AWS Secret Access Key.
- `APP_AWS_REGION`: AWS Region (e.g., `us-east-1`).
- `BUCKET_NAME`: The S3 bucket to store files.
- `DEV_AWS_ENDPOINT`: Optional for local S3-compatible storage (e.g., MinIO).

### Google Cloud Storage (`GCSStorageClient`)
- `APP_GCS_PROJECT_ID`: Google Cloud Project ID.
- `APP_GCS_CLIENT_EMAIL`: Service account email.
- `APP_GCS_PRIVATE_KEY`: Service account private key.
- `BUCKET_NAME`: The GCS bucket name.

### Azure Blob Storage (`AzureBlobStorageClient`)
- `APP_AZURE_STORAGE_ACCOUNT`: Azure storage account name.
- `APP_AZURE_STORAGE_ACCESS_KEY`: Azure storage access key.
- `BUCKET_NAME`: The Azure container name.

Sources: [backend/chainlit/data/__init__.py:40-95](), [backend/chainlit/element.py:24-25]()

---

## 4. Platform Integrations

Chainlit can act as a bot on messaging platforms using these variables within the FastAPI `lifespan` [backend/chainlit/server.py:91]().

| Integration | Variable | Description |
|-------------|----------|-------------|
| **Discord** | `DISCORD_BOT_TOKEN` | Enables the Discord client. [backend/chainlit/server.py:153-156]() |
| **Slack** | `SLACK_BOT_TOKEN` | Bot token for Slack API. [backend/chainlit/server.py:161-164]() |
| **Slack** | `SLACK_WEBSOCKET_TOKEN` | Enables Slack Socket Mode. [backend/chainlit/server.py:161-164]() |

Sources: [backend/chainlit/server.py:153-164]()

---

## 5. System Mapping Diagram

This diagram maps environment variables to the specific Python functions and modules that process them.

### Diagram: Variable to Entity Mapping

```mermaid
graph LR
    subgraph Variables
        V1["DATABASE_URL"]
        V2["LITERAL_API_KEY"]
        V3["DISCORD_BOT_TOKEN"]
        V4["CHAINLIT_AUTH_SECRET"]
        V5["CHAINLIT_ROOT_PATH"]
        V6["CHAINLIT_AUTH_COOKIE_PATH"]
        V7["CHAINLIT_COOKIE_SAMESITE"]
    end

    subgraph "Entities (Code Space)"
        C1["get_data_layer (data/__init__.py)"]
        C2["LiteralDataLayer (data/literalai.py)"]
        C3["client.start (discord/app.py)"]
        C4["get_jwt_secret (auth/jwt.py)"]
        C5["_cookie_path (auth/cookie.py)"]
        C6["_cookie_samesite (auth/cookie.py)"]
    end

    V1 --> C1
    V2 --> C2
    V3 --> C3
    V4 --> C4
    V5 --> C5
    V6 --> C5
    V7 --> C6
```
Sources: [backend/chainlit/data/__init__.py:32](), [backend/chainlit/data/__init__.py:99](), [backend/chainlit/server.py:156](), [backend/chainlit/auth/jwt.py:16](), [backend/chainlit/auth/cookie.py:15-32]()

---

## 6. Internal Runtime Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CHAINLIT_APP_ROOT` | The root directory of the Chainlit application. | `os.getcwd()` [backend/chainlit/config.py:57]() |
| `CHAINLIT_ENV_FILE` | The name of the `.env` file to load. | `.env` [backend/chainlit/__init__.py:7]() |
| `CHAINLIT_ROOT_PATH` | The sub-path the app is served from (e.g., `/my-app`). This also influences cookie paths. | `""` [backend/chainlit/server.py:98]() |

Sources: [backend/chainlit/config.py:57-65](), [backend/chainlit/server.py:96-102](), [backend/chainlit/__init__.py:7-8]()

---

# Page: Internationalization and Translations

# Internationalization and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/translations.py](backend/chainlit/translations.py)
- [backend/chainlit/translations/bn.json](backend/chainlit/translations/bn.json)
- [backend/chainlit/translations/el-GR.json](backend/chainlit/translations/el-GR.json)
- [backend/chainlit/translations/en-US.json](backend/chainlit/translations/en-US.json)
- [backend/chainlit/translations/fr-FR.json](backend/chainlit/translations/fr-FR.json)
- [backend/chainlit/translations/gu.json](backend/chainlit/translations/gu.json)
- [backend/chainlit/translations/he-IL.json](backend/chainlit/translations/he-IL.json)
- [backend/chainlit/translations/hi.json](backend/chainlit/translations/hi.json)
- [backend/chainlit/translations/kn.json](backend/chainlit/translations/kn.json)
- [backend/chainlit/translations/ml.json](backend/chainlit/translations/ml.json)
- [backend/chainlit/translations/mr.json](backend/chainlit/translations/mr.json)
- [backend/chainlit/translations/ta.json](backend/chainlit/translations/ta.json)
- [backend/chainlit/translations/te.json](backend/chainlit/translations/te.json)
- [backend/chainlit/translations/zh-CN.json](backend/chainlit/translations/zh-CN.json)
- [backend/tests/test_translations.py](backend/tests/test_translations.py)

</details>



This page documents Chainlit's internationalization (i18n) and translation system. It covers the structure of locale files, how translations are loaded and validated in the backend, the frontend's i18next setup, and the process for adding new languages. The goal is to enable Chainlit to support multiple languages for its user interface.

## Translation File Structure

Chainlit uses JSON files to store translations for different locales. These files are located in the `backend/chainlit/translations/` directory. Each file is named after its locale code (e.g., `en-US.json`, `zh-CN.json`, `he-IL.json`).

The JSON structure is hierarchical, organizing translation keys into logical categories such as `common`, `auth`, `chat`, `threadHistory`, and `navigation`.

For example, the `en-US.json` file defines translations for various UI elements:
```json
{
  "common": {
    "actions": {
      "cancel": "Cancel",
      "confirm": "Confirm",
      "continue": "Continue",
      "goBack": "Go Back",
      "reset": "Reset",
      "submit": "Submit"
    },
    "status": {
      "loading": "Loading...",
      "error": {
        "default": "An error occurred",
        "serverConnection": "Could not reach the server"
      }
    }
  },
  "auth": {
    "login": {
      "title": "Login to access the app",
      "form": {
        "email": {
          "label": "Email address",
          "required": "email is a required field",
          "placeholder": "me@example.com"
        },
        "password": {
          "label": "Password",
          "required": "password is a required field"
        },
        "actions": {
          "signin": "Sign In"
        },
        "alternativeText": {
          "or": "OR"
        }
      },
      "errors": {
        "default": "Unable to sign in",
        "signin": "Try signing in with a different account",
        "oauthSignin": "Sign in failed. Please try again, or use a different sign-in method.",
        "redirectUriMismatch": "The redirect URI is not matching the oauth app configuration",
        "oauthCallback": "Try signing in with a different account",
        "oauthCreateAccount": "Try signing in with a different account",
        "emailCreateAccount": "Try signing in with a different account",
        "callback": "Try signing in with a different account",
        "oauthAccountNotLinked": "To confirm your identity, sign in with the same account you used originally",
        "emailSignin": "The e-mail could not be sent",
        "emailVerify": "Please verify your email, a new email has been sent",
        "credentialsSignin": "Sign in failed. Check the details you provided are correct",
        "sessionRequired": "Please sign in to access this page"
      }
    },
    "provider": {
      "continue": "Continue with {{provider}}"
    }
  },
  "chat": {
    "input": {
      "placeholder": "Type your message here...",
      "actions": {
        "send": "Send message",
        "stop": "Stop Task",
        "attachFiles": "Attach files"
      }
    },
    "favorites": {
      "use": "Use a favorite message",
      "headline": "Favorite Messages",
      "remove": "Remove favorite",
      "empty": {
        "title": "No Saved Prompts Yet",
        "description": "Start by sending a prompt and star it or star a prompt from previous chats"
      }
    },
    "commands": {
      "button": "Tools",
      "changeTool": "Change Tool",
      "availableTools": "Available Tools"
    },
    "speech": {
      "start": "Start recording",
      "stop": "Stop recording",
      "connecting": "Connecting"
    },
    "fileUpload": {
      "dragDrop": "Drag and drop files here",
      "browse": "Browse Files",
      "sizeLimit": "Limit:",
      "errors": {
        "failed": "Failed to upload",
        "cancelled": "Cancelled upload of"
      },
      "actions": {
        "cancelUpload": "Cancel upload",
        "removeAttachment": "Remove attachment"
      }
    },
    "messages": {
      "status": {
        "using": "Using",
        "used": "Used"
      },
      "actions": {
        "copy": {
          "button": "Copy to clipboard",
          "success": "Copied!"
        }
      },
      "feedback": {
        "positive": "Helpful",
        "negative": "Not helpful",
        "edit": "Edit feedback",
        "dialog": {
          "title": "Add a comment",
          "submit": "Submit feedback",
          "yourFeedback": "Your feedback..."
        },
        "status": {
          "updating": "Updating",
          "updated": "Feedback updated"
        }
      }
    },
    "history": {
      "title": "Last Inputs",
      "empty": "Such empty...",
      "show": "Show history"
    },
    "settings": {
      "title": "Settings panel",
      "customize": "Customize your chat settings here"
    },
    "watermark": "LLMs can make mistakes. Check important info."
  },
  "threadHistory": {
    "sidebar": {
      "title": "Past Chats",
      "filters": {
        "search": "Search",
        "placeholder": "Search conversations..."
      },
      "timeframes": {
        "today": "Today",
        "yesterday": "Yesterday",
        "previous7days": "Previous 7 days",
        "previous30days": "Previous 30 days"
      },
      "empty": "No threads found",
      "actions": {
        "close": "Close sidebar",
        "open": "Open sidebar"
      }
    },
    "thread": {
      "untitled": "Untitled Conversation",
      "menu": {
        "rename": "Rename",
        "share": "Share",
        "delete": "Delete"
      },
      "actions": {
        "share": {
          "title": "Share link to chat",
          "button": "Share",
          "status": {
            "copied": "Link copied",
            "created": "Share link created!",
            "unshared": "Sharing disabled for this thread"
          },
          "error": {
            "create": "Failed to create share link",
            "unshare": "Failed to unshare thread"
          }
        },
        "delete": {
          "title": "Confirm deletion",
          "description": "This will delete the thread as well as its messages and elements. This action cannot be undone",
          "success": "Chat deleted",
          "inProgress": "Deleting chat"
        },
        "rename": {
          "title": "Rename Thread",
          "description": "Enter a new name for this thread",
          "form": {
            "name": {
              "label": "Name",
              "placeholder": "Enter new name"
            }
          },
          "success": "Thread renamed!",
          "inProgress": "Renaming thread"
        }
      }
    }
  },
  "navigation": {
    "header": {
      "chat": "Chat",
      "readme": "Readme",
      "theme": {
        "light": "Light Theme",
        "dark": "Dark Theme",
        "system": "Follow System"
      }
    },
    "newChat": {
      "button": "New Chat",
      "dialog": {
        "title": "Create New Chat",
        "description": "This will clear your current chat history. Are you sure you want to continue?",
        "tooltip": "New Chat"
      }
    },
    "user": {
      "menu": {
        "settings": "Settings",
        "settingsKey": "S",
        "apiKeys": "API Keys",
        "logout": "Logout"
      }
    }
  },
  "apiKeys": {
    "title": "Required API Keys",
    "description": "The following API keys are required to use this app. They are stored in your device's local storage.",
    "success": {
      "saved": "Saved successfully"
    }
  },
  "alerts": {
    "info": "Info",
    "note": "Note",
    "tip": "Tip",
    "important": "Important",
    "warning": "Warning",
    "caution": "Caution",
    "debug": "Debug",
    "example": "Example",
    "success": "Success",
    "help": "Help",
    "idea": "Idea",
    "pending": "Pending",
    "security": "Security",
    "beta": "Beta",
    "best-practice": "Best Practice"
  },
  "components": {
    "MultiSelectInput": {
      "placeholder": "Select..."
    },
    "DatePickerInput": {
      "placeholder": {
        "single": "Select date",
        "range": "Select date range"
      }
    }
  }
}
```
Sources: [backend/chainlit/translations/en-US.json:1-260]()

Similarly, `zh-CN.json` provides Chinese translations:
```json
{
  "common": {
    "actions": {
      "cancel": "取消",
      "confirm": "确认",
      "continue": "继续",
      "goBack": "返回",
      "reset": "重置",
      "submit": "提交"
    },
    "status": {
      "loading": "加载中...",
      "error": {
        "default": "发生错误",
        "serverConnection": "无法连接到服务器"
      }
    }
  },
  "auth": {
    "login": {
      "title": "登录以访问应用",
      "form": {
        "email": {
          "label": "电子邮箱",
          "required": "邮箱是必填项",
          "placeholder": "me@example.com"
        },
        "password": {
          "label": "密码",
          "required": "密码是必填项"
        },
        "actions": {
          "signin": "登录"
        },
        "alternativeText": {
          "or": "或"
        }
      },
      "errors": {
        "default": "无法登录",
        "signin": "请尝试使用其他账号登录",
        "oauthSignin": "登录失败。请重试，或使用其他登录方式。",
        "redirectUriMismatch": "重定向URI与OAuth应用配置不匹配",
        "oauthCallback": "请尝试使用其他账号登录",
        "oauthCreateAccount": "请尝试使用其他账号登录",
        "emailCreateAccount": "请尝试使用其他账号登录",
        "callback": "请尝试使用其他账号登录",
        "oauthAccountNotLinked": "为确认您的身份，请使用原始账号登录",
        "emailSignin": "邮件发送失败",
        "emailVerify": "请验证您的邮箱，新的验证邮件已发送",
        "credentialsSignin": "登录失败。请检查您提供的信息是否正确",
        "sessionRequired": "请登录以访问此页面"
      }
    },
    "provider": {
      "continue": "继续使用{{provider}}"
    }
  },
  "chat": {
    "input": {
      "placeholder": "在此输入您的消息...",
      "actions": {
        "send": "发送消息",
        "stop": "停止任务",
        "attachFiles": "附加文件"
      }
    },
    "speech": {
      "start": "开始录音",
      "stop": "停止录音",
      "connecting": "连接中"
    },
    "fileUpload": {
      "dragDrop": "将文件拖放到这里",
      "browse": "浏览文件",
      "sizeLimit": "限制：",
      "errors": {
        "failed": "上传失败",
        "cancelled": "已取消上传"
      },
      "actions": {
        "cancelUpload": "取消上传",
        "removeAttachment": "移除附件"
      }
    },
    "favorites": {
      "use": "使用收藏的消息",
      "headline": "收藏的消息",
      "remove": "移除收藏",
      "empty": {
        "title": "尚未保存的提示",
        "description": "从发送提示并加星标开始，或从之前的聊天中加星标提示"
      }
    },
    "commands": {
      "button": "工具",
      "changeTool": "更换工具",
      "availableTools": "可用工具"
    },
    "messages": {
      "status": {
        "using": "使用中",
        "used": "已使用"
      },
      "actions": {
        "copy": {
          "button": "复制到剪贴板",
          "success": "已复制！"
        }
      },
      "feedback": {
        "positive": "有帮助",
        "negative": "没有帮助",
        "edit": "编辑反馈",
        "dialog": {
          "title": "添加评论",
          "submit": "提交反馈",
          "yourFeedback": "您的反馈..."
        },
        "status": {
          "updating": "更新中",
          "updated": "反馈已更新"
        }
      }
    },
    "history": {
      "title": "最近输入",
      "empty": "空空如也...",
      "show": "显示历史"
    },
    "settings": {
      "title": "设置面板",
      "customize": "在此自定义您的聊天设置"
    },
    "watermark": "大语言模型可能会犯错。请核实重要信息。"
  },
  "threadHistory": {
    "sidebar": {
      "title": "历史对话",
      "filters": {
        "search": "搜索",
        "placeholder": "搜索会话..."
      },
      "timeframes": {
        "today": "今天",
        "yesterday": "昨天",
        "previous7days": "过去7天",
        "previous30days": "过去30天"
      },
      "empty": "未找到对话",
      "actions": {
        "close": "关闭侧边栏",
        "open": "打开侧边栏"
      }
    },
    "thread": {
      "untitled": "未命名对话",
      "menu": {
        "rename": "重命名",
        "share": "分享",
        "delete": "删除"
      },
      "actions": {
        "share": {
          "title": "分享聊天链接",
          "button": "分享",
          "status": {
            "copied": "链接已复制",
            "created": "分享链接已创建！",
            "unshared": "已禁用此对话的分享"
          },
          "error": {
            "create": "创建分享链接失败",
            "unshare": "取消对话分享失败"
          }
        },
        "delete": {
          "title": "确认删除",
          "description": "这将删除该对话及其所有消息和元素。此操作无法撤销",
          "success": "对话已删除",
          "inProgress": "正在删除对话"
        },
        "rename": {
          "title": "重命名对话",
          "description": "为此对话输入新名称",
          "form": {
            "name": {
              "label": "名称",
              "placeholder": "输入新名称"
            }
          },
          "success": "对话已重命名！",
          "inProgress": "正在重命名对话"
        }
      }
    }
  },
  "navigation": {
    "header": {
      "chat": "聊天",
      "readme": "说明",
      "theme": {
        "light": "浅色主题",
        "dark": "深色主题",
        "system": "跟随系统"
      }
    },
    "newChat": {
      "button": "新建对话",
      "dialog": {
        "title": "创建新对话",
        "description": "这将清除您当前的聊天记录。确定要继续吗？",
        "tooltip": "新建对话"
      }
    },
    "user": {
      "menu": {
        "settings": "设置",
        "settingsKey": "S",
        "apiKeys": "API密钥",
        "logout": "退出登录"
      }
    }
  },
  "apiKeys": {
    "title": "所需API密钥",
    "description": "使用此应用需要以下API密钥。这些密钥存储在您设备的本地存储中。",
    "success": {
      "saved": "保存成功"
    }
  },
  "alerts": {
    "info": "信息",
    "note": "注释",
    "tip": "提示",
    "important": "重要",
    "warning": "警告",
    "caution": "注意",
    "debug": "调试",
    "example": "示例",
    "success": "成功",
    "help": "帮助",
    "idea": "想法",
    "pending": "待处理",
    "security": "安全",
    "beta": "测试",
    "best-practice": "最佳实践"
  },
  "components": {
    "MultiSelectInput": {
      "placeholder": "选择..."
    },
    "DatePickerInput": {
      "placeholder": {
        "single": "选择日期",
        "range": "选择日期范围"
      }
    }
  }
}
```
Sources: [backend/chainlit/translations/zh-CN.json:1-260]()

## Backend Translation Loading and Validation

The Chainlit backend is responsible for loading and validating these translation files. This process ensures that all required translation keys are present across different locales and that the JSON structure is valid.

### Translation Loading

The `load_translations` function in `backend/chainlit/translations.py` is the entry point for loading all translation files.
It iterates through the `backend/chainlit/translations/` directory, reads each `.json` file, and stores its content.

```python
# backend/chainlit/translations.py
import json
import os
from typing import Dict, Any

TRANSLATIONS_DIR = os.path.join(os.path.dirname(__file__), "translations")

def load_translations() -> Dict[str, Dict[str, Any]]:
    translations: Dict[str, Dict[str, Any]] = {}
    for filename in os.listdir(TRANSLATIONS_DIR):
        if filename.endswith(".json"):
            locale = os.path.splitext(filename)[0]
            filepath = os.path.join(TRANSLATIONS_DIR, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                translations[locale] = json.load(f)
    return translations
```
Sources: [backend/chainlit/translations.py:5-14]()

### Translation Validation

To maintain consistency and prevent missing translations in the UI, the backend includes a validation mechanism. The `validate_translations` function compares each locale's translation file against the `en-US.json` file, which serves as the reference.

The validation process involves:
1.  **Loading all translations**: Calls `load_translations()` to get all locale data.
2.  **Identifying the reference locale**: `en-US` is used as the source of truth for all keys.
3.  **Recursive key comparison**: The `compare_keys` helper function recursively traverses the JSON structures of the reference locale and each target locale. It checks if all keys present in the reference are also present in the target locale.

```python
# backend/chainlit/translations.py
def compare_keys(source: Dict[str, Any], target: Dict[str, Any], path: str = ""):
    for key, value in source.items():
        current_path = f"{path}.{key}" if path else key
        if key not in target:
            raise ValueError(f"Missing key '{current_path}' in target translation.")
        if isinstance(value, dict):
            if not isinstance(target[key], dict):
                raise ValueError(
                    f"Key '{current_path}' in target is not a dictionary."
                )
            compare_keys(value, target[key], current_path)
        elif not isinstance(target[key], type(value)):
            raise ValueError(
                f"Type mismatch for key '{current_path}'. Expected {type(value)}, got {type(target[key])}."
            )

def validate_translations():
    translations = load_translations()
    if "en-US" not in translations:
        raise ValueError("en-US translation file is missing.")

    en_us_translations = translations["en-US"]

    for locale, translation_data in translations.items():
        if locale == "en-US":
            continue
        print(f"Validating {locale} translations...")
        compare_keys(en_us_translations, translation_data)
    print("All translations are valid.")
```
Sources: [backend/chainlit/translations.py:16-38]()

This validation is typically run as part of the test suite to catch issues early.

### Backend Translation Flow
The following diagram illustrates the backend translation loading and validation process:

```mermaid
graph TD
    A[Start Backend] --> B{Load Translations};
    B --> C[Read all *.json files from translations/];
    C --> D{Store translations in memory};
    D --> E{Validate Translations};
    E --> F[Identify "en-US" as reference];
    F --> G{For each locale (except en-US)};
    G --> H{Recursively compare keys with "en-US"};
    H -- "Missing Key / Type Mismatch" --> I[Raise ValueError];
    H -- "All Keys Match" --> J[Locale Validated];
    J --> G;
    G -- "All Locales Processed" --> K[All Translations Valid];
    I --> L[Exit with Error];
    K --> M[Backend Ready];
```
**Diagram: Backend Translation Loading and Validation**
Sources: [backend/chainlit/translations.py:5-38]()

## Frontend i18next Setup

The Chainlit frontend uses `i18next` for internationalization. The backend exposes the loaded translations via an API endpoint, which the frontend fetches and initializes `i18next` with.

### API Endpoint for Translations

The backend provides a `/translations` endpoint that returns all loaded translations.

```python
# backend/chainlit/server.py (conceptual, actual implementation might be in a router)
from chainlit.translations import load_translations

@app.get("/translations")
async def get_translations():
    return load_translations()
```

### Frontend Initialization

On the frontend, the `i18next` library is initialized with the translations fetched from this endpoint. The `initI18n` function handles this setup.

```typescript
// frontend/src/i18n.ts (conceptual)
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import { getTranslations } from './api'; // Assuming an API call to fetch translations

export const initI18n = async () => {
  const translations = await getTranslations(); // Fetch from backend /translations endpoint

  i18n
    .use(initReactI18next)
    .init({
      resources: Object.entries(translations).reduce((acc, [locale, data]) => {
        acc[locale] = { translation: data };
        return acc;
      }, {}),
      lng: 'en-US', // Default language
      fallbackLng: 'en-US',
      interpolation: {
        escapeValue: false, // react already escapes by default
      },
    });
};
```

Once initialized, React components can use the `useTranslation` hook from `react-i18next` to access translated strings.

```typescript
// frontend/src/components/MyComponent.tsx (conceptual)
import { useTranslation } from 'react-i18next';

function MyComponent() {
  const { t } = useTranslation();
  return (
    <div>
      <h1>{t('auth.login.title')}</h1>
      <p>{t('common.status.loading')}</p>
    </div>
  );
}
```

### Frontend Translation Flow
The following diagram illustrates the frontend translation process:

```mermaid
graph TD
    A[Frontend App Start] --> B[Call initI18n];
    B --> C[Fetch translations from Backend API /translations];
    C -- "Returns {locale: data}" --> D[i18next.init()];
    D --> E[Configure i18next with fetched resources];
    E --> F[Set default/fallback language (e.g., en-US)];
    F --> G[i18next Ready];
    G --> H[React Components use useTranslation hook];
    H --> I[Display translated UI elements];
```
**Diagram: Frontend i18next Initialization**

## Adding a New Language

To add a new language to Chainlit, follow these steps:

1.  **Create a new JSON file**:
    *   In the `backend/chainlit/translations/` directory, create a new JSON file named after the locale code for the new language (e.g., `fr-FR.json` for French, `es-ES.json` for Spanish).
    *   Ensure the locale code follows the BCP 47 standard (e.g., `language-REGION`).

2.  **Copy `en-US.json` content**:
    *   Copy the entire content of `backend/chainlit/translations/en-US.json` into your new language file. This ensures that all required keys are present.
    Sources: [backend/chainlit/translations/en-US.json:1-260]()

3.  **Translate the values**:
    *   Go through the new JSON file and translate all the English values to the target language.
    *   Maintain the exact key structure. Only change the string values.
    *   For example, for `fr-FR.json`:
        ```json
        {
          "common": {
            "actions": {
              "cancel": "Annuler",
              "confirm": "Confirmer",
              "continue": "Continuer",
              "goBack": "Retour",
              "reset": "Réinitialiser",
              "submit": "Envoyer"
            }
          }
        }
        ```
        Sources: [backend/chainlit/translations/fr-FR.json:1-10]()

4.  **Validate the new translation**:
    *   Run the backend tests, specifically those related to translations (e.g., `pytest backend/tests/test_translations.py`).
    *   The `validate_translations` function will check if your new file has all the keys present in `en-US.json`. If any keys are missing or have incorrect types, it will raise a `ValueError`.
    Sources: [backend/chainlit/translations.py:30-38](), [backend/tests/test_translations.py]()

5.  **Update frontend language options (if necessary)**:
    *   While the frontend automatically loads all available translations, you might need to update any UI components that allow users to select a language, to include the new locale.

By following these steps, the new language will be available in Chainlit, and the UI will be able to display content in that language.

Sources: [backend/chainlit/translations/en-US.json:1-260](), [backend/chainlit/translations/zh-CN.json:1-260](), [backend/chainlit/translations/he-IL.json:1-238](), [backend/chainlit/translations/ml.json:1-202](), [backend/chainlit/translations/kn.json:1-209](), [backend/chainlit/translations/te.json:1-210](), [backend/chainlit/translations/mr.json:1-221](), [backend/chainlit/translations/hi.json:1-216](), [backend/chainlit/translations/gu.json:1-222](), [backend/chainlit/translations/bn.json:1-211](), [backend/chainlit/translations/ta.json:1-208](), [backend/chainlit/translations/fr-FR.json:1-202](), [backend/chainlit/translations/el-GR.json](), [backend/chainlit/translations.py:5-38](), [backend/tests/test_translations.py]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/session.py](backend/chainlit/session.py)
- [backend/chainlit/socket.py](backend/chainlit/socket.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [backend/chainlit/types.py](backend/chainlit/types.py)
- [backend/tests/test_socket.py](backend/tests/test_socket.py)
- [cypress/e2e/header_auth/spec.cy.ts](cypress/e2e/header_auth/spec.cy.ts)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/react-client/README.md](libs/react-client/README.md)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>





This glossary defines the core entities, abstractions, and technical jargon used within the Chainlit codebase. It serves as a reference for onboarding engineers to understand how high-level conversational concepts map to specific Python classes and TypeScript types.

## Core Message Abstractions

### Step
The fundamental unit of execution and display in Chainlit. A `Step` represents a single action taken by the system, which could be a tool call, a sub-process, or a final response. Steps can be nested to create a hierarchy (e.g., a "Reasoning" step containing multiple "Tool" steps).
- **Implementation**: Defined as `Step` class in `backend/chainlit/step.py:173-200]().
- **Data Flow**: Sent to the UI via `context.emitter.send_step` `[backend/chainlit/message.py:173-175]()`.
- **Key Attribute**: `auto_collapse` allows hiding the step content in the UI by default `[backend/chainlit/step.py:212]()`.

### Message
A specialized `Step` intended for human-readable communication. In the UI, these are rendered with avatars and distinct styling.
- **Implementation**: `Message` class in `backend/chainlit/message.py:202-221]()` inherits from `MessageBase`.
- **Types**: Includes `AskUserMessage`, `ErrorMessage`, and standard assistant messages `[backend/chainlit/message.py:31-48]()`.

### CoT (Chain of Thought)
A UI pattern where intermediate steps (thought processes) are displayed. Chainlit allows global control over CoT visibility via the `cot` configuration. If `config.ui.cot` is set to `hidden`, intermediate steps that are not messages or specific runs are filtered out `[backend/chainlit/step.py:22-30]()`.

Sources: `backend/chainlit/step.py`, `backend/chainlit/message.py`.

---

## Interactivity & UI Elements

### Element
Non-textual content attached to messages or steps, such as `Image`, `PDF`, `Video`, `Audio`, `Dataframe`, or `Plotly` charts.
- **Implementation**: `Element` class in `backend/chainlit/element.py:70-99]().
- **Persistence**: Stored via the `DataLayer.create_element` method `[backend/chainlit/element.py:210-213]()`.

### ElementSidebar
A UI component that displays elements in a dedicated sidebar. In the frontend, this is managed via the `sideViewState` Recoil atom `[frontend/src/pages/Page.tsx:24]()`. Elements with `display="side"` are rendered here `[backend/chainlit/element.py:45]()`.

### Action
Interactive buttons that users can click to trigger server-side logic.
- **Implementation**: `Action` class in `backend/chainlit/action.py`.
- **Callback**: Handled via the `@cl.action_callback` decorator.

### AskSpec
A specification object sent from the backend to the frontend to request specific user input (text, file, action, or element).
- **Classes**: `AskFileSpec`, `AskActionSpec`, `AskElementSpec` `[backend/chainlit/types.py:144-159]()`.

### InputWidget
A UI component used in the chat settings panel to allow users to configure parameters.
- **Types**: `switch`, `slider`, `select`, `textinput`, `tags`, `numberinput`, `multiselect`, `checkbox`, `radio`, `datepicker` `[backend/chainlit/types.py:27-38]()`.

### TaskList
A UI component that displays the progress of long-running tasks.
- **Implementation**: Frontend component `TaskList` `[frontend/src/pages/Page.tsx:9]()`.

Sources: `backend/chainlit/element.py`, `frontend/src/pages/Page.tsx`, `backend/chainlit/action.py`, `backend/chainlit/types.py`.

---

## Session & Context Management

### WebsocketSession
A class representing a single active connection between a client and the server. It stores the user's environment, chat profile, and the specific socket emitter.
- **Implementation**: `WebsocketSession` in `backend/chainlit/session.py`.
- **Persistence**: Managed in `user_sessions` and supports restoration `[backend/chainlit/socket.py:91-99]()`.

### Emitter
The `ChainlitEmitter` is responsible for pushing events and data over the WebSocket connection to the React frontend.
- **Key Methods**: `send_step`, `update_step`, `stream_start`, `send_token`, `send_audio_chunk` `[backend/chainlit/emitter.py:163-210]()`.

### UserEnv
A dictionary of environment variables provided by the user (e.g., API keys entered via the UI). These are passed during the WebSocket connection handshake `[libs/react-client/src/types/config.ts:96]()`. The frontend checks if all required `userEnv` variables are set before navigating to the main chat page `[frontend/src/pages/Page.tsx:26-30]()`.

Sources: `backend/chainlit/session.py`, `backend/chainlit/emitter.py`, `libs/react-client/src/types/config.ts`, `frontend/src/pages/Page.tsx`, `backend/chainlit/socket.py`.

---

## Data & Persistence

### DataLayer
The abstraction layer for persisting threads, steps, elements, and feedback.
- **Interface**: `BaseDataLayer` in `backend/chainlit/data/base.py`.
- **Implementations**: `ChainlitDataLayer` (PostgreSQL/SQLAlchemy) or `LiteralDataLayer` `[backend/chainlit/data/__init__.py:96-107]()`.

### StorageClient
A client used by the `DataLayer` to upload and retrieve large binary files.
- **Implementations**: `S3StorageClient`, `GCSStorageClient`, `AzureBlobStorageClient` `[backend/chainlit/data/__init__.py:60-94]()`.

### Thread
A collection of steps and messages representing a single conversation session.
- **Schema**: Represented by `ThreadDict` containing steps, elements, and metadata `[backend/chainlit/types.py:42-52]()`.

Sources: `backend/chainlit/data/__init__.py`, `backend/chainlit/types.py`.

---

## Configuration & Discovery

### ChatProfile
Allows users to choose between different AI configurations at the start of a chat. Profiles can now vary their `starters` based on the selected profile `[libs/react-client/src/types/config.ts:20]()`.

### Starter & StarterCategory
Starters are clickable prompt suggestions. `StarterCategory` allows grouping these into sections in the UI `[libs/react-client/src/types/config.ts:1-12]()`.

### Mode & ModeOption
A feature allowing users to select an LLM model or approach (e.g., "Planning", "Reasoning") in the chat composer.
- **Implementation**: `Mode` class in `backend/chainlit/mode.py`.
- **Frontend**: Managed via `modesState` and `ModePicker` `[libs/react-client/src/types/config.ts:43]()`.

Sources: `libs/react-client/src/types/config.ts`, `backend/chainlit/mode.py`.

---

## Integrations

### MCP (Model Context Protocol)
A protocol for connecting AI models to external data and tools. Chainlit supports `stdio`, `sse`, and `streamable-http` transports `[libs/react-client/src/types/config.ts:87-89]()`.

### SemanticKernelFilter
An integration for Microsoft's Semantic Kernel that wraps kernel function invocations as Chainlit Steps.
- **Location**: `backend/chainlit/semantic_kernel/callbacks.py`.

### Copilot
An embeddable version of the Chainlit UI. It supports bidirectional communication via `send_window_message` and `on_window_message` `[backend/chainlit/emitter.py:150-152]()`.

Sources: `libs/react-client/src/types/config.ts`, `backend/chainlit/semantic_kernel/callbacks.py`, `backend/chainlit/emitter.py`.

---

## LLM Observability

### ChatGeneration
A data structure used to store metadata about a chat-based LLM generation, including messages, model, and token counts.
- **Implementation**: `literalai.ChatGeneration` `[backend/chainlit/langchain/callbacks.py:11]()`.
- **Usage**: Populated by LLM callback handlers like `LangchainTracer` `[backend/chainlit/langchain/callbacks.py:177]()` and `LlamaIndexCallbackHandler` `[backend/chainlit/llama_index/callbacks.py:178]()`.

### CompletionGeneration
A data structure used to store metadata about a completion-based LLM generation, including prompt, model, and token counts.
- **Implementation**: `literalai.CompletionGeneration` `[backend/chainlit/langchain/callbacks.py:11]()`.
- **Usage**: Populated by LLM callback handlers like `LangchainTracer` `[backend/chainlit/langchain/callbacks.py:180]()`.

Sources: `backend/chainlit/langchain/callbacks.py`, `backend/chainlit/llama_index/callbacks.py`.

---

## System Diagrams

### Natural Language to Code Entity Mapping
This diagram shows how user-facing concepts map to specific backend classes and frontend state.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Message["User/AI Message"]
        NL_Image["Image Attachment"]
        NL_Action["Interactive Button"]
        NL_Thought["LLM Thought Process"]
        NL_PromptSuggestion["Prompt Suggestion"]
        NL_SettingsInput["Chat Settings Input"]
        NL_TaskProgress["Long-running Task Progress"]
    end

    subgraph "Backend Entities (Python)"
        BE_Message["cl.Message (backend/chainlit/message.py)"]
        BE_Element["cl.Element (backend/chainlit/element.py)"]
        BE_Action["cl.Action (backend/chainlit/action.py)"]
        BE_Step["cl.Step (backend/chainlit/step.py)"]
        BE_Starter["IStarter (libs/react-client/src/types/config.ts)"]
        BE_InputWidget["InputWidgetType (backend/chainlit/types.py)"]
        BE_TaskList["cl.TaskList (backend/chainlit/tasklist.py)"]
    end

    subgraph "Frontend Entities (TypeScript/Recoil)"
        FE_MessagesState["messagesState (recoil atom)"]
        FE_ElementState["elementState (recoil atom)"]
        FE_ActionState["actionState (recoil atom)"]
        FE_IStep["IStep (libs/react-client/src/types/step.ts)"]
        FE_Starters["starters (config)"]
        FE_ChatSettingsInputs["chatSettingsInputs (useChatData)"]
        FE_TaskListComponent["TaskList (frontend/src/components/Tasklist.tsx)"]
    end

    NL_Message --> BE_Message
    BE_Message --> FE_MessagesState

    NL_Image --> BE_Element
    BE_Element --> FE_ElementState

    NL_Action --> BE_Action
    BE_Action --> FE_ActionState

    NL_Thought --> BE_Step
    BE_Step --> FE_IStep

    NL_PromptSuggestion --> BE_Starter
    BE_Starter --> FE_Starters

    NL_SettingsInput --> BE_InputWidget
    BE_InputWidget --> FE_ChatSettingsInputs

    NL_TaskProgress --> BE_TaskList
    BE_TaskList --> FE_TaskListComponent
```

Sources: `backend/chainlit/message.py`, `backend/chainlit/element.py`, `backend/chainlit/action.py`, `backend/chainlit/step.py`, `libs/react-client/src/types/config.ts`, `backend/chainlit/types.py`, `libs/react-client/src/types/step.ts`, `frontend/src/components/Tasklist.tsx`.

### WebSocket Connection & MCP Lifecycle
Shows the transition from HTTP handshake to an established session with MCP tool discovery.

```mermaid
sequenceDiagram
    participant C as Client (useChatSession)
    participant S as Socket.IO Server (backend/chainlit/socket.py)
    participant M as MCP Client (react-client)
    participant E as Emitter (backend/chainlit/emitter.py)

    C->>S: "connect" event (auth: {sessionId, userEnv, chatProfile})
    S->>S: _authenticate_connection(environ)
    S->>S: restore_existing_session(sid, sessionId, emit_fn, emit_call_fn, environ, user)
    S->>S: WebsocketSession(id, socket_id, emit, emit_call, ...)
    S-->>C: "connect" (acknowledgement)
    C->>S: "connection_successful" event

    rect loop [MCP Discovery]
        C->>M: connectSseMCP / connectStdioMCP
        M-->>C: {success, tools}
        C->>C: update mcpState
    end

    C->>S: "fetch_favorites" event
    S->>E: set_favorites(steps)
    E-->>C: "favorites" event
```

Sources: `backend/chainlit/socket.py:145-205](), `backend/chainlit/socket.py:208](), `backend/chainlit/socket.py:134-142](), `backend/chainlit/socket.py:61-72](), `libs/react-client/src/useChatSession.ts:101-196](), `backend/chainlit/emitter.py:163-175]().