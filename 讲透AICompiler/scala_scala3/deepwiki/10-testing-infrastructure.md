<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 10 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/dotc/config/ScalaSettings.scala](compiler/src/dotty/tools/dotc/config/ScalaSettings.scala)
- [compiler/src/dotty/tools/dotc/coverage/Coverage.scala](compiler/src/dotty/tools/dotc/coverage/Coverage.scala)
- [compiler/src/dotty/tools/dotc/coverage/Location.scala](compiler/src/dotty/tools/dotc/coverage/Location.scala)
- [compiler/src/dotty/tools/dotc/coverage/Serializer.scala](compiler/src/dotty/tools/dotc/coverage/Serializer.scala)
- [compiler/src/dotty/tools/dotc/transform/InstrumentCoverage.scala](compiler/src/dotty/tools/dotc/transform/InstrumentCoverage.scala)
- [compiler/src/dotty/tools/dotc/transform/PreRecheck.scala](compiler/src/dotty/tools/dotc/transform/PreRecheck.scala)
- [compiler/src/dotty/tools/dotc/typer/EtaExpansion.scala](compiler/src/dotty/tools/dotc/typer/EtaExpansion.scala)
- [compiler/test/dotc/comptest.scala](compiler/test/dotc/comptest.scala)
- [compiler/test/dotc/pos-test-recheck.excludes](compiler/test/dotc/pos-test-recheck.excludes)
- [compiler/test/dotc/run-test-recheck.excludes](compiler/test/dotc/run-test-recheck.excludes)
- [compiler/test/dotc/scoverage-ignore.excludelist](compiler/test/dotc/scoverage-ignore.excludelist)
- [compiler/test/dotty/Properties.scala](compiler/test/dotty/Properties.scala)
- [compiler/test/dotty/tools/TestSources.scala](compiler/test/dotty/tools/TestSources.scala)
- [compiler/test/dotty/tools/debug/DebugTests.scala](compiler/test/dotty/tools/debug/DebugTests.scala)
- [compiler/test/dotty/tools/dotc/BootstrappedOnlyCompilationTests.scala](compiler/test/dotty/tools/dotc/BootstrappedOnlyCompilationTests.scala)
- [compiler/test/dotty/tools/dotc/CompilationTests.scala](compiler/test/dotty/tools/dotc/CompilationTests.scala)
- [compiler/test/dotty/tools/dotc/CoverageSupport.scala](compiler/test/dotty/tools/dotc/CoverageSupport.scala)
- [compiler/test/dotty/tools/dotc/FromTastyTests.scala](compiler/test/dotty/tools/dotc/FromTastyTests.scala)
- [compiler/test/dotty/tools/dotc/IdempotencyTests.scala](compiler/test/dotty/tools/dotc/IdempotencyTests.scala)
- [compiler/test/dotty/tools/dotc/Playground.scala](compiler/test/dotty/tools/dotc/Playground.scala)
- [compiler/test/dotty/tools/dotc/TastyBootstrapTests.scala](compiler/test/dotty/tools/dotc/TastyBootstrapTests.scala)
- [compiler/test/dotty/tools/dotc/coverage/CoverageTests.scala](compiler/test/dotty/tools/dotc/coverage/CoverageTests.scala)
- [compiler/test/dotty/tools/vulpix/ChildJVMMain.scala](compiler/test/dotty/tools/vulpix/ChildJVMMain.scala)
- [compiler/test/dotty/tools/vulpix/ParallelTesting.scala](compiler/test/dotty/tools/vulpix/ParallelTesting.scala)
- [compiler/test/dotty/tools/vulpix/RunnerOrchestration.scala](compiler/test/dotty/tools/vulpix/RunnerOrchestration.scala)
- [compiler/test/dotty/tools/vulpix/SummaryReport.scala](compiler/test/dotty/tools/vulpix/SummaryReport.scala)
- [compiler/test/dotty/tools/vulpix/TestConfiguration.scala](compiler/test/dotty/tools/vulpix/TestConfiguration.scala)
- [compiler/test/dotty/tools/vulpix/TestGroup.scala](compiler/test/dotty/tools/vulpix/TestGroup.scala)
- [compiler/test/dotty/tools/vulpix/VulpixMetaTests.scala](compiler/test/dotty/tools/vulpix/VulpixMetaTests.scala)
- [compiler/test/dotty/tools/vulpix/VulpixUnitTests.scala](compiler/test/dotty/tools/vulpix/VulpixUnitTests.scala)
- [sjs-compiler-tests/test/scala/dotty/tools/dotc/ScalaJSCompilationTests.scala](sjs-compiler-tests/test/scala/dotty/tools/dotc/ScalaJSCompilationTests.scala)
- [tests/run-tasty-inspector/tastyPaths.scala](tests/run-tasty-inspector/tastyPaths.scala)
- [tests/run/lazyVals_c3.0.0.scala](tests/run/lazyVals_c3.0.0.scala)
- [tests/run/lazyVals_c3.1.0.scala](tests/run/lazyVals_c3.1.0.scala)

</details>



This document explains the testing infrastructure used by the Scala 3 compiler (`dotc`) to ensure correctness, stability, and performance. The infrastructure ranges from low-level unit tests and parallelized compilation suites to large-scale community builds and bytecode verification.

## Architecture Overview

The testing framework is built around the `ParallelTesting` trait, which provides a high-level API for creating and executing compiler tests in parallel. It leverages a worker pool of isolated JVM processes to ensure that test execution is both fast and safe from side effects.

### Core Components and Class Hierarchy

The following diagram shows the relationship between the testing traits, the test source abstractions, and the orchestration layer.

**Testing System Components**
```mermaid
graph TB
    subgraph "Execution Layer"
        PT["ParallelTesting trait<br/>(ParallelTesting.scala:40)"]
        RO["RunnerOrchestration trait<br/>(RunnerOrchestration.scala:37)"]
        RM["RunnerMonitor class<br/>(RunnerOrchestration.scala:78)"]
        RP["RunnerProcess class<br/>(RunnerOrchestration.scala:90)"]
    end

    subgraph "Test Data Abstractions"
        TS["TestSource sealed trait<br/>(ParallelTesting.scala:66)"]
        JCS["JointCompilationSource<br/>(ParallelTesting.scala:182)"]
        SCS["SeparateCompilationSource<br/>(ParallelTesting.scala:199)"]
        TF["TestFlags case class<br/>(TestFlags.scala)"]
    end

    subgraph "Test Suites"
        CT["CompilationTests<br/>(CompilationTests.scala:16)"]
        FT["FromTastyTests<br/>(FromTastyTests.scala:15)"]
        BOCT["BootstrappedOnlyCompilationTests<br/>(BootstrappedOnlyCompilationTests.scala:17)"]
    end

    PT -- "extends" --> RO
    RO -- "contains" --> RM
    RM -- "manages" --> RP
    
    PT -- "creates" --> TS
    TS -- "inherits" --> JCS
    TS -- "inherits" --> SCS
    TS -- "uses" --> TF
    
    CT -- "implements" --> PT
    FT -- "implements" --> PT
    BOCT -- "implements" --> PT
```

Sources:
- [compiler/test/dotty/tools/vulpix/ParallelTesting.scala:40-66]()
- [compiler/test/dotty/tools/vulpix/RunnerOrchestration.scala:37-115]()
- [compiler/test/dotty/tools/dotc/CompilationTests.scala:16-21]()
- [compiler/test/dotty/tools/dotc/BootstrappedOnlyCompilationTests.scala:17-22]()

### Key Traits and Classes

*   **`ParallelTesting`** [compiler/test/dotty/tools/vulpix/ParallelTesting.scala:40](): The primary trait for parallel compiler tests. It provides methods like `compileFilesInDir`, `compileFile`, and `compileDir` to generate `Test` objects.
*   **`TestSource`** [compiler/test/dotty/tools/vulpix/ParallelTesting.scala:66](): Represents a set of files to be compiled. `JointCompilationSource` [compiler/test/dotty/tools/vulpix/ParallelTesting.scala:182]() compiles all files together, while `SeparateCompilationSource` [compiler/test/dotty/tools/vulpix/ParallelTesting.scala:199]() handles staged compilation (e.g., files named `_1.scala`, `_2.scala`).
*   **`RunnerOrchestration`** [compiler/test/dotty/tools/vulpix/RunnerOrchestration.scala:37](): Manages a pool of child JVMs via `RunnerMonitor` [compiler/test/dotty/tools/vulpix/RunnerOrchestration.scala:78](). This prevents memory leaks or crashes in one test from affecting the entire suite.
*   **`TestConfiguration`** [compiler/test/dotty/tools/vulpix/TestConfiguration.scala:12](): Defines standard sets of compiler flags such as `defaultOptions`, `withCompilerOptions`, and `explicitNullsOptions`.

## Test Categories

Tests are broadly categorized by their expected outcome and the compiler features they exercise.

### Compiler Test Framework
This is the main driver for validating the compiler pipeline. It supports several test modes:
*   **Pos Tests**: Verifies that code compiles successfully. For details, see [Compiler Test Framework](#10.1).
*   **Neg Tests**: Verifies that the compiler correctly identifies errors and produces the expected diagnostic messages via `.check` file validation.
*   **Run Tests**: Compiles code and then executes it in a forked JVM to verify runtime behavior.
*   **Rewrites**: Tests the `-rewrite` functionality, ensuring the compiler can automatically migrate or reformat source code. [compiler/test/dotty/tools/dotc/CompilationTests.scala:51-91]()

### Specialized Verification
*   **From-TASTy Tests**: Verifies that the compiler can successfully recompile from TASTy files rather than source code. [compiler/test/dotty/tools/dotc/FromTastyTests.scala:19-41]()
*   **Idempotency Tests**: Ensures that compiling the same source multiple times, or in different orders, produces bit-for-bit identical TASTy output. [compiler/test/dotty/tools/dotc/IdempotencyTests.scala:19-49]()
*   **Coverage Instrumentation**: Validates the `InstrumentCoverage` phase [compiler/src/dotty/tools/dotc/transform/InstrumentCoverage.scala:105]() by checking generated measurement files against expectations. [compiler/test/dotty/tools/dotc/coverage/CoverageTests.scala:23-40]()

## Sub-Systems

The testing infrastructure is divided into three major areas, each documented in detail on its own page:

### 1. Compiler Test Framework
Focuses on the internal `Vulpix` testing engine, `CompilationTests`, and diagnostic reporting. It handles the lifecycle of a single compilation unit or a small group of files.
For details, see [Compiler Test Framework](#10.1).

### 2. Community Build
A large-scale integration suite that compiles and tests popular open-source Scala projects (e.g., `cats`, `zio`, `scalatest`) using the current compiler build. It ensures that changes to the compiler do not break the existing ecosystem.
For details, see [Community Build](#10.2).

### 3. Bytecode Testing
Provides utilities for low-level verification of the generated JVM bytecode. It uses the ASM library to inspect class files and verify instruction sequences, switch optimizations, and inlining results.
For details, see [Bytecode Testing](#10.3).

## Configuration and Properties

The behavior of the test suite can be controlled via system properties defined in the `Properties` object [compiler/test/dotty/Properties.scala:8]():
*   `dotty.tests.filter`: A comma-separated list of strings to filter which tests are run. [compiler/test/dotty/Properties.scala:34]()
*   `dotty.tests.updateCheckfiles`: If set to `TRUE`, the test runner will overwrite `.check` files with actual output instead of failing. [compiler/test/dotty/Properties.scala:40]()
*   `dotty.tests.safemode`: If defined, the runner will respawn child JVM processes after every test to ensure maximum isolation. [compiler/test/dotty/Properties.scala:52]()

Sources:
- [compiler/test/dotty/tools/dotc/CompilationTests.scala:24-49]()
- [compiler/test/dotty/tools/vulpix/TestConfiguration.scala:83-114]()
- [compiler/test/dotty/Properties.scala:8-55]()
- [compiler/test/dotty/tools/vulpix/ParallelTesting.scala:40-61]()

---

