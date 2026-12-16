<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 7 Reporting and Visualization · fetched 2026-11-13 -->

# Reporting and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/report/e2e/report-single.yaml](apps/report/e2e/report-single.yaml)
- [apps/report/src/App.tsx](apps/report/src/App.tsx)
- [apps/report/src/components/sidebar/index.less](apps/report/src/components/sidebar/index.less)
- [apps/report/src/components/sidebar/index.tsx](apps/report/src/components/sidebar/index.tsx)
- [apps/report/src/components/sidebar/sidebar-layout.test.ts](apps/report/src/components/sidebar/sidebar-layout.test.ts)
- [packages/core/src/dump/html-utils.ts](packages/core/src/dump/html-utils.ts)
- [packages/core/src/report-generator.ts](packages/core/src/report-generator.ts)
- [packages/core/src/report-markdown.ts](packages/core/src/report-markdown.ts)
- [packages/core/src/report-stats.ts](packages/core/src/report-stats.ts)
- [packages/core/src/report.ts](packages/core/src/report.ts)
- [packages/core/tests/unit-test/__snapshots__/report-markdown.output.md](packages/core/tests/unit-test/__snapshots__/report-markdown.output.md)
- [packages/core/tests/unit-test/merge-browser-parse.test.ts](packages/core/tests/unit-test/merge-browser-parse.test.ts)
- [packages/core/tests/unit-test/report-generator.test.ts](packages/core/tests/unit-test/report-generator.test.ts)
- [packages/core/tests/unit-test/report-issues.test.ts](packages/core/tests/unit-test/report-issues.test.ts)
- [packages/core/tests/unit-test/report-markdown.test.ts](packages/core/tests/unit-test/report-markdown.test.ts)
- [packages/core/tests/unit-test/report-merge-count.test.ts](packages/core/tests/unit-test/report-merge-count.test.ts)
- [packages/core/tests/unit-test/report.test.ts](packages/core/tests/unit-test/report.test.ts)
- [packages/web-integration/src/playwright/report-filename.ts](packages/web-integration/src/playwright/report-filename.ts)
- [packages/web-integration/src/playwright/reporter/index.ts](packages/web-integration/src/playwright/reporter/index.ts)
- [packages/web-integration/tests/playwright.config.ts](packages/web-integration/tests/playwright.config.ts)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-reporter.test.ts](packages/web-integration/tests/unit-test/playwright-reporter.test.ts)

</details>



This document describes Midscene's reporting and visualization infrastructure. The reporting system captures execution traces, AI model interactions, and UI snapshots during automation runs. The visualization layer provides interactive HTML reports for debugging and analysis.

For information about the core agent execution model, see [Agent Architecture and Lifecycle](#4.1). For details on observability integrations (LangSmith, Langfuse), see [Observability and Debugging](#9.4).

## Purpose and Scope

The reporting system serves three primary functions:

1.  **Execution Tracing** - Captures detailed logs of agent actions, AI model calls, and timing information via `ExecutionDump` [packages/core/src/types.ts:31-31]().
2.  **Visual Documentation** - Records screenshots at each step for visual debugging via `ScreenshotItem` [packages/core/src/types.ts:33-33]().
3.  **Interactive Playback** - Generates browsable HTML reports with timeline navigation and parameter inspection via the `Player` component [apps/report/src/App.tsx:23-23]().

The system is structured in three layers:
*   **Data Model Layer** - `ExecutionDump`, `ReportActionDump`, and `GroupedActionDump` classes that serialize execution state [packages/core/src/types.ts:31-33](), [packages/core/src/report.ts:184-191]().
*   **Generation Layer** - `ReportGenerator` and `ReportMergingTool` that convert and combine dumps into HTML format [packages/core/src/report-generator.ts:94-150](), [packages/core/src/report.ts:195-223]().
*   **Visualization Layer** - React-based components providing interactive UI for reports and playback [apps/report/src/App.tsx:89-145]().

## Execution Dump Data Model

### Core Data Structures

The reporting system centers on three primary types defined in `@midscene/core`:

| Class / Interface | Purpose | Key Members |
| :--- | :--- | :--- |
| `ExecutionDump` | Represents a single automation execution (e.g., one `aiAct()` call). | `id`, `name`, `tasks`, `logTime` [packages/core/src/types.ts:31-31]() |
| `ReportActionDump` | The serializable container for reporting. | `executions`, `sdkVersion`, `modelBriefs` [packages/core/src/report.ts:184-191]() |
| `GroupedActionDump` | Format used by the frontend to group executions. | `executions`, `sdkVersion` [apps/report/src/App.tsx:15-15]() |

**Sources:** [packages/core/src/types.ts:31-36](), [packages/core/src/report.ts:184-191](), [packages/core/src/report-generator.ts:33-35]()

### AI Model Metadata

The system tracks model consumption metrics via `modelBriefs`. The visualization layer uses these metrics to summarize which models were used for specific intents (planning vs. insight) and displays reasoning content if available via `formatModelBriefText` [apps/report/src/utils/model-brief.ts:1-19]().

**Sources:** [apps/report/src/App.tsx:110-114](), [apps/report/src/utils/model-brief.ts:1-19]()

## Report Generation System

### ReportGenerator Architecture

The `ReportGenerator` class manages the lifecycle of report creation. It handles screenshot persistence and manages the collection of deduped executions [packages/core/src/report-generator.ts:94-150](). For multi-report scenarios, such as Playwright test suites, `ReportMergingTool` aggregates several source reports into a single consolidated view [packages/core/src/report.ts:195-223]().

Title: Report Generation Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        RG["ReportGenerator"]
        RAD["ReportActionDump"]
        SS["ScreenshotStore"]
        RMT["ReportMergingTool"]
        HTML_UTILS["html-utils.ts"]
    end

    subgraph "Natural Language Space"
        Report["HTML Report File"]
        Asset["External Assets (PNG)"]
        JSON_TAG["Dump JSON Script Tag"]
    end

    RG -- "uses" --> SS
    RG -- "calls" --> HTML_UTILS
    HTML_UTILS -- "generateDumpScriptTag" --> JSON_TAG
    RG -- "generates" --> RAD
    RAD -- "serialize" --> JSON_TAG
    SS -- "mode: directory" --> Asset
    JSON_TAG -- "injected into" --> Report
    RMT -- "mergeReports" --> Report
```
**Sources:** [packages/core/src/report-generator.ts:94-181](), [packages/core/src/report.ts:195-223](), [packages/core/src/dump/html-utils.ts:25-26]()

### Output Format Configuration

The system supports two primary serialization formats defined by `outputFormat` [packages/web-integration/src/playwright/reporter/index.ts:22-22]():

1.  **Single HTML**: Screenshots are embedded as script tags with `data-id` and Base64 content via `generateImageScriptTag` [packages/core/src/dump/html-utils.ts:27-27]().
2.  **External Assets**: Reports can operate in directory mode (`index.html` + `screenshots/` folder) where screenshots are saved as individual PNG files [packages/core/src/report.ts:79-90]().

**Sources:** [packages/core/src/report.ts:79-90](), [packages/core/src/report-generator.ts:153-181](), [packages/web-integration/src/playwright/reporter/index.ts:22-22]()

## Visualization Layer

The visualization layer is a React application (`apps/report`) that consumes the serialized dumps.

### Visualizer Architecture

Title: Visualization Component Relationship
```mermaid
graph LR
    subgraph "UI Components (apps/report)"
        Sidebar["Sidebar"]
        DetailPanel["DetailPanel"]
        DetailSide["DetailSide"]
        Timeline["Timeline"]
    end

    subgraph "Shared Components (@midscene/visualizer)"
        Player["Player"]
    end

    subgraph "State Management"
        Store["useExecutionDump (Zustand)"]
    end

    Store -- "provides dump" --> Sidebar
    Store -- "provides activeTask" --> DetailPanel
    Store -- "provides context" --> DetailSide
    Sidebar -- "setActiveTask" --> Store
    DetailPanel -- "renders" --> Player
    Timeline -- "seeks time" --> Player
```
**Sources:** [apps/report/src/App.tsx:89-144](), [apps/report/src/components/sidebar/index.tsx:68-124](), [apps/report/src/components/store/index.ts:1-100]()

### Key Components

*   **App (Visualizer)**: The main entry point that manages global state, theme, and layout switching between "human" and "markdown" views [apps/report/src/App.tsx:89-144]().
*   **Sidebar**: Displays the list of executions and tasks, showing status icons via `getStatusIcon` [apps/report/src/components/sidebar/index.tsx:158-165](), cache tags [apps/report/src/components/sidebar/index.tsx:181-196](), and token usage summaries [apps/report/src/components/sidebar/index.less:263-292]().
*   **Player**: An interactive component from `@midscene/visualizer` that handles frame-by-frame animation of automation steps [apps/report/src/App.tsx:23-23]().
*   **Store**: Centralized state management using `zustand` to coordinate active tasks, hover states, and loaded dump data [apps/report/src/components/store/index.ts:1-100]().

**Sources:** [apps/report/src/App.tsx:156-164](), [apps/report/src/components/sidebar/index.tsx:93-115](), [apps/report/src/components/sidebar/index.less:3-160]()

## Interactive Playback and Replay

Midscene supports playback of automation sequences using a timeline view and an interactive player.

### Animation and Navigation
*   **Timeline Navigation**: The `Timeline` component provides a visual history of screenshots and allows seeking to specific points in the execution [apps/report/src/App.tsx:35-35]().
*   **Deduplication**: The `dedupeExecutionsKeepLatest` function ensures that if the same execution is updated multiple times, only the latest version is kept in the final report [packages/core/src/report.ts:131-141]().
*   **Image Resolution**: Images are resolved from the DOM using `resolveImageFromDom`, which handles both inline Base64 script tags and external file paths [apps/report/src/App.tsx:61-83]().

**Sources:** [packages/core/src/report.ts:131-141](), [apps/report/src/App.tsx:61-83](), [packages/core/src/report-generator.ts:44-56]()

## Detailed Child Pages

For more technical depth, see the following sub-pages:

*   **[Report Generation and Execution Dumps](#7.1)** — Deep dive into `ExecutionDump` structures, serialization formats (single-html vs external-assets), and the `ReportMergingTool` [packages/core/src/report-generator.ts:94-181]().
*   **[Visualizer and Interactive Reports](#7.2)** — Details on the `@midscene/visualizer` package, interactive playback features, and timeline view [apps/report/src/App.tsx:23-26]().
*   **[Recorder and Action History](#7.3)** — Documentation on the recorder component, the `_unstableLogContent` API for retrieving raw dump data [packages/web-integration/tests/unit-test/agent.test.ts:136-148](), and custom report generation capabilities.

---

