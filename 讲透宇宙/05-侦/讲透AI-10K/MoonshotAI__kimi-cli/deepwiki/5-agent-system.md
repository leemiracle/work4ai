<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 5 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agentspec.py](src/kimi_cli/agentspec.py)

</details>



This page provides a technical overview of the agent system in `kimi-cli`: how agents are represented in code, how they are loaded from specification files, and how they relate to the tools and subagent infrastructure. For details on specific subsystems, see the child pages:

- [Agent Specification Format](#5.1) — Define the `agent.json`/`agent.yaml` schema, including name, system_prompt, tools, subagents, and template arguments.
- [Agent Loading and Initialization](#5.2) — Explain `load_agent()` process, system prompt rendering, tool loading with dependency injection, and fixed subagent recursion.
- [Subagent System and LaborMarket](#5.3) — Document fixed vs dynamic subagents, `LaborMarket` management, `Runtime` cloning for subagents, and task delegation.
- [System Prompt Templating](#5.4) — Cover Jinja2 templating system, `BuiltinSystemPromptArgs`, custom template arguments, and prompt freezing per session.
- [Skills System](#5.5) — Explain skill discovery from `~/.config/agents/skills` and `.agents/skills`, skill indexing, Flow Skills, and integration with system prompts.

For the execution loop that drives an agent turn, see [KimiSoul and Agent Execution Loop](#3.2) [src/kimi_cli/soul/__init__.py:143-168](). For the `Runtime` dependency injection mechanism, see [Runtime and Dependency Injection](#3.3) [src/kimi_cli/soul/agent.py:172-201]().

---

## Core Data Structures

The agent system is built around several core dataclasses and classes defined in `src/kimi_cli/soul/agent.py` and `src/kimi_cli/agentspec.py` [src/kimi_cli/agentspec.py:31-74]().

| Class | Kind | Purpose | Code Reference |
|---|---|---|---|
| `Agent` | `frozen dataclass` | Represents a fully loaded, ready-to-run agent with its prompt and toolset | [src/kimi_cli/soul/agent.py:344-352]() |
| `Runtime` | `dataclass` | Bundles all shared dependencies (config, session, llm, etc.) for an agent and its tools | [src/kimi_cli/soul/agent.py:172-201]() |
| `BuiltinSystemPromptArgs` | `frozen dataclass` | Holds the template variables injected into system prompts (e.g., `KIMI_WORK_DIR`) | [src/kimi_cli/soul/agent.py:46-65]() |
| `LaborMarket` | `class` | Registry of all fixed and dynamic subagents available to the main agent | [src/kimi_cli/subagents/registry.py:10-15]() |

### Agent Structure
The `Agent` dataclass holds the display name, fully rendered system prompt string, associated `KimiToolset` instance [src/kimi_cli/soul/toolset.py:33-40](), and its local `Runtime`.

### Runtime Structure
`Runtime` acts as the dependency injection container for tools and subagents, holding references to global configurations, session states, LLM providers, and subagent registries [src/kimi_cli/soul/agent.py:172-201]().

Sources: [src/kimi_cli/soul/agent.py:46-65](), [src/kimi_cli/soul/agent.py:172-201](), [src/kimi_cli/soul/agent.py:344-352](), [src/kimi_cli/agentspec.py:31-74]()

---

## Component Relationships and Entity Mapping

The following diagrams bridge natural language configuration assets and user inputs to the underlying code entities in `kimi-cli`.

### Diagram 1: Agent & Prompt System Architecture
This diagram maps natural language space inputs (prompts, markdown guides, skills) to core code entities.

Title: "Agent System Architecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Prompt["System Prompt Template (system.md)"]
    SkillsMD["Skill Markdown Files (SKILL.md)"]
    AgentsMD["AGENTS.md (Project Context)"]
  end

  subgraph "CodeEntitySpace"
    KCLI["KimiCLI"]
    RT["Runtime"]
    AG["Agent"]
    TS["KimiToolset"]
    LM["LaborMarket"]
    BPA["BuiltinSystemPromptArgs"]
    SK["Skill"]
    AS["AgentSpec"]
  end

  KCLI -->|"Runtime.create()"| RT
  RT -->|"BuiltinSystemPromptArgs"| BPA
  RT -->|"index_skills()"| SK
  RT -->|"LaborMarket"| LM
  
  KCLI -->|"load_agent()"| AG
  AG -->|"references"| RT
  AG -->|"contains"| TS
  
  AS -->|"load_agent_spec()"| AG
  Prompt -->|"_load_system_prompt()"| AG
  SkillsMD -->|"discover_skills_from_roots()"| SK
  AgentsMD -->|"load_agents_md()"| BPA
```

Sources: [src/kimi_cli/soul/agent.py:172-201](), [src/kimi_cli/soul/agent.py:377-463](), [src/kimi_cli/soul/toolset.py:33-40](), [src/kimi_cli/agentspec.py:31-52](), [src/kimi_cli/skill/__init__.py:184-210]()

### Diagram 2: Subagent and LaborMarket Entity Mapping
This diagram maps subagent definitions and configurations to the internal registry and execution classes.

Title: "Subagent LaborMarket Architecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    SubYaml["Subagent YAML (agent.yaml)"]
    SubDesc["Subagent Description and Tool Policy"]
  end

  subgraph "CodeEntitySpace"
    SubSpec["SubagentSpec"]
    TypeDef["AgentTypeDefinition"]
    Store["SubagentStore"]
    Market["LaborMarket"]
    SubRT["Runtime"]
  end

  SubYaml -->|"load_agent_spec()"| SubSpec
  SubDesc -->|"Registered as"| TypeDef
  TypeDef -->|"Managed by"| Store
  Store -->|"Registered in"| Market
  Market -->|"Instantiates"| SubRT
```

Sources: [src/kimi_cli/agentspec.py:54-60](), [src/kimi_cli/subagents/models.py:1-40](), [src/kimi_cli/subagents/registry.py:10-28](), [src/kimi_cli/soul/agent.py:279-311]()

---

## Agent Loading Pipeline

The `load_agent` function is the single entry point that converts an agent specification file (typically `agent.yaml`) plus a `Runtime` into a live `Agent` [src/kimi_cli/soul/agent.py:377-463]().

Title: "Simplified load_agent Flow"
```mermaid
sequenceDiagram
  participant C as Caller
  participant LA as load_agent()
  participant ASP as agentspec.py
  participant LSP as _load_system_prompt()
  participant TS as KimiToolset
  participant LM as LaborMarket

  C->>LA: (path, runtime, mcp_configs)
  LA->>ASP: load_agent_spec(path)
  ASP-->>LA: ResolvedAgentSpec
  LA->>LSP: Render template with BuiltinSystemPromptArgs
  LSP-->>LA: system_prompt string
  
  loop Fixed Subagents
    LA->>LA: Recursive load_agent()
    LA->>LM: add_fixed_subagent()
  end

  LA->>TS: load_tools(paths, tool_deps)
  LA->>TS: defer_mcp_load(mcp_configs, runtime)
  
  LA-->>C: Agent instance
```

Sources: [src/kimi_cli/agentspec.py:76-108](), [src/kimi_cli/soul/agent.py:377-463](), [src/kimi_cli/soul/toolset.py:125-141]()

For more details on agent specifications, see [Agent Specification Format](#5.1). For loading mechanics and recursion, see [Agent Loading and Initialization](#5.2).

---

## System Prompt Templating

System prompts are Markdown files processed by Jinja2 with custom delimiters `${` and `}` [src/kimi_cli/soul/agent.py:475-476](). Template variables are provided by `BuiltinSystemPromptArgs` [src/kimi_cli/soul/agent.py:46-65]() containing timestamps, workspace absolute paths, project file listings, discovered skills, and environment details.

For full details on templating engines, custom arguments, and prompt freezing per session, see [System Prompt Templating](#5.4).

Sources: [src/kimi_cli/soul/agent.py:46-65](), [src/kimi_cli/soul/agent.py:87-168](), [src/kimi_cli/soul/agent.py:466-490]()

---

## Tool Loading and Dependency Injection

Tools are registered in the agent specification and loaded via `KimiToolset`. `KimiToolset` performs constructor-based dependency injection by matching required parameters against available runtime components (`Config`, `Session`, `Approval`, `LaborMarket`, `Environment`, `DenwaRenji`) [src/kimi_cli/soul/agent.py:411-423]().

For deeper information on tool architectures, see [Tool System](#6).

Sources: [src/kimi_cli/soul/agent.py:411-423](), [src/kimi_cli/soul/toolset.py:125-141]()

---

## Subagent Architecture and LaborMarket

`LaborMarket` manages **Fixed Subagents** (defined in configuration and loaded at startup) and **Dynamic Subagents** (spawned at runtime). Subagents utilize cloned `Runtime` instances to maintain execution boundaries while sharing or isolating task registries [src/kimi_cli/soul/agent.py:279-311]().

For full coverage of subagent management and task delegation via the unified `Agent` tool, see [Subagent System and LaborMarket](#5.3).

Sources: [src/kimi_cli/soul/agent.py:279-311](), [src/kimi_cli/soul/agent.py:441-451]()

---

## Skills System

Skills are knowledge-based extensions discovered from layered directories (built-in, user-level, and project-level) [src/kimi_cli/skill/__init__.py:22-99](). They are indexed and injected into system prompts, supporting both standard markdown guides and automated Flow Skills.

For complete documentation on skill indexing, discovery, and flow execution, see [Skills System](#5.5).

Sources: [src/kimi_cli/skill/__init__.py:22-99](), [src/kimi_cli/soul/agent.py:58-59]()

---

