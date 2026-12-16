<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 6 CLI and User Interfaces · fetched 2026-11-16 -->

# CLI and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/cli/main.py](mobilerun/cli/main.py)

</details>



The `mobilerun` system provides a robust command-line ecosystem designed for both direct interaction and automated scripting. It centers around a primary CLI entry point for executing natural language tasks and a Terminal User Interface (TUI) for a more interactive, dashboard-like experience.

### CLI Overview

The `mobilerun` CLI is the primary interface for controlling mobile devices. It allows users to execute tasks using natural language, manage device connections, and perform low-level diagnostic operations. The CLI structure is hierarchical, with specialized subcommands for device manipulation and macro management.

The CLI is built using `click` and serves as the entry point for the `MobileAgent` workflow [mobilerun/cli/main.py:16-22](). It handles configuration loading, environment overrides, and event dispatching to the user's terminal [mobilerun/cli/main.py:133-154]().

#### Primary Command Structure
The CLI follows a standard command pattern: `mobilerun [OPTIONS] COMMAND [ARGS]...`.

| Command | Description |
| :--- | :--- |
| `run` | Executes a natural language task on the connected device. |
| `setup` | Installs the necessary Portal APK and services on an Android device. |
| `configure` | Launches an interactive wizard to set up providers and keys. |
| `devices` | Lists all currently connected Android and iOS devices. |
| `device` | Subcommand group for direct hardware actions (tap, swipe, ui). |
| `macro` | Subcommand group for recording and replaying interaction sequences. |
| `tui` | Launches the interactive Terminal User Interface. |

For a complete list of commands and their specific flags, see [CLI Command Reference](#6.1).

**Sources:**
- [mobilerun/cli/main.py:101-127]() - Definition of the `run_command` logic.
- [mobilerun/cli/main.py:31-60]() - Import of various command modules and utilities.

---

### Terminal User Interface (TUI)

The `mobilerun tui` command launches a Textual-based interactive application. This interface is designed for users who prefer a persistent dashboard over single-shot CLI commands. It provides real-time visualization of the agent's reasoning process, device screen updates, and an integrated settings panel.

The TUI bridges the gap between the "Natural Language Space" (where the user types instructions) and the "Code Entity Space" (where the `MobileAgent` and `DeviceDriver` operate) by providing a visual log of state transitions and tool executions.

#### TUI Components
- **Agent Log:** Displays the live stream of `ResultEvent` and `MobileAgentState` updates.
- **Device Preview:** Shows the current screen state of the connected device.
- **Settings Panel:** Allows for hot-swapping LLM models and toggling "Reasoning" vs "Fast" modes without restarting the process.

For details on the TUI architecture and widget system, see [Terminal User Interface (TUI)](#6.2).

**Sources:**
- [mobilerun/cli/main.py:22]() - Import of `ResultEvent` used in UI feedback.
- [mobilerun/cli/main.py:36]() - Import of `EventHandler` for CLI/TUI feedback.

---

### Interface Architecture

The following diagram illustrates how the CLI and TUI interfaces interact with the core `MobileAgent` and the underlying device drivers.

**Diagram: CLI/TUI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["mobilerun CLI (click)"]
        TUI["mobilerun TUI (textual)"]
    end

    subgraph "Core Logic (Code Entity Space)"
        MA["MobileAgent [mobilerun/agent/mobile_agent.py]"]
        EH["EventHandler [mobilerun/cli/event_handler.py]"]
        CL["ConfigLoader [mobilerun/config_manager/loader.py]"]
    end

    subgraph "Hardware Abstraction"
        DD["DeviceDriver [mobilerun/tools/driver/base.py]"]
        AD["AndroidDriver [mobilerun/tools/driver/android.py]"]
        ID["IOSDriver [mobilerun/tools/driver/ios.py]"]
    end

    CLI -->|Invokes| MA
    TUI -->|Invokes| MA
    MA -->|Dispatches Events| EH
    EH -->|Updates| CLI
    EH -->|Updates| TUI
    MA -->|Loads| CL
    MA -->|Commands| DD
    DD --> AD
    DD --> ID
```

**Sources:**
- [mobilerun/cli/main.py:101-133]() - CLI invocation of `ConfigLoader` and `MobileAgent`.
- [mobilerun/cli/event_handler.py:1-50]() - Logic for processing agent events for display.
- [mobilerun/tools/driver/base.py:1-20]() - Definition of the base `DeviceDriver` interface.

---

### Key Sub-Pages

- **[CLI Command Reference](#6.1)**: Detailed documentation for every command, including OAuth login flows for OpenAI, Gemini, and Anthropic, and the `doctor` diagnostic tool.
- **[Terminal User Interface (TUI)](#6.2)**: Deep dive into the Textual app structure, the command palette, and how to customize the TUI layout.

---

