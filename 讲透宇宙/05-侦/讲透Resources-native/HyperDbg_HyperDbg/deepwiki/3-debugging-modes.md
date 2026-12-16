<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 3 Debugging Modes · fetched 2026-11-16 -->

# Debugging Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [hyperdbg/hyperhv/code/hooks/ept-hook/ExecTrap.c](hyperdbg/hyperhv/code/hooks/ept-hook/ExecTrap.c)
- [hyperdbg/hyperhv/code/interface/Dispatch.c](hyperdbg/hyperhv/code/interface/Dispatch.c)
- [hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c](hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c)
- [hyperdbg/hyperkd/code/debugger/user-level/Attaching.c](hyperdbg/hyperkd/code/debugger/user-level/Attaching.c)
- [hyperdbg/hyperkd/code/debugger/user-level/Ud.c](hyperdbg/hyperkd/code/debugger/user-level/Ud.c)
- [hyperdbg/hyperkd/header/debugger/user-level/Attaching.h](hyperdbg/hyperkd/header/debugger/user-level/Attaching.h)
- [hyperdbg/hyperkd/header/debugger/user-level/Ud.h](hyperdbg/hyperkd/header/debugger/user-level/Ud.h)
- [hyperdbg/hyperkd/header/globals/Global.h](hyperdbg/hyperkd/header/globals/Global.h)
- [hyperdbg/include/SDK/headers/Constants.h](hyperdbg/include/SDK/headers/Constants.h)
- [hyperdbg/include/SDK/headers/RequestStructures.h](hyperdbg/include/SDK/headers/RequestStructures.h)
- [hyperdbg/include/SDK/imports/user/HyperDbgLibImports.h](hyperdbg/include/SDK/imports/user/HyperDbgLibImports.h)
- [hyperdbg/include/config/Configuration.h](hyperdbg/include/config/Configuration.h)
- [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp](hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/apic.cpp](hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/apic.cpp)
- [hyperdbg/libhyperdbg/code/debugger/kernel-level/kd.cpp](hyperdbg/libhyperdbg/code/debugger/kernel-level/kd.cpp)
- [hyperdbg/libhyperdbg/code/debugger/kernel-level/kernel-listening.cpp](hyperdbg/libhyperdbg/code/debugger/kernel-level/kernel-listening.cpp)
- [hyperdbg/libhyperdbg/code/debugger/user-level/ud.cpp](hyperdbg/libhyperdbg/code/debugger/user-level/ud.cpp)
- [hyperdbg/libhyperdbg/code/export/export.cpp](hyperdbg/libhyperdbg/code/export/export.cpp)
- [hyperdbg/libhyperdbg/header/debugger.h](hyperdbg/libhyperdbg/header/debugger.h)
- [hyperdbg/libhyperdbg/header/globals.h](hyperdbg/libhyperdbg/header/globals.h)
- [hyperdbg/libhyperdbg/header/kd.h](hyperdbg/libhyperdbg/header/kd.h)
- [hyperdbg/libhyperdbg/header/libhyperdbg.h](hyperdbg/libhyperdbg/header/libhyperdbg.h)
- [hyperdbg/libhyperdbg/header/ud.h](hyperdbg/libhyperdbg/header/ud.h)

</details>



## Purpose and Scope

This document provides an overview of HyperDbg's four debugging modes and explains when to use each mode. Each mode serves different debugging scenarios with distinct communication mechanisms and capabilities.

For detailed information about individual modes, see:
- Local Debugging: [3.1](#3.1)
- Remote VMI Mode: [3.2](#3.2)  
- Kernel Debugger Mode: [3.3](#3.3)
- User-Mode Debugging: [3.4](#3.4)

For system architecture details, see [System Architecture](#2). For communication layer details, see [Communication Mechanisms](#2.4).

---

## Overview of Debugging Modes

HyperDbg supports four distinct debugging modes, each designed for specific use cases. The debugger tracks the active mode using global state variables in both user-mode and kernel-mode components.

### Mode Classification

```mermaid
graph TB
    Root["HyperDbg Debugging Modes"]
    
    Local["Local Debugging<br/>Same Machine"]
    Remote["Remote Debugging<br/>Separate Machines"]
    UserMode["User-Mode Debugging<br/>Process Level"]
    
    VMI["VMI Mode<br/>Guest Running"]
    KD["Debugger Mode<br/>Guest Paused"]
    
    Root --> Local
    Root --> Remote
    Root --> UserMode
    
    Remote --> VMI
    Remote --> KD
    
    Local -.->|Can Use| UserMode
    VMI -.->|Can Use| UserMode
    KD -.->|Can Use| UserMode
```

**Mode Classification by Target and Communication**

Sources: [hyperdbg/libhyperdbg/code/export/export.cpp:238-277](), [CHANGELOG.md:106-151]()

---

## Mode Comparison Table

| Mode | Communication | Target State | Use Case | State Variable |
|------|--------------|--------------|----------|----------------|
| **Local** | IOCTL | Running | Single machine debugging | `g_IsConnectedToHyperDbgLocally` |
| **VMI (Remote)** | TCP/IP | Running | Remote debugging, guest continues execution | `g_IsConnectedToRemoteDebugger` |
| **Debugger (Remote)** | Serial/Named Pipe | Paused | Kernel debugging, breakpoints | `g_IsSerialConnectedToRemoteDebuggee` |
| **User-Mode** | Varies | Mixed | Process debugging with thread interception | `g_UserDebuggerState` |

Sources: [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:19-38](), [hyperdbg/hyperkd/header/globals/Global.h:1-20]()

---

## Detailed Mode Architecture

### Communication and State Management

```mermaid
graph TB
    subgraph UserSpace["User Space (libhyperdbg)"]
        CLI["hyperdbg-cli"]
        LocalState["g_IsConnectedToHyperDbgLocally"]
        RemoteState["g_IsConnectedToRemoteDebugger"]
        SerialState["g_IsSerialConnectedToRemoteDebuggee"]
    end
    
    subgraph CommLayer["Communication Layer"]
        IOCTL["DeviceIoControl<br/>Local IOCTL"]
        TCP["TCP Socket<br/>Port 50000"]
        Serial["COM Port<br/>Serial/kdserial"]
        NamedPipe["Named Pipe<br/>Debugger Mode"]
    end
    
    subgraph KernelSpace["Kernel Space (hyperkd)"]
        KernelDbg["g_KernelDebuggerState"]
        UserDbg["g_UserDebuggerState"]
        DbgState["g_DbgState[CoreId]<br/>PROCESSOR_DEBUGGING_STATE"]
    end
    
    CLI --> LocalState
    CLI --> RemoteState
    CLI --> SerialState
    
    LocalState --> IOCTL
    RemoteState --> TCP
    SerialState --> Serial
    SerialState --> NamedPipe
    
    IOCTL --> KernelDbg
    TCP --> KernelDbg
    Serial --> KernelDbg
    NamedPipe --> KernelDbg
    
    KernelDbg --> DbgState
    UserDbg --> DbgState
```

**HyperDbg Mode State Variables and Communication Paths**

Sources: [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:19-38](), [hyperdbg/hyperkd/header/globals/Global.h:11-20]()

---

## Mode Selection and Initialization

### Mode Initialization Functions

```mermaid
graph LR
    subgraph LocalMode["Local Debugging"]
        ConnectLocal["ConnectLocalDebugger()"]
        LoadVMM["HyperDbgLoadVmmModule()"]
    end
    
    subgraph RemoteVMI["VMI Mode"]
        ConnectRemote["ConnectRemoteDebugger(ip, port)"]
        TCPConnect["RemoteConnectionConnect()"]
    end
    
    subgraph KernelDebug["Debugger Mode"]
        ConnectSerial["HyperDbgDebugRemoteDeviceUsingComPort()"]
        ConnectPipe["HyperDbgDebugRemoteDeviceUsingNamedPipe()"]
        InitKD["KdInitializeKernelDebugger()"]
    end
    
    subgraph UserDebug["User-Mode Debugging"]
        InitUD["UdInitializeUserDebugger()"]
        AttachProcess["UdAttachToProcess()"]
    end
    
    ConnectLocal --> LoadVMM
    LoadVMM --> InitKD
    LoadVMM --> InitUD
    
    ConnectRemote --> TCPConnect
    ConnectSerial --> InitKD
    ConnectPipe --> InitKD
    
    AttachProcess --> InitUD
```

**Mode Initialization Function Call Hierarchy**

Sources: [hyperdbg/libhyperdbg/code/export/export.cpp:238-277](), [hyperdbg/libhyperdbg/code/export/export.cpp:505-565](), [hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c:21-58](), [hyperdbg/hyperkd/code/debugger/user-level/Ud.c:20-81]()

---

## Mode-Specific Communication Protocols

### Protocol Implementation Details

| Mode | Protocol Handler | Buffer Size | Key Functions |
|------|-----------------|-------------|---------------|
| Local | IOCTL packets | `COMMUNICATION_BUFFER_SIZE` | `DeviceIoControl()` |
| VMI | TCP packets | `COMMUNICATION_BUFFER_SIZE` | `RemoteConnectionSendCommand()` |
| Debugger | KD Protocol | `MaxSerialPacketSize` (20 pages) | `KdSendPacketToDebuggee()` |
| User-Mode | Varies by parent mode | Same as parent | `UdDispatchUsermodeCommands()` |

Sources: [hyperdbg/include/SDK/headers/Constants.h:319-331](), [hyperdbg/include/SDK/headers/Constants.h:186-194]()

### Packet Flow in Different Modes

```mermaid
sequenceDiagram
    participant CLI as hyperdbg-cli
    participant Local as Local Mode<br/>(IOCTL)
    participant VMI as VMI Mode<br/>(TCP)
    participant KD as Debugger Mode<br/>(Serial)
    participant Kernel as hyperkd.sys
    
    Note over CLI,Kernel: Local Mode Flow
    CLI->>Local: Command
    Local->>Kernel: IOCTL_DEBUGGER_*
    Kernel-->>Local: Response (immediate)
    Local-->>CLI: Result
    
    Note over CLI,Kernel: VMI Mode Flow
    CLI->>VMI: Command packet
    VMI->>Kernel: TCP to remote machine
    Kernel-->>VMI: Response (async)
    VMI-->>CLI: Result
    
    Note over CLI,Kernel: Debugger Mode Flow
    CLI->>KD: Command packet
    KD->>Kernel: Serial/Named Pipe
    Note over Kernel: Debuggee paused
    Kernel-->>KD: Response (sync)
    KD-->>CLI: Result
```

**Packet Communication Flow Across Debugging Modes**

Sources: [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:172-228](), [hyperdbg/libhyperdbg/code/debugger/kernel-level/kd.cpp:48-147]()

---

## Kernel-Side Mode Management

### Debugger State Tracking

The kernel maintains separate state flags for different debugging modes:

```mermaid
graph TB
    subgraph KernelGlobals["Kernel Global Variables"]
        KernelState["g_KernelDebuggerState<br/>BOOLEAN"]
        UserState["g_UserDebuggerState<br/>BOOLEAN"]
        CoreState["g_DbgState[CoreCount]<br/>PROCESSOR_DEBUGGING_STATE*"]
    end
    
    subgraph CoreSpecific["Per-Core Debug State"]
        Regs["Guest Registers"]
        InstrHint["InstructionLengthHint"]
        NmiState["NmiState"]
        ThreadId["ThreadId"]
    end
    
    subgraph InitFunctions["Initialization Functions"]
        KdInit["KdInitializeKernelDebugger()"]
        UdInit["UdInitializeUserDebugger()"]
    end
    
    KdInit -->|Sets TRUE| KernelState
    UdInit -->|Sets TRUE| UserState
    
    KernelState --> CoreState
    UserState --> CoreState
    CoreState --> CoreSpecific
```

**Kernel-Side Debugging State Architecture**

Sources: [hyperdbg/hyperkd/header/globals/Global.h:11-20](), [hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c:21-58](), [hyperdbg/hyperkd/code/debugger/user-level/Ud.c:20-81]()

---

## Mode Configuration Flags

### Compile-Time Configuration

HyperDbg provides compile-time flags to enable or disable specific debugging modes:

| Flag | Purpose | Location |
|------|---------|----------|
| `ActivateUserModeDebugger` | Enable/disable user-mode debugging | `Configuration.h:75` |
| `ActivateHyperEvadeProject` | Enable transparency features | `Configuration.h:80` |
| `EnableInstantEventMechanism` | Enable instant event system | `Configuration.h:70` |

```mermaid
graph LR
    ConfigH["Configuration.h"]
    
    UserModeFlag["ActivateUserModeDebugger<br/>FALSE by default"]
    TranspFlag["ActivateHyperEvadeProject<br/>TRUE by default"]
    InstantFlag["EnableInstantEventMechanism<br/>TRUE by default"]
    
    UdInit["UdInitializeUserDebugger()"]
    TranspMode["Transparent Mode"]
    InstantEvents["Instant Events"]
    
    ConfigH --> UserModeFlag
    ConfigH --> TranspFlag
    ConfigH --> InstantFlag
    
    UserModeFlag -.->|Conditional Compile| UdInit
    TranspFlag -.->|Conditional Compile| TranspMode
    InstantFlag -.->|Conditional Compile| InstantEvents
```

**Compile-Time Mode Configuration**

Sources: [hyperdbg/include/config/Configuration.h:73-81]()

---

## Mode Switching and Compatibility

### Mode Compatibility Matrix

Not all modes can be active simultaneously. The following table shows compatibility:

| Current Mode | Can Enable Local | Can Enable VMI | Can Enable Debugger | Can Enable User-Mode |
|--------------|------------------|----------------|---------------------|----------------------|
| **None** | ✓ | ✓ | ✓ | ✗ (requires parent) |
| **Local** | N/A | ✗ | ✗ | ✓ |
| **VMI** | ✗ | N/A | ✗ | ✓ |
| **Debugger** | ✗ | ✗ | N/A | ✓ |
| **User-Mode** | ✓ (with parent) | ✓ (with parent) | ✓ (with parent) | N/A |

**Note:** User-mode debugging always operates in conjunction with one of the other three modes as its "parent" mode.

Sources: [hyperdbg/hyperkd/code/debugger/user-level/Ud.c:20-81](), [hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c:21-58]()

---

## Mode Detection in Code

### Runtime Mode Detection

Code can detect the active debugging mode by checking global state variables:

```mermaid
graph TB
    CheckMode["Runtime Mode Detection"]
    
    LocalCheck{"g_IsConnectedToHyperDbgLocally"}
    RemoteCheck{"g_IsConnectedToRemoteDebugger"}
    SerialCheck{"g_IsSerialConnectedToRemoteDebuggee"}
    
    KernelCheck{"g_KernelDebuggerState"}
    UserCheck{"g_UserDebuggerState"}
    
    CheckMode --> LocalCheck
    CheckMode --> RemoteCheck
    CheckMode --> SerialCheck
    
    LocalCheck -->|TRUE| LocalMode["Local Debugging Active"]
    RemoteCheck -->|TRUE| VMIMode["VMI Mode Active"]
    SerialCheck -->|TRUE| DebuggerMode["Debugger Mode Active"]
    
    DebuggerMode --> KernelCheck
    KernelCheck -->|TRUE| KernelDbg["Kernel Debugger Active"]
    
    LocalMode --> UserCheck
    VMIMode --> UserCheck
    DebuggerMode --> UserCheck
    UserCheck -->|TRUE| UserDbg["User Debugger Active"]
```

**Runtime Mode Detection Logic**

Sources: [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:98-163](), [hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c:99-110]()

### Mode-Dependent Message Routing

The message handling system routes output differently based on the active mode:

```mermaid
graph TB
    ShowMsg["ShowMessages()"]
    
    CheckRemote{"g_IsConnectedToRemoteDebugger"}
    CheckSerial{"g_IsSerialConnectedToRemoteDebugger"}
    CheckLog{"g_LogOpened"}
    CheckHandler{"g_MessageHandler != NULL"}
    
    TCPSend["RemoteConnectionSendResultsToHost()"]
    SerialSend["KdSendUsermodePrints()"]
    LogSave["LogopenSaveToFile()"]
    HandlerCall["MessageHandler callback"]
    PrintfOut["vprintf()"]
    
    ShowMsg --> CheckRemote
    ShowMsg --> CheckSerial
    ShowMsg --> CheckLog
    ShowMsg --> CheckHandler
    
    CheckRemote -->|TRUE| TCPSend
    CheckSerial -->|TRUE| SerialSend
    CheckLog -->|TRUE| LogSave
    CheckHandler -->|TRUE| HandlerCall
    CheckRemote -->|FALSE| PrintfOut
    CheckSerial -->|FALSE| PrintfOut
```

**Message Routing Based on Active Mode**

Sources: [hyperdbg/libhyperdbg/code/app/libhyperdbg.cpp:98-163]()

---

## Mode Initialization Sequence

### Complete Initialization Flow

The following diagram shows the complete initialization sequence when connecting in different modes:

```mermaid
sequenceDiagram
    participant User as User Application
    participant SDK as libhyperdbg
    participant Driver as hyperkd.sys
    participant VMM as hyperhv.dll
    
    Note over User,VMM: Local Mode Initialization
    User->>SDK: hyperdbg_u_connect_local_debugger()
    SDK->>SDK: Set g_IsConnectedToHyperDbgLocally
    SDK->>Driver: Load VMM via IOCTL
    Driver->>VMM: HvLoadVmm()
    VMM->>Driver: VMM initialized
    Driver->>Driver: KdInitializeKernelDebugger()
    Driver-->>SDK: Success
    
    Note over User,VMM: VMI Mode Initialization
    User->>SDK: hyperdbg_u_connect_remote_debugger(ip, port)
    SDK->>SDK: RemoteConnectionConnect()
    SDK->>SDK: Set g_IsConnectedToRemoteDebugger
    SDK-->>User: Connection established
    
    Note over User,VMM: Debugger Mode Initialization
    User->>SDK: hyperdbg_u_connect_remote_debugger_using_com_port()
    SDK->>SDK: HyperDbgDebugRemoteDeviceUsingComPort()
    SDK->>SDK: Set g_IsSerialConnectedToRemoteDebuggee
    SDK->>Driver: KdSendPacketToDebuggee()
    Driver->>Driver: KdInitializeKernelDebugger()
    Driver-->>SDK: Handshake complete
    
    Note over User,VMM: User-Mode Debugging Initialization
    User->>SDK: hyperdbg_u_start_process(path)
    SDK->>SDK: UdAttachToProcess()
    SDK->>Driver: IOCTL_DEBUGGER_ATTACH_DETACH_USER_MODE_PROCESS
    Driver->>Driver: UdInitializeUserDebugger()
    Driver->>Driver: ConfigureInitializeExecTrapOnAllProcessors()
    Driver-->>SDK: Process attached
```

**Complete Mode Initialization Sequence Diagram**

Sources: [hyperdbg/libhyperdbg/code/export/export.cpp:238-277](), [hyperdbg/libhyperdbg/code/export/export.cpp:505-565](), [hyperdbg/libhyperdbg/code/debugger/user-level/ud.cpp:370-497](), [hyperdbg/hyperkd/code/debugger/kernel-level/Kd.c:21-58](), [hyperdbg/hyperkd/code/debugger/user-level/Ud.c:20-81]()

---

## Summary

HyperDbg's four debugging modes provide flexibility for different debugging scenarios:

1. **Local Debugging** ([3.1](#3.1)) - Direct IOCTL communication for single-machine debugging
2. **VMI Mode** ([3.2](#3.2)) - TCP-based remote debugging with the guest continuing execution
3. **Debugger Mode** ([3.3](#3.3)) - Serial/named pipe debugging with full breakpoint support and paused execution
4. **User-Mode Debugging** ([3.4](#3.4)) - Process-level debugging that operates on top of any parent mode

Each mode is tracked by specific global state variables and uses distinct communication mechanisms. User-mode debugging can be combined with any of the three primary modes to provide process-level debugging capabilities.

Sources: [README.md:11-49](), [CHANGELOG.md:7-153](), [hyperdbg/libhyperdbg/code/export/export.cpp:1-831]()

---

