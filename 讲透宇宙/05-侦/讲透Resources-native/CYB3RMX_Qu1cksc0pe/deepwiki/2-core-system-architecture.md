<!-- source: DeepWiki mcp.deepwiki.com · repo CYB3RMX/Qu1cksc0pe · page 2 Core System Architecture · fetched 2026-11-16 -->

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/android_dynamic_analyzer.py](Modules/android_dynamic_analyzer.py)
- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/emulator.py](Modules/emulator.py)
- [Modules/utils.py](Modules/utils.py)
- [Modules/windows_dynamic_analyzer.py](Modules/windows_dynamic_analyzer.py)
- [Modules/windows_process_reader.py](Modules/windows_process_reader.py)
- [README.md](README.md)
- [Systems/Multiple/whitelist_domains.txt](Systems/Multiple/whitelist_domains.txt)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



This page provides a comprehensive overview of the Qu1cksc0pe's core architecture, including its main components, execution flows, and how different modules interact with each other. For information about specific analysis capabilities, see [Static Analysis Capabilities](#3) and [Dynamic Analysis](#4).

## System Overview

Qu1cksc0pe is built as a modular malware analysis framework that processes various file types through specialized analyzers. The architecture follows a dispatcher pattern, where the main module identifies file types and routes them to appropriate analysis modules.

```mermaid
flowchart TD
    subgraph "Core Architecture"
        Main["qu1cksc0pe.py
        Main Controller"]
        FileDetect["File Type
        Detection"]
        DispatchLogic["Dispatch Logic
        BasicAnalyzer()"]
        CLIParser["Command Line
        Parser"]
        Console["Interactive Console
        console.py"]
        
        Main --> CLIParser
        CLIParser --> DispatchLogic
        Main --> FileDetect
        FileDetect --> DispatchLogic
        Main --> Console
    end
    
    subgraph "Analysis Modules"
        WinAnalyzer["Windows Static Analyzer"]
        LinuxAnalyzer["Linux Static Analyzer"]
        AppleAnalyzer["Apple/macOS Analyzer"]
        AndroidAnalyzer["Android Analyzer"]
        DocumentAnalyzer["Document Analyzer"]
        OtherAnalyzers["Other Analyzers
        (Archive, PCAP, PowerShell, Email)"]
    end
    
    subgraph "Utility Modules"
        HashScanner["Hash Scanner"]
        ResourceChecker["Resource Checker"]
        DomainCatcher["Domain Catcher"]
        SignatureChecker["Signature Checker"]
        PackerAnalyzer["Packer Analyzer"]
        VTWrapper["VirusTotal Wrapper"]
    end
    
    subgraph "Dynamic Analysis"
        Emulator["emulator.py"]
        WinDynamic["Windows Dynamic Analyzer"]
        AndroidDynamic["Android Dynamic Analyzer"]
    end
    
    DispatchLogic --> WinAnalyzer
    DispatchLogic --> LinuxAnalyzer
    DispatchLogic --> AppleAnalyzer
    DispatchLogic --> AndroidAnalyzer
    DispatchLogic --> DocumentAnalyzer
    DispatchLogic --> OtherAnalyzers
    
    CLIParser --> HashScanner
    CLIParser --> ResourceChecker
    CLIParser --> DomainCatcher
    CLIParser --> SignatureChecker
    CLIParser --> PackerAnalyzer
    CLIParser --> VTWrapper
    
    CLIParser --> Emulator
    Emulator --> WinDynamic
    Emulator --> AndroidDynamic
```

Sources: [qu1cksc0pe.py:1-399](), [Modules/utils.py:1-105]()

## Main Execution Flow

Qu1cksc0pe's execution flow begins with parsing command-line arguments, detecting the file type, and dispatching to the appropriate analyzer or utility module.

```mermaid
sequenceDiagram
    participant User
    participant Main as "qu1cksc0pe.py"
    participant FileDetect as "File Type Detection"
    participant Analyzer as "Static Analyzer"
    participant Utility as "Utility Module"
    participant Dynamic as "Dynamic Analysis"

    User->>Main: Execute with arguments
    Main->>Main: Parse arguments
    
    alt Analyze file
        Main->>FileDetect: Detect file type
        FileDetect->>Main: Return file type
        Main->>Analyzer: Dispatch to appropriate analyzer
        Analyzer->>Main: Return analysis results
    else Execute utility
        Main->>Utility: Call utility module
        Utility->>Main: Return utility results
    else Perform dynamic analysis
        Main->>Dynamic: Initiate emulator
        Dynamic->>Main: Return monitoring results
    else Open interactive console
        Main->>Main: Start console interface
    end
    
    Main->>User: Display results
```

Sources: [qu1cksc0pe.py:202-397]()

### Command Line Interface

The command-line interface is defined in `qu1cksc0pe.py` and provides various options for analysis. The system uses `argparse` to handle command-line arguments and route them to appropriate functions.

```mermaid
classDiagram
    class ArgumentParser {
        +add_argument()
        +parse_args()
    }
    
    class CommandLineOptions {
        --file: Specify file to analyze
        --folder: Specify folder to analyze
        --analyze: Analyze target file
        --archive: Analyze archive files
        --console: Use interactive shell
        --docs: Analyze document files
        --domain: Extract URLs and IPs
        --hashscan: Scan file hash
        --resource: Analyze resources
        --sigcheck: Scan file signatures
        --vtFile: Scan with VirusTotal
        --packer: Check for packers
        --mitre: Generate MITRE table
        --watch: Perform dynamic analysis
        --report: Generate JSON report
    }
    
    ArgumentParser --> CommandLineOptions
```

Sources: [qu1cksc0pe.py:108-135]()

## File Type Detection and Analysis Dispatch

The core of Qu1cksc0pe is the file type detection and dispatch mechanism. The `BasicAnalyzer` function uses the `puremagic` library to detect the file type and routes it to the appropriate analyzer module.

```mermaid
flowchart TD
    Start([Start]) --> InputFile["Input File"]
    InputFile --> FileTypeDetection["File Type Detection
    (puremagic)"]
    
    FileTypeDetection -->|Windows EXE/DLL| WinAnalyzer["windows_static_analyzer.py"]
    FileTypeDetection -->|Linux ELF| LinuxAnalyzer["linux_static_analyzer.py"]
    FileTypeDetection -->|Mach-O| MacAnalyzer["apple_analyzer.py"]
    FileTypeDetection -->|APK/JAR/DEX| AndroidAnalyzer["apkAnalyzer.py"]
    FileTypeDetection -->|PCAP| PcapAnalyzer["pcap_analyzer.py"]
    FileTypeDetection -->|PowerShell| PSAnalyzer["powershell_analyzer.py"]
    FileTypeDetection -->|Email| EmailAnalyzer["email_analyzer.py"]
    
    WinAnalyzer --> Results["Analysis Results"]
    LinuxAnalyzer --> Results
    MacAnalyzer --> Results
    AndroidAnalyzer --> Results
    PcapAnalyzer --> Results
    PSAnalyzer --> Results
    EmailAnalyzer --> Results
```

The `BasicAnalyzer` function is responsible for determining file type and calling the appropriate analyzer:

Sources: [qu1cksc0pe.py:138-199]()

## Cross-Platform Path Management

Qu1cksc0pe is designed to work across multiple operating systems. The system uses path handlers and configuration files to manage paths across different platforms.

```mermaid
flowchart TD
    Start([Start]) --> CheckOS["Check Operating
    System"]
    
    CheckOS -->|Windows| WinPath["Set Windows
    Path Separator"]
    CheckOS -->|Linux/macOS| UnixPath["Set Unix
    Path Separator"]
    
    WinPath --> CheckInstall["Check if
    Qu1cksc0pe is installed"]
    UnixPath --> CheckInstall
    
    CheckInstall -->|Yes| ReadConfig["Read Configuration
    from /etc/qu1cksc0pe.conf"]
    CheckInstall -->|No| GetCWD["Get Current
    Working Directory"]
    
    ReadConfig --> WriteHandler["Write Path to
    .path_handler file"]
    GetCWD --> WriteHandler
    
    WriteHandler --> SetPath["Set sc0pe_path
    Variable"]
    
    SetPath --> End([End])
```

Sources: [qu1cksc0pe.py:62-91]()

## Module Execution System

Qu1cksc0pe uses a modular approach to execute different analysis components. The system is moving from direct Python script execution to module imports, with legacy support for direct execution.

```mermaid
flowchart LR
    Main["qu1cksc0pe.py"] -->|execute_module()| Target["Target Module"]
    
    subgraph ExecutionMethods["Execution Methods"]
        direction TB
        DirectExec["Direct Python
        Execution (Legacy)"]
        Import["Module Import
        (New Approach)"]
    end
    
    Target --> DirectExec
    Target --> Import
    
    DirectExec -->|System Call| PythonInterpreter["Python
    Interpreter"]
    Import -->|Function Call| ModuleFunction["Module
    Function"]
```

The `execute_module` function handles module execution:

Sources: [qu1cksc0pe.py:96-104]()

## Analysis Module Architecture

Each analyzer module follows a similar pattern, though implementation details vary based on file type. A typical analyzer module:

1. Imports necessary dependencies
2. Defines utility functions
3. Performs analysis on the target file
4. Provides formatted output
5. Optionally generates a JSON report

```mermaid
classDiagram
    class BaseAnalyzer {
        +analyze_file()
        +extract_strings()
        +identify_patterns()
        +generate_report()
        +display_results()
    }
    
    class WindowsAnalyzer {
        +analyze_imports()
        +analyze_exports()
        +analyze_sections()
    }
    
    class AndroidAnalyzer {
        +analyze_permissions()
        +analyze_components()
        +decompile_code()
    }
    
    class LinuxAnalyzer {
        +analyze_elf_header()
        +analyze_symbols()
    }
    
    BaseAnalyzer <|-- WindowsAnalyzer
    BaseAnalyzer <|-- AndroidAnalyzer
    BaseAnalyzer <|-- LinuxAnalyzer
```

Each analyzer uses specific techniques relevant to the target file type. For example, the Android analyzer has specialized methods for APK analysis:

Sources: [Modules/apkAnalyzer.py:109-610]()

## Dynamic Analysis System

The dynamic analysis system is orchestrated by the `emulator.py` module, which serves as a router to platform-specific dynamic analyzers.

```mermaid
flowchart TD
    User([User]) -->|--watch| Emulator["emulator.py"]
    
    Emulator -->|Select Platform| PlatformSelect{"Platform
    Selection"}
    
    PlatformSelect -->|Windows| WinDynamic["windows_dynamic_analyzer.py"]
    PlatformSelect -->|Android| AndroidDynamic["android_dynamic_analyzer.py"]
    PlatformSelect -->|Linux| LinuxDynamic["linux_dynamic_analyzer.py"]
    
    WinDynamic -->|Analyze Process| WindowsMonitor["Process
    Monitoring"]
    AndroidDynamic -->|Analyze App| AndroidMonitor["App
    Monitoring"]
    LinuxDynamic -->|Analyze Process| LinuxMonitor["Process
    Monitoring"]
    
    WindowsMonitor --> Results["Analysis
    Results"]
    AndroidMonitor --> Results
    LinuxMonitor --> Results
```

The emulator determines the appropriate dynamic analyzer based on the target environment:

Sources: [Modules/emulator.py:1-98](), [Modules/windows_dynamic_analyzer.py:76-490](), [Modules/android_dynamic_analyzer.py:115-531]()

### Windows Dynamic Analysis

The Windows dynamic analyzer monitors process behavior, network connections, memory, and API calls.

```mermaid
flowchart TD
    subgraph "Windows Dynamic Analyzer"
        Initialize["Initialize Analyzer"] -->|Target PID| ProcessMonitor["Process Monitor"]
        
        ProcessMonitor --> ChildProcesses["Child Process
        Tracking"]
        ProcessMonitor --> NetworkConnections["Network Connection
        Tracking"]
        ProcessMonitor --> APIMonitoring["API Call
        Monitoring"]
        ProcessMonitor --> MemoryDumping["Memory
        Dumping"]
        
        MemoryDumping --> URLExtraction["URL
        Extraction"]
        MemoryDumping --> TelegramToken["Telegram Token
        Detection"]
        MemoryDumping --> EmailFinding["Email Address
        Detection"]
        
        ChildProcesses --> Report["JSON Report"]
        NetworkConnections --> Report
        APIMonitoring --> Report
        URLExtraction --> Report
        TelegramToken --> Report
        EmailFinding --> Report
    end
```

Sources: [Modules/windows_dynamic_analyzer.py:76-490](), [Modules/windows_process_reader.py:1-72]()

### Android Dynamic Analysis

The Android dynamic analyzer monitors application behavior, file system changes, network connections, and memory.

```mermaid
flowchart TD
    subgraph "Android Dynamic Analyzer"
        Initialize["Initialize Analyzer"] -->|Target Package| AppMonitor["App Monitor"]
        
        AppMonitor --> LogcatMonitor["Logcat
        Monitor"]
        AppMonitor --> FileSystemMonitor["File System
        Monitor"]
        AppMonitor --> FridaInstrumentation["Frida
        Instrumentation"]
        AppMonitor --> MemoryDumping["Memory
        Dumping"]
        
        LogcatMonitor --> ActivityCalls["Activity
        Calls"]
        LogcatMonitor --> IntentCalls["Intent
        Calls"]
        LogcatMonitor --> ProviderCalls["Provider
        Calls"]
        
        MemoryDumping --> URLExtraction["URL
        Extraction"]
        
        ActivityCalls --> Report["JSON Report"]
        IntentCalls --> Report
        ProviderCalls --> Report
        FileSystemMonitor --> Report
        URLExtraction --> Report
    end
```

Sources: [Modules/android_dynamic_analyzer.py:115-531]()

## Configuration and Data Management

Qu1cksc0pe uses configuration files and data resources to support its analysis capabilities.

```mermaid
flowchart LR
    subgraph "Configuration Management"
        MainConfig["qu1cksc0pe.conf"]
        ScannerConfig["Analyzer-specific Configs"]
        UtilityConfig["Utility-specific Configs"]
    end
    
    subgraph "Data Resources"
        YaraRules["YARA Rules"]
        HashDB["Malware Hash Database"]
        PatternDB["Pattern Databases"]
        Whitelist["Whitelist Domains"]
    end
    
    Analysis["Analysis Modules"] <--> MainConfig
    Analysis <--> ScannerConfig
    Analysis <--> YaraRules
    Analysis <--> PatternDB
    
    Utilities["Utility Modules"] <--> UtilityConfig
    Utilities <--> HashDB
    Utilities <--> Whitelist
```

The system uses files like `whitelist_domains.txt` to filter out benign findings:

Sources: [Systems/Multiple/whitelist_domains.txt:1-114]()

## Data Flow in Analysis Process

The data flow across the system follows a pattern of file input, analysis, and result output.

```mermaid
flowchart TD
    InputFile["Input File"] -->|File Path| FileAnalysis["File Analysis"]
    
    FileAnalysis -->|Binary Content| StaticAnalysis["Static Analysis"]
    FileAnalysis -->|Process ID| DynamicAnalysis["Dynamic Analysis"]
    
    StaticAnalysis --> FileInfo["File Information"]
    StaticAnalysis --> StringExtraction["String Extraction"]
    StaticAnalysis --> PatternMatching["Pattern Matching"]
    StaticAnalysis --> YARAScanning["YARA Scanning"]
    
    DynamicAnalysis --> ProcessMonitoring["Process Monitoring"]
    DynamicAnalysis --> NetworkTracking["Network Tracking"]
    DynamicAnalysis --> APITracking["API Call Tracking"]
    DynamicAnalysis --> MemoryAnalysis["Memory Analysis"]
    
    FileInfo --> Results["Analysis Results"]
    StringExtraction --> Results
    PatternMatching --> Results
    YARAScanning --> Results
    ProcessMonitoring --> Results
    NetworkTracking --> Results
    APITracking --> Results
    MemoryAnalysis --> Results
    
    Results -->|Console Output| UserInterface["User Interface"]
    Results -->|JSON Format| ReportFile["Report File"]
```

Sources: [qu1cksc0pe.py:234-290](), [Modules/apkAnalyzer.py:614-685](), [Modules/windows_dynamic_analyzer.py:334-460]()

## Module Communication and State Management

Qu1cksc0pe modules communicate primarily through file-based mechanisms and command-line parameters. State is managed through temporary files and reports.

```mermaid
flowchart TD
    Main["qu1cksc0pe.py"] -->|Command Arguments| Analyzer["Analyzer Module"]
    Main -->|Create| TempFiles["Temporary Files"]
    
    Analyzer -->|Read| TempFiles
    Analyzer -->|Create| ReportFiles["Report Files"]
    
    Main -->|Read| ReportFiles
    Main -->|Clean Up| TempFiles
```

The cleanup process removes temporary files at the end of execution:

Sources: [qu1cksc0pe.py:378-385]()

## Interactive Console

The interactive console provides a command-line interface for using Qu1cksc0pe functions without having to specify command-line arguments each time.

```mermaid
flowchart TD
    User([User]) -->|--console| ConsoleModule["console.py"]
    
    ConsoleModule -->|Command Parsing| CommandHandler["Command Handler"]
    
    CommandHandler -->|analyze| AnalyzeCommand["Execute Analyze"]
    CommandHandler -->|hashscan| HashCommand["Execute Hash Scan"]
    CommandHandler -->|resource| ResourceCommand["Execute Resource Analysis"]
    CommandHandler -->|domain| DomainCommand["Execute Domain Extraction"]
    CommandHandler -->|Other Commands| OtherCommands["Execute Other Commands"]
    
    AnalyzeCommand --> Results["Display Results"]
    HashCommand --> Results
    ResourceCommand --> Results
    DomainCommand --> Results
    OtherCommands --> Results
```

Sources: [qu1cksc0pe.py:349-350]()

## Integration with External Tools

Qu1cksc0pe integrates with various external tools to enhance its analysis capabilities.

```mermaid
flowchart LR
    Qu1cksc0pe["Qu1cksc0pe"] -->|API Calls| VirusTotal["VirusTotal API"]
    Qu1cksc0pe -->|Process Instrumentation| Frida["Frida"]
    Qu1cksc0pe -->|Code Decompilation| JADX["JADX Decompiler"]
    Qu1cksc0pe -->|Device Communication| ADB["Android Debug Bridge"]
    Qu1cksc0pe -->|Memory Analysis| PyMem["PyMem"]
```

Sources: [Modules/windows_dynamic_analyzer.py:289-304](), [Modules/android_dynamic_analyzer.py:141-186]()

## Summary

Qu1cksc0pe employs a modular architecture that enables comprehensive static and dynamic analysis of various file types. The core system manages file type detection, dispatch to specialized analyzers, and integration of utility modules to provide a complete malware analysis framework. The system is designed to be cross-platform and extensible, with a consistent pattern for implementing new analyzers and utilities.

Sources: [qu1cksc0pe.py:1-399](), [README.md:1-228]()

---

