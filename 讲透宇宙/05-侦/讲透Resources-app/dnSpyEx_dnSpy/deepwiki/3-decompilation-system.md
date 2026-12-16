<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 3 Decompilation System · fetched 2026-11-16 -->

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBTextOutputFormatter.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBTextOutputFormatter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/Commands.cs](Extensions/dnSpy.AsmEditor/Compiler/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MetadataReferenceFinder.cs](Extensions/dnSpy.AsmEditor/Compiler/MetadataReferenceFinder.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.MemberLookup.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.MemberLookup.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/PlatformHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/PlatformHelper.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/BodyCommandUtils.cs](Extensions/dnSpy.AsmEditor/MethodBody/BodyCommandUtils.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/MethodBodyCommands.cs](Extensions/dnSpy.AsmEditor/MethodBody/MethodBodyCommands.cs)
- [Extensions/dnSpy.AsmEditor/ViewHelpers/ISelectItems.cs](Extensions/dnSpy.AsmEditor/ViewHelpers/ISelectItems.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/CorDebugTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/CorDebugTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/TypeCache.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/TypeCache.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/TextEditor/DbgTextViewCodeLocationProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/TextEditor/DbgTextViewCodeLocationProviderImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/Extensions.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/Extensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpTypeFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpTypeFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/LanguageFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/LanguageFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicTypeFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicTypeFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeImpl.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/LanguageValueNodeFactory.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/LanguageValueNodeFactory.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ReturnValueColumnFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ReturnValueColumnFormatter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/TargetPlatform.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/TargetPlatform.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs](dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/CachedTextColorsCollection.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/CachedTextColorsCollection.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/FormatterOptions.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/FormatterOptions.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompiler.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompiler.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/ISourceVariable.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/ISourceVariable.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MetadataTextColorProvider.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MetadataTextColorProvider.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScope.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScope.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScopeBuilder.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScopeBuilder.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceLocal.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceLocal.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceParameter.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceParameter.cs)
- [dnSpy/dnSpy.Contracts.Logic/Utilities/NuGetPackageLocator.cs](dnSpy/dnSpy.Contracts.Logic/Utilities/NuGetPackageLocator.cs)
- [dnSpy/dnSpy.Decompiler/CSharp/CSharpFormatter.cs](dnSpy/dnSpy.Decompiler/CSharp/CSharpFormatter.cs)
- [dnSpy/dnSpy.Decompiler/DecompilerBase.cs](dnSpy/dnSpy.Decompiler/DecompilerBase.cs)
- [dnSpy/dnSpy.Decompiler/FormatterMethodInfo.cs](dnSpy/dnSpy.Decompiler/FormatterMethodInfo.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/DefaultProjectWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/DefaultProjectWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProgressListener.cs](dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProgressListener.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProjectWriterLogger.cs](dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProjectWriterLogger.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/MSBuildProjectCreator.cs](dnSpy/dnSpy.Decompiler/MSBuild/MSBuildProjectCreator.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs](dnSpy/dnSpy.Decompiler/MSBuild/Project.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectCreatorOptions.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectCreatorOptions.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectModuleOptions.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectModuleOptions.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectVersion.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectVersion.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectWriterBase.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectWriterBase.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ResXProjectFile.cs](dnSpy/dnSpy.Decompiler/MSBuild/ResXProjectFile.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs)
- [dnSpy/dnSpy.Decompiler/Properties/AssemblyInfo.cs](dnSpy/dnSpy.Decompiler/Properties/AssemblyInfo.cs)
- [dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.Designer.cs](dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.Designer.cs)
- [dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.resx](dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.resx)
- [dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs](dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs)
- [dnSpy/dnSpy.Decompiler/TargetFrameworkUtils.cs](dnSpy/dnSpy.Decompiler/TargetFrameworkUtils.cs)
- [dnSpy/dnSpy.Decompiler/TypeFormatterUtils.cs](dnSpy/dnSpy.Decompiler/TypeFormatterUtils.cs)
- [dnSpy/dnSpy.Decompiler/Utils/StateMachineHelpers.cs](dnSpy/dnSpy.Decompiler/Utils/StateMachineHelpers.cs)
- [dnSpy/dnSpy.Decompiler/VisualBasic/VisualBasicFormatter.cs](dnSpy/dnSpy.Decompiler/VisualBasic/VisualBasicFormatter.cs)
- [dnSpy/dnSpy/Decompiler/MethodDebugService.cs](dnSpy/dnSpy/Decompiler/MethodDebugService.cs)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectDlg.xaml](dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectDlg.xaml)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectVM.cs](dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectVM.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/DnlibReferenceDocumentViewerToolTipProvider.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/DnlibReferenceDocumentViewerToolTipProvider.cs)
- [dnSpy/dnSpy/Hex/Commands/LocalSettingsDlg.xaml](dnSpy/dnSpy/Hex/Commands/LocalSettingsDlg.xaml)
- [dnSpy/dnSpy/Images/DotNetImageService.cs](dnSpy/dnSpy/Images/DotNetImageService.cs)
- [dnSpy/dnSpy/Text/CachedColorsList.cs](dnSpy/dnSpy/Text/CachedColorsList.cs)
- [dnSpy/dnSpy/Text/OffsetAndCachedColors.cs](dnSpy/dnSpy/Text/OffsetAndCachedColors.cs)

</details>



The Decompilation System is the core component of dnSpy that translates compiled .NET assemblies back into human-readable source code. It supports multiple output languages and provides highly configurable decompilation options to produce clean, readable code that closely resembles the original source.

For information about the Assembly Editor which allows modifying decompiled code, see [Assembly Editor](#5).

## Overview

The decompilation system processes .NET assemblies, modules, types, methods, and other members to generate source code in languages including C#, Visual Basic, and IL (Intermediate Language). It employs sophisticated algorithms to transform low-level IL instructions into high-level language constructs like loops, switch statements, exception handling, and C#/VB language features like lambdas, async/await, and LINQ queries.

```mermaid
graph TD
    subgraph "Decompilation System"
        IDecompiler["IDecompiler<br>(IDecompiler.cs)"]
        DecompilerBase["DecompilerBase<br>(DecompilerBase.cs)"]
        Settings["DecompilerSettingsBase<br>(DecompilerSettingsBase.cs)"]
        
        IDecompiler --> DecompilerBase
        DecompilerBase --> CSharp["CSharpDecompiler"]
        DecompilerBase --> VB["VBDecompiler"]
        DecompilerBase --> IL["ILDecompiler"]
        DecompilerBase --> ILAst["ILAstDecompiler"]
        
        Settings --> CSharpVBSettings["CSharpVBDecompilerSettings"]
        Settings --> ILSettings["ILDecompilerSettings"]
        
        CSharpVBSettings --> CSharp
        CSharpVBSettings --> VB
        ILSettings --> IL
    end
    
    Input["dnlib.DotNet entities<br>(ModuleDef, TypeDef, etc)"] --> DecompilerBase
    DecompilerBase --> Output["IDecompilerOutput"]
```

Sources: [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:36-43](), [dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompiler.cs:34-45](), [dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerSettingsBase.cs:32-35]()

## Decompiler Architecture

Each language decompiler follows a common pattern but has language-specific optimizations. The core decompilers are built on the ILSpy decompilation engine, which is integrated into dnSpy.

```mermaid
graph TD
    subgraph "Decompilation Process [DecompilerBase.cs]"
        Input["Input (ModuleDef/TypeDef)"] --> Context["DecompilationContext"]
        Context --> Transform["Language Transforms"]
        Transform --> Formatter["Language Formatter<br>(CSharpFormatter / VisualBasicFormatter)"]
        Formatter --> Output["ITextColorWriter / IDecompilerOutput"]
    end
    
    subgraph "Code Entity Space"
        TypeDef["dnlib.DotNet.TypeDef"]
        MethodDef["dnlib.DotNet.MethodDef"]
    end

    Context -.-> TypeDef
    Context -.-> MethodDef
```

Sources: [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:54-63](), [dnSpy/dnSpy.Decompiler/CSharp/CSharpFormatter.cs:32-149](), [dnSpy/dnSpy.Decompiler/VisualBasic/VisualBasicFormatter.cs:32-146]()

### Key Components

The decompilation system consists of several key components that work together:

#### 1. Decompiler Interface
All decompilers implement the `IDecompiler` interface, providing a common API for the UI and other systems to request decompilation. The `DecompilerBase` abstract class provides common functionality like writing assembly headers, timestamps, and entry point information [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:36-130]().

#### 2. Language-Specific Decompilers
- **C# and VB.NET**: Use the ILSpy-based engine to reconstruct high-level code. For details, see [C# and VB.NET Decompilers](#3.1).
- **IL Disassembler**: Provides a low-level view of the Intermediate Language. For details, see [IL Disassembler](#3.2).

#### 3. Output Pipeline
The system uses `IDecompilerOutput` and `ITextColorWriter` to handle the generated text. This pipeline supports syntax highlighting by associating text segments with `BoxedTextColor` [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:92-103]().

## MSBuild Project Export

dnSpy can export entire assemblies into MSBuild-compatible projects (`.csproj`, `.vbproj`). This involves creating a `Project` object that manages files, resources, and references [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs:33-71]().

- **Solution Writing**: `SolutionWriter` generates `.sln` or `.slnx` files to group multiple exported projects [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs:29-63]().
- **SDK Style Projects**: `SdkProjectWriter` handles modern .NET (Core/5+) project formats, including framework monikers and SDK-style references [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs:31-91]().
- **Resource Handling**: Embedded resources are converted back to `.resx` files using `ResXResourceFileWriter` [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs:35-146]().

Sources: [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs:33-71](), [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs:29-63](), [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs:31-91](), [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs:35-146]()

## Debug Information Mapping

The decompiler generates mappings between the source code and the underlying IL offsets. This is managed by the `IMethodDebugService`, which allows the debugger to find the correct source line for a given instruction pointer [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:53-85]().

- **Source Statements**: `MethodSourceStatement` objects track the `TextSpan` in the decompiled output relative to the `MDToken` of the method [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:78-83]().
- **Position Lookup**: `FindByTextPosition` is used by the UI to resolve breakpoints and current execution points back to code entities [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:87-93]().

Sources: [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:53-93](), [dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs:32-45]()

## Child Pages
- [C# and VB.NET Decompilers](#3.1) — Detailed view of the ILSpy-based core and AST transformations.
- [IL Disassembler](#3.2) — High-level overview of the IL and BAML decompilation logic.

---

