<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 8 Graphics (AGX) Subsystem · fetched 2026-11-16 -->

# Graphics (AGX) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/agx/__init__.py](proxyclient/m1n1/agx/__init__.py)
- [proxyclient/m1n1/agx/channels.py](proxyclient/m1n1/agx/channels.py)
- [proxyclient/m1n1/agx/event.py](proxyclient/m1n1/agx/event.py)
- [proxyclient/m1n1/agx/initdata.py](proxyclient/m1n1/agx/initdata.py)
- [proxyclient/m1n1/agx/render.py](proxyclient/m1n1/agx/render.py)
- [proxyclient/m1n1/fw/agx/channels.py](proxyclient/m1n1/fw/agx/channels.py)
- [proxyclient/m1n1/fw/agx/cmdqueue.py](proxyclient/m1n1/fw/agx/cmdqueue.py)
- [proxyclient/m1n1/fw/agx/initdata.py](proxyclient/m1n1/fw/agx/initdata.py)
- [proxyclient/m1n1/fw/agx/microsequence.py](proxyclient/m1n1/fw/agx/microsequence.py)
- [proxyclient/m1n1/hw/agx.py](proxyclient/m1n1/hw/agx.py)

</details>



## Purpose and Scope

This document provides an overview of the Apple Graphics (AGX) subsystem within m1n1, which enables GPU management, command submission, and debugging for Apple Silicon GPUs. The AGX subsystem is primarily implemented in Python and provides facilities for GPU initialization, memory management, command queue submission, and hardware monitoring.

For specific aspects of the GPU subsystem, see:
- GPU power management and ASC communication: [AGX GPU Management and Initialization](#8.1)
- Detailed message structures and ring buffers: [GPU Communication Channels](#8.2)
- Virtual memory and page tables: [GPU Memory and Address Translation (UAT)](#8.3)
- Command buffer construction and pipelines: [GPU Command Submission and Rendering](#8.4)
- Performance monitoring and structure decoding: [GPU Tracing and Analysis](#8.5)
- Display controller and logo display: [Display Controller and Framebuffer](#8.6)

## Architecture Overview

The AGX subsystem manages Apple's proprietary GPU through a multi-layered architecture that includes firmware communication via ASC (Apple System Controller), virtual memory management via UAT (Unified Address Translation), and a channel-based command submission system.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python GPU Framework"
        AGX["AGX Class<br/>m1n1/agx/__init__.py"]
        Channels["Channel System<br/>AGXChannels"]
        UAT["UAT<br/>GPU Virtual Memory"]
        ASC["AGXASC<br/>ASC Communication"]
    end
    
    subgraph "Memory Management"
        Allocators["GPUAllocator<br/>kobj, cmdbuf, kshared"]
        Objects["GPUObject<br/>Memory Tracking"]
        PageTables["4-level Page Tables"]
    end
    
    subgraph "Command & Control"
        TXChannels["TX Channels<br/>GPUCmdQueueChannel, GPUDeviceControlChannel"]
        RXChannels["RX Channels<br/>GPUEventChannel, GPULogChannel, GPUStatsChannel"]
        EventMgr["GPUEventManager"]
    end
    
    subgraph "Firmware/Hardware"
        AGXFW["GPU Firmware (RTKit)"]
        SGXRegs["SGX Hardware Registers<br/>SGXRegs / SGXRegsT602X"]
    end
    
    AGX --> Channels
    AGX --> UAT
    AGX --> ASC
    AGX --> EventMgr
    
    Channels --> TXChannels
    Channels --> RXChannels
    
    UAT --> Allocators
    Allocators --> Objects
    UAT --> PageTables
    
    ASC --> AGXFW
    TXChannels --> AGXFW
    AGXFW --> RXChannels
    AGXFW --> SGXRegs
```

Sources: [proxyclient/m1n1/agx/__init__.py:22-108](), [proxyclient/m1n1/fw/agx/channels.py:16-175](), [proxyclient/m1n1/agx/channels.py:7-180]()

## Core Components

### AGX Management Class

The `AGX` class serves as the central orchestrator for all GPU operations. It handles hardware detection via the Apple Device Tree (ADT) and initializes the required memory regions.

| Component | Purpose | Key Attributes / Methods |
|-----------|---------|----------------|
| Initialization | GPU power-on, firmware boot, channel setup | `poke_sgx()`, `init_channels()` |
| Memory Management | Virtual address space allocation | `kobj`, `cmdbuf`, `kshared`, `uat` |
| Communication | ASC message handling, channel polling | `asc`, `ch`, `poll_objects()` |
| Event Management | Event allocation and notification | `event_mgr` |
| Error Handling | Fault detection and recovery | `find_object()`, `faulted()` |

Sources: [proxyclient/m1n1/agx/__init__.py:22-108](), [proxyclient/m1n1/agx/__init__.py:109-137]()

### Communication Channels

The GPU uses a channel-based architecture with separate ring buffers for bidirectional communication. TX channels send commands to the GPU, while RX channels receive events and logs.

```mermaid
graph LR
    subgraph "TX Channels (CPU to GPU)"
        TA_Queue["TA_0..3<br/>RunCmdQueueMsg"]
        3D_Queue["3D_0..3<br/>RunCmdQueueMsg"]
        CL_Queue["CL_0..3<br/>RunCmdQueueMsg"]
        DevCtrl["DevCtrl<br/>DeviceControlMsg"]
        FWCtl["FWCtl<br/>FWCtlMsg"]
    end
    
    subgraph "RX Channels (GPU to CPU)"
        Event["Event<br/>EventMsg"]
        FWLog["FWLog[0..5]<br/>FWLogMsg"]
        KTrace["KTrace<br/>KTraceMsg"]
        Stats["Stats<br/>StatsMsg"]
    end
    
    TA_Queue --> GPUFirmware["GPU Firmware"]
    3D_Queue --> GPUFirmware
    CL_Queue --> GPUFirmware
    DevCtrl --> GPUFirmware
    FWCtl --> GPUFirmware
    
    GPUFirmware --> Event
    GPUFirmware --> FWLog
    GPUFirmware --> KTrace
    GPUFirmware --> Stats
```

**Channel Types:**

| Channel Name | Direction | Message Type | Purpose |
|--------------|-----------|--------------|---------|
| TA_0..3 | TX | `RunCmdQueueMsg` | Tiling Accelerator command submission |
| 3D_0..3 | TX | `RunCmdQueueMsg` | 3D rendering command submission |
| CL_0..3 | TX | `RunCmdQueueMsg` | Compute command submission |
| DevCtrl | TX | `DeviceControlMsg` | Device control operations (Init, Destroy, Write32) |
| FWCtl | TX | `FWCtlMsg` | Firmware control (Cache invalidation) |
| Event | RX | `EventMsg` | GPU event notifications (Fired, Fault, Timeout) |
| FWLog | RX | `FWLogMsg` | Firmware log messages |
| Stats | RX | `StatsMsg` | Power and performance statistics |

Sources: [proxyclient/m1n1/fw/agx/channels.py:16-175](), [proxyclient/m1n1/agx/channels.py:59-179]()

### Memory Allocators

The AGX subsystem creates several specialized memory allocators via `GPUAllocator` to manage different GPU memory requirements.

```mermaid
graph TB
    subgraph "GPU Virtual Address Space"
        FW["Firmware VA Base<br/>rtkit_private_vm_region_base"]
        Kern["Kernel VA Base<br/>fw_va_base + fw_va_size"]
        
        kobj["kobj<br/>+0x00000000<br/>Shared, AP=1"]
        cmdbuf["cmdbuf<br/>+0x20000000<br/>Shared, AP=1, UXN, PXN"]
        kshared["kshared<br/>+0x40000000<br/>Shared, AP=1"]
        kshared2["kshared2<br/>+0x60000000<br/>Shared, AP=0, PXN"]
        kgpurw["kgpurw<br/>+0x70000000<br/>Shared, AP=0, UXN, PXN"]
        ktimestamp["ktimestamp<br/>+0x71000000<br/>Shared, AP=1"]
    end
    
    Kern --> kobj
    Kern --> cmdbuf
    Kern --> kshared
    Kern --> kshared2
    Kern --> kgpurw
    Kern --> ktimestamp
```

Sources: [proxyclient/m1n1/agx/__init__.py:49-91]()

## Initialization Sequence

### GPU Startup Flow

The initialization sequence involves setting up the UAT, allocating ring buffers, and bootstrapping the ASC firmware.

1.  **Hardware Detection**: Read GPU (`/arm-io/sgx`) and ASC (`/arm-io/gfx-asc`) device nodes from ADT [proxyclient/m1n1/agx/__init__.py:34-40]().
2.  **UAT Setup**: Initialize `UAT` and the base `Heap` for firmware/RTKit objects [proxyclient/m1n1/agx/__init__.py:54-59]().
3.  **Channel Allocation**: Allocate state objects and ring buffers for all communication channels via `alloc_channels()` [proxyclient/m1n1/agx/__init__.py:138-165]().
4.  **ASC Boot**: Initialize `AGXASC` to handle the RTKit firmware lifecycle and mailbox communication [proxyclient/m1n1/agx/__init__.py:61-63]().
5.  **Subsystem Init**: Send `DC_Init` via the `GPUDeviceControlChannel` to finalize firmware setup [proxyclient/m1n1/agx/channels.py:78-79]().

Sources: [proxyclient/m1n1/agx/__init__.py:166-196](), [proxyclient/m1n1/agx/channels.py:10-40]()

## Fault Handling and Recovery

The AGX hardware reports faults through the `FAULT_INFO` register, which is decoded to identify the failing unit and memory address.

### Fault Detection Flow

```mermaid
graph TB
    Fault["Fault Occurred<br/>AGX.faulted(msg)"]
    
    FaultInfo["Read FAULT_INFO Register<br/>R_FAULT_INFO"]
    
    Decode["Decode Fault Unit<br/>agx_decode_unit(UNIT)"]
    
    ObjectLookup["find_object(ADDR)<br/>Identify faulting GPUObject"]
    
    Fault --> FaultInfo
    FaultInfo --> Decode
    Decode --> ObjectLookup
```

**Fault Information Register (`R_FAULT_INFO`):**

| Field | Bits | Description |
|-------|------|-------------|
| `ADDR` | 63:30 | Faulting virtual address |
| `CONTEXT` | 22:17 | GPU context ID |
| `UNIT` | 16:9 | Faulting hardware unit (e.g., VDM, PDM, CDM) |
| `REASON` | 3:1 | Reason (`FAULT_REASON`: AF_FAULT, WRITE_ONLY, READ_ONLY, etc.) |
| `FAULTED` | 0 | Fault status bit |

Sources: [proxyclient/m1n1/hw/agx.py:15-24](), [proxyclient/m1n1/hw/agx.py:129-139](), [proxyclient/m1n1/agx/__init__.py:109-118]()

## Event Management

GPU events are used for synchronization between the GPU and CPU, typically signaled via the `Event` channel.

| Component | Responsibility |
|-----------|---------------|
| `GPUEventManager` | Manages a pool of 128 event IDs [proxyclient/m1n1/agx/event.py:13-20](). |
| `GPUEvent` | Tracks the fired state of an individual event [proxyclient/m1n1/agx/event.py:49-59](). |
| `fired(flags)` | Processes 128-bit bitmaps received from the GPU (via `EventMsg`) to mark events as completed [proxyclient/m1n1/agx/event.py:36-48](). |

Sources: [proxyclient/m1n1/agx/event.py:12-59]()

## Tracing and Analysis

m1n1 provides a comprehensive framework to monitor GPU activity in real-time by intercepting doorbell writes and decoding complex firmware structures.

- **AGXTracer**: High-level tracer for monitoring command queues and device control messages.
- **ConstructClass**: Provides a base for reloadable, structured decoding of GPU firmware structures like `InitData`, `WorkCommand3D`, and `MicroSequence` [proxyclient/m1n1/fw/agx/initdata.py:10-27](), [proxyclient/m1n1/fw/agx/cmdqueue.py:157-190]().
- **Structure Decoding**: Extensive use of `Construct` to map GPU memory objects to Python objects for inspection.

Sources: [proxyclient/m1n1/fw/agx/cmdqueue.py:9-190](), [proxyclient/m1n1/fw/agx/microsequence.py:1-220]()

---

