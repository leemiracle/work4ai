<!-- source: DeepWiki mcp.deepwiki.com · repo Nuitka/Nuitka · page 4 Import System and Module Resolution · fetched 2026-11-17 -->

# Import System and Module Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/BytecodeCaching.py](nuitka/BytecodeCaching.py)
- [nuitka/HardImportRegistry.py](nuitka/HardImportRegistry.py)
- [nuitka/ModuleRegistry.py](nuitka/ModuleRegistry.py)
- [nuitka/Variables.py](nuitka/Variables.py)
- [nuitka/build/include/nuitka/helper/import_hard.h](nuitka/build/include/nuitka/helper/import_hard.h)
- [nuitka/build/static_src/HelpersImportHard.c](nuitka/build/static_src/HelpersImportHard.c)
- [nuitka/importing/Importing.py](nuitka/importing/Importing.py)
- [nuitka/importing/Recursion.py](nuitka/importing/Recursion.py)
- [nuitka/nodes/FunctionNodes.py](nuitka/nodes/FunctionNodes.py)
- [nuitka/nodes/ImportHardNodes.py](nuitka/nodes/ImportHardNodes.py)
- [nuitka/nodes/ImportNodes.py](nuitka/nodes/ImportNodes.py)
- [nuitka/nodes/ModuleNodes.py](nuitka/nodes/ModuleNodes.py)
- [nuitka/nodes/NodeBases.py](nuitka/nodes/NodeBases.py)
- [nuitka/nodes/OutlineNodes.py](nuitka/nodes/OutlineNodes.py)
- [nuitka/nodes/PackageMetadataNodes.py](nuitka/nodes/PackageMetadataNodes.py)
- [nuitka/nodes/PackageResourceNodes.py](nuitka/nodes/PackageResourceNodes.py)
- [nuitka/nodes/VariableAssignNodes.py](nuitka/nodes/VariableAssignNodes.py)
- [nuitka/nodes/VariableDelNodes.py](nuitka/nodes/VariableDelNodes.py)
- [nuitka/optimizations/Optimization.py](nuitka/optimizations/Optimization.py)
- [nuitka/optimizations/TraceCollections.py](nuitka/optimizations/TraceCollections.py)
- [nuitka/optimizations/ValueTraces.py](nuitka/optimizations/ValueTraces.py)
- [nuitka/plugins/standard/PkgResourcesPlugin.py](nuitka/plugins/standard/PkgResourcesPlugin.py)
- [nuitka/reports/Reports.py](nuitka/reports/Reports.py)
- [nuitka/tree/Operations.py](nuitka/tree/Operations.py)

</details>



This document covers Nuitka's import system and how it resolves, locates, and processes Python modules during compilation. This includes the module discovery process, import node representations, recursion decisions, and optimization strategies for different types of imports.

For information about the plugin system that extends import handling, see [Plugin Architecture](#3). For details about how modules are built into the final executable, see [Deployment and Packaging](#5).

## Overview

Nuitka's import system serves as a critical bridge between Python's dynamic import semantics and the static analysis requirements of compilation. The system must resolve imports at compile time, decide which modules to include, and optimize the import process while maintaining Python's import behavior.

The import system consists of several interconnected components:
- **Module location**: Finding modules and packages on the filesystem
- **Import analysis**: Converting Python import statements into specialized nodes
- **Recursion decisions**: Determining which modules should be compiled and included
- **Import optimization**: Using hard imports and compile-time resolution where possible
- **Plugin integration**: Allowing plugins to influence import behavior

Sources: [nuitka/nodes/ImportNodes.py:1-100](), [nuitka/importing/Importing.py:1-50]()

## Import System Architecture

```mermaid
flowchart TD
    subgraph "Python Source"
        PyImport["import module<br/>from package import name<br/>__import__()"]
    end
    
    subgraph "AST Processing"
        TreeBuild["Tree Building<br/>Building.py"]
        ImportNodes["Import Node Creation<br/>ImportNodes.py"]
    end
    
    subgraph "Module Resolution"
        Importing["Module Location<br/>Importing.py<br/>locateModule()"]
        ImportResolving["Import Resolution<br/>ImportResolving.py<br/>resolveModuleName()"]
    end
    
    subgraph "Decision Making"
        Recursion["Recursion Decisions<br/>Recursion.py<br/>decideRecursion()"]
        Plugins["Plugin System<br/>Plugins.py<br/>onModuleEncounter()"]
    end
    
    subgraph "Import Types"
        HardImport["Hard Import Nodes<br/>ImportHardNodes.py<br/>ExpressionImportModuleHard"]
        BuiltinImport["Builtin Imports<br/>ExpressionImportModuleBuiltin"]
        FixedImport["Fixed Imports<br/>ExpressionImportModuleFixed"]
        DynamicImport["Dynamic Imports<br/>ExpressionBuiltinImport"]
    end
    
    subgraph "Caching & Storage"
        ImportCache["Import Cache<br/>ImportCache.py<br/>addImportedModule()"]
        ModuleRegistry["Module Registry<br/>ModuleRegistry.py"]
    end
    
    PyImport --> TreeBuild
    TreeBuild --> ImportNodes
    ImportNodes --> Importing
    ImportNodes --> ImportResolving
    Importing --> Recursion
    Recursion --> Plugins
    
    ImportNodes --> HardImport
    ImportNodes --> BuiltinImport
    ImportNodes --> FixedImport
    ImportNodes --> DynamicImport
    
    Recursion --> ImportCache
    ImportCache --> ModuleRegistry
    
    Plugins --> Recursion
```

Sources: [nuitka/nodes/ImportNodes.py:1-100](), [nuitka/importing/Importing.py:1-50](), [nuitka/importing/Recursion.py:1-50]()

## Module Location and Resolution

The module location system handles the complex task of finding Python modules and packages on the filesystem, following Python's import semantics while providing the information needed for compile-time decisions.

### Core Location Functions

The primary entry point for module location is `locateModule()` in [nuitka/importing/Importing.py:978-990](). This function coordinates with several helper functions:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `findModule()` | Main search logic | Handles relative/absolute imports, respects Python path |
| `_findModuleInPath()` | Path-based search | Searches sys.path and additional directories |
| `getPackageSearchPath()` | Package resolution | Builds search paths for nested packages |
| `isPackageDir()` | Package detection | Determines if directory is a Python package |

### Module Search Process

```mermaid
flowchart TD
    StartSearch["Module Search Request<br/>locateModule()"]
    
    subgraph "Path Resolution"
        NormalizeName["Normalize Module Name<br/>normalizePackageName()"]
        BuildSearchPath["Build Search Path<br/>getPackageSearchPath()"]
        UnpackEggs["Unpack Eggs/Zips<br/>_unpackPathElement()"]
    end
    
    subgraph "Module Discovery"
        ScanPath["Scan Search Paths<br/>_findModuleInPath2()"]
        CheckBuiltin["Check Built-in Modules<br/>isBuiltinModuleName()"]
        FindCandidates["Find Candidates<br/>_findModuleInPath3()"]
    end
    
    subgraph "Candidate Selection"
        PrioritySort["Sort by Priority<br/>priority_map"]
        CaseCheck["Case Sensitivity Check<br/>case_sensitive"]
        ArchCheck["Architecture Check<br/>hasUniversalOrMatchingMacOSArchitecture()"]
    end
    
    subgraph "Result Types"
        BuiltinResult["Built-in Module<br/>finding='built-in'"]
        AbsoluteResult["Absolute Import<br/>finding='absolute'"]
        RelativeResult["Relative Import<br/>finding='relative'"]
        NotFoundResult["Not Found<br/>finding='not-found'"]
    end
    
    StartSearch --> NormalizeName
    NormalizeName --> BuildSearchPath
    BuildSearchPath --> UnpackEggs
    UnpackEggs --> ScanPath
    ScanPath --> CheckBuiltin
    CheckBuiltin --> FindCandidates
    FindCandidates --> PrioritySort
    PrioritySort --> CaseCheck
    CaseCheck --> ArchCheck
    
    ArchCheck --> BuiltinResult
    ArchCheck --> AbsoluteResult
    ArchCheck --> RelativeResult
    ArchCheck --> NotFoundResult
```

Sources: [nuitka/importing/Importing.py:378-504](), [nuitka/importing/Importing.py:660-767]()

### Module Usage Tracking

The system tracks module usage attempts through `ModuleUsageAttempt` structures created by `makeModuleUsageAttempt()`. These capture:

- Module name and location
- Import level and context
- Reason for the import
- Source reference information

Sources: [nuitka/importing/Importing.py:125-156]()

## Import Node Types

Nuitka represents different types of imports using specialized node classes, each optimized for specific import patterns and providing different levels of compile-time information.

### Import Node Hierarchy

```mermaid
classDiagram
    class ExpressionBase {
        +computeExpression()
        +mayRaiseException()
        +mayHaveSideEffects()
    }
    
    class ExpressionImportModuleFixed {
        +module_name: ModuleName
        +value_name: ModuleName
        +finding: str
        +module_usages: tuple
        +_attemptFollow()
    }
    
    class ExpressionImportModuleBuiltin {
        +module_name: ModuleName  
        +builtin_module: object
        +getTypeShape()
        +mayRaiseExceptionImportName()
    }
    
    class ExpressionImportModuleHard {
        +using_module_name: ModuleName
        +module: object
        +allowed: bool
        +guaranteed: bool
        +computeExpressionImportName()
    }
    
    class ExpressionBuiltinImport {
        +follow_attempted: bool
        +finding: str
        +used_modules: list
        +_attemptFollow()
        +_getLevelValue()
    }
    
    class ExpressionImportlibImportModuleCall {
        +_resolveImportLibArgs()
        +computeExpression()
    }
    
    ExpressionBase <|-- ExpressionImportModuleFixed
    ExpressionBase <|-- ExpressionImportModuleBuiltin
    ExpressionBase <|-- ExpressionImportModuleHard
    ExpressionBase <|-- ExpressionBuiltinImport
    ExpressionBase <|-- ExpressionImportlibImportModuleCall
```

Sources: [nuitka/nodes/ImportNodes.py:129-280](), [nuitka/nodes/ImportNodes.py:357-444](), [nuitka/nodes/ImportNodes.py:848-1006]()

### Import Node Characteristics

| Node Type | Use Case | Compile-time Knowledge | Runtime Behavior |
|-----------|----------|----------------------|------------------|
| `ExpressionImportModuleFixed` | Resolved imports with known modules | Full module location info | May still raise ImportError |
| `ExpressionImportModuleBuiltin` | Built-in modules (sys, os, etc.) | Complete module object | Highly optimized, rarely fails |
| `ExpressionImportModuleHard` | Trusted stdlib/known modules | Partial/complete module info | Optimized attribute access |
| `ExpressionBuiltinImport` | Dynamic `__import__()` calls | Limited, depends on arguments | Full Python import semantics |
| `ExpressionImportlibImportModuleCall` | `importlib.import_module()` calls | Argument-dependent | Can be optimized if args are constant |

### Hard Import System

Hard imports represent modules that Nuitka has special knowledge about, allowing for aggressive optimization:

```mermaid
flowchart LR
    subgraph "Hard Import Registry"
        HardModules["hard_modules_stdlib<br/>hard_modules_trust<br/>HardImportRegistry.py"]
        TrustLevels["Trust Levels<br/>trust_constant<br/>trust_importable<br/>trust_may_exist"]
    end
    
    subgraph "Hard Import Nodes"
        HardModuleNode["ExpressionImportModuleHard<br/>guaranteed imports"]
        HardNameNode["ExpressionImportModuleNameHardExists<br/>attribute access"]
        MaybeExistsNode["ExpressionImportModuleNameHardMaybeExists<br/>uncertain attributes"]
    end
    
    subgraph "C-Level Implementation"
        CHardImports["HelpersImportHard.c<br/>IMPORT_HARD_SYS()<br/>IMPORT_HARD_OS()"]
        CHeaders["import_hard.h<br/>Function declarations"]
    end
    
    HardModules --> HardModuleNode
    TrustLevels --> HardNameNode
    TrustLevels --> MaybeExistsNode
    
    HardModuleNode --> CHardImports
    CHardImports --> CHeaders
```

Sources: [nuitka/nodes/ImportHardNodes.py:16-78](), [nuitka/build/static_src/HelpersImportHard.c:10-26](), [nuitka/HardImportRegistry.py]()

## Recursion and Decision Making

The recursion system determines which modules should be compiled and included in the final executable, balancing completeness with size and compilation time.

### Decision Process

The `decideRecursion()` function in [nuitka/importing/Recursion.py:101-149]() implements a multi-stage decision process:

```mermaid
flowchart TD
    StartDecision["Module Discovery<br/>decideRecursion()"]
    
    subgraph "Early Filters"
        CheckMain["Main Module Check<br/>module_name == '__main__'"]
        CheckExtension["Extension Module Check<br/>module_kind == 'extension'"]
        CheckBuiltin["Built-in Check<br/>module_kind == 'built-in'"]
    end
    
    subgraph "Policy Checks"
        CheckEarlyImports["Early Imports<br/>detectEarlyImports()"]
        CheckStdlib["Stdlib Auto-inclusion<br/>detectStdlibAutoInclusionModules()"]
        CheckUserPatterns["User Patterns<br/>getShallFollowInNoCase()<br/>getShallFollowModules()"]
    end
    
    subgraph "Plugin System"
        PluginDecision["Plugin Decision<br/>Plugins.onModuleEncounter()"]
        ConflictCheck["Plugin vs User Conflict<br/>deciding_plugins check"]
    end
    
    subgraph "Final Policies"
        PackageMode["Package Mode Check<br/>shallMakePackage()"]
        ExtraRecursion["Extra Recursion<br/>Lives in user directory"]
        PGODecision["PGO Decision<br/>decideInclusionFromPGO()"]
        StdlibFollow["Stdlib Follow Policy<br/>shallFollowStandardLibrary()"]
    end
    
    StartDecision --> CheckMain
    CheckMain --> CheckExtension
    CheckExtension --> CheckBuiltin
    CheckBuiltin --> CheckEarlyImports
    CheckEarlyImports --> CheckStdlib
    CheckStdlib --> CheckUserPatterns
    CheckUserPatterns --> PluginDecision
    PluginDecision --> ConflictCheck
    ConflictCheck --> PackageMode
    PackageMode --> ExtraRecursion
    ExtraRecursion --> PGODecision
    PGODecision --> StdlibFollow
```

Sources: [nuitka/importing/Recursion.py:152-291]()

### Recursion Results

The decision process returns a tuple `(decision, reason)` where decision can be:
- `True`: Include the module
- `False`: Explicitly exclude the module  
- `None`: No specific decision (default behavior applies)

### Module Usage Consideration

Once modules are included, `considerUsedModules()` processes their dependencies:

1. **Dependency Analysis**: Examines `module.getUsedModules()` to find imports
2. **Recursive Decisions**: Applies recursion logic to each dependency
3. **Plugin Integration**: Calls `Plugins.considerImplicitImports()` for additional dependencies
4. **Error Handling**: Manages forbidden imports and missing modules

Sources: [nuitka/importing/Recursion.py:506-578]()

## Plugin Integration

The import system extensively integrates with Nuitka's plugin architecture to handle special cases, third-party packages, and optimization opportunities.

### Plugin Hook Points

| Hook | Purpose | Implementation |
|------|---------|----------------|
| `onModuleUsageLookAhead()` | Early module discovery notification | Called during recursion decisions |
| `onModuleEncounter()` | Module inclusion decision | Can override default recursion logic |
| `onModuleDiscovered()` | Module registration notification | Called when modules are added to cache |
| `considerImplicitImports()` | Add hidden dependencies | Called after explicit imports are processed |

### Package-Specific Handling

The system includes specialized handling for common Python packages:

```mermaid
flowchart TD
    subgraph "Standard Plugins"
        PkgResources["PkgResourcesPlugin<br/>pkg_resources support<br/>Entry point detection"]
        ImplicitImports["ImplicitImports Plugin<br/>Hidden dependencies<br/>YAML configuration"]
        AntiBloat["AntiBloat Plugin<br/>Code size reduction<br/>Module exclusion"]
    end
    
    subgraph "Metadata Systems"
        PkgResourcesNodes["PackageMetadataNodes.py<br/>ExpressionPkgResourcesRequireCall<br/>ExpressionPkgResourcesGetDistributionCall"]
        ImportlibMetadata["ImportlibMetadata Support<br/>ExpressionImportlibMetadataVersionCall<br/>ExpressionImportlibMetadataDistributionCall"]
    end
    
    subgraph "Resource Access"
        PackageResources["PackageResourceNodes.py<br/>ExpressionPkgutilGetDataCall<br/>ExpressionImportlibResourcesReadBinaryCall"]
    end
    
    PkgResources --> PkgResourcesNodes
    ImplicitImports --> PackageResources
    PkgResourcesNodes --> ImportlibMetadata
```

Sources: [nuitka/plugins/standard/PkgResourcesPlugin.py:19-143](), [nuitka/nodes/PackageMetadataNodes.py:60-123](), [nuitka/nodes/PackageResourceNodes.py:31-84]()

## Import Caching

Nuitka maintains an import cache to avoid rebuilding module trees and to handle cases where modules may be temporarily unused but later reactivated.

### Cache Structure

The `ImportCache` module maintains two primary data structures:

```python
imported_modules = {}      # Key: (filename, full_name) -> Module
imported_by_name = {}      # Key: full_name -> Module
```

### Cache Operations

| Function | Purpose | Usage |
|----------|---------|-------|
| `addImportedModule()` | Add module to cache | Called when new modules are built |
| `getImportedModuleByName()` | Retrieve by name | Used for name-based lookups |
| `getImportedModuleByNameAndPath()` | Retrieve by name and path | Used for path-specific lookups |
| `replaceImportedModule()` | Replace cached module | Used during optimization passes |

The cache automatically handles package directory normalization and ensures consistency between the two data structures.

Sources: [nuitka/importing/ImportCache.py:23-80]()

## Import Flow Summary

The complete import processing flow integrates all these components:

```mermaid
sequenceDiagram
    participant PS as "Python Source"
    participant TB as "Tree Building"
    participant IN as "Import Nodes"
    participant ML as "Module Location"
    participant RD as "Recursion Decision"
    participant PL as "Plugins"
    participant IC as "Import Cache"
    participant MR as "Module Registry"
    
    PS->>TB: import statement
    TB->>IN: Create import node
    IN->>ML: locateModule()
    ML->>RD: Module found, decide recursion
    RD->>PL: onModuleEncounter()
    PL->>RD: Plugin decision
    RD->>IN: Recursion decision
    IN->>IC: Cache module usage
    IC->>MR: Register for compilation
    
    Note over PL,MR: Process continues recursively<br/>for all discovered modules
```

This system ensures that Nuitka can handle the full complexity of Python's import system while providing the static analysis and optimization opportunities needed for effective compilation.

Sources: [nuitka/nodes/ImportNodes.py:1021-1100](), [nuitka/importing/Recursion.py:58-91](), [nuitka/importing/ImportCache.py:23-41]()

---

