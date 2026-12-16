<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 16 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/llamafile-640x640.png](docs/images/llamafile-640x640.png)
- [docs/images/mozilla-logo-bw-rgb.png](docs/images/mozilla-logo-bw-rgb.png)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/security.md](docs/security.md)
- [docs/support.md](docs/support.md)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/sgemm.cpp](llamafile/sgemm.cpp)
- [llamafile/sgemm.h](llamafile/sgemm.h)
- [llamafile/tinyblas-compat.h](llamafile/tinyblas-compat.h)
- [llamafile/tinyblas.cu](llamafile/tinyblas.cu)
- [llamafile/tinyblas.h](llamafile/tinyblas.h)
- [llamafile/tinyblas_cpu_unsupported.cpp](llamafile/tinyblas_cpu_unsupported.cpp)
- [llamafile/version.h](llamafile/version.h)
- [tests/strsm/BUILD.mk](tests/strsm/BUILD.mk)
- [tests/strsm/build_and_run.sh](tests/strsm/build_and_run.sh)
- [tests/strsm/strsm_test.cu](tests/strsm/strsm_test.cu)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the llamafile project. It is intended to assist onboarding engineers in navigating the integration of Large Language Models (LLMs) with multi-platform runtime environments.

## Core Concepts

### Actually Portable Executable (APE)
A binary format enabled by **Cosmopolitan Libc** that allows a single file to run on multiple operating systems (Linux, macOS, Windows, FreeBSD, OpenBSD, NetBSD) and architectures (x86_64, ARM64) without installation [README.md:19-22](). In llamafile, this is used to package the LLM weights, the inference engine, and the HTTP server into one executable [README.md:13-15](). On UNIX systems, it extracts a small loader program named `ape` to `$TMPDIR/.ape-1.10` to map the model into memory [docs/support.md:14-17]().

### GGUF (GPT-Generated Unified Format)
The standard file format for LLM weights used by llama.cpp and llamafile. llamafile extends this by embedding GGUF files within a ZIP structure inside the APE binary [llamafile/llamafile.c:70-76](). Weights are typically memory-mapped directly from the executable for efficiency [llamafile/llamafile.c:64-68]().

### TinyBLAS
A lightweight, header-only Basic Linear Algebra Subprograms (BLAS) library implemented in llamafile to provide optimized matrix multiplication kernels for both CPU and GPU backends [llamafile/tinyblas.h:1-97](). It supports runtime dispatch based on CPU features like AVX, AVX2, AVX512, and ARM NEON [llamafile/sgemm.cpp:64-138](). The GPU implementation uses warp and block tiling strategies for performance [llamafile/tinyblas.cu:140-154]().

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSO** | Dynamic Shared Object. Used for runtime loading of GPU backends (CUDA/ROCm/Metal). | [llamafile/cuda.c:22-27]() |
| **IQK** | Integer Quantized Kernels. Highly optimized matmul for `Q4_K`, `Q5_K`, and `Q6_K` formats. | [llamafile/sgemm.h:11-22]() |
| **MoE** | Mixture of Experts. llamafile provides specialized routing and multiplication kernels for MoE models. | [llamafile/sgemm.cpp:50-58]() |
| **Pledge / Unveil** | Security sandboxing mechanisms from OpenBSD, ported via Cosmopolitan to restrict process capabilities. | [llamafile/llamafile.h:119-125]() |
| **Schlep** | Internal term for memory-mapping or "warming up" model weights into RAM. | [llamafile/llamafile.h:73-73]() |
| **Yoink** | A Cosmopolitan Libc macro (`__static_yoink`) used to force the inclusion of source files or assets into the binary. | [llamafile/metal.c:54-60]() |
| **ProgramMode** | Enum defining the execution mode (AUTO, CHAT, SERVER, CLI). | [llamafile/llamafile.h:139-144]() |
| **tinyblasHandle_t** | A pointer to a `tinyblasContext`, used to manage GPU streams and state. | [llamafile/tinyblas.h:49-50]() |

---

## Architecture & Data Flow

### GPU Backend Discovery and Loading
llamafile detects GPU hardware at runtime and attempts to load or compile the necessary drivers. It uses `cosmo_dlopen` to load shared libraries (`.so`, `.dylib`, or `.dll`) dynamically [llamafile/cuda.c:26-31](). If a backend is explicitly requested via `FLAG_gpu` but fails, the program exits with a fatal error [llamafile/cuda.c:138-142]().

Title: GPU Backend Initialization Flow
```mermaid
graph TD
    A["main()"] --> B["llamafile_early_gpu_init()"]
    B --> C{Check FLAG_gpu}
    C -- "LLAMAFILE_GPU_AUTO (0)" --> D["llamafile_has_gpu()"]
    C -- "LLAMAFILE_GPU_NVIDIA (4)" --> E["llamafile_has_cuda()"]
    C -- "LLAMAFILE_GPU_APPLE (2)" --> F["llamafile_has_metal()"]
    
    E --> G["TryLoadPrebuiltDso('ggml-cuda.so')"]
    G -- "Fail" --> H["Compile at runtime (nvcc)"]
    H --> I["LinkCudaNvidia() via gpu_backend_link"]
    
    F --> J["ImportMetal()"]
    J --> K["Extract Metal sources from /zip/"]
    K --> L["Compile dylib via system cc"]
    L --> M["cosmo_dlopen('ggml-metal.dylib')"]
    
    I --> N["gpu_backend_register()"]
    M --> N
```
Sources: [llamafile/llamafile.h:101-116](), [llamafile/cuda.c:64-82](), [llamafile/metal.c:22-30](), [llamafile/cuda.c:126-130]()

### CPU Kernel Dispatch (SGEMM)
The `GemmFuncs` struct acts as a traffic controller, selecting the fastest available math kernel based on the host CPU's instruction set discovered via `X86_HAVE` or `getauxval` [llamafile/sgemm.cpp:47-139]().

Title: Natural Language Space to Code Entity Space: CPU Dispatch
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        SIMD["SIMD Instruction Set"]
        Dispatcher["Runtime Dispatcher"]
        Kernel["Optimized Kernel"]
    end

    subgraph "Code Entity Space"
        CPUID["X86_HAVE(AVX512F)"]
        S_FUNC["sgemm_func_t"]
        D_LOGIC["GemmFuncs::GemmFuncs()"]
        K_ZEN4["llamafile_sgemm_amd_zen4"]
        K_AVX["llamafile_sgemm_amd_avx"]
        K_ARM["llamafile_sgemm_arm82"]
    end

    SIMD -.-> CPUID
    Dispatcher -.-> D_LOGIC
    Kernel -.-> K_ZEN4
    
    D_LOGIC -->|if AVX512F| K_ZEN4
    D_LOGIC -->|if AVX| K_AVX
    D_LOGIC -->|if AARCH64| K_ARM
    S_FUNC --> D_LOGIC
```
Sources: [llamafile/sgemm.cpp:47-139](), [llamafile/sgemm.h:39-57]()

---

## Global Configuration Flags

The behavior of the llamafile runtime is controlled by several global `extern` variables defined in `llamafile.h` and implemented in `llamafile.c`.

| Flag | Description | Code Pointer |
| :--- | :--- | :--- |
| `FLAG_gpu` | Integer selecting the GPU backend (0=Auto, -1=Disable, 1=AMD, 2=Apple, 4=NVIDIA, 8=Vulkan). | [llamafile/llamafile.h:39-39]() |
| `FLAG_nocompile` | If true, prevents the runtime from attempting to compile GPU DSOs (e.g., Metal). | [llamafile/llamafile.h:32-32]() |
| `FLAG_recompile` | Forces recompilation of GPU libraries even if they exist in the cache. | [llamafile/llamafile.h:37-37]() |
| `FLAG_precise` | Forces the use of higher-precision math in TinyBLAS kernels. | [llamafile/llamafile.h:36-36]() |
| `FLAG_nothink` | Filters out "thinking" or reasoning tokens (e.g., `<thought>`) from output. | [llamafile/llamafile.h:35-35]() |
| `FLAG_unsecure` | Disables `pledge()` sandboxing. | [llamafile/llamafile.h:38-38]() |

Sources: [llamafile/llamafile.h:31-40](), [llamafile/llamafile.c:1-40]()

## Derived Tools and Tooling Terminology

*   **`cosmocc`**: The Cosmopolitan C toolchain used to build the "Actually Portable" binaries [docs/support.md:29-31]().
*   **`zipalign`**: A utility used to ensure that model weights within the ZIP archive are aligned to 64KB boundaries, required for direct memory mapping to GPU [llamafile/llamafile.c:188-195]().
*   **`whisperfile`**: A single-file speech-to-text tool built on whisper.cpp [README.md:24-24]().
*   **`transcribefile`**: A CLI tool for multi-model transcription supporting various families like Parakeet and Moonshine.
*   **`diffusionfile`**: A single-file image generation tool built on stable-diffusion.cpp.
*   **`LocalScore`**: A benchmarking tool for measuring LLM performance (TPS, TTFT) and hardware capabilities [README.md:61-63]().
*   **`mnpack`**: Part of the build system for creating multi-architecture fat binaries.

Sources: [llamafile/llamafile.c:70-155](), [README.md:1-70](), [docs/support.md:1-40]()