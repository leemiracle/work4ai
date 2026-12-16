<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 5 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



The compilation pipeline is responsible for transforming high-level `UOp` graphs—produced after scheduling and memory planning—into optimized, device-specific executable code. This process involves a series of rewriting passes, symbolic simplifications, kernel optimizations, lowering, and code generation that culminate in backend-specific source or binary emission.

The core orchestration of this pipeline hinges on progressively lowering scheduled `UOp` graphs to executable device kernels using systematic passes defined across modules like `tinygrad/codegen/__init__.py` [tinygrad/codegen/__init__.py:1-31]() and `tinygrad/uop/ops.py` [tinygrad/uop/ops.py:1-123]().

For background on how `UOp` graphs are constructed, refer to the [UOp Graph System](#3), and for memory and scheduling preparation see [Scheduling and Memory Planning](#4).

---

## Pipeline Overview

The compilation pipeline progresses through ordered phases that lower the scheduled `UOp` graph into hardware-executable code.

Title: "Compilation Pipeline Flow and Code Entities"
```mermaid
flowchart TD
    Sink["Ops.SINK\n(Scheduled UOp Graph)"] --> Opt["Kernel Optimization\n(tinygrad/codegen/opt/postrange.py)"]
    Opt --> Lower["Lowering & Transformation\n(tinygrad/codegen/__init__.py)"]
    Lower --> Linear["Linearization\n(tinygrad/codegen/late/linearizer.py)"]
    Linear --> Render["Code Generation\n(tinygrad/renderer/)"]
    Render --> Compile["Binary Compilation\n(tinygrad/device.py)"]

    Opt -.->|"Search & Heuristics"| BeamSearch["BEAM Search\ntinygrad/codegen/opt/search.py"]
    Opt -.->|"Heuristics"| HandCoded["Hand-Coded Optimizations\napply_opts"]

    Lower --> Expander["Expander\nexpander PatternMatcher"]
    Lower --> Devectorizer["Devectorizer\ndevectorizer2"]
    Lower --> Decomposition["Decomposition\ntinygrad/codegen/decomp/"]
```

- **Input:** The pipeline starts with the scheduled `UOp` graph, represented as an `Ops.SINK` node [tinygrad/uop/__init__.py:34-34]().
- **Kernel Optimization:** Applies loop transformations, tiling, unrolling, and axis grouping using `Scheduler` and `apply_opts` [tinygrad/codegen/opt/postrange.py:17-42]().
- **Lowering:** Converts abstract operations into explicit loops (`expander`), vectorized transformations (`devectorizer`), and arithmetic decompositions [tinygrad/codegen/__init__.py:76-81]().
- **Linearization:** Flattens the graph into a strict instruction list with control flow constructs introduced [tinygrad/codegen/late/linearizer.py]().
- **Code Generation:** Backend-specific `Renderer` subclasses translate linear `UOps` to source code or assembly [tinygrad/renderer/__init__.py:63-87]().
- **Compilation:** Emits executable binaries via compiler drivers [tinygrad/renderer/__init__.py:79-79]().

Sources: [tinygrad/codegen/__init__.py:13-31](), [tinygrad/codegen/opt/postrange.py:17-126](), [tinygrad/renderer/__init__.py:63-87]()

---

## Phase 1: Symbolic Simplification

Symbolic simplification serves as the mathematical and algebraic optimizer within the pipeline, focusing on reducing complex symbolic expressions and index calculations to simpler forms.

Key aspects include:
- **Constant Folding & Algebraic Simplifications:** Basic rewrites like `x + 0 → x`, folding constant arithmetic, and moving casts are handled primarily via pattern matchers in `tinygrad/uop/symbolic.py` [tinygrad/uop/symbolic.py:1-112]().
- **Div and Mod Combination:** Specialized logic to handle floor division and modulo optimizations [tinygrad/uop/divandmod.py]().
- **Invalid Propagation:** The pipeline uses invalid propagation rules to poison computations that reach out-of-bounds or invalid states safely [tinygrad/uop/symbolic.py:79-102]().

These passes form the baseline refinement that prepares the graph for higher-level kernel transformations.

For comprehensive details, see the child page: [Symbolic Simplification](#5.1).

Sources: [tinygrad/uop/symbolic.py:1-112](), [tinygrad/uop/ops.py:60-91]()

---

## Phase 2: Kernel Optimization

Kernel optimization applies loop transformations, reordering, tiling, and device-specific axis classification to shape kernel execution efficiently.

Highlights include:
- **Scheduler Class:** Central to optimization by managing ranges (`rngs`) and classifying axes into `GLOBAL`, `LOCAL`, `UPCAST`, and `LOOP` types [tinygrad/codegen/opt/postrange.py:17-42]().
- **OptOps:** Operations that enable splitting ranges and applying heuristics including vectorization and tensor core eligibility [tinygrad/codegen/opt/postrange.py:120-126]().
- **Tensor Core Usage:** Support for `WMMA` tensor core instructions via detection and optimized lowering [tinygrad/codegen/opt/postrange.py:77-83]().

Heuristics and advanced search (`BEAM` search) improve the quality of kernel transformations during this phase [tinygrad/codegen/opt/search.py]().

For a comprehensive explanation, consult the child page: [Kernel Optimization](#5.2).

Sources: [tinygrad/codegen/opt/postrange.py:17-126](), [tinygrad/codegen/__init__.py:21-23]()

---

## Phase 3: Late Compilation Passes

This phase prepares code for final emission by applying low-level rewrites, linearizing control flow, and optimizing registers and indexing.

Tasks include:
- **Expansion:** Unrolls and expands `REDUCE`, vectorizes `WMMA` instructions into device-friendly operations [tinygrad/codegen/__init__.py:49-83]().
- **Devectorization:** Converts vector stacks into scalar groups if required by the backend [tinygrad/codegen/__init__.py:137-140]().
- **Linearization:** Orders `UOps` topologically, introduces control flow ops such as `Ops.IF`, `Ops.RANGE`, and `Ops.END` to represent loops and conditions [tinygrad/uop/spec.py:80-88]().
- **GPU Dimension Mapping:** Assigns special `UOps` to GPU internal indices like thread and block identifiers via `gpudims.py` [tinygrad/codegen/gpudims.py:1-50]().

These passes finalize control flow and resource usage for efficient device runtimes.

For implementation specifics, see the child page: [Late Compilation Passes](#5.3).

Sources: [tinygrad/codegen/__init__.py:49-83](), [tinygrad/codegen/__init__.py:137-140](), [tinygrad/uop/spec.py:80-88](), [tinygrad/codegen/gpudims.py:1-50]()

---

## Phase 4: Code Generation and Rendering

This final stage translates linearized `UOps` into device-specific code or assembly language.

Title: "Renderer Subsystem and Code Entities"
```mermaid
classDiagram
    class Renderer {
        +target: Target
        +render(uops: list[UOp]) -> str
        +asm(prg: UOp, lin: UOp) -> bytes
    }
    class CStyleLanguage {
        +base_rewrite: PatternMatcher
        +render_cast(UOp, str) -> str
    }
    class LLVMRenderer {
        +render_wmma_amd(UOp) -> str
    }
    class PTXRenderer {
        +asm_for_op: dict[Ops, Callable]
        +render_wmma(UOp) -> Iterator[str]
    }
    class NIRRenderer {
        +nimm(b: mesa.nir_builder, x, dtype: DType) -> mesa.nir_def
        +nalu(b: mesa.nir_builder, op:str, *srcs: mesa.nir_def) -> mesa.nir_def
    }

    Renderer <|-- CStyleLanguage
    Renderer <|-- LLVMRenderer
    Renderer <|-- PTXRenderer
    Renderer <|-- NIRRenderer
```

- **C-Style Language Renderers:** Generate kernel source code targeting CUDA, HIP, Metal, etc., via `base_rewrite` pattern matches [tinygrad/renderer/cstyle.py:11-75]().
- **LLVM Renderer:** Emits LLVM IR including AMD-specific instructions like `MFMA` / `wmma` using functions like `render_wmma_amd` [tinygrad/renderer/llvmir.py:38-67]().
- **PTX Renderer:** Produces NVIDIA PTX assembly, mapping `Ops` to instructions per the `asm_for_op` table [tinygrad/renderer/ptx.py:18-36]().
- **NIR Renderer:** Generates Mesa NIR intermediate representation for graphics drivers, with methods for immediate values and ALU operations [tinygrad/renderer/nir.py:38-78]().

Details on code generation internals can be found in the child page: [Code Generation and Rendering](#5.4).

Sources: [tinygrad/renderer/cstyle.py:11-75](), [tinygrad/renderer/llvmir.py:38-67](), [tinygrad/renderer/ptx.py:18-36](), [tinygrad/renderer/nir.py:38-78]()

---

## Python Emulation Support

Tinygrad provides a pure Python emulator of `UOps` to validate the correctness of kernel execution.

- **Execution Model:** Iterates over a list of `UOps`, managing execution masks for control flow (e.g., `Ops.IF`) and loop backedges (`Ops.END`) [tinygrad/runtime/ops_python.py:55-79]().
- **Memory Modeling:** Simulates `LOAD` and `STORE` using low-level memoryview buffers with support for different address spaces [tinygrad/runtime/ops_python.py:84-124]().
- **Tensor Core Emulation:** Supports software emulation of `WMMA` tensor core operations by interpreting fragments and warp sizes [tinygrad/runtime/ops_python.py:35-46]().

This enables kernel development and debugging without hardware dependencies.

Sources: [tinygrad/runtime/ops_python.py:35-124]()

---

## Summary

The compilation pipeline lowers scheduled `UOp` graphs through the following stages:

| Phase | Description | Core Modules / Files |
|---|---|---|
| Symbolic Simplification | Algebraic and constant folding optimizations | `tinygrad/uop/symbolic.py`, `divandmod.py` |
| Kernel Optimization | Loop transformations, tiling, and unrolling | `codegen/opt/postrange.py`, `search.py` |
| Late Compilation Passes | Vectorization handling, linearization, GPU dim mapping | `codegen/__init__.py`, `uop/spec.py`, `codegen/gpudims.py` |
| Code Generation & Rendering | Translation of linearized `UOps` to source or assembly | `renderer/cstyle.py`, `renderer/llvmir.py`, `renderer/ptx.py`, `renderer/nir.py` |
| Emulation | Pure Python hand-simulated execution | `runtime/ops_python.py` |

For detailed technical insights, consult the dedicated child pages:
- [Symbolic Simplification](#5.1)
- [Kernel Optimization](#5.2)
- [Late Compilation Passes](#5.3)
- [Code Generation and Rendering](#5.4)

Sources: [tinygrad/codegen/__init__.py:1-31](), [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:1-112](), [tinygrad/codegen/opt/postrange.py:17-126](), [tinygrad/renderer/cstyle.py:11-75](), [tinygrad/renderer/llvmir.py:38-67](), [tinygrad/renderer/ptx.py:18-36](), [tinygrad/runtime/ops_python.py:35-124](), [tinygrad/renderer/nir.py:38-78]()

---

