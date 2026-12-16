<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 7 Testing ONNX Models and Backends · fetched 2026-11-19 -->

# Testing ONNX Models and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TestCoverage-ml.md](docs/TestCoverage-ml.md)
- [onnx/backend/base.py](onnx/backend/base.py)
- [onnx/backend/test/report/__init__.py](onnx/backend/test/report/__init__.py)
- [onnx/backend/test/report/coverage.py](onnx/backend/test/report/coverage.py)
- [onnx/backend/test/runner/__init__.py](onnx/backend/test/runner/__init__.py)
- [onnx/backend/test/stat_coverage.py](onnx/backend/test/stat_coverage.py)

</details>



This page provides a high-level guide to the backend test framework and validation infrastructure used for ONNX runtime implementations and models. ONNX offers a robust testing framework to ensure consistency, correctness, and compatibility across different backend engines and operator specifications.

For details on the reference implementation of ONNX operators, see [ReferenceEvaluator Architecture](#5.1).

## Overview of the Testing Framework

The ONNX testing ecosystem is structured around validating individual operators (node tests), end-to-end models, and cross-framework conversions. The testing harness is orchestrated by the `Runner` class [onnx/backend/test/runner/__init__.py:61-192]() and validates implementations against the abstract `Backend` and `BackendRep` interface definitions [onnx/backend/base.py:58-148]().

Title: "Testing Framework Overview"
```mermaid
flowchart TD
    subgraph "Test Discovery & Orchestration"
        Runner["Runner"] --> TestItem["TestItem"]
        LoadModelTests["load_model_tests()"] --> Runner
    end

    subgraph "Backend Execution"
        Backend["Backend"] --> BackendRep["BackendRep"]
        Runner --> Backend
        BackendRep --> Run["run()"]
    end

    subgraph "Validation & Reporting"
        Assert["assert_similar_outputs()"] --> Coverage["Coverage"]
        Runner --> Assert
        Coverage --> ReportText["report_text()"]
    end

    Runner -.-> Backend
```
Sources: [onnx/backend/test/runner/__init__.py:61-192](), [onnx/backend/base.py:58-148](), [onnx/backend/test/report/coverage.py:72-100]().

---

## 7.1. Backend Test Framework Architecture

The backend test framework relies on the `Runner` class [onnx/backend/test/runner/__init__.py:61-192]() to discover, filter, schedule, and execute tests against any compliant ONNX backend. It handles test inclusion/exclusion patterns, expected failures (`xfail`), and result assertions using `assert_similar_outputs` [onnx/backend/test/runner/__init__.py:187-192]().

For detailed documentation on the `Runner` class, test discovery, filtering, execution orchestration, and assertion logic, see [Backend Test Framework Architecture](#7.1).

Title: "Backend Test Runner Architecture"
```mermaid
classDiagram
    class Runner {
        +backend type[Backend]
        +_test_items dict
        +include(pattern) Runner
        +exclude(pattern) Runner
        +xfail(pattern) Runner
        +test_cases dict
        +test_suite unittest.TestSuite
    }
    class TestItem {
        +func Callable
        +proto ModelProto
        +name str
    }
    Runner --> TestItem : "organizes"
```
Sources: [onnx/backend/test/runner/__init__.py:61-192](), [onnx/backend/test/runner/item.py:1-20]().

---

## 7.2. Implementing an ONNX Backend

To validate a custom runtime or library against the ONNX suite, developers implement the `Backend` class [onnx/backend/base.py:69-148](). The backend must provide class methods such as `prepare`, `run_model`, and `run_node`, returning a `BackendRep` execution handle [onnx/backend/base.py:58-67]() that processes input tensors and returns results.

For a comprehensive guide on implementing the `Backend` interface, model preparation, and execution handling, see [Implementing an ONNX Backend](#7.2).

Title: "Backend Interface Structure"
```mermaid
classDiagram
    class Backend {
        <<abstract>>
        +prepare(model, device, **kwargs)$ BackendRep
        +run_model(model, inputs, device, **kwargs)$ tuple
        +run_node(node, inputs, device, **kwargs)$ tuple
        +supports_device(device)$ bool
    }
    class BackendRep {
        <<abstract>>
        +run(inputs, **kwargs) tuple
    }
    Backend --> BackendRep : "creates via prepare()"
```
Sources: [onnx/backend/base.py:58-148]().

---

## 7.3. Test Case Generation and Data Management

Test cases are categorized into node tests, real-world model tests, and converted PyTorch models. Test case generation tools (such as the `expect()` helper) build operator test data sets, serializing `TensorProto` data alongside minimal `ModelProto` definitions into designated data directories using protobuf or compressed NumPy (`.npz`) formats.

For details on node/model test case authoring, data formats, downloading, caching, and dummy data generation, see [Test Case Generation and Data Management](#7.3).

Title: "Test Case Data Flow"
```mermaid
flowchart LR
    ExpectFunc["expect()"] --> ProtoData["TensorProto files"]
    ExpectFunc --> ModelProto["ModelProto graph"]
    ModelProto --> TestLoader["load_model_tests()"]
    ProtoData --> TestLoader
```
Sources: [onnx/backend/test/loader.py:1-250](), [onnx/backend/test/case/node/__init__.py:240-380]().

---

## 7.4. Test Coverage Reporting

ONNX tracks both static and dynamic operator test coverage. Static coverage uses `stat_coverage.py` to compare schema definitions against available test snippets, while dynamic coverage utilizes the `Coverage` class [onnx/backend/test/report/coverage.py:72-100]() during pytest runs to record executed operators, attribute variations, and generate scoreboard-compatible CSV outputs.

For documentation on static/dynamic coverage tracking, operator metrics, and CSV reporting, see [Test Coverage Reporting](#7.4).

Title: "Coverage Reporting Pipeline"
```mermaid
flowchart TD
    PyTestReport["pytest_terminal_summary()"] --> CoverageClass["Coverage"]
    CoverageClass --> TextReport["report_text()"]
    CoverageClass --> CSVReport["report_csv()"]
```
Sources: [onnx/backend/test/report/coverage.py:72-100](), [onnx/backend/test/report/__init__.py:30-50]().

---

## 7.5. C++ and Python Unit Tests

In addition to the backend testing suite, the repository includes extensive unit test suites under `tests/cpp` (Google Test framework) and `tests/python` (pytest suites), alongside specialized fuzzing harnesses under `onnx/fuzz` to ensure parser robustness and memory safety.

For detailed information on unit test suites, gtest structures, pytest configurations, and fuzzing harnesses, see [C++ and Python Unit Tests](#7.5).

Title: "Unit Test and Fuzzing Organization"
```mermaid
flowchart TD
    TestsRoot["Test Suites"] --> CppTests["tests/cpp (gtest)"]
    TestsRoot --> PyTests["tests/python (pytest)"]
    TestsRoot --> Fuzzing["onnx/fuzz (Harnesses)"]
```
Sources: [onnx/backend/test/runner/__init__.py:61-192]().

---

