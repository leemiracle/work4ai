<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 2 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)

</details>



## Purpose and Scope

The Configuration System in llamafile provides a comprehensive command-line interface for controlling model loading, inference behavior, HTTP server settings, GPU acceleration, and security policies. The system exposes configuration variables through a unified `FLAG_` namespace that is parsed at startup and used throughout the runtime.

This document covers flag declaration, parsing, and integration with runtime components. For detailed information about specific flag categories, see the following child page:
- **[Model and Runtime Flags](#2.1)**: Controls model loading, context size, GPU layers, batch sizes, and runtime behavior. Documents `FLAG_gpu`, `FLAG_verbose`, `FLAG_precise`, `FLAG_nothink`, `FLAG_nocompile`, `FLAG_recompile`, `FLAG_unsecure`, and related globals.

---

## Configuration Architecture

The configuration system utilizes global variables declared as externs in the `llamafile` header. These flags are defined in [llamafile/llamafile.h:31-40]() and implemented in [llamafile/llamafile.c](). The `llamafile_get_flags()` function is declared to handle the population of these variables from `argc` and `argv` [llamafile/llamafile.h:75-75]().

### Configuration Data Flow

```mermaid
graph TB
    CLI["Command Line Arguments<br/>(argc, argv)"]
    PARSER["llamafile_get_flags()<br/>(llamafile.h:75)"]
    
    subgraph "Global Flag Variables (llamafile.h)"
        BOOL["Boolean Flags<br/>FLAG_log_disable, FLAG_nocompile, etc."]
        NUMERIC["Numeric Flags<br/>FLAG_gpu, FLAG_verbose"]
    end
    
    subgraph "Runtime Consumers"
        LOGGING["Logging System<br/>(chatbot_comm.cpp)"]
        COMPILER["GPU Compiler/Loader<br/>(metal.c / cuda.c)"]
        BACKEND["Backend Selection<br/>(llamafile.c)"]
        UI["CLI/REPL<br/>(chatbot_main.cpp / chatbot_cli.cpp)"]
        MATH["Math Kernels<br/>(tinyblas_cpu.h)"]
    end
    
    CLI --> PARSER
    PARSER --> BOOL
    PARSER --> NUMERIC
    
    BOOL --> LOGGING
    BOOL --> COMPILER
    BOOL --> UI
    BOOL --> MATH
    NUMERIC --> BACKEND
    NUMERIC --> UI
```

**Sources:** [llamafile/llamafile.h:31-40](), [llamafile/llamafile.h:75-75]()

---

## Global Flag Definitions

The following core flags are defined in the global namespace to control the fundamental behavior of the llamafile executable.

### Behavior and UI Flags

| Flag Name | Type | Purpose | Source |
|-----------|------|---------|--------|
| `FLAG_log_disable` | `bool` | Disables logging in `chatbot_comm.cpp` | [llamafile/llamafile.h:31]() |
| `FLAG_ascii` | `bool` | Uses ASCII art for logo in `chatbot_logo.cpp` | [llamafile/llamafile.h:33]() |
| `FLAG_nologo` | `bool` | Suppresses logo display in `chatbot_main.cpp` | [llamafile/llamafile.h:34]() |
| `FLAG_nothink` | `bool` | Filters thinking/reasoning content in `chatbot_cli.cpp` | [llamafile/llamafile.h:35]() |
| `FLAG_verbose` | `int` | Controls diagnostic output in main and GPU loaders | [llamafile/llamafile.h:40]() |

### Performance and Security Flags

| Flag Name | Type | Purpose | Source |
|-----------|------|---------|--------|
| `FLAG_precise` | `bool` | Forces precise math in `tinyblas_cpu.h` | [llamafile/llamafile.h:36]() |
| `FLAG_unsecure` | `bool` | Disables `pledge()` sandboxing in `sandbox.c` | [llamafile/llamafile.h:38]() |

### GPU and Compilation Flags

| Flag Name | Type | Purpose | Source |
|-----------|------|---------|--------|
| `FLAG_nocompile` | `bool` | Disables GPU library compilation in `metal.c` | [llamafile/llamafile.h:32]() |
| `FLAG_recompile` | `bool` | Forces GPU library recompilation in `metal.c` | [llamafile/llamafile.h:37]() |
| `FLAG_gpu` | `int` | GPU backend selection (AMD/Apple/NVIDIA/Vulkan) | [llamafile/llamafile.h:39]() |

---

## GPU Backend Configuration

The `FLAG_gpu` variable accepts specific integer constants to determine how llamafile interacts with hardware accelerators. The logic in `cuda.c` and `metal.c` branches based on these values to decide whether to load specific DSOs [llamafile/cuda.c:91-98]().

### GPU Selection Constants

```mermaid
graph LR
    subgraph "GPU Selection Modes (llamafile.h)"
        AUTO["LLAMAFILE_GPU_AUTO (0)"]
        DISABLE["LLAMAFILE_GPU_DISABLE (-1)"]
        AMD["LLAMAFILE_GPU_AMD (1)"]
        APPLE["LLAMAFILE_GPU_APPLE (2)"]
        NVIDIA["LLAMAFILE_GPU_NVIDIA (4)"]
        VULKAN["LLAMAFILE_GPU_VULKAN (8)"]
        ERROR["LLAMAFILE_GPU_ERROR (-2)"]
    end

    FLAG_gpu["FLAG_gpu"] --> AUTO
    FLAG_gpu --> DISABLE
    FLAG_gpu --> AMD
    FLAG_gpu --> APPLE
    FLAG_gpu --> NVIDIA
    FLAG_gpu --> VULKAN
```

**Sources:** [llamafile/llamafile.h:101-107]()

### GPU Utility Functions

The configuration system relies on several utility functions to validate and describe the GPU environment:
- `llamafile_gpu_parse(const char *)`: Converts a string argument (e.g., "nvidia") into the corresponding integer flag [llamafile/llamafile.h:114]().
- `llamafile_describe_gpu()`: Returns a human-readable string describing the detected or selected GPU [llamafile/llamafile.h:115]().
- `llamafile_early_gpu_init(char **)`: Performs early-stage initialization of GPU drivers [llamafile/llamafile.h:116]().

---

## Sandboxing and Security Configuration

The security posture is configured via `FLAG_unsecure` and specific sandbox definitions. By default, llamafile applies `pledge()` and `unveil()` (or their platform equivalents like SECCOMP/Landlock) [llamafile/llamafile.h:122-125]().

### Sandbox Status Codes

| Constant | Value | Description | Source |
|----------|-------|-------------|--------|
| `LLAMAFILE_SANDBOX_ACTIVE` | 0 | `pledge()` is active | [llamafile/llamafile.h:128]() |
| `LLAMAFILE_SANDBOX_UNSECURE` | 1 | Skipped due to `--unsecure` flag | [llamafile/llamafile.h:129]() |
| `LLAMAFILE_SANDBOX_GPU` | 2 | Skipped because a GPU backend is loaded | [llamafile/llamafile.h:130]() |
| `LLAMAFILE_SANDBOX_UNSUPPORTED` | 3 | OS cannot enforce the sandbox | [llamafile/llamafile.h:131]() |

---

## Flag Subcategories

Detailed documentation for specific flags is partitioned into the following child section:

### [Model and Runtime Flags](#2.1)
Covers flags that define the execution environment for the LLM, including:
- **GPU Management**: `FLAG_gpu`, `FLAG_nocompile`, and `FLAG_recompile`.
- **Numerical Precision**: `FLAG_precise` for tinyBLAS kernels.
- **Diagnostics**: `FLAG_verbose` levels.
- **Security**: `FLAG_unsecure` for sandbox bypass.
- **Content Filtering**: `FLAG_nothink` for reasoning models.

**Sources:** [llamafile/llamafile.h:27-41](), [llamafile/llamafile.h:121-134]()

---

