<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 12 LocalAI Studio (Chats and Agents) · fetched 2026-11-19 -->

# LocalAI Studio (Chats and Agents)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/application/application.go](core/application/application.go)
- [core/application/config_file_watcher.go](core/application/config_file_watcher.go)
- [core/application/runtime_settings_branding_test.go](core/application/runtime_settings_branding_test.go)
- [core/application/startup.go](core/application/startup.go)
- [core/application/studio_service.go](core/application/studio_service.go)
- [core/application/watchdog.go](core/application/watchdog.go)
- [core/application/watchdog_test.go](core/application/watchdog_test.go)
- [core/cli/run.go](core/cli/run.go)
- [core/cli/run_removed_assistant_test.go](core/cli/run_removed_assistant_test.go)
- [core/config/application_config.go](core/config/application_config.go)
- [core/config/runtime_settings.go](core/config/runtime_settings.go)
- [core/config/runtime_settings_persist.go](core/config/runtime_settings_persist.go)
- [core/config/runtime_settings_persist_test.go](core/config/runtime_settings_persist_test.go)
- [core/config/runtime_settings_registry.go](core/config/runtime_settings_registry.go)
- [core/config/runtime_settings_removed_test.go](core/config/runtime_settings_removed_test.go)
- [core/http/app.go](core/http/app.go)
- [core/http/endpoints/localai/settings.go](core/http/endpoints/localai/settings.go)
- [core/http/endpoints/localai/settings_test.go](core/http/endpoints/localai/settings_test.go)
- [core/http/endpoints/studio/studio.go](core/http/endpoints/studio/studio.go)
- [core/http/routes/studio_files_test.go](core/http/routes/studio_files_test.go)
- [core/http/routes/ui.go](core/http/routes/ui.go)
- [core/services/studio/connectors_join_test.go](core/services/studio/connectors_join_test.go)
- [core/services/studio/connectors_language_test.go](core/services/studio/connectors_language_test.go)
- [core/services/studio/export_connectors_test.go](core/services/studio/export_connectors_test.go)
- [core/services/studio/files/managed_test.go](core/services/studio/files/managed_test.go)
- [core/services/studio/files/paths.go](core/services/studio/files/paths.go)
- [core/services/studio/providercalls_internal_test.go](core/services/studio/providercalls_internal_test.go)
- [core/services/studio/service.go](core/services/studio/service.go)
- [core/services/studio/session/access.go](core/services/studio/session/access.go)
- [core/services/studio/session/addonaccess.go](core/services/studio/session/addonaccess.go)
- [core/services/studio/session/chat.go](core/services/studio/session/chat.go)
- [core/services/studio/session/closeend_test.go](core/services/studio/session/closeend_test.go)
- [core/services/studio/session/export_test.go](core/services/studio/session/export_test.go)
- [core/services/studio/session/layout.go](core/services/studio/session/layout.go)
- [core/services/studio/session/layout_test.go](core/services/studio/session/layout_test.go)
- [core/services/studio/session/manager.go](core/services/studio/session/manager.go)
- [core/services/studio/session/productscope_test.go](core/services/studio/session/productscope_test.go)
- [core/services/studio/session/queue_test.go](core/services/studio/session/queue_test.go)
- [core/services/studio/session/sessiontest/harness.go](core/services/studio/session/sessiontest/harness.go)
- [core/services/studio/session/turncontext_test.go](core/services/studio/session/turncontext_test.go)
- [core/services/studio/sessionpolicy_test.go](core/services/studio/sessionpolicy_test.go)
- [docs/content/reference/cli-reference.md](docs/content/reference/cli-reference.md)
- [pkg/model/watchdog.go](pkg/model/watchdog.go)
- [pkg/model/watchdog_options.go](pkg/model/watchdog_options.go)
- [pkg/model/watchdog_test.go](pkg/model/watchdog_test.go)

</details>



LocalAI Studio is the server-side conversation, agent, and tool execution subsystem implemented in `core/services/studio/service.go` [core/services/studio/service.go:1-6](). Unlike stateless OpenAI-compatible endpoints (`/v1/chat/completions`), Studio manages persistent state, multi-turn execution loops, saved agent definitions, tool group authorizations, workspace files, and background event distribution. 

The Studio subsystem acts as the orchestrator binding model inference providers (`provider.Provider`), persistent state stores (`store.Store`), message buses (`Bus`), and dynamic tool registries (`builtins`) into a unified agentic platform [core/services/studio/service.go:71-128]().

---

## Studio Subsystem Component Architecture

```mermaid
graph TD
    subgraph "API Layer"
        API["Handlers /api/chats"]
    end

    subgraph "Studio Core Service"
        SVC["studio.Service core/services/studio/service.go"]
        STORE["store.Store (GORM/JSON)"]
        PROV["provider.Provider"]
        BUS["Bus / eventRing core/services/studio/eventreplay.go"]
        BUILTINS["builtins.Registry core/services/studio/localaigroups.go"]
    end

    subgraph "Specialized Services"
        AGENTS["agents.Store"]
        MCP["mcpconns.Service"]
        WORKSPACE["workspace.Manager"]
    end

    API --> SVC
    SVC --> STORE
    SVC --> PROV
    SVC --> BUS
    SVC --> BUILTINS
    SVC --> AGENTS
    SVC --> MCP
    SVC --> WORKSPACE
```
*Sources: `core/services/studio/service.go`, `core/services/studio/eventreplay.go`, `core/services/studio/localaigroups.go`*

---

## Natural Language to Code Entity Space: Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Chat Message / Agent Goal"]
    end

    subgraph "Code Entity Space"
        API["core/http/endpoints/studio.handleMessage"] --> SVC["core/services/studio.Service.Send"]
        SVC --> SM["core/services/studio/session.Manager"]
        SM --> PRV["core/services/studio/provider.Provider"]
        SM --> BLT["core/services/studio/builtins.Registry"]
    end

    NL --> API
```
*Sources: `core/services/studio/service.go`, `core/services/studio/session/manager.go`*

---

## 12.1 Chat Session Lifecycle and Events

Chat sessions maintain conversation turns, state claims, and event distribution across API consumers and cluster nodes. The `Service` manages chat creation, message submission, turn execution, and real-time Server-Sent Events (SSE) streaming [core/services/studio/eventreplay.go:94-124](). Events are indexed using run-scoped monotonic counters and buffered in an in-memory ring (`eventRing`) with a configurable expiration grace period (`ringGrace`) to support seamless reconnection and stream resume [core/services/studio/eventreplay.go:12-14]().

For details, see [Chat Session Lifecycle and Events](#12.1).

*Sources: `core/services/studio/eventreplay.go`, `core/services/studio/eventreplay_test.go`*

---

## 12.2 Studio Persistence and Stores

Studio persistence abstracts database operations through the `store.Store` interface, supporting both embedded JSON files (`store/json.go`) and GORM-backed relational databases (`store/gorm.go`) [core/services/studio/eventreplay_test.go:36-39](). This layer records conversation transcripts, message metadata, execution claims, loop states, and chat resumes following server restarts.

For details, see [Studio Persistence and Stores](#12.2).

*Sources: `core/services/studio/eventreplay_test.go`*

---

## 12.3 Tool Groups, Skills and the LocalAI Assistant

Tool management relies on the `builtins` registry, which categorizes tools into manageable groups such as the `localai_client` inference tools and the `localai_admin` instance-management tools [core/services/studio/localaigroups.go:17-35](). The LocalAI Assistant is an admin-scoped operational chat configured via `registerLocalAIGroups` that leverages built-in MCP tools and recipe skills to inspect and modify server state through natural language [core/services/studio/localaigroups.go:63-121](), [docs/content/features/localai-assistant.md:10-21]().

For details, see [Tool Groups, Skills and the LocalAI Assistant](#12.3).

*Sources: `core/services/studio/localaigroups.go`, `docs/content/features/localai-assistant.md`*

---

## 12.4 Client Inference Tools (localaitools)

The `localaitools` package exposes specialized inference capabilities—such as image generation, speech-to-text, text-to-speech, and face/voice verification—directly to chats as callable model tools [core/services/studio/localaigroups.go:53-61](). It coordinates media storage, attachment limits, and in-process versus HTTP transport layers to execute multi-modal workflows securely within user permissions.

For details, see [Client Inference Tools (localaitools)](#12.4).

*Sources: `core/services/studio/localaigroups.go`, `core/services/studio/messagingtools_test.go`*

---

## 12.5 Loops, Goals, Waits and Sub-Agents

Autonomous agent behaviors are managed through loop services that execute recursive task plans, evaluate wait/promise guards, track goal completion, and spawn nested sub-agents [core/services/studio/service.go:129-135](). Sub-agents inherit constrained tool scopes from their parent chats and execute background work autonomously.

For details, see [Loops, Goals, Waits and Sub-Agents](#12.5).

*Sources: `core/services/studio/service.go`*

---

## 12.6 Saved Agents, Memory and Access Control

Saved agents (`agents.Agent`) encapsulate system prompts, allowed tool groups, MCP server bindings, collection references, and folder access permissions [docs/content/features/chats-agents.md:15-30](). The agent service (`agents.Store`) handles export/import operations, ownership checks, act-gate validation, and short-term memory scoping [core/services/studio/messagingtools_test.go:27]().

For details, see [Saved Agents, Memory and Access Control](#12.6).

*Sources: `core/services/studio/messagingtools_test.go`, `docs/content/features/chats-agents.md`*

---

## 12.7 Workspace Files and Change Proposals

Workspaces manage per-chat or per-agent file systems with strict path safety constraints. Change proposals allow models to propose structural file modifications, database updates, or code patches that require explicit user or browser confirmation before being applied to the managed environment.

For details, see [Workspace Files and Change Proposals](#12.7).

*Sources: `core/services/studio/workspace`*

---

## 12.8 Voice Profiles and Voice Library

Voice profiles manage biometric voice reference samples, consent guardrails, and speaker identification mappings. Integrated with text-to-speech, ElevenLabs, and real-time voice endpoints via `localai://voice-profiles` references, this subsystem enforces strict consent workflows before saving or comparing voice embeddings.

For details, see [Voice Profiles and Voice Library](#12.8).

*Sources: `core/services/studio/localaigroups.go`*

---

## 12.9 Pages, Home and Page Sharing

Studio pages services manage interactive custom UI pages (`pages/<name>/index.html`), page bridge APIs, trust/consent hashing, and owner page grants. These allow deploying interactive workspace applications and widgets that integrate directly into the Studio UI and Home page tiles.

For details, see [Pages, Home and Page Sharing](#12.9).

*Sources: `core/services/studio/service.go`*

---

