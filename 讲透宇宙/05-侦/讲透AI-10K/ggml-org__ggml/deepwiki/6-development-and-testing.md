<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/common-ggml.cpp](examples/common-ggml.cpp)
- [examples/common-ggml.h](examples/common-ggml.h)
- [include/ggml-metal.h](include/ggml-metal.h)
- [scripts/sync-llama-am.sh](scripts/sync-llama-am.sh)
- [scripts/sync-llama.last](scripts/sync-llama.last)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [scripts/sync-whisper-am.sh](scripts/sync-whisper-am.sh)
- [scripts/sync-whisper.last](scripts/sync-whisper.last)
- [scripts/sync-whisper.sh](scripts/sync-whisper.sh)
- [src/ggml-blas/CMakeLists.txt](src/ggml-blas/CMakeLists.txt)
- [src/ggml-blas/ggml-blas.cpp](src/ggml-blas/ggml-blas.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This page provides a high-level overview of development workflows for GGML, covering upstream synchronization procedures, testing frameworks, and continuous integration processes. The development workflow involves maintaining compatibility with upstream projects while ensuring robust testing across multiple hardware backends.

## Synchronization with Upstream Projects

GGML maintains bidirectional synchronization with `llama.cpp` and `whisper.cpp` repositories, where GGML serves as the core tensor computation engine. Changes made to GGML components within these projects are systematically synchronized back to the standalone GGML repository using automated patch-based workflows.

For details, see [Synchronization with Upstream Projects](#6.1).

### Synchronization Architecture

**Diagram: Upstream Synchronization Workflow**
```mermaid
graph TB
    subgraph Upstream_Repos ["Upstream Repositories"]
        LlamaRepo["../llama.cpp/ggml/"]
        WhisperRepo["../whisper.cpp/ggml/"]
    end
    
    subgraph GGML_Repo ["GGML Repository"]
        SyncLlamaLast["scripts/sync-llama.last"]
        SyncWhisperLast["scripts/sync-whisper.last"]
        SyncLlamaAm["scripts/sync-llama-am.sh"]
        SyncWhisperAm["scripts/sync-whisper-am.sh"]
        GGMLSrc["src/ggml*.c"]
        GGMLInc["include/ggml*.h"]
    end
    
    subgraph Patch_Process ["Patch Generation Process"]
        GitLog["git log --oneline"]
        FormatPatch["git format-patch"]
        GitAm["git am"]
    end
    
    LlamaRepo --> GitLog
    WhisperRepo --> GitLog
    SyncLlamaLast --> GitLog
    SyncWhisperLast --> GitLog
    
    GitLog --> FormatPatch
    FormatPatch --> GitAm
    GitAm --> GGMLSrc
    GitAm --> GGMLInc
    GitAm --> SyncLlamaLast
    GitAm --> SyncWhisperLast
    
    SyncLlamaAm --> Patch_Process
    SyncWhisperAm --> Patch_Process
```

Sources: [scripts/sync-llama-am.sh:48-49](), [scripts/sync-whisper-am.sh:34-35](), [scripts/sync-llama.last:1](), [scripts/sync-whisper.last:1]()

### Synchronization Methods

GGML provides two synchronization approaches for each upstream project. The `scripts/sync-llama-am.sh` script specifically filters out commits already containing GGML or Whisper PR tags to avoid duplicate synchronization [scripts/sync-llama-am.sh:49](). It also performs path transformation to map the upstream directory structure (e.g., `ggml/src/`) to the local repository structure [scripts/sync-llama-am.sh:135-154]().

| Method | Script | Description |
|---------|--------|-------------|
| **Direct Copy** | `scripts/sync-llama.sh` | Simple file copying using `cp -rpv` [scripts/sync-llama.sh:3-21]() |
| **Direct Copy** | `scripts/sync-whisper.sh` | Simple file copying using `cp -rpv` [scripts/sync-whisper.sh:3-17]() |
| **Git Patches** | `scripts/sync-llama-am.sh` | Advanced patch-based synchronization with `git am` and PR number rewriting [scripts/sync-llama-am.sh:11-167]() |
| **Git Patches** | `scripts/sync-whisper-am.sh` | Advanced patch-based synchronization with `git am` [scripts/sync-whisper-am.sh:11-138]() |

Sources: [scripts/sync-llama.sh:3-21](), [scripts/sync-whisper.sh:3-17](), [scripts/sync-llama-am.sh:11-167](), [scripts/sync-whisper-am.sh:11-138]()

## Testing Framework and Validation

GGML's testing infrastructure centers on `tests/test-backend-ops.cpp`, a comprehensive validation framework that tests tensor operations across all hardware backends [tests/CMakeLists.txt:165-170](). The framework supports multiple test modes, output formats, and automated backend compatibility checking.

For details, see [Testing Framework and Validation](#6.2).

### Test Framework Architecture

**Diagram: test-backend-ops.cpp Core Components**
```mermaid
graph TB
    subgraph Test_Execution ["Test Execution"]
        CTest["ctest"]
        BackendOps["test-backend-ops"]
    end
    
    subgraph Test_Suites ["Test Suites"]
        QuantFns["test-quantize-fns"]
        QuantPerf["test-quantize-perf"]
        OptTest["test-opt"]
    end
    
    subgraph GGML_Entities ["GGML Entities"]
        GGML_Backend["ggml_backend_t"]
        GGML_Graph["ggml_cgraph"]
        GGML_Quant["ggml_quantize_chunk"]
    end
    
    CTest --> BackendOps
    BackendOps --> GGML_Backend
    BackendOps --> GGML_Graph
    QuantFns --> GGML_Quant
```

Sources: [tests/CMakeLists.txt:165-191](), [examples/common-ggml.cpp:195-196]()

### Specialized Test Utilities

The codebase includes specialized testing binaries for quantization and optimization:
- `test-quantize-fns`: Validates the correctness of quantization and dequantization functions [tests/CMakeLists.txt:183-186]().
- `test-quantize-perf`: Benchmarks the performance of quantization kernels [tests/CMakeLists.txt:188-191]().
- `test-opt`: Tests optimization algorithms like L-BFGS and Adam [tests/CMakeLists.txt:175-179]().

Sources: [tests/CMakeLists.txt:175-191]()

## CI/CD Pipelines

GGML utilizes GitHub Actions for continuous integration, ensuring that changes do not break the build or introduce regressions across supported hardware including Linux, macOS, and Windows.

### CI Execution Script

The `ci/run.sh` script serves as the primary entry point for CI environments, handling various build configurations and hardware-specific flags like `CMAKE_CUDA_ARCHITECTURES` for NVIDIA GPUs.

| Environment Variable | Target Backend | CMake Flag |
|----------------------|----------------|------------|
| `GG_BUILD_CUDA` | NVIDIA CUDA | `-DGGML_CUDA=ON` |
| `GG_BUILD_METAL` | Apple Metal | `-DGGML_METAL=ON` |
| `GG_BUILD_SYCL` | Intel SYCL | `-DGGML_SYCL=1` |
| `GG_BUILD_VULKAN` | Vulkan | `-DGGML_VULKAN=1` |
| `GG_BUILD_ROCM` | AMD ROCm/HIP | `-DGGML_HIP=ON` |
| `GG_BUILD_MUSA` | Moore Threads | `-DGGML_MUSA=ON` |

### Automated Test Suites

The CI pipeline executes several automated test suites defined in `ci/run.sh`:

- **gg_run_ctest_debug**: Runs standard tests in Debug mode, excluding long-running optimization tests.
- **gg_run_ctest_release**: Runs the full test suite in Release mode for performance validation.
- **gg_run_gpt_2**: Performs functional validation using a GPT-2 model with `gpt-2-backend` and `gpt-2-sched` examples.

## Gradient Validation

For operations supporting automatic differentiation, GGML provides gradient validation through finite differences. This is primarily implemented in `tests/test-backend-ops.cpp`. The tests ensure that the analytical gradients computed by the backend match numerical approximations.

Sources: [tests/CMakeLists.txt:165-167]()

---

