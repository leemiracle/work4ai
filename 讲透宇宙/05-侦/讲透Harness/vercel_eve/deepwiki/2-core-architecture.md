<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/agent-runtime-diagram.tsx](apps/docs/components/geistdocs/agent-runtime-diagram.tsx)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [docs/concepts/execution-model-and-durability.mdx](docs/concepts/execution-model-and-durability.mdx)
- [docs/concepts/security-model.md](docs/concepts/security-model.md)
- [docs/schedules.mdx](docs/schedules.mdx)
- [docs/tools/human-in-the-loop.md](docs/tools/human-in-the-loop.md)
- [docs/tools/overview.mdx](docs/tools/overview.mdx)
- [packages/eve/src/channel/types.ts](packages/eve/src/channel/types.ts)
- [packages/eve/src/context/keys.ts](packages/eve/src/context/keys.ts)
- [packages/eve/src/execution/channel-context.ts](packages/eve/src/execution/channel-context.ts)
- [packages/eve/src/execution/eve-workflow-attributes.test.ts](packages/eve/src/execution/eve-workflow-attributes.test.ts)
- [packages/eve/src/execution/eve-workflow-attributes.ts](packages/eve/src/execution/eve-workflow-attributes.ts)
- [packages/eve/src/execution/model-call-batching.ts](packages/eve/src/execution/model-call-batching.ts)
- [packages/eve/src/execution/node-step.test.ts](packages/eve/src/execution/node-step.test.ts)
- [packages/eve/src/execution/node-step.ts](packages/eve/src/execution/node-step.ts)
- [packages/eve/src/execution/runtime-context.test.ts](packages/eve/src/execution/runtime-context.test.ts)
- [packages/eve/src/execution/runtime-context.ts](packages/eve/src/execution/runtime-context.ts)
- [packages/eve/src/execution/workflow-runtime.test.ts](packages/eve/src/execution/workflow-runtime.test.ts)
- [packages/eve/src/execution/workflow-runtime.ts](packages/eve/src/execution/workflow-runtime.ts)
- [packages/eve/src/harness/emission.test.ts](packages/eve/src/harness/emission.test.ts)
- [packages/eve/src/harness/emission.ts](packages/eve/src/harness/emission.ts)
- [packages/eve/src/harness/interruptible-stream.ts](packages/eve/src/harness/interruptible-stream.ts)
- [packages/eve/src/harness/ordered-stream-emitter.test.ts](packages/eve/src/harness/ordered-stream-emitter.test.ts)
- [packages/eve/src/harness/ordered-stream-emitter.ts](packages/eve/src/harness/ordered-stream-emitter.ts)
- [packages/eve/src/harness/step-hooks.test.ts](packages/eve/src/harness/step-hooks.test.ts)
- [packages/eve/src/harness/step-hooks.ts](packages/eve/src/harness/step-hooks.ts)
- [packages/eve/src/harness/stream-actions.ts](packages/eve/src/harness/stream-actions.ts)
- [packages/eve/src/harness/tool-call-input-errors.ts](packages/eve/src/harness/tool-call-input-errors.ts)
- [packages/eve/src/harness/tool-loop-compaction-accounting.test.ts](packages/eve/src/harness/tool-loop-compaction-accounting.test.ts)
- [packages/eve/src/harness/tool-loop.test.ts](packages/eve/src/harness/tool-loop.test.ts)
- [packages/eve/src/harness/tool-loop.ts](packages/eve/src/harness/tool-loop.ts)
- [packages/eve/src/harness/types.ts](packages/eve/src/harness/types.ts)

</details>



The Eve architecture is designed to transform a filesystem-based agent definition into a durable, stateful execution environment. It bridges the gap between high-level "Natural Language Space" (authored in Markdown and TypeScript) and a robust "Code Entity Space" powered by a durable workflow engine.

The system is composed of four primary layers that work in concert to manage the lifecycle of an agent's turn:
1.  **The Compiler & Discovery Layer**: Scans the `agent/` directory to build a static manifest of capabilities and bundles artifacts via Nitro and Rolldown.
2.  **The Runtime & Durable Workflow Engine**: Manages sessions, turns, and ensures execution persists across restarts or failures using a specialized workflow runtime [packages/eve/src/execution/workflow-runtime.ts:141-147]().
3.  **The Harness & Tool Loop**: Orchestrates the interaction between the LLM, tool execution [packages/eve/src/harness/tool-loop.ts:1-15](), and OpenTelemetry-instrumented lifecycles.
4.  **The Context & State System**: Provides a unified, type-safe way to access configuration and persistent memory via `AsyncLocalStorage` and context containers [packages/eve/src/context/keys.ts:1-20]().

### System Overview Diagram: Natural Language to Code Entity Space

The following diagram illustrates how authored files map across subsystems into runtime code entities during compilation and execution.

**Title: From Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["agent/tools/get_weather.ts"]
        NL_B["agent/instructions.md"]
        NL_C["agent/skills/review.md"]
    end

    subgraph "Compiler & Discovery"
        C_Scan["manifest.ts"]
        C_Norm["normalize-agent-config.ts"]
        C_Build["workflow-bundle/builder.ts"]
    end

    subgraph "Code Entity Space"
        CE_Tool["defineTool()"]
        CE_Runtime["createWorkflowRuntime()"]
        CE_Step["createExecutionNodeStep()"]
    end

    NL_A --> C_Scan
    NL_B --> C_Scan
    NL_C --> C_Scan
    C_Scan --> C_Norm
    C_Norm --> C_Build
    C_Build --> CE_Runtime
    CE_Runtime --> CE_Step
    CE_Step --> CE_Tool
```
**Sources:** [packages/eve/src/compiler/manifest.ts:1-40](), [packages/eve/src/compiler/normalize-agent-config.ts:1-25](), [packages/eve/src/execution/workflow-runtime.ts:141-147](), [packages/eve/src/execution/node-step.ts:88-90]()

---

## 2.1 Compiler & Discovery

The Compiler is responsible for "lifting" the files found in the `agent/` directory into a structured manifest. It treats the filesystem as the source of truth, where directory structures automatically map to system capabilities.

- **Discovery**: The system walks `agent/` to find tools, channels, skills, connections, and schedules, deriving names from their file paths [packages/eve/src/compiler/manifest.ts:10-40]().
- **Normalization**: Authored definitions are normalized into a format the runtime understands via `normalize-agent-config.ts` [packages/eve/src/compiler/normalize-agent-config.ts:1-25]().
- **Bundling**: Eve produces bundled artifacts leveraging Nitro and Rolldown to create integration outputs [packages/eve/src/internal/workflow-bundle/builder.ts:1-50]().

For details, see [Compiler & Discovery](#2.1).

**Sources:** [packages/eve/src/compiler/manifest.ts:1-60](), [packages/eve/src/compiler/normalize-agent-config.ts:1-25](), [packages/eve/src/internal/workflow-bundle/builder.ts:1-100]()

---

## 2.2 Execution Model & Durable Sessions

Eve treats every interaction as part of a **Durable Session**. It uses a workflow engine (`createWorkflowRuntime`) to ensure that if a process crashes or an agent is "parked" (waiting for a human approval or an OAuth callback), it can resume exactly where it left off [packages/eve/src/execution/workflow-runtime.ts:141-147]().

- **Hierarchy**: Interactions are managed through a session/turn/step hierarchy [packages/eve/src/channel/types.ts:65-94](). Follow-up messages run as ordinary turns while approvals stay open.
- **Workflow Runtime**: Core execution relies on workflow primitives in `workflow-runtime.ts`, maintaining session resumability across deployment upgrades [packages/eve/src/execution/workflow-runtime.ts:113-117]().
- **Message Delivery**: The runtime manages payload delivery and concurrency policies [packages/eve/src/execution/workflow-runtime.ts:12-24]().

For details, see [Execution Model & Durable Sessions](#2.2).

**Sources:** [packages/eve/src/execution/workflow-runtime.ts:1-147](), [packages/eve/src/channel/types.ts:65-94]()

---

## 2.3 Harness & Tool Loop

The **Harness** (`createToolLoopHarness`) is the core engine driving multi-step LLM interactions, executing tool calls defined via `defineTool`, and handling interrupts like `needsApproval` [packages/eve/src/harness/tool-loop.ts:65-90]().

**Title: Harness Execution & Tool Dispatch Flow**
```mermaid
sequenceDiagram
    participant H as "createToolLoopHarness"
    participant T as "ToolLoopAgent (AI SDK)"
    participant E as "executeTool"
    participant O as "SessionInstrumentation"

    H->>T: "generate() / stream()"
    T-->>H: "TypedToolCall"
    H->>O: "prepareExecution()"
    H->>E: "execute(input, ctx)"
    E-->>H: "ToolResult / Yield"
    H->>O: "flush()"
```

- **Tool Loop**: Orchestrates model generation and tool execution, managing state changes and error recovery [packages/eve/src/harness/tool-loop.ts:1-185]().
- **Prompt Management & Compaction**: Handles message normalization, token accounting, and compaction thresholds [packages/eve/src/harness/tool-loop.ts:78-83]().

For details, see [Harness & Tool Loop](#2.3).

**Sources:** [packages/eve/src/harness/tool-loop.ts:1-185](), [packages/eve/src/execution/node-step.ts:88-125]()

### 2.3.1 Compaction & Message History

When message histories grow large, the harness evaluates compaction triggers using token counters (`shouldCompact`, `compactMessages`) to preserve essential system state while pruning redundant conversational turns [packages/eve/src/harness/tool-loop.ts:78-83]().

For details, see [Compaction & Message History](#2.3.1).

**Sources:** [packages/eve/src/harness/tool-loop.ts:78-83]()

---

## 2.4 Context System & Durable State

The **Context System** provides dependency injection and container state management via `ContextContainer` backed by `AsyncLocalStorage` (`contextStorage`) [packages/eve/src/harness/tool-loop.ts:15-25]().

- **Seed Keys**: Serializable context values such as `AuthKey`, `SessionIdKey`, and `ContinuationTokenKey` flow across workflow step boundaries [packages/eve/src/context/keys.ts:75-90]().
- **Durable State**: State maps and per-session attributes are preserved across restarts and accessible to agent components [packages/eve/src/harness/types.ts:79-100]().

For details, see [Context System & Durable State](#2.4).

**Sources:** [packages/eve/src/context/keys.ts:1-147](), [packages/eve/src/harness/types.ts:79-100]()

---

## 2.5 Tracing, Instrumentation & Observability

Eve integrates OpenTelemetry to record granular spans across sessions, turns, attempts, and actions (`createWorkflowAttributes`, `SessionTraceSeedKey`) [packages/eve/src/execution/eve-workflow-attributes.ts:1-44]().

- **Span Contracts**: Standardized attribute emission ensures clean trace hierarchies across subagents and workers [packages/eve/src/execution/eve-workflow-attributes.ts:16-34]().
- **Local Storage & Viewers**: Captures traces locally with content redaction policies for CLI and TUI inspection [packages/eve/src/execution/eve-workflow-attributes.ts:105-122]().

For details, see [Tracing, Instrumentation & Observability](#2.5).

**Sources:** [packages/eve/src/execution/eve-workflow-attributes.ts:1-122]()

### 2.5.1 OTel Provider & Span Contracts

Manages sampling decisions, parent trace context propagation, and content visibility controls (`isWorkflowTraceContentVisible`) for structured telemetry [packages/eve/src/execution/eve-workflow-attributes.ts:105-122]().

For details, see [OTel Provider & Span Contracts](#2.5.1).

**Sources:** [packages/eve/src/execution/eve-workflow-attributes.ts:105-122]()

### 2.5.2 Local Traces & Trace Viewer

Provides local tracing runtimes, attribute redaction helpers, and reader integration supporting inspection commands [packages/eve/src/execution/workflow-runtime.ts:141-177]().

For details, see [Local Traces & Trace Viewer](#2.5.2).

**Sources:** [packages/eve/src/execution/workflow-runtime.ts:141-177]()

---

## 2.6 Dev Server & Runtime Artifacts

The local development workflow (`eve dev`) coordinates file watchers, source snapshots, rebuild coordination via Nitro, and hosts the development workflow server process.

For details, see [Dev Server & Runtime Artifacts](#2.6).

**Sources:** [packages/eve/src/execution/workflow-runtime.ts:1-60]()

---

