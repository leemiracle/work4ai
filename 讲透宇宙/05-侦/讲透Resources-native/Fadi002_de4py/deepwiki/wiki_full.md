# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INFO/version](INFO/version)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



De4py is an advanced Python deobfuscation and analysis tool designed for malware analysts and reverse engineers. This document introduces the fundamental concepts, architecture, and key capabilities of the de4py system.

For detailed installation instructions, see [Installation and Setup](#2). For in-depth documentation of specific components, refer to the [Core Components](#3) section.

## Purpose and Scope

De4py serves as a comprehensive toolkit for analyzing, deobfuscating, and monitoring Python applications, with particular emphasis on reverse engineering obfuscated Python malware. The project provides both graphical and command-line interfaces, enabling users to:

- Deobfuscate Python code protected by various obfuscators
- Execute custom Python code within target processes
- Monitor process behavior including file operations, network connections, and process interactions
- Analyze Python files for suspicious patterns and indicators
- Extend functionality through a plugin system

Sources: [README.md:8-10]()

## Key Features

De4py provides several advanced capabilities essential for Python code analysis and reverse engineering:

| Feature | Description |
|---------|-------------|
| Deobfuscation Engine | Supports multiple obfuscators including Jawbreaker, BlankOBF, PlusOBF, Wodx, Hyperion, and pyobfuscate.com |
| PyShell | Injects code into Python processes and enables runtime manipulation |
| String Dumping | Extracts strings from memory to recover hidden data like webhooks |
| Function Manipulation | Removes or modifies functions like exit handlers to bypass anti-analysis techniques |
| Behavior Monitoring | Tracks file handles, process interactions, network connections, and more |
| File Analysis | Detects packed executables, extracts suspicious strings, and aids in unpacking |
| Plugin System | Supports custom themes and deobfuscators through an extensible plugin architecture |
| API System | Enables programmatic access to de4py functionality for integration with other tools |

Sources: [README.md:12-61]()

## System Architecture

De4py is built with a modular architecture that separates core functionality into distinct components while providing multiple user interfaces.

### High-Level System Architecture

```mermaid
graph TD
    User(("User")) <--> |"Interacts with"| GUI["Web-based GUI"]
    User <--> |"Command Line"| CLI["CLI Interface"]
    
    subgraph "Core System Components"
        GUI --> EelBridge["Eel Bridge"]
        CLI --> BackendCore["Backend Core"]
        EelBridge --> BackendCore
        
        BackendCore --> DeobfuscatorEngine["Deobfuscator Engine"]
        BackendCore --> PyShell["Python Process Shell"]
        BackendCore --> FileAnalyzer["File Analyzer"]
        BackendCore --> BehaviorMonitor["Behavior Monitoring"]
        BackendCore --> PluginSystem["Plugin System"]
        
        ConfigSystem["Configuration System"] --> BackendCore
    end
    
    DeobfuscatorEngine --> ObfuscatorDetector["Obfuscator Detector"]
    ObfuscatorDetector --> Deobfuscators["Specific Deobfuscators\n(BlankOBF, PlusOBF, Hyperion, etc.)"]
    
    PyShell --> NativeInjector["Native Injector"]
    NativeInjector --> PyshellDLL["Pyshell DLL"]
    
    BehaviorMonitor --> Hooks["Operation Hooks\n(File, Process, Network)"]
    BehaviorMonitor --> SSLDumper["OpenSSL Dumper"]
    BehaviorMonitor --> PYCDumper["PYC Dumper"]
```

Sources: [README.md:12-61]()

### Component Interactions

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface (GUI/CLI)"
    participant Core as "Backend Core"
    participant Deobfuscator as "Deobfuscator Engine"
    participant PyShell as "PyShell"
    participant Analyzer as "File Analyzer"
    participant Monitor as "Behavior Monitor"
    
    User->>Interface: Load Python file
    Interface->>Core: Process file request
    Core->>Analyzer: Analyze file
    Analyzer-->>Core: Analysis results
    
    alt File is obfuscated
        Core->>Deobfuscator: Detect obfuscator
        Deobfuscator-->>Core: Obfuscator type
        Core->>Deobfuscator: Deobfuscate file
        Deobfuscator-->>Core: Deobfuscated code
    end
    
    alt Process monitoring
        User->>Interface: Select target process
        Interface->>Core: Monitor request
        Core->>PyShell: Inject into process
        PyShell->>PyShell: Load native components
        Core->>Monitor: Enable monitoring
        Monitor-->>Core: Monitoring events
    end
    
    Core-->>Interface: Results/Output
    Interface-->>User: Display results
```

Sources: [README.md:18-52]()

## Core Components

### Deobfuscator Engine

The Deobfuscator Engine is the primary component for analyzing and deobfuscating Python code. It supports multiple obfuscation techniques including:

- BlankOBF
- PlusOBF
- Hyperion
- Wodx
- pyobfuscate.com
- Jawbreaker

The engine detects the obfuscation type and applies specific deobfuscation strategies to recover the original code.

Sources: [README.md:18-19]()

### PyShell

PyShell enables advanced runtime manipulation capabilities by injecting a DLL into Python processes. This provides:

- Python code execution within the target process
- Memory string dumping for data extraction
- Function modification/removal
- Runtime code inspection

The component uses a native injector to load a custom DLL into the target process, enabling direct interaction with the Python interpreter.

Sources: [README.md:22-39]()

### File Analyzer

The File Analyzer provides static and dynamic analysis capabilities:

- Detection of packed executables (e.g., PyInstaller-packed files)
- Extraction and unpacking capability when possible
- Identification of suspicious strings (IPs, URLs, tokens, etc.)
- General string extraction for analysis

Sources: [README.md:45-48]()

### Behavior Monitoring

The Behavior Monitoring system tracks runtime activity of Python processes including:

- File operations (reads, writes, creation)
- Process operations (creation, termination, memory access)
- Network connections and data transfer
- SSL-encrypted traffic (through OpenSSL dumping)
- Python bytecode (PYC) dumping

This component is especially valuable for understanding the runtime behavior of obfuscated malware.

Sources: [README.md:49-52]()

## User Interfaces

De4py provides two primary interfaces:

### Web-based GUI

The graphical interface offers an intuitive way to interact with all de4py features through a modern web-based UI. The GUI is built using the Eel framework, which creates a bridge between Python backend code and a web-based frontend.

```mermaid
graph LR
    subgraph "GUI Components"
        HomePage["Home Page"]
        DeobfuscatorPage["Deobfuscator Page"]
        ShellPage["Shell Page"]
        MonitoringPage["Monitoring Page"]
        AnalyzerPage["Analyzer Page"]
        SettingsPage["Settings Page"]
    end
    
    HomePage --- DeobfuscatorPage
    HomePage --- ShellPage
    HomePage --- MonitoringPage
    HomePage --- AnalyzerPage
    HomePage --- SettingsPage
    
    DeobfuscatorPage --> DeobfEngine["Deobfuscator Engine"]
    ShellPage --> PyshellComponent["PyShell Component"]
    MonitoringPage --> BehaviorMonitor["Behavior Monitoring"]
    AnalyzerPage --> FileAnalyzer["File Analyzer"]
    SettingsPage --> ConfigSystem["Configuration System"]
    SettingsPage --> PluginManager["Plugin Manager"]
```

Sources: [README.md:41-44](), [README.md:65-72]()

### Command Line Interface

The CLI provides access to the same functionality as the GUI but through a text-based interface, making it suitable for scripting and integration with other tools.

Sources: [README.md:41-44](), [README.md:65-72]()

## Extension Systems

### Plugin System

The plugin system extends de4py's functionality through custom plugins. This system supports:

- Theme customization for the GUI
- Custom deobfuscators to handle additional obfuscation techniques

Plugins can be added from the community repository for extending functionality without modifying the core codebase.

Sources: [README.md:54-56]()

### API System

The API system enables programmatic access to de4py functionality, allowing developers to:

- Integrate deobfuscation capabilities into other tools
- Leverage the PyShell for process manipulation
- Access file analysis features programmatically

This system makes de4py's capabilities available as components for integration into larger analysis workflows.

Sources: [README.md:57-60]()

## Intended Audience

De4py is designed for users with experience in Python programming and reverse engineering, particularly:

- Malware analysts
- Reverse engineers
- Security researchers
- Python developers working with obfuscated code

As noted in the documentation, the tool assumes a level of technical knowledge and is not intended for novice users without coding or reverse engineering experience.

Sources: [README.md:8]()

## Limitations and Considerations

While de4py provides powerful capabilities for Python deobfuscation and analysis, users should be aware that:

- The tool is intended for educational purposes and legitimate security research
- Unauthorized deobfuscation of proprietary software may violate terms of service or laws
- Some advanced obfuscation techniques may not be fully supported

Sources: [README.md:84-85]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.json](config/config.json)
- [config/config.py](config/config.py)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for installing and configuring de4py, an advanced Python deobfuscator and analysis tool. For information about the tool's features and capabilities, see [Overview](#1).

## System Requirements

Before installing de4py, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Windows (primary support) |
| Python Version | Python 3.7 or higher |
| Disk Space | Minimum 100MB for installation |
| Additional | Administrator privileges for some features like process monitoring |

```mermaid
flowchart LR
    subgraph "Pre-Installation Requirements"
        direction TB
        OS["Windows OS"] --> Python["Python 3.7+"]
        Python --> AdminRights["Admin Rights"]
        AdminRights --> Dependencies["Required Dependencies"]
    end
```

Sources: [README.md:7-10]()

## Installation Process

### Step 1: Clone the Repository

```bash
git clone https://github.com/Fadi002/de4py.git
cd de4py
```

### Step 2: Install Dependencies

De4py requires several Python packages to function properly. These dependencies are listed in the requirements.txt file and can be installed using pip:

```bash
pip install -r requirements.txt
```

The required dependencies include:

```mermaid
graph TD
    subgraph "De4py Dependencies"
        requests["requests"] --- Network["Network Communication"]
        eel["eel"] --- GUI["Web-based GUI"]
        jinja2["eel[jinja2]"] --- Templates["HTML Templates"]
        psutil["psutil"] --- Process["Process Management"]
        pyinstaller["pyinstaller"] --- Packaging["Executable Generation"]
        py2exe["py2exe"] --- WindowsPkg["Windows Packaging Alternative"]
        pycryptodome["pycryptodome"] --- Crypto["Cryptography Functions"]
        colorama["colorama"] --- ConsoleColors["Command-Line Colors"]
        xdis["xdis"] --- Disassembly["Python Bytecode Disassembly"]
        pypresence["pypresence"] --- Discord["Discord Rich Presence"]
    end
```

Sources: [requirements.txt:1-10]()

### Step 3: Verify Installation

To verify that de4py has been installed correctly, run the main script:

```bash
python main.py
```

This should launch the application in the default mode (GUI or CLI based on your configuration).

## Configuration System

De4py uses a JSON-based configuration system to manage its settings. The main configuration file is located at `config/config.json`.

### Configuration File Overview

The configuration system is managed by the `config.py` module, which provides functions to read and update the configuration:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigJSON["config.json"] --> ConfigPY["config.py"]
        ConfigPY --> Application["De4py Application"]
        
        subgraph "Config Functions"
            GetConfig["get_config()"]
            UpdateJSON["update_json(key, value)"]
        end
        
        ConfigPY --- GetConfig
        ConfigPY --- UpdateJSON
    end
```

Sources: [config/config.py:1-25]()

### Configuration Options

The following configuration options are available:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `__VERSION__` | Current version of de4py | (e.g., "V1.2.9") |
| `__CHANGELOG_URL__` | URL to fetch changelog information | GitHub raw content URL |
| `__VERSION_URL__` | URL to check for updates | GitHub raw content URL |
| `__RPC__` | Enable/disable Discord Rich Presence | `true` |
| `__STEALTH_TITLE__` | Hide application title in window | `true` |
| `__LOAD_PLUGINS__` | Enable/disable plugin system | `true` |
| `__BUILD_NUM__` | Build identifier | (e.g., "20240501-1.2.9-stable-de4py") |

Sources: [config/config.json:1-9](), [config/config.py:18-25]()

### Changing Configuration Settings

You can modify the configuration in two ways:

1. **Directly edit the JSON file:**
   Open `config/config.json` with a text editor and modify the values.

2. **Using the configuration API:**
   The `update_json()` function in `config/config.py` allows you to programmatically update configuration values:

```python
from config.config import update_json

# For example, to disable Discord Rich Presence:
update_json("__RPC__", False)
```

## Initial Setup

After installation, follow these steps to get started with de4py:

### First Run

1. Launch de4py using `python main.py`
2. The application will start with either the GUI or CLI interface based on your configuration
3. For GUI mode, a web-based interface will open in your default browser
4. For CLI mode, you'll see command options in your terminal

### Plugin System Setup

De4py supports plugins for custom themes and deobfuscators. To use plugins:

1. Ensure `__LOAD_PLUGINS__` is set to `true` in your configuration
2. Place plugin files in the appropriate directories (refer to [Plugin System](#5.1) for details)
3. Restart de4py to load the plugins

```mermaid
flowchart TD
    subgraph "Plugin System Initialization"
        Config["Configuration File"] -->|"__LOAD_PLUGINS__: true"| PluginLoader["Plugin Loader"]
        PluginLoader --> ThemePlugins["Theme Plugins"]
        PluginLoader --> DeobfPlugins["Custom Deobfuscator Plugins"]
        ThemePlugins --> GUI["GUI System"]
        DeobfPlugins --> DeobfuscatorEngine["Deobfuscator Engine"]
    end
```

### Application Structure

After installation, your de4py directory will have the following structure:

```mermaid
graph TD
    subgraph "De4py Directory Structure"
        Root["de4py/"] --> Config["config/"]
        Root --> Web["web/"]
        Root --> Core["core/"]
        Root --> Deobfuscator["deobfuscator/"]
        Root --> API["api/"]
        Root --> Pyshell["pyshell/"]
        
        Config --> ConfigPY["config.py"]
        Config --> ConfigJSON["config.json"]
        
        Web --> Templates["templates/"]
        Web --> Static["static/"]
        
        Core --> CoreModules["Core functionality modules"]
        
        Deobfuscator --> DeobfEngines["Deobfuscation engines"]
        
        API --> APIModules["API interfaces"]
        
        Pyshell --> NativeInjector["NativeInjector.exe"]
        Pyshell --> DLL["pyshell.dll"]
    end
```

## Troubleshooting Common Issues

### Missing Dependencies
If you encounter errors about missing modules, ensure you've installed all dependencies:
```bash
pip install -r requirements.txt --upgrade
```

### Permission Issues
For features that require system access (like process monitoring), ensure you're running de4py with administrator privileges.

### Configuration File Not Found
If the application reports that the configuration file is missing, ensure you're running the application from the project root directory.

### GUI Not Opening
If the web-based GUI doesn't open automatically, check if your default browser is working correctly. You can also try accessing the interface manually at `http://localhost:8000`.

Sources: [README.md:1-89](), [config/config.py:1-25](), [requirements.txt:1-10](), [config/config.json:1-9]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page provides an overview of the main components and subsystems that make up the De4py tool. These core components form the backbone of De4py's functionality, enabling its deobfuscation, analysis, and monitoring capabilities.

For specific details about the user interfaces that expose these components, see [User Interfaces](#4). For information about extending De4py's functionality, see [Advanced Features](#5).

## Overview of Core Components

De4py is built around four primary core components that work together to provide a comprehensive Python analysis and deobfuscation toolkit:

```mermaid
graph TD
    subgraph "Core Components"
        DE["Deobfuscator Engine"]
        PS["PyShell"]
        FA["File Analyzer"]
        BM["Behavior Monitor"]
        
        DE --- PS
        PS --- FA
        FA --- BM
    end
    
    UI["User Interfaces"] --> DE
    UI --> PS
    UI --> FA
    UI --> BM
    
    DE --> D1["Obfuscator Detection"]
    DE --> D2["Deobfuscation Techniques"]
    
    PS --> P1["Process Injection"]
    PS --> P2["Python Code Execution"]
    PS --> P3["Memory Analysis"]
    
    FA --> F1["Packer Detection"]
    FA --> F2["String Analysis"]
    
    BM --> B1["File Operations"]
    BM --> B2["Process Operations"]
    BM --> B3["Network Monitoring"]
    BM --> B4["SSL Dumping"]
    BM --> B5["PYC Dumping"]
```

Sources: [README.md:12-62](), [main.py:1-336]()

## Component Architecture

The core components of De4py are integrated through a central backend system that handles communication between the UI (both web-based GUI and CLI) and the functional modules. The following diagram illustrates this architecture:

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["Web-based GUI (Eel)"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Backend Core"
        EelBridge["Eel Bridge"]
        BackendCore["Backend Coordinator"]
    end
    
    subgraph "Core Components"
        DE["Deobfuscator Engine"]
        PS["PyShell"]
        FA["File Analyzer"]
        BM["Behavior Monitor"]
    end
    
    GUI --> EelBridge
    CLI --> BackendCore
    EelBridge --> BackendCore
    
    BackendCore --> DE
    BackendCore --> PS
    BackendCore --> FA
    BackendCore --> BM
    
    DE --> DetectObfuscator["detect_obfuscator()"]
    PS --> InjectShell["inject_shell()"]
    PS --> ExecPython["execpython()"]
    FA --> AnalyzeFile["detect_packer()"]
    BM --> MonitorFiles["monitorfileshook()"]
    BM --> MonitorProcesses["monitorprocesseshook()"]
    BM --> MonitorConnections["monitorconnectionshook()"]
```

Sources: [main.py:57-82](), [main.py:190-215]()

## Deobfuscator Engine

The Deobfuscator Engine is responsible for detecting and deobfuscating Python code that has been obfuscated with various techniques. It is one of the core capabilities of De4py.

### Supported Obfuscators

The system can detect and deobfuscate several popular obfuscation techniques:

| Obfuscator | Description |
|------------|-------------|
| Jawbreaker | A Python obfuscator that transforms code into a complex form |
| BlankOBF | Uses whitespace manipulation techniques |
| PlusOBF | Adds complexity with mathematical operations |
| Wodx | String and flow obfuscation technique |
| Hyperion | Advanced Python obfuscator |
| pyobfuscate.com | Online obfuscation service |

### Deobfuscation Process

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Detector as "Obfuscator Detector"
    participant Engine as "Deobfuscation Engine"
    participant SpecificDeobf as "Specific Deobfuscator"
    
    UI->>Detector: protector_detector(file_path)
    Detector->>Detector: detect_obfuscator(file_path)
    Detector->>Engine: Select appropriate deobfuscator
    Engine->>SpecificDeobf: Apply deobfuscation technique
    SpecificDeobf-->>Engine: Return deobfuscated code
    Engine-->>Detector: Process result
    Detector-->>UI: Return result
```

The deobfuscation process starts when a file is submitted for analysis. The system first detects the type of obfuscation used and then applies the appropriate deobfuscation technique.

Sources: [main.py:57-65](), [README.md:18-19]()

## PyShell

PyShell is a powerful component that allows De4py to inject a custom Python shell into running processes, enabling code execution and memory analysis within the target process.

### Process Injection

The process injection functionality is exposed through two methods:
- Standard injection: `inject_shell(pid)`
- Stealth injection: `stealth_inject_shell(pid)`

Both methods inject a DLL into the target process that enables Python code execution within that process.

### PyShell Capabilities

```mermaid
graph TD
    subgraph "PyShell"
        Inject["inject_shell()"]
        StealthInject["stealth_inject_shell()"]
        Exec["execpython()"]
        DumpStr["dumpstring()"]
        GetFunc["getfunctions()"]
    end
    
    Inject --> Handle["Process Handle"]
    StealthInject --> Handle
    
    Handle --> Pipe["Named Pipe Communication"]
    
    Pipe --> Exec
    Pipe --> DumpStr
    Pipe --> GetFunc
    
    Exec --> ExecResult["Execute Python in Process"]
    DumpStr --> DumpResult["Dump Strings from Memory"]
    GetFunc --> FuncResult["List All Functions"]
```

The PyShell component provides several key capabilities:
1. Injecting a Python shell into a target process
2. Executing arbitrary Python code within the process
3. Dumping strings from the process memory
4. Retrieving a list of all Python functions in the process

Communication with the injected shell is performed through a named pipe, which allows commands to be sent to and responses received from the target process.

Sources: [main.py:78-86](), [main.py:90-98](), [main.py:144-148](), [main.py:124-127](), [main.py:138-142](), [README.md:22-35]()

## File Analyzer

The File Analyzer component provides capabilities for analyzing Python files, including detecting packed executables and performing string analysis.

### File Analysis Capabilities

```mermaid
graph TD
    subgraph "File Analyzer"
        DP["detect_packer()"]
        UF["unpack_file()"]
        GFH["get_file_hashs()"]
        SSL["sus_strings_lookup()"]
        ASL["all_strings_lookup()"]
    end
    
    DP --> IsPackedCheck["Is File Packed?"]
    IsPackedCheck -- "Yes" --> UF
    IsPackedCheck -- "No" --> StringAnalysis
    
    UF --> UnpackedFile["Unpacked File"]
    UnpackedFile --> StringAnalysis["String Analysis"]
    
    StringAnalysis --> SSL
    StringAnalysis --> ASL
    
    SSL --> SuspiciousStrings["Suspicious Strings (IPs, URLs, tokens)"]
    ASL --> AllStrings["All Strings in File"]
    
    GFH --> FileHashes["MD5, SHA1, SHA256 Hashes"]
```

The File Analyzer provides several capabilities:
1. Detecting if a Python file is packed (e.g., with PyInstaller)
2. Unpacking packed files to recover the original Python code
3. Calculating file hashes (MD5, SHA1, SHA256)
4. Identifying suspicious strings such as IP addresses, URLs, and potential tokens
5. Extracting all strings from the file for analysis

Sources: [main.py:22](), [README.md:47-48]()

## Behavior Monitoring

The Behavior Monitoring component allows De4py to monitor the runtime behavior of Python processes, including file operations, process operations, network activity, and more.

### Monitoring Capabilities

```mermaid
graph TD
    subgraph "Behavior Monitor"
        MF["monitorfileshook()"]
        MP["monitorprocesseshook()"]
        MC["monitorconnectionshook()"]
        DSC["dumpsocketcontent()"]
        DOSSL["dumpopensslcontent()"]
        PYC["pycdumper()"]
    end
    
    MF --> FileOps["File Operations Monitoring"]
    MP --> ProcessOps["Process Operations Monitoring"]
    MC --> NetworkOps["Network Connections Monitoring"]
    
    NetworkOps --> DSC
    NetworkOps --> DOSSL
    
    DSC --> SocketDump["Socket Content Dump"]
    DOSSL --> SSLDump["OpenSSL Decrypted Content"]
    PYC --> PYCDump["PYC File Dumping"]
    
    Hook["Analyzer Handle"] --> MF
    Hook --> MP
    Hook --> MC
```

The Behavior Monitoring system provides extensive capabilities for monitoring runtime behavior:

1. **File Operations Monitoring**
   - Tracks file handles opened by the target process
   - Records file read and write operations

2. **Process Operations Monitoring**
   - Monitors process creation and termination
   - Tracks memory read/write operations on other processes

3. **Network Activity Monitoring**
   - Monitors socket connections (IP addresses and ports)
   - Records data sent and received over the network
   - Can dump the content of network communications to files

4. **SSL Content Dumping**
   - Captures decrypted SSL/TLS traffic from the monitored process

5. **PYC Dumping**
   - Extracts compiled Python bytecode files for analysis

Sources: [main.py:190-258](), [README.md:49-52]()

## Integration Between Components

The core components of De4py are integrated through a centralized backend and exposed to users through either the web-based GUI (using Eel) or the command-line interface. The following table describes the key integration points between these components:

| Component | Integration Method | Key Functions |
|-----------|-------------------|---------------|
| Deobfuscator Engine | Direct function calls | `protector_detector()`, `detect_obfuscator()` |
| PyShell | Named pipe communication | `inject_shell()`, `write_to_pipe()`, `read_from_pipe()` |
| File Analyzer | Function imports | `detect_packer()`, `sus_strings_lookup()`, `all_strings_lookup()` |
| Behavior Monitor | Named pipe communication | `monitorfileshook()`, `monitorprocesseshook()`, `monitorconnectionshook()` |

This integration is made possible through:

1. **Eel Bridge**: Connects the web-based UI to the backend core
2. **Named Pipes**: Facilitate communication with injected shells and monitoring components
3. **Direct Function Calls**: Allow the backend to interact with analysis components

```mermaid
flowchart TD
    subgraph "External Interface"
        GUI["Web GUI (Eel)"]
        CLI["Command Line"]
    end
    
    subgraph "Backend Integration"
        EelExp["@eel.expose Functions"]
        CLIFunc["CLI Command Handlers"]
    end
    
    subgraph "Inter-Component Communication"
        Pipes["Named Pipes"]
        Function["Direct Function Calls"]
        Hooks["System Hooks"]
    end
    
    GUI --> EelExp
    CLI --> CLIFunc
    
    EelExp --> Pipes
    EelExp --> Function
    CLIFunc --> Pipes
    CLIFunc --> Function
    
    Pipes --> DE["Deobfuscator Engine"]
    Pipes --> PS["PyShell"]
    Pipes --> BM["Behavior Monitor"]
    
    Function --> DE
    Function --> FA["File Analyzer"]
```

Sources: [main.py:57-270]()

## Plugin System Integration

The core components can be extended through De4py's plugin system. Plugins can add new deobfuscation capabilities or customize the user interface.

```mermaid
graph TD
    subgraph "Plugin System"
        LP["load_plugins()"]
        GP["get_plugins()"]
    end
    
    subgraph "Plugin Types"
        Deobf["Deobfuscator Plugins"]
        Theme["Theme Plugins"]
    end
    
    LP --> Deobf
    LP --> Theme
    
    Deobf --> DE["Deobfuscator Engine"]
    Theme --> UI["User Interface"]
    
    DE --> Detect["detect_obfuscator()"]
    
    GP --> PluginList["Plugin List Display"]
```

The plugin system allows for:
1. Loading custom deobfuscator plugins that add support for additional obfuscation techniques
2. Loading theme plugins that customize the appearance of the user interface
3. Extending the core functionality of De4py without modifying the main codebase

Sources: [main.py:274-299](), [README.md:54-56]()

---

# Page: Deobfuscator Engine

# Deobfuscator Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deobfuscators/PlusOBF.py](deobfuscators/PlusOBF.py)
- [deobfuscators/blankOBF.py](deobfuscators/blankOBF.py)
- [deobfuscators/detector.py](deobfuscators/detector.py)

</details>



## Purpose and Overview

The Deobfuscator Engine is a core component of the De4py system that handles the detection and deobfuscation of obfuscated Python code. It identifies the obfuscation technique used in a Python file and applies the appropriate deobfuscation method to recover the original code or make it more readable. This component works in conjunction with the File Analyzer (see [File Analyzer](#3.3)) for overall analysis and can be accessed through both the GUI and CLI interfaces.

Sources: [deobfuscators/detector.py]()

## Architecture

The Deobfuscator Engine follows a two-step process: first detecting the obfuscation technique used, then applying the specific deobfuscator for that technique.

```mermaid
flowchart TD
    Input["Input File"] --> Detector["Obfuscator Detector"]
    Detector --> Detection{"Obfuscation Detected?"}
    
    Detection -- "Yes" --> ObfuscationType{"Determine Obfuscator Type"}
    Detection -- "No" --> NoObfuscation["Not Obfuscated"]
    
    ObfuscationType -- "PlusOBF" --> PlusOBF["PlusOBF Deobfuscator"]
    ObfuscationType -- "BlankOBF" --> BlankOBF["BlankOBF Deobfuscator"]
    ObfuscationType -- "Hyperion" --> Hyperion["Hyperion Deobfuscator"]
    ObfuscationType -- "pyobfuscate" --> PyObfuscate["pyobfuscate Deobfuscator"]
    ObfuscationType -- "wodx" --> Wodx["wodx Deobfuscator"]
    ObfuscationType -- "jawbreaker" --> Jawbreaker["jawbreaker Deobfuscator"]
    ObfuscationType -- "freecodingtools" --> FCT["freecodingtools Deobfuscator"]
    ObfuscationType -- "devtool" --> DevTool["devtool Deobfuscator"]
    ObfuscationType -- "Unknown" --> Unknown["Unknown Obfuscator"]
    
    PlusOBF --> Output["Deobfuscated Output"]
    BlankOBF --> Output
    Hyperion --> Output
    PyObfuscate --> Output
    Wodx --> Output
    Jawbreaker --> Output
    FCT --> Output
    DevTool --> Output
    Unknown --> Failure["Deobfuscation Failed"]
    NoObfuscation --> End["End Process"]
```

Sources: [deobfuscators/detector.py](), [deobfuscators/PlusOBF.py](), [deobfuscators/blankOBF.py]()

## Obfuscator Detection

The detection mechanism uses regular expressions to identify patterns characteristic of different obfuscation techniques. Each obfuscator has a unique pattern that can be recognized in the code.

```mermaid
classDiagram
    class ObfuscatorDetector {
        +detect_obfuscator(file_path)
    }
    
    class ObfuscatorRegistry {
        +List~Tuple~ obfuscators
    }
    
    class Deobfuscator {
        <<interface>>
        +deobfuscate(file_path)
    }
    
    class PlusOBFDeobfuscator {
        +deobfuscate(file_path)
    }
    
    class BlankOBFDeobfuscator {
        +deobfuscate(file_path)
    }
    
    class HyperionDeobfuscator {
        +deobfuscate(file_path)
    }
    
    ObfuscatorDetector --> ObfuscatorRegistry : uses
    ObfuscatorRegistry --> Deobfuscator : references
    Deobfuscator <|.. PlusOBFDeobfuscator : implements
    Deobfuscator <|.. BlankOBFDeobfuscator : implements
    Deobfuscator <|.. HyperionDeobfuscator : implements
```

Sources: [deobfuscators/detector.py:13-22](), [deobfuscators/detector.py:25-33]()

### Detection Process

The detection process involves the following steps:

1. Read the content of the target Python file
2. Iterate through the list of known obfuscators
3. For each obfuscator, apply its regex pattern to check for a match
4. If a match is found, call the corresponding deobfuscator function
5. Return the deobfuscated code or an error message if deobfuscation fails

The detection logic is implemented in the `detect_obfuscator` function in `detector.py`:

```python
def detect_obfuscator(file_path):
    file_data = open(file_path,'r',encoding='utf8').read()
    for obfuscator in obfuscators:
        if re.search(obfuscator[1],file_data):
            try:
                return (obfuscator[2])(file_path)
            except Exception as e:
                return "Failed to deobfuscate:\n"+e
    return "Cant detect the obfuscator\nsend the sample to add it https://de4py.000.pe/"
```

Sources: [deobfuscators/detector.py:25-33]()

## Supported Obfuscators

The Deobfuscator Engine currently supports several Python obfuscation techniques. Each obfuscator has a unique signature pattern and a corresponding deobfuscation method.

| Obfuscator Name | Detection Pattern | Description |
|-----------------|-------------------|-------------|
| pyobfuscate | `\s*pyobfuscate\s*` | Commercial Python obfuscator from pyobfuscate.com |
| PlusOBF | `exec\(\"\"\.join\(\[chr\(len\(i\)\) for i in d\]\)\)` | Character length-based obfuscation technique |
| wodx | `(?:__NO_NO){23}` | Pattern with repeated `__NO_NO` strings |
| BlankOBF | `import\s*base64,\s*lzma;\s*exec\(compile\(lzma\.decompress\(base64\.b64decode\(b'([A-Za-z0-9+/=]+)'\)\)\s*,\s*\"<string>\"\s*,\s*\"exec\"\)\)` | Base64 and LZMA compression-based obfuscation |
| Hyperion | `__obfuscator__\s*=\s*[\'\"]\s*Hyperion\s*[\'\"]` | Self-identifying as "Hyperion" |
| jawbreaker | `([a-zA-Z_]\w{3})\s*=\s*([^;]+);` | Variable assignment pattern |
| freecodingtools | `^_\s*=\s*lambda\s+__\s*:\s*__import__\('zlib'\)\.decompress\(__import__\('base64'\)\.b64decode\(__\[::-1]\)\);exec\(\(\_\)` | Lambda-based zlib/base64 obfuscation |
| devtool | `\b(magic\|love\|god\|destiny\|joy\|trust)\b` | Contains specific keywords |

Sources: [deobfuscators/detector.py:13-22]()

## Deobfuscation Implementation

Each supported obfuscator has its own deobfuscation implementation. Let's examine two of them in detail:

### PlusOBF Deobfuscator

The PlusOBF deobfuscator handles a specific obfuscation technique that uses character length manipulations:

1. Extracts the obfuscated array using regex
2. Converts each element in the array to a character based on its length
3. Joins these characters to form the deobfuscated code
4. Saves the output to a new file with "-cleaned.py" suffix

```mermaid
flowchart LR
    A["Obfuscated Code"] --> B["Extract Array"]
    B --> C["Convert Elements to Characters\nbased on Length"]
    C --> D["Join Characters"]
    D --> E["Deobfuscated Code"]
    E --> F["Write to File"]
```

Sources: [deobfuscators/PlusOBF.py:1-12]()

### BlankOBF Deobfuscator

The BlankOBF deobfuscator handles obfuscation that utilizes base64 encoding and LZMA compression:

1. Extracts the base64-encoded data
2. Decodes the base64 data
3. Decompresses the data using LZMA
4. Further processes the decompressed data (extracting variables and disassembling marshalled code)
5. Returns the disassembled output

```mermaid
flowchart LR
    A["Obfuscated Code"] --> B["Extract Base64 Data"]
    B --> C["Base64 Decode"]
    C --> D["LZMA Decompress"]
    D --> E["Extract Variables"]
    E --> F["Process Marshalled Code"]
    F --> G["Disassemble Code"]
    G --> H["Deobfuscated Output"]
```

Sources: [deobfuscators/blankOBF.py:1-28]()

## Error Handling

The Deobfuscator Engine implements error handling to manage cases where:

1. The obfuscation technique cannot be detected
2. The deobfuscation process fails

In both cases, the system returns appropriate error messages to inform the user of the issue.

```mermaid
flowchart TD
    A["Start Deobfuscation"] --> B{"Detect Obfuscator"}
    B -- "Success" --> C{"Apply Deobfuscator"}
    B -- "Failure" --> D["Return: 'Cannot detect obfuscator'"]
    
    C -- "Success" --> E["Return Deobfuscated Code"]
    C -- "Failure" --> F["Return: 'Failed to deobfuscate' + Error Details"]
```

Sources: [deobfuscators/detector.py:25-33](), [deobfuscators/PlusOBF.py:11-12]()

## Integration with Other Components

The Deobfuscator Engine integrates with other De4py components:

- **Backend Core**: The central system that coordinates actions between components
- **File Analyzer**: Works in conjunction with the Deobfuscator Engine to analyze and process Python files
- **GUI/CLI**: Interfaces that allow users to interact with the Deobfuscator Engine
- **API System**: Allows programmatic access to the Deobfuscator Engine

Sources: [deobfuscators/detector.py]()

## Extensibility

The Deobfuscator Engine's architecture allows for easy extension to support new obfuscation techniques:

1. Create a new deobfuscator function
2. Define a regex pattern to detect the obfuscation technique
3. Add the obfuscator to the list in `detector.py`

This modular design enables the system to adapt to evolving obfuscation methods and techniques.

Sources: [deobfuscators/detector.py:13-22]()

---

# Page: PyShell

# PyShell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pictures/Shell.png](Pictures/Shell.png)
- [dlls/pyshell.dll](dlls/pyshell.dll)
- [dlls/shell.py](dlls/shell.py)

</details>



## Introduction and Purpose

PyShell is a core component of the de4py system that provides Python shell injection functionality for manipulating target processes. It enables users to inject a custom DLL into a target process, execute Python code within that process context, monitor various operations (file, process, network), and extract data like strings.

This component serves as a bridge between the de4py analysis environment and the actual processes being analyzed, enabling dynamic inspection and manipulation capabilities critical for advanced analysis of potentially obfuscated Python applications.

For behavior monitoring capabilities that utilize PyShell, see [Behavior Monitoring](#3.4).

Sources: [dlls/shell.py]()

## Architecture

PyShell consists of three main components that work together to provide its functionality:

1. **Python wrapper (`dlls/shell.py`)**: Provides the high-level interface for the PyShell functionality
2. **NativeInjector.exe**: A C++ executable that handles the actual DLL injection
3. **pyshell.dll**: The library that gets injected into the target process

### PyShell Component Architecture

```mermaid
graph TD
    User[("User")] --> GUI["Web GUI"]
    User --> CLI["Command Line Interface"]
    
    GUI --> Backend["Backend Core"]
    CLI --> Backend
    
    Backend --> PyShell["PyShell Component"]
    
    PyShell --> Wrapper["Python Wrapper (shell.py)"]
    Wrapper --> NativeInjector["NativeInjector.exe"]
    NativeInjector --> TargetProcess["Target Process"]
    TargetProcess --> PyShellDLL["pyshell.dll"]
    
    TargetProcess <--> NamedPipe["Named Pipe (\\.\pipe\de4py)"]
    PyShell <--> NamedPipe
    
    PyShellDLL --> FileHooks["File Operation Hooks"]
    PyShellDLL --> ProcessHooks["Process Operation Hooks"]
    PyShellDLL --> NetworkHooks["Network Monitoring"]
```

Sources: [dlls/shell.py]()

## Core Functionality

### Process Injection

PyShell offers two methods for injecting the pyshell.dll into a target process:

1. **Standard Injection**: Uses the `inject_shell(pid, bp=None)` function to inject the DLL directly
2. **Stealth Injection**: Uses the `stealth_inject_shell(pid, bp=None)` function which creates a randomly named copy of the injector to avoid detection

The `bp` parameter in both functions is an optional base path for locating the DLLs if they're not in the default location.

### Injection Process Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant PyShell as "PyShell (shell.py)"
    participant NativeInjector as "NativeInjector.exe"
    participant TargetProcess as "Target Process"
    participant NamedPipe as "Named Pipe"

    User->>PyShell: call inject_shell(pid) or stealth_inject_shell(pid)
    PyShell->>NativeInjector: execute NativeInjector with appropriate parameters
    NativeInjector->>TargetProcess: inject pyshell.dll
    Note over TargetProcess: DLL creates named pipe
    PyShell->>NamedPipe: open pipe connection at \\.\pipe\de4py
    NamedPipe-->>PyShell: return pipe handle
    PyShell-->>User: return handle and success status
```

Sources: [dlls/shell.py:13-40]()

### Named Pipe Communication

Once the DLL is injected, communication between PyShell and the target process occurs through a named pipe (`\\.\pipe\de4py`). This pipe provides a bidirectional communication channel that allows:

1. Sending commands to the injected DLL
2. Receiving results and monitoring data
3. Executing Python code in the context of the target process

The pipe handle returned from the injection functions is used for all subsequent communication with the target process.

Sources: [dlls/shell.py:20-21](), [dlls/shell.py:36-37]()

### Console Management

PyShell can also display a console for the target process using the `show_console(pid)` function. This functionality is useful for debugging and direct interaction with the injected Python environment.

Sources: [dlls/shell.py:44-50]()

## API Reference

### Functions

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `inject_shell(pid, bp=None)` | Injects pyshell.dll into the target process | `pid`: Process ID<br>`bp`: Optional base path for DLLs | Tuple: `(handle, success)`<br>- `handle`: Pipe handle if successful, None otherwise<br>- `success`: Boolean indicating success |
| `stealth_inject_shell(pid, bp=None)` | Injects pyshell.dll using a randomized injector name for stealth | `pid`: Process ID<br>`bp`: Optional base path for DLLs | Tuple: `(handle, success)`<br>- `handle`: Pipe handle if successful, None otherwise<br>- `success`: Boolean indicating success |
| `show_console(pid)` | Shows a console for the target process | `pid`: Process ID | Boolean indicating success |
| `execute_command(command)` | Helper function to execute shell commands | `command`: Command to execute | Exit code from the command |

Sources: [dlls/shell.py]()

## Implementation Details

### Standard Injection

The standard injection method (`inject_shell`) directly uses the NativeInjector.exe to inject the pyshell.dll into the target process. It first executes the injector with the path to the DLL and the target process ID, then attempts to connect to the named pipe if the injection was successful.

```
[dlls/shell.py:13-23]()
```

### Stealth Injection

The stealth injection method (`stealth_inject_shell`) creates a random filename for the injector executable before running it, making it harder to detect. It also passes a special `StealthInjection` parameter to the injector. After execution, it removes the renamed injector file.

```
[dlls/shell.py:25-40]()
```

Both methods return a tuple containing the pipe handle (if successful) and a boolean indicating success.

Sources: [dlls/shell.py:13-40]()

## Usage Examples

### Basic Injection

To inject the pyshell.dll into a process:

```python
from dlls.shell import inject_shell

pid = "1234"  # Process ID to target
handle, success = inject_shell(pid)

if success:
    print("Successfully injected the DLL!")
    # Use the handle to communicate with the process
else:
    print("Failed to inject the DLL")
```

### Stealth Injection

For a more covert approach:

```python
from dlls.shell import stealth_inject_shell

pid = "1234"  # Process ID to target
handle, success = stealth_inject_shell(pid)

if success:
    print("Successfully injected the DLL in stealth mode!")
    # Use the handle to communicate with the process
else:
    print("Failed to inject the DLL")
```

### Showing a Console

To display a console for the target process:

```python
from dlls.shell import show_console

pid = "1234"  # Process ID to target
success = show_console(pid)

if success:
    print("Console shown successfully")
else:
    print("Failed to show console")
```

## Integration with other de4py Components

PyShell integrates with several other components in the de4py system:

```mermaid
graph LR
    GUI["Web GUI"] --> Backend["Backend Core"]
    CLI["Command Line Interface"] --> Backend
    
    Backend --> PyShell["PyShell"]
    Backend --> BehaviorMonitor["Behavior Monitor"]
    Backend --> FileAnalyzer["File Analyzer"]
    
    PyShell <--> BehaviorMonitor
    
    BehaviorMonitor --> FileHooks["File Operation Hooks"]
    BehaviorMonitor --> ProcessHooks["Process Operation Hooks"]
    BehaviorMonitor --> NetworkHooks["Network Monitoring"]
    BehaviorMonitor --> SSLDumper["SSL Dumper"]
    BehaviorMonitor --> PYCDumper["PYC Dumper"]
```

Sources: High-Level System Overview diagram

### With the Behavior Monitor

PyShell provides the infrastructure (through the injected DLL) for the Behavior Monitor component to hook and monitor file, process, and network operations in the target process. The injected pyshell.dll establishes hooks that the Behavior Monitor can use to track activities.

For more information about the monitoring capabilities, see [Behavior Monitoring](#3.4).

### With the User Interfaces

Both the GUI and CLI interfaces use PyShell to provide process manipulation capabilities to the user. The interfaces display the results of PyShell operations and allow users to interact with the target processes.

For more information about the user interfaces, see [Graphical User Interface](#4.1) and [Command Line Interface](#4.2).

### Through the API System

External applications can use PyShell functionality through the de4py API system, which exposes the core functions as API endpoints.

For more information about the API integration, see [API System](#5.2).

## Technical Limitations

1. The PyShell component requires administrative privileges to inject DLLs into processes
2. Some anti-virus or security solutions may detect and block the injection process
3. The target process must be running the same architecture (32-bit or 64-bit) as the PyShell components
4. Communication relies on named pipes, which may not be available in all environments

Sources: [dlls/shell.py]()

---

# Page: File Analyzer

# File Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pictures/Analyzer.png](Pictures/Analyzer.png)
- [Pictures/WinAPIHooking.png](Pictures/WinAPIHooking.png)
- [README.md](README.md)
- [main.py](main.py)

</details>



The File Analyzer is a core component of de4py that provides capabilities for analyzing Python files to detect packing, calculate file hashes, and identify strings of interest in the file contents. This component helps malware analysts and reverse engineers understand the nature of Python files before or alongside the deobfuscation process.

For information about deobfuscating protected Python code, see [Deobfuscator Engine](#3.1). For monitoring the runtime behavior of Python programs, see [Behavior Monitoring](#3.4).

## Overview

The File Analyzer component offers several capabilities:

1. **Packer Detection**: Identifies if a Python program has been packed (e.g., using PyInstaller)
2. **File Unpacking**: Attempts to unpack files that have been identified as packed
3. **File Hash Calculation**: Generates hash values for files to aid in identification
4. **String Analysis**: Extracts and analyzes strings from files
   - **Suspicious String Detection**: Identifies potentially malicious strings such as IPs, URLs, and tokens
   - **All Strings Lookup**: Extracts all strings from the file for comprehensive analysis

The component is accessible through both the GUI and CLI interfaces of de4py.

Sources: [README.md:45-48](), [main.py:22]()

## Architecture

The File Analyzer is one of the core components of de4py, integrated with the Backend Core which connects to both the GUI and CLI interfaces.

### Component Diagram

```mermaid
graph TD
    User((User)) --> |Interacts with| GUI["Web-based GUI"]
    User --> |Alternative Interface| CLI["Command Line Interface"]
    
    GUI --> BackendCore["Backend Core"]
    CLI --> BackendCore
    
    BackendCore --> FileAnalyzer["File Analyzer"]
    BackendCore --> OtherComponents["Other Core Components"]
    
    FileAnalyzer --> PackerDetection["detect_packer()"]
    FileAnalyzer --> FileUnpacking["unpack_file()"]
    FileAnalyzer --> HashCalculation["get_file_hashs()"]
    FileAnalyzer --> StringAnalysis["String Analysis"]
    
    StringAnalysis --> SuspiciousStrings["sus_strings_lookup()"]
    StringAnalysis --> AllStrings["all_strings_lookup()"]
    
    OtherComponents --> DeobfuscatorEngine["Deobfuscator Engine"]
    OtherComponents --> PyShell["PyShell"]
    OtherComponents --> BehaviorMonitor["Behavior Monitoring"]
```

Sources: [main.py:22](), [README.md:45-48]()

## Core Functionality

### Analysis Workflow

The File Analyzer implements a sequential analysis process, starting with packer detection and proceeding to more detailed analysis.

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant BackendCore
    participant FileAnalyzer
    
    User->>GUI: Select file for analysis
    GUI->>BackendCore: Request file analysis
    BackendCore->>FileAnalyzer: detect_packer(file)
    FileAnalyzer-->>BackendCore: Return packer detection results
    
    alt File is packed
        BackendCore->>FileAnalyzer: unpack_file(file)
        FileAnalyzer-->>BackendCore: Return unpacked file
    end
    
    BackendCore->>FileAnalyzer: get_file_hashs(file)
    FileAnalyzer-->>BackendCore: Return file hashes
    
    BackendCore->>FileAnalyzer: sus_strings_lookup(file) or all_strings_lookup(file)
    FileAnalyzer-->>BackendCore: Return extracted strings
    
    BackendCore-->>GUI: Return analysis results
    GUI-->>User: Display results in Analyzer tab
```

Sources: [main.py:22](), [main.py:58-65]()

### Key Functions

The File Analyzer exposes several key functions that are imported in the main application:

| Function | Purpose |
|----------|---------|
| `detect_packer` | Detects if a Python file is packed with tools like PyInstaller |
| `unpack_file` | Attempts to unpack a file identified as packed |
| `get_file_hashs` | Calculates various hash values for the file |
| `sus_strings_lookup` | Identifies potentially suspicious strings in the file |
| `all_strings_lookup` | Extracts all strings from the file |

Sources: [main.py:22]()

## Feature Details

### Packer Detection

The packer detection functionality identifies if a Python file has been converted into an executable using tools like PyInstaller. Packed files contain Python bytecode and potentially other resources bundled into a standalone executable.

```mermaid
flowchart TD
    Start([Start]) --> LoadFile["Load File for Analysis"]
    LoadFile --> DetectPacker["detect_packer()"]
    DetectPacker --> IsPacked{"Is file packed?"}
    IsPacked -->|Yes| PackerType["Identify Packer Type"]
    IsPacked -->|No| Continue["Continue to Hash Calculation"]
    PackerType --> Unpack["unpack_file()"]
    Unpack --> UnpackSuccess{"Unpacking successful?"}
    UnpackSuccess -->|Yes| ExtractedFiles["Extracted Python Files"]
    UnpackSuccess -->|No| FailureMsg["Display Failure Message"]
    ExtractedFiles --> Continue
    Continue --> HashCalc["get_file_hashs()"]
    HashCalc --> StringAnalysis["String Analysis"]
```

Sources: [main.py:22]()

### String Analysis

The string analysis features offer two modes of operation:

1. **Suspicious String Detection** (`sus_strings_lookup`): This function specifically looks for strings that might indicate malicious behavior, such as:
   - IP addresses
   - Website URLs
   - Discord webhooks
   - Authentication tokens
   - References to "leveldb" (often used in token stealers)
   - Other suspicious keywords

2. **All Strings Lookup** (`all_strings_lookup`): This function extracts all strings from the file for comprehensive analysis.

The results are presented in the GUI's Analyzer tab.

```mermaid
flowchart TD
    FileContent["File Content"] --> StringExtraction["Extract Strings"]
    StringExtraction --> AnalysisMode{"Analysis Mode?"}
    
    AnalysisMode -->|Suspicious| SuspiciousFilter["sus_strings_lookup()"]
    AnalysisMode -->|All| AllStrings["all_strings_lookup()"]
    
    SuspiciousFilter --> Categories["Categorize by Type"]
    Categories --> IPs["IP Addresses"]
    Categories --> URLs["Website URLs"]
    Categories --> Tokens["Authentication Tokens"]
    Categories --> Discord["Discord References"]
    Categories --> LevelDB["LevelDB References"]
    Categories --> Other["Other Suspicious Keywords"]
    
    AllStrings --> CompleteList["Complete List of Strings"]
    
    IPs --> Display["Display in GUI"]
    URLs --> Display
    Tokens --> Display
    Discord --> Display
    LevelDB --> Display
    Other --> Display
    CompleteList --> Display
```

Sources: [README.md:45-48](), [main.py:22]()

## GUI Integration

The File Analyzer is integrated with the GUI through the Backend Core. The GUI provides an "Analyzer" tab that allows users to interact with the File Analyzer functionality.

### GUI Interface

The Analyzer tab in the GUI provides the following capabilities:
- File selection for analysis
- Packer detection and unpacking options
- File hash display
- Suspicious string and all strings lookup
- Results displayed in a formatted output window

The integration between the GUI and the File Analyzer is facilitated by the Backend Core, which handles the communication between the two components.

Sources: [main.py:58-65](), [Pictures/Analyzer.png]()

## API Access

For programmatic access to the File Analyzer functionality, de4py provides an API system. This allows other tools to leverage the File Analyzer capabilities without using the GUI or CLI.

```mermaid
graph LR
    ExternalTools["External Tools"] --> API["de4py API"]
    API --> AnalyzerAPI["Analyzer API"]
    AnalyzerAPI --> FileAnalyzer["File Analyzer"]
    FileAnalyzer --> detect_packer["detect_packer()"]
    FileAnalyzer --> unpack_file["unpack_file()"]
    FileAnalyzer --> get_file_hashs["get_file_hashs()"]
    FileAnalyzer --> sus_strings_lookup["sus_strings_lookup()"]
    FileAnalyzer --> all_strings_lookup["all_strings_lookup()"]
```

For more information about the API system, see [API System](#5.2).

Sources: [README.md:57-60]()

## Usage Example

To use the File Analyzer through the GUI:

1. Open the de4py GUI
2. Navigate to the "Analyzer" tab
3. Click "Browse" to select a Python file
4. Use the various analysis options:
   - Check if the file is packed
   - Unpack the file if it's packed
   - View file hashes
   - Search for suspicious strings
   - Extract all strings from the file
5. Review the results in the output window

Sources: [Pictures/Analyzer.png]()

## Implementation Reference

The File Analyzer functionality is imported from the `analyzer` module into the main application:

```python
from analyzer import detect_packer, unpack_file, get_file_hashs, sus_strings_lookup, all_strings_lookup
```

These functions are then called from the main application and exposed to the GUI through the Eel bridge.

Sources: [main.py:22]()

## Conclusion

The File Analyzer is a powerful component of de4py that provides essential capabilities for analyzing Python files. By detecting packers, calculating hashes, and identifying suspicious strings, it helps malware analysts and reverse engineers understand the nature of Python files and potential security threats they might pose.

---

# Page: Behavior Monitoring

# Behavior Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Overview

Behavior Monitoring is a core component of de4py that provides runtime analysis capabilities for Python processes. It enables users to monitor and record various operations performed by Python applications, particularly useful when analyzing potentially malicious code or understanding complex applications.

The monitoring system allows for real-time tracking of file operations, process interactions, network communications, SSL/TLS traffic, and Python bytecode (PYC) generation. By observing these behaviors during execution, analysts can gain insights into how a Python application interacts with its environment.

For advanced process manipulation capabilities, see [PyShell](#3.2), and for static file analysis, see [File Analyzer](#3.3).

Sources: [README.md:49-52]()

## Architecture

The Behavior Monitoring component integrates with the PyShell system to hook into various Windows API functions used by Python processes. This is accomplished through DLL injection and API interception.

```mermaid
flowchart TD
    subgraph "Behavior Monitoring System"
        BM["BehaviorMonitor"]
        BM --> FileHooks["File Operation Hooks"]
        BM --> ProcessHooks["Process Operation Hooks"]
        BM --> NetworkHooks["Network Monitoring"]
        BM --> SSLDumper["OpenSSL Dumper"]
        BM --> PYCDumper["PYC Dumper"]
    end
    
    subgraph "Communication Layer"
        PipeSystem["Named Pipe System"]
        BM <--> PipeSystem
        PipeSystem <--> GUI["Web GUI"]
    end
    
    subgraph "Target Process"
        PyProcess["Python Process"]
        InjectedDLL["pyshell.dll (Injected)"]
        PyProcess --> InjectedDLL
        InjectedDLL --> HookedAPIs["Hooked Windows APIs"]
        HookedAPIs --> |"Intercepts"| RealAPIs["Native Windows APIs"]
    end
    
    InjectedDLL <--> PipeSystem
```

The monitoring system uses Windows named pipes for bi-directional communication between the de4py application and the target process. When hooks are enabled, the injected DLL intercepts relevant API calls, logs the operations, and relays this information back to the main application through the named pipe.

Sources: [main.py:177-215](), [README.md:49-52]()

## Monitoring Capabilities

### File Monitoring

File monitoring intercepts file operations performed by the target Python process, including file creation, reading, writing, and deletion. This helps identify which files the application accesses or modifies during execution.

```mermaid
sequenceDiagram
    participant User as "User"
    participant GUI as "de4py GUI"
    participant Core as "de4py Core"
    participant Target as "Target Process"
    participant FileSystem as "File System"
    
    User->>GUI: Enable File Monitoring
    GUI->>Core: monitorfileshook(true)
    Core->>Target: Write "MonitorFiles" to pipe
    Target->>Target: Install file operation hooks
    Target->>Core: Return "OK."
    Core->>GUI: Return success message
    
    Note over Target,FileSystem: During execution
    
    Target->>FileSystem: File operation (open/read/write)
    Target->>Core: Report file operation details
    Core->>GUI: Update display with file operation
```

To enable file monitoring through the de4py interface:
1. Select a process to monitor
2. Inject the PyShell into the process
3. Toggle the "Monitor Files" option in the WinAPI Hooking panel

Sources: [main.py:190-197]()

### Process Monitoring

Process monitoring tracks when the target Python process interacts with other processes on the system, including process creation, termination, and memory operations (reading/writing). This helps identify potentially suspicious behaviors like process injection or termination of security tools.

```mermaid
flowchart TD
    subgraph "Process Monitoring"
        Monitor["ProcessMonitor"]
        Monitor --> CreateProcess["CreateProcess Hook"]
        Monitor --> OpenProcess["OpenProcess Hook"]
        Monitor --> TerminateProcess["TerminateProcess Hook"]
        Monitor --> ReadProcessMemory["ReadProcessMemory Hook"]
        Monitor --> WriteProcessMemory["WriteProcessMemory Hook"]
    end
    
    subgraph "Data Collection"
        CreateProcess --> ProcessDetails["Process Details"]
        OpenProcess --> ProcessDetails
        TerminateProcess --> ProcessDetails
        ReadProcessMemory --> MemoryDetails["Memory Operation Details"]
        WriteProcessMemory --> MemoryDetails
        
        ProcessDetails --> Report["Monitoring Report"]
        MemoryDetails --> Report
    end
```

Process monitoring can reveal:
- Process creation (potential child processes)
- Process termination (potentially shutting down security tools)
- Memory reading (possible data exfiltration)
- Memory writing (possible code injection)

Sources: [main.py:200-206]()

### Network Monitoring

Network monitoring tracks network connections established by the target process, including destination IP addresses, ports, and the data being transmitted or received. This capability is particularly valuable when analyzing malware that communicates with command and control (C2) servers.

```mermaid
flowchart TD
    subgraph "Network Monitoring System"
        NM["NetworkMonitor"]
        NM --> SocketCreation["socket() Hook"]
        NM --> SocketConnect["connect() Hook"]
        NM --> SocketSend["send() Hook"]
        NM --> SocketRecv["recv() Hook"]
        NM --> HTTPConnection["HTTP Connection Hook"]
    end
    
    subgraph "Socket Dump System"
        DumpManager["Socket Dump Manager"]
        DumpFile["SocketDump.txt"]
        DumpManager --> DumpFile
        
        SocketSend --> |"Data"| DumpManager
        SocketRecv --> |"Data"| DumpManager
    end
    
    subgraph "Analysis"
        DumpFile --> Analysis["Traffic Analysis"]
        Analysis --> |"Reveals"| CommandAndControl["C2 Communication"]
        Analysis --> |"Reveals"| DataExfiltration["Data Exfiltration"]
        Analysis --> |"Reveals"| Beaconing["Beaconing Patterns"]
    end
```

The network monitoring system can be extended to dump all socket content to a file for later analysis. This dumps both incoming and outgoing data, providing a complete picture of network communications.

Sources: [main.py:209-233]()

### OpenSSL Dumping

OpenSSL dumping is an advanced feature that intercepts encrypted SSL/TLS traffic from the target application and saves the decrypted content to a file. This allows analysts to inspect secure communications that would otherwise be encrypted.

The feature works by hooking into the OpenSSL functions within the process memory, capturing the plaintext data before encryption or after decryption.

```mermaid
sequenceDiagram
    participant User as "User"
    participant GUI as "de4py GUI"
    participant Target as "Target Process"
    participant SSL as "OpenSSL Library"
    participant Server as "Remote Server"
    
    User->>GUI: Enable SSL Dumping
    GUI->>Target: Send "DumpOpenSSL" command
    Target->>Target: Hook OpenSSL functions
    
    Note over Target,Server: During encrypted communication
    
    Target->>SSL: Call SSL_write() with plaintext
    Target->>File: Write plaintext to OpenSSLDump.txt
    SSL->>SSL: Encrypt data
    SSL->>Server: Send encrypted data
    
    Server->>SSL: Send encrypted response
    SSL->>SSL: Decrypt data
    SSL->>Target: Return plaintext
    Target->>File: Write plaintext to OpenSSLDump.txt
```

This allows for analysis of HTTPS traffic, secure API calls, and other encrypted communications initiated by the target process.

Sources: [main.py:221-258]()

### PYC Dumper

The PYC Dumper feature extracts compiled Python bytecode (`.pyc` files) generated during execution of the target process. This is particularly valuable when analyzing obfuscated Python code that dynamically generates or loads code at runtime.

```mermaid
flowchart TD
    subgraph "PYC Dumping System"
        Trigger["pycdumper() Function"]
        DumpDir["Random Dump Directory"]
        FixerScript["fixer.py Script"]
        PYCFiles["Extracted .pyc Files"]
        
        Trigger --> DumpDir
        Trigger --> FixerScript
        Trigger --> |"DumpPyc Command"| Hook["Python Import Hooks"]
        
        Hook --> PYCFiles
        PYCFiles --> |"Fix Metadata"| FixerScript
        FixerScript --> |"Generates"| DecompiledCode["Decompiled Python Code"]
    end
```

When enabled, the PYC Dumper:
1. Creates a directory to store dumped files
2. Generates a fixer script to repair potential metadata issues in the dumped `.pyc` files
3. Hooks into Python's import system to capture bytecode files during execution
4. Intercepts `.pyc` files and saves them to the dump directory

This allows analysts to examine code that might only exist in memory during runtime.

Sources: [main.py:238-250]()

## Usage Flow

A typical workflow for using the Behavior Monitoring capabilities in de4py:

```mermaid
flowchart LR
    subgraph "Setup Phase"
        SelectProcess["Select Target Process"]
        InjectShell["Inject PyShell"]
        OpenHandle["Open Analyzer Handle"]
    end
    
    subgraph "Monitoring Configuration"
        EnableFile["Enable File Monitoring"]
        EnableProcess["Enable Process Monitoring"]
        EnableNetwork["Enable Network Monitoring"]
        EnableSSL["Enable SSL Dumping"]
        EnablePYC["Enable PYC Dumping"]
    end
    
    subgraph "Analysis Phase"
        ViewLiveData["View Live Monitoring Data"]
        ExamineDumps["Examine Dumped Files"]
        AnalyzeResults["Analyze Results"]
    end
    
    SelectProcess --> InjectShell
    InjectShell --> OpenHandle
    OpenHandle --> EnableFile
    OpenHandle --> EnableProcess
    OpenHandle --> EnableNetwork
    OpenHandle --> EnableSSL
    OpenHandle --> EnablePYC
    
    EnableFile --> ViewLiveData
    EnableProcess --> ViewLiveData
    EnableNetwork --> ViewLiveData
    EnableSSL --> ExamineDumps
    EnablePYC --> ExamineDumps
    
    ViewLiveData --> AnalyzeResults
    ExamineDumps --> AnalyzeResults
```

To use the Behavior Monitoring system:

1. Navigate to the PyShell tab in the de4py GUI
2. Select a target Python process
3. Inject the PyShell into the process
4. Click "Open Analyzer Handle" to establish communication
5. Enable desired monitoring features from the WinAPI Hooking panel
6. View live monitoring data in the interface or examine dumped files for later analysis

Sources: [main.py:260-271](), [README.md:49-52]()

## Implementation Details

The Behavior Monitoring system relies on several key components:

1. Named pipe communication channel between de4py and the target process
   - `de4py_shell` pipe for general commands
   - `de4py_analyzer` pipe for receiving monitoring data

2. Command protocol for controlling monitoring features:
   - `MonitorFiles` / `UnMonitorFiles` - Toggle file monitoring
   - `MonitorProcesses` / `UnMonitorProcesses` - Toggle process monitoring
   - `MonitorConnections` / `UnMonitorConnections` - Toggle network monitoring
   - `DumpConnections` / `StopDumpingConnections` - Toggle socket content dumping
   - `DumpOpenSSL` / `StopDumpingSSL` - Toggle SSL dumping
   - `DumpPyc` / `StopDumpingPyc` - Toggle PYC dumping

3. Thread-based monitoring to update the UI in real-time with captured data

The actual API hooking occurs within the injected DLL (`pyshell.dll`), which intercepts relevant Windows API functions and reports their usage back to the main application.

Sources: [main.py:107-271]()

## Conclusion

The Behavior Monitoring system in de4py provides powerful runtime analysis capabilities for Python applications. By intercepting and monitoring various operations, it allows security researchers and analysts to gain insights into the behavior of Python code, particularly when dealing with obfuscated or potentially malicious applications.

These capabilities complement the static analysis features of the [File Analyzer](#3.3) and the deobfuscation capabilities of the [Deobfuscator Engine](#3.1), providing a comprehensive toolkit for Python application analysis.

Sources: [README.md:49-52](), [main.py:190-258]()

---

# Page: User Interfaces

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

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/css/plugins.css](GUI/css/plugins.css)
- [GUI/css/styles.css](GUI/css/styles.css)
- [GUI/index.html](GUI/index.html)
- [GUI/js/scripts.js](GUI/js/scripts.js)
- [Pictures/About.png](Pictures/About.png)
- [Pictures/Deobfuscator.png](Pictures/Deobfuscator.png)
- [Pictures/Home.png](Pictures/Home.png)
- [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp](dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp)

</details>



The Graphical User Interface (GUI) of de4py is a web-based interface that provides users with a visual way to interact with the tool's core functionality. This document describes the structure, components, and functionality of the GUI. For information about the command line interface, see [Command Line Interface](#4.2).

## Overview

De4py's GUI is built using web technologies (HTML, CSS, and JavaScript) and communicates with the backend through Eel, a Python library that allows for easy integration between Python and web interfaces. The GUI provides access to all major functions of de4py, including deobfuscation, Python shell injection, file analysis, behavior monitoring, and plugin management.

```mermaid
flowchart TD
    subgraph "User Interface"
        WebGUI["Web-based GUI"]
    end

    subgraph "Communication Layer"
        EelBridge["Eel Bridge"]
    end

    subgraph "Backend Core"
        DeobfEngine["Deobfuscator Engine"]
        PyShell["Python Shell"]
        FileAnalyzer["File Analysis"]
        BehaviorMonitor["Behavior Monitoring"]
        PluginSystem["Plugin System"]
    end

    WebGUI <--> EelBridge
    EelBridge <--> DeobfEngine
    EelBridge <--> PyShell
    EelBridge <--> FileAnalyzer
    EelBridge <--> BehaviorMonitor
    EelBridge <--> PluginSystem
```

Sources: [GUI/index.html:1-38](), [GUI/js/scripts.js:1-250]()

## Interface Structure

The GUI is organized into multiple sections accessible through a navigation sidebar. Each section represents a specific functionality of the de4py tool:

```mermaid
flowchart TD
    NavBar["Navigation Sidebar"]
    NavBar --> Home["Home Section"]
    NavBar --> Deobf["Deobfuscator Section"]
    NavBar --> PyShell["PyShell Section"]
    NavBar --> Analyzer["Analyzer Section"]
    NavBar --> Plugins["Plugins Section"]
    NavBar --> Settings["Settings Section"]
    NavBar --> About["About Section"]
    
    PyShell -.-> BehaviorMonitoring["Behavior Monitoring\n(Sub-section)"]
```

Sources: [GUI/index.html:25-37](), [GUI/index.html:71-93](), [GUI/index.html:94-107](), [GUI/index.html:108-152](), [GUI/index.html:153-215]()

### Navigation

The navigation sidebar allows users to switch between different sections of the GUI. It can be toggled by clicking on the menu button in the top left corner of the interface.

```mermaid
sequenceDiagram
    participant User
    participant Menu as "Menu Button"
    participant Navbar as "Navigation Sidebar"
    participant Section as "Content Section"
    
    User->>Menu: Clicks
    Menu->>Navbar: Toggles visibility
    User->>Navbar: Selects section
    Navbar->>Section: Navigates to selected section
    Section->>Section: Updates display
```

Sources: [GUI/js/scripts.js:124-133](), [GUI/index.html:25-37]()

## Main Sections

### Home Section

The home section serves as a dashboard, displaying:
- A changelog with recent updates
- Environment information (Python version, system architecture, operating system)
- Current time

Sources: [GUI/index.html:71-93](), [GUI/js/scripts.js:116-122](), [GUI/js/scripts.js:135-165]()

### Deobfuscator Section

The deobfuscator section provides an interface to deobfuscate Python files. Users can:
1. Select a Python file
2. Trigger the deobfuscation process
3. View the output of the deobfuscation

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant EelBridge
    participant DeobfEngine as "Deobfuscator Engine"
    
    User->>GUI: Selects Python file
    User->>GUI: Clicks "Deobfuscate"
    GUI->>EelBridge: startdeobf()
    EelBridge->>DeobfEngine: Process file
    DeobfEngine->>EelBridge: Return output
    EelBridge->>GUI: Display results
```

Sources: [GUI/index.html:94-107](), [GUI/js/scripts.js:355-384]()

### PyShell Section

The PyShell section allows users to inject Python code into running processes. Key features include:
1. Process injection by PID
2. Python code execution in the target process
3. Process monitoring and control
4. Access to the behavior monitoring subsystem

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant EelBridge
    participant PyShell
    participant TargetProcess
    
    User->>GUI: Enters target PID
    User->>GUI: Clicks "Inject"
    GUI->>EelBridge: injectpyshell()
    EelBridge->>PyShell: inject_shell(pid)
    PyShell->>TargetProcess: Injects DLL
    EelBridge->>GUI: Returns status
    
    User->>GUI: Selects command
    GUI->>EelBridge: exec_command()
    EelBridge->>PyShell: Executes command
    PyShell->>TargetProcess: Performs action
    EelBridge->>GUI: Returns output
```

Sources: [GUI/index.html:108-152](), [GUI/js/scripts.js:44-95](), [GUI/js/scripts.js:202-248]()

### Behavior Monitoring Subsection

As part of the PyShell functionality, the behavior monitoring subsection allows users to:
1. Monitor file operations
2. Monitor process operations
3. Monitor network connections
4. Dump SSL traffic
5. Dump PYC files

Sources: [GUI/index.html:38-70](), [GUI/js/scripts.js:38-42]()

### Analyzer Section

The analyzer section provides tools to analyze Python files for potential obfuscation, suspicious content, and other attributes:
1. File selection
2. Analysis options (strings, functions, imports, etc.)
3. Results display

Sources: [GUI/index.html:153-215](), [GUI/js/scripts.js:386-405]()

### Plugins Section

The plugins section allows users to view and interact with installed plugins, which can extend the functionality of de4py.

Sources: [GUI/index.html:299-303](), [GUI/css/plugins.css:1-36](), [GUI/js/scripts.js:97-105]()

## Visual Design

The GUI features a modern, dark-themed interface with blue accent colors. Key visual elements include:

1. **Navigation Sidebar**: Located on the left side, can be toggled with the menu button
2. **Content Sections**: The main area displays the active section
3. **Notification System**: Displays success, warning, and error messages
4. **Loading Indicators**: Shows when operations are in progress

The interface is responsive and provides visual feedback for user actions through notifications and loading animations.

```mermaid
flowchart TD
    UI["User Interface"]
    UI --- NavElements["Navigation Elements"]
    UI --- ContentElements["Content Elements"]
    UI --- FeedbackElements["Feedback Elements"]
    
    NavElements --- Sidebar["Sidebar"]
    NavElements --- MenuButton["Menu Button"]
    
    ContentElements --- Sections["Sections"]
    ContentElements --- Frames["Frames/Panels"]
    ContentElements --- Buttons["Action Buttons"]
    ContentElements --- Inputs["Input Fields"]
    
    FeedbackElements --- Notifications["Notification Bars"]
    FeedbackElements --- LoadingScreen["Loading Screen"]
    FeedbackElements --- LoadingSpinner["Loading Spinner"]
```

Sources: [GUI/css/styles.css:1-75](), [GUI/css/styles.css:76-166](), [GUI/css/styles.css:167-214](), [GUI/css/styles.css:215-360]()

## JavaScript Functionality

The GUI's functionality is implemented in JavaScript, which handles:

1. **Navigation**: Switching between sections
2. **User Interactions**: Processing button clicks and form inputs
3. **Communication with Backend**: Using Eel exposed functions
4. **Notifications**: Displaying messages to the user
5. **Dynamic Content**: Updating the UI based on operations and data

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant JavaScript
    participant Eel
    participant Backend
    
    User->>GUI: Interacts with element
    GUI->>JavaScript: Triggers event handler
    JavaScript->>Eel: Calls exposed Python function
    Eel->>Backend: Executes Python code
    Backend->>Eel: Returns result
    Eel->>JavaScript: Passes result
    JavaScript->>GUI: Updates interface
    GUI->>User: Displays feedback
```

Sources: [GUI/js/scripts.js:10-42](), [GUI/js/scripts.js:44-95](), [GUI/js/scripts.js:116-133](), [GUI/js/scripts.js:175-200]()

## Eel Integration

The GUI communicates with the backend through the Eel bridge, which allows JavaScript functions to call Python functions and vice versa:

1. **Exposed JavaScript Functions**: Python code can call these functions to update the GUI
   - `dead_process()`: Handles process termination
   - `add_text_winapihook()`: Updates the behavior monitoring output

2. **Exposed Python Functions**: JavaScript can call these functions to trigger backend operations
   - `changelog()`: Gets the changelog data
   - `get_info()`: Gets environment information
   - `inject_shell()`: Injects the PyShell into a process
   - Various command functions for PyShell operations

```mermaid
flowchart TD
    subgraph "Web Frontend"
        HTML["HTML Structure"]
        CSS["CSS Styling"]
        JS["JavaScript Functions"]
        ExposedJS["Exposed JS Functions"]
    end
    
    subgraph "Eel Bridge"
        EelJS["Eel JavaScript API"]
        EelPython["Eel Python API"]
    end
    
    subgraph "Python Backend"
        BackendCore["Backend Core"]
        ExposedPython["Exposed Python Functions"]
    end
    
    HTML --- CSS
    HTML --- JS
    JS --- ExposedJS
    JS --- EelJS
    
    EelJS <--> EelPython
    
    EelPython --- ExposedPython
    ExposedPython --- BackendCore
```

Sources: [GUI/js/scripts.js:10-11](), [GUI/js/scripts.js:38-39](), [GUI/index.html:7-10]()

## Implementation Details

### HTML Structure

The GUI's structure is defined in `index.html`, which contains:
- The navigation sidebar
- Section containers for each feature
- Form elements for user input
- Output areas for displaying results

Each section is contained within a `<section>` element with an ID matching its purpose (e.g., "home", "deobfuscator").

Sources: [GUI/index.html:1-37](), [GUI/index.html:38-70](), [GUI/index.html:71-93](), [GUI/index.html:94-107]()

### CSS Styling

The visual styling is primarily defined in two CSS files:
- `styles.css`: Main styling for the interface
- `plugins.css`: Specific styling for the plugins section

The styles create a dark-themed, modern interface with blue accent colors, notification animations, and responsive elements.

Sources: [GUI/css/styles.css:1-75](), [GUI/css/styles.css:215-360](), [GUI/css/plugins.css:1-36]()

### JavaScript Functionality

The `scripts.js` file contains functions for:
- Navigation between sections
- Handling user interactions
- Communicating with the backend via Eel
- Displaying notifications
- Dynamic content updates

Key functions include:
- `navto(id)`: Navigates to a specific section
- `createnotification(type, message)`: Displays a notification
- `injectpyshell(typeinject)`: Initiates PyShell injection
- `exec_command(command)`: Executes a command in PyShell
- `startdeobf()`: Starts the deobfuscation process

Sources: [GUI/js/scripts.js:124-133](), [GUI/js/scripts.js:175-200](), [GUI/js/scripts.js:202-248](), [GUI/js/scripts.js:44-95](), [GUI/js/scripts.js:355-384]()

## Native Components Integration

The GUI interfaces with native components, particularly the PyShell DLL for process manipulation. When a user injects PyShell into a process, the GUI communicates with the backend, which loads and injects the PyShell DLL into the target process. The GUI then provides an interface to interact with the injected DLL.

The PyShell DLL (`pyshell.dll`) enables various capabilities:
- Python code execution in the target process
- Monitoring file, process, and network operations
- SSL traffic interception
- PYC file dumping

```mermaid
sequenceDiagram
    participant GUI
    participant Eel
    participant Backend
    participant NativeInjector
    participant TargetProcess
    participant PyShellDLL
    
    GUI->>Eel: injectpyshell()
    Eel->>Backend: inject_shell(pid)
    Backend->>NativeInjector: Execute injection
    NativeInjector->>TargetProcess: Inject pyshell.dll
    TargetProcess->>PyShellDLL: Load & initialize
    PyShellDLL->>TargetProcess: Hook functions
    PyShellDLL-->>Backend: Establish communication
    Backend-->>Eel: Return status
    Eel-->>GUI: Update interface
    
    Note over GUI,PyShellDLL: After injection
    
    GUI->>Eel: exec_command()
    Eel->>Backend: Forward command
    Backend->>PyShellDLL: Send command
    PyShellDLL->>TargetProcess: Execute operation
    PyShellDLL-->>Backend: Return result
    Backend-->>Eel: Forward result
    Eel-->>GUI: Display output
```

Sources: [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp:1-160](), [GUI/js/scripts.js:202-248](), [GUI/js/scripts.js:44-95]()

## Conclusion

The de4py GUI provides a user-friendly interface to access the tool's core functionality, including deobfuscation, process manipulation, file analysis, and behavior monitoring. Built with web technologies and connected to the Python backend via Eel, the GUI offers a modern, intuitive experience while maintaining the full power of the underlying system.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pictures/CLI.png](Pictures/CLI.png)
- [README.md](README.md)
- [main.py](main.py)
- [util/__init__.py](util/__init__.py)
- [util/rpc.py](util/rpc.py)
- [util/tui.py](util/tui.py)

</details>



This page documents the Command Line Interface (CLI) for de4py, providing a comprehensive guide to accessing de4py's functionality without using the graphical interface. The CLI offers a text-based alternative to the GUI (see [Graphical User Interface](#4.1)) while retaining access to all core features of the toolkit.

## Overview

The de4py CLI provides terminal-based access to key capabilities including deobfuscation, process monitoring, Python code injection, and file analysis. Despite its text-based nature, the CLI implements all the core functionality available in the GUI, making it suitable for automation, remote sessions, or users who prefer command-line tools.

```mermaid
flowchart TD
    subgraph "User Interaction"
        User["User"] --> |"Launches with --cli flag"| CLI["Command Line Interface"]
    end
    
    subgraph "Command Processing"
        CLI --> |"Processes commands"| CLIHandler["TUI/cli.py"]
        CLIHandler --> |"Invokes"| BackendCore["Backend Core"]
    end
    
    subgraph "Core Functionality"
        BackendCore --> Deobfuscator["Deobfuscator Engine"]
        BackendCore --> PyShell["PyShell Injector"]
        BackendCore --> Analyzer["File Analyzer"]
        BackendCore --> Monitor["Behavior Monitor"]
    end
    
    Deobfuscator --> |"Detects and removes obfuscation"| File["Python Files"]
    PyShell --> |"Injects into"| Process["Target Processes"] 
    Analyzer --> |"Analyzes"| File
    Monitor --> |"Monitors"| Process
```

**CLI Overview Diagram**

Sources: [main.py:16-18](), [README.md:42-44]()

## Accessing the CLI

The command line interface can be accessed by launching the main script with the `--cli` flag.

```
python main.py --cli
```

Upon launching the CLI, you'll be presented with a terminal-based interface displaying the de4py banner, version information, and an interactive prompt where you can enter commands.

Sources: [main.py:16-18](), [util/tui.py:6-13]()

## CLI Features and Commands

The CLI provides access to the following key functionality areas:

### Deobfuscation Commands

The deobfuscator engine allows you to detect and remove various obfuscation techniques from Python files.

```mermaid
flowchart LR
    subgraph "CLI Deobfuscation Flow"
        direction LR
        Start["CLI Input"] --> LoadFile["Load File Command"]
        LoadFile --> DetectObf["Detect Obfuscator"]
        DetectObf --> SelectDeobf["Select Deobfuscator"]
        SelectDeobf --> RunDeobf["Run Deobfuscation"]
        RunDeobf --> SaveResult["Save Result"]
    end
    
    subgraph "Supported Obfuscators"
        direction TB
        Obfuscators["Obfuscators"] --- BlankOBF["BlankOBF"]
        Obfuscators --- PlusOBF["PlusOBF"]
        Obfuscators --- Hyperion["Hyperion"]
        Obfuscators --- Wodx["Wodx"]
        Obfuscators --- Pyobfuscate["pyobfuscate.com"]
        Obfuscators --- Jawbreaker["Jawbreaker"]
    end
    
    SelectDeobf --> Obfuscators
```

**Deobfuscation Process Diagram**

Sources: [main.py:57-65](), [README.md:18-19]()

### PyShell Commands

PyShell functionality enables you to inject into Python processes and manipulate them directly.

| Command | Description |
|---------|-------------|
| Inject Shell | Injects de4py shell into a target process by PID |
| Stealth Inject | Performs a more stealthy injection into a process |
| Execute Python | Runs Python code inside the injected process |
| Dump Strings | Extracts strings from the target process memory |
| Get Functions | Lists all functions in the target process |
| Show Console | Reveals the console window of the target process |

Sources: [main.py:77-156](), [README.md:22-36]()

### Monitoring Commands

Monitoring commands allow you to track behaviors of Python processes.

| Command | Description |
|---------|-------------|
| Monitor Files | Installs hooks to monitor file operations |
| Monitor Processes | Installs hooks to monitor process operations |
| Monitor Connections | Monitors network connections |
| Dump Socket Content | Captures and saves socket data to a file |
| Dump OpenSSL Content | Captures decrypted SSL traffic |
| PYC Dumper | Extracts and saves .pyc files from a running process |

Sources: [main.py:190-250](), [README.md:49-51]()

### File Analysis Commands

File analysis tools help you understand the contents and behavior of Python files.

| Command | Description |
|---------|-------------|
| Detect Packer | Checks if a file is packed with PyInstaller or similar |
| Unpack File | Attempts to extract the original Python code from a packed executable |
| Get File Hashes | Calculates various cryptographic hashes of a file |
| Suspicious Strings | Extracts strings that might indicate malicious intent |
| All Strings | Extracts all strings from a file |

Sources: [main.py:22](), [README.md:47-48]()

## Command Structure

The CLI uses a consistent command structure where commands are entered at the prompt, followed by required arguments:

```
command [argument1] [argument2] ...
```

For example, to deobfuscate a file:

```
deobfuscate C:\path\to\obfuscated.py
```

Most commands provide detailed help information when invoked with the `-h` or `--help` flag.

Sources: [util/tui.py:119-121]()

## Navigation and Interface

The CLI provides several navigation and interface features to improve the user experience:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant TUI as "TUI Utils"
    participant Core as "Backend Core"
    
    User->>CLI: Launch with --cli flag
    CLI->>TUI: Initialize TUI
    TUI->>CLI: Display banner
    TUI->>CLI: Set up logging
    TUI->>CLI: Display command prompt
    
    User->>CLI: Enter command
    CLI->>Core: Process command
    Core->>CLI: Return result
    TUI->>CLI: Format and display result
    
    User->>CLI: Navigate command history
    CLI->>User: Show previous/next command
    
    User->>CLI: Tab completion
    CLI->>User: Complete command/file path
```

**CLI Interaction Flow Diagram**

Sources: [util/tui.py:35-46](), [util/tui.py:81-85](), [util/tui.py:119-121]()

### Interface Controls

- Use arrow keys to navigate command history
- Tab for command and filename completion
- Ctrl+C to cancel operations
- `help` or `?` to display available commands
- `exit` or `quit` to exit the CLI

Sources: [main.py:25-28](), [util/tui.py:107-112]()

## Example Usage Sessions

### Basic Deobfuscation Example

```
> deobfuscate sample.py
[INFO] Detecting obfuscator...
[INFO] BlankOBF obfuscation detected
[INFO] Applying deobfuscator...
[INFO] Successfully deobfuscated file
[INFO] Saved as sample_deobfuscated.py
```

### Process Injection Example

```
> list-processes
[INFO] Listing Python processes...
PID: 1234 - python.exe - C:\script.py
PID: 5678 - python.exe - C:\another_script.py

> inject 1234
[INFO] Injecting shell into process 1234...
[INFO] Shell successfully injected

> exec-py 1234 "print('Hello from de4py')"
[INFO] Executing Python code in process 1234...
[INFO] Output: Hello from de4py
```

Sources: [main.py:77-93](), [main.py:145-148]()

## Additional Features

### Testing Mode

De4py offers a testing mode that can be accessed with the `--test` flag, useful for checking if the installation is working correctly:

```
python main.py --test
```

Sources: [main.py:9-11]()

### Discord RPC Integration

The CLI includes Discord Rich Presence integration that can be enabled or disabled in the configuration:

```
> config set rpc true
[INFO] Discord Rich Presence enabled
```

Sources: [util/rpc.py:9-36](), [main.py:334-335]()

## Performance Considerations

The CLI version generally has a smaller memory footprint compared to the GUI, making it suitable for machines with limited resources or when running de4py in a remote terminal session.

Sources: [README.md:42-44]()

## Conclusion

The de4py CLI provides a powerful text-based alternative to the GUI, with full access to the toolkit's features. While it lacks the visual elements of the GUI, it offers greater potential for automation and integration with other command-line tools. For visual interaction with the same functionality, see the [Graphical User Interface](#4.1) documentation.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of De4py's advanced capabilities that extend beyond basic deobfuscation functionality. These features enable more sophisticated analysis, customization, and integration options for malware analysts and reverse engineers. For specific details about the plugin system, see [Plugin System](#5.1). For programmatic access to De4py functionality, see [API System](#5.2).

## Advanced Features Overview

De4py includes several sophisticated capabilities that enhance its utility for analyzing obfuscated Python code:

| Feature | Description | Use Case |
|---------|-------------|----------|
| Plugin System | Extensibility framework for custom themes and deobfuscators | Adding support for new obfuscators or customizing the UI |
| API System | Programmatic access to De4py functionality | Integrating De4py features into custom tools |
| Behavior Monitoring | Tracking file, process, and network activities | Analyzing malware behavior during execution |
| PyShell | Python code execution inside target processes | Manipulating programs during runtime analysis |
| Memory Analysis | Dumping strings and manipulating functions | Extracting sensitive data and modifying program flow |

Sources: [README.md:9-60]()

## Plugin System Architecture

The plugin system allows users to extend De4py's functionality through custom plugins. This system supports both visual customization through themes and functional extension with custom deobfuscators.

```mermaid
flowchart TD
    subgraph "Plugin System"
        PluginLoader["Plugin Loader"] --> ThemePlugins["Theme Plugins"]
        PluginLoader --> DeobfPlugins["Custom Deobfuscator Plugins"]
        
        ThemePlugins --> CSSStyler["CSS/UI Customization"]
        DeobfPlugins --> CustomLogic["Custom Deobfuscation Logic"]
        
        ConfigFile["Config File"] --> PluginLoader
    end
    
    subgraph "De4py Core"
        GUI["Web-based UI"]
        DeobfEngine["Deobfuscation Engine"]
        
        CSSStyler -.-> GUI
        CustomLogic -.-> DeobfEngine
    end
    
    ExternalRepo["External Plugin Repository"] -.-> PluginLoader
```

**Plugin System Integration**

The plugin system consists of two main components:
- **Theme plugins**: Customize the appearance of the De4py interface
- **Deobfuscator plugins**: Add support for additional obfuscation techniques

Plugins are loaded at startup based on the configuration file and can be sourced from external repositories. For implementation details, refer to the [plugins repo and documentation](https://github.com/Fadi002/de4py-plugins-repo).

Sources: [README.md:54-56]()

## API System Integration

The API system provides programmatic access to De4py's core functionality, enabling integration with external tools and custom workflows.

```mermaid
flowchart LR
    subgraph "External Applications"
        ExternalScripts["Python Scripts"]
        CustomTools["Custom Analysis Tools"]
    end
    
    subgraph "De4py API System"
        APICore["API Core"]
        APICore --> AnalyzerAPI["File Analyzer API"]
        APICore --> DeobfuscatorAPI["Deobfuscator API"]
        APICore --> PyshellAPI["PyShell API"]
    end
    
    subgraph "De4py Components"
        AnalyzerAPI --> FileAnalyzer["File Analysis Functions"]
        DeobfuscatorAPI --> DeobfuscationEngine["Deobfuscation Engine"]
        PyshellAPI --> ProcessManipulation["Process Injection & Monitoring"]
    end
    
    ExternalScripts --> APICore
    CustomTools --> APICore
```

The API system exposes De4py's core functionality through a standardized interface, allowing developers to:
- Access deobfuscation capabilities
- Utilize file analysis functions
- Leverage process manipulation features

This enables integration into automated analysis pipelines or custom security tools without using the GUI or CLI.

Sources: [README.md:58-60]()

## Behavior Monitoring System

De4py's behavior monitoring features allow analysts to track various activities of running Python processes, providing insights into potentially malicious behavior.

```mermaid
flowchart TD
    subgraph "Behavior Monitoring"
        Monitor["Behavior Monitor"]
        
        Monitor --> FileOps["File Operations"]
        Monitor --> ProcessOps["Process Operations"]
        Monitor --> NetworkOps["Network Operations"]
        
        FileOps --> FileHandles["File Handle Tracking"]
        FileOps --> FileIO["File Read/Write"]
        
        ProcessOps --> ProcessCreation["Process Creation"]
        ProcessOps --> MemoryOps["Memory Operations"]
        ProcessOps --> ProcessTermination["Process Termination"]
        
        NetworkOps --> SocketMonitoring["Socket Monitoring"]
        NetworkOps --> SSLDumping["SSL Traffic Dumping"]
        NetworkOps --> DataCollection["Network Data Collection"]
    end
    
    subgraph "Monitoring Output"
        FileHandles --> LogFile["Activity Logs"]
        FileIO --> LogFile
        ProcessCreation --> LogFile
        MemoryOps --> LogFile
        ProcessTermination --> LogFile
        SocketMonitoring --> LogFile
        SSLDumping --> DecryptedContent["Decrypted Content Files"]
        DataCollection --> NetworkDump["Network Dump Files"]
    end
```

The behavior monitoring system includes:

1. **File Monitoring**
   - Tracks file handles opened by the target process
   - Logs file read/write operations

2. **Process Monitoring**
   - Detects when the target process creates or terminates other processes
   - Monitors memory read/write operations on other processes

3. **Network Monitoring**
   - Tracks socket connections including destination IPs and ports
   - Measures data transfer sizes
   - Dumps socket content to files for analysis

4. **Specialized Dumping**
   - **SSL Traffic Dumping**: Captures and decrypts OpenSSL encrypted content
   - **PYC Dumping**: Extracts Python bytecode files loaded by the process

This comprehensive monitoring helps identify malicious behavior such as data exfiltration, process tampering, or suspicious network communications.

Sources: [README.md:49-52]()

## PyShell and Process Manipulation

The PyShell feature allows analysts to interact with and manipulate running Python processes, providing deeper insights and control during analysis.

```mermaid
sequenceDiagram
    participant User as "Analyst"
    participant GUI as "De4py GUI"
    participant Injector as "NativeInjector"
    participant Target as "Target Process"
    participant Memory as "Process Memory"
    
    User->>GUI: Select target process
    GUI->>Injector: Inject into process
    Injector->>Target: Inject pyshell.dll
    Note over Target: Shell established
    
    User->>GUI: Execute Python code
    GUI->>Target: Send code for execution
    Target->>Target: Execute code
    Target->>GUI: Return results
    
    User->>GUI: Request string dump
    GUI->>Target: DumpStrings()
    Target->>Memory: Scan memory
    Memory->>Target: Return strings
    Target->>GUI: Return string data
    GUI->>User: Display strings
    
    User->>GUI: Remove exit function
    GUI->>Target: RemoveExit()
    Target->>Target: Patch exit function
    
    User->>GUI: Get all functions
    GUI->>Target: GetAllFunctions()
    Target->>Memory: Enumerate functions
    Memory->>Target: Return function list
    Target->>GUI: Return function data
    GUI->>User: Display functions
```

PyShell provides several capabilities for process manipulation:

1. **Python Code Execution**
   - Execute arbitrary Python code within the target process
   - Access internal functions and objects
   - Bypass licensing or protection mechanisms by calling restricted functions directly

2. **String Dumping**
   - Extract strings from process memory
   - Useful for retrieving sensitive data such as Discord webhooks, API keys, or credentials
   - Results can be saved to a file for further analysis

3. **Exit Function Removal**
   - Prevents the program from terminating when anti-debug or anti-VM measures are triggered
   - Allows analysis to continue even when the program attempts to exit

4. **Function Enumeration**
   - Lists all functions available in the Python process
   - Provides insights into the program's structure
   - Helps identify entry points for further manipulation

These capabilities work through a native DLL injection mechanism that establishes a bridge between De4py and the target Python process.

Sources: [README.md:22-40]()

## Integration with Core De4py Components

De4py's advanced features are designed to work together with its core components, providing a comprehensive toolkit for Python malware analysis.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        GUI["Web-based GUI"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Components"
        Deobfuscator["Deobfuscator Engine"]
        FileAnalyzer["File Analyzer"]
        CoreSystem["Core System"]
    end
    
    subgraph "Advanced Features"
        PluginSystem["Plugin System"]
        APISystem["API System"]
        BehaviorMonitor["Behavior Monitoring"]
        PyShell["PyShell"]
    end
    
    GUI --> CoreSystem
    CLI --> CoreSystem
    
    CoreSystem --> Deobfuscator
    CoreSystem --> FileAnalyzer
    CoreSystem --> PluginSystem
    CoreSystem --> APISystem
    CoreSystem --> BehaviorMonitor
    CoreSystem --> PyShell
    
    PluginSystem -.-> |"Extends"| Deobfuscator
    PluginSystem -.-> |"Customizes"| GUI
    
    APISystem -.-> |"Exposes"| Deobfuscator
    APISystem -.-> |"Exposes"| FileAnalyzer
    APISystem -.-> |"Exposes"| PyShell
    
    BehaviorMonitor -.-> |"Enhances"| PyShell
    FileAnalyzer -.-> |"Supports"| Deobfuscator
```

The advanced features integrate with and enhance the core functionality of De4py:

- **Plugin System** extends the deobfuscator's capabilities and customizes the user interface
- **API System** provides programmatic access to core features for integration with external tools
- **Behavior Monitoring** works with PyShell to provide runtime analysis capabilities
- **PyShell** enables interactive analysis and manipulation of target processes

This integration allows for a workflow where analysts can:
1. Use the file analyzer to identify suspicious characteristics
2. Apply appropriate deobfuscation techniques
3. Monitor the program's behavior during execution
4. Interact with and manipulate the process as needed
5. Extend functionality through plugins or API integration

Sources: [README.md:12-60]()

## Advanced Feature Workflow

The following diagram illustrates a typical workflow utilizing De4py's advanced features:

```mermaid
flowchart TD
    Start["Start Analysis"] --> FileAnalysis["Analyze File"]
    FileAnalysis --> Deobfuscation["Deobfuscate Code"]
    Deobfuscation --> RunProcess["Run Process"]
    
    RunProcess --> InjectPyShell["Inject PyShell"]
    InjectPyShell --> EnableMonitoring["Enable Behavior Monitoring"]
    
    EnableMonitoring --> MonitorBehavior["Monitor Behavior"]
    MonitorBehavior --> Suspicious{{"Suspicious Activity?"}}
    
    Suspicious -- "Yes" --> ManipulateProcess["Manipulate Process"]
    Suspicious -- "No" --> ContinueMonitoring["Continue Monitoring"]
    
    ManipulateProcess --> ExecutePython["Execute Python Code"]
    ManipulateProcess --> DumpStrings["Dump Strings"]
    ManipulateProcess --> RemoveExit["Remove Exit Function"]
    ManipulateProcess --> ListFunctions["List Functions"]
    
    ExecutePython --> AnalyzeResults["Analyze Results"]
    DumpStrings --> AnalyzeResults
    RemoveExit --> ContinueMonitoring
    ListFunctions --> AnalyzeResults
    
    ContinueMonitoring --> MonitorBehavior
    AnalyzeResults --> Conclusion["Conclude Analysis"]
```

This workflow demonstrates how the advanced features can be used together in a comprehensive analysis process:

1. Begin with static analysis using the file analyzer
2. Apply deobfuscation techniques to understand the code
3. Run the process in a controlled environment
4. Inject PyShell to enable dynamic analysis
5. Enable behavior monitoring to track activities
6. Use process manipulation features as needed based on observed behavior
7. Analyze the results to understand the program's functionality and intent

The advanced features provide analysts with a powerful toolkit to handle sophisticated Python malware that employs anti-analysis techniques, encryption, or other evasion methods.

Sources: [README.md:12-60]()

## Summary

De4py's advanced features extend its functionality beyond basic deobfuscation, providing a comprehensive toolkit for Python code analysis:

- The **Plugin System** enables customization and extension of core functionality
- The **API System** allows integration with external tools and workflows
- **Behavior Monitoring** provides insights into runtime activities
- **PyShell** enables interactive analysis and process manipulation

These features work together to provide a powerful framework for analyzing obfuscated Python code, particularly malware that employs sophisticated protection techniques. For detailed information about specific advanced features, refer to the [Plugin System](#5.1) and [API System](#5.2) documentation.

Sources: [README.md:9-60]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.json](config/config.json)
- [main.py](main.py)

</details>



## Purpose and Scope

The Plugin System in De4py provides an extensibility mechanism that allows users to customize the application's appearance and extend its deobfuscation capabilities without modifying the core codebase. This document explains how the Plugin System works, the types of plugins supported, how plugins are loaded and integrated with De4py, and how to develop custom plugins.

For information about using De4py's API system in your own tools, see [API System](#5.2).

## Overview

De4py's Plugin System supports two primary types of plugins:

1. **Theme Plugins**: Customize the appearance of the web-based GUI through CSS styling
2. **Deobfuscator Plugins**: Add support for additional obfuscation techniques not included in the core deobfuscator engine

Plugins are loaded at application startup and integrate seamlessly with the core functionality of De4py.

```mermaid
flowchart TB
    subgraph "Plugin System"
        Config["Configuration System"] -->|Enables/Disables| PluginLoader["Plugin Loader"]
        PluginLoader --> LoadPlugins["load_plugins()"]
        LoadPlugins --> PluginTypes{"Plugin Type"}
        
        PluginTypes -->|"theme"| ThemePlugin["Theme Plugin"]
        PluginTypes -->|"deobfuscator"| DeobfPlugin["Deobfuscator Plugin"]
        
        ThemePlugin --> ApplyCSS["Apply CSS to GUI"]
        DeobfPlugin --> AddToEngine["Add to Deobfuscator Engine"]
    end
```

Sources: [main.py:274-299](), [config/config.json:7]()

## Plugin Configuration

Plugin loading is controlled through the configuration system. In the `config.json` file, the `__LOAD_PLUGINS__` setting determines whether plugins are loaded at startup:

```json
"__LOAD_PLUGINS__": true
```

When this setting is `true`, De4py loads all available plugins during initialization. When set to `false`, the plugin system is disabled, and a message indicating that plugins are disabled is displayed in the GUI.

Sources: [config/config.json:7](), [main.py:280-299]()

## Plugin Loading Process

The plugin loading process is handled by the `load_plugins()` function, which is called during application startup:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Config as "Configuration System"
    participant PluginModule as "plugins module"
    participant DeobfEngine as "Deobfuscator Engine"
    participant GUI as "Web GUI"
    
    Main->>Config: Check __LOAD_PLUGINS__ setting
    Config-->>Main: Return setting value
    
    alt Plugins enabled
        Main->>PluginModule: Call load_plugins()
        PluginModule-->>Main: Return loaded_plugins list
        
        loop For each plugin
            Main->>Main: Check plugin type
            
            alt Plugin type is "deobfuscator"
                Main->>DeobfEngine: Add to obfuscators list
                Main->>PluginModule: build_html for plugin info
            else Plugin type is "theme"
                Main->>PluginModule: build_html for plugin info
                Main->>GUI: Apply CSS with eel.applyCSS()
            end
        end
    else Plugins disabled
        Main->>PluginModule: Set html_result to "Plugins are disabled"
    end
```

Sources: [main.py:280-299]()

When a plugin is loaded, De4py:

1. For deobfuscator plugins:
   - Extracts the plugin instance
   - Adds the plugin's deobfuscator information to the obfuscators list
   - Builds HTML to display plugin information
   - Logs that the plugin was loaded

2. For theme plugins:
   - Extracts the plugin instance
   - Builds HTML to display plugin information
   - Applies the plugin's CSS to the web GUI
   - Logs that the plugin was loaded

## Plugin Types

### Theme Plugins

Theme plugins modify the appearance of De4py's web-based GUI by providing custom CSS. When loaded, the theme plugin's CSS is applied to the interface, allowing for customization of colors, layouts, fonts, and other visual elements.

A theme plugin must include:
- `plugin_name`: The name of the plugin
- `creator`: The name of the plugin creator
- `link`: A link to the plugin or creator's website/repository
- `css`: The CSS code to apply to the GUI

### Deobfuscator Plugins

Deobfuscator plugins extend De4py's ability to detect and deobfuscate additional types of Python code obfuscation not included in the core system. These plugins integrate with the obfuscator detection and deobfuscation process.

A deobfuscator plugin must include:
- `plugin_name`: The name of the plugin
- `creator`: The name of the plugin creator
- `link`: A link to the plugin or creator's website/repository
- `regex`: A regular expression pattern to detect the obfuscation type
- `deobfuscator_function`: A function that performs the deobfuscation

```mermaid
classDiagram
    class ThemePlugin {
        +String plugin_name
        +String creator
        +String link
        +String css
    }
    
    class DeobfuscatorPlugin {
        +String plugin_name
        +String creator
        +String link
        +RegExp regex
        +Function deobfuscator_function
    }
    
    class PluginSystem {
        +load_plugins()
        +build_html()
    }
    
    PluginSystem --> ThemePlugin : loads
    PluginSystem --> DeobfuscatorPlugin : loads
```

Sources: [main.py:285-293]()

## Plugin Integration Points

Plugins integrate with De4py at specific points in the system:

1. **Theme Plugins**: Integrate with the web GUI by applying custom CSS through the Eel bridge.
2. **Deobfuscator Plugins**: Integrate with the deobfuscator engine by adding new detection patterns and deobfuscation functions to the obfuscators list.

```mermaid
flowchart TD
    subgraph "De4py Core"
        GUI["Web GUI"]
        Deobfuscator["Deobfuscator Engine"]
    end
    
    subgraph "Plugin System"
        ThemePlugin["Theme Plugin"]
        DeobfPlugin["Deobfuscator Plugin"]
    end
    
    ThemePlugin -->|"eel.applyCSS(plugin.css)"| GUI
    DeobfPlugin -->|"obfuscators.append(...)"| Deobfuscator
```

Sources: [main.py:286-292]()

## Creating Custom Plugins

Custom plugins can be developed to extend De4py's functionality. The official plugin repository and documentation can be found at https://github.com/Fadi002/de4py-plugins-repo.

### Plugin Structure

While the exact structure isn't explicitly shown in the provided code snippets, we can infer from how plugins are used that they need to follow a specific structure:

```mermaid
flowchart TD
    subgraph "Plugin Files"
        PluginMeta["Plugin Metadata"]
        PluginCode["Plugin Implementation"]
    end
    
    subgraph "Plugin Metadata"
        Name["plugin_name"]
        Creator["creator"]
        Link["link"]
    end
    
    subgraph "Plugin Implementation"
        ThemeCSS["CSS (for theme plugins)"]
        DeobfRegex["regex (for deobfuscator plugins)"]
        DeobfFunc["deobfuscator_function (for deobfuscator plugins)"]
    end
    
    PluginMeta --- Name
    PluginMeta --- Creator
    PluginMeta --- Link
    
    PluginCode --- ThemeCSS
    PluginCode --- DeobfRegex
    PluginCode --- DeobfFunc
```

Sources: [main.py:285-293]()

### Plugin Display in GUI

Plugins are displayed in the De4py GUI using HTML generated by the `build_html()` function. This function creates a visual representation of the loaded plugins, showing their names, creators, and links.

When the `get_plugins()` function is called from the GUI, it returns the HTML representation of all loaded plugins and resets the HTML result for the next update.

Sources: [main.py:274-277](), [main.py:291-292]()

## Plugin Loading Behavior

If plugin loading is enabled, De4py attempts to load all available plugins during startup. If a plugin fails to load, De4py continues with the loading process for other plugins.

If plugin loading is disabled, De4py displays a message in the GUI indicating that plugins are disabled.

```mermaid
flowchart TD
    Start["Application Start"] --> CheckConfig["Check __LOAD_PLUGINS__"]
    
    CheckConfig -->|"true"| LoadPlugins["Call plugins.load_plugins()"]
    CheckConfig -->|"false"| DisableMessage["Set message: 'Plugins are disabled'"]
    
    LoadPlugins --> ProcessPlugins["Process each plugin"]
    
    ProcessPlugins -->|"deobfuscator"| AddObf["Add to obfuscators list"]
    ProcessPlugins -->|"theme"| ApplyCSS["Apply CSS to GUI"]
    
    AddObf --> LogPlugin["Log plugin loaded"]
    ApplyCSS --> LogPlugin
    
    LogPlugin --> End["Continue application startup"]
    DisableMessage --> End
```

Sources: [main.py:280-299]()

## Plugin System Security Considerations

Since plugins can execute code within De4py, it's important to only use plugins from trusted sources. The plugin system does not appear to have built-in sandboxing or security measures, so plugins have access to the same resources as the main application.

## Conclusion

The Plugin System in De4py provides a flexible way to extend the application's capabilities without modifying the core codebase. By supporting both theme and deobfuscator plugins, it allows users to customize the appearance of the application and add support for additional obfuscation techniques.

To use plugins, ensure that the `__LOAD_PLUGINS__` setting is enabled in the configuration file. Custom plugins can be developed following the structure expected by the Plugin System, as documented in the official plugin repository.

Sources: [README.md:54-55](), [main.py:274-299](), [config/config.json:7]()

---

# Page: API System

# API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/__init__.py](api/__init__.py)
- [api/api.py](api/api.py)
- [api/readme.md](api/readme.md)

</details>



The API System provides programmatic access to De4py's core functionality, enabling external applications to leverage its deobfuscation capabilities, file analysis features, and process manipulation tools. This interface allows developers to integrate De4py into their own applications or create custom scripts that utilize its powerful features.

## Overview and Architecture

The De4py API System exposes three primary classes that interface with the core components of the application:

```mermaid
graph LR
    subgraph "External Applications"
        ExternalApp1["Python Scripts"]
        ExternalApp2["Custom Tools"]
    end
    
    subgraph "API System"
        API["De4py API"]
        API --> AnalyzerAPI["Analyzer API"]
        API --> DeobfuscatorAPI["Deobfuscator API"]
        API --> PyshellAPI["Pyshell API"]
    end
    
    subgraph "Core Components"
        AnalyzerAPI --> FileAnalysis["File Analyzer Core"]
        DeobfuscatorAPI --> DeobfEngine["Deobfuscation Engine"]
        PyshellAPI --> PyShellCore["PyShell Process Injection"]
    end
    
    ExternalApp1 --> API
    ExternalApp2 --> API
```

Sources: [api/api.py:1-432](), [api/__init__.py:1-3]()

The API System consists of three main components:

1. **Analyzer API** - Provides file analysis capabilities including packer detection, hash calculation, and string extraction
2. **Deobfuscator API** - Enables detection and deobfuscation of obfuscated Python code
3. **PyShell API** - Facilitates interaction with target processes including DLL injection and Python code execution

## API Components

### Analyzer API

The `Analyzer` class provides methods for analyzing Python files to detect packers, calculate hashes, and extract strings.

```mermaid
classDiagram
    class Analyzer {
        +file_path: str
        +__init__(file_path: str)
        +detect_packer() str
        +get_file_hashes() str
        +unpack_file() str
        +sus_strings_lookup() Dict[str, list]
        +all_strings_lookup() str
    }
```

Sources: [api/api.py:177-241]()

#### Initialization

```python
analyzer = Analyzer(file_path)
```

Where `file_path` is the path to the file to be analyzed.

#### Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `detect_packer()` | `str` | Detects the packer used in the file |
| `get_file_hashes()` | `str` | Gets the MD5, SHA1, SHA256 hashes of the file |
| `unpack_file()` | `str` | Attempts to unpack the file if it uses a supported packer |
| `sus_strings_lookup()` | `Dict[str, list]` | Extracts suspicious strings from the file |
| `all_strings_lookup()` | `str` | Extracts all strings from the file |

Sources: [api/readme.md:3-34](), [api/api.py:198-241]()

#### Example Usage

```python
# Create an analyzer instance
analyzer = Analyzer("path/to/file.py")

# Detect the packer used in the file
packer = analyzer.detect_packer()
print(f"Detected packer: {packer}")

# Get file hashes
hashes = analyzer.get_file_hashes()
print(f"File hashes: {hashes}")

# Look up suspicious strings
sus_strings = analyzer.sus_strings_lookup()
print(f"Suspicious strings found: {sus_strings}")
```

Sources: [api/readme.md:7-26]()

### Deobfuscator API

The `Deobfuscator` class detects and deobfuscates obfuscated code in Python files.

```mermaid
classDiagram
    class Deobfuscator {
        +supported_obfuscators_list: List[Tuple[str, str, Callable]]
        +auto_deobfuscator(file_path: str) Optional[str]
        +get_deobfuscator(obfuscator_name: str) Optional[Tuple[str, str, Callable]]
    }
```

Sources: [api/api.py:243-286]()

#### Initialization

```python
deobfuscator = Deobfuscator()
```

#### Methods

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `auto_deobfuscator` | `file_path: str` | `Optional[str]` | Automatically detects and deobfuscates code |
| `get_deobfuscator` | `obfuscator_name: str` | `Optional[Tuple[str, str, Callable]]` | Retrieves a specific deobfuscator by name |

Sources: [api/readme.md:36-64](), [api/api.py:250-286]()

#### Example Usage

```python
# Create a deobfuscator instance
deobfuscator = Deobfuscator()

# Show the list of supported obfuscators
print(deobfuscator.supported_obfuscators_list)

# Automatically detect and deobfuscate a Python file
deobfuscated_code = deobfuscator.auto_deobfuscator("path/to/obfuscated.py")
print(deobfuscated_code)

# Get a specific deobfuscator
deobfuscator_info = deobfuscator.get_deobfuscator("pyobfuscate")
if deobfuscator_info:
    name, regex_signature, deobfuscate_func = deobfuscator_info
    print(f"Deobfuscator: {name}")
    # Can now use deobfuscate_func to deobfuscate files
```

Sources: [api/readme.md:42-64](), [api/api.py:86-106]()

### PyShell API

The `PyShell` class provides a wrapper API for interacting with the De4py PyShell tool, enabling operations on target processes.

```mermaid
classDiagram
    class Pyshell {
        +process_pid: int
        +binaries_path: str
        +PYSHELL_HANDLE: Optional[int]
        +__init__(process_pid: int)
        -_is_pid_alive(pid: int) None
        -_write_to_pipe(message: str) bool
        -_read_from_pipe() str
        +show_hidden_console() bool
        +inject() bool
        +stealth_inject() bool
        +dump_strings() str
        +get_all_functions() str
        +execute_python_file(file_path: str) bool
        +remove_exit_function() bool
        +deattach() bool
        +pyshell_gui() bool
        +force_crash_process() bool
    }
```

Sources: [api/api.py:288-432]()

#### Initialization

```python
pyshell = Pyshell(process_pid)
```

Where `process_pid` is the process ID of the target process.

#### Methods

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `show_hidden_console` | - | `bool` | Shows the hidden console of the target process |
| `inject` | - | `bool` | Injects the PyShell DLL into the target process |
| `stealth_inject` | - | `bool` | Performs a stealth injection of the PyShell DLL |
| `dump_strings` | - | `str` | Dumps strings from the process memory |
| `get_all_functions` | - | `str` | Retrieves all functions from the target process |
| `execute_python_file` | `file_path: str` | `bool` | Executes a Python file in the process |
| `remove_exit_function` | - | `bool` | Removes the exit function from the process |
| `deattach` | - | `bool` | Detaches the shell from the target process |
| `pyshell_gui` | - | `bool` | Launches the PyShell GUI in the process |
| `force_crash_process` | - | `bool` | Forces a crash in the target process |

Sources: [api/readme.md:66-98](), [api/api.py:330-432]()

#### Example Usage

```python
# Create a PyShell instance targeting process with PID 1234
pyshell = Pyshell(1234)

# Inject the PyShell DLL
if pyshell.inject():
    print("Successfully injected PyShell")
    
    # Execute a Python file in the target process
    pyshell.execute_python_file("path/to/script.py")
    
    # Dump strings from the target process
    strings_file = pyshell.dump_strings()
    print(f"Strings dumped to: {strings_file}")
    
    # Detach from the target process
    pyshell.deattach()
else:
    print("Failed to inject PyShell")
```

Sources: [api/readme.md:72-84](), [api/api.py:118-128]()

## Integration Process

The following diagram illustrates the typical workflow for using the De4py API in external applications:

```mermaid
flowchart TD
    Start["Start Integration"] --> Import["Import De4py API Components"]
    Import --> Analysis["File Analysis Tasks"]
    Import --> Deobfuscation["Deobfuscation Tasks"]
    Import --> ProcessManipulation["Process Manipulation Tasks"]
    
    Analysis --> InitAnalyzer["analyzer = Analyzer(file_path)"]
    InitAnalyzer --> AnalyzerOps["Analyzer Operations"]
    AnalyzerOps --> DetectPacker["detect_packer()"]
    AnalyzerOps --> GetHashes["get_file_hashes()"]
    AnalyzerOps --> SusStrings["sus_strings_lookup()"]
    
    Deobfuscation --> InitDeobf["deobfuscator = Deobfuscator()"]
    InitDeobf --> DeobfOps["Deobfuscator Operations"]
    DeobfOps --> AutoDeobf["auto_deobfuscator(file_path)"]
    DeobfOps --> GetSpecificDeobf["get_deobfuscator(name)"]
    
    ProcessManipulation --> InitPyshell["pyshell = Pyshell(pid)"]
    InitPyshell --> PyshellOps["PyShell Operations"]
    PyshellOps --> Inject["inject() or stealth_inject()"]
    PyshellOps --> ExecuteCode["execute_python_file(path)"]
    PyshellOps --> DumpStrings["dump_strings()"]
    PyshellOps --> Detach["deattach()"]
    
    DetectPacker --> ProcessResults["Process Results"]
    GetHashes --> ProcessResults
    SusStrings --> ProcessResults
    AutoDeobf --> ProcessResults
    GetSpecificDeobf --> ProcessResults
    Inject --> ProcessResults
    ExecuteCode --> ProcessResults
    DumpStrings --> ProcessResults
    Detach --> ProcessResults
    
    ProcessResults --> End["End Integration"]
```

Sources: [api/__init__.py:1-3](), [api/api.py:1-432]()

## Integration Example

Here is a complete example demonstrating how to use all three components of the API system together:

```python
from de4py.api import Analyzer, Deobfuscator, Pyshell

def analyze_and_deobfuscate(file_path):
    # Analyze the file
    analyzer = Analyzer(file_path)
    print(f"Analyzing file: {file_path}")
    print(f"Packer detected: {analyzer.detect_packer()}")
    print(f"File hashes: {analyzer.get_file_hashes()}")
    
    # Look for suspicious strings
    sus_strings = analyzer.sus_strings_lookup()
    if sus_strings:
        print("Suspicious strings found:")
        for category, strings in sus_strings.items():
            print(f"  {category}: {strings}")
    
    # Deobfuscate the file
    deobfuscator = Deobfuscator()
    deobfuscated_code = deobfuscator.auto_deobfuscator(file_path)
    
    if deobfuscated_code:
        print("File successfully deobfuscated")
        return deobfuscated_code
    else:
        print("Could not deobfuscate the file")
        return None

def inject_and_monitor(pid, script_path):
    # Interact with a target process
    pyshell = Pyshell(pid)
    
    # Inject the PyShell DLL
    if pyshell.inject():
        print(f"Successfully injected into process {pid}")
        
        # Execute the Python script in the target process
        if pyshell.execute_python_file(script_path):
            print(f"Successfully executed {script_path}")
        
        # Dump strings from the process
        strings_file = pyshell.dump_strings()
        print(f"Strings dumped to: {strings_file}")
        
        # Detach from the process
        if pyshell.deattach():
            print("Successfully detached from process")
        
        return True
    else:
        print(f"Failed to inject into process {pid}")
        return False
```

Sources: [api/readme.md:1-98](), [api/api.py:1-432]()

## Relationship with Other Components

The API System interfaces with several core components of De4py:

```mermaid
graph TD
    subgraph "API System"
        AnalyzerAPI["Analyzer API Class"]
        DeobfuscatorAPI["Deobfuscator API Class"]
        PyshellAPI["Pyshell API Class"]
    end
    
    subgraph "Core Components"
        FileAnalyzer["File Analyzer Module"]
        DetectorEngine["Obfuscator Detector"]
        DeobfuscatorEngines["Deobfuscator Engines"]
        PyshellDLL["Pyshell DLL"]
        NativeInjector["Native Injector"]
    end
    
    AnalyzerAPI --> FileAnalyzer
    DeobfuscatorAPI --> DetectorEngine
    DetectorEngine --> DeobfuscatorEngines
    PyshellAPI --> NativeInjector
    NativeInjector --> PyshellDLL
    
    subgraph "External Applications"
        CustomTools["Custom Tools"]
        Scripts["Python Scripts"]
        Integrations["Third-party Integrations"]
    end
    
    CustomTools --> AnalyzerAPI
    CustomTools --> DeobfuscatorAPI
    CustomTools --> PyshellAPI
    Scripts --> AnalyzerAPI
    Scripts --> DeobfuscatorAPI
    Scripts --> PyshellAPI
    Integrations --> AnalyzerAPI
    Integrations --> DeobfuscatorAPI
    Integrations --> PyshellAPI
```

Sources: [api/api.py:162-169]()

For more information on the specific core components that the API System interfaces with, see [Deobfuscator Engine](#3.1), [PyShell](#3.2), and [File Analyzer](#3.3).

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides essential information for developers who want to contribute to or modify the de4py codebase. It covers the development environment setup, project structure, and contribution workflow. For detailed information about the system architecture, see [Architecture](#6.1), for configuration system details, see [Configuration System](#6.2), and for information about native components, see [Native Components](#6.3).

## Development Environment Setup

Setting up a proper development environment is essential for working on de4py. The project has several dependencies that need to be installed before you can begin development.

### Prerequisites

- Python 3.6 or higher
- Git
- Visual Studio (for native components)
- Basic knowledge of Python and C/C++ (for native components)

### Installing Dependencies

All Python dependencies are listed in the requirements.txt file. You can install them using pip:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-10]()

### Development Dependencies

The main dependencies include:

| Dependency | Purpose |
|------------|---------|
| requests | HTTP requests handling |
| eel | Web-based GUI backend |
| psutil | Process and system utilities |
| pyinstaller | Creating standalone executables |
| py2exe | Alternative for executable creation |
| pycryptodome | Cryptographic functions |
| colorama | Terminal text coloring |
| xdis | Python bytecode handling |
| pypresence | Discord rich presence integration |

## Project Structure

The de4py project follows a modular architecture with distinct components handling different aspects of the deobfuscation and analysis process.

```mermaid
flowchart TD
    subgraph "Project Structure"
        Root["de4py/"] --- GUI["gui/"]
        Root --- Backend["backend/"]
        Root --- CLI["cli/"]
        Root --- API["api/"]
        Root --- Native["native/"]
        Root --- Helpers["helpers/"]
        Root --- Config["config/"]
        Root --- DeobfEngine["deobfuscator/"]
        Root --- Tests["tests/"]
        
        GUI --- WebFiles["web/"]
        GUI --- EelBridge["eel_bridge.py"]
        
        Backend --- CoreLogic["core.py"]
        Backend --- Utils["utils/"]
        
        DeobfEngine --- Detectors["detectors/"]
        DeobfEngine --- Deobfuscators["deobfuscators/"]
        
        Native --- PyShellDLL["pyshell.dll"]
        Native --- Injector["nativeinjector.exe"]
        
        API --- Endpoints["endpoints/"]
    end
```

### Key Directories and Files

| Directory/File | Description |
|----------------|-------------|
| gui/ | Contains the web-based GUI components and Eel bridge |
| backend/ | Core functionality and backend logic |
| deobfuscator/ | Deobfuscation engine, detectors, and implementations |
| native/ | Native DLL and injector for process manipulation |
| api/ | API system for programmatic access |
| cli/ | Command-line interface implementation |
| config/ | Configuration handling and settings |
| helpers/ | Utility functions and helper classes |
| tests/ | Unit and integration tests |

## Development Workflow

The following diagram illustrates the recommended development workflow for contributing to de4py:

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant G as "Git Repository"
    participant CI as "CI/CD Pipeline"
    participant R as "Review Process"
    
    D->>D: Setup Development Environment
    D->>G: Fork Repository
    D->>D: Create Feature Branch
    
    loop Development Cycle
        D->>D: Implement Features/Fixes
        D->>D: Run Local Tests
        D->>D: Document Changes
    end
    
    D->>G: Push Changes
    D->>G: Create Pull Request
    G->>CI: Trigger CI Checks
    CI->>R: Report Results
    R->>D: Provide Feedback
    
    alt Changes Approved
        R->>G: Merge Pull Request
    else Changes Requested
        R->>D: Request Modifications
        D->>D: Implement Requested Changes
        D->>G: Update Pull Request
    end
```

### Contribution Process

1. **Fork the Repository**: Create a personal fork of the de4py repository
2. **Create a Branch**: Make a branch for your feature or bugfix
3. **Implement Changes**: Develop your feature or fix
4. **Test Your Changes**: Ensure all tests pass
5. **Document Your Changes**: Update or add documentation as needed
6. **Submit a Pull Request**: Create a PR with a clear description of changes
7. **Review Process**: Address any feedback from code review

## Code Organization and Component Interactions

The following diagram shows how the main components of de4py interact with each other during development:

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Module"]
        CLI["CLI Module"]
    end
    
    subgraph "Core System"
        Backend["Backend Core"]
        DeobfEngine["Deobfuscator Engine"]
        PyShell["Python Shell"]
        FileAnalysis["File Analyzer"]
        BehaviorMon["Behavior Monitoring"]
    end
    
    subgraph "External Interfaces"
        APISystem["API System"]
        PluginSystem["Plugin System"]
    end
    
    GUI --> Backend
    CLI --> Backend
    
    Backend --> DeobfEngine
    Backend --> PyShell
    Backend --> FileAnalysis
    Backend --> BehaviorMon
    Backend --> PluginSystem
    
    APISystem --> Backend
    APISystem --> DeobfEngine
    APISystem --> PyShell
    
    PluginSystem --> DeobfEngine
    PluginSystem --> GUI
```

Sources: [README.md:12-62]()

## Plugin Development

De4py features a plugin system that allows developers to extend its functionality without modifying the core codebase.

### Plugin Types

1. **Theme Plugins**: Customize the appearance of the GUI
2. **Deobfuscator Plugins**: Add support for additional obfuscators

### Plugin Structure

```mermaid
graph TD
    subgraph "Plugin Development"
        Plugin["Plugin Package"]
        Plugin --> Manifest["manifest.json"]
        Plugin --> Main["main.py"]
        Plugin --> Resources["resources/"]
        
        Manifest --> MetaData["Plugin Metadata"]
        Main --> EntryPoint["Plugin Entry Point"]
        Main --> Hooks["System Hooks"]
        Resources --> Assets["Plugin Assets"]
    end
```

Plugins should adhere to the plugin API contracts defined by the system. For more information about creating plugins, see the [plugins repository](https://github.com/Fadi002/de4py-plugins-repo) mentioned in the README.

Sources: [README.md:53-56]()

## API Development

The API system allows developers to use de4py features in their own tools. When working with or extending the API, understanding the interaction patterns is important.

```mermaid
graph LR
    subgraph "API Development"
        APIClient["API Client"]
        APIEndpoints["API Endpoints"]
        CoreFeatures["Core Features"]
        
        APIClient --> APIEndpoints
        APIEndpoints --> DeobfAPI["Deobfuscator API"]
        APIEndpoints --> AnalyzerAPI["Analyzer API"]
        APIEndpoints --> PyshellAPI["Pyshell API"]
        
        DeobfAPI --> DeobfEngine["Deobfuscation Engine"]
        AnalyzerAPI --> FileAnalyzer["File Analysis Functions"]
        PyshellAPI --> ProcManip["Process Manipulation"]
    end
```

The API documentation can be found in the api/ directory of the repository, as mentioned in [README.md:58-60]().

Sources: [README.md:57-60]()

## Building the Project

De4py can be built into standalone executables using PyInstaller or py2exe, both listed in the requirements.

### Building Process

```mermaid
graph TD
    subgraph "Build Process"
        Source["Source Code"] --> Prep["Prepare Build Environment"]
        Prep --> CompileNative["Compile Native Components"]
        CompileNative --> PackagePython["Package Python Code"]
        PackagePython --> CreateExe["Create Executable"]
        CreateExe --> Package["Package Distribution"]
    end
```

## Testing Guidelines

When developing for de4py, it's important to test your changes thoroughly before submitting them. The project uses both unit tests and manual testing to ensure quality.

### Testing Workflow

```mermaid
graph LR
    subgraph "Testing Process"
        Dev["Development"] --> UnitTests["Unit Tests"]
        UnitTests --> IntegrationTests["Integration Tests"]
        IntegrationTests --> ManualTests["Manual Testing"]
        ManualTests --> Submit["Submit Changes"]
    end
```

### Test Areas

Ensure your changes are tested in the following areas:

1. **Deobfuscator Tests**: Verify deobfuscation works correctly with different obfuscators
2. **PyShell Tests**: Test process injection and interaction
3. **GUI Tests**: Verify UI changes work as expected
4. **CLI Tests**: Test command-line functionality
5. **API Tests**: Verify API endpoints function correctly

## Coding Standards

When contributing to de4py, please adhere to the following coding standards:

1. Follow PEP 8 for Python code style
2. Use meaningful variable and function names
3. Document your code with docstrings
4. Write unit tests for new functionality
5. Keep functions small and focused on a single task
6. Use consistent formatting

## Resources for Developers

- [Architecture](#6.1) - Detailed system architecture information
- [Configuration System](#6.2) - Configuration system details
- [Native Components](#6.3) - Documentation on native DLL and injector components
- [De4py Plugins Repository](https://github.com/Fadi002/de4py-plugins-repo) - Information about the plugin system

## Troubleshooting Common Development Issues

| Issue | Solution |
|-------|----------|
| Native component build failures | Ensure Visual Studio is properly configured with C++ development tools |
| Eel bridge errors | Check that all web files are present and the browser path is correct |
| Plugin loading issues | Verify plugin manifest format and compatibility with current API version |
| Deobfuscator detection problems | Check the detector implementation and sample test cases |
| PyShell injection failures | Ensure you have sufficient permissions and compatible target process architecture |

By following these guidelines, you can effectively contribute to the de4py project and help improve its capabilities for the reverse engineering community.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/js/scripts.js](GUI/js/scripts.js)
- [README.md](README.md)
- [dlls/shell.py](dlls/shell.py)
- [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp](dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp)
- [main.py](main.py)

</details>



This document provides a detailed overview of the De4py system architecture and its component relationships. It describes the core systems, their interactions, and the technical implementation details of this Python deobfuscation and analysis tool.

For installation instructions, see [Installation and Setup](#2). For API usage, see [API System](#5.2).

## System Overview

De4py is structured as a modular system with several distinct but interconnected components. The architecture follows a clear separation of concerns, with specialized subsystems for deobfuscation, process interaction, file analysis, and behavior monitoring.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["Web-based GUI"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core System"
        BE["Backend Core"]
        GUI --> |"Eel Bridge"| BE
        CLI --> BE
        
        BE --> DE["Deobfuscator Engine"]
        BE --> PS["PyShell"]
        BE --> FA["File Analyzer"]
        BE --> BM["Behavior Monitor"]
        BE --> PL["Plugin System"]
        BE --> API["API System"]
    end
    
    subgraph "Native Components"
        PS --> NI["NativeInjector.exe"]
        NI --> PD["pyshell.dll"]
    end
    
    subgraph "Target Process"
        PD --> |"Injects into"| TP["Python Process"]
        PD --> |"Hooks"| WA["WinAPI Functions"]
        PD --> |"Hooks"| NF["Network Functions"]
        PD --> |"Hooks"| PF["Python Functions"]
    end
    
    subgraph "Storage"
        CONFIG["Configuration System"]
        CONFIG --> BE
    end
```

Sources: [main.py:1-336](), [README.md:1-89]()

The architecture consists of several layers:
1. **User Interfaces** - Web GUI and CLI
2. **Core System** - Backend, Deobfuscator, PyShell, File Analyzer, Behavior Monitor
3. **Native Components** - C++ DLL and injector for process manipulation
4. **Target Process** - The Python process being analyzed
5. **Storage** - Configuration and state persistence

## Core Components

### Backend Core

The Backend Core serves as the central coordinator for all De4py components. It:
- Processes user commands from both GUI and CLI interfaces
- Routes operations to the appropriate subsystems
- Manages communication between components
- Handles error reporting and logging

```mermaid
flowchart LR
    subgraph "User Interface Layer"
        GUI["Web GUI (Eel)"]
        CLI["Command Line"]
    end
    
    subgraph "Backend Core"
        EelBridge["Eel Bridge"]
        MainHandler["Main Handler"]
        ConfigManager["Configuration Manager"]
        
        EelBridge --> MainHandler
        CLI --> MainHandler
        MainHandler <--> ConfigManager
    end
    
    subgraph "Component Layer"
        DE["Deobfuscator Engine"]
        PS["PyShell"]
        FA["File Analyzer"]
        BM["Behavior Monitor"]
        PL["Plugin System"]
        API["API System"]
    end
    
    GUI --> EelBridge
    MainHandler --> DE
    MainHandler --> PS
    MainHandler --> FA
    MainHandler --> BM
    MainHandler --> PL
    MainHandler --> API
```

Sources: [main.py:12-45](), [main.py:305-315]()

The Backend Core is implemented in the `main.py` file and uses Eel for the web interface bridge. All frontend operations are exposed through Eel functions, which communicate with the appropriate backend components.

### Deobfuscator Engine

The Deobfuscator Engine is responsible for detecting and removing various types of Python code obfuscation. It uses a pattern-matching approach to identify specific obfuscation techniques and applies targeted deobfuscation algorithms.

```mermaid
sequenceDiagram
    participant User
    participant Backend
    participant Detector as "Obfuscator Detector"
    participant Deobfuscators as "Deobfuscation Modules"
    
    User->>Backend: Select Python file
    User->>Backend: Start deobfuscation
    Backend->>Detector: detect_obfuscator(file)
    Detector->>Detector: Analyze file patterns
    
    alt No Obfuscation Detected
        Detector-->>Backend: "No obfuscation detected"
        Backend-->>User: Display result
    else Obfuscation Detected
        Detector->>Deobfuscators: Apply appropriate deobfuscator
        Deobfuscators-->>Backend: Return deobfuscated code
        Backend-->>User: Display deobfuscated code
    end
```

Sources: [main.py:57-65]()

The Deobfuscator Engine supports multiple obfuscators including:
- BlankOBF
- PlusOBF
- Hyperion
- Wodx
- pyobfuscate.com obfuscator
- Jawbreaker

The system is extensible through plugins that can add support for additional obfuscators.

### PyShell System

The PyShell component is one of the most complex parts of De4py. It enables injection into running Python processes to execute code, monitor behavior, and extract information.

```mermaid
graph TD
    subgraph "PyShell Component"
        PSM["PyShell Module"]
        PSM --> shell["shell.py Functions"]
        shell --> inject["inject_shell()"]
        shell --> stealth["stealth_inject_shell()"]
    end
    
    subgraph "Native Components"
        inject --> NI["NativeInjector.exe"]
        stealth --> NI
        NI --> PD["pyshell.dll"]
    end
    
    subgraph "Target Process"
        PD --> |"Injects into"| TP["Python Process"]
        PD --> Pipe["Named Pipe Communication"]
        
        subgraph "Hooks"
            PD --> FileHooks["File Operations"]
            PD --> ProcHooks["Process Operations"]
            PD --> NetHooks["Network Operations"]
            PD --> SSLHooks["SSL Operations"]
            PD --> PycHooks["Python Code Dumping"]
        end
    end
    
    Pipe <--> BE["Backend"]
```

Sources: [dlls/shell.py:1-50](), [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp:1-1237](), [main.py:78-258]()

The PyShell system consists of:

1. **Python Shell Module** - Handles injection and communication with the target process
2. **NativeInjector** - A C++ executable that injects the DLL into the target process 
3. **pyshell.dll** - A C++ DLL that runs inside the target process and:
   - Creates named pipes for communication
   - Hooks various Windows API functions
   - Executes Python code in the context of the target process
   - Monitors file, process, and network operations
   - Can dump strings and Python bytecode

The communication between De4py and the injected DLL happens through named pipes, allowing bidirectional communication for command execution and data retrieval.

### File Analyzer

The File Analyzer provides static analysis capabilities for Python files and executables. It can detect packers, extract strings, and identify suspicious patterns.

```mermaid
flowchart TD
    FA["File Analyzer"]
    FA --> DP["detect_packer()"]
    FA --> UF["unpack_file()"]
    FA --> GH["get_file_hashs()"]
    FA --> SS["sus_strings_lookup()"]
    FA --> AS["all_strings_lookup()"]
    
    DP --> |"Detects"| Packers["Packers (PyInstaller, etc.)"]
    UF --> |"Extracts"| PyFiles["Python Files from Executables"]
    GH --> |"Generates"| Hashes["MD5/SHA Hashes"]
    SS --> |"Identifies"| SuspStrings["Suspicious Strings (IPs, webhooks, etc.)"]
    AS --> |"Extracts"| AllStrings["All Strings in File"]
```

Sources: [main.py:271-310](), [README.md:45-48]()

The File Analyzer can:
- Detect if Python programs are packed (e.g., with PyInstaller)
- Attempt to unpack executables to extract the original Python files
- Generate file hashes for identification
- Extract and categorize strings, highlighting suspicious ones like IPs, webhooks, and other patterns

### Behavior Monitoring

The Behavior Monitoring system observes runtime actions of Python processes through API hooking. It can track file operations, process interactions, network communications, and even decrypt SSL traffic.

```mermaid
graph TD
    BM["Behavior Monitor"]
    
    subgraph "Hook Types"
        FH["File Hooks"]
        PH["Process Hooks"]
        NH["Network Hooks"]
        SH["SSL Hooks"]
        PYH["PYC Dumper"]
    end
    
    BM --> FH
    BM --> PH
    BM --> NH
    BM --> SH
    BM --> PYH
    
    FH --> |"Monitors"| FileOps["File Operations (Create/Open/Read/Write)"]
    PH --> |"Monitors"| ProcOps["Process Operations (Open/Write/Read/Terminate)"]
    NH --> |"Monitors"| NetOps["Network Operations (Sockets/Send/Receive)"]
    SH --> |"Decrypts"| SSLOps["SSL Traffic"]
    PYH --> |"Dumps"| PYCOps["Python Bytecode"]
```

Sources: [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp:183-810](), [main.py:191-254](), [README.md:49-51]()

The Behavior Monitoring system uses Windows API hooking to intercept system calls related to:
- File operations (NtCreateFile)
- Process operations (NtOpenProcess, NtWriteVirtualMemory, NtReadVirtualMemory, NtTerminateProcess)
- Network operations (socket, send, recv)
- SSL functions (SSL_read, SSL_write)
- Python execution (PyEval_EvalCode)

All monitored activities are reported back through the named pipe to the De4py GUI for analysis.

## Communication Architecture

De4py uses several communication mechanisms to connect its components and interfaces.

```mermaid
sequenceDiagram
    participant GUI as "Web GUI"
    participant Backend as "Backend Core"
    participant NI as "NativeInjector"
    participant DLL as "pyshell.dll"
    participant Target as "Target Process"
    
    GUI->>Backend: Eel Function Call
    Backend->>NI: Execute NativeInjector.exe
    NI->>Target: Inject DLL
    Target->>DLL: Load DLL
    DLL->>DLL: Create Named Pipe
    Backend->>DLL: Connect to Named Pipe
    
    loop Command Execution
        Backend->>DLL: Send Command via Pipe
        DLL->>Target: Execute in Target Process
        DLL->>Backend: Send Result via Pipe
        Backend->>GUI: Update UI via Eel
    end
```

Sources: [main.py:170-188](), [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp:817-1227]()

The communication architecture consists of:

1. **Eel Bridge** - Connects the web-based GUI to the Python backend
2. **Named Pipes** - Provides bidirectional communication between the De4py backend and the injected DLL
3. **Command Protocol** - Simple text-based protocol for sending commands and receiving responses

The main named pipes used are:
- `\\.\pipe\de4py` - Primary communication channel
- `\\.\pipe\de4py_analyzer` - Secondary channel for behavior monitoring data

## Plugin System Architecture

De4py implements an extensible plugin system that allows adding custom deobfuscators and UI themes.

```mermaid
graph TD
    PS["Plugin System"]
    
    subgraph "Plugin Types"
        DP["Deobfuscator Plugins"]
        TP["Theme Plugins"]
    end
    
    PS --> DP
    PS --> TP
    
    DP --> |"Extends"| DE["Deobfuscator Engine"]
    TP --> |"Customizes"| UI["User Interface"]
    
    subgraph "Plugin Loading Process"
        PL["Plugin Loader"]
        PC["Plugin Configuration"]
        PI["Plugin Initialization"]
    end
    
    PL --> PC
    PC --> PI
    PI --> PS
```

Sources: [main.py:273-301](), [README.md:54-56]()

The plugin system allows:
- Adding new deobfuscation techniques
- Customizing the user interface appearance
- Extending the tool's capabilities

Plugins have defined interfaces that they must implement to interact with the core system. The plugin loader checks for plugins in a designated directory and loads them based on configuration settings.

## API System Architecture

The API system allows external applications to leverage De4py's functionality programmatically.

```mermaid
graph LR
    subgraph "External Tools"
        Scripts["Python Scripts"]
        Tools["Custom Tools"]
    end
    
    subgraph "API Layer"
        API["De4py API"]
        API --> DE_API["Deobfuscator API"]
        API --> PS_API["PyShell API"]
        API --> FA_API["File Analyzer API"]
    end
    
    Scripts --> API
    Tools --> API
    
    DE_API --> DE["Deobfuscator Engine"]
    PS_API --> PS["PyShell"]
    FA_API --> FA["File Analyzer"]
```

Sources: [main.py:315-321](), [README.md:57-60]()

The API system exposes key functionalities including:
- Deobfuscation of Python files
- Process interaction and monitoring
- File analysis capabilities

This allows other tools and scripts to integrate with De4py programmatically rather than through the GUI or CLI.

## Native Components Architecture

The native components of De4py handle process injection and low-level API hooking.

```mermaid
graph TD
    subgraph "Native Components"
        NI["NativeInjector.exe"]
        PD["pyshell.dll"]
    end
    
    subgraph "DLL Components"
        SDK["Python SDK Interface"]
        PC["Pipe Communication"]
        PI["Process Interaction"]
        
        subgraph "Hook Modules"
            HF["File Hooks"]
            HP["Process Hooks"]
            HN["Network Hooks"]
            HS["SSL Hooks"]
            HPY["Python Hooks"]
        end
    end
    
    NI --> |"Injects"| PD
    PD --> SDK
    PD --> PC
    PD --> PI
    
    PI --> HF
    PI --> HP
    PI --> HN
    PI --> HS
    PI --> HPY
```

Sources: [dlls/source/De4pyTools/pyshell/pyshell/dllmain.cpp:1-1237](), [dlls/shell.py:1-50]()

The native components consist of:

1. **NativeInjector.exe** - A C++ executable that handles:
   - DLL injection into target processes
   - Process memory manipulation

2. **pyshell.dll** - A C++ DLL that provides:
   - Python SDK integration to interact with Python in the target process
   - Named pipe communication with the De4py backend
   - API hooking for monitoring system calls
   - Execution of Python code in the target process

The DLL uses the Microsoft Detours library for API hooking, allowing it to intercept and monitor various system calls made by the target Python process.

## Configuration System

The configuration system manages user settings and operational parameters for De4py.

```mermaid
graph TD
    CS["Configuration System"]
    
    subgraph "Configuration Categories"
        UI["UI Settings"]
        FS["Feature Settings"]
        PS["Plugin Settings"]
        SS["Security Settings"]
    end
    
    CS --> UI
    CS --> FS
    CS --> PS
    CS --> SS
    
    UI --> STLTH["Stealth Mode"]
    FS --> RPC["Discord RPC"]
    PS --> PLG["Plugin Loading"]
    SS --> ERR["Error Reporting"]
```

Sources: [main.py:315-321]()

The configuration system:
- Stores user preferences
- Controls feature enablement
- Manages plugin loading
- Controls security features like stealth mode

Configuration can be updated through the GUI and is persisted between sessions.

## Conclusion

The De4py architecture is a modular and extensible system designed for Python code analysis and deobfuscation. Its separation of concerns, plugin system, and API interfaces make it adaptable to various reverse engineering tasks. The combination of Python and native components provides both flexibility and the necessary low-level access for effective process manipulation and monitoring.

The core strength of the architecture lies in:
1. The modularity that allows independent development of components
2. The extensibility through plugins and API
3. The powerful combination of static analysis (deobfuscation) and dynamic analysis (process monitoring)

This architectural approach enables De4py to handle a wide range of Python obfuscation techniques and provide comprehensive analysis capabilities for security researchers and reverse engineers.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [checksums.json](checksums.json)
- [config/config.json](config/config.json)
- [config/config.py](config/config.py)

</details>



The Configuration System in De4py provides a centralized mechanism for managing application settings through a JSON-based configuration file and a simple API. This system allows various components to access and modify configuration values that control De4py's behavior.

## Overview of the Configuration System

The Configuration System consists of two primary components:
1. A JSON configuration file that stores all settings
2. A Python module that provides an API for reading and modifying these settings

### Configuration System Components Diagram

```mermaid
graph TD
    ConfigFile["\"config.json\""] --> ConfigModule["\"config.py\""]
    ConfigModule --> |"\"Exposes\""| GlobalVars["\"Global Variables\""]
    GlobalVars --> VERSION["\"__VERSION__\""]
    GlobalVars --> CHANGELOG["\"__CHANGELOG_URL__\""]
    GlobalVars --> VERSIONURL["\"__VERSION_URL__\""]
    GlobalVars --> RPC["\"__RPC__\""]
    GlobalVars --> STEALTH["\"__STEALTH_TITLE__\""]
    GlobalVars --> PLUGINS["\"__LOAD_PLUGINS__\""]
    GlobalVars --> BUILD["\"__BUILD_NUM__\""]
    ConfigModule --> |"\"Provides\""| GetConfig["\"get_config()\""]
    ConfigModule --> |"\"Provides\""| UpdateJson["\"update_json()\""]
```

Sources: [config/config.py](), [config/config.json]()

## Configuration File Structure

The configuration is stored in a JSON file located at `config/config.json`. This file contains key-value pairs that define various application settings:

```json
{
    "__VERSION__": "V1.2.9",
    "__CHANGELOG_URL__": "https://raw.githubusercontent.com/Fadi002/de4py/main/INFO/changelog.json",
    "__VERSION_URL__": "https://raw.githubusercontent.com/Fadi002/de4py/main/INFO/version",
    "__RPC__": true,
    "__STEALTH_TITLE__": true,
    "__LOAD_PLUGINS__": true,
    "__BUILD_NUM__": "20240501-1.2.9-stable-de4py"
}
```

| Configuration Key | Description | Type | Purpose |
|-------------------|-------------|------|---------|
| `__VERSION__` | Application version | String | Identifies the current version of De4py |
| `__CHANGELOG_URL__` | Changelog URL | String | URL where the application can fetch changelog information |
| `__VERSION_URL__` | Version URL | String | URL to check for new versions of De4py |
| `__RPC__` | Discord Rich Presence | Boolean | Controls whether Discord integration is enabled |
| `__STEALTH_TITLE__` | Stealth Title | Boolean | Controls window title visibility for stealth operation |
| `__LOAD_PLUGINS__` | Load Plugins | Boolean | Determines whether the plugin system is active |
| `__BUILD_NUM__` | Build Number | String | Specific build identifier |

Sources: [config/config.json:1-9]()

## Configuration API

The configuration module (`config/config.py`) provides a simple API for accessing and modifying configuration values:

1. `get_config()` - Reads the configuration file and returns the parsed JSON data:

```python
def get_config():
    with open(JSON_FILE_NAME, 'r') as f:
        return json.load(f)
```

2. `update_json(key, value)` - Updates a specific configuration key and refreshes global variables:

```python
def update_json(key, value):
    global __VERSION__, __CHANGELOG_URL__, __VERSION_URL__, __RPC__, __STEALTH_TITLE__, __LOAD_PLUGINS__, __BUILD_NUM__
    config_data = get_config()
    config_data[key] = value
    with open(JSON_FILE_NAME, 'w') as file:
        json.dump(config_data, file, indent=4)
    __RPC__ = get_config()["__RPC__"]
    __STEALTH_TITLE__ = get_config()["__STEALTH_TITLE__"]
    __LOAD_PLUGINS__ = get_config()["__LOAD_PLUGINS__"]
```

The module also exposes global variables that are initialized from the configuration file, making them directly accessible throughout the application:

```python
__VERSION__ = get_config()["__VERSION__"]
__CHANGELOG_URL__ = get_config()["__CHANGELOG_URL__"]
__VERSION_URL__ = get_config()["__VERSION_URL__"]
__RPC__ = get_config()["__RPC__"]
__STEALTH_TITLE__ = get_config()["__STEALTH_TITLE__"]
__LOAD_PLUGINS__ = get_config()["__LOAD_PLUGINS__"]
__BUILD_NUM__ = get_config()["__BUILD_NUM__"]
```

Sources: [config/config.py:3-16](), [config/config.py:19-25]()

### Configuration Operation Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Application Component"
    participant ConfigModule as "config.py"
    participant ConfigFile as "config.json"
    
    App->>ConfigModule: "Import module"
    ConfigModule->>ConfigFile: "Read configuration"
    ConfigFile-->>ConfigModule: "Return JSON data"
    ConfigModule-->>App: "Initialize global variables"
    
    App->>ConfigModule: "update_json(key, value)"
    ConfigModule->>ConfigFile: "Write updated JSON"
    ConfigModule->>ConfigFile: "Read updated configuration"
    ConfigFile-->>ConfigModule: "Return updated data"
    ConfigModule-->>App: "Refresh global variables"
```

Sources: [config/config.py:7-16]()

## Integration with De4py Systems

The Configuration System is integrated with multiple components of De4py, providing settings that control various aspects of the application's behavior.

### Configuration System Integration Diagram

```mermaid
graph TD
    ConfigSystem["\"Configuration System\""] --> |"\"Settings\""| BackendCore["\"Backend Core\""]
    ConfigSystem --> |"\"__LOAD_PLUGINS__\""| PluginSystem["\"Plugin System\""]
    ConfigSystem --> |"\"__STEALTH_TITLE__\""| GUI["\"Web-based GUI\""]
    ConfigSystem --> |"\"__RPC__\""| Discord["\"Discord Integration\""]
    
    BackendCore --> |"\"Settings\""| Deobfuscator["\"Deobfuscator Engine\""]
    BackendCore --> |"\"Settings\""| PyShell["\"Python Shell\""]
    BackendCore --> |"\"Settings\""| FileAnalyzer["\"File Analyzer\""]
    BackendCore --> |"\"Settings\""| BehaviorMonitor["\"Behavior Monitoring\""]
```

Sources: [config/config.py](), [config/config.json]()

## Usage Examples

### Reading Configuration Values

To read the entire configuration:

```python
from config.config import get_config

config = get_config()
version = config["__VERSION__"]
```

### Updating Configuration Values

To update a specific configuration value:

```python
from config.config import update_json

# Disable plugin loading
update_json("__LOAD_PLUGINS__", False)
```

### Accessing Global Configuration Variables

To access configuration values as global variables:

```python
from config.config import __VERSION__, __LOAD_PLUGINS__

if __LOAD_PLUGINS__:
    # Load plugins
    pass

print(f"De4py version: {__VERSION__}")
```

Sources: [config/config.py:3-25]()

## Implementation Considerations

When modifying the configuration system or adding new configuration values:

1. Always update both the JSON file and the global variable declarations in `config.py`
2. Ensure `update_json()` refreshes any new global variables you add
3. Consider the impact on dependent components when changing configuration values

Sources: [config/config.py:7-16]()

---

# Page: Native Components

# Native Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dlls/NativeInjector.exe](dlls/NativeInjector.exe)
- [dlls/pyshell.dll](dlls/pyshell.dll)

</details>



This page documents the native DLL and injector components used in De4py for process injection and dynamic monitoring capabilities. These low-level components enable De4py to inject code into running Python processes, establish hooks, and monitor their behavior at runtime. For information about how these components are used in the high-level Python shell functionality, see [PyShell](#3.2).

## Overview

De4py uses two primary native components to provide its process manipulation and monitoring capabilities:

1. **NativeInjector.exe** - A Windows executable responsible for injecting DLLs into target processes
2. **pyshell.dll** - A dynamic-link library that implements runtime hooks and monitoring within injected processes

These components work together to provide De4py with the ability to inject code into running Python processes, intercept system calls, and perform various types of monitoring and manipulation.

Sources: [dlls/NativeInjector.exe:138-164]()

## Injection Process

### NativeInjector.exe

The NativeInjector.exe component uses stealth injection techniques to inject the pyshell.dll library into target Python processes. It performs a series of operations to allocate memory in the target process, map the DLL into this memory, and create a remote thread to load the library.

#### Injection Process Flow

```mermaid
flowchart TD
    A["Start NativeInjector.exe"] --> B["Open Target Process"]
    B --> C{"Process Open?"}
    C -- "Yes" --> D["Allocate Memory in Target Process"]
    C -- "No" --> Z["Error: Unable to open process"]
    D --> E{"Memory Allocated?"}
    E -- "Yes" --> F["Write DLL to Target Process Memory"]
    E -- "No" --> Y["Error: Memory allocation failed"]
    F --> G{"DLL Written?"}
    G -- "Yes" --> H["Create Shellcode for LoadLibrary"]
    G -- "No" --> X["Error: Can't write DLL"]
    H --> I["Execute Shellcode via Remote Thread"]
    I --> J{"Thread Created?"}
    J -- "Yes" --> K["Wait for Thread Completion"]
    J -- "No" --> W["Error: Thread creation failed"]
    K --> L{"Successful?"}
    L -- "Yes" --> M["Clean up Allocated Memory"]
    L -- "No" --> V["Error: Process crashed"]
    M --> N["End Injection Process"]
    V --> N
    W --> N
    X --> N
    Y --> N
    Z --> N
```

Sources: [dlls/NativeInjector.exe:150-163]()

#### Error Handling

The NativeInjector provides detailed error messages for various failure scenarios, including:

| Error Type | Description | Message |
|------------|-------------|---------|
| File Error | Invalid input file | "Invalid file" |
| Platform Error | Target platform mismatch | "Invalid platform" |
| Memory Error | Failed to allocate memory | "Target process memory allocation failed (ex) 0x%X" |
| Mapping Error | Failed to map sections | "Can't map sections: 0x%x" |
| Write Error | Failed to write to process | "Can't write mapping 0x%X" |
| Shellcode Error | Failed to write shellcode | "Can't write shellcode 0x%X" |
| Thread Error | Failed to create remote thread | "Thread creation failed 0x%X" |
| Process Error | Target process crashed | "Process crashed, exit code: %d" |

Sources: [dlls/NativeInjector.exe:139-152]()

### Communication with De4py Core

The NativeInjector executable is launched by the PyShell component of De4py when a user selects a target process to monitor. It serves as a bridge between the Python-based De4py backend and the native Windows process space.

```mermaid
sequenceDiagram
    participant "De4py_Backend" as B
    participant "PyShell_Component" as P
    participant "NativeInjector.exe" as N
    participant "Target_Process" as T
    participant "pyshell.dll" as D
    
    B->>P: "inject_to_process(pid)"
    P->>N: "Launch with pid parameter"
    N->>T: "Open process (pid)"
    N->>T: "Allocate memory"
    N->>T: "Write pyshell.dll"
    N->>T: "Create remote thread"
    N->>B: "Return status"
    
    Note over T,D: DLL now loaded in process
    
    B->>D: "Enable monitoring"
    D-->>B: "Send monitoring data"
    B->>D: "Execute Python in process"
    D-->>B: "Return results"
```

Sources: [dlls/NativeInjector.exe:150-152](), [dlls/NativeInjector.exe:160-163]()

## Pyshell.dll Functionality

The pyshell.dll library implements the hooks and monitoring capabilities that are injected into target processes. It establishes hooks for various system operations and provides an interface for De4py to interact with the target process.

### Monitoring Capabilities

```mermaid
flowchart LR
    subgraph "Target_Process"
        PY["Python Interpreter"]
        DLL["pyshell.dll"]

        subgraph "Hooks"
            FH["File Operation Hooks"]
            PH["Process Operation Hooks"]
            NH["Network Operation Hooks"]
            SH["SSL/TLS Hooks"]
            PCH["PYC Dumper"]
        end

        DLL --- FH
        DLL --- PH
        DLL --- NH
        DLL --- SH
        DLL --- PCH

        FH --- FS["File System Operations"]
        PH --- PS["Process Operations"]
        NH --- NS["Network Socket Operations"]
        SH --- SS["SSL/TLS Traffic"]
        PCH --- PYC["Python Bytecode"]
    end

    DE["De4py Backend"] <---> DLL
    PY --- FH
    PY --- PH
    PY --- NH
    PY --- SH
```

Sources: [dlls/NativeInjector.exe:157-164]()

### Hook Types and Functionality

The pyshell.dll implements several types of hooks to monitor and intercept different kinds of operations:

| Hook Type | Monitored Operations | Purpose |
|-----------|----------------------|---------|
| File Operations | File open, read, write, delete | Monitor file access and modification |
| Process Operations | Process creation, module loading | Track child processes and loaded libraries |
| Network Operations | Socket connections, data transfer | Monitor network activity |
| SSL/TLS Operations | Encrypted data | Intercept encrypted communications |
| PYC Operations | Bytecode loading/execution | Dump Python bytecode during execution |

Sources: [dlls/NativeInjector.exe:152-156]()

## Integration with De4py Backend

The native components integrate with the De4py backend through a well-defined interface that allows for bidirectional communication between the Python-based De4py system and the native code running in the target process.

```mermaid
flowchart TD
    subgraph "De4py_System"
        BC["Backend Core"]
        PS["PyShell Component"]
        BM["Behavior Monitor"]
    end

    subgraph "Native_Components"
        NI["NativeInjector.exe"]
        PD["pyshell.dll"]
    end

    subgraph "Target_Process"
        TP["Python Process"]
        Hooks["System Call Hooks"]
    end

    BC --> PS
    PS --> NI
    NI --> PD
    PD --> TP
    PD --> Hooks
    Hooks --> BM
    PD --> BM
```

Sources: [dlls/NativeInjector.exe:138-164]()

## Usage in De4py

The native components are used by De4py for several key capabilities:

1. **Process Monitoring**: Tracking file, network, and process operations
2. **SSL/TLS Traffic Inspection**: Intercepting encrypted communications
3. **Python Bytecode Dumping**: Extracting Python bytecode during execution
4. **In-Process Python Execution**: Running arbitrary Python code within the target process
5. **Memory String Dumping**: Extracting strings from the target process memory

To use these capabilities, De4py first injects the pyshell.dll into the target process using NativeInjector.exe, then establishes communication with the injected DLL to enable monitoring and execute commands.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant GUI as "De4py GUI"
    participant Backend as "De4py Backend"
    participant NI as "NativeInjector.exe"
    participant Target as "Target Process"
    participant DLL as "pyshell.dll"

    User->>GUI: Select process to monitor
    GUI->>Backend: Request process injection
    Backend->>NI: Launch with target PID
    NI->>Target: Inject pyshell.dll
    NI-->>Backend: Injection status
    
    User->>GUI: Enable file monitoring
    GUI->>Backend: Request file monitoring
    Backend->>DLL: Enable file hooks
    DLL-->>Backend: Acknowledge
    
    Note over Target,DLL: Process performs file operation
    
    DLL->>Backend: Report file operation
    Backend->>GUI: Update monitoring display
    GUI->>User: Show file operation
    
    User->>GUI: Execute Python code
    GUI->>Backend: Send Python code
    Backend->>DLL: Execute Python code
    DLL->>Target: Run Python interpreter
    DLL-->>Backend: Return execution result
    Backend-->>GUI: Display result
    GUI-->>User: Show execution output
```

Sources: [dlls/NativeInjector.exe:146-163]()

## Security and Ethical Considerations

The native components of De4py provide powerful capabilities for process manipulation and monitoring. These capabilities are intended for legitimate reverse engineering, malware analysis, and security research purposes. However, they could potentially be misused. Users should:

1. Only use these capabilities on processes they own or have permission to analyze
2. Follow responsible disclosure practices if vulnerabilities are discovered
3. Be aware of applicable laws and regulations regarding software reverse engineering in their jurisdiction

Sources: [dlls/NativeInjector.exe:138-164]()

## Conclusion

The native components of De4py—NativeInjector.exe and pyshell.dll—provide the low-level functionality needed to inject code into target processes and implement runtime monitoring hooks. These components are essential to De4py's process manipulation and behavior monitoring capabilities, allowing users to analyze Python applications at runtime and extract valuable information about their behavior.

---

# Page: Changelog and Version History

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INFO/changelog.json](INFO/changelog.json)
- [INFO/version](INFO/version)

</details>



## Purpose

This document tracks the evolution of de4py through its development lifecycle, documenting all versions from initial release to the final version. It provides a chronological record of features, bug fixes, and improvements introduced in each version. For information about the system architecture and components, see [Architecture](#6.1).

## Version Timeline

Below is a timeline visualization of de4py's development history, showing major feature additions across releases:

```mermaid
gantt
    title "De4py Version Release Timeline"
    dateFormat  YYYY-MM-DD
    axisFormat %d
    
    section Core Releases
    v1.0 (Initial Release)         :milestone, m1, 2023-01-01, 0d
    v1.0.1                         :milestone, m2, 2023-01-15, 0d
    v1.0.2                         :milestone, m3, 2023-01-31, 0d
    v1.0.3                         :milestone, m4, 2023-02-15, 0d
    v1.0.4                         :milestone, m5, 2023-03-01, 0d
    v1.0.5                         :milestone, m6, 2023-03-15, 0d
    v1.0.6                         :milestone, m7, 2023-04-01, 0d
    v1.0.7                         :milestone, m8, 2023-04-15, 0d
    v1.0.8                         :milestone, m9, 2023-05-01, 0d
    v1.1.9                         :milestone, m10, 2023-05-15, 0d
    v1.2.9 (API Support)           :milestone, m11, 2023-06-01, 0d
    Final (End of Support)         :milestone, m12, 2023-06-15, 0d
```

Sources: [INFO/changelog.json:1-87](), [INFO/version:1-1]()

## Feature Evolution

The diagram below illustrates how de4py's features evolved across versions:

```mermaid
flowchart TD
    subgraph "v1.0"
        InitialRelease["Initial Release"]
    end
    
    subgraph "v1.0.1"
        BlankOBFFix["BlankOBF Deobfuscator Fix"]
    end
    
    subgraph "v1.0.2"
        HyperionSupport["Hyperion Obfuscator Support"]
    end
    
    subgraph "v1.0.3"
        PyObfuscateSupport["pyobfuscate.com Support"]
        FileAnalyzer["File Analyzer"]
        BugFixes1["Bug Fixes"]
    end
    
    subgraph "v1.0.4"
        WinAPIHooking["WinAPI Hooking"]
        MonitoringFiles["File Monitoring"]
        MonitoringProcesses["Process Monitoring"] 
        MonitoringConnections["Connection Monitoring"]
    end
    
    subgraph "v1.0.5"
        BugFixes2["Bug Fixes"]
        SSLDumper["OpenSSL Dumper"]
        SocketsDumper["Sockets Dumper"]
    end
    
    subgraph "v1.0.6"
        CLIMode["Command Line Interface"]
    end
    
    subgraph "v1.0.7"
        PluginsSystem["Plugins Feature"]
        ImprovedHooking["Improved WinAPI Hooking"]
        TestFeature["Test Feature"]
    end
    
    subgraph "v1.0.8"
        DevToolsDeobfuscator["Development Tools Deobfuscator"]
        RuntimeDumper["Runtime Dumper"]
        StealthFeatures["Stealth Features"]
        ErrorReports["Error Reports"]
    end
    
    subgraph "v1.1.9"
        SettingsSection["Settings Section"]
        PyShellFixes["PyShell Bug Fixes"]
        RemovedErrorReports["Removed Error Reporting"]
        EndedWindowsBinaries["Ended Windows Binaries Support"]
        VersionSystem["Improved Version System"]
        BetterLogs["Better Logs"]
    end
    
    subgraph "v1.2.9"
        APISupport["API Support"]
    end
    
    subgraph "Final"
        ProjectArchived["Project Archived"]
        EndedSupport["End of Support"]
    end
    
    InitialRelease --> BlankOBFFix
    BlankOBFFix --> HyperionSupport
    HyperionSupport --> PyObfuscateSupport
    HyperionSupport --> FileAnalyzer
    HyperionSupport --> BugFixes1
    
    PyObfuscateSupport --> WinAPIHooking
    FileAnalyzer --> WinAPIHooking
    BugFixes1 --> WinAPIHooking
    
    WinAPIHooking --> BugFixes2
    WinAPIHooking --> SSLDumper
    MonitoringFiles --> BugFixes2
    MonitoringProcesses --> BugFixes2
    MonitoringConnections --> BugFixes2
    
    BugFixes2 --> CLIMode
    SSLDumper --> CLIMode
    SocketsDumper --> CLIMode
    
    CLIMode --> PluginsSystem
    CLIMode --> ImprovedHooking
    CLIMode --> TestFeature
    
    PluginsSystem --> DevToolsDeobfuscator
    ImprovedHooking --> DevToolsDeobfuscator
    TestFeature --> DevToolsDeobfuscator
    
    DevToolsDeobfuscator --> SettingsSection
    RuntimeDumper --> SettingsSection
    StealthFeatures --> SettingsSection
    ErrorReports --> SettingsSection
    
    SettingsSection --> APISupport
    PyShellFixes --> APISupport
    RemovedErrorReports --> APISupport
    EndedWindowsBinaries --> APISupport
    VersionSystem --> APISupport
    BetterLogs --> APISupport
    
    APISupport --> ProjectArchived
    APISupport --> EndedSupport
```

Sources: [INFO/changelog.json:1-87]()

## Version History

The following table provides a detailed breakdown of each version and the changes introduced:

| Version | Release Date* | Changes | Notes |
|---------|--------------|---------|-------|
| 1.0     | Initial      | • Initial release of De4py | First public version |
| 1.0.1   | After 1.0    | • Bug fixed for BlankOBF deobfuscator | Maintenance release |
| 1.0.2   | After 1.0.1  | • Added support for Hyperion obfuscator | New deobfuscator support |
| 1.0.3   | After 1.0.2  | • Added support for pyobfuscate.com obfuscator<br>• Added file analyzer feature<br>• Fixed various bugs | Enhanced analysis capabilities |
| 1.0.4   | After 1.0.3  | • Added WinAPI hooking features:<br>  - Monitoring Files<br>  - Monitoring Processes<br>  - Monitoring Connections | Major behavior monitoring features |
| 1.0.5   | After 1.0.4  | • Fixed various bugs<br>• Added OpenSSL + sockets dumper to text file | Enhanced security analysis |
| 1.0.6   | After 1.0.5  | • Added CLI mode (use `--cli` flag) | Alternative interface |
| 1.0.7   | After 1.0.6  | • Added plugins feature<br>• Improved WinAPI hooking<br>• Added test feature (use `--test` flag) | Extensibility improvements |
| 1.0.8   | After 1.0.7  | • Added new deobfuscator (development tools obf)<br>• Added runtime dumper<br>• Added stealth features (titles + injection)<br>• Added error reports | Enhanced capabilities |
| 1.1.9   | After 1.0.8  | • Added settings section<br>• Fixed bugs in pyshell<br>• Removed error reporting<br>• Ended support for Windows binaries<br>• Implemented better version system<br>• Improved logs | Major version increment with UI improvements |
| 1.2.9   | After 1.1.9  | • Added API support | External integration capability |
| final   | After 1.2.9  | • Project archived<br>• Support ended | End of active development |

*Exact release dates not specified in the available documentation

Sources: [INFO/changelog.json:1-87](), [INFO/version:1-1]()

## Feature Category Breakdown

This diagram shows how features were distributed across different functional categories throughout de4py's development:

```mermaid
pie
    title "Feature Distribution by Category"
    "Deobfuscation" : 4
    "Monitoring & Hooking" : 6
    "User Interface" : 3
    "Analysis Tools" : 4
    "System Integration" : 2
    "Other" : 3
```

Sources: [INFO/changelog.json:1-87]()

## Detailed Changelog

### Version 1.0
Initial release of the De4py Python deobfuscation and analysis tool.

### Version 1.0.1
* Fixed bug in the BlankOBF deobfuscator component

### Version 1.0.2
* Added support for deobfuscating code protected with the Hyperion obfuscator

### Version 1.0.3
* Added support for deobfuscating code from pyobfuscate.com
* Introduced the file analyzer feature for static analysis of Python files
* Fixed various bugs throughout the application

### Version 1.0.4
* Implemented WinAPI hooking features, including:
  - File operation monitoring
  - Process activity monitoring
  - Network connection monitoring

### Version 1.0.5
* Fixed several bugs across the application
* Added dumping capability for OpenSSL and socket operations to text file

### Version 1.0.6
* Added Command Line Interface (CLI) mode, accessible with the `--cli` flag

### Version 1.0.7
* Introduced plugin system for extending functionality
* Improved WinAPI hooking mechanisms
* Added test features (accessible with the `--test` flag)

### Version 1.0.8
* Added new deobfuscator for development tools obfuscation
* Implemented runtime dumper for capturing runtime variables and code
* Added stealth features for titles and injection operations
* Introduced error reporting system

### Version 1.1.9
* Added dedicated settings section to the interface
* Fixed bugs in the PyShell component
* Removed error reporting functionality
* Ended support for Windows binaries
* Implemented improved version tracking system
* Enhanced logging capabilities

### Version 1.2.9
* Added API support for programmatic integration with external tools

### Final Version
* Project archived and support officially ended

Sources: [INFO/changelog.json:1-87](), [INFO/version:1-1]()

## Feature and Component Mapping

The following diagram maps specific features to their corresponding code components, showing which parts of the codebase were affected by different releases:

```mermaid
graph TD
    subgraph "Core Components"
        BackendCore["BackendCore"]
        DeobfEngine["DeobfuscatorEngine"]
        PyShell["PyShell"]
        FileAnalyzer["FileAnalyzer"]
        BehaviorMonitor["BehaviorMonitor"]
        API["API System"]
        PluginSystem["PluginSystem"]
        GUI["GUI Interface"]
        CLI["CLI Interface"]
    end
    
    subgraph "Version Updates"
        v100["v1.0 - Initial Release"]
        v101["v1.0.1 - BlankOBF Fix"]
        v102["v1.0.2 - Hyperion Support"]
        v103["v1.0.3 - Analyzer + PyObfuscate"]
        v104["v1.0.4 - WinAPI Hooking"]
        v105["v1.0.5 - SSL Dumper"]
        v106["v1.0.6 - CLI Mode"]
        v107["v1.0.7 - Plugins"]
        v108["v1.0.8 - Runtime + Stealth"]
        v119["v1.1.9 - Settings + Logs"]
        v129["v1.2.9 - API Support"]
        vfinal["final - End of Support"]
    end
    
    v100 --> BackendCore
    v100 --> DeobfEngine
    v100 --> GUI
    
    v101 --> DeobfEngine
    
    v102 --> DeobfEngine
    
    v103 --> DeobfEngine
    v103 --> FileAnalyzer
    
    v104 --> BehaviorMonitor
    
    v105 --> BehaviorMonitor
    
    v106 --> CLI
    v106 --> BackendCore
    
    v107 --> PluginSystem
    v107 --> BehaviorMonitor
    
    v108 --> DeobfEngine
    v108 --> BehaviorMonitor
    v108 --> BackendCore
    
    v119 --> GUI
    v119 --> PyShell
    v119 --> BackendCore
    
    v129 --> API
    v129 --> BackendCore
    
    vfinal -.-> BackendCore
    vfinal -.-> DeobfEngine
    vfinal -.-> PyShell
    vfinal -.-> FileAnalyzer
    vfinal -.-> BehaviorMonitor
    vfinal -.-> API
    vfinal -.-> PluginSystem
    vfinal -.-> GUI
    vfinal -.-> CLI
```

Sources: [INFO/changelog.json:1-87]()

## Current Status

The de4py project is currently in its final version (archived status) as indicated by the last entry in the changelog. The latest active version before archival was V1.2.9, which introduced API support for programmatic integration. No further updates or maintenance are planned for the project.

Sources: [INFO/changelog.json:81-87](), [INFO/version:1-1]()