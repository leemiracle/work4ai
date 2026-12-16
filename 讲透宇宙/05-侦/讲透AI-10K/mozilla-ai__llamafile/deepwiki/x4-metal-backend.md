<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · extra page Metal Backend · fetched 2026-11-19 -->

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch](llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)

</details>



## Purpose and Scope

The Metal backend provides Apple Silicon GPU acceleration for llamafile on macOS and iOS. It implements a dynamic compilation and loading system that extracts Metal source files from the executable's embedded ZIP filesystem, compiles them into a self-contained dynamic library (DSO) using the system compiler, and links them at runtime.

This approach ensures compatibility across different macOS versions without requiring pre-built binaries for every possible environment. For NVIDIA or AMD acceleration, see [CUDA Backend](4.3.1) or [ROCm/HIP Backend](4.3.2).

---

## Architecture Overview

The Metal backend operates by transforming embedded source code into a functional GPU provider at runtime. Unlike the CUDA/ROCm backends which attempt to load pre-built DSOs [llamafile/cuda.c:24-31](), the Metal backend prioritizes a JIT (Just-In-Time) compilation pipeline to ensure optimal performance on the host's specific hardware and OS version.

### Natural Language to Code Entity Space: Initialization Flow

The following diagram maps the high-level initialization concepts to the specific C functions and structures in the codebase.

```mermaid
graph TD
    subgraph "Initialization Entry"
        START["Application Start"]
        HAS_METAL["llamafile_has_metal()<br/>[llamafile/metal.c:354-359]()"]
        ONCE_GUARD["cosmo_once(&g_metal.once, ImportMetal)<br/>[llamafile/metal.c:357]()"]
    end

    subgraph "Platform Validation"
        IMPORT_METAL["ImportMetal()<br/>[llamafile/metal.c:334-345]()"]
        IS_SILICON["IsXnuSilicon()<br/>[llamafile/metal.c:335]()"]
        FLAG_GPU["FLAG_gpu check<br/>[llamafile/metal.c:338-341]()"]
    end

    subgraph "DSO Preparation"
        BUILD_METAL["BuildMetal(dso_path)<br/>[llamafile/metal.c:166-286]()"]
        EXTRACT["llamafile_extract()<br/>[llamafile/metal.c:215]()"]
        COMPILE["posix_spawnp('cc')<br/>[llamafile/metal.c:254]()"]
    end

    subgraph "Runtime Linking"
        LINK_METAL["LinkMetal(dso_path)<br/>[llamafile/metal.c:288-332]()"]
        DLOPEN["cosmo_dlopen()<br/>[llamafile/metal.c:292]()"]
        G_METAL["static struct MetalBackend g_metal<br/>[llamafile/metal.c:153-164]()"]
    end

    START --> HAS_METAL
    HAS_METAL --> ONCE_GUARD
    ONCE_GUARD --> IMPORT_METAL
    IMPORT_METAL --> IS_SILICON
    IS_SILICON --> FLAG_GPU
    FLAG_GPU --> BUILD_METAL
    BUILD_METAL --> EXTRACT
    EXTRACT --> COMPILE
    COMPILE --> LINK_METAL
    LINK_METAL --> DLOPEN
    DLOPEN --> G_METAL
```

**Sources:** [llamafile/metal.c:153-359](), [llamafile/cuda.c:24-31]()

---

## Source File Management

The Metal backend carries its own source code within the executable. It "yoinks" (embeds) the necessary `llama.cpp` and `ggml` files using the Cosmopolitan `__static_yoink` macro.

### Embedded Assets

The following files are embedded and tracked in the `metal_srcs` array for runtime extraction:

| File Type | Examples | Source Reference |
| :--- | :--- | :--- |
| **GGML Core** | `ggml.c`, `ggml-alloc.c`, `ggml-quants.c`, `ggml-threading.cpp` | [llamafile/metal.c:56-61]() |
| **Headers** | `ggml.h`, `ggml-metal.h`, `ggml-impl.h`, `ggml-cpu-impl.h` | [llamafile/metal.c:64-76]() |
| **Metal Kernels** | `ggml-metal.metal`, `ggml-metal-ops.cpp`, `ggml-metal-common.cpp` | [llamafile/metal.c:79-82](), [llamafile/metal.c:87-90]() |
| **Objective-C** | `ggml-metal-device.m`, `ggml-metal-context.m` | [llamafile/metal.c:83-86]() |

### Extraction and Dependency Logic

At runtime, `BuildMetal` checks if the files in the application directory (`~/.llamafile/`) are up to date using `llamafile_is_file_newer_than` [llamafile/metal.c:205](). If the embedded ZIP versions are newer, it extracts them [llamafile/metal.c:215](). 

A key step in the pipeline is `PreprocessMetalShader` [llamafile/metal.c:166](), which inlines header files into `ggml-metal.metal` to create a self-contained shader source before compilation. The backend specifically targets Apple Silicon; if `IsXnuSilicon()` returns false, the initialization terminates [llamafile/metal.c:335-336]().

**Sources:** [llamafile/metal.c:93-133](), [llamafile/metal.c:166-225](), [llamafile/metal.c:335-336]()

---

## Compilation Process

If a rebuild is required (e.g., first run or `FLAG_recompile` is set), llamafile invokes the system compiler (`cc`) via `posix_spawnp` [llamafile/metal.c:254](). Compilation is skipped if `FLAG_nocompile` is true [llamafile/llamafile.h:32]().

### Compiler Flags and Rationale

The compilation command uses specific flags to ensure the resulting DSO is compatible with the Cosmopolitan Libc environment:

| Flag | Purpose | Code Reference |
| :--- | :--- | :--- |
| `-O3` | High optimization for math kernels | [llamafile/metal.c:231]() |
| `-fPIC` | Position Independent Code for shared library | [llamafile/metal.c:232]() |
| `-shared` | Produce a `.dylib` / `.so` | [llamafile/metal.c:233]() |
| `-ffixed-x28` | **Critical:** Reserves x28 register for Cosmo TLS (Thread Local Storage) | [llamafile/metal.c:237]() |
| `-framework Metal` | Links Apple's Metal framework | [llamafile/metal.c:247]() |
| `-framework Foundation`| Links Apple's Foundation framework for Objective-C support | [llamafile/metal.c:248]() |

**Sources:** [llamafile/metal.c:227-251](), [llamafile/llamafile.h:32-37]()

---

## Dynamic Linking and Dispatch

Once the DSO is compiled, `LinkMetal` loads it into the process space using `cosmo_dlopen` [llamafile/metal.c:292]().

### Code Entity Space: Symbol Mapping

This diagram illustrates how the `g_metal` structure is populated with symbols from the dynamically generated library.

```mermaid
classDiagram
    class MetalBackend {
        +bool supported
        +atomic_uint once
        +void* lib_handle
        +backend_init()
        +backend_is_metal()
        +backend_metal_reg()
        +log_set()
    }

    class DynamicLibrarySymbols {
        <<DSO: ggml-metal.dylib>>
        ggml_backend_metal_init()
        ggml_backend_is_metal()
        ggml_backend_metal_reg()
        ggml_log_set()
    }

    MetalBackend --|> DynamicLibrarySymbols : cosmo_dlsym imports
```

The mapping occurs in `LinkMetal`:
* `backend_init` maps to `ggml_backend_metal_init` [llamafile/metal.c:303]().
* `backend_metal_reg` maps to `ggml_backend_metal_reg` [llamafile/metal.c:309]().
* `log_set` maps to `ggml_log_set` [llamafile/metal.c:312]().

**Sources:** [llamafile/metal.c:153-164](), [llamafile/metal.c:288-332]()

---

## API Integration

The Metal backend provides standard `ggml` entry points that wrap the dynamic function pointers stored in `g_metal`.

### Key Functions

*   **`ggml_backend_metal_init()`**: Checks for Metal support and returns a `ggml_backend_t` instance [llamafile/metal.c:361-365]().
*   **`ggml_backend_is_metal()`**: Identifies if a specific backend instance is using the Metal implementation [llamafile/metal.c:367-371]().
*   **`ggml_backend_metal_reg()`**: Returns the backend registration structure required for the GGML backend registry [llamafile/metal.c:373-377]().

### Cross-Module Memory Management

A critical patch in `llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch` adds `ggml_backend_metal_buffer_free_struct` [llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch:75-77](). This ensures that when the Metal backend is loaded as a dynamic library, the buffer structure (allocated by the dylib's `new`) is freed by the dylib's own `delete` operator, preventing memory corruption across module boundaries.

### Logging Control

Llamafile redirects Metal-specific logging through `ggml_log_set`. If a log callback is requested before the Metal DSO is loaded, it is stored in `g_metal_pending_log` [llamafile/metal.c:146-150]() and applied immediately after the library is linked [llamafile/metal.c:316-320]().

**Sources:** [llamafile/metal.c:361-387](), [llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch:71-87]()

---

## Platform Support Matrix

| Feature | Support Level | Notes |
| :--- | :--- | :--- |
| **macOS (ARM64)** | Full | Primary target for Metal acceleration. |
| **macOS (x86_64)** | None | Metal backend specifically checks for `IsXnuSilicon()` [llamafile/metal.c:335](). |
| **iOS** | Supported | Relies on the same Metal kernel implementation and JIT logic. |
| **Linux/Windows** | None | Users should refer to [CUDA Backend](4.3.1) or [ROCm/HIP Backend](4.3.2). |

**Sources:** [llamafile/metal.c:334-345]()

---

