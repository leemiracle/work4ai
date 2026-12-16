<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 9 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DocumentList.md](docs/DocumentList.md)
- [docs/GroundedLitTests.md](docs/GroundedLitTests.md)
- [docs/InputVerification.md](docs/InputVerification.md)
- [docs/Testing.md](docs/Testing.md)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/backend/input_verification_backend.py](test/backend/input_verification_backend.py)
- [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir](test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir)
- [test/modellib/CMakeLists.txt](test/modellib/CMakeLists.txt)
- [test/numerical/CMakeLists.txt](test/numerical/CMakeLists.txt)
- [utils/GroundLitTest.py](utils/GroundLitTest.py)
- [utils/check-onnx-backend-numerical.sh](utils/check-onnx-backend-numerical.sh)
- [utils/fixLitTest.py](utils/fixLitTest.py)
- [utils/mlir2FileCheck.py](utils/mlir2FileCheck.py)

</details>



ONNX-MLIR employs a comprehensive testing infrastructure that validates compiler correctness across multiple abstraction levels [docs/Testing.md:3-10](). The framework ensures that intermediate representations transform correctly, compiled shared libraries execute with numerical accuracy against ONNX reference models [docs/Testing.md:12-20](), and compiler performance remains stable.

The testing infrastructure is organized into three main pillars:
1. **Backend Tests**: End-to-end inference, dynamic shape, input verification, and Model Zoo validation [docs/Testing.md:12-58]().
2. **MLIR Lit Tests**: FileCheck-based intermediate representation transformation verification using LLVM's `lit` harness [docs/GroundedLitTests.md:1-26]().
3. **Numerical, Unit, and Performance Tests**: C++ regression tests using modellib model generators, unit tests for core types/attributes, and runtime performance benchmarks [test/numerical/CMakeLists.txt:25-40]().

```mermaid
graph TB
    subgraph "Testing Framework Architecture"
        Backend["Backend Tests<br/>test/backend/"]
        Lit["MLIR Lit Tests<br/>test/mlir/"]
        Numerical["Numerical & Unit Tests<br/>test/numerical/, test/unit/"]
        Perf["Performance Benchmarks<br/>test/perf/"]
        
        Backend --> E2E["End-to-End Execution & Verification"]
        Lit --> IR["FileCheck IR Transformations"]
        Numerical --> CppValid["C++ ModelLib & Component Verification"]
        Perf --> Bench["Profiling & Speed Regressions"]
    end
```

**Testing Framework Overview**

Sources: [docs/Testing.md:3-10](), [docs/GroundedLitTests.md:1-26](), [test/numerical/CMakeLists.txt:25-40]()

---

## 9.1. Backend Tests

Backend tests execute complete ONNX models through the full compilation pipeline and compare runtime outputs against ONNX reference implementations [docs/Testing.md:12-20](). Managed primarily via `test/backend/test.py` and `test/backend/inference_backend.py`, these tests cover static shapes, dynamic dimensions via `IMPORTER_FORCE_DYNAMIC` [docs/Testing.md:53-58](), signature generation, input verification [docs/InputVerification.md:1-20](), and ONNX Model Zoo validation.

For detailed documentation on backend testing systems, test configurations, dynamic shape handling, and input verification test cases, see [Backend Tests](#9.1).

Sources: [docs/Testing.md:12-58](), [docs/InputVerification.md:1-20](), [test/backend/input_verification_backend.py:28-108]()

---

## 9.2. MLIR Lit Tests

LLVM `lit` and FileCheck tests validate specific compiler passes, shape inference rules, canonicalization patterns, and lowerings [docs/GroundedLitTests.md:1-26](). Located under `test/mlir/`, these `.mlir` files use `RUN` directives and `CHECK` assertions to verify compiler transformations [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir:1-12](). Tooling utilities such as `utils/mlir2FileCheck.py` [utils/mlir2FileCheck.py:11-19](), `utils/fixLitTest.py` [utils/fixLitTest.py:11-13](), and `utils/GroundLitTest.py` [docs/GroundedLitTests.md:40-53]() automate test maintenance and grounding.

For details on MLIR FileCheck tests, pass validation, and test tooling scripts, see [MLIR Lit Tests](#9.2).

Sources: [docs/GroundedLitTests.md:1-53](), [utils/mlir2FileCheck.py:11-19](), [utils/fixLitTest.py:11-13](), [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir:1-12]()

---

## 9.3. Numerical, Unit and Performance Tests

To validate individual components and numerical algorithms without relying on the python-based ONNX test suite, ONNX-MLIR provides C++ numerical tests (`test/numerical/`) [test/numerical/CMakeLists.txt:3-40]() built on `ModelLib` model generators [test/modellib/CMakeLists.txt:3-23](), component unit tests (`test/unit/`) [test/CMakeLists.txt:71]() covering structures like `Strides`, `DisposableElementsAttr`, and `Einsum`, and performance benchmarks (`test/perf/`) [test/CMakeLists.txt:73-75]().

For details on C++ numerical regression suites, unit testing modules, and benchmarking tools, see [Numerical, Unit and Performance Tests](#9.3).

Sources: [test/numerical/CMakeLists.txt:3-40](), [test/modellib/CMakeLists.txt:3-23](), [test/CMakeLists.txt:70-75]()

---

