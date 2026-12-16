<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 10 SDK and Public API · fetched 2026-11-16 -->

# SDK and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperdbg/hyperdbg.sln](hyperdbg/hyperdbg.sln)
- [hyperdbg/include/SDK/imports/user/HyperDbgLibImports.h](hyperdbg/include/SDK/imports/user/HyperDbgLibImports.h)
- [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp](hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/apic.cpp](hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/apic.cpp)
- [hyperdbg/libhyperdbg/code/debugger/kernel-level/kd.cpp](hyperdbg/libhyperdbg/code/debugger/kernel-level/kd.cpp)
- [hyperdbg/libhyperdbg/code/debugger/kernel-level/kernel-listening.cpp](hyperdbg/libhyperdbg/code/debugger/kernel-level/kernel-listening.cpp)
- [hyperdbg/libhyperdbg/code/export/export.cpp](hyperdbg/libhyperdbg/code/export/export.cpp)
- [hyperdbg/libhyperdbg/header/debugger.h](hyperdbg/libhyperdbg/header/debugger.h)
- [hyperdbg/libhyperdbg/header/globals.h](hyperdbg/libhyperdbg/header/globals.h)
- [hyperdbg/libhyperdbg/header/kd.h](hyperdbg/libhyperdbg/header/kd.h)
- [hyperdbg/libhyperdbg/header/libhyperdbg.h](hyperdbg/libhyperdbg/header/libhyperdbg.h)

</details>



## Purpose and Scope

This document describes HyperDbg's Software Development Kit (SDK) and public API provided through the `libhyperdbg.dll` library. The SDK enables external applications to integrate HyperDbg's debugging capabilities programmatically without directly interacting with the command-line interface.

For information about the internal command processing pipeline, see [Command Interface](#4). For details about the script engine's API specifically, see [Script Engine API](#10.2). For symbol parsing API, see [Symbol Parser API](#10.3). The complete library interface documentation is available at [Library Interface (libhyperdbg)](#10.1).

---

## Architecture Overview

The SDK provides a C-compatible API exported from `libhyperdbg.dll`, which acts as an intermediary layer between external applications and HyperDbg's kernel-mode components. All exported functions use the `hyperdbg_u_` prefix to distinguish them from internal functions.

**Title: SDK Architecture and Component Integration**

```mermaid
graph TB
    subgraph "External_Applications"
        CustomApp["Custom Application<br/>Uses hyperdbg_u_* API"]
        TestFramework["hyperdbg-test<br/>Test Suite"]
        CliWrapper["hyperdbg-cli<br/>CLI Application"]
    end
    
    subgraph "libhyperdbg_dll[libhyperdbg.dll - SDK Layer]"
        ExportAPI["export.cpp<br/>hyperdbg_u_load_vmm()<br/>hyperdbg_u_run_command()<br/>hyperdbg_u_read_memory()"]
        InternalImpl["Internal Functions<br/>HyperDbgLoadVmmModule()<br/>HyperDbgInterpreter()<br/>HyperDbgReadMemory()"]
        MessageSys["Message System<br/>ShowMessages()<br/>g_MessageHandler<br/>g_MessageHandlerSharedBuffer"]
        GlobalState["Global State<br/>g_DeviceHandle<br/>g_IsSerialConnectedToRemoteDebuggee<br/>g_ActiveProcessDebuggingState"]
    end
    
    subgraph "Communication_Layer"
        IOCTLComm["IOCTL via g_DeviceHandle<br/>DeviceIoControl()<br/>IOCTL_REGISTER_EVENT<br/>IOCTL_TERMINATE_VMX"]
        SerialComm["Serial/Named Pipe<br/>KdSendPacketToDebuggee()<br/>KdReceivePacketFromDebuggee()<br/>g_SerialRemoteComPortHandle"]
        EventSync["Event Synchronization<br/>g_KernelSyncronizationObjectsHandleTable<br/>DbgWaitForKernelResponse()"]
    end
    
    subgraph "Kernel_Mode"
        HyperkdDriver["hyperkd.sys<br/>Kernel Debugger Driver"]
        HyperhvModule["hyperhv.dll<br/>VMM Module"]
    end
    
    CustomApp --> ExportAPI
    TestFramework --> ExportAPI
    CliWrapper --> ExportAPI
    
    ExportAPI --> InternalImpl
    ExportAPI --> MessageSys
    InternalImpl --> GlobalState
    
    InternalImpl --> IOCTLComm
    InternalImpl --> SerialComm
    SerialComm --> EventSync
    
    IOCTLComm --> HyperkdDriver
    SerialComm --> HyperkdDriver
    HyperkdDriver --> HyperhvModule
```

The SDK operates in three modes:
- **Local VMI Mode**: Uses `g_DeviceHandle` and IOCTL calls via `DeviceIoControl()`
- **Kernel Debugger Mode**: Uses serial/named pipe via `KdSendPacketToDebuggee()` with packet types `DEBUGGER_REMOTE_PACKET_TYPE_*`
- **User Debugger Mode**: Uses `g_ActiveProcessDebuggingState` for user-mode process debugging

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:1-831](), [hyperdbg/include/SDK/imports/user/HyperDbgLibImports.h:1-303](), [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:1-942](), [hyperdbg/libhyperdbg/header/globals.h:465-699]()

---

## Exported Function Categories

The SDK exports functions organized into the following categories:

| Category | Function | Return Type | Key Parameters |
|----------|----------|-------------|----------------|
| **VMM Management** |
| VMX Support Detection | `hyperdbg_u_detect_vmx_support()` | `BOOLEAN` | None |
| Load VMM | `hyperdbg_u_load_vmm()` | `INT` | None |
| Unload VMM | `hyperdbg_u_unload_vmm()` | `INT` | None |
| Install Driver | `hyperdbg_u_install_vmm_driver()` | `INT` | None |
| Uninstall Driver | `hyperdbg_u_uninstall_vmm_driver()` | `INT` | None |
| Stop Driver | `hyperdbg_u_stop_vmm_driver()` | `INT` | None |
| **Command Execution** |
| Run Command | `hyperdbg_u_run_command()` | `INT` | `CHAR * command` |
| Test Parser | `hyperdbg_u_test_command_parser()` | `BOOLEAN` | `CHAR * command, UINT32 number_of_tokens, CHAR ** tokens_list` |
| Show Tokens | `hyperdbg_u_test_command_parser_show_tokens()` | `VOID` | `CHAR * command` |
| **Connection Management** |
| Local Connect | `hyperdbg_u_connect_local_debugger()` | `VOID` | None |
| Remote Connect | `hyperdbg_u_connect_remote_debugger()` | `BOOLEAN` | `const CHAR * ip, const CHAR * port` |
| Serial Connect | `hyperdbg_u_connect_remote_debugger_using_com_port()` | `BOOLEAN` | `const CHAR * port_name, DWORD baudrate, BOOLEAN pause_after_connection` |
| Named Pipe Connect | `hyperdbg_u_connect_remote_debugger_using_named_pipe()` | `BOOLEAN` | `const CHAR * named_pipe, BOOLEAN pause_after_connection` |
| **Execution Control** |
| Continue | `hyperdbg_u_continue_debuggee()` | `VOID` | None |
| Pause | `hyperdbg_u_pause_debuggee()` | `VOID` | None |
| Set Breakpoint | `hyperdbg_u_set_breakpoint()` | `BOOLEAN` | `UINT64 address, UINT32 pid, UINT32 tid, UINT32 core_numer` |
| **Memory Operations** |
| Read Memory | `hyperdbg_u_read_memory()` | `BOOLEAN` | `UINT64 target_address, DEBUGGER_READ_MEMORY_TYPE memory_type, DEBUGGER_READ_READING_TYPE reading_Type, UINT32 pid, UINT32 size` |
| Write Memory | `hyperdbg_u_write_memory()` | `BOOLEAN` | `PVOID destination_address, DEBUGGER_EDIT_MEMORY_TYPE memory_type, UINT32 process_id, PVOID source_address, UINT32 number_of_bytes` |
| Show Memory | `hyperdbg_u_show_memory_or_disassemble()` | `VOID` | `DEBUGGER_SHOW_MEMORY_STYLE style, UINT64 address, DEBUGGER_READ_MEMORY_TYPE memory_type` |
| **Register Operations** |
| Read All Registers | `hyperdbg_u_read_all_registers()` | `BOOLEAN` | `GUEST_REGS * guest_registers, GUEST_EXTRA_REGISTERS * extra_registers` |
| Read Register | `hyperdbg_u_read_target_register()` | `BOOLEAN` | `REGS_ENUM register_id, UINT64 * target_register` |
| Write Register | `hyperdbg_u_write_target_register()` | `BOOLEAN` | `REGS_ENUM register_id, UINT64 value` |
| **Stepping** |
| Step In | `hyperdbg_u_stepping_regular_step_in()` | `BOOLEAN` | None |
| Instrumentation Step | `hyperdbg_u_stepping_instrumentation_step_in()` | `BOOLEAN` | None |
| Step Over | `hyperdbg_u_stepping_step_over()` | `BOOLEAN` | None |
| **Script Engine** |
| Run Script | `hyperdbg_u_run_script()` | `BOOLEAN` | `CHAR * Expr, BOOLEAN ShowErrorMessageIfAny` |
| Eval Expression | `hyperdbg_u_eval_expression()` | `UINT64` | `CHAR * Expr, PBOOLEAN HasError` |
| **Message Handling** |
| Set Callback | `hyperdbg_u_set_text_message_callback()` | `VOID` | `PVOID handler` |
| Set Shared Buffer Callback | `hyperdbg_u_set_text_message_callback_using_shared_buffer()` | `PVOID` | `PVOID handler` |
| Unset Callback | `hyperdbg_u_unset_text_message_callback()` | `VOID` | None |

**Sources:** [hyperdbg/include/SDK/imports/user/HyperDbgLibImports.h:27-303](), [hyperdbg/libhyperdbg/code/export/export.cpp:21-831]()

---

## Core API Functions

### VMM Lifecycle Management

```mermaid
graph LR
    Detect["hyperdbg_u_detect_vmx_support()"]
    Install["hyperdbg_u_install_vmm_driver()"]
    Load["hyperdbg_u_load_vmm()"]
    Unload["hyperdbg_u_unload_vmm()"]
    Uninstall["hyperdbg_u_uninstall_vmm_driver()"]
    Stop["hyperdbg_u_stop_vmm_driver()"]
    
    Detect --> Install
    Install --> Load
    Load --> Unload
    Unload --> Stop
    Stop --> Uninstall
```

The VMM lifecycle functions manage the hypervisor driver installation and loading:

- `hyperdbg_u_detect_vmx_support()` - Checks CPU support for Intel VT-x ([export.cpp:27-30]())
- `hyperdbg_u_install_vmm_driver()` - Installs the driver service ([export.cpp:72-75]())
- `hyperdbg_u_load_vmm()` - Loads and initializes the VMM ([export.cpp:50-53]())
- `hyperdbg_u_unload_vmm()` - Unloads the VMM ([export.cpp:60-64]())
- `hyperdbg_u_stop_vmm_driver()` - Stops the driver service ([export.cpp:93-97]())
- `hyperdbg_u_uninstall_vmm_driver()` - Removes the driver ([export.cpp:82-86]())

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:21-97](), [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:562-668]()

### Command Execution Interface

```mermaid
graph TB
    RunCommand["hyperdbg_u_run_command(command)"]
    Interpreter["HyperDbgInterpreter(command)"]
    Parser["Command Parser"]
    Dispatcher["Command Dispatcher"]
    
    subgraph "Execution Paths"
        LocalIOCTL["Local IOCTL<br/>g_DeviceHandle"]
        SerialKD["Serial KD<br/>KdSendPacketToDebuggee"]
        UserDebugger["User Debugger<br/>UdSendCommand"]
    end
    
    RunCommand --> Interpreter
    Interpreter --> Parser
    Parser --> Dispatcher
    
    Dispatcher --> LocalIOCTL
    Dispatcher --> SerialKD
    Dispatcher --> UserDebugger
```

The `hyperdbg_u_run_command()` function provides a unified interface for executing any HyperDbg command. It accepts a command string and routes it through the same interpreter used by the CLI.

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:104-108](), [hyperdbg/hyperdbg-cli/hyperdbg-cli.cpp:154-165]()

### Connection Management Functions

The SDK supports multiple connection modes for different debugging scenarios:

| Function | Purpose | Connection Type |
|----------|---------|----------------|
| `hyperdbg_u_connect_local_debugger()` | Connect to local VMM | IOCTL |
| `hyperdbg_u_connect_remote_debugger(ip, port)` | Connect via network | TCP/IP |
| `hyperdbg_u_connect_remote_debugger_using_com_port()` | Connect via serial | COM port |
| `hyperdbg_u_connect_remote_debugger_using_named_pipe()` | Connect via pipe | Named pipe |
| `hyperdbg_u_debug_close_remote_debugger()` | Close connection | All types |

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:238-534](), [hyperdbg/libhyperdbg/header/debugger.h:285-294]()

---

## Memory and Register Operations

### Memory Access API

**Title: Memory Read/Write Operation Flow**

```mermaid
graph TB
    subgraph "SDK_API[SDK API Layer]"
        ReadMemAPI["hyperdbg_u_read_memory()<br/>target_address, memory_type<br/>reading_Type, pid, size"]
        WriteMemAPI["hyperdbg_u_write_memory()<br/>destination_address, memory_type<br/>process_id, source_address"]
        ShowMemAPI["hyperdbg_u_show_memory_or_disassemble()<br/>style, address, memory_type"]
    end
    
    subgraph "Internal_Layer[Internal Implementation]"
        HyperDbgRead["HyperDbgReadMemory()"]
        HyperDbgWrite["HyperDbgWriteMemory()"]
        HyperDbgShow["HyperDbgShowMemoryOrDisassemble()"]
    end
    
    subgraph "Communication_Layer[Communication]"
        CheckMode{"g_IsSerialConnectedToRemoteDebuggee?"}
        KdReadPacket["KdSendReadMemoryPacketToDebuggee()<br/>DEBUGGER_REMOTE_PACKET_REQUESTED_ACTION_ON_VMX_ROOT_READ_MEMORY"]
        KdEditPacket["KdSendEditMemoryPacketToDebuggee()<br/>DEBUGGER_REMOTE_PACKET_REQUESTED_ACTION_ON_VMX_ROOT_EDIT_MEMORY"]
        LocalIOCTL["DeviceIoControl(g_DeviceHandle)<br/>IOCTL_DEBUGGER_READ_MEMORY<br/>IOCTL_DEBUGGER_EDIT_MEMORY"]
        WaitResponse["DbgWaitForKernelResponse()<br/>DEBUGGER_SYNCRONIZATION_OBJECT_KERNEL_DEBUGGER_READ_MEMORY"]
    end
    
    subgraph "Structures[Data Structures]"
        ReadStruct["DEBUGGER_READ_MEMORY<br/>ReadAddress<br/>MemoryType: READ_FROM_KERNEL/READ_FROM_VMX_ROOT<br/>AddressMode: DEBUGGER_READ_PHYSICAL_ADDRESS/VIRTUAL"]
        EditStruct["DEBUGGER_EDIT_MEMORY<br/>Address<br/>MemoryType: EDIT_PHYSICAL_MEMORY/EDIT_VIRTUAL_MEMORY<br/>ProcessId"]
    end
    
    ReadMemAPI --> HyperDbgRead
    WriteMemAPI --> HyperDbgWrite
    ShowMemAPI --> HyperDbgShow
    
    HyperDbgRead --> CheckMode
    HyperDbgWrite --> CheckMode
    
    CheckMode -->|Serial/Named Pipe| KdReadPacket
    CheckMode -->|Serial/Named Pipe| KdEditPacket
    CheckMode -->|Local VMI| LocalIOCTL
    
    KdReadPacket --> ReadStruct
    KdEditPacket --> EditStruct
    KdReadPacket --> WaitResponse
    KdEditPacket --> WaitResponse
    
    LocalIOCTL --> ReadStruct
    LocalIOCTL --> EditStruct
```

Memory operations support the following types and modes:

**Memory Types (`DEBUGGER_READ_MEMORY_TYPE`):**
- `READ_FROM_KERNEL` - Read from kernel context
- `READ_FROM_VMX_ROOT` - Read from VMX root mode

**Address Modes:**
- `DEBUGGER_READ_PHYSICAL_ADDRESS` - Physical memory access
- `DEBUGGER_READ_VIRTUAL_ADDRESS` - Virtual memory access (requires PID)

**Edit Memory Types (`DEBUGGER_EDIT_MEMORY_TYPE`):**
- `EDIT_PHYSICAL_MEMORY` - Write to physical memory
- `EDIT_VIRTUAL_MEMORY` - Write to virtual memory

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:364-483](), [hyperdbg/libhyperdbg/code/debugger/kernel-level/kd.cpp:590-658](), [hyperdbg/include/SDK/Headers/DataTypes.h]()

### Register Access API

```mermaid
graph LR
    subgraph "Read Operations"
        ReadAll["hyperdbg_u_read_all_registers()"]
        ReadTarget["hyperdbg_u_read_target_register()"]
        ShowAll["hyperdbg_u_show_all_registers()"]
        ShowTarget["hyperdbg_u_show_target_register()"]
    end
    
    subgraph "Write Operations"
        WriteTarget["hyperdbg_u_write_target_register()"]
    end
    
    subgraph "Implementation"
        HyperDbgReadAll["HyperDbgReadAllRegisters()"]
        HyperDbgReadTarget["HyperDbgReadTargetRegister()"]
        HyperDbgWriteTarget["HyperDbgWriteTargetRegister()"]
    end
    
    ReadAll --> HyperDbgReadAll
    ReadTarget --> HyperDbgReadTarget
    WriteTarget --> HyperDbgWriteTarget
    
    ShowAll --> HyperDbgReadAll
    ShowTarget --> HyperDbgReadTarget
```

Register operations use the `REGS_ENUM` enumeration to specify target registers. The API supports reading all registers at once or individual register access.

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:410-463](), [hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/r.cpp:174-346]()

---

## Message Callback System

The SDK provides a flexible callback mechanism for handling output messages, allowing applications to intercept and process HyperDbg's output instead of using `printf()`.

**Title: Message Callback System Flow**

```mermaid
graph TB
    subgraph "SDK_Setup[SDK Setup Functions]"
        SetCallback["hyperdbg_u_set_text_message_callback(handler)<br/>Sets g_MessageHandler"]
        SetShared["hyperdbg_u_set_text_message_callback_using_shared_buffer(handler)<br/>Allocates g_MessageHandlerSharedBuffer"]
        Unset["hyperdbg_u_unset_text_message_callback()<br/>Clears g_MessageHandler<br/>Frees g_MessageHandlerSharedBuffer"]
    end
    
    subgraph "Message_Flow[Message Routing in ShowMessages()]"
        ShowMsg["ShowMessages(const char * Fmt, ...)"]
        CheckHandler{"g_MessageHandler != NULL?"}
        CheckShared{"g_MessageHandlerSharedBuffer != NULL?"}
        DirectCallback["((SendMessageWithParamCallback)g_MessageHandler)(TempMessage)"]
        SharedCallback["memcpy to g_MessageHandlerSharedBuffer<br/>((SendMessageWWithSharedBufferCallback)g_MessageHandler)()"]
        DefaultPrint["vprintf(Fmt, Args)"]
    end
    
    subgraph "Message_Sources[Message Sources]"
        Commands["Command Results"]
        KernelLogs["Kernel Logs via IRP"]
        DebuggerOutput["Debugger Output"]
        EventOutput["Event Output"]
    end
    
    subgraph "Global_State[Global Variables]"
        MsgHandler["g_MessageHandler: PVOID"]
        SharedBuf["g_MessageHandlerSharedBuffer: PVOID<br/>Size: COMMUNICATION_BUFFER_SIZE + TCP_END_OF_BUFFER_CHARS_COUNT"]
        LogFile["g_LogOpenFile: ofstream<br/>if g_LogOpened == TRUE"]
    end
    
    SetCallback --> MsgHandler
    SetShared --> MsgHandler
    SetShared --> SharedBuf
    Unset --> MsgHandler
    Unset --> SharedBuf
    
    Commands --> ShowMsg
    KernelLogs --> ShowMsg
    DebuggerOutput --> ShowMsg
    EventOutput --> ShowMsg
    
    ShowMsg --> CheckHandler
    CheckHandler -->|Yes| CheckShared
    CheckHandler -->|No| DefaultPrint
    CheckShared -->|Yes| SharedCallback
    CheckShared -->|No| DirectCallback
    
    SharedCallback --> SharedBuf
    DirectCallback --> MsgHandler
    ShowMsg --> LogFile
```

### Callback Function Signatures and Usage

**Direct Callback Type:**
```c
typedef void (*SendMessageWithParamCallback)(const char* message);
```
The callback receives a null-terminated string and must process it immediately as the buffer may be reused.

**Shared Buffer Callback Type:**
```c
typedef void (*SendMessageWWithSharedBufferCallback)(void);
```
The callback reads from `g_MessageHandlerSharedBuffer`, which is populated before the callback is invoked. The buffer persists between calls.

**Buffer Constants:**
- `COMMUNICATION_BUFFER_SIZE` - Base buffer size (defined in SDK headers)
- `TCP_END_OF_BUFFER_CHARS_COUNT` - Additional bytes for TCP terminator (4 bytes)

**Example Usage:**
```c
void MyMessageHandler(const char* message) {
    // Process message
    LogToFile(message);
}

// Setup
hyperdbg_u_set_text_message_callback(MyMessageHandler);

// Or with shared buffer
void* sharedBuffer = hyperdbg_u_set_text_message_callback_using_shared_buffer(MySharedBufferHandler);
```

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:161-191](), [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:47-89](), [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:98-164](), [hyperdbg/include/SDK/Headers/Constants.h]()

---

## Script Engine Integration

The SDK exposes script engine functionality for programmatic expression evaluation and execution:

```mermaid
graph TB
    RunScript["hyperdbg_u_run_script(expr, show_errors)"]
    EvalExpr["hyperdbg_u_eval_expression(expr, has_error)"]
    
    subgraph "Internal Functions"
        ExecuteExpr["ScriptEngineExecuteSingleExpression()"]
        EvalSingle["ScriptEngineEvalSingleExpression()"]
    end
    
    subgraph "Script Engine Core"
        Parser["ScriptEngineParseWrapper()"]
        Executor["Script Executor"]
        GetValue["GetValue/SetValue"]
    end
    
    subgraph "Execution Context"
        KernelDebugger["Kernel Debugger<br/>g_IsSerialConnectedToRemoteDebuggee"]
        UserDebugger["User Debugger<br/>g_ActiveProcessDebuggingState"]
        LocalVMI["Local VMI Mode<br/>ScriptEngineEvalUInt64StyleExpressionWrapper"]
    end
    
    RunScript --> ExecuteExpr
    EvalExpr --> EvalSingle
    
    ExecuteExpr --> Parser
    EvalSingle --> Parser
    
    Parser --> Executor
    Executor --> GetValue
    
    ExecuteExpr --> KernelDebugger
    ExecuteExpr --> UserDebugger
    EvalSingle --> LocalVMI
```

### Script Execution Functions

**`hyperdbg_u_run_script(Expr, ShowErrorMessageIfAny)`**
- Executes a script expression in the target debuggee context
- Returns `BOOLEAN` indicating success
- Example: `hyperdbg_u_run_script("@rax = 0x1234;", TRUE)`

**`hyperdbg_u_eval_expression(Expr, HasError)`**
- Evaluates an expression and returns the result as `UINT64`
- Sets `HasError` flag if evaluation fails
- Example: `result = hyperdbg_u_eval_expression("@rcx + 0x100", &has_error)`

Both functions automatically prepend `formats()` wrapper when evaluating expressions and work in the context of either kernel debugger or user-mode debugger.

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:809-831](), [hyperdbg/libhyperdbg/code/debugger/script-engine/script-engine.cpp:30-198]()

---

## Debugging Control API

### Execution Control

```mermaid
graph LR
    Continue["hyperdbg_u_continue_debuggee()"]
    Pause["hyperdbg_u_pause_debuggee()"]
    Breakpoint["hyperdbg_u_set_breakpoint(addr, pid, tid, core)"]
    
    subgraph "Stepping Functions"
        StepIn["hyperdbg_u_stepping_regular_step_in()"]
        InstrStep["hyperdbg_u_stepping_instrumentation_step_in()"]
        StepOver["hyperdbg_u_stepping_step_over()"]
        StepOverGu["hyperdbg_u_stepping_step_over_for_gu()"]
        TrackStep["hyperdbg_u_stepping_instrumentation_step_in_for_tracking()"]
    end
    
    Continue --> CommandGRequest
    Pause --> CommandPauseRequest
    Breakpoint --> CommandBpRequest
    
    StepIn --> SteppingRegularStepIn
    InstrStep --> SteppingInstrumentationStepIn
    StepOver --> SteppingStepOver
    StepOverGu --> SteppingStepOverForGu
    TrackStep --> SteppingInstrumentationStepInForTracking
```

### Breakpoint API

The `hyperdbg_u_set_breakpoint()` function accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `address` | `UINT64` | Target address for breakpoint |
| `pid` | `UINT32` | Process ID (0 for all processes) |
| `tid` | `UINT32` | Thread ID (0 for all threads) |
| `core_number` | `UINT32` | CPU core number (0xFFFFFFFF for all cores) |

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:258-292](), [hyperdbg/libhyperdbg/header/debugger.h:228-234]()

---

## Custom Driver Path Configuration

Applications can specify custom locations for the HyperDbg driver files:

```mermaid
graph TB
    SetCustom["hyperdbg_u_set_custom_driver_path(path, name)"]
    UseDefault["hyperdbg_u_use_default_driver_path()"]
    
    subgraph "Global Variables"
        Location["g_DriverLocation[MAX_PATH]"]
        Name["g_DriverName[MAX_PATH]"]
        UseCustomFlag["g_UseCustomDriverLocation"]
    end
    
    subgraph "Validation"
        CheckPathLen["strlen(path) <= MAX_PATH"]
        CheckNameLen["strlen(name) <= MAX_PATH"]
    end
    
    SetCustom --> CheckPathLen
    SetCustom --> CheckNameLen
    CheckPathLen --> Location
    CheckNameLen --> Name
    SetCustom --> UseCustomFlag
    
    UseDefault --> UseCustomFlag
```

This is useful for:
- Testing different driver versions
- Custom deployment scenarios
- Embedding HyperDbg in larger applications

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:302-347]()

---

## User-Mode Process Debugging

The SDK provides functions to start and attach to user-mode processes:

```mermaid
graph TB
    Start["hyperdbg_u_start_process(path)"]
    StartArgs["hyperdbg_u_start_process_with_args(path, args)"]
    
    subgraph "Internal Implementation"
        UdAttach["UdAttachToProcess(NULL, path, args, FALSE)"]
    end
    
    subgraph "Process State"
        ActiveState["g_ActiveProcessDebuggingState"]
        IsActive["IsActive"]
        IsPaused["IsPaused"]
        ProcessToken["ProcessDebuggingToken"]
        ThreadId["ThreadId"]
    end
    
    Start --> UdAttach
    StartArgs --> UdAttach
    
    UdAttach --> ActiveState
    ActiveState --> IsActive
    ActiveState --> IsPaused
    ActiveState --> ProcessToken
    ActiveState --> ThreadId
```

The process debugging state is tracked globally in `g_ActiveProcessDebuggingState`, which is checked before allowing register/memory operations.

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:557-581](), [hyperdbg/libhyperdbg/header/globals.h:351-356]()

---

## Hardware and System Query API

The SDK exposes functions to query hardware state and system information through a unified APIC request system.

**Title: APIC and Hardware Query Flow**

```mermaid
graph TB
    subgraph "SDK_API[SDK API Functions]"
        GetLocalApic["hyperdbg_u_get_local_apic(local_apic, is_using_x2apic)"]
        GetIoApic["hyperdbg_u_get_io_apic(io_apic)"]
        GetIdt["hyperdbg_u_get_idt_entry(idt_packet)"]
        PerformSmi["hyperdbg_u_perform_smi_operation(SmiOperation)"]
    end
    
    subgraph "Internal[Internal Implementation]"
        HyperDbgGetLocalApic["HyperDbgGetLocalApic()"]
        HyperDbgGetIoApic["HyperDbgGetIoApic()"]
        HyperDbgGetIdtEntry["HyperDbgGetIdtEntry()"]
        HyperDbgPerformSmiOp["HyperDbgPerformSmiOperation()"]
        CommandApicSend["CommandApicSendRequest(ApicType, Buffer, Size)"]
    end
    
    subgraph "Request_Types[DEBUGGER_APIC_REQUEST_TYPE]"
        LocalApicType["DEBUGGER_APIC_REQUEST_TYPE_READ_LOCAL_APIC"]
        IoApicType["DEBUGGER_APIC_REQUEST_TYPE_READ_IO_APIC"]
    end
    
    subgraph "Communication[Communication Layer]"
        CheckSerial{"g_IsSerialConnectedToRemoteDebuggee?"}
        KdSendApic["KdSendApicActionPacketsToDebuggee()"]
        KdSendSmi["KdSendSmiPacketsToDebuggee()"]
        KdSendIdt["KdSendQueryIdtPacketsToDebuggee()"]
        DeviceIo["DeviceIoControl(g_DeviceHandle)<br/>IOCTL_PERFORM_ACTIONS_ON_APIC<br/>IOCTL_SMI_OPERATION<br/>IOCTL_GET_IDT_ENTRIES"]
    end
    
    subgraph "Structures[Data Structures]"
        ApicReq["DEBUGGER_APIC_REQUEST<br/>ApicType<br/>IsUsingX2APIC<br/>KernelStatus"]
        LapicPage["LAPIC_PAGE<br/>Id, Version, TPR, PPR<br/>LvtLINT0, LvtLINT1<br/>ISR[8], TMR[8], IRR[8]"]
        IoApicPacket["IO_APIC_ENTRY_PACKETS<br/>NumberOfEntries<br/>Entries[]"]
        IdtPacket["INTERRUPT_DESCRIPTOR_TABLE_ENTRIES_PACKETS<br/>NumberOfEntries<br/>IdtEntries[]"]
        SmiPacket["SMI_OPERATION_PACKETS<br/>SmiOperationType<br/>ProcessorId"]
    end
    
    GetLocalApic --> HyperDbgGetLocalApic
    GetIoApic --> HyperDbgGetIoApic
    GetIdt --> HyperDbgGetIdtEntry
    PerformSmi --> HyperDbgPerformSmiOp
    
    HyperDbgGetLocalApic --> CommandApicSend
    HyperDbgGetIoApic --> CommandApicSend
    
    CommandApicSend --> LocalApicType
    CommandApicSend --> IoApicType
    CommandApicSend --> CheckSerial
    
    HyperDbgGetIdtEntry --> CheckSerial
    HyperDbgPerformSmiOp --> CheckSerial
    
    CheckSerial -->|Serial/Named Pipe| KdSendApic
    CheckSerial -->|Serial/Named Pipe| KdSendSmi
    CheckSerial -->|Serial/Named Pipe| KdSendIdt
    CheckSerial -->|Local VMI| DeviceIo
    
    KdSendApic --> ApicReq
    ApicReq --> LapicPage
    ApicReq --> IoApicPacket
    
    KdSendIdt --> IdtPacket
    KdSendSmi --> SmiPacket
```

### LAPIC_PAGE Structure Fields

The `LAPIC_PAGE` structure contains the complete Local APIC register state:

| Field | Offset | Description |
|-------|--------|-------------|
| `Id` | 0x20 | APIC ID Register |
| `Version` | 0x30 | Version Register (Version \| MaxLVT \| EOI broadcast) |
| `TPR` | 0x80 | Task Priority Register |
| `ProcessorPriority` | 0xA0 | Processor Priority Register |
| `LogicalDestination` | 0xD0 | Logical Destination Register |
| `SpuriousInterruptVector` | 0xF0 | Spurious Interrupt Vector Register |
| `ISR[8]` | 0x100-0x170 | In-Service Register (256 bits) |
| `TMR[8]` | 0x180-0x1F0 | Trigger Mode Register (256 bits) |
| `IRR[8]` | 0x200-0x270 | Interrupt Request Register (256 bits) |
| `LvtTimer` | 0x320 | LVT Timer Register |
| `LvtThermalSensor` | 0x330 | LVT Thermal Sensor Register |
| `LvtPerfMonCounters` | 0x340 | LVT Performance Monitoring Counters Register |
| `LvtLINT0` | 0x350 | LVT LINT0 Register |
| `LvtLINT1` | 0x360 | LVT LINT1 Register |
| `LvtError` | 0x370 | LVT Error Register |
| `InitialCount` | 0x380 | Initial Count Register (Timer) |
| `CurrentCount` | 0x390 | Current Count Register (Timer) |
| `DivideConfiguration` | 0x3E0 | Divide Configuration Register |

The `IsUsingX2APIC` output parameter indicates whether the system is using x2APIC mode (MSR-based) or xAPIC mode (memory-mapped).

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:697-740](), [hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/apic.cpp:45-157](), [hyperdbg/libhyperdbg/header/debugger.h:260-306](), [hyperdbg/include/SDK/Headers/DataTypes.h]()

---

## Transparency Mode API

The SDK provides functions to enable/disable transparent mode for anti-detection:

```mermaid
graph LR
    Enable["hyperdbg_u_enable_transparent_mode(pid, name, is_pid)"]
    Disable["hyperdbg_u_disable_transparent_mode()"]
    
    subgraph "Internal Functions"
        HyperDbgEnable["HyperDbgEnableTransparentMode()"]
        HyperDbgDisable["HyperDbgDisableTransparentMode()"]
    end
    
    subgraph "Target Selection"
        ByPid["By Process ID"]
        ByName["By Process Name"]
    end
    
    Enable --> HyperDbgEnable
    Disable --> HyperDbgDisable
    
    Enable --> ByPid
    Enable --> ByName
```

Transparency mode modifies hypervisor behavior to hide its presence from the specified process, useful for debugging malware and anti-debugging software.

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:786-801](), [hyperdbg/libhyperdbg/header/debugger.h:309-312]()

---

## Integration Example

The following diagram shows how the HyperDbg CLI uses the SDK internally:

```mermaid
graph TB
    subgraph "hyperdbg-cli.cpp"
        Main["main(argc, argv)"]
        ShowSig["hyperdbg_u_show_signature()"]
        ReadLine["getline(cin, command)"]
        CheckMulti["hyperdbg_u_check_multiline_command()"]
        RunCmd["hyperdbg_u_run_command(command)"]
    end
    
    subgraph "libhyperdbg.dll Exports"
        ShowSignature["hyperdbg_u_show_signature()"]
        CheckMultiline["hyperdbg_u_check_multiline_command()"]
        RunCommand["hyperdbg_u_run_command()"]
        ScriptExecute["hyperdbg_u_script_read_file_and_execute_commandline()"]
    end
    
    subgraph "Internal Implementation"
        Interpreter["HyperDbgInterpreter()"]
        CommandParser["Command Parser"]
        CommandDispatch["Command Dispatcher"]
    end
    
    Main --> ShowSig
    ShowSig --> ShowSignature
    
    Main --> ReadLine
    ReadLine --> CheckMulti
    CheckMulti --> CheckMultiline
    
    ReadLine --> RunCmd
    RunCmd --> RunCommand
    
    RunCommand --> Interpreter
    Interpreter --> CommandParser
    CommandParser --> CommandDispatch
    
    Main -.->|--script arg| ScriptExecute
```

The CLI is a thin wrapper around SDK functions, demonstrating how external applications can achieve similar functionality.

**Sources:** [hyperdbg/hyperdbg-cli/hyperdbg-cli.cpp:36-173]()

---

## Testing and Validation API

The SDK includes functions for testing command parsing:

```mermaid
graph LR
    Test["hyperdbg_u_test_command_parser()"]
    ShowTokens["hyperdbg_u_test_command_parser_show_tokens()"]
    
    subgraph "Parameters"
        Command["command string"]
        NumTokens["number_of_tokens"]
        TokensList["tokens_list"]
        FailedNum["failed_token_num"]
        FailedPos["failed_token_position"]
    end
    
    Test --> HyperDbgTestCommandParser
    ShowTokens --> HyperDbgTestCommandParserShowTokens
    
    Command --> Test
    NumTokens --> Test
    TokensList --> Test
```

These functions are primarily used for testing the command parser and validating command syntax.

**Sources:** [hyperdbg/libhyperdbg/code/export/export.cpp:119-140]()

---

## Error Handling

All SDK functions that return `BOOLEAN` use the following convention:
- `TRUE` - Operation succeeded
- `FALSE` - Operation failed

Functions that return `INT` typically use:
- `0` - Success
- `1` - Failure

Error details are often sent through the message callback system or returned via output parameters. Applications should always check return values and handle errors appropriately.

For kernel status codes, the `ShowErrorMessage()` function can be used to display descriptive error messages based on error codes from the kernel.

**Sources:** [hyperdbg/libhyperdbg/header/debugger.h:127-128]()

---

## Thread Safety and Concurrency

The SDK maintains several global state variables that affect thread safety:

| Global Variable | Type | Purpose | Thread Safe |
|-----------------|------|---------|-------------|
| `g_DeviceHandle` | `HANDLE` | Driver device handle | No - synchronize access |
| `g_IsSerialConnectedToRemoteDebuggee` | `BOOLEAN` | Connection state | No - read-only during operations |
| `g_ActiveProcessDebuggingState` | `ACTIVE_DEBUGGING_PROCESS` | User debugger state | No - single-threaded design |
| `g_MessageHandler` | `PVOID` | Callback function pointer | No - set before operations |
| `g_KernelSyncronizationObjectsHandleTable` | `DEBUGGER_SYNCRONIZATION_EVENTS_STATE[]` | Event synchronization | Yes - uses event handles |

Applications using the SDK should generally not call functions from multiple threads simultaneously, as the internal state is not designed for concurrent access. The recommended pattern is to use a single thread for all SDK interactions.

**Sources:** [hyperdbg/libhyperdbg/header/globals.h:1-699](), [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:17-39]()

---

