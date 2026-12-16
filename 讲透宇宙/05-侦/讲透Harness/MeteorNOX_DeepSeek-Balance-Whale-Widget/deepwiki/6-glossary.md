<!-- source: DeepWiki mcp.deepwiki.com · repo MeteorNOX/DeepSeek-Balance-Whale-Widget · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/accounting.mjs](lib/accounting.mjs)
- [lib/index.js](lib/index.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



## Purpose and Scope
This wiki page provides a comprehensive technical glossary of domain-specific terms, architectural concepts, accounting algorithms, and frontend interaction mechanics implemented in the `dsh-whale-widget` codebase. Each entry details the underlying implementation, state representation, data flow, and exact file pointers to facilitate maintenance and code navigation.

---

## 1. Core Environment and Packaging Terms

### DSH_HOME
The root state directory utilized by DeepSeek Harness and the widget plugin to persist configuration files, custom roles, audio assets, and usage ledgers (`lib/index.js:22`). Because `node_modules` may be read-only or purged during updates, `DSH_HOME` (defaulting to `process.env.DSH_HOME || os.homedir() + '/.dsh'`) acts as the stable storage path for runtime files such as `.dshw-size.json`, `roles.json`, and usage ledgers (`lib/index.js:22-42`).
Sources: `lib/index.js:16-42`

### cordis.patch.yml
The declarative mounting manifest utilized by the Cordis plugin dependency injection engine within DeepSeek Harness (`README.md:107-109`). It registers the host bundle plugin (`dsh-whale-widget`) into the web interface context tree without requiring manual script injection (`whale-widget-prompt.md:27-28`).
Sources: `README.md:107-109`, `whale-widget-prompt.md:24-30`

### soundSet
A registered sound configuration defining the audio assets played upon interaction events such as button presses and releases (`lib/index.js:44-47`). Builtin sound sets include `duck` (Little Yellow Duck) and `fx1` (Sound Effect 1), mapping press and release triggers to specific audio buffers (`lib/index.js:44-47`). Users can also configure custom audio groups backed by user-imported WAV/MP3 fragments (`README.md:65-66`).
Sources: `lib/index.js:44-60`, `README.md:65-66`

---

## 2. Accounting and Ledger Engine Terms

### Ledger Mode (`usageMode = 'ledger'`)
An offline-first accounting mode where today's usage is calculated strictly by observing downstream drops in API account balance (`README.md:57-64`). Rather than relying on platform-specific usage tokens, `observeBalance` tracks balance reductions within the current Beijing calendar day, ignoring increases (such as recharges or grants) to compute exact cumulative consumption (`lib/accounting.mjs:70-117`).
Sources: `README.md:57-64`, `lib/accounting.mjs:70-117`, `whale-widget-prompt.md:57-64`

### Token Mode (`usageMode = 'token'`)
A real-time accounting mode that queries the platform usage API using a session token (`DEEPSEEK_PLATFORM_TOKEN`) and multiplies consumed token counts (cache hits, cache misses, and output tokens) against peak/valley pricing tier tables (`whale-widget-prompt.md:66-74`).
Sources: `README.md:66`, `whale-widget-prompt.md:66-74`

### Peak/Valley Pricing
A time-of-day pricing model applied in Token Mode and per-turn cost calculations (`README.md:32, 69-72`). Peak hours are defined as weekdays from 9:00–12:00 and 14:00–18:00 Beijing Time, with weekends operating entirely at valley rates as of August 23, 2026 (`README.md:32`, `whale-widget-prompt.md:69-72`). Different unit prices are assessed for cache-hit inputs, cache-miss inputs, and outputs depending on the active time bucket (`whale-widget-prompt.md:69-72`).
Sources: `README.md:32`, `whale-widget-prompt.md:69-72`

### Balance Correction (`reconcileBalance`)
A reconciliation mechanism that allows users to adjust observed consumption by inputting cumulative account to-date figures (`lib/accounting.mjs:132-167`). When invoked, `reconcileBalance` calculates adjustments, logs the revision history (capped at 50 entries), and updates the daily summary status (`lib/accounting.mjs:144-167`).
Sources: `lib/accounting.mjs:132-167`

### Book / Scope
Logical partitioning structures within the accounting ledger (`lib/accounting.mjs:32-36, 76`). A `scope` identifies a distinct account or credential namespace, while a `book` (`currentBook`) maintains currency specifications and daily accounting records (`lib/accounting.mjs:32-36, 76`). The composite key `scope-currency` forms the active accounting context (`lib/accounting.mjs:76-78`).
Sources: `lib/accounting.mjs:32-38, 70-78`

### Revision (`revisionOf`)
An optimistic concurrency control token used to prevent conflicting ledger adjustments (`lib/accounting.mjs:44-47, 138-142`). The `revisionOf` function constructs a colon-delimited string representing the active book, day, opening/closing state, and revision counter (`lib/accounting.mjs:44-47`). `reconcileBalance` verifies this revision hash and throws a `409 Conflict` error if the ledger was modified concurrently (`lib/accounting.mjs:138-142`).
Sources: `lib/accounting.mjs:44-47, 138-142`

### Diagram: Accounting State Space to Code Entities
The following diagram maps the conceptual accounting operations to their corresponding functions and data structures in `lib/accounting.mjs`.

```mermaid
graph TD
    A[""Natural Language: Balance Snapshot""] --> B["observeBalance(ledger, snapshot)" ]
    B --> C["currentBook(ledger)" ]
    C --> D["balanceSummary(ledger, day)" ]
    D --> E["observedAmount(row)" ]
    
    F[""Natural Language: User Correction""] --> G["reconcileBalance(ledger, input)" ]
    G --> H["revisionOf(ledger, row)" ]
    H -->|Match| I["Apply Correction & Log" ]
    H -->|Mismatch| J["Throw 409 Conflict Error" ]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `lib/accounting.mjs:32-167`

---

## 3. Session Tracking and Frontend Interaction Terms

### turnAggs (Per-Turn Cost Aggregation)
The event-driven aggregation mechanism that listens to session event streams (`ctx.on('session/event', ...)`), captures assistant message token usage (`assistant/message`), aggregates usage per conversation turn (`turn`), and calculates costs upon completion (`turn/end`) (`README.md:29`, `whale-widget-prompt.md:75-81`). Results are stored in memory and served via `/dsh-whale/last-turn.json` (`whale-widget-prompt.md:42, 75-81`).
Sources: `README.md:29`, `whale-widget-prompt.md:75-81`

### Codex Scan
A local file inspection routine that scans local Codex session logs (`$CODEX_HOME/sessions/YYYY/MM/DD/rollout-*.jsonl`) to accumulate token usage without external API requests (`README.md:97-98`). It computes incremental token differences using `total_token_usage` metrics and caches aggregates in `$DSH_HOME/.dshw-codex.json` (`README.md:97-98`).
Sources: `README.md:97-98`

### Bubble Module (`bubbleOn`)
A modular layout engine that constructs chat bubbles using rows, item limits, weighted random choices, inline images, and placeholder variables (`README.md:46-54`). Bubbles can contain text, hyperlinks, random statements, and dynamic values (such as `{cost}`, `{balance}`, or `{today}`) (`README.md:46-54`, `whale-widget-prompt.md:85`).
Sources: `README.md:46-54`, `whale-widget-prompt.md:85`

### Q-bounce
A physical spring-damping animation effect applied to the widget body (`.dshwv-body`) when clicked or pressed (`README.md:37`, `whale-widget-prompt.md:20, 93`). It scales the container while keeping baseline coordinates fixed, mimicking a squishy toy interaction (`README.md:37`).
Sources: `README.md:37`, `whale-widget-prompt.md:20, 93`

### Snap
The edge-docking behavior that positions the widget root container (`.dshwv-root`) against screen boundaries (`README.md:35`, `whale-widget-prompt.md:20`). Snap parameters support proportional or pixel offsets, corner combinations, and horizontal mirroring (`.dshwv-root` flips horizontally when docked to the left edge) (`README.md:35`).
Sources: `README.md:35`, `whale-widget-prompt.md:20`

### Diagram: Frontend Interaction Space to Code Entities
The following diagram connects user interaction behaviors in the browser runtime to their underlying DOM classes and server route endpoints defined in `lib/index.js` and `assets/whale-widget.js`.

```mermaid
graph TD
    A[""User Interaction: Click / Drag / Snap""] --> B[".dshwv-root (Snapping & Mirroring)" ]
    A --> C[".dshwv-body (Q-bounce Effect)" ]
    A --> D["Menu & Settings Action" ]
    
    D --> E["GET / PUT /dsh-whale/size.json" ]
    D --> F["GET /dsh-whale/sound/press.mp3" ]
    
    G[""Session Event Stream""] --> H["ctx.on('session/event')" ]
    H --> I["Turn Cost Calculation" ]
    I --> J["GET /dsh-whale/last-turn.json" ]
    J --> K[".dshwv-bubble (Cost Popup Rendering)" ]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `lib/index.js:44-47`, `README.md:35-38`, `whale-widget-prompt.md:38-47, 75-83`