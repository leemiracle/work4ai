<!-- source: DeepWiki mcp.deepwiki.com · repo gopherjs/gopherjs · page 3 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/build.go](build/build.go)
- [build/context.go](build/context.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/jsFile/jsFile.go](compiler/jsFile/jsFile.go)
- [tool.go](tool.go)

</details>



The GopherJS build system manages the process of compiling Go packages into JavaScript. It handles package loading, dependency resolution, source code augmentation, and interactions with the compiler. This document explains how the build system coordinates these activities to produce JavaScript code from Go sources.

For information about how the command-line interface interacts with the build system, see [Command-Line Interface](#3.1). For details on the internal compiler operation, see [Compilation Pipeline](#2.1).

## Overview

The GopherJS build system serves as a bridge between the command-line tool and the compiler. It provides the infrastructure to:

1. Load and resolve Go packages and their dependencies
2. Augment standard library packages with JavaScript-specific implementations
3. Parse and process Go source files
4. Manage compilation caching for better performance
5. Support file watching for incremental builds
6. Generate JavaScript output files with optional source maps

## Architecture

### Build System Components

```mermaid
flowchart TD
    subgraph "Build System Components"
        Session["Session\nManages build state"]
        XContext["XContext\nHandles package loading"]
        PackageData["PackageData\nExtended package info"]
        SourceMapping["SourceMapping\nSource map generation"]
    end

    subgraph "External Components"
        CLI["Command-Line Tool"]
        Compiler["GopherJS Compiler"]
        FSWatcher["Filesystem Watcher"]
        Cache["Build Cache"]
    end

    CLI -->|"Invokes"| Session
    Session -->|"Creates & uses"| XContext
    Session -->|"Loads"| PackageData
    Session -->|"Passes sources to"| Compiler
    Session -->|"Uses"| SourceMapping
    Session -->|"Optionally uses"| FSWatcher
    Session -->|"May use"| Cache
    XContext -.->|"Different implementations"| ChainedCtx["chainedCtx"]
    XContext -.->|"Different implementations"| SimpleCtx["simpleCtx"]
    XContext -->|"Resolves"| PackageData
```

Sources: [build/build.go:746-770](), [build/context.go:67-77]()

### Build Process Flow

```mermaid
flowchart TB
    BuildStart["Build Start"] --> LoadPackages["Load Packages"]
    LoadPackages -->|"For each package"| ParseAugment["Parse & Augment Sources"]
    ParseAugment --> PrepareAnalyze["Prepare & Analyze Sources"]
    PrepareAnalyze --> CompilePackage["Compile Packages"]
    CompilePackage --> WriteOutput["Write Output"]
    
    subgraph "Package Loading"
        LoadPackages --> FindPackage["Find Package"]
        FindPackage --> LoadDependencies["Load Dependencies"]
        LoadDependencies --> CheckModTime["Check Modification Time"]
    end
    
    subgraph "Source Processing"
        ParseAugment --> ParseOriginal["Parse Original Files"]
        ParseAugment --> ParseOverlay["Parse Overlay Files"]
        ParseOriginal --> MergeFiles["Merge Files"]
        ParseOverlay --> MergeFiles
    end
    
    subgraph "Cache Management"
        CheckModTime --> CheckArchiveCache["Check Archive Cache"]
        CheckArchiveCache -->|"Cache miss"| ParseAugment
        CheckArchiveCache -->|"Cache hit"| UseCachedArchive["Use Cached Archive"]
    end
```

Sources: [build/build.go:922-940](), [build/build.go:1105-1141]()

## Build Context

The build system uses a custom build context that extends Go's standard build context with GopherJS-specific features. The primary interface is `XContext`, which abstracts away different package sources.

### XContext Interface

`XContext` provides a unified interface for importing packages from different sources:

```mermaid
classDiagram
    class XContext {
        <<interface>>
        +Import(path, srcDir string, mode build.ImportMode) (*PackageData, error)
        +Env() Env
        +Match(patterns []string) ([]string, error)
    }
    
    XContext <|-- simpleCtx
    XContext <|-- chainedCtx
    
    class simpleCtx {
        -bctx build.Context
        -isVirtual bool
        +Import()
        +Env()
        +Match()
    }
    
    class chainedCtx {
        -primary XContext
        -secondary XContext
        +Import()
        +Env()
        +Match()
    }
    
    class PackageData {
        +*build.Package
        +JSFiles []jsFile.JSFile
        +IsTest bool
        +SrcModTime time.Time
        +UpToDate bool
        +IsVirtual bool
    }
```

Sources: [build/context.go:63-77](), [build/build.go:630-641]()

The build system supports several types of contexts:

1. **goCtx**: Loads packages from the real filesystem (GOROOT/GOPATH or Go Modules)
2. **overlayCtx**: Loads GopherJS-specific native overrides for standard library packages
3. **gopherjsCtx**: Loads embedded GopherJS packages (js, nosync)
4. **chainedCtx**: Combines multiple contexts, trying primary first then falling back to secondary

These contexts allow GopherJS to handle both standard Go packages and its own special packages seamlessly.

Sources: [build/context.go:292-404]()

## Package Loading and Processing

### Session Management

The `Session` struct is the main entry point of the build system. It maintains the state of a single GopherJS build run:

```go
type Session struct {
    options *Options
    xctx XContext
    importPaths map[string]map[string]string
    sources map[string]*sources.Sources
    UpToDateArchives map[string]*compiler.Archive
    Watcher *fsnotify.Watcher
}
```

A new session is created for each build command execution. In watch mode, the session stays alive and responds to file changes.

Sources: [build/build.go:746-770](), [build/build.go:772-804]()

### Package Loading

The package loading process recursively resolves dependencies:

```mermaid
flowchart TD
    LoadPackages["loadPackages(pkg)"] --> CheckExists{{"Already loaded?"}}
    CheckExists -->|"Yes"| ReturnExisting["Return existing sources"]
    CheckExists -->|"No"| CheckModTime["Check modification times"]
    CheckModTime --> LoadDeps["Load dependencies"]
    LoadDeps --> ParseFiles["Parse and augment files"]
    ParseFiles --> CacheSources["Cache sources"]
    CacheSources --> ReturnSources["Return sources"]
```

Sources: [build/build.go:1052-1116]()

### Package Augmentation

A key feature of the build system is its ability to augment standard library packages with GopherJS-specific implementations. This is done through a system of overlay files:

1. **parseAndAugment**: Loads both original and overlay files
2. **augmentOverlayFile**: Processes compiler directives in overlay files
3. **augmentOriginalFile**: Modifies original files based on overlay information

The augmentation process supports several directives:
- `gopherjs:keep-original`: Keeps original implementation alongside the new one
- `gopherjs:purge`: Removes both original and overlay implementations
- `gopherjs:override-signature`: Changes the function signature but keeps the body

Sources: [build/build.go:169-194](), [build/build.go:283-438]()

## Compilation Process

### Package Compilation

Once packages are loaded and parsed, they're compiled into archives:

```mermaid
flowchart LR
    Sources["Source Files"] --> PrepareAll["PrepareAllSources"]
    PrepareAll --> SortSources["Sort by Import Depth"]
    SortSources --> CompilePackages["Compile Each Package"]
    CompilePackages --> CacheArchives["Cache Archives"]
    CacheArchives --> Finalize["Finalize Output"]
```

The `Archive` type represents a compiled package and contains:
- Declarations for all package-level symbols
- JavaScript code from `.inc.js` files
- Type information for exported symbols
- File set for source mapping

Sources: [build/build.go:1118-1141](), [compiler/compiler.go:40-64]()

### Dead Code Elimination

The build system performs dead code elimination in conjunction with the compiler to reduce the output size:

1. The compiler identifies live declarations through a reachability analysis
2. The build system includes only live declarations in the output

For more details on the dead code elimination algorithm, see [Dead Code Elimination](#2.4).

Sources: [compiler/compiler.go:121-135]()

## Output Generation

### Output Writing

The final output is generated by:

1. Collecting all dependencies
2. Writing the JavaScript prelude
3. Writing code for each package
4. Writing the initialization code

For command packages (those with `main` function), the output is written to a single JavaScript file, along with an optional source map file.

Sources: [build/build.go:1226-1258](), [compiler/compiler.go:111-166]()

### Source Maps

GopherJS generates source maps to help with debugging:

```go
func (s *Session) SourceMappingCallback(m *sourcemap.Map) func(...) {
    return NewMappingCallback(m, s.xctx.Env().GOROOT, s.xctx.Env().GOPATH, s.options.MapToLocalDisk)
}
```

Source maps link generated JavaScript back to the original Go source, making debugging easier.

Sources: [build/build.go:1221-1223](), [compiler/compiler.go:353-392]()

## Build Caching

To improve build performance, GopherJS implements a caching system:

1. Archives are cached in memory during a session
2. Modification times are tracked to detect changes
3. When a file is changed, its package and all dependent packages are recompiled

In watch mode, the cache is used extensively to only recompile changed packages.

Sources: [build/build.go:1052-1081](), [build/build.go:1118-1166]()

## Command Integration

The build system is designed to support various commands provided by the GopherJS CLI:

| Command | Build System Function | Description |
|---------|------------------------|-------------|
| build | BuildFiles/BuildProject | Compiles packages to JavaScript |
| install | BuildProject | Compiles and places output in install location |
| run | BuildFiles | Compiles and executes with Node.js |
| test | BuildProject | Compiles and runs tests |
| serve | (Custom HTTP handler) | Dynamically compiles on HTTP request |

Each command uses the build system in slightly different ways, but all follow the same core package loading and compilation process.

Sources: [tool.go:88-510]()

## Summary

The GopherJS build system provides a comprehensive framework for transforming Go code into JavaScript. It handles package loading, dependency resolution, source code augmentation, and compilation. The system is designed to be flexible, supporting different package sources and build modes while maintaining compatibility with the Go package model.

---

