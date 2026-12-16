<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 2 Part I — Architecture: How Claude Code Works · fetched 2026-11-13 -->

# Part I — Architecture: How Claude Code Works

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part1/ch01.md](book/src/part1/ch01.md)
- [book/src/part1/ch02.md](book/src/part1/ch02.md)
- [book/src/part1/ch03.md](book/src/part1/ch03.md)
- [book/src/part1/ch04.md](book/src/part1/ch04.md)

</details>



This section provides a high-level overview of the foundational architecture of Claude Code. It explores the synergy between the TypeScript/React Ink/Bun tech stack, the robust tool system that empowers the model to interact with the real world, the autonomous agent loop that drives the decision-making process, and the orchestration layer that ensures safe and efficient tool execution.

## 1. Full Tech Stack of an AI Coding Agent

Claude Code is built on a modern, performance-oriented stack designed for rapid CLI interaction and complex state management. It leverages **TypeScript** for type safety, **React Ink** for a declarative terminal UI, and **Bun** as a high-performance runtime and build tool.

A defining characteristic of this stack is the **Three-Layer Architecture**:
1.  **Application Layer**: Contains the TypeScript source code, Agent Loop (`query.ts`), Tool System, and System Prompts.
2.  **Runtime Layer**: Powered by Bun and JavaScriptCore (JSC), utilizing `bun:bundle`'s `feature()` function for compile-time dead code elimination (DCE) of feature flags.
3.  **External Dependency Layer**: Includes the Anthropic API, MCP (Model Context Protocol) servers, and GrowthBook for runtime feature flagging.

The entry point, `main.tsx`, utilizes parallel prefetching to kick off I/O-intensive tasks (like keychain reading) during the module import "dead time" to minimize startup latency.

For details, see [Chapter 1 — Full Tech Stack of an AI Coding Agent](#2.1).

**Sources:** [restored-src/src/main.tsx:1-20](), [restored-src/src/main.tsx:69-81](), [restored-src/src/main.tsx:91-93]().

## 2. Tool System: 40+ Tools as the Model's Hands

The tool system acts as the bridge between the model's "thinking" in text space and "acting" in the software engineering space (file systems, terminals, etc.). Every tool must satisfy the `Tool` interface contract, which defines how it is described to the model, how it validates input using **Zod**, and how it executes logic.

Key components of the tool system include:
*   **The Tool Contract**: Defined in `Tool.ts`, requiring fields like `name`, `inputSchema`, and `call`.
*   **Fail-Closed Defaults**: The `buildTool()` factory applies `TOOL_DEFAULTS`, assuming tools are non-concurrency-safe and non-read-only unless explicitly specified otherwise.
*   **Registration Pipeline**: Tools move through a three-stage filter (Compile-time DCE → Base Tool Pool assembly → Runtime filtering) before being presented to the model.

For details, see [Chapter 2 — Tool System: 40+ Tools as the Model's Hands](#2.2).

**Sources:** [restored-src/src/Tool.ts:362-695](), [restored-src/src/Tool.ts:757-769](), [restored-src/src/Tool.ts:783-792](), [restored-src/src/tools.ts:193-251]().

## 3. Agent Loop: Full Lifecycle from Input to Response

At the heart of Claude Code is the `queryLoop()` in `query.ts`. Unlike a traditional REPL, this is a **self-modifying state machine** that manages complex state transitions, token budgets, and error recovery.

The loop handles:
*   **Context Pre-processing**: Managing token budgets and triggering automatic compaction.
*   **API Invocation**: Calling the Anthropic API and handling streaming responses.
*   **Transition Logic**: Deciding whether to `Continue` (e.g., to call a tool or recover from a truncated output) or `Terminal` (e.g., task completed or budget reached).

### System Mapping: Natural Language to Code Entities (Loop)

The following diagram bridges the abstract concept of the "Agent Loop" to the specific code structures that implement it.

**Diagram 1: Agent Loop State Machine Topology**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Fix the bug in main.ts'"]
        ModelResponse["'I will use FileRead to check main.ts'"]
    end

    subgraph "Code Entity Space (query.ts)"
        State["State Object (messages, toolUseContext, turnCount)"]
        QLoop["queryLoop() function"]
        
        subgraph "Transitions"
            NextTurn["Continue.reason = 'next_turn'"]
            TokenRecovery["Continue.reason = 'max_output_tokens_recovery'"]
            TermComplete["Terminal.reason = 'completed'"]
        end
    end

    UserIntent --> QLoop
    QLoop --> State
    State --> ModelResponse
    ModelResponse --> NextTurn
    NextTurn --> QLoop
    QLoop --> TermComplete
```
**Sources:** [restored-src/src/query.ts:204-217](), [restored-src/src/query.ts:241-267]().

For details, see [Chapter 3 — Agent Loop: Full Lifecycle from Input to Response](#2.3).

## 4. Tool Execution Orchestration

When the model requests multiple tool calls, the **Tool Orchestration** layer determines how to execute them safely. It prioritizes data consistency and user safety through a "fail-closed" model.

Key orchestration mechanisms:
*   **Partitioning**: `partitionToolCalls()` groups tools into "concurrently safe" batches (read-only) and "serial" batches (write/destructive).
*   **Concurrency Safety**: Determined by the `isConcurrencySafe` property. For example, `BashTool` is only concurrency-safe if the command is determined to be read-only.
*   **Streaming Execution**: `StreamingToolExecutor` manages the lifecycle of tool execution, including permission checks, execution, and result rendering in the UI.

### System Mapping: Tool Execution Flow

This diagram maps the tool execution request to the specific orchestration logic in the codebase.

**Diagram 2: Tool Orchestration Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ToolCalls["'Read file A and Read file B simultaneously'"]
    end

    subgraph "Code Entity Space (toolOrchestration.ts & toolExecution.ts)"
        Partition["partitionToolCalls()"]
        Batch["Batch (isConcurrencySafe: true)"]
        Runner["runToolsConcurrently()"]
        SingleExec["checkPermissionsAndCallTool()"]
        
        subgraph "Safety Checks"
            PermCheck["checkPermissions()"]
            ZodVal["inputSchema.safeParse()"]
        end
    end

    ToolCalls --> Partition
    Partition --> Batch
    Batch --> Runner
    Runner --> SingleExec
    SingleExec --> ZodVal
    ZodVal --> PermCheck
```
**Sources:** [restored-src/src/services/tools/toolOrchestration.ts:19-82](), [restored-src/src/services/tools/toolOrchestration.ts:91-116](), [restored-src/src/services/tools/toolExecution.ts:599-616]().

For details, see [Chapter 4 — Tool Execution Orchestration: Permissions, Concurrency, Streaming, and Interrupts](#2.4).

---

