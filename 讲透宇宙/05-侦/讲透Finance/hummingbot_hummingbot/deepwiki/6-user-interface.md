<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 6 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/custom_widgets.py](hummingbot/client/ui/custom_widgets.py)
- [hummingbot/client/ui/hummingbot_cli.py](hummingbot/client/ui/hummingbot_cli.py)
- [hummingbot/client/ui/keybindings.py](hummingbot/client/ui/keybindings.py)
- [hummingbot/client/ui/layout.py](hummingbot/client/ui/layout.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/client/ui/style.py](hummingbot/client/ui/style.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/client/ui/test_style.py](test/hummingbot/client/ui/test_style.py)

</details>



**Purpose**: This document describes Hummingbot's user interface system, including the terminal-based command-line interface (CLI), layout components, command parsing, input handling, and application launch modes.

**Scope**: Covers the `HummingbotCLI` class, UI layout management, command system, and both interactive and headless modes. For information about specific commands and their implementations, see the [Commands Reference](#6.3) page. For application startup and initialization, see [Application Launch and Lifecycle](#6.2).

---

## Architecture Overview

The user interface system is organized into several layers that work together to provide an interactive command-line experience:

```mermaid
graph TB
    subgraph "User Interface Layer"
        Entry["hummingbot_quickstart.py<br/>Entry Point"]
        CLI["HummingbotCLI<br/>Main UI Application"]
        App["HummingbotApplication<br/>Application Core"]
    end
    
    subgraph "UI Components"
        Layout["Layout System<br/>layout.py"]
        Parser["ThrowingArgumentParser<br/>Command Parser"]
        Completer["HummingbotCompleter<br/>Auto-completion"]
        Style["Style System<br/>Colors and Formatting"]
    end
    
    subgraph "Display Panes"
        Output["Output Pane<br/>Main Display"]
        Input["Input Field<br/>Command Entry"]
        Logs["Log Pane<br/>System Logs"]
        Timer["Timer/Status<br/>Runtime Info"]
        Tabs["Tab System<br/>Additional Views"]
    end
    
    subgraph "Command System"
        Commands["Command Classes<br/>StartCommand, StopCommand, etc."]
        Gateway["Gateway Commands<br/>gateway_command.py"]
        Config["Config Commands<br/>config_command.py"]
    end
    
    subgraph "Input Processing"
        Keybindings["Key Bindings<br/>Keyboard Shortcuts"]
        Validation["Input Validation<br/>config_validators.py"]
    end
    
    Entry -->|creates| App
    App -->|initializes| CLI
    CLI -->|uses| Layout
    CLI -->|uses| Parser
    CLI -->|uses| Completer
    CLI -->|uses| Style
    
    Layout -->|creates| Output
    Layout -->|creates| Input
    Layout -->|creates| Logs
    Layout -->|creates| Timer
    Layout -->|creates| Tabs
    
    Parser -->|routes to| Commands
    Commands -->|includes| Gateway
    Commands -->|includes| Config
    
    Input -->|processes via| Keybindings
    Input -->|validates via| Validation
    
    App -->|handles commands| Commands
```

**Sources**: [hummingbot/client/hummingbot_application.py:39-105](), [hummingbot/client/ui/hummingbot_cli.py:52-140](), [hummingbot/client/ui/layout.py:1-100]()

---

## HummingbotCLI - Main Interface Class

The `HummingbotCLI` class is the central UI component that manages the terminal interface using `prompt_toolkit`. It provides a multi-pane layout with interactive command input.

### Core Components

```mermaid
graph LR
    subgraph "HummingbotCLI Class"
        Init["__init__<br/>Initialization"]
        Layout["Layout Components"]
        App["prompt_toolkit.Application"]
        EventLoop["asyncio Event Loop"]
    end
    
    subgraph "Key Properties"
        InputField["input_field<br/>TextArea"]
        OutputField["output_field<br/>TextArea"]
        LogField["log_field<br/>TextArea"]
        Timer["timer<br/>Status Display"]
        Tabs["command_tabs<br/>Tab System"]
    end
    
    subgraph "Core Methods"
        Run["run<br/>Start UI Loop"]
        Log["log<br/>Output Messages"]
        Clear["clear_input<br/>Reset Input"]
    end
    
    Init -->|creates| Layout
    Init -->|configures| App
    Layout -->|includes| InputField
    Layout -->|includes| OutputField
    Layout -->|includes| LogField
    Layout -->|includes| Timer
    Layout -->|includes| Tabs
    
    App -->|runs on| EventLoop
    Run -->|starts| App
```

### Initialization Flow

The CLI is initialized with configuration, input handler, key bindings, and completer:

| Component | Type | Purpose |
|-----------|------|---------|
| `client_config_map` | `ClientConfigAdapter` | Global configuration settings |
| `input_handler` | `Callable` | Processes user commands (usually `HummingbotApplication._handle_command`) |
| `bindings` | `KeyBindings` | Keyboard shortcuts |
| `completer` | `HummingbotCompleter` | Auto-completion support |
| `command_tabs` | `Dict[str, CommandTab]` | Tab system for additional views |

The `HummingbotCLI._init_ui_components` in the main application orchestrates this setup.

**Sources**: [hummingbot/client/ui/hummingbot_cli.py:52-140](), [hummingbot/client/hummingbot_application.py:95-105]()

---

## UI Layout System

The layout system organizes the terminal into distinct panes using `prompt_toolkit` containers. The layout is dynamically generated based on configuration and active tabs.

### Layout Structure

```mermaid
graph TB
    Root["Root Container<br/>FloatContainer"]
    
    subgraph "Main Layout - HSplit"
        Top["Top Section<br/>Output + Tabs"]
        Middle["Middle Section<br/>Timer + Process Monitor"]
        Bottom["Bottom Section<br/>Input Field"]
    end
    
    subgraph "Top Section - VSplit"
        OutputPane["Output Pane<br/>create_output_field"]
        LogPane["Log Pane<br/>create_log_field"]
    end
    
    Root -->|contains| Top
    Root -->|contains| Middle
    Root -->|contains| Bottom
    
    Top -->|left| OutputPane
    Top -->|right| LogPane
```

### Pane Details

| Pane | Purpose |
|------|---------|
| **Output Pane** | Main display area for command results, status reports, and help text. |
| **Input Field** | Command entry area with real-time auto-completion and syntax highlighting. |
| **Log Pane** | Real-time display of system logs and debug messages. |
| **Timer** | Displays bot runtime and current connection status. |
| **Process Monitor** | Displays CPU and memory usage of the Hummingbot process. |

**Sources**: [hummingbot/client/ui/layout.py:1-150](), [hummingbot/client/ui/hummingbot_cli.py:52-140]()

---

## Command System

The command system uses a specialized argument parser to route user input to specific command implementations. Commands are organized as mixin classes that are inherited by `HummingbotApplication`.

### Command Parser Architecture

```mermaid
graph TB
    subgraph "Parser Layer"
        Parser["ThrowingArgumentParser<br/>Custom ArgumentParser"]
        Subparsers["Subparsers<br/>Command-specific definitions"]
    end
    
    subgraph "Command Classes"
        Start["StartCommand<br/>start_command.py"]
        Stop["StopCommand<br/>stop_command.py"]
        Config["ConfigCommand<br/>config_command.py"]
        Gateway["GatewayCommand<br/>gateway_command.py"]
        Create["CreateCommand<br/>create_command.py"]
    end
    
    subgraph "HummingbotApplication"
        App["HummingbotApplication<br/>Inherits mixins"]
        Handler["_handle_command<br/>Entry point for strings"]
    end
    
    Parser -->|defines| Subparsers
    Subparsers -->|routes to| Start
    Subparsers -->|routes to| Stop
    
    Start -.->|inherited by| App
    App -->|calls| Handler
    Handler -->|executes| Start
```

### Command Loading

The `load_parser` function defines the grammar for all CLI commands. It uses `ThrowingArgumentParser` to ensure errors are handled within the CLI rather than exiting the process.

| Command | Key Arguments | File Reference |
|---------|---------------|----------------|
| `start` | `--v2` | [hummingbot/client/ui/parser.py:72-77]() |
| `config` | `key`, `value` | [hummingbot/client/ui/parser.py:67-70]() |
| `balance` | `limit`, `paper` | [hummingbot/client/ui/parser.py:61-65]() |
| `gateway` | `allowance`, `approve`, `balance`, `config`, `connect`, `list` | [hummingbot/client/ui/parser.py:103-159]() |
| `create` | `--v2-config`, `--controller-config` | [hummingbot/client/ui/parser.py:48-51]() |

For details, see [Command Line Interface](#6.1).

**Sources**: [hummingbot/client/ui/parser.py:11-159](), [hummingbot/client/hummingbot_application.py:164-209](), [hummingbot/client/command/__init__.py:1-10]()

---

## Input Handling and Completion

The `HummingbotCompleter` provides context-aware tab completion. It dynamically fetches available options based on the current command state.

### Completion Sources

| Completer Type | Data Source |
|----------------|-------------|
| **Exchange Names** | `AllConnectorSettings.get_exchange_names()` |
| **Strategy Configs** | `file_name_list` from `STRATEGIES_CONF_DIR_PATH` |
| **Trading Pairs** | `TradingPairFetcher` (fetched from exchanges) |
| **Gateway Chains** | `GATEWAY_CHAINS` constant |
| **V2 Controllers** | `os.walk` on `CONTROLLERS_PATH` |

**Sources**: [hummingbot/client/ui/completer.py:40-117](), [hummingbot/core/utils/trading_pair_fetcher.py:12-65]()

---

## Application Launch and Lifecycle

Hummingbot supports several launch paths, including a standard interactive mode and a headless mode for server deployments.

### Launch Modes

| Mode | Trigger | Behavior |
|------|---------|----------|
| **Interactive** | Default | Initializes `HummingbotCLI` and starts the `prompt_toolkit` event loop. |
| **Headless** | `--headless` flag | Skips UI initialization; output is directed to logs and MQTT. |
| **Quickstart** | `-f` or `-c` flags | Automatically starts a specific strategy upon launch. |

### Lifecycle Flow

1. **Initialization**: `HummingbotApplication` creates `TradingCore` and loads configuration.
2. **UI Setup**: If not headless, `_init_ui_components` creates the parser and CLI.
3. **Start Check**: `StartCommand.start_check` validates strategy configuration and gateway readiness.
4. **Execution**: The `Clock` starts ticking, and the strategy logic begins.
5. **Shutdown**: `StopCommand` halts the strategy, and `ExitCommand` cleans up resources.

For details, see [Application Launch and Lifecycle](#6.2).

**Sources**: [hummingbot/client/hummingbot_application.py:59-94](), [hummingbot/client/command/start_command.py:50-147]()

---

## Configuration Interface

The `ConfigCommand` provides the `config` CLI command to view and modify settings at runtime.

### Config Interaction

```mermaid
graph LR
    subgraph "CLI"
        Input["config [key] [value]"]
    end
    
    subgraph "Config Logic"
        CC["ConfigCommand"]
        Adapter["ClientConfigAdapter"]
        Map["ClientConfigMap"]
    end
    
    subgraph "Persistence"
        YML["conf_client.yml"]
    end
    
    Input --> CC
    CC --> Adapter
    Adapter --> Map
    CC -->|save_to_yml| YML
```

The interface uses `ClientConfigAdapter` to provide a consistent view of nested configuration models, including validation and printable (masked) values for sensitive data.

**Sources**: [hummingbot/client/command/config_command.py:99-151](), [hummingbot/client/config/config_helpers.py:58-130]()

---

