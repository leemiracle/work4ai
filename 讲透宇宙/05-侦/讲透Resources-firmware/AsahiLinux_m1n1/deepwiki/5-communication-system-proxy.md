<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 5 Communication System (Proxy) · fetched 2026-11-16 -->

# Communication System (Proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/hv_vuart.c](src/hv_vuart.c)
- [src/iodev.c](src/iodev.c)
- [src/iodev.h](src/iodev.h)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/uartproxy.c](src/uartproxy.c)
- [src/uartproxy.h](src/uartproxy.h)
- [src/usb.c](src/usb.c)
- [src/usb.h](src/usb.h)
- [src/usb_dwc3.c](src/usb_dwc3.c)
- [src/usb_dwc3.h](src/usb_dwc3.h)
- [src/usb_types.h](src/usb_types.h)

</details>



The Proxy system provides the primary communication interface between a host computer and an Apple Silicon device running m1n1. This remote procedure call (RPC) mechanism enables memory access, code execution, hardware control, and system debugging from an external machine over UART or USB.

The Proxy system consists of:
- A binary protocol transported over serial/USB connections [src/uartproxy.c:54-59]()
- A C-based server implementation (`proxy_process()`) running on the device [src/proxy.c:34-35]()
- A Python client library (`UartInterface` and `M1N1Proxy`) running on the host [proxyclient/m1n1/proxy.py:113]()

This page provides an overview of the system architecture. For detailed protocol specifications and server implementation, see page [Proxy Protocol and Core Implementation](#5.1). For Python client usage and high-level utilities, see page [Python Client Tools (ProxyUtils)](#5.2).

## System Architecture

The Proxy system operates as a three-layer architecture connecting the host Python environment to device hardware:

**Communication Flow Diagram**
```mermaid
graph TB
    subgraph "Host Computer [proxyclient/m1n1/]"
        Scripts["Python Scripts<br/>Debugging/Testing"]
        ProxyUtils["ProxyUtils.py<br/>High-level API"]
        M1N1Proxy["proxy.py:M1N1Proxy<br/>RPC Interface"]
        UartInterface["proxy.py:UartInterface<br/>Transport Layer"]
    end
    
    subgraph "Physical Connection"
        Serial["Serial Port<br/>/dev/ttyACM0, /dev/cu.usbmodem"]
        USB["USB Virtual UART<br/>DWC3 Controller"]
    end
    
    subgraph "Device [src/]"
        UART["uart.c<br/>Physical UART Driver"]
        UartProxy["uartproxy.c:uartproxy_run()<br/>Main Loop"]
        ProxyProcess["proxy.c:proxy_process()<br/>Opcode Dispatcher"]
        Hardware["Hardware Subsystems<br/>MMIO, CPU, Memory"]
    end
    
    Scripts --> ProxyUtils
    ProxyUtils --> M1N1Proxy
    M1N1Proxy --> UartInterface
    UartInterface --> Serial
    UartInterface --> USB
    Serial --> UART
    USB --> UART
    UART --> UartProxy
    UartProxy --> ProxyProcess
    ProxyProcess --> Hardware
```

Sources: [proxyclient/m1n1/proxy.py:113-426](), [src/proxy.c:34-620](), [src/uartproxy.c:125-220]()

## Core Capabilities

The Proxy system provides the following categories of operations defined in `ProxyOp` [src/proxy.h:8-178]():

| Category | Opcode Range | Key Operations | Purpose |
|----------|--------------|----------------|---------|
| System Control | 0x000-0x0FF | `P_CALL`, `P_EXIT`, `P_REBOOT` | Basic control and execution |
| Register Access | 0x100-0x1FF | `P_READ*/WRITE*` (8/16/32/64-bit) | Direct hardware register access |
| Memory Operations | 0x200-0x2FF | `P_MEMCPY*`, `P_MEMSET*` | Bulk memory transfer |
| Cache/MMU | 0x300-0x3FF | `P_IC_*`, `P_DC_*`, `P_MMU_*` | Cache control and address translation |
| Decompression | 0x400-0x4FF | `P_XZDEC`, `P_GZDEC` | Compressed data handling |
| SMP Control | 0x500-0x5FF | `P_SMP_START_SECONDARIES`, `P_SMP_CALL` | Multi-core CPU management |
| Memory Management | 0x600-0x6FF | `P_MALLOC`, `P_FREE`, `P_HEAPBLOCK_ALLOC` | Dynamic allocation on device |
| Kernel Boot | 0x700-0x7FF | `P_KBOOT_BOOT`, `P_KBOOT_PREPARE_DT` | Linux/macOS kernel loading |
| Hypervisor | 0xC00-0xCFF | `P_HV_INIT`, `P_HV_START`, `P_HV_MAP` | Guest VM management |
| Framebuffer | 0xD00-0xDFF | `P_FB_INIT`, `P_FB_BLIT`, `P_FB_CLEAR` | Graphics output |

Sources: [src/proxy.h:8-177](), [src/proxy.c:41-615]()

## Request-Response Protocol

The Proxy protocol follows a synchronous request-response model:

**Protocol Structure**
```mermaid
sequenceDiagram
    participant Host as "Host (Python)"
    participant UART as "UartInterface"
    participant Device as "Device (C)"
    participant Handler as "proxy_process()"
    
    Host->>UART: Call proxy method (e.g., read32())
    UART->>UART: Build ProxyRequest packet
    UART->>Device: Send REQ_PROXY command
    Device->>Handler: Dispatch to proxy_process()
    Handler->>Handler: Execute operation
    Handler->>Device: Build ProxyReply
    Device->>UART: Send reply with status
    UART->>UART: Validate checksum
    UART->>Host: Return result or raise exception
```

Each proxy operation consists of:
1. **ProxyRequest** structure with opcode and up to 6 arguments [src/proxy.h:183-186]()
2. Command dispatch in `proxy_process()` switch statement [src/proxy.c:41]()
3. **ProxyReply** structure with status and return value [src/proxy.h:188-192]()

For detailed protocol specifications, see page [Proxy Protocol and Core Implementation](#5.1).

Sources: [proxyclient/m1n1/proxy.py:369-378](), [src/proxy.c:34-620](), [src/proxy.h:182-191]()

## Transport Mechanisms

The Proxy system supports multiple physical transport mechanisms abstracted via `iodev` [src/iodev.c:26-32]():

**Transport Options**
```mermaid
graph LR
    subgraph "Host Side"
        PyInterface["UartInterface<br/>proxyclient/m1n1/proxy.py"]
    end
    
    subgraph "Physical Layer"
        UART["Hardware UART<br/>/dev/ttyACM0"]
        VUART["USB Virtual UART<br/>usb_dwc3.c"]
    end
    
    subgraph "Device Side"
        UARTDrv["uart.c<br/>Physical UART Driver"]
        IODev["iodev.c<br/>I/O Device Abstraction"]
        UARTProxy["uartproxy.c<br/>uartproxy_run()"]
    end
    
    PyInterface -->|"Serial Protocol"| UART
    PyInterface -->|"USB Protocol"| VUART
    UART --> UARTDrv
    VUART --> IODev
    UARTDrv --> UARTProxy
    IODev --> UARTProxy
```

The system automatically handles:
- Baud rate negotiation via `P_SET_BAUD` command [src/proxy.c:60-70]()
- Device discovery via `REQ_BOOT` startup notifications [src/uartproxy.c:136-141]()
- TTY passthrough for console output [proxyclient/m1n1/proxy.py:224-251]()
- Feature negotiation such as disabling data checksums [src/uartproxy.c:204-213]()
- USB DWC3 controller initialization for high-speed proxy communication [src/usb_dwc3.c:172]()

Sources: [proxyclient/m1n1/proxy.py:134-167](), [src/proxy.c:60-70](), [src/iodev.c:26-32](), [src/usb_dwc3.c:96-136]()

## Exception Handling

The Proxy system includes sophisticated exception handling to safely access potentially invalid hardware:

**Exception Guard Mechanism**
```mermaid
graph TB
    ProxyReq["proxy_process()<br/>Receives Request"]
    SaveGuard["Save exc_guard state"]
    SetGuard["Set operation-specific<br/>guard mode"]
    Execute["Execute operation<br/>(may fault)"]
    Restore["Restore exc_guard"]
    Reply["Send reply"]
    
    ProxyReq --> SaveGuard
    SaveGuard --> SetGuard
    SetGuard --> Execute
    Execute --> Restore
    Restore --> Reply
    
    Execute -.->|"Hardware Fault"| ExcHandler["Exception Handler<br/>exception.c"]
    ExcHandler -.->|"GUARD_MARK"| MarkFault["Increment exc_count<br/>Continue"]
    ExcHandler -.->|"GUARD_RETURN"| ReturnEarly["Return to caller<br/>early"]
    ExcHandler -.->|"GUARD_SKIP"| SkipOp["Skip operation<br/>Continue"]
    
    MarkFault -.-> Restore
    ReturnEarly -.-> Restore
    SkipOp -.-> Restore
```

The guard modes allow safe probing of hardware:
- `GUARD_SKIP`: Silently skip faulting operations (e.g., in `P_WRITE64`) [src/proxy.c:128-129]()
- `GUARD_MARK`: Count exceptions but continue (e.g., in `P_READ64`) [src/proxy.c:145-146]()
- `GUARD_RETURN`: Early return on exception [src/uartproxy.c:225-227]()

Sources: [src/proxy.c:36-38](), [src/proxy.c:75-82](), [src/proxy.c:127-227](), [proxyclient/m1n1/proxy.py:462-467]()

## Command Dispatch Architecture

The device-side implementation uses a centralized dispatcher:

**proxy_process() Dispatch Flow**
```mermaid
graph TD
    Entry["proxy_process(request, reply)"]
    SaveGuard["Save current exc_guard"]
    InitReply["Initialize reply structure"]
    Switch["Switch on request->opcode"]
    
    Entry --> SaveGuard
    SaveGuard --> InitReply
    InitReply --> Switch
    
    Switch -->|"0x000-0x0FF"| System["System Operations<br/>P_CALL, P_EXIT, etc."]
    Switch -->|"0x100-0x1FF"| Register["Register Access<br/>P_READ*, P_WRITE*"]
    Switch -->|"0x200-0x2FF"| Memory["Memory Operations<br/>P_MEMCPY*, P_MEMSET*"]
    Switch -->|"0x300-0x3FF"| Cache["Cache/MMU Control<br/>P_IC_*, P_DC_*, P_MMU_*"]
    Switch -->|"0x500-0x5FF"| SMP["SMP Control<br/>P_SMP_*"]
    Switch -->|"0xC00-0xCFF"| HV["Hypervisor<br/>P_HV_*"]
    Switch -->|"Other"| More["Device Control<br/>Display, DART, etc."]
    
    System --> RestoreGuard["Restore exc_guard"]
    Register --> RestoreGuard
    Memory --> RestoreGuard
    Cache --> RestoreGuard
    SMP --> RestoreGuard
    HV --> RestoreGuard
    More --> RestoreGuard
    
    RestoreGuard --> Return["Return status"]
```

Each case in the switch statement sets appropriate `exc_guard` modes, calls subsystem functions, and stores results in the reply structure.

Sources: [src/proxy.c:34-620]()

## Integration with Other Subsystems

The Proxy system integrates with many other m1n1 subsystems to provide host-side control:

```mermaid
flowchart TB
    Proxy["Proxy System\nRPC Interface"]
    
    Proxy --> HV["Hypervisor\nhv.c"]
    Proxy --> MMU["Memory Management\nmemory.c"]
    Proxy --> SMP["CPU Management\nsmp.c"]
    Proxy --> FB["Framebuffer\nfb.c"]
    Proxy --> DISP["Display Control\ndisplay.c"]
    Proxy --> DART["DART\ndart.c"]
    Proxy --> KBOOT["Kernel Boot\nkboot.c"]
    Proxy --> PMGR["Power Management\npmgr.c"]
    Proxy --> USB["USB Subsystem\nusb.c"]
```

The system provides the foundational communication layer that enables higher-level functionality such as the hypervisor tracing system [src/hv_exc.c:45-73](), kernel booting, and hardware debugging features.

Sources: [src/proxy.c:3-29](), [src/proxy.h:8-176](), [src/hv_exc.c:73]()

---

