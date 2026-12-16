<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 9 Hooks, Plugins, and Extensibility · fetched 2026-11-19 -->

# Hooks, Plugins, and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/hooks_sync.go](internal/cmd/hooks_sync.go)
- [internal/cmd/hooks_sync_test.go](internal/cmd/hooks_sync_test.go)
- [internal/cmd/plugin.go](internal/cmd/plugin.go)
- [internal/doctor/hooks_sync_check.go](internal/doctor/hooks_sync_check.go)
- [internal/doctor/hooks_sync_check_test.go](internal/doctor/hooks_sync_check_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/config_test.go](internal/hooks/config_test.go)
- [internal/hooks/installer.go](internal/hooks/installer.go)
- [internal/hooks/installer_concurrent_test.go](internal/hooks/installer_concurrent_test.go)
- [internal/hooks/installer_test.go](internal/hooks/installer_test.go)
- [internal/hooks/templates/opencode/gastown.js](internal/hooks/templates/opencode/gastown.js)
- [internal/plugin/recording.go](internal/plugin/recording.go)
- [internal/plugin/recording_test.go](internal/plugin/recording_test.go)
- [internal/plugin/scanner.go](internal/plugin/scanner.go)
- [internal/plugin/scanner_test.go](internal/plugin/scanner_test.go)
- [internal/plugin/types.go](internal/plugin/types.go)
- [plugins/github-sheriff/plugin.md](plugins/github-sheriff/plugin.md)
- [plugins/stuck-agent-dog/plugin.md](plugins/stuck-agent-dog/plugin.md)

</details>



Gas Town provides a robust extensibility model designed to integrate with diverse LLM runtimes and automate periodic maintenance tasks. The system is divided into two primary subsystems: **Hooks**, which handle low-level integration with agent runtimes (like Claude Code, Gemini, or OpenCode), and **Plugins**, which provide a framework for high-level automation and infrastructure "Dogs."

## Hooks System: LLM Runtime Integration

The Hooks system manages the integration between Gas Town and various LLM CLI tools. It ensures that agents have the correct context, environment variables, and safety guards regardless of which provider is being used.

### Core Architecture
Gas Town uses a centralized hook management strategy defined in `internal/hooks` [internal/hooks/config.go:1-5](). It manages a base configuration and applies per-role or per-rig overrides to generate the final settings files required by the agents (e.g., `.claude/settings.json`).

*   **Hook Templates**: Managed via the `hooks` package, these provide the skeletal structure for different providers [internal/hooks/installer.go:21-22]().
*   **Role-Awareness**: The system distinguishes between roles (e.g., `polecat`, `crew`, `mayor`) and applies specific overrides [internal/hooks/config.go:3-5](). It also differentiates between "autonomous" and "interactive" templates [internal/hooks/installer.go:41-44]().
*   **Merge Logic**: For Claude agents, the system preserves unknown fields during sync via an `Extra` map [internal/hooks/config.go:42-48](). It merges Gas Town's managed hooks section into the existing `settings.json` while keeping user customizations [internal/hooks/config.go:103-135]().
*   **Integrity Management**: The system uses `SettingsIntegrityError` to fail-closed if a settings file is malformed, preventing agents from running in an unmanaged state [internal/hooks/config.go:52-63]().

### LLM Runtime Interaction
The following diagram illustrates how the `HooksConfig` [internal/hooks/config.go:29-38]() translates into actual LLM runtime behavior.

**Diagram: Hook Integration Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["HooksConfig (struct)"] -- "marshals to" --> B[".claude/settings.json"]
        C["HookEntry (struct)"] -- "contains" --> D["Hook (struct)"]
    end

    subgraph "Natural Language Space (LLM Events)"
        B -- "triggers on" --> E["SessionStart"]
        B -- "triggers on" --> F["PreToolUse"]
        B -- "triggers on" --> G["Stop"]
        B -- "triggers on" --> K["UserPromptSubmit"]
    end

    E -- "executes" --> H["gt prime --hook"]
    F -- "executes" --> I["gt tap (Safety Guard)"]
    G -- "executes" --> J["gt done (Auto-save)"]

    style A stroke-dasharray: 5 5
    style B stroke-width: 2px
```
Sources: [internal/hooks/config.go:17-38](), [internal/hooks/installer.go:157-177](), [internal/cmd/hooks_sync.go:23-28]()

### Key Commands
*   `gt hooks sync`: Regenerates all agent hook/settings files across the workspace, supporting both Claude (JSON merge) and template-based agents [internal/cmd/hooks_sync.go:18-37]().
*   `gt hooks install`: Provisions initial hook/settings files for an agent based on its preset config [internal/hooks/installer.go:48-63]().

For details, see [Hooks System: LLM Runtime Integration](#9.1).

---

## Plugin System and External Tools

The Plugin system allows Gas Town to run periodic automation tasks. These are typically managed by "Dog" agents during the **Deacon** or **Witness** patrol cycles.

### Plugin Architecture
Plugins are defined by a `plugin.md` manifest containing TOML frontmatter [internal/plugin/scanner_test.go:10-27](). They can exist at the Town-level or Rig-level.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Gating** | Controls when a plugin runs (cooldown, cron, manual) | `Gate` [internal/plugin/scanner_test.go:16-18]() |
| **Execution** | Defines timeout and notification settings | `Execution` [internal/plugin/scanner_test.go:24-27]() |
| **Tracking** | Manages labels and daily digest inclusion | `Tracking` [internal/plugin/scanner_test.go:20-22]() |
| **Recording** | Persists run history as ephemeral beads | `Recorder` [internal/plugin/recording.go:41-48]() |

### Built-in Dog Plugins
Gas Town includes several standard plugins to maintain system health:
*   **stuck-agent-dog**: Detects crashed polecats and deacons by inspecting `tmux` session context and `pgrep` for agent processes [plugins/stuck-agent-dog/plugin.md:2-4]().
*   **github-sheriff**: Polls GitHub for open pull requests, categorizes them by "Easy win" vs "Needs review", and creates `ci-failure` beads [plugins/github-sheriff/plugin.md:2-4]().
*   **compactor-dog**: Manages database maintenance and wisp reaping [internal/plugin/recording.go:105-106]().

### Plugin Execution Flow
The `Scanner` discovers plugins [internal/plugin/scanner_test.go:277-283](), which are then executed based on their gate type. Results are recorded as ephemeral beads via the `Recorder` [internal/plugin/recording.go:52-60]().

**Diagram: Plugin Discovery and Execution**
```mermaid
graph LR
    subgraph "Filesystem (Code Space)"
        MD["plugin.md"]
        PCAT["polecats/ (dir)"]
    end

    subgraph "Logic (Code Space)"
        Scanner["Scanner.DiscoverAll()"]
        Gate["GateType (cooldown/cron)"]
        Recorder["Recorder.RecordRun()"]
    end

    subgraph "Agent Space (Natural Language)"
        Dog["Dog Agent"]
        Instr["Instructions (Markdown)"]
    end

    MD --> Scanner
    Scanner --> Gate
    Gate -- "if triggered" --> Dog
    Dog -- "reads" --> Instr
    Dog -- "logs result to" --> Recorder
    Recorder -- "creates" --> Bead["PluginRunBead"]
```
Sources: [internal/plugin/recording.go:52-79](), [internal/plugin/scanner_test.go:10-32](), [plugins/stuck-agent-dog/plugin.md:115-139]()

### Key Commands
*   `gt plugin list`: Shows all discovered plugins and their current status.
*   `gt plugin run <name>`: Manually triggers a plugin execution.

For details, see [Plugin System and External Tools](#9.2).

---

## Health and Integrity

To ensure extensibility doesn't lead to workspace rot, Gas Town includes dedicated diagnostic checks:
*   **HooksSyncCheck**: Verifies that all settings files (Claude, Gemini, etc.) match what `gt hooks sync` would generate [internal/doctor/hooks_sync_check.go:26-30](). It handles both JSON-merged Claude settings and template-based agents [internal/doctor/hooks_sync_check.go:53-90]().
*   **Integrity Errors**: The system uses `IsSettingsIntegrityError` to detect malformed settings during sync [internal/hooks/config.go:67-70]().
*   **Stuck Agent Detection**: The `stuck-agent-dog` plugin specifically inspects `tmux capture-pane` and `pgrep` to identify zombie sessions where the agent process has died but the session remains [plugins/stuck-agent-dog/plugin.md:145-152]().

Sources: [internal/hooks/config.go:52-70](), [internal/doctor/hooks_sync_check.go:46-50](), [plugins/stuck-agent-dog/plugin.md:145-162]()

---

