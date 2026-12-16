<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Page Table Walking · fetched 2026-11-19 -->

# Page Table Walking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/ArmMMU.py](src/arch/arm/ArmMMU.py)
- [src/arch/arm/ArmTLB.py](src/arch/arm/ArmTLB.py)
- [src/arch/arm/mmu.cc](src/arch/arm/mmu.cc)
- [src/arch/arm/mmu.hh](src/arch/arm/mmu.hh)
- [src/arch/arm/pagetable.cc](src/arch/arm/pagetable.cc)
- [src/arch/arm/pagetable.hh](src/arch/arm/pagetable.hh)
- [src/arch/arm/table_walker.cc](src/arch/arm/table_walker.cc)
- [src/arch/arm/table_walker.hh](src/arch/arm/table_walker.hh)
- [src/arch/arm/tlb.cc](src/arch/arm/tlb.cc)
- [src/arch/arm/tlb.hh](src/arch/arm/tlb.hh)
- [src/arch/arm/tlbi_op.cc](src/arch/arm/tlbi_op.cc)
- [src/arch/arm/tlbi_op.hh](src/arch/arm/tlbi_op.hh)
- [src/arch/mips/pagetable.hh](src/arch/mips/pagetable.hh)
- [src/arch/mips/types.hh](src/arch/mips/types.hh)
- [src/arch/riscv/PMAChecker.py](src/arch/riscv/PMAChecker.py)
- [src/arch/riscv/PMP.py](src/arch/riscv/PMP.py)
- [src/arch/riscv/RiscvMMU.py](src/arch/riscv/RiscvMMU.py)
- [src/arch/riscv/RiscvTLB.py](src/arch/riscv/RiscvTLB.py)
- [src/arch/riscv/mmu.hh](src/arch/riscv/mmu.hh)
- [src/arch/riscv/pagetable.cc](src/arch/riscv/pagetable.cc)
- [src/arch/riscv/pagetable.hh](src/arch/riscv/pagetable.hh)
- [src/arch/riscv/pagetable_walker.cc](src/arch/riscv/pagetable_walker.cc)
- [src/arch/riscv/pagetable_walker.hh](src/arch/riscv/pagetable_walker.hh)
- [src/arch/riscv/pma_checker.cc](src/arch/riscv/pma_checker.cc)
- [src/arch/riscv/pma_checker.hh](src/arch/riscv/pma_checker.hh)
- [src/arch/riscv/pmp.cc](src/arch/riscv/pmp.cc)
- [src/arch/riscv/pmp.hh](src/arch/riscv/pmp.hh)
- [src/arch/riscv/tlb.cc](src/arch/riscv/tlb.cc)
- [src/arch/riscv/tlb.hh](src/arch/riscv/tlb.hh)
- [src/arch/sparc/pagetable.hh](src/arch/sparc/pagetable.hh)
- [src/arch/sparc/types.hh](src/arch/sparc/types.hh)
- [src/arch/x86/decoder_tables.cc](src/arch/x86/decoder_tables.cc)
- [src/arch/x86/isa/bitfields.isa](src/arch/x86/isa/bitfields.isa)
- [src/arch/x86/isa/decoder/decoder.isa](src/arch/x86/isa/decoder/decoder.isa)
- [src/arch/x86/isa/insts/general_purpose/compare_and_test/bit_scan.py](src/arch/x86/isa/insts/general_purpose/compare_and_test/bit_scan.py)
- [src/arch/x86/pagetable.cc](src/arch/x86/pagetable.cc)
- [src/arch/x86/pagetable.hh](src/arch/x86/pagetable.hh)
- [src/arch/x86/types.cc](src/arch/x86/types.cc)
- [src/arch/x86/types.hh](src/arch/x86/types.hh)
- [src/mem/multi_level_page_table.hh](src/mem/multi_level_page_table.hh)
- [src/mem/page_table.cc](src/mem/page_table.cc)
- [src/mem/page_table.hh](src/mem/page_table.hh)

</details>



## Purpose and Scope

This document describes the page table walking mechanism in gem5's ARM, RISC-V, and x86 architecture implementations. Page table walking is the hardware process of traversing multi-level page tables in memory to translate virtual addresses to physical addresses when a TLB miss occurs. This page covers the `TableWalker` (ARM) and `Walker` (RISC-V) classes, their state machines, descriptor formats, and the interaction with the TLB and MMU.

For information about TLB structure and lookup mechanisms, see [5.3.1](). For details on the MMU's overall translation flow, see [5.3]().

---

## Overview

When a virtual address lookup misses in the TLB, the Memory Management Unit (MMU) invokes a page table walker to perform a hardware page table walk. The walker reads page table descriptors from memory, traversing multiple levels until it either finds a complete translation or encounters a fault. The resulting translation is then inserted into the TLB for future use.

### ARM Page Table Formats
ARM architecture supports three main descriptor formats:
- **Short descriptor format (VMSA)**: 32-bit descriptors used in AArch32 without LPAE.
- **Long descriptor format (LPAE)**: 64-bit descriptors used in AArch32 with LPAE enabled.
- **AArch64 format**: 64-bit descriptors with support for multiple granule sizes (4KB, 16KB, 64KB).

**Sources:** [src/arch/arm/table_walker.hh:66-923](), [src/arch/arm/table_walker.cc:63-98]()

### RISC-V Page Table Formats
RISC-V supports various page table schemes, including Sv39, Sv48, and Sv57, which define the virtual address size and the number of page table levels. The `RiscvISA::PTE` structure [src/arch/riscv/pagetable.hh:100-105]() represents a Page Table Entry.

**Sources:** [src/arch/riscv/pagetable.hh:100-105]()

### x86 Page Table Formats
x86 architecture uses multi-level page tables, typically 4-level or 5-level, with 64-bit Page Table Entries (PTEs) and Page Directory Entries (PDEs). The `X86ISA::PTE` and `X86ISA::PDE` structures [src/arch/x86/pagetable.hh:100-105]() define the descriptor formats.

**Sources:** [src/arch/x86/pagetable.hh:100-105]()

---

## TableWalker Class Architecture (ARM)

```mermaid
graph TB
    subgraph "TableWalker_Component"
        TW["TableWalker<br/>(ClockedObject)"]
        Port["Port<br/>(QueuedRequestPort)"]
        WS["WalkerState"]
        L1D["L1Descriptor"]
        L2D["L2Descriptor"]
        LD["LongDescriptor"]
        WU["WalkUnit"]
    end
    
    subgraph "MMU_Integration"
        MMU_Obj["MMU"]
        TLB_Obj["TLB"]
    end
    
    subgraph "Memory_System"
        MemBus["Memory Bus"]
        DRAM["DRAM/Page Tables"]
    end
    
    MMU_Obj -->|"walk()"| TW
    TW -->|"insert()"| TLB_Obj
    TW -->|owns| Port
    Port -->|"sendTimingReq()"| MemBus
    MemBus -->|descriptor_data| Port
    
    TW -->|manages| WU
    WU -->|creates| WS
    WS -->|processes| L1D
    WS -->|processes| L2D
    WS -->|processes| LD
    
    MemBus --> DRAM
```

**TableWalker Core Components**

The `TableWalker` class [src/arch/arm/table_walker.hh:70-1348]() is a `ClockedObject` that manages page table walks for ARM. Key members include:

- `WalkUnit`: Managed units that handle individual walk requests. The walker maintains a vector of `walkUnits` [src/arch/arm/table_walker.cc:68-78]() and dedicated functional units for stage 1 and stage 2 [src/arch/arm/table_walker.cc:69-70]().
- `Port`: A `Port` instance (subclass of `QueuedRequestPort`) for sending memory requests to fetch descriptors [src/arch/arm/table_walker.hh:1351-1420]().
- `WalkerState`: Per-walk state tracking current translation progress [src/arch/arm/table_walker.hh:1146-1346]().
- `mmu`: Pointer to the associated `MMU` object [src/arch/arm/table_walker.cc:97-105]().

**Sources:** [src/arch/arm/table_walker.hh:70-1348](), [src/arch/arm/table_walker.cc:63-105]()

---

## Walker Class Architecture (RISC-V)

```mermaid
graph TD
    subgraph "RISC-V Walker Components"
        RV_Walker["RiscvISA::Walker<br/>(ClockedObject)"]
        RV_Port["WalkerPort<br/>(QueuedRequestPort)"]
        RV_WS["WalkerState"]
        RV_PTE["RiscvISA::PTE"]
    end

    subgraph "RISC-V MMU Integration"
        RV_MMU["RiscvISA::MMU"]
        RV_TLB["RiscvISA::TLB"]
    end

    subgraph "Memory System"
        MemBus["Memory Bus"]
        DRAM["DRAM/Page Tables"]
    end

    RV_MMU -->|"translateTiming()"| RV_TLB
    RV_TLB -->|"getWalker()->start()"| RV_Walker
    RV_Walker -->|owns| RV_Port
    RV_Port -->|"sendTimingReq()"| MemBus
    MemBus -->|descriptor_data| RV_Port

    RV_Walker -->|creates| RV_WS
    RV_WS -->|processes| RV_PTE

    MemBus --> DRAM
```

The `RiscvISA::Walker` class [src/arch/riscv/pagetable_walker.hh:69-100]() is responsible for performing page table walks for RISC-V. It is a `ClockedObject` and interacts with the memory system via its `WalkerPort` [src/arch/riscv/pagetable_walker.hh:102-105]().

- `WalkerState`: Manages the state of an ongoing page table walk, including the current virtual address, translation mode, and the page table level being accessed [src/arch/riscv/pagetable_walker.hh:107-110]().
- `start()`: Initiates a page table walk. In timing mode, it can queue requests if another walk is in progress [src/arch/riscv/pagetable_walker.cc:72-105]().
- `recvTimingResp()`: Handles responses from the memory system for descriptor fetches [src/arch/riscv/pagetable_walker.cc:122-147]().

**Sources:** [src/arch/riscv/pagetable_walker.hh:69-100](), [src/arch/riscv/pagetable_walker.cc:72-147]()

---

## Walk Initiation and Entry Point

### Walk Invocation (ARM)

```mermaid
sequenceDiagram
    participant CPU
    participant MMU
    participant TLB
    participant TableWalker
    participant WalkUnit
    participant Memory
    
    CPU->>MMU: translateTiming(req, mode)
    MMU->>TLB: lookup(vaddr, asid, vmid)
    TLB-->>MMU: nullptr (miss)
    MMU->>TableWalker: walk(req, tc, asid, vmid, mode, ...)
    
    TableWalker->>TableWalker: getAvailableWalk()
    TableWalker->>WalkUnit: startWalk(WalkerState)
    
    alt Timing Mode
        WalkUnit->>WalkUnit: Determine descriptor format
        alt AArch64
            WalkUnit->>WalkUnit: processWalkAArch64()
        else LPAE (Long Descriptor)
            WalkUnit->>WalkUnit: processWalkLPAE()
        else VMSA (Short Descriptor)
            WalkUnit->>WalkUnit: processWalk()
        end
        WalkUnit->>Memory: fetchDescriptor(addr, ...)
        TableWalker-->>MMU: NoFault (walk in progress)
    end
```

The `TableWalker::walk()` method [src/arch/arm/table_walker.cc:144-242]() is the main entry point for initiating a page table walk. It creates a `WalkerState` and assigns it to an available `WalkUnit` [src/arch/arm/table_walker.cc:224-228]().

**WalkUnit Management** [src/arch/arm/table_walker.cc:113-142]():
- `getAvailableWalk()`: Finds a free `WalkUnit` based on the requested mode (instruction/data) and stage [src/arch/arm/table_walker.cc:113-128]().
- `busyOnSamePage()`: Checks if an existing walk is already processing the same page to avoid redundant walks [src/arch/arm/table_walker.cc:130-142]().

**Sources:** [src/arch/arm/table_walker.cc:113-242]()

### Walk Initiation (RISC-V)

For RISC-V, the `RiscvISA::TLB::translateTiming()` method [src/arch/riscv/tlb.hh:171-173]() calls `walker->start()` [src/arch/riscv/tlb.cc:300-301]() to initiate a page table walk when a TLB miss occurs. The `Walker::start()` method [src/arch/riscv/pagetable_walker.cc:72-105]() creates a `WalkerState` and begins the walk.

**Sources:** [src/arch/riscv/tlb.hh:171-173](), [src/arch/riscv/tlb.cc:300-301](), [src/arch/riscv/pagetable_walker.cc:72-105]()

---

## WalkerState: Per-Walk Context

### ARM WalkerState

The `WalkerState` class [src/arch/arm/table_walker.hh:1146-1346]() encapsulates all state for a single page table walk:

**Key State Fields:**
- `tc`: `ThreadContext*` for reading system registers [src/arch/arm/table_walker.hh:1152]().
- `aarch64`: Boolean indicating AArch64 vs AArch32 [src/arch/arm/table_walker.hh:1154]().
- `regime`: `TranslationRegime` currently being traversed [src/arch/arm/table_walker.hh:1156]().
- `req`: `RequestPtr` being translated [src/arch/arm/table_walker.hh:1162]().
- `asid` / `vmid`: Identifiers for the address space and virtual machine [src/arch/arm/table_walker.hh:1167-1168]().
- `l1Desc`, `l2Desc`, `longDesc`: Storage for the various descriptor types [src/arch/arm/table_walker.hh:1174-1176]().

**Sources:** [src/arch/arm/table_walker.hh:1146-1346]()

### RISC-V WalkerState

The `RiscvISA::WalkerState` class [src/arch/riscv/pagetable_walker.hh:107-110]() manages the state for a RISC-V page table walk. It stores information such as the virtual address, current page table level, and the `TlbEntry` being constructed.

**Sources:** [src/arch/riscv/pagetable_walker.hh:107-110]()

---

## Descriptor Formats

### ARM Descriptor Formats

**L1Descriptor** [src/arch/arm/table_walker.hh:105-275]():
- 32-bit descriptor used at the first lookup level.
- Entry types: `Ignore`, `PageTable`, `Section`, `Reserved` [src/arch/arm/table_walker.hh:109-115]().
- `l2Addr()`: Returns physical address of L2 table [src/arch/arm/table_walker.hh:224-228]().

**L2Descriptor** [src/arch/arm/table_walker.hh:278-422]():
- 32-bit descriptor used at the second lookup level.
- Can map large pages (64KB) or small pages (4KB).

**LongDescriptor** [src/arch/arm/table_walker.hh:424-845]():
- 64-bit descriptor used for LPAE and AArch64.
- `type()`: Returns `Invalid`, `Block`, `Table`, or `Page` based on level and bits [src/arch/arm/table_walker.hh:509-547]().
- `nextDescAddr(va)`: Computes the address of the next descriptor in the hierarchy [src/arch/arm/table_walker.hh:624-641]().

**Sources:** [src/arch/arm/table_walker.hh:105-422](), [src/arch/arm/table_walker.hh:424-845]()

### RISC-V Descriptor Formats (Sv39/Sv48)

RISC-V page table entries are defined by `RiscvISA::PTE` [src/arch/riscv/pagetable.hh:100-105](). The format varies based on the chosen address translation scheme (e.g., Sv39, Sv48).

- **Sv39**: Uses 3 levels of page tables, supporting 4KB pages and 39-bit virtual addresses.
- **Sv48**: Uses 4 levels of page tables, supporting 4KB pages and 48-bit virtual addresses.

The `RiscvISA::PageTableOps` class [src/arch/riscv/pagetable.hh:110-115]() provides an interface for interacting with PTEs, including methods like `isValid()`, `isLeaf()`, `nextLevelPointer()`, and `index()`. Specific implementations like `RiscvISA::Sv39PageTableOps` and `RiscvISA::Sv48PageTableOps` handle the details of each scheme.

**Sources:** [src/arch/riscv/pagetable.hh:100-105](), [src/arch/riscv/pagetable.hh:110-115]()

### x86 Multi-Level Descriptor Formats

x86 page tables are managed by the `X86ISA::PageTable` class [src/arch/x86/pagetable.hh:49-54](). The descriptors are typically 64-bit and include various flags for access rights, present bit, dirty bit, etc. The `X86ISA::PTE` and `X86ISA::PDE` structures [src/arch/x86/pagetable.hh:100-105]() define the format of these entries.

**Sources:** [src/arch/x86/pagetable.hh:100-105]()

---

## Page Table Operations by Granule (ARM)

The `PageTableOps` hierarchy [src/arch/arm/pagetable.hh:94-168]() provides granule-specific logic for AArch64 walks.

| Class | Granule | Supported Levels |
|-------|---------|------------------|
| `V8PageTableOps4k` | 4KB | L0, L1, L2, L3 [src/arch/arm/pagetable.hh:128-140]() |
| `V8PageTableOps16k` | 16KB | L0, L1, L2, L3 [src/arch/arm/pagetable.hh:142-154]() |
| `V8PageTableOps64k` | 64KB | L1, L2, L3 [src/arch/arm/pagetable.hh:156-168]() |

**Sources:** [src/arch/arm/pagetable.hh:94-168]()

---

## Memory Request Handling

### Descriptor Fetch Mechanism (ARM)

The `WalkUnit` initiates descriptor reads via `fetchDescriptor()` [src/arch/arm/table_walker.cc:1786-1873]().

1. **Request Creation**: A memory `Request` is created with the `PT_WALK` flag [src/arch/arm/table_walker.cc:1803-1809]().
2. **Timing Mode**: Uses `port->sendTimingReq(pkt)`. The walk is suspended until the memory response triggers a callback [src/arch/arm/table_walker.cc:1836-1845]().
3. **Atomic Mode**: Uses `port->sendAtomic(pkt)`. The descriptor is processed immediately in the same simulation tick [src/arch/arm/table_walker.cc:1821-1830]().

**Sources:** [src/arch/arm/table_walker.cc:1786-1873]()

### Descriptor Fetch Mechanism (RISC-V)

For RISC-V, the `RiscvISA::Walker::sendTiming()` method [src/arch/riscv/pagetable_walker.cc:167-179]() is used to send memory requests for fetching page table descriptors. It creates a `WalkerSenderState` to track the outstanding request and handles retries if the port is busy.

**Sources:** [src/arch/riscv/pagetable_walker.cc:167-179]()

---

## Two-Stage Translation (ARM)

gem5 supports virtualization through two-stage translation (VA → IPA → PA) for ARM.

**Stage 2 Walk Characteristics**:
- The `MMU` maintains dedicated Stage 2 TLBs (`itbStage2`, `dtbStage2`) [src/arch/arm/mmu.hh:78-79]().
- `WalkUnit` instances are flagged as `is_stage2` in configuration [src/arch/arm/ArmMMU.py:59]().
- During a Stage 1 walk, descriptor addresses are IPAs. These IPAs trigger a nested Stage 2 lookup/walk [src/arch/arm/table_walker.cc:2846]().

**Sources:** [src/arch/arm/mmu.hh:78-79](), [src/arch/arm/ArmMMU.py:51-93](), [src/arch/arm/table_walker.cc:2846]()

---

## Emulation Page Tables

The `EmulationPageTable` class [src/mem/page_table.hh:49-54]() provides a functional, software-managed page table used primarily in Syscall Emulation (SE) mode. It directly maps virtual addresses to physical addresses without simulating hardware page table walks.

- `map()`: Establishes a mapping from a virtual address to a physical address [src/mem/page_table.cc:48-71]().
- `lookup()`: Retrieves the physical address and flags for a given virtual address [src/mem/page_table.cc:132-139]().
- `translate()`: Performs a functional translation for a `Request` object [src/mem/page_table.cc:155-169]().

This emulation page table is distinct from the hardware page tables traversed by the `TableWalker` or `Walker` in Full System (FS) mode.

**Sources:** [src/mem/page_table.hh:49-54](), [src/mem/page_table.cc:48-71](), [src/mem/page_table.cc:132-139](), [src/mem/page_table.cc:155-169]()

---

## Walk Completion and TLB Insertion

### ARM Walk Completion

Upon completion, the `WalkUnit` populates a `TlbEntry` [src/arch/arm/pagetable.hh:232-544]() and inserts it into the TLB.

**TLB Entry Population** [src/arch/arm/table_walker.cc:2846]():
- `pfn`: Physical frame number extracted from the leaf descriptor.
- `size`: Determined by the lookup level and granule (e.g., 4KB, 2MB, 1GB).
- `permissions`: Accumulated from table and leaf descriptors (AP, XN, PXN bits).

**Partial Translations**: If the TLB is configured as a walk cache (`_walkCache`), intermediate table descriptors can be inserted into the TLB as partial entries [src/arch/arm/tlb.cc:111-133]().

**Sources:** [src/arch/arm/table_walker.cc:2846](), [src/arch/arm/tlb.cc:111-133]()

### RISC-V Walk Completion

After a successful walk, the `RiscvISA::WalkerState` constructs a `TlbEntry` and passes it back to the `RiscvISA::TLB` for insertion using `TLB::insert()` [src/arch/riscv/tlb.cc:153-184](). This entry contains the translated physical address, page size, and access permissions.

**Sources:** [src/arch/riscv/tlb.cc:153-184]()

---

## Statistics and Debug Support

### ARM Statistics and Debug

The `TableWalker` tracks performance via `TableWalkerStats` [src/arch/arm/table_walker.hh:1234-1291]():
- `instructionWalksS1` / `dataWalksS1`: Stage 1 walk counts [src/arch/arm/table_walker.cc:165-171]().
- `instructionWalksS2` / `dataWalksS2`: Stage 2 walk counts [src/arch/arm/table_walker.cc:168-174]().
- `walkWaitTime`: Time spent waiting for memory responses [src/arch/arm/table_walker.hh:1269]().

**Debug Flags**:
- `PageTableWalker`: Detailed logs of the walk state machine [src/arch/arm/table_walker.cc:53]().
- `TLBVerbose`: Logs TLB lookups and walk results [src/arch/arm/tlb.cc:53]().

**Sources:** [src/arch/arm/table_walker.hh:1234-1291](), [src/arch/arm/table_walker.cc:163-176]()

### RISC-V Statistics and Debug

The `RiscvISA::TLB` collects statistics related to page table walks, including read/write hits and misses [src/arch/riscv/tlb.hh:99-113](). The `PageTableWalker` debug flag [src/arch/riscv/pagetable_walker.cc:63]() can be enabled for detailed logging of the RISC-V page table walk process.

**Sources:** [src/arch/riscv/tlb.hh:99-113](), [src/arch/riscv/pagetable_walker.cc:63]()

---

