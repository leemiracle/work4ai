<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Output/CSharpAmbienceTests.cs](ICSharpCode.Decompiler.Tests/Output/CSharpAmbienceTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/WellKnownConstants.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/WellKnownConstants.cs)
- [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs](ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/CallBuilder.cs](ICSharpCode.Decompiler/CSharp/CallBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs](ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpAmbience.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpAmbience.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs](ICSharpCode.Decompiler/CSharp/StatementBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/DepthFirstAstVisitor.cs](ICSharpCode.Decompiler/CSharp/Syntax/DepthFirstAstVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs)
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
- [ICSharpCode.Decompiler/Output/IAmbience.cs](ICSharpCode.Decompiler/Output/IAmbience.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs](ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeDragReorderTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeDragReorderTests.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeFileDropTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeFileDropTests.cs)
- [ILSpy.Tests/Editor/HoverOnlyReferenceTests.cs](ILSpy.Tests/Editor/HoverOnlyReferenceTests.cs)
- [ILSpy/AssemblyTree/AssemblyListPane.axaml](ILSpy/AssemblyTree/AssemblyListPane.axaml)
- [ILSpy/AssemblyTree/AssemblyListPane.axaml.cs](ILSpy/AssemblyTree/AssemblyListPane.axaml.cs)
- [ILSpy/AssemblyTree/AssemblyRowDropHandler.cs](ILSpy/AssemblyTree/AssemblyRowDropHandler.cs)
- [ILSpy/AssemblyTree/AssemblyTreeModel.cs](ILSpy/AssemblyTree/AssemblyTreeModel.cs)
- [ILSpy/Commands/DecompileInNewViewCommand.cs](ILSpy/Commands/DecompileInNewViewCommand.cs)
- [ILSpy/ContextMenuEntry.cs](ILSpy/ContextMenuEntry.cs)
- [ILSpy/Controls/TreeView/AvaloniaDragDrop.cs](ILSpy/Controls/TreeView/AvaloniaDragDrop.cs)
- [ILSpy/Docking/DockWorkspace.cs](ILSpy/Docking/DockWorkspace.cs)
- [ILSpy/ExtensionMethods.cs](ILSpy/ExtensionMethods.cs)
- [ILSpy/Languages/CSharpILMixedLanguage.cs](ILSpy/Languages/CSharpILMixedLanguage.cs)
- [ILSpy/TextView/AvaloniaEditTextOutput.cs](ILSpy/TextView/AvaloniaEditTextOutput.cs)
- [ILSpy/TextView/DecompilerTabPageModel.cs](ILSpy/TextView/DecompilerTabPageModel.cs)
- [ILSpy/TextView/DecompilerTextView.axaml.cs](ILSpy/TextView/DecompilerTextView.axaml.cs)
- [ILSpy/TextView/ISmartTextOutput.cs](ILSpy/TextView/ISmartTextOutput.cs)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and core domain concepts encountered throughout the ILSpy codebase and its underlying `ICSharpCode.Decompiler` and `ICSharpCode.ILSpyX` libraries. It serves as a technical reference for navigating classes, methods, and architecture patterns.

## Core Decompiler Concepts

### ILAst (IL Abstract Syntax Tree)
The intermediate representation used by the decompiler engine. It is a tree of `ILInstruction` objects [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-54](). Unlike raw stack-based IL, ILAst is expression-based and explicitly represents control flow blocks and structured containers.
*   **Implementation:** `ILInstruction` is the root class for all nodes in the ILAst hierarchy [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-54]().
*   **Data Flow:** Raw IL bytecodes are read by `ILReader` [ICSharpCode.Decompiler/IL/ILReader.cs:46-168]() into an initial ILAst structure, which is subsequently optimized and simplified by a pipeline of `IILTransform` passes [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-163]().

### ILVariable
Represents a variable within an ILAst function. This may correspond to a local variable defined in the original metadata, a method parameter, or an anonymous "stack variable" synthesized during the translation from raw IL evaluation stack operations.
*   **Key Property:** `StackType` determines the primitive type category handled by the variable (`I4`, `Ref`, `O`, etc.) [ICSharpCode.Decompiler/IL/ILVariable.cs:1-50]().
*   **Management:** Variables are analyzed, split, and named by optimization transforms such as `AssignVariableNames` [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:1-50]() and `SplitVariables` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:95-95]().

### Block and BlockContainer
The primary structures representing control flow and scoping in ILAst.
*   **Block:** A linear sequence of `ILInstruction` nodes that executes unconditionally from start to finish [ICSharpCode.Decompiler/IL/Instructions/Block.cs:34-45]().
*   **BlockContainer:** A container holding multiple `Block` instances, defining variable scopes and control flow entry points [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs:31-50]().

### Decompilation Pipeline
The sequential transformation pipeline that ingests raw assembly metadata and emits high-level C# source code.

**Pipeline Overview**
```mermaid
graph TD
    A["Metadata (MetadataFile/PEFile)"] --> B["ILReader"]
    B --> C["Initial ILAst"]
    C --> D["IL Transforms (IILTransform)"]
    D --> E["Refined ILAst"]
    E --> F["StatementBuilder / ExpressionBuilder"]
    F --> G["C# AST (SyntaxTree)"]
    G --> H["CSharpOutputVisitor"]
    H --> I["C# Source Code"]
```
Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-163](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:75-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77]()

## Code Entity Space Mapping

The following diagram maps high-level system concepts to the specific classes and files implementing them.

**System Concept to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Layer (ICSharpCode.Decompiler)"
        "ILAst Generation" --> ILReader["ILReader.cs"]
        "IL Refinement" --> IILTransform["IILTransform (Interface)"]
        "C# Generation" --> ExprBuilder["ExpressionBuilder.cs"]
        "C# Generation" --> StmtBuilder["StatementBuilder.cs"]
        "C# AST Construction" --> TypeSystemAstBuilder["TypeSystemAstBuilder.cs"]
    end

    subgraph "Metadata Layer"
        "Assembly Loading" --> UniversalAssemblyResolver["UniversalAssemblyResolver.cs"]
        "Type System" --> DecompilerTypeSystem["DecompilerTypeSystem.cs"]
        "Metadata Storage" --> MetadataFile["MetadataFile.cs"]
    end

    subgraph "UI/Frontends (ILSpy)"
        "Main Workspace" --> DockWorkspace["DockWorkspace.cs"]
        "Tree Management" --> AssemblyTreeModel["AssemblyTreeModel.cs"]
        "Avalonia UI" --> DecompilerTextView["DecompilerTextView.axaml.cs"]
    end
```
Sources: [ICSharpCode.Decompiler/IL/ILReader.cs:46-47](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:75-76](), [ILSpy/Docking/DockWorkspace.cs:58-70](), [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-150]()

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BAML** | Binary XAML used in WPF resources, decompiled back to XAML text. | `ICSharpCode.BamlDecompiler` project |
| **Display Class** | Compiler-generated closure class holding captured local variables for lambdas or local functions. | [ICSharpCode.Decompiler/CSharp/Transforms/LocalFunctionDecompiler.cs:1-50]() |
| **Inlining** | The optimization pass collapsing `stloc` and `ldloc` instruction pairs into single inline expressions. | [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:1-100]() |
| **Lifting** | Handling of `Nullable<T>` operations (e.g., lifted operators and nullability checks). | [ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs:111-114]() |
| **MetadataFile** | Low-level representation of a PE/COFF file and its metadata tables. | [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:1-50]() |
| **R2R** | ReadyToRun; precompiled native image format supported in .NET Core. | `ILSpy.ReadyToRun` project |
| **SROA** | Scalar Replacement of Aggregates; optimization splitting composite structures into scalar variables. | [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:81-81]() |
| **Sequence Point** | Mapping between IL offsets and source code lines for debugger integration. | [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:1-50]() |
| **StackType** | An enumeration representing primitive data types as they exist on the IL evaluation stack. | [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-50]() |
| **TranslatedExpression** | A wrapper structure containing a C# `Expression` and its accompanying `ResolveResult`. | [ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs:1-50]() |
| **DecompilerSettings** | Configurable settings object controlling code generation style, limits, and feature toggles. | [ICSharpCode.Decompiler/DecompilerSettings.cs:30-175]() |
| **Ambience** | Formatting provider interface used to render type names, signatures, and members as strings. | [ICSharpCode.Decompiler/Output/IAmbience.cs:1-50]() |
| **ConversionFlags** | Flags passed during type and signature rendering controlling output verbosity. | [ICSharpCode.Decompiler/Output/IAmbience.cs:30-60]() |
| **ILSpyX** | Core platform-agnostic library containing shared assembly tree models and navigation logic. | `ICSharpCode.ILSpyX` project |
| **MEF** | Managed Extensibility Framework used for plugin discovery, commands, and options pages. | [ILSpy/Docking/DockWorkspace.cs:23-23]() |

## Domain Concepts

### Assembly Resolution
The process of locating and loading dependency assemblies required by the type system. ILSpy implements a unified resolver capable of handling various .NET frameworks and runtimes.
*   **Key Class:** `UniversalAssemblyResolver` [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:1-50]().
*   **Helper:** `DotNetCorePathFinder` locates shared runtimes and targeting packs for .NET Core and .NET 5+ applications [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:1-50]().

### UI Architecture
The modern ILSpy UI is built using Avalonia and a docking framework to support cross-platform functionality.
*   **Docking:** `DockWorkspace` manages the layout of document tabs and tool panes [ILSpy/Docking/DockWorkspace.cs:58-122]().
*   **Tree Navigation:** `AssemblyTreeModel` maintains the assembly tree structure and active selection state [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-125]().
*   **History:** `NavigationHistory` tracks user movement across types and members to support Back/Forward navigation [ILSpy/Docking/DockWorkspace.cs:74-115]().

### Language Support
ILSpy supports multiple output languages for viewing assembly contents, including C#, IL Disassembly, and ILAst inspection.
*   **C#:** Implemented via `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:55-86]().
*   **IL Disassembly:** Implemented via `ILLanguage` using `ReflectionDisassembler` [ILSpy/Languages/ILLanguage.cs:1-50]().
*   **ILAst View:** A diagnostic language view implemented in `ILAstLanguage` [ILSpy/Languages/ILAstLanguage.cs:1-50]().

**UI to Code Mapping**
```mermaid
graph TD
    subgraph "ILSpy UI Components"
        TreeView["Assembly Tree View"] -- "Bound to" --> TreeModel["AssemblyTreeModel.cs"]
        MainContent["Code Display Area"] -- "Managed by" --> DockWS["DockWorkspace.cs"]
        LanguageDropdown["Language Selector"] -- "Queries" --> LangService["LanguageService.cs"]
    end
    
    subgraph "Tree Node Entities"
        TreeModel -- "Contains" --> AssemblyNode["AssemblyTreeNode.cs"]
        AssemblyNode -- "Contains" --> TypeNode["TypeTreeNode.cs"]
        TypeNode -- "Contains" --> MethodNode["MethodTreeNode.cs"]
    end
```
Sources: [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-93](), [ILSpy/Docking/DockWorkspace.cs:58-85]()

## Testing Infrastructure
The test suite utilizes specialized runners to validate decompilation correctness and roundtrip integrity.
*   **PrettyTestRunner:** Compares decompiled output against expected golden source files [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-52]().
*   **CorrectnessTestRunner:** Compiles code, decompiles it, recompiles the resulting C#, and executes it to guarantee runtime behavior preservation [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:1-50]().
*   **Tester:** A helper utility providing multi-compiler toolset support (Roslyn and reference assembly environments) for test projects [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-169]().

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Correctness Test Pipeline"
        Source["Original C#"] --> Comp["Compiler (Roslyn/Tester)"]
        Comp --> DLL["Assembly (.dll)"]
        DLL --> Decomp["CSharpDecompiler"]
        Decomp --> NewSource["Decompiled C#"]
        NewSource --> ReComp["Compiler (Roslyn/Tester)"]
        ReComp --> NewDLL["Recompiled Assembly"]
        NewDLL --> Exec["Execute & Compare Output"]
    end
```
Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-163](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-169]()

Sources: [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-54](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-168](), [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:81-163](), [ICSharpCode.Decompiler/IL/ILVariable.cs:1-50](), [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:1-50](), [ICSharpCode.Decompiler/IL/Instructions/Block.cs:34-45](), [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs:31-50](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:75-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77](), [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:1-50](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:1-50](), [ILSpy/Docking/DockWorkspace.cs:23-122](), [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-125](), [ILSpy/Languages/CSharpLanguage.cs:55-86](), [ILSpy/Languages/ILLanguage.cs:1-50](), [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-52](), [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:1-50](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-169]()