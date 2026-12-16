<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · extra page Memory Management · fetched 2026-11-12 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/CodeBlock.h
- Source/Core/Common/MemArena.h
- Source/Core/Common/MemArenaAndroid.cpp
- Source/Core/Common/MemArenaDarwin.cpp
- Source/Core/Common/MemArenaUnix.cpp
- Source/Core/Common/MemArenaWin.cpp
- Source/Core/Common/MemoryUtil.cpp
- Source/Core/Common/MemoryUtil.h
- Source/Core/Common/Profiler.cpp
- Source/Core/Common/Profiler.h
- Source/Core/Common/Thread.cpp
- Source/Core/Core/HW/DVD/DVDInterface.cpp
- Source/Core/Core/HW/DVD/DVDInterface.h
- Source/Core/Core/HW/DVD/DVDThread.cpp
- Source/Core/Core/HW/DVD/DVDThread.h
- Source/Core/Core/HW/HW.cpp
- Source/Core/Core/HW/Memmap.cpp
- Source/Core/Core/HW/Memmap.h
- Source/Core/Core/HW/VideoInterface.cpp
- Source/Core/Core/HW/VideoInterface.h
- Source/Core/Core/IOS/DI/DI.cpp
- Source/Core/Core/IOS/DI/DI.h
- Source/Core/Core/PowerPC/MMU.cpp
- Source/Core/Core/PowerPC/MMU.h
- Source/Core/Core/System.cpp
- Source/Core/Core/System.h

</details>



Memory management in Dolphin encompasses efficient memory access code generation, fastmem optimization for direct memory mapping, backpatching for MMIO/exceptions, and the PowerPC Memory Management Unit (MMU) implementation. The system bridges the emulated PowerPC address space with the host process memory.

## Overview

Memory access involves multiple layers of abstraction and optimization to balance emulation accuracy with performance.

1.  **Fastmem**: Direct host memory mapping for emulated RAM, allowing native loads/stores without translation overhead.
2.  **Backpatching**: Runtime code modification that converts failed fastmem accesses into slow-path calls.
3.  **MMU Implementation**: Logic for address translation (BAT, Page Tables) and exception generation (DSI/ISI).
4.  **MMIO Mapping**: A centralized registry for hardware register access.

**Memory Access Flow and Code Entities**

```mermaid
graph TD
    subgraph "JIT Runtime Space"
        JIT_Block["JIT Compiled Block"]
        MEM_REG["MEM_REG (Host Base Pointer)"]
    end

    subgraph "Memory Subsystem (Core Space)"
        MM["Memory::MemoryManager"]
        MMU["PowerPC::MMU"]
        MMIO["MMIO::Mapping"]
    end

    JIT_Block -- "Direct Access" --> MEM_REG
    MEM_REG -- "Segfault" --> Handler["Fault Handler"]
    Handler -- "Backpatch" --> Trampoline["Jit64::BackPatch / JitArm64::HandleFastmemFault"]
    Trampoline -- "Slow Path Call" --> MMU

    MMU -- "Physical Access" --> MM
    MMU -- "MMIO Access" --> MMIO
    MMU -- "Translate" --> PageTable["PowerPC::TranslateAddress"]
```

Sources:
- [Source/Core/Core/HW/Memmap.h:61-80]()
- [Source/Core/Core/PowerPC/MMU.h:118-127]()
- [Source/Core/Core/HW/Memmap.cpp:179-188]()

## Fastmem: Direct Memory Mapping

Fastmem reserves a large virtual memory arena (typically 4 GiB) to mirror the emulated system's address space. This allows the JIT to translate a PPC address to a host address by simply adding a base pointer.

### Initialization and Layout
The `Memory::MemoryManager` initializes the fastmem arena and physical memory regions.

- **MEM1 (RAM)**: 24MB retail, up to 64MB for GDEV [Source/Core/Core/HW/Memmap.h:33-36]().
- **MEM2 (EXRAM)**: 64MB retail (Wii only) [Source/Core/Core/HW/Memmap.h:37-38]().
- **L1 Cache**: 256KB locked cache at `0xE0000000` [Source/Core/Core/HW/Memmap.cpp:113-114]().

**Memory Manager Initialization Logic**
```mermaid
graph TD
    Init["MemoryManager::Init()"] --> Arena["MemArena::GrabSHMSegment()"]
    Arena --> View["MemArena::CreateView()"]
    View --> PhysMap["m_physical_page_mappings"]
    PhysMap --> Fastmem["MemoryManager::InitFastmemArena()"]
    
    subgraph "Memory::PhysicalMemoryRegion"
        RAM["m_ram (MEM1)"]
        EXRAM["m_exram (MEM2)"]
        L1["m_l1_cache"]
    end
```

Sources:
- [Source/Core/Core/HW/Memmap.cpp:88-140]()
- [Source/Core/Core/HW/Memmap.cpp:179-200]()
- [Source/Core/Core/HW/Memmap.h:181-195]()

## Backpatching for MMIO and Exceptions

Backpatching handles memory accesses that cannot be completed via fastmem (e.g., MMIO registers or unmapped memory).

### Fault Handling
When a JIT-compiled instruction accesses an invalid address in the fastmem arena, a host-level segmentation fault occurs. Dolphin's exception handler catches this:

1.  **Jit64**: Uses `TrampolineInfo` [Source/Core/Core/PowerPC/Jit64Common/TrampolineCache.h:16-37]() to describe the faulting instruction's state (registers, PC, operand). It generates a trampoline at runtime and patches the original code with a `JMP` [Source/Core/Core/PowerPC/MMU.cpp:166-254]().
2.  **JitArm64**: Uses a pre-generated slow path and a fault map to redirect execution [Source/Core/Core/PowerPC/JitArm64/Jit.cpp:115-167]().

### MMIO Integration
MMIO registers are registered with the `MMIO::Mapping` object during system initialization.

- **Registration**: Components like `CommandProcessor`, `VideoInterface`, and `DVDInterface` register their address ranges [Source/Core/Core/HW/Memmap.cpp:64-86]().
- **Access**: The MMU's `ReadFromHardware` and `WriteToHardware` templates check if an address falls within the MMIO range and call the registered handler [Source/Core/Core/PowerPC/MMU.cpp:192-230]().

Sources:
- [Source/Core/Core/HW/Memmap.cpp:64-86]()
- [Source/Core/Core/PowerPC/MMU.cpp:192-230]()
- [Source/Core/Core/PowerPC/MMU.cpp:380-450]()

## Memory Management Unit (MMU) Implementation

The `PowerPC::MMU` class implements the architectural memory translation of the Gekko/Broadway CPUs.

### Address Translation
Address translation is governed by the Machine State Register (MSR) bits `IR` (Instruction Relocation) and `DR` (Data Relocation).

- **BAT (Block Address Translation)**: High-speed translation for large contiguous blocks. Dolphin maintains a `BatTable` [Source/Core/Core/PowerPC/MMU.h:75]().
- **Page Table**: A hashed page table structure used when BAT translation fails.
- **TLB (Translation Lookaside Buffer)**: Caches recent translations in a 2-way associative structure [Source/Core/Core/PowerPC/PowerPC.h:50-69]().

**MMU Translation Functionality**
| Function | Description | Source |
| :--- | :--- | :--- |
| `TranslateAddress<flag>` | Main translation entry point; handles BAT, TLB, and Page Table. | [Source/Core/Core/PowerPC/MMU.cpp:472-540]() |
| `ReadFromHardware` | Performs translation (if enabled) and routes to RAM or MMIO. | [Source/Core/Core/PowerPC/MMU.cpp:192-260]() |
| `GenerateDSIException` | Triggers a Data Storage Interrupt for invalid data access. | [Source/Core/Core/PowerPC/MMU.cpp:226]() |

### EFB Access
The MMU includes special logic for "Peek" and "Poke" operations to the Embedded Frame Buffer (EFB). Addresses in the `0x08000000` range are converted to X/Y coordinates for the video backend [Source/Core/Core/PowerPC/MMU.cpp:143-190]().

Sources:
- [Source/Core/Core/PowerPC/MMU.cpp:472-540]()
- [Source/Core/Core/PowerPC/MMU.cpp:143-190]()
- [Source/Core/Core/PowerPC/PowerPC.h:50-69]()

## Data Flow: Host to Guest Access

Hardware devices (DVD, SI, EXI) often need to access guest memory directly. The `MemoryManager` provides routines for these "Device" accesses.

- **Read/Write**: `Read_U32`, `Write_U32`, etc., provide access to physical RAM [Source/Core/Core/HW/Memmap.h:129-138]().
- **Copying**: `CopyToEmu` and `CopyFromEmu` handle bulk data transfers, such as DMA from the DVD interface [Source/Core/Core/HW/Memmap.h:126-127]().
- **Endianness**: Templates like `CopyToEmuSwapped` handle the Big-Endian nature of the PowerPC guest on Little-Endian hosts [Source/Core/Core/HW/Memmap.h:142-164]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "Core::System"
        DVD["DVD::DVDInterface"]
        VI["VideoInterface::VideoInterfaceManager"]
        MM["Memory::MemoryManager"]
    end

    DVD -- "DMA Write" --> MM
    VI -- "XFB Read" --> MM
    MM -- "Physical Mapping" --> RAM["m_ram"]
```

Sources:
- [Source/Core/Core/HW/Memmap.h:114-140]()
- [Source/Core/Core/HW/DVD/DVDInterface.cpp:73-82]()
- [Source/Core/Core/HW/VideoInterface.cpp:209-227]()
- [Source/Core/Core/System.cpp:88-102]()

---

