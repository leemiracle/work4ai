<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 3 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [uv.lock](uv.lock)

</details>



The **Agent System** is the core orchestration layer of Octop, responsible for managing the lifecycle, configuration, and execution of AI agents. It leverages the `octop-harness` library (built on LangGraph) to provide robust, multi-user agentic capabilities [pyproject.toml:24]().

The system follows an **Expert/Subagent model** where specialized personas (Experts) can be instantiated into active agents. Each agent operates within a dedicated workspace, maintaining its own memory, security policies, and tool bindings.

### System Overview Diagram

The following diagram illustrates the relationship between the management layer and the underlying code entities.

**Agent Orchestration Model**
```mermaid
graph TD
    subgraph "Natural Language Space (UI/UX)"
        A["Expert Template"]
        B["Active Agent"]
        C["Agent Persona (MBTI)"]
    end

    subgraph "Code Entity Space (Python)"
        A --> D["ExpertCatalog [src/octop/infra/agents/experts/catalog.py]"]
        B --> E["AgentManager [src/octop/infra/agents/manager.py]"]
        B --> F["HarnessAgent [octop_harness.HarnessAgent]"]
        C --> G["AgentRow [octop.infra.db.repos.agents]"]
    end

    E -->|"manages"| F
    D -->|"populates"| G
    G -->|"configures"| F
```
Sources: [src/octop/infra/agents/manager.py:1-18](), [tests/unit/agents/test_agent_manager.py:20-21]()

---

## Subsystems

This is a parent page providing a high-level overview. For deep technical details, please refer to the child pages below:

### 3.1. [AgentManager & Runtime Lifecycle](#3.1)
The `AgentManager` singleton owns the `HarnessAgentManager` instance, handling agent initialization, state transitions (`created`, `failed`, `running`), and hot-reloading when provider configurations or tool bindings change [src/octop/infra/agents/manager.py:1-18](). It assembles the `HarnessAgentConfig` for each agent, incorporating memory configurations, security policies, and runtime limits. For details, see [AgentManager & Runtime Lifecycle](#3.1).

### 3.2. [Expert Library & SkillHub](#3.2)
Octop provides pre-defined agent templates called **Experts**, managed via the `ExpertCatalog`, which discovers system prompts, personas, and built-in templates from the filesystem [tests/unit/agents/test_agent_manager.py:20-21](). It also integrates with **SkillHub** for remote skill packages, workspace files like `SOUL.md` and `IDENTITY.md`, and multi-agent team rooms (`AgentTeams`) [README.md:50-53](). For details, see [Expert Library & SkillHub](#3.2).

### 3.3. [Memory System](#3.3)
Agents utilize a multi-tiered memory pipeline (Raw Events → Candidates → Atoms → Entities) to distill long-term knowledge [src/octop/infra/agents/manager.py:27-28](). Settings are translated via `_memory_extract_settings` [src/octop/infra/agents/manager.py:179-185](). For details, see [Memory System](#3.3).

### 3.4. [Connectors & MCP Gateway](#3.4)
Connectors allow agents to interact with external services via the Model Context Protocol (MCP). The `ConnectorService` builds MCP server configurations and injects tools into the agent's runtime [src/octop/infra/agents/manager.py:70-75](). For details, see [Connectors & MCP Gateway](#3.4).

### 3.5. [Security & Tool Guard](#3.5)
A multi-layer security model ensures agents operate safely within the host environment, utilizing filesystem path guards, SSRF protection, a regex-based Tool Guard scanner, and Human-In-The-Loop (HITL) approval workflows [src/octop/infra/agents/manager.py:30-36](). For details, see [Security & Tool Guard](#3.5).

### 3.6. [Plugin System](#3.6)
The Plugin System extends Octop's capabilities through tools, skills, and hooks governed by the `PluginManager` and `plugin.yaml` manifests. For details, see [Plugin System](#3.6).

### 3.7. [Model Providers & Media Generation](#3.7)
Manages the provider store, model probing, reasoning flags, OAuth sessions (such as OpenCode/Codex), and local ONNX model settings [src/octop/infra/agents/manager.py:29-29](). For details, see [Model Providers & Media Generation](#3.7).

### 3.8. [Knowledge Bases & RAG](#3.8)
Provides document ingestion, parsing, OCR, vector embedding generation, async jobs, and chat citation grounding. For details, see [Knowledge Bases & RAG](#3.8).

---

## Agent-Memory-Connector Integration

The following diagram bridges the high-level concepts of agent memory and external tools to their specific implementation points in the codebase.

**Agent Execution Context**
```mermaid
graph LR
    subgraph "Runtime [HarnessAgent]"
        direction TB
        H1["HarnessAgentConfig"]
        H2["ToolExecutor"]
    end

    subgraph "Memory Subsystem [src/octop/infra/agents/manager.py]"
        M1["_memory_extract_settings"]
        M2["_memory_namespace"]
    end

    subgraph "Connector Subsystem [src/octop/infra/connectors/builder.py]"
        C1["ConnectorService"]
        C2["inject_missing_gateway_tools"]
    end

    H1 -->|"defines"| M1
    M2 -->|"isolates"| H1
    C2 -->|"injects tools"| H2
    C1 -->|"provides creds"| C2
```
Sources: [src/octop/infra/agents/manager.py:70-75](), [src/octop/infra/agents/manager.py:122-124](), [src/octop/infra/connectors/builder.py:70-74]()

---

## Agent Configuration Schema

Agents are persisted in the database as `AgentRow` entities, with extended settings stored in a `config_json` field. The `AgentManager` is central to assembling the final `HarnessAgentConfig` from these various sources [src/octop/infra/agents/manager.py:18-21]().

| Field | Code Reference | Description |
| :--- | :--- | :--- |
| `agent_id` | `AgentRow.agent_id` | Unique identifier for the agent. |
| `persona_mbti` | `AgentRow.persona_mbti` | Behavioral persona mapping. |
| `memory` | `_memory_extract_settings` | Configuration for extraction triggers and auxiliary models [src/octop/infra/agents/manager.py:179-185](). |
| `skills_disabled` | `skills_disabled_set` | Set of skill slugs explicitly turned off for this agent [src/octop/infra/agents/manager.py:126-131](). |
| `skill_package_ids` | `skill_package_ids_list` | List of skill package IDs enabled for the agent [src/octop/infra/agents/manager.py:141-146](). |
| `backend` | `resolve_agent_backend_spec` | Defines the execution environment (local shell, Docker, etc.) [src/octop/infra/backend/resolver.py:65-68](). |

Sources: [src/octop/infra/agents/manager.py:18-21](), [src/octop/infra/agents/manager.py:126-131](), [src/octop/infra/agents/manager.py:141-146](), [src/octop/infra/agents/manager.py:179-185](), [src/octop/infra/backend/resolver.py:65-68]()

---

