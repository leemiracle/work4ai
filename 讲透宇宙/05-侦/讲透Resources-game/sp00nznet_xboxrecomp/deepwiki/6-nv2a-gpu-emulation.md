<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 6 NV2A GPU Emulation · fetched 2026-11-16 -->

# NV2A GPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/d3d8_swizzle.h](src/d3d/d3d8_swizzle.h)
- [src/nv2a/CMakeLists.txt](src/nv2a/CMakeLists.txt)
- [src/nv2a/README.md](src/nv2a/README.md)
- [src/nv2a/nv2a_core.c](src/nv2a/nv2a_core.c)
- [src/nv2a/nv2a_regs.h](src/nv2a/nv2a_regs.h)
- [src/nv2a/nv2a_state.h](src/nv2a/nv2a_state.h)

</details>



The `xbox_nv2a` library provides a register-level simulation of the Xbox NV2A GPU, a custom NVIDIA chip derived from the GeForce 3/4 architecture [src/nv2a/README.md:3-3](). This library is adapted from the [xemu](https://github.com/xemu-project/xemu) project to work in a standalone environment without a full QEMU system emulation [src/nv2a/nv2a_core.c:4-9]().

The emulation layer serves two primary purposes:
1.  **Hardware State Tracking**: Maintaining the internal state of GPU registers (PMC, PGRAPH, PFIFO, etc.) to satisfy game code that polls or writes to hardware directly [src/nv2a/nv2a_state.h:73-156]().
2.  **Command Interception**: Capturing GPU commands submitted via MMIO or Push Buffers and routing them to the high-level D3D11 translation layer [src/nv2a/README.md:174-184]().

### NV2A System Architecture

The NV2A is organized into several functional blocks, each mapped to a specific range within the `0xFD000000` MMIO window [src/nv2a/README.md:46-68]().

#### System-to-Code Entity Map
The following diagram maps physical GPU components to their corresponding structures and handlers in the `xbox_nv2a` library.

```mermaid
graph TD
    subgraph "Hardware MMIO Space (0xFD000000)"
        PMC_REG["PMC (0x0000)"]
        PFIFO_REG["PFIFO (0x2000)"]
        PTIMER_REG["PTIMER (0x9000)"]
        PGRAPH_REG["PGRAPH (0x400000)"]
    end

    subgraph "xbox_nv2a Library"
        NV2A_STATE["struct NV2AState"]
        BLOCK_TABLE["blocktable [NV_NUM_BLOCKS]"]
        
        subgraph "Handlers (nv2a_core.c)"
            PMC_H["pmc_read / pmc_write"]
            PFIFO_H["pfifo_read / pfifo_write"]
            PTIMER_H["ptimer_read / ptimer_write"]
            PGRAPH_H["pgraph_read / pgraph_write"]
        end
    end

    PMC_REG -->|Dispatch| BLOCK_TABLE
    PFIFO_REG -->|Dispatch| BLOCK_TABLE
    PTIMER_REG -->|Dispatch| BLOCK_TABLE
    PGRAPH_REG -->|Dispatch| BLOCK_TABLE

    BLOCK_TABLE --> PMC_H
    BLOCK_TABLE --> PFIFO_H
    BLOCK_TABLE --> PTIMER_H
    BLOCK_TABLE --> PGRAPH_H

    PMC_H <--> NV2A_STATE
    PFIFO_H <--> NV2A_STATE
    PTIMER_H <--> NV2A_STATE
    PGRAPH_H <--> NV2A_STATE
```
**Sources:** [src/nv2a/nv2a_state.h:73-169](), [src/nv2a/nv2a_core.c:98-233](), [src/nv2a/README.md:46-68]()

---

### Core Components

#### NV2A Core and Hardware Blocks
The core of the library manages the lifecycle of the GPU state via `nv2a_init_standalone` [src/nv2a/nv2a_state.h:223-224](). It handles interrupt aggregation through `nv2a_update_irq`, which collects pending bits from sub-engines (like `PFIFO` or `PGRAPH`) and asserts the master `PMC` interrupt [src/nv2a/nv2a_core.c:30-58](). 

Each hardware block (e.g., `PTIMER` for high-resolution timing or `PCRTC` for display) has a dedicated set of registers defined in `nv2a_regs.h` [src/nv2a/nv2a_regs.h:37-143]().

For details on individual block implementations and the dispatch table, see **[NV2A Core and Hardware Blocks](#6.1)**.

#### MMIO Hooking and Interception
Because the recompiled game code expects to perform direct memory-mapped I/O (MMIO) to addresses like `0xFD000000`, the emulator uses a **Vectored Exception Handler (VEH)** to intercept these accesses [src/nv2a/nv2a_mmio_hook.c:12-13](). When the game triggers an `EXCEPTION_ACCESS_VIOLATION`, the handler decodes the x86-64 instruction and redirects the operation to `nv2a_mmio_read` or `nv2a_mmio_write` [src/nv2a/README.md:147-162]().

For details on the VEH integration and instruction decoding, see **[MMIO Hooking and VEH Integration](#6.2)**.

---

### GPU Command Pipeline

The relationship between the low-level register emulation and the high-level graphics translation is bridged by the **Push Buffer** and **PGRAPH** method dispatch.

#### Command Dispatch Flow
```mermaid
sequenceDiagram
    participant Game as "Recompiled Game Code"
    participant VEH as "VEH Interceptor (nv2a_mmio_hook.c)"
    participant Core as "NV2A Core (nv2a_core.c)"
    participant D3D11 as "D3D11 Translator (nv2a_pgraph_d3d11.c)"

    Game->>VEH: Write to NV_PFIFO_CACHE1_DMA_PUT
    VEH->>Core: pfifo_write()
    Core->>Core: Parse Push Buffer Commands
    Core->>Core: pgraph_method(method, param)
    Core->>D3D11: pgraph_method_d3d11(method, param)
    D3D11->>D3D11: Update D3D11 State / Draw Call
```
**Sources:** [src/nv2a/README.md:176-184](), [src/nv2a/nv2a_core.c:753-764](), [src/nv2a/nv2a_pgraph_d3d11.c:26-35]()

### Texture Swizzling
While the NV2A operates on raw memory, Xbox textures are often stored in a "swizzled" (Morton order/Z-order curve) layout to improve cache locality [src/d3d/d3d8_swizzle.h:4-6](). The emulation library provides utilities like `xbox_unswizzle_rect` to convert these textures into the linear row-major format required by modern APIs like D3D11 [src/d3d/d3d8_swizzle.h:136-172]().

**Key Swizzle Constants:**
| Format Type | Behavior |
| :--- | :--- |
| **Uncompressed** | Uses Morton interleaving of X/Y bits [src/d3d/d3d8_swizzle.h:12-15]() |
| **Non-Square** | Uses masking to "fold" the pattern within power-of-2 tiles [src/d3d/d3d8_swizzle.h:67-70]() |
| **Compressed (DXT)** | Not swizzled; uses standard 4x4 block layout [src/d3d/d3d8_swizzle.h:20-21]() |

**Sources:** [src/d3d/d3d8_swizzle.h:1-172]()

---

