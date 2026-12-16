<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 7 LLM Agent Integration · fetched 2026-11-19 -->

# LLM Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/supported-agents.md](docs/guide/getting-started/supported-agents.md)
- [hooks/codex/README.md](hooks/codex/README.md)
- [hooks/pi/README.md](hooks/pi/README.md)
- [src/hooks/README.md](src/hooks/README.md)
- [src/hooks/constants.rs](src/hooks/constants.rs)
- [src/hooks/mod.rs](src/hooks/mod.rs)
- [tests/omp_init_test.rs](tests/omp_init_test.rs)

</details>



This parent page serves as a comprehensive guide to integrating RTK with AI coding assistants—including Claude Code, Cursor, GitHub Copilot, Gemini CLI, Codex CLI, Factory Droid, Mistral Vibe, Google Antigravity, OpenCode, Pi, Oh My Pi, Hermes, and more. RTK intercepts tool invocation events and transparently rewrites raw CLI commands (e.g., `cargo test`) to their RTK equivalents (`rtk cargo test`), reducing bash output bytes by 60–90% without modifying user workflows.

For deep technical details, refer to the child pages covering the hook system architecture, installation flags, settings verification, awareness files, uninstallation, and plugin integrations.

**Covered Topics:**
- [Hook System Architecture](#7.1) — Two-level execution model, thin delegates, exit code contracts, and fail-open guarantees.
- [Installation Modes (rtk init)](#7.2) — Command flags and target-specific installers in `src/hooks/init/`.
- [Settings Files and Integrity Verification](#7.3) — Automatic patching, backups, idempotency, and SHA-256 runtime validation via `integrity.rs`.
- [Awareness Files and Suggest Hook](#7.4) — Advisory instruction injection (`rtk-awareness.md`) and non-destructive fallbacks.
- [Uninstallation](#7.5) — Complete cleanup of hooks, settings entries, and awareness blocks.
- [Plugin Integrations (OpenCode, Pi, Hermes, openclaw)](#7.6) — TypeScript extensions and Python plugins for secondary agents.

Sources: [docs/guide/getting-started/supported-agents.md:8-15](), [src/hooks/README.md:1-10]()

---

## Hook System Architecture <a name="7.1"></a>

RTK uses a **two-level architecture** where lightweight agent-facing delegates (shell scripts, TypeScript, or Python plugins) invoke the core `rtk rewrite` Rust binary [docs/guide/getting-started/supported-agents.md:16-25](). The central registry in `src/discover/registry.rs` acts as the single source of truth for command matching and rewriting [src/hooks/README.md:7-11](). Hooks adhere to a strict exit code contract (`0` for rewrite/allow, `1` for passthrough) and a fail-open design where hook exceptions never block agent execution [hooks/pi/README.md:20]().

**Diagram: PreToolUse Hook Flow**

```mermaid
sequenceDiagram
    participant Agent as "LLMAgent"
    participant Hook as "rtk-rewrite"
    participant Rewrite as "rewrite_cmd.rs"
    participant Registry as "src/discover/registry.rs"
    
    Agent->>Hook: "PreToolUse {command: 'cargo test'}"
    Hook->>Rewrite: "rtk rewrite 'cargo test'"
    Rewrite->>Registry: "rewrite_command('cargo test')"
    alt "Match Found"
        Registry-->>Rewrite: "'rtk cargo test'"
        Rewrite-->>Hook: "exit 0, stdout='rtk cargo test'"
        Hook-->>Agent: "updatedInput: rtk cargo test"
    else "No Match"
        Registry-->>Rewrite: "exit 1"
        Rewrite-->>Hook: "exit 1"
        Hook-->>Agent: "Passthrough original command"
    end
```
Sources: [src/hooks/README.md:10-17](), [docs/guide/getting-started/supported-agents.md:16-25]()

**Diagram: Natural Language Space to Code Entity Space (Hook Pipeline)**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Rewrite my git status command'"]
        NL2["'Check tool permissions'"]
    end

    subgraph "Code Entity Space"
        HScript["hooks/claude/rtk-rewrite.sh"]
        HPython["hooks/hermes/rtk-rewrite/__init__.py"]
        RwCmd["src/hooks/rewrite_cmd.rs"]
        Perms["src/hooks/permissions.rs"]
        Reg["src/discover/registry.rs"]
        HCmd["src/hooks/hook_cmd.rs"]
    end

    NL1 --> HScript
    NL1 --> HPython
    HScript & HPython --> RwCmd
    RwCmd --> Perms
    RwCmd --> Reg
    Reg --> HCmd
    Perms -- "PermissionVerdict" --> RwCmd
```
Sources: [src/hooks/README.md:14-16](), [hooks/README.md:5-9]()

For complete details, see [Hook System Architecture](#7.1).

---

## Installation Modes (rtk init) <a name="7.2"></a>

The `rtk init` command manages the installation of hooks across supported coding assistants using modular installers located in `src/hooks/init/` [src/hooks/README.md:9-10](). Flags such as `--global`, `--local`, `--agent`, `--auto-patch`, `--no-patch`, `--dry-run`, and `--hook-only` control whether installations are project-scoped or system-wide, and how configuration files are updated.

| Flag / Option | Target Agent / Behavior |
|---|---|
| `--global` | Installs system-wide configurations and hooks in user home directories |
| `--agent claude` | Installs Claude Code hook integration (`PreToolUse`) [src/hooks/constants.rs:8-16]() |
| `--agent cursor` | Installs Cursor hook (`preToolUse`) [docs/guide/getting-started/supported-agents.md:35-105]() |
| `--agent copilot` | Installs GitHub Copilot hook configuration [docs/guide/getting-started/supported-agents.md:109-115]() |
| `--agent trae` | Installs Trae native `RunCommand` hook [docs/guide/getting-started/supported-agents.md:78-85]() |
| `--agent pi` | Installs Pi TypeScript extension [docs/guide/getting-started/supported-agents.md:143-151]() |
| `--agent hermes` | Installs Hermes Python plugin [docs/guide/getting-started/supported-agents.md:41-140]() |
| `--auto-patch` | Automatically approves configuration file modifications |
| `--dry-run` | Previews installation changes without modifying the filesystem |

Sources: [src/hooks/README.md:21-39](), [docs/guide/getting-started/supported-agents.md:61-152]()

For details, see [Installation Modes (rtk init)](#7.2).

---

## Settings Files and Integrity Verification <a name="7.3"></a>

RTK automatically patches agent configuration files (such as `settings.json` and `hooks.json`) while maintaining strict idempotency and atomic file writes (`tempfile + rename`) [src/hooks/README.md:66-68](). Backups (`.bak`) are created prior to modification [src/hooks/README.md:68](). 

To ensure security, RTK utilizes:
- **Hook Integrity**: `integrity::store_hash()` saves SHA-256 hook checksums to read-only paths (e.g., `~/.claude/hooks/.rtk-hook.sha256`), while `integrity::runtime_check()` validates them on execution [src/hooks/README.md:41-46]().
- **Verification**: `rtk verify` reports the exact integrity state (`Verified`, `Tampered`, `NoBaseline`, `NotInstalled`, or `OrphanedHash`) [src/hooks/README.md:49-55]().
- **Trust Management**: `trust.rs` gates project-local TOML filter execution against unverified repositories [src/hooks/README.md:16]().

Sources: [src/hooks/README.md:41-68]()

For details, see [Settings Files and Integrity Verification](#7.3).

---

## Awareness Files and Suggest Hook <a name="7.4"></a>

To inform LLM agents of its capabilities without forcing auto-rewrites on unsupported platforms, RTK injects awareness documentation (`rtk-awareness.md` levels) into files like `CLAUDE.md`, `AGENTS.md`, or agent rules files [docs/guide/getting-started/supported-agents.md:50-54](). 

For agents lacking transparent interception capabilities, RTK provides advisory mechanisms like `rtk-suggest.sh` or emits exit code `3` during rewrites, prompting the model to use optimized commands [hooks/pi/README.md:21]().

Sources: [docs/guide/getting-started/supported-agents.md:50-54](), [hooks/pi/README.md:21]()

For details, see [Awareness Files and Suggest Hook](#7.4).

---

## Uninstallation <a name="7.5"></a>

Complete removal of RTK integration is handled via `rtk init --uninstall`. This flag triggers cleanups across all registered agent scopes:
- Removes hook scripts, SHA-256 checksum tracking files, and injected rules [src/hooks/README.md:31]().
- Reverts `settings.json` and `hooks.json` entries back to their pre-installation states.
- Preserves user-modified files unless `--auto-patch` forces removal, raising descriptive errors if shared ownership (e.g., Pi and Oh My Pi extensions) requires manual verification [hooks/pi/README.md:40]().

Sources: [src/hooks/README.md:31](), [hooks/pi/README.md:40]()

For details, see [Uninstallation](#7.5).

---

## Plugin Integrations (OpenCode, Pi, Hermes, openclaw) <a name="7.6"></a>

Secondary agents integrate through native TypeScript extensions or Python plugins rather than shell wrapper scripts. 

- **OpenCode Plugin**: Deployed at `~/.config/opencode/plugins/rtk.ts`, registering hooks for OpenCode 2.0 (`execute.before`) and 1.x (`tool.execute.before`) [docs/guide/getting-started/supported-agents.md:37-139]().
- **Pi / Oh My Pi Extension**: Deployed at `.pi/extensions/rtk.ts` (project) or `~/.pi/agent/extensions/rtk.ts` (global), intercepting `tool_call` events [docs/guide/getting-started/supported-agents.md:39-151]().
- **Hermes Plugin**: Deployed at `~/.hermes/plugins/rtk-rewrite/` as a Python plugin intercepting terminal commands [docs/guide/getting-started/supported-agents.md:41-140]().

**Diagram: Natural Language Space to Code Entity Space (Plugin Routing)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentPrompt["'Execute bash command via plugin'"]
    end

    subgraph "Code Entity Space"
        OpenCodeTS["hooks/opencode/rtk.ts"]
        PiTS["hooks/pi/rtk.ts"]
        HermesPy["hooks/hermes/rtk-rewrite/__init__.py"]
        EngineReg["src/discover/registry.rs"]
    end

    AgentPrompt --> OpenCodeTS
    AgentPrompt --> PiTS
    AgentPrompt --> HermesPy
    OpenCodeTS --> EngineReg
    PiTS --> EngineReg
    HermesPy --> EngineReg
```
Sources: [docs/guide/getting-started/supported-agents.md:37-41](), [hooks/pi/README.md:17-24]()

For details, see [Plugin Integrations (OpenCode, Pi, Hermes, openclaw)](#7.6).

---

