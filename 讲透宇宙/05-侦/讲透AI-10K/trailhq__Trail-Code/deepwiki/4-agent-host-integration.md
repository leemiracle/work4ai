<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 4 Agent Host Integration · fetched 2026-11-19 -->

# Agent Host Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/claude/format.ts](src/claude/format.ts)
- [src/claude/hooks.ts](src/claude/hooks.ts)
- [src/claude/skill-template.ts](src/claude/skill-template.ts)
- [src/hosts/antigravity.ts](src/hosts/antigravity.ts)
- [src/hosts/init.ts](src/hosts/init.ts)
- [src/hosts/mcp-config.ts](src/hosts/mcp-config.ts)
- [src/hosts/registry.ts](src/hosts/registry.ts)
- [test/claude-format.test.ts](test/claude-format.test.ts)
- [test/hosts-antigravity.test.ts](test/hosts-antigravity.test.ts)
- [test/hosts-init.test.ts](test/hosts-init.test.ts)
- [test/hosts-mcp-config.test.ts](test/hosts-mcp-config.test.ts)
- [test/hosts-registry.test.ts](test/hosts-registry.test.ts)

</details>



## Purpose and Scope
This page serves as a high-level overview of how `graft` (and its alias `trail`) integrates into various AI agent hosts such as Claude Code, Cursor, Codex, and other supported coding environments. The engine bridges local context graphs with autonomous agent runtimes through automated host detection, configuration file merging, hook injection, session state persistence, and standard Model Context Protocol (MCP) server endpoints.

For deep technical details, see the child pages:
- [Host Registry and init/uninstall Planning](#4.1)
- [Claude Code Hooks and Session Lifecycle](#4.2)
- [Session State, Statusline and Metrics](#4.3)
- [MCP Server and Tools](#4.4)

---

## Host Registry and Init Planning

The host integration framework relies on a centralized registry located in `src/hosts/registry.ts` which tracks known target environments like Cursor, Gemini CLI, Claude Code, Codex, and Google Antigravity `[src/hosts/registry.ts:29-124]()`. During initialization (`graft init`), the engine probes the environment using directory checks via `detectHosts()` to identify active hosts and determine whether to write owned instruction files or upsert fenced sections into user-managed files `[src/hosts/init.ts:41-66]()`.

```mermaid
graph TD
Title["Host Discovery and Wiring Pipeline"]
NL1["User Workspace and IDE Presence"] -->|Probed by| N1["detectHosts src/hosts/registry.ts:130-132"]
N1 -->|Selected Targets| N2["runHostsInit src/hosts/init.ts:41-101"]
N2 -->|Merges MCP Configuration| N3["registerMcpConfigs src/hosts/mcp-config.ts:80-106"]
N2 -->|Installs Host Hooks| N4["installCodexHooks src/hosts/init.ts:83-92"]
```
Sources: `[src/hosts/registry.ts:130-132](), [src/hosts/init.ts:41-101](), [src/hosts/mcp-config.ts:80-106]()`

For details, see [Host Registry and init/uninstall Planning](#4.1).

---

## Claude Code Hooks and Session Lifecycle

Claude Code integration is driven by a lifecycle hook dispatcher that intercepts shell and prompt events. When a user submits a prompt, `readStdin()` parses the payload `[src/claude/hooks.ts:39-43]`, and `promptAskTimeout()` computes a safe execution window based on installed settings to prevent SIGKILL timeouts during graph lookups `[src/claude/hooks.ts:76-80]`. The prompt injection gate (`relevantRetrieval`) evaluates lexical and structural coverage to decide whether to inject context cards or fallback to a named command nudge `[src/claude/format.ts:110-128]()`.

```mermaid
graph TD
Title["Claude Code Prompt Injection and Status Pipeline"]
NL2["User Prompt Event"] -->|Parsed via| H1["readStdin src/claude/hooks.ts:39-43"]
H1 -->|Evaluates Budget| H2["promptAskTimeout src/claude/hooks.ts:76-80"]
H2 -->|Gates Injection| H3["relevantRetrieval src/claude/format.ts:110-128"]
H3 -->|Renders UI Bar| H4["renderStatusline src/claude/format.ts:27-56"]
```
Sources: `[src/claude/hooks.ts:39-43](), [src/claude/hooks.ts:76-80](), [src/claude/format.ts:27-56]()`

For details, see [Claude Code Hooks and Session Lifecycle](#4.2).

---

## Session State, Statusline and Metrics

The integration layer tracks session longevity, token savings, and freshness state, rendering a real-time status bar via `renderStatusline()` `[src/claude/format.ts:27-56]()`. Session state is persisted to disk to track cumulative savings, injected learnings, and blast radius metrics across turns.

For details, see [Session State, Statusline and Metrics](#4.3).

---

## MCP Server and Tools

To support standardized tool use across IDEs and agent runtimes, `graft` exposes a fully compliant Model Context Protocol (MCP) server over `stdio`. The server registers specialized code navigation and graph query tools such as `graft_find_code` and `graft_file_api`, allowing LLM hosts to query the deterministic wiring graph directly.

For details, see [MCP Server and Tools](#4.4).

---

