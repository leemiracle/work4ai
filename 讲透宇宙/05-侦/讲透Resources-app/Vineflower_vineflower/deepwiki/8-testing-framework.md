<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 8 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/kotlin/testData/results/pkg/TestWhenBoolean.dec](plugins/kotlin/testData/results/pkg/TestWhenBoolean.dec)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/struct/DirectoryContextSource.java](src/org/jetbrains/java/decompiler/struct/DirectoryContextSource.java)
- [src/org/jetbrains/java/decompiler/struct/JarContextSource.java](src/org/jetbrains/java/decompiler/struct/JarContextSource.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [test/org/jetbrains/java/decompiler/BulkDecompilationTest.java](test/org/jetbrains/java/decompiler/BulkDecompilationTest.java)
- [test/org/jetbrains/java/decompiler/CommandLineTest.java](test/org/jetbrains/java/decompiler/CommandLineTest.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)
- [testData/bulk.zip](testData/bulk.zip)
- [testData/classes/bulk/META-INF/MANIFEST.MF](testData/classes/bulk/META-INF/MANIFEST.MF)
- [testData/classes/bulk/pkg/Main.class](testData/classes/bulk/pkg/Main.class)
- [testData/classes/bulk/pkg/res/Loader.class](testData/classes/bulk/pkg/res/Loader.class)
- [testData/classes/bulk/pkg/res/resource.txt](testData/classes/bulk/pkg/res/resource.txt)
- [testData/kt25937/kt/Kt25937Kt.java](testData/kt25937/kt/Kt25937Kt.java)
- [testData/kt25937/kt/Kt25937_1Kt.java](testData/kt25937/kt/Kt25937_1Kt.java)
- [testData/results/pkg/TestAnonymousClassConstructor.dec](testData/results/pkg/TestAnonymousClassConstructor.dec)
- [testData/results/pkg/TestBinaryOperationWrapping.dec](testData/results/pkg/TestBinaryOperationWrapping.dec)
- [testData/results/pkg/TestGroovyClass.dec](testData/results/pkg/TestGroovyClass.dec)
- [testData/results/pkg/TestGroovyTryCatch.dec](testData/results/pkg/TestGroovyTryCatch.dec)
- [testData/results/pkg/TestIfLoop.dec](testData/results/pkg/TestIfLoop.dec)
- [testData/results/pkg/TestMethodHandles.dec](testData/results/pkg/TestMethodHandles.dec)
- [testData/results/pkg/TestRecordBig.dec](testData/results/pkg/TestRecordBig.dec)
- [testData/results/pkg/TestTextBlocks.dec](testData/results/pkg/TestTextBlocks.dec)
- [testData/results/pkg/TestTryWithResourcesLoopJ16.dec](testData/results/pkg/TestTryWithResourcesLoopJ16.dec)
- [testData/results/pkg/TestTryWithResourcesReturn.dec](testData/results/pkg/TestTryWithResourcesReturn.dec)
- [testData/results/pkg/TestTryWithResourcesReturnJ16.dec](testData/results/pkg/TestTryWithResourcesReturnJ16.dec)
- [testData/results/pkg/TestTryWithResourcesSwitchJ16.dec](testData/results/pkg/TestTryWithResourcesSwitchJ16.dec)
- [testData/results/pkg/TestVarHandles.dec](testData/results/pkg/TestVarHandles.dec)
- [testData/src/java16/pkg/TestTextBlocks.java](testData/src/java16/pkg/TestTextBlocks.java)
- [testData/src/java16/pkg/TestTryWithResourcesReturnJ16.java](testData/src/java16/pkg/TestTryWithResourcesReturnJ16.java)
- [testData/src/java16/pkg/TestTryWithResourcesSwitchJ16.java](testData/src/java16/pkg/TestTryWithResourcesSwitchJ16.java)
- [testData/src/java8/pkg/TestBinaryOperationWrapping.java](testData/src/java8/pkg/TestBinaryOperationWrapping.java)
- [testData/src/java8/pkg/TestMethodHandles.java](testData/src/java8/pkg/TestMethodHandles.java)
- [testData/src/java8/pkg/TestTryWithResourcesReturn.java](testData/src/java8/pkg/TestTryWithResourcesReturn.java)
- [testData/src/java9/pkg/TestVarHandles.java](testData/src/java9/pkg/TestVarHandles.java)
- [testFixtures/org/jetbrains/java/decompiler/DecompilerTestFixture.java](testFixtures/org/jetbrains/java/decompiler/DecompilerTestFixture.java)
- [testFixtures/org/jetbrains/java/decompiler/SingleClassesTestBase.java](testFixtures/org/jetbrains/java/decompiler/SingleClassesTestBase.java)

</details>



The Vineflower testing framework provides a comprehensive set of tools for validating decompiler correctness. It operates by processing compiled Java classes (and other JVM languages) and comparing the resulting source code against expected output files.

## Primary Regression Suite: SingleClassesTest

`SingleClassesTest` is the central regression testing class. It extends `SingleClassesTestBase` to define and execute hundreds of individual test cases organized into functional sets.

### Test Sets and Configuration
Tests are grouped into "sets" that apply specific `IFernflowerPreferences` to the decompiler engine. This allows testing the same input code under different transformation rules.

| Test Set | Key Preferences Applied | Purpose |
| :--- | :--- | :--- |
| **Default** | `BYTECODE_SOURCE_MAPPING`, `DUMP_ORIGINAL_LINES` | Standard decompilation with line mapping. |
| **LVT** | `USE_DEBUG_VAR_NAMES`, `DECOMPILE_GENERIC_SIGNATURES` | Testing variable name recovery using the Local Variable Table. |
| **No LVT** | `USE_DEBUG_VAR_NAMES = 0` | Testing synthetic variable naming when debug info is missing. |
| **Renaming** | `RENAME_ENTITIES` | Validating the `IIdentifierRenamer` logic for obfuscated code. |
| **Javadoc** | `IFabricJavadocProvider` implementation | Testing the injection of custom Javadoc via the Fabric API. |

Sources: [test/org/jetbrains/java/decompiler/SingleClassesTest.java:13-135](), [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:12-180]()

### Test Registration
Tests are registered using the `register` method, which associates a Java version (e.g., `JAVA_8`, `JAVA_16`, `JASM`) with a class name.

```mermaid
flowchart TD
    subgraph Registration["Test Registration Phase"]
        A["SingleClassesTest.registerAll()"] --> B["registerSet('Default', ...)"]
        B --> C["register(JAVA_16, 'TestTryWithResourcesSwitchJ16')"]
        C --> D["register(JASM, 'TestComplexCondy')"]
    end

    subgraph Execution["Test Execution Phase"]
        E["SingleClassesTestBase"] --> F["DecompilerTestFixture.setUp()"]
        F --> G["DecompilerContext Initialization"]
        G --> H["ClassesProcessor.loadClasses()"]
        H --> I["ClassWriter.writeClass()"]
    end

    Registration -.-> Execution
```
Sources: [test/org/jetbrains/java/decompiler/SingleClassesTest.java:15-155](), [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:92-128](), [testFixtures/org/jetbrains/java/decompiler/SingleClassesTestBase.java:11-13]()

## Expected Output Format (.dec)

Vineflower uses a specialized `.dec` file format for expected outputs. These files contain the expected Java source code followed by a metadata section for line mappings and bytecode offsets.

### Structure of a .dec File
1.  **Java Source**: The recovered source code.
2.  **Class Mapping**: A `class 'package/ClassName'` block mapping method descriptors to line numbers.
3.  **Lines Mapping**: A summary of bytecode-to-source line correspondences.

Example from `TestGroovyTryCatch.dec`:
```java
// Source code...
class 'pkg/TestGroovyTryCatch' {
   method 'test ()V' {
      1      19
      5      23
   }
}
Lines mapping:
5 <-> 24
```
Sources: [testData/results/pkg/TestGroovyTryCatch.dec:1-264](), [testData/results/pkg/TestGroovyClass.dec:1-287]()

## Infrastructure Components

### DecompilerTestFixture
`DecompilerTestFixture` manages the lifecycle of a decompilation test. It initializes the `StructContext`, configures the `IResultSaver` to capture output in memory, and provides the `decompile()` method that orchestrates the engine.
Sources: [testFixtures/org/jetbrains/java/decompiler/DecompilerTestFixture.java:1-20]()

### BulkDecompilationTest
Unlike `SingleClassesTest` which focuses on individual classes, `BulkDecompilationTest` validates the decompiler's ability to handle entire JAR files or directories. It ensures that `ConsoleDecompiler` correctly navigates complex structures like `testData/bulk.zip`.
Sources: [test/org/jetbrains/java/decompiler/BulkDecompilationTest.java:1-20]()

### CommandLineTest
This suite tests the `ConsoleDecompiler` entry point and the `OptionParser`. It verifies that CLI arguments are correctly translated into `IFernflowerPreferences`.
Sources: [test/org/jetbrains/java/decompiler/CommandLineTest.java:1-10]()

## Debugging and Visualization Utilities

### DotExporter
`DotExporter` is a critical debugging tool that visualizes the internal state of the decompiler at various stages. It generates Graphviz `.dot` files for:
*   **Control Flow Graphs (CFG)**: Visualizing `BasicBlock` and `ExceptionRangeCFG`.
*   **Statement Trees**: Showing the hierarchy of `Statement` objects (e.g., `IfStatement`, `CatchStatement`).
*   **Data Flow**: Visualizing `DirectGraph` and `VarVersionsGraph` for SSA analysis.

It is triggered automatically during failures if `DUMP_ERROR_DOTS` is enabled via the `DOT_ERROR_EXPORT_DIR` system property.

```mermaid
flowchart LR
    A["MethodProcessor.codeToJava"] --> B{Error Occurred?}
    B -- Yes --> C["DotExporter.errorToDotFile()"]
    B -- No --> D["ClassWriter.invokeProcessors"]
    D --> E["DotExporter.toDotFile('lateDecompileRecord')"]
    C --> F[".dot File Output"]
    E --> F
```
Sources: [src/org/jetbrains/java/decompiler/util/DotExporter.java:30-158](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:113-121]()

### Error Handling in ClassWriter
When decompilation fails, `ClassWriter` attempts to provide a "partial" decompilation. It catches `Throwable` during method processing and appends a comment to the source indicating where the failure occurred (e.g., `MethodProcessor.codeToJava`).
Sources: [src/org/jetbrains/java/decompiler/main/ClassWriter.java:53-85](), [testData/results/pkg/TestTryWithResourcesReturnJ16.dec:94-156]()

## Specialized Feature Testing

The framework includes dedicated tests for complex transformations:
*   **Try-With-Resources**: Handled by `TryWithResourcesProcessor` and `TryHelper`. Tests like `TestTryWithResourcesReturnJ16` verify the merging of nested try blocks and resource recovery for both Java 8 and Java 11+ patterns.
*   **Groovy/Kotlin/Scala**: Specialized test data in `testData/results/pkg/` ensures that language-specific patterns (like Groovy `CallSite` arrays) are handled correctly.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/TryWithResourcesProcessor.java:22-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/TryHelper.java:13-49](), [testData/results/pkg/TestGroovyTryCatch.dec:1-10]()

---

