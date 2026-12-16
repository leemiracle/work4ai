<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 4 Tools and Features · fetched 2026-11-19 -->

# Tools and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-cn.md](README.zh-cn.md)
- [assets/oh-my-opencode.schema.json](assets/oh-my-opencode.schema.json)
- [docs/examples/coding-focused.jsonc](docs/examples/coding-focused.jsonc)
- [docs/examples/default.jsonc](docs/examples/default.jsonc)
- [docs/examples/planning-focused.jsonc](docs/examples/planning-focused.jsonc)
- [docs/guide/agent-model-matching.md](docs/guide/agent-model-matching.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/guide/orchestration.md](docs/guide/orchestration.md)
- [docs/guide/overview.md](docs/guide/overview.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/reference/features.md](docs/reference/features.md)
- [docs/reference/omo-json.md](docs/reference/omo-json.md)
- [script/build-schema-document.ts](script/build-schema-document.ts)
- [script/build-schema.test.ts](script/build-schema.test.ts)
- [script/build-schema.ts](script/build-schema.ts)
- [script/script-typecheck.test.ts](script/script-typecheck.test.ts)

</details>



This page provides a high-level overview of the comprehensive suite of built-in tools available in the `oh-my-openagent` ecosystem. These tools enable the orchestration of AI agents interacting with codebases, external systems, and each other, facilitating autonomous and assisted workflows organized into distinct functional categories.

As a parent page, this overview remains high-level. For technical details and implementation specifics, please refer to the dedicated child pages for each tool group.

---

## Tool Registry and Permission Architecture

The tool registry is assembled during plugin initialization, merging core layer and adapter-specific tools into a unified set. It distinguishes between always-on utilities, gated tools enabled conditionally by configuration, and specialized tools for team collaboration scenarios. This structure ensures modularity and selective enablement based on context and permissions.

Per-agent tool permissions are strictly enforced via parameter validation and runner controls, ensuring each agent operates within its authorized capabilities and maintains execution consistency and security [packages/senpi-task/src/tools/task/execute.ts:21-150]().

### Diagram: Natural Language Intents to Code Entities

The following diagram illustrates how user intents expressed in natural language map to specific code entities such as tool names, classes, and source file areas within the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Intent1["Delegate background fix task"]
        Intent2["Rename symbol across project"]
        Intent3["Search codebase for React components"]
        Intent4["Request second opinion on architecture"]
        Intent5["Call a skill-defined MCP tool"]
        Intent6["Run an interactive shell"]
        Intent7["Edit a file with hashline safety"]
        Intent8["Start a quick side chat"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        subgraph "TaskDelegationTools"
            T1["task"]
            T2["call_omo_agent"]
            T3["background_task"]
        end
        subgraph "MCPTools"
            M1["lsp_rename"]
            M2["ast_grep"]
            M3["skill_mcp"]
        end
        subgraph "InteractiveExecution"
            I1["interactive_bash"]
            B1["btw_command"]
        end
        subgraph "CodeManipulation"
            C1["hashline_edit"]
        end
        subgraph "Consensus"
            Con1["consensus_debate"]
        end
    end

    Intent1 --> T1
    Intent1 --> T3
    Intent2 --> M1
    Intent3 --> M2
    Intent4 --> Con1
    Intent5 --> M3
    Intent6 --> I1
    Intent7 --> C1
    Intent8 --> B1

    T1 -.-> PathTask["packages/senpi-task/src/tools/task/"]
    T2 -.-> PathCallOmo["packages/omo-opencode/src/tools/call-omo-agent/"]
    T3 -.-> PathBackground["packages/omo-opencode/src/features/background-agent/"]
    M1 -.-> PathLSP["packages/lsp-core/"]
    M2 -.-> PathASTGrep["packages/ast-grep-mcp/"]
    M3 -.-> PathSkillMCP["packages/mcp-client-core/"]
    I1 -.-> PathTmux["packages/tmux-core/"]
    C1 -.-> PathHashline["packages/hashline-core/"]
    Con1 -.-> PathConsensus["packages/omo-opencode/src/tools/consensus/"]
    B1 -.-> PathBTW["packages/omo-opencode/src/features/btw-side/"]
```

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:9-31]()`,  
`[packages/senpi-task/src/tools/task/execute.ts:21-149]()`,  
`[packages/senpi-task/src/tools/task/types.ts:1-168]()`

---

### Diagram: Task Delegation and Execution Pipeline

The following diagram bridges natural language delegation goals to the concrete modules and functions responsible for request validation, batch execution, and task spawning within `senpi-task`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["Spawn single task or batch fanout"]
        N2["Check task progress or output"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        subgraph "ToolDefinition"
            D1["createTaskTool"]
            D2["TaskToolParams"]
        end
        subgraph "ExecutionPipeline"
            E1["buildTaskExecute"]
            E2["executeBatch"]
            E3["runSpawn"]
        end
        subgraph "ManagerLayer"
            M1["TaskManager"]
            M2["StartResult"]
        end
    end

    N1 --> D1
    D1 --> D2
    D2 --> E1
    E1 --> E2
    E1 --> E3
    E2 --> M1
    E3 --> M1
    M1 --> M2
    N2 --> M1

    D1 -.-> PathTool["packages/senpi-task/src/tools/task/tool.ts:8-175()"]
    D2 -.-> PathParams["packages/senpi-task/src/tools/task/params.ts:1-82()"]
    E1 -.-> PathExecute["packages/senpi-task/src/tools/task/execute.ts:56-150()"]
    E2 -.-> PathBatch["packages/senpi-task/src/tools/task/execute-batch.ts:25-155()"]
    E3 -.-> PathSingle["packages/senpi-task/src/tools/task/execute-single.ts"]
```

Sources:  
`[packages/senpi-task/src/tools/task/tool.ts:8-43]()`,  
`[packages/senpi-task/src/tools/task/params.ts:1-82]()`,  
`[packages/senpi-task/src/tools/task/execute.ts:56-150]()`,  
`[packages/senpi-task/src/tools/task/execute-batch.ts:25-155]()`

---

## Overview of Tool Groups

### 4.1 Task Delegation

The task delegation subsystem is centered on the `task` tool, which supports spawning child agents dynamically by specifying either a category or direct subagent type [packages/senpi-task/src/tools/task/execute.ts:60-82](). It supports batch execution with up to 16 child tasks and toggles between synchronous and asynchronous (background) modes via the `run_in_background` flag [packages/senpi-task/src/tools/task/execute-spawn.test.ts:9-38]() [packages/senpi-task/src/tools/task/params.ts:36-79]().

Key behaviors include strict validation of input shapes (`TaskToolParams`), inheritance of category or subagent targets in batch items, maintaining session ancestry metadata, and an execution mode gating system that decides in-process or host-based delegation modes [packages/senpi-task/src/tools/task/execute.ts:84-100]() [packages/senpi-task/src/tools/task/types.ts:28-36](). The spawn policy evaluates deny/force rules per subagent type, and kernel tool grants handle authorization for child sessions [packages/senpi-task/src/tools/task/execute.ts:135-142]() [packages/senpi-task/src/tools/task/types.ts:123-130]().

Renderers format call lines and progress views with rich ANSI theme support and run statistics summary integration [packages/senpi-task/src/tools/task/renderers.ts:1-170]() [packages/senpi-task/src/tools/task/renderers.test.ts:1-177]().

For details, see [Task Delegation](#4.1).

Sources:  
`[packages/senpi-task/src/tools/task/execute.ts:21-150]()`,  
`[packages/senpi-task/src/tools/task/params.ts:1-82]()`,  
`[packages/senpi-task/src/tools/task/types.ts:1-168]()`,  
`[packages/senpi-task/src/tools/task/renderers.ts:1-170]()`,  
`[packages/senpi-task/src/tools/task/execute-spawn.test.ts:9-184]()`

---

### 4.2 Categories System

Categories provide logical groupings for routing tasks, defining which models, skills, and routing policies apply. Built-in categories include domain-specific groups like `quick`, `deep`, `ultrabrain`, and `visual-engineering` [docs/reference/features.md:11-28](). Categories influence task delegation by mapping to models defined in `omo.json` configurations, with support for provider-specific model resolution and fallback chains [docs/reference/omo-json.md:66-76]().

This layer also offers diagnostics to detect coverage gaps and allows user overrides to customize category behavior [assets/oh-my-opencode.schema.json:100-193]().

For the complete architecture of categories, see [Categories System](#4.2).

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:52-67]()`,  
`[packages/omo-opencode/src/tools/delegate-task/category-resolver.ts:65-156]()`,
`[docs/reference/features.md:11-28]()`,
`[docs/reference/omo-json.md:66-76]()`,
`[assets/oh-my-opencode.schema.json:100-193]()`

---

### 4.3 Skills System

Skills are modular capabilities packaged as markdown bundles (`SKILL.md`) discovered in various scopes including local projects, workspace-wide, and shared skill libraries. They can embed custom MCP servers, enabling dynamic extension of agent abilities by providing specialized tools or APIs.

Cross-harness skill pipelines synchronize skill catalogs for consistent availability across OpenCode, Senpi, and OmO Native environments. Skills can also supply frontend or browsing functionalities and specialized review workflows.

The `omo-senpi` package implements components like the skill-invocation tracker to manage session-scoped state for skill usage gating [packages/omo-senpi/src/components/task/skill-invocation-tracker.ts:1-124]().

For details on skill management and embedded MCP integration, see [Skills System](#4.3).

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:15-19]()`,  
`[packages/omo-senpi/src/components/task/skill-invocation-tracker.ts:1-124]()`,  
`[packages/omo-senpi/src/components/task/skill-invocation-tracker.test.ts:1-141]()`

---

### 4.4 Background Task Tools

Background task tools such as `background_task`, `background_output`, and `background_cancel` provide asynchronous execution of long-running jobs without blocking the main event loop. This supports spawning agent tasks that run independently, allowing the parent session to yield control and free resources [packages/senpi-task/src/tools/task/execute-spawn.test.ts:40-69]().

`call_omo_agent` facilitates async delegation to subagents within these background tasks, enhancing modular and concurrent workflows.

Key implementation aspects include session management, interaction with the task manager, and options for environment and scheduling deadlines [packages/senpi-task/src/tools/task/execute.ts:110-130]().

For full coverage on asynchronous background tooling, see [Background Task Tools](#4.4).

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:17-18]()`,  
`[packages/senpi-task/src/tools/task/execute.ts:21-150](),`  
`[packages/senpi-task/src/tools/task/execute-spawn.test.ts:40-69]()`

---

### 4.5 Code Manipulation Tools

This group consists of specialized tools for precise codebase modifications and structural queries:

- `hashline_edit` implements hash-anchored line-level edits with safety guarantees against out-of-date changes [assets/oh-my-opencode.schema.json:89-91]().
- LSP-based tools (`rename`, `goto`, diagnostics) integrate with language server protocols and manage daemon processes for continuous service.
- AST-grep tooling enables structural code searches and pattern matching on abstract syntax trees.

These tools are critical for enabling automated bulk refactors, code navigation, and structural analysis within the agent system.

For API details and usage instructions, see [Code Manipulation Tools](#4.5).

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:7-31]()`,
`[assets/oh-my-opencode.schema.json:89-91]()`

---

### 4.6 Interactive Tools

Interactive tools facilitate real-time and multi-modal interactions between human users and agents. The `interactive_bash` tool runs a persistent shell within a tmux session for live command execution. Other tools include:

- `look_at` for multi-modal processing inputs.
- Session and thread management utilities enhancing interactive control.
- `git-bash-mcp` for streamlined git interactions within terminal MCP sessions.
- Live surface output condensing presenting streamed information concisely.

These interactive tools empower rich workflows combining programmatic and human-assisted steps.

For deeper exploration, see [Interactive Tools](#4.6).

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:27-28]()`

---

### 4.7 Consensus Tool

The consensus tool is designed for multi-agent debate and synthesis. It spawns voter agents from diverse model families, collects their independent stances on a question or decision point, and synthesizes a consensus view.

This facilitates robust high-stakes reasoning by leveraging multiple model perspectives and synthesizing collective intelligence.

For architecture and use cases, see [Consensus Tool](#4.7).

Sources:  
`[packages/omo-opencode/src/tools/AGENTS.md:7-99]()`

---

### 4.8 BTW Side Conversations

The BTW (By The Way) and side conversation tools implement isolated conversational threads to handle secondary dialogs without interfering with the main session. They leverage terminal UI (TUI) wiring, lifecycle-aware controllers, and context injection to safely run independent side chats.

These side conversations use pickers and adoption logic to manage multiple conversation contexts concurrently.

For implementation and interaction details, see [BTW Side Conversations](#4.8).

Sources:  
`[packages/omo-opencode/src/features/AGENTS.md:1-37]()`

---

This high-level overview introduces you to the powerful built-in toolsets orchestrated by oh-my-openagent. To get detailed information, usage, and developer insights on any tool group, please visit the associated child pages linked above.

Sources Summary:  
- `[packages/senpi-task/src/tools/task/execute.ts:21-150]()`  
- `[packages/senpi-task/src/tools/task/params.ts:1-82]()`  
- `[packages/senpi-task/src/tools/task/types.ts:1-168]()`  
- `[packages/senpi-task/src/tools/task/renderers.ts:1-170]()`  
- `[packages/senpi-task/src/tools/task/execute-spawn.test.ts:9-184]()`  
- `[packages/omo-opencode/src/tools/AGENTS.md:7-99]()`  
- `[packages/omo-opencode/src/tools/delegate-task/category-resolver.ts:65-156]()`  
- `[packages/omo-opencode/src/features/AGENTS.md:1-37]()`  
- `[packages/omo-senpi/src/components/task/skill-invocation-tracker.ts:1-124]()`
- `[docs/reference/features.md:11-28]()`
- `[docs/reference/omo-json.md:66-76]()`
- `[assets/oh-my-opencode.schema.json:89-91]()`
- `[assets/oh-my-opencode.schema.json:100-193]()`

---

