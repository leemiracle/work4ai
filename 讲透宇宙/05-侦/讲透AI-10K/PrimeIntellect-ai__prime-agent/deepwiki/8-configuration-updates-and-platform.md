<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 8 Configuration, Updates, and Platform · fetched 2026-11-19 -->

# Configuration, Updates, and Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/command_registry.rs](crates/pa-cli/src/command_registry.rs)
- [crates/pa-cli/src/installer_update.rs](crates/pa-cli/src/installer_update.rs)
- [crates/pa-cli/src/mcp_command.rs](crates/pa-cli/src/mcp_command.rs)
- [crates/pa-cli/src/public_command.rs](crates/pa-cli/src/public_command.rs)
- [crates/pa-cli/tests/installer_update_e2e.rs](crates/pa-cli/tests/installer_update_e2e.rs)
- [crates/pa-cli/tests/settings_mcp_save.rs](crates/pa-cli/tests/settings_mcp_save.rs)
- [crates/pa-core/src/platform/shell.rs](crates/pa-core/src/platform/shell.rs)
- [crates/pa-core/src/settings/interactive_settings.rs](crates/pa-core/src/settings/interactive_settings.rs)
- [crates/pa-core/src/settings/mod.rs](crates/pa-core/src/settings/mod.rs)
- [crates/pa-core/src/settings/persistence_tests.rs](crates/pa-core/src/settings/persistence_tests.rs)
- [crates/pa-core/src/update/installer.rs](crates/pa-core/src/update/installer.rs)

</details>



## Purpose and scope

This page connects three cross-cutting concerns: settings and paths, the update funnel, and platform-specific behavior and telemetry. It is an overview; implementation details are covered in the child pages linked below. [crates/pa-core/src/settings/mod.rs:1-21]() [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-core/src/platform/shell.rs:1-4]()

Sources: [crates/pa-core/src/settings/mod.rs:1-21]() [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-core/src/platform/shell.rs:1-4]()

---

## Configuration: Settings and Paths

`pa-core` exposes typed settings, storage abstractions, and `SettingsManager`. Settings include user-facing preferences such as the update channel, transport, compaction, and thinking level. Interactive settings accessors read effective settings and persist individual preferences to global scope. [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-core/src/settings/interactive_settings.rs:1-4]()

The CLI’s MCP management also reads and modifies the global `settings.json` document, using the settings storage lock for coordinated updates. These settings and path concerns establish the persistent configuration context used by other subsystems. [crates/pa-cli/src/mcp_command.rs:77-125]()

For details on settings types and storage, configuration paths, lock directories, filesystem helpers, and auth locations, see [Settings and Paths](#8.1).

Sources: [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-core/src/settings/interactive_settings.rs:1-4]() [crates/pa-cli/src/mcp_command.rs:77-125]()

---

## Update Funnel: Installer, Channels, and Migration

`prime-agent update` and the TUI’s `/update` use an installer-takeover funnel: the CLI fetches and runs the installer for the resolved channel, while the installer script owns the installation transition. The documented contract preserves `~/.prime/agent`, including shared sessions and configuration. [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:1-10]()

The update command resolves stable or nightly channel selection from command options, saved settings, install metadata, or the running version. A regular update checks for Homebrew-managed installs and directs those users to the package manager; `--check` remains available. [crates/pa-cli/src/installer_update.rs:31-66]() [crates/pa-cli/src/installer_update.rs:84-100]()

For update checks, downloads, rollback, supervisor restart coordination, and legacy migration details, see [Update and Migration Flow](#8.2).

Sources: [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:1-10]() [crates/pa-cli/src/installer_update.rs:31-66]() [crates/pa-cli/src/installer_update.rs:84-100]()

---

## Platform Abstractions and Telemetry

Platform-specific behavior is encapsulated in platform modules. For example, `pa-core::platform::shell` resolves shell programs differently on Unix and Windows, while allowing a configured custom shell path. [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-core/src/platform/shell.rs:15-36]() [crates/pa-core/src/platform/shell.rs:39-109]()

Telemetry is exposed as a CLI command, and the update flow consults the telemetry setting before recording a Homebrew update refusal. The command’s help text describes pseudonymous usage and performance metrics and states that prompts, responses, tool content, file paths, and repository data are not sent. For the broader platform and telemetry architecture, see [Platform Abstractions and Telemetry](#8.3). [crates/pa-cli/src/command_registry.rs:119-125]() [crates/pa-cli/src/installer_update.rs:98-129]()

Sources: [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-core/src/platform/shell.rs:15-36]() [crates/pa-core/src/platform/shell.rs:39-109]() [crates/pa-cli/src/command_registry.rs:119-125]() [crates/pa-cli/src/installer_update.rs:98-129]()

---

## Relationship Between Configuration, Updates, and Platform

Settings can influence update channel selection and telemetry behavior. The update runner consults `SettingsManager` for the saved update channel and telemetry preference; the installer module resolves its URL and install prefix using installer-specific environment variables and defaults. [crates/pa-cli/src/installer_update.rs:31-40]() [crates/pa-cli/src/installer_update.rs:51-75]() [crates/pa-cli/src/installer_update.rs:98-114]() [crates/pa-core/src/update/installer.rs:66-112]()

The diagrams map these user-facing concepts to code entities and show the visible connections between settings, update routing, and platform-specific shell resolution. [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-cli/src/installer_update.rs:84-153]() [crates/pa-core/src/update/installer.rs:66-112]() [crates/pa-core/src/platform/shell.rs:39-109]()

Sources: [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-cli/src/installer_update.rs:84-153]() [crates/pa-core/src/update/installer.rs:66-112]() [crates/pa-core/src/platform/shell.rs:39-109]()

### Settings and update concepts mapped to code entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrefs["User preferences"]
        UpdateChoice["Update channel choice"]
        UpdateAction["Run update"]
        PlatformShell["Platform-specific shell selection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SettingsTypes["pa_core::settings::Settings"]
        SettingsManager["pa_core::settings::SettingsManager"]
        UpdateOptions["pa_cli::installer_update::UpdateOptions"]
        UpdateChannel["pa_core::settings::UpdateChannel"]
        RunUpdate["pa_cli::installer_update::run()"]
        Installer["pa_core::update::installer::run_installer()"]
        ShellConfig["pa_core::platform::shell::get_shell_config()"]
    end

    UserPrefs --> SettingsTypes
    UserPrefs --> SettingsManager
    UpdateChoice --> UpdateOptions
    UpdateChoice --> UpdateChannel
    UpdateAction --> RunUpdate
    RunUpdate --> Installer
    PlatformShell --> ShellConfig
```

Sources: [crates/pa-core/src/settings/mod.rs:14-21]() [crates/pa-cli/src/installer_update.rs:21-29]() [crates/pa-cli/src/installer_update.rs:84-153]() [crates/pa-core/src/update/installer.rs:66-85]() [crates/pa-core/src/platform/shell.rs:39-46]() [crates/pa-core/src/platform/shell.rs:75-84]()

### Code entities and their cross-cutting connections

```mermaid
flowchart TD
    SettingsManager["SettingsManager"]
    SavedChannel["saved_channel()"]
    UpdateChannel["update_channel()"]
    Run["run()"]
    InstallerUrl["installer_script_url()"]
    InstallPrefix["install_prefix()"]
    ShellResolver["get_shell_config()"]
    TelemetrySetting["telemetry_disabled()"]
    TelemetryEvent["pa_telemetry::UpdateHomebrewRefusal"]

    SettingsManager --> SavedChannel
    SavedChannel --> UpdateChannel
    UpdateChannel --> Run
    Run --> InstallerUrl
    Run --> InstallPrefix
    Run --> TelemetrySetting
    TelemetrySetting --> TelemetryEvent
    ShellResolver --> PlatformShell["Platform shell selection"]
```

Sources: [crates/pa-cli/src/installer_update.rs:31-75]() [crates/pa-cli/src/installer_update.rs:84-129]() [crates/pa-core/src/update/installer.rs:66-112]() [crates/pa-core/src/platform/shell.rs:39-109]()

---

## Child Pages

- **[Settings and Paths](#8.1)** — Settings manager, storage and types; client settings; config paths and lock directories; atomic filesystem helpers; auth storage locations. [crates/pa-core/src/settings/mod.rs:1-21]()
- **[Update and Migration Flow](#8.2)** — Installer-takeover updates, channels, checking and rollback, Homebrew refusal, supervisor restart coordination, and legacy migration. [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:84-100]()
- **[Platform Abstractions and Telemetry](#8.3)** — Platform modules, process handling, Windows named pipes, file limits, trace upload, telemetry events and installation IDs, and daily stats. [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-cli/src/command_registry.rs:119-125]()

Sources: [crates/pa-core/src/settings/mod.rs:1-21]() [crates/pa-core/src/update/installer.rs:1-12]() [crates/pa-cli/src/installer_update.rs:84-100]() [crates/pa-core/src/platform/shell.rs:1-4]() [crates/pa-cli/src/command_registry.rs:119-125]()

---

