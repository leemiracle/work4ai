<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 6 Language Support · fetched 2026-11-16 -->

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs](ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs)
- [ICSharpCode.Decompiler/Disassembler/ILParser.cs](ICSharpCode.Decompiler/Disassembler/ILParser.cs)
- [ICSharpCode.Decompiler/Disassembler/ILStructure.cs](ICSharpCode.Decompiler/Disassembler/ILStructure.cs)
- [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs](ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs)
- [ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs](ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs)
- [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs](ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs)
- [ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs](ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs)
- [ICSharpCode.Decompiler/SRMExtensions.cs](ICSharpCode.Decompiler/SRMExtensions.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs](ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs)
- [ILSpy/DecompilationOptions.cs](ILSpy/DecompilationOptions.cs)
- [ILSpy/ILSpy.csproj](ILSpy/ILSpy.csproj)
- [ILSpy/Languages/CSharpLanguage.cs](ILSpy/Languages/CSharpLanguage.cs)
- [ILSpy/Languages/ILLanguage.cs](ILSpy/Languages/ILLanguage.cs)
- [ILSpy/Languages/Language.cs](ILSpy/Languages/Language.cs)

</details>



This page provides an overview of the language plugin system and available language implementations in ILSpy, linking to child pages for detailed technical deep-dives into C#, IL disassembly, ReadyToRun, and BAML support.

## Overview of Language Support

ILSpy supports decompiling .NET assemblies into different programming languages and text representations, with C# acting as the primary high-level target. Each language implementation translates IL code, metadata, and type system entities into source code or disassembly in the target language. The architecture is built around an extensible language plugin system that allows new languages to be registered at runtime.

The subsystem bridges the "Natural Language Space" (such as C# source code, IL text, or native disassemblies) to the "Code Entity Space" via the `Language` abstract base class [ILSpy/Languages/Language.cs:43-44]() and its concrete implementations like `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:55-56]() and `ILLanguage` [ILSpy/Languages/ILLanguage.cs:43-44]().

**Language Mapping Overview**
| Language | Implementation Class | Primary Responsibility |
| :--- | :--- | :--- |
| **C#** | `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:55-56]() | High-level decompilation into C# syntax trees and project generation. |
| **IL** | `ILLanguage` [ILSpy/Languages/ILLanguage.cs:43-44]() | Low-level Common Intermediate Language disassembly. |
| **R2R** | `ReadyToRunLanguage` [ILSpy.ReadyToRun/ReadyToRunLanguage.cs]() | Disassembly of ahead-of-time compiled native code. |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        CS_Text["C# Source Code"]
        IL_Text["IL Disassembly"]
        R2R_Text["Native/R2R Disassembly"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        Base["Language (Abstract Base)"]
        CS_Impl["CSharpLanguage"]
        IL_Impl["ILLanguage"]
        R2R_Impl["ReadyToRunLanguage"]
        
        Base -- "Inherits" --> CS_Impl
        Base -- "Inherits" --> IL_Impl
        Base -- "Inherits" --> R2R_Impl
    end

    CS_Impl -- "Produces" --> CS_Text
    IL_Impl -- "Produces" --> IL_Text
    R2R_Impl -- "Produces" --> R2R_Text

    subgraph "CoreServices" ["Core Services"]
        TS["DecompilerTypeSystem"]
        MF["MetadataFile"]
        PE["PEFile"]
    end

    CS_Impl -- "Uses" --> TS
    IL_Impl -- "Uses" --> MF
    R2R_Impl -- "Uses" --> PE
```
Sources: [ILSpy/Languages/Language.cs:43-44](), [ILSpy/Languages/CSharpLanguage.cs:55-56](), [ILSpy/Languages/ILLanguage.cs:43-44]()

## Language Base Class

The `Language` abstract class [ILSpy/Languages/Language.cs:43-44]() defines the core contract for all output languages in ILSpy. It extends the cross-platform `ILanguage` interface from `ICSharpCode.ILSpyX` [ILSpy/Languages/Language.cs:43-43]().

Key members exposed by `Language`:
- `Name`: Gets the display name of the language (e.g., `"C#"`, `"IL"`) [ILSpy/Languages/Language.cs:45-45]().
- `FileExtension`: Supplies the file extension used when saving single files (e.g., `".cs"`, `".il"`) [ILSpy/Languages/Language.cs:47-47]().
- `ProjectFileExtension`: Defines the project file extension (e.g., `".csproj"`) for multi-file project export [ILSpy/Languages/Language.cs:56-56]().
- `GetEntityName`: Provides metadata-only name resolution used as a pre-filter by search strategies [ILSpy/Languages/Language.cs:101-101]().
- `DecompileMethod`: Serves as the entry point for method-level decompilation [ILSpy/Languages/Language.cs:135-135]().

Sources: [ILSpy/Languages/Language.cs:43-135]()

## Built-In Language Implementations

### C# Language Support
The `CSharpLanguage` class [ILSpy/Languages/CSharpLanguage.cs:55-56]() drives the C# decompilation pipeline. It leverages `CSharpDecompiler` to transform IL instructions into a C# syntax tree, supporting syntax specifications ranging from C# 1.0 to C# 15.0 [ILSpy/Languages/CSharpLanguage.cs:67-86](). It also supports whole-project exports using `WholeProjectDecompiler` [ILSpy/Languages/CSharpLanguage.cs:61-61]().

For details, see [C# Language Support](#6.1).

### IL Disassembly and BAML Support
The `ILLanguage` class [ILSpy/Languages/ILLanguage.cs:43-44]() implements IL disassembly using `ReflectionDisassembler` [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:39-40]() and `MethodBodyDisassembler` [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:36-37](). It reconstructs control structures such as exception handlers and loops via `ILStructure` [ICSharpCode.Decompiler/Disassembler/ILStructure.cs:59-60](). WPF BAML resources are handled via dedicated XAML decompiler components.

For details, see [IL Disassembly and BAML Support](#6.3).

### ReadyToRun Support
The `ReadyToRunLanguage` plugin exposes ahead-of-time compiled native functions inside ReadyToRun assemblies by integrating with `ILCompiler.Reflection.ReadyToRun` structures and disassembling native payloads.

For details, see [ReadyToRun Support](#6.2).

## Decompilation Pipeline Integration

When a user selects an assembly node in the UI, the application invokes the active `Language` implementation to stream output into an `ITextOutput` buffer rendered by `DecompilerTextView`.

```mermaid
sequenceDiagram
    participant UI as AssemblyTreeNode
    participant TV as DecompilerTextView
    participant Lang as CSharpLanguage
    participant Engine as CSharpDecompiler
    participant Out as AvaloniaEditTextOutput

    UI->>TV: Select Member Entity
    TV->>Lang: DecompileMethod(method, Out, options)
    Lang->>Engine: Run Decompiler Pipeline
    Engine->>Out: Write C# AST Tokens
    Out-->>TV: Render Highlighted Source Text
```
Sources: [ILSpy/Languages/CSharpLanguage.cs:55-57](), [ILSpy/Languages/Language.cs:135-137](), [ILSpy/Languages/ILLanguage.cs:135-140]()

## Language Extensibility

ILSpy discovers available language plugins via Managed Extensibility Framework (MEF) parts marked with the `[Export(typeof(Language))]` attribute [ILSpy/Languages/Language.cs:43-44](), [ILSpy/Languages/CSharpLanguage.cs:53-53]().

```mermaid
graph TD
    subgraph "MEFContainer" ["MEF Composition Container"]
        Catalog["AssemblyCatalog"]
        Host["CompositionHost"]
        Catalog -- "Discovers" --> Host
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        CS_Exp["CSharpLanguage"]
        IL_Exp["ILLanguage"]
        R2R_Exp["ReadyToRunLanguage"]
        
        CS_Exp -- "Export" --> Host
        IL_Exp -- "Export" --> Host
        R2R_Exp -- "Export" --> Host
    end

    Host -- "Imports" --> UI["ILSpy MainWindow / Workspace"]
```
Sources: [ILSpy/Languages/CSharpLanguage.cs:53-56](), [ILSpy/Languages/ILLanguage.cs:41-44]()

---

