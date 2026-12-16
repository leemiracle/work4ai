<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · extra page Server REST API Reference · fetched 2026-11-19 -->

# Server REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NATIVE_INPUT_DELIVERY_DIAGNOSTICS.md](docs/NATIVE_INPUT_DELIVERY_DIAGNOSTICS.md)
- [docs/session-compaction.md](docs/session-compaction.md)
- [omnigent/db/db_models.py](omnigent/db/db_models.py)
- [omnigent/native/input_diagnostics.py](omnigent/native/input_diagnostics.py)
- [omnigent/runtime/pending_inputs.py](omnigent/runtime/pending_inputs.py)
- [omnigent/server/API.md](omnigent/server/API.md)
- [omnigent/server/app.py](omnigent/server/app.py)
- [omnigent/server/routes/_host_launch.py](omnigent/server/routes/_host_launch.py)
- [omnigent/server/routes/_sessions/common.py](omnigent/server/routes/_sessions/common.py)
- [omnigent/server/routes/_sessions/helpers.py](omnigent/server/routes/_sessions/helpers.py)
- [omnigent/server/routes/_sessions/orchestration.py](omnigent/server/routes/_sessions/orchestration.py)
- [omnigent/server/routes/imports.py](omnigent/server/routes/imports.py)
- [omnigent/server/routes/scheduled_tasks.py](omnigent/server/routes/scheduled_tasks.py)
- [omnigent/server/routes/sessions/__init__.py](omnigent/server/routes/sessions/__init__.py)
- [omnigent/server/routes/sessions/routes_core.py](omnigent/server/routes/sessions/routes_core.py)
- [omnigent/server/routes/sessions/routes_events.py](omnigent/server/routes/sessions/routes_events.py)
- [omnigent/server/routes/sessions/routes_resources.py](omnigent/server/routes/sessions/routes_resources.py)
- [omnigent/server/scheduled/README.md](omnigent/server/scheduled/README.md)
- [omnigent/server/scheduled/dispatch_scheduler.py](omnigent/server/scheduled/dispatch_scheduler.py)
- [omnigent/server/scheduled/fire.py](omnigent/server/scheduled/fire.py)
- [omnigent/server/scheduled/schedule.py](omnigent/server/scheduled/schedule.py)
- [omnigent/server/schemas.py](omnigent/server/schemas.py)
- [omnigent/session_import/__init__.py](omnigent/session_import/__init__.py)
- [omnigent/session_import/local.py](omnigent/session_import/local.py)
- [omnigent/session_import/models.py](omnigent/session_import/models.py)
- [omnigent/stores/conversation_store/__init__.py](omnigent/stores/conversation_store/__init__.py)
- [omnigent/stores/conversation_store/sqlalchemy_store.py](omnigent/stores/conversation_store/sqlalchemy_store.py)
- [omnigent/stores/scheduled_task_store/__init__.py](omnigent/stores/scheduled_task_store/__init__.py)
- [omnigent/stores/scheduled_task_store/dispatch.py](omnigent/stores/scheduled_task_store/dispatch.py)
- [omnigent/stores/scheduled_task_store/sqlalchemy_store.py](omnigent/stores/scheduled_task_store/sqlalchemy_store.py)
- [omnigent/tools/builtins/scheduled_tasks.py](omnigent/tools/builtins/scheduled_tasks.py)
- [openapi.json](openapi.json)
- [tests/cli/test_import.py](tests/cli/test_import.py)
- [tests/db/test_db_models.py](tests/db/test_db_models.py)
- [tests/e2e/test_chat_import_e2e.py](tests/e2e/test_chat_import_e2e.py)
- [tests/e2e_ui/sessions/test_import_sessions.py](tests/e2e_ui/sessions/test_import_sessions.py)
- [tests/native/test_input_diagnostics.py](tests/native/test_input_diagnostics.py)
- [tests/runner/test_failure_event_contract.py](tests/runner/test_failure_event_contract.py)
- [tests/runtime/test_pending_inputs.py](tests/runtime/test_pending_inputs.py)
- [tests/runtime/test_pending_shell_inputs.py](tests/runtime/test_pending_shell_inputs.py)
- [tests/server/integration/test_scheduled_tasks_routes.py](tests/server/integration/test_scheduled_tasks_routes.py)
- [tests/server/integration/test_scheduler_lifespan.py](tests/server/integration/test_scheduler_lifespan.py)
- [tests/server/integration/test_sessions_endpoints.py](tests/server/integration/test_sessions_endpoints.py)
- [tests/server/routes/test_host_launch.py](tests/server/routes/test_host_launch.py)
- [tests/server/routes/test_imports.py](tests/server/routes/test_imports.py)
- [tests/server/routes/test_native_input_diagnostics.py](tests/server/routes/test_native_input_diagnostics.py)
- [tests/server/routes/test_native_shell_inputs.py](tests/server/routes/test_native_shell_inputs.py)
- [tests/server/routes/test_session_resources.py](tests/server/routes/test_session_resources.py)
- [tests/server/routes/test_sessions_fork.py](tests/server/routes/test_sessions_fork.py)
- [tests/server/routes/test_shell_permission_gate.py](tests/server/routes/test_shell_permission_gate.py)
- [tests/server/scheduled/test_claimed_fire.py](tests/server/scheduled/test_claimed_fire.py)
- [tests/server/scheduled/test_dispatch_scheduler.py](tests/server/scheduled/test_dispatch_scheduler.py)
- [tests/server/scheduled/test_fire.py](tests/server/scheduled/test_fire.py)
- [tests/stores/test_conversation_store.py](tests/stores/test_conversation_store.py)
- [tests/stores/test_scheduled_task_store.py](tests/stores/test_scheduled_task_store.py)
- [tests/test_session_import.py](tests/test_session_import.py)
- [web/src/shell/ImportSessionsPanel.test.tsx](web/src/shell/ImportSessionsPanel.test.tsx)
- [web/src/shell/ImportSessionsPanel.tsx](web/src/shell/ImportSessionsPanel.tsx)

</details>



The Omnigent server (located in `omnigent/server/`) exposes a FastAPI application implementing a comprehensive REST API for interacting with agents, user sessions, conversations, files, resources, permissions, policies, comments, projects, imports, scheduled tasks, and managed hosts. This API powers the `ap-web` frontend, CLI tools, and client SDKs.

---

## Overview of the Server API Architecture

The server application is initialized in `omnigent/server/app.py` [omnigent/server/app.py:17-126](), delegating routing to domain-specific modules:
- **Core Sessions:** `omnigent/server/routes/sessions/routes_core.py` and `routes_events.py` handle lifecycle, events, streaming, and execution [omnigent/server/routes/sessions/routes_core.py:1-25](), [omnigent/server/routes/sessions/routes_events.py:1-20]().
- **Resources & Files:** Managed via session resource handlers and `FileStore` integrations [omnigent/server/app.py:126-143]().
- **Store Abstractions:** `ConversationStore`, `AgentStore`, `CommentStore`, `ProjectStore`, and `ScheduledTaskStore` decouple routing logic from SQLAlchemy models [omnigent/server/app.py:126-143]().
- **Authorization:** Enforced via `require_access` and `require_access_and_level` supporting read, edit, manage, and owner access levels [omnigent/server/routes/_auth_helpers.py:1-112](), [omnigent/server/auth.py:81-125]().

Sources: `omnigent/server/app.py`[], `omnigent/server/routes/_auth_helpers.py`[], `omnigent/server/routes/sessions/__init__.py`[]

---

## Agent & Project Management Endpoints

### Agent Endpoints (`/api/agents`)
Agents define the model, harness, tools, and system instructions for sessions.
- `GET /api/agents`: Lists all registered agent bundles via `AgentStore`. Returns paginated summaries including MCP servers and tool specs [openapi.json:51-160]().
- `POST /api/agents`: Uploads or registers a new agent specification bundle.
- `GET /api/agents/{id}`: Retrieves full details of a specific agent.
- `PATCH /api/agents/{id}`: Updates an agent's configuration (description, harness, instructions, model, MCP servers) [openapi.json:127-204]().
- `DELETE /api/agents/{id}`: Deletes a user-defined agent.

### Project Endpoints (`/v1/projects`)
Projects group related sessions via implicit labels (`omni_project`) [omnigent/stores/conversation_store/__init__.py:105-105]().
- `GET /v1/projects`: Lists workspace projects derived from session label metadata.
- `PATCH /v1/projects/{id}`: Renames or updates project groupings.

Sources: `openapi.json`[], `omnigent/stores/conversation_store/__init__.py`[]

---

## Session, Conversation & Event Endpoints

### Session Endpoints (`/v1/sessions`)
Sessions manage the active conversational and execution state bound to an agent [omnigent/server/routes/sessions/__init__.py:3-15]().
- `POST /v1/sessions`: Creates a new session, accepting `agent_id`, `initial_items`, `title`, and `labels` [tests/server/integration/test_sessions_endpoints.py:164-187](). Enforces the persist-before-forward invariant [omnigent/server/routes/sessions/__init__.py:10-14]().
- `GET /v1/sessions`: Lists sessions with cursor-based pagination and filtering options.
- `GET /v1/sessions/{id}`: Retrieves a session snapshot containing current status, usage metadata, and state variables.
- `PATCH /v1/sessions/{id}`: Updates metadata, title, or configuration overrides (such as reasoning effort and model overrides) [omnigent/server/routes/sessions/routes_core.py:1-25]().
- `DELETE /v1/sessions/{id}`: Archives or deletes a session and cleans up associated runner resources.
- `POST /v1/sessions/{id}/fork`: Forks an existing conversation from a specific point, resetting or carrying history based on labels [omnigent/server/routes/sessions/routes_core.py:1-25]().
- `POST /v1/sessions/{id}/switch-agent`: Switches the session's active agent in-place [omnigent/server/routes/sessions/routes_core.py:1-25]().

### Conversation & Event Endpoints
- `GET /v1/conversations/{id}/items`: Fetches paginated conversation items (messages, tool calls, tool outputs, reasoning deltas) using bounded statements [omnigent/server/app.py:126-143]().
- `POST /v1/sessions/{id}/events`: Submits a new user message, tool output, or interrupt event [omnigent/server/routes/sessions/routes_events.py:16-21](). Persists items locally before relaying to the runner over the WebSocket tunnel [omnigent/server/routes/sessions/__init__.py:10-14]().
- `GET /v1/sessions/{id}/stream`: Opens an SSE live event stream for real-time turn feedback [omnigent/server/routes/sessions/routes_events.py:16-21]().

Sources: `omnigent/server/routes/sessions/__init__.py`[], `omnigent/server/routes/sessions/routes_events.py`[], `omnigent/server/routes/sessions/routes_core.py`[]

---

## Natural Language to Code Entity Space: Session Event Dispatch

This diagram maps user interactions in Natural Language Space to the precise FastAPI routes, Pydantic schemas, database models, and runner relay mechanisms in Code Entity Space.

```mermaid
graph TD
  User["\"User Prompt / Chat Input\""] -- "POST /v1/sessions/{id}/events" --> Router["\"omnigent.server.routes.sessions.routes_events.create_sessions_router\""]
  Router -- "Validate Request Body" --> Schema["\"omnigent.server.schemas.SessionEventInput\""]
  Schema -- "Convert to Internal Entity" --> Entity["\"omnigent.entities.conversation.NewConversationItem\""]
  Entity -- "Persist to Database" --> Store["\"omnigent.stores.conversation_store.sqlalchemy_store.SqlAlchemyConversationStore.append_item\""]
  Store -- "SQLAlchemy Write" --> DB["\"omnigent.db.db_models.SqlConversationItem\""]
  Router -- "Relay Event to Runner" --> Relay["\"omnigent.server.routes._sessions.orchestration._dispatch_session_event_to_runner\""]
  Relay -- "WebSocket Tunnel (omnigent.runner.transports.ws_tunnel)" --> Runner["\"omnigent.runner.app.create_app\""]
```

Sources: `omnigent/server/routes/sessions/routes_events.py:1-30`[], `omnigent/server/schemas.py:1-30`[], `omnigent/stores/conversation_store/sqlalchemy_store.py:1-40`[], `omnigent/server/routes/_sessions/orchestration.py:1-196`[]

---

## Session Resources & Files Endpoints

Resources represent files, terminals, and environmental entities associated with a session workspace.
- `GET /v1/sessions/{id}/resources`: Lists unified session resources by merging local `FileStore` records with runner-hosted resource inventories [omnigent/server/routes/sessions/routes_resources.py:1-30]() [omnigent/server/routes/sessions/__init__.py:67-68]().
- `POST /v1/sessions/{id}/files`: Uploads files into the session's workspace directory using multipart forms.
- `GET /v1/sessions/{id}/files/{path}`: Downloads or streams the contents of a specific workspace file.
- `DELETE /v1/sessions/{id}/files/{path}`: Deletes a file from the session's workspace.

Sources: `omnigent/server/routes/sessions/__init__.py`[], `omnigent/server/app.py`[], `omnigent/server/routes/sessions/routes_resources.py`[]

---

## Natural Language to Code Entity Space: Session Resource Merging

This diagram illustrates how a high-level request for session resources bridges between API client calls, server resource handlers, file stores, and runner HTTP clients.

```mermaid
sequenceDiagram
  participant Client as "\"ap-web Frontend (web/src/lib/sessionsApi.ts)\""
  participant Server as "\"FastAPI Server (omnigent/server/routes/sessions/routes_resources.py)\""
  participant FStore as "\"SqlAlchemyFileStore (omnigent/stores/file_store/sqlalchemy_store.py)\""
  participant RClient as "\"Runner HTTP Client (omnigent/server/routes/_sessions/helpers._get_runner_client_for_resource_access)\""
  participant Runner as "\"Runner App (omnigent/runner/resource_routes.py)\""

  Client->>Server: "GET /v1/sessions/{id}/resources"
  Server->>Server: "require_access(session_id, LEVEL_READ)"
  par Fetch Local Files
    Server->>FStore: "list_files(session_id)"
    FStore-->>Server: "List[StoredFile]"
  and Fetch Runner Resources
    Server->>RClient: "resolve_runner_client(session_id)"
    RClient->>Runner: "GET /resources"
    Runner-->>RClient: "List[SessionResourceView]"
  end
  Server->>Server: "session_resource_view_to_dict()"
  Server-->>Client: "SessionResourcePaginatedList"
```

Sources: `omnigent/server/routes/sessions/__init__.py:67-68`[], `omnigent/server/app.py:126-143`[], `omnigent/server/routes/sessions/routes_resources.py:1-30`[], `omnigent/runner/resource_routes.py:1-30`[], `omnigent/server/routes/_sessions/helpers.py:1-191`[]

---

## Permissions, Elicitations & Policies Endpoints

Policies govern tool executions, cost budgets, and safety boundaries. When a policy emits an `ASK` verdict, an **Elicitation** is created.
- `GET /v1/sessions/{id}/permissions`: Retrieves active session permission rules and trust levels [omnigent/server/routes/sessions/__init__.py:1-188]().
- `POST /v1/sessions/{id}/elicitations/{eid}/resolve`: Submits a human approval decision (allow/deny) for a parked elicitation request [omnigent/server/routes/_sessions/orchestration.py:1-196]().
- `GET /v1/sessions/{id}/policies`: Inspects evaluated guardrail policies and phase constraints [omnigent/server/app.py:100-113]().
- `POST /v1/sessions/{id}/policies`: Adds a new policy to a session.
- `DELETE /v1/sessions/{id}/policies/{policy_id}`: Removes a policy from a session.

Sources: `omnigent/server/routes/_sessions/orchestration.py`[], `omnigent/server/routes/sessions/__init__.py`[], `omnigent/server/app.py`[]

---

## Comments & Collaboration Endpoints

Collaborative annotations let users and agents anchor notes to specific file ranges or lines.
- `POST /v1/sessions/{id}/comments`: Adds a new comment anchored to a file path and character range (`start_index`, `end_index`, `anchor_content`) [openapi.json:4-49]().
- `GET /v1/sessions/{id}/comments`: Lists all comments associated with the session workspace.
- `DELETE /v1/sessions/{id}/comments/{comment_id}`: Removes an existing comment.
- `PATCH /v1/sessions/{id}/comments/{comment_id}`: Updates an existing comment.

Sources: `openapi.json`[], `omnigent/server/app.py`[], `omnigent/server/routes/comments.py`[]

---

## Scheduled Tasks Endpoints

Scheduled tasks execute agent flows on cron schedules or RRules.
- `POST /v1/scheduled-tasks`: Creates a recurring task bound to an agent and prompt [omnigent/server/app.py:110-143]().
- `GET /v1/scheduled-tasks`: Lists all registered scheduled tasks and their run states.
- `PATCH /v1/scheduled-tasks/{id}`: Modifies schedule expressions or enables/disables execution.
- `DELETE /v1/scheduled-tasks/{id}`: Deletes a scheduled task.

Sources: `omnigent/server/app.py`[], `omnigent/stores/scheduled_task_store/__init__.py`[], `omnigent/server/routes/scheduled_tasks.py`[]

---

## Hosts & Imports Endpoints

- `GET /v1/hosts`: Manages registered remote host daemons and managed sandbox pools [omnigent/server/app.py:113-119]().
- `POST /v1/imports`: Imports external CLI coding agent sessions (such as Claude Code or legacy logs) into Omnigent conversation formats [omnigent/server/app.py:106]().
- `GET /v1/imports/{id}`: Retrieves details of a specific import job.
- `DELETE /v1/imports/{id}`: Deletes an import job.

Sources: `omnigent/server/app.py`[], `omnigent/server/host_registry.py`[], `omnigent/server/routes/imports.py`[]

---

