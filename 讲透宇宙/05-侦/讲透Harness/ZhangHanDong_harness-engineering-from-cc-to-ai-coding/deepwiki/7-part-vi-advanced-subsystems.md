<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 7 Part VI — Advanced Subsystems · fetched 2026-11-13 -->

# Part VI — Advanced Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part6/ch20.md](book/src/part6/ch20.md)
- [book/src/part6/ch21.md](book/src/part6/ch21.md)
- [book/src/part6/ch22.md](book/src/part6/ch22.md)
- [book/src/part6/ch23.md](book/src/part6/ch23.md)

</details>



This section explores the high-level orchestration and optimization layers that transform Claude Code from a simple chatbot into a production-grade AI engineering agent. It covers how the system manages multiple agents, modulates its reasoning depth, extends its capabilities via a structured skills system, and prepares for future capabilities through an extensive feature-flag pipeline.

## Chapter 20 — Agent Clusters and Multi-Agent Orchestration

Claude Code overcomes the context limitations and serial execution of a single agent by employing three distinct multi-agent modes: **Subagent**, **Fork**, and **Coordinator**. These modes are unified under the `AgentTool` interface but differ fundamentally in how they handle context and lifecycle.

*   **Subagent Mode**: Starts a fresh conversation for independent tasks like research or verification.
*   **Fork Mode**: Inherits the parent's full conversation context and system prompt, utilizing a specific message structure to maximize **Prompt Cache** hits across parallel workers [book/src/part6/ch20.md:110-140]().
*   **Coordinator Mode**: Reconfigures the main agent as a non-coding manager that delegates research, implementation, and verification to specialized workers [book/src/part6/ch20.md:170-185]().
*   **Context Isolation**: Uses `AsyncLocalStorage` in `utils/agentContext.ts` to ensure that concurrent background agents do not bleed state into one another [book/src/part6/ch20.md:42-54]().

For details, see [Chapter 20 — Agent Clusters and Multi-Agent Orchestration](#7.1).

**Sources:** [book/src/part6/ch20.md:7-62](), [book/src/part6/ch20.md:110-185]()

## Chapter 21 — Effort, Fast Mode, and Thinking

To balance token cost, latency, and reasoning quality, Claude Code implements a tiered control system for model "thinking."

*   **Effort Levels**: Maps `low`, `medium`, `high`, and `max` levels to API parameters. A three-tier priority chain (Env Var > AppState > Model Default) determines the final value [book/src/part6/ch21.md:41-57]().
*   **Fast Mode (Penguin Mode)**: An optimization where Sonnet-class requests are routed to Opus 4.6 to act as an "accelerator" for specific high-complexity tasks [book/src/part6/ch21.md:133-140]().
*   **Interleaved Thinking**: Manages `MAX_THINKING_TOKENS` and handles the model's internal chain-of-thought blocks.
*   **Cooldown State Machine**: Implements a `FastModeRuntimeState` that automatically transitions to a `cooldown` status if the API returns rate limits or overloads [book/src/part6/ch21.md:173-206]().

For details, see [Chapter 21 — Effort, Fast Mode, and Thinking](#7.2).

**Sources:** [book/src/part6/ch21.md:13-57](), [book/src/part6/ch21.md:173-233]()

## Chapter 22 — Skills System: From Built-In to User-Defined

Skills are "callable prompt templates" that encode engineering best practices into reusable Markdown files.

*   **Bundled Skills**: Built-in capabilities like `/batch` (parallel refactoring) and `/simplify` (code quality review) defined via `BundledSkillDefinition` [book/src/part6/ch22.md:23-43]().
*   **Execution Contexts**: Skills can run `inline` (in the current thread) or `fork` (in a separate background agent) [book/src/part6/ch22.md:52-52]().
*   **Registration**: Uses `registerBundledSkill()` with a "memoized Promise" pattern to safely extract reference files to disk without race conditions [book/src/part6/ch22.md:61-91]().
*   **Discovery**: `loadSkillsDir.ts` scans four layers of directories (Managed, User, Project, and Additional) to merge custom user skills into the runtime [book/src/part6/ch22.md:202-215]().

For details, see [Chapter 22 — Skills System: From Built-In to User-Defined](#7.3).

**Sources:** [book/src/part6/ch22.md:23-91](), [book/src/part6/ch22.md:202-215]()

## Chapter 23 — The Unreleased Feature Pipeline: 89 Feature Flags

The codebase contains 89 feature flags that gate unreleased or experimental capabilities. These flags are processed at build-time using Bun's dead code elimination (DCE).

*   **KAIROS**: The most integrated unreleased system (154 references), focused on background autonomous agents and "tick" wakeup mechanisms [book/src/part6/ch23.md:88-88]().
*   **Remote Control**: Flags like `BRIDGE_MODE` and `CCR_AUTO_CONNECT` enable remote execution and distributed agent control [book/src/part6/ch23.md:111-115]().
*   **Context Optimization**: Includes `CACHED_MICROCOMPACT` and `TRANSCRIPT_CLASSIFIER` for surgical context pruning [book/src/part6/ch23.md:132-142]().
*   **Memory/Knowledge**: `TEAMMEM` (51 references) points toward a synchronized team-wide memory layer [book/src/part6/ch23.md:152-152]().

For details, see [Chapter 23 — The Unreleased Feature Pipeline: 89 Feature Flags](#7.4).

**Sources:** [book/src/part6/ch23.md:17-45](), [book/src/part6/ch23.md:84-160]()

## Subsystem Architecture Diagrams

### Agent Orchestration Flow
This diagram maps the logical agent modes to their implementation files and data structures.

```mermaid
graph TD
    "User_Input" --> "AgentTool[tools/AgentTool/AgentTool.tsx]"
    "AgentTool[tools/AgentTool/AgentTool.tsx]" --> "isForkSubagentEnabled()"
    
    subgraph "Execution_Modes"
        "isForkSubagentEnabled()" -- "True" --> "FORK_AGENT[tools/AgentTool/forkSubagent.ts]"
        "isForkSubagentEnabled()" -- "False" --> "GENERAL_PURPOSE_AGENT[builtInAgents.ts]"
        "isCoordinatorMode()" -- "True" --> "CoordinatorMode[coordinator/coordinatorMode.ts]"
    end

    "FORK_AGENT[tools/AgentTool/forkSubagent.ts]" --> "buildForkedMessages()"
    "GENERAL_PURPOSE_AGENT[builtInAgents.ts]" --> "runWithAgentContext[utils/agentContext.ts]"
    "CoordinatorMode[coordinator/coordinatorMode.ts]" --> "Agent_Delegation_Loop"

    subgraph "Context_Space"
        "runWithAgentContext[utils/agentContext.ts]" --> "AsyncLocalStorage"
        "AsyncLocalStorage" --> "SubagentContext"
        "AsyncLocalStorage" --> "TeammateAgentContext"
    end
```
**Sources:** [book/src/part6/ch20.md:42-49](), [book/src/part6/ch20.md:100-123](), [book/src/part6/ch20.md:162-167]()

### Effort and Fast Mode Resolution
This diagram bridges the natural language "Effort" concept to the internal resolution logic and model selection.

```mermaid
graph LR
    "User_Request" --> "resolveAppliedEffort[utils/effort.ts]"
    
    subgraph "Effort_Resolution"
        "resolveAppliedEffort[utils/effort.ts]" --> "getEffortEnvOverride()"
        "getEffortEnvOverride()" --> "AppState.effortValue"
        "AppState.effortValue" --> "getDefaultEffortForModel()"
    end

    "resolveAppliedEffort[utils/effort.ts]" --> "Final_Effort_Level"
    
    subgraph "Model_Selection"
        "Final_Effort_Level" --> "isFastModeEnabled[utils/fastMode.ts]"
        "isFastModeEnabled[utils/fastMode.ts]" -- "True" --> "getFastModeModel()"
        "getFastModeModel()" --> "Opus_4.6"
        "isFastModeEnabled[utils/fastMode.ts]" -- "Cooldown" --> "triggerFastModeCooldown()"
    end
```
**Sources:** [book/src/part6/ch21.md:42-56](), [book/src/part6/ch21.md:143-167](), [book/src/part6/ch21.md:214-224]()

---

