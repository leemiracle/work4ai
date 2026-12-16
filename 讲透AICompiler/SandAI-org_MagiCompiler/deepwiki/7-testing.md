<!-- source: DeepWiki mcp.deepwiki.com · repo SandAI-org/MagiCompiler · page 7 Testing · fetched 2026-11-17 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py](magi_compiler/magi_depyf/example/magi_compile_transformer_example.py)
- [magi_compiler/magi_depyf/example/torch_compile_toy_example.py](magi_compiler/magi_depyf/example/torch_compile_toy_example.py)

</details>



The MagiCompiler test suite is designed to ensure the stability of the compilation orchestration, the correctness of graph transformations, and the reliability of specialized features like CUDA Graph management and CPU offloading. The suite is divided into several categories ranging from unit tests of the decompiler to end-to-end model training tests.

### Test Infrastructure Overview

MagiCompiler utilizes a structured testing approach that mirrors its architectural layers. Tests are primarily located in the `tests/` directory and are executed using standard Python testing frameworks. The suite covers the public API, internal feature flags, and integration with the `magi_depyf` observability toolset.

#### Test Categorization and Code Mapping

The following diagram illustrates how the test suite maps to the core components of the MagiCompiler codebase.

**Testing System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Suite (Natural Language Space)"
        API["API Tests"]
        FEAT["Feature Tests"]
        MODEL["Model Tests"]
        DEPYF["magi_depyf Tests"]
    end

    subgraph "Code Entities (Code Space)"
        API_CODE["tests/api_tests/"]
        FEAT_CODE["tests/feature_tests/"]
        MODEL_CODE["tests/model_tests/"]
        DEPYF_CODE["tests/magi_depyf/"]
        
        API_TARGET["magi_compiler/_api.py"]
        FEAT_TARGET["magi_compiler/cuda/cuda_graph_mgr.py"]
        DEPYF_TARGET["magi_compiler/magi_depyf/decompiler/"]
    end

    API --> API_CODE
    FEAT --> FEAT_CODE
    MODEL --> MODEL_CODE
    DEPYF --> DEPYF_CODE

    API_CODE -.->|"tests @magi_compile"| API_TARGET
    FEAT_CODE -.->|"tests CudaGraphMgr"| FEAT_TARGET
    DEPYF_CODE -.->|"tests Decompiler"| DEPYF_TARGET
```

### API and Feature Tests

These tests focus on the functional correctness of the user-facing interface and the underlying compilation logic.

*   **API Tests**: Validate the `@magi_compile` decorator [magi_compiler/_api.py:126-155](), handling of dynamic dimensions via `dynamic_arg_dims`, and the registration of custom operators using `@magi_register_custom_op` [magi_compiler/_api.py:175-199]().
*   **Feature Tests**: Exercise specific optimization paths, including:
    *   **CUDA Graph Modes**: Verification of `PIECEWISE` and `FULL` graph capture [magi_compiler/config.py:112-117]().
    *   **CPU Offloading**: Testing the `OffloadExecutor` and various scheduling strategies [magi_compiler/offload/scheduler.py:27-31]().
    *   **Cache Reuse**: Ensuring that `CompileConfig` settings correctly trigger cache hits for previously compiled subgraphs.

For details, see [API and Feature Tests](#7.1).

### magi_depyf and Model Tests

This segment of the test suite ensures that the observability tools provide accurate information and that real-world models execute correctly under MagiCompiler.

*   **magi_depyf Tests**: These include unit tests for the bytecode `Decompiler` [magi_compiler/magi_depyf/decompiler/decompiler.py:27-45]() and integration tests for the `CaptureSession` used during `explain_compilation` [magi_compiler/magi_depyf/inspect/api.py:28-44]().
*   **Model Tests**: End-to-end validation using standard architectures. These tests verify both inference and training (autograd) paths, checking for numerical parity against vanilla PyTorch. Examples include MLP and RMSNorm implementations.

For details, see [magi_depyf Tests and Model Tests](#7.2).

### Running Tests and Examples

Developers can refer to the `example/` directory within `magi_depyf` to see how compilation is verified in practice. For instance, `magi_compile_transformer_example.py` demonstrates a two-layer Transformer with custom boundary ops [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37](), while `torch_compile_toy_example.py` shows how to use the `explain_compilation` context manager to debug graph captures [magi_compiler/magi_depyf/example/torch_compile_toy_example.py:45-47]().

**Execution Flow for Observability Tests**
```mermaid
sequenceDiagram
    participant U as User/Test
    participant E as explain_compilation
    participant D as Decompiler
    participant A as Artifact Writer

    U->>E: Start context [magi_compiler/magi_depyf/inspect/api.py:45]
    E->>D: Intercept Bytecode
    D->>D: Decompile to Source [magi_compiler/magi_depyf/decompiler/decompiler.py:133]
    E->>A: Dump Artifacts (timeline.jsonl)
    U->>U: Execute Model
    U->>E: Exit context
```

**Sources:**
- [magi_compiler/_api.py:126-199]()
- [magi_compiler/config.py:112-117]()
- [magi_compiler/magi_depyf/decompiler/decompiler.py:27-133]()
- [magi_compiler/magi_depyf/inspect/api.py:28-45]()
- [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37]()
- [magi_compiler/magi_depyf/example/torch_compile_toy_example.py:45-47]()

---

