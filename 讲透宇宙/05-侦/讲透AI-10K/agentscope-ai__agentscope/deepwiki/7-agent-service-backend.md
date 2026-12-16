<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 7 Agent Service (Backend) · fetched 2026-11-19 -->

# Agent Service (Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agent_service/main.py](examples/agent_service/main.py)
- [src/agentscope/app/_app.py](src/agentscope/app/_app.py)
- [src/agentscope/app/_lifespan.py](src/agentscope/app/_lifespan.py)
- [src/agentscope/app/_service/_chat.py](src/agentscope/app/_service/_chat.py)
- [src/agentscope/app/message_bus/__init__.py](src/agentscope/app/message_bus/__init__.py)
- [src/agentscope/app/message_bus/_in_memory_message_bus.py](src/agentscope/app/message_bus/_in_memory_message_bus.py)
- [tests/in_memory_message_bus_test.py](tests/in_memory_message_bus_test.py)
- [tests/service_team_failure_report_test.py](tests/service_team_failure_report_test.py)

</details>



The Agent Service is a FastAPI-based, multi-tenant, and multi-session backend built with AgentScope v2 [src/agentscope/app/_app.py:113-140](). It transitions AgentScope from a local SDK into a managed service capable of persistent storage, background task scheduling, distributed locking, and cross-platform channel integration [src/agentscope/app/_lifespan.py:37-49]().

## System Architecture

The service follows a layered architecture where the FastAPI application factory wires together core managers and services [src/agentscope/app/_lifespan.py:37-49](). These components are managed through a unified lifespan context to ensure graceful startup and shutdown of persistent resources like Redis, vector stores, and background workers [src/agentscope/app/_lifespan.py:37-103]().

### Entity Relationship: Logic to Code (Architecture Map)

The following diagram maps high-level system concepts to their corresponding classes and identifiers in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_App["App Factory"]
        NL_Storage["Persistence"]
        NL_Bus["Communication"]
        NL_Access["Resource Guard"]
        NL_Chat["Task Runner"]
        NL_Sched["Task Scheduler"]
        NL_Channel["External Platforms"]
        NL_Ws["Workspace Management"]
        NL_Kb["Knowledge Base"]
    end

    subgraph "Code Entity Space"
        NL_App --- create_app["create_app (src/agentscope/app/_app.py)"]
        NL_Storage --- StorageBase["StorageBase (src/agentscope/app/storage.py)"]
        NL_Bus --- MessageBus["MessageBus (src/agentscope/app/message_bus/_base.py)"]
        NL_Access --- ResourceAccessService["ResourceAccessService (src/agentscope/app/_service/_access.py)"]
        NL_Chat --- ChatService["ChatService (src/agentscope/app/_service/_chat.py)"]
        NL_Sched --- SchedulerManager["SchedulerManager (src/agentscope/app/_lifespan.py)"]
        NL_Channel --- ChannelBase["ChannelBase (src/agentscope/app/channel/_base.py)"]
        NL_Ws --- WorkspaceManagerBase["WorkspaceManagerBase (src/agentscope/app/workspace_manager.py)"]
        NL_Kb --- KnowledgeBaseManagerBase["KnowledgeBaseManagerBase (src/agentscope/app/rag/knowledge_base_manager.py)"]
    end
```
Sources: [src/agentscope/app/_app.py:113-140](), [src/agentscope/app/_service/_chat.py:143-156](), [src/agentscope/app/_lifespan.py:94-102]()

### Service Subsystems: Natural Language to Code Entity Mapping

The following diagram bridges additional runtime service abstractions to their code definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Router["Chat Router"]
        NL_Token["Download Tokens"]
        NL_Template["Subagent Templates"]
        NL_Bg["Background Tasks"]
        NL_Cancel["Cancel Dispatcher"]
    end

    subgraph "Code Entity Space"
        NL_Router --- chat_router["chat_router (src/agentscope/app/_router/_chat.py)"]
        NL_Token --- sign_download_token["sign_download_token (src/agentscope/app/_service/_download_token.py)"]
        NL_Template --- SubAgentTemplate["SubAgentTemplate (src/agentscope/app/_types.py)"]
        NL_Bg --- BackgroundTaskManager["BackgroundTaskManager (src/agentscope/app/_manager/_background_task_manager.py)"]
        NL_Cancel --- CancelDispatcher["CancelDispatcher (src/agentscope/app/_lifespan.py)"]
    end
```
Sources: [src/agentscope/app/_types.py:58-63](), [src/agentscope/app/_lifespan.py:79-83](), [src/agentscope/app/_lifespan.py:11-15]()

## Core Components

### Application Factory & Lifespan
The `create_app` function is the primary entry point for embedding or running the service [src/agentscope/app/_app.py:113-140](). It initializes the FastAPI instance and attaches core managers (`Storage`, `MessageBus`, `WorkspaceManager`, `KnowledgeBaseManager`) to `app.state`. The `lifespan` context manager [src/agentscope/app/_lifespan.py:37-49]() handles the ordered initialization of these resources using an `AsyncExitStack` [src/agentscope/app/_lifespan.py:60-70](). This includes setting up `BackgroundTaskManager`, `SchedulerManager`, `WakeupDispatcher`, and `CancelDispatcher` for managing asynchronous operations and scheduled tasks [src/agentscope/app/_lifespan.py:79-103]().

For details, see [Application Factory & Lifespan](#7.1).

Sources: [src/agentscope/app/_app.py:113-140](), [src/agentscope/app/_lifespan.py:37-70](), [src/agentscope/app/_lifespan.py:79-103]()

### Chat Service & Session Management
The `ChatService` [src/agentscope/app/_service/_chat.py:143-156]() is the central execution engine. It handles agent assembly at runtime, including wiring `InboxMiddleware`, `SOPStepSubmitMiddleware`, `StateChangeMiddleware`, `ToolOffloadMiddleware`, and `TeamMemberLoopMiddleware` [src/agentscope/app/_service/_chat.py:47-54](). It uses the `MessageBus` for distributed locking to guarantee at most one chat run per session across all processes [src/agentscope/app/_service/_chat.py:143-156](). The service also manages event persistence and handles Human-in-the-Loop (HITL) parking and wake-up mechanisms [src/agentscope/app/_service/_chat.py:143-156]().

For details, see [Chat Service & Session Management](#7.2).

Sources: [src/agentscope/app/_service/_chat.py:47-54](), [src/agentscope/app/_service/_chat.py:143-195]()

### Storage Backends
Persistence is abstracted through the `StorageBase` interface. The service supports backends like `RedisStorage` [examples/agent_service/main.py:50-53]() and SQL storage to persist records such as `AgentRecord`, `SessionRecord`, and team configurations [src/agentscope/app/_service/_chat.py:36-43](). Data models are defined in the storage module and are used for both internal persistence and API schemas. Alembic migrations are used for managing schema changes in SQL databases.

For details, see [Storage Backends](#7.3).

Sources: [src/agentscope/app/_service/_chat.py:36-43](), [examples/agent_service/main.py:50-53]()

### API Routers & Schemas
The service exposes REST API routers for agents, chat, sessions, credentials, knowledge bases, models, and workspaces [src/agentscope/app/_app.py:17-37](). The chat router provides endpoints for session interaction, while events are delivered via a separate SSE stream [src/agentscope/app/_service/_chat.py:9-13](). Shared dependencies provide clean access to backend resources. Pydantic schemas define request and response structures, while resource access policies and download tokens are managed centrally [src/agentscope/app/_app.py:136-138]().

For details, see [API Routers & Schemas](#7.4).

Sources: [src/agentscope/app/_app.py:17-37](), [src/agentscope/app/_service/_chat.py:9-13](), [src/agentscope/app/_app.py:136-138]()

### Multi-Agent Teams & Sub-Agent Orchestration
The service supports complex orchestration through `SubAgentTemplate` blueprints [src/agentscope/app/_types.py:58-63](). Developers can register custom templates at `create_app` [examples/agent_service/main.py:111-148](). Leaders can use tools to spawn workers. Projectors ensure that Human-in-the-Loop (HITL) requests from sub-agents are projected to the leader's UI session, facilitating team collaboration and permission inheritance [src/agentscope/app/_service/_chat.py:70-70]().

For details, see [Multi-Agent Teams & Sub-Agent Orchestration](#7.5).

Sources: [src/agentscope/app/_service/_chat.py:70-70](), [src/agentscope/app/_types.py:58-63](), [examples/agent_service/main.py:111-148]()

### Channel Integrations
External platform integrations like `DingTalkChannel`, `DiscordChannel`, and `FeishuChannel` are supported [examples/agent_service/main.py:11-16](). The `ChannelLifecycleDispatcher` manages platform-to-session bindings and heartbeat loops [src/agentscope/app/_lifespan.py:154-164](). For external chat platforms, the service handles platform-specific event adapters and capability mappings. Channel workers can run out-of-process, allowing for scalable and distributed channel management [src/agentscope/app/_lifespan.py:153-164]().

For details, see [Channel Integrations](#7.6).

Sources: [src/agentscope/app/_lifespan.py:153-164](), [examples/agent_service/main.py:11-16]()

### Scheduling & Background Tasks
The application manages recurring workflows and asynchronous long-running tool tasks via `SchedulerManager` and `BackgroundTaskManager` [src/agentscope/app/_lifespan.py:79-102](). Scheduled triggers and cancellations are handled seamlessly through message bus mechanisms and dedicated cancel dispatchers.

For details, see [Scheduling & Background Tasks](#7.7).

Sources: [src/agentscope/app/_lifespan.py:79-102]()

## Execution Flow

The following sequence diagram illustrates how a chat request is handled, from the service entry to background execution and event publishing.

```mermaid
sequenceDiagram
    participant UI as "Web UI / Client"
    participant Router as "chat_router"
    participant Registry as "ChatRunRegistry"
    participant Bus as "MessageBus"
    participant Service as "ChatService"
    participant Agent as "Agent Instance"

    UI->>Router: "POST /chat (ChatRequest)"
    alt New User Message / Continue
        Router->>Registry: "spawn(chat_service.run(...))"
        Registry->>Service: "run(user_id, session_id, agent_id, input_msg)"
        Service->>Bus: "session_run(session_id)"
        Service->>Agent: "reply(input_msg)"
        Agent->>Bus: "publish_session_event(AgentEvent)"
        Bus-->>UI: "SSE Stream"
        Service->>Bus: "Lock Released"
    else HITL Resume
        Router->>Router: "resolve worker session"
        Router->>Bus: "enqueue_run_trigger"
        Bus-->>Service: "dispatches trigger"
        Service->>Bus: "session_run(worker_session_id)"
        Service->>Agent: "reply(HITL_result)"
        Agent->>Bus: "publish_session_event(AgentEvent)"
        Bus-->>UI: "SSE Stream"
        Service->>Bus: "Lock Released"
    end
```
Sources: [src/agentscope/app/_service/_chat.py:9-13](), [src/agentscope/app/_service/_chat.py:143-156]()

## Child Pages
- [Application Factory & Lifespan](#7.1) — create_app wiring, lifespan startup/shutdown, BackgroundTaskManager, SchedulerManager, WakeupDispatcher, CancelDispatcher, message bus.
- [Chat Service & Session Management](#7.2) — ChatService internals: agent assembly, session locking, reply_stream iteration, event persistence, HITL parking, wake-up, error handling.
- [Storage Backends](#7.3) — StorageBase interface, Redis storage, SQL storage with alembic migrations, data models, storage utilities.
- [API Routers & Schemas](#7.4) — All FastAPI routers and Pydantic schemas, deps.py injection, resource access policy, download tokens.
- [Multi-Agent Teams & Sub-Agent Orchestration](#7.5) — Leader-Worker orchestration: AgentCreate, AgentInvite, TeamSay, TeamDelete tools, SubAgentTemplate, permission inheritance, team sessions.
- [Channel Integrations](#7.6) — ChannelBase, registry, routing config, session scopes, Feishu, Discord, DingTalk, out-of-process channel worker, lifecycle dispatcher, wiki tools.
- [Scheduling & Background Tasks](#7.7) — SchedulerManager, schedule tools (create/delete), schedule router/schema/storage model, background task manager and cancel dispatcher.

---

