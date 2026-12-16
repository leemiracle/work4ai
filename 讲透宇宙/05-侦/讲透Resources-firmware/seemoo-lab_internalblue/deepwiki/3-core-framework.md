<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 3 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/__init__.py](internalblue/__init__.py)
- [internalblue/adbcore.py](internalblue/adbcore.py)
- [internalblue/cli.py](internalblue/cli.py)
- [internalblue/core.py](internalblue/core.py)
- [internalblue/fw/__init__.py](internalblue/fw/__init__.py)
- [internalblue/fw/fw_0x220e.py](internalblue/fw/fw_0x220e.py)
- [internalblue/fw/fw_0x4109.py](internalblue/fw/fw_0x4109.py)
- [internalblue/fw/fw_0x411a.py](internalblue/fw/fw_0x411a.py)
- [internalblue/fw/fw_0x4196.py](internalblue/fw/fw_0x4196.py)
- [internalblue/fw/fw_0x420e_iphone.py](internalblue/fw/fw_0x420e_iphone.py)
- [internalblue/fw/fw_0x422a.py](internalblue/fw/fw_0x422a.py)
- [internalblue/fw/fw_0x6103.py](internalblue/fw/fw_0x6103.py)
- [internalblue/fw/fw_0x6109.py](internalblue/fw/fw_0x6109.py)
- [internalblue/fw/fw_0x617e.py](internalblue/fw/fw_0x617e.py)
- [internalblue/fw/fw_default.py](internalblue/fw/fw_default.py)
- [internalblue/hci.py](internalblue/hci.py)
- [internalblue/utils/__init__.py](internalblue/utils/__init__.py)

</details>



The Core Framework provides the foundational architecture and abstract interface for InternalBlue's Bluetooth experimentation and security research capabilities. This document covers the central `InternalBlue` class, its threading model, communication system, and integration points with firmware management and platform-specific implementations.

For platform-specific core implementations, see [Platform Cores](#3.2). For detailed HCI packet handling and communication protocols, see [HCI Communication](#3.3).

## Architecture Overview

The Core Framework is built around an abstract base class that defines the common interface and behavior for all InternalBlue implementations, regardless of the target platform or connection method.

### Core Framework Components

```mermaid
graph TB
    subgraph "Core Framework (core.py)"
        CORE["InternalBlue\n(Abstract Base Class)"]
        RECV["recvThread\n(_recvThreadFunc)"]
        SEND["sendThread\n(_sendThreadFunc)"]
        SENDQ["sendQueue\n(Queue[Task])"]
        CALLBACKS["registeredHciCallbacks\n(List[Callable])"]
        RECVQS["registeredHciRecvQueues\n(List[Tuple[Queue, FilterFunction]])"]
    end
    
    subgraph "Platform Implementations"
        ADB["ADBCore"]
        MACOS["macOSCore"] 
        IOS["iOSCore"]
        HCI["HCICore"]
    end
    
    subgraph "Communication Layer"
        SNOOP["s_snoop\n(HCI Snoop Socket)"]
        INJECT["s_inject\n(HCI Inject Socket)"]
    end
    
    subgraph "Firmware System"
        FW["fw\n(FirmwareDefinition)"]
        FWMGR["Firmware\n(fw.py)"]
    end
    
    subgraph "User Interface"
        CLI["InternalBlueCLI\n(cli.py)"]
    end
    
    CORE --> ADB
    CORE --> MACOS
    CORE --> IOS
    CORE --> HCI
    
    RECV --> CALLBACKS
    RECV --> RECVQS
    SEND --> SENDQ
    
    ADB --> SNOOP
    ADB --> INJECT
    
    CORE --> FW
    FW --> FWMGR
    
    CLI --> CORE
```

Sources: [internalblue/core.py:88-212](), [internalblue/cli.py:124-258](), [internalblue/adbcore.py:25-48]()

### Threading Architecture

```mermaid
graph LR
    subgraph "Main Thread"
        MAIN["Main Application\n(CLI/Scripts)"]
        CORE["InternalBlue Core"]
    end
    
    subgraph "Send Thread"
        SENDTH["_sendThreadFunc"]
        SENDQ["sendQueue\nQueue[Task]"]
    end
    
    subgraph "Receive Thread" 
        RECVTH["_recvThreadFunc"]
        PARSER["HCI Packet Parser"]
    end
    
    subgraph "Communication"
        SINJECT["s_inject Socket"]
        SSNOOP["s_snoop Socket"]
    end
    
    MAIN --> CORE
    CORE --> SENDQ
    SENDTH --> SENDQ
    SENDTH --> SINJECT
    
    SSNOOP --> RECVTH
    RECVTH --> PARSER
    PARSER --> CORE
    
    SENDTH -.->|"Response Handling"| RECVTH
```

Sources: [internalblue/core.py:160-166](), [internalblue/core.py:283-411](), [internalblue/core.py:278-281]()

## InternalBlue Base Class

The `InternalBlue` class serves as the abstract foundation for all platform-specific implementations, defining the core interface and common functionality.

### Class Structure and Initialization

| Component | Type | Purpose |
|-----------|------|---------|
| `fw` | `FirmwareDefinition` | Chip-specific firmware configuration |
| `sendQueue` | `Queue[Task]` | Command/packet transmission queue |
| `recvThread` | `Thread` | HCI packet reception thread |
| `sendThread` | `Thread` | HCI packet transmission thread | 
| `registeredHciCallbacks` | `List[Callable]` | Event callback functions |
| `registeredHciRecvQueues` | `List[Tuple[Queue, FilterFunction]]` | Filtered packet queues |
| `s_inject` | `socket.socket` | HCI command injection socket |
| `s_snoop` | `socket.socket` | HCI packet snoop socket |

Sources: [internalblue/core.py:107-212]()

### Key Methods and Interfaces

```mermaid
graph TB
    subgraph "Connection Management"
        CONNECT["connect()"]
        SHUTDOWN["shutdown()"]
        LOCALCONN["local_connect()\n(Abstract)"]
    end
    
    subgraph "Communication Interface"
        SENDHCI["sendHciCommand()"]
        REGHCI["registerHciCallback()"]
        REGQUEUE["registerHciRecvQueue()"]
    end
    
    subgraph "Memory Operations"
        READMEM["readMem()"]
        WRITEMEM["writeMem()"]
        READMEMALIGN["readMemAligned()"]
    end
    
    subgraph "Firmware Interface" 
        INITFW["initialize_fimware()"]
        PATCHROM["patchRom()"]
        LAUNCHRAM["launchRam()"]
    end
    
    subgraph "Debugging Tools"
        ADDTP["addTracepoint()"]
        DELETETP["deleteTracepoint()"]
        ENABLEDIAG["enableBroadcomDiagnosticLogging()"]
    end
    
    CONNECT --> LOCALCONN
    CONNECT --> INITFW
    
    SENDHCI --> SENDQUEUE["sendQueue"]
    REGHCI --> CALLBACKS["registeredHciCallbacks"]
    REGQUEUE --> RECVQUEUES["registeredHciRecvQueues"]
```

Sources: [internalblue/core.py:665-705](), [internalblue/core.py:852-876](), [internalblue/core.py:786-850]()

## Threading and Communication Model

### Send Thread Operation

The send thread processes outgoing HCI commands and handles response correlation through a task-based system.

```mermaid
sequenceDiagram
    participant User
    participant Core as "InternalBlue Core"
    participant SendQ as "sendQueue"
    participant SendTh as "_sendThreadFunc"
    participant Socket as "s_inject"
    participant RecvTh as "_recvThreadFunc"
    
    User->>Core: sendHciCommand(opcode, data)
    Core->>SendQ: put(Task(h4type, data, queue, filter))
    SendTh->>SendQ: get(Task)
    SendTh->>Socket: send(packet)
    
    alt Response Expected
        SendTh->>Core: registerHciRecvQueue(response_queue, filter)
        RecvTh->>Core: packet received
        Core->>SendTh: put(response) via response_queue
        SendTh->>User: return response
    end
```

Sources: [internalblue/core.py:283-411](), [internalblue/core.py:852-909]()

### Receive Thread and Callback System

The receive thread processes incoming HCI packets and distributes them to registered callbacks and queues based on filter functions.

| Component | Purpose | Filter Capability |
|-----------|---------|-------------------|
| `registeredHciCallbacks` | Direct function callbacks | No filtering |
| `registeredHciRecvQueues` | Queue-based delivery | Optional `FilterFunction` |
| Response correlation | Command-response matching | Opcode-based filtering |

Sources: [internalblue/core.py:178-191](), [internalblue/core.py:817-850]()

## Firmware Integration

The Core Framework integrates with the firmware management system to provide chip-specific functionality and memory layouts.

### Firmware Initialization Flow

```mermaid
graph TD
    CONNECT["connect()"] --> INITFW["initialize_fimware()"]
    INITFW --> READVER["sendHciCommand(Read_Local_Version_Information)"]
    READVER --> CHECKVENDOR["Check Vendor ID\n(0x000F=Broadcom, 0x0131=Cypress)"]
    CHECKVENDOR --> GETSUBVER["Extract LMP Subversion"]
    GETSUBVER --> LOADFW["Firmware(subversion, iOS).firmware"]
    LOADFW --> ENABLEDIAG["enableBroadcomDiagnosticLogging()"]
    ENABLEDIAG --> READY["Framework Ready"]
```

Sources: [internalblue/core.py:711-751]()

### Memory Operations Interface

The framework provides standardized memory access methods that are implemented by platform-specific cores:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `readMem(address, length)` | Standard memory read | Platform-specific via VSC commands |
| `writeMem(address, data)` | Standard memory write | Platform-specific via VSC commands |
| `readMemAligned(address, length)` | 4-byte aligned reads | Assembly snippet injection |
| `patchRom(address, data)` | Runtime code patching | Patchram system |

Sources: [internalblue/core.py:1055-1200](), [internalblue/core.py:1310-1400]()

## Tracepoint and Debugging System

The Core Framework includes an advanced tracepoint system for runtime debugging and analysis.

### Tracepoint Architecture

```mermaid
graph TB
    subgraph "Tracepoint Management"
        ADDTP["addTracepoint(address)"]
        TPLIST["tracepoints\n[(address, hook_address)]"]
        TPASM["Tracepoint ASM\n(TRACEPOINT_HOOK_ASM)"]
    end
    
    subgraph "Runtime Execution"
        ORIGINAL["Original Code Address"]
        HOOK["Hook Code\n(Stage 1)"]
        BODY["Tracepoint Body\n(Stage 2)"]
    end
    
    subgraph "Data Collection"
        REGISTERS["Register Capture"]
        RAMDUMP["RAM Dump"]
        HCIEVENT["HCI Event Transmission"]
    end
    
    ADDTP --> TPLIST
    ADDTP --> TPASM
    TPASM --> HOOK
    ORIGINAL -.->|"Branch Patch"| HOOK
    HOOK --> BODY
    BODY --> REGISTERS
    BODY --> RAMDUMP
    BODY --> HCIEVENT
```

Sources: [internalblue/core.py:501-623](), [internalblue/core.py:413-500]()

## Platform Integration Points

The Core Framework defines abstract methods that platform-specific implementations must provide:

### Abstract Methods

| Method | Purpose | Platform Examples |
|--------|---------|-------------------|
| `device_list()` | Enumerate available devices | ADB devices, HCI interfaces, iOS devices |
| `local_connect()` | Establish platform connection | ADB port forwarding, HCI sockets, iOS usbmux |
| `_recvThreadFunc()` | Platform-specific packet reception | Btsnoop parsing, HCI socket reads |

Sources: [internalblue/core.py:661-663](), [internalblue/core.py:707-709](), [internalblue/core.py:278-281]()

### Connection State Management

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: connect()
    Connecting --> Connected: local_connect() && initialize_fimware()
    Connecting --> Disconnected: Connection Failed
    Connected --> Disconnected: shutdown()
    Connected --> Connected: Normal Operation
    
    state Connected {
        [*] --> ThreadsStarted
        ThreadsStarted --> FirmwareInitialized
        FirmwareInitialized --> Ready
    }
```

Sources: [internalblue/core.py:665-705](), [internalblue/core.py:753-784]()

The Core Framework provides a robust, extensible foundation that abstracts platform differences while maintaining the full power of the underlying Bluetooth stack for security research and experimentation.

---

