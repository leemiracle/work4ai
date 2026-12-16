<!-- source: DeepWiki mcp.deepwiki.com · repo prompt-toolkit/python-prompt-toolkit · page 4 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/full-screen/buttons.py](examples/full-screen/buttons.py)
- [examples/full-screen/calculator.py](examples/full-screen/calculator.py)
- [examples/full-screen/pager.py](examples/full-screen/pager.py)
- [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)
- [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py)
- [examples/progress-bar/scrolling-task-name.py](examples/progress-bar/scrolling-task-name.py)
- [examples/progress-bar/styled-1.py](examples/progress-bar/styled-1.py)
- [examples/progress-bar/styled-2.py](examples/progress-bar/styled-2.py)

</details>



This document covers the sophisticated capabilities of prompt_toolkit that enable building complex terminal user interfaces (TUIs) beyond basic command-line prompts. Here you'll learn how to create full-screen applications, display progress bars, implement dialogs, and provide remote access to your applications. For basic usage of prompt_toolkit including simple prompts and text formatting, see [Basic Usage](#3).

## Full-Screen Applications

Prompt_toolkit enables creating rich, interactive terminal applications that utilize the entire terminal window. These applications can include multiple UI elements, complex layouts, and keyboard/mouse interactions.

### Application Structure

Full-screen applications in prompt_toolkit are built around the `Application` class with the `full_screen=True` parameter. This creates an alternate screen buffer in the terminal, similar to applications like `vim` or `less`.

```mermaid
graph TD
    subgraph "Application Structure"
        Application["Application(full_screen=True)"]
        Layout["Layout"]
        KeyBindings["KeyBindings"]
        Style["Style"]
        RootContainer["Root Container"]
        FocusedElement["Focused Element"]
        
        Application --> Layout
        Application --> KeyBindings
        Application --> Style
        
        Layout --> RootContainer
        Layout --> FocusedElement
    end
```

Sources: [examples/full-screen/text-editor.py:367-372](), [examples/full-screen/pager.py:93-101](), [examples/full-screen/calculator.py:84-90]()

### Layout System

Full-screen applications use a hierarchical layout system to organize UI elements:

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        HSplit["HSplit Container"]
        VSplit["VSplit Container"]
        Window["Window"]
        Control["Control"]
        
        HSplit --> Window1["Window"]
        HSplit --> VSplit
        VSplit --> Window2["Window"]
        VSplit --> Window3["Window"]
        Window --> Control1["BufferControl"]
        Window1 --> Control2["FormattedTextControl"]
        
        Buffer["Buffer"]
        Control1 --> Buffer
    end
```

Sources: [examples/full-screen/split-screen.py:29-39](), [examples/full-screen/text-editor.py:131-153](), [examples/full-screen/pager.py:57-69]()

### Examples of Full-Screen Applications

Prompt_toolkit can be used to build various types of full-screen applications:

1. **Text Editor**: A Notepad-like editor with menus, dialogs, and text editing capabilities.
   [examples/full-screen/text-editor.py]()

2. **Pager**: A file viewer with scrolling and search functionality.
   [examples/full-screen/pager.py]()

3. **Calculator/REPL**: An interactive calculator or read-eval-print loop.
   [examples/full-screen/calculator.py]()

4. **Split-Screen Applications**: Applications with multiple panels showing different content.
   [examples/full-screen/split-screen.py]()

5. **Button-Based Interfaces**: Applications utilizing clickable buttons and other widgets.
   [examples/full-screen/buttons.py]()

```mermaid
flowchart TD
    subgraph "Full-Screen Application Types"
        TextEditor["Text Editor Application"]
        Pager["Pager Application"]
        Calculator["Calculator/REPL"]
        SplitScreen["Split-Screen Application"]
        ButtonsInterface["Button-Based Interface"]
        
        Application["Application Class"] --> TextEditor
        Application --> Pager
        Application --> Calculator
        Application --> SplitScreen
        Application --> ButtonsInterface
        
        TextEditor --> |"Features"| Menu["MenuContainer"]
        TextEditor --> |"Features"| Dialogs["Dialog Windows"]
        TextEditor --> |"Features"| TextEditing["Text Editing"]
        
        Pager --> |"Features"| FileView["File Viewing"]
        Pager --> |"Features"| Search["SearchToolbar"]
        
        Calculator --> |"Features"| REPL["Input/Output Loop"]
        
        SplitScreen --> |"Features"| MultiPanel["Multiple Panels"]
        
        ButtonsInterface --> |"Features"| Buttons["Interactive Buttons"]
    end
```

Sources: [examples/full-screen/text-editor.py](), [examples/full-screen/pager.py](), [examples/full-screen/calculator.py](), [examples/full-screen/split-screen.py](), [examples/full-screen/buttons.py]()

### Key Bindings

Key bindings define how the application responds to keyboard input:

```mermaid
sequenceDiagram
    participant User as "User"
    participant KB as "KeyBindings"
    participant Handler as "Key Handler"
    participant App as "Application"
    
    User->>KB: "Press Key Combination"
    KB->>KB: "Match Key to Binding"
    KB->>Handler: "Execute Handler Function"
    Handler->>App: "Perform Action (e.g., exit)"
```

Sources: [examples/full-screen/text-editor.py:156-163](), [examples/full-screen/pager.py:73-80](), [examples/full-screen/calculator.py:65-72]()

## Progress Bars

Prompt_toolkit provides a flexible system for displaying progress bars in terminal applications.

### Basic Progress Bar Usage

The `ProgressBar` class allows you to track progress of iterative operations:

```mermaid
graph LR
    subgraph "Progress Bar Basic Flow"
        Iterator["Iterator (e.g., range(100))"]
        ProgressBar["ProgressBar Class"]
        Display["Terminal Display"]
        
        Iterator -->|"Wrapped by"| ProgressBar
        ProgressBar -->|"Renders to"| Display
    end
```

Sources: [examples/progress-bar/styled-1.py:28-33](), [examples/progress-bar/scrolling-task-name.py:12-20]()

### Progress Bar Components

Progress bars can be customized with various formatters and styles:

```mermaid
graph TD
    subgraph "Progress Bar Components"
        ProgressBar["ProgressBar"]
        Formatters["Formatters"]
        Style["Style"]
        
        ProgressBar --> Formatters
        ProgressBar --> Style
        
        Formatters --> Label["Label"]
        Formatters --> Bar["Bar"]
        Formatters --> Percentage["Percentage"]
        Formatters --> TimeLeft["TimeLeft"]
        Formatters --> SpinningWheel["SpinningWheel"]
        
        Style --> TitleStyle["Title Style"]
        Style --> BarStyle["Bar Style"]
        Style --> LabelStyle["Label Style"]
    end
```

Sources: [examples/progress-bar/styled-2.py:30-39](), [examples/progress-bar/styled-1.py:12-24]()

## Dialogs

Dialogs are floating windows that appear on top of the main application interface for temporary interactions like input, messages, or confirmations.

### Dialog Implementation Pattern

```mermaid
graph TD
    subgraph "Dialog System"
        Dialog["Dialog"]
        Float["Float Container"]
        Future["Future (for async)"]
        
        Dialog -->|"Contained in"| Float
        Dialog -->|"Result returned via"| Future
        
        Float -->|"Added to"| RootContainer["Root Container's Floats"]
        Future -->|"Awaited by"| AsyncFunction["Async Function"]
        
        Dialog --> Body["Dialog Body"]
        Dialog --> Buttons["Dialog Buttons"]
        
        Body --> HSplit["HSplit"]
        Body --> Label["Label"]
        Body --> TextArea["TextArea"]
        
        Buttons --> OkButton["OK Button"]
        Buttons --> CancelButton["Cancel Button"]
    end
```

Sources: [examples/full-screen/text-editor.py:73-128](), [examples/full-screen/text-editor.py:196-219]()

### Dialog Types

Prompt_toolkit supports different types of dialogs:

1. **Text Input Dialog**: For collecting text input from the user.
   [examples/full-screen/text-editor.py:73-108]()

2. **Message Dialog**: For displaying information to the user.
   [examples/full-screen/text-editor.py:110-128]()

3. **Custom Dialogs**: You can build custom dialogs by combining container and control components.

```mermaid
sequenceDiagram
    participant MainApp as "Main Application"
    participant DialogFunc as "Dialog Function"
    participant Dialog as "Dialog Object"
    participant User as "User"
    
    MainApp->>DialogFunc: "Call (e.g., show_dialog_as_float)"
    DialogFunc->>Dialog: "Create Dialog"
    DialogFunc->>MainApp: "Add Float to Root Container"
    MainApp->>User: "Display Dialog"
    User->>Dialog: "Interact (OK/Cancel)"
    Dialog->>DialogFunc: "Set Future Result"
    DialogFunc->>MainApp: "Return Result"
    DialogFunc->>MainApp: "Remove Float"
```

Sources: [examples/full-screen/text-editor.py:171-203](), [examples/full-screen/text-editor.py:196-219]()

## Remote Access

Prompt_toolkit applications can be exposed over network protocols, allowing remote access to your terminal applications.

### Remote Access Architecture

```mermaid
graph TD
    subgraph "Remote Access System"
        App["Application"]
        TelnetServer["TelnetServer"]
        SSHServer["SSHServer"]
        Clients["Remote Clients"]
        
        App -->|"Served via"| TelnetServer
        App -->|"Served via"| SSHServer
        
        TelnetServer -->|"Connected to"| Clients
        SSHServer -->|"Connected to"| Clients
    end
```

The SSH and Telnet servers in prompt_toolkit allow you to expose your application over network connections. This enables scenarios such as:

1. Remote administration tools
2. Multi-user terminal applications
3. Accessing applications from systems without required dependencies
4. Centralized terminal interfaces accessible from multiple locations

While the provided example files don't directly demonstrate remote access, this functionality is part of the prompt_toolkit architecture as shown in the overview diagrams provided.

## Integration Between Features

Advanced prompt_toolkit applications often combine multiple features for rich user experiences:

```mermaid
graph TD
    subgraph "Feature Integration"
        App["Application"]
        FullScreen["Full-Screen UI"]
        PBar["Progress Bars"]
        DialogSystem["Dialog System"]
        RemoteAccess["Remote Access"]
        
        App --> FullScreen
        App --> PBar
        App --> DialogSystem
        App --> RemoteAccess
        
        FullScreen -->|"Can contain"| PBar
        FullScreen -->|"Can show"| DialogSystem
        RemoteAccess -->|"Exposes"| FullScreen
    end
```

A complex prompt_toolkit application might use a full-screen interface with a custom layout, display progress bars for long-running operations, show dialogs for user input, and be accessible remotely through SSH or Telnet.

Sources: Combined understanding from all example files

## Summary Table of Advanced Features

| Feature | Main Classes | Key Properties | Example Files |
|---------|--------------|----------------|--------------|
| Full-Screen Applications | `Application` | `full_screen=True` | text-editor.py, pager.py, calculator.py |
| Layout System | `HSplit`, `VSplit`, `Window` | Container hierarchy | split-screen.py, text-editor.py |
| Key Bindings | `KeyBindings` | Handler functions | All full-screen examples |
| Progress Bars | `ProgressBar` | Formatters, styles | styled-1.py, styled-2.py |
| Dialogs | `Dialog`, `Float` | Async/await pattern | text-editor.py (TextInputDialog, MessageDialog) |
| Remote Access | `TelnetServer`, `SSHServer` | Network exposure | Not directly shown in examples |

With these advanced features, prompt_toolkit enables building sophisticated terminal-based applications that rival GUI applications in functionality while maintaining the efficiency and scriptability of command-line tools.

---

