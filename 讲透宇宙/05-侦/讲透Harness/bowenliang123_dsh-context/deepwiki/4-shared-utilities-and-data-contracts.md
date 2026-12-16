<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 4 Shared Utilities and Data Contracts · fetched 2026-11-13 -->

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

