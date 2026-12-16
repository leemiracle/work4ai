<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 1 Octop Overview · fetched 2026-11-19 -->

# Octop Overview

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
- [docs/user-guide.html](docs/user-guide.html)
- [docs/user-guide.md](docs/user-guide.md)
- [pyproject.toml](pyproject.toml)
- [scripts/README.md](scripts/README.md)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [uv.lock](uv.lock)

</details>



Octop is an open-source, self-hosted AI assistant platform designed for individuals, households, and small teams [README.md:42](). It operates as a single-process system that integrates a web dashboard, a Command Line Interface (CLI), multiple Instant Messaging (IM) channels (e.g., Feishu, DingTalk, QQ, WeChat, Discord), and cron-based automation [README.md:42]().

The project is built on the **Harness stack**, a suite of specialized runtimes that provide core intelligence, memory, gateway connectivity, and browser automation [README.md:103-107]():
- `octop-harness`: Agent runtime for model routing, tools, skills, and conversation checkpointing [README.md:103]().
- `octop-gateway`: Multi-platform IM channel bridge that normalizes incoming messages [README.md:104]().
- `octop-memory`: Hierarchical recall with full-text search and vector capabilities [README.md:105]().
- `octop-browser`: CDP-based browser automation with persistent profiles [README.md:106]().

Sources: [README.md:42-107](), [pyproject.toml:13-49]()

## Architecture Pillars

Octop is architected around several core pillars that bridge natural language interaction with local system execution:

1. **Multi-Agent Ecosystem**: Users can manage multiple agents, each with unique "Expert" personas, distinct workspaces, and specialized toolsets [README.md:50-52](). The system supports an expert library and SkillHub for package management [CHANGELOG.md:12-41]().
2. **Unified Message Processing**: Whether a message originates from the Web Dashboard, an IM bot, or a scheduled cron job, it is routed through a unified in-process message handling pipeline [README.md:69]().
3. **Local-First Persistence**: All state, including conversations, agent configurations, and credentials, is stored locally in a SQLite (WAL mode) database located at `~/.octop/octop.db` by default, with PostgreSQL supported as an optional control-plane backend [README.md:69]().
4. **Security & Isolation**: Features include JWT-based multi-user isolation, tool approval workflows (Human-in-the-Loop, HITL), shell command guardrails, and secure workspace boundaries [README.md:54]().

### System Component Map

The following diagram illustrates how high-level system concepts map to specific code entities and directory structures across the codebase.

**Diagram: Logical Architecture to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Ask my Ops Expert'"]
        B["'Schedule a daily report'"]
        C["'Browse the web'"]
    end

    subgraph "System Orchestration (src/octop/)"
        D["OctopServer"]
        E["AgentManager [src/octop/infra/agents/manager.py]"]
        F["CronManager [src/octop/infra/cron/]"]
        G["GlobalProcessor [src/octop/infra/gateway/processor.py]"]
    end

    subgraph "Resource & Data Space"
        H[".octop/octop.db (SQLite WAL)"]
        I["Expert Library [src/octop/infra/agents/experts/library/]"]
        J["Workspace [src/octop/infra/backend/]"]
    end

    A --> G
    B --> F
    C --> E
    G --> E
    E --> I
    E --> J
    D --> H
    F --> G
```
Sources: [README.md:67-70](), [src/octop/infra/agents/manager.py:1-20](), [pyproject.toml:13-49]()

## Key Capabilities

Octop provides a comprehensive suite of tools for AI-driven workflows:

| Capability | Description | Code Reference |
|:---|:---|:---|
| **Expert Library** | Pre-defined agent templates scanned at boot. | `src/octop/infra/agents/experts/library/` |
| **Connectors** | Integration with external services via OAuth and Model Context Protocol (MCP). | `src/octop/infra/connectors/` |
| **ACP Support** | Bidirectional Agent Client Protocol for IDE (Zed/OpenCode) integration. | `pyproject.toml:28-37` |
| **Remote Control** | Browser AI+ (Playwright) and Remote Desktop for GUI automation. | `pyproject.toml:36-37` |
| **Memory System** | Hierarchical recall with full-text search, powered by `octop-memory`. | `pyproject.toml:25` |
| **SkillHub** | Conversational skill manager for lifecycle management of skills. | `src/octop/infra/skills/` |
| **Knowledge Bases** | RAG over documents with vector embedding models. | `src/octop/` |

Sources: [pyproject.toml:13-49](), [README.md:46-65]()

### Data Flow: Inbound Message to Execution

This diagram demonstrates how an inbound request from a user (via the Web Dashboard or IM channel) is processed through the FastAPI layer and executed by the harness agent runtime.

**Diagram: Request Processing Pipeline**
```mermaid
sequenceDiagram
    participant U as "User (Web/IM)"
    participant API as "FastAPI Router [src/octop/api/routers/chat.py]"
    participant GP as "GlobalProcessor [src/octop/infra/gateway/processor.py]"
    participant AM as "AgentManager [src/octop/infra/agents/manager.py]"
    participant HA as "HarnessAgent"

    U->>API: "POST /chat or WebSocket"
    API->>GP: "process_message()"
    GP->>AM: "get_agent(agent_id)"
    AM->>HA: "run_task(prompt)"
    HA-->>GP: "Stream(Chunk)"
    GP-->>U: "SSE / WS Update"
```
Sources: [pyproject.toml:24](), [src/octop/infra/agents/manager.py:1-20]()

## Subsystem Relationships

Octop's internal modules follow a strict architectural dependency flow: transport layers (API/CLI) depend on the domain core (`infra/`), which in turn depends on utility modules and configuration layers.

*   **`OctopServer`**: The central composition root that initializes all singletons (Database, AgentManager, Gateway) during the system boot sequence.
*   **`AgentManager`**: Manages the lifecycle of `HarnessAgent` instances, handling configuration assembly, hot-reloading when provider settings change, and graph recompilation [src/octop/infra/agents/manager.py:1-20]().
*   **`PathLayout`**: Defines the directory structure for logs, databases, and agent workspaces within the `~/.octop` directory.

Sources: [src/octop/infra/agents/manager.py:1-20]()

## Exploration Guide

For deeper technical details, refer to the following child pages:

*   [Getting Started](#1.1) — Installation methods via scripts, Docker, or PyPI, first-run setup wizard, CLI init, and the `~/.octop` directory layout.
*   [Configuration Reference](#1.2) — Reference for `config.json`, `OctopConfig` dataclasses, environment overrides, path layouts, database options, TLS, backups, and timezone settings.

Sources: [README.md:67-83](), [pyproject.toml:1-49]()

---

