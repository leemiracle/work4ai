<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 5 Web Backend · fetched 2026-11-19 -->

# Web Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/session_uploader.py](agent/core/session_uploader.py)
- [agent/core/usage_metrics.py](agent/core/usage_metrics.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [backend/routes/agent.py](backend/routes/agent.py)
- [tests/unit/test_session_uploader.py](tests/unit/test_session_uploader.py)

</details>



The web backend is a FastAPI-powered server that bridges the React frontend with the core agent logic [backend/main.py:1-142](). It transforms the single-user, local-first agent into a multi-user service capable of managing concurrent sessions, handling real-time event streaming via Server-Sent Events (SSE), and enforcing secure authentication through Hugging Face OAuth [backend/routes/agent.py:1-5]().

### System Overview

The backend architecture is built around `session_manager` [backend/session_manager.py:1-120](), which acts as the central registry for all active agent instances. Each user interaction is processed through a REST API for commands and an SSE stream for real-time updates (logs, tool calls, and LLM tokens). The application lifecycle is managed via a FastAPI `lifespan` handler in `backend/main.py` that initializes the manager, starts the `kpis_scheduler` for hourly rollups, and performs a final-flush of active sessions to a Hugging Face dataset on shutdown [backend/main.py:47-84]().

Title: Architecture and Entity Mapping
```mermaid
graph TD
    subgraph "Backend Space [backend/]"
        SM[session_manager:session_manager.py] --> |"owns"| AS[AgentSession:session_manager.py]
        AS --> |"contains"| Q[submission_queue:asyncio.Queue]
        AS --> |"contains"| EB[EventBroadcaster:session_manager.py]
        AR[router:routes/agent.py] --> |"POST /chat"| Q
    end

    subgraph "Agent Core Space [agent/core/]"
        AS --> |"wraps"| S[Session:session.py]
        AS --> |"runs"| PS[process_submission:agent_loop.py]
        S --> |"uses"| TR[ToolRouter:tools.py]
        S --> |"uses"| UM[UsageMeter:usage_metrics.py]
    end

    Q -.-> |"feeds"| PS
    EB -.-> |"listens to"| S
```
Sources: [backend/session_manager.py:68-75](), [backend/session_manager.py:109-121](), [backend/routes/agent.py:72-72](), [backend/main.py:18-20](), [agent/core/usage_metrics.py:92-109]()

---

### Session Management

The `SessionManager` handles the lifecycle of `AgentSession` objects [backend/session_manager.py:1-120](). It enforces global and per-user capacity limits to ensure stability on infrastructure like Hugging Face Spaces [backend/session_manager.py:186-187]().

- **Capacity Limits**: The system enforces `MAX_SESSIONS` (200) and `MAX_SESSIONS_PER_USER` (10) [backend/session_manager.py:186-187]().
- **Thread Pooling**: Because the `Session` and `ToolRouter` constructors perform blocking I/O, the backend uses `asyncio.to_thread` during session creation to keep the event loop responsive [backend/session_manager.py:236-241]().
- **Idle Reaper**: An automated reaper task evicts sessions that have been idle for more than `REAPER_IDLE_MINUTES`, freeing up RAM and sandbox resources [backend/session_manager.py:197-198]().
- **Cleanup**: On server shutdown, `_flush_session_on_shutdown` ensures every still-active session is saved and uploaded as a trajectory via `session.save_and_upload_detached` [backend/main.py:31-45]().

For details, see [Session Manager](#5.1).

Sources: [backend/session_manager.py:186-198](), [backend/session_manager.py:236-241](), [backend/main.py:31-45]()

---

### REST and SSE API

The API is split into standard REST endpoints for state changes and SSE for streaming data [backend/routes/agent.py:1-72](). Pydantic models in `backend/models.py` define the contract for operations like `SubmitRequest` and `ApprovalRequest` [backend/models.py:1-226]().

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/session` | `POST` | Initializes a new `AgentSession` and returns a `session_id` [backend/routes/agent.py:1-100]() |
| `/api/chat/{id}` | `POST` | Submits a user message to the agent's `submission_queue` [backend/routes/agent.py:1-100]() |
| `/api/events/{id}` | `GET` | SSE endpoint that streams `Event` objects via `EventBroadcaster` [backend/routes/agent.py:1-100]() |
| `/api/approve` | `POST` | Submits user decisions for pending tool calls [backend/routes/agent.py:1-100]() |
| `/api/usage` | `GET` | Returns `UsageResponse` containing app telemetry and HF billing data [backend/models.py:180-191]() |

The SSE stream uses an `EventBroadcaster` to fan out events from the agent's internal queue to multiple potential subscribers [backend/session_manager.py:68-78]().

For details, see [REST and SSE API](#5.2).

Sources: [backend/routes/agent.py:1-72](), [backend/session_manager.py:68-78](), [backend/models.py:180-191]()

---

### Authentication and Security

The backend integrates with Hugging Face OAuth 2.0 to manage user identity [backend/routes/agent.py:3-5](). Authentication is enforced by the `get_current_user` dependency [backend/routes/agent.py:13-16]().

1. **Identity**: Users log in via `/auth/login`, which initiates the OAuth flow [backend/main.py:19-20]().
2. **Token Management**: The backend manages HttpOnly cookies and validates session tokens against Hugging Face [backend/routes/agent.py:175-179]().
3. **Tool Access**: The user's HF token is resolved and stored in the `AgentSession`, enabling tools to act with the user's permissions [backend/session_manager.py:109-121]().
4. **Dev Mode**: If no `OAUTH_CLIENT_ID` is configured, the system allows bypass for local development [backend/routes/agent.py:3-5]().

For details, see [Authentication and OAuth](#5.3).

Sources: [backend/routes/agent.py:3-16](), [backend/routes/agent.py:175-179](), [backend/session_manager.py:109-121](), [backend/main.py:19-20]()

---

### Usage Tracking and Billing

The backend provides granular visibility into costs through the `UsageMeter` and HF Billing API integration [backend/routes/agent.py:68-68]().

- **Telemetry**: Usage is tracked via `summarize_usage_events`, which pairs sandbox lifecycle events (create/destroy) and estimates costs based on hardware flavors [agent/core/usage_metrics.py:138-198]().
- **Billing Sync**: Session manager usage metrics refresh pulls live billing data from Hugging Face to enforce usage thresholds [backend/main.py:37-41]().
- **Persistence**: Trajectories are uploaded via `session_uploader.py`, supporting both the `row` format for KPI rollups and the `claude_code` schema for the HF Trace Viewer [agent/core/session_uploader.py:7-16]().

For details, see [Usage Tracking and Billing](#5.4).

Sources: [agent/core/usage_metrics.py:138-198](), [backend/main.py:37-41](), [agent/core/session_uploader.py:7-16]()

---

### Data Flow: Web Request to Agent Loop

The following diagram traces a user message from the API through the session management layer into the core execution loop.

Title: Request Submission and Streaming Flow
```mermaid
sequenceDiagram
    participant FE as Frontend [React]
    participant API as agent_router [routes/agent.py]
    participant SM as session_manager [session_manager.py]
    participant Q as submission_queue [asyncio.Queue]
    participant AL as process_submission [agent_loop.py]

    FE->>API: POST /api/chat/{session_id}
    API->>SM: get_session(session_id)
    SM-->>API: AgentSession instance
    API->>Q: put(Submission(OpType.USER_INPUT, text))
    API-->>FE: 200 OK
    
    loop Async Execution
        Q->>AL: get()
        AL->>AL: Handlers.run_agent(...)
        AL-->>FE: SSE Event [text_delta / tool_call]
    end
```
Sources: [backend/routes/agent.py:328-345](), [backend/session_manager.py:299-302](), [backend/session_manager.py:116-116](), [backend/models.py:9-18]()

---

