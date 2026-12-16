<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 9 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs](Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs)
- [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj](Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj)
- [Cpp2IL.Core.Tests/DllOutputTests.cs](Cpp2IL.Core.Tests/DllOutputTests.cs)
- [Cpp2IL.Core.Tests/MethodOverridesTests.cs](Cpp2IL.Core.Tests/MethodOverridesTests.cs)
- [Cpp2IL.Core.Tests/TypeAnalysisContextExtensions.cs](Cpp2IL.Core.Tests/TypeAnalysisContextExtensions.cs)
- [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs](Cpp2IL.Core/Extensions/AccessibilityExtensions.cs)
- [Cpp2IL.Core/Extensions/EnumerableExtensions.cs](Cpp2IL.Core/Extensions/EnumerableExtensions.cs)
- [Cpp2IL.Core/Extensions/StringExtensions.cs](Cpp2IL.Core/Extensions/StringExtensions.cs)
- [LibCpp2ILTests/LibCpp2ILTests.csproj](LibCpp2ILTests/LibCpp2ILTests.csproj)

</details>



The Cpp2IL project employs a comprehensive test infrastructure designed to validate the parsing of IL2CPP metadata, the accuracy of binary analysis, and the integrity of the generated managed assemblies. The test suite covers multiple Unity versions and architectures to ensure backward compatibility and regression testing across the evolving IL2CPP format.

## Test Infrastructure

Testing is primarily divided into two main projects: `LibCpp2ILTests` (using xUnit) for low-level metadata parsing and `Cpp2IL.Core.Tests` (using NUnit) for high-level analysis and assembly generation. 

### Test Projects and Frameworks

| Project | Test Framework | Primary Purpose |
| :--- | :--- | :--- |
| `LibCpp2ILTests` | xUnit | Validates `LibCpp2IL` metadata parsing, binary readers, and platform-specific headers (PE, ELF, Mach-O). |
| `Cpp2IL.Core.Tests` | NUnit | Validates `Cpp2IL.Core` analysis contexts, ISIL translation, method overrides, and DLL output. |

Both projects utilize `coverlet.msbuild` and `coverlet.collector` to track code coverage during test execution.

Sources: [LibCpp2ILTests/LibCpp2ILTests.csproj:19-26](), [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj:20-29]()

### Test Game Loader
To facilitate consistent testing across different Unity environments, the `TestGameLoader` class provides helper methods to initialize the `Cpp2IlApi` and load specific "Simple" game projects stored in the repository. These "Simple" games are minimal IL2CPP builds used as ground truth for various analysis scenarios.

| Helper Method | Unity Version | Metadata Version | Target Project |
| :--- | :--- | :--- | :--- |
| `LoadSimple2019Game()` | 2019.4.34f1 | 24 | `Simple_2019_4_34` |
| `LoadSimple2022Game()` | 2022.3.35f1 | 29 | `Simple_2022_3_35` |
| `LoadSimpleV106Game()` | 6000.5.0a6 | 31 (Dynamic Width) | `Simple_6000_5_0_a6` |

Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:10-10](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:12-12]()

### Test Data Relationships
The following diagram illustrates how the test infrastructure interacts with the core API to prepare the `ApplicationAnalysisContext` used in almost all test cases.

Title: Test Infrastructure Lifecycle
```mermaid
graph TD
    subgraph "Test_Execution"
        NUnit["NUnit / xUnit Runner"]
        TestClass["e.g., MethodOverridesTests"]
    end

    subgraph "Cpp2IL_Core_Tests"
        TGL["TestGameLoader"]
        Paths["Paths.cs"]
    end

    subgraph "Cpp2IL_Core"
        API["Cpp2IlApi"]
        AAC["ApplicationAnalysisContext"]
    end

    NUnit --> TestClass
    TestClass --> TGL
    TGL --> Paths
    TGL --> API
    API --> AAC
    AAC --> TestClass
```
Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:8-11](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:10-15]()

## Unit and Integration Tests

The core test suite validates the semantic correctness of the analysis engine. This includes verifying that type hierarchies are correctly reconstructed and that member accessibility is properly calculated.

*   **Method Overrides**: The `MethodOverridesTests` class verifies that `MethodAnalysisContext` correctly identifies parent methods in the inheritance chain (e.g., `System.Object.GetHashCode`) and properly maps explicit interface implementations in `System.Collections.Generic.List<T>`.
*   **Accessibility Extensions**: `AccessibilityExtensionsTests` validates visibility rules between different `TypeAnalysisContext` instances using the `IsAccessibleTo` extension method, covering public, internal, and nested private visibility.
*   **DLL Output**: `DllOutputTests` ensures that the `AsmResolverDllOutputFormat` can successfully build valid assemblies and that `mscorlib` is correctly identified as its own core library without external references.
*   **Metadata Variants**: Specialized tests for modern IL2CPP features, such as dynamic-width indices in Unity 6000+ (v31 metadata).

For details, see [Unit and Integration Tests](#9.1).

Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:5-48](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:7-32](), [Cpp2IL.Core.Tests/DllOutputTests.cs:13-45](), [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs:12-75]()

## Graphing and CFG Tests

Analysis of method bodies and control flow is tested through architecture-specific disassembler tests and graph construction helpers.

*   **Architecture Tests**: The `Arm64Disassembler` contains unit tests for specific instruction categories like `DataProcessingTests`, `LoadStoreTests`, and `SimdTest` to ensure the translation to ISIL is accurate.
*   **Control Flow Graphs**: The system uses `BasicGraph` and `ExceptionThrowingGraph` helpers in the `Cpp2IL.Core.Tests/Graphing` namespace to validate that the `IsilControlFlowGraph` correctly identifies basic block boundaries and handles branching logic.

For details, see [Graphing and CFG Tests](#9.2).

## Core Test Entities
This diagram maps the conceptual test categories to the specific classes and files that implement them.

Title: Test Class Mapping
```mermaid
classDiagram
    class TestGameLoader {
        +LoadSimple2019Game()
        +LoadSimple2022Game()
    }
    class MethodOverridesTests {
        +OverridesTests()
        +InterfaceMethodsShouldNotOverrideAnything()
    }
    class AccessibilityExtensionsTests {
        +AccessibilityTests()
    }
    class DllOutputTests {
        +AllAssembliesBuild()
        +MscorlibIsItsOwnCorLib()
    }
    class AccessibilityExtensions {
        <<internal static>>
        +IsAccessibleTo(TypeAnalysisContext, TypeAnalysisContext)
        +IsAssignableTo(TypeAnalysisContext, TypeAnalysisContext)
    }

    TestGameLoader ..> MethodOverridesTests : provides context
    MethodOverridesTests ..> TypeAnalysisContext : tests
    AccessibilityExtensionsTests ..> AccessibilityExtensions : tests
    DllOutputTests ..> AsmResolverDllOutputFormatDefault : tests
```
Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:5-10](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:7-12](), [Cpp2IL.Core.Tests/DllOutputTests.cs:13-20](), [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs:10-15]()

---

