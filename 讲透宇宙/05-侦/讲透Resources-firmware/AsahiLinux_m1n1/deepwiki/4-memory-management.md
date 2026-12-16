<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 4 Memory Management · fetched 2026-11-16 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m1n1-raw.ld](m1n1-raw.ld)
- [m1n1.ld](m1n1.ld)
- [src/arm_cpu_regs.h](src/arm_cpu_regs.h)
- [src/dart.c](src/dart.c)
- [src/dart.h](src/dart.h)
- [src/dlmalloc/malloc_config.h](src/dlmalloc/malloc_config.h)
- [src/fb.c](src/fb.c)
- [src/fb.h](src/fb.h)
- [src/heapblock.c](src/heapblock.c)
- [src/iova.c](src/iova.c)
- [src/iova.h](src/iova.h)
- [src/libfdt/libfdt_env.h](src/libfdt/libfdt_env.h)
- [src/memory.c](src/memory.c)
- [src/memory.h](src/memory.h)
- [src/start.S](src/start.S)
- [sysinc/assert.h](sysinc/assert.h)
- [sysinc/errno.h](sysinc/errno.h)

</details>



## Purpose and Scope

This page provides an overview of memory management in m1n1, covering both physical and virtual memory subsystems. Memory management in m1n1 serves multiple purposes: supporting the bootloader's own execution, managing memory for guest operating systems in hypervisor mode, and handling hardware-specific memory mappings such as the display framebuffer and peripheral IOMMUs (DART).

For detailed information on specific subsystems:
- Physical memory allocation and the heap system: see [Physical Memory and Heap Allocation](#4.1)
- CPU virtual memory and MMU configuration: see [Virtual Memory (MMU)](#4.2)
- GPU memory and address translation: see [GPU Memory and Address Translation (UAT)](#8.3)
- Hypervisor stage-2 translation: see [Hypervisor Core (C Implementation)](#7.1)

## Memory Architecture Overview

m1n1 manages multiple memory layers. It starts in a flat physical address space and transitions to a managed virtual memory environment. The system integrates standard heap allocation via `dlmalloc` with low-level page table management for the CPU and peripheral devices.

### Memory Management Entity Mapping

The following diagram bridges the high-level memory concepts to the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Core Allocators"
        HB["heapblock_alloc()<br/>src/heapblock.c"]
        DLM["dlmalloc / sbrk()<br/>src/dlmalloc/malloc_config.h"]
        IOVA["iova_alloc()<br/>src/iova.c"]
    end
    
    subgraph "Translation Systems"
        MMU["mmu_init()<br/>src/memory.c"]
        FB["mmu_map_framebuffer()<br/>src/memory.c"]
        DART["dart_init()<br/>src/dart.c"]
    end
    
    subgraph "Data Structures"
        PTE["Page Table Entries<br/>PTE_BLOCK, PTE_TABLE<br/>src/memory.h"]
        FBT["fb_t<br/>src/fb.h"]
        DDEV["dart_dev_t<br/>src/dart.h"]
    end

    DLM -- "uses" --> HB
    MMU -- "configures" --> PTE
    FB -- "updates" --> FBT
    DART -- "manages" --> DDEV
    DDEV -- "uses" --> IOVA
```

**Sources:** [src/memory.c:71-77](), [src/heapblock.c:30-35](), [src/dlmalloc/malloc_config.h:31-37](), [src/memory.h:21-25](), [src/fb.h:10-18](), [src/dart.c:196-213](), [src/iova.c:138-140]()

## Physical Memory and Heap

Physical memory is established during boot using parameters from the Apple Device Tree (ADT) and boot arguments. m1n1 implements a multi-tier allocation strategy:

1.  **Heapblock Allocator**: A simple, non-freeing allocator that serves as the backend for `dlmalloc` [src/heapblock.c:9-16](). It starts at the `top_of_kernel_data` provided by the previous boot stage [src/heapblock.c:22-25]().
2.  **dlmalloc Integration**: The standard `malloc()` and `free()` functions are provided by `dlmalloc`, which calls `sbrk()` to request more memory from the `heapblock` allocator [src/dlmalloc/malloc_config.h:31-37]().
3.  **IOVA Domain**: For peripherals, m1n1 manages an Input/Output Virtual Address space using an `iova_domain` which tracks free blocks for DART mappings [src/iova.c:14-18](), [src/iova.c:138-169]().

For details, see [Physical Memory and Heap Allocation](#4.1).

**Sources:** [src/heapblock.c:1-45](), [src/dlmalloc/malloc_config.h:1-38](), [src/iova.c:8-18]()

## Virtual Memory (MMU)

The m1n1 MMU implementation handles the configuration of the ARMv8-A translation regime. It supports both 4KB and 16KB page granules depending on the SoC generation [src/memory.c:61-82]().

### Address Space Layout
m1n1 uses a simplified page table structure where a giant L1 table covers the entire virtual space, with L2 and L3 tables created on demand [src/memory.c:91-121]().

```mermaid
graph LR
    subgraph "CPU Translation (EL1/EL2)"
        VA["Virtual Address"]
        L1["L1 Table<br/>Concatenated"]
        L2["L2 Table<br/>Blocks/Tables"]
        L3["L3 Table<br/>Pages"]
        PA["Physical Address"]
    end

    subgraph "DART Translation (IOMMU)"
        IOVA["IO Virtual Address"]
        DL1["DART L1"]
        DL2["DART L2"]
        DPA["Physical Address"]
    end

    VA --> L1
    L1 --> L2
    L2 --> L3
    L3 --> PA
    IOVA --> DL1
    DL1 --> DL2
    DL2 --> DPA
```

### Memory Attributes and Permissions
Memory regions are mapped with specific attributes defined in the Memory Attribute Indirection Register (MAIR), including `NORMAL`, `DEVICE_nGnRnE`, and `DEVICE_nGnRE` [src/memory.h:46-51](). Permissions are managed via `PTE` flags such as `PTE_AP_RO` (Read-Only) and `PTE_PXN` (Privileged Execute Never) [src/memory.h:28-31]().

For details, see [Virtual Memory (MMU)](#4.2).

**Sources:** [src/memory.c:169-183](), [src/memory.h:21-51](), [src/dart.c:121-122]()

## Framebuffer Management

The framebuffer is a specialized memory region used for the system console and boot logo. It is represented by the `fb_t` structure [src/fb.h:10-18]().

| Field | Description |
|-------|-------------|
| `ptr` | Pointer to the software-side shadow framebuffer |
| `hwptr` | Pointer to the actual hardware-mapped framebuffer |
| `stride` | Stride in pixels |
| `size` | Total size in bytes |

The function `mmu_map_framebuffer()` is used to ensure the display region is correctly mapped in the CPU's page tables with appropriate caching attributes [src/memory.c:1580-1588](). Framebuffer updates often involve copying from the shadow buffer to hardware memory using `memcpy128` for performance [src/fb.c:78-81]().

**Sources:** [src/fb.h:10-18](), [src/fb.c:78-81](), [src/memory.c:1580-1588]()

## DART (IOMMU) Management

Peripherals on Apple Silicon use the DART (Device Address Resolution Table) IOMMU. m1n1 provides a driver to manage these mappings, allowing devices to access system memory through an IOVA space [src/dart.c:196-213]().

- `dart_init`: Initializes a DART instance for a specific device [src/dart.c:196]().
- `dart_map`: Maps a physical buffer into the device's IOVA space [src/dart.c:230]().
- `dart_tlb_invalidate`: Ensures hardware TLBs are synchronized after page table updates [src/dart.c:124-146]().

**Sources:** [src/dart.c:1-213](), [src/dart.h:13-33]()

## Cache Maintenance

m1n1 provides a set of cache maintenance primitives to ensure coherency between the CPU, memory, and peripherals. These are implemented as range-based operations using ARM instructions like `dc civac` (Clean and Invalidate Data Cache by VA to PoC) [src/memory.c:19-43]().

- `ic_ivau_range`: Instruction cache invalidate to PoU.
- `dc_civac_range`: Data cache clean and invalidate to PoC.
- `dc_zva_range`: Zero a range of memory using cache blocks.

**Sources:** [src/memory.c:19-43](), [src/memory.h:59-64]()

---

