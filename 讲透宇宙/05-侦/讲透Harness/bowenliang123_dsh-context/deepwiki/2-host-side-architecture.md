<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 2 Host-Side Architecture · fetched 2026-11-13 -->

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

