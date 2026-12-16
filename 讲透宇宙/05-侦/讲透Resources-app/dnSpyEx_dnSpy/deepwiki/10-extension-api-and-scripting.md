<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 10 Extension API and Scripting · fetched 2026-11-16 -->

# Extension API and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj](Extensions/Examples/Example1.Extension/Example1.Extension.csproj)
- [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs](Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs)
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj](Extensions/Examples/Example2.Extension/Example2.Extension.csproj)
- [Extensions/Examples/Example2.Extension/HexColorizer.cs](Extensions/Examples/Example2.Extension/HexColorizer.cs)
- [Extensions/Examples/Example2.Extension/README.md](Extensions/Examples/Example2.Extension/README.md)
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs](Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/MetadataTableRecordNode.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/MetadataTableRecordNode.cs)
- [Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs](Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs](Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs)
- [Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs](Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs)
- [Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs](Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs)
- [dnSpy/dnSpy.Console/Program.cs](dnSpy/dnSpy.Console/Program.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs)
- [dnSpy/dnSpy/Documents/Tabs/RedecompileTabs.cs](dnSpy/dnSpy/Documents/Tabs/RedecompileTabs.cs)
- [dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs](dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs)
- [dnSpy/dnSpy/MainApp/App.xaml.cs](dnSpy/dnSpy/MainApp/App.xaml.cs)
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs](dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs)
- [dnSpy/dnSpy/MainApp/WineFixes.cs](dnSpy/dnSpy/MainApp/WineFixes.cs)
- [dnSpy/dnSpy/Settings/XmlSettingsWriter.cs](dnSpy/dnSpy/Settings/XmlSettingsWriter.cs)

</details>



dnSpy provides a robust extension API that allows developers to integrate custom functionality, extend existing features, and automate tasks. This extensibility is primarily achieved through the Managed Extensibility Framework (MEF) and includes support for interactive scripting via Roslyn, as well as a command-line interface for batch operations.

This page offers a high-level overview of dnSpy's extension capabilities. For detailed information on developing plugins, refer to the [Plugin Development](#10.1) child page. For specifics on scripting and command-line usage, see [Roslyn Scripting and Console](#10.2).

## Managed Extensibility Framework (MEF)

dnSpy leverages MEF for its plugin architecture, enabling a modular design where components can be discovered and composed at runtime. Extensions can provide new tool windows, modify the appearance of elements, add menu items, and much more. The core application discovers and loads these extensions, allowing for a highly customizable user experience.

The MEF composition process is initialized during application startup by the `App` class [dnSpy/dnSpy/MainApp/App.xaml.cs:104-142](). It scans for assemblies containing MEF exports, which are then used to build the application's functionality.

### MEF Export Patterns

Extensions typically define classes that implement specific dnSpy contract interfaces and are decorated with MEF `Export` attributes. These attributes allow dnSpy to discover and instantiate the extension components. For example, an extension might export a new tool window by implementing `IToolWindow` and marking the class with `[Export(typeof(IToolWindow))]`.

### Example Extensions

The dnSpy codebase includes example extensions that demonstrate how to use the MEF API. These examples serve as practical guides for developers looking to create their own plugins.

- **Example1.Extension**: This project [Extensions/Examples/Example1.Extension/Example1.Extension.csproj]() showcases basic extension points.
- **Example2.Extension**: This project [Extensions/Examples/Example2.Extension/Example2.Extension.csproj]() provides more advanced examples, such as custom colorizers [Extensions/Examples/Example2.Extension/HexColorizer.cs]() and tree view node colorizers [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]().

For a comprehensive guide on developing plugins, including details on available extension points and how to use the example extensions, see [Plugin Development](#10.1).

Sources:
- [dnSpy/dnSpy/MainApp/App.xaml.cs:104-142]()
- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/HexColorizer.cs]()
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]()

## Roslyn Scripting REPL

dnSpy integrates a Roslyn-based interactive scripting environment, allowing users to execute C# and VB.NET code directly within the application. This REPL (Read-Eval-Print Loop) is powered by the `dnSpy.Scripting.Roslyn` component and provides a powerful way to interact with dnSpy's internal objects and automate tasks without compiling a full extension.

The scripting environment can be used for:
- Inspecting and manipulating loaded assemblies.
- Automating repetitive analysis tasks.
- Prototyping new features or debugging complex scenarios.

For more information on using the Roslyn scripting REPL, including available commands and how to interact with dnSpy's API from scripts, see [Roslyn Scripting and Console](#10.2).

Sources:
- [Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs]()

## dnSpy.Console Command-Line Interface

The `dnSpy.Console` application provides a command-line interface for performing batch operations and assembly inspection outside of the main GUI. This tool is particularly useful for automated decompilation, extracting information from assemblies, or integrating dnSpy's capabilities into build pipelines or scripts.

The `dnSpy.Console` program [dnSpy/dnSpy.Console/Program.cs]() processes command-line arguments [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:28-93]() to control its behavior, such as specifying input files, output directories, and decompilation options. It supports various options for customizing the decompilation process, including language selection, resource handling, and project file generation.

### Command-Line Argument Structure

The command-line arguments are parsed by the `AppCommandLineArgs` class [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:57-222](), which defines a set of recognized options for controlling dnSpy's behavior.

The following diagram illustrates some key command-line arguments and their corresponding properties in the `IAppCommandLineArgs` interface:

```mermaid
classDiagram
    direction LR
    class IAppCommandLineArgs {
        <<interface>>
        +string? SettingsFilename
        +IEnumerable<string> Filenames
        +string Language
        +string SelectMember
        +string? SearchText
        +string ExtraExtensionDirectory
        +bool HasArgument(string argName)
        +string? GetArgumentValue(string argName)
    }
    class AppCommandLineArgs {
        -Dictionary<string, string> userArgs
        -List<string> filenames
        +AppCommandLineArgs(string[] args)
        +string? SettingsFilename
        +IEnumerable<string> Filenames
        +string Language
        +string SelectMember
        +string? SearchText
        +string ExtraExtensionDirectory
        +bool HasArgument(string argName)
        +string? GetArgumentValue(string argName)
    }
    class DnSpyDecompiler {
        -bool colorizeOutput
        -string language
        -List<string> files
        -List<string> asmPaths
        +Run(string[] args) int
    }

    IAppCommandLineArgs <|-- AppCommandLineArgs : "implements"
    AppCommandLineArgs ..> DnSpyDecompiler : "provides args to"
```
**Title: Command-Line Argument Processing**

The `DnSpyDecompiler` class [dnSpy/dnSpy.Console/Program.cs:166-196]() in `dnSpy.Console` is responsible for orchestrating the decompilation process based on the provided command-line arguments.

For a detailed list of available command-line options and examples of their usage, see [Roslyn Scripting and Console](#10.2).

Sources:
- [dnSpy/dnSpy.Console/Program.cs:166-196]()
- [dnSpy/dnSpy.Console/Program.cs:47-67]()
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:28-93]()
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:57-222]()
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs:28-115]()

### Decompilation Output

The `dnSpy.Console` application can output decompiled code to the console or to files. It supports colorized output for better readability, which is handled by the `ConsoleColorizerOutput` class [dnSpy/dnSpy.Console/Program.cs:94-164](). This class implements the `IDecompilerOutput` interface [dnSpy/dnSpy.Console/Program.cs:94]() to format the decompiled text with appropriate console colors based on `TextColor` values.

```mermaid
classDiagram
    direction LR
    class IDecompilerOutput {
        <<interface>>
        +void Write(string text, object color)
        +void WriteLine()
        +void IncreaseIndent()
        +void DecreaseIndent()
    }
    class ConsoleColorizerOutput {
        -ColorProvider colorProvider
        -TextWriter writer
        -Indenter indenter
        +ConsoleColorizerOutput(TextWriter writer, ColorProvider colorProvider, Indenter indenter)
        +void Write(string text, object color)
        +void WriteLine()
        +void IncreaseIndent()
        +void DecreaseIndent()
    }
    class ColorProvider {
        -Dictionary<TextColor, ConsoleColorPair> colors
        +void Add(TextColor color, ConsoleColor? foreground, ConsoleColor? background)
        +ConsoleColorPair? GetColor(TextColor? color)
    }
    class TextColor {
        <<enum>>
    }

    IDecompilerOutput <|-- ConsoleColorizerOutput : "implements"
    ConsoleColorizerOutput --> ColorProvider : "uses"
    ColorProvider --> TextColor : "maps to"
```
**Title: Console Decompilation Output Flow**

Sources:
- [dnSpy/dnSpy.Console/Program.cs:94-164]()
- [dnSpy/dnSpy.Console/Program.cs:79-91]()

---

