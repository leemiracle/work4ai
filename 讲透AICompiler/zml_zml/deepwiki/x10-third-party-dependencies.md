<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page Third-Party Dependencies · fetched 2026-11-17 -->

# 7.1.2 Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [bazel/cc_import.bzl](bazel/cc_import.bzl)
- [bazel/patchelf.bzl](bazel/patchelf.bzl)
- [third_party/libvaxis/repo.bzl](third_party/libvaxis/repo.bzl)
- [third_party/linenoise/BUILD.bazel](third_party/linenoise/BUILD.bazel)
- [third_party/linenoise/linenoise.bazel](third_party/linenoise/linenoise.bazel)
- [third_party/linenoise/repo.bzl](third_party/linenoise/repo.bzl)
- [third_party/non_module_deps.bzl](third_party/non_module_deps.bzl)
- [third_party/stb/BUILD.bazel](third_party/stb/BUILD.bazel)
- [third_party/stb/repo.bzl](third_party/stb/repo.bzl)
- [third_party/stb/stb.BUILD](third_party/stb/stb.BUILD)
- [third_party/xla/BUILD.bazel](third_party/xla/BUILD.bazel)
- [third_party/xla/repo.bzl](third_party/xla/repo.bzl)
- [third_party/xla/xla.bzl](third_party/xla/xla.bzl)
- [third_party/zio/BUILD.bazel](third_party/zio/BUILD.bazel)
- [third_party/zio/progress-parent-file.patch](third_party/zio/progress-parent-file.patch)
- [third_party/zio/repo.bzl](third_party/zio/repo.bzl)
- [third_party/zio/runtime-page-size.patch](third_party/zio/runtime-page-size.patch)
- [third_party/zio/zio.bazel](third_party/zio/zio.bazel)
- [tools/BUILD.bazel](tools/BUILD.bazel)

</details>



This page surveys the third-party dependencies integrated into the ZML codebase under the `third_party/` directory. It details each major external project, the patch sets applied to them, their role in ZML, and their integration points. These dependencies primarily support compilation, runtime, kernel authoring, platform interfacing, and tooling subsystems. We emphasize technical details such as key modules, classes, functions, patch purposes, and data flow where relevant. Two detailed mermaid diagrams map system-level natural language names to their principal code entities for navigation ease.

---

## Overview

The ZML project uses a range of third-party repositories to provide baseline tooling or implement crucial performance-sensitive components. This includes foundational components like XLA for compilation, IREE for runtime execution, zio for asynchronous runtime infrastructure, and advanced GPU kernels such as cutlass, flashattn, and flashinfer cutlass MoE. Other dependencies include DSLs and dialects to author custom kernels (`cute_ir`, `cuda_tile`), hardware-specific kernel sets (`mosaic_tpu`), tokenization tools (`sentencepiece`), utility libraries for terminal UI (`libvaxis`, `linenoise`), Unicode support (`uucode`), graphics (`stb`, `zigimg`), and more.

Most of these libraries are Git repositories fetched and built with Bazel in a hermetic manner. Select dependencies are patched locally to fix bugs, enable features, or adapt to ZML's build/runtime environment.

---

## Dependency List and Description

### 1. XLA

- **Repository:** OpenXLA's XLA compiler Git repository hosted at https://github.com/openxla/xla.git.
- **Role:** Provides the core ML compiler infrastructure, interfacing with MLIR and PJRT to compile models.
- **Patches:** Includes a patch for local CUDA root path defines (`cuda-root-path-local-defines.patch`) to adapt XLA's CUDA detection.
- **Build Integration:** The repository uses the official commit `41370d1124c74d7b93a207136a636d8c631cbed9`, fetched and built via Bazel rules.
- **Nested Dependencies:** XLA itself depends on several auxiliary libraries tracked through Bazel (e.g., Eigen3, LLVM, Shardy, StableHLO, Triton).
- **Key Functions/Classes:** Compilation logic in XLA is complex; its artifacts provide compiled models to ZML's runtime via PJRT.
- **Location:** `third_party/xla/`

### 2. IREE

- **Repository:** IREE is another ML runtime and compiler framework.
- **Role:** Used to support runtime execution and embedding of MLIR-based computations.
- **Integration:** Included alongside XLA to provide alternate or complementary runtime support.
- **Location:** `third_party/iree/`

### 3. zio

- **Repository:** https://github.com/lalinsky/zio
- **Role:** Provides async runtime primitives and scheduling constructs used by ZML to implement non-blocking IO and async execution patterns.
- **Patches:** Two patches are applied:
  - `progress-parent-file.patch` - enables parent process file progress reporting.
  - `runtime-page-size.patch` - modifies memory page size handling in the coroutine stack to adjust alignment and page-size detection.
- **Key Code:** The main source is `src/zio.zig`. After patching, the runtime correctly aligns stack allocators and supports progress file IO.
- **Location:** `third_party/zio/`

### 4. cutlass

- Highly specialized CUDA kernel templates for matrix multiplications.
- Used in custom CUDA kernel implementations.
- Integrated with flashinfer cutlass MoE and other GPU backends.
- **Location:** `third_party/cutlass/` (implied but no explicit repo.bzl shown)

### 5. flashattn

- Provides FlashAttention CUDA kernel implementations for fast attention computations.
- Packed with GPU-optimized kernels utilized by ZML's attention subsystem.
- **Location:** `third_party/flashattn/`

### 6. flashinfer cutlass MoE

- A specialized variant of Cutlass used in FlashInfer MoE mixture of experts kernels.
- Critical for MoE forward kernel dispatch and GPU acceleration.
- **Location:** `third_party/flashinfer_cutlass_moe/`

### 7. cute_ir and cuda_tile

- **cute_ir:** A dialect and IR builder for CuTe (CUDA Tensor Expressions) DSL.
- **cuda_tile:** A DSL for CUDA Tile kernels to efficiently map tensor operations.
- These are vital for authoring compile-time kernels in the ZML embedded kernel DSL.
- **Locations:** `third_party/cute_ir/`, `third_party/cuda_tile/`

### 8. mosaic_tpu

- TPU-specific kernels and dialect that target the Mosaic TPU execution framework.
- Supports TPU backend acceleration.
- **Location:** `third_party/mosaic_tpu/`

### 9. sentencepiece

- Provides the SentencePiece tokenization library.
- Integrated via SWIG bindings for tokenizer support.
- Fundamental for model input processing and tokenization.
- **Location:** `third_party/com_google_sentencepiece/`

### 10. libvaxis

- Terminal UI and widgets library, especially for the system management interface `zml-smi`.
- Provides terminal page layout, widget rendering, and image display.
- **Location:** `third_party/libvaxis/`

### 11. linenoise

- Lightweight line-editing library used for CLI input handling.
- Facilitates command-line interfaces such as the ZML REPL.
- **Location:** `third_party/linenoise/`

### 12. uucode

- Provides Unicode encoding/decoding utilities.
- Supports text processing and UTF handling.
- **Location:** `third_party/uucode/`

### 13. stb

- A collection of single-file public domain libraries for graphics/image loading.
- Used within ZML where lightweight image operations are needed.
- **Location:** `third_party/stb/`

### 14. zigimg

- Zig-native image processing library.
- Used for advanced image manipulations and terminal rendering.
- **Location:** `third_party/zigimg/`

---

## Patch Management

Several dependencies have patch files applied to adapt them for integration and functionality in the ZML ecosystem. For example:

- **zio:**
  - `progress-parent-file.patch` modifies `src/io.zig` to implement the `progressParentFileImpl` function enabling progress reporting on parent process files.
  - `runtime-page-size.patch` modifies `src/coro/stack.zig` to correct and unify memory page size usage in the stack allocator, enhancing runtime stability and compatibility.

- **xla:**
  - `cuda-root-path-local-defines.patch` adjusts CUDA root path definitions to align with the build environment.

Patches are applied using Bazel's `git_repository` rule `patches` attribute, ensuring clean and reproducible builds.

---

## Data Flow and Integration Highlights

- Compilation and runtime components depend heavily on XLA and IREE as base compilers and kernels.
- Kernel generation DSLs (`cute_ir`, `cuda_tile`) are integrated into the build pipeline to produce optimized code for CUDA and TPU.
- GPU-accelerated kernels such as those from flashattn and flashinfer cutlass MoE leverage cutlass for high-throughput matrix operations and MoE routing.
- The async runtime provided by zio allows ZML to implement efficient asynchronous execution, used in aspects like non-blocking IO and event-driven kernels.
- Tokenization integration via SentencePiece and supporting tools provide preprocessing needed by LLM inference.
- Terminal UI and CLI tooling powered by libvaxis and linenoise facilitate user interfaces and tooling capabilities like `zml-smi`.

---

## Diagram 1: Natural Language Dependencies to Core Code Entities

```mermaid
graph TD
    A["XLA (openxla/xla)"] -->|provides| B["MLIR-based Compilation Pipeline"]
    A -->|provides| C["PJRT Client and Device Management"]
    C -->|used by| D["zml.RuntimeSystem"]
    
    E["IREE"] -->|provides| F["Alternate MLIR Runtime Support"]
    F --> D
    
    G["zio (async runtime)"] -->|provides| H["zio.zig: coroutine stack and async primitives"]
    H --> D
    
    I["cutlass"] -->|provides| J["CUDA Matrix Ops Kernels"]
    
    K["flashattn"] -->|provides| L["CUDA Attention Kernels"]
    J --> L
    
    M["flashinfer_cutlass_moe"] -->|provides| N["CUDA MoE Kernels"]
    J --> N
    
    O["cute_ir, cuda_tile"] -->|provide| P["Embedded Kernel DSLs"]
    P --> Q["Kernel Codegen in kernels/"]
    
    R["mosaic_tpu"] -->|provides| S["TPU Kernels & Dialect"]
    S --> D
    
    T["sentencepiece"] -->|provides| U["Tokenization Subsystem"]
    U --> V["zml.tokenize"]
    
    W["libvaxis"] -->|provides| X["Terminal UI Widgets"]
    X --> Y["zml-smi TUI System"]
    
    Z["linenoise"] --> AA["Line-editing CLI Library"]
    AA --> AB["REPL and CLI Input"]
    
    AC["uucode"] --> AD["Unicode Utilities"]
    AD --> V
    
    AE["stb"] --> AF["Image Loading & Processing"]
    AG["zigimg"] --> AF
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#fcf,stroke:#333,stroke-width:2px
    style T fill:#cfc,stroke:#333,stroke-width:2px
    style W fill:#cff,stroke:#333,stroke-width:2px
```

*This diagram maps natural language names of third-party projects to their corresponding code roles and primary code entities or directories referenced in ZML. It aids developers in quickly identifying where in the codebase to find integration points.*

Sources:  
`third_party/non_module_deps.bzl:1-50`  
`third_party/xla/repo.bzl:1-13`  
`third_party/xla/xla.bzl:1-218`  
`third_party/zio/repo.bzl:1-15`  
`third_party/zio/progress-parent-file.patch:1-18`  
`third_party/zio/runtime-page-size.patch:1-138`

---

## Diagram 2: Patch Application and Build Workflow for zio

```mermaid
flowchart LR
    GIT["Git Clone zio from https://github.com/lalinsky/zio"] --> PATCHES["Apply Patches"]
    PATCHES -->|progress-parent-file.patch| PATCH1["Modify src/io.zig for progress file"]
    PATCHES -->|runtime-page-size.patch| PATCH2["Modify src/coro/stack.zig for page alignment"]
    
    PATCH1 & PATCH2 --> BUILD["Bazel Build of zio Library"]
    BUILD --> INTEGRATION["Integration into zml via Bazel deps"]
    INTEGRATION --> RUNTIME["zio.async runtime used in zml Runtime"]
```

*This diagram traces the zio dependency lifecycle: fetching from source, patching for local fixes and enhancements, building via Bazel, and integration into ZML as the async runtime backbone.*

Sources:  
`third_party/zio/repo.bzl:3-14`  
`third_party/zio/progress-parent-file.patch:1-18`  
`third_party/zio/runtime-page-size.patch:1-138`  
`third_party/non_module_deps.bzl:1-50`

---

## Summary Table of Key Third-Party Dependencies

| Dependency                | Role                                      | Location                      | Patches Applied                      |
|---------------------------|-------------------------------------------|-------------------------------|------------------------------------|
| XLA                       | ML compiler backend                       | `third_party/xla/`             | `cuda-root-path-local-defines.patch` |
| IREE                      | ML runtime                                | `third_party/iree/`            | None noted                          |
| zio                       | Async runtime primitives                  | `third_party/zio/`             | `progress-parent-file.patch`, `runtime-page-size.patch` |
| cutlass                   | CUDA matrix multiplication kernels       | `third_party/cutlass/`         | None stated                        |
| flashattn                 | CUDA FlashAttention kernels               | `third_party/flashattn/`       | None stated                        |
| flashinfer_cutlass_moe    | CUDA Mixture-of-Experts kernels with cutlass | `third_party/flashinfer_cutlass_moe/` | None stated                        |
| cute_ir                   | CuTe DSL IR builder                       | `third_party/cute_ir/`         | None stated                        |
| cuda_tile                 | CUDA Tile DSL                             | `third_party/cuda_tile/`       | None stated                        |
| mosaic_tpu                | TPU-specific kernels and dialect          | `third_party/mosaic_tpu/`      | None stated                        |
| sentencepiece             | Tokenization library                      | `third_party/com_google_sentencepiece/` | None stated                        |
| libvaxis                  | Terminal UI rendering and widgets         | `third_party/libvaxis/`        | None stated                        |
| linenoise                 | Lightweight line-editing for CLI          | `third_party/linenoise/`       | None stated                        |
| uucode                    | Unicode utilities                         | `third_party/uucode/`          | None stated                        |
| stb                       | Single-file graphics/image libraries      | `third_party/stb/`             | None stated                        |
| zigimg                    | Zig image processing                      | `third_party/zigimg/`          | None stated                        |

---

## Additional Notes

- The `third_party/non_module_deps.bzl` file enumerates and loads all these third-party repositories as language-agnostic Bazel module extensions. It executes all repository rules together ensuring reproducibility.
- The patch sets and repository versions are pinned for consistent builds.
- The patch files target platform portability, bug fixes, or integration customization rather than adding new features.

---

This comprehensive survey should assist developers and integrators in understanding the external dependencies that ZML builds upon, the rationale for their inclusion, and their linkage to core ZML architecture components.

---

*Document Prepared by: ZML Documentation Team*  
*Date: 2024-06*

---

# Sources

- `third_party/non_module_deps.bzl:1-50`  
- `third_party/xla/repo.bzl:1-13`  
- `third_party/xla/xla.bzl:1-218`  
- `third_party/zio/repo.bzl:1-15`  
- `third_party/zio/progress-parent-file.patch:1-18`  
- `third_party/zio/runtime-page-size.patch:1-138`  
- `third_party/linenoise/repo.bzl:1-10`

---

