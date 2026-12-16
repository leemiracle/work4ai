<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/binaryen · page 6 Testing and Quality Assurance · fetched 2026-11-17 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [check.py](check.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/auto_update_tests.py](scripts/auto_update_tests.py)
- [scripts/binaryen-lit.in](scripts/binaryen-lit.in)
- [scripts/foreach.py](scripts/foreach.py)
- [scripts/fuzz_opt.py](scripts/fuzz_opt.py)
- [scripts/port_passes_tests_to_lit.py](scripts/port_passes_tests_to_lit.py)
- [scripts/test/binaryenjs.py](scripts/test/binaryenjs.py)
- [scripts/test/shared.py](scripts/test/shared.py)
- [scripts/test/wasm2js.py](scripts/test/wasm2js.py)
- [scripts/test/wasm_opt.py](scripts/test/wasm_opt.py)
- [src/passes/CMakeLists.txt](src/passes/CMakeLists.txt)
- [src/passes/RemoveStart.cpp](src/passes/RemoveStart.cpp)
- [src/passes/pass.cpp](src/passes/pass.cpp)
- [src/passes/passes.h](src/passes/passes.h)
- [test/lit/binary/dylink.test](test/lit/binary/dylink.test)
- [test/lit/binary/dylink.test.wasm](test/lit/binary/dylink.test.wasm)
- [test/lit/help/wasm-metadce.test](test/lit/help/wasm-metadce.test)
- [test/lit/help/wasm-opt.test](test/lit/help/wasm-opt.test)
- [test/lit/help/wasm2js.test](test/lit/help/wasm2js.test)
- [test/lit/lit.cfg.py](test/lit/lit.cfg.py)
- [test/lit/passes/merge-similar-functions_recursion.wast](test/lit/passes/merge-similar-functions_recursion.wast)
- [test/lit/passes/remove-unused-brs_all-features.wast](test/lit/passes/remove-unused-brs_all-features.wast)
- [test/lit/passes/untee.wast](test/lit/passes/untee.wast)
- [third_party/CMakeLists.txt](third_party/CMakeLists.txt)

</details>



This page provides an overview of Binaryen's testing and quality assurance infrastructure, which ensures code quality, feature correctness, and performance across all components of the system. The testing framework includes automated test suites, fuzzing tools, and continuous integration.

## Overview of Testing Infrastructure

Binaryen employs a comprehensive testing strategy with several complementary approaches:

1.  **Unit Tests** - Tests for individual components and algorithms.
2.  **Integration Tests** - Tests for interactions between system components.
3.  **Spec Conformance Tests** - Tests for WebAssembly specification compliance.
4.  **Fuzzing** - Automated random testing to find edge cases and bugs.
5.  **Continuous Integration** - Automated testing on code changes via GitHub Actions.

### Testing System Architecture

The following diagram maps the high-level testing concepts to the specific Python orchestrators and C++ entities in the codebase.

**Testing System Mapping**

```mermaid
flowchart TD
    subgraph Orchestration["Test Orchestration (scripts/)"]
        CheckPy["check.py (Main Runner)"]
        SharedPy["test/shared.py (Environment)"]
        FuzzOpt["fuzz_opt.py (Fuzzer)"]
    end

    subgraph BinaryenTools["Binaryen Binaries (src/tools/)"]
        WasmOpt["wasm-opt"]
        WasmDis["wasm-dis"]
        WasmReduce["wasm-reduce"]
    end

    subgraph InternalQA["Internal QA Logic (src/)"]
        Validator["WasmValidator"]
        Interpreter["ModuleRunner / FuzzExec"]
        PassRunner["PassRunner (Optimization Testing)"]
    end

    CheckPy -- "configures" --> SharedPy
    CheckPy -- "invokes" --> WasmOpt
    CheckPy -- "invokes" --> WasmDis
    FuzzOpt -- "drives" --> WasmOpt
    WasmOpt -- "calls" --> PassRunner
    PassRunner -- "validates with" --> Validator
    WasmOpt -- "executes with" --> Interpreter
```

Sources: [check.py:1-31](), [scripts/test/shared.py:33-104](), [scripts/fuzz_opt.py:1-26](), [src/passes/pass.cpp:90-112]()

## Main Test Suite

The central test orchestration is performed by `check.py`, which defines and runs various test suites. It serves as the entry point for executing tests and coordinates different testing strategies.

For detailed information on test categories, running specific tests, and the `lit` infrastructure, see **[Test Suite](#6.1)**.

### Test Categories in `check.py`

The test runner organizes tests into logical suites:

| Test Suite | Purpose | Source Logic |
| :--- | :--- | :--- |
| `wasm-opt` | Tests the WebAssembly optimizer and pass pipeline | [check.py:88-96]() |
| `wasm-dis` | Tests the WebAssembly disassembler (binary to text) | [check.py:70-86]() |
| `spec` | WebAssembly specification conformance tests | [check.py:276-285]() |
| `crash` | Ensures tools do not crash on malformed/tricky inputs | [check.py:88-96]() |
| `gtest` | C++ unit tests for core logic (IR, types, etc.) | [CMakeLists.txt:42-42]() |
| `lit` | LLVM-style "lit" tests for precise output matching | [.github/workflows/ci.yml:123-125]() |

Sources: [check.py:70-347](), [CMakeLists.txt:42-42]()

## Fuzzing System

Binaryen uses a sophisticated fuzzing system to find bugs through random testing. The fuzzer (`fuzz_opt.py`) generates random WebAssembly modules, applies various optimization passes, and verifies that the behavior is consistent across different execution environments.

For detailed documentation on the fuzzer, differential testing, and `TranslateToFuzzReader`, see **[Fuzzing System](#6.2)**.

### Differential Fuzzing Workflow

The fuzzer compares the execution of an unoptimized module against its optimized version, or compares Binaryen's interpreter against external engines like V8.

**Fuzzing Logic Mapping**

```mermaid
flowchart TD
    subgraph Generation["Input Generation"]
        TTF["--translate-to-fuzz (wasm-opt)"]
        FuzzReader["TranslateToFuzzReader"]
    end

    subgraph Execution["Differential Execution"]
        RefExec["Reference Execution (Binaryen Interpreter)"]
        OptExec["Optimized Execution (Binaryen Interpreter)"]
        V8Exec["External Engine (V8/d8)"]
    end

    subgraph Comparison["Verification"]
        ResultComp["ExecutionResults::check()"]
    end

    TTF --> FuzzReader
    FuzzReader --> RefExec
    FuzzReader --> OptExec
    RefExec --> ResultComp
    OptExec --> ResultComp
    V8Exec --> ResultComp
```

Sources: [scripts/fuzz_opt.py:198-215](), [test/lit/help/wasm-opt.test:53-55](), [scripts/fuzz_opt.py:73-79]()

## Continuous Integration (CI)

Binaryen uses GitHub Actions for continuous integration. Every pull request and push to the `main` branch triggers a comprehensive suite of tests across multiple platforms (Linux, macOS, Windows) and configurations (ASAN, TSAN, LTO).

### CI Configurations
*   **Linting**: Runs `ruff` for Python and `clang-format`/`clang-tidy` for C++. [ .github/workflows/ci.yml:18-48 ]()
*   **Sanitizers**: Includes AddressSanitizer (ASAN) to detect memory errors. [ .github/workflows/ci.yml:187-222 ]()
*   **Multi-Platform**: Validates builds on Ubuntu, macOS, and Windows. [ .github/workflows/ci.yml:51-58 ]()
*   **LTO**: Tests Release builds with Link Time Optimization enabled. [ .github/workflows/ci.yml:129-157 ]()

Sources: [.github/workflows/ci.yml:1-226]()

## Quality Assurance Tools

Binaryen provides specialized tools to assist in the QA process:

*   **`wasm-reduce`**: Automatically reduces a large, crashing, or misbehaving Wasm file into the smallest possible reproduction case. [check.py:143-172]()
*   **`WasmValidator`**: A core component used by all tools to ensure that any Wasm module (input or output) conforms to the WebAssembly specification. [src/passes/pass.cpp:32-32]()
*   **`wasm-ctor-eval`**: Evaluates global constructors at compile-time, tested for correctness via dedicated suites. [check.py:112-127]()

Sources: [check.py:143-172](), [src/passes/pass.cpp:32-32]()

---

