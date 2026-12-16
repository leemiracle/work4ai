<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 2 Core Architecture · fetched 2026-11-16 -->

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

