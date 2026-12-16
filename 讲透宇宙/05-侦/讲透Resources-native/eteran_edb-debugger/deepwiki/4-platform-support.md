<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 4 Platform Support · fetched 2026-11-16 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/IDebugger.h](include/IDebugger.h)
- [include/IProcess.h](include/IProcess.h)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h](plugins/DebuggerCore/unix/freebsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp](plugins/DebuggerCore/unix/linux/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.h](plugins/DebuggerCore/unix/linux/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp](plugins/DebuggerCore/unix/linux/PlatformProcess.cpp)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.h](plugins/DebuggerCore/unix/linux/PlatformProcess.h)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h](plugins/DebuggerCore/unix/openbsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp](plugins/DebuggerCore/unix/osx/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.h](plugins/DebuggerCore/unix/osx/DebuggerCore.h)
- [plugins/DebuggerCore/win32/DebuggerCore.cpp](plugins/DebuggerCore/win32/DebuggerCore.cpp)
- [plugins/DebuggerCore/win32/DebuggerCore.h](plugins/DebuggerCore/win32/DebuggerCore.h)

</details>



This document covers edb's cross-platform debugging capabilities and the architecture that enables debugging on multiple operating systems. The platform support is implemented through a plugin-based architecture where platform-specific debugging backends implement a common interface.

For information about the architecture-specific support (x86, ARM, etc.), see [Architecture Support](#5). For details about the core debugging interfaces, see [Core Architecture](#3).

## Platform Abstraction Architecture

The edb debugger achieves cross-platform compatibility through a well-defined abstraction layer that separates platform-independent debugging logic from platform-specific system interfaces.

### Core Interface Design

```mermaid
classDiagram
    class IDebugger {
        <<interface>>
        +attach(pid) Status
        +detach() Status
        +waitDebugEvent(msecs) IDebugEvent
        +open(path, cwd, args) Status
        +kill() void
        +process() IProcess*
        +enumerateProcesses() ProcessMap
        +cpuType() uint64_t
        +pageSize() size_t
    }
    
    class DebuggerCoreBase {
        <<abstract>>
        #breakpoints_ BreakpointList
        #attached() bool
        #endDebugSession() void
        +addBreakpoint(address) IBreakpoint
        +removeBreakpoint(address) void
        +clearBreakpoints() void
    }
    
    class LinuxDebuggerCore {
        -ptraceContinue(tid, status) Status
        -ptraceStep(tid, status) Status
        -ptraceGetSigInfo(tid, siginfo) Status
        -stopThreads() Status
        -handleEvent(tid, status) IDebugEvent
    }
    
    class WindowsDebuggerCore {
        -pageSize_ size_t
        -threads_ threadmap_t
        -activeThread_ tid_t
        -process_ IProcess
    }
    
    class FreeBSDDebuggerCore {
        -readData(address, ok) long
        -writeData(address, value) bool
        -threads_ threadmap_t
    }
    
    IDebugger <|-- DebuggerCoreBase
    DebuggerCoreBase <|-- LinuxDebuggerCore
    DebuggerCoreBase <|-- WindowsDebuggerCore  
    DebuggerCoreBase <|-- FreeBSDDebuggerCore
```

Sources: [include/IDebugger.h:40-114](), [plugins/DebuggerCore/unix/linux/DebuggerCore.h:36-131](), [plugins/DebuggerCore/win32/DebuggerCore.h:32-131]()

### Platform Detection and Build System

```mermaid
flowchart TD
    CMake["CMake Build System"] --> PlatformDetect["Platform Detection"]
    
    PlatformDetect --> Linux["Linux Build"]
    PlatformDetect --> Windows["Windows Build"] 
    PlatformDetect --> FreeBSD["FreeBSD Build"]
    PlatformDetect --> OpenBSD["OpenBSD Build"]
    PlatformDetect --> macOS["macOS Build"]
    
    Linux --> LinuxCore["plugins/DebuggerCore/unix/linux/"]
    Windows --> WindowsCore["plugins/DebuggerCore/win32/"]
    FreeBSD --> FreeBSDCore["plugins/DebuggerCore/unix/freebsd/"]
    OpenBSD --> OpenBSDCore["plugins/DebuggerCore/unix/openbsd/"]
    macOS --> macOSCore["plugins/DebuggerCore/unix/osx/"]
    
    LinuxCore --> LinuxObjects["DebuggerCore + PlatformProcess + PlatformThread"]
    WindowsCore --> WindowsObjects["DebuggerCore + PlatformProcess + PlatformThread"]
    FreeBSDCore --> FreeBSDObjects["DebuggerCore"]
    OpenBSDCore --> OpenBSDObjects["DebuggerCore"]
    macOSCore --> macOSObjects["DebuggerCore"]
```

Sources: Platform-specific directories under [plugins/DebuggerCore/]()

## Platform-Specific Implementations

### Linux Implementation

The Linux debugging backend uses the `ptrace` system call for process control and the `/proc` filesystem for memory access and process information.

#### Core System Calls and APIs

| Function | Purpose | Location |
|----------|---------|----------|
| `ptrace(PTRACE_ATTACH)` | Attach to process | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:673]() |
| `ptrace(PTRACE_CONT)` | Continue execution | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:321]() |
| `ptrace(PTRACE_SINGLESTEP)` | Single step execution | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:344]() |
| `ptrace(PTRACE_GETSIGINFO)` | Get signal information | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:293]() |
| `/proc/<pid>/mem` | Memory access | [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:279-290]() |
| `/proc/<pid>/maps` | Memory regions | [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:591]() |

#### Linux-Specific Features

```mermaid
graph TB
    subgraph "Linux Debugging Features"
        PtraceOptions["Ptrace Options"]
        ProcFS["Proc Filesystem"]
        MemoryAccess["Memory Access Methods"]
        ThreadTracking["Thread Tracking"]
    end
    
    PtraceOptions --> TracemeOption["PTRACE_TRACEME"]
    PtraceOptions --> CloneOption["PTRACE_O_TRACECLONE"]
    PtraceOptions --> ExitKillOption["PTRACE_O_EXITKILL"]
    
    ProcFS --> MemFile["/proc/pid/mem"]
    ProcFS --> MapsFile["/proc/pid/maps"]
    ProcFS --> StatFile["/proc/pid/stat"]
    ProcFS --> CmdlineFile["/proc/pid/cmdline"]
    
    MemoryAccess --> PtraceAccess["ptrace PEEK/POKE"]
    MemoryAccess --> DirectFileAccess["Direct /proc/pid/mem"]
    
    ThreadTracking --> TGKill["tgkill() for thread control"]
    ThreadTracking --> WaitedThreads["waitedThreads_ tracking"]
```

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:395-421](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:276-291]()

### Windows Implementation

The Windows debugging backend uses the Win32 Debug API, which provides a different model compared to Unix-style ptrace.

#### Core Win32 Debug API Usage

| Function | Purpose | Location |
|----------|---------|----------|
| `DebugActiveProcess()` | Attach to process | [plugins/DebuggerCore/win32/DebuggerCore.cpp:238]() |
| `WaitForDebugEvent()` | Wait for debug events | [plugins/DebuggerCore/win32/DebuggerCore.cpp:162]() |
| `ContinueDebugEvent()` | Continue from debug event | [plugins/DebuggerCore/win32/DebuggerCore.cpp:254]() |
| `CreateProcessW()` | Launch process for debugging | [plugins/DebuggerCore/win32/DebuggerCore.cpp:317-327]() |

#### Windows Debug Event Handling

```mermaid
stateDiagram-v2
    [*] --> WaitForDebugEvent
    
    WaitForDebugEvent --> CreateThreadEvent: CREATE_THREAD_DEBUG_EVENT
    WaitForDebugEvent --> ExitThreadEvent: EXIT_THREAD_DEBUG_EVENT  
    WaitForDebugEvent --> CreateProcessEvent: CREATE_PROCESS_DEBUG_EVENT
    WaitForDebugEvent --> LoadDllEvent: LOAD_DLL_DEBUG_EVENT
    WaitForDebugEvent --> ExceptionEvent: EXCEPTION_DEBUG_EVENT
    WaitForDebugEvent --> ExitProcessEvent: EXIT_PROCESS_DEBUG_EVENT
    
    CreateThreadEvent --> ThreadManagement: "threads_.insert()"
    ExitThreadEvent --> ThreadManagement: "threads_.remove()"
    CreateProcessEvent --> ProcessSetup: "Create PlatformProcess"
    LoadDllEvent --> HandleClose: "CloseHandle(hFile)"
    ExceptionEvent --> EventPropagation: "Return PlatformEvent"
    ExitProcessEvent --> Cleanup: "process_ = nullptr"
    
    ThreadManagement --> ContinueExecution
    ProcessSetup --> ContinueExecution
    HandleClose --> ContinueExecution
    EventPropagation --> [*]
    Cleanup --> [*]
    ContinueExecution --> WaitForDebugEvent
```

Sources: [plugins/DebuggerCore/win32/DebuggerCore.cpp:169-211]()

### BSD Family Implementations

The BSD implementations (FreeBSD, OpenBSD, macOS) share similar ptrace-based approaches but have platform-specific differences.

#### BSD Implementation Matrix

| Platform | Key Features | Special APIs | Memory Access |
|----------|--------------|--------------|---------------|
| FreeBSD | `kvm_getprocs()` for process enumeration | `kvm` library | ptrace only |
| OpenBSD | VM map entries via `kvm` | Custom vmmap loading | ptrace only |
| macOS | Mach kernel interfaces | `task_for_pid()`, `vm_read_overwrite()` | Mach VM API |

#### macOS Mach Kernel Integration

```mermaid
sequenceDiagram
    participant App as "edb Application"
    participant Core as "macOS DebuggerCore"
    participant Mach as "Mach Kernel"
    participant Target as "Target Process"
    
    App->>Core: attach(pid)
    Core->>Mach: task_for_pid(pid)
    Mach-->>Core: mach_port_t task
    Core->>Mach: task_suspend(task)
    Core->>Mach: task_threads(task)
    Mach-->>Core: thread_list[]
    
    App->>Core: readBytes(address)
    Core->>Mach: vm_read_overwrite(task, address)
    Mach-->>Core: memory data
    Core-->>App: return data
    
    App->>Core: getState()
    Core->>Mach: thread_get_state(thread, flavor)
    Mach-->>Core: register state
    Core-->>App: return state
```

Sources: [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:127-137](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:302-315]()

## Platform Capabilities Matrix

### Debugging Features by Platform

| Feature | Linux | Windows | FreeBSD | OpenBSD | macOS |
|---------|-------|---------|---------|---------|-------|
| Process Attachment | ✓ ptrace | ✓ Win32 API | ✓ ptrace | ✓ ptrace | ✓ ptrace |
| Thread Control | ✓ Advanced | ✓ Native | ✓ Basic | ✓ Basic | ✓ Mach |
| Memory Access | ✓ /proc + ptrace | ✓ Win32 API | ✓ ptrace only | ✓ ptrace only | ✓ Mach VM |
| Process Enumeration | ✓ /proc scan | ✓ ToolHelp32 | ✓ kvm_getprocs | ✓ kvm_getprocs | ✓ sysctl |
| Hardware Breakpoints | ✓ Debug registers | ✓ Debug registers | Limited | Limited | ✓ Debug registers |
| Module Loading | ✓ Dynamic linker | ✓ LoadDll events | Basic | Basic | ✓ dyld |

### System Call Interface Mapping

```mermaid
graph LR
    subgraph "edb Interface"
        Attach["attach()"]
        Detach["detach()"]  
        ReadMem["readBytes()"]
        WriteMem["writeBytes()"]
        WaitEvent["waitDebugEvent()"]
    end
    
    subgraph "Linux APIs"
        PtraceAttach["ptrace(PTRACE_ATTACH)"]
        PtraceDetach["ptrace(PTRACE_DETACH)"]
        ProcMem["/proc/pid/mem"]
        PtracePeek["ptrace(PTRACE_PEEKDATA)"]
        Waitpid["waitpid()"]
    end
    
    subgraph "Windows APIs"  
        DebugActive["DebugActiveProcess()"]
        DebugStop["DebugActiveProcessStop()"]
        ReadProcMem["ReadProcessMemory()"]
        WriteProcMem["WriteProcessMemory()"]
        WaitDebugEvent["WaitForDebugEvent()"]
    end
    
    subgraph "macOS APIs"
        PtraceAttachMac["ptrace(PT_ATTACH)"]
        PtraceDetachMac["ptrace(PT_DETACH)"]
        VmRead["vm_read_overwrite()"]
        VmWrite["vm_write()"]
        WaitpidMac["waitpid()"]
    end
    
    Attach --> PtraceAttach
    Attach --> DebugActive  
    Attach --> PtraceAttachMac
    
    ReadMem --> ProcMem
    ReadMem --> ReadProcMem
    ReadMem --> VmRead
    
    WaitEvent --> Waitpid
    WaitEvent --> WaitDebugEvent
    WaitEvent --> WaitpidMac
```

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:710](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:234](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:152]()

## Memory Access Strategies

Different platforms require different strategies for reading and writing target process memory due to varying kernel interfaces and security models.

### Linux Memory Access Optimization

Linux provides multiple methods for memory access, and edb automatically detects and uses the most efficient available method:

```mermaid
flowchart TD
    DetectCapabilities["Feature Detection"] --> ProcMemRead{"/proc/pid/mem readable?"}
    ProcMemRead -->|Yes| ProcMemWrite{"/proc/pid/mem writable?"}
    ProcMemRead -->|No| PtraceOnly["Use ptrace PEEK/POKE only"]
    
    ProcMemWrite -->|Yes| BothMethods["Use /proc/pid/mem for both read/write"]
    ProcMemWrite -->|No| MixedMethods["Use /proc/pid/mem for read, ptrace for write"]
    
    BothMethods --> OptimalPerf["Optimal Performance"]
    MixedMethods --> GoodPerf["Good Performance"]  
    PtraceOnly --> LimitedPerf["Limited Performance"]
    
    DetectCapabilities --> FeatureDetectCode["feature::detect_proc_access()"]
    FeatureDetectCode --> SetFlags["Set procMemReadBroken_, procMemWriteBroken_"]
```

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:188-203](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:342-362]()

### Cross-Platform Memory Interface

The platform abstraction ensures consistent memory access across all supported platforms through the `PlatformProcess` classes:

| Platform | Read Implementation | Write Implementation | Page Access |
|----------|-------------------|---------------------|--------------|
| Linux | `/proc/pid/mem` or `ptrace` | `/proc/pid/mem` or `ptrace` | Direct file I/O |
| Windows | `ReadProcessMemory()` | `WriteProcessMemory()` | Win32 VM API |
| BSD | `ptrace(PT_READ_D)` | `ptrace(PT_WRITE_D)` | Word-by-word |
| macOS | `vm_read_overwrite()` | `ptrace(PT_WRITE_D)` | Mach VM API |

Sources: [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:302-378](), [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:161-176]()

---

