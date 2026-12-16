<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · extra page Claude Code, Codex and OpenCode Plugins · fetched 2026-11-19 -->

# Claude Code, Codex and OpenCode Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hindsight-docs/src/pages/changelog/integrations/claude-code.md](hindsight-docs/src/pages/changelog/integrations/claude-code.md)
- [hindsight-docs/src/pages/changelog/integrations/opencode.md](hindsight-docs/src/pages/changelog/integrations/opencode.md)
- [skills/hindsight-docs/references/changelog/integrations/claude-code.md](skills/hindsight-docs/references/changelog/integrations/claude-code.md)
- [skills/hindsight-docs/references/changelog/integrations/opencode.md](skills/hindsight-docs/references/changelog/integrations/opencode.md)

</details>



## Purpose and Scope

This page documents three standalone Hindsight integrations for coding-agent harnesses: the Claude Code plugin (`hindsight-memory`), Codex hooks and configuration settings, and the OpenCode npm plugin (`@vectorize-io/opencode-hindsight`). It provides full technical detail on how each harness integrates session lifecycles, prompt interception, transcript retention, knowledge tools, and configuration loading with the Hindsight core engine. [hindsight-integrations/claude-code/README.md:1-3]() [hindsight-integrations/codex/settings.json:1-53]() [hindsight-integrations/opencode/package.json:1-55]()

Sources: `hindsight-integrations/claude-code/README.md`, `hindsight-integrations/codex/settings.json`, `hindsight-integrations/opencode/package.json`

---

## 1. Claude Code Integration & Plugin Architecture

The Claude Code integration is distributed as the `hindsight-memory` plugin. Its implementation integrates hook scripts for session lifecycle events, an MCP stdio server (`mcp_server.py`) for agent knowledge tools, and a skill (`create-agent`) for bootstrapping memory-enabled subagents. [hindsight-integrations/claude-code/.claude-plugin/plugin.json:1-8]() [hindsight-integrations/claude-code/README.md:80-103]()

### Plugin Manifest and Configuration Layering

The plugin manifest (`plugin.json`) registers the plugin as `hindsight-memory`, specifying version `0.7.6` and outlining automatic recall, transcript retention, and knowledge page capabilities. [hindsight-integrations/claude-code/.claude-plugin/plugin.json:1-8]()

Configuration resolution is handled in `scripts/lib/config.py`, merging settings across four hierarchical layers: built-in defaults, plugin-level `settings.json`, user configuration in `~/.hindsight/claude-code.json`, and environment variable overrides. Environment values undergo automated type casting, with JSON parsing for list/dictionary types and a comma-separated fallback for lists. [hindsight-integrations/claude-code/scripts/lib/config.py:11-67]() [hindsight-integrations/claude-code/scripts/lib/config.py:69-120]() [hindsight-integrations/claude-code/scripts/lib/config.py:123-168]()

| Configuration Layer | Implementation File & Role |
|---|---|
| Built-in Defaults | `hindsight-integrations/claude-code/scripts/lib/config.py:11-67` — Defines baseline recall, retention, connection, bank, and LLM parameters. |
| Plugin `settings.json` | `hindsight-integrations/claude-code/scripts/lib/config.py:135-155` — Bundled plugin overrides. |
| User Config (`~/.hindsight/claude-code.json`) | `hindsight-integrations/claude-code/scripts/lib/config.py:135-158` — User-specific settings outside the plugin directory. |
| Environment Overrides | `hindsight-integrations/claude-code/scripts/lib/config.py:69-96` — Typed overrides like `HINDSIGHT_API_URL`, `HINDSIGHT_BANK_ID`, `HINDSIGHT_AUTO_RECALL`, and `HINDSIGHT_RETAIN_MODE`. |

Sources: `hindsight-integrations/claude-code/.claude-plugin/plugin.json`, `hindsight-integrations/claude-code/scripts/lib/config.py`

### Hook Execution Flow

Claude Code lifecycle events invoke standalone Python scripts: `SessionStart` triggers `session_start.py`, `UserPromptSubmit` triggers `recall.py`, `Stop` triggers `retain.py`, and `SessionEnd` triggers `session_end.py`. The recall hook injects retrieved memory context into `hookSpecificOutput.additionalContext`, while retention parses transcript files and transmits them to Hindsight. [hindsight-integrations/claude-code/README.md:80-90]() [hindsight-integrations/claude-code/README.md:105-122]()

The retention entry point (`retain.py`) reads hook JSON payloads from standard input, parses transcript files using `read_transcript`, applies retention planning, resolves the API endpoint and memory bank, and submits the formatted payload. It implements graceful exit handling, returning success even on transmission errors. [hindsight-integrations/claude-code/scripts/retain.py:1-18]() The transcript reader supports both Claude Code's nested JSONL message structures and flat formats used in test suites. [hindsight-integrations/claude-code/scripts/retain.py:38-73]()

Title: Claude Code Hook Execution Flow
```mermaid
flowchart TD
    A["ClaudeCodeUserPromptSubmit"] --> B["scripts/recall.py"]
    B --> C["HindsightRecallAPI"]
    C --> D["hookSpecificOutput.additionalContext"]
    D --> E["ClaudeCodePromptContext"]
    F["ClaudeCodeStop"] --> G["scripts/retain.py"]
    G --> H["read_transcript"]
    H --> I["plan_retention"]
    I --> J["prepare_retention_transcript"]
    J --> K["HindsightRetainAPI"]
    L["ClaudeCodeSessionStart"] --> M["scripts/session_start.py"]
    N["ClaudeCodeSessionEnd"] --> O["scripts/session_end.py"]
    M --> P["lib/daemon.py"]
    O --> P
```

Sources: `hindsight-integrations/claude-code/README.md`, `hindsight-integrations/claude-code/scripts/retain.py`

### Retention Planning and Session State

`run_retain` in `scripts/retain.py` evaluates execution conditions, exiting early if `autoRetain` is disabled or transcript message collections are empty. In turn-interval mode, it tracks turn counters and skips execution until the threshold (`retainEveryNTurns`) is reached, unless overridden. Chunked mode applies sliding windows defined by `retainEveryNTurns` and `retainOverlapTurns`, whereas full-session mode invokes `plan_retention` to identify un-retained suffixes and handle transcript compaction events. [hindsight-integrations/claude-code/scripts/retain.py:76-109]() [hindsight-integrations/claude-code/scripts/retain.py:111-146]()

Prior to submission, `prepare_retention_transcript` formats selected messages, roles, and tool-call configurations into document payloads. Session-based document identifiers are assigned to initial full-session chunks with suffix increments for subsequent parts, while chunked mode uses timestamp-based identifiers. [hindsight-integrations/claude-code/scripts/retain.py:111-155]()

Sources: `hindsight-integrations/claude-code/scripts/retain.py`

### Knowledge Tools and MCP Server

The local MCP stdio server (`mcp_server.py`) exposes agent knowledge and memory tools (`agent_knowledge_*`). Supported tool operations include listing, reading, creating, updating, and deleting knowledge pages, querying memories, ingesting text or files, and resolving the active bank identifier. The bank identifier is resolved automatically from plugin configuration parameters rather than passed as explicit tool arguments. [hindsight-integrations/claude-code/README.md:62-78]()

Additionally, the plugin provides the `/hindsight-memory:create-agent` skill to bootstrap specialized memory-enabled subagents, seeding initial context and knowledge pages. [hindsight-integrations/claude-code/README.md:44-60]()

| MCP Tool / Surface | Implementation & Function Role |
|---|---|
| `mcp_server.py` | `hindsight-integrations/claude-code/README.md:80-103` — Stdio MCP server hosting agent knowledge tools. |
| `agent_knowledge_list_pages`, `agent_knowledge_get_page` | `hindsight-integrations/claude-code/README.md:62-78` — Enumerate and read knowledge pages. |
| `agent_knowledge_create_page`, `agent_knowledge_update_page`, `agent_knowledge_delete_page` | `hindsight-integrations/claude-code/README.md:62-78` — CRUD operations on knowledge pages. |
| `agent_knowledge_recall`, `agent_knowledge_ingest`, `agent_knowledge_ingest_file` | `hindsight-integrations/claude-code/README.md:62-78` — Memory search and raw text/file ingestion. |
| `agent_knowledge_get_current_bank` | `hindsight-integrations/claude-code/README.md:62-78` — Resolve active bank ID from plugin configuration. |

Sources: `hindsight-integrations/claude-code/README.md`

---

## 2. Codex Plugin and Hook Framework

The Codex integration package contains hook scripts and default settings defined in `settings.json`. These settings establish baseline recall and retention behaviors, targeting a `codex` memory bank with specialized missions for technical decision tracking and session-tagged retention. [hindsight-integrations/codex/settings.json:1-53]()

### Configuration Schema

The default configuration initializes `bankId: "codex"` with a bank mission targeting coding assistants focused on architecture, debugging, and code modifications. The retention mission directs extraction toward technical decisions, patterns, solutions, and project context while filtering out routine greetings. [hindsight-integrations/codex/settings.json:1-6]()

| Setting Key | Default Value | Description |
|---|---|---|
| `autoRecall`, `autoRetain` | `true`, `true` | `hindsight-integrations/codex/settings.json:7-8` — Enable automatic recall and retention. |
| `retainMode` | `"full-session"` | `hindsight-integrations/codex/settings.json:9` — Default retention strategy. |
| `recallBudget`, `recallMaxTokens` | `"mid"`, `1024` | `hindsight-integrations/codex/settings.json:10-12` — Recall token budget and limits. |
| `recallTypes` | `["world", "experience"]` | `hindsight-integrations/codex/settings.json:14-18` — Memory types included in recall. |
| `recallContextTurns`, `recallMaxQueryChars` | `1`, `800` | `hindsight-integrations/codex/settings.json:18-19` — Turn context window and query character bounds. |
| `retainToolCalls`, `retainRoles` | `true`, `["user", "assistant"]` | `hindsight-integrations/codex/settings.json:25-29` — Tool call inclusion and message roles. |
| `retainEveryNTurns`, `retainOverlapTurns` | `10`, `2` | `hindsight-integrations/codex/settings.json:30-31` — Retention cadence and overlap bounds. |
| `retainTags` | `["{session_id}"]` | `hindsight-integrations/codex/settings.json:32-34` — Session tag template. |
| `retainContext` | `"codex"` | `hindsight-integrations/codex/settings.json:35-36` — Retention execution context. |
| `dynamicBankId` | `false` | `hindsight-integrations/codex/settings.json:41-47` — Dynamic bank derivation switch. |

Sources: `hindsight-integrations/codex/settings.json`

### Codex Configuration-to-Entity Mapping

This diagram bridges natural language configuration concepts from Codex to the code entities defined in `settings.json`.

Title: Codex Configuration to Entity Mapping
```mermaid
flowchart LR
    A["CodexCodingAssistant"] --> B["bankMission"]
    A --> C["retainMission"]
    D["CodexSession"] --> E["sessionId"]
    E --> F["retainTags"]
    G["autoRecall"] --> H["recallTypes"]
    H --> I["world"]
    H --> J["experience"]
    K["autoRetain"] --> L["retainMode"]
    L --> M["full-session"]
    N["recallBudget"] --> O["mid"]
    N --> P["recallMaxTokens"]
```

Sources: `hindsight-integrations/codex/settings.json`

---

## 3. OpenCode Plugin (`@vectorize-io/opencode-hindsight`)

OpenCode is packaged as `@vectorize-io/opencode-hindsight`, version `0.2.9`. Its package metadata points `dist/index.js` as the runtime entry point and `dist/index.d.ts` as the type definitions entry point, backed by source files under `hindsight-integrations/opencode/src/`. It requires Node.js `>=22` and depends on `@opencode-ai/plugin` and `@vectorize-io/hindsight-client`. [hindsight-integrations/opencode/package.json:1-13]() [hindsight-integrations/opencode/package.json:44-55]()

### Package and Build Setup

The package is built using `tsup`, type-checked via TypeScript watch mode, and tested using Vitest. [hindsight-integrations/opencode/package.json:31-42]()

| Package Property | Specification |
|---|---|
| Package Name & Version | `@vectorize-io/opencode-hindsight`, `0.2.9`. [hindsight-integrations/opencode/package.json:1-4]() |
| Bundled Outputs | `dist/index.js`, `dist/index.d.ts`. [hindsight-integrations/opencode/package.json:5-12]() |
| Dependencies | `@opencode-ai/plugin`, `@vectorize-io/hindsight-client`. [hindsight-integrations/opencode/package.json:44-46]() |
| Engine Requirement | Node.js `>=22`. [hindsight-integrations/opencode/package.json:54-55]() |
| Build Scripts | `tsup`, `tsc --watch`, Vitest. [hindsight-integrations/opencode/package.json:35-42]() |

Sources: `hindsight-integrations/opencode/package.json`

### Hooks, Configuration, and Bank Derivation

The implementation source tree comprises `src/index.ts`, `src/hooks.ts`, `src/tools.ts`, and `src/config.ts`, alongside test suites. Changelog records indicate that session-start recall queries are derived from user messages, retain/recall configurations accept environment overrides including `HINDSIGHT_RETAIN_TAGS`, observation scopes support a `shared` option, requests use a dedicated User-Agent, and bare Hub project name resolution is supported. [hindsight-integrations/opencode/package.json:5-12]() [hindsight-integrations/opencode/package.json:35-52]() [hindsight-docs/src/pages/changelog/integrations/opencode.md:17-50]()

### OpenCode Natural Language to Code Entity Mapping

This diagram connects OpenCode integration concepts and changelog features to the corresponding source entities in the repository.

Title: OpenCode Natural Language to Code Entity Mapping
```mermaid
flowchart LR
    A["OpenCodePlugin"] --> B["src/index.ts"]
    A --> C["src/hooks.ts"]
    A --> D["src/tools.ts"]
    A --> E["src/config.ts"]
    C --> F["SessionStartRecall"]
    F --> G["UserMessages"]
    C --> H["RetainRecallOverrides"]
    H --> I["HINDSIGHT_RETAIN_TAGS"]
    E --> J["HubProjectNameResolution"]
    A --> K["HindsightClient"]
    A --> L["OpenCodePluginSDK"]
```

Sources: `hindsight-integrations/opencode/package.json`, `hindsight-docs/src/pages/changelog/integrations/opencode.md`

---

## 4. Integration Comparison

| Integration | Harness Interface | Evidenced Memory & Tool Surfaces |
|---|---|---|
| Claude Code | Lifecycle hooks and stdio MCP server. [hindsight-integrations/claude-code/README.md:80-90]() | Prompt recall injection, transcript retention, knowledge tools, and configuration resolution. [hindsight-integrations/claude-code/README.md:62-78]() [hindsight-integrations/claude-code/README.md:105-122]() |
| Codex | Configuration defaults and hook definitions. [hindsight-integrations/codex/settings.json:1-53]() | Automatic recall/retention settings, Codex bank mission, memory types, and session tagging. [hindsight-integrations/codex/settings.json:4-36]() |
| OpenCode | TypeScript npm plugin package. [hindsight-integrations/opencode/package.json:1-13]() | User-message-based session recall, environment overrides, tags, and project resolution. [hindsight-docs/src/pages/changelog/integrations/opencode.md:17-40]() |

Sources: `hindsight-integrations/claude-code/README.md`, `hindsight-integrations/claude-code/scripts/retain.py`, `hindsight-integrations/codex/settings.json`, `hindsight-integrations/opencode/package.json`, `hindsight-docs/src/pages/changelog/integrations/opencode.md`

---

