<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 9 Testing and Quality Assurance · fetched 2026-11-16 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)
- [tests/unit-tests/CMakeLists.txt](tests/unit-tests/CMakeLists.txt)
- [tests/unit-tests/boomerang-cli/CMakeLists.txt](tests/unit-tests/boomerang-cli/CMakeLists.txt)
- [tests/unit-tests/boomerang-cli/CommandLineDriverTest.h](tests/unit-tests/boomerang-cli/CommandLineDriverTest.h)
- [tests/unit-tests/boomerang/CMakeLists.txt](tests/unit-tests/boomerang/CMakeLists.txt)
- [tests/unit-tests/boomerang/type/CMakeLists.txt](tests/unit-tests/boomerang/type/CMakeLists.txt)

</details>



The purpose of this page is to provide a high-level overview of the testing and quality assurance strategy used in the Boomerang decompiler. Boomerang employs a multi-layered testing approach, combining QTest-based unit tests for individual modules, automated regression tests over a large suite of sample binaries (`tests/regression-tests/regression-tester.py`), smoke tests for non-deterministic or specialized binaries, and static analysis/formatting checks integrated into the CI workflow.

For detailed information, please refer to the child pages:
- [Unit Test Suite](#9.1)
- [Regression and Recompilation Tests](#9.2)
- [Contributing, Style and Licensing](#9.3)

---

## Overview of the Testing Strategy

Boomerang's testing infrastructure ensures code correctness from fine-grained component logic (such as expression visitors, type lattices, and IR manipulation) to end-to-end binary decompilation output. 

```mermaid
graph TD
    subgraph "QualityAssurance"
        A["UnitTests"] --> B["CMakeBuildSystem"]
        C["RegressionTests"] --> D["regression-tester.py"]
        E["StaticAnalysis"] --> F["ClangFormatAndTidy"]
    end
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `tests/regression-tests/regression-tester.py:1-240`, `tests/unit-tests/boomerang/CMakeLists.txt:1-17`*

---

## 9.1 Unit Test Suite

Unit tests in Boomerang are implemented using the Qt `QTest` framework and are organized per module under the `tests/unit-tests/boomerang/` directory. CMake submodules organize tests for core components, database structures, intermediate representations, types, utilities, and visitors (`tests/unit-tests/boomerang/CMakeLists.txt:11-16`).

Helpers such as `TestUtils` and the custom CMake macro `BOOMERANG_ADD_TEST` streamline the integration of new unit test binaries into the build pipeline.

For deep technical details, see [Unit Test Suite](#9.1).

*Sources: `tests/unit-tests/boomerang/CMakeLists.txt:1-17`*

---

## 9.2 Regression and Recompilation Tests

End-to-end verification of the decompiler pipeline is handled via the regression test harness located at `tests/regression-tests/regression-tester.py`. This script executes Boomerang against various architecture samples (`elf32-ppc`, `OSX`, `ppc`, `x86`, and `windows`) and compares generated outputs against expected files.

```mermaid
graph TD
    subgraph "RegressionPipeline"
        PY["regression-tester.py"] --> BIN["SampleBinaries"]
        BIN --> DEC["ProcDecompiler"]
        DEC --> OUT["OutputsDirectory"]
        OUT --> CMP["ExpectedOutputs"]
    end
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `tests/regression-tests/regression-tester.py:20-240`, `src/boomerang/decomp/ProcDecompiler.cpp:33-75`*

The harness manages three distinct categories of binaries:
1. **Regression Tests**: Binaries with deterministic outputs checked against reference files (`tests/regression-tests/regression-tester.py:21-240`).
2. **Smoke Tests**: Binaries monitored solely for crashes or pipeline failures due to non-deterministic output (`tests/regression-tests/regression-tester.py:242-271`).
3. **Disabled Tests**: Binaries explicitly bypassed due to failure or excessive execution duration (`tests/regression-tests/regression-tester.py:273-277`).

For deep technical details, see [Regression and Recompilation Tests](#9.2).

*Sources: `tests/regression-tests/regression-tester.py:1-288`*

---

## 9.3 Contributing, Style and Licensing

To maintain code quality and uniformity across contributions, Boomerang relies on strict formatting rules, automated formatting and linting scripts (`clang-format` and `clang-tidy`), commit hooks, and Doxygen documentation standards. Every source file must contain the appropriate project license header referencing `LICENSE.TERMS`.

For deep technical details, see [Contributing, Style and Licensing](#9.3).

*Sources: `tests/regression-tests/regression-tester.py:1-8`*

---

