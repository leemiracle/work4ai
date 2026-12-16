<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page SPU Thread Emulation · fetched 2026-11-12 -->

# SPU Thread Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/Thread.cpp
- Utilities/Thread.h
- Utilities/lockless.h
- Utilities/sync.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/Cell/Modules/cellSpurs.cpp
- rpcs3/Emu/Cell/Modules/cellSpurs.h
- rpcs3/Emu/Cell/Modules/cellSpursSpu.cpp
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/Emu/Memory/vm_reservation.h
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h
- rpcs3/util/atomic.cpp
- rpcs3/util/atomic.hpp
- rpcs3/util/shared_ptr.hpp

</details>



This document describes the Synergistic Processor Unit (SPU) thread emulation system in RPCS3. It covers the architecture, lifecycle, channel operations, DMA transfers, and integration with the LV2 kernel.

For PPU (PowerPC) thread emulation, see PPU Thread Emulation. For JIT compilation of SPU code, see JIT Compilation and Recompilation.

---

## Overview

SPU thread emulation in RPCS3 implements the Cell Broadband Engine's specialized vector processing units. The system supports three SPU types:
- **Threaded SPU**: Managed within SPU thread groups, used by most games. [`spu_type::threaded` in rpcs3/Emu/Cell/SPUThread.h:601]()
- **Raw SPU**: Standalone SPUs accessible via MMIO, typically used for system functions. [`spu_type::raw` in rpcs3/Emu/Cell/SPUThread.h:602]()
- **Isolated SPU**: Secure execution environment (limited implementation). [`SPU_STATUS_IS_ISOLATED` in rpcs3/Emu/Cell/SPUThread.h:134]()

The emulation handles the 256KB Local Store (LS), 128 vector registers, channel-based communication, DMA operations through the Memory Flow Controller (MFC), and interrupt delivery. [rpcs3/Emu/Cell/SPUThread.h:137-140](), [rpcs3/Emu/Cell/SPUThread.h:627-700]()

Sources: [rpcs3/Emu/Cell/SPUThread.h:1-140](), [rpcs3/Emu/Cell/SPUThread.cpp:1-100]()

---

## SPU Thread Architecture

### Core Data Structures

The following diagram shows the primary classes and their relationships in SPU thread emulation:

```mermaid
graph TB
    subgraph "Thread Management"
        spu_thread["spu_thread<br/>(SPUThread.h:627)"]
        lv2_spu_group["lv2_spu_group<br/>(sys_spu.h:204)"]
        lv2_spu_image["lv2_spu_image<br/>(sys_spu.h:108)"]
    end
    
    subgraph "Execution State"
        gpr["gpr[128]<br/>v128 registers"]
        ls["ls[262144]<br/>Local Store"]
        pc["pc<br/>Program Counter"]
        status_npc["status_npc<br/>atomic status"]
    end
    
    subgraph "Channel System"
        spu_channel["spu_channel<br/>(SPUThread.h:190)"]
        spu_channel_4_t["spu_channel_4_t<br/>(SPUThread.h:361)"]
        ch_in_mbox["ch_in_mbox"]
        ch_out_mbox["ch_out_mbox"]
        ch_events["ch_events"]
    end
    
    subgraph "DMA Engine"
        mfc_queue["mfc_queue<br/>(MFC.h)"]
        ch_mfc_cmd["ch_mfc_cmd<br/>spu_mfc_cmd"]
    end
    
    subgraph "Interrupts"
        int_ctrl["int_ctrl[3]<br/>spu_int_ctrl_t"]
        lv2_int_tag["lv2_int_tag<br/>(sys_interrupt.h:9)"]
    end
    
    lv2_spu_group -->|manages| spu_thread
    lv2_spu_image -->|loaded into| ls
    
    spu_thread -->|contains| gpr
    spu_thread -->|contains| ls
    spu_thread -->|contains| pc
    spu_thread -->|contains| status_npc
    
    spu_thread -->|uses| spu_channel
    spu_thread -->|uses| spu_channel_4_t
    ch_in_mbox -.instance of.- spu_channel_4_t
    ch_out_mbox -.instance of.- spu_channel
    ch_events -.instance of.- spu_channel
    
    spu_thread -->|contains| ch_mfc_cmd
    spu_thread -->|contains| mfc_queue
    
    spu_thread -->|contains| int_ctrl
    int_ctrl -->|references| lv2_int_tag
```

Sources: [rpcs3/Emu/Cell/SPUThread.h:627-1245](), [rpcs3/Emu/Cell/lv2/sys_spu.h:108-223](), [rpcs3/Emu/Cell/SPUThread.h:190-451]()

### SPU Thread Types

```mermaid
graph LR
    subgraph "SPU Types"
        threaded["spu_type::threaded<br/>Part of thread group"]
        raw["spu_type::raw<br/>Standalone MMIO access"]
        isolated["spu_type::isolated<br/>Secure execution"]
    end
    
    subgraph "Creation Paths"
        sys_spu_thread_group_create["sys_spu_thread_group_create<br/>(sys_spu.cpp:1366)"]
        sys_raw_spu_create["sys_raw_spu_create<br/>(sys_spu.cpp:2029)"]
    end
    
    subgraph "Access Methods"
        group_api["SPU Group APIs<br/>Thread-based"]
        mmio["MMIO Registers<br/>0xE0000000-0xE4000000"]
    end
    
    sys_spu_thread_group_create -->|creates| threaded
    sys_raw_spu_create -->|creates| raw
    
    threaded -->|accessed via| group_api
    raw -->|accessed via| mmio
    isolated -.limited support.- threaded
```

Sources: [rpcs3/Emu/Cell/SPUThread.h:600-606](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366-1442](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:2029-2098]()

### Memory Layout

| Component | Size | Address Range | Description |
|-----------|------|---------------|-------------|
| Local Store | 256 KB | 0x00000-0x3FFFF | SPU private memory. [`SPU_LS_SIZE` in rpcs3/Emu/Cell/SPUThread.h:139]() |
| Registers | 128 × 16B | - | Vector registers (gpr). [`spu_thread::gpr` in rpcs3/Emu/Cell/SPUThread.h:653]() |
| Channels | ~40 channels | - | I/O communication. [rpcs3/Emu/Cell/SPUThread.h:39-59]() |
| MMIO (Raw SPU) | 1 MB | 0xE0000000 | Problem/privileged state. [`RAW_SPU_BASE_ADDR` in rpcs3/Emu/Cell/SPUThread.h:174]() |

Sources: [rpcs3/Emu/Cell/SPUThread.h:137-180]()

---

## Thread Lifecycle

### Thread Group Creation and Initialization

The following diagram illustrates the complete lifecycle from group creation to thread execution:

```mermaid
sequenceDiagram
    participant PPU as PPU Thread
    participant LV2 as sys_spu syscalls
    participant Group as lv2_spu_group
    participant Image as lv2_spu_image
    participant Thread as spu_thread
    participant JIT as SPU JIT/Interpreter
    
    PPU->>LV2: sys_spu_image_load(path)
    LV2->>Image: Create lv2_spu_image
    Image->>Image: Load ELF segments
    LV2-->>PPU: Return image handle
    
    PPU->>LV2: sys_spu_thread_group_create<br/>(name, num, priority, type)
    LV2->>Group: Create lv2_spu_group
    LV2-->>PPU: Return group ID
    
    PPU->>LV2: sys_spu_thread_initialize<br/>(group, spu_num, image, args)
    LV2->>Thread: Create spu_thread(group, index)
    LV2->>Thread: Deploy image segments to LS
    Group->>Group: threads[spu_num] = thread
    LV2-->>PPU: Return thread ID
    
    PPU->>LV2: sys_spu_thread_group_start(group)
    LV2->>Thread: Start execution loop
    Thread->>JIT: Execute from entry_point
```

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:69-121](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366-1442](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1143-1261]()

### SPU Image Loading

The `sys_spu_image::deploy()` function copies SPU program segments into Local Store: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:132-142]()

| Segment Type | Value | Description |
|--------------|-------|-------------|
| SYS_SPU_SEGMENT_TYPE_COPY | 1 | Copy data from main memory to LS. [`SYS_SPU_SEGMENT_TYPE_COPY` in rpcs3/Emu/Cell/lv2/sys_spu.cpp:153]() |
| SYS_SPU_SEGMENT_TYPE_FILL | 2 | Fill LS region with pattern. [`SYS_SPU_SEGMENT_TYPE_FILL` in rpcs3/Emu/Cell/lv2/sys_spu.cpp:177]() |
| SYS_SPU_SEGMENT_TYPE_INFO | 4 | Metadata segment. [`SYS_SPU_SEGMENT_TYPE_INFO` in rpcs3/Emu/Cell/lv2/sys_spu.cpp:194]() |

The deployment process computes a SHA-1 hash of the image and applies SPU patches via the `bin_patch` system. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:201-218]()

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:132-202]()

---

## Channel System

SPU channels provide the primary I/O mechanism. Channels can be blocking (wait for data/space) or non-blocking (return count). [`spu_channel_op_state` in rpcs3/Emu/Cell/SPUThread.h:182-188]()

### Channel Classes

**`spu_channel`** (1-entry channel): [rpcs3/Emu/Cell/SPUThread.h:190-191]()
- Used for: out_mbox, out_intr_mbox, events, tag updates.
- Atomic operations via `data` field (u64: 32-bit value + flags). [rpcs3/Emu/Cell/SPUThread.h:193]()
- Push operations: `try_push()`, `push()`, `push_wait()`. [rpcs3/Emu/Cell/SPUThread.h:207-251]()

**`spu_channel_4_t`** (4-entry queue channel): [rpcs3/Emu/Cell/SPUThread.h:361]()
- Used for: in_mbox (inbound mailbox).
- Stores up to 4 pending values. [`m_data[4]` in rpcs3/Emu/Cell/SPUThread.h:365]()

Sources: [rpcs3/Emu/Cell/SPUThread.h:190-451]()

### Channel Numbers and Operations

| Channel # | Name | Direction | Description |
|-----------|------|-----------|-------------|
| 3 | SPU_RdSigNotify1 | In | Signal notification 1. [`SPU_RdSigNotify1` in rpcs3/Emu/Cell/SPUThread.h:45]() |
| 4 | SPU_RdSigNotify2 | In | Signal notification 2. [`SPU_RdSigNotify2` in rpcs3/Emu/Cell/SPUThread.h:46]() |
| 28 | SPU_WrOutMbox | Out | Outbound mailbox. [`SPU_WrOutMbox` in rpcs3/Emu/Cell/SPUThread.h:53]() |
| 29 | SPU_RdInMbox | In | Inbound mailbox. [`SPU_RdInMbox` in rpcs3/Emu/Cell/SPUThread.h:54]() |
| 30 | SPU_WrOutIntrMbox | Out | Interrupt mailbox (to PPU). [`SPU_WrOutIntrMbox` in rpcs3/Emu/Cell/SPUThread.h:55]() |

Sources: [rpcs3/Emu/Cell/SPUThread.h:39-59]()

---

## Memory Flow Controller (MFC)

The MFC handles all DMA operations between SPU Local Store and main memory. [rpcs3/Emu/Cell/SPUThread.h:61-78]()

### MFC Command Structure

```mermaid
graph LR
    subgraph "Command Registers"
        MFC_LSA["MFC_LSA (ch 16)<br/>Local Store Address"]
        MFC_EAH["MFC_EAH (ch 17)<br/>Effective Address High"]
        MFC_EAL["MFC_EAL (ch 18)<br/>Effective Address Low"]
        MFC_Size["MFC_Size (ch 19)<br/>Transfer Size"]
        MFC_TagID["MFC_TagID (ch 20)<br/>Tag ID (0-31)"]
        MFC_Cmd["MFC_Cmd (ch 21)<br/>Command Opcode"]
    end
    
    subgraph "Command Queue"
        mfc_queue["mfc_queue<br/>(MFC.h)"]
    end
    
    MFC_LSA -->|parameter| mfc_queue
    MFC_EAH -->|parameter| mfc_queue
    MFC_EAL -->|parameter| mfc_queue
    MFC_Size -->|parameter| mfc_queue
    MFC_TagID -->|parameter| mfc_queue
    MFC_Cmd -->|enqueue| mfc_queue
```

Sources: [rpcs3/Emu/Cell/SPUThread.h:61-78](), [rpcs3/Emu/Cell/MFC.h:1-100]()

### DMA Transfer Flow

DMA transfers are implemented in `spu_thread::do_dma_transfer`. [rpcs3/Emu/Cell/SPUThread.cpp:2100]()
1. **GET**: Reads from effective address (EA) in main memory to Local Store (LS). [rpcs3/Emu/Cell/SPUThread.cpp:2250-2300]()
2. **PUT**: Writes from LS to EA in main memory. [rpcs3/Emu/Cell/SPUThread.cpp:2150-2200]()
3. **Atomic**: Implements `GETLLAR` (Get Lock Line and Reserve) and `PUTLLC` (Put Lock Line Conditional) for synchronization. [rpcs3/Emu/Cell/SPUThread.cpp:2350-2433]()

Sources: [rpcs3/Emu/Cell/SPUThread.cpp:2100-2433]()

---

## MMIO Handling (Raw SPU)

Raw SPUs are accessible via memory-mapped I/O in the range `RAW_SPU_BASE_ADDR`. [rpcs3/Emu/Cell/SPUThread.h:174]()

### MMIO Address Map

| Offset | Register | Description |
|--------|----------|-------------|
| 0x0000 | Local Store | Direct LS access. [`RAW_SPU_LS_OFFSET` in rpcs3/Emu/Cell/SPUThread.h:176]() |
| 0x401C | SPU_RunCntl | Run control (start/stop). [`SPU_RunCntl_offs` in rpcs3/Emu/Cell/SPUThread.h:165]() |
| 0x4024 | SPU_Status | SPU status register. [`SPU_Status_offs` in rpcs3/Emu/Cell/SPUThread.h:166]() |
| 0x4034 | SPU_NPC | Next program counter. [`SPU_NPC_offs` in rpcs3/Emu/Cell/SPUThread.h:167]() |

Sources: [rpcs3/Emu/Cell/SPUThread.h:150-180](), [rpcs3/Emu/Cell/RawSPUThread.cpp:38-347]()

---

## Interrupt System

SPU interrupts enable communication between SPUs and PPU threads via interrupt handlers. [rpcs3/Emu/Cell/SPUThread.h:453-473]()

### Interrupt Classes

- **Class 0**: DMA alignment and SPU errors. [`SPU_INT0_STAT_SPU_ERROR_INT` in rpcs3/Emu/Cell/SPUThread.h:106]()
- **Class 2**: Mailbox events and DMA tag group completion. [`SPU_INT2_STAT_DMA_TAG_GROUP_COMPLETION_INT` in rpcs3/Emu/Cell/SPUThread.h:115]()

The `spu_int_ctrl_t` class manages pending interrupts and delivery to `lv2_int_tag` objects. [rpcs3/Emu/Cell/SPUThread.h:453-473]()

Sources: [rpcs3/Emu/Cell/SPUThread.h:101-117](), [rpcs3/Emu/Cell/lv2/sys_interrupt.h:9-32]()

---

## Integration with LV2 Kernel

### Thread Group Syscalls

The LV2 kernel provides syscalls for managing SPU groups:
- `sys_spu_thread_group_create`: Creates `lv2_spu_group`. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366]()
- `sys_spu_thread_group_start`: Transitions group to `RUNNING` state. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1511]()
- `sys_spu_thread_group_join`: Waits for all threads in a group to exit. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1600]()

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366-2229](), [rpcs3/Emu/Cell/lv2/sys_spu.h:204-223]()

---

