<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · extra page Rewatch Build System · fetched 2026-11-17 -->

# Rewatch Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [rewatch/CompilerConfigurationSpec.md](rewatch/CompilerConfigurationSpec.md)
- [rewatch/src/build.rs](rewatch/src/build.rs)
- [rewatch/src/build/build_types.rs](rewatch/src/build/build_types.rs)
- [rewatch/src/build/clean.rs](rewatch/src/build/clean.rs)
- [rewatch/src/build/compile.rs](rewatch/src/build/compile.rs)
- [rewatch/src/build/deps.rs](rewatch/src/build/deps.rs)
- [rewatch/src/build/packages.rs](rewatch/src/build/packages.rs)
- [rewatch/src/build/parse.rs](rewatch/src/build/parse.rs)
- [rewatch/src/build/read_compile_state.rs](rewatch/src/build/read_compile_state.rs)
- [rewatch/src/cli.rs](rewatch/src/cli.rs)
- [rewatch/src/config.rs](rewatch/src/config.rs)
- [rewatch/src/helpers.rs](rewatch/src/helpers.rs)
- [rewatch/src/main.rs](rewatch/src/main.rs)
- [rewatch/src/project_context.rs](rewatch/src/project_context.rs)
- [rewatch/src/sourcedirs.rs](rewatch/src/sourcedirs.rs)
- [rewatch/src/watcher.rs](rewatch/src/watcher.rs)
- [rewatch/testrepo/package.json](rewatch/testrepo/package.json)
- [rewatch/testrepo/yarn.lock](rewatch/testrepo/yarn.lock)
- [rewatch/tests/compile.sh](rewatch/tests/compile.sh)
- [rewatch/tests/experimental.sh](rewatch/tests/experimental.sh)
- [rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt](rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt)
- [rewatch/tests/snapshots/dependency-cycle.txt](rewatch/tests/snapshots/dependency-cycle.txt)
- [rewatch/tests/snapshots/remove-file.txt](rewatch/tests/snapshots/remove-file.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt](rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep.txt](rewatch/tests/snapshots/rename-file-internal-dep.txt)
- [rewatch/tests/snapshots/rename-file-with-interface.txt](rewatch/tests/snapshots/rename-file-with-interface.txt)
- [rewatch/tests/snapshots/rename-file.txt](rewatch/tests/snapshots/rename-file.txt)
- [rewatch/tests/snapshots/rename-interface-file.txt](rewatch/tests/snapshots/rename-interface-file.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



The Rewatch Build System is a Rust-based build system that became the default build system for ReScript in version 12. It provides file watching, incremental compilation, and serves as the primary interface for the `rescript` command. This document covers the architecture, implementation, and integration of the rewatch system within the ReScript toolchain.

For information about the legacy ninja-based build system that rewatch replaced, see [Legacy Build System (bsb/ninja)](#2.2.2). For details about the core ReScript compiler that rewatch orchestrates, see [ReScript Compiler (bsc)](#2.1).

## System Overview

The rewatch build system represents a major architectural shift in ReScript's build infrastructure, moving from a ninja-based system (`bsb`) to a Rust-based implementation that provides enhanced file watching capabilities and improved performance.

### Rewatch vs Legacy Build System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        A["`rescript` command"] --> B["Build System Router"]
        C["`rescript legacy` command"] --> B
    end
    
    subgraph "Build Systems"
        B --> D["rewatch (Default v12+)"]
        B --> E["bsb/ninja (Legacy)"]
        
        D --> F["rescript.exe (Rust binary)"]
        E --> G["rescript-legacy.exe"]
        E --> H["ninja.exe"]
        E --> I["bsb_helper.exe"]
    end
    
    subgraph "Core Compilation"
        F --> J["bsc.exe"]
        G --> J
        H --> J
        I --> J
    end
    
    subgraph "File System"
        K["ReScript Source Files"] --> D
        K --> E
        L["rescript.json Config"] --> D
        L --> E
    end
    
    style F fill:#e1f5fe
    style D fill:#e1f5fe
```

Sources: [CHANGELOG.md:150-155](), [package.json:40-45](), [Makefile:18-20]()

### Core Components

The rewatch system consists of several key components working together:

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `rescript.exe` | Rust Binary | Main rewatch executable | `rewatch/src/` |
| File Watcher | Rust Module | Monitors source file changes | Built into rewatch |
| Dependency Graph | Internal | Tracks module dependencies | Built into rewatch |
| Compiler Interface | Process Spawning | Invokes `bsc.exe` for compilation | Built into rewatch |

Sources: [rewatch/Cargo.toml:1-34](), [scripts/copyExes.js:48-50]()

## Architecture and Implementation

### Rust-Based Core Architecture

```mermaid
graph LR
    subgraph "rewatch Binary Structure"
        A["main.rs"] --> B["File Watcher"]
        A --> C["Dependency Tracker"]  
        A --> D["Compiler Interface"]
        A --> E["CLI Handler"]
        
        B --> F["notify crate"]
        C --> G["Dependency Graph"]
        D --> H["bsc.exe Process"]
        E --> I["clap Arguments"]
    end
    
    subgraph "External Dependencies"
        J["Source Files (.res/.resi)"] --> B
        K["rescript.json"] --> E
        L["File System Events"] --> F
    end
    
    subgraph "Compilation Output"
        H --> M["JavaScript Files"]
        H --> N["Type Definition Files"]
        H --> O["Build Artifacts"]
    end
```

Sources: [rewatch/Cargo.toml:7-29](), [.github/workflows/ci.yml:130-150]()

The rewatch system leverages several Rust crates for its functionality:

- **notify**: File system watching (`notify = "5.1.0"`)
- **futures**: Async runtime management (`futures = "0.3.25"`)
- **clap**: Command-line argument parsing (`clap = { version = "4.3", features = ["derive"] }`)
- **rayon**: Parallel processing (`rayon = "1.6.1"`)

### Build Process Flow

```mermaid
sequenceDiagram
    participant User
    participant rewatch["rescript.exe"]
    participant FileWatcher["File Watcher"]
    participant DepTracker["Dependency Tracker"]
    participant bsc["bsc.exe"]
    
    User->>rewatch: "rescript build"
    rewatch->>FileWatcher: Initialize watching
    rewatch->>DepTracker: Build dependency graph
    
    loop Incremental Compilation
        FileWatcher->>rewatch: File change detected
        rewatch->>DepTracker: Update affected modules
        DepTracker->>rewatch: Return compilation order
        rewatch->>bsc: Compile changed modules
        bsc->>rewatch: Return compilation results
        rewatch->>User: Display build status
    end
```

Sources: [CHANGELOG.md:150-155](), [rewatch/Cargo.toml:21]()

## File Watching and Incremental Compilation

The rewatch system provides sophisticated file watching capabilities that enable efficient incremental compilation:

### File System Integration

```mermaid
graph TB
    subgraph "File System Layer"
        A["Source Directory"] --> B[".res files"]
        A --> C[".resi files"] 
        A --> D["rescript.json"]
    end
    
    subgraph "Watch System"
        E["notify Watcher"] --> F["Event Queue"]
        F --> G["Change Detection"]
        G --> H["Dependency Analysis"]
    end
    
    subgraph "Compilation Pipeline"
        H --> I["Module Ordering"]
        I --> J["Incremental Build"]
        J --> K["bsc.exe Invocation"]
    end
    
    B --> E
    C --> E
    D --> E
    
    style E fill:#fff3e0
    style H fill:#e8f5e8
```

Sources: [rewatch/Cargo.toml:21](), [CHANGELOG.md:69-70]()

The file watching system supports:
- **Real-time monitoring** of source file changes
- **Dependency-aware rebuilding** that only recompiles affected modules
- **Cross-platform compatibility** across Linux, macOS, and Windows
- **Performance optimization** through parallel compilation

## Version Management and Distribution

### Platform-Specific Distribution

The rewatch binary is distributed through platform-specific npm packages:

| Platform Package | Architecture | Binary Location |
|------------------|--------------|-----------------|
| `@rescript/darwin-arm64` | macOS ARM64 | `bin/rescript.exe` |
| `@rescript/darwin-x64` | macOS Intel | `bin/rescript.exe` |
| `@rescript/linux-arm64` | Linux ARM64 | `bin/rescript.exe` |
| `@rescript/linux-x64` | Linux x64 | `bin/rescript.exe` |
| `@rescript/win32-x64` | Windows x64 | `bin/rescript.exe` |

Sources: [packages/@rescript/darwin-arm64/package.json:31-39](), [packages/@rescript/linux-x64/package.json:31-39]()

### Version Synchronization

```mermaid
graph LR
    A["yarn.config.cjs"] --> B["EXPECTED_VERSION"]
    B --> C["bs_version.ml"]
    B --> D["Cargo.toml"]
    B --> E["package.json files"]
    
    F["yarn constraints"] --> G["Version Validation"]
    G --> H["CI/CD Enforcement"]
    
    C --> F
    D --> F  
    E --> F
    
    style B fill:#fff3e0
```

Sources: [yarn.config.cjs:17-96](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3]()

## Integration with CI/CD Pipeline

### Build and Test Infrastructure

The rewatch system is integrated into the comprehensive CI/CD pipeline:

```mermaid
graph TB
    subgraph "CI Build Process"
        A["GitHub Actions"] --> B["Rust Toolchain Setup"]
        B --> C["Cargo Build"]
        C --> D["Binary Artifact"]
        
        D --> E["Platform Distribution"]
        E --> F["Integration Tests"]
        F --> G["NPM Publication"]
    end
    
    subgraph "Testing Layers"
        H["Unit Tests"] --> I["cargo test"]
        J["Integration Tests"] --> K["rewatch/tests/suite-ci.sh"]
        L["Installation Tests"] --> M["pkg.pr.new validation"]
    end
    
    C --> H
    D --> J
    G --> L
    
    style C fill:#f3e5f5
    style K fill:#e1f5fe
```

Sources: [.github/workflows/ci.yml:123-144](), [.github/workflows/ci.yml:377-379]()

### Cross-Platform Compilation

The CI system builds rewatch for multiple targets:

- **Linux**: `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl`
- **macOS**: `x86_64-apple-darwin`, `aarch64-apple-darwin`  
- **Windows**: `x86_64-pc-windows-gnu`

Each platform target produces a statically-linked binary for distribution in the corresponding platform package.

Sources: [.github/workflows/ci.yml:35-59](), [scripts/copyExes.js:48-50]()

## Testing and Validation

### Test Suite Organization

The rewatch system includes comprehensive testing at multiple levels:

| Test Type | Location | Purpose |
|-----------|----------|---------|
| Rust Unit Tests | `cargo test` | Core functionality validation |
| Integration Tests | `rewatch/tests/suite-ci.sh` | End-to-end build testing |
| Installation Tests | CI pipeline | Package installation validation |
| Syntax Tests | `scripts/test_syntax.sh` | Parser integration testing |

Sources: [.github/workflows/ci.yml:140-143](), [scripts/test_syntax.sh:1-122](), [Makefile:46-47]()

### Compatibility Testing

The system maintains backward compatibility through:
- **Legacy fallback**: `rescript legacy` command for ninja-based builds
- **Configuration compatibility**: Existing `rescript.json` files work unchanged
- **API stability**: Consistent command-line interface across versions

Sources: [CHANGELOG.md:150-155](), [package.json:44]()

---

