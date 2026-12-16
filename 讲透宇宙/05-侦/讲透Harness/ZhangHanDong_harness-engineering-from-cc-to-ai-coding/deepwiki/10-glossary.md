<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book/src/appendix/a-file-index.md](book/src/appendix/a-file-index.md)
- [book/src/appendix/b-env-vars.md](book/src/appendix/b-env-vars.md)
- [book/src/appendix/c-glossary.md](book/src/appendix/c-glossary.md)
- [book/src/appendix/d-feature-flags.md](book/src/appendix/d-feature-flags.md)
- [book/src/part7/ch24.md](book/src/part7/ch24.md)
- [book/src/part7/ch25.md](book/src/part7/ch25.md)

</details>



This page provides a comprehensive glossary of codebase-specific terms, jargon, and domain concepts used within the Claude Code `v2.1.88` implementation. Each entry bridges the gap between high-level architectural concepts and the specific files or functions that implement them.

## Core System Concepts

### Agent Loop
The fundamental execution cycle of the AI assistant. It manages the state machine transition from receiving user input to model invocation, tool execution, and determining termination conditions.
*   **Implementation**: Defined as `queryLoop` in [restored-src/src/query.ts:1-500]().
*   **Transitions**: Uses `Continue` or `Terminal` types to decide the next step [restored-src/src/query/transitions.ts:1-50]().

### Harness Engineering (驾驭工程)
The discipline of controlling AI agent behavior through structured prompts, tool constraints, and runtime configurations rather than imperative code logic.
*   **Principle**: "Prompt as Control Plane" — behavior is steered by text in [restored-src/src/constants/prompts.ts:203-226]() and [restored-src/src/constants/systemPromptSections.ts:1-100]().

### Tool System
A collection of 40+ capabilities (e.g., `BashTool`, `FileEditTool`) that the model can invoke.
*   **Contract**: Defined by the `Tool` interface in [restored-src/src/Tool.ts:1-100]().
*   **Defaults**: Uses `TOOL_DEFAULTS` to enforce "Fail-Closed" security [restored-src/src/Tool.ts:748-761]().

---

## Context & Memory Management

### Compaction
The process of summarizing long conversation histories into a concise `<summary>` to free up space in the 200K token context window.
*   **Logic**: Orchestrated in [restored-src/src/services/compact/compact.ts:1-200]().
*   **Trigger**: Managed by `autoCompact.ts` based on the `AUTOCOMPACT_BUFFER_TOKENS` threshold [restored-src/src/services/compact/autoCompact.ts:1-100]().

### Post-Compact Restore
A recovery mechanism that selectively re-injects critical information (like the last 5 files read) into the context after a compaction event to prevent "amnesia."
*   **Limits**: Restores up to 5 files (`POST_COMPACT_MAX_FILES_TO_RESTORE`) [restored-src/src/services/compact/compact.ts:122]().

### Microcompact
A surgical context pruning method that removes specific tool results (often based on age) without shifting the entire prompt prefix, thus maintaining cache stability.
*   **Implementation**: Found in [restored-src/src/services/compact/microCompact.ts:1-100]().

### Token Budget
Pre-defined limits for different types of content within the context window to prevent any single source from exhausting resources.
*   **Constants**: `DEFAULT_MAX_RESULT_SIZE_CHARS` (50K) and `MAX_TOOL_RESULTS_PER_MESSAGE_CHARS` (200K) [restored-src/src/constants/toolLimits.ts:13-49]().

---

## Prompt Caching & Stability

### Dynamic Boundary
A marker used to separate static, globally cacheable system prompt sections from dynamic, session-specific content.
*   **Constant**: `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` [restored-src/src/constants/prompts.ts:114-115]().

### Cache Break Detection
A monitoring subsystem that tracks ~20 fields (hashes of tools, system prompts, etc.) to identify why a prompt cache prefix was invalidated.
*   **Logic**: `checkResponseForCacheBreak()` compares `PreviousState` with current state [restored-src/src/services/api/promptCacheBreakDetection.ts:28-69]().

### Latch (锁存)
A design pattern where a state (like a Beta Header or a session date) is fixed once set for the duration of a session to prevent cache oscillation.
*   **Example**: `afkModeHeaderLatched` in [restored-src/src/services/api/promptCacheBreakDetection.ts:47-48]().

---

## Safety & Permissions

### YOLO Classifier
An autonomous decision-making component that uses a secondary LLM call to approve or deny tool executions when the user is in "Auto" mode.
*   **Implementation**: [restored-src/src/utils/permissions/yoloClassifier.ts:1-150]().

### Graduated Autonomy
A permission model that scales from manual confirmation (`default`) to full automation (`auto`), with built-in safety valves.
*   **Denial Tracking**: Reverts to manual mode if the classifier denies too many requests [restored-src/src/utils/permissions/denialTracking.ts:12-15]().

### Fail-Closed
A security philosophy where the system defaults to the most restrictive state (e.g., tools are not concurrency-safe by default).
*   **Code**: `isConcurrencySafe` defaults to `false` in `TOOL_DEFAULTS` [restored-src/src/Tool.ts:96-101]().

---

## Technical Architecture Diagrams

### System Architecture: Natural Language to Code Entities
This diagram illustrates how high-level "Harness" concepts map to specific TypeScript classes and files in the repository.

Title: Harness Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Intent/Policy)"
        A["System Prompt Sections"]
        B["Tool Instructions"]
        C["Safety Rules"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["constants/systemPromptSections.ts"]
        B1["tools/BashTool/prompt.ts"]
        C1["utils/permissions/yoloClassifier.ts"]
        D1["query.ts (queryLoop)"]
    end

    A -->|"Defines behavior"| A1
    B -->|"Micro-harness"| B1
    C -->|"Automated approval"| C1
    D1 -->|"Orchestrates"| A1
    D1 -->|"Invokes"| B1
    C1 -->|"Gates"| D1
```
Sources: [restored-src/src/constants/systemPromptSections.ts:1-50](), [restored-src/src/query.ts:1-100](), [restored-src/src/utils/permissions/yoloClassifier.ts:1-50]()

### Tool Execution Lifecycle
This diagram shows the data flow from a model's tool call request to the final UI rendering, highlighting key orchestration components.

Title: Tool Execution Pipeline
```mermaid
sequenceDiagram
    participant M as "Claude Model"
    participant Q as "query.ts (queryLoop)"
    participant O as "toolOrchestration.ts"
    participant E as "toolExecution.ts"
    participant S as "toolResultStorage.ts"

    M->>Q: "tool_use" request
    Q->>O: partitionToolCalls()
    Note over O: "Checks isConcurrencySafe"
    O->>E: runTool()
    E->>E: validate() & permission check
    alt "Result > 50K chars"
        E->>S: storeResult()
        S-->>E: "disk_path + preview"
    else "Normal Result"
        E-->>O: "raw_output"
    end
    O-->>Q: "Final tool_results"
    Q-->>M: "Next turn input"
```
Sources: [restored-src/src/services/tools/toolOrchestration.ts:91-116](), [restored-src/src/services/tools/toolExecution.ts:1-100](), [restored-src/src/utils/toolResultStorage.ts:1-50]()

---

## Feature Flags & Subsystems

| Term | Flag / Symbol | Description |
| :--- | :--- | :--- |
| **KAIROS** | `KAIROS` | The core autonomous agent background system [restored-src/src/appendix/d-feature-flags.md:17](). |
| **Skill** | `SkillTool` | A reusable prompt template injected into context [restored-src/src/tools/SkillTool/prompt.ts:1-50](). |
| **MCP** | `CHICAGO_MCP` | Model Context Protocol integration for "Computer Use" [restored-src/src/appendix/d-feature-flags.md:52](). |
| **DCE** | `feature()` | Dead Code Elimination via Bun's compile-time flag evaluation [restored-src/src/appendix/c-glossary.md:21](). |
| **Circuit Breaker** | `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES` | Stops a failing loop after 3 attempts [restored-src/src/services/compact/autoCompact.ts:70](). |

Sources: [restored-src/src/appendix/c-glossary.md:1-32](), [restored-src/src/appendix/d-feature-flags.md:1-133](), [restored-src/src/services/compact/autoCompact.ts:70](), [restored-src/src/Tool.ts:748-761]()