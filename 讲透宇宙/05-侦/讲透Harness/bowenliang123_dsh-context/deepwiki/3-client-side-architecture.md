<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 3 Client-Side Architecture · fetched 2026-11-13 -->

# Client-Side Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/browser.tsx](src/client/components/browser.tsx)
- [src/client/components/contextView.tsx](src/client/components/contextView.tsx)
- [src/client/i18n.ts](src/client/i18n.ts)
- [src/client/index.ts](src/client/index.ts)
- [src/client/services.ts](src/client/services.ts)
- [src/client/viewkit.ts](src/client/viewkit.ts)
- [tests/client/index.spec.ts](tests/client/index.spec.ts)

</details>



The client-side of `dsh-context` is a browser bundle that integrates into the DeepSeek Harness (DSH) web interface. It functions as a reactive consumer of the host-side projections, providing deep visibility into the LLM's context window, token usage, and tool execution history.

The architecture follows a **Dependency Injection** pattern using a `ViewKit` to share services (like internationalization and formatting) across components, and leverages the DSH **Slot System** to inject UI surfaces into the conversation view.

## System Overview

The client entry point registers several UI extensions using the `ctx.slots` API. It does not maintain its own data plane or perform RPC calls; instead, it consumes "projections" (reactive state streams) pushed by the host.

### Code-to-System Mapping

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Plugin Entry** | `apply(ctx: ClientCtx)` [src/client/index.ts:59-130]() | Orchestrates slot registration and service binding. |
| **Dependency Bag** | `ViewKit` [src/client/viewkit.ts:8-17]() | A shared object containing `t` (translate), formatters, and label helpers. |
| **Data Consumer** | `useProjection` [src/client/services.ts:10-15]() | Standard harness hook used to retrieve `contextTimeline` and `contextHeaders`. |
| **Main UI Slot** | `conversation.view` [src/client/index.ts:73-80]() | Registers the "Context" tab in the main chat interface. |
| **Action Slot** | `conversation.chat.assistant-actions` [src/client/index.ts:86-92]() | Injects the "Jump to Context" button into assistant messages. |

### Component Composition Flow

The following diagram illustrates how the `ContextView` orchestrates sub-components and how data flows from the harness projections into the UI.

**View Orchestration Diagram**
```mermaid
graph TD
    subgraph Harness_Space ["Harness Space (External)"]
        useProj["useProjection('contextTimeline')"]
        useHead["useProjection('contextHeaders')"]
    end

    subgraph Client_Architecture ["Client-Side Architecture"]
        VK["ViewKit (i18n, Formatters)"]
        CVB["ContextViewBody"]
        
        subgraph UI_Components ["UI Components"]
            TC["TrendChart"]
            CB["ContextBrowser"]
            FC["FileCard"]
            AG["AgentGraph"]
            SC["StatsContext"]
        end
    end

    useProj -->|"ContextTimeline"| CVB
    useHead -->|"ContextHeaders"| CVB
    VK -->|"DI"| UI_Components
    CVB --> TC
    CVB --> CB
    CVB --> FC
    CVB --> AG
    CVB --> SC
```
**Sources:** [src/client/components/contextView.tsx:46-67](), [src/client/viewkit.ts:19-31](), [src/client/index.ts:69-80]()

## Core Architectural Patterns

### ViewKit Dependency Injection
Instead of global singletons, the plugin uses `makeViewKit(t)` to create a bundle of utilities passed to component factories. This ensures that internationalization (via `DICT_ZH` and `DICT_EN`) and formatting logic are consistent across all surfaces.
**Sources:** [src/client/viewkit.ts:1-31](), [src/client/i18n.ts:8-45]()

### Slot Injection and Registration
The plugin registers itself into specific "slots" defined by the DSH framework. This allows `dsh-context` to appear as a native part of the conversation UI without modifying the core harness code.
**Sources:** [src/client/index.ts:73-105](), [src/client/services.ts:37-43]()

### Projection Consumption
The client uses `timelineOf`, `headersOf`, and `tokenUsageOf` sanitization functions to consume projections safely. If a projection is missing (e.g., on an older host), the UI degrades gracefully (e.g., showing metadata only) instead of crashing.
**Sources:** [src/client/components/contextView.tsx:70-94](), [src/client/services.ts:11-15]()

## Major UI Surfaces

The architecture is divided into several specialized modules, each detailed in its own child page:

### [Context View Tab](#3.1)
The root component for the "Context" tab. It manages the high-level layout, scroll persistence across tab switches, and coordinates the selection state between the Trend Chart and the Browser.
**Sources:** [src/client/components/contextView.tsx:46-118]()

### [Context Browser and History Inspection](#3.2)
A hierarchical explorer for the context. It joins the host's `SurfaceNode` metadata with the harness's `ConversationNodeLike` content to show actual message text and tool results. It supports lazy fetching for historical data.
**Sources:** [src/client/components/browser.tsx:18-54](), [src/client/services.ts:51-74]()

### [Trend Chart](#3.3)
A stacked-bar visualization of context composition over time. It supports toggling between "Step" and "Turn" granularity and "Total" vs "Delta" modes to visualize how context grows or is pruned.
**Sources:** [src/client/components/contextView.tsx:95-104](), [src/client/i18n.ts:52-63]()

### [Request Detail and Stats Cards](#3.4)
Detailed breakdown panels for specific requests, including `StackedBar` visualizations for token distribution and `StatsContext` for session-wide cost and timing metrics.
**Sources:** [src/client/components/contextView.tsx:56-62](), [src/client/i18n.ts:18-45]()

### [File Activity Card](#3.5)
Parses tool executions to track file reads, writes, and searches. It provides line-delta estimations and links back to the Context Browser for specific file operations.
**Sources:** [src/client/components/contextView.tsx:58](), [src/client/i18n.ts:87-105]()

### [Context Modal and /context Command](#3.6)
Implements the `/context` slash command and a floating modal overlay for quick context inspection without switching tabs.
**Sources:** [src/client/index.ts:94-105](), [src/client/i18n.ts:77]()

### [Context Jump Button](#3.7)
A small action button injected into assistant messages that allows users to "jump" directly to that specific turn within the Context tab.
**Sources:** [src/client/index.ts:85-92](), [src/client/i18n.ts:77]()

### [Agent Network Graph](#3.8)
Visualizes the delegation hierarchy when sub-agents are used. It maps parent-child relationships based on tool calls detected in the timeline.
**Sources:** [src/client/components/contextView.tsx:65](), [src/client/i18n.ts:122-136]()

---

