<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Web and Search Tools · fetched 2026-11-19 -->

# Web and Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-dream-memory-consolidation.md](system-prompts/agent-prompt-dream-memory-consolidation.md)
- [system-prompts/agent-prompt-webfetch-summarizer.md](system-prompts/agent-prompt-webfetch-summarizer.md)
- [system-prompts/system-prompt-learning-mode.md](system-prompts/system-prompt-learning-mode.md)
- [system-prompts/system-reminder-plan-mode-is-active.md](system-prompts/system-reminder-plan-mode-is-active.md)
- [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md](system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md)
- [system-prompts/tool-description-exitplanmode.md](system-prompts/tool-description-exitplanmode.md)
- [system-prompts/tool-description-grep.md](system-prompts/tool-description-grep.md)
- [system-prompts/tool-description-webfetch.md](system-prompts/tool-description-webfetch.md)
- [system-prompts/tool-description-websearch.md](system-prompts/tool-description-websearch.md)

</details>



## Purpose and Scope

This page documents the tools and specialized agents that enable Claude Code to navigate both the local codebase and the external web. These tools are divided into two categories: **Codebase Search Tools** (`Grep`, `Glob`) for local exploration, and **Web Integration Tools** (`WebSearch`, `WebFetch`) for accessing real-time information beyond the model's knowledge cutoff.

## Codebase Search Tools

Claude Code uses specialized tools for exploring local files, optimized for performance and correct permission handling.

### Grep Tool
The `Grep` tool is the primary mechanism for content-based search within the codebase. It is built on `ripgrep` but includes specific optimizations and safety constraints.

*   **Implementation Details**: It supports full regex syntax and multiline matching (when `multiline: true` is passed).
*   **Usage Policy**: Agents are strictly instructed to use the `Grep` tool instead of invoking `grep` or `rg` via the `Bash` tool to ensure proper access controls.
*   **Output Modes**: Supports `content` (matching lines), `files_with_matches` (paths only), and `count`.

**Sources:** [system-prompts/tool-description-grep.md:11-21]()

### Glob Tool
While `Grep` searches content, the `Glob` tool (often used in conjunction with `ls`) is used for filename-based discovery. In the context of memory consolidation, agents use `ls -R` and glob patterns to orient themselves within the `memory/` and `logs/` directories.

**Sources:** [system-prompts/agent-prompt-dream-memory-consolidation.md:32-35]()

## Web Integration Tools

The web ecosystem allows Claude Code to fetch real-time data, documentation, and current events.

### WebSearch Tool
`WebSearch` enables query-based information retrieval. It is restricted to users in the United States and supports domain filtering (including/blocking specific sites).

*   **Temporal Context**: The tool uses the `${CURRENT_MONTH_YEAR}` variable to ensure queries for "latest" information use the correct year.
*   **Mandatory Attribution**: A strict system requirement forces the agent to include a "Sources:" section with markdown hyperlinks for every response utilizing search results.

**Sources:** [system-prompts/tool-description-websearch.md:9-34]()

### WebFetch Tool
`WebFetch` retrieves content from a specific URL. It converts HTML to Markdown and includes a 15-minute self-cleaning cache.

*   **Redirect Handling**: If a URL redirects to a different host, the tool informs the agent and provides the new URL, requiring a second explicit `WebFetch` call.
*   **GitHub Preference**: For GitHub-specific URLs, agents are instructed to prefer the `gh` CLI via the `Bash` tool (e.g., `gh pr view`) over `WebFetch`.

**Sources:** [system-prompts/tool-description-webfetch.md:7-24]()

## WebFetch Summarizer Agent

When `WebFetch` retrieves content that is too large for the main model's context or exceeds output limits, the `WebFetch summarizer` agent is invoked to condense the information.

### Summarization Logic Flow
The summarizer behaves differently based on whether the domain is "trusted" (e.g., official documentation).

| Domain Type | Summarization Strategy |
| :--- | :--- |
| **Trusted** | Provides concise response with code examples and documentation excerpts. |
| **Untrusted** | Enforces strict 125-character maximum for quotes; requires paraphrasing for all non-quoted text. |

**Sources:** [system-prompts/agent-prompt-webfetch-summarizer.md:10-22]()

### Data Flow: Web to Code Entity Space

The following diagram bridges the Natural Language search request to the specific code entities and agents that process the data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find latest React docs'"]
        FetchQuery["'Read this URL...'"]
    end

    subgraph "Code Entity Space: Tools"
        WS_Tool["WebSearch Tool<br/>(tool-description-websearch.md)"]
        WF_Tool["WebFetch Tool<br/>(tool-description-webfetch.md)"]
        Grep_Tool["Grep Tool<br/>(tool-description-grep.md)"]
    end

    subgraph "Code Entity Space: Agents"
        Summarizer["WebFetch Summarizer Agent<br/>(agent-prompt-webfetch-summarizer.md)"]
        DreamAgent["Dream Agent<br/>(agent-prompt-dream-memory-consolidation.md)"]
    end

    UserQuery --> WS_Tool
    FetchQuery --> WF_Tool
    
    WF_Tool -->|"HTML to Markdown"| ContentProcessing{"Content Size?"}
    ContentProcessing -->|"> Limit"| Summarizer
    ContentProcessing -->|"< Limit"| MainModel["Main Coordinator"]

    Summarizer -->|"Concise Markdown"| MainModel
    
    WS_Tool -->|"Sources: [Title](URL)"| MainModel

    MainModel -->|"Persist Facts"| DreamAgent
    DreamAgent -->|"grep -rn"| Grep_Tool
```
**Sources:** [system-prompts/tool-description-websearch.md:16-26](), [system-prompts/tool-description-webfetch.md:7-12](), [system-prompts/agent-prompt-webfetch-summarizer.md:18-22](), [system-prompts/agent-prompt-dream-memory-consolidation.md:43-44]()

## Search Strategies and Caching

### Local Search Strategy (Grep)
For complex codebase exploration, agents are steered toward using the `Agent` tool (if available) to conduct multi-round searches. This is particularly useful for resolving cross-file dependencies or finding architectural patterns.

**Sources:** [system-prompts/tool-description-grep.md:18-19]()

### Memory Search (Dream Agent)
The `Dream` agent uses a specific `grep` strategy to gather signal from session transcripts without reading entire large JSONL files.

```mermaid
sequenceDiagram
    participant D as Dream Agent
    participant G as Grep Tool
    participant T as Transcripts (.jsonl)

    D->>G: grep -rn "term" --include="*.jsonl"
    G->>T: Scan file lines
    T-->>G: Return matching lines
    G-->>D: Return tail -50 matches
    Note over D: Synthesize into memory files
```
**Sources:** [system-prompts/agent-prompt-dream-memory-consolidation.md:43-46]()

### Web Caching and Safety
*   **WebFetch Cache**: Results are cached for 15 minutes to prevent redundant network calls.
*   **Bash Tool Safety**: The `Bash` tool is restricted from running interactive `git` commands (`-i`) or destructive commands (`push --force`) during web-related workflows (like PR creation) unless explicitly requested.

**Sources:** [system-prompts/tool-description-webfetch.md:21](), [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:19-34]()

## Summary Table

| Tool/Agent | File Path | Key Function |
| :--- | :--- | :--- |
| `WebSearch` | `tool-description-websearch.md` | External search with mandatory "Sources" attribution. |
| `WebFetch` | `tool-description-webfetch.md` | URL content retrieval with HTML-to-Markdown conversion. |
| `Grep` | `tool-description-grep.md` | Regex-based local file search using `ripgrep`. |
| `Summarizer` | `agent-prompt-webfetch-summarizer.md` | Condenses large web content for the main agent. |
| `Dream` | `agent-prompt-dream-memory-consolidation.md` | Uses `grep` to synthesize session logs into durable memory. |

**Sources:** [system-prompts/tool-description-websearch.md:1-5](), [system-prompts/tool-description-webfetch.md:1-5](), [system-prompts/tool-description-grep.md:1-6](), [system-prompts/agent-prompt-webfetch-summarizer.md:1-5](), [system-prompts/agent-prompt-dream-memory-consolidation.md:1-5]()

---

