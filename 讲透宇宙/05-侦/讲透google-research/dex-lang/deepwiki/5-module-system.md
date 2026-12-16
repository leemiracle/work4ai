<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 5 Module System · fetched 2026-11-24 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)

</details>



## Purpose and Scope

This document describes the module system in Dex, which provides mechanisms for organizing code into reusable units, importing functionality between files, and efficiently caching compiled modules. It covers how modules are loaded, resolved, evaluated, and cached. For information about evaluating individual expressions or declarations within modules, see the Compiler Pipeline [2]().

## Overview

The Dex module system allows developers to organize code across multiple files and leverage code reuse through imports. The system handles:

1. Module discovery and loading
2. Transitive dependency resolution
3. Import management
4. Efficient caching of compiled modules

### Module System Architecture

```mermaid
flowchart TB
    subgraph "Module Loader"
        findDepsTransitively["findDepsTransitively"]
        loadModuleSource["loadModuleSource"]
        parseUModuleDepsCached["parseUModuleDepsCached"]
    end

    subgraph "Module Evaluator"
        evalPartiallyParsedUModuleCached["evalPartiallyParsedUModuleCached"]
        evalPartiallyParsedUModule["evalPartiallyParsedUModule"] 
        evalUModule["evalUModule"]
    end

    subgraph "Import System"
        ensureModuleLoaded["ensureModuleLoaded"]
        importModule["importModule"]
    end

    subgraph "Caching System"
        loadCache["loadCache"]
        storeCache["storeCache"]
        clearCache["clearCache"]
    end

    DexSource["Source Files (.dx)"] --> findDepsTransitively
    findDepsTransitively --> loadModuleSource
    loadModuleSource --> parseUModuleDepsCached
    parseUModuleDepsCached --> evalPartiallyParsedUModuleCached
    
    evalPartiallyParsedUModuleCached --> evalPartiallyParsedUModule
    evalPartiallyParsedUModule --> evalUModule
    
    REPL["REPL/Script Session"] --> ensureModuleLoaded
    ensureModuleLoaded --> findDepsTransitively
    ensureModuleLoaded --> evalPartiallyParsedUModuleCached
    importModule --> ensureModuleLoaded
    
    evalPartiallyParsedUModuleCached --> Caching{{"Check Cache"}}
    Caching -- "Cache Hit" --> CachedResult["Cached Result"]
    Caching -- "Cache Miss" --> evalPartiallyParsedUModule
    
    TopStateEx["TopStateEx Environment"] <--> loadCache
    TopStateEx <--> storeCache
    clearCache --> Cache[("Cache File")]
```

Sources: [src/lib/TopLevel.hs:198-206](), [src/lib/TopLevel.hs:347-368](), [src/lib/TopLevel.hs:724-745]()

## Module Structure and Names

In Dex, modules are represented as source files with a `.dx` extension. Each module has a source name that identifies it. There are three types of module names:

```mermaid
classDiagram
    class ModuleSourceName {
        <<enum>>
    }
    ModuleSourceName <|-- OrdinaryModule
    ModuleSourceName <|-- Prelude
    ModuleSourceName <|-- Main
    
    class OrdinaryModule {
        +String name
    }
    
    class Prelude {
        "Special module loaded by default"
    }
    
    class Main {
        "Entry point module"
    }
```

Sources: [src/lib/TopLevel.hs:697-702]()

### Module Loading Process

When Dex needs to load a module, it follows this process:

1. The module file is located using the configured library paths
2. The module's dependencies are identified by parsing its imports
3. Dependencies are loaded recursively in dependency order
4. Each module's contents are parsed, evaluated, and cached

This is implemented primarily in the `ensureModuleLoaded` and `findDepsTransitively` functions.

```mermaid
flowchart TB
    Start["Load Module Request"] --> LocateModule["Locate Module File"]
    LocateModule --> ParseImports["Parse Module Imports"]
    ParseImports --> FindDeps["Find Transitive Dependencies"]
    FindDeps --> SortDeps["Topologically Sort Dependencies"]
    SortDeps --> LoadDeps["Load Dependencies First"]
    LoadDeps --> EvalModule["Evaluate Module"]
    EvalModule --> CacheModule["Cache Module Evaluation"]
    CacheModule --> FinishLoad["Module Loaded"]
```

Sources: [src/lib/TopLevel.hs:198-206](), [src/lib/TopLevel.hs:347-368]()

## Module Evaluation

When a module is evaluated, it goes through several phases:

1. **Parsing**: The module's source code is parsed into an abstract syntax tree
2. **Type Checking**: The module's declarations are type-checked
3. **Evaluation**: The module's declarations are evaluated
4. **Caching**: The results are cached for future use

These phases are handled by the `evalPartiallyParsedUModule` and `evalUModule` functions.

```mermaid
flowchart TB
    subgraph "Module Evaluation Process"
        Source["Source Code"] --> Parse["Parse"]
        Parse --> UModule["Untyped Module (UModule)"]
        UModule --> TypeCheck["Type Check"]
        TypeCheck --> Module["Typed Module (Module)"]
        Module --> Emit["Emit Module Binding"]
    end
    
    subgraph "Module Structure"
        Module2["Module"] --> Name["Module Name"]
        Module2 --> DirectDeps["Direct Dependencies"]
        Module2 --> TransDeps["Transitive Dependencies"]
        Module2 --> SourceMap["Source Map"]
        Module2 --> SynthCandidates["Synthetic Candidates"]
    end
```

Sources: [src/lib/TopLevel.hs:413-431]()

### Cached Evaluation

To improve performance, Dex caches the results of module evaluation. The caching system tracks:

- File hashes to detect changes to module source code
- Module dependencies to detect changes to imported modules
- Evaluation results to avoid redundant computation

This is implemented in the `evalPartiallyParsedUModuleCached` function.

```mermaid
flowchart TB
    ModuleRequest["Module Request"] --> CheckCache{"Check Cache Entry"}
    CheckCache -- "Cache Miss" --> LoadDeps["Load Dependencies"]
    CheckCache -- "Cache Hit" --> ValidateHash{"Validate File Hash & Deps"}
    ValidateHash -- "Invalid" --> LoadDeps
    ValidateHash -- "Valid" --> CachedResult["Return Cached Result"]
    
    LoadDeps --> EvalModule["Evaluate Module"]
    EvalModule --> UpdateCache["Update Cache"]
    UpdateCache --> ReturnResult["Return Result"]
```

Sources: [src/lib/TopLevel.hs:387-411]()

## Caching System

The module system uses a persistent cache stored on disk to avoid recompiling unchanged modules between Dex sessions. This cache contains:

1. Compiled module evaluation results
2. Module dependencies information
3. Serialized representations of runtime values

The cache is loaded at startup and saved when Dex exits.

### Cache Structure

```mermaid
flowchart TB
    subgraph "TopStateEx"
        Env["Environment"]
        RuntimeEnv["Runtime Environment"]
    end
    
    subgraph "Cached Data"
        ModuleEvaluations["Module Evaluations"]
        ParsedDeps["Parsed Dependencies"]
        SpecializedCode["Specialized Code"]
    end
    
    Env --> Cache["Cache"]
    Cache --> ModuleEvaluations
    Cache --> ParsedDeps
    Cache --> SpecializedCode
    
    ModuleEvaluations --> CacheEntry["(FileHash, Dependencies) → Module"]
    ParsedDeps --> DepEntry["Name → (FileHash, [Dependencies])"]
```

Sources: [src/lib/TopLevel.hs:724-788](), [src/lib/Serialize.hs:1-88]()

### Pointer Snapshots

The caching system uses pointer snapshots to serialize and deserialize data with pointers. This allows compiled code with memory references to be properly cached and restored between sessions.

```mermaid
flowchart TB
    subgraph "Pointer Handling"
        takePtrSnapshot["takePtrSnapshot"]
        restorePtrSnapshot["restorePtrSnapshot"]
    end
    
    subgraph "Snapshot Types"
        PtrLitVal["PtrLitVal"] --> NullPtr["NullPtr"]
        PtrLitVal --> ActualPtr["PtrLitVal (Raw Pointer)"]
        PtrLitVal --> SnapShot["PtrSnapshot"]
        
        SnapShot --> ByteArray["ByteArray"]
        SnapShot --> PtrArray["PtrArray"]
    end
    
    ActualPtr -- "Serialize" --> takePtrSnapshot
    takePtrSnapshot --> SnapShot
    SnapShot -- "Deserialize" --> restorePtrSnapshot
    restorePtrSnapshot --> ActualPtr
```

Sources: [src/lib/Serialize.hs:31-68]()

## Library Paths and Import Resolution

Dex looks for modules in specified library paths. These paths can be:

1. Built-in library path (included with Dex)
2. User-specified directories

The library paths are configured through command-line arguments or environment variables.

### Library Path Configuration

```mermaid
flowchart TB
    subgraph "LibPath Types"
        LibPath["LibPath"]
        LibDirectory["LibDirectory FilePath"]
        LibBuiltinPath["LibBuiltinPath"]
        
        LibPath --> LibDirectory
        LibPath --> LibBuiltinPath
    end
    
    subgraph "EvalConfig"
        Config["EvalConfig"] --> BackendName["backendName"]
        Config --> LibPaths["libPaths: [LibPath]"]
        Config --> PreludeFile["preludeFile: Maybe FilePath"]
        Config --> OptLevel["optLevel"]
    end
    
    CommandLine["Command Line Arguments"] --> Config
    Config --> ModuleLoader["Module Loading System"]
    ModuleLoader --> findFullPath["findFullPath"]
    findFullPath --> resolveBuiltinPath["resolveBuiltinPath"]
```

The built-in library path is resolved to the installation directory of Dex, while user-specified directories are used as-is.

Sources: [src/lib/TopLevel.hs:84-92](), [src/lib/TopLevel.hs:694-710](), [src/dex.hs:147-154]()

## Prelude and Standard Library

Dex includes a standard prelude that is automatically imported in every module unless explicitly disabled. The prelude provides basic functionality like:

- Type definitions and type classes
- Common functions and operators
- Standard data structures

The prelude is treated as a special module named `Prelude`.

```mermaid
flowchart TB
    UserModule["User Module"] --> ImportPrelude["Import Prelude"]
    ImportPrelude --> PreludeModule["Prelude Module"]
    PreludeModule --> StdLib["Standard Library Modules"]
    
    EvalConfig["EvalConfig"] --> PreludePath["preludeFile"]
    PreludePath -- "Default" --> BuiltinPrelude["Built-in Prelude"]
    PreludePath -- "Custom" --> CustomPrelude["Custom Prelude"]
    
    BuiltinPrelude --> PreludeModule
    CustomPrelude --> PreludeModule
```

Sources: [src/lib/TopLevel.hs:60-69](), [src/dex.hs:147-154]()

## Module-Related Commands

Dex provides several commands for working with modules:

| Command | Description |
|---------|-------------|
| `dex script <file.dx>` | Execute a Dex script file |
| `dex repl` | Start an interactive REPL session |
| `dex clean` | Clear the module cache |

Sources: [src/dex.hs:121-130](), [makefile:390-398]()

## Performance Considerations

Module loading and evaluation can be a significant performance bottleneck, especially for large projects. The caching system helps mitigate this by:

1. Avoiding re-parsing unchanged modules
2. Skipping re-evaluation of unchanged modules and their dependencies
3. Persisting compiled code between sessions

This is particularly important for interactive use cases like the REPL and web interface.

Sources: [src/lib/TopLevel.hs:387-411](), [src/lib/TopLevel.hs:724-745]()

---

