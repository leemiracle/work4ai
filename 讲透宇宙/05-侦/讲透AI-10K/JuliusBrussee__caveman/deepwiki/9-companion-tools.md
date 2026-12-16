<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 9 Companion Tools · fetched 2026-11-19 -->

# Companion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/cmd/caveman-browse/main.go](browse/cmd/caveman-browse/main.go)
- [browse/cmd/caveman-browse/main_test.go](browse/cmd/caveman-browse/main_test.go)
- [browse/cmd/caveman-browse/version_test.go](browse/cmd/caveman-browse/version_test.go)
- [docs/technical/local-tools.md](docs/technical/local-tools.md)
- [engine/ccr/retry_busy_test.go](engine/ccr/retry_busy_test.go)
- [engine/cmd/caveman-engine/main.go](engine/cmd/caveman-engine/main.go)
- [engine/cmd/caveman-engine/version_test.go](engine/cmd/caveman-engine/version_test.go)
- [mem/CLAUDE.md](mem/CLAUDE.md)
- [mem/README.md](mem/README.md)
- [mem/cmd/cavemem/main.go](mem/cmd/cavemem/main.go)
- [mem/cmd/cavemem/main_test.go](mem/cmd/cavemem/main_test.go)
- [mem/cmd/cavemem/version_test.go](mem/cmd/cavemem/version_test.go)
- [mem/js/index.mjs](mem/js/index.mjs)
- [mem/js/tests/client.test.mjs](mem/js/tests/client.test.mjs)
- [mem/py/cavemem.py](mem/py/cavemem.py)
- [mem/py/tests/test_cavemem.py](mem/py/tests/test_cavemem.py)
- [packages/cli/tests/mem.runtime.mjs](packages/cli/tests/mem.runtime.mjs)
- [shrink/cmd/caveman-shrink/main.go](shrink/cmd/caveman-shrink/main.go)
- [shrink/cmd/caveman-shrink/version_test.go](shrink/cmd/caveman-shrink/version_test.go)

</details>



The caveman ecosystem extends beyond core prompt compression and proxies into a suite of standalone companion tools designed to optimize agentic workflows. These tools handle specialized tasks such as durable memory management, high-density browser interaction via Chrome CDP, tool catalog compression, browser-based directive injection, and multi-agent orchestration via subagents.

This is a parent page providing a high-level architectural overview. For deep technical specifications, implementation details, and edge cases, consult the linked child pages.

## cavemem & caveman-browse

`cavemem` and `caveman-browse` provide the durable persistence and high-density perceptual "senses" for caveman agents. `mem/` implements a local SQLite-backed BM25 memory store with a Go CLI, Go core (`mem/store.go`), thin TypeScript (`mem/js/index.mjs`) and Python (`mem/py/cavemem.py`) clients, and a Model Context Protocol (MCP) server mode [`mem/cmd/cavemem/main.go:1-16`]. It guarantees byte-safe writes, bounded token recall budgets, and supersession history tracking [`mem/CLAUDE.md:28-34`].

`browse/` implements the Chrome DevTools Protocol (CDP) MCP server (`browse/cmd/caveman-browse/main.go`), capturing accessibility trees, compressing them, and storing exact sources in the Content-Addressed Recovery (CCR) store (`engine/ccr/`) to enable precise element interaction (`browser_snapshot`, `act`, `eval`, `recover`) without overwhelming agent context windows [`docs/technical/local-tools.md:65-88`].

For details, see [cavemem & caveman-browse](#9.1).

Sources: `mem/cmd/cavemem/main.go:1-16`, `mem/js/index.mjs:1-5`, `browse/cmd/caveman-browse/main.go:21-72`, `docs/technical/local-tools.md:30-88`

## Browser Extension

The browser extension (`extension/`) brings caveman prompt compression and directive injection directly to web-based LLM interfaces including ChatGPT, Claude.ai, and Gemini. It ships with cross-platform manifests for Chromium and Firefox (`extension/firefox/manifest.json`), content scripts that inject optimization directives into outgoing DOM nodes, a popup intensity picker, and packaging validation harnesses (`extension/scripts/build-extension-zip.mjs`, `extension/scripts/verify-extension-stage.mjs`).

For details, see [Browser Extension](#9.2).

Sources: `extension/firefox/manifest.json:1-40`, `extension/scripts/verify-extension-stage.mjs:5-22`

## Cavecrew Subagents & Delegation

The subagent and delegation subsystem (`skills/cavecrew`, `agents/delegate/`, and the subagent-tax profiler) orchestrates multi-agent workflows. It defines specialized roles such as investigators, builders, and reviewers via the `skills/cavecrew` orchestration skill and the `cavecrew-model-overrides` hook. The FastContext explorer and subagent-tax profiler offload heavy repository exploration tasks from primary reasoning models to smaller, faster subagents (e.g., Claude Haiku) while monitoring token overhead.

For details, see [Cavecrew Subagents & Delegation](#9.3).

Sources: `skills/cavecrew/SKILL.md:1-25`, `agents/delegate/`

## caveman-compress Skill

The `caveman-compress` skill provides a Python-based memory-file compression pipeline (`detect.py`, `compress.py`, `validate.py`, `cli.py`) designed to safely compact context files and documentation. It implements file locking, out-of-tree backups, sensitive-path denylists, and targeted-fix retries adhering to a strict security threat model.

For details, see [caveman-compress Skill](#9.4).

Sources: `skills/generated/`

---

## Architectural Mapping: Natural Language to Code Entity Space

The following diagram maps high-level user and agent intents in Natural Language Space to their concrete implementations and entrypoints in Code Entity Space across the companion tool ecosystem.

**Companion Tool Entity Bridge**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [UserRememberFact]
        [WebBrowserQuery]
        [ToolCatalogMinification]
        [SubagentExploration]
    end

    subgraph "ToolLayer"
        [cavemem_CLI_Or_MCP]
        [caveman_browse_CDP]
        [caveman_shrink_Engine]
        [ExplorerAgent_Or_Profiler]
    end

    subgraph "CodeEntitySpace"
        [mem_Store_Remember_Recall]
        [browse_NewCDPDriver_Session]
        [shrink_Compressor_Catalog]
        [skills_cavecrew_Delegate]
    end

    [UserRememberFact] --> [cavemem_CLI_Or_MCP]
    [cavemem_CLI_Or_MCP] --> [mem_Store_Remember_Recall]
    
    [WebBrowserQuery] --> [caveman_browse_CDP]
    [caveman_browse_CDP] --> [browse_NewCDPDriver_Session]
    
    [ToolCatalogMinification] --> [caveman_shrink_Engine]
    [caveman_shrink_Engine] --> [shrink_Compressor_Catalog]
    
    [SubagentExploration] --> [ExplorerAgent_Or_Profiler]
    [ExplorerAgent_Or_Profiler] --> [skills_cavecrew_Delegate]
```
Sources: `mem/cmd/cavemem/main.go:90-114`, `browse/cmd/caveman-browse/main.go:51-72`, `shrink/cmd/caveman-shrink/main.go`, `skills/cavecrew/SKILL.md`

## Companion Tool Summary Table

| Tool | Category | Primary Function | Primary Code Entrypoint |
| :--- | :--- | :--- | :--- |
| `cavemem` | Persistence | Durable BM25 agent memory & MCP server | `mem/cmd/cavemem/main.go` [mem/cmd/cavemem/main.go:1-16]() |
| `caveman-browse` | Connectivity | CDP browser MCP with a11y tree compression | `browse/cmd/caveman-browse/main.go` [browse/cmd/caveman-browse/main.go:27-72]() |
| `caveman-shrink` | Optimization | Tool catalog & output structure compressor | `shrink/cmd/caveman-shrink/main.go` [docs/technical/local-tools.md:109-124]() |
| Browser Extension | UI / Injection | Directive injection for web LLMs | `extension/firefox/manifest.json` [extension/firefox/manifest.json:35-38]() |
| Cavecrew / Profiler | Orchestration | Subagent task delegation & tax analysis | `skills/cavecrew/` [agents/delegate/] |

**Subagent Token Accounting Flow**
```mermaid
sequenceDiagram
    participant PrimaryAgent as "Claude Code / Codex"
    participant Profiler as "Subagent-Tax Profiler"
    participant Subagent as "FastContext Explorer"

    PrimaryAgent->>Profiler: "Initiate Exploration Task"
    Profiler->>Subagent: "Delegate via agents/delegate/"
    Subagent-->>Profiler: "Return Compact path:line coordinates"
    Profiler->>PrimaryAgent: "Report Token Tax & Savings Delta"
```
Sources: `agents/delegate/`, `skills/cavecrew/SKILL.md`

---

