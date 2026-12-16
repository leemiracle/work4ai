<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [src/ccstatusline.ts](src/ccstatusline.ts)
- [src/tui/App.tsx](src/tui/App.tsx)
- [src/tui/__tests__/App.test.ts](src/tui/__tests__/App.test.ts)
- [src/tui/components/MainMenu.tsx](src/tui/components/MainMenu.tsx)
- [src/tui/components/index.ts](src/tui/components/index.ts)
- [src/types/RenderContext.ts](src/types/RenderContext.ts)
- [src/types/TokenMetrics.ts](src/types/TokenMetrics.ts)
- [src/utils/__tests__/claude-settings.test.ts](src/utils/__tests__/claude-settings.test.ts)
- [src/utils/__tests__/compaction.test.ts](src/utils/__tests__/compaction.test.ts)
- [src/utils/__tests__/jsonl-lines.test.ts](src/utils/__tests__/jsonl-lines.test.ts)
- [src/utils/__tests__/jsonl-metrics.test.ts](src/utils/__tests__/jsonl-metrics.test.ts)
- [src/utils/__tests__/renderer-separator-collapse.test.ts](src/utils/__tests__/renderer-separator-collapse.test.ts)
- [src/utils/__tests__/usage-fetch.test.ts](src/utils/__tests__/usage-fetch.test.ts)
- [src/utils/__tests__/usage-prefetch.test.ts](src/utils/__tests__/usage-prefetch.test.ts)
- [src/utils/__tests__/widgets.test.ts](src/utils/__tests__/widgets.test.ts)
- [src/utils/claude-settings.ts](src/utils/claude-settings.ts)
- [src/utils/compaction.ts](src/utils/compaction.ts)
- [src/utils/context-window.ts](src/utils/context-window.ts)
- [src/utils/jsonl-blocks.ts](src/utils/jsonl-blocks.ts)
- [src/utils/jsonl-lines.ts](src/utils/jsonl-lines.ts)
- [src/utils/jsonl-metrics.ts](src/utils/jsonl-metrics.ts)
- [src/utils/renderer.ts](src/utils/renderer.ts)
- [src/utils/usage-fetch.ts](src/utils/usage-fetch.ts)
- [src/utils/usage-prefetch.ts](src/utils/usage-prefetch.ts)
- [src/utils/usage-types.ts](src/utils/usage-types.ts)
- [src/utils/widget-manifest.ts](src/utils/widget-manifest.ts)
- [src/utils/widgets.ts](src/utils/widgets.ts)
- [src/widgets/index.ts](src/widgets/index.ts)
- [tsconfig.json](tsconfig.json)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within `ccstatusline`.

## Core Concepts

### Widget
A **Widget** is the fundamental unit of display in the status line. Each widget is responsible for fetching specific data (e.g., Git branch, token counts) and formatting it for terminal output.

*   **Implementation**: Defined by the `Widget` interface in [src/types/Widget.ts:10-25]().
*   **Registration**: All available widgets are registered in the `WIDGET_MANIFEST` [src/utils/widget-manifest.ts:19-103]().
*   **Lifecycle**:
    1.  **Instantiation**: Created via the manifest `create()` function in `getWidget` [src/utils/widgets.ts:38-40]().
    2.  **Rendering**: The `render(context: RenderContext)` method is called with current session data [src/types/Widget.ts:13-13]().
    3.  **Coloring**: `getDefaultColor()` provides the fallback color if no override exists [src/types/Widget.ts:16-16]().

**Sources**: [src/types/Widget.ts:10-25](), [src/utils/widget-manifest.ts:19-103](), [src/utils/widgets.ts:38-44]()

### Powerline
A visual style characterized by arrow-like separators and alternating background colors between segments.

*   **Logic**: Handled in `renderPowerlineStatusLine` [src/utils/renderer.ts:129-310]().
*   **Themes**: Predefined color sets (e.g., "Nord", "Solarized") managed by `getPowerlineTheme` [src/utils/colors.ts:33-34]().
*   **Caps**: Special characters used at the very beginning (`startCaps`) and end (`endCaps`) of a status line [src/utils/renderer.ts:148-159]().
*   **Flex Mode**: In Powerline mode, flex separators work as layout spacers to right-align content or absorb available width [src/utils/renderer.ts:181-200]().

**Sources**: [src/utils/renderer.ts:129-310](), [src/utils/colors.ts:33-34](), [README.md:81-81]()

### Context Percentage
A metric representing how much of the Claude model's context window is currently occupied by the conversation transcript.

*   **Calculation**: Derived in `calculateContextPercentage` [src/utils/context-percentage.ts:35-35]().
*   **Usage**: Influences "Flex Mode" behavior where the status line might compact itself if the context is nearly full (e.g., the `full-until-compact` setting) [src/utils/renderer.ts:118-124]().

**Sources**: [src/utils/context-percentage.ts:35-35](), [src/utils/renderer.ts:118-124]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JSONL** | "JSON Lines". The format used by Claude Code for its session transcripts (`transcript.jsonl`). | [src/ccstatusline.ts:124-134]() |
| **Compaction** | An event where Claude Code reduces the conversation context. Detected by scanning `compact_boundary` markers. | [src/utils/compaction.ts:12-15]() |
| **SGR Codes** | "Select Graphic Rendition". ANSI escape sequences used for colors and formatting. | [src/utils/ansi.ts:25-25]() |
| **Flex Separator** | A layout element that consumes remaining horizontal space to push subsequent widgets to the right. | [src/utils/widget-manifest.ts:66-66]() |
| **Thinking Effort** | A Claude feature (low/medium/high/xhigh) that determines reasoning depth. | [src/widgets/ThinkingEffort.ts:1-70]() |
| **Transcript Path** | The filesystem path to the current session's `.jsonl` file, provided via `stdin`. | [src/types/StatusJSON.ts:12-12]() |
| **Usage Prefetch** | The process of fetching API usage/billing data before rendering to avoid blocking. | [src/utils/usage-prefetch.ts:43-43]() |
| **Poisoned Lock** | A usage fetch lock with an impossible deadline (e.g. >24h ahead) usually caused by clock jumps. | [src/utils/usage-fetch.ts:29-35]() |

**Sources**: [src/ccstatusline.ts:124-134](), [src/utils/compaction.ts:12-15](), [src/utils/usage-fetch.ts:29-35](), [docs/USAGE.md:35-35]()

---

## System Data Flow

The following diagram illustrates how data flows from Claude Code's internal state into the rendered status line.

### Data Transformation Flow
"Natural Language Space" (User Concept) $\rightarrow$ "Code Entity Space" (Implementation)

```mermaid
graph TD
    subgraph "Claude_Code_CLI"
        A["Status JSON (stdin)"]
    end

    subgraph "ccstatusline_Entry"
        B["readStdin()"] --> C["StatusJSONSchema.parse()"]
    end

    subgraph "Data_Processing"
        C --> D["getTranscriptAnalysis()"]
        C --> E["getSkillsMetrics()"]
        C --> F["prefetchUsageDataIfNeeded()"]
        C --> K["prefetchClaudeStatusIfNeeded()"]
    end

    subgraph "Rendering_Engine"
        G["RenderContext"]
        D & E & F & C & K --> G
        G --> H["preRenderAllWidgets()"]
        H --> I["renderStatusLine()"]
    end

    subgraph "Output"
        I --> J["process.stdout.write()"]
    end

    style A stroke-dasharray: 5 5
    style J stroke-width:4px
```

**Sources**: [src/ccstatusline.ts:50-77](), [src/ccstatusline.ts:124-177](), [src/utils/renderer.ts:30-32]()

---

## Widget Architecture

Widgets are categorized by their data source. The `RenderContext` acts as a unified data bus.

### Widget Interaction Diagram

```mermaid
classDiagram
    class RenderContext {
        +StatusJSON data
        +TokenMetrics tokenMetrics
        +RenderUsageData usageData
        +SkillsMetrics skillsMetrics
        +CompactionData compactionData
        +number terminalWidth
    }

    class Widget {
        <<interface>>
        +render(context) string
        +getDisplayName() string
        +getCategory() string
    }

    class ModelWidget {
        +render(context)
    }

    class GitBranchWidget {
        +render(context)
    }

    class CompactionCounterWidget {
        +render(context)
    }

    Widget <|-- ModelWidget
    Widget <|-- GitBranchWidget
    Widget <|-- CompactionCounterWidget
    ModelWidget ..> RenderContext : "consumes context.data"
    CompactionCounterWidget ..> RenderContext : "consumes context.compactionData"
```

**Sources**: [src/types/Widget.ts:10-25](), [src/types/RenderContext.ts:45-74](), [src/widgets/index.ts:1-88]()

---

## Configuration & Persistence

*   **Settings File**: Usually located at `~/.config/ccstatusline/settings.json`. Managed via `loadSettings` and `saveSettings` [src/utils/config.ts:16-17]().
*   **Claude Settings**: The integration modifies Claude Code's `settings.json` to inject the `ccstatusline` command [src/utils/claude-settings.ts:10-10]().
*   **Usage Cache**: API usage data is cached in `~/.cache/ccstatusline/usage.json` to avoid hitting rate limits [src/utils/usage-fetch.ts:23-25]().
*   **Flex Mode**: Determines how the status line behaves regarding terminal width (e.g., `full-minus-40` to reserve space for Claude's auto-compact messages) [src/utils/renderer.ts:115-117]().
*   **Git Cache**: Local git command results are cached under `~/.cache/ccstatusline/git-cache` to improve rendering performance [docs/DEVELOPMENT.md:54-54]().

**Sources**: [src/utils/config.ts:16-18](), [src/utils/usage-fetch.ts:23-25](), [docs/DEVELOPMENT.md:51-57]()