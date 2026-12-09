<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Scaling Graph and Operations System · fetched 2026-12-09 -->

# Scaling Graph and Operations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [compat/android/math.h](compat/android/math.h)
- [compat/windows/makedef](compat/windows/makedef)
- [doc/Makefile](doc/Makefile)
- [doc/examples/Makefile](doc/examples/Makefile)
- [ffbuild/common.mak](ffbuild/common.mak)
- [ffbuild/library.mak](ffbuild/library.mak)
- [libavutil/internal.h](libavutil/internal.h)
- [libavutil/mips/libm_mips.h](libavutil/mips/libm_mips.h)
- [libavutil/xga_font_data.c](libavutil/xga_font_data.c)
- [libavutil/xga_font_data.h](libavutil/xga_font_data.h)
- [libswscale/aarch64/.gitignore](libswscale/aarch64/.gitignore)
- [libswscale/aarch64/Makefile](libswscale/aarch64/Makefile)
- [libswscale/aarch64/ops.c](libswscale/aarch64/ops.c)
- [libswscale/aarch64/ops_asmgen.c](libswscale/aarch64/ops_asmgen.c)
- [libswscale/aarch64/ops_asmgen.h](libswscale/aarch64/ops_asmgen.h)
- [libswscale/aarch64/ops_entries.c](libswscale/aarch64/ops_entries.c)
- [libswscale/aarch64/ops_impl.h](libswscale/aarch64/ops_impl.h)
- [libswscale/aarch64/ops_impl_conv.c](libswscale/aarch64/ops_impl_conv.c)
- [libswscale/aarch64/ops_static.c](libswscale/aarch64/ops_static.c)
- [libswscale/aarch64/rasm.c](libswscale/aarch64/rasm.c)
- [libswscale/aarch64/rasm.h](libswscale/aarch64/rasm.h)
- [libswscale/aarch64/rasm_print.c](libswscale/aarch64/rasm_print.c)
- [libswscale/format.c](libswscale/format.c)
- [libswscale/format.h](libswscale/format.h)
- [libswscale/graph.c](libswscale/graph.c)
- [libswscale/graph.h](libswscale/graph.h)
- [libswscale/op_list_gen_template.c](libswscale/op_list_gen_template.c)
- [libswscale/ops.c](libswscale/ops.c)
- [libswscale/ops.h](libswscale/ops.h)
- [libswscale/ops_chain.c](libswscale/ops_chain.c)
- [libswscale/ops_chain.h](libswscale/ops_chain.h)
- [libswscale/ops_dispatch.c](libswscale/ops_dispatch.c)
- [libswscale/ops_dispatch.h](libswscale/ops_dispatch.h)
- [libswscale/ops_internal.h](libswscale/ops_internal.h)
- [libswscale/ops_memcpy.c](libswscale/ops_memcpy.c)
- [libswscale/ops_optimizer.c](libswscale/ops_optimizer.c)
- [libswscale/swscale.c](libswscale/swscale.c)
- [libswscale/tests/sws_ops.c](libswscale/tests/sws_ops.c)
- [libswscale/tests/sws_ops_aarch64.c](libswscale/tests/sws_ops_aarch64.c)
- [libswscale/uops.c](libswscale/uops.c)
- [libswscale/uops.h](libswscale/uops.h)
- [libswscale/uops_backend.c](libswscale/uops_backend.c)
- [libswscale/uops_list.h](libswscale/uops_list.h)
- [libswscale/uops_macros.h](libswscale/uops_macros.h)
- [libswscale/uops_macros_gen.c](libswscale/uops_macros_gen.c)
- [libswscale/uops_tmpl.c](libswscale/uops_tmpl.c)
- [libswscale/vulkan/ops.c](libswscale/vulkan/ops.c)
- [libswscale/vulkan/spvasm.h](libswscale/vulkan/spvasm.h)
- [libswscale/x86/Makefile](libswscale/x86/Makefile)
- [libswscale/x86/ops.c](libswscale/x86/ops.c)
- [libswscale/x86/ops_common.asm](libswscale/x86/ops_common.asm)
- [libswscale/x86/ops_float.asm](libswscale/x86/ops_float.asm)
- [libswscale/x86/ops_include.asm](libswscale/x86/ops_include.asm)
- [libswscale/x86/ops_int.asm](libswscale/x86/ops_int.asm)
- [tests/checkasm/sw_ops.c](tests/checkasm/sw_ops.c)
- [tests/ref/fate/sws-ops-list](tests/ref/fate/sws-ops-list)
- [tools/Makefile](tools/Makefile)

</details>



## Purpose and Scope

This document describes the **scaling graph** and **operations system** in `libswscale`, which manages the transformation pipeline for converting between pixel formats, color spaces, and image dimensions. This architecture is designed for modularity and high-performance optimization across multiple backends, including CPU and GPU.

The scaling graph system provides:
- A **graph-based pipeline** represented by `SwsGraph` that chains multiple filter passes together, enabling flexible multi-step scaling and color conversion workflows [libswscale/graph.h:132-181]().
- An **operations framework** with `SwsOp` and `SwsUOp` structures that describe discrete pixel transformations and low-level micro-operations in a composable and optimizable sequence [libswscale/ops.h:36-70](), [libswscale/uops.c:34-43]().
- A **compilation and dispatch system** that converts operation lists into backend-specific implementations, including C fallback, x86 and AArch64 optimized SIMD versions, and Vulkan GPU shaders [libswscale/ops.c:42-54](), [libswscale/ops_dispatch.c:106-126]().
- Integration points for testing validation via `checkasm` [tests/checkasm/sw_ops.c:143-164]().

**Sources:**  
[libswscale/graph.c:1-223](), [libswscale/graph.h:132-181](), [libswscale/ops.h:36-70](), [libswscale/ops_dispatch.c:1-209](), [libswscale/ops.c:1-54](), [libswscale/uops.c:34-43](), [libswscale/ops_optimizer.c:1-215](), [libswscale/x86/ops.c:1-64](), [libswscale/aarch64/ops_asmgen.c:139-178](), [libswscale/vulkan/ops.c:40-71]()

---

## Architecture Overview

The system is layered into a **Graph Layer** managing the high-level pipeline layout, an **Operations Layer** describing elemental pixelwise instructions (`SwsOp` and `SwsUOp`), and a **Dispatch/Backend Layer** selecting optimized implementations.

### Code Entities Mapping

This diagram maps the natural language system components to their respective code entities:

```mermaid
graph TB
  subgraph "GraphLayer"
    SwsGraph["struct SwsGraph"]
    SwsPass["struct SwsPass"]
    SwsPassBuffer["struct SwsPassBuffer"]
    SwsGraph --> SwsPass
    SwsPass --> SwsPassBuffer
  end

  subgraph "OperationsLayer"
    SwsOpList["struct SwsOpList"]
    SwsOp["struct SwsOp"]
    SwsUOp["struct SwsUOp"]
    SwsCompiledOp["struct SwsCompiledOp"]
    SwsOpList --> SwsOp
    SwsOp --> SwsUOp
    SwsOpList -.compiled_to.-> SwsCompiledOp
  end

  subgraph "BackendDispatchSystem"
    ff_sws_ops_compile["ff_sws_ops_compile()"]
    SwsOpBackend["struct SwsOpBackend"]
    ff_sws_op_backends["ff_sws_op_backends[]"]
    ff_sws_ops_compile --> SwsOpBackend
    SwsOpBackend -.member_of.-> ff_sws_op_backends
  end

  SwsPass -- uses --> SwsOpList
```

**Sources:**  
[libswscale/graph.h:132-181](), [libswscale/ops.h:36-70](), [libswscale/ops_dispatch.c:106-126](), [libswscale/ops.c:42-54]()

---

## Graph System

### `SwsGraph` and `SwsPass`

- `SwsGraph` encapsulates the entire scaling pipeline, holding a linked, ordered list of `SwsPass` objects representing each stage of the conversion process [libswscale/graph.h:132-181]().
- Each `SwsPass` performs a distinct pixel transformation, such as unpacking bitstreams, color space conversion, or scaling.
- `SwsPassBuffer` instances store intermediate pixel buffers passed between these stages.

Key graph management routines:
- `ff_sws_graph_add_pass()` — adds a new pass to the graph with parameters for the output format, size, and processing callbacks [libswscale/graph.c:191-223]().
- `pass_alloc_output()` — allocates intermediate output buffers for a pass, supporting hardware (e.g. Vulkan) and software memory backing [libswscale/graph.c:130-175]().

| Code Entity     | Role                                   | Comments                                      |
|-----------------|----------------------------------------|-----------------------------------------------|
| `SwsGraph`      | Pipeline container and manager         | Contains passes and processing state          |
| `SwsPass`       | A transformation step in the graph     | Runs compiled operation lists on buffers      |
| `SwsPassBuffer` | Intermediate buffer storage            | Holds pixel data between passes               |

**Sources:**  
[libswscale/graph.c:130-223](), [libswscale/graph.h:132-181]()

---

## Operations and Micro-Operations (uops)

### `SwsOp` and `SwsOpList`

The operations system defines discrete transformations via `SwsOpType`:
- Buffer access: `SWS_OP_READ`, `SWS_OP_WRITE` [libswscale/ops.h:40-41]().
- Byte manipulation: `SWS_OP_SWAP_BYTES`, `SWS_OP_SWIZZLE`, `SWS_OP_UNPACK`, `SWS_OP_PACK` [libswscale/ops.h:42-47]().
- Arithmetic & Filtering: `SWS_OP_CLEAR`, `SWS_OP_CONVERT`, `SWS_OP_SCALE`, `SWS_OP_LINEAR`, `SWS_OP_FILTER_H`, `SWS_OP_FILTER_V` [libswscale/ops.h:52-64]().

### Micro-Operations (`SwsUOp`)

During compilation, high-level operations are lowered into micro-operations (`SwsUOp`) managed through `SwsUOpList` structures [libswscale/uops.c:161-191]().
- `ff_sws_uop_cmp()` compares micro-operations for deduplication or matching [libswscale/uops.c:34-43]().
- `ff_sws_uop_list_append()` appends a micro-operation to the compilation list [libswscale/uops.c:180-191]().

**Sources:**  
[libswscale/ops.h:36-70](), [libswscale/uops.c:34-43](), [libswscale/uops.c:161-191]()

---

## Optimization System

Before backend compilation, `SwsOpList` sequences are optimized to improve performance:
- **Commutation:** Operations like `SWS_OP_CLEAR` and `SWS_OP_SWIZZLE` are commuted with subsequent operations using `op_commute_clear()` and `op_commute_swizzle()` [libswscale/ops_optimizer.c:41-171]().
- **Filter Commutation:** `op_commute_filter()` attempts to reorder filtering operations with preceding scalers or shifters [libswscale/ops_optimizer.c:180-215]().

```mermaid
graph LR
  OptInput["Raw SwsOpList"]
  OptCommuteClear["op_commute_clear()"]
  OptCommuteSwizzle["op_commute_swizzle()"]
  OptCommuteFilter["op_commute_filter()"]
  OptOutput["Optimized SwsOpList"]

  OptInput --> OptCommuteClear --> OptCommuteSwizzle --> OptCommuteFilter --> OptOutput
```

**Sources:**  
[libswscale/ops_optimizer.c:41-215]()

---

## Compilation, Dispatch, and Backends

### Backend Abstraction

`libswscale` maintains a registration table of available backends (`ff_sws_op_backends[]`), which includes:
- `backend_x86`: Optimized x86/x86_64 SIMD implementation [libswscale/ops.c:46-48]().
- `backend_aarch64`: Optimized ARMv8 NEON implementation [libswscale/ops.c:44-45]().
- `backend_c`: Portable C fallback [libswscale/ops.c:49]().
- `backend_spirv`: Vulkan compute shader implementation [libswscale/ops.c:50-52]().

### Compilation Workflow

The compilation function `ff_sws_ops_compile()` iterates through enabled backends to compile an `SwsOpList` into an executable `SwsCompiledOp` [libswscale/ops_dispatch.c:106-126]().

```mermaid
graph TB
  subgraph "CompilationDispatcher"
    CompileCall["ff_sws_ops_compile()"]
    LoopBackends["Iterate ff_sws_op_backends[]"]
    CheckFormat["Match Hardware Format"]
    CompileBackend["compile_backend()"]
    CompileCall --> LoopBackends
    LoopBackends --> CheckFormat
    CheckFormat -->|Match| CompileBackend
    CompileBackend -->|Success| OutCompiled[SwsCompiledOp]
  end
```

**Sources:**  
[libswscale/ops.c:34-54](), [libswscale/ops_dispatch.c:65-126]()

---

## SIMD and GPU Backend Implementations

### x86 Backend (`libswscale/x86/ops.c`)
- Implements specialized setup helpers for packed read/write operations and horizontal/vertical filters (`setup_filter_h`, `setup_filter_v`) [libswscale/x86/ops.c:31-64]().
- Transposes filter weights to group aligned taps by block size for vector gather operations [libswscale/x86/ops.c:110-151]().

### AArch64 Backend (`libswscale/aarch64/ops_asmgen.c`)
- Generates NEON instruction sequences dynamically or via static emitters.
- `asmgen_process()` sets up function prologues, loads pointer arguments from `SwsOpExec`, and manages slice loop boundaries [libswscale/aarch64/ops_asmgen.c:139-178]().

### Vulkan GPU Backend (`libswscale/vulkan/ops.c`)
- Managed via `FFVulkanOpsCtx` initialized through `ff_sws_vk_init()` [libswscale/vulkan/ops.c:40-71]().
- `spirv_process()` sets up descriptor sets, memory barriers, and dispatches compute shaders across image blocks [libswscale/vulkan/ops.c:95-180]().

**Sources:**  
[libswscale/x86/ops.c:31-64](), [libswscale/aarch64/ops_asmgen.c:139-178](), [libswscale/vulkan/ops.c:40-71]()

---

## Testing Infrastructure (`checkasm`)

`libswscale` ops are validated using the `checkasm` framework (`tests/checkasm/sw_ops.c`).
- `check_compiled()` registers test keys based on compiled function pointers and CPU flags, filling source planes with randomized or constrained pixel values to verify SIMD correctness against C reference paths [tests/checkasm/sw_ops.c:143-164]().

**Sources:**  
[tests/checkasm/sw_ops.c:1-205]()

---

