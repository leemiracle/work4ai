<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [docs/context-events.png](docs/context-events.png)
- [docs/context-overview.png](docs/context-overview.png)
- [docs/social-preview.png](docs/social-preview.png)
- [docs/social-preview/social-preview.html](docs/social-preview/social-preview.html)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



`dsh-context` is a technical plugin for the **DeepSeek Harness (DSH)** ecosystem designed to provide comprehensive lifecycle management and observability for LLM context windows [README.md:3-13](). It addresses the "black box" nature of agentic context by providing real-time stats, historical trends, and granular inspection of what is being sent to the model.

The plugin integrates directly into the DSH web interface, offering a dedicated **Context tab** for deep dives and a **`/context` slash command** for quick overlays during active chat sessions [README.md:33-40]().

### Core Capabilities

*   **Context Dashboard**: Visualizes token composition (System, Tools, User, Injected, Assistant, Tool Results) against the model's total window limits [README.md:61-65]().
*   **Historical Analysis**: Tracks context evolution across "turns" and "steps" with support for delta modes to see exactly what each request added or reclaimed [README.md:67-81]().
*   **Event Logging**: Records critical lifecycle events such as compactions, prunes, and model switches [README.md:100-104]().
*   **File Activity Tracking**: Bridges tool executions to file-system changes, attributing edits and reads to specific agent steps [README.md:106-106]().

### System Context Diagram

The following diagram illustrates how `dsh-context` (the `dsh-context` package) sits within the broader DSH environment, interacting with core services like `dsh-session` and `dsh-settings`.

```mermaid
graph TD
    subgraph "DSH Ecosystem"
        [dsh-session] --> |"Projections"| [dsh-context-host]
        [dsh-settings] --> |"User Config"| [dsh-context-host]
    end

    subgraph "dsh-context-plugin"
        [dsh-context-host] == "Session Projection Map" ==> [dsh-context-client]
        
        subgraph "Client Components"
            [dsh-context-client] --> [makeContextView]
            [dsh-context-client] --> [makeContextModal]
            [dsh-context-client] --> [makeContextJumpButton]
        end
    end

    [dsh-context-client] --> |"Inject Slots"| [DSH Browser UI]
```
Sources: [package.json:73-80](), [AGENTS.md:36-38]()

### Code Entity Mapping

The plugin architecture is split into a **Host** (Node.js/Cordis) side and a **Client** (Browser/React) side. They synchronize state through "Projections" defined in the shared data model.

| Feature | Host Logic (Data Provider) | Client UI (Consumer) |
| :--- | :--- | :--- |
| **Timeline History** | `contextTimeline` projection | `TrendChart`, `ContextBrowser` |
| **Current State** | `contextPressure`, `contextBreakdown` | `StackedBar`, `CurrentComposition` |
| **Detailed Content** | `contextHeaders` projection | `makeContentFetcher`, `FileCard` |
| **User Preferences** | `dsh-settings` integration | `SettingsCard` |

```mermaid
graph LR
    subgraph "Host Space (src/index.ts)"
        H1["applyTimeline (State Machine)"]
        H2["contextHeaders (Storage)"]
        H3["Token Pricing (Cost Model)"]
    end

    subgraph "Shared Space (src/shared/types.ts)"
        S1["ContextTimeline (Interface)"]
        S2["Snapshot (Type)"]
    end

    subgraph "Client Space (src/client/)"
        C1["makeContextView (Orchestrator)"]
        C2["assemble (Timeline Logic)"]
        C3["modalStore (UI State)"]
    end

    H1 -.-> S1
    S1 -.-> C2
    C2 --> C1
    H2 -.-> C2
```
Sources: [AGENTS.md:58-65](), [package.json:22-24]()

### Map to Detailed Documentation

For deep technical dives into specific subsystems, refer to the following child pages:

*   **[Getting Started](#1.1)**: Detailed instructions on installing via `dsh plugin add`, managing peer dependencies like `react` and `@deepseek-ai/cordis`, and understanding the `pnpm` workspace layout [package.json:1-115]().
*   **[Plugin Architecture](#1.2)**: Exploration of the dual-bundle system (ESM for Host, IIFE/CJS for Client), the `ViewKit` dependency injection pattern, and how the plugin registers itself into UI slots like `conversation.input.overlay` [AGENTS.md:48-53]().

---
Sources: [package.json:1-115](), [README.md:1-106](), [AGENTS.md:1-110]()

---

