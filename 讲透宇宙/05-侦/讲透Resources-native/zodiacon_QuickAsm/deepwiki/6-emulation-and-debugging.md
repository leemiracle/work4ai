<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 6 Emulation and Debugging · fetched 2026-11-16 -->

# Emulation and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/MainFrame.cpp](QuickAsm/MainFrame.cpp)
- [QuickAsm/UnicornEngine.cpp](QuickAsm/UnicornEngine.cpp)
- [QuickAsm/UnicornEngine.h](QuickAsm/UnicornEngine.h)
- [x64Types/x64Types.h](x64Types/x64Types.h)

</details>



This document covers QuickAsm's CPU emulation and debugging capabilities, which allow users to execute assembled x86/x64 code in a controlled environment with full debugging support. The system provides breakpoint management, step-by-step execution, register inspection, and memory viewing capabilities.

For information about the underlying Unicorn Engine integration details, see [Unicorn Engine Integration](#6.1). For specifics about register definitions and CPU state representation, see [Register and CPU State Management](#6.2).

## System Overview

QuickAsm's emulation and debugging system is built around the Unicorn CPU emulation framework, providing a complete debugging environment for x86/x64 assembly code. The system integrates tightly with the main application UI to provide real-time feedback during code execution.

### Emulation Architecture

```mermaid
graph TB
    subgraph "MainFrame Control Layer"
        MainFrame["MainFrame"]
        EmulatorState["EmulatorState<br/>(Idle/Running/Breakpoint)"]
        ThreadPool["Windows ThreadPool<br/>Execution"]
    end
    
    subgraph "Emulation Engine"
        UnicornEngine["UnicornEngine<br/>CPU Emulator"]
        MemoryManager["Memory Management<br/>(MapHostMemory)"]
        RegisterAccess["Register Read/Write<br/>(ReadReg/WriteReg)"]
        CodeHooks["Code Hooks<br/>(HookCode)"]
    end
    
    subgraph "UI Components"
        RegistersList["m_RegistersList<br/>Register Display"]
        MemoryView["m_MemoryView<br/>wxHexView"]
        DisamSource["m_DisamSource<br/>Assembly Display"]
        BreakpointUI["Breakpoint Indicators"]
    end
    
    subgraph "Debugging Infrastructure"
        Breakpoints["m_Breakpoints<br/>std::map<uint64_t, BreakpointInfo>"]
        Instructions["m_Instructions<br/>std::vector<Instruction>"]
        Events["Win32 Events<br/>(Continue/Stop)"]
    end
    
    MainFrame --> UnicornEngine
    MainFrame --> EmulatorState
    MainFrame --> ThreadPool
    
    UnicornEngine --> MemoryManager
    UnicornEngine --> RegisterAccess
    UnicornEngine --> CodeHooks
    
    MainFrame --> RegistersList
    MainFrame --> MemoryView
    MainFrame --> DisamSource
    MainFrame --> BreakpointUI
    
    MainFrame --> Breakpoints
    MainFrame --> Instructions
    MainFrame --> Events
    
    CodeHooks -.-> Breakpoints
    ThreadPool -.-> Events
```

**Sources:** [QuickAsm/MainFrame.cpp:34-107](), [QuickAsm/UnicornEngine.h:150-229]()

### Emulator States and Control Flow

The emulation system operates through three distinct states managed by the `MainFrame` class:

| State | Description | UI Actions Available |
|-------|-------------|----------------------|
| `Idle` | No code execution, ready to start | Run, Assemble |
| `Running` | Code executing on background thread | Stop |
| `Breakpoint` | Execution paused at breakpoint | Run (continue), Stop, Step |

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running : Run Command<br/>(wxID_RUN)
    Running --> Breakpoint : Breakpoint Hit<br/>(EmulatorMessage::BreakpointHit)
    Running --> Idle : Execution Complete<br/>(EmulatorMessage::RunComplete)
    Running --> Idle : Stop Command<br/>(wxID_STOP)
    Breakpoint --> Running : Continue<br/>(SetEvent m_hContinueEvent)
    Breakpoint --> Idle : Stop<br/>(SetEvent m_hStopEvent)
    
    state Running {
        [*] --> ThreadPoolExecution
        ThreadPoolExecution --> CodeHook : Each Instruction
        CodeHook --> CheckBreakpoint
        CheckBreakpoint --> ContinueExecution : No Breakpoint
        CheckBreakpoint --> WaitForEvent : Breakpoint Found
        WaitForEvent --> ContinueExecution : Continue Event
        WaitForEvent --> StopExecution : Stop Event
    }
```

**Sources:** [QuickAsm/MainFrame.cpp:109-144](), [QuickAsm/MainFrame.cpp:444-496]()

## CPU Emulation Integration

The `UnicornEngine` class provides a C++ wrapper around the Unicorn emulation framework, handling CPU architecture setup, memory management, and execution control.

### Engine Initialization and Setup

```mermaid
sequenceDiagram
    participant MainFrame
    participant UnicornEngine
    participant Memory
    participant Instructions

    MainFrame->>UnicornEngine: Open(CpuArch::x86, mode)
    UnicornEngine->>UnicornEngine: uc_open(arch, mode, &m_UC)
    
    MainFrame->>Memory: Allocate m_Memory (64KB)
    MainFrame->>UnicornEngine: MapHostMemory(0, size, MemProtection::All, m_Memory.data())
    UnicornEngine->>UnicornEngine: uc_mem_map_ptr(address, size, protect, mem)
    
    MainFrame->>UnicornEngine: WriteMemory(address, machineCode, size)
    UnicornEngine->>UnicornEngine: uc_mem_write(address, data, size)
    
    MainFrame->>UnicornEngine: HookCode(HookType::CODE, callback, begin, end)
    UnicornEngine->>UnicornEngine: uc_hook_add(hook, type, callback, userdata, begin, end)
```

**Sources:** [QuickAsm/MainFrame.cpp:707-720](), [QuickAsm/UnicornEngine.cpp:8-14](), [QuickAsm/UnicornEngine.cpp:45-53]()

### Memory and Register Management

The emulation system provides comprehensive access to CPU state through register and memory interfaces:

- **Register Access**: Template-based type-safe register operations via `ReadReg<T>()` and `WriteReg<T>()`
- **Memory Mapping**: Host memory mapping allows direct integration with the hex viewer
- **Memory Protection**: Configurable memory protection settings (`MemProtection` enum)

**Sources:** [QuickAsm/UnicornEngine.h:165-179](), [QuickAsm/UnicornEngine.cpp:35-74]()

## Debugging Features

### Breakpoint Management

QuickAsm implements software breakpoints through the Unicorn code hooking mechanism. Breakpoints are stored in a map structure and checked on every instruction execution.

```mermaid
graph LR
    subgraph "Breakpoint Data Structure"
        BreakpointInfo["BreakpointInfo<br/>struct"]
        Address["uint64_t Address"]
        Line["int Line"]
        OneShot["bool OneShot"]
    end
    
    subgraph "Breakpoint Storage"
        BreakpointMap["m_Breakpoints<br/>std::map<uint64_t, BreakpointInfo>"]
    end
    
    subgraph "UI Integration"
        DisamSource["m_DisamSource<br/>AssemblyEditCtrl"]
        MarginClick["Margin Click Handler"]
        ToggleBreakpoint["ToggleBreakpoint(line)"]
    end
    
    subgraph "Execution Hook"
        CodeHook["HookCode Callback"]
        AddressCheck["Check m_Breakpoints.find(address)"]
        EventWait["WaitForMultipleObjects<br/>(Continue/Stop)"]
    end
    
    BreakpointInfo --> Address
    BreakpointInfo --> Line  
    BreakpointInfo --> OneShot
    
    BreakpointMap --> BreakpointInfo
    
    MarginClick --> ToggleBreakpoint
    ToggleBreakpoint --> BreakpointMap
    DisamSource --> MarginClick
    
    CodeHook --> AddressCheck
    AddressCheck --> EventWait
    AddressCheck --> BreakpointMap
```

**Sources:** [QuickAsm/MainFrame.cpp:503-517](), [QuickAsm/MainFrame.cpp:396-416](), [QuickAsm/MainFrame.cpp:239-243]()

### Step Execution

Step-over functionality is implemented using temporary one-shot breakpoints:

1. Calculate the address of the next instruction after the current one
2. Create a temporary breakpoint with `OneShot = true`
3. Continue execution until the breakpoint is hit
4. Remove the temporary breakpoint automatically

**Sources:** [QuickAsm/MainFrame.cpp:248-255]()

### Execution Control Threading

Emulation runs on a Windows ThreadPool thread to prevent UI blocking, with synchronization through Win32 events:

```mermaid
graph TB
    MainThread["Main UI Thread"]
    EmulationThread["ThreadPool Worker"]
    
    subgraph "Event Synchronization"
        ContinueEvent["m_hContinueEvent<br/>Win32 Event"]
        StopEvent["m_hStopEvent<br/>Win32 Event"]
    end
    
    subgraph "Message Communication"
        PostMessage["PostMessage<br/>EmulatorMessage"]
        MSWWindowProc["MSWWindowProc<br/>Message Handler"]
    end
    
    MainThread -->|"TrySubmitThreadpoolCallback"| EmulationThread
    EmulationThread -->|"WaitForMultipleObjects"| ContinueEvent
    EmulationThread -->|"WaitForMultipleObjects"| StopEvent
    MainThread -->|"SetEvent"| ContinueEvent
    MainThread -->|"SetEvent"| StopEvent
    
    EmulationThread -->|"Breakpoint/Complete/Error"| PostMessage
    PostMessage --> MSWWindowProc
    MSWWindowProc --> MainThread
```

**Sources:** [QuickAsm/MainFrame.cpp:105-107](), [QuickAsm/MainFrame.cpp:395-417](), [QuickAsm/MainFrame.cpp:458-461]()

## State Management and UI Integration

### Register Display and Editing

The register display system provides real-time CPU state visualization with filtering and editing capabilities:

```mermaid
graph LR
    subgraph "Register Definitions"
        AllRegisters["AllRegisters<br/>RegisterInfo Array"]
        RegisterInfo["RegisterInfo Struct<br/>(Name, Size, Category, Id)"]
        RegisterType["RegisterType Enum<br/>(General, Segment, FloatingPoint)"]
    end
    
    subgraph "UI Display"
        RegistersList["m_RegistersList<br/>wxListCtrl"]
        RegViewFilter["m_RegViewFilter<br/>Size Filter Bits"]
        SortIndicator["Sort by Column<br/>(Name, Size, Type)"]
    end
    
    subgraph "Value Management"
        ReadReg["m_Emulator.ReadReg<T>()"]
        WriteReg["m_Emulator.WriteReg<T>()"]
        EditDialog["wxGetTextFromUser<br/>Register Edit Dialog"]
    end
    
    AllRegisters --> RegisterInfo
    RegisterInfo --> RegisterType
    
    RegistersList --> RegViewFilter
    RegistersList --> SortIndicator
    RegistersList --> EditDialog
    
    ReadReg --> RegistersList
    EditDialog --> WriteReg
    WriteReg --> RegistersList
```

**Sources:** [QuickAsm/MainFrame.cpp:374-393](), [QuickAsm/MainFrame.cpp:419-435](), [QuickAsm/MainFrame.cpp:519-551]()

### Memory Viewer Integration

The memory viewer provides real-time visualization of the emulated CPU's memory space through direct host memory mapping:

- **Direct Mapping**: `m_Memory` buffer is mapped directly into the emulated CPU's address space
- **Real-time Updates**: Memory changes during execution are immediately visible in the hex viewer
- **Synchronized Navigation**: Memory viewer automatically scrolls to show the currently executing code

**Sources:** [QuickAsm/MainFrame.cpp:708-711](), [QuickAsm/MainFrame.cpp:34-35](), [QuickAsm/MainFrame.cpp:346-347]()

---

