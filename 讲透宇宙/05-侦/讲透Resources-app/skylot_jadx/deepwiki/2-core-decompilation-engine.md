<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 2 Core Decompilation Engine · fetched 2026-11-16 -->

# Core Decompilation Engine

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



The Core Decompilation Engine is the subsystem responsible for transforming DEX and Java bytecode into readable Java source code. It orchestrates a multi-stage pipeline [jadx-core/src/main/java/jadx/core/Jadx.java:87-99]() that parses bytecode, constructs control flow graphs, applies SSA transformations, forms hierarchical control flow regions, optimizes instructions, and generates clean Java source code [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115]().

As a parent overview, this page introduces the core architecture and pipeline stages. For deep technical details, refer to the child pages linked throughout this document.

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:87-99](), [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:102-115]()

---

## Architecture and Data Flow

The decompilation engine organizes its state around `RootNode`, which acts as the global registry for classes (`ClassNode`), methods (`MethodNode`), basic blocks (`BlockNode`), and instructions (`InsnNode`) [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-85]().

### Diagram: Natural Language Space to Code Entity Space (Architecture)
This diagram bridges high-level decompilation phases to the underlying codebase classes and visitor structures.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:BytecodeLoading"
        Input["InputFiles"] --> Loader["InputPluginsAndReaders"]
    end

    subgraph "CodeEntitySpace:CoreNodes"
        Loader --> Root["RootNode"]
        Root --> Cls["ClassNode"]
        Cls --> Mth["MethodNode"]
    end

    subgraph "NaturalLanguageSpace:AnalysisPipeline"
        Mth --> CFG["BlockSplitterAndBlockProcessor"]
        CFG --> SSA["SSATransform"]
        SSA --> Types["TypeInferenceVisitor"]
        Types --> Regions["RegionMakerVisitor"]
    end

    subgraph "CodeEntitySpace:CodeGeneration"
        Regions --> CGen["ClassGen"]
        CGen --> MGen["MethodGen"]
        MGen --> RGen["RegionGen"]
        RGen --> IGen["InsnGen"]
    end

    IGen --> Output["ICodeInfoOrJavaSource"]
```

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-85](), [jadx-core/src/main/java/jadx/core/Jadx.java:101-190]()

---

## Subsystem Components and Child Pages

The core decompilation engine is organized into several distinct functional areas, detailed in the following child pages:

### 2.1 API and Orchestration
Documents `JadxDecompiler` as the primary orchestration entry point, `RootNode` as the central registry, and the public API layer (`JavaClass`, `JavaMethod`, `JavaField`, `JavaVariable`, `JavaPackage`) providing stable interfaces to decompiled entities.
- For details, see [API and Orchestration](#2.1).

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:51-70]()

### 2.2 Decompilation Pipeline
Explains the visitor pattern-based pipeline (`IDexTreeVisitor`), detailing transformation passes from pre-decompile through SSA conversion, optimization, region building, and final code generation [jadx-core/src/main/java/jadx/core/Jadx.java:87-190]().
- For details, see [Decompilation Pipeline](#2.2).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:87-190]()

### 2.3 Control Flow Analysis
Covers Control Flow Graph (CFG) construction via `BlockSplitter`, basic block analysis (`BlockNode`), dominator tree computation, and path utilities [jadx-core/src/main/java/jadx/core/Jadx.java:134-140]().
- For details, see [Control Flow Analysis](#2.3).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:134-140]()

### 2.4 Region Formation
Details how `RegionMakerVisitor` transforms flat basic blocks into hierarchical control flow constructs such as `IfRegion`, `LoopRegion`, `SwitchRegion`, and `TryCatchRegion` [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-85]().
- For details, see [Region Formation](#2.4).

Sources: [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-85]()

### 2.5 Instruction Simplification
Explains optimization and modification passes including `SimplifyVisitor`, `CodeShrinkVisitor`, `ConstInlineVisitor`, `DeboxingVisitor`, `InlineMethods`, and `PrepareForCodeGen` [jadx-core/src/main/java/jadx/core/Jadx.java:140-180]().
- For details, see [Instruction Simplification](#2.5).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:140-180]()

### 2.6 Code Generation
Describes the hierarchical code generation subsystem (`ClassGen` → `MethodGen` → `RegionGen` → `InsnGen`), alongside `NameGen`, `TypeGen`, and metadata annotation systems [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90]().
- For details, see [Code Generation](#2.6).

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90]()

### 2.7 Type System and Inference
Covers the `ArgType` type hierarchy, SSA variables, generic signature parsing, `TypeCompare`, and `TypeInferenceVisitor` bound collection and resolution passes [jadx-core/src/main/java/jadx/core/Jadx.java:145-156]().
- For details, see [Type System and Inference](#2.7).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:145-156]()

### 2.8 Deobfuscation and Renaming
Documents deobfuscation utilities including `NameMapper`, `RenameVisitor`, user-defined renames, and aliasing systems in `ClassInfo`, `MethodInfo`, and `FieldInfo` [jadx-core/src/main/java/jadx/core/Jadx.java:107-112]().
- For details, see [Deobfuscation and Renaming](#2.8).

Sources: [jadx-core/src/main/java/jadx/core/Jadx.java:107-112]()

---

## Diagram: Decompilation Generation Flow
This diagram illustrates how generators correspond to core AST/IR nodes during the final emission phase, linking natural language/AST concepts directly to code generator classes.

```mermaid
graph LR
    subgraph "GeneratorClasses"
        CG["ClassGen"]
        MG["MethodGen"]
        RG["RegionGen"]
        IG["InsnGen"]
    end

    subgraph "TargetNodes"
        CN["ClassNode"]
        MN["MethodNode"]
        CT["IContainerOrRegion"]
        IN["InsnNode"]
    end

    CG -->|uses| CN
    MG -->|uses| MN
    RG -->|uses| CT
    IG -->|uses| IN

    CG --> MG
    MG --> RG
    RG --> IG
```

Sources: [jadx-core/src/main/java/jadx/core/codegen/ClassGen.java:59-115](), [jadx-core/src/main/java/jadx/core/codegen/MethodGen.java:54-80](), [jadx-core/src/main/java/jadx/core/codegen/InsnGen.java:70-90](), [jadx-core/src/main/java/jadx/core/codegen/RegionGen.java:56-67]()

---

