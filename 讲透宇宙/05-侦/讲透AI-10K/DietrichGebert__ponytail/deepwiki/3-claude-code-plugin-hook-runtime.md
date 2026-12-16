<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 3 Claude Code Plugin & Hook Runtime · fetched 2026-11-19 -->

# Claude Code Plugin & Hook Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [hooks/ponytail-activate.js](hooks/ponytail-activate.js)
- [hooks/ponytail-runtime.js](hooks/ponytail-runtime.js)
- [tests/hooks.test.js](tests/hooks.test.js)

</details>



The Claude Code plugin integration enables Ponytail to function as a first-class extension within the Claude Code CLI and Codex environments [.claude-plugin/plugin.json:1-10](), [.codex-plugin/plugin.json:1-32](). It leverages lifecycle hooks to inject the Ponytail ruleset, track active modes across conversational turns, and provide visual feedback via a statusline badge. 

The architecture bridges user intents expressed in Natural Language Space to execution flows handled by Code Entity Space modules.

### Plugin Architecture Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Prompt["User Prompt / Command"]
        NL_Start["Session Initialization"]
    end

    subgraph "Code Entity Space"
        ACT["ponytail-activate.js"]
        TRK["ponytail-mode-tracker.js"]
        SUB["ponytail-subagent.js"]
        CFG["ponytail-config.js"]
        INS["ponytail-instructions.js"]
        RUN["ponytail-runtime.js"]
        FLAG[".ponytail-active"]
    end

    NL_Start --> ACT
    NL_Prompt --> TRK
    
    ACT --> CFG
    ACT --> INS
    ACT --> RUN
    TRK --> CFG
    TRK --> RUN
    SUB --> RUN
    
    RUN -->|"setMode()"| FLAG
```
Sources: [.claude-plugin/plugin.json:1-10](), [hooks/ponytail-activate.js:1-25](), [hooks/ponytail-runtime.js:33-40]()

---

### 3.1 Plugin Manifest & Lifecycle Hooks

The plugin behavior and hook bindings are declared in manifests such as `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`, linking events like `SessionStart`, `UserPromptSubmit`, and `SubagentStart` to specific hook scripts [.claude-plugin/plugin.json:1-10](), [.codex-plugin/plugin.json:1-32](). These bindings configure timeouts, script entrypoints, and injection patterns such as `PONYTAIL_SUBAGENT_MATCHER`.

For details, see [Plugin Manifest & Lifecycle Hooks](#3.1).

Sources: [.claude-plugin/plugin.json:1-10](), [.codex-plugin/plugin.json:1-32](), [hooks/ponytail-activate.js:1-25]()

---

### 3.2 Hook Internals: Runtime, Config & Instructions

The underlying execution logic is modularized across `ponytail-runtime.js`, `ponytail-config.js`, and `ponytail-instructions.js` [hooks/ponytail-runtime.js:1-144](), [hooks/ponytail-activate.js:11-23](). These modules handle mode resolution hierarchies, host detection for multiple environments (Claude, Codex, Copilot, Qoder, Cursor), state file management, and instruction filtering.

For details, see [Hook Internals: Runtime, Config & Instructions](#3.2).

Sources: [hooks/ponytail-runtime.js:1-144](), [hooks/ponytail-activate.js:10-24]()

---

### 3.3 Statusline Integration

Statusline integration provides visual indicators of the active mode by reading state from the `.ponytail-active` flag file [hooks/ponytail-runtime.js:6-44](). It includes platform-specific scripts (`ponytail-statusline.sh` and `ponytail-statusline.ps1`) and a setup-nudge mechanism managed by `ponytail-activate.js` to assist users in configuring `settings.json` [hooks/ponytail-activate.js:63-106]().

For details, see [Statusline Integration](#3.3).

```mermaid
sequenceDiagram
    participant User as "User"
    participant Tracker as "ponytail-mode-tracker.js"
    participant Runtime as "ponytail-runtime.js"
    participant StateFile as ".ponytail-active"

    User->>Tracker: "Prompt with @ponytail ultra"
    Tracker->>Tracker: "JSON.parse(input)"
    Tracker->>Runtime: "setMode('ultra')"
    Runtime->>StateFile: "fs.writeFileSync(statePath, mode)"
    Note over StateFile: "Statusline scripts read statePath"
```
Sources: [hooks/ponytail-runtime.js:41-45](), [tests/hooks.test.js:74-81]()

---

### 3.4 Windows & Cross-Platform Compatibility

Cross-platform execution across POSIX shells and PowerShell environments requires shell-agnostic hook commands, handling marketplace schema constraints, stdin self-exit guards to prevent deadlocks, BOM stripping for JSON files, and verification via the `hooks-windows` test suite [tests/hooks.test.js:14-19]().

For details, see [Windows & Cross-Platform Compatibility](#3.4).

Sources: [tests/hooks.test.js:14-19](), [hooks/ponytail-activate.js:67-69]()

---

