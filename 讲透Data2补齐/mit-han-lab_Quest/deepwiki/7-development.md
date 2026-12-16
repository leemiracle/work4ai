<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 7 Development · fetched 2026-11-22 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to or extend the Quest framework. It covers the development environment setup, code organization, build workflow, and development practices. For installation instructions as an end-user, see [Installation](#1.1). For details on Quest's external dependencies, see [Dependencies](#7.1). For running tests, see [Testing](#7.2).

## Development Environment

Quest requires a development environment with CUDA support and a properly configured C++ toolchain. The framework uses a hybrid C++/CUDA and Python architecture, requiring both compiled binaries and Python packages to be built.

### Prerequisites

| Component | Requirement |
|-----------|-------------|
| CUDA | 11.8 or higher |
| GCC/G++ | 7.5.0 or higher |
| CMake | 3.18 or higher |
| Python | 3.10 or higher |
| Conda | For environment management |

### Environment Setup

Quest development uses a Conda environment to manage Python dependencies and ensure version compatibility. The build process is orchestrated through shell scripts that handle Git submodule initialization, CMake configuration, and package installation.

**Sources:** [pyproject.toml:1-32](), [.gitmodules:1-16]()

## Code Organization

The Quest repository is structured into distinct layers, each with specific responsibilities. Understanding this organization is essential for making targeted contributions.

### Directory Structure

```mermaid
graph TB
    subgraph "Source Code Directories"
        KernelsSrc["kernels/src/<br/>CUDA kernel implementations"]
        KernelsInclude["kernels/include/<br/>C++ header files"]
        QuestOps["quest/ops/csrc/<br/>PyBind11 bindings"]
        QuestPython["quest/<br/>Python model integration"]
        EvalPython["evaluation/<br/>Benchmark scripts"]
    end
    
    subgraph "Build Directories"
        KernelsBuild["kernels/build/<br/>CMake build artifacts"]
        OpsBuild["quest/ops/build/<br/>Python extension build"]
    end
    
    subgraph "Configuration Files"
        KernelsCMake["kernels/CMakeLists.txt"]
        OpsCMake["quest/ops/CMakeLists.txt"]
        PyProject["pyproject.toml"]
        SetupSh["setup.sh, build.sh"]
    end
    
    subgraph "Third-Party Dependencies"
        FlashInfer["kernels/3rdparty/flashinfer/"]
        Raft["kernels/3rdparty/raft/"]
        PyBind["kernels/3rdparty/pybind/"]
        GTest["kernels/3rdparty/googletest/"]
        NVBench["kernels/3rdparty/nvbench/"]
    end
    
    KernelsSrc --> KernelsBuild
    KernelsInclude --> KernelsBuild
    QuestOps --> OpsBuild
    
    KernelsCMake -.->|configures| KernelsBuild
    OpsCMake -.->|configures| OpsBuild
    PyProject -.->|defines| QuestPython
    SetupSh -.->|orchestrates| KernelsCMake
    SetupSh -.->|orchestrates| OpsCMake
    
    FlashInfer -.->|linked by| KernelsBuild
    Raft -.->|linked by| KernelsBuild
    PyBind -.->|used by| OpsBuild
    GTest -.->|linked by| KernelsBuild
    NVBench -.->|linked by| KernelsBuild
```

**Sources:** [.gitmodules:1-16]()

### Contribution Areas

The table below maps common contribution types to their corresponding code locations:

| Contribution Type | Primary Locations | Key Files |
|------------------|-------------------|-----------|
| New CUDA kernels | `kernels/src/`, `kernels/include/` | `append_paged_kv_cache_decode.cu`, `qk_apply_rotary_in_place.cu` |
| Kernel optimizations | `kernels/src/` | Existing `.cu` files |
| Python bindings | `quest/ops/csrc/` | `bind_*.cpp` files |
| Model integration | `quest/modeling_*.py` | `modeling_llama.py`, `modeling_mistral.py` |
| Attention mechanism | `quest/modeling_*.py` | `QuestAttention` class implementations |
| Evaluation scripts | `evaluation/` | `pred_longbench.py`, `pred_passkey.py`, etc. |
| Benchmarking | `evaluation/bench_*.py` | `bench_textgen.py`, `profile_textgen.py` |
| Configuration | `evaluation/config/` | `model2path.json`, `dataset2prompt.json` |

**Sources:** [pyproject.toml:1-32]()

## Build Workflow

Quest uses a multi-stage build process that compiles CUDA kernels, creates Python extension modules, and installs the Python package. Understanding this workflow is crucial for iterative development.

### Build Pipeline

```mermaid
flowchart TD
    subgraph "Stage 1: Git Submodules"
        InitSubmodules["git submodule update --init --recursive"]
        FlashInferClone["Clone flashinfer"]
        RaftClone["Clone raft"]
        PyBindClone["Clone pybind11"]
        GTestClone["Clone googletest"]
        NVBenchClone["Clone nvbench"]
    end
    
    subgraph "Stage 2: Kernel Build"
        KernelCMakeConfig["cmake -S kernels -B kernels/build<br/>Configure with CUDA, dependencies"]
        KernelCompile["cmake --build kernels/build<br/>Compile CUDA kernels"]
        KernelArtifacts["Build artifacts:<br/>bench_append_paged_kv_cache<br/>test_batch_decode<br/>libquest_kernels.a"]
    end
    
    subgraph "Stage 3: Python Extension Build"
        OpsCMakeConfig["cmake -S quest/ops -B quest/ops/build<br/>Link to PyTorch, quest_kernels"]
        OpsCompile["cmake --build quest/ops/build<br/>Compile PyBind11 bindings"]
        OpsArtifacts["Build artifacts:<br/>_kernels.cpython-*.so"]
    end
    
    subgraph "Stage 4: Python Package Install"
        PipInstall["pip install -e .<br/>Install quest package editable"]
        Dependencies["Install dependencies from pyproject.toml:<br/>torch, transformers, flash-attn"]
        QuestPackage["quest package ready<br/>import quest works"]
    end
    
    InitSubmodules --> FlashInferClone
    InitSubmodules --> RaftClone
    InitSubmodules --> PyBindClone
    InitSubmodules --> GTestClone
    InitSubmodules --> NVBenchClone
    
    FlashInferClone --> KernelCMakeConfig
    RaftClone --> KernelCMakeConfig
    GTestClone --> KernelCMakeConfig
    NVBenchClone --> KernelCMakeConfig
    
    KernelCMakeConfig --> KernelCompile
    KernelCompile --> KernelArtifacts
    
    PyBindClone --> OpsCMakeConfig
    KernelArtifacts --> OpsCMakeConfig
    OpsCMakeConfig --> OpsCompile
    OpsCompile --> OpsArtifacts
    
    OpsArtifacts --> PipInstall
    PipInstall --> Dependencies
    Dependencies --> QuestPackage
```

**Sources:** [.gitmodules:1-16](), [pyproject.toml:1-32]()

### Build Commands

The build process can be executed through automated scripts or manually for incremental development:

| Task | Command | Notes |
|------|---------|-------|
| Full setup | `bash setup.sh` | Initializes submodules, builds everything |
| Kernel build only | `bash scripts/build_kernels.sh` | Recompile CUDA kernels |
| Operator build only | `bash scripts/build_ops.sh` | Recompile Python bindings |
| Clean build | `rm -rf kernels/build quest/ops/build` | Remove build artifacts |
| Incremental kernel | `cd kernels/build && make -j` | Rebuild changed kernels only |
| Incremental ops | `cd quest/ops/build && make -j` | Rebuild changed bindings only |

### Build Targets

The kernel build system creates multiple CMake targets:

**Executable Targets:**
- `bench_append_paged_kv_cache` - NVBench benchmark for KV cache append operations
- `bench_qk_apply_rotary_in_place` - NVBench benchmark for RoPE operations
- `test_batch_decode` - GoogleTest unit tests for batch decoding

**Library Targets:**
- `quest_kernels` - Static library containing all CUDA kernels
- `_kernels` - Python extension module (from quest/ops build)

**Sources:** [.gitmodules:1-16]()

## Making Changes

Different types of contributions require modifications to different parts of the codebase. This section provides guidance on where and how to make common changes.

### Adding a New CUDA Kernel

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Header as "kernels/include/quest/kernel_name.cuh"
    participant Impl as "kernels/src/kernel_name.cu"
    participant CMake as "kernels/CMakeLists.txt"
    participant Binding as "quest/ops/csrc/bind_kernels.cpp"
    participant Python as "quest/ops/__init__.py"
    
    Dev->>Header: 1. Define kernel signature
    Note over Header: Add function declaration<br/>with CUDA launch params
    
    Dev->>Impl: 2. Implement kernel
    Note over Impl: Write __global__ function<br/>and host wrapper
    
    Dev->>CMake: 3. Add to build
    Note over CMake: Add kernel_name.cu to<br/>cuda_add_library or executable
    
    Dev->>Binding: 4. Create PyBind11 binding
    Note over Binding: Use py::module::def to<br/>expose kernel to Python
    
    Dev->>Python: 5. Import in Python
    Note over Python: Add wrapper function<br/>for torch.Tensor conversion
```

**Key Steps:**

1. **Create header file** in `kernels/include/quest/` with kernel declaration
2. **Implement kernel** in `kernels/src/` with CUDA code
3. **Update CMakeLists.txt** to include new source file in compilation
4. **Add PyBind11 binding** in `quest/ops/csrc/` to expose to Python
5. **Write Python wrapper** in `quest/ops/` for tensor handling
6. **Rebuild** using `bash scripts/build_kernels.sh && bash scripts/build_ops.sh`

**Sources:** [.gitmodules:1-16]()

### Modifying Model Integration

To modify Quest's integration with transformer models (e.g., adding support for a new model family or changing attention behavior):

**File Locations:**
- `quest/modeling_llama.py` - Llama model integration with `QuestLlamaForCausalLM`
- `quest/modeling_mistral.py` - Mistral model integration with `QuestMistralForCausalLM`
- `quest/modeling_flash_attn/` - Flash Attention 2 integration with Quest modifications

**Key Classes to Modify:**
- `QuestAttention` - Core attention mechanism with query-aware sparsity
- `QuestDecoderLayer` - Decoder layer wrapper
- `Quest*ForCausalLM` - Top-level model class

**Typical Modifications:**
1. Adjust token criticality estimation in `QuestAttention.forward()`
2. Change page selection logic in attention mechanism
3. Modify KV cache management in `update_kv_cache()`
4. Add configuration parameters to model initialization

After changes, test with `python example_demo.py` to verify functionality.

**Sources:** [pyproject.toml:9-28]()

### Extending Evaluation Framework

To add new evaluation tasks or benchmarks:

**Accuracy Evaluation:**
- Add dataset to `evaluation/pred_longbench.py` for LongBench-style tasks
- Create new prediction script following pattern of `pred_passkey.py` or `pred_ppl.py`
- Update configuration in `evaluation/config/dataset2prompt.json` and `evaluation/config/dataset2maxlen.json`

**Performance Benchmarking:**
- Add kernel benchmarks in `kernels/benchmarks/` using NVBench framework
- Create end-to-end benchmarks following pattern of `evaluation/bench_textgen.py`
- Add profiling configurations to `evaluation/profile_textgen.py`

**Sources:** [pyproject.toml:9-28]()

## Development Tools

### Build Scripts

Quest provides several convenience scripts for development:

| Script | Purpose |
|--------|---------|
| `setup.sh` | Initial setup: submodules, build, install |
| `scripts/build_kernels.sh` | Rebuild CUDA kernels only |
| `scripts/build_ops.sh` | Rebuild Python operators only |
| `build.sh` | Full rebuild of all components |

### Dependency Management

Quest uses a combination of Python dependencies (managed via `pip` and `pyproject.toml`) and C++ dependencies (managed via Git submodules). 

**Python Dependencies:**
Pinned versions in `pyproject.toml` ensure reproducibility:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.5.0 | PyTorch framework |
| `transformers` | 4.45.2 | HuggingFace models |
| `flash-attn` | 2.6.3 (implied) | Flash Attention 2 |
| `accelerate` | 1.0.1 | Model loading/distribution |
| `datasets` | 3.0.1 | Dataset management |
| `wandb` | 0.18.5 | Experiment tracking |

For complete dependency information, see [Dependencies](#7.1).

**C++ Dependencies (Git Submodules):**

| Submodule | Purpose | Location |
|-----------|---------|----------|
| `flashinfer` | Attention kernel baselines | `kernels/3rdparty/flashinfer/` |
| `raft` | GPU algorithm primitives | `kernels/3rdparty/raft/` |
| `pybind11` | Python-C++ bindings | `kernels/3rdparty/pybind/` |
| `googletest` | C++ unit testing | `kernels/3rdparty/googletest/` |
| `nvbench` | CUDA benchmarking | `kernels/3rdparty/nvbench/` |

**Sources:** [pyproject.toml:1-32](), [.gitmodules:1-16]()

### Testing Framework

Quest includes multiple testing levels:
- **Unit tests** for CUDA kernels using GoogleTest (see [Testing](#7.2))
- **Integration tests** for Python operators
- **End-to-end tests** for model inference

Run all tests with the testing framework detailed in [Testing](#7.2).

### Debugging

For debugging CUDA kernels:
1. Build with debug symbols: `cmake -DCMAKE_BUILD_TYPE=Debug`
2. Use `cuda-gdb` for kernel debugging
3. Enable CUDA error checking in code
4. Use NVBench profiling to identify performance bottlenecks

For debugging Python code:
1. Use `python -m pdb script.py` for interactive debugging
2. Add `import pdb; pdb.set_trace()` for breakpoints
3. Use PyTorch's profiler: `torch.profiler.profile()` (see [End-to-End Benchmarks](#6.2))

**Sources:** [.gitmodules:1-16]()

## Development Workflow

A typical development iteration follows this pattern:

```mermaid
flowchart LR
    subgraph "Development Cycle"
        Edit["1. Edit source code<br/>kernels/src/*.cu<br/>quest/*.py"]
        Build["2. Build changes<br/>make -j in build/"]
        UnitTest["3. Run unit tests<br/>test_batch_decode"]
        IntegTest["4. Run integration tests<br/>example_demo.py"]
        Benchmark["5. Profile performance<br/>bench_textgen.py"]
        Commit["6. Commit changes<br/>git commit"]
    end
    
    Edit --> Build
    Build --> UnitTest
    UnitTest --> IntegTest
    IntegTest --> Benchmark
    Benchmark --> Commit
    Commit -.->|next iteration| Edit
    
    Build -.->|build fails| Edit
    UnitTest -.->|test fails| Edit
    IntegTest -.->|accuracy issue| Edit
    Benchmark -.->|performance issue| Edit
```

**Best Practices:**

1. **Incremental builds**: Only rebuild changed components
2. **Test early**: Run unit tests after kernel changes
3. **Profile often**: Use benchmarks to catch performance regressions
4. **Version control**: Commit working states frequently
5. **Documentation**: Update docstrings and wiki pages with changes

**Sources:** [.gitmodules:1-16](), [pyproject.toml:1-32]()

## Code Style and Conventions

Quest follows standard conventions for C++/CUDA and Python code:

**C++/CUDA:**
- Use snake_case for functions and variables
- Use PascalCase for classes and structs
- Indent with 2 spaces
- Include header guards in all `.h`/`.cuh` files
- Document kernel parameters and launch configurations

**Python:**
- Follow PEP 8 style guidelines
- Use snake_case for functions and variables
- Use PascalCase for classes
- Indent with 4 spaces
- Type hints encouraged for function signatures
- Docstrings for public APIs

**Sources:** [pyproject.toml:1-32]()

## Next Steps

For detailed information on specific development topics:
- **Dependencies**: See [Dependencies](#7.1) for complete dependency management
- **Testing**: See [Testing](#7.2) for running and adding tests
- **Build System**: See [Build System](#3.4) for CMake configuration details
- **CUDA Kernels**: See [CUDA Kernels](#3.1) for kernel implementation details
- **Model Integration**: See [Model Integration](#3.2) for transformer integration

---

