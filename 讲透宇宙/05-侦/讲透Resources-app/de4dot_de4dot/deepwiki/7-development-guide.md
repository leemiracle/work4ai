<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 7 Development Guide · fetched 2026-11-16 -->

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

