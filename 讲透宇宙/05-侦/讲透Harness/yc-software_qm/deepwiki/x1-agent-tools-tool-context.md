<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · extra page Agent Tools & Tool Context · fetched 2026-11-13 -->

# Agent Tools & Tool Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/test/history.test.ts](plugins/web-ui/test/history.test.ts)
- [src/core/orchestrator/surface-tools.ts](src/core/orchestrator/surface-tools.ts)
- [src/core/orchestrator/types.ts](src/core/orchestrator/types.ts)
- [src/harness/agent-tools.ts](src/harness/agent-tools.ts)
- [src/harness/harness-shared.ts](src/harness/harness-shared.ts)
- [src/resolution/protocols/shared-core.md](src/resolution/protocols/shared-core.md)
- [src/tools/primitives.ts](src/tools/primitives.ts)
- [test/agent-tools.test.ts](test/agent-tools.test.ts)
- [test/execute-scratch.test.ts](test/execute-scratch.test.ts)
- [test/harness-shared.test.ts](test/harness-shared.test.ts)
- [test/scope-reach.test.ts](test/scope-reach.test.ts)
- [test/surface-post-files.test.ts](test/surface-post-files.test.ts)

</details>



## Purpose and Scope
This section details the **Tool Primitives Layer** of QM, which bridges LLM agent tool definitions with concrete backend capabilities. It covers the `ToolContext` interface (`[src/tools/primitives.ts:179-240]()`), the harness tool bridge (`[src/harness/agent-tools.ts:1-98]()`), execution routing (scoped vs. scratch vs. reach targets), file operations, memory/cron primitives, result capping (`[src/harness/agent-tools.ts:107-121]()`), security screening, and approval gating (`[src/tools/primitives.ts:119-141]()`).

Sources: `[src/tools/primitives.ts:179-240]()`, `[src/harness/agent-tools.ts:1-98]()`

---

## 1. Tool Primitives Layer (`src/tools/primitives.ts`)

The `ToolContext` interface defines the complete set of capabilities available to agent turns. It aggregates operations across sandbox execution, filesystem reads/writes, publishing, memory services, background process brokers, crons, and surface communication.

### Key Types and Interfaces
* **`ToolContext`**: The core execution contract provided to tool implementations, combining filesystem operations, sandbox management, and API controls.
* **`ToolContextDeps`**: Dependencies required to instantiate a tool context, including `sandbox`, `workspace`, `deploy`, `acl`, `commandPolicy`, and `auditLog`.
* **`NeedsApproval` & `CommandDenied`**: Error classes thrown when a command violates policy or requires human authorization (`[src/tools/primitives.ts:119-141]()`).

```
+---------------------------------------------------------------+
|                       ToolContext                             |
|  - execute(command, opts)                                     |
|  - read(path), write(path, data, share)                       |
|  - publish(input), attach(files)                              |
|  - memorySearch(q), memoryRead(), memoryRemember(facts)       |
|  - backgroundStart/Poll/Stop/Write/List/Watch                 |
|  - cronCreate/List/Get/Runs/Patch/Delete                      |
+---------------------------------------------------------------+
```

Sources: `[src/tools/primitives.ts:1-195]()`

---

## 2. Agent Harness Bridge (`src/harness/agent-tools.ts`)

`createAgentTools` (`[src/harness/agent-tools.ts:1-98]`) translates a `ToolContextRef` and `AgentToolsOptions` into concrete tool definitions consumable by coding agent harnesses (such as `@earendil-works/pi-coding-agent`).

### Tool Definitions & Bridge Mapping
Each tool schema is validated using `typebox` (`[src/harness/agent-tools.ts:4-5]()`). The bridge wraps execution in telemetry, tool-call event emission, error trapping, and result truncation.

Title: Tool Dispatch & ToolContext Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Tool Call Request"]
    end
    subgraph "Code Entity Space"
        B["bridgedTools() src/harness/harness-shared.ts:110-112"]
        C["createAgentTools() src/harness/agent-tools.ts"]
        D["ToolContext src/tools/primitives.ts:179"]
        E["Sandbox.run() src/sandbox/sandbox.ts"]
    end
    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: `[src/harness/agent-tools.ts:1-98]`, `[src/harness/harness-shared.ts:110-112]()`

---

## 3. Result Capping, Security Screening & Approvals

To prevent context window saturation and control data exfiltration, the harness applies rigorous result filtering and security hooks.

### Result Capping
Tool outputs exceeding `MAX_TOOL_RESULT_CHARS` (100,000 characters) are automatically truncated via `capResultText` (`[src/harness/agent-tools.ts:107-121]()`). The function preserves the head and tail of the output while injecting a truncation notice with instructions for the agent to refetch more narrowly.

```typescript
const MAX_TOOL_RESULT_CHARS = 100_000;
const TRUNCATED_TAIL_CHARS = 10_000;
```

### Security Screening and Approvals
Before tools execute, results or commands can be screened using `screenToolResult` or evaluated against command policies. If a command requires authorization, execution throws `NeedsApproval` (`[src/tools/primitives.ts:119-141]()`), pausing the run loop and creating a pending approval record.

Title: Security Screening & Approval Gate Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        F["ToolExecution src/tools/primitives.ts"]
        G["toolApprovalGate src/harness/agent-tools.ts:96"]
        H["screenToolResult src/harness/agent-tools.ts:95"]
        I["NeedsApproval src/tools/primitives.ts:119"]
        J["CommandDenied src/tools/primitives.ts:136"]
    end
    F --> G
    G -->|Requires Auth| I
    G -->|Denied| J
    F --> H
    H -->|Allowed| K["Emit Tool Result"]
```
Sources: `[src/tools/primitives.ts:119-141]`, `[src/harness/agent-tools.ts:95-121]()`

---

