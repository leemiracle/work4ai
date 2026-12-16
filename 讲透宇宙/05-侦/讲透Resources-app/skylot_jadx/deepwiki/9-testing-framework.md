<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 9 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)

</details>



The JADX testing framework provides a robust infrastructure for validating decompiler correctness. It enables end-to-end verification by compiling Java source code into DEX/JAR, decompiling it back to Java, and performing both static assertions on the resulting code and functional verification via reflection.

## Overview

The framework is built around the `IntegrationTest` base class, which orchestrates the lifecycle of a test from environment setup to final assertions.

Diagram: Testing Framework Architecture Overview
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserTest["Developer writes Test Class"]
        Verify["Verify Logic & Structure"]
    end

    subgraph "Code Entity Space"
        direction TB
        IT["IntegrationTest [jadx.tests.api.IntegrationTest]"]
        TC["TestCompiler [jadx.tests.api.compiler.TestCompiler]"]
        JD["JadxDecompiler [jadx.api.JadxDecompiler]"]
        
        UserTest --> IT
        IT -->|"compiles via"| TC
        TC -->|"provides input to"| JD
        JD -->|"generates"| ClassNode["ClassNode [jadx.core.dex.nodes.ClassNode]"]
        ClassNode -->|"verified by"| JCA["JadxCodeAssertions"]
        Verify --> JCA
    end
```
Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:85-132]()

## Infrastructure Components

The testing system is split into two primary areas: the integration infrastructure and utility/assertion extensions. As a parent page, this section provides a high-level overview. For deep technical details, refer to the child pages.

### Integration Test Infrastructure
The core of the framework is `IntegrationTest`. It manages a temporary directory for build artifacts and configures `JadxArgs` with strict settings for testing, such as enabling debug comments and SSA consistency checks [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:134-160](). 

Subclasses like `SmaliTest` and `RaungTest` allow testing alternate input formats directly without compiling Java source code [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java:19-36]().

For details, see [Integration Test Infrastructure](#9.1).

Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:134-160](), [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java:19-36]()

### Test Utilities and Assertions
JADX uses specialized utilities and fluent assertions to ensure the decompiler's internal state remains valid throughout the transformation pipeline, validating constraints such as SSA consistency using `DebugChecks` [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:56-57]().

For details, see [Test Utilities and Assertions](#9.2).

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:56-57]()

## Testing Workflow

A typical JADX test involves defining a target class as an inner static class, which JADX then compiles, decompiles, and verifies through structured execution steps.

Diagram: Decompilation Test Execution Workflow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        DefineTest["Define Test Class"]
        ExecuteTest["Run JUnit Test"]
    end

    subgraph "Code Entity Space"
        direction TB
        ClassNodeInput["RootNode [jadx.core.dex.nodes.RootNode]"]
        DecompileMethod["JavaClass.getCodeInfo() [jadx.api.JavaClass]"]
        AssertOutput["assertThat() Assertions"]

        DefineTest --> ClassNodeInput
        ClassNodeInput --> DecompileMethod
        DecompileMethod --> AssertOutput
        AssertOutput --> ExecuteTest
    end
```
Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:187-205](), [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:141-152]()

## Execution and Verification

### Static Verification
Tests use assertions on the `ClassNode` or the generated code string to verify the decompiler's structural output. This ensures that high-level constructs like control flow regions, expressions, and assignments are correctly reconstructed.

Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:187-205]()

### Functional Verification (Auto-Check)
If the test class contains a method named `check()`, the framework can perform a functional "round-trip" verification:
1. The framework identifies the `check` method name constant [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:105-105]().
2. It executes the logic on the original compiled bytecode.
3. It compiles the **decompiled** source code generated by JADX.
4. It executes the `check()` method on the re-compiled class to ensure the decompiler did not break program semantics.

Sources: [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:105-105](), [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:137-160]()

---

