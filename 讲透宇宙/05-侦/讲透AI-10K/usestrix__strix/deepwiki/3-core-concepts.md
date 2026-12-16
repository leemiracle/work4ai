<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/factory.py](strix/agents/factory.py)
- [strix/agents/prompts/system_prompt.jinja](strix/agents/prompts/system_prompt.jinja)

</details>



This page outlines the fundamental domain concepts behind Strix operation. Strix operates as an autonomous AI penetration-testing system that coordinates specialized agents, enforces strict scopes over diverse targets, and executes bounded security tools within an isolated runtime sandbox [README.md:47-51](). 

As a parent overview, this page summarizes key execution concepts and links directly to detailed child pages for each domain.

Sources: [README.md:47-51]()

---

## 3.1 Targets, Scope and Diff-Scope

Strix supports multiple target types, including local directories, Git repositories, live web applications, IP addresses, and OpenAPI/Postman API specifications [strix/core/inputs.py:121-146](). Target type inference processes user arguments via `build_root_task` to establish a secure working boundary [strix/core/inputs.py:108-172]().

Scope context building ensures agents operate exclusively within authorized assets [strix/core/inputs.py:108-172](). Diff-scope modes (`auto`, `diff`, and `full`) rendered via `_render_diff_scope` restrict analysis to modified files during pull-request or CI/CD scans, reducing token overhead and focusing remediation efforts [strix/core/inputs.py:39-55](). Workspace staging maps assets safely into container paths [strix/core/inputs.py:124-125]().

For detailed target type inference, workspace staging, and scope parsing, see [Targets, Scope and Diff-Scope](#3.1).

Sources: [strix/core/inputs.py:39-172]()

---

## 3.2 Agent Specialization and Skills

Agents in Strix achieve domain expertise through specialized **skills**—structured markdown knowledge packages stored in the internal registry [strix/agents/prompts/system_prompt.jinja:1-11](). Skills cover vulnerability classes, testing frameworks, protocols, and cloud technologies [strix/agents/factory.py:21-31]().

Skills are loaded dynamically via the `load_skill` tool or injected upon agent initialization through the `create_agent` coordination interface [strix/agents/factory.py:21-31](). This modular design allows root orchestrators to instantiate domain-specific subagents tailored for tasks like API security testing or cryptographic review [strix/tools/agents_graph/tools.py:15-18]().

For details on skill loading mechanics, frontmatter formats, and skill categories, see [Agent Specialization and Skills](#3.2).

Sources: [strix/agents/factory.py:21-31](), [strix/agents/prompts/system_prompt.jinja:1-11](), [strix/tools/agents_graph/tools.py:15-18]()

---

## 3.3 Multi-Agent Workflow

Strix implements a "Graph of Agents" orchestration pattern where a central root agent decomposes assessment objectives and delegates operational subtasks to child specialists [strix/agents/prompts/system_prompt.jinja:3-11](). 

Agents coordinate via shared mailboxes, synchronization primitives (`wait_for_agents`), and an overarching coverage ledger and threat model that prevents redundant work and tracks discovered attack surfaces [strix/tools/agents_graph/tools.py:79-128](). Status settlement and budget pausing govern agent lifecycles across the graph.

For a full breakdown of agent graphs, delegation topologies, and threat model sharing, see [Multi-Agent Workflow](#3.3).

Sources: [strix/agents/prompts/system_prompt.jinja:3-11](), [strix/tools/agents_graph/tools.py:79-128]()

---

## 3.4 Tool Execution Model

The agent tool system provides capabilities ranging from shell execution and file patching to browser interaction and vulnerability reporting [strix/agents/factory.py:12-55](). Tool execution is governed by argument coercion schemas, output size bounding to prevent context overflow via `_bound_result` [strix/agents/factory.py:136-141](), and automatic spilling of large outputs to workspace files.

Errors encountered during tool execution are safely captured and formatted via `_format_tool_error` before being returned to the model as structured feedback, enabling autonomous error recovery without crashing the agent loop [strix/agents/factory.py:143-146]().

For details on tool registration, schema validation, and output handling, see [Tool Execution Model](#3.4).

Sources: [strix/agents/factory.py:12-55](), [strix/agents/factory.py:136-146]()

---

## 3.5 Scan Modes and Reasoning Effort

Scan execution adapts to different operational speeds via `quick`, `standard`, and `deep` scan mode skill packs [AGENTS.md:33-35](). These modes toggle between black-box surface mapping and deep white-box source auditing.

Additionally, model reasoning-effort settings (such as `reasoning_effort` and extended thinking parameters) are passed directly to supported frontier models via `make_model_settings` to control depth of analysis and chain-of-thought generation [strix/config/models.py:89-107]().

For information on scan modes, skill pack selection, and model reasoning parameters, see [Scan Modes and Reasoning Effort](#3.5).

Sources: [AGENTS.md:33-35](), [strix/config/models.py:89-107]()

---

## Core Concepts Architecture

### Diagram: Mapping Core Concepts to Code Entities

```mermaid
graph TD
    subgraph "Target_and_Scope_Space"
    Input["strix/core/inputs.py"] -->|"build_root_task"| RootTask["Root Task and Scope Context"]
    end

    subgraph "Agent_and_Skill_Space"
    Factory["strix/agents/factory.py"] -->|"build_strix_agent"| Agent["SandboxAgent"]
    Registry["strix/skills/"] -->|"load_skill"| Agent
    end

    subgraph "Execution_and_Tools"
    Coord["strix/tools/agents_graph/tools.py"] -->|"AgentCoordinator"| Graph["Graph of Agents"]
    Tools["strix/tools/"] -->|"FunctionTool"| Sandbox["Docker Sandbox Runtime"]
    end

    RootTask --> Agent
    Agent --> Coord
    Agent --> Tools
```

Sources: [strix/core/inputs.py:108-172](), [strix/agents/factory.py:21-55](), [strix/tools/agents_graph/tools.py:15-128]()

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "Natural_Language_Space"
    NLScan["User Scan Command"] -->|"--scan-mode quick"| NLMode["Scan Mode Selection"]
    NLTarget["Target Specification"] -->|"--target ./repo"| NLInputs["Target Parsing"]
    end

    subgraph "Code_Entity_Space"
    NLInputs -->|"build_root_task()"| CoreInputs["strix/core/inputs.py"]
    NLMode -->|"make_model_settings()"| ModelCfg["strix/config/models.py"]
    ModelCfg -->|"_CodexResponsesModel"| Provider["StrixProvider"]
    CoreInputs -->|"_render_diff_scope()"| DiffScope["Diff-Scope Parser"]
    end
```

Sources: [strix/core/inputs.py:39-172](), [strix/config/models.py:81-110]()

---

