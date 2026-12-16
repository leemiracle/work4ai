<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/hollows_hunter · page 5 Technical Details · fetched 2026-11-16 -->

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_listener.cpp](etw_listener.cpp)
- [etw_listener.h](etw_listener.h)
- [hh_scanner.cpp](hh_scanner.cpp)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)
- [util/process_util.h](util/process_util.h)

</details>



This page provides in-depth technical information about hollows_hunter's internal architecture, memory analysis methods, and detection capabilities. For installation instructions, see [Installation and Building](#2), and for command-line usage, see [Command Line Interface](#4).

## Internal Architecture Overview

hollows_hunter operates through two primary mechanisms: an on-demand scanner (HHScanner) and an optional real-time monitor based on ETW (Event Tracing for Windows). These components work together to detect malicious code injections, process hollowing, and other memory-based attacks.

```mermaid
flowchart TD
    subgraph "Input Sources"
        CLI["Command Line Interface"]
        ETW["ETW Events"]
    end
    
    subgraph "Core Components"
        HHScanner["HHScanner"]
        PEsieve["PE-sieve Library"]
        ETWListener["ETW Listener"]
    end
    
    subgraph "Process Analysis"
        ToolHelp["CreateToolhelp32Snapshot"]
        ProcessFiltering["Process Filtering"]
        MemoryAnalysis["Memory Analysis"]
    end
    
    subgraph "Output"
        ReportGeneration["Report Generation"]
        JSONOutput["JSON Output"]
        TextOutput["Text Output"]
        ProcessDumps["Memory Dumps"]
        Actions["Actions (Kill/Suspend)"]
    end
    
    CLI --> HHScanner
    ETW --> ETWListener
    ETWListener --> HHScanner
    
    HHScanner --> ToolHelp
    ToolHelp --> ProcessFiltering
    ProcessFiltering --> PEsieve
    PEsieve --> MemoryAnalysis
    
    MemoryAnalysis --> ReportGeneration
    ReportGeneration --> JSONOutput
    ReportGeneration --> TextOutput
    ReportGeneration --> ProcessDumps
    ReportGeneration --> Actions
```

Sources: [hh_scanner.cpp:120-346](), [etw_listener.cpp:1-440]()

## Process Scanning Mechanism

The core scanning functionality resides in the `HHScanner` class. When initiated, the scanner performs the following operations:

1. Creates a snapshot of running processes using the Windows ToolHelp API
2. Filters processes based on configured criteria (name, PID, creation time)
3. For each selected process, invokes PE-sieve to analyze its memory
4. Collects results and generates reports
5. Optionally takes action against suspicious processes (suspend/kill)

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant HHScanner as "HHScanner"
    participant ToolHelp as "Windows ToolHelp API"
    participant PEsieve as "PE-sieve Library"
    participant Reports as "Reporting System"
    
    Main->>HHScanner: scan()
    HHScanner->>ToolHelp: CreateToolhelp32Snapshot()
    HHScanner->>ToolHelp: Process32First/Next()
    loop For each process
        HHScanner->>HHScanner: shouldScanProcess()
        alt Process matches criteria
            HHScanner->>PEsieve: PESieve_scan()
            PEsieve-->>HHScanner: t_report
            HHScanner->>Reports: appendReport()
        end
    end
    HHScanner->>Reports: setEndTick()
    HHScanner-->>Main: HHScanReport*
```

Sources: [hh_scanner.cpp:186-227](), [hh_scanner.cpp:271-301](), [hh_scanner.cpp:334-346]()

### Process Selection Algorithm

The scanner employs a sophisticated filtering algorithm to determine which processes should be analyzed:

1. **Time-based filtering**: Optionally skips processes created before a specified time
2. **Name-based filtering**: Can include or exclude processes by name
3. **PID-based filtering**: Can target specific PIDs
4. **Architecture compatibility**: Handles 32-bit vs 64-bit processes appropriately

The filtering logic is implemented in the `shouldScanProcess` method:

```mermaid
flowchart TD
    Start["Process Selection Start"]
    TimeCheck{"Time Filter Enabled?"}
    ProcessTime["Get Process Start Time"]
    TimeCompare{"Process Older Than\nSpecified Time?"}
    NamePidCheck{"Names/PIDs List\nSpecified?"}
    NamePidMatch{"Process Name/PID\nMatches List?"}
    IgnoreCheck{"Ignore List Specified?"}
    IgnoreMatch{"Process Name\nMatches Ignore List?"}
    ScanProcess["Process Selected for Scan"]
    SkipProcess["Process Skipped"]
    
    Start --> TimeCheck
    
    TimeCheck -->|"Yes"| ProcessTime
    TimeCheck -->|"No"| NamePidCheck
    
    ProcessTime --> TimeCompare
    TimeCompare -->|"Yes"| SkipProcess
    TimeCompare -->|"No"| NamePidCheck
    
    NamePidCheck -->|"Yes"| NamePidMatch
    NamePidCheck -->|"No"| IgnoreCheck
    
    NamePidMatch -->|"Yes"| ScanProcess
    NamePidMatch -->|"No"| SkipProcess
    
    IgnoreCheck -->|"Yes"| IgnoreMatch
    IgnoreCheck -->|"No"| ScanProcess
    
    IgnoreMatch -->|"Yes"| SkipProcess
    IgnoreMatch -->|"No"| ScanProcess
```

Sources: [hh_scanner.cpp:271-301](), [util/process_util.h:10-59]()

## ETW-Based Monitoring System

When compiled with ETW support, hollows_hunter can monitor system events in real-time and trigger scans based on suspicious activities. This feature adds a proactive detection capability.

### ETW Providers and Events

The ETW listener monitors these key event providers:

| Provider | Events Monitored | Trigger Condition |
|----------|------------------|-------------------|
| Process Provider | Process creation/termination | New process matching criteria |
| Image Load Provider | DLL/module loading | Delayed load after process creation |
| Virtual Alloc Provider | Memory allocations | Executable memory allocation |
| TcpIp Provider | Network connections | Outbound connection from watched process |
| Object Manager Provider | Handle operations | Handle duplication |

```mermaid
flowchart TD
    subgraph "ETW Configuration"
        ETWProfile["ETW Profile"]
    end
    
    subgraph "Event Sources"
        ProcessEvents["Process Events"]
        ImageLoadEvents["Image Load Events"]
        VirtualAllocEvents["Memory Allocation Events"]
        NetworkEvents["Network Events"]
        ObjectEvents["Object Handle Events"]
    end
    
    subgraph "Event Processing"
        EventFiltering["Event Filtering"]
        CooldownSystem["Cooldown System"]
        ProcessStats["Process Statistics"]
    end
    
    subgraph "Scanning"
        ScanTrigger["Scan Trigger"]
        HHScanner["HHScanner"]
    end
    
    ProcessEvents --> EventFiltering
    ImageLoadEvents --> EventFiltering
    VirtualAllocEvents --> EventFiltering
    NetworkEvents --> EventFiltering
    ObjectEvents --> EventFiltering
    
    ETWProfile --> ProcessEvents
    ETWProfile --> ImageLoadEvents
    ETWProfile --> VirtualAllocEvents
    ETWProfile --> NetworkEvents
    ETWProfile --> ObjectEvents
    
    EventFiltering --> CooldownSystem
    CooldownSystem --> ProcessStats
    ProcessStats --> ScanTrigger
    ScanTrigger --> HHScanner
```

Sources: [etw_listener.cpp:16-65](), [etw_listener.cpp:287-440]()

### Cooldown Mechanism

To prevent excessive scanning, the ETW monitoring system implements a cooldown mechanism that limits how frequently a process can be rescanned:

1. Each process has associated statistics tracking scan times
2. After scanning, a process enters a cooldown period
3. Events for a process in cooldown are acknowledged but don't trigger new scans
4. The cooldown system prevents resource exhaustion from rapidly repeating events

Sources: [etw_listener.cpp:75-111](), [etw_listener.cpp:227-264]()

## PE-sieve Integration

hollows_hunter leverages the PE-sieve library as its core detection engine. PE-sieve performs in-depth memory analysis of running processes to detect modifications.

### Scanning Modes and Parameters

PE-sieve offers multiple scanning modules that can be enabled independently:

| Scanning Module | Function | Default |
|-----------------|----------|---------|
| IAT Scanning | Detects Import Address Table hooks | Disabled |
| Shellcode Detection | Identifies shellcode patterns and statistics | Disabled |
| Memory Mapping | Detects memory mapping mismatches | Enabled |
| .NET Handling | Special handling for .NET processes | None |
| Import Recovery | Reconstructs damaged import tables | None |
| Data Scanning | Analyzes non-executable memory regions | None |
| Obfuscation Detection | Identifies encrypted/obfuscated memory | None |

```mermaid
flowchart LR
    subgraph "hollows_hunter"
        HHScanner["HHScanner"]
        HHParams["Parameter System"]
    end
    
    subgraph "PE-sieve"
        PESieve["PESieve_scan()"]
        
        subgraph "Detection Modules"
            MappingScan["Mapping Scan"]
            HookingScan["Hook Detection"]
            ShellcodeScan["Shellcode Detection"]
            ImportScan["Import Table Analysis"]
            ObfuscationScan["Obfuscation Detection"]
        end
        
        subgraph "Output Options"
            DumpOptions["Memory Dumping"]
            ResultsFiltering["Results Filtering"]
        end
    end
    
    HHScanner --> HHParams
    HHParams --> PESieve
    PESieve --> MappingScan
    PESieve --> HookingScan
    PESieve --> ShellcodeScan
    PESieve --> ImportScan
    PESieve --> ObfuscationScan
    
    MappingScan --> ResultsFiltering
    HookingScan --> ResultsFiltering
    ShellcodeScan --> ResultsFiltering
    ImportScan --> ResultsFiltering
    ObfuscationScan --> ResultsFiltering
    
    ResultsFiltering --> DumpOptions
```

Sources: [params_info/pe_sieve_params_info.cpp:5-236]()

### Parameter Mapping

hollows_hunter translates its command-line arguments into PE-sieve parameters, providing a user-friendly interface to PE-sieve's capabilities:

1. Parameters are organized into logical groups
2. PE-sieve's internal enums are exposed through human-readable options
3. Both basic and advanced options are available

This parameter translation layer enables hollows_hunter to be both user-friendly and powerful.

Sources: [params_info/pe_sieve_params_info.cpp:5-236](), [params_info/pe_sieve_params_info.h:1-23]()

## Detection Methods

hollows_hunter can detect various types of memory-based threats through PE-sieve's detection capabilities:

### Process Hollowing Detection

Process hollowing occurs when a legitimate process is created in a suspended state, its memory is unmapped and replaced with malicious code, then resumed. Detection is based on:

1. Identifying modifications to PE headers in memory
2. Detecting inconsistencies between PE headers and actual memory layout
3. Finding mismatches between on-disk and in-memory module versions

### Shellcode Detection

Two primary methods are used for shellcode detection:

1. **Pattern-based detection**: Identifies known shellcode signatures and code constructs
2. **Statistical analysis**: Analyzes memory regions for characteristics typical of shellcode:
   - High entropy
   - Unusual instruction sequences
   - Suspicious API calls

### Hook Detection

hollows_hunter can identify hooks in a process's memory:

1. **IAT hooks**: Modifications to the Import Address Table
2. **Inline hooks**: Code modifications at the beginning of functions
3. **System module filtering**: Option to reduce false positives by filtering hooks to system modules

```mermaid
flowchart TD
    subgraph "Memory Analysis Techniques"
        HeaderAnalysis["PE Header Analysis"]
        MappingCheck["Memory Mapping Verification"]
        PatternMatching["Shellcode Pattern Matching"]
        StatAnalysis["Statistical Analysis"]
        ImportTableCheck["Import Table Analysis"]
        HookDetection["Hook Detection"]
    end
    
    subgraph "Detection Targets"
        ProcessHollowing["Process Hollowing"]
        CodeInjection["Code Injection"]
        Shellcode["Shellcode"]
        DLLHijacking["DLL Hijacking"]
        ImportTable["Import Table Tampering"]
        APIHooking["API Hooking"]
    end
    
    HeaderAnalysis --> ProcessHollowing
    MappingCheck --> ProcessHollowing
    MappingCheck --> CodeInjection
    
    PatternMatching --> Shellcode
    StatAnalysis --> Shellcode
    StatAnalysis --> CodeInjection
    
    ImportTableCheck --> ImportTable
    ImportTableCheck --> DLLHijacking
    
    HookDetection --> APIHooking
    HookDetection --> CodeInjection
```

Sources: [params_info/pe_sieve_params_info.cpp:123-168](), [params_info/pe_sieve_params_info.cpp:78-91]()

## Memory Analysis Flow

The memory analysis process follows a structured approach:

1. Process enumeration and selection
2. Opening process handle with appropriate access rights
3. Module enumeration within the process
4. Memory region mapping and classification
5. Analysis of suspicious regions
6. Report generation and artifact dumping

```mermaid
sequenceDiagram
    participant Scanner as "HHScanner"
    participant Process as "Target Process"
    participant PESieve as "PE-sieve"
    participant Report as "Report System"
    
    Scanner->>Scanner: scanProcesses()
    loop For Each Process
        Scanner->>Scanner: shouldScanProcess()
        alt Process Should Be Scanned
            Scanner->>Process: OpenProcess()
            Scanner->>PESieve: PESieve_scan()
            
            PESieve->>Process: VirtualQueryEx()
            loop For Each Memory Region
                PESieve->>Process: ReadProcessMemory()
                PESieve->>PESieve: Analyze Memory
            end
            
            PESieve-->>Scanner: t_report
            Scanner->>Report: appendReport()
            
            alt Report Has Suspicious Findings
                Scanner->>Process: Optional: Suspend/Kill
            end
        end
    end
    Scanner->>Report: summarizeScan()
```

Sources: [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333](), [etw_listener.cpp:114-161]()

## Output and Action System

After scanning, hollows_hunter processes the results through these mechanisms:

### Reporting Options

1. **Text output**: Summary of scan results to console
2. **JSON output**: Structured format for programmatic consumption
3. **Log file**: Optional continuous logging to a file
4. **Dump files**: Memory dumps of suspicious processes for further analysis

### Action System

For suspicious processes, hollows_hunter can automatically:

1. **Suspend**: Pause suspicious processes to prevent further damage
2. **Kill**: Terminate suspicious processes immediately

```mermaid
flowchart TD
    subgraph "Scan Results"
        HHScanReport["HHScanReport"]
    end
    
    subgraph "Output Generation"
        TextOutput["Text Output"]
        JSONOutput["JSON Output"]
        LogFile["Log File"]
        DumpFiles["Memory Dumps"]
    end
    
    subgraph "Actions"
        Suspend["Suspend Suspicious"]
        Kill["Kill Suspicious"]
    end
    
    HHScanReport --> TextOutput
    HHScanReport --> JSONOutput
    HHScanReport --> LogFile
    HHScanReport --> DumpFiles
    
    HHScanReport --> Suspend
    HHScanReport --> Kill
```

Sources: [hh_scanner.cpp:347-398](), [util/process_util.h:61-94]()

## Utility Components

The codebase includes several utility components that support the main functionality:

### Process Utilities

Functions for process-related operations:
- Determining if a process is 32-bit or 64-bit
- Getting process paths
- Suspending and killing processes

Sources: [util/process_util.h:8-95]()

### File Utilities

Functions for file management:
- Creating output directories
- Building file paths
- Writing reports to files

Sources: [hh_scanner.cpp:24-79]()

### String and Time Utilities

Support functions for:
- String conversion and formatting
- Time tracking and comparison
- Process creation time lookup

Sources: [hh_scanner.cpp:81-118]()

## Architecture Compatibility

hollows_hunter has specific architectural constraints:

1. 32-bit scanner can only fully scan 32-bit processes
2. 64-bit scanner can scan both 32-bit and 64-bit processes
3. 32-bit processes running under WOW64 are identified
4. ETW monitoring requires Visual Studio 2015 or newer

These constraints are checked at runtime to ensure appropriate operation.

Sources: [hh_scanner.cpp:131-139](), [etw_listener.h:3-5]()

---

