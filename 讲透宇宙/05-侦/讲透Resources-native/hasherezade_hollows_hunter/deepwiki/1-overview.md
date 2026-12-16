<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/hollows_hunter · page 1 Overview · fetched 2026-11-16 -->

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

