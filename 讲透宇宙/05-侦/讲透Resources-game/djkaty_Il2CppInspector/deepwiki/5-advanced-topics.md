<!-- source: DeepWiki mcp.deepwiki.com · repo djkaty/Il2CppInspector · page 5 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs](Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs)
- [Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs](Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs)
- [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs](Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs)
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs](Il2CppInspector.Common/Plugins/Internal/PluginManager.cs)
- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [README.md](README.md)

</details>



This page covers advanced usage scenarios and development topics for Il2CppInspector. These topics are aimed at developers who want to extend Il2CppInspector's functionality, understand its internals, or work with its testing framework. For basic usage information, see [Overview](#1) and [Getting Started](#1.1).

## Plugin System Architecture

Il2CppInspector features a powerful plugin system that allows extending its functionality at various stages of the processing pipeline. The plugin system is built around a set of interfaces and hooks that plugins can implement to interoperate with the core system.

```mermaid
flowchart TB
    subgraph "Plugin System"
        PluginMgr["PluginManager"]
        PluginHooks["PluginHooks"]
        IPlugin["IPlugin Interface"]
        ILoad["ILoadPipeline Interface"]
        CorePlugin["ICorePlugin Interface"]
    end
    
    subgraph "Plugin Hooks"
        Start["LoadPipelineStarting"]
        PreMeta["PreProcessMetadata"]
        PostMeta["PostProcessMetadata"]
        PreImg["PreProcessImage"]
        PostImg["PostProcessImage"]
        PreBin["PreProcessBinary"]
        PostBin["PostProcessBinary"]
        PostPackage["PostProcessPackage"]
        End["LoadPipelineEnding"]
        PostType["PostProcessTypeModel"]
        PostApp["PostProcessAppModel"]
    end
    
    subgraph "Plugin Lifecycle"
        Load["Plugin Loading"]
        Options["Options Management"]
        Execution["Execution"]
        ErrorHandling["Error Handling"]
    end
    
    PluginMgr --> IPlugin
    PluginMgr --> Options
    PluginMgr --> Load
    PluginMgr --> ErrorHandling
    
    IPlugin --> CorePlugin
    IPlugin --> ILoad
    
    ILoad --> PluginHooks
    PluginHooks --> Start & PreMeta & PostMeta & PreImg & PostImg & PreBin & PostBin & PostPackage & End & PostType & PostApp
    
    Start --> Execution
    Execution --> End
```

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:110-395](), [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:21-64](), [Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs:7-14]()

### Plugin Manager

The plugin system is controlled by the `PluginManager` singleton class which handles:

1. Loading plugins from disk
2. Managing plugin options
3. Executing plugin hooks
4. Error handling and status reporting

Plugins are loaded from a "plugins" directory in the application folder. Each plugin should be in its own folder together with its dependencies.

```mermaid
classDiagram
    class PluginManager {
        +ManagedPlugins: ObservableCollection~ManagedPlugin~
        +Enabled: bool
        +AvailablePlugins: IEnumerable~IPlugin~
        +EnabledPlugins: IEnumerable~IPlugin~
        +Plugins: Dictionary~string, ManagedPlugin~
        +Reload(string pluginPath, bool reset, bool coreOnly): void
        +Reset(IPlugin plugin): IPlugin
        +OptionsChanged(IPlugin plugin): PluginOptionsChangedEventInfo
        +ValidateAllOptions(): PluginOptionsChangedEventInfo
        +Try<I, E>(Action<I, E> action, string hookName): E
    }
    
    class ManagedPlugin {
        +Plugin: IPlugin
        +Enabled: bool
        +Available: bool
        +this[string s]: object
        +GetOptions(): Dictionary~string, object~
        +SetOptions(Dictionary~string, object~ options, OptionBehaviour behaviour): void
    }
    
    class IPlugin {
        <<interface>>
        +Id: string
        +Name: string
        +Author: string
        +Description: string
        +Version: string
        +Options: List~IPluginOption~
        +OptionsChanged(PluginOptionsChangedEventInfo eventInfo): void
    }
    
    class ILoadPipeline {
        <<interface>>
        +LoadPipelineStarting(PluginLoadPipelineStartingEventInfo eventInfo): void
        +PreProcessMetadata(BinaryObjectStream stream, PluginPreProcessMetadataEventInfo eventInfo): void
        +PostProcessMetadata(Metadata metadata, PluginPostProcessMetadataEventInfo eventInfo): void
        +PreProcessImage(BinaryObjectStream stream, PluginPreProcessImageEventInfo eventInfo): void
        +PostProcessImage(FileFormatStream stream, PluginPostProcessImageEventInfo eventInfo): void
        +PreProcessBinary(Il2CppBinary binary, PluginPreProcessBinaryEventInfo eventInfo): void
        +PostProcessBinary(Il2CppBinary binary, PluginPostProcessBinaryEventInfo eventInfo): void
        +PostProcessPackage(Il2CppInspector package, PluginPostProcessPackageEventInfo eventInfo): void
        +LoadPipelineEnding(List~Il2CppInspector~ packages, PluginLoadPipelineEndingEventInfo eventInfo): void
        +PostProcessTypeModel(TypeModel typeModel, PluginPostProcessTypeModelEventInfo eventInfo): void
        +PostProcessAppModel(AppModel appModel, PluginPostProcessAppModelEventInfo eventInfo): void
    }
    
    class ICorePlugin {
        <<interface>>
    }
    
    PluginManager "1" --> "*" ManagedPlugin
    ManagedPlugin "1" --> "1" IPlugin
    IPlugin <|-- ILoadPipeline
    IPlugin <|-- ICorePlugin
```

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:31-77](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:110-395]()

### Plugin Hooks

Plugins can hook into various stages of the Il2CppInspector processing pipeline. The `PluginHooks` class provides methods to execute specific hooks on all enabled plugins.

Key hook points include:

| Hook | Description |
|------|-------------|
| `LoadPipelineStarting` | Called when the IL2CPP loading pipeline begins |
| `PreProcessMetadata` | Called before the metadata file is processed |
| `PostProcessMetadata` | Called after the metadata file is processed |
| `PreProcessImage` | Called before the IL2CPP binary is processed |
| `PostProcessImage` | Called after the IL2CPP binary is processed |
| `PreProcessBinary` | Called before the IL2CPP binary is analyzed |
| `PostProcessBinary` | Called after the IL2CPP binary is analyzed |
| `PostProcessPackage` | Called after a complete IL2CPP package is processed |
| `LoadPipelineEnding` | Called when the IL2CPP loading pipeline ends |
| `PostProcessTypeModel` | Called after a `TypeModel` is created |
| `PostProcessAppModel` | Called after an `AppModel` is created |

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:21-64]()

### Plugin Options

Each plugin can define options that can be set through the command line or GUI. The `PluginManager` provides methods to get and set these options and to validate them.

Options can be specified through the `--plugins` command-line argument:

```
--plugins "pluginname --option1 value1 --option2 value2" "plugintwo --option..."
```

Sources: [README.md:246]()

### Advanced Plugin Features

#### Recursion Control

By default, plugin methods cannot be called recursively. However, you can enable recursion for a plugin method by adding the `[Reentrant]` attribute:

```csharp
[Reentrant]
public void MyPluginMethod(PluginEventInfo eventInfo) {
    // This method can call itself recursively
}
```

Sources: [Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs:7-12]()

#### Core Plugins

Il2CppInspector distinguishes between user plugins and core plugins. Core plugins are internal to Il2CppInspector and are enabled by default.

A plugin can be marked as a core plugin by implementing the `ICorePlugin` interface:

```csharp
public class MyPlugin : IPlugin, ICorePlugin {
    // Plugin implementation
}
```

Sources: [Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs:7-14]()

## Testing Framework

Il2CppInspector includes a comprehensive testing framework to ensure that it works correctly with various IL2CPP binaries and metadata files.

```mermaid
flowchart TD
    subgraph "Test Runner"
        RunTest["runTest()"]
        CompareFiles["compareFiles()"]
        CompareBinary["compareBinaryFiles()"]
        Benchmark["Benchmark class"]
    end
    
    subgraph "Test Configuration"
        Config["TestRunnerConfig"]
        GenerateCS["GenerateCS"]
        GenerateDLL["GenerateDLL"]
        GenerateJSON["GenerateJSON"]
        GenerateCpp["GenerateCpp"]
        GeneratePython["GeneratePython"]
        EnableCompare["EnableCompare"]
    end
    
    subgraph "Test Processing"
        LoadFiles["Load IL2CPP metadata and binary"]
        TypeModel["Create .NET type model"]
        AppModel["Create application model"]
        Outputs["Generate outputs"]
        Compare["Compare with expected results"]
    end
    
    RunTest --> LoadFiles
    LoadFiles --> TypeModel
    TypeModel --> AppModel
    AppModel --> Outputs
    Outputs --> Compare
    
    Config --> GenerateCS & GenerateDLL & GenerateJSON & GenerateCpp & GeneratePython & EnableCompare
    GenerateCS & GenerateDLL & GenerateJSON & GenerateCpp & GeneratePython --> Outputs
    EnableCompare --> Compare
    
    Compare --> CompareFiles
    Compare --> CompareBinary
    
    RunTest -.-> Benchmark
```

Sources: [Il2CppTests/TestRunner.cs:24-195](), [Il2CppTests/TestRunnerConfig.cs:9-20]()

### Test Runner

The `TestRunner` class is responsible for running tests on IL2CPP binaries. It automates the process of:

1. Loading IL2CPP binaries and metadata files
2. Creating type models and application models
3. Generating various outputs (C#, DLL, JSON, C++, Python)
4. Comparing the results with expected outputs

Key methods:

- `runTest(string testPath, LoadOptions loadOptions)`: Runs a test on the files in the specified path
- `compareFiles(string testPath, string expectedFilenameSuffix, string actualFilename)`: Compares generated text files with expected results
- `compareBinaryFiles(string resultFolder, string expectedFolder)`: Compares generated binary files with expected results

Sources: [Il2CppTests/TestRunner.cs:24-195](), [Il2CppTests/TestRunner.cs:198-224](), [Il2CppTests/TestRunner.cs:227-262]()

### Test Configuration

The test configuration is controlled by constants in the `TestRunnerConfig` class:

| Setting | Description |
|---------|-------------|
| `GenerateCS` | Whether to generate C# output files |
| `GenerateDLL` | Whether to generate .NET assembly shim DLLs |
| `GenerateJSON` | Whether to generate JSON metadata files |
| `GenerateCpp` | Whether to generate C++ scaffolding |
| `GeneratePython` | Whether to generate Python scripts |
| `EnableCompare` | Whether to compare generated outputs with expected results |

Sources: [Il2CppTests/TestRunnerConfig.cs:9-20]()

### Benchmarking

The `Benchmark` class provides a simple benchmarking tool that measures the execution time of code blocks:

```csharp
using (new Benchmark("Load IL2CPP metadata and binary")) {
    // Code to benchmark
}
```

The benchmark results are written to the console, showing the operation name and the execution time in seconds.

Sources: [Il2CppTests/TestRunner.cs:266-281]()

## Unity Version Handling

Il2CppInspector supports a wide range of Unity versions, from 5.3.0 onwards. Different Unity versions use different IL2CPP implementations, requiring version-specific handling in the code.

```mermaid
flowchart TB
    subgraph "Unity Version Handling"
        VersionDetect["Version Detection"]
        VersionSpecific["Version-Specific Code"]
        VersionPython["Python Script Generation"]
        VersionJSON["JSON Metadata Generation"]
    end
    
    subgraph "Version Detection Methods"
        FromArg["--unity-version argument"]
        FromAsset["--unity-version-from-asset argument"]
        Inferred["Automatic inference"]
    end
    
    subgraph "Version-Specific Behavior"
        MetadataFormat["Metadata format differences"]
        APIFunctions["IL2CPP API function changes"]
        StringLiterals["String literal handling"]
        TypeRegistration["Type registration"]
    end
    
    VersionDetect --> FromArg
    VersionDetect --> FromAsset
    VersionDetect --> Inferred
    
    VersionSpecific --> MetadataFormat
    VersionSpecific --> APIFunctions
    VersionSpecific --> StringLiterals
    VersionSpecific --> TypeRegistration
    
    FromArg & FromAsset & Inferred --> VersionSpecific
    VersionSpecific --> VersionPython & VersionJSON
```

Sources: [README.md:242](), [README.md:244](), [README.md:318](), [README.md:319]()

### Unity Version Specification

The Unity version can be specified in several ways:

1. Via the `--unity-version` command-line argument: `--unity-version 2019.3.1f1`
2. Via a Unity asset file with `--unity-version-from-asset`
3. Automatic inference based on the contents of the binary

Specifying the correct Unity version improves the accuracy of the generated output, especially for Python scripts, C++ scaffolding, and JSON metadata.

Sources: [README.md:242](), [README.md:244](), [README.md:318](), [README.md:319]()

### Version-Specific Features

Different Unity versions have different IL2CPP implementations, affecting:

1. **Metadata Format**: The structure and content of the metadata files
2. **IL2CPP API Functions**: The available API functions and their signatures
3. **String Literal Handling**: How strings are stored and accessed
4. **Type Registration**: How types are registered and referenced

Il2CppInspector adapts its behavior based on the detected Unity version to ensure correct processing and output generation.

Sources: [README.md:535-537]()

## For Further Information

For more detailed information on these advanced topics, refer to the following pages:

- [Plugin Development](#5.1) - Detailed guide for developing plugins
- [Testing](#5.2) - Comprehensive documentation on the testing framework
- [Unity Version Handling](#5.3) - In-depth explanation of Unity version support

Additional resources:

- [Il2CppInspector Plugin Development Wiki](https://github.com/djkaty/Il2CppInspector/wiki/Plugins%3A-Getting-Started) - External resource for plugin development
- [README.md](https://github.com/djkaty/Il2CppInspector) - Main project documentation

---

