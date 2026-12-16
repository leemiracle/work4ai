# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_res.rc](hh_res.rc)
- [hh_ver_short.h](hh_ver_short.h)
- [hollows_hunter.manifest](hollows_hunter.manifest)
- [main.cpp](main.cpp)
- [util/custom_buffer.h](util/custom_buffer.h)

</details>



Hollows Hunter is a host-based intrusion detection system that scans running processes to detect potentially malicious code and suspicious activities. It specializes in identifying process hollowing and other memory-based code injection techniques commonly used by malware. This document provides a comprehensive overview of the Hollows Hunter system, its architecture, and its primary components.

Sources: [hh_res.rc:19-19](), [hollows_hunter.manifest:4-4]()

## Purpose and Scope

Hollows Hunter aims to detect malicious implants in running processes by scanning process memory for suspicious modifications, hidden code, and signs of tampering. It can be used both as an on-demand scanner and as a continuous monitoring solution using Event Tracing for Windows (ETW). 

For detailed information about installation and building the tool, see [Installation and Building](#2). For in-depth technical information about detection methods, see [Technical Details](#5).

Sources: [main.cpp:67-82](), [hh_res.rc:19-19]()

## High-Level System Architecture

Hollows Hunter is organized around several core components that work together to provide comprehensive memory scanning capabilities.

```mermaid
flowchart TD
    subgraph "Core Components"
        Main["Main Application
        (main.cpp)"]
        Scanner["HHScanner
        (Scanning Engine)"]
        ETW["ETW Listener
        (Real-time Monitoring)"]
        Params["Parameter System
        (Configuration)"]
        Reports["Reporting System
        (Result Handling)"]
    end
    
    subgraph "External Libraries"
        PESieve["PE-sieve
        (PE File Analysis)"]
        ParamKit["paramkit
        (Parameter Handling)"]
        Krabs["krabsetw
        (ETW Processing)"]
    end
    
    Main --> Scanner
    Main --> ETW
    Main --> Params
    
    Scanner --> Reports
    ETW --> Scanner
    
    Scanner --> PESieve
    Params --> ParamKit
    ETW --> Krabs
```

**Diagram: High-Level System Architecture of Hollows Hunter**

Sources: [main.cpp:15-22](), [main.cpp:32-32](), [hh_res.rc:19-19]()

## Core Components and Functionality

### Main Application

The main application serves as the entry point for Hollows Hunter. It initializes the parameter system, processes command-line arguments, and launches either the on-demand scanner or the ETW-based continuous monitoring system.

The main application is defined in [main.cpp]() and supports both single-scan mode and continuous monitoring mode depending on the provided parameters.

Sources: [main.cpp:86-114]()

### HHScanner

HHScanner is the core scanning component responsible for:
- Enumerating running processes
- Filtering processes based on configuration
- Analyzing process memory using PE-sieve
- Generating scan reports
- Taking actions against suspicious processes (optional)

When executed, the scanner examines each process's memory for signs of tampering, unauthorized code injection, or other suspicious modifications.

Sources: [main.cpp:68-81]()

### ETW Monitoring System

The ETW monitoring system provides real-time detection capabilities by listening to Windows system events. This component:
- Monitors process creation/termination
- Tracks memory allocations
- Detects image loading
- Monitors network connections
- Triggers scans when suspicious activities are detected

ETW monitoring is only available in 64-bit builds and on compatible Windows versions.

Sources: [main.cpp:3-9](), [main.cpp:47-65]()

### Parameter System

The parameter system handles command-line arguments and configuration settings. It organizes parameters into logical groups and populates the configuration structures used by both Hollows Hunter and PE-sieve.

Sources: [main.cpp:91-95]()

### Reporting System

The reporting system aggregates scan results, formats them for output, and can generate:
- Text-based console output
- JSON reports
- Process memory dumps for suspicious processes

## Operational Flow

The following diagram illustrates how Hollows Hunter processes and analyzes running applications:

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main Application"
    participant HHParams as "Parameter System"
    participant HHScanner as "Scanner"
    participant PESieve as "PE-sieve"
    participant Report as "Reporting System"
    
    User->>Main: Execute with arguments
    Main->>HHParams: Parse arguments
    HHParams-->>Main: Return configuration
    
    alt ETW Monitoring Mode
        Main->>ETW: Initialize ETW monitoring
        ETW-->>HHScanner: Trigger scan on events
    else Direct Scanning Mode
        Main->>HHScanner: Initialize scanner
        
        loop For each process
            HHScanner->>HHScanner: Apply process filters
            HHScanner->>PESieve: Scan process memory
            PESieve-->>HHScanner: Return scan results
        end
    end
    
    HHScanner->>Report: Generate scan report
    Report-->>User: Display results
    
    alt If suspicious processes found
        HHScanner->>Report: Generate dumps (optional)
        HHScanner->>HHScanner: Take action on processes (optional)
    end
```

**Diagram: Hollows Hunter Operational Flow**

Sources: [main.cpp:40-84](), [main.cpp:86-114]()

## Version Information

Hollows Hunter maintains version information using a standard versioning scheme:

| Component | Current Value |
|-----------|--------------|
| Major Version | 0 |
| Minor Version | 4 |
| Micro Version | 1 |
| Patch Version | 0 |
| Full Version String | 0.4.1 |

Sources: [hh_ver_short.h:3-8]()

## System Requirements

Hollows Hunter operates on Windows systems and has the following dependencies:

- Windows OS (more effective on 64-bit systems)
- For ETW functionality: 64-bit Windows and compiler support
- Various Windows system DLLs (listed in the manifest)

The full ETW functionality is only available in 64-bit builds compiled with Visual Studio 2015 or newer.

Sources: [main.cpp:3-9](), [hollows_hunter.manifest:10-16]()

## Integration with External Libraries

Hollows Hunter relies on several external libraries:

1. **PE-sieve**: Core library for analyzing process memory and detecting suspicious modifications in PE files
2. **paramkit**: Used for parameter handling and command-line parsing
3. **krabsetw**: Library for working with Windows ETW (Event Tracing for Windows)

These libraries are integrated into the main application to provide specialized functionality for memory scanning, configuration management, and event monitoring.

Sources: [main.cpp:17-18](), [main.cpp:32-32]()

## Summary

Hollows Hunter provides a comprehensive solution for detecting potentially malicious code in running processes. Its modular architecture, consisting of scanning, monitoring, and reporting components, allows it to identify various types of memory-based attacks. The system can be used both for on-demand scanning and continuous monitoring, making it a versatile tool for host-based intrusion detection.

For more detailed information about specific components, please refer to the following sections:
- [Core Components](#3) for detailed descriptions of each major component
- [Command Line Interface](#4) for available options and configurations
- [Technical Details](#5) for in-depth explanations of detection methods

---

# Page: Purpose and Features

# Purpose and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_scanner.cpp](hh_scanner.cpp)
- [main.cpp](main.cpp)
- [params_info/params.h](params_info/params.h)

</details>



HollowsHunter is a host-based intrusion detection system designed to scan running processes on Windows systems for signs of malicious activity. It specializes in detecting various types of in-memory implants that often evade traditional antivirus solutions, including process hollowing, shellcodes, hooks, and injected/modified code.

## Core Purpose

The primary purpose of HollowsHunter is to identify memory-resident malware and suspicious code modifications in running processes. As stated in the source code banner:

> "Scans running processes. Recognizes and dumps a variety of in-memory implants: replaced/implanted PEs, shellcodes, hooks, patches, etc."

Sources: [params_info/params.h:420-421]()

## Primary Features

HollowsHunter provides the following key features:

### 1. Memory-Based Threat Detection

HollowsHunter can detect multiple types of memory-based threats:

- **Process Hollowing** - Detecting legitimate processes whose memory has been replaced with malicious code
- **Code Injection** - Finding foreign code injected into process memory
- **Shellcode Detection** - Identifying shellcode using pattern matching or statistical analysis
- **Hook Detection** - Finding inline hooks and IAT hooks
- **Patch Detection** - Locating modifications to legitimate code in memory
- **Thread Analysis** - Scanning thread callstacks for malicious code, including "sleeping beacons"
- **Obfuscation Detection** - Identifying encrypted or obfuscated content

Sources: [params_info/params.h:168-169](), [params_info/params.h:251-256](), [params_info/params.h:262-266](), [params_info/params.h:270-271](), [params_info/params.h:292-297]()

### 2. Targeted or System-Wide Scanning

Users can choose between scanning all processes or focusing on specific targets:

- Scan specific processes by PID
- Scan processes by name
- Scan processes created within a specific timeframe
- Exclude specific processes from scanning

Sources: [params_info/params.h:128-130](), [params_info/params.h:136-138](), [params_info/params.h:152-154](), [params_info/params.h:156-157]()

### 3. Real-time Monitoring

HollowsHunter supports continuous monitoring through:

- Loop-based scanning for repeated checks
- ETW (Event Tracing for Windows) integration for real-time event monitoring
- Configurable monitoring profiles

Sources: [main.cpp:47-65](), [params_info/params.h:171-180]()

### 4. Response Actions

Upon detecting suspicious processes, HollowsHunter can take active measures:

- Suspend suspicious processes
- Terminate (kill) suspicious processes
- Generate detailed reports for further analysis

Sources: [hh_scanner.cpp:392-396](), [params_info/params.h:159-160](), [params_info/params.h:165-166]()

### 5. Comprehensive Reporting

HollowsHunter provides multiple output options:

- Text-based reports with details about detected threats
- JSON-formatted output for automated processing
- Process memory dumps for forensic analysis
- Continuous logging capabilities

Sources: [hh_scanner.cpp:348-359](), [hh_scanner.cpp:362-398](), [params_info/params.h:226-227](), [params_info/params.h:335-336]()

## Feature Architecture

The following diagram illustrates how HollowsHunter's core features are organized and how they work together:

```mermaid
flowchart TD
    subgraph "Input Methods"
        CLI["Command Line Interface"]
        ETW["ETW Event Monitoring"]
        Loop["Continuous Loop Scanning"]
    end

    subgraph "Process Selection"
        ProcessDiscovery["Process Discovery"]
        Filtering["Process Filtering
        - By PID
        - By Name
        - By Creation Time
        - Exclusion Lists"]
    end

    subgraph "Scanning Capabilities"
        PESieve["PE-sieve Scanner"]
        MemoryScans["Memory Analysis
        - Code Integrity
        - Hooks
        - Patches
        - Shellcode
        - Threads"]
    end

    subgraph "Actions & Output"
        ResponseActions["Response Actions
        - Suspend Process
        - Kill Process"]
        Reporting["Reporting System
        - Text Reports
        - JSON Output
        - Process Dumps
        - Logging"]
    end

    CLI --> ProcessDiscovery
    ETW --> ProcessDiscovery
    Loop --> ProcessDiscovery
    
    ProcessDiscovery --> Filtering
    Filtering --> PESieve
    PESieve --> MemoryScans
    
    MemoryScans --> ResponseActions
    MemoryScans --> Reporting
```

Sources: [main.cpp:67-81](), [hh_scanner.cpp:186-227](), [hh_scanner.cpp:335-346]()

## Technical Implementation

The following diagram shows how the core scanning functionality is implemented in the codebase:

```mermaid
flowchart TD
    subgraph "Main Process Flow"
        deploy_scan["deploy_scan()"] --> HHScanner["HHScanner(g_hh_args)"]
        HHScanner --> scan["HHScanner::scan()"]
        scan --> scanProcesses["scanProcesses()"]
        scan --> summarizeScan["summarizeScan()"]
    end

    subgraph "Process Scanning"
        scanProcesses --> CreateToolhelp32Snapshot["CreateToolhelp32Snapshot()"]
        CreateToolhelp32Snapshot --> Process32First["Process32First()"]
        Process32First --> scanNextProcess["scanNextProcess()"]
        scanNextProcess --> Process32Next["Process32Next()"]
    end

    subgraph "Individual Process Analysis"
        scanNextProcess --> shouldScanProcess["shouldScanProcess()"]
        shouldScanProcess --> PESieve_scan["PESieve_scan()"]
        PESieve_scan --> appendReport["appendReport()"]
        appendReport --> printSingleReport["printSingleReport()"]
    end

    subgraph "Result Handling"
        summarizeScan --> toString["HHScanReport::toString()"]
        summarizeScan --> toJSON["HHScanReport::toJSON()"]
        summarizeScan --> writeToLog["writeToLog()"]
        summarizeScan --> suspend_suspicious["suspend_suspicious()"]
        summarizeScan --> kill_suspicious["kill_suspicious()"]
    end
```

Sources: [main.cpp:40-84](), [hh_scanner.cpp:335-346](), [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333](), [hh_scanner.cpp:362-398]()

## Feature Parameter Reference

HollowsHunter provides extensive command-line parameters for configuring its features:

| Feature Category | Key Parameters | Description |
|------------------|----------------|-------------|
| **Scan Targets** | `--pid`, `--pname`, `--ptimes` | Control which processes to scan |
| **Scan Exclusions** | `--pignore`, `--mignore` | Specify processes or modules to exclude |
| **Detection Methods** | `--hooks`, `--shellc`, `--iat`, `--threads`, `--obfusc`, `--data` | Configure what types of threats to look for |
| **Performance Options** | `--refl`, `--cache` | Control scanning performance and thoroughness |
| **Response Actions** | `--suspend`, `--kill` | Actions to take on suspicious processes |
| **Output Options** | `--dir`, `--uniqd`, `--json`, `--log`, `--quiet` | Control how results are reported |
| **Monitoring** | `--loop`, `--etw` | Enable continuous or event-based monitoring |

Sources: [params_info/params.h:117-390]()

## Use Cases

HollowsHunter is particularly valuable in the following scenarios:

1. **Malware Analysis** - Analyzing suspicious processes to identify memory-resident malware
2. **Incident Response** - Investigating potential security breaches on Windows systems
3. **Security Monitoring** - Continuous monitoring of systems for signs of infection
4. **Forensic Analysis** - Capturing memory artifacts for deeper investigation
5. **Process Integrity Verification** - Checking if running processes have been tampered with

The tool bridges the gap between static file scanning (which traditional antivirus products perform) and memory-based threat detection, making it an essential component in a comprehensive security strategy.

---

# Page: Architecture

# Architecture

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



This document provides a high-level overview of the Hollows Hunter's system architecture, component interactions, and core design principles. It focuses on the structural organization of the code and how different components work together to detect malicious code in running processes. For information about specific features, see [Purpose and Features](#1.1), and for external dependencies, see [External Dependencies](#1.3).

## System Overview

Hollows Hunter is a host-based intrusion detection system designed to scan Windows processes for signs of code injection, process hollowing, and other malicious memory modifications. The system operates in two primary modes:

1. **On-demand scanning** - Triggered manually through command line, scanning all or filtered processes
2. **Real-time monitoring** - Using ETW (Event Tracing for Windows) to detect suspicious system events and trigger targeted scans

```mermaid
graph TD
    subgraph "Core Components"
        direction LR
        HHScanner["HHScanner Class"]
        ETWListener["ETW Listener"]
        Params["Parameter System"]
        Reports["Reporting System"]
    end
    
    subgraph "Input Methods"
        direction LR
        CLI["Command Line"]
        Events["ETW Events"]
    end
    
    subgraph "External Libraries"
        direction LR
        PESieve["PE-sieve"]
        Krabs["krabsetw"]
    end
    
    subgraph "Process Operations"
        direction LR
        ProcessDiscovery["Process Discovery"]
        MemoryScanning["Memory Scanning"]
        ResultProcessing["Result Processing"]
        Actions["Process Actions"]
    end
    
    CLI --> Params
    Events --> ETWListener
    
    Params --> HHScanner
    ETWListener --> HHScanner
    
    HHScanner --> ProcessDiscovery
    HHScanner --> MemoryScanning
    HHScanner --> ResultProcessing
    
    ResultProcessing --> Reports
    ResultProcessing --> Actions
    
    MemoryScanning --> PESieve
    ETWListener --> Krabs
```

Sources: [main.cpp:1-114](), [hh_scanner.cpp:1-399](), [etw_listener.cpp:1-442]()

## Core Components

Hollows Hunter consists of four main components that work together to provide its functionality:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| HHScanner | Core scanning engine that identifies and analyzes suspicious processes | hh_scanner.cpp, hh_scanner.h |
| ETW Listener | Real-time monitoring of system events to trigger scans | etw_listener.cpp, etw_listener.h |
| Parameter System | Configuration management for both Hollows Hunter and PE-sieve | main.cpp, hh_params.cpp |
| Reporting System | Aggregation and formatting of scan results | hh_report.cpp, hh_report.h |

### HHScanner

The HHScanner is the central component responsible for discovering running processes, filtering them according to configuration, and scanning them for signs of malicious code.

```mermaid
classDiagram
    class HHScanner {
        -t_hh_params hh_args
        -time_t initTime
        -std::string outDir
        -bool isScannerWow64
        +HHScanner(t_hh_params& _args, time_t _initTime)
        +HHScanReport* scan()
        +static bool isScannerCompatibile()
        +static t_single_scan_status shouldScanProcess()
        +void summarizeScan(HHScanReport* report, filter)
        -size_t scanProcesses(HHScanReport& report)
        -t_single_scan_status scanNextProcess(pid, name, report)
        -void initOutDir(scan_time, pesieve_args)
        -void printSingleReport(report)
        -void printScanRoundStats(found, ignored, not_matched)
    }
```

The scanner uses a combination of Windows APIs and the PE-sieve library to:

1. Enumerate running processes using the ToolHelp32 API
2. Filter processes based on names, PIDs, or creation time
3. Perform deep memory scanning on each selected process
4. Generate and aggregate scan reports
5. Optionally suspend or terminate suspicious processes

Sources: [hh_scanner.cpp:122-399]()

### ETW Monitoring System

The ETW Monitoring System leverages Windows Event Tracing to detect potentially suspicious activities in real-time and trigger targeted scans when appropriate.

```mermaid
flowchart TD
    subgraph "ETW Providers"
        ProcessProvider["ProcessProvider"]
        ImageLoadProvider["ImageLoadProvider"]
        VirtualAllocProvider["VirtualAllocProvider"]
        TcpIpProvider["TcpIpProvider"]
        ObjectMgrProvider["ObjectMgrProvider"]
    end
    
    subgraph "Event Callbacks"
        ProcessCallback["Process Events\nStart/Stop"]
        ImageCallback["Image Load\nEvents"]
        AllocCallback["Memory Allocation\nEvents"]
        NetworkCallback["Network Activity\nEvents"]
        ObjectCallback["Handle Operations\nEvents"]
    end
    
    subgraph "Filtering and Actions"
        ProcessFilter["Process Filtering\nisWatchedPid/isWatchedName"]
        ExecutableCheck["Executable Memory Check\nisAllocationExecutable"]
        CooldownSystem["Cooldown System\nisCooldown/updateCooldown"]
        ScanTrigger["runHHScan"]
    end
    
    ProcessProvider --> ProcessCallback
    ImageLoadProvider --> ImageCallback
    VirtualAllocProvider --> AllocCallback
    TcpIpProvider --> NetworkCallback
    ObjectMgrProvider --> ObjectCallback
    
    ProcessCallback --> ProcessFilter
    ImageCallback --> ProcessFilter
    AllocCallback --> ProcessFilter
    NetworkCallback --> ProcessFilter
    ObjectCallback --> ProcessFilter
    
    ProcessFilter --> ScanTrigger
    AllocCallback --> ExecutableCheck
    ExecutableCheck --> ScanTrigger
    
    ProcessFilter --> CooldownSystem
    CooldownSystem --> ScanTrigger
```

The ETW system monitors for key events that may indicate malicious activity:

1. **Process creation/termination** - To detect new processes or parent-child relationships
2. **Image loading** - To detect delayed loading of suspicious DLLs
3. **Memory allocations** - To detect executable memory regions being created
4. **Network activity** - To detect potential command and control communications
5. **Object handle operations** - To detect process manipulation

Each scan is performed in a separate thread to avoid blocking the ETW monitoring, with a cooldown mechanism to prevent excessive scanning of the same process.

Sources: [etw_listener.cpp:19-442](), [etw_listener.h:1-28]()

### Parameter Management System

The Parameter Management System handles configuration settings for both Hollows Hunter and the underlying PE-sieve scanner.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["Command Line Arguments"]
    end
    
    subgraph "Parameter Processing"
        HHParams["HHParams Class"]
        ParseFunction["parse()"]
        FillStructFunction["fillStruct()"]
    end
    
    subgraph "Configuration Storage"
        GlobalArgs["g_hh_args\nt_hh_params Structure"]
        PESieveArgs["pesieve_args\nt_params Structure"]
    end
    
    subgraph "Scanner Components"
        HHScanner["HHScanner"]
        ETWListener["ETW Listener"]
        PESieve["PE-sieve Library"]
    end
    
    CLI --> HHParams
    HHParams --> ParseFunction
    ParseFunction --> FillStructFunction
    
    FillStructFunction --> GlobalArgs
    GlobalArgs --> PESieveArgs
    
    GlobalArgs --> HHScanner
    GlobalArgs --> ETWListener
    PESieveArgs --> PESieve
```

The parameter system consists of:

1. **Global parameters structure** (`g_hh_args`) - Contains all configuration settings
2. **HHParams class** - Handles parsing of command-line arguments
3. **Parameter grouping** - Organizes options into logical categories
4. **PE-sieve parameters** - A subset of parameters passed to the PE-sieve library

Sources: [main.cpp:28-112]()

### Reporting System

The Reporting System aggregates scan results and formats them for output in various formats.

```mermaid
classDiagram
    class HHScanReport {
        +DWORD startTick
        +DWORD endTick
        +time_t startTime
        +time_t endTime
        +std::vector~DWORD~ suspicious
        +std::vector~DWORD~ failed
        -std::map~DWORD, pesieve::t_report~ pidToReport
        -std::map~DWORD, std::wstring~ pidToName
        +bool appendReport(pesieve::t_report& report, name)
        +size_t countTotal()
        +size_t countReports(filter)
        +time_t getScanTime()
        +void toString(stream, filter)
        +void toJSON(stream, params)
        -size_t reportsToString(stream, filter)
        -size_t reportsToJSON(stream, level, params)
    }
```

The reporting system provides:

1. **Result aggregation** - Collecting results from multiple process scans
2. **Text formatting** - Human-readable output of scan results
3. **JSON formatting** - Machine-readable output for integration with other tools
4. **Log file generation** - Writing results to persistent storage
5. **Summary statistics** - Providing overview of scan findings

Sources: [hh_report.cpp:19-197]()

## Data Flow and Process Lifecycle

This diagram illustrates the complete data flow through the Hollows Hunter system, from initialization to reporting.

```mermaid
sequenceDiagram
    participant User
    participant Main as Main Function
    participant Params as Parameter System
    participant Scanner as HHScanner
    participant ETW as ETW Listener
    participant PEsieve as PE-sieve Library
    participant Report as HHScanReport
    
    User->>Main: Launch with arguments
    Main->>Params: Parse arguments
    
    alt ETW Scan Mode
        Main->>ETW: Initialize ETW providers
        ETW->>ETW: Register event callbacks
        
        loop For each suspicious event
            ETW->>Scanner: Trigger scan of specific PID
            Scanner->>PEsieve: Scan process memory
            PEsieve-->>Scanner: Return scan results
            Scanner->>Report: Append process report
        end
    else Direct Scan Mode
        Main->>Scanner: Initialize scanner
        Scanner->>Scanner: Enumerate processes
        
        loop For each matching process
            Scanner->>Scanner: Filter process
            Scanner->>PEsieve: Scan process memory
            PEsieve-->>Scanner: Return scan results
            Scanner->>Report: Append process report
        end
    end
    
    Scanner->>Report: Generate summary
    Scanner->>User: Display results
    
    alt If suspicious processes found
        Scanner->>Scanner: Perform configured actions
    end
```

Sources: [main.cpp:40-84](), [hh_scanner.cpp:335-398](), [etw_listener.cpp:202-265]()

## Integration with PE-sieve

Hollows Hunter relies heavily on the PE-sieve library for the actual memory scanning functionality. The integration works as follows:

```mermaid
flowchart TD
    subgraph "Hollows Hunter"
        HHScanner["HHScanner"]
        HHParams["Parameter System"]
        HHScanReport["Reporting System"]
    end
    
    subgraph "PE-sieve Library"
        PESieve_scan["PESieve_scan Function"]
        pesieve_t_params["pesieve::t_params"]
        pesieve_t_report["pesieve::t_report"]
    end
    
    HHParams -->|"Configures"| pesieve_t_params
    HHScanner -->|"Calls"| PESieve_scan
    pesieve_t_params -->|"Passed to"| PESieve_scan
    PESieve_scan -->|"Returns"| pesieve_t_report
    pesieve_t_report -->|"Incorporated into"| HHScanReport
```

The key points of integration are:

1. PE-sieve parameters are configured as part of Hollows Hunter's parameter system
2. HHScanner calls `PESieve_scan` for each process that needs scanning
3. PE-sieve results are incorporated into the HHScanReport structure
4. PE-sieve's output directory configuration is managed by Hollows Hunter

Sources: [hh_scanner.cpp:325-333](), [main.cpp:95-103]()

## Architecture Trade-offs and Design Decisions

Several key design decisions shaped Hollows Hunter's architecture:

1. **Separation of scanner and ETW monitoring** - Allows the system to operate in both on-demand and continuous monitoring modes
   
2. **Thread-based scan execution** - ETW events trigger scans in separate threads to prevent blocking the monitoring system
   
3. **Cooldown mechanism** - Prevents excessive scanning of the same process when multiple triggering events occur in rapid succession
   
4. **Process filtering system** - Allows targeting specific processes by name, PID, or creation time to reduce scanning overhead
   
5. **PE-sieve integration** - Leverages an external specialized library rather than implementing memory scanning from scratch

These design choices balance detection capabilities, performance, and system impact.

Sources: [etw_listener.cpp:75-113](), [hh_scanner.cpp:271-301]()

## Platform and Compatibility Considerations

Hollows Hunter implements several checks to ensure compatibility across different Windows environments:

1. **Architecture detection** - Checking for 32-bit vs 64-bit process compatibility
   ```cpp
   #ifndef _WIN64
   if (process_util::is_wow_64(GetCurrentProcess())) {
       return false; // 32-bit scanner on 64-bit OS has limited capabilities
   }
   #endif
   ```

2. **ETW availability** - ETW support is conditional based on platform and compiler
   ```cpp
   #ifndef _WIN64
   #undef USE_ETW //ETW support works only for 64 bit
   #endif //_WIN64
   
   #if (_MSC_VER < 1900)
   #undef USE_ETW //ETW not supported
   #endif
   ```

3. **Process access strategies** - Fallback mechanisms for accessing process information when full access is denied
   ```cpp
   HANDLE hProcess = OpenProcess(PROCESS_QUERY_INFORMATION, FALSE, processID);
   if (!hProcess) {
       hProcess = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, processID);
       if (!hProcess) return false;
   }
   ```

Sources: [main.cpp:3-9](), [hh_scanner.cpp:128-139](), [util/process_util.h:41-59]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This page documents the external libraries and modules that hollows_hunter depends on to provide its functionality. It covers both required and optional dependencies, their purposes, and how they're integrated with the main codebase.

For information about the overall system architecture, see [Architecture](#1.2).

## Overview of Dependencies

Hollows_hunter relies on several external libraries and Windows system components to perform its scanning and monitoring functions.

```mermaid
graph LR
    HollowsHunter["hollows_hunter"]
    
    subgraph "Required Dependencies"
        PESieve["PE-sieve"]
        Paramkit["paramkit"]
        PSAPI["psapi.lib"]
        NTDLL["ntdll.lib"]
    end
    
    subgraph "Optional Dependencies"
        Krabsetw["krabsetw (ETW)"]
    end
    
    HollowsHunter --> PESieve
    HollowsHunter --> Paramkit
    HollowsHunter --> PSAPI
    HollowsHunter --> NTDLL
    HollowsHunter -.-> Krabsetw
```

Sources: [CMakeLists.txt:35-36](), [CMakeLists.txt:114](), [.gitmodules:1-9]()

### Core Dependencies
- **PE-sieve**: Scanning engine for detecting suspicious modifications in processes
- **paramkit**: Parameter handling library
- **Windows API libraries**: psapi.lib and ntdll.lib

### Optional Dependencies
- **krabsetw**: ETW (Event Tracing for Windows) library for real-time monitoring

## PE-sieve Library

PE-sieve is the primary scanning engine used by hollows_hunter to detect process hollowing and other in-memory malicious code. It's maintained by the same author as hollows_hunter and is integrated as a Git submodule.

### Role in hollows_hunter

```mermaid
graph TD
    HHScanner["HHScanner"]
    PESieve["PE-sieve Library"]
    WindowsProcess["Windows Process"]
    ScanReport["Scan Report"]
    
    HHScanner -->|"1. Passes process to scan"| PESieve
    PESieve -->|"2. Accesses memory"| WindowsProcess
    PESieve -->|"3. Analyzes memory contents"| WindowsProcess
    PESieve -->|"4. Returns scan results"| HHScanner
    HHScanner -->|"5. Processes results"| ScanReport
```

Sources: [CMakeLists.txt:35](), [CMakeLists.txt:97-103](), [CMakeLists.txt:105-106](), [CMakeLists.txt:114]()

### Integration Details

PE-sieve can be built either as a static library or a DLL, controlled by CMake options:
- `PESIEVE_AS_DLL`
- `PESIEVE_AS_STATIC_LIB`

The library is included from the path specified in the build system:

```
set (PESIEVE_DIR "${PROJECT_SOURCE_DIR}/${M_PESIEVE}" CACHE PATH "PE-sieve main path")
include_directories ( ${PESIEVE_DIR}/include )
```

The PE-sieve library is added as a subdirectory in the build process and linked with the main hollows_hunter executable:

```
add_subdirectory ( ${PESIEVE_DIR} )
set ( PESIEVE_LIB $<TARGET_FILE:pe-sieve> CACHE PATH "PE-sieve library path" )
```

## paramkit Library

paramkit is a library for handling command-line parameters in a structured way. It's used by hollows_hunter to process and validate all command-line arguments.

### Role in hollows_hunter

```mermaid
graph TD
    CommandLine["Command Line Arguments"]
    Paramkit["paramkit Library"]
    HHParams["HHParams Class"]
    HHScanner["HHScanner"]
    
    CommandLine -->|"1. Raw arguments"| Paramkit
    Paramkit -->|"2. Parsed parameters"| HHParams
    HHParams -->|"3. Validated configuration"| HHScanner
```

Sources: [CMakeLists.txt:36](), [CMakeLists.txt:43-44](), [CMakeLists.txt:108-109](), [CMakeLists.txt:117]()

### Integration Details

paramkit is included as a Git submodule and integrated into the build system:

```
set (PARAMKIT_DIR "${CMAKE_SOURCE_DIR}/${M_PARAMKIT}/${M_PARAMKIT}" CACHE PATH "ParamKit main path" )
include_directories ( ${PARAMKIT_DIR}/include )
```

The library is added as a subdirectory in the build process:

```
add_subdirectory ( ${PARAMKIT_DIR} )
set ( PARAMKIT_LIB $<TARGET_FILE:paramkit> CACHE PATH "ParamKit library path" )
```

hollows_hunter explicitly declares its dependency on paramkit:

```
add_dependencies( ${PROJECT_NAME} ${M_PESIEVE} ${M_PARAMKIT} )
```

## ETW Monitoring with krabsetw

For real-time monitoring, hollows_hunter optionally uses ETW (Event Tracing for Windows) via the krabsetw library. This functionality can be enabled or disabled during build time.

### ETW Integration Architecture

```mermaid
graph TD
    WindowsETW["Windows ETW System"]
    Krabsetw["krabsetw Library"]
    ETWListener["ETW Listener"]
    HHScanner["HHScanner"]
    
    WindowsETW -->|"1. System events"| Krabsetw
    Krabsetw -->|"2. Processed events"| ETWListener
    ETWListener -->|"3. Process creation/modification events"| HHScanner
    HHScanner -->|"4. Scan triggered process"| HHScanner
```

Sources: [CMakeLists.txt:7-11](), [CMakeLists.txt:74-87](), [.gitmodules:7-9]()

### Integration Details

The ETW functionality is optional and controlled by the `USE_ETW` CMake option:

```
option( USE_ETW "Use ETW" ON )

if(USE_ETW)
    add_compile_definitions(USE_ETW)
endif()
```

When enabled, additional source and header files are included in the build:

```
if(USE_ETW)
    set (srcs
        ${srcs}
        etw_listener.cpp
        etw_settings.cpp
    )

    set (hdrs
        ${hdrs}
        etw_listener.h
        etw_settings.h
        krabsetw/krabs/krabs.hpp
    )
endif()
```

## Windows System Libraries

hollows_hunter depends on several Windows-specific libraries to interact with the operating system, particularly for process and memory operations.

### Windows API Integration

```mermaid
graph LR
    HHScanner["HHScanner"]
    
    subgraph "Windows API"
        PSAPI["psapi.lib (Process Status API)"]
        NTDLL["ntdll.lib (Native API)"]
    end
    
    HHScanner -->|"Process enumeration"| PSAPI
    HHScanner -->|"Memory operations"| NTDLL
```

Sources: [CMakeLists.txt:114]()

### Key Dependencies

1. **psapi.lib**: Provides the Process Status API, used for querying information about processes
2. **ntdll.lib**: Native API library, providing low-level access to Windows kernel functions

These libraries are directly linked in the build process:

```
target_link_libraries ( ${PROJECT_NAME} ${M_PESIEVE} ${M_PARAMKIT} "psapi.lib" "ntdll.lib")
```

## Dependency Management

hollows_hunter uses Git submodules to manage its external library dependencies. This ensures that compatible versions of libraries are used during build.

### Dependency Resolution Process

```mermaid
flowchart TD
    CloneRepo["Clone Repository"]
    InitSubmodules["Initialize Submodules"]
    CMakeConfig["CMake Configuration"]
    BuildProcess["Build Process"]
    
    CloneRepo -->|"git clone"| InitSubmodules
    InitSubmodules -->|"git submodule update --init --recursive"| CMakeConfig
    CMakeConfig -->|"cmake .."| BuildProcess
    BuildProcess -->|"cmake --build ."| FinalExecutable["Final Executable"]
```

Sources: [.appveyor.yml:11-13](), [.gitmodules:1-9]()

To initialize the submodules when cloning the repository:

```
git submodule update --init --recursive
```

This command is automatically executed in the Appveyor CI/CD pipeline:

```
install:
  - git submodule update --init --recursive
  - set PATH=C:\Program Files\CMake\bin;%PATH%
```

The build system (CMake) then handles the inclusion and linking of these dependencies.

## Build Configuration Dependencies

The build system uses CMake to configure the project with various options that affect which dependencies are included.

| Option | Default | Purpose |
| --- | --- | --- |
| `USE_ETW` | ON | Enables or disables ETW monitoring functionality |
| `PESIEVE_AS_DLL` | - | Builds PE-sieve as a DLL (if enabled) |
| `PESIEVE_AS_STATIC_LIB` | ON (if DLL disabled) | Builds PE-sieve as a static library |
| `HH_BUILD_TESTING` | ON | Enables testing functionality |

Sources: [CMakeLists.txt:4-7](), [CMakeLists.txt:97-103]()

These options can be configured when running CMake to customize the build according to specific needs.

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This page provides detailed instructions for obtaining, building, and installing hollows_hunter. It covers system requirements, build dependencies, compilation steps, and testing procedures. For information about using the application after installation, please refer to the [Command Line Interface](#4) page.

## System Requirements and Dependencies

hollows_hunter is designed to run on Windows operating systems and requires several dependencies to build successfully.

### Platform Support

- Windows Vista or newer (required by ETW functionality)
- Both 32-bit (x86) and 64-bit (x64) architectures are supported

### Build Requirements

- **CMake** (version 3.0 or newer)
- **C++ Compiler** with C++11 support:
  - Microsoft Visual C++ (recommended)
  - MinGW-w64/GNU GCC (requires additional configuration)
- **Git** (for cloning the repository)

### External Dependencies

hollows_hunter depends on the following external libraries, which are included as submodules:

- **PE-sieve**: Core scanning engine for detecting malicious implants
- **ParamKit**: Parameter handling library
- **krabsetw**: ETW (Event Tracing for Windows) library (when ETW feature is enabled)

Sources: [CMakeLists.txt:35-36]()

## Obtaining the Source Code

To obtain the source code, clone the repository using Git:

```bash
git clone https://github.com/hasherezade/hollows_hunter.git
cd hollows_hunter
git submodule update --init --recursive
```

The last command is crucial as it initializes and updates the submodules (PE-sieve, ParamKit) that hollows_hunter depends on.

Sources: [.appveyor.yml:12]()

## Build Process

hollows_hunter uses CMake to generate build files for your platform. The following diagram illustrates the build process:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Initialize Submodules"]
    B --> C["Configure with CMake"]
    C --> D["Build Project"]
    D --> E["Run Tests (Optional)"]
    E --> F["Install"]

    subgraph "Configuration Options"
        G["HH_BUILD_TESTING (ON/OFF)"]
        H["USE_ETW (ON/OFF)"]
        I["PESIEVE_AS_DLL (ON/OFF)"]
    end

    C --- G
    C --- H
    C --- I
```

Sources: [CMakeLists.txt:4-11](), [CMakeLists.txt:97-103]()

### Build Configuration Options

hollows_hunter provides several build options that can be configured:

| Option | Default | Description |
|--------|---------|-------------|
| `HH_BUILD_TESTING` | ON | Enable or disable building the test suite |
| `USE_ETW` | ON | Enable or disable Event Tracing for Windows functionality |
| `PESIEVE_AS_DLL` | - | Use PE-sieve as a DLL (if unset, PESIEVE_AS_STATIC_LIB is ON) |
| `PESIEVE_AS_STATIC_LIB` | - | Use PE-sieve as a static library (if unset, PESIEVE_AS_DLL is ON) |

Sources: [CMakeLists.txt:4-11](), [CMakeLists.txt:97-103]()

### Building with Visual Studio (Windows)

1. Create a build directory and navigate to it:

```bash
mkdir build
cd build
```

2. Configure the project with CMake for your architecture:

For 64-bit:
```bash
cmake .. -A x64
```

For 32-bit:
```bash
cmake .. -A Win32
```

3. Build the project:

```bash
cmake --build . --config Release
```

Replace `Release` with `Debug` for a debug build.

4. (Optional) Install the project:

```bash
cmake --build . --target install
```

Sources: [.appveyor.yml:28-38]()

### Building with MinGW/GCC (Windows)

hollows_hunter includes special configurations for GNU compilers:

1. Create a build directory and navigate to it:

```bash
mkdir build
cd build
```

2. Configure the project with CMake for MinGW:

```bash
cmake .. -G "MinGW Makefiles"
```

3. Build the project:

```bash
cmake --build .
```

Note that when building with GNU compilers, static linking options are available by enabling the `LINK_STATICALLY` option.

Sources: [CMakeLists.txt:14-32]()

## Project Structure and Build Components

The following diagram shows the main components and their relationships in the build system:

```mermaid
flowchart TD
    subgraph "Source Files"
        MainSrc["Main Source Files
        - main.cpp
        - hh_scanner.cpp
        - hh_params.cpp
        - hh_report.cpp"]
        
        Utilities["Utility Modules
        - term_util.cpp
        - suspend.cpp
        - process_privilege.cpp
        - time_util.cpp
        - strings_util.cpp"]
        
        ETWFiles["ETW Components
        - etw_listener.cpp
        - etw_settings.cpp"]
        
        Resources["Resource Files
        - hh_res.rc
        - hollows_hunter.manifest"]
    end
    
    subgraph "Dependencies"
        PESieve["PE-sieve Library"]
        ParamKit["ParamKit Library"]
        KrabsETW["krabsetw (ETW Library)"]
    end
    
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        BuildOptions["Build Options"]
        Testing["Test Suite"]
    end
    
    MainSrc --> CMake
    Utilities --> CMake
    ETWFiles --> CMake
    Resources --> CMake
    
    CMake --> BuildOptions
    CMake --> Testing
    
    CMake --> PESieve
    CMake --> ParamKit
    ETWFiles --> KrabsETW
```

Sources: [CMakeLists.txt:46-94]()

## Testing

hollows_hunter includes a comprehensive test suite, which is enabled by default with the `HH_BUILD_TESTING` option. The test suite uses CTest and includes several tests to verify functionality:

1. **Basic Run Test** - Verifies that the application runs and displays help
2. **False Positives Test** - Checks that the scanner doesn't report false positives in a clean environment
3. **Caching Test** - Tests the caching functionality
4. **IAT Scan Test** - Tests Import Address Table scanning
5. **Hooks Scan Test** - Tests hooks detection
6. **Threads Scan Test** - Tests thread scanning functionality
7. **Code Pattern Scan Test** - Tests code pattern scanning without dumping

Running tests:

```bash
cd build
ctest -V
```

The `-V` flag provides verbose output showing all test details.

```mermaid
flowchart LR
    subgraph "Test Suite Structure"
        TestRuns["TestRuns
        Basic application running"]
        
        TestFalsePositives["TestFalsePositives
        Clean environment scan"]
        
        TestCaching["TestCaching
        Scanner caching feature"]
        
        TestIatScan["TestIatScan
        Import Address Table scanning"]
        
        TestHooksScan["TestHooksScan
        Hooks detection"]
        
        TestThreadsScan["TestThreadsScan
        Thread scanning"]
        
        TestCodeScan["TestCodeScanNoDump
        Code pattern scanning"]
    end
    
    CTest["CTest Runner"] --> TestRuns
    CTest --> TestFalsePositives
    CTest --> TestCaching
    CTest --> TestIatScan
    CTest --> TestHooksScan
    CTest --> TestThreadsScan
    CTest --> TestCodeScan
```

Sources: [CMakeLists.txt:129-159](), [.appveyor.yml:49]()

## Continuous Integration

hollows_hunter uses AppVeyor for continuous integration, which automatically builds and tests the project for different configurations.

### AppVeyor Build Matrix

The CI builds include:
- Both Release and Debug configurations
- Both x64 and x86 architectures
- Tests run with CTest after each build

The build artifacts (compiled binaries) are saved for each build.

Sources: [.appveyor.yml:1-59]()

## Documentation Generation

Documentation for hollows_hunter is generated using Doxygen and published to GitHub Pages automatically when changes are pushed to the master branch. This process is handled by GitHub Actions.

Sources: [.github/workflows/main.yml:1-39]()

## Troubleshooting Build Issues

If you encounter issues during the build process, consider the following:

1. **Missing Submodules**: Ensure you've initialized submodules with `git submodule update --init --recursive`
2. **CMake Version**: Make sure you're using CMake 3.0 or newer
3. **Compiler Compatibility**: Verify your compiler supports the required C++ features
4. **Build Directory**: Always build in a separate directory, not in the source directory

If building with MinGW/GCC, note the special configuration and linking options for this compiler family in the CMakeLists.txt file.

---

# Page: Requirements

# Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This page outlines the system requirements and dependencies necessary to build HollowsHunter from source. For step-by-step build instructions, see [Build Instructions](#2.2).

## System Requirements

### Operating System
- **Windows Vista or newer** (minimum requirement _WIN32_WINNT=0x0600)
- Both 32-bit (x86) and 64-bit (x64) Windows versions are supported

### Hardware Requirements
- No specific hardware requirements beyond what is needed to run the supported Windows versions
- Both x86 and x64 architectures are supported

Sources: [CMakeLists.txt:22-23]()

## Build Environment

### Required Tools
- **CMake** version 3.0 or later
- One of the supported compilers:
  - **Microsoft Visual C++** (recommended, tested with Visual Studio 2019)
  - **GNU C++ Compiler** (MinGW)

```mermaid
graph TD
    buildenv["Build Environment"]
    cmake["CMake 3.0+"]
    compiler["Compiler"]
    msvc["Microsoft Visual C++"]
    gnu["GNU C++ (MinGW)"]
    
    buildenv --> cmake
    buildenv --> compiler
    compiler --> msvc
    compiler --> gnu
```

Sources: [CMakeLists.txt:1](), [.appveyor.yml:2-3]()

## External Dependencies

HollowsHunter relies on several external libraries that are included as Git submodules:

### Core Dependencies
- **PE-sieve** - Main scanning engine for analyzing process memory
- **ParamKit** - Command-line parameter handling library
- **Windows SDK** - For access to Windows API functions

### Optional Dependencies
- **krabsetw** - For ETW (Event Tracing for Windows) functionality, only required if USE_ETW is enabled

```mermaid
graph TD
    hollows_hunter["hollows_hunter (main.cpp)"]
    scanner["HHScanner (hh_scanner.cpp)"]
    params["HHParams (hh_params.cpp)"]
    etw["ETW Listener (etw_listener.cpp)"]
    
    hollows_hunter --> scanner
    hollows_hunter --> params
    hollows_hunter --> etw
    
    scanner --> pe_sieve["PE-sieve Library"]
    params --> paramkit["ParamKit Library"]
    etw --> krabsetw["krabsetw Library"]
    
    hollows_hunter --> system_libs["System Libraries"]
    system_libs --> psapi["PSAPI.lib"]
    system_libs --> ntdll["NTDLL.lib"]
```

Sources: [CMakeLists.txt:35-36](), [CMakeLists.txt:39-44](), [.gitmodules:1-9]()

### System Libraries
- **psapi.lib** - Process Status API, used for process information retrieval
- **ntdll.lib** - NT Layer DLL, used for accessing advanced Windows APIs

Sources: [CMakeLists.txt:114]()

## Repository Structure

HollowsHunter includes the required dependencies as Git submodules. When cloning the repository, you need to initialize these submodules to build the project successfully.

| Submodule | Path | Repository URL |
|-----------|------|----------------|
| PE-sieve | pe-sieve | https://github.com/hasherezade/pe-sieve.git |
| ParamKit | paramkit | https://github.com/hasherezade/paramkit |
| krabsetw | krabsetw | https://github.com/microsoft/krabsetw.git |

Sources: [.gitmodules:1-9]()

## Build Options

The following CMake options control the build configuration of HollowsHunter:

```mermaid
graph LR
    cmake_options["CMake Options"]
    
    cmake_options --> hh_build_testing["HH_BUILD_TESTING"]
    cmake_options --> use_etw["USE_ETW"]
    cmake_options --> pesieve_as_dll["PESIEVE_AS_DLL"]
    cmake_options --> pesieve_as_static["PESIEVE_AS_STATIC_LIB"]
    cmake_options --> link_statically["LINK_STATICALLY"]
    
    hh_build_testing --> test_suite["Test Suite"]
    use_etw --> etw_components["ETW Components"]
```

### Core Build Options
- **HH_BUILD_TESTING** (Default: ON) - Enables building and running tests
- **USE_ETW** (Default: ON) - Enables ETW monitoring functionality

### PE-sieve Build Options
- **PESIEVE_AS_DLL** - Build PE-sieve as a DLL
- **PESIEVE_AS_STATIC_LIB** - Build PE-sieve as a static library
- **PECONV_LIB_INSTALL** (Default: OFF) - Install PE-sieve libraries

### GNU Compiler Options
- **LINK_STATICALLY** - Enable static linking when using GNU compiler
  - When enabled, adds `-static -static-libgcc -static-libstdc++` link options

Sources: [CMakeLists.txt:4-7](), [CMakeLists.txt:97-103](), [CMakeLists.txt:14-31]()

## Continuous Integration

HollowsHunter uses AppVeyor for continuous integration with the following build matrix:

- **Operating System**: Visual Studio 2019
- **Configurations**: Debug, Release
- **Architectures**: x86, x64

The CI system runs a series of tests to verify the functionality of the built executable:

1. Basic run test
2. False positives test in a clean environment
3. Tests with caching
4. Tests for IAT scanning
5. Tests for hooks scanning
6. Tests for threads scanning
7. Tests for code pattern scanning

Sources: [.appveyor.yml:1-54](), [CMakeLists.txt:128-159]()

## Unicode Support

HollowsHunter is built with Unicode support enabled by default.

Sources: [CMakeLists.txt:118-119]()

---

# Page: Build Instructions

# Build Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [hh_res.rc](hh_res.rc)
- [hollows_hunter.manifest](hollows_hunter.manifest)
- [logo/logo.png](logo/logo.png)
- [resources.h](resources.h)
- [resources.rc](resources.rc)

</details>



This page provides step-by-step instructions for building the Hollows Hunter project from source code. Hollows Hunter uses CMake as its build system and relies on several external dependencies that are included as git submodules. For information about system requirements before building, see [Requirements](#2.1).

## Getting the Source Code

To build Hollows Hunter, you first need to clone the repository with all its submodules.

```bash
git clone https://github.com/hasherezade/hollows_hunter.git
cd hollows_hunter
git submodule update --init --recursive
```

The recursive submodule initialization is crucial as Hollows Hunter depends on PE-sieve and paramkit libraries which are included as submodules.

Sources: [.appveyor.yml:11-12]()

## Build Process Overview

Before diving into specific build instructions, it's helpful to understand the overall build process:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Initialize Submodules"]
    B --> C["Configure Build System"]
    C --> D["Build Project"]
    D --> E["Run Tests (Optional)"]
    D --> F["Install (Optional)"]
    
    subgraph "Submodules"
        G["pe-sieve"]
        H["paramkit"]
    end
    
    B --> G
    B --> H
    G --> D
    H --> D
```

Sources: [CMakeLists.txt:34-43](), [.appveyor.yml:11-12]()

## Build Configuration Options

Hollows Hunter provides several build configuration options that can be adjusted through CMake:

| Option | Description | Default | CMake Flag |
|--------|-------------|---------|------------|
| Testing | Enable test suite | ON | `-DHH_BUILD_TESTING=ON/OFF` |
| ETW Support | Build with Event Tracing for Windows | ON | `-DUSE_ETW=ON/OFF` |
| Static Linking | Static linking for GNU compilers | OFF | `-DLINK_STATICALLY=ON/OFF` |

Sources: [CMakeLists.txt:4-11](), [CMakeLists.txt:14-31]()

## Building on Windows with Visual Studio

### Using Command Line

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure the build system with CMake:
   - For 64-bit build:
     ```bash
     cmake .. -A x64
     ```
   - For 32-bit build:
     ```bash
     cmake .. -A Win32
     ```

3. Build the project:
   ```bash
   cmake --build . --config Release
   ```

   For a debug build, use `--config Debug` instead.

4. Install (optional):
   ```bash
   cmake --build . --config Release --target install
   ```

Sources: [.appveyor.yml:28-38]()

### Using Visual Studio IDE

1. Open Visual Studio
2. Select "Open a local folder" and navigate to the cloned hollows_hunter repository
3. Visual Studio should detect the CMakeLists.txt and configure the project
4. Select the desired configuration (Debug/Release) and architecture (x64/x86)
5. Build the solution

## Building with MinGW/GCC

For GNU-based compilers, the process is similar:

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure with MinGW:
   ```bash
   cmake .. -G "MinGW Makefiles"
   ```

3. Build:
   ```bash
   cmake --build .
   ```

Sources: [CMakeLists.txt:14-31]()

## Build System Architecture

The following diagram illustrates the architecture of the Hollows Hunter build system:

```mermaid
flowchart TD
    subgraph "CMake Build System"
        CMakeConfig["CMakeLists.txt"]
        BuildOptions["Build Options
        - HH_BUILD_TESTING
        - USE_ETW
        - LINK_STATICALLY"]
        TestConfig["Test Configuration"]
    end
    
    subgraph "External Dependencies"
        PESieve["pe-sieve
        (Memory Scanner)"]
        ParamKit["paramkit
        (Parameter Handler)"]
    end
    
    subgraph "Source Files"
        MainSrc["Main Source Files"]
        UtilSrc["Utility Sources"]
        ETWSrc["ETW Sources (optional)"]
        ResourceFiles["Resource Files"]
    end
    
    subgraph "Build Products"
        HollowsHunter["hollows_hunter.exe"]
        TestSuite["Test Suite"]
    end
    
    CMakeConfig --> BuildOptions
    CMakeConfig --> TestConfig
    
    CMakeConfig --> PESieve
    CMakeConfig --> ParamKit
    
    CMakeConfig --> MainSrc
    CMakeConfig --> UtilSrc
    BuildOptions --> ETWSrc
    CMakeConfig --> ResourceFiles
    
    MainSrc --> HollowsHunter
    UtilSrc --> HollowsHunter
    ETWSrc --> HollowsHunter
    ResourceFiles --> HollowsHunter
    PESieve --> HollowsHunter
    ParamKit --> HollowsHunter
    
    TestConfig --> TestSuite
    HollowsHunter --> TestSuite
```

Sources: [CMakeLists.txt:46-71](), [CMakeLists.txt:74-87](), [CMakeLists.txt:89-94]()

## Testing the Build

Hollows Hunter includes a test suite that can verify the correct functioning of the build. Tests are enabled by default and can be run after building:

```bash
ctest -V
```

The test suite includes:
1. Basic execution test
2. False positives test in clean environment
3. Scanning with caching
4. IAT scanning
5. Hooks scanning
6. Threads scanning
7. Code pattern scanning

Sources: [CMakeLists.txt:129-159](), [.appveyor.yml:48-49]()

## Continuous Integration

Hollows Hunter uses AppVeyor for continuous integration. The CI pipeline:

1. Builds the project for multiple configurations:
   - x86 and x64 architectures
   - Debug and Release configurations
2. Runs the test suite
3. Produces artifacts for each build combination

This ensures that all changes to the codebase maintain compatibility across different platforms and configurations.

Sources: [.appveyor.yml:1-27](), [.appveyor.yml:48-57]()

## Troubleshooting Common Build Issues

### Missing Submodules
If you encounter errors about missing files in the pe-sieve or paramkit directories, ensure you've properly initialized submodules using `git submodule update --init --recursive`.

### CMake Configuration Issues
For Visual Studio users, make sure you're using the correct generator (e.g., `-A x64` for 64-bit builds).

### Build Failures with ETW
If you encounter issues related to the ETW functionality, try building without it using `-DUSE_ETW=OFF`.

### Error Finding Windows SDKs
Ensure you have the necessary Windows SDK installed for your Visual Studio version.

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)
- [logo/logo2_128.png](logo/logo2_128.png)

</details>



This page describes the continuous integration, continuous delivery, and testing infrastructure used in the hollows_hunter project. It covers how automated testing is set up, how the CI/CD pipeline works, and how to run tests locally. For information about building the project manually, see [Build Instructions](#2.2).

## CI/CD Infrastructure

Hollows_hunter uses AppVeyor for continuous integration and automated testing. The project also employs GitHub Actions for automated documentation generation.

### AppVeyor Pipeline

The AppVeyor CI/CD pipeline automatically builds and tests the project whenever changes are pushed to the master branch.

```mermaid
flowchart TD
    subgraph "AppVeyor CI/CD Pipeline"
        A["Code Push to Master"] --> B["Checkout Repository"]
        B --> C["Initialize Submodules"]
        C --> D["Configure Build Environment"]
        
        D --> E1["Build Matrix: x64 Debug"]
        D --> E2["Build Matrix: x64 Release"]
        D --> E3["Build Matrix: x86 Debug"]
        D --> E4["Build Matrix: x86 Release"]
        
        E1 --> F["Run CMake Build"]
        E2 --> F
        E3 --> F
        E4 --> F
        
        F --> G["Install to Target Directory"]
        G --> H["Run Tests (CTest)"]
        H --> I["Generate Artifacts"]
    end
```

Sources: [.appveyor.yml:1-58]()

### CI Pipeline Configuration

The AppVeyor CI configuration creates a build matrix that tests the application across different architectures (x86 and x64) and build types (Debug and Release). This ensures that hollows_hunter works correctly in various environments.

| Configuration Parameter | Values |
|------------------------|--------|
| Operating System | Visual Studio 2019 |
| Platform | x64 |
| Build Configurations | Debug, Release |
| Architecture Matrix | x86, x64 |
| Branch Restriction | master only |

Sources: [.appveyor.yml:1-27]()

### Build Process

The build process within the CI pipeline follows these steps:

1. Create a build directory
2. Configure CMake based on the target architecture
3. Set installation directory to a subfolder named after the commit
4. Build using the specified configuration (Debug/Release)
5. Install the built binaries to the target directory

```mermaid
flowchart LR
    subgraph "Build Process"
        A["Create Build Directory"] --> B["Configure CMake"]
        B --> C["Set Installation Path"]
        C --> D["Build with CMake"]
        D --> E["Install to Target"]
    end
```

Sources: [.appveyor.yml:28-38]()

## Automated Testing

Hollows_hunter includes a comprehensive test suite that verifies different aspects of the application. These tests are configured in the CMakeLists.txt file and run automatically as part of the CI pipeline.

### Test Configuration

The test configuration is controlled by the `HH_BUILD_TESTING` CMake option, which is enabled by default. When this option is enabled, CTest is configured to run a series of tests on the built application.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        A["CMake Option: HH_BUILD_TESTING"] --> B["Enable Testing"]
        B --> C["Configure Test Cases"]
        C --> D1["Basic Run Test"]
        C --> D2["False Positives Test"]
        C --> D3["Caching Test"]
        C --> D4["IAT Scan Test"]
        C --> D5["Hooks Scan Test"]
        C --> D6["Threads Scan Test"]
        C --> D7["Code Patterns Test"]
        
        D1 --> E["CTest Execution"]
        D2 --> E
        D3 --> E
        D4 --> E
        D5 --> E
        D6 --> E
        D7 --> E
    end
```

Sources: [CMakeLists.txt:128-159]()

### Test Cases

The project includes seven test cases that verify different functionalities of hollows_hunter:

| Test Name | Command | Purpose | Success Criteria |
|-----------|---------|---------|------------------|
| TestRuns | `hollows_hunter -?` | Verifies that the application runs | Output contains "HollowsHunter" |
| TestFalsePositives | `hollows_hunter -json -dir scan_out` | Tests for false positives in a clean environment | "suspicious_count" : 0 |
| TestCaching | `hollows_hunter -json -dir scan_out -cache E` | Tests scan with caching | "suspicious_count" : 0 |
| TestIatScan | `hollows_hunter -json -dir scan_out -cache E -iat 1` | Tests Import Address Table scanning | "suspicious_count" present |
| TestHooksScan | `hollows_hunter -json -dir scan_out -cache E -hooks` | Tests hooks scanning | "suspicious_count" present |
| TestThreadsScan | `hollows_hunter -json -dir scan_out -cache E -threads` | Tests threads scanning | "suspicious_count" present |
| TestCodeScanNoDump | `hollows_hunter -json -dir scan_out -cache E -shellc P -ofilter 2` | Tests code pattern scanning without dumping | "suspicious_count" present |

Sources: [CMakeLists.txt:133-158]()

### Running Tests Locally

To run the tests locally, you can use the CTest command after building the project:

1. Build the project with CMake
2. Run tests using CTest

```
cd build
ctest -V
```

The `-V` flag provides verbose output, showing the details of each test execution. 

In the CI pipeline, tests are executed with the following command:

```
ctest -V
```

Sources: [.appveyor.yml:49]()

## Documentation CI

In addition to the AppVeyor CI pipeline, hollows_hunter uses GitHub Actions to automatically generate and publish documentation.

```mermaid
flowchart TD
    subgraph "GitHub Actions Documentation CI"
        A["Code Push to Master"] --> B["Checkout Repository"]
        B --> C["Run Doxygen"]
        C --> D["Generate HTML Documentation"]
        D --> E["Deploy to GitHub Pages"]
    end
```

The documentation CI performs these steps:
1. Checks out the repository when changes are pushed to master
2. Runs Doxygen to generate documentation from source code comments
3. Deploys the generated HTML to GitHub Pages for public access

Sources: [.github/workflows/main.yml:1-39]()

## Artifact Generation

After a successful build and test process, AppVeyor generates artifacts that can be downloaded. These artifacts include the built binaries for different configurations.

The artifact name is generated using the pattern: `$(APPVEYOR_PROJECT_NAME)-$(APPVEYOR_REPO_COMMIT)-$(CONFIGURATION)`

For example: `hollows_hunter-a1b2c3d-Release`

Sources: [.appveyor.yml:22-23](), [.appveyor.yml:40-52]()

## Integration with PE-sieve

Hollows_hunter integrates tightly with the PE-sieve library, which is included as a submodule. The CI/CD process ensures that this integration is tested properly:

1. The submodule is initialized as part of the CI setup
2. PE-sieve is built as part of the hollows_hunter build process
3. Tests validate that hollows_hunter correctly uses PE-sieve functionality

This integration is critical since PE-sieve provides the core scanning capabilities that hollows_hunter leverages for malware detection.

Sources: [CMakeLists.txt:35-40](), [CMakeLists.txt:97-106]()

---

# Page: Core Components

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

# Page: Main Scanner (HHScanner)

# Main Scanner (HHScanner)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_scanner.cpp](hh_scanner.cpp)
- [hh_scanner.h](hh_scanner.h)
- [main.cpp](main.cpp)

</details>



The Main Scanner (HHScanner) is the core component of hollows_hunter responsible for orchestrating the scanning of processes for potential malware or suspicious code. It enumerates running processes, filters them based on configurable criteria, performs scans using PE-sieve, and processes the results. For information about ETW-based scanning, see [ETW Monitoring System](#3.2).

## Overview

HHScanner is the primary scanning engine that coordinates the detection of potentially malicious processes. It serves as an intermediary between the main application logic and the PE-sieve scanning library, handling process enumeration, filtering, scanning, and result processing.

```mermaid
flowchart TD
    subgraph "HHScanner Component"
        direction LR
        Scanner["HHScanner Class"]
        Filtering["Process Filtering"]
        PESieveIntegration["PE-sieve Integration"]
        ReportGen["Report Generation"]
    end
    
    subgraph "External Components"
        ProcessAPI["Windows Process API"]
        PESieve["PE-sieve Library"]
        HHReport["HHScanReport"]
    end
    
    Main["Main Application"] --> Scanner
    Scanner --> Filtering
    Filtering --> ProcessAPI
    Scanner --> PESieveIntegration
    PESieveIntegration --> PESieve
    Scanner --> ReportGen
    ReportGen --> HHReport
```

Sources: [hh_scanner.h:24-50](), [hh_scanner.cpp:122-129](), [main.cpp:67-77]()

## Class Architecture

The HHScanner class provides methods for process scanning, report generation, and handling suspicious processes.

### Key Methods

| Method | Purpose |
|--------|---------|
| `scan()` | Main method that initiates and orchestrates the scanning process |
| `scanProcesses()` | Enumerates all running processes and filters them for scanning |
| `scanNextProcess()` | Scans an individual process using PE-sieve |
| `shouldScanProcess()` | Determines if a process should be scanned based on filtering criteria |
| `summarizeScan()` | Generates reports and executes actions on suspicious processes |
| `writeToLog()` | Writes scan results to a log file |
| `isScannerCompatibile()` | Checks if the scanner is compatible with the system architecture |

Sources: [hh_scanner.h:27-34](), [hh_scanner.cpp:131-398]()

## Scanning Process Flow

The scanning process follows a clear sequence from initialization to result reporting:

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant HHScanner as "HHScanner"
    participant WinAPI as "Windows Process API"
    participant PESieve as "PE-sieve"
    participant Report as "HHScanReport"
    
    Main->>HHScanner: Initialize(hh_args)
    Main->>HHScanner: scan()
    
    HHScanner->>HHScanner: initOutDir()
    HHScanner->>Report: Create new report
    HHScanner->>HHScanner: scanProcesses()
    
    HHScanner->>WinAPI: CreateToolhelp32Snapshot()
    WinAPI-->>HHScanner: Process snapshot
    
    loop For each process
        HHScanner->>HHScanner: shouldScanProcess()
        alt Process matches criteria
            HHScanner->>HHScanner: scanNextProcess()
            HHScanner->>PESieve: PESieve_scan()
            PESieve-->>HHScanner: Scan results
            HHScanner->>Report: appendReport()
        end
    end
    
    HHScanner->>Report: setEndTick()
    HHScanner-->>Main: Return report
    
    Main->>HHScanner: summarizeScan(report)
    HHScanner->>Report: Generate summary
    
    opt If suspend_suspicious enabled
        HHScanner->>WinAPI: Suspend suspicious processes
    end
    
    opt If kill_suspicious enabled
        HHScanner->>WinAPI: Terminate suspicious processes
    end
```

Sources: [hh_scanner.cpp:335-346](), [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333]()

## Process Selection and Filtering

HHScanner employs a sophisticated process filtering mechanism to determine which processes should be scanned:

```mermaid
flowchart TD
    Process["Process Entry"] --> TimeFilter["Time-based Filter"]
    
    TimeFilter --> |"Process too old"| Skip["Skip Process"]
    TimeFilter --> |"Meets time criteria"| NamePIDFilter["Name/PID Filter"]
    
    NamePIDFilter --> |"No filters specified"| IgnoredFilter["Ignored Names Filter"]
    NamePIDFilter --> |"Name/PID not in list"| Skip
    NamePIDFilter --> |"Name/PID in list"| Scan["Scan Process"]
    
    IgnoredFilter --> |"Name in ignored list"| Skip
    IgnoredFilter --> |"Name not in ignored list"| Scan
```

The filtering logic is implemented in the `shouldScanProcess()` method and operates based on these criteria:

1. **Time-based filtering**: Processes created before a specified time can be excluded
2. **Name/PID inclusion**: Only processes matching specified names or PIDs are scanned
3. **Name exclusion**: Processes matching names in the ignored list are skipped

The filtering status is represented by the `t_single_scan_status` enum:

| Status | Meaning |
|--------|---------|
| `SSCAN_ERROR0`, `SSCAN_ERROR1` | Error encountered during scanning |
| `SSCAN_NOT_MATCH` | Process does not match filtering criteria |
| `SSCAN_IGNORED` | Process is in the ignored list |
| `SSCAN_SUCCESS` | Process was successfully scanned |
| `SSCAN_READY` | Process is ready to be scanned |

Sources: [hh_scanner.h:15-22](), [hh_scanner.cpp:271-301](), [hh_scanner.cpp:81-118]()

## PE-sieve Integration

HHScanner integrates with the PE-sieve library to perform the actual scanning of process memory:

```mermaid
flowchart LR
    subgraph "HHScanner"
        ScanNext["scanNextProcess()"]
        PESieveParams["pesieve_args"]
    end
    
    subgraph "PE-sieve Library"
        PESieveScan["PESieve_scan()"]
        DetectionMethods["Detection Methods
        - Code Implants
        - Hooks
        - Hollowed Sections
        - IAT Hooks
        - Reflective Loading"]
    end
    
    ScanNext --> |"Configure parameters"| PESieveParams
    PESieveParams --> |"Pass parameters"| PESieveScan
    PESieveScan --> |"Uses"| DetectionMethods
    PESieveScan --> |"Return"| Report["pesieve::t_report"]
    Report --> |"Append to"| HHReport["HHScanReport"]
```

Key aspects of the integration:

1. PE-sieve parameters are configured in `t_hh_params` and passed to `PESieve_scan()`
2. The scan is performed on a per-process basis in `scanNextProcess()`
3. Results are returned as a `pesieve::t_report` structure and appended to the `HHScanReport`

Sources: [hh_scanner.cpp:303-333](), [main.cpp:111]()

## Reporting System

HHScanner generates comprehensive reports on the scanning process and results:

```mermaid
flowchart TD
    ScanComplete["Scan Complete"] --> SummarizeScan["summarizeScan()"]
    
    SummarizeScan --> |"Format selection"| FormatDecision{"JSON Output?"}
    
    FormatDecision --> |"No"| TextOutput["Generate Text Report
    (toString())"]
    FormatDecision --> |"Yes"| JSONOutput["Generate JSON Report
    (toJSON())"]
    
    TextOutput --> Console["Output to Console"]
    JSONOutput --> Console
    
    SummarizeScan --> |"If output directory configured"| SummaryFile["Write summary.json"]
    SummarizeScan --> |"If logging enabled"| LogFile["Write to hollows_hunter.log"]
    
    SummarizeScan --> |"If configured"| PostActions["Post-Scan Actions"]
    PostActions --> |"suspend_suspicious"| Suspend["Suspend Suspicious Processes"]
    PostActions --> |"kill_suspicious"| Kill["Terminate Suspicious Processes"]
```

The reporting system handles:

1. Generating summaries in text or JSON format
2. Console output of scan results
3. Writing reports to files in the output directory
4. Logging scan results to a log file
5. Taking configured actions on suspicious processes (suspend/kill)

Sources: [hh_scanner.cpp:362-398](), [hh_scanner.cpp:348-360]()

## Output Directory Management

HHScanner manages output directories for dumping artifacts and storing reports:

1. If `unique_dir` is enabled, it creates a timestamped directory for each scan
2. Output paths are configured based on user settings
3. Directory structure follows PE-sieve conventions

```mermaid
flowchart TD
    InitDir["initOutDir()"] --> UniqueDir{"unique_dir enabled?"}
    
    UniqueDir --> |"Yes"| CreateTimestamp["Create timestamped directory
    'scan_[timestamp]'"]
    UniqueDir --> |"No"| UseConfigured["Use configured output directory"]
    
    CreateTimestamp --> SetPESieveOut["Configure PE-sieve output directory"]
    UseConfigured --> SetPESieveOut
    
    SetPESieveOut --> ScanStart["Start Scanning"]
    
    ScanStart --> |"If suspicious processes found"| WriteReport["Write summary.json to output directory"]
```

Sources: [hh_scanner.cpp:141-152](), [hh_scanner.cpp:24-49]()

## Actions on Suspicious Processes

HHScanner can take two main actions on processes identified as suspicious:

1. **Suspend**: Temporarily halts execution of suspicious processes
2. **Terminate**: Kills suspicious processes

These actions are configured through the `suspend_suspicious` and `kill_suspicious` parameters in `t_hh_params` and executed as part of the `summarizeScan()` method.

Sources: [hh_scanner.cpp:392-397]()

## Compatibility Checking

HHScanner includes functionality to verify compatibility with the operating system architecture:

1. The static method `isScannerCompatibile()` checks if the scanner is suitable for the system architecture
2. Warnings are displayed if a 32-bit scanner is used on a 64-bit system (which would result in limited visibility)
3. Process architecture is detected and displayed during scanning

Sources: [hh_scanner.cpp:131-139](), [hh_scanner.cpp:229-251]()

## Error Handling

The scanner implements error handling at various levels:

1. Process access errors are reported but don't halt the scanning process
2. Architecture mismatches (32-bit scanner on 64-bit processes) are flagged as partial scans
3. Process creation errors are logged but scanning continues for other processes

Sources: [hh_scanner.cpp:229-251](), [hh_scanner.cpp:186-209]()

---

# Page: ETW Monitoring System

# ETW Monitoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_listener.cpp](etw_listener.cpp)
- [etw_listener.h](etw_listener.h)
- [etw_settings.cpp](etw_settings.cpp)
- [etw_settings.h](etw_settings.h)
- [main.cpp](main.cpp)
- [util/process_util.h](util/process_util.h)

</details>



This document describes the Event Tracing for Windows (ETW) monitoring component in hollows_hunter, which provides real-time detection capabilities by monitoring system events and triggering scans when suspicious activities are detected. For information about the main scanner functionality, see [Main Scanner (HHScanner)](#3.1).

## Overview

The ETW Monitoring System enables hollows_hunter to operate proactively by monitoring system events in real-time rather than solely relying on periodic scans. It leverages the Windows ETW infrastructure to capture events like process creation, DLL loading, memory allocations, network activity, and handle operations that may indicate malicious activity.

```mermaid
flowchart TD
    subgraph "ETW System Components"
        ETWStart["ETWstart function"]
        ETWProfile["ETWProfile configuration"]
        ConfigFile["HH_ETWProfile.ini"]
        EventProviders["Event Providers"]
        EventHandlers["Event Handlers"]
        ScanTrigger["Scan Trigger System"]
    end

    subgraph "Event Sources"
        ProcessEvents["Process Events"]
        ImageEvents["Image Loading Events"]
        MemoryEvents["Memory Allocation Events"]
        NetworkEvents["Network Events"]
        HandleEvents["Object Handle Events"]
    end

    subgraph "Main Scanner"
        HHScanner["HHScanner"]
        ScanThread["Scan Thread"]
        Reports["Scan Reports"]
    end

    ETWStart --> ETWProfile
    ConfigFile --> ETWProfile
    ETWProfile --> EventProviders
    
    ProcessEvents --> EventProviders
    ImageEvents --> EventProviders
    MemoryEvents --> EventProviders
    NetworkEvents --> EventProviders
    HandleEvents --> EventProviders
    
    EventProviders --> EventHandlers
    EventHandlers --> ScanTrigger
    ScanTrigger --> ScanThread
    ScanThread --> HHScanner
    HHScanner --> Reports
```

Sources: [etw_listener.cpp:287-440](), [etw_settings.h:5-59](), [main.cpp:46-64]()

## System Requirements and Limitations

The ETW monitoring system has specific requirements to function properly:

| Requirement | Description |
|-------------|-------------|
| 64-bit System | ETW support is disabled on 32-bit systems |
| Visual Studio 2015+ | Requires MSVC++ 14.0 or later |
| Administrator Privileges | Required to access many ETW events |
| krabsetw Library | External dependency for ETW event handling |

These requirements are enforced at compile time through preprocessor directives:

```
#ifndef _WIN64
#undef USE_ETW //ETW support works only for 64 bit
#endif //_WIN64

#if (_MSC_VER < 1900)
#undef USE_ETW //ETW not supported
#endif
```

Sources: [main.cpp:3-9](), [etw_listener.h:3-5]()

## ETW Configuration System

The ETW monitoring system uses a profile-based configuration that determines which event types to monitor.

### ETWProfile Structure

The `ETWProfile` structure contains boolean flags for each monitored event type:

```mermaid
classDiagram
    class "ETWProfile" {
        +bool process_start
        +bool img_load
        +bool allocation
        +bool tcpip
        +bool obj_mgr
        +initProfile(string fileName)
        +loadIni(string fileName)
        +saveIni(string fileName)
        +setAll()
        +isEnabled()
    }
```

Sources: [etw_settings.h:5-59](), [etw_settings.cpp:96-182]()

### Configuration File

The system uses an INI file named `HH_ETWProfile.ini` to store configuration. If this file doesn't exist, a default configuration is created with all event types enabled.

| Configuration Key | Description |
|-------------------|-------------|
| WATCH_PROCESS_START | Monitor process creation/termination events |
| WATCH_IMG_LOAD | Monitor DLL/module loading events |
| WATCH_ALLOCATION | Monitor memory allocation events |
| WATCH_TCP_IP | Monitor network TCP/IP events |
| WATCH_OBJ_MGR | Monitor object manager events |

Example configuration file:
```
WATCH_PROCESS_START=True
WATCH_IMG_LOAD=True
WATCH_ALLOCATION=True
WATCH_TCP_IP=True
WATCH_OBJ_MGR=True
```

Sources: [etw_settings.cpp:8-12](), [etw_settings.cpp:145-166](), [main.cpp:50-51]()

## Event Providers and Monitoring

The ETW system registers multiple event providers to capture different types of system activities:

```mermaid
flowchart LR
    subgraph "ETW Configuration"
        ETWProfile["ETWProfile"]
    end
    
    subgraph "Event Providers"
        ProcessProvider["Process Provider"]
        ImageLoadProvider["Image Load Provider"]
        VirtualAllocProvider["Virtual Alloc Provider"]
        TcpIpProvider["TcpIp Provider"]
        ObjectMgrProvider["Object Manager Provider"]
    end
    
    subgraph "Events of Interest"
        ProcessStart["Process Start (Opcode 0x1)"]
        ProcessStop["Process Stop (Opcode 0x2)"]
        ImageLoad["Image Load (Opcode 10)"]
        VirtualAlloc["VirtualAlloc (Opcode 98)"]
        NetworkConn["Network Connections"]
        DuplicateHandle["DuplicateHandle (Opcode 34)"]
    end
    
    ETWProfile -->|enables| ProcessProvider
    ETWProfile -->|enables| ImageLoadProvider
    ETWProfile -->|enables| VirtualAllocProvider
    ETWProfile -->|enables| TcpIpProvider
    ETWProfile -->|enables| ObjectMgrProvider
    
    ProcessProvider -->|monitors| ProcessStart
    ProcessProvider -->|monitors| ProcessStop
    ImageLoadProvider -->|monitors| ImageLoad
    VirtualAllocProvider -->|monitors| VirtualAlloc
    TcpIpProvider -->|monitors| NetworkConn
    ObjectMgrProvider -->|monitors| DuplicateHandle
```

Sources: [etw_listener.cpp:292-296](), [etw_listener.cpp:425-430]()

### Event Callbacks

Each provider has an event callback function that processes events of interest:

1. **Process Provider Callback**: Monitors process creation and termination
   - On process start: Checks if process name is of interest, triggers scan
   - On process stop: Cleans up associated thread resources

2. **Image Load Provider Callback**: Monitors DLL loading
   - Filters events for watched processes
   - Checks if load occurs after process initialization

3. **Virtual Allocation Provider Callback**: Monitors memory allocations
   - Checks if allocation has executable permissions
   - Implements cooldown to prevent excessive scanning

4. **TCP/IP Provider Callback**: Monitors network connections
   - Logs connection details for watched processes

5. **Object Manager Provider Callback**: Monitors handle operations
   - Focuses on DuplicateHandle operations (Opcode 34)

Sources: [etw_listener.cpp:299-396]()

## Process and Event Filtering

The ETW system implements several filtering mechanisms to focus on relevant events and processes:

### Process Filtering

```mermaid
flowchart TD
    Event["ETW Event"] --> CheckPID["Check Process ID"]
    CheckPID --> IsWatched{"isWatchedPid()"}
    IsWatched -->|"Yes"| CheckCooldown{"isCooldown()"}
    IsWatched -->|"No"| Ignore["Ignore Event"]
    
    CheckCooldown -->|"Yes"| EventSpecific["Event-specific checks"]
    CheckCooldown -->|"No"| Ignore
    
    EventSpecific -->|"Passes"| RunScan["runHHScan()"]
    EventSpecific -->|"Fails"| Ignore
    
    subgraph "isWatchedPid() function"
        GetProcessName["Get Process Name"]
        CallShouldscan["Call HHScanner::shouldScanProcess()"]
        CheckResult{"Result == SSCAN_READY?"}
    end
```

Sources: [etw_listener.cpp:180-199](), [etw_listener.cpp:75-103]()

### Memory Allocation Filtering

For memory allocation events, the system checks if the allocated memory has executable permissions:

```
bool isAllocationExecutable(std::uint32_t pid, LPVOID baseAddress)
{
    // Open process
    // Query memory information
    // Check if memory has executable flags
    // (PAGE_EXECUTE, PAGE_EXECUTE_READ, etc.)
}
```

Sources: [etw_listener.cpp:114-161](), [etw_listener.cpp:13]()

## Scan Triggering and Thread Management

When suspicious events are detected, the ETW system triggers scans in separate threads to avoid blocking event monitoring.

```mermaid
flowchart TD
    Event["Suspicious Event"] --> RunHHScan["runHHScan(pid)"]
    RunHHScan --> CheckThreading{"Should start new scan?"}
    CheckThreading -->|"Yes"| CreateThread["Create new thread"]
    CheckThreading -->|"No"| SkipScan["Skip scan"]
    
    CreateThread --> RunHHinNewThread["runHHinNewThread()"]
    RunHHinNewThread --> CreateScanner["Create HHScanner"]
    CreateScanner --> ScanProcess["Scan Process"]
    ScanProcess --> GenerateReport["Generate Report"]
    GenerateReport --> UpdateStats["Update Process Stats"]
    
    subgraph "Process Statistics"
        ProcStats["ProceesStat struct:
        - startTime
        - cooldown
        - lastScanStart
        - lastScanEnd
        - thread pointer"]
    end
    
    UpdateStats --> ProcStats
```

Sources: [etw_listener.cpp:202-265](), [etw_listener.cpp:19-61]()

### Process Statistics Tracking

The ETW system maintains statistics for each process to manage scan frequency and thread resources:

- `startTime`: When the process was first detected
- `cooldown`: Timestamp for cooldown period
- `lastScanStart`: When the last scan started
- `lastScanEnd`: When the last scan completed
- `thread`: Pointer to the scanning thread

This data is stored in the `procStats` array, indexed by process ID:

```
ProceesStat procStats[MAX_PROCESSES] = { 0 };
```

Sources: [etw_listener.cpp:19-61](), [etw_listener.cpp:63]()

## Integration with Main Application

The ETW Monitoring System is integrated with the main application through the `deploy_scan` function:

```mermaid
flowchart TD
    Main["main()"] --> ParseArgs["Parse arguments"]
    ParseArgs --> DeployScan["deploy_scan()"]
    
    DeployScan --> CheckETWScan{"g_hh_args.etw_scan?"}
    
    CheckETWScan -->|"Yes"| LoadProfile["Load ETWProfile"]
    LoadProfile --> ETWstart["ETWstart()"]
    ETWstart --> EventLoop["ETW Event Loop"]
    
    CheckETWScan -->|"No"| RegularScan["Regular HHScanner scan"]
    
    EventLoop -->|"Events"| Callbacks["Event Callbacks"]
    Callbacks -->|"Suspicious events"| RunHHScan["runHHScan()"]
```

Sources: [main.cpp:40-84](), [main.cpp:86-114]()

## Summary

The ETW Monitoring System provides hollows_hunter with real-time monitoring capabilities that complement its scan-based detection. By monitoring system events like process creation, DLL loading, memory allocations, and network activity, it can quickly identify suspicious behavior and trigger targeted scans, allowing for more efficient and effective malware detection.

The system is highly configurable through its ETWProfile settings, allowing users to enable or disable specific event monitoring based on their needs and performance considerations.

Sources: [etw_listener.cpp](), [etw_settings.h](), [main.cpp]()

---

# Page: Parameter System

# Parameter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_params.cpp](hh_params.cpp)
- [hh_params.h](hh_params.h)
- [params_info/params.h](params_info/params.h)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)

</details>



The Parameter System in HollowsHunter provides a structured framework for handling command-line arguments and configuration settings. This system is responsible for defining, organizing, parsing, and validating input parameters, then transforming them into configuration structures used by the scanner and other components. For information about how parameters are used in the command line interface, see [Command Line Interface](#4).

## System Overview

The Parameter System serves several critical functions within HollowsHunter:

1. Defining all command-line parameters available to users
2. Organizing parameters into logical groups for better usability
3. Parsing and validating user input
4. Converting validated parameters into configuration structures
5. Providing utility functions for parameter translation and display

```mermaid
flowchart TD
    subgraph "Parameter System"
        HHParams["HHParams Class"]
        ParamGroups["Parameter Groups"]
        TranslationFunctions["Translation Functions"]
    end
    
    subgraph "Configuration Structures"
        t_hh_params["t_hh_params Structure"]
        pesieve_params["pesieve::t_params Structure"]
    end
    
    subgraph "External Libraries"
        ParamKit["paramkit Library"]
        PESieve["PE-sieve Library"]
    end
    
    subgraph "Core Components"
        MainApp["Main Application"]
        Scanner["HHScanner"]
    end

    CLI["Command Line Arguments"] --> HHParams
    HHParams --- ParamGroups
    HHParams --- TranslationFunctions
    HHParams --> t_hh_params
    HHParams --> pesieve_params
    
    t_hh_params --> Scanner
    pesieve_params --> PESieve
    
    HHParams -.-> ParamKit
    PESieve <-- "Receives Configuration" --> Scanner
    
    Scanner --> MainApp
```

Sources: [params_info/params.h:117-556](), [hh_params.h:18-41]()

## Architecture Components

### HHParams Class

The `HHParams` class is the central component of the Parameter System, inheriting from `paramkit::Params`. It defines all parameters used by HollowsHunter, organizes them into logical groups, and provides methods to fill configuration structures.

```mermaid
classDiagram
    class Params {
        <<paramkit>>
        +addParam()
        +getParam()
        +setInfo()
        +addGroup()
        +addParamToGroup()
    }
    
    class HHParams {
        -versionStr: std::string
        +HHParams(version: std::string)
        +printBanner()
        +fillStruct(t_hh_params&)
        +freeStruct(t_hh_params&)
        -fillPEsieveStruct(t_params&)
        -alloc_strparam(PARAM_STRING&, size_t)
        -free_strparam(PARAM_STRING&)
        -fillStringParam(std::string&, PARAM_STRING&)
    }
    
    class t_hh_params {
        +std::string out_dir
        +bool unique_dir
        +bool loop_scanning
        +bool etw_scan
        +bool suspend_suspicious
        +bool kill_suspicious
        +bool quiet
        +bool log
        +bool json_output
        +LONGLONG ptimes
        +t_cache_mode cache_mode
        +std::set<std::wstring> names_list
        +std::set<long> pids_list
        +std::set<std::wstring> ignored_names_list
        +pesieve::t_params pesieve_args
        +init()
        +operator=(const t_hh_params&)
    }
    
    Params <|-- HHParams
    HHParams ..> t_hh_params : "populates"
```

Sources: [params_info/params.h:117-556](), [hh_params.h:18-41](), [hh_params.cpp:1-52]()

### Configuration Structures

Two primary configuration structures are populated by the Parameter System:

1. **t_hh_params**: Contains HollowsHunter-specific settings such as output directory, scanning modes, actions for suspicious processes, and lists of processes to scan or ignore.

2. **pesieve::t_params**: Contains settings specific to the PE-sieve library, which is responsible for the actual scanning of processes.

### Parameter Types

The Parameter System supports various parameter types through the paramkit library:

| Parameter Type | Description | Example Parameters |
|----------------|-------------|-------------------|
| BoolParam | Simple on/off flags | PARAM_HOOKS, PARAM_QUIET, PARAM_SUSPEND |
| IntParam | Numeric parameters | PARAM_PTIMES |
| IntListParam | Lists of numeric values | PARAM_PID |
| StringParam | Text parameters | PARAM_DIR, PARAM_PATTERN |
| StringListParam | Lists of text values | PARAM_PNAME, PARAM_PROCESSES_IGNORE |
| EnumParam | Parameters with predefined options | PARAM_SHELLCODE, PARAM_DUMP_MODE |

Sources: [params_info/params.h:17-52](), [params_info/params.h:117-390]()

## Parameter Groups

Parameters are organized into seven logical groups for better usability. This organization is reflected in both the help text and internal structure:

```mermaid
flowchart TD
    subgraph "Parameter System Groups"
        ScanTargets["1. scan targets"]
        ScannerSettings["2. scanner settings"]
        ScanExclusions["3. scan exclusions"]
        ScanOptions["4. scan options"]
        DumpOptions["5. dump options"]
        PostScanActions["6. post-scan actions"]
        OutputOptions["7. output options"]
    end

    ScanTargets --> |"Contains"| PID["PARAM_PID\n(Specific process IDs)"]
    ScanTargets --> |"Contains"| PNAME["PARAM_PNAME\n(Process names)"]
    ScanTargets --> |"Contains"| PTIMES["PARAM_PTIMES\n(Process creation time)"]

    ScannerSettings --> |"Contains"| QUIET["PARAM_QUIET\n(Silent operation)"]
    ScannerSettings --> |"Contains"| REFLECTION["PARAM_REFLECTION\n(Process reflection)"]
    ScannerSettings --> |"Contains"| CACHE["PARAM_CACHE\n(Module caching)"]
    ScannerSettings --> |"Contains"| LOOP["PARAM_LOOP\n(Continuous scanning)"]

    ScanExclusions --> |"Contains"| DOTNET_POLICY["PARAM_DOTNET_POLICY\n(.NET handling)"]
    ScanExclusions --> |"Contains"| MODULES_IGNORE["PARAM_MODULES_IGNORE\n(Modules to skip)"]
    ScanExclusions --> |"Contains"| PROCESSES_IGNORE["PARAM_PROCESSES_IGNORE\n(Processes to skip)"]

    ScanOptions --> |"Contains"| DATA["PARAM_DATA\n(Non-executable pages)"]
    ScanOptions --> |"Contains"| IAT["PARAM_IAT\n(IAT scanning)"]
    ScanOptions --> |"Contains"| SHELLCODE["PARAM_SHELLCODE\n(Shellcode detection)"]
    ScanOptions --> |"Contains"| OBFUSCATED["PARAM_OBFUSCATED\n(Obfuscation detection)"]
    ScanOptions --> |"Contains"| THREADS["PARAM_THREADS\n(Thread scanning)"]
    ScanOptions --> |"Contains"| HOOKS["PARAM_HOOKS\n(Hook detection)"]
    ScanOptions --> |"Contains"| PATTERN["PARAM_PATTERN\n(Custom patterns)"]
    ScanOptions --> |"Contains"| ETW["PARAM_ETW\n(ETW monitoring)"]

    DumpOptions --> |"Contains"| MINIDUMP["PARAM_MINIDUMP\n(Create minidumps)"]
    DumpOptions --> |"Contains"| IMP_REC["PARAM_IMP_REC\n(Import recovery)"]
    DumpOptions --> |"Contains"| DUMP_MODE["PARAM_DUMP_MODE\n(Dump method)"]
    DumpOptions --> |"Contains"| REBASE["PARAM_REBASE\n(Module rebasing)"]

    PostScanActions --> |"Contains"| KILL["PARAM_KILL\n(Kill suspicious)"]
    PostScanActions --> |"Contains"| SUSPEND["PARAM_SUSPEND\n(Suspend suspicious)"]

    OutputOptions --> |"Contains"| DIR["PARAM_DIR\n(Output directory)"]
    OutputOptions --> |"Contains"| JSON["PARAM_JSON\n(JSON reporting)"]
    OutputOptions --> |"Contains"| JSON_LVL["PARAM_JSON_LVL\n(JSON detail level)"]
    OutputOptions --> |"Contains"| OUT_FILTER["PARAM_OUT_FILTER\n(Output filtering)"]
    OutputOptions --> |"Contains"| RESULTS_FILTER["PARAM_RESULTS_FILTER\n(Results filtering)"]
    OutputOptions --> |"Contains"| LOG["PARAM_LOG\n(Create log file)"]
    OutputOptions --> |"Contains"| UNIQUE_DIR["PARAM_UNIQUE_DIR\n(Unique output dir)"]
```

Sources: [params_info/params.h:339-389]()

## Parameter Processing Flow

The following diagram illustrates how parameters flow through the system, from command-line arguments to scanner execution:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "Main Application"
    participant HHParams as "HHParams"
    participant Structures as "Configuration Structures"
    participant Scanner as "HHScanner"
    participant PESieve as "PE-sieve"
    
    User->>Main: Provide command-line arguments
    Main->>HHParams: Create HHParams instance
    HHParams->>HHParams: Define all parameters and groups
    Main->>HHParams: Parse arguments
    
    HHParams->>HHParams: Validate parameters
    
    Main->>HHParams: fillStruct(t_hh_params)
    HHParams->>HHParams: fillPEsieveStruct(pesieve::t_params)
    HHParams->>Structures: Populate t_hh_params
    
    Main->>Scanner: Create HHScanner with t_hh_params
    Scanner->>PESieve: Initialize with pesieve::t_params
    
    Scanner->>Scanner: Execute scan based on parameters
```

Sources: [params_info/params.h:424-477]()

### Parameter to Structure Mapping

The `HHParams::fillStruct()` method ([params_info/params.h:424-477]()) handles the conversion of parameters into the `t_hh_params` structure. This involves several steps:

1. Filling the PE-sieve parameters by calling `fillPEsieveStruct()`
2. Handling boolean flags with special logic (e.g., hooks parameter is inverted)
3. Converting string lists to appropriate formats (e.g., process names to wide strings)
4. Managing conditional logic for parameter interactions (e.g., cache mode)

## Key Parameter Categories

### Scan Target Parameters

These parameters define which processes will be scanned:

| Parameter | Type | Description |
|-----------|------|-------------|
| PARAM_PID | IntListParam | Scan only processes with specified PIDs |
| PARAM_PNAME | StringListParam | Scan only processes with specified names |
| PARAM_PTIMES | IntParam | Scan only processes created within a time window |

Sources: [params_info/params.h:123-136](), [params_info/params.h:156-157]()

### Scanner Behavior Parameters

These parameters control how the scanner operates:

| Parameter | Type | Description |
|-----------|------|-------------|
| PARAM_QUIET | BoolParam | Run silently, showing only summary |
| PARAM_LOOP | BoolParam | Enable continuous scanning |
| PARAM_ETW | BoolParam | Use ETW for event-driven scanning |
| PARAM_CACHE | EnumParam | Control module caching behavior |
| PARAM_REFLECTION | BoolParam | Create process reflection before scanning |

Sources: [params_info/params.h:168-175](), [params_info/params.h:223-224](), [params_info/params.h:274-285]()

### Detection Parameters

These parameters control what types of malicious activities to detect:

| Parameter | Type | Description |
|-----------|------|-------------|
| PARAM_HOOKS | BoolParam | Detect inline hooks and patches |
| PARAM_SHELLCODE | EnumParam | Detect shellcode implants |
| PARAM_OBFUSCATED | EnumParam | Detect encrypted content |
| PARAM_THREADS | BoolParam | Scan threads' callstacks |
| PARAM_IAT | EnumParam | Scan for IAT hooks |

Sources: [params_info/params.h:168-169](), [params_info/params.h:248-296]()

## Translation Functions

The Parameter System includes several translation functions that convert between internal enum values and human-readable strings or short identifier codes. These functions are defined in `pe_sieve_params_info.cpp` and help with parameter display and parsing:

| Function Type | Example | Purpose |
|---------------|---------|---------|
| translate_X | translate_dump_mode() | Converts enum to descriptive string |
| X_to_id | dump_mode_to_id() | Converts enum to short identifier |

These functions support various parameter types including dump modes, output filters, shellcode detection modes, and more.

Sources: [params_info/pe_sieve_params_info.cpp:5-236](), [params_info/pe_sieve_params_info.h:6-23]()

## Default Parameter Values

The `t_hh_params::init()` method ([hh_params.cpp:3-25]()) sets the default values for all parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| out_dir | "hollows_hunter.dumps" | Default output directory |
| cache_mode | CACHE_AUTO | Automatically enable cache when needed |
| quiet | true | PE-sieve runs quietly by default |
| no_hooks | true | Hook detection disabled by default |
| results_filter | SHOW_SUSPICIOUS | Show only suspicious results |
| suspend_suspicious | false | Don't suspend suspicious processes |
| kill_suspicious | false | Don't kill suspicious processes |
| loop_scanning | false | No continuous scanning by default |
| etw_scan | false | ETW scanning disabled by default |
| unique_dir | false | No unique directories by default |

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_report.cpp](hh_report.cpp)
- [hh_report.h](hh_report.h)
- [term_util.cpp](term_util.cpp)
- [term_util.h](term_util.h)

</details>



## Purpose and Scope

The Reporting System in HollowsHunter is responsible for collecting, aggregating, formatting, and outputting the results of process scanning operations. This system captures details about suspicious processes identified during scans, provides timing statistics, and generates output in both human-readable text and machine-parsable JSON formats. 

This page documents the core components of the reporting system, its architecture, and how it processes scan results. For information about the scanning process itself, see [Main Scanner (HHScanner)](#3.1), and for output format details, see [Output Formats](#4.3).

## Architecture

### Report System Architecture

```mermaid
flowchart TD
    subgraph "Scanner Component"
        HHScanner["HHScanner"]
        PESieve["PE-sieve Scanner"]
    end

    subgraph "Reporting System"
        HHScanReport["HHScanReport"]
        ReportStorage["Result Storage
        - pidToReport
        - pidToName
        - suspicious
        - failed"]
        TextOutput["Text Formatter
        - toString()
        - reportsToString()"]
        JSONOutput["JSON Formatter
        - toJSON()
        - reportsToJSON()"]
        TermUtil["Terminal Utilities
        - print_in_color()"]
    end

    subgraph "Output Destinations"
        Console["Console Output"]
        LogFile["Log File"]
        JSONFile["JSON Report File"]
    end

    HHScanner --> PESieve
    PESieve --> HHScanner
    
    HHScanner --> HHScanReport
    HHScanReport --> ReportStorage
    ReportStorage --> TextOutput
    ReportStorage --> JSONOutput
    TextOutput --> Console
    TextOutput --> LogFile
    JSONOutput --> JSONFile
    TermUtil --> Console
```

Sources: [hh_report.h](), [hh_report.cpp]()

### Reporting Data Flow

```mermaid
flowchart LR
    subgraph "Process Scan"
        ScanProcess["Scan Process"]
        PESieveReport["PE-sieve Report"]
    end

    subgraph "Report Aggregation"
        AppendReport["appendReport()"]
        UpdateCounts["Update Counters"]
        ClassifyResults["Classify Results
        - suspicious
        - failed"]
    end

    subgraph "Report Generation"
        GenerateText["Text Report
        - toString()"]
        GenerateJSON["JSON Report
        - toJSON()"]
        FormatSummary["Format Summary
        - counts
        - timing"]
        FormatDetails["Format Details
        - suspicious processes
        - detection flags"]
    end

    ScanProcess --> PESieveReport
    PESieveReport --> AppendReport
    AppendReport --> UpdateCounts
    UpdateCounts --> ClassifyResults
    
    ClassifyResults --> GenerateText
    ClassifyResults --> GenerateJSON
    GenerateText --> FormatSummary
    GenerateText --> FormatDetails
    GenerateJSON --> FormatSummary
    GenerateJSON --> FormatDetails
```

Sources: [hh_report.cpp:19-30](), [hh_report.cpp:124-154](), [hh_report.cpp:170-197]()

## Core Components

### HHScanReport Class

The `HHScanReport` class is the central component of the reporting system. It maintains a collection of scan results and provides methods to generate formatted reports.

```mermaid
classDiagram
    class HHScanReport {
        -time_t startTime
        -time_t endTime
        -DWORD startTick
        -DWORD endTick
        -map<DWORD, pesieve::t_report> pidToReport
        -map<DWORD, wstring> pidToName
        -vector<DWORD> suspicious
        -vector<DWORD> failed
        +HHScanReport(DWORD start_tick, time_t start_time)
        +bool setEndTick(DWORD end_tick, time_t end_time)
        +DWORD getScanTime()
        +bool appendReport(pesieve::t_report &scan_report, wstring &img_name)
        +size_t countReports(pesieve::t_results_filter rfilter)
        +size_t countTotal(bool successfulOnly)
        +void toString(wstringstream &stream, pesieve::t_results_filter rfilter)
        #size_t reportsToString(wstringstream &stream, pesieve::t_results_filter rfilter)
        #size_t toJSON(wstringstream &stream, t_hh_params &params)
        #size_t reportsToJSON(wstringstream &stream, size_t level, t_hh_params &params)
    }
```

The class maintains several key data structures:
- `pidToReport`: Maps process IDs to their PE-sieve scan reports
- `pidToName`: Maps process IDs to their image names
- `suspicious`: Vector of process IDs identified as suspicious
- `failed`: Vector of process IDs where scanning failed

Sources: [hh_report.h:12-88]()

### Terminal Utilities

The terminal utilities provide functions for colored console output, enhancing the readability of the text reports.

```mermaid
classDiagram
    class TermUtil {
        +bool get_current_color(int descriptor, WORD& color)
        +WORD set_color(WORD color)
        +void print_in_color(WORD color, string text)
    }
```

Sources: [term_util.h](), [term_util.cpp]()

## Report Data Structure

The reporting system stores and processes various types of data related to scan results.

| Data Type | Description | Source |
|-----------|-------------|--------|
| Timing Information | Start time, end time, duration | [hh_report.h:77-81]() |
| Process Maps | Process ID to scan report mapping, Process ID to name mapping | [hh_report.h:83-84]() |
| Result Categories | Lists of suspicious and failed processes | [hh_report.h:85-86]() |
| Scan Statistics | Total scanned, suspicious count, failed count | [hh_report.cpp:130-145]() |
| Process Details | PID, name, detection flags (replaced, modified headers, patched, etc.) | [hh_report.cpp:80-110]() |

Sources: [hh_report.h:77-86](), [hh_report.cpp:130-145](), [hh_report.cpp:80-110]()

## Report Generation Process

### Appending Individual Reports

When HHScanner processes a target process, it generates a PE-sieve report that is appended to the `HHScanReport` instance using the `appendReport` method:

1. The process's report is stored in the `pidToReport` map
2. The process's name is stored in the `pidToName` map
3. If the process is suspicious, its PID is added to the `suspicious` vector
4. If the scan failed, the PID is added to the `failed` vector

Sources: [hh_report.cpp:19-30]()

### Text Report Generation

Text reports are generated by the `toString` method, which produces a human-readable summary:

1. A summary header with scan time and duration
2. Total count of scanned processes
3. Optionally, a list of all scanned processes
4. Count of suspicious processes and a detailed list if any were found
5. Count of failed scans

The output is formatted for console display and can use color formatting through the terminal utilities.

Sources: [hh_report.cpp:170-197](), [hh_report.cpp:32-72]()

### JSON Report Generation

JSON reports are generated by the `toJSON` method, providing a structured, machine-readable format:

1. Scan metadata (date, time, timestamp, duration)
2. Summary counts (scanned, failed, suspicious)
3. An array of suspicious processes with detailed information:
   - PID and process name
   - Whether the process is managed (.NET)
   - Detection flags (replaced, header modified, patched, etc.)
   - IAT hook information if IAT scanning was enabled
   - Implanted PE and shellcode counts
   - Unreachable file flag
   - Other anomaly count

Sources: [hh_report.cpp:124-154](), [hh_report.cpp:74-122]()

## Report Filtering

The reporting system supports filtering results based on the `pesieve::t_results_filter` enumeration:

```mermaid
flowchart TD
    Input["Scan Results"] --> Filter["Filter Results"]
    Filter --> SHOW_NONE["SHOW_NONE
    No results"]
    Filter --> SHOW_ALL["SHOW_ALL
    All results"]
    Filter --> SHOW_SUSPICIOUS["SHOW_SUSPICIOUS
    Only suspicious"]
    Filter --> SHOW_NOT_SUSPICIOUS["SHOW_NOT_SUSPICIOUS
    Only non-suspicious"]
    Filter --> SHOW_ERRORS["SHOW_ERRORS
    Only failed scans"]
    Filter --> SHOW_SUCCESSFUL_ONLY["SHOW_SUCCESSFUL_ONLY
    Only successful scans"]
    
    SHOW_NONE --> Output["Filtered Report"]
    SHOW_ALL --> Output
    SHOW_SUSPICIOUS --> Output
    SHOW_NOT_SUSPICIOUS --> Output
    SHOW_ERRORS --> Output
    SHOW_SUCCESSFUL_ONLY --> Output
```

Sources: [hh_report.h:39-67](), [hh_report.cpp:32-72]()

## Integration with Other Components

### Scanner Integration

The `HHScanReport` class is integrated with the `HHScanner` component through a friend class relationship. This allows the scanner to directly access the report's internal state while maintaining encapsulation from other components.

```mermaid
flowchart TD
    Scanner["HHScanner"] -->|"has-a"| Report["HHScanReport"]
    Scanner -->|"scans"| Process["Running Process"]
    Process -->|"produces"| ScanResult["PE-sieve Report"]
    ScanResult -->|"appendReport()"| Report
    Report -->|"friend class"| Scanner
```

The scanner:
1. Creates an `HHScanReport` instance at the start of scanning
2. Calls `appendReport` for each scanned process
3. Calls `setEndTick` when scanning is complete
4. Uses the report's methods to generate output in the requested format

Sources: [hh_report.h:87]()

### Terminal Output Integration

The reporting system integrates with the terminal output utilities for colored console output:

```mermaid
flowchart TD
    Report["HHScanReport"] -->|"generates"| TextOutput["Text Output"]
    TextOutput -->|"uses"| TermUtil["Terminal Utilities"]
    TermUtil -->|"set_color()"| Console["Console"]
    TermUtil -->|"print_in_color()"| Console
    Mutex["g_stdOutMutex"] -->|"protects"| Console
```

The terminal utilities use a mutex (`g_stdOutMutex`) to ensure thread-safe console output, important when using the ETW monitoring system that operates in multiple threads.

Sources: [term_util.cpp]()

## Implementation Details

### Output Padding and Formatting

The reporting system uses several techniques for consistent formatting:

1. The `OUT_PADDED` macro handles indentation in JSON output:
   ```cpp
   #define OUT_PADDED(stream, field_size, str) \
   std::cout.fill(' '); \
   if (field_size) stream << std::setw(field_size) << ' '; \
   stream << str;
   ```

2. Dynamic field width calculation for aligned output:
   ```cpp
   const size_t max_len = size_t(std::floor(std::log10(double(scannedCount))) + 1) % 100;
   ```

3. Time formatting for human-readable display:
   ```mermaid
   flowchart TD
      TimeInMs["Time in Milliseconds"] --> ConvertSec["Convert to Seconds"]
      TimeInMs --> ConvertMin["Convert to Minutes"]
      ConvertSec -->|"seconds > 0.5"| ShowSec["Show Seconds"]
      ConvertMin -->|"minutes > 0.5"| ShowMin["Show Minutes"]
      ShowSec --> Format["Formatted Output"]
      ShowMin --> Format
   ```

Sources: [hh_report.cpp:13-16](), [hh_report.cpp:45](), [hh_report.cpp:156-168]()

### Report Content Customization

The JSON report content adjusts based on scan parameters:

1. Hook information is included only if hook scanning was enabled:
   ```cpp
   if (!params.pesieve_args.no_hooks) {
       OUT_PADDED(stream, level, L"\"patched\" : ");
       stream << std::dec << pidToReport[pid].patched << L",\n";
   }
   ```

2. IAT hook information is included only if IAT scanning was enabled:
   ```cpp
   if (params.pesieve_args.iat != pesieve::PE_IATS_NONE) {
       OUT_PADDED(stream, level, L"\"iat_hooked\" : ");
       stream << std::dec << pidToReport[pid].iat_hooked << L",\n";
   }
   ```

Sources: [hh_report.cpp:95-102]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_params.h](hh_params.h)
- [main.cpp](main.cpp)
- [params_info/params.h](params_info/params.h)

</details>



This page documents the command-line interface for Hollows Hunter, explaining how to use the tool from the command line, the available parameters, and common usage patterns. For information about the underlying parameter management system, see [Parameter System](#3.3).

## Overview

Hollows Hunter provides a comprehensive command-line interface that allows users to control all aspects of the scanning process. The command-line parameters are organized into logical groups for easier navigation and usage:

1. Scan targets - specify which processes to scan
2. Scanner settings - control general scanner behavior
3. Scan exclusions - specify what to exclude from scanning
4. Scan options - configure detection methods
5. Dump options - control how detected malicious content is dumped
6. Post-scan actions - actions to take when suspicious processes are found
7. Output options - control how results are reported

## Parameter System Architecture

The command-line interface in Hollows Hunter is implemented through a parameter management system that processes arguments, validates them, and maps them to the appropriate configuration settings.

**Diagram: Command Line Parameter Flow**

```mermaid
flowchart LR
    subgraph "Input"
        CLI["Command Line Arguments"]
    end
    
    subgraph "Parameter Processing"
        HHParams["HHParams Class"]
        Parse["parse()"]
        Fill["fillStruct()"]
    end
    
    subgraph "Configuration"
        HH["t_hh_params"]
        PESieve["pesieve::t_params"]
    end
    
    subgraph "Execution"
        Scanner["HHScanner"]
        PESieveLib["PE-sieve Library"]
    end
    
    CLI --> Parse
    Parse --> HHParams
    HHParams --> Fill
    Fill --> HH
    Fill --> PESieve
    HH --> Scanner
    PESieve --> PESieveLib
    Scanner --> PESieveLib
```

Sources: [main.cpp:86-114](), [params_info/params.h:424-477]()

**Diagram: Parameter Organization**

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    
    subgraph "1. Scan Targets"
        Pid["--pid"]
        PName["--pname"]
        PTimes["--ptimes"]
    end
    
    subgraph "2. Scanner Settings"
        Quiet["--quiet"]
        Reflection["--refl"]
        Cache["--cache"]
        Loop["--loop"]
    end
    
    subgraph "3. Scan Exclusions"
        DotNet["--dnet"]
        ModIgnore["--mignore"]
        ProcIgnore["--pignore"]
    end
    
    subgraph "4. Scan Options"
        Data["--data"]
        IAT["--iat"]
        Shellcode["--shellc"]
        Obfuscated["--obfusc"]
        Threads["--threads"]
        Hooks["--hooks"]
        Pattern["--pattern"]
        ETW["--etw"]
    end
    
    subgraph "5. Dump Options"
        Minidump["--minidmp"]
        ImpRec["--imp"]
        DumpMode["--dmode"]
        Rebase["--rebase"]
    end
    
    subgraph "6. Post-Scan Actions"
        Kill["--kill"]
        Suspend["--suspend"]
    end
    
    subgraph "7. Output Options"
        Dir["--dir"]
        Json["--json"]
        JsonLevel["--jlvl"]
        OutFilter["--ofilter"]
        Report["--report"]
        Log["--log"]
        UniqueDir["--uniqd"]
    end
    
    CLI --> "1. Scan Targets"
    CLI --> "2. Scanner Settings"
    CLI --> "3. Scan Exclusions"
    CLI --> "4. Scan Options"
    CLI --> "5. Dump Options"
    CLI --> "6. Post-Scan Actions"
    CLI --> "7. Output Options"
```

Sources: [params_info/params.h:340-389]()

## Basic Usage

The basic syntax for using Hollows Hunter is:

```
hollows_hunter.exe [options]
```

If run without any parameters, Hollows Hunter will execute with default settings, scanning all accessible processes:

```
hollows_hunter.exe
```

To scan a specific process by PID:

```
hollows_hunter.exe --pid 1234
```

To scan processes by name:

```
hollows_hunter.exe --pname explorer.exe,chrome.exe
```

## Parameter Reference

### 1. Scan Targets

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--pid` | Scan only processes with given PIDs | `--pid 5367,0xa90` |
| `--pname` | Scan only processes with given names | `--pname iexplore.exe,firefox.exe` |
| `--ptimes` | Scan only processes created N seconds before HH, or later | `--ptimes 60` |

Sources: [params_info/params.h:123-158](), [params_info/params.h:380-384]()

### 2. Scanner Settings

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--quiet` | Print only the summary, no logs during scan | `--quiet` |
| `--refl` | Make a process reflection before scan | `--refl` |
| `--cache` | Set modules caching mode [D/A/E] | `--cache E` |
| `--loop` | Enable continuous scanning | `--loop` |

Sources: [params_info/params.h:223-286](), [params_info/params.h:349-355]()

### 3. Scan Exclusions

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--dnet` | Policy for scanning managed (.NET) processes | `--dnet 1` |
| `--mignore` | Do not scan module(s) with given name(s) | `--mignore kernel32.dll,user32.dll` |
| `--pignore` | Do not scan process(es) with given name(s) | `--pignore explorer.exe,conhost.exe` |

Sources: [params_info/params.h:214-221](), [params_info/params.h:147-154](), [params_info/params.h:374-378]()

### 4. Scan Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--data` | Set if non-executable pages should be scanned | `--data 1` |
| `--iat` | Scan for IAT hooks | `--iat 1` |
| `--shellc` | Detect shellcode implants | `--shellc P` |
| `--obfusc` | Detect encrypted content and obfuscated shellcodes | `--obfusc 1` |
| `--threads` | Scan threads' callstack for shellcodes | `--threads` |
| `--hooks` | Detect inline hooks and in-memory patches | `--hooks` |
| `--pattern` | Set additional shellcode patterns file | `--pattern my_patterns.sig` |
| `--etw` | Use ETW for real-time monitoring | `--etw` |

Sources: [params_info/params.h:247-275](), [params_info/params.h:168-172](), [params_info/params.h:356-366]()

### 5. Dump Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--minidmp` | Create a minidump of suspicious processes | `--minidmp` |
| `--imp` | Import table recovery mode | `--imp 1` |
| `--dmode` | Set dump mode for detected PE files | `--dmode 1` |
| `--rebase` | Rebase module to original base if known | `--rebase` |

Sources: [params_info/params.h:182-190](), [params_info/params.h:240-246](), [params_info/params.h:324-336](), [params_info/params.h:367-372]()

### 6. Post-Scan Actions

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--kill` | Kill processes detected as suspicious | `--kill` |
| `--suspend` | Suspend processes detected as suspicious | `--suspend` |

Sources: [params_info/params.h:159-166](), [params_info/params.h:386-389]()

### 7. Output Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--dir` | Set root directory for output | `--dir C:\scan_results` |
| `--json` | Print the JSON report as the summary | `--json` |
| `--jlvl` | Set JSON detail level | `--jlvl 2` |
| `--ofilter` | Filter the dumped output | `--ofilter 2` |
| `--report` | Define what type of results are reported | `--report S` |
| `--log` | Append each scan summary to the log | `--log` |
| `--uniqd` | Create unique timestamped directory for each scan | `--uniqd` |

Sources: [params_info/params.h:192-242](), [params_info/params.h:335-336](), [params_info/params.h:140-146](), [params_info/params.h:340-347]()

## Command Execution Flow

When parameters are provided to Hollows Hunter, they follow a specific execution flow from the command line to the actual scanning operation.

**Diagram: Command Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant HHParams as "HHParams"
    participant StructFill as "fillStruct()"
    participant Deploy as "deploy_scan()"
    participant Scanner as "HHScanner"
    
    User->>Main: hollows_hunter.exe [options]
    Main->>Main: Initialize g_hh_args
    Main->>HHParams: Create and initialize
    Main->>HHParams: parse(argc, argv)
    Main->>StructFill: fillStruct(g_hh_args)
    Note over StructFill: Populate t_hh_params and<br/>pesieve::t_params structures
    Main->>Deploy: deploy_scan()
    
    alt ETW Scan Enabled
        Deploy->>Scanner: ETWstart(profile)
        Note over Scanner: Start ETW monitoring
    else Normal Scan
        Deploy->>Scanner: Create HHScanner(g_hh_args)
        Deploy->>Scanner: scan()
        Scanner->>Scanner: summarizeScan()
    end
```

Sources: [main.cpp:40-84](), [main.cpp:86-114](), [params_info/params.h:424-477]()

## Command Line Examples

Here are some common usage examples for Hollows Hunter:

### Basic Scan

```
hollows_hunter.exe
```

Performs a basic scan of all processes with default settings.

### Targeted Scan

```
hollows_hunter.exe --pname chrome.exe --json
```

Scans only Chrome processes and outputs results in JSON format.

### Advanced Detection

```
hollows_hunter.exe --hooks --iat 1 --shellc P --threads
```

Performs a scan with advanced detection options:
- Detects inline hooks
- Scans for IAT hooks
- Detects shellcode implants using pattern matching
- Scans threads' callstack

### Continuous Monitoring

```
hollows_hunter.exe --loop --cache E --log --dir C:\monitoring
```

Sets up continuous scanning with:
- Loop scanning enabled
- Caching enabled for better performance
- Results logged to file
- Output saved to specified directory

### Real-time Monitoring with ETW

```
hollows_hunter.exe --etw --kill --json --jlvl 2
```

Enables real-time monitoring using ETW:
- Uses ETW for event-based monitoring
- Automatically kills suspicious processes
- Outputs detailed JSON reports

### Custom Exclusions

```
hollows_hunter.exe --pignore svchost.exe,csrss.exe --mignore ntdll.dll,kernel32.dll
```

Scans all processes except:
- Processes named svchost.exe or csrss.exe
- Modules named ntdll.dll or kernel32.dll

## Parameter Defaults

When run without specific parameters, Hollows Hunter uses these default settings:

1. Scan all accessible processes
2. Do not suspend or kill suspicious processes
3. No continuous scanning
4. Output results to "hollows_hunter.dumps" directory
5. Basic detection without advanced options
6. No caching in single scan mode

The default parameters are initialized in [hh_params.h:38]() via the `init()` method.

Sources: [main.cpp:88](), [hh_params.h:7-40]()

---

# Page: Command Arguments Reference

# Command Arguments Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_params.cpp](hh_params.cpp)
- [hh_params.h](hh_params.h)
- [params_info/params.h](params_info/params.h)

</details>



This page provides a comprehensive reference for all command-line arguments supported by Hollows Hunter. It covers the syntax, available options, and usage examples for configuring scanning behavior, output formats, and post-detection actions. For information about configuration files and environment variables, see [Configuration Options](#4.2).

## Parameter Organization

Hollows Hunter organizes its command-line parameters into seven logical groups, making it easier to understand their purpose and relationships:

```mermaid
flowchart TB
    subgraph "Command Line Arguments"
        CLI["Command Line Interface"]
    end
    
    subgraph "Parameter Groups"
        direction TB
        G1["1. Scan Targets"]
        G2["2. Scanner Settings"]
        G3["3. Scan Exclusions"]
        G4["4. Scan Options"]
        G5["5. Dump Options"]
        G6["6. Post-Scan Actions"]
        G7["7. Output Options"]
    end
    
    subgraph "Configuration Structures"
        HHParams["t_hh_params Structure"]
        PESieveParams["pesieve::t_params Structure"]
    end
    
    CLI --> G1
    CLI --> G2
    CLI --> G3
    CLI --> G4
    CLI --> G5
    CLI --> G6
    CLI --> G7
    
    G1 --> HHParams
    G2 --> HHParams
    G3 --> HHParams
    G4 --> HHParams
    G5 --> HHParams
    G6 --> HHParams
    G7 --> HHParams
    
    HHParams --> PESieveParams
```

Sources: [params_info/params.h:339-389](), [hh_params.h:18-42]()

## Command Line Syntax

Hollows Hunter accepts parameters in the following format:

```
hollows_hunter.exe [parameters]
```

Multiple parameters can be combined. Boolean parameters don't require values, while others require values specified after a space or equals sign:

```
hollows_hunter.exe /pid 1234 /hooks /json /dir="C:\Dumps"
```

## Parameter Categories

### 1. Scan Targets

These parameters control which processes Hollows Hunter will scan.

| Parameter | Description | Type | Example |
|-----------|-------------|------|---------|
| `/pid` | Scan only processes with specified PIDs | Integer list | `/pid 1234,0xa90` |
| `/pname` | Scan only processes with specified names | String list | `/pname iexplore.exe,firefox.exe` |
| `/ptimes` | Scan only processes created N seconds before HH, or later | Integer | `/ptimes 600` |

Sources: [params_info/params.h:118-137](), [params_info/params.h:156-157](), [params_info/params.h:382-384]()

### 2. Scanner Settings

These parameters control the general behavior of the scanner.

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `/quiet` | Print only the summary, no log during scan | Boolean | `false` |
| `/refl` | Make a process reflection before scan to read inaccessible pages | Boolean | `false` |
| `/cache [D/A/E]` | Control module caching: Disabled, Auto, Enabled | Enum | `A` (Auto) |
| `/loop` | Enable continuous scanning | Boolean | `false` |

**Cache Mode Options:**
- `D` - Cache always disabled
- `A` - Automatically enable cache in continuous scanning mode (default)
- `E` - Cache always enabled

Sources: [params_info/params.h:167-181](), [params_info/params.h:223-224](), [params_info/params.h:274-285](), [params_info/params.h:349-355]()

```mermaid
flowchart LR
    subgraph "Cache Mode Selection"
        direction TB
        CacheParam["cache Parameter"]
        CacheMode["/cache Parameter Mode:
        D: Disabled
        A: Auto (default)
        E: Enabled"]
    end
    
    subgraph "Runtime Behavior"
        direction TB
        A["Auto-Detection Logic"]
        UseCache["Use Cache?"]
    end
    
    subgraph "Scanning Modes"
        Loop["Continuous Scanning
        (/loop)"]
        ETW["ETW Monitoring
        (/etw)"]
        Single["Single Scan"]
    end
    
    CacheParam --> CacheMode
    CacheMode -->|"D (Disabled)"| UseCache
    CacheMode -->|"E (Enabled)"| UseCache
    CacheMode -->|"A (Auto)"| A
    
    A -->|"Loop or ETW enabled"| UseCache
    A -->|"Single scan"| UseCache
    
    Loop --> A
    ETW --> A
    Single --> A
    
    UseCache -->|"Yes"| Speed["Faster scanning,
    Higher memory usage"]
    UseCache -->|"No"| Memory["Lower memory usage,
    Slower scanning"]
```

Sources: [params_info/params.h:467-476](), [hh_params.cpp:10]()

### 3. Scan Exclusions

These parameters allow excluding specific processes or modules from scanning.

| Parameter | Description | Type | Example |
|-----------|-------------|------|---------|
| `/dnet [mode]` | Policy for scanning managed processes (.NET) | Enum | `/dnet 1` |
| `/mignore` | Do not scan modules with specified names | String list | `/mignore kernel32.dll,user32.dll` |
| `/pignore` | Do not scan processes with specified names | String list | `/pignore explorer.exe,conhost.exe` |

Sources: [params_info/params.h:149-154](), [params_info/params.h:214-221](), [params_info/params.h:302-311](), [params_info/params.h:374-378]()

### 4. Scan Options

These parameters control the detection capabilities and scanning depth.

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `/data [mode]` | Set if non-executable pages should be scanned | Enum | Defined by PE-sieve |
| `/iat [mode]` | Scan for IAT hooks | Enum | Defined by PE-sieve |
| `/shellc [mode]` | Detect shellcode implants | Enum | Defined by PE-sieve |
| `/obfusc [mode]` | Detect encrypted content and obfuscated shellcodes | Enum | Defined by PE-sieve |
| `/threads` | Scan threads' callstack for shellcodes | Boolean | `false` |
| `/hooks` | Detect inline hooks and in-memory patches | Boolean | `false` |
| `/pattern [file]` | Set additional shellcode patterns file | String | None |
| `/etw` | Use ETW for real-time monitoring | Boolean | `false` |

Sources: [params_info/params.h:168-171](), [params_info/params.h:248-266](), [params_info/params.h:269-272](), [params_info/params.h:288-297](), [params_info/params.h:299-301](), [params_info/params.h:313-322](), [params_info/params.h:356-366]()

### 5. Dump Options

These parameters control how detected suspicious elements are dumped.

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `/minidmp` | Create a minidump of the full suspicious process | Boolean | `false` |
| `/imp [mode]` | Set ImportTable recovery mode | Enum | Defined by PE-sieve |
| `/dmode [mode]` | Set PE dump mode | Enum | Defined by PE-sieve |
| `/rebase` | Rebase the module to its original base (if known) | Boolean | `false` |

Sources: [params_info/params.h:182-198](), [params_info/params.h:240-246](), [params_info/params.h:324-333](), [params_info/params.h:367-372]()

### 6. Post-Scan Actions

These parameters control what actions to take when suspicious processes are detected.

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `/kill` | Kill processes detected as suspicious | Boolean | `false` |
| `/suspend` | Suspend processes detected as suspicious | Boolean | `false` |

Sources: [params_info/params.h:159-166](), [params_info/params.h:387-389]()

### 7. Output Options

These parameters control output formats and locations.

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `/dir [path]` | Set root directory for output | String | `hollows_hunter.dumps` |
| `/json` | Print the JSON report as the summary | Boolean | `false` |
| `/jlvl [level]` | Level of details in the JSON report | Enum | Defined by PE-sieve |
| `/ofilter [mode]` | Filter the dumped output | Enum | Defined by PE-sieve |
| `/report [mode]` | Define what type of results are reported | Enum | `SHOW_SUSPICIOUS` |
| `/log` | Append each scan summary to the log | Boolean | `false` |
| `/uniqd` | Make a unique timestamped directory for each scan | Boolean | `false` |

Sources: [params_info/params.h:138-146](), [params_info/params.h:162-164](), [params_info/params.h:226-238](), [params_info/params.h:334-336](), [params_info/params.h:339-348]()

## Parameter Flow and Processing

The following diagram illustrates how command-line parameters flow through the system, from parsing to execution:

```mermaid
flowchart TB
    subgraph "Input"
        CommandLine["Command Line Arguments"]
    end
    
    subgraph "Parameter Processing"
        direction TB
        HHParams["HHParams Class"]
        ParamKit["paramkit Library"]
        PEsieveParams["PE-sieve Parameters"]
    end
    
    subgraph "Configuration"
        direction TB
        StructParams["t_hh_params Structure"]
        PEsieveStruct["pesieve::t_params Structure"]
    end
    
    subgraph "Execution"
        Scanner["HHScanner"]
        PESieve["PE-sieve Scanner"]
    end
    
    CommandLine --> HHParams
    HHParams --> ParamKit
    HHParams -->|"fillStruct()"| StructParams
    HHParams -->|"fillPEsieveStruct()"| PEsieveStruct
    
    StructParams --> Scanner
    PEsieveStruct --> PESieve
    
    Scanner --> PESieve
```

Sources: [params_info/params.h:424-477](), [hh_params.h:18-42]()

## Parameter Dependencies

Some parameters have dependencies or interactions with other parameters:

1. **Cache Mode Auto-detection**:
   - When `/cache A` is specified, caching is automatically enabled if `/loop` or `/etw` is used
   - Otherwise, caching is disabled for better memory efficiency

2. **ETW Monitoring**:
   - The `/etw` parameter requires Administrator privileges
   - When using ETW, continuous monitoring is automatically enabled

## Example Command Lines

### Basic Scan
```
hollows_hunter.exe
```
Scans all processes with default settings.

### Targeted Scan with Output
```
hollows_hunter.exe /pid 1234,5678 /hooks /json /dir="C:\Scan_Results"
```
Scans only processes with PIDs 1234 and 5678, detects hooks, and outputs results in JSON format to C:\Scan_Results.

### Continuous Monitoring
```
hollows_hunter.exe /loop /log /uniqd
```
Continuously scans all processes, logs results, and creates a unique directory for each scan.

### Advanced Detection
```
hollows_hunter.exe /hooks /shellc 2 /threads /imp 1 /ofilter 2
```
Performs scanning with hooks detection, statistical shellcode detection, thread scanning, and advanced import recovery.

### ETW-based Monitoring
```
hollows_hunter.exe /etw /kill /json
```
Uses ETW to monitor for suspicious events in real-time, kills suspicious processes, and outputs in JSON format.

Sources: [params_info/params.h:118-389](), [hh_params.h:18-42](), [hh_params.cpp:3-52]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_settings.cpp](etw_settings.cpp)
- [etw_settings.h](etw_settings.h)
- [params_info/params.h](params_info/params.h)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)

</details>



This page provides detailed documentation of the available configuration options in HollowsHunter. These options control the scanner's behavior, including which processes to scan, what detection techniques to use, how to handle suspicious processes, and how to format the output. For information about running HollowsHunter from the command line, see [Command Arguments Reference](#4.1).

## Parameter System Overview

HollowsHunter uses a structured parameter system built on the paramkit library. Configuration parameters are logically organized into seven groups:

```mermaid
flowchart TD
    subgraph "HHParams Parameter System"
        direction TB
        Root["HHParams Class"]
        
        Group1["1. Scan Targets"]
        Group2["2. Scanner Settings"]
        Group3["3. Scan Exclusions"]
        Group4["4. Scan Options"]
        Group5["5. Dump Options"]
        Group6["6. Post-Scan Actions"]
        Group7["7. Output Options"]
        
        Root --> Group1
        Root --> Group2
        Root --> Group3
        Root --> Group4
        Root --> Group5
        Root --> Group6
        Root --> Group7
    end
```

Sources: [params_info/params.h:339-389]()

Parameters are processed in the `HHParams` class, which converts command-line arguments into internal data structures used by the scanner. The primary structures populated are:

- `t_hh_params` - Main HollowsHunter parameters
- `pesieve::t_params` - Parameters passed to the PE-sieve library

```mermaid
flowchart LR
    subgraph "Parameter Flow"
        direction TB
        CLI["Command Line Arguments"]
        ParamKit["paramkit Library"]
        HHParams["HHParams Class"]
        
        StructHH["t_hh_params Structure"]
        StructPE["pesieve::t_params Structure"]
        
        Scanner["HHScanner"]
        PESieve["PE-sieve Library"]
        
        CLI --> ParamKit
        ParamKit --> HHParams
        
        HHParams --"fillStruct()"--> StructHH
        HHParams --"fillPEsieveStruct()"--> StructPE
        
        StructHH --> Scanner
        StructPE --> PESieve
        
        Scanner --> PESieve
    end
```

Sources: [params_info/params.h:424-477](), [params_info/params.h:530-554]()

## Scan Target Options

These options control which processes are selected for scanning.

| Parameter | Command | Description |
|-----------|---------|-------------|
| PID | `pid` | Scan only processes with given PIDs (comma-separated list) |
| Process Name | `pname` | Scan only processes with given names (comma-separated list) |
| Process Times | `ptimes` | Scan only processes created N seconds before HH, or later |

Example:
```
hollows_hunter.exe /pid 1234,5678 
hollows_hunter.exe /pname explorer.exe,firefox.exe
hollows_hunter.exe /ptimes 60
```

Sources: [params_info/params.h:118-138](), [params_info/params.h:156-157]()

## Scanner Settings

These options control the general behavior of the scanner.

| Parameter | Command | Description |
|-----------|---------|-------------|
| Quiet Mode | `quiet` | Print only the summary. Do not log to stdout during scanning |
| Process Reflection | `refl` | Make a process reflection before scan (allows reading inaccessible pages) |
| Cache Mode | `cache` | Module caching mode to speed up scanning |
| Continuous Scanning | `loop` | Enable continuous scanning mode |
| ETW | `etw` | Use Event Tracing for Windows (requires Administrator privileges) |

The cache mode parameter accepts the following values:

| Mode | ID | Description |
|------|-----|-------------|
| Disabled | D | Cache always disabled |
| Auto | A | Automatically enable cache in continuous scanning mode (default) |
| Enabled | E | Cache always enabled |

Sources: [params_info/params.h:223-224](), [params_info/params.h:274-275](), [params_info/params.h:278-286](), [params_info/params.h:171-180]()

## Scan Exclusions

These options control what to exclude from scanning.

| Parameter | Command | Description |
|-----------|---------|-------------|
| .NET Policy | `dnet` | How to handle managed processes (.NET) |
| Modules to Ignore | `mignore` | Do not scan modules with given names (comma-separated list) |
| Processes to Ignore | `pignore` | Do not scan processes with given names (comma-separated list) |

The .NET policy parameter accepts the following values:

| Value | Description |
|-------|-------------|
| `none` | Treat managed processes same as native |
| `skip_mapping` | Skip mapping mismatch (in .NET modules only) |
| `skip_shc` | Skip shellcodes (in all modules within the managed process) |
| `skip_hooks` | Skip hooked modules (in all modules within the managed process) |
| `skip_all` | Skip all the above (mapping, shellcodes, hooks) |

Sources: [params_info/params.h:303-311](), [params_info/params.h:214-221](), [params_info/params.h:149-154]()

## Scan Options

These options control the specific scanning and detection techniques used.

| Parameter | Command | Description |
|-----------|---------|-------------|
| Data Scan | `data` | Control scanning of non-executable pages |
| IAT Scan | `iat` | Scan for IAT hooks |
| Shellcode Detection | `shellc` | Detect shellcode implants (by patterns or statistics) |
| Obfuscation Detection | `obfusc` | Detect encrypted content and obfuscated shellcodes |
| Thread Scanning | `threads` | Scan threads' callstack for shellcodes, including 'sleeping beacons' |
| Hook Detection | `hooks` | Detect inline hooks and in-memory patches |
| Pattern File | `pattern` | Additional shellcode patterns file (SIG format) |

### Shellcode Detection Modes

| Mode | ID | Description |
|------|-----|-------------|
| None | N | Do not detect shellcodes |
| Patterns | P | Detect shellcodes by patterns |
| Statistics | S | Detect shellcodes by statistical analysis |
| Patterns OR Statistics | A | Detect by patterns or statistics (any match) |
| Patterns AND Statistics | B | Detect by patterns and statistics (both must match) |

### Obfuscation Detection Modes

| Mode | ID | Description |
|------|-----|-------------|
| None | N | Do not detect obfuscated areas |
| Strong Encryption | S | Detect areas possibly encrypted with strong encryption |
| Weak Encryption | W | Detect areas with weak encryption (lower entropy, XOR patterns) |
| Any Encryption | A | Detect any possible encryption (strong or weak) |

Sources: [params_info/params.h:313-321](), [params_info/params.h:289-297](), [params_info/params.h:248-256](), [params_info/params.h:259-267](), [params_info/params.h:270-271](), [params_info/params.h:168-170](), [params_info/params.h:299-300]()

## Dump Options

These options control how detected suspicious components are dumped to disk.

| Parameter | Command | Description |
|-----------|---------|-------------|
| Minidump | `minidmp` | Create a minidump of the full suspicious process |
| Import Recovery | `imp` | Set the mode for import table recovery |
| Dump Mode | `dmode` | Control how detected PE files should be dumped |
| Rebase | `rebase` | Rebase the module to its original base (if known) |

### Dump Modes

| Mode | ID | Description |
|------|-----|-------------|
| Auto | A | Autodetect the best dump method (default) |
| Virtual | V | Virtual (as it is in memory, no unmapping) |
| Unmap | U | Unmapped (converted to raw using sections' raw headers) |
| Realign | R | Realigned raw (converted to match virtual format) |

### Import Recovery Modes

| Mode | ID | Description |
|------|-----|-------------|
| None | N | Do not recover imports (default) |
| Auto | A | Autodetect the most suitable mode |
| Unerase | U | Unerase partially damaged import table |
| Rebuild0 | R0 | Rebuild from scratch using only terminated blocks (restrictive) |
| Rebuild1 | R1 | Rebuild using terminated blocks or blocks with >1 thunk |
| Rebuild2 | R2 | Rebuild using all found blocks (aggressive mode) |

Sources: [params_info/params.h:240-242](), [params_info/params.h:182-190](), [params_info/params.h:324-333](), [params_info/params.h:244-245]()

## Post-Scan Actions

These options control what actions are taken when suspicious processes are detected.

| Parameter | Command | Description |
|-----------|---------|-------------|
| Kill | `kill` | Kill processes detected as suspicious |
| Suspend | `suspend` | Suspend processes detected as suspicious |

Sources: [params_info/params.h:159-160](), [params_info/params.h:165-166]()

## Output Options

These options control how scan results are presented and stored.

| Parameter | Command | Description |
|-----------|---------|-------------|
| Output Directory | `dir` | Set root directory for output (default: `hollows_hunter`) |
| JSON Output | `json` | Print JSON report as the summary |
| JSON Level | `jlvl` | Control detail level of JSON report |
| Output Filter | `ofilter` | Filter the dumped output |
| Results Filter | `report` | Define what type of results are reported |
| Log | `log` | Append each scan summary to the log |
| Unique Directory | `uniqd` | Create timestamped directory for each scan |

### Results Filter Options

| Mode | ID | Description |
|------|-----|-------------|
| Suspicious | S | Only suspicious processes (default) |
| Suspicious and Errors | SE | Show suspicious processes and those with scan errors |
| All | L | Show all scanned processes |

### Output Filter Options

| Mode | Description |
|------|-------------|
| Full | No filter: dump everything (default) |
| No Dumps | Don't dump the modified PEs, but save the report |
| No Directory | Don't dump any files |

### JSON Detail Levels

| Level | Description |
|-------|-------------|
| Basic | Basic information (default) |
| Details #1 | Medium detail level |
| Details #2 | Verbose detail level |

Sources: [params_info/params.h:335-336](), [params_info/params.h:226-227](), [params_info/params.h:230-238](), [params_info/params.h:192-200](), [params_info/params.h:202-212](), [params_info/params.h:162-163](), [params_info/params.h:141-146]()

## ETW Configuration

When ETW monitoring is enabled (`/etw`), HollowsHunter reads configuration from an INI file named `HH_ETWProfile.ini`. If this file doesn't exist, a default one is created with all event types enabled.

```mermaid
flowchart LR
    subgraph "ETW Configuration System"
        Config["HH_ETWProfile.ini File"]
        ETWProfile["ETWProfile Class"]
        ETWListeners["ETW Event Listeners"]
        
        Config --> ETWProfile
        ETWProfile --> ETWListeners
        
        subgraph "Events Monitored"
            ProcessStart["Process Creation"]
            ImageLoad["Image Loading"]
            MemAlloc["Memory Allocation"]
            Network["TCP/IP Activity"]
            ObjectMgr["Object Manager"]
        end
        
        ETWListeners --> ProcessStart
        ETWListeners --> ImageLoad
        ETWListeners --> MemAlloc
        ETWListeners --> Network
        ETWListeners --> ObjectMgr
    end
```

The INI file contains the following settings:

| Setting | Default | Description |
|---------|---------|-------------|
| WATCH_PROCESS_START | True | Monitor process creation events |
| WATCH_IMG_LOAD | True | Monitor image (DLL/EXE) loading events |
| WATCH_ALLOCATION | True | Monitor memory allocation events |
| WATCH_TCP_IP | True | Monitor network activity events |
| WATCH_OBJ_MGR | True | Monitor object manager events |

Example INI file content:
```
WATCH_PROCESS_START=True
WATCH_IMG_LOAD=True
WATCH_ALLOCATION=True
WATCH_TCP_IP=True
WATCH_OBJ_MGR=True
```

Sources: [etw_settings.h:1-60](), [etw_settings.cpp:1-182]()

## Configuration Examples

Here are some common configuration examples for different use cases:

### Basic Scan
```
hollows_hunter.exe
```
This runs a basic scan with default settings, scanning all processes and reporting suspicious findings.

### Targeted Scan
```
hollows_hunter.exe /pname explorer.exe,chrome.exe /hooks
```
This scans only Explorer and Chrome processes, with hook detection enabled.

### Thorough Scan
```
hollows_hunter.exe /hooks /iat unfiltered /shellc A /threads /obfusc A
```
This enables comprehensive detection capabilities: hook detection, IAT scanning, shellcode detection (by patterns or statistics), thread scanning, and obfuscation detection.

### Live Monitoring
```
hollows_hunter.exe /loop /etw /cache E /json /log
```
This enables continuous monitoring with ETW events, caching enabled, JSON output, and logging to file.

### Forensic Analysis
```
hollows_hunter.exe /dmode V /imp A /minidmp /json /jlvl details2 /uniqd
```
This configures HollowsHunter for forensic analysis with virtual memory dumps, import table recovery, process minidumps, detailed JSON output, and unique output directories.

### Remediation Mode
```
hollows_hunter.exe /hooks /shellc A /suspend /log
```
This enables hook and shellcode detection, suspends suspicious processes, and logs results.

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_report.cpp](hh_report.cpp)
- [hh_report.h](hh_report.h)
- [term_util.cpp](term_util.cpp)
- [term_util.h](term_util.h)

</details>



This page documents the different output formats available in hollows_hunter for reporting scan results. The system provides structured ways to present scan findings both as human-readable text and machine-parseable JSON. For information about configuring which output formats to use, see [Configuration Options](#4.2).

## Overview of Output Systems

Hollows_hunter provides two primary output formats:

1. **Text Output** - Human-readable formatted text suitable for console display or log files
2. **JSON Output** - Machine-readable structured data suitable for automated processing

Both formats are implemented through the `HHScanReport` class, which collects and organizes scan results from PE-sieve before formatting them for output.

```mermaid
flowchart TD
    subgraph "Results Collection"
        ScanReport["HHScanReport"]
        PEReport["pesieve::t_report"]
        ScanReport -.collects.-> PEReport
    end
    
    subgraph "Output Formats"
        TextOutput["Text Output
        (toString method)"]
        JSONOutput["JSON Output
        (toJSON method)"]
    end
    
    subgraph "Filtering"
        ResultsFilter["pesieve::t_results_filter
        Controls which processes appear
        in the output"]
    end
    
    ScanReport --> TextOutput
    ScanReport --> JSONOutput
    ResultsFilter --> TextOutput
    ResultsFilter --> JSONOutput
```

Sources: [hh_report.h:12-88](), [hh_report.cpp:19-30]()

## Text Output Format

The text output format is designed for human readability, providing a clear summary of scan results with appropriate indentation and grouping. This format is generated by the `HHScanReport::toString` method.

### Structure and Components

The text output includes the following sections:

1. **Summary Header** - A divider line followed by the "SUMMARY:" heading
2. **Scan Metadata** - When the scan was performed and how long it took
3. **Total Scanned** - The number of processes successfully scanned
4. **List of Scanned** (optional) - Details of all scanned processes
5. **Total Suspicious** (if any) - The number of suspicious processes found
6. **List of Suspicious** (if any) - Details of each suspicious process
7. **Total Failed** (if any) - The number of processes that failed to scan

```mermaid
flowchart TD
    subgraph "Text Output Components"
        SummaryHeader["Summary Header"]
        ScanMeta["Scan Metadata"]
        TotalScanned["Total Scanned Count"]
        ScannedList["List of Scanned Processes"]
        SuspiciousCount["Suspicious Count"]
        SuspiciousList["List of Suspicious Processes"]
        FailedCount["Failed Count"]
    end
    
    subgraph "HHScanReport"
        ToString["toString method"]
        ReportsToString["reportsToString method"]
    end
    
    ToString --> SummaryHeader
    ToString --> ScanMeta
    ToString --> TotalScanned
    ToString --> ScannedList
    ToString --> SuspiciousCount
    ToString --> SuspiciousList
    ToString --> FailedCount
    
    ScannedList -.calls.-> ReportsToString
    SuspiciousList -.calls.-> ReportsToString
```

Sources: [hh_report.cpp:170-197](), [hh_report.cpp:32-72]()

### Example Text Output

The text output follows this format:

```
--------
SUMMARY:
Scan at: 2023-04-20 15:30:45 (1682000445)
Finished scan in: 1234 ms. = 1.234 sec.
[*] Total scanned: 78
[+] List of scanned: 
[0]: PID: 1234, Name: example.exe
[1]: PID: 2345, Name: system_process.exe
...
[*] Total suspicious: 2
[+] List of suspicious: 
[0]: PID: 3456, Name: suspicious_process.exe
[1]: PID: 4567, Name: infected_app.exe
[*] Total failed: 1
```

Sources: [hh_report.cpp:170-197]()

## JSON Output Format

The JSON output format provides a structured representation of scan results, making it suitable for programmatic processing and integration with other security tools. This format is generated by the `HHScanReport::toJSON` method.

### Structure and Schema

The JSON output has the following structure:

1. **Scan Metadata**
   - `scan_date_time` - Human-readable date and time
   - `scan_timestamp` - Unix timestamp
   - `scan_time_ms` - Scan duration in milliseconds

2. **Summary Counts**
   - `scanned_count` - Number of successfully scanned processes
   - `failed_count` - Number of processes that failed to scan
   - `suspicious_count` - Number of suspicious processes

3. **Suspicious Processes List** (if any suspicious processes were found)
   - Array of objects with detailed information about each suspicious process

```mermaid
flowchart TD
    subgraph "JSON Structure"
        Root["JSON Root Object"]
        Metadata["Scan Metadata
        - scan_date_time
        - scan_timestamp
        - scan_time_ms"]
        
        Counts["Summary Counts
        - scanned_count
        - failed_count
        - suspicious_count"]
        
        SuspiciousList["suspicious[] Array"]
        
        SuspProcess["Suspicious Process Object
        - pid
        - is_managed
        - name
        - replaced
        - hdr_modified
        - patched (optional)
        - iat_hooked (optional)
        - implanted_pe
        - implanted_shc
        - unreachable_file
        - other"]
    end
    
    Root --> Metadata
    Root --> Counts
    Root --> SuspiciousList
    SuspiciousList --> SuspProcess
```

Sources: [hh_report.cpp:124-154](), [hh_report.cpp:74-122]()

### Suspicious Process Details

Each suspicious process in the JSON output includes detailed information about why it was flagged:

| Field | Description |
|-------|-------------|
| `pid` | Process ID number |
| `is_managed` | Whether the process is a .NET managed process |
| `name` | Process executable name |
| `replaced` | Count of replaced/hollowed modules |
| `hdr_modified` | Count of modules with modified headers |
| `patched` | Count of modules with patched/hooked code (if hook scanning enabled) |
| `iat_hooked` | Count of modules with IAT hooks (if IAT scanning enabled) |
| `implanted_pe` | Count of implanted PE modules |
| `implanted_shc` | Count of implanted shellcode regions |
| `unreachable_file` | Count of modules with unreachable files on disk |
| `other` | Count of other suspicious indicators |

Sources: [hh_report.cpp:74-122]()

### Example JSON Output

```json
{
  "scan_date_time" : "2023-04-20 15:30:45",
  "scan_timestamp" : 1682000445,
  "scan_time_ms" : 1234,
  "scanned_count" : 78,
  "failed_count" : 1,
  "suspicious_count" : 2,
  "suspicious" : [
    {
      "pid" : 3456,
      "is_managed" : 0,
      "name" : "suspicious_process.exe",
      "replaced" : 1,
      "hdr_modified" : 0,
      "patched" : 2,
      "iat_hooked" : 1,
      "implanted_pe" : 0,
      "implanted_shc" : 1,
      "unreachable_file" : 0,
      "other" : 0
    },
    {
      "pid" : 4567,
      "is_managed" : 0,
      "name" : "infected_app.exe",
      "replaced" : 0,
      "hdr_modified" : 1,
      "patched" : 0,
      "iat_hooked" : 0,
      "implanted_pe" : 1,
      "implanted_shc" : 0,
      "unreachable_file" : 0,
      "other" : 0
    }
  ]
}
```

Sources: [hh_report.cpp:124-154]()

## Output Filtering

Both text and JSON outputs support filtering to control which processes are included in the results. Filtering is based on the `pesieve::t_results_filter` enumeration, which can be combined using bitwise operations.

### Available Filters

| Filter | Description |
|--------|-------------|
| `SHOW_NONE` | Show no results |
| `SHOW_SUSPICIOUS` | Show suspicious processes |
| `SHOW_NOT_SUSPICIOUS` | Show non-suspicious processes |
| `SHOW_ERRORS` | Show processes that failed to scan |
| `SHOW_ALL` | Show all processes |
| `SHOW_SUCCESSFUL_ONLY` | Show only successfully scanned processes |

The filter values are passed to the `toString` method for text output and affect what sections are included in the report.

```mermaid
flowchart LR
    subgraph "Filter Types"
        None["SHOW_NONE"]
        Suspicious["SHOW_SUSPICIOUS"]
        NotSuspicious["SHOW_NOT_SUSPICIOUS"]
        Errors["SHOW_ERRORS"]
        All["SHOW_ALL"]
        SuccessOnly["SHOW_SUCCESSFUL_ONLY"]
    end
    
    subgraph "Filter Application"
        rfilter["t_results_filter Parameter"]
        countReports["countReports Method"]
        toString["toString Method"]
        reportsToString["reportsToString Method"]
    end
    
    rfilter --> countReports
    rfilter --> toString
    rfilter --> reportsToString
    
    countReports -.evaluates.-> None
    countReports -.evaluates.-> Suspicious
    countReports -.evaluates.-> NotSuspicious
    countReports -.evaluates.-> Errors
    countReports -.evaluates.-> All
    countReports -.evaluates.-> SuccessOnly
```

Sources: [hh_report.h:39-67](), [hh_report.cpp:32-72]()

## Terminal Display Features

When outputting text to the console, hollows_hunter includes support for color-coded output to highlight important information. This functionality is provided by the utility functions in `term_util.h` and `term_util.cpp`.

### Color Coding

The terminal utilities provide the following capabilities:

1. **Get current color** - Retrieve the current console text attributes
2. **Set color** - Change the console text color
3. **Print in color** - Print specific text in a designated color

The color coding system supports various foreground and background color combinations, with predefined constants for common combinations like warning and error messages.

```mermaid
flowchart TD
    subgraph "Terminal Utilities"
        GetColor["get_current_color
        Get current terminal color"]
        
        SetColor["set_color
        Change terminal color"]
        
        PrintColor["print_in_color
        Print text in specific color"]
    end
    
    subgraph "Color Constants"
        NormalColors["Standard Colors
        BLACK, RED, GREEN, etc."]
        
        CombinedColors["Combined Colors
        YELLOW_ON_BLACK
        RED_ON_BLACK"]
    end
    
    PrintColor --> SetColor
    SetColor --> GetColor
    PrintColor -.uses.-> CombinedColors
    CombinedColors -.derived from.-> NormalColors
```

Sources: [term_util.h:1-40](), [term_util.cpp:11-40]()

## Implementation Details

The output formatting system is implemented through several key methods in the `HHScanReport` class:

1. **`toString`** - Formats the entire report as text
2. **`reportsToString`** - Formats the list of processes as text
3. **`toJSON`** - Formats the entire report as JSON
4. **`reportsToJSON`** - Formats the list of suspicious processes as JSON

These methods work with internal data structures in the `HHScanReport` class:

- **`pidToReport`** - Maps process IDs to their PE-sieve scan reports
- **`pidToName`** - Maps process IDs to their executable names
- **`suspicious`** - List of PIDs identified as suspicious
- **`failed`** - List of PIDs that failed to scan

The output system acts as the final stage in hollows_hunter's workflow, presenting the results of scanning in a format that can be easily understood by humans or processed by other security tools.

Sources: [hh_report.h:68-87]()

---

# Page: Technical Details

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

# Page: PE-sieve Integration

# PE-sieve Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [hh_scanner.cpp](hh_scanner.cpp)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)

</details>



This document details how hollows_hunter integrates with the PE-sieve library for process scanning and memory analysis. PE-sieve is a powerful tool that detects process hollowing and other in-memory malware, which hollows_hunter leverages as its core scanning engine. This page explains the architecture of this integration, parameter mapping, scan flow, and result processing.

For information about detection methods, see [Detection Methods](#5.3). For details on the full process memory analysis, see [Process Memory Analysis](#5.2).

## 1. Integration Architecture

PE-sieve is integrated into hollows_hunter as a Git submodule, allowing the code to be maintained separately while being tightly coupled with hollows_hunter. This architecture enables hollows_hunter to focus on process enumeration, filtering, and reporting, while delegating the actual memory scanning to PE-sieve.

```mermaid
flowchart TD
    subgraph "hollows_hunter"
        HHScanner["HHScanner"]
        HHParams["HHParams"]
        HHReport["HHScanReport"]
    end
    
    subgraph "PE-sieve"
        PESieve_scan["PESieve_scan()"]
        pesieve_params["pesieve::t_params"]
        pesieve_report["pesieve::t_report"]
    end
    
    HHParams -->|"configures"| HHScanner
    HHParams -->|"maps to"| pesieve_params
    
    HHScanner -->|"calls"| PESieve_scan
    PESieve_scan -->|"returns"| pesieve_report
    pesieve_report -->|"aggregated in"| HHReport
```

Sources: [.gitmodules:1-3](), [hh_scanner.cpp:325-326]()

## 2. Parameter Mapping

Hollows_hunter has its own parameter system (`t_hh_params`) that includes PE-sieve parameters (`pesieve::t_params`) as a member. When a scan is initiated, the PE-sieve parameters are properly configured and passed to the PE-sieve scanning function.

```mermaid
flowchart LR
    subgraph "hollows_hunter Parameters"
        hh_args["t_hh_params"]
        pesieve_args["hh_args.pesieve_args"]
    end
    
    subgraph "PE-sieve Parameters"
        pe_params["pesieve::t_params"]
        pid["pid"]
        output_dir["output_dir"]
        dump_mode["dump_mode"]
        scan_mode["scan_mode"]
        iat_scan_mode["iat_scan_mode"]
        data_scan_mode["data_scan_mode"]
        shellc_mode["shellc_mode"]
    end
    
    hh_args -->|"contains"| pesieve_args
    pesieve_args -->|"passed to"| pe_params
    
    pe_params -->|"configured with"| pid
    pe_params -->|"configured with"| output_dir
    pe_params -->|"configured with"| dump_mode
    pe_params -->|"configured with"| scan_mode
    pe_params -->|"configured with"| iat_scan_mode
    pe_params -->|"configured with"| data_scan_mode
    pe_params -->|"configured with"| shellc_mode
```

Sources: [hh_scanner.cpp:122-124](), [hh_scanner.cpp:322-325]()

### 2.1 Parameter Translation Functions

The codebase includes a set of utility functions in `pe_sieve_params_info.cpp` that translate PE-sieve parameter values to human-readable descriptions. These functions are used primarily for documentation and help text display.

| Translation Function | Purpose |
|----------------------|---------|
| `translate_dump_mode` | Explains the PE dump format modes |
| `translate_out_filter` | Translates output filtering options |
| `translate_results_filter` | Describes result filtering levels |
| `translate_imprec_mode` | Explains import recovery modes |
| `translate_iat_scan_mode` | Describes IAT scanning modes |
| `translate_dotnet_policy` | Explains .NET handling policies |
| `translate_shellc_mode` | Describes shellcode detection modes |
| `translate_obfusc_mode` | Explains obfuscation detection modes |

Sources: [params_info/pe_sieve_params_info.cpp:5-200]()

## 3. Scan Process Flow

The scan process flow illustrates how hollows_hunter uses PE-sieve to scan running processes.

```mermaid
sequenceDiagram
    participant HHS as "HHScanner"
    participant ProcessEnum as "Process Enumeration"
    participant Filter as "Process Filter"
    participant PES as "PE-sieve"
    participant Report as "HHScanReport"
    
    HHS->>HHS: Initialize scan
    HHS->>HHS: initOutDir(scan_time, pesieve_args)
    HHS->>Report: Create new HHScanReport
    HHS->>ProcessEnum: CreateToolhelp32Snapshot
    
    loop For each process
        ProcessEnum->>HHS: Process information (PID, name)
        HHS->>Filter: shouldScanProcess(pid, exe_file)
        
        alt Process should be scanned
            HHS->>HHS: Configure pesieve_args.pid
            HHS->>PES: PESieve_scan(pesieve_args)
            PES-->>HHS: pesieve::t_report
            HHS->>Report: appendReport(report, exe_file)
            HHS->>HHS: printSingleReport(report)
        end
    end
    
    HHS->>Report: setEndTick(time)
    HHS->>HHS: summarizeScan(report)
```

Sources: [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333](), [hh_scanner.cpp:335-346]()

### 3.1 Process Scanning Function

The core scanning function is `scanNextProcess` in the HHScanner class, which:

1. Checks if a process should be scanned based on filtering criteria
2. Configures PE-sieve parameters for the specific process
3. Calls `PESieve_scan` to perform the actual scan
4. Processes the scan report

This is the primary point of integration with PE-sieve, where hollows_hunter passes control to PE-sieve for the actual memory analysis.

Sources: [hh_scanner.cpp:303-333]()

## 4. Result Processing

After PE-sieve completes a scan, hollows_hunter processes the results through several steps:

1. **Scan Report Aggregation**: Individual process scan reports from PE-sieve are collected into the `HHScanReport` object
2. **Report Printing**: Results are displayed in the console with appropriate formatting
3. **Output Generation**: Comprehensive reports can be saved as text or JSON files
4. **Action Execution**: Optional actions can be taken on suspicious processes (suspend/kill)

```mermaid
flowchart TD
    subgraph "PE-sieve Results"
        pesieve_report["pesieve::t_report"]
    end
    
    subgraph "hollows_hunter Processing"
        appendReport["appendReport()"]
        printSingleReport["printSingleReport()"]
        summarizeScan["summarizeScan()"]
        suspend_kill["suspend/kill actions"]
    end
    
    subgraph "Output Options"
        console["Console Output"]
        json_file["JSON Report"]
        log_file["Log File"]
        dump_files["Process Dumps"]
    end
    
    pesieve_report -->|"processed by"| appendReport
    appendReport -->|"displays"| printSingleReport
    appendReport -->|"aggregates to"| summarizeScan
    
    summarizeScan -->|"writes to"| console
    summarizeScan -->|"writes to"| json_file
    summarizeScan -->|"writes to"| log_file
    summarizeScan -->|"triggers"| suspend_kill
    
    pesieve_report -->|"may generate"| dump_files
```

Sources: [hh_scanner.cpp:326-328](), [hh_scanner.cpp:362-397]()

### 4.1 Report Visualization

Hollows_hunter enhances PE-sieve's reporting by adding color-coding and additional context:

- Processes with mapping mismatches are highlighted in yellow
- Processes with replacements or implants are highlighted in red
- .NET processes are specially marked with a distinct color and label

Sources: [hh_scanner.cpp:229-268]()

## 5. PE-sieve Configuration Options

PE-sieve provides numerous configuration options that can be controlled through hollows_hunter. The most important options include:

| Option Category | Description | PE-sieve Parameter |
|-----------------|-------------|-------------------|
| Dump Mode | Controls how detected modules are dumped | `dump_mode` |
| IAT Scanning | Controls scanning for IAT hooks | `iat_scan_mode` |
| Shellcode Detection | Controls shellcode detection methods | `shellc_mode` |
| .NET Handling | Controls special handling for .NET processes | `dotnet_policy` |
| Data Scanning | Controls scanning of non-executable memory | `data_scan_mode` |
| Import Recovery | Controls recovery of import tables | `imprec_mode` |

These options can be fine-tuned in hollows_hunter to optimize the scanning process for specific scenarios.

Sources: [params_info/pe_sieve_params_info.cpp:5-200]()

## 6. Integration Implementation Details

The actual integration with PE-sieve happens in the `scanNextProcess` method of the `HHScanner` class:

```cpp
t_single_scan_status HHScanner::scanNextProcess(DWORD pid, WCHAR* exe_file, HHScanReport &my_report)
{
    // ... [Process filtering code]
    
    // Configure PE-sieve parameters
    pesieve::t_params &pesieve_args = this->hh_args.pesieve_args;
    pesieve_args.pid = pid;
    
    // Call PE-sieve scan function
    pesieve::t_report report = PESieve_scan(pesieve_args);
    
    // Process the report
    my_report.appendReport(report, exe_file);
    
    // ... [Report processing code]
}
```

The integration is intentionally kept minimal and focused, with hollows_hunter primarily responsible for process enumeration, filtering, and report aggregation, while PE-sieve handles the complex memory analysis tasks.

Sources: [hh_scanner.cpp:303-333]()

---

Through this integration architecture, hollows_hunter leverages the specialized capabilities of PE-sieve while adding its own process enumeration, filtering, and reporting capabilities. This separation of concerns allows each component to focus on its strengths, resulting in a powerful system for detecting in-memory malware.

---

# Page: Process Memory Analysis

# Process Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_scanner.cpp](hh_scanner.cpp)
- [util/ntddk.h](util/ntddk.h)
- [util/process_privilege.cpp](util/process_privilege.cpp)
- [util/process_privilege.h](util/process_privilege.h)
- [util/suspend.cpp](util/suspend.cpp)
- [util/suspend.h](util/suspend.h)

</details>



## Purpose and Scope

This page describes how hollows_hunter analyzes process memory to detect malicious code and potentially compromised processes. It covers the mechanisms for process discovery, memory access, analysis techniques, and post-analysis actions. For information about the detection methods used to identify specific types of malicious activity, see [Detection Methods](#5.3). For details on PE-sieve integration, see [PE-sieve Integration](#5.1).

## Process Memory Analysis Workflow

Process memory analysis in hollows_hunter follows a structured workflow from process discovery to potential remediation actions. The system utilizes Windows APIs to enumerate processes, applies filtering to determine which processes should be scanned, and then leverages PE-sieve for deep memory analysis.

```mermaid
flowchart TD
    subgraph "Process Discovery"
        A["CreateToolhelp32Snapshot"] --> B["Process32First/Process32Next"]
        B --> C["Process Filtering"]
    end

    subgraph "Analysis"
        C --> D["Memory Access"]
        D --> E["PE-sieve Scanner"]
        E --> F["Report Generation"]
    end

    subgraph "Post-Analysis Actions"
        F --> G{"Suspicious?"}
        G -- "Yes" --> H["Optional Actions"]
        H --> I["Suspend Process"]
        H --> J["Terminate Process"]
        G -- "No" --> K["Log Clean Result"]
    end
```

Sources: [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333]()

## Process Discovery and Filtering

Hollows_hunter uses the Windows Tool Help Library to enumerate running processes. The system captures a snapshot of all running processes and iterates through them to identify candidates for scanning.

```mermaid
flowchart TD
    A["CreateToolhelp32Snapshot"] --> B["Process32First"]
    B --> C["shouldScanProcess"]
    C -- "SSCAN_READY" --> D["Scan Process"]
    C -- "SSCAN_IGNORED" --> E["Count as Ignored"]
    C -- "SSCAN_NOT_MATCH" --> F["Count as Filtered"]
    G["Process32Next"] --> |"Next Process"| C
    D --> G
    E --> G
    F --> G
```

Sources: [hh_scanner.cpp:186-227](), [hh_scanner.cpp:271-301]()

### Process Filtering Criteria

Hollows_hunter applies several filtering criteria to determine which processes should be scanned:

| Criterion | Description | Implementation |
|-----------|-------------|----------------|
| Creation Time | Optionally skip processes created before a specific time | Compares process start time with scanner init time |
| Process Name | Include or exclude processes by name | Checks against names_list or ignored_names_list |
| Process ID | Scan specific PIDs | Checks against pids_list |

The filtering logic is implemented in the `shouldScanProcess` method which returns one of three status codes:

- `SSCAN_READY`: Process should be scanned
- `SSCAN_IGNORED`: Process is in the ignore list
- `SSCAN_NOT_MATCH`: Process doesn't match filter criteria

Sources: [hh_scanner.cpp:271-301]()

## Memory Analysis Process

Once a process is selected for scanning, hollows_hunter performs deep memory analysis using the following steps:

### 1. Scanning a Single Process

The `scanNextProcess` method handles the analysis of individual processes:

```mermaid
sequenceDiagram
    participant S as "HHScanner"
    participant F as "shouldScanProcess"
    participant P as "PE-sieve"
    participant R as "HHScanReport"
    
    S->>F: Check if process should be scanned
    F-->>S: Return SSCAN_READY/SSCAN_IGNORED/SSCAN_NOT_MATCH
    
    alt Process should be scanned
        S->>P: PESieve_scan(process)
        P-->>S: Return scan report
        S->>R: Append report
        S->>S: Print single report
    end
```

Sources: [hh_scanner.cpp:303-333]()

### 2. PE-sieve Integration

The actual memory analysis is performed by PE-sieve, which is configured through parameters passed by hollows_hunter. PE-sieve examines various aspects of process memory to detect signs of tampering:

- Code implants
- Hook detection
- Replaced/injected modules
- Relocated/unmapped code

Sources: [hh_scanner.cpp:325-326]()

## Process Memory Access Mechanisms

Hollows_hunter uses several Windows API functions to access and analyze process memory:

| API/Function | Purpose |
|--------------|---------|
| OpenProcess | Obtains a handle to the target process |
| ReadProcessMemory | Reads data from process memory (used by PE-sieve) |
| VirtualQueryEx | Enumerates memory regions (used by PE-sieve) |
| GetModuleFileNameEx | Retrieves module information |

To ensure sufficient access rights for memory analysis, hollows_hunter can be configured to enable debug privileges, which allows it to access protected processes.

Sources: [util/process_privilege.cpp:71-91]()

## Post-Analysis Actions

After scanning processes, hollows_hunter can take actions on processes identified as suspicious:

### Suspension of Suspicious Processes

When enabled through the `suspend_suspicious` parameter, hollows_hunter can freeze suspicious processes to prevent further damage:

```mermaid
flowchart TD
    A["suspend_suspicious"] --> B["For each suspicious PID"]
    B --> C["OpenProcess with PROCESS_ALL_ACCESS"]
    C --> D["GetProcAddress for NtSuspendProcess"]
    D --> E["Call NtSuspendProcess"]
```

Sources: [util/suspend.cpp:7-27]()

### Termination of Malicious Processes

If configured with the `kill_suspicious` parameter, hollows_hunter can terminate suspicious processes:

```mermaid
flowchart TD
    A["kill_suspicious"] --> B["For each suspicious PID"]
    B --> C["Check if process is associated"]
    C -- "Not associated" --> D["OpenProcess with PROCESS_TERMINATE"]
    D --> E["TerminateProcess"]
```

The system checks if processes are associated with the current process (parent/child/sibling) to avoid terminating critical system processes.

Sources: [hh_scanner.cpp:392-397](), [util/suspend.cpp:51-74]()

## Reporting and Output

After analyzing process memory, hollows_hunter generates reports on its findings:

| Report Type | Description | Output |
|-------------|-------------|--------|
| Console Output | Immediate feedback on suspicious processes | Standard output |
| JSON Summary | Structured data about suspicious processes | Optional file |
| Log File | Running log of all scan results | Optional file |

For suspicious processes, additional information is displayed, such as whether the process is a .NET application or if it contains implanted code.

Sources: [hh_scanner.cpp:229-269](), [hh_scanner.cpp:362-398]()

## Process Memory Analysis Timeline

The following diagram illustrates the temporal sequence of operations during a process memory analysis scan:

```mermaid
sequenceDiagram
    participant U as "User"
    participant HH as "HollowsHunter"
    participant S as "HHScanner"
    participant PE as "PE-sieve"
    participant P as "Windows Process"
    
    U->>HH: Start scan
    activate HH
    HH->>S: Create scanner
    activate S
    S->>S: Get current time (initTime)
    S->>S: Init output directory
    S->>S: Create report
    
    S->>P: CreateToolhelp32Snapshot
    activate P
    P-->>S: Process snapshot
    
    loop For each process
        S->>S: Filter process
        alt Process passes filters
            S->>PE: PESieve_scan
            activate PE
            PE->>P: Analyze memory regions
            P-->>PE: Memory data
            PE-->>S: Scan results
            deactivate PE
            S->>S: Update report
        end
    end
    deactivate P
    
    alt Suspicious processes found
        S->>P: Optional: Suspend or Kill
    end
    
    S->>S: Summarize results
    S-->>HH: Return report
    deactivate S
    HH-->>U: Display results
    deactivate HH
```

Sources: [hh_scanner.cpp:335-346](), [hh_scanner.cpp:362-398]()

## Considerations for Memory Analysis

When performing process memory analysis, hollows_hunter takes several architectural considerations into account:

### Bitness Compatibility

The scanner checks whether it's running as a 32-bit process in a WOW64 environment. A 32-bit scanner cannot fully analyze 64-bit processes due to architectural limitations. If a partial scan is performed on a 64-bit process from a 32-bit scanner, this is noted in the output.

Sources: [hh_scanner.cpp:131-139](), [hh_scanner.cpp:243-251]()

### Access Rights

To properly analyze process memory, hollows_hunter requires sufficient access rights to target processes. This may require:

1. Running with administrative privileges
2. Enabling debug privileges via `set_debug_privilege`

Without proper access rights, some processes may be inaccessible for scanning, particularly system processes.

Sources: [util/process_privilege.cpp:71-91]()

## Conclusion

Process memory analysis in hollows_hunter provides a comprehensive approach to detecting malicious code by examining running processes. By combining efficient process discovery, targeted filtering, and detailed memory inspection via PE-sieve, the system can identify sophisticated attacks including code injection, process hollowing, and other memory manipulation techniques.

---

# Page: Detection Methods

# Detection Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_scanner.cpp](hh_scanner.cpp)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)

</details>



This page documents the specific detection methods and techniques used by hollows_hunter to identify malicious code in running processes. It explains how the system identifies processes for scanning and the various detection mechanisms employed to find signs of tampering, code injection, or process hollowing. For information about process memory analysis implementation details, see [Process Memory Analysis](#5.2).

## Process Selection and Filtering

Before detection methods are applied, hollows_hunter employs a filtering system to determine which processes should be scanned. This filtering occurs in the `shouldScanProcess` function.

```mermaid
flowchart TD
    ProcessList["Process List from ToolHelp API"] --> FilterByTime["Time-based Filter"]
    FilterByTime --> FilterByName["Name-based Filter"]
    FilterByName --> FilterByPID["PID-based Filter"]
    FilterByPID --> FilterByIgnored["Ignored Process Filter"]
    FilterByIgnored --> ScanEligibleProcess["Scan-eligible Process"]
    
    FilterByTime -- "Process too old" --> Skip["Skip Process"]
    FilterByName -- "Not in whitelist" --> Skip
    FilterByPID -- "Not in PID list" --> Skip
    FilterByIgnored -- "In ignore list" --> Skip
```

The filtering system applies these criteria in sequence:

1. **Time-based filtering**: Processes started before a specified time window can be excluded from scanning
2. **Name-based filtering**: If a names list is provided, only processes matching those names are scanned
3. **PID-based filtering**: If a PID list is provided, only processes matching those PIDs are scanned
4. **Ignored process filtering**: Processes with names matching the ignored list are excluded

Sources: [hh_scanner.cpp:271-301]()

## Detection Workflow

The main detection workflow combines the process filtering with PE-sieve scanning capabilities to identify suspicious processes.

```mermaid
flowchart TD
    Start["Start Scan"] --> EnumProc["Enumerate Processes via ToolHelp API"]
    EnumProc --> ProcessLoop["For Each Process"]
    
    ProcessLoop --> FilterProcess["Filter Process"]
    FilterProcess --> IsEligible{"Is Eligible?"}
    
    IsEligible -- "No" --> NextProcess["Next Process"]
    NextProcess --> ProcessLoop
    
    IsEligible -- "Yes" --> ScanProcess["Scan Process with PE-sieve"]
    ScanProcess --> CollectResults["Collect Results"]
    CollectResults --> ReportGeneration["Generate Reports"]
    CollectResults --> NextProcess
    
    ProcessLoop -- "All Processes Scanned" --> PrintStats["Print Scan Statistics"]
    PrintStats --> End["End Scan"]
```

The core of the detection happens in the PE-sieve scan step, which applies multiple detection methods to identify malicious code.

Sources: [hh_scanner.cpp:186-227](), [hh_scanner.cpp:303-333]()

## PE-sieve Detection Methods

Hollows_hunter leverages the PE-sieve library for the actual detection work. PE-sieve uses several methods to identify malicious code in process memory.

```mermaid
flowchart LR
    Process["Target Process"] --> PESieveScanner["PE-sieve Scanner"]
    
    subgraph "PE-sieve Detection Methods"
        IAT["IAT Hook Detection"]
        CodeInjection["Code Injection Detection"]
        ShellcodeDetection["Shellcode Detection"]
        ObfuscationDetection["Obfuscation Detection"]
        DotNetDetection[".NET-specific Detection"]
        DataScan["Non-executable Data Scanning"]
    end
    
    PESieveScanner --> IAT
    PESieveScanner --> CodeInjection
    PESieveScanner --> ShellcodeDetection
    PESieveScanner --> ObfuscationDetection
    PESieveScanner --> DotNetDetection
    PESieveScanner --> DataScan
    
    IAT --> Results["Scan Results"]
    CodeInjection --> Results
    ShellcodeDetection --> Results
    ObfuscationDetection --> Results
    DotNetDetection --> Results
    DataScan --> Results
```

Sources: [params_info/pe_sieve_params_info.cpp:1-202]()

### IAT Hook Detection

IAT (Import Address Table) hooks are a common technique used by malware to intercept API calls. The IAT scanning module can operate in several modes:

| Mode | Description |
|------|-------------|
| None | Do not scan for IAT hooks (default) |
| Clean System Filtered | Scan IAT, filter hooks that lead to unpatched system modules |
| All System Filtered | Scan IAT, filter hooks that lead to any system module |
| Unfiltered | Scan for IAT hooks, report all findings |

The IAT hook detection identifies redirected imports that point to unexpected memory locations, which may indicate that a malicious component has patched the IAT to intercept API calls.

Sources: [params_info/pe_sieve_params_info.cpp:78-91]()

### Shellcode Detection

Shellcode detection identifies executable code injected into a process's memory space. The detection can use two primary methods, which can be combined:

| Mode | Description |
|------|-------------|
| None | Do not detect shellcodes |
| Patterns | Detect shellcodes by signature patterns |
| Stats | Detect shellcodes by statistical analysis |
| Patterns OR Stats | Detect shellcodes by patterns or stats (any match) |
| Patterns AND Stats | Detect shellcodes by patterns and stats (both must match) |

Pattern-based detection looks for known shellcode signatures, while statistical analysis examines code characteristics to identify potential shellcodes even if they don't match known patterns.

Sources: [params_info/pe_sieve_params_info.cpp:138-153]()

### Obfuscation Detection

Obfuscation detection targets areas of memory that may contain encrypted or obfuscated malicious code:

| Mode | Description |
|------|-------------|
| None | Do not detect obfuscated areas |
| Strong Encryption | Detect areas likely encrypted with strong encryption |
| Weak Encryption | Detect areas with possible weak encryption (lower entropy, XOR patterns) |
| Any | Detect any possible encryption (strong or weak) |

This detection method is particularly useful for identifying packed or encrypted malware that may be hiding its true functionality.

Sources: [params_info/pe_sieve_params_info.cpp:155-180]()

### Data Scanning

Data scanning examines non-executable memory regions, which can sometimes contain malicious code or data:

| Mode | Description |
|------|-------------|
| None | Do not scan non-executable pages |
| .NET | Scan non-executable pages in .NET applications |
| If no DEP | Scan non-executable pages if DEP is disabled (or if .NET) |
| Always | Scan non-executable pages unconditionally |
| Include Inaccessible | Scan all non-executable pages and inaccessible pages (in reflection mode) |
| Inaccessible Only | Scan only inaccessible pages (works in reflection mode only) |

This capability is particularly important for detecting malware that stores malicious code in data sections to evade detection.

Sources: [params_info/pe_sieve_params_info.cpp:183-200]()

### .NET-specific Detection

.NET applications require special handling due to their runtime environment. The .NET-specific detection policies include:

| Policy | Description |
|--------|-------------|
| None | Treat managed processes the same as native processes |
| Skip Mapping | Skip mapping mismatch checks in .NET modules |
| Skip Shellcodes | Skip shellcode detection in all modules within managed processes |
| Skip Hooks | Skip hook detection in all modules within managed processes |
| Skip All | Skip mapping, shellcodes, and hooks detection |

These policies help reduce false positives when scanning .NET applications, which have different memory characteristics than native applications.

Sources: [params_info/pe_sieve_params_info.cpp:93-108]()

## Results Processing and Actions

After detection, hollows_hunter processes the results and can take actions based on the findings:

```mermaid
flowchart TD
    ScanResults["PE-sieve Scan Results"] --> ResultsProcessing["Process Results"]
    
    ResultsProcessing --> GenerateReports["Generate Reports"]
    ResultsProcessing --> ActionDecision{"Take Action?"}
    
    ActionDecision -- "Yes" --> SuspendProcess["Suspend Suspicious Process"]
    ActionDecision -- "Yes" --> KillProcess["Terminate Suspicious Process"]
    
    GenerateReports --> JSONOutput["JSON Report"]
    GenerateReports --> TextOutput["Text Log"]
    GenerateReports --> DumpOutput["Memory Dumps"]
```

When suspicious processes are detected, hollows_hunter can:

1. Generate detailed reports in text or JSON format
2. Create memory dumps of suspicious processes for further analysis
3. Optionally suspend or terminate suspicious processes to mitigate threats

Sources: [hh_scanner.cpp:362-398]()

## Integration with ETW

For real-time detection, hollows_hunter can utilize ETW (Event Tracing for Windows) to monitor system events and trigger scans when suspicious activities occur. This capability is covered in more detail in [ETW Monitoring System](#3.2).

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_ver_short.h](hh_ver_short.h)
- [util/custom_buffer.h](util/custom_buffer.h)
- [util/ntddk.h](util/ntddk.h)
- [util/process_privilege.cpp](util/process_privilege.cpp)
- [util/process_privilege.h](util/process_privilege.h)
- [util/strings_util.cpp](util/strings_util.cpp)
- [util/strings_util.h](util/strings_util.h)
- [util/suspend.cpp](util/suspend.cpp)
- [util/suspend.h](util/suspend.h)
- [util/time_util.cpp](util/time_util.cpp)
- [util/time_util.h](util/time_util.h)

</details>



The Utility Components in hollows_hunter are a collection of helper functions and classes that provide common functionality needed throughout the codebase. These components handle tasks like string manipulation, time conversion, process management, and memory operations, allowing the core scanning and analysis code to remain focused on its primary responsibilities.

## Overview

Hollows_hunter includes several utility modules that support the main scanning functionality without directly participating in the core threat detection process. These utilities provide a layer of abstraction over Windows API calls and implement commonly needed operations.

```mermaid
flowchart TD
    subgraph "Utility Components"
        direction TB
        StringUtils["String Utilities
        (strings_util.h/cpp)"]
        TimeUtils["Time Utilities
        (time_util.h/cpp)"]
        ProcessUtils["Process Utilities
        (suspend.cpp)"]
        PrivilegeUtils["Privilege Utilities
        (process_privilege.cpp)"]
        MemoryUtils["Memory Utilities
        (custom_buffer.h)"]
    end

    subgraph "Core Components"
        HHScanner["HHScanner"]
        Reports["Reporting System"]
        ETWListener["ETW Listener"]
    end

    HHScanner --> ProcessUtils
    HHScanner --> TimeUtils
    HHScanner --> PrivilegeUtils
    Reports --> StringUtils
    ETWListener --> TimeUtils
    ETWListener --> MemoryUtils
```

Sources: [util/strings_util.h](), [util/strings_util.cpp](), [util/time_util.h](), [util/time_util.cpp](), [util/suspend.h](), [util/suspend.cpp](), [util/process_privilege.h](), [util/process_privilege.cpp](), [util/custom_buffer.h]()

## String Utilities

The String Utilities module provides functions for string manipulation, comparison, and similarity analysis, which are particularly useful for filtering and matching process names.

### String Comparison Functions

String comparison functions help normalize and compare strings regardless of case sensitivity:

- `to_lowercase`: Converts a string to lowercase for case-insensitive operations
- `is_cstr_equal`: Compares two C-style strings ignoring case

### String Similarity Analysis

The module includes several algorithms to determine if strings are similar, which helps when comparing potentially obfuscated process names:

```mermaid
flowchart TD
    input["Input: Two Strings"]
    substrCheck["Check for Substring Relationship"]
    levDist["Calculate Levenshtein Distance"]
    histDiff["Calculate Histogram Difference"]
    result["Return Similarity Type"]

    input --> substrCheck
    substrCheck -->|Found| result
    substrCheck -->|Not Found| levDist
    levDist -->|Below Threshold| result
    levDist -->|Above Threshold| histDiff
    histDiff --> result

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The key similarity functions include:

- `levenshtein_distance`: Calculates edit distance between strings
- `str_hist_diffrence`: Analyzes character frequency differences
- `is_string_similar`: Combines methods to determine if strings are similar

Sources: [util/strings_util.h](), [util/strings_util.cpp]()

## Time Utilities

Time utilities provide functions for working with different time formats and retrieving process-related time information.

### Time Conversion Functions

- `strtime`: Converts time_t to formatted wide string
- `LargeTime_to_POSIX`: Converts Windows LARGE_INTEGER time to POSIX time
- `FileTime_to_POSIX`: Converts Windows FILETIME to POSIX time

### Process Start Time

The `process_start_time` function retrieves the creation time of a process by PID, which is useful for filtering processes based on when they were created.

```mermaid
flowchart LR
    pid["Process ID"]
    query["Query System Information"]
    process["Find Process in List"]
    convert["Convert Time Format"]
    result["POSIX Timestamp"]

    pid --> query
    query --> process
    process --> convert
    convert --> result

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

This function uses `NtQuerySystemInformation` internally to access the `SYSTEM_PROCESS_INFORMATION` structure and extract the creation time.

Sources: [util/time_util.h](), [util/time_util.cpp]()

## Process Management Utilities

The Process Management utilities provide functions for controlling processes and determining process relationships.

### Process Control Functions

- `suspend_process`: Suspends a process by ID using the `NtSuspendProcess` function
- `resume_process`: Resumes a suspended process using `NtResumeProcess`

Both functions use the Windows Native API (ntdll.dll) to perform their operations rather than the higher-level Win32 API.

### Process Relationship Functions

```mermaid
flowchart TD
    subgraph "Process Relationship Functions"
        isAssociated["is_process_associated"]
        getParentPID["GetParentProcessID"]
    end

    subgraph "Implementation"
        checkSame["Check if Same Process"]
        getMyParent["Get Current Process Parent"]
        getRemoteParent["Get Remote Process Parent"]
        checkRelationship["Check Parent/Child/Sibling Relationship"]
        queryProcessInfo["NtQueryInformationProcess"]
    end

    isAssociated --> checkSame
    isAssociated --> getMyParent
    isAssociated --> getRemoteParent
    isAssociated --> checkRelationship
    
    getMyParent --> getParentPID
    getRemoteParent --> getParentPID
    
    getParentPID --> queryProcessInfo
```

Key functions:

- `is_process_associated`: Determines if a process is related to the current process (parent, child, or sibling)
- `GetParentProcessID`: Retrieves the parent process ID of a given process

Sources: [util/suspend.h](), [util/suspend.cpp]()

## Privilege Utilities

The Privilege utilities provide functions to adjust process privileges, which is important for scanning operations that require elevated access.

### Debug Privilege

The primary function in this module is:

- `set_debug_privilege`: Enables the SeDebugPrivilege for the current process, which is required to open and examine processes owned by other users or system processes

```mermaid
flowchart TD
    start["set_debug_privilege()"]
    openToken["Open Thread Token"]
    impersonate["Impersonate Self"]
    setPriv["set_privilege(SE_DEBUG_NAME)"]
    close["Close Token Handle"]
    result["Return Success/Failure"]

    start --> openToken
    openToken -->|Success| setPriv
    openToken -->|No Token| impersonate
    impersonate --> openToken
    setPriv --> close
    close --> result

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [util/process_privilege.h](), [util/process_privilege.cpp]()

## Memory Management Utilities

The `AutoBuffer` class provides a simple memory buffer with automatic cleanup that helps prevent memory leaks.

### AutoBuffer

This utility class manages dynamic memory allocation and deallocation:

```mermaid
classDiagram
    class AutoBuffer {
        +BYTE* buf
        +size_t max_size
        +size_t buf_size
        +AutoBuffer()
        +~AutoBuffer()
        +BYTE* alloc(size_t _buf_size)
    }
```

Key features:
- Automatic memory cleanup in the destructor
- Dynamic resizing when needed
- Buffer zeroing on allocation

The `AutoBuffer` is used primarily in the process information retrieval functions, such as `process_start_time` in the time utilities module.

Sources: [util/custom_buffer.h]()

## Version Information

The repository includes a version header (`hh_ver_short.h`) that defines the current version of hollows_hunter:

| Constant | Value |
|----------|-------|
| HH_MAJOR_VERSION | 0 |
| HH_MINOR_VERSION | 4 |
| HH_MICRO_VERSION | 1 |
| HH_PATCH_VERSION | 0 |
| HH_VERSION_STR | "0.4.1" |

This header is used throughout the codebase to maintain version consistency.

Sources: [hh_ver_short.h]()

## NTDDK Definitions

The `ntddk.h` file contains Windows Native API definitions required by the utility functions. This extensive header includes structures and function prototypes for interacting with the Windows kernel through the Native API.

Key components defined in this header:
- Native Windows structures (`CLIENT_ID`, `SYSTEM_PROCESS_INFORMATION`, etc.)
- Native API function declarations (`NtQuerySystemInformation`, `NtSuspendProcess`, etc.)
- Helper macros and constants

These definitions enable hollows_hunter to use lower-level API functions that provide deeper system access than the standard Win32 API.

Sources: [util/ntddk.h]()

## Relationship to Core Components

The utility components are used by the core components of hollows_hunter as follows:

```mermaid
flowchart LR
    subgraph "Core Components"
        direction TB
        Scanner["HHScanner"]
        ETW["ETW Listener"]
        Report["Reporting System"]
    end

    subgraph "Utility Components"
        direction TB
        SuspendUtils["Process Suspension
        (suspend.cpp)"]
        StringUtils["String Utilities
        (strings_util.cpp)"]
        TimeUtils["Time Utilities
        (time_util.cpp)"]
        PrivUtils["Privilege Utilities
        (process_privilege.cpp)"]
        MemUtils["Memory Utilities
        (custom_buffer.h)"]
    end

    Scanner --> PrivUtils
    Scanner --> SuspendUtils
    Scanner --> TimeUtils
    
    ETW --> TimeUtils
    ETW --> MemUtils
    
    Report --> StringUtils
    Report --> TimeUtils
```

The utility components provide essential services that allow the core components to focus on their primary responsibilities. This separation of concerns improves code organization and maintainability.

Sources: [util/suspend.cpp](), [util/strings_util.cpp](), [util/time_util.cpp](), [util/process_privilege.cpp](), [util/custom_buffer.h]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_listener.cpp](etw_listener.cpp)
- [etw_listener.h](etw_listener.h)
- [hh_scanner.cpp](hh_scanner.cpp)
- [params_info/params.h](params_info/params.h)
- [util/process_util.h](util/process_util.h)

</details>



This document covers advanced configuration and usage scenarios for HollowsHunter, intended for users who need to customize scanning behavior, implement continuous monitoring solutions, or leverage Event Tracing for Windows (ETW) capabilities. For basic usage instructions, see [Command Line Interface](#4).

## ETW Event Monitoring

HollowsHunter includes a powerful ETW-based monitoring system that can detect suspicious activities in real-time through Windows event triggers. This feature requires Administrator privileges and is only available when built with ETW support.

### ETW Architecture

```mermaid
flowchart TD
    subgraph "Configuration"
        ETWProfile["ETWProfile Class"]
        ConfigFile["HH_ETWProfile.ini"]
    end
    
    subgraph "Event Providers"
        ProcessProvider["Process Provider"]
        ImageLoadProvider["Image Load Provider"]
        VirtualAllocProvider["VirtualAlloc Provider"]
        TcpIpProvider["TcpIp Provider"] 
        ObjectMgrProvider["Object Manager Provider"]
    end
    
    subgraph "Event Handling"
        EventCallback["Event Callbacks"]
        CooldownSystem["Process Cooldown System"]
        ProcStats["Process Statistics Tracking"]
    end
    
    subgraph "Scanning"
        ScanThread["Per-Process Scan Thread"]
        HHScanner["HHScanner"]
    end
    
    ETWProfile -->|"configures"| ProcessProvider
    ETWProfile -->|"configures"| ImageLoadProvider
    ETWProfile -->|"configures"| VirtualAllocProvider
    ETWProfile -->|"configures"| TcpIpProvider
    ETWProfile -->|"configures"| ObjectMgrProvider
    
    ProcessProvider -->|"triggers"| EventCallback
    ImageLoadProvider -->|"triggers"| EventCallback
    VirtualAllocProvider -->|"triggers"| EventCallback
    TcpIpProvider -->|"triggers"| EventCallback
    ObjectMgrProvider -->|"triggers"| EventCallback
    
    EventCallback -->|"checks"| CooldownSystem
    CooldownSystem -->|"updates"| ProcStats
    ProcStats -->|"manages"| ScanThread
    ScanThread -->|"executes"| HHScanner
```

Sources: [etw_listener.cpp:291-332](), [etw_listener.h:21-25]()

### Available ETW Triggers

HollowsHunter can monitor the following event types to initiate scans:

| Event Type | Provider | Description | Implementation |
|------------|----------|-------------|----------------|
| Process Creation | Process Provider | Triggers when a new process starts | [etw_listener.cpp:298-333]() |
| Image Loading | Image Load Provider | Triggers when a module is loaded into a process | [etw_listener.cpp:334-357]() |
| Memory Allocation | Virtual Alloc Provider | Triggers when executable memory is allocated | [etw_listener.cpp:398-423]() |
| Network Activity | TcpIp Provider | Triggers on network connections | [etw_listener.cpp:359-379]() |
| Handle Operations | Object Manager Provider | Triggers on handle-related operations | [etw_listener.cpp:381-396]() |

### Enabling ETW Monitoring

To enable ETW monitoring:

1. HollowsHunter must be built with ETW support (defined by `__USE_ETW__`)
2. Run HollowsHunter as Administrator
3. Use the `-etw` command-line parameter

```
hollows_hunter.exe -etw
```

The ETW system will create separate threads for scanning triggered processes, maintaining a cooldown system to prevent excessive scanning of the same process.

Sources: [etw_listener.cpp:202-226](), [etw_listener.cpp:88-111]()

### ETW Performance Considerations

ETW monitoring introduces overhead and should be configured carefully:

- Each event type can generate numerous events, potentially leading to frequent scanning
- The cooldown system mitigates excessive scans but may miss rapid changes
- Thread management ensures scans don't block event processing
- Use with process filtering options for targeted monitoring

Sources: [etw_listener.cpp:228-265]()

## Custom Scan Configurations

HollowsHunter offers extensive customization through its parameter system, organized into logical groups for different aspects of scanning behavior.

### Parameter Groups Overview

```mermaid
flowchart LR
    subgraph "Command Line"
        CLI["Command Line Arguments"]
    end
    
    subgraph "HHParams System"
        HHParams["HHParams Class"]
        
        subgraph "Parameter Groups"
            ScanTargets["1. Scan Targets"]
            ScannerSettings["2. Scanner Settings"]
            ScanExclusions["3. Scan Exclusions"]
            ScanOptions["4. Scan Options"]
            DumpOptions["5. Dump Options"]
            PostScanActions["6. Post-Scan Actions"]
            OutputOptions["7. Output Options"]
        end
    end
    
    subgraph "Configuration Structures"
        HHParamsStruct["t_hh_params Struct"]
        PESieveParams["pesieve::t_params Struct"]
    end
    
    CLI -->|"parses"| HHParams
    HHParams -->|"organizes"| ScanTargets
    HHParams -->|"organizes"| ScannerSettings
    HHParams -->|"organizes"| ScanExclusions
    HHParams -->|"organizes"| ScanOptions
    HHParams -->|"organizes"| DumpOptions
    HHParams -->|"organizes"| PostScanActions
    HHParams -->|"organizes"| OutputOptions
    
    HHParams -->|"fills"| HHParamsStruct
    HHParams -->|"fills"| PESieveParams
```

Sources: [params_info/params.h:340-390]()

### Targeting Specific Processes

HollowsHunter can target specific processes for scanning using various criteria:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `-pid` | Scan specific process IDs | `-pid 1234,5678` |
| `-pname` | Scan specific process names | `-pname explorer.exe,chrome.exe` |
| `-ptimes` | Scan only processes created within N seconds before start | `-ptimes 300` |
| `-pignore` | Ignore specific process names | `-pignore svchost.exe,csrss.exe` |

Example configuration to scan only browser processes:

```
hollows_hunter.exe -pname chrome.exe,firefox.exe,iexplore.exe,edge.exe
```

Sources: [params_info/params.h:120-138](), [params_info/params.h:149-154](), [params_info/params.h:156-157]()

### Advanced Scan Options

Configure detailed scanning behavior with these options:

| Feature | Parameter | Description |
|---------|-----------|-------------|
| IAT Scanning | `-iat` | Scan for Import Address Table hooks |
| Hooks Detection | `-hooks` | Detect inline hooks and in-memory patches |
| Shellcode Detection | `-shellc` | Detect shellcode implants using patterns or statistics |
| Obfuscation Detection | `-obfusc` | Detect encrypted content and obfuscated shellcodes |
| Thread Analysis | `-threads` | Scan threads' callstack for shellcodes including sleeping beacons |
| Custom Patterns | `-pattern` | Specify additional shellcode pattern file in SIG format |
| Process Reflection | `-refl` | Create process memory reflection before scanning |

Example for thorough malware hunting configuration:

```
hollows_hunter.exe -hooks -shellc P -obfusc S -threads
```

Sources: [params_info/params.h:168-170](), [params_info/params.h:248-256](), [params_info/params.h:259-267](), [params_info/params.h:270-271](), [params_info/params.h:274-275](), [params_info/params.h:299-300]()

### Scanner Performance Options

```mermaid
flowchart TD
    subgraph "Performance Settings"
        Cache["Cache Configuration"]
        CacheDisabled["CACHE_DISABLED"]
        CacheAuto["CACHE_AUTO (default)"]
        CacheEnabled["CACHE_ENABLED"]
        
        Reflection["Process Reflection"]
        
        DataMode["Data Scan Mode"]
        DataMinimal["Minimal Data Scanning"]
        DataFull["Full Data Scanning"]
    end
    
    subgraph "Scanner Operations"
        ProcessDiscovery["Process Discovery"]
        MemoryAnalysis["Memory Analysis"]
        ModuleMapping["Module Mapping"]
    end
    
    Cache --> CacheDisabled
    Cache --> CacheAuto
    Cache --> CacheEnabled
    
    DataMode --> DataMinimal
    DataMode --> DataFull
    
    CacheEnabled -->|"speeds up"| ModuleMapping
    CacheAuto -->|"auto-enables in continuous mode"| ModuleMapping
    CacheDisabled -->|"lower memory usage"| ModuleMapping
    
    Reflection -->|"improves access to"| MemoryAnalysis
    
    DataMinimal -->|"faster scan"| MemoryAnalysis
    DataFull -->|"more thorough"| MemoryAnalysis
```

Sources: [params_info/params.h:278-286](), [params_info/params.h:274-275](), [params_info/params.h:313-322]()

### Post-Scan Actions

HollowsHunter can automatically take action on detected suspicious processes:

| Parameter | Description | Implementation |
|-----------|-------------|----------------|
| `-suspend` | Suspend suspicious processes after scanning | [hh_scanner.cpp:393-394]() |
| `-kill` | Terminate suspicious processes after scanning | [hh_scanner.cpp:395-397]() |

These actions use the process utilities implemented in [util/process_util.h:61-93]()

### Output Configuration

Configure scanning output with these options:

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `-dir` | Set base directory for output | `-dir C:\scan_results` |
| `-uniqd` | Create unique timestamped directory for each scan | `-uniqd` |
| `-json` | Output results in JSON format instead of text | `-json` |
| `-jlvl` | Set JSON output detail level | `-jlvl 2` |
| `-log` | Append scan summaries to a log file | `-log` |

Sources: [params_info/params.h:141-146](), [params_info/params.h:162-164](), [params_info/params.h:226-238](), [params_info/params.h:335-336]()

## Continuous Monitoring

HollowsHunter supports continuous monitoring in two different ways:

1. Loop scanning mode: repeatedly scans the system at regular intervals
2. ETW-triggered scanning: only scans when specific events occur

### Loop Scanning Mode

Enable continuous scanning with the `-loop` parameter. In this mode, HollowsHunter will:

1. Perform a full system scan based on configured parameters
2. Wait for a short interval
3. Repeat the process until manually stopped

Performance considerations:
- Loop scanning automatically enables module caching when using `-cache A` (auto mode)
- Consider using `-quiet` to reduce console output
- Use `-uniqd` to create unique directories for each scan iteration

Example continuous monitoring configuration:

```
hollows_hunter.exe -loop -cache A -quiet -uniqd -json -log
```

Sources: [params_info/params.h:171-172](), [params_info/params.h:467-476]()

### ETW-Based Continuous Monitoring

```mermaid
flowchart TD
    subgraph "ETW Event Sources"
        ProcessEvents["Process Creation/Termination"]
        ImageEvents["Image Loading"]
        MemoryEvents["Memory Allocation"]
        NetworkEvents["Network Activity"]
        HandleEvents["Handle Operations"]
    end
    
    subgraph "Event Processing"
        EventFiltering["Event Filtering"]
        ProcessMatching["Process Name/PID Matching"]
        CooldownCheck["Cooldown Check"]
    end
    
    subgraph "Scan Management"
        ThreadCreation["Thread Creation"]
        Scanning["Process Scanning"]
        ReportGeneration["Report Generation"]
        ActionExecution["Action Execution"]
    end
    
    ProcessEvents -->|"triggers"| EventFiltering
    ImageEvents -->|"triggers"| EventFiltering
    MemoryEvents -->|"triggers"| EventFiltering
    NetworkEvents -->|"triggers"| EventFiltering
    HandleEvents -->|"triggers"| EventFiltering
    
    EventFiltering -->|"applies"| ProcessMatching
    ProcessMatching -->|"filters by process"| CooldownCheck
    
    CooldownCheck -->|"prevents excessive scanning"| ThreadCreation
    ThreadCreation -->|"creates new thread"| Scanning
    Scanning -->|"produces"| ReportGeneration
    ReportGeneration -->|"may trigger"| ActionExecution
```

Sources: [etw_listener.cpp:75-111](), [etw_listener.cpp:202-226](), [etw_listener.cpp:228-265]()

ETW-based monitoring offers these advantages over loop scanning:
- Resource efficiency - only scans when triggered by relevant events
- Better detection timing - scans immediately after suspicious events
- Targeted scanning - only examines processes related to triggered events

Key event triggers that initiate scans:
- Process creation events for monitored process names
- Image loading in monitored processes
- Executable memory allocations in monitored processes
- Network connections made by monitored processes
- Handle operations on monitored processes

To use ETW monitoring effectively:
1. Run with Administrator privileges
2. Specify processes to monitor with `-pname` or target specific behaviors
3. Configure scan options based on expected threats
4. Optionally enable automatic actions with `-suspend` or `-kill`

Sources: [etw_listener.cpp:177-199](), [etw_listener.cpp:298-333]()

## Advanced Custom Configurations

Here are examples of specialized configurations for specific use cases:

### Malware Analysis Lab Configuration

For a malware analysis environment where you want to capture and analyze all details:

```
hollows_hunter.exe -hooks -shellc P -obfusc S -threads -dump_mode 2 -imp 2 -minidump -uniqd -dir C:\malware_analysis
```

This configuration:
- Detects hooks, shellcode (pattern-based), obfuscated code (statistics-based), and inspects threads
- Creates full process dumps with reconstructed imports for detected issues
- Generates minidumps of suspicious processes
- Uses unique directories for output organization

### Enterprise EDR Integration Configuration

For integration with a Security Information and Event Management (SIEM) system:

```
hollows_hunter.exe -loop -quiet -json -jlvl 2 -cache E -kill -out_filter 1 -report 1
```

This configuration:
- Runs continuously, with minimal console output
- Produces detailed JSON for SIEM ingestion
- Uses memory caching for performance
- Terminates suspicious processes automatically
- Only outputs suspicious findings to reduce noise

### System Monitoring with ETW

For real-time monitoring of high-value system components:

```
hollows_hunter.exe -etw -pname lsass.exe,winlogon.exe,svchost.exe -hooks -uniqd -log -suspend
```

This configuration:
- Uses ETW to monitor critical Windows processes
- Detects any hooks or code modifications in these processes
- Creates unique directories for each detection event
- Logs all findings
- Suspends suspicious processes for further investigation

Sources: [params_info/params.h:120-412](), [hh_scanner.cpp:303-333]()

## Conclusion

HollowsHunter's advanced features provide flexible and powerful options for malware detection and system monitoring. By combining different scanning strategies, output formats, and automation capabilities, it can be adapted to a wide range of security scenarios, from malware analysis to continuous security monitoring.

Remember that advanced scanning options may increase resource usage and potentially create more false positives. Always test configurations thoroughly in a controlled environment before deploying them in production systems.

---

# Page: ETW Event Monitoring

# ETW Event Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_listener.cpp](etw_listener.cpp)
- [etw_listener.h](etw_listener.h)
- [etw_settings.cpp](etw_settings.cpp)
- [etw_settings.h](etw_settings.h)
- [util/process_util.h](util/process_util.h)

</details>



This page provides a detailed guide to hollows_hunter's Event Tracing for Windows (ETW) monitoring system. ETW allows hollows_hunter to reactively scan processes when suspicious system events occur, rather than scanning all processes periodically. For information about how scanning works, see [Main Scanner (HHScanner)](#3.1).

## Overview

The ETW monitoring system in hollows_hunter uses Microsoft's ETW framework to monitor kernel-level events in real-time. When suspicious events are detected (such as executable memory allocations or process creations), targeted scans are triggered to analyze potentially compromised processes.

### ETW System Architecture

```mermaid
flowchart TD
    subgraph "ETWConfiguration"
        ETWProfile["ETWProfile"]
        ConfigFile["HH_ETWProfile.ini"]
    end
    
    subgraph "EventProviders"
        ProcessProvider["Process Provider"]
        ImageLoadProvider["Image Load Provider"]
        VirtualAllocProvider["VirtualAlloc Provider"]
        TcpIpProvider["TcpIp Provider"]
        ObjectMgrProvider["Object Manager Provider"]
    end
    
    subgraph "EventHandling"
        EventFiltering["Event Filtering"]
        CooldownSystem["Cooldown System"]
        ProcessStats["Process Statistics"]
        ThreadManagement["Thread Management"]
    end
    
    subgraph "Scanning"
        RunHHScan["runHHScan"]
        HHScanner["HHScanner"]
    end
    
    ConfigFile --> ETWProfile
    ETWProfile --> ProcessProvider
    ETWProfile --> ImageLoadProvider
    ETWProfile --> VirtualAllocProvider
    ETWProfile --> TcpIpProvider
    ETWProfile --> ObjectMgrProvider
    
    ProcessProvider --> EventFiltering
    ImageLoadProvider --> EventFiltering
    VirtualAllocProvider --> EventFiltering
    TcpIpProvider --> EventFiltering
    ObjectMgrProvider --> EventFiltering
    
    EventFiltering --> CooldownSystem
    CooldownSystem --> ProcessStats
    ProcessStats --> ThreadManagement
    ThreadManagement --> RunHHScan
    
    RunHHScan --> HHScanner
```

Sources: [etw_listener.h:1-28](), [etw_listener.cpp:1-442]()

## ETW Profile Configuration

ETW monitoring is configured through an `ETWProfile` structure that determines which types of events to monitor. This configuration can be loaded from or saved to an INI file (HH_ETWProfile.ini).

```mermaid
classDiagram
    class ETWProfile {
        bool process_start
        bool img_load
        bool allocation
        bool tcpip
        bool obj_mgr
        
        bool initProfile(string fileName)
        bool loadIni(string fileName)
        bool saveIni(string fileName)
        void setAll()
        bool isEnabled()
    }
```

### Configuration Options

| Setting | Description | Default |
|---------|-------------|---------|
| WATCH_PROCESS_START | Monitor process creation and termination | True |
| WATCH_IMG_LOAD | Monitor DLL loading | True |
| WATCH_ALLOCATION | Monitor memory allocations | True |
| WATCH_TCP_IP | Monitor network activity | True |
| WATCH_OBJ_MGR | Monitor object manager operations | True |

Sample INI file:
```
WATCH_PROCESS_START=True
WATCH_IMG_LOAD=True
WATCH_ALLOCATION=True
WATCH_TCP_IP=True
WATCH_OBJ_MGR=True
```

Sources: [etw_settings.h:1-60](), [etw_settings.cpp:1-182]()

## Event Providers and Handlers

hollows_hunter registers for various event types using the krabsetw library. Each event type has a dedicated provider and handler.

### Process Events

The process provider monitors process creation and termination through the `processProvider` instance. When a new process is created, hollows_hunter:

1. Checks if the process name is in the monitoring list
2. Records the process start time
3. Initiates a scan if the process matches monitoring criteria
4. Scans the parent process if it's being monitored

When a process terminates, hollows_hunter cleans up associated scanning threads.

```cpp
processProvider.add_on_event_callback([](const EVENT_RECORD& record, const krabs::trace_context& trace_context)
{
    const int OPCODE_START = 0x1;
    const int OPCODE_STOP = 0x2;
    
    // Process event handling code
});
```

Sources: [etw_listener.cpp:298-332]()

### Image Load Events

The image load provider monitors DLL loading through the `imageLoadProvider` instance. It triggers a scan when a monitored process loads a new DLL after a delay from process start.

Sources: [etw_listener.cpp:334-357]()

### Memory Allocation Events

The virtual allocation provider monitors memory allocations through the `virtualAllocProvider` instance. It specifically watches for allocations with executable permissions, which are common in code injection attacks.

The function `isAllocationExecutable()` checks if an allocation has executable permissions by examining the protection flags:

```cpp
#define EXECUTABLE_FLAGS (PAGE_EXECUTE | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY)
```

Sources: [etw_listener.cpp:398-423](), [etw_listener.cpp:114-161]()

### Network Events

The TCP/IP provider monitors network activity through the `tcpIpProvider` instance. It detects when monitored processes make network connections, which may indicate command and control activity.

Sources: [etw_listener.cpp:359-379]()

### Object Manager Events

The object manager provider monitors handle operations through the `objectMgrProvider` instance. It specifically watches for handle duplication (opcode 34), which may indicate process tampering.

Sources: [etw_listener.cpp:381-396]()

## Process Statistics Tracking

hollows_hunter maintains statistics for each monitored process in the `procStats` array, which can track up to 65,536 processes.

```mermaid
classDiagram
    class ProceesStat {
        time_t startTime
        time_t cooldown
        time_t lastScanStart
        time_t lastScanEnd
        std::thread* thread
        
        void init()
        void setProcessStart()
        void resetCooldown()
        void cleanupThread()
    }
```

Each `ProceesStat` instance tracks:
- Process start time
- Cooldown status
- Last scan timestamps
- Pointer to the scanning thread

Sources: [etw_listener.cpp:19-61](), [etw_listener.cpp:63]()

## Cooldown System

To prevent excessive scanning of the same process, hollows_hunter implements a cooldown system. After a process is scanned, it enters a 1-second cooldown period during which additional events will not trigger new scans.

The functions that implement the cooldown logic are:
- `isCooldown()`: Checks if a process is in cooldown
- `updateCooldown()`: Updates a process's cooldown timestamp
- `resetCooldown()`: Resets a process's cooldown state

Sources: [etw_listener.cpp:88-111]()

## Thread Management

hollows_hunter creates a separate thread for each scan to prevent blocking the ETW event processing. The `ProceesStat.thread` field tracks these threads and the `cleanupThread()` method ensures they are properly terminated when no longer needed.

Sources: [etw_listener.cpp:47-59]()

## Scan Execution Flow

When an event triggers a scan, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant ETWEvent as "ETW Event"
    participant Filtering as "Event Filtering"
    participant Cooldown as "Cooldown System"
    participant Stats as "ProceesStat"
    participant HHScan as "runHHScan"
    participant Scanner as "HHScanner"
    
    ETWEvent->>Filtering: Event occurs
    Filtering->>Filtering: isWatchedPid()/isWatchedName()
    Filtering->>Cooldown: isCooldown(pid)
    alt Not in cooldown
        Cooldown->>HHScan: runHHScan(pid)
        HHScan->>Stats: lastScanStart = now
        HHScan->>Stats: cleanupThread()
        HHScan->>Stats: Create new thread
        HHScan->>Scanner: runHHinNewThread(args)
        Scanner->>Scanner: Scan process
        Scanner->>Scanner: Report findings
        Scanner->>Stats: lastScanEnd = now
    else In cooldown
        Cooldown-->>Filtering: Skip scan
    end
```

The main scan execution functions are:
- `runHHScan()`: Prepares and initiates a scan for a specific process ID
- `runHHinNewThread()`: Performs the actual scan in a separate thread

Sources: [etw_listener.cpp:202-265]()

## Starting the ETW Monitoring System

The `ETWstart()` function initializes and starts the ETW monitoring system:

1. Creates a kernel trace named "HollowsHunter"
2. Initializes the event providers
3. Registers the callback functions for each provider
4. Enables the providers based on the ETW profile settings
5. Starts the trace

Sources: [etw_listener.cpp:287-440]()

## Integration with HHScanner

The ETW system integrates with the main scanner through these functions:

- `isWatchedPid()`: Checks if a process ID should be monitored using `HHScanner::shouldScanProcess()`
- `isWatchedName()`: Checks if a process name should be monitored
- `runHHinNewThread()`: Creates an `HHScanner` instance and runs a scan

Sources: [etw_listener.cpp:180-199](), [etw_listener.cpp:202-225]()

## Availability and Compatibility

ETW monitoring in hollows_hunter is only available when:

1. The code is compiled with Visual Studio 2015 (MSVC++ 14.0) or higher
2. The `__USE_ETW__` macro is defined

This is due to the dependency on the krabsetw library, which requires these compiler versions.

Sources: [etw_listener.h:3-5]()

---

# Page: Custom Scan Configurations

# Custom Scan Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hh_params.cpp](hh_params.cpp)
- [hh_params.h](hh_params.h)
- [params_info/params.h](params_info/params.h)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)

</details>



This page provides a comprehensive guide to creating and using custom scan configurations in HollowsHunter. Custom configurations allow you to tailor the scanning process to specific scenarios, target specific types of threats, and balance between thoroughness, performance, and false positive rates. For information on continuous monitoring setup, see [Continuous Monitoring](#6.3).

## Parameter Organization

HollowsHunter uses a robust parameter system that organizes scanning options into logical groups to make configuration easier. Understanding this organization is essential for creating effective custom scan configurations.

```mermaid
flowchart TD
    subgraph "Parameter Structure"
        direction TB
        HHParams["HHParams Class"]
        ParamGroups["Parameter Groups"]
        PESieveParams["PE-sieve Parameters"]
        HHSpecificParams["HollowsHunter-specific Parameters"]
    end

    subgraph "Parameter Groups"
        direction TB
        ScanTargets["1. scan targets"]
        ScannerSettings["2. scanner settings"]
        ScanExclusions["3. scan exclusions"]
        ScanOptions["4. scan options"]
        DumpOptions["5. dump options"]
        PostScanActions["6. post-scan actions"]
        OutputOptions["7. output options"]
    end

    HHParams --> ParamGroups
    HHParams --> PESieveParams
    HHParams --> HHSpecificParams
    
    ParamGroups --> ScanTargets
    ParamGroups --> ScannerSettings
    ParamGroups --> ScanExclusions
    ParamGroups --> ScanOptions
    ParamGroups --> DumpOptions
    ParamGroups --> PostScanActions
    ParamGroups --> OutputOptions
```

Sources: [params_info/params.h:339-389](), [hh_params.h:18-41]()

### Parameter Groups and Their Purpose

HollowsHunter parameters are organized into seven logical groups:

| Group | Purpose | Key Parameters |
|-------|---------|----------------|
| 1. scan targets | Define which processes to scan | `pid`, `pname`, `ptimes` |
| 2. scanner settings | Configure general scanner behavior | `quiet`, `reflection`, `cache`, `loop` |
| 3. scan exclusions | Specify what to exclude from scanning | `dotnet_policy`, `mignore`, `pignore` |
| 4. scan options | Configure detection methods | `data`, `iat`, `shellc`, `obfusc`, `threads`, `hooks`, `pattern` |
| 5. dump options | Configure how detected items are dumped | `minidump`, `imp`, `dmode`, `rebase` |
| 6. post-scan actions | Define actions for suspicious processes | `kill`, `suspend` |
| 7. output options | Configure reporting and output format | `dir`, `json`, `jlvl`, `ofilter`, `report`, `log`, `uniqd` |

Sources: [params_info/params.h:17-52](), [params_info/params.h:339-389]()

## Core Scan Configuration Parameters

Here's a comprehensive overview of the key parameters that affect scan behavior and detection capabilities:

```mermaid
flowchart TD
    subgraph "Detection Parameters"
        Hooks["hooks: Detect inline hooks/patches"]
        IAT["iat: IAT hook detection"]
        Shellcode["shellc: Shellcode detection"]
        Obfuscated["obfusc: Detect encrypted content"]
        Threads["threads: Scan threads' callstack"]
        Data["data: Non-executable page scanning"]
    end

    subgraph "Performance Parameters"
        Reflection["refl: Process reflection"]
        Cache["cache: Module caching"]
        DotNetPolicy["dnet: Managed process policy"]
    end

    subgraph "Configuration Flow"
        direction LR
        UserInput["Command Line Arguments"] --> HHParams["Parameter Processing"]
        HHParams --> ScanConfig["Scan Configuration"]
        ScanConfig --> Scanner["Scanner Execution"]
    end
    
    Detection["Detection Capabilities"] --- Detection1["Detection Options"]
    Detection1 --- Hooks
    Detection1 --- IAT
    Detection1 --- Shellcode
    Detection1 --- Obfuscated
    Detection1 --- Threads
    Detection1 --- Data
    
    Performance["Performance Optimization"] --- Performance1["Performance Options"] 
    Performance1 --- Reflection
    Performance1 --- Cache
    Performance1 --- DotNetPolicy
```

Sources: [params_info/params.h:17-33](), [params_info/params.h:356-365]()

### Detection Options

These parameters control what types of threats HollowsHunter will look for:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `hooks` | Detect inline hooks and memory patches | `true` / `false` |
| `iat` | IAT hook detection | `none` (default), `clean_sys_filtered`, `all_sys_filtered`, `unfiltered` |
| `shellc` | Shellcode detection method | `none`, `patterns`, `stats`, `patterns_or_stats`, `patterns_and_stats` |
| `obfusc` | Detect obfuscated/encrypted content | `none`, `strong_enc`, `weak_enc`, `any` |
| `threads` | Scan threads' callstack for shellcodes | `true` / `false` |
| `data` | Non-executable page scanning | `none`, `dotnet`, `no_dep`, `always`, `inaccessible`, `inaccessible_only` |

Sources: [params_info/params.h:168-170](), [params_info/params.h:248-266](), [params_info/params.h:270-271](), [params_info/pe_sieve_params_info.cpp:78-200]()

### Performance and Accuracy Options

These parameters affect the trade-off between scan performance and detection thoroughness:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `reflection` | Create process memory snapshot before scanning | `true` / `false` |
| `cache` | Cache modules to speed up scanning | `D` (disabled), `A` (auto), `E` (enabled) |
| `dotnet_policy` | How to handle .NET processes | `none`, `skip_mapping`, `skip_shc`, `skip_hooks`, `skip_all` |

Sources: [params_info/params.h:274-275](), [params_info/params.h:278-286](), [params_info/params.h:303-311](), [hh_params.h:11-16]()

## Common Scan Configuration Scenarios

The following sections provide recommended parameter combinations for specific scanning scenarios.

### Basic Malware Hunting Configuration

A standard configuration that balances detection capabilities and performance:

```
hollows_hunter.exe /hooks /shellc A /iat clean_sys_filtered /obfusc any /cache A
```

This configuration:
- Detects hooks and patches
- Uses both pattern and statistical detection for shellcode
- Filters IAT hooks leading to unpatched system modules
- Detects any type of obfuscated content
- Automatically enables caching in continuous scanning mode

Sources: [params_info/params.h:168-170](), [params_info/params.h:248-266](), [params_info/params.h:278-286]()

### Advanced Threat Detection Configuration

For more thorough scanning when investigating sophisticated threats:

```
hollows_hunter.exe /hooks /shellc A /iat unfiltered /obfusc any /threads /data always /refl
```

This configuration:
- Enables all available detection mechanisms
- Includes thread callstack scanning (can detect sleeping beacons)
- Scans non-executable pages for hidden code
- Uses process reflection to access otherwise inaccessible memory regions
- Reports all IAT hooks without filtering

Sources: [params_info/params.h:168-170](), [params_info/params.h:248-266](), [params_info/params.h:270-271](), [params_info/params.h:274-275](), [params_info/params.h:313-321]()

### Reduced False Positive Configuration

For environments where false positives must be minimized:

```
hollows_hunter.exe /shellc B /iat clean_sys_filtered /hooks /dnet skip_all
```

This configuration:
- Uses strict shellcode detection (both patterns AND statistics must match)
- Filters IAT hooks that lead to system modules
- Skips all potential false positives in .NET processes
- Still detects hooks and patches

Sources: [params_info/params.h:168-170](), [params_info/params.h:248-266](), [params_info/params.h:303-311]()

### Performance-Oriented Configuration

For regular scanning of many systems where performance is a priority:

```
hollows_hunter.exe /hooks /shellc P /cache E /dnet skip_all /pignore explorer.exe,svchost.exe
```

This configuration:
- Focuses on pattern-based shellcode detection (faster than statistical)
- Enables module caching for speed
- Excludes .NET processes from detailed scanning
- Skips common system processes to reduce scan time

Sources: [params_info/params.h:168-170](), [params_info/params.h:248-266](), [params_info/params.h:278-286](), [params_info/params.h:303-311](), [params_info/params.h:149-154]()

## Parameter Combination Matrix

The following diagram illustrates how different parameter combinations affect the scanning profile:

```mermaid
graph TD
    subgraph "Detection Thoroughness"
        direction TB
        Basic["Basic Detection"]
        Standard["Standard Detection"]
        Advanced["Advanced Detection"]
        Exhaustive["Exhaustive Detection"]
    end
    
    subgraph "Performance Impact"
        direction TB
        Low["Low Impact"]
        Medium["Medium Impact"]
        High["High Impact"]
        VeryHigh["Very High Impact"]
    end
    
    Basic --> Low
    Basic --> |"+hooks, +shellc P"| Medium
    
    Standard --> |"+hooks, +shellc A"| Medium
    Standard --> |"+hooks, +shellc A, +iat"| High
    
    Advanced --> |"+hooks, +shellc A, +iat, +obfusc, +threads"| High
    Advanced --> |"+hooks, +shellc A, +iat, +obfusc, +threads, +data"| VeryHigh
    
    Exhaustive --> |"All detection options enabled"| VeryHigh
```

Sources: [params_info/params.h:17-33](), [params_info/params.h:248-266](), [params_info/params.h:270-275]()

## Target-Specific Configurations

HollowsHunter allows you to target specific processes through various filtering options.

### Process Selection Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `pid` | Scan only processes with specific PIDs | `/pid 1234,5678` |
| `pname` | Scan only processes with specific names | `/pname explorer.exe,chrome.exe` |
| `ptimes` | Scan only processes created N seconds before HH | `/ptimes 300` |
| `pignore` | Exclude processes with specific names | `/pignore svchost.exe,csrss.exe` |

Sources: [params_info/params.h:125-152](), [params_info/params.h:156-157](), [hh_params.h:23-35]()

### Configuration Example for Targeted Scanning

```
hollows_hunter.exe /pname browser.exe,outlook.exe /hooks /shellc A /threads /obfusc any
```

This configuration:
- Only scans browser.exe and outlook.exe processes
- Checks for hooks, shellcode, suspicious threads, and obfuscated content
- Ignores all other processes on the system

Sources: [params_info/params.h:125-137](), [params_info/params.h:168-170](), [params_info/params.h:248-266](), [params_info/params.h:270-271]()

## Custom Output Configuration

HollowsHunter offers several options to customize how scan results are reported and saved.

```mermaid
flowchart LR
    subgraph "Scan Results"
        ScanResults["HH Scan Results"]
    end
    
    subgraph "Output Options"
        JsonOutput["JSON Output"]
        TextOutput["Text Log"]
        ProcessDumps["Process/Module Dumps"]
        ReportFilter["Report Filter"]
        OutputFilter["Output Filter"]
    end
    
    subgraph "Output Parameters"
        JsonParam["/json + /jlvl"]
        DirParam["/dir + /uniqd"]
        LogParam["/log"]
        ReportParam["/report"]
        FilterParam["/ofilter"]
        DumpParam["/dmode"]
    end
    
    ScanResults --> JsonOutput
    ScanResults --> TextOutput
    ScanResults --> ProcessDumps
    ScanResults --> ReportFilter
    ScanResults --> OutputFilter
    
    JsonOutput --- JsonParam
    ProcessDumps --- DirParam
    ProcessDumps --- DumpParam
    TextOutput --- LogParam
    ReportFilter --- ReportParam
    OutputFilter --- FilterParam
```

Sources: [params_info/params.h:35-52](), [params_info/params.h:335-337](), [params_info/params.h:339-348]()

### Output Parameters

| Parameter | Description | Options |
|-----------|-------------|---------|
| `json` | Generate JSON report | `true` / `false` |
| `jlvl` | JSON detail level | `basic`, `details`, `details2` |
| `dir` | Output directory | Path string |
| `uniqd` | Create unique timestamped directory | `true` / `false` |
| `log` | Append scan summary to log | `true` / `false` |
| `ofilter` | Filter dumped output | `no_filter`, `no_dumps`, `no_dir` |
| `report` | Filter what results are reported | `suspicious`, `suspicious_and_errors`, `all` |
| `dmode` | Dump mode for detected PE files | `auto`, `virtual`, `unmap`, `realign` |

Sources: [params_info/params.h:226-238](), [params_info/params.h:141-146](), [params_info/params.h:163-164](), [params_info/params.h:192-211](), [params_info/params.h:325-333](), [params_info/pe_sieve_params_info.cpp:4-44]()

### Output Configuration Example

```
hollows_hunter.exe /hooks /shellc P /json /jlvl details /dir "C:\Scans" /uniqd /dmode virtual
```

This configuration:
- Performs a basic scan for hooks and shellcode patterns
- Outputs detailed JSON report
- Saves results to a unique timestamped folder within C:\Scans
- Dumps detected modules in virtual format (as they appear in memory)

Sources: [params_info/params.h:226-238](), [params_info/params.h:325-333](), [params_info/params.h:141-146](), [params_info/pe_sieve_params_info.cpp:4-17]()

## Persistent Custom Configurations

For frequently used configurations, you might create batch files or shortcuts with your preferred parameters.

Example batch file for regular system scanning:
```batch
@echo off
REM Weekly system scan configuration
hollows_hunter.exe /hooks /shellc A /iat clean_sys_filtered /obfusc any /threads /json /jlvl details /dir "C:\SecurityScans" /uniqd /log
```

Example batch file for emergency response:
```batch
@echo off
REM Incident response configuration - maximum detection
hollows_hunter.exe /hooks /shellc A /iat unfiltered /obfusc any /threads /data always /refl /json /jlvl details2 /dir "C:\Incidents\%date:~-4,4%%date:~-7,2%%date:~-10,2%" /minidump
```

Sources: [params_info/params.h:17-52](), [params_info/params.h:335-348]()

## Internal Implementation of Scan Configurations

HollowsHunter processes command-line parameters through the `HHParams` class, which then populates the `t_hh_params` structure used throughout the scanning process.

```mermaid
flowchart TD
    subgraph "Parameter Processing"
        CLI["Command Line Interface"]
        HHParamsClass["HHParams Class"]
        FillStruct["fillStruct() Method"]
        FillPEsieve["fillPEsieveStruct() Method"]
    end
    
    subgraph "Configuration Structures"
        HHParamsStruct["t_hh_params Structure"]
        PESieveStruct["pesieve::t_params Structure"]
    end
    
    CLI --> HHParamsClass
    HHParamsClass --> FillStruct
    FillStruct --> HHParamsStruct
    FillStruct --> FillPEsieve
    FillPEsieve --> PESieveStruct
    HHParamsStruct --> PESieveStruct
```

Sources: [params_info/params.h:117-555](), [hh_params.h:18-41](), [hh_params.cpp:3-52]()

The configuration flow:

1. User provides command-line parameters
2. `HHParams` class parses and validates parameters
3. `fillStruct()` method populates the `t_hh_params` structure
4. `fillPEsieveStruct()` configures PE-sieve parameters within that structure
5. Scanner uses the populated structure for scan configuration

Sources: [params_info/params.h:424-477](), [params_info/params.h:486-554]()

---

# Page: Continuous Monitoring

# Continuous Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etw_listener.cpp](etw_listener.cpp)
- [etw_listener.h](etw_listener.h)
- [hh_scanner.cpp](hh_scanner.cpp)
- [main.cpp](main.cpp)
- [util/process_util.h](util/process_util.h)

</details>



## Purpose and Overview

This document explains the continuous monitoring capabilities of hollows_hunter, which allow for persistent detection of malicious code through real-time event-based scanning. Unlike single-scan mode that scans all processes once, continuous monitoring keeps the scanner running indefinitely, triggering scans when suspicious activities occur.

Continuous monitoring uses Windows Event Tracing (ETW) to detect system events such as process creation, image loading, memory allocations, network activity, and handle operations. When these events meet specific criteria, hollows_hunter automatically scans the associated processes to detect potential malware presence.

For information about single-scan mode, see [Command Arguments Reference](#4.1).
For information about ETW monitoring configuration, see [ETW Event Monitoring](#6.1).

Sources: [main.cpp:46-65](), [etw_listener.cpp:287-440]()

## Architecture

The continuous monitoring system in hollows_hunter is built around ETW (Event Tracing for Windows) and uses a cooldown-based trigger system to initiate scans when suspicious events are detected.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["Command Line Arguments"]
        etw_flag["ETW Scan Flag (--etw)"]
    end

    subgraph "Configuration"
        ETWProfile["ETWProfile Class"]
        ProfileINI["HH_ETWProfile.ini"]
    end

    subgraph "Event Monitoring"
        KernelTrace["krabs::kernel_trace"]
        EventProviders["Event Providers
        - Process
        - Image Load
        - VirtualAlloc
        - TcpIp
        - Object Manager"]
        EventCallbacks["Event Callbacks"]
    end

    subgraph "Event Processing"
        EventFiltering["Event Filtering"]
        ProcessStats["ProceesStat Tracking"]
        CooldownSystem["Cooldown System"]
    end

    subgraph "Scanning"
        ThreadCreation["Thread Creation"]
        HHScanner["HHScanner"]
        ScanExecution["Scan Execution"]
        ReportGeneration["Report Generation"]
    end

    CLI --> etw_flag
    etw_flag --> ETWProfile
    ProfileINI --> ETWProfile
    ETWProfile --> KernelTrace
    KernelTrace --> EventProviders
    EventProviders --> EventCallbacks
    EventCallbacks --> EventFiltering
    EventFiltering --> ProcessStats
    ProcessStats --> CooldownSystem
    CooldownSystem --> ThreadCreation
    ThreadCreation --> HHScanner
    HHScanner --> ScanExecution
    ScanExecution --> ReportGeneration
```

Sources: [main.cpp:46-65](), [etw_listener.cpp:287-440](), [etw_listener.h:9-26]()

## ETW Event Monitoring System

### Event Providers and Triggers

Hollows Hunter monitors five main types of ETW events, each triggering scans under specific conditions.

```mermaid
flowchart TD
    subgraph "ETW Providers"
        ProcessProvider["processProvider"]
        ImageLoadProvider["imageLoadProvider"]
        VirtualAllocProvider["virtualAllocProvider"]
        TcpIpProvider["tcpIpProvider"]
        ObjectMgrProvider["objectMgrProvider"]
    end

    subgraph "Events Monitored"
        ProcessStart["Process Start/Stop"]
        ImageLoad["DLL/Module Loading"]
        MemoryAlloc["Executable Memory Allocation"]
        NetworkActivity["TCP/IP Connection"]
        HandleOps["Handle Duplication"]
    end

    subgraph "Scan Triggers"
        ProcessCreationTrigger["New Watched Process"]
        ChildProcessTrigger["Child Process Creation"]
        DelayedLoadTrigger["Delayed Image Load"]
        ExecMemoryTrigger["New Executable Memory"]
        NetworkTrigger["Network Connection"]
        HandleTrigger["Handle Duplication"]
    end

    ProcessProvider --> ProcessStart
    ImageLoadProvider --> ImageLoad
    VirtualAllocProvider --> MemoryAlloc
    TcpIpProvider --> NetworkActivity
    ObjectMgrProvider --> HandleOps

    ProcessStart --> ProcessCreationTrigger
    ProcessStart --> ChildProcessTrigger
    ImageLoad --> DelayedLoadTrigger
    MemoryAlloc --> ExecMemoryTrigger
    NetworkActivity --> NetworkTrigger
    HandleOps --> HandleTrigger

    ProcessCreationTrigger --> runHHScan["runHHScan()"]
    ChildProcessTrigger --> runHHScan
    DelayedLoadTrigger --> runHHScan
    ExecMemoryTrigger --> runHHScan
    NetworkTrigger --> runHHScan
    HandleTrigger --> runHHScan
```

Sources: [etw_listener.cpp:287-440](), [etw_listener.cpp:75-423]()

### Key Event Types

| Event Provider | Event Type | Opcode | Description | Trigger Condition |
|----------------|------------|--------|-------------|-------------------|
| Process Provider | Process Start | 0x1 | Process creation | Process name in watch list or parent process in watch list |
| Process Provider | Process Stop | 0x2 | Process termination | Used for thread cleanup |
| Image Load Provider | Image Load | 10 | DLL/module loading | Process in watch list and delayed load |
| Virtual Alloc Provider | VirtualAlloc | 98 | Memory allocation | Process in watch list and executable memory |
| TCP/IP Provider | Various | - | Network activity | Process in watch list |
| Object Manager Provider | DuplicateHandle | 34 | Handle operations | Target process in watch list |

Sources: [etw_listener.cpp:298-423]()

## Process Management

### Process Tracking and Statistics

The system maintains statistics for each monitored process to manage scanning frequency and prevent excessive resource usage.

```mermaid
classDiagram
    class ProceesStat {
        time_t startTime
        time_t cooldown
        time_t lastScanStart
        time_t lastScanEnd
        std::thread* thread
        +init()
        +setProcessStart()
        +resetCooldown()
        +cleanupThread()
    }

    class ProcessManagement {
        +isDelayedLoad(pid)
        +isCooldown(pid)
        +updateCooldown(pid)
        +isWatchedPid(pid)
        +isWatchedName(name)
    }

    ProcessManagement -- ProceesStat : manages
```

Sources: [etw_listener.cpp:19-61](), [etw_listener.cpp:75-199]()

### Thread Management and Scan Execution

When events trigger a scan, the system creates and manages threads to perform the scanning operation without blocking the event monitoring.

```mermaid
flowchart TD
    subgraph "Event Processing"
        EventDetection["Event Detection"]
        EventFiltering["Filtering (isWatchedPid/Name)"]
        CooldownCheck["Cooldown Check"]
    end

    subgraph "Thread Management"
        CleanupThread["cleanupThread()"]
        CreateThread["Create New Thread"]
        ManageThread["Store Thread in procStats"]
    end

    subgraph "Scan Execution"
        RunHHScan["runHHScan()"]
        RunHHinNewThread["runHHinNewThread()"]
        HHScanner["HHScanner.scan()"]
        ReportResults["Report Generation"]
        UpdateStats["Update Scan Timestamps"]
    end

    EventDetection --> EventFiltering
    EventFiltering --> CooldownCheck
    CooldownCheck --> CleanupThread
    CleanupThread --> CreateThread
    CreateThread --> ManageThread
    ManageThread --> RunHHScan
    RunHHScan --> RunHHinNewThread
    RunHHinNewThread --> HHScanner
    HHScanner --> ReportResults
    ReportResults --> UpdateStats
```

Sources: [etw_listener.cpp:202-265]()

## Cooldown System

To prevent excessive scanning and system resource consumption, hollows_hunter implements a cooldown mechanism that limits how frequently a process can be scanned.

### Cooldown Implementation

The cooldown system works by:
1. Storing a timestamp when a process is scanned
2. Checking this timestamp before initiating a new scan
3. Only allowing a new scan if sufficient time has passed

```mermaid
flowchart TD
    EventDetected["Event Detected"]
    IsWatched{"Is Process Watched?"}
    InCooldown{"In Cooldown?"}
    ScanNeeded{"Scan Needed?"}
    PerformScan["Perform Scan"]
    SkipScan["Skip Scan"]
    UpdateCooldown["Update Cooldown"]

    EventDetected --> IsWatched
    IsWatched -- "No" --> SkipScan
    IsWatched -- "Yes" --> InCooldown
    InCooldown -- "Yes" --> SkipScan
    InCooldown -- "No" --> ScanNeeded
    ScanNeeded -- "No" --> SkipScan
    ScanNeeded -- "Yes" --> PerformScan
    PerformScan --> UpdateCooldown
```

Sources: [etw_listener.cpp:87-111](), [etw_listener.cpp:228-249]()

### Cooldown Consideration for Different Event Types

Different event types have different cooldown handling:

| Event Type | Cooldown Check | Notes |
|------------|---------------|-------|
| Process Creation | No cooldown | Always scans new processes |
| Image Load | Uses delayed load check | Checks if load happened after process start |
| Memory Allocation | Strict cooldown | Only scans executable memory allocations |
| Network Activity | No cooldown | Always triggers a scan |
| Handle Operations | No cooldown | Always triggers a scan |

Sources: [etw_listener.cpp:333-423]()

## Configuration and Setup

### ETW Profile Configuration

The ETW monitoring system is configured through the `HH_ETWProfile.ini` file, which determines which event providers to enable:

```mermaid
classDiagram
    class ETWProfile {
        bool process_start
        bool allocation
        bool img_load
        bool tcpip
        bool obj_mgr
        +initProfile(filename)
        +isEnabled()
    }

    ETWProfile --> "HH_ETWProfile.ini" : loads from
```

Sources: [main.cpp:50-57](), [etw_listener.cpp:425-430]()

### Using Continuous Monitoring

To enable continuous monitoring mode:

1. Make sure you're using a 64-bit build of hollows_hunter (ETW support is only available in 64-bit)
2. Configure the `HH_ETWProfile.ini` file in the same directory as the executable
3. Run the scanner with the `--etw` flag

```
hollows_hunter.exe --etw
```

Sources: [main.cpp:2-9](), [main.cpp:46-64]()

## Example ETW Profile Configuration

A sample `HH_ETWProfile.ini` file might look like:

```ini
process_start=1
allocation=1
img_load=1
tcpip=1
obj_mgr=1
```

To selectively enable only specific providers, set the others to 0.

Sources: [etw_listener.cpp:425-430]()

## Technical Requirements and Limitations

Continuous monitoring has specific requirements:

1. **64-bit only**: ETW monitoring is only supported in the 64-bit version of hollows_hunter
2. **Compiler support**: Requires Microsoft Visual C++ 2015 (v14.0) or newer
3. **Administrator privileges**: Required to access ETW events
4. **Performance impact**: May have a performance impact on the system due to continuous monitoring

Sources: [main.cpp:2-9](), [etw_listener.h:1-9]()

## Process Filtering in Continuous Mode

The system uses the same process filtering logic as in single-scan mode, checking:

1. Process creation time (if specified with `--ptimes`)
2. Process names (if specified with `--names`)
3. Process IDs (if specified with `--pids`)
4. Ignored process names (if specified with `--ignored`)

Sources: [etw_listener.cpp:180-199](), [hh_scanner.cpp:271-301]()