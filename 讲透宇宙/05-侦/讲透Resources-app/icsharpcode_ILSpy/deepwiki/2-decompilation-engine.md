<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 2 Decompilation Engine · fetched 2026-11-16 -->

# Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs](ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/CallBuilder.cs](ICSharpCode.Decompiler/CSharp/CallBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs](ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs](ICSharpCode.Decompiler/CSharp/StatementBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs](ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs)
- [ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj](ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj)
- [ICSharpCode.Decompiler/IL/BlockBuilder.cs](ICSharpCode.Decompiler/IL/BlockBuilder.cs)
- [ICSharpCode.Decompiler/IL/ILReader.cs](ICSharpCode.Decompiler/IL/ILReader.cs)
- [ICSharpCode.Decompiler/IL/Instructions.cs](ICSharpCode.Decompiler/IL/Instructions.cs)
- [ICSharpCode.Decompiler/IL/Instructions.tt](ICSharpCode.Decompiler/IL/Instructions.tt)
- [ICSharpCode.Decompiler/IL/Instructions/Block.cs](ICSharpCode.Decompiler/IL/Instructions/Block.cs)
- [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs](ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs)
- [ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs](ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs](ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs](ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs](ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs](ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs)

</details>



The Decompilation Engine is the core component of ILSpy responsible for transforming .NET assemblies' IL (Intermediate Language) code into human-readable C# source code. This document provides a high-level overview of the architecture and inner workings of the decompilation pipeline, linking to child pages for each major stage.

## High-Level Architecture

The decompilation engine follows a multi-stage pipeline that progressively transforms IL bytecode into higher-level representations until it produces readable C# source code.

Title: Decompilation Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["IL Bytecode"]
        Output["C# Source Text"]
    end

    subgraph "Code Entity Space [ICSharpCode.Decompiler]"
        Input --> Reader["ILReader [IL/ILReader.cs]"]
        Reader --> ILAst["ILInstruction Tree [IL/Instructions.cs]"]
        ILAst --> ILTransforms["IILTransform Pipeline [CSharp/CSharpDecompiler.cs]"]
        
        ILTransforms --> StatBuilder["StatementBuilder [CSharp/StatementBuilder.cs]"]
        ILTransforms --> ExprBuilder["ExpressionBuilder [CSharp/ExpressionBuilder.cs]"]
        
        StatBuilder --> CSharpAst["SyntaxTree [CSharp/Syntax]"]
        ExprBuilder --> CSharpAst
        
        CSharpAst --> OutputVisitor["CSharpOutputVisitor [CSharp/OutputVisitor]"]
        OutputVisitor --> Output
    end

    Settings["DecompilerSettings [DecompilerSettings.cs]"] -.-> ILTransforms
    Settings -.-> ExprBuilder
    Settings -.-> OutputVisitor
```

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-108](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77](), [ICSharpCode.Decompiler/DecompilerSettings.cs:30-31]()

---

## 2.1. ILAst Generation

The decompilation pipeline begins when `ILReader` reads raw IL bytecodes from metadata and converts them into structured `ILInstruction` trees. During this phase, evaluation stack operations are converted into explicit variables (`ILVariable`), and control flow is grouped into `Block` and `BlockContainer` structures.

For details, see [ILAst Generation](#2.1).

Sources: [ICSharpCode.Decompiler/IL/ILReader.cs:46-168](), [ICSharpCode.Decompiler/IL/Instructions.cs:33-146]()

---

## 2.2. C# AST Generation

Once the ILAst has undergone optimization and simplification transforms, `StatementBuilder` and `ExpressionBuilder` translate the instructions into a C# Abstract Syntax Tree (AST). The `CallBuilder` assists in mapping method calls, constructor invocations, and argument lists to their C# equivalents, which are subsequently serialized by `CSharpOutputVisitor`.

For details, see [C# AST Generation](#2.2).

Sources: [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77](), [ICSharpCode.Decompiler/CSharp/CallBuilder.cs:40-210]()

---

## 2.3. Decompiler Settings

Configurable decompilation behavior is managed globally via `DecompilerSettings`. Settings control language versions, feature toggles (such as pattern matching or nullable annotations), and formatting preferences. These settings dynamically influence both the active transform pipeline and the ast builders.

For details, see [Decompiler Settings](#2.3).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:67](), [ICSharpCode.Decompiler/DecompilerSettings.cs:30-183]()

---

## 2.4. Semantic Resolution and Flow Analysis

Semantic resolution and data flow analysis underpin expression translation and type inference. Components such as `CSharpResolver`, `TypeInference`, and `OverloadResolution` ensure correct types and member references are bound, while flow analysis visitors compute definite assignment, reaching definitions, and data dependencies.

For details, see [Semantic Resolution and Flow Analysis](#2.4).

Sources: [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-114]()

---

## Key Code Entities

| Class | Role | Location |
|-------|------|----------|
| `CSharpDecompiler` | Main entry point for the C# decompilation engine and pipeline orchestrator. | [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62]() |
| `ILReader` | Converts metadata method bodies into `ILInstruction` trees. | [ICSharpCode.Decompiler/IL/ILReader.cs:46]() |
| `ExpressionBuilder` | Visitor that translates `ILInstruction` to C# `TranslatedExpression`. | [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76]() |
| `StatementBuilder` | Visitor that translates `ILInstruction` to C# `Statement`. | [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38]() |
| `CallBuilder` | Specialized logic for reconstructing C# method calls and constructor invocations. | [ICSharpCode.Decompiler/CSharp/CallBuilder.cs:40]() |
| `DecompilerSettings` | Configuration container controlling language features and output options. | [ICSharpCode.Decompiler/DecompilerSettings.cs:30]() |

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-70](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-50](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-91](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-55](), [ICSharpCode.Decompiler/CSharp/CallBuilder.cs:40-45](), [ICSharpCode.Decompiler/DecompilerSettings.cs:30-35]()

---

