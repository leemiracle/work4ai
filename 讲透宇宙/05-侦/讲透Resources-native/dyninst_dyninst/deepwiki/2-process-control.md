<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 2 Process Control · fetched 2026-11-16 -->

# Process Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/linux-x86.C](dyninstAPI/src/linux-x86.C)
- [dyninstAPI/src/linux.C](dyninstAPI/src/linux.C)
- [dyninstAPI/src/linux.h](dyninstAPI/src/linux.h)
- [dyninstAPI/src/pdwinnt.C](dyninstAPI/src/pdwinnt.C)
- [dyninstAPI/src/unix.C](dyninstAPI/src/unix.C)
- [proccontrol/h/Event.h](proccontrol/h/Event.h)
- [proccontrol/h/EventType.h](proccontrol/h/EventType.h)
- [proccontrol/h/PCErrors.h](proccontrol/h/PCErrors.h)
- [proccontrol/h/PCProcess.h](proccontrol/h/PCProcess.h)
- [proccontrol/h/PlatFeatures.h](proccontrol/h/PlatFeatures.h)
- [proccontrol/h/ProcessSet.h](proccontrol/h/ProcessSet.h)
- [proccontrol/src/event.C](proccontrol/src/event.C)
- [proccontrol/src/freebsd.C](proccontrol/src/freebsd.C)
- [proccontrol/src/freebsd.h](proccontrol/src/freebsd.h)
- [proccontrol/src/handler.C](proccontrol/src/handler.C)
- [proccontrol/src/int_event.h](proccontrol/src/int_event.h)
- [proccontrol/src/int_handler.h](proccontrol/src/int_handler.h)
- [proccontrol/src/int_process.h](proccontrol/src/int_process.h)
- [proccontrol/src/int_thread_db.C](proccontrol/src/int_thread_db.C)
- [proccontrol/src/int_thread_db.h](proccontrol/src/int_thread_db.h)
- [proccontrol/src/linux.C](proccontrol/src/linux.C)
- [proccontrol/src/linux.h](proccontrol/src/linux.h)
- [proccontrol/src/pcerrors.C](proccontrol/src/pcerrors.C)
- [proccontrol/src/process.C](proccontrol/src/process.C)
- [proccontrol/src/processplat.C](proccontrol/src/processplat.C)
- [proccontrol/src/procset.C](proccontrol/src/procset.C)
- [proccontrol/src/sysv.C](proccontrol/src/sysv.C)
- [proccontrol/src/sysv.h](proccontrol/src/sysv.h)

</details>



The Process Control subsystem provides the foundation for Dyninst's interaction with target processes across multiple platforms (Linux, Windows, and FreeBSD). It is responsible for creating processes, attaching to existing ones, managing threads, handling events, and controlling execution - all essential capabilities needed for dynamic binary instrumentation.

For information about higher-level instrumentation capabilities, see [Dynamic Instrumentation](#5).

## Architecture Overview

Process Control uses a layered architecture that separates platform-independent logic from platform-specific implementations. This design enables Dyninst to support multiple operating systems while presenting a consistent interface to higher-level components.

### Key Components and Relationships

```mermaid
graph TD
    subgraph "User Interface"
        API["Process API"]
        ProcessSet["ProcessSet"]
        ThreadSet["ThreadSet"]
        Callbacks["Event Callbacks"]
    end
    
    subgraph "Core Components"
        int_process["int_process"]
        int_thread["int_thread"]
        EventSystem["Event System"]
        HandlerPool["HandlerPool"]
        MemoryAccess["Memory Access"]
    end
    
    subgraph "Platform Implementations"
        linux_process["linux_process"]
        windows_process["windows_process"]
        freebsd_process["freebsd_process"]
        
        GeneratorLinux["GeneratorLinux"]
        GeneratorWin["GeneratorWindows"]
        GeneratorBSD["GeneratorFreeBSD"]
    end
    
    API --> int_process
    ProcessSet --> int_process
    ThreadSet --> int_thread
    
    int_process --> linux_process
    int_process --> windows_process
    int_process --> freebsd_process
    
    EventSystem --> GeneratorLinux
    EventSystem --> GeneratorWin
    EventSystem --> GeneratorBSD
    
    HandlerPool --> Callbacks
```

The Process Control subsystem consists of several key components:

1. **Process Management**
   - `Process` class provides the public API for controlling processes
   - `int_process` defines the interface for platform-specific implementations
   - Platform-specific classes (e.g., `linux_process`) implement OS-specific functionality

2. **Thread Management**
   - `Thread` class provides the public API for controlling threads
   - `int_thread` defines the interface for platform-specific implementations
   - Platform-specific thread classes handle OS-specific thread operations

3. **Event System**
   - `Generator` detects OS events (signals, debug events)
   - `Decoder` converts OS events to Process Control events
   - `Event` represents different types of occurrences in target processes
   - `Handler` processes events and updates process/thread state

4. **Memory and Register Access**
   - Memory read/write operations
   - Register access and manipulation
   - Breakpoint management

Sources: [proccontrol/src/int_process.h](), [proccontrol/h/PCProcess.h](), [proccontrol/h/Event.h]()

## Process Creation and Attachment

Process Control provides two primary methods for interacting with target processes:

### Process Creation

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ProcSet as "ProcessSet"
    participant IntProc as "int_process"
    participant PlatProc as "Platform Process"
    participant OS as "Operating System"
    
    User->>ProcSet: createProcess(executable, args)
    ProcSet->>IntProc: create()
    IntProc->>PlatProc: plat_create()
    PlatProc->>OS: fork/CreateProcess
    OS-->>PlatProc: Process Created
    PlatProc->>IntProc: waitfor_startup()
    IntProc->>PlatProc: post_create()
    PlatProc-->>IntProc: Ready
    IntProc-->>ProcSet: Process Ready
    ProcSet-->>User: Process::ptr
```

Process creation involves:
1. Initializing a Process object
2. Platform-specific process creation (via `plat_create()`)
3. Setting up the initial thread
4. Waiting for the process to start up (via `waitfor_startup()`)
5. Post-creation setup (via `post_create()`)

The creation flow is implemented in `int_process::create()` [proccontrol/src/process.C:88-171]().

Sources: [proccontrol/src/process.C](), [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

### Process Attachment

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ProcSet as "ProcessSet"
    participant IntProc as "int_process"
    participant PlatProc as "Platform Process"
    participant OS as "Operating System"
    
    User->>ProcSet: getProcesses(pid)
    ProcSet->>IntProc: attach()
    IntProc->>PlatProc: plat_attach()
    PlatProc->>OS: ptrace/DebugActiveProcess
    OS-->>PlatProc: Attached
    PlatProc->>IntProc: attachThreads()
    IntProc->>PlatProc: post_attach()
    PlatProc-->>IntProc: Ready
    IntProc-->>ProcSet: Process Ready
    ProcSet-->>User: Process::ptr
```

Process attachment involves:
1. Initializing a Process object for an existing process
2. Platform-specific attachment (via `plat_attach()`)
3. Discovering and attaching to threads (via `attachThreads()`)
4. Waiting for the process to be ready
5. Post-attachment setup (via `post_attach()`)

The attachment flow is implemented in `int_process::attach()` [proccontrol/src/process.C:265-568]().

Sources: [proccontrol/src/process.C](), [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

## Event Handling

Process Control uses an event-driven architecture to monitor and control target processes.

### Event Flow

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Gen as "Generator"
    participant Dec as "Decoder"
    participant Hand as "HandlerPool"
    participant Proc as "Process/Thread"
    participant User as "User Callback"
    
    OS->>Gen: OS Event (signal, debug event)
    Gen->>Dec: Decode Event
    Dec->>Hand: Process Control Event
    Hand->>Proc: Update State
    Hand->>User: Trigger Callback
    Hand-->>Proc: Control Action
```

1. The **Generator** (`GeneratorLinux`, `GeneratorWindows`, etc.) waits for OS events
2. The **Decoder** (`DecoderLinux`, etc.) converts OS events to Process Control events
3. The **HandlerPool** processes events through appropriate handlers
4. Process and thread states are updated based on the event
5. User callbacks are triggered if registered for the event type

The event handling system is designed to be extensible, with handlers registered for specific event types. The `HandlerPool` class [proccontrol/src/handler.C]() manages handlers and routes events to them.

Sources: [proccontrol/src/handler.C](), [proccontrol/src/event.C](), [proccontrol/src/linux.C]()

### Event Types

Process Control supports various event types across different platforms:

| Event Type | Description | Pre/Post | Platforms |
|------------|-------------|----------|-----------|
| Exit | Process exit | Both | All |
| Crash | Process crash | N/A | All |
| Fork | Process fork | Both | Linux, FreeBSD |
| Exec | Process exec | Both | Linux, FreeBSD |
| ThreadCreate | Thread creation | Both | All |
| ThreadDestroy | Thread destruction | Both | All |
| LibraryLoad | Library loading | Post | All |
| LibraryUnload | Library unloading | Post | All |
| Breakpoint | Breakpoint hit | N/A | All |
| Signal | Signal received | N/A | Linux, FreeBSD |
| RPC | Remote procedure call | N/A | All |

Events can be synchronous (blocking) or asynchronous (non-blocking), and many events have "Pre" and "Post" variants that occur before and after the action, respectively.

Sources: [proccontrol/h/Event.h](), [proccontrol/h/EventType.h]()

## Thread Management

Thread management in Process Control handles the discovery, creation, and control of threads within target processes.

### Thread States and Transitions

```mermaid
stateDiagram-v2
    [*] --> neonatal: create/attach
    neonatal --> running: bootstrap
    running --> stopped: stop
    stopped --> running: continue
    running --> exited: exit
    stopped --> exited: exit
    exited --> [*]
```

Thread states include:
- **neonatal**: Thread is being initialized
- **running**: Thread is executing
- **stopped**: Thread is paused
- **exited**: Thread has terminated

Each thread maintains multiple state trackers:
- Generator state: State in the event generator
- Handler state: State in the event handler
- User state: State exposed to the user

Sources: [proccontrol/src/int_process.h]()

### Thread Operations

Process Control provides operations to:
- Get thread information (ID, LWP, state)
- Control thread execution (stop, continue)
- Access thread registers
- Perform thread-specific memory operations

Platform-specific implementations handle the details:
- Linux: Uses `ptrace` and optionally `thread_db` for thread operations
- Windows: Uses the Windows Debugging API
- FreeBSD: Uses `ptrace` and specialized thread tracking

Sources: [proccontrol/src/int_thread_db.C](), [dyninstAPI/src/unix.C]()

## Memory and Register Access

Process Control provides a unified interface for memory and register access across platforms.

### Memory Access

Memory operations include:
- Reading process memory (`readMem`)
- Writing process memory (`writeMem`)
- Allocating executable memory (`mallocExecMemory`)
- Freeing allocated memory (`freeExecMemory`)

Platform-specific implementations:
- Linux: `/proc/<pid>/mem` or `process_vm_readv`/`process_vm_writev`
- Windows: `ReadProcessMemory`/`WriteProcessMemory`
- FreeBSD: `ptrace` or `/proc/<pid>/mem`

Memory access is implemented through the `readMem` and `writeMem` methods [proccontrol/src/int_process.h:433-434]().

Sources: [proccontrol/src/int_process.h](), [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

### Register Access

Register operations include:
- Getting register values (`getRegister`)
- Setting register values (`setRegister`)
- Accessing special registers (PC, stack pointer)

Platform-specific implementations:
- Linux: `ptrace(PTRACE_GETREGS)`/`ptrace(PTRACE_SETREGS)`
- Windows: `GetThreadContext`/`SetThreadContext`
- FreeBSD: `ptrace(PT_GETREGS)`/`ptrace(PT_SETREGS)`

Register access is implemented through the `getRegister` and `setRegister` methods in the `Thread` class.

Sources: [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

## Platform-Specific Implementations

Process Control includes platform-specific implementations to handle the unique requirements of each supported operating system.

### Linux Implementation

```mermaid
graph TD
    linux_process["linux_process"]
    linux_thread["linux_thread"]
    GeneratorLinux["GeneratorLinux"]
    DecoderLinux["DecoderLinux"]
    
    subgraph "Linux OS Interfaces"
        ptrace["ptrace"]
        proc_fs["/proc filesystem"]
        thread_db["thread_db library"]
        signals["Signals (SIGSTOP, SIGTRAP)"]
    end
    
    linux_process --> ptrace
    linux_process --> proc_fs
    linux_process --> thread_db
    linux_thread --> ptrace
    linux_thread --> signals
    GeneratorLinux --> ptrace
    DecoderLinux --> signals
```

On Linux, Process Control uses:
- `ptrace` for basic process control (stop, continue, register access)
- `thread_db` library for thread tracking in multithreaded applications
- `/proc` filesystem for process information and memory access
- `SIGTRAP` breakpoints for various events (breakpoints, library loads)

The Linux implementation is primarily in the `linux_process` and `linux_thread` classes.

Key features:
- Thread tracking through `thread_db` or `/proc`
- Library load/unload detection via breakpoints
- Signal handling and forwarding

Sources: [proccontrol/src/linux.C](), [proccontrol/src/linux.h](), [dyninstAPI/src/linux.C]()

### Windows Implementation

```mermaid
graph TD
    windows_process["windows_process"]
    windows_thread["windows_thread"]
    GeneratorWindows["GeneratorWindows"]
    DecoderWindows["DecoderWindows"]
    
    subgraph "Windows OS Interfaces"
        debug_api["Windows Debug API"]
        process_api["Process API"]
        thread_api["Thread API"]
        mem_api["Memory API"]
    end
    
    windows_process --> debug_api
    windows_process --> process_api
    windows_thread --> thread_api
    windows_thread --> debug_api
    GeneratorWindows --> debug_api
    DecoderWindows --> debug_api
    windows_process --> mem_api
```

On Windows, Process Control uses:
- Windows Debugging API (`CreateProcess` with `DEBUG_PROCESS` flag)
- Process and Thread API functions
- Memory API functions (`ReadProcessMemory`, `WriteProcessMemory`)
- Debug registers for hardware breakpoints

The Windows implementation is primarily in the `windows_process` and `windows_thread` classes.

Key features:
- Exception-based debugging model
- DLL load/unload notifications via debugging events
- Thread creation/destruction events

Sources: [dyninstAPI/src/pdwinnt.C]()

### FreeBSD Implementation

The FreeBSD implementation is similar to Linux but with FreeBSD-specific adaptations:
- `ptrace` for basic process control
- Process filesystem for information
- Signal-based event handling
- Workarounds for FreeBSD-specific bugs and behaviors

The FreeBSD implementation is primarily in the `freebsd_process` and `freebsd_thread` classes.

Sources: [proccontrol/src/freebsd.C](), [proccontrol/src/freebsd.h]()

## Internal Design

The internal design of Process Control follows a layered approach with a clear separation of concerns:

```mermaid
classDiagram
    class Process {
        +create()
        +attach()
        +detach()
        +terminate()
        +continueExecution()
        +stopExecution()
    }
    
    class int_process {
        #plat_create()
        #plat_attach()
        #plat_detach()
        #plat_terminate()
        #readMem()
        #writeMem()
    }
    
    class linux_process {
        #plat_create()
        #plat_attach()
        #plat_detach()
        #plat_terminate()
        #readMem()
        #writeMem()
    }
    
    class Thread {
        +getThreadID()
        +getLWP()
        +stopThread()
        +continueThread()
    }
    
    class Event {
        +getEventType()
        +getProcess()
        +getThread()
        +getSyncType()
    }
    
    class Handler {
        +handleEvent()
        +getPriority()
    }
    
    Process --> int_process : implements
    int_process <|-- linux_process : extends
    int_process <|-- windows_process : extends
    int_process <|-- freebsd_process : extends
    
    Process "1" *-- "*" Thread : contains
    Event --> Process : references
    Event --> Thread : references
    Handler --> Event : processes
```

Key interfaces and classes:
- `int_process`: Defines the interface for platform-specific process implementations
- `int_thread`: Defines the interface for platform-specific thread implementations
- `Event`: Base class for all event types
- `Handler`: Base class for event handlers
- `Generator`: Base class for platform-specific event generators
- `Decoder`: Base class for platform-specific event decoders

The design uses several patterns:
- **Strategy Pattern**: Platform-specific classes implement interfaces defined by base classes
- **Observer Pattern**: Event handlers observe and respond to events
- **Factory Pattern**: Process and thread creation is handled by factory methods

Sources: [proccontrol/src/int_process.h](), [proccontrol/h/PCProcess.h]()

## Integration with Other Components

Process Control integrates with other Dyninst components:

1. **DyninstAPI**: Uses Process Control for process management and event handling
2. **SymtabAPI**: Used for symbol resolution and library information
3. **InstructionAPI**: Used for instruction decoding and breakpoint implementation

The Process Control subsystem provides the foundation for higher-level instrumentation capabilities in Dyninst, enabling other components to focus on their specific tasks while relying on Process Control for basic process interaction.

Sources: [dyninstAPI/src/linux.C](), [dyninstAPI/src/unix.C](), [dyninstAPI/src/pdwinnt.C]()

---

