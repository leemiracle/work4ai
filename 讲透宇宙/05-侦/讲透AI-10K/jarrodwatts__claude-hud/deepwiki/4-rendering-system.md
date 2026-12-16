<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 4 Rendering System · fetched 2026-11-19 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/render/index.d.ts.map](dist/render/index.d.ts.map)
- [dist/render/index.js](dist/render/index.js)
- [dist/render/index.js.map](dist/render/index.js.map)
- [src/render/index.ts](src/render/index.ts)
- [src/render/lines/index.ts](src/render/lines/index.ts)
- [src/render/width.ts](src/render/width.ts)
- [src/utils/terminal.ts](src/utils/terminal.ts)
- [tests/render-width.test.js](tests/render-width.test.js)
- [tests/terminal.test.js](tests/terminal.test.js)

</details>



## Purpose and Scope

The rendering system transforms aggregated session data into formatted terminal output displayed in Claude Code's statusline. This system takes a `RenderContext` object containing all parsed data and produces up to four lines of ANSI-formatted text, each conditionally shown based on data availability.

This page covers the rendering architecture, coordinator pattern, and output formatting logic including terminal width handling. For detailed documentation of individual line renderers, see:
- [Session Line](#4.1) — The compact session line renderer: model badge, context bar, project/VCS, counts, usage, tokens, duration and cost segments plus first-line ordering.
- [Tools Line](#4.2) — Rendering running and completed tools, skills and MCP activity lines.
- [Agents Line](#4.3) — Agent/subagent status rendering: types, models, elapsed time, background agents.
- [Todos Line](#4.4) — Todo item rendering with progress tracking and status icons.
- [Colors and Formatting](#4.5) — ANSI colors, threshold-based color transitions, progress bars, status icons, color overrides, grapheme/CJK width measurement, truncation, wrapping and OSC 8 hyperlinks.
- [Project, Identity and Environment Lines](#4.6) — Project path formatting and added dirs, identity/model/advisor/auth segments, label alignment, environment counts and memory line.
- [Usage, Cost and Time Lines](#4.7) — Rate-limit/usage window rendering (5h, 7d, model-scoped), cost estimation and daily cost ledger, prompt-cache clock, session time and reset-time formatting.
- [Internationalization](#4.8) — The i18n subsystem: translation key types, en/zh-Hans/zh-Hant catalogs, language selection and CJK-aware rendering implications.

Sources: [src/render/index.ts:1-17](), [src/types.ts:49-57]()

---

## Rendering Architecture

The rendering system employs a **coordinator pattern** where a central orchestrator (`src/render/index.ts`) invokes individual line renderers based on data presence. Each line renderer is a pure function that accepts `RenderContext` and returns either a formatted string or `null`.

### Coordinator Pattern

```mermaid
graph TB
    RC["RenderContext<br/>(aggregated data)"]
    Coordinator["render()<br/>src/render/index.ts"]
    
    Session["renderSessionLine()<br/>src/render/session-line.ts"]
    Tools["renderToolsLine()<br/>src/render/tools-line.ts"]
    Agents["renderAgentsLine()<br/>src/render/agents-line.ts"]
    Todos["renderTodosLine()<br/>src/render/todos-line.ts"]
    Identity["renderIdentityLine()<br/>src/render/lines/identity.ts"]
    Project["renderProjectLine()<br/>src/render/lines/project.ts"]
    AddedDirs["renderAddedDirsLine()<br/>src/render/lines/added-dirs.ts"]
    GitFiles["renderGitFilesLine()<br/>src/render/lines/project.ts"]
    Environment["renderEnvironmentLine()<br/>src/render/lines/environment.ts"]
    PromptCache["renderPromptCacheLine()<br/>src/render/lines/prompt-cache.ts"]
    Usage["renderUsageLine()<br/>src/render/lines/usage.ts"]
    Memory["renderMemoryLine()<br/>src/render/lines/memory.ts"]
    SessionTokens["renderSessionTokensLine()<br/>src/render/lines/session-tokens.ts"]
    Compactions["renderCompactionsLine()<br/>src/render/lines/compactions.ts"]
    SessionTime["renderSessionTimeLine()<br/>src/render/lines/session-time.ts"]
    Skills["renderSkillsLine()<br/>src/render/skills-mcp-line.ts"]
    Mcp["renderMcpLine()<br/>src/render/skills-mcp-line.ts"]
    
    Stdout["stdout<br/>(multi-line output)"]
    
    RC --> Coordinator
    
    Coordinator -->|"always"| Session
    Coordinator -->|"if tools exist"| Tools
    Coordinator -->|"if agents active"| Agents
    Coordinator -->|"if todos exist"| Todos
    Coordinator -->|"various conditions"| Identity
    Coordinator -->|"various conditions"| Project
    Coordinator -->|"various conditions"| AddedDirs
    Coordinator -->|"various conditions"| GitFiles
    Coordinator -->|"various conditions"| Environment
    Coordinator -->|"various conditions"| PromptCache
    Coordinator -->|"various conditions"| Usage
    Coordinator -->|"various conditions"| Memory
    Coordinator -->|"various conditions"| SessionTokens
    Coordinator -->|"various conditions"| Compactions
    Coordinator -->|"various conditions"| SessionTime
    Coordinator -->|"various conditions"| Skills
    Coordinator -->|"various conditions"| Mcp
    
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp --> Stdout
    
    style Coordinator fill:#f9f9f9
    style RC fill:#f9f9f9
    style Stdout fill:#f9f9f9
```

**Diagram: Coordinator invokes line renderers conditionally**

The coordinator never maintains state between invocations. Each render cycle receives a fresh `RenderContext` and produces output deterministically.

Sources: [src/render/index.ts:4-21](), [dist/render/index.js:2-7]()

---

## Render Coordinator and Width Handling

The `render()` function in [src/render/index.ts]() serves as the entry point. Beyond orchestration, it handles terminal width constraints to ensure the statusline doesn't break terminal layouts.

### Terminal Width Logic
The system dynamically adapts its output width using `getTerminalWidth()` which checks `process.stdout.columns`, `process.stderr.columns`, and the `COLUMNS` environment variable in that order [src/utils/terminal.ts:19-33]().

*   **Adaptive Bars**: Progress bars scale based on width (10 cells for wide terminals, 6 for medium, 4 for narrow) [src/utils/terminal.ts:38-47]().
*   **Truncation**: The `truncateToWidth()` function uses a `GRAPHEME_SEGMENTER` to safely truncate strings containing emojis or wide characters without breaking ANSI codes [src/render/index.ts:147-157](). It also handles closing open OSC 8 hyperlinks to prevent terminal rendering issues [src/render/index.ts:129-145]().
*   **Wrapping**: The coordinator can split lines by separators (` | ` or ` │ `) and wrap them into multiple lines if the terminal is too narrow [src/render/index.ts:158-183]().

### Core Rendering Logic

```mermaid
graph LR
    Input["RenderContext"]
    
    subgraph "render() coordinator"
        Check1{"Always true"}
        Check2{"tools.length > 0"}
        Check3{"agents status<br/>=== 'running'"}
        Check4{"todos.length > 0"}
        
        Line1["renderSessionLine()"]
        Line2["renderToolsLine()"]
        Line3["renderAgentsLine()"]
        Line4["renderTodosLine()"]
        OtherLines["renderIdentityLine(), renderProjectLine(), etc."]
    end
    
    subgraph "Post-Processing"
        Width["getTerminalWidth()<br/>src/utils/terminal.ts"]
        Trunc["truncateToWidth()<br/>src/render/index.ts"]
        SplitWrap["splitLineBySeparators()<br/>splitWrapParts()<br/>src/render/index.ts"]
    end
    
    Output["console.log()"]
    
    Input --> Check1 & Check2 & Check3 & Check4
    Check1 --> Line1
    Check2 --> Line2
    Check3 --> Line3
    Check4 --> Line4
    
    Line1 & Line2 & Line3 & Line4 & OtherLines --> Width
    Width --> Trunc
    Trunc --> SplitWrap
    SplitWrap --> Output
```

**Diagram: Rendering pipeline from coordinator to terminal-aware output**

Sources: [src/render/index.ts:250-320](), [src/utils/terminal.ts:19-47](), [tests/render-width.test.js:125-170]()

---

## Conditional Line Rendering

The rendering system uses **progressive disclosure** to minimize visual clutter. Only Line 1 (session info) always appears; other lines conditionally render based on data availability.

### Rendering Conditions

| Line | Renderer Function | Condition | Purpose |
|------|------------------|-----------|---------|
| 1 | `renderSessionLine()` | Always shown | Baseline session metadata |
| 2 | `renderToolsLine()` | `transcript.tools.length > 0` | Tool activity tracking |
| 3 | `renderAgentsLine()` | Active agents exist (`status === 'running'`) | Subagent monitoring |
| 4 | `renderTodosLine()` | `transcript.todos.length > 0` | Task progress |
| N | `renderIdentityLine()`, etc. | Configured and data available | Various additional status elements |

### Line Renderer Signatures

Each line renderer is a pure function with no side effects. Renderers return `null` when they have no data to display, allowing the coordinator to omit empty lines.

Sources: [src/render/session-line.ts:19-100](), [src/render/tools-line.ts:1-20](), [src/render/agents-line.ts:1-20](), [src/render/todos-line.ts:1-20](), [src/render/lines/index.ts:1-11]()

---

## Data Flow Through Rendering

The rendering pipeline transforms structured data into ANSI-formatted terminal output through a series of pure function calls.

### End-to-End Data Flow

```mermaid
graph TB
    subgraph "Input: RenderContext"
        Stdin["stdin<br/>(StdinData)"]
        Transcript["transcript<br/>(TranscriptData)"]
        Configs["config counts"]
        Git["gitStatus"]
        UsageData["usageData"]
        MemoryInfo["memoryInfo"]
        Config["config"]
    end
    
    subgraph "Processing: Line Renderers"
        Session["renderSessionLine<br/>Uses: stdin, configs, git, usageData, config"]
        Tools["renderToolsLine<br/>Uses: transcript.tools"]
        Agents["renderAgentsLine<br/>Uses: transcript.agents"]
        Todos["renderTodosLine<br/>Uses: transcript.todos"]
        Identity["renderIdentityLine<br/>Uses: stdin, config"]
        Project["renderProjectLine<br/>Uses: stdin, git, config"]
        AddedDirs["renderAddedDirsLine<br/>Uses: stdin, config"]
        GitFiles["renderGitFilesLine<br/>Uses: git, config"]
        Environment["renderEnvironmentLine<br/>Uses: stdin, config"]
        PromptCache["renderPromptCacheLine<br/>Uses: stdin, config"]
        Usage["renderUsageLine<br/>Uses: usageData, config"]
        Memory["renderMemoryLine<br/>Uses: memoryInfo, config"]
        SessionTokens["renderSessionTokensLine<br/>Uses: stdin, config"]
        Compactions["renderCompactionsLine<br/>Uses: stdin, config"]
        SessionTime["renderSessionTimeLine<br/>Uses: sessionDuration, config"]
        Skills["renderSkillsLine<br/>Uses: transcript.skills"]
        Mcp["renderMcpLine<br/>Uses: transcript.mcp"]
    end
    
    subgraph "Utilities"
        Colors["colors.ts<br/>ANSI escape codes"]
        Terminal["terminal.ts<br/>Width detection"]
        Width["width.ts<br/>Grapheme/CJK width"]
        I18n["i18n/index.ts<br/>Translations"]
    end
    
    subgraph "Output: stdout"
        Line1["[Model] ██░░ 45% | project (branch*)"]
        Line2["◐ Edit: file.ts | ✓ Read ×3"]
        Line3["◐ explore [haiku]: Finding code (2m)"]
        Line4["▸ Fix bug (2/5)"]
    end
    
    Stdin --> Session & Identity & Project & AddedDirs & Environment & PromptCache & SessionTokens & Compactions
    Transcript --> Tools & Agents & Todos & Skills & Mcp
    Configs --> Session
    Git --> Session & Project & GitFiles
    UsageData --> Session & Usage
    MemoryInfo --> Memory
    Config --> Session & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp
    
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| Colors
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| Terminal
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| Width
    Session & Tools & Agents & Todos & Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp -.->|uses| I18n
    
    Session --> Line1
    Tools --> Line2
    Agents --> Line3
    Todos --> Line4
    Identity & Project & AddedDirs & GitFiles & Environment & PromptCache & Usage & Memory & SessionTokens & Compactions & SessionTime & Skills & Mcp --> Line1
```

**Diagram: Data flow from RenderContext through utilities to formatted output**

Sources: [src/render/index.ts:250-320](), [src/render/session-line.ts:1-130](), [src/render/colors.ts:1-20](), [src/render/lines/index.ts:1-11]()

---

## Shared Utilities and Formatting

The rendering system relies on shared utility functions to maintain consistent formatting and avoid code duplication.

### colors.ts Module
The [src/render/colors.ts]() module provides ANSI escape code utilities. It includes threshold-based color coding for context usage:
*   **Healthy**: Green bar and percentage.
*   **Warning**: Yellow bar/percentage (default threshold 70%).
*   **Critical**: Red bar/percentage (default threshold 85%), triggers token breakdown display [tests/render.test.js:132-139]().

### Formatters
*   **Model Names**: `formatModelName` handles model overrides and aliases [src/render/session-line.ts:20]().
*   **Context Bar**: `coloredBar` generates the visual progress bar based on adaptive widths [src/render/session-line.ts:38]().
*   **Git Status**: Renders branch names, dirty indicators, and file stats (modified, added, deleted, untracked) [src/render/session-line.ts:80-116]().

Sources: [src/render/colors.ts:1-100](), [src/render/session-line.ts:19-116](), [src/utils/terminal.ts:38-47]()

---

## Performance and Testing

The rendering system is designed for minimal computational overhead, as it executes frequently during active Claude Code sessions.

### Complexity and Efficiency
*   **Complexity**: Total rendering is $O(n)$, where $n$ is the number of active tools/agents/todos (capped by transcript parsing limits).
*   **Width Calculation**: Cached per render cycle to avoid redundant syscalls to the terminal.
*   **Safe Truncation**: Uses `Intl.Segmenter` to avoid slicing in the middle of multi-byte characters or emoji sequences [src/render/index.ts:31-33](). It also correctly handles CJK ambiguous width characters based on the detected language [src/render/width.ts:9-11]().

### Testing Strategy
The system is verified through:
*   **Width Tests**: Ensuring output wraps or truncates correctly on narrow terminals [tests/render-width.test.js:125-170]().
*   **Breakdown Tests**: Verifying that token breakdowns appear/disappear at correct context thresholds [tests/render.test.js:132-157]().
*   **Layout Tests**: Validating `compact` vs `multi-line` element ordering [tests/render.test.js:52-55]().

Sources: [src/render/index.ts:31-33](), [src/render/width.ts:9-11](), [tests/render-width.test.js:1-100](), [tests/render.test.js:132-157]()

---

