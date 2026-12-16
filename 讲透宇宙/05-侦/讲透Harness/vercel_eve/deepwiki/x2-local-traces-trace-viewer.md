<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · extra page Local Traces & Trace Viewer · fetched 2026-11-13 -->

# Local Traces & Trace Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/eve/src/cli/commands/trace.integration.test.ts](packages/eve/src/cli/commands/trace.integration.test.ts)
- [packages/eve/src/cli/commands/trace.ts](packages/eve/src/cli/commands/trace.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-content.test.ts](packages/eve/src/cli/dev/tui/traces/trace-content.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-content.ts](packages/eve/src/cli/dev/tui/traces/trace-content.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-conversation.test.ts](packages/eve/src/cli/dev/tui/traces/trace-conversation.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts](packages/eve/src/cli/dev/tui/traces/trace-conversation.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-store.ts](packages/eve/src/cli/dev/tui/traces/trace-store.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-view.test.ts](packages/eve/src/cli/dev/tui/traces/trace-view.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-view.ts](packages/eve/src/cli/dev/tui/traces/trace-view.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.test.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-session.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.test.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-state.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts)
- [packages/eve/src/instrumentation/content.test.ts](packages/eve/src/instrumentation/content.test.ts)
- [packages/eve/src/instrumentation/content.ts](packages/eve/src/instrumentation/content.ts)
- [packages/eve/src/instrumentation/memory.ts](packages/eve/src/instrumentation/memory.ts)
- [packages/eve/src/public/instrumentation/index.ts](packages/eve/src/public/instrumentation/index.ts)
- [packages/eve/src/tracing/content-attributes.test.ts](packages/eve/src/tracing/content-attributes.test.ts)
- [packages/eve/src/tracing/content-attributes.ts](packages/eve/src/tracing/content-attributes.ts)
- [packages/eve/src/tracing/content-span-processor.test.ts](packages/eve/src/tracing/content-span-processor.test.ts)
- [packages/eve/src/tracing/content-span-processor.ts](packages/eve/src/tracing/content-span-processor.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.test.ts](packages/eve/src/tracing/install-instrumentation-runtime.test.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.ts](packages/eve/src/tracing/local-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-trace-reader.ts](packages/eve/src/tracing/local-trace-reader.ts)
- [packages/eve/src/tracing/local-traces.test.ts](packages/eve/src/tracing/local-traces.test.ts)
- [packages/eve/src/tracing/local-traces.ts](packages/eve/src/tracing/local-traces.ts)
- [packages/eve/src/tracing/otel-declaration.test.ts](packages/eve/src/tracing/otel-declaration.test.ts)
- [packages/eve/src/tracing/sampled-trace.test.ts](packages/eve/src/tracing/sampled-trace.test.ts)
- [packages/eve/test/tui-client/tui-traces.ts](packages/eve/test/tui-client/tui-traces.ts)
- [research/channel-audience-content-policy.md](research/channel-audience-content-policy.md)
- [research/provider-neutral-local-observability.md](research/provider-neutral-local-observability.md)

</details>



## Purpose & Scope

This page covers the local instrumentation runtime, content attribute redaction policies, the local trace reader, the `eve traces` CLI command set, and the architecture of the full-screen Terminal UI (TUI) trace viewer. Eve’s local tracing subsystem captures OTel-compatible telemetry spans during development, persists them to disk under `.eve/traces/v1`, and provides both command-line inspection and interactive conversation-tree navigation.

Sources: `packages/eve/src/tracing/local-instrumentation-runtime.ts:1-40` [packages/eve/src/tracing/local-instrumentation-runtime.ts](), `packages/eve/src/cli/commands/trace.ts:1-20` [packages/eve/src/cli/commands/trace.ts]()

---

## Local Instrumentation Runtime & Storage

During `eve dev` execution, the local instrumentation runtime initializes a span processor (`createLocalTracesProcessor`) that intercepts OTel spans and flushes them to local segment files under `.eve/traces/v1` [packages/eve/src/tracing/local-instrumentation-runtime.ts:18-39](), [packages/eve/src/cli/commands/trace.ts:19](). 

The runtime configures a zero-config local policy (`localTracePolicy`) which admits all development sessions [packages/eve/src/tracing/local-instrumentation-runtime.ts:14-16](). When sessions complete or fail, conversation traces are released or retained according to store retention rules [packages/eve/src/tracing/install-instrumentation-runtime.test.ts:131-161]().

```mermaid
graph TD
  subgraph "Runtime & OTel Pipeline"
    A["Agent Execution"] -->|Spans| B["otel() Trace Policy"]
    B -->|Managed Pipeline| C["createLocalTracesProcessor"]
  end
  subgraph "Filesystem Storage"
    C -->|Segment Files| D[".eve/traces/v1/"]
  end
  
  classDef default stroke:#000,fill:#fff;
```
*Figure 1: Data flow from agent execution spans to local filesystem storage.*

Sources: `packages/eve/src/tracing/local-instrumentation-runtime.ts:1-40` [packages/eve/src/tracing/local-instrumentation-runtime.ts](), `packages/eve/src/tracing/install-instrumentation-runtime.test.ts:130-161` [packages/eve/src/tracing/install-instrumentation-runtime.test.ts]()

---

## Content Attribute Redaction & Policies

Content policies manage whether inputs and outputs are recorded into local traces. By default, local traces retain conversation prompt text, tool arguments, reasoning, and tool results [packages/eve/src/tracing/local-traces.test.ts:79-85](). 

Authors can control redaction via environment variables such as `EVE_TRACES_CONTENT=off`, which maps to full local redaction (`recordInputs: false`, `recordOutputs: false`) [packages/eve/src/tracing/local-traces.test.ts:103-110](), or programmatically via span export policies (`redactSpanInputs()`, `redactSpanOutputs()`) [research/channel-audience-content-policy.md:122-138]().

```mermaid
graph TD
  subgraph "Content Policy Space"
  E["resolveLocalTracesContent"] -->|EVE_TRACES_CONTENT=off| F["Redact Inputs & Outputs"]
  E -->|Default / on| G["Retain Full Content"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 2: Content attribute redaction decision tree.*

Sources: `packages/eve/src/tracing/local-traces.test.ts:79-111` [packages/eve/src/tracing/local-traces.test.ts](), `research/channel-audience-content-policy.md:120-138` [research/channel-audience-content-policy.md]()

---

## Local Trace Reader & CLI Commands (`eve traces`)

The local trace reader (`listLocalTraces`, `resolveLocalTraces`) scans `.eve/traces/v1`, parses OTLP JSON segment files, groups spans by `traceId` and `conversationId`, and orders them chronologically [packages/eve/src/cli/commands/trace.ts:35-75](), [packages/eve/src/cli/commands/trace.integration.test.ts:21-52]().

The `eve traces` CLI exposes commands to list and show traces:
- `eve traces ls`: Outputs a tabular list of captured traces (Trace ID, Conversation, Agent, Started, Duration, Spans) [packages/eve/src/cli/commands/trace.ts:77-127]().
- `eve traces show [reference]`: Renders a structured span tree, token counts, model names, and cost estimations for a given trace ID, session ID, or unambiguous prefix [packages/eve/src/cli/commands/trace.ts:35-65], [129-164]().

```mermaid
graph TD
  subgraph "CLI Command Space"
  H["runTraceListCommand"] -->|Calls| I["listLocalTraces"]
  J["runTraceShowCommand"] -->|Calls| K["resolveLocalTraces"]
  K -->|Filters Spans| L["renderSpanTree"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 3: CLI trace command execution path.*

Sources: `packages/eve/src/cli/commands/trace.ts:35-164` [packages/eve/src/cli/commands/trace.ts](), `packages/eve/src/cli/commands/trace.integration.test.ts:21-78` [packages/eve/src/cli/commands/trace.integration.test.ts]()

---

## Full-Screen TUI Trace Viewer Architecture

The interactive terminal UI (TUI) trace viewer provides a conversation-oriented visualization of local traces [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:1-7](). Instead of a latency waterfall, traces are re-told as an alternating flow of user messages, assistant replies, reasoning blocks, and tool calls [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:60-87]().

### Core Modules & State Machine

- **`TraceViewerSession`**: Manages store polling, key events, mouse drag selection, and frame painting [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts:1-146]().
- **`reduceTraceViewerKey`**: Pure reducer handling navigation (`j`/`k`, `up`/`down`, `home`/`end`), drawer toggling (`enter`), and panel focus shifting (`tab`) [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts:96-176]().
- **`renderTraceViewer`**: Pure frame renderer composing the header, conversation timeline, optional detail drawer, and footer [packages/eve/src/cli/dev/tui/traces/trace-view.ts:69-123]().
- **`buildConversationItems`**: Maps raw OTel spans (`agent.turn`, `agent.channel.delivery`, `ai.streamText.doStream`, `agent.action`) into structured `ConversationItem` records [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:60-173]().

```mermaid
graph TD
  subgraph "TUI View & State Architecture"
  M["TraceViewerSession"] -->|Dispatches Keys| N["reduceTraceViewerKey"]
  N -->|Updates State| O["renderTraceViewer"]
  O -->|Builds Flow| P["buildConversationItems"]
  P -->|Reads Spans| Q["LocalTraceReader"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 4: TUI Trace Viewer state and rendering flow.*

Sources: `packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:60-173` [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts](), `packages/eve/src/cli/dev/tui/traces/trace-view.ts:69-123` [packages/eve/src/cli/dev/tui/traces/trace-view.ts](), `packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts:96-176` [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts](), `packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts:60-146` [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts]()

---

