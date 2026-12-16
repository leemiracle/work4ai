<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 7 Configuration and Debugging · fetched 2026-11-19 -->

# Configuration and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/envvars.rst](docs/source/reference/envvars.rst)
- [numba/core/callwrapper.py](numba/core/callwrapper.py)
- [numba/core/config.py](numba/core/config.py)
- [numba/core/errors.py](numba/core/errors.py)
- [numba/core/runtime/context.py](numba/core/runtime/context.py)
- [numba/core/runtime/nrtdynmod.py](numba/core/runtime/nrtdynmod.py)
- [numba/core/target_extension.py](numba/core/target_extension.py)
- [numba/core/typing/context.py](numba/core/typing/context.py)
- [numba/cuda/initialize.py](numba/cuda/initialize.py)
- [numba/cuda/testing.py](numba/cuda/testing.py)
- [numba/cuda/tests/cudapy/test_overload.py](numba/cuda/tests/cudapy/test_overload.py)
- [numba/cuda/tests/cudapy/test_warning.py](numba/cuda/tests/cudapy/test_warning.py)
- [numba/np/ufunc/wrappers.py](numba/np/ufunc/wrappers.py)
- [numba/tests/test_config.py](numba/tests/test_config.py)
- [numba/tests/test_errorhandling.py](numba/tests/test_errorhandling.py)
- [numba/tests/test_target_extension.py](numba/tests/test_target_extension.py)

</details>



This page documents Numba's configuration system and debugging features. It covers how to customize Numba's behavior through environment variables and configuration files, as well as various debugging options to help understand and troubleshoot Numba-compiled code.

## Configuration System

Numba's configuration is centralized in `numba/core/config.py`. The system uses a priority-based approach where environment variables override persistent settings stored in a YAML configuration file.

The `_EnvReloader` class is responsible for managing this state, updating internal configuration attributes whenever the environment changes or the config is manually reloaded [numba/core/config.py:116-156]().

### Configuration File
If `pyyaml` is installed, Numba looks for a file named `.numba_config.yaml` in the current working directory [numba/core/config.py:10-15, 28](). This file allows users to set permanent preferences using a dictionary format mapping environment variable names (minus the `NUMBA_` prefix) to values [docs/source/reference/envvars.rst:14-30]().

### Configuration Flow Diagram
The following diagram illustrates how configuration values flow from user input to the core compiler components.

Title: Numba Configuration Resolution
```mermaid
flowchart TD
    subgraph "Input Sources"
        ENV["Environment Variables (NUMBA_*)"]
        YAML[".numba_config.yaml"]
    end

    subgraph "Core Entity: _EnvReloader"
        REL["_EnvReloader.update()"]
        PROC["_EnvReloader.process_environ()"]
    end

    subgraph "Code Entity: numba/core/config.py"
        DEV["DEVELOPER_MODE"]
        OPT_LVL["OPT (as _OptLevel)"]
        DEBUG_NRT["DEBUG_NRT"]
    end

    YAML --> REL
    ENV --> REL
    REL --> PROC
    PROC --> DEV
    PROC --> OPT_LVL
    PROC --> DEBUG_NRT
```

Sources: [numba/core/config.py:116-200](), [docs/source/reference/envvars.rst:1-41]()

## Environment Variables Overview

Numba uses environment variables to control optimization, hardware targeting, and diagnostic output.

| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `NUMBA_DEVELOPER_MODE` | Enables full tracebacks and disables help instructions. | [numba/core/config.py:198]() |
| `NUMBA_OPT` | Optimization level (0, 1, 2, 3, or 'max'). | [numba/core/config.py:105-113]() |
| `NUMBA_DEBUG_NRT` | Prints NRT refcount ops and enables memory markers. | [docs/source/reference/envvars.rst:120]() |
| `NUMBA_BOUNDSCHECK` | Globally enables/disables array bounds checking. | [docs/source/reference/envvars.rst:47]() |
| `NUMBA_FULL_TRACEBACKS` | Shows internal compiler frames in exceptions. | [docs/source/reference/envvars.rst:71]() |

For details, see [Build System and Environment Variables](#7.1).

Sources: [numba/core/config.py:73-113](), [docs/source/reference/envvars.rst:47-148]()

## Debugging and Inspection Tools

Numba provides several tools to inspect the state of the compiler and the generated code at various stages of the pipeline.

### Pipeline Inspection
Users can dump the Intermediate Representation (IR) at different stages:
*   **Numba IR**: Controlled by `NUMBA_DEBUG_FRONTEND` [docs/source/reference/envvars.rst:114-119]().
*   **LLVM IR**: High-level and low-level LLVM can be inspected via `NUMBA_DUMP_LLVM`.
*   **Assembly**: Final machine code can be dumped using `NUMBA_DUMP_ASSEMBLY`.

### Runtime Debugging (NRT)
The Numba Runtime (NRT) manages memory for arrays and objects. When `NUMBA_DEBUG_NRT` is enabled, NRT uses "safe" API variants (`NRT_MemInfo_alloc_safe`) that initialize memory with `0xCB` on allocation and `0xDE` on deallocation to help detect use-after-free and leaks [numba/core/runtime/context.py:31-40](), [docs/source/reference/envvars.rst:120-128]().

Title: NRT Debugging Architecture
```mermaid
flowchart LR
    subgraph "Compiler Logic"
        NRTC["NRTContext"]
        NRTD["nrtdynmod.py"]
    end

    subgraph "C-API Entities"
        SAFE["NRT_MemInfo_alloc_safe"]
        DEF["NRT_MemInfo_alloc"]
    end

    NRTC -- "if config.DEBUG_NRT" --> SAFE
    NRTC -- "else" --> DEF
    NRTD -- "defines" --> INC["NRT_incref"]
    NRTD -- "defines" --> DEC["NRT_decref"]
```

For details, see [Debugging and Inspection Tools](#7.2).

Sources: [numba/core/runtime/context.py:31-40](), [numba/core/runtime/nrtdynmod.py:46-120](), [docs/source/reference/envvars.rst:120-142]()

## Error Handling and Warnings

Numba's error system is designed to catch Python-level issues during the typing and lowering phases.

### Error Categories
Numba defines a hierarchy of exceptions in `numba/core/errors.py`. Key classes include:
*   `TypingError`: Raised when the type inference engine cannot resolve types for an operation [numba/core/errors.py:53]().
*   `LoweringError`: Raised when LLVM code generation fails [numba/core/errors.py:27]().
*   `NumbaPerformanceWarning`: Issued for inefficient code patterns, such as unnecessary object mode fallbacks or inefficient CUDA grid sizes [numba/core/errors.py:98](), [numba/cuda/tests/cudapy/test_warning.py:11-22]().

### Diagnostic Highlighting
Numba uses the `colorama` package to provide syntax highlighting in error messages [numba/core/errors.py:224-238](). This can be customized via `NUMBA_COLOR_SCHEME` or disabled via `NUMBA_DISABLE_ERROR_MESSAGE_HIGHLIGHTING` [docs/source/reference/envvars.rst:80-96]().

For details, see [Error Handling and Warnings](#7.3).

Sources: [numba/core/errors.py:1-60, 75-104](), [numba/cuda/tests/cudapy/test_warning.py:11-50]()

## Child Pages
- [Build System and Environment Variables](#7.1) — Document the build system, compilation options, and environment variables for configuring Numba's behavior.
- [Debugging and Inspection Tools](#7.2) — Explain debugging capabilities including IR/LLVM/assembly inspection, profiling, GDB integration, and integration with tools like Valgrind.
- [Error Handling and Warnings](#7.3) — Document Numba's error handling system, warning categories, and how to diagnose common compilation issues.

---

