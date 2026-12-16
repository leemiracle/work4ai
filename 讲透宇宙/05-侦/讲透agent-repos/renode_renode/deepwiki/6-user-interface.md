<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 6 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [ACKNOWLEDGEMENTS.rst](ACKNOWLEDGEMENTS.rst)
- [CHANGELOG.rst](CHANGELOG.rst)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [images/renode-screencast.svg](images/renode-screencast.svg)
- [src/Renode/Properties/AssemblyInfo.template](src/Renode/Properties/AssemblyInfo.template)
- [src/Renode/Resources/RobotoMono-Regular.ttf](src/Renode/Resources/RobotoMono-Regular.ttf)
- [src/Renode/UI/LogoRow.cs](src/Renode/UI/LogoRow.cs)
- [src/Renode/UI/TerminalActions.cs](src/Renode/UI/TerminalActions.cs)
- [src/Renode/UI/TerminalIOSource.cs](src/Renode/UI/TerminalIOSource.cs)
- [src/Renode/UI/TerminalWidget.cs](src/Renode/UI/TerminalWidget.cs)
- [src/Renode/UI/TermsharpProvider.cs](src/Renode/UI/TermsharpProvider.cs)
- [tools/building/createAssemblyInfo.sh](tools/building/createAssemblyInfo.sh)
- [tools/version](tools/version)

</details>



This document provides an overview of Renode's user interface architecture and the different interface modes available for interacting with emulated systems. Renode supports multiple UI modes to accommodate different use cases, from interactive development with graphical terminals to automated testing in headless environments.

## UI Modes

Renode can operate in three primary interface modes:

| UI Mode | Description | Use Case |
|---------|-------------|----------|
| **Terminal UI** (default) | Cross-platform terminal windows using TermSharp/Xwt | Interactive development and debugging |
| **GUI Mode** | Graphical interface with Xwt toolkit (Linux GTK3, Windows WPF) | Visual interaction with multiple terminals |
| **Headless Mode** | No graphical components, command-line only | Automated testing, CI/CD, servers |

The UI mode is determined at build time through the `GUI_DISABLED` flag in the project configuration. When GUI is disabled, Renode operates without any graphical dependencies, making it suitable for headless environments.

Sources: [src/Renode/Renode.csproj:40-42](), [src/Renode/Renode_NET.csproj:26-28]()

## Architecture Overview

Renode's UI system consists of three main subsystems that work together to provide user interaction capabilities:

**User Interface Architecture**

```mermaid
graph TB
    subgraph "User Interaction Layer"
        User["User"]
        Monitor["Monitor Console"]
        Terminal["Peripheral Terminals"]
    end
    
    subgraph "UI Framework Layer"
        TermsharpProvider["TermsharpProvider<br/>(Window Management)"]
        TerminalWidget["TerminalWidget<br/>(Terminal Rendering)"]
        TerminalIOSource["TerminalIOSource<br/>(I/O Handling)"]
    end
    
    subgraph "Platform Abstraction"
        Xwt["Xwt Toolkit"]
        XwtGtk["Xwt.Gtk3<br/>(Linux)"]
        XwtWPF["Xwt.WPF<br/>(Windows)"]
    end
    
    subgraph "Emulation Core"
        MonitorSystem["Monitor Command System"]
        EmulationManager["Emulation Manager"]
        Peripherals["Peripheral Models<br/>(UART, I2C, SPI, etc)"]
    end
    
    User --> Monitor
    User --> Terminal
    
    Monitor --> TermsharpProvider
    Terminal --> TermsharpProvider
    
    TermsharpProvider --> TerminalWidget
    TerminalWidget --> TerminalIOSource
    
    TerminalWidget --> Xwt
    Xwt --> XwtGtk
    Xwt --> XwtWPF
    
    Monitor --> MonitorSystem
    MonitorSystem --> EmulationManager
    
    TerminalIOSource --> Peripherals
    Peripherals --> EmulationManager
```

Sources: [src/Renode/Renode.csproj:186-200](), [src/Renode/UI/TermsharpProvider.cs:19-88](), [src/Renode/UI/TerminalWidget.cs:21-130](), [src/Renode/UI/TerminalIOSource.cs:20-86]()

## Monitor Console

The monitor console is Renode's primary control interface, providing a command-line environment for managing the emulation. Through the monitor, users can create machines, load platforms, start/stop execution, inspect state, and control all aspects of the emulation environment.

**Monitor Console Features:**
- Platform loading and machine creation
- Script execution (.resc files)
- Python integration for custom commands
- Real-time control of emulation state
- Peripheral inspection and manipulation
- Logging and debugging commands

The monitor console is typically displayed in a terminal window with the Renode logo. For a comprehensive reference of available monitor commands, see [Monitor Commands](#6.2).

Sources: [src/Renode/UI/TerminalWidget.cs:82-84](), [src/Renode/UI/LogoRow.cs:17-52]()

## Terminal UI System

The terminal UI system provides interactive terminal windows for emulated peripherals such as UARTs, enabling users to interact with embedded software as if connected to physical hardware. The system is built on:

- **TermSharp**: Terminal emulation library with VT100 support
- **Xwt**: Cross-platform UI toolkit
- **Platform-specific backends**: GTK3 (Linux), WPF (Windows)

**Terminal UI Features:**
- Multiple independent terminal windows
- VT100 terminal emulation
- Copy/paste functionality
- Configurable fonts and appearance
- Keyboard shortcuts for common operations
- Support for pseudoterminals (PTY) on Unix systems

For detailed information about the terminal UI implementation, keyboard shortcuts, and configuration options, see [Terminal UI System](#6.1).

Sources: [src/Renode/UI/TerminalWidget.cs:23-129](), [src/Renode/UI/TermsharpProvider.cs:21-55](), [src/Renode/Backends/Terminals/UartPtyTerminal.cs:34-123]()

## Core UI Components

### TerminalWidget

The `TerminalWidget` class is the central component of the UI system, responsible for rendering terminal content, processing user input, and providing interactive features.

Key features:
- Font customization (size, type)
- Copy/paste functionality
- Context menu for terminal operations
- Keyboard shortcut handling
- Line ending configuration (CR/LF handling)

```mermaid
classDiagram
    class TerminalWidget {
        +TerminalIOSource IOSource
        +Terminal terminal
        +bool modifyLineEndings
        +bool isMonitorWindow
        +double defaultFontSize
        +CopyMarkedField()
        +PasteMarkedField()
        +FontSizeUp()
        +FontSizeDown()
        +SetDefaultFontSize()
    }
    
    class Terminal {
        +CurrentFont
        +ContextMenu
        +Cursor
        +AppendRow()
        +ClearSelection()
        +MoveScrollbarToEnd()
    }
    
    TerminalWidget "1" --> "1" Terminal : contains
    TerminalWidget "1" --> "1" TerminalIOSource : manages
```

Sources: [src/Renode/UI/TerminalWidget.cs:22-129]()(src/Renode/UI/TerminalActions.cs:15-59)

### TermsharpProvider

The `TermsharpProvider` class is responsible for creating and managing terminal windows in the UI. It implements the `IConsoleBackendAnalyzerProvider` interface, allowing it to serve as a backend for console output.

Key responsibilities:
- Creating and configuring Xwt windows
- Managing terminal window lifecycle
- Setting window properties (size, title, position)
- Handling window close events

```mermaid
flowchart TD
    TryOpen["TryOpen()"] --> |"creates"| Window["Xwt Window"]
    Window --> |"contains"| TerminalW["TerminalWidget"]
    Close["Close()"] --> |"disposes"| Window
    
    subgraph "TermsharpProvider"
        TryOpen
        Close
    end
```

Sources: [src/Renode/UI/TermsharpProvider.cs:19-54]()(src/Renode/UI/TermsharpProvider.cs:56-69)

### TerminalIOSource

The `TerminalIOSource` class handles input/output operations between the terminal UI and emulated devices. It implements the `IActiveIOSource` interface for bidirectional communication.

Key features:
- Processes keyboard input from the user
- Handles output from emulated devices
- Decodes UTF-8 characters
- Processes VT100 terminal control sequences

```mermaid
sequenceDiagram
    participant User
    participant Terminal as TerminalWidget
    participant IOSource as TerminalIOSource
    participant Device as "Emulated Device"
    
    User->>Terminal: Keyboard Input
    Terminal->>IOSource: HandleInput(byte)
    IOSource->>Device: ByteRead event
    
    Device->>IOSource: Write(byte)
    IOSource->>IOSource: UTF-8 Decode
    IOSource->>Terminal: Display Output
    Terminal->>User: Show Text
```

Sources: [src/Renode/UI/TerminalIOSource.cs:20-59]()(src/Renode/UI/TerminalIOSource.cs:61-78)

## User Interaction Features

### Keyboard Shortcuts

The terminal interface provides keyboard shortcuts for common operations:

| Shortcut | Action |
|----------|--------|
| Shift+Ctrl+C | Copy marked text |
| Shift+Ctrl+V | Paste text |
| Shift+Insert | Paste text |
| Shift+Home | Move scrollbar to beginning |
| Shift+End | Move scrollbar to end |
| Shift+PageUp | Page up |
| Shift+PageDown | Page down |
| Shift+Up | Line up |
| Shift+Down | Line down |
| Shift+Ctrl++ | Increase font size |
| Ctrl+- | Decrease font size |
| Ctrl+0 or Ctrl+NumPad0 | Reset font size |

Sources: [src/Renode/UI/TerminalWidget.cs:25-41]()(src/Renode/UI/TerminalActions.cs:15-59)

### Context Menu

The terminal provides a context menu with the following options:
- Copy - copies selected text to clipboard
- Paste - pastes text from clipboard
- Line ending configuration - toggles CR/LF handling

Sources: [src/Renode/UI/TerminalWidget.cs:188-216]()

### Font Handling

The terminal UI attempts to use the Roboto Mono font by default, with fallback to the system monospace font. Font size can be adjusted using keyboard shortcuts or reset to the default size configured in the settings.

```mermaid
flowchart LR
    Config["ConfigurationManager"] --> |"reads"| Settings["Font Settings"]
    Settings --> |"applies to"| Terminal["Terminal.CurrentFont"]
    Terminal --> |"renders with"| Widget["TerminalWidget"]
    
    subgraph "Font Configuration Flow"
        Config
        Settings
        Terminal
        Widget
    end
```

Sources: [src/Renode/UI/TerminalWidget.cs:62-79]()(src/Renode/UI/TerminalActions.cs:43-59)

## Platform-Specific Features

### UartPtyTerminal

The `UartPtyTerminal` class provides a pseudoterminal (PTY) interface for UART peripherals on non-Windows platforms. This allows users to connect to emulated UART devices using standard terminal tools like `screen` or `picocom`.

Key features:
- Creates pseudoterminal devices for UART connections
- Manages symlinks to PTY devices
- Handles I/O between the PTY and emulated UART

Note: This feature is not available on Windows platforms.

Sources: [src/Renode/Backends/Terminals/UartPtyTerminal.cs:34-123]()

### Platform-Specific Font Handling

The UI system adapts font handling based on the operating system:
- On Linux, the default font size is 10.0
- On Windows and macOS, the default font size is 12.0
- Roboto Mono font is attempted to be loaded on all platforms except macOS

Sources: [src/Renode/UI/TerminalWidget.cs:63-79]()(src/Renode/UI/TerminalWidget.cs:241-245)

## Monitor Window

The Monitor Window is a special terminal window that provides an interface for controlling the emulation. It displays the Renode logo at startup and accepts monitor commands for interacting with the emulator.

```mermaid
flowchart TD
    Monitor["Monitor Window"] --> |"displays"| Logo["Renode Logo"]
    Monitor --> |"accepts"| Commands["Monitor Commands"]
    Commands --> |"control"| Emulation["Emulation Engine"]
    
    subgraph "Monitor Interface"
        Monitor
        Logo
        Commands
    end
```

Sources: [src/Renode/UI/TerminalWidget.cs:81-84]()(src/Renode/UI/LogoRow.cs:15-50)

## Configuration Options

The terminal UI system supports the following configuration options through the `ConfigurationManager`:

| Configuration Key | Description | Default Value |
|------------------|-------------|---------------|
| termsharp/window-width | Width of terminal windows | 700 |
| termsharp/window-height | Height of terminal windows | 400 |
| termsharp/font-face | Font family to use | "Roboto Mono" |
| termsharp/font-size | Font size in points | 10.0 (Linux) or 12.0 (Windows/macOS) |
| termsharp/append-CR-to-LF | Whether to append CR to LF characters | true |

Sources: [src/Renode/UI/TermsharpProvider.cs:36-37]()(src/Renode/UI/TerminalWidget.cs:44-72)

## Input and Output Flow

The UI system processes input and output through a series of components that transform and route data between the user interface and emulated hardware.

```mermaid
graph TD
    UserInput["User Input"] --> |"key press"| KeyPressed["KeyPressed event"]
    KeyPressed --> ShortcutCheck{"Is shortcut?"}
    ShortcutCheck -->|"yes"| ExecuteAction["Execute shortcut action"]
    ShortcutCheck -->|"no"| Encoder["Vt100 Encoder"]
    Encoder --> HandleInput["TerminalIOSource.HandleInput()"]
    HandleInput --> ByteRead["ByteRead event"]
    ByteRead --> EmulatedDevice["Emulated Device"]
    
    EmulatedDevice --> |"output"| Write["TerminalIOSource.Write()"]
    Write --> BeforeWrite["BeforeWrite event (line ending handling)"]
    Write --> UtfDecoder["UTF-8 Decoder"]
    UtfDecoder --> Vt100Decoder["VT100 Decoder"]
    Vt100Decoder --> Terminal["Terminal display"]
    Terminal --> |"visible to"| User["User"]
```

Sources: [src/Renode/UI/TerminalWidget.cs:89-127]()(src/Renode/UI/TerminalIOSource.cs:20-59)

---

