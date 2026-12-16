<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-core/src/main/java/jadx/api/JavaField.java](jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-core/src/main/java/jadx/api/JavaVariable.java)
- [jadx-core/src/main/java/jadx/core/Consts.java](jadx-core/src/main/java/jadx/core/Consts.java)
- [jadx-core/src/main/java/jadx/core/Jadx.java](jadx-core/src/main/java/jadx/core/Jadx.java)
- [jadx-core/src/main/java/jadx/core/ProcessClass.java](jadx-core/src/main/java/jadx/core/ProcessClass.java)
- [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java](jadx-core/src/main/java/jadx/core/codegen/ClassGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java](jadx-core/src/main/java/jadx/core/codegen/InsnGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java](jadx-core/src/main/java/jadx/core/codegen/MethodGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/NameGen.java](jadx-core/src/main/java/jadx/core/codegen/NameGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java](jadx-core/src/main/java/jadx/core/codegen/RegionGen.java)
- [jadx-core/src/main/java/jadx/core/codegen/SimpleModeHelper.java](jadx-core/src/main/java/jadx/core/codegen/SimpleModeHelper.java)
- [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java](jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java)
- [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java](jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java)
- [jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java](jadx-core/src/main/java/jadx/core/dex/instructions/PhiInsn.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java)
- [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java](jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java](jadx-core/src/main/java/jadx/core/dex/visitors/ClassModifier.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/DotGraphVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/ModVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockExceptionHandler.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockFinisher.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockFinisher.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/BlockProcessor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/blocks/DominatorTree.java](jadx-core/src/main/java/jadx/core/dex/visitors/blocks/DominatorTree.java)
- [jadx-core/src/main/java/jadx/core/utils/BlockUtils.java](jadx-core/src/main/java/jadx/core/utils/BlockUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/DebugUtils.java](jadx-core/src/main/java/jadx/core/utils/DebugUtils.java)
- [jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java](jadx-core/src/main/java/jadx/core/utils/android/AndroidResourcesUtils.java)
- [jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java](jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java)
- [jadx-core/src/test/java/jadx/tests/api/SmaliTest.java](jadx-core/src/test/java/jadx/tests/api/SmaliTest.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch.java)
- [jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch2.java](jadx-core/src/test/java/jadx/tests/integration/trycatch/TestUnreachableCatch2.java)
- [jadx-core/src/test/smali/trycatch/TestUnreachableCatch.smali](jadx-core/src/test/smali/trycatch/TestUnreachableCatch.smali)
- [jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java](jadx-gui/src/main/java/jadx/gui/treemodel/JVariable.java)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within JADX. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and how these concepts map to specific implementation details.

---

## Core Decompilation Concepts

### Node Hierarchy
JADX represents the structure of the input files using a hierarchical "Node" system. These nodes store both the structural data and the attributes discovered during the visitor pipeline.

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **RootNode** | The central registry and entry point for a decompilation session. It holds global configuration, class maps, and resource storage. | `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70-90]()` |
| **ClassNode** | Represents a single class. It contains methods, fields, and inner classes. It manages its own `ProcessState`. | `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-87]()` |
| **MethodNode** | Represents a method within a class. It contains the instructions, blocks, and final region structure. | `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-96]()` |
| **FieldNode** | Represents a field within a class. | `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:63-63]()` |

Sources: `[jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:70-90]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-87]`, `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-96]`

### IR (Intermediate Representation) Levels
JADX transforms code through several levels of abstraction, referred to as different IRs.

*   **Instructions IR**: The initial flat list of `InsnNode` objects decoded from bytecode by `InsnDecoder`.
*   **Blocks IR**: A Control Flow Graph (CFG) where instructions are grouped into `BlockNode` units connected by edges.
*   **Regions IR**: A hierarchical structure where blocks are grouped into high-level Java constructs (If, Loop, Try/Catch) represented by `IRegion`.

Title: IR Transformation Flow
```mermaid
graph TD
    subgraph "BytecodeSpace"
        A["ICodeReader"] -->|"InsnDecoder.process()"| B["InsnNodeArray"]
    end

    subgraph "BlockIRSpace"
        B -->|"BlockSplitter"| C["BlockNodeCFG"]
        C -->|"SSATransform"| D["SSAVarVariables"]
    end

    subgraph "RegionIRSpace"
        D -->|"RegionMakerVisitor"| E["IRegionHierarchy"]
    end

    subgraph "JavaSpace"
        E -->|"ClassGenAndMethodGen"| F["JavaSourceCode"]
    end
```
Sources: `[jadx-core/src/main/java/jadx/core/Jadx.java:122-173]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:171-177]()`

---

## Technical Jargon & Abbreviations

### SSA (Static Single Assignment)
A property of the IR where every variable is assigned exactly once. JADX performs an `SSATransform` to convert registers into `SSAVar` instances, which simplifies type inference and optimization passes.
*   **Implementation**: `SSATransform` is added to the visitor list in `Jadx.getRegionsModePasses`.
*   **Code Pointer**: `[jadx-core/src/main/java/jadx/core/Jadx.java:144-144]()`.

### Visitor Pipeline
The sequence of `IDexTreeVisitor` implementations that process the `RootNode`. Passes are divided into "Pre-Decompile" (global analysis) and "Decompile" (method-specific) stages.
*   **Orchestrator**: `ProcessClass` executes the pipeline for each class.
*   **Key Function**: `[jadx-core/src/main/java/jadx/core/Jadx.java:88-100]()` defines the lists of visitors based on `DecompilationMode`.

### Deobfuscation Alias
JADX distinguishes between the "Original Name" (from bytecode) and the "Alias" (the name that will appear in generated code). If deobfuscation is enabled, `NameMapper` generates new aliases for cryptic identifiers.
*   **Implementation**: `ClassInfo`, `MethodInfo`, and `FieldInfo` all provide alias management.
*   **Code Pointer**: `[jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:195-197]()` shows usage of aliases during class declaration generation.

### Attribute Storage
A mechanism to attach metadata to any Node without changing the class structure. Attributes (e.g., `AFlag`, `AType`) signal to later passes or code generators that specific logic should be applied (e.g., `AFlag.DONT_GENERATE`).
*   **Base Class**: `NotificationAttrNode` (extended by `ClassNode`, `MethodNode`, etc.).
*   **Code Pointer**: `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-60]()`.

Sources: `[jadx-core/src/main/java/jadx/core/Jadx.java:88-120]()`, `[jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:57-60]()`, `[jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:195-197]()`

---

## Domain Concepts

### Resource Processing
Android-specific decoding of binary files into human-readable formats.

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **ARSC** | The `resources.arsc` file containing the resource table. | `[jadx-core/src/main/java/jadx/core/xmlgen/ResourceStorage.java:1]()` |
| **Binary XML** | Compiled XML format used in APKs (e.g., `AndroidManifest.xml`). | `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:1]()` |
| **String Pool** | A block in binary XML or ARSC containing all unique strings. | `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLStrings.java:1]()` |
| **ManifestAttributes** | Interprets Android-specific integer constants in the manifest. | `[jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:1]()` |

Title: Resource Data Flow
```mermaid
graph LR
    subgraph "InputSpace"
        A["InputStreamBinaryXML"]
    end

    subgraph "ParsingLogic"
        B["ParserStream"] --> C["BinaryXMLParser"]
        C --> D["BinaryXMLStringsPool"]
        C --> E["ValuesParserResIDs"]
    end

    subgraph "OutputSpace"
        F["ICodeWriter"] --> G["HumanReadableXML"]
    end

    A --> B
    E -->|"resolve ID to name"| C
    C --> F
```
Sources: `[jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:1]()`, `[jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:1]()`

### Instruction Wrapping
The process of nesting instructions to create complex expressions. For example, converting `s1 = a + b; s2 = s1 * c;` into `(a + b) * c`.
*   **Entity**: `InsnWrapArg` is an argument that contains another `InsnNode`.
*   **Implementation**: `[jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:138-147]()`.

### Fallback Mode
A decompilation mode that skips complex structural analysis (Region building) and outputs a linear representation of instructions with `goto` statements.
*   **Trigger**: User flag `--fallback` or a `JadxRuntimeException` during normal processing.
*   **Implementation**: `[jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-67]()`, `[jadx-core/src/main/java/jadx/core/dex/visitors/FallbackModeVisitor.java:1]()`.

Sources: `[jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:138-147]()`, `[jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-67]()`, `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-118]()`

### Integration Testing Infrastructure
The testing framework used to verify decompilation accuracy by compiling Java source, decompiling the resulting DEX, and executing assertions.

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **IntegrationTest** | Base class for tests that automate the full compile-decompile-verify cycle. | `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:85-88]()` |
| **check()** | A magic method name in test classes that is automatically executed by the test runner after decompilation. | `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:101-105]()` |
| **JadxDecompiler** | The primary orchestrator for library-mode usage, also used in tests to load files. | `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-95]()` |

Title: Test Execution Flow
```mermaid
graph TD
    subgraph "TestPreparation"
        A["IntegrationTestGetClassNode"] -->|"JavaUtilsCompile"| B["DEXFiles"]
    end

    subgraph "DecompilationPhase"
        B -->|"JadxDecompilerLoad"| C["RootNode"]
        C -->|"ProcessClassProcess"| D["DecompiledJavaSource"]
    end

    subgraph "VerificationPhase"
        D -->|"TestCompilerCompile"| E["LoadedClass"]
        E -->|"ReflectionInvokeCheck"| F["TestAssertions"]
    end
```
Sources: `[jadx-core/src/test/java/jadx/tests/api/IntegrationTest.java:85-132]()`, `[jadx-core/src/main/java/jadx/api/JadxDecompiler.java:87-139]()`