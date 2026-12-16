<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · page 13 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/terminal-lifecycle-diagnostics.md](docs/terminal-lifecycle-diagnostics.md)
- [omnigent/_startup_events.py](omnigent/_startup_events.py)
- [omnigent/cli.py](omnigent/cli.py)
- [omnigent/cli_native.py](omnigent/cli_native.py)
- [omnigent/conversation_browser.py](omnigent/conversation_browser.py)
- [omnigent/db/db_models.py](omnigent/db/db_models.py)
- [omnigent/harnesses/claude_native/__init__.py](omnigent/harnesses/claude_native/__init__.py)
- [omnigent/harnesses/claude_native/bridge.py](omnigent/harnesses/claude_native/bridge.py)
- [omnigent/harnesses/claude_native/delivery_diagnostics.py](omnigent/harnesses/claude_native/delivery_diagnostics.py)
- [omnigent/harnesses/claude_native/forwarder.py](omnigent/harnesses/claude_native/forwarder.py)
- [omnigent/harnesses/claude_native/status.py](omnigent/harnesses/claude_native/status.py)
- [omnigent/harnesses/codex_native/stderr_diagnostics.py](omnigent/harnesses/codex_native/stderr_diagnostics.py)
- [omnigent/harnesses/diagnostics.py](omnigent/harnesses/diagnostics.py)
- [omnigent/host/_daemon_entry.py](omnigent/host/_daemon_entry.py)
- [omnigent/host/daemon_lifecycle.py](omnigent/host/daemon_lifecycle.py)
- [omnigent/inner/claude_native_executor.py](omnigent/inner/claude_native_executor.py)
- [omnigent/server/app.py](omnigent/server/app.py)
- [omnigent/server/routes/_sessions/common.py](omnigent/server/routes/_sessions/common.py)
- [omnigent/server/routes/_sessions/helpers.py](omnigent/server/routes/_sessions/helpers.py)
- [omnigent/server/routes/_sessions/orchestration.py](omnigent/server/routes/_sessions/orchestration.py)
- [omnigent/server/routes/sessions/__init__.py](omnigent/server/routes/sessions/__init__.py)
- [omnigent/server/routes/sessions/routes_core.py](omnigent/server/routes/sessions/routes_core.py)
- [omnigent/server/routes/sessions/routes_events.py](omnigent/server/routes/sessions/routes_events.py)
- [omnigent/server/schemas.py](omnigent/server/schemas.py)
- [omnigent/stores/conversation_store/__init__.py](omnigent/stores/conversation_store/__init__.py)
- [omnigent/stores/conversation_store/sqlalchemy_store.py](omnigent/stores/conversation_store/sqlalchemy_store.py)
- [openapi.json](openapi.json)
- [tests/cli/test_backend.py](tests/cli/test_backend.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/db/test_db_models.py](tests/db/test_db_models.py)
- [tests/e2e/omnigent/test_host_no_open.py](tests/e2e/omnigent/test_host_no_open.py)
- [tests/e2e/test_codex_native_runtime_diagnostics_e2e.py](tests/e2e/test_codex_native_runtime_diagnostics_e2e.py)
- [tests/e2e_ui/chat/test_codex_early_tui_startup_error.py](tests/e2e_ui/chat/test_codex_early_tui_startup_error.py)
- [tests/e2e_ui/messages/test_native_claude_peer_message_label.py](tests/e2e_ui/messages/test_native_claude_peer_message_label.py)
- [tests/harnesses/claude_native/forwarder/test_failure_telemetry.py](tests/harnesses/claude_native/forwarder/test_failure_telemetry.py)
- [tests/harnesses/claude_native/forwarder/test_settlement.py](tests/harnesses/claude_native/forwarder/test_settlement.py)
- [tests/harnesses/claude_native/forwarder/test_transcript_cursors.py](tests/harnesses/claude_native/forwarder/test_transcript_cursors.py)
- [tests/harnesses/claude_native/test_claude_native_bridge.py](tests/harnesses/claude_native/test_claude_native_bridge.py)
- [tests/harnesses/claude_native/test_claude_native_delivery_logging.py](tests/harnesses/claude_native/test_claude_native_delivery_logging.py)
- [tests/harnesses/claude_native/test_claude_native_shell_mode_draft.py](tests/harnesses/claude_native/test_claude_native_shell_mode_draft.py)
- [tests/harnesses/claude_native/test_claude_native_slow_ready.py](tests/harnesses/claude_native/test_claude_native_slow_ready.py)
- [tests/harnesses/claude_native/test_claude_native_status.py](tests/harnesses/claude_native/test_claude_native_status.py)
- [tests/harnesses/claude_native/test_input_guard_diagnostics.py](tests/harnesses/claude_native/test_input_guard_diagnostics.py)
- [tests/host/test_cli_host.py](tests/host/test_cli_host.py)
- [tests/host/test_daemon_lifecycle.py](tests/host/test_daemon_lifecycle.py)
- [tests/inner/test_claude_native_executor.py](tests/inner/test_claude_native_executor.py)
- [tests/runner/test_codex_startup_telemetry.py](tests/runner/test_codex_startup_telemetry.py)
- [tests/runner/test_native_terminal_interactive.py](tests/runner/test_native_terminal_interactive.py)
- [tests/server/integration/test_sessions_endpoints.py](tests/server/integration/test_sessions_endpoints.py)
- [tests/server/routes/test_sessions_fork.py](tests/server/routes/test_sessions_fork.py)
- [tests/stores/test_conversation_store.py](tests/stores/test_conversation_store.py)
- [tests/test_conversation_browser.py](tests/test_conversation_browser.py)
- [tests/test_harness_diagnostics.py](tests/test_harness_diagnostics.py)
- [tests/test_startup_events.py](tests/test_startup_events.py)
- [web/electron/src/deepLink.js](web/electron/src/deepLink.js)
- [web/electron/test/deepLink.test.js](web/electron/test/deepLink.test.js)

</details>



## Purpose and scope

This glossary defines the requested Omnigent terms and connects concepts to code entities where the supplied excerpts support a line-level pointer. It distinguishes directly evidenced behavior from terms for which the excerpts identify only a name or subsystem; for the latter, it avoids inferring implementation details. [omnigent/server/routes/_sessions/orchestration.py:34-52](); [omnigent/server/routes/_sessions/helpers.py:1-6]()

Sources: [omnigent/server/routes/_sessions/orchestration.py:34-52](); [omnigent/server/routes/_sessions/helpers.py:1-6]()

## Core concepts and data model

### Agent and specification terms

- **Agent** — An entity associated with a session and a configuration bundle. Session orchestration imports `Agent` and includes helpers for validating the session’s agent; the OpenAPI schema exposes agent fields such as name, harness, model, instructions, and MCP servers. [omnigent/server/routes/_sessions/orchestration.py:34-45](); [omnigent/server/routes/_session_create_validation.py:178-181](); [openapi.json:51-125]()

- **AgentSpec** — The named agent-spec concept in the repository’s specification layer. The supplied excerpts do not include its definition or parser, so they do not establish its complete shape or parsing behavior.

- **ExecutorSpec** — A requested specification term, but its definition and use are not present in the supplied excerpts.

- **ToolSpec** — A requested specification term, but its definition and use are not present in the supplied excerpts.

- **PolicySpec** — A requested specification term, but its definition and use are not present in the supplied excerpts.

- **OSEnvSpec** — A requested specification term, but its definition and use are not present in the supplied excerpts.

- **Skill** — A named capability surfaced in session routes: the session orchestration module imports skill-slash-command handling, and tests import `SkillSpec` and `format_skill_meta_text`. The excerpts do not show the skill schema or loading lifecycle. [omnigent/server/routes/_sessions/orchestration.py:183-192](); [tests/server/integration/test_sessions_endpoints.py:49-56]()

- **MCP (Model Context Protocol)** — The codebase’s external-tool integration vocabulary. Session orchestration imports MCP selection revision handling and runner MCP execution identifiers; the server application also wires an MCP gateway and server MCP pool. The excerpts do not specify the full MCP transport or tool-discovery flow. [omnigent/server/routes/_sessions/orchestration.py:71-73](); [omnigent/server/routes/_sessions/orchestration.py:95-101](); [omnigent/server/app.py:108-110]()

- **CEL Policy** — A requested policy term. The supplied excerpts show policy-engine and policy-type imports, but do not show a CEL policy class, evaluator, or evaluation flow. [omnigent/server/routes/_sessions/orchestration.py:90-94](); [omnigent/server/routes/_sessions/orchestration.py:128-129]()

Sources: [omnigent/server/routes/_sessions/orchestration.py:34-52](); [omnigent/server/routes/_sessions/orchestration.py:71-73](); [omnigent/server/routes/_sessions/orchestration.py:90-101](); [omnigent/server/routes/_sessions/orchestration.py:118-129](); [omnigent/server/app.py:108-110](); [openapi.json:51-125](); [tests/server/integration/test_sessions_endpoints.py:49-56]()

### Session and conversation

- **Session** — The server-facing unit used for agent work and live interaction. Session routes expose creation, listing, retrieval, update, and fork operations; event routes handle events, streaming, and deletion. [omnigent/server/routes/sessions/routes_core.py:1-1](); [omnigent/server/routes/sessions/routes_events.py:1-1]()

- **Conversation** — The interaction record associated with session activity. Session route modules use `Conversation` and `ConversationItem`; the SQLAlchemy conversation store imports their entity types and SQL models, establishing the persistence boundary. [omnigent/server/routes/_sessions/orchestration.py:34-45](); [omnigent/stores/conversation_store/sqlalchemy_store.py:37-53](); [omnigent/stores/conversation_store/sqlalchemy_store.py:83-90]()

- **Fork** — A session operation exposed by the core session routes. The route module describes its responsibilities as “create, list, get, update, fork”; the excerpts do not expose the fork algorithm or its exact history-copy rules. [omnigent/server/routes/sessions/routes_core.py:1-1]()

- **Project** — A persisted data concept represented by `SqlProject` in the database model imports and by project-related label constants in the conversation store. These excerpts establish a database/store association, but not the full project lifecycle. [omnigent/stores/conversation_store/sqlalchemy_store.py:37-53](); [omnigent/stores/conversation_store/sqlalchemy_store.py:94-117]()

- **Scheduled Task** — A server subsystem represented by `ScheduledTaskScheduler`, `PersistentTaskScheduler`, and scheduled-task dispatch hooks. The server application imports the scheduler and its configuration; the excerpt does not detail how a task is triggered or executed. [omnigent/server/app.py:153-158]()

Sources: [omnigent/server/routes/sessions/routes_core.py:1-1](); [omnigent/server/routes/sessions/routes_events.py:1-1](); [omnigent/server/routes/_sessions/orchestration.py:34-45](); [omnigent/stores/conversation_store/sqlalchemy_store.py:37-53](); [omnigent/stores/conversation_store/sqlalchemy_store.py:83-117](); [omnigent/server/app.py:153-158]()

## Execution and transport

### Harness, Runner, and Host

- **Harness** — An execution integration associated with an agent or session. The session code imports harness availability states, native coding-agent lookup, and harness-specific elicitation registries; the server also imports `HarnessProcessManager`. The excerpts establish the harness as a distinct runtime component but do not include its full lifecycle. [omnigent/server/routes/_sessions/orchestration.py:53-57](); [omnigent/server/routes/_sessions/orchestration.py:84-89](); [omnigent/server/app.py:79-80]()

- **Runner** — A runtime component addressed through `RunnerRouter` and the runner session-init protocol. Session orchestration imports both, along with runner MCP execution identifiers; the server application installs runner routing and WebSocket-related runtime components. [omnigent/server/routes/_sessions/orchestration.py:95-109](); [omnigent/server/app.py:71-78]()

- **Host Daemon** — A host-side process lifecycle concept. The CLI imports `DAEMON_CONFIG_SIG_ENV_VAR`, `HostDaemonRecord`, daemon-record paths, and daemon lookup and write helpers from `omnigent.host.daemon_lifecycle`. The excerpts do not include the daemon’s connection loop. [omnigent/cli.py:71-96]()

- **Managed Host** — A host used by managed sandbox launch flows. Session orchestration imports `ManagedHostLaunch`, `ManagedLaunchTracker`, and `ManagedSandboxDeployment`; the server application imports `ManagedSandboxDeployment` and `ManagedSandboxReaper`. [omnigent/server/routes/_sessions/orchestration.py:157-168](); [omnigent/server/app.py:106-107]()

- **Sandbox Provider** — A provider concept exposed through the CLI’s `available_providers` import from `omnigent.onboarding.sandboxes`. The supplied excerpts do not show provider definitions, registration, or provisioning behavior. [omnigent/cli.py:109-112]()

- **Zygote** — A requested term associated with runner prewarming. The supplied excerpts do not show a zygote implementation or establish its lifecycle, so no further behavior is asserted here.

Sources: [omnigent/cli.py:71-96](); [omnigent/cli.py:109-112](); [omnigent/server/routes/_sessions/orchestration.py:53-57](); [omnigent/server/routes/_sessions/orchestration.py:84-109](); [omnigent/server/routes/_sessions/orchestration.py:157-168](); [omnigent/server/app.py:71-80](); [omnigent/server/app.py:106-107]()

### Host, runner, and event protocols

- **ACP (Agent Control Protocol)** — A requested protocol term. The supplied excerpts do not include ACP executor definitions or wire-format handling; they therefore do not establish how ACP relates to other transports.

- **SSE (Server-Sent Events)** — A streaming response mechanism named in the session-route implementation: the session helpers describe SSE item builders and publishers, and the event routes import `StreamingResponse`. The excerpts do not provide the complete event framing or client contract. [omnigent/server/routes/_sessions/helpers.py:1-6](); [omnigent/server/routes/sessions/routes_events.py:15-24]()

- **Host tunnel** — Not defined in detail in the supplied excerpts. The server application imports `create_runner_tunnel_router`, and the session routes use runner WebSocket tunnel registry and frame types; these pointers should not be taken as evidence of the host tunnel protocol itself. [omnigent/server/app.py:127-133](); [omnigent/server/routes/_sessions/orchestration.py:109-109]()

Sources: [omnigent/server/routes/_sessions/helpers.py:1-6](); [omnigent/server/routes/sessions/routes_events.py:15-24](); [omnigent/server/app.py:127-133](); [omnigent/server/routes/_sessions/orchestration.py:109-109]()

### Egress, elicitation, and routing

- **Egress Proxy** — A requested sandbox-networking term. Its implementation and enforcement behavior are not present in the supplied excerpts.

- **Elicitation** — A request for user input or approval represented in the session runtime. Session orchestration imports `ElicitationRequest`, approval-event construction, and timeout resolution; the server maintains registries for harness-owned, parked, and pre-resolved elicitations. [omnigent/server/routes/_sessions/orchestration.py:90-94](); [omnigent/server/routes/_sessions/orchestration.py:118-121](); [omnigent/server/routes/_sessions/orchestration.py:131-138]()

- **Smart Routing** — A requested routing term. The supplied excerpts show `RunnerRouter` and session subagent-routing helpers, but do not include the smart-routing implementation or establish that these mechanisms are synonymous. [omnigent/server/routes/_sessions/orchestration.py:101-108]()

Sources: [omnigent/server/routes/_sessions/orchestration.py:90-94](); [omnigent/server/routes/_sessions/orchestration.py:101-108](); [omnigent/server/routes/_sessions/orchestration.py:118-138]()

## Workspace and native-harness terms

- **Worktree** — A workspace concept used during session creation and host selection. Session helpers import `CreatedWorktree` and validate an existing host workspace; the supplied excerpt does not show Git worktree creation or cleanup behavior. [omnigent/server/routes/_sessions/helpers.py:140-146]()

- **Bridge Directory** — A filesystem rendezvous directory used by the native Claude integration. `bridge.py` describes two cooperating processes—the Claude terminal and an Omnigent harness turn—and identifies the bridge directory as their shared rendezvous point. It also describes an MCP stdio server and a tmux send-keys path; the runner publishes pane socket and target information in `tmux.json`. [omnigent/harnesses/claude_native/bridge.py:8-25]()

- **Forwarder** — A background component that forwards native Claude transcript and related events. `forwarder.py` identifies itself as background transcript forwarding and imports bridge readers, a `RunnerEventDispatcher`, and session-event batch encoding. The excerpt establishes its inputs and integration points, not the entire delivery algorithm. [omnigent/harnesses/claude_native/forwarder.py:1-2](); [omnigent/harnesses/claude_native/forwarder.py:25-54](); [omnigent/harnesses/claude_native/forwarder.py:75-80]()

Sources: [omnigent/server/routes/_sessions/helpers.py:140-146](); [omnigent/harnesses/claude_native/bridge.py:8-25](); [omnigent/harnesses/claude_native/forwarder.py:1-2](); [omnigent/harnesses/claude_native/forwarder.py:25-54](); [omnigent/harnesses/claude_native/forwarder.py:75-80]()

## Tools, terminal interaction, and streaming

- **REPL (Read-Eval-Print Loop)** — A requested interactive-terminal term. The supplied excerpts do not include the REPL implementation or establish its event loop.

- **BlockStream** — A requested Python-client SDK term. The supplied excerpts do not include the SDK implementation or define its block model.

- **Harness Bench** — A requested conformance-suite term. The supplied excerpts do not include its test suite or runner.

Sources: No supplied excerpt contains a line-level definition for these terms.

## Memory and developer-workflow terms

- **Hindsight** — A requested memory-related term. The supplied excerpts do not show its tool, storage model, or data flow.

- **Nessie** — A requested codebase-specific term. The supplied excerpts do not identify its implementation or semantics.

- **repro-agent** — A requested developer-agent term. Its implementation is not included in the supplied excerpts.

- **resolve-agent** — A requested developer-agent term. Its implementation is not included in the supplied excerpts.

- **Config Signature** — The CLI imports `server_config_signature` from `omnigent.host.local_server` and `DAEMON_CONFIG_SIG_ENV_VAR` from `omnigent.host.daemon_lifecycle`. These names establish that configuration signatures are used in local-server and daemon lifecycle code, but the excerpts do not define signature inputs or invalidation semantics. [omnigent/cli.py:71-96](); [omnigent/cli.py:97-108]()

Sources: [omnigent/cli.py:71-108]()

## System relationships

### Natural-language actions mapped to execution entities

The diagram maps “create a session,” “send an event,” and “stream events” to visible session-route and runtime entities. It shows code-level associations only; it does not imply unshown internal call order. [omnigent/server/routes/sessions/routes_core.py:1-1](); [omnigent/server/routes/sessions/routes_events.py:1-24](); [omnigent/server/routes/_sessions/orchestration.py:101-109]()

**Diagram: Session actions and code entities**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    CreateSession["Create a session"]
    SendEvent["Send a session event"]
    StreamEvents["Stream session events"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    RoutesCore["routes_core.py"]
    RoutesEvents["routes_events.py"]
    Conversation["Conversation"]
    RunnerRouter["RunnerRouter"]
    TunnelRegistry["TunnelRegistry"]
    StreamingResponse["StreamingResponse"]
  end

  CreateSession --> RoutesCore
  RoutesCore --> Conversation
  SendEvent --> RoutesEvents
  RoutesEvents --> RunnerRouter
  RunnerRouter --> TunnelRegistry
  StreamEvents --> StreamingResponse
```

Sources: [omnigent/server/routes/sessions/routes_core.py:1-1](); [omnigent/server/routes/sessions/routes_events.py:1-24](); [omnigent/server/routes/_sessions/orchestration.py:34-45](); [omnigent/server/routes/_sessions/orchestration.py:101-109]()

### Natural-language native-terminal actions mapped to bridge entities

This diagram maps native-terminal input and transcript forwarding to the identifiers explicitly described by the Claude bridge and forwarder modules. The diagram summarizes those relationships without asserting additional transport details. [omnigent/harnesses/claude_native/bridge.py:8-25](); [omnigent/harnesses/claude_native/forwarder.py:25-54](); [omnigent/harnesses/claude_native/forwarder.py:75-80]()

**Diagram: Native Claude bridge and forwarding**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    UserInput["Deliver web UI input to terminal"]
    ShareTools["Expose Omnigent tools"]
    ForwardTranscript["Forward transcript activity"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    BridgeDir["bridge_dir"]
    TmuxJson["tmux.json"]
    InjectMessage["inject_user_message"]
    ServeMcp["serve-mcp"]
    ReadTranscript["read_transcript_items_from_offset"]
    RunnerEventDispatcher["RunnerEventDispatcher"]
    EncodeBatch["encode_session_event_batch"]
  end

  UserInput --> BridgeDir
  BridgeDir --> TmuxJson
  TmuxJson --> InjectMessage
  ShareTools --> ServeMcp
  ForwardTranscript --> ReadTranscript
  ReadTranscript --> RunnerEventDispatcher
  RunnerEventDispatcher --> EncodeBatch
```

Sources: [omnigent/harnesses/claude_native/bridge.py:8-25](); [omnigent/harnesses/claude_native/bridge.py:125-128](); [omnigent/harnesses/claude_native/forwarder.py:25-54](); [omnigent/harnesses/claude_native/forwarder.py:75-80]()

## Quick reference

| Term | Code pointer or evidence |
|---|---|
| `Agent` | Session orchestration imports `Agent`; agent fields are represented in the OpenAPI schema. [omnigent/server/routes/_sessions/orchestration.py:34-45](); [openapi.json:51-125]() |
| `Conversation` | Entity and SQLAlchemy conversation-store model imports. [omnigent/server/routes/_sessions/orchestration.py:34-45](); [omnigent/stores/conversation_store/sqlalchemy_store.py:37-53]() |
| `Harness` | Harness availability and process-manager references. [omnigent/server/routes/_sessions/orchestration.py:53-57](); [omnigent/server/app.py:79-80]() |
| `Runner` | `RunnerRouter` and runner session-init references. [omnigent/server/routes/_sessions/orchestration.py:95-109]() |
| `Host Daemon` | Daemon lifecycle imports in the CLI. [omnigent/cli.py:71-96]() |
| `MCP` | MCP selection and runner execution references. [omnigent/server/routes/_sessions/orchestration.py:71-73](); [omnigent/server/routes/_sessions/orchestration.py:95-101]() |
| `Elicitation` | Request, approval, timeout, and registry references. [omnigent/server/routes/_sessions/orchestration.py:90-94](); [omnigent/server/routes/_sessions/orchestration.py:118-138]() |
| `Bridge Directory` | Native Claude bridge rendezvous description. [omnigent/harnesses/claude_native/bridge.py:8-25]() |
| `Forwarder` | Native transcript-forwarding module and event-dispatch imports. [omnigent/harnesses/claude_native/forwarder.py:1-2](); [omnigent/harnesses/claude_native/forwarder.py:75-80]() |
| `SSE` | Session event routes import `StreamingResponse`; helper module describes SSE builders and publishers. [omnigent/server/routes/sessions/routes_events.py:15-24](); [omnigent/server/routes/_sessions/helpers.py:1-6]() |
| `Project` | `SqlProject` and project-label references in the conversation store. [omnigent/stores/conversation_store/sqlalchemy_store.py:37-53](); [omnigent/stores/conversation_store/sqlalchemy_store.py:94-117]() |
| `Scheduled Task` | Server scheduler and persistent dispatch scheduler imports. [omnigent/server/app.py:153-158]() |
| `Config Signature` | `server_config_signature` and `DAEMON_CONFIG_SIG_ENV_VAR` imports. [omnigent/cli.py:71-108]() |

Sources: [omnigent/cli.py:71-108](); [omnigent/harnesses/claude_native/bridge.py:8-25](); [omnigent/harnesses/claude_native/forwarder.py:1-2](); [omnigent/harnesses/claude_native/forwarder.py:75-80](); [omnigent/server/app.py:79-80](); [omnigent/server/app.py:153-158](); [omnigent/server/routes/_sessions/orchestration.py:34-138](); [omnigent/server/routes/sessions/routes_events.py:15-24](); [omnigent/stores/conversation_store/sqlalchemy_store.py:37-117](); [openapi.json:51-125]()

## Notes on evidence and further navigation

The supplied excerpts do not include line-level definitions for several requested terms, including `AgentSpec`, `ExecutorSpec`, `ToolSpec`, `PolicySpec`, `OSEnvSpec`, ACP, Egress Proxy, Smart Routing, Zygote, REPL, BlockStream, Harness Bench, Hindsight, Nessie, `repro-agent`, and `resolve-agent`. Their entries therefore identify the evidence gap rather than asserting implementation details. Sources for the definitions that are supported are listed with the corresponding entries above. [omnigent/server/routes/_sessions/orchestration.py:101-109](); [omnigent/cli.py:71-108]()

Sources: [omnigent/server/routes/_sessions/orchestration.py:101-109](); [omnigent/cli.py:71-108]()