<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page ARM Memory Management · fetched 2026-11-19 -->

# ARM Memory Management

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
- [src/dev/arm/SMMUv3.py](src/dev/arm/SMMUv3.py)
- [src/dev/arm/amba.hh](src/dev/arm/amba.hh)
- [src/dev/arm/smmu_v3.cc](src/dev/arm/smmu_v3.cc)
- [src/dev/arm/smmu_v3.hh](src/dev/arm/smmu_v3.hh)
- [src/dev/arm/smmu_v3_caches.cc](src/dev/arm/smmu_v3_caches.cc)
- [src/dev/arm/smmu_v3_caches.hh](src/dev/arm/smmu_v3_caches.hh)
- [src/dev/arm/smmu_v3_cmdexec.cc](src/dev/arm/smmu_v3_cmdexec.cc)
- [src/dev/arm/smmu_v3_cmdexec.hh](src/dev/arm/smmu_v3_cmdexec.hh)
- [src/dev/arm/smmu_v3_defs.cc](src/dev/arm/smmu_v3_defs.cc)
- [src/dev/arm/smmu_v3_defs.hh](src/dev/arm/smmu_v3_defs.hh)
- [src/dev/arm/smmu_v3_deviceifc.cc](src/dev/arm/smmu_v3_deviceifc.cc)
- [src/dev/arm/smmu_v3_deviceifc.hh](src/dev/arm/smmu_v3_deviceifc.hh)
- [src/dev/arm/smmu_v3_events.cc](src/dev/arm/smmu_v3_events.cc)
- [src/dev/arm/smmu_v3_transl.cc](src/dev/arm/smmu_v3_transl.cc)
- [src/dev/arm/smmu_v3_transl.hh](src/dev/arm/smmu_v3_transl.hh)

</details>





## Purpose and Scope

This document describes the ARM Memory Management Unit (MMU) implementation in gem5, covering Translation Lookaside Buffers (TLBs), page table walking, address translation, and TLB invalidation mechanisms. It focuses on the virtual-to-physical address translation infrastructure for ARM ISA in both AArch32 and AArch64 states.

For information about TLB hierarchy in the broader memory system context, see [5.3](). For ARM ISA-specific system registers and state management, see [6.1.1](). For fault handling during translation, see [6.1.3]().

---

## Overview

The ARM memory management system in gem5 implements hardware-assisted virtual memory translation following the ARM architecture specification. The system consists of three primary components:

1.  **TLB (Translation Lookaside Buffer)** - Caches recently used virtual-to-physical address translations.
2.  **TableWalker** - Performs page table walks when TLB misses occur.
3.  **MMU (Memory Management Unit)** - Coordinates translation requests, manages TLB hierarchies, and enforces access permissions.

### System Architecture Diagram

The following diagram bridges the architectural components to their specific C++ class implementations.

```mermaid
graph TB
    subgraph "CPU_Request"
        CPU["CPU Core"]
        VA["Virtual Address<br/>va, asid, mode"]
    end
    
    subgraph "MMU_Coordination"
        MMU["MMU class<br/>src/arch/arm/mmu.hh"]
        S1State["s1State: CachedState<br/>Stage 1 context"]
        S2State["s2State: CachedState<br/>Stage 2 context"]
    end
    
    subgraph "TLB_Hierarchy"
        ITBL1["itb: ArmISA::TLB<br/>L1 Instruction"]
        DTBL1["dtb: ArmISA::TLB<br/>L1 Data"]
        L2Shared["l2_shared: ArmISA::TLB<br/>L2 Unified"]
        Stage2ITB["itbStage2: ArmISA::TLB"]
        Stage2DTB["dtbStage2: ArmISA::TLB"]
    end
    
    subgraph "Table_Walking"
        TableWalker["TableWalker<br/>src/arch/arm/table_walker.hh"]
        WalkUnits["WalkUnit instances<br/>- instruction<br/>- data<br/>- unified<br/>- stage2"]
        Port["Port<br/>Memory access"]
    end
    
    subgraph "Memory"
        PageTables["Page Tables<br/>in DRAM"]
    end
    
    CPU --> VA
    VA --> MMU
    MMU --> S1State
    MMU --> S2State
    MMU --> ITBL1
    MMU --> DTBL1
    MMU --> Stage2ITB
    MMU --> Stage2DTB
    
    ITBL1 --> L2Shared
    DTBL1 --> L2Shared
    
    L2Shared -->|miss| TableWalker
    ITBL1 -->|miss| TableWalker
    DTBL1 -->|miss| TableWalker
    
    TableWalker --> WalkUnits
    WalkUnits --> Port
    Port --> PageTables
    
    PageTables -->|descriptor| WalkUnits
    WalkUnits -->|TlbEntry| L2Shared
```

**Sources:** [src/arch/arm/mmu.hh:67-181](), [src/arch/arm/tlb.hh:104-210](), [src/arch/arm/table_walker.hh:70-142](), [src/arch/arm/ArmMMU.py:96-131]()

---

## TLB Structure and Organization

### TlbEntry Format

The `TlbEntry` structure represents a single TLB entry, storing both the translation mapping and associated metadata. It is derived from `ReplaceableEntry` to support gem5's replacement policies.

| Field | Type | Description |
| :--- | :--- | :--- |
| `pfn` | `Addr` | Physical Frame Number (output address) |
| `vpn` | `Addr` | Virtual Page Number (input address) |
| `size` | `Addr` | Page size minus 1 |
| `N` | `uint8_t` | Number of bits in page size (log2) |
| `asid` | `uint16_t` | Address Space Identifier |
| `vmid` | `vmid_t` | Virtual Machine Identifier (Stage 2) |
| `regime` | `TranslationRegime` | Translation regime (EL10, EL20, EL2, EL3) |
| `partial` | `bool` | Caches intermediate table descriptor |
| `ap` | `uint8_t` | Access permission bits |
| `xn` | `bool` | Execute Never flag |
| `global` | `bool` | Global translation (ASID-independent) |
| `ss` | `SecurityState` | Security state of translation regime |

**Sources:** [src/arch/arm/pagetable.hh:234-346]()

### TLB Class Implementation

The `TLB` class manages an internal `Table` which inherits from `AssociativeCache<TlbEntry>`. This allows the TLB to reuse gem5's standard cache indexing and replacement infrastructure.

```mermaid
graph LR
    subgraph "TLB_Class_Entities"
        Table["Table: AssociativeCache<TlbEntry>"]
        IndexPolicy["indexing_policy<br/>TLBSetAssociative"]
        ReplPolicy["replacement_policy<br/>LRURP"]
        
        Lookup["TLB::lookup(Lookup lookup_data)"]
        MultiLookup["TLB::multiLookup(Lookup lookup_data)"]
        Insert["TLB::insert(Lookup, TlbEntry)"]
        Flush["TLB::flush(TLBIOp)"]
    end
    
    subgraph "Lookup_Process"
        Key["KeyType<br/>- va<br/>- asn<br/>- vmid<br/>- ss"]
        PageSizes["observedPageSizes<br/>std::set<Addr>"]
        FindEntry["Table::findEntry()"]
    end
    
    Key --> PageSizes
    PageSizes --> FindEntry
    FindEntry --> Table
    Table --> IndexPolicy
    Table --> ReplPolicy
    
    Lookup --> Key
    MultiLookup --> Lookup
```

**Sources:** [src/arch/arm/tlb.hh:104-129](), [src/arch/arm/tlb.cc:61-92](), [src/arch/arm/tlb.cc:148-205]()

### Multi-Level TLB Hierarchy

The `multiLookup` method facilitates searching through the TLB hierarchy. If a lookup misses in the current level, it calls `nextLevel()->multiLookup()`. On a hit in a lower level, the entry is promoted (inserted) into the current level via `checkPromotion`.

**Sources:** [src/arch/arm/tlb.cc:207-278](), [src/arch/arm/ArmMMU.py:102-115]()

---

## Page Table Formats

ARM supports multiple page table descriptor formats depending on the architecture state and configuration. gem5 uses a class hierarchy to model these descriptors.

### Descriptor Format Classes

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        Base["DescriptorBase<br/>arch/arm/table_walker.hh"]
        L1Desc["L1Descriptor<br/>Short format (32-bit)"]
        L2Desc["L2Descriptor<br/>Short format (32-bit)"]
        LongDesc["LongDescriptor<br/>LPAE/AArch64 (64-bit)"]
    end
    
    subgraph "L1Descriptor_Types"
        L1PageTable["PageTable: 0b01"]
        L1Section["Section: 0b10"]
    end
    
    subgraph "LongDescriptor_Types"
        LongBlock["Block: 0b01"]
        LongTable["Table: 0b11"]
        LongPage["Page: 0b11"]
    end
    
    Base --> L1Desc
    Base --> L2Desc
    Base --> LongDesc
    
    L1Desc --> L1PageTable
    L1Desc --> L1Section
    
    LongDesc --> LongBlock
    LongDesc --> LongTable
    LongDesc --> LongPage
```

**Sources:** [src/arch/arm/table_walker.hh:76-103](), [src/arch/arm/table_walker.hh:105-230](), [src/arch/arm/table_walker.hh:445-560]()

### Page Table Operations

The `PageTableOps` interface defines the behavior for different translation granules (4KB, 16KB, 64KB).

| Granule | Class | Typical Use |
| :--- | :--- | :--- |
| **4 KB** | `V8PageTableOps4k` | Default AArch64 |
| **16 KB** | `V8PageTableOps16k` | Optional AArch64 |
| **64 KB** | `V8PageTableOps64k` | Large memory systems |
| **LPAE** | `V7LPageTableOps` | AArch32 with LPAE |

**Sources:** [src/arch/arm/pagetable.hh:94-168]()

---

## Address Translation Process

### MMU Cached State

The `MMU` class maintains `CachedState` objects (`s1State` and `s2State`) to avoid redundant register reads during translation. These states are invalidated via `invalidateMiscReg()` when system registers change.

**Sources:** [src/arch/arm/mmu.hh:128-179](), [src/arch/arm/mmu.cc:199-204]()

### Translation Flow

1.  **Request Initialization**: `translateFunctional` or timing translation starts.
2.  **State Update**: `updateMiscReg` refreshes the cached translation regime and privilege levels.
3.  **TLB Lookup**: `getTlb` selects the correct TLB (Stage 1 vs Stage 2, Instruction vs Data) and performs a `multiLookup`.
4.  **Table Walk**: On a TLB miss, `TableWalker::walk()` is invoked.
5.  **Permission Check**: `checkPermissions` (32-bit) or `checkPermissions64` (64-bit) validates access.

**Sources:** [src/arch/arm/mmu.cc:166-185](), [src/arch/arm/mmu.cc:213-365]()

---

## Table Walker Architecture

### WalkUnit Management

The `TableWalker` contains a pool of `WalkUnit` objects. It selects an available unit using `getAvailableWalk` based on the translation mode (Execute/Read/Write) and stage.

**Sources:** [src/arch/arm/table_walker.hh:70-74](), [src/arch/arm/table_walker.cc:113-128]()

### Walk State Machine

Each walk is managed by a `WalkerState` object. It handles the transition between lookup levels (L0-L3) and memory access completion.

```mermaid
graph TB
    subgraph "Walk_State_Machine"
        Start["TableWalker::walk()"]
        Fetch["WalkUnit::fetchDescriptor()"]
        Process["WalkerState::doLongDescriptor()"]
        Next{"Is Leaf?"}
        Leaf["Insert into TLB"]
        Table["Compute Next Level"]
    end
    
    Start --> Fetch
    Fetch --> Process
    Process --> Next
    Next -->|Yes| Leaf
    Next -->|No| Table
    Table --> Fetch
```

**Sources:** [src/arch/arm/table_walker.cc:144-210](), [src/arch/arm/table_walker.cc:1000-1338]()

---

## TLB Invalidation (TLBI)

TLB invalidations are implemented as `TLBIOp` objects. These operations are either executed locally or broadcast to all threads in the system.

### TLBI Execution Flow

1.  **Instruction Execution**: An ISA instruction (e.g., `TLBI VMALLE1`) creates a `TLBIOp` instance.
2.  **Broadcast**: If the instruction is "Inner Shareable" (IS), `broadcast()` is called to iterate over all `ThreadContext` objects in the system.
3.  **Flush Coordination**: The `MMU::flush()` method is called with the `TLBIOp`.
4.  **Entry Matching**: Each TLB iterates over its entries, calling `tlbi_op.match(entry, vmid)`.

**Sources:** [src/arch/arm/tlbi_op.hh:57-114](), [src/arch/arm/tlbi_op.cc:48-67](), [src/arch/arm/mmu.cc:208-216]()

### Match Criteria

The `matchEntry` function varies by operation:
*   `TLBIALL`: Matches by security state and VMID.
*   `TLBIASID`: Matches by security state, VMID, and ASID.
*   `TLBIMVA`: Matches by security state, VMID, ASID, and Virtual Address.

**Sources:** [src/arch/arm/tlbi_op.cc:70-75](), [src/arch/arm/tlbi_op.cc:157-163]()

---

## Stage 1 and Stage 2 Translation

gem5 supports the full ARM virtualization flow:
*   **Stage 1**: Virtual Address (VA) to Intermediate Physical Address (IPA). Managed by `itb` and `dtb`.
*   **Stage 2**: IPA to Physical Address (PA). Managed by `itbStage2` and `dtbStage2`.

The `MMU` coordinates these by checking `stage2Req` in the `CachedState`. If Stage 2 is required, a Stage 1 walk result (IPA) triggers a nested Stage 2 lookup or walk.

**Sources:** [src/arch/arm/mmu.hh:164-175](), [src/arch/arm/mmu.cc:150-164](), [src/arch/arm/ArmMMU.py:110-117]()

---

## SMMUv3

The System Memory Management Unit (SMMU) is a hardware unit that performs address translation for I/O devices. gem5 implements SMMUv3, which supports both Stage 1 and Stage 2 translations for device requests.

### SMMUv3 Translation Process

The `SMMUTranslationProcess` class [src/dev/arm/smmu_v3_transl.hh]() handles the translation of device requests.

```mermaid
graph TD
    subgraph "SMMUv3 Translation Flow"
        DeviceRequest["Device Request<br/>(PacketPtr)"]
        SMMUTranslRequest["SMMUTranslRequest::fromPacket()"]
        SMMUTranslationProcess["SMMUTranslationProcess::main()"]
        SMMUDisabled{"SMMU Disabled?"}
        Bypass["bypass()"]
        MicroTLBLookup{"Micro TLB Lookup?"}
        IFCTLBLookup{"IFC TLB Lookup?"}
        HazardCheck{"Hazard 4k Check?"}
        SMMUTranslation["smmuTranslation()"]
        IFCTLBUpdate["ifcTLBUpdate()"]
        CompleteTranslation["completeTransaction()"]
    end

    DeviceRequest --> SMMUTranslRequest
    SMMUTranslRequest --> SMMUTranslationProcess
    SMMUTranslationProcess --> SMMUDisabled
    SMMUDisabled -- Yes --> Bypass
    SMMUDisabled -- No --> MicroTLBLookup
    Bypass --> CompleteTranslation
    MicroTLBLookup -- No --> IFCTLBLookup
    MicroTLBLookup -- Yes --> CompleteTranslation
    IFCTLBLookup -- No --> HazardCheck
    IFCTLBLookup -- Yes --> CompleteTranslation
    HazardCheck -- Yes --> HazardHold["hazard4kHold()"]
    HazardHold --> IFCTLBLookup
    HazardCheck -- No --> SMMUTranslation
    SMMUTranslation --> IFCTLBUpdate
    IFCTLBUpdate --> CompleteTranslation
```

**Sources:** [src/dev/arm/smmu_v3_transl.hh](), [src/dev/arm/smmu_v3_transl.cc:53-68](), [src/dev/arm/smmu_v3_transl.cc:140-207]()

The `SMMUTranslationProcess` manages the translation lifecycle, including:
*   **Request Initialization**: `SMMUTranslRequest::fromPacket()` converts a memory `PacketPtr` into an SMMU-specific translation request [src/dev/arm/smmu_v3_transl.cc:53-68]().
*   **SMMU Enablement Check**: If the SMMU is disabled (`CR0_SMMUEN_MASK` not set), the request is bypassed [src/dev/arm/smmu_v3_transl.cc:167-172]().
*   **TLB Lookups**: The process attempts lookups in a micro-TLB (`microTLBLookup`) and the main SMMU TLB (`ifcTLBLookup`) [src/dev/arm/smmu_v3_transl.cc:197-202]().
*   **Hazard Management**: `hazard4kCheck()` and `hazard4kRegister()` are used to detect and manage hazards related to concurrent translations on the same 4KB page [src/dev/arm/smmu_v3_transl.cc:180-184]().
*   **Page Table Walk**: If TLB lookups miss, `smmuTranslation()` performs a page table walk to resolve the address.
*   **TLB Update**: On a successful walk, `ifcTLBUpdate()` inserts the new translation into the SMMU TLB [src/dev/arm/smmu_v3_transl.cc:188-189]().

**Sources:** [src/dev/arm/smmu_v3_transl.cc:86-111](), [src/dev/arm/smmu_v3_transl.cc:114-119](), [src/dev/arm/smmu_v3_transl.cc:121-137]()

---

