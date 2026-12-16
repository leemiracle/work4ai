<!-- source: DeepWiki mcp.deepwiki.com · repo relative/synchrony · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [.vscode/launch.json](.vscode/launch.json)
- [package.json](package.json)
- [scripts/build.js](scripts/build.js)
- [typedoc.json](typedoc.json)

</details>



This guide provides information for developers who want to contribute to or modify the synchrony deobfuscator codebase. It covers the build system, project organization, development workflow, and dependency management.

For information about using synchrony as an end-user, see [Getting Started](#2). For information about the internal architecture and how transformers work, see [Core Architecture](#3) and [Transformer System](#4).

---

## Overview

Synchrony uses a modern TypeScript development workflow with the following key components:

- **TypeScript** source code compiled to CommonJS JavaScript
- **esbuild** for fast bundling and minification
- **tsc** for generating type declaration files
- **pnpm** for package management
- **VS Code** launch configurations for debugging

The codebase is structured to separate source code, build artifacts, and development utilities into distinct directories.

**Sources:** [package.json:1-51](), [scripts/build.js:1-97]()

---

## Build System

### Build Script Architecture

The build process is orchestrated by a custom Node.js script that coordinates esbuild and the TypeScript compiler.

```mermaid
graph TD
    Start["npm run build / npm run watch"]
    BuildScript["scripts/build.js"]
    
    subgraph "Environment Setup"
        ParseArgs["Parse CLI arguments<br/>--watch flag"]
        CheckEnv["Check NODE_ENV<br/>production vs development"]
        SetMode["Set production mode<br/>sourcemap & minify flags"]
    end
    
    subgraph "esbuild Phase"
        ESBuildConfig["esbuild.build()<br/>Entry: src/index.ts<br/>Output: dist/index.js"]
        Bundle["Bundle TypeScript code<br/>External: node_modules"]
        Sourcemap["Generate sourcemaps<br/>development only"]
        Minify["Minify output<br/>production only"]
    end
    
    subgraph "Post-Build Phase"
        CopyCLI["copyFileSync()<br/>src/cli.js → dist/cli.js"]
        EmitTypes["emitTypes()<br/>Call tsc programmatically"]
        TSC["typescript/lib/tsc<br/>--emitDeclarationOnly<br/>--declaration"]
        TypeDefs["Generate dist/**/*.d.ts"]
    end
    
    Start --> BuildScript
    BuildScript --> ParseArgs
    ParseArgs --> CheckEnv
    CheckEnv --> SetMode
    SetMode --> ESBuildConfig
    
    ESBuildConfig --> Bundle
    Bundle --> Sourcemap
    Bundle --> Minify
    
    Sourcemap --> CopyCLI
    Minify --> CopyCLI
    
    CopyCLI --> EmitTypes
    EmitTypes --> TSC
    TSC --> TypeDefs
    
    WatchMode{"Watch mode?"}
    Bundle --> WatchMode
    WatchMode -->|"Yes"| WatchRebuild["onRebuild callback<br/>runs postBuild()"]
    WatchRebuild --> CopyCLI
```

**Build Script Structure**

The build script performs the following operations in sequence:

| Phase | Tool | Purpose | Configuration |
|-------|------|---------|---------------|
| Bundling | esbuild | Transpile TypeScript, bundle code | [scripts/build.js:61-92]() |
| CLI Copy | Node.js fs | Copy CLI entry point | [scripts/build.js:47]() |
| Type Emission | tsc | Generate `.d.ts` files | [scripts/build.js:23-43]() |

**Sources:** [scripts/build.js:1-97](), [package.json:9-13]()

### Build Configuration Details

#### esbuild Configuration

The esbuild configuration is defined in [scripts/build.js:62-92]():

- **Entry Point:** `src/index.ts`
- **Output Directory:** `dist/`
- **Format:** CommonJS (`cjs`)
- **Platform:** Node.js
- **Bundle:** `true` (all dependencies bundled except externals)
- **External:** All dependencies from [package.json:42-50]() are marked external
- **Sourcemap:** Generated in development mode only
- **Minify:** Enabled in production mode only

#### TypeScript Compiler Configuration

The TypeScript compiler is invoked programmatically in [scripts/build.js:36]() with the following flags:

- `--emitDeclarationOnly`: Only generate `.d.ts` files, no JavaScript
- `--declaration`: Enable declaration file generation

The base TypeScript configuration is defined in `tsconfig.json` (referenced but not shown in provided files).

**Sources:** [scripts/build.js:61-92](), [scripts/build.js:23-43]()

### Build Modes

The build script supports two operational modes:

#### Development Mode

Triggered by default or when `NODE_ENV != 'production'`:

- Sourcemaps generated: `true`
- Minification: `false`
- Faster rebuild times

#### Production Mode

Triggered by `NODE_ENV=production` or absence of `--watch` flag:

- Sourcemaps generated: `false`
- Minification: `true`
- Optimized for distribution

**Sources:** [scripts/build.js:14](), [scripts/build.js:21](), [scripts/build.js:78-79]()

### Watch Mode

Watch mode enables continuous rebuilding during development. Activate with:

```bash
npm run watch
```

Or directly:

```bash
node scripts/build.js --watch
```

When enabled, the `onRebuild` callback in [scripts/build.js:67-72]() reruns the post-build phase after each successful compilation.

**Sources:** [scripts/build.js:17](), [scripts/build.js:65-74](), [package.json:11]()

### Build Scripts Reference

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node scripts/build.js` | One-time production build |
| `watch` | `node scripts/build.js --watch` | Continuous development build |
| `clean` | `rimraf dist/` | Remove all build artifacts |
| `docs` | `typedoc --options ./typedoc.json` | Generate API documentation |

**Sources:** [package.json:9-13]()

---

## Project Structure

### Directory Layout

```mermaid
graph TB
    Root["synchrony/<br/>(repository root)"]
    
    subgraph "Source Code"
        Src["src/<br/>TypeScript source files"]
        SrcIndex["src/index.ts<br/>Main export entry point"]
        SrcCLI["src/cli.js<br/>CLI entry point"]
        SrcTransformers["src/transformers/<br/>Transformer implementations"]
        SrcUtils["src/utils/<br/>Utility modules"]
    end
    
    subgraph "Build Output"
        Dist["dist/<br/>Compiled artifacts"]
        DistIndex["dist/index.js<br/>Bundled main module"]
        DistCLI["dist/cli.js<br/>Copied CLI script"]
        DistTypes["dist/**/*.d.ts<br/>Type declarations"]
        DistMaps["dist/**/*.js.map<br/>Source maps (dev only)"]
    end
    
    subgraph "Build Infrastructure"
        Scripts["scripts/<br/>Build tooling"]
        BuildScript["scripts/build.js<br/>Build orchestrator"]
    end
    
    subgraph "Configuration"
        PackageJSON["package.json<br/>Package metadata"]
        TSConfig["tsconfig.json<br/>TypeScript config"]
        TypeDocJSON["typedoc.json<br/>API docs config"]
        NPMIgnore[".npmignore<br/>Distribution filter"]
    end
    
    subgraph "Development"
        VSCode[".vscode/<br/>Editor config"]
        Launch[".vscode/launch.json<br/>Debug config"]
        Scratch["scratch/<br/>Test files (not published)"]
    end
    
    subgraph "Documentation"
        Docs["docs/<br/>Generated API documentation"]
        README["README.md<br/>User documentation"]
    end
    
    Root --> Src
    Root --> Dist
    Root --> Scripts
    Root --> PackageJSON
    Root --> VSCode
    Root --> Docs
    
    Src --> SrcIndex
    Src --> SrcCLI
    Src --> SrcTransformers
    Src --> SrcUtils
    
    Dist --> DistIndex
    Dist --> DistCLI
    Dist --> DistTypes
    Dist --> DistMaps
    
    Scripts --> BuildScript
    
    VSCode --> Launch
```

### Module Organization

The source code is organized into several key modules:

| Directory/File | Purpose | Key Exports |
|----------------|---------|-------------|
| `src/index.ts` | Main package entry point | `Deobfuscator` class, `Context` interface |
| `src/cli.js` | Command-line interface | CLI argument parsing and execution |
| `src/transformers/` | Transformation implementations | `StringDecoder`, `ControlFlow`, `Simplify`, etc. |
| `src/utils/` | Shared utilities | `walk`, type guards, helper functions |

**Sources:** [scripts/build.js:7-9](), [package.json:5]()

### Distribution Package Contents

The npm package includes only the following files (as filtered by [.npmignore:1-11]()):

**Included:**
- `dist/` directory (all compiled artifacts)
- `package.json` (package metadata)
- `README.md` (documentation)
- `LICENSE` (GPL-3.0-only)

**Excluded:**
- `src/` (TypeScript source)
- `scripts/` (build tooling)
- `scratch/` (test files)
- `docs/` (generated API docs)
- `.vscode/` (editor config)
- Configuration files (`.gitignore`, `.prettierrc`, `tsconfig.json`)

**Sources:** [.npmignore:1-11]()

### Package Metadata

The package is identified by the following metadata in [package.json:1-27]():

- **Package Name:** `deobfuscator`
- **Main Entry Point:** `dist/index.js`
- **CLI Binary:** `synchrony` → `dist/cli.js`
- **Repository:** `git+ssh://git@github.com/relative/synchrony.git`
- **License:** GPL-3.0-only

**Sources:** [package.json:1-27]()

---

## Debugging and Development Setup

### VS Code Launch Configuration

A preconfigured debugging setup is available for VS Code in [.vscode/launch.json:1-18]().

```mermaid
graph LR
    VSCode["VS Code Debugger"]
    LaunchJSON[".vscode/launch.json<br/>Debug configuration"]
    
    subgraph "Debug Configuration"
        ConfigName["Launch Program"]
        NodeType["type: node"]
        Program["program: dist/cli.js"]
        Args["args: ['scratch/sample.js']"]
        Console["console: externalTerminal"]
        OutFiles["outFiles: dist/**/*.js"]
    end
    
    subgraph "Debug Target"
        DistCLI["dist/cli.js<br/>Compiled CLI"]
        SampleFile["scratch/sample.js<br/>Test input file"]
    end
    
    VSCode --> LaunchJSON
    LaunchJSON --> ConfigName
    ConfigName --> NodeType
    NodeType --> Program
    Program --> Args
    Args --> Console
    Console --> OutFiles
    
    Program --> DistCLI
    Args --> SampleFile
```

**Configuration Details:**

| Property | Value | Purpose |
|----------|-------|---------|
| `type` | `"node"` | Node.js debugging |
| `request` | `"launch"` | Launch a new process |
| `name` | `"Launch Program"` | Configuration display name |
| `program` | `"${workspaceFolder}\\dist\\cli.js"` | Path to CLI entry point |
| `args` | `["scratch/sample.js"]` | Default test file argument |
| `console` | `"externalTerminal"` | Output to external console |
| `outFiles` | `["${workspaceFolder}/dist/**/*.js"]` | Source map locations |

**Sources:** [.vscode/launch.json:1-18]()

### Development Workflow

The typical development workflow involves:

1. **Initial Setup:**
   ```bash
   pnpm install
   pnpm run build
   ```

2. **Development with Watch Mode:**
   ```bash
   pnpm run watch
   ```
   This automatically rebuilds on file changes.

3. **Debugging:**
   - Place test files in `scratch/` directory
   - Update `args` in [.vscode/launch.json:13]() if needed
   - Press F5 in VS Code to launch debugger
   - Breakpoints in TypeScript source files will work via sourcemaps

4. **Testing Changes:**
   ```bash
   node dist/cli.js path/to/obfuscated.js
   ```

**Sources:** [.vscode/launch.json:13-15](), [package.json:10-11]()

### Debugging Tips

- **Sourcemaps:** Ensure development mode is active (`NODE_ENV != 'production'`) for sourcemap generation
- **External Terminal:** The launch config uses an external terminal to avoid interfering with VS Code's integrated terminal
- **Test Files:** Place test files in `scratch/` directory, which is excluded from git and npm via [.npmignore:2]()
- **Skip Node Internals:** The config skips Node.js internal modules via `skipFiles: ["<node_internals>/**"]` in [.vscode/launch.json:11]()

**Sources:** [.vscode/launch.json:11-15](), [.npmignore:2]()

---

## Dependencies

### Dependency Architecture

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        Acorn["acorn@8.7.0<br/>JavaScript parser<br/>Standard mode"]
        AcornLoose["acorn-loose@8.3.0<br/>Fault-tolerant parser<br/>Malformed code handling"]
        AcornWalk["acorn-walk@8.2.0<br/>AST traversal base"]
        ESLintScope["eslint-scope@7.1.1<br/>Scope analysis<br/>Variable binding"]
        Escodegen["@javascript-obfuscator/escodegen@2.3.0<br/>Code generator<br/>AST to JavaScript"]
        Yargs["yargs@17.3.1<br/>CLI argument parser"]
        MersenneTwister["mersenne-twister@1.1.0<br/>PRNG for rename"]
    end
    
    subgraph "Development Dependencies"
        TypeScript["typescript@4.5.5<br/>Type system & compiler"]
        ESBuild["esbuild@0.14.21<br/>Bundler & minifier"]
        TypesNode["@types/node@17.0.17<br/>Node.js type definitions"]
        TypesESCodegen["@types/escodegen@0.0.7<br/>Escodegen types"]
        TypesESLintScope["@types/eslint-scope@3.7.4<br/>ESLint scope types"]
        TypesEstree["@types/estree@0.0.51<br/>ESTree AST types"]
        TypesMT["@types/mersenne-twister@1.1.2<br/>Mersenne twister types"]
        TypesYargs["@types/yargs@17.0.8<br/>Yargs types"]
        Rimraf["rimraf@3.0.2<br/>Cross-platform rm -rf"]
        TypeDoc["typedoc@0.22.11<br/>API documentation generator"]
        JSObf["javascript-obfuscator@4.0.0<br/>Testing only"]
    end
    
    subgraph "Synchrony Deobfuscator"
        CoreEngine["Core Deobfuscation Engine"]
        CLI["CLI Interface"]
        Transformers["Transformer Pipeline"]
    end
    
    CoreEngine --> Acorn
    CoreEngine --> AcornLoose
    CoreEngine --> ESLintScope
    CoreEngine --> Escodegen
    CoreEngine --> AcornWalk
    
    Transformers --> AcornWalk
    Transformers --> MersenneTwister
    
    CLI --> Yargs
    
    TypeScript -.->|"compiles"| CoreEngine
    TypeScript -.->|"compiles"| CLI
    TypeScript -.->|"compiles"| Transformers
    ESBuild -.->|"bundles"| CoreEngine
```

### Runtime Dependencies

These dependencies are required for synchrony to execute and are listed in [package.json:42-50]():

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `acorn` | 8.7.0 | Standard JavaScript parsing | Deobfuscator class (strict mode) |
| `acorn-loose` | 8.3.0 | Fault-tolerant JavaScript parsing | Deobfuscator class (loose mode) |
| `acorn-walk` | 8.2.0 | Base AST traversal utilities | Walk utility, all transformers |
| `eslint-scope` | 7.1.1 | Scope analysis and variable binding | Context, all transformers |
| `@javascript-obfuscator/escodegen` | 2.3.0 | JavaScript code generation from AST | Deobfuscator class (output phase) |
| `yargs` | 17.3.1 | CLI argument parsing | `src/cli.js` |
| `mersenne-twister` | 1.1.0 | Deterministic PRNG | Rename transformer |

**Key Dependency Rationale:**

- **acorn vs acorn-loose:** Standard `acorn` is used when possible for strict parsing. `acorn-loose` is used when `loose: true` option is enabled to handle malformed code that may result from obfuscation.
  
- **@javascript-obfuscator/escodegen:** This fork of `escodegen` is used instead of the original to maintain compatibility with the AST structures produced by the obfuscation process.

- **eslint-scope:** Provides scope manager functionality critical for understanding variable bindings, which is essential for safe transformations like `LiteralMap` and `Rename`.

**Sources:** [package.json:42-50]()

### Development Dependencies

These dependencies are used during development and build time, listed in [package.json:28-40]():

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `typescript` | 4.5.5 | TypeScript compiler and type system | Build script, development |
| `esbuild` | 0.14.21 | Fast bundler and minifier | Build script |
| `@types/node` | 17.0.17 | Node.js API type definitions | All TypeScript files |
| `@types/escodegen` | 0.0.7 | Type definitions for escodegen | Code generation utilities |
| `@types/eslint-scope` | 3.7.4 | Type definitions for eslint-scope | Context, scope utilities |
| `@types/estree` | 0.0.51 | ESTree AST type definitions | All AST manipulation code |
| `@types/mersenne-twister` | 1.1.2 | Type definitions for PRNG | Rename transformer |
| `@types/yargs` | 17.0.8 | Type definitions for yargs | CLI code |
| `rimraf` | 3.0.2 | Cross-platform directory removal | Clean script |
| `typedoc` | 0.22.11 | API documentation generator | Docs script |
| `javascript-obfuscator` | 4.0.0 | Obfuscation tool (testing only) | Test file generation |

**Sources:** [package.json:28-40]()

### Dependency Management

The project uses **pnpm** as the package manager, as evidenced by:

- `pnpm-lock.yaml` file exists in repository
- Lock file tracks exact dependency versions
- pnpm provides efficient disk space usage via content-addressable storage

**Installing Dependencies:**

```bash
pnpm install
```

**Updating Dependencies:**

```bash
pnpm update
```

**Sources:** [package.json:1-51]()

### External Dependencies in Build

The build script marks all runtime dependencies as external in [scripts/build.js:88](). This prevents bundling them into `dist/index.js`, allowing:

1. **Smaller bundle size:** Node modules are not duplicated
2. **Proper dependency resolution:** Users install exact versions from `package.json`
3. **Easier debugging:** Dependency code remains in `node_modules/`

The external list is dynamically generated from `package.json` dependencies:

```javascript
external: Object.keys(require('../package.json').dependencies)
```

**Sources:** [scripts/build.js:88]()

### TypeDoc Configuration

API documentation is generated using TypeDoc with configuration in [typedoc.json:1-8]():

| Option | Value | Purpose |
|--------|-------|---------|
| `entryPoints` | `["src/index.ts"]` | Main entry point for documentation |
| `out` | `"docs"` | Output directory |
| `excludePrivate` | `true` | Hide private members |
| `excludeProtected` | `true` | Hide protected members |
| `excludeInternal` | `true` | Hide `@internal` tagged items |
| `excludeExternals` | `true` | Hide external dependencies |

Generate documentation with:

```bash
pnpm run docs
```

**Sources:** [typedoc.json:1-8](), [package.json:13]()

---

## Summary

This development guide covers the essential information for contributors to the synchrony project:

- **Build System:** Uses esbuild for bundling and tsc for type declarations, with watch mode support
- **Project Structure:** Clear separation between source (`src/`), build output (`dist/`), and tooling (`scripts/`)
- **Debugging:** VS Code launch configuration for interactive debugging with sourcemaps
- **Dependencies:** Seven runtime dependencies (acorn ecosystem, eslint-scope, escodegen) and eleven development dependencies

For information on how to use these components to implement new transformers or modify existing ones, see [Transformer Base Class](#4.1) and [Transformer System](#4).

**Sources:** [package.json:1-51](), [scripts/build.js:1-97](), [.vscode/launch.json:1-18](), [.npmignore:1-11](), [typedoc.json:1-8]()

---

