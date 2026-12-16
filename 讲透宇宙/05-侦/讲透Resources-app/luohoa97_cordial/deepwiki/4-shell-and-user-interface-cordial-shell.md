<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 4 Shell and User Interface (cordial-shell) · fetched 2026-11-16 -->

# Shell and User Interface (cordial-shell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/launch.rs](crates/cordial-shell/src/launch.rs)
- [crates/cordial-shell/src/lib.rs](crates/cordial-shell/src/lib.rs)
- [crates/cordial-shell/src/main.rs](crates/cordial-shell/src/main.rs)
- [crates/cordial-shell/src/settings.rs](crates/cordial-shell/src/settings.rs)
- [crates/cordial-shell/src/shell_config.rs](crates/cordial-shell/src/shell_config.rs)
- [crates/cordial-shell/src/window.rs](crates/cordial-shell/src/window.rs)

</details>



This page provides an overview of `cordial-shell`, the GTK4 and `libadwaita`-based launcher responsible for application entry routing, window management, preferences, and client launch orchestration. 

According to architectural principles (such as [ADR-002](../../../docs/adr/ADR-002-core-shell-and-ui-handoff.md)), the core shell acts as a lightweight bridge—managing the window, the initial launcher canvas (chooser), and a minimal settings fallback—while handing over extended UI responsibilities to user-space plugins at T3 [crates/cordial-shell/src/window.rs:1-8]().

---

## Architecture Overview

The shell binary (`cordial-shell`) is structured around a single-instance `GApplication` model (`io.github.luohoa97.Cordial`) [crates/cordial-shell/src/main.rs:98-103](). It handles CLI flags early (such as diagnostics and doctor checks) before initializing the graphical window hosting system.

```mermaid
graph TD
    subgraph "Natural Language Space: Shell Entry"
        CLI["CommandLineInvocation"]
        App["GApplicationSingleInstance"]
    end

    subgraph "Code Entity Space: cordial-shell"
        Main["crates/cordial-shell/src/main.rs"]
        Win["crates/cordial-shell/src/window.rs"]
        Launch["crates/cordial-shell/src/launch.rs"]
        Cfg["crates/cordial-shell/src/shell_config.rs"]
        Set["crates/cordial-shell/src/settings.rs"]
    end

    CLI -->|"--diagnostics / --doctor"| Main
    CLI -->|"Deep Link URL"| App
    App --> Main
    Main -->|"window::build"| Win
    Win -->|"launch::loader_path"| Launch
    Launch -->|"Spawns"| Run["cordial-run (Runtime)"]
    Cfg --> Set
```
Sources: `crates/cordial-shell/src/main.rs:105-145`, `crates/cordial-shell/src/window.rs:1-15`, `crates/cordial-shell/src/launch.rs:76-96`

---

## 4.1 Application Entry, Window and Launch

The entry point (`main.rs`) parses command-line flags prior to GTK initialization [crates/cordial-shell/src/main.rs:115-145] and sets up single-instance D-Bus forwarding for deep links [crates/cordial-shell/src/main.rs:98-103](). 

The window builder establishes the primary host window (`HostWindow`), embedding the chooser UI, profile switcher, and recovery notices [crates/cordial-shell/src/window.rs:1-42](). When a user initiates a game session, `launch.rs` locates the `cordial-run` loader sibling binary and spawns it as an isolated child process for crash isolation and profile locking compliance under [ADR-012] [crates/cordial-shell/src/launch.rs:36-96]().

For deep technical details, implementation specifics, and session directory management, see [Application Entry, Window and Launch](#4.1).

Sources: `crates/cordial-shell/src/main.rs:98-145`, `crates/cordial-shell/src/window.rs:1-52`, `crates/cordial-shell/src/launch.rs:36-96`

---

## 4.2 Settings, Profiles and Live Configuration

The shell maintains its own preferences via `ShellConfig` stored at `$XDG_CONFIG_HOME/cordial/shell.json` [crates/cordial-shell/src/shell_config.rs:1-18](). Appearance schemes (`Light`, `Dark`, `System`) are dynamically bridged to `libadwaita::StyleManager` and desktop portals [crates/cordial-shell/src/shell_config.rs:31-70]().

The settings fallback UI (`settings.rs`) provides a robust `AdwPreferencesDialog` allowing users to inspect plugin grants, adjust audio outputs, manage Roblox build targets, and recover from broken plugin updates [crates/cordial-shell/src/settings.rs:1-21]().

For deep technical details on instance claims, network egress rules, and live configuration updates, see [Settings, Profiles and Live Configuration](#4.2).

Sources: `crates/cordial-shell/src/settings.rs:1-21`, `crates/cordial-shell/src/shell_config.rs:1-70`

---

## 4.3 FastFlags and Client Settings

FastFlags govern engine behavior and experimental features. The shell manages the import and configuration of flag files (such as `flags.json`), allowing users to migrate settings from alternative launchers like Bloxstrap, Fishstrap, or Sober. 

These configurations are piped into the runtime engine to adjust graphics parameters, gamemodes, and logging channels.

For deep technical details and flag service plumbing, see [FastFlags and Client Settings](#4.3).

Sources: `crates/cordial-shell/src/main.rs:36`

---

## 4.4 WebView and Sign-in

When authentication challenges or in-experience web browsers are invoked, Cordial leverages `WebKitGTK` integration through feature-gated modules [crates/cordial-shell/src/main.rs:59-60](). The native bridge handles sign-in flows, cookie storage via system keyrings, and webview security policies.

For deep technical details on secure credential handling and mocktail-webview helpers, see [WebView and Sign-in](#4.4).

Sources: `crates/cordial-shell/src/main.rs:59-62`, `crates/cordial-shell/src/lib.rs:83-106`

---

## 4.5 Diagnostics, Doctor and Crash Reporting

Troubleshooting utilities are built directly into the core binary. Invoking `cordial-shell --diagnostics` or `cordial-shell --doctor` performs automated environmental checks—including Vulkan device probing, OpenXR/VR validation, X11 session notices, and freeze recovery surveys [crates/cordial-shell/src/main.rs:117-143]().

For deep technical details on crash log capture, crash screens, and Vulkan probing, see [Diagnostics, Doctor and Crash Reporting](#4.5).

Sources: `crates/cordial-shell/src/main.rs:117-143`

---

