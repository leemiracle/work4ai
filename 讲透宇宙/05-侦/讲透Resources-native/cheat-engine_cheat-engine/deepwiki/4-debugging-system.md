<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 4 Debugging System · fetched 2026-11-16 -->

# Debugging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cheat Engine/DebuggerInterface.pas](Cheat Engine/DebuggerInterface.pas)
- [Cheat Engine/NewKernelHandler.pas](Cheat Engine/NewKernelHandler.pas)
- [Cheat Engine/ceserver/.cproject](Cheat Engine/ceserver/.cproject)
- [Cheat Engine/ceserver/.project](Cheat Engine/ceserver/.project)
- [Cheat Engine/ceserver/Debug-linux/makefile](Cheat Engine/ceserver/Debug-linux/makefile)
- [Cheat Engine/ceserver/Debug-linux/sources.mk](Cheat Engine/ceserver/Debug-linux/sources.mk)
- [Cheat Engine/ceserver/Debug-linux/subdir.mk](Cheat Engine/ceserver/Debug-linux/subdir.mk)
- [Cheat Engine/ceserver/Release-android/makefile](Cheat Engine/ceserver/Release-android/makefile)
- [Cheat Engine/ceserver/Release-android/subdir.mk](Cheat Engine/ceserver/Release-android/subdir.mk)
- [Cheat Engine/ceserver/api.c](Cheat Engine/ceserver/api.c)
- [Cheat Engine/ceserver/api.h](Cheat Engine/ceserver/api.h)
- [Cheat Engine/ceserver/ceserver.c](Cheat Engine/ceserver/ceserver.c)
- [Cheat Engine/ceserver/ceserver.h](Cheat Engine/ceserver/ceserver.h)
- [Cheat Engine/ceserver/ceservertest.c](Cheat Engine/ceserver/ceservertest.c)
- [Cheat Engine/ceserver/context.c](Cheat Engine/ceserver/context.c)
- [Cheat Engine/ceserver/context.h](Cheat Engine/ceserver/context.h)
- [Cheat Engine/ceserver/extensionloader.c](Cheat Engine/ceserver/extensionloader.c)
- [Cheat Engine/ceserver/symbols.c](Cheat Engine/ceserver/symbols.c)
- [Cheat Engine/ceserver/symbols.h](Cheat Engine/ceserver/symbols.h)
- [Cheat Engine/dbk32/DBK32functions.pas](Cheat Engine/dbk32/DBK32functions.pas)
- [Cheat Engine/dbk32/vmxfunctions.pas](Cheat Engine/dbk32/vmxfunctions.pas)
- [Cheat Engine/debugeventhandler.pas](Cheat Engine/debugeventhandler.pas)
- [Cheat Engine/debughelper.pas](Cheat Engine/debughelper.pas)
- [Cheat Engine/frmUltimap2Unit.lfm](Cheat Engine/frmUltimap2Unit.lfm)
- [Cheat Engine/frmUltimap2Unit.pas](Cheat Engine/frmUltimap2Unit.pas)
- [Cheat Engine/libipt.pas](Cheat Engine/libipt.pas)
- [Cheat Engine/networkInterface.pas](Cheat Engine/networkInterface.pas)
- [Cheat Engine/networkInterfaceApi.pas](Cheat Engine/networkInterfaceApi.pas)
- [Cheat Engine/networkdebuggerinterface.pas](Cheat Engine/networkdebuggerinterface.pas)
- [DBKKernel/DBKDrvr.h](DBKKernel/DBKDrvr.h)
- [DBKKernel/IOPLDispatcher.c](DBKKernel/IOPLDispatcher.c)
- [DBKKernel/IOPLDispatcher.h](DBKKernel/IOPLDispatcher.h)
- [DBKKernel/ultimap2.c](DBKKernel/ultimap2.c)
- [DBKKernel/ultimap2.h](DBKKernel/ultimap2.h)
- [dbvm/Makefile](dbvm/Makefile)
- [dbvm/vmm/common.c](dbvm/vmm/common.c)
- [dbvm/vmm/common.h](dbvm/vmm/common.h)
- [dbvm/vmm/epthandler.c](dbvm/vmm/epthandler.c)
- [dbvm/vmm/epthandler.h](dbvm/vmm/epthandler.h)
- [dbvm/vmm/eptstructs.h](dbvm/vmm/eptstructs.h)
- [dbvm/vmm/main.c](dbvm/vmm/main.c)
- [dbvm/vmm/main.h](dbvm/vmm/main.h)
- [dbvm/vmm/mm.c](dbvm/vmm/mm.c)
- [dbvm/vmm/mm.h](dbvm/vmm/mm.h)
- [dbvm/vmm/vmcall.c](dbvm/vmm/vmcall.c)
- [dbvm/vmm/vmcall.h](dbvm/vmm/vmcall.h)
- [dbvm/vmm/vmcallstructs.h](dbvm/vmm/vmcallstructs.h)
- [dbvm/vmm/vmeventhandler.c](dbvm/vmm/vmeventhandler.c)
- [dbvm/vmm/vmeventhandler.h](dbvm/vmm/vmeventhandler.h)
- [dbvm/vmm/vmeventhandler_amd.c](dbvm/vmm/vmeventhandler_amd.c)
- [dbvm/vmm/vmma.asm](dbvm/vmm/vmma.asm)
- [dbvm/vmm/vmmhelper.c](dbvm/vmm/vmmhelper.c)
- [dbvm/vmm/vmmhelper.h](dbvm/vmm/vmmhelper.h)
- [dbvm/vmm/vmxcontrolstructures.h](dbvm/vmm/vmxcontrolstructures.h)
- [dbvm/vmm/vmxsetup.c](dbvm/vmm/vmxsetup.c)
- [dbvm/vmm/vmxsetup.h](dbvm/vmm/vmxsetup.h)

</details>



The Debugging System provides comprehensive debugging capabilities across multiple platforms and execution environments. It enables process attachment, breakpoint management, execution tracing, and runtime state manipulation through various debugging interfaces and protocols.

For memory manipulation during debugging, see [Memory System](#2). For scripting integration with debugging features, see [Scripting System](#5).

## Purpose and Scope

The debugging system serves as the foundation for Cheat Engine's dynamic analysis capabilities, supporting:

- Multi-platform debugging (Windows, Linux, Android, macOS)
- Multiple debugging interfaces (Windows API, VEH, Kernel, Network, Hypervisor)
- Hardware and software breakpoints
- Thread and process state management
- Remote debugging capabilities through CEServer
- Integration with memory scanning and modification systems

## Core Architecture

### Debug Event Processing Flow

```mermaid
flowchart TD
    Target["Target Process"] --> DebugAPI["Debug API Layer"]
    
    DebugAPI --> EventHandler["TDebugEventHandler"]
    EventHandler --> ThreadHandler["TDebugThreadHandler"]
    
    ThreadHandler --> EventTypes{Event Type}
    
    EventTypes -->|Exception| HandleException["HandleExceptionDebugEvent"]
    EventTypes -->|Access Violation| HandleAV["HandleAccessViolationDebugEvent"] 
    EventTypes -->|Create Thread| CreateThread["CreateThreadDebugEvent"]
    EventTypes -->|Create Process| CreateProcess["CreateProcessDebugEvent"]
    EventTypes -->|Single Step| SingleStep["singleStep"]
    
    HandleException --> BreakpointDispatch["DispatchBreakpoint"]
    HandleAV --> BreakpointDispatch
    
    BreakpointDispatch --> BreakpointList["Breakpoint List"]
    BreakpointDispatch --> ContextMod["ModifyRegisters"]
    BreakpointDispatch --> TraceRecord["TraceWindowAddRecord"]
    
    ContextMod --> Continue["ContinueFromBreakpoint"]
    TraceRecord --> Continue
    
    Continue --> Target
```

**Debug Event Processing Architecture**

Sources: [Cheat Engine/debugeventhandler.pas:21-191](), [Cheat Engine/debugeventhandler.pas:97-107](), [Cheat Engine/debugeventhandler.pas:109-118]()

### Debugger Interface Architecture

```mermaid
flowchart TD
    DebuggerThread["TDebuggerthread"] --> InterfaceLayer["Debugger Interface Layer"]
    
    InterfaceLayer --> WindowsDebugger["WindowsDebugger"]
    InterfaceLayer --> VEHDebugger["VEHDebugger"] 
    InterfaceLayer --> KernelDebuggerInterface["KernelDebuggerInterface"]
    InterfaceLayer --> NetworkDebuggerInterface["NetworkDebuggerInterface"]
    InterfaceLayer --> DBVMDebuggerInterface["DBVMDebuggerInterface"]
    InterfaceLayer --> GDBServerDebuggerInterface["GDBServerDebuggerInterface"]
    
    WindowsDebugger --> WindowsAPI["Windows Debug API"]
    VEHDebugger --> VEH["Vectored Exception Handling"]
    KernelDebuggerInterface --> DBK32["DBK32 Kernel Driver"]
    NetworkDebuggerInterface --> CEServer["CEServer Protocol"]
    DBVMDebuggerInterface --> DBVM["DBVM Hypervisor"]
    GDBServerDebuggerInterface --> GDBProtocol["GDB Remote Protocol"]
    
    CEServer --> RemoteTarget["Remote Target Process"]
    DBK32 --> KernelAccess["Kernel-level Access"]
    DBVM --> HypervisorAccess["Hypervisor-level Access"]
```

**Multiple Debugger Interface Support**

Sources: [Cheat Engine/debughelper.pas:28-196](), [Cheat Engine/debugeventhandler.pas:194-200]()

## Thread and Process Management

### Debug Thread Handler

The `TDebugThreadHandler` class manages individual thread debugging state and operations:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Context Management | Thread register state | `fillContext`, `setContext`, `UpdateMemoryBrowserContext` |
| Breakpoint Control | Thread-specific breakpoints | `HandleBreak`, `ContinueFromBreakpoint`, `DispatchBreakpoint` |
| Single Stepping | Instruction-level debugging | `singleStep`, `breakThread` |
| Tracing | Execution tracing | `TraceWindowAddRecord`, `handleTrace` |

The thread handler maintains critical debugging state:

```pascal
TDebugThreadHandler = class
private
  ProcessId: dword;
  ThreadId: dword;
  handle: THandle;
  context: PContext;
  contexthandler: TContextInfo;
  isHandled: boolean;
  WaitingToContinue: boolean;
```

Sources: [Cheat Engine/debugeventhandler.pas:29-173](), [Cheat Engine/debugeventhandler.pas:420-490]()

### Breakpoint Management System

```mermaid
flowchart LR
    BreakpointRequest["Breakpoint Request"] --> BPType{Breakpoint Type}
    
    BPType -->|Execute| ExecuteBP["Execute Breakpoint"]
    BPType -->|Write| WriteBP["Write Breakpoint"] 
    BPType -->|Access| AccessBP["Access Breakpoint"]
    
    ExecuteBP --> BPMethod{Method}
    WriteBP --> BPMethod
    AccessBP --> BPMethod
    
    BPMethod -->|Hardware| DebugRegisters["Debug Registers"]
    BPMethod -->|Software| INT3["INT3 Instruction"]
    BPMethod -->|Exception| PageException["Page Exception"]
    BPMethod -->|DBVM| HypervisorBP["Hypervisor Breakpoint"]
    
    DebugRegisters --> SetBreakpoint["SetBreakpoint"]
    INT3 --> SetBreakpoint
    PageException --> SetBreakpoint
    HypervisorBP --> SetBreakpoint
    
    SetBreakpoint --> BreakpointList["Active Breakpoint List"]
```

**Breakpoint Management Flow**

Sources: [Cheat Engine/debughelper.pas:99-153](), [Cheat Engine/debughelper.pas:506-623]()

## Remote Debugging (CEServer)

### CEServer Protocol Architecture

```mermaid
flowchart TD
    Client["Cheat Engine Client"] --> Network["Network Connection"]
    Network --> CEServer["CEServer Process"]
    
    CEServer --> CommandDispatch["DispatchCommand"]
    
    CommandDispatch --> DebugCmds{Debug Commands}
    
    DebugCmds -->|CMD_STARTDEBUG| StartDebug["StartDebug"]
    DebugCmds -->|CMD_WAITFORDEBUGEVENT| WaitDebugEvent["WaitForDebugEvent"] 
    DebugCmds -->|CMD_SETBREAKPOINT| SetBreakpoint["SetBreakpoint"]
    DebugCmds -->|CMD_GETTHREADCONTEXT| GetContext["GetThreadContext"]
    DebugCmds -->|CMD_SETTHREADCONTEXT| SetContext["SetThreadContext"]
    
    StartDebug --> ProcessAttach["Process Attachment"]
    WaitDebugEvent --> EventQueue["Debug Event Queue"]
    SetBreakpoint --> HWBreakpoints["Hardware Breakpoints"]
    
    ProcessAttach --> TargetProcess["Target Process"]
    EventQueue --> TargetProcess
    HWBreakpoints --> TargetProcess
```

**CEServer Remote Debugging Protocol**

The CEServer implements a comprehensive remote debugging protocol with commands for:

| Command Category | Commands | Purpose |
|------------------|----------|---------|
| Process Control | `CMD_STARTDEBUG`, `CMD_OPENPROCESS` | Process attachment and control |
| Event Management | `CMD_WAITFORDEBUGEVENT`, `CMD_CONTINUEFROMDEBUGEVENT` | Debug event handling |
| Breakpoints | `CMD_SETBREAKPOINT`, `CMD_REMOVEBREAKPOINT` | Breakpoint management |
| Context | `CMD_GETTHREADCONTEXT`, `CMD_SETTHREADCONTEXT` | Register state access |
| Memory | `CMD_READPROCESSMEMORY`, `CMD_WRITEPROCESSMEMORY` | Memory operations |

Sources: [Cheat Engine/ceserver/ceserver.c:213-1350](), [Cheat Engine/ceserver/api.c:479-636]()

### Cross-Platform Debug Event Handling

CEServer provides platform-specific debugging implementations:

```c
typedef struct {
    int debugevent;
    int threadid;
    uint64_t address;
    // Platform-specific debug event data
} DebugEvent;
```

The server handles different architectures and debugging capabilities:

| Platform | Architecture | Debug Features |
|----------|--------------|----------------|
| Linux x86_64 | Intel/AMD | 4 shared debug registers |
| Linux ARM | ARM32 | Hardware breakpoints/watchpoints |
| Linux AArch64 | ARM64 | Enhanced debug capabilities |
| Android | ARM/x86 | Limited ptrace debugging |

Sources: [Cheat Engine/ceserver/api.c:410-477](), [Cheat Engine/ceserver/api.c:637-1350]()

## Advanced Debugging Features

### Hypervisor-Based Debugging (DBVM)

The DBVM (DarkByte Virtual Machine) provides hypervisor-level debugging through Intel VT-x/AMD-V:

```mermaid
flowchart TD
    Application["User Application"] --> VirtualMachine["Virtual Machine Guest"]
    VirtualMachine --> VMExit["VM Exit Events"]
    
    VMExit --> DBVM["DBVM Hypervisor"]
    DBVM --> EventHandler["VM Event Handler"]
    
    EventHandler --> EPTViolation["EPT Violation"]
    EventHandler --> BreakpointHit["Breakpoint Hit"]
    EventHandler --> SingleStep["Single Step"]
    
    EPTViolation --> CloakHandling["Memory Cloaking"]
    EPTViolation --> WatchHandling["Memory Watching"]
    
    BreakpointHit --> StateCapture["State Capture"]
    SingleStep --> TraceLogging["Trace Logging"]
    
    StateCapture --> DebuggerInterface["Debugger Interface"]
    TraceLogging --> DebuggerInterface
    CloakHandling --> DebuggerInterface
    WatchHandling --> DebuggerInterface
```

**DBVM Hypervisor Debugging Architecture**

DBVM provides advanced features:
- Memory cloaking and watching through EPT (Extended Page Tables)
- Hardware-level breakpoints invisible to the guest
- Comprehensive execution tracing (Ultimap)
- Intel Processor Trace (IPT) integration

Sources: [dbvm/vmm/vmeventhandler.c:1-200](), [dbvm/vmm/epthandler.c:253-400](), [Cheat Engine/dbk32/vmxfunctions.pas:477-570]()

### Intel Processor Trace Integration

For supported systems, the debugger integrates Intel PT for comprehensive execution tracing:

```pascal
function TDebuggerthread.initIntelPTTracing: boolean;
function TDebuggerthread.getLastIPT(var log: pointer; var size: integer): boolean;
```

This enables detailed analysis of execution flow and timing information.

Sources: [Cheat Engine/debughelper.pas:177-184](), [Cheat Engine/debugeventhandler.pas:90-93]()

## Integration Points

### Memory System Integration

The debugging system closely integrates with the memory system for:
- Setting memory breakpoints on read/write access
- Retrieving memory content at breakpoint locations  
- Supporting memory scanning while debugging

### Scripting Integration

Debug events and breakpoint hits can trigger Lua scripts:

```pascal
if assigned(currentbp.OnBreakpoint) then
  WaitingToContinue := currentbp.OnBreakpoint(currentbp, context)
else
  WaitingToContinue := not lua_onBreakpoint(Self.ThreadId, context);
```

This allows users to automate complex debugging scenarios through scripting.

Sources: [Cheat Engine/debugeventhandler.pas:385-398](), [Cheat Engine/debughelper.pas:574-575]()

The debugging system forms the core of Cheat Engine's dynamic analysis capabilities, providing a robust foundation for process manipulation, memory analysis, and automated reverse engineering tasks across multiple platforms and privilege levels.

---

