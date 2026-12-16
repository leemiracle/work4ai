<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [dashboard/src/pages/Agent/Memory/Overview.tsx](dashboard/src/pages/Agent/Memory/Overview.tsx)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/assets/qrcode.png](docs/assets/qrcode.png)
- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/user-guide.html](docs/user-guide.html)
- [docs/user-guide.md](docs/user-guide.md)
- [pyproject.toml](pyproject.toml)
- [scripts/README.md](scripts/README.md)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page defines codebase-specific terms, architectural abstractions, abbreviations, and domain concepts used across the Octop platform. It bridges abstract documentation concepts to specific classes, modules, and data structures in the codebase to assist developers and system administrators.

---

## System Taxonomy

The following diagram maps high-level user-facing concepts to their concrete code entities within the Octop runtime.

### Concept to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent / Expert"]
        B["AgentTeams"]
        C["Memory / Distillation"]
        D["Connector / MCP"]
        E["SkillHub / Package"]
        F["PathLayout / Storage"]
    end

    subgraph "Code Entity Space"
        A1["HarnessAgent"]
        A2["AgentManager"]
        B1["_apply_team_host_config"]
        C1["harness-memory"]
        D1["ConnectorService"]
        D2["build_mcp_server_configs_for_user"]
        E1["SkillPackageStore"]
        F1["PathLayout"]
    end

    A --- A2
    A2 -. "instantiates" .-> A1
    B --- B1
    C --- C1
    D --- D1
    D1 -. "resolves via" .-> D2
    E --- E1
    F --- F1
```
Sources: [`src/octop/infra/agents/manager.py:1-19`](), [`tests/unit/agents/test_agent_manager.py:25-28`](), [`pyproject.toml:24-40`]()

---

## Core Architectural Concepts & Domain Terms

### Harness
The underlying core agent runtime stack (`octop-harness`) responsible for model routing, tools, execution state, conversation checkpointing, and tool-call security policies [pyproject.toml:24]().
- **Code Pointer**: Managed via `HarnessAgent` and `HarnessAgentManager` [src/octop/infra/agents/manager.py:18-19]()

### Gateway
The multi-platform IM bridge stack (`octop-gateway`) that normalizes incoming messages from external channels (Feishu, DingTalk, WeChat, Discord, QQ, etc.) into unified event objects [pyproject.toml:27]().
- **Code Pointer**: Integrated via `octop.infra.channels` and gateway routers.

### Expert
A pre-configured agent template containing an identity definition, MBTI persona, system prompt, and specific toolsets [README.md:50-52](). Users create and switch experts per task.
- **Code Pointer**: Scanned and loaded by `ExpertCatalog` [src/octop/infra/agents/manager.py:89]()

### AgentTeams
A collaborative multi-agent pattern where a coordinator agent ("host") dynamically dispatches sub-tasks to member agents ("peers") using asynchronous or synchronous RPC communication [tests/unit/agents/test_agent_manager.py:161-178]().
- **Code Pointer**: Configured via `_apply_team_host_config` and team member management [tests/unit/agents/test_agent_manager.py:166]()

### Connector
An integration layer that connects external SaaS applications or developer services (e.g., Notion, Tencent Docs, MCP servers) to agents, handling OAuth2 authorization flows and credential encryption [CHANGELOG.md:29-31]().
- **Code Pointer**: Managed by `ConnectorService` [src/octop/infra/agents/manager.py:75]()

### MCP (Model Context Protocol)
An open standard protocol used by agents to dynamically discover and execute tools exposed by external servers or internal gateways [pyproject.toml:40]().
- **Code Pointer**: `build_mcp_server_configs_for_user()` [src/octop/infra/agents/manager.py:71-72]()

### ACP (Agent Client Protocol)
A bidirectional integration protocol allowing external IDEs or terminal coding tools (like Zed or Claude Code) to invoke Octop agents as a backend, or allowing Octop to delegate programming tasks to external runners [README.md:144-153]().
- **Code Pointer**: `ACPSettingsStore` [src/octop/infra/agents/manager.py:37]()

### HITL (Human-In-The-Loop)
A security and control workflow where an agent pauses execution when attempting sensitive tool calls, waiting for an explicit user approval card or slash command before resuming [src/octop/i18n/zh.json:55-73]().
- **Code Pointer**: Managed via `HitlSessionPolicyStore` and HITL session scopes [src/octop/infra/agents/security/hitl_session.py:31-36]()

### SkillHub
A remote marketplace and repository for browsing, importing, and installing expert-crafted skill packages into local agent environments [dashboard/src/locales/zh.json:172]().
- **Code Pointer**: `SkillPackageStore` [src/octop/infra/agents/manager.py:79]()

### FPK (FnOS Package)
The native package format (`.fpk`) used for deploying Octop natively or containerized on FnOS devices, packing manifests, startup wizards, and runtime assets [CHANGELOG.md:15]() [pyproject.toml:115-116]().
- **Code Pointer**: `scripts/build-fpk.sh` or build workflows.

Sources: [`pyproject.toml:24-40`](), [`src/octop/infra/agents/manager.py:18-89`](), [`tests/unit/agents/test_agent_manager.py:161-178`](), [`src/octop/i18n/zh.json:55-73`](), [`CHANGELOG.md:15-31`]()

---

## Memory & Infrastructure Concepts

### Atom (Memory Atom)
The smallest discrete unit of distilled, long-term memory. Unlike raw chat logs, Atoms represent verified facts, preferences, or summaries extracted by background models [dashboard/src/pages/Agent/Memory/Overview.tsx]().
- **Code Pointer**: Managed by `octop-memory` backend bindings [src/octop/infra/agents/memory/backend.py:27]()

### Candidate (Memory Candidate)
An unconfirmed memory suggestion extracted by the auxiliary distillation model (`aux_model`) from raw chat events. Candidates require review or promotion before becoming persistent Atoms [src/octop/infra/agents/manager.py:149-176]().
- **Code Pointer**: Processed through `MemorySlimCoordinator` [src/octop/infra/agents/manager.py:28]()

### RepoBundle
A container object holding references to all database repository modules (agents, users, providers, connectors, audits, etc.), simplifying dependency injection across services [tests/unit/agents/test_agent_manager.py:26]().
- **Code Pointer**: `RepoBundle` in `src/octop/infra/db/services.py`

### SharedServices
A composition root structure bundling database pools, repository bundles, path layouts, and global configuration objects together for application initialization [tests/unit/agents/test_agent_manager.py:26]().
- **Code Pointer**: `build_shared_services()` in `src/octop/infra/db/services.py`

### PathLayout
A filesystem layout manager that encapsulates all paths under the `~/.octop/` data directory, such as SQLite database files, agent workspaces, backups, and logs [tests/unit/agents/test_agent_manager.py:28]().
- **Code Pointer**: `PathLayout` class in `src/octop/infra/utils/paths.py`

Sources: [`src/octop/infra/agents/manager.py:27-176`](), [`tests/unit/agents/test_agent_manager.py:26-28`]()

---

## Data Flow: Event Processing & Memory Distillation

The following sequence diagram illustrates how inbound conversation events flow through the harness and undergo background memory distillation into candidates and atoms.

```mermaid
sequenceDiagram
    participant U as User / IM
    participant G as OctopGateway
    participant A as HarnessAgent
    participant M as MemoryPipeline
    participant DB as Control-Plane DB

    U->>G: "Inbound Message"
    G->>A: "Execute Turn"
    A->>DB: "Store RawEvents (L0)"
    Note over A,M: "Idle / Interval Trigger"
    A->>M: "Extract Candidates via aux_model"
    M->>DB: "Store Memory Candidates (L1)"
    Note over U,DB: "User Promotes via Dashboard"
    DB->>M: "Promote to Memory Atoms (L2)"
```
Sources: [`src/octop/infra/agents/manager.py:112-176`](), [`pyproject.toml:24-25`]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
|:---|:---|:---|:---|
| **MCP** | Model Context Protocol | Standard protocol for tool discovery from servers. | [`pyproject.toml:40`]() |
| **ACP** | Agent Client Protocol | Bidirectional protocol for IDE/terminal AI integration. | [`README.md:144-153`]() |
| **HITL** | Human-In-The-Loop | Interactive approval workflow before executing sensitive tools. | [`src/octop/i18n/zh.json:55-73`]() |
| **WAL** | Write-Ahead Logging | SQLite concurrency mode used for high-reliability transactions. | [`README.md:93`]() |
| **PTY** | Pseudo-Terminal | Interactive terminal session backend for Terminal AI+. | [`dashboard/src/locales/en.json`]() |
| **SSE** | Server-Sent Events | HTTP streaming transport protocol for agent turn responses. | [`CHANGELOG.md:101`]() |
| **MBTI** | Myers-Briggs Type Indicator | 16-personality persona models for expert agents. | [`README.md:52`]() |
| **FPK** | FnOS Package | Native installation package format for FnOS platforms. | [`CHANGELOG.md:15`]() |
| **RAG** | Retrieval-Augmented Generation | Knowledge base embedding search and context grounding. | [`README.md:58`]() |

Sources: [`pyproject.toml:40`](), [`README.md:52-153`](), [`src/octop/i18n/zh.json:55-73`](), [`CHANGELOG.md:15-101`]()