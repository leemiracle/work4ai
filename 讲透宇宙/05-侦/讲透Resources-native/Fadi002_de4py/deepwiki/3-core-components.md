<!-- source: DeepWiki mcp.deepwiki.com · repo Fadi002/de4py · page 3 Core Components · fetched 2026-11-16 -->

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

