<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 7 Localization System · fetched 2026-11-12 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/Directory.Packages.props
- sources/assets/Stride.Core.Assets.Quantum/Stride.Core.Assets.Quantum.csproj
- sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj
- sources/assets/Stride.Core.Packages/NugetStore.cs
- sources/core/Stride.Core.CompilerServices.Tests/Stride.Core.CompilerServices.Tests.csproj
- sources/core/Stride.Core.Design/Stride.Core.Design.csproj
- sources/core/Stride.Core.Tasks/Stride.Core.Tasks.csproj
- sources/engine/Stride.Assets/Stride.Assets.csproj
- sources/launcher/Stride.Launcher.Tests/StrideDevVersionTests.cs
- sources/launcher/Stride.Launcher/App.axaml
- sources/launcher/Stride.Launcher/Assets/Images/robot-sunset.png
- sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs
- sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx
- sources/launcher/Stride.Launcher/Services/GameStudioSettings.cs
- sources/launcher/Stride.Launcher/Services/UninstallHelper.cs
- sources/launcher/Stride.Launcher/ViewModels/MainViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/OpenWithOption.cs
- sources/launcher/Stride.Launcher/ViewModels/PackageVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/RecentProjectViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideDevVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideStoreVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/StrideVersionViewModel.cs
- sources/launcher/Stride.Launcher/ViewModels/VsixVersionViewModel.cs
- sources/launcher/Stride.Launcher/Views/Icons.axaml
- sources/launcher/Stride.Launcher/Views/MainView.axaml
- sources/launcher/Stride.Launcher/Views/MainWindow.axaml
- sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj
- sources/tools/Stride.PackageInstall/Program.cs
- sources/tools/Stride.PackageInstall/Stride.PackageInstall.csproj
- sources/tools/Stride.VisualStudio.Commands.Interfaces/Stride.VisualStudio.Commands.Interfaces.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.csproj
- sources/tools/Stride.VisualStudio.Package/Stride.VisualStudio.Package.nuspec
- sources/tools/Stride.VisualStudio.PackageInstall/Program.cs
- sources/tools/Stride.VisualStudio.PackageInstall/Stride.VisualStudio.PackageInstall.csproj

</details>



## Purpose and Scope

The Localization System in Stride provides multi-language support for the GameStudio editor, tools, and runtime applications. This system handles the extraction of translatable strings from source code, manages translation files via standard gettext catalogs (`.po` / `.pot`), and supports localized resources across tools like the Stride Launcher (`Stride.Launcher`) and GameStudio (`Stride.GameStudio`) [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22]().

This document covers:
- String extraction workflow and tooling (`Stride.Core.Translation.Extractor`) [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1]()
- Translation file format and organization (`.pot` templates and `.po` catalogs)
- Supported languages and domain structure
- Integration with .NET Resource (`.resx`) files for specific tools and components (e.g., `Stride.Launcher`) [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Stride.Launcher.csproj:68-91](), [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

---

## System Overview

The localization system uses a hybrid approach: the **gettext** internationalization framework powers the editor UI and tools, while standard .NET `.resx` resources handle strongly-typed components such as the Stride Launcher (`Stride.Launcher`) [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]() and directory structures [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](). Translatable strings are extracted from `.xaml` and `.cs` source files, generating `.pot` (Portable Object Template) files and updating `.po` (Portable Object) files for each target language.

### Supported Languages

The localization system supports multiple target languages across the editor and tool suite:

| Language Code | Language |
|---------------|----------|
| `ja` | Japanese |
| `fr` | French |
| `es` | Spanish |
| `de` | German |
| `ru` | Russian |
| `zh_HANS-CN` | Simplified Chinese |
| `it` | Italian |
| `ko` | Korean |

### Localized Modules

Key projects and modules participate in localization or resource generation:
- `Stride.GameStudio`: Main editor executable with localized UI components [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22]()
- `Stride.Launcher`: Avalonia-based launcher utilizing embedded resource dictionaries (`Strings.resx`, `Urls.resx`) [sources/launcher/Stride.Launcher/Views/MainView.axaml:8]()
- `Stride.Core.Assets`: Core asset management and message definitions (`AssetMessageStrings.resx`) [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## Architecture

### Component Overview

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        XamlFiles["XAML UI Files (*.xaml)"]
        CsSource["C# Source Files (*.cs)"]
        ResxFiles[".ResX Resource Files (Strings.resx)"]
    end
    
    subgraph "ExtractionAndCompilationTooling"
        Extractor["Stride.Core.Translation.Extractor"]
        ResGen["StronglyTypedResourceBuilder / MSBuild"]
    end
    
    subgraph "TranslationArtifacts"
        PotTemplates[".pot Template Files"]
        PoCatalogs[".po Language Catalogs"]
        DesignerFiles["*.Designer.cs Generated Classes"]
    end
    
    subgraph "CodeEntitySpace"
        ITranslationProvider["ITranslationProvider (Stride.Core.Translation)"]
        ResourceManager["System.Resources.ResourceManager (Stride.Launcher)"]
    end
    
    XamlFiles --> Extractor
    CsSource --> Extractor
    Extractor --> PotTemplates
    PotTemplates --> PoCatalogs
    PoCatalogs --> ITranslationProvider
    
    ResxFiles --> ResGen
    ResGen --> DesignerFiles
    DesignerFiles --> ResourceManager
```

**Diagram: Localization System Data Flow and Code Bridge**

The system bridges natural language strings in source files to runtime code entities via Gettext catalog parsers (`ITranslationProvider`) and .NET resource managers (`ResourceManager`).

Sources: [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## String Extraction Workflow

### Extraction Process

The string extraction process scans source trees for translatable string literals, emitting template files (`.pot`) which are subsequently merged into language-specific catalogs.

```mermaid
sequenceDiagram
    participant CLI as "Extraction Tool / Script"
    participant Extractor as "Stride.Core.Translation.Extractor"
    participant SourceCode as "Source Files (.xaml, .cs)"
    participant PotOut as "Module.pot"
    participant MsgMerge as "msgmerge Utility"
    participant PoFiles as "Language Catalogs (.po)"
    
    CLI->>Extractor: "Run extraction task over module"
    Extractor->>SourceCode: "Parse AST / XAML markup"
    SourceCode-->>Extractor: "Return extracted string tokens"
    Extractor->>PotOut: "Write / update .pot template"
    
    loop For each supported language
        CLI->>MsgMerge: "Merge template with catalog"
        MsgMerge->>PotOut: "Read .pot"
        MsgMerge->>PoFiles: "Read existing .po translation"
        MsgMerge->>PoFiles: "Update keys and flag fuzzy entries"
    end
```

**Diagram: String Extraction and Merge Sequence**

Sources: [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1]()

### Resource-Based Localization (Launcher and Assets)

Components such as `Stride.Launcher` and `Stride.Core.Assets` compile `.resx` files into strongly-typed C# wrapper classes (e.g., `Strings.Designer.cs`, `AssetMessageStrings.Designer.cs`) at build time using MSBuild resource generators [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]().

```csharp
// Example generated resource property accessor pattern
public static string Discord {
    get {
        return ResourceManager.GetString("Discord", resourceCulture);
    }
}
```

Sources: [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## Directory Structure

### File Organization

Localization assets and resource definitions are segregated by module and file type across the repository:

```
sources/
├── launcher/
│   └── Stride.Launcher/
│       └── Assets/
│           └── Localization/
│               ├── Strings.resx
│               ├── Strings.Designer.cs
│               └── Urls.resx
├── assets/
│   └── Stride.Core.Assets/
│       └── Diagnostics/
│           ├── AssetMessageStrings.resx
│           └── AssetMessageStrings.Designer.cs
└── editor/
    └── Stride.GameStudio/
        └── Stride.GameStudio.csproj
```

Sources: [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40](), [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22]()

---

## Translation Update Workflow

### Catalog Merging

Translation maintenance relies on merging template changes into existing catalogs:
1. **Extraction**: New strings are gathered into `.pot` templates.
2. **Merging**: The `msgmerge` utility reconciles `.pot` templates with language `.po` files.
3. **Fuzzy Marking**: Modified source strings are flagged as `#, fuzzy` in `.po` files to prompt human review by translators.
4. **Compilation**: Catalogs are loaded at runtime by translation providers.

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

---

## Tools and Dependencies

### Tooling Packages

- **GNU Gettext Utilities**: Used via `Stride.GNU.Gettext` and `Stride.GNU.Getopt` for parsing and merging translation catalogs [sources/Directory.Packages.props:81-82]().
- **StronglyTypedResourceBuilder**: Integrated into MSBuild targets for compiling `.resx` files into static C# classes in projects like `Stride.Launcher` and `Stride.Core.Assets` [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]().

Sources: [sources/Directory.Packages.props:81-82](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.Designer.cs:1](), [sources/assets/Stride.Core.Assets/Stride.Core.Assets.csproj:25-40]()

---

## Workflow for Contributors

### Adding Translatable Strings

1. **Source Code Updates**: Insert user-facing strings in C# files or XAML views.
2. **Resource Generation**: For resx-based modules, update the corresponding `.resx` file (e.g., `Strings.resx`) in projects like `Stride.Launcher` [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]().
3. **Template Extraction**: Run translation extraction scripts via `Stride.Core.Translation.Extractor` to update `.pot` files [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1]().
4. **Catalog Translation**: Update language-specific `.po` or `.resx` files with target translations.
5. **Build & Verify**: Compile the solution (`Stride.GameStudio.csproj`, `Stride.Launcher`) to verify resource embedding and formatting [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8]().

Sources: [sources/editor/Stride.GameStudio/Stride.GameStudio.csproj:22](), [sources/launcher/Stride.Launcher/Views/MainView.axaml:8](), [sources/tools/Stride.Core.Translation.Extractor/Stride.Core.Translation.Extractor.csproj:1](), [sources/launcher/Stride.Launcher/Assets/Localization/Strings.resx:1]()

---

