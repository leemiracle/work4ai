<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 1 Overview · fetched 2026-11-16 -->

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

