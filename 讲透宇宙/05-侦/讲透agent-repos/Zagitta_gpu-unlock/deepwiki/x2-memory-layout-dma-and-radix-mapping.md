<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · extra page Memory Layout, DMA and Radix Mapping · fetched 2026-11-19 -->

# Memory Layout, DMA and Radix Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/layout_610.c](kernel/gpu_unlock/layout_610.c)
- [kernel/gpu_unlock/layout_610.h](kernel/gpu_unlock/layout_610.h)
- [kernel/gpu_unlock/prep_610.c](kernel/gpu_unlock/prep_610.c)
- [kernel/gpu_unlock/prep_610.h](kernel/gpu_unlock/prep_610.h)

</details>



This page documents section 2.3.2 of the `gpu-unlock` kernel module architecture. The scope covers register-based discovery of framebuffer size, VGA workspace, and MMU lock bounds (comparing Turing vs. Ampere behavior), DMA mask handling, coherent buffer allocation, and the multi-level radix page table plan implemented in `prep_610.c` and `layout_610.c`.

---

## 1. Framebuffer Size, VGA Workspace and MMU Lock Bounds

Before configuring memory regions, the transaction engine establishes hardware boundaries using register values and inputs gathered into `struct gpu_unlock_layout_in` [kernel/gpu_unlock/layout_610.h:17-27](). This structure captures:
* `usable_fb`: The total usable framebuffer size discovered from GPU registers [kernel/gpu_unlock/layout_610.h:18]().
* `vga_base`: The base offset of the VGA workspace, which acts as an initial top boundary limit [kernel/gpu_unlock/layout_610.h:19]().
* `mmu_lock_valid` and `mmu_lock_low`: Architecture-specific MMU lock bounds (differentiating Turing vs. Ampere hardware constraints) that further restrict the reserved top region if active [kernel/gpu_unlock/layout_610.h:20-21]().
* Asset and reservation sizes (`frts_size`, `boot_size`, `image_size`, `nonwpr_size`, `heap_request`) [kernel/gpu_unlock/layout_610.h:22-26]().

Sources: [kernel/gpu_unlock/layout_610.h:17-27]()

---

## 2. Layout Computation Engine (`layout_610.c`)

The core deterministic memory partitioning logic resides in `gpu_unlock_layout()`, which calculates precise offsets and sizes for the Write-Protected Region (WPR), FRTS, boot loaders, GSP firmware, heaps, and non-WPR areas [kernel/gpu_unlock/layout_610.c:41-108]().

### Arithmetic and Alignment Helpers
The layout engine relies on strict alignment and underflow-guarded subtraction helpers to prevent boundary violations:
* `align_down()`: Aligns a value down to the nearest power-of-two boundary [kernel/gpu_unlock/layout_610.c:11-17]().
* `align_up()`: Aligns a value up, checking for potential overflow conditions [kernel/gpu_unlock/layout_610.c:19-31]().
* `sub_u64()`: Performs safe subtraction with range validation [kernel/gpu_unlock/layout_610.c:33-39]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Inputs["Layout Inputs & MMU Bounds"] --> LayoutEngine["Layout Computation Engine"]
        LayoutEngine --> OutputLayout["Memory Partition Offsets"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        InStruct["gpu_unlock_layout_in"] --> Func["gpu_unlock_layout"]
        Func --> AD["align_down"]
        Func --> AU["align_up"]
        Func --> SUB["sub_u64"]
        SUB --> OutStruct["gpu_unlock_layout_out"]
    end

    Inputs -.-> InStruct
    LayoutEngine -.-> Func
    OutputLayout -.-> OutStruct

    Sources: [kernel/gpu_unlock/layout_610.c:11-108](), [kernel/gpu_unlock/layout_610.h:17-39]()
```

### Partitioning Workflow

```mermaid
graph TD
    Start["gpu_unlock_layout_in"] --> Check{"Validate Inputs"}
    Check --> Reserved["Calculate reserved_top from vga_base / mmu_lock"]
    Reserved --> WprEnd["align_down(reserved, 128KB) -> wpr_end"]
    WprEnd --> Frts["sub_u64(wpr_end, frts_size) -> frts_offset"]
    Frts --> Boot["sub_u64 & align_down(4KB) -> boot_offset"]
    Boot --> Gsp["sub_u64 & align_down(64KB) -> gsp_offset"]
    Gsp --> Heap["align_up(heap_request) & sub -> heap_offset"]
    Heap --> WprStart["sub_u64(heap_offset, meta) -> wpr_start"]
    WprStart --> NonWpr["sub_u64(wpr_start, nonwpr) -> nonwpr_start"]
    NonWpr --> Output["Populate gpu_unlock_layout_out"]

    Sources: [kernel/gpu_unlock/layout_610.c:41-108]()
```

Sources: [kernel/gpu_unlock/layout_610.c:11-108](), [kernel/gpu_unlock/layout_610.h:17-39]()

---

## 3. DMA Mask Handling and Coherent Buffer Allocation

Once the memory layout is planned, the transaction engine configures the appropriate DMA masks and allocates coherent buffers to stage firmware blobs, boot headers, and signature structures. 

Coherent buffers are allocated via helper wrappers around `dma_alloc_coherent()`, tracking allocation sizes and device DMA addresses (`struct unlock_transaction_page`) to ensure proper mapping and subsequent teardown during transaction unwinding [kernel/gpu_unlock/prep_610.h:61-67]().

Sources: [kernel/gpu_unlock/prep_610.h:61-67]()

---

## 4. Multi-Level Radix Page Table Plan (`prep_610.c`)

To support page-level remapping and secure translation structures required during the unlock sequence, `prep_610.c` implements a multi-level radix page table planner via `gpu_unlock_radix_plan()` and page formatting via `gpu_unlock_radix_page()` [kernel/gpu_unlock/prep_610.c:125-151,208-221]().

### Radix Planning Algorithm
The radix plan computes a 4-level page table hierarchy mapping data bytes to 4KB radix pages (`GU_RADIX_PAGE`) [kernel/gpu_unlock/prep_610.h:22]():
* Level 3 leaf page count is derived from total data size: `pages[3] = (size + GU_RADIX_PAGE - 1) >> 12;` [kernel/gpu_unlock/prep_610.c:136]()
* Upper levels are computed iteratively with 9-bit fanout branching: `pages[level - 1] = ((pages[level] - 1) >> 9) + 1;` [kernel/gpu_unlock/prep_610.c:137-138]()
* The planner validates that the root table fits into a single page (`pages[0] == 1`) and calculates total table bytes and data bytes [kernel/gpu_unlock/prep_610.c:139-150]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        DataSize["Target Data Size"] --> RadixPlanner["Radix Tree Planner"]
        RadixPlanner --> TablePlan["Table Pages & Layout Plan"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SizeArg["u64 size"] --> PlanFunc["gpu_unlock_radix_plan"]
        PlanFunc --> Calc["Compute pages[4] / levels"]
        Calc --> PageFunc["gpu_unlock_radix_page"]
        PageFunc --> PlanStruct["gpu_unlock_radix_plan struct"]
    end

    DataSize -.-> SizeArg
    RadixPlanner -.-> PlanFunc
    TablePlan -.-> PlanStruct

    Sources: [kernel/gpu_unlock/prep_610.c:125-151,208-221](), [kernel/gpu_unlock/prep_610.h:46-51]()
```

### Radix Page Population
Individual radix table pages are serialized using `gpu_unlock_radix_page()`, which takes an array of child device DMA addresses (never CPU pointers) and packs them into a 4096-byte buffer [kernel/gpu_unlock/prep_610.c:208-221]().

Sources: [kernel/gpu_unlock/prep_610.c:125-151,208-221](), [kernel/gpu_unlock/prep_610.h:22,46-51,72-73]()

---

