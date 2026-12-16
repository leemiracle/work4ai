<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/fsharp · page 5 Visual Studio Integration · fetched 2026-11-17 -->

# Visual Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FSharpBuild.Directory.Build.props](FSharpBuild.Directory.Build.props)
- [buildtools/fslex/fslex.fsproj](buildtools/fslex/fslex.fsproj)
- [buildtools/fsyacc/fsyacc.fsproj](buildtools/fsyacc/fsyacc.fsproj)
- [tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj](tests/FSharp.Compiler.Service.Tests/FSharp.Compiler.Service.Tests.fsproj)
- [tests/FSharp.Core.UnitTests/FSharp.Core.UnitTests.fsproj](tests/FSharp.Core.UnitTests/FSharp.Core.UnitTests.fsproj)
- [vsintegration/src/FSharp.Editor/Common/Error.fs](vsintegration/src/FSharp.Editor/Common/Error.fs)
- [vsintegration/src/FSharp.Editor/Common/Vs.fs](vsintegration/src/FSharp.Editor/Common/Vs.fs)
- [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj](vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj)
- [vsintegration/src/FSharp.Editor/FSharp.Editor.resx](vsintegration/src/FSharp.Editor/FSharp.Editor.resx)
- [vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs](vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs)
- [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs](vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs)
- [vsintegration/src/FSharp.Editor/Options/EditorOptions.fs](vsintegration/src/FSharp.Editor/Options/EditorOptions.fs)
- [vsintegration/src/FSharp.LanguageService.Base/FSharp.LanguageService.Base.csproj](vsintegration/src/FSharp.LanguageService.Base/FSharp.LanguageService.Base.csproj)
- [vsintegration/src/FSharp.LanguageService/BackgroundRequests.fs](vsintegration/src/FSharp.LanguageService/BackgroundRequests.fs)
- [vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj](vsintegration/src/FSharp.LanguageService/FSharp.LanguageService.fsproj)
- [vsintegration/src/FSharp.LanguageService/FSharpSource.fs](vsintegration/src/FSharp.LanguageService/FSharpSource.fs)
- [vsintegration/src/FSharp.LanguageService/IProjectSite.fs](vsintegration/src/FSharp.LanguageService/IProjectSite.fs)
- [vsintegration/src/FSharp.LanguageService/LanguageServiceConstants.fs](vsintegration/src/FSharp.LanguageService/LanguageServiceConstants.fs)
- [vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs](vsintegration/src/FSharp.LanguageService/ProjectSitesAndFiles.fs)
- [vsintegration/src/FSharp.UIResources/Strings.Designer.cs](vsintegration/src/FSharp.UIResources/Strings.Designer.cs)
- [vsintegration/src/FSharp.UIResources/Strings.resx](vsintegration/src/FSharp.UIResources/Strings.resx)
- [vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj](vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj)
- [vsintegration/tests/MockTypeProviders/DummyProviderForLanguageServiceTesting/DummyProviderForLanguageServiceTesting.fsproj](vsintegration/tests/MockTypeProviders/DummyProviderForLanguageServiceTesting/DummyProviderForLanguageServiceTesting.fsproj)
- [vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs](vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs)
- [vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj](vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj)
- [vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj](vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj)

</details>



This document provides a technical overview of the F# Visual Studio integration architecture. It covers the main components responsible for providing F# language features in Visual Studio, their relationships, and how they interact with Visual Studio's extensibility system. For information about specific editor features, see [F# Editor Features](#5.1).

## Architecture Overview

The F# Visual Studio integration consists of several interconnected components that collectively provide an F# development environment within Visual Studio. The architecture follows Visual Studio's extensibility model for language services.

```mermaid
graph TB
    subgraph "Visual Studio"
        VS["Host Environment"]
    end
    
    subgraph "F# Integration Components"
        FSharpPackage["FSharpPackage"]
        FSharpLanguageService["FSharpLanguageService"]
        EditorOptions["EditorOptions"]
        FSharpWorkspaceService["IFSharpWorkspaceService"]
        FSharpProjectOptionsManager["FSharpProjectOptionsManager"]
        FSharpChecker["FSharpChecker"]
        MetadataAsSource["FSharpMetadataAsSourceService"]
    end
    
    subgraph "Editor Features"
        Classification["Classification Service"]
        Completion["Completion Provider"]
        QuickInfo["QuickInfo Provider"]
        Navigation["Navigation Services"]
        CodeFixes["Code Fixes"]
        Formatting["Formatting Services"]
        TaskList["Task List Service"]
        StructureGuide["Block Structure Service"]
        Debugging["Debugging Services"]
    end
    
    VS --> FSharpPackage
    FSharpPackage --> FSharpLanguageService
    FSharpLanguageService --> FSharpWorkspaceService
    FSharpWorkspaceService --> FSharpChecker
    FSharpWorkspaceService --> FSharpProjectOptionsManager
    FSharpWorkspaceService --> MetadataAsSource
    FSharpLanguageService --> EditorOptions
    
    FSharpLanguageService --> Classification
    FSharpLanguageService --> Completion
    FSharpLanguageService --> QuickInfo
    FSharpLanguageService --> Navigation
    FSharpLanguageService --> CodeFixes
    FSharpLanguageService --> Formatting
    FSharpLanguageService --> TaskList
    FSharpLanguageService --> StructureGuide
    FSharpLanguageService --> Debugging
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:270-333](), [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:66-155]()

## Primary Components

### FSharpPackage

`FSharpPackage` serves as the main entry point for F# integration with Visual Studio. This class inherits from `AbstractPackage<FSharpPackage, FSharpLanguageService>` and is decorated with Visual Studio-specific attributes that register:

- File extensions (.fs, .fsi, .fsscript, .fsx, .ml, .mli)
- Editor factories
- Language service capabilities
- Option pages
- Tool windows (including F# Interactive)

The package is responsible for initializing components, connecting to Visual Studio services, and handling solution events.

```mermaid
classDiagram
    class FSharpPackage {
        -vfsiToolWindow: FsiToolWindow
        -solutionEventsOpt: Option~FSharpSolutionEvents~
        +InitializeAsync(cancellationToken, progress): Task
        +CreateLanguageService(): FSharpLanguageService
        +CreateEditorFactories(): IVsEditorFactory seq
        +RegisterMiscellaneousFilesWorkspaceInformation(miscFilesWorkspace)
    }
    class AbstractPackage {
        +RoslynLanguageName: string
        +CreateLanguageService()
        +CreateEditorFactories()
    }
    AbstractPackage <|-- FSharpPackage
    FSharpPackage --> FSharpLanguageService : creates
    FSharpPackage --> "FSharpEditorFactory" : creates
    FSharpPackage --> "FsharpWorkspaceProjectContextFactory" : uses
    FSharpPackage --> "SingleFileWorkspaceMap" : creates
    FSharpPackage --> "LegacyProjectWorkspaceMap" : creates
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:271-426]()

### FSharpLanguageService

`FSharpLanguageService` implements the core language functionality, acting as a bridge between Visual Studio and the F# compiler. It extends `AbstractLanguageService<FSharpPackage, FSharpLanguageService>` and handles initialization of features such as:

- Syntax highlighting
- Code completion
- Navigation
- Code fixes
- Tooltips
- Outlining

```csharp
[Guid(FSharpConstants.languageServiceGuidString)]
internal class FSharpLanguageService : AbstractLanguageService<FSharpPackage, FSharpLanguageService>
{
    // Provides language functionality
}
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:428-470]()

### FSharpWorkspaceService

`FSharpWorkspaceService` is a crucial component responsible for creating and providing access to:

1. The F# compiler instance (`FSharpChecker`)
2. Project options management (`FSharpProjectOptionsManager`)
3. Metadata access services

A factory pattern ensures there is only one instance of the F# checker shared across the service to maintain performance.

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:50-236]()

### FSharpChecker

`FSharpChecker` is the core language service from the F# compiler that provides:

- Parsing
- Type checking
- Error reporting
- Symbol information
- Code completions

The checker is configured with various options based on editor settings, such as:

- Parallel reference resolution
- Live buffer usage
- Cross-project references
- Type checking optimizations

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:110-216]()

## Configuration and Options

The F# editor provides extensive configuration options through the `EditorOptions` class. These settings affect the behavior of the language service and editor features.

```mermaid
graph TB
    EditorOptions["EditorOptions"]
    IntelliSense["IntelliSenseOptions"]
    QuickInfo["QuickInfoOptions"]
    CodeFixes["CodeFixesOptions"]
    Performance["LanguageServicePerformanceOptions"]
    Advanced["AdvancedOptions"]
    Formatting["FormattingOptions"]
    
    EditorOptions --> IntelliSense
    EditorOptions --> QuickInfo
    EditorOptions --> CodeFixes
    EditorOptions --> Performance
    EditorOptions --> Advanced
    EditorOptions --> Formatting
    
    subgraph "IntelliSense Settings"
        ShowAfterChar["ShowAfterCharIsTyped"]
        ShowAfterDelete["ShowAfterCharIsDeleted"]
        UnopenedSymbols["IncludeSymbolsFromUnopenedNamespacesOrModules"]
        EnterKey["EnterKeySetting"]
        GenerateMethod["GenerateBodyForOverriddenMethod"]
    end
    
    subgraph "Performance Settings"
        CrossProject["EnableInMemoryCrossProjectReferences"]
        ParallelRef["EnableParallelReferenceResolution"]
        FastFind["EnableFastFindReferencesAndRename"]
        PartialCheck["EnablePartialTypeChecking"]
        LiveBuffers["IsUseLiveBuffersEnabled"]
    end
    
    IntelliSense --> ShowAfterChar
    IntelliSense --> ShowAfterDelete
    IntelliSense --> UnopenedSymbols
    IntelliSense --> EnterKey
    IntelliSense --> GenerateMethod
    
    Performance --> CrossProject
    Performance --> ParallelRef
    Performance --> FastFind
    Performance --> PartialCheck
    Advanced --> LiveBuffers
```

Sources: [vsintegration/src/FSharp.Editor/Options/EditorOptions.fs:14-282]()

### Option Pages

F# options are presented to users through Visual Studio option pages, which are registered through attributes on the `FSharpPackage` class:

```csharp
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.IntelliSenseOptionPage>, "F#", null, "IntelliSense", "6008", "IntelliSensePageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.QuickInfoOptionPage>, "F#", null, "QuickInfo", "6009", "QuickInfoPageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.CodeFixesOptionPage>, "F#", null, "Code Fixes", "6010", "CodeFixesPageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.LanguageServicePerformanceOptionPage>, "F#", null, "Performance", "6011", "PerformancePageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.AdvancedSettingsOptionPage>, "F#", null, "Advanced", "6012", "AdvancedPageKeywords")]
[ProvideLanguageEditorOptionPage(typeof<OptionsUI.FormattingOptionPage>, "F#", null, "Formatting", "6014", "FormattingPageKeywords")]
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:286-296]()

## Editor Features

The F# editor provides a comprehensive set of features for editing F# code in Visual Studio. These features are implemented as components in the `FSharp.Editor` project.

### Classification and Syntax Highlighting

F# provides custom syntax highlighting through the `ClassificationService` and related definitions. This includes special colorization for:

- F# functions
- Mutable variables and reference cells
- Printf format strings
- Disposable types and values
- Properties

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:66-68](), [vsintegration/src/FSharp.Editor/FSharp.Editor.resx:141-274]()

### IntelliSense and Completion

Code completion is provided by a set of providers:

- `CompletionProvider` - Standard code completion
- `HashDirectiveCompletionProvider` - Completion for #directives
- `SignatureHelp` - Method parameter information

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:80-85]()

### Navigation

Navigation features enable moving through code:

- `GoToDefinitionService` - Navigate to symbol definitions
- `NavigableSymbolsService` - Provide navigable symbols
- `NavigationBarItemService` - Show navigation bar
- `NavigateToSearchService` - Search for symbols
- `FindUsagesService` - Find all references

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:88-94]()

### Code Fixes and Refactoring

F# provides numerous code fixes and refactorings through implementers of `IFSharpCodeFix`:

- Add missing elements (parameters, keywords, etc.)
- Change type annotations
- Convert expressions (C# to F# syntax)
- Simplify code
- Remove unused declarations

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:106-147]()

### Diagnostics

Custom diagnostics analyze code for issues:

- `UnnecessaryParenthesesDiagnosticAnalyzer` - Detect redundant parentheses
- `DocumentDiagnosticAnalyzer` - General document diagnostics
- `SimplifyNameDiagnosticAnalyzer` - Find opportunities to simplify names
- `UnusedDeclarationsAnalyzer` - Detect unused declarations
- `UnusedOpensDiagnosticAnalyzer` - Find unused open statements

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:73-77]()

## F# Interactive Integration

F# Interactive (FSI) is integrated into Visual Studio through a tool window registered by the `FSharpPackage`. The integration includes:

- `FsiToolWindow` - The interactive REPL window
- `FsiConsoleWindowPackage` - Package handling integration
- `FsiPropertyPage` - Configuration options

```csharp
[ProvideToolWindow(typeof<FSharp.Interactive.FsiToolWindow>,
                  Orientation = ToolWindowOrientation.Bottom,
                  Style = VsDockStyle.Tabbed,
                  PositionX = 0,
                  PositionY = 0,
                  Width = 360,
                  Height = 120,
                  Window = "34E76E81-EE4A-11D0-AE2E-00A0C90FFFC3")]
```

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:276-285](), [vsintegration/src/FSharp.VS.FSI/FSharp.VS.FSI.fsproj:22-42]()

## Project System Integration

F# integrates with the Visual Studio project system through several components:

### FSharpProjectOptionsManager

Manages project options for F# projects, handling:

- Project loading and unloading
- File additions and removals
- Reference changes
- Project properties

### Project Site Interface

`IProjectSite` provides an abstraction over the project system, delivering essential information:

```fsharp
type internal IProjectSite = 
    abstract CompilationSourceFiles: string[]
    abstract CompilationOptions: string[]
    abstract CompilationReferences: string []
    abstract CompilationBinOutputPath: string option
    abstract ProjectFileName: string
    abstract AdviseProjectSiteChanges: callbackOwnerKey: string * AdviseProjectSiteChanges -> unit
    abstract AdviseProjectSiteCleaned: callbackOwnerKey: string * AdviseProjectSiteChanges -> unit
    abstract AdviseProjectSiteClosed: callbackOwnerKey: string * AdviseProjectSiteChanges -> unit
    abstract Description: string
    abstract BuildErrorReporter: IVsLanguageServiceBuildErrorReporter2 option with get, set
    abstract IsIncompleteTypeCheckEnvironment: bool
    abstract TargetFrameworkMoniker: string
    abstract ProjectGuid: string
    abstract LoadTime: System.DateTime 
    abstract ProjectProvider: IProvideProjectSite option
```

Sources: [vsintegration/src/FSharp.LanguageService/IProjectSite.fs:17-64](), [vsintegration/src/FSharp.Editor/LanguageService/IProjectSite.fs:15-61]()

### Workspace Integration

Two workspace maps handle different project scenarios:

- `SingleFileWorkspaceMap` - For standalone F# files
- `LegacyProjectWorkspaceMap` - For traditional F# projects

Sources: [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:399-406]()

## Integration Testing Support

The codebase includes testing infrastructure for Visual Studio integration:

- `VisualFSharp.UnitTests` - Unit tests for VS integration
- `VisualFSharp.Salsa` - Testing framework for language service
- `FSharpLanguageServiceTestable` - Testable implementation

Sources: [vsintegration/tests/UnitTests/VisualFSharp.UnitTests.fsproj:43-53](), [vsintegration/tests/Salsa/VisualFSharp.Salsa.fsproj:27-31](), [vsintegration/tests/Salsa/FSharpLanguageServiceTestable.fs:24-220]()

## Conclusion

The F# Visual Studio integration provides a comprehensive development environment through a well-structured architecture that follows Visual Studio's extensibility model. The main components work together to provide syntax highlighting, IntelliSense, navigation, refactoring, and other editor features, with the F# compiler at the core providing the necessary language services.

Sources: [vsintegration/src/FSharp.Editor/FSharp.Editor.fsproj:1-156](), [vsintegration/src/FSharp.Editor/LanguageService/LanguageService.fs:1-470]()

---

