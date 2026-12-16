<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/hollows_hunter · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_listener.cpp](etw_listener.cpp)
- [etw_listener.h](etw_listener.h)
- [hh_report.cpp](hh_report.cpp)
- [hh_scanner.cpp](hh_scanner.cpp)
- [main.cpp](main.cpp)
- [util/process_util.h](util/process_util.h)

</details>



This page documents the main architectural components that make up hollows_hunter, how they interact, and their specific responsibilities. The Core Components section covers the internal architecture and design of the system that enables its scanning and malware detection capabilities. For information about installation, see [Installation and Building](#2), and for detailed command line usage, see [Command Line Interface](#4).

## Component Overview

Hollows Hunter's core architecture consists of four primary components that work together to provide comprehensive memory scanning and malware detection capabilities:

```mermaid
flowchart TD
    subgraph "Core Components"
        HHScanner["HHScanner
        (Process Scanner)"]
        ETWListener["ETW Listener
        (Event Monitor)"]
        HHParams["Parameter System"]
        HHReport["Reporting System"]
    end
    
    subgraph "External Libraries"
        PESieve["PE-sieve"]
        KrabsETW["krabsetw"]
    end
    
    subgraph "Execution Flow"
        Main["main()"]
        ScanFunction["deploy_scan()"]
    end
    
    Main --> HHParams
    Main --> ScanFunction
    ScanFunction --> HHScanner
    ScanFunction --> ETWListener
    
    HHScanner --> PESieve
    ETWListener --> KrabsETW
    
    HHScanner --> HHReport
    ETWListener --> HHScanner
    HHParams --> HHScanner
    HHParams --> ETWListener
    HHReport --> HHScanner
```

Sources: [main.cpp:86-114](), [hh_scanner.cpp:335-346](), [etw_listener.cpp:287-440]()

The diagram shows the four core components (HHScanner, ETW Listener, Parameter System, and Reporting System) and their primary interactions. The execution flow begins in the main function, which initializes parameters and starts the scan process.

## Main Scanner (HHScanner)

The HHScanner is the central component responsible for detecting malicious code in process memory. It uses PE-sieve to perform deep memory scanning of processes, identifying various types of tampering such as process hollowing, code injection, and IAT hooking.

```mermaid
flowchart TD
    subgraph "Scanner Workflow"
        ScanInit["scan()"]
        ScanProcesses["scanProcesses()"]
        ScanNextProcess["scanNextProcess()"]
        PESieveScan["PESieve_scan()"]
        SummarizeScan["summarizeScan()"]
    end
    
    subgraph "Process Selection"
        ShouldScan["shouldScanProcess()"]
        ProcessFilters["Process Filters:
        - Time filter
        - Name filter
        - PID filter"]
    end
    
    subgraph "Output Handling"
        ReportGeneration["Report Generation"]
        OutputJSON["JSON Output"]
        OutputText["Text Output"]
        PostActions["Post-Scan Actions:
        - Suspend processes
        - Kill processes"]
    end
    
    ScanInit --> ScanProcesses
    ScanProcesses --> ScanNextProcess
    ScanNextProcess --> ShouldScan
    ShouldScan --> ProcessFilters
    ShouldScan --> PESieveScan
    PESieveScan --> ReportGeneration
    ReportGeneration --> SummarizeScan
    SummarizeScan --> OutputJSON
    SummarizeScan --> OutputText
    SummarizeScan --> PostActions
```

Sources: [hh_scanner.cpp:335-346](), [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333](), [hh_scanner.cpp:362-398]()

The HHScanner's operation is controlled by the `scan()` method, which triggers the scanning process. Key features include:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Process Enumeration | Uses Windows ToolHelp API to enumerate all processes | [hh_scanner.cpp:193-220]() |
| Filtering System | Filters processes based on name, PID, and creation time | [hh_scanner.cpp:271-301]() |
| PE-sieve Integration | Performs deep memory scanning using PE-sieve library | [hh_scanner.cpp:325]() |
| Result Reporting | Generates detailed reports of scan findings | [hh_scanner.cpp:362-398]() |
| Remediation Actions | Optionally suspends or terminates suspicious processes | [hh_scanner.cpp:393-396]() |

The scanner's compatibility with the system architecture is checked via `isScannerCompatibile()`, which ensures that 32-bit versions don't attempt to scan 64-bit processes incompletely.

Sources: [hh_scanner.cpp:131-139]()

## ETW Monitoring System

The ETW (Event Tracing for Windows) Monitoring System enables real-time detection by listening to system events and triggering scans when suspicious activity is detected.

```mermaid
flowchart TD
    subgraph "ETW System"
        ETWStart["ETWstart()"]
        ETWProfile["ETWProfile"]
        ETWSettings["HH_ETWProfile.ini"]
    end
    
    subgraph "Event Providers"
        ProcessProvider["processProvider"]
        ImageLoadProvider["imageLoadProvider"]
        VirtualAllocProvider["virtualAllocProvider"]
        TcpIpProvider["tcpIpProvider"]
        ObjectMgrProvider["objectMgrProvider"]
    end
    
    subgraph "Callbacks"
        ProcessCallback["Process Event Callback"]
        ImageCallback["Image Load Callback"]
        VirtualAllocCallback["VirtualAlloc Callback"]
        TcpIpCallback["TcpIp Callback"]
        ObjectMgrCallback["Object Manager Callback"]
    end
    
    subgraph "Scan Triggering"
        RunHHScan["runHHScan()"]
        RunHHThread["runHHinNewThread()"]
        ScannerInstance["HHScanner"]
    end
    
    ETWSettings --> ETWProfile
    ETWProfile --> ETWStart
    
    ETWStart --> ProcessProvider
    ETWStart --> ImageLoadProvider
    ETWStart --> VirtualAllocProvider
    ETWStart --> TcpIpProvider
    ETWStart --> ObjectMgrProvider
    
    ProcessProvider --> ProcessCallback
    ImageLoadProvider --> ImageCallback
    VirtualAllocProvider --> VirtualAllocCallback
    TcpIpProvider --> TcpIpCallback
    ObjectMgrProvider --> ObjectMgrCallback
    
    ProcessCallback --> RunHHScan
    ImageCallback --> RunHHScan
    VirtualAllocCallback --> RunHHScan
    TcpIpCallback --> RunHHScan
    ObjectMgrCallback --> RunHHScan
    
    RunHHScan --> RunHHThread
    RunHHThread --> ScannerInstance
```

Sources: [etw_listener.cpp:287-440](), [etw_listener.cpp:202-265](), [main.cpp:47-65]()

The ETW Monitoring System is only available in 64-bit builds of hollows_hunter and requires Visual Studio 2015 or later. It monitors several types of system events:

| Event Type | Provider | Purpose | 
|------------|----------|---------|
| Process Events | `processProvider` | Monitor process creation and termination |
| Image Load Events | `imageLoadProvider` | Detect when DLLs and executables are loaded |
| Virtual Memory Allocation | `virtualAllocProvider` | Monitor for executable memory allocations |
| Network Activity | `tcpIpProvider` | Track network connections |
| Object Manager Events | `objectMgrProvider` | Monitor handle operations |

When suspicious events are detected, the `runHHScan()` function is called, which creates a new thread running the hollows_hunter scanner on the process of interest.

Sources: [etw_listener.cpp:228-265](), [etw_listener.cpp:202-225]()

The `ProceesStat` structure tracks processes, maintains a cooldown period to prevent excessive scanning of the same process, and manages scanning threads.

Sources: [etw_listener.cpp:19-61]()

## Parameter System

The Parameter System manages all configuration options for hollows_hunter, ranging from scan targets to output formats and post-scan actions.

```mermaid
flowchart LR
    subgraph "Parameter System"
        HHParams["HHParams Class"]
        ParseParams["parse()"]
        FillStruct["fillStruct()"]
    end
    
    subgraph "Parameter Structures"
        HHArgsStruct["t_hh_params"]
        PESieveParams["pesieve::t_params"]
        GlobalArgs["g_hh_args"]
    end
    
    subgraph "Parameter Groups"
        ScanTargets["Scan Targets:
        - Process names
        - Process IDs"]
        ScanOptions["Scan Options:
        - Time filter
        - Exclusions
        - Recursive scan"]
        PESieveOptions["PE-sieve Options:
        - IAT scanning
        - Memory scanning
        - Hook detection"]
        OutputOptions["Output Options:
        - JSON output
        - Log file
        - Output directory"]
        PostActions["Post-scan Actions:
        - Kill suspicious
        - Suspend suspicious"]
    end
    
    Main["main()"] --> HHParams
    HHParams --> ParseParams
    ParseParams --> FillStruct
    FillStruct --> HHArgsStruct
    FillStruct --> PESieveParams
    HHArgsStruct --> GlobalArgs
    
    HHParams --> ScanTargets
    HHParams --> ScanOptions
    HHParams --> PESieveOptions
    HHParams --> OutputOptions
    HHParams --> PostActions
```

Sources: [main.cpp:28-29](), [main.cpp:88-95]()

The parameter system is initialized in the main function with the following flow:

1. Global parameter structure `g_hh_args` is declared
2. The `HHParams` object is instantiated with the version string
3. Command line arguments are parsed using the `parse()` method
4. The `fillStruct()` method populates the parameter structures

The parameter system supports a variety of options that control hollows_hunter's behavior, organized into logical groups:

| Parameter Group | Purpose | Examples |
|-----------------|---------|----------|
| Scan Targets | Define which processes to scan | Process names, PIDs |
| Scanner Settings | Configure basic scanner behavior | Recursion, time filters |
| Scan Exclusions | Define which processes to ignore | Excluded process names |
| Scan Options | Configure detailed scanning behavior | Hook detection, IAT scanning |
| Dump Options | Control memory dumping behavior | Output directory, format |
| Post-scan Actions | Define actions for suspicious processes | Kill, suspend |
| Output Options | Configure reporting output | JSON format, log file |

Sources: [main.cpp:88-103]()

## Reporting System

The Reporting System aggregates scan results, formats them, and outputs them in various formats.

```mermaid
flowchart TD
    subgraph "Reporting System"
        HHScanReport["HHScanReport Class"]
        AppendReport["appendReport()"]
        ToJSON["toJSON()"]
        ToString["toString()"]
        ReportsToString["reportsToString()"]
        ReportsToJSON["reportsToJSON()"]
    end
    
    subgraph "Report Storage"
        PidToReport["pidToReport"]
        PidToName["pidToName"]
        SuspiciousList["suspicious"]
        FailedList["failed"]
    end
    
    subgraph "Output Processing"
        WriteSummary["summarizeScan()"]
        WriteToLog["writeToLog()"]
        WriteToFile["write_to_file()"]
        PostScanActions["Post-scan Actions"]
    end
    
    PESieveScan["PESieve_scan()"] --> AppendReport
    AppendReport --> PidToReport
    AppendReport --> PidToName
    AppendReport --> SuspiciousList
    AppendReport --> FailedList
    
    HHScanReport --> ToJSON
    HHScanReport --> ToString
    
    ToJSON --> ReportsToJSON
    ToString --> ReportsToString
    
    ToJSON --> WriteSummary
    ToString --> WriteSummary
    
    WriteSummary --> WriteToLog
    WriteSummary --> WriteToFile
    WriteSummary --> PostScanActions
```

Sources: [hh_report.cpp:19-29](), [hh_report.cpp:124-154](), [hh_report.cpp:170-197](), [hh_scanner.cpp:362-398]()

The reporting system is built around the `HHScanReport` class, which collects and aggregates results from individual process scans. Key methods include:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `appendReport()` | Add a new scan result to the report | [hh_report.cpp:19-29]() |
| `toString()` | Format report as text | [hh_report.cpp:170-197]() |
| `toJSON()` | Format report as JSON | [hh_report.cpp:124-154]() |
| `reportsToString()` | Format detailed reports as text | [hh_report.cpp:32-72]() |
| `reportsToJSON()` | Format detailed reports as JSON | [hh_report.cpp:74-122]() |

The reporting system tracks:
- Which processes were scanned
- Process names and PIDs
- Suspicious findings (replaced modules, IAT hooks, etc.)
- Failed scans

Reports can be output to the console, written to a JSON file in the output directory, or appended to a log file. The format of the output is controlled by the parameter system.

Sources: [hh_scanner.cpp:348-360](), [hh_scanner.cpp:362-398]()

## Component Interactions

The core components interact throughout the scanning process, as illustrated in this data flow diagram:

```mermaid
sequenceDiagram
    participant Main
    participant HHParams
    participant HHScanner
    participant PESieve
    participant ETWListener
    participant HHReport
    
    Main->>HHParams: Initialize and parse params
    HHParams->>Main: Return parsed parameters
    
    alt Standard Scanning Mode
        Main->>HHScanner: Create scanner with parameters
        HHScanner->>HHScanner: scan()
        HHScanner->>HHScanner: scanProcesses()
        loop For each process
            HHScanner->>HHScanner: shouldScanProcess()
            HHScanner->>PESieve: PESieve_scan()
            PESieve->>HHScanner: Return scan results
            HHScanner->>HHReport: appendReport()
        end
        HHScanner->>HHReport: summarizeScan()
        HHReport->>HHScanner: Return formatted report
        HHScanner->>Main: Return scan results
    else ETW Monitoring Mode
        Main->>ETWListener: Start ETW monitoring
        ETWListener->>ETWListener: Register event providers
        ETWListener->>ETWListener: Add callbacks
        loop For each event
            ETWListener->>ETWListener: Process event
            alt Event is suspicious
                ETWListener->>ETWListener: runHHScan()
                ETWListener->>HHScanner: Create scanner in new thread
                HHScanner->>PESieve: PESieve_scan()
                PESieve->>HHScanner: Return scan results
                HHScanner->>HHReport: appendReport()
                HHScanner->>HHReport: summarizeScan()
                HHReport->>HHScanner: Return formatted report
            end
        end
    end
```

Sources: [main.cpp:86-114](), [hh_scanner.cpp:335-346](), [etw_listener.cpp:202-225]()

The interaction flow differs depending on the scanning mode:

1. **Standard scanning mode**: The main function creates an HHScanner instance, which enumerates processes, filters them according to parameters, scans each chosen process with PE-sieve, and generates a report.

2. **ETW monitoring mode**: The ETW Listener registers event providers and callbacks. When suspicious events occur, it triggers a scan on the relevant process in a new thread.

Both modes ultimately use the same core scanning mechanism provided by the HHScanner component, but they differ in how processes are selected for scanning.

Sources: [main.cpp:40-84](), [etw_listener.cpp:287-440]()

## Component Lifecycle

The initialization and cleanup sequence for core components follows this pattern:

1. Parameter initialization
   - Global parameter structure initialization
   - Command-line argument parsing
   - Parameter validation

2. Scanner initialization
   - Output directory setup
   - PE-sieve parameters configuration
   - Compatibility check

3. ETW initialization (if in ETW mode)
   - Profile loading from configuration file
   - Event provider registration
   - Callback registration

4. Execution phase
   - Process scanning or event monitoring
   - Report generation
   - Output writing

5. Cleanup phase
   - Thread termination (ETW mode)
   - Parameter structure cleanup
   - Result code return

Sources: [main.cpp:86-114](), [hh_scanner.cpp:123-129](), [etw_listener.cpp:287-440]()

---

