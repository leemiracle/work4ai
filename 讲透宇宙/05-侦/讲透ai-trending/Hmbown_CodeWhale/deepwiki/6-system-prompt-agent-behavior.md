<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 6 System Prompt & Agent Behavior · fetched 2026-11-19 -->

# System Prompt & Agent Behavior

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/approvals/auto.md](crates/tui/src/prompts/approvals/auto.md)
- [crates/tui/src/prompts/approvals/never.md](crates/tui/src/prompts/approvals/never.md)
- [crates/tui/src/prompts/approvals/suggest.md](crates/tui/src/prompts/approvals/suggest.md)
- [crates/tui/src/prompts/compact.md](crates/tui/src/prompts/compact.md)
- [crates/tui/src/prompts/modes/agent.md](crates/tui/src/prompts/modes/agent.md)
- [crates/tui/src/prompts/modes/operate.md](crates/tui/src/prompts/modes/operate.md)
- [crates/tui/src/prompts/modes/plan.md](crates/tui/src/prompts/modes/plan.md)
- [crates/tui/src/prompts/modes/yolo.md](crates/tui/src/prompts/modes/yolo.md)
- [crates/tui/src/prompts/personalities/calm.md](crates/tui/src/prompts/personalities/calm.md)

</details>



CodeWhale employs a multi-layered, hierarchical approach to system prompt construction. Rather than a static string, the prompt is a dynamic assembly of constitutional principles, operational modes, and project-specific context. This architecture ensures that the agent maintains a consistent identity while adapting its tool use and authorization boundaries to the user's current task and environment.

## Prompt Assembly Pipeline

The system prompt is generated via a five-part assembly process managed by the `compose_prompt` function [crates/tui/src/prompts.rs:4-8](). This pipeline layers concerns from immutable core principles to highly specific session data.

### The Five-Part Assembly
1.  **Tool Taxonomy**: Definitions of available tools and their usage schemas. The catalog distinguishes between **active** tools and **deferred** tools to optimize the context window.
2.  **Base Prompt (Constitution)**: The `constitution.md` file containing the core laws of the agent.
3.  **Personality Overlay**: Defines the voice and tone (e.g., `calm.md` [crates/tui/src/prompts/personalities/calm.md:1-31]()).
4.  **Mode Delta**: Injects mode-specific instructions based on the `AppMode` (e.g., `Agent`, `Operate`, `Plan`, or `YOLO`) [crates/tui/src/prompts.rs:13]().
5.  **Approval Policy**: Appends the current execution policy (Suggest, Auto/YOLO, or Never) which governs how tool calls are authorized [crates/tui/src/prompts/approvals/suggest.md:1-13]().

The pipeline also injects environmental data such as the `locale_tag` and platform. Project-specific context, including `AGENTS.md` and `.codewhale/instructions.md`, is loaded using `load_project_context_with_parents` [crates/tui/src/prompts.rs:12](). The `PromptSessionContext` struct [crates/tui/src/prompts.rs:17-50]() encapsulates session-specific parameters, including `translation_enabled`, `show_thinking`, and `verbosity` flags [crates/tui/src/prompts.rs:27-46]().

For details, see [Prompt Assembly Pipeline](#6.1).

**Sources:** [crates/tui/src/prompts.rs:1-143](), [crates/tui/src/prompts/personalities/calm.md:1-31](), [crates/tui/src/prompts/approvals/suggest.md:1-13]()

## Operational Modes & The Constitution

CodeWhale behavior is governed by a rigid **Hierarchy of Law** defined in the Constitution. This hierarchy ensures that safety and truth always override lower-level project instructions or personality traits.

### The Hierarchy of Law
The Constitution explicitly defines priority (e.g., the `Compaction Relay` is defined as Tier 9 Precedent [crates/tui/src/prompts/compact.md:1-34]()). The personality overlay is Tier 8, controlling only presentation [crates/tui/src/prompts/personalities/calm.md:1-5](), while Approval Policies are Tier 2 Statutes [crates/tui/src/prompts/approvals/auto.md:1-2]().

### Operational Modes
The `AppMode` determines the active behavior delta injected into the prompt:
*   **Agent Mode**: Autonomous task execution. Focuses on efficient approvals, batching writes, and session longevity via sub-agents [crates/tui/src/prompts/modes/agent.md:1-57]().
*   **Operate Mode**: Acting as a Fleet operator. Focuses on orchestration, monitoring receipts, and decomposing work into `workflow` phases rather than solo tool chains [crates/tui/src/prompts/modes/operate.md:1-27]().
*   **Plan Mode**: Strategy-first mode focusing on investigation and roadmap generation. All writes and shell commands are blocked [crates/tui/src/prompts/modes/plan.md:1-22]().
*   **YOLO Mode**: Full autonomy where all actions are pre-approved [crates/tui/src/prompts/modes/yolo.md:1-14]().

For details, see [Operational Modes & The Constitution](#6.2).

**Sources:** [crates/tui/src/prompts/modes/agent.md:1-57](), [crates/tui/src/prompts/modes/operate.md:1-27](), [crates/tui/src/prompts/modes/plan.md:1-22](), [crates/tui/src/prompts/modes/yolo.md:1-14]()

## Sub-Agent & Workflow Behavior

CodeWhale delegates complex tasks via sub-agents and structured workflows. The behavior is governed by specific instructions regarding fan-out, verification, and completion sentinels.

### Orchestration Patterns
The `Operate` mode and the `/workflow` command [crates/tui/src/commands/groups/core/workflow.rs:1-21]() instruct the model to act as a "fan-in owner." It is encouraged to use the `workflow` tool to manage parallel tasks, aggregate results, and synthesize a single verified summary [crates/tui/src/commands/groups/core/workflow.rs:38-46]().

**Natural Language Space to Code Entity Space: Sub-Agent Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Orchestrate a sweep of the codebase'"]
        B["'Fix these 3 issues in parallel'"]
    end

    subgraph "CodeEntitySpace (codewhale-tui)"
        A -->|slash_command| W["/workflow"]
        B -->|tool_call| AT["agent(action='open')"]
        
        W -->|generates| WS["ORCHESTRATION_CONTRACT"]
        WS -->|calls| WT["workflow_tool"]
        
        AT -->|emits| S["codewhale:subagent.done"]
        S -->|triggers| H["append_history"]
        
        WT -->|results_in| R["WorkflowReceipt"]
        R -->|summarized_by| E["Engine"]
    end
```

**Sources:** [crates/tui/src/commands/groups/core/workflow.rs:38-85](), [crates/tui/src/prompts/modes/agent.md:34-50]()

## Context & Environment Injection

The prompt is grounded in the local environment through the `PromptSessionContext` struct [crates/tui/src/prompts.rs:17-50](). This ensures the model is aware of its constraints, such as the `model_id` and `locale_tag`.

**Natural Language Space to Code Entity Space: Environment Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageEnvironment"
        L["Language: Japanese"]
        V["Verbosity: concise"]
        H["Handoff: .codewhale/handoff.md"]
    end

    subgraph "CodeEntitySpace (codewhale-tui)"
        L -->|mapped_to| PS["PromptSessionContext.locale_tag"]
        V -->|triggers| CI["concise_output_discipline_instruction"]
        H -->|loaded_as| HP["HANDOFF_RELATIVE_PATH"]
        
        PS --> CP["compose_prompt"]
        CI --> CP
        HP --> CP
        
        CP -->|final_output| SP["SystemPrompt"]
    end
```

**Sources:** [crates/tui/src/prompts.rs:17-143](), [crates/tui/src/prompts.rs:73-82]()

---

