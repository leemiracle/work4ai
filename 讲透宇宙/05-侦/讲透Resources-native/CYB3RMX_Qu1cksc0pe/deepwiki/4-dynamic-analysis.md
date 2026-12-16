<!-- source: DeepWiki mcp.deepwiki.com · repo CYB3RMX/Qu1cksc0pe · page 4 Dynamic Analysis · fetched 2026-11-16 -->

# Dynamic Analysis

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



The Dynamic Analysis component of Qu1cksc0pe provides runtime monitoring and behavioral analysis capabilities for Windows executables and Android applications. Unlike static analysis (covered in [Static Analysis Capabilities](#3)), dynamic analysis observes the actual execution of malware samples in a controlled environment, revealing behaviors that static analysis might miss, such as encrypted strings, runtime-generated code, and actual network communications.

## Overview and Architecture

The dynamic analysis subsystem in Qu1cksc0pe uses a modular architecture that dispatches analysis tasks to platform-specific analyzers based on the target operating system and file type.

### Dynamic Analysis System Architecture

```mermaid
flowchart TD
    User([User]) -->|"--watch"| E[emulator.py]
    E -->|"User selects OS"| Choice{Target OS}
    Choice -->|"Windows"| WDA[windows_dynamic_analyzer.py]
    Choice -->|"Android"| ADA[android_dynamic_analyzer.py]
    
    subgraph Windows["Windows Dynamic Analysis"]
        WDA -->|"Memory operations"| WPR[windows_process_reader.py]
        WDA -->|"Hooks API calls"| Frida1["Frida"]
        WDA --> ProcMon["Process Monitoring"]
        WDA --> NetMon["Network Monitoring"]
        WDA --> APIMon["API Call Monitoring"]
        WDA --> MemDump["Memory Dumping/Analysis"]
        WDA --> IOPMon["File Operations Monitoring"]
    end
    
    subgraph Android["Android Dynamic Analysis"]
        ADA -->|"Instruments app"| Frida2["Frida"]
        ADA -->|"Communicates with device"| ADB["ADB"]
        ADA --> LogMon["Logcat Monitoring"]
        ADA --> FsMon["Filesystem Monitoring"]
        ADA --> AppMem["Memory Analysis"]
        ADA --> IntMon["Intent/Provider Monitoring"]
    end
    
    WDA -->|"Generates"| WReport["sc0pe_process-{PID}.json"]
    ADA -->|"Generates"| AReport["sc0pe_android-{package}.json"]
```

Sources: [Modules/emulator.py](), [Modules/windows_dynamic_analyzer.py](), [Modules/android_dynamic_analyzer.py](), [Modules/windows_process_reader.py]()

### Data Flow in Dynamic Analysis

```mermaid
flowchart LR
    subgraph "Input"
        Target["Target File/Process"]
    end
    
    subgraph "Analysis Process"
        direction TB
        Hook["API/Method Hooking"] --> Events["Event Capture"]
        Memory["Memory Analysis"] --> Extraction["Pattern Extraction"]
        Network["Network Monitoring"] --> Connections["Connection Tracking"]
        Process["Process Monitoring"] --> Hierarchy["Process Hierarchy"]
        FileOps["File Operations"] --> FileTracking["File Access Tracking"]
    end
    
    subgraph "Output"
        direction TB
        APIDB["API Call Log"]
        MemDump["Memory Dumps"]
        ExtURL["Extracted URLs/IPs"]
        IntFind["Interesting Findings"]
        ProcInfo["Process Information"]
        NetConn["Network Connections"]
        JsonReport["JSON Report"]
    end
    
    Target --> Analysis
    
    Events --> APIDB
    Extraction --> ExtURL
    Extraction --> IntFind
    Connections --> NetConn
    Hierarchy --> ProcInfo
    FileTracking --> ProcInfo
    
    APIDB --> JsonReport
    MemDump --> JsonReport
    ExtURL --> JsonReport
    IntFind --> JsonReport
    ProcInfo --> JsonReport
    NetConn --> JsonReport
```

Sources: [Modules/windows_dynamic_analyzer.py:60-457](), [Modules/android_dynamic_analyzer.py:75-331]()

## Usage

To perform dynamic analysis in Qu1cksc0pe, use the `--watch` command-line option:

```
python qu1cksc0pe.py --watch
```

This launches the dynamic analysis interface that guides you through selecting the target platform and file/process to analyze.

Sources: [qu1cksc0pe.py:345-346](), [README.md:200-213]()

## Windows Dynamic Analysis

The Windows dynamic analyzer monitors running processes, capturing various behaviors and artifacts that can help identify malicious activity.

### Key Features

1. **Process Monitoring**: Tracks target process and its child processes
2. **Network Connection Tracing**: Captures IP addresses, ports, and connection status
3. **API Call Hooking**: Intercepts and logs Windows API calls made by the target process
4. **Memory Analysis**: Dumps and analyzes process memory to extract interesting patterns
5. **Interesting Findings Extraction**:
   - Telegram bot tokens and chat IDs
   - Email addresses and potential passwords
   - URLs and IP addresses

### Windows Dynamic Analyzer Interface

```mermaid
graph TD
    subgraph "WindowsDynamicAnalyzer TUI"
        NetworkPanel["Network Connection Tracer Panel"]
        ProcessPanel["Process Information Panel"]
        MemDumpPanel["Memory Dumps Panel"]
        APIPanel["Windows API Tracer Panel"]
        URLPanel["Extracted URL Values Panel"]
        FindingsPanel["Interesting Findings Panel"]
    end
    
    Process["Target Process"] --> WindowsDynamicAnalyzer
    
    WindowsDynamicAnalyzer -->|"gather_processes"| ProcessPanel
    WindowsDynamicAnalyzer -->|"enumerate_network_connections"| NetworkPanel
    WindowsDynamicAnalyzer -->|"memory_dumper"| MemDumpPanel
    WindowsDynamicAnalyzer -->|"attach_process_to_frida"| APIPanel
    WindowsDynamicAnalyzer -->|"extract_url_and_interesting_from_memory"| URLPanel
    WindowsDynamicAnalyzer -->|"interesting_findings_monitor"| FindingsPanel
    
    WindowsDynamicAnalyzer -->|"create_log_file"| Report["sc0pe_process-{PID}.json"]
```

Sources: [Modules/windows_dynamic_analyzer.py:335-460](), [README.md:211-213]()

### Implementation Details

The Windows dynamic analyzer is centered around the `WindowsDynamicAnalyzer` class which uses a combination of:

- **psutil**: For process monitoring and information gathering
- **pymem**: For memory access and analysis
- **Frida**: For API hooking and instrumentation
- **Rich**: For the interactive TUI (Text User Interface)

Key asynchronous tasks run in parallel to monitor different aspects of the target process:

1. **Process Gathering**: Monitors the target process and its children
2. **Network Monitoring**: Captures network connections
3. **Memory Dumping**: Extracts and saves process memory
4. **Pattern Extraction**: Analyzes memory for interesting patterns
5. **API Hooking**: Intercepts API calls using Frida

The low-level memory operations are handled by the `WindowsProcessReader` class, which uses Windows API functions to access process memory.

Sources: [Modules/windows_dynamic_analyzer.py:76-333](), [Modules/windows_process_reader.py:1-72]()

## Android Dynamic Analysis

The Android dynamic analyzer monitors running applications on an Android device, capturing behaviors and artifacts that can help identify malicious activity.

### Key Features

1. **Application Installation & Monitoring**: Installs and monitors target APK files
2. **Logcat Monitoring**: Captures application logs and events
3. **File System Monitoring**: Tracks file changes and accesses
4. **Memory Analysis**: Dumps and analyzes application memory
5. **Frida Integration**: Uses Frida for application instrumentation
6. **ADB Integration**: Communicates with the Android device

### Android Dynamic Analyzer Interface

```mermaid
graph TD
    subgraph "AndroidDynamicAnalyzer TUI"
        MemoryPanel["Memory Analyzer Panel"]
        FilesPanel["Application Files Panel"]
        LogcatPanel["Logcat Outputs Panel"]
    end
    
    APK["Target APK/Package"] --> AndroidDynamicAnalyzer
    
    AndroidDynamicAnalyzer -->|"panel_updater"| MemoryPanel
    AndroidDynamicAnalyzer -->|"file_crawler"| FilesPanel
    AndroidDynamicAnalyzer -->|"logcat_parser"| LogcatPanel
    
    AndroidDynamicAnalyzer -->|"create_log_file"| Report["sc0pe_android-{package}.json"]
```

Sources: [Modules/android_dynamic_analyzer.py:468-526](), [README.md:203-208]()

### Implementation Details

The Android dynamic analyzer is centered around the `AndroidDynamicAnalyzer` class which uses:

- **ADB**: For device communication and application installation
- **Frida**: For application instrumentation
- **Rich**: For the interactive TUI

The analyzer follows these main steps:

1. **Preparation Phase**:
   - Enumerate and select ADB devices
   - Install/configure Frida server if needed
   - Install target application or select an existing one
   - Create a Frida session

2. **Monitoring Phase**:
   - Parse logcat output for application events
   - Monitor file system changes
   - Analyze application memory
   - Extract URLs and patterns

Key asynchronous tasks run in parallel to monitor different aspects of the target application:

1. **Logcat Parsing**: Monitors application logs for file operations, intents, providers, etc.
2. **File Crawling**: Tracks file system changes in the application's directories
3. **Memory Analysis**: Dumps and analyzes application memory

Sources: [Modules/android_dynamic_analyzer.py:115-459]()

## Report Generation

Both analyzers generate detailed JSON reports containing all captured information:

### Windows Process Report Structure
- Network connections
- API calls
- Command line arguments
- Process hierarchy
- Open files
- Loaded modules
- Extracted URLs
- Interesting findings (Telegram tokens, emails, etc.)

### Android Application Report Structure
- Extracted URLs
- Application files
- Logcat outputs (file operations, intents, providers, etc.)

These reports provide a comprehensive view of the target's runtime behavior and can be crucial for identifying malicious activities.

Sources: [Modules/windows_dynamic_analyzer.py:60-73](), [Modules/android_dynamic_analyzer.py:102-113]()

## Common Techniques and Implementation

Both analyzers share common techniques and implementation patterns:

1. **Asynchronous Task Execution**: Both use `asyncio` to run multiple monitoring tasks in parallel
2. **Rich TUI**: Both use the Rich library to create interactive, multi-panel interfaces
3. **Pattern Extraction**: Both use regular expressions to identify interesting patterns
4. **JSON Report Generation**: Both generate detailed JSON reports of findings
5. **Memory Analysis**: Both dump and analyze process/application memory

The dynamic analyzers complement Qu1cksc0pe's static analysis capabilities by revealing runtime behaviors that might be obfuscated or encrypted in the static code.

## Table: Dynamic Analysis Capabilities by Platform

| Feature | Windows | Android |
|---------|---------|---------|
| Process Monitoring | ✓ | ✓ |
| Memory Dumping | ✓ | ✓ |
| API/Method Hooking | ✓ | ✓ |
| Network Monitoring | ✓ | ✓ (via logcat) |
| File Operations | ✓ | ✓ |
| Pattern Extraction | ✓ | ✓ |
| Interesting Findings | Telegram tokens, emails, passwords | URL patterns |
| Implementation | Frida, psutil, pymem | Frida, ADB |
| Output Format | JSON, TUI | JSON, TUI |

Sources: [README.md:200-213](), [Modules/windows_dynamic_analyzer.py](), [Modules/android_dynamic_analyzer.py]()

## Conclusion

The dynamic analysis capabilities in Qu1cksc0pe provide powerful tools for observing malware behavior in controlled environments. By combining process monitoring, memory analysis, and API hooking techniques, these tools can reveal malicious behaviors that might be hidden or obfuscated in static analysis. The platform-specific analyzers for Windows and Android offer tailored approaches to the unique challenges of each environment, while sharing common techniques and patterns for consistency and code reuse.

---

