<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 8 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build.gradle.kts](build.gradle.kts)
- [intellij.java.decompiler.engine.iml](intellij.java.decompiler.engine.iml)
- [intellij.java.decompiler.engine.tests.iml](intellij.java.decompiler.engine.tests.iml)
- [src/org/jetbrains/java/decompiler/main/CancellationManager.java](src/org/jetbrains/java/decompiler/main/CancellationManager.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)
- [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java](test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java)
- [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java](test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java)
- [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java](test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java)

</details>



This document provides an overview of Fernflower's comprehensive testing infrastructure and validation systems. The testing framework ensures decompilation accuracy by comparing expected "golden" output against actual results, supported by a sophisticated bytecode-to-source mapping system for debugging and verification.

## Test Infrastructure Overview

The testing framework validates decompilation correctness through systematic comparison of expected versus actual decompiled output. The core of the testing logic resides in the `test` directory, utilizing JUnit 5 (Jupiter) to drive execution.

### High-Level Test Components

```mermaid
graph TD
    subgraph "Test Runners"
        A["SingleClassesTest"]
        B["BulkDecompilationTest"]
        C["CancellableTest"]
    end

    subgraph "Infrastructure & Fixtures"
        D["DecompilerTestFixture"]
        E["DecompilerRoundTripTestCase"]
        F["TestConsoleDecompiler"]
    end

    subgraph "Validation & Data"
        G["DecompilerFileComparisonFailedError"]
        H[".dec Golden Files"]
        I["DecompilerTestDataUtil"]
    end

    A --> D
    B --> D
    C --> D
    D --> F
    E --> G
    F --> G
    G --> H
    D --> I
```

The infrastructure uses `DecompilerTestFixture` to set up temporary environments and configure `IFernflowerPreferences` for test runs [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:35-63](). A specialized `TestConsoleDecompiler` extends the standard CLI to handle in-memory bytecode and zip file caching during test execution [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:143-183]().

For details on test data organization and specific test runners, see [Test Infrastructure](#8.1).

**Sources:** [test/org/jetbrains/java/decompiler/manual/fixtures/DecompilerTestFixture.java:28-63](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:28-50]()

## Bytecode Source Mapping

The `BytecodeSourceMapper` and `BytecodeMappingTracer` system provides the core functionality for tracking relationships between original bytecode offsets and reconstructed Java source lines. This is critical for generating valid `LineNumberTable` attributes in decompiled classes and for verifying decompiler logic.

### Mapping Data Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        BC["Bytecode Offsets"]
        TB["TextBuffer"]
        BMT["BytecodeMappingTracer"]
        BSM["BytecodeSourceMapper"]
    end

    subgraph "Output Space"
        DEC[".dec Mapping Block"]
        LNT["LineNumberTable"]
    end

    BC --> BMT
    BMT -- "addMapping()" --> BSM
    TB -- "line tracking" --> BMT
    BSM -- "dumpMapping()" --> DEC
    BSM -- "getOriginalLinesMapping()" --> LNT
```

The system uses a nested map structure to associate class names and method signatures with specific bytecode-to-line correlations [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-26]().

For details on the mapping format and the tracer implementation, see [Bytecode Source Mapping](#8.2).

**Sources:** [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java:18-42](), [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java:15-54]()

## Validation Systems

### Golden File Comparison
Fernflower uses `.dec` files as "golden" references. These files contain the expected Java source followed by a dump of the bytecode mapping. The `DecompilerFileComparisonFailedError` class implements `FileComparisonData`, allowing IDEs like IntelliJ IDEA to provide a visual diff and a "one-click" update for expected results [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:16-45]().

### Round-Trip Testing
The `DecompilerRoundTripTestCase` facilitates a complex validation flow:
1. Compile source code using a specific compiler (e.g., Javac, ECJ).
2. Decompile the resulting bytecode using Fernflower.
3. Compare the output against expected results [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:41-63]().

### Cancellation & Timeout
To prevent the decompiler from hanging on obfuscated or extremely complex code, the framework includes `CancellationManager`. Tests like `CancellableTest` verify that the engine respects interruption points and timeouts [src/org/jetbrains/java/decompiler/main/CancellationManager.java:8-42]().

**Sources:** [test/org/jetbrains/java/decompiler/DecompilerFileComparisonFailedError.java:39-50](), [test/org/jetbrains/java/decompiler/roundTrip/fixtures/DecompilerRoundTripTestCase.java:89-91](), [src/org/jetbrains/java/decompiler/main/CancellationManager.java:44-72]()

## Child Pages
- [Test Infrastructure](#8.1) — Detailed guide to `DecompilerTestFixture`, bulk testing, and test data management.
- [Bytecode Source Mapping](#8.2) — Technical deep-dive into `BytecodeMappingTracer`, line number reconstruction, and the mapping dump format.

---

