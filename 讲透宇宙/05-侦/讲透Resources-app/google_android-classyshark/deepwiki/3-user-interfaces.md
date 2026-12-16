<!-- source: DeepWiki mcp.deepwiki.com · repo google/android-classyshark · page 3 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/Main.java](ClassySharkWS/src/com/google/classyshark/Main.java)
- [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java](ClassySharkWS/src/com/google/classyshark/cli/CliMode.java)
- [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java](ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java)
- [ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java](ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java)
- [ClassySharkWS/src/com/google/classyshark/gui/settings/ThemeChosenListener.java](ClassySharkWS/src/com/google/classyshark/gui/settings/ThemeChosenListener.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/ThemeManager.java](ClassySharkWS/src/com/google/classyshark/gui/theme/ThemeManager.java)

</details>



This document provides an overview of the user interfaces available in ClassyShark, including both the graphical user interface (GUI) and command-line interface (CLI). It explains how these interfaces are implemented, how they interact with other components of the system, and how users can switch between them. For detailed information about the specific GUI components, see [GUI Components](#3.1), and for more on visualization features, see [Visualization Components](#3.2).

## Overview

ClassyShark provides two primary interface modes:

1. **Graphical User Interface (GUI)** - A full-featured window-based interface for interactive exploration of binary files
2. **Command-Line Interface (CLI)** - A text-based interface for scripting and automation

The interface mode is determined at startup based on command-line arguments passed to the application. Both interfaces interact with the same core analysis engine ([Core Analysis Engine](#2.1)) but present the results in different ways.

```mermaid
flowchart TB
    subgraph "ClassyShark Interfaces"
        User["User"]
        Main["Main class"]
        
        subgraph "User Interfaces"
            GUI["GUI Mode"]
            CLI["CLI Mode"]
        end
        
        subgraph "Core"
            Silver["SilverGhost/SilverGhostFacade"]
        end
        
        User --> |"Launches"| Main
        Main --> |"No args or -open"| GUI
        Main --> |"Other commands"| CLI
        
        GUI --> Silver
        CLI --> Silver
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:29-48]()

## Interface Selection Logic

ClassyShark determines which interface to use based on the command-line arguments provided when launching the application:

- If no arguments are provided or the first argument is `-open`, the GUI mode is launched
- Otherwise, the CLI mode is used

```mermaid
flowchart TD
    Start["Application Start"] --> Check{"Check Arguments"}
    Check --> |"No args or -open"| GUI["Start GUI Mode"]
    Check --> |"Other commands"| CLI["Start CLI Mode"]
    
    GUI --> |"Build UI"| GUIPanel["Create ClassySharkPanel"]
    CLI --> |"Process commands"| CLIProcess["Execute Command"]
    
    CLIProcess --> Export["Export"]
    CLIProcess --> Inspect["Inspect"]
    CLIProcess --> MethodCounts["Method Counts"]
    CLIProcess --> Update["Update"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:34-47]()

## GUI Mode

The graphical user interface provides an interactive environment for exploring and analyzing binary files. It consists of several panels, including the file tree, display area, and various visualization components.

### Initialization and Structure

The GUI mode is implemented in the `GuiMode` class, which builds and displays the main application window. The initialization process includes:

1. Checking for updates
2. Setting up the system look and feel
3. Creating the main frame with the `ClassySharkPanel`
4. Applying the current theme

```mermaid
classDiagram
    class Main {
        +main(String[] args)
        -isGui(List~String~ args)
    }
    
    class GuiMode {
        -theme: Theme
        +with(List~String~ args)
        +getTheme(): Theme
        -buildAndShowClassyShark(List~String~ args)
        -buildClassySharkFrame(List~String~ args)
    }
    
    class ClassySharkPanel {
        -SilverGhost silverGhost
        -DisplayArea displayArea
        -FilesTree filesTree
        -MethodsCountPanel methodsCountPanel
        -RingChartPanel ringChartPanel
        -Toolbar toolbar
    }
    
    class ThemeManager {
        +getCurrentTheme(): Theme
        +saveCurrentTheme(Theme)
        +getThemeFrom(int): Theme
        +getThemes(): String[]
    }
    
    Main --> GuiMode: calls
    GuiMode --> ClassySharkPanel: creates
    GuiMode --> ThemeManager: uses
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java:34-96]()

### GUI Mode Command-Line Arguments

The GUI mode can be launched with various command-line arguments to control its behavior:

| Argument Pattern | Description |
|------------------|-------------|
| No arguments | Opens the GUI with no file loaded |
| `-open [archive]` | Opens the GUI with the specified archive loaded |
| `-open [archive] [class]` | Opens the GUI with the specified archive and navigates to the specified class |

Example:
```
java -jar ClassyShark.jar -open app.apk
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java:69-94]()

### Theming System

The GUI supports multiple themes, currently offering light and dark modes. The theming system is managed by the `ThemeManager` class, which handles:

1. Loading the current theme
2. Saving theme preferences
3. Applying themes to UI components

```mermaid
flowchart TD
    User["User"] --> |"Opens settings"| Settings["Settings Dialog"]
    Settings --> |"Select theme"| ThemeCombo["Theme ComboBox"]
    ThemeCombo --> |"Selection changed"| Listener["ThemeChosenListener"]
    Listener --> |"Save selection"| Manager["ThemeManager"]
    Manager --> |"Write to"| Properties["properties file"]
    
    Start["Application Start"] --> |"Load theme"| Manager
    Manager --> |"Read from"| Properties
    Manager --> |"Create"| Theme["Theme (Light/Dark)"]
    Theme --> |"Apply to"| Components["UI Components"]
```

Sources: 
- [ClassySharkWS/src/com/google/classyshark/gui/theme/ThemeManager.java:1-76]()
- [ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java:1-64]()
- [ClassySharkWS/src/com/google/classyshark/gui/settings/ThemeChosenListener.java:1-28]()

### Settings Dialog

The `SettingsFrame` provides a dialog for users to customize the application. Currently, it only contains options for changing the theme, but it's designed to be extensible for future settings.

Sources: [ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java:1-64]()

## CLI Mode

The command-line interface provides a text-based way to interact with ClassyShark, suitable for scripting and automation. It's implemented in the `CliMode` class.

### Command-Line Arguments

The CLI mode supports several operations through command-line arguments:

| Command | Description |
|---------|-------------|
| `-export [archive]` | Exports the contents of the archive to a text file |
| `-export [archive] [class]` | Exports a specific class from the archive |
| `-inspect [archive]` | Prints APK analysis information |
| `-methodcounts [archive]` | Shows packages with method counts |
| `-update` | Checks for and downloads updates |

Example:
```
java -jar ClassyShark.jar -export app.apk com.example.MainActivity
```

```mermaid
flowchart LR
    CLI["CLI Mode"] --> |"args parsing"| Operand{"Determine Operand"}
    
    Operand --> |"-export (archive only)"| ExportArchive["exportArchive()"]
    Operand --> |"-export (with class)"| ExportClass["exportClassFromApk()"]
    Operand --> |"-inspect"| InspectApk["inspectApk()"]
    Operand --> |"-methodcounts"| InspectPackages["inspectPackages()"]
    Operand --> |"-update"| CheckVersion["checkVersionConsole()"]
    
    ExportArchive --> SilverGhost["SilverGhostFacade"]
    ExportClass --> SilverGhost
    InspectApk --> SilverGhost
    InspectPackages --> SilverGhost
    CheckVersion --> UpdateManager["UpdateManager"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:32-80]()

### Error Handling

The CLI mode includes error handling for common issues:

1. Missing command-line arguments
2. Non-existent files
3. Invalid operands

When errors occur, helpful error messages are displayed that include usage instructions.

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:34-42](), [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:47-57]()

## Interface Integration with Other Systems

Both the GUI and CLI interfaces integrate with several other systems in ClassyShark:

1. **Update System** - Both interfaces can check for and apply updates through the `UpdateManager`
2. **Core Analysis Engine** - Both interfaces use the `SilverGhost` system for analyzing binary files
3. **Analytics System** - The `Analytics` class tracks application activations, regardless of interface

```mermaid
flowchart TB
    subgraph "User Interfaces"
        GUI["GUI Mode"]
        CLI["CLI Mode"]
    end
    
    subgraph "Support Systems"
        Update["Update Manager"]
        Analytics["Analytics"]
    end
    
    subgraph "Core Systems"
        Silver["SilverGhost / SilverGhostFacade"]
        Translators["Translators"]
    end
    
    GUI --> Update
    CLI --> Update
    
    GUI --> Silver
    CLI --> Silver
    
    Silver --> Translators
    
    Main["Main class"] --> Analytics
```

Sources: 
- [ClassySharkWS/src/com/google/classyshark/Main.java:38-41]()
- [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java:42]()
- [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:75]()

## Summary

ClassyShark provides two complementary user interfaces:

1. **GUI Mode** - Offers a rich, interactive experience with visual representations of binary structures, suitable for exploration and analysis
2. **CLI Mode** - Provides a scriptable interface for automation and integration with other tools

Both interfaces share the same underlying analysis engine but present the results in different ways suited to their respective use cases. The system automatically selects the appropriate interface based on command-line arguments.

---

