<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · extra page Installer, Harnesses and Transcript Parsers · fetched 2026-11-19 -->

# Installer, harnesses and transcript parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hindsight-control-plane/public/img/harness/dcode.svg](hindsight-control-plane/public/img/harness/dcode.svg)
- [hindsight-docs/src/pages/changelog/integrations/coding-agents.md](hindsight-docs/src/pages/changelog/integrations/coding-agents.md)
- [hindsight-docs/static/img/harness/dcode.svg](hindsight-docs/static/img/harness/dcode.svg)
- [hindsight-integrations/coding-agents/e2e/Dockerfile.dcode](hindsight-integrations/coding-agents/e2e/Dockerfile.dcode)
- [hindsight-integrations/coding-agents/hooks/hooks.json](hindsight-integrations/coding-agents/hooks/hooks.json)
- [hindsight-integrations/coding-agents/package-lock.json](hindsight-integrations/coding-agents/package-lock.json)
- [hindsight-integrations/coding-agents/package.json](hindsight-integrations/coding-agents/package.json)
- [hindsight-integrations/coding-agents/plugin.json](hindsight-integrations/coding-agents/plugin.json)
- [hindsight-integrations/coding-agents/src/cline.ts](hindsight-integrations/coding-agents/src/cline.ts)
- [hindsight-integrations/coding-agents/src/core/auto-update.test.ts](hindsight-integrations/coding-agents/src/core/auto-update.test.ts)
- [hindsight-integrations/coding-agents/src/core/auto-update.ts](hindsight-integrations/coding-agents/src/core/auto-update.ts)
- [hindsight-integrations/coding-agents/src/core/history.test.ts](hindsight-integrations/coding-agents/src/core/history.test.ts)
- [hindsight-integrations/coding-agents/src/core/history.ts](hindsight-integrations/coding-agents/src/core/history.ts)
- [hindsight-integrations/coding-agents/src/core/inject.ts](hindsight-integrations/coding-agents/src/core/inject.ts)
- [hindsight-integrations/coding-agents/src/core/jsonl.test.ts](hindsight-integrations/coding-agents/src/core/jsonl.test.ts)
- [hindsight-integrations/coding-agents/src/core/jsonl.ts](hindsight-integrations/coding-agents/src/core/jsonl.ts)
- [hindsight-integrations/coding-agents/src/core/retain-hook.test.ts](hindsight-integrations/coding-agents/src/core/retain-hook.test.ts)
- [hindsight-integrations/coding-agents/src/core/skill-dirs.ts](hindsight-integrations/coding-agents/src/core/skill-dirs.ts)
- [hindsight-integrations/coding-agents/src/core/skill-sync.test.ts](hindsight-integrations/coding-agents/src/core/skill-sync.test.ts)
- [hindsight-integrations/coding-agents/src/core/skill-sync.ts](hindsight-integrations/coding-agents/src/core/skill-sync.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-antigravity.ts](hindsight-integrations/coding-agents/src/core/transcript-antigravity.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-codex.test.ts](hindsight-integrations/coding-agents/src/core/transcript-codex.test.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-codex.ts](hindsight-integrations/coding-agents/src/core/transcript-codex.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-copilot.ts](hindsight-integrations/coding-agents/src/core/transcript-copilot.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-cursor.ts](hindsight-integrations/coding-agents/src/core/transcript-cursor.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-dcode.ts](hindsight-integrations/coding-agents/src/core/transcript-dcode.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-droid.ts](hindsight-integrations/coding-agents/src/core/transcript-droid.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-dsh.test.ts](hindsight-integrations/coding-agents/src/core/transcript-dsh.test.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-dsh.ts](hindsight-integrations/coding-agents/src/core/transcript-dsh.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-grok.ts](hindsight-integrations/coding-agents/src/core/transcript-grok.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-opencode.test.ts](hindsight-integrations/coding-agents/src/core/transcript-opencode.test.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-opencode.ts](hindsight-integrations/coding-agents/src/core/transcript-opencode.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-pi.ts](hindsight-integrations/coding-agents/src/core/transcript-pi.ts)
- [hindsight-integrations/coding-agents/src/core/transcript-qwen.ts](hindsight-integrations/coding-agents/src/core/transcript-qwen.ts)
- [hindsight-integrations/coding-agents/src/core/transcript.ts](hindsight-integrations/coding-agents/src/core/transcript.ts)
- [hindsight-integrations/coding-agents/src/dsh.test.ts](hindsight-integrations/coding-agents/src/dsh.test.ts)
- [hindsight-integrations/coding-agents/src/dsh.ts](hindsight-integrations/coding-agents/src/dsh.ts)
- [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.test.ts](hindsight-integrations/coding-agents/src/harness/hook-lifecycle.test.ts)
- [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts](hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts)
- [hindsight-integrations/coding-agents/src/harness/opencode.test.ts](hindsight-integrations/coding-agents/src/harness/opencode.test.ts)
- [hindsight-integrations/coding-agents/src/harness/opencode.ts](hindsight-integrations/coding-agents/src/harness/opencode.ts)
- [hindsight-integrations/coding-agents/src/harness/opencode2.test.ts](hindsight-integrations/coding-agents/src/harness/opencode2.test.ts)
- [hindsight-integrations/coding-agents/src/harness/opencode2.ts](hindsight-integrations/coding-agents/src/harness/opencode2.ts)
- [hindsight-integrations/coding-agents/src/harness/pi-extension.test.ts](hindsight-integrations/coding-agents/src/harness/pi-extension.test.ts)
- [hindsight-integrations/coding-agents/src/harness/pi-extension.ts](hindsight-integrations/coding-agents/src/harness/pi-extension.ts)
- [hindsight-integrations/coding-agents/src/harness/plugin-entry.ts](hindsight-integrations/coding-agents/src/harness/plugin-entry.ts)
- [hindsight-integrations/coding-agents/src/index.ts](hindsight-integrations/coding-agents/src/index.ts)
- [hindsight-integrations/coding-agents/src/installer.test.ts](hindsight-integrations/coding-agents/src/installer.test.ts)
- [hindsight-integrations/coding-agents/src/installer.ts](hindsight-integrations/coding-agents/src/installer.ts)
- [hindsight-integrations/coding-agents/src/prime-agent.ts](hindsight-integrations/coding-agents/src/prime-agent.ts)
- [hindsight-integrations/coding-agents/tsup.config.ts](hindsight-integrations/coding-agents/tsup.config.ts)
- [skills/hindsight-docs/references/changelog/integrations/coding-agents.md](skills/hindsight-docs/references/changelog/integrations/coding-agents.md)

</details>



## Purpose and scope

This page documents the `@vectorize-io/hindsight-coding-agents` package's installer CLI (`src/installer.ts`), harness integration surfaces, plugin architectures (such as `src/harness/pi-extension.ts` and `src/dsh.ts`), skill packaging, and transcript normalization parsers (such as `src/core/transcript-codex.ts`). It details how the installer CLI modifies host configuration files idempotently, how per-harness adapters map host events to shared runtime behavior, and how transcript readers produce normalized `TransportTurn[]` arrays for memory retention [hindsight-integrations/coding-agents/package.json:1-20]() [hindsight-integrations/coding-agents/src/installer.ts:1-18]().

Sources: `hindsight-integrations/coding-agents/package.json`, `hindsight-integrations/coding-agents/src/installer.ts`

---

## 1. Installer CLI and Configuration Injection

The `hindsight-coding-agents` executable serves as the package's installer entry point (`src/installer.ts`). Its `install` and `uninstall` commands configure supported coding agents either for explicitly specified harnesses or by automatically detecting available agents on the host system via binary paths or configuration directories [hindsight-integrations/coding-agents/package.json:13-18]() [hindsight-integrations/coding-agents/src/installer.ts:1-18]().

The installer preserves unrelated host configurations. Entries containing the installer package marker (`MARKER`) are updated or replaced on reinstall and removed on uninstall, while all other host configurations remain untouched. The installer creates a backup copy (`<file>.hindsight-backup`) the first time it modifies an existing host file [hindsight-integrations/coding-agents/src/installer.ts:20-24]() [hindsight-integrations/coding-agents/src/installer.ts:66-76]().

### Configuration formats, markers, and registration

The installer uses `jsonc-parser` for comment- and trailing-comma-aware JSONC edits via `parse`, `modify`, and `applyEdits`, and `smol-toml` via `parseToml` for TOML parsing [hindsight-integrations/coding-agents/src/installer.ts:42-44](). The `readJson` helper parses JSON files, enforcing that top-level values are plain objects via `isPlainObject` to prevent writing array or primitive types back into structured host configuration files [hindsight-integrations/coding-agents/src/installer.ts:123-141]().

The `MARKER` constant is set to `"coding-agents"` [hindsight-integrations/coding-agents/src/installer.ts:76-76](). This substring identifies installer-owned configuration entries across both npm layouts (`node_modules/@vectorize-io/hindsight-coding-agents/...`) and repository checkouts (`hindsight-integrations/coding-agents/...`) [hindsight-integrations/coding-agents/src/installer.ts:67-75](). The `InstallCtx` interface defines injectable host-CLI operations (`claudeMcp`, `qwenMcp`, `clinePlugin`, `dcodePlugin`), prerequisite probes (`hasUvx`, `detectLlm`, `hasRust`), and legacy config readers (`readLegacy`) for robust testing [hindsight-integrations/coding-agents/src/installer.ts:85-121]().

| Installer Concern | Implementation Entity | Behavior |
|---|---|---|
| CLI Entrypoint | `hindsight-coding-agents` | Published binary mapping to `dist/installer.js` [hindsight-integrations/coding-agents/package.json:13-15]() |
| JSONC Processing | `jsonc-parser` (`parse`, `modify`, `applyEdits`) | Safely parses and edits JSON files with comments [hindsight-integrations/coding-agents/src/installer.ts:42-44]() |
| TOML Processing | `parseToml` from `smol-toml` | Parses harness configuration files such as Codex `config.toml` [hindsight-integrations/coding-agents/src/installer.ts:42-44]() |
| Entry Identification | `MARKER` (`"coding-agents"`) | Substring identifier used for reinstall replacement and uninstall removal [hindsight-integrations/coding-agents/src/installer.ts:66-76]() |
| Safety Backups | `<file>.hindsight-backup` | Created on the initial modification of any pre-existing configuration file [hindsight-integrations/coding-agents/src/installer.ts:20-24]() |
| Test Seams | `InstallCtx` interface callbacks | Allows dependency injection of CLI execution functions during testing [hindsight-integrations/coding-agents/src/installer.ts:85-121]() |

Sources: `hindsight-integrations/coding-agents/package.json`, `hindsight-integrations/coding-agents/src/installer.ts`

### Installer flow and code entity bridge

This diagram bridges natural language configuration concepts to the underlying code entities in `src/installer.ts`.

Diagram: Natural Language to Code Entity Space for Installer CLI
```mermaid
flowchart TD
    NaturalInstall[""User Installer CLI Execution""] --> CodeRun[""run() function in src/installer.ts""]
    NaturalDetect[""Agent Auto-Detection""] --> CodeDetect[""INSTALLERS Roster & PATH Probes""]
    NaturalConfig[""Host File Edits""] --> CodeParse[""readJson() and parseToml() in src/installer.ts""]
    NaturalMarker[""Idempotent Tracking""] --> CodeMarker[""MARKER = coding-agents in src/installer.ts""]
    NaturalBackup[""Configuration Backup""] --> CodeBackup[""Write <file>.hindsight-backup""]
    NaturalMCP[""MCP Tool Registration""] --> CodeMcpCb[""claudeMcp / qwenMcp in InstallCtx""]

    CodeRun --> CodeDetect
    CodeDetect --> CodeParse
    CodeParse --> CodeMarker
    CodeMarker --> CodeBackup
    CodeBackup --> CodeMcpCb
```
Sources: `hindsight-integrations/coding-agents/src/installer.ts`, `hindsight-integrations/coding-agents/src/installer.test.ts`

---

## 2. Per-Harness Adapters and Plugin Architecture

The package exposes individual hook executables through the `bin` map in `package.json` for harnesses including Claude, Cursor, Copilot, Grok, Codex, Antigravity, Qwen, Droid, ZCode, TraeCode, WorkBuddy, CodeBuddy, and Kimi [hindsight-integrations/coding-agents/package.json:13-52](). Bundling via `tsup` (`tsup.config.ts`) uses `splitting: false` to ensure each hook binary is self-contained [hindsight-integrations/coding-agents/tsup.config.ts:1-104]().

The hook lifecycle registry (`src/harness/hook-lifecycle.ts`) defines the lifecycle contract (`sessionStart`, `prompt`, `stop`) across all hook-based adapters, standardizing configuration styles (`nested`, `flat`, `process`, `toml-array`), timeouts, and parser mappings [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:1-82]().

### Pi-Family Extension Adapter

Pi-family hosts (`@earendil-works/pi-coding-agent` and Prime Agent) load extensions via `src/harness/pi-extension.ts`. The `createPiHooks` function coordinates `before_agent_start` (triggering recall and prompt injection) and `agent_end` (triggering transcript persistence), while `toPiTool` converts generic `ToolSpec` definitions into pi-compatible tool specifications using JSON Schema generated via `z.toJSONSchema` [hindsight-integrations/coding-agents/src/harness/pi-extension.ts:1-173]().

### DeepSeek Harness Native Plugin

The DeepSeek Harness integration (`src/dsh.ts`) implements a native Cordis plugin rather than deploying separate hook binaries [hindsight-integrations/coding-agents/src/dsh.ts:1-24](). It binds directly to `agent/session-start`, `agent/pre-step`, `agent/turn-stopping`, and `agent/disposed` events [hindsight-integrations/coding-agents/src/dsh.ts:80-99](). Because a single DSH process handles multiple repositories, `src/dsh.ts` maintains a per-workspace runtime cache (`workspaces` map) keyed by the workspace root directory [hindsight-integrations/coding-agents/src/dsh.ts:117-127]().

Sources: `hindsight-integrations/coding-agents/package.json`, `hindsight-integrations/coding-agents/src/dsh.ts`, `hindsight-integrations/coding-agents/src/harness/pi-extension.ts`, `hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts`

---

## 3. Skill Synchronization

The package includes a `skill` directory containing agent-consumable markdown references [hindsight-integrations/coding-agents/package.json:65-72](). The `prepublishOnly` script executes `skill:build` (`node scripts/build-skill.mjs`) to prepare resources [hindsight-integrations/coding-agents/package.json:90-95](). Host integration manifests point to `./skill` to enable automatic agent skill discovery [hindsight-integrations/coding-agents/plugin.json:1-6]().

Sources: `hindsight-integrations/coding-agents/package.json`, `hindsight-integrations/coding-agents/plugin.json`

---

## 4. Transcript Parsers Architecture

Transcript parsers transform host-specific session logs into a normalized `TransportTurn[]` array for downstream memory retention (`src/core/retain-hook.ts`) [hindsight-integrations/coding-agents/src/core/transcript-codex.ts:12-38]().

### Codex Rollout Reader

The Codex transcript reader (`src/core/transcript-codex.ts`) processes JSONL rollout files via `readJsonl` [hindsight-integrations/coding-agents/src/core/transcript-codex.ts:1-38](). It processes `response_item` events containing messages, function calls (`function_call`), tool outputs, and reasoning blocks [hindsight-integrations/coding-agents/src/core/transcript-codex.ts:40-70]().

User prompts are identified authoritatively when `UserMessage` `item_completed` events are present (`isUserMessageEvent`) [hindsight-integrations/coding-agents/src/core/transcript-codex.ts:140-146](). Older rollouts without these events fall back to content heuristics (`fallbackUserText`, `isStartupItem`) [hindsight-integrations/coding-agents/src/core/transcript-codex.ts:82-138](). Developer messages, reasoning blocks, and raw tool outputs are omitted, and remaining content passes through `stripInjectedMemory` to prevent recursive feedback loops [hindsight-integrations/coding-agents/src/core/transcript-codex.ts:31-38]().

### Natural language to code entity space for transcript parsers

This diagram associates transcript normalization concepts with their corresponding implementation files and functions.

Diagram: Natural Language to Code Entity Space for Transcript Parsers
```mermaid
flowchart TD
    NaturalRaw[""Raw Host Session Transcript""] --> CodeRead[""readJsonl() in src/core/jsonl.ts""]
    NaturalFilter[""User Prompt Extraction""] --> CodeUser[""isUserMessageEvent() in src/core/transcript-codex.ts""]
    NaturalFallback[""Legacy Startup Filtering""] --> CodeStartup[""isStartupItem() and fallbackUserText()""]
    NaturalAction[""Tool Call Normalization""] --> CodeAction[""actionLine() in src/core/transcript-util.ts""]
    NaturalSanitize[""Memory Injection Removal""] --> CodeSanitize[""stripInjectedMemory() in src/core/transcript-util.ts""]
    NaturalTurns[""Normalized Conversation Turns""] --> CodeRetain[""buildRetain() in src/core/retain-hook.ts""]

    CodeRead --> CodeUser
    CodeUser --> CodeStartup
    CodeStartup --> CodeAction
    CodeAction --> CodeSanitize
    CodeSanitize --> CodeRetain
```
Sources: `hindsight-integrations/coding-agents/src/core/transcript-codex.ts`, `hindsight-integrations/coding-agents/src/core/retain-hook.ts`, `hindsight-integrations/coding-agents/src/core/transcript-util.ts`

### Transcript Parser Inventory

The package registers parsers for multiple harness types in `src/harness/hook-lifecycle.ts` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:11-23]().

| Harness | Parser Module / Function |
|---|---|
| Claude Code | `src/core/transcript.ts` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:1-1]() |
| Codex | `src/core/transcript-codex.ts` / `readCodexTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:11-11]() |
| Cursor | `src/core/transcript-cursor.ts` / `readCursorTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:12-12]() |
| Grok | `src/core/transcript-grok.ts` / `readGrokTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:15-15]() |
| Copilot | `src/core/transcript-copilot.ts` / `readCopilotTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:14-14]() |
| Antigravity | `src/core/transcript-antigravity.ts` / `readAntigravityTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:13-13]() |
| Droid | `src/core/transcript-droid.ts` / `readDroidTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:19-19]() |
| Pi | `src/core/transcript-pi.ts` / `readPiEntries` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:1-1]() |
| Qwen | `src/core/transcript-qwen.ts` / `readQwenTranscript` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:18-18]() |
| DSH | `src/core/transcript-dsh.ts` / `readDshEvents` [hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts:1-1]() |

Sources: `hindsight-integrations/coding-agents/package.json`, `hindsight-integrations/coding-agents/src/harness/hook-lifecycle.ts`, `hindsight-integrations/coding-agents/src/core/transcript-codex.ts`

---

