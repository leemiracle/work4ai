<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 3 IL Transformation System · fetched 2026-11-16 -->

# IL Transformation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicAwait.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicAwait.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicTests.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/IntroduceUsingDeclarations.cs](ICSharpCode.Decompiler/CSharp/Transforms/IntroduceUsingDeclarations.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/TransformContext.cs](ICSharpCode.Decompiler/CSharp/Transforms/TransformContext.cs)
- [ICSharpCode.Decompiler/IL/Instructions/DynamicInstructions.cs](ICSharpCode.Decompiler/IL/Instructions/DynamicInstructions.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ExpressionTreeCast.cs](ICSharpCode.Decompiler/IL/Instructions/ExpressionTreeCast.cs)
- [ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs](ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs](ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs)
- [ILSpy/TextView/DebugStepHighlighter.cs](ILSpy/TextView/DebugStepHighlighter.cs)
- [ILSpy/TextView/NodeLookup.cs](ILSpy/TextView/NodeLookup.cs)

</details>



The IL Transformation System is a core component of ILSpy's decompilation pipeline, implemented in namespaces like `ICSharpCode.Decompiler.IL.Transforms` [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:33-36](). It processes low-level Intermediate Language (IL) represented as ILAst and applies optimizations, pattern matching, and structural simplifications before the C# AST generation phase.

For details on the preceding stage, see [ILAst Generation](#2.1). For details on the subsequent stage, see [C# AST Generation](#2.2).

## Architecture Overview

The transformation engine operates on an `ILFunction` [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:40]() by executing a sequence of `IILTransform` passes defined in `CSharpDecompiler.GetILTransforms()` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-171]().

Title: ILAstPipelineArchitecture
```mermaid
flowchart TD
    subgraph "IL AST Pipeline"
        IL["ILReader"] --> ILAST["Initial ILAst"]
        ILAST --> Transforms["CSharpDecompiler.GetILTransforms()"]
        Transforms --> EnhancedILAST["Refined ILAst"]
        EnhancedILAST --> ExprBuilder["ExpressionBuilder"]
        ExprBuilder --> StatBuilder["StatementBuilder"]
        StatBuilder --> CST["SyntaxTree"]
    end
    
    subgraph "Transform Categories"
        ControlFlow["ControlFlowTransformations"]
        Initializers["TransformCollectionAndObjectInitializers"]
        AsyncIter["AsyncAwaitDecompiler"]
        Variable["ILInlining"]
        Lambdas["TransformDisplayClassUsage"]
    end
    
    Transforms --> ControlFlow
    Transforms --> Initializers
    Transforms --> AsyncIter
    Transforms --> Variable
    Transforms --> Lambdas
```
Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-172](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-146](), [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:33-41]()

## Transform Categories and Subsystems

The transformation system is organized into five major categories, each managed by dedicated classes implementing `IILTransform` [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:38-41]().

Title: SubsystemToCodeEntityMapping
```mermaid
classDiagram
    class IILTransform {
        <<interface>>
        +Run(ILFunction function, ILTransformContext context)
    }
    class ILInlining {
        +Run(ILFunction function, ILTransformContext context)
    }
    class LoopDetection {
        +Run(ILFunction function, ILTransformContext context)
    }
    class AsyncAwaitDecompiler {
        +Run(ILFunction function, ILTransformContext context)
    }
    class TransformDisplayClassUsage {
        +Run(ILFunction function, ILTransformContext context)
    }
    
    IILTransform <|-- ILInlining
    IILTransform <|-- LoopDetection
    IILTransform <|-- AsyncAwaitDecompiler
    IILTransform <|-- TransformDisplayClassUsage
```
Sources: [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:35-41](), [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:43-54]()

### 3.1 Variable Handling
Variables are tracked and managed across their live ranges via passes such as `ILInlining`, `SplitVariables`, `AssignVariableNames`, `DeclareVariables`, `CopyPropagation`, and `RemoveDeadVariableInit` [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:43-54](). These passes eliminate redundant temporary evaluations and assign clear identifiers to local variables.

For details, see [Variable Handling](#3.1).

Sources: [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:43-54](), [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:81-85]()

### 3.2 Control Flow Transformations
Low-level branch instructions (`br`, `brtrue`, `brfalse`) are analyzed and restructured into high-level control constructs using `LoopDetection`, `ConditionDetection`, `SwitchDetection`, `SwitchOnStringTransform`, `HighLevelLoopTransform`, `ReduceNestingTransform`, `ExitPoints`, and `DetectPinnedRegions` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:112-132]().

For details, see [Control Flow Transformations](#3.2).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:112-132]()

### 3.3 Collection and Object Initializers
Compilers translate modern C# object, collection, and array initializers into sequences of method invocations and field assignments. Transforms like `TransformCollectionAndObjectInitializers` and `TransformArrayInitializers` detect these patterns, recovering initializers, compound assignments, lock/using blocks, and operator replacements [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:153-154]().

For details, see [Collection and Object Initializers](#3.3).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:153-154]()

### 3.4 Async and Iterator Support
Asynchronous methods and iterators are compiled into complex state machines. The `AsyncAwaitDecompiler` and `YieldReturnDecompiler`, aided by `AwaitInCatch/FinallyTransform`, `StateRangeAnalysis`, and `SymbolicExecution`, reconstruct state machine flow back into linear C# control structures featuring `await` and `yield return` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:100-101]().

For details, see [Async and Iterator Support](#3.4).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:100-101]()

### 3.5 Lambdas, Closures and High-Level C# Features
Closures, anonymous methods, lambdas, and local functions are normalized by transforms including `DelegateConstruction`, `TransformDisplayClassUsage`, `LocalFunctionDecompiler`, and `TransformExpressionTrees` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:135-150](). Dynamic call sites are resolved via `DynamicCallSiteTransform` [ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs:30-34]().

For details, see [Lambdas, Closures and High-Level C# Features](#3.5).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:135-150](), [ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs:30-34]()

## Transform Context and Settings
Each transform execution receives an `ILTransformContext` instance [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:40-41](), supplying compilation settings (`DecompilerSettings`) [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:51](), debugging info (`IDebugInfoProvider`) [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:50](), and type system context (`IDecompilerTypeSystem`) [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:49]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:33-76]()

---

