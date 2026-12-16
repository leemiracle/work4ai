<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · extra page UI Architecture · fetched 2026-11-16 -->

# UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/build.gradle](java/build.gradle)
- [java/settings.gradle](java/settings.gradle)
- [java/ui/build.gradle](java/ui/build.gradle)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [java/zylib/build.gradle](java/zylib/build.gradle)
- [packaging/dmg/Distribution.xml](packaging/dmg/Distribution.xml)

</details>



This document describes the architecture of BinDiff's standalone Java user interface. The UI follows a Model-View-Controller (MVC) design pattern and is built using Java Swing. For information about the IDA Pro plugin interface, see [IDA Pro Plugin](#3.1).

## Overview

The BinDiff Java UI is a standalone application that provides a graphical interface for comparing binary files using the BinDiff engine. The UI allows users to manage workspaces, view and analyze binary differences, and navigate through matched and unmatched functions.

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:13-387]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:13-194]()

## Component Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        MainWindow["MainWindow<br>(MainWindow.java)"]
        WorkspaceTabPanel["WorkspaceTabPanel<br>(Workspace management)"]
        ViewTabPanel["ViewTabPanel<br>(Diff visualization)"]
        FunctionDiffViewTabPanel["FunctionDiffViewTabPanel<br>(Function-level diff)"]
        Menus["Menu System<br>(WorkspaceMenu, HelpMenu, etc.)"]
    end
    
    subgraph "Controller Layer"
        WindowFunctions["WindowFunctions<br>(Main window controller)"]
        WorkspaceTabPanelFunctions["WorkspaceTabPanelFunctions<br>(Workspace operations)"]
        TabPanelFunctions["TabPanelFunctions<br>(Base controller)"]
    end
    
    subgraph "Model Layer"
        Workspace["Workspace<br>(Project data)"]
        Config["Config<br>(Application settings)"]
    end
    
    subgraph "External Integration"
        SocketServer["SocketServer<br>(IPC with IDA/other tools)"]
        Logger["Logger<br>(Logging system)"]
    end
    
    BinDiffLauncher["BinDiff<br>(Main launcher)"]
    
    BinDiffLauncher --> MainWindow
    BinDiffLauncher --> SocketServer
    BinDiffLauncher --> Logger
    BinDiffLauncher --> Config
    
    MainWindow --> WindowFunctions
    MainWindow --> WorkspaceTabPanel
    MainWindow --> ViewTabPanel
    MainWindow --> FunctionDiffViewTabPanel
    MainWindow --> Menus
    
    WindowFunctions --> WorkspaceTabPanelFunctions
    WorkspaceTabPanelFunctions -.-> TabPanelFunctions
    
    WorkspaceTabPanel --> Workspace
    WorkspaceTabPanelFunctions --> Workspace
    
    SocketServer --> WorkspaceTabPanelFunctions
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:61-386]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java]()

## Initialization Process

The initialization process for the BinDiff UI includes several key steps that prepare the environment, set up visual components, and establish connections with external systems.

```mermaid
sequenceDiagram
    participant Main as "main() method"
    participant BinDiff as "BinDiff"
    participant Config as "Config"
    participant Logger as "Logger"
    participant Desktop as "Desktop Integration"
    participant Window as "MainWindow"
    participant Socket as "SocketServer"
    
    Main->>BinDiff: main(args)
    BinDiff->>BinDiff: invokeLater()
    BinDiff->>Config: initializeConfigFile()
    BinDiff->>Logger: initializeLogging()
    BinDiff->>BinDiff: initializeTheme()
    BinDiff->>Desktop: initializeDesktop() if supported
    BinDiff->>BinDiff: parseCommandLine(args)
    BinDiff->>BinDiff: initializeGlobalTooltipDelays()
    BinDiff->>BinDiff: initializeStandardHotKeys()
    BinDiff->>Window: new MainWindow(workspace)
    BinDiff->>Window: setVisible(true)
    BinDiff->>Socket: initializeSocketServer()
    BinDiff->>Window: loadWorkspace(path) if specified
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:350-386]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:107-219]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Core Classes and Responsibilities

### Application Launcher
`BinDiff` (in `BinDiff.java`) serves as the main entry point for the UI application. It:
- Initializes configuration, logging, and UI components
- Sets up platform integration (macOS, Windows, Linux)
- Creates and shows the main window
- Establishes IPC channels for communication with other tools

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:61-386]()

### Main Window and UI Components
`MainWindow` serves as the primary container for all UI components:
- Uses Java Swing JFrame as its base
- Manages tabbed panels for different views
- Maintains workspace state and updates window title accordingly
- Handles window events (resize, close, etc.)

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()

### Tab Panels
The UI uses a tabbed panel system to organize different views:

1. **WorkspaceTabPanel**: For managing workspaces and projects
2. **ViewTabPanel**: For viewing and analyzing diff results
3. **FunctionDiffViewTabPanel**: For examining function-level differences

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:23-25]()

### Controllers
Controllers implement the application logic and handle user interactions:

1. **WindowFunctions**: Controls the main window behavior
2. **WorkspaceTabPanelFunctions**: Handles workspace operations (open, save, close)
3. **TabPanelFunctions**: Base controller class with common functionality

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:47]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:74]()

### Menu System
The UI includes a menu system with various components:

```mermaid
classDiagram
    class JMenu {
        +String text
        +add(JMenuItem)
    }
    
    class WorkspaceMenu {
        +static final int MAX_RECENT
        -WorkspaceTabPanelFunctions controller
        +dispose()
        +closedWorkspace()
        +loadedWorkspace(Workspace)
    }
    
    class HelpMenu {
        -TabPanelFunctions controller
    }
    
    class DebugMenu {
        -TabPanelFunctions controller
    }
    
    JMenu <|-- WorkspaceMenu
    JMenu <|-- HelpMenu
    JMenu <|-- DebugMenu
    
    WorkspaceMenu *-- WorkspaceTabPanelFunctions : uses
    WorkspaceMenu ..|> WorkspaceListener : implements
    HelpMenu *-- TabPanelFunctions : uses
    DebugMenu *-- TabPanelFunctions : uses
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/WorkspaceMenu.java:42-183]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java:29-91]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java:25-49]()

## Configuration and Logging

The UI includes comprehensive configuration and logging systems:

### Configuration
- Managed through the `Config` class
- Settings stored in protobuf format
- Covers UI preferences, history, themes, and debug options

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:111-129]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java:18-46]()

### Logging
- Uses Java's built-in logging with custom formatters
- Supports console and file logging
- Configurable log levels for different components

```mermaid
classDiagram
    class Logger {
        -java.util.logging.Logger rootLogger
        -LogFormatter formatter
        -ConsoleHandler consoleHandler
        -FileHandler fileHandler
        +setFileHandler(FileHandler)
        +setConsoleLogging(boolean)
        +setFileLogging(boolean)
        +setLogLevel(Level)
        +getDefaultLoggingDirectoryPath()
        +getLoggingFilePath(String)
    }
    
    class LogFormatter {
        +format(LogRecord)
    }
    
    Logger *-- LogFormatter : uses
    LogFormatter --|> SimpleFormatter : extends
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java:31-127]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java:27-88]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:198-214]()

## Platform Integration

The UI integrates with the host platform to provide a native experience:

- **macOS**: Menu bar integration, about/preferences handlers
- **Windows**: Standard application behaviors
- **Linux**: Desktop integration where supported

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:77-97]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:305-341]()

## External Dependencies

The UI relies on several external libraries:

| Library | Purpose |
|---------|---------|
| yFiles | Graph visualization engine |
| gRPC | IPC communication |
| SQLite JDBC | Database access |
| Protobuf | Data serialization |
| JFreeChart | Chart visualization |
| Apache Batik | SVG rendering |

Sources:
- [java/ui/build.gradle:48-73]()
- [java/build.gradle:15-62]()

## Inter-Process Communication

The UI communicates with other components (like the IDA Pro plugin) through a socket server:

- Socket server initialized during application startup
- Listens for commands from external tools
- Delegates actions to the workspace controller

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Building and Packaging

The UI is built using Gradle:

- `java/build.gradle`: Main build configuration
- `java/ui/build.gradle`: UI-specific build settings
- `java/settings.gradle`: Project structure definition

For macOS, the UI is packaged into a DMG for distribution:
- `packaging/dmg/Distribution.xml`: macOS package definition

Sources:
- [java/ui/build.gradle:15-159]()
- [java/build.gradle:15-79]()
- [java/settings.gradle:15-16]()
- [packaging/dmg/Distribution.xml:17-40]()

---

