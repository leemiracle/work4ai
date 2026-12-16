<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 7 Testing, Development, and Debugging · fetched 2026-11-22 -->

# Testing, Development, and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [pytest.ini](pytest.ini)
- [python/test-requirements.txt](python/test-requirements.txt)
- [python/test/conftest.py](python/test/conftest.py)
- [python/test/unit/instrumentation/test_gpuhello.py](python/test/unit/instrumentation/test_gpuhello.py)
- [python/test/unit/test_debug.py](python/test/unit/test_debug.py)
- [python/triton_kernels/tests/conftest.py](python/triton_kernels/tests/conftest.py)
- [python/triton_kernels/tests/test_specialize.py](python/triton_kernels/tests/test_specialize.py)
- [python/triton_kernels/triton_kernels/specialize.py](python/triton_kernels/triton_kernels/specialize.py)

</details>



This page provides an overview of Triton's testing infrastructure, development workflows, debugging capabilities, and configuration system. Triton includes comprehensive testing facilities spanning Python unit tests, MLIR-level IR verification, performance benchmarking, and specialized tools for memory sanitization and profiling.

For detailed information on specific topics, see:
- [Testing Framework and Test Structure](#7.1) — Describe the testing organization including unit tests, MLIR lit tests, and integration tests.
- [CI/CD Pipeline and Integration Tests](#7.2) — Document GitHub Actions workflows for building LLVM, creating wheels, and running tests.
- [Debugging and Profiling Tools](#7.3) — Explain debugging tools including proton profiler, IR dumping, MIR inspection, kernel override mechanisms, the GSan global memory sanitizer, and the triton-to-gluon translator tool.
- [Configuration System and Environment Variables](#7.4) — Document environment variables for controlling compilation, caching, debugging, and optimization behavior.
- [Tutorials and Examples](#7.5) — Guide to the Python tutorials, Gluon tutorials, and examples/plugins directory as learning entry points.

## Testing Infrastructure Overview

Triton's testing infrastructure operates at multiple abstraction levels: Python unit tests in `python/test/unit/`, regression tests in `python/test/regression/`, and MLIR FileCheck tests in `test/`. The primary test utilities are provided by the `triton._internal_testing` module, while the execution is managed by `pytest` for Python and `lit` for MLIR.

**Testing Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Test_Layers"
        PythonTests["python/test/unit/<br/>language/test_core.py<br/>language/test_standard.py<br/>runtime/test_cache.py"]
        MLIRTests["test/<br/>Conversion/cvt_to_llvm.mlir<br/>TritonGPU/allocate_shared_memory.mlir"]
        GSanTests["python/test/gsan/<br/>test_gsan.py"]
        GluonTests["python/test/gluon/<br/>test_gluon.py"]
    end
    
    subgraph "Test_Runners"
        pytest["pytest"]
        lit["lit + FileCheck"]
        make_test["Makefile targets:<br/>test-unit, test-lit, test-interpret, test-cpp"]
    end
    
    subgraph "Validation_Engines"
        interpreter["triton.runtime.interpreter<br/>(NumPy-based CPU execution)"]
        torch_ref["PyTorch Reference Ops<br/>(GPU execution)"]
        filecheck["FileCheck<br/>(IR Pattern Matching)"]
    end
    
    PythonTests --> pytest
    GSanTests --> pytest
    GluonTests --> pytest
    MLIRTests --> lit
    
    pytest --> interpreter
    pytest --> torch_ref
    lit --> filecheck
```

Sources: [.github/workflows/integration-tests-amd.yml:119-122](), [.github/workflows/integration-tests-nvidia.yml:92-115](), [python/test/unit/test_debug.py:1-5]()

## Development Workflow and Testing Patterns

The standard Triton development cycle utilizes several testing modes to ensure correctness across backends and compilation stages.

### Correctness Testing and Assertions
Triton supports various assertion mechanisms for debugging. `tl.static_assert` validates conditions during compilation [python/test/unit/test_debug.py:88](), while `tl.device_assert` inserts runtime checks into the generated kernel code [python/test/unit/test_debug.py:16](), which can be enabled via `TRITON_DEBUG=1` [python/test/unit/test_debug.py:69]().

Sources: [python/test/unit/test_debug.py:14-16](), [python/test/unit/test_debug.py:84-88](), [python/test/unit/test_debug.py:57-57]()

### Parameterized Unit Testing
Triton uses extensive parameterization in `pytest` to test across different data types, shapes, and hardware capabilities. The `triton._internal_testing` module provides helpers like `run_in_process` [python/test/unit/test_debug.py:5]() to isolate test executions. Test files like `python/test/unit/test_debug.py` demonstrate the use of `@pytest.mark.parametrize` for comprehensive testing of features like `tl.device_assert` and integer overflow sanitization [python/test/unit/test_debug.py:61-66](), [python/test/unit/test_debug.py:146-156]().

Sources: [python/test/unit/test_debug.py:61-66](), [python/test/unit/test_debug.py:146-156]()

## Debugging and Profiling Tools

Triton provides several specialized tools for inspecting the compilation pipeline and runtime behavior.

### IR Dumping and Inspection
Compilation stages can be inspected by dumping IR at various levels (TTIR, TTGIR, LLIR). The `ASTSource` and `IRSource` classes in the compiler manage the generation and hashing of these representations. Line information is preserved during specialization and compilation, allowing for accurate source-level debugging even with dynamically generated kernels [python/triton_kernels/triton_kernels/specialize.py:160-174]().

**Compilation Debugging Flow**

```mermaid
graph TD
    subgraph "Frontend_IR"
        AST["Python AST"]
        TTIR["Triton IR (tt.*)"]
    end
    
    subgraph "Middle_End_IR"
        TTGIR["TritonGPU IR (ttg.*)"]
    end
    
    subgraph "Backend_IR"
        LLVM["LLVM IR"]
        ASM["PTX / AMDGCN"]
    end
    
    subgraph "Tools"
        CG["CodeGenerator"]
        Compiler["compiler.py"]
        Opt["triton-opt"]
    end

    AST -- "CodeGenerator" --> TTIR
    TTIR -- "Passes" --> TTGIR
    TTGIR -- "Lowering" --> LLVM
    LLVM -- "ptxas / llc" --> ASM

    CG -- "implements" --> AST
    Compiler -- "manages" --> TTIR
    Compiler -- "manages" --> TTGIR
    Opt -- "debugs" --> TTGIR
```

Sources: [python/triton/knobs.py:21-21](), [python/triton_kernels/triton_kernels/specialize.py:117-129]()

### Specialized Sanitizers and Profilers
*   **GSan (Global Sanitizer):** Detects out-of-bounds global memory accesses.
*   **Proton:** A lightweight profiler for Triton kernels that captures performance metrics and hardware traces.
*   **Interpreter:** Provides a CPU-based execution environment for debugging logic errors without GPU hardware.
*   **Overflow Sanitization:** Triton can detect integer overflows (add, mul, sub) when debug mode is enabled [python/test/unit/test_debug.py:146-187](). This is tested using `_run_overflow` [python/test/unit/test_debug.py:98-128]() and `_assert_overflow_result` [python/test/unit/test_debug.py:130-141]().

Sources: [.github/workflows/integration-tests-nvidia.yml:107-117](), [python/test/unit/test_debug.py:98-128]()

## Configuration System and "Knobs"

Triton's behavior is heavily influenced by environment variables and the "knobs" system defined in `triton.knobs`. These control caching, optimization levels, and debug output. The `env_base` and its subclasses (e.g., `env_bool`, `env_str`, `env_int`) provide a structured way to interface with environment variables. The `triton.knobs.refresh_knobs()` function [python/test/unit/test_debug.py:11]() ensures that environment variable changes are picked up.

| Category | Key Variables / Symbols | File Reference |
|----------|-------------------------|----------------|
| **Caching** | `TRITON_CACHE_DIR`, `TRITON_HOME` | [python/triton/knobs.py:109-110](), [python/test/unit/test_knobs.py:109-112]() |
| **Compilation** | `TRITON_ALWAYS_COMPILE`, `TRITON_DEBUG` | [.github/workflows/integration-tests-amd.yml:164-164](), [python/test/unit/test_debug.py:69-69]() |
| **Debugging** | `TRITON_DISABLE_LINE_INFO`, `TRITON_USE_ASSERT_ENABLED_LLVM` | [.github/workflows/integration-tests-amd.yml:46-47]() |
| **Backend Tools** | `TRITON_PTXAS_PATH`, `TRITON_LLC_PATH` | [python/triton/knobs.py:194-201]() |

Sources: [python/triton/knobs.py:24-150](), [python/test/unit/test_knobs.py:10-42]()

## Summary of Testing Utilities

The `Makefile` and GitHub Actions workflows provide a centralized interface for running the various test suites:

*   **LIT Tests:** MLIR regression tests using `lit`.
*   **Unit Tests:** Python-based unit tests for core language and runtime. `pytest` is the primary runner [pytest.ini:2-2](), with `pytest-instafail` and `pytest-xdist` for improved reporting and parallel execution [python/test-requirements.txt:6-7]().
*   **Integration Tests:** End-to-end tests running on specific hardware (NVIDIA A100/H100/GB200, AMD GFX90a/942/950).
*   **Warmup Runner:** `triton._test_runner` is used to warm up the Triton compile cache to speed up subsequent CI steps.

Sources: [.github/workflows/integration-tests-amd.yml:119-144](), [.github/workflows/integration-tests-nvidia.yml:92-121]()

---

