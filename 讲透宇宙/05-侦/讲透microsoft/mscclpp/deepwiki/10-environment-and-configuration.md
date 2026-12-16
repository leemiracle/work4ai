<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 10 Environment and Configuration · fetched 2026-11-24 -->

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/templates/deploy.yml](.azure-pipelines/templates/deploy.yml)
- [.azure-pipelines/templates/ut-npkit.yml](.azure-pipelines/templates/ut-npkit.yml)
- [include/mscclpp/env.hpp](include/mscclpp/env.hpp)
- [include/mscclpp/errors.hpp](include/mscclpp/errors.hpp)
- [include/mscclpp/npkit/npkit.hpp](include/mscclpp/npkit/npkit.hpp)
- [test/deploy/setup.sh](test/deploy/setup.sh)
- [test/unit/errors_tests.cc](test/unit/errors_tests.cc)
- [tools/npkit/build_and_run_npkit.sh](tools/npkit/build_and_run_npkit.sh)
- [tools/npkit/npkit_trace_generator.py](tools/npkit/npkit_trace_generator.py)

</details>



This document covers MSCCL++'s environment variable system, configuration management, and profiling instrumentation. The environment system provides centralized configuration control for debugging, transport selection, execution plans, and performance tuning across all MSCCL++ components.

For information about the broader communication infrastructure that these environment variables configure, see [Core Communication Infrastructure](#2). For details about execution plans referenced by some environment variables, see [Execution System](#5).

## Environment System Architecture

MSCCL++ uses a singleton `Env` class to manage all environment variables, providing a centralized configuration system that's accessible throughout the codebase via the `env()` function [include/mscclpp/env.hpp:16-20]().

TITILE: Environment Configuration Flow
```mermaid
graph TB
    subgraph "Environment Variable Sources"
        SHELL["Shell Environment<br/>'export MSCCLPP_DEBUG=INFO'"]
        LAUNCHER["MPI/SLURM Launcher<br/>'mpirun -x MSCCLPP_*'"]
        SCRIPT["Setup Scripts<br/>'setup.sh'"]
    end
    
    subgraph "Environment Processing"
        ENV_CLASS["mscclpp::Env class<br/>Constructor reads vars"]
        ENV_SINGLETON["mscclpp::env() function<br/>Returns shared_ptr&lt;Env&gt;"]
    end
    
    subgraph "Configuration Categories"
        DEBUG_CONFIG["Debug & Logging<br/>'MSCCLPP_LOG_LEVEL'"]
        TRANSPORT_CONFIG["Transport Selection<br/>'MSCCLPP_IBV_MODE'"]
        NPKIT_CONFIG["Profiling<br/>'MSCCLPP_NPKIT_DUMP_DIR'"]
        NCCL_CONFIG["NCCL Fallback<br/>'MSCCLPP_NCCL_LIB_PATH'"]
    end
    
    subgraph "Consumer Components"
        BOOTSTRAP["TcpBootstrap<br/>Socket configuration"]
        IB_CONN["IbConnection<br/>HCA selection"]
        NPKIT_CORE["NpKit::Init<br/>Trace activation"]
        NCCL_COMPAT["NCCL Compatibility<br/>Fallback logic"]
    end
    
    SHELL --> ENV_CLASS
    LAUNCHER --> ENV_CLASS
    SCRIPT --> ENV_CLASS
    
    ENV_CLASS --> ENV_SINGLETON
    
    ENV_SINGLETON --> DEBUG_CONFIG
    ENV_SINGLETON --> TRANSPORT_CONFIG
    ENV_SINGLETON --> NPKIT_CONFIG
    ENV_SINGLETON --> NCCL_CONFIG
    
    DEBUG_CONFIG --> BOOTSTRAP
    TRANSPORT_CONFIG --> IB_CONN
    NPKIT_CONFIG --> NPKIT_CORE
    NCCL_CONFIG --> NCCL_COMPAT
```
Sources: [include/mscclpp/env.hpp:10-117](), [test/deploy/setup.sh:34-38]()

## Configuration Categories

### Debug and Logging
MSCCL++ provides a sophisticated logging system controlled by environment variables. It distinguishes between "Debug" (legacy/internal) and "Log" (modern/structured) systems.

*   **`MSCCLPP_LOG_LEVEL`**: Sets the minimum severity to log (DEBUG, INFO, WARN, ERROR) [include/mscclpp/env.hpp:35-37]().
*   **`MSCCLPP_LOG_SUBSYS`**: Filters logs by subsystem (ENV, GPU, NET, CONN, EXEC, NCCL, ALL). Supports inversion using the `^` prefix [include/mscclpp/env.hpp:39-43]().
*   **`MSCCLPP_DEBUG`**: Legacy flag for controlling internal debug output (VERSION, WARN, INFO, ABORT, TRACE) [include/mscclpp/env.hpp:22-23]().

### Transport and Network
Variables in this category tune how MSCCL++ interacts with hardware:
*   **`MSCCLPP_IBV_MODE`**: Selects the IB stack implementation, such as `host` (RDMA atomics) or `host-no-atomic` [include/mscclpp/env.hpp:57-61]().
*   **`MSCCLPP_HCA_DEVICES`**: Manually specifies which InfiniBand HCA devices to use per GPU [include/mscclpp/env.hpp:48-51]().
*   **`MSCCLPP_SOCKET_IFNAME`**: Forces the `TcpBootstrap` to use a specific network interface [include/mscclpp/env.hpp:72-74]().

### NCCL Compatibility and Fallback
When running through the NCCL compatibility layer, MSCCL++ can fallback to a standard NCCL/RCCL library for unsupported operations.
*   **`MSCCLPP_NCCL_LIB_PATH`**: Path to the fallback library [include/mscclpp/env.hpp:92-94]().
*   **`MSCCLPP_FORCE_NCCL_FALLBACK_OPERATION`**: Comma-separated list of operations (e.g., `allreduce`, `broadcast`) to always run via the fallback library [include/mscclpp/env.hpp:96-99]().

For details, see [Environment Variables and Logging](#10.1).

## NpKit Profiling and Instrumentation
NpKit is a fine-grained profiling toolkit integrated into MSCCL++. It allows for high-fidelity event collection on both CPU and GPU with minimal overhead.

*   **Event Collection**: Enabled by setting `MSCCLPP_NPKIT_DUMP_DIR` [include/mscclpp/env.hpp:83-85]().
*   **Instrumentation**: Events are collected using `NpKit::CollectGpuEventShm` on the device [include/mscclpp/npkit/npkit.hpp:44-56]() and `NpKit::CollectCpuEvent` on the host [include/mscclpp/npkit/npkit.hpp:73]().
*   **Trace Generation**: A Python utility `npkit_trace_generator.py` converts raw binary dumps into Chrome Tracing JSON format [tools/npkit/npkit_trace_generator.py:11-159]().

TITLE: NpKit Data Flow and Code Entities
```mermaid
graph LR
    subgraph "Device Space (GPU)"
        KERNEL["GPU Kernel<br/>(Execution)"]
        NP_SHM["NpKitEventCollectContext<br/>(Shared Memory)"]
        NP_GPU_BUF["gpu_event_buffers_<br/>(Global Memory)"]
    end

    subgraph "Host Space (CPU)"
        NP_CPU_BUF["cpu_event_buffers_<br/>(Host Memory)"]
        NP_DUMP["NpKit::Dump()<br/>(File System)"]
    end

    subgraph "Post-Processing"
        PY_GEN["npkit_trace_generator.py"]
        JSON["npkit_event_trace.json"]
    end

    KERNEL -- "CollectGpuEventShm" --> NP_SHM
    NP_SHM -- "StoreGpuEventShm" --> NP_GPU_BUF
    NP_GPU_BUF -- "cudaMemcpy" --> NP_DUMP
    NP_CPU_BUF -- "fwrite" --> NP_DUMP
    NP_DUMP -- "Raw Binary" --> PY_GEN
    PY_GEN -- "JSON Trace" --> JSON
```
Sources: [include/mscclpp/npkit/npkit.hpp:29-101](), [tools/npkit/npkit_trace_generator.py:103-159]()

For details, see [NpKit Profiling and Instrumentation](#10.2).

## Error Handling
MSCCL++ uses a structured error system defined in `mscclpp::ErrorCode` [include/mscclpp/errors.hpp:12-20](). This includes specific exception classes for different layers:
*   `SysError`: For system call failures [include/mscclpp/errors.hpp:69-73]().
*   `CudaError` / `CuError`: For CUDA runtime and driver errors [include/mscclpp/errors.hpp:76-87]().
*   `IbError`: For InfiniBand verbs failures [include/mscclpp/errors.hpp:89-94]().

Sources: [include/mscclpp/errors.hpp:1-98](), [test/unit/errors_tests.cc:11-34]()

---

