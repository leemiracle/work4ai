<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 4 Windows Monitoring System · fetched 2026-11-16 -->

# Windows Monitoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)

</details>



The Windows Monitoring System is the core behavioral analysis engine of CAPEv2, responsible for monitoring malware execution inside Windows guest VMs. This system consists of native DLLs injected into target processes that hook Windows APIs, capture behavioral data, perform dynamic unpacking, and implement anti-evasion techniques. The monitoring system operates as a coordinated set of components: the monitor DLLs (`capemon.dll`/`capemon_x64.dll`), injector executables (`loader.exe`/`loader_x64.exe`), and the analyzer orchestrator (`analyzer.py`) [analyzer/windows/analyzer.py:30-42]().

For information about the analyzer orchestrator's overall workflow and auxiliary module management, see [Guest Analysis Framework](#3.4). For details on how captured behavioral data is processed after analysis, see [Behavioral Analysis Processing](#5.3). For static analysis of binaries, see [Static File Analysis](#6.1).

## System Architecture

The Windows Monitoring System operates through a multi-layered architecture where the guest-side analyzer coordinates injection of monitor DLLs into target processes, which then hook APIs and stream behavioral data back through named pipes [analyzer/windows/analyzer.py:209-250]().

```mermaid
graph TB
    subgraph GuestVMEnvironment
        Analyzer["analyzer.py:Analyzer"]
        
        subgraph InjectionLayer
            Loader32["loader.exe:LOADER32_NAME"]
            Loader64["loader_x64.exe:LOADER64_NAME"]
            PPLinject["PPLinject.exe:PPLinject_V2"]
        end
        
        subgraph MonitoringLayer
            Capemon32["capemon.dll:CAPEMON32_NAME"]
            Capemon64["capemon_x64.dll:CAPEMON64_NAME"]
        end
        
        subgraph TargetProcesses
            MalwareProc["MalwareProcess"]
            ChildProc1["ChildProcess1"]
            ChildProc2["ChildProcessN"]
        end
        
        subgraph Communication
            Pipe["NamedPipes:PipeDispatcher"]
            LogServer["LogServer:LOGSERVER_PREFIX"]
        end
    end
    
    Analyzer -->|"Coordinates"| Loader32
    Analyzer -->|"Coordinates"| Loader64
    Analyzer -->|"Special Cases"| PPLinject
    
    Loader32 -->|"Injects"| Capemon32
    Loader64 -->|"Injects"| Capemon64
    PPLinject -->|"Injects via PPL"| Capemon64
    
    Capemon32 -->|"Hooks APIs"| MalwareProc
    Capemon64 -->|"Hooks APIs"| MalwareProc
    
    Capemon32 -->|"Auto-inject"| ChildProc1
    Capemon64 -->|"Auto-inject"| ChildProc2
    
    Capemon32 -->|"Behavioral logs"| Pipe
    Capemon64 -->|"Behavioral logs"| Pipe
    Capemon32 -->|"Debug output"| LogServer
    Capemon64 -->|"Debug output"| LogServer
    
    Pipe -->|"Streams data"| Analyzer
    LogServer -->|"Debug info"| Analyzer
    
    Analyzer -->|"upload_to_host"| Host["HostSystem"]
```

**Title**: Windows Monitoring System Component Architecture

Sources: [analyzer/windows/analyzer.py:30-42](), [analyzer/windows/analyzer.py:209-250](), [changelog.md:78-80](), [analyzer/windows/lib/api/process.py:38-52]()

### Component Initialization

The analyzer initializes the monitoring system by preparing the monitor DLLs and injector executables during the `prepare()` phase [analyzer/windows/analyzer.py:105-108]():

```mermaid
sequenceDiagram
    participant Main as analyzer.py:main
    participant Analyzer as analyzer.py:Analyzer
    participant FileSystem as GuestFileSystem
    participant Injector as loader.exe:loader_x64.exe
    participant Monitor as capemon.dll:capemon_x64.dll
    
    Main->>Analyzer: __init__()
    Main->>Analyzer: prepare()
    
    Analyzer->>FileSystem: Check_for_CAPEMON32_NAME
    Analyzer->>FileSystem: Check_for_CAPEMON64_NAME
    Analyzer->>FileSystem: Check_for_LOADER32_NAME
    Analyzer->>FileSystem: Check_for_LOADER64_NAME
    
    Analyzer->>FileSystem: Copy DLLs/Binaries to target
    
    Analyzer->>Analyzer: Set_MONITOR_DLL
    Analyzer->>Analyzer: Set_MONITOR_DLL_64
    Analyzer->>Analyzer: Set_LOADER32
    Analyzer->>Analyzer: Set_LOADER64
    
    Main->>Analyzer: run()
    Analyzer->>Analyzer: choose_package()
    
    Note over Analyzer,Monitor: Package calls Process.execute()
    Analyzer->>Injector: Launch_with_target
    Injector->>Monitor: Inject_DLL_into_target
    Monitor->>Monitor: Hook_APIs_via_HookEngine
```

**Title**: Monitor System Initialization Sequence

Sources: [analyzer/windows/analyzer.py:30-42](), [analyzer/windows/analyzer.py:105-108](), [analyzer/windows/analyzer.py:86-89](), [analyzer/windows/lib/api/process.py:38-52]()

### Global State Management

The analyzer maintains several global data structures to track monitored processes and files [analyzer/windows/analyzer.py:94-108]():

| Global Variable | Type | Purpose |
|----------------|------|---------|
| `MONITOR_DLL` | str | Path to 32-bit `capemon.dll` [analyzer/windows/analyzer.py:105-105]() |
| `MONITOR_DLL_64` | str | Path to 64-bit `capemon_x64.dll` [analyzer/windows/analyzer.py:106-106]() |
| `LOADER32` | str | Path to 32-bit `loader.exe` [analyzer/windows/analyzer.py:107-107]() |
| `LOADER64` | str | Path to 64-bit `loader_x64.exe` [analyzer/windows/analyzer.py:108-108]() |
| `FILES_LIST` | list | Tracked files created/modified [analyzer/windows/analyzer.py:96-96]() |
| `DUMPED_LIST` | list | Memory dumps captured by monitor [analyzer/windows/analyzer.py:97-97]() |
| `CAPE_DUMPED_LIST` | list | CAPE payload dumps [analyzer/windows/analyzer.py:98-98]() |
| `PROC_DUMPED_LIST` | list | Process dumps [analyzer/windows/analyzer.py:99-99]() |
| `PROCESS_LIST` | list | Active monitored processes [analyzer/windows/analyzer.py:101-101]() |
| `INJECT_LIST` | list | Processes marked for injection [analyzer/windows/analyzer.py:102-102]() |
| `PROTECTED_PATH_LIST` | list | Paths excluded from monitoring [analyzer/windows/analyzer.py:103-103]() |

Sources: [analyzer/windows/analyzer.py:94-108]()

## Monitor DLL Architecture

The monitor DLLs (`capemon.dll` and `capemon_x64.dll`) are the core components responsible for API hooking, behavioral logging, and anti-evasion techniques. Recent updates introduce non-allocating `get_module_name()` functions for hooking [changelog.md:93-95]() and enhanced `CheckDontMonitorList()` routines for 64-bit browser compatibility [changelog.md:85-87](). The monitor incorporates advanced exception handling, such as the `RtlDispatchException` hook which verifies `module_name` pointers before dereference [changelog.md:76-78]().

For details, see [Monitor DLL Architecture](#4.1).

Sources: [analyzer/windows/dll/capemon.dll:1-17](), [analyzer/windows/dll/capemon_x64.dll:1-14](), [changelog.md:76-78](), [changelog.md:85-87](), [changelog.md:93-95]()

## Injection and Process Monitoring

The system employs multiple injection techniques to ensure the monitor DLL is loaded into target processes. This includes standard injection via `loader.exe` [analyzer/windows/bin/loader.exe:1-21]() and specialized methods like `PPLinject.exe` (V2), which provides compatibility with Windows 10 (22H2+) and Windows 11 (<=23H2) [changelog.md:95-97](). The system also handles thread resume protocols to maintain process control [changelog.md:92-94]() and allows monitor injection into the Windows Shell via `get_explorer_pid()` [analyzer/windows/analyzer.py:129-132]().

For details, see [Injection and Process Monitoring](#4.2).

Sources: [analyzer/windows/bin/loader.exe:1-21](), [analyzer/windows/bin/loader_x64.exe:1-7](), [changelog.md:92-97](), [analyzer/windows/analyzer.py:129-132]()

## Dynamic Unpacking and Debugger

The monitor DLL includes an integrated debugger and unpacker module. This subsystem detects executable code writes, monitors entropy changes via `AddTrackedRegion`, and triggers memory dumps when unpacking activity is detected [changelog.md:73-75](). It supports specific debugging actions like entropy-based detection of shellcode within mapped images [changelog.md:73-75](), `ProcessOEP()` for shellcode dumping [changelog.md:107-109](), and enhanced target keywords like "src", "dst", "&src", and "&dst" for instruction parsing [changelog.md:54-56](). The debugger is programmable and non-interactive, configured at submission by Yara signatures or options [docs/book/src/usage/monitor.rst:4-5]().

For details, see [Dynamic Unpacking and Debugger](#4.3).

Sources: [changelog.md:54-56](), [changelog.md:73-75](), [changelog.md:107-109]()

## Anti-Evasion Techniques

To counter malware evasion, CAPE implements sophisticated defenses including NTDLL unhook protection (`ntdll-unhook=1`) via `prevent_module_unhooking()` and general hook protection (`hook-protect=1`) [changelog.md:109-110](). It also includes anti-detonation bypasses for specific families by dynamically patching `ping` command lines in `NtCreateUserProcess` hooks to thwart execution delays [changelog.md:45-47]().

For details, see [Anti-Evasion Techniques](#4.4).

Sources: [changelog.md:45-47](), [changelog.md:109-110]()

## Hooking System

The hooking system intercepts a broad range of Windows APIs across categories like File I/O, Registry, Network, and Crypto. Recent additions include `RtlWow64SetThreadContext`, `K32EnumProcesses`, `WTSEnumerateProcessesW`, and `WTGetSignatureInfo` [changelog.md:105-107](). It also integrates with `YaraHarness` to detect rule canaries and manage DLL system ranges via coverage actions [changelog.md:107-108](), as well as hooks for cryptographic routines such as `SystemFunction036` (`RtlGenRandom`), `SystemFunction040`, and `SystemFunction041` [changelog.md:30-32]().

For details, see [Hooking System](#4.5).

Sources: [changelog.md:30-32](), [changelog.md:105-108]()

---

