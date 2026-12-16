# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [README.md](README.md)

</details>



Il2CppInspector is a static analysis and reverse engineering tool for applications built with Unity's IL2CPP (Intermediate Language to C++) technology. This page provides a high-level overview of the system's purpose, architecture, and capabilities. For installation and usage information, see [Getting Started](#1.1).

## Purpose and Scope

Il2CppInspector analyzes IL2CPP applications to extract their structure, type information, and metadata, enabling researchers and developers to understand and work with applications without access to the original source code. Unlike decompilers, Il2CppInspector does not attempt to recover the entire source code but rather provides structural information and addresses that facilitate navigating the application in disassemblers.

The tool supports multiple input formats (Windows, Android, iOS, PlayStation), processor architectures (x86, x64, ARM), and generates various outputs including C# code stubs, C++ scaffolding, Python scripts for disassemblers, and .NET assembly DLLs.

Sources: [README.md:15-19](), [README.md:55-59](), [README.md:119-121]()

## Core Architecture

Il2CppInspector follows a pipeline architecture that processes IL2CPP binaries through several stages to produce various output formats. The system consists of file format readers, core analysis components, output generators, and a plugin system.

### System Components Overview

```mermaid
flowchart TD
    subgraph "Input Files"
        IL2CPP["IL2CPP Binary"]
        META["Metadata File"]
        PKG["Package Files\n(APK/AAB/XAPK/IPA)"]
    end

    subgraph "Core Pipeline"
        FFReader["File Format Readers\n(PE/ELF/Mach-O/FSELF)"]
        Inspector["Il2CppInspector"]
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end

    subgraph "Output Generators"
        CS["C# Code Stubs"]
        DLL[".NET Assembly Shims"]
        CPP["C++ Scaffolding"]
        PYTHON["Python Scripts\n(IDA/Ghidra)"]
        JSON["JSON Metadata"]
    end

    subgraph "Plugin System"
        PluginMgr["PluginManager"]
        IPlugin["IPlugin Interface"]
    end

    PKG --> IL2CPP & META
    IL2CPP --> FFReader
    FFReader --> Inspector
    META --> Inspector
    Inspector --> TypeMod
    TypeMod --> AppMod
    TypeMod --> CS & DLL
    AppMod --> CPP & PYTHON & JSON
    
    PluginMgr --> IPlugin
    IPlugin -.-> Inspector & FFReader & TypeMod & AppMod
```

Sources: [README.md:55-59](), [README.md:95-104](), [Il2CppTests/TestRunner.cs:103-135]()

## Analysis Process

Il2CppInspector processes IL2CPP applications in several stages:

1. **Binary and Metadata Loading**: Parses IL2CPP binary files and associated metadata
2. **Type Model Construction**: Builds a .NET reflection-like model of all types
3. **Application Model Building**: Creates a comprehensive model mapping IL2CPP to .NET entities
4. **Output Generation**: Generates various output formats based on the constructed models

The following diagram illustrates the data flow through the system:

```mermaid
sequenceDiagram
    participant Input as Input Files
    participant Inspector as Il2CppInspector
    participant TypeModel as TypeModel
    participant AppModel as AppModel
    participant Output as Output Generators

    Input->>Inspector: IL2CPP Binary & Metadata
    Inspector->>TypeModel: Build Type System
    TypeModel->>AppModel: Create Application Model
    AppModel->>Output: Generate C++/Python/JSON
    TypeModel->>Output: Generate C#/DLL
```

Sources: [Il2CppTests/TestRunner.cs:103-135](), [README.md:617-635]()

## Key Features

### Input Formats and Architectures

Il2CppInspector supports a wide range of input formats and architectures:

| File Formats | Package Formats | Architectures |
|--------------|----------------|---------------|
| ELF (Android .so) | APK (Android) | ARMv7 (32-bit) |
| PE (Windows .exe/.dll) | AAB (Android App Bundle) | ARMv8 (64-bit) |
| Mach-O (iOS/Mac) | XAPK | x86 (32-bit) |
| Universal Binary (Fat Mach-O) | Zip | x64 (64-bit) |
| FSELF (PlayStation 4) | IPA (iOS) | |

Sources: [README.md:95-104]()

### Output Formats

Il2CppInspector can generate multiple output formats from the same input:

```mermaid
flowchart LR
    subgraph "Core Models"
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end

    subgraph "Output Formats"
        CS["C# code stubs\n(.cs files)"]
        DLL[".NET assembly shims\n(.dll files)"]
        CPP["C++ scaffolding\n(header files, project)"]
        IDA["IDA Python scripts\n(.py files)"]
        GHIDRA["Ghidra Python scripts\n(.py files)"]
        JSON["JSON metadata\n(.json files)"]
        VS["Visual Studio solutions\n(.sln, .csproj)"]
        INJ["DLL injection projects"]
    end

    TypeMod --> CS
    TypeMod --> DLL
    TypeMod --> VS
    AppMod --> CPP
    AppMod --> IDA
    AppMod --> GHIDRA
    AppMod --> JSON
    CPP --> INJ
```

Sources: [README.md:23-41](), [Il2CppTests/TestRunner.cs:137-193](), [README.md:374-446]()

### Core APIs

Il2CppInspector provides three main APIs for programmatic analysis:

1. **Il2CppInspector API**: Low-level access to the binary image and metadata
2. **TypeModel API**: .NET Reflection-like query interface for all .NET types
3. **AppModel API**: Access to C++ types, methods, and IL2CPP exports with address data

The following diagram shows the relationship between these components:

```mermaid
classDiagram
    class Il2CppInspector {
        +Metadata: Il2CppMetadata
        +Binary: Il2CppBinary
        +LoadFromFile()
        +LoadFromPackage()
    }
    
    class TypeModel {
        +Assemblies: List~Assembly~
        +TypesByDefinitionIndex: Dictionary
        +TypesByFullName: Dictionary
    }
    
    class AppModel {
        +TypeModel: TypeModel
        +Binary: Il2CppBinary
        +Types: Dictionary
        +Methods: Dictionary
        +Build()
    }
    
    Il2CppInspector -- TypeModel : creates
    TypeModel -- AppModel : used by
```

Sources: [README.md:617-636](), [Il2CppTests/TestRunner.cs:124-134]()

## Plugin System

Il2CppInspector features an extensible plugin system that allows customizing the analysis process:

```mermaid
flowchart TD
    subgraph "Plugin System"
        PluginMgr["PluginManager"]
        Plugins["Plugin Implementations"]
        Hooks["Pipeline Hooks"]
    end
    
    subgraph "Core Pipeline"
        Start["Pipeline Start"]
        PreMeta["Pre-Process Metadata"]
        PostMeta["Post-Process Metadata"]
        PreImg["Pre-Process Image"]
        PostImg["Post-Process Image"]
        PreBin["Pre-Process Binary"]
        PostBin["Post-Process Binary"]
        PreType["Pre-Process TypeModel"]
        PostType["Post-Process TypeModel"]
        PreApp["Pre-Process AppModel"]
        PostApp["Post-Process AppModel"]
    end
    
    PluginMgr --> Plugins
    Plugins --> Hooks
    Hooks --> Start & PreMeta & PostMeta & PreImg & PostImg & PreBin & PostBin & PreType & PostType & PreApp & PostApp
```

The plugin system enables:
- Pre/post-processing of metadata and binary data
- Handling obfuscated files
- Custom output generation
- Integration with other tools

Sources: [README.md:41-52](), [README.md:653-656](), [Il2CppTests/TestRunner.cs:54-101]()

## Use Cases

Il2CppInspector serves multiple purposes in the reverse engineering process:

1. **Static Analysis**: Examining the structure of IL2CPP applications
2. **Disassembler Integration**: Enhancing IDA Pro or Ghidra with type and method information
3. **DLL Injection**: Creating C++ projects for runtime analysis and modification
4. **Type Recovery**: Reconstructing C# types and assemblies for further analysis

Il2CppInspector is particularly useful for security researchers, game modders, and developers working with compiled IL2CPP applications.

Sources: [README.md:312-372](), [README.md:374-480]()

## Further Resources

For more detailed information on specific components and workflows, refer to the following pages:

- [Getting Started](#1.1): Installation and basic usage
- [User Interfaces](#1.2): Command-line and GUI interfaces
- [Core Architecture](#2): Detailed system architecture
- [Type System](#3): .NET reflection model
- [Output Generation](#4): Specific output formats
- [Plugin Development](#5.1): Creating custom plugins

Sources: [README.md:61-79]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.CLI/PluginOptions.cs](Il2CppInspector.CLI/PluginOptions.cs)
- [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs](Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs)
- [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs](Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs)
- [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs](Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs)
- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [README.md](README.md)

</details>



This page guides you through installing and using Il2CppInspector, a tool for reverse engineering IL2CPP (Intermediate Language To C++) applications. Il2CppInspector analyzes IL2CPP binaries and metadata files to generate various output formats that aid in understanding and interacting with IL2CPP applications. For information about specific output formats, refer to the [Output Generation](#4) section.

## Installation

### Prerequisites
- .NET Core 3.1 or later
- Git (for cloning the repository)

### Building from Source

**Windows:**
```
git clone --recursive https://github.com/djkaty/Il2CppInspector
cd Il2CppInspector
dotnet publish -c Release
```

**macOS:**
```
git clone --recursive https://github.com/djkaty/Il2CppInspector
cd Il2CppInspector
cd Il2CppInspector.CLI
dotnet publish -r osx-x64 -c Release
```

**Linux:**
```
git clone --recursive https://github.com/djkaty/Il2CppInspector
cd Il2CppInspector
cd Il2CppInspector.CLI
dotnet publish -r linux-x64 -c Release
```

The command-line binary will be located in `Il2CppInspector/Il2CppInspector.CLI/bin/Release/netcoreapp3.0/[win|osx|linux]-x64/publish/Il2CppInspector.exe`.

For Windows users, the GUI is available at `Il2CppInspector/Il2CppInspector.GUI/bin/Release/netcoreapp3.1/win-x64/publish/Il2CppInspector.exe`.

### Installing Plugins

Plugins extend Il2CppInspector's functionality, including support for various types of obfuscation:

**Windows:**
```
powershell -f get-plugins.ps1
```

**macOS/Linux:**
```
../get-plugins.sh
```

The `plugins` folder should be placed in the same directory as `Il2CppInspector.exe`.

Sources: [README.md:123-179]()

## Basic Usage

### Command-Line Interface

Run `Il2CppInspector.exe` at the command prompt:

```
Il2CppInspector.exe --bin <binary-file> --metadata <metadata-file> [options]
```

File format and architecture are automatically detected.

### Graphical User Interface (Windows only)

Windows users can use the GUI version for an easier configuration experience. The GUI offers the same capabilities as the command-line tool with a user-friendly interface.

## Input Files

Il2CppInspector requires two primary input files:

**1. IL2CPP Binary** - Common names include:
   - `libil2cpp.so` (Android)
   - `GameAssembly.dll` (Windows)
   - Application executable (iOS)

**2. Metadata File** - Typically named `global-metadata.dat`

### Supported Package Formats

- APK (Android application package)
- AAB (Android App Bundle)
- XAPK (Extended APK)
- IPA (iOS application archive, must be decrypted)
- ZIP archives containing the binary and metadata
- Linux process maps (such as GameGuardian dumps)

Sources: [README.md:181-262](), [TestRunner.cs:25-47]()

## Il2CppInspector Processing Pipeline

The diagram below illustrates how Il2CppInspector processes input files through to the final output generation:

```mermaid
flowchart TD
    subgraph "Input Processing"
        InputFiles["Input Files"]
        Binary["IL2CPP Binary"]
        Metadata["IL2CPP Metadata"]
        Package["Package (APK/AAB/IPA)"]
        
        InputFiles --> Binary
        InputFiles --> Metadata
        InputFiles --> Package
        Package -.-> Binary & Metadata
    end
    
    subgraph "Core Analysis Pipeline"
        direction LR
        LoadStart["LoadPipelineStarting"]
        PreMeta["PreProcessMetadata"]
        GetStrings["GetStrings/GetStringLiterals"]
        PostMeta["PostProcessMetadata"]
        PreImg["PreProcessImage"]
        PostImg["PostProcessImage"]
        PreBin["PreProcessBinary"]
        PostBin["PostProcessBinary"]
        PostPkg["PostProcessPackage"]
        LoadEnd["LoadPipelineEnding"]
        
        LoadStart --> PreMeta --> GetStrings --> PostMeta --> PreImg --> PostImg --> PreBin --> PostBin --> PostPkg --> LoadEnd
    end
    
    subgraph "Model Generation"
        Inspector["Il2CppInspector objects"]
        TypeMod["TypeModel"]
        AppMod["AppModel"]
        
        LoadEnd --> Inspector
        Inspector --> TypeMod
        TypeMod --> AppMod
    end
    
    subgraph "Output Generation"
        CSharp["CSharpCodeStubs"]
        DLLs["AssemblyShims"]
        CPP["CppScaffolding"]
        Python["PythonScript"]
        JSON["JSONMetadata"]
        
        TypeMod --> CSharp
        TypeMod --> DLLs
        AppMod --> CPP
        AppMod --> Python
        AppMod --> JSON
    end
    
    Binary & Metadata --> LoadStart
    PostPkg -.-> Inspector
```

Sources: [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs:20-101](), [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs:17-140](), [TestRunner.cs:103-196]()

## Command-Line Options

Il2CppInspector offers numerous command-line options that control its behavior and output.

### Input Options

```
-i, --bin                   (Default: libil2cpp.so) IL2CPP binary, APK, AAB, XAPK, IPA, Zip or Linux process map text input file(s)
-m, --metadata              (Default: global-metadata.dat) IL2CPP metadata file input (ignored for APK/AAB/XAPK/IPA/Zip)
--image-base                For ELF memory dumps, the image base address in hex
```

### Output Selection

```
--select-outputs            Only generate outputs specified on the command line
-c, --cs-out                (Default: types.cs) C# output file or path
-p, --py-out                (Default: il2cpp.py) Python script output file
-h, --cpp-out               (Default: cpp) C++ scaffolding / DLL injection project output path
-o, --json-out              (Default: metadata.json) JSON metadata output file
-d, --dll-out               (Default: dll) .NET assembly shim DLLs output path
```

### C# Output Customization

```
-e, --exclude-namespaces    (Default: System Mono Microsoft.* Unity* etc.) Namespaces to suppress in C# output
-l, --layout                (Default: single) Partitioning of C# output (single, namespace, assembly, class, tree)
-s, --sort                  (Default: index) Sort order of type definitions (index, name)
-f, --flatten               Flatten namespace hierarchy into a single folder
-n, --suppress-metadata     Suppress method pointers, field offsets and type indices
-k, --must-compile          Try to make code that compiles by applying various transformations
--separate-attributes       Place assembly-level attributes in their own AssemblyInfo.cs files
-j, --project               Create a Visual Studio solution and projects
```

### Target Configuration

```
--cpp-compiler              (Default: BinaryFormat) Compiler to target for C++ output (MSVC or GCC)
-t, --script-target         (Default: IDA) Application to target for Python script (IDA or Ghidra)
--unity-path                Path to Unity editor (when using --project)
--unity-assemblies          Path to Unity script assemblies (when using --project)
--unity-version             Version of Unity used to create the input files
```

### Plugin Options

```
--plugins                   Specify options for plugins
```

Sources: [README.md:181-251](), [Il2CppInspector.CLI/PluginOptions.cs:20-258]()

## Output Types and Their Purposes

```mermaid
flowchart LR
    subgraph "Input Models"
        TypeModel["TypeModel"]
        AppModel["AppModel"]
    end
    
    subgraph "Output Generators"
        CS["CSharpCodeStubs"]
        DLL["AssemblyShims"]
        CPP["CppScaffolding"]
        PY["PythonScript"]
        JSON["JSONMetadata"]
    end
    
    subgraph "Output Files/Purpose"
        CS1["C# Source Files
        (Code exploration & navigation)"]
        
        DLL1[".NET Assembly DLLs
        (For decompilers like dnSpy/ILSpy)"]
        
        CPP1["C++ Headers & Source Files
        (For debugging & DLL injection)"]
        
        PY1["Python Scripts
        (For IDA & Ghidra)"]
        
        JSON1["JSON Metadata
        (Complete address map)"]
    end
    
    TypeModel --> CS --> CS1
    TypeModel --> DLL --> DLL1
    AppModel --> CPP --> CPP1
    AppModel --> PY --> PY1
    AppModel --> JSON --> JSON1
```

Sources: [README.md:21-41](), [TestRunner.cs:140-190]()

## File Format Considerations

Different file formats require specific handling:

| File Format | Considerations |
|-------------|---------------|
| APK/XAPK with multiple architectures | Multiple output files will be generated, with filenames suffixed by the image index |
| IPA packages | The executable must be decrypted first |
| Split APK packages | Specify a comma-separated list of APK files with commas |
| ELF memory dumps | Specify the image base (in hex) using `--image-base` |
| GameGuardian dumps | Use the `*-maps.txt` file in place of the IL2CPP binary |
| Packed PE files (DLLs) | **WARNING:** Loading packed PE files will execute the DLL's initialization. Don't run as administrator |

Sources: [README.md:253-267](), [TestRunner.cs:25-47]()

## Example Workflows

### Basic Analysis

To analyze an Android application and generate all outputs:

```
Il2CppInspector.exe --bin libil2cpp.so --metadata global-metadata.dat
```

### Generating Only C# Code Stubs

```
Il2CppInspector.exe --bin libil2cpp.so --metadata global-metadata.dat --select-outputs --cs-out types.cs
```

### Analyzing an APK File

```
Il2CppInspector.exe --bin game.apk
```

### Creating a Visual Studio Solution

```
Il2CppInspector.exe --bin GameAssembly.dll --metadata global-metadata.dat --project
```

### Generating Python Scripts for Disassemblers

For IDA Pro:
```
Il2CppInspector.exe --bin libil2cpp.so --metadata global-metadata.dat --select-outputs --py-out il2cpp.py --script-target IDA
```

For Ghidra:
```
Il2CppInspector.exe --bin libil2cpp.so --metadata global-metadata.dat --select-outputs --py-out il2cpp.py --script-target Ghidra
```

Sources: [README.md:312-373]()

## Using Plugins

Plugins extend Il2CppInspector's capabilities, particularly for handling obfuscated binaries. To use a plugin, you need to:

1. Ensure plugins are in the `plugins` directory alongside `Il2CppInspector.exe`
2. Specify plugin options with the `--plugins` switch:

```
Il2CppInspector.exe --bin game.apk --plugins "pluginname --option1 value1 --option2 value2"
```

To get help for a specific plugin:

```
Il2CppInspector.exe --plugins pluginname
```

Sources: [README.md:42-54](), [Il2CppInspector.CLI/PluginOptions.cs:149-256]()

For more detailed information on creating custom plugins, refer to the [Plugin Development](#5.1) page.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.CLI/Il2CppInspector.CLI.csproj](Il2CppInspector.CLI/Il2CppInspector.CLI.csproj)
- [Il2CppInspector.CLI/Properties/launchSettings.json](Il2CppInspector.CLI/Properties/launchSettings.json)
- [Il2CppInspector.Common/Il2CppInspector.csproj](Il2CppInspector.Common/Il2CppInspector.csproj)
- [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs](Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs)
- [Il2CppInspector.Common/Plugins/API/V101/Adapter.cs](Il2CppInspector.Common/Plugins/API/V101/Adapter.cs)
- [Il2CppInspector.Common/Plugins/API/V101/IPlugin.cs](Il2CppInspector.Common/Plugins/API/V101/IPlugin.cs)
- [Il2CppInspector.GUI/Il2CppInspector.GUI.csproj](Il2CppInspector.GUI/Il2CppInspector.GUI.csproj)
- [Il2CppInspector.GUI/Il2CppInspector.ico](Il2CppInspector.GUI/Il2CppInspector.ico)
- [Il2CppInspector.GUI/PluginConfigurationDialog.xaml](Il2CppInspector.GUI/PluginConfigurationDialog.xaml)
- [Il2CppInspector.GUI/PluginConfigurationDialog.xaml.cs](Il2CppInspector.GUI/PluginConfigurationDialog.xaml.cs)
- [Il2CppInspector.GUI/PluginManagerDialog.xaml](Il2CppInspector.GUI/PluginManagerDialog.xaml)
- [Il2CppInspector.GUI/PluginManagerDialog.xaml.cs](Il2CppInspector.GUI/PluginManagerDialog.xaml.cs)

</details>



This document provides a detailed overview of the user interfaces available in Il2CppInspector. Il2CppInspector offers two distinct interfaces for analyzing IL2CPP binaries: a Command-Line Interface (CLI) for automation and scripting, and a Graphical User Interface (GUI) for interactive use. Both interfaces serve as wrappers around the same core analysis engine. For information about the core architecture itself, see [Core Architecture](#2).

## Command-Line Interface (CLI)

The Command-Line Interface is implemented as a .NET Core console application that provides script-friendly access to the Il2CppInspector functionality.

### CLI Architecture

The CLI is built using the CommandLineParser library for parsing command-line arguments, with the main application defined in the `Il2CppInspector.CLI` project.

### Usage and Options

Basic syntax:

```
Il2CppInspector.exe -i <il2cpp-binary> -m <global-metadata> [options]
```

Key options include:
- `-i, --input`: Path to the IL2CPP binary (required)
- `-m, --metadata`: Path to the global-metadata.dat file (required)
- `-o, --output`: Base output directory (default: current directory)
- `-p, --plugins`: Enable specific plugins (comma-separated list)
- `--select-outputs`: Select which output generators to use (e.g., cpp,cs,json)

### Example

```
Il2CppInspector.exe -i libil2cpp.so -m global-metadata.dat -o output --select-outputs cpp,cs
```

Sources: [Il2CppInspector.CLI.csproj:1-42](), [Il2CppInspector.CLI/Properties/launchSettings.json:1-9]()

## Graphical User Interface (GUI)

The GUI application provides a Windows-based interface using WPF (Windows Presentation Foundation), offering visual feedback and interactive configuration.

### Main Window

The main window provides:
- File selection controls for IL2CPP binary and metadata files
- Output configuration options
- Plugin management access
- Process execution controls
- Progress indication
- Error reporting

### Plugin Management System

#### Plugin Manager Dialog

The Plugin Manager Dialog (`PluginManagerDialog.xaml`) allows users to:
- View and select from available plugins
- Enable or disable individual plugins
- Reorder plugins to control execution sequence
- Configure plugin-specific options
- Refresh the plugin list

```mermaid
graph TD
    subgraph "Plugin Manager Dialog"
        lstPlugins["lstPlugins ListBox"]
        btnConfig["Configure Button"]
        btnUp["Up Button"]
        btnDown["Down Button"]
        btnTop["Top Button"]
        btnBottom["Bottom Button"]
        btnRefresh["Refresh Button"]
        enableToggle["Enable/Disable CheckBox"]
    end
    
    lstPlugins --> btnConfig
    lstPlugins --> enableToggle
    lstPlugins --> ReorderControls["Reordering Controls"]
    
    ReorderControls --> btnUp
    ReorderControls --> btnDown
    ReorderControls --> btnTop
    ReorderControls --> btnBottom
```

#### Plugin Configuration Dialog

The Plugin Configuration Dialog (`PluginConfigurationDialog.xaml`) provides a flexible interface for configuring plugin options:

```mermaid
graph TD
    subgraph "Plugin Configuration Dialog"
        lstOptions["lstOptions ListBox"]
        TemplateSelector["OptionTemplateSelector"]
        okButton["OK Button"]
        cancelButton["Cancel Button"]
        resetButton["Defaults Button"]
    end
    
    subgraph "Option Templates"
        TextTemplate["TextTemplate"]
        FilePathTemplate["FilePathTemplate"]
        NumberDecimalTemplate["NumberDecimalTemplate"]
        NumberHexTemplate["NumberHexTemplate"]
        BooleanTemplate["BooleanTemplate"]
        ChoiceDropdownTemplate["ChoiceDropdownTemplate"]
        ChoiceListTemplate["ChoiceListTemplate"]
    end
    
    lstOptions --> TemplateSelector
    TemplateSelector --> TextTemplate
    TemplateSelector --> FilePathTemplate
    TemplateSelector --> NumberDecimalTemplate
    TemplateSelector --> NumberHexTemplate
    TemplateSelector --> BooleanTemplate
    TemplateSelector --> ChoiceDropdownTemplate
    TemplateSelector --> ChoiceListTemplate
```

The dialog automatically selects the appropriate template for each option type and provides validation with error display. It also supports conditional enabling/disabling of options based on dependencies.

Sources: [Il2CppInspector.GUI.csproj:1-68](), [Il2CppInspector.GUI/PluginManagerDialog.xaml:1-141](), [Il2CppInspector.GUI/PluginManagerDialog.xaml.cs:1-119](), [Il2CppInspector.GUI/PluginConfigurationDialog.xaml:1-227](), [Il2CppInspector.GUI/PluginConfigurationDialog.xaml.cs:1-287]()

## Plugin Option System

The plugin configuration UI is driven by a flexible option system defined by the `IPluginOption` interface and its implementations:

```mermaid
graph TD
    subgraph "Plugin Option Types"
        IPluginOption["IPluginOption Interface"]
        PluginOption["PluginOption<T> Abstract Class"]
        PluginOptionText["PluginOptionText"]
        PluginOptionFilePath["PluginOptionFilePath"]
        PluginOptionBoolean["PluginOptionBoolean"]
        PluginOptionNumber["PluginOptionNumber<T>"]
        PluginOptionChoice["PluginOptionChoice<T>"]
    end
    
    IPluginOption --> PluginOption
    PluginOption --> PluginOptionText
    PluginOption --> PluginOptionFilePath
    PluginOption --> PluginOptionBoolean
    PluginOption --> PluginOptionNumber
    PluginOption --> PluginOptionChoice
```

Each option type corresponds to a specific UI control in the Plugin Configuration Dialog:

| Option Type | UI Control | Purpose |
|-------------|------------|---------|
| `PluginOptionText` | TextBox | Text input |
| `PluginOptionFilePath` | TextBox + Browse Button | File/folder selection |
| `PluginOptionBoolean` | CheckBox | Boolean (true/false) values |
| `PluginOptionNumber<T>` | TextBox | Numeric input (decimal or hex) |
| `PluginOptionChoice<T>` | ComboBox or RadioButtons | Selection from predefined choices |

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:1-304]()

## User Interface Architecture

Both user interfaces are thin wrappers around the core Il2CppInspector engine. The following diagram shows the relationship between the UI components and the core system:

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["CLI Application (Il2CppInspector.CLI)"]
        GUI["GUI Application (Il2CppInspector.GUI)"]
    end
    
    subgraph "Core Processing Layer"
        Inspector["Il2CppInspector"]
        Binary["Il2CppBinary"]
        Metadata["Metadata"]
        TypeModel["TypeModel"]
        AppModel["AppModel"]
    end
    
    subgraph "Plugin System"
        PluginManager["PluginManager"]
        IPlugin["IPlugin Interface"]
        Options["IPluginOption Interface"]
    end
    
    CLI --> Inspector
    GUI --> Inspector
    
    CLI --> PluginManager
    GUI --> PluginManager
    
    PluginManager --> IPlugin
    IPlugin --> Options
    
    Inspector --> Binary
    Inspector --> Metadata
    Inspector --> TypeModel
    TypeModel --> AppModel
```

This architecture ensures that both interfaces provide the same core functionality, with the differences primarily in how users interact with the application.

Sources: [Il2CppInspector.Common/Il2CppInspector.csproj:1-75](), [Il2CppInspector.GUI/Il2CppInspector.GUI.csproj:1-68](), [Il2CppInspector.CLI/Il2CppInspector.CLI.csproj:1-42]()

## Comparison of CLI and GUI

| Feature | CLI | GUI |
|---------|-----|-----|
| Automation | Yes | No |
| Interactive Configuration | Limited | Full |
| Visual Feedback | No | Yes |
| Plugin Management | Command-line arguments | Visual interface |
| Output Selection | Command-line flags | Checkboxes |
| Platform Support | Cross-platform (.NET Core) | Windows-only (WPF) |
| Suitable For | Scripts, CI/CD, advanced users | New users, interactive analysis |

## Summary

Il2CppInspector provides two complementary user interfaces:

1. The CLI interface is ideal for automation, scripting, and integration with other tools, offering a streamlined interface for programmatic use.

2. The GUI interface provides a more user-friendly experience with interactive configuration, visual feedback, and comprehensive plugin management.

Both interfaces leverage the same underlying core engine, ensuring consistent results regardless of which interface is used. The choice between CLI and GUI depends on the specific needs of the user, with the CLI being more suitable for automation and the GUI more appropriate for interactive analysis.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs](Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs)
- [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs](Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs)
- [Il2CppInspector.Common/IL2CPP/ImageScan.cs](Il2CppInspector.Common/IL2CPP/ImageScan.cs)
- [Il2CppInspector.Common/IL2CPP/Metadata.cs](Il2CppInspector.Common/IL2CPP/Metadata.cs)
- [Il2CppInspector.Common/Model/AppMethod.cs](Il2CppInspector.Common/Model/AppMethod.cs)
- [Il2CppInspector.Common/Model/AppModel.cs](Il2CppInspector.Common/Model/AppModel.cs)
- [Il2CppInspector.Common/Model/AppType.cs](Il2CppInspector.Common/Model/AppType.cs)
- [Il2CppInspector.Common/MultiKeyDictionary.cs](Il2CppInspector.Common/MultiKeyDictionary.cs)
- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [README.md](README.md)

</details>



This page describes the central architecture of Il2CppInspector, explaining the major components, data flow, and the relationships between core system elements. For binary and metadata analysis specifics, see [Binary and Metadata Analysis](#2.1). For information about file format readers, see [File Format Readers](#2.2). For details on the plugin system, see [Plugin System](#2.3).

## Overview

Il2CppInspector processes IL2CPP (Intermediate Language to C++) binaries through a pipeline architecture. The system first processes input files (binaries and metadata), analyzes their structure, creates type models representing the original .NET types, and finally generates various outputs such as C# stubs, C++ scaffolding, or Python scripts for disassemblers.

## Core Components

### Main Component Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Inspector["Il2CppInspector"]
        Binary["Il2CppBinary"]
        Meta["Metadata"]
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end
    
    subgraph "Input"
        IL2CPPBin["IL2CPP Binary"]
        MetadataFile["global-metadata.dat"]
        Package["APK/AAB/IPA/XAPK"]
    end
    
    subgraph "Outputs"
        CS["C# Code Stubs"]
        DLL[".NET Assembly Shims"]
        CPP["C++ Scaffolding"]
        PY["Python Scripts"]
        JSON["JSON Metadata"]
    end
    
    Package --> IL2CPPBin & MetadataFile
    IL2CPPBin --> Binary
    MetadataFile --> Meta
    
    Binary & Meta --> Inspector
    Inspector --> TypeMod
    TypeMod --> AppMod
    
    TypeMod --> CS & DLL
    AppMod --> CPP & PY & JSON
    
    Inspector -.-> PluginPoints[Plugin Integration Points]
    Binary -.-> PluginPoints
    Meta -.-> PluginPoints
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:18-30](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:18-37](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:17-24](), [Il2CppInspector.Common/Model/AppModel.cs:21-24]()

### Key Components and Their Responsibilities

1. **Il2CppInspector**: The central coordination class that ties together binary and metadata into a cohesive API.
2. **Il2CppBinary**: Responsible for analyzing the IL2CPP binary file and extracting its structures.
3. **Metadata**: Processes the global-metadata.dat file and extracts type definitions, methods, and other metadata.
4. **TypeModel**: Represents the .NET type system reconstructed from the binary and metadata.
5. **AppModel**: Represents the entire application structure as C++ types and code.

## Data Flow and Processing Pipeline

The core pipeline of Il2CppInspector follows these main processing steps:

```mermaid
flowchart LR
    subgraph "Input Phase"
        IL2CPP["IL2CPP Binary"]
        META["IL2CPP Metadata"]
        PKG["Package Files"]
    end
    
    subgraph "Processing Phase"
        PKG --> Unpacking["Package Extraction"]
        Unpacking --> IL2CPP & META
        
        IL2CPP --> BinAnalysis["Binary Analysis"]
        META --> MetaAnalysis["Metadata Analysis"]
        
        BinAnalysis --> Structures["Binary Structures"]
        MetaAnalysis --> Types["Type Definitions"]
        
        Structures & Types --> TypeModeling["Type Model Creation"]
        TypeModeling --> AppModeling["App Model Creation"]
    end
    
    subgraph "Output Phase"
        TypeModeling --> CSGen["C# Generation"]
        TypeModeling --> DLLGen["DLL Generation"]
        AppModeling --> CPPGen["C++ Generation"]
        AppModeling --> PyGen["Python Generation"]
        AppModeling --> JSONGen["JSON Generation"]
    end
    
    CSGen --> CS["C# Code Stubs"]
    DLLGen --> DLL[".NET Assembly Shims"]
    CPPGen --> CPP["C++ Scaffolding"]
    PyGen --> PY["Python Scripts"]
    JSONGen --> JSON["JSON Metadata"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332](), [Il2CppTests/TestRunner.cs:104-134]()

## Key Classes and Relationships

```mermaid
classDiagram
    class Il2CppInspector {
        +Il2CppBinary Binary
        +Metadata Metadata
        +Dictionary FunctionAddresses
        +List MetadataUsages
        +GetMethodPointer()
        +GetGenericMethodPointer()
        +GetInvokerIndex()
        +GetVTable()
        +LoadFromFile()
        +LoadFromPackage()
    }
    
    class Il2CppBinary {
        +IFileFormatStream Image
        +Metadata Metadata
        +Dictionary APIExports
        +Il2CppCodeRegistration CodeRegistration
        +Il2CppMetadataRegistration MetadataRegistration
        +List TypeReferences
        +Dictionary Modules
        +Load()
        +FindRegistrationStructs()
        +SaveToFile()
    }
    
    class Metadata {
        +Il2CppGlobalMetadataHeader Header
        +Il2CppAssemblyDefinition[] Assemblies
        +Il2CppImageDefinition[] Images
        +Il2CppTypeDefinition[] Types
        +Il2CppMethodDefinition[] Methods
        +Il2CppFieldDefinition[] Fields
        +Dictionary Strings
        +FromStream()
        +Initialize()
        +SaveToFile()
    }
    
    class TypeModel {
        +Il2CppInspector Package
        +List Assemblies
        +Dictionary TypesByDefinitionIndex
        +Dictionary TypesByReferenceIndex
        +List MethodsByDefinitionIndex
        +GetType()
        +GetMetadataUsageType()
        +GetMetadataUsageMethod()
    }
    
    class AppModel {
        +CppTypeCollection CppTypeCollection
        +List DependencyOrderedCppTypes
        +MultiKeyDictionary Methods
        +MultiKeyDictionary Types
        +Dictionary Strings
        +TypeModel TypeModel
        +List Exports
        +Build()
        +GetAddressMap()
    }
    
    Il2CppInspector --> Il2CppBinary : Contains
    Il2CppInspector --> Metadata : Contains
    Il2CppBinary --> Metadata : References
    TypeModel --> Il2CppInspector : References as Package
    AppModel --> TypeModel : Contains
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:18-67](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:18-87](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:17-53](), [Il2CppInspector.Common/Model/AppModel.cs:21-69]()

## Loading and Processing Sequence

The following diagram illustrates the sequence of operations when loading and processing an IL2CPP application:

```mermaid
sequenceDiagram
    participant Client
    participant Il2CppInspector
    participant Metadata
    participant Il2CppBinary
    participant TypeModel
    participant AppModel
    participant OutputGenerator
    
    Client->>Il2CppInspector: LoadFromFile/LoadFromPackage
    Il2CppInspector->>Metadata: FromStream(metadataStream)
    Metadata-->>Il2CppInspector: metadata
    
    Il2CppInspector->>Il2CppBinary: Load(stream, metadata)
    Il2CppBinary->>Il2CppBinary: FindRegistrationStructs
    Il2CppBinary->>Il2CppBinary: PrepareMetadata
    Il2CppBinary-->>Il2CppInspector: binary
    
    Il2CppInspector->>Il2CppInspector: new Il2CppInspector(binary, metadata)
    Il2CppInspector->>Il2CppInspector: Process field/parameter default values
    Il2CppInspector->>Il2CppInspector: Build metadata usages
    Il2CppInspector-->>Client: inspectors
    
    Client->>TypeModel: new TypeModel(inspector)
    TypeModel->>TypeModel: Build type model
    TypeModel-->>Client: typeModel
    
    Client->>AppModel: new AppModel(typeModel)
    AppModel->>AppModel: Build()
    AppModel-->>Client: appModel
    
    Client->>OutputGenerator: Generate(typeModel/appModel)
    OutputGenerator-->>Client: output files
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:136-157](), [Il2CppTests/TestRunner.cs:103-195]()

## Data Structures

The core architecture processes several key data structures that represent different aspects of an IL2CPP application:

### Binary Structures

* **Il2CppCodeRegistration**: Contains pointers to method implementations, invokers, and generic method tables
* **Il2CppMetadataRegistration**: Contains pointers to type references, field offsets, and other metadata
* **Il2CppCodeGenModule**: Represents a module in the IL2CPP binary with method pointers and invoker indices

### Metadata Structures

* **Il2CppGlobalMetadataHeader**: Header containing offsets to various metadata sections
* **Il2CppTypeDefinition**: Represents a .NET type definition
* **Il2CppMethodDefinition**: Represents a .NET method definition
* **Il2CppFieldDefinition**: Represents a .NET field definition
* **Il2CppPropertyDefinition**: Represents a .NET property definition
* **Il2CppEventDefinition**: Represents a .NET event definition

### Model Structures

* **TypeInfo**: Reflection representation of a .NET type
* **MethodInfo**: Reflection representation of a .NET method
* **AppType**: Combined IL2CPP/C++ representation of a type
* **AppMethod**: Combined IL2CPP/C++ representation of a method
* **CppType**: C++ representation of a type

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:35-62](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:30-91](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:19-45](), [Il2CppInspector.Common/Model/AppType.cs:13-49](), [Il2CppInspector.Common/Model/AppMethod.cs:13-43]()

## Binary Analysis Process

The following diagram illustrates how Il2CppInspector analyzes an IL2CPP binary:

```mermaid
flowchart TD
    Start["Load Binary"] --> DetectFormat["Detect File Format"]
    
    DetectFormat --> LoadBinary["Load Binary Image"]
    LoadBinary --> FindRegistration["Find Registration Structures"]
    
    FindRegistration --> Symbols["Try Symbol Table Lookup"]
    Symbols --> |"Found"| UseSymbols["Use Symbol Table"]
    Symbols --> |"Not Found"| CodeAnalysis["Try Code Analysis"]
    
    CodeAnalysis --> |"Found"| UseCode["Use Code Heuristics"]
    CodeAnalysis --> |"Not Found"| DataAnalysis["Try Data Heuristics"]
    
    DataAnalysis --> |"Found"| UseData["Use Data Heuristics"]
    DataAnalysis --> |"Not Found"| Fail["Analysis Failed"]
    
    UseSymbols & UseCode & UseData --> PrepMeta["Prepare Metadata"]
    
    PrepMeta --> ReadCode["Read CodeRegistration"]
    PrepMeta --> ReadMeta["Read MetadataRegistration"]
    
    ReadCode & ReadMeta --> ExtractData["Extract Binary Data"]
    
    ExtractData --> ProcessBinary["Process Binary Complete"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:136-407](), [Il2CppInspector.Common/IL2CPP/ImageScan.cs:16-219]()

## Metadata Processing

The metadata processing flow includes:

```mermaid
flowchart TD
    Start["Load Metadata"] --> ReadHeader["Read Metadata Header"]
    ReadHeader --> ValidateHeader["Validate Header"]
    ValidateHeader --> DetectVersion["Detect Metadata Version"]
    
    DetectVersion --> ReadMetadataArrays["Read Metadata Arrays"]
    ReadMetadataArrays --> ReadStrings["Read String Table"]
    ReadStrings --> ReadStringLiterals["Read String Literals"]
    
    ReadStringLiterals --> ProcessMetadata["Process Metadata Complete"]
    
    Plugin1["Plugin Pre-Process Hook"] -.-> ReadHeader
    ProcessMetadata -.-> Plugin2["Plugin Post-Process Hook"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Metadata.cs:71-205]()

## Integration with Other Subsystems

The core architecture integrates with several other subsystems:

### File Format Readers

The binary analysis process uses various file format readers to handle different types of IL2CPP binaries:

* **PEReader**: For Windows DLLs and executables
* **ElfReader**: For Android and Linux shared objects
* **MachOReader**: For iOS and macOS applications
* **APKReader**: For Android application packages
* **AABReader**: For Android App Bundles

### Plugin System

The core architecture provides several integration points for plugins:

* **LoadPipelineStarting**: Called at the start of the loading process
* **PreProcessMetadata**: Called before processing metadata
* **PostProcessMetadata**: Called after processing metadata
* **PreProcessImage**: Called before processing the binary image
* **PostProcessImage**: Called after processing the binary image
* **PreProcessBinary**: Called before processing the binary data
* **PostProcessBinary**: Called after processing the binary data
* **PostProcessPackage**: Called after the entire package has been processed

### Output Generators

The core model feeds into various output generators:

* **CSharpCodeStubs**: Generates C# code stubs from the TypeModel
* **AssemblyShims**: Generates .NET assembly shims from the TypeModel
* **CppScaffolding**: Generates C++ scaffolding from the AppModel
* **PythonScript**: Generates Python scripts for disassemblers from the AppModel
* **JSONMetadata**: Generates JSON metadata from the AppModel

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:404-501](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:287-406](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:74-204](), [Il2CppTests/TestRunner.cs:141-192]()

## Memory Management

The core architecture uses a mix of memory management strategies:

| Component | Memory Management | Notes |
|-----------|-------------------|-------|
| Il2CppInspector | References to pre-loaded structures | Central coordination point |
| Il2CppBinary | Stream-based reading with mapped objects | Minimizes memory usage for large binaries |
| Metadata | Complete in-memory model | Metadata is typically smaller than binaries |
| TypeModel | In-memory reflection model | Built on-demand from Il2CppInspector |
| AppModel | In-memory C++ type model | Built on-demand from TypeModel |

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:257-269](), [Il2CppInspector.Common/Model/AppModel.cs:104-117]()

## Version Handling

Il2CppInspector supports multiple versions of IL2CPP, from Unity 5.3.0 onwards. The core architecture includes version detection and adaptation:

* **Metadata Version Detection**: Automatically detects the metadata version from the header
* **Binary Version Detection**: May infer the binary version from metadata, or use provided Unity version
* **Version-Specific Structures**: Adjusts field layouts and processing based on detected version
* **Unity Version Targeting**: AppModel can target specific Unity versions for accurate C++ representation

Sources: [Il2CppInspector.Common/IL2CPP/Metadata.cs:96-119](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:279-344](), [Il2CppInspector.Common/Model/AppModel.cs:142-148]()

## MultiKeyDictionary

The core architecture uses `MultiKeyDictionary<K, L, V>` to create bidirectional mappings between different representations of the same entity:

* **Types.Add(TypeInfo, CppComplexType, AppType)**: Maps .NET types to their C++ representation
* **Methods.Add(MethodBase, CppFnPtrType, AppMethod)**: Maps .NET methods to their C++ representation
* **AvailableAPIs.Add(string, ulong, CppFnPtrType)**: Maps API names to their addresses and types

This allows querying by either key type, facilitating cross-referencing between .NET and C++ entities.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:43-47](), [Il2CppInspector.Common/Model/AppModel.cs:165-174](), [Il2CppInspector.Common/Model/AppModel.cs:187-198](), [Il2CppInspector.Common/MultiKeyDictionary.cs:24-326]()

## Summary

The core architecture of Il2CppInspector consists of a pipeline that processes IL2CPP binaries and metadata, reconstructs the original .NET type system, and provides various outputs for reverse engineering. The key components (Il2CppInspector, Il2CppBinary, Metadata, TypeModel, and AppModel) work together to provide a comprehensive analysis of IL2CPP applications.

---

# Page: Binary and Metadata Analysis

# Binary and Metadata Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs](Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs)
- [Il2CppInspector.Common/IL2CPP/Il2CppBinaryClasses.cs](Il2CppInspector.Common/IL2CPP/Il2CppBinaryClasses.cs)
- [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs](Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs)
- [Il2CppInspector.Common/IL2CPP/ImageScan.cs](Il2CppInspector.Common/IL2CPP/ImageScan.cs)
- [Il2CppInspector.Common/IL2CPP/Metadata.cs](Il2CppInspector.Common/IL2CPP/Metadata.cs)
- [Il2CppInspector.Common/IL2CPP/MetadataClasses.cs](Il2CppInspector.Common/IL2CPP/MetadataClasses.cs)
- [Il2CppInspector.Common/Reflection/MethodInvoker.cs](Il2CppInspector.Common/Reflection/MethodInvoker.cs)

</details>



This document explains how Il2CppInspector analyzes IL2CPP binaries and metadata files to extract type information, methods, fields, and other essential data needed for reverse engineering. The binary analysis focuses on understanding the structure of IL2CPP-compiled executables, while metadata analysis processes the accompanying global-metadata.dat file. Together, they provide a complete representation of the original .NET assemblies.

For information about file format readers used to load different binary formats, see [File Format Readers](#2.2).

## Overview of Binary and Metadata Analysis

The analysis of IL2CPP-compiled applications involves processing two primary components:

1. **IL2CPP Binary** - The compiled executable file (PE, ELF, MachO) containing the native code
2. **Metadata File** - The global-metadata.dat file containing type definitions and other metadata

Il2CppInspector processes both components in parallel to build a complete representation of the original .NET assemblies and types.

```mermaid
flowchart TB
    subgraph "Input"
        IL2CPP["IL2CPP Binary"]
        META["global-metadata.dat"]
    end

    subgraph "Analysis Components"
        BIN["Il2CppBinary"]
        MD["Metadata"]
        INSP["Il2CppInspector"]
    end

    subgraph "Output Models"
        TM["TypeModel"]
        AM["AppModel"]
    end

    IL2CPP --> BIN
    META --> MD
    BIN --> INSP
    MD --> INSP
    INSP --> TM
    TM --> AM
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:18-428](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:17-249](), [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:18-634]()

## Metadata Analysis

### Structure and Loading Process

The Metadata class loads and processes the global-metadata.dat file, which contains comprehensive information about types, methods, fields, properties, and other IL2CPP structures. This file follows a specific format with a header containing offsets to various data sections.

```mermaid
classDiagram
    class Metadata {
        +Il2CppGlobalMetadataHeader Header
        +Il2CppAssemblyDefinition[] Assemblies
        +Il2CppImageDefinition[] Images
        +Il2CppTypeDefinition[] Types
        +Il2CppMethodDefinition[] Methods
        +Il2CppParameterDefinition[] Params
        +Il2CppFieldDefinition[] Fields
        +Dictionary~int,string~ Strings
        +Initialize()
        +FromStream(MemoryStream)
        +SaveToFile(string)
    }

    class Il2CppGlobalMetadataHeader {
        +uint signature
        +int version
        +int stringLiteralOffset
        +int stringOffset
        +int eventsOffset
        +int propertiesOffset
        +int methodsOffset
        +int fieldsOffset
        +int typeDefinitionsOffset
        +int imagesOffset
        +int assembliesOffset
    }
```

Sources: [Il2CppInspector.Common/IL2CPP/Metadata.cs:17-249](), [Il2CppInspector.Common/IL2CPP/MetadataClasses.cs:36-156]()

### Loading and Initialization Process

The metadata loading process follows these steps:

1. Read the header to verify the file signature and determine the metadata version
2. Adjust object versioning based on the metadata version
3. Read all sections using offsets provided in the header
4. Process strings and string literals
5. Apply pre-processing and post-processing plugins

```mermaid
flowchart TB
    Start["FromStream()"] --> ReadHeader["Read Metadata Header"]
    ReadHeader --> CheckSignature{"Check Signature"}
    CheckSignature -- "Valid" --> SetVersion["Set Version"]
    CheckSignature -- "Invalid" --> Error["Throw Exception"]
    SetVersion --> ReadSections["Read All Metadata Sections"]
    ReadSections --> ReadStrings["Process Strings & String Literals"]
    ReadStrings --> ProcessPlugins["Apply Plugin Hooks"]
    ProcessPlugins --> Complete["Return Metadata Object"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Metadata.cs:56-205]()

### Version Detection and Compatibility

Il2CppInspector supports metadata versions from 16 to 27, corresponding to different Unity versions. The metadata version determines the structure of various components and which fields are present.

| Metadata Version | Unity Version     | Notable Changes                                    |
|------------------|-------------------|---------------------------------------------------|
| 15               | Unity 5.2.0       | Initial supported version                          |
| 16               | Unity 5.3.0       | Added images and assemblies                        |
| 19               | Unity 5.3.2       | Added metadata usages                              |
| 21               | Unity 5.3.5       | Added attribute info                               |
| 22               | Unity 5.5.0       | Added virtual call parameters                      |
| 24               | Unity 2017.1.0    | Changed custom attribute storage                   |
| 24.2             | Unity 2019.1.0    | Added code gen modules                             |
| 27               | Unity 2020.2.0    | Changed metadata usage approach                    |

Sources: [Il2CppInspector.Common/IL2CPP/MetadataClasses.cs:12-33](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:89-119]()

## Binary Analysis

### Structure and Key Components

The `Il2CppBinary` class is responsible for analyzing the IL2CPP executable. It locates and extracts key structures needed to understand the compiled code.

```mermaid
classDiagram
    class Il2CppBinary {
        +IFileFormatStream Image
        +Metadata Metadata
        +Il2CppCodeRegistration CodeRegistration
        +Il2CppMetadataRegistration MetadataRegistration
        +Dictionary~string,ulong~ APIExports
        +List~Il2CppType~ TypeReferences
        +ulong[] GlobalMethodPointers
        +Dictionary~Il2CppCodeGenModule,ulong[]~ ModuleMethodPointers
        +Load(IFileFormatStream, Metadata)
        +FindRegistrationStructs(Metadata)
        +SaveToFile(string)
    }

    class Il2CppCodeRegistration {
        +ulong methodPointersCount
        +ulong pmethodPointers
        +ulong reversePInvokeWrapperCount
        +ulong reversePInvokeWrappers
        +ulong genericMethodPointersCount
        +ulong genericMethodPointers
        +ulong invokerPointersCount
        +ulong invokerPointers
        +ulong codeGenModulesCount
        +ulong pcodeGenModules
    }

    class Il2CppMetadataRegistration {
        +long genericClassesCount
        +ulong genericClasses
        +long genericInstsCount
        +ulong genericInsts
        +long typesCount
        +ulong ptypes
        +long fieldOffsetsCount
        +ulong pfieldOffsets
        +ulong metadataUsagesCount
        +ulong metadataUsages
    }
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:18-428](), [Il2CppInspector.Common/IL2CPP/Il2CppBinaryClasses.cs:13-140]()

### Finding Registration Structures

A critical part of binary analysis is locating the `Il2CppCodeRegistration` and `Il2CppMetadataRegistration` structures. The system uses three strategies to find these structures:

1. **Symbol Table Lookup** - Searches for `g_CodeRegistration` and `g_MetadataRegistration` symbols
2. **Code Analysis** - Analyzes initialization functions to locate the structures
3. **Data Heuristics** - Uses metadata to identify data patterns that match the expected structures

```mermaid
flowchart TB
    Start["FindRegistrationStructs()"] --> Symbols["Try Symbol Table Lookup"]
    Symbols --> CheckSymbols{"Symbols Found?"}
    CheckSymbols -- "Yes" --> Done["Return Structures"]
    CheckSymbols -- "No" --> Code["Try Code Analysis"]
    Code --> CheckCode{"Code Match?"}
    CheckCode -- "Yes" --> Done
    CheckCode -- "No" --> Data["Try Data Heuristics"]
    Data --> CheckData{"Data Match?"}
    CheckData -- "Yes" --> Done
    CheckData -- "No" --> Fail["Return Null"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:167-213](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:215-233](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:235-247](), [Il2CppInspector.Common/IL2CPP/ImageScan.cs:17-219]()

### Image Scanning for Data Heuristics

When symbols and code analysis fail, `ImageScan` provides heuristic algorithms to locate the registration structures by analyzing data patterns in the binary. This involves searching for known strings and following pointer chains to locate the structures.

```mermaid
flowchart TB
    Start["ImageScan()"] --> IsVersion24{"Version >= 24.2?"}
    IsVersion24 -- "Yes" --> FindMscorlib["Find 'mscorlib.dll' String"]
    IsVersion24 -- "No" --> FindMethodCount["Find Method Count"]
    
    FindMscorlib --> FollowPointers["Follow Pointer Chain"]
    FollowPointers --> ValidateModules["Validate Module Count"]
    ValidateModules --> FindMetadata["Find MetadataRegistration"]
    
    FindMethodCount --> MatchAttributes["Match Custom Attribute Count"]
    MatchAttributes --> FindMetadata
    
    FindMetadata --> ValidateTypes["Match Type Definition Count"]
    ValidateTypes --> Done["Return Structure Addresses"]
```

Sources: [Il2CppInspector.Common/IL2CPP/ImageScan.cs:81-218]()

## Integration of Binary and Metadata

### The Il2CppInspector Class

The `Il2CppInspector` class integrates the binary and metadata analyses to provide a unified view of the IL2CPP application. It ties together all the information needed for further processing.

```mermaid
classDiagram
    class Il2CppInspector {
        +Il2CppBinary Binary
        +Metadata Metadata
        +Dictionary~ulong,ulong~ FunctionAddresses
        +List~MetadataUsage~ MetadataUsages
        +Il2CppTypeDefinition[] TypeDefinitions
        +Il2CppMethodDefinition[] Methods
        +Il2CppFieldDefinition[] Fields
        +List~long~ FieldOffsets
        +List~Il2CppType~ TypeReferences
        +Il2CppInspector(Il2CppBinary, Metadata)
        +LoadFromFile(string, string)
        +LoadFromStream(Stream, MemoryStream)
        +LoadFromPackage(IEnumerable~string~)
    }
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:18-333]()

### Loading Process Flow

The overall loading process involves several steps to go from input files to a complete IL2CPP representation:

```mermaid
flowchart TB
    Start["LoadFromFile()"] --> LoadMeta["Load Metadata"]
    LoadMeta --> LoadBinary["Load Binary"]
    LoadBinary --> FindStructs["Find Registration Structures"]
    FindStructs --> CreateInspector["Create Il2CppInspector"]
    CreateInspector --> ProcessDefaults["Process Default Values"]
    ProcessDefaults --> BuildOffsets["Build Field Offsets"]
    BuildOffsets --> CollectFunctions["Collect Function Pointers"]
    CollectFunctions --> BuildUsages["Build Metadata Usages"]
    BuildUsages --> Complete["Return Il2CppInspector"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:547-627](), [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332]()

## Method Invokers and Function Pointers

A key part of understanding IL2CPP binaries is identifying method implementations and their invokers. Method invokers are functions that allow calling methods with different signatures using a consistent interface.

```mermaid
classDiagram
    class MethodInvoker {
        +int Index
        +Il2CppInspector Package
        +tuple VirtualAddress
        +bool IsStatic
        +TypeInfo ReturnType
        +TypeInfo[] ParameterTypes
        +GetMethodBody()
        +GetSignature(UnityVersion)
    }
```

Sources: [Il2CppInspector.Common/Reflection/MethodInvoker.cs:18-73](), [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:334-372](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:62-81]()

## Metadata Usage References

Metadata usage references connect runtime data structures to their metadata definitions. They're essential for mapping between native code and high-level types/methods.

There are two approaches to finding metadata usages depending on the Unity version:

1. **Pre-Unity 2020.2** (metadata < v27): Metadata usages are stored in tables in the binary
2. **Unity 2020.2+** (metadata >= v27): Metadata usages are initialized at runtime and must be detected using heuristics

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:129-219]()

## Summary

The Binary and Metadata Analysis components form the foundation of Il2CppInspector's capability to reverse engineer IL2CPP applications. By parsing both the binary executable and the metadata file, the system builds a comprehensive representation of the original .NET assemblies, enabling further analysis and code generation.

The analysis deals with multiple versions of Unity's IL2CPP compiler, adapting to structural changes between versions. The system employs several strategies to locate critical data structures, ensuring robustness across different IL2CPP outputs.

---

# Page: File Format Readers

# File Format Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/FileFormatStreams/AABReader.cs](Il2CppInspector.Common/FileFormatStreams/AABReader.cs)
- [Il2CppInspector.Common/FileFormatStreams/APKReader.cs](Il2CppInspector.Common/FileFormatStreams/APKReader.cs)
- [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs](Il2CppInspector.Common/FileFormatStreams/ElfReader.cs)
- [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs](Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs)
- [Il2CppInspector.Common/FileFormatStreams/FormatLayouts/Elf.cs](Il2CppInspector.Common/FileFormatStreams/FormatLayouts/Elf.cs)
- [Il2CppInspector.Common/FileFormatStreams/FormatLayouts/MachO.cs](Il2CppInspector.Common/FileFormatStreams/FormatLayouts/MachO.cs)
- [Il2CppInspector.Common/FileFormatStreams/FormatLayouts/PE.cs](Il2CppInspector.Common/FileFormatStreams/FormatLayouts/PE.cs)
- [Il2CppInspector.Common/FileFormatStreams/FormatLayouts/SElf.cs](Il2CppInspector.Common/FileFormatStreams/FormatLayouts/SElf.cs)
- [Il2CppInspector.Common/FileFormatStreams/FormatLayouts/UB.cs](Il2CppInspector.Common/FileFormatStreams/FormatLayouts/UB.cs)
- [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs](Il2CppInspector.Common/FileFormatStreams/MachOReader.cs)
- [Il2CppInspector.Common/FileFormatStreams/PEReader.cs](Il2CppInspector.Common/FileFormatStreams/PEReader.cs)
- [Il2CppInspector.Common/FileFormatStreams/ProcessMapReader.cs](Il2CppInspector.Common/FileFormatStreams/ProcessMapReader.cs)
- [Il2CppInspector.Common/FileFormatStreams/UBReader.cs](Il2CppInspector.Common/FileFormatStreams/UBReader.cs)
- [Il2CppInspector.Common/ULEB128.cs](Il2CppInspector.Common/ULEB128.cs)
- [Il2CppTests/TestAppModelQueries.cs](Il2CppTests/TestAppModelQueries.cs)

</details>



## Introduction

File Format Readers are a core component of the Il2CppInspector architecture that handle the parsing and interpretation of various binary file formats containing IL2CPP compiled code. These readers provide a unified interface for accessing binary data from different platforms and package formats, abstracting away the complexities of the underlying file structures.

This document focuses specifically on the implementation and usage of the file format readers themselves. For information about how these readers interact with metadata analysis, refer to [Binary and Metadata Analysis](#2.1).

Sources: [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:16-123]()

## Architecture Overview

File Format Readers in Il2CppInspector are built around a common interface hierarchy that allows for polymorphic handling of different binary formats while providing a consistent API for the rest of the system.

### Interface Hierarchy

```mermaid
classDiagram
    class "IFileFormatStream" {
        +Version: double
        +Length: long
        +NumImages: uint
        +DefaultFilename: string
        +IsModified: bool
        +Images: IEnumerable~IFileFormatStream~
        +Format: string
        +Arch: string
        +Bits: int
        +GlobalOffset: ulong
        +ImageBase: ulong
        +this[uint index]: IFileFormatStream
        +TryNextLoadStrategy(): IEnumerable~IFileFormatStream~
        +GetSymbolTable(): Dictionary~string,Symbol~
        +GetFunctionTable(): uint[]
        +GetExports(): IEnumerable~Export~
        +GetSections(): IEnumerable~Section~
        +MapVATR(ulong): uint
        +MapFileOffsetToVA(uint): ulong
        +Read/Write methods...
    }
    
    class "FileFormatStream~T~" {
        #LoadOptions: LoadOptions
        #StatusUpdate(string)
        +static Load(Stream, LoadOptions, EventHandler): T
        #Init(): bool
    }
    
    class "IElfReader" {
        +GetPLTAddress(): uint
    }
    
    class "ElfReader32" {
        +Bits: 32
        #ArchClass: ELFCLASS32
    }
    
    class "ElfReader64" {
        +Bits: 64
        #ArchClass: ELFCLASS64
    }
    
    class "PEReader" {
        +Format: "PE32" or "PE32+"
        +GetFunctionTable(): uint[]
    }
    
    class "MachOReader32" {
        +Bits: 32
    }
    
    class "MachOReader64" {
        +Bits: 64
    }
    
    class "APKReader" {
        +this[uint]: IFileFormatStream
    }
    
    class "AABReader" {
        +this[uint]: IFileFormatStream
    }
    
    class "ProcessMapReader" {
        +this[uint]: IFileFormatStream
    }
    
    class "UBReader" {
        +this[uint]: IFileFormatStream
    }
    
    IFileFormatStream <|-- FileFormatStream~T~
    FileFormatStream~T~ <|-- ElfReader32
    FileFormatStream~T~ <|-- ElfReader64
    FileFormatStream~T~ <|-- PEReader
    FileFormatStream~T~ <|-- MachOReader32
    FileFormatStream~T~ <|-- MachOReader64
    FileFormatStream~T~ <|-- APKReader
    FileFormatStream~T~ <|-- AABReader
    FileFormatStream~T~ <|-- ProcessMapReader
    FileFormatStream~T~ <|-- UBReader
    IFileFormatStream <|-- IElfReader
    IElfReader <|-- ElfReader32
    IElfReader <|-- ElfReader64
```

Sources: [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:17-124](), [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:18-22]()

### Common Interface

The base interface `IFileFormatStream` defines the common functionality that all file format readers must implement:

1. **File Information**: Properties like `Format`, `Arch`, `Bits`, and `NumImages`
2. **Memory Mapping**: Methods to convert between virtual addresses and file offsets
3. **Binary Access**: Methods to read and write data with proper endianness handling
4. **Symbol Information**: Methods to retrieve symbol tables, function tables, and exports
5. **Section Information**: Methods to get section details including memory ranges and attributes

The `FileFormatStream<T>` abstract base class provides common implementation of many interface methods and establishes the foundation for concrete reader classes.

Sources: [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:17-124](), [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:163-319]()

### Loading Mechanism

File format readers are loaded using a factory method pattern through the static `FileFormatStream.Load()` method, which tries each available reader until one successfully parses the file:

```mermaid
flowchart TD
    subgraph "Loading Process"
        Start["Load Binary File"]
        TryReader["Try Next Reader"]
        InitReader["Initialize Reader"]
        PreProcess["PreProcessImage (Plugin Hook)"]
        PostProcess["PostProcessImage (Plugin Hook)"]
        Success["Return Loaded Reader"]
        Fail["Return null"]
        
        Start --> PreProcess
        PreProcess --> TryReader
        TryReader --> InitReader
        InitReader -- "Init() returns true" --> PostProcess
        PostProcess --> Success
        InitReader -- "Init() returns false" --> TryMore{"More readers?"}
        TryMore -- Yes --> TryReader
        TryMore -- No --> Fail
    end
```

Sources: [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:124-161]()

## Supported File Formats

Il2CppInspector supports multiple file formats across different platforms:

### Binary Executable Formats

| Format | Class | Description | Target Platform |
|--------|-------|-------------|----------------|
| ELF | `ElfReader32`/`ElfReader64` | Executable and Linkable Format | Linux, Android |
| PE | `PEReader` | Portable Executable | Windows |
| Mach-O | `MachOReader32`/`MachOReader64` | Mach Object | macOS, iOS |
| Universal Binary | `UBReader` | Apple multiarchitecture format | macOS, iOS |

### Package Formats

| Format | Class | Description |
|--------|-------|-------------|
| APK | `APKReader` | Android Package |
| AAB | `AABReader` | Android App Bundle |
| Process Map | `ProcessMapReader` | Linux memory dump with mapping information |

Sources: [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs](), [Il2CppInspector.Common/FileFormatStreams/UBReader.cs](), [Il2CppInspector.Common/FileFormatStreams/APKReader.cs](), [Il2CppInspector.Common/FileFormatStreams/AABReader.cs](), [Il2CppInspector.Common/FileFormatStreams/ProcessMapReader.cs]()

## ELF Readers

The ELF (Executable and Linkable Format) readers handle Linux and Android binaries. Il2CppInspector provides separate implementations for 32-bit and 64-bit ELF files.

### Architecture

```mermaid
classDiagram
    class "ElfReader~TWord, TPHdr, TSym, TReader, TConvert~" {
        +GetSection(Elf): elf_shdr~TWord~
        +GetSections(Elf): IEnumerable~elf_shdr~
        +GetProgramHeader(Elf): TPHdr
        +GetDynamicEntry(Elf): elf_dynamic~TWord~
        #Init(): bool
        -processSymbols()
        -rebase(TWord)
    }
    
    class "ElfReader32" {
        +Bits: 32
        #ArchClass: ELFCLASS32
        #WriteWord(uint)
    }
    
    class "ElfReader64" {
        +Bits: 64
        #ArchClass: ELFCLASS64
        #WriteWord(ulong)
    }
    
    class "ElfReloc" {
        +Type: Elf
        +Offset: TWord
        +Addend: TWord?
        +SymbolTable: TWord
        +SymbolIndex: TWord
        +GetRelocType: Func~TWord,Elf~
        +GetSymbolIndex: Func~TWord,TWord~
    }
    
    ElfReader~TWord, TPHdr, TSym, TReader, TConvert~ <|-- ElfReader32
    ElfReader~TWord, TPHdr, TSym, TReader, TConvert~ <|-- ElfReader64
    ElfReader~TWord, TPHdr, TSym, TReader, TConvert~ *-- ElfReloc
```

Sources: [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:24-48]()

### Key Features

1. **Program and Section Headers**: ELF readers interpret both the Program Header Table (PHT) and Section Header Table (SHT) for comprehensive binary analysis.

2. **Symbol Resolution**: The readers can process symbol tables to resolve function and data references:
   ```
   ElfReader.GetSymbolTable() → Dictionary<string, Symbol>
   ElfReader.GetExports() → IEnumerable<Export>
   ```

3. **Relocation Processing**: Handles different types of relocations including ABS32, REL32, COPY, GLOB_DAT, and JUMP_SLOT for multiple architectures.

4. **Memory Mapping**: Maps between virtual addresses (as they would appear in memory during execution) and file offsets:
   ```
   MapVATR(ulong address) → uint fileOffset
   MapFileOffsetToVA(uint offset) → ulong address
   ```

5. **Memory Image Support**: Can load memory dumps with proper rebasing to the original image base address.

Sources: [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:346-458](), [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:476-507](), [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:512-527]()

## PE Reader

The PE (Portable Executable) reader handles Windows binaries, supporting both 32-bit (PE32) and 64-bit (PE32+) formats.

### Architecture

```mermaid
classDiagram
    class "PEReader" {
        -COFFHeader coff
        -IPEOptHeader pe
        -PESection[] sections
        -uint pFuncTable
        -bool mightBePacked
        +Format: "PE32" or "PE32+"
        +Arch: string
        +Bits: 32 or 64
        +ImageBase: ulong
        #Init(): bool
        -load(): void
        +GetFunctionTable(): uint[]
        +GetExports(): IEnumerable~Export~
        +MapVATR(ulong): uint
        +MapFileOffsetToVA(uint): ulong
    }
    
    class "COFFHeader" {
        +Machine: ushort
        +NumberOfSections: ushort
        +SizeOfOptionalHeader: ushort
    }
    
    class "IPEOptHeader" {
        +ExpectedMagic: PE
        +Magic: ushort
        +ImageBase: ulong
        +BaseOfCode: uint
        +DataDirectory: RvaEntry[]
    }
    
    class "PESection" {
        +Name: string
        +VirtualAddress: uint
        +VirtualSize: uint
        +PointerToRawData: uint
        +SizeOfRawData: uint
        +Characteristics: uint
    }
    
    PEReader *-- COFFHeader
    PEReader *-- IPEOptHeader
    PEReader *-- PESection
```

Sources: [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:20-285](), [Il2CppInspector.Common/FileFormatStreams/FormatLayouts/PE.cs:13-172]()

### Key Features

1. **Packed Executable Handling**: The PE reader can detect and attempt to unpack protected executables:
   ```
   TryNextLoadStrategy() → IEnumerable<IFileFormatStream>
   ```

2. **Export Directory Analysis**: Can extract exported functions and their addresses:
   ```
   GetExports() → IEnumerable<Export>
   ```

3. **Function Table Extraction**: Locates the function pointers in the binary for later analysis:
   ```
   GetFunctionTable() → uint[]
   ```

4. **Section Management**: Provides details about executable sections, data sections, and BSS (uninitialized data) sections:
   ```
   GetSections() → IEnumerable<Section>
   ```

5. **Address Conversion**: Maps between relative virtual addresses (RVAs) and file offsets:
   ```
   MapVATR(ulong rva) → uint fileOffset
   MapFileOffsetToVA(uint offset) → ulong rva
   ```

Sources: [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:202-213](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:230-254](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:215-228](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:271-284](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:256-269]()

## Mach-O Readers

The Mach-O (Mach Object) readers handle macOS and iOS binaries, supporting both 32-bit and 64-bit formats.

### Architecture

```mermaid
classDiagram
    class "MachOReader~TWord, TReader, TConvert~" {
        -TConvert conv
        -MachOHeader~TWord~ header
        -List~MachOSection~ machoSections
        -List~Section~ sections
        -Dictionary~string,Symbol~ symbolTable
        -MachOSection~TWord~ funcTab
        -MachOSymtabCommand symTab
        -List~Export~ exports
        +Format: string
        +Arch: string
        #Init(): bool
        -loadExportTrie(uint, uint, string)
        -processSymbols()
        +GetFunctionTable(): uint[]
        +GetSymbolTable(): Dictionary~string,Symbol~
        +GetExports(): IEnumerable~Export~
        +GetSections(): IEnumerable~Section~
    }
    
    class "MachOReader32" {
        +Bits: 32
        #checkMagicLE(MachO): bool
        #checkMagicBE(MachO): bool
        #lc_Segment: MachO.LC_SEGMENT
        +MapVATR(ulong): uint
        +MapFileOffsetToVA(uint): ulong
    }
    
    class "MachOReader64" {
        +Bits: 64
        #checkMagicLE(MachO): bool
        #checkMagicBE(MachO): bool
        #lc_Segment: MachO.LC_SEGMENT_64
        +MapVATR(ulong): uint
        +MapFileOffsetToVA(uint): ulong
    }
    
    MachOReader~TWord, TReader, TConvert~ <|-- MachOReader32
    MachOReader~TWord, TReader, TConvert~ <|-- MachOReader64
```

Sources: [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:16-54](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:58-300]()

### Key Features

1. **Load Commands Processing**: Handles various Mach-O load commands to extract information:
   - Segments and sections
   - Symbol tables
   - Dynamic linking information
   - Encryption information

2. **Export Trie Traversal**: Recursively traverses the export trie to build a list of exported symbols:
   ```
   loadExportTrie(uint trieOffset, uint nodeOffset, string partialSymbol)
   ```

3. **Symbol Processing**: Processes both debugging and non-debugging symbols:
   ```
   processSymbols()
   ```

4. **FairPlay DRM Detection**: Detects and reports if the binary is encrypted with FairPlay DRM.

5. **Endianness Support**: Can handle both little-endian and big-endian Mach-O files.

Sources: [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:108-180](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:203-245](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:247-290](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:170-174](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:94-97]()

## Package Format Readers

Il2CppInspector supports several package formats that can contain IL2CPP binaries.

### APK and AAB Readers

APK (Android Package) and AAB (Android App Bundle) readers extract libil2cpp.so binaries from Android application packages.

```mermaid
flowchart TD
    subgraph "APK/AAB Processing"
        Start["Load APK/AAB file"]
        CheckZip["Check ZIP signature"]
        OpenZip["Open as ZIP archive"]
        FindBinaries["Find libil2cpp.so files"]
        GetBinary["Get binary at index"]
        ExtractBinary["Extract binary"]
        LoadELF["Load as ELF file"]
        Return["Return ELF reader"]
        
        Start --> CheckZip
        CheckZip -- "Valid ZIP" --> OpenZip
        OpenZip --> FindBinaries
        FindBinaries -- "Found binaries" --> GetBinary
        GetBinary --> ExtractBinary
        ExtractBinary --> LoadELF
        LoadELF --> Return
    end
```

Sources: [Il2CppInspector.Common/FileFormatStreams/APKReader.cs:16-73](), [Il2CppInspector.Common/FileFormatStreams/AABReader.cs:16-73]()

### Universal Binary Reader

The Universal Binary (UB) reader handles Apple's "fat" binary format that contains multiple architecture-specific Mach-O binaries in a single file.

```mermaid
flowchart TD
    subgraph "Universal Binary Processing"
        Start["Load Universal Binary"]
        ReadHeader["Read Fat Header"]
        CheckMagic["Check FAT_MAGIC"]
        GetArchCount["Get architecture count"]
        GetArchOffset["Get offset for architecture"]
        ReadMachO["Read Mach-O binary"]
        Return["Return Mach-O reader"]
        
        Start --> ReadHeader
        ReadHeader --> CheckMagic
        CheckMagic -- "Valid magic" --> GetArchCount
        GetArchCount --> GetArchOffset
        GetArchOffset --> ReadMachO
        ReadMachO --> Return
    end
```

Sources: [Il2CppInspector.Common/FileFormatStreams/UBReader.cs:12-46]()

### Process Map Reader

The Process Map Reader handles Linux memory dumps, reconstructing the IL2CPP binary from memory segments.

```mermaid
flowchart TD
    subgraph "Process Map Processing"
        Start["Load maps.txt file"]
        ParseMap["Parse process map"]
        FindIL2CPP["Find libil2cpp.so mappings"]
        GetDumpFiles["Get memory dump files"]
        MergeChunks["Merge memory chunks"]
        LoadELF["Load as ELF file with rebasing"]
        Return["Return ELF reader"]
        
        Start --> ParseMap
        ParseMap --> FindIL2CPP
        FindIL2CPP --> GetDumpFiles
        GetDumpFiles --> MergeChunks
        MergeChunks --> LoadELF
        LoadELF --> Return
    end
```

Sources: [Il2CppInspector.Common/FileFormatStreams/ProcessMapReader.cs:18-124]()

## Data Flow Integration

The following diagram illustrates how File Format Readers integrate with the overall Il2CppInspector data flow:

```mermaid
flowchart LR
    subgraph "Input Files"
        PE["PE/PE+ (.dll)"]
        ELF["ELF (.so)"]
        MACHO["Mach-O"]
        UB["Universal Binary"]
        APK["Android Package (.apk)"]
        AAB["Android App Bundle (.aab)"]
        MAP["Process Map (.txt + .bin)"]
    end
    
    subgraph "File Format Readers"
        PEReader["PEReader"]
        ElfReader["ElfReader32/64"]
        MachOReader["MachOReader32/64"]
        UBReader["UBReader"]
        APKReader["APKReader"]
        AABReader["AABReader"]
        ProcessMapReader["ProcessMapReader"]
        
        UBReader --> MachOReader
        APKReader --> ElfReader
        AABReader --> ElfReader
        ProcessMapReader --> ElfReader
    end
    
    subgraph "Core Pipeline"
        IFormatStream["IFileFormatStream"]
        Il2CppBinary["Il2CppBinary"]
        Meta["Metadata"]
        Inspector["Il2CppInspector"]
    end
    
    PE --> PEReader
    ELF --> ElfReader
    MACHO --> MachOReader
    UB --> UBReader
    APK --> APKReader
    AAB --> AABReader
    MAP --> ProcessMapReader
    
    PEReader --> IFormatStream
    ElfReader --> IFormatStream
    MachOReader --> IFormatStream
    
    IFormatStream --> Il2CppBinary
    Il2CppBinary & Meta --> Inspector
```

Sources: [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:126-161]()

## Implementation Details

### Address Mapping

One of the key responsibilities of file format readers is mapping between virtual addresses (as they would appear when loaded in memory) and file offsets. Each format implements this differently:

| Format | Virtual to File | File to Virtual |
|--------|----------------|-----------------|
| ELF | Find segment containing address, calculate offset relative to segment | Find section containing offset, calculate address relative to section |
| PE | Find section containing address, calculate offset relative to section | Find section containing offset, calculate address relative to section |
| Mach-O | Find section containing address, calculate offset relative to section | Find section containing offset, calculate address relative to section |

Sources: [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:512-527](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:256-269](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:25-53]()

### Symbol and Function Table Extraction

File format readers extract symbol information and function entry points, which are later used for locating IL2CPP data structures:

1. **Symbol Tables**: Each format extracts symbols differently:
   - ELF: Processes `.symtab`, `.dynsym`, and dynamic symbol tables
   - PE: Processes the export directory
   - Mach-O: Processes symbol tables and export tries

2. **Function Tables**: Each format locates function entry points differently:
   - ELF: Uses `DT_INIT_ARRAY` and `DT_INIT`
   - PE: Scans the function pointer table in the `.rdata` section
   - Mach-O: Uses the `__mod_init_func` section

Sources: [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:384-458](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:230-254](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:247-290](), [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:458-474](), [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:215-228](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:293]()

### Special Handling for Obfuscated Binaries

Several readers implement special handling for obfuscated or protected binaries:

1. **PE Reader**: Can detect and unpack executables protected with Themida or other packers:
   ```
   TryNextLoadStrategy() → Load in memory and rewrite sections
   ```

2. **ELF Reader**: Can handle stripped binaries by falling back to program headers:
   ```
   if (!SHT.Any() || SHT.All(s => conv.ULong(s.sh_addr) == 0ul)) {
       preferPHT = true;
   }
   ```

3. **Mach-O Reader**: Detects FairPlay DRM and throws an appropriate exception.

Sources: [Il2CppInspector.Common/FileFormatStreams/PEReader.cs:202-213](), [Il2CppInspector.Common/FileFormatStreams/ElfReader.cs:160-202](), [Il2CppInspector.Common/FileFormatStreams/MachOReader.cs:170-174]()

## Extension Model

The File Format Reader system is designed to be extensible. New file formats can be added by:

1. Implementing the `IFileFormatStream` interface or extending `FileFormatStream<T>`
2. Implementing the required format-specific logic
3. The format will be automatically discovered and used by the `FileFormatStream.Load()` method

This extensibility allows third-party developers to add support for new or proprietary file formats without modifying the core codebase.

Sources: [Il2CppInspector.Common/FileFormatStreams/FileFormatStream.cs:126-161]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.CLI/PluginOptions.cs](Il2CppInspector.CLI/PluginOptions.cs)
- [Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs](Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs)
- [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs](Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs)
- [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs](Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs)
- [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs](Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs)
- [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs](Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs)
- [Il2CppInspector.Common/Plugins/API/V101/Adapter.cs](Il2CppInspector.Common/Plugins/API/V101/Adapter.cs)
- [Il2CppInspector.Common/Plugins/API/V101/IPlugin.cs](Il2CppInspector.Common/Plugins/API/V101/IPlugin.cs)
- [Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs](Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs)
- [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs](Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs)
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs](Il2CppInspector.Common/Plugins/Internal/PluginManager.cs)
- [Il2CppInspector.GUI/PluginConfigurationDialog.xaml](Il2CppInspector.GUI/PluginConfigurationDialog.xaml)
- [Il2CppInspector.GUI/PluginConfigurationDialog.xaml.cs](Il2CppInspector.GUI/PluginConfigurationDialog.xaml.cs)
- [Il2CppInspector.GUI/PluginManagerDialog.xaml](Il2CppInspector.GUI/PluginManagerDialog.xaml)
- [Il2CppInspector.GUI/PluginManagerDialog.xaml.cs](Il2CppInspector.GUI/PluginManagerDialog.xaml.cs)

</details>



The Plugin System in Il2CppInspector provides a modular architecture for extending functionality at various stages of the IL2CPP binary analysis process. This system allows developers to create plugins that can modify data, customize behavior, and enhance output generation without modifying the core codebase.

For information about developing your own plugins, see [Plugin Development](#5.1).

## Architecture Overview

The Plugin System is built around a centralized manager that handles plugin discovery, loading, and execution, with plugins implementing specific interfaces to hook into different parts of the application pipeline.

### Key Components

The plugin system consists of these primary components:

1. **Plugin Manager**: A singleton responsible for plugin discovery, lifecycle management, and event routing
2. **Plugin Interfaces**: Defining how plugins integrate with the system
3. **Event System**: Allowing plugins to hook into specific stages of processing
4. **Options System**: Providing configurable parameters for plugins

#### Plugin Manager

The `PluginManager` class is responsible for:
- Discovering and loading plugins from the filesystem
- Managing plugin lifecycle and state (enabled/disabled)
- Routing events to plugins in the correct order
- Handling plugin errors and exceptions
- Managing plugin configuration options

```mermaid
classDiagram
    class PluginManager {
        +ManagedPlugins: ObservableCollection
        +AvailablePlugins: IEnumerable~IPlugin~
        +EnabledPlugins: IEnumerable~IPlugin~
        +Reload()
        +OptionsChanged()
        +ValidateAllOptions()
        +Try()
    }
    
    class ManagedPlugin {
        +Plugin: IPlugin
        +Enabled: bool
        +Available: bool
        +GetOptions()
        +SetOptions()
        +StackTrace: Stack~string~
    }
    
    class IPlugin {
        +Id: string
        +Name: string
        +Author: string
        +Version: string
        +Description: string
        +Options: List~IPluginOption~
        +OptionsChanged()
    }
    
    class ICorePlugin {
        <<interface>>
    }
    
    PluginManager --* ManagedPlugin : "manages"
    ManagedPlugin --* IPlugin : "contains"
    IPlugin <|-- ICorePlugin : "extends"
```

Sources: 
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:111-401]()
- [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs:14-54]()
- [Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs:9-14]()

### Plugin Discovery Process

When Il2CppInspector starts, the `PluginManager` performs the following steps:

1. Scans the `plugins` directory for .NET assemblies
2. Loads each assembly and searches for classes implementing `IPlugin`
3. Instantiates these plugin classes
4. Wraps each plugin in a `ManagedPlugin` object that tracks its state
5. Adds these managed plugins to its collection

Core plugins (those implementing `ICorePlugin`) are enabled by default, while regular plugins need to be explicitly enabled by the user.

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:185-313]()

## Plugin Interfaces

Plugins must implement one or more interfaces to integrate with Il2CppInspector:

### IPlugin

The base interface that all plugins must implement, defining:
- Basic identification properties (`Id`, `Name`, `Author`, etc.)
- Documentation (`Description`)
- Configuration options (`Options`)
- Options change handler (`OptionsChanged`)

```csharp
public interface IPlugin
{
    public string Id { get; }
    public string Name { get; }
    public string Author { get; }
    public string Version { get; }
    public string Description { get; }
    public List<IPluginOption> Options { get; }
    void OptionsChanged(PluginOptionsChangedEventInfo e) { }
}
```

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs:14-54]()

### ILoadPipeline

Interface for plugins that want to hook into the loading pipeline, with methods like:
- `LoadPipelineStarting` - Called at the beginning of a load task
- `PreProcessMetadata` - Process raw metadata before parsing
- `PostProcessBinary` - Modify IL2CPP binary after loading
- `PostProcessTypeModel` - Adjust the .NET type model after creation

Sources: [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs:20-102]()

## Loading Pipeline Hooks

The plugin system provides numerous hook points into the Il2CppInspector loading and processing pipeline through the `ILoadPipeline` interface.

```mermaid
sequenceDiagram
    participant Host as "Il2CppInspector"
    participant PM as "PluginManager"
    participant PH as "PluginHooks"
    participant P as "ILoadPipeline Plugins"
    
    Host->>PM: EnsureInit()
    PM->>PM: Reload()
    Note over PM: Discover and load plugins
    
    Host->>PH: LoadPipelineStarting()
    PH->>P: LoadPipelineStarting() for each enabled plugin
    
    Host->>PH: PreProcessMetadata()
    PH->>P: PreProcessMetadata() for each enabled plugin
    
    Host->>PH: GetStrings()
    PH->>P: GetStrings() for each enabled plugin
    
    Host->>PH: GetStringLiterals() 
    PH->>P: GetStringLiterals() for each enabled plugin
    
    Host->>PH: PostProcessMetadata()
    PH->>P: PostProcessMetadata() for each enabled plugin
    
    Host->>PH: PreProcessImage()
    PH->>P: PreProcessImage() for each enabled plugin
    
    Host->>PH: PostProcessImage()
    PH->>P: PostProcessImage() for each enabled plugin
    
    Host->>PH: PreProcessBinary()
    PH->>P: PreProcessBinary() for each enabled plugin
    
    Host->>PH: PostProcessBinary()
    PH->>P: PostProcessBinary() for each enabled plugin
    
    Host->>PH: PostProcessPackage()
    PH->>P: PostProcessPackage() for each enabled plugin
    
    Host->>PH: LoadPipelineEnding()
    PH->>P: LoadPipelineEnding() for each enabled plugin

    Host->>PH: PostProcessTypeModel()
    PH->>P: PostProcessTypeModel() for each enabled plugin
    
    Host->>PH: PostProcessAppModel()
    PH->>P: PostProcessAppModel() for each enabled plugin
```

Sources:
- [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs:20-102]()
- [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:22-64]()

### Hook Point Details

Each hook point serves a specific purpose and is called at a precise moment in the processing pipeline:

| Hook Point | Purpose | Timing |
|------------|---------|--------|
| `LoadPipelineStarting` | Initialize plugin resources | Start of load task |
| `PreProcessMetadata` | Raw metadata modification | Before metadata parsing |
| `GetStrings` | Custom .NET identifier strings | During metadata loading |
| `GetStringLiterals` | Custom string literals | During metadata loading |
| `PostProcessMetadata` | Parsed metadata modification | After metadata parsing |
| `PreProcessImage` | Raw binary modification | Before binary format detection |
| `PostProcessImage` | Parsed binary modification | After binary format detection |
| `PreProcessBinary` | IL2CPP binary modification | Before structure loading |
| `PostProcessBinary` | IL2CPP binary modification | After structure loading |
| `PostProcessPackage` | IL2CPP package modification | After metadata+binary processing |
| `LoadPipelineEnding` | Resource cleanup | End of load task |
| `PostProcessTypeModel` | .NET type model modification | After type model creation |
| `PostProcessAppModel` | C++ app model modification | After application model creation |

Sources: [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs:25-100]()

### Event Processing

When a hook point is reached, the `PluginHooks` class calls the corresponding method on each enabled plugin. The plugins are executed in the order they appear in the `ManagedPlugins` collection.

Each hook passes an event info object (`PluginEventInfo` or a derived class) that allows plugins to:

- Signal when processing is complete (`FullyProcessed`)
- Indicate data modification (`IsDataModified`, `IsStreamModified`)
- Report errors or invalid states (`IsInvalid`, `Error`)

```csharp
public class PluginEventInfo
{
    public bool FullyProcessed { get; set; } = false;
    public bool IsInvalid { get; set; } = false;
    public bool IsDataModified { get; set; } = false;
    public bool IsStreamModified { get; set; } = false;
    public PluginErrorEventArgs Error { get; set; } = null;
}
```

Sources:
- [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:22-64]()
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:360-395]()
- [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs:17-51]()

## Plugin Options System

Plugins can define configurable options for users to adjust through either the command line or GUI. The options system provides a flexible way to control plugin behavior and accept user input.

### Option Types Hierarchy

```mermaid
classDiagram
    class IPluginOption {
        +Name: string
        +Description: string
        +Required: bool
        +Value: object
        +If: Func~bool~
        +SetFromString()
    }
    
    class PluginOption~T~ {
        +Name: string
        +Description: string
        +Required: bool
        +Value: T
        +If: Func~bool~
        +Validate: Func~T, bool~
        #InternalValidate()
        +SetFromString()
    }
    
    class PluginOptionText {
        #InternalValidate()
        +SetFromString()
    }
    
    class PluginOptionFilePath {
        +IsFolder: bool
        +MustExist: bool
        +MustNotExist: bool
        +AllowedExtensions: Dictionary
        #InternalValidate()
        +SetFromString()
    }
    
    class PluginOptionBoolean {
        #InternalValidate()
        +SetFromString()
    }
    
    class PluginOptionNumber~T~ {
        +Style: PluginOptionNumberStyle
        #InternalValidate()
        +SetFromString()
    }
    
    class PluginOptionChoice~T~ {
        +Choices: Dictionary
        +Style: PluginOptionChoiceStyle
        #InternalValidate()
        +SetFromString()
    }
    
    IPluginOption <|.. PluginOption~T~ : "implements"
    PluginOption~T~ <|-- PluginOptionText : "extends"
    PluginOption~T~ <|-- PluginOptionFilePath : "extends"
    PluginOption~T~ <|-- PluginOptionBoolean : "extends"
    PluginOption~T~ <|-- PluginOptionNumber~T~ : "extends"
    PluginOption~T~ <|-- PluginOptionChoice~T~ : "extends"
```

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:17-303]()

### Available Option Types

The system provides several specialized option types:

| Option Type | Description | Key Properties |
|-------------|-------------|---------------|
| `PluginOptionText` | Text strings | Simple string values |
| `PluginOptionFilePath` | File/directory paths | Path validation, file type filtering |
| `PluginOptionBoolean` | True/false values | Rendered as checkboxes |
| `PluginOptionNumber<T>` | Numeric values | Decimal or hex display |
| `PluginOptionChoice<T>` | Selection from list | Dropdown or radio button display |

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:160-303]()

### Option Validation

Options are validated through two mechanisms:

1. **Internal validation**: Built-in validation in each option type
2. **Custom validation**: Plugins can provide a `Validate` function that performs additional checks

If validation fails, an exception is thrown, which is caught by the UI or CLI handler.

```csharp
// Example of internal validation for required text
protected sealed override void InternalValidate(string text) {
    if (Required && string.IsNullOrWhiteSpace(text))
        throw new ArgumentException("Text cannot be empty");
}
```

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:100-117](), [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:162-166]()

### Conditional Options

Options can be conditionally enabled or disabled based on the state of other options through the `If` property:

```csharp
// Example: Only enable this option if another boolean option is checked
myOption.If = () => otherBooleanOption.Value == true;
```

The UI automatically updates to enable/disable options based on these conditions.

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:45-45](), [Il2CppInspector.Common/Plugins/API/V100/IPluginOption.cs:129-129]()

## Plugin Management

### GUI Management

Il2CppInspector provides a graphical interface for managing plugins through two main dialogs:

1. **Plugin Manager Dialog**: For enabling/disabling plugins and setting their execution order
2. **Plugin Configuration Dialog**: For configuring plugin options

The Plugin Manager shows all available plugins with their descriptions, allowing users to:
- Enable or disable plugins via checkboxes
- Change plugin execution order using up/down buttons
- Open configuration dialogs for plugins that have options

Sources:
- [Il2CppInspector.GUI/PluginManagerDialog.xaml.cs:27-118]()
- [Il2CppInspector.GUI/PluginManagerDialog.xaml:1-141]()

The Plugin Configuration Dialog provides a form-based interface for editing plugin options, with different controls based on the option type:
- Text boxes for text options
- File browsers for file path options
- Checkboxes for boolean options
- Numeric inputs for number options
- Dropdown lists or radio buttons for choice options

Sources:
- [Il2CppInspector.GUI/PluginConfigurationDialog.xaml.cs:71-286]()
- [Il2CppInspector.GUI/PluginConfigurationDialog.xaml:1-226]()

### Command Line Management

Plugins can also be managed through command-line arguments:

```
programname plugin-id --option1 value1 --option2 value2
```

The `PluginOptions` class handles translating between plugin options and command-line arguments through the CommandLineParser library.

Sources: [Il2CppInspector.CLI/PluginOptions.cs:19-258]()

## API Versioning

The plugin system uses namespaced versioning to ensure compatibility between plugins and different versions of Il2CppInspector.

The current API version is V100:

```csharp
using Il2CppInspector.PluginAPI.V100;
```

When new API versions are introduced, older API versions can be supported through adapter classes to maintain backward compatibility.

Sources:
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:19-19]()
- [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:14-14]()
- [Il2CppInspector.Common/Plugins/API/V101/Adapter.cs:1-30]()
- [Il2CppInspector.Common/Plugins/API/V101/IPlugin.cs:1-25]()

## Error Handling

The plugin system includes robust error handling to prevent plugin failures from crashing the application:

1. **Exception catching**: The `PluginManager.Try()` method catches exceptions from plugins
2. **Plugin disabling**: Plugins that throw exceptions are automatically disabled
3. **Error reporting**: Exceptions are reported to registered error handlers
4. **Stack tracing**: The system tracks the plugin call stack to prevent infinite recursion

Additionally, the `ReentrantAttribute` can be applied to methods that should be allowed to be called recursively:

```csharp
[Reentrant]
public void SomeMethod(PluginEventInfo info) {
    // This method can be called recursively
}
```

Sources: 
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:360-395]()
- [Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs:7-13]()

## Summary

The Il2CppInspector Plugin System provides a comprehensive framework for extending and customizing functionality through plugins. Key features include:

- Flexible architecture with a central manager and plugin interfaces
- Extensive hook points covering the entire loading pipeline
- Robust options system for plugin configuration
- Both GUI and CLI tools for managing plugins
- Versioning and compatibility mechanisms
- Comprehensive error handling

This system allows developers to create plugins that enhance Il2CppInspector's capabilities according to their specific requirements without modifying the core codebase.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Reflection/Assembly.cs](Il2CppInspector.Common/Reflection/Assembly.cs)
- [Il2CppInspector.Common/Reflection/CustomAttributeData.cs](Il2CppInspector.Common/Reflection/CustomAttributeData.cs)
- [Il2CppInspector.Common/Reflection/EventInfo.cs](Il2CppInspector.Common/Reflection/EventInfo.cs)
- [Il2CppInspector.Common/Reflection/FieldInfo.cs](Il2CppInspector.Common/Reflection/FieldInfo.cs)
- [Il2CppInspector.Common/Reflection/MemberInfo.cs](Il2CppInspector.Common/Reflection/MemberInfo.cs)
- [Il2CppInspector.Common/Reflection/MethodBase.cs](Il2CppInspector.Common/Reflection/MethodBase.cs)
- [Il2CppInspector.Common/Reflection/MethodInfo.cs](Il2CppInspector.Common/Reflection/MethodInfo.cs)
- [Il2CppInspector.Common/Reflection/ParameterInfo.cs](Il2CppInspector.Common/Reflection/ParameterInfo.cs)
- [Il2CppInspector.Common/Reflection/PropertyInfo.cs](Il2CppInspector.Common/Reflection/PropertyInfo.cs)
- [Il2CppInspector.Common/Reflection/TypeInfo.cs](Il2CppInspector.Common/Reflection/TypeInfo.cs)
- [Il2CppInspector.Common/Reflection/TypeModel.cs](Il2CppInspector.Common/Reflection/TypeModel.cs)
- [Il2CppInspector.Common/Reflection/TypeRef.cs](Il2CppInspector.Common/Reflection/TypeRef.cs)
- [Il2CppTests/TestGenerics.cs](Il2CppTests/TestGenerics.cs)

</details>



The Type System in Il2CppInspector provides a comprehensive .NET-like reflection model that represents the structure and metadata of IL2CPP binaries. It serves as a core abstraction layer that allows the inspection, analysis, and manipulation of types, methods, fields, and other members from IL2CPP-compiled applications.

For information about how the reflection system works within this type system, see [Reflection System](#3.1). For details on C++ type representation, see [C++ Type Representation](#3.2).

## Architecture Overview

The Type System mirrors the .NET reflection API while providing specific adaptations for IL2CPP's unique characteristics.

```mermaid
classDiagram
    class TypeModel {
        +Assemblies: List~Assembly~
        +TypesByDefinitionIndex: TypeInfo[]
        +TypesByReferenceIndex: TypeInfo[]
        +TypesByFullName: Dictionary~string, TypeInfo~
        +GetType(string): TypeInfo
        +GetGenericMethod(string, TypeInfo[]): MethodBase
    }
    
    class TypeInfo {
        +Definition: Il2CppTypeDefinition
        +BaseType: TypeInfo
        +DeclaredFields: ReadOnlyCollection~FieldInfo~
        +DeclaredMethods: ReadOnlyCollection~MethodInfo~
        +DeclaredProperties: ReadOnlyCollection~PropertyInfo~
        +DeclaredEvents: ReadOnlyCollection~EventInfo~
        +IsGenericType: bool
        +IsGenericTypeDefinition: bool
        +ElementType: TypeInfo
        +MakeGenericType(): TypeInfo
    }
    
    class MemberInfo {
        +Name: string
        +DeclaringType: TypeInfo
        +CustomAttributes: IEnumerable~CustomAttributeData~
    }
    
    TypeModel --> Assembly: contains
    TypeModel --> TypeInfo: indexes
    MemberInfo <|-- TypeInfo
    TypeInfo --> TypeInfo: BaseType
    TypeInfo --> FieldInfo: contains
    TypeInfo --> MethodInfo: contains
    TypeInfo --> PropertyInfo: contains
    TypeInfo --> EventInfo: contains
```

Sources: [Il2CppInspector.Common/Reflection/TypeModel.cs:15-356](), [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-2519](), [Il2CppInspector.Common/Reflection/MemberInfo.cs:12-48]()

## Core Components

### TypeModel

The `TypeModel` serves as the central repository for all type information extracted from an IL2CPP binary. It contains:

- References to all assemblies in the application
- Indices for accessing types by definition index, reference index, or name
- Methods for resolving various type references and generic arguments

```mermaid
graph TD
    subgraph "TypeModel Indexes"
        TypesByDefinitionIndex["TypesByDefinitionIndex"]
        TypesByReferenceIndex["TypesByReferenceIndex"]
        TypesByFullName["TypesByFullName"]
        MethodsByDefinitionIndex["MethodsByDefinitionIndex"]
    end
    
    TypeModel --> TypesByDefinitionIndex
    TypeModel --> TypesByReferenceIndex
    TypeModel --> TypesByFullName
    TypeModel --> MethodsByDefinitionIndex
    TypeModel --> Assemblies["Assemblies List"]
    TypeModel --> GenericMethods["Generic Methods Dictionary"]
```

Sources: [Il2CppInspector.Common/Reflection/TypeModel.cs:15-176]()

### TypeInfo

The `TypeInfo` class represents individual types in the IL2CPP binary and provides access to their members, attributes, and other metadata. It models both concrete types and type parameters (generic types).

Key properties and capabilities include:
- Access to declared members (fields, methods, properties, events)
- Inheritance and interface implementation relationships
- Generic type handling (parameters, arguments, instantiation)
- Type flags (IsClass, IsInterface, IsEnum, etc.)

Sources: [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-737]()

### Member Representation

The type system includes specialized classes for representing various members:

| Member Type | Class | Description |
|-------------|-------|-------------|
| Methods | `MethodBase`, `MethodInfo` | Represent methods with parameters, return types, and implementation flags |
| Fields | `FieldInfo` | Represent fields with their types, attributes, and memory offsets |
| Properties | `PropertyInfo` | Represent properties with their getter/setter methods |
| Events | `EventInfo` | Represent events with add/remove/raise methods |
| Parameters | `ParameterInfo` | Represent method parameters with their types and default values |
| Attributes | `CustomAttributeData` | Represent custom attributes applied to members |

Sources: [Il2CppInspector.Common/Reflection/MethodBase.cs:16-344](), [Il2CppInspector.Common/Reflection/FieldInfo.cs:14-158](), [Il2CppInspector.Common/Reflection/PropertyInfo.cs:13-91](), [Il2CppInspector.Common/Reflection/EventInfo.cs:12-77](), [Il2CppInspector.Common/Reflection/ParameterInfo.cs:14-137](), [Il2CppInspector.Common/Reflection/CustomAttributeData.cs:12-80]()

## Generic Type Support

The type system provides robust handling of generic types and methods, which are a key component of modern .NET applications.

```mermaid
graph TD
    subgraph "Generic Types"
        GenericTypeDefinition["Generic Type Definition (List<T>)"]
        GenericParameter["Generic Parameter (T)"]
        ConstructedGenericType["Constructed Generic Type (List<int>)"]
    end
    
    GenericTypeDefinition -- "GetGenericArguments()" --> GenericParameter
    GenericTypeDefinition -- "MakeGenericType([int])" --> ConstructedGenericType
    ConstructedGenericType -- "GetGenericArguments()" --> ConcreteType["Concrete Type (int)"]
```

The type system distinguishes between:
- **Generic Type Definitions**: Base templates like `List<T>` 
- **Generic Type Parameters**: Placeholders like `T`
- **Constructed Generic Types**: Concrete instantiations like `List<int>`

Key properties and methods:
- `IsGenericType`: Indicates if a type is generic (either definition or constructed)
- `IsGenericTypeDefinition`: True for generic type definitions (`List<T>`)
- `IsGenericParameter`: True for generic type parameters (`T`)
- `GetGenericArguments()`: Returns type parameters or arguments
- `MakeGenericType()`: Creates a constructed generic type

Similar functionality exists for generic methods through `IsGenericMethod`, `IsGenericMethodDefinition`, and `MakeGenericMethod()`.

Sources: [Il2CppInspector.Common/Reflection/TypeInfo.cs:96-663](), [Il2CppInspector.Common/Reflection/MethodBase.cs:60-211](), [Il2CppTests/TestGenerics.cs:19-147]()

## Type References and Lazy Loading

The type system uses lazy loading through the `TypeRef` class to efficiently handle type references:

```mermaid
classDiagram
    class TypeRef {
        -TypeModel model
        -int referenceIndex
        -int definitionIndex
        -TypeInfo typeInfo
        +TypeInfo Value
        +FromReferenceIndex(): TypeRef
        +FromDefinitionIndex(): TypeRef
        +FromTypeInfo(): TypeRef
    }
    TypeRef --> TypeModel: references
    TypeRef --> TypeInfo: resolves to
```

This mechanism allows for:
- Efficient memory usage by deferring type loading until needed
- Handling of circular references between types
- Consistent type identity (ensuring the same type instance is used throughout)

Sources: [Il2CppInspector.Common/Reflection/TypeRef.cs:9-40]()

## Internal Type Resolution

The type system resolves various IL2CPP type references into `TypeInfo` objects:

```mermaid
graph TD
    Il2CppType["Il2CppType (TypeRef)"]
    
    Il2CppType -- "IL2CPP_TYPE_CLASS" --> ClassType["Class/Struct TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_GENERICINST" --> GenericInstance["Generic Instance TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_ARRAY" --> ArrayType["Array TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_PTR" --> PointerType["Pointer TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_VAR/MVAR" --> GenericParameter["Generic Parameter TypeInfo"]
    Il2CppType -- "Primitive Types" --> PrimitiveType["Primitive TypeInfo"]
```

Key resolution methods:
- `resolveTypeReference`: Converts IL2CPP type references to `TypeInfo` objects
- `GetTypeFromVirtualAddress`: Resolves types by their virtual memory address
- `GetGenericParameterType`: Resolves generic type parameters

Sources: [Il2CppInspector.Common/Reflection/TypeModel.cs:186-296]()

## Integration with IL2CPP Internal Structures

The type system interfaces directly with IL2CPP's internal structures:

- `Il2CppTypeDefinition`: Raw type definitions from IL2CPP metadata
- `Il2CppMethodDefinition`: Raw method definitions
- `Il2CppFieldDefinition`: Raw field definitions
- `Il2CppGenericClass`, `Il2CppGenericInst`: Generic type instantiation data
- `Il2CppArrayType`: Array type data

These low-level structures are wrapped by the type system's reflection-like API, providing a more accessible interface for inspection and analysis.

Sources: [Il2CppInspector.Common/Reflection/TypeInfo.cs:21-22](), [Il2CppInspector.Common/Reflection/MethodBase.cs:19](), [Il2CppInspector.Common/Reflection/FieldInfo.cs:17]()

## Assembly Organization

Types are organized into assemblies that mirror the structure of the original .NET application:

```mermaid
graph TD
    TypeModel --> Assembly1["Assembly (mscorlib.dll)"]
    TypeModel --> Assembly2["Assembly (UnityEngine.dll)"]
    TypeModel --> Assembly3["Assembly (Game.dll)"]
    
    Assembly1 --> Types1["Defined Types"]
    Assembly2 --> Types2["Defined Types"]
    Assembly3 --> Types3["Defined Types"]
```

Each `Assembly` provides:
- A collection of defined types
- Methods to look up types by name
- Access to assembly-level metadata

Sources: [Il2CppInspector.Common/Reflection/Assembly.cs:11-87](), [Il2CppInspector.Common/Reflection/TypeModel.cs:18]()

## Usage

The type system is used by:

1. **Output generators** that produce C# code stubs, C++ scaffolding, and Python scripts
2. **Analysis components** that examine type hierarchies, method implementations, etc.
3. **Plugin system extensions** that need to access type information

It provides a foundation for understanding and interacting with the structure of IL2CPP binaries in a way that's familiar to .NET developers.

## Conclusion

The Type System forms the backbone of Il2CppInspector, providing a comprehensive representation of IL2CPP binaries in a familiar .NET reflection-like model. It bridges the gap between the low-level IL2CPP implementation and high-level analysis tools, enabling effective reverse engineering of IL2CPP applications.

---

# Page: Reflection System

# Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Reflection/Assembly.cs](Il2CppInspector.Common/Reflection/Assembly.cs)
- [Il2CppInspector.Common/Reflection/CustomAttributeData.cs](Il2CppInspector.Common/Reflection/CustomAttributeData.cs)
- [Il2CppInspector.Common/Reflection/EventInfo.cs](Il2CppInspector.Common/Reflection/EventInfo.cs)
- [Il2CppInspector.Common/Reflection/FieldInfo.cs](Il2CppInspector.Common/Reflection/FieldInfo.cs)
- [Il2CppInspector.Common/Reflection/MemberInfo.cs](Il2CppInspector.Common/Reflection/MemberInfo.cs)
- [Il2CppInspector.Common/Reflection/MethodBase.cs](Il2CppInspector.Common/Reflection/MethodBase.cs)
- [Il2CppInspector.Common/Reflection/MethodInfo.cs](Il2CppInspector.Common/Reflection/MethodInfo.cs)
- [Il2CppInspector.Common/Reflection/ParameterInfo.cs](Il2CppInspector.Common/Reflection/ParameterInfo.cs)
- [Il2CppInspector.Common/Reflection/PropertyInfo.cs](Il2CppInspector.Common/Reflection/PropertyInfo.cs)
- [Il2CppInspector.Common/Reflection/TypeInfo.cs](Il2CppInspector.Common/Reflection/TypeInfo.cs)
- [Il2CppInspector.Common/Reflection/TypeModel.cs](Il2CppInspector.Common/Reflection/TypeModel.cs)
- [Il2CppInspector.Common/Reflection/TypeRef.cs](Il2CppInspector.Common/Reflection/TypeRef.cs)
- [Il2CppTests/TestGenerics.cs](Il2CppTests/TestGenerics.cs)

</details>



The Reflection System in Il2CppInspector provides a .NET-like reflection API for examining and interacting with types, methods, fields, and other metadata extracted from IL2CPP binaries. It mirrors the design and functionality of .NET's System.Reflection namespace, enabling users to programmatically inspect the structure of compiled IL2CPP applications in a familiar way.

## Overview and Architecture

The Reflection System sits on top of the binary and metadata analysis components (see [Binary and Metadata Analysis](#2.1)). It transforms low-level IL2CPP metadata structures into intuitive object-oriented representations that closely match the original .NET types and their relationships.

```mermaid
classDiagram
    direction TB
    MemberInfo <|-- TypeInfo
    MemberInfo <|-- MethodBase
    MemberInfo <|-- FieldInfo
    MemberInfo <|-- PropertyInfo
    MemberInfo <|-- EventInfo
    MethodBase <|-- MethodInfo
    MethodBase <|-- ConstructorInfo
    
    class MemberInfo {
        +Name: string
        +DeclaringType: TypeInfo
        +CustomAttributes: IEnumerable~CustomAttributeData~
    }
    
    class TypeInfo {
        +BaseType: TypeInfo
        +DeclaredFields: ReadOnlyCollection~FieldInfo~
        +DeclaredMethods: ReadOnlyCollection~MethodInfo~
        +IsGenericType: bool
        +MakeGenericType()
    }
    
    class MethodBase {
        +Attributes: MethodAttributes
        +DeclaredParameters: List~ParameterInfo~
        +IsGenericMethod: bool
        +MakeGenericMethod()
    }
    
    class MethodInfo {
        +ReturnType: TypeInfo
        +ReturnParameter: ParameterInfo
    }
```

**Sources**: [Il2CppInspector.Common/Reflection/MemberInfo.cs:12-48](), [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-739](), [Il2CppInspector.Common/Reflection/MethodBase.cs:16-344](), [Il2CppInspector.Common/Reflection/MethodInfo.cs:12-47]()

### System Components and Data Flow

The reflection system transforms IL2CPP's native representations into a .NET-like object model:

```mermaid
flowchart TB
    subgraph "Binary Analysis"
        IL2CPPBinary["IL2CPP Binary"]
        Metadata["IL2CPP Metadata"]
    end
    
    subgraph "Reflection System"
        TypeModel["TypeModel"]
        Assembly["Assembly"]
        TypeInfo["TypeInfo"]
        Members["Members\n(Methods, Fields, etc.)"]
    end
    
    subgraph "Client Code"
        ClientCode["Application Code"]
    end
    
    IL2CPPBinary --> TypeModel
    Metadata --> TypeModel
    TypeModel --> Assembly
    Assembly --> TypeInfo
    TypeInfo --> Members
    TypeModel --> ClientCode
    Assembly --> ClientCode
    TypeInfo --> ClientCode
    Members --> ClientCode
```

**Sources**: [Il2CppInspector.Common/Reflection/TypeModel.cs:15-356](), [Il2CppInspector.Common/Reflection/Assembly.cs:11-87](), [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-739]()

## Core Components

### TypeModel

The TypeModel is the root of the reflection system. It holds references to all assemblies, types, methods, and fields found in the IL2CPP binary, and provides lookup mechanisms to find them.

```mermaid
classDiagram
    class TypeModel {
        +Assemblies: List~Assembly~
        +TypesByDefinitionIndex: TypeInfo[]
        +TypesByReferenceIndex: TypeInfo[]
        +TypesByFullName: Dictionary~string,TypeInfo~
        +MethodsByDefinitionIndex: MethodBase[]
        +GetType(string): TypeInfo
        +GetAssembly(string): Assembly
        +GetGenericMethod(string, TypeInfo[]): MethodBase
    }
    
    TypeModel "1" --> "many" Assembly: Contains
    TypeModel "1" --> "many" TypeInfo: Contains
    TypeModel "1" --> "many" MethodBase: Contains
```

**Sources**: [Il2CppInspector.Common/Reflection/TypeModel.cs:15-356]()

### Assembly

The Assembly class represents a .NET assembly in the IL2CPP binary and provides access to all the types defined in it.

```mermaid
classDiagram
    class Assembly {
        +Model: TypeModel
        +ImageDefinition: Il2CppImageDefinition
        +AssemblyDefinition: Il2CppAssemblyDefinition
        +FullName: string
        +ShortName: string
        +DefinedTypes: List~TypeInfo~
        +GetType(string): TypeInfo
    }
    
    Assembly "1" --> "many" TypeInfo: Contains
    Assembly --> TypeModel: References
```

**Sources**: [Il2CppInspector.Common/Reflection/Assembly.cs:11-87]()

### TypeInfo

The TypeInfo class is central to the reflection system. It represents a .NET type and provides access to its members, base type, implemented interfaces, and generic type information.

Key features:
- Access to methods, fields, properties, and events
- Detailed generic type handling
- Type relationship navigation (base types, interfaces)
- Support for arrays, pointers, and by-reference types

```mermaid
classDiagram
    class TypeInfo {
        +Definition: Il2CppTypeDefinition
        +BaseType: TypeInfo
        +DeclaringType: TypeInfo
        +DeclaredFields: ReadOnlyCollection~FieldInfo~
        +DeclaredMethods: ReadOnlyCollection~MethodInfo~
        +DeclaredProperties: ReadOnlyCollection~PropertyInfo~
        +DeclaredEvents: ReadOnlyCollection~EventInfo~
        +DeclaredConstructors: ReadOnlyCollection~ConstructorInfo~
        +IsGenericType: bool
        +IsGenericTypeDefinition: bool
        +IsArray: bool
        +IsEnum: bool
        +IsInterface: bool
        +GetField(string): FieldInfo
        +GetMethod(string): MethodInfo
        +MakeGenericType(TypeInfo[]): TypeInfo
        +MakeArrayType(int): TypeInfo
        +MakePointerType(): TypeInfo
        +MakeByRefType(): TypeInfo
    }
    
    TypeInfo "1" --> "0..1" TypeInfo: BaseType
    TypeInfo "1" --> "0..1" TypeInfo: DeclaringType
    TypeInfo "1" --> "many" FieldInfo: DeclaredFields
    TypeInfo "1" --> "many" MethodInfo: DeclaredMethods
    TypeInfo "1" --> "many" PropertyInfo: DeclaredProperties
    TypeInfo "1" --> "many" EventInfo: DeclaredEvents
```

**Sources**: [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-739]()

### Member Classes

The reflection system includes classes for various type members:

| Class | Description | Key Properties | Key Methods |
|-------|-------------|----------------|-------------|
| MethodBase | Base class for methods | DeclaredParameters, Attributes, IsStatic | GetModifierString(), SignatureEquals() |
| MethodInfo | Represents a method | ReturnType, ReturnParameter | MakeGenericMethod() |
| ConstructorInfo | Represents a constructor | DeclaredParameters | - |
| FieldInfo | Represents a field | FieldType, Offset | GetModifierString() |
| PropertyInfo | Represents a property | PropertyType, GetMethod, SetMethod | - |
| EventInfo | Represents an event | EventHandlerType, AddMethod, RemoveMethod | - |
| ParameterInfo | Represents a method parameter | ParameterType, Position, IsIn, IsOut | GetModifierString() |
| CustomAttributeData | Represents a custom attribute | AttributeType | - |

**Sources**: [Il2CppInspector.Common/Reflection/MethodBase.cs:16-344](), [Il2CppInspector.Common/Reflection/MethodInfo.cs:12-47](), [Il2CppInspector.Common/Reflection/FieldInfo.cs:14-158](), [Il2CppInspector.Common/Reflection/PropertyInfo.cs:13-91](), [Il2CppInspector.Common/Reflection/EventInfo.cs:13-77](), [Il2CppInspector.Common/Reflection/ParameterInfo.cs:14-137](), [Il2CppInspector.Common/Reflection/CustomAttributeData.cs:14-80]()

## Generic Type System

The reflection system provides sophisticated support for working with generic types and methods, mirroring .NET's capabilities.

### Generic Type Handling

TypeInfo offers comprehensive support for generic types:

```mermaid
flowchart TB
    GTD["Generic Type Definition\nList<T>"] -- "MakeGenericType(Int32)" --> CGT["Closed Generic Type\nList<int>"]
    GTD -- "GenericTypeParameters" --> GTP["Generic Type Parameters\nT"]
    CGT -- "GenericTypeArguments" --> GTA["Generic Type Arguments\nInt32"]
```

TypeInfo provides multiple properties to work with generics:
- `IsGenericType` - Indicates if the type is a generic type
- `IsGenericTypeDefinition` - Indicates if the type is a generic type definition
- `ContainsGenericParameters` - Indicates if the type contains unresolved generic parameters
- `GetGenericArguments()` - Returns all type arguments
- `GenericTypeParameters` - Returns the type parameters for a generic type definition
- `GenericTypeArguments` - Returns the type arguments for a constructed generic type

**Sources**: [Il2CppInspector.Common/Reflection/TypeInfo.cs:645-659](), [Il2CppTests/TestGenerics.cs:20-147]()

### Generic Method Handling

MethodBase provides similar capabilities for generic methods:

```mermaid
flowchart TB
    GMD["Generic Method Definition\nContains<T>()"] -- "MakeGenericMethod(Int32)" --> CGM["Closed Generic Method\nContains<int>()"]
    GMD -- "GetGenericArguments()" --> GMP["Generic Method Parameters\nT"]
    CGM -- "GetGenericArguments()" --> GMA["Generic Method Arguments\nInt32"]
```

MethodBase provides the following properties for generic methods:
- `IsGenericMethod` - Indicates if the method is a generic method
- `IsGenericMethodDefinition` - Indicates if the method is a generic method definition
- `ContainsGenericParameters` - Indicates if the method contains unresolved generic parameters
- `GetGenericArguments()` - Returns all type arguments for the method
- `MakeGenericMethod()` - Creates a closed generic method instance

**Sources**: [Il2CppInspector.Common/Reflection/MethodBase.cs:59-86](), [Il2CppInspector.Common/Reflection/MethodBase.cs:198-211](), [Il2CppTests/TestGenerics.cs:50-70](), [Il2CppTests/TestGenerics.cs:125-133]()

### Generic Parameter Constraints

The system also handles generic parameter constraints:

```csharp
// Accessing constraints on generic parameters
TypeInfo paramType = genericMethod.GetGenericArguments()[0];
TypeInfo[] constraints = paramType.GetGenericParameterConstraints();
bool isClassConstraint = constraints.Any(c => !c.IsInterface);
```

**Sources**: [Il2CppInspector.Common/Reflection/TypeInfo.cs:195-198](), [Il2CppTests/TestGenerics.cs:56-59]()

## Lazy Loading and Type References

The reflection system uses lazy loading through the TypeRef class to efficiently manage type references and avoid circular dependencies.

```mermaid
classDiagram
    class TypeRef {
        -TypeModel model
        -int referenceIndex
        -int definitionIndex
        -TypeInfo typeInfo
        +TypeInfo Value
        +FromReferenceIndex(TypeModel, int): TypeRef
        +FromDefinitionIndex(TypeModel, int): TypeRef
        +FromTypeInfo(TypeInfo): TypeRef
    }
    
    TypeRef --> TypeModel: References
    TypeRef --> TypeInfo: Resolves to
```

This allows members to reference other types without immediately loading them, improving performance for large type hierarchies.

**Sources**: [Il2CppInspector.Common/Reflection/TypeRef.cs:10-40]()

## Custom Attributes

The system supports custom attributes through the CustomAttributeData class, which represents metadata about attributes applied to types, methods, fields, and other members.

```mermaid
classDiagram
    class CustomAttributeData {
        +AttributeType: TypeInfo
        +Index: int
        +VirtualAddress: (ulong, ulong)
        +GetCustomAttributes(MemberInfo): IList~CustomAttributeData~
    }
    
    CustomAttributeData --> TypeInfo: AttributeType
```

Attributes can be accessed through the CustomAttributes property available on all reflection objects deriving from MemberInfo.

**Sources**: [Il2CppInspector.Common/Reflection/CustomAttributeData.cs:14-80](), [Il2CppInspector.Common/Reflection/MemberInfo.cs:18-21]()

## Usage Examples

### Loading and Inspecting Types

```csharp
// Load an IL2CPP binary and metadata file
var inspectors = Il2CppInspector.LoadFromFile("game.so", "global-metadata.dat");
var model = new TypeModel(inspectors[0]);

// Get an assembly by name
var assembly = model.GetAssembly("UnityEngine.CoreModule.dll");

// Get a type by name
var transform = assembly.GetType("UnityEngine.Transform");

// Inspect base type and interfaces
Console.WriteLine($"Base type: {transform.BaseType.FullName}");
Console.WriteLine($"Interfaces: {string.Join(", ", transform.ImplementedInterfaces.Select(i => i.FullName))}");

// List methods
foreach (var method in transform.DeclaredMethods) {
    Console.WriteLine($"{method.ReturnType.Name} {method.Name}({string.Join(", ", method.DeclaredParameters.Select(p => p.ParameterType.Name))})");
}
```

### Working with Generic Types and Methods

```csharp
// Get a generic type definition (List<T>)
var listType = model.GetAssembly("mscorlib.dll").GetType("System.Collections.Generic.List`1");

// Make a closed generic type (List<int>)
var intType = model.GetAssembly("mscorlib.dll").GetType("System.Int32");
var intListType = listType.MakeGenericType(intType);

// Get field from the closed generic type
var itemsField = intListType.GetField("_items");
Console.WriteLine($"Field type: {itemsField.FieldType.FullName}"); // System.Int32[]

// Get a generic method
var addMethod = listType.GetMethod("Add");

// Make a closed generic method
var addIntMethod = intListType.GetMethodByDefinition(addMethod);
```

### Accessing Custom Attributes

```csharp
// Get custom attributes on a type
var attributes = type.CustomAttributes;
foreach (var attr in attributes) {
    Console.WriteLine($"Attribute: {attr.AttributeType.FullName}");
}

// Check if a type has a specific attribute
bool hasSerializable = type.GetCustomAttributes("System.SerializableAttribute").Any();
```

## Summary

The Reflection System is a sophisticated component that translates low-level IL2CPP metadata into a familiar .NET reflection-like API. It handles complex concepts like generics, attributes, and type relationships, enabling deep inspection and analysis of IL2CPP applications. The system is the foundation for many other Il2CppInspector features, including the C# code generation, .NET assembly shims, and C++ scaffolding (see [Output Generation](#4)).

---

# Page: C++ Type Representation

# C++ Type Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs](Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs)
- [Il2CppInspector.Common/Cpp/CppField.cs](Il2CppInspector.Common/Cpp/CppField.cs)
- [Il2CppInspector.Common/Cpp/CppType.cs](Il2CppInspector.Common/Cpp/CppType.cs)
- [Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs](Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs)
- [Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs](Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs)
- [Il2CppInspector.Common/ResourceHelper.cs](Il2CppInspector.Common/ResourceHelper.cs)

</details>



This page documents the C++ type representation system used in Il2CppInspector. This system is responsible for modeling and generating C++ types that accurately reflect the memory layout and behavior of IL2CPP-compiled C# code. The C++ type representation is primarily used by the C++ scaffolding output generator to produce header files that can be used in disassembler tools and for reverse engineering IL2CPP applications.

For information about the higher-level application model, see [Application Model](#3.3). For details on the reflection system used to access type information, see [Reflection System](#3.1).

## Core Type Hierarchy

Il2CppInspector uses a comprehensive type hierarchy to represent different kinds of C++ types. All C++ types inherit from a base `CppType` class, with specialized derived classes for different type categories.

```mermaid
classDiagram
    direction TB
    class CppType {
        +string Name
        +string Group
        +int Size
        +int AlignmentBytes
        +int SizeBytes()
        +AsPointer()
        +AsArray()
        +AsAlias()
        +ToFieldString()
        +ToString()
    }
    
    CppType <|-- CppPointerType
    CppType <|-- CppArrayType
    CppType <|-- CppFnPtrType
    CppType <|-- CppAlias
    CppType <|-- CppComplexType
    
    CppComplexType <|-- CppEnumType
    
    class CppPointerType {
        +CppType ElementType
        +override string Name
        +override ToFieldString()
    }
    
    class CppArrayType {
        +CppType ElementType
        +int Length
        +override int Size
        +override string Name
        +override ToFieldString()
    }
    
    class CppFnPtrType {
        +CppType ReturnType
        +List~(string, CppType)~ Arguments
        +override ToFieldString()
        +ToSignatureString()
    }
    
    class CppAlias {
        +CppType ElementType
        +override int Size
        +override ToString()
    }
    
    class CppComplexType {
        +ComplexValueType ComplexValueType
        +SortedDictionary Fields
        +AddField()
        +override ToFieldString()
    }
    
    class CppEnumType {
        +CppType UnderlyingType
        +override int Size
        +AddField()
        +override ToFieldString()
    }
```

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:25-451]()

### CppType Base Class

The base `CppType` class defines common properties and methods for all types:

| Property/Method   | Description                                           |
|-------------------|-------------------------------------------------------|
| `Name`            | The name of the type                                  |
| `Group`           | Logical group this type belongs to (for organization) |
| `Size`            | Size of the type in bits                              |
| `AlignmentBytes`  | Alignment of the type in bytes                        |
| `SizeBytes`       | Size of the type in bytes                             |
| `AsPointer()`     | Creates a pointer to this type                        |
| `AsArray()`       | Creates an array of this type                         |
| `AsAlias()`       | Creates a typedef alias to this type                  |
| `ToFieldString()` | Returns the type as a field declaration               |
| `ToString()`      | Returns a string representation of the type           |

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:25-64]()

### Specialized Type Classes

#### Pointer Types (CppPointerType)

Represents pointer types like `int*` or `MyClass*`. Contains a reference to the element type.

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:67-79]()

#### Array Types (CppArrayType)

Represents fixed-size arrays like `int[10]`. Contains a reference to the element type and the array length.

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:82-105]()

#### Function Pointer Types (CppFnPtrType)

Represents function pointer types like `void (*callback)(int, float)`. Contains return type and a list of argument types.

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:108-210]()

#### Type Aliases (CppAlias)

Represents typedef aliases like `typedef int INT32`. Contains a reference to the original type.

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:214-225]()

#### Complex Types (CppComplexType)

Represents struct, union, and class types that can contain fields. Complex types maintain a sorted dictionary of fields by their bit offset.

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:228-408]()

#### Enum Types (CppEnumType)

Represents enum types with named constant values. Derived from CppComplexType but with specialized handling.

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:412-450]()

## Field Representation

Fields within complex types are represented by the `CppField` class, with a specialized `CppEnumField` for enum constants.

```mermaid
classDiagram
    class CppField {
        +string Name
        +CppType Type
        +bool IsConst
        +int Offset
        +int BitfieldSize
        +int OffsetBytes()
        +int Size()
        +int SizeBytes()
        +int BitfieldLSB()
        +int BitfieldMSB()
        +ToString()
    }
    
    CppField <|-- CppEnumField
    
    class CppEnumField {
        +CppEnumType DeclaringType
        +object Value
        +override ToString()
    }
```

Sources: [Il2CppInspector.Common/Cpp/CppField.cs:12-106]()

### Field Properties

Fields track their position within the containing type using bit-level precision to support bitfields:

| Property        | Description                                     |
|-----------------|-------------------------------------------------|
| `Name`          | Name of the field                               |
| `Type`          | Type of the field                               |
| `IsConst`       | Whether the field is const                      |
| `Offset`        | Bit offset of the field in the containing type  |
| `BitfieldSize`  | Size in bits if this is a bitfield, or 0        |
| `OffsetBytes`   | Byte offset of the field                        |
| `Size`          | Size of the field in bits                       |
| `SizeBytes`     | Size of the field in bytes                      |
| `BitfieldLSB`   | Least significant bit position for bitfields    |
| `BitfieldMSB`   | Most significant bit position for bitfields     |

Sources: [Il2CppInspector.Common/Cpp/CppField.cs:12-42]()

### Field Addition and Layout

When adding fields to complex types, the system calculates proper field alignment and handles special cases:

1. For structs, fields are placed sequentially with proper alignment
2. For unions, all fields share the same offset (0)
3. For bitfields, the system tracks bit-level offsets
4. Field alignment respects the natural alignment of the field's type

The `AddField` method in `CppComplexType` implements this logic:

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:304-369]()

## Type Generation from Reflection

The `CppDeclarationGenerator` is responsible for creating C++ type declarations from reflection data provided by the Type Model.

```mermaid
flowchart TD
    subgraph "Input"
        TM["TypeModel"]
        TI["TypeInfo"]
        MI["MethodInfo"]
    end
    
    subgraph "CppDeclarationGenerator"
        AsCType["AsCType()"]
        IncludeType["IncludeType()"]
        GenMethod["GenerateMethodDeclaration()"]
        GenFieldStruct["GenerateFieldStruct()"]
        GenTypeStruct["GenerateTypeStruct()"]
        GenVTable["GenerateVTableStruct()"]
    end
    
    subgraph "Output"
        ValueType["Value Type\nStructures"]
        RefType["Reference Type\nStructures"]
        VTable["VTable\nStructures"]
        StaticFields["Static Fields\nStructures"]
        Methods["Method\nDeclarations"]
    end
    
    TI --> IncludeType
    MI --> GenMethod
    
    IncludeType --> GenFieldStruct
    IncludeType --> GenTypeStruct
    IncludeType --> GenVTable
    
    AsCType --> GenFieldStruct
    AsCType --> GenMethod
    
    GenFieldStruct --> ValueType
    GenFieldStruct --> RefType
    GenTypeStruct --> VTable
    GenTypeStruct --> StaticFields
    GenMethod --> Methods
```

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:19-579]()

### Type Conversion Process

The type generation process follows these steps:

1. Convert C# primitive types to C++ types using a predefined mapping
2. Handle pointer, array, and by-ref types appropriately
3. Generate structures for value types, reference types, and VTables
4. Handle type inheritance according to compiler-specific rules
5. Generate correct field offsets and alignment

The `AsCType` method handles the conversion from TypeInfo to CppType:

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:66-81]()

### Field Structure Generation

The generator creates C++ structs that match the memory layout of the original IL2CPP types:

1. For value types (structs and enums), it generates both a raw value type and a boxed version.
2. For reference types (classes), it generates object structs with proper inheritance.

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:91-265]()

### Compiler-Specific Inheritance

Different C++ compilers use different memory layouts for class inheritance. The generator supports two main styles:

1. **MSVC Style**: Base classes are embedded directly as the first member
2. **GCC Style**: Fields from base classes are concatenated with derived class fields

This allows accurate representation of the memory layout regardless of the target compiler:

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:199-248]()

### VTable Generation

The generator also creates C++ representations of virtual method tables:

1. For non-abstract classes, it uses the actual VTable from reflection
2. For abstract classes, it fills in abstract methods using concrete implementations
3. Interface VTables are handled specially

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:360-392]()

## Unity Version Handling

The C++ type representation system adapts to different Unity and IL2CPP versions through the `UnityHeaders` and `UnityVersion` classes.

```mermaid
flowchart TD
    subgraph "Version Detection"
        UV["UnityVersion"]
        UVR["UnityVersionRange"]
        Binary["Il2CppBinary"]
    end
    
    subgraph "Header Selection"
        UH["UnityHeaders"]
        TH["Type Headers"]
        AH["API Headers"]
    end
    
    subgraph "Type Generation"
        CDG["CppDeclarationGenerator"]
        InheritStyle["Inheritance Style"]
    end
    
    UV --> UVR
    Binary --> UH
    UVR --> UH
    
    UH --> TH
    UH --> AH
    
    UH --> CDG
    CDG --> InheritStyle
```

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs:18-236](), [Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs:19-217]()

### Unity Version Representation

Unity versions follow a specific pattern (e.g., "5.3.6f1" or "2019.3.7") and are parsed and compared by the `UnityVersion` class.

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs:18-146]()

### Version-Specific Headers

Different Unity versions have different IL2CPP implementations. The system includes embedded header files for different Unity versions and selects the appropriate headers based on:

1. Metadata version from the IL2CPP binary
2. Exported API functions from the binary
3. Structural characteristics of the binary

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs:99-175]()

### Compiler Detection

The system attempts to detect which C++ compiler was used to generate the IL2CPP binary to ensure correct memory layout:

```csharp
// Configure inheritance style based on binary type
InheritanceStyle = CppCompiler.GuessFromImage(model.Package.BinaryImage);
```

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:45-46]()

## Integration with Application Model

The C++ type representation is integrated with the Application Model through the `CppDeclarationGenerator`, which is created by and stored in the `AppModel`.

```mermaid
flowchart TD
    subgraph "Models"
        TM["TypeModel"]
        AM["AppModel"]
    end
    
    subgraph "C++ Type System"
        CTC["CppTypeCollection"]
        CDG["CppDeclarationGenerator"]
    end
    
    subgraph "Output Generation"
        CS["C++ Scaffolding"]
    end
    
    TM --> AM
    AM --> CTC
    AM --> CDG
    CDG --> CS
    CTC --> CS
```

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:19-46]()

The `AppModel` maintains the `CppTypeCollection` and `CppDeclarationGenerator`, which are used by the C++ scaffolding output generator to create header files for reverse engineering tools like IDA Pro and Ghidra.

## Conclusion

The C++ type representation system in Il2CppInspector provides a flexible and accurate way to model C++ types that correspond to IL2CPP-compiled C# code. It handles the complexities of different type structures, memory layouts, and compiler variations to produce C++ header files that can be used in reverse engineering tools.

---

# Page: Application Model

# Application Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Model/AppMethod.cs](Il2CppInspector.Common/Model/AppMethod.cs)
- [Il2CppInspector.Common/Model/AppModel.cs](Il2CppInspector.Common/Model/AppModel.cs)
- [Il2CppInspector.Common/Model/AppType.cs](Il2CppInspector.Common/Model/AppType.cs)
- [Il2CppInspector.Common/MultiKeyDictionary.cs](Il2CppInspector.Common/MultiKeyDictionary.cs)

</details>



The Application Model (AppModel) is a core component of Il2CppInspector that represents the entire structure of an IL2CPP binary realized as C++ types and code, correlated with their .NET counterparts. It serves as a bridge between the raw binary data and a structured representation that enables automated static analysis of disassembly code. For information about the general type system, see [Type System](#3) and for the specific C++ representation of types, see [C++ Type Representation](#3.2).

## Overview and Purpose

The AppModel provides a comprehensive view of an IL2CPP application by mapping:

1. .NET types to their C++ representations
2. .NET methods to their C++ function implementations
3. String literals in the binary
4. Memory addresses to their corresponding code and data structures

This mapping enables reverse engineering tools to navigate between .NET abstractions and their concrete implementation in the compiled binary.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:19-21]()

## Core Components

The Application Model consists of three primary classes:

1. **AppModel**: The main container class that holds all types, methods, and metadata
2. **AppType**: A composite class that connects a .NET type with its C++ representation
3. **AppMethod**: A composite class that connects a .NET method with its C++ function pointer

```mermaid
classDiagram
    class AppModel {
        +TypeModel TypeModel
        +CppTypeCollection CppTypeCollection
        +List~CppType~ DependencyOrderedCppTypes
        +MultiKeyDictionary Methods
        +MultiKeyDictionary Types
        +Dictionary Strings
        +Build()
        +GetAddressMap()
    }
    
    class AppType {
        +string Group
        +CppComplexType CppType
        +CppComplexType CppValueType
        +TypeInfo Type
        +ulong TypeClassAddress
        +ulong TypeRefPtrAddress
    }
    
    class AppMethod {
        +string Group
        +CppFnPtrType CppFnPtrType
        +MethodBase Method
        +ulong MethodInfoPtrAddress
        +ulong MethodCodeAddress
    }
    
    AppModel --> "many" AppType : Contains
    AppModel --> "many" AppMethod : Contains
    AppModel --> "1" TypeModel : References
    AppType --> "1" CppComplexType : Maps to
    AppType --> "1" TypeInfo : Maps to
    AppMethod --> "1" CppFnPtrType : Maps to
    AppMethod --> "1" MethodBase : Maps to
```

Sources: [Il2CppInspector.Common/Model/AppModel.cs:21-46](), [Il2CppInspector.Common/Model/AppType.cs:13-49](), [Il2CppInspector.Common/Model/AppMethod.cs:13-43]()

## Data Structure and Organization

The AppModel uses several collections to organize and access the data:

### Key Collections

| Collection | Type | Purpose |
|------------|------|---------|
| `Methods` | MultiKeyDictionary<MethodBase, CppFnPtrType, AppMethod> | Maps .NET methods to C++ function pointers |
| `Types` | MultiKeyDictionary<TypeInfo, CppComplexType, AppType> | Maps .NET types to C++ types |
| `Strings` | Dictionary<ulong, string> | Maps addresses or ordinals to string literals |
| `CppTypeCollection` | CppTypeCollection | Contains all C++ types including Unity internal types |
| `DependencyOrderedCppTypes` | List<CppType> | C++ types ordered for code generation without forward dependencies |

The use of `MultiKeyDictionary` allows looking up composite objects by either their .NET component or their C++ component.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:36-52](), [Il2CppInspector.Common/MultiKeyDictionary.cs:24-32]()

### Memory Address Mappings

AppModel maintains several address mappings:

- For types:
  - `TypeClassAddress`: Address of the Il2CppClass object defining the type
  - `TypeRefPtrAddress`: Address of the Il2CppType* pointer referencing the type

- For methods:
  - `MethodInfoPtrAddress`: Address of the MethodInfo* pointer defining the method
  - `MethodCodeAddress`: Address of the compiled method code

These mappings are crucial for navigating between disassembly code and high-level types.

Sources: [Il2CppInspector.Common/Model/AppType.cs:29-34](), [Il2CppInspector.Common/Model/AppMethod.cs:25-31]()

## Building the Application Model

The AppModel is constructed through a multi-stage process that correlates information from the IL2CPP binary, metadata, and Unity version-specific headers.

```mermaid
flowchart TD
    subgraph "Input"
        typeMod["TypeModel"]
        binary["Il2CppBinary"]
        metadata["Metadata"]
    end
    
    subgraph "Construction Stages"
        init["1. Initialize\nDeclaration Generator"]
        parseHeaders["2. Parse Unity\nIL2CPP Headers"]
        addMethods["3. Add Method\nDefinitions"]
        addGeneric["4. Add Generic\nMethods"]
        addUsages["5. Add Types from\nMetadata Usages"]
        addStrings["6. Add String\nLiterals"]
        addUnused["7. Add Unused\nConcrete Types"]
    end
    
    subgraph "Output"
        appModel["AppModel"]
        appTypes["AppType Collection"]
        appMethods["AppMethod Collection"]
        cppTypes["C++ Type Collection"]
    end
    
    typeMod --> init
    binary --> init
    metadata --> init
    
    init --> parseHeaders
    parseHeaders --> addMethods
    addMethods --> addGeneric
    addGeneric --> addUsages
    addUsages --> addStrings
    addStrings --> addUnused
    
    addMethods --> appMethods
    addGeneric --> appMethods
    addUsages --> appTypes
    addUnused --> appTypes
    parseHeaders --> cppTypes
    
    appMethods --> appModel
    appTypes --> appModel
    cppTypes --> appModel
```

### Key Build Steps

1. **Initialize with Type Model**: AppModel is initialized with a TypeModel that contains reflection information.
2. **Select Unity Headers**: Determines the Unity version and loads appropriate header definitions.
3. **Process Methods**: Adds method definitions and their types to the model.
4. **Process Generic Methods**: Adds generic method definitions and their types.
5. **Process Metadata Usages**: Adds types referenced in the metadata usage list.
6. **Add String Literals**: Maps addresses to string literals in the binary.
7. **Find Unused Types**: Identifies and adds unused concrete value types.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:123-280]()

## Logical Grouping System

AppModel implements a logical grouping system that organizes types and methods into categories:

- `types_from_methods`: Types extracted from method definitions
- `types_from_generic_methods`: Types extracted from generic method definitions
- `types_from_usages`: Types extracted from metadata usage list
- `unused_concrete_types`: Concrete types not directly referenced

This grouping system allows for selective analysis and output generation.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:93-101](), [Il2CppInspector.Common/Model/AppModel.cs:180-267]()

## Integration with Il2CppInspector Pipeline

The AppModel sits at a key position in the Il2CppInspector processing pipeline, consuming the results of binary and metadata analysis and feeding into output generators.

```mermaid
flowchart LR
    subgraph "Input Processing"
        fileReader["File Format Readers"]
        metaReader["Metadata Reader"]
        typeMod["TypeModel"]
    end
    
    subgraph "Application Model"
        appMod["AppModel"]
        types["AppType Repository"]
        methods["AppMethod Repository"]
        strings["String Literals"]
        address["Address Mapping"]
    end
    
    subgraph "Output Generation"
        cpp["C++ Scaffolding"]
        python["Python Scripts"]
        json["JSON Metadata"]
    end
    
    fileReader --> typeMod
    metaReader --> typeMod
    typeMod --> appMod
    
    appMod --> types
    appMod --> methods
    appMod --> strings
    appMod --> address
    
    appMod --> cpp
    appMod --> python
    appMod --> json
```

Sources: [Il2CppInspector.Common/Model/AppModel.cs:56-88]()

## Static Analysis Capabilities

The AppModel provides several tools specifically designed for static analysis of IL2CPP binaries:

### Address Map

The `GetAddressMap()` method builds a comprehensive mapping between memory addresses and their corresponding code or data structures, enabling navigation of disassembly code.

### VTable Resolution

AppModel includes methods to:
- Get the byte offset to the vtable in Il2CppClass
- Calculate vtable method indexes from an offset from the start of Il2CppClass

These capabilities are particularly useful for analyzing virtual method calls in disassembly.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:321-345]()

## Usage Examples

### Finding a Method by Address

```csharp
// Get the address map
var addressMap = appModel.GetAddressMap();

// Look up a method by its address
var method = addressMap.FindMethod(0x1234ABCD);
if (method != null) {
    // Access the .NET method and C++ function info
    Console.WriteLine($".NET Method: {method.Method.Name}");
    Console.WriteLine($"C++ Signature: {method.CppFnPtrType}");
}
```

### Analyzing Type Relationships

```csharp
// Find a type by name
var type = appModel.TypeModel.TypesByFullName["UnityEngine.GameObject"];

// Get the corresponding C++ type
var appType = appModel.Types[type];

// Examine the C++ representation
Console.WriteLine($"C++ Type: {appType.CppType.Name}");
Console.WriteLine($"Type Class Address: 0x{appType.TypeClassAddress:X}");
```

## Relationship to Other Components

The AppModel works closely with:

1. **TypeModel**: Provides the .NET reflection information that AppModel correlates with C++ representations
2. **CppDeclarationGenerator**: Generates C++ type and method declarations from .NET types
3. **Output Generators**: Use AppModel to generate C++ scaffolding, Python scripts, or JSON metadata

The AppModel can be considered the "compiled form" of the TypeModel, augmented with platform-specific information about how the code is actually implemented in the target binary.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:57-68](), [Il2CppInspector.Common/Model/AppModel.cs:74-74]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Il2CppInspector.CLI/Program.cs](Il2CppInspector.CLI/Program.cs)
- [Il2CppInspector.CLI/Utils.cs](Il2CppInspector.CLI/Utils.cs)
- [Il2CppInspector.Common/Outputs/AssemblyShims.cs](Il2CppInspector.Common/Outputs/AssemblyShims.cs)
- [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs](Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs)
- [Il2CppInspector.Common/Outputs/CppScaffolding.cs](Il2CppInspector.Common/Outputs/CppScaffolding.cs)
- [Il2CppInspector.Common/Properties/Resources.Designer.cs](Il2CppInspector.Common/Properties/Resources.Designer.cs)
- [Il2CppInspector.Common/Properties/Resources.resx](Il2CppInspector.Common/Properties/Resources.resx)
- [Il2CppInspector.GUI/App.xaml.cs](Il2CppInspector.GUI/App.xaml.cs)
- [Il2CppInspector.GUI/MainWindow.xaml](Il2CppInspector.GUI/MainWindow.xaml)
- [Il2CppInspector.GUI/MainWindow.xaml.cs](Il2CppInspector.GUI/MainWindow.xaml.cs)
- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [Il2CppTests/update-expected-results.ps1](Il2CppTests/update-expected-results.ps1)
- [README.md](README.md)

</details>



## Purpose and Scope

The Output Generation system in Il2CppInspector transforms analyzed IL2CPP applications into multiple output formats that help reverse engineers and developers understand and work with IL2CPP applications. This system converts the internal application model into five main output formats:

1. C# code stubs - representing the original C# types, methods, and fields
2. .NET assembly shims (DLLs) - for use in decompilers and asset loading tools
3. C++ scaffolding - for disassembler annotations and DLL injection
4. Python scripts - for IDA Pro and Ghidra disassemblers
5. JSON metadata - for custom tools and analysis scripts

For information about how the application models that feed into the output generators are constructed, see [Type System](#3).

Sources: [README.md:17-39](), [Il2CppInspector.CLI/Program.cs:385-389]()

## Output Generator Architecture

The Output Generation system consists of several generator classes, each responsible for a specific output format:

```mermaid
graph TD
    subgraph "Application Models"
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end
    
    subgraph "Output Generators"
        CSGen["CSharpCodeStubs"]
        DLLGen["AssemblyShims"]
        CPPGen["CppScaffolding"]
        PyGen["PythonScript"]
        JSONGen["JSONMetadata"]
    end
    
    subgraph "Output Files"
        CS["C# Source Files"]
        DLL[".NET Assembly DLLs"]
        CPP["C++ Project Files"]
        PY["Python Scripts"]
        JSON["JSON Metadata File"]
    end
    
    TypeMod --> CSGen
    TypeMod --> DLLGen
    AppMod --> CPPGen
    AppMod --> PyGen
    AppMod --> JSONGen
    
    CSGen --> CS
    DLLGen --> DLL
    CPPGen --> CPP
    PyGen --> PY
    JSONGen --> JSON
```

Sources: [Il2CppTests/TestRunner.cs:111-191](), [Il2CppInspector.CLI/Program.cs:385-447]()

The following table summarizes the output generators and their corresponding class implementations:

| Output Type | Generator Class | Input Model | Primary Output |
|-------------|----------------|-------------|----------------|
| C# Stubs | `CSharpCodeStubs` | `TypeModel` | `.cs` files |
| .NET DLLs | `AssemblyShims` | `TypeModel` | `.dll` assemblies |
| C++ Scaffolding | `CppScaffolding` | `AppModel` | `.h` and `.cpp` files |
| Python Scripts | `PythonScript` | `AppModel` | `.py` scripts |
| JSON Metadata | `JSONMetadata` | `AppModel` | `.json` file |

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:18-22](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:59-63](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:18-26]()

## Output Generation Process

The following diagram shows the relationship between the output generators, their primary methods, and the files they produce:

```mermaid
graph TD
    subgraph "Output Generator Classes"
        CSGen["CSharpCodeStubs"]
        DLLGen["AssemblyShims"]
        CPPGen["CppScaffolding"]
        PyGen["PythonScript"]
        JSONGen["JSONMetadata"]
    end
    
    subgraph "Key Methods"
        CSMethods["WriteSingleFile\nWriteFilesByNamespace\nWriteFilesByAssembly\nWriteFilesByClass\nWriteFilesByClassTree\nWriteSolution"]
        DLLMethods["Write"]
        CPPMethods["Write\nWriteTypes"]
        PyMethods["WriteScriptToFile"]
        JSONMethods["Write"]
    end
    
    subgraph "Generated Files"
        CSFiles["types.cs\nnamespace.cs files\nassembly.cs files\nclass.cs files\nIl2CppProject.sln"]
        DLLFiles["Il2CppInspector.dll\nassembly.dll files"]
        CPPFiles["il2cpp-types.h\nil2cpp-functions.h\nil2cpp-types-ptr.h\nil2cpp-api-functions.h\nil2cpp-api-functions-ptr.h\nIL2CppDLL.sln"]
        PyFiles["il2cpp.py"]
        JSONFiles["metadata.json"]
    end
    
    CSGen --> CSMethods
    DLLGen --> DLLMethods
    CPPGen --> CPPMethods
    PyGen --> PyMethods
    JSONGen --> JSONMethods
    
    CSMethods --> CSFiles
    DLLMethods --> DLLFiles
    CPPMethods --> CPPFiles
    PyMethods --> PyFiles
    JSONMethods --> JSONFiles
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:55-181](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:497-551](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:95-250]()

## C# Code Stubs Generator

The `CSharpCodeStubs` class generates C# code that represents the IL2CPP application's types, methods, properties, and other members. These stubs help developers understand the structure of the original C# code.

### Features

- Multiple output layouts:
  - **Single file**: All types in a single C# file
  - **File per namespace**: One file per namespace in folders
  - **File per assembly**: One file per assembly
  - **File per class**: One file per class in namespace folders
  - **Tree layout**: One file per class in assembly and namespace folders
- Namespace exclusion filtering
- Code compilation improvement options
- Metadata suppression option
- Visual Studio solution generation

### Methods

The main methods in `CSharpCodeStubs` are:

```
WriteSingleFile(string outFile)
WriteSingleFile<TKey>(string outFile, Func<TypeInfo, TKey> orderBy)
WriteFilesByNamespace<TKey>(string outPath, Func<TypeInfo, TKey> orderBy, bool flattenHierarchy)
WriteFilesByAssembly<TKey>(string outPath, Func<TypeInfo, TKey> orderBy, bool separateAttributes)
WriteFilesByClass(string outPath, bool flattenHierarchy)
WriteFilesByClassTree(string outPath, bool separateAttributes)
WriteSolution(string outPath, string unityPath, string unityAssembliesPath)
```

### Usage Example

```csharp
var csharp = new CSharpCodeStubs(model) {
    ExcludedNamespaces = Constants.DefaultExcludedNamespaces,
    SuppressMetadata = false,
    MustCompile = true
};

// Generate a single file
csharp.WriteSingleFile("types.cs");

// Or create a Visual Studio solution
csharp.WriteSolution("output", unityPath, unityAssembliesPath);
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:55-181](), [Il2CppTests/TestRunner.cs:140-150](), [Il2CppInspector.GUI/MainWindow.xaml.cs:442-526]()

## .NET Assembly Shims Generator

The `AssemblyShims` class creates .NET assembly DLL files that mimic the structure of the original IL2CPP application. These can be loaded into tools like ILSpy, dnSpy, or used with Unity asset loading utilities like AssetStudio.

### Features

- Creates one DLL per IL2CPP assembly
- Applies custom attributes with metadata (addresses, offsets, etc.)
- Preserves type hierarchy and relationships
- Recreates method signatures and parameters
- Includes token information from the original assemblies

### Methods

The primary method in `AssemblyShims` is:

```
Write(string outputPath, EventHandler<string> statusCallback = null)
```

### Implementation Details

The `AssemblyShims` class uses the dnlib library to:
1. Create a base assembly with custom attribute definitions
2. Create assemblies for each IL2CPP assembly
3. Add types, methods, properties, and other members
4. Add custom attributes that store IL2CPP metadata
5. Write the assemblies to disk

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:88-496](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:497-551]()

## C++ Scaffolding Generator

The `CppScaffolding` class generates C++ header and source files that provide a scaffolding for working with the IL2CPP binary. This output is particularly useful for DLL injection projects or for analyzing the application with debuggers like x64dbg.

### Generated Files

The generator produces several files:

- **il2cpp-types.h**: Type definitions for IL2CPP internal types and application types
- **il2cpp-functions.h**: Function pointer signatures for all methods
- **il2cpp-types-ptr.h**: Addresses of all type information classes
- **il2cpp-api-functions.h**: Signatures for IL2CPP API functions
- **il2cpp-api-functions-ptr.h**: Addresses of IL2CPP API functions
- **Additional framework files** for DLL injection projects
- **Visual Studio project files** for easy compilation

### Methods

The primary methods in `CppScaffolding` are:

```
Write(string projectPath)
WriteTypes(string typeHeaderFile)
```

### Usage Example

```csharp
var cpp = new CppScaffolding(appModel);

// Generate C++ scaffolding with all files
cpp.Write("output");

// Or just the type definitions
cpp.WriteTypes("output/il2cpp-types.h");
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:28-94](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:95-250]()

## Python Script Generator

The `PythonScript` class creates Python scripts for disassemblers like IDA Pro and Ghidra. These scripts annotate the IL2CPP binary with type and function information, making reverse engineering significantly easier.

### Features

- Support for both IDA Pro and Ghidra
- Adds type definitions to the disassembler database
- Creates function definitions with proper signatures
- Adds comments for methods showing their .NET signatures
- Names string literals, metadata references, and API functions

### Usage Example

```csharp
var python = new PythonScript(appModel);

// Generate a Python script for IDA Pro
python.WriteScriptToFile("output.py", "IDA", "il2cpp-types.h", "metadata.json");

// Or for Ghidra
python.WriteScriptToFile("output.py", "Ghidra", "il2cpp-types.h", "metadata.json");
```

Sources: [Il2CppTests/TestRunner.cs:183-190](), [Il2CppInspector.GUI/MainWindow.xaml.cs:530-554]()

## JSON Metadata Generator

The `JSONMetadata` class creates a JSON file containing detailed metadata about the IL2CPP application. This metadata can be used by other tools or custom scripts for further analysis.

### Content Structure

The JSON output includes:

- **addressMap**: Contains addresses of methods, type information, string literals, etc.
  - **methodDefinitions**: Contains addresses and signatures of all methods
  - **typeInfoPointers**: Contains addresses for class definitions
  - **methodInfoPointers**: Contains addresses for method info structures
  - **stringLiterals**: Contains addresses and content of string literals
  - **functionAddresses**: Contains addresses of all identified functions
  - **apis**: Contains addresses and signatures of IL2CPP API functions

### Usage Example

```csharp
var json = new JSONMetadata(appModel);

// Generate JSON metadata
json.Write("metadata.json");
```

Sources: [Il2CppTests/TestRunner.cs:165-173](), [README.md:520-567]()

## Integration with User Interfaces

The output generators are used by both the Command Line Interface (CLI) and Graphical User Interface (GUI) applications.

### CLI Integration

In the CLI, the user specifies which outputs to generate using command-line arguments:

```
--cs-out <path>     Output path for C# code stubs
--dll-out <path>    Output path for .NET assembly shims
--cpp-out <path>    Output path for C++ scaffolding
--py-out <path>     Output path for Python scripts
--json-out <path>   Output path for JSON metadata
```

The CLI creates appropriate output generators and calls their methods based on the provided arguments.

```mermaid
graph TD
    subgraph "CLI Application Flow"
        ParseArgs["Parse Arguments"]
        LoadFiles["Load IL2CPP Files"]
        CreateModels["Create Models"]
        GenerateOutputs["Generate Outputs"]
    end
    
    subgraph "Output Generation"
        CheckCS["C# Stubs Requested?"]
        CheckDLL["DLL Shims Requested?"]
        CheckCPP["C++ Scaffolding Requested?"]
        CheckPY["Python Script Requested?"]
        CheckJSON["JSON Metadata Requested?"]
        
        GenCS["Generate C# Stubs"]
        GenDLL["Generate DLL Shims"]
        GenCPP["Generate C++ Scaffolding"]
        GenPY["Generate Python Script"]
        GenJSON["Generate JSON Metadata"]
    end
    
    ParseArgs --> LoadFiles
    LoadFiles --> CreateModels
    CreateModels --> GenerateOutputs
    
    GenerateOutputs --> CheckCS
    GenerateOutputs --> CheckDLL
    GenerateOutputs --> CheckCPP
    GenerateOutputs --> CheckPY
    GenerateOutputs --> CheckJSON
    
    CheckCS -- Yes --> GenCS
    CheckDLL -- Yes --> GenDLL
    CheckCPP -- Yes --> GenCPP
    CheckPY -- Yes --> GenPY
    CheckJSON -- Yes --> GenJSON
```

Sources: [Il2CppInspector.CLI/Program.cs:49-63](), [Il2CppInspector.CLI/Program.cs:385-447]()

### GUI Integration

In the GUI application, the user selects the desired output format using radio buttons and configures options through checkboxes and other controls. When the "Export" button is clicked, the application creates the appropriate output generator and calls its methods.

Sources: [Il2CppInspector.GUI/MainWindow.xaml:228-271](), [Il2CppInspector.GUI/MainWindow.xaml.cs:427-608]()

## Conclusion

The Output Generation system is a central component of Il2CppInspector, providing multiple ways to explore and understand IL2CPP applications. Each output format serves a different purpose in the reverse engineering workflow:

- **C# Code Stubs**: Provide a readable representation of the original C# code
- **DLL Assembly Shims**: Enable use of .NET decompilers and asset loading tools
- **C++ Scaffolding**: Support DLL injection and debugging
- **Python Scripts**: Enhance disassembly with type and function information
- **JSON Metadata**: Support custom analysis tools

Together, these outputs form a comprehensive toolkit for reverse engineers working with IL2CPP applications.

Sources: [README.md:17-39](), [Il2CppInspector.CLI/Program.cs:385-447]()

---

# Page: C# Code Stubs

# C# Code Stubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Il2CppInspector.CLI/Utils.cs](Il2CppInspector.CLI/Utils.cs)
- [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs](Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs)
- [Il2CppInspector.Common/Outputs/CppScaffolding.cs](Il2CppInspector.Common/Outputs/CppScaffolding.cs)
- [Il2CppInspector.Common/Properties/Resources.Designer.cs](Il2CppInspector.Common/Properties/Resources.Designer.cs)
- [Il2CppInspector.Common/Properties/Resources.resx](Il2CppInspector.Common/Properties/Resources.resx)
- [Il2CppTests/update-expected-results.ps1](Il2CppTests/update-expected-results.ps1)

</details>



The C# Code Stubs module is a key output generator in Il2CppInspector that reconstructs C# class definitions from IL2CPP binaries. It produces readable C# source files that mirror the original code structure of the application, enabling reverse engineers to understand the application's architecture without having the original source code. For actual compiled .NET assemblies that can be loaded by tools like dnSpy, see [.NET Assembly Shims](#4.2).

## Overview

The C# Code Stubs generator takes the internal TypeModel representation of IL2CPP binaries and generates C# source code that closely resembles the original application structure. The output includes namespaces, classes, interfaces, enums, fields, properties, methods, events, and other C# language constructs.

```mermaid
flowchart TD
    TypeModel["TypeModel"] --> CSharpCodeStubs["CSharpCodeStubs"]
    CSharpCodeStubs --> Output["C# Source Files"]
    TypeModel -->|"Contains"| Assemblies["Assemblies"]
    Assemblies -->|"Contain"| Types["TypeInfo Objects"]
    Types -->|"Contain"| Members["Fields, Methods,\nProperties, Events"]
    CSharpCodeStubs --> Options["Output Options"]
    Options -->|"Controls"| Output
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:22-46]()

## Key Features

- **Multiple Output Organizations**: Generate code as a single file, grouped by namespace, assembly, class, or in a hierarchical directory structure
- **Visual Studio Solution Generation**: Create complete Visual Studio solutions with project references
- **Metadata Annotations**: Include optional metadata comments with memory addresses and offsets
- **Customization Options**: Control output format and content through configuration options
- **Complete Type System Support**: Handles classes, structs, interfaces, enums, delegates, generics, and nested types

## Output Organizations

The C# Code Stubs generator offers several ways to organize the generated code:

| Organization Method | Description | Main Method |
|---------------------|-------------|------------|
| Single File | All types in one file | `WriteSingleFile()` |
| By Namespace | Types grouped by namespace | `WriteFilesByNamespace()` |
| By Assembly | Types grouped by assembly | `WriteFilesByAssembly()` |
| By Class | Each class in a separate file | `WriteFilesByClass()` |
| Class Tree | Hierarchical directory structure | `WriteFilesByClassTree()` |
| Visual Studio Solution | Complete solution with projects | `WriteSolution()` |

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:55-181]()

```mermaid
flowchart TB
    subgraph "Input"
        TypeModel["TypeModel"]
    end
    
    subgraph "CSharpCodeStubs"
        CSGen["CSharpCodeStubs Class"]
        
        subgraph "Output Methods"
            WriteSingle["WriteSingleFile()"]
            WriteNamespace["WriteFilesByNamespace()"]
            WriteAssembly["WriteFilesByAssembly()"]
            WriteClass["WriteFilesByClass()"]
            WriteTree["WriteFilesByClassTree()"]
            WriteSln["WriteSolution()"]
        end
    end
    
    subgraph "Output"
        Single["Single .cs File"]
        Namespace["Namespace-based Files"]
        Assembly["Assembly-based Files"]
        Class["Class-based Files"]
        Tree["Hierarchical Directory Structure"]
        Solution["Visual Studio Solution"]
    end
    
    TypeModel --> CSGen
    CSGen --> WriteSingle & WriteNamespace & WriteAssembly & WriteClass & WriteTree & WriteSln
    WriteSingle --> Single
    WriteNamespace --> Namespace
    WriteAssembly --> Assembly
    WriteClass --> Class
    WriteTree --> Tree
    WriteSln --> Solution
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:55-112]()

## Customization Options

The C# Code Stubs generator provides several options to customize the output:

| Option | Description |
|--------|-------------|
| `ExcludedNamespaces` | List of namespace prefixes whose contents should be skipped |
| `MustCompile` | Makes adjustments to ensure the generated code compiles |
| `SuppressMetadata` | Suppresses binary metadata in code comments |

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:28-34]()

### Example of MustCompile Mode Adjustments

When `MustCompile` is enabled, the generator makes several adjustments to the output:

- Adds dummy constructors where needed to avoid compiler errors
- Skips compiler-generated types and methods
- Ensures struct constructors initialize all fields
- Adds required default accessors for properties
- Handles indexers correctly with the DefaultMemberAttribute

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:377-378](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:528-532]()

## Generation Process

The C# Code Stubs generator follows a well-defined process to generate code:

```mermaid
flowchart TD
    Initialize["Initialize CSharpCodeStubs"] --> SelectFormat["Select Output Format"]
    SelectFormat --> ProcessTypes["Process Types"]
    ProcessTypes --> GenerateCode["Generate Type Definitions"]
    
    subgraph "Type Processing"
        GenerateCode --> Fields["Process Fields"]
        GenerateCode --> Properties["Process Properties"]
        GenerateCode --> Events["Process Events"]
        GenerateCode --> NestedTypes["Process Nested Types"]
        GenerateCode --> Constructors["Process Constructors"]
        GenerateCode --> Methods["Process Methods"]
    end
    
    subgraph "Output Processing"
        Fields & Properties & Events & NestedTypes & Constructors & Methods --> Assembly["Collect Assembly Info"]
        Assembly --> WriteUsings["Write Using Directives"]
        WriteUsings --> WriteAssemblyAttributes["Write Assembly Attributes"]
        WriteAssemblyAttributes --> WriteCode["Write Type Definitions"]
    end
    
    WriteCode --> FinalOutput["Output Files"]
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:183-348]()

## Code Generation Features

The C# Code Stubs generator handles a wide range of C# language features:

### Type Definition Handling

- Classes, structs, interfaces, enums
- Access modifiers (public, private, internal, etc.)
- Type modifiers (abstract, sealed, static)
- Base classes and implemented interfaces
- Generic type parameters and constraints
- Nested types

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:585-649]()

### Member Handling

- Fields with modifiers, types, and default values
- Properties with get/set accessors and access modifiers
- Events with add/remove accessors
- Constructors with parameters
- Methods with parameters, return types, and modifiers
- Operator overloads and conversion operators
- Extension methods

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:389-434](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:437-492](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:494-517](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:523-570](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:652-687]()

### Special Type Handling

- Enumerations with underlying types
- Delegates with proper method signatures
- Fixed buffers
- Compiler-generated types (optional)
- Generic parameters with constraints

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:599-612](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:638-641]()

## Solution Generation

The C# Code Stubs generator can create complete Visual Studio solutions with proper project references:

```mermaid
flowchart TD
    WriteFiles["WriteFilesByClassTree()"] -->|"Creates C# Files"| AssemblyFiles["C# Files in Assembly Folders"]
    AssemblyFiles --> CreateProjects["Create .csproj Files"]
    CreateProjects --> AssemblyProjects["Assembly Projects"]
    AssemblyProjects --> CreateSolution["Create .sln File"]
    CreateSolution --> Solution["Complete VS Solution"]
```

This feature creates:
- An assembly-specific folder for each assembly
- A .csproj file for each assembly with proper references
- A .sln file linking all projects together

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:115-181]()

## Implementation Details

### Core Components

1. **TypeModel Processing**: Uses the TypeModel to access type definitions, fields, methods, etc.
2. **Code Generation**: Generates C# code for each type and member
3. **File Output**: Writes the generated code to files in the specified organization

### Key Methods

| Method | Purpose |
|--------|---------|
| `writeFile()` | Core method for writing types to a file |
| `generateType()` | Generates code for a single type |
| `generateMethod()` | Generates code for a method |
| `generateAssemblyInfo()` | Generates assembly attributes |

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:183-348](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:375-649](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:652-687](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:350-373]()

### Metadata Integration

When `SuppressMetadata` is false, the generator includes comments with:
- Field offsets: `// 0xXX`
- Method addresses: `// 0xAAAAAAAA`
- Type definition indices: `// TypeDefIndex: N`
- Default value metadata addresses: `// Metadata: 0xAAAAAAAA`

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:419-430](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:566-567](), [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:625-626]()

## Integration with Other Components

The C# Code Stubs generator integrates with other Il2CppInspector components:

```mermaid
flowchart LR
    subgraph "Analysis Components"
        IL2CPPBinary["IL2CPP Binary"]
        Metadata["Metadata"]
        Inspector["Il2CppInspector"]
        TypeModel["TypeModel"]
    end
    
    subgraph "Output Generators"
        CSStubs["CSharpCodeStubs"]
        DLLGen["AssemblyShims"]
        CPPGen["CppScaffolding"]
        PythonGen["PythonScript"]
        JSONGen["JSONMetadata"]
    end
    
    IL2CPPBinary & Metadata --> Inspector
    Inspector --> TypeModel
    TypeModel --> CSStubs & DLLGen
    TypeModel --> CPPGen & PythonGen & JSONGen
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:22-46]()

## Example Output Structure

When using the hierarchical directory structure (`WriteFilesByClassTree()`), the output might look like:

```
OutputDirectory/
├── Assembly1/
│   ├── Namespace1/
│   │   ├── Class1.cs
│   │   └── Class2.cs
│   └── Namespace2/
│       └── Class3.cs
├── Assembly2/
│   └── Namespace3/
│       ├── Class4.cs
│       └── Class5.cs
└── ProjectName.sln
```

Sources: [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs:90-113]()

## Limitations

- Generated code may not be 100% functionally equivalent to the original
- IL2CPP compilation process loses some .NET metadata
- Complex language features may not be perfectly reconstructed
- When `MustCompile` is enabled, some details might be altered to ensure compilation succeeds
- Generated code is intended for analysis, not for recompilation and running

---

# Page: .NET Assembly Shims

# .NET Assembly Shims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.CLI/Program.cs](Il2CppInspector.CLI/Program.cs)
- [Il2CppInspector.Common/Outputs/AssemblyShims.cs](Il2CppInspector.Common/Outputs/AssemblyShims.cs)
- [Il2CppInspector.GUI/App.xaml.cs](Il2CppInspector.GUI/App.xaml.cs)
- [Il2CppInspector.GUI/MainWindow.xaml](Il2CppInspector.GUI/MainWindow.xaml)
- [Il2CppInspector.GUI/MainWindow.xaml.cs](Il2CppInspector.GUI/MainWindow.xaml.cs)

</details>



## Purpose and Scope

.NET Assembly Shims is an output generator module in Il2CppInspector that creates .NET DLL files which mirror the structure of the original assemblies in an IL2CPP application. These DLLs contain reconstructed type definitions, method signatures, and IL2CPP-specific metadata that help reverse engineers reference and understand the original .NET code structure. Unlike the C# code stub generator ([C# Code Stubs](#4.1)), which produces source code files, Assembly Shims creates compiled assemblies that can be directly referenced in other .NET projects or viewed in decompilers.

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:58-64]()

## Architecture

The Assembly Shims component is one of several output generators in Il2CppInspector, positioned after the core type model has been constructed from the IL2CPP binary and metadata files.

### Integration with Il2CppInspector System

```mermaid
flowchart TB
    subgraph "Input Files"
        IL2CPP["IL2CPP Binary"]
        Meta["IL2CPP Metadata"]
    end
    
    subgraph "Core Pipeline"
        Inspector["Il2CppInspector Core"]
        TypeModel["TypeModel"]
    end
    
    subgraph "Output Generators"
        CSharp["CSharpCodeStubs"]
        Shims["AssemblyShims"]
        Cpp["CppScaffolding"]
        Python["PythonScript"]
        JSON["JSONMetadata"]
    end
    
    IL2CPP --> Inspector
    Meta --> Inspector
    Inspector --> TypeModel
    
    TypeModel --> CSharp
    TypeModel --> Shims
    TypeModel --> Cpp
    TypeModel --> Python
    TypeModel --> JSON
    
    Shims --> DLLs["Assembly Shim DLLs"]
```

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:58-86](), [Il2CppInspector.GUI/MainWindow.xaml.cs:620-629](), [Il2CppInspector.CLI/Program.cs:483-488]()

### Assembly Shims Internal Architecture

```mermaid
classDiagram
    class AssemblyShims {
        -TypeModel model
        -Dictionary~Assembly,ModuleDef~ modules
        -bool SuppressMetadata
        +AssemblyShims(TypeModel model)
        +Write(string outputPath)
    }
    
    class TypeModel {
        +List~Assembly~ Assemblies
        +Dictionary TypesByDefinitionIndex
        +Dictionary TypesByFullName
    }
    
    class ModuleDef {
        +Types
        +Assembly
        +Write()
    }
    
    class TypeDefUser {
        +Name
        +Namespace
        +Attributes
        +Methods
        +Fields
        +Properties
        +Events
    }
    
    AssemblyShims --> TypeModel : uses
    AssemblyShims --> ModuleDef : creates
    ModuleDef --> TypeDefUser : contains
    TypeModel --> Assembly : contains
```

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:58-86](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:495-551]()

## How Assembly Shims Works

The Assembly Shims generator works by recreating .NET assembly definitions that mimic the original assemblies using the dnlib library. It transforms Il2CppInspector's internal type model into .NET assemblies that can be saved as DLL files.

### Generation Workflow

```mermaid
flowchart TD
    Start["Start Generation"] --> BaseAssembly["Create Base Assembly\nwith Custom Attributes"]
    BaseAssembly --> BlankAssemblies["Generate Blank\nAssemblies for Each\nOriginal Assembly"]
    BlankAssemblies --> AddAssemblyAttrs["Add Assembly\nCustom Attributes"]
    AddAssemblyAttrs --> AddTypes["Add All Types\nto Assemblies"]
    AddTypes --> Save["Write All\nAssemblies to Disk"]
    
    subgraph "For Each Type"
        CreateType["Create Type Definition"] --> AddFields["Add Fields"]
        AddFields --> AddProperties["Add Properties"]
        AddProperties --> AddEvents["Add Events"]
        AddEvents --> AddMethods["Add Methods"]
        AddMethods --> AddCustomAttrs["Add Custom Attributes"]
    end
    
    AddTypes --> CreateType
```

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:495-551](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:162-215]()

### Custom Attributes 

The Assembly Shims generator creates a base assembly called `Il2CppInspector.dll` that contains several custom attribute types. These attributes are applied to the generated assemblies to provide additional metadata about the original IL2CPP code:

| Attribute | Purpose |
|-----------|---------|
| `AddressAttribute` | Stores method pointer addresses (RVA, Offset, VA, Slot) |
| `FieldOffsetAttribute` | Stores field offset information for instance fields |
| `StaticFieldOffsetAttribute` | Stores field offset information for static fields |
| `AttributeAttribute` | Stores information about custom attributes in the original code |
| `MetadataOffsetAttribute` | Stores metadata address information |
| `MetadataPreviewAttribute` | Provides a preview of binary metadata |
| `TokenAttribute` | Stores metadata token values |

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:88-144](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:221-255]()

## Type System Reconstruction

The Assembly Shims generator recreates the full .NET type system from the IL2CPP application:

```mermaid
flowchart LR
    subgraph "Input Types"
        TypeInfo["TypeInfo in TypeModel"]
        MethodInfo["MethodInfo"]
        FieldInfo["FieldInfo"]
        PropertyInfo["PropertyInfo"]
        EventInfo["EventInfo"]
    end
    
    subgraph "Output Types"
        TypeDef["TypeDefUser"]
        MethodDef["MethodDefUser"]
        FieldDef["FieldDefUser"]
        PropertyDef["PropertyDefUser"]
        EventDef["EventDefUser"]
    end
    
    TypeInfo --> TypeDef
    MethodInfo --> MethodDef
    FieldInfo --> FieldDef
    PropertyInfo --> PropertyDef
    EventInfo --> EventDef
    
    TypeDef --> Assembly["Assembly DLL"]
```

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:162-215](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:218-411]()

### Advanced Type Features

The Assembly Shims generator handles complex type system features:

- **Generic Types and Methods**: Creates proper generic parameters with constraints
- **Nested Types**: Preserves the original type nesting hierarchy
- **Type References**: Sets up correct references between types across assemblies
- **Method Bodies**: Generates minimal method bodies for non-abstract methods

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:168-177](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:183-186](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:359-385]()

## Configuration Options

The Assembly Shims generator supports the following configuration options:

| Option | Description |
|--------|-------------|
| `SuppressMetadata` | When set to true, skips generating the custom attributes with metadata information |
| `outputPath` | The directory where the assembly DLL files will be written |

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:61-62](), [Il2CppInspector.GUI/MainWindow.xaml.cs:619-628]()

### Usage from the CLI

```
Il2CppInspector.exe --dll-out <output-path> [--suppress-dll-metadata]
```

The `--dll-out` option specifies the output directory for the DLL files (default: "dll").
The `--suppress-dll-metadata` option suppresses all metadata attributes in the generated DLLs.

Sources: [Il2CppInspector.CLI/Program.cs:62-99](), [Il2CppInspector.CLI/Program.cs:483-488]()

### Usage from the GUI

In the GUI, select ".NET assembly shim DLLs" as the output type. You can optionally check "Suppress output of all metadata attributes" to disable the inclusion of metadata information.

Sources: [Il2CppInspector.GUI/MainWindow.xaml:352-354](), [Il2CppInspector.GUI/MainWindow.xaml.cs:610-629]()

## Technical Implementation

### Type Conversion Process

The Assembly Shims generator converts Il2CppInspector type model objects to dnlib objects using a series of conversion methods:

```mermaid
flowchart TD
    TypeInfo["TypeInfo"] --> GetTypeRef["GetTypeRef()"]
    GetTypeRef --> ITypeDefOrRef["ITypeDefOrRef"]
    
    TypeInfo --> GetTypeSig["GetTypeSig()"]
    GetTypeSig --> GetTypeSigImpl["GetTypeSigImpl()"]
    GetTypeSigImpl --> TypeSig["TypeSig"]
    
    subgraph "Handle Special Type Cases"
        GenericTypeParam["Generic Parameters"]
        Array["Arrays"]
        Pointer["Pointers"]
        ByRef["By Reference"]
        GenericInstance["Generic Instances"]
    end
    
    GetTypeSigImpl --> GenericTypeParam
    GetTypeSigImpl --> Array
    GetTypeSigImpl --> Pointer
    GetTypeSigImpl --> ByRef
    GetTypeSigImpl --> GenericInstance
```

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:439-494]()

### Assembly Creation and Writing Process

```mermaid
flowchart TB
    CreateBaseAsm["CreateBaseAssembly()"] --> CustomAttrs["Create Custom Attributes"]
    CustomAttrs --> CreateAsms["Create Empty Assemblies\nfor Each Original Assembly"]
    CreateAsms --> AddAssemblyAttrs["Add Assembly Attributes\nand Token Information"]
    AddAssemblyAttrs --> AddAllTypes["Add All Types to\nTheir Assemblies"]
    AddAllTypes --> WriteAllAsms["Write All Assemblies\nto Disk"]
    
    subgraph "Custom Creation Methods"
        CreateType["CreateType()"]
        AddField["AddField()"]
        AddProperty["AddProperty()"]
        AddEvent["AddEvent()"]
        AddMethod["AddMethod()"]
        AddCustomAttribute["AddCustomAttribute()"]
    end
    
    AddAllTypes --> CreateType
    CreateType --> AddField
    CreateType --> AddProperty
    CreateType --> AddEvent
    CreateType --> AddMethod
    CreateType --> AddCustomAttribute
```

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:88-144](), [Il2CppInspector.Common/Outputs/AssemblyShims.cs:495-551]()

## Example Use Cases

1. **Reference in .NET Projects**: The generated DLLs can be referenced in other .NET projects, allowing developers to write code against the original types without having access to the source code.

2. **Analysis in Decompilers**: The DLLs can be loaded in .NET decompilers like JetBrains dotPeek, dnSpy, or ILSpy to explore the type system.

3. **Runtime Hooking**: When combined with other tools, these DLLs can assist in creating runtime hooks into IL2CPP applications by providing the correct type definitions and offsets.

4. **Documentation**: The DLLs provide an easily browsable reference of the application's type system with metadata that helps understand the memory layout.

Sources: [Il2CppInspector.Common/Outputs/AssemblyShims.cs:58-64](), [Il2CppInspector.GUI/MainWindow.xaml.cs:620-629]()

## Relationship with Other Outputs

Assembly Shims complements other output types in Il2CppInspector:

- **C# Code Stubs**: Generate source code files, while Assembly Shims generate compiled assemblies
- **C++ Scaffolding**: Focuses on C++ level details, while Assembly Shims presents the .NET view
- **Python Scripts**: Help with disassembly tools, while Assembly Shims help with .NET analysis tools

Sources: [Il2CppInspector.CLI/Program.cs:371-389]()

---

# Page: C++ Scaffolding

# C++ Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Il2CppInspector.CLI/Utils.cs](Il2CppInspector.CLI/Utils.cs)
- [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs](Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs)
- [Il2CppInspector.Common/Cpp/CppField.cs](Il2CppInspector.Common/Cpp/CppField.cs)
- [Il2CppInspector.Common/Cpp/CppType.cs](Il2CppInspector.Common/Cpp/CppType.cs)
- [Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs](Il2CppInspector.Common/Outputs/CSharpCodeStubs.cs)
- [Il2CppInspector.Common/Outputs/CppScaffolding.cs](Il2CppInspector.Common/Outputs/CppScaffolding.cs)
- [Il2CppInspector.Common/Properties/Resources.Designer.cs](Il2CppInspector.Common/Properties/Resources.Designer.cs)
- [Il2CppInspector.Common/Properties/Resources.resx](Il2CppInspector.Common/Properties/Resources.resx)
- [Il2CppTests/update-expected-results.ps1](Il2CppTests/update-expected-results.ps1)

</details>



The C++ Scaffolding module is a key component of Il2CppInspector that generates C++ code representing the structure of an IL2CPP application. It provides a complete Visual Studio project with C++ declarations of application types, method signatures, and API functions extracted from the binary, allowing developers to interact with and modify the compiled IL2CPP application.

This page covers the generation process, output structure, and usage of the C++ scaffolding. For information on C# code stubs generation, see [C# Code Stubs](#4.1), and for .NET assembly shims, see [.NET Assembly Shims](#4.2).

## Overview and Purpose

The C++ Scaffolding system converts the IL2CPP application model into C++ code that represents the application's structure. This enables reverse engineers to:

1. Understand type layouts in memory
2. Call application methods directly from C++ code
3. Hook functions using a consistent API
4. Create DLL injection mods for IL2CPP applications

The output is a complete Visual Studio project that can be compiled as a DLL for injection into the target application.

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:18-26]()

## Architecture

The C++ Scaffolding module fits into the Il2CppInspector pipeline as one of the output generators, taking the `AppModel` as input and producing C++ code as output.

```mermaid
flowchart TD
    subgraph "Input Models"
        AppMod["AppModel"]
        TypeMod["TypeModel"]
    end
    
    subgraph "C++ Scaffolding System"
        CPPGen["CppScaffolding"]
        CppTypes["CppTypeCollection"]
        CppDeclGen["CppDeclarationGenerator"]
    end
    
    subgraph "Output Files"
        TypesH["il2cpp-types.h"]
        FuncsH["il2cpp-functions.h"]
        ApiH["il2cpp-api-functions.h"]
        FnPtrH["il2cpp-api-functions-ptr.h"]
        TypePtrH["il2cpp-types-ptr.h"]
        MetaH["il2cpp-metadata-version.h"]
        SrcFiles["Source Files (DLL, helpers, etc.)"]
        ProjFiles["Project Files (.vcxproj, .sln)"]
    end
    
    AppMod --> CPPGen
    TypeMod --> AppMod
    
    CPPGen --> CppTypes
    CPPGen --> CppDeclGen
    
    CppTypes --> TypesH
    CppDeclGen --> TypesH
    
    CPPGen --> TypesH
    CPPGen --> FuncsH
    CPPGen --> ApiH
    CPPGen --> FnPtrH
    CPPGen --> TypePtrH
    CPPGen --> MetaH
    CPPGen --> SrcFiles
    CPPGen --> ProjFiles
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:26-30](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:95-250]()

## C++ Type System

The C++ Scaffolding module uses a comprehensive type system to represent IL2CPP types in C++. The following classes are used to model C++ types:

```mermaid
classDiagram
    class CppType {
        +string Name
        +int Size
        +int AlignmentBytes
        +int SizeBytes()
        +ToFieldString()
        +ToString()
    }
    
    class CppPointerType {
        +CppType ElementType
    }
    
    class CppArrayType {
        +CppType ElementType
        +int Length
    }
    
    class CppFnPtrType {
        +CppType ReturnType
        +List~(string, CppType)~ Arguments
    }
    
    class CppAlias {
        +CppType ElementType
    }
    
    class CppComplexType {
        +ComplexValueType ComplexValueType
        +SortedDictionary Fields
        +AddField()
    }
    
    class CppEnumType {
        +CppType UnderlyingType
        +AddField()
    }
    
    class CppField {
        +string Name
        +CppType Type
        +int Offset
        +int BitfieldSize
        +ToString()
    }
    
    CppType <|-- CppPointerType
    CppType <|-- CppArrayType
    CppType <|-- CppFnPtrType
    CppType <|-- CppAlias
    CppType <|-- CppComplexType
    CppComplexType <|-- CppEnumType
    CppComplexType --> CppField
```

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:25-64](), [Il2CppInspector.Common/Cpp/CppType.cs:67-79](), [Il2CppInspector.Common/Cpp/CppType.cs:82-105](), [Il2CppInspector.Common/Cpp/CppType.cs:108-210](), [Il2CppInspector.Common/Cpp/CppType.cs:214-225](), [Il2CppInspector.Common/Cpp/CppType.cs:228-409](), [Il2CppInspector.Common/Cpp/CppType.cs:412-450](), [Il2CppInspector.Common/Cpp/CppField.cs:12-76]()

### Type Conversion Process

The conversion from IL2CPP types to C++ types is handled by the `CppDeclarationGenerator` class. The process involves analyzing the IL2CPP type structure and creating equivalent C++ types.

```mermaid
flowchart TD
    subgraph "IL2CPP Types"
        ClassType["TypeInfo (Class)"]
        ValueType["TypeInfo (Value Type)"]
        EnumType["TypeInfo (Enum)"]
        ArrayType["TypeInfo (Array)"]
    end
    
    subgraph "C++ Declaration Generator"
        AsCType["AsCType()"]
        GenValueField["GenerateValueFieldStruct()"]
        GenRefField["GenerateRefFieldStruct()"]
        GenTypeStruct["GenerateTypeStruct()"]
        GenVTable["GenerateVTableStruct()"]
    end
    
    subgraph "C++ Types"
        CPPClass["CppComplexType (struct)"]
        CPPValueType["CppComplexType (struct)"]
        CPPEnum["CppEnumType"]
        CPPArray["CppArrayType"]
        CPPVTable["VTable Structure"]
        CPPFields["Fields Structure"]
    end
    
    ClassType --> AsCType --> CPPClass
    ValueType --> AsCType --> CPPValueType
    EnumType --> AsCType --> CPPEnum
    ArrayType --> AsCType --> CPPArray
    
    ClassType --> GenRefField --> CPPClass
    ValueType --> GenValueField --> CPPValueType
    EnumType --> GenValueField --> CPPEnum
    
    ClassType --> GenTypeStruct --> CPPVTable
    ClassType --> GenTypeStruct --> CPPFields
    
    ClassType --> GenVTable --> CPPVTable
```

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:66-81](), [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:148-175](), [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:177-247](), [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:359-392](), [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:394-425]()

## Output Structure

The C++ Scaffolding module generates a complete Visual Studio project with the following structure:

```
/projectPath/
├── IL2CppDLL.sln
├── IL2CppDLL.vcxproj
├── IL2CppDLL.vcxproj.filters
├── appdata/
│   ├── il2cpp-types.h                 # C++ declarations of all app types
│   ├── il2cpp-functions.h             # App method function signatures
│   ├── il2cpp-api-functions.h         # Unity IL2CPP API functions
│   ├── il2cpp-api-functions-ptr.h     # Pointers to IL2CPP API functions
│   ├── il2cpp-types-ptr.h             # Type definition addresses
│   └── il2cpp-metadata-version.h      # IL2CPP metadata version
├── framework/
│   ├── dllmain.cpp                    # DLL entry point
│   ├── helpers.cpp                    # Helper functions
│   ├── helpers.h                      # Helper function declarations
│   ├── il2cpp-appdata.h               # Application data declarations
│   ├── il2cpp-init.cpp                # IL2CPP initialization
│   ├── il2cpp-init.h                  # IL2CPP initialization header
│   ├── pch-il2cpp.cpp                 # Precompiled header source
│   └── pch-il2cpp.h                   # Precompiled header
└── user/
    ├── main.cpp                       # User code entry point
    └── main.h                         # User code header
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:95-250]()

### Generated Header Files

The C++ Scaffolding module generates several header files that provide access to the IL2CPP application:

#### il2cpp-types.h

This file contains C++ declarations of all application types, organized into groups:

1. IL2CPP internal types (defined by Unity)
2. Application types from method calls
3. Application types from generic methods
4. Application types from usages
5. Application unused value types

The types are defined in the `app` namespace.

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:30-93]()

#### il2cpp-functions.h

This file contains method signatures and addresses for all application methods. Each method is defined using the `DO_APP_FUNC` macro, which includes:

1. The method's address in the binary
2. The return type
3. The function name
4. The parameter list

Additionally, MethodInfo pointers are defined using the `DO_APP_FUNC_METHODINFO` macro.

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:166-191]()

#### il2cpp-api-functions.h

This file contains declarations of IL2CPP API functions provided by Unity. It includes only the API functions that are actually used in the application.

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:112-129]()

#### il2cpp-api-functions-ptr.h

This file contains the addresses of IL2CPP API functions in the binary. Each function address is defined using a macro of the form `#define function_name_ptr 0xADDRESS`.

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:131-149]()

#### il2cpp-types-ptr.h

This file contains the addresses of type definitions in the binary. Each type address is defined using the `DO_TYPEDEF` macro, which includes:

1. The type's address in the binary
2. The type name

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:151-164]()

#### il2cpp-metadata-version.h

This file defines the IL2CPP metadata version used by the application as `__IL2CPP_METADATA_VERSION`.

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:193-201]()

### Framework Files

The framework files provide the infrastructure for using the generated types and functions:

#### dllmain.cpp

The DLL entry point that initializes IL2CPP and calls the user's `Run` function.

Sources: [Il2CppInspector.Common/Properties/Resources.resx:120-147]()

#### helpers.cpp and helpers.h

Helper functions for common tasks such as:

1. Getting the module base address
2. Writing to a log file
3. Opening a console window
4. Converting IL2CPP strings to C++ strings

Sources: [Il2CppInspector.Common/Properties/Resources.resx:149-199](), [Il2CppInspector.Common/Properties/Resources.resx:201-245]()

#### il2cpp-appdata.h

Includes the generated header files and defines macros for accessing application functions and method pointers.

Sources: [Il2CppInspector.Common/Properties/Resources.resx:171-174]()

#### il2cpp-init.cpp and il2cpp-init.h

Functions for initializing IL2CPP API functions and application functions.

Sources: [Il2CppInspector.Common/Properties/Resources.resx:200-218]()

#### pch-il2cpp.cpp and pch-il2cpp.h

Precompiled header files for improving compilation speed.

Sources: [Il2CppInspector.Common/Properties/Resources.resx:272-294]()

### User Files

The user files are where custom code is added to interact with the IL2CPP application:

#### main.cpp and main.h

The entry point for user code. The `Run` function is called when the DLL is loaded and provides a place to add custom code that interacts with the IL2CPP application.

Sources: [Il2CppInspector.Common/Properties/Resources.resx:244-262]()

## Type Representation

The way types are represented in C++ depends on their kind (class, struct, enum, array, etc.) and the target compiler. The C++ Scaffolding module supports both GCC and MSVC styles of inheritance.

### Value Types (Structs and Enums)

Value types (structs and enums) are represented as C++ structs or enums. For enums, both C++-style enum classes and C-compatible enums are generated.

```mermaid
flowchart TD
    subgraph "IL2CPP Value Type"
        ILStruct["TypeInfo (struct)"]
        ILEnum["TypeInfo (enum)"]
    end
    
    subgraph "C++ Value Type"
        CPPStruct["struct MyStruct { ... }"]
        CPPStructBoxed["struct MyStruct__Boxed { ... }"]
        CPPEnum["enum class MyEnum : underlyingType { ... }"]
        CPPEnumBoxed["struct MyEnum__Boxed { ... }"]
    end
    
    ILStruct --> CPPStruct
    ILStruct --> CPPStructBoxed
    ILEnum --> CPPEnum
    ILEnum --> CPPEnumBoxed
```

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:148-175](), [Il2CppInspector.Common/Cpp/CppType.cs:412-450]()

### Reference Types (Classes and Arrays)

Reference types (classes and arrays) are represented as C++ structs with the IL2CPP runtime header fields (`klass` and `monitor`) followed by the type's fields. The representation differs based on the inheritance style (GCC or MSVC).

#### MSVC Style

In MSVC style, classes directly contain their base class as the first member, causing all classes to be aligned to the alignment of their base class.

```
struct DerivedClass {
    struct Il2CppObject {
        Il2CppClass* klass;
        MonitorData* monitor;
    };
    struct DerivedClass__Fields {
        BaseClass__Fields _;  // Base class fields
        // Derived class fields
        int fieldA;
        float fieldB;
    } fields;
};
```

#### GCC Style

In GCC style, after the base class fields, all fields in the hierarchy are concatenated.

```
struct DerivedClass {
    Il2CppClass* klass;
    MonitorData* monitor;
    // Base class fields
    int baseFieldX;
    float baseFieldY;
    // Derived class fields
    int fieldA;
    float fieldB;
};
```

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:177-247](), [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:199-247]()

### Arrays

Arrays are represented as C++ structs with the IL2CPP runtime header fields followed by bounds, max_length, and a fixed-size vector of elements.

```
struct StringArray {
    Il2CppClass* klass;
    MonitorData* monitor;
    Il2CppArrayBounds* bounds;
    il2cpp_array_size_t max_length;
    String* vector[32];  // Fixed-size for representation
};
```

Sources: [Il2CppInspector.Common/Cpp/CppType.cs:177-188]()

### VTables

VTables (virtual method tables) are represented as C++ structs containing pointers to methods. The representation changes based on the Unity version.

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:359-392]()

## Code Generation Process

The code generation process for C++ Scaffolding follows these steps:

### 1. Initialize

Create a new `CppScaffolding` instance with the application model.

```mermaid
flowchart TD
    AppModel["AppModel"] --> CppScaffolding["new CppScaffolding(appModel)"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:26]()

### 2. Generate Types

For each type in the application model, generate C++ type declarations using the `CppDeclarationGenerator`.

```mermaid
flowchart LR
    subgraph "Type Generation"
        WriteTypes["WriteTypes()"] --> WriteHeader["writeHeader()"]
        WriteTypes --> WritePrimitives["Write Primitive Types"]
        WriteTypes --> WriteUnityTypes["Write IL2CPP Internal Types"]
        WriteTypes --> WriteAppTypes["Write Application Types"]
    end
    
    subgraph "Type Groups"
        Methods["Types from methods"]
        GenericMethods["Types from generic methods"]
        Usages["Types from usages"]
        Unused["Unused value types"]
    end
    
    WriteAppTypes --> Methods
    WriteAppTypes --> GenericMethods
    WriteAppTypes --> Usages
    WriteAppTypes --> Unused
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:30-93](), [Il2CppInspector.Common/Outputs/CppScaffolding.cs:258-270]()

### 3. Generate API Functions

Generate header files containing IL2CPP API functions and their addresses.

```mermaid
flowchart TD
    GetAPIHeaderText["Get API Header Text"] --> FilterAPIs["Filter Available APIs"]
    FilterAPIs --> WriteAPIHeader["Write il2cpp-api-functions.h"]
    
    GetAPIExports["Get API Exports"] --> WriteAPIAddresses["Write il2cpp-api-functions-ptr.h"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:112-149]()

### 4. Generate Method Signatures

Generate method signatures and addresses for all application methods.

```mermaid
flowchart TD
    GetMethods["Get All Methods"] --> FilterMethods["Filter Methods with Code"]
    FilterMethods --> GenerateSignatures["Generate Method Signatures"]
    GenerateSignatures --> WriteFunctionsHeader["Write il2cpp-functions.h"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:166-191]()

### 5. Generate Type Addresses

Generate addresses for all type definitions in the binary.

```mermaid
flowchart TD
    GetTypes["Get All Types"] --> FilterTypes["Filter Types with Address"]
    FilterTypes --> WriteTypeAddresses["Write il2cpp-types-ptr.h"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:151-164]()

### 6. Generate Framework Files

Copy framework files (helpers, DLL entry point, etc.) to the output directory.

```mermaid
flowchart TD
    GetResources["Get Framework Resources"] --> WriteFrameworkFiles["Write Framework Files"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:205-213]()

### 7. Generate User Files

Generate user code files (main.cpp, main.h) if they don't already exist.

```mermaid
flowchart TD
    CheckUserFiles["Check if User Files Exist"] --> WriteUserFiles["Write User Files"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:214-218]()

### 8. Generate Project Files

Generate Visual Studio project files (.vcxproj, .sln) for the C++ project.

```mermaid
flowchart TD
    GenerateProjectGuid["Generate Project GUID"] --> WriteProjectFile["Write .vcxproj"]
    GenerateSolutionGuid["Generate Solution GUID"] --> WriteSolutionFile["Write .sln"]
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:220-249]()

## Usage

The C++ Scaffolding output provides a ready-to-use Visual Studio project that can be compiled as a DLL for injection into the IL2CPP application. Here's how to use it:

1. Open the generated Visual Studio solution (IL2CppDLL.sln)
2. Modify the user code in user/main.cpp
3. Compile the project to create a DLL
4. Inject the DLL into the target IL2CPP application using an injector tool

### Example User Code

The main.cpp file provides an entry point for custom code that can interact with the IL2CPP application. For example:

```cpp
void Run()
{
    // Initialize thread data - DO NOT REMOVE
    il2cpp_thread_attach(il2cpp_domain_get());

    // Open a console window to see output
    il2cppi_new_console();

    // Call an IL2CPP function
    app::Player__ctor(NULL, NULL);

    // Hook an IL2CPP function
    // (requires a hooking library like MinHook)
    // MH_CreateHook((LPVOID)app::Player_Attack, (LPVOID)Player_Attack_Hook, (LPVOID*)&Player_Attack_Orig);
}
```

Sources: [Il2CppInspector.Common/Properties/Resources.resx:244-262]()

## Compiler Compatibility

The C++ Scaffolding module supports both GCC and MSVC styles of inheritance. The appropriate style is automatically selected based on the target binary, but can be overridden if needed.

```cpp
// Configure inheritance style based on binary type; this can be overridden by setting InheritanceStyle in the object initializer
InheritanceStyle = CppCompiler.GuessFromImage(model.Package.BinaryImage);
```

Sources: [Il2CppInspector.Common/Cpp/CppDeclarationGenerator.cs:45-46]()

For compatibility with different disassemblers, the generated code includes preprocessor directives to handle differences between C++ and disassembler environments:

```cpp
#if defined(_GHIDRA_) || defined(_IDA_)
// Definitions for disassemblers
#endif

#if !defined(_GHIDRA_) && !defined(_IDA_)
#define _CPLUSPLUS_
#endif
```

Sources: [Il2CppInspector.Common/Outputs/CppScaffolding.cs:37-56]()

## Conclusion

The C++ Scaffolding module provides a powerful way to interact with IL2CPP applications through C++ code. By generating type declarations, method signatures, and a complete Visual Studio project, it enables developers to analyze, modify, and extend IL2CPP applications. The generated code is compatible with both major C++ compilers (GCC and MSVC) and includes preprocessor directives for compatibility with disassemblers like IDA Pro and Ghidra.

---

# Page: Python Scripts for Disassemblers

# Python Scripts for Disassemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Outputs/PythonScript.cs](Il2CppInspector.Common/Outputs/PythonScript.cs)
- [Il2CppInspector.Common/Outputs/ScriptResources/Targets/Ghidra.py](Il2CppInspector.Common/Outputs/ScriptResources/Targets/Ghidra.py)
- [Il2CppInspector.Common/Outputs/ScriptResources/Targets/IDA.py](Il2CppInspector.Common/Outputs/ScriptResources/Targets/IDA.py)
- [Il2CppInspector.Common/Outputs/ScriptResources/shared-main.py](Il2CppInspector.Common/Outputs/ScriptResources/shared-main.py)
- [Il2CppInspector.Common/Outputs/ScriptResources/shared-preamble.py](Il2CppInspector.Common/Outputs/ScriptResources/shared-preamble.py)

</details>



## Introduction and Purpose

The Python Scripts for Disassemblers component of Il2CppInspector generates Python scripts for popular reverse engineering tools (IDA Pro and Ghidra) that automatically annotate and enhance the disassembly of IL2CPP binaries. These scripts apply type information, method names, string references, and other metadata extracted during the Il2CppInspector analysis process to make reverse engineering more efficient.

For information about other output formats such as C# code stubs, see [C# Code Stubs](#4.1), or for C++ scaffolding, see [C++ Scaffolding](#4.3).

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:1-80]()

## Architecture

The Python script generation system creates scripts that can be executed within a supported disassembler. These scripts parse the JSON metadata and type definitions extracted by Il2CppInspector and use the disassembler's API to apply this information to the binary being analyzed.

```mermaid
flowchart TB
    subgraph "Input"
        AppModel["AppModel"]
    end

    subgraph "Output Generator"
        PythonScript["PythonScript Class"]
        SharedPreamble["Shared Preamble"]
        TargetAPI["Target-Specific API"]
        SharedMain["Shared Main"]
    end

    subgraph "Output Files"
        Script["Python Script (.py)"]
        Types["Type Definitions (.h)"]
        JSON["JSON Metadata (.json)"]
    end

    subgraph "Execution in Disassembler"
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
        Binary["IL2CPP Binary"]
        AnnotatedBinary["Annotated Binary"]
    end

    AppModel --> PythonScript
    PythonScript --> Script
    PythonScript --> Types
    PythonScript --> JSON

    SharedPreamble --> Script
    TargetAPI --> Script
    SharedMain --> Script

    Script --> IDA
    Script --> Ghidra
    Binary --> IDA
    Binary --> Ghidra
    IDA --> AnnotatedBinary
    Ghidra --> AnnotatedBinary
```

**Python Script Generation Architecture**

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:15-68]()

## Script Components

The generated Python script consists of three main components combined into a single file:

```mermaid
classDiagram
    class "Generated Script" {
        +Shared Preamble
        +Target-Specific Implementation
        +Shared Main Logic
    }
    
    class "Shared Preamble" {
        +Import statements
        +Unity version info
    }
    
    class "Target-Specific Implementation" {
        +SetName()
        +MakeFunction()
        +SetType()
        +SetComment()
        +DefineCode()
        +CustomInitializer()
    }
    
    class "Shared Main Logic" {
        +ProcessJSON()
        +DefineILMethod()
        +DefineString()
        +DefineField()
        +DefineArray()
        +Entry point
    }
    
    "Generated Script" *-- "Shared Preamble"
    "Generated Script" *-- "Target-Specific Implementation"
    "Generated Script" *-- "Shared Main Logic"
```

**Python Script Component Structure**

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:55-67](), [Il2CppInspector.Common/Outputs/ScriptResources/shared-preamble.py:1-7]()

## Supported Disassemblers

Il2CppInspector currently supports generating Python scripts for the following disassemblers:

| Disassembler | Target Name | Description |
|--------------|-------------|-------------|
| IDA Pro      | IDA         | Industry standard disassembler and debugger with extensive scripting capabilities |
| Ghidra       | Ghidra      | NSA's open-source reverse engineering framework |

Each target implements the same set of functions but adapts them to the specific API of the disassembler.

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:22-26](), [Il2CppInspector.Common/Outputs/ScriptResources/Targets/IDA.py:1-59](), [Il2CppInspector.Common/Outputs/ScriptResources/Targets/Ghidra.py:1-75]()

## Script Generation Process

The `PythonScript` class handles the generation of the Python script files:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Generator as "PythonScript"
    participant TypeWriter as "CppScaffolding"
    participant JsonWriter as "JSONMetadata"
    participant Resources as "ResourceHelper"
    
    Client->>Generator: WriteScriptToFile(outputFile, target)
    
    Generator->>TypeWriter: writeTypes(typeHeaderFile)
    Generator->>JsonWriter: writeJsonMetadata(jsonMetadataFile)
    
    Generator->>Resources: GetText(shared-preamble.py)
    Generator->>Resources: GetText(target.py)
    Generator->>Resources: GetText(shared-main.py)
    
    Generator->>Generator: Combine components
    Generator->>Generator: Replace template variables
    Generator->>FileSystem: Write script file
    
    Note over Client,FileSystem: Script, types.h, and metadata.json generated
```

**Script Generation Sequence**

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:29-68]()

## Target-Specific Implementations

The Python script adapts to different disassemblers through target-specific implementation files that provide the same interface but use different APIs:

### IDA Pro Implementation

The IDA Pro implementation uses IDA's Python API to:
- Set names for addresses
- Create and define functions
- Apply types to data and functions
- Add comments to code
- Parse and apply C declarations

Key function implementations include:
- `SetName`: Names an address using IDA's naming system
- `MakeFunction`: Creates a function at a specified address
- `SetType`: Applies a C type to a memory location
- `DefineCode`: Parses C declarations
- `CustomInitializer`: Sets up the environment for script execution

Sources: [Il2CppInspector.Common/Outputs/ScriptResources/Targets/IDA.py:1-59]()

### Ghidra Implementation

The Ghidra implementation provides similar functionality using Ghidra's Java-based Python API:
- `SetName`: Creates a label at an address
- `MakeFunction`: Creates a function with appropriate attributes
- `SetType`: Applies data types from Ghidra's type system
- `CustomInitializer`: Verifies that C headers have been imported

The Ghidra implementation also includes special handling for ELF image base addresses due to a known issue in Ghidra.

Sources: [Il2CppInspector.Common/Outputs/ScriptResources/Targets/Ghidra.py:1-75]()

## Shared Script Logic

Both IDA Pro and Ghidra scripts use the same main logic to process the JSON metadata:

```mermaid
flowchart TD
    subgraph "ProcessJSON"
        LoadJSON["Load JSON Metadata"]
        
        subgraph "Process Elements"
            Methods["Process Method Definitions"]
            GenericMethods["Process Generic Methods"]
            Attributes["Process Custom Attributes"]
            Strings["Process String Literals"]
            Types["Process Type Information"]
            Functions["Process Function Boundaries"]
            Arrays["Process Array Metadata"]
            APIs["Process IL2CPP APIs"]
        end
        
        ApplyAnnotations["Apply Annotations to Disassembly"]
    end
    
    LoadJSON --> Methods
    Methods --> GenericMethods
    GenericMethods --> Attributes
    Attributes --> Strings
    Strings --> Types
    Types --> Functions
    Functions --> Arrays
    Arrays --> APIs
    APIs --> ApplyAnnotations
```

**JSON Processing Flow**

Sources: [Il2CppInspector.Common/Outputs/ScriptResources/shared-main.py:47-131]()

## Generated Files

When a Python script is generated, three files are produced:

1. **Python Script (.py)**: The main script to run in the disassembler
2. **Type Definitions Header (.h)**: C/C++ definitions of IL2CPP types
3. **JSON Metadata (.json)**: Structured data about methods, types, strings, etc.

The Python script references both the type header and JSON metadata by relative path.

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:36-67]()

## Features Applied by the Scripts

The Python scripts enhance disassembly by applying the following annotations:

| Feature | Description |
|---------|-------------|
| Method Definitions | Names and types for IL2CPP methods |
| Generic Methods | Constructed generic method metadata |
| Custom Attributes | Custom attribute generator functions |
| Method Invokers | Method.Invoke thunk functions |
| String Literals | References to string objects |
| Type Information | Il2CppClass/TypeInfo pointers |
| Type References | Il2CppType pointers |
| Method Information | MethodInfo pointers |
| Function Boundaries | Identifies and creates functions |
| Type Metadata | IL2CPP type metadata structures |
| Function Metadata | IL2CPP function metadata |
| Array Metadata | IL2CPP array type information |
| IL2CPP APIs | Core runtime API functions |

Sources: [Il2CppInspector.Common/Outputs/ScriptResources/shared-main.py:47-131]()

## Usage

To generate a Python script for a disassembler:

1. Use the `PythonScript` class with an `AppModel` instance
2. Call `WriteScriptToFile` with the target output file and disassembler name
3. Optionally specify existing type header or JSON metadata files

The generated script can then be run in the target disassembler to apply the annotations to the IL2CPP binary.

For Ghidra users, the C header file must be imported before running the script, as noted in the Ghidra implementation's `CustomInitializer` function.

Sources: [Il2CppInspector.Common/Outputs/PythonScript.cs:29-67](), [Il2CppInspector.Common/Outputs/ScriptResources/Targets/Ghidra.py:61-66]()

---

# Page: JSON Metadata

# JSON Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/IL2CPP/MetadataUsage.cs](Il2CppInspector.Common/IL2CPP/MetadataUsage.cs)
- [Il2CppInspector.Common/Model/AddressMap.cs](Il2CppInspector.Common/Model/AddressMap.cs)
- [Il2CppInspector.Common/Model/AppReference.cs](Il2CppInspector.Common/Model/AppReference.cs)
- [Il2CppInspector.Common/Outputs/JSONMetadata.cs](Il2CppInspector.Common/Outputs/JSONMetadata.cs)
- [Il2CppInspector.Common/Reflection/Extensions.cs](Il2CppInspector.Common/Reflection/Extensions.cs)

</details>



## Purpose and Overview

The JSON Metadata output generator creates a comprehensive machine-readable representation of an IL2CPP binary's structure and contents. This output format is designed to provide an addressable map of code, data, and metadata that can be consumed by external tools for further analysis or processing.

Unlike other output generators that focus on reconstructing source code-like representations (such as [C# Code Stubs](#4.1), [C++ Scaffolding](#4.3), or [Python Scripts](#4.4)), the JSON Metadata output focuses on providing a structured data format that precisely maps binary addresses to the corresponding IL2CPP entities they represent.

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:14-23]()

## JSON Output Structure

The JSON metadata output is organized hierarchically with the primary element being an `addressMap` object that contains arrays of different types of entities found in the IL2CPP binary. Each entity is represented with its virtual address and associated metadata.

```mermaid
graph TD
    subgraph "JSON Metadata Structure"
        root["JSON Root"]
        addrMap["addressMap"]
        
        methods["methodDefinitions[]"]
        genMethods["constructedGenericMethods[]"]
        cag["customAttributesGenerators[]"]
        invoke["methodInvokers[]"]
        strings["stringLiterals[]"]
        typeInfo["typeInfoPointers[]"]
        typeRef["typeRefPointers[]"]
        methodInfo["methodInfoPointers[]"]
        funcAddrs["functionAddresses[]"]
        typeMeta["typeMetadata[]"]
        funcMeta["functionMetadata[]"]
        arrayMeta["arrayMetadata[]"]
        apis["apis[]"]
        exports["exports[]"]
        symbols["symbols[]"]
        
        root --> addrMap
        addrMap --> methods
        addrMap --> genMethods
        addrMap --> cag
        addrMap --> invoke
        addrMap --> strings
        addrMap --> typeInfo
        addrMap --> typeRef
        addrMap --> methodInfo
        addrMap --> funcAddrs
        addrMap --> typeMeta
        addrMap --> funcMeta
        addrMap --> arrayMeta
        addrMap --> apis
        addrMap --> exports
        addrMap --> symbols
    end
```

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:26-49]()

## Generation Process

The JSONMetadata generator converts the AppModel's data into a structured JSON representation, mapping addresses to entity information. The process involves several stages of collecting and organizing different types of metadata.

```mermaid
flowchart LR
    subgraph "Input"
        appModel["AppModel"]
        binary["IL2CPP Binary"]
        typeModel["TypeModel"]
    end
    
    subgraph "JSONMetadata Generator"
        json["JSONMetadata"]
        writer["Utf8JsonWriter"]
        
        methodsWriter["writeMethods()"]
        stringsWriter["writeStringLiterals()"]
        usagesWriter["writeUsages()"]
        metadataWriter["writeMetadata()"]
        apisWriter["writeApis()"]
        exportsWriter["writeExports()"]
        symbolsWriter["writeSymbols()"]
    end
    
    subgraph "Output"
        jsonFile["JSON File"]
    end
    
    appModel --> json
    json --> writer
    writer --> methodsWriter & stringsWriter & usagesWriter & metadataWriter & apisWriter & exportsWriter & symbolsWriter
    methodsWriter & stringsWriter & usagesWriter & metadataWriter & apisWriter & exportsWriter & symbolsWriter --> jsonFile
```

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:25-50]()

## Address Map Categories

The address map in the JSON output contains multiple categories of information, each describing a different aspect of the IL2CPP binary:

| Category | Description | Source |
|----------|-------------|--------|
| Method Definitions | Regular method implementations with their addresses and signatures | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:52-54]() |
| Constructed Generic Methods | Specialized versions of generic methods | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:54-55]() |
| Custom Attribute Generators | Functions generating custom attributes data | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:58-62]() |
| Method Invokers | Thunk functions for Method.Invoke operations | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:64-68]() |
| String Literals | Text literals embedded in the binary | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:80-95]() |
| Type Info Pointers | Addresses of IL2CPP class structures (TypeInfo) | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:100-112]() |
| Type Reference Pointers | Addresses of IL2CPP type reference structures | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:115-126]() |
| Method Info Pointers | Addresses of method metadata structures | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:129-137]() |
| Function Addresses | Boundaries of all recognized functions | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:140-145]() |
| Type Metadata | Internal IL2CPP type registration structures | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:149-156]() |
| Function Metadata | IL2CPP registration functions | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:162-173]() |
| Array Metadata | Array-related metadata structures | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:176-180]() |
| APIs | IL2CPP API functions | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:183-191]() |
| Exports | Binary export table entries | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:194-201]() |
| Symbols | Symbol table entries | [Il2CppInspector.Common/Outputs/JSONMetadata.cs:204-215]() |

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:52-215]()

## Entity Representation

Each entity in the JSON output includes specific fields that identify and describe it. The exact fields depend on the entity type, but most include address and name information at minimum.

```mermaid
classDiagram
    class Entity {
        +virtualAddress: string
        +name: string
    }
    
    class Method {
        +signature: string
        +dotNetSignature: string
    }
    
    class Type {
        +type: string
        +dotNetType: string
    }
    
    class StringLiteral {
        +string: string
        +ordinal?: number
    }
    
    class Symbol {
        +demangledName: string
        +type: string
    }
    
    Entity <|-- Method
    Entity <|-- Type
    Entity <|-- StringLiteral
    Entity <|-- Symbol
```

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:240-266]()

## Address Format and String Escaping

The JSON Metadata module uses specific formatting for addresses and strings:

1. Addresses are formatted as hexadecimal strings (e.g., "0x12345678" or "0x1234567812345678" based on size)
2. Strings are properly escaped to ensure valid JSON and to handle special characters

```mermaid
flowchart LR
    subgraph "Address Formatting"
        addr["ulong address"] --> toAddr["ToAddressString()"]
        toAddr --> hex["Hex String (0xXXXXXXXX)"]
    end
    
    subgraph "String Escaping"
        str["string value"] --> toEsc["ToEscapedString()"]
        toEsc --> esc["Escaped String"]
    end
```

Sources: [Il2CppInspector.Common/Reflection/Extensions.cs:54-61](), [Il2CppInspector.Common/Reflection/Extensions.cs:81-91]()

## Writing Functions

The JSONMetadata class uses several utility methods to structure the JSON output and handle different types of entities:

| Function | Purpose |
|----------|---------|
| `writeObject` | Creates a JSON object with optional comments |
| `writeArray` | Creates a JSON array with optional comments |
| `writeName` | Writes an address and name pair |
| `writeTypedName` | Writes an address, type, and name triplet |
| `writeTypedFunctionName` | Writes a function address with signature |
| `writeTypedArray` | Writes array metadata including count |
| `writeDotNetSignature` | Writes a .NET method signature |
| `writeDotNetTypeName` | Writes a .NET type name |

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:218-266]()

## Relationship to AddressMap

The JSON Metadata output has a close relationship with the `AddressMap` class, which serves as an in-memory dictionary of all known binary items and their addresses. The JSON output essentially serializes this address map to a structured format.

```mermaid
flowchart LR
    subgraph "AppModel"
        types["Types Dictionary"]
        methods["Methods Dictionary"]
        strings["Strings Dictionary"]
        exports["Exports List"]
        symbols["Symbols Dictionary"]
    end
    
    subgraph "In-Memory Representation"
        addrMap["AddressMap (Dictionary<ulong, object>)"]
    end
    
    subgraph "Serialized Output"
        jsonMeta["JSONMetadata"]
        jsonFile["JSON File"]
    end
    
    types & methods & strings & exports & symbols --> addrMap
    addrMap --> jsonMeta
    jsonMeta --> jsonFile
```

Sources: [Il2CppInspector.Common/Model/AddressMap.cs:17-40](), [Il2CppInspector.Common/Outputs/JSONMetadata.cs:17-23]()

## Example JSON Structure

Below is a simplified representation of the JSON structure produced by the generator:

```json
{
  "addressMap": {
    "methodDefinitions": [
      {
        "virtualAddress": "0x12345678",
        "name": "SomeClass_SomeMethod",
        "signature": "int32_t (*)(SomeClass*)",
        "dotNetSignature": "System.Int32 SomeNamespace.SomeClass::SomeMethod()"
      }
    ],
    "stringLiterals": [
      {
        "virtualAddress": "0x87654321",
        "name": "StringLiteral_Hello_World",
        "string": "Hello, World!"
      }
    ],
    "typeInfoPointers": [
      {
        "virtualAddress": "0x11223344",
        "name": "SomeClass__TypeInfo",
        "type": "struct SomeClass__Class *",
        "dotNetType": "SomeNamespace.SomeClass"
      }
    ]
    // ... other sections
  }
}
```

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:26-49]()

## Usage Scenarios

The JSON Metadata output is particularly useful in the following scenarios:

1. **Static Analysis Tools**: Tools that need to identify functions, strings, and types within the IL2CPP binary
2. **Disassembly Engines**: Integration with tools like IDA Pro, Ghidra, or radare2 to provide semantic information about addresses
3. **Custom Analysis Scripts**: Creating specialized analysis that needs addressable information about IL2CPP structures
4. **Integration with Non-.NET Tools**: Providing IL2CPP binary information to tools that don't understand .NET assemblies

The structured, machine-readable format makes it ideal for automated processing and integration with other reverse engineering tools.

Sources: [Il2CppInspector.Common/Outputs/JSONMetadata.cs:14-15](), [Il2CppInspector.Common/Model/AddressMap.cs:17-19]()

---

# Page: Advanced Topics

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

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.CLI/PluginOptions.cs](Il2CppInspector.CLI/PluginOptions.cs)
- [Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs](Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs)
- [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs](Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs)
- [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs](Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs)
- [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs](Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs)
- [Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs](Il2CppInspector.Common/Plugins/Internal/ICorePlugin.cs)
- [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs](Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs)
- [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs](Il2CppInspector.Common/Plugins/Internal/PluginManager.cs)

</details>



This page provides comprehensive documentation for developing plugins to extend the functionality of Il2CppInspector. Plugins allow developers to hook into various stages of the Il2CPP analysis pipeline and modify or enhance the tool's capabilities without changing the core codebase.

For information about the overall architecture of Il2CppInspector, see [Core Architecture](#2). For details about the plugin system architecture, see [Plugin System](#2.3).

## Table of Contents

- [Plugin System Overview](#plugin-system-overview)
- [Creating a Basic Plugin](#creating-a-basic-plugin)
- [Plugin Lifecycle](#plugin-lifecycle)
- [Plugin Options](#plugin-options)
- [Load Pipeline Interface](#load-pipeline-interface)
- [Error Handling](#error-handling)
- [Best Practices](#best-practices)

## Plugin System Overview

Il2CppInspector's plugin system allows developers to extend functionality by hooking into various stages of the analysis pipeline. Plugins can modify data as it's processed, add new features, or customize output.

```mermaid
classDiagram
    class IPlugin {
        +string Id
        +string Name
        +string Author
        +string Version
        +string Description
        +List~IPluginOption~ Options
        +OptionsChanged(PluginOptionsChangedEventInfo)
    }
    
    class ILoadPipeline {
        +LoadPipelineStarting(PluginLoadPipelineStartingEventInfo)
        +PreProcessMetadata(BinaryObjectStream, PluginPreProcessMetadataEventInfo)
        +PostProcessMetadata(Metadata, PluginPostProcessMetadataEventInfo)
        +PreProcessImage(BinaryObjectStream, PluginPreProcessImageEventInfo)
        +PostProcessImage(FileFormatStream, PluginPostProcessImageEventInfo)
        +PreProcessBinary(Il2CppBinary, PluginPreProcessBinaryEventInfo)
        +PostProcessBinary(Il2CppBinary, PluginPostProcessBinaryEventInfo)
        +PostProcessPackage(Il2CppInspector, PluginPostProcessPackageEventInfo)
        +PostProcessTypeModel(TypeModel, PluginPostProcessTypeModelEventInfo)
        +PostProcessAppModel(AppModel, PluginPostProcessAppModelEventInfo)
    }
    
    class PluginManager {
        +ObservableCollection~ManagedPlugin~ ManagedPlugins
        +static IEnumerable~IPlugin~ AvailablePlugins
        +static IEnumerable~IPlugin~ EnabledPlugins
        +static Dictionary~string,ManagedPlugin~ Plugins
        +static bool Enabled
        +static event EventHandler~PluginEventInfo~ ErrorHandler
        +static event EventHandler~PluginStatusEventArgs~ StatusHandler
        +static void Reload()
        +static IPlugin Reset(IPlugin)
        +static PluginOptionsChangedEventInfo OptionsChanged(IPlugin)
    }
    
    class ManagedPlugin {
        +IPlugin Plugin
        +bool Enabled
        +bool Available
        +object this[string]
        +Dictionary~string,object~ GetOptions()
        +void SetOptions(Dictionary~string,object~, OptionBehaviour)
    }
    
    class PluginEventInfo {
        +bool FullyProcessed
        +bool IsInvalid
        +bool IsDataModified
        +bool IsStreamModified
        +PluginErrorEventArgs Error
    }
    
    IPlugin <|-- ILoadPipeline
    PluginManager --> ManagedPlugin
    ManagedPlugin --> IPlugin
    PluginManager ..> PluginEventInfo
```

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:22-116](), [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs:14-54](), [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs:20-101](), [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs:17-51]()

## Creating a Basic Plugin

To create a plugin for Il2CppInspector, you need to implement the `IPlugin` interface. This is the minimum requirement for a valid plugin.

```mermaid
flowchart TD
    subgraph "Plugin Development Process"
        A["Implement IPlugin Interface"] --> B["Define Plugin Metadata"]
        B --> C["Add Plugin Options (Optional)"]
        C --> D["Implement ILoadPipeline (Optional)"]
        D --> E["Build DLL"]
        E --> F["Place in 'plugins' folder"]
    end
```

Here's what you need to implement for a basic plugin:

1. **Create a new C# project**: Create a Class Library (.NET Core) project.
2. **Add a reference to Il2CppInspector.Common**: This contains the plugin API.
3. **Implement the IPlugin interface**: This is the minimum required for a valid plugin.

A minimal plugin implementation would look like this:

```csharp
using Il2CppInspector.PluginAPI.V100;
using System.Collections.Generic;

namespace MyPlugin
{
    public class MyFirstPlugin : IPlugin
    {
        // Required plugin metadata
        public string Id => "myplugin";
        public string Name => "My First Plugin";
        public string Author => "Your Name";
        public string Version => "1.0.0";
        public string Description => "This is my first Il2CppInspector plugin";
        
        // Plugin options (can be null if your plugin doesn't need options)
        public List<IPluginOption> Options => null;
        
        // Options changed handler (optional)
        public void OptionsChanged(PluginOptionsChangedEventInfo e) {
            // Respond to options changes here
        }
    }
}
```

After creating your plugin, build it and place the DLL in the `plugins` folder in the same directory as Il2CppInspector.

Sources: [Il2CppInspector.Common/Plugins/API/V100/IPlugin.cs:14-54](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:185-313]()

## Plugin Lifecycle

Plugins in Il2CppInspector go through several stages from loading to execution:

```mermaid
sequenceDiagram
    participant App as Il2CppInspector Application
    participant PM as PluginManager
    participant Plugin as Plugin DLL
    participant Pipeline as Pipeline Hooks
    
    App->>PM: Initialize
    PM->>Plugin: Load DLLs from plugins folder
    Plugin-->>PM: Return plugin instances
    PM->>PM: Validate plugins
    PM->>PM: Register available plugins
    App->>PM: Enable specific plugins
    App->>PM: Begin analysis
    PM->>Pipeline: Invoke LoadPipelineStarting
    Pipeline->>Plugin: Call enabled plugins' hooks
    Note over Pipeline,Plugin: Process continues through all pipeline stages
    PM->>Pipeline: Invoke LoadPipelineEnding
    App->>PM: Process complete
```

The plugin lifecycle:

1. **Loading**: When Il2CppInspector starts, the `PluginManager` looks for plugin DLLs in the `plugins` folder.

2. **Validation**: Each plugin is loaded and validated to ensure it's compatible with the current version of Il2CppInspector.

3. **Registration**: Valid plugins are registered in the `ManagedPlugins` collection.

4. **Enabling**: Plugins can be enabled manually through the command-line interface or GUI. Internal core plugins are enabled by default.

5. **Execution**: As Il2CppInspector processes files, enabled plugins are called at various hooks in the pipeline.

6. **Error Handling**: If a plugin throws an exception during execution, it is disabled for the remainder of the process, and the error is reported.

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:185-313](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:360-395](), [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:23-63]()

## Plugin Options

Plugins can define options that users can configure through the command-line or GUI. These options allow users to customize the behavior of your plugin.

### Defining Options

To add options to your plugin, create a `List<IPluginOption>` in your plugin class:

```csharp
public List<IPluginOption> Options => new List<IPluginOption> {
    new PluginOption<bool> {
        Name = "enabled",
        Description = "Enable this feature",
        Value = true
    },
    new PluginOption<string> {
        Name = "filename",
        Description = "Output file name",
        Value = "output.txt",
        Required = true
    },
    new PluginOptionNumber<int> {
        Name = "count",
        Description = "Number of items to process",
        Value = 10,
        Style = PluginOptionNumberStyle.Hex
    }
};
```

### Option Types

Il2CppInspector supports different types of options:

1. **`PluginOption<T>`**: General-purpose option for any type T.
2. **`PluginOptionNumber<T>`**: Numeric option that can be displayed in decimal or hexadecimal format.
3. **`PluginOptionChoice<T>`**: Option with a fixed set of predefined values to choose from.

### Using Options in the Command Line

Users can set options for your plugin using the command-line interface:

```
Il2CppInspector.exe --plugin "myplugin enabled=true filename=custom.txt count=0x20"
```

### Handling Option Changes

When a user changes an option, the `OptionsChanged` method is called. You can use this to respond to configuration changes:

```csharp
public void OptionsChanged(PluginOptionsChangedEventInfo e) {
    // Options were changed, update internal state if needed
    // For example, you might want to re-initialize some resources
}
```

Sources: [Il2CppInspector.CLI/PluginOptions.cs:19-257](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:42-77](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:324-356]()

## Load Pipeline Interface

To hook into the Il2CppInspector processing pipeline, your plugin should implement the `ILoadPipeline` interface. This interface defines methods that will be called at various stages of the analysis process.

```mermaid
flowchart LR
    subgraph "Analysis Pipeline"
        direction LR
        A["LoadPipelineStarting"] --> B["PreProcessMetadata"]
        B --> C["PostProcessMetadata"]
        C --> D["PreProcessImage"]
        D --> E["PostProcessImage"]
        E --> F["PreProcessBinary"]
        F --> G["PostProcessBinary"]
        G --> H["PostProcessPackage"]
        H --> I["LoadPipelineEnding"]
        I --> J["PostProcessTypeModel"]
        J --> K["PostProcessAppModel"]
    end
    
    subgraph "Plugin Hooks"
        direction TB
        P["ILoadPipeline Plugin"] -.-> A & B & C & D & E & F & G & H & I & J & K
    end
```

Here's an example of implementing the `ILoadPipeline` interface:

```csharp
using Il2CppInspector.PluginAPI.V100;
using NoisyCowStudios.Bin2Object;

public class MyPlugin : IPlugin, ILoadPipeline
{
    // IPlugin implementation
    public string Id => "myplugin";
    public string Name => "My Pipeline Plugin";
    public string Author => "Your Name";
    public string Version => "1.0.0";
    public string Description => "A plugin that hooks into the pipeline";
    public List<IPluginOption> Options => null;
    
    // ILoadPipeline implementation
    public void LoadPipelineStarting(PluginLoadPipelineStartingEventInfo info) {
        // Called when a new analysis starts
    }
    
    public void PreProcessMetadata(BinaryObjectStream stream, PluginPreProcessMetadataEventInfo data) {
        // Process metadata before it's parsed
    }
    
    public void PostProcessMetadata(Metadata metadata, PluginPostProcessMetadataEventInfo data) {
        // Process metadata after it's parsed
    }
    
    // Implement other methods as needed
}
```

### Key Pipeline Hooks

1. **LoadPipelineStarting**: Called at the beginning of a new analysis.
2. **PreProcessMetadata/PostProcessMetadata**: Access to the metadata before/after parsing.
3. **PreProcessImage/PostProcessImage**: Access to the binary image before/after format detection.
4. **PreProcessBinary/PostProcessBinary**: Access to the IL2CPP binary before/after analysis.
5. **PostProcessPackage**: Access to the entire IL2CPP package after metadata and binary are merged.
6. **LoadPipelineEnding**: Called when the analysis is complete.
7. **PostProcessTypeModel**: Access to the .NET type model after it's created.
8. **PostProcessAppModel**: Access to the C++ application model after it's created.

Sources: [Il2CppInspector.Common/Plugins/API/V100/ILoadPipeline.cs:20-101](), [Il2CppInspector.Common/Plugins/Internal/PluginHooks.cs:23-63]()

## Event Information and Control Flow

When a plugin hook is called, it receives an event information object that provides context about the operation and allows the plugin to control the flow of execution.

The base class for all event information is `PluginEventInfo`, which contains:

- **FullyProcessed**: Set to true when your plugin has completely handled the event and no other plugins need to process it.
- **IsInvalid**: Set to true if your plugin found that the data is invalid.
- **IsDataModified**: Set to true if your plugin modified the provided data structure.
- **IsStreamModified**: Set to true if your plugin modified the underlying stream.

Specific pipeline stages have their own event info classes with additional properties. For example, `PluginPreProcessMetadataEventInfo` has a `SkipValidation` property that can be set to bypass certain validation checks.

### Plugin Event Flow Control

The plugin system processes plugins in the order they were enabled. When a hook is called:

1. The hook is called on the first enabled plugin that implements the relevant interface.
2. If the plugin sets `FullyProcessed` to true, no further plugins are called for that hook.
3. If not, the hook is called on the next enabled plugin, and so on.

This allows plugins to work together in a chain or to completely take over processing at specific stages.

Sources: [Il2CppInspector.Common/Plugins/API/V100/PluginEventInfo.cs:17-140](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:360-395]()

## Error Handling

Il2CppInspector provides a robust error handling mechanism for plugins. If a plugin throws an exception during execution, it is caught by the plugin manager, the plugin is disabled, and the error is reported through the `ErrorHandler` event.

```mermaid
sequenceDiagram
    participant App as Application
    participant PM as PluginManager
    participant Plugin as Plugin
    participant EH as Error Handler
    
    App->>PM: Call plugin method
    PM->>Plugin: Execute method
    alt Success
        Plugin-->>PM: Return result
        PM-->>App: Forward result
    else Exception
        Plugin->>PM: Throw exception
        PM->>PM: Disable plugin
        PM->>EH: Raise ErrorHandler event
        PM-->>App: Return error info
    end
```

To handle plugin errors in your application:

```csharp
PluginManager.ErrorHandler += (sender, e) => {
    Console.WriteLine($"Error in plugin {e.Plugin.Name}: {e.Exception.Message}");
    // Handle the error as appropriate for your application
};
```

For plugin developers, it's important to handle exceptions within your plugin code to prevent it from being disabled. Use try-catch blocks around potentially risky operations and report errors appropriately.

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:175-180](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:360-395]()

## Advanced Features

### Reentrant Methods

By default, Il2CppInspector prevents recursive calls to plugin methods to avoid infinite loops. If your plugin needs to make recursive calls, you can use the `Reentrant` attribute:

```csharp
using Il2CppInspector.PluginAPI;
using Il2CppInspector.PluginAPI.V100;

public class RecursivePlugin : IPlugin, ILoadPipeline
{
    // IPlugin implementation
    // ...
    
    [Reentrant]
    public void SomeMethodThatNeedsRecursion(SomeEventInfo info) {
        // This method can be called recursively
    }
}
```

### Status Updates

Plugins can provide status updates to the application using the `StatusUpdate` method:

```csharp
public void SomeMethod(SomeEventInfo info) {
    // Do some work
    this.StatusUpdate("Processing item 1 of 10");
    // Do more work
    this.StatusUpdate("Processing item 2 of 10");
    // etc.
}
```

The application can listen for these updates by subscribing to the `StatusHandler` event:

```csharp
PluginManager.StatusHandler += (sender, e) => {
    Console.WriteLine($"[{e.Plugin.Name}] {e.Text}");
};
```

Sources: [Il2CppInspector.Common/Plugins/API/ReentrantAttribute.cs:5-13](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:397-400]()

## Best Practices

### Plugin Development

1. **Keep It Simple**: Focus on a single responsibility for your plugin.
2. **Handle Errors**: Use try-catch blocks to prevent exceptions from disabling your plugin.
3. **Respect the Pipeline**: Only modify data when necessary and be mindful of other plugins.
4. **Document Your Plugin**: Provide clear descriptions for your plugin and its options.
5. **Versioning**: Use semantic versioning for your plugin and update the version when you make changes.

### Plugin Options

1. **Provide Defaults**: Always provide sensible default values for your options.
2. **Option Validation**: Add validation to ensure option values are within acceptable ranges.
3. **Minimal Required Options**: Only mark options as required when absolutely necessary.
4. **Clear Descriptions**: Provide clear, concise descriptions for each option.

### Performance

1. **Minimize Memory Usage**: Avoid unnecessary memory allocations, especially when processing large files.
2. **Efficient I/O**: Be careful with file operations, especially when processing large binary files.
3. **Consider Threading**: For long-running operations, consider using background threads to avoid blocking the UI.

Sources: [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:55-77](), [Il2CppInspector.Common/Plugins/Internal/PluginManager.cs:324-356]()

## Conclusion

Developing plugins for Il2CppInspector provides a powerful way to extend its functionality without modifying the core codebase. By implementing the appropriate interfaces and hooks, you can add new features, modify the analysis process, or customize the output to meet your specific needs.

Remember to follow the best practices and carefully handle errors to ensure your plugin works reliably and efficiently with Il2CppInspector.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppTests/Il2CppTests.csproj](Il2CppTests/Il2CppTests.csproj)
- [Il2CppTests/TestExpectedResults/GameAssembly-GenericTypes-x64.cs](Il2CppTests/TestExpectedResults/GameAssembly-GenericTypes-x64.cs)
- [Il2CppTests/TestExpectedResults/GameAssembly-GenericTypes-x86.cs](Il2CppTests/TestExpectedResults/GameAssembly-GenericTypes-x86.cs)
- [Il2CppTests/TestExpectedResults/GameAssembly-Methods-x64.cs](Il2CppTests/TestExpectedResults/GameAssembly-Methods-x64.cs)
- [Il2CppTests/TestExpectedResults/GameAssembly-Methods-x86.cs](Il2CppTests/TestExpectedResults/GameAssembly-Methods-x86.cs)
- [Il2CppTests/TestSources/References.cs](Il2CppTests/TestSources/References.cs)
- [Il2CppTests/generate-tests.ps1](Il2CppTests/generate-tests.ps1)

</details>



This document explains the testing framework and methodology used in Il2CppInspector. It covers how tests are structured, executed, and how to create new tests to verify the correctness of Il2CppInspector's functionality across different architectures and output formats.

## Test Organization and Structure

The Il2CppInspector testing system is organized around a set of test binaries, expected output files, and automated test generation. The system verifies that the inspection process correctly extracts and represents data from IL2CPP binaries across multiple architectures and output formats.

```mermaid
graph TD
    subgraph "Test Structure"
        TestDir["Il2CppTests/"]
        TestBin["TestBinaries/"]
        TestExp["TestExpectedResults/"]
        TestSrc["TestSources/"]
        GenScript["generate-tests.ps1"]
        TestsFile["Tests.cs (auto-generated)"]
        TestProj["Il2CppTests.csproj"]
        
        TestDir --> TestBin
        TestDir --> TestExp
        TestDir --> TestSrc
        TestDir --> GenScript
        TestDir --> TestsFile
        TestDir --> TestProj
        
        TestBin --> TestBin1["Generic Binary Directories"]
        TestBin --> TestBin2["Each containing IL2CPP files"]
        
        TestExp --> ExpCs["Expected C# Output (.cs)"]
        TestExp --> ExpJson["Expected JSON Output (.json)"]
        TestExp --> ExpH["Expected C++ Header Output (.h)"]
        
        TestSrc --> SrcFiles["Test C# Source Files"]
    end
```

Sources: [Il2CppTests/Il2CppTests.csproj:17-34](), [Il2CppTests/generate-tests.ps1:4-7]()

The key directories in the testing framework are:

- **TestBinaries**: Contains IL2CPP binary files for testing
- **TestExpectedResults**: Contains expected output files to validate against
- **TestSources**: Contains source code used to generate test binaries

## Test Generation and Execution Flow

Tests are automatically generated by the `generate-tests.ps1` script, which scans the TestBinaries directory and creates a test method for each binary.

```mermaid
flowchart TD
    subgraph "Test Generation"
        GenScript["generate-tests.ps1"] --> ScanBinDir["Scan TestBinaries directory"]
        ScanBinDir --> CheckPlugins["Check for plugins directory"]
        CheckPlugins --> CreateAttrs["Add NonParallelizable attribute if needed"]
        CreateAttrs --> GenTestCode["Generate Test method code"]
        GenTestCode --> WriteTests["Write Tests.cs file"]
    end
    
    subgraph "Test Execution"
        NUnit["NUnit Test Runner"] --> LoadTests["Load TestRunner class"]
        LoadTests --> ParallelExec["Execute tests in parallel where possible"]
        ParallelExec --> PerTestDir["For each test directory"]
        PerTestDir --> LoadOptions["Apply LoadOptions"]
        LoadOptions --> RunProcessor["Process binary with Il2CppInspector"]
        RunProcessor --> GenerateOutputs["Generate outputs (C#, JSON, C++)"]
        GenerateOutputs --> CompareResults["Compare with expected results"]
        CompareResults --> |Match| PassTest["Test passes"]
        CompareResults --> |Mismatch| FailTest["Test fails"]
    end
```

Sources: [Il2CppTests/generate-tests.ps1:22-42]()

## Running Tests

The test project uses NUnit as the testing framework. Tests can be run using:

- Visual Studio Test Explorer
- .NET CLI with `dotnet test Il2CppTests/Il2CppTests.csproj`
- Other NUnit compatible test runners

Most tests are configured to run in parallel with the `[Parallelizable(ParallelScope.All)]` attribute for efficiency, except for tests that use plugins which are marked as `[NonParallelizable]` to prevent conflicts.

Sources: [Il2CppTests/generate-tests.ps1:30-31](), [Il2CppTests/Il2CppTests.csproj:216-218]()

## Test Categories and Content

The tests cover a wide range of IL2CPP features that Il2CppInspector needs to handle correctly:

| Feature Category | Description | Example Files |
|------------------|-------------|--------------|
| Generic Types | Tests for correct handling of generic classes and methods | GameAssembly-GenericTypes-x64.cs, GenericTypes-ARM64.cs |
| Methods | Tests method parameter handling, return types | GameAssembly-Methods-x64.cs, Methods-ARMv7.cs |
| References | Tests for ref/out parameter handling | References-ARMv7.cs, GameAssembly-References-x86.cs |
| Arrays and Pointers | Tests array and pointer type handling | ArraysAndPointers-ARMv7.cs |
| Enums | Tests enumeration type handling | Enums-ARM64.cs, GameAssembly-Enums-x64.cs |
| Custom Attributes | Tests attribute extraction and representation | CustomAttributeData-ARM64.cs |
| Explicit Interfaces | Tests interface implementation | ExplicitInterfaces-ARMv7.cs |
| Properties | Tests property handling | Properties-ARM64.cs |

Sources: [Il2CppTests/Il2CppTests.csproj:37-92](), [Il2CppTests/TestSources/References.cs:14-23]()

## Architecture Support Matrix

Il2CppInspector is designed to support multiple architectures, and the test framework validates this support with test binaries for different platforms:

| Architecture | Description | File Pattern Examples |
|--------------|-------------|------------------------|
| x86 | 32-bit Intel/AMD | GameAssembly-*-x86.cs |
| x64 | 64-bit Intel/AMD | GameAssembly-*-x64.cs |
| ARMv7 | 32-bit ARM | *-ARMv7.cs |
| ARM64 | 64-bit ARM | *-ARM64.cs |

Each test feature is typically verified across all supported architectures to ensure cross-platform compatibility.

Sources: [Il2CppTests/Il2CppTests.csproj:37-92]()

## Creating New Tests

To create a new test for Il2CppInspector:

1. Prepare a C# source file in the TestSources directory that exercises the feature to test
2. Compile the source to an IL2CPP binary (typically through a Unity build)
3. Create a new directory in TestBinaries with the binary and metadata files
4. Optionally, create a `loadoptions.txt` file to specify custom load options
5. Run the `generate-tests.ps1` script to update the Tests.cs file
6. Manually verify the output is correct, then save it as the expected result in TestExpectedResults

The expected files should follow naming conventions like `FeatureName-Architecture.extension` or `GameAssembly-FeatureName-Architecture.extension`.

```mermaid
graph LR
    subgraph "Test Creation Process"
        CreateSrc["Create test source code"]
        CompileIL2CPP["Compile to IL2CPP binary"]
        AddToDir["Add to TestBinaries directory"]
        GenTests["Run generate-tests.ps1"]
        RunTest["Run test manually"]
        VerifyOutput["Verify output correctness"]
        SaveExpected["Save as expected output"]
        
        CreateSrc --> CompileIL2CPP
        CompileIL2CPP --> AddToDir
        AddToDir --> GenTests
        GenTests --> RunTest
        RunTest --> VerifyOutput
        VerifyOutput --> SaveExpected
    end
```

Sources: [Il2CppTests/generate-tests.ps1:22-39]()

## Output Formats Tested

The testing framework verifies that Il2CppInspector correctly generates multiple output formats:

1. **C# Code Stubs** (.cs files) - Representing the original .NET code structure
2. **JSON Metadata** (.json files) - For use with other tools and analysis
3. **C++ Header Files** (.h files) - For use in native code projects

For each test case and architecture, all relevant output formats are validated against expected results.

Sources: [Il2CppTests/Il2CppTests.csproj:37-207]()

## Test Automation

The test generation process is automated through the PowerShell script `generate-tests.ps1`. This script:

1. Scans the TestBinaries directory for test cases
2. Reads any custom load options from loadoptions.txt
3. Checks for a plugins directory (which requires non-parallel testing)
4. Generates a C# test method for each test case
5. Updates the Tests.cs file with all test methods

This automation makes it easy to add new tests without modifying test runner code.

Sources: [Il2CppTests/generate-tests.ps1:8-42]()

---

# Page: Unity Version Handling

# Unity Version Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs](Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs)
- [Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs](Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs)
- [Il2CppInspector.Common/IL2CPP/Il2CppBinaryClasses.cs](Il2CppInspector.Common/IL2CPP/Il2CppBinaryClasses.cs)
- [Il2CppInspector.Common/IL2CPP/MetadataClasses.cs](Il2CppInspector.Common/IL2CPP/MetadataClasses.cs)
- [Il2CppInspector.Common/Reflection/MethodInvoker.cs](Il2CppInspector.Common/Reflection/MethodInvoker.cs)
- [Il2CppInspector.Common/ResourceHelper.cs](Il2CppInspector.Common/ResourceHelper.cs)

</details>



## Purpose and Scope

This document details how Il2CppInspector handles different Unity versions during reverse engineering of IL2CPP applications. Unity regularly updates its IL2CPP implementation, changing data structures, field layouts, and APIs across versions. Il2CppInspector must adapt to these changes to accurately analyze and represent IL2CPP binaries from any Unity version.

The page covers version representation, metadata-to-Unity version mapping, version-specific binary structures, and header file management. For information about the general IL2CPP binary analysis process, see [Binary and Metadata Analysis](#2.1).

## Unity Version Representation

Il2CppInspector uses dedicated classes to represent and compare Unity versions, allowing precise version matching and range checks throughout the codebase.

```mermaid
classDiagram
    class UnityVersion {
        +int Major
        +int Minor
        +int Update
        +BuildTypeEnum BuildType
        +int BuildNumber
        +UnityVersion(string versionString)
        +CompareTo(UnityVersion other)
        +FromAssetFile(string filePath)
    }
    
    class BuildTypeEnum {
        <<enumeration>>
        Unspecified
        Alpha
        Beta
        ReleaseCandidate
        Final
        Patch
    }
    
    UnityVersion --> BuildTypeEnum
```

The `UnityVersion` class parses version strings like "5.3.0f1" or "2019.3.7", handling:
- Major, minor, and update numbers
- Build types (alpha, beta, release candidate, final, patch)
- Build numbers
- Version comparison logic for determining newer/older versions

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs:18-146]()

## Version Ranges and Constraints

To handle features available only in specific Unity versions, Il2CppInspector uses version ranges and a version attribute system.

```mermaid
classDiagram
    class UnityVersionRange {
        +UnityVersion Min
        +UnityVersion Max
        +bool Contains(UnityVersion version)
        +UnityVersionRange Intersect(UnityVersionRange other)
        +FromFilename(string headerFilename)
    }
    
    class VersionAttribute {
        <<attribute>>
        +double Min
        +double Max
    }
    
    UnityVersionRange --> "2" UnityVersion
```

The `UnityVersionRange` class:
- Defines a range between minimum and maximum Unity versions (inclusive)
- Provides methods to check if a specific version is within the range
- Allows intersecting ranges to find common version sets
- Can parse ranges from resource filenames

The `Version` attribute is applied to fields throughout the codebase to indicate their availability in specific Unity versions, particularly in metadata structure definitions.

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityVersion.cs:149-236]()

## Metadata Versions and Unity Versions

Unity uses a versioning system for its IL2CPP metadata that doesn't directly match Unity version numbers. Il2CppInspector maintains mappings between metadata versions and corresponding Unity versions.

```mermaid
graph LR
    subgraph "Unity Versions"
        U4["Unity 4.6.1p5"] --> M0["(No metadata.dat)"]
        U5["Unity 5.2.0f3"] --> M15["v15"]
        U53["Unity 5.3.0f4"] --> M16["v16"]
        U532["Unity 5.3.2f1"] --> M19["v19"]
        U533["Unity 5.3.3f1"] --> M20["v20"]
        U535["Unity 5.3.5f1"] --> M21["v21"]
        U55["Unity 5.5.0f3"] --> M22["v22"]
        U56["Unity 5.6.0f3"] --> M23["v23"]
        U2017["Unity 2017.1.0f3"] --> M24["v24"]
        U2018["Unity 2018.3.0f2"] --> M241["v24.1"]
        U2019["Unity 2019.1.0f2"] --> M242["v24.2"]
        U20193["Unity 2019.3.7f1"] --> M243["v24.3"]
        U20194["Unity 2019.4.15f1"] --> M244["v24.4"]
        U201942["Unity 2019.4.21f1"] --> M245["v24.5"]
        U2020["Unity 2020.2.0f1"] --> M27["v27"]
        U20202["Unity 2020.2.4f1"] --> M271["v27.1"]
        U2021["Unity 2021.1.0f1"] --> M272["v27.2"]
    end
```

This mapping is critical for:
- Selecting the appropriate header files
- Determining which fields are present in a specific binary's structures
- Guiding binary analysis for specific Unity versions

Sources: [Il2CppInspector.Common/IL2CPP/MetadataClasses.cs:12-32]()

## Version-Specific Binary Structures

IL2CPP binary structures change significantly between Unity versions. Il2CppInspector handles these changes through version annotations on structure fields.

### Key Structure Evolution Examples:

1. **Il2CppCodeRegistration**: Changed in v24.2 to replace method pointers with code gen modules
   ```
   [Version(Max = 24.1)]
   public ulong methodPointersCount;
   [Version(Max = 24.1)]
   public ulong pmethodPointers;
   
   [Version(Min = 24.2)]
   public ulong codeGenModulesCount;
   [Version(Min = 24.2)]
   public ulong pcodeGenModules;
   ```

2. **Il2CppMetadataRegistration**: Fields like `methodReferencesCount` were removed after v16
   ```
   [Version(Max = 16)]
   public long methodReferencesCount;
   [Version(Max = 16)]
   public ulong methodReferences;
   ```

3. **Il2CppGlobalMetadataHeader**: Fields like `rgctxEntriesOffset` were removed after v24.1
   ```
   [Version(Max = 24.1)]
   public int rgctxEntriesOffset;
   [Version(Max = 24.1)]
   public int rgctxEntriesCount;
   ```

The `Version` attribute controls which fields are read from binary data based on the detected metadata version.

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppBinaryClasses.cs:12-267](), [Il2CppInspector.Common/IL2CPP/MetadataClasses.cs:34-461]()

## Unity Headers Management

Il2CppInspector maintains header files for different Unity versions to correctly generate C++ scaffolding. The `UnityHeaders` class manages these version-specific headers.

```mermaid
classDiagram
    class UnityHeaders {
        +double MetadataVersion
        +UnityVersionRange VersionRange
        +UnityResource TypeHeaderResource
        +UnityResource APIHeaderResource
        +string GetTypeHeaderText(int WordSize)
        +string GetAPIHeaderText()
        +static UnityHeaders GetHeadersForVersion(UnityVersion version)
        +static List~UnityHeaders~ GuessHeadersForBinary(Il2CppBinary binary)
    }
    
    class UnityResource {
        +string Name
        +UnityVersionRange VersionRange
        +string GetText()
    }
    
    UnityHeaders --> UnityVersionRange
    UnityHeaders --> "2" UnityResource
```

Each `UnityHeaders` instance:
- Represents header files for a specific Unity version range
- Associates a metadata version with Unity version ranges
- Provides access to both type headers and API headers
- Can be matched to a binary based on structural analysis

The system works as follows:
1. Type headers contain IL2CPP type definitions
2. API headers define IL2CPP API functions
3. Headers are embedded resources named according to their version range
4. When analyzing a binary, appropriate headers are selected or guessed

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs:19-216]()

## Header Selection Algorithm

The header selection process is critical for correctly interpreting IL2CPP binaries. Il2CppInspector uses the following algorithm to match binaries to appropriate headers:

```mermaid
flowchart TD
    A["Binary Analysis Starts"] --> B["Extract Metadata Version"]
    B --> C["Find Type Headers Matching Metadata Version"]
    
    C --> D{"Is Metadata Version 21?"}
    D -- "Yes" --> E["Check fieldOffsets structure\n(pointer vs non-pointer)"]
    D -- "No" --> F["Continue with all matching headers"]
    
    E --> F
    
    F --> G["Determine Version Range of Selected Headers"]
    G --> H["Find API Headers in that Version Range"]
    
    H --> I{"Does Binary Have API Exports?"}
    I -- "No" --> J["Use Earliest API Version\nin Selected Range"]
    I -- "Yes" --> K["Match Exports against API Function Lists"]
    
    K --> L["Find Best Matching API Headers"]
    L --> M["Intersect Type Header Ranges\nwith API Header Ranges"]
    
    J --> N["Return Resulting Headers"]
    M --> N
```

Special considerations:
- Metadata version 21 requires additional checks for field offset pointer structure
- When API exports are missing, defaults to the earliest version in the range
- Exports are matched against function lists extracted from API headers
- Final selection is the intersection of type and API header ranges

Sources: [Il2CppInspector.Common/Cpp/UnityHeaders/UnityHeaders.cs:98-175]()

## Version Impact on Method Invocation

Method invocation signatures and calling conventions also change between Unity versions. Il2CppInspector handles these changes in the `MethodInvoker` class.

```mermaid
classDiagram
    class MethodInvoker {
        +int Index
        +bool IsStatic
        +TypeInfo ReturnType
        +TypeInfo[] ParameterTypes
        +(ulong, ulong) VirtualAddress
        +string GetSignature(UnityVersion version)
    }
    
    note for MethodInvoker "Changes signature format based on Unity version"
```

For Unity versions before 2017.1.0, the method signature is:
```c
void* {Name}(const MethodInfo* method, void* obj, void** args)
```

For Unity 2017.1.0 and later, it changes to:
```c
void* {Name}(Il2CppMethodPointer pointer, const MethodInfo* methodMetadata, void* obj, void** args)
```

This version-specific handling ensures correct method invocation across different Unity versions.

Sources: [Il2CppInspector.Common/Reflection/MethodInvoker.cs:18-73]()

## Resource Management

Unity version-specific resources (like header files) are embedded in the Il2CppInspector assembly and accessed through the `ResourceHelper` class.

```mermaid
classDiagram
    class ResourceHelper {
        +static string GetText(string resourceName)
        +static IEnumerable~string~ GetNamesForNamespace(string ns)
    }
    
    class UnityHeaders {
        +UnityResource TypeHeaderResource
        +UnityResource APIHeaderResource
    }
    
    UnityHeaders --> ResourceHelper : uses
```

Header files are organized by namespace and named according to their metadata version and Unity version range. The resource system enables:
- Embedding all header variants within the assembly
- Retrieving headers for specific Unity versions
- Parsing version information from resource names

Sources: [Il2CppInspector.Common/ResourceHelper.cs:15-36]()

## Best Practices for Extension Developers

When extending Il2CppInspector to handle new Unity versions:

1. **Version Attributes**: Use `[Version(Min = x, Max = y)]` to mark fields in structure definitions
2. **Version Comparisons**: Use `UnityVersion.CompareTo()` instead of equality checks
3. **Header Files**: Add new headers following the existing naming conventions
4. **API Changes**: Check for API differences using function export analysis
5. **Testing**: Validate against binaries from the specific Unity version

This ensures compatibility and accuracy when analyzing binaries from newer Unity versions.