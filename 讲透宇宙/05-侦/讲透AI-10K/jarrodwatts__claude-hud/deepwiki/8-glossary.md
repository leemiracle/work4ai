<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [commands/configure.md](commands/configure.md)
- [dist/config.d.ts](dist/config.d.ts)
- [dist/config.d.ts.map](dist/config.d.ts.map)
- [dist/config.js](dist/config.js)
- [dist/config.js.map](dist/config.js.map)
- [src/config.ts](src/config.ts)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/config.test.js](tests/config.test.js)
- [tests/core.test.js](tests/core.test.js)
- [tests/render.test.js](tests/render.test.js)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the `claude-hud` project.

## Core Concepts

### RenderContext
The `RenderContext` is the central data structure that aggregates all information required to render the HUD. It is passed to every line renderer and contains data from stdin, parsed transcripts, git status, and user configuration.

*   **Implementation**: Defined as an interface in `src/types.ts`.
*   **Data Flow**: The `RenderContext` is populated in `src/index.ts` by calling various data gatherers (e.g., `parseTranscript`, `getUsageFromStdin`, `countConfigs`) and then passed to the `render` function.
*   **Key Fields**:
    *   `stdin`: Raw and parsed data from Claude Code's stdin.
    *   `transcript`: Data extracted from the `.jsonl` session transcript.
    *   `config`: The merged `HudConfig` object.

**Sources**: [src/types.ts:1-1]() | [tests/render.test.js:46-90]()

### Autocompact Buffer
A safety margin applied to the context window percentage. Claude Code periodically "compacts" the conversation to stay within token limits. The HUD calculates a "buffered" percentage to warn users before they hit the limit, rather than just showing the current raw usage.

*   **Logic**: It scales a buffer based on raw usage. If usage is below 5%, no buffer is applied. As usage approaches 50%, it scales up to a full buffer (calculated as 16.5% of the total window by default). [tests/core.test.js:66-81]()
*   **Functions**: `getBufferedPercent` and `getContextPercent` in `src/stdin.js`. [tests/core.test.js:43-47]()
*   **Configuration**: Can be toggled via `display.autocompactBuffer` in `HudConfig`. [src/config.ts:114]()

**Sources**: [src/config.ts:114]() | [tests/core.test.js:43-47]() | [tests/core.test.js:66-81]()

### Transcript Parsing
The process of reading the Claude Code session transcript (a `.jsonl` file) to extract real-time activity like tool usage, subagent status, and todo progress.

*   **Implementation**: `src/transcript.ts`. [src/transcript.ts:1-1]()
*   **Caching**: To ensure the HUD updates every ~300ms without lag, the parser uses a JSON cache located in the `transcript-cache` directory. It only re-parses the file if the `mtimeMs` or `size` of the transcript has changed. [src/transcript.ts:126-131]()
*   **Entities**:
    *   `ToolEntry`: Represents a tool call (e.g., `ls`, `grep`). [src/types.ts:68-75]()
    *   `AgentEntry`: Represents a subagent (e.g., `explorer`, `researcher`). [src/types.ts:77-86]()
    *   `TodoItem`: Represents a task parsed from the transcript. [src/types.ts:88-91]()

**Sources**: [src/transcript.ts:1-1]() | [src/transcript.ts:126-131]() | [src/types.ts:68-75]() | [src/types.ts:77-86]() | [src/types.ts:88-91]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HUD Element** | A distinct piece of information displayed in the HUD, such as `project`, `context`, `usage`, `tools`, `agents`, etc. | [src/config.ts:55-68]() |
| **Merge Group** | A configuration option that allows multiple HUD elements to be displayed on the same line in `expanded` layout, saving vertical space. | [src/config.ts:144-146]() |
| **Prompt-Cache Clock** | A visual indicator in the HUD showing the remaining time until the current prompt cache expires, based on the detected TTL from the transcript. | [src/types.ts:173-177]() |
| **Ultracode** | A special mode of operation for Claude Code, indicating a higher reasoning effort level. The HUD can detect and display when Ultracode is active. | [src/types.ts:191-192]() |
| **Sidechain** | Refers to subagent conversations that are interleaved into the main session's transcript but belong to a separate conversation with its own prompt cache. | [src/transcript.ts:30-33]() |
| **Scoped Windows** | Model-specific weekly usage quotas (e.g., for Fable models) reported by Claude Code, distinct from the general 5-hour and 7-day rate limits. | [src/types.ts:99-108]() |
| **Ghost Install** | A scenario where the plugin is installed but not properly wired into the statusline, resulting in no visible HUD. This is typically resolved by running `/claude-hud:setup`. | [README.md:61-65]() |
| **MCP** | Model Context Protocol. The HUD counts active MCP servers connected to the session. | [src/transcript.ts:134]() |
| **JSONL** | JSON Lines. The format used by Claude Code for session transcripts. | [src/transcript.ts:33]() |
| **Statusline API** | The native Claude Code interface that `claude-hud` hooks into to display output. | [README.md:113-116]() |
| **Prompt Cache** | Tokens that are cached by the provider to reduce latency and cost. | [src/config.ts:105-106]() |
| **Effort Level** | A feature in some models (like Claude 3.7 Sonnet) indicating reasoning depth. | [src/config.ts:40-41]() |

---

## System Architecture Diagrams

### Data Entity Mapping
This diagram bridges the gap between natural language concepts and the specific TypeScript entities used in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Context Usage"]
        B["Active Tools"]
        C["Subagents"]
        D["Git Status"]
        E["Prompt Cache TTL"]
        F["Model-scoped Usage Windows"]
        G["Ultracode Status"]
    end

    subgraph "Code Entity Space"
        A1["getContextPercent() / getBufferedPercent()"]
        B1["ToolEntry (src/types.ts)"]
        C1["AgentEntry (src/types.ts)"]
        D1["GitStatus (src/types.ts)"]
        E1["promptCacheTtlSeconds (src/types.ts)"]
        F1["ScopedUsageWindow[] (src/types.ts)"]
        G1["ultracodeActive (src/types.ts)"]

        A2["src/stdin.js"]
        B2["src/transcript.ts"]
        C2["src/transcript.ts"]
        D2["src/git.ts"]
        E2["src/transcript.ts"]
        F2["src/stdin.js"]
        G2["src/transcript.ts"]
    end

    A --- A1
    A1 -.-> A2
    B --- B1
    B1 -.-> B2
    C --- C1
    C1 -.-> C2
    D --- D1
    D1 -.-> D2
    E --- E1
    E1 -.-> E2
    F --- F1
    F1 -.-> F2
    G --- G1
    G1 -.-> G2
```
**Sources**: [src/stdin.js:10-20]() | [src/types.ts:68-75]() | [src/types.ts:77-86]() | [src/types.ts:2-2]() | [src/types.ts:173-177]() | [src/types.ts:99-108]() | [src/types.ts:191-192]() | [src/transcript.ts:1-1]()

### Rendering Pipeline
The flow of data from raw inputs to the final ANSI-formatted string displayed in the terminal.

```mermaid
sequenceDiagram
    participant CC as "Claude Code"
    participant S as "Stdin Stream"
    participant T as "Transcript File (.jsonl)"
    participant CR as "Config Reader (src/config.ts)"
    participant TR as "Transcript Parser (src/transcript.ts)"
    participant GR as "Git Runner (src/git.ts)"
    participant RC as "RenderContext (src/types.ts)"
    participant R as "Renderer (src/render/index.ts)"
    participant O as "Stdout (Terminal)"

    CC -->> S: JSON data (model, context, usage)
    CC -->> T: JSONL data (tools, agents, todos, events)
    S -->> RC: StdinData
    T -->> TR: Read & Parse
    TR -->> RC: TranscriptData
    CR -->> RC: HudConfig
    GR -->> RC: GitStatus

    RC -->> R: RenderContext object
    R -->> R: renderSessionLine()
    R -->> R: renderToolsLine()
    R -->> R: renderAgentsLine()
    R -->> R: renderTodosLine()
    R -->> O: ANSI-formatted HUD lines
```
**Sources**: [README.md:113-116]() | [tests/render.test.js:46-90]() | [src/render/session-line.ts:1-1]() | [src/config.ts:1-1]() | [src/transcript.ts:1-1]() | [src/types.ts:1-1]()

---

## Configuration & Layout Terms

### Compact vs. Expanded Layout
*   **Compact**: A single-line HUD representation, primarily rendered via `renderSessionLine`. It packs model, context bar, project path, and usage into one line. [src/config.ts:15]()
*   **Expanded**: A multi-line representation where different elements (tools, agents, todos) occupy their own lines. The order is determined by `elementOrder` in the config. [src/config.ts:15]()

**Sources**: [src/config.ts:15]() | [README.md:96-102]() | [README.md:165-166]()

### Merge Groups
In `expanded` mode, certain elements can be grouped together on a single line to save vertical space. By default, `context` and `usage` are merged.

*   **Config**: `display.mergeGroups`. [src/config.ts:212]()
*   **Default**: `[['context', 'usage']]`. [src/config.ts:27-29]()

**Sources**: [src/config.ts:27-29]() | [src/config.ts:212]()