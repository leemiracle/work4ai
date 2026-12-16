<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 4 Provider Plugin System · fetched 2026-11-19 -->

# Provider Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/providers/devin.png](assets/providers/devin.png)
- [docs/providers/README.md](docs/providers/README.md)
- [docs/providers/devin.md](docs/providers/devin.md)
- [mac/Sources/CodeBurnMenubar/Views/AgentTabStrip.swift](mac/Sources/CodeBurnMenubar/Views/AgentTabStrip.swift)
- [mac/Tests/CodeBurnMenubarTests/CLIDevinConfigTests.swift](mac/Tests/CodeBurnMenubarTests/CLIDevinConfigTests.swift)
- [src/model-efficiency.ts](src/model-efficiency.ts)
- [src/models.ts](src/models.ts)
- [src/providers/codebuff.ts](src/providers/codebuff.ts)
- [src/providers/devin.ts](src/providers/devin.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [tests/cli-devin-model-variants.test.ts](tests/cli-devin-model-variants.test.ts)
- [tests/model-efficiency.test.ts](tests/model-efficiency.test.ts)
- [tests/models.test.ts](tests/models.test.ts)
- [tests/provider-probe-roots-tier2.test.ts](tests/provider-probe-roots-tier2.test.ts)
- [tests/provider-registry.test.ts](tests/provider-registry.test.ts)
- [tests/providers/codebuff.test.ts](tests/providers/codebuff.test.ts)
- [tests/providers/devin.test.ts](tests/providers/devin.test.ts)

</details>



CodeBurn utilizes a modular **Provider Plugin System** to ingest session data from various AI coding tools. Because each tool (e.g., Claude Code, Cursor, GitHub Copilot) stores its history in different formats—ranging from JSONL logs to SQLite databases—the system abstracts these differences behind a unified `Provider` interface [src/providers/types.ts:32-39]().

## The Provider Interface

Every supported AI tool is implemented as a `Provider` object defined in `src/providers/types.ts`. This interface ensures that the core aggregation engine can interact with disparate data sources using a consistent set of methods for discovery and parsing.

| Property / Method | Description |
|:---|:---|
| `name` | Internal unique identifier (e.g., `claude`, `cursor`) [src/providers/types.ts:33](). |
| `discoverSessions()` | Scans the local filesystem for session files or database entries [src/providers/types.ts:37](). |
| `createSessionParser()` | Returns a `SessionParser` capable of yielding `ParsedProviderCall` objects [src/providers/types.ts:38](). |
| `modelDisplayName()` | Normalizes raw model strings into human-readable versions (e.g., `gpt-4o` → `GPT-4o`) [src/providers/types.ts:35](). |
| `toolDisplayName()` | Maps provider-specific tool names to canonical CodeBurn names (e.g., `exec_command` → `Bash`) [src/providers/types.ts:36](). |

**Diagram: Ingestion Pipeline Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["~/.claude/projects/*.jsonl"]
        A2["state.vscdb (SQLite)"]
        A3["~/.gemini/antigravity/conversations/*.pb"]
    end

    subgraph "CodeEntitySpace"
        B1["claude (src/providers/claude.ts)"]
        B2["cursor (src/providers/cursor.ts)"]
        B3["antigravity (src/providers/antigravity.ts)"]
        
        REG["getAllProviders (src/providers/index.ts)"]
        DISC["discoverAllSessions (src/providers/index.ts)"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3

    B1 & B2 & B3 --> REG
    REG --> DISC
    
    DISC -->|Yields| PSC["ParsedProviderCall (src/providers/types.ts)"]
    
    style PSC stroke-width:2px
```
Sources: [src/providers/types.ts:11-39](), [src/providers/index.ts:1-224]()

## Provider Registry and Lazy Loading

To maintain a fast startup time and handle optional dependencies (such as native database bindings), CodeBurn uses a registry in `src/providers/index.ts` that distinguishes between core synchronously loaded providers and lazy-loaded providers [src/providers/index.ts:1-224]().

* **Core Providers**: Synchronously imported and always available, including `claude`, `codex`, `copilot`, `gemini`, `hermes`, `kiloCode`, `kiro`, `pi`, `qwen`, and `rooCode` [src/providers/index.ts:1-30]().
* **Lazy-Loaded Providers**: Loaded asynchronously on demand or during full discovery passes, including `antigravity`, `cursor`, `opencode`, `cursor-agent`, `warp`, `forge`, `goose`, `crush`, `vercel-gateway`, `zcode`, and `zed` [src/providers/index.ts:37-200]().

Discovery execution is protected by `safeDiscoverSessions` [tests/provider-registry.test.ts:132-144](), which isolates parsing errors or missing filesystem handles per provider so that a single corrupted log file does not crash the entire telemetry ingestion pipeline.

Sources: [src/providers/index.ts:1-224](), [tests/provider-registry.test.ts:1-144]()

## Normalization Logic

Providers are responsible for translating vendor-specific identifiers into canonical representations. For example, raw tool executions and model strings are normalized via `toolDisplayName()` and `modelDisplayName()` [src/providers/types.ts:34-36]().

**Diagram: Normalization Logic Mapping**
```mermaid
graph LR
    subgraph "RawProviderData"
        R1["exec_command (Codex)"]
        R2["bash (OpenCode)"]
        R3["claude-opus-4-6-20260205"]
    end

    subgraph "CodeEntitySpace"
        T1["toolDisplayName (src/providers/types.ts)"]
        M1["modelDisplayName (src/providers/types.ts)"]
    end

    R1 --> T1 --> OUT1["Bash"]
    R2 --> T1 --> OUT1
    R3 --> M1 --> OUT2["Opus 4.6"]
```
Sources: [src/providers/types.ts:32-39](), [tests/provider-registry.test.ts:1-122]()

## Provider Catalog and Documentation

Detailed integration specifications, storage layouts, caching behaviors, and known edge cases for individual providers are cataloged in `docs/providers/README.md` [docs/providers/README.md:1-59](). 

For deep technical dives into specific provider architectures, see the child pages:

* **[Claude and Codex Providers](#4.1)** — Claude JSONL discovery/config directories, Codex rollout parsing, codex-cache incremental resume, codex-throughput active duration, and launcher homes.
* **[SQLite-Backed Providers (Cursor, OpenCode, Kiro, Cline family)](#4.2)** — sqlite.ts driver shim, cursor/cursor-agent + cursor-cache, opencode, kiro, vscode-cline-parser, kilo-code, roo-code, and warp.
* **[Other Providers (Copilot, Gemini, Antigravity, Grok, Zed, and more)](#4.3)** — Copilot OTEL, Gemini, Antigravity + statusline, Pi/OMP, Hermes, Goose, Qwen, Droid, Devin, Codebuff, Zed, Vercel Gateway, Kimi/KimiCode, DSH, Mistral Vibe, Lingtai, and Crush.
* **[Provider Quota and Subscription Clients](#4.4)** — src/quota/: types, registry, per-provider clients (codex, claude, cursor, grok, zai, clinepass, antigravity), credential security, and token refresh logic.

Sources: [docs/providers/README.md:1-78]()

---

