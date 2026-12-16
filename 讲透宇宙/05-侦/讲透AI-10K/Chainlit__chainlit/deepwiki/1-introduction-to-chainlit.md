<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 1 Introduction to Chainlit · fetched 2026-11-19 -->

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

