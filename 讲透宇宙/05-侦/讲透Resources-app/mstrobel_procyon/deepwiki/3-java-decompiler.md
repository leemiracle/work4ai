<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · page 3 Java Decompiler · fetched 2026-11-16 -->

# Java Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java)
- [README.md](README.md)

</details>



This page describes the decompiler subsystem as a whole: its overall architecture, the two-layer AST design, and the pipeline from a `.class` file to rendered Java source text. It serves as the entry point for the more detailed sub-pages that cover each individual stage.

For CLI usage and programmatic entry points, see [CLI Usage and Programmatic API](#3.1). For the type loading and metadata system, see [Type Loading and Metadata System](#3.2). For bytecode analysis, see [Bytecode Analysis](#3.3).

---

## Purpose

The Java decompiler reconstructs human-readable Java source from compiled `.class` bytecode. It is implemented primarily in the `procyon-compilertools` module, with the `procyon-decompiler` module providing a standalone CLI front-end. The decompiler accepts individual `.class` files, type names on the classpath, or entire `.jar` archives as input, and produces `.java` source either to stdout or to a directory tree.

---

## Module Boundaries

The decompiler spans two modules:

| Module | Role |
|---|---|
| `procyon-compilertools` | All decompilation logic: bytecode reading, IR AST, Java AST, transforms, rendering |
| `procyon-decompiler` | CLI driver only; packages all dependencies into a self-contained fat JAR |

The entry point is `DecompilerDriver.main()` in [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155]().

---

## High-Level Pipeline

The decompilation process flows through five distinct stages, each of which is described in a dedicated sub-page.

**Diagram: End-to-End Decompilation Pipeline**

```mermaid
flowchart TD
    A["DecompilerDriver.main()"] --> B["CommandLineOptions\n(JCommander parse)"]
    B --> C["DecompilerSettings\n+ DecompilationOptions"]
    C --> D["ITypeLoader\n(InputTypeLoader / JarTypeLoader)"]
    D --> E["MetadataSystem\n.lookupType() / .resolve()"]
    E --> F["ClassFileReader\n(parses .class bytecode)"]
    F --> G["TypeDefinition\n(fields, methods, attributes)"]
    G --> H{"Language selection\n(DecompilerSettings.getLanguage())"}
    H -->|"Languages.java()"| I["JavaLanguage.decompileType()"]
    H -->|"Languages.bytecode()"| J["BytecodeLanguage.decompileType()"]
    H -->|"Languages.bytecodeAst()"| K["BytecodeAstLanguage.decompileType()"]
    I --> L["java.ast.AstBuilder\n(builds TypeDeclaration)"]
    L --> M["AstMethodBodyBuilder\n(bridges IR to Java AST)"]
    M --> N["ast.AstBuilder.build()\n(constructs IR Block)"]
    N --> O["AstOptimizer.optimize()\n(TypeAnalysis + passes)"]
    O --> P["transformBlock()\n(IR → Java AST nodes)"]
    P --> Q["TransformationPipeline\n.runTransformations()"]
    Q --> R["JavaOutputVisitor\n(renders Java source)"]
    R --> S["ITextOutput\n(stdout or file)"]
```

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:27-220](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java]()

---

## Two-Layer AST Architecture

The most important structural feature of the decompiler is its use of **two distinct, sequential AST representations**. Each layer has a defined purpose, and neither is bypassed.

**Diagram: Two-Layer AST Architecture (Class Names and Packages)**

```mermaid
graph LR
    subgraph IRLayer["Layer 1 — IR AST  (com.strobel.decompiler.ast)"]
        direction TB
        Block["Block"]
        BasicBlock["BasicBlock"]
        Loop["Loop"]
        Condition["Condition"]
        TryCatchBlock["TryCatchBlock"]
        CatchBlock["CatchBlock"]
        Expression["Expression"]
        AstCode["AstCode\n(~200 opcodes)"]
        Variable["Variable"]
        Block --> Loop & Condition & TryCatchBlock & BasicBlock & Expression
        TryCatchBlock --> CatchBlock
        Expression --> AstCode
        Expression --> Variable
    end

    subgraph JavaLayer["Layer 2 — Java AST  (com.strobel.decompiler.languages.java.ast)"]
        direction TB
        CompilationUnit["CompilationUnit"]
        TypeDeclaration["TypeDeclaration"]
        MethodDeclaration["MethodDeclaration"]
        BlockStatement["BlockStatement"]
        JavaExpr["Expression subtypes\n(BinaryOperatorExpression, etc.)"]
        CompilationUnit --> TypeDeclaration --> MethodDeclaration --> BlockStatement --> JavaExpr
    end

    IRLayer -->|"AstMethodBodyBuilder\n.createMethodBody()"| JavaLayer
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java:24-321](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-125]()

### Layer 1 — IR AST

The IR AST lives in the `com.strobel.decompiler.ast` package. It is a typed, tree-shaped representation of method bodies built directly from bytecode, with control flow already reconstructed into structured nodes.

| IR Node Type | Purpose |
|---|---|
| `Block` | Ordered list of child nodes; root of every method body |
| `BasicBlock` | A straight-line sequence with a leading `Label` and a trailing branch |
| `Loop` | `while`/`do-while` shape with an optional `condition` `Expression` |
| `Condition` | `if/else` shape with a condition `Expression` and true/false `Block`s |
| `TryCatchBlock` | try + `CatchBlock` list + optional finally `Block` |
| `Expression` | Leaf or composite node carrying an `AstCode` opcode and child `Expression` arguments |
| `Variable` | Represents a local variable or parameter; carries type information |

`Expression` nodes carry an `AstCode` operand (see [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java:24-321]()). The `AstCode` enum has two categories:

- **Raw opcodes** with a `__` prefix (e.g., `__IAdd`, `__ALoad0`) — these map directly to JVM instructions and are normalized away during optimization.
- **Virtual opcodes** without a prefix (e.g., `Add`, `Load`, `Store`, `InvokeVirtual`, `InitObject`) — these are the canonical high-level IR operations used by later stages.

#### IR Construction

`ast.AstBuilder.build()` (in [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130]()) is the static entry point. Given a `MethodBody`, it:

1. Copies and remaps instructions.
2. Inlines `jsr`/`ret` subroutines (`inlineSubroutines()`).
3. Runs `FinallyInlining`.
4. Builds a `ControlFlowGraph` using `ControlFlowGraphBuilder`.
5. Performs stack analysis (`performStackAnalysis()`).
6. Converts the flat bytecode list into a structured tree (`convertToAst()`).

#### IR Optimization

`AstOptimizer.optimize()` in [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:41-347]() applies an ordered sequence of passes enumerated in `AstOptimizationStep` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java:19-83]()). The major phase groups are:

| Phase | Key Steps |
|---|---|
| Pre-inference cleanup | `RemoveRedundantCode`, `ReduceBranchInstructionSet`, `InlineVariables`, `CopyPropagation` |
| Type inference | `TypeInference` → `TypeAnalysis.run()` |
| Block-level optimizations | `SimplifyShortCircuit`, `SimplifyTernaryOperator`, `TransformObjectInitializers`, `TransformArrayInitializers`, `IntroducePostIncrement`, `InlineLambdas` |
| Control flow | `FindLoops`, `FindConditions`, `FlattenNestedMovableBlocks` |
| Goto elimination | `GotoRemoval`, `GotoRemoval2` (via `GotoRemoval.removeGotos()`) |
| Post-cleanup | `RecombineVariables`, `CleanUpTryBlocks`, `InlineVariables3`, `TypeInference2` |

`TypeAnalysis.run()` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:74-96]()) infers types for every `Expression` and `Variable` in the IR tree by building a dependency graph and iterating to a fixed point. It respects existing metadata from `LocalVariableTable` and `LocalVariableTypeTable` attributes when present.

The `Inlining` class ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java:38-500]()) handles variable inlining by tracking load and store counts per `Variable` and substituting the assigned expression directly at the single use site when safe to do so.

`PatternMatching` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java:33-500]()) provides stateless helper methods (`match()`, `matchGetArgument()`, `matchStore()`, `matchLoad()`, etc.) used throughout the optimizer to recognize IR patterns structurally.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:41-347](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java:19-83](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:74-96](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java:38-130]()

---

### Layer 2 — Java AST

The Java AST lives in the `com.strobel.decompiler.languages.java.ast` package and represents complete Java source constructs. It is not a transformation of the IR AST directly — the IR AST is used to build method bodies, while the Java AST is independently constructed from `TypeDefinition` metadata for the surrounding class structure.

`java.ast.AstBuilder` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-150]()) constructs the top-level tree:

- `addType(TypeDefinition)` → calls `createType()` → `createTypeNoCache()` → `createTypeCore()`, producing a `TypeDeclaration`.
- Method bodies are filled in by `AstMethodBodyBuilder.createMethodBody()`, which calls `ast.AstBuilder.build()` on the IR side and bridges the result into `BlockStatement` nodes.
- `runTransformations()` delegates to `TransformationPipeline.runTransformationsUntil()` and then applies `InsertParenthesesVisitor` for precedence-correct parenthesization.

AST nodes carry typed metadata via `Keys` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java]()) attached through a `putUserData`/`getUserData` mechanism. For example, a `TypeDeclaration` node carries a `Keys.TYPE_DEFINITION` key pointing back to its `TypeDefinition`.

After the transformation pipeline runs, `JavaOutputVisitor` traverses the final Java AST and writes text to an `ITextOutput`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-125](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java]()

---

## Alternative Output Modes

`DecompilerSettings.getLanguage()` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:105-111]()) defaults to `Languages.java()` but can be switched:

| Language | Class | Output |
|---|---|---|
| Java (default) | `JavaLanguage` | Decompiled `.java` source |
| Bytecode | `BytecodeLanguage` | Disassembled bytecode listing |
| Bytecode AST | `BytecodeAstLanguage` | IR AST dump (optimized or raw) |

`BytecodeLanguage` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:41-146]()) outputs a structured disassembly including the constant pool, type attributes, local variable tables, and raw instructions — all driven by the same `TypeDefinition` that `JavaLanguage` uses.

`BytecodeAstLanguage` dumps the IR AST after the `ast.AstBuilder` and optionally `AstOptimizer` have run, and is useful for debugging the decompiler pipeline itself.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:41-146](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:105-111]()

---

## Component Map

**Diagram: Key Classes and Their Locations**

```mermaid
graph TD
    subgraph CLI["procyon-decompiler"]
        DDrv["DecompilerDriver\n(DecompilerDriver.java)"]
        CLO["CommandLineOptions\n(CommandLineOptions.java)"]
        DDrv --> CLO
    end

    subgraph Settings["Configuration"]
        DS["DecompilerSettings\n(DecompilerSettings.java)"]
        DO["DecompilationOptions\n(DecompilationOptions.java)"]
    end

    subgraph TypeLoad["Type Loading (assembler/metadata)"]
        ITL["ITypeLoader"]
        InTL["InputTypeLoader"]
        CPTL["ClasspathTypeLoader"]
        JTL["JarTypeLoader"]
        MS["MetadataSystem"]
        CFR["ClassFileReader"]
        TD["TypeDefinition"]
        ITL --> InTL & CPTL & JTL
        MS --> CFR --> TD
    end

    subgraph IRAST["IR AST (decompiler/ast)"]
        IRAst["ast.AstBuilder\n.build()"]
        AstOpt["AstOptimizer\n.optimize()"]
        TA["TypeAnalysis\n.run()"]
        GR["GotoRemoval\n.removeGotos()"]
        Inl["Inlining"]
        AstCode2["AstCode (enum)"]
        AstOptStep["AstOptimizationStep (enum)"]
        IRAst --> AstOpt
        AstOpt --> TA & GR & Inl
        AstOpt --> AstOptStep
    end

    subgraph JavaAST["Java AST (languages/java/ast)"]
        JAAst["java.ast.AstBuilder\n.addType()"]
        AMBB["AstMethodBodyBuilder\n.createMethodBody()"]
        TP["TransformationPipeline\n.runTransformations()"]
        IPV["InsertParenthesesVisitor"]
        JOV["JavaOutputVisitor"]
        JAAst --> AMBB --> IRAst
        JAAst --> TP --> IPV --> JOV
    end

    DDrv --> DS & DO
    DS --> ITL
    DS --> MS
    TD --> JAAst
```

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:41-347](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-125]()

---

## Sub-Page Index

| Sub-page | Covers |
|---|---|
| [CLI Usage and Programmatic API](#3.1) | `DecompilerDriver`, `CommandLineOptions`, `Decompiler` convenience class, `DecompilerSettings`, `DecompilationOptions` |
| [Type Loading and Metadata System](#3.2) | `ITypeLoader`, `InputTypeLoader`, `ClasspathTypeLoader`, `JarTypeLoader`, `MetadataSystem`, `ClassFileReader`, `CommonTypeReferences`, `MethodBinder` |
| [Bytecode Analysis](#3.3) | `OpCode`, `Instruction`, `MethodReader`, `StackMappingVisitor`, `ControlFlowGraphBuilder`, `ExceptionHandlerMapper` |
| [IR AST: Construction, Type Analysis, and Optimization](#3.4) | `ast.AstBuilder.build()`, `TypeAnalysis`, `AstOptimizer`, `GotoRemoval`, `AstCode`, `PatternMatching`, `Variable` |
| [Java AST Construction](#3.5) | `java.ast.AstBuilder`, `AstMethodBodyBuilder`, `Keys`, `TransformationPipeline` invocation |
| [AST Transformation Pipeline](#3.6) | All transforms registered in `TransformationPipeline`, ordered overview |
| [Control Flow and Loop Transforms](#3.6.1) | `ConvertLoopsTransform`, `TryWithResourcesTransform`, `BreakTargetRelocation`, `DeclareVariablesTransform` |
| [Cast, Boxing, and Expression Simplification Transforms](#3.6.2) | `RemoveRedundantCastsTransform`, `RemoveImplicitBoxingTransform`, `SimplifyArithmeticExpressionsTransform`, `SimplifyAssignmentsTransform` |
| [Class Structure Transforms](#3.6.3) | `EliminateSyntheticAccessorsTransform`, `IntroduceInitializersTransform`, `EnumRewriterTransform`, `RewriteRecordClassesTransform` |
| [Java Source Output and Rendering](#3.7) | `JavaOutputVisitor`, `ITextOutput`, `DecompilerHelpers`, `AnsiTextOutput`, `InsertParenthesesVisitor`, `ConstantPoolPrinter` |

---

