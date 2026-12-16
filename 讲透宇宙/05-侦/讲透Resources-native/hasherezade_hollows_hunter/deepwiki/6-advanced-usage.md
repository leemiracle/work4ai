<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/hollows_hunter · page 6 Advanced Usage · fetched 2026-11-16 -->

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

