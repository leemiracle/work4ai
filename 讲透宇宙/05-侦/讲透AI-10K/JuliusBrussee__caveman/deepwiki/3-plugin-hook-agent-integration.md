<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 3 Plugin, Hook & Agent Integration · fetched 2026-11-19 -->

# Plugin, Hook & Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [agents/agents.json](agents/agents.json)
- [agents/profiles/claude.json](agents/profiles/claude.json)
- [agents/profiles/codex.json](agents/profiles/codex.json)
- [agents/profiles/gemini.json](agents/profiles/gemini.json)
- [agents/profiles/hermes.json](agents/profiles/hermes.json)
- [agents/profiles/kilo.json](agents/profiles/kilo.json)
- [agents/profiles/openclaw.json](agents/profiles/openclaw.json)
- [agents/profiles/opencode.json](agents/profiles/opencode.json)
- [agents/profiles/pi.json](agents/profiles/pi.json)
- [agents/profiles/qwen.json](agents/profiles/qwen.json)
- [gemini-extension.json](gemini-extension.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [installer/lib/package-runner.js](installer/lib/package-runner.js)
- [installer/lib/provider-skills.js](installer/lib/provider-skills.js)
- [package.json](package.json)
- [packages/cli/src/agents.generated.ts](packages/cli/src/agents.generated.ts)
- [plugins/caveman/.codex-plugin/plugin.json](plugins/caveman/.codex-plugin/plugin.json)
- [tests/hooks/plugin-json-windows-hook-path.test.mjs](tests/hooks/plugin-json-windows-hook-path.test.mjs)
- [tests/installer/bun-powershell.test.mjs](tests/installer/bun-powershell.test.mjs)
- [tests/installer/bun-runtime.test.mjs](tests/installer/bun-runtime.test.mjs)
- [tests/installer/ps1-pipe.test.mjs](tests/installer/ps1-pipe.test.mjs)
- [tests/installer/shim-npm-version.test.mjs](tests/installer/shim-npm-version.test.mjs)
- [tests/installer/shim-security.test.mjs](tests/installer/shim-security.test.mjs)

</details>



## Purpose & Scope

The Caveman plugin, hook, and agent integration layer enables seamless attachment to 30+ AI coding agents. By combining declarative agent profiles, native plugin manifests, lifecycle execution hooks, and cross-platform bootstrapping shims, Caveman intercepts agent interactions, applies prompt styling, and routes traffic through local engines and proxies without altering core code integrity.

This is a parent overview page. Detailed technical breakdowns are available in the child pages:
- [Agent Profile Registry](#3.1)
- [Claude Code & Codex Plugins](#3.2)
- [Opencode, Cursor, Gemini & Other Providers](#3.3)
- [Hook Scripts & Session State](#3.4)
- [pi-extension & Native Extensions](#3.5)

---

## Declarative Agent Profile Registry

The agent profile registry acts as the single source of truth for target agent configurations, wire protocols, injection strategies, and version verification. Profiles are defined as structured JSON schemas under `agents/profiles/` and compiled into TypeScript types and validation registries [packages/cli/src/agents.generated.ts:1-11]().

Each profile specifies its supported `WireProtocol` (such as `anthropic-messages`, `openai-chat`, `openai-responses`, or `gemini-generatecontent`), injection techniques (`env`, `config-env-content`, `config-file`, or `native-extension`), and attribution headers [packages/cli/src/agents.generated.ts:4-48](). The build tooling automatically validates schema compliance and generates drift reports to ensure backward compatibility across agent releases.

**System Mapping: Profile Registry to Compiled Types**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Agent Definition Rules"]
    end

    subgraph "Code EntitySpace"
        subgraph "Profile Registry"
            ["agents/profiles/*.json"]
            ["agents/agents.json"]
        end

        subgraph "Compilation Pipeline"
            ["agents/compile.mjs"]
        end

        subgraph "Output Artifacts"
            ["packages/cli/src/agents.generated.ts"]
        end
    end

    ["agents/profiles/*.json"] -->|Consolidated by| ["agents/compile.mjs"]
    ["agents/agents.json"] -->|Compiled via| ["agents/compile.mjs"]
    ["agents/compile.mjs"] -->|Generates| ["packages/cli/src/agents.generated.ts"]
```

Sources: [agents/agents.json:1-29](), [packages/cli/src/agents.generated.ts:1-48]()

For details, see [Agent Profile Registry](#3.1).

---

## Claude Code & Codex Plugins

Host-specific plugins map Caveman's capabilities directly into environment-native discovery structures. Claude Code relies on local marketplace definitions and a `.claude-plugin/` directory containing explicit hook definitions for session startup and user prompt submission [.claude-plugin/plugin.json:9-45]().

Similarly, Codex utilizes `.codex-plugin/` manifests alongside `.codex/config.toml` and hooks configuration files. On Windows environments, path translation utilities handle MSYS path representations (e.g., converting `/c/path` to `c:/path`) to ensure hook scripts execute reliably inside Git Bash or PowerShell shells [.claude-plugin/plugin.json:15-15]().

**System Mapping: Host Plugins and Path Translation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["skills/caveman/SKILL.md"]
    end

    subgraph "Code Entity Space"
        subgraph "Claude Code Plugin"
            [".claude-plugin/plugin.json"]
        end

        subgraph "Codex Integration"
            ["plugins/caveman/.codex-plugin/plugin.json"]
            [".codex/config.toml"]
        end

        subgraph "Path Normalization"
            ["HOOK_ROOT Path Translation"]
        end
    end

    ["skills/caveman/SKILL.md"] -->|Bundled into| [".claude-plugin/plugin.json"]
    ["skills/caveman/SKILL.md"] -->|Bundled into| ["plugins/caveman/.codex-plugin/plugin.json"]
    [".claude-plugin/plugin.json"] -->|Resolves paths via| ["HOOK_ROOT Path Translation"]
```

Sources: [.claude-plugin/plugin.json:1-59](), [CLAUDE.md:95-102]()

For details, see [Claude Code & Codex Plugins](#3.2).

---

## Opencode, Cursor, Gemini & Other Providers

Beyond primary CLI hosts, Caveman integrates with alternative environments such as Opencode, Cursor, Gemini CLI, Hermes, and Continue. The unified installer leverages `installer/lib/provider-skills.js` to distribute `.skill` package bundles and inject configuration overlays into platform-specific directories [installer/lib/provider-skills.js:1-30]().

Opencode features dedicated plugin server scripts (`src/plugins/opencode/plugin.js` and `server.js`) that intercept agent communication loops, while other providers adopt structured skill folders adhering to the portable `.skill` archive format.

For details, see [Opencode, Cursor, Gemini & Other Providers](#3.3).

Sources: [installer/lib/provider-skills.js:1-45](), [CLAUDE.md:84-93]()

---

## Hook Scripts & Session State

Lifecycle scripts located in `src/hooks/` manage real-time session adaptation. The script `caveman-activate.js` handles `SessionStart` events by injecting required system prompts, while `caveman-mode-tracker.js` processes `UserPromptSubmit` events to enforce mode persistence [.claude-plugin/plugin.json:10-45]().

Configuration resolution is coordinated through `caveman-config.js`, maintaining active session stores, statusline badges, token usage tracking via `caveman-stats.js`, and checksum manifests to verify script integrity before execution [.claude-plugin/plugin.json:46-57]().

**System Mapping: Hook Lifecycle Execution**

```mermaid
sequenceDiagram
    participant Host as "AI Host Agent"
    participant Activate as ["src/hooks/caveman-activate.js"]
    participant Tracker as ["src/hooks/caveman-mode-tracker.js"]
    participant Stats as ["src/hooks/caveman-stats.js"]

    Host->>Activate: Trigger SessionStart
    Activate-->>Host: Inject Caveman Rules & Statusline
    Note over Host, Tracker: User inputs command or prompt
    Host->>Tracker: Trigger UserPromptSubmit
    Tracker-->>Host: Verify/Enforce Compression Mode
    Note over Host, Stats: Session terminates
    Host->>Stats: Trigger SessionEnd (--record)
    Stats-->>Host: Persist Token Metrics
```

Sources: [.claude-plugin/plugin.json:9-58](), [CLAUDE.md:78-78]()

For details, see [Hook Scripts & Session State](#3.4).

---

## pi-extension & Native Extensions

For deep runtime integration, Caveman supplies a native host extension package under `packages/pi-extension/`. This package implements provider interfaces (`provider.ts`), communication protocols (`protocol.ts`), session recovery utilities (`recovery.ts`), and lifecycle managers (`lifecycle.ts`). Bundled automatically via generation scripts, the native extension hooks directly into host execution loops to provide high-performance prompt compression and error recovery.

For details, see [pi-extension & Native Extensions](#3.5).

Sources: [CLAUDE.md:85-85]()

---

