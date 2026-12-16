<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 4 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Agent System is the core orchestration layer within Grok Build that transforms large language models (LLMs) into structured, goal-directed AI agents. It defines the agent's persona, capabilities, available tools, and operational context. This layer enables dynamic prompt assembly, multi-skill orchestration, subagent lifecycle management, and complex workflow execution.

Implemented primarily in the `xai-grok-shell` and `xai-grok-agent` crates, it provides a portable agent definition format and runtime that works across interactive TUI sessions, headless runners, and external integrations.

---

### Conceptual Architecture

The agent system bridges the gap between human-readable natural language definitions and executable code entities within the runtime. The agent definitions, prompt templates, and skill descriptions authored in Markdown and YAML serve as the high-level specification, which are then compiled and instantiated into running agent instances with subagents and workflows.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Filesystem)"
        A[".grok/agents/coder.md"] -- "YAML Frontmatter" --> B["AgentDefinition"]
        C["AGENTS.md"] -- "Project Rules" --> D["Context Injection"]
        E["SKILL.md"] -- "Skill Definition" --> F["SkillsConfig"]
    end

    subgraph "CodeEntitySpace (xai-grok-agent)"
        B --> G["AgentBuilder"]
        D --> G
        F --> G
        G -- "build()" --> H["AgentInstance"]
        H --> I["SystemPrompt (rendered)"]
        H --> J["ToolSet (resolved)"]
    end

    subgraph "ExecutionSpace (xai-grok-shell)"
        H --> K["MvpAgent"]
        K --> L["SubagentCoordinator"]
        L --> M["Subagent (Isolated Worktree)"]
    end
```

This shows how filesystem-backed agent and skill definitions (like `.grok/agents/coder.md` and `SKILL.md`) are parsed into `AgentDefinition` and `SkillsConfig` structures, combined with project rules from `AGENTS.md`. The `AgentBuilder` compiles these into a runnable `AgentInstance` including a rendered system prompt and resolved toolset. The `MvpAgent` and `SubagentCoordinator` implement runtime behavior including spawning and managing isolated subagents.

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:66-69]()

---

## Agent Definition and Prompt Assembly

Agent definitions live as Markdown files with YAML frontmatter, parsed into the `AgentDefinition` struct. These include configurable attributes such as persona characteristics, prompt modes (e.g., 'extend' vs 'full'), and tool allowlists. The system prompt is dynamically constructed using `minijinja` templates, allowing injection of runtime environment variables (like OS and current working directory), tool metadata, and context-sensitive project rules specified in `AGENTS.md`.

This modular approach enables flexible agent personas tailored to specific projects and workflows, facilitating powerful prompt engineering and controlled tool integration.

For deeper technical details, see [Agent Definition and Prompt Assembly](#4.1).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:66-67]()

---

## Skills and Plugins

Skills articulate complex capabilities as multi-step workflows, authored in Markdown (`SKILL.md`) with structured metadata for discovery and invocation. The `SkillsConfig` manages these skills, enabling agents to autonomously select and execute appropriate skills based on context.

Plugins extend the agent system by providing new tools, integrating hooks for event interception, or implementing adapters for Model Context Protocol (MCP) via `McpState`. This extensibility layer supports a rich plugin marketplace that dynamically enhances agent capabilities.

For comprehensive coverage, see [Skills and Plugins](#4.2).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:34, 69]()

---

## Subagent Orchestration

The `SubagentCoordinator` handles the lifecycle management of subagents — isolated child agents spawned to accomplish delegated sub-tasks. It manages transitions such as spawn, park, wake, and termination to optimize resource usage and maintain robust multi-agent orchestration.

A runtime usage tracker `SUBAGENT_USAGE_DRAIN` monitors for active subagents to decide if the system is busy or idle. Subagents operate with isolated worktrees and encapsulated contexts, allowing parallelism and compartmentalized task execution.

**Subagent Lifecycle Flow:**

```mermaid
sequenceDiagram
    participant L as "Lead Agent (MvpAgent)"
    participant C as "SubagentCoordinator"
    participant A as "SUBAGENT_USAGE_DRAIN"
    participant S as "Subagent (Child Session)"

    L->>C: "spawn_subagent(goal, tools)"
    C->>A: "register_subagent()"
    C->>S: "initialize(worktree_path)"
    S-->>L: "turn_started"
    Note over S: Subagent executes tools...
    S->>L: "complete_task(summary)"
    C->>A: "unregister_subagent()"
    C->>L: "notify_completion(summary)"
```

For full details, see [Subagent Orchestration](#4.3).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:101]()

---

## Goal Mode and Plan Mode

To support long-running and multi-step objectives, the agent framework provides a goal harness that includes classifiers for intent detection, planners, strategists, and summarizers. These components enable dynamic mode switching between immediate response and structured plan execution.

Plan Mode (`.grok/plan.md`) maintains multi-turn tracking of complex plans, orchestrating subagents and tools in phases to achieve high-level goals.

For technical specifics, see [Goal Mode and Plan Mode](#4.4).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:43, 94]()

---

## Hooks and Extensions

The agent system supports extensibility through an event-driven hook system (`xai-grok-hooks`). Hooks enable external code to intercept and modify behavior at key events, such as tool invocations, session updates, and notifications.

The `XaiSessionUpdate` extension interface facilitates advanced features like session sharing, notifications, and cross-agent coordination.

For a comprehensive guide, see [Hooks and Extensions](#4.5).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:17, 145]()

---

## Workflow Engine

The workflow engine, implemented primarily in the `xai-workflow` crate, uses Rhai scripting to coordinate multi-phase, multi-agent workflows. It handles lifecycle events for workflow phases, manages budgets, and integrates tightly with the `SessionActor` to support complex sequencing of agent actions.

Workflow phases and results are rendered in the TUI as specialized `TaskResult` events, providing users visibility into planned and ongoing workflows.

For in-depth treatment, see [Workflow Engine](#4.6).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:99](), [crates/codegen/xai-grok-pager/src/app/dispatch/task_result.rs:59]()

---

This overview provides a high-level view of the agent layer's components and their interplay. For detailed technical documentation on each topic, please refer to the respective child pages linked above.

---

