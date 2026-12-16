<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Context Builder Pipeline · fetched 2026-11-19 -->

# Context Builder Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/context/ContextBuilder.ts](src/services/context/ContextBuilder.ts)
- [src/services/context/ContextConfigLoader.ts](src/services/context/ContextConfigLoader.ts)
- [src/services/context/ObservationCompiler.ts](src/services/context/ObservationCompiler.ts)
- [src/services/worker/http/routes/SearchRoutes.ts](src/services/worker/http/routes/SearchRoutes.ts)
- [src/shared/observer-health.ts](src/shared/observer-health.ts)
- [src/shared/quota-cooldown.ts](src/shared/quota-cooldown.ts)
- [tests/context/context-builder-readonly.test.ts](tests/context/context-builder-readonly.test.ts)
- [tests/context/context-config-observation-filters.test.ts](tests/context/context-config-observation-filters.test.ts)
- [tests/observer-health.test.ts](tests/observer-health.test.ts)
- [tests/worker/http/routes/search-routes-welcome-hint.test.ts](tests/worker/http/routes/search-routes-welcome-hint.test.ts)
- [tests/worker/quota-cooldown.test.ts](tests/worker/quota-cooldown.test.ts)

</details>



The Context Builder Pipeline is the system responsible for generating `MEMORY.md` content that gets injected into Claude sessions. It transforms raw database records (observations, summaries, prompts) into a compact, semantically-organized document that maximizes context value while minimizing token costs. The pipeline implements progressive disclosure, token economics tracking, and intelligent grouping strategies to help Claude efficiently access past work.

## Pipeline Architecture

The context builder operates as a multi-stage pipeline that transforms database records into formatted markdown. Each stage is responsible for a specific transformation or enrichment step.

### Data Flow Overview
```mermaid
graph TB
    Request["HTTP Request<br/>/api/context/inject"] --> Config["ContextBuilder.ts<br/>handleContextInject()"]
    Config --> LoadConfig["ContextConfigLoader.ts<br/>loadContextConfig()"]
    LoadConfig --> Mode["ModeManager.ts<br/>getActiveMode()"]
    Mode --> InitDB["ContextBuilder.ts<br/>initializeDatabase()"]
    InitDB --> QueryObs["ObservationCompiler.ts<br/>queryObservationsMulti()"]
    InitDB --> QuerySum["ObservationCompiler.ts<br/>querySummariesMulti()"]
    
    QueryObs & QuerySum --> BuildOutput["ContextBuilder.ts<br/>buildContextOutput()"]
    BuildOutput --> TokenCalc["TokenCalculator.ts<br/>calculateTokenEconomics()"]
    BuildOutput --> Header["HeaderRenderer.ts<br/>renderHeader()"]
    BuildOutput --> Timeline["TimelineRenderer.ts<br/>renderTimeline()"]
    BuildOutput --> Summary["SummaryRenderer.ts<br/>renderSummaryFields()"]
    BuildOutput --> Previously["FooterRenderer.ts<br/>renderPreviouslySection()"]
    BuildOutput --> Footer["FooterRenderer.ts<br/>renderFooter()"]
    
    BuildOutput --> Output["MEMORY.md<br/>Content"]
    Output --> HealthWarning["ContextBuilder.ts<br/>withObserverHealthWarning()"]
    HealthWarning --> Response["HTTP Response"]
```
Sources: [src/services/worker/http/routes/SearchRoutes.ts:400-400]() | [src/services/context/ContextBuilder.ts:12-24]() | [src/services/context/ContextBuilder.ts:90-115]() | [src/services/context/ContextBuilder.ts:300-300]()

## Configuration and Mode System

The pipeline begins by loading configuration that controls how observations are selected, displayed, and grouped. This configuration is influenced by the active mode (e.g., "code") which defines relevant observation types and icons via the `ModeManager`.

### Mode-Driven Filtering
```mermaid
graph LR
    SettingsFile["settings.json"] --> SettingsManager["SettingsDefaultsManager.ts<br/>loadFromFile()"]
    EnvVars["Environment Variables"] --> SettingsManager
    SettingsManager --> RawSettings["Raw Settings"]

    RawSettings --> ContextConfigLoader["ContextConfigLoader.ts<br/>loadContextConfig()"]
    ModeManager["ModeManager.ts<br/>getActiveMode()"] --> ContextConfigLoader

    ContextConfigLoader --> FilterTypes["filterToActiveModeIds()<br/>CLAUDE_MEM_CONTEXT_OBSERVATION_TYPES"]
    ContextConfigLoader --> FilterConcepts["filterToActiveModeIds()<br/>CLAUDE_MEM_CONTEXT_OBSERVATION_CONCEPTS"]

    FilterTypes --> ContextConfig["ContextConfig<br/>observationTypes"]
    FilterConcepts --> ContextConfig["ContextConfig<br/>observationConcepts"]

    ContextConfig --> ObservationCompiler["ObservationCompiler.ts<br/>queryObservationsMulti()"]
    ObservationCompiler --> SQLite["SQLite DB<br/>WHERE type IN (...) AND concepts IN (...)"]
```

**Key Configuration Options (`ContextConfig`):**

| Setting | Purpose | File Reference |
|---------|---------|----------------|
| `totalObservationCount` | Total observations to load | [src/services/context/ContextConfigLoader.ts:52-52]() |
| `fullObservationCount` | Observations to show with full narrative/facts | [src/services/context/ContextConfigLoader.ts:53-53]() |
| `sessionCount` | Number of recent session summaries to include | [src/services/context/ContextConfigLoader.ts:54-54]() |
| `showReadTokens` | Show token cost to read each observation | [src/services/context/ContextConfigLoader.ts:55-55]() |
| `showWorkTokens` | Show discovery tokens (work investment) | [src/services/context/ContextConfigLoader.ts:56-56]() |
| `showSavingsAmount` | Show token savings amount | [src/services/context/ContextConfigLoader.ts:57-57]() |
| `showSavingsPercent` | Show token savings percentage | [src/services/context/ContextConfigLoader.ts:58-58]() |
| `observationTypes` | Filter observations by type (e.g., `bugfix`, `discovery`) | [src/services/context/ContextConfigLoader.ts:59-59]() |
| `observationConcepts` | Filter observations by concept (e.g., `how-it-works`) | [src/services/context/ContextConfigLoader.ts:60-60]() |
| `fullObservationField` | Field to show for full observations (`narrative` or `facts`) | [src/services/context/ContextConfigLoader.ts:61-61]() |
| `showLastSummary` | Whether to show the last session summary | [src/services/context/ContextConfigLoader.ts:62-62]() |
| `showLastMessage` | Whether to show the last assistant message from the prior session | [src/services/context/ContextConfigLoader.ts:63-63]() |

The `filterToActiveModeIds` function ensures that configured observation types and concepts are valid for the currently active mode. If a configured ID is not part of the active mode, it is discarded. If no valid IDs remain, the mode's full list is used as a fallback. [src/services/context/ContextConfigLoader.ts:17-30]() This prevents stale settings from filtering out all observations after a mode switch.

Sources: [src/services/context/ContextConfigLoader.ts:32-64]() | [src/services/context/ContextConfigLoader.ts:17-30]() | [tests/context/context-config-observation-filters.test.ts:50-99]()

## Data Retrieval Stage

The pipeline fetches data from SQLite via the `SessionStore`. Retrieval supports both single-project and multi-project (worktree) contexts, using `project` and `merged_into_project` fields to find relevant memories. The database is initialized in `readonly` mode to prevent accidental writes and ensure concurrent access. [src/services/context/ContextBuilder.ts:52-52]()

**Query Logic:**
- `queryObservationsMulti`: Fetches observations across multiple projects using `IN` clauses and filters by platform source and concepts. [src/services/context/ObservationCompiler.ts:38-48]()
- `querySummariesMulti`: Fetches recent session summaries with a lookahead buffer to ensure timeline continuity. [src/services/context/ObservationCompiler.ts:116-151]()
- `extractPriorMessages`: Reads session `.jsonl` transcripts from the `.claude/projects` directory to recover the last assistant message for continuity. [src/services/context/ObservationCompiler.ts:194-201]()

The `countObservationsByProjects` function is used to determine if a project has any observations, which is crucial for deciding whether to show the welcome hint. [src/services/context/ObservationCompiler.ts:102-114]()

Sources: [src/services/context/ObservationCompiler.ts:38-48]() | [src/services/context/ObservationCompiler.ts:116-151]() | [src/services/context/ObservationCompiler.ts:194-201]() | [src/services/context/ObservationCompiler.ts:102-114]() | [src/services/context/ContextBuilder.ts:49-76]() | [tests/context/context-builder-readonly.test.ts:149-153]()

## Token Economics Calculation

The pipeline calculates token metrics for each observation and aggregates them for the entire context. This enables the agent to understand the cost/benefit tradeoff of reusing context. The `calculateTokenEconomics` function performs this calculation. [src/services/context/ContextBuilder.ts:16-16]()

**Token Calculation Metrics (part of `ContextInjectStats`):**
- `tokens_injected`: Total estimated tokens for the text actually injected into the prompt. [src/services/context/ContextBuilder.ts:174-174]()
- `tokens_saved_vs_naive`: Estimated token savings compared to a naive injection strategy. [src/services/context/ContextBuilder.ts:175-175]()
- `observation_count`: Number of observations injected. [src/services/context/ContextBuilder.ts:165-165]()
- `session_count`: Number of unique memory sessions represented. [src/services/context/ContextBuilder.ts:166-166]()
- `timeline_depth_days`: The age of the oldest observation in days. [src/services/context/ContextBuilder.ts:167-167]()
- `has_session_summary`: Boolean indicating if a session summary was included. [src/services/context/ContextBuilder.ts:168-168]()
- `obs_type_bugfix`, `obs_type_discovery`, `obs_type_decision`, `obs_type_refactor`, `obs_type_other`: Counts of observations by type. [src/services/context/ContextBuilder.ts:169-173]()

These statistics are captured as `ContextInjectStats` and can be used for telemetry. [src/services/context/ContextBuilder.ts:124-177]()

Sources: [src/services/context/ContextBuilder.ts:16-16]() | [src/services/context/ContextBuilder.ts:124-177]()

## Progressive Disclosure Strategy

The pipeline implements progressive disclosure: most observations show only titles (serving as a semantic index), while the most recent records show full content. The `config.fullObservationCount` setting determines how many of the most recent observations are rendered in full detail. [src/services/context/ContextBuilder.ts:100-100]()

| Component | Logic | File Reference |
|-----------|-------|----------------|
| **Detail Selection** | `getDetailField` selects either `narrative` or `facts` (parsed from JSON) based on `config.fullObservationField`. | [src/services/context/sections/TimelineRenderer.ts:33-38]() |
| **Agent Row** | Renders a compact line with ID, time, icon, and title. | [src/services/context/formatters/AgentFormatter.ts:78-88]() |
| **Full Render** | Includes the detail field and token costs (if enabled) for selected observations. | [src/services/context/formatters/AgentFormatter.ts:90-120]() |
| **Tool Legend** | Injected context includes hints for `get_observations([IDs])` to fetch details for collapsed records. | [src/services/context/formatters/AgentFormatter.ts:38-38]() |

Sources: [src/services/context/sections/TimelineRenderer.ts:33-38]() | [src/services/context/formatters/AgentFormatter.ts:31-41]() | [src/services/context/ContextBuilder.ts:100-100]()

## Observation Grouping and Rendering

The pipeline groups observations hierarchically by day using `buildTimeline`. [src/services/context/ContextBuilder.ts:99-99]()

**Formatting Divergence:**
- **Agent (LLM Injection):** Optimized for token efficiency. It uses compact symbols via `compactTime` (e.g., `10:30a`) and provides a legend for observation types. [src/services/context/formatters/AgentFormatter.ts:74-88]()
- **Human (Terminal/UI):** Optimized for human readability, including file-based grouping via `extractFirstFile` to show which files were modified during a session. [src/services/context/sections/TimelineRenderer.ts:102-112]()

Sources: [src/services/context/ContextBuilder.ts:99-99]() | [src/services/context/sections/TimelineRenderer.ts:12-31]() | [src/services/context/formatters/AgentFormatter.ts:74-76]() | [src/services/context/sections/TimelineRenderer.ts:128-140]()

## Assembly Process

The final assembly of sections is orchestrated by `buildContextOutput`. [src/services/context/ContextBuilder.ts:90-115]()

1.  **Header:** Project name and current date/time with timezone, rendered by `renderHeader`. [src/services/context/ContextBuilder.ts:95-95]()
2.  **Timeline:** The core content, with observations and summaries interleaved and grouped by date, rendered by `renderTimeline`. [src/services/context/ContextBuilder.ts:102-102]()
3.  **Summary:** The most recent session summary, if `config.showLastSummary` is true and a summary exists, rendered by `renderSummaryFields`. [src/services/context/ContextBuilder.ts:107-109]()
4.  **Previously:** The `Previously` section showing the last assistant message from the prior session to maintain flow, if `config.showLastMessage` is true, rendered by `renderPreviouslySection`. [src/services/context/ContextBuilder.ts:111-111]()
5.  **Footer:** Includes token economics and other metadata, rendered by `renderFooter`. [src/services/context/ContextBuilder.ts:113-113]()

Before the final output is returned, `withObserverHealthWarning` checks the observer's health status and prepends a warning if the observer is unhealthy or in a quota cooldown state. This ensures the user is immediately aware of any issues preventing memory persistence. [src/services/context/ContextBuilder.ts:300-300]() The welcome hint is also handled here, appearing when a project has no observations. [src/services/worker/http/routes/SearchRoutes.ts:109-128]()

Sources: [src/services/context/ContextBuilder.ts:90-115]() | [src/services/context/ContextBuilder.ts:300-300]() | [src/services/worker/http/routes/SearchRoutes.ts:109-128]() | [tests/worker/http/routes/search-routes-welcome-hint.test.ts:109-128]() | [tests/worker/http/routes/search-routes-welcome-hint.test.ts:130-166]() | [src/shared/observer-health.ts:1-14]() | [src/shared/quota-cooldown.ts:1-37]() | [tests/observer-health.test.ts:71-83]() | [tests/observer-health.test.ts:100-119]() | [tests/worker/quota-cooldown.test.ts:39-42]()

---

