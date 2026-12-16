<!-- source: DeepWiki mcp.deepwiki.com · repo DragonBones/DragonBonesJS · page 4 Build System and Tools · fetched 2026-11-12 -->

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .npmignore
- builds/build_base.js
- builds/build_egret.js
- builds/build_hilo.js
- builds/build_phaser.js
- builds/build_pixi.js
- builds/cli.js
- builds/index.js
- package.json
- package.json.js

</details>



This document covers the DragonBones JavaScript runtime build infrastructure, which compiles TypeScript source code into framework-specific JavaScript libraries. The build system uses the `dbr` CLI tool to generate optimized runtime libraries for different game engines including Egret, PixiJS, Phaser, and Hilo.

For information about using the compiled outputs in your applications, see [Engine Integrations](#3). For details about the CLI tool usage, see [CLI Tools (dbr)](#4.1).

## Build System Architecture

The DragonBones build system follows a modular architecture where a base build class provides common functionality, while framework-specific builders handle the unique requirements of each target engine.

**Build System Flow**

```mermaid
graph TD
    CLI["dbr CLI Tool"] --> Parser["Argument Parser"]
    Parser --> Config["Build Configuration"]
    Config --> Factory["Builder Factory"]
    
    Factory --> EgretBuilder["BuildEgret"]
    Factory --> PixiBuilder["BuildPixi"] 
    Factory --> PhaserBuilder["BuildPhaser"]
    Factory --> HiloBuilder["BuildHilo"]
    
    EgretBuilder --> Base["BuildBase"]
    PixiBuilder --> Base
    PhaserBuilder --> Base
    HiloBuilder --> Base
    
    Base --> Steps["Build Steps"]
    Steps --> ClearCache["clearCache()"]
    Steps --> CopySrc["copy source files"]
    Steps --> Download["download framework libs"]
    Steps --> CopyDecl["copy .d.ts files"]
    Steps --> Compile["TypeScript compilation"]
    
    Compile --> TSC["tsc compiler"]
    TSC --> Output["dragonBones.js"]
```

Sources: [builds/cli.js:1-60](), [builds/index.js:1-16](), [builds/build_base.js:24-43]()

## Core Build Classes

The build system is organized around inheritance-based architecture with `BuildBase` providing shared functionality and framework-specific classes implementing custom logic.

**Build Class Hierarchy**

```mermaid
graph TD
    BuildBase["BuildBase"] --> BuildEgret["BuildEgret"]
    BuildBase --> BuildPixi["BuildPixi"]
    BuildBase --> BuildPhaser["BuildPhaser"]
    BuildBase --> BuildHilo["BuildHilo"]
    
    BuildBase --> Methods["Core Methods"]
    Methods --> clearCache["clearCache()"]
    Methods --> download["download()"]
    Methods --> compile["compile()"]
    Methods --> build["build()"]
    Methods --> rewriteOutFile["rewriteOutFile()"]
    
    BuildEgret --> EgretMethods["Framework-Specific"]
    EgretMethods --> checkVersion["checkVersion"]
    EgretMethods --> copySrcPath["copySrcPath"] 
    EgretMethods --> downloadUrl["downloadUrl"]
    EgretMethods --> copyDeclear["copyDeclear()"]
    
    BuildPixi --> EgretMethods
    BuildPhaser --> EgretMethods
    BuildHilo --> EgretMethods
```

Sources: [builds/build_base.js:24-182](), [builds/build_egret.js:14-62](), [builds/build_pixi.js:14-63]()

### BuildBase Class

The `BuildBase` class provides the foundation for all framework builders, handling common operations like cache management, TypeScript compilation, and build orchestration.

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `constructor(config)` | Initialize build configuration | [builds/build_base.js:33-43]() |
| `clearCache(callback)` | Clean build cache directory | [builds/build_base.js:49-60]() |
| `download(callback)` | Download framework dependencies | [builds/build_base.js:83-90]() |
| `compile(callback)` | Run TypeScript compilation | [builds/build_base.js:96-105]() |
| `rewriteOutFile()` | Update tsconfig.json output path | [builds/build_base.js:67-77]() |
| `build(callback)` | Execute complete build pipeline | [builds/build_base.js:112-144]() |

The build process uses the `async.auto` pattern to manage dependencies between build steps, ensuring proper execution order.

Sources: [builds/build_base.js:112-143]()

### Framework-Specific Builders

Each framework builder extends `BuildBase` and implements framework-specific logic:

| Builder | Supported Versions | Source Path Pattern | Download Source |
|---------|-------------------|---------------------|-----------------|
| `BuildEgret` | 4.0.0 - 4.x | `../Egret/{major}.x/` | GitHub egret-core releases |
| `BuildPixi` | 4.0.0 - 4.x | `../Pixi/{major}.x/` | GitHub pixi-typescript |
| `BuildPhaser` | 2.0.0 - 2.x | `../Phaser/{major}.x/` | npm phaser/phaser-ce |
| `BuildHilo` | 1.0.0 - 1.x | `../Hilo/{major}.x/` | GitHub Hilo releases |

Each builder implements version validation using `semver.satisfies()` to ensure compatibility.

Sources: [builds/build_egret.js:24-26](), [builds/build_pixi.js:24-26](), [builds/build_phaser.js:24-26](), [builds/build_hilo.js:24-26]()

## CLI Tool Interface

The `dbr` command-line tool provides the primary interface for generating framework-specific builds.

### Command Syntax

```bash
dbr <framework>@<version> [options]
```

### Supported Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `<framework>@<version>` | Target framework and version | `egret@4.1.0` |
| `-o <path>` | Output directory | `-o ./dist` |
| `-r <registry>` | npm registry type | `-r taobao` |

### Framework Identifiers

| CLI Name | Builder Class | Target Framework |
|----------|---------------|------------------|
| `egret` | `BuildEgret` | Egret Engine |
| `pixijs` | `BuildPixi` | PixiJS |
| `phaser` | `BuildPhaser` | Phaser 2.x |
| `phaser-ce` | `BuildPhaser` | Phaser Community Edition |
| `hilo` | `BuildHilo` | Hilo Game Engine |

The CLI uses `minimist` for argument parsing and `semver` for version validation.

Sources: [builds/cli.js:8-32](), [builds/cli.js:34-60]()

## Compilation Process

The build system uses TypeScript compilation to generate framework-specific JavaScript bundles.

**Compilation Pipeline**

```mermaid
graph LR
    Sources["Source Files"] --> Cache["Cache Directory"]
    Cache --> Merge["Merge with Framework"]
    Merge --> TSConfig["tsconfig.json"]
    TSConfig --> TSC["TypeScript Compiler"]
    TSC --> Bundle["dragonBones.js"]
    
    subgraph "Cache Operations"
        Copy["Copy DragonBones src"]
        Download["Download framework libs"]
        Extract["Extract .d.ts files"]
    end
    
    Sources --> Copy
    Copy --> Cache
    Download --> Extract
    Extract --> Cache
```

### TypeScript Configuration

The build system dynamically modifies `tsconfig.json` to set the output file path:

```typescript
// BuildBase.rewriteOutFile() modifies:
{
  "compilerOptions": {
    "outFile": "/path/to/output/dragonBones.js"
  }
}
```

The compiler is invoked using the resolved TypeScript binary path from `node_modules`.

Sources: [builds/build_base.js:67-77](), [builds/build_base.js:96-105](), [builds/build_base.js:15]()

## Build Cache Management

The build system maintains a `.cache` directory for temporary files during compilation.

### Cache Structure

```
.cache/
├── source/           # Merged source files
│   ├── libs/        # Framework .d.ts files
│   └── tsconfig.json
└── <framework-files>/ # Downloaded framework sources
```

The cache is cleared before each build to ensure clean compilation state.

Sources: [builds/build_base.js:16](), [builds/build_base.js:39](), [builds/build_base.js:49-60]()

## Package Configuration

The build tools are distributed as an npm package with both programmatic and CLI interfaces.

### Package Structure

| File | Purpose |
|------|---------|
| `package.json` | npm package metadata and dependencies |
| `builds/index.js` | Programmatic API entry point |
| `builds/cli.js` | CLI executable |

### Dependencies

The build system requires several key dependencies:

| Package | Purpose | Version |
|---------|---------|---------|
| `typescript` | TypeScript compiler | ^2.4.2 |
| `uglify-js` | JavaScript minification | ^3.0.26 |
| `async` | Async flow control | ^2.6.0 |
| `semver` | Version validation | ^5.4.1 |
| `copy` | File copying operations | ^0.3.1 |
| `del` | File deletion | ^3.0.0 |
| `download` | HTTP download utility | ^6.2.5 |

Sources: [package.json:26-37](), [package.json:22-25]()

### Distribution Exclusions

The `.npmignore` file excludes demo directories and build artifacts from the published package:

- Framework demo directories (`*/Demos/`)
- Node modules (`*/node_modules/`)
- Build outputs (`*/out/`)

Sources: [.npmignore:1-21]()

---

