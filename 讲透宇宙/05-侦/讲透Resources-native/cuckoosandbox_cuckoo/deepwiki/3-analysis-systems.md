<!-- source: DeepWiki mcp.deepwiki.com · repo cuckoosandbox/cuckoo · page 3 Analysis Systems · fetched 2026-11-16 -->

# Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/darwin/lib/core/data/signatures.yml](analyzer/darwin/lib/core/data/signatures.yml)
- [analyzer/darwin/lib/core/data/types.yml](analyzer/darwin/lib/core/data/types.yml)
- [analyzer/darwin/lib/core/filetimes.py](analyzer/darwin/lib/core/filetimes.py)
- [analyzer/darwin/lib/core/host.py](analyzer/darwin/lib/core/host.py)
- [analyzer/darwin/lib/dtrace/apicalls.d](analyzer/darwin/lib/dtrace/apicalls.d)
- [analyzer/darwin/lib/dtrace/apicalls.py](analyzer/darwin/lib/dtrace/apicalls.py)
- [analyzer/darwin/lib/dtrace/autoprobes.py](analyzer/darwin/lib/dtrace/autoprobes.py)
- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/api/screenshot.py](analyzer/windows/lib/api/screenshot.py)
- [analyzer/windows/lib/common/abstracts.py](analyzer/windows/lib/common/abstracts.py)
- [analyzer/windows/lib/common/constants.py](analyzer/windows/lib/common/constants.py)
- [analyzer/windows/lib/common/exceptions.py](analyzer/windows/lib/common/exceptions.py)
- [analyzer/windows/lib/core/packages.py](analyzer/windows/lib/core/packages.py)
- [analyzer/windows/lib/core/privileges.py](analyzer/windows/lib/core/privileges.py)
- [analyzer/windows/lib/core/startup.py](analyzer/windows/lib/core/startup.py)
- [cuckoo/core/guest.py](cuckoo/core/guest.py)
- [cuckoo/data/agent/agent.py](cuckoo/data/agent/agent.py)
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py](cuckoo/data/analyzer/linux/modules/auxiliary/stap.py)
- [cuckoo/data/analyzer/linux/modules/packages/generic.py](cuckoo/data/analyzer/linux/modules/packages/generic.py)
- [cuckoo/processing/platform/linux.py](cuckoo/processing/platform/linux.py)
- [docs/book/installation/guest/index.rst](docs/book/installation/guest/index.rst)
- [docs/book/installation/guest/linux.rst](docs/book/installation/guest/linux.rst)
- [stuff/systemtap/escape_delimiters.patch](stuff/systemtap/escape_delimiters.patch)
- [stuff/systemtap/expand_execve_envp.patch](stuff/systemtap/expand_execve_envp.patch)
- [stuff/systemtap/strace.stp](stuff/systemtap/strace.stp)
- [tests/files/log.stap](tests/files/log.stap)
- [tests/test_guest.py](tests/test_guest.py)
- [tests/test_stap.py](tests/test_stap.py)

</details>



This page documents the analysis systems in Cuckoo Sandbox that are responsible for executing malware samples in isolated guest environments and monitoring their behavior. The analysis systems are platform-specific components that run inside the guest virtual machines and collect detailed information about malware activities. For information about how the analysis results are processed, see [Processing and Reporting System](#4).

## Overview

Cuckoo Sandbox supports three different operating system platforms for malware analysis:

1. **Windows** - The most feature-rich analysis system, using DLL injection and API hooking
2. **Linux** - Leveraging SystemTap for system call tracing 
3. **macOS (Darwin)** - Using DTrace for API call monitoring

Each of these systems shares a similar high-level architecture but uses platform-specific techniques for monitoring malware behavior.

```mermaid
graph TD
    subgraph "Analysis Systems Architecture"
        subgraph "Guest Environment"
            Analyzer["Analyzer Component"]
            Packages["Analysis Packages"]
            Monitoring["Monitoring Component"]
            Agent["Cuckoo Agent"]
        end
        
        subgraph "Host Environment"
            ResultServer["Result Server"]
            Processing["Processing Modules"]
        end
    
        Analyzer --> Packages
        Analyzer --> Monitoring
        Agent <--> ResultServer
        Monitoring --> Agent
        ResultServer --> Processing
    end
```

Sources: 
- [analyzer/windows/analyzer.py:414-797]()
- [cuckoo/core/guest.py:32-186]()

## Windows Analysis System

The Windows Analysis System is the most mature analysis system in Cuckoo Sandbox. It runs inside Windows guest VMs and provides detailed monitoring of malware behavior through DLL injection and API hooking.

### Core Components

```mermaid
classDiagram
    class Analyzer {
        +config
        +target
        +files: Files
        +process_list: ProcessList
        +package
        +prepare()
        +run()
        +complete()
    }
    
    class Package {
        +start(target)
        +check()
        +finish()
        +execute(path, args)
    }
    
    class Process {
        +execute(path, args)
        +inject(dll, apc, track)
        +terminate()
        +dump_memory()
    }
    
    class Files {
        +add_file(filepath, pid)
        +delete_file(filepath, pid)
        +move_file(oldpath, newpath, pid)
        +dump_files()
    }
    
    class ProcessList {
        +add_pid(pid, track)
        +has_pid(pid)
        +remove_pid(pid)
    }
    
    class CommandPipeHandler {
        +dispatch(data)
        -_handle_debug(data)
        -_handle_info(data)
        -_handle_process(data)
        -_handle_file_new(data)
    }
    
    Analyzer o-- Files
    Analyzer o-- ProcessList
    Analyzer o-- Package
    Analyzer --> CommandPipeHandler
    Package --> Process : creates
```

Sources:
- [analyzer/windows/analyzer.py:414-462]()
- [analyzer/windows/lib/common/abstracts.py:15-187]()
- [analyzer/windows/lib/api/process.py:108-586]()

### Analysis Workflow

The Windows Analysis System follows this workflow:

```mermaid
sequenceDiagram
    participant A as "Analyzer"
    participant P as "Package"
    participant Proc as "Process"
    participant M as "Monitor DLL"
    participant R as "Result Server"
    
    A->>A: prepare()
    Note over A: Set up pipe servers for communication
    A->>P: start(target)
    P->>Proc: execute(path, args)
    Proc->>Proc: inject(monitor.dll)
    Proc-->>M: Load and initialize
    
    rect rgb(240, 240, 240)
        Note over A,R: Analysis Loop
        loop Until timeout or completion
            M->>A: Report via pipe server
            M->>R: Send logs
            A->>P: check()
        end
    end
    
    A->>P: finish()
    Note over P: Memory dumps if enabled
    A->>A: complete()
    Note over A: Clean up resources
```

Sources:
- [analyzer/windows/analyzer.py:526-797]()
- [analyzer/windows/lib/common/abstracts.py:38-187]()

### Pipe Communication System

A key component of the Windows Analysis System is the pipe communication system, which allows for communication between the analyzer and the injected monitor DLLs:

```mermaid
graph TD
    subgraph "Pipe Communication"
        CP["Command Pipe Server"]
        LP["Log Pipe Server"]
        CPH["CommandPipeHandler"]
        
        subgraph "Monitored Processes"
            P1["Process 1"]
            P2["Process 2"]
            M1["Monitor DLL"]
            M2["Monitor DLL"]
        end
    end
    
    P1 -- "Monitored by" --> M1
    P2 -- "Monitored by" --> M2
    M1 -- "Commands/Results" --> CP
    M2 -- "Commands/Results" --> CP
    M1 -- "API Logs" --> LP
    M2 -- "API Logs" --> LP
    CP -- "Dispatch" --> CPH
    LP -- "Forward" --> RS["Result Server"]
```

Sources:
- [analyzer/windows/analyzer.py:171-413]()
- [analyzer/windows/analyzer.py:477-494]()

## Linux Analysis System

The Linux Analysis System uses SystemTap for system call tracing to monitor malware behavior in Linux guest VMs.

### Architecture

```mermaid
classDiagram
    class LinuxSystemTap {
        +processes: list
        +forkmap: dict
        +parse(path)
        +pre_hook(syscall)
        +post_hook(syscall)
        +run()
    }
    
    class StapParser {
        +fd
        +__iter__()
        +parse_args(args)
        +parse_array(argstr)
        +parse_struct(argstr)
    }
    
    class FilteredProcessLog {
        +eventstream
        +kwfilters
        +__iter__()
    }
    
    class STAP {
        +start()
        +stop()
    }
    
    LinuxSystemTap --> StapParser : uses
    LinuxSystemTap --> FilteredProcessLog : creates
    STAP --> StapParser : produces logs for
```

Sources:
- [cuckoo/processing/platform/linux.py:32-106]()
- [cuckoo/processing/platform/linux.py:110-205]()
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:16-73]()

### SystemTap Integration

SystemTap is a kernel-level monitoring tool that allows the Linux Analysis System to trace system calls without modifying the analyzed program:

```mermaid
graph TD
    subgraph "Linux Guest VM"
        A["Linux Analyzer"]
        S["SystemTap Module"]
        M["Malware Sample"]
        L["stap.log"]
    end
    
    subgraph "Host Environment"
        P["LinuxSystemTap Processor"]
        R["Analysis Results"]
    end
    
    A --> S
    A --> M
    S -- "Monitor syscalls" --> M
    S -- "Generate" --> L
    L -- "Uploaded to" --> P
    P -- "Creates" --> R
```

Sources:
- [cuckoo/data/analyzer/linux/modules/auxiliary/stap.py:16-73]()
- [stuff/systemtap/strace.stp:1-76]()

### SystemTap Data Flow

The Linux Analysis System processes SystemTap logs to extract behavior information:

```mermaid
sequenceDiagram
    participant S as "STAP Auxiliary"
    participant K as "Kernel Module"
    participant L as "Log File"
    participant P as "StapParser"
    participant LS as "LinuxSystemTap"
    
    S->>K: Load stap_.ko kernel module
    K->>L: Capture syscalls
    S->>L: Upload to host
    P->>L: Parse log file
    P->>LS: Provide syscall events
    LS->>LS: Build process tree
    LS->>LS: Track behaviors
```

Sources:
- [cuckoo/processing/platform/linux.py:32-106]()
- [tests/test_stap.py:9-312]()
- [docs/book/installation/guest/linux.rst:1-113]()

## macOS (Darwin) Analysis System

The macOS Analysis System uses DTrace for API call tracing to monitor malware behavior in macOS guest VMs.

### Architecture

```mermaid
classDiagram
    class CuckooHost {
        +sockets: dict
        +descriptions: dict
        +launch_times: dict
        +send_api(thing)
        -_send_api_description(lookup_idx, thing)
        -_send_new_process(thing)
    }
    
    class apicalls {
        +apicalls(target)
        -_dtrace_command_line(target)
        -_parse_entry(entry)
    }
    
    class autoprobes {
        +generate_probes(definitions, output_path)
        -probe_from_definition(definition, types)
        -entry_probe_from_definition(df)
        -return_probe_from_definition(df, types)
    }
    
    apicalls --> autoprobes : uses
    apicalls --> CuckooHost : sends data to
```

Sources:
- [analyzer/darwin/lib/core/host.py:17-234]()
- [analyzer/darwin/lib/dtrace/apicalls.py:18-104]()
- [analyzer/darwin/lib/dtrace/autoprobes.py:10-296]()

### DTrace Integration

DTrace is used to monitor API calls in the macOS guest:

```mermaid
graph TD
    subgraph "macOS Guest VM"
        A["macOS Analyzer"]
        D["DTrace Probes"]
        M["Malware Sample"]
        L["API Call Logs"]
    end
    
    subgraph "Host Environment"
        CH["CuckooHost"]
        R["Analysis Results"]
    end
    
    A --> D
    A --> M
    D -- "Monitor API calls" --> M
    D -- "Generate" --> L
    L -- "Sent to" --> CH
    CH -- "Creates" --> R
```

Sources:
- [analyzer/darwin/lib/dtrace/apicalls.d:1-89]()
- [analyzer/darwin/lib/dtrace/apicalls.py:18-104]()

### API Call Handling

The macOS Analysis System captures and processes API calls:

```mermaid
sequenceDiagram
    participant AP as "apicalls.py"
    participant DT as "DTrace"
    participant P as "Probes.d"
    participant M as "Malware"
    participant CH as "CuckooHost"
    participant RS as "Result Server"
    
    AP->>P: generate_probes()
    AP->>DT: Start DTrace monitoring
    DT->>M: Monitor execution
    
    loop During Execution
        M->>DT: API Call
        DT->>AP: Log API Call
        AP->>CH: send_api(call)
        CH->>RS: Send formatted API call
    end
```

Sources:
- [analyzer/darwin/lib/core/host.py:46-92]()
- [analyzer/darwin/lib/dtrace/apicalls.py:46-92]()
- [analyzer/darwin/lib/core/data/signatures.yml:1-142]()

## Cross-Platform Components

Some components are shared or work similarly across all analysis systems:

### Analysis Packages

Analysis packages are responsible for executing different types of files in the guest environment:

```mermaid
classDiagram
    class Package {
        +start(target)
        +check()
        +finish()
        +execute(path, args)
        +package_files()
    }
    
    class WindowsPackages {
        +exe
        +dll
        +pdf
        +doc
        +xls
        +python
    }
    
    class LinuxPackages {
        +generic
    }
    
    class DarwinPackages {
        +macho
        +script
    }
    
    Package <|-- WindowsPackages
    Package <|-- LinuxPackages
    Package <|-- DarwinPackages
```

Sources:
- [analyzer/windows/lib/common/abstracts.py:15-187]()
- [analyzer/windows/lib/core/packages.py:6-82]()
- [cuckoo/data/analyzer/linux/modules/packages/generic.py:1-18]()

### Guest to Host Communication

All analysis systems communicate with the Cuckoo host:

```mermaid
sequenceDiagram
    participant H as "Cuckoo Host"
    participant GM as "GuestManager"
    participant A as "Agent"
    participant AN as "Analyzer"
    
    H->>GM: start_analysis(options, monitor)
    GM->>A: upload_analyzer(monitor)
    GM->>A: add_config(options)
    GM->>A: upload sample
    A->>AN: Execute analyzer
    
    loop During Analysis
        AN->>H: Send logs to Result Server
    end
    
    AN->>A: Analysis complete
    GM->>H: Return results
```

Sources:
- [cuckoo/core/guest.py:32-87]()
- [cuckoo/core/guest.py:269-867]()

## Summary

Cuckoo's Analysis Systems provide platform-specific execution and monitoring capabilities for malware analysis across Windows, Linux, and macOS environments. Each system uses native techniques (DLL injection, SystemTap, or DTrace) to gather behavioral data while maintaining isolation between the malware and the host system.

The modular architecture allows for consistent processing of results regardless of the guest platform, making Cuckoo a versatile malware analysis tool capable of handling various types of malicious software across different operating systems.

Sources:
- [analyzer/windows/analyzer.py:414-797]()
- [cuckoo/processing/platform/linux.py:32-106]()
- [analyzer/darwin/lib/core/host.py:17-234]()

---

