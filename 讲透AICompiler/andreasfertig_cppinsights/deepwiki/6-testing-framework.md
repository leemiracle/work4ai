<!-- source: DeepWiki mcp.deepwiki.com · repo andreasfertig/cppinsights · page 6 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [ClangCompat.h](ClangCompat.h)
- [Readme.md](Readme.md)
- [codecov.yml](codecov.yml)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/header.html](docs/header.html)
- [docs/style.css](docs/style.css)
- [scripts/llvm-coverage.py](scripts/llvm-coverage.py)
- [scripts/prepare-release.py](scripts/prepare-release.py)
- [tests/CharLiteralTest.expect](tests/CharLiteralTest.expect)
- [tests/Class2Test.expect](tests/Class2Test.expect)
- [tests/ClassOperatorHandler2Test.expect](tests/ClassOperatorHandler2Test.expect)
- [tests/ClassOperatorHandler9Test.expect](tests/ClassOperatorHandler9Test.expect)
- [tests/ClassOperatorHandlerTest.expect](tests/ClassOperatorHandlerTest.expect)
- [tests/ClassTest.expect](tests/ClassTest.expect)
- [tests/EduLifeTimeTest10.expect](tests/EduLifeTimeTest10.expect)
- [tests/Issue522.cpp](tests/Issue522.cpp)
- [tests/Issue522.expect](tests/Issue522.expect)
- [tests/Issue620.cpp](tests/Issue620.cpp)
- [tests/Issue620.expect](tests/Issue620.expect)
- [tests/NRVOHandlerTest.expect](tests/NRVOHandlerTest.expect)
- [tests/Readme.md](tests/Readme.md)
- [tests/StructuredBindingsHandler3Test.ccerr](tests/StructuredBindingsHandler3Test.ccerr)
- [tests/TypeIdInTemplateTest.cpp](tests/TypeIdInTemplateTest.cpp)
- [tests/TypeIdInTemplateTest.expect](tests/TypeIdInTemplateTest.expect)
- [tests/runTest.py](tests/runTest.py)
- [version.h.in](version.h.in)

</details>



This document describes the testing framework used in C++ Insights. The testing system provides end-to-end verification of the source-to-source transformation capabilities of C++ Insights by validating that the tool correctly transforms C++ code in expected ways. 

## Test System Architecture

The testing framework uses an end-to-end testing approach rather than unit tests. Each test consists of a C++ source file and its expected transformed output. The system verifies that C++ Insights transforms the input file into exactly the expected output.

```mermaid
flowchart TD
    A["Input (.cpp files)"] -->|"Processed by"| B["C++ Insights Binary"]
    B -->|"Transforms"| C["Actual Output"]
    D["Expected Output (.expect files)"] -->|"Compared with"| C
    C -->|"If different"| E["Test Failure"]
    C -->|"If match"| F["Test Success"]
    C -->|"Compiled by"| G["C++ Compiler"]
    G -->|"If compilation fails"| H["Compared with .cerr"]
    H -->|"If error matches"| F
    H -->|"If error differs"| E
    G -->|"If compilation succeeds"| F
```

Sources: [tests/runTest.py:120-153](), [tests/runTest.py:1-27](), [tests/Readme.md:18-29]()

## Test Files Organization

Each test in the system consists of multiple files:

| File Extension | Purpose |
|----------------|---------|
| `.cpp`         | The input C++ source code to be transformed |
| `.expect`      | The expected output after transformation |
| `.cerr` (optional) | Expected compiler error messages if compilation of the transformed code should fail |
| `.ignore` (optional) | Indicates that a test should be skipped |

The test system processes each `.cpp` file in the `tests` directory (unless specific files are provided) and checks if the C++ Insights transformation matches the expected output in the corresponding `.expect` file.

Sources: [tests/Readme.md:24-28](), [tests/runTest.py:142-153]()

## Test Creation and Execution

### Test File Format

Test files can contain special headers that specify compiler options or C++ Insights options:

```cpp
// cmdline:-std=c++17
// cmdlineinsights:--edu-show-lifetime
```

These headers tell the test system which compiler standard to use and which additional C++ Insights options to apply when processing the file.

Sources: [tests/runTest.py:151-170]()

### Running Tests

Tests can be executed using either the `runTest.py` script directly or through the CMake build system.

Using CMake:

```bash
cmake --build . --target tests
```

Using `runTest.py` directly:

```bash
./tests/runTest.py --insights=<path-to-insights> --cxx=<path-to-compiler> [TEST_FILES]
```

The test runner provides the following options:

| Option | Description |
|--------|-------------|
| `--insights` | Path to the C++ Insights binary |
| `--cxx` | Path to the C++ compiler |
| `--failure-is-ok` | Treats failing tests as ok (used for coverage builds) |
| `--update-tests` | Updates failing tests with new expected output |
| `--std` | Specifies C++ standard (default: c++17) |
| `--use-libcpp` | Uses libc++ instead of libstdc++ |

Sources: [tests/Readme.md:3-16](), [tests/runTest.py:120-130](), [CMakeLists.txt:650-663]()

### Test Workflow

```mermaid
sequenceDiagram
    participant User
    participant CMake
    participant runTest.py
    participant Insights as "C++ Insights Binary"
    participant Compiler as "C++ Compiler"
    
    User->>CMake: Build "tests" target
    CMake->>runTest.py: Execute script
    runTest.py->>runTest.py: Find test files
    loop For each test
        runTest.py->>Insights: Transform .cpp file
        Insights-->>runTest.py: Transformed output
        runTest.py->>runTest.py: Compare with .expect
        alt Match
            runTest.py->>Compiler: Compile transformed code
            alt Compilation succeeds
                Compiler-->>runTest.py: Success
                runTest.py->>runTest.py: Mark test passed
            else Compilation fails
                Compiler-->>runTest.py: Compilation error
                runTest.py->>runTest.py: Check for .cerr
                alt Error matches .cerr
                    runTest.py->>runTest.py: Mark test passed
                else Error doesn't match
                    runTest.py->>runTest.py: Mark test failed
                end
            end
        else Doesn't match
            runTest.py->>runTest.py: Mark test failed
        end
    end
    runTest.py-->>CMake: Test results
    CMake-->>User: Build result
```

Sources: [tests/runTest.py:219-249](), [tests/runTest.py:118-263]()

## Test Naming Conventions

Tests follow specific naming conventions:

1. For bugs/issues: `Issue#ISSUE_NUMBER.cpp` (e.g., `Issue522.cpp`)
2. For feature tests: `NAME_OF_THE_TESTTest.cpp` (e.g., `TemplateHandlerTest.cpp`)
3. Multiple tests for the same feature: `NAME_OF_THE_TESTNUMBERTest.cpp` (e.g., `StructuredBindingsHandler2Test.cpp`)

Sources: [tests/Readme.md:38-50](), [tests/Issue522.cpp:1-4](), [tests/TypeIdInTemplateTest.cpp:1-24]()

## CI/CD Integration

The testing framework is integrated with GitHub Actions for continuous integration and testing across multiple platforms and configurations.

```mermaid
flowchart TD
    A["GitHub Push/PR"] -->|"Triggers"| B["GitHub Actions Workflow"]
    B -->|"Runs on"| C1["Linux (Docker)"]
    B -->|"Runs on"| C2["macOS"]
    B -->|"Runs on"| C3["Windows"]
    
    C1 -->|"Executes"| D1["Build Step"]
    C2 -->|"Executes"| D2["Build Step"]
    C3 -->|"Executes"| D3["Build Step"]
    
    D1 -->|"Runs"| E1["Test Step"]
    D2 -->|"Runs"| E2["Test Step"]
    D3 -->|"Runs"| E3["Test Step"]
    
    E1 -->|"Optional"| F1["Coverage Step"]
    E2 -->|"Optional"| F2["Coverage Step"]
    E3 -->|"Optional"| F3["Coverage Step"]
    
    F1 -->|"Reports to"| G["Codecov"]
    F2 -->|"Reports to"| G
    F3 -->|"Reports to"| G
    
    E1 -->|"Success/Failure"| H["Workflow Result"]
    E2 -->|"Success/Failure"| H
    E3 -->|"Success/Failure"| H
```

Sources: [.github/workflows/ci.yml:22-188](), [.github/workflows/ci.yml:400-420]()

## Docker Testing

For consistent testing environments, especially on Linux, tests can be run inside Docker containers. The following CMake targets facilitate Docker-based testing:

| Target | Description |
|--------|-------------|
| `docker-tests` | Runs tests in a Docker container |
| `docker-coverage` | Runs code coverage in a Docker container |
| `docker-build` | Builds C++ Insights in a Docker container |
| `docker-build-run` | Opens a shell in the Docker container |

Running tests in Docker ensures consistent behavior across different environments and isolates the tests from the host system.

Sources: [CMakeLists.txt:677-706]()

## Code Coverage Analysis

The testing framework includes code coverage analysis capabilities to measure how much of the codebase is executed by the tests. Coverage collection tools differ based on the platform:

```mermaid
flowchart TD
    A["Code Coverage Analysis"] -->|"On Windows"| B["grcov"]
    A -->|"On Linux (GCC)"| C["lcov/genhtml"]
    A -->|"On macOS/Linux (Clang)"| D["llvm-cov/llvm-profdata"]
    
    B -->|"Generates"| E["HTML Report"]
    C -->|"Generates"| E
    D -->|"Generates"| E
    
    B -->|"Uploads to"| F["Codecov.io"]
    C -->|"Uploads to"| F
    D -->|"Uploads to"| F
```

Coverage is enabled by setting the `INSIGHTS_COVERAGE` CMake option to `On`. The following targets are available for coverage:

| Target | Description |
|--------|-------------|
| `coverage` | Collects code coverage data |
| `coverage-html` | Generates HTML coverage report |

Sources: [CMakeLists.txt:722-829](), [.github/workflows/ci.yml:400-420](), [codecov.yml:1-7]()

## Updating Tests

When changes to C++ Insights affect the expected output of tests, the tests need to be updated. This can be done using the `update-tests` target:

```bash
cmake --build . --target update-tests
```

This target runs all tests and updates the `.expect` files and `.cerr` files for any failing tests. After running this target, it's important to review the changes to ensure they are correct.

Sources: [tests/Readme.md:51-60](), [CMakeLists.txt:666-674](), [tests/runTest.py:222-245]()

## Handling Test Failures

When a test fails, the difference between the expected and actual output is displayed. This information can be used to understand why the test failed and whether the test needs to be updated.

```mermaid
flowchart TB
    A["Test Failure"] -->|"Check"| B{"Type of Failure"}
    B -->|"Output Mismatch"| C["Review Diff"]
    B -->|"Compilation Error"| D["Review Error Message"]
    
    C -->|"If C++ Insights change is correct"| E["Update Test"]
    C -->|"If C++ Insights change is incorrect"| F["Fix C++ Insights"]
    
    D -->|"If error is expected"| G["Add/Update .cerr"]
    D -->|"If error is unexpected"| F
    
    E -->|"Use"| H["update-tests Target"]
    G -->|"Use"| H
```

Sources: [tests/runTest.py:42-58](), [tests/Readme.md:51-60]()

## Testing System Key Components

The testing framework consists of several key components:

| Component | Description |
|-----------|-------------|
| `runTest.py` | The main Python script that executes tests |
| `testSTDIN.sh` | Script to test standard input handling |
| `testInvalidOption.sh` | Script to test handling of invalid options |
| `llvm-coverage.py` | Script for generating LLVM coverage reports |
| `tests/*.cpp` | Test input files |
| `tests/*.expect` | Expected output files |
| `tests/*.cerr` | Expected compiler error files |

Sources: [CMakeLists.txt:650-663](), [tests/runTest.py:1-267](), [scripts/llvm-coverage.py:1-65]()

## Summary

The C++ Insights testing framework provides comprehensive end-to-end testing of the source-to-source transformation capabilities. It uses a simple yet effective approach of comparing actual outputs to expected outputs and verifying that the transformed code compiles correctly (or fails with the expected errors). The framework is integrated with CI/CD pipelines and includes code coverage analysis to ensure the quality and correctness of C++ Insights.

---

