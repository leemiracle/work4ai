# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cordis.patch.yml](cordis.patch.yml)
- [docs/social-preview/generate.ts](docs/social-preview/generate.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [scripts/publish.sh](scripts/publish.sh)
- [scripts/register.sh](scripts/register.sh)
- [tsdown.config.ts](tsdown.config.ts)

</details>



This page covers the installation, registration, and first-run setup for `dsh-context`. It details how the plugin integrates into a DeepSeek Harness (DSH) deployment through the Cordis loader and the specific workspace requirements for development.

## Installation and Registration

`dsh-context` is distributed as a standard DSH plugin. Installation can be performed via the `dsh` CLI, which handles fetching the package and updating the local profile configuration.

### CLI Installation
To install the plugin into the `web` profile of a DSH deployment:
```sh
dsh plugin --profile web add dsh-context
```
[README.md:19-21]()

### Registration Mechanism
The plugin is registered via a `cordis.patch.yml` file. This file acts as a bundle patch layer that instructs the Cordis loader to initialize the plugin.

| Key | Value | Description |
| :--- | :--- | :--- |
| `id` | `dsh-context` | Unique identifier for the plugin instance. |
| `name` | `dsh-context` | The display name used within the Cordis service registry. |

[cordis.patch.yml:4-6]()

## Development Environment Setup

The project uses a `pnpm` workspace layout to manage dependencies and build scripts.

### Workspace Configuration
The `pnpm-workspace.yaml` ensures that the project is treated as its own workspace root, preventing `pnpm` from traversing upward into parent directories during installation.

```yaml
packages:
  - .

allowBuilds:
  esbuild: true
```
[pnpm-workspace.yaml:1-8]()

### Peer Dependencies
The plugin relies on several core DSH and DeepSeek-AI packages as peer dependencies. These must be provided by the host environment (the DSH deployment).

*   **Cordis Core**: `@deepseek-ai/cordis` (`^4.0.1`) [package.json:74]()
*   **DSH Primitives**: `@deepseek-ai/dsh-client-ui-primitives` (`>=0.1.1-rc.2`) [package.json:75]()
*   **Session Management**: `@deepseek-ai/dsh-session` (`>=0.1.1-rc.2`) [package.json:76]()
*   **Settings System**: `@deepseek-ai/dsh-settings` (`>=0.1.1-rc.2`) [package.json:77]()
*   **UI Framework**: `react` (`^18.3.1`) [package.json:79]()

### Local Development Registration
For local development, the `scripts/register.sh` script automates the process of removing any existing `dsh-context` installation and adding the current local directory as a plugin to the DSH `web` profile.

```sh
dsh plugin --profile web remove dsh-context || true
dsh plugin --profile web add .
```
[scripts/register.sh:13-14]()

## System Integration Diagram

The following diagram illustrates how the `dsh-context` source code bridges into the DSH runtime environment via the `cordis.patch.yml` and the `package.json` manifests.

### Plugin Registration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs dsh plugin add"]
    end

    subgraph "Code Entity Space"
        DSH_CLI["DSH CLI"]
        PatchFile["cordis.patch.yml"]
        PkgJson["package.json"]
        HostEntry["lib/index.js (Host)"]
        ClientEntry["lib/client.js (Client)"]
    end

    User --> DSH_CLI
    DSH_CLI -- "Reads patch" --> PatchFile
    PatchFile -- "Inserts id" --> DSH_Context_ID["id: dsh-context"]
    DSH_CLI -- "Parses dsh config" --> PkgJson
    PkgJson -- "Locates Host" --> HostEntry
    PkgJson -- "Locates Client" --> ClientEntry
    
    DSH_Context_ID --> Cordis_Loader["Cordis Loader"]
    HostEntry --> Cordis_Loader
    ClientEntry --> Browser_Runtime["Browser Runtime"]
```
Sources: [package.json:46-59](), [cordis.patch.yml:1-6](), [scripts/register.sh:8-14]()

## Build and Artifact Layout

The project uses `tsdown` to produce two distinct bundles: one for the Node.js host and one for the browser client.

### Bundle Structure
*   **Host Bundle**: Located at `lib/index.js`. It is an ESM bundle that includes production dependencies defined in `package.json`. [package.json:15](), [tsdown.config.ts:39-41]()
*   **Client Bundle**: Located at `lib/client.js`. It is an IIFE/CJS factory bundle that treats platform modules (like `react` and `@deepseek-ai/dsh-client-ui-slots`) as externals. [package.json:26](), [tsdown.config.ts:18-23]()

### Platform Externals Mapping
The browser bundle explicitly excludes specific modules to avoid duplication with the DSH shell.

| Platform Module | Source in DSH |
| :--- | :--- |
| `react` | Browser Global / Injected Require |
| `@deepseek-ai/cordis` | Browser Global / Injected Require |
| `@deepseek-ai/dsh-client-ui-slots` | Browser Global / Injected Require |
| `@deepseek-ai/dsh-client-ui-primitives` | Browser Global / Injected Require |

Sources: [tsdown.config.ts:18-23](), [package.json:50-58]()

## First-Run Verification

Once installed, the plugin should be verified by starting the DSH web interface:
1.  Run `dsh web`. [README.md:29]()
2.  Open the browser to the DSH URL.
3.  Navigate to any session and verify the presence of the **Context / 上下文** tab. [README.md:43-45]()
4.  Type `/context` in the chat composer to verify the slash command registration. [README.md:38]()

### Build Pipeline Diagram
This diagram shows the relationship between source entities and the final artifacts consumed by DSH.

```mermaid
graph LR
    subgraph "Source (src/)"
        HostSrc["host/index.ts"]
        ClientSrc["client/index.tsx"]
        Styles["styles/*.css"]
    end

    subgraph "Build Tooling"
        TSDown["tsdown.config.ts"]
        CSSPlugin["dsh-css-modules-inline"]
    end

    subgraph "Artifacts (lib/)"
        HostLib["index.js (ESM)"]
        ClientLib["client.js (IIFE)"]
    end

    HostSrc --> TSDown
    ClientSrc --> TSDown
    Styles --> CSSPlugin
    CSSPlugin --> TSDown
    TSDown --> HostLib
    TSDown --> ClientLib
```
Sources: [tsdown.config.ts:6-7](), [tsdown.config.ts:88-90](), [package.json:33-34]()

## Technical Requirements Summary

| Requirement | Value |
| :--- | :--- |
| **Node.js** | Supported by `@types/node ^26.2.0` [package.json:97]() |
| **Package Manager** | `pnpm@11.9.0` [package.json:114]() |
| **DSH Version** | `>=0.1.1-rc.2` (via peer dependencies) [package.json:75-77]() |
| **License** | Apache-2.0 [LICENSE:1-3]() |

Sources: [package.json:1-115](), [pnpm-workspace.yaml:1-22]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/client/components/events.tsx](src/client/components/events.tsx)
- [src/client/components/nodes.tsx](src/client/components/nodes.tsx)
- [src/client/index.ts](src/client/index.ts)
- [src/client/services.ts](src/client/services.ts)
- [src/host/config.ts](src/host/config.ts)
- [src/host/index.ts](src/host/index.ts)
- [tests/client/components/events.spec.ts](tests/client/components/events.spec.ts)
- [tests/client/index.spec.ts](tests/client/index.spec.ts)

</details>



The `dsh-context` plugin follows a distributed architecture split between a **Host** half (running in the Node.js Cordis environment) and a **Client** half (running in the browser). This separation ensures that heavy data processing and session state persistence occur on the server, while the browser remains responsive by consuming pre-folded data projections.

## Dual-Half Structure

The plugin is delivered as a single package but operates in two distinct environments:

1.  **Host Half (Node.js/Cordis):**
    *   Acts as a standard Cordis plugin `apply(ctx, config)` [src/host/index.ts:37-46]().
    *   Registers **Session Projections** that fold the raw session event log into optimized views [src/host/index.ts:43-44]().
    *   Handles long-term data retention and token cost estimation.
2.  **Client Half (Browser Bundle):**
    *   Injected into the harness web interface via the `window.__ModuleLoader__` [src/client/index.ts:18-19]().
    *   Registers UI components into specific **Slots** (e.g., the "Context" tab) [src/client/index.ts:73-80]().
    *   Consumes data solely through the `useProjection` hook, avoiding direct RPC calls for primary data [src/client/index.ts:9-14]().

### System Component Map

The following diagram maps high-level concepts to their specific code entities:

**Entity Mapping: Host to Client**
```mermaid
graph TD
    subgraph "Host Space (Cordis)"
        A["apply(ctx, config)"] -- "registers" --> B["sessionProjections"]
        B -- "defines" --> C["contextTimeline"]
        B -- "defines" --> D["contextHeaders"]
        E["Config Schema"] -- "validates" --> A
    end

    subgraph "Communication (Session Projection)"
        C -- "pushed state" --> F["useProjection('contextTimeline')"]
        D -- "pushed state" --> G["useProjection('contextHeaders')"]
    end

    subgraph "Client Space (React/ViewKit)"
        H["apply(ctx)"] -- "injects" --> I["SlotsService"]
        I -- "renders" --> J["ContextView"]
        F --> J
        G --> K["ContextBrowser"]
        J -- "composes" --> K
    end

    style A stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
**Sources:** [src/host/index.ts:27-46](), [src/client/index.ts:59-105](), [src/client/services.ts:1-11]()

---

## Data Flow: Session Projections

Communication between the Host and Client is driven by **Projections**. Instead of the client requesting data (Pull), the Host "folds" the event log whenever it changes and pushes the resulting snapshot to the client (Push).

*   **`contextTimeline`**: Provides the historical sequence of requests, token usage deltas, and context events (compaction, model switches) [src/shared/types.ts]().
*   **`contextHeaders`**: Provides the metadata for the context composition (which plugins or tools contributed what content) [src/host/index.ts:44]().

### Projection Data Pipeline
```mermaid
sequenceDiagram
    participant H as "Host (Timeline Projection)"
    participant S as "Session Event Log"
    participant C as "Client (ContextView)"

    S->>H: "New Event (Message/Tool)"
    Note over H: "applyTimeline(state, event)"
    H->>H: "Fold into TimelineState"
    H->>C: "Push Snapshot (useProjection)"
    C->>C: "Re-render UI Components"
```
**Sources:** [src/host/index.ts:5-14](), [src/client/index.ts:9-14]()

---

## UI Surface Injection Model

The client-side UI is integrated into the DeepSeek Harness through a **Slot-Injection** model. The plugin does not own the page; it registers components to be rendered by the harness at specific extension points.

| Slot Name | Purpose | Implementation |
| :--- | :--- | :--- |
| `conversation.view` | Main tab beside "Chat" and "Trajectory" | `ContextView` [src/client/index.ts:73-80]() |
| `conversation.chat.assistant-actions` | Jump-to-context button in message rows | `ContextJump` [src/client/index.ts:85-92]() |
| `conversation.input.overlay` | The `/context` command dialog | `ContextModal` [src/client/index.ts:98-105]() |
| `settings.plugin.item` | Per-user display preferences | `SettingsCard` [src/client/index.ts:117-128]() |

### UI Composition Architecture
The plugin uses a `ViewKit` factory pattern to inject dependencies (like translation functions and formatting utilities) into components.

**Component Hierarchy and Injection**
```mermaid
graph TD
    subgraph "Client Entry (apply)"
        A["makeViewKit(t)"] --> B["makeContextView"]
        A --> C["makeContextModal"]
        A --> D["makeContextJumpButton"]
    end

    subgraph "ContextView Composition"
        B --> E["TrendChart"]
        B --> F["ContextBrowser"]
        F --> G["FileCard"]
        F --> H["EventList"]
    end

    subgraph "External Seams"
        I["SlotsService"] -- "registers" --> B
        J["LocaleService"] -- "provides t" --> A
    end
```
**Sources:** [src/client/index.ts:69-105](), [src/client/services.ts:37-43](), [src/client/components/events.tsx:71-73]()

---

## Configuration and Retention

The Host behavior is governed by the `Config` schema [src/host/config.ts:46-55](). These settings control the **Retention Bounds** of the projection to prevent memory leaks in long-running sessions.

*   **`maxRequestSteps`**: Hard limit on how many historical steps are kept (Default: 1500) [src/host/config.ts:35]().
*   **`maxKeptTurns`**: Limits the history to a specific number of whole conversation turns (Default: 300) [src/host/config.ts:36]().
*   **`maxNodes`**: Caps the number of surface nodes (content contributors) tracked in the live context (Default: 2000) [src/host/config.ts:38]().

**Sources:** [src/host/config.ts:1-61]()

---

# Page: Host-Side Architecture

# Host-Side Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/events.tsx](src/client/components/events.tsx)
- [src/client/components/nodes.tsx](src/client/components/nodes.tsx)
- [src/host/config.ts](src/host/config.ts)
- [src/host/fold.ts](src/host/fold.ts)
- [src/host/headers.ts](src/host/headers.ts)
- [src/host/index.ts](src/host/index.ts)
- [src/host/timeline.ts](src/host/timeline.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [tests/client/components/events.spec.ts](tests/client/components/events.spec.ts)
- [tests/host/headers.spec.ts](tests/host/headers.spec.ts)
- [tests/host/index.spec.ts](tests/host/index.spec.ts)

</details>



The Host-side architecture of `dsh-context` is built as a **Cordis plugin** that operates as a data-processing engine for session history [src/host/index.ts:4-9](). It transforms the raw, durable event log of a session into structured **projections** that the client can consume for visualization [src/host/timeline.ts:4-13]().

The plugin is designed to be "pure" and "incremental": it reacts to session events, updates a plain-JSON state, and relies on the harness's projection registry to handle persistence and delivery [src/host/timeline.ts:15-18]().

### Core Projection Units

The plugin registers two primary projection units on the `ctx.sessionProjections` service [src/host/index.ts:43-44]().

| Unit Key | Purpose | Data Characteristics |
| :--- | :--- | :--- |
| `contextTimeline` | The main data plane containing the current surface, request history, and token metrics [src/shared/types.ts:22-28](). | High frequency; updated on almost every message or tool event. |
| `contextHeaders` | Metadata for request epochs (system prompts and tool schemas) [src/shared/types.ts:30-37](). | Low frequency; updated only when the context structure changes. |

For details on how the timeline is folded, see [Session Projection and Event Folding](#2.1).
For details on header tracking, see [Context Headers Projection](#2.2).

### System Integration

The following diagram illustrates how the Host-side components interact with the Cordis `Context` and the `SessionStore`.

**Host Entity Interaction Map**
```mermaid
graph TD
    subgraph "Cordis Context (ctx)"
        Registry["sessionProjections Registry"]
        Cache["sessionProjectionCache"]
        Settings["dsh-settings Service"]
    end

    subgraph "dsh-context Host Plugin"
        Apply["apply(ctx, config)"]
        TimelineDef["contextTimeline Definition"]
        HeadersDef["contextHeaders Definition"]
        Attr["createToolAttribution"]
        Fold["applyTimeline (Fold Engine)"]
    end

    Log[("@deepseek-ai/dsh-session Log")]

    Apply -->|registers| TimelineDef
    Apply -->|registers| HeadersDef
    Apply -->|installs| Settings
    
    TimelineDef -->|uses| Fold
    HeadersDef -->|uses| Attr
    
    Registry -->|drives| TimelineDef
    TimelineDef -->|incremental updates| Cache
    Log -->|source events| Registry
```
Sources: [src/host/index.ts:37-46](), [src/host/timeline.ts:4-13](), [src/host/fold.ts:5-9]()

### Event Folding and State Management

The `applyTimeline` function acts as a state machine that processes `TimelineEvent` envelopes [src/host/fold.ts:6-9](). It maintains a `TimelineState` which includes:
*   **Surface Nodes**: A representation of what the model currently "sees" [src/host/fold.ts:65-66]().
*   **Request Records**: A historical log of token usage per step [src/host/fold.ts:84]().
*   **Cost and Timing**: Cumulative session metrics that persist even after history is trimmed [src/host/fold.ts:95-109]().

The state is strictly kept as **plain JSON** to ensure it remains serializable for the projection cache [src/host/fold.ts:15-16]().

### Configuration and Retention

The plugin accepts a `Config` block that defines retention bounds to prevent unbounded memory growth in long-running sessions [src/host/config.ts:8-13]().

*   **`maxKeptTurns`**: Trims the timeline to the most recent whole turns (default: 300) [src/host/config.ts:36]().
*   **`maxNodes`**: Limits the number of active surface nodes shipped to the client (default: 2000) [src/host/config.ts:38]().
*   **`maxArchiveNodes`**: Caps the number of removed nodes kept for historical reconstruction (default: 400) [src/host/config.ts:39]().

For details on configuration parameters, see [Host Configuration and Settings](#2.4).

### Token Estimation and Pricing

Since the host must provide real-time feedback before the model provider returns official usage, it employs a **Shadow Price Protocol** and heuristic estimators [src/host/fold.ts:18-19]().

*   **Message Estimation**: Estimates tokens for text and images [src/host/pricing.ts:26-29]().
*   **Tool Schema Pricing**: Estimates the cost of tool definitions in the system header [src/host/headers.ts:128]().
*   **DeepSeek V4 Cost Model**: Calculates session costs based on peak/off-peak periods [src/host/fold.ts:95-101]().

For details on the pricing logic, see [Token Pricing and Cost Estimation](#2.3).

### Data Flow: Log to Wire
This diagram shows the transformation of a raw `SessionEvent` into the `ContextTimeline` wire format.

**Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Natural Language / User Space"
        UserMsg["User sends 'Hi'"]
        AgentResp["Agent uses 'bash'"]
    end

    subgraph "Code Entity Space (Host)"
        SE["SessionEvent"]
        TE["TimelineEvent"]
        TS["TimelineState"]
        WV["ContextTimeline (Wire View)"]
        
        SE -->|Envelope| TE
        TE -->|applyTimeline| TS
        TS -->|buildTimelineView| WV
    end

    subgraph "Pricing Utilities"
        EM["estimateMessage"]
        ET["estimateToolSchema"]
    end

    TE -.->|calculates tokens| EM
    TE -.->|calculates tokens| ET
```
Sources: [src/host/fold.ts:45-51](), [src/host/timeline.ts:168-171](), [src/shared/types.ts:131-134](), [src/host/pricing.ts:26-27]()

### Subsystems
*   [Session Projection and Event Folding](#2.1) — The state machine logic and retention strategy.
*   [Context Headers Projection](#2.2) — Epoch tracking and split-fetch content retrieval.
*   [Token Pricing and Cost Estimation](#2.3) — Heuristics and model-specific pricing.
*   [Host Configuration and Settings](#2.4) — Cordis configuration and per-user preferences.

---

# Page: Session Projection and Event Folding

# Session Projection and Event Folding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/compat.ts](src/host/compat.ts)
- [src/host/fold.ts](src/host/fold.ts)
- [src/host/timeline.ts](src/host/timeline.ts)
- [src/host/toolSources.ts](src/host/toolSources.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [tests/host/fold-retention.spec.ts](tests/host/fold-retention.spec.ts)
- [tests/host/fold-timing.spec.ts](tests/host/fold-timing.spec.ts)
- [tests/host/fold-view.spec.ts](tests/host/fold-view.spec.ts)
- [tests/host/helpers/projection.ts](tests/host/helpers/projection.ts)
- [tests/host/timeline.spec.ts](tests/host/timeline.spec.ts)

</details>



The `contextTimeline` projection unit serves as the primary data plane for the plugin. It implements a state machine that replays a session's durable event log into a structured history of context composition, model-visible surfaces, and resource usage metrics [src/host/fold.ts:2-9]().

## Projection Lifecycle

Unlike traditional RPC-based plugins, `dsh-context` integrates directly with the DeepSeek Harness (DSH) session projection registry. The host half defines a pure mathematical unit consisting of `init`, `apply`, and `view` functions [src/host/timeline.ts:4-18]().

### Data Flow
1.  **Ingestion**: The harness drives `applyTimeline` for every committed `session/event` [src/host/fold.ts:6-7]().
2.  **Transformation**: The state machine updates the `TimelineState` (a plain JSON structure) [src/host/fold.ts:15]().
3.  **Persistence**: The framework persists this state in the `projectionCache` [src/host/timeline.ts:9]().
4.  **Delivery**: The `buildTimelineView` function transforms the internal state into a `Snapshot` wire format, which is pushed to the client via `session/projection` frames [src/host/timeline.ts:11-13]().

### Entity Mapping
The following diagram bridges the natural language concepts to the specific code entities implementing the projection logic.

**Projection Mapping: Logic to Code Entities**
```mermaid
graph TD
    subgraph "Host Runtime"
        Event["SessionEvent (dsh-session)"] --> Apply["applyTimeline() [src/host/fold.ts]"]
        Apply --> State["TimelineState [src/host/fold.ts]"]
        State --> View["buildTimelineView() [src/host/fold.ts]"]
    end

    subgraph "Data Contracts"
        State -- "Checkpointed as" --> StateSchema["timelineStateSchema [src/host/timeline.ts]"]
        View -- "Validated by" --> ViewSchema["contextTimelineSchema [src/host/timeline.ts]"]
        View -- "Shared as" --> Wire["ContextTimeline (Snapshot) [src/shared/types.ts]"]
    end

    subgraph "Registry"
        Def["ProjectionDefinition [src/host/compat.ts]"]
        Def --> |"Registers"| Key["'contextTimeline'"]
    end
```
Sources: [src/host/fold.ts:22-51](), [src/host/timeline.ts:29-171](), [src/shared/types.ts:21-43](), [src/host/compat.ts:37-57]()

## TimelineState Structure

The `TimelineState` is the source of truth for a session's history. It is designed to be losslessly JSON-serializable to meet the `projectionCache` requirements [src/host/fold.ts:71-75]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `surface` | `SurfaceNode[]` | The current model-visible context, ordered oldest to newest [src/host/fold.ts:65-66](). |
| `requests` | `RequestRecord[]` | History of LLM requests, including token breakdowns and metadata [src/host/fold.ts:84](). |
| `events` | `ContextEventRecord[]` | Log of context-altering events (compaction, mode changes) [src/host/fold.ts:85](). |
| `archived` | `SurfaceNode[]` | Stamped copies of nodes removed by compaction, used for historical reconstruction [src/host/fold.ts:93](). |
| `timing` | `TimingTotals` | Cumulative session durations (LM time, wall time, tool execution) [src/host/fold.ts:109](). |
| `cost` | `SessionCostUsage` | Cumulative billed-token totals per model family [src/host/fold.ts:101](). |

Sources: [src/host/fold.ts:64-166](), [src/shared/types.ts:45-128]()

## Event Folding State Machine

The `applyTimeline` function processes diverse event types to update the session state.

### Step and Tool Lifecycle
The fold tracks durations by arming "pending" slots in the state:
- **Steps**: A `step/start` event arms `stepStart`. Subsequent `assistant/message` and `step/end` events consume this to calculate `lmMs` and `wallMs` [src/host/fold.ts:111-118]().
- **Tools**: A `tool/call` event stores the name and start time in `callNames` (keyed by `callId`). The `tool/result` event calculates the duration and updates `timing.toolsMs` before deleting the pending entry [src/host/fold.ts:120-127]().

### The Shadow Price Protocol
Compaction and pruning use a "shadowing" mechanism to ensure the trend chart accurately reflects freed tokens.
1. **Arming**: A `compaction/summary` or `compaction/prune` event provides a list of `shadowedSeqs` and a gross `shadowedTokenCount`. This is stored in `pendingShadowedSeqs` [src/host/fold.ts:129-138]().
2. **Replacement**: The synchronous replacement event (e.g., a new summary node) consumes these seqs. The fold calculates the **net** freed amount (removed nodes minus replacement) and rewrites the original event's token count [src/host/fold.ts:140-145]().

**Sequence Diagram: Step and Tool Timing Fold**
```mermaid
sequenceDiagram
    participant Log as Durable Event Log
    participant State as TimelineState
    participant Timing as TimingTotals

    Log->>State: step/start (seq 1, time T1)
    Note over State: Set stepStart = {time: T1}
    
    Log->>State: tool/call (seq 2, callId: "c1", time T2)
    Note over State: Add "c1" to callNames Record
    
    Log->>State: tool/result (seq 3, callId: "c1", time T3)
    State->>Timing: Add (T3 - T2) to toolsMs
    Note over State: Delete "c1" from callNames
    
    Log->>State: assistant/message (seq 4, time T4)
    State->>Timing: Add (T4 - T1) to lmMs
    
    Log->>State: step/end (seq 5, time T5)
    State->>Timing: Add (T5 - T1) to wallMs
    Note over State: Clear stepStart
```
Sources: [src/host/fold.ts:111-145](), [tests/host/fold-timing.spec.ts:20-36]()

## Retention and Trimming Logic

To prevent unbounded state growth, the fold applies `trimState` based on configurable `FoldBounds` [src/host/fold.ts:54-62]().

### Turn-Aware Trimming
The `trimToLastTurns` logic ensures that the history is not fragmented mid-turn.
- **Max Kept Turns**: The timeline is trimmed to the most recent `maxKeptTurns` whole turns [src/host/fold.ts:56-58]().
- **Hard Backstop**: `maxRequestSteps` acts as a secondary limit if a single turn contains an excessive number of steps [tests/host/fold-retention.spec.ts:77-85]().

### Archive Pruning
Surface nodes in the `archived` list are pruned based on the oldest retained request. Any node whose `gone` seq (the seq of the event that removed it) is older than the oldest request's seq is dropped [src/host/fold.ts:89-91](). The `archiveFloor` tracks the newest dropped seq to notify the UI of approximate reconstruction [src/host/fold.ts:127]().

Sources: [src/host/fold.ts:54-62](), [src/host/fold.ts:89-92](), [tests/host/fold-retention.spec.ts:1-132]()

---

# Page: Context Headers Projection

# Context Headers Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/attribution.ts](src/host/attribution.ts)
- [src/host/headers.ts](src/host/headers.ts)
- [tests/host/attribution.spec.ts](tests/host/attribution.spec.ts)
- [tests/host/headers.spec.ts](tests/host/headers.spec.ts)
- [tests/host/index.spec.ts](tests/host/index.spec.ts)
- [tests/host/toolSources.spec.ts](tests/host/toolSources.spec.ts)

</details>



The `contextHeaders` projection unit manages the **request-header epoch metadata** that defines the environment (system prompt and tool schemas) for specific segments of a session timeline. While the `contextTimeline` unit carries lightweight token counts, `contextHeaders` provides the structural metadata required for the Context Browser to size and attribute its sections before fetching full content.

## Overview and Strategy

To optimize performance across delivery channels (session lists, push frames, and change notifications), this unit implements a **split-fetch strategy** [src/host/headers.ts:9-17]():
1.  **Metadata (Projection):** The sequence number (`seq`), timestamp, estimated token counts, and tool names/attributions are carried in the projection.
2.  **Content (On-Demand):** Heavy content, such as the full system prompt text and large JSON tool schemas, is excluded from the projection and fetched by the client from the immutable session history only when needed.

### Epoch Tracking
An "epoch" is defined by a `request/header` event [src/host/headers.ts:114-114](). Every time the system prompt or the set of available tools changes, a new epoch is recorded. The projection maintains a list of these epochs, capped at `HEADERS_MAX` (50) to prevent unbounded state growth [src/host/headers.ts:43-44]().

### Wire vs. Stored Shapes
The projection handles two distinct data shapes to maintain backward compatibility with legacy persisted states:
*   **Stored Shape (`StoredHeaderRecord`):** Accepts legacy v1 records that may contain full content (`system` string, `schema` objects) [src/host/headers.ts:59-65]().
*   **Wire Shape (`ContextHeaders`):** A strict, metadata-only view served to the client. It strips all heavy content and ensures only token estimates and identifiers are transmitted [src/host/headers.ts:95-111]().

Sources: [src/host/headers.ts:1-34](), [src/host/headers.ts:43-44](), [src/host/headers.ts:59-65](), [src/host/headers.ts:95-111]()

---

## Data Flow and Implementation

The projection follows the standard Cordis projection contract: `init`, `apply`, and `view`.

### Logic Flow: Event to Metadata
The `recordOf` function transforms a raw `SessionEvent` into a `StoredHeaderRecord`. It calculates token estimates for the system prompt using `estimateSystemTokens` and for tools using `estimateToolSchema` [src/host/headers.ts:113-144]().

### Diagram: Header Projection Lifecycle
This diagram shows how a raw session event is processed into the metadata-only wire format.

```mermaid
graph TD
    subgraph "Session Log"
        E["request/header Event"]
    end

    subgraph "Host Projection (headers.ts)"
        RO["recordOf()"]
        ES["estimateSystemTokens()"]
        ET["estimateToolSchema()"]
        ATTR["Tool Attribution"]
        
        E --> RO
        RO --> ES
        RO --> ET
        RO --> ATTR
    end

    subgraph "Projection State"
        S["HeadersState (StoredHeaderRecord[])"]
        RO --> S
    end

    subgraph "Wire Delivery"
        V["wire.view()"]
        WS["ContextHeaders (Wire Shape)"]
        S --> V
        V --> WS
    end

    WS -- "Fetched on demand" --> C["Client Context Browser"]
```
Sources: [src/host/headers.ts:113-144](), [src/host/headers.ts:153-165](), [src/shared/estimate.ts:1-10]()

---

## Plugin Attribution

A key responsibility of this unit is identifying which plugin provided a specific tool. This is achieved through a multi-layered attribution strategy.

### Attribution Layers
1.  **MCP Recovery:** Tools prefixed with `mcp__` are automatically attributed to their respective MCP servers (e.g., `mcp__github__get_issue` becomes `mcp:github`) [src/host/toolSources.ts:11-13](), [tests/host/toolSources.spec.ts:16-20]().
2.  **Runtime Registration Hook:** The `ToolAttribution` system watches Cordis `internal/get` waterfalls. It identifies the plugin fiber currently reading the `tools` service and wraps the `register` method to capture the owner [src/host/attribution.ts:10-14]().
3.  **Stack Fallback:** If the reader is anonymous or root-level, the system performs a stack walk to find the first caller outside the `dsh-context` package, resolving it to a `package.json` name [src/host/attribution.ts:115-146]().
4.  **Static Map:** A pinned list of first-party tools (e.g., `bash`, `read`, `write`) serves as a baseline [src/host/toolSources.ts:49-55]().

### Diagram: Tool Attribution Resolution
This diagram maps the code entities involved in determining a tool's source.

```mermaid
graph TD
    subgraph "src/host/toolSources.ts"
        MCP["mcpSourceOf(name)"]
        PIN["pinnedSourceOf(name)"]
    end

    subgraph "src/host/attribution.ts"
        TA["ToolAttribution.ownerOf(name)"]
        CP["callerPackageFrom(stack)"]
        PN["packageNameFrom(file)"]
    end

    subgraph "src/host/headers.ts"
        CH["createContextHeadersDefinition"]
    end

    CH --> TA
    TA --> MCP
    TA --> PIN
    TA -- "Fallback" --> CP
    CP --> PN
```
Sources: [src/host/attribution.ts:58-61](), [src/host/attribution.ts:115-146](), [src/host/toolSources.ts:8-13](), [src/host/headers.ts:153-155]()

---

## Technical Details

### Retention and Versioning
*   **`HEADERS_MAX = 50`**: The state is strictly bounded to the 50 most recent epochs [src/host/headers.ts:44]().
*   **`stateVersion = 1`**: This version is pinned. Because the harness serves cold sessions from cached checkpoint rows without a refresh channel, bumping this version would orphan all existing session data [src/host/headers.ts:19-23](), [tests/host/headers.spec.ts:32-32]().

### Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `createContextHeadersDefinition` | [src/host/headers.ts:153]() | Factory for the projection unit, accepting an optional attribution resolver. |
| `recordOf` | [src/host/headers.ts:113]() | Sanitizes raw event data into a `StoredHeaderRecord`. |
| `wire.view` | [src/host/headers.ts:158]() | Transforms internal state into the metadata-only wire shape for transmission. |
| `callerPackageFrom` | [src/host/attribution.ts:115]() | Walks the JS stack to identify the package name of a tool provider. |
| `estimateToolSchema` | [src/host/pricing.ts:132]() | Calculates the token cost of a tool's JSON schema. |

Sources: [src/host/headers.ts:19-29](), [src/host/headers.ts:44-44](), [src/host/headers.ts:113-113](), [src/host/headers.ts:153-153](), [src/host/attribution.ts:115-115]()

---

# Page: Token Pricing and Cost Estimation

# Token Pricing and Cost Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/pricing.ts](src/host/pricing.ts)
- [src/shared/estimate.ts](src/shared/estimate.ts)
- [src/shared/imageTokens.ts](src/shared/imageTokens.ts)
- [tests/host/fold-events.spec.ts](tests/host/fold-events.spec.ts)
- [tests/host/pricing.spec.ts](tests/host/pricing.spec.ts)

</details>



This page details how `dsh-context` calculates token counts and estimates costs for conversation turns, tool schemas, and multimodal inputs. The host-side pricing engine provides a high-fidelity estimation that mirrors the DeepSeek Harness (DSH) internal token-meter while adding specific refinements for vision models.

## Overview of Estimation Logic

Token estimation is performed primarily on the host during the timeline folding process. Because the DSH event log is considered untrusted input, the pricing functions re-validate the shape of message blocks before processing them.

The system utilizes a fixed-density heuristic for text and structural JSON, while delegating complex calculations (like image dimensions to tokens) to specialized utilities.

### Core Heuristics
*   **Text Density**: ~4 characters per token [src/host/pricing.ts:17]().
*   **Block Overhead**: +4 tokens per content block (e.g., a text block or tool-call block) [src/host/pricing.ts:18]().
*   **Role Framing**: +4 tokens for message role overhead (e.g., `user`, `assistant`) [src/host/pricing.ts:19]().

### Data Flow: Natural Language to Token Space

The following diagram illustrates how raw message payloads are transformed into token counts within the `dsh-context` host.

**Message Pricing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Message Payload (ContentBlock[])"] --> B{"Block Type?"}
    end

    subgraph "Code Entity Space: src/host/pricing.ts"
        B -- "text / reasoning" --> C["estimateBlocks()"]
        B -- "tool-call" --> D["estimateBlocks()"]
        B -- "image" --> E["estimateImageTokens()"]
        B -- "unknown" --> F["JSON.stringify() fallback"]
    end

    C --> G["(chars / 4) + 4"]
    D --> H["(name+args / 4) + 4"]
    E --> I["DeepSeek Vision Formula"]
    F --> J["(json.length / 4) + 4"]

    G & H & I & J --> K["estimateMessage()"]
    K --> L["Final Token Count (+4 Role)"]
```
Sources: [src/host/pricing.ts:43-80](), [src/host/pricing.ts:87-93]()

## Content Block Pricing

The `estimateBlocks` function [src/host/pricing.ts:43-80]() iterates through an array of `ContentBlock` objects. It is designed to be resilient, pricing null or primitive elements as bare overhead rather than failing the fold [src/host/pricing.ts:49-52]().

| Block Type | Estimation Logic | Source |
| :--- | :--- | :--- |
| `text` / `reasoning` | `Math.ceil(text.length / 4) + 4` | [src/host/pricing.ts:55-58]() |
| `tool-call` | `Math.ceil(name.length / 4) + Math.ceil(args.length / 4) + 4` | [src/host/pricing.ts:59-62]() |
| `tool-result` | Recursive call to `estimateBlocks(content) + 4` | [src/host/pricing.ts:63-65]() |
| `image` | Official DeepSeek Vision Calculator (see below) | [src/host/pricing.ts:66-74]() |
| `unknown` | `Math.ceil(JSON.stringify(block).length / 4) + 4` | [src/host/pricing.ts:76-77]() |

## Image Token Estimation

Unlike standard text blocks, DeepSeek vision models bill images based on pixel dimensions. `dsh-context` implements a faithful port of the official DeepSeek "Image Token Calculator" in `src/shared/imageTokens.ts`.

### Vision Model Logic
1.  **Aspect-Preserved Rescaling**: Images are rescaled to fit a patch grid (14px patches, downsample ratio of 3) [src/shared/imageTokens.ts:22-23]().
2.  **Enlargement/Shrinking**: Images below ~384x384 total pixels are enlarged; those above are shrunk [src/shared/imageTokens.ts:28-29]().
3.  **Token Bounds**: Every image costs between **117** and **384** tokens [src/shared/imageTokens.ts:24-25]().

**Vision Pricing Logic Flow**
```mermaid
graph TD
    subgraph "Input Dimensions"
        W["width"]
        H["height"]
    end

    subgraph "src/shared/imageTokens.ts"
        Start["estimateImageTokens(w, h)"] --> Valid{"Finite & > 0?"}
        Valid -- "Yes" --> Inner["calcResizeInner()"]
        Valid -- "No" --> RetNull["return null"]
        
        Inner --> Scale["Apply MIN_PIXELS / MAX_WH_RATIO"]
        Scale --> Safe["safeResize()"]
        Safe --> Solve["solveResizeRatio()"]
        Solve --> Grid["gridTokens()"]
    end

    Grid --> Out["Token Count (117-384)"]
    RetNull --> Fallback["pricing.ts: JSON Fallback"]
```
Sources: [src/shared/imageTokens.ts:131-148](), [src/host/pricing.ts:66-74]()

## Tool and System Prompt Estimation

### Tool Schemas
The host estimates the cost of tool definitions (the `tools` array in a request header). 
*   **Total Tools**: The entire array is stringified and priced as a single unit: `Math.ceil(JSON.stringify(tools).length / 4) + 4` [src/host/pricing.ts:21-25]().
*   **Individual Tool**: Used for UI display of specific tool costs: `Math.ceil(JSON.stringify(tool).length / 4) + 4` [src/host/pricing.ts:97-99]().

### System Prompts
System prompts are priced via a shared utility `estimateSystemTokens` in `src/shared/estimate.ts`.
*   Logic: `Math.ceil(text.length / 4) + 4` [src/shared/estimate.ts:13-16]().
*   Resilience: Returns `0` for non-string or empty input [src/shared/estimate.ts:14]().

## Shared Pricing Utilities

The pricing logic is split between host-only and shared files to allow the client to display real-time estimates (e.g., in attachment cards) that exactly match the host's processed values.

| File | Purpose | Key Entities |
| :--- | :--- | :--- |
| `src/host/pricing.ts` | Host-side fold logic for messages and tools. | `estimateMessage`, `estimateToolsTotal`, `imageCountOf` |
| `src/shared/estimate.ts` | Base text heuristics used by both Host and Client. | `estimateSystemTokens` |
| `src/shared/imageTokens.ts` | Mathematical port of the DeepSeek Vision Calculator. | `estimateImageTokens` |

Sources: [src/host/pricing.ts:1-25](), [src/shared/estimate.ts:1-16](), [src/shared/imageTokens.ts:1-20]()

---

# Page: Host Configuration and Settings

# Host Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/events.tsx](src/client/components/events.tsx)
- [src/client/components/nodes.tsx](src/client/components/nodes.tsx)
- [src/client/settings.ts](src/client/settings.ts)
- [src/host/config.ts](src/host/config.ts)
- [src/host/index.ts](src/host/index.ts)
- [src/host/settings.ts](src/host/settings.ts)
- [tests/client/components/events.spec.ts](tests/client/components/events.spec.ts)
- [tests/client/settings.spec.ts](tests/client/settings.spec.ts)
- [tests/host/settings.spec.ts](tests/host/settings.spec.ts)

</details>



This section details the two-tier configuration model of `dsh-context`: the deployment-level **Host Configuration** (Cordis `Config`) and the per-user **User Settings** (Harness `settings`).

## Overview

Configuration in `dsh-context` is bifurcated based on scope and persistence:
1.  **Host Configuration**: Defined in the `cordis.yml` loader row. It controls the resource intensity of the session projections (retention bounds and trimming logic).
2.  **User Settings**: Managed via the DeepSeek Harness (DSH) settings UI. It controls client-side display preferences like chart granularity and file sorting.

### Configuration Data Flow

The following diagram illustrates how configuration values originate and where they are consumed within the system.

**System Configuration Flow**
```mermaid
graph TD
    subgraph "Host Space (Node.js)"
        CordisYAML["cordis.yml (config block)"] -- "Validated by Zod" --> ConfigObject["Config (config.ts)"]
        ConfigObject -- "Passed to" --> TimelineDef["Timeline Definition (timeline.ts)"]
        ConfigObject -- "Passed to" --> FoldBounds["FoldBounds (fold.ts)"]
        
        SettingsSvc["ctx.settings (dsh-settings)"] -- "Registers" --> NS["'dsh-context' Namespace"]
    end

    subgraph "Client Space (Browser)"
        NS -- "Bound to" --> SettingsScope["SettingsScope (settings.ts)"]
        SettingsScope -- "Provides" --> SettingsState["SettingsState"]
        SettingsState -- "Initializes" --> ContextView["ContextView Tab"]
    end

    ConfigObject -.-> |"Limits retention"| TimelineDef
    SettingsState -.-> |"Sets default UI state"| ContextView
```
**Sources:** [src/host/config.ts:1-14](), [src/host/settings.ts:1-14](), [src/host/index.ts:37-46]()

---

## Host Configuration (Cordis Config)

The Host configuration defines the "hard backstops" for session projection data. These settings prevent pathological sessions from consuming excessive server memory or exceeding browser message size limits [src/host/config.ts:24-28]().

### The Config Schema
The schema is implemented using `zod` and exported as a Standard Schema v1 validator. Cordis uses this to validate the `config:` block in the loader row before the plugin `apply` function runs [src/host/config.ts:5-9]().

| Field | Default | Description |
| :--- | :--- | :--- |
| `maxRequestSteps` | `1500` | Hard cap on the number of kept per-step request records. |
| `maxKeptTurns` | `300` | The window of whole turns kept. Trimming logic never cuts mid-turn. |
| `maxEvents` | `400` | Maximum number of context events (injections, compactions) retained. |
| `maxNodes` | `2000` | Limit for active surface nodes. Compaction usually keeps this much lower. |
| `maxArchiveNodes` | `400` | Shadowed nodes kept for historical step reconstruction. |

**Sources:** [src/host/config.ts:18-40](), [src/host/config.ts:46-55]()

### Implementation Details
*   **Validation**: The `Config` object is preprocessed to handle cases where the `config:` block is missing, defaulting to an empty object which is then filled by Zod defaults [src/host/config.ts:46-48]().
*   **Strictness**: The schema uses `.strict()`, meaning unknown keys in `cordis.yml` will cause the plugin to fail to load [src/host/config.ts:54]().
*   **Resolution**: The `resolveBounds` function is used to ensure all optional fields are filled with defaults before being passed to the projection units [src/host/config.ts:59-61]().

---

## User Settings (Per-User Preferences)

User settings are stored in the `dsh-context` namespace within the harness's settings provider. These are GUI-editable via **Settings → Plugins** [src/host/settings.ts:5-8]().

### Settings Schema
The settings are defined using `@deepseek-ai/schemastery` to ensure compatibility with the harness's settings seam [src/host/settings.ts:18-21]().

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `defaultGranularity` | `step` \| `turn` | `step` | Initial resolution of the Trend Chart. |
| `defaultTrendMode` | `total` \| `delta` | `total` | Whether to show absolute token counts or changes. |
| `defaultFileSort` | `count` \| `latest` \| `path` | `count` | Sort order for the File Activity card. |

**Sources:** [src/host/settings.ts:30-42](), [src/client/settings.ts:15-21]()

### Host Registration
The Host half is responsible only for **registering** the namespace. It does not consume these values. Registration occurs within a `ctx.inject(['settings'], ...)` block, ensuring the plugin remains compatible with deployments that lack a settings provider [src/host/settings.ts:45-54]().

### Client Binding
The browser bundle uses `createContextSettings()` to create an observable store that binds to the harness's `settingsScope` [src/client/settings.ts:66-76]().

*   **Local Echo**: When a user changes a setting, the client performs a "local echo" to update the UI immediately before persisting the change to the Host [src/client/settings.ts:104-108]().
*   **Degradation**: If a persisted value is invalid (e.g., from an older version), it "degrades" to the schema default rather than breaking the UI [src/client/settings.ts:94-99]().

---

## Interaction and Logic

The interaction between these two systems is primarily through the `ContextView` initialization.

**Settings and Config Interaction**
```mermaid
sequenceDiagram
    participant H as Cordis Host
    participant S as SettingsProvider
    participant C as Client (ContextView)

    H->>H: apply(ctx, config)
    H->>S: register('dsh-context', SettingsSchema)
    
    Note over C: User opens Browser
    C->>S: settingsScope.bind('dsh-context')
    S-->>C: Returns SettingsSnapshot (status: 'ready')
    
    C->>C: createContextSettings()
    C->>C: attach(scope)
    Note right of C: UI uses granularity/mode from SettingsState
```
**Sources:** [src/host/index.ts:37-46](), [src/client/settings.ts:87-103](), [tests/host/settings.spec.ts:65-74]()

### Resilience Patterns
1.  **Loose Validation**: User settings use `.loose()` validation. If a user has a stale value like `defaultTrendMode: 'net'` (which is not in the current union), the system reverts to the default `total` while keeping the raw value in storage for potential forward compatibility [tests/host/settings.spec.ts:97-105]().
2.  **Inert Registration**: If the `settings` service is missing on the Host, `installSettings` simply does nothing, and the client falls back to hardcoded defaults [src/host/settings.ts:44-54](), [tests/host/settings.spec.ts:115-119]().
3.  **Strict Retention**: Host-side `Config` bounds are enforced during the "fold" process of the projection. Changing these bounds does not require a `stateVersion` bump because they only affect the presentation slice of the durable event log [src/host/config.ts:11-13]().

**Sources:**
*   `src/host/config.ts`
*   `src/host/settings.ts`
*   `src/host/index.ts`
*   `src/client/settings.ts`
*   `tests/host/settings.spec.ts`
*   `tests/client/settings.spec.ts`

---

# Page: Client-Side Architecture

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

# Page: Context View Tab

# Context View Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/current-context.png](docs/current-context.png)
- [src/client/components/browser.tsx](src/client/components/browser.tsx)
- [src/client/components/contextView.tsx](src/client/components/contextView.tsx)
- [src/client/components/currentComposition.tsx](src/client/components/currentComposition.tsx)
- [src/client/i18n.ts](src/client/i18n.ts)

</details>



The **Context View Tab** is the primary diagnostic and orchestration interface for the `dsh-context` plugin. It is injected into the DeepSeek Harness (DSH) conversation view to provide a multi-dimensional view of the session's context state, including token distribution, history browser, file activity, and agent delegation hierarchies.

## Orchestration and Body

The tab is constructed using `makeContextView`, which follows a dependency injection pattern to compose various sub-components while maintaining a stable hook order for React.

### makeContextView
This factory function initializes the sub-component tree and provides them with the necessary `ClientCtx`, `ViewKit`, and `ContextSettings` [src/client/components/contextView.tsx:46-66](). It returns the `ContextViewBody` component, which handles the reactive connection to the harness projections.

### ContextViewBody
The `ContextViewBody` is the internal implementation that consumes the following projections via `props.useProjection`:
*   `contextTimeline`: The core history of requests and context events [src/client/components/contextView.tsx:72-74]().
*   `contextPressure`: The official token-meter pressure (percentage of window used) [src/client/components/contextView.tsx:77-79]().
*   `tokenUsage`: Detailed cache-hit and output usage stats [src/client/components/contextView.tsx:82-84]().
*   `contextBreakdown`: Categorized token counts (system, tools, user, etc.) [src/client/components/contextView.tsx:87-89]().
*   `contextHeaders`: Metadata for system prompts and tool schemas [src/client/components/contextView.tsx:92-94]().

### Scroll Persistence
To prevent the loss of scroll position when switching between the Chat and Context tabs, the plugin maintains a module-level `viewScroll` Map keyed by `sessionId` [src/client/components/contextView.tsx:40](). This ledger survives tab remounts within the same session [src/client/components/contextView.tsx:37-39]().

### Natural Language to Code Entity Mapping: Orchestration

| Natural Language Concept | Code Entity (Symbol) | File Path |
| :--- | :--- | :--- |
| Tab Orchestrator | `makeContextView` | [src/client/components/contextView.tsx:46]() |
| Data Consumer | `ContextViewBody` | [src/client/components/contextView.tsx:70]() |
| Error Shield | `makeErrorBoundary` | [src/client/components/contextView.tsx:35]() |
| Scroll Ledger | `viewScroll` | [src/client/components/contextView.tsx:40]() |

Sources: [src/client/components/contextView.tsx:1-118]()

## Selection Logic: Hover vs. Pinned

The Context View manages two distinct types of temporal selection to facilitate inspection:

1.  **Pinned Selection (`selectedSeq`)**: Set when a user clicks a bar in the `TrendChart`. This "locks" the `ContextBrowser` and `RequestDetail` to a specific historical step [src/client/components/contextView.tsx:95]().
2.  **Hover Selection (`hoveredSeq`)**: Set transiently when the user hovers over the `TrendChart`. The UI previews this step but reverts to the pinned selection (or the "Live" surface) when the pointer leaves [src/client/components/browser.tsx:41-42]().

If `pinSeq` is null, the browser defaults to the **Live Surface**, representing the current composition that will be sent in the next request [src/client/components/browser.tsx:43-44]().

### Selection State Flow

```mermaid
graph TD
    subgraph "Selection Logic (ContextViewBody)"
        Trend["TrendChart Interaction"] -- "onClick" --> SetPin["setSelectedSeq(seq)"]
        Trend -- "onHover" --> SetHover["setHoveredSeq(seq)"]
        
        SetPin --> Browser["ContextBrowser (props.pinSeq)"]
        SetHover --> Browser["ContextBrowser (props.previewSeq)"]
        
        Live["Live Surface (seq: null)"] --- Browser
    end

    subgraph "Data Flow"
        Timeline["contextTimeline Projection"] --> Browser
        Browser --> Assemble["assemble() logic"]
    end
```
Sources: [src/client/components/contextView.tsx:95-108](), [src/client/components/browser.tsx:41-44]()

## Component Composition

The Context View is a composite of specialized widgets, each serving a specific diagnostic purpose.

### 1. TrendChart and RequestDetail
The `TrendChart` visualizes context growth over time. It supports two granularities: `step` (every model request) and `turn` (aggregated by user message) [src/client/components/contextView.tsx:99](). 
The `RequestDetail` panel appears when a step is selected, showing a `BriefChip` of the inputs/outputs and a `StackedBar` of that specific step's token distribution [src/client/components/contextView.tsx:56]().

### 2. ContextBrowser
The `ContextBrowser` is the most complex sub-component. It uses the `assemble` utility to reconstruct the context as it appeared at a specific sequence number (`seq`) [src/client/components/browser.tsx:3-4]().
*   **Lazy Fetching**: It uses `makeContentFetcher` and `makeHeaderFetcher` to retrieve full message text or system prompt schemas on-demand from the host history [src/client/components/browser.tsx:33-40]().
*   **Category Accordions**: Content is grouped into categories like `cat.system`, `cat.tools`, and `cat.user` [src/client/i18n.ts:10-11]().

### 3. FileCard (File Activity)
The `FileCard` uses the `activityOf` derivation engine to parse tool executions into a list of file operations [src/client/components/contextView.tsx:15](). It tracks:
*   **Operations**: Read, Write, Search, and Image access [src/client/i18n.ts:89-90]().
*   **Line Deltas**: Estimated changes in file length based on `edit` or `write` calls [src/client/i18n.ts:96]().

### 4. AgentGraph
The `AgentGraph` visualizes the delegation hierarchy. It detects `subagent` tool calls in the timeline to build a tree of parent/child agents [src/client/components/contextView.tsx:65]().

### Component Mapping: Natural Language to Code Entity

```mermaid
graph LR
    Root["ContextViewBody"] --> TC["TrendChart"]
    Root --> RD["RequestDetail"]
    Root --> CB["ContextBrowser"]
    Root --> FC["FileCard"]
    Root --> AG["AgentGraph"]
    Root --> SC["StatsContext"]

    TC -- "seq selection" --> CB
    FC -- "locateStepOf" --> TC
    CB -- "fetchContent" --> History["makeContentFetcher"]
    RD -- "partsOf" --> SB["StackedBar"]
```

| UI Component | Implementation Factory | Key Shared Logic |
| :--- | :--- | :--- |
| Token Trend | `makeTrendChart` | `aggregateByTurn` |
| History Inspector | `makeContextBrowser` | `assemble` |
| File Activity | `makeFileCard` | `activityOf` |
| Delegation Map | `makeAgentGraph` | `agentTree` (inferred) |
| Token Bars | `makeStackedBar` | `AUTO_COMPACT_RATIO` |

Sources: [src/client/components/contextView.tsx:52-66](), [src/client/components/browser.tsx:3-16](), [src/client/i18n.ts:8-155](), [src/client/components/currentComposition.tsx:5]()

---

# Page: Context Browser and History Inspection

# Context Browser and History Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/context-browser-images.png](docs/context-browser-images.png)
- [docs/context-browser-tool-result.png](docs/context-browser-tool-result.png)
- [docs/context-browser-tools.png](docs/context-browser-tools.png)
- [docs/context-command-entry.png](docs/context-command-entry.png)
- [src/client/assemble.ts](src/client/assemble.ts)
- [src/client/components/contextModal.tsx](src/client/components/contextModal.tsx)
- [src/client/historyPage.ts](src/client/historyPage.ts)
- [tests/client/components/browser.spec.ts](tests/client/components/browser.spec.ts)
- [tests/client/historyPage.spec.ts](tests/client/historyPage.spec.ts)
- [tests/client/services.spec.ts](tests/client/services.spec.ts)

</details>



The **Context Browser** is the primary interface for inspecting the state of the model's context window at any point in the conversation history. It allows users to switch between the **Live** state (the context that will be sent with the next request) and any **Historical** state (the exact context that was sent with a specific past request).

## Component Architecture

The `ContextBrowser` is a high-fidelity reconstruction engine. It does not simply display a list of messages; it assembles a specific "view" of the context by combining live nodes, archived nodes, and header epochs based on a selected sequence number (`seq`).

### Assembly Pipeline

The assembly logic is encapsulated in `assemble.ts`. A request record is snapshotted by the Host exactly as it was dispatched. To reconstruct that state, the client filters the available timeline data:

1.  **Live Nodes**: Every node currently in the `nodes` array where `node.seq < targetSeq` [src/client/assemble.ts:50-52]().
2.  **Archived Nodes**: Nodes that have been removed from the live context but are kept in the `archive` for history inspection. A node is included if `node.seq < targetSeq` AND its removal sequence (`gone`) is greater than the `targetSeq` [src/client/assemble.ts:53-55]().
3.  **Header Resolution**: The browser finds the `HeaderRecord` that was in force at the time by searching for the newest header with a sequence number less than the target request [src/client/assemble.ts:34-41]().

### Data Flow and Assembly

The following diagram illustrates how the `ContextBrowser` bridges the Natural Language Space (User/Assistant turns) with the Code Entity Space (Timeline and Archive records).

**Title: Context Reconstruction Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [UserPrompt] --> [AssistantResponse]
        [AssistantResponse] --> [ToolCall]
    end

    subgraph "Code Entity Space (ContextTimeline)"
        [data.nodes] -- "Current Context" --> [assemble.ts:assemble]
        [data.archive] -- "Removed but kept for history" --> [assemble.ts:assemble]
        [data.requests] -- "Step Picker" --> [browser.tsx:ContextBrowser]
    end

    [browser.tsx:ContextBrowser] -- "Selected seq" --> [assemble.ts:assemble]
    [assemble.ts:assemble] -- "Filtered & Sorted" --> [AssembledView]
    [AssembledView] --> [CategoryAccordions]
```
Sources: [src/client/assemble.ts:43-75](), [src/client/components/browser.tsx:15-32]()

## UI Components and Features

### Step Picker
The browser includes a `<select>` element (class `.lc-br-pick`) that lists all recorded requests. Each option is labeled with the Turn and Step number [tests/client/components/browser.spec.ts:99-104](). Selecting a step triggers a re-assembly of the context for that specific point in time.

### Category Accordions
Messages are grouped into six categories: `system`, `tools`, `user`, `inject`, `assistant`, and `tool`.
-   Empty categories are visually dimmed using the `.lc-br-cat-empty` class [tests/client/components/browser.spec.ts:111-112]().
-   Each category displays its total token count and its percentage of the total context [tests/client/components/browser.spec.ts:120]().

### Lazy Content Fetching
To maintain a small memory footprint, the `ContextTimeline` projection only carries metadata (token counts, sequence numbers, and truncated text). The full content of historical messages is fetched on-demand.

-   **`makeContentFetcher`**: Used to retrieve full message content (text, reasoning, tool calls) from the harness's durable log when a user expands a row [src/client/historyPage.ts:2-13]().
-   **`makeHeaderFetcher`**: Specifically fetches `HeaderEpochContent` (system prompts and tool schemas) which are stored separately from the main message flow [src/client/components/contextModal.tsx:65-68]().

**Title: Content Retrieval Strategy**
```mermaid
graph LR
    subgraph "Browser Component"
        [browser.tsx] -- "Expands Row" --> [ContentFetcher]
        [browser.tsx] -- "Expands System/Tools" --> [HeaderFetcher]
    end

    subgraph "Service Layer (historyPage.ts)"
        [ContentFetcher] -- "remote.session.page" --> [DSH_Durable_Log]
        [HeaderFetcher] -- "plugin.context.header" --> [Host_Projection_Store]
    end

    [DSH_Durable_Log] -- "Raw Events" --> [pageNodesOf]
    [pageNodesOf] -- "ConversationNodeLike" --> [browser.tsx]
```
Sources: [src/client/historyPage.ts:79-143](), [src/client/components/contextModal.tsx:59-68]()

## Epoch and Retention Management

The browser must account for data that has been evicted from the host's memory due to retention limits.

| Metric | Code Symbol | Description |
| :--- | :--- | :--- |
| **Surface Floor** | `data.surfaceFloor` | The sequence number below which live nodes have been dropped from the projection [src/client/assemble.ts:66](). |
| **Archive Floor** | `data.archiveFloor` | The sequence number below which archived nodes have been purged from memory [src/client/assemble.ts:71](). |
| **Dropped Nodes** | `data.droppedNodes` | Count of nodes that are part of the context but not available in the current projection [src/client/assemble.ts:61](). |

If a user inspects a step older than the `archiveFloor`, the UI displays an "Approximate" notice, indicating that some removals or additions might be missing from the view [src/client/assemble.ts:70-73]().

## Content Mapping (`pageNodesOf`)

When raw events are fetched from the history, they are transformed into `ConversationNodeLike` objects by `pageNodesOf`. This function handles:
-   **Tool Results**: Pairs results with their corresponding call headers found on the same page [src/client/historyPage.ts:134-142]().
-   **Compaction**: Maps `compaction/summary` events to markers, replacing the original model-visible envelopes with a human-readable summary [src/client/historyPage.ts:97-116]().
-   **Assistant Blocks**: Normalizes reasoning, text, images, and tool calls into a standard snapshot vocabulary [src/client/historyPage.ts:54-70]().

Sources: [src/client/historyPage.ts:79-143](), [src/client/assemble.ts:1-31](), [tests/client/components/browser.spec.ts:133-146]()

---

# Page: Trend Chart

# Trend Chart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/context-trend.png](docs/context-trend.png)
- [docs/history-delta.png](docs/history-delta.png)
- [src/client/components/trendChart.tsx](src/client/components/trendChart.tsx)
- [src/client/styles/trendChart.css](src/client/styles/trendChart.css)
- [tests/client/components/trendChart.spec.ts](tests/client/components/trendChart.spec.ts)

</details>



The `TrendChart` is a bespoke visualization component that provides a historical overview of context usage within a session. Unlike standard data-viz libraries, it is a specialized React implementation designed to handle high-density timelines (thousands of requests) with high performance and interactive precision. It supports toggling between granularities (step vs. turn) and modes (total volume vs. delta change), while integrating lifecycle events like compaction and pruning.

## Data Processing and Aggregation

The chart consumes a flat list of `RequestRecord` objects and `ContextEventRecord` objects. Before rendering, the data is transformed to match the user's selected granularity and to identify significant lifecycle markers.

### Turn Aggregation
When the granularity is set to `turn`, the chart collapses multiple request steps into single bars representing the final state of each turn.

| Function | Role | Logic |
| :--- | :--- | :--- |
| `aggregateByTurn` | Collapses steps into turns | Iterates through `requests`; if a request belongs to the same `turn` as the previous one, it updates the existing entry and increments `stepCount`. [src/client/components/trendChart.tsx:35-49]() |
| `attachMarkers` | Maps events to requests | Scans `ContextEventRecord` for `compaction` or `prune` types and attaches them to the first `RequestRecord` whose `seq` is $\ge$ the event's `seq`. [src/client/components/trendChart.tsx:55-67]() |
| `jumpTargetOf` | Resolves jump targets | Finds the specific `RequestRecord` matching a `seq` (usually from a chat message) to facilitate scroll anchoring. [src/client/components/trendChart.tsx:74-77]() |

### Trend Modes
The chart supports two distinct geometric representations of token data:
1.  **Total Mode**: Standard stacked bars showing the cumulative token count per category. The height is anchored to the provider-reported `prompt` value if available to ensure billing accuracy. [src/client/components/trendChart.tsx:105-108]()
2.  **Delta Mode**: Visualizes the *change* in context between steps. Categories diverge from a central zero-line: positive changes (additions) stack upwards, while negative changes (removals/pruning) hang downwards. [src/client/components/trendChart.tsx:116-129]()

### Natural Language to Code Entity Mapping: Data Flow
"Natural Language Space" | "Code Entity Space"
--- | ---
"History of requests" | `requests: RequestRecord[]` [src/shared/types.ts]()
"System cleanup events" | `markers: ContextEventRecord[]` [src/shared/types.ts]()
"Combine steps into turns" | `aggregateByTurn()` [src/client/components/trendChart.tsx:35]()
"Calculate growth/shrinkage" | `deltaOf()` [src/client/components/trendChart.tsx:116]()

## Visualization Logic

### Bar Composition and Styling
Each bar is a stack of `div` elements representing different token categories (e.g., `system`, `tools`, `user`). 

*   **Category Highlighting**: The chart uses CSS data attributes (`data-catdim`) on the parent container. When a category is hovered in the Context Browser or Stats card, CSS selectors (`.lc-chart[data-catdim='system'] .lc-cat-seg[data-cat='system']`) brighten the target segment across all bars while dimming others. [src/client/styles/trendChart.css:67-74]()
*   **Memoization**: Individual bars (`ChartBar`) are memoized to prevent expensive re-renders of the entire timeline (which can contain thousands of nodes) during simple hover or selection events. [src/client/components/trendChart.tsx:151-153]()

### The Turn Strip
Below the main chart is a "Turn Strip" that provides a horizontal zebra-striped axis indicating conversation turns.

*   **Zebra Fills**: Uses neutral grey tones (`rgba(128,128,128,0.12)` and `0.26`) to distinguish turns without conflicting with the category color palette. [src/client/components/trendChart.tsx:95]()
*   **Label Thinning**: Turn labels (e.g., "T12") render at their natural width. To prevent collisions in dense histories, the system thins labels by checking if a label's `OVERHANG` would collide with the `GAP` of the next kept label. [src/client/components/trendChart.tsx:97-101]()

### Tooltip and Positioning
The tooltip (`.lc-chart-tip`) is absolutely positioned relative to a wrapper (`.lc-chart-wrap`) rather than the scroller itself. This prevents the tooltip from contributing to the scrollable overflow or translating away when the user scrolls the chart. [src/client/styles/trendChart.css:12-15]()

## Component Architecture

### Component Interaction Diagram

```mermaid
graph TD
    subgraph "TrendChart (src/client/components/trendChart.tsx)"
        TC["makeTrendChart()"]
        ABT["aggregateByTurn()"]
        AM["attachMarkers()"]
        DO["deltaOf()"]
        CB["ChartBar (Memoized)"]
    end

    subgraph "Styles (src/client/styles/trendChart.css)"
        ST[".lc-bar-stack"]
        DG[".lc-grid-zero"]
        CH[".lc-cat-seg[data-cat]"]
    end

    Input["requests & markers"] --> ABT
    Input --> AM
    ABT --> CB
    AM --> CB
    DO --> CB
    CB --> ST
    CB --> CH
```
Sources: [src/client/components/trendChart.tsx:79](), [src/client/styles/trendChart.css:54](), [src/client/styles/trendChart.css:67]()

## Implementation Details

### Scroll Anchoring
The chart supports programmatically scrolling to a specific turn or request (e.g., when jumping from a message in the chat). The `focusTurn` prop triggers a side-effect that calculates the offset of the target bar and adjusts the `scrollLeft` of the `.lc-chart-scroll` container.

### CSS Grid and Axes
The chart uses a fixed-height coordinate system for consistent rendering:
*   **Total Height**: 112px for the bar area. [src/client/components/trendChart.tsx:82]()
*   **Axis Ticks**: Positioned at quarter-marks (`Q3_TOP` at 41px, `Q1_TOP` at 97px). [src/client/components/trendChart.tsx:85-86]()
*   **Zero Baseline**: A solid line (`.lc-grid-zero`) drawn at 130px (chart floor) in total mode, or dynamically shifted in delta mode. [src/client/styles/trendChart.css:30]()

### Code Entity Association Diagram

```mermaid
classDiagram
    class RequestRecord {
        +number seq
        +number turn
        +number total
        +number system
        +number tools
    }
    class ContextEventRecord {
        +string kind
        +number seq
    }
    class TrendChartProps {
        +RequestRecord[] requests
        +string granularity
        +string mode
        +string hoverCat
    }
    class TrendChartFunctions {
        +aggregateByTurn(RequestRecord[])
        +attachMarkers(RequestRecord[], ContextEventRecord[])
        +deltaOf(RequestRecord, RequestRecord)
    }

    TrendChartProps *-- RequestRecord
    TrendChartProps *-- ContextEventRecord
    TrendChartFunctions ..> RequestRecord : processes
    TrendChartFunctions ..> ContextEventRecord : processes
```
Sources: [src/shared/types.ts:41-55](), [src/client/components/trendChart.tsx:13-29](), [src/client/components/trendChart.tsx:35-67]()

## Testing
The `TrendChart` is verified using `jsdom` with mocked layout metrics. Since `jsdom` does not perform actual layout, the test suite overrides `scrollWidth`, `clientWidth`, and `scrollLeft` on `HTMLElement.prototype` to simulate overflow behavior and validate scroll-anchoring logic. [tests/client/components/trendChart.spec.ts:37-62]()

Sources:
- [src/client/components/trendChart.tsx]()
- [src/client/styles/trendChart.css]()
- [src/shared/types.ts]()
- [tests/client/components/trendChart.spec.ts]()

---

# Page: Request Detail and Stats Cards

# Request Detail and Stats Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/requestDetail.tsx](src/client/components/requestDetail.tsx)
- [src/client/components/sliceList.tsx](src/client/components/sliceList.tsx)
- [src/client/components/stackedBar.tsx](src/client/components/stackedBar.tsx)
- [src/client/components/statsContext.tsx](src/client/components/statsContext.tsx)
- [src/client/components/statsTiming.tsx](src/client/components/statsTiming.tsx)
- [src/client/components/statsTokens.tsx](src/client/components/statsTokens.tsx)
- [src/client/styles/base.css](src/client/styles/base.css)
- [src/client/styles/stats.css](src/client/styles/stats.css)
- [tests/client/components/requestDetail.spec.ts](tests/client/components/requestDetail.spec.ts)
- [tests/client/components/statsTiming.spec.ts](tests/client/components/statsTiming.spec.ts)
- [tests/client/components/statsTokens.spec.ts](tests/client/components/statsTokens.spec.ts)

</details>



The **Request Detail** and **Stats Cards** provide a multi-layered view of session performance, context composition, and operational costs. While the Request Detail panel focuses on a specific point in the timeline (individual steps or turn aggregates), the Stats Cards provide session-wide metrics including timing, token distribution, and estimated financial cost.

## Request Detail Panel

The `RequestDetail` component is the primary inspector for `RequestRecord` data. It supports two distinct visualization modes: **Cumulative Makeup** (total context state at that moment) and **Delta Mode** (signed changes since the previous record) [src/client/components/requestDetail.tsx:13-21]().

### Brief Lane and BriefChip
The top of the panel contains a fixed three-row lane (`.lc-brief`) that identifies the semantic identity of the step (e.g., Turn Opener, Inputs, or Reply) [src/client/components/requestDetail.tsx:23-24, 139-141]().
*   **BriefRow**: Renders a fixed-width kind tag with a hoverable `.lc-tip` for explanations [src/client/components/requestDetail.tsx:47-61]().
*   **chipParts**: A logic engine that derives the display text and tags for surface nodes. For example, tool results tag the tool name, while assistant replies tag the call breadcrumb (e.g., `bash › python`) [src/client/components/requestDetail.tsx:100-129]().
*   **Locate Bridge**: If an `onLocate` callback is provided, brief rows become clickable buttons that jump the user to the corresponding node in the Context Browser [src/client/components/requestDetail.tsx:67-73]().

### StackedBar Visualization
The `StackedBar` component visualizes the breakdown of tokens across categories (`system`, `user`, `tool`, etc.) [src/client/components/stackedBar.tsx:19-20]().

*   **Scaling**: The bar scales to the `max` (Context Window) if provided, otherwise it stretches to the `total` of its parts [src/client/components/stackedBar.tsx:44]().
*   **Reserve Band**: A striped "headroom" region representing the `AUTO_COMPACT_RATIO` (default 0.8). This visualizes the threshold where DeepSeek Harness typically triggers automatic compaction [src/client/components/stackedBar.tsx:17, 31-34, 133-143]().
*   **Hover Linking**: Hovering a segment in the bar highlights the corresponding row in the legend, and vice-versa, using a shared `hoverKey` [src/client/components/stackedBar.tsx:111-119]().

### Request Detail Data Flow
| Entity | Role | Source |
| :--- | :--- | :--- |
| `RequestRecord` | The raw token counts and metadata for a step. | [src/shared/types.ts]() |
| `StepBrief` | Semantic categorization of the step (Input vs Output). | [src/client/brief.ts]() |
| `ConversationNodeLike` | Join data used to enrich tool/assistant call names. | [src/client/services.ts]() |

**Sources:** [src/client/components/requestDetail.tsx:13-131](), [src/client/components/stackedBar.tsx:1-96](), [src/client/styles/base.css:28-33]()

---

## Stats Cards (Session Overview)

The header row of the Context View contains four cards that aggregate session-wide metrics. These cards use a `container-query` reflow system to switch between grid, side-by-side, and stacked layouts depending on the pane width [src/client/styles/base.css:51-59]().

### StatsContext (Operational Metrics)
The `StatsContext` card displays an 8-cell grid (2x4) pairing session shape stats with event tallies [src/client/components/statsContext.tsx:3-6, 87-96]().

*   **Shape Stats**: Turns, Steps, Live Tool Calls, and Images [src/client/components/statsContext.tsx:88-91]().
*   **Event Tallies**: Injections, Compactions, and Prunes [src/client/components/statsContext.tsx:93-95]().
*   **Cost Estimation**: Calculates estimated spend based on DeepSeek V4 list prices. It uses `estimateSessionCost` to process the `SessionCostUsage` projection [src/client/components/statsContext.tsx:54-55]().
*   **Cost Tooltip**: A bespoke `?` marker reveals a price breakdown table, listing peak/off-period rates for cache hits, misses, and output [src/client/components/statsContext.tsx:57-70]().

### StatsTiming (Active Time)
`StatsTiming` visualizes where the session's active time was spent using a donut chart and a `SliceList` legend [src/client/components/statsTiming.tsx:2-10]().

*   **Segments**: Splits wall-time into **Model Calls** (LM), **Tool Runs**, and **Overhead** [src/client/components/statsTiming.tsx:54-58]().
*   **Parallelism Handling**: Because tool calls can overlap, the `toolsMs` sum might exceed the available wall time. The donut ring **clamps** the tool slice to the post-model window, while the legend row displays the **true total duration** [src/client/components/statsTiming.tsx:38-41, 67-69]().

### StatsTokens (Billing Distribution)
`StatsTokens` displays cumulative billing buckets reported by the provider [src/client/components/statsTokens.tsx:2-9]().

*   **Donut Center**: Displays the **Cache Hit %** using the prompt-side formula: `reads / (uncached + reads + writes)` [src/client/components/statsTokens.tsx:36-40]().
*   **Buckets**: Cache Reads, Cache Writes (hidden if 0), Uncached Input, and Output (including reasoning tokens) [src/client/components/statsTokens.tsx:41-47]().

**Sources:** [src/client/components/statsContext.tsx:1-98](), [src/client/components/statsTiming.tsx:1-100](), [src/client/components/statsTokens.tsx:1-72](), [src/client/styles/stats.css:7-25]()

---

## Component Relationship Diagram

The following diagram bridges the UI components to their underlying data structures and styling classes.

```mermaid
graph TD
    subgraph "UI Component Space"
        RD["RequestDetail Component"]
        SB["StackedBar Component"]
        SC["StatsContext Component"]
        ST["StatsTiming Component"]
        SK["StatsTokens Component"]
        SL["SliceList (Shared Legend)"]
    end

    subgraph "Data & Logic Space"
        RR["RequestRecord (Wire Type)"]
        TC["TimingTotals (Wire Type)"]
        TU["TokenUsage (Wire Type)"]
        EC["estimateSessionCost()"]
        CP["chipParts()"]
    end

    subgraph "CSS Class Space"
        CB[".lc-brief-row"]
        CS[".lc-stat-tipped"]
        CD[".lc-donut-row"]
        CL[".lc-sl-row"]
    end

    RD -- "consumes" --> RR
    RD -- "renders" --> SB
    RD -- "uses logic" --> CP
    RD -- "styled by" --> CB

    ST -- "consumes" --> TC
    ST -- "renders" --> SL
    ST -- "styled by" --> CD

    SK -- "consumes" --> TU
    SK -- "renders" --> SL

    SC -- "uses logic" --> EC
    SC -- "styled by" --> CS

    SL -- "styled by" --> CL
```
**Sources:** [src/client/components/requestDetail.tsx:13-34](), [src/client/components/statsContext.tsx:15-32](), [src/client/components/statsTiming.tsx:12-25](), [src/client/components/statsTokens.tsx:23-25](), [src/client/styles/stats.css:1-80]()

---

## Data Flow: Stats Aggregation

This diagram shows how raw timeline events and cost projections are transformed into the visualized stats cards.

```mermaid
sequenceDiagram
    participant H as Host (Projection)
    participant C as Client (StatsContext/Timing)
    participant U as UI (Donut/SliceList)

    H->>C: SessionCostUsage (tokens)
    Note over C: estimateSessionCost(usage, currency)
    C->>U: formatCost() -> .lc-stat-value

    H->>C: TimingTotals (wallMs, lmMs, toolsMs)
    Note over C: Clamp toolsMs to (wallMs - lmMs) for Ring
    C->>U: DonutSegment[] (Clamped %)
    C->>U: SliceRow[] (Real Durations)

    Note over U: Hover .lc-sl-row
    U->>U: setHoverKey(key)
    U->>U: .lc-donut-dim + .lc-donut-seg-on
```
**Sources:** [src/client/components/statsTiming.tsx:31-75](), [src/client/components/statsContext.tsx:54-70](), [src/client/components/sliceList.tsx:43-60](), [src/client/styles/stats.css:49-57]()

---

# Page: File Activity Card

# File Activity Card

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/file-activity.png](docs/file-activity.png)
- [src/client/components/fileCard.tsx](src/client/components/fileCard.tsx)
- [src/client/fileActivity.ts](src/client/fileActivity.ts)
- [tests/client/components/contextView.spec.ts](tests/client/components/contextView.spec.ts)
- [tests/client/components/fileCard.spec.ts](tests/client/components/fileCard.spec.ts)
- [tests/client/fileActivity.spec.ts](tests/client/fileActivity.spec.ts)

</details>



The File Activity Card is a client-side UI component that provides a user-centric view of an agent's interactions with the file system. Rather than displaying raw message content, it aggregates tool executions into a per-file summary, detailing operations like reads, writes, and searches, along with estimated line deltas and multimodal indicators [src/client/components/fileCard.tsx:1-7]().

## Data Flow and Derivation

The card is driven by the `activityOf` derivation engine, which transforms raw timeline events into a structured `FileActivity` object. This process occurs entirely on the client side by joining served tool-result nodes with conversation snapshots [src/client/fileActivity.ts:1-4]().

### The activityOf Pipeline

The derivation follows these logical steps:
1.  **Tool Filtering**: Identifies surface nodes where `cat === 'tool'` [src/client/fileActivity.ts:32-34]().
2.  **Argument Joining**: Correlates the tool execution with the original call arguments stored in the `ConversationNodeLike` snapshot [src/client/fileActivity.ts:1-10]().
3.  **Path Resolution**: Extracts the target file path from tool arguments (e.g., `file_path`, `path`, or search patterns) [src/client/fileActivity.ts:116-129]().
4.  **Delta Calculation**: Estimates line changes based on arguments like `new_string`/`old_string` for edits or `content` for writes [src/client/fileActivity.ts:154-163]().
5.  **Aggregation**: Groups operations by resolved path into `FileEntry` objects [src/client/fileActivity.ts:61-74]().

### Natural Language Space to Code Entity Space

The following diagrams illustrate how abstract user actions and tool behaviors map to specific code entities and data structures.

**Tool Execution Mapping**
```mermaid
graph TD
    UserAction["User Action: 'Read a file'"] --> ToolCall["Tool Call: 'read'"]
    ToolCall --> SurfaceNode["SurfaceNode (seq, tool, time)"]
    SurfaceNode --> activityOf["activityOf() Engine"]
    activityOf --> FileOp["FileOp Object"]
    FileOp --> FileEntry["FileEntry (Aggregated by path)"]

    subgraph "src/shared/types.ts"
        SurfaceNode
    end
    subgraph "src/client/fileActivity.ts"
        activityOf
        FileOp
        FileEntry
    end
```
Sources: [src/shared/types.ts:25-25](), [src/client/fileActivity.ts:32-74]()

**Line Delta Calculation Logic**
```mermaid
graph LR
    Args["Tool Arguments (Record<string, unknown>)"] --> deltaOf["deltaOf()"]
    deltaOf --> pairOf["pairOf()"]
    pairOf --> linesOf["linesOf()"]
    
    linesOf -- "Counts \n characters" --> Result["{ added: number, removed: number }"]

    subgraph "src/client/fileActivity.ts"
        deltaOf
        pairOf
        linesOf
    end
```
Sources: [src/client/fileActivity.ts:132-163]()

## Key Implementation Details

### File Entry Anatomy
Each `FileEntry` represents one unique file (or search pattern) touched during the scope. It contains:
*   **Path & Form**: The absolute path and the file type (`text`, `image`, or `dir`) [src/client/fileActivity.ts:63-64]().
*   **Counters**: Aggregated counts for `reads`, `writes`, and `searches` [src/client/fileActivity.ts:65-67]().
*   **Deltas**: The sum of all estimated line additions and removals [src/client/fileActivity.ts:68-69]().
*   **Operations**: A chronological list (newest first) of `FileOp` objects [src/client/fileActivity.ts:71]().

### Code-Mode (PTC) Recursion
For nested tool calls (e.g., a `run_code` block executing further file tools), the engine traverses the `subCalls` tree of the conversation node. These nested operations are attributed to the parent `run_code` result node for UI location purposes [src/client/fileActivity.ts:6-13](), [src/client/fileActivity.ts:43-52]().

### Line Delta Estimation
Since the plugin does not have access to the full file history, it uses "Honest Estimates" derived from tool arguments:
*   **Edits**: Compares `old_string` and `new_string` using `linesOf` [src/client/fileActivity.ts:155-158]().
*   **Writes**: Treats the entire `content` as added lines, as the previous file state is unknown [src/client/fileActivity.ts:156-161]().
*   **Reads**: Reports the window size (e.g., `>>100` lines) or an estimate (`≈500`) based on the read limit [src/client/components/fileCard.tsx:104-115]().

## UI Components and Interaction

The `makeFileCard` factory produces the `FileCard` component, which manages its own filtering and sorting state [src/client/components/fileCard.tsx:38-67]().

| Feature | Description | Implementation Reference |
| :--- | :--- | :--- |
| **Filter Chips** | Toggles between All, Read, Write, Search, and Image views. | [src/client/components/fileCard.tsx:41-47]() |
| **Sort Modes** | Orders by `count` (most active), `latest` (recency), or `path` (alphabetical). | [src/client/components/fileCard.tsx:81-86]() |
| **Path Display** | Relativizes paths against the `workspace` root; highlights filename in bold. | [src/client/components/fileCard.tsx:70-72]() |
| **Language Badges** | Displays file glyphs and language indicators. | [src/client/fileActivity.ts:15-15]() |
| **Locate Bridge** | Clicking an operation calls `onLocate`, jumping the Context browser to the specific tool result. | [src/client/components/fileCard.tsx:35-35]() |

### The Locate Bridge
The `onLocate` callback is a critical bridge to the **Context Browser**. When a user clicks a specific operation within a file's expanded log, the system resolves the `seq` of the tool result. If the operation was a nested Code-Mode call, it targets the `parent` result node [src/client/fileActivity.ts:43-50]().

Sources: [src/client/components/fileCard.tsx:1-135](), [src/client/fileActivity.ts:1-167](), [tests/client/components/fileCard.spec.ts:1-148](), [tests/client/fileActivity.spec.ts:1-167]()

---

# Page: Context Modal and /context Command

# Context Modal and /context Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.oxlintrc.json](.oxlintrc.json)
- [docs/agent-network.png](docs/agent-network.png)
- [docs/context-command.png](docs/context-command.png)
- [src/client/command.ts](src/client/command.ts)
- [src/client/components/contextModal.tsx](src/client/components/contextModal.tsx)
- [src/client/dockMeasure.ts](src/client/dockMeasure.ts)
- [src/client/historyPage.ts](src/client/historyPage.ts)
- [src/client/modalStore.ts](src/client/modalStore.ts)
- [tests/client/callSummary.spec.ts](tests/client/callSummary.spec.ts)
- [tests/client/categories.spec.ts](tests/client/categories.spec.ts)
- [tests/client/command.spec.ts](tests/client/command.spec.ts)
- [tests/client/components/browser.spec.ts](tests/client/components/browser.spec.ts)
- [tests/client/components/contextModal.spec.ts](tests/client/components/contextModal.spec.ts)
- [tests/client/dockMeasure.spec.ts](tests/client/dockMeasure.spec.ts)
- [tests/client/historyPage.spec.ts](tests/client/historyPage.spec.ts)
- [tests/client/services.spec.ts](tests/client/services.spec.ts)
- [tests/compat/matrix.spec.ts](tests/compat/matrix.spec.ts)

</details>



The Context Modal provides a centered, high-level overview of the current session's context state, accessible via the `/context` slash command. Unlike the **Context View Tab**, which is a persistent sidebar, the modal is designed for quick inspection of composition and history without leaving the primary chat interface. It is implemented as a client-side-only interaction that does not persist any data to the session history.

## Slash Command Registration

The `/context` command is registered through the `inputTriggers` service. It is implemented as a plugin-owned trigger source rather than a host-side command to ensure that the invocation never enters the message history or becomes model-visible [src/client/command.ts:5-11]().

### Registration Logic
The command is registered using `inputTriggers.registerSource` [src/client/command.ts:29-52](). It handles two primary interaction patterns:
1.  **Selection from Suggestions**: When a user types `/` and selects `context` from the candidate list, the `onPick` handler is triggered [src/client/command.ts:39-45]().
2.  **Direct Execution**: When a user types the full `/context` string and presses Enter, the `matchEnter` handler resolves it [src/client/command.ts:46-51]().

Both paths return `'handled'` to the harness, preventing the command from being sent to the LLM or recorded in the conversation [src/client/command.ts:8-9]().

### Natural Language to Code Entity Map: Command Flow
| User Action | Code Entity | File Path |
| :--- | :--- | :--- |
| Typing `/` | `trigger: '/'` | [src/client/command.ts:30-30]() |
| Seeing "Show context overview" | `kit.t('cmd.desc')` | [src/client/command.ts:37-37]() |
| Clicking the suggestion | `onPick` | [src/client/command.ts:39-39]() |
| Pressing Enter on `/context` | `matchEnter` | [src/client/command.ts:46-46]() |

**Sources:** [src/client/command.ts:1-54]()

---

## Modal State and `modalStore`

The open/closed state of the modal is managed per-session via the `modalStore`. This ensures that opening the modal in one conversation does not affect others.

### Implementation Details
*   **Store Factory**: `modalStoreOf(sessionId)` creates or retrieves a subscription-based store for a specific session [src/client/modalStore.ts]().
*   **React Integration**: The `makeContextModal` factory uses a `useContextModal` hook bound to this store via `React.useSyncExternalStore` to trigger re-renders when the modal toggles [src/client/components/contextModal.tsx:37-37](), [tests/client/components/contextModal.spec.ts:34-38]().
*   **Token Handshake**: When the command is triggered, a "pending consume" guard is stored. This guard contains either the `span` (if picked from a list) or the `bare-token` (if typed) [src/client/command.ts:42-49]().

**Sources:** [src/client/command.ts:42-49](), [src/client/components/contextModal.tsx:37-37](), [src/client/modalStore.ts]()

---

## The Context Modal UI

The modal is rendered into the `conversation.input.overlay` slot [src/client/components/contextModal.tsx:3-4](). It serves as a container for the `CurrentComposition` and `ContextBrowser` components.

### Component Architecture
The modal is constructed via the `makeContextModal` factory, which injects necessary sub-components:
*   `CurrentComposition`: Shows the headline, token pressure, and stacked bar breakdown [src/client/components/contextModal.tsx:31-31]().
*   `ContextBrowser`: Provides the detailed step-by-step history inspection [src/client/components/contextModal.tsx:32-32]().
*   `ErrorBoundary`: Wraps the body to prevent UI crashes from malformed projection data [src/client/components/contextModal.tsx:33-33]().

### Data Flow: Modal Assembly
```mermaid
graph TD
    subgraph "Session Projections"
        CT["contextTimeline"]
        CP["contextPressure"]
        CB["contextBreakdown"]
        CH["contextHeaders"]
    end

    subgraph "ContextModalBody [src/client/components/contextModal.tsx]"
        direction TB
        Hook["useProjection()"]
        Sanitize["timelineOf() / headersOf()"]
        Headline["headlineOf()"]
        
        subgraph "UI Composition"
            CC["CurrentComposition"]
            BR["ContextBrowser"]
        end
    end

    CT & CP & CB & CH --> Hook
    Hook --> Sanitize
    Sanitize --> Headline
    Headline --> CC
    Sanitize --> BR
```
**Sources:** [src/client/components/contextModal.tsx:35-68](), [src/client/services.ts:11-22](), [src/client/headline.ts:9-9]()

---

## Sidebar Dock Measurement

To ensure the modal appears centered over the main chat column rather than the entire viewport (which includes the sidebar), the plugin performs real-time measurement of the harness layout.

### `measureDock` Logic
The `measureDock` function walks up the DOM tree from the modal backdrop to find the app frame's inline grid template [src/client/dockMeasure.ts:3-7]().
*   **Target**: It looks for the `gridTemplateColumns` style property, which typically follows the pattern `<sidebar>px minmax(0, 1fr) <details>px` [src/client/dockMeasure.ts:4-5]().
*   **Regex Extraction**: It uses `LEADING_PX_TRACK` (`/^(\d+(?:\.\d+)?)px/`) to extract the width of the first column (the sidebar) [src/client/dockMeasure.ts:17-27]().
*   **Observation**: A `MutationObserver` monitors the frame element for style changes (e.g., sidebar collapsing or dragging) to update the `dockLeft` offset dynamically [src/client/components/contextModal.tsx:109-113]().

**Sources:** [src/client/dockMeasure.ts:1-31](), [src/client/components/contextModal.tsx:104-114]()

---

## Token Consumption on Close

A critical part of the `/context` command implementation is the cleanup of the command text from the composer.

1.  **Pending State**: When the command matches, the `/context` text remains in the composer, and a guard is set in the `modalStore` [src/client/command.ts:42-49]().
2.  **Handshake**: Upon calling `close()`, the modal retrieves the pending guard via `takePendingConsume(sessionId)` [src/client/components/contextModal.tsx:77-77]().
3.  **Bail Execution**: It then calls `sessions.scope(sessionId).bail()` with the reason `slash/input-consume-token` [src/client/components/contextModal.tsx:78-81](). This instructs the harness to remove the specific command span or token from the input buffer.
4.  **Stale Guard**: If the user typed additional text while the modal was open, the guard (which tracks the specific span) will fail soft, leaving the user's new draft untouched [src/client/components/contextModal.tsx:73-76]().

**Sources:** [src/client/components/contextModal.tsx:70-82](), [src/client/command.ts:8-10](), [src/client/modalStore.ts:10-10]()

---

# Page: Context Jump Button

# Context Jump Button

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/contextJump.tsx](src/client/components/contextJump.tsx)
- [src/client/viewFocus.ts](src/client/viewFocus.ts)
- [tests/client/components/contextJump.spec.ts](tests/client/components/contextJump.spec.ts)
- [tests/client/viewFocus.spec.ts](tests/client/viewFocus.spec.ts)

</details>



The **Context Jump Button** is a client-side UI component that facilitates navigation between the conversation chat interface and the Context View tab. It allows users to "jump" from a specific assistant message directly to the corresponding turn in the context timeline.

## Purpose and Scope

The `ContextJump` button is registered as an assistant-action in the DeepSeek Harness (DSH) interface, appearing alongside standard actions like "Copy" or "Branch" [src/client/components/contextJump.tsx:1-11](). Its primary responsibilities include:
1.  **Sequence Resolution**: Mapping a message's durable `messageId` to its internal request sequence number (`seq`) using the session's node seat [src/client/components/contextJump.tsx:33-43]().
2.  **State Relay**: Recording the target `seq` in a one-shot `viewFocus` store [src/client/viewFocus.ts:1-6]().
3.  **DOM Navigation**: Programmatically activating the "Context" tab by simulating a click on the harness chrome [src/client/viewFocus.ts:31-39]().

## Data Flow: Chat to Context Jump

The jump process involves a handoff between the Chat UI (where the button lives) and the Context UI (where the focus is applied).

### 1. Natural Language Space to Code Entity Space

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Jump Button** | `ContextJump` [src/client/components/contextJump.tsx:58]() | The React component rendered in the assistant action row. |
| **Message ID** | `messageId` [src/client/components/contextJump.tsx:23]() | The unique identifier for a message in the harness. |
| **Sequence No.** | `seq` [src/client/components/contextJump.tsx:33]() | The integer sequence used by `dsh-context` to index timeline steps. |
| **Focus Store** | `pendingFocus` [src/client/viewFocus.ts:8]() | A module-level `Map` holding the target `seq` for a `sessionId`. |
| **Tab Switcher** | `activateContextTab` [src/client/viewFocus.ts:31]() | Utility to find and click the "Context" tab in the browser DOM. |

### 2. Interaction Logic Diagram

This diagram illustrates the flow from a user clicking the jump button to the Context View focusing on a specific step.

**Jump Sequence Flow**
```mermaid
sequenceDiagram
    participant User
    participant CJ as ContextJump (Component)
    participant VF as viewFocus (Module)
    participant DOM as Browser DOM
    participant CV as ContextView (Component)

    User->>CJ: Clicks Jump Button
    CJ->>CJ: seqOfMessageId(nodes, messageId)
    Note over CJ: Resolves seq from ConversationNodeLike
    CJ->>VF: requestContextFocus(sessionId, seq)
    VF->>VF: Map.set(sessionId, seq)
    CJ->>VF: activateContextTab("Context")
    VF->>DOM: querySelector('button[role="tab"]')
    DOM-->>VF: Tab Button Found
    VF->>DOM: tab.click()
    DOM->>CV: Mounts/Updates Context Tab
    CV->>VF: takeContextFocus(sessionId)
    VF-->>CV: Returns seq
    Note over CV: Pins Timeline to seq
```
**Sources:** [src/client/components/contextJump.tsx:63-70](), [src/client/viewFocus.ts:11-39](), [tests/client/components/contextJump.spec.ts:58-81]()

## Implementation Details

### Sequence Resolution (`seqOfMessageId`)
The `seqOfMessageId` function iterates through the session's nodes to find an `assistant` node matching the provided `messageId`. It is designed with defensive programming to handle "hostile" or malformed node objects that might throw errors during property access [src/client/components/contextJump.tsx:33-43]().

- **Input**: `ConversationNodeLike[]` (provided by `useChat` or `useSession` seats) [src/client/services.ts:16]().
- **Validation**: It ensures the `seq` is a finite number before returning [src/client/components/contextJump.tsx:37]().
- **Error Handling**: Uses a `try-catch` block inside the loop to skip individual corrupt nodes without failing the entire resolution process [src/client/components/contextJump.tsx:35-40]().

### The `viewFocus` Relay
Since the Harness does not provide a direct cross-view state synchronization mechanism for this specific interaction, `dsh-context` implements a "one-shot" relay [src/client/viewFocus.ts:1-6]().

- **`requestContextFocus(sessionId, seq)`**: Sets the target sequence for a specific session. A new request replaces any existing unconsumed request for that session [src/client/viewFocus.ts:11-13]().
- **`takeContextFocus(sessionId)`**: Retrieves the sequence and immediately deletes it from the map, ensuring the jump only happens once per click [src/client/viewFocus.ts:16-21]().

### DOM Navigation (`activateContextTab`)
The plugin navigates to the Context tab by searching for a button with `role="tab"` whose text matches the localized "Context" label [src/client/viewFocus.ts:31-39]().

- **Detection**: It uses `document.querySelectorAll('button[role="tab"]')` [src/client/viewFocus.ts:32]().
- **State Check**: If the tab is already selected (`aria-selected="true"`), it performs no action but returns `true` [src/client/viewFocus.ts:35-36]().
- **Trigger**: Calls `.click()` on the native element to trigger the Harness's internal view switching logic [src/client/viewFocus.ts:35]().

## Component Structure

The button is created via a factory `makeContextJumpButton(kit)` which injects the localization provider (`t`) [src/client/components/contextJump.tsx:56-58]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `messageId` | `unknown` | The durable ID of the message the button is attached to. |
| `sessionId` | `unknown` | The current conversation session ID. |
| `useChat` | `UseChatLike` | Harness hook for accessing chat nodes (0.1.2+). |
| `useSession` | `UseSessionLike` | Harness hook for accessing session snapshots (pre-0.1.2). |

**Sources:** [src/client/components/contextJump.tsx:22-27](), [src/client/viewkit.ts:1-20]()

## Visual Representation
The button uses a custom SVG glyph (`JumpIcon`) consisting of three stacked horizontal bars of varying widths, consistent with the plugin's visual identity and the 16px icon family used in DSH [src/client/components/contextJump.tsx:46-54](). It is wrapped in a `Tooltip` displaying the localized "Jump to Context" title [src/client/components/contextJump.tsx:72-76]().

**Sources:** [src/client/components/contextJump.tsx:46-54](), [src/client/i18n.ts:11]()

---

# Page: Agent Network Graph

# Agent Network Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-network.png](docs/agent-network.png)
- [docs/context-command.png](docs/context-command.png)
- [src/client/agentTree.ts](src/client/agentTree.ts)
- [src/client/components/agentGraph.tsx](src/client/components/agentGraph.tsx)
- [tests/client/agentTree.spec.ts](tests/client/agentTree.spec.ts)
- [tests/client/components/agentGraph.spec.ts](tests/client/components/agentGraph.spec.ts)

</details>



The **Agent Network Graph** is a visualization component located at the footer of the **Context Tab** [src/client/components/agentGraph.tsx:2-5](). it provides a live, hierarchical view of the current agent's entire delegation family, including ancestors, siblings, and subagents [src/client/components/agentGraph.tsx:2-5]().

## Overview

The graph visualizes the "Agent Network" by folding session-list snapshots into a tree structure. Each node in the graph represents a session and functions as a "live donut" chart, displaying that session's context composition and occupancy [src/client/components/agentGraph.tsx:2-5](). 

Key features include:
*   **Zero-RPC Data Flow**: The component consumes existing harness session snapshots (`ctx.sessions.list`) and plugin projections, requiring no additional network requests to render the tree [src/client/components/agentGraph.tsx:7-11]().
*   **Subagent Detection**: Automatically identifies subagents via the `parentId` and `origin: 'subagent'` fields in session rows [src/client/agentTree.ts:6-9]().
*   **Live Stats**: Displays real-time token usage, running status, and context pressure for every agent in the network [src/client/agentTree.ts:7-13]().
*   **Navigation**: Clicking any node in the graph triggers a jump to that specific agent's session within the harness [src/client/components/agentGraph.tsx:5-6]().

### Data Flow: Snapshot to Graph

```mermaid
graph TD
    subgraph "Harness State Space"
        S[("ctx.sessions.list Snapshot")]
    end

    subgraph "Code Entity Space (agentTree.ts)"
        S --> |"agentForestOf()"| F["AgentForest Object"]
        F --> |"layoutForest()"| L["Layout Object (x, y coords)"]
    end

    subgraph "UI Space (agentGraph.tsx)"
        L --> |"makeAgentGraph()"| G["SVG AgentGraph Component"]
        G --> |"Click Node"| Nav["openAgentSession()"]
    end

    style S stroke-dasharray: 5 5
    style Nav stroke-width: 2px
```
**Sources:** [src/client/agentTree.ts:5-13](), [src/client/components/agentGraph.tsx:100-103](), [src/client/components/agentGraph.tsx:116-119]()

## The `AgentForest` Derivation

The graph is backed by the `AgentForest` model, which is derived from the harness's session list. The derivation process performs a lineage walk to find the topmost ancestor and then builds a subtree using a Depth-First Search (DFS) to assign layout columns and rows [src/client/agentTree.ts:10-13]().

### Data Structure: `AgentNode`
Each node in the forest is an `AgentNode`, which aggregates identity, status, and context statistics:

| Field | Description | Source |
| :--- | :--- | :--- |
| `id` | Unique session identifier. | [src/client/agentTree.ts:82]() |
| `label` | The display name or subagent descriptor. | [src/client/agentTree.ts:83]() |
| `depth` | Layout column (root = 0). | [src/client/agentTree.ts:86]() |
| `head` | A `Headline` object containing token occupancy and composition. | [src/client/agentTree.ts:62]() |
| `running` | Boolean indicating if the agent is currently active. | [src/client/agentTree.ts:90]() |
| `billed` | Total tokens billed for this session. | [src/client/agentTree.ts:66]() |

**Sources:** [src/client/agentTree.ts:59-93]()

### Tree Constraints
To maintain UI performance and readability, the graph enforces a hard limit defined by `AGENT_TREE_LIMIT` (set to 25 nodes) [src/client/agentTree.ts:105-106](). Any nodes beyond this limit are aggregated into an `overflow` count displayed in the UI [src/client/agentTree.ts:99-100]().

## Visual Representation and Layout

The graph uses an SVG stage with a responsive layout that adapts to the container width [src/client/components/agentGraph.tsx:78-80]().

### Node Geometry
*   **Node Disc**: The central circle has a radius of `AGENT_NODE_R` (26 units) [src/client/agentTree.ts:109]().
*   **Context Ring**: A fused composition/occupancy ring with radius `AGENT_RING_R` (20 units) surrounds the node [src/client/agentTree.ts:110]().
*   **Color Coding**: The ring color indicates context pressure: Green (<70%), Amber (70-90%), and Red (>=90%) [src/client/components/agentGraph.tsx:42-47]().

### Layout Logic
The `layoutForest` function calculates coordinates based on a grid system:
*   **Vertical Pitch (`LEVEL_H`)**: 154 units, providing space for the node, a 60px caption box, and a link channel [src/client/agentTree.ts:39-40](), [src/client/agentTree.ts:119]().
*   **Horizontal Pitch**: Variable between `SLOT_MIN` (112px) and `SLOT_MAX` (184px) depending on stage width [src/client/agentTree.ts:114-115]().

### Hierarchy Visualization
```mermaid
graph TD
    subgraph "SVG Rendering (agentGraph.tsx)"
        Root["AgentNode (Depth 0)"]
        Sub1["AgentNode (Depth 1)"]
        Sub2["AgentNode (Depth 1)"]
        
        Root --- Link1["lc-agents-link"]
        Root --- Link2["lc-agents-link"]
        Link1 --> Sub1
        Link2 --> Sub2

        Pulse["lc-agents-flow"] -.-> |"If running"| Link1
    end

    subgraph "Projections (agentTree.ts)"
        Sub1 --- P1["contextTimeline"]
        Sub1 --- P2["subagentIdentity"]
    end

    style Pulse stroke-dasharray: 5 5
```
**Sources:** [src/client/components/agentGraph.tsx:153-159](), [src/client/agentTree.ts:85-93](), [src/client/agentTree.ts:6-13]()

## Subagent Detection in the Timeline

Subagents are detected through two primary mechanisms in the `agentTree` logic:
1.  **Lineage Mapping**: The `parentId` field in a session row identifies its position in the hierarchy [src/client/agentTree.ts:138]().
2.  **Identity Projection**: The `subagent` projection provides the `mode` ('one-shot' or 'continuable') and a custom `label` (e.g., "researcher") [src/client/agentTree.ts:54-57]().

The `agentStatsOf` function folds these projections into the `AgentStats` object, which determines how the node is decorated in the graph (e.g., showing a specific subagent badge or duration) [src/client/agentTree.ts:170-173]().

**Sources:** [src/client/agentTree.ts:130-146](), [src/client/agentTree.ts:149-157](), [src/client/agentTree.ts:170-173]()

---

# Page: Shared Utilities and Data Contracts

# Shared Utilities and Data Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/browser.tsx](src/client/components/browser.tsx)
- [src/client/components/contextView.tsx](src/client/components/contextView.tsx)
- [src/client/format.ts](src/client/format.ts)
- [src/client/i18n.ts](src/client/i18n.ts)
- [src/client/viewkit.ts](src/client/viewkit.ts)
- [src/host/fold.ts](src/host/fold.ts)
- [src/host/timeline.ts](src/host/timeline.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [tests/client/format.spec.ts](tests/client/format.spec.ts)
- [tests/host/fold-surface.spec.ts](tests/host/fold-surface.spec.ts)
- [tests/host/helpers/events.ts](tests/host/helpers/events.ts)

</details>



This page describes the cross-cutting utilities and data models shared between the host and client halves of the `dsh-context` plugin. These shared assets ensure that both the server-side event folding and the browser-side UI rendering operate on a unified understanding of token pricing, internationalization, and wire-safe data structures.

## Core Shared Systems

The shared layer is primarily composed of three subsystems that bridge the Node.js environment of the host and the browser environment of the client:

1.  **Wire Type Definitions**: A strict set of interfaces that define how session projections are structured. This serves as the "source of truth" for the data flow from the host's `TimelineState` to the client's `ContextTimeline`.
2.  **ViewKit and Internationalization**: A dependency-injection bag (`ViewKit`) and a bilingual dictionary system that provides formatted strings, localized labels, and shared formatting logic to UI components.
3.  **Token and Cost Estimation**: Heuristic models for estimating token counts (messages, tools, images) and calculating financial costs based on DeepSeek V4 pricing models.

### Data Flow Overview

The following diagram illustrates how shared contracts bridge the gap between host-side processing and client-side visualization.

**Shared Contract Bridge**
```mermaid
graph TD
    subgraph "Host Space (Node.js)"
        [fold.ts] --> |"TimelineState"| [timeline.ts]
        [pricing.ts] --> |"Token Heuristics"| [fold.ts]
    end

    subgraph "Shared Space (Types & Logic)"
        [types.ts] -.-> |"Contract"| [SessionProjectionMap]
        [estimate.ts] -.-> |"Logic"| [pricing.ts]
        [estimate.ts] -.-> |"Logic"| [statsContext.tsx]
    end

    subgraph "Client Space (Browser)"
        [timeline.ts] --> |"ContextTimeline (Wire)"| [contextView.tsx]
        [viewkit.ts] --> |"DI Bag"| [browser.tsx]
        [i18n.ts] --> |"Dictionaries"| [viewkit.ts]
    end

    [SessionProjectionMap] --> |"defines"| [contextTimeline]
    [SessionProjectionMap] --> |"defines"| [contextHeaders]
```
Sources: [src/shared/types.ts:16-43](), [src/host/timeline.ts:26-27](), [src/client/viewkit.ts:1-17](), [src/client/components/contextView.tsx:46-65]()

---

## 4.1 Wire Types and Shared Data Model

The shared type surface is defined in `src/shared/types.ts`. It utilizes TypeScript's declaration merging to augment the harness's projection registry.

*   **`ContextTimeline`**: The primary wire payload, which is a `Snapshot` of the session's state, including current composition, request history, and the model-visible surface nodes [src/shared/types.ts:131-134]().
*   **`SurfaceNode`**: Represents a single item in the model's context (e.g., a message or tool result). It carries metadata like `cat` (Category), `tokens`, and `gone` (for archived nodes) [src/host/timeline.ts:30-43]().
*   **`RequestRecord`**: A historical record of a single model request, capturing the context breakdown (system, tools, user, etc.) at that specific moment [src/host/timeline.ts:45-61]().
*   **`SessionCostUsage`**: Tracks cumulative billed tokens across DeepSeek V4 model families, split by peak and off-peak periods [src/shared/types.ts:90-95]().

For a full breakdown of these types, see [Wire Types and Shared Data Model](#4.1).

---

## 4.2 Internationalization and Formatting

The plugin supports a bilingual UI (Chinese and English) through a centralized dictionary system.

*   **Dictionaries**: `DICT_ZH` and `DICT_EN` provide localized strings for every UI element, from tab labels to complex event descriptions [src/client/i18n.ts:8-155]().
*   **ViewKit**: A factory-generated dependency bag (`makeViewKit`) that bundles the translation function (`t`) with standard formatters. This ensures components like `TrendChart` or `FileCard` use consistent formatting for numbers, time, and durations [src/client/viewkit.ts:19-31]().
*   **Format Utilities**: A suite of functions in `src/client/format.ts` handles:
    *   `fmt`: Suffixing large numbers with `k` or `M` [src/client/format.ts:3-10]().
    *   `fmtDuration`: Converting milliseconds into localized strings (e.g., "3分25秒" or "3m 25s") [src/client/format.ts:60-71]().
    *   `cacheHitPercent`: Calculating the truncated percentage of cache hits to match the harness's internal logic [src/client/format.ts:27-31]().

For details, see [Internationalization and Formatting](#4.2).

---

## 4.3 Parsing Resilience and Sanitization

To prevent UI crashes ("white screens") caused by unexpected or malformed projection data, the plugin implements a "no-white-screen" guarantee through sanitization functions.

*   **Shape Guards**: Functions like `timelineOf`, `headersOf`, and `contextPressureOf` act as runtime validators. They ensure that even if the host sends a partial or older version of the data, the client receives a safe, default-filled object [src/client/components/contextView.tsx:72-94]().
*   **Host-Side Fold Contract**: The host's `applyTimeline` logic is designed to be resilient against hostile or interleaved logs, ensuring that state remains plain JSON and bounded by retention limits [src/host/fold.ts:11-20]().

For details, see [Parsing Resilience and Sanitization](#4.3).

---

## Token Pricing and Estimation Logic

The plugin shares logic for estimating the "weight" of context items before they are officially billed by a provider.

| Entity | Estimation Strategy | Source |
| :--- | :--- | :--- |
| **Text Messages** | Fixed density heuristic (~4 chars ≈ 1 token) | [src/client/i18n.ts:140]() |
| **System Prompt** | `estimateSystemTokens` shared logic | [src/host/fold.ts:23]() |
| **Images** | Count-based pricing integrated into `SurfaceNode` | [src/shared/types.ts:75-80]() |
| **Tools** | Schema-based estimation for tool definitions | [src/host/fold.ts:27]() |

**Token Estimation Entity Map**
```mermaid
graph LR
    subgraph "Code Entities"
        [pricing.ts] --> [estimateMessage]
        [pricing.ts] --> [estimateToolsTotal]
        [estimate.ts] --> [estimateSystemTokens]
    end

    subgraph "Natural Language Concepts"
        [estimateMessage] --- "User/Assistant Messages"
        [estimateToolsTotal] --- "Tool Definitions"
        [estimateSystemTokens] --- "System Instructions"
    end
```
Sources: [src/host/fold.ts:22-34](), [src/shared/types.ts:52-60]()

---

# Page: Wire Types and Shared Data Model

# Wire Types and Shared Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/services.ts](src/client/services.ts)
- [src/host/fold.ts](src/host/fold.ts)
- [src/host/timeline.ts](src/host/timeline.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



The `dsh-context` plugin relies on a strictly defined shared data model that facilitates communication between the Node.js Host and the browser Client. This model is delivered via the `ctx.sessionProjections` service provided by the DeepSeek Harness (DSH) framework [[src/shared/types.ts:1-6]]().

## Shared Projection Augmentation

The plugin extends the framework's `SessionProjectionMap` and `SessionProjectionStateMap` to register two primary data units: `contextTimeline` and `contextHeaders` [[src/shared/types.ts:16-38]]().

| Projection Key | Wire Type | Role |
| :--- | :--- | :--- |
| `contextTimeline` | `ContextTimeline` | The main snapshot containing history, cost, and surface nodes [[src/shared/types.ts:28]](). |
| `contextHeaders` | `ContextHeaders` | Heavy content (system prompts, tool schemas) fetched on-demand [[src/shared/types.ts:37]](). |

### Data Flow: Host to Client

The following diagram illustrates how the shared types bridge the gap between the server-side event log and the client-side UI components.

**Natural Language to Code Entity Space: Projection Pipeline**

```mermaid
graph TD
    subgraph "Host (Node.js)"
        A["Session Event Log"] --> B["applyTimeline()"]
        B --> C["TimelineState"]
        C --> D["buildTimelineView()"]
    end

    subgraph "Shared Contract (src/shared/types.ts)"
        D -- "Pushes Wire Value" --> E["ContextTimeline (Snapshot)"]
    end

    subgraph "Client (Browser)"
        E -- "useProjection('contextTimeline')" --> F["ContextViewBody"]
        F --> G["TrendChart"]
        F --> H["ContextBrowser"]
    end

    style E stroke-width:4px
```
Sources: [[src/host/fold.ts:6-9]](), [[src/host/timeline.ts:4-13]](), [[src/shared/types.ts:21-28]]()

---

## The ContextTimeline (Snapshot)

The `ContextTimeline` is the primary wire type. It is an alias for the `Snapshot` interface, representing the complete state of a session's context at a specific sequence number (`seq`) [[src/shared/types.ts:134]]().

### Core Snapshot Structure
- **`current`**: A `TokenUsage` breakdown of the active context (system, tools, user, inject, assistant, tool) [[src/shared/types.ts:52-60]]().
- **`requests`**: An array of `RequestRecord` objects representing every LLM interaction [[src/shared/types.ts:88]]().
- **`nodes`**: The "Surface Nodes" currently visible to the model [[src/shared/types.ts:107]]().
- **`archive`**: Recently removed nodes used for historical reconstruction in the UI [[src/shared/types.ts:116]]().
- **`cost` & `timing`**: Cumulative session-wide metrics [[src/shared/types.ts:95-101]]().

### SurfaceNode and History
A `SurfaceNode` represents a single logical unit in the context (e.g., a message or a tool result).

```mermaid
classDiagram
    class SurfaceNode {
        +number seq
        +number tokens
        +Category cat
        +string text
        +number gone
        +string[] calls
    }
    class RequestRecord {
        +number seq
        +number total
        +number system
        +number tools
        +number prompt
    }
    class ContextEventRecord {
        +number seq
        +string kind
        +string detail
    }
    Snapshot --> SurfaceNode : nodes/archive
    Snapshot --> RequestRecord : requests
    Snapshot --> ContextEventRecord : events
```
Sources: [[src/shared/types.ts:47-128]](), [[src/host/timeline.ts:30-43]]()

---

## Cost and Timing Models

The shared model includes specific structures for tracking financial and performance metrics across the session lifetime.

### SessionCostUsage
This structure tracks billed tokens per DeepSeek V4 model family (`flash` or `pro`) and pricing period (`peak` or `off`) [[src/host/timeline.ts:98-101]]().
- **Buckets**: `uncached`, `cacheRead`, `cacheWrite`, and `output` [[src/host/timeline.ts:91-96]]().

### TimingTotals
Aggregates performance data for the entire session [[src/host/timeline.ts:108-115]]():
- `wallMs`: Total real-world time.
- `lmMs`: Total time spent waiting for Language Model responses.
- `toolsMs`: Total time spent executing tools.
- `tools`: A record of `ToolTimingTotals` keyed by tool name, tracking call counts and duration per tool [[src/host/timeline.ts:114]]().

---

## Host-Side State Persistence

While the `ContextTimeline` is what the client sees, the Host maintains a more complex `TimelineState` to enable incremental folding of the session log.

**Code Entity Space: Host State vs. Wire Snapshot**

| Entity in `TimelineState` | Entity in `Snapshot` | Description |
| :--- | :--- | :--- |
| `surface: SurfaceNode[]` | `nodes: SurfaceNode[]` | The active context nodes [[src/host/fold.ts:66]](). |
| `archived: SurfaceNode[]` | `archive: SurfaceNode[]` | Nodes removed by compaction [[src/host/fold.ts:93]](). |
| `stepStart: {time: number}` | *(Internal Only)* | Tracks duration of the active step [[src/host/fold.ts:118]](). |
| `callNames: Record<...>` | *(Internal Only)* | Maps tool call IDs to names for timing [[src/host/fold.ts:127]](). |
| `pendingShadowedSeqs` | *(Internal Only)* | Shadow Price Protocol state for compaction [[src/host/fold.ts:138]](). |

Sources: [[src/host/fold.ts:64-145]](), [[src/host/timeline.ts:142-166]]()

---

## Wire Validation (Zod Schemas)

The host uses `zod` schemas to ensure that the data sent over the wire strictly adheres to the shared contract, preventing runtime errors in the browser due to schema drift.

- **`surfaceNodeSchema`**: Validates categories (`user`, `inject`, `assistant`, `tool`) and optional fields like `imgs` or `skill` [[src/host/timeline.ts:30-43]]().
- **`requestRecordSchema`**: Ensures all token counts are non-negative integers [[src/host/timeline.ts:45-61]]().
- **`contextTimelineSchema`**: The top-level validator for the `contextTimeline` projection payload [[src/host/timeline.ts:117-134]]().

Sources: [[src/host/timeline.ts:29-166]]()

---

# Page: Internationalization and Formatting

# Internationalization and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/browser.tsx](src/client/components/browser.tsx)
- [src/client/components/contextView.tsx](src/client/components/contextView.tsx)
- [src/client/format.ts](src/client/format.ts)
- [src/client/i18n.ts](src/client/i18n.ts)
- [src/client/viewkit.ts](src/client/viewkit.ts)
- [tests/client/format.spec.ts](tests/client/format.spec.ts)
- [tests/host/fold-surface.spec.ts](tests/host/fold-surface.spec.ts)
- [tests/host/helpers/events.ts](tests/host/helpers/events.ts)

</details>



The `dsh-context` plugin implements a comprehensive internationalization (i18n) and data formatting system designed for technical precision and bilingual support (Chinese and English). This system ensures that complex token metrics, durations, and event labels remain consistent across the Trend Chart, Context Browser, and Stats cards.

## Internationalization System

The i18n system is built around a dictionary-based translation mechanism. It supports parameter interpolation and provides specialized helpers for category and event labeling.

### Dictionaries and Translation
UI strings are stored in bilingual dictionaries: `DICT_ZH` (Chinese) and `DICT_EN` (English). These dictionaries cover all UI surfaces, including category labels (`cat.*`), statistical hints (`stats.*`), and file activity metadata (`files.*`).

- **`Translate` Type**: A function signature `(key: string, params?: Record<string, string | number>) => string` used for retrieving localized strings with optional variable injection `[src/client/i18n.ts:6-6]()`.
- **Interpolation**: Strings like `'timing.lmTimes': '{n}次'` or `'detail.estTotal': '估算合计 ≈ {n}'` use curly braces for dynamic values `[src/client/i18n.ts:36-67]()`.

### Category and Event Labels
The system provides semantic labeling for internal data types:
- **`catLabel`**: Maps internal category identifiers (e.g., `system`, `tools`, `assistant`) to localized names (e.g., "系统提示词", "工具结果") `[src/client/viewkit.ts:27-27]()`.
- **`eventLabel`**: Generates human-readable descriptions for timeline events like context compaction or model switches. For example, a model switch event generates "模型切换：{a} → {b}" `[src/client/i18n.ts:149-149]()`.
- **`eventAt`**: Formats the temporal location of an event, supporting single steps (`第 {t} 轮 · 第 {s} 步`) or ranges across turns `[src/client/i18n.ts:83-85]()`.

### Translation Data Flow
The following diagram illustrates how raw keys from components are resolved into localized strings through the `ViewKit`.

**Diagram: I18n Resolution Pipeline**
```mermaid
graph LR
    subgraph "Code Entity Space"
        A["Component (e.g. Browser)"] -- "kit.t('stats.turns')" --> B["ViewKit.t"]
        B --> C["DICT_ZH / DICT_EN"]
        D["EventList"] -- "kit.eventLabel(ev)" --> E["makeEventText"]
        E -- "Interpolate {a} -> {b}" --> B
    end

    subgraph "Natural Language Space"
        C --> F["'轮次' / 'Turns'"]
        B --> G["'模型切换: gpt-4 -> deepseek-v3'"]
    end
```
Sources: `[src/client/viewkit.ts:19-31]()`, `[src/client/i18n.ts:8-60]()`.

## Formatting Utilities

Formatting utilities in `src/client/format.ts` provide standardized representations for tokens, time, and data shares.

### Numeric and Token Formatting
- **`fmt(n)`**: Formats large numbers using `k` (thousands) and `M` (millions) suffixes with one decimal place. Small numbers are rounded to integers `[src/client/format.ts:3-10]()`.
- **`fmtBytes(n)`**: Specialized for file sizes, using `B`, `kB`, and `MB` thresholds `[src/client/format.ts:13-18]()`.
- **`cacheHitPercent(reads, billed)`**: Calculates the cache-hit ratio. Crucially, it **truncates** (rather than rounds) to two decimal places to match the official DeepSeek Harness behavior `[src/client/format.ts:27-31]()`.

### Time and Duration
- **`fmtTime(t)`**: Converts timestamps to a 24-hour `HH:MM:SS` format using the `en-GB` locale for consistency `[src/client/format.ts:33-38]()`.
- **`fmtDuration(ms, lang)`**: Formats active durations. It scales dynamically from `ms` to `s`, then to `m/s` and `h/m` based on the magnitude. It also handles bilingual units (e.g., "秒" vs "s") `[src/client/format.ts:60-71]()`.

### Proportional Formatting
- **`fmtShare(part, total)`**: Calculates percentages for stacked bars and timing slices. It includes a "crumb" protector that shows `<0.1%` for non-zero values that would otherwise round to zero, and caps at `100.0%` `[src/client/format.ts:46-52]()`.

| Function | Input | Output (EN) | Output (ZH) |
| :--- | :--- | :--- | :--- |
| `fmt` | `1534` | `1.5k` | `1.5k` |
| `fmtDuration` | `205000` | `3m 25s` | `3分25秒` |
| `fmtShare` | `1, 2000` | `<0.1%` | `<0.1%` |
| `cacheHitPercent`| `1, 3` | `33.33` | `33.33` |

Sources: `[src/client/format.ts:1-71]()`, `[tests/client/format.spec.ts:9-127]()`.

## ViewKit Factory

The `ViewKit` is a dependency-injection bag created once per plugin application. It bundles the translation service with all formatting utilities to ensure components have a single source of truth for presentation logic.

### Implementation
The `makeViewKit` factory consumes the `Translate` function provided by the harness and attaches the specialized labelers and formatters.

- **Definition**: `[src/client/viewkit.ts:8-17]()`
- **Factory**: `[src/client/viewkit.ts:19-31]()`

**Diagram: ViewKit Composition**
```mermaid
classDiagram
    class ViewKit {
        +t: Translate
        +fmt(n): string
        +fmtTime(t): string
        +fmtDuration(ms, lang): string
        +fmtShare(part, total): string
        +catLabel(key): string
        +eventLabel(ev): string
    }

    class FormatUtils {
        <<module>>
        fmt()
        fmtTime()
        fmtDuration()
        fmtShare()
    }

    class I18nModule {
        <<module>>
        DICT_ZH
        DICT_EN
        Translate
    }

    ViewKit ..> FormatUtils : imports
    ViewKit ..> I18nModule : consumes Translate
    ViewKit ..> "src/client/components/events" : uses makeEventText
```
Sources: `[src/client/viewkit.ts:1-31]()`, `[src/client/components/contextView.tsx:46-66]()`.

## Technical Patterns

### Sanitization and Resilience
The formatting functions are designed to be "crash-proof." Functions like `fmt`, `fmtBytes`, and `fmtTime` explicitly check for `null`, `undefined`, or `NaN` and return a placeholder dash (`—`) instead of throwing errors `[src/client/format.ts:4, 14, 36]()`. This supports the plugin's "no-white-screen" guarantee.

### Consumption in Components
Components receive the `ViewKit` via their factory functions. For example, `makeContextView` uses `kit.t` to initialize sub-components and error boundaries `[src/client/components/contextView.tsx:51-66]()`. The `ContextBrowser` uses `kit.fmt` to display line counts and token estimates within `Section` headers `[src/client/components/browser.tsx:175-181]()`.

Sources: `[src/client/components/contextView.tsx:46-66]()`, `[src/client/components/browser.tsx:148-168]()`.

---

# Page: Parsing Resilience and Sanitization

# Parsing Resilience and Sanitization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/client/services.ts](src/client/services.ts)

</details>



The `dsh-context` plugin operates within the DeepSeek Harness (DSH) ecosystem, where it consumes data from both the host-side Cordis environment and the client-side browser context. A core design principle of the plugin is the **"no-white-screen guarantee"**: no malformed data, hostile input, or version mismatch in the harness should ever cause a React render crash or a host-side process failure.

This resilience is achieved through a layer of sanitization functions and a strict "fold contract" on the host side, ensuring that the UI always degrades gracefully to a metadata-only or empty state rather than throwing exceptions.

## The Sanitization Layer

Every projection consumed by the client is passed through a sanitization function. These functions serve as a "trust boundary," converting potentially `unknown` or malformed wire data into typed, safe objects that the UI components can reliably render.

### Timeline and Pressure Sanitization

The `timelineOf` and `contextPressureOf` functions are the primary entry points for the main Context View and Modal. They ensure that even if the session projection is missing or partially corrupted, the UI receives a valid structure.

| Function | Purpose | Failure Mode |
| :--- | :--- | :--- |
| `timelineOf` | Sanitizes `ContextTimeline` data. | Returns a default empty timeline with zeroed stats. |
| `contextPressureOf` | Sanitizes `ContextPressure` (current usage vs. limit). | Returns `0` for all ratios and `null` for limits. |
| `contextBreakdownOf` | Sanitizes the category breakdown (Messages, Tools, etc.). | Returns an empty object. |

### Implementation Details

These functions utilize defensive programming patterns, such as checking for array types and providing default values for missing numeric properties.

```mermaid
graph TD
    subgraph "Untrusted Wire Data"
        Input["Projection Data (unknown)"]
    end

    subgraph "Sanitization Functions (src/client/services.ts)"
        T["timelineOf()"]
        P["contextPressureOf()"]
        B["contextBreakdownOf()"]
        H["headersOf()"]
    end

    subgraph "Safe UI State"
        Output["Typed & Validated Objects"]
    end

    Input --> T
    Input --> P
    Input --> B
    Input --> H
    T --> Output
    P --> Output
    B --> Output
    H --> Output
```

**Sources:**
- `timelineOf` definition: [src/client/services.ts:246-277]()
- `contextPressureOf` definition: [src/client/services.ts:279-297]()
- `contextBreakdownOf` definition: [src/client/services.ts:299-317]()

---

## Host-Side Fold Contract

The host-side architecture relies on an "event folding" mechanism. As events occur in the harness (e.g., messages sent, tool calls executed), they are "folded" into a projection state. The **Total Host-Side Fold Contract** dictates that the `applyTimeline` state machine must never throw, regardless of the event content.

### The `applyTimeline` Pipeline

The folding logic is encapsulated in `applyTimeline`, which processes `ContextEventRecord` objects. It maintains internal consistency by:
1.  **Sequence Validation**: Ensuring events are processed or ignored based on their sequence numbers.
2.  **Type Guarding**: Using `isContextEvent` to verify the shape of incoming events before processing.
3.  **State Isolation**: Each session has its own `TimelineState`, preventing cross-talk or global state corruption.

```mermaid
sequenceDiagram
    participant H as DSH Host
    participant F as applyTimeline (Host)
    participant S as TimelineState
    participant P as buildTimelineView

    H->>F: Dispatch ContextEventRecord
    Note over F: Validate Event Shape & Seq
    F->>S: Update Steps/Turns
    F->>S: Calculate Token Deltas
    S-->>F: Updated State
    F->>P: Project to Wire Format
    P-->>H: Push to Client
```

**Sources:**
- `applyTimeline` implementation: [src/host/index.ts:53]() (approximate range based on project structure)
- `TimelineState` interface: [src/shared/types.ts:140-160]() (approximate range)

---

## Hostile-Input Protection Patterns

To protect against hostile or malformed inputs (e.g., extremely large token counts, invalid image dimensions, or recursive tool calls), the plugin employs several protection patterns:

### 1. Image Metadata Sanitization
When processing images, the `imageLoaderOf` utility catches throwing service reads and returns `undefined` if the harness service (`resolveImage` or `imageUrl`) is absent or hostile. This prevents a single bad image reference from breaking the entire conversation view.

**Sources:**
- `imageLoaderOf` implementation: [src/client/services.ts:118-136]()

### 2. Recursive Tool Call (PTC) Protection
In `fileActivityOf`, which parses tool executions into file entries, the logic for recursive "Code-Mode" (PTC) calls is designed to be structurally defensive. Every block is re-proven at runtime, and malformed shapes are dropped rather than processed.

**Sources:**
- `ConversationNodeLike` subCalls documentation: [src/client/services.ts:65-71]()

### 3. Timing and Header Resilience
The `timingOf` and `headersOf` functions ensure that performance metrics and historical context headers are always iterable, even if the underlying data structure has changed between harness versions.

| Function | Protection Logic |
| :--- | :--- |
| `timingOf` | Ensures `totals` and `tools` objects exist; defaults to `0` for durations. |
| `headersOf` | Validates `HeaderRecord` array; ensures `epoch` and `tokens` are numbers. |

**Sources:**
- `headersOf` definition: [src/client/services.ts:319-338]()
- `timingOf` definition: [src/client/services.ts:340-362]()

---

## Summary of Sanitization Functions

The following table maps the shared types to their respective client-side sanitizers used in components like `ContextModal` and `ContextView`.

| Shared Type | Sanitizer Function | File Location |
| :--- | :--- | :--- |
| `ContextTimeline` | `timelineOf` | [src/client/services.ts:246]() |
| `ContextPressure` | `contextPressureOf` | [src/client/services.ts:279]() |
| `ContextBreakdown` | `contextBreakdownOf` | [src/client/services.ts:299]() |
| `ContextHeaders` | `headersOf` | [src/client/services.ts:319]() |
| `TimingTotals` | `timingOf` | [src/client/services.ts:340]() |

**Sources:**
- `ContextModal` usage of sanitizers: [src/client/components/contextModal.tsx:37-48]()
- `src/client/services.ts` full content.

---

# Page: UI Styling System

# UI Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/styles/base.css](src/client/styles/base.css)
- [src/client/styles/browser.css](src/client/styles/browser.css)
- [src/client/styles/detailSections.css](src/client/styles/detailSections.css)
- [src/client/styles/fileCard.css](src/client/styles/fileCard.css)
- [src/client/styles/jump.css](src/client/styles/jump.css)
- [src/client/styles/settings.css](src/client/styles/settings.css)
- [src/client/styles/stats.css](src/client/styles/stats.css)

</details>



The `dsh-context` styling system is built on a modular CSS architecture designed for high-density information display within the DeepSeek Harness (DSH) ecosystem. It employs a strict `.lc-*` (Logical Context) namespace to prevent collisions with the host environment and utilizes a custom injection pipeline to deliver styles alongside the client-side bundle.

## Architecture Overview

The styling system is divided into a shared base layer and specialized component stylesheets. This hierarchy ensures consistent chrome (cards, toggles, tooltips) while allowing complex visualizations like the Trend Chart or Agent Graph to maintain isolated layout logic.

### Namespace and Variables
All styles use the `lc-` prefix for classes [src/client/styles/base.css:9-15](). The system relies heavily on `dsw-alias-*` CSS variables provided by the DSH host environment to maintain theme compatibility (e.g., `--dsw-alias-bg-layer-1`, `--dsw-alias-border-l2`) [src/client/styles/base.css:11-15]().

### CSS Injection Pipeline
Styles are managed via the `tsdown` build pipeline. During the build process, CSS files are bundled and prepared for injection into the browser DOM when the plugin initializes. The loading order is significant: `base.css` is imported first to establish shared definitions, followed by component-specific sheets that may override or refine these styles [src/client/styles/base.css:1-8]().

## System Mapping

The following diagrams bridge the gap between visual layout concepts and the underlying CSS entities.

### Layout Anatomy Mapping
"How visual containers map to CSS classes"

```mermaid
graph TD
    subgraph "Natural Language Space"
        ROOT["Plugin Root Container"]
        CARD["Information Card"]
        GRID["Responsive Column Grid"]
        TOGGLE["Segmented Control"]
        TIP["Floating Tooltip"]
    end

    subgraph "Code Entity Space (.lc-* Namespace)"
        LC_ROOT[".lc-root"]
        LC_CARD[".lc-card"]
        LC_COLS[".lc-cols / .lc-col"]
        LC_GRAN[".lc-gran / .lc-gran-btn"]
        LC_TIP[".lc-tip"]
    end

    ROOT --> LC_ROOT
    CARD --> LC_CARD
    GRID --> LC_COLS
    TOGGLE --> LC_GRAN
    TIP --> LC_TIP
```
**Sources:** [src/client/styles/base.css:9-33]()

### Component Style Distribution
"Association of UI modules with their specific stylesheets"

```mermaid
graph LR
    subgraph "UI Modules"
        TC["Trend Chart"]
        CB["Context Browser"]
        FC["File Activity Card"]
        RD["Request Detail"]
        ST["Stats & Totals"]
    end

    subgraph "CSS Entities"
        TCCSS["trendChart.css"]
        BRCSS["browser.css"]
        FCCSS["fileCard.css"]
        REQCSS["requestDetail.css"]
        STCSS["stats.css"]
    end

    TC --- TCCSS
    CB --- BRCSS
    FC --- FCCSS
    RD --- REQCSS
    ST --- STCSS
```
**Sources:** [src/client/styles/stats.css:1-10](), [src/client/styles/fileCard.css:1-5](), [src/client/styles/browser.css:1-5]()

## Core Subsystems

### 1. Base Layout and Card System
The foundation of the UI is the `.lc-root` container, which manages padding and scroll behavior [src/client/styles/base.css:9](). Content is organized into `.lc-card` units that use a standardized border and radius [src/client/styles/base.css:15](). 

Key layout features include:
*   **Column Grid:** Uses `.lc-cols` and `.lc-col` to create flexible, wrapping layouts [src/client/styles/base.css:38-41]().
*   **Responsive Reflow:** Employs CSS Container Queries (`container: lc-head-card / inline-size`) to adjust internal card layouts based on available width rather than just viewport size [src/client/styles/base.css:52-59]().
*   **Composer Suppression:** A specific rule using `:has()` selectors to hide the chat composer when the Context view is active, ensuring the plugin owns the full interaction space [src/client/styles/base.css:70]().

For details, see [Base Layout and Card System](#5.1).

### 2. Component-Specific Stylesheets
Each major functional area has a dedicated stylesheet to handle its unique visualization requirements:

*   **Stats & Donut Charts:** `stats.css` defines the 2x4 grid for token/event counts and the interactive donut legend with hover-syncing between the chart and the list [src/client/styles/stats.css:7-16, 49-54]().
*   **Context Browser:** `browser.css` manages the accordion-style category rows, disclosure chevrons, and the token delta pills [src/client/styles/browser.css:10-14, 24-36]().
*   **File Activity:** `fileCard.css` handles the specialized "purpose" badges (read/write/search) and the hierarchical tree-guide rail for operation logs [src/client/styles/fileCard.css:32-37, 49-51]().
*   **Detail Sections:** `detailSections.css` provides styling for tool-call schemas, argument tables, and Markdown overrides to ensure high-density text remains readable [src/client/styles/detailSections.css:3-9, 30-36]().

For details, see [Component-Specific Stylesheets](#5.2).

## Technical Constraints
*   **Color Usage:** The system avoids hardcoded hex colors, preferring `color-mix` with brand variables (e.g., `color-mix(in srgb, var(--dsw-alias-brand-primary) 14%, transparent)`) to maintain legibility in both light and dark modes [src/client/styles/fileCard.css:35-37]().
*   **Transitions:** Standardized transitions use `--ds-transition-duration` and `--ds-ease-in-out` for consistent UI feel [src/client/styles/base.css:24, 33]().

---

**Sources:**
*   [src/client/styles/base.css:1-70]()
*   [src/client/styles/stats.css:1-80]()
*   [src/client/styles/fileCard.css:1-57]()
*   [src/client/styles/browser.css:1-57]()
*   [src/client/styles/detailSections.css:1-65]()
*   [src/client/styles/jump.css:1-5]()
*   [src/client/styles/settings.css:1-17]()

---

# Page: Base Layout and Card System

# Base Layout and Card System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/styles/base.css](src/client/styles/base.css)
- [src/client/styles/modal.css](src/client/styles/modal.css)
- [src/client/styles/stackedBar.css](src/client/styles/stackedBar.css)
- [src/client/styles/stats.css](src/client/styles/stats.css)

</details>



The **dsh-context** UI is built on a custom CSS framework namespaced with the `.lc-` (Layout/Context) prefix. It utilizes a card-based architecture that leverages CSS Container Queries and Flexbox to provide a responsive, "dashboard-like" experience within the DeepSeek Harness (DSH) conversation sidebar and tabs.

## Core Containers and Layout

The layout is anchored by the `.lc-root` container, which serves as the viewport for the Context tab. It manages internal padding and vertical scrolling to ensure content remains accessible regardless of the host panel's height [src/client/styles/base.css:9-9]().

### Grid and Column System
The layout employs a flexible column system (`.lc-cols`) that uses `flex-wrap: wrap` to reflow content based on available width [src/client/styles/base.css:38-38]().
*   **`.lc-cols`**: A flex container with a standard 14px gap [src/client/styles/base.css:38-38]().
*   **`.lc-col`**: Individual column units that grow to fill space but maintain a `min-width` of 280px to prevent UI fragmentation [src/client/styles/base.css:39-39]().
*   **`.lc-head`**: A specialized top-row container that quarters the width into four equal cards (Context, Timing, Tokens, and Plugin Info) using `flex: 1 1 0` [src/client/styles/base.css:45-59]().

### Component Hierarchy Diagram
This diagram maps the high-level layout entities to their corresponding CSS classes and structural roles.

"Layout System Map"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Root["Root Viewport"]
        HeaderRow["Top Stats Bar"]
        MainGrid["Main Content Grid"]
        InfoCard["Data Card"]
    end

    subgraph "Code Entity Space (.lc- namespace)"
        RootClass[".lc-root"]
        HeadClass[".lc-head"]
        ColsClass[".lc-cols"]
        ColUnit[".lc-col"]
        CardClass[".lc-card"]
    end

    Root --> RootClass
    HeaderRow --> HeadClass
    MainGrid --> ColsClass
    ColsClass --> ColUnit
    HeadClass --> CardClass
    ColUnit --> CardClass
```
Sources: [src/client/styles/base.css:9-59]()

## Card Anatomy

The `.lc-card` is the primary unit of containment. It uses the DSH alias system for consistent styling with the host application.

| Class | Role | Implementation Detail |
| :--- | :--- | :--- |
| `.lc-card` | Main container | Background `var(--dsw-alias-bg-layer-1)`, border `var(--dsw-alias-border-l2)`, and 10px radius [src/client/styles/base.css:15-15](). |
| `.lc-card-title` | Header area | Uses `flex-wrap: wrap` to allow controls (toggles/chips) to drop to a new line under width pressure [src/client/styles/base.css:18-18](). |
| `.lc-card-title-text` | Label | Bold text, `white-space: nowrap` to prevent title splitting [src/client/styles/base.css:19-19](). |
| `.lc-card-sub` | Sub-label | Muted secondary text, typically used for units or auxiliary info [src/client/styles/stats.css:30-30](). |

Sources: [src/client/styles/base.css:15-19](), [src/client/styles/stats.css:30-30]()

## Interactive Components

### Granularity Toggle (`.lc-gran`)
The segmented control used for switching between "Step" and "Turn" views in charts or browser views.
*   **Structure**: A container with `background: var(--dsw-alias-bg-layer-2)` and `padding: 1px` to create a "well" effect for buttons [src/client/styles/base.css:20-20]().
*   **Buttons**: `.lc-gran-btn` handles the inactive state, while `.lc-gran-on` applies the primary brand fill [src/client/styles/base.css:24-26]().

### Tooltip Chrome (`.lc-tip`)
A shared tooltip system used across the plugin (Stats, Stacked Bars, File Activity).
*   **Positioning**: Absolute positioning with `z-index: 6` and a `max-content` width [src/client/styles/base.css:33-33]().
*   **Styling**: Features a shadow (`var(--dsw-shadow-lv3)`) and a subtle border to distinguish it from the card background [src/client/styles/base.css:33-33]().
*   **Reveal Logic**: Managed via `opacity` transitions. Components like `.lc-stat-tipped:hover .lc-stat-tip` trigger the visibility [src/client/styles/stats.css:21-25]().

Sources: [src/client/styles/base.css:20-33](), [src/client/styles/stats.css:21-25]()

## Responsive Reflow with Container Queries

To maintain readability in the narrow DSH sidebar, the plugin uses **CSS Container Queries** instead of standard Media Queries.

1.  **Declaration**: Cards in the `.lc-head` row are declared as containers: `container: lc-head-card / inline-size;` [src/client/styles/base.css:59-59]().
2.  **Adaptive Behavior**:
    *   **Normal**: Stats cards (like Tokens or Timing) display a donut chart next to a legend row [src/client/styles/stats.css:42-42]().
    *   **Narrow (< 320px)**: The donut cards switch to a compact side-by-side anatomy [src/client/styles/base.css:52-54]().
    *   **Very Narrow (< 240px)**: The ring stacks vertically over the legend to prevent figure truncation [src/client/styles/base.css:54-55]().

Sources: [src/client/styles/base.css:52-59](), [src/client/styles/stats.css:42-42]()

## Composer Suppression Rule

A critical integration detail is the suppression of the DSH message composer when the Context tab is active. The CSS selector `[data-conversation-scroll]:has(.lc-root) > [data-composer-seat]` targets the composer container and sets `display: none` [src/client/styles/base.css:70-70](). 

This rule ensures that the Context view has maximum vertical space and prevents users from sending messages while inspecting historical context, except when specific interaction keys (like `data-approval-key`) are present [src/client/styles/base.css:70-70]().

### Interaction Flow Diagram
This diagram illustrates how the CSS rules and DOM structure interact to manage the UI state.

"UI State and Suppression Flow"
```mermaid
graph LR
    subgraph "DSH Host DOM"
        ConvScroll["[data-conversation-scroll]"]
        Composer["[data-composer-seat]"]
    end

    subgraph "dsh-context UI"
        LCRoot[".lc-root"]
    end

    ConvScroll -- "contains" --> LCRoot
    ConvScroll -- "contains" --> Composer
    
    LCRoot -- "Triggers CSS Rule" --> Suppression["display: none"]
    Suppression -- "Applies to" --> Composer
    
    subgraph "Exemption Logic"
        ApprovalKey["[data-approval-key]"]
        QuestionKey["[data-question-key]"]
    end
    
    ApprovalKey -- "Negates" --> Suppression
    QuestionKey -- "Negates" --> Suppression
```
Sources: [src/client/styles/base.css:70-70]()

---

# Page: Component-Specific Stylesheets

# Component-Specific Stylesheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/styles/agentGraph.css](src/client/styles/agentGraph.css)
- [src/client/styles/attachments.css](src/client/styles/attachments.css)
- [src/client/styles/browser.css](src/client/styles/browser.css)
- [src/client/styles/detailSections.css](src/client/styles/detailSections.css)
- [src/client/styles/events.css](src/client/styles/events.css)
- [src/client/styles/fileCard.css](src/client/styles/fileCard.css)
- [src/client/styles/jump.css](src/client/styles/jump.css)
- [src/client/styles/requestDetail.css](src/client/styles/requestDetail.css)
- [src/client/styles/settings.css](src/client/styles/settings.css)

</details>



The `dsh-context` UI is styled using a modular CSS architecture where each major functional area has a dedicated stylesheet. These styles are scoped under the `.lc-*` namespace to prevent collisions with the host DeepSeek Harness environment and are injected via the `tsdown` CSS pipeline.

## Overview of Component Styles

| Stylesheet | Primary Target Component | Key UI Elements |
| :--- | :--- | :--- |
| `browser.css` | `ContextBrowser` | Category accordions, step pickers, delta pills, chevrons. |
| `requestDetail.css` | `RequestDetail` | Brief lanes, metric pills, delta bars, trend tooltips. |
| `fileCard.css` | `FileCard` | Operation logs, language badges, purpose filters. |
| `detailSections.css` | `Section` / `RichText` | Tool-call tables, parameter rows, markdown overrides. |
| `agentGraph.css` | `AgentGraph` | SVG nodes, flow pulses, composition rings, legends. |
| `attachments.css` | `Images` | Grid thumbnails, lightbox mask, metadata rows. |
| `events.css` | `Events` | Event log rows, kind-specific color chips. |
| `settings.css` | `SettingsCard` | Accordion headers, select inputs, description text. |

**Sources:** [src/client/styles/browser.css:1-57](), [src/client/styles/requestDetail.css:1-65](), [src/client/styles/fileCard.css:1-57](), [src/client/styles/detailSections.css:1-80](), [src/client/styles/agentGraph.css:1-46](), [src/client/styles/attachments.css:1-15](), [src/client/styles/events.css:1-20](), [src/client/styles/settings.css:1-17]()

---

## The Context Browser (`browser.css`)

The browser styles manage the hierarchical view of the context composition. It utilizes a custom CSS-drawn chevron to ensure crisp rendering at any zoom level without glyph wobbling [src/client/styles/browser.css:24-29]().

### Visual Anatomy to Code Mapping
The following diagram bridges the visual elements seen in the Context Browser to their corresponding CSS classes and React components.

**Diagram: Browser Style Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Step Selector"]
        B["Category Row"]
        C["Token Delta"]
        D["Element Row"]
    end

    subgraph "Code Entity Space (browser.css)"
        A --> B1[".lc-br-pick"]
        B --> B2[".lc-br-cat-row"]
        C --> B3[".lc-br-delta-up / .lc-br-delta-down"]
        D --> B4[".lc-br-elem-row"]
    end

    subgraph "React Components (browser.tsx)"
        B2 --- C1["ContextBrowser"]
        B4 --- C2["BrowserElement"]
    end
```
**Sources:** [src/client/styles/browser.css:3-43]()

---

## Request Details and Briefing (`requestDetail.css`)

The `requestDetail.css` file defines the layout for the panel that appears when a user hovers over the `TrendChart`. A critical feature is the **Brief Lane**, which provides a fixed-height container to prevent layout shifting during chart navigation [src/client/styles/requestDetail.css:20-22]().

### Semantic Delta Styling
Delta signs mirror the harness semantics:
*   **Growth (`.lc-detail-metric-up`)**: Success-colored background (green) [src/client/styles/requestDetail.css:12]().
*   **Shrinkage (`.lc-detail-metric-down`)**: Error-colored background (red) [src/client/styles/requestDetail.css:13]().

**Sources:** [src/client/styles/requestDetail.css:11-22]()

---

## File Activity and Operation Logs (`fileCard.css`)

The `FileCard` component uses a sophisticated set of chips to filter by file "purpose" (read, write, search). Each purpose has a fixed tint:
*   **Read**: Brand primary (blue) [src/client/styles/fileCard.css:35]().
*   **Write**: Success primary (green) [src/client/styles/fileCard.css:36]().
*   **Search**: Warn primary (orange/yellow) [src/client/styles/fileCard.css:37]().

Expanded files reveal an operation log (`.lc-fa-ops`) that hangs on a tree-guide rail aligned under the row chevron [src/client/styles/fileCard.css:49-50]().

**Sources:** [src/client/styles/fileCard.css:32-50]()

---

## Detail Sections and Markdown Overrides (`detailSections.css`)

This stylesheet handles the internal content of an expanded browser element. It includes a specialized grid for tool parameters and overrides for the shared markdown renderer.

### Parameter Grid Layout
The parameter table uses a CSS Grid with `minmax` to prevent spillover under width pressure [src/client/styles/detailSections.css:29-30]():
`grid-template-columns: minmax(0, 140px) minmax(0, 90px) 56px minmax(0, 1fr);`

### Markdown Normalization
Because the default DSH markdown renderer is optimized for chat bubbles, `detailSections.css` applies specific overrides to ensure headings and code blocks fit within the `Section` card chrome [src/client/styles/detailSections.css:55-65]().

**Sources:** [src/client/styles/detailSections.css:30-65]()

---

## Agent Network Graph (`agentGraph.css`)

The `AgentGraph` styles manage a complex SVG visualization. It uses CSS animations to represent active data flow between agents.

### Graph Animation and State
*   **Flow Pulse**: The `.lc-agents-flow` class applies a traveling pulse using `stroke-dasharray` and a linear animation [src/client/styles/agentGraph.css:13-14]().
*   **Node Halo**: The `.lc-agent-halo` changes color based on agent state:
    *   **Running**: Breathing green glow [src/client/styles/agentGraph.css:21]().
    *   **Done**: Faint green rest state [src/client/styles/agentGraph.css:22]().

**Diagram: Agent Graph Entity Mapping**
```mermaid
graph LR
    subgraph "Visual State"
        S1["Active Communication"]
        S2["Running Agent"]
        S3["Agent Composition"]
    end

    subgraph "CSS Classes (agentGraph.css)"
        S1 --> C1[".lc-agents-flow"]
        S2 --> C2[".lc-agent-running"]
        S3 --> C3[".lc-agent-seg"]
    end

    subgraph "SVG Implementation"
        C1 --- I1["stroke-dashoffset animation"]
        C2 --- I2["lc-agent-glow keyframes"]
        C3 --- I3["stroke-dasharray calculation"]
    end
```
**Sources:** [src/client/styles/agentGraph.css:13-26]()

---

## Shared Semantic Colors (`events.css`)

The `events.css` file defines the "Kind Chip" system used to classify timeline events. This serves as a reference for color-coding throughout the plugin:

*   **Injection**: Success tint (added content) [src/client/styles/events.css:11]().
*   **Compaction**: Error tint (removal of content) [src/client/styles/events.css:12]().
*   **Pruning**: Violet tint [src/client/styles/events.css:13]().
*   **Model/Mode**: Brand/Secondary tints [src/client/styles/events.css:14-15]().

**Sources:** [src/client/styles/events.css:10-15]()

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cordis.patch.yml](cordis.patch.yml)
- [docs/social-preview/generate.ts](docs/social-preview/generate.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [tsconfig.json](tsconfig.json)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `dsh-context` plugin utilizes a sophisticated build pipeline designed to produce two distinct artifacts from a single TypeScript codebase: a **Host bundle** for the Node.js Cordis environment and a **Client bundle** for the browser environment. The system leverages `tsdown` for bundling, `lightningcss` for CSS processing, and a custom virtual channel system to handle UI styling and platform externals.

### Build Architecture Overview

The build process is orchestrated through `tsdown.config.ts`, which defines how source files in `src/` are transformed into the `lib/` distribution directory [package.json:15-28](). The project is managed as a standalone `pnpm` workspace to ensure dependency isolation and reproducible builds [pnpm-workspace.yaml:1-5]().

#### System Entity Mapping

The following diagram bridges the high-level build concepts to their specific implementation entities in the codebase.

**Build Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Build Command"]
        HC["Host Configuration"]
        CC["Client Configuration"]
        CP["CSS Pipeline"]
        DV["Define Variables"]
    end

    subgraph "Code Entity Space"
        B --> B_CMD["'pnpm run build'"]
        B_CMD --> TSD["tsdown"]
        TSD --> TCFG["tsdown.config.ts"]
        
        TCFG --> HC_CODE["productionPatterns / isProductionDependency"]
        TCFG --> CC_CODE["PLATFORM_MODULES / INLINE_SAFE"]
        TCFG --> CP_CODE["cssChannels / styleInjectionModule"]
        TCFG --> DV_CODE["__DSH_CTX_VERSION__"]
    end
    
    B_CMD -- "Defined in" --> PKG["package.json"]
    TCFG -- "Uses" --> LC["lightningcss"]
```
Sources: [package.json:34](), [tsdown.config.ts:6-51](), [tsdown.config.ts:88-143]().

### Bundle Configuration

The plugin is split into two halves with different bundling requirements:

*   **Host Half (ESM):** Built as a standard ECMAScript Module. It treats `dependencies` and `peerDependencies` (like `@deepseek-ai/cordis`) as externals to be resolved at runtime by the host environment [tsdown.config.ts:42-50]().
*   **Client Half (CJS/IIFE):** Built for the browser. It must inline most dependencies but strictly exclude `PLATFORM_MODULES` such as `react` and `@deepseek-ai/dsh-client-ui-primitives`, which are provided by the DSH shell [tsdown.config.ts:18-23]().

A custom **Purity Gate** ensures that only safe, type-only, or specifically allowed `@deepseek-ai/*` packages are inlined into the client bundle to prevent runtime collisions [tsdown.config.ts:25-31]().

For details, see [Bundle Configuration](#6.1).

### CSS Pipeline and Tooling

Styling is handled via a custom CSS injection pipeline within `tsdown`. It supports three virtual channels:
1.  **Standard CSS:** Injected into the document head with a `data-plugin` attribute for tracking [tsdown.config.ts:131-143]().
2.  **CSS Modules:** Processes `.module.css` files, generating hashed class names to prevent global namespace pollution [tsdown.config.ts:90-114]().
3.  **Inline CSS:** Allows importing CSS content as raw strings for specific UI components [tsdown.config.ts:115-129]().

All CSS is minified using `lightningcss` [tsdown.config.ts:5]().

Sources: [tsdown.config.ts:54-61](), [tsdown.config.ts:88-143]().

### CI/CD and Release Process

The project includes scripts for development and automated releases:
*   **Development:** `watch.sh` for live rebuilding and `register.sh` for local plugin registration [package.json:37-38]().
*   **Quality Assurance:** `oxlint` for linting and `vitest` for comprehensive testing [package.json:35-41]().
*   **Release:** A `publish.sh` script manages the versioning and NPM publishing flow [package.json:42]().

**Workflow Execution Path**
```mermaid
graph LR
    subgraph "Local Development"
        IH["install-hooks.sh"] --> PC["pre-commit hook"]
        PC --> TC["typecheck"]
    end

    subgraph "Release Pipeline"
        PS["publish.sh"] --> BLD["pnpm run build"]
        BLD --> PUB["npm publish"]
    end

    subgraph "Documentation"
        SP["social-preview/generate.ts"] --> PNG["social-preview.png"]
    end
```
Sources: [package.json:42-44](), [scripts/install-hooks.sh:11-14](), [docs/social-preview/generate.ts:1-5]().

For details, see [CI/CD and Release Process](#6.2).

### Workspace and Dependencies

The project uses `pnpm` with a strict `pnpm-lock.yaml` to manage a complex tree of DeepSeek-specific peer dependencies [pnpm-lock.yaml:1-32](). The `pnpm-workspace.yaml` ensures that the project remains isolated and specifically allows `esbuild` post-install scripts for the bundling engine [pnpm-workspace.yaml:6-8]().

Sources: [pnpm-lock.yaml:1-32](), [pnpm-workspace.yaml:1-22]().

---

# Page: Bundle Configuration

# Bundle Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cordis.patch.yml](cordis.patch.yml)
- [docs/social-preview/generate.ts](docs/social-preview/generate.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `dsh-context` build system is powered by `tsdown`, utilizing a sophisticated configuration to manage the dual-nature of the plugin: a Node.js-based **Host** half and a browser-based **Client** half. The configuration ensures that environment-specific constraints, such as platform externals and CSS injection, are handled automatically during the build process.

## Build Pipeline Overview

The build process is defined in `tsdown.config.ts` and triggered via `pnpm run build` [package.json:34-34](). It produces two primary artifacts defined in the `exports` field of `package.json`:
1.  **Host Bundle**: `lib/index.js` (ESM) [package.json:15-20]().
2.  **Client Bundle**: `lib/client.js` (CJS) [package.json:22-22]().

### Data Flow and Build Entities

The following diagram illustrates how the build configuration transforms source code into distributed bundles.

**Build Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC_HOST["src/index.ts (Host Entry)"]
        SRC_CLIENT["src/client.ts (Client Entry)"]
        CSS_MODS["*.module.css"]
        CSS_GLOB["*.css"]
    end

    subgraph "tsdown.config.ts Entities"
        CONFIG["defineConfig"]
        CSS_CHAN["cssChannels()"]
        PROD_DEPS["isProductionDependency()"]
        PLAT_MODS["PLATFORM_MODULES"]
    end

    subgraph "Output Artifacts"
        LIB_HOST["lib/index.js (ESM + d.ts)"]
        LIB_CLIENT["lib/client.js (CJS Factory)"]
    end

    SRC_HOST --> CONFIG
    SRC_CLIENT --> CONFIG
    CSS_MODS --> CSS_CHAN
    CSS_GLOB --> CSS_CHAN
    
    CONFIG -- "Externalize Production Deps" --> PROD_DEPS
    CONFIG -- "Externalize Platform Modules" --> PLAT_MODS
    
    PROD_DEPS --> LIB_HOST
    PLAT_MODS --> LIB_CLIENT
    CSS_CHAN --> LIB_CLIENT
```
**Sources:** [tsdown.config.ts:6-23](), [tsdown.config.ts:42-50](), [package.json:15-24]()

---

## Host Bundle Configuration

The Host bundle acts as a standard Cordis plugin. It is built as an **ESM** module and includes generated type definitions (`dts: true`) [tsdown.config.ts:168-170]().

### Dependency Management
To keep the bundle size manageable while ensuring runtime stability, the host configuration distinguishes between production dependencies and internal code:
*   **Production Dependencies**: Modules listed in `dependencies`, `peerDependencies`, or `optionalDependencies` in `package.json` are treated as external and not inlined [tsdown.config.ts:42-50]().
*   **Versioning**: The `__DSH_CTX_VERSION__` global is injected using the version string from `package.json` [tsdown.config.ts:171-173]().

**Sources:** [tsdown.config.ts:42-50](), [tsdown.config.ts:165-175](), [package.json:70-80]()

---

## Client Bundle Configuration

The Client bundle is more complex due to the requirements of the DeepSeek Harness (DSH) browser environment. It is bundled as a **CommonJS (CJS)** module to support the platform's injection mechanism [tsdown.config.ts:182-184]().

### Platform Externals
The browser environment pre-seeds specific modules into a frozen module table. The client bundle must not inline these; instead, it leaves them to the platform's `require` implementation [tsdown.config.ts:12-17]().

The `PLATFORM_MODULES` list includes:
*   Core UI: `react`, `react-dom`, `react/jsx-runtime` [tsdown.config.ts:19-19]().
*   DSH Services: `@deepseek-ai/cordis`, `@deepseek-ai/dsh-client-store` [tsdown.config.ts:19-20]().
*   UI Integration: `@deepseek-ai/dsh-client-ui-slots`, `@deepseek-ai/dsh-client-ui-primitives` [tsdown.config.ts:21-22]().

### The Purity Gate
To prevent accidental bloat or illegal cross-plugin imports, the configuration enforces a "purity gate" [tsdown.config.ts:25-28]():
*   **INLINE_SAFE**: Logic-less type/wire layers (e.g., `dsh-session`) are allowed to inline [tsdown.config.ts:29-29]().
*   **VENDORED_LIBRARY**: Shared utility libraries like `schemastery` are inlined [tsdown.config.ts:30-30]().
*   **Errors**: Any other `@deepseek-ai/*` imports that are not in `PLATFORM_MODULES` will trigger a build error, forcing developers to use Cordis services for cross-plugin collaboration [tsdown.config.ts:27-28]().

**Sources:** [tsdown.config.ts:18-32](), [tsdown.config.ts:185-195]()

---

## CSS Pipeline and Virtual Channels

The client bundle utilizes `lightningcss` to process and inject styles [tsdown.config.ts:5-6](). Because the plugin must be self-contained, CSS is transformed into JavaScript modules that inject `<style>` tags into the document head at runtime.

### Virtual Channel Implementation
The configuration defines three virtual prefixes to intercept CSS imports and prevent conflict with `tsdown`'s internal CSS handling [tsdown.config.ts:54-61]():

| Channel Prefix | Purpose | Implementation |
| :--- | :--- | :--- |
| `\0dsh-css:` | **CSS Modules** | Processes `.module.css`, minifies, and returns a class name mapping [tsdown.config.ts:91-114](). |
| `\0dsh-global-css:` | **Global Styles** | Processes standard `.css`, minifies, and injects as global rules [tsdown.config.ts:131-143](). |
| `\0dsh-inline-css:` | **Raw CSS Text** | Used for specific cases where raw minified CSS strings are needed via `?inline` query [tsdown.config.ts:115-129](). |

### Style Injection Logic
The `styleInjectionModule` function generates the JS code responsible for runtime injection. It uses a `tagId` based on the plugin ID and filename to prevent duplicate injections [tsdown.config.ts:63-82]().

**CSS Processing Entity Map**
```mermaid
graph LR
    subgraph "Input Styles"
        MOD["browser.module.css"]
        GLOB["layout.css"]
    end

    subgraph "Internal Functions"
        TRANSFORM["lightningcss: transform()"]
        INJECT_GEN["styleInjectionModule()"]
    end

    subgraph "Browser Runtime"
        HEAD["document.head"]
        TAG["style[data-plugin-css]"]
    end

    MOD -- "CSS_VIRTUAL_PREFIX" --> TRANSFORM
    GLOB -- "GLOBAL_CSS_VIRTUAL_PREFIX" --> TRANSFORM
    
    TRANSFORM --> INJECT_GEN
    INJECT_GEN -- "Generated JS" --> HEAD
    HEAD --> TAG
```
**Sources:** [tsdown.config.ts:57-60](), [tsdown.config.ts:63-82](), [tsdown.config.ts:102-107]()

---

## Define Injections and Banners

The build configuration injects metadata into the code to facilitate debugging and runtime identification.

*   **Version Injection**: Both bundles receive `__DSH_CTX_VERSION__` via the `define` property [tsdown.config.ts:171-173](), [tsdown.config.ts:197-199]().
*   **Purity Enforcement**: The `onwarn` handler in the client configuration explicitly checks for unauthorized imports, ensuring the bundle remains "pure" according to DSH architecture standards [tsdown.config.ts:203-215]().

**Sources:** [tsdown.config.ts:171-173](), [tsdown.config.ts:203-215]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [scripts/publish.sh](scripts/publish.sh)
- [scripts/watch.sh](scripts/watch.sh)
- [vitest.config.ts](vitest.config.ts)

</details>



This page details the automation infrastructure, release workflows, and development scripts used to maintain, test, and publish the `dsh-context` plugin. The pipeline is designed to ensure 100% test coverage and cross-version compatibility with the DeepSeek Harness (DSH) ecosystem.

## CI/CD Pipeline Overview

The project utilizes GitHub Actions for continuous integration and automated publishing. The process is split into two primary workflows: `pr-checks.yml` for quality assurance on contributions, and `release.yml` for production delivery to the npm registry.

### PR Checks Workflow
The `pr-checks.yml` workflow triggers on every pull request to ensure that new code does not break existing functionality or violate type safety.

1.  **Dependency Installation**: Uses `pnpm/action-setup@v6` to read the pinned version from `package.json` and installs dependencies with `--frozen-lockfile` [.github/workflows/pr-checks.yml:21-29]().
2.  **Source Testing**: Runs `pnpm test` against the `src/` directory. This includes type-checking and unit tests in the `host` and `client` Vitest projects [.github/workflows/pr-checks.yml:31-33]().
3.  **Build Verification**: Executes `pnpm run build` followed by a second `pnpm run test` to perform a "smoke test" on the built artifacts in `lib/` [.github/workflows/pr-checks.yml:36-37]().

### Release Workflow
The `release.yml` workflow is triggered by the push of a version tag (e.g., `v1.2.3`) [.github/workflows/release.yml:6-9](). It utilizes **npm Trusted Publishing (OIDC)**, eliminating the need for long-lived secrets [.github/workflows/release.yml:3-5]().

**Workflow Logic Flow:**

Title: Release Workflow Data Flow
```mermaid
graph TD
    Tag["git push tag v*"] --> PluginCheck["dsh-plugin-checker"]
    PluginCheck --> Build["pnpm run build"]
    Build --> BaselineFetch["Fetch DSH Baseline Tags"]
    BaselineFetch --> CompatTest["pnpm test (compat project)"]
    CompatTest --> VerMatch{"Version Match?"}
    VerMatch -- "Yes" --> OIDC["Request OIDC Token"]
    VerMatch -- "No" --> Fail["Exit 1"]
    OIDC --> NpmPublish["npm publish"]
```

**Sources:** [.github/workflows/release.yml:1-74]().

## Automated Testing Strategy

The testing suite is configured in `vitest.config.ts` and is divided into three distinct projects to handle different runtime requirements and environments.

| Project | Environment | Scope | Sources |
| :--- | :--- | :--- | :--- |
| **host** | `node` | Logic in `src/host/` and `src/shared/`. Focuses on projection folding and token pricing. | [vitest.config.ts:14-20]() |
| **client** | `jsdom` | UI components in `src/client/`. Inlines `@deepseek-ai/dsh-client-ui-primitives` for CSS-module support. | [vitest.config.ts:21-38]() |
| **compat** | `node` | Exercises the **BUILT** plugin in `lib/` against real DSH source code at specific baseline tags. | [vitest.config.ts:39-55]() |

### Compatibility Matrix
The `compat` project is critical for ensuring the plugin works across different versions of the DeepSeek Harness. The release workflow fetches specific tags from the `deepseek-ai/deepseek-harness` repository (e.g., `dsh-v0.1.1-rc.2`) into a temporary directory `.tmp/dsh-repo` before running tests [.github/workflows/release.yml:48-59]().

### Coverage Requirements
The project enforces a strict **100% coverage threshold** for statements, branches, functions, and lines [.vitest.config.ts:57-66]().
*   **Provider**: `v8` [.vitest.config.ts:58]().
*   **Exclusions**: Type-only files like `src/shared/types.ts` and `src/host/compat.ts` are excluded as they have no runtime surface [.vitest.config.ts:60-65]().

**Sources:** [vitest.config.ts:1-71]().

## Release and Development Scripts

### `publish.sh`
A utility script for manual or semi-automated publishing. It manages version bumping and registry authentication.

*   **Version Management**: If the current version in `package.json` matches the version already on the registry, it automatically performs an `npm version` bump (defaulting to `patch`) [scripts/publish.sh:33-41]().
*   **Authentication**: Reads `NPM_TOKEN` from the environment and passes it via the `--//registry.npmjs.org/:_authToken` flag [scripts/publish.sh:43-47]().
*   **2FA Support**: Supports `NPM_OTP` for accounts requiring one-time passwords [scripts/publish.sh:46]().

### `watch.sh`
Facilitates local development by running `tsdown --watch`. It manages process IDs to ensure only one watch instance runs at a time.

*   **PID Tracking**: Stores the process ID in `.tmp/watch.pid` [scripts/watch.sh:8-9]().
*   **Cleanup**: Automatically kills the previous process if it exists before starting a new one, and cleans up the PID file on exit [scripts/watch.sh:11-34]().

**Sources:** [scripts/publish.sh:1-55](), [scripts/watch.sh:1-36]().

## Build Artifacts and Environment

The build process generates several directories that are excluded from version control via `.gitignore`.

| Path | Description |
| :--- | :--- |
| `lib/` | The primary production build output (referenced by `compat` tests). |
| `dist/`, `build/`, `out/` | General build and compilation outputs. |
| `.tmp/` | Temporary storage for DSH baseline clones and watch PIDs. |
| `.npm-cache/` | Local npm cache for sandboxed environments. |
| `coverage/` | HTML and text reports generated by Vitest. |

**Sources:** [.gitignore:1-38]().

## Versioning Logic

The release workflow includes a safety check to ensure the Git tag matches the version defined in `package.json`. If a mismatch is detected, the workflow fails to prevent accidental releases of incorrect versions [.github/workflows/release.yml:61-68]().

Title: Version Verification Logic
```mermaid
graph LR
    subgraph "Verification Step"
        A["Get tag from github.ref_name"] -- "e.g. v1.0.1" --> C{"Compare"}
        B["Read version from package.json"] -- "e.g. 1.0.1" --> C
        C -- "Match" --> D["Proceed to npm publish"]
        C -- "Mismatch" --> E["Exit 1: Error Message"]
    end
```

**Sources:** [.github/workflows/release.yml:61-74]().

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [tests/baselines.ts](tests/baselines.ts)
- [tests/client/components/errorBoundary.spec.ts](tests/client/components/errorBoundary.spec.ts)
- [tests/client/helpers/kit.ts](tests/client/helpers/kit.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The `dsh-context` plugin maintains a rigorous testing strategy to ensure stability across multiple DeepSeek Harness (DSH) versions. The suite is powered by **Vitest** and is structured into three distinct projects, each targeting a specific runtime environment and architectural layer. A strict **100% code coverage** requirement (statements, branches, functions, and lines) is enforced across all source files to guarantee that every logic path, including complex event folding and UI error states, is verified.

### Test Suite Architecture

The testing infrastructure is split into three lanes to balance execution speed with environment fidelity. All specs import directly from `src/` to ensure coverage metrics reflect the exact code shipped to production.

```mermaid
graph TD
    subgraph "Vitest Runner"
        [Host Lane] -- "Runtime: Node" --> [Logic & State]
        [Client Lane] -- "Runtime: JSDOM" --> [React Components]
        [Compat Lane] -- "Runtime: Node + Git" --> [Cross-Version Matrix]
    end

    [Logic & State] --> "src/host/*"
    [Logic & State] --> "src/shared/*"
    [React Components] --> "src/client/*"
    [Cross-Version Matrix] --> "lib/client.js (Built Artifact)"
    [Cross-Version Matrix] --> "lib/index.js (Built Artifact)"

    style [Host Lane] stroke-dasharray: 5 5
    style [Client Lane] stroke-dasharray: 5 5
    style [Compat Lane] stroke-dasharray: 5 5
```
**Sources:** [vitest.config.ts:1-71](), [package.json:1-80]()

---

### 1. Host and Shared Tests
The **Host** lane runs in a standard Node.js environment. It focuses on the "brain" of the plugin: the projection units that transform raw DSH events into structured context timelines.

*   **Event Folding:** Exhaustive tests for `fold-view`, `fold-events`, and `fold-surface` to ensure that message sequences and tool calls are correctly aggregated.
*   **Retention Logic:** Validates that `fold-retention` correctly trims history based on `maxRequestSteps` and `maxKeptTurns` configurations.
*   **Pricing & Attribution:** Verifies token cost estimations against the DeepSeek V4 pricing model and ensures plugin attribution is correctly calculated.
*   **Shared Utilities:** Unit tests for shared types and formatting logic used by both Host and Client.

For details, see [Host and Shared Tests](#7.1).

**Sources:** [vitest.config.ts:14-20](), [tests/baselines.ts:6-6]()

---

### 2. Client Tests
The **Client** lane utilizes `jsdom` to simulate a browser environment. It leverages a custom test kit (`tests/client/helpers/kit.ts`) that provides real React 18 rendering and a faithful implementation of the `ViewKit` dependency injection pattern.

*   **Component Specs:** Verifies the rendering and interaction logic of UI components like `TrendChart`, `AgentGraph`, and `FileCard`.
*   **Resilience:** Uses specialized helpers like `silenceWindowErrors` to test `ErrorBoundary` behavior when components throw during render.
*   **Interaction:** Simulates complex user behaviors such as hovering over chart segments, clicking history steps, and triggering slash commands.

For details, see [Client Tests](#7.2).

**Sources:** [vitest.config.ts:21-38](), [tests/client/helpers/kit.ts:1-127](), [tests/client/components/errorBoundary.spec.ts:1-66]()

---

### 3. Compatibility Matrix Tests
The **Compat** lane is the most critical for ecosystem stability. Unlike the other lanes, it exercises the **built artifacts** in `lib/` against real DSH source code.

*   **Baseline Testing:** The suite fetches specific git tags of the `deepseek-harness` repository (defined in `SUPPORTED_BASELINES`) and attempts to load the plugin into the actual DSH registry.
*   **Seam Verification:** It detects breaking changes in internal DSH "seams," such as changes to the `useChat` hook seat or the image resolution service names.
*   **Bundle Smoke Test:** A final check to ensure the minified bundles correctly resolve platform modules (e.g., `react`, `@deepseek-ai/cordis`) in a production-like environment.

For details, see [Compatibility Matrix Tests](#7.3).

**Sources:** [vitest.config.ts:39-55](), [tests/baselines.ts:1-120](), [.github/workflows/release.yml:42-60]()

---

### Coverage and Quality Gates
The project maintains a "no-white-screen" guarantee through strict coverage thresholds. If any file falls below 100% in any metric, the CI pipeline fails.

| Metric | Requirement | Target Files |
| :--- | :--- | :--- |
| **Statements** | 100% | `src/**/*.{ts,tsx}` |
| **Branches** | 100% | `src/**/*.{ts,tsx}` |
| **Functions** | 100% | `src/**/*.{ts,tsx}` |
| **Lines** | 100% | `src/**/*.{ts,tsx}` |

*Note: Pure type declarations (`types.ts`) and the host-side `compat.ts` shim are excluded from instrumentation as they contain no runtime logic.*

**Sources:** [vitest.config.ts:57-70]()

---

# Page: Host and Shared Tests

# Host and Shared Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/compat.ts](src/host/compat.ts)
- [src/host/headers.ts](src/host/headers.ts)
- [src/host/pricing.ts](src/host/pricing.ts)
- [src/host/toolSources.ts](src/host/toolSources.ts)
- [src/shared/estimate.ts](src/shared/estimate.ts)
- [tests/host/fold-events.spec.ts](tests/host/fold-events.spec.ts)
- [tests/host/fold-retention.spec.ts](tests/host/fold-retention.spec.ts)
- [tests/host/fold-timing.spec.ts](tests/host/fold-timing.spec.ts)
- [tests/host/fold-view.spec.ts](tests/host/fold-view.spec.ts)
- [tests/host/headers.spec.ts](tests/host/headers.spec.ts)
- [tests/host/helpers/projection.ts](tests/host/helpers/projection.ts)
- [tests/host/index.spec.ts](tests/host/index.spec.ts)
- [tests/host/pricing.spec.ts](tests/host/pricing.spec.ts)
- [tests/host/timeline.spec.ts](tests/host/timeline.spec.ts)

</details>



This page documents the server-side testing infrastructure for the `dsh-context` plugin. The host test suite focuses on the integrity of session projections, event folding logic, token pricing heuristics, and retention management.

## Overview of Host Testing Strategy

The host tests utilize **Vitest** to validate the Node.js Cordis plugin half. The suite is designed around "Pure Fold Drivers" that execute the real projection definitions against simulated event streams, ensuring that the state remains losslessly JSON-serializable and that the wire views delivered to the client are accurate.

### Key Testing Areas
*   **Fold View & Events**: Validating the transition from `SessionEvent` streams to `TimelineState` and the final `ContextTimeline` wire shape [tests/host/fold-view.spec.ts:1-4](), [tests/host/fold-events.spec.ts:1-5]().
*   **Header Metadata**: Ensuring request headers are correctly summarized into epochs while stripping heavy content like system prompt text [tests/host/headers.spec.ts:1-4]().
*   **Pricing Heuristics**: Verifying token estimation for text, tool schemas, and complex image blocks [tests/host/pricing.spec.ts:1-3]().
*   **Retention & Compaction**: Testing the limits of the sliding window (`maxNodes`, `maxKeptTurns`) and the Shadow Price Protocol for memory safety.

---

## Data Flow: From Event to Projection

The following diagram illustrates how the test suite drives events through the host-side entities to produce the state and wire views.

**Diagram: Host Projection Test Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message Event"]
        AsstMsg["Assistant Reply Event"]
        HeaderEv["Header Epoch Event"]
    end

    subgraph "Code Entity Space (src/host/)"
        TimelineDef["createContextTimelineDefinition (timeline.ts)"]
        HeadersDef["createContextHeadersDefinition (headers.ts)"]
        FoldFn["applyTimeline (fold.ts)"]
        ViewFn["buildTimelineView (fold.ts)"]
    end

    UserMsg --> TimelineDef
    AsstMsg --> TimelineDef
    HeaderEv --> HeadersDef

    TimelineDef -->|"calls"| FoldFn
    FoldFn -->|"produces"| TimelineState["TimelineState (JSON)"]
    TimelineState -->|"transformed by"| ViewFn
    ViewFn -->|"emits"| ContextTimeline["ContextTimeline (Wire)"]

    HeadersDef -->|"produces"| HeadersState["HeadersState"]
    HeadersState -->|"wire.view()"| ContextHeaders["ContextHeaders (Wire)"]
```
**Sources**: [src/host/timeline.ts:153-155](), [src/host/headers.ts:153-155](), [src/host/compat.ts:38-57]()

---

## Test Helper Utilities

To maintain clean and readable specs, the host suite relies on two primary helper modules: `events.ts` and `projection.ts`.

### Event Factory (`helpers/events.ts`)
Provides standardized wrappers for creating `SessionEvent` envelopes, such as `userMessage`, `assistantMessage`, `header`, and `toolCall` [tests/host/timeline.spec.ts:12-23]().

### Projection Driver (`helpers/projection.ts`)
*   **`driveTimeline`**: Folds a whole log through the timeline unit and serves the wire view [tests/host/helpers/projection.ts:108-117]().
*   **`assertPlainJson`**: Enforces the **lossless-JSON** precondition. Every state produced by a fold must be serializable to prevent projection cache failures in the harness [tests/host/helpers/projection.ts:93-97]().
*   **`snapshotJson`**: A utility that probes for cycles, functions, or non-finite numbers that would break serialization [tests/host/helpers/projection.ts:53-86]().

---

## Specific Test Modules

### 1. Headers Projection (`headers.spec.ts`)
Tests the `contextHeaders` unit, which manages epoch metadata.
*   **Content Stripping**: Verifies that `system` text and `tool` descriptions stay in the durable log and do not ride the wire projection [tests/host/headers.spec.ts:49-55]().
*   **Retention**: Ensures the epoch list is capped at `HEADERS_MAX` (50) to prevent unbounded state growth [tests/host/headers.spec.ts:118-125]().
*   **Attribution**: Tests the `resolve` function which maps tool names to plugin packages (e.g., `bash` -> `@deepseek-ai/dsh-tool-bash`) [tests/host/index.spec.ts:107-127]().

### 2. Token Pricing (`pricing.spec.ts`)
Validates the `estimateMessage` and `estimateToolSchema` functions.
*   **Heuristic Consistency**: Follows the harness standard of `~4 chars ≈ 1 token` plus overhead [src/host/pricing.ts:17-19]().
*   **Vision Pricing**: Specifically tests image blocks, which bill 117-384 tokens based on pixel dimensions rather than JSON length [src/host/pricing.ts:6-12]().
*   **Recursion**: Ensures `imageCountOf` correctly finds images nested inside `tool-result` blocks [src/host/pricing.ts:105-115]().

**Sources**: [src/host/pricing.ts:21-115](), [tests/host/pricing.spec.ts:66-73]()

### 3. Fold Logic (`fold-view.spec.ts` & `fold-events.spec.ts`)
These tests verify the core state machine of the timeline projection.
*   **Model Tracking**: Ensures that model changes (e.g., switching from `deepseek-v4-flash` to `deepseek-v4-pro`) generate a `model` event in the timeline [tests/host/fold-events.spec.ts:90-100]().
*   **Cost Accumulation**: Tests the `SessionCostUsage` buckets, ensuring costs are correctly attributed to `peak` or `off` periods based on Beijing time [tests/host/fold-view.spec.ts:97-108]().
*   **Serving Window**: Validates that `maxNodes` bounds the served surface while keeping "injected" nodes (like pinned context) visible regardless of their age [tests/host/fold-view.spec.ts:143-150]().

---

## Integration and Compatibility

### Host Module Integration (`index.spec.ts`)
Tests the plugin against a **real Cordis registry**. It confirms that the plugin correctly injects `sessionProjections` and that the `onChanged` feed fires with schema-validated views when envelopes are appended to a session [tests/host/index.spec.ts:61-105]().

### Compatibility Matrix
The `ProjectionDefinition` interface in `src/host/compat.ts` serves as a contract mirror for supported harness baselines (v0.1.1-rc.2 and v0.1.2-alpha.2). The tests ensure that `init()` and `apply()` signatures remain compatible across these versions [src/host/compat.ts:38-57]().

**Diagram: Projection Unit Contract**
```mermaid
classDiagram
    class ProjectionDefinition {
        +string key
        +ZodType stateSchema
        +init() S
        +apply(state, event) S
        +stateVersion number
    }
    class WireBlock {
        +ZodType viewSchema
        +view(state) V
    }
    ProjectionDefinition *-- WireBlock : wire
```
**Sources**: [src/host/compat.ts:38-57](), [tests/host/timeline.spec.ts:49-59]()

---

# Page: Client Tests

# Client Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/components/contextModal.tsx](src/client/components/contextModal.tsx)
- [src/client/components/fileCard.tsx](src/client/components/fileCard.tsx)
- [src/client/components/requestDetail.tsx](src/client/components/requestDetail.tsx)
- [src/client/components/stackedBar.tsx](src/client/components/stackedBar.tsx)
- [src/client/components/statsContext.tsx](src/client/components/statsContext.tsx)
- [src/client/components/trendChart.tsx](src/client/components/trendChart.tsx)
- [src/client/fileActivity.ts](src/client/fileActivity.ts)
- [src/client/historyPage.ts](src/client/historyPage.ts)
- [src/client/styles/trendChart.css](src/client/styles/trendChart.css)
- [tests/client/components/browser.spec.ts](tests/client/components/browser.spec.ts)
- [tests/client/components/contextView.spec.ts](tests/client/components/contextView.spec.ts)
- [tests/client/components/errorBoundary.spec.ts](tests/client/components/errorBoundary.spec.ts)
- [tests/client/components/fileCard.spec.ts](tests/client/components/fileCard.spec.ts)
- [tests/client/components/requestDetail.spec.ts](tests/client/components/requestDetail.spec.ts)
- [tests/client/components/trendChart.spec.ts](tests/client/components/trendChart.spec.ts)
- [tests/client/fileActivity.spec.ts](tests/client/fileActivity.spec.ts)
- [tests/client/helpers/harness.ts](tests/client/helpers/harness.ts)
- [tests/client/helpers/kit.ts](tests/client/helpers/kit.ts)
- [tests/client/historyPage.spec.ts](tests/client/historyPage.spec.ts)
- [tests/client/services.spec.ts](tests/client/services.spec.ts)

</details>



The client-side test suite utilizes **Vitest** and **jsdom** to validate the browser-based UI components and derivation logic. These tests ensure that the complex state folding (e.g., Timeline to File Activity) and interactive UI elements (e.g., Trend Chart, Context Browser) behave correctly under various projection states.

## Overview of Test Infrastructure

The client tests are located in `tests/client/` and are categorized into two main groups:
1.  **Component Specs**: Functional testing of React components using a simulated DOM.
2.  **Utility Specs**: Pure logic testing for data transformation and derivation engines.

### Testing Helpers
To facilitate mounting and interacting with components in a jsdom environment, a `makeKit` helper is used to provide a standard `ViewKit` (i18n, formatting) to all factories.

| Helper Function | Purpose |
| :--- | :--- |
| `mount` | Renders a React element into the jsdom document and returns a `Mounted` handle. |
| `click` / `hover` | Dispatches trusted DOM events to simulate user interaction. |
| `text` | Extracts trimmed `textContent` from an element for assertions. |
| `query` / `queryAll` | Scoped selectors for finding elements within the mounted container. |

**Sources**: `tests/client/helpers/kit.ts:1-50`(), `tests/client/helpers/harness.ts:1-30`().

---

## Component Specifications

### Context Browser (`browser.spec.ts`)
Tests the `ContextBrowser` component, focusing on the step picker, category accordions, and lazy content fetching.

*   **Live Surface**: Validates that the "Live (Next Request)" view correctly aggregates current session nodes [tests/client/components/browser.spec.ts:85-122]().
*   **Step Picking**: Simulates changing the `<select class="lc-br-pick">` element and verifies that the `meta` information updates to reflect the historical step [tests/client/components/browser.spec.ts:61-67]().
*   **Lazy Loading**: Mocks the `fetchHeader` and `fetchContent` promises to ensure the browser handles asynchronous data arrival for system prompts and tool results [tests/client/components/browser.spec.ts:78-83]().
*   **Search and Filtering**: Exercises the `typeToolSearch` helper to filter tool schemas within the system/tools sections [tests/client/components/browser.spec.ts:52-59]().

### Trend Chart (`trendChart.spec.ts`)
The `TrendChart` tests are unique because they mock layout properties that jsdom does not natively support (e.g., `scrollWidth`, `clientWidth`).

*   **Layout Mocking**: The `beforeAll` block overrides `HTMLElement.prototype` properties to simulate a chart container that grows based on the number of bars [tests/client/components/trendChart.spec.ts:37-62]().
*   **Aggregation Logic**: Directly tests `aggregateByTurn` to ensure multiple steps in one turn collapse into a single bar with the correct `stepCount` [tests/client/components/trendChart.spec.ts:19-19]().
*   **Delta Mode**: Verifies the geometry of diverging bars where growth (+n) and shrinkage (-n) are plotted relative to a zero-line [tests/client/components/trendChart.spec.ts:160-162]().
*   **Scroll Anchoring**: Asserts that the chart maintains its scroll position or anchors to the latest bar when new data arrives [tests/client/components/trendChart.spec.ts:130-138]().

### File Activity Card (`fileCard.spec.ts`)
Tests the `FileCard` component and its ability to filter and sort the file activity log.

*   **Filter Chips**: Simulates clicking "Read", "Write", or "Images" chips and verifies that the row count matches the expected subset [tests/client/components/fileCard.spec.ts:100-145]().
*   **Path Relativization**: Confirms that paths inside the `workspace` are displayed with `./` prefixes while external paths remain absolute [src/client/components/fileCard.tsx:70-72]().
*   **Locate Bridge**: Verifies that clicking an operation row triggers the `onLocate` callback with the correct `seq` and `SurfaceNode` [tests/client/components/fileCard.spec.ts:1-10]().

**Sources**: `src/client/components/browser.tsx:1-100`(), `src/client/components/trendChart.tsx:31-67`(), `src/client/components/fileCard.tsx:61-86`().

---

## Utility Specifications

### File Activity Derivation (`fileActivity.spec.ts`)
This spec tests the pure function `activityOf` which transforms a list of `SurfaceNode` and `ConversationNodeLike` objects into a `FileActivity` report.

*   **Tool Classification**: Validates `kindOfTool` and `kindOfCall` mapping (e.g., `read_image` -> `read`, `str_replace_editor` command parsing) [src/client/fileActivity.ts:84-109]().
*   **Delta Estimation**: Tests the `deltaOf` logic which parses tool arguments to estimate lines added/removed [src/client/fileActivity.ts:154-163]().
*   **Code-Mode (PTC) Support**: Ensures that nested calls within a `run_code` execution are correctly flattened and attributed to the specific file touched [src/client/fileActivity.ts:6-13]().

### Assemble and Briefing
Tests the logic that generates "Briefs" for each step, used in the `RequestDetail` panel.
*   **Brief Generation**: Validates `stepBriefOf` (via `brief.ts`) which identifies if a step is a "Turn Opener", "Tool Input", or "Assistant Reply".
*   **Node Line Extraction**: Tests `nodeLine` and `chipParts` in `requestDetail.tsx` to ensure text previews and tool breadcrumbs are correctly formatted [src/client/components/requestDetail.tsx:77-131]().

---

## Data Flow Diagrams

### Component Hierarchy and Data Injection
This diagram shows how the `ViewKit` and `ClientCtx` are injected into components via factory functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UI Component Requirements"]
        B["Translation & Formatting"]
        C["State Management"]
    end

    subgraph "Code Entity Space"
        D["makeContextView"]
        E["ViewKit (t, fmt, catLabel)"]
        F["ClientCtx (services, projections)"]
        G["makeContextBrowser"]
        H["makeTrendChart"]
        I["makeFileCard"]
    end

    A --> D
    B --> E
    C --> F
    E --> D
    F --> D
    D --> G
    D --> H
    D --> I
    G --> |"uses"| E
    H --> |"uses"| E
    I --> |"uses"| E
```
**Sources**: `src/client/components/contextView.tsx:83-85`(), `src/client/viewkit.ts:1-20`().

### File Activity Derivation Flow
This diagram maps the process of converting raw timeline nodes into the File Activity UI.

```mermaid
graph LR
    subgraph "Timeline Space"
        N1["SurfaceNode (cat: 'tool')"]
        N2["SurfaceNode (cat: 'tool')"]
    end

    subgraph "Derivation Space (fileActivity.ts)"
        F1["kindOfCall(tool, args)"]
        F2["pathOfArgs(tool, args)"]
        F3["deltaOf(tool, args)"]
        F4["activityOf(nodes, convJoin)"]
    end

    subgraph "UI Space (fileCard.tsx)"
        U1["FileEntry Row"]
        U2["DeltaPair (+n, -m)"]
        U3["Filter Chips"]
    end

    N1 --> F4
    N2 --> F4
    F4 --> F1
    F4 --> F2
    F4 --> F3
    F1 --> U1
    F2 --> U1
    F3 --> U2
    U3 --> |"filters"| U1
```
**Sources**: `src/client/fileActivity.ts:93-163`(), `src/client/components/fileCard.tsx:38-60`().

---

## Key Test Cases Table

| Test File | Key Function/Component | Logic Verified |
| :--- | :--- | :--- |
| `browser.spec.ts` | `makeContextBrowser` | Live vs. Historical surface toggle; lazy fetching. |
| `trendChart.spec.ts` | `jumpTargetOf` | Resolving a clicked message ID to a chart bar. |
| `fileActivity.spec.ts` | `linesOf` | Correct newline counting for delta estimates. |
| `contextView.spec.ts` | `makeContextView` | Scroll persistence and error boundary recovery. |
| `services.spec.ts` | `timelineOf` | Sanitization of corrupt host projections. |

**Sources**: `tests/client/components/trendChart.spec.ts:19-19`(), `src/client/fileActivity.ts:132-137`(), `tests/client/components/contextView.spec.ts:144-159`().

---

# Page: Compatibility Matrix Tests

# Compatibility Matrix Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/dockMeasure.ts](src/client/dockMeasure.ts)
- [tests/baselines.ts](tests/baselines.ts)
- [tests/client/compat/baselineFaces.ts](tests/client/compat/baselineFaces.ts)
- [tests/client/compat/clientFaces.spec.ts](tests/client/compat/clientFaces.spec.ts)
- [tests/client/components/contextModal.spec.ts](tests/client/components/contextModal.spec.ts)
- [tests/client/dockMeasure.spec.ts](tests/client/dockMeasure.spec.ts)
- [tests/compat/bundle.spec.ts](tests/compat/bundle.spec.ts)
- [tests/compat/matrix.spec.ts](tests/compat/matrix.spec.ts)
- [tests/compat/staging.ts](tests/compat/staging.ts)
- [tests/host/compat/registry.spec.ts](tests/host/compat/registry.spec.ts)
- [tests/host/compat/registryDriver.ts](tests/host/compat/registryDriver.ts)

</details>



The `compat` vitest project provides a rigorous regression net ensuring that the `dsh-context` plugin remains functional across multiple versions of the DeepSeek Harness (DSH). It validates the plugin against both mirrored seam semantics and the actual DSH source code from specific git tags [tests/compat/matrix.spec.ts:1-10]().

## Overview of Baselines

The compatibility matrix is governed by the `SUPPORTED_BASELINES` constant. Each baseline defines a specific set of "seams" where the DSH internal API has historically drifted [tests/baselines.ts:1-16]().

| Baseline | Tag | Cordis | Key Changes |
| :--- | :--- | :--- | :--- |
| `v0.1.1-rc.2` | `dsh-v0.1.1-rc.2` | `4.0.1` | Legacy image/history services; `useSession` for chat nodes [tests/baselines.ts:81-99](). |
| `v0.1.2-alpha.2` | `dsh-v0.1.2-alpha.2` | `4.0.2` | `useChat` seat; modern image/history faces; `init(header)` arity [tests/baselines.ts:101-120](). |

### Seam Definitions

- **HostSeam**: Defines how the registry handles session initialization and eager cell seeding [tests/baselines.ts:24-38]().
- **ClientSeam**: Defines where conversation nodes are stored, how images are resolved, and the structure of history RPC responses [tests/baselines.ts:41-68]().

**Sources:** [tests/baselines.ts:18-120]()

## Host-Side: Registry Contract Driver

The host-side compatibility tests use a `RegistryDriver` to simulate the behavior of the `SessionProjectionRegistry` across different DSH generations [tests/host/compat/registryDriver.ts:1-13]().

### Registry Driver Data Flow
This diagram illustrates how the `RegistryDriver` bridges the plugin's projection definitions to the specific semantics of a baseline.

Title: Registry Driver Interaction
```mermaid
graph TD
    subgraph "Plugin Code"
        TimelineDef["createContextTimelineDefinition()"]
        HeadersDef["createContextHeadersDefinition()"]
    end

    subgraph "RegistryDriver (Test Infrastructure)"
        Driver["RegistryDriver (Baseline-Aware)"]
        Cells["UnitCell Storage"]
        InitArity{"Baseline Arity?"}
    end

    TimelineDef -->|register| Driver
    HeadersDef -->|register| Driver
    
    Driver -->|init| InitArity
    InitArity -->|v0.1.1| BareInit["init()"]
    InitArity -->|v0.1.2| HeaderInit["init(header)"]
    
    BareInit --> Cells
    HeaderInit --> Cells
    
    Driver -->|driveEvent| Cells
    Cells -->|snapshot| Output["ProjectionSnapshot"]
```
**Sources:** [tests/host/compat/registryDriver.ts:71-113](), [tests/host/compat/registry.spec.ts:66-79]()

### Key Validation Points
1.  **Plain-JSON Gate**: Ensures every intermediate state and checkpoint row is losslessly JSON-serializable, preventing host-wide session crashes [tests/host/compat/registry.spec.ts:112-125]().
2.  **Init Arity Tolerance**: Verifies that the plugin's `init` function correctly handles both the zero-argument (legacy) and header-argument (modern) calls from the registry [tests/host/compat/registry.spec.ts:95-110]().
3.  **Restore Floor**: Validates that stale-row restoration correctly identifies the lowest usable watermark for re-folding [tests/host/compat/registry.spec.ts:127-141]().

**Sources:** [tests/host/compat/registry.spec.ts:81-141](), [tests/host/compat/registryDriver.ts:14-60]()

## Client-Side: Face Matrix

The client-side matrix ensures the plugin can consume services regardless of whether they are provided by legacy or modern DSH interfaces [tests/client/compat/clientFaces.spec.ts:1-8]().

### Service Resolution Logic
The plugin uses specific selectors to find "seats" (data sources) and "faces" (API surfaces).

| Seam | v0.1.1 Implementation | v0.1.2 Implementation |
| :--- | :--- | :--- |
| **Chat Nodes** | `useSession` selector [tests/client/compat/baselineFaces.ts:19-21]() | `useChat` selector (`legacy.nodes`) [tests/client/compat/baselineFaces.ts:24-26]() |
| **Images** | `conversation.resolveImage` [tests/client/compat/baselineFaces.ts:76-81]() | `uiConversation.imageUrl` [tests/client/compat/baselineFaces.ts:83-88]() |
| **History** | `api.sessions.history` [tests/client/compat/baselineFaces.ts:53-63]() | `remote.session.page` [tests/client/compat/baselineFaces.ts:67-72]() |

### Implementation Mapping
Title: Client Seam Resolution
```mermaid
graph LR
    subgraph "src/client/services.ts"
        CNodes["conversationNodesOf()"]
        ILoader["imageLoaderOf()"]
    end

    subgraph "Baseline Faces (Tests)"
        SSeat["sessionSeat()"]
        CSeat["chatSeat()"]
        BContext["baselineCtx()"]
    end

    CNodes -->|selects from| SSeat
    CNodes -->|selects from| CSeat
    ILoader -->|calls| BContext
    
    BContext -->|v0.1.1| LegacyAPI["api.sessions.history"]
    BContext -->|v0.1.2| ModernGateway["remote.session.page"]
```
**Sources:** [tests/client/compat/baselineFaces.ts:47-91](), [tests/client/compat/clientFaces.spec.ts:64-105]()

## Bundle Smoke Test

The bundle smoke test is the only suite that exercises the built artifacts (`lib/index.js` and `lib/client.js`). It runs in a JSDOM environment with real React and `ui-primitives` [tests/compat/bundle.spec.ts:1-11]().

- **Handoff Verification**: Ensures the bundle registers via `window.__ModuleLoader__.load` with the correct ID (`dsh-context`) [tests/compat/bundle.spec.ts:109-115]().
- **CSS Injection**: Confirms that minified CSS is injected into the document head using `data-plugin` style tags, preventing style collisions [tests/compat/bundle.spec.ts:117-127]().
- **Platform Modules**: Validates that the bundle's `require` calls only target modules provided in the baseline's platform module table [tests/compat/matrix.spec.ts:33-40]().

**Sources:** [tests/compat/bundle.spec.ts:22-133](), [tests/compat/staging.ts:26-29]()

## Staging and Real-Code Probes

For CI environments, the `compat` project performs "Real-Code" probes. This involves:
1.  **Staging**: Fetching actual DSH source code from git tags and installing the specific version of `@deepseek-ai/cordis` used by that tag [tests/compat/staging.ts:56-76]().
2.  **Namespace Enforcement**: Checking the `NAMESPACE_PATTERN` in the DSH settings module to ensure `dsh-context` is a permitted plugin literal [tests/compat/matrix.spec.ts:65-69]().
3.  **Slot Existence**: Verifying that the required UI slots (e.g., `conversation.view`) exist in the target tag's source [tests/compat/matrix.spec.ts:71-75]().
4.  **Dock Seam**: Probing the `AppFrame.tsx` source to ensure the modal dock inset logic in `measureDock` can still locate the sidebar px track [tests/compat/matrix.spec.ts:77-82](), [src/client/dockMeasure.ts:19-31]().

**Sources:** [tests/compat/staging.ts:1-145](), [tests/compat/matrix.spec.ts:42-120](), [tests/client/dockMeasure.spec.ts:23-60]()

## Adding a New Baseline

To support a future DSH version:
1.  Add a new entry to the `BASELINES` array in `tests/baselines.ts` [tests/baselines.ts:80-120]().
2.  Define the `HostSeam` and `ClientSeam` properties based on the new version's internal changes [tests/baselines.ts:24-68]().
3.  Run `pnpm test` (the matrix will automatically pick up the new entry).
4.  If a probe fails, the failure message will pinpoint which seam (e.g., `historyFace`) requires a refactor or a new compatibility branch in the plugin source [tests/baselines.ts:12-15]().

**Sources:** [tests/baselines.ts:1-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/client/components/browser.tsx](src/client/components/browser.tsx)
- [src/client/components/contextModal.tsx](src/client/components/contextModal.tsx)
- [src/client/components/contextView.tsx](src/client/components/contextView.tsx)
- [src/client/components/fileCard.tsx](src/client/components/fileCard.tsx)
- [src/client/components/trendChart.tsx](src/client/components/trendChart.tsx)
- [src/client/fileActivity.ts](src/client/fileActivity.ts)
- [src/client/historyPage.ts](src/client/historyPage.ts)
- [src/client/i18n.ts](src/client/i18n.ts)
- [src/client/styles/trendChart.css](src/client/styles/trendChart.css)
- [src/host/fold.ts](src/host/fold.ts)
- [src/host/headers.ts](src/host/headers.ts)
- [src/host/timeline.ts](src/host/timeline.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [tests/client/components/browser.spec.ts](tests/client/components/browser.spec.ts)
- [tests/client/components/contextView.spec.ts](tests/client/components/contextView.spec.ts)
- [tests/client/components/fileCard.spec.ts](tests/client/components/fileCard.spec.ts)
- [tests/client/components/trendChart.spec.ts](tests/client/components/trendChart.spec.ts)
- [tests/client/fileActivity.spec.ts](tests/client/fileActivity.spec.ts)
- [tests/client/historyPage.spec.ts](tests/client/historyPage.spec.ts)
- [tests/client/services.spec.ts](tests/client/services.spec.ts)
- [tests/host/headers.spec.ts](tests/host/headers.spec.ts)
- [tests/host/index.spec.ts](tests/host/index.spec.ts)

</details>



This page defines the technical terms, domain concepts, and architectural abbreviations specific to the `dsh-context` codebase.

## Core Domain Concepts

### Context Timeline
The primary data structure representing the evolution of an LLM session's context window. It is a sequence of **Request Records** and **Context Events** that describe what was sent to the model and how the context was modified over time [src/shared/types.ts:21-28]().

### Session Projection
A reactive data unit managed by the DeepSeek Harness (DSH) framework. The host-side plugin defines a projection unit that "folds" (reduces) the raw session event log into a structured view for the client [src/host/timeline.ts:1-13]().
*   **Host-side state**: `TimelineState` [src/host/fold.ts:64-145]().
*   **Client-side wire value**: `ContextTimeline` (aliased to `Snapshot`) [src/shared/types.ts:131-134]().

### Fold / Folding
The process of replaying a session's durable event log into a stateful timeline. The function `applyTimeline` acts as the state machine's transition function, taking the current `TimelineState` and a `TimelineEvent` to produce a new state [src/host/fold.ts:1-9]().

### Surface Node
A discrete "block" of content currently visible to the model (e.g., a system prompt, a tool schema, or a message).
*   **Pinned Nodes**: Injected content (like system instructions) that stays at the head of the context [src/shared/types.ts:103-107]().
*   **Archived Nodes**: Nodes removed from the active surface (via compaction or pruning) but kept in a bounded buffer to allow the Context Browser to reconstruct historical requests [src/host/fold.ts:87-93]().

### Epoch (Header Epoch)
A versioned snapshot of "header" content (system prompts and tool schemas). Since these are large but change infrequently, they are tracked via `contextHeaders` separate from the main timeline to reduce bandwidth [src/shared/types.ts:29-37]().

---

## Architectural Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSH** | DeepSeek Harness, the agent framework this plugin extends. | [AGENTS.md:7-11]() |
| **PTC** | Program-Targeted Code (or Code-Mode). Refers to recursive tool executions where an agent runs scripts to manipulate files. | [src/client/components/fileCard.tsx:118-121]() |
| **Seq** | Sequence number. A monotonically increasing integer identifying a specific event in the session log. | [src/host/fold.ts:47-47]() |
| **Turn** | A high-level conversation round, usually starting with a user message and ending after one or more model steps. | [src/client/components/trendChart.tsx:35-49]() |
| **Step** | A single model interaction (request/response cycle) within a turn. A turn may contain multiple steps if tools are called. | [src/client/i18n.ts:64-64]() |
| **Shadow Price** | The token count of nodes removed during a compaction, used to calculate the net "freed" space. | [src/host/fold.ts:129-134]() |

---

## Data Flow: From Log to UI

The following diagram bridges the **Natural Language Space** (concepts like "History" or "Usage") to the **Code Entity Space** (specific classes and interfaces).

### Context Projection Pipeline
"How a raw event becomes a bar in the Trend Chart."

```mermaid
graph TD
    subgraph "Host Space (Node.js)"
        A["SessionEvent (Raw Log)"] -- "consumed by" --> B["applyTimeline()"]
        B -- "updates" --> C["TimelineState"]
        C -- "transformed by" --> D["buildTimelineView()"]
        D -- "validated by" --> E["contextTimelineSchema"]
    end

    subgraph "Wire Space (JSON)"
        E -- "pushed as" --> F["ContextTimeline (Snapshot)"]
    end

    subgraph "Client Space (Browser)"
        F -- "read via" --> G["useProjection('contextTimeline')"]
        G -- "passed to" --> H["makeContextView()"]
        H -- "orchestrates" --> I["TrendChart"]
        H -- "orchestrates" --> J["ContextBrowser"]
    end
```
**Sources:** [src/host/timeline.ts:1-18](), [src/host/fold.ts:1-20](), [src/client/components/contextView.tsx:46-66](), [src/shared/types.ts:21-28]().

---

## UI Components & Logic

### Trend Chart Modes
*   **Total Mode**: Plots the cumulative composition of the context window at each request [src/client/components/trendChart.tsx:107-109]().
*   **Delta Mode**: Plots the *change* (positive or negative) in token counts relative to the previous request [src/client/components/trendChart.tsx:116-129]().

### File Activity Tracking
*   **Activity Engine**: The `activityOf` utility parses `SurfaceNode` objects to detect file operations [src/client/components/contextView.tsx:15-16]().
*   **FileEntry**: A record of all operations (read, write, search) performed on a specific file path within a given step range [src/client/components/fileCard.tsx:71-77]().

### Token Pricing Model
*   **Heuristic Estimation**: Used for live UI updates where provider-reported counts aren't yet available (approx. 4 chars ≈ 1 token) [src/client/i18n.ts:140-140]().
*   **Actual Usage**: Provider-reported billed tokens (prompt, cache hit, output) attached to `RequestRecord` once a request completes [src/host/timeline.ts:57-59]().

### Visual Mapping: UI to Code
"Associating UI elements with their implementation components."

```mermaid
graph LR
    subgraph "Context Tab UI"
        T["Trend Bars"] --- TC["TrendChart component"]
        B["Step Details"] --- RD["RequestDetail component"]
        F["File List"] --- FC["FileCard component"]
        G["Agent Network"] --- AG["AgentGraph component"]
    end

    subgraph "Logic & Services"
        TC -- "uses" --> AT["aggregateByTurn()"]
        FC -- "uses" --> AO["activityOf()"]
        RD -- "uses" --> BN["briefNodes()"]
    end
```
**Sources:** [src/client/components/contextView.tsx:52-65](), [src/client/components/trendChart.tsx:35-49](), [src/client/fileActivity.ts:15-16](), [src/client/brief.ts:8-8]().

---

## Technical Abbreviations in Code

*   **`cat`**: Category. One of `user`, `inject`, `assistant`, or `tool` [src/shared/types.ts:45-45]().
*   **`ms`**: Milliseconds. Used in `TimingTotals` for performance tracking [src/host/timeline.ts:105-112]().
*   **`lm`**: Language Model. Specifically used in `lmMs` (time spent waiting for model responses) [src/host/timeline.ts:110-110]().
*   **`kit`**: ViewKit. A dependency-injection object containing translation functions (`t`), formatters (`fmt`), and shared UI primitives [src/client/components/contextView.tsx:48-48]().

**Sources:**
*   `src/shared/types.ts` [1-160]()
*   `src/host/fold.ts` [1-145]()
*   `src/host/timeline.ts` [1-171]()
*   `src/client/components/contextView.tsx` [1-118]()
*   `src/client/components/trendChart.tsx` [1-153]()
*   `src/client/components/fileCard.tsx` [1-135]()
*   `src/client/i18n.ts` [1-155]()