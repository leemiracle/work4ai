<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 4 Host Integrations & Adapters · fetched 2026-11-19 -->

# Host Integrations & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-portability.md](docs/agent-portability.md)
- [package.json](package.json)

</details>



This section provides an overview of Ponytail's non-Claude host integrations, including the Pi extension, OpenCode plugin, Model Context Protocol (MCP) server, Cursor hooks, and the suite of thin adapters for Gemini, Copilot, Grok, Qoder, Devin, Hermes, and OpenClaw. Ponytail is designed as a portable ruleset, allowing its core behavior to adapt across diverse AI agent environments via lightweight host-specific bindings [docs/agent-portability.md:1-49]().

### System Integration Overview

The integrations bridge host-specific APIs to the shared Ponytail core. They handle two primary responsibilities: instruction injection (appending the ruleset to the system prompt) and mode persistence (tracking whether the agent is in `lite`, `full`, `ultra`, or `off` mode).

**Cross-Platform Integration Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [USER_CMD] --> ["User: /ponytail ultra"]
        [USER_DEACT] --> ["User: 'normal mode'"]
    end

    subgraph "Pi Agent pi-extension/"
        [PI_EXT] --> ["ponytailExtension(pi)"]
        [PI_EV] --> ["pi.on('before_agent_start')"]
        [PI_STORE] --> ["pi.appendEntry('ponytail-mode')"]
        [PI_UI] --> ["pi.ui.setStatus()"]
    end

    subgraph "OpenCode .opencode/"
        [OC_PLUG] --> ["ponytail.mjs"]
        [OC_HOOK] --> ["experimental.chat.system.transform"]
        [OC_STATE] --> ["~/.config/opencode/.ponytail-active"]
    end

    subgraph "Code Entity Space hooks/"
        [CFG] --> ["ponytail-config.js"]
        [INST] --> ["ponytail-instructions.js"]
    end

    [USER_CMD] --> [PI_EXT]
    [USER_CMD] --> [OC_PLUG]
    [USER_DEACT] --> [PI_EXT]
    
    [PI_EXT] -- "normalizeMode()" --> [CFG]
    [OC_PLUG] -- "normalizePersistedMode()" --> [CFG]
    
    [PI_EV] -- "getPonytailInstructions()" --> [INST]
    [OC_HOOK] -- "getPonytailInstructions()" --> [INST]

    [PI_EXT] --> [PI_STORE]
    [PI_EXT] --> [PI_UI]
    [OC_PLUG] --> [OC_STATE]
```
Sources: [pi-extension/index.js:63-211](), [.opencode/plugins/ponytail.mjs:46-98](), [pi-extension/index.js:4-14](), [hooks/ponytail-config.js:20-34]()

---

### Pi Agent Extension & Tests

The Pi Agent Extension (located in `pi-extension/`) provides a native integration for the Pi agent environment. It uses `pi.registerCommand` to expose the Ponytail interface and `pi.on` to hook into the session lifecycle [docs/agent-portability.md:15]().

*   **Command Registration**: Registers `/ponytail`, `/ponytail-review`, `/ponytail-help`, `/ponytail-audit`, `/ponytail-debt`, and `/ponytail-gain` [pi-extension/index.js:114-172]().
*   **Session Persistence**: Uses `pi.appendEntry` with a `customType: "ponytail-mode"` to store active mode state directly in the conversation branch [pi-extension/index.js:96-96]().
*   **Status Bar**: Implements a `syncStatus` function using `ctx.ui.setStatus` to display the active mode and activity indicators in the Pi UI [pi-extension/index.js:71-89]().
*   **Test Suite**: Validates command delegation, helper utilities, and session restoration routines (`pi-extension/test/`) [pi-extension/test/extension.test.js:61-121]().

For details, see [Pi Extension API & Command Registration](#4.1) and [Pi Extension Tests](#4.2).
Sources: [pi-extension/index.js:24-37](), [pi-extension/index.js:63-211](), [pi-extension/test/extension.test.js:61-121]()

---

### OpenCode Plugin

The OpenCode plugin (located in `.opencode/plugins/ponytail.mjs`) is an ESM-based server plugin integrating Ponytail into the OpenCode development environment [docs/agent-portability.md:14]().

*   **Instruction Injection**: Uses the `experimental.chat.system.transform` hook to append the ruleset to every chat turn [.opencode/plugins/ponytail.mjs:74-83]().
*   **State Management**: Persists active modes to a local file at `~/.config/opencode/.ponytail-active` [.opencode/plugins/ponytail.mjs:27-31]().
*   **Skill Discovery**: The `config` hook registers the `skills/` directory relative to the plugin file and parses markdown command files via `parseCommandFile` [.opencode/plugins/ponytail.mjs:55-71]().
*   **Command Interception**: Uses `command.execute.before` to intercept `/ponytail <mode>` calls before chat turns [.opencode/plugins/ponytail.mjs:89-97]().

For details, see [OpenCode Plugin](#4.3).
Sources: [.opencode/plugins/ponytail.mjs:1-99](), [opencode.json:1-4](), [.opencode/plugins/ponytail-frontmatter.cjs:13-21]()

---

### Model Context Protocol (MCP) Server

The `ponytail-mcp/` directory houses a Model Context Protocol server enabling MCP-compatible hosts to access Ponytail instructions as tools or prompts.

*   **Tools & Prompts**: Exposes `ponytail_instructions` as a read-only tool returning structured rulesets, alongside a `ponytail` prompt wrapper.
*   **Shared Logic**: Reuses `ponytail-config.js` and `ponytail-instructions.js` for consistent mode resolution and content generation.

For details, see [MCP Server (ponytail-mcp)](#4.4).
Sources: [pi-extension/index.js:14-15](), [hooks/ponytail-config.js:76-100]()

---

### Cursor Hooks Adapter

The Cursor hooks adapter integrates Ponytail into Cursor via native hook bindings [docs/agent-portability.md:18]().

*   **Installer Script**: `scripts/cursor-hooks.js` provides `install` and `uninstall` commands, performing JSON merges, `PONYTAIL_DIR` substitutions, and shell-safety checks [docs/agent-portability.md:18]().
*   **Lifecycle Flow**: Manages `sessionStart` (default-level ruleset injection via `additional_context`) and `beforeSubmitPrompt` (`/ponytail` level tracking) [docs/agent-portability.md:18]().
*   **Deference & Verification**: Integrates with `.cursor/rules/ponytail.mdc` and is validated via tests and documentation [docs/agent-portability.md:18]().

For details, see [Cursor Hooks Adapter](#4.5).
Sources: [docs/agent-portability.md:18]()

---

### Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters

Ponytail provides a collection of thin adapters for various agent runtimes:

*   **Gemini CLI**: Uses `gemini-extension.json` with `contextFileName` pointing at `AGENTS.md` alongside reusable command TOMLs [docs/agent-portability.md:17]().
*   **GitHub Copilot**: Supported via `.github/plugin` and `copilot-hooks.json`, falling back to standard instruction files when necessary [docs/agent-portability.md:22]().
*   **Grok Build**: Uses root `plugin.json` and `.grok-plugin/marketplace.json` for manual installation and activation [docs/agent-portability.md:13]().
*   **Qoder**: Combines `.qoder/rules/ponytail.md`, `.qoder-plugin/plugin.json`, and `hooks/qoder-hooks.json` for prompt injection and subagent handling [docs/agent-portability.md:31]().
*   **Devin**: Leverages `.devin-plugin` manifests [docs/agent-portability.md:16]().
*   **Hermes Agent**: Uses Python-based entry points (`plugin.yaml`, `__init__.py`) to inject active modes and map gateway skill commands [docs/agent-portability.md:16]().

For details, see [Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters](#4.6).
Sources: [docs/agent-portability.md:13-33]()

---

### OpenClaw Skills Package

The `.openclaw/skills/` package distributes Ponytail skills for OpenClaw [package.json:24-36]().

*   **Generation & Publication**: Built via `build-openclaw-skills.js` and published using `publish-openclaw-skills.js` [package.json:37-47]().
*   **Validation**: Validated using `openclaw-skills.test.js` to ensure frontmatter requirements and formatting standards are strictly met.

For details, see [OpenClaw Skills Package](#4.7).
Sources: [package.json:24-47]()

**Host Adapter Flow Architecture**
```mermaid
graph TD
    subgraph "Host Environments"
        [PI] --> ["pi-extension/"]
        [OC] --> [".opencode/"]
        [CUR] --> ["scripts/cursor-hooks.js"]
        [QOD] --> [".qoder-plugin/"]
        [OTH] --> ["gemini-extension.json / plugin.yaml"]
    end

    subgraph "Shared Core Artifacts"
        [SKILLS] --> ["skills/"]
        [HOOKS] --> ["hooks/ponytail-config.js"]
        [INST] --> ["hooks/ponytail-instructions.js"]
    end

    [PI] --> [SKILLS]
    [OC] --> [SKILLS]
    [CUR] --> [HOOKS]
    [QOD] --> [SKILLS]
    [OTH] --> [SKILLS]
    
    [HOOKS] --> [INST]
```
Sources: [docs/agent-portability.md:3-40](), [package.json:24-36]()

---

## Child Pages
*   [Pi Extension API & Command Registration](#4.1) — The `ponytailExtension(pi)` default export, command registrations, mode resolution, system-prompt injection, status bar rendering, and deactivation listener.
*   [Pi Extension Tests](#4.2) — Covers `pi-extension/test/` test suite and verification logic.
*   [OpenCode Plugin](#4.3) — Documents `.opencode/plugins/ponytail.mjs`, hooks, parsers, and test suite.
*   [MCP Server (ponytail-mcp)](#4.4) — The Model Context Protocol server tools, prompts, and transport layer.
*   [Cursor Hooks Adapter](#4.5) — Documents `hooks/cursor-hooks.json`, installation scripts, flow, and tests.
*   [Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters](#4.6) — Thin adapter reference across remaining hosts and test suites.
*   [OpenClaw Skills Package](#4.7) — Generated skills package, frontmatter requirements, build/publish scripts, and validation tests.

---

