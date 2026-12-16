<!-- source: DeepWiki mcp.deepwiki.com · repo Fadi002/de4py · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pictures/About.png](Pictures/About.png)
- [Pictures/CLI.png](Pictures/CLI.png)
- [Pictures/Deobfuscator.png](Pictures/Deobfuscator.png)
- [Pictures/Home.png](Pictures/Home.png)
- [README.md](README.md)
- [util/__init__.py](util/__init__.py)
- [util/rpc.py](util/rpc.py)

</details>



This document provides a comprehensive overview of the user interfaces available in De4py, a Python deobfuscation and analysis tool. De4py offers two primary interfaces: a web-based GUI and a command-line interface (CLI). Both interfaces provide access to the full range of De4py's functionality, including deobfuscation, code execution, behavior monitoring, and file analysis.

For implementation details about specific features accessed through these interfaces, see [Core Components](#3).

## Overview of User Interfaces

De4py provides two distinct user interfaces, allowing users to choose the one that best suits their workflow:

```mermaid
flowchart TD
    User(("User"))
    subgraph "User Interfaces"
        WebGUI["Web-based GUI"]
        CLI["Command Line Interface"]
    end
    subgraph "Interface Bridge"
        EelBridge["Eel Bridge"]
        BackendCore["Backend Core"]
    end
    subgraph "Core Features"
        Deobfuscator["Deobfuscator Engine"]
        PyShell["PyShell"]
        Analyzer["File Analyzer"]
        BehaviorMonitor["Behavior Monitoring"]
        PluginSystem["Plugin System"]
    end
    
    User --> WebGUI
    User --> CLI
    
    WebGUI --> EelBridge
    CLI --> BackendCore
    
    EelBridge --> BackendCore
    
    BackendCore --> Deobfuscator
    BackendCore --> PyShell
    BackendCore --> Analyzer
    BackendCore --> BehaviorMonitor
    BackendCore --> PluginSystem
```

**Diagram: De4py Interface Architecture**

The De4py user interfaces are designed to provide convenient access to the powerful functionality of the tool, with the following characteristics:

- **Web-based GUI**: Offers an intuitive, graphical interface with multiple tabs for different functions
- **Command Line Interface**: Provides a scriptable, automation-friendly way to use De4py's features

Both interfaces connect to the same backend core, ensuring consistent functionality regardless of which interface is used.

Sources: `README.md:42-44`

## Web-based Graphical User Interface

The web-based GUI is De4py's primary interface, providing a user-friendly way to access all of the tool's features through a modern web interface. It uses Eel, a Python library that allows creating HTML/JS GUI applications, to bridge the Python backend with the web frontend.

```mermaid
flowchart TD
    subgraph "Web-based GUI"
        HomePage["Home Page"]
        DeobfuscatorPage["Deobfuscator"]
        ShellPage["PyShell"]
        MonitoringPage["Behavior Monitoring"]
        AnalyzerPage["File Analyzer"]
        AboutPage["About"]
    end
    
    subgraph "Eel Bridge"
        EelJS["Eel.js"]
        EelPython["Eel Python Module"]
    end
    
    subgraph "Backend Core"
        CoreFunctions["Core Functions"]
        APIHandlers["API Handlers"]
    end
    
    HomePage --> EelJS
    DeobfuscatorPage --> EelJS
    ShellPage --> EelJS
    MonitoringPage --> EelJS
    AnalyzerPage --> EelJS
    AboutPage --> EelJS
    
    EelJS <--> EelPython
    EelPython --> CoreFunctions
    EelPython --> APIHandlers
```

**Diagram: Web GUI Architecture**

Sources: `README.md:38-40`, `Pictures/Home.png`

### GUI Features

The web-based GUI is organized into several main sections, each corresponding to a core feature of De4py:

#### Home Page
The landing page of the application, providing quick access to all features.

#### Deobfuscator Page
Allows users to select and deobfuscate Python files obfuscated with various obfuscators.

- Supports various obfuscators including Jawbreaker, BlankOBF, PlusOBF, Wodx, Hyperion, and pyobfuscate.com
- Provides status feedback on the deobfuscation process
- Shows the deobfuscated output

Sources: `README.md:17-20`, `Pictures/Deobfuscator.png`

#### PyShell Page
Provides an interface for executing Python code inside target processes.

- Process selection for injection
- Code execution within the selected process
- Function retrieval from the target process
- Ability to disable exit functions
- String dumping functionality

Sources: `README.md:21-28`, `README.md:37-40`, `Pictures/Shell.png`

#### Behavior Monitoring Page
Allows monitoring of Python processes' behavior, including:

- File operations monitoring
- Process monitoring
- Network activity monitoring
- Socket content dumping
- OpenSSL content decryption and dumping
- PYC file dumping

Sources: `README.md:49-52`, `Pictures/WinAPIHooking.png`

#### File Analyzer Page
Provides tools for analyzing Python files:

- Detection of packed Python programs
- Automatic unpacking attempts
- Display of suspicious strings (IPs, websites, tokens, etc.)
- Comprehensive string analysis

Sources: `README.md:45-48`, `Pictures/Analyzer.png`

#### About Page
Displays information about De4py, including version, creators, and other relevant details.

Sources: `Pictures/About.png`

### User Experience

The GUI is designed to be intuitive and visually appealing. The README describes it as "nice-on-the-eyes" and emphasizes its user-friendly nature. The interface follows a tab-based navigation model, allowing users to easily switch between different functionality.

```mermaid
sequenceDiagram
    participant User
    participant GUI as "Web GUI"
    participant Bridge as "Eel Bridge"
    participant Backend as "Backend Core"

    User->>GUI: Open De4py application
    GUI->>Bridge: Initialize connection
    Bridge->>Backend: Start backend services
    Bridge-->>GUI: Connection established
    
    User->>GUI: Select functionality tab
    GUI->>Bridge: Request related functionality
    Bridge->>Backend: Forward request
    Backend-->>Bridge: Process request and return results
    Bridge-->>GUI: Update UI with results
    GUI-->>User: Display results
```

**Diagram: GUI Interaction Flow**

Sources: `README.md:42-44`

## Command Line Interface

The Command Line Interface (CLI) provides a text-based alternative to the GUI, allowing for automation, scripting, and remote usage. It offers access to the same core functionality as the GUI but through command-line arguments.

```mermaid
flowchart TD
    subgraph "CLI"
        Arguments["Command Arguments"]
        Commands["Available Commands"]
        Options["Command Options"]
    end
    
    subgraph "Backend Core"
        ArgumentParser["Argument Parser"]
        FunctionDispatcher["Function Dispatcher"]
        CoreFunctions["Core Functions"]
    end
    
    Arguments --> ArgumentParser
    Commands --> ArgumentParser
    Options --> ArgumentParser
    
    ArgumentParser --> FunctionDispatcher
    FunctionDispatcher --> CoreFunctions
```

**Diagram: CLI Architecture**

Sources: `README.md:42-44`, `Pictures/CLI.png`

### CLI Usage

The CLI allows users to access De4py's functionality through command-line arguments. Based on the CLI screenshot, the interface appears to be structured similarly to other command-line tools, with commands and options.

The CLI likely supports commands for:
- Deobfuscating files
- Analyzing files
- Injecting into processes
- Monitoring process behavior
- Managing plugins

While the exact command structure isn't fully visible in the provided files, the CLI appears to offer the same functionality as the GUI but in a text-based format that can be integrated into scripts and automated workflows.

Sources: `Pictures/CLI.png`, `README.md:42-44`

## Integration with Core Components

Both user interfaces integrate with De4py's core components through their respective bridges:

- The web GUI communicates through the Eel Bridge
- The CLI communicates directly with the Backend Core

```mermaid
sequenceDiagram
    participant User
    participant GUI as "Web GUI"
    participant CLI
    participant EelBridge as "Eel Bridge"
    participant BackendCore as "Backend Core"
    participant CoreComponents as "Core Components"

    alt Web GUI
        User->>GUI: Interacts with GUI
        GUI->>EelBridge: Sends request
        EelBridge->>BackendCore: Forwards request
        BackendCore->>CoreComponents: Processes request
        CoreComponents-->>BackendCore: Returns result
        BackendCore-->>EelBridge: Forwards result
        EelBridge-->>GUI: Updates interface
        GUI-->>User: Displays result
    else CLI
        User->>CLI: Runs command
        CLI->>BackendCore: Sends request
        BackendCore->>CoreComponents: Processes request
        CoreComponents-->>BackendCore: Returns result
        BackendCore-->>CLI: Formats output
        CLI-->>User: Displays result
    end
```

**Diagram: Interface Integration Flow**

Sources: `README.md:17-60`

## Additional UI Components

### Discord Rich Presence Integration

The tool includes Discord Rich Presence integration, which displays information about the current De4py session in the user's Discord status. This is implemented through the `util/rpc.py` module.

```python
# RPC (Rich Presence) shows when the tool is being used on Discord
RPC.update(
    large_image = "de4py",
    large_text = "De4py",
    details = f"De4py {config.__VERSION__}",
    state ="Python reverse engineering toolkit",
    start = start,
    buttons = [{"label": "Download", "url": "https://de4py.000.pe/"}, {"label": "Github", "url": "https://github.com/Fadi002"}]
)
```

This enhances the user experience by providing visibility of tool usage within the Discord community.

Sources: `util/rpc.py:9-28`, `util/rpc.py:29-36`

## Plugin System Support in UI

Both the GUI and CLI interfaces support the plugin system, allowing users to extend De4py's functionality with custom plugins for:

- Custom themes for the GUI
- Additional deobfuscators
- Other custom functionality

The plugin system integration with the UI enables a customizable user experience that can be tailored to specific needs.

Sources: `README.md:54-56`

## Conclusion

De4py provides two complementary user interfaces - a feature-rich web-based GUI and a flexible command-line interface. Both interfaces give access to the full range of De4py's functionality, allowing users to choose the interface that best suits their workflow and requirements.

The web GUI offers a visually appealing and intuitive experience, while the CLI provides automation and scripting capabilities. Both interfaces integrate seamlessly with De4py's core components through the appropriate bridges.

For more detailed information about specific features accessible through these interfaces, see the [Core Components](#3) section of the wiki.

---

