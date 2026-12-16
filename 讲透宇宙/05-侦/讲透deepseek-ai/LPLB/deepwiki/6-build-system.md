<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/LPLB · page 6 Build System · fetched 2026-11-24 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/plugin.cpp](csrc/plugin.cpp)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides an overview of LPLB's build system, which uses a sophisticated two-stage compilation strategy to combine build-time C++ extension compilation with runtime CUDA kernel specialization. This approach enables LPLB to adapt to different problem sizes and hardware configurations without requiring recompilation of the entire package.

For detailed information about:
- Build configuration files and extension builder setup, see [Build Configuration](#6.1)
- Dependency acquisition and resource file management, see [Dependency Management](#6.2)
- NVRTC-based runtime compilation and kernel caching, see [Runtime Compilation and Caching](#6.3)
- Development tools and code quality standards, see [Code Quality Standards](#7.2)

## Two-Stage Compilation Architecture

LPLB employs a two-stage compilation model that separates generic infrastructure from problem-specific optimizations:

```mermaid
graph TB
    subgraph "Stage 1: Build Time"
        PyProject["pyproject.toml<br/>Package Metadata"]
        Setup["setup.py<br/>Extension Builder"]
        PluginSrc["csrc/plugin.cpp<br/>C++ Source"]
        TorchBuilder["torch.utils.cpp_extension<br/>CUDAExtension"]
        
        PyProject --> Setup
        Setup --> TorchBuilder
        PluginSrc --> TorchBuilder
        TorchBuilder --> CompiledExt["lplb._cpp.so<br/>Compiled Extension"]
    end
    
    subgraph "Stage 2: Runtime"
        Template["resources/csrc-tmpl/minilp.cu<br/>CUDA Template"]
        CompiledExt --> RuntimeCompiler["compiled_solver::compile_cubin<br/>NVRTC Compilation"]
        Template --> RuntimeCompiler
        MatHDX["resources/mathdx/<br/>cuSolverDx Libraries"]
        MatHDX --> LinkStep["NVJitLink<br/>Library Linking"]
        RuntimeCompiler --> LinkStep
        LinkStep --> Cache["~/.lplb/cache/<br/>Compiled Kernels"]
    end
    
    subgraph "Deployment"
        Install["pip install lplb"]
        Install --> Stage1
        Stage1["Build Stage 1<br/>setuptools.build_meta"]
        Stage1 --> InstPackage["Installed Package<br/>lplb/"]
        InstPackage --> CompiledExt
        InstPackage --> Resources["lplb/resources/"]
        Resources --> Template
        Resources --> MatHDX
    end
    
    subgraph "Execution"
        UserCode["User Code<br/>from lplb import Planner"]
        UserCode --> CompiledExt
        CompiledExt --> Stage2
        Stage2["First Use:<br/>Runtime Stage 2"]
        Stage2 --> Cache
        SubsequentUse["Subsequent Use:<br/>Load from Cache"]
        Cache --> SubsequentUse
    end
```

**Sources:** [setup.py:1-51](), [csrc/plugin.cpp:149-327](), [pyproject.toml:1-39]()

### Stage 1: Build-Time C++ Extension Compilation

During package installation, `setup.py` compiles the C++ plugin into a Python extension module (`lplb._cpp.so`). This module provides the `CompiledSolver` class, which manages CUDA kernel compilation and execution.

Key characteristics:
- **One-time compilation** during `pip install`
- **Generic infrastructure** that works for any problem size
- **Links with system libraries**: NVRTC, NVJitLink, CUDA runtime
- **Optional NVSHMEM integration** detected at build time

The build process uses PyTorch's `CUDAExtension` builder, which handles CUDA include paths, library linking, and compilation flags automatically. The extension links against three critical NVIDIA libraries: `nvrtc` for runtime compilation, `nvJitLink` for linking, and `cuda` for driver API access.

**Sources:** [setup.py:14-50](), [csrc/plugin.cpp:18-21]()

### Stage 2: Runtime CUDA Kernel Specialization

When `CompiledSolver` is first instantiated with specific parameters (e.g., `group_size=8`, `dup_per_rank=2`), it compiles specialized CUDA kernels using NVRTC. This compilation happens at runtime and produces a `cubin` file that is cached for reuse.

Key characteristics:
- **Deferred compilation** until first use with specific parameters
- **Problem-specific optimization** based on `group_size`, `dup_per_rank`, `block_dim`
- **Cache reuse** for identical parameter combinations
- **Automatic specialization** without user intervention

The runtime compilation process reads the CUDA template from `resources/csrc-tmpl/minilp.cu`, applies compile-time constants (e.g., `GROUP_SIZE`, `DUP_PER_RANK`), compiles to LTO IR, links with cuSolverDx's pre-compiled library, and produces a cubin file. Hash-based caching ensures that identical configurations reuse cached binaries.

**Sources:** [csrc/plugin.cpp:149-327]()

## Build Components

### Extension Module Structure

The `lplb._cpp` extension module exposes the `CompiledSolver` class to Python via pybind11:

| Method | Purpose | Stage |
|--------|---------|-------|
| `__init__` | Initialize solver, trigger kernel compilation | Build-time + Runtime |
| `init_comm` | Initialize distributed communication buffers | Runtime |
| `solve` | Launch LP solver kernel | Runtime |
| `count_idx` | Launch workload counting kernel | Runtime |
| `map_idx` | Launch index mapping kernel | Runtime |

The constructor signature specifies problem dimensions that determine kernel specialization:

```python
CompiledSolver(
    resource_path: str,      # Path to lplb/resources
    n_group: int,            # Number of expert groups
    group_size: int,         # Experts per group (compile-time constant)
    dup_per_rank: int,       # Redundancy level (compile-time constant)
    block_dim: int,          # CUDA block size (compile-time constant)
    n_local_experts: int,    # Experts on this rank
    n_combined_experts: int, # Combined expert count
    pg: ProcessGroup         # torch.distributed group
)
```

**Sources:** [csrc/plugin.cpp:663-679](), [csrc/plugin.cpp:459-470]()

### Resource Files

The package installation includes several resource files that are essential for runtime compilation:

```mermaid
graph TB
    Resources["lplb/resources/"]
    
    Resources --> SrcTmpl["csrc-tmpl/<br/>CUDA Templates"]
    SrcTmpl --> MinilpCu["minilp.cu<br/>LP Solver Kernel Template"]
    
    Resources --> MatHDX["mathdx/<br/>cuSolverDx Library"]
    MatHDX --> Lib["lib/libcusolverdx.fatbin<br/>Pre-compiled Library"]
    MatHDX --> Include["include/**/*<br/>Header Files"]
    MatHDX --> External["external/cutlass/<br/>CUTLASS Headers"]
```

These resources are specified in `pyproject.toml` under `[tool.setuptools.package-data]` and are included in the wheel during build. The `resource_path` parameter passed to `CompiledSolver` must point to this directory.

**Sources:** [pyproject.toml:32-38]()

## Conditional Feature Compilation

LPLB supports optional NVSHMEM integration for optimized distributed communication. The build system detects NVSHMEM availability at build time and conditionally compiles features:

```mermaid
graph LR
    SetupPy["setup.py"]
    
    SetupPy --> CheckDeepEP{"deep_ep_cpp<br/>module found?"}
    CheckDeepEP -->|Yes| EnableNVSHMEM["Define USE_NVSHMEM<br/>Link with NVSHMEM<br/>Include NVSHMEM headers"]
    CheckDeepEP -->|No| NoNVSHMEM["Build without NVSHMEM<br/>Fallback to torch.distributed"]
    
    EnableNVSHMEM --> Plugin["lplb._cpp.so<br/>with NVSHMEM support"]
    NoNVSHMEM --> Plugin2["lplb._cpp.so<br/>without NVSHMEM"]
```

The detection logic in `setup.py`:

```python
deep_ep_path = importlib.util.find_spec('deep_ep_cpp')
if deep_ep_path:
    deep_ep_path = deep_ep_path.origin
    nvshmem_dir = os.environ['NVSHMEM_DIR']
```

When `deep_ep_cpp` is available, the build system:
1. Defines `-DUSE_NVSHMEM` preprocessor macro
2. Adds `-DNVSHMEM_DIR` and `-DDEEP_EP_SO` path definitions
3. Includes NVSHMEM headers from `$NVSHMEM_DIR/include`
4. Links against the DeepEP shared object with proper rpath settings

This enables `#ifdef USE_NVSHMEM` blocks in `plugin.cpp` to compile NVSHMEM-specific code paths, including the `init_comm` method and RDMA buffer management.

**Sources:** [setup.py:9-46](), [csrc/plugin.cpp:38-40](), [csrc/plugin.cpp:90-106]()

## Compilation Flow

The complete build and execution flow follows this sequence:

```mermaid
graph TB
    User["User runs:<br/>pip install lplb"]
    
    User --> PipBuild["pip invokes<br/>setuptools.build_meta"]
    PipBuild --> ReadPyProj["Read pyproject.toml<br/>dependencies + metadata"]
    ReadPyProj --> InvokeSetup["Execute setup.py"]
    
    InvokeSetup --> DetectNVSHMEM{"NVSHMEM<br/>available?"}
    DetectNVSHMEM -->|Yes| SetFlags1["Set USE_NVSHMEM<br/>NVSHMEM_DIR<br/>DEEP_EP_SO"]
    DetectNVSHMEM -->|No| SetFlags2["Build without NVSHMEM"]
    
    SetFlags1 --> BuildExt["torch.utils.cpp_extension.BuildExtension"]
    SetFlags2 --> BuildExt
    
    BuildExt --> CompileCpp["Compile csrc/plugin.cpp<br/>Link nvrtc, nvJitLink, cuda"]
    CompileCpp --> GenSO["Generate lplb._cpp.so"]
    
    GenSO --> CopyRes["Copy resources/<br/>to site-packages/lplb/"]
    CopyRes --> Installed["Package installed"]
    
    Installed --> UserImport["User imports:<br/>from lplb import Planner"]
    UserImport --> CreatePlanner["Planner.__init__<br/>creates CompiledSolver"]
    
    CreatePlanner --> CheckCache{"Kernel cached<br/>for params?"}
    CheckCache -->|Yes| LoadCache["Load from<br/>~/.lplb/cache/"]
    CheckCache -->|No| RuntimeComp["Runtime Compilation<br/>compile_cubin"]
    
    RuntimeComp --> ReadTemplate["Read minilp.cu template"]
    ReadTemplate --> NVRTCCompile["NVRTC compilation<br/>with -DGROUP_SIZE etc"]
    NVRTCCompile --> NVJitLinkStep["NVJitLink linking<br/>with libcusolverdx.fatbin"]
    NVJitLinkStep --> SaveCache["Save cubin to<br/>~/.lplb/cache/"]
    
    SaveCache --> LoadModule["cudaLibraryLoadFromFile"]
    LoadCache --> LoadModule
    LoadModule --> Ready["Kernels ready for launch"]
```

**Sources:** [setup.py:1-51](), [csrc/plugin.cpp:149-327](), [csrc/plugin.cpp:329-352]()

## Build Outputs

After successful installation, the package structure is:

```
site-packages/lplb/
├── __init__.py                    # Python API
├── planner.py                     # Planner class
├── eplb.py                        # EPLB functions
├── _cpp.so                        # Compiled extension (build-time)
└── resources/
    ├── csrc-tmpl/
    │   └── minilp.cu              # CUDA kernel template
    └── mathdx/
        ├── lib/
        │   └── libcusolverdx.fatbin  # Pre-compiled library
        ├── include/                  # cuSolverDx headers
        └── external/                 # CUTLASS dependencies

~/.lplb/cache/                     # Runtime compilation cache
├── minilp_solve_8x2.cu_<hash>/
│   ├── cubin                      # Compiled kernel binary
│   ├── cu                         # Source snapshot
│   └── options                    # Compilation options
└── minilp_solve_16x4.cu_<hash>/
    └── ...
```

The cache directory stores compiled kernels organized by parameter hash. Each cached kernel includes the source snapshot and compilation options to detect hash collisions.

**Sources:** [pyproject.toml:32-38](), [csrc/plugin.cpp:207-244]()

## Build Requirements

The build system requires:

| Component | Purpose | Detected By |
|-----------|---------|-------------|
| CUDA Toolkit | C++ compilation, NVRTC, NVJitLink | PyTorch CUDA extension |
| PyTorch | Extension builder, tensor operations | `setup.py` imports |
| setuptools | Build backend | `pyproject.toml` |
| cuSolverDx | Math library (runtime linking) | Included in resources |
| NVSHMEM | Optional distributed communication | `importlib.util.find_spec` |
| DeepEP | Optional optimized buffer sync | `importlib.util.find_spec` |

The CUDA Toolkit version must support the target GPU architecture. The plugin automatically detects the compute capability at runtime using `cudaGetDeviceProperties` and compiles for the appropriate `sm_XX` architecture.

**Sources:** [setup.py:1-51](), [csrc/plugin.cpp:150-154](), [pyproject.toml:1-3]()

## Cache Management

Compiled kernels are cached with a hash-based naming scheme to enable reuse across runs and processes:

```mermaid
graph TB
    CompileRequest["Compilation Request<br/>group_size, dup_per_rank, etc"]
    
    CompileRequest --> HashInput["Hash Inputs:<br/>kernel_source<br/>compilation options<br/>template parameters"]
    HashInput --> ComputeHash["Compute Hash<br/>vector_string_hash"]
    ComputeHash --> CachePath["Cache Path:<br/>~/.lplb/cache/minilp_solve_GxD_HASH/"]
    
    CachePath --> CheckExists{"Directory<br/>exists?"}
    CheckExists -->|Yes| Validate["Validate:<br/>Check source matches<br/>Check options match"]
    CheckExists -->|No| Compile["NVRTC Compilation"]
    
    Validate --> Match{"Validation<br/>passed?"}
    Match -->|Yes| UseCached["Return cached cubin"]
    Match -->|No| CollisionErr["Hash collision error<br/>LPLB_ASSERT fails"]
    
    Compile --> TempDir["Create temp directory:<br/>~/.lplb/tmp/..._hostname_pid/"]
    TempDir --> SaveFiles["Save cubin, cu, options"]
    SaveFiles --> AtomicMove{"Cache dir<br/>exists?"}
    AtomicMove -->|No| Rename["Atomic rename<br/>tmp → cache"]
    AtomicMove -->|Yes| RemoveTemp["Remove temp dir<br/>Another process won race"]
    
    Rename --> UseCached
    RemoveTemp --> UseCached
```

The hash collision detection ensures correctness by comparing the cached source and options against the current compilation request. If a collision is detected (hash matches but content differs), the build fails with an assertion error.

The atomic move from temporary to cache directory handles concurrent compilation from multiple processes. If the cache directory already exists when attempting to rename, it means another process completed compilation first, so the temporary directory is simply removed.

**Sources:** [csrc/plugin.cpp:108-118](), [csrc/plugin.cpp:207-327]()

---

