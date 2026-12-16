# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [De4DotCommon.props](De4DotCommon.props)
- [LICENSE.dnlib.txt](LICENSE.dnlib.txt)
- [README.md](README.md)
- [build.ps1](build.ps1)
- [de4dot.cui/Properties/AssemblyInfo.cs](de4dot.cui/Properties/AssemblyInfo.cs)
- [de4dot.snk](de4dot.snk)
- [deobfuscator.Template/readme.txt](deobfuscator.Template/readme.txt)

</details>



de4dot is an open source (GPLv3) .NET deobfuscator and unpacker written in C#. Its primary purpose is to restore packed and obfuscated .NET assemblies to a form that closely resembles the original assembly. While de4dot can fully restore most obfuscation techniques like string encryption and control flow obfuscation, symbol renaming cannot be completely reversed since the original names are typically not preserved in the obfuscated assembly.

This document provides a high-level overview of de4dot's capabilities, supported obfuscators, and core architecture. For specific information about installation and usage, see [Installation & Usage](#1.1), and for building the project from source, see [Building from Source](#1.2).

## Key Features

de4dot performs a wide range of deobfuscation techniques to restore obfuscated .NET assemblies:

| Feature | Description |
|---------|-------------|
| String Decryption | Decrypts encrypted strings, both statically and dynamically |
| Method Decryption | Restores encrypted method bodies |
| Proxy Call Removal | Removes proxy methods that obfuscators use to hide direct method calls |
| Control Flow Restoration | Simplifies obfuscated control flow to make code readable |
| Resource Decryption | Decrypts encrypted resources in .NET assemblies |
| Embedded File Extraction | Extracts and decompresses embedded assemblies |
| Symbol Renaming | Renames obfuscated symbols to human-readable identifiers |
| Anti-Debug Removal | Removes anti-debugging and tamper detection code |
| Type Restoration | Restores types of method parameters and fields |
| PE to .NET Conversion | Converts PE-wrapped .NET assemblies back to standard .NET format |
| Inline Method Restoration | Reunites code fragmented across multiple methods |

Sources: [README.md:20-42]()

## Supported Obfuscators

de4dot supports a comprehensive list of commercial and free .NET obfuscators and packers:

- Agile.NET (CliSecure)
- Babel.NET
- CodeFort
- CodeVeil
- CodeWall
- CryptoObfuscator
- DeepSea Obfuscator
- Dotfuscator
- .NET Reactor
- Eazfuscator.NET
- Goliath.NET
- ILProtector
- MaxtoCode
- MPRESS
- Rummage
- Skater.NET
- SmartAssembly
- Spices.Net
- Xenocode

For details on specific obfuscators, see the [Obfuscator-Specific Deobfuscators](#5) section.

Sources: [README.md:43-64]()

## High-Level Architecture

### System Overview Diagram

```mermaid
graph TD
    CLI["Command Line Interface 
    (de4dot.cui)"] --> Core["Core Deobfuscation Engine"]
    Core --> FR["File Resolution"]
    Core --> OD["Obfuscator Detection"]
    OD --> SpecDeob["Obfuscator-Specific Deobfuscators"]
    
    SpecDeob --> Confuser["Confuser Deobfuscator"]
    SpecDeob --> DNR[".NET Reactor Deobfuscator"]
    SpecDeob --> CryptoObf["CryptoObfuscator Deobfuscator"]
    SpecDeob --> Eazfuscator["Eazfuscator.NET Deobfuscator"]
    SpecDeob --> Others["Other Deobfuscators..."]
    
    Core --> PostProc["Post-Processing"]
    PostProc --> Renamer["Symbol Renamer"]
    PostProc --> TypesRest["Types Restorer"]
    
    FR --> AssemblyResolver["Assembly Resolver"]
    FR --> ResourceResolver["Resource Resolver"]
```

de4dot's architecture consists of a command-line interface that interacts with the core deobfuscation engine. The engine first detects which obfuscator was used, then applies the appropriate deobfuscator module to process the assembly. After the main deobfuscation tasks are completed, post-processing components rename symbols and restore types to improve code readability.

Sources: [README.md:4-6](), [De4DotCommon.props:1-20]()

### Deobfuscation Process Flow

```mermaid
flowchart TD
    Start(["Start"]) --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> LoadFiles["Load Input Files"]
    LoadFiles --> DetectObf{"Detect Obfuscator"}
    
    DetectObf --> |"Unknown"| Generic["Apply Generic Deobfuscation"]
    DetectObf --> |"Identified"| Specific["Apply Specific Deobfuscator"]
    
    Specific --> DecryptModule["Decrypt Module if Encrypted"]
    DecryptModule --> ReloadModule["Reload Module if Necessary"]
    ReloadModule --> DeobBegin["DeobfuscateBegin()"]
    
    DeobBegin --> DecryptStrings["Decrypt Strings"]
    DecryptStrings --> FixProxyCalls["Fix Proxy Calls"]
    FixProxyCalls --> RestoreControlFlow["Restore Control Flow"]
    RestoreControlFlow --> DecryptResources["Decrypt Resources"]
    
    Generic --> RenameSymbols["Rename Symbols"]
    DecryptResources --> RenameSymbols
    
    RenameSymbols --> RestoreTypes["Restore Types"]
    RestoreTypes --> DeobEnd["DeobfuscateEnd()"]
    DeobEnd --> SaveFiles["Save Deobfuscated Files"]
    SaveFiles --> End(["End"])
```

The deobfuscation process starts with parsing command-line arguments and loading the target assemblies. The system then detects the obfuscator used and applies either specific deobfuscation techniques for known obfuscators or generic techniques for unknown ones. The process includes decrypting modules, strings, and resources, fixing proxy calls, and restoring control flow. Finally, symbols are renamed, types are restored, and the deobfuscated files are saved.

Sources: [README.md:75-204]()

## Implementation Details

de4dot is implemented in C# and targets multiple frameworks:
- .NET Framework 3.5 and 4.5
- .NET Core 2.1 and 3.1

This multi-targeting approach ensures compatibility with a wide range of environments and allows the tool to work on different operating systems. The project uses dnlib for reading and writing .NET assemblies.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Name
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateEnd()
    }
    
    class ObfuscatedFile {
        -IDeobfuscator deobfuscator
        +Load(IList~IDeobfuscator~)
        +Deobfuscate()
        +Save()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- SpecificDeobfuscators
    ObfuscatedFile o-- IDeobfuscator
```

The core architecture follows a plugin-based design where specific deobfuscators implement the `IDeobfuscator` interface through the `DeobfuscatorBase` abstract class. The `ObfuscatedFile` class represents a file being processed and manages the deobfuscation workflow.

Sources: [De4DotCommon.props:4-18](), [de4dot.cui/Properties/AssemblyInfo.cs:1-24]()

## Important Considerations

When using de4dot, there are several important factors to keep in mind:

1. **Security Warning**: Obfuscated assemblies may contain malware. de4dot sometimes loads assemblies into memory for execution during deobfuscation, so it's recommended to run it in a sandbox environment.

2. **Multi-Assembly Deobfuscation**: When an application consists of multiple obfuscated assemblies, it's usually necessary to deobfuscate all of them simultaneously to maintain cross-assembly references.

3. **Symbol Preservation**: In some cases, it's necessary to preserve metadata tokens, particularly when working with reflection-heavy applications or XAML. de4dot provides options to control this behavior.

4. **Limitations**: While de4dot can reverse most obfuscation techniques, some advanced obfuscation methods may not be fully reversed, and original symbol names cannot be recovered.

Sources: [README.md:68-74](), [README.md:83-89](), [README.md:114-138]()

## Project Information

de4dot is licensed under the GNU General Public License v3 (GPLv3), making it free software that can be redistributed and modified under the terms of the license. The project uses dnlib (MIT licensed) to read and write .NET assemblies.

For more detailed information about specific aspects of de4dot, please refer to the other sections of this documentation.

Sources: [README.md:1-19](), [LICENSE.dnlib.txt:1-25]()

---

# Page: Installation & Usage

# Installation & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [De4DotCommon.props](De4DotCommon.props)
- [LICENSE.dnlib.txt](LICENSE.dnlib.txt)
- [README.md](README.md)
- [build.ps1](build.ps1)
- [de4dot.code/AssemblyResolver.cs](de4dot.code/AssemblyResolver.cs)
- [de4dot.code/DeobfuscatorContext.cs](de4dot.code/DeobfuscatorContext.cs)
- [de4dot.code/IDeobfuscatorContext.cs](de4dot.code/IDeobfuscatorContext.cs)
- [de4dot.code/Logger.cs](de4dot.code/Logger.cs)
- [de4dot.code/deobfuscators/Operations.cs](de4dot.code/deobfuscators/Operations.cs)
- [de4dot.cui/CommandLineParser.cs](de4dot.cui/CommandLineParser.cs)
- [de4dot.cui/FilesDeobfuscator.cs](de4dot.cui/FilesDeobfuscator.cs)
- [de4dot.snk](de4dot.snk)
- [deobfuscator.Template/readme.txt](deobfuscator.Template/readme.txt)

</details>



This document explains how to obtain, install, and use de4dot, a .NET deobfuscator and unpacker. It covers obtaining the software, command-line usage patterns, and common deobfuscation scenarios. For instructions on building de4dot from source, see [Building from Source](#1.2).

## Obtaining de4dot

De4dot is available as pre-built binaries for several target frameworks. The easiest way to get started is to download these binaries.

### Pre-built Binaries

You can download pre-built binaries from the GitHub CI build server, which provides builds for multiple target frameworks:

- .NET Framework 3.5
- .NET Framework 4.5
- .NET Core 2.1
- .NET Core 3.1

Sources: [README.md:8-11](), [.github/workflows/build.yml:27-49](), [De4DotCommon.props:3-9]()

### Supported Platforms

De4dot runs on:
- Windows (all builds)
- macOS and Linux (via .NET Core builds)

## Basic Usage

### Simplest Method for Beginners

For beginners, the simplest way to use de4dot is to drag and drop a .NET assembly file onto the de4dot.exe executable:

```
Drag and drop file(s) onto de4dot.exe and wait a few seconds.
```

De4dot will automatically detect the obfuscator used, apply the appropriate deobfuscation techniques, and save the deobfuscated file.

Sources: [README.md:78-81]()

### Command-Line Syntax

The general command-line syntax is:

```
de4dot <options> <file options>
```

Where:
- `<options>` are general settings for the deobfuscation process
- `<file options>` specify which files to process and how

Sources: [README.md:75-371](), [de4dot.cui/CommandLineParser.cs:30-436]()

## Command-Line Flow

The following diagram shows the typical command-line operation flow when running de4dot:

```mermaid
flowchart TD
    Start["Start de4dot"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> LoadFiles["Load Input Files"]
    LoadFiles --> DetectObf{"Detect Obfuscator"}
    DetectObf -->|"Known Obfuscator"| SpecificDeob["Apply Specific Deobfuscator"]
    DetectObf -->|"Unknown"| GenericDeob["Apply Generic Deobfuscation"]
    SpecificDeob --> DeobProcess["Deobfuscation Process"]
    DeobProcess --> StringDecrypt["Decrypt Strings"]
    DeobProcess --> ProxyFix["Fix Proxy Calls"]
    DeobProcess --> ControlFlow["Restore Control Flow"]
    DeobProcess --> ResourceDecrypt["Decrypt Resources"]
    GenericDeob --> Rename["Rename Symbols"]
    StringDecrypt --> Rename
    ProxyFix --> Rename
    ControlFlow --> Rename
    ResourceDecrypt --> Rename
    Rename --> SaveFiles["Save Deobfuscated Files"]
    SaveFiles --> End["End"]
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:81-89](), [de4dot.cui/FilesDeobfuscator.cs:142-162](), [de4dot.cui/FilesDeobfuscator.cs:359-377]()

## Common Usage Scenarios

### Deobfuscating a Single File

To deobfuscate a single file:

```
de4dot file.dll
```

This will save the deobfuscated file as `file-cleaned.dll` in the same directory.

### Specifying Output Filename

To specify a different output filename:

```
de4dot file.dll -o output.dll
```

Sources: [README.md:395-396](), [de4dot.cui/CommandLineParser.cs:255-262]()

### Deobfuscating Multiple Files

When multiple assemblies reference each other, it's usually necessary to deobfuscate them all together:

```
de4dot file1.dll file2.dll file3.dll
```

Alternatively, you can specify each file with its output:

```
de4dot file1.dll -f file2.dll -o file2.out -f file3.dll -o file3.out
```

Sources: [README.md:83-86](), [README.md:396]()

### Processing Directories Recursively

To scan a directory recursively for .NET assemblies and deobfuscate them all:

```
de4dot -r c:\input -ru -ro c:\output
```

Where:
- `-r c:\input`: Recursively scan the input directory
- `-ru`: Ignore files with unknown/unsupported obfuscators
- `-ro c:\output`: Place output files in this directory

Sources: [README.md:88-95](), [de4dot.cui/CommandLineParser.cs:93-109]()

## Obfuscator Detection

### Detecting Without Deobfuscating

To detect which obfuscator was used without performing deobfuscation:

```
de4dot -d file.dll
```

To detect obfuscators in all files in a directory:

```
de4dot -d -r c:\input
```

To show only files obfuscated with supported obfuscators:

```
de4dot -d -r c:\input -ru
```

Sources: [README.md:97-112](), [de4dot.cui/CommandLineParser.cs:110-112]()

### Forcing a Specific Obfuscator

If de4dot fails to detect the obfuscator correctly, you can force it to use a specific deobfuscator:

```
de4dot file.dll -p sa
```

Where `sa` is the obfuscator type code (in this example, SmartAssembly).

Sources: [README.md:154-167](), [de4dot.cui/CommandLineParser.cs:263-269]()

## Advanced Options

### String Decryption Options

De4dot can decrypt strings in various ways:

```
de4dot file.dll --strtyp delegate --strtok 06012345
```

String decrypter types:
- `none`: Don't decrypt strings
- `default`: Use default string decrypter type
- `static`: Use static string decrypter
- `delegate`: Use a delegate to call the string decrypter
- `emulate`: Emulate certain instructions

Sources: [README.md:143-152](), [de4dot.cui/CommandLineParser.cs:75-81](), [de4dot.cui/CommandLineParser.cs:270-281]()

### Command-Line Options Structure

```mermaid
graph TD
    CLI["Command Line Interface"]
    CLI --> FileOpts["File Options"]
    CLI --> DeobOpts["Deobfuscation Options"]
    CLI --> AdvancedOpts["Advanced Options"]
    CLI --> MiscOpts["Miscellaneous Options"]
    
    FileOpts --> Input["-f file.dll - Input file"]
    FileOpts --> Output["-o output.dll - Output file"]
    FileOpts --> Force["-p type - Force obfuscator type"]
    
    DeobOpts --> StrType["--strtyp type - String decrypter type"]
    DeobOpts --> StrToken["--strtok method - String decrypter method"]
    DeobOpts --> NoCflow["--no-cflow-deob - Disable control flow deobfuscation"]
    DeobOpts --> OnlyCflow["--only-cflow-deob - Only control flow deobfuscation"]
    DeobOpts --> KeepTypes["--keep-types - Keep obfuscator artifacts"]
    
    AdvancedOpts --> Tokens["--preserve-tokens - Preserve metadata tokens"]
    AdvancedOpts --> Table["--preserve-table - Preserve specific tables"]
    AdvancedOpts --> Strings["--preserve-strings - Preserve #Strings heap"]
    AdvancedOpts --> US["--preserve-us - Preserve #US heap"]
    AdvancedOpts --> Blob["--preserve-blob - Preserve #Blob heap"]
    
    MiscOpts --> Recursive["-r dir - Scan directory recursively"]
    MiscOpts --> RecOutput["-ro dir - Output directory for recursive scan"]
    MiscOpts --> SkipUnknown["-ru - Skip unknown obfuscators"]
    MiscOpts --> Detect["-d - Detect obfuscators only"]
    MiscOpts --> DontRename["--dont-rename - Don't rename symbols"]
    MiscOpts --> KeepNames["--keep-names - Control what to rename"]
    MiscOpts --> Verbose["-v - Verbose output"]
```

Sources: [de4dot.cui/CommandLineParser.cs:93-237](), [README.md:114-203]()

### Symbol Renaming Control

To disable all symbol renaming:

```
de4dot --dont-rename file.dll
```

To control which symbols to rename/not rename:

```
de4dot --keep-names pem file1.dll
```

Where flags represent:
- `n`: namespaces
- `t`: types
- `p`: properties
- `e`: events
- `f`: fields
- `m`: methods
- `a`: arguments
- `g`: generic parameters
- `d`: delegate fields

Sources: [README.md:169-181](), [de4dot.cui/CommandLineParser.cs:116-138]()

### Preserving Metadata

For advanced scenarios where preserving metadata tokens is required:

```
de4dot --preserve-tokens file1.dll
```

To preserve specific tables:

```
de4dot --preserve-table all,-pd file1.dll
```

This preserves all important tokens except Param tokens.

Sources: [README.md:114-142](), [de4dot.cui/CommandLineParser.cs:174-222]()

## Assembly Resolution

De4dot automatically searches for dependencies in common locations. You can add additional search paths:

```
de4dot --asm-path "C:\path\to\assemblies" file1.dll
```

The system uses an enhanced assembly resolver that checks many standard .NET SDK and framework directories.

Sources: [de4dot.code/AssemblyResolver.cs:27-192](), [de4dot.cui/CommandLineParser.cs:113-115]()

## Warning on Malware

When using de4dot, especially with the string decryption options that execute code:

```
de4dot file1.dll --strtyp delegate --strtok 06012345
```

Be aware that the obfuscated assembly and its dependencies are loaded into memory for execution. It's recommended to use a sandbox environment if you suspect the assembly might be malware.

Sources: [README.md:68-73](), [README.md:143-152]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [De4DotCommon.props](De4DotCommon.props)
- [LICENSE.dnlib.txt](LICENSE.dnlib.txt)
- [README.md](README.md)
- [build.ps1](build.ps1)
- [de4dot.cui/Properties/AssemblyInfo.cs](de4dot.cui/Properties/AssemblyInfo.cs)
- [de4dot.snk](de4dot.snk)
- [deobfuscator.Template/readme.txt](deobfuscator.Template/readme.txt)

</details>



This document provides instructions for building de4dot from source code, including prerequisites, supported platforms, and build steps. For information about using the pre-built binaries, see [Installation & Usage](#1.1).

## Prerequisites

Before building de4dot, ensure you have the following prerequisites installed:

1. **Development Environment**:
   - Windows operating system (Windows 7 or later)
   - Visual Studio 2019 or later with .NET development workload
   - PowerShell 5.0 or later

2. **Dependencies**:
   - [dnlib](https://github.com/0xd4d/dnlib/) - This is a required dependency referenced as a NuGet package
   - NuGet package restore should handle this automatically during build

Sources: [README.md:6-6](), [De4DotCommon.props:17-17]()

## Supported Target Frameworks

de4dot can be built for multiple target frameworks:

| Target Framework | Description |
|------------------|-------------|
| .NET Framework 3.5 | Compatible with Windows XP and later |
| .NET Framework 4.5 | Compatible with Windows Vista and later |
| .NET Core 2.1 | Cross-platform support (Windows, macOS, Linux) |
| .NET Core 3.1 | Cross-platform support with improved performance |

Sources: [De4DotCommon.props:7-8]()

```mermaid
graph TB
    subgraph "de4dot Solution Files"
        NF["de4dot.netframework.sln"]
        NC["de4dot.sln"]
    end
    
    subgraph "Target Frameworks"
        Net35["net35"]
        Net45["net45"]
        Core21["netcoreapp2.1"]
        Core31["netcoreapp3.1"]
    end
    
    NF --> Net35
    NF --> Net45
    NC --> Core21
    NC --> Core31
    
    subgraph "Output Artifacts"
        Net35Out["Release/net35/de4dot.exe"]
        Net45Out["Release/net45/de4dot.exe"]
        Core21Out["publish-netcoreapp2.1/de4dot.dll"]
        Core31Out["publish-netcoreapp3.1/de4dot.dll"]
    end
    
    Net35 --> Net35Out
    Net45 --> Net45Out
    Core21 --> Core21Out
    Core31 --> Core31Out
```
*Target frameworks and build outputs*

Sources: [De4DotCommon.props:7-8](), [build.ps1:7-21]()

## Building Using the Build Script

The easiest way to build de4dot is by using the included PowerShell build script:

1. Clone the repository:
   ```
   git clone https://github.com/de4dot/de4dot.git
   cd de4dot
   ```

2. Run the build script from PowerShell:
   ```
   .\build.ps1
   ```

This script will:
- Build the .NET Framework 3.5 version
- Build the .NET Framework 4.5 version
- Build the .NET Core 2.1 version
- Build the .NET Core 3.1 version
- Remove debug files (.pdb), documentation files (.xml), and test files

Sources: [build.ps1:1-21](), [.github/workflows/build.yml:20-25]()

## Manual Build Instructions

If you prefer to build manually or need more control over the build process, follow these steps:

### Building .NET Framework Versions

These steps use MSBuild directly because `dotnet build` doesn't support the net35 target framework:

1. Build the .NET Framework 3.5 version:
   ```
   msbuild -v:m -restore -t:Build -p:Configuration=Release -p:TargetFramework=net35 de4dot.netframework.sln
   ```

2. Build the .NET Framework 4.5 version:
   ```
   msbuild -v:m -restore -t:Build -p:Configuration=Release -p:TargetFramework=net45 de4dot.netframework.sln
   ```

Output files will be in the `Release\net35` and `Release\net45` directories respectively.

Sources: [build.ps1:7-13]()

### Building .NET Core Versions

1. Build the .NET Core 2.1 version:
   ```
   dotnet publish -c Release -f netcoreapp2.1 -o publish-netcoreapp2.1 de4dot
   ```

2. Build the .NET Core 3.1 version:
   ```
   dotnet publish -c Release -f netcoreapp3.1 -o publish-netcoreapp3.1 de4dot
   ```

Output files will be in the `publish-netcoreapp2.1` and `publish-netcoreapp3.1` directories respectively.

Sources: [build.ps1:15-21]()

## Build Process Architecture

```mermaid
flowchart TD
    Start([Start Build Process]) --> CheckPrereq["Check Prerequisites"]
    CheckPrereq --> BuildNet35["Build .NET 3.5 Target<br>(MSBuild)"]
    BuildNet35 --> CleanNet35["Clean Net35 Output<br>(Remove PDBs, XMLs)"]
    CleanNet35 --> BuildNet45["Build .NET 4.5 Target<br>(MSBuild)"]
    BuildNet45 --> CleanNet45["Clean Net45 Output<br>(Remove PDBs, XMLs)"]
    CleanNet45 --> BuildCore21["Build .NET Core 2.1<br>(dotnet publish)"]
    BuildCore21 --> CleanCore21["Clean Core2.1 Output<br>(Remove PDBs, XMLs)"]
    CleanCore21 --> BuildCore31["Build .NET Core 3.1<br>(dotnet publish)"]
    BuildCore31 --> CleanCore31["Clean Core3.1 Output<br>(Remove PDBs, XMLs)"]
    CleanCore31 --> End([End Build Process])
```
*de4dot build process flow*

Sources: [build.ps1:1-21]()

## Build Artifacts and Output

After successfully building, you'll find the following artifacts:

| Target Framework | Output Location | Main Executable |
|------------------|-----------------|----------------|
| .NET Framework 3.5 | `Release\net35` | de4dot.exe |
| .NET Framework 4.5 | `Release\net45` | de4dot.exe |
| .NET Core 2.1 | `publish-netcoreapp2.1` | de4dot.dll (run with `dotnet de4dot.dll`) |
| .NET Core 3.1 | `publish-netcoreapp3.1` | de4dot.dll (run with `dotnet de4dot.dll`) |

Sources: [build.ps1:7-21](), [.github/workflows/build.yml:27-49]()

## Key Project Configuration

The main project configuration is defined in `De4DotCommon.props`, which contains:

- Target framework definitions
- Assembly signing information
- Version information
- Output paths
- Dependency versions

```mermaid
classDiagram
    class De4DotCommon {
        <<Property Group>>
        +De4DotNetFramework: bool
        +TargetFrameworks: string
        +Features: string
        +LangVersion: string
        +SignAssembly: bool
        +AssemblyOriginatorKeyFile: string
        +Version: string
        +Copyright: string
        +OutputPath: string
        +DnlibVersion: string
    }
    
    class BuildScript {
        <<PowerShell>>
        +Build .NET 3.5
        +Build .NET 4.5
        +Build .NET Core 2.1
        +Build .NET Core 3.1
        +Clean output files
    }
    
    class SolutionFiles {
        <<Solutions>>
        +de4dot.netframework.sln
        +de4dot.sln
    }
    
    De4DotCommon --> SolutionFiles : "Provides properties to"
    SolutionFiles --> BuildScript : "Used by"
```
*Key configuration and build relationships*

Sources: [De4DotCommon.props:1-20]()

## Troubleshooting

### Common Issues

1. **Missing dnlib dependency**:
   - Ensure NuGet package restore is enabled
   - The build should automatically restore the required dnlib version (3.3.2)

2. **MSBuild not found**:
   - Make sure Visual Studio is installed with the .NET desktop development workload
   - Add MSBuild to your PATH or use the Visual Studio Developer Command Prompt

3. **Build errors related to target frameworks**:
   - For .NET 3.5 build issues, ensure that .NET Framework 3.5 is installed on your system
   - For .NET Core builds, make sure the appropriate .NET Core SDK is installed

Sources: [README.md:6-6](), [De4DotCommon.props:17-17]()

### Verifying Your Build

To verify that your build was successful, you can run the built executable with the `-h` flag to display the help screen:

For .NET Framework builds:
```
Release\net35\de4dot.exe -h
```

For .NET Core builds:
```
dotnet publish-netcoreapp3.1\de4dot.dll -h
```

You should see the command-line help information displayed.

Sources: [README.md:75-108]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/AssemblyResolver.cs](de4dot.code/AssemblyResolver.cs)
- [de4dot.code/DeobfuscatorContext.cs](de4dot.code/DeobfuscatorContext.cs)
- [de4dot.code/IDeobfuscatorContext.cs](de4dot.code/IDeobfuscatorContext.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/Logger.cs](de4dot.code/Logger.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/de4dot.code.csproj](de4dot.code/de4dot.code.csproj)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs](de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Lzmat.cs](de4dot.code/deobfuscators/MPRESS/Lzmat.cs)
- [de4dot.code/deobfuscators/Operations.cs](de4dot.code/deobfuscators/Operations.cs)
- [de4dot.code/deobfuscators/TypesRestorer.cs](de4dot.code/deobfuscators/TypesRestorer.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.cui/CommandLineParser.cs](de4dot.cui/CommandLineParser.cs)
- [de4dot.cui/FilesDeobfuscator.cs](de4dot.cui/FilesDeobfuscator.cs)
- [de4dot.cui/Program.cs](de4dot.cui/Program.cs)

</details>



## Overview

This document describes the core architecture of de4dot, a .NET deobfuscator and unpacker tool. It explains the main components, their responsibilities, and how they interact during the deobfuscation process. For information about specific deobfuscation techniques, see [Deobfuscation Techniques](#4), and for details about specific obfuscator support, see [Obfuscator-Specific Deobfuscators](#5).

The core architecture provides the framework that enables de4dot to process obfuscated .NET assemblies, detect which obfuscator was used, apply the appropriate deobfuscation techniques, and produce readable output files.

## High-Level Architecture

The architecture of de4dot follows a modular design with several key components working together to deobfuscate .NET assemblies.

```mermaid
graph TD
    CLI["Command Line Interface"] --> FD["FilesDeobfuscator"]
    FD --> OF["ObfuscatedFile"]
    OF --> AM["AssemblyModule"]
    OF --> DeobContext["DeobfuscatorContext"]
    OF --> Deob["IDeobfuscator"]
    AM --> AR["TheAssemblyResolver"]
    Deob --> DeobBase["DeobfuscatorBase"]
    DeobBase --> StrDecrypt["String Decryption"]
    DeobBase --> MethodDecrypt["Method Decryption"]
    DeobBase --> ProxyFix["Proxy Call Fixing"]
    DeobBase --> TypesRemove["Types Removal"]
    OF --> DSI["DynamicStringInliner"]
    OF --> RenameSymbols["Symbol Renaming"]
    
    classDef core fill:#fff,stroke:#333,stroke-width:2px;
    class OF,Deob,DeobBase,AM,AR core;
```

Sources: [de4dot.code/ObfuscatedFile.cs:35-786](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.cui/FilesDeobfuscator.cs:31-392]()

The core architecture is built around several key abstractions:

1. **ObfuscatedFile**: Represents a .NET assembly to be deobfuscated
2. **IDeobfuscator/DeobfuscatorBase**: Defines deobfuscation operations and provides common functionality
3. **AssemblyModule**: Handles loading and saving of .NET modules
4. **DeobfuscatorContext**: Provides shared context between multiple deobfuscation operations
5. **TheAssemblyResolver**: Resolves assembly dependencies during deobfuscation

## Core Components

### ObfuscatedFile

The `ObfuscatedFile` class is the central component that orchestrates the deobfuscation process for a single file.

```mermaid
classDiagram
    class IObfuscatedFile {
        <<interface>>
        +ModuleDefMD ModuleDefMD
        +IDeobfuscator Deobfuscator
        +IDeobfuscatorContext DeobfuscatorContext
        +string Filename
        +string NewFilename
        +Load(IList~IDeobfuscator~)
        +DeobfuscateBegin()
        +Deobfuscate()
        +DeobfuscateEnd()
        +Save()
    }
    
    class ObfuscatedFile {
        -ModuleDefMD module
        -IDeobfuscator deob
        -AssemblyModule assemblyModule
        -IAssemblyClient assemblyClient
        -DynamicStringInliner dynamicStringInliner
        +Load(IList~IDeobfuscator~)
        +Deobfuscate()
        +DeobfuscateBegin()
        +DeobfuscateEnd()
        +Save()
        -DetectObfuscator(IEnumerable~IDeobfuscator~)
        -DeobfuscateMethods()
    }
    
    IObfuscatedFile <|.. ObfuscatedFile
```

Sources: [de4dot.code/ObfuscatedFile.cs:36-786](), [de4dot.code/IObfuscatedFile.cs:27-46]()

The `ObfuscatedFile` class:
- Loads a .NET module for deobfuscation
- Detects which obfuscator was used
- Coordinates the deobfuscation process
- Handles string decryption (static or dynamic)
- Manages method deobfuscation
- Saves the deobfuscated file

Key methods:
- `Load()`: Loads the assembly and identifies the obfuscator
- `Deobfuscate()`: Executes the deobfuscation process
- `Save()`: Writes the deobfuscated assembly to disk

### Deobfuscator Framework

The deobfuscator framework, based on the `IDeobfuscator` interface and `DeobfuscatorBase` class, provides the foundation for implementing specific deobfuscators.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +IDeobfuscatorOptions TheOptions
        +IOperations Operations
        +StringFeatures StringFeatures
        +RenamingOptions RenamingOptions
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        #List~RemoveInfo~ typesToRemove
        #List~RemoveInfo~ methodsToRemove
        #List~RemoveInfo~ fieldsToRemove
        #bool CanRemoveTypes
        +Detect() int
        #abstract ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        #AddTypeToBeRemoved(TypeDef, string)
        #AddMethodToBeRemoved(MethodDef, string)
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
```

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108]()

The `DeobfuscatorBase` class:
- Provides common functionality for all deobfuscators
- Manages types, methods, and fields that need to be removed
- Handles string decryption through the `staticStringInliner`
- Implements cleanup operations in `DeobfuscateEnd()`
- Provides helper methods for deobfuscator implementations

Each specific deobfuscator (like Confuser, .NET Reactor, etc.) extends `DeobfuscatorBase` and implements obfuscator-specific detection and deobfuscation logic.

### AssemblyModule

The `AssemblyModule` class wraps dnlib's `ModuleDefMD` and provides methods for loading and saving .NET modules.

```mermaid
classDiagram
    class AssemblyModule {
        -string filename
        -ModuleDefMD module
        -ModuleContext moduleContext
        +Load() ModuleDefMD
        +Load(byte[]) ModuleDefMD
        +Save(string, MetadataFlags, IModuleWriterListener)
        +Reload(byte[], DumpedMethodsRestorer, IStringDecrypter) ModuleDefMD
    }
    
    class IModuleWriterListener {
        <<interface>>
        +OnWriterEvent(ModuleWriterBase, ModuleWriterEvent)
    }
```

Sources: [de4dot.code/AssemblyModule.cs:28-89]()

The `AssemblyModule` class:
- Loads modules from disk or from memory
- Saves deobfuscated modules
- Handles reloading modules after encryption is removed
- Manages metadata preservation during the save process

### Deobfuscator Context

The `DeobfuscatorContext` class provides a shared context between deobfuscators when processing multiple files.

```mermaid
classDiagram
    class IDeobfuscatorContext {
        <<interface>>
        +Clear()
        +SetData(string, object)
        +GetData(string)
        +ClearData(string)
        +ResolveType(ITypeDefOrRef) TypeDef
        +ResolveMethod(IMethod) MethodDef
        +ResolveField(IField) FieldDef
    }
    
    class DeobfuscatorContext {
        -Dictionary~string, object~ dataDict
        +Clear()
        +SetData(string, object)
        +GetData(string) object
        +ClearData(string)
        +ResolveType(ITypeDefOrRef) TypeDef
        +ResolveMethod(IMethod) MethodDef
        +ResolveField(IField) FieldDef
    }
    
    IDeobfuscatorContext <|.. DeobfuscatorContext
```

Sources: [de4dot.code/DeobfuscatorContext.cs:27-100](), [de4dot.code/IDeobfuscatorContext.cs:23-32]()

The `DeobfuscatorContext` class:
- Stores and retrieves shared data between deobfuscators
- Provides methods to resolve types, methods, and fields
- Helps deobfuscators coordinate when multiple assemblies are processed together

## Deobfuscation Pipeline

The deobfuscation process in de4dot follows a well-defined pipeline from file loading to saving the deobfuscated result.

```mermaid
flowchart TD
    Start([Start]) --> LoadFile["Load File"]
    LoadFile --> DetectObf["Detect Obfuscator"]
    DetectObf --> GetDecrypted{"Need Module\nDecryption?"}
    GetDecrypted -->|Yes| DecryptModule["Decrypt Module"]
    GetDecrypted -->|No| DeobBegin["DeobfuscateBegin()"]
    DecryptModule --> ReloadModule["Reload Module"]
    ReloadModule --> DeobBegin
    DeobBegin --> DeobMethods["Deobfuscate Methods"]
    DeobMethods --> DeobStrings["Decrypt Strings"]
    DeobStrings --> FixProxies["Fix Proxy Calls"]
    FixProxies --> RestoreCF["Restore Control Flow"]
    RestoreCF --> DeobEnd["DeobfuscateEnd()"]
    DeobEnd --> RenameSymbols["Rename Symbols\n(if enabled)"]
    RenameSymbols --> SaveFile["Save File"]
    SaveFile --> End([End])
```

Sources: [de4dot.code/ObfuscatedFile.cs:358-374](), [de4dot.cui/FilesDeobfuscator.cs:359-376]()

The deobfuscation pipeline consists of these key steps:

1. **File Loading**: The assembly is loaded using `AssemblyModule.Load()`
2. **Obfuscator Detection**: Deobfuscators analyze the assembly to determine which one should be used
3. **Module Decryption**: If the module is encrypted, it is decrypted and reloaded
4. **Deobfuscation Begin**: Initial deobfuscation setup is performed
5. **Method Deobfuscation**: Each method is deobfuscated
   - String decryption
   - Control flow restoration
   - Proxy call fixing
6. **Deobfuscation End**: Final cleanup and type/method removal
7. **Symbol Renaming**: Identifiers are renamed to be more readable (if enabled)
8. **File Saving**: The deobfuscated assembly is written to disk

### Obfuscator Detection

De4dot uses a detection system to identify which obfuscator was used on an assembly.

```mermaid
sequenceDiagram
    participant OF as ObfuscatedFile
    participant Deobs as Deobfuscators
    participant DContext as DeobfuscatorContext
    
    OF->>OF: Load()
    OF->>Deobs: Initialize each deobfuscator
    loop For each deobfuscator
        OF->>Deobs: Detect()
        Deobs->>Deobs: ScanForObfuscator()
        Deobs->>OF: Return detection score
    end
    OF->>OF: Select highest scoring deobfuscator
    OF->>DContext: Set selected deobfuscator
```

Sources: [de4dot.code/ObfuscatedFile.cs:226-291]()

Detection works by:
1. Initializing each deobfuscator with the module
2. Calling `Detect()` on each deobfuscator, which returns a score
3. Selecting the deobfuscator with the highest score
4. If the user specified a forced obfuscator type, that one is used instead

### Method Deobfuscation

Method deobfuscation is a central part of the process, dealing with control flow obfuscation and string decryption.

```mermaid
flowchart TD
    Start([Start]) --> CreateBlocks["Create Blocks from Method"]
    CreateBlocks --> DeobMethodBegin["deob.DeobfuscateMethodBegin()"]
    DeobMethodBegin --> CFDeob{"Control Flow\nDeobfuscation?"}
    CFDeob -->|Yes| RestoreCF["Restore Control Flow"]
    CFDeob -->|No| SkipCF["Skip CF Deobfuscation"]
    RestoreCF --> DeobOther["deob.DeobfuscateOther()"]
    SkipCF --> DeobOther
    DeobOther --> DecryptStr["Decrypt Strings"]
    DecryptStr --> DeobMethodEnd["deob.DeobfuscateMethodEnd()"]
    DeobMethodEnd --> RestoreBody["Restore Method Body"]
    RestoreBody --> End([End])
```

Sources: [de4dot.code/ObfuscatedFile.cs:592-632]()

The method deobfuscation process:
1. Converts the method's IL code into blocks for analysis
2. Allows the deobfuscator to perform initial operations
3. Performs control flow deobfuscation (if enabled)
4. Decrypts strings using either static or dynamic decryption
5. Allows the deobfuscator to perform final operations
6. Restores the deobfuscated code back to the method

## Assembly Resolution

Assembly resolution is a crucial part of the deobfuscation process, handled by the `TheAssemblyResolver` class.

```mermaid
classDiagram
    class TheAssemblyResolver {
        +static Instance: TheAssemblyResolver
        -List~string~ PostSearchPaths
        +AddSearchDirectory(string)
        +AddModule(ModuleDefMD)
        +RemoveModule(ModuleDefMD)
        +ClearAll()
        -AddOtherSearchPaths(IList~string~)
    }
    
    class AssemblyResolver {
        <<base class>>
        +Resolve(IAssembly) AssemblyDef
        +ResolveThrow(IAssembly) AssemblyDef
        +AddToCache(AssemblyDef)
        +Remove(AssemblyDef)
    }
    
    AssemblyResolver <|-- TheAssemblyResolver
```

Sources: [de4dot.code/AssemblyResolver.cs:27-193]()

The `TheAssemblyResolver` class:
- Resolves assembly references during deobfuscation
- Maintains a cache of loaded assemblies
- Searches multiple locations for dependencies
- Automatically adds standard .NET framework paths

Assembly resolution is important because:
1. Deobfuscators often need to analyze referenced assemblies
2. String decryption may require access to dependent assemblies
3. Proper type resolution may depend on referenced assemblies

## FilesDeobfuscator

The `FilesDeobfuscator` class orchestrates the deobfuscation of multiple files.

```mermaid
classDiagram
    class FilesDeobfuscator {
        -Options options
        -IDeobfuscatorContext deobfuscatorContext
        -IList~IObfuscatedFile~ files
        +DoIt()
        -DeobfuscateAll()
        -DeobfuscateOneAtATime()
        -LoadAllFiles()
        -CreateDeobfuscators()
        -Rename(IEnumerable~IObfuscatedFile~)
    }
    
    class Options {
        +ModuleContext ModuleContext
        +IList~IDeobfuscatorInfo~ DeobfuscatorInfos
        +IList~IObfuscatedFile~ Files
        +IList~SearchDir~ SearchDirs
        +MetadataFlags MetadataFlags
        +bool DetectObfuscators
        +RenamerFlags RenamerFlags
        +bool RenameSymbols
        +bool ControlFlowDeobfuscation
        +bool KeepObfuscatorTypes
    }
    
    FilesDeobfuscator o-- Options
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:31-392]()

The `FilesDeobfuscator` class:
- Loads all files to be deobfuscated
- Creates deobfuscator instances
- Manages the deobfuscation process for each file
- Coordinates symbol renaming across multiple files
- Saves all deobfuscated files

## Post-Processing

After the core deobfuscation, additional post-processing steps enhance the readability of the deobfuscated code.

### Symbol Renaming

The symbol renaming process restores meaningful names to obfuscated identifiers.

```mermaid
flowchart TD
    Start([Start]) --> RenSymbols{"RenameSymbols\nEnabled?"}
    RenSymbols -->|No| End([End])
    RenSymbols -->|Yes| CreateRenamer["Create Renamer"]
    CreateRenamer --> FindTypes["Find All Types"]
    FindTypes --> MergeState["Merge State from\nAll Files"]
    MergeState --> PrepPhase["Preparation Phase"]
    PrepPhase --> AnalysisPhase["Analysis Phase"]
    AnalysisPhase --> RenamePhase["Rename Phase"]
    RenamePhase --> End
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:386-391]()

The renaming system:
- Analyzes relationships between types, methods, and other members
- Generates new, meaningful names for obfuscated identifiers
- Respects naming patterns and conventions
- Preserves names that are already valid and readable

### Types Restoration

The `TypesRestorer` class improves the readability of the code by restoring proper type information.

```mermaid
classDiagram
    class TypesRestorerBase {
        #ModuleDef module
        -List~MethodDef~ allMethods
        -Dictionary~Field, TypeInfo~ fieldWrites
        +Deobfuscate()
        -DeobfuscateLoop()
        -DeobfuscateFields()
        -DeobfuscateMethods()
        -RestoreFieldTypes()
        -RestoreMethodTypes()
        #abstract IsUnknownType(object)
    }
    
    class TypesRestorer {
        +Deobfuscate()
        #IsValidType(IGenericParameterProvider, TypeSig)
        #IsUnknownType(object)
    }
    
    TypesRestorerBase <|-- TypesRestorer
```

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:30-645]()

The types restoration process:
- Identifies fields, parameters, and methods with generic `Object` types
- Analyzes how these types are used in the code
- Determines more specific types based on usage patterns
- Restores the proper type information in the deobfuscated code

## Component Interactions

The following diagram illustrates how the major components interact during the deobfuscation process:

```mermaid
sequenceDiagram
    participant CLI as Program (CLI)
    participant FD as FilesDeobfuscator
    participant OF as ObfuscatedFile
    participant Deob as IDeobfuscator
    participant AM as AssemblyModule
    participant AR as TheAssemblyResolver
    
    CLI->>FD: DoIt()
    FD->>FD: LoadAllFiles()
    loop For each file
        FD->>OF: Load(deobfuscators)
        OF->>AM: Load()
        AM->>AR: AddModule(module)
        OF->>OF: DetectObfuscator(deobfuscators)
        OF->>Deob: Initialize(module)
        OF->>Deob: Detect()
    end
    
    FD->>FD: DeobfuscateAll()
    loop For each file
        FD->>OF: DeobfuscateBegin()
        OF->>Deob: DeobfuscateBegin()
        
        FD->>OF: Deobfuscate()
        OF->>Deob: GetDecryptedModule()
        alt Module needs decryption
            OF->>AM: Reload(decryptedData)
            OF->>Deob: ModuleReloaded(module)
        end
        
        OF->>OF: DeobfuscateMethods()
        loop For each method
            OF->>Deob: DeobfuscateMethodBegin()
            OF->>Deob: DeobfuscateStrings()
            OF->>Deob: DeobfuscateMethodEnd()
        end
        
        FD->>OF: DeobfuscateEnd()
        OF->>Deob: DeobfuscateEnd()
    end
    
    alt RenameSymbols enabled
        FD->>FD: Rename(files)
    end
    
    FD->>FD: SaveAllFiles()
    loop For each file
        FD->>OF: Save()
        OF->>AM: Save(newFilename, metadataFlags)
    end
```

Sources: [de4dot.cui/Program.cs:98-153](), [de4dot.cui/FilesDeobfuscator.cs:82-391](), [de4dot.code/ObfuscatedFile.cs:129-771]()

This sequence diagram shows:
1. The command-line interface initiating the deobfuscation process
2. The loading and detection of obfuscated files
3. The main deobfuscation process for each file
4. The renaming and saving operations

## Summary

The core architecture of de4dot provides a flexible framework for deobfuscating .NET assemblies. Key aspects include:

1. **Modularity**: Each component has a well-defined responsibility
2. **Extensibility**: New deobfuscators can be added by implementing the `IDeobfuscator` interface
3. **Pipeline Processing**: The deobfuscation process follows a clear sequence of operations
4. **Context Sharing**: The `DeobfuscatorContext` allows sharing information between deobfuscators

This architecture enables de4dot to handle a wide range of obfuscation techniques and tools, making it an effective solution for recovering readable code from obfuscated .NET assemblies.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyResolver.cs](de4dot.code/AssemblyResolver.cs)
- [de4dot.code/DeobfuscatorContext.cs](de4dot.code/DeobfuscatorContext.cs)
- [de4dot.code/IDeobfuscatorContext.cs](de4dot.code/IDeobfuscatorContext.cs)
- [de4dot.code/Logger.cs](de4dot.code/Logger.cs)
- [de4dot.code/Option.cs](de4dot.code/Option.cs)
- [de4dot.code/deobfuscators/Operations.cs](de4dot.code/deobfuscators/Operations.cs)
- [de4dot.cui/CommandLineParser.cs](de4dot.cui/CommandLineParser.cs)
- [de4dot.cui/FilesDeobfuscator.cs](de4dot.cui/FilesDeobfuscator.cs)

</details>



The de4dot command-line interface (CLI) provides a flexible and powerful way to interact with the deobfuscation engine. This document details the CLI architecture, command-line arguments parsing, and startup flow of de4dot. For information about the actual deobfuscation process, see [Deobfuscation Pipeline](#2.2).

## Overview

The de4dot CLI is responsible for:
1. Parsing command-line arguments
2. Configuring the deobfuscation process based on user options
3. Initiating file processing and deobfuscation
4. Providing feedback to the user

## Command-Line Processing Flow

```mermaid
flowchart TD
    Start["Program Start"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> NoArgs{"No Arguments?"}
    NoArgs -->|Yes| ShowUsage["Display Usage Information"]
    NoArgs -->|No| ProcessArgs["Process Arguments"]
    
    ProcessArgs --> FileOptions["Process File Options"]
    ProcessArgs --> DeobOptions["Process Deobfuscator Options"]
    ProcessArgs --> MiscOptions["Process Miscellaneous Options"]
    
    FileOptions --> ConfigureFiles["Configure Files for Deobfuscation"]
    DeobOptions --> ConfigureDeob["Configure Deobfuscators"]
    MiscOptions --> ConfigureMisc["Configure General Settings"]
    
    ConfigureFiles --> StartDeob["Start Deobfuscation Process"]
    ConfigureDeob --> StartDeob
    ConfigureMisc --> StartDeob
    
    StartDeob --> DetectObf{"Detect Only?"}
    DetectObf -->|Yes| DetectObfuscators["Detect Obfuscators and Exit"]
    DetectObf -->|No| OneFile{"One File at a Time?"}
    
    OneFile -->|Yes| DeobOneFile["Deobfuscate One File at a Time"]
    OneFile -->|No| DeobAllFiles["Deobfuscate All Files Together"]
```

Sources: [de4dot.cui/CommandLineParser.cs:304-335](), [de4dot.cui/FilesDeobfuscator.cs:82-89]()

## Core CLI Components

```mermaid
classDiagram
    class CommandLineParser {
        -optionsDict: Dictionary<string, Option>
        -files: List<IObfuscatedFile>
        -filesOptions: FilesDeobfuscator.Options
        +Parse(string[] args)
        -AddAllOptions()
        -AddFile()
        -AddSearchDir()
        -Usage()
    }
    
    class FilesDeobfuscator {
        -options: Options
        -deobfuscatorContext: IDeobfuscatorContext
        +DoIt()
        -DetectObfuscators()
        -DeobfuscateOneAtATime()
        -DeobfuscateAll()
    }
    
    class Option {
        <<abstract>>
        +ShortName: string
        +LongName: string
        +Description: string
        +NeedArgument: bool
        +Set(string val, out string error): bool
    }
    
    class NoArgOption {
        -action: Action
        +Set(string val, out string error): bool
    }
    
    class OneArgOption {
        -action: Action<string>
        +Set(string val, out string error): bool
    }
    
    CommandLineParser --> FilesDeobfuscator: Configures
    CommandLineParser --> Option: Uses
    Option <|-- NoArgOption
    Option <|-- OneArgOption
```

Sources: [de4dot.cui/CommandLineParser.cs:30-436](), [de4dot.cui/FilesDeobfuscator.cs:31-392](), [de4dot.code/Option.cs:24-207]()

## Command-Line Options

The CLI supports various types of options, which can be categorized as follows:

### Option Types

| Type | Description | Example |
|------|-------------|---------|
| File options | Options related to input and output files | `-f file.dll` |
| Deobfuscator options | Options specific to different deobfuscators | `-p confuser` |
| Rename options | Control how symbols are renamed | `--dont-rename` |
| String decryption options | Configure string decryption | `--strtyp delegate` |
| Search options | Options for recursive file searching | `-r directory` |
| Miscellaneous options | Other general options | `-v` for verbose output |

Sources: [de4dot.cui/CommandLineParser.cs:73-435]()

### Option Processing Mechanism

```mermaid
flowchart LR
    subgraph "Command Line Arguments"
        shortArg["-Short Args"]
        longArg["--Long Args"]
        values["Values"]
    end
    
    subgraph "Option Handlers"
        noArgOpt["NoArgOption"]
        oneArgOpt["OneArgOption"]
        stringOpt["StringOption"]
        boolOpt["BoolOption"]
        intOpt["IntOption"]
        regexOpt["RegexOption"]
    end
    
    subgraph "Option Dictionary"
        optDict["Dictionary<string, Option>"]
    end
    
    shortArg --> optDict
    longArg --> optDict
    values --> optDict
    
    optDict --> noArgOpt
    optDict --> oneArgOpt
    optDict --> stringOpt
    optDict --> boolOpt
    optDict --> intOpt
    optDict --> regexOpt
    
    noArgOpt --> invokeFn["Invoke Action()"]
    oneArgOpt --> invokeFnArg["Invoke Action(string)"]
    stringOpt --> setString["Set String Value"]
    boolOpt --> setBool["Set Boolean Value"]
    intOpt --> setInt["Set Integer Value"]
    regexOpt --> setRegex["Set Regex Pattern"]
```

Sources: [de4dot.cui/CommandLineParser.cs:304-335](), [de4dot.code/Option.cs:46-207]()

## File Processing Workflow

The core of the CLI's functionality is to set up the file processing pipeline. The CLI determines which mode to use based on user options:

```mermaid
flowchart TD
    Command["Command Line Arguments"] --> Parser["CommandLineParser"]
    Parser --> Options["FilesDeobfuscator.Options"]
    
    Options --> Deobfuscator["FilesDeobfuscator"]
    Deobfuscator --> CheckDetect{"Detect Only?"}
    
    CheckDetect -->|Yes| DetectMode["Load Files & Detect Obfuscators"]
    CheckDetect -->|No| CheckOneFile{"One File at a Time?"}
    
    CheckOneFile -->|Yes| OneFileMode["Process Files Sequentially"]
    CheckOneFile -->|No| AllFilesMode["Process All Files Together"]
    
    OneFileMode --> ForEachFile["For Each File:"]
    ForEachFile --> Deob1["DeobfuscateBegin()"]
    Deob1 --> Deob2["Deobfuscate()"]
    Deob2 --> Deob3["DeobfuscateEnd()"]
    Deob3 --> RenameOne["Rename Symbols"]
    RenameOne --> SaveOne["Save File"]
    SaveOne --> ClearContext["Clear Context & Continue"]
    
    AllFilesMode --> DeobAllBegin["Call DeobfuscateBegin() on All Files"]
    DeobAllBegin --> DeobEach["Call Deobfuscate() on Each File"]
    DeobEach --> DeobAllEnd["Call DeobfuscateEnd() on All Files"]
    DeobAllEnd --> RenameAll["Rename Symbols in All Files"]
    RenameAll --> SaveAll["Save All Files"]
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:82-139](), [de4dot.cui/FilesDeobfuscator.cs:359-391]()

## Command-Line Options Detail

The CLI supports a wide range of options. Here's a detailed breakdown of the most important ones:

### File Options

| Option | Description |
|--------|-------------|
| `-f FILE` | Specifies a .NET file to deobfuscate |
| `-o FILE` | Specifies the output file name |
| `-p TYPE` | Forces a specific obfuscator type |

### Recursive Search Options

| Option | Description |
|--------|-------------|
| `-r DIR` | Recursively search for .NET files in directory |
| `-ro DIR` | Output base directory for recursively found files |
| `-ru` | Skip recursively found files with unknown obfuscators |

### String Decryption Options

| Option | Description |
|--------|-------------|
| `--strtyp TYPE` | String decrypter type (`none`, `default`, `static`, `delegate`, `emulate`) |
| `--strtok METHOD` | String decrypter method token or method specification |

### Renaming Control Options

| Option | Description |
|--------|-------------|
| `--dont-rename` | Don't rename classes, methods, etc. |
| `--keep-names FLAGS` | Don't rename specific element types (namespaces, types, properties, etc.) |
| `--dont-create-params` | Don't create method params when renaming |

### Other Common Options

| Option | Description |
|--------|-------------|
| `-d` | Detect obfuscators and exit |
| `--one-file` | Deobfuscate one file at a time |
| `-v` | Verbose output |
| `-vv` | Very verbose output |
| `--help` | Show help message |

Sources: [de4dot.cui/CommandLineParser.cs:93-237]()

## Assembly Resolution

The CLI configures the assembly resolver to handle dependencies during deobfuscation. This is crucial for proper deobfuscation of assemblies that reference other libraries.

```mermaid
flowchart TD
    CLI["Command Line Interface"] -->|Configures| Resolver["TheAssemblyResolver"]
    CLI -->|"--asm-path"| AddPath["Add Search Directory"]
    
    Resolver -->|Uses| SearchPaths["Search Paths"]
    AddPath --> SearchPaths
    
    SearchPaths --> SystemPaths["System Paths (.NET Framework, etc.)"]
    SearchPaths --> UserPaths["User-Specified Paths"]
    
    Resolver --> ResolveAssembly["Resolve Assembly References"]
    ResolveAssembly --> LoadModule["Load Module"]
    
    LoadModule --> AddToCache["Add to Resolver Cache"]
    
    Deobfuscator["FilesDeobfuscator"] -->|Uses| Resolver
```

Sources: [de4dot.code/AssemblyResolver.cs:27-193](), [de4dot.cui/CommandLineParser.cs:113-115]()

## Argument Parsing Implementation

The `CommandLineParser` class is responsible for parsing command-line arguments and configuring the deobfuscation process. It processes arguments in sequence, handling both switches (options that start with `-` or `--`) and values.

The parser maintains multiple categories of options:
1. File options - Related to file processing
2. Miscellaneous options - General settings
3. Deobfuscator-specific options - Options for specific deobfuscators

When an argument is encountered, the parser looks it up in its options dictionary and invokes the appropriate action, which typically sets a property in the `FilesDeobfuscator.Options` object.

Sources: [de4dot.cui/CommandLineParser.cs:304-335](), [de4dot.cui/CommandLineParser.cs:75-240]()

## Error Handling and Logging

The CLI provides various levels of logging through the `Logger` class:

| Log Level | Description | CLI Option |
|-----------|-------------|------------|
| Error | Critical errors | (always shown) |
| Warning | Non-critical issues | (always shown) |
| Info | General information | (default) |
| Verbose | Detailed information | `-v` |
| Very Verbose | Maximum detail | `-vv` |

The logger handles formatting and display of messages, with special handling for error and warning messages. It also supports indentation to help organize output during complex operations.

Sources: [de4dot.code/Logger.cs:25-137](), [de4dot.cui/CommandLineParser.cs:226-233]()

## Usage Examples

Here are some common usage patterns for the de4dot command line:

1. Basic deobfuscation:
   ```
   de4dot file.dll
   ```

2. Specifying output file:
   ```
   de4dot file.dll -o clean.dll
   ```

3. Processing multiple files:
   ```
   de4dot file1.dll file2.dll file3.dll
   ```

4. Recursive directory search:
   ```
   de4dot -r c:\obfuscated -ro c:\deobfuscated
   ```

5. Detecting obfuscators without deobfuscating:
   ```
   de4dot -d file.dll
   ```

6. Using a specific string decrypter:
   ```
   de4dot file.dll --strtyp delegate --strtok 06000123
   ```

7. Preserving original names:
   ```
   de4dot file.dll --dont-rename
   ```

Sources: [de4dot.cui/CommandLineParser.cs:392-397]()

---

# Page: Deobfuscation Pipeline

# Deobfuscation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/AssemblyResolver.cs](de4dot.code/AssemblyResolver.cs)
- [de4dot.code/DeobfuscatorContext.cs](de4dot.code/DeobfuscatorContext.cs)
- [de4dot.code/IDeobfuscatorContext.cs](de4dot.code/IDeobfuscatorContext.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/Logger.cs](de4dot.code/Logger.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/de4dot.code.csproj](de4dot.code/de4dot.code.csproj)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs](de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Lzmat.cs](de4dot.code/deobfuscators/MPRESS/Lzmat.cs)
- [de4dot.code/deobfuscators/Operations.cs](de4dot.code/deobfuscators/Operations.cs)
- [de4dot.code/deobfuscators/TypesRestorer.cs](de4dot.code/deobfuscators/TypesRestorer.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.cui/CommandLineParser.cs](de4dot.cui/CommandLineParser.cs)
- [de4dot.cui/FilesDeobfuscator.cs](de4dot.cui/FilesDeobfuscator.cs)
- [de4dot.cui/Program.cs](de4dot.cui/Program.cs)

</details>



This document describes the end-to-end deobfuscation process flow in de4dot, from file loading to saving deobfuscated assemblies. It explains the core pipeline that handles .NET assemblies obfuscated with various protections, detects the obfuscator used, and applies appropriate deobfuscation techniques.

For information about specific obfuscator detection mechanisms, see [Obfuscator Detection](#3.2). For details on assembly resolution during deobfuscation, see [Assembly Resolution](#2.3).

## Overview of the Deobfuscation Pipeline

The deobfuscation pipeline in de4dot consists of several stages that systematically process obfuscated .NET assemblies to restore them to a more readable form. The pipeline handles detection, decryption, string recovery, control flow restoration, and symbol renaming.

```mermaid
flowchart TD
    Start["Start Deobfuscation"] --> LoadFile["Load Obfuscated File"]
    LoadFile --> DetectObfuscator["Detect Obfuscator Type"]
    DetectObfuscator --> ModuleDecrypt["Decrypt Module (if necessary)"]
    ModuleDecrypt --> DeobBegin["DeobfuscateBegin()"]
    DeobBegin --> MethodDeob["Method Deobfuscation"]
    MethodDeob --> StringDeob["String Decryption"]
    StringDeob --> ControlFlow["Control Flow Restoration"]
    ControlFlow --> ProxyFix["Proxy Call Fixing"]
    ProxyFix --> DeobEnd["DeobfuscateEnd()"]
    DeobEnd --> Rename["Symbol Renaming (if enabled)"]
    Rename --> RestoreTypes["Type Restoration"]
    RestoreTypes --> SaveFile["Save Deobfuscated File"]
    SaveFile --> End["End"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:357-432](), [de4dot.cui/FilesDeobfuscator.cs:358-372](), [de4dot.cui/FilesDeobfuscator.cs:374-377]()

## Key Components

The deobfuscation pipeline consists of several core components that work together to process obfuscated assemblies.

```mermaid
classDiagram
    direction TB
    class FilesDeobfuscator {
        +DoIt()
        -DeobfuscateAll()
        -DeobfuscateOneAtATime()
    }
    
    class ObfuscatedFile {
        +Load()
        +Deobfuscate()
        +DeobfuscateBegin()
        +DeobfuscateEnd()
        +Save()
    }
    
    class IDeobfuscator {
        <<interface>>
        +Detect()
        +DeobfuscateBegin()
        +DeobfuscateStrings()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
    }
    
    class DeobfuscatorBase {
        +Detect()
        +DeobfuscateBegin()
        +DeobfuscateStrings()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
    }
    
    class AssemblyModule {
        +Load()
        +Save()
        +Reload()
    }
    
    class BlocksCflowDeobfuscator {
        +Deobfuscate()
    }
    
    class TypesRestorer {
        +Deobfuscate()
    }
    
    FilesDeobfuscator --> "many" ObfuscatedFile : manages
    ObfuscatedFile --> "1" IDeobfuscator : uses
    ObfuscatedFile --> "1" AssemblyModule : uses
    ObfuscatedFile --> "1" BlocksCflowDeobfuscator : uses
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- "SpecificDeobfuscators"
```

Sources: [de4dot.code/ObfuscatedFile.cs:36-44](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-53](), [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/AssemblyModule.cs:28-31]()

## Detailed Deobfuscation Process

### 1. File Loading and Obfuscator Detection

The deobfuscation process begins by loading the obfuscated files and detecting which obfuscator was used.

#### File Loading

```mermaid
flowchart TD
    StartLoad["Start Loading"] --> LoadFile["Load File via AssemblyModule"]
    LoadFile --> NativeCheck{"Is Native File?"}
    NativeCheck -- "Yes" --> UnpackNative["Unpack Native File"]
    NativeCheck -- "No" --> DetectObf["Detect Obfuscator"]
    UnpackNative --> DetectObf
    DetectObf --> InitDeobf["Initialize Deobfuscator"]
    InitDeobf --> OperationsSetup["Setup Deobfuscation Operations"]
    OperationsSetup --> EndLoad["End Loading"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:129-145](), [de4dot.code/ObfuscatedFile.cs:147-161](), [de4dot.code/ObfuscatedFile.cs:163-193]()

#### Obfuscator Detection

The detection process involves trying each available deobfuscator against the loaded assembly and selecting the one with the highest detection confidence.

```mermaid
flowchart TD
    StartDetect["Start Detection"] --> ForceType{"Forced Type\nSpecified?"}
    ForceType -- "Yes" --> UseForced["Use Specified Deobfuscator"]
    ForceType -- "No" --> RunAllDetect["Run All Deobfuscators' Detect()"]
    RunAllDetect --> PickHighest["Select Deobfuscator with\nHighest Confidence Score"]
    UseForced --> EndDetect["End Detection"]
    PickHighest --> EndDetect
```

Sources: [de4dot.code/ObfuscatedFile.cs:226-257](), [de4dot.code/ObfuscatedFile.cs:259-291](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:125-128]()

### 2. Module Decryption

Some obfuscators encrypt the entire module. If needed, the module is decrypted and reloaded.

```mermaid
flowchart TD
    StartDecrypt["Start Module Decryption"] --> CheckNeed{"Encrypted Module?"}
    CheckNeed -- "No" --> EndDecrypt["End Module Decryption"]
    CheckNeed -- "Yes" --> CallDecrypt["Call GetDecryptedModule()"]
    CallDecrypt --> ReloadModule["Reload Decrypted Module"]
    ReloadModule --> ReinitDeob["Reinitialize Deobfuscator"]
    ReinitDeob --> EndDecrypt
```

Sources: [de4dot.code/ObfuscatedFile.cs:362-385](), [de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs:173-221](), [de4dot.code/AssemblyModule.cs:75-86]()

### 3. Method Deobfuscation

The core deobfuscation process works on a method-by-method basis, applying various transformations.

```mermaid
flowchart TD
    StartMethodDeob["Start Method Deobfuscation"] --> GetAllMethods["Get All Methods"]
    GetAllMethods --> LoopMethods["For Each Method"]
    LoopMethods --> CreateBlocks["Create Blocks from Method"]
    CreateBlocks --> MethodBegin["Call DeobfuscateMethodBegin()"]
    MethodBegin --> ControlFlow{"Control Flow\nDeobfuscation\nEnabled?"}
    ControlFlow -- "Yes" --> RunCFDeob["Run Control Flow Deobfuscation"]
    ControlFlow -- "No" --> OtherDeob["Call DeobfuscateOther()"]
    RunCFDeob --> OtherDeob
    OtherDeob --> StringDeob["Decrypt Strings"]
    StringDeob --> MethodEnd["Call DeobfuscateMethodEnd()"]
    MethodEnd --> RestoreBody["Restore Method Body"]
    RestoreBody --> FixAttributes["Fix Method Attributes"]
    FixAttributes --> LoopMethods
    LoopMethods -- "All Methods Done" --> EndMethodDeob["End Method Deobfuscation"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:527-633](), [de4dot.code/ObfuscatedFile.cs:635-654](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:140-143]()

### 4. String Decryption

String decryption is a critical part of the deobfuscation process, as most obfuscators encrypt string literals.

| String Decrypter Type | Description | Implementation |
|-------|-------------|--------------|
| None | No string decryption applied | Skip decryption |
| Static | Static analysis to decrypt strings | `DeobfuscateStrings()` in deobfuscator |
| Delegate | Use a delegate to call the real string decrypter | Dynamic decryption via assembly loading |
| Emulate | Call real string decrypter with emulation | Dynamic decryption with instruction emulation |

Sources: [de4dot.code/ObfuscatedFile.cs:637-653](), [de4dot.code/deobfuscators/IDeobfuscator.cs:34-40](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:141]()

### 5. Post-Processing

After deobfuscating methods, several post-processing steps are applied.

```mermaid
flowchart TD
    StartPost["Start Post-Processing"] --> DeobEnd["Call DeobfuscateEnd()"]
    DeobEnd --> RenameSymbols{"Symbol Renaming\nEnabled?"}
    RenameSymbols -- "Yes" --> RunRenamer["Run Symbol Renamer"]
    RenameSymbols -- "No" --> RestoreTypes["Restore Types"]
    RunRenamer --> RestoreTypes
    RestoreTypes --> SaveFile["Save Deobfuscated File"]
    SaveFile --> EndPost["End Post-Processing"]
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:358-377](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:144-168](), [de4dot.code/deobfuscators/TypesRestorer.cs:102-129]()

#### Type Restoration

Type restoration is a specialized post-processing step that corrects types that were obfuscated to generic `System.Object`.

```mermaid
flowchart TD
    StartTypeRest["Start Type Restoration"] --> AddAllMethods["Add All Methods"]
    AddAllMethods --> AddAllFields["Add All Fields"]
    AddAllFields --> DeobLoop["Run Deobfuscation Loop"]
    DeobLoop --> RestoreFields["Restore Field Types"]
    RestoreFields --> RestoreMethods["Restore Method Types"]
    RestoreMethods --> EndTypeRest["End Type Restoration"]
```

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:119-129](), [de4dot.code/deobfuscators/TypesRestorer.cs:160-201]()

## Saving the Deobfuscated Assembly

The final step in the pipeline is saving the deobfuscated assembly to disk.

```mermaid
flowchart TD
    StartSave["Start Saving"] --> GetMetadata["Get Metadata Flags"]
    GetMetadata --> CheckILOnly{"Is IL Only?"}
    CheckILOnly -- "Yes" --> UseModuleWriter["Use ModuleWriter"]
    CheckILOnly -- "No" --> UseNativeWriter["Use NativeModuleWriter"]
    UseModuleWriter --> WriteFile["Write to Disk"]
    UseNativeWriter --> WriteFile
    WriteFile --> EndSave["End Saving"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:307-313](), [de4dot.code/AssemblyModule.cs:56-73]()

## Integration with Command-Line Interface

The deobfuscation pipeline is typically initiated from the command-line interface, which parses options and creates the necessary objects.

```mermaid
flowchart TD
    StartCLI["Start Command Line"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> LoadOptions["Load Deobfuscation Options"]
    LoadOptions --> CreateFD["Create FilesDeobfuscator"]
    CreateFD --> DoIt["Call DoIt()"]
    DoIt --> CheckMode{"Detection Only?"}
    CheckMode -- "Yes" --> DetectOnly["Detect Obfuscators Only"]
    CheckMode -- "No" --> CheckOneFile{"One File at a Time?"}
    CheckOneFile -- "Yes" --> DeobOne["Deobfuscate One at a Time"]
    CheckOneFile -- "No" --> DeobAll["Deobfuscate All Files"]
    DetectOnly --> EndCLI["End Command Line"]
    DeobOne --> EndCLI
    DeobAll --> EndCLI
```

Sources: [de4dot.cui/Program.cs:98-153](), [de4dot.cui/FilesDeobfuscator.cs:82-88]()

## Pipeline Configuration Options

The deobfuscation pipeline can be configured with various options that affect how deobfuscation is performed.

| Option | Description | Impact on Pipeline |
|--------|-------------|-------------------|
| DetectObfuscators | Only detect obfuscators, don't deobfuscate | Skip deobfuscation steps |
| ControlFlowDeobfuscation | Enable/disable control flow deobfuscation | Skip control flow deobfuscation if disabled |
| StringDecrypterType | Type of string decrypter to use | Changes string decryption approach |
| RenameSymbols | Enable/disable symbol renaming | Skip renaming step if disabled |
| KeepObfuscatorTypes | Keep obfuscator-related types | Affects type removal in DeobfuscateEnd() |
| MetadataFlags | Flags for metadata preservation | Affects assembly saving process |

Sources: [de4dot.cui/FilesDeobfuscator.cs:35-72](), [de4dot.code/ObfuscatedFile.cs:79-95](), [de4dot.cui/CommandLineParser.cs:73-169]()

## Error Handling and Recovery

The deobfuscation pipeline includes error handling mechanisms to manage failures during deobfuscation.

```mermaid
flowchart TD
    StartErr["Start Deobfuscation"] --> TryDeob["Try Deobfuscate Method"]
    TryDeob --> CheckError{"Error Occurred?"}
    CheckError -- "Yes" --> CheckBody{"Can Load\nMethod Body?"}
    CheckError -- "No" --> Continue["Continue with Next Method"]
    CheckBody -- "No" --> CreateEmpty["Create Empty Method Body"]
    CheckBody -- "Yes" --> LogError["Log Error"]
    CreateEmpty --> Continue
    LogError --> Continue
    Continue --> EndErr["End Deobfuscation"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:552-566](), [de4dot.code/ObfuscatedFile.cs:577-585]()

## End-to-End Pipeline Execution

Putting it all together, the complete deobfuscation pipeline is a sequence of operations that transform an obfuscated assembly into a more readable form.

```mermaid
sequenceDiagram
    participant CLI as CommandLine
    participant FD as FilesDeobfuscator
    participant OF as ObfuscatedFile
    participant AM as AssemblyModule
    participant Deob as IDeobfuscator
    participant CFDeob as CflowDeobfuscator
    participant TR as TypesRestorer
    
    CLI->>FD: DoIt()
    FD->>OF: Load(deobfuscators)
    OF->>AM: Load()
    OF->>Deob: Initialize(module)
    OF->>Deob: Detect()
    
    FD->>OF: DeobfuscateBegin()
    OF->>Deob: DeobfuscateBegin()
    
    FD->>OF: Deobfuscate()
    loop For each decryption iteration
        OF->>Deob: GetDecryptedModule()
        alt Module needs decryption
            OF->>AM: Reload(decryptedData)
            OF->>Deob: ModuleReloaded(module)
        end
    end
    
    OF->>Deob: DeobfuscateBegin()
    
    loop For each method
        OF->>OF: Deobfuscate(method)
        OF->>Deob: DeobfuscateMethodBegin()
        OF->>CFDeob: Deobfuscate()
        OF->>Deob: DeobfuscateOther()
        OF->>OF: DeobfuscateStrings()
        OF->>Deob: DeobfuscateMethodEnd()
    end
    
    OF->>Deob: DeobfuscateEnd()
    
    FD->>OF: DeobfuscateEnd()
    FD->>TR: Deobfuscate()
    FD->>OF: Save()
    OF->>AM: Save(newFilename, metadata, listener)
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:358-372](), [de4dot.code/ObfuscatedFile.cs:357-386](), [de4dot.code/ObfuscatedFile.cs:527-633]()

## Conclusion

The deobfuscation pipeline in de4dot is a sophisticated system that analyzes obfuscated .NET assemblies, detects the obfuscation techniques used, and applies appropriate deobfuscation strategies. The pipeline is modular and extensible, allowing it to handle a wide range of obfuscation tools through a common interface while applying specialized techniques for specific obfuscators.

The success of deobfuscation depends on the specific obfuscator used and the complexity of the obfuscation techniques applied. While the pipeline can handle many common obfuscation tools, some advanced protection mechanisms may require manual analysis in addition to automated deobfuscation.

---

# Page: Assembly Resolution

# Assembly Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/AssemblyResolver.cs](de4dot.code/AssemblyResolver.cs)
- [de4dot.code/DeobfuscatorContext.cs](de4dot.code/DeobfuscatorContext.cs)
- [de4dot.code/IDeobfuscatorContext.cs](de4dot.code/IDeobfuscatorContext.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/Logger.cs](de4dot.code/Logger.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/Operations.cs](de4dot.code/deobfuscators/Operations.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.cui/CommandLineParser.cs](de4dot.cui/CommandLineParser.cs)
- [de4dot.cui/FilesDeobfuscator.cs](de4dot.cui/FilesDeobfuscator.cs)

</details>



## Overview

Assembly resolution is a critical subsystem within de4dot that locates and loads .NET assembly dependencies during the deobfuscation process. This system ensures that obfuscated assemblies can correctly reference their dependencies, enabling proper analysis and transformation of the code. This document explains how assembly resolution works in de4dot, focusing on the key components and processes involved.

For information about the overall deobfuscation pipeline, see [Deobfuscation Pipeline](#2.2).

Sources: [de4dot.code/AssemblyResolver.cs:26-194]()

## Architecture

The assembly resolution system is built around a central resolver class that maintains a registry of known assemblies and search paths. When an assembly reference needs to be resolved, the system searches through these paths to locate the required dependency.

```mermaid
classDiagram
    class TheAssemblyResolver {
        +static Instance
        +AddSearchDirectory(string)
        +AddModule(ModuleDef)
        +RemoveModule(ModuleDef)
        +ClearAll()
        -AddOtherSearchPaths(IList~string~)
    }
    
    class AssemblyModule {
        -string filename
        -ModuleDefMD module
        -ModuleContext moduleContext
        +Load() ModuleDefMD
        +Load(byte[]) ModuleDefMD
        +Save(string, MetadataFlags, IModuleWriterListener)
        +Reload(byte[], DumpedMethodsRestorer, IStringDecrypter) ModuleDefMD
        -SetModule(ModuleDefMD) ModuleDefMD
    }
    
    class ObfuscatedFile {
        -AssemblyModule assemblyModule
        +Load(IList~IDeobfuscator~)
        -LoadModule(IEnumerable~IDeobfuscator~)
    }
    
    class FilesDeobfuscator {
        -static RemoveModule(ModuleDef)
        -LoadAllFiles()
    }
    
    TheAssemblyResolver --|> "extends" AssemblyResolver
    ObfuscatedFile --> TheAssemblyResolver : "uses"
    ObfuscatedFile --> AssemblyModule : "contains"
    AssemblyModule --> TheAssemblyResolver : "registers modules with"
    FilesDeobfuscator --> TheAssemblyResolver : "uses for resolution"
```

The central component is `TheAssemblyResolver`, a singleton class that extends the `AssemblyResolver` class from dnlib. This resolver maintains a registry of loaded modules and search paths used to locate assembly dependencies.

Sources: [de4dot.code/AssemblyResolver.cs:27-192](), [de4dot.code/AssemblyModule.cs:28-89](), [de4dot.code/ObfuscatedFile.cs:36-128]()

## The AssemblyResolver Class

`TheAssemblyResolver` is implemented as a singleton that's accessible via the `Instance` property. This ensures that there's a single, global assembly resolver used throughout the application.

```mermaid
flowchart TD
    A["ModuleDefMD needs to resolve\nreference to assembly X"] --> B["TheAssemblyResolver.Instance\nattempts to resolve"]
    B --> C{"Is assembly\nin cache?"}
    C -->|"Yes"| D["Return cached\nassembly"]
    C -->|"No"| E["Search in\ndirectories"]
    E --> F{"Assembly found?"}
    F -->|"Yes"| G["Load assembly\ninto cache"]
    G --> H["Return resolved\nassembly"]
    F -->|"No"| I["Resolution fails"]
```

Key features of `TheAssemblyResolver`:

1. **Singleton Instance**: Accessible via `TheAssemblyResolver.Instance`
2. **Search Directories**: Maintains a list of directories to search for assemblies
3. **Module Registry**: Tracks loaded modules to facilitate resolution
4. **Extensive Framework Path Detection**: Automatically adds common .NET Framework and related paths to its search directories

Sources: [de4dot.code/AssemblyResolver.cs:27-58](), [de4dot.code/AssemblyResolver.cs:55-192]()

## Assembly Resolution Process

The assembly resolution process follows these steps:

1. When a reference to an external assembly is encountered, the resolver is called
2. The resolver first checks if the assembly is already loaded in its cache
3. If not found in cache, the resolver searches through its configured directories
4. If found, the assembly is loaded, added to the cache, and returned
5. If not found, the resolution may fail, which can impact deobfuscation

### Search Path Configuration

The resolver includes a comprehensive set of predefined search paths covering:

- Standard .NET Framework directories for different versions
- Silverlight SDK directories
- XNA Game Studio directories
- Visual Studio assembly directories
- Windows Phone SDK directories
- SQL Server SDK directories
- Other Microsoft SDK and reference assembly directories

Additionally, the resolver dynamically adds:
- The directory containing the input file being processed
- The directory where the output file will be written
- Any user-specified search directories

This comprehensive search strategy ensures that most common dependencies can be resolved automatically.

Sources: [de4dot.code/AssemblyResolver.cs:55-192]()

## Integration with Module Loading

The assembly resolution system is tightly integrated with the module loading process in de4dot.

```mermaid
sequenceDiagram
    participant OF as ObfuscatedFile
    participant AM as AssemblyModule
    participant AR as TheAssemblyResolver
    
    OF->>AM: Load()
    AM->>AM: ModuleDefMD.Load(filename)
    AM->>AR: AddModule(module)
    AM->>AM: EnableTypeDefFindCache = true
    AM->>AM: Set module.Location
    AM-->>OF: Return loaded module
    
    OF->>AR: AddSearchDirectory(inputDir)
    OF->>AR: AddSearchDirectory(outputDir)
    
    Note over OF,AR: During deobfuscation
    
    OF->>OF: Deobfuscate processes
    
    Note over OF,AR: Assembly references are\nresolved automatically\nvia TheAssemblyResolver
```

The integration works as follows:

1. When a module is loaded via `AssemblyModule.Load()`, it's automatically registered with `TheAssemblyResolver`
2. The `ObfuscatedFile` class adds relevant search directories to the resolver
3. During deobfuscation, when code refers to external types or methods, the resolver locates the required assemblies
4. When a module is no longer needed, it can be explicitly removed from the resolver

This integration ensures that all modules can correctly reference their dependencies during the deobfuscation process.

Sources: [de4dot.code/AssemblyModule.cs:38-53](), [de4dot.code/ObfuscatedFile.cs:129-145]()

## Usage in the Deobfuscation Pipeline

The assembly resolver plays a crucial role in the deobfuscation process:

| Stage | Assembly Resolver Role |
|-------|------------------------|
| Module Loading | Registers loaded modules and configures search paths |
| Obfuscator Detection | Resolves references needed for detection algorithms |
| String Decryption | Resolves dependencies for string decryption logic |
| Control Flow Deobfuscation | Ensures all needed types are available |
| Resource Decryption | Resolves references to resource handling types |
| Post-Processing | Maintains correct references during renaming |

During one-by-one deobfuscation (using the `--one-file` option), the resolver cache is cleared between files to prevent interference between deobfuscation operations.

Sources: [de4dot.cui/FilesDeobfuscator.cs:82-124](), [de4dot.code/ObfuscatedFile.cs:129-145]()

## AssemblyModule Class

The `AssemblyModule` class handles the mechanics of loading, reloading, and saving modules, working in conjunction with the assembly resolver.

Key methods include:

- `Load()`: Loads a module from a file and registers it with the resolver
- `Load(byte[])`: Loads a module from a byte array and registers it
- `Reload()`: Reloads a module after modification (often used after decryption)
- `SetModule()`: Sets up a module by registering it with the resolver and configuring it
- `Save()`: Saves a transformed module to disk

This class forms the bridge between file operations and the runtime module representation used during deobfuscation.

Sources: [de4dot.code/AssemblyModule.cs:28-89]()

## Handling Assembly Resolution Failures

When an assembly cannot be resolved, it may impact the deobfuscation process. De4dot handles these situations in several ways:

1. **Logging**: Missing dependencies may be logged as warnings
2. **Partial Deobfuscation**: The process continues, potentially with reduced effectiveness
3. **User Intervention**: Users can add missing assembly references using command-line options

Users can add additional search directories using:
- The `--asm-path` command-line option
- Environment variables that influence default search paths

Sources: [de4dot.cui/CommandLineParser.cs:113-115]()

## Conclusion

The assembly resolution system in de4dot is a fundamental component that enables proper analysis and transformation of obfuscated .NET assemblies. By maintaining a centralized resolver with comprehensive search capabilities, de4dot can handle complex dependency scenarios and ensure that all references are correctly resolved during the deobfuscation process.

Understanding this system is essential for both users (who may need to provide missing dependencies) and developers extending the functionality of de4dot.

---

# Page: Deobfuscation Framework

# Deobfuscation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs](de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs)
- [de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs](de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs)
- [de4dot.code/deobfuscators/CodeVeil/MainType.cs](de4dot.code/deobfuscators/CodeVeil/MainType.cs)
- [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs](de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs)
- [de4dot.code/deobfuscators/DeobUtils.cs](de4dot.code/deobfuscators/DeobUtils.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)

</details>



The Deobfuscation Framework is the core architectural component of de4dot that enables the detection and removal of obfuscation from .NET assemblies. It provides an extensible system where specific deobfuscators for different obfuscation tools (e.g., Confuser, .NET Reactor, CodeVeil) can be plugged in, while maintaining a consistent interface and process flow.

For information about the overall architecture of de4dot, see [Core Architecture](#2).

## Framework Design

The framework follows a plugin-based architecture where each deobfuscator implements a common interface. This design allows de4dot to:

1. Detect which obfuscator was used on an assembly
2. Apply the appropriate deobfuscation techniques
3. Handle multiple layers of obfuscation
4. Process assemblies in a consistent way regardless of the obfuscator used

### Core Components Diagram

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        #List~RemoveInfo~ typesToRemove
        #List~RemoveInfo~ methodsToRemove
        #List~RemoveInfo~ fieldsToRemove
        +Detect() int
        #abstract ScanForObfuscator()
        #abstract DetectInternal() int
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class ObfuscatedFile {
        -ModuleDefMD module
        -IDeobfuscator deob
        -AssemblyModule assemblyModule
        +Load(IList~IDeobfuscator~)
        +Deobfuscate()
        +Save()
    }
    
    class SpecificDeobfuscator {
        -StringDecrypter stringDecrypter
        -MethodsDecrypter methodsDecrypter
        -ProxyCallFixer proxyCallFixer
        +override ScanForObfuscator()
        +override DetectInternal() int
        +override DeobfuscateBegin()
        +override DeobfuscateMethodEnd(Blocks)
        +override DeobfuscateEnd()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    ObfuscatedFile o-- IDeobfuscator
    DeobfuscatorBase <|-- SpecificDeobfuscator
```

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/ObfuscatedFile.cs:36-787]()

## IDeobfuscator Interface

The `IDeobfuscator` interface is the cornerstone of the framework, defining the contract that all deobfuscators must implement:

```csharp
public interface IDeobfuscator : INameChecker, IDisposable {
    string Type { get; }
    string TypeLong { get; }
    string Name { get; }
    IDeobfuscatorOptions TheOptions { get; }
    IOperations Operations { get; set; }
    StringFeatures StringFeatures { get; }
    RenamingOptions RenamingOptions { get; }
    DecrypterType DefaultDecrypterType { get; }
    
    void Initialize(ModuleDefMD module);
    int Detect();
    bool GetDecryptedModule(int count, ref byte[] newFileData, ref DumpedMethods dumpedMethods);
    IDeobfuscator ModuleReloaded(ModuleDefMD module);
    void DeobfuscateBegin();
    void DeobfuscateMethodBegin(Blocks blocks);
    bool DeobfuscateOther(Blocks blocks);
    void DeobfuscateStrings(Blocks blocks);
    void DeobfuscateMethodEnd(Blocks blocks);
    void DeobfuscateEnd();
    IEnumerable<int> GetStringDecrypterMethods();
}
```

The interface provides methods for each stage of the deobfuscation process, from detection to method-level processing to final cleanup.

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108]()

## DeobfuscatorBase Class

`DeobfuscatorBase` is an abstract class that implements most of the `IDeobfuscator` interface, providing common functionality that specific deobfuscators can inherit:

```mermaid
classDiagram
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        -List~RemoveInfo~ typesToRemove
        -List~RemoveInfo~ methodsToRemove
        -List~RemoveInfo~ fieldsToRemove
        -MethodCallRemover methodCallRemover
        +virtual int Detect()
        #abstract void ScanForObfuscator()
        #abstract int DetectInternal()
        +virtual void DeobfuscateBegin()
        +virtual void DeobfuscateMethodBegin(Blocks)
        +virtual void DeobfuscateMethodEnd(Blocks)
        +virtual void DeobfuscateStrings(Blocks)
        +virtual void DeobfuscateEnd()
        #void AddTypeToBeRemoved(TypeDef, string)
        #void AddMethodToBeRemoved(MethodDef, string)
        #void AddFieldToBeRemoved(FieldDef, string)
        -void DeleteTypes()
        -void DeleteMethods()
        -void DeleteFields()
    }
```

Key features of the `DeobfuscatorBase` class:

- Maintains lists of types, methods, and fields to be removed
- Provides methods to manage these lists (`AddTypeToBeRemoved`, etc.)
- Implements common deobfuscation operations like string decryption
- Handles removal of obfuscation artifacts during `DeobfuscateEnd()`
- Defines abstract methods that specific deobfuscators must implement

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752]()

## Deobfuscation Process Flow

```mermaid
flowchart TD
    Start["Start"] --> Load["ObfuscatedFile.Load()"]
    Load --> DetectObf["Detect Obfuscator"]
    DetectObf --> Initialize["Initialize Deobfuscator"]
    Initialize --> DeobBegin["DeobfuscateBegin()"]
    
    DeobBegin --> CheckMod{"GetDecryptedModule()?"}
    CheckMod -->|"Yes"| ReloadMod["Reload Module"]
    ReloadMod --> CheckMod
    
    CheckMod -->|"No"| DeobMethods["Deobfuscate Methods"]
    
    subgraph "Method Deobfuscation"
    DeobMethods --> MethodBegin["DeobfuscateMethodBegin()"]
    MethodBegin --> ControlFlow["Control Flow Deobfuscation"]
    ControlFlow --> DeobOther["DeobfuscateOther()"]
    DeobOther --> DeobStrings["DeobfuscateStrings()"]
    DeobStrings --> MethodEnd["DeobfuscateMethodEnd()"]
    MethodEnd --> NextMethod{"More Methods?"}
    NextMethod -->|"Yes"| MethodBegin
    NextMethod -->|"No"| End
    end
    
    End["End"] --> DeobEnd["DeobfuscateEnd()"]
    DeobEnd --> Save["Save Deobfuscated Assembly"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:110-144](), [de4dot.code/ObfuscatedFile.cs:358-405](), [de4dot.code/ObfuscatedFile.cs:527-633]()

## Obfuscator Detection

The framework includes a robust mechanism for detecting which obfuscator was used on an assembly:

```mermaid
flowchart LR
    subgraph "Obfuscator Detection"
        direction TB
        Load["Load Module"] --> ForEach["For Each Deobfuscator"]
        ForEach --> Init["Initialize with Module"]
        Init --> CallDetect["Call Detect()"]
        CallDetect --> ScanForObf["ScanForObfuscator()"]
        ScanForObf --> DetectInt["DetectInternal()"]
        DetectInt --> Score["Get Confidence Score"]
        Score --> Best{"Score > Current Best?"}
        Best -->|"Yes"| UpdateBest["Update Best Deobfuscator"]
        Best -->|"No"| Continue["Continue"]
        UpdateBest --> Continue
        Continue --> More{"More Deobfuscators?"}
        More -->|"Yes"| ForEach
        More -->|"No"| UseBest["Use Best Deobfuscator"]
    end
```

Each deobfuscator's `Detect()` method:

1. Calls `ScanForObfuscator()` to look for obfuscator-specific patterns
2. Returns a confidence score from `DetectInternal()`
3. Higher scores indicate higher confidence in detection

The `ObfuscatedFile` class selects the deobfuscator with the highest confidence score.

Sources: [de4dot.code/ObfuscatedFile.cs:226-291](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:125-131]()

## String Decryption

String decryption is a critical part of deobfuscation. The framework supports multiple approaches:

```mermaid
flowchart TD
    StringDecryption["String Decryption"] --> SD{"Decryption Type"}
    
    SD -->|"None"| NoDecrypt["No Decryption (Skip)"]
    
    SD -->|"Static"| Static["Static Decryption"]
    Static --> StaticInliner["StaticStringInliner"]
    StaticInliner --> SSI["staticStringInliner.Decrypt(blocks)"]
    
    SD -->|"Dynamic"| Dynamic["Dynamic Decryption"]
    Dynamic --> DynamicInliner["DynamicStringInliner"]
    DynamicInliner --> DSI["dynamicStringInliner.Decrypt(blocks)"]
    
    subgraph "DeobfuscatorBase"
        SSI
    end
    
    subgraph "ObfuscatedFile"
        DSI
    end
```

Static decryption occurs during the deobfuscation process and replaces encrypted strings with their decrypted values. Dynamic decryption executes the decrypter methods at runtime to handle more complex cases.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:141](), [de4dot.code/ObfuscatedFile.cs:637-653]()

## Implementing a Custom Deobfuscator

To add support for a new obfuscator, you create a class that inherits from `DeobfuscatorBase`. Here's a simplified example based on the CodeVeil deobfuscator:

```mermaid
classDiagram
    class DeobfuscatorBase {
        <<abstract>>
        #abstract void ScanForObfuscator()
        #abstract int DetectInternal()
    }
    
    class CodeVeilDeobfuscator {
        -StringDecrypter stringDecrypter
        -MethodsDecrypter methodsDecrypter
        -ProxyCallFixer proxyCallFixer
        +override void ScanForObfuscator()
        +override int DetectInternal()
        +override void DeobfuscateBegin()
        +override void DeobfuscateMethodEnd(Blocks)
        +override void DeobfuscateEnd()
    }
    
    DeobfuscatorBase <|-- CodeVeilDeobfuscator
```

Implementation steps:

1. Create specialized components for string decryption, method decryption, etc.
2. Implement `ScanForObfuscator()` to detect obfuscator-specific patterns
3. Implement `DetectInternal()` to return a confidence score
4. Override methods like `DeobfuscateBegin()` to initialize components
5. Override methods like `DeobfuscateMethodEnd()` to process methods
6. Override `DeobfuscateEnd()` to clean up obfuscator artifacts

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:46-267]()

## Module Decryption and Reloading

Some obfuscators encrypt the entire module or parts of it. The framework handles this through the `GetDecryptedModule()` method:

```mermaid
sequenceDiagram
    participant OF as ObfuscatedFile
    participant Deob as IDeobfuscator
    participant MD as MethodsDecrypter
    participant AM as AssemblyModule
    
    OF->>Deob: GetDecryptedModule(count, ref data, ref methods)
    Deob->>MD: Decrypt(fileData, ref dumpedMethods)
    MD-->>Deob: Return true with decrypted data
    Deob-->>OF: Return true with decrypted data
    
    OF->>AM: Reload(newData, dumpedMethodsRestorer)
    AM-->>OF: Return new ModuleDefMD
    
    OF->>Deob: ModuleReloaded(newModule)
    Deob-->>OF: Return new IDeobfuscator instance
```

This process allows multi-stage deobfuscation, where encrypted modules are decrypted and reloaded before continued processing.

Sources: [de4dot.code/ObfuscatedFile.cs:362-385](), [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs:107-127](), [de4dot.code/AssemblyModule.cs:75-86]()

## Resource Management

The framework provides mechanisms for handling encrypted resources:

```mermaid
flowchart TD
    DeobBegin["DeobfuscateBegin()"] --> FindRes["Find Encrypted Resources"]
    FindRes --> DecryptRes["Decrypt Resources"]
    DecryptRes --> AddRes["Add Resources to Module"]
    AddRes --> MarkRemove["Mark Encrypted Resources for Removal"]
    DeobEnd["DeobfuscateEnd()"] --> RemoveRes["Remove Marked Resources"]
```

Deobfuscators can identify, decrypt, and replace encrypted resources during the deobfuscation process.

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:32-45](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:534-547]()

## Summary

The Deobfuscation Framework provides a flexible and extensible architecture for implementing deobfuscators while maintaining a consistent deobfuscation process. Key features include:

1. A standardized interface for all deobfuscators
2. A base implementation with common functionality
3. Support for obfuscator detection and selection
4. A structured process for module, method, and string deobfuscation
5. Management of obfuscation artifacts for removal
6. Support for module decryption and reloading

By leveraging this framework, de4dot can handle a wide variety of obfuscation techniques through a pluggable system of specialized deobfuscators.

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/ObfuscatedFile.cs:36-787]()

---

# Page: Base Deobfuscator

# Base Deobfuscator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs](de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs](de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/MethodBodyParser.cs](de4dot.code/deobfuscators/MethodBodyParser.cs)
- [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs](de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs](de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs](de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs)

</details>



The Base Deobfuscator provides the foundation for all specific deobfuscators in de4dot. It implements common functionality and defines the standard deobfuscation workflow that specific deobfuscators extend and customize. This page describes the design, functionality, and key components of the `DeobfuscatorBase` class, which serves as the abstract base class for all obfuscator-specific implementations.

For information about specific deobfuscators that inherit from this base class, see [Obfuscator-Specific Deobfuscators](#5).

## Class Hierarchy and Structure

The `DeobfuscatorBase` class implements the `IDeobfuscator` interface, which defines the contract for all deobfuscators in the system. It also implements `IModuleWriterListener` for monitoring module writing events.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class IModuleWriterListener {
        <<interface>>
        +OnWriterEvent(ModuleWriterBase, ModuleWriterEvent)
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        #List~RemoveInfo~ typesToRemove
        #OptionsBase optionsBase
        +Detect() int
        #abstract ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    IModuleWriterListener <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- CryptoObfuscatorDeobfuscator
    DeobfuscatorBase <|-- DotNetReactorDeobfuscator
    DeobfuscatorBase <|-- SmartAssemblyDeobfuscator
    DeobfuscatorBase <|-- UnknownDeobfuscator
```

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/AssemblyModule.cs:24-26]()

## Core Properties and Options

The `DeobfuscatorBase` class contains several important properties and an options system:

```mermaid
classDiagram
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        #IList~RemoveInfo~ typesToRemove
        #OptionsBase optionsBase
        +IDeobfuscatorOptions TheOptions
        +IOperations Operations
        +StringFeatures StringFeatures
        +RenamingOptions RenamingOptions
        +DecrypterType DefaultDecrypterType
        +MetadataFlags MetadataFlags
    }
    
    class OptionsBase {
        +bool RenameResourcesInCode
        +NameRegexes ValidNameRegex
        +bool DecryptStrings
    }
    
    DeobfuscatorBase o-- OptionsBase
```

### Options System

The `OptionsBase` inner class provides configuration options for the deobfuscator:

| Property | Type | Description |
|----------|------|-------------|
| `RenameResourcesInCode` | bool | Whether to rename resource references in code |
| `ValidNameRegex` | NameRegexes | Regular expressions for validating identifiers |
| `DecryptStrings` | bool | Whether to decrypt strings |

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:64-68]()

## Deobfuscation Workflow

The deobfuscation process follows a well-defined workflow implemented by the `DeobfuscatorBase` class and customized by specific deobfuscators.

```mermaid
flowchart TD
    A["Initialize(ModuleDefMD)"] --> B["Detect()"]
    B --> C["DeobfuscateBegin()"]
    
    C --> D["For each method"]
    D --> E["DeobfuscateMethodBegin(Blocks)"]
    E --> F["DeobfuscateStrings(Blocks)"]
    F --> G["DeobfuscateOther(Blocks)"]
    G --> H["DeobfuscateMethodEnd(Blocks)"]
    H --> I{More methods?}
    I -- Yes --> D
    I -- No --> J["DeobfuscateEnd()"]
    
    subgraph "Core template methods"
        C
        E
        F
        G
        H
        J
    end
    
    subgraph "Detection phase"
        B --> B1["ScanForObfuscator()"]
        B1 --> B2["DetectInternal()"]
    end
```

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:125-129](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:138-168](), [de4dot.code/ObfuscatedFile.cs:591-632]()

### Key Workflow Methods

1. **Initialization** - `Initialize(ModuleDefMD module)`: Sets up the deobfuscator with the module to deobfuscate.

2. **Detection** - `Detect()`: Determines if the specific obfuscator was used (returns a confidence level).
   - Calls the abstract `ScanForObfuscator()` method that derived classes must implement
   - Then calls `DetectInternal()` also implemented by derived classes

3. **Deobfuscation Pipeline**:
   - `DeobfuscateBegin()`: Called before all other deobfuscation methods
   - `DeobfuscateMethodBegin(Blocks)`: Called before deobfuscating a method
   - `DeobfuscateStrings(Blocks)`: Decrypts encrypted strings in a method
   - `DeobfuscateOther(Blocks)`: Performs obfuscator-specific deobfuscation
   - `DeobfuscateMethodEnd(Blocks)`: Called after deobfuscating a method
   - `DeobfuscateEnd()`: Called after all deobfuscation methods, removes obfuscator artifacts

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:107-108](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:138-168](), [de4dot.code/ObfuscatedFile.cs:592-607]()

## Key Components and Mechanisms

### Removal Management

A core responsibility of the base deobfuscator is to track and remove obfuscation artifacts such as decrypter types, methods, and fields. The class maintains several lists to track items that need to be removed:

```mermaid
classDiagram
    class DeobfuscatorBase {
        #IList~RemoveInfo~ typesToRemove
        #IList~RemoveInfo~ methodsToRemove
        #IList~RemoveInfo~ fieldsToRemove
        #IList~RemoveInfo~ attrsToRemove
        #IList~RemoveInfo~ resourcesToRemove
        #AddTypeToBeRemoved(TypeDef, string)
        #AddMethodToBeRemoved(MethodDef, string)
        #AddFieldToBeRemoved(FieldDef, string)
        #AddResourceToBeRemoved(Resource, string)
    }
    
    class RemoveInfo~T~ {
        +T obj
        +string reason
    }
    
    DeobfuscatorBase *-- RemoveInfo
```

The `RemoveInfo<T>` inner class stores references to items that should be removed, along with the reason for removal. This serves both for tracking and for logging when items are actually removed.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:34-41](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:46-51](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:373-381]()

### String Decryption

String decryption is a central feature of the deobfuscation process. The `DeobfuscatorBase` class includes a `StaticStringInliner` property that helps decrypt encrypted strings using static analysis:

```mermaid
flowchart TD
    A["DeobfuscateStrings(Blocks)"] --> B["staticStringInliner.Decrypt(blocks)"]
    C["ObfuscatedFile.DeobfuscateMethods()"] --> D["deob.DeobfuscateStrings(blocks)"]
    
    subgraph "Adding Decrypters"
        E["DeobfuscateBegin()"] --> F["Add decrypter methods to staticStringInliner"]
        F --> G["DeobfuscatedFile.StringDecryptersAdded()"]
    end
```

Specific deobfuscators must implement the `GetStringDecrypterMethods()` method, which returns the tokens of all string decrypter methods in the module.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:45](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:141](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:243](), [de4dot.code/ObfuscatedFile.cs:637-649]()

### Method Call Removal

The `MethodCallRemover` inner class helps remove unnecessary method calls, especially those used by the obfuscator for initialization or runtime obfuscation:

```mermaid
classDiagram
    class MethodCallRemover {
        -Dictionary methodNameInfos
        -MethodDefAndDeclaringTypeDict methodRefInfos
        +Add(string, MethodDef)
        +Add(MethodDef, MethodDef)
        +RemoveAll(Blocks)
    }
    
    class DeobfuscatorBase {
        -MethodCallRemover methodCallRemover
        +AddCctorInitCallToBeRemoved(MethodDef)
        +AddModuleCctorInitCallToBeRemoved(MethodDef)
        +AddCtorInitCallToBeRemoved(MethodDef)
        +AddCallToBeRemoved(MethodDef, MethodDef)
    }
    
    DeobfuscatorBase *-- MethodCallRemover
```

The base deobfuscator provides methods like `AddCctorInitCallToBeRemoved()`, `AddModuleCctorInitCallToBeRemoved()`, etc., which are commonly used by specific deobfuscators to remove obfuscator initialization calls.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:245-320](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:322-335](), [de4dot.code/ObfuscatedFile.cs:591-633]()

### Name Validation

The base deobfuscator provides methods to check if a name is valid according to specified criteria. This is used during the renaming phase to determine if a name needs to be renamed:

```mermaid
flowchart TD
    A["IsValidNamespaceName(string)"] --> B["CheckValidName(string)"]
    C["IsValidTypeName(string)"] --> B
    D["IsValidMethodName(string)"] --> B
    E["IsValidFieldName(string)"] --> B
    B --> F["optionsBase.ValidNameRegex.IsMatch(name)"]
```

Name validation methods include:
- `IsValidNamespaceName(string)`
- `IsValidTypeName(string)`
- `IsValidMethodName(string)`
- `IsValidFieldName(string)`
- And several others for different identifier types

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:123](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:657-675]()

## Extensions and Customization

Specific deobfuscators must implement or override several key methods to customize the deobfuscation process:

| Method | Purpose |
|--------|---------|
| `ScanForObfuscator()` | Detect obfuscator-specific patterns |
| `DetectInternal()` | Return a confidence level for detection |
| `GetStringDecrypterMethods()` | Return tokens of string decrypter methods |
| `DeobfuscateOther(Blocks)` | Perform obfuscator-specific deobfuscation |

The base class also provides extension points like `IEnumerable<IBlocksDeobfuscator> BlocksDeobfuscators` that derived classes can override to provide custom control flow deobfuscators.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:130](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:91-98](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:243](), [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:101-108]()

## Usage in Context

The `DeobfuscatorBase` is used by the `ObfuscatedFile` class, which manages the overall deobfuscation process:

```mermaid
flowchart TD
    A["ObfuscatedFile.Load()"] --> B["DetectObfuscator()"]
    B --> C["Initialize deobfuscator"]
    
    D["ObfuscatedFile.Deobfuscate()"] --> E["deob.DeobfuscateBegin()"]
    E --> F["Loop through methods"]
    F --> G["deob.DeobfuscateMethodBegin()"]
    G --> H["deob.DeobfuscateOther()"]
    H --> I["DeobfuscateStrings()"]
    I --> J["deob.DeobfuscateMethodEnd()"]
    J --> K["deob.DeobfuscateEnd()"]
```

Each specific deobfuscator (like CryptoObfuscator, DotNetReactor, etc.) extends the `DeobfuscatorBase` and implements the abstract methods required.

Sources: [de4dot.code/ObfuscatedFile.cs:129-144](), [de4dot.code/ObfuscatedFile.cs:360-373](), [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:66-109]()

## Example Implementation

Here's how a specific deobfuscator like CryptoObfuscator implements the base class:

```mermaid
classDiagram
    class DeobfuscatorBase {
        +Detect() int
        #abstract ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class CryptoObfuscatorDeobfuscator {
        -StringDecrypter stringDecrypter
        -ProxyCallFixer proxyCallFixer
        -ResourceDecrypter resourceDecrypter
        #ScanForObfuscator()
        #DetectInternal() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    DeobfuscatorBase <|-- CryptoObfuscatorDeobfuscator
```

The implementation pattern typically involves:
1. Implementing `ScanForObfuscator()` to detect the specific obfuscator's patterns
2. Overriding `DeobfuscateBegin()` to initialize obfuscator-specific logic
3. Overriding `DeobfuscateMethodEnd()` to perform obfuscator-specific transformations
4. Overriding `DeobfuscateEnd()` to clean up and remove obfuscator-specific artifacts

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:66-109](), [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:184-233](), [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:248-270]()

## Conclusion

The Base Deobfuscator provides a robust foundation for implementing specific deobfuscators in de4dot. It defines a standard workflow, provides common functionality for tracking and removing obfuscation artifacts, and offers extension points for obfuscator-specific logic. Specific deobfuscators inherit from this base class and customize its behavior to handle the unique patterns and techniques of their target obfuscators.

Understanding the `DeobfuscatorBase` class is essential for anyone looking to maintain or extend de4dot with support for new obfuscators or improve existing deobfuscators.

---

# Page: Obfuscator Detection

# Obfuscator Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs](de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs](de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/MethodBodyParser.cs](de4dot.code/deobfuscators/MethodBodyParser.cs)
- [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs](de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs](de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs](de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs)

</details>



This page explains how de4dot detects which obfuscator was used on an assembly. Obfuscator detection is a critical part of the deobfuscation process, as it determines which specific deobfuscator will be used to process the file. For information about specific deobfuscators, see the [Obfuscator-Specific Deobfuscators](#5) section.

## Overview of Detection Process

The obfuscator detection process runs during the initialization phase of de4dot. Each supported deobfuscator is instantiated and asked to analyze the target assembly to determine if it can recognize patterns specific to that obfuscator. The deobfuscator that reports the highest confidence score is selected to perform the actual deobfuscation.

```mermaid
flowchart TD
    Start([Start Detection]) --> LoadModule["Load Module"]
    LoadModule --> InitDeobfuscators["Initialize Deobfuscators"]
    InitDeobfuscators --> CheckForcedType{"Is obfuscator\ntype forced?"}
    
    CheckForcedType -->|Yes| FindForced["Find matching deobfuscator"]
    CheckForcedType -->|No| RunDetection["Run detection on all deobfuscators"]
    
    FindForced --> UseForced["Use forced deobfuscator"]
    RunDetection --> SelectBest["Select deobfuscator with highest score"]
    
    UseForced --> End([End Detection])
    SelectBest --> MultipleFound{"Multiple with\nhigh scores?"}
    
    MultipleFound -->|Yes| LogWarning["Log warning about multiple matches"]
    MultipleFound -->|No| End
    LogWarning --> End
```

**Diagram: Obfuscator Detection Workflow**

Sources: [de4dot.code/ObfuscatedFile.cs:226-291]()

## Detection Methods

Each deobfuscator implements its own detection logic, but they generally follow common patterns for identifying the presence of specific obfuscation techniques. The detection process combines multiple evidence sources to calculate a confidence score.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +Detect() int
    }
    
    class DeobfuscatorBase {
        #ScanForObfuscator()
        #DetectInternal() int
        +Detect() int
    }
    
    class ConfuserDeobfuscator {
        -jitMethodsDecrypter
        -memoryMethodsDecrypter
        -proxyCallFixer
        -stringDecrypter
        -unpacker
        #ScanForObfuscator()
        #DetectInternal() int
    }
    
    class CryptoObfuscatorDeobfuscator {
        -foundCryptoObfuscatorAttribute
        -foundObfuscatedSymbols
        -methodsDecrypter
        -stringDecrypter
        #ScanForObfuscator()
        #DetectInternal() int
    }
    
    class UnknownDeobfuscator {
        #ScanForObfuscator()
        #DetectInternal() int
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- ConfuserDeobfuscator
    DeobfuscatorBase <|-- CryptoObfuscatorDeobfuscator
    DeobfuscatorBase <|-- UnknownDeobfuscator
```

**Diagram: Deobfuscator Detection Hierarchy**

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-75](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:124-131]()

### Common Detection Techniques

Deobfuscators use several techniques to identify their target obfuscator:

1. **Obfuscator Attributes**: Looking for obfuscator-specific assembly or type attributes
2. **String Patterns**: Identifying characteristic string patterns or encryption methods
3. **Method Patterns**: Detecting specific method structures or behaviors
4. **Resource Patterns**: Analyzing embedded resources for obfuscator signatures
5. **Code Structure Analysis**: Examining method bodies, control flow, and proxy patterns

The following table shows examples of specific indicators used by different deobfuscators:

| Obfuscator | Primary Detection Indicators | Implementation |
|------------|------------------------------|----------------|
| Confuser | "ConfusedByAttribute" class, JIT/memory method decrypters | [deobfuscators/Confuser/Deobfuscator.cs:116-134]() |
| CryptoObfuscator | "CryptoObfuscator.ProtectedWithCryptoObfuscatorAttribute" class, obfuscated symbols | [deobfuscators/CryptoObfuscator/Deobfuscator.cs:116-131]() |
| SmartAssembly | "PoweredByAttribute" class, memory manager patterns | [deobfuscators/SmartAssembly/Deobfuscator.cs:108-117]() |
| Dotfuscator | "DotfuscatorAttribute" class, string decrypter patterns | [deobfuscators/Dotfuscator/Deobfuscator.cs:58-67]() |
| .NET Reactor | AntiStrongName patterns, proxy call patterns | [deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs:130-136]() |
| Xenocode | "ProcessedByXenocode" attribute, string decrypter patterns | [deobfuscators/Xenocode/Deobfuscator.cs:57-65]() |
| Unknown | Generic obfuscator patterns like "DNGuard HVM", "Manco .NET Obfuscator" | [deobfuscators/Unknown/Deobfuscator.cs:61-64]() |

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:126-134](), [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:116-131](), [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs:108-117](), [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs:58-67](), [de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs:130-136](), [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs:57-65](), [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:61-64]()

## Detection Implementation

The detection process is implemented in two key classes:

1. `ObfuscatedFile`: Orchestrates the detection process
2. `DeobfuscatorBase`: Provides the base implementation for all deobfuscators

### DetectObfuscator Method

The main detection logic is implemented in the `DetectObfuscator` method of the `ObfuscatedFile` class:

```mermaid
flowchart TD
    DetectStart([Start DetectObfuscator]) --> LoadModule["Load module"]
    LoadModule --> TheResolver["Add search directories to TheAssemblyResolver"]
    TheResolver --> DetectCall["Run Detection"]
    DetectCall --> CheckNullDeob{"deob != null?"}
    
    CheckNullDeob -->|No| ThrowError["Throw ApplicationException"]
    CheckNullDeob -->|Yes| Initialize["Initialize deobfuscator"]
    
    Initialize --> DetectEnd([End DetectObfuscator])
    ThrowError --> DetectEnd
    
    subgraph "DetectObfuscator2 Method"
        Detect2Start([Start DetectObfuscator2]) --> InitList["allDetected = new List"]
        InitList --> InitValues["detected = null, detectVal = 0"]
        InitValues --> LoopStart["For each deobfuscator"]
        
        LoopStart --> SetDeob["this.deob = deob"]
        SetDeob --> RunDetect["Try: val = deob.Detect()"]
        RunDetect --> LogValue["Log detection value"]
        
        LogValue --> CheckType{"deob.Type != 'un'\nand val > 0?"}
        CheckType -->|Yes| AddToList["allDetected.Add(deob)"]
        CheckType -->|No| CheckSkip
        
        AddToList --> CheckScore
        CheckScore{"val > detectVal?"} -->|Yes| SaveBest["detectVal = val, detected = deob"]
        CheckScore -->|No| CheckNext
        
        CheckSkip[" "] --> CheckScore
        SaveBest --> CheckNext
        
        CheckNext{"More deobfuscators?"} -->|Yes| LoopStart
        CheckNext -->|No| ResetDeob["deob = null"]
        
        ResetDeob --> CheckMultiple{"allDetected.Count > 1?"}
        CheckMultiple -->|Yes| LogMultiple["Log multiple detections"]
        CheckMultiple -->|No| Skip[" "]
        
        LogMultiple --> ReturnDetected["Return detected"]
        Skip --> ReturnDetected
        
        ReturnDetected --> Detect2End([End DetectObfuscator2])
    end
```

**Diagram: Detailed Detection Flow**

Sources: [de4dot.code/ObfuscatedFile.cs:129-145](), [de4dot.code/ObfuscatedFile.cs:259-291]()

### Detect Method in Deobfuscators

Each deobfuscator implements the `Detect` method from the `IDeobfuscator` interface. The base implementation in `DeobfuscatorBase` first calls `ScanForObfuscator()` to find any obfuscator-specific patterns, then calls `DetectInternal()` to calculate a detection score.

```mermaid
sequenceDiagram
    participant OF as ObfuscatedFile
    participant DB as DeobfuscatorBase
    participant CD as ConfuserDeobfuscator
    
    OF->>OF: DetectObfuscator()
    OF->>OF: DetectObfuscator2()
    OF->>DB: Detect()
    
    DB->>DB: ScanForObfuscator()
    DB->>CD: ScanForObfuscator() (override)
    
    CD-->>CD: FindObfuscatorAttribute()
    CD-->>CD: CreateJitMethodsDecrypter()
    CD-->>CD: CreateMemoryMethodsDecrypter()
    CD-->>CD: InitializeTheRest()
    CD-->>DB: Return
    
    DB->>DB: DetectInternal()
    DB->>CD: DetectInternal() (override)
    
    CD-->>CD: Calculate detection value
    CD-->>DB: Return detection value
    DB-->>OF: Return detection value
    
    OF->>OF: Select highest scoring deobfuscator
```

**Diagram: Detect Method Sequence**

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:124-131](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:116-134]()

## Scoring System

The detection confidence is represented as an integer value, where:

- **0**: Obfuscator not detected
- **>0**: Obfuscator detected, with higher values indicating higher confidence

Most deobfuscators calculate their score using a combination of findings:

1. Primary detection indicators (100 points)
2. Secondary indicators (10 points each)
3. Supporting evidence (1 point each)

### Scoring Examples

Here are examples of how different deobfuscators calculate their detection scores:

#### Confuser Deobfuscator

```
int sum = ToInt32(jitMethodsDecrypter != null ? jitMethodsDecrypter.Detected : false) +
        ToInt32(memoryMethodsDecrypter != null ? memoryMethodsDecrypter.Detected : false) +
        ToInt32(proxyCallFixer != null ? proxyCallFixer.Detected : false) +
        ToInt32(antiDebugger != null ? antiDebugger.Detected : false) +
        ToInt32(antiDumping != null ? antiDumping.Detected : false) +
        ToInt32(resourceDecrypter != null ? resourceDecrypter.Detected : false) +
        ToInt32(constantsDecrypterV18 != null ? constantsDecrypterV18.Detected : false) +
        ToInt32(constantsDecrypterV15 != null ? constantsDecrypterV15.Detected : false) +
        ToInt32(constantsDecrypterV17 != null ? constantsDecrypterV17.Detected : false) +
        ToInt32(stringDecrypter != null ? stringDecrypter.Detected : false) +
        ToInt32(unpacker != null ? unpacker.Detected : false);
if (sum > 0)
    val += 100 + 10 * (sum - 1);
```

#### CryptoObfuscator Deobfuscator

```
int sum = ToInt32(methodsDecrypter.Detected) +
        ToInt32(stringDecrypter.Detected) +
        ToInt32(tamperDetection.Detected) +
        ToInt32(proxyCallFixer.Detected) +
        ToInt32(constantsDecrypter.Detected);
if (sum > 0)
    val += 100 + 10 * (sum - 1);
if (foundCryptoObfuscatorAttribute || foundObfuscatedSymbols || foundObfuscatorUserString)
    val += 10;
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:116-134](), [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs:117-129]()

## Multiple Obfuscators Detected

In some cases, multiple obfuscators may be detected with high confidence scores. This can happen when:

1. The assembly uses multiple obfuscators
2. One obfuscator has characteristics similar to another
3. The assembly has been partially deobfuscated

When this occurs, de4dot logs a warning listing all detected obfuscators and suggests using the `-p` option to specify which one to use:

```
More than one obfuscator detected:
  Confuser (use: -p cr)
  .NET Reactor (use: -p dr3)
```

Sources: [de4dot.code/ObfuscatedFile.cs:282-288]()

## Unknown Obfuscator Fallback

When no supported obfuscator is detected with high confidence, the "Unknown" deobfuscator is used as a fallback. This deobfuscator attempts to identify some common patterns from unsupported obfuscators, such as:

- DNGuard HVM
- Manco .NET Obfuscator
- BitHelmet Obfuscator
- Yano Obfuscator

The Unknown deobfuscator is designed to apply safe transformations that work with most obfuscation techniques, preserving as much metadata as possible.

Sources: [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:61-84]()

## Forcing Obfuscator Type

Users can bypass the automatic detection by specifying an obfuscator type using the `-p` command-line option. When this option is used, de4dot will still run the `Detect()` method on the specified deobfuscator to initialize its internal state, but it will not compare scores with other deobfuscators.

Sources: [de4dot.code/ObfuscatedFile.cs:246-256]()

## Version Detection

Some deobfuscators can also detect specific versions of the obfuscator. This is typically done by analyzing specific patterns or string constants that changed between versions. For example, the Confuser deobfuscator can detect various revisions based on specific method characteristics:

```mermaid
flowchart TD
    Start([Start Version Detection]) --> CheckJIT{"JIT Methods\nDecrypter Found?"}
    CheckJIT -->|Yes| JITVersion["Set version based on JIT patterns"]
    CheckJIT -->|No| CheckMemory{"Memory Methods\nDecrypter Found?"}
    
    CheckMemory -->|Yes| MemoryVersion["Set version based on Memory patterns"]
    CheckMemory -->|No| UseOtherDetectors["Check proxy call, string decrypter patterns"]
    
    JITVersion --> ConstructName["Construct Obfuscator Name with Version"]
    MemoryVersion --> ConstructName
    UseOtherDetectors --> ConstructName
    
    ConstructName --> End([End Version Detection])
```

**Diagram: Version Detection Flow**

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:196-235](), [de4dot.code/deobfuscators/Confuser/Unpacker.cs:563-639]()

## Conclusion

The obfuscator detection system in de4dot is designed to identify the specific obfuscator used on a .NET assembly by analyzing multiple characteristics and patterns. Each supported deobfuscator implements custom detection logic focused on identifying its target obfuscator's unique signatures. The detection process calculates confidence scores to select the most appropriate deobfuscator, with a fallback to a generic "Unknown" deobfuscator when no specific obfuscator is recognized with high confidence.

---

# Page: Shared Utilities

# Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/de4dot.code.csproj](de4dot.code/de4dot.code.csproj)
- [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs](de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs)
- [de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs](de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs)
- [de4dot.code/deobfuscators/CodeVeil/MainType.cs](de4dot.code/deobfuscators/CodeVeil/MainType.cs)
- [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs](de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs)
- [de4dot.code/deobfuscators/DeobUtils.cs](de4dot.code/deobfuscators/DeobUtils.cs)
- [de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs](de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Lzmat.cs](de4dot.code/deobfuscators/MPRESS/Lzmat.cs)
- [de4dot.code/deobfuscators/TypesRestorer.cs](de4dot.code/deobfuscators/TypesRestorer.cs)
- [de4dot.cui/Program.cs](de4dot.cui/Program.cs)

</details>



The de4dot codebase contains a set of shared utility functions and classes that are used across different deobfuscators. These utilities provide common functionality for tasks such as cryptography, compression, resource handling, and assembly manipulation, allowing deobfuscator implementations to focus on obfuscator-specific logic while reusing standardized approaches for common operations.

For information about the base deobfuscator architecture, see [Base Deobfuscator](#3.1). For details on post-processing utilities like symbol renaming, see [Post-Processing](#6).

## Core Utility Functions

The majority of shared utilities are implemented in the `DeobUtils` class, which provides a variety of helper methods for deobfuscation tasks.

```mermaid
classDiagram
    class DeobUtils {
        <<static>>
        +DecryptAndAddResources()
        +Lookup~T~()
        +ReadModule()
        +IsCode()
        +Md5Sum()
        +Sha1Sum()
        +Sha256Sum()
        +AesDecrypt()
        +Des3Decrypt()
        +DesDecrypt()
        +XxteaDecrypt()
        +XteaDecrypt()
        +GetExtension()
        +Inflate()
        +Gunzip()
        +GetEmbeddedResourceFromCodeStrings()
        +ReadVariableLengthInt32()
        +HasInteger()
        +IndexOfLdci4Instruction()
        +GetInitCctors()
        +GetAllResolveHandlers()
        +GetResolveMethod()
    }
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:31-258]()

### Utility Categories and Usage Patterns

```mermaid
flowchart TB
    subgraph "DeobUtils Utilities"
        Crypto["Cryptographic Utilities"]
        Compress["Compression Utilities"]
        Resource["Resource Utilities"]
        Assembly["Assembly Utilities"]
        Method["Method Utilities"]
    end
    
    subgraph "Deobfuscators"
        Confuser["Confuser<br>Deobfuscator"]
        DNR["DotNetReactor<br>Deobfuscator"]
        CodeVeil["CodeVeil<br>Deobfuscator"]
        Crypto -->|"Hash, Encryption<br>Decryption"| Confuser
        Compress -->|"Inflate, Gunzip"| DNR
        Resource -->|"Embedded Resources"| Confuser
        Assembly -->|"Module Loading"| CodeVeil
        Method -->|"Method Analysis"| Confuser
        Crypto -->|"XxteaDecrypt"| CodeVeil
        Compress -->|"Inflate"| CodeVeil
    end
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:31-258](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:138-143](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:206-216]()

## Cryptographic Utilities

DeobUtils provides various cryptographic functions that are commonly needed when dealing with obfuscated assemblies. These include hash functions and encryption/decryption algorithms.

### Hash Functions

```
- Md5Sum(byte[] data): Computes MD5 hash
- Sha1Sum(byte[] data): Computes SHA-1 hash  
- Sha256Sum(byte[] data): Computes SHA-256 hash
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:70-72]()

### Encryption/Decryption Functions

```
- AesDecrypt(byte[] data, byte[] key, byte[] iv): AES decryption
- Des3Decrypt(byte[] data, byte[] key, byte[] iv): Triple DES decryption
- DesDecrypt(byte[] data, int start, int len, byte[] key, byte[] iv): DES decryption
- XxteaDecrypt(uint[] v, uint[] key): XXTEA decryption algorithm 
- XteaDecrypt(ref uint v0, ref uint v1, uint[] key, int rounds): XTEA decryption algorithm
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:74-128]()

The XXTEA implementation is particularly noteworthy as it's based on the C implementation from Wikipedia and is used by several obfuscators including CodeVeil.

```mermaid
flowchart LR
    EncryptedData["Encrypted Data"] --> CryptoFunction["Crypto Function<br>(AES/DES/XXTEA)"]
    Keys["Encryption Keys"] --> CryptoFunction
    CryptoFunction --> DecryptedData["Decrypted Data"]
    DecryptedData --> StringDecryption["String Decryption"]
    DecryptedData --> ResourceDecryption["Resource Decryption"]
    DecryptedData --> MethodDecryption["Method Decryption"]
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:74-128](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:206-228]()

## Compression Utilities

Deobfuscators often need to work with compressed data. DeobUtils provides methods for decompression using common algorithms.

### Inflate Methods

```
- Inflate(byte[] data, bool noHeader): Decompression with optional header
- Inflate(byte[] data, int start, int len, bool noHeader): Decompression with position parameters
- Inflate(byte[] data, Inflater inflater): Decompression with custom inflater
- Inflate(byte[] data, int start, int len, Inflater inflater): Full-parameter decompression
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:143-163]()

### GZip Decompression

```
- Gunzip(Stream input, int decompressedSize): Decompress GZip data from a stream
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:165-172]()

## Resource Handling Utilities

Resources in obfuscated assemblies are often encrypted or embedded in non-standard ways. DeobUtils provides functions to handle these scenarios.

### Resource Decryption and Extraction

```
- DecryptAndAddResources(ModuleDef module, string encryptedName, Func<byte[]> decryptResource): 
  Decrypts resources and adds them to a module
- GetEmbeddedResourceFromCodeStrings(ModuleDef module, MethodDef method):
  Extracts embedded resources referenced in code strings
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:32-45](), [de4dot.code/deobfuscators/DeobUtils.cs:174-180]()

## Module and Method Utilities

Utilities to work with modules and methods, performing common analysis and manipulation tasks.

### Module Operations

```
- ReadModule(ModuleDef module): Reads a module's raw bytes
- GetExtension(ModuleKind kind): Gets the appropriate file extension for a module
- Lookup<T>(ModuleDefMD module, T def, string errorMessage): Looks up a token in a module
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:56-141]()

### Method Analysis

```
- IsCode(short[] nativeCode, byte[] code): Compares code against a pattern
- HasInteger(MethodDef method, uint/int value): Checks if a method has a specific integer
- IndexOfLdci4Instruction(MethodDef method, int value): Finds position of integer load
- GetInitCctors(ModuleDef module, int maxCctors): Gets static constructors
- GetAllResolveHandlers(MethodDef method): Finds assembly resolve handlers
- GetResolveMethod(MethodDef method): Gets primary resolve handler
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:58-67](), [de4dot.code/deobfuscators/DeobUtils.cs:194-257]()

## Types Restoration

The `TypesRestorer` component is a crucial utility that helps restore the original types of fields and parameters that have been obfuscated by converting them to `System.Object`.

```mermaid
classDiagram
    class TypesRestorerBase {
        <<abstract>>
        #ModuleDef module
        #List~MethodDef~ allMethods
        #Dictionary~Parameter, TypeInfo~ argInfos
        #Dictionary~IField, TypeInfo~ fieldWrites
        +Deobfuscate()
        #DeobfuscateLoop()
        #DeobfuscateFields()
        #DeobfuscateMethods()
        #RestoreFieldTypes()
        #RestoreMethodTypes()
        #IsValidType()
        #abstract IsUnknownType()
    }
    
    class TypeInfo~T~ {
        +Dictionary~TypeSig, bool~ Types
        +TypeSig newType
        +T arg
        +Add(TypeSig)
        +UpdateNewType(ModuleDef)
    }
    
    class TypesRestorer {
        +TypesRestorer(ModuleDef)
        #IsValidType()
        #IsUnknownType()
    }
    
    TypesRestorerBase <|-- TypesRestorer
    TypesRestorerBase o-- TypeInfo
```

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:30-631]()

### How Type Restoration Works

The type restoration process analyzes method code to infer the original types of parameters and fields that have been obfuscated to `System.Object`.

1. Analyzes method bodies to track type usage
2. Builds a dictionary of possible types for each field/parameter
3. Identifies common base types
4. Updates field and parameter signatures with inferred types

The type restorer is particularly valuable for improving the readability of deobfuscated code, making it easier to understand the original intent of the code.

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:618-645]()

## Usage Examples

These shared utilities are used across different deobfuscators. Here are some examples:

### CodeVeil Deobfuscator

The CodeVeil deobfuscator uses `DeobUtils.Lookup` to find tokens across modules and `DeobUtils.ReadModule` to read module bytes:

```csharp
// Looking up tokens across modules
newOne.killType = DeobUtils.Lookup(module, killType, "Could not find KILL type");

// Reading module data
var fileData = DeobUtils.ReadModule(module);
```

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:138-143](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:153]()

### String Decryption in CodeVeil

The CodeVeil string decrypter uses the XXTEA decryption algorithm and decompression utilities:

```csharp
// Decrypting strings using XXTEA
DeobUtils.XxteaDecrypt(encryptedData, key);

// Decompressing data
var inflated = DeobUtils.Inflate(decryptedData, 0, decryptedData.Length, true);
```

Sources: [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:212](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:216]()

## Integration with Deobfuscation Pipeline

The shared utilities are integrated into the overall deobfuscation process, providing core functionality to different deobfuscator implementations.

```mermaid
flowchart TD
    Start([Start Deobfuscation]) --> LoadAssembly["Load Assembly"]
    LoadAssembly -->|"DeobUtils.ReadModule()"| DetectObfuscator["Detect Obfuscator"]
    
    DetectObfuscator --> ProcessAssembly["Process Assembly"]
    
    ProcessAssembly --> DecryptStrings["Decrypt Strings"]
    DecryptStrings -->|"DeobUtils.AesDecrypt()<br>DeobUtils.XxteaDecrypt()"| DecryptResources["Decrypt Resources"]
    
    DecryptResources -->|"DeobUtils.DecryptAndAddResources()"| FixProxyCalls["Fix Proxy Calls"]
    
    FixProxyCalls --> RestoreTypes["Restore Types"]
    RestoreTypes -->|"TypesRestorer"| SaveAssembly["Save Assembly"]
    
    SaveAssembly -->|"DeobUtils.GetExtension()"| End([End Deobfuscation])
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:31-258](), [de4dot.code/deobfuscators/TypesRestorer.cs:30-631](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:134-155]()

## Conclusion

The shared utilities in de4dot provide a robust foundation for the various deobfuscator implementations. They handle common tasks such as cryptography, compression, resource handling, and module manipulation, allowing the deobfuscator-specific code to focus on the unique aspects of each obfuscator. The `DeobUtils` class and `TypesRestorer` component are particularly important, offering consistent interfaces for common operations across the codebase.

By centralizing these utilities, de4dot achieves code reuse and consistency, making it easier to maintain and extend the deobfuscation capabilities for new obfuscation techniques.

---

# Page: Deobfuscation Techniques

# Deobfuscation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs](de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs)
- [de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs](de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs)
- [de4dot.code/deobfuscators/CodeVeil/MainType.cs](de4dot.code/deobfuscators/CodeVeil/MainType.cs)
- [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs](de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/DeobUtils.cs](de4dot.code/deobfuscators/DeobUtils.cs)

</details>



This page provides an overview of the core techniques used in de4dot to reverse various obfuscation methods applied by .NET obfuscators. It covers the fundamental approaches used to restore obfuscated .NET assemblies to a more readable state. For specific implementations for particular obfuscators, see [Obfuscator-Specific Deobfuscators](#5).

## Key Deobfuscation Techniques

De4dot implements several core deobfuscation techniques that target different aspects of obfuscation:

```mermaid
graph TD
    subgraph "Deobfuscation Techniques"
        StringDecryption["String Decryption"]
        MethodDecryption["Method Decryption"]
        ResourceDecryption["Resource Decryption"]
        ProxyCallFix["Proxy Call Fixing"]
        ControlFlowFix["Control Flow Restoration"]
        ValueInlining["Constant Value Inlining"]
    end

    StringDecryption --> |"Inlines encrypted strings"| ReadableCode
    MethodDecryption --> |"Decrypts method bodies"| ReadableCode
    ResourceDecryption --> |"Recovers embedded resources"| ReadableCode
    ProxyCallFix --> |"Simplifies method calls"| ReadableCode
    ControlFlowFix --> |"Restores logical flow"| ReadableCode
    ValueInlining --> |"Inlines constants"| ReadableCode
    
    ReadableCode["Readable Deobfuscated Code"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:97-108](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:62-68]()

## String Decryption

String decryption is one of the most common deobfuscation tasks performed by de4dot. Obfuscators typically replace string literals with calls to a decryption method that receives an index or other parameter and returns the decrypted string at runtime.

```mermaid
flowchart TD
    subgraph "String Decryption Process"
        A["Detect String Decrypter"] --> B["Find Encryption Keys"]
        B --> C["Locate Encrypted Strings Resource"]
        C --> D["Initialize Decrypter"]
        D --> E["Decrypt Strings"]
        E --> F["Inline Strings in Methods"]
    end

    A --> |"Finds decrypt method"| ACode["StringDecrypter.Find()"]
    B --> |"Extracts keys"| BCode["FindKey(), Initialize()"]
    C --> |"Locates resource"| CCode["FindResource()"]
    D --> |"Prepare decrypter"| DCode["staticStringInliner.Add()"]
    E --> |"Decrypt all strings"| ECode["Decrypt() implementation"]
```

Sources: [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs:242-296](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:414-423](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:58-106]()

### Implementation Approaches

De4dot supports two main approaches to string decryption:

1. **Static Decryption**: De4dot analyzes the decryption method, extracts the algorithm and keys, and statically decrypts all strings at deobfuscation time.

2. **Runtime Decryption**: When static analysis is impractical, de4dot can preserve the decryption method but make it more readable and trace its calls.

### Obfuscator-Specific Examples

Different obfuscators use different string encryption techniques:

| Obfuscator | Encryption Method | Decryption Approach |
|------------|------------------|---------------------|
| Confuser | Varies by version; uses key-based decryption with encrypted resources | Identifies version-specific decrypter, extracts keys, and decrypts |
| CodeVeil | XXTEA encryption with embedded keys | Finds decrypter type, extracts key array, decrypts strings |
| .NET Reactor | Various algorithms, often with hard-coded keys | Locates decryption methods and extracts keys |

Sources: [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs:392-424](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:170-228]()

## Method Decryption

Method decryption is a more complex technique used to recover encrypted method bodies. Obfuscators may encrypt the IL code of methods to prevent decompilation and static analysis.

```mermaid
flowchart TD
    subgraph "Method Decryption Process"
        A["Detect Encrypted Methods"] --> B["Identify Decryption Method"]
        B --> C["Extract Encryption Keys"]
        C --> D["Get Encrypted Method Data"]
        D --> E["Decrypt Method Bodies"]
        E --> F["Reconstruct Method Structure"]
        F --> G["Update Method Bodies"]
    end

    A --> |"Detects encrypted methods"| ACode["ScanForObfuscator()"]
    B --> |"Finds decrypter"| BCode["FindDecryptMethod()"]
    C --> |"Extracts keys"| CCode["InitializeKeys()"] 
    D --> |"Gets encrypted data"| DCode["GetDecryptedModule()"]
    E --> |"Decrypts data"| ECode["Decrypt_*() methods"]
    F --> |"Rebuilds structure"| FCode["ReadExceptionHandlers()"]
```

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:112-132](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:55-99](), [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs:83-106]()

### Method Decryption Approaches

There are two main approaches to method decryption in de4dot:

1. **JIT-time Method Decryption**: Some obfuscators (like Confuser) replace the JIT compilation process to decrypt methods on-the-fly. De4dot identifies and executes this decryption logic.

2. **Memory-based Method Decryption**: Other obfuscators decrypt methods into memory. De4dot simulates this process to recover the original method bodies.

### Implementation Details

Method decryption typically involves:

1. Locating the method that handles decryption
2. Extracting encryption keys (often through static analysis)
3. Applying the decryption algorithm to each encrypted method
4. Reconstructing proper method metadata (local variables, exception handlers, etc.)

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:450-636](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:267-284]()

## Resource Decryption

Resources in .NET assemblies (images, embedded files, serialized data) are often encrypted by obfuscators to prevent extraction.

```mermaid
flowchart TD
    subgraph "Resource Decryption Process"
        A["Detect Encrypted Resources"] --> B["Find Decryption Method"]
        B --> C["Extract Encryption Keys"]
        C --> D["Decrypt Resource Data"]
        D --> E["Replace Encrypted Resources"]
    end

    A --> |"ResourceDecrypter.Find()"| ACode["Find encrypted resources"]
    B --> |"Locate method"| BCode["Identify resource handler"]
    C --> |"Extract keys"| CCode["Extract encryption params"]
    D --> |"Decrypt"| DCode["AesDecrypt/Des3Decrypt/Inflate"]
    E --> |"Replace"| ECode["module.Resources.Add()"]
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:32-45](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:493-501]()

### Common Decryption Algorithms

De4dot supports decrypting resources that use various encryption and compression algorithms:

| Algorithm | Implementation | Usage |
|-----------|----------------|-------|
| AES | DeobUtils.AesDecrypt() | Decrypts AES-encrypted resources |
| 3DES | DeobUtils.Des3Decrypt() | Decrypts TripleDES-encrypted resources |
| DES | DeobUtils.DesDecrypt() | Decrypts DES-encrypted resources |
| XXTEA | DeobUtils.XxteaDecrypt() | Decrypts XXTEA-encrypted data |
| Deflate | DeobUtils.Inflate() | Decompresses Deflate-compressed resources |
| LZMA | Third-party decompress | Decompresses LZMA-compressed resources |

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:74-128](), [de4dot.code/deobfuscators/DeobUtils.cs:143-172]()

## Proxy Call Fixing

Proxy call fixing is a technique that simplifies calls to "proxy methods" - methods that only serve to forward calls to other methods, making code harder to follow.

```mermaid
flowchart TD
    subgraph "Proxy Call Fixing Process"
        A["Detect Proxy Delegates"] --> B["Identify Delegate Creator"]
        B --> C["Find Proxy Methods"] 
        C --> D["Analyze Method Calls"]
        D --> E["Replace Proxy Calls"]
        E --> F["Remove Proxy Methods"]
    end

    A --> |"Find proxies"| ACode["proxyCallFixer.Find()"]
    B --> |"Locate creator"| BCode["FindDelegateCreator()"]
    C --> |"Find methods"| CCode["Find() implementation"]
    D --> |"Analyze blocks"| DCode["proxyCallFixer.Deobfuscate()"]
    E --> |"Direct calls"| ECode["Replace with real method"]
    F --> |"Cleanup"| FCode["RemoveProxyDelegates()"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:527-529](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:540-544](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:218]()

### Implementation Details

Proxy call fixing typically follows these steps:

1. Identify methods used to create proxy delegates
2. Create a mapping between proxy methods and their target methods
3. Replace calls to proxy methods with direct calls to target methods
4. Remove the proxy methods and associated delegate instances

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:247-254]()

## Control Flow Restoration

Control flow obfuscation splits code into confusing blocks with unnecessary jumps and conditional branches to make it harder to follow the program logic.

```mermaid
flowchart TD
    subgraph "Control Flow Restoration Process"
        A["Analyze Control Flow Graph"] --> B["Identify Bogus Conditions"]
        B --> C["Remove Dead Code"]
        C --> D["Simplify Expressions"]
        D --> E["Reorder Code Blocks"]
        E --> F["Merge Related Blocks"]
    end

    A --> |"Builds CFG"| ACode["BlocksDeobfuscator"]
    B --> |"Detects patterns"| BCode["ConstantsFolder"]
    C --> |"Removes unused"| CCode["Dead code removal"]
    D --> |"Simplifies"| DCode["Expression simplification"]
    E --> |"Reorders"| ECode["Block reordering"]
    F --> |"Merges"| FCode["Block merging"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:97-108]()

### Block-level Deobfuscation

De4dot includes several block deobfuscators that work on the control flow graph:

1. **Constants Folder**: Evaluates constant expressions and simplifies them
2. **Constants Inliner**: Replaces methods that return constants with the constants themselves
3. **Control Flow Deobfuscation**: Removes unnecessary branches and merges related blocks

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:100-104]()

## Constant Value Inlining

Many obfuscators replace simple constants with calls to methods that compute or return these constants. De4dot can detect and inline these constants back.

```mermaid
flowchart TD
    subgraph "Constant Value Inlining Process"
        A["Detect Constant Methods"] --> B["Create Inliners"]
        B --> C["Analyze Method Calls"]
        C --> D["Evaluate Constants"]
        D --> E["Replace Method Calls"]
    end

    A --> |"Detect constant methods"| ACode["*Decrypter classes"]
    B --> |"Create inliners"| BCode["Int32ValueInliner, etc."]
    C --> |"Analyze calls"| CCode["Decrypt blocks"]
    D --> |"Calculate values"| DCode["Evaluate expressions"]
    E --> |"Replace calls"| ECode["Replace with constants"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:433-443](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:531-536]()

### Types of Constant Inliners

De4dot implements several constant value inliners for different data types:

| Inliner Type | Purpose |
|--------------|---------|
| Int32ValueInliner | Inlines 32-bit integer constants |
| Int64ValueInliner | Inlines 64-bit integer constants |
| SingleValueInliner | Inlines single-precision floating-point constants |
| DoubleValueInliner | Inlines double-precision floating-point constants |

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:433-436](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:465-469]()

## Integration in Deobfuscation Pipeline

Each deobfuscation technique is integrated into the overall deobfuscation pipeline, which follows a specific order to maximize effectiveness.

```mermaid
flowchart TD
    subgraph "Deobfuscation Pipeline"
        A["Detection"] --> B["Module Decryption"]
        B --> C["DeobfuscateBegin()"]
        C --> D["Method-level Deobfuscation"]
        D --> E["DeobfuscateEnd()"]
        E --> F["Post-Processing"]
    end

    C --> |"String decryption setup"| C1["Initialize String Decrypter"]
    C --> |"Resource decryption"| C2["Decrypt Resources"]
    C --> |"Proxy call setup"| C3["Initialize Proxy Fixer"]
    
    D --> |"Per method"| D1["DeobfuscateMethodBegin()"]
    D --> |"Control flow"| D2["Apply Block Deobfuscators"]
    D --> |"Method end"| D3["DeobfuscateMethodEnd()"]
    
    D3 --> |"Fix proxy calls"| D31["Fix Proxy Calls"]
    D3 --> |"Decrypt strings"| D32["Inline Strings"]
    D3 --> |"Inline constants"| D33["Inline Constants"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-550](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:157-225]()

## Summary of Key Deobfuscation Classes

The following table summarizes the key classes involved in implementing the various deobfuscation techniques:

| Class | Purpose | Technique |
|-------|---------|-----------|
| StringDecrypter | Decrypts encrypted strings | String Decryption |
| JitMethodsDecrypter | Decrypts methods encrypted for JIT-time decryption | Method Decryption |
| MemoryMethodsDecrypter | Decrypts methods encrypted for in-memory decryption | Method Decryption |
| ResourceDecrypter | Decrypts encrypted resources | Resource Decryption |
| ProxyCallFixer | Replaces proxy method calls with direct calls | Proxy Call Fixing |
| Int32ValueInliner, etc. | Inlines constants of different types | Constant Value Inlining |
| ConstantsFolder | Simplifies constant expressions | Control Flow Restoration |

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:67-81](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:50-56]()

---

# Page: String Decryption

# String Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs](de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs](de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs](de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs](de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs](de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs](de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs](de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs](de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs](de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs)
- [de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs](de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs)

</details>



This page documents the string decryption functionality in de4dot, which is responsible for identifying and decrypting obfuscated strings in .NET assemblies. For related functionality like resource decryption, see [Resource Decryption](#4.3).

## Overview

Obfuscators commonly encrypt string literals to prevent easy analysis of the code. de4dot includes specialized string decrypters for various obfuscation tools including Eazfuscator.NET, CryptoObfuscator, .NET Reactor, and others. The string decryption system works by:

1. Identifying the string decryption methods in the target assembly
2. Analyzing these methods to understand the decryption algorithm
3. Extracting any required encryption keys or resources
4. Statically emulating the decryption logic to recover the original strings
5. Replacing encrypted string references with the original strings

```mermaid
flowchart TD
    subgraph "String Decryption Process"
        Start["Start"] --> FindDecrypter["Find String Decrypter"]
        FindDecrypter --> ExtractParams["Extract Decryption Parameters"]
        ExtractParams --> FindResource["Find Encrypted Resource"]
        FindResource --> Decrypt["Decrypt Strings"]
        Decrypt --> Replace["Replace Encrypted References"]
        Replace --> End["End"]
    end
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:30-207](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:30-207), [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:26-127](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:26-127)

## Architecture

The string decryption subsystem follows a pattern-matching approach, with specialized deobfuscators for each supported obfuscation tool.

```mermaid
classDiagram
    class DeobfuscatorBase {
        #StaticStringInliner staticStringInliner
        +DeobfuscateStrings(Blocks)
        +GetStringDecrypterMethods()
    }
    
    class StringDecrypter {
        <<interface>>
        +Find()
        +Initialize()
        +Decrypt(int)
        +Type
        +Method
        +Resource
    }
    
    class EazfuscatorStringDecrypter {
        -TypeDef stringType
        -MethodDef stringMethod
        -EmbeddedResource encryptedResource
        -byte[] decryptKey
        +Find()
        +Initialize(ISimpleDeobfuscator)
        +Decrypt(int)
    }
    
    class CryptoObfuscatorStringDecrypter {
        -TypeDef stringDecrypterType
        -MethodDef stringDecrypterMethod
        -EmbeddedResource stringResource
        -byte[] decryptedData
        +Find()
        +Initialize(ResourceDecrypter)
        +Decrypt(int)
    }
    
    DeobfuscatorBase --> StringDecrypter : uses
    StringDecrypter <|.. EazfuscatorStringDecrypter
    StringDecrypter <|.. CryptoObfuscatorStringDecrypter
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:30-53](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:30-53), [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:26-37](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:26-37), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:45-62](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:45-62)

## Integration Process

The string decryption process is integrated with the overall deobfuscation pipeline:

```mermaid
sequenceDiagram
    participant Deobfuscator
    participant StringDecrypter
    participant StaticStringInliner
    
    Deobfuscator->>Deobfuscator: DeobfuscateBegin()
    Deobfuscator->>StringDecrypter: Find()
    StringDecrypter-->>Deobfuscator: Decrypter found
    Deobfuscator->>StringDecrypter: Initialize()
    
    Deobfuscator->>StaticStringInliner: Add(stringMethod, decryptFunc)
    
    Note over Deobfuscator,StaticStringInliner: Later during blocks processing
    
    Deobfuscator->>Deobfuscator: DeobfuscateMethodEnd(blocks)
    Deobfuscator->>StaticStringInliner: Inline strings in blocks
    
    Note over Deobfuscator,StaticStringInliner: After processing
    
    Deobfuscator->>Deobfuscator: DeobfuscateEnd()
    Deobfuscator->>Deobfuscator: Remove decrypter types
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:98-105](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:98-105), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:137-142](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:137-142)

## Obfuscator-Specific Implementations

### Eazfuscator.NET String Decryption

Eazfuscator.NET uses a complex string encryption scheme with several key components:

1. An internal `StringDecrypter` type with a static method that takes an integer parameter
2. An embedded resource containing encrypted string data
3. Multiple keys and constants used in the decryption algorithm

```mermaid
flowchart TD
    subgraph "Eazfuscator.NET String Decryption"
        A["Find String Type"] --> B["Find String Method"]
        B --> C["Find Constants & Keys"]
        C --> D["Find Encrypted Resource"]
        D --> E["Initialize Decrypter"]
        E --> F["Decrypt String When Called<br>with integer parameter"]
        
        F --> G{"Has RLD Flag?"}
        G -->|Yes| H["Run-Length Decompression"]
        G -->|No| I["Skip Decompression"]
        
        H --> J{"Has Bytes Flag?"}
        I --> J
        
        J -->|Yes| K["Convert bytes to string directly"]
        J -->|No| L["Decode as Unicode"]
    end
```

The `StringDecrypter` class detects different versions of Eazfuscator.NET and adapts its approach accordingly:

| Feature | v3.2- | v3.3+ | v5.0+ |
|---------|-------|-------|-------|
| Key Storage | Fixed fields | Multiple fields with XOR | Nested types with streams |
| Dynamic Code | Simple | Uses Dynocode iterator | Enhanced Dynocode |
| Method Attributes | Public, Synchronized | Assembly, NoInlining | Private helpers + public methods |
| Decryption Logic | Basic XOR + RLD | Complex multi-stage | Uses helper methods |

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:111-137](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:111-137), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-504](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-504), [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:31-41](de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:31-41)

#### Key Detection Process

The decryption requires several keys and parameters:

1. Short keys (`s1`, `s2`, `s3`) - Used for initial XOR operations
2. Integer keys (`i1`, `i3`, `i4`, `i5`, `i6`) - Used in offset calculations and XOR operations
3. Magic constant - Generated using a complex algorithm
4. Flags - Control the decryption process

These are detected using a combination of pattern matching and static analysis of the decrypter method.

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:673-683](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:673-683), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:327-364](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:327-364)

#### Decryption Algorithm

The actual decryption in Eazfuscator.NET follows these steps:

1. Calculate the offset in the resource using `magic1 ^ i3 ^ value ^ i6`
2. Extract the key data (either stored or generated)
3. Read the flags to determine decryption steps
4. Read the encrypted bytes
5. Apply the decryption transform using the key
6. Apply additional transforms (public key based XOR if needed)
7. Decompress the data if the RLD flag is set
8. Convert the bytes to a string according to the appropriate encoding

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-504](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-504), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:506-534](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:506-534)

### CryptoObfuscator String Decryption

CryptoObfuscator uses a simpler approach:

1. It stores a single type with a method that takes an integer parameter
2. The encrypted strings are stored in an embedded resource
3. The resource is usually encrypted (handled by the ResourceDecrypter)
4. Once decrypted, strings are stored in a byte array and extracted using variable-length encoding

```mermaid
flowchart TD
    A["Find String Decrypter Type"] --> B["Find Decrypter Method<br>int -> string"]
    B --> C["Find Resource Name"]
    C --> D["Get Encrypted Resource"]
    D --> E["Decrypt Resource with ResourceDecrypter"]
    E --> F["Store Decrypted Data"]
    F --> G["Extract String by Index<br>using variable-length integers"]
```

The decryption is much more straightforward, primarily involving:

1. Finding the right offset in the decrypted data
2. Reading the string length as a variable-length integer
3. Extracting the string data using Unicode encoding

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:86-89](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:86-89), [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:91-126](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:91-126)

## Detection Patterns

To find string decrypters, de4dot looks for specific patterns that are unique to each obfuscator.

### Eazfuscator.NET Detection

```mermaid
flowchart TD
    A["Examine Types in Module"] --> B{"Has String Decrypt Method?<br>(String, int)"}
    B -->|Yes| C{"Has BinaryReader Field?"}
    C -->|Yes| D{"Has Dictionary Field?"}
    D -->|Yes| E{"Is Stream or Resource Referenced?"}
    E -->|Yes| F["Found Eazfuscator Decrypter"]
```

Key characteristics:
- A method that returns a string and takes an int parameter
- Field of type Dictionary<int, string> for caching
- Field of type BinaryReader for reading the resource
- References to Assembly.GetManifestResourceStream

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:111-137](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:111-137), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:193-210](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:193-210)

### CryptoObfuscator Detection

```mermaid
flowchart TD
    A["Examine Types in Module"] --> B{"Is Type Non-Public?"}
    B -->|Yes| C{"Has Single Byte[] Field?"}
    C -->|Yes| D{"Has Method(int) → string?"}
    D -->|Yes| E{"Has 2-3 Methods Total?"}
    E -->|Yes| F["Found CryptoObfuscator Decrypter"]
```

Key characteristics:
- Non-public type
- Single field of type byte[]
- 2-3 methods including one that takes an int parameter and returns a string

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:91-126](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:91-126)

## Integration with Deobfuscator

The final step is integrating the string decrypter with the main deobfuscation pipeline. This happens in the `DeobfuscateBegin` method of the deobfuscator:

```mermaid
flowchart TD
    A["DeobfuscateBegin()"] --> B["Find & Initialize StringDecrypter"]
    B --> C["Add to StaticStringInliner"]
    C --> D["Mark StringDecrypterTypes for Removal"]
```

The `StaticStringInliner` then replaces calls to the decryption method with the actual string literals during the method deobfuscation phase.

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:98-105](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:98-105), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:137-142](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:137-142)

## Special Cases

### VM Code and String Decryption Bug

Eazfuscator.NET has a bug when both VM and string encryption features are enabled. The string decrypter initialization code fails when called from VM code through MethodBase.Invoke(). de4dot implements a workaround:

1. Create a new type and method
2. Add code to call the string decrypter once
3. Add a call to this method in the module constructor
4. This ensures the string decrypter is initialized before any VM code runs

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:156-196](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:156-196)

### Version-Specific Handling

de4dot includes a comprehensive version detection system for Eazfuscator.NET:

```mermaid
flowchart TD
    A["Analyze Decrypter Signatures"] --> B{"Check Field & Local Types"}
    B --> C{"Check Method Attributes"}
    C --> D{"Check MaxStack Value"}
    D --> E{"Check Exception Handlers"}
    E --> F["Determine Version"]
```

This allows the deobfuscator to adapt its behavior to the specific version of the obfuscator, which is important since the encryption and obfuscation techniques change between versions.

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:27-1127](de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:27-1127)

## Summary

The string decryption system in de4dot is a complex but effective solution for recovering encrypted strings from obfuscated .NET assemblies. It uses pattern matching to identify different obfuscators, specialized logic to extract decryption keys and parameters, and static emulation to recover the original strings without executing the code.

The system is extensible by design, allowing for new obfuscators to be supported by implementing additional decrypters following the same pattern.

---

# Page: Method Decryption

# Method Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/MaxtoCode/CryptDecrypter.cs](de4dot.code/deobfuscators/MaxtoCode/CryptDecrypter.cs)
- [de4dot.code/deobfuscators/MaxtoCode/Decrypter6.cs](de4dot.code/deobfuscators/MaxtoCode/Decrypter6.cs)
- [de4dot.code/deobfuscators/MaxtoCode/DecrypterInfo.cs](de4dot.code/deobfuscators/MaxtoCode/DecrypterInfo.cs)
- [de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs](de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MaxtoCode/EncryptionInfos.cs](de4dot.code/deobfuscators/MaxtoCode/EncryptionInfos.cs)
- [de4dot.code/deobfuscators/MaxtoCode/MainType.cs](de4dot.code/deobfuscators/MaxtoCode/MainType.cs)
- [de4dot.code/deobfuscators/MaxtoCode/McKey.cs](de4dot.code/deobfuscators/MaxtoCode/McKey.cs)
- [de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs](de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/MaxtoCode/PeHeader.cs](de4dot.code/deobfuscators/MaxtoCode/PeHeader.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/NativeImageUnpacker.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/NativeImageUnpacker.cs)

</details>



## Purpose and Scope

This page documents how de4dot identifies and decrypts methods that have been encrypted by various .NET obfuscators. Method encryption is an advanced obfuscation technique where the method body (IL code) is encrypted and only decrypted at runtime. This document explains the architecture of de4dot's method decryption framework and how it handles different obfuscation tools. For information about string decryption, see [String Decryption](#4.1).

## Overview of Method Encryption Techniques

Obfuscators typically encrypt method bodies using one of two approaches:

1. **JIT Hooking** - Hooks the CLR's Just-In-Time compiler to decrypt methods right before execution
2. **Memory Patching** - Decrypts methods during assembly loading and patches them in memory

```mermaid
flowchart TB
    subgraph "Method Encryption Techniques"
        direction TB
        A["Original Method Body"] --> B["Encryption"]
        B --> C["Encrypted Method Body in Assembly"]
        
        C --> D["JIT Hook Approach"]
        C --> E["Memory Patching Approach"]
        
        D --> F["CLR JIT Compiler Hook"]
        F --> G["Decrypt Method on Demand"]
        G --> H["Execute Decrypted Method"]
        
        E --> I["Load-time Decryption"]
        I --> J["Patch Memory with Decrypted Method"]
        J --> K["Execute Method Normally"]
    end
```

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs]()

## Method Decryption Framework

De4dot contains a modular framework for handling method decryption. The base infrastructure is defined in `MethodsDecrypterBase`, with obfuscator-specific implementations.

```mermaid
classDiagram
    class MethodsDecrypterBase {
        <<abstract>>
        #ModuleDefMD module
        #ISimpleDeobfuscator simpleDeobfuscator
        #MethodDef initMethod
        #MethodDef decryptMethod
        #byte[] methodsData
        +bool Detected
        +TypeDef Type
        +Find()
        #abstract bool CheckType(TypeDef, MethodDef)
        +abstract bool GetRevisionRange(out minRev, out maxRev)
    }
    
    class JitMethodsDecrypter {
        -MethodDef compileMethod
        -MethodDef hookConstructStr
        -MethodDataIndexes methodDataIndexes
        -ConfuserVersion version
        +Initialize()
        +Decrypt(peImage, fileData, ref dumpedMethods)
    }
    
    class MemoryMethodsDecrypter {
        -ConfuserVersion version
        +Initialize()
        +Decrypt(peImage, fileData)
    }
    
    class DotNetReactorMethodsDecrypter {
        -EncryptedResource encryptedResource
        -Dictionary tokenToNativeMethod
        -bool HasNativeMethods
        +Decrypt(peImage, simpleDeobfuscator, ref dumpedMethods)
    }
    
    class MaxtoCodeMethodsDecrypter {
        -McKey mcKey
        -PeHeader peHeader
        -Dictionary infos
        +Decrypt(ref dumpedMethods)
    }
    
    MethodsDecrypterBase <|-- JitMethodsDecrypter
    MethodsDecrypterBase <|-- MemoryMethodsDecrypter
```

Sources: [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs:30-92](), [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:30-70](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:30-98](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs:31-89]()

## Detection Process

De4dot detects encrypted methods by examining the static constructor (`cctor`) of modules and identifying calls to initialization methods of the obfuscator's decryption system. Each obfuscator has specific patterns and signatures that de4dot looks for.

```mermaid
flowchart TD
    A["Find Module Static Constructor <clinit>"] --> B["Examine Called Methods"]
    B --> C{"Check for Method\nDecryption Pattern"}
    C -->|"Not Found"| D["Try Next Method"]
    D --> B
    C -->|"Found"| E["Initialize Method Decrypter"]
    E --> F["Extract Decryption Keys"]
    F --> G["Locate Encrypted Methods"]
```

Sources: [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs:57-83](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs:60-93]()

## Decryption Keys Extraction

A critical part of method decryption is extracting the decryption keys from the obfuscated assembly. These keys are used in the original program to decrypt the methods at runtime, and de4dot needs to extract them to perform the same decryption.

### Key Extraction Methods

De4dot employs several techniques to extract decryption keys:

1. **Pattern Matching** - Searches for specific instruction patterns that use the keys
2. **Static Analysis** - Analyzes the control flow to find key initialization
3. **Constant Extraction** - Identifies constant values used as keys in the decryption routine

```mermaid
flowchart LR
    subgraph "Key Extraction Process"
        direction LR
        A["Deobfuscate\nInitialization Method"] --> B["Search for Key\nInstruction Patterns"]
        B --> C["Extract Integer\nConstants"]
        C --> D["Validate Keys\nUsing Known Patterns"]
        D --> E["Store Keys for\nDecryption"]
    end
```

Sources: [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs:98-213](), [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:201-256]()

## Obfuscator-Specific Implementations

De4dot contains specialized decryption implementations for various obfuscators. Here are the main implementations:

### Confuser Method Decryption

Confuser has two approaches to method encryption that de4dot handles:

1. **JIT Method Decryption**
   - Hooks the JIT compiler to decrypt methods before execution
   - Detects multiple versions of Confuser (v1.7 to v1.9)
   - Uses complex key schemes that vary by version

2. **Memory Method Decryption**
   - Decrypts methods at load time and patches memory
   - Used in older Confuser versions (v1.4 to v1.7)

```mermaid
flowchart TD
    A["Detect Confuser Version"] --> B{"Determine\nDecryption Type"}
    B -->|"JIT Hooking"| C["JitMethodsDecrypter"]
    B -->|"Memory Patching"| D["MemoryMethodsDecrypter"]
    
    C --> E["Find Method Data Resource"]
    C --> F["Extract Decryption Keys"]
    C --> G["Decrypt Method Bodies"]
    
    D --> H["Find Method Data Resource"]
    D --> I["Extract Decryption Keys"]
    D --> J["Locate Encrypted Methods"]
    D --> K["Patch Method Bodies"]
```

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:250-593](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:260-451](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:250-290]()

### .NET Reactor Method Decryption

.NET Reactor uses an encrypted resource to store the method body data. The decryption process involves:

1. Locating the encrypted resource and initialization method
2. Extracting decryption keys
3. Decrypting the resource containing method data
4. Patching the method bodies in the assembly

.NET Reactor also supports native method encryption for enhanced protection.

```mermaid
flowchart TD
    A["Locate Encrypted Resource"] --> B["Initialize Resource Decrypter"]
    B --> C["Decrypt Method Data Resource"]
    C --> D{"Check Method\nEncryption Mode"}
    
    D -->|"Standard Mode"| E["Patch Method Bodies\nin Memory"]
    D -->|"JIT Hook Mode"| F["Handle JIT-hooked Methods"]
    D -->|"Native Methods"| G["Decrypt Native Methods"]
    
    E --> H["Update Method RVAs"]
    F --> I["Extract Method Body Info"]
    G --> J["Save Native Method Data"]
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs:112-209](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:250-290]()

### MaxtoCode Method Decryption

MaxtoCode has a sophisticated method encryption scheme that varies across versions. The decryption process involves:

1. Finding the main obfuscation type
2. Extracting version-specific decryption keys and information
3. Using the appropriate decryption algorithm based on version
4. Reconstructing the method bodies

```mermaid
flowchart TD
    A["Identify MaxtoCode Version"] --> B["Extract McKey Data"]
    B --> C["Initialize PE Header Info"]
    C --> D["Decrypt Methods Data"]
    D --> E["Extract Method Info from Data"]
    E --> F["Apply Version-Specific Decryption"]
    F --> G["Restore Method Bodies"]
```

Sources: [de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs:30-100](), [de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs:81-94]()

## Method Decryption Integration

Once methods are decrypted, they need to be reintegrated into the assembly. This involves:

1. Creating a `DumpedMethod` structure with the decrypted method body
2. Updating method metadata (max stack, locals, etc.)
3. Replacing encrypted method bodies with decrypted ones
4. Fixing up any references or proxy calls

```mermaid
flowchart TB
    subgraph "Decryption System"
        A["Invoke Method Decrypter"] --> B["Get Decrypted Methods"]
        B --> C["Create DumpedMethods Collection"]
    end
    
    subgraph "Deobfuscator Core"
        C --> D["Update Module with\nDecrypted Methods"]
        D --> E["Reload Module if Needed"]
        E --> F["Continue Deobfuscation Process"]
    end
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:250-302](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:403-434]()

## Handling Multiple Versions

A key challenge in method decryption is supporting multiple versions of each obfuscator. De4dot handles this through:

1. Version detection based on patterns and constants
2. Version-specific decryption routines
3. Maintaining a mapping of version identifiers to decryption algorithms

### Version Detection Example for Confuser

The version detection is often sophisticated, looking at various aspects of the code to determine the exact version:

```mermaid
flowchart TD
    A["Examine Instruction Patterns"] --> B["Check Resource Structure"]
    B --> C["Extract Magic Numbers"]
    C --> D{"Compare with Known\nVersion Signatures"}
    D -->|"Found Match"| E["Set Version and\nDecryption Method"]
    D -->|"No Match"| F["Try Alternative\nSignatures"]
    F --> D
```

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:80-117](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:55-96](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:234-370]()

## Method Decryption Implementation Comparison

The following table compares the method decryption approaches of the main supported obfuscators:

| Obfuscator | Decryption Approach | Key Mechanism | Version Detection | Special Features |
|------------|---------------------|---------------|-------------------|-----------------|
| Confuser JIT | JIT hooking | Multiple XOR keys | Pattern matching | Uses LZMA compression, AES encryption in newer versions |
| Confuser Memory | Memory patching | Multiple XOR keys | Pattern & constant matching | Supports rijndael encryption |
| .NET Reactor | Resource decryption | AES/custom algorithm | PE timestamps & patterns | Native method support |
| MaxtoCode | Complex segment decryption | Sophisticated key system | Magic values | Version-specific decryption algorithms |

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs](), [de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs]()

## Decryption Process Flow

The overall method decryption process in de4dot follows this general flow:

```mermaid
flowchart TD
    A["Load Obfuscated Module"] --> B["Detect Obfuscator Type"]
    B --> C["Initialize Appropriate Decrypter"]
    C --> D["Extract Decryption Keys"]
    D --> E["Locate Encrypted Methods"]
    E --> F["Decrypt Method Bodies"]
    F --> G["Create DumpedMethods Collection"]
    G --> H["Update Module with Decrypted Methods"]
    H --> I["Reload Module if Necessary"]
    
    subgraph "Post-Decryption Processing"
        I --> J["Fix Proxy Calls"]
        J --> K["Restore Control Flow"]
        K --> L["Continue Deobfuscation"]
    end
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:250-342](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:403-434]()

## Challenges in Method Decryption

Method decryption in de4dot faces several challenges:

1. **Version Variations** - Each obfuscator version may use different encryption algorithms and keys
2. **Anti-Debugging Measures** - Obfuscators often include checks to prevent analysis
3. **Complex Key Derivation** - Keys may be derived through complex algorithms
4. **Native Code Integration** - Some obfuscators use native code for enhanced protection
5. **Metadata Manipulation** - Obfuscated assemblies often have manipulated metadata

The de4dot approach addresses these challenges through careful reverse engineering of each obfuscator version and implementing counterparts to their decryption routines.

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs]()

## Conclusion

Method decryption is a critical component of de4dot's deobfuscation capabilities. By extracting decryption keys and implementing version-specific decryption routines, de4dot can restore encrypted method bodies to their original form, making the code analyzable and more readable. The modular architecture allows for supporting multiple obfuscators and their various versions while maintaining a consistent deobfuscation framework.

---

# Page: Resource Decryption

# Resource Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs](de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs](de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs](de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs](de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs](de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs](de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs)
- [de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs](de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs)

</details>



## Overview

Resource decryption is a critical component in the de4dot deobfuscation pipeline that handles encrypted resources embedded within obfuscated .NET assemblies. Obfuscators often encrypt resources to prevent easy access to embedded files, strings, and other assets. This page documents the resource decryption system in de4dot, focusing on how it identifies and decrypts various types of encrypted resources. For information about string decryption specifically, see [String Decryption](#4.1).

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:1-35]()

## Architecture

The resource decryption subsystem works as a specialized service within the deobfuscation pipeline, typically invoked after module decryption but before proxy call fixing and control flow restoration.

### Resource Decryption Process

```mermaid
flowchart TD
    Start["Start Decryption"] --> DetectDec["Detect Resource Decrypter"]
    DetectDec --> |"Found"| InitHeader["Initialize Header Info"]
    DetectDec --> |"Not Found"| End["No Resources to Decrypt"]
    
    InitHeader --> ReadFlags["Read Encryption Flags"]
    ReadFlags --> CheckDES{"DES\nEncrypted?"}
    
    CheckDES --> |"Yes"| DecDES["Decrypt with DES"]
    CheckDES --> |"No"| CheckDeflate
    DecDES --> CheckDeflate{"Deflate\nCompressed?"}
    
    CheckDeflate --> |"Yes"| Decompress["Decompress Data"]
    CheckDeflate --> |"No"| CheckBitwise
    Decompress --> CheckBitwise{"Bitwise NOT\nEncrypted?"}
    
    CheckBitwise --> |"Yes"| DecBitwise["Apply Bitwise NOT"]
    CheckBitwise --> |"No"| Return
    DecBitwise --> Return["Return Decrypted Data"]
    
    Return --> End
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:320-405]()

## Detection and Initialization

The resource decryption system begins by identifying obfuscated resources and the decryption methods specific to the framework type (.NET Desktop, Silverlight, or Compact Framework). The system examines static constructors and methods to find the resource decrypter type.

```mermaid
classDiagram
    class ResourceDecrypter {
        -ModuleDefMD module
        -TypeDef resourceDecrypterType
        -byte desEncryptedFlag
        -byte deflatedFlag
        -byte bitwiseNotEncryptedFlag
        -FrameworkType frameworkType
        +ResourceDecrypter(ModuleDefMD, ISimpleDeobfuscator)
        +Find(ISimpleDeobfuscator)
        -FindDesktopOrCompactFramework()
        -FindDesktopOrCompactFrameworkV1()
        -FindSilverlight()
        -InitializeHeaderInfo(ISimpleDeobfuscator)
        +Decrypt(Stream) byte[]
    }
    
    class StringDecrypter {
        -ModuleDefMD module
        -TypeDef stringDecrypterType
        +Initialize(ResourceDecrypter)
        +Decrypt(int) string
    }
    
    class ResourceResolver {
        -ModuleDefMD module
        -ResourceDecrypter resourceDecrypter
        +MergeResources() EmbeddedResource
    }
    
    class ConstantsDecrypter {
        -ModuleDefMD module
        +Initialize(ResourceDecrypter)
    }
    
    ResourceDecrypter <-- StringDecrypter: uses
    ResourceDecrypter <-- ResourceResolver: uses
    ResourceDecrypter <-- ConstantsDecrypter: uses
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:44-67](), [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:47-58](), [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs:45-46](), [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs:90-104]()

### Framework-Specific Detection

The resource decrypter must identify the correct decrypter implementation based on the .NET framework used in the assembly, as different obfuscation techniques may be used for different frameworks:

| Framework Type | Detection Method | Characteristics |
|----------------|------------------|-----------------|
| Desktop | `FindDesktopOrCompactFramework()` | Checks for types like System.IO.MemoryStream, looks for specific static constructor patterns |
| Desktop (v1) | `FindDesktopOrCompactFrameworkV1()` | Examines local variables including System.Security.Cryptography.DESCryptoServiceProvider |
| Silverlight | `FindSilverlight()` | Looks for specific local variable types and lack of fields |
| Compact Framework | Similar to Desktop with specific checks | Shares detection logic with Desktop but has special handling |

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:50-67](), [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:74-168]()

## Decryption Mechanisms

The `ResourceDecrypter` supports several encryption methods commonly used by obfuscators, particularly CryptoObfuscator:

### 1. Encryption Flags

The resource decryption logic begins by reading encryption flags from the resource data:

```
byte flags = (byte)sourceStream.ReadByte();
if (flipFlagsBits)
    flags = (byte)~flags;
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:330-332]()

### 2. DES Encryption

When the DES encryption flag is set, the system:
1. Reads the initialization vector (IV) from the resource stream
2. Retrieves the key (either from the resource or from the assembly's public key token)
3. Creates a DES decryptor and decrypts the data

```
if ((flags & desEncryptedFlag) != 0) {
    var memStream = new MemoryStream((int)resourceStream.Length);
    using (var provider = new DESCryptoServiceProvider()) {
        var iv = new byte[8];
        sourceStream.Read(iv, 0, 8);
        provider.IV = iv;
        provider.Key = GetKey(sourceStream);
        
        using (var transform = provider.CreateDecryptor()) {
            // Decrypt data in blocks
        }
    }
}
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:342-365]()

### 3. Deflate Compression

If the data is compressed using the deflate algorithm:

```
if ((flags & deflatedFlag) != 0) {
    var memStream = new MemoryStream((int)resourceStream.Length);
    sourceStream.Position = sourceStreamOffset;
    using (var inflater = new DeflateStream(sourceStream, CompressionMode.Decompress)) {
        // Decompress data
    }
}
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:367-382]()

### 4. Bitwise NOT Encryption

A simple but effective obfuscation technique that applies the bitwise NOT operator to each byte:

```
if ((flags & bitwiseNotEncryptedFlag) != 0) {
    var memStream = new MemoryStream((int)resourceStream.Length);
    sourceStream.Position = sourceStreamOffset;
    for (int i = sourceStreamOffset; i < sourceStream.Length; i++)
        memStream.WriteByte((byte)~sourceStream.ReadByte());
}
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:384-393]()

## Integration with Other Components

The resource decryption system integrates with several other components of de4dot:

### String Decryption

The string decrypter uses the resource decrypter to decrypt string resources:

```
public void Initialize(ResourceDecrypter resourceDecrypter) {
    if (decryptedData != null || stringDecrypterType == null)
        return;

    var resourceName = GetResourceName();
    stringResource = DotNetUtils.GetResource(module, resourceName) as EmbeddedResource;
    if (stringResource == null)
        return;
    
    decryptedData = resourceDecrypter.Decrypt(stringResource.CreateReader().AsStream());
}
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:47-58]()

### Resource Resolver

The resource resolver uses the resource decrypter to decrypt and merge embedded resources:

```
public EmbeddedResource MergeResources() {
    if (mergedIt)
        return null;

    var resource = DotNetUtils.GetResource(module, GetResourceNames()) as EmbeddedResource;
    if (resource == null)
        return null;

    DeobUtils.DecryptAndAddResources(module, resource.Name.String, 
        () => resourceDecrypter.Decrypt(resource.CreateReader().AsStream()));
    mergedIt = true;
    return resource;
}
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs:64-75]()

### Constants Decrypter

The constants decrypter also relies on the resource decrypter to decrypt constants data:

```
public void Initialize(ResourceDecrypter resourceDecrypter) {
    if (decrypterType == null)
        return;

    var cctor = decrypterType.FindStaticConstructor();
    encryptedResource = CoUtils.GetResource(module, DotNetUtils.GetCodeStrings(cctor));

    constantsData = resourceDecrypter.Decrypt(encryptedResource.CreateReader().AsStream());
}
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs:90-104]()

## Resource Decryption in the Deobfuscation Pipeline

```mermaid
flowchart TD
    subgraph "Deobfuscation Pipeline"
        ModuleDec["Module Decryption"] --> ResDec["Resource Decryption"]
        ResDec --> StringDec["String Decryption"]
        ResDec --> ConstDec["Constants Decryption"]
        StringDec --> ProxyFix["Proxy Call Fixing"]
        ConstDec --> ProxyFix
        ProxyFix --> CFRestore["Control Flow Restoration"]
    end
    
    subgraph "Resource Decryption Internals"
        Find["Find Decrypter Type"] --> DetectFlags["Detect Encryption Flags"]
        DetectFlags --> DecryptRes["Apply Decryption Methods"]
        DecryptRes --> DecompressRes["Decompress if needed"]
        DecompressRes --> ReturnData["Return Decrypted Data"]
    end
    
    ResDec -.-> Find
    ReturnData -.-> StringDec
    ReturnData -.-> ConstDec
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:320-405]()

## Supported Obfuscators

While the resource decryption system is primarily designed for CryptoObfuscator, the techniques apply to various obfuscators with similar resource encryption methods. The system detects the specific decryption method based on the obfuscator's patterns.

| Obfuscator | Encryption Methods | Specific Handling |
|------------|-------------------|-------------------|
| CryptoObfuscator | DES, Deflate, Bitwise NOT | Primary focus, detects special patterns based on framework |
| SmartAssembly | Custom string encoding | Limited support via StringDecrypter |
| Others | Various | Generic detection mechanisms may apply |

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:20-28](), [de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs:25-69]()

## Resource Decryption Context

The following table illustrates how the resource decrypter identifies encryption information:

| Encryption Flag | Description | Used In |
|-----------------|-------------|---------|
| desEncryptedFlag | Indicates DES encryption | Desktop and Compact Framework |
| deflatedFlag | Indicates deflate compression | Desktop |
| bitwiseNotEncryptedFlag | Indicates bitwise NOT encryption | Silverlight |
| skipBytes | Number of bytes to skip before flags | All frameworks |
| flipFlagsBits | Whether to flip flag bits | Some obfuscation versions |

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:32-42](), [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:170-263]()

## Conclusion

The resource decryption system is a fundamental component of de4dot's deobfuscation capabilities, enabling the extraction and utilization of encrypted resources embedded within obfuscated assemblies. It supports multiple encryption and compression techniques commonly used by obfuscators, and integrates with other components such as string decryption and constants decryption to provide comprehensive deobfuscation of .NET assemblies.

---

# Page: Proxy Call Fixing

# Proxy Call Fixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/Confuser/AntiDebugger.cs](de4dot.code/deobfuscators/Confuser/AntiDebugger.cs)
- [de4dot.code/deobfuscators/Confuser/AntiDumping.cs](de4dot.code/deobfuscators/Confuser/AntiDumping.cs)
- [de4dot.code/deobfuscators/Confuser/ConfuserUtils.cs](de4dot.code/deobfuscators/Confuser/ConfuserUtils.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterUtils.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterUtils.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV15.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV15.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV17.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV17.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV18.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV18.cs)
- [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs](de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs)
- [de4dot.code/deobfuscators/Confuser/ResourceDecrypter.cs](de4dot.code/deobfuscators/Confuser/ResourceDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/VersionDetector.cs](de4dot.code/deobfuscators/Confuser/VersionDetector.cs)
- [de4dot.code/deobfuscators/Confuser/x86Emulator.cs](de4dot.code/deobfuscators/Confuser/x86Emulator.cs)

</details>



Proxy Call Fixing is a deobfuscation technique in de4dot that restores direct method calls from obfuscated code produced by various versions of the Confuser obfuscator. Confuser replaces direct method calls with proxy delegates, making the code harder to understand and reverse engineer. This module detects and converts these proxy calls back to their original direct method invocations, significantly improving code readability.

For information about general string decryption techniques, see [String Decryption](#4.1), and for resource decryption, see [Resource Decryption](#4.3).

## 1. Understanding Proxy Call Obfuscation

When Confuser obfuscates a .NET application, one key technique it employs is proxy call obfuscation. Instead of direct method calls like:

```csharp
result = SomeMethod(arg1, arg2);
```

Confuser transforms this into an indirect call through a delegate:

```csharp
result = someDelegate(arg1, arg2);
```

The delegate is initialized in the module's static constructor (`<Module>::.cctor`), and the information about which method it actually calls is encrypted and hidden within the field names, field metadata, or other storage mechanisms, depending on the Confuser version.

### Proxy Call Obfuscation Technique

```mermaid
flowchart TD
    subgraph "Original Code"
        A["Method.Call(args)"]
    end
    
    subgraph "Obfuscated Code"
        B["static delegate field"]
        C["field(args)"]
    end
    
    subgraph "Hidden Data"
        D["Encrypted method reference"]
        E["Call type info (Call/Callvirt/Newobj)"]
    end
    
    A -->|"Replaced by"| C
    B -->|"Initialized with"| D
    B -->|"Stores"| E
    B -->|"Points to"| C
```

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:28-111](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:153-161]()

## 2. ProxyCallFixer Architecture

The `ProxyCallFixer` class manages the detection and restoration of proxy calls. It inherits from a base class `ProxyCallFixer2` and implements interfaces `IVersionProvider` and `IDisposable`.

```mermaid
classDiagram
    class ProxyCallFixer2 {
        <<base class>>
        #bool ProxyCallIsObfuscated
        #IEnumerable~DelegateInfo~ FindDelegateInfos
        #FindDelegateCreatorMethods()
        #Add(method, delegateInfo)
    }
    
    class IVersionProvider {
        <<interface>>
        +GetRevisionRange(out minRev, out maxRev)
    }
    
    class ProxyCallFixer {
        -methodToInfo: MethodDefAndDeclaringTypeDict~ProxyCreatorInfo~
        -fieldToMethods: FieldDefAndDeclaringTypeDict~List~MethodDef~~
        -confuserVersion: ConfuserVersion
        -x86emu: X86Emulator
        +FindDelegateCreator()
        +Find()
        -GetCallInfo()
        -DecryptFieldName()
    }
    
    class ProxyCreatorInfo {
        +creatorMethod: MethodDef
        +proxyCreatorType: ProxyCreatorType
        +version: ConfuserVersion
        +magic: uint
        +nativeMethod: MethodDef
        +callvirtChar: ushort
    }
    
    class DelegateInitInfo {
        +data: byte[]
        +field: FieldDef
        +creatorMethod: MethodDef
    }
    
    ProxyCallFixer2 <|-- ProxyCallFixer
    IVersionProvider <|.. ProxyCallFixer
    ProxyCallFixer *-- ProxyCreatorInfo
    ProxyCallFixer *-- DelegateInitInfo
```

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:29-146](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:76-108]()

### Key Components

1. **ProxyCreatorInfo**: Stores information about methods that create delegate proxies, including:
   - The creator method reference
   - The proxy type (Call/Callvirt or Newobj)
   - The Confuser version
   - Magic values used in decryption 
   - References to native methods for obfuscations using native code

2. **DelegateInitInfo**: Contains information about delegate field initialization:
   - The field reference
   - The creator method that initializes the delegate
   - Encrypted data (for some versions)

3. **Version Enumeration**: The `ConfuserVersion` enum defines supported Confuser versions, from early v1.0 to recent v1.9.

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:39-68](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:70-75](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:94-108]()

## 3. Proxy Call Detection Process

The proxy call fixing process comprises several steps:

```mermaid
flowchart TB
    A["FindDelegateCreator()"] --> B["Find delegate creator methods"]
    B --> C["Detect Confuser version"]
    C --> D["Find delegate initialization fields"]
    D --> E["Find()"]
    E --> F["Match delegate fields to proxy methods"]
    F --> G["Decrypt method references"]
    G --> H["Create DelegateInfo objects"]
    H --> I["Replace proxy calls"]
    
    subgraph "Version Detection"
        C1["Check method signatures"]
        C2["Analyze instruction patterns"]
        C3["Find magic values"]
        C4["Find native methods"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:463-553](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:914-961]()

### Detection Phase

The detection starts with `FindDelegateCreator()`, which searches for methods that create delegates. These methods typically have distinctive characteristics:

1. Static assembly-visible methods in the module type
2. Have specific parameter signatures
3. Contain instruction patterns unique to delegate creation

Once identified, these methods are analyzed to determine the Confuser version being used.

### Version Detection

The version detection is crucial because each Confuser version uses different techniques for proxy call obfuscation. The system analyzes:

- Method signatures
- Instruction patterns (like calls to specific methods)
- Magic values used in encryption
- Native method usage (in later versions)

The detected version is stored in the `version` field and determines which decryption approach to use.

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:463-553](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:535-552](). [de4dot.code/deobfuscators/Confuser/VersionDetector.cs:24-136]()

## 4. Proxy Call Decryption

After detection, the system proceeds to decrypt the proxy call information. This process varies significantly based on the detected Confuser version:

### 4.1. Early Versions (v1.0)

For early versions like v1.0 r42915 and v1.0 r42919, the method information is stored as encrypted data in strings:

```mermaid
flowchart LR
    A["Read encrypted data"] --> B["Decrypt assembly reference"]
    B --> C["Decrypt method token"]
    C --> D["Determine if Call or Callvirt"]
    D --> E["Create method reference"]
```

The system:
1. Reads the encrypted data from delegate field initialization
2. Extracts assembly reference information
3. Decrypts the method token
4. Determines whether to use Call or Callvirt opcode
5. Creates a reference to the actual method

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:263-281](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:434-449]()

### 4.2. Middle Versions (v1.0 r48717 - v1.4)

In these versions, Confuser stored the method information in the field names:

```mermaid
flowchart LR
    A["Read field name"] --> B["Extract token from field name characters"]
    B --> C["Use magic value to decrypt token"]
    C --> D["Check callvirt indicator"]
    D --> E["Resolve method reference"]
```

The system:
1. Extracts values from specific characters in the field name
2. Uses a magic value (detected earlier) to decrypt the method token
3. Checks for a callvirt indicator (typically a special character in field name)
4. Resolves the method reference

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:284-318](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:319-336]()

### 4.3. Later Versions (v1.4 r58857 and up)

Later versions used more sophisticated techniques:

```mermaid
flowchart LR
    A["Decrypt field name"] --> B["Extract token and call type"]
    B --> C["Apply magic value"]
    C --> D["Handle native method calls if present"]
    D --> E["Resolve method reference"]
```

For the newest versions (v1.8+), the process involves:
1. Reading metadata blob information
2. Using an X86 emulator for native code obfuscation
3. Applying multiple layers of decryption

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:344-395](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:384-392]()

## 5. Native Method Support

From version 1.7 onward, Confuser started using native methods for additional obfuscation. The `ProxyCallFixer` includes an `X86Emulator` to handle these cases:

```mermaid
flowchart LR
    A["Detect native method"] --> B["Extract method RVA"]
    B --> C["Initialize X86Emulator"]
    C --> D["Emulate native code"]
    D --> E["Extract real method token"]
```

The native code emulation:
1. Detects if a native method is used in the proxy creation
2. Sets up the X86Emulator with the file data
3. Emulates the execution of the native method with the appropriate arguments
4. Extracts the real method token from the emulation result

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:373-378](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:749-771](). [de4dot.code/deobfuscators/Confuser/x86Emulator.cs:26-298]()

## 6. Proxy Call Replacement

Once all the information is gathered, the system creates `DelegateInfo` objects for each proxy delegate, which include:
- The field that holds the delegate
- The actual method being called
- The appropriate opcode (Call, Callvirt, or Newobj)

These `DelegateInfo` objects are then used by the deobfuscation pipeline to replace proxy calls with direct method calls.

### Types of Proxy Calls

The system supports three types of proxy calls:

| ProxyCreatorType | Description | Opcode Used |
|-----------------|-------------|------------|
| CallOrCallvirt  | Regular method calls | `Call` or `Callvirt` |
| Newobj          | Object creation | `Newobj` |
| None            | Not a proxy call | N/A |

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:70-75](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:407-419](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:451-460]()

## 7. Version History Support

The `ProxyCallFixer` supports a wide range of Confuser versions, with specific handling for each:

```mermaid
flowchart TB
    A["Confuser Versions"] --> B["v1.0 (r42915+)"]
    A --> C["v1.0-v1.3 (r48717-r55604)"]
    A --> D["v1.4 (r58564-r58857+)"]
    A --> E["v1.7+ (r73740+)"]
    A --> F["v1.8+ (r75367+)"]
    A --> G["v1.9+ (r78963+)"]
    
    B --> B1["Early string-based encryption"]
    C --> C1["Field name encoding"]
    D --> D1["Base64 field name encoding"]
    E --> E1["Adds native method support"]
    F --> F1["Metadata blob usage"]
    G --> G1["Adds newobj proxy support"]
```

The version detection mechanism uses instruction patterns, API calls, and constants to determine which version of Confuser was used, then applies the appropriate decryption method.

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:39-67](). [de4dot.code/deobfuscators/Confuser/VersionDetector.cs:24-136]()

## 8. Integration With Deobfuscation Pipeline

The `ProxyCallFixer` integrates with the overall deobfuscation process:

```mermaid
flowchart LR
    A["Deobfuscator"] --> B["Detect Confuser"]
    B --> C["Initialize ProxyCallFixer"]
    C --> D["FindDelegateCreator()"]
    D --> E["Find()"]
    E --> F["Process all methods"]
    F --> G["Replace delegate calls with direct calls"]
```

The proxy call fixing is an essential step in the Confuser deobfuscation process, working alongside other components like string decryption and resource decryption to restore the original code's functionality and readability.

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:153-161](). [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:914-961]()

## Summary

The Proxy Call Fixing system in de4dot is a sophisticated component that:

1. Detects methods that have been obfuscated with Confuser's proxy delegate technique
2. Identifies which specific version of Confuser was used
3. Decrypts the information about the real methods being called
4. Recreates the direct method calls, restoring code readability

It supports a wide range of Confuser versions from v1.0 to v1.9 and handles various techniques, including field name encoding, native method obfuscation, and metadata manipulation.

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:28-1034]()

---

# Page: Control Flow Restoration

# Control Flow Restoration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs](de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/ArrayBlockState.cs](de4dot.code/deobfuscators/DeepSea/ArrayBlockState.cs)
- [de4dot.code/deobfuscators/DeepSea/AssemblyResolver.cs](de4dot.code/deobfuscators/DeepSea/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/DeepSea/CastDeobfuscator.cs](de4dot.code/deobfuscators/DeepSea/CastDeobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs](de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/DsInlinedMethodsFinder.cs](de4dot.code/deobfuscators/DeepSea/DsInlinedMethodsFinder.cs)
- [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs](de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs)
- [de4dot.code/deobfuscators/DeepSea/DsUtils.cs](de4dot.code/deobfuscators/DeepSea/DsUtils.cs)
- [de4dot.code/deobfuscators/DeepSea/FieldsRestorer.cs](de4dot.code/deobfuscators/DeepSea/FieldsRestorer.cs)
- [de4dot.code/deobfuscators/DeepSea/ResolverBase.cs](de4dot.code/deobfuscators/DeepSea/ResolverBase.cs)
- [de4dot.code/deobfuscators/DeepSea/ResourceResolver.cs](de4dot.code/deobfuscators/DeepSea/ResourceResolver.cs)
- [de4dot.code/deobfuscators/DeepSea/StringDecrypter.cs](de4dot.code/deobfuscators/DeepSea/StringDecrypter.cs)

</details>



Control flow restoration is a critical component of the de4dot deobfuscation pipeline that aims to simplify and normalize obfuscated control flow graphs. This page documents how de4dot restores obfuscated control flow patterns to their original, more readable form, with a focus on the DeepSea obfuscator implementation. For related techniques like proxy call fixing, see [Proxy Call Fixing](#4.4).

## Overview of Control Flow Obfuscation

Control flow obfuscation makes code harder to analyze by complicating the natural flow of execution. Common techniques include:

1. Array-based control flow redirection
2. Bogus conditional branches
3. Method proxying and inlining
4. Switch-based dispatch mechanisms

```mermaid
flowchart TD
    subgraph "Control Flow Obfuscation Techniques"
        A["Array-based Dispatch"] --> |"Uses arrays to store<br>control flow targets"| E["Obfuscated Code"]
        B["Bogus Conditionals"] --> |"Adds unreachable or<br>redundant branches"| E
        C["Method Proxying"] --> |"Replaces direct calls<br>with proxy calls"| E
        D["Switch Dispatching"] --> |"Uses switch statements<br>to hide control flow"| E
    end
    
    E --> F["Control Flow<br>Restoration"]
    F --> G["Deobfuscated Code"]
```

Sources: [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs:1-224](), [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs:1-349]()

## Array-based Control Flow Obfuscation

The DeepSea obfuscator commonly uses arrays to obscure control flow. Instead of using direct values or simple conditions, the obfuscated code uses array lookups to determine execution paths. These arrays are typically initialized in the module constructor.

### Array Block State Management

The `ArrayBlockState` class maintains the state of array-based control flow obfuscation:

```mermaid
classDiagram
    class ArrayBlockState {
        -fieldToInfo: FieldDefAndDeclaringTypeDict~FieldInfo~
        +Detected: bool
        +Initialize(ISimpleDeobfuscator)
        +GetFieldInfo(IField): FieldInfo
        +CleanUp(): IEnumerable~FieldDef~
    }
    
    class FieldInfo {
        +elementType: ElementType
        +field: FieldDef
        +arrayInitField: FieldDef
        +array: Array
        +ReadArrayElement(int): uint
    }
    
    ArrayBlockState --> "0..*" FieldInfo: contains
```

Sources: [de4dot.code/deobfuscators/DeepSea/ArrayBlockState.cs:1-231]()

### Array Block Deobfuscation Process

The `ArrayBlockDeobfuscator` class handles the restoration of array-based control flow:

```mermaid
flowchart TD
    A["Start"] --> B["Initialize local-to-info mapping"]
    B --> C["For each block in method"]
    C --> D["For each instruction in block"]
    D --> E{"Is it an array-based<br>control flow pattern?"}
    E -->|"Yes"| F["Replace with direct value"]
    E -->|"No"| G["Continue to next instruction"]
    F --> G
    G --> H{"More instructions?"}
    H -->|"Yes"| D
    H -->|"No"| I{"More blocks?"}
    I -->|"Yes"| C
    I -->|"No"| J["End"]
```

The deobfuscator recognizes several patterns of array-based control flow:

1. **Pattern 1**: Local array load → constant index → element load
2. **Pattern 2**: Static field array load → constant index → element load
3. **Pattern 3**: Static field array load → constant index → element store

Sources: [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs:26-223]()

## Method Call Inlining for Control Flow Restoration

DeepSea often uses proxy method calls to obfuscate control flow. The `DsMethodCallInliner` class inlines these methods to restore the original control flow.

### Method Call Inlining Process

```mermaid
flowchart TD
    A["Start"] --> B["For each instruction in block"]
    B --> C{"Is it a method call?"}
    C -->|"No"| D["Continue to next instruction"]
    C -->|"Yes"| E{"Can method be inlined?<br>(static, simple)"}
    E -->|"No"| D
    E -->|"Yes"| F["Emulate method execution<br>with constant arguments"]
    F --> G["Replace method call with<br>equivalent direct operations"]
    G --> D
    D --> H{"More instructions?"}
    H -->|"Yes"| B
    H -->|"No"| I["End"]
```

### Method Inlining Criteria

For a method to be eligible for inlining, it must meet these criteria:

| Requirement | Description |
|-------------|-------------|
| Static method | Method must be static |
| Assembly access | Method must have assembly visibility |
| Parameter types | Last two parameters must be integer types |
| No exceptions | Method must not have exception handlers |
| Simple operations | Method body must be relatively simple |

Sources: [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs:26-348](), [de4dot.code/deobfuscators/DeepSea/DsInlinedMethodsFinder.cs:1-43]()

## Integration with the Deobfuscation Pipeline

Control flow restoration is integrated into the overall deobfuscation process through the `BlocksDeobfuscators` property in the `Deobfuscator` class:

```mermaid
flowchart TD
    A["DeobfuscateBegin"] --> B["Restore control flow"]
    B --> C["Fix proxy calls"]
    C --> D["Decrypt strings"]
    D --> E["Decrypt resources"]
    E --> F["DeobfuscateEnd"]
```

The deobfuscator uses a combination of `ArrayBlockDeobfuscator`, `CastDeobfuscator`, and `DsMethodCallInliner` to restore control flow:

```mermaid
classDiagram
    class Deobfuscator {
        -arrayBlockState: ArrayBlockState
        +BlocksDeobfuscators: IEnumerable~IBlocksDeobfuscator~
        -GetBlocksDeobfuscators(): List~IBlocksDeobfuscator~
    }
    
    class IBlocksDeobfuscator {
        <<interface>>
        +DeobfuscateBegin(Blocks)
        +Deobfuscate(List~Block~): bool
    }
    
    class ArrayBlockDeobfuscator {
        -arrayBlockState: ArrayBlockState
        -localToInfo: Dictionary~Local, ArrayBlockState.FieldInfo~
        +Deobfuscate(Block, int): bool
    }
    
    class CachedCflowDeobfuscator {
        +Deobfuscate(MethodDef): MethodDef
    }
    
    class DsMethodCallInliner {
        -cflowDeobfuscator: CachedCflowDeobfuscator
        +InlineMethod(Instruction, int): bool
    }
    
    Deobfuscator --> IBlocksDeobfuscator: creates
    IBlocksDeobfuscator <|.. ArrayBlockDeobfuscator
    IBlocksDeobfuscator <|.. DsMethodCallInliner
    DsMethodCallInliner --> CachedCflowDeobfuscator: uses
    ArrayBlockDeobfuscator --> ArrayBlockState: uses
```

Sources: [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs:76-279]()

## Example: Array-based Control Flow Obfuscation and Restoration

Consider the following example of array-based control flow obfuscation:

**Obfuscated code:**
```
ldsfld int32[] Class1::array_0
ldc.i4 42
ldelem.i4
brtrue Label_True
// Code path 1
br Label_End
Label_True:
// Code path 2
Label_End:
```

**After deobfuscation:**
```
ldc.i4.1  // Direct value loaded from array[42]
brtrue Label_True
// Code path 1
br Label_End
Label_True:
// Code path 2
Label_End:
```

The `ArrayBlockDeobfuscator` identifies the array lookup pattern and replaces it with the direct value from the array, simplifying the control flow.

Sources: [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs:134-183]()

## Example: Method Call-based Control Flow Obfuscation and Restoration

**Obfuscated code:**
```
ldc.i4 123  // First argument
ldc.i4 456  // Second argument
call int32 Class1::ProxyMethod(int32, int32)
brtrue Label_True
// Code path 1
br Label_End
Label_True:
// Code path 2
Label_End:
```

**After deobfuscation:**
```
ldc.i4.1  // Direct result of ProxyMethod(123, 456)
brtrue Label_True
// Code path 1
br Label_End
Label_True:
// Code path 2
Label_End:
```

The `DsMethodCallInliner` emulates the execution of the proxy method with constant arguments and replaces the call with the direct result.

Sources: [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs:42-71](), [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs:307-348]()

## Additional Control Flow Obfuscation Techniques

### Cast-based Obfuscation

The DeepSea obfuscator sometimes adds unnecessary type casts to complicate the control flow. The `CastDeobfuscator` handles these cases:

```mermaid
flowchart TD
    A["Initialize local type info"] --> B["For each block in method"]
    B --> C["Identify unnecessary casts"]
    C --> D["Remove unnecessary casts"]
    D --> E["Update local type information"]
    E --> F["End"]
```

Sources: [de4dot.code/deobfuscators/DeepSea/CastDeobfuscator.cs:1-207]()

## Conclusion

Control flow restoration is a critical step in the deobfuscation process, making obfuscated code more readable and analyzable. De4dot employs various techniques to restore control flow, focusing on:

1. Identifying and simplifying array-based control flow patterns
2. Inlining proxy method calls with direct operations
3. Removing unnecessary casts and other obfuscation artifacts

These techniques work together to transform heavily obfuscated code into more natural control flow structures that are easier to understand and analyze.

Sources: [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs:102-118](), [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs:1-224](), [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs:1-349]()

---

# Page: Obfuscator-Specific Deobfuscators

# Obfuscator-Specific Deobfuscators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/Option.cs](de4dot.code/Option.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs](de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs](de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs](de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs)

</details>



This page documents the obfuscator-specific deobfuscators implemented in de4dot, focusing on how they detect and handle various .NET obfuscation tools. While the [Deobfuscation Framework](#3) provides the general infrastructure for deobfuscation, this section explains the specialized modules designed to counter specific commercial and open-source obfuscation tools.

## Overview

The obfuscator-specific deobfuscators are responsible for:

1. Detecting if an assembly was obfuscated with a specific tool
2. Implementing specialized techniques for that obfuscator
3. Handling string decryption, method decryption, resource decryption
4. Fixing proxy calls, control flow, and other obfuscation-specific transformations
5. Cleaning up obfuscator artifacts from the assembly

Each deobfuscator implements a detection mechanism to identify its corresponding obfuscator and has specialized knowledge of how to counter the specific protection techniques employed by that tool.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Name
        +string Type
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetDecryptedModule(int, byte[]&, DumpedMethods&) bool
        +GetStringDecrypterMethods() IEnumerable~int~
    }

    class DeobfuscatorBase {
        #ModuleDefMD module
        #ISimpleDeobfuscator simpleDeobfuscator
        #StaticStringInliner staticStringInliner
        #OptionsBase options
        +Detect() int
        #ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }

    class DeobfuscatorInfoBase {
        #BoolOption validNameRegex
        +CreateDeobfuscator() IDeobfuscator
        +GetOptions() IEnumerable~Option~
    }

    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- ConfuserDeobfuscator
    DeobfuscatorBase <|-- EazfuscatorDeobfuscator
    DeobfuscatorBase <|-- DotNetReactorDeobfuscator
    DeobfuscatorBase <|-- CryptoObfuscatorDeobfuscator
    DeobfuscatorBase <|-- SmartAssemblyDeobfuscator
    DeobfuscatorBase <|-- OtherDeobfuscators

    DeobfuscatorInfoBase <|-- ConfuserInfo
    DeobfuscatorInfoBase <|-- EazfuscatorInfo
    DeobfuscatorInfoBase <|-- DotNetReactorInfo
    DeobfuscatorInfoBase <|-- CryptoObfuscatorInfo
    DeobfuscatorInfoBase <|-- SmartAssemblyInfo
    DeobfuscatorInfoBase <|-- OtherDeobfuscatorInfo

    ConfuserInfo --> ConfuserDeobfuscator: creates
    EazfuscatorInfo --> EazfuscatorDeobfuscator: creates
    DotNetReactorInfo --> DotNetReactorDeobfuscator: creates
    CryptoObfuscatorInfo --> CryptoObfuscatorDeobfuscator: creates
    SmartAssemblyInfo --> SmartAssemblyDeobfuscator: creates
    OtherDeobfuscatorInfo --> OtherDeobfuscators: creates
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:61-594](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:45-212]()

## Common Architecture

All obfuscator-specific deobfuscators follow a common pattern:

1. A `DeobfuscatorInfo` class provides metadata and creates instances
2. A `Deobfuscator` class implements the actual deobfuscation logic
3. Specialized helper classes handle specific aspects (string decryption, method decryption, etc.)

### Detection Process

Each deobfuscator implements a detection mechanism by overriding the `ScanForObfuscator()` method from the base class. The detection process typically looks for:

- Obfuscator-specific attributes
- Known patterns in code
- Special types, methods, or resources
- Encryption and decryption routines

The detection strength is measured on a scale, with higher values indicating a more confident match.

```mermaid
sequenceDiagram
    participant Core as "Core Engine"
    participant Info as "DeobfuscatorInfo"
    participant Deob as "Deobfuscator"
    participant Detector as "Obfuscator Detection"
    participant SubComponents as "Specialized Components"

    Core->>Info: Create deobfuscator
    Info->>Deob: new Deobfuscator(options)
    Core->>Deob: Detect()
    Deob->>Detector: ScanForObfuscator()
    Detector->>SubComponents: Find()
    SubComponents-->>Detector: Detected patterns
    Detector-->>Deob: Confidence score
    Deob-->>Core: Detection result
    
    Note over Core,Deob: If detection is positive
    Core->>Deob: DeobfuscateBegin()
    Deob->>SubComponents: Initialize components
    Core->>Deob: DeobfuscateMethodEnd(blocks) [for each method]
    Deob->>SubComponents: Deobfuscate method
    Core->>Deob: DeobfuscateEnd()
    Deob->>Core: Deobfuscated module
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:116-154](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:63-96]()

## Supported Obfuscators

### Confuser

Confuser is an open-source .NET obfuscator with multiple versions. The de4dot implementation handles a wide range of versions from early releases to more recent ones.

#### Key Components

1. **JitMethodsDecrypter**: Decrypts methods that are encrypted and decrypted at runtime using JIT hooks
   ```csharp
   // Handles method bodies encrypted and decrypted at JIT time
   jitMethodsDecrypter = new JitMethodsDecrypter(module, DeobfuscatedFile);
   ```

2. **MemoryMethodsDecrypter**: Decrypts methods stored in memory
   ```csharp
   // Handles method bodies encrypted and stored in memory
   memoryMethodsDecrypter = new MemoryMethodsDecrypter(module, DeobfuscatedFile);
   ```

3. **StringDecrypter**: Handles encrypted strings
   ```csharp
   // Finds and decrypts strings
   stringDecrypter = new StringDecrypter(module);
   ```

4. **Unpacker**: Unpacks embedded assemblies
   ```csharp
   // Unpacks embedded assemblies
   unpacker = new Unpacker(module, oldOne?.unpacker);
   ```

5. **ProxyCallFixer**: Fixes proxy call obfuscation
   ```csharp
   // Fixes proxy method calls
   proxyCallFixer = new ProxyCallFixer(module, GetFileData());
   ```

6. **Constant Decrypters**: Handle different versions of constant value encryption
   ```csharp
   // Decrypts constants in various Confuser versions
   constantsDecrypterV18 = new ConstantsDecrypterV18(module, GetFileData(), DeobfuscatedFile);
   constantsDecrypterV17 = new ConstantsDecrypterV17(module, GetFileData(), DeobfuscatedFile);
   constantsDecrypterV15 = new ConstantsDecrypterV15(module, GetFileData(), DeobfuscatedFile);
   ```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:136-154](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-385]()

#### Version Detection

Confuser's version detection is handled by examining specific patterns and features:

```mermaid
flowchart TD
    Start["Start Detection"] --> CheckAttribute["Check for 'ConfusedByAttribute'"]
    CheckAttribute --> CheckEncryption["Check Encryption Methods"]
    CheckEncryption --> CheckString{"JIT Methods\nDecrypter Found?"}
    CheckString -->|Yes| JitDecrypter["Process as Newer Version\n(JIT-based)"]
    CheckString -->|No| CheckMemory{"Memory Methods\nDecrypter Found?"}
    CheckMemory -->|Yes| MemDecrypter["Process as Older Version\n(Memory-based)"]
    CheckMemory -->|No| CheckOther["Check Other Indicators"]
    
    JitDecrypter --> DetermineExactVersion["Determine Exact Version\nBased on Patterns"]
    MemDecrypter --> DetermineExactVersion
    CheckOther --> DetermineExactVersion
    
    DetermineExactVersion --> End["Return Version String"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:196-234](), [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:79-116](), [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:69-96]()

### Eazfuscator.NET

Eazfuscator.NET is a commercial .NET obfuscator. The de4dot implementation can handle multiple versions, from early 1.x releases to more recent 5.x versions.

#### Key Components

1. **StringDecrypter**: Decrypts encrypted strings by analyzing decryption routines
   ```csharp
   // Finds and initializes the string decrypter
   stringDecrypter = new StringDecrypter(module, decrypterType);
   stringDecrypter.Find();
   ```

2. **AssemblyResolver**: Handles embedded and encrypted assemblies
   ```csharp
   // Resolves embedded assemblies
   assemblyResolver = new AssemblyResolver(module, decrypterType);
   assemblyResolver.Find();
   ```

3. **ResourceResolver**: Resolves encrypted resources
   ```csharp
   // Handles encrypted resources
   resourceResolver = new ResourceResolver(module, assemblyResolver);
   resourceResolver.Find();
   ```

4. **VersionDetector**: Identifies specific Eazfuscator.NET versions
   ```csharp
   // Detects specific Eazfuscator version
   var version = new VersionDetector(module, stringDecrypter).Detect();
   ```

5. **DynamicDynocodeIterator**: Handles dynamic code generation techniques
   ```csharp
   // Handles dynamic code generation used in string decryption
   dynocode = new DynamicDynocodeIterator();
   ```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:77-96](), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:29-196]()

#### Version Detection

Eazfuscator.NET's version detection examines various code patterns to determine the exact version:

```mermaid
flowchart TD
    Start["Start Detection"] --> CheckStringDecrypter["Analyze String Decrypter"]
    CheckStringDecrypter --> CheckFields["Check Type Fields"]
    CheckFields --> CheckLocals["Check Method Locals"]
    CheckLocals --> CheckMethodFlags["Check Method Flags"]
    CheckMethodFlags --> CheckExHandlers["Check Exception Handlers"]
    
    CheckExHandlers --> V11{"Matches v1.1-1.2\nPattern?"}
    V11 -->|Yes| Result11["Return '1.1 - 1.2'"]
    V11 -->|No| V13{"Matches v1.3\nPattern?"}
    
    V13 -->|Yes| Result13["Return '1.3'"]
    V13 -->|No| V14{"Matches v1.4-2.3\nPattern?"}
    
    V14 -->|Yes| Result14["Return '1.4 - 2.3'"]
    V14 -->|No| CheckMoreVersions["Check More Versions..."]
    
    CheckMoreVersions --> ResultVersion["Return Version or null"]
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:36-1069]()

### .NET Reactor

.NET Reactor is a commercial obfuscator with varying protection techniques. De4dot includes specialized handling for its unique features.

#### Key Components

1. **NativeCodeMethodBodyReader**: Handles native code obfuscation
2. **StringDecrypter**: Decrypts strings based on .NET Reactor's encryption methods
3. **MethodsDecrypter**: Decrypts encrypted method bodies
4. **ResourceDecrypter**: Handles protected resources

### CryptoObfuscator

CryptoObfuscator employs heavy encryption for strings and methods. The de4dot implementation includes specialized components:

1. **StringDecrypter**: Handles string encryption schemes
2. **MethodsDecrypter**: Decrypts method bodies
3. **ResourceDecrypter**: Handles encrypted resources
4. **AntiDebugger**: Removes anti-debugging code

### Other Supported Obfuscators

De4dot also supports other obfuscators with varying degrees of specialization:

- **CodeVeil**: Handles CodeVeil's protection techniques
- **DeepSea**: Specialized for DeepSea Obfuscator
- **CliSecure**: Handles CliSecure protection
- **SmartAssembly**: Supports multiple versions of SmartAssembly
- **Dotfuscator**: Basic support for Dotfuscator

## Deobfuscation Process

The general deobfuscation process follows these steps:

1. **Detection**: Identify the obfuscator used
2. **Initialization**: Set up obfuscator-specific components
3. **Module Decryption**: For encrypted modules, decrypt the entire module
4. **String Decryption**: Decrypt encrypted strings
5. **Method Decryption**: Decrypt encrypted method bodies
6. **Resource Decryption**: Decrypt encrypted resources
7. **Proxy Call Fixing**: Fix obfuscated method calls
8. **Control Flow Restoration**: Restore obfuscated control flow
9. **Cleanup**: Remove obfuscator-specific artifacts

```mermaid
flowchart TD
    Start["Start Deobfuscation"] --> Detect["Detect Obfuscator"]
    Detect --> Initialize["Initialize Deobfuscator"]
    Initialize --> DecryptModule{"Module Encrypted?"}
    
    DecryptModule -->|Yes| HandleEncryption["Decrypt Module"]
    DecryptModule -->|No| DecryptStrings["Decrypt Strings"]
    HandleEncryption --> ReloadModule["Reload Module"]
    ReloadModule --> DecryptStrings
    
    DecryptStrings --> DecryptMethods["Decrypt Methods"]
    DecryptMethods --> FixProxyCalls["Fix Proxy Calls"]
    FixProxyCalls --> RestoreControlFlow["Restore Control Flow"]
    RestoreControlFlow --> DecryptResources["Decrypt Resources"]
    DecryptResources --> Cleanup["Remove Obfuscator Artifacts"]
    Cleanup --> End["End Deobfuscation"]
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-559](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:98-153]()

## Common Deobfuscation Techniques

### String Decryption

String decryption is a core feature in all deobfuscators. The approach varies by obfuscator but generally follows these steps:

1. Identify the string decryption method
2. Analyze the decryption algorithm
3. Either statically decrypt strings or hook the decryption method
4. Replace encrypted strings with plaintext versions

Example from Confuser string decrypter:

```csharp
// Find and initialize the string decrypter
stringDecrypter = new StringDecrypter(module);
stringDecrypter.Find(DeobfuscatedFile);
staticStringInliner.Add(stringDecrypter.Method, (method, gim, args) => stringDecrypter.Decrypt(staticStringInliner.Method, (int)args[0]));
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:413-423](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:100-105]()

### Method Decryption

Method bodies are often encrypted to prevent static analysis. De4dot implements various method decryption techniques:

1. **JIT-time decryption**: Handle methods decrypted at Just-In-Time compilation
2. **Memory-based decryption**: Decrypt methods that are stored encrypted in memory
3. **On-demand decryption**: Decrypt methods only when needed

Example from Confuser:

```csharp
// Decrypt methods using the JIT method decrypter
jitMethodsDecrypter.Initialize();
if (!jitMethodsDecrypter.Decrypt(peImage, fileData, ref dumpedMethods))
    return false;
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:255-268](), [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:192-275]()

### Resource Decryption

Protected resources are decrypted by:

1. Identifying resource encryption algorithms
2. Locating decryption keys
3. Applying the decryption algorithm
4. Replacing encrypted resources with decrypted ones

Example from Confuser:

```csharp
// Decrypt encrypted resources
var rsrc = resourceDecrypter.MergeResources();
if (rsrc != null) {
    AddResourceToBeRemoved(rsrc, "Encrypted resources");
    // Remove the decryption infrastructure
    AddMethodToBeRemoved(resourceDecrypter.Handler, "Resource decrypter handler");
    AddFieldsToBeRemoved(resourceDecrypter.Fields, "Resource decrypter field");
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:493-501](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:111-114]()

## Integration with the Core Framework

The obfuscator-specific deobfuscators integrate with the core deobfuscation framework through:

1. **Detection**: Each deobfuscator reports its detection confidence
2. **Deobfuscation pipeline**: Hooks into the main deobfuscation process
3. **Method processing**: Processes methods one by one
4. **Post-processing**: Integrates with symbol renaming and type restoration

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant Core as "Core Framework"
    participant Detect as "Obfuscator Detection"
    participant SpecDeob as "Specific Deobfuscator"
    participant PostProc as "Post Processing"

    CLI->>Core: Deobfuscate files
    Core->>Detect: Detect obfuscator
    Detect->>SpecDeob: Scan assemblies
    SpecDeob-->>Detect: Detection confidence
    Detect-->>Core: Selected deobfuscator
    
    Core->>SpecDeob: DeobfuscateBegin()
    SpecDeob->>SpecDeob: Initialize components
    
    loop For each method
        Core->>SpecDeob: DeobfuscateMethodEnd(blocks)
        SpecDeob->>SpecDeob: Decrypt strings, fix proxies, etc.
    end
    
    Core->>SpecDeob: DeobfuscateEnd()
    SpecDeob->>SpecDeob: Cleanup
    Core->>PostProc: Rename symbols, restore types
    PostProc-->>Core: Processed assembly
    Core-->>CLI: Deobfuscated files
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:42-61](), [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:38-44]()

## Summary

The obfuscator-specific deobfuscators in de4dot provide specialized handling for various .NET obfuscation tools. Each deobfuscator:

1. Implements detection mechanisms to identify its corresponding obfuscator
2. Contains specialized knowledge of obfuscation techniques
3. Provides specific implementations for string decryption, method decryption, and resource decryption
4. Handles proxy call fixing and control flow restoration
5. Removes obfuscator-specific artifacts

The modular design allows for adding support for new obfuscators and updating existing ones to handle new versions and protection techniques. For details on specific obfuscators, see their dedicated pages:

- [Confuser Deobfuscator](#5.1)
- [.NET Reactor Deobfuscator](#5.2)
- [Eazfuscator.NET Deobfuscator](#5.3)
- [CryptoObfuscator Deobfuscator](#5.4)
- [Other Deobfuscators](#5.5)

For information about the general deobfuscation techniques not tied to specific obfuscators, see [Deobfuscation Techniques](#4).

---

# Page: Confuser Deobfuscator

# Confuser Deobfuscator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/Confuser/AntiDebugger.cs](de4dot.code/deobfuscators/Confuser/AntiDebugger.cs)
- [de4dot.code/deobfuscators/Confuser/AntiDumping.cs](de4dot.code/deobfuscators/Confuser/AntiDumping.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/ConfuserUtils.cs](de4dot.code/deobfuscators/Confuser/ConfuserUtils.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterUtils.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterUtils.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV15.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV15.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV17.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV17.cs)
- [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV18.cs](de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV18.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs](de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs)
- [de4dot.code/deobfuscators/Confuser/ResourceDecrypter.cs](de4dot.code/deobfuscators/Confuser/ResourceDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/Confuser/VersionDetector.cs](de4dot.code/deobfuscators/Confuser/VersionDetector.cs)
- [de4dot.code/deobfuscators/Confuser/x86Emulator.cs](de4dot.code/deobfuscators/Confuser/x86Emulator.cs)

</details>



## Purpose and Scope

This document details the Confuser deobfuscator implementation in de4dot, which is designed to reverse obfuscations applied by the Confuser obfuscator for .NET assemblies. Confuser protects .NET binaries using various techniques including string encryption, method encryption, proxy call obfuscation, resource encryption, constants encryption, anti-debugging, and anti-dumping mechanisms.

The Confuser deobfuscator identifies these protections and systematically removes them to recover more readable and analyzable code. This document covers the architecture, detection mechanisms, and specific deobfuscation techniques implemented in the de4dot codebase.

## Architecture Overview

The Confuser deobfuscator consists of several specialized components that work together to detect and remove different obfuscation techniques. The main entry point is the `Deobfuscator` class, which orchestrates the deobfuscation process.

```mermaid
classDiagram
    class DeobfuscatorInfo {
        +CreateDeobfuscator() IDeobfuscator
    }
    
    class Deobfuscator {
        -jitMethodsDecrypter JitMethodsDecrypter
        -memoryMethodsDecrypter MemoryMethodsDecrypter
        -proxyCallFixer ProxyCallFixer
        -antiDebugger AntiDebugger
        -antiDumping AntiDumping
        -resourceDecrypter ResourceDecrypter
        -constantsDecrypterV18 ConstantsDecrypterV18
        -constantsDecrypterV17 ConstantsDecrypterV17
        -constantsDecrypterV15 ConstantsDecrypterV15
        -stringDecrypter StringDecrypter
        -unpacker Unpacker
        +ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
        +GetDecryptedModule()
    }
    
    class JitMethodsDecrypter {
        +Find()
        +Initialize()
        +Decrypt()
    }
    
    class MemoryMethodsDecrypter {
        +Find()
        +Initialize()
        +Decrypt()
    }
    
    class ProxyCallFixer {
        +Find()
        +FindDelegateCreator()
        +Deobfuscate()
    }
    
    class ResourceDecrypter {
        +Find()
        +MergeResources()
        +Deobfuscate()
    }
    
    class StringDecrypter {
        +Find()
        +Initialize()
        +Decrypt()
    }
    
    class Unpacker {
        +Find()
        +UnpackMainAssembly()
        +GetEmbeddedAssemblyInfos()
    }
    
    DeobfuscatorInfo --> Deobfuscator : creates
    Deobfuscator --> JitMethodsDecrypter : uses
    Deobfuscator --> MemoryMethodsDecrypter : uses
    Deobfuscator --> ProxyCallFixer : uses
    Deobfuscator --> AntiDebugger : uses
    Deobfuscator --> AntiDumping : uses
    Deobfuscator --> ResourceDecrypter : uses
    Deobfuscator --> StringDecrypter : uses
    Deobfuscator --> Unpacker : uses
    Deobfuscator --> ConstantsDecrypterV15 : uses
    Deobfuscator --> ConstantsDecrypterV17 : uses
    Deobfuscator --> ConstantsDecrypterV18 : uses
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:26-594]()

## Deobfuscation Process Flow

The deobfuscation process follows a structured approach to systematically detect and remove Confuser's obfuscations:

```mermaid
flowchart TD
    Start([Start]) --> ScanForObfuscator["ScanForObfuscator()"]
    ScanForObfuscator --> DetectComponents["Detect Components:
    - JitMethodsDecrypter
    - MemoryMethodsDecrypter
    - ProxyCallFixer
    - ResourceDecrypter
    - etc."]
    
    DetectComponents --> DecryptCheck{"Encrypted\nMethods?"}
    DecryptCheck -->|Yes| DecryptMethods["Decrypt Methods"]
    DecryptMethods --> ReloadModule["Reload Module"]
    DecryptCheck -->|No| DeobfuscateBegin
    ReloadModule --> DeobfuscateBegin["DeobfuscateBegin()"]
    
    DeobfuscateBegin --> InitStringDecrypter["Initialize String Decrypter"]
    InitStringDecrypter --> InitConstantsDecrypter["Initialize Constants Decrypter"]
    InitConstantsDecrypter --> RemoveAntiDebug["Remove Anti-Debug Code"]
    RemoveAntiDebug --> RemoveAntiDump["Remove Anti-Dump Code"]
    RemoveAntiDump --> DumpEmbeddedAsm["Dump Embedded Assemblies"]
    
    DumpEmbeddedAsm --> ProcessMethods["Process Each Method"]
    ProcessMethods --> DeobfuscateMethodEnd["DeobfuscateMethodEnd()"]
    DeobfuscateMethodEnd --> FixProxyCalls["Fix Proxy Calls"]
    FixProxyCalls --> DecryptResources["Decrypt Resources"]
    DecryptResources --> InlineConstants["Inline Constants"]
    
    InlineConstants --> DeobfuscateEnd["DeobfuscateEnd()"]
    DeobfuscateEnd --> CleanupProxies["Clean Up Proxy Delegates"]
    CleanupProxies --> RemoveDecrypters["Remove Decrypter Types/Methods"]
    RemoveDecrypters --> End([End])
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:346-559]()

## Detection Mechanism

The Confuser deobfuscator uses a scoring system to detect if an assembly is obfuscated with Confuser and identify which version was used.

### Initial Detection

The detection process starts in the `ScanForObfuscator` method, which searches for:

1. Confuser's obfuscator attribute
2. JIT or memory method decrypters
3. Other components like proxy call obfuscation, resource encryption, etc.

Each detected component contributes to the overall detection score, making the detection more reliable.

```csharp
protected override int DetectInternal() {
    int val = 0;
    
    int sum = ToInt32(jitMethodsDecrypter != null ? jitMethodsDecrypter.Detected : false) +
            ToInt32(memoryMethodsDecrypter != null ? memoryMethodsDecrypter.Detected : false) +
            ToInt32(proxyCallFixer != null ? proxyCallFixer.Detected : false) +
            // ... other components
    if (sum > 0)
        val += 100 + 10 * (sum - 1);
        
    return val;
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:116-134]()

### Version Detection

The deobfuscator uses a `VersionDetector` to identify the specific Confuser version used, allowing it to apply the appropriate deobfuscation techniques.

The version detection relies on:
1. Examining the Confuser attribute if present
2. Analyzing the patterns and structures of obfuscation components
3. Tracking specific version-dependent features

```mermaid
flowchart TD
    Start([Start]) --> ScanForObfuscator["ScanForObfuscator()"]
    ScanForObfuscator --> FindConfuserAttribute["Find 'ConfusedByAttribute'"]
    FindConfuserAttribute --> ExtractVersion["Extract Version from Attribute"]
    ExtractVersion --> DetectComponents["Detect Obfuscation Components"]
    DetectComponents --> AnalyzePatterns["Analyze Component Patterns"]
    AnalyzePatterns --> DetermineVersion["Determine Confuser Version"]
    DetermineVersion --> End([End])
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:503-524](), [de4dot.code/deobfuscators/Confuser/VersionDetector.cs:20-137]()

## Key Deobfuscation Components

### Method Decryption

Confuser protects methods using two primary approaches:

1. **JIT Methods Decryption**: Encrypts method bodies that are decrypted at runtime before JIT compilation
2. **Memory Methods Decryption**: Encrypts method bodies that are decrypted directly in memory

#### JIT Methods Decrypter

```mermaid
flowchart TD
    Start([Start]) --> FindMethod["Find Compile Method"]
    FindMethod --> Decrypt["Decrypt Method Body:
    1. Find encryption key
    2. Retrieve encrypted data
    3. Decrypt method body
    4. Restore metadata"]
    Decrypt --> DumpMethods["Dump Decrypted Methods"]
    DumpMethods --> End([End])
```

The `JitMethodsDecrypter` handles methods that are encrypted and decrypted just before JIT compilation. It works by:

1. Finding the method that handles the decryption
2. Extracting the decryption keys
3. Decrypting the method bodies
4. Reconstructing the method metadata

The decrypter supports multiple Confuser versions, each with slightly different encryption schemes.

Sources: [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs:30-573]()

#### Memory Methods Decrypter

```mermaid
flowchart TD
    Start([Start]) --> FindDecryptMethod["Find Decrypt Method"]
    FindDecryptMethod --> ExtractKeys["Extract Decryption Keys"]
    ExtractKeys --> DecryptMethodsData["Decrypt Methods Data"]
    DecryptMethodsData --> UpdateImage["Update PE Image with Decrypted Methods"]
    UpdateImage --> End([End])
```

The `MemoryMethodsDecrypter` handles methods that are decrypted in memory. It:

1. Finds the method responsible for decryption
2. Extracts the decryption keys
3. Decrypts the method data
4. Updates the PE image with the decrypted methods

Like the JIT decrypter, it supports multiple versions of Confuser with different encryption schemes.

Sources: [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs:27-453]()

### Proxy Call Fixing

Confuser obfuscates method calls by replacing direct calls with proxy delegates. The `ProxyCallFixer` component detects and removes these proxies.

```mermaid
flowchart TD
    Start([Start]) --> FindDelegateCreator["Find Delegate Creator Method"]
    FindDelegateCreator --> FindProxyDelegates["Find Proxy Delegates"]
    FindProxyDelegates --> MapProxiesToMethods["Map Proxies to Real Methods"]
    MapProxiesToMethods --> ReplaceProxyCalls["Replace Proxy Calls with Direct Calls"]
    ReplaceProxyCalls --> RemoveProxyDelegates["Remove Proxy Delegate Fields"]
    RemoveProxyDelegates --> End([End])
```

The proxy call fixer:

1. Identifies methods that create proxy delegates
2. Maps proxy fields to their target methods
3. Replaces proxy calls with direct method calls
4. Removes the proxy delegate fields and methods

It supports various Confuser versions and their different proxy implementation strategies.

Sources: [de4dot.code/deobfuscators/Confuser/ProxyCallFixer.cs:29-909]()

### String Decryption

Confuser encrypts string literals and replaces them with calls to a decryption method. The `StringDecrypter` reverses this process.

```mermaid
flowchart TD
    Start([Start]) --> FindDecrypter["Find String Decrypter Method"]
    FindDecrypter --> ExtractResource["Extract Encrypted Strings Resource"]
    ExtractResource --> DetermineAlgorithm["Determine Decryption Algorithm"]
    DetermineAlgorithm --> Decrypt["Decrypt Strings"]
    Decrypt --> ReplaceWithLiterals["Replace Decryption Calls with String Literals"]
    ReplaceWithLiterals --> End([End])
```

The string decrypter:

1. Identifies the method used to decrypt strings
2. Extracts the resource containing encrypted strings
3. Determines the decryption algorithm based on Confuser version
4. Decrypts the strings
5. Replaces decryption method calls with the actual string literals

Sources: [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs:29-379]()

### Resource Decryption

Confuser encrypts embedded resources to prevent direct access. The `ResourceDecrypter` component decrypts these resources.

```mermaid
flowchart TD
    Start([Start]) --> FindHandler["Find Resource Resolve Handler"]
    FindHandler --> ExtractKeys["Extract Decryption Keys"]
    ExtractKeys --> FindResource["Find Encrypted Resource"]
    FindResource --> Decrypt["Decrypt Resource:
    1. XOR decryption
    2. Decompression
    3. Further decryption if nested"]
    Decrypt --> MergeResources["Merge Decrypted Resources into Assembly"]
    MergeResources --> End([End])
```

The resource decrypter:

1. Finds the handler method that resolves encrypted resources
2. Extracts the decryption keys
3. Locates the encrypted resource
4. Decrypts the resource using the appropriate algorithm
5. Merges the decrypted resources back into the assembly

Sources: [de4dot.code/deobfuscators/Confuser/ResourceDecrypter.cs:28-432]()

### Constants Decryption

Confuser encrypts numeric constants (integers, floats, etc.) to hide their values. Multiple decrypters handle different Confuser versions:

- `ConstantsDecrypterV15`: For Confuser 1.5 to early 1.7
- `ConstantsDecrypterV17`: For Confuser 1.7 to early 1.8 
- `ConstantsDecrypterV18`: For Confuser 1.8 and later

```mermaid
flowchart TD
    Start([Start]) --> Detect["Detect Constants Decrypter Type"]
    Detect --> FindResource["Find Encrypted Constants Resource"]
    FindResource --> ExtractKeys["Extract Decryption Keys"]
    ExtractKeys --> InitDecrypter["Initialize Decrypter"]
    InitDecrypter --> DecryptConstants["Decrypt Constants"]
    DecryptConstants --> InlineValues["Inline Decrypted Values"]
    InlineValues --> End([End])
```

The constants decrypters:

1. Detect which constants encryption scheme is used
2. Find the resource containing encrypted constants
3. Extract the decryption keys
4. Initialize the appropriate decrypter
5. Decrypt constants when they're accessed
6. Inline the decrypted values in the code

Sources: [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV15.cs:28-310](), [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV17.cs:29-484](), [de4dot.code/deobfuscators/Confuser/ConstantsDecrypterV18.cs:30-452]()

### Assembly Unpacking

Confuser can embed and encrypt assemblies within the main assembly. The `Unpacker` component handles detection and extraction of these embedded assemblies.

```mermaid
flowchart TD
    Start([Start]) --> FindEncryptedAsm["Find Encrypted Assembly Resource"]
    FindEncryptedAsm --> Decrypt["Decrypt Assembly:
    1. XOR decryption
    2. LZMA decompression
    3. AES decryption if needed"]
    Decrypt --> ExtractAsm["Extract Embedded Assembly"]
    ExtractAsm --> GetMetadata["Get Assembly Metadata"]
    GetMetadata --> CreateAssemblyFile["Create Assembly File"]
    CreateAssemblyFile --> End([End])
```

The unpacker:

1. Finds encrypted assembly resources
2. Decrypts the assembly data
3. Extracts the embedded assembly
4. Retrieves assembly metadata
5. Saves the unpacked assembly

Sources: [de4dot.code/deobfuscators/Confuser/Unpacker.cs:28-642]()

### Anti-Debug and Anti-Dump Removal

Confuser adds code to prevent debugging and memory dumping of the protected assembly. Two components handle the removal of these protections:

- `AntiDebugger`: Removes code that detects and prevents debugging
- `AntiDumping`: Removes code that prevents memory dumping

```mermaid
flowchart TD
    A([Start]) --> B["Find Anti-Debug/Dump Methods"]
    B --> C["Identify Protection Type"]
    C --> D["Remove Protection Code"]
    D --> E["Remove Method Calls"]
    E --> F([End])
```

These components:

1. Identify methods that implement anti-debug or anti-dump features
2. Determine the specific protection technique used
3. Remove the protection code
4. Remove calls to these methods from the module constructor

Sources: [de4dot.code/deobfuscators/Confuser/AntiDebugger.cs:26-280](), [de4dot.code/deobfuscators/Confuser/AntiDumping.cs:26-279]()

## Version-Specific Handling

The Confuser deobfuscator supports multiple versions of Confuser, from 1.0 to 1.9, with specific handling for each version's unique obfuscation techniques.

```mermaid
flowchart TD
    Start([Start]) --> DetectComponents["Detect Obfuscation Components"]
    DetectComponents --> AnalyzePatterns["Analyze Component Patterns"]
    AnalyzePatterns --> DetermineVersion["Determine Confuser Version"]
    DetermineVersion --> SelectDecrypters["Select Version-Specific Decrypters"]
    SelectDecrypters --> AdaptStrategies["Adapt Deobfuscation Strategies"]
    AdaptStrategies --> End([End])
```

The version detection and handling process:

1. Detects obfuscation components and analyzes their patterns
2. Uses a `VersionDetector` to determine the Confuser version
3. Selects appropriate decrypters based on the detected version
4. Adapts deobfuscation strategies to the specific version

The deobfuscator tracks revisions from r42519 (v1.0) through r79642 (v1.9), allowing precise version identification and appropriate technique selection.

Sources: [de4dot.code/deobfuscators/Confuser/VersionDetector.cs:24-136](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:187-235]()

## Integration with de4dot

The Confuser deobfuscator integrates with the broader de4dot framework through the `DeobfuscatorInfo` class, which provides metadata and creates instances of the deobfuscator.

```mermaid
flowchart TD
    Start([Start]) --> CLI["Command Line Interface"]
    CLI --> DetectObfuscator["Detect Obfuscator"]
    DetectObfuscator --> CreateDeobfuscator["Create Confuser Deobfuscator"]
    CreateDeobfuscator --> LoadFiles["Load Files"]
    LoadFiles --> Deobfuscate["Deobfuscate Files"]
    Deobfuscate --> SaveFiles["Save Deobfuscated Files"]
    SaveFiles --> End([End])
```

The integration points:

1. `DeobfuscatorInfo` class provides metadata about the Confuser deobfuscator
2. The CLI parses Confuser-specific command-line options
3. The obfuscator detection system identifies Confuser-protected assemblies
4. The deobfuscator is created and applied to the protected assemblies
5. Deobfuscated files are saved

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:27-59]()

## Handling Deobfuscation Errors

The Confuser deobfuscator includes mechanisms to handle errors and edge cases that may occur during the deobfuscation process.

When the deobfuscator encounters an error:

1. It logs the error with appropriate context
2. It attempts to continue with other deobfuscation tasks when possible
3. It provides detailed error information to help diagnose issues
4. It recovers as much of the original code as possible despite errors

This approach ensures that even partially obfuscated assemblies can be deobfuscated to some extent, maximizing the utility of the tool.

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:257-302]()

## Key Algorithms and Techniques

The Confuser deobfuscator employs several specialized algorithms and techniques to reverse Confuser's obfuscations:

1. **XOR-based encryption/decryption**: Used for simple string and data encryption
2. **LZMA decompression**: For compressed resources and assemblies
3. **AES decryption**: For more securely encrypted data
4. **x86 instruction emulation**: Used to handle native code that computes decryption keys
5. **Constant inlining**: Replaces decryption method calls with actual constant values
6. **Proxy call resolution**: Maps delegate proxies back to their original methods

These algorithms are implemented in various helper classes and methods throughout the codebase.

Sources: [de4dot.code/deobfuscators/Confuser/ConfuserUtils.cs:117-129](), [de4dot.code/deobfuscators/Confuser/x86Emulator.cs:25-268]()

## Conclusion

The Confuser deobfuscator in de4dot provides comprehensive capabilities for detecting and removing obfuscations applied by the Confuser obfuscator. It handles a wide range of obfuscation techniques across multiple Confuser versions, making it an effective tool for recovering the original structure and functionality of protected .NET assemblies.

The modular architecture and version-specific handling ensure that the deobfuscator can adapt to the evolving techniques used by Confuser, while the integrated approach ensures that all aspects of obfuscation are addressed during the deobfuscation process.

---

# Page: .NET Reactor Deobfuscator

# .NET Reactor Deobfuscator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/Option.cs](de4dot.code/Option.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v4/NativeImageUnpacker.cs](de4dot.code/deobfuscators/dotNET_Reactor/v4/NativeImageUnpacker.cs)

</details>



This page documents the deobfuscator specifically designed to handle assemblies protected by .NET Reactor, a commercial obfuscation tool. The deobfuscator supports multiple versions of .NET Reactor (v3.x through v4.x) and implements various techniques to reverse the obfuscation methods applied by this tool.

For information about other obfuscator-specific deobfuscators, see [Obfuscator-Specific Deobfuscators](#5) or [Confuser Deobfuscator](#5.1).

## Overview

The .NET Reactor deobfuscator implements specialized techniques to handle the various protection mechanisms found in .NET Reactor, including:

- Method encryption/decryption
- String encryption
- Boolean value encryption
- Resource encryption
- Control flow obfuscation
- Anti-strong name protection
- Native code protection

The deobfuscator adapts its approach based on the detected version of .NET Reactor, as different versions use different encryption techniques and protection mechanisms.

```mermaid
graph TD
    subgraph "DNR Deobfuscator Core"
        DNRDeob["Deobfuscator"]
        DeobInfo["DeobfuscatorInfo"]
        DNRDeob --> StringDecrypter["StringDecrypter"]
        DNRDeob --> MethodsDecrypter["MethodsDecrypter"]
        DNRDeob --> BooleanDecrypter["BooleanDecrypter"]
        DNRDeob --> ResourceResolver["ResourceResolver"]
        DNRDeob --> AssemblyResolver["AssemblyResolver"]
        DNRDeob --> NativeUnpacker["NativeImageUnpacker"]
        DNRDeob --> ProxyCallFixer["ProxyCallFixer"]
        DNRDeob --> MetadataTokenObfuscator["MetadataTokenObfuscator"]
    end

    DeobBase["DeobfuscatorBase"] --> DNRDeob
    DeobInfo --> DNRDeob

    MethodsDecrypter --> EncryptedResource["EncryptedResource"]
    StringDecrypter --> EncryptedResource
    BooleanDecrypter --> EncryptedResource
    ResourceResolver --> EncryptedResource
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:93-674]()

## Key Components

The .NET Reactor deobfuscator consists of several key components, each responsible for addressing a specific aspect of the obfuscation:

| Component | Purpose |
|-----------|---------|
| `Deobfuscator` | Main class that coordinates the deobfuscation process |
| `DeobfuscatorInfo` | Provides metadata and configuration options |
| `MethodsDecrypter` | Handles decryption of encrypted method bodies |
| `StringDecrypter` | Decrypts encrypted strings |
| `BooleanDecrypter` | Decrypts encrypted boolean values |
| `ResourceResolver` | Decrypts and resolves embedded resources |
| `AssemblyResolver` | Resolves and dumps embedded assemblies |
| `NativeImageUnpacker` | Unpacks native .NET Reactor protected assemblies |
| `EncryptedResource` | Core class for handling encrypted resources |
| `ProxyCallFixer` | Fixes proxy method calls introduced by the obfuscator |
| `MetadataTokenObfuscator` | Handles metadata token obfuscation |

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:93-120]()

## Deobfuscation Process

The deobfuscation process involves several stages, from detection to the actual decryption of various obfuscated elements:

```mermaid
flowchart TD
    A["Initialize"] --> B["Detect .NET Reactor Version"]
    B --> C["Decrypt Methods"]
    C --> D{"Has Native Methods?"}
    D -- "Yes" --> E["Handle Native Methods"]
    D -- "No" --> F["Decrypt Strings"]
    E --> F
    F --> G["Decrypt Boolean Values"]
    G --> H["Fix Proxy Calls"]
    H --> I["Decrypt Resources"]
    I --> J["Dump Embedded Assemblies"]
    J --> K["Remove Anti-Strong Name Code"]
    K --> L["Restore Types"]
    L --> M["Post-processing"]
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:442-618]()

## Version Detection

The deobfuscator can identify different versions of .NET Reactor by analyzing method signatures, constants, and local variables. This allows it to apply the appropriate decryption techniques for each version.

```mermaid
flowchart TD
    Start["Start Version Detection"] --> A{"Has IntPtr Local?"}
    A -- "No" --> B["≤ 3.7"]
    A -- "Yes" --> C{"Has Int32[] Local?"}
    C -- "Yes" --> D["3.8.4.1 - 3.9.0.1"]
    C -- "No" --> E{"Has StackFrame Local?"}
    E -- "Yes" --> F["3.9.8.0"]
    E -- "No" --> G{"Has Process Local?"}
    G -- "No" --> H["< 4.0"]
    G -- "Yes" --> I{"Check Other Indicators"}
    I --> J{"Has 0x70000000 Constant?"}
    J -- "Yes" --> K{"Has Cor_Enable_Profiling String?"}
    K -- "Yes" --> L["4.1"]
    K -- "No" --> M["4.0"]
    J -- "No" --> N{"Has Cor_Enable_Profiling String?"}
    N -- "No" --> O{"Calls Array.Reverse?"}
    O -- "No" --> P["4.0 - 4.4"]
    O -- "Yes" --> Q{"Count IntPtr.Size Compares"}
    Q --> R{"Has SymmetricAlgorithm Local?"}
    R -- "No" --> S["4.6"]
    R -- "Yes" --> T{"Has 'catch:' String?"}
    T -- "Yes" --> U["4.7"]
    T -- "No" --> V["4.8"]
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:234-370]()

## Configuration Options

The .NET Reactor deobfuscator provides several configuration options to customize the deobfuscation process:

| Option | Description | Default |
|--------|-------------|---------|
| `decryptMethods` | Decrypt methods | True |
| `decryptBools` | Decrypt boolean values | True |
| `restoreTypes` | Restore types (object -> real type) | True |
| `inlineMethods` | Inline short methods | True |
| `removeInlinedMethods` | Remove inlined methods | True |
| `dumpEmbeddedAssemblies` | Dump embedded assemblies | True |
| `decryptResources` | Decrypt resources | True |
| `removeNamespaces` | Clear namespace if there's only one class in it | True |
| `removeAntiStrongName` | Remove anti-strong name code | True |
| `renameShort` | Rename short names | False |

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:30-57](), [de4dot.code/Option.cs:57-77]()

## Decryption Mechanisms

### Method Decryption

.NET Reactor encrypts method bodies to prevent static analysis. The `MethodsDecrypter` component handles this by:

1. Finding the method decryption routine
2. Extracting encryption keys and parameters
3. Decrypting the method bodies
4. Handling native method code

```mermaid
graph TD
    A["Find Method Decrypter"] --> B["Extract Encryption Key"]
    B --> C["Read Encrypted Methods Data"]
    C --> D{"Detect Encryption Type"}
    D -- "Token+RVA (3.7-3.9)" --> E["Patch Dwords"]
    D -- "Standard (3.9.8-4.x)" --> F["Decrypt Method Bodies"]
    D -- "Jitter (4.0+)" --> G["Handle Native Methods"]
    E --> H["Process Methods"]
    F --> H
    G --> H
    H --> I["Return Decrypted Module"]
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/MethodsDecrypter.cs:113-245]()

### Resource Decryption

.NET Reactor encrypts resources using two main encryption schemes (V1 and V2). The `EncryptedResource` class handles both types:

```mermaid
graph TD
    A["Find Resource Decrypter"] --> B["Initialize Decrypter"]
    B --> C["Extract Key and IV"]
    C --> D{"Determine Decrypter Type"}
    D -- "V1 (AES/Rijndael)" --> E["Decrypt Using AES"]
    D -- "V2 (Custom Algorithm)" --> F["Decrypt Using Custom Algorithm"]
    E --> G["Return Decrypted Resource"]
    F --> G
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs:104-137](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs:176-220](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs:222-450]()

### Native Image Unpacking

For native .NET Reactor protected assemblies, the `NativeImageUnpacker` handles the unpacking process:

```mermaid
flowchart TD
    A["Find Encrypted Data in Resources"] --> B["Extract Key Data"]
    B --> C["Decrypt Encrypted Data"]
    C --> D["Inflate Decrypted Data"]
    D --> E{"Check for PE Header"}
    E -- "At Offset 0" --> F["Return Unpacked Image"]
    E -- "At Offset 14" --> G["Unpack Loader"]
    G --> H["Extract Assembly from Loader"]
    H --> F
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/NativeImageUnpacker.cs:33-90]()

## Advanced Features

### Proxy Call Fixing

.NET Reactor often replaces direct method calls with proxy calls to hinder analysis. The `ProxyCallFixer` component restores these calls to their original form, making the code more readable.

### Boolean Value Inlining

The `BooleanValueInliner` decrypts and inlines boolean values that have been obfuscated, which helps restore the original logic of the code.

### Anti-Strong Name Removal

.NET Reactor may include code to counter strong name verification. The deobfuscator can detect and remove this anti-strong name code.

### Type Restoration

The deobfuscator can restore obfuscated types to their original form, which is particularly useful for understanding the code structure.

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:563-580](), [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:454-462]()

## Integration with De4dot Framework

The .NET Reactor deobfuscator integrates with the wider de4dot framework by implementing the `IDeobfuscator` interface through the `DeobfuscatorBase` class. This enables it to participate in the deobfuscation pipeline and utilize common functionality.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +Detect()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
    }
    
    class DeobfuscatorBase {
        #staticStringInliner
        +Detect()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
    }
    
    class DotNetReactorDeobfuscator {
        -methodsDecrypter
        -stringDecrypter
        -booleanDecrypter
        -resourceResolver
        +DetectVersion()
        +Decrypt()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- DotNetReactorDeobfuscator
```

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/Deobfuscator.cs:93-118]()

## Limitations and Challenges

While the .NET Reactor deobfuscator is effective against most .NET Reactor protections, there are some limitations:

1. **Re-encryption support**: The V2 resource decrypter does not fully support re-encryption, which may cause issues when saving modified assemblies.

2. **Version-specific techniques**: As new versions of .NET Reactor are released, new protection techniques may be introduced that require updates to the deobfuscator.

3. **Native method limitations**: Some native methods may not be fully restored to their original form, especially in complex cases.

Sources: [de4dot.code/deobfuscators/dotNET_Reactor/v4/EncryptedResource.cs:447-452]()

## Related Components

The .NET Reactor deobfuscator works in conjunction with other components in the de4dot system:

- **Base Deobfuscator**: Provides common functionality used by all specific deobfuscators. See [Base Deobfuscator](#3.1).

- **String Decryption Framework**: General framework for handling string decryption. See [String Decryption](#4.1).

- **Post-Processing**: After deobfuscation, additional processing like symbol renaming is applied. See [Post-Processing](#6).

---

# Page: Eazfuscator.NET Deobfuscator

# Eazfuscator.NET Deobfuscator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs](de4dot.code/deobfuscators/Eazfuscator_NET/CodeCompilerMethodCallRestorer.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs](de4dot.code/deobfuscators/Eazfuscator_NET/DynocodeService.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs](de4dot.code/deobfuscators/Eazfuscator_NET/EfUtils.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs](de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs](de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs](de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs)

</details>



This document details the Eazfuscator.NET deobfuscator component of de4dot, which is responsible for reversing obfuscation applied by Eazfuscator.NET - a commercial .NET obfuscator. For general deobfuscation techniques, see [Deobfuscation Techniques](#4), and for other obfuscator-specific implementations, see [Obfuscator-Specific Deobfuscators](#5).

## Overview

The Eazfuscator.NET deobfuscator is designed to handle various obfuscation techniques employed by different versions of Eazfuscator.NET, from version 1.1 through 5.x. It focuses on:

- Decrypting obfuscated strings
- Resolving and extracting embedded assemblies
- Decrypting and merging encrypted resources
- Restoring proxy method calls
- Detecting the specific Eazfuscator.NET version used

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:1-213]()

## Architecture

### Component Structure

```mermaid
classDiagram
    class Deobfuscator {
        -stringDecrypter: StringDecrypter
        -assemblyResolver: AssemblyResolver
        -resourceResolver: ResourceResolver
        -resourceMethodsRestorer: ResourceMethodsRestorer
        -decrypterType: DecrypterType
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class StringDecrypter {
        -module: ModuleDefMD
        -stringType: TypeDef
        -stringMethod: MethodDef
        -realMethod: MethodDef
        -Resource: EmbeddedResource
        -reader: BinaryReader
        +Find()
        +Initialize()
        +Decrypt(int val)
    }
    
    class DecrypterType {
        -type: TypeDef
        -int64Method: MethodDef
        -shiftConsts: List~int~
        +Initialize()
        +GetMagic()
    }
    
    class AssemblyResolver {
        -resolverType: TypeDef
        -initMethod: MethodDef
        -handlerMethod: MethodDef
        -decryptMethod: MethodDef
        -assemblyInfos: List~AssemblyInfo~
        +Find()
        +Initialize()
        +InitializeEmbeddedFiles()
    }
    
    class ResourceResolver {
        -resolverType: TypeDef
        -initMethod: MethodDef
        -handlerMethod: MethodDef
        -resourceInfos: List~string~
        +Find()
        +Initialize()
        +MergeResources()
    }
    
    class VersionDetector {
        -stringDecrypter: StringDecrypter
        -frameworkType: FrameworkType
        +Detect()
    }
    
    class DynamicDynocodeIterator {
        -assemblyClient: IAssemblyClient
        -dynocodeTypes: List~TypeDef~
        +Initialize()
        +CreateEnumerable()
        +CreateEnumerator()
    }
    
    Deobfuscator --> StringDecrypter
    Deobfuscator --> AssemblyResolver
    Deobfuscator --> ResourceResolver
    Deobfuscator --> DecrypterType
    StringDecrypter --> DecrypterType
    VersionDetector --> StringDecrypter
    StringDecrypter --> DynamicDynocodeIterator
    Deobfuscator --> VersionDetector
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:28-212](), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:30-96](), [de4dot.code/deobfuscators/Eazfuscator_NET/DecrypterType.cs:28-95](), [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs:30-70](), [de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs:28-58]()

### Deobfuscation Process Flow

```mermaid
sequenceDiagram
    participant Deobfuscator
    participant StringDecrypter
    participant AssemblyResolver
    participant ResourceResolver
    participant DecrypterType

    Deobfuscator->>Deobfuscator: ScanForObfuscator()
    Deobfuscator->>DecrypterType: new DecrypterType()
    Deobfuscator->>StringDecrypter: new StringDecrypter()
    Deobfuscator->>StringDecrypter: Find()
    Deobfuscator->>AssemblyResolver: new AssemblyResolver()
    Deobfuscator->>AssemblyResolver: Find()
    Deobfuscator->>ResourceResolver: new ResourceResolver()
    Deobfuscator->>ResourceResolver: Find()
    Deobfuscator->>Deobfuscator: DetectVersion()
    
    Deobfuscator->>Deobfuscator: DeobfuscateBegin()
    Deobfuscator->>StringDecrypter: Initialize()
    Deobfuscator->>AssemblyResolver: Initialize()
    Deobfuscator->>AssemblyResolver: InitializeEmbeddedFiles()
    Deobfuscator->>ResourceResolver: Initialize()
    Deobfuscator->>ResourceResolver: MergeResources()
    
    loop For each block in method
        Deobfuscator->>Deobfuscator: DeobfuscateMethodEnd(blocks)
        Deobfuscator->>AssemblyResolver: Deobfuscate(blocks)
    end
    
    Deobfuscator->>Deobfuscator: DeobfuscateEnd()
    Deobfuscator->>StringDecrypter: CloseServer()
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:77-154]()

## String Decryption

The `StringDecrypter` class is responsible for decrypting strings obfuscated by Eazfuscator.NET. It handles different versions of the string encryption algorithm through a flexible approach.

### String Decryption Workflow

```mermaid
flowchart TD
    A["Find Decrypter Method"] --> B{"Found?"}
    B -->|Yes| C["Initialize Constants"]
    B -->|No| Z["Exit - Cannot decrypt strings"]
    C --> D["Find encrypted resource"]
    D --> E["Initialize decryption parameters"]
    E --> F["Setup encrypted string resources"]
    F --> G["Register string decrypter"]
    
    subgraph DecryptProcess ["Decryption Process"]
        H["Calculate offset"] --> I["Read encryption key"]
        I --> J["Read string flags"]
        J --> K{"Is -2 flag?"}
        K -->|Yes| L["Read redirection value"] --> H
        K -->|No| M["Read encrypted bytes"]
        M --> N["Decrypt bytes"]
        N --> O{"Check public key token"}
        O -->|Yes| P["Apply PKT transformation"]
        O -->|No| Q["Skip PKT step"]
        P --> R{"Check RLD flag"}
        Q --> R
        R -->|Yes| S["Run-length decode"]
        R -->|No| T["Skip RLD"]
        S --> U{"Check bytes flag"}
        T --> U
        U -->|Yes| V["Create string from bytes"]
        U -->|No| W["Create Unicode string"]
    end
    
    G --> DecryptProcess
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:111-234](), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-503]()

The string decrypter works by:

1. Locating the string decryption method in the obfuscated assembly
2. Finding the encrypted resource containing the strings
3. Extracting and processing various encryption parameters and flags
4. Using a decryption algorithm to restore the original strings

The class handles multiple Eazfuscator.NET versions, including:
- Older versions (1.x-3.1) with simpler encryption
- Versions 3.2+ with additional encryption layers
- Versions 5.0+ with delegated helper methods

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:102-137](), [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:31-59]()

### Key String Decryption Components

| Component | Purpose |
|-----------|---------|
| `StringDecrypter.Find()` | Locates the string decryption method and type |
| `StringDecrypter.Initialize()` | Sets up decryption constants and parameters |
| `StringDecrypter.Decrypt()` | Performs actual string decryption |
| `DecrypterType` | Helper class for magic value generation |
| `DynamicDynocodeIterator` | Handles dynamic code used in newer versions |

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:111-234](), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-503]()

## Assembly Resolution

The `AssemblyResolver` handles embedded assemblies in Eazfuscator.NET obfuscated files. These assemblies are typically encrypted and sometimes compressed.

### Assembly Resolver Structure

```mermaid
flowchart TD
    A["Find Assembly Resolver Type"] --> B["Locate InitMethod"]
    B --> C["Find Handler Method"]
    C --> D["Find Decrypt Method"]
    D --> E["Initialize AssemblyInfos"]
    E --> F["Create Decrypt Key"]
    F --> G["Process Embedded Assemblies"]
    
    subgraph ProcessEmbedded ["Process Embedded Assemblies"]
        H["Get Resource Data"] --> I{"Is Encrypted?"}
        I -->|Yes| J["Decrypt Assembly"]
        I -->|No| K["Use Raw Data"]
        J --> L{"Is Compressed?"}
        K --> L
        L -->|Yes| M["Decompress Assembly"]
        L -->|No| N["Use Current Data"]
        M --> O["Extract Assembly Name/Info"]
        N --> O
    end
    
    G --> ProcessEmbedded
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs:61-142](), [de4dot.code/deobfuscators/Eazfuscator_NET/AssemblyResolver.cs:323-360]()

The `AssemblyResolver` extracts embedded assemblies by:

1. Finding the assembly resolver type in the module
2. Locating initialization and handler methods
3. Parsing assembly information strings
4. Extracting, decrypting, and decompressing assembly data

The extracted assemblies are saved as separate files by the deobfuscator.

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:123-128]()

## Resource Resolution

The `ResourceResolver` works alongside the `AssemblyResolver` to handle encrypted resources in obfuscated assemblies.

### Resource Processing

```mermaid
flowchart TD
    A["Find Resource Resolver Type"] --> B["Find Init Method"]
    B --> C["Find Handler Method"]
    C --> D["Initialize Resource Infos"]
    D --> E["Merge Resources"]
    
    subgraph MergeResources ["Merge Resources"]
        F["Get Assembly Info"] --> G["Decrypt Resource Data"]
        G --> H["Add to Module Resources"]
    end
    
    E --> MergeResources
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/ResourceResolver.cs:39-142]()

The resource resolver:

1. Identifies the resource resolver type
2. Parses resource information strings
3. Locates embedded resources
4. Decrypts resources and adds them back to the module in a readable form

## Version Detection

The `VersionDetector` class identifies the specific version of Eazfuscator.NET used to obfuscate an assembly. This is important because different versions use different obfuscation techniques.

### Version Detection Process

```mermaid
flowchart TD
    A["Check String Decrypter Type"] --> B["Analyze String Decrypter Method"]
    B --> C["Check Type and Method Characteristics"]
    C --> D["Check Local Variables"]
    D --> E["Check Fields"]
    E --> F["Check Method Stack Size"]
    F --> G["Check Exception Handlers"]
    G --> H["Identify Specific Version"]
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:31-832]()

The version detector checks various characteristics of the string decrypter, including:

- Method signatures and access modifiers
- Local variable types and counts
- Field patterns
- Method stack size
- Exception handlers
- Other version-specific patterns

It supports a wide range of versions from 1.1 through 5.x.

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:61-832]()

## Version-specific Handling

The Eazfuscator.NET deobfuscator includes specialized handling for different versions of the obfuscator:

| Version Range | Special Characteristics |
|---------------|-------------------------|
| 1.1 - 2.3 | Basic string encryption, simpler field patterns |
| 2.4 - 2.9 | Added assembly name reflection, additional security |
| 3.0 - 3.1 | Added method decryption, -2 flag for redirection |
| 3.2+ | Added multiple integer fields, more complex encryption |
| 3.3+ | Nested types for stream helpers |
| 4.x | Dynamic code (Dynocode) for encryption parameters |
| 5.0+ | Helper methods, delegated string decryption |
| 5.1+ | Changed security check patterns |

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/VersionDetector.cs:61-832](), [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:120-132]()

## Implementation Details

### String Decryption Algorithm

The core string decryption process involves several steps:

1. Calculating an offset into the encrypted resource
2. Reading encryption parameters (keys, flags)
3. Processing special flags (like -2 for redirection)
4. Applying multiple layers of XOR operations
5. Optional run-length decoding
6. Converting bytes to strings with appropriate encoding

The decryption algorithm has evolved with each version of Eazfuscator.NET, requiring complex detection and handling.

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:462-553]()

### Dynamic Dynocode Handling

Newer versions of Eazfuscator.NET (4.x+) use dynamically generated code to calculate encryption parameters. The `DynamicDynocodeIterator` class handles this by:

1. Loading the assembly in a separate AppDomain
2. Creating the enumerable and enumerator objects
3. Executing the dynamic code to extract encryption constants
4. Passing these constants back to the main decryption process

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/StringDecrypter.cs:762-889](), [de4dot.code/deobfuscators/Eazfuscator_NET/DynamicDynocodeIterator.cs:20-80]()

### Special Case: String Decrypter Anti-Tampering

For assemblies with both VM protection and string encryption, the deobfuscator includes a workaround for an Eazfuscator.NET bug that would prevent string decryption from working:

```mermaid
flowchart TD
    A["Check if protection keeps types"] --> B{"KeepObfuscatorTypes?"}
    B -->|Yes| C["Check if decryption enabled"]
    B -->|No| Z["Skip workaround"]
    C --> D{"Has valid string value?"}
    D -->|Yes| E["Create new helper type"]
    D -->|No| Z
    E --> F["Add call to string decrypter"]
    F --> G["Insert call in module cctor"]
```

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:156-196]()

## Integration with de4dot

The Eazfuscator.NET deobfuscator integrates with de4dot's core through the standard deobfuscator interfaces:

- `IDeobfuscator` - Main interface for deobfuscation operations
- `DeobfuscatorBase` - Base class providing common functionality

The deobfuscator implements the expected lifecycle methods:

1. `DetectInternal()` - Detects Eazfuscator.NET obfuscation
2. `DeobfuscateBegin()` - Initializes components and prepares for deobfuscation
3. `DeobfuscateMethodEnd()` - Processes methods one by one
4. `DeobfuscateEnd()` - Finalizes deobfuscation and cleans up

Sources: [de4dot.code/deobfuscators/Eazfuscator_NET/Deobfuscator.cs:45-213]()

## Conclusion

The Eazfuscator.NET deobfuscator is a sophisticated component of de4dot that handles multiple versions and techniques of the Eazfuscator.NET obfuscator. Its modular design separates concerns for string decryption, assembly resolution, and resource handling, while providing specialized support for different versions of the obfuscator.

---

# Page: CryptoObfuscator Deobfuscator

# CryptoObfuscator Deobfuscator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs](de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs](de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs](de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs](de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs](de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs](de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs](de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs)
- [de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs](de4dot.code/deobfuscators/SmartAssembly/StringDecrypter.cs)

</details>



## Purpose and Scope

This document describes the CryptoObfuscator deobfuscator component of de4dot, which is responsible for reversing obfuscations applied by the commercial CryptoObfuscator tool. CryptoObfuscator is a .NET obfuscator that implements various protection techniques including string encryption, resource encryption, proxy calls, constant encryption, and anti-debugging mechanisms.

The CryptoObfuscator deobfuscator performs specialized detection and transformation operations to restore obfuscated assemblies to a more readable state. This page covers the architecture, components, and processes used to deobfuscate CryptoObfuscator-protected assemblies.

For general information about the deobfuscation framework, see [Deobfuscation Framework](#3). For information about other obfuscator-specific deobfuscators, see [Other Deobfuscators](#5.5).

## Architecture Overview

The CryptoObfuscator deobfuscator consists of multiple specialized components that work together to identify and reverse different aspects of the CryptoObfuscator protection.

```mermaid
classDiagram
    class DeobfuscatorBase {
        +Detect()
        +DeobfuscateBegin()
        +DeobfuscateEnd()
    }
    
    class CryptoObfuscator {
        -ResourceDecrypter resourceDecrypter
        -StringDecrypter stringDecrypter
        -ConstantsDecrypter constantsDecrypter
        -ProxyCallFixer proxyCallFixer
        -ResourceResolver resourceResolver
        -AssemblyResolver assemblyResolver
        -TamperDetection tamperDetection
        -AntiDebugger antiDebugger
        +Detect()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd()
        +DeobfuscateEnd()
    }
    
    DeobfuscatorBase <|-- CryptoObfuscator
    
    class ResourceDecrypter {
        -desEncryptedFlag
        -deflatedFlag
        -bitwiseNotEncryptedFlag
        +Decrypt(Stream)
    }
    
    class StringDecrypter {
        -decryptedData
        +Decrypt(int, int)
    }
    
    class ProxyCallFixer {
        -methodToType
        +FindDelegateCreator()
    }
    
    class ConstantsDecrypter {
        -constantsData
        +DecryptInt32(int)
        +DecryptInt64(int)
        +DecryptSingle(int)
        +DecryptDouble(int)
    }
    
    class ResourceResolver {
        +MergeResources()
    }
    
    class AssemblyResolver {
        -assemblyInfos
        +Find()
    }
    
    class TamperDetection {
        +Find()
    }
    
    class AntiDebugger {
        +Find()
    }
    
    CryptoObfuscator --> ResourceDecrypter
    CryptoObfuscator --> StringDecrypter
    CryptoObfuscator --> ConstantsDecrypter
    CryptoObfuscator --> ProxyCallFixer
    CryptoObfuscator --> ResourceResolver
    CryptoObfuscator --> AssemblyResolver
    CryptoObfuscator --> TamperDetection
    CryptoObfuscator --> AntiDebugger
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs](), [de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs]()

## Deobfuscation Process

The CryptoObfuscator deobfuscator follows a specific process to identify and reverse different protection mechanisms:

```mermaid
flowchart TD
    Start(["Start"]) --> Detect["Detect CryptoObfuscator"]
    Detect --> FindAntiProtection["Find Anti-Protection Mechanisms"]
    FindAntiProtection --> InitDecrypters["Initialize Decrypters"]
    InitDecrypters --> DecryptStrings["Decrypt Strings"]
    DecryptStrings --> FixProxyCalls["Fix Proxy Method Calls"]
    FixProxyCalls --> DecryptConstants["Decrypt Constants"]
    DecryptConstants --> ResolveResources["Resolve Resources"]
    ResolveResources --> ResolveAssemblies["Resolve Embedded Assemblies"]
    ResolveAssemblies --> End(["End"])
    
    subgraph "Anti-Protection"
    FindTamper["Find Tamper Detection"]
    FindDebugger["Find Anti-Debugger"]
    end
    
    FindAntiProtection --> FindTamper
    FindAntiProtection --> FindDebugger
    
    subgraph "Initialization"
    InitResourceDecrypter["Initialize ResourceDecrypter"]
    InitStringDecrypter["Initialize StringDecrypter"]
    InitConstantsDecrypter["Initialize ConstantsDecrypter"]
    InitProxyCallFixer["Initialize ProxyCallFixer"]
    end
    
    InitDecrypters --> InitResourceDecrypter
    InitDecrypters --> InitStringDecrypter
    InitDecrypters --> InitConstantsDecrypter
    InitDecrypters --> InitProxyCallFixer
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs:35-44](), [de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs:40-45](), [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:39-58](), [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:44-67]()

## Key Components

### Resource Decryption

The `ResourceDecrypter` handles the decryption of resources that were encrypted by CryptoObfuscator. It supports different types of encryption:

1. DES encryption - Uses a DES crypto provider to decrypt the resource
2. Deflation/compression - Uses DeflateStream to decompress the resource
3. Bitwise NOT encryption - Each byte is transformed by bitwise NOT operation

The decrypter adapts to different .NET framework types (Desktop, Silverlight, Compact Framework) since CryptoObfuscator uses different encryption strategies for each.

```mermaid
flowchart TD
    Start(["Decrypt Resource"]) --> ReadHeader["Read Flags Byte"]
    ReadHeader --> CheckDES{"DES Encrypted?"}
    CheckDES -->|"Yes"| DESDecrypt["Decrypt using DES"]
    DESDecrypt --> CheckDeflated
    CheckDES -->|"No"| CheckDeflated{"Deflated?"}
    CheckDeflated -->|"Yes"| Decompress["Decompress using DeflateStream"]
    Decompress --> CheckBitwiseNot
    CheckDeflated -->|"No"| CheckBitwiseNot{"Bitwise NOT?"}
    CheckBitwiseNot -->|"Yes"| BitwiseNot["Apply Bitwise NOT to each byte"]
    BitwiseNot --> ReturnData
    CheckBitwiseNot -->|"No"| ReturnData["Return Data"]
    ReturnData --> End(["End"])
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:321-405]()

### String Decryption

The `StringDecrypter` identifies and decrypts strings that were encrypted by CryptoObfuscator. It works by:

1. Finding the string decrypter type in the assembly
2. Locating the encrypted string resource
3. Using the `ResourceDecrypter` to decrypt the string resource data
4. Providing a method to decrypt individual strings at runtime

```
StringDecrypter.Find() → Find string decrypter type and method
StringDecrypter.Initialize() → Decrypt string resource using ResourceDecrypter
StringDecrypter.Decrypt() → Extract individual strings from decrypted data
```

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/StringDecrypter.cs:39-89]()

### Proxy Call Fixing

The `ProxyCallFixer` is responsible for identifying and replacing proxy method calls with direct calls to the original methods. CryptoObfuscator creates proxy methods to hide real method references, making the code harder to follow.

The component handles different types of proxy calls:
- Regular method calls (Call/Callvirt)
- Constructor calls (Call to .ctor)
- Object instantiation (Newobj)

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ProxyCallFixer.cs:27-162]()

### Constants Decryption

The `ConstantsDecrypter` handles the decryption of constants (integers, floats, arrays) that were encrypted by CryptoObfuscator. It works by:

1. Finding the constant decrypter type in the assembly
2. Locating the encrypted constants resource
3. Using the `ResourceDecrypter` to decrypt the resource
4. Providing methods to decrypt different types of constants

Supported constant types:
- Int32 (`DecryptInt32`)
- Int64 (`DecryptInt64`)
- Single (float) (`DecryptSingle`)
- Double (`DecryptDouble`)
- Arrays of primitive types

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ConstantsDecrypter.cs:27-184]()

### Assembly and Resource Resolution

CryptoObfuscator can embed referenced assemblies as encrypted resources. Two components handle this:

1. **AssemblyResolver** - Finds and extracts embedded assemblies
   - Identifies the resolver type in the module
   - Finds all embedded assemblies in resources
   - Provides information to extract the assemblies

2. **ResourceResolver** - Handles merging of encrypted resources
   - Finds the resolver initialization method
   - Uses `ResourceDecrypter` to decrypt resources
   - Merges the decrypted resources back into the assembly

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/AssemblyResolver.cs:28-161](), [de4dot.code/deobfuscators/CryptoObfuscator/ResourceResolver.cs:27-146]()

### Anti-Protection Mechanisms

CryptoObfuscator includes several anti-tampering and anti-debugging mechanisms that the deobfuscator needs to identify and neutralize:

1. **TamperDetection** - Identifies code that checks assembly integrity
   - Detects different implementations based on the framework type
   - Handles strong name signature verification checks
   - Works with Desktop, Silverlight, and Compact Framework versions

2. **AntiDebugger** - Identifies anti-debugging code
   - Finds methods that detect debuggers
   - Looks for API calls commonly used for debugger detection
   - Examines strings related to debugger detection

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs:24-152](), [de4dot.code/deobfuscators/CryptoObfuscator/AntiDebugger.cs:24-94]()

## Framework Compatibility

The CryptoObfuscator deobfuscator supports different .NET framework types, each with their own specific implementation details:

| Framework Type | Resource Decryption | Tamper Detection | Anti-Debugging |
|----------------|--------------------|--------------------|----------------|
| Desktop | DES encryption, deflation | Strong name verification | Uses kernel32 APIs |
| Silverlight | Bitwise NOT encryption | Public key token validation | Custom detection |
| Compact Framework | DES encryption | Public key token validation | Custom detection |

This multi-framework support is important because CryptoObfuscator implements different protection strategies depending on the target framework.

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/ResourceDecrypter.cs:51-67](), [de4dot.code/deobfuscators/CryptoObfuscator/TamperDetection.cs:51-69]()

## Utility Functions

The `CoUtils` class provides utility functions specifically for CryptoObfuscator deobfuscation:

1. Resource name handling
   - Decrypting resource names that were encrypted
   - Finding resources by name or pattern
   - Converting between different string formats

2. String operations
   - XOR cipher for string decryption
   - Special character handling
   - Base64 conversions

These utilities support the core deobfuscation functionality across multiple components.

Sources: [de4dot.code/deobfuscators/CryptoObfuscator/CoUtils.cs:28-116]()

## Technical Workflow

The full technical workflow of the CryptoObfuscator deobfuscator involves these steps:

1. **Detection** - Identify if the assembly is protected with CryptoObfuscator
2. **Anti-Protection** - Find and neutralize tamper detection and anti-debugging code
3. **Initialization** - Set up decrypters for resources, strings, and constants
4. **String Decryption** - Replace encrypted string references with their decrypted values
5. **Proxy Call Fixing** - Replace proxy method calls with direct calls
6. **Constant Decryption** - Replace encrypted constants with their actual values
7. **Resource Resolution** - Decrypt and merge resources
8. **Assembly Resolution** - Extract embedded assemblies

This process restores the protected assembly to a more readable and analyzable state, allowing for further reverse engineering.

---

# Page: Other Deobfuscators

# Other Deobfuscators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs](de4dot.code/deobfuscators/CryptoObfuscator/Deobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs](de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/ArrayBlockState.cs](de4dot.code/deobfuscators/DeepSea/ArrayBlockState.cs)
- [de4dot.code/deobfuscators/DeepSea/AssemblyResolver.cs](de4dot.code/deobfuscators/DeepSea/AssemblyResolver.cs)
- [de4dot.code/deobfuscators/DeepSea/CastDeobfuscator.cs](de4dot.code/deobfuscators/DeepSea/CastDeobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs](de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs)
- [de4dot.code/deobfuscators/DeepSea/DsInlinedMethodsFinder.cs](de4dot.code/deobfuscators/DeepSea/DsInlinedMethodsFinder.cs)
- [de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs](de4dot.code/deobfuscators/DeepSea/DsMethodCallInliner.cs)
- [de4dot.code/deobfuscators/DeepSea/DsUtils.cs](de4dot.code/deobfuscators/DeepSea/DsUtils.cs)
- [de4dot.code/deobfuscators/DeepSea/FieldsRestorer.cs](de4dot.code/deobfuscators/DeepSea/FieldsRestorer.cs)
- [de4dot.code/deobfuscators/DeepSea/ResolverBase.cs](de4dot.code/deobfuscators/DeepSea/ResolverBase.cs)
- [de4dot.code/deobfuscators/DeepSea/ResourceResolver.cs](de4dot.code/deobfuscators/DeepSea/ResourceResolver.cs)
- [de4dot.code/deobfuscators/DeepSea/StringDecrypter.cs](de4dot.code/deobfuscators/DeepSea/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs](de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MaxtoCode/CryptDecrypter.cs](de4dot.code/deobfuscators/MaxtoCode/CryptDecrypter.cs)
- [de4dot.code/deobfuscators/MaxtoCode/Decrypter6.cs](de4dot.code/deobfuscators/MaxtoCode/Decrypter6.cs)
- [de4dot.code/deobfuscators/MaxtoCode/DecrypterInfo.cs](de4dot.code/deobfuscators/MaxtoCode/DecrypterInfo.cs)
- [de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs](de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MaxtoCode/EncryptionInfos.cs](de4dot.code/deobfuscators/MaxtoCode/EncryptionInfos.cs)
- [de4dot.code/deobfuscators/MaxtoCode/MainType.cs](de4dot.code/deobfuscators/MaxtoCode/MainType.cs)
- [de4dot.code/deobfuscators/MaxtoCode/McKey.cs](de4dot.code/deobfuscators/MaxtoCode/McKey.cs)
- [de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs](de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/MaxtoCode/PeHeader.cs](de4dot.code/deobfuscators/MaxtoCode/PeHeader.cs)
- [de4dot.code/deobfuscators/MethodBodyParser.cs](de4dot.code/deobfuscators/MethodBodyParser.cs)
- [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs](de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs](de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs)
- [de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs](de4dot.code/deobfuscators/dotNET_Reactor/v3/Deobfuscator.cs)

</details>



This page provides an overview of the additional deobfuscators implemented in de4dot that handle less common or specialized .NET obfuscators. While the main deobfuscators (Confuser, .NET Reactor, Eazfuscator.NET, and CryptoObfuscator) are covered in separate dedicated pages, this page documents the implementation details of deobfuscators for DeepSea, MaxtoCode, SmartAssembly, Dotfuscator, and Xenocode obfuscators.

## Common Architecture

All deobfuscators in de4dot follow a similar architectural pattern, inheriting from a common base class and implementing specialized functionality for their target obfuscator.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        +Detect() int
        #abstract ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- "DeepSea"
    DeobfuscatorBase <|-- "MaxtoCode"
    DeobfuscatorBase <|-- "SmartAssembly"
    DeobfuscatorBase <|-- "Dotfuscator"
    DeobfuscatorBase <|-- "Xenocode"
```

Each deobfuscator has a corresponding `DeobfuscatorInfo` class that provides metadata, command-line options, and factory methods to create instances of the deobfuscator. The deobfuscation process typically follows these stages:

1. **Detection**: Identifying if an assembly was obfuscated by the specific obfuscator
2. **Initialization**: Setting up deobfuscation components
3. **String Decryption**: Finding and handling encrypted strings
4. **Resource Decryption**: Processing encrypted resources
5. **Method Deobfuscation**: Cleaning up method bodies
6. **Post-Processing**: Final cleanup tasks

Sources: [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs:26-281](), [de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs:26-232](), [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs:26-525](), [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs:26-130](), [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs:26-162]()

## DeepSea Deobfuscator

### Overview

The DeepSea deobfuscator handles assemblies obfuscated with DeepSea Obfuscator, supporting versions 1.x through 4.1. It implements multiple specialized components to address the various obfuscation techniques used by DeepSea.

```mermaid
graph TD
    DeepSea["DeepSea Deobfuscator"] --> SD["StringDecrypter"]
    DeepSea --> RR["ResourceResolver"]
    DeepSea --> AR["AssemblyResolver"]
    DeepSea --> FR["FieldsRestorer"]
    DeepSea --> ABS["ArrayBlockState"]
    DeepSea --> CD["CastDeobfuscator"]
    DeepSea --> MCI["MethodCallInliner"]
    
    SD --> V13["V1.3 Decrypter"]
    SD --> V40["V4.0 Decrypter"]
    SD --> V41["V4.1 Decrypter"]
    
    RR --> RV3["Resources V3"]
    RR --> RV4["Resources V4"]
    RR --> RV41["Resources V4.1"]
    
    AR --> AV3["Assembly V3"]
    AR --> AV4["Assembly V4"]
    AR --> AV41["Assembly V4.1"]
```

### Key Components

#### StringDecrypter

The StringDecrypter handles encrypted strings in DeepSea-obfuscated assemblies. It supports three different algorithms corresponding to different versions of the obfuscator:

- **Version 1.3**: Uses a switch-based decryption with XOR operation
- **Version 4.0**: Uses a more complex three-argument decryption with an XOR key derived from the assembly's public key token
- **Version 4.1**: Uses different decryption algorithms for trial and retail versions

```csharp
// Example of Version 1.3 string decryption (simplified)
string Decrypt(int magic2) {
    var encryptedString = encryptedStrings[magic ^ magic2];
    var sb = new StringBuilder(encryptedString.Length);
    for (int i = 0; i < encryptedString.Length; i++)
        sb.Append((char)(encryptedString[i] ^ key[(magic2 + i) % key.Length]));
    return sb.ToString();
}
```

#### ResourceResolver

The ResourceResolver handles encrypted resources, which may contain embedded assemblies or other assets. It supports multiple versions with different encryption schemes:

```csharp
// Simplified decryption method for V3 resources
byte[] DecryptResourceV3(byte[] data) {
    // Decrypt starting from position 1, using byte[0] as the key
    for (int i = 1; i < data.Length; i++)
        data[i] ^= (byte)(i - 1 + data[0]);
    // Inflate if the decrypted data isn't a PE file
    return InflateIfNeeded(data, 1, data.Length - 1);
}
```

#### AssemblyResolver

The AssemblyResolver extracts embedded assemblies that have been encrypted and embedded as resources:

```csharp
// Gets assembly infos based on version
public IEnumerable<AssemblyInfo> GetAssemblyInfos() {
    switch (version) {
    case Version.V3Old:
        return GetAssemblyInfos(resource => DecryptResourceV3Old(resource));
    case Version.V3:
        return GetAssemblyInfos(resource => DecryptResourceV3(resource));
    case Version.V4:
    case Version.V404:
        return GetAssemblyInfosV4();
    case Version.V41:
        return GetAssemblyInfosV41();
    // ...other versions
    }
}
```

#### FieldsRestorer

DeepSea 4.x can move fields from a class to a struct as an obfuscation technique. The FieldsRestorer component restores these fields to their original classes:

```csharp
public void Deobfuscate(Blocks blocks) {
    // Replace field references with the restored field
    foreach (var instr in blocks.AllInstructions) {
        if (instr.Instruction.OpCode.Code != Code.Ldflda && 
            instr.Instruction.OpCode.Code != Code.Ldfld)
            continue;
            
        var field = instr.Instruction.Operand as IField;
        var originalField = GetOriginalField(field);
        if (originalField != null)
            instr.Instruction = new Instruction(instr.Instruction.OpCode, originalField);
    }
}
```

#### ArrayBlockDeobfuscator

This component handles a specific type of control flow obfuscation where array values are used to obfuscate the code flow:

```csharp
protected override bool Deobfuscate(Block block) {
    for (int i = 0; i < block.Instructions.Count; i++) {
        // Try to deobfuscate patterns like:
        // ldloc array
        // ldc.i4 index
        // ldelem.i4
        // ...with a constant value that can be determined
    }
}
```

Sources: [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs:76-280](), [de4dot.code/deobfuscators/DeepSea/StringDecrypter.cs:28-824](), [de4dot.code/deobfuscators/DeepSea/ResourceResolver.cs:26-353](), [de4dot.code/deobfuscators/DeepSea/AssemblyResolver.cs:28-499](), [de4dot.code/deobfuscators/DeepSea/ArrayBlockDeobfuscator.cs:27-223]()

## MaxtoCode Deobfuscator

### Overview

MaxtoCode is an advanced obfuscator that employs heavy encryption for method bodies, strings, and resources. The MaxtoCode deobfuscator handles these encryption schemes across multiple versions (V1-V8).

```mermaid
graph TD
    MaxtoCode["MaxtoCode Deobfuscator"] --> MT["MainType"]
    MaxtoCode --> MD["MethodsDecrypter"]
    MaxtoCode --> SD["StringDecrypter"]
    MaxtoCode --> DI["DecrypterInfo"]
    MaxtoCode --> PH["PeHeader"]
    
    MD --> MI["MethodInfos"]
    MD --> ED["EncryptionVersion"]
    
    MI --> Dec1["Decrypt1-11"]
    MI --> Dec2["Decrypt2-9"]
    MI --> Dec3["Decrypt3-10"]
    MI --> Dec4["Decrypt4-12"]
    
    PH --> EVD["Version Detection"]
    
    EVD --> V1["Version 1"]
    EVD --> V2["Version 2"]
    EVD --> VN["..."]
    EVD --> V8["Version 8"]
```

### Key Components

#### MethodsDecrypter

The core of MaxtoCode obfuscation is method body encryption. The MethodsDecrypter handles multiple encryption algorithms to decrypt method bodies:

```csharp
public bool Decrypt(ref DumpedMethods dumpedMethods) {
    // Initialize method infos with encryption keys
    var methodInfos = new MethodInfos(module, mainType, peImage, peHeader, mcKey);
    methodInfos.InitializeInfos();
    
    // For each encrypted method
    foreach (var method in GetDecryptableMethods()) {
        // Look up the decrypted method body
        var methodBody = methodInfos.Lookup((uint)method.RVA);
        if (methodBody == null)
            continue;
            
        // Parse the method body and add it to dumped methods
        var mbHeader = MethodBodyParser.ParseMethodBody(
            methodBody.body, out var code, out var extraSections);
            
        dumpedMethods.Add(new DumpedMethod {
            token = method.MetadataToken.ToInt32(),
            code = code,
            extraSections = extraSections,
            flags = mbHeader.flags,
            maxStack = mbHeader.maxStack,
            localVarSigTok = mbHeader.localVarSigTok,
        });
    }
    
    return dumpedMethods.Count > 0;
}
```

The actual decryption uses a large variety of algorithms, each specific to a version of MaxtoCode:

```csharp
// Example of one decryption algorithm (simplified)
byte[] Decrypt3(byte[] encrypted, int offset) {
    // Complex decryption involving bit shifts
    uint key0 = mcKey.ReadUInt32(offset + 0 * 4);
    uint key3 = mcKey.ReadUInt32(offset + 3 * 4);
    
    byte[] decrypted = new byte[encrypted.Length & ~7];
    
    for (int i = 0; i < encrypted.Length / 8; i++) {
        uint x = BitConverter.ToUInt32(encrypted, i * 8);
        uint y = BitConverter.ToUInt32(encrypted, i * 8 + 4);
        
        // Apply multiple bit shifts
        foreach (var shift in decrypt3Shifts) {
            int shift1 = 32 - shift;
            uint x1 = (y >> shift1) + (x << shift);
            uint y1 = (x >> shift1) + (y << shift);
            x = x1;
            y = y1;
        }
        
        // XOR with keys
        // ...store result...
    }
    
    return decrypted;
}
```

#### PeHeader and Encryption Version Detection

MaxtoCode obfuscator has evolved through multiple versions, each with unique encryption schemes. The deobfuscator detects the version by examining the PE header:

```csharp
static EncryptionVersion GetHeaderOffsetAndVersion(MyPEImage peImage, out uint headerOffset) {
    // Try to detect version based on PE header patterns
    // ...
    
    foreach (var section in peImage.Sections) {
        version = GetHeaderOffsetAndVersion(section, peImage, out headerOffset);
        if (version != EncryptionVersion.Unknown)
            return version;
    }
    
    return EncryptionVersion.Unknown;
}
```

A comprehensive database of version signatures helps with detection:

```csharp
public static readonly EncryptionInfo[] McKey8C0h = new EncryptionInfo[] {
    // 462FA2D2 = Wed, 25 Apr 2007 18:49:54 (3.20)
    // 471299D3 = Sun, 14 Oct 2007 22:36:03 (3.22)
    new EncryptionInfo {
        MagicLo = 0x6AA13B13,
        MagicHi = 0xD72B991F,
        Version = EncryptionVersion.V1,
    },
    // 482384FB = Thu, 08 May 2008 22:55:55 (3.36)
    new EncryptionInfo {
        MagicLo = 0x6A713B13,
        MagicHi = 0xD72B891F,
        Version = EncryptionVersion.V2,
    },
    // ... more version signatures
};
```

Sources: [de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs:47-232](), [de4dot.code/deobfuscators/MaxtoCode/MethodsDecrypter.cs:31-855](), [de4dot.code/deobfuscators/MaxtoCode/EncryptionInfos.cs:20-203](), [de4dot.code/deobfuscators/MaxtoCode/PeHeader.cs:36-138]()

## SmartAssembly Deobfuscator

### Overview

The SmartAssembly deobfuscator handles assemblies obfuscated with Red Gate's SmartAssembly. It supports various obfuscation techniques including string encryption, resource encryption, assembly embedding, and protective measures.

```mermaid
graph TD
    SA["SmartAssembly Deobfuscator"] --> SD["StringDecrypter"]
    SA --> RDI["ResourceDecrypterInfo"]
    SA --> RD["ResourceDecrypter"]
    SA --> ARI["AssemblyResolverInfo"]
    SA --> AR["AssemblyResolver"]
    SA --> RRI["ResourceResolverInfo"]
    SA --> RR["ResourceResolver"]
    SA --> AER["AutomatedErrorReportingFinder"]
    SA --> TPR["TamperProtectionRemover"]
    SA --> PCF["ProxyCallFixer"]
    SA --> MMI["MemoryManagerInfo"]
    
    SD --> SDI["StringDecrypterInfo"]
    
    AR --> DR["DecryptResource"]
    
    RR --> MR["MergeResources"]
```

### Key Components

#### String Decryption

SmartAssembly uses a complex string decryption system that can include multiple decrypters:

```csharp
void InitStringDecrypterInfos() {
    // Find all string encoder classes
    var stringEncoderClassFinder = new StringEncoderClassFinder(module, DeobfuscatedFile);
    stringEncoderClassFinder.Find();
    
    // Create info objects for each string decoder
    foreach (var info in stringEncoderClassFinder.StringsEncoderInfos) {
        var sinfo = new StringDecrypterInfo(module, info.StringDecrypterClass) {
            GetStringDelegate = info.GetStringDelegate,
            StringsType = info.StringsType,
            CreateStringDelegateMethod = info.CreateStringDelegateMethod,
        };
        stringDecrypterInfos.Add(sinfo);
    }
    
    // Initialize the decrypters
    // There may be more than one string decrypter, and they may depend on each other
    var initd = new Dictionary<StringDecrypterInfo, bool>(stringDecrypterInfos.Count);
    while (initd.Count != stringDecrypterInfos.Count) {
        // Try to initialize each decrypter
        // ...
        
        // Once initialized, add it to the static string inliner
        staticStringInliner.Add(info.StringDecrypterMethod, (method, gim, args) => {
            return decrypter.Decrypt(0, (int)args[0]);
        });
    }
}
```

#### Resource and Assembly Handling

SmartAssembly can embed encrypted resources and assemblies:

```csharp
void DumpEmbeddedAssemblies() {
    assemblyResolver.ResolveResources();
    foreach (var tuple in assemblyResolver.GetDecryptedResources()) {
        DeobfuscatedFile.CreateAssemblyFile(
            tuple.Item2,
            tuple.Item1.simpleName,
            null
        );
        AddResourceToBeRemoved(
            tuple.Item1.resource,
            $"Embedded assembly: {tuple.Item1.assemblyName}"
        );
    }
}

bool DecryptResources() {
    if (!resourceResolver.CanDecryptResource())
        return false;
    var info = resourceResolver.MergeResources();
    if (info == null)
        return true;
    AddResourceToBeRemoved(info.resource, "Encrypted resources");
    assemblyResolver.ResolveResources();
    return true;
}
```

#### Security Features Removal

SmartAssembly adds various security features that can be removed:

```csharp
void RemoveAutomatedErrorReportingCode(Blocks blocks) {
    if (!options.RemoveAutomatedErrorReporting)
        return;
    if (automatedErrorReportingFinder.Remove(blocks))
        Logger.v("Removed Automated Error Reporting code");
}

void RemoveTamperProtection(Blocks blocks) {
    if (!options.RemoveTamperProtection)
        return;
    if (tamperProtectionRemover.Remove(blocks))
        Logger.v("Removed Tamper Protection code");
}

void RemoveMemoryManagerStuff() {
    if (!canRemoveTypes || !options.RemoveMemoryManager)
        return;
    AddTypeToBeRemoved(memoryManagerInfo.Type, "Memory manager type");
}
```

Sources: [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs:60-524]()

## Dotfuscator Deobfuscator

### Overview

The Dotfuscator deobfuscator handles assemblies obfuscated with PreEmptive Solutions' Dotfuscator. It is relatively simple compared to other deobfuscators, focusing primarily on string decryption and control flow restoration.

```mermaid
graph TD
    DF["Dotfuscator Deobfuscator"] --> SD["StringDecrypter"]
    DF --> CFC["CflowDecrypter"]
    DF --> SBD["StringBuilderDecrypter"]
    
    SD --> DI["DecrypterInfo"]
    SD --> Decrypt["Decrypt Method"]
    
    CFC --> CFCL["CflowClean Method"]
    
    SBD --> SBCL["StringBuilderClean Method"]
```

### Key Components

#### String Decryption

Dotfuscator's string decryption is relatively straightforward, typically using simple XOR operations:

```csharp
public string Decrypt(IMethod method, string s, int value) {
    // Convert from Base64
    byte[] bytes;
    try {
        bytes = Convert.FromBase64String(s);
    }
    catch {
        return s;
    }
    
    // Simple XOR decryption
    for (int i = 0; i < bytes.Length; i++)
        bytes[i] = (byte)(bytes[i] ^ (byte)(value + i));
    
    return Encoding.UTF8.GetString(bytes);
}
```

#### Control Flow Cleaning

The `CflowDecrypter` removes Dotfuscator's control flow obfuscation:

```csharp
public void CflowClean() {
    // Find obfuscated control flow patterns and restore them
    foreach (var type in module.GetTypes()) {
        foreach (var method in type.Methods) {
            if (!method.HasBody)
                continue;
            
            // Look for and clean control flow patterns
            // ...
        }
    }
}
```

#### StringBuilder Decryption

Dotfuscator sometimes builds strings using StringBuilder operations to hide the actual string content. The `StringBuilderDecrypter` handles this:

```csharp
public void StringBuilderClean() {
    foreach (var type in module.GetTypes()) {
        foreach (var method in type.Methods) {
            if (!method.HasBody)
                continue;
            
            // Find patterns like:
            //   new StringBuilder()
            //   .Append("a")
            //   .Append("b")
            //   .ToString()
            // And convert them to:
            //   "ab"
        }
    }
}
```

Sources: [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs:44-129]()

## Xenocode Deobfuscator

### Overview

The Xenocode deobfuscator handles assemblies obfuscated with Xenocode (now Spoon/Turbo) Obfuscator. It is the simplest of the deobfuscators in this category, focusing primarily on string decryption and cleaning up obfuscator-specific artifacts.

```mermaid
graph TD
    XC["Xenocode Deobfuscator"] --> SD["StringDecrypter"]
    XC --> XA["XenocodeAttribute"]
    XC --> RT["RemoveInvalidAttributes"]
    XC --> FTWM["FindTypeWithThousandsOfMethods"]
    
    SD --> Decrypt["Decrypt Method"]
    
    XA --> FXA["FindXenocodeAttribute Method"]
    
    FTWM --> ITWM["IsTypeWithThousandsOfMethods Method"]
```

### Key Components

#### String Decryption

Xenocode's string decryption is very simple:

```csharp
public string Decrypt(string s, int key) {
    var sb = new StringBuilder(s.Length);
    for (int i = 0; i < s.Length; i++)
        sb.Append((char)(s[i] ^ key));
    return sb.ToString();
}
```

#### Obfuscator Type Removal

The deobfuscator can identify and remove obfuscator-specific types:

```csharp
TypeDef FindTypeWithThousandsOfMethods() {
    foreach (var type in module.Types) {
        if (IsTypeWithThousandsOfMethods(type))
            return type;
    }
    return null;
}

bool IsTypeWithThousandsOfMethods(TypeDef type) {
    // Check for:
    // - Not public type
    // - No fields, events, or properties
    // - Large number of methods (>100)
    // - Each method is private, non-static, has a body with only 1 instruction
    // ...
}
```

#### Invalid Attribute Removal

Xenocode can add attributes with invalid constructors:

```csharp
void RemoveInvalidAttributes(IHasCustomAttribute hca) {
    if (!CanRemoveTypes || hca == null)
        return;
    
    for (int i = hca.CustomAttributes.Count - 1; i >= 0; i--) {
        var ca = hca.CustomAttributes[i];
        if (ca.Constructor == null)
            hca.CustomAttributes.RemoveAt(i);
    }
}
```

Sources: [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs:42-162]()

## Deobfuscator Configuration and Command-Line Options

Each deobfuscator provides specific command-line options to control its behavior:

### DeepSea Options

```
-p ds                   # Select DeepSea deobfuscator
--ds-inline             # Inline short methods (default: true)
--ds-remove-inlined     # Remove inlined methods (default: true)
--ds-rsrc               # Decrypt resources (default: true)
--ds-embedded           # Dump embedded assemblies (default: true)
--ds-fields             # Restore fields (default: true)
--ds-keys               # Rename resource keys (default: true)
--ds-casts              # Deobfuscate casts (default: true)
```

### MaxtoCode Options

```
-p mc                   # Select MaxtoCode deobfuscator
--mc-cp <int>           # String code page (default: 936)
```

### SmartAssembly Options

```
-p sa                   # Select SmartAssembly deobfuscator
--sa-error              # Remove automated error reporting code (default: true)
--sa-tamper             # Remove tamper protection code (default: true)
--sa-memory             # Remove memory manager code (default: true)
```

### Dotfuscator Options

```
-p df                   # Select Dotfuscator deobfuscator
```

### Xenocode Options

```
-p xc                   # Select Xenocode deobfuscator
```

Sources: [de4dot.code/deobfuscators/DeepSea/Deobfuscator.cs:27-73](), [de4dot.code/deobfuscators/MaxtoCode/Deobfuscator.cs:30-44](), [de4dot.code/deobfuscators/SmartAssembly/Deobfuscator.cs:26-57](), [de4dot.code/deobfuscators/Dotfuscator/Deobfuscator.cs:26-41](), [de4dot.code/deobfuscators/Xenocode/Deobfuscator.cs:25-39]()

---

# Page: Post-Processing

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/renamer/Renamer.cs](de4dot.code/renamer/Renamer.cs)
- [de4dot.code/renamer/asmmodules/EventDef.cs](de4dot.code/renamer/asmmodules/EventDef.cs)
- [de4dot.code/renamer/asmmodules/MethodDef.cs](de4dot.code/renamer/asmmodules/MethodDef.cs)
- [de4dot.code/renamer/asmmodules/Module.cs](de4dot.code/renamer/asmmodules/Module.cs)
- [de4dot.code/renamer/asmmodules/Modules.cs](de4dot.code/renamer/asmmodules/Modules.cs)
- [de4dot.code/renamer/asmmodules/PropertyDef.cs](de4dot.code/renamer/asmmodules/PropertyDef.cs)
- [de4dot.code/renamer/asmmodules/RefDict.cs](de4dot.code/renamer/asmmodules/RefDict.cs)
- [de4dot.code/renamer/asmmodules/TypeDef.cs](de4dot.code/renamer/asmmodules/TypeDef.cs)

</details>



Post-processing in de4dot refers to the final stages of deobfuscation that improve code readability after the main obfuscation-specific transforms have been applied. This includes renaming obfuscated symbols to more meaningful names and restoring obfuscated structural elements like properties and events. These steps make the deobfuscated code significantly more understandable and closer to its original form.

For information about the specific deobfuscators that run before post-processing, see [Obfuscator-Specific Deobfuscators](#5). For details about the overall deobfuscation pipeline, see [Deobfuscation Pipeline](#2.2).

## Overview of Post-Processing

Post-processing is executed after the obfuscator-specific deobfuscation is complete. It applies generic improvements to make the code more readable, regardless of which obfuscator was used.

```mermaid
flowchart TB
    subgraph "Deobfuscation Pipeline"
        ObfDetect["Obfuscator Detection"]
        SpecificDeob["Obfuscator-Specific Deobfuscation"]
        PostProc["Post-Processing"]
    end
    
    subgraph "Post-Processing Components"
        SymbolRenamer["Symbol Renamer"]
        TypeRestorer["Type Restorer"]
        PropEventRestorer["Property/Event Restorer"]
        ResourceRenamer["Resource Renamer"]
    end

    ObfDetect --> SpecificDeob
    SpecificDeob --> PostProc
    PostProc --> SymbolRenamer
    SymbolRenamer --> TypeRestorer
    TypeRestorer --> PropEventRestorer
    PropEventRestorer --> ResourceRenamer
```

Sources: [de4dot.code/renamer/Renamer.cs:232-251]()

## Symbol Renaming

The Symbol Renamer is responsible for replacing obfuscated symbol names with more meaningful alternatives. It handles renaming of various symbol types, which can be configured via `RenamerFlags`.

```mermaid
classDiagram
    class "Renamer" {
        +RenamerFlags RenamerFlags
        +bool RenameNamespaces
        +bool RenameTypes
        +bool RenameProperties
        +bool RenameEvents
        +bool RenameFields
        +bool RenameMethods
        +bool RenameMethodArgs
        +bool RenameGenericParams
        +void Rename()
    }
    
    class "RenamerFlags" {
        <<enumeration>>
        RenameNamespaces
        RenameTypes
        RenameProperties
        RenameEvents
        RenameFields
        RenameMethods
        RenameMethodArgs
        RenameGenericParams
        RestoreProperties
        RestorePropertiesFromNames
        RestoreEvents
        RestoreEventsFromNames
        DontCreateNewParamDefs
        DontRenameDelegateFields
    }
    
    "Renamer" --> "RenamerFlags"
```

Sources: [de4dot.code/renamer/Renamer.cs:30-45](), [de4dot.code/renamer/Renamer.cs:47-174]()

### Renaming Process Flow

The renaming process follows a specific order to ensure all symbol references are correctly updated:

```mermaid
flowchart TD
    Start["Start Renaming"] --> RenameResourceKeys["Rename Resource Keys"]
    RenameResourceKeys --> RenameTypeDefs["Rename Type Definitions"]
    RenameTypeDefs --> RenameTypeRefs["Rename Type References"]
    RenameTypeRefs --> RestorePropEvents["Restore Properties and Events"]
    RestorePropEvents --> PrepareMemberRename["Prepare Member Renames"]
    PrepareMemberRename --> RenameMemberDefs["Rename Member Definitions"]
    RenameMemberDefs --> RenameMemberRefs["Rename Member References"]
    RenameMemberRefs --> RemoveOverrides["Remove Useless Overrides"]
    RemoveOverrides --> RenameResources["Rename Resources"]
    RenameResources --> End["End Renaming"]
```

Sources: [de4dot.code/renamer/Renamer.cs:232-251]()

### Type and Member Renaming

Type renaming is performed first, as types are the foundation for all other symbols. The process handles special cases, such as:

1. Preserving visibility of types (public vs. private)
2. Handling nested types appropriately
3. Fixing CLS-compliant type names for generic types (e.g., `Class1`2`)
4. Removing unnecessary namespaces with only one class

```mermaid
flowchart TD
    RenameTypes["Rename Types"] --> RemoveOneClassNS["Remove Single-Class Namespaces"]
    RemoveOneClassNS --> PrepareRename["Prepare Rename Types"]
    PrepareRename --> FixCLSNames["Fix CLS Type Names"]
    FixCLSNames --> RenameNonNested["Rename Non-Nested Types"]
    RenameNonNested --> RenameNested["Rename Nested Types"]
```

Sources: [de4dot.code/renamer/Renamer.cs:286-302](), [de4dot.code/renamer/Renamer.cs:332-339]()

Member renaming follows a hierarchical approach, working its way through types and their members:

1. Fields are renamed first
2. Properties and events are renamed next
3. Methods and their parameters are renamed last

Sources: [de4dot.code/renamer/Renamer.cs:401-407]()

## Property and Event Restoration

A significant part of post-processing is restoring properties and events that obfuscators often convert to plain methods.

### Property Restoration

Properties in .NET are implemented using special methods with names like `get_PropertyName` and `set_PropertyName`. The property restorer identifies these method patterns and recreates the properties.

```mermaid
flowchart TD
    Start["Start Property Restoration"] --> DetectVirtual["Restore Virtual Properties"]
    DetectVirtual --> DetectExplicit["Restore Explicit Virtual Properties"]
    DetectExplicit --> DetectNames["Restore Properties from Names"]
    DetectNames --> RestoreGetter["Create Property Getter if get_* method"]
    RestoreGetter --> RestoreSetter["Create Property Setter if set_* method"]
    RestoreSetter --> End["End Property Restoration"]
```

Sources: [de4dot.code/renamer/Renamer.cs:586-746]()

### Event Restoration

Similarly, events in .NET use methods with names like `add_EventName` and `remove_EventName`. The event restorer identifies these patterns and reconstructs the events.

```mermaid
flowchart TD
    Start["Start Event Restoration"] --> RestoreVirtual["Restore Virtual Events"]
    RestoreVirtual --> RestoreExplicit["Restore Explicit Virtual Events"]
    RestoreExplicit --> RestoreFromNames["Restore Events from Names"]
    RestoreFromNames --> RestoreAdder["Create Event Adder if add_* method"]
    RestoreAdder --> RestoreRemover["Create Event Remover if remove_* method"]
    RestoreRemover --> End["End Event Restoration"]
```

Sources: [de4dot.code/renamer/Renamer.cs:847-973]()

## Module and Assembly Handling

Post-processing handles multiple modules and assemblies, with special care for references between them.

```mermaid
classDiagram
    class "Modules" {
        +IList~Module~ TheModules
        +IEnumerable~MTypeDef~ AllTypes
        +void Initialize()
        +void Add(Module)
        +void OnTypesRenamed()
        +MethodNameGroups InitializeVirtualMembers()
    }
    
    class "Module" {
        +IObfuscatedFile ObfuscatedFile
        +ModuleDefMD ModuleDefMD
        +IEnumerable~MTypeDef~ GetAllTypes()
        +void FindAllMemberRefs()
        +void ResolveAllRefs()
    }
    
    class "MTypeDef" {
        +TypeDef TypeDef
        +bool HasModule
        +IList~MGenericParamDef~ GenericParams
        +IEnumerable~MTypeDef~ NestedTypes
        +void AddMembers()
        +void InitializeVirtualMembers()
    }
    
    Modules "1" --> "*" Module: contains
    Module "1" --> "*" MTypeDef: contains
```

Sources: [de4dot.code/renamer/asmmodules/Modules.cs:26-39](), [de4dot.code/renamer/asmmodules/Module.cs:56-63](), [de4dot.code/renamer/asmmodules/TypeDef.cs:214-220]()

## Resource Renaming

As a final step, resources that reference renamed types are updated to maintain consistency:

```mermaid
flowchart TD
    Start["Start Resource Renaming"] --> FindResources["Find Resources in Each Module"]
    FindResources --> CollectRenamedTypes["Collect Renamed Types"]
    CollectRenamedTypes --> UpdateResources["Update Resource References"]
    UpdateResources --> End["End Resource Renaming"]
```

Sources: [de4dot.code/renamer/Renamer.cs:520-542]()

## Configuration Options

Post-processing behavior can be extensively configured through the `RenamerFlags` enumeration:

| Flag | Description |
|------|-------------|
| `RenameNamespaces` | Rename obfuscated namespaces |
| `RenameTypes` | Rename obfuscated types |
| `RenameProperties` | Rename obfuscated properties |
| `RenameEvents` | Rename obfuscated events |
| `RenameFields` | Rename obfuscated fields |
| `RenameMethods` | Rename obfuscated methods |
| `RenameMethodArgs` | Rename obfuscated method arguments |
| `RenameGenericParams` | Rename obfuscated generic parameters |
| `RestoreProperties` | Restore properties from getter/setter methods |
| `RestorePropertiesFromNames` | Restore properties based on method name patterns |
| `RestoreEvents` | Restore events from add/remove methods |
| `RestoreEventsFromNames` | Restore events based on method name patterns |
| `DontCreateNewParamDefs` | Don't create new parameter definitions |
| `DontRenameDelegateFields` | Don't rename fields in delegate classes |

Sources: [de4dot.code/renamer/Renamer.cs:30-45]()

## Special Handling

### XAML Detection

The post-processor includes special handling for XAML-based applications. Since XAML relies heavily on reflection and exact naming, renaming can break XAML applications. The system detects XAML resources and warns users accordingly.

Sources: [de4dot.code/renamer/Renamer.cs:200-229]()

### Virtual Method Handling

Special care is taken when handling virtual methods to preserve the inheritance hierarchy. This includes:

1. Identifying method overrides
2. Maintaining consistent naming across an inheritance chain
3. Removing unnecessary override directives

Sources: [de4dot.code/renamer/Renamer.cs:262-284]()

### Interface Implementation Detection

The system detects and correctly handles interface implementations, which is crucial for maintaining program semantics:

```mermaid
flowchart TD
    Start["Detect Interface Implementations"] --> FindInterfaces["Find All Implemented Interfaces"]
    FindInterfaces --> CheckDeclarations["Check Interface Method Declarations"]
    CheckDeclarations --> FindImplementations["Find Implementation Methods"]
    FindImplementations --> MatchMethods["Match Interface Methods to Implementations"]
    MatchMethods --> FixNames["Ensure Consistent Naming"]
```

Sources: [de4dot.code/renamer/asmmodules/TypeDef.cs:392-529]()

## Integration with Overall Deobfuscation Process

Post-processing is executed as the final major phase of the deobfuscation pipeline:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant Core as "Core Deobfuscation Engine"
    participant ObfDetect as "Obfuscator Detection"
    participant SpecDeob as "Specific Deobfuscator"
    participant PostProc as "Post-Processing"
    
    CLI->>Core: Start Deobfuscation
    Core->>ObfDetect: Detect Obfuscator
    ObfDetect->>SpecDeob: Apply Specific Deobfuscator
    SpecDeob-->>Core: Deobfuscation Complete
    Core->>PostProc: Begin Post-Processing
    PostProc->>PostProc: Rename Symbols
    PostProc->>PostProc: Restore Types
    PostProc->>PostProc: Restore Properties/Events
    PostProc-->>Core: Post-Processing Complete
    Core-->>CLI: Save Deobfuscated Files
```

Sources: [de4dot.code/renamer/Renamer.cs:232-251]()

## Conclusion

Post-processing is a critical step in making deobfuscated code usable and understandable. It transforms the syntactically valid but difficult-to-read code produced by the main deobfuscation into a form that more closely resembles the original code before obfuscation. The Symbol Renamer and Type Restorer work together to provide meaningful names and restore object-oriented constructs, making the code amenable to further analysis or modification.

For more detailed information about specific components, see [Symbol Renaming](#6.1) and [Type Restoration](#6.2).

---

# Page: Symbol Renaming

# Symbol Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/renamer/ExistingNames.cs](de4dot.code/renamer/ExistingNames.cs)
- [de4dot.code/renamer/MemberInfos.cs](de4dot.code/renamer/MemberInfos.cs)
- [de4dot.code/renamer/NameCreators.cs](de4dot.code/renamer/NameCreators.cs)
- [de4dot.code/renamer/Renamer.cs](de4dot.code/renamer/Renamer.cs)
- [de4dot.code/renamer/TypeInfo.cs](de4dot.code/renamer/TypeInfo.cs)
- [de4dot.code/renamer/TypeNames.cs](de4dot.code/renamer/TypeNames.cs)
- [de4dot.code/renamer/TypeRenamerState.cs](de4dot.code/renamer/TypeRenamerState.cs)
- [de4dot.code/renamer/VariableNameState.cs](de4dot.code/renamer/VariableNameState.cs)
- [de4dot.code/renamer/asmmodules/EventDef.cs](de4dot.code/renamer/asmmodules/EventDef.cs)
- [de4dot.code/renamer/asmmodules/MethodDef.cs](de4dot.code/renamer/asmmodules/MethodDef.cs)
- [de4dot.code/renamer/asmmodules/Module.cs](de4dot.code/renamer/asmmodules/Module.cs)
- [de4dot.code/renamer/asmmodules/Modules.cs](de4dot.code/renamer/asmmodules/Modules.cs)
- [de4dot.code/renamer/asmmodules/ParamDef.cs](de4dot.code/renamer/asmmodules/ParamDef.cs)
- [de4dot.code/renamer/asmmodules/PropertyDef.cs](de4dot.code/renamer/asmmodules/PropertyDef.cs)
- [de4dot.code/renamer/asmmodules/RefDict.cs](de4dot.code/renamer/asmmodules/RefDict.cs)
- [de4dot.code/renamer/asmmodules/TypeDef.cs](de4dot.code/renamer/asmmodules/TypeDef.cs)

</details>



The Symbol Renaming system in de4dot is responsible for transforming obfuscated identifiers in .NET assemblies back into meaningful names. It handles renaming of multiple symbol types including namespaces, types, methods, fields, properties, events, method parameters, and generic parameters. The system also supports restoring properties and events that were broken apart by obfuscators.

For information about Type Restoration, which is a related but separate post-processing step, see [Type Restoration](#6.2).

## Overview of the Renaming System

The Symbol Renaming system aims to improve the readability of deobfuscated assemblies by generating descriptive names for symbols that were obfuscated. The system:

1. Detects which symbols need renaming
2. Maintains naming consistency across virtual methods, interfaces, and inheritance chains
3. Preserves valid, non-obfuscated names
4. Generates appropriate names based on type, context, and usage patterns
5. Restores properties and events from their accessor methods
6. Updates all references to renamed symbols

```mermaid
graph TD
    subgraph "Symbol Renaming Process"
        A["Initialize"] --> B["Rename Resource Keys"]
        B --> C["Initialize Virtual Members"]
        C --> D["Rename Type Definitions"]
        D --> E["Rename Type References"]
        E --> F["Restore Properties and Events"]
        F --> G["Prepare Rename Member Definitions"]
        G --> H["Rename Member Definitions"]
        H --> I["Rename Member References"]
        I --> J["Remove Useless Overrides"]
        J --> K["Rename Resources"]
    end
```

Sources: [de4dot.code/renamer/Renamer.cs:232-252]()

## Renaming Configuration

The Symbol Renaming system provides fine-grained control over which types of symbols are renamed through the `RenamerFlags` enum.

| Flag | Description |
|------|-------------|
| `RenameNamespaces` | Enables renaming of namespaces |
| `RenameTypes` | Enables renaming of type definitions |
| `RenameProperties` | Enables renaming of properties |
| `RenameEvents` | Enables renaming of events |
| `RenameFields` | Enables renaming of fields |
| `RenameMethods` | Enables renaming of methods |
| `RenameMethodArgs` | Enables renaming of method parameters |
| `RenameGenericParams` | Enables renaming of generic parameters |
| `RestoreProperties` | Enables restoration of properties from their accessor methods |
| `RestorePropertiesFromNames` | Enables restoration of properties based on method naming patterns |
| `RestoreEvents` | Enables restoration of events from their accessor methods |
| `RestoreEventsFromNames` | Enables restoration of events based on method naming patterns |
| `DontCreateNewParamDefs` | Prevents creation of new parameter definitions |
| `DontRenameDelegateFields` | Prevents renaming of fields in delegate classes |

Sources: [de4dot.code/renamer/Renamer.cs:30-45]()

## System Architecture

The Symbol Renaming system consists of several interconnected components that work together to rename symbols in a consistent manner.

```mermaid
classDiagram
    class Renamer {
        +RenamerFlags RenamerFlags
        +Renamer(IDeobfuscatorContext, IEnumerable~IObfuscatedFile~, RenamerFlags)
        +Rename()
        -RenameTypeDefs()
        -RenameMemberDefs()
        -RestorePropertiesAndEvents()
    }
    
    class MemberInfos {
        +Initialize(Modules)
        +Type(MTypeDef)
        +Property(MPropertyDef)
        +Event(MEventDef)
        +Field(MFieldDef)
        +Method(MMethodDef)
    }
    
    class TypeInfo {
        +string oldNamespace
        +string newNamespace
        +VariableNameState variableNameState
        +MTypeDef type
        +PrepareRenameTypes()
        +PrepareRenameMembers()
        +PrepareRenameMethods()
    }
    
    class Modules {
        +IList~Module~ TheModules
        +IEnumerable~MTypeDef~ AllTypes
        +IEnumerable~MTypeDef~ BaseTypes
        +List~MTypeDef~ NonNestedTypes
        +Initialize()
        +InitializeVirtualMembers()
    }
    
    class Module {
        +ModuleDefMD ModuleDefMD
        +string Filename
        +IObfuscatedFile ObfuscatedFile
        +FindAllMemberRefs()
        +ResolveAllRefs()
    }
    
    class VariableNameState {
        +Create()
        +GetNewFieldName()
        +GetNewPropertyName()
        +GetNewEventName()
        +GetNewMethodName()
    }
    
    Renamer --> MemberInfos : uses
    Renamer --> Modules : uses
    MemberInfos --> TypeInfo : contains
    Modules --> Module : contains
    TypeInfo --> VariableNameState : contains
```

Sources: [de4dot.code/renamer/Renamer.cs:47-180](), [de4dot.code/renamer/MemberInfos.cs:1-228](), [de4dot.code/renamer/TypeInfo.cs:1-875](), [de4dot.code/renamer/asmmodules/Modules.cs:1-474](), [de4dot.code/renamer/asmmodules/Module.cs:1-228](), [de4dot.code/renamer/VariableNameState.cs:1-123]()

## Renaming Process

The symbol renaming process follows a specific sequence to ensure all symbols are renamed correctly and consistently.

```mermaid
sequenceDiagram
    participant R as Renamer
    participant M as Modules
    participant MI as MemberInfos
    participant TI as TypeInfo
    
    R->>M: Initialize()
    Note over M: Establishes references between<br/>modules, types, and members
    
    R->>R: RenameResourceKeys()
    
    R->>M: InitializeVirtualMembers()
    Note over M: Groups virtual methods<br/>and interface implementations
    
    R->>MI: Initialize(modules)
    Note over MI: Creates info objects for all symbols
    
    R->>R: RenameTypeDefs()
    Note over R: Renames type definitions
    
    R->>R: RenameTypeRefs()
    Note over R: Updates references to renamed types
    
    R->>R: RestorePropertiesAndEvents()
    Note over R: Reconstructs properties and events
    
    R->>R: PrepareRenameMemberDefs()
    Note over R: Prepares to rename members
    
    R->>R: RenameMemberDefs()
    Note over R: Renames member definitions
    
    R->>R: RenameMemberRefs()
    Note over R: Updates references to renamed members
    
    R->>R: RenameResources()
    Note over R: Updates resources with new type names
```

Sources: [de4dot.code/renamer/Renamer.cs:232-252]()

## Name Generation

The Symbol Renaming system generates appropriate names for different types of symbols based on their characteristics. It uses various name creators that follow specific patterns.

```mermaid
graph TD
    subgraph "Name Generation System"
        A["VariableNameState"] --> B["TypeNames"]
        A --> C["NameCreator instances"]
        
        B --> D["VariableNameCreator<br/>(for fields/params)"]
        B --> E["PropertyNameCreator<br/>(for properties)"]
        
        C --> F["eventNameCreator<br/>(Event_N)"]
        C --> G["staticMethodNameCreator<br/>(smethod_N)"]
        C --> H["instanceMethodNameCreator<br/>(method_N)"]
        
        I["ExistingNames"] --> J["Tracks used names"]
        J --> K["Ensures uniqueness"]
    end
```

Sources: [de4dot.code/renamer/VariableNameState.cs:1-123](), [de4dot.code/renamer/TypeNames.cs:1-211](), [de4dot.code/renamer/NameCreators.cs:1-195](), [de4dot.code/renamer/ExistingNames.cs:1-58]()

### Type Name Generation

For type names, the system considers:

1. Type kind (class, interface, enum, struct, delegate)
2. Inheritance information (base class name)
3. Is it a global or internal type
4. Is it a Windows Forms class (special handling)

Example type name patterns:

- Enums: `Enum1`, `Enum2`, ...
- Interfaces: `Interface1`, `Interface2`, ...
- Classes: `Class1`, `Class2`, ...
- Delegates: `Delegate1`, `Delegate2`, ...
- Global types: `GClass1`, `GEnum1`, ...

Sources: [de4dot.code/renamer/TypeInfo.cs:63-97](), [de4dot.code/renamer/NameCreators.cs:123-193]()

### Member Name Generation

For member names, the system considers:

1. Member type (field, property, method, event)
2. Return type or field type (for fields and properties)
3. Visibility (public, private, etc.)
4. Is it static or instance
5. Special patterns (event handlers, property accessors)

Example member name patterns:

- Fields based on type: `bool1`, `int1`, `string1`, ...
- Properties: `Bool1`, `String1`, ...
- Methods: `method_0`, `method_1`, ... or `smethod_0`, `smethod_1`, ...
- Events: `Event_0`, `Event_1`, ...

Sources: [de4dot.code/renamer/TypeNames.cs:133-209](), [de4dot.code/renamer/VariableNameState.cs:82-120]()

## Property and Event Restoration

One of the most important features of the Symbol Renaming system is its ability to restore properties and events from various methods.

```mermaid
graph TD
    subgraph "Property Restoration"
        A["get_X() method"] --> C["Restored Property X"]
        B["set_X() method"] --> C
        
        D["get_Y() method w/ virtual"] --> F["Virtual Property Y"]
        E["set_Y() method w/ override"] --> F
        
        G["Interface getter get_Z()"] --> I["Interface Property Z"]
        H["Implementation getter"] --> I
    end
    
    subgraph "Event Restoration"
        J["add_Click() method"] --> L["Restored Event Click"]
        K["remove_Click() method"] --> L
        
        M["add_Change() method w/ virtual"] --> O["Virtual Event Change"]
        N["remove_Change() method w/ override"] --> O
    end
```

Sources: [de4dot.code/renamer/Renamer.cs:586-920]()

### Property Restoration Process

The system identifies properties through several methods:

1. **Virtual Properties**: For methods in virtual method groups, if any method is associated with a property, the system creates properties for all methods in the group.

2. **Explicit Virtual Properties**: For methods that override interface methods, the system checks if the overridden method is a property accessor and creates a matching property.

3. **Naming Patterns**: Methods named `get_X` or `set_X` are used to create a property named `X`.

Sources: [de4dot.code/renamer/Renamer.cs:646-746]()

### Event Restoration Process

Similarly, events are identified through:

1. **Virtual Events**: For methods in virtual method groups, if any method is associated with an event, the system creates events for all methods in the group.

2. **Explicit Virtual Events**: For methods that override interface methods, the system checks if the overridden method is an event accessor and creates a matching event.

3. **Naming Patterns**: Methods named `add_X` or `remove_X` are used to create an event named `X`.

Sources: [de4dot.code/renamer/Renamer.cs:847-973]()

## Special Case Handling

The Symbol Renaming system has special handling for several scenarios:

### Windows Forms Classes

The system detects Windows Forms classes and their components, preserving meaningful names for controls and event handlers.

```mermaid
graph TD
    subgraph "Windows Forms Detection"
        A["Find call to set_Name()"] --> B["Extract control name"]
        B --> C["Find InitializeComponent()"]
        C --> D["Preserve control field names"]
        D --> E["Name event handlers"]
        E --> F["control_eventName pattern"]
    end
```

Sources: [de4dot.code/renamer/TypeInfo.cs:424-507](), [de4dot.code/renamer/TypeInfo.cs:809-872]()

### Virtual Methods and Interfaces

The system ensures that virtual methods, overrides, and interface implementations maintain consistent naming throughout the inheritance hierarchy.

```mermaid
graph TD
    subgraph "Virtual Method Handling"
        A["Group virtual methods"] --> B["Find base implementations"]
        B --> C["Find interface implementations"]
        C --> D["Ensure consistent naming"]
        D --> E["Apply names to all group members"]
    end
```

Sources: [de4dot.code/renamer/asmmodules/TypeDef.cs:352-605](), [de4dot.code/renamer/Renamer.cs:1054-1097]()

### Resource Renaming

The system also updates resources that contain references to renamed types, ensuring they continue to work correctly.

Sources: [de4dot.code/renamer/Renamer.cs:520-543]()

## Conclusion

The Symbol Renaming system in de4dot is a sophisticated component that significantly improves the readability of deobfuscated assemblies. By intelligently renaming obfuscated symbols and restoring properties and events, it helps transform virtually unreadable code into a form that can be more easily analyzed and understood.

---

# Page: Type Restoration

# Type Restoration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/de4dot.code.csproj](de4dot.code/de4dot.code.csproj)
- [de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs](de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Lzmat.cs](de4dot.code/deobfuscators/MPRESS/Lzmat.cs)
- [de4dot.code/deobfuscators/TypesRestorer.cs](de4dot.code/deobfuscators/TypesRestorer.cs)
- [de4dot.cui/Program.cs](de4dot.cui/Program.cs)

</details>



## Overview

Type Restoration is a post-processing phase in de4dot that reconstructs the original types of fields and method parameters that have been obfuscated. Many obfuscators replace specific types with generic types (typically `System.Object`) to hide the actual data structures and make the code harder to understand. The Type Restoration system analyzes how these variables are used in the code to infer their original types and restore them, making the deobfuscated code more readable and maintainable.

This page focuses on the implementation of the `TypesRestorer` component in de4dot, which handles the type restoration process. For information about other post-processing techniques like renaming obfuscated symbols, see [Symbol Renaming](#6.1).

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:27-30]()

## System Architecture

The Type Restoration system in de4dot is implemented through two primary classes: an abstract base class `TypesRestorerBase` and a concrete implementation `TypesRestorer`. The system uses analysis of code patterns to determine the most likely original type of fields and parameters.

```mermaid
classDiagram
    class TypesRestorerBase {
        <<abstract>>
        #ModuleDef module
        #Dictionary~IField, TypeInfo~ fieldWrites
        #Dictionary~Parameter, TypeInfo~ argInfos
        #Dictionary~int, UpdatedMethod~ updatedMethods
        #Dictionary~int, UpdatedField~ updatedFields
        +Deobfuscate()
        #DeobfuscateFields() bool
        #DeobfuscateMethods() bool
        #RestoreFieldTypes()
        #RestoreMethodTypes()
        #abstract IsUnknownType(object) bool
    }
    
    class TypesRestorer {
        +TypesRestorer(ModuleDef)
        #IsValidType(IGenericParameterProvider, TypeSig) bool
        #IsUnknownType(object) bool
    }
    
    class TypeInfo~T~ {
        +Dictionary~TypeSig, bool~ Types
        +TypeSig newType
        +T arg
        +Add(TypeSig)
        +UpdateNewType(ModuleDef) bool
    }
    
    class UpdatedMethod {
        +int token
        +TypeSig[] newArgTypes
        +TypeSig newReturnType
    }
    
    class UpdatedField {
        +int token
        +TypeSig newFieldType
    }
    
    TypesRestorerBase <|-- TypesRestorer
    TypesRestorerBase *-- TypeInfo
    TypesRestorerBase *-- UpdatedMethod
    TypesRestorerBase *-- UpdatedField
```

**Key Components:**

- **TypesRestorerBase**: Abstract class that implements the core type restoration algorithm
- **TypesRestorer**: Concrete implementation that provides specific logic for identifying unknown types
- **TypeInfo**: Helper class that tracks possible types for a field or parameter
- **UpdatedMethod**: Records type changes for a method's parameters and return type
- **UpdatedField**: Records type changes for a field

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:30-645]()

## Type Restoration Process

The type restoration process works by analyzing how obfuscated fields and parameters are used throughout the code to infer their original types. The process involves several stages:

```mermaid
flowchart TD
    Start([Start]) --> Initialize[Initialize Data Structures]
    Initialize --> AddAllMethods[Collect All Methods]
    AddAllMethods --> AddAllFields[Identify Fields with Unknown Types]
    AddAllFields --> DeobfuscateLoop[Type Inference Loop]
    
    DeobfuscateLoop --> DeobfuscateFields[Analyze Field Usage]
    DeobfuscateFields --> DeobfuscateMethods[Analyze Method Parameters]
    DeobfuscateMethods --> CheckModified{Any Types Modified?}
    
    CheckModified -- Yes --> DeobfuscateFields
    CheckModified -- No --> RestoreFieldTypes[Apply Field Type Changes]
    RestoreFieldTypes --> RestoreMethodTypes[Apply Method Type Changes]
    RestoreMethodTypes --> End([End])
```

1. **Initialization**: The system begins by collecting all methods in the module and identifying fields with unknown types (typically `System.Object`).

2. **Iterative Analysis**: The system performs multiple iterations of analysis (up to 10) until no more type information can be inferred.

3. **Field Analysis**: Each field with an unknown type is analyzed by examining:
   - Where the field is assigned from (to find source types)
   - Where the field is used in method calls (to infer type constraints)
   - Where the field is cast to specific types

4. **Method Analysis**: Method parameters and return types are analyzed by examining:
   - How parameters are used in method calls
   - What types are returned from methods
   - How parameters are cast or used in operations

5. **Type Application**: Finally, the inferred types are applied to the fields and methods, replacing the generic `System.Object` types with the more specific inferred types.

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:119-129](), [de4dot.code/deobfuscators/TypesRestorer.cs:150-158]()

## Type Inference Rules

The type restoration system uses several rules to infer the most likely type based on code usage:

```mermaid
flowchart TD
    subgraph "Type Inference Sources"
        MethodCalls["Method Calls\n(Parameter Types)"]
        Assignments["Field/Variable Assignments"]
        Returns["Return Statements"]
        TypeCasts["Type Cast Operations"]
        NewObjects["Object Creation (new)"]
    end
    
    subgraph "Type Analysis"
        CollectTypes["Collect Candidate Types"]
        FindCommon["Find Common Base Type"]
        ValidateType["Validate Type"]
    end
    
    subgraph "Type Application"
        UpdateField["Update Field Types"]
        UpdateMethod["Update Method Types"]
        LogChanges["Log Type Changes"]
    end
    
    MethodCalls --> CollectTypes
    Assignments --> CollectTypes
    Returns --> CollectTypes
    TypeCasts --> CollectTypes
    NewObjects --> CollectTypes
    
    CollectTypes --> FindCommon
    FindCommon --> ValidateType
    ValidateType --> UpdateField
    ValidateType --> UpdateMethod
    UpdateField --> LogChanges
    UpdateMethod --> LogChanges
```

The system applies special handling for:

1. **Object Creation**: When a field or parameter is assigned from a newly created object (`new` operator), this type is given higher priority

2. **Delegate Types**: The system has special handling for delegate types, as seen in the `GetCommonBaseClass` method

3. **Invalid Types**: Certain types are considered invalid for restoration, such as value types, `object` itself, and generic parameters

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:538-605](), [de4dot.code/deobfuscators/TypesRestorer.cs:623-643]()

## Field Type Inference

Field type inference analyzes how fields are written to and read from throughout the code:

```mermaid
flowchart TD
    Start([Start]) --> ClearInfo[Clear Previous Type Info]
    ClearInfo --> AnalyzeMethods[Analyze All Methods]
    
    AnalyzeMethods --> CheckStfld["Check Stfld Instructions\n(Field Assignments)"]
    AnalyzeMethods --> CheckCallArgs["Check Call Arguments\nusing Fields"]
    
    CheckStfld --> GetLoadedType["Determine Type of\nAssigned Value"]
    CheckCallArgs --> ExtractParamType["Extract Parameter Type\nfrom Method Signature"]
    
    GetLoadedType --> AddCandidateType["Add as Candidate Type\nfor Field"]
    ExtractParamType --> AddCandidateType
    
    AddCandidateType --> FindBestType["Determine Best Type\nfor Each Field"]
    FindBestType --> UpdateFieldType["Update Field Type\nif Changed"]
    UpdateFieldType --> End([End])
```

The system analyzes each method's body looking for:

1. **Field Assignments**: Instructions like `stfld` and `stsfld` that write to fields
2. **Field Usage in Method Calls**: When fields are passed as parameters to methods
3. **Virtual Method Calls on Fields**: To infer interface or base class types

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:448-529]()

## Method Parameter and Return Type Inference

Similar to field inference, method parameter and return type inference works by analyzing how these values are used:

```mermaid
flowchart TD
    Start([Start]) --> AnalyzeMethods[Analyze All Methods]
    AnalyzeMethods --> CheckParams[Identify Parameters with Unknown Types]
    
    CheckParams --> AnalyzeUsage["Analyze Parameter Usage\nin Method Body"]
    AnalyzeUsage --> CheckMethodCalls["Check Method Call Parameters"]
    AnalyzeUsage --> CheckCastclass["Check Castclass Operations"]
    AnalyzeUsage --> CheckFieldAssignment["Check Field Assignments"]
    AnalyzeUsage --> CheckReturnValues["Check Return Values\n(for return type)"]
    
    CheckMethodCalls --> AddTypeInfo["Add Type Information\nto Parameter"]
    CheckCastclass --> AddTypeInfo
    CheckFieldAssignment --> AddTypeInfo
    CheckReturnValues --> AddReturnTypeInfo["Add Type Information\nto Return Type"]
    
    AddTypeInfo --> UpdateParams["Update Parameter Types"]
    AddReturnTypeInfo --> UpdateReturnType["Update Return Type"]
    
    UpdateParams --> End([End])
    UpdateReturnType --> End
```

Key points in method analysis:

1. For each method, the system identifies parameters with unknown types (typically `System.Object`)
2. It then analyzes the method body to see how these parameters are used
3. Type information is collected from method calls, casts, and other operations
4. For return types, the system analyzes `ret` instructions and the values being returned

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:203-393]()

## Implementation Details

### Type Information Tracking

The system uses `TypeInfo<T>` to track candidate types for each field and parameter:

| Component | Data Structure | Purpose |
|-----------|---------------|---------|
| `TypeInfo<T>` | `Dictionary<TypeSig, bool>` | Tracks candidate types for a field or parameter |
| `argInfos` | `Dictionary<Parameter, TypeInfo<Parameter>>` | Maps method parameters to their type information |
| `fieldWrites` | `Dictionary<IField, TypeInfo<FieldDef>>` | Maps fields to their type information |
| `updatedMethods` | `Dictionary<int, UpdatedMethod>` | Tracks methods with updated parameter/return types |
| `updatedFields` | `Dictionary<int, UpdatedField>` | Tracks fields with updated types |

The `TypeInfo<T>` class has special handling for types inferred from object creation (`new` operator), which are given higher priority.

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:56-101]()

### Type Validation and Selection

When determining the final type to use, the system:

1. Collects all candidate types from code analysis
2. Attempts to find a common base class (or interface) that all types satisfy
3. Validates the type to ensure it's a valid type for restoration
4. Updates the field or parameter to use the new type

The `TypesRestorer` implementation specifically focuses on reference types (excluding value types and `System.Object` itself) as these are typically the targets of obfuscation.

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:623-643]()

### Limitations

As noted in the code comments, the type restoration system has some limitations:

1. It focuses on detecting reference types, not value types
2. It cannot restore generic parameters with full precision
3. It uses a simple approach compared to what would be required for complete accuracy
4. The `GetCommonBaseClass` method has limited implementation, focusing primarily on delegate types

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:27-29](), [de4dot.code/deobfuscators/TypesRestorer.cs:609-615]()

## Integration with De4dot

The `TypesRestorer` is invoked during the post-processing phase of deobfuscation, after the specific deobfuscator has run and after symbol renaming. It's one of the final steps to improve the readability of the deobfuscated code.

```mermaid
flowchart LR
    subgraph "Deobfuscation Pipeline"
        Load["Load Assembly"]
        Detect["Detect Obfuscator"]
        SpecificDeob["Apply Specific Deobfuscator"]
        StringDecrypt["Decrypt Strings"]
        ControlFlow["Restore Control Flow"]
        Rename["Rename Symbols"]
        TypeRestore["Restore Types"]
        Save["Save Assembly"]
    end
    
    Load --> Detect
    Detect --> SpecificDeob
    SpecificDeob --> StringDecrypt
    StringDecrypt --> ControlFlow
    ControlFlow --> Rename
    Rename --> TypeRestore
    TypeRestore --> Save
    
    class TypeRestore,Rename stroke-width:3px
```

The type restoration is particularly important after renaming symbols, as restored types provide additional context that makes the renamed symbols more meaningful and the overall code more readable.

Sources: [de4dot.cui/Program.cs:113-114]()

## Conclusion

The Type Restoration system in de4dot provides an important post-processing step to recover type information that has been obscured through obfuscation. While it has some limitations, it significantly improves the readability of deobfuscated code by inferring and restoring more specific types to replace generic `System.Object` type declarations.

This system uses code analysis to track how fields and parameters are used, collecting candidate types and determining the most appropriate type to restore. The result is more readable and maintainable deobfuscated code that better reflects the original pre-obfuscated structure.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [De4DotCommon.props](De4DotCommon.props)
- [LICENSE.dnlib.txt](LICENSE.dnlib.txt)
- [README.md](README.md)
- [build.ps1](build.ps1)
- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs](de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs)
- [de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs](de4dot.code/deobfuscators/CodeVeil/InvalidMethodsFinder.cs)
- [de4dot.code/deobfuscators/CodeVeil/MainType.cs](de4dot.code/deobfuscators/CodeVeil/MainType.cs)
- [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs](de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs)
- [de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs](de4dot.code/deobfuscators/CodeVeil/TamperDetection.cs)
- [de4dot.code/deobfuscators/DeobUtils.cs](de4dot.code/deobfuscators/DeobUtils.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.snk](de4dot.snk)
- [deobfuscator.Template/readme.txt](deobfuscator.Template/readme.txt)

</details>



This guide provides essential information for developers who want to extend or contribute to de4dot. It covers the overall architecture, development workflow, and details on how to add support for new obfuscators. For specific information on adding a new deobfuscator, see [Adding a New Deobfuscator](#7.1).

## Development Environment Setup

### Prerequisites

- Visual Studio 2019 or later (recommended)
- .NET Framework SDK for .NET 3.5 and 4.5 development
- .NET Core SDK for .NET Core 2.1 and 3.1 development
- PowerShell for running build scripts

### Building the Project

de4dot supports multiple target frameworks. The build process differs slightly between .NET Framework and .NET Core targets:

```powershell
# Build entire solution
.\build.ps1

# Build specific target frameworks
msbuild -v:m -restore -t:Build -p:Configuration=Release -p:TargetFramework=net35 de4dot.netframework.sln
msbuild -v:m -restore -t:Build -p:Configuration=Release -p:TargetFramework=net45 de4dot.netframework.sln
dotnet publish -c Release -f netcoreapp2.1 -o publish-netcoreapp2.1 de4dot
dotnet publish -c Release -f netcoreapp3.1 -o publish-netcoreapp3.1 de4dot
```

Sources: [build.ps1:1-21](), [De4DotCommon.props:1-20]()

## Architecture Overview

### Deobfuscation Workflow

```mermaid
flowchart TD
    subgraph "Deobfuscation Process"
        CLI["CLI Interface"] --> OD["ObfuscatedFile"]
        OD -- "1. Load" --> DR["Detect Obfuscator"]
        DR -- "2. Detect specific obfuscator" --> DOB["Deobfuscator"]
        DOB -- "3. Initialize" --> DCM["Decrypt Module (optional)"]
        DCM -- "4. Reload module if needed" --> DEB["DeobfuscateBegin"]
        DEB -- "5. Process all methods" --> DMS["Deobfuscate Methods"]
        DMS -- "6. Final cleanup" --> DEE["DeobfuscateEnd"]
        DEE --> Save["Save Deobfuscated Assembly"]
    end
```

Sources: [de4dot.code/ObfuscatedFile.cs:36-45](), [de4dot.code/ObfuscatedFile.cs:110-145](), [de4dot.code/ObfuscatedFile.cs:358-373]()

### Key Components Architecture

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        +Detect() int
        #ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class ObfuscatedFile {
        -ModuleDefMD module
        -IDeobfuscator deob
        +Load(IList~IDeobfuscator~)
        +Deobfuscate()
        +Save()
    }
    
    class SpecificDeobfuscator {
        -StringDecrypter stringDecrypter
        -ProxyCallFixer proxyCallFixer
        #ScanForObfuscator()
        #DetectInternal() int
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- SpecificDeobfuscator
    ObfuscatedFile o-- IDeobfuscator
```

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-109](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/ObfuscatedFile.cs:36-786]()

## Extending de4dot

### Deobfuscator Infrastructure

The main extension point in de4dot is adding support for new obfuscators. This is done by creating a new deobfuscator that inherits from `DeobfuscatorBase` and implements the `IDeobfuscator` interface.

```mermaid
flowchart TD
    subgraph "Deobfuscator Implementation"
        Info["DeobfuscatorInfo"] --> Factory["Creates"]
        Factory --> Deob["Deobfuscator implementation"]
        Deob --> Components["Specialized Components"]
        Components --> SD["StringDecrypter"]
        Components --> MD["MethodsDecrypter"]
        Components --> PCF["ProxyCallFixer"]
        Components --> Other["Other components..."]
    end
```

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:26-46](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:46-268]()

### Required Classes

1. **DeobfuscatorInfo class** - Factory to create the deobfuscator instance
   - Implements `DeobfuscatorInfoBase`
   - Provides name, type, and options

2. **Deobfuscator class** - Main deobfuscation implementation
   - Extends `DeobfuscatorBase`
   - Implements detection and deobfuscation logic

3. **Specialized Component classes** - Handle specific aspects of deobfuscation
   - StringDecrypter - Decrypts encrypted strings
   - MethodsDecrypter - Handles encrypted method bodies
   - ProxyCallFixer - Fixes proxy method calls
   - Other components specific to the obfuscator

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:26-46](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:26-233](), [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs:24-250]()

## Implementation Details

### Deobfuscator Class Hierarchy

```mermaid
classDiagram
    class IDeobfuscatorOptions {
        <<interface>>
        +bool RenameResourcesInCode
    }
    
    class INameChecker {
        <<interface>>
        +bool IsValidNamespaceName(string)
        +bool IsValidTypeName(string)
        +bool IsValidMethodName(string)
    }
    
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +IDeobfuscatorOptions TheOptions
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #InitializeDeobfuscator()
        #ScanForObfuscator()
        #DetectInternal() int
    }
    
    class SpecificDeobfuscator {
        -Components
        #ScanForObfuscator()
        #DetectInternal() int
    }
    
    INameChecker <|-- IDeobfuscator
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- SpecificDeobfuscator
```

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:30-109](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-100]()

### Key Methods to Implement

| Method | Purpose | Called By |
|--------|---------|-----------|
| `Initialize(ModuleDefMD)` | Set up the deobfuscator with the module | `ObfuscatedFile` |
| `ScanForObfuscator()` | Scan for signs of the specific obfuscator | `Detect()` |
| `DetectInternal()` | Return confidence level of detection | `Detect()` |
| `DeobfuscateBegin()` | Initialize deobfuscation | `ObfuscatedFile` |
| `DeobfuscateMethodEnd(Blocks)` | Process a method | `ObfuscatedFile` |
| `DeobfuscateStrings(Blocks)` | Decrypt strings in a method | `ObfuscatedFile` |
| `DeobfuscateEnd()` | Final cleanup | `ObfuscatedFile` |
| `GetStringDecrypterMethods()` | Get token IDs of string decrypters | `ObfuscatedFile` |

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:125-144](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:138-142](), [de4dot.code/ObfuscatedFile.cs:358-373]()

## Development Patterns

### Typical Component Structure

Most deobfuscators follow this pattern for specialized components:

```mermaid
classDiagram
    class Deobfuscator {
        -StringDecrypter stringDecrypter
        -MethodsDecrypter methodsDecrypter
        -ProxyCallFixer proxyCallFixer
        -Other components...
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class StringDecrypter {
        -TypeDef decrypterType
        -FieldDef stringDataField
        -MethodDef decrypterMethod
        +Find()
        +Initialize()
        +Decrypt(int index)
    }
    
    class MethodsDecrypter {
        -Interface components
        +Find()
        +Decrypt(byte[])
    }
    
    class ProxyCallFixer {
        -Fields
        +Find()
        +Initialize()
        +Deobfuscate(Blocks)
    }
    
    Deobfuscator o-- StringDecrypter
    Deobfuscator o-- MethodsDecrypter
    Deobfuscator o-- ProxyCallFixer
```

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:46-66](), [de4dot.code/deobfuscators/CodeVeil/StringDecrypter.cs:26-40](), [de4dot.code/deobfuscators/CodeVeil/MethodsDecrypter.cs:24-38]()

### Deobfuscation Process Implementation

When implementing a deobfuscator, follow this general workflow:

1. **Detection Phase**
   - Implement `ScanForObfuscator()` to find obfuscator fingerprints
   - Implement `DetectInternal()` to return confidence level

2. **Component Initialization**
   - Find and initialize all specialized components in `DeobfuscateBegin()`
   - Set up string decryption, method decryption, etc.

3. **Method Processing**
   - Implement `DeobfuscateMethodEnd(Blocks)` to process methods
   - Call specialized components for their respective processing

4. **Cleanup Phase**
   - Implement `DeobfuscateEnd()` to perform final cleanup
   - Remove obfuscator-added types, methods, fields, etc.

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:71-147](), [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:157-259]()

## Working with de4dot Utilities

### Common Utility Methods

DeobUtils provides several utility methods for implementing deobfuscators:

```mermaid
classDiagram
    class DeobUtils {
        +DecryptAndAddResources()
        +Lookup~T~()
        +ReadModule()
        +AesDecrypt()
        +Des3Decrypt()
        +Inflate()
        +GetInitCctors()
    }
    
    class DotNetUtils {
        +GetModuleType()
        +GetCalledMethods()
        +GetCodeStrings()
        +IsMethod()
    }
    
    class Blocks {
        +MethodBlocks
        +GetCode()
        +RepartitionBlocks()
        +OptimizeLocals()
    }
    
    Blocks -- DotNetUtils
    DeobUtils -- DotNetUtils
```

Sources: [de4dot.code/deobfuscators/DeobUtils.cs:31-258](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:627-636]()

### Helper Methods in DeobfuscatorBase

`DeobfuscatorBase` provides numerous helper methods to simplify implementation:

| Method | Purpose |
|--------|---------|
| `AddTypeToBeRemoved()` | Mark type for removal |
| `AddMethodToBeRemoved()` | Mark method for removal |
| `AddFieldToBeRemoved()` | Mark field for removal |
| `AddResourceToBeRemoved()` | Mark resource for removal |
| `AddCctorInitCallToBeRemoved()` | Remove call from static constructor |
| `AddModuleCctorInitCallToBeRemoved()` | Remove call from module constructor |
| `RemoveProxyDelegates()` | Clean up proxy delegates |
| `FindAndRemoveInlinedMethods()` | Remove methods that are inlined |

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:337-382](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:610-686]()

## Best Practices

### Detection Strategy

When implementing obfuscator detection:

1. Look for unique patterns in the assembly
   - Special types, methods, or field names
   - Cryptographic algorithms
   - Specific instruction sequences

2. Assign confidence levels based on the patterns found
   - Higher number = more confident
   - Return value from `DetectInternal()` indicates detection confidence

3. Check for multiple indicators to increase confidence
   - Multiple indicators make detection more reliable
   - Use logical combinations of indicators

Sources: [de4dot.code/deobfuscators/CodeVeil/Deobfuscator.cs:71-97](), [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:61-81]()

### Debugging Tips

1. Use verbose logging to track deobfuscation steps
   - `Logger.v()` for verbose logging
   - `Logger.n()` for normal messages
   - `Logger.w()` for warnings

2. Inspect intermediate results
   - Track method body changes
   - Check string decryption results
   - Verify proxy call resolutions

3. Handle exceptions gracefully
   - Catch and report errors
   - Provide fallback mechanisms

Sources: [de4dot.code/ObfuscatedFile.cs:547-574](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:394-408]()

## Conclusion

Extending de4dot requires understanding its architecture and following established patterns for deobfuscator implementation. By following the practices outlined in this guide, you can create new deobfuscators to support additional obfuscation tools or improve existing implementations.

For detailed information on adding support for a specific obfuscator, see [Adding a New Deobfuscator](#7.1). For a comprehensive reference on the internal architecture, see [Architecture Reference](#7.2).

---

# Page: Adding a New Deobfuscator

# Adding a New Deobfuscator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs](de4dot.code/deobfuscators/Confuser/Arg64ConstantsReader.cs)
- [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs](de4dot.code/deobfuscators/Confuser/Deobfuscator.cs)
- [de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/JitMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs](de4dot.code/deobfuscators/Confuser/MemoryMethodsDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs](de4dot.code/deobfuscators/Confuser/MethodsDecrypterBase.cs)
- [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs](de4dot.code/deobfuscators/Confuser/StringDecrypter.cs)
- [de4dot.code/deobfuscators/Confuser/Unpacker.cs](de4dot.code/deobfuscators/Confuser/Unpacker.cs)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)

</details>



This guide explains how to extend de4dot by adding support for a new .NET obfuscator. It covers the architecture of de4dot's deobfuscator subsystem, step-by-step instructions for creating a new deobfuscator, and best practices for implementing detection and deobfuscation logic.

For information about existing deobfuscators and their specific capabilities, see [Obfuscator-Specific Deobfuscators](#5).

## Deobfuscator Architecture

Before implementing a new deobfuscator, it's important to understand how the deobfuscator subsystem is structured in de4dot.

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +Initialize(ModuleDefMD)
        +Detect() int
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        +Detect() int
        #abstract ScanForObfuscator()
        #abstract DetectInternal()
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    class DeobfuscatorInfoBase {
        <<abstract>>
        +string Name
        +string Type
        +CreateDeobfuscator()
        #GetOptionsInternal()
    }
    
    class CustomDeobfuscatorInfo {
        +CreateDeobfuscator()
    }
    
    class CustomDeobfuscator {
        -string obfuscatorName
        +string Type
        +string Name
        #ScanForObfuscator()
        #DetectInternal()
        +DeobfuscateBegin()
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- CustomDeobfuscator
    DeobfuscatorInfoBase <|-- CustomDeobfuscatorInfo
    CustomDeobfuscatorInfo ..> CustomDeobfuscator : creates
```

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:29-754](), [de4dot.code/deobfuscators/IDeobfuscator.cs:19-108](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:27-59]()

Every deobfuscator in de4dot consists of two main classes:

1. **DeobfuscatorInfo** - Factory class that creates instances of the deobfuscator and exposes its metadata
2. **Deobfuscator** - The actual implementation that performs detection and deobfuscation

## Deobfuscation Process Flow

```mermaid
flowchart TD
    Start([Start]) --> Detect["Detect()"]
    Detect --> DeobBegin["DeobfuscateBegin()"]
    DeobBegin --> ForEach["For each method..."]
    ForEach --> MethodBegin["DeobfuscateMethodBegin(blocks)"]
    MethodBegin --> Strings["DeobfuscateStrings(blocks)"]
    Strings --> Other["DeobfuscateOther(blocks)"]
    Other --> MethodEnd["DeobfuscateMethodEnd(blocks)"]
    MethodEnd --> CheckMoreMethods{"More methods?"}
    CheckMoreMethods -->|"Yes"| ForEach
    CheckMoreMethods -->|"No"| DeobEnd["DeobfuscateEnd()"]
    DeobEnd --> End([End])
```

Sources: [de4dot.code/ObfuscatedFile.cs:326-443]()

## Creating a New Deobfuscator

### Step 1: Create the DeobfuscatorInfo Class

First, create a class that inherits from `DeobfuscatorInfoBase`. This class serves as a factory for your deobfuscator and defines its name, type (short identifier), and options.

```mermaid
classDiagram
    class DeobfuscatorInfoBase {
        #string validNameRegex
        +string Name
        +string Type
        +IDeobfuscator CreateDeobfuscator()
        #IEnumerable~Option~ GetOptionsInternal()
    }
    
    class MyDeobfuscatorInfo {
        +const string THE_NAME
        +const string THE_TYPE
        +string Name
        +string Type
        +IDeobfuscator CreateDeobfuscator()
        #IEnumerable~Option~ GetOptionsInternal()
    }
    
    DeobfuscatorInfoBase <|-- MyDeobfuscatorInfo
```

Example implementation based on the Confuser deobfuscator:

```csharp
public class MyDeobfuscatorInfo : DeobfuscatorInfoBase {
    public const string THE_NAME = "MyObfuscator";
    public const string THE_TYPE = "my";
    const string DEFAULT_REGEX = DeobfuscatorBase.DEFAULT_VALID_NAME_REGEX;
    
    // Define your deobfuscator-specific options
    BoolOption myOption1;
    BoolOption myOption2;

    public MyDeobfuscatorInfo()
        : base(DEFAULT_REGEX) {
        // Initialize your options
        myOption1 = new BoolOption(null, MakeArgName("option1"), "Description of option 1", true);
        myOption2 = new BoolOption(null, MakeArgName("option2"), "Description of option 2", true);
    }

    public override string Name => THE_NAME;
    public override string Type => THE_TYPE;

    public override IDeobfuscator CreateDeobfuscator() =>
        new MyDeobfuscator(new MyDeobfuscator.Options {
            ValidNameRegex = validNameRegex.Get(),
            Option1 = myOption1.Get(),
            Option2 = myOption2.Get(),
        });

    protected override IEnumerable<Option> GetOptionsInternal() =>
        new List<Option>() {
            myOption1,
            myOption2,
        };
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:27-59](), [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:24-41]()

### Step 2: Create the Deobfuscator Class

Next, create your deobfuscator class that inherits from `DeobfuscatorBase`. This is where you'll implement the detection and deobfuscation logic.

```csharp
class MyDeobfuscator : DeobfuscatorBase {
    Options options;
    string obfuscatorName = MyDeobfuscatorInfo.THE_NAME;
    
    // Add fields for your specific obfuscator components
    MyStringDecrypter stringDecrypter;
    MyResourceDecrypter resourceDecrypter;
    // etc.

    internal class Options : OptionsBase {
        public bool Option1 { get; set; }
        public bool Option2 { get; set; }
    }

    public override string Type => MyDeobfuscatorInfo.THE_TYPE;
    public override string TypeLong => MyDeobfuscatorInfo.THE_NAME;
    public override string Name => obfuscatorName;

    public MyDeobfuscator(Options options)
        : base(options) {
        this.options = options;
        
        // Set deobfuscator capabilities
        StringFeatures = StringFeatures.AllowStaticDecryption;
    }
    
    // Implement required methods (detailed below)
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:61-108]()

### Step 3: Implement Detection Logic

Detection is a two-step process:
1. `ScanForObfuscator()` - Scans the module for obfuscator markers
2. `DetectInternal()` - Returns a confidence score (0 = not detected, higher = more confident)

```csharp
protected override void ScanForObfuscator() {
    // Look for obfuscator-specific markers
    // For example, check for specific types, attributes, or patterns
    
    // Initialize your obfuscator components
    stringDecrypter = new MyStringDecrypter(module);
    stringDecrypter.Find(DeobfuscatedFile);
    
    resourceDecrypter = new MyResourceDecrypter(module);
    resourceDecrypter.Find();
    
    // Other components...
}

protected override int DetectInternal() {
    int val = 0;

    // Calculate a confidence score based on detected components
    int sum = ToInt32(stringDecrypter != null ? stringDecrypter.Detected : false) +
              ToInt32(resourceDecrypter != null ? resourceDecrypter.Detected : false);
              // Add other components
              
    if (sum > 0)
        val += 100 + 10 * (sum - 1);  // Higher score if multiple components are detected

    return val;
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:116-134](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:124-131]()

### Step 4: Implement Deobfuscation Logic

Implement the three main deobfuscation methods:

1. `DeobfuscateBegin()` - Called before any method is deobfuscated
2. `DeobfuscateMethodEnd(Blocks blocks)` - Called for each method after blocks deobfuscation
3. `DeobfuscateEnd()` - Called after all methods have been deobfuscated

```csharp
public override void DeobfuscateBegin() {
    base.DeobfuscateBegin();

    // Initialize components that need the module loaded
    stringDecrypter.Initialize();
    resourceDecrypter.Initialize();
    
    // Register string decrypters
    staticStringInliner.Add(stringDecrypter.Method, 
        (method, gim, args) => stringDecrypter.Decrypt(method, (int)args[0]));
    
    // Mark obfuscator types for removal
    AddTypeToBeRemoved(stringDecrypter.Type, "String decrypter type");
    AddResourceToBeRemoved(resourceDecrypter.Resource, "Encrypted resources");
}

public override void DeobfuscateMethodEnd(Blocks blocks) {
    // Apply method-specific deobfuscations
    resourceDecrypter.Deobfuscate(blocks);
    
    // Always call the base method last
    base.DeobfuscateMethodEnd(blocks);
}

public override void DeobfuscateEnd() {
    // Final cleanup and removal of obfuscator artifacts
    if (CanRemoveStringDecrypterType) {
        AddMethodToBeRemoved(stringDecrypter.Method, "String decrypter method");
        AddResourceToBeRemoved(stringDecrypter.Resource, "Encrypted strings");
    }
    
    // Make sure to restore any modified flags
    module.IsILOnly = true;
    
    base.DeobfuscateEnd();
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:345-559](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:138-168]()

### Step 5: Implement String Decryption Support

If your obfuscator encrypts strings, you need to implement string decryption methods and register them.

```csharp
public override IEnumerable<int> GetStringDecrypterMethods() {
    var list = new List<int>();
    if (stringDecrypter != null && stringDecrypter.Method != null)
        list.Add(stringDecrypter.Method.MDToken.ToInt32());
    return list;
}

public override void DeobfuscateStrings(Blocks blocks) {
    // The base implementation calls staticStringInliner.Decrypt(blocks)
    base.DeobfuscateStrings(blocks);
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:561-577](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:142]()

## Creating Helper Components

Most deobfuscators include specialized components for handling specific aspects of the obfuscation. Here's a typical structure:

```mermaid
flowchart TD
    Deobfuscator["MyDeobfuscator"] --> StringDecrypter["MyStringDecrypter"]
    Deobfuscator --> ResourceDecrypter["MyResourceDecrypter"]
    Deobfuscator --> ProxyCallFixer["MyProxyCallFixer"]
    Deobfuscator --> AntiTamper["MyAntiTamperRemover"]
    
    StringDecrypter --> Find["Find()"]
    StringDecrypter --> Initialize["Initialize()"]
    StringDecrypter --> Decrypt["Decrypt(method, arg)"]
    
    ResourceDecrypter --> FindResource["Find()"]
    ResourceDecrypter --> InitializeResource["Initialize()"]
    ResourceDecrypter --> DecryptResource["Decrypt(resource)"]
```

A typical pattern for these components involves:

1. **Constructor** - Takes the module and initializes fields
2. **Find method** - Scans the module for the specific component
3. **Initialize method** - Prepares the component for use (e.g., loads resources)
4. **Deobfuscation method(s)** - Performs the actual deobfuscation

Example of a string decrypter component:

```csharp
class MyStringDecrypter {
    ModuleDefMD module;
    MethodDef decryptMethod;
    EmbeddedResource resource;
    // Decryption keys and state
    
    public bool Detected => decryptMethod != null;
    public MethodDef Method => decryptMethod;
    public EmbeddedResource Resource => resource;
    
    public MyStringDecrypter(ModuleDefMD module) {
        this.module = module;
    }
    
    public void Find(ISimpleDeobfuscator simpleDeobfuscator) {
        // Scan for string decryption method
        foreach (var type in module.Types) {
            foreach (var method in type.Methods) {
                if (!method.IsStatic || method.Body == null)
                    continue;
                    
                // Check method signature
                if (!DotNetUtils.IsMethod(method, "System.String", "(System.Int32)"))
                    continue;
                    
                // Check for specific patterns
                simpleDeobfuscator.Deobfuscate(method);
                if (!FindDecryptionKey(method))
                    continue;
                    
                decryptMethod = method;
                return;
            }
        }
    }
    
    public void Initialize() {
        // Load resources and prepare for decryption
        resource = FindResource(decryptMethod);
        // Initialize decryption state
    }
    
    public string Decrypt(MethodDef caller, int magic) {
        // Implement decryption logic
        // This is highly specific to the obfuscator
    }
    
    private bool FindDecryptionKey(MethodDef method) {
        // Analyze method to find decryption keys
    }
    
    private EmbeddedResource FindResource(MethodDef method) {
        // Find the resource containing encrypted strings
    }
}
```

Sources: [de4dot.code/deobfuscators/Confuser/StringDecrypter.cs:29-235]()

## Testing Your Deobfuscator

Here's a recommended approach for testing your new deobfuscator:

1. **Create sample obfuscated assemblies** - Obfuscate simple test assemblies with the target obfuscator
2. **Implement detection** - Make sure your deobfuscator can properly detect the obfuscation
3. **Test specific deobfuscation components** - Verify each component (string decryption, etc.) works correctly
4. **Test end-to-end deobfuscation** - Verify the fully deobfuscated assembly works correctly

## Common Challenges and Best Practices

### 1. Obfuscator Detection

When detecting obfuscators, look for:
- Custom attributes with obfuscator names
- Specific type/method/field naming patterns
- Presence of specific resources
- Known code patterns in methods

Example from Unknown Deobfuscator:

```csharp
string ScanTypes() {
    foreach (var type in module.Types) {
        var fn = type.FullName;
        if (fn == "ZYXDNGuarder")
            return "DNGuard HVM";
        if (type.Name.String.Contains("();\t"))
            return "Manco .NET Obfuscator";
        if (Regex.IsMatch(fn, @"^EMyPID_\d+_$"))
            return "BitHelmet Obfuscator";
        if (fn == "YanoAttribute")
            return "Yano Obfuscator";
    }
    return null;
}
```

Sources: [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:69-84]()

### 2. Method for Removing Obfuscator Components

Use the helper methods in `DeobfuscatorBase` to mark components for removal:

```csharp
AddTypeToBeRemoved(type, "Reason for removal");
AddMethodToBeRemoved(method, "Reason for removal");
AddFieldToBeRemoved(field, "Reason for removal");
AddResourceToBeRemoved(resource, "Reason for removal");
```

These components will be removed during `DeobfuscateEnd()`.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:374-381]()

### 3. Support for Encrypted Assemblies

If the obfuscator encrypts the entire assembly, implement these methods:

```csharp
public override bool GetDecryptedModule(int count, ref byte[] newFileData, ref DumpedMethods dumpedMethods) {
    // Decrypt the assembly and return it in newFileData
    return true; // Return true if assembly was modified
}

public override IDeobfuscator ModuleReloaded(ModuleDefMD module) {
    // Create a new deobfuscator instance for the decrypted module
    var newOne = new MyDeobfuscator(options);
    newOne.DeobfuscatedFile = DeobfuscatedFile;
    newOne.SetModule(module);
    // Initialize components
    return newOne;
}
```

Sources: [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:250-344]()

## Integration with de4dot

To integrate your deobfuscator:

1. Add your deobfuscator info class to the list of deobfuscators in the main program
2. Register any command-line options specific to your deobfuscator
3. Make sure your deobfuscator cleans up resources in the `Dispose()` method

## Conclusion

Adding a new deobfuscator to de4dot involves:

1. Creating a `DeobfuscatorInfo` class to define metadata and options
2. Implementing a `Deobfuscator` class that inherits from `DeobfuscatorBase`
3. Developing specialized components for different aspects of the obfuscation
4. Implementing detection and deobfuscation logic
5. Testing thoroughly with obfuscated assemblies

By following this guide, you should be able to extend de4dot with support for new obfuscators.

Sources: [de4dot.code/deobfuscators/DeobfuscatorBase.cs:29-754](), [de4dot.code/deobfuscators/IDeobfuscator.cs:19-108](), [de4dot.code/deobfuscators/Confuser/Deobfuscator.cs:27-595]()

---

# Page: Architecture Reference

# Architecture Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/AssemblyModule.cs](de4dot.code/AssemblyModule.cs)
- [de4dot.code/AssemblyResolver.cs](de4dot.code/AssemblyResolver.cs)
- [de4dot.code/DeobfuscatorContext.cs](de4dot.code/DeobfuscatorContext.cs)
- [de4dot.code/IDeobfuscatorContext.cs](de4dot.code/IDeobfuscatorContext.cs)
- [de4dot.code/IObfuscatedFile.cs](de4dot.code/IObfuscatedFile.cs)
- [de4dot.code/Logger.cs](de4dot.code/Logger.cs)
- [de4dot.code/ObfuscatedFile.cs](de4dot.code/ObfuscatedFile.cs)
- [de4dot.code/de4dot.code.csproj](de4dot.code/de4dot.code.csproj)
- [de4dot.code/deobfuscators/DeobfuscatorBase.cs](de4dot.code/deobfuscators/DeobfuscatorBase.cs)
- [de4dot.code/deobfuscators/IDeobfuscator.cs](de4dot.code/deobfuscators/IDeobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs](de4dot.code/deobfuscators/MPRESS/Deobfuscator.cs)
- [de4dot.code/deobfuscators/MPRESS/Lzmat.cs](de4dot.code/deobfuscators/MPRESS/Lzmat.cs)
- [de4dot.code/deobfuscators/Operations.cs](de4dot.code/deobfuscators/Operations.cs)
- [de4dot.code/deobfuscators/TypesRestorer.cs](de4dot.code/deobfuscators/TypesRestorer.cs)
- [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs](de4dot.code/deobfuscators/Unknown/Deobfuscator.cs)
- [de4dot.cui/CommandLineParser.cs](de4dot.cui/CommandLineParser.cs)
- [de4dot.cui/FilesDeobfuscator.cs](de4dot.cui/FilesDeobfuscator.cs)
- [de4dot.cui/Program.cs](de4dot.cui/Program.cs)

</details>



This document provides a detailed technical reference of de4dot's internal architecture, focusing on the core components, their relationships, and the deobfuscation process. It serves as a guide for developers who want to understand or extend the codebase. For information on adding a new deobfuscator implementation, see [Adding a New Deobfuscator](#7.1).

## 1. Core Architecture Overview

De4dot is a .NET deobfuscator that can detect and remove obfuscations from various commercial and free obfuscators. The system follows a modular architecture that enables support for multiple obfuscation techniques through a common framework.

### 1.1 High-Level Architecture Diagram

```mermaid
graph TD
    CLI["Program (de4dot.cui)"] --> CP["CommandLineParser"]
    CP --> FD["FilesDeobfuscator"]
    FD --> DF["DotNetFileLoader"]
    DF --> OBF["ObfuscatedFile"]
    OBF --> MD["ModuleDefMD"]
    OBF --> AM["AssemblyModule"]
    OBF --> DCTX["DeobfuscatorContext"]
    OBF --> DEOB["IDeobfuscator"]
    OBF --> DSI["DynamicStringInliner"]
    OBF --> AR["TheAssemblyResolver"]
    DEOB --> |"implements"| DEOB_BASE["DeobfuscatorBase"]
    DEOB_BASE --> |"extends"| SPEC_DEOB["Specific Deobfuscators"]
    SPEC_DEOB --> CONF["Confuser"]
    SPEC_DEOB --> DNR["DotNetReactor"]
    SPEC_DEOB --> CRYPT["CryptoObfuscator"]
    SPEC_DEOB --> EAZ["Eazfuscator"]
    SPEC_DEOB --> UNK["Unknown"]
```

Sources: [de4dot.cui/Program.cs:36-96](), [de4dot.cui/CommandLineParser.cs:30-65](), [de4dot.cui/FilesDeobfuscator.cs:31-80](), [de4dot.code/ObfuscatedFile.cs:36-105]()

## 2. Deobfuscation Framework

### 2.1 Core Interfaces and Base Classes

The deobfuscation framework centers around a few key interfaces and classes:

```mermaid
classDiagram
    class IDeobfuscator {
        <<interface>>
        +string Type
        +string Name
        +IDeobfuscatorOptions TheOptions
        +IOperations Operations
        +MetadataFlags MetadataFlags
        +StringFeatures StringFeatures
        +RenamingOptions RenamingOptions
        +IDeobfuscatedFile DeobfuscatedFile
        +Initialize(ModuleDefMD)
        +Detect() int
        +GetDecryptedModule() bool
        +ModuleReloaded() IDeobfuscator
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        +GetStringDecrypterMethods()
    }
    
    class DeobfuscatorBase {
        #ModuleDefMD module
        #StaticStringInliner staticStringInliner
        #List~RemoveInfo~ typesToRemove
        #List~RemoveInfo~ methodsToRemove
        #List~RemoveInfo~ fieldsToRemove
        +Detect() int
        #abstract ScanForObfuscator()
        +DeobfuscateBegin()
        +DeobfuscateStrings(Blocks)
        +DeobfuscateMethodEnd(Blocks)
        +DeobfuscateEnd()
        #AddTypeToBeRemoved(TypeDef, string)
        #AddMethodToBeRemoved(MethodDef, string)
        #AddFieldToBeRemoved(FieldDef, string)
    }
    
    IDeobfuscator <|.. DeobfuscatorBase
    DeobfuscatorBase <|-- ConfuserDeobfuscator
    DeobfuscatorBase <|-- DotNetReactorDeobfuscator
    DeobfuscatorBase <|-- CryptoObfuscatorDeobfuscator
    DeobfuscatorBase <|-- EazfuscatorDeobfuscator
    DeobfuscatorBase <|-- UnknownDeobfuscator
```

Sources: [de4dot.code/deobfuscators/IDeobfuscator.cs:56-108](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752](), [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:24-86]()

`IDeobfuscator` defines the contract that all deobfuscators must implement. The core methods include:

- `Detect()`: Determines if this deobfuscator can handle the file
- `DeobfuscateBegin()`: Called before deobfuscation starts
- `DeobfuscateStrings()`: Handles string decryption
- `DeobfuscateMethodEnd()`: Post-processes methods after deobfuscation
- `DeobfuscateEnd()`: Called after all methods are deobfuscated

`DeobfuscatorBase` provides common functionality for all deobfuscators, such as:

- Managing types, methods, and fields to be removed
- Base implementations of deobfuscation methods
- Functionality to remove obfuscator artifacts

### 2.2 ObfuscatedFile Class

The `ObfuscatedFile` class is the central coordinator for deobfuscating a single file:

```mermaid
classDiagram
    class IObfuscatedFile {
        <<interface>>
        +ModuleDefMD ModuleDefMD
        +IDeobfuscator Deobfuscator
        +IDeobfuscatorContext DeobfuscatorContext
        +string Filename
        +string NewFilename
        +Load(IList~IDeobfuscator~)
        +DeobfuscateBegin()
        +Deobfuscate()
        +DeobfuscateEnd()
        +Save()
    }
    
    class ObfuscatedFile {
        -ModuleDefMD module
        -IDeobfuscator deob
        -AssemblyModule assemblyModule
        -IAssemblyClient assemblyClient
        -DynamicStringInliner dynamicStringInliner
        -Options options
        +Load(IList~IDeobfuscator~)
        -DetectObfuscator()
        +DeobfuscateBegin()
        +Deobfuscate()
        -DeobfuscateMethods()
        +DeobfuscateEnd()
        +Save()
    }
```

Sources: [de4dot.code/IObfuscatedFile.cs:27-46](), [de4dot.code/ObfuscatedFile.cs:36-786]()

The `ObfuscatedFile` class manages:
- Loading the assembly (`Load()`)
- Detecting the appropriate deobfuscator (`DetectObfuscator()`)
- Coordinating the deobfuscation process (`Deobfuscate()`)
- Saving the deobfuscated file (`Save()`)

## 3. Deobfuscation Process Flow

The deobfuscation pipeline follows a specific sequence of operations:

```mermaid
flowchart TD
    Start([Start]) --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> LoadFiles["Load Input Files"]
    LoadFiles --> DetectObf["Detect Obfuscator"]
    DetectObf --> InitDeob["Initialize Deobfuscator"]
    
    InitDeob --> DeobBegin["DeobfuscateBegin()"]
    DeobBegin --> DecryptModule{"Need Module Decryption?"}
    
    DecryptModule --> |Yes| GetDecrypted["GetDecryptedModule()"]
    GetDecrypted --> ReloadModule["Reload Module"]
    ReloadModule --> DeobMethods["Deobfuscate Methods"]
    
    DecryptModule --> |No| DeobMethods
    
    DeobMethods --> ForEachMethod["For Each Method"]
    ForEachMethod --> DeobMethodBegin["DeobfuscateMethodBegin()"]
    DeobMethodBegin --> Blocks["Create Blocks"]
    Blocks --> CFlowDeob["Control Flow Deobfuscation"]
    CFlowDeob --> DeobOther["DeobfuscateOther()"]
    DeobOther --> DecryptStrings["DeobfuscateStrings()"]
    DecryptStrings --> DeobMethodEnd["DeobfuscateMethodEnd()"]
    DeobMethodEnd --> RestoreCode["Restore Method Body"]
    RestoreCode --> NextMethod{"More Methods?"}
    NextMethod --> |Yes| ForEachMethod
    NextMethod --> |No| DeobEnd["DeobfuscateEnd()"]
    
    DeobEnd --> Rename{"Rename Symbols?"}
    Rename --> |Yes| RenameSymbols["Rename Symbols"]
    Rename --> |No| SaveFiles["Save Files"]
    RenameSymbols --> SaveFiles
    SaveFiles --> End([End])
```

Sources: [de4dot.cui/Program.cs:98-153](), [de4dot.cui/FilesDeobfuscator.cs:82-392](), [de4dot.code/ObfuscatedFile.cs:326-518](), [de4dot.code/ObfuscatedFile.cs:542-607]()

Key stages in the deobfuscation process:

1. **Command-Line Processing**: Parse arguments and configure options
2. **File Loading**: Load the obfuscated .NET assembly
3. **Obfuscator Detection**: Identify which obfuscator was used
4. **Module Decryption**: For packed/encrypted assemblies, decrypt the module
5. **Method Deobfuscation**: For each method:
   - Restore control flow
   - Decrypt strings
   - Fix obfuscated patterns
6. **Post-Processing**: Rename symbols if enabled
7. **Saving**: Write the deobfuscated assembly to disk

## 4. Key Components and Their Interactions

### 4.1 Assembly Resolution System

```mermaid
classDiagram
    class TheAssemblyResolver {
        +static Instance: TheAssemblyResolver
        +EnableTypeDefCache: bool
        +AddSearchDirectory(string)
        +AddModule(ModuleDefMD)
        +RemoveModule(ModuleDefMD)
        +ClearAll()
        +Resolve(AssemblyNameInfo) AssemblyDef
    }
    
    class AssemblyModule {
        -string filename
        -ModuleDefMD module
        -ModuleContext moduleContext
        +Load() ModuleDefMD
        +Load(byte[]) ModuleDefMD
        +Save(string, MetadataFlags, IModuleWriterListener)
        +Reload(byte[]) ModuleDefMD
    }
```

Sources: [de4dot.code/AssemblyResolver.cs:27-193](), [de4dot.code/AssemblyModule.cs:27-89]()

The `TheAssemblyResolver` singleton handles resolving assembly references, which is critical for proper deobfuscation. It provides:
- Methods to add search directories
- Methods to register and remove modules
- Assembly resolution from various sources

The `AssemblyModule` class encapsulates module loading and saving operations:
- Loading a module from a file or byte array
- Saving a deobfuscated module with various options
- Reloading a decrypted module

### 4.2 Deobfuscator Context

```mermaid
classDiagram
    class IDeobfuscatorContext {
        <<interface>>
        +Clear()
        +SetData(string, object)
        +GetData(string)
        +ClearData(string)
        +ResolveType(ITypeDefOrRef) TypeDef
        +ResolveMethod(IMethod) MethodDef
        +ResolveField(IField) FieldDef
    }
    
    class DeobfuscatorContext {
        -Dictionary~string, object~ dataDict
        +Clear()
        +SetData(string, object)
        +GetData(string)
        +ClearData(string)
        +ResolveType(ITypeDefOrRef) TypeDef
        +ResolveMethod(IMethod) MethodDef
        +ResolveField(IField) FieldDef
    }
    
    IDeobfuscatorContext <|.. DeobfuscatorContext
```

Sources: [de4dot.code/IDeobfuscatorContext.cs:23-32](), [de4dot.code/DeobfuscatorContext.cs:27-100]()

The `DeobfuscatorContext` provides a mechanism for sharing data between different components during deobfuscation:
- Storing and retrieving shared data with string keys
- Resolving types, methods, and fields across assemblies
- Maintaining state between different deobfuscation stages

### 4.3 String Decryption Mechanisms

```mermaid
graph TD
    SD["String Decryption"] --> Static["StaticStringInliner"]
    SD --> Dynamic["DynamicStringInliner"]
    
    Static --> SSI["staticStringInliner.Decrypt()"]
    Dynamic --> DSI["dynamicStringInliner.Decrypt()"]
    
    DSI --> AC["assemblyClient"]
    AC --> SDS["StringDecrypterService"]
    
    SDS --> DT1["DecrypterType.Delegate"]
    SDS --> DT2["DecrypterType.Emulate"]
```

Sources: [de4dot.code/ObfuscatedFile.cs:635-654](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:141-143](), [de4dot.code/deobfuscators/IDeobfuscator.cs:34-40]()

String decryption is handled in multiple ways:
- **Static**: Analysis and replication of the decryption algorithm
- **Dynamic**: Using reflection to invoke the original decryption methods
  - **Delegate**: Uses delegates to call the original string decrypter methods
  - **Emulate**: Emulates specific instructions to decrypt strings

### 4.4 Types Restoration

```mermaid
classDiagram
    class TypesRestorerBase {
        #ModuleDef module
        #List~MethodDef~ allMethods
        #Dictionary~Parameter, TypeInfo~ argInfos
        #Dictionary~IField, TypeInfo~ fieldWrites
        +Deobfuscate()
        #DeobfuscateLoop()
        #DeobfuscateFields() bool
        #DeobfuscateMethods() bool
        #RestoreFieldTypes()
        #RestoreMethodTypes()
        #abstract IsUnknownType(object) bool
    }
    
    class TypesRestorer {
        +Deobfuscate()
        #IsValidType(IGenericParameterProvider, TypeSig) bool
        #IsUnknownType(object) bool
    }
    
    TypesRestorerBase <|-- TypesRestorer
```

Sources: [de4dot.code/deobfuscators/TypesRestorer.cs:30-645]()

The `TypesRestorer` analyzes method code to recover the original types of fields and parameters that have been obfuscated (typically converted to `object` type). It works by:
- Collecting information about field and parameter usage
- Inferring actual types from usage patterns
- Restoring the inferred types to fields and parameters

### 4.5 Files Management

```mermaid
classDiagram
    class FilesDeobfuscator {
        -Options options
        -IDeobfuscatorContext deobfuscatorContext
        -IList~IObfuscatedFile~ files
        +DoIt()
        -DetectObfuscators()
        -DeobfuscateOneAtATime()
        -DeobfuscateAll()
        -LoadAllFiles()
        -DeobfuscateAllFiles(IEnumerable~IObfuscatedFile~)
        -SaveAllFiles(IEnumerable~IObfuscatedFile~)
        -Rename(IEnumerable~IObfuscatedFile~)
    }
    
    class DotNetFileLoader {
        -Options options
        -Dictionary~string, bool~ allFiles
        +Load() IEnumerable~IObfuscatedFile~
        -Add(IObfuscatedFile, bool, bool) bool
        -LoadFiles(SearchDir) IEnumerable~IObfuscatedFile~
        -CreateObfuscatedFile(SearchDir, string) IObfuscatedFile
    }
    
    FilesDeobfuscator --> DotNetFileLoader
```

Sources: [de4dot.cui/FilesDeobfuscator.cs:31-392]()

The `FilesDeobfuscator` manages the deobfuscation of multiple files with three main operation modes:
- `DetectObfuscators()`: Only identifies the obfuscators used in files
- `DeobfuscateOneAtATime()`: Processes each file sequentially
- `DeobfuscateAll()`: Processes all files together

The `DotNetFileLoader` handles file discovery and loading, supporting both explicit file paths and recursive directory scanning.

## 5. Module Writing and Saving

```mermaid
classDiagram
    class AssemblyModule {
        -string filename
        -ModuleDefMD module
        -ModuleContext moduleContext
        +Load() ModuleDefMD
        +Save(string, MetadataFlags, IModuleWriterListener)
    }
    
    class IModuleWriterListener {
        <<interface>>
        +OnWriterEvent(ModuleWriterBase, ModuleWriterEvent)
    }
    
    class ModuleWriterOptions {
        +MetadataOptions metadataOptions
        +WriterEvent: event
    }
    
    AssemblyModule -- IModuleWriterListener
    AssemblyModule -- ModuleWriterOptions
```

Sources: [de4dot.code/AssemblyModule.cs:24-73](), [de4dot.code/ObfuscatedFile.cs:307-313]()

The module writing system uses `dnlib`'s `ModuleWriterOptions` to control how the deobfuscated module is saved:
- `MetadataFlags` control which metadata elements are preserved
- `IModuleWriterListener` allows modification of the writing process
- Different writing options for IL-only vs. mixed-mode assemblies

## 6. Extension Points

De4dot is designed to be extensible, particularly for adding support for new obfuscators:

```mermaid
graph TD
    II["IDeobfuscatorInfo"] --> |"implement"| DI["DeobfuscatorInfo"]
    ID["IDeobfuscator"] --> |"implement"| DEOB["DeobfuscatorBase"]
    DI --> |"creates"| DEOB
    DI --> |"added to"| DILIST["deobfuscatorInfos list"]
    DILIST --> |"used by"| CP["CommandLineParser"]
```

Sources: [de4dot.cui/Program.cs:36-96](), [de4dot.code/deobfuscators/Unknown/Deobfuscator.cs:24-43]()

To add support for a new obfuscator:
1. Create a deobfuscator class extending `DeobfuscatorBase`
2. Implement the `ScanForObfuscator()` method for detection
3. Implement deobfuscation methods
4. Create a `DeobfuscatorInfo` class
5. Add the deobfuscator to the `deobfuscatorInfos` list

## 7. Summary

De4dot's architecture is designed with modularity and extensibility in mind, using a clear separation of concerns:

- The `Program` and `CommandLineParser` handle user interaction
- The `FilesDeobfuscator` manages multiple file deobfuscation
- The `ObfuscatedFile` coordinates single file deobfuscation
- The `IDeobfuscator` implementations provide obfuscator-specific logic
- The `DeobfuscatorBase` provides common deobfuscation functionality
- Support services like `TheAssemblyResolver` assist the process

This modular design allows adding support for new obfuscators without significant changes to the core system, making it flexible and maintainable.

Sources: [de4dot.cui/Program.cs:36-96](), [de4dot.code/ObfuscatedFile.cs:36-105](), [de4dot.code/deobfuscators/DeobfuscatorBase.cs:30-752]()