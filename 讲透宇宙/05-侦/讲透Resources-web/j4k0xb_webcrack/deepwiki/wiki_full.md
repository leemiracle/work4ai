# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/docs/src/guide/introduction.md](apps/docs/src/guide/introduction.md)
- [apps/playground/vite.config.ts](apps/playground/vite.config.ts)
- [package.json](package.json)
- [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts](packages/webcrack/src/deobfuscate/inline-decoded-strings.ts)
- [packages/webcrack/src/unpack/path.ts](packages/webcrack/src/unpack/path.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



webcrack is a JavaScript deobfuscation and reverse engineering tool designed to restore obfuscated, minified, and bundled JavaScript code to a more readable form. The primary goal is to reverse transformations applied by obfuscators (specifically [obfuscator.io](https://github.com/javascript-obfuscator/javascript-obfuscator)) and bundlers (webpack, browserify) to reconstruct code that resembles the original source as closely as possible.

This document provides a high-level overview of the webcrack system architecture, its core capabilities, and how the various components interact.

## Purpose and Scope

webcrack addresses the challenge of analyzing obfuscated JavaScript by:

- **Deobfuscating** code patterns from obfuscator.io, including string array rotation, shuffle, and index shifting [apps/docs/src/guide/introduction.md:3-6]().
- **Unminifying** compressed code using multiple transforms to restore structure and readability [README.md:12-15]().
- **Transpiling** back to modern syntax (e.g., converting `React.createElement` to JSX or restoring nullish coalescing) [README.md:12-15]().
- **Unpacking** bundled modules from webpack and browserify into individual files [README.md:12-15]().

The tool is implemented as a TypeScript library with three primary interfaces: a command-line tool, a programmatic Node.js API, and a browser-based web playground [README.md:35-71]().

Sources: [README.md:12-15](), [apps/docs/src/guide/introduction.md:3-6]()

## Key Capabilities

### Functional Mapping

The following diagram maps the high-level capabilities to the core engine components and the final output types.

**Code Entity Mapping: Capabilities to Engine**
```mermaid
graph TB
    subgraph "Input Space"
        JS["JavaScript Source"]
    end
    
    subgraph "Code Entity Space (webcrack core)"
        PARSE["@babel/parser"]
        DEOB["deobfuscate()"]
        UNMIN["unminify()"]
        TRANS["transpile()"]
        UNPACK["unpack()"]
    end
    
    subgraph "Natural Language Space (Capabilities)"
        C1["Deobfuscation<br/>(String arrays, control flow)"]
        C2["Unminification<br/>(Restoring readability)"]
        C3["Transpilation<br/>(JSX, modern syntax)"]
        C4["Unpacking<br/>(Extracting modules)"]
    end
    
    JS --> PARSE
    PARSE --> DEOB
    PARSE --> UNMIN
    PARSE --> TRANS
    PARSE --> UNPACK
    
    DEOB --- C1
    UNMIN --- C2
    TRANS --- C3
    UNPACK --- C4
    
    C1 --> OUT1["Readable JS"]
    C2 --> OUT1
    C3 --> OUT1
    C4 --> OUT2["File Tree / ZIP"]
```

Sources: [README.md:12-15](), [apps/docs/src/guide/introduction.md:3-6]()

## Monorepo Organization

The project is structured as a pnpm monorepo using Turborepo for build orchestration. It separates the core logic from the user-facing applications and shared configurations [package.json:1-25]().

**System Architecture: Monorepo Structure**
```mermaid
graph TB
    subgraph "packages/ (Core & Config)"
        WEBCRACK["webcrack<br/>(Core Library)"]
        ESLINT["@webcrack/eslint-config"]
        TSCONFIG["@webcrack/typescript-config"]
    end
    
    subgraph "apps/ (Interfaces)"
        PLAYGROUND["playground<br/>(Web UI)"]
        DOCS["docs<br/>(VitePress Site)"]
        WEB["web<br/>(Meta-package)"]
    end
    
    subgraph "Tooling"
        TURBO["Turborepo"]
        PNPM["pnpm workspaces"]
    end
    
    PLAYGROUND -->|depends on| WEBCRACK
    WEB -->|aggregates| PLAYGROUND
    WEB -->|aggregates| DOCS
    
    WEBCRACK -.->|uses| ESLINT
    WEBCRACK -.->|uses| TSCONFIG
    
    TURBO -->|scripts| PNPM
```

Sources: [package.json:1-25](), [pnpm-lock.yaml:12-145]()

## Core Architecture and Data Flow

The `webcrack` package implements a sequential processing pipeline. Code enters as a string and is transformed into an Abstract Syntax Tree (AST) before being processed by various transform categories, such as decoder evaluation via `inline-decoded-strings.ts` [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts:1-34]().

**Data Flow: Processing Pipeline**
```mermaid
graph LR
    INPUT["Code String"]
    PARSE["@babel/parser"]
    
    subgraph "Pipeline Stages"
        PREP["Prepare<br/>(Normalization)"]
        DEOB["Deobfuscate<br/>(isolated-vm)"]
        UNMIN["Unminify"]
        TRANS["Transpile"]
        POST["Post-process<br/>(JSX, Mangle)"]
    end
    
    UNPACK["Unpack<br/>(Webpack/Browserify)"]
    GEN["@babel/generator"]
    OUTPUT["WebcrackResult"]
    
    INPUT --> PARSE
    PARSE --> PREP
    PREP --> DEOB
    DEOB --> UNMIN
    UNMIN --> TRANS
    TRANS --> POST
    POST --> UNPACK
    UNPACK --> GEN
    GEN --> OUTPUT
```

Sources: [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts:1-34]()

## Usage Interfaces

webcrack provides three primary ways to interact with the engine:

| Interface | Description | Entry Point |
| :--- | :--- | :--- |
| **CLI** | Command-line tool for local file processing and directory output. | [README.md:35-48]() |
| **Programmatic API** | Exported `webcrack` function for integration into Node.js projects. | [README.md:51-70]() |
| **Web Playground** | Browser-based interactive editor with bundle export (ZIP) support. | [apps/playground/vite.config.ts:1-56]() |

Sources: [README.md:35-70](), [apps/playground/vite.config.ts:1-56]()

## Key Technologies

- **AST Manipulation**: Built on the Babel ecosystem, using `@babel/parser`, `@babel/traverse`, `@babel/types`, and `@babel/generator` [pnpm-lock.yaml:146-165]().
- **Pattern Matching**: Uses `@codemod/matchers` for declarative identification of obfuscation patterns [pnpm-lock.yaml:166-168]().
- **Sandboxing**: 
    - **Node.js**: Uses `isolated-vm` for safe execution of string decoders [pnpm-lock.yaml:206-213]().
    - **Browser**: Uses `sandybox` for safe execution in the playground [pnpm-lock.yaml:70-72]().
- **State Management**: The playground uses `idb` (IndexedDB) for workspace persistence [pnpm-lock.yaml:64-66]().

Sources: [pnpm-lock.yaml:64-213]()

## Project Requirements

- **Node.js**: Versions 22 or 24 are required for compatibility with native modules like `isolated-vm` [README.md:26-28]().

Sources: [README.md:26-28]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/webcrack/src/ast-utils/transform.ts](packages/webcrack/src/ast-utils/transform.ts)
- [packages/webcrack/src/index.ts](packages/webcrack/src/index.ts)
- [packages/webcrack/test/transforms.test.ts](packages/webcrack/test/transforms.test.ts)
- [packages/webcrack/tsconfig.json](packages/webcrack/tsconfig.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides a comprehensive view of webcrack's system architecture, explaining how the major components are organized and interact. For detailed information about specific functional capabilities (deobfuscation, unminification, etc.), see [Core Functionality](#3). For usage patterns via CLI, API, or playground, see [User Interfaces](#4).

## Monorepo Organization

Webcrack is organized as a monorepo using pnpm workspaces and Turborepo for build orchestration. The repository contains core library packages, application packages, and shared configuration packages.

```mermaid
graph TB
    ROOT["webcrack<br/>(monorepo root)"]
    
    subgraph "Core Package"
        WEBCRACK["packages/webcrack<br/>Main deobfuscation library"]
    end
    
    subgraph "Applications"
        PLAYGROUND["apps/playground<br/>Web UI with Monaco editor"]
        DOCS["apps/docs<br/>VitePress documentation site"]
        WEB["apps/web<br/>Aggregated deployment"]
    end
    
    subgraph "Shared Configuration"
        ESLINT["packages/config-eslint<br/>ESLint rules"]
        TSCONFIG["packages/config-typescript<br/>TypeScript settings"]
    end
    
    ROOT --> WEBCRACK
    ROOT --> PLAYGROUND
    ROOT --> DOCS
    ROOT --> WEB
    ROOT --> ESLINT
    ROOT --> TSCONFIG
    
    PLAYGROUND -->|"depends on"| WEBCRACK
    WEB -->|"aggregates"| PLAYGROUND
    WEB -->|"aggregates"| DOCS
    
    WEBCRACK -.->|"uses"| ESLINT
    WEBCRACK -.->|"uses"| TSCONFIG
    PLAYGROUND -.->|"uses"| ESLINT
    PLAYGROUND -.->|"uses"| TSCONFIG
```

**Workspace Dependencies**

The pnpm workspace is configured to allow package interdependencies using the `workspace:*` protocol. The playground application depends on the webcrack package, while the web application aggregates both playground and docs into a unified deployment.

Sources: [package.json:1-26](), [pnpm-lock.yaml:12-146]()

For details, see [Monorepo Structure](#2.1).

## Core Processing Pipeline

The core processing pipeline consists of sequential stages that transform the Abstract Syntax Tree (AST). The pipeline is orchestrated in the main `webcrack` function.

```mermaid
graph LR
    INPUT["Input Code<br/>(string)"]
    
    PARSE["parse()<br/>@babel/parser"]
    PREPARE["prepare stage<br/>applyTransforms()"]
    DEOB["deobfuscate stage<br/>applyTransformAsync()"]
    UNMIN["unminify stage<br/>applyTransforms()"]
    POST["post-process stage<br/>jsx/mangle"]
    UNPACK["unpackAST()<br/>extract modules"]
    GEN["generate()<br/>AST to code"]
    
    OUTPUT["WebcrackResult"]
    
    INPUT --> PARSE
    PARSE --> PREPARE
    PREPARE --> DEOB
    DEOB --> UNMIN
    UNMIN --> POST
    POST --> UNPACK
    UNPACK --> GEN
    GEN --> OUTPUT
    
    subgraph "Plugin Hooks"
        PLUGIN1["afterParse"]
        PLUGIN2["afterPrepare"]
        PLUGIN3["afterDeobfuscate"]
        PLUGIN4["afterUnminify"]
        PLUGIN5["afterUnpack"]
    end
    
    PARSE -.-> PLUGIN1
    PREPARE -.-> PLUGIN2
    DEOB -.-> PLUGIN3
    UNMIN -.-> PLUGIN4
    UNPACK -.-> PLUGIN5
```

**Pipeline Stages**

The pipeline is implemented as an array of functions in `webcrack()` that are executed sequentially, updating a shared `ast` variable.

| Stage | Code Entity | Purpose |
|-------|-------------|---------|
| **Parse** | `parse()` | Convert source to AST using `@babel/parser` [packages/webcrack/src/index.ts:156-161]() |
| **Prepare** | `blockStatements`, `sequence`, etc. | Normalize AST structure [packages/webcrack/src/index.ts:168-176]() |
| **Deobfuscate** | `deobfuscate` | Reverse string arrays and decoders [packages/webcrack/src/index.ts:181-182]() |
| **Unminify** | `unminify`, `transpile` | Restore readability and modern syntax [packages/webcrack/src/index.ts:186-189]() |
| **Post-process** | `jsx`, `mangle` | Final cleanup and optional JSX restoration [packages/webcrack/src/index.ts:193-213]() |
| **Unpack** | `unpackAST()` | Extract modules from bundles [packages/webcrack/src/index.ts:217]() |
| **Generate** | `generate()` | Convert AST back to string [packages/webcrack/src/index.ts:214]() |

Sources: [packages/webcrack/src/index.ts:127-222]()

For details, see [Core Processing Pipeline](#2.2).

## Transform System

Webcrack uses a unified `Transform` interface to define AST modifications. Transformations are applied using orchestration utilities that manage Babel traversals.

```mermaid
graph TD
    subgraph "Transform Orchestrators"
        AT["applyTransform()"]
        ATA["applyTransformAsync()"]
        ATS["applyTransforms()"]
        MT["mergeTransforms()"]
    end

    subgraph "Transform Definition"
        T_INT["interface Transform"]
        T_NAME["name: string"]
        T_VIS["visitor?: (options) => Visitor"]
        T_RUN["run?: (ast, state, options) => void"]
    end

    AT --> T_INT
    ATA --> T_INT
    ATS --> T_INT
    MT --> T_INT
    T_INT --> T_NAME
    T_INT --> T_VIS
    T_INT --> T_RUN
```

**Key Orchestration Utilities**

- `applyTransform`: Applies a single transform and its visitor to the AST [packages/webcrack/src/ast-utils/transform.ts:23-42]().
- `applyTransforms`: Merges multiple visitors into a single traversal for efficiency [packages/webcrack/src/ast-utils/transform.ts:44-68]().
- `mergeTransforms`: Combines multiple transforms into a single `Transform` object [packages/webcrack/src/ast-utils/transform.ts:70-85]().

Sources: [packages/webcrack/src/ast-utils/transform.ts:1-106]()

For details, see [Transform System](#2.3).

## Plugin System

The experimental plugin system allows users to hook into specific stages of the processing pipeline. Plugins receive state and run custom AST transformations via hooks.

**Plugin Lifecycle**

Plugins follow execution stages defined by `Stage` types that run after specific processing phases complete.

```mermaid
graph LR
    RUN["runPlugins()"]
    STATE["PluginState<br/>(opts)"]
    PLUGIN["Plugin Hooks<br/>(afterParse, afterDeobfuscate, etc.)"]

    RUN --> STATE
    RUN --> PLUGIN
```

**Available Stages**

Users can register plugins for the following stages via the `Options` object:
- `afterParse`
- `afterPrepare`
- `afterDeobfuscate`
- `afterUnminify`
- `afterUnpack`

Sources: [packages/webcrack/src/plugin.ts:1-30](), [packages/webcrack/src/index.ts:25-29](), [packages/webcrack/src/index.ts:86-88]()

For details, see [Plugin System](#2.4).

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/src/.vitepress/theme/custom.css.d.ts](apps/docs/src/.vitepress/theme/custom.css.d.ts)
- [apps/playground/eslint.config.js](apps/playground/eslint.config.js)
- [apps/playground/src/components/Alert.tsx](apps/playground/src/components/Alert.tsx)
- [apps/playground/tsconfig.json](apps/playground/tsconfig.json)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/config-eslint/eslint.config.js](packages/config-eslint/eslint.config.js)
- [packages/config-eslint/package.json](packages/config-eslint/package.json)
- [packages/config-typescript/base.json](packages/config-typescript/base.json)
- [packages/webcrack/eslint.config.js](packages/webcrack/eslint.config.js)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope

This document describes the monorepo organization of the webcrack project, including the workspace configuration, package structure, dependency relationships, and build orchestration. It covers the physical organization of code into packages and applications, but does not detail the internal architecture of the webcrack library itself (see [Core Processing Pipeline](#2.2)) or the specifics of how to build and deploy the system (see [Build and Deployment](#5.3)).

## Package Manager and Build Orchestration

The webcrack repository uses **pnpm workspaces** for package management and **Turborepo** for build orchestration. This configuration is defined at the root level and provides efficient dependency management with workspace linking and intelligent caching of build artifacts.

```mermaid
graph TB
    subgraph "BuildInfrastructure"
        PNPM["pnpm<br/>Package Manager<br/>packageManager: pnpm@11.7.0"]
        TURBO["Turborepo<br/>Build Orchestrator<br/>turbo: ^2.9.16"]
    end
    
    subgraph "RootConfiguration"
        ROOT_PKG["package.json<br/>Workspace root<br/>private: true"]
        PNPM_WS["pnpm-workspace.yaml<br/>Workspace definitions"]
        TURBO_JSON["turbo.json<br/>Task configuration"]
    end
    
    PNPM -->|"manages deps"| ROOT_PKG
    TURBO -->|"orchestrates"| ROOT_PKG
    ROOT_PKG -->|"defines"| PNPM_WS
    ROOT_PKG -->|"configures"| TURBO_JSON
    
    PNPM_WS -->|"includes"| PACKAGES["packages/*"]
    PNPM_WS -->|"includes"| APPS["apps/*"]
```

The root [package.json:25]() specifies `pnpm@11.7.0` as the required package manager. All workspace scripts are executed through Turborepo for optimal caching and parallelization.

**Sources:** [package.json:1-26](), [pnpm-lock.yaml:1-11]()

### Root-Level Scripts

The root package defines several npm scripts that operate across all workspaces using `turbo`:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `turbo run build` | Build all packages in dependency order |
| `dev` | `turbo run dev --parallel` | Start development servers for all apps |
| `lint` | `turbo run lint` | Run ESLint across all packages |
| `lint:fix` | `turbo run lint:fix` | Auto-fix linting issues |
| `typecheck` | `turbo run typecheck` | Run TypeScript compiler checks |
| `format` | `turbo run format` | Run Prettier across all packages |
| `test` | `vitest --no-isolate` | Run tests with Vitest |

**Sources:** [package.json:5-15]()

### pnpm and Workspace Configuration

The workspace is configured to allow native builds for specific high-performance dependencies:
- **Built Dependencies**: `esbuild` and `isolated-vm` are explicitly managed.
- **Patched dependencies**: `vite-plugin-monaco-editor@1.1.0` has a custom patch applied to fix compatibility issues [pnpm-lock.yaml:7-11]().

**Sources:** [pnpm-lock.yaml:7-11](), [package.json:1-26]()

## Workspace Structure

The monorepo is organized into two primary workspace categories: packages and applications.

```mermaid
graph TB
    ROOT["webcrack/<br/>Root workspace"]
    
    subgraph "packages/"
        WEBCRACK["webcrack<br/>Core library<br/>packages/webcrack"]
        ESLINT["config-eslint<br/>Shared ESLint config<br/>packages/config-eslint"]
        TSCONFIG["config-typescript<br/>Shared TS config<br/>packages/config-typescript"]
    end
    
    subgraph "apps/"
        PLAYGROUND["playground<br/>Web UI<br/>apps/playground"]
        DOCS["docs<br/>Documentation<br/>apps/docs"]
        WEB["web<br/>Aggregated site<br/>apps/web"]
    end
    
    ROOT --> WEBCRACK
    ROOT --> ESLINT
    ROOT --> TSCONFIG
    ROOT --> PLAYGROUND
    ROOT --> DOCS
    ROOT --> WEB
    
    PLAYGROUND -->|"depends on"| WEBCRACK
    PLAYGROUND -->|"uses"| ESLINT
    PLAYGROUND -->|"uses"| TSCONFIG
    DOCS -->|"uses"| ESLINT
    DOCS -->|"uses"| TSCONFIG
    WEBCRACK -->|"uses"| ESLINT
    WEBCRACK -->|"uses"| TSCONFIG
    WEB -->|"aggregates"| PLAYGROUND
    WEB -->|"aggregates"| DOCS
```

The workspace structure in [pnpm-lock.yaml:12-209]() shows all packages as importers with their respective dependencies. Workspace packages are linked using the `workspace:*` protocol.

**Sources:** [pnpm-lock.yaml:12-209]()

## Core Package: webcrack

The `webcrack` package is the core deobfuscation library. It is published to npm and consumed by the playground application.

```mermaid
graph LR
    subgraph "webcrackPackage"
        PKG["package.json<br/>name: webcrack"]
        SRC["src/<br/>Source code"]
        DIST["dist/<br/>Build output"]
    end
    
    subgraph "Exports"
        ESM["dist/index.js<br/>ESM export"]
        CJS["dist/index.cjs<br/>CommonJS export"]
        TYPES["dist/index.d.ts<br/>TypeScript types"]
    end
    
    PKG -->|"builds to"| DIST
    SRC -->|"compiles to"| DIST
    DIST --> ESM
    DIST --> CJS
    DIST --> TYPES
```

**Sources:** [pnpm-lock.yaml:146-213]()

### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| `@babel/parser` | Parse JavaScript to AST |
| `@babel/traverse` | Navigate and modify AST |
| `@babel/generator` | Generate code from AST |
| `@babel/types` | AST node type utilities |
| `@codemod/matchers` | Declarative AST pattern matching |
| `isolated-vm` | Safe code execution for decoder functions |
| `commander` | CLI argument parsing |

**Sources:** [pnpm-lock.yaml:146-174]()

## Applications

### Playground Application

The playground at `apps/playground/` is a web-based UI for interacting with webcrack. It provides a Monaco editor interface with live deobfuscation.

```mermaid
graph TB
    subgraph "PlaygroundStructure"
        PLAY_PKG["package.json<br/>name: playground<br/>private: true"]
        PLAY_SRC["src/<br/>SolidJS components"]
    end
    
    subgraph "KeyDependencies"
        SOLID["solid-js<br/>UI framework"]
        MONACO["monaco-editor<br/>Code editor"]
        WEBCRACK_DEP["webcrack<br/>workspace:*"]
        SANDYBOX["sandybox<br/>Browser sandbox"]
        IDB["idb<br/>IndexedDB wrapper"]
    end
    
    PLAY_PKG -->|"uses"| SOLID
    PLAY_PKG -->|"uses"| MONACO
    PLAY_PKG -->|"depends on"| WEBCRACK_DEP
    PLAY_PKG -->|"uses"| SANDYBOX
    PLAY_PKG -->|"uses"| IDB
```

**Sources:** [pnpm-lock.yaml:53-119]()

#### Development Stack

- **Framework**: SolidJS (`solid-js@^1.9.12`) for reactive UI [pnpm-lock.yaml:73-75]().
- **Editor**: Monaco Editor (`monaco-editor@^0.52.2`) [pnpm-lock.yaml:67-69]().
- **Bundler**: Vite [pnpm-lock.yaml:107-109]().
- **Styling**: Tailwind CSS with DaisyUI components [pnpm-lock.yaml:80-103]().
- **Persistence**: IndexedDB via `idb` for saving workspace state [pnpm-lock.yaml:64-66]().

**Sources:** [pnpm-lock.yaml:53-119]()

### Documentation Site

The `docs` application at `apps/docs/` uses VitePress to generate project documentation. It relies on shared configurations for consistency.

**Sources:** [pnpm-lock.yaml:38-52]()

### Web Application

The `web` application at `apps/web/` acts as a meta-package that aggregates the `docs` and `playground` applications into a single deployment unit.

**Sources:** [pnpm-lock.yaml:120-128]()

## Shared Configuration Packages

### ESLint Configuration

The `@webcrack/eslint-config` package at [packages/config-eslint/package.json:1-18]() provides a unified linting setup.
- **Dependencies**: Includes `@eslint/js`, `eslint-config-prettier`, and `typescript-eslint` [pnpm-lock.yaml:130-142]().
- **Usage**: Referenced by all packages via `workspace:*` [package.json:19]().

**Sources:** [packages/config-eslint/package.json:1-18](), [pnpm-lock.yaml:130-142]()

### TypeScript Configuration

The `@webcrack/typescript-config` package contains base configuration files (e.g., `base.json`) that are extended by other packages to ensure uniform compilation settings.

**Sources:** [packages/config-typescript/base.json:1-24]()

## Dependency Graph

The following diagram shows the complete dependency relationships between all workspace packages:

```mermaid
graph TB
    subgraph "ConfigurationLayer"
        ESL["@webcrack/eslint-config<br/>packages/config-eslint"]
        TSC["@webcrack/typescript-config<br/>packages/config-typescript"]
    end
    
    subgraph "CoreLayer"
        WC["webcrack<br/>packages/webcrack<br/>Published to npm"]
    end
    
    subgraph "ApplicationLayer"
        PG["playground<br/>apps/playground<br/>Web UI"]
        DC["docs<br/>apps/docs<br/>VitePress site"]
        WB["web<br/>apps/web<br/>Aggregated deployment"]
    end
    
    WC -->|"workspace:*"| ESL
    WC -->|"workspace:*"| TSC
    
    PG -->|"workspace:*"| WC
    PG -->|"workspace:*"| ESL
    PG -->|"workspace:*"| TSC
    
    DC -->|"workspace:*"| ESL
    DC -->|"workspace:*"| TSC
    
    WB -->|"workspace:*"| PG
    WB -->|"workspace:*"| DC
```

**Sources:** [pnpm-lock.yaml:12-209]()

## Build and Task Orchestration (Turborepo)

The `turbo.json` file defines the task pipeline and caching strategy:

- **Build Pipeline**: The `build` task depends on the `build` task of upstream dependencies (`^build`) [turbo.json:10-13]().
- **Typechecking**: The `typecheck` task depends on a topological sort (`topo-typecheck`) to ensure dependencies are checked first [turbo.json:18-21]().
- **Global Dependencies**: Changes to root configurations like `.prettierrc` or `eslint.config.js` invalidate the cache for all tasks [turbo.json:3-8]().

**Sources:** [turbo.json:1-60]()

---

# Page: Core Processing Pipeline

# Core Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/webcrack/src/ast-utils/transform.ts](packages/webcrack/src/ast-utils/transform.ts)
- [packages/webcrack/src/index.ts](packages/webcrack/src/index.ts)
- [packages/webcrack/test/transforms.test.ts](packages/webcrack/test/transforms.test.ts)
- [packages/webcrack/tsconfig.json](packages/webcrack/tsconfig.json)

</details>



The Core Processing Pipeline is the sequential transformation engine of `webcrack`. It orchestrates the flow of JavaScript code from a raw string input through various Abstract Syntax Tree (AST) modifications—including deobfuscation, unminification, transpilation, and variable mangling—to a final set of deobfuscated files or a reconstructed module bundle.

## Pipeline Overview

The pipeline is implemented as a series of functional stages executed sequentially within the `webcrack` entry function [packages/webcrack/src/index.ts:127-222](). It uses Babel's parser (`parse`) and generator (`generate`) to move between code and AST representations.

### Data Flow Diagram

The following diagram illustrates how code and AST data flow through the system, identifying key functions and classes involved in the transformation pipeline.

```mermaid
flowchart TD
    subgraph "Input Handling"
        RawCode["Raw JS String"] --> Bookmarklet["Bookmarklet Decoding"]
        Bookmarklet --> Parse["parse()"]
    end

    subgraph "AST Transformation Pipeline"
        Parse --> |"ParseResult<t.File>"| Prepare["removeNodeFields() & applyTransforms()"]
        Prepare --> |"AST"| Deobfuscate["applyTransformAsync(ast, deobfuscate)"]
        Deobfuscate --> |"AST"| Unminify["applyTransforms(ast, [transpile, unminify])"]
        Unminify --> |"AST"| Mangle["applyTransform(ast, mangle)"]
        Mangle --> |"AST"| PostProcess["applyTransforms(ast, [selfDefending, debugProtection, jsx, jsxNew])"]
    end

    subgraph "Output Generation"
        PostProcess --> Generate["generate(ast)"]
        Generate --> |"outputCode"| Unpack["unpackAST(ast, mappings)"]
        Unpack --> |"Bundle"| Result["WebcrackResult"]
    end

    subgraph "Plugin System"
        Parse -.-> afterParse["runPlugins()"]
        Prepare -.-> afterPrepare["runPlugins()"]
        Deobfuscate -.-> afterDeobfuscate["runPlugins()"]
        Unminify -.-> afterUnminify["runPlugins()"]
        Unpack -.-> afterUnpack["runPlugins()"]
    end

    afterParse --> Prepare
    afterPrepare --> Deobfuscate
    afterDeobfuscate --> Unminify
    afterUnminify --> Mangle
    afterUnpack --> Result
```

Sources: [packages/webcrack/src/index.ts:154-219](), [packages/webcrack/src/ast-utils/transform.ts:7-68]()

---

## Pipeline Stages in Detail

### 1. Parse & Prepare
The pipeline begins by parsing the input string into a Babel AST using `parse` with `sourceType: 'unambiguous'` and error recovery enabled [packages/webcrack/src/index.ts:156-161](). If a bookmarklet prefix (`javascript:`) is detected, it is stripped and URI-decoded first [packages/webcrack/src/index.ts:138-145]().

The **Prepare** stage normalizes the AST structure by stripping unnecessary node fields (`removeNodeFields`) to reduce memory overhead and running fundamental unminification transforms: `blockStatements`, `sequence`, and `splitVariableDeclarations` [packages/webcrack/src/index.ts:171-176]().

Sources: [packages/webcrack/src/index.ts:138-177](), [packages/webcrack/src/ast-utils/remove-node-fields.js:1]()

### 2. Deobfuscate
This asynchronous stage targets obfuscation patterns (primarily obfuscator.io). It invokes `applyTransformAsync` with the `deobfuscate` transform and a platform-specific `Sandbox` (`isolated-vm` in Node.js or a browser sandbox) to safely evaluate string decoders [packages/webcrack/src/index.ts:181-182](), [packages/webcrack/src/deobfuscate/index.ts:1]().

```mermaid
flowchart LR
    subgraph "deobfuscate Stage"
        Finder["findStringArray()"] --> Decoders["findDecoders()"]
        Decoders --> VM["VMDecoder.decode()"]
        VM --> Inline["inlineDecodedStrings"]
    end
    
    AST_In["AST"] --> Finder
    Inline --> AST_Out["AST"]
```

Sources: [packages/webcrack/src/index.ts:181-182](), [packages/webcrack/src/deobfuscate/index.ts:1]()

### 3. Unminify & Transpile
If enabled via options (`options.unminify`), webcrack applies the combined `transpile` and `unminify` transforms via `applyTransforms` [packages/webcrack/src/index.ts:186-189](). These composite transforms utilize `mergeTransforms` to combine dozens of visitors into a single efficient traversal pass [packages/webcrack/src/ast-utils/transform.ts:70-85](), [packages/webcrack/src/unminify/index.ts:1](), [packages/webcrack/src/transpile/index.ts:1]().

Sources: [packages/webcrack/src/index.ts:186-189](), [packages/webcrack/src/ast-utils/transform.ts:70-85]()

### 4. Post-processing & JSX
Certain structural transforms must run after unminification to match properly:
- **Mangling**: Renames identifiers if `options.mangle` is enabled via `applyTransform` [packages/webcrack/src/index.ts:193-199]().
- **Anti-Tampering Checks**: Strips `selfDefending` and `debugProtection` code patterns if deobfuscation was active [packages/webcrack/src/index.ts:201-209]().
- **JSX Restoration**: Converts `React.createElement` or new `jsx`/`jsxs` runtime calls back to JSX syntax (`jsx`, `jsxNew`) [packages/webcrack/src/index.ts:208]().
- **Object Assignment Merging**: Combines scattered property assignments into object literals (`mergeObjectAssignments`, `evaluateGlobals`) [packages/webcrack/src/index.ts:212-213]().

Sources: [packages/webcrack/src/index.ts:193-213]()

### 5. Unpack & Generate
The AST is converted back into a string using `generate(ast)` [packages/webcrack/src/index.ts:214](). Subsequently, if bundling is enabled (`options.unpack`), `unpackAST` parses module wrappers to extract individual modules into a `Bundle` object [packages/webcrack/src/index.ts:217](), [packages/webcrack/src/unpack/index.ts:1]().

Sources: [packages/webcrack/src/index.ts:214-217](), [packages/webcrack/src/unpack/index.ts:1]()

---

## Implementation: The `apply` Pattern

The pipeline relies on core utility functions defined in `packages/webcrack/src/ast-utils/transform.ts` to manage execution state, logging, and Babel traversals.

| Function | Signature | Description |
| :--- | :--- | :--- |
| `applyTransform` | `(ast, transform, options)` | Executes a single synchronous transform, running its `.run()` hook and `.visitor()` traversal [packages/webcrack/src/ast-utils/transform.ts:23-42](). |
| `applyTransforms` | `(ast, transforms[], options)` | Merges multiple visitors into a single traversal pass using `visitors.merge` for high performance [packages/webcrack/src/ast-utils/transform.ts:44-68](). |
| `applyTransformAsync` | `(ast, transform, options)` | Executes an asynchronous transform (such as VM-based deobfuscation) [packages/webcrack/src/ast-utils/transform.ts:7-21](). |

Sources: [packages/webcrack/src/ast-utils/transform.ts:7-68]()

---

## Pipeline Hooks (Plugins)

Users can inject custom AST manipulation logic at specific stages by registering plugin hooks through `options.plugins` [packages/webcrack/src/index.ts:88](). These are executed via `runPlugins` at predefined interception points [packages/webcrack/src/plugin.ts:1]().

| Hook Name | Execution Point in Pipeline | Source Reference |
| :--- | :--- | :--- |
| `afterParse` | Immediately after initial AST parsing and error recovery | [packages/webcrack/src/index.ts:166]() |
| `afterPrepare` | Following node field removal and block/sequence normalization | [packages/webcrack/src/index.ts:178-179]() |
| `afterDeobfuscate` | After string array decoding and control flow flattening | [packages/webcrack/src/index.ts:183-184]() |
| `afterUnminify` | After unminification and modern syntax transpilation | [packages/webcrack/src/index.ts:190-191]() |
| `afterUnpack` | After bundle extraction and module path mapping | [packages/webcrack/src/index.ts:218]() |

Sources: [packages/webcrack/src/index.ts:154-219](), [packages/webcrack/src/plugin.ts:1]()

---

# Page: Transform System

# Transform System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/webcrack/src/ast-utils/transform.ts](packages/webcrack/src/ast-utils/transform.ts)
- [packages/webcrack/src/index.ts](packages/webcrack/src/index.ts)
- [packages/webcrack/src/unminify/test/string-literal-in-template-literal.test.ts](packages/webcrack/src/unminify/test/string-literal-in-template-literal.test.ts)
- [packages/webcrack/src/unminify/test/truncate-number-literal.test.ts](packages/webcrack/src/unminify/test/truncate-number-literal.test.ts)
- [packages/webcrack/src/unminify/transforms/index.ts](packages/webcrack/src/unminify/transforms/index.ts)
- [packages/webcrack/src/unminify/transforms/string-literal-in-template.ts](packages/webcrack/src/unminify/transforms/string-literal-in-template.ts)
- [packages/webcrack/src/unminify/transforms/truncate-number-literal.ts](packages/webcrack/src/unminify/transforms/truncate-number-literal.ts)
- [packages/webcrack/test/transforms.test.ts](packages/webcrack/test/transforms.test.ts)
- [packages/webcrack/tsconfig.json](packages/webcrack/tsconfig.json)

</details>



This document explains webcrack's transform system, which provides the foundation for all AST (Abstract Syntax Tree) transformations. The transform system defines a common interface that all code transformations implement, along with utilities for applying transforms individually, in batches, or merged together. This system enables webcrack's modular architecture where individual transformations can be composed into complex processing pipelines.

For information about the overall processing pipeline that orchestrates these transforms, see [Core Processing Pipeline](#2.2). For details on extending the transform system with custom transformations, see [Plugin System](#2.4).

Sources: [packages/webcrack/src/ast-utils/transform.ts:1-105]()

## Transform Interface

Every transformation in webcrack implements the `Transform` interface defined in `packages/webcrack/src/ast-utils/transform.ts` [packages/webcrack/src/ast-utils/transform.ts:91-97](). This interface standardizes how transformations are structured and executed.

Title: Transform Interface Structure
```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Concepts"]
    A["Transform Definition"]
    B["Async Variant"]
    C["Execution State"]
    end

    subgraph CodeEntitySpace["Code Entities"]
    TRANSFORM["Transform&lt;TOptions&gt;<br/>packages/webcrack/src/ast-utils/transform.ts:91"]
    ASYNC_TRANSFORM["AsyncTransform&lt;TOptions&gt;<br/>packages/webcrack/src/ast-utils/transform.ts:99"]
    STATE["TransformState<br/>packages/webcrack/src/ast-utils/transform.ts:87"]
    end

    A --> TRANSFORM
    B --> ASYNC_TRANSFORM
    C --> STATE

    TRANSFORM --> NAME["name: string"]
    TRANSFORM --> TAGS["tags: Tag[]"]
    TRANSFORM --> SCOPE["scope?: boolean"]
    TRANSFORM --> RUN["run?: Function"]
    TRANSFORM --> VISITOR["visitor?: Function"]
    
    ASYNC_TRANSFORM --> ASYNC_RUN["run?: AsyncFunction"]
    STATE --> CHANGES["changes: number"]
```

Sources: [packages/webcrack/src/ast-utils/transform.ts:87-105]()

### Transform Interface Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable identifier used in logging and debugging |
| `tags` | `Tag[]` | Yes | Array containing either `'safe'` or `'unsafe'` to indicate transformation safety |
| `scope` | `boolean` | No | Whether the transform requires Babel scope tracking (default: false) |
| `run` | Function | No | Optional pre-traversal hook executed before visitor traversal |
| `visitor` | Function | No | Optional Babel visitor factory that returns AST traversal logic |

At least one of `run` or `visitor` must be defined. The `visitor` function receives `options` and returns a Babel `Visitor<TransformState>` object that defines callbacks for specific AST node types.

Sources: [packages/webcrack/src/ast-utils/transform.ts:91-97]()

## Transform Application Functions

The transform system provides three primary functions and one merging utility for applying transformations, defined in `packages/webcrack/src/ast-utils/transform.ts`.

Title: Transform Application API Flow
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Orchestration Operations"]
    NL_SINGLE["Single Transform Application"]
    NL_ASYNC["Async Transform Application"]
    NL_BATCH["Batch Transform Application"]
    NL_MERGE["Transform Merging"]
    end

    subgraph CodeEntitySpace["Functions in transform.ts"]
    FN_APPLY["applyTransform()<br/>packages/webcrack/src/ast-utils/transform.ts:23"]
    FN_ASYNC["applyTransformAsync()<br/>packages/webcrack/src/ast-utils/transform.ts:7"]
    FN_BATCH["applyTransforms()<br/>packages/webcrack/src/ast-utils/transform.ts:44"]
    FN_MERGE["mergeTransforms()<br/>packages/webcrack/src/ast-utils/transform.ts:70"]
    end

    NL_SINGLE --> FN_APPLY
    NL_ASYNC --> FN_ASYNC
    NL_BATCH --> FN_BATCH
    NL_MERGE --> FN_MERGE

    FN_APPLY --> TRAVERSE["traverse(ast, visitor, undefined, state)<br/>packages/webcrack/src/ast-utils/transform.ts:37"]
    FN_ASYNC --> AWAIT_RUN["await transform.run(ast, state, options)<br/>packages/webcrack/src/ast-utils/transform.ts:15"]
    FN_BATCH --> MERGE_VISITORS["visitors.merge(traverseOptions)<br/>packages/webcrack/src/ast-utils/transform.ts:61"]
    FN_MERGE --> RETURN_MERGED["Returns combined Transform object<br/>packages/webcrack/src/ast-utils/transform.ts:75"]
```

Sources: [packages/webcrack/src/ast-utils/transform.ts:7-85]()

### applyTransform

The `applyTransform` function applies a single synchronous transform to an AST [packages/webcrack/src/ast-utils/transform.ts:23-42]().

**Process:**
1. Logs transform start with `debug('webcrack:transforms')` [packages/webcrack/src/ast-utils/transform.ts:5-28]()
2. Creates `TransformState` with `changes: 0` [packages/webcrack/src/ast-utils/transform.ts:29]()
3. Executes `transform.run?()` if defined [packages/webcrack/src/ast-utils/transform.ts:30]()
4. Creates visitor from `transform.visitor?()` if defined [packages/webcrack/src/ast-utils/transform.ts:33-35]()
5. Sets `visitor.noScope = !transform.scope` to optimize traversal [packages/webcrack/src/ast-utils/transform.ts:36]()
6. Executes `traverse(ast, visitor, undefined, state)` [packages/webcrack/src/ast-utils/transform.ts:37]()
7. Logs completion with change count [packages/webcrack/src/ast-utils/transform.ts:40]()

Sources: [packages/webcrack/src/ast-utils/transform.ts:23-42]()

### applyTransformAsync

The `applyTransformAsync` function handles transforms with asynchronous `run` methods [packages/webcrack/src/ast-utils/transform.ts:7-21]().

**Key Difference:** The `run` method is `await`-ed [packages/webcrack/src/ast-utils/transform.ts:15](), supporting transforms that need to perform async operations (e.g., executing code in an isolated sandbox).

Sources: [packages/webcrack/src/ast-utils/transform.ts:7-21]()

### applyTransforms

The `applyTransforms` function optimizes batch application of multiple transforms [packages/webcrack/src/ast-utils/transform.ts:44-68]().

**Optimization:** Instead of traversing the AST multiple times, it:
1. Executes all `run` methods sequentially [packages/webcrack/src/ast-utils/transform.ts:54-56]()
2. Uses `visitors.merge()` to combine all visitor objects [packages/webcrack/src/ast-utils/transform.ts:61]()
3. Performs a single AST traversal with the merged visitor [packages/webcrack/src/ast-utils/transform.ts:63]()
4. Computes `noScope` based on all transforms (`every((t) => !t.scope)`) [packages/webcrack/src/ast-utils/transform.ts:62]()

Sources: [packages/webcrack/src/ast-utils/transform.ts:44-68]()

### mergeTransforms

The `mergeTransforms` function creates a new transform from multiple existing transforms [packages/webcrack/src/ast-utils/transform.ts:70-85]().

**Use Case:** Creating logical groupings of related transforms that can be referenced as a single unit. The merged transform:
- Combines tags from all transforms [packages/webcrack/src/ast-utils/transform.ts:77]()
- Sets `scope = true` if any transform requires scope [packages/webcrack/src/ast-utils/transform.ts:78]()
- Returns a merged visitor combining all input visitors [packages/webcrack/src/ast-utils/transform.ts:79-83]()

Sources: [packages/webcrack/src/ast-utils/transform.ts:70-85]()

## Transform State and Logging

The transform system tracks modifications through a shared state object and provides comprehensive logging for debugging.

### TransformState Interface

```typescript
interface TransformState {
  changes: number;
}
```

Defined in [packages/webcrack/src/ast-utils/transform.ts:87-89](). The `changes` field is incremented by transforms whenever they modify the AST. Visitors typically increment this counter in path replacement callbacks:

```typescript
path.replaceWith(newNode);
this.changes++;  // this refers to TransformState
```

Sources: [packages/webcrack/src/ast-utils/transform.ts:87-89]()

### Debug Logging

All transform application functions use the `debug` library with namespace `'webcrack:transforms'` [packages/webcrack/src/ast-utils/transform.ts:5-12]().

**Log Output:**
- Start: `"${transform.name}: started"` [packages/webcrack/src/ast-utils/transform.ts:12]()
- Finish: `"${transform.name}: finished with ${state.changes} changes"` [packages/webcrack/src/ast-utils/transform.ts:19]()

Enable logging by setting the `DEBUG` environment variable:
```bash
DEBUG=webcrack:transforms node script.js
```

Sources: [packages/webcrack/src/ast-utils/transform.ts:5-19]()

## AST Utilities Integration

Transforms frequently use a set of AST utilities for complex operations like inlining, template manipulation, and pattern matching. For instance, the `string-literal-in-template` transform uses custom node manipulation to inline string literals inside template literals [packages/webcrack/src/unminify/transforms/string-literal-in-template.ts:17-43]().

Sources: [packages/webcrack/src/unminify/transforms/string-literal-in-template.ts:1-43]()

## Scope Tracking Optimization

The `scope` field controls whether Babel's scope tracking is enabled during traversal. This is an important performance optimization [packages/webcrack/src/ast-utils/transform.ts:36]().

**When to Enable Scope:**
- Transform needs `path.scope.getBinding()` checks.
- Transform calls `path.scope.rename()`.
- Transform queries variable references via `binding.referencePaths`.

**Performance Impact:** Scope tracking adds overhead. Only enable when necessary. In `applyTransforms`, if any transform requires scope, `noScope` is set to `false` for the entire batch [packages/webcrack/src/ast-utils/transform.ts:62]().

Sources: [packages/webcrack/src/ast-utils/transform.ts:36-37](), [packages/webcrack/src/ast-utils/transform.ts:62]()

## Transform Tags

Tags classify transforms by their safety characteristics [packages/webcrack/src/ast-utils/transform.ts:106]():

| Tag | Meaning |
|-----|---------|
| `'safe'` | Guaranteed semantics-preserving |
| `'unsafe'` | May change program behavior in edge cases |

The tag system allows for future filtering or selective application of transforms based on safety requirements. Currently, tags are primarily documentary.

Sources: [packages/webcrack/src/ast-utils/transform.ts:106]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/guide/api.md](apps/docs/src/guide/api.md)
- [apps/docs/src/guide/cli.md](apps/docs/src/guide/cli.md)
- [apps/docs/src/guide/common-errors.md](apps/docs/src/guide/common-errors.md)
- [packages/webcrack/src/plugin.ts](packages/webcrack/src/plugin.ts)
- [packages/webcrack/test/plugins.test.ts](packages/webcrack/test/plugins.test.ts)

</details>



The purpose of this page is to document webcrack's experimental plugin API and processing pipeline hooks (`afterParse`, `afterPrepare`, `afterDeobfuscate`, `afterUnminify`, and `afterUnpack`). It covers the plugin interface definitions, execution flow via `runPlugins`, and how developers can implement custom AST transformations using provided Babel utilities and pattern matchers.

Sources: [packages/webcrack/src/plugin.ts:1-63](), [apps/docs/src/guide/api.md:168-207]()

## Plugin Architecture

Webcrack's plugin system is modeled after Babel's plugin architecture, exposing strongly typed interfaces for building AST visitors. The core types—`Stage`, `PluginState`, `PluginObject`, `PluginAPI`, and `Plugin`—are defined in `packages/webcrack/src/plugin.ts`.

```mermaid
classDiagram
    class Plugin {
        <<type>>
        +function(PluginAPI): PluginObject
    }
    
    class PluginAPI {
        +parse: typeof parse
        +types: typeof t
        +traverse: typeof traverse
        +template: typeof template
        +matchers: typeof m
    }
    
    class PluginObject {
        +string name
        +function pre(state)
        +function post(state)
        +Visitor visitor
    }
    
    class PluginState {
        +Record~string,unknown~ opts
    }
    
    Plugin ..> PluginAPI : "receives"
    Plugin --> PluginObject : "returns"
    PluginObject ..> PluginState : "uses"
```
Sources: [packages/webcrack/src/plugin.ts:7-32]()

## Pipeline Integration and Lifecycle Hooks

Plugins execute at specific checkpoints across webcrack's main pipeline sequence. The orchestrating function `runPlugins` handles plugin initialization, lifecycle hooks (`pre` and `post`), and merged visitor traversal using `@babel/traverse`.

```mermaid
flowchart TB
    subgraph "packages/webcrack/src/plugin.ts"
        RunPlugins["runPlugins(ast, plugins, state)"]
    end

    subgraph "packages/webcrack/src/index.ts"
        Input["Input Code"] --> Parse["parse()"]
        Parse --> |"t.File"| AfterParse["runPluginStage(afterParse)"]
        AfterParse --> Prepare["applyTransforms(prepare)"]
        Prepare --> AfterPrepare["runPluginStage(afterPrepare)"]
        AfterPrepare --> Deobfuscate["applyTransformAsync(deobfuscate)"]
        Deobfuscate --> AfterDeobfuscate["runPluginStage(afterDeobfuscate)"]
        AfterDeobfuscate --> Unminify["applyTransforms(unminify)"]
        Unminify --> AfterUnminify["runPluginStage(afterUnminify)"]
        AfterUnminify --> Generate["generate(ast)"]
        Generate --> Unpack["unpackAST(ast)"]
        Unpack --> AfterUnpack["runPluginStage(afterUnpack)"]
        AfterUnpack --> Output["WebcrackResult"]
    end

    RunPlugins -.-> |"invoked at each stage"| AfterParse
    RunPlugins -.-> |"invoked at each stage"| AfterPrepare
    RunPlugins -.-> |"invoked at each stage"| AfterDeobfuscate
    RunPlugins -.-> |"invoked at each stage"| AfterUnminify
    RunPlugins -.-> |"invoked at each stage"| AfterUnpack
```
Sources: [packages/webcrack/src/plugin.ts:33-63](), [apps/docs/src/guide/api.md:170-192]()

## Plugin Stages

The `Stage` type restricts plugin injection to five distinct pipeline phases:

| Stage | Description | Code Pointer |
|-------|-------------|--------------|
| `afterParse` | Executed immediately after source code is parsed into an AST. | [packages/webcrack/src/plugin.ts:8]() |
| `afterPrepare` | Executed after preliminary normalization transforms. | [packages/webcrack/src/plugin.ts:9]() |
| `afterDeobfuscate` | Executed after deobfuscation (string array decoding, control flow flattening). | [packages/webcrack/src/plugin.ts:10]() |
| `afterUnminify` | Executed after unminification and modern syntax transpilation. | [packages/webcrack/src/plugin.ts:11]() |
| `afterUnpack` | Executed after module extraction from Webpack/Browserify bundles. | [packages/webcrack/src/plugin.ts:12]() |

Sources: [packages/webcrack/src/plugin.ts:7-12]()

## Plugin API & Execution Flow

When webcrack runs plugins for a given stage, it invokes `runPlugins` which instantiates each plugin with the `PluginAPI` object.

```mermaid
sequenceDiagram
    participant Index as "webcrack()"
    participant RunPlugins as "runPlugins()"
    participant PluginFn as "Plugin()"
    participant PluginObj as "PluginObject"
    participant Traverse as "traverse()"

    Index->>RunPlugins: "runPlugins(ast, plugins, state)"
    RunPlugins->>PluginFn: "plugin({ parse, types, traverse, template, matchers })"
    PluginFn-->>RunPlugins: "return PluginObject"
    RunPlugins->>PluginObj: "await plugin.pre?.call(state, state)"
    RunPlugins->>Traverse: "traverse(ast, mergedVisitor, undefined, state)"
    Traverse-->>RunPlugins: "traversal complete"
    RunPlugins->>PluginObj: "await plugin.post?.call(state, state)"
    RunPlugins-->>Index: "pipeline resumes"
```
Sources: [packages/webcrack/src/plugin.ts:33-63]()

The `PluginAPI` provides access to the following underlying libraries:
- `parse`: `@babel/parser` [packages/webcrack/src/plugin.ts:24]()
- `types`: `@babel/types` [packages/webcrack/src/plugin.ts:25]()
- `traverse`: `@babel/traverse` [packages/webcrack/src/plugin.ts:26]()
- `template`: `@babel/template` [packages/webcrack/src/plugin.ts:27]()
- `matchers`: `@codemod/matchers` [packages/webcrack/src/plugin.ts:28]()

Sources: [packages/webcrack/src/plugin.ts:23-29]()

## Writing Plugins

Plugins are functions matching the `Plugin` signature. They can define `pre`, `post`, and `visitor` handlers.

```javascript
import { webcrack } from 'webcrack';

function myPlugin({ types: t }) {
  return {
    name: 'number-to-x',
    pre(state) {
      console.log('Starting transformation');
    },
    visitor: {
      NumericLiteral(path) {
        path.replaceWith(t.stringLiteral('x'));
      },
    },
    post(state) {
      console.log('Finished transformation');
    },
  };
}

const result = await webcrack('1 + 1', {
  plugins: {
    afterParse: [myPlugin],
  },
});
```
Sources: [apps/docs/src/guide/api.md:207-236](), [packages/webcrack/test/plugins.test.ts:5-26]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/concepts/unminify.md](apps/docs/src/concepts/unminify.md)
- [packages/webcrack/src/deobfuscate/index.ts](packages/webcrack/src/deobfuscate/index.ts)
- [packages/webcrack/src/deobfuscate/string-array.ts](packages/webcrack/src/deobfuscate/string-array.ts)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap)
- [packages/webcrack/src/unminify/test/sequence.test.ts](packages/webcrack/src/unminify/test/sequence.test.ts)
- [packages/webcrack/src/unminify/transforms/sequence.ts](packages/webcrack/src/unminify/transforms/sequence.ts)
- [packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap](packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap)

</details>



This page documents the major functional capabilities of webcrack. Each transformation category targets specific aspects of obfuscated, minified, or transpiled JavaScript code. These features work in sequence through a processing pipeline to restore code readability and structure.

Sources: [packages/webcrack/src/deobfuscate/index.ts:25-79](), [apps/docs/src/concepts/unminify.md:1-279]()

## 3.1. Deobfuscation

The `deobfuscate` stage reverses patterns primarily from `obfuscator.io`. It identifies the string array, any rotator functions that shift the array, and decoder functions that retrieve and decrypt strings using sandboxed execution environments (`isolated-vm` in Node.js or `eval`/iframes in browsers).

For details, see [Deobfuscation](#3.1).

**Deobfuscation Components**

```mermaid
graph TB
    subgraph "Deobfuscation Pipeline"
        deobfuscate["deobfuscate.run()"] --> findStringArray["findStringArray()"]
        deobfuscate --> findArrayRotator["findArrayRotator()"]
        deobfuscate --> findDecoders["findDecoders()"]
        
        findDecoders --> Decoder["class Decoder"]
        Decoder --> collectCalls["collectCalls()"]
        
        deobfuscate --> VMDecoder["new VMDecoder()"]
        VMDecoder --> Sandbox["Sandbox (Node/Browser)"]
        
        Sandbox --> isolatedvm["isolated-vm (Node)"]
        Sandbox --> eval["eval/iframe (Browser)"]
    end
```

Sources: [packages/webcrack/src/deobfuscate/index.ts:25-79](), [packages/webcrack/src/deobfuscate/string-array.ts:21-113]()

## 3.2. Unminification

The `unminify` stage applies over 20 transforms to restore code readability. Unlike simple formatters, webcrack converts minified syntax—such as comma sequence expressions (`sequence.ts`), boolean shorthands, and ternary expressions—back into standard control flow statements and readable structures.

For details, see [Unminification](#3.2).

Sources: [apps/docs/src/concepts/unminify.md:1-279](), [packages/webcrack/src/unminify/transforms/sequence.ts:5-75]()

## 3.3. Transpilation

The `transpile` stage converts transpiled modern JavaScript syntax back to its original higher-level constructs, handling features like default parameters, optional chaining, nullish coalescing, logical assignments, and template literals.

For details, see [Transpilation](#3.3).

Sources: [apps/docs/src/concepts/unminify.md:1-279]()

## 3.4. JSX Transformation

The `jsx` and `jsxNew` transforms convert React function calls back into JSX syntax, supporting both legacy runtimes like `React.createElement` and modern automatic runtimes like `_jsx` and `_jsxs`.

For details, see [JSX Transformation](#3.4).

Sources: [packages/webcrack/src/deobfuscate/index.ts:25-28]()

## 3.5. Variable Mangling

The `mangle` transform renames identifiers to improve readability or compress code, incorporating name inference logic (`inferName`) and object assignment merging.

For details, see [Variable Mangling](#3.5).

Sources: [packages/webcrack/src/deobfuscate/string-array.ts:68-69]()

## 3.6. AST Utilities

Webcrack relies on a robust set of AST manipulation utilities. These handle tasks like fast renaming (`renameFast`), scope management, code generation, and node matching via `@codemod/matchers`.

For details, see [AST Utilities](#3.6).

Sources: [packages/webcrack/src/deobfuscate/string-array.ts:4-11]()

## 3.7. Bundle Unpacking

The `unpack` stage extracts individual modules from webpack and browserify bundles, handling module path mapping and organizing output directory structures into cohesive bundle artifacts.

For details, see [Bundle Unpacking](#3.7).

Sources: [packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap:1-18]()

---

# Page: Deobfuscation

# Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/concepts/deobfuscate.md](apps/docs/src/concepts/deobfuscate.md)
- [packages/webcrack/src/deobfuscate/control-flow-object.ts](packages/webcrack/src/deobfuscate/control-flow-object.ts)
- [packages/webcrack/src/deobfuscate/control-flow-switch.ts](packages/webcrack/src/deobfuscate/control-flow-switch.ts)
- [packages/webcrack/src/deobfuscate/dead-code.ts](packages/webcrack/src/deobfuscate/dead-code.ts)
- [packages/webcrack/src/deobfuscate/decoder.ts](packages/webcrack/src/deobfuscate/decoder.ts)
- [packages/webcrack/src/deobfuscate/index.ts](packages/webcrack/src/deobfuscate/index.ts)
- [packages/webcrack/src/deobfuscate/inline-object-props.ts](packages/webcrack/src/deobfuscate/inline-object-props.ts)
- [packages/webcrack/src/deobfuscate/string-array.ts](packages/webcrack/src/deobfuscate/string-array.ts)
- [packages/webcrack/src/deobfuscate/test/control-flow-object.test.ts](packages/webcrack/src/deobfuscate/test/control-flow-object.test.ts)
- [packages/webcrack/src/deobfuscate/test/control-flow-switch.test.ts](packages/webcrack/src/deobfuscate/test/control-flow-switch.test.ts)
- [packages/webcrack/src/deobfuscate/test/dead-code.test.ts](packages/webcrack/src/deobfuscate/test/dead-code.test.ts)
- [packages/webcrack/src/deobfuscate/test/inline-object-props.test.ts](packages/webcrack/src/deobfuscate/test/inline-object-props.test.ts)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-decode-external-vars.js](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-decode-external-vars.js)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-decode-external-vars.js.snap](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-decode-external-vars.js.snap)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-var-functions.js](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-var-functions.js)
- [packages/webcrack/src/deobfuscate/vm.ts](packages/webcrack/src/deobfuscate/vm.ts)

</details>



## Purpose and Scope

This document explains how webcrack reverses obfuscation patterns created by [obfuscator.io](https://github.com/javascript-obfuscator/javascript-obfuscator). The deobfuscation process involves detecting and reversing string arrays, identifying decoder functions, simplifying control flow, and safely executing obfuscated code using sandboxed environments.

For information about other code transformations, see [Unminification](./3.2) for readability improvements and [AST Utilities](./3.6) for the underlying manipulation functions. For information about how deobfuscation fits into the overall processing pipeline, see [Core Processing Pipeline](./2.2).

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:1-79]()

## Overview

Obfuscator.io generates JavaScript code with several distinctive patterns designed to make reverse engineering difficult:

| Obfuscation Pattern | Description | Deobfuscation Strategy |
|---------------------|-------------|------------------------|
| **String Arrays** | All string literals are extracted into a large array, referenced by index | Detect the array, inline the strings back [packages/webcrack/src/deobfuscate/string-array.ts:21-113]() |
| **Decoder Functions** | Functions that decode/transform strings from the array | Identify decoders, execute them safely, inline results [packages/webcrack/src/deobfuscate/decoder.ts:19-144](), [packages/webcrack/src/deobfuscate/vm.ts:45-110]() |
| **Array Rotation** | The string array is rotated at runtime to change indices | Find the rotator function, apply rotation before decoding [packages/webcrack/src/deobfuscate/index.ts:41-42]() |
| **Control Flow Flattening** | Switch statements or object dispatchers that obscure execution flow | Simplify the control flow to linear code [packages/webcrack/src/deobfuscate/control-flow-object.ts:22-169](), [packages/webcrack/src/deobfuscate/control-flow-switch.ts:6-77]() |
| **Dead Code Injection** | Unreachable code paths added to confuse analysis | Remove unreachable branches [packages/webcrack/src/deobfuscate/dead-code.ts]() |

The deobfuscation process reverses these patterns by detecting them automatically and applying targeted transformations.

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:25-79](), [packages/webcrack/src/deobfuscate/string-array.ts:20-101]()

## Deobfuscation Pipeline

```mermaid
graph TB
    START["deobfuscate transform<br/>(AsyncTransform)"]
    CHECK_SANDBOX{"sandbox<br/>provided?"}
    FIND_STRING_ARRAY["findStringArray(ast)"]
    CHECK_ARRAY{"String array<br/>found?"}
    FIND_ROTATOR["findArrayRotator(stringArray)"]
    FIND_DECODERS["findDecoders(stringArray)"]
    INLINE_OBJECT["applyTransform(ast, inlineObjectProps)"]
    INLINE_WRAPPERS["applyTransform(ast, inlineDecoderWrappers, decoder)"]
    CREATE_VM["new VMDecoder(...)"]
    INLINE_DECODED["applyTransformAsync(ast, inlineDecodedStrings, {vm})"]
    REMOVE_ARTIFACTS["Remove string array, rotator, and decoders"]
    CLEANUP["applyTransforms(ast, [mergeStrings, deadCode, controlFlowObject, controlFlowSwitch])"]
    End["Return"]
    
    START --> CHECK_SANDBOX
    CHECK_SANDBOX -->|"No"| End
    CHECK_SANDBOX -->|"Yes"| FIND_STRING_ARRAY
    FIND_STRING_ARRAY --> CHECK_ARRAY
    CHECK_ARRAY -->|"Not found"| End
    CHECK_ARRAY -->|"Found"| FIND_ROTATOR
    FIND_ROTATOR --> FIND_DECODERS
    FIND_DECODERS --> INLINE_OBJECT
    INLINE_OBJECT --> INLINE_WRAPPERS
    INLINE_WRAPPERS --> CREATE_VM
    CREATE_VM --> INLINE_DECODED
    INLINE_DECODED --> REMOVE_ARTIFACTS
    REMOVE_ARTIFACTS --> CLEANUP
    CLEANUP --> End
```

**Deobfuscation Process Flow**

The deobfuscation transform executes as an async operation within the processing pipeline (`deobfuscate` in `packages/webcrack/src/deobfuscate/index.ts`) [packages/webcrack/src/deobfuscate/index.ts:25-79](). It requires a `Sandbox` environment for safe code execution and returns early if one is not provided [packages/webcrack/src/deobfuscate/index.ts:29-30]().

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:29-78]()

## String Array Detection

The `findStringArray` function locates the obfuscated string array by identifying a specific pattern in the AST using `@codemod/matchers` [packages/webcrack/src/deobfuscate/string-array.ts:21-113](). Obfuscator.io typically generates code like:

```javascript
var _0x1234 = ['string1', 'string2', 'string3', ...];
```

The detection logic searches for:
- A `FunctionDeclaration` that returns an array of strings [packages/webcrack/src/deobfuscate/string-array.ts:41-60]().
- A `VariableDeclaration` with an `arrayExpression` containing string literals [packages/webcrack/src/deobfuscate/string-array.ts:37-39]().
- Simple inlining cases where the array is directly indexed [packages/webcrack/src/deobfuscate/string-array.ts:83-97]().

Once found, the `StringArray` interface stores the `path`, `references`, `originalName`, and `length` [packages/webcrack/src/deobfuscate/string-array.ts:13-19](), and renames the binding to `__STRING_ARRAY__` [packages/webcrack/src/deobfuscate/string-array.ts:69]().

**Sources:** [packages/webcrack/src/deobfuscate/string-array.ts:12-113]()

## Array Rotation

Some obfuscated code includes an "array rotator" function that shifts the string array at runtime. The `findArrayRotator` function identifies this pattern and determines the rotation offset [packages/webcrack/src/deobfuscate/array-rotator.ts](). This information is crucial because decoder functions assume the array has already been rotated when the code executes.

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:9](), [packages/webcrack/src/deobfuscate/index.ts:41-42]()

## Decoder Functions

The `Decoder` class represents a function that retrieves and potentially transforms strings from the string array [packages/webcrack/src/deobfuscate/decoder.ts:19-32]().

The `findDecoders` function identifies all functions that call the string array function [packages/webcrack/src/deobfuscate/decoder.ts:105-144](). Each decoder is renamed to a standardized format like `__DECODE_0__` to facilitate tracking [packages/webcrack/src/deobfuscate/decoder.ts:135-138]().

### Call Collection and Normalization
The `collectCalls()` method on the `Decoder` class finds all call sites [packages/webcrack/src/deobfuscate/decoder.ts:34-102](). It includes logic to handle:
- **Conditional Calls**: `decode(test ? 1 : 2)` is normalized to `test ? decode(1) : decode(2)` [packages/webcrack/src/deobfuscate/decoder.ts:68-78]().
- **Variable Inlining**: If a variable is passed to a decoder, webcrack attempts to inline the literal value before decoding [packages/webcrack/src/deobfuscate/decoder.ts:83-91]().

**Sources:** [packages/webcrack/src/deobfuscate/decoder.ts:19-144]()

## Pre-processing: Object Properties and Wrappers

Before executing decoders, two preprocessing steps occur:

1.  **Inline Object Properties** (`inlineObjectProps`): Simplifies object property accesses used for decoder arguments [packages/webcrack/src/deobfuscate/inline-object-props.ts:30-92]().
2.  **Inline Decoder Wrappers** (`inlineDecoderWrappers`): Identifies wrapper functions that simply call the main decoder and inlines them into the call sites [packages/webcrack/src/deobfuscate/index.ts:15](), [packages/webcrack/src/deobfuscate/index.ts:53-59]().

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:15](), [packages/webcrack/src/deobfuscate/index.ts:51-59](), [packages/webcrack/src/deobfuscate/inline-object-props.ts:30-92]()

## Safe Code Execution with VMDecoder

```mermaid
graph TB
    IDS["inline-decoded-strings<br/>(AsyncTransform)"]
    VM_DECODER["VMDecoder<br/>(packages/webcrack/src/deobfuscate/vm.ts)"]
    SANDBOX["Sandbox<br/>(packages/webcrack/src/deobfuscate/vm.ts)"]
    DECODE_REQ["vm.decode(calls)"]
    EXEC_CODE["sandbox(code)"]
    RESULT["Decoded string values"]
    REPLACE["replaceWith(t.valueToNode(value))"]
    
    IDS -->|"calls"| VM_DECODER
    VM_DECODER --> DECODE_REQ
    DECODE_REQ --> EXEC_CODE
    EXEC_CODE --> RESULT
    RESULT --> REPLACE
    
    subgraph "VMDecoder Properties"
        SA["stringArray: StringArray"]
        DEC["decoders: Decoder[]"]
        ROT["rotator: ArrayRotator"]
    end
    
    VM_DECODER -.->|"uses"| SA
    VM_DECODER -.->|"uses"| DEC
    VM_DECODER -.->|"uses"| ROT
    
    subgraph "Sandbox Implementations"
        NODE["createNodeSandbox()<br/>isolated-vm"]
        BROWSER["createBrowserSandbox()<br/>custom implementation"]
    end
    
    SANDBOX -.->|"Node.js environment"| NODE
    SANDBOX -.->|"Browser environment"| BROWSER
```

**VMDecoder Architecture**

The `VMDecoder` class manages the interaction between the AST and the sandbox [packages/webcrack/src/deobfuscate/vm.ts:45-110](). The `inline-decoded-strings` transform uses this VM to execute the decoders safely and replace obfuscated calls with literal strings [packages/webcrack/src/deobfuscate/index.ts:61-64]().

`VMDecoder` packages the string array code, decoder functions, and rotator into a single self-contained execution script [packages/webcrack/src/deobfuscate/vm.ts:60-72]():
```javascript
(() => {
  // stringArrayCode; decoderCode; rotatorCode;
  return [__DECODE_0__(0x1), __DECODE_0__(0x2)]
})()
```

Two sandbox factories are available:
- `createNodeSandbox()`: Uses `isolated-vm` (supporting `isolated-vm-6` or `isolated-vm-7` depending on Node.js version) to execute code in a secure V8 isolate [packages/webcrack/src/deobfuscate/vm.ts:12-36]().
- `createBrowserSandbox()`: Placeholder throwing an error unless a custom sandbox is provided [packages/webcrack/src/deobfuscate/vm.ts:38-43]().

**Sources:** [packages/webcrack/src/deobfuscate/vm.ts:1-110](), [packages/webcrack/src/deobfuscate/index.ts:61-64]()

## Control Flow Simplification

After inlining decoded strings, webcrack simplifies the resulting code structure:

### Control Flow Object (`controlFlowObject`)
This transform reverses object-based dispatchers [packages/webcrack/src/deobfuscate/control-flow-object.ts:22-169](). It matches objects where properties are either strings (used for state sequencing) or functions (wrapping binary/logical operations) [packages/webcrack/src/deobfuscate/control-flow-object.ts:30-70](). 
- It inlines property values directly if they are strings [packages/webcrack/src/deobfuscate/control-flow-object.ts:149-150]().
- It inlines function calls using `inlineFunctionCall` if the property is a function [packages/webcrack/src/deobfuscate/control-flow-object.ts:152-156]().

### Control Flow Switch (`controlFlowSwitch`)
Reverses switch-based control flow flattening (also known as a "dispatcher loop") [packages/webcrack/src/deobfuscate/control-flow-switch.ts:6-77](). It analyzes the sequence of execution using string splits (e.g., `"0|2|1".split('|')`) and reconstructs the linear statement order [packages/webcrack/src/deobfuscate/control-flow-switch.ts:22-73]().

### Merge Object Assignments (`merge-object-assignments`)
Identifies empty objects that are populated via subsequent assignments and merges them into a single `ObjectExpression`.

**Sources:** [packages/webcrack/src/deobfuscate/control-flow-object.ts:22-169](), [packages/webcrack/src/deobfuscate/control-flow-switch.ts:6-77](), [packages/webcrack/src/deobfuscate/index.ts:73-77]()

## Dead Code Elimination

The `deadCode` transform removes unreachable branches, such as `if (false)` or `if (true) {} else { unreachable }` [packages/webcrack/src/deobfuscate/dead-code.ts](). This is essential because obfuscators often inject code that looks like valid conditional logic but can never execute.

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:12](), [packages/webcrack/src/deobfuscate/index.ts:75]()

## Artifact Removal and Cleanup

Once processing is complete, webcrack removes the original obfuscation structures:
1.  **String Array**: `stringArray.path.remove()` [packages/webcrack/src/deobfuscate/index.ts:67]().
2.  **Rotator**: `rotator?.remove()` [packages/webcrack/src/deobfuscate/index.ts:68]().
3.  **Decoders**: `decoders.forEach((decoder) => decoder.path.remove())` [packages/webcrack/src/deobfuscate/index.ts:69]().

A final pass of `mergeStrings`, `deadCode`, `controlFlowObject`, and `controlFlowSwitch` is applied to clean up any remaining artifacts [packages/webcrack/src/deobfuscate/index.ts:73-77]().

**Sources:** [packages/webcrack/src/deobfuscate/index.ts:66-78]()

---

# Page: Unminification

# Unminification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/concepts/unminify.md](apps/docs/src/concepts/unminify.md)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap)
- [packages/webcrack/src/unminify/test/for-to-while.test.ts](packages/webcrack/src/unminify/test/for-to-while.test.ts)
- [packages/webcrack/src/unminify/test/invert-boolean-logic.test.ts](packages/webcrack/src/unminify/test/invert-boolean-logic.test.ts)
- [packages/webcrack/src/unminify/test/number-expressions.test.ts](packages/webcrack/src/unminify/test/number-expressions.test.ts)
- [packages/webcrack/src/unminify/test/sequence.test.ts](packages/webcrack/src/unminify/test/sequence.test.ts)
- [packages/webcrack/src/unminify/test/split-for-loop-vars.test.ts](packages/webcrack/src/unminify/test/split-for-loop-vars.test.ts)
- [packages/webcrack/src/unminify/test/string-literal-in-template-literal.test.ts](packages/webcrack/src/unminify/test/string-literal-in-template-literal.test.ts)
- [packages/webcrack/src/unminify/test/truncate-number-literal.test.ts](packages/webcrack/src/unminify/test/truncate-number-literal.test.ts)
- [packages/webcrack/src/unminify/test/unminify.test.ts](packages/webcrack/src/unminify/test/unminify.test.ts)
- [packages/webcrack/src/unminify/test/yoda.test.ts](packages/webcrack/src/unminify/test/yoda.test.ts)
- [packages/webcrack/src/unminify/transforms/for-to-while.ts](packages/webcrack/src/unminify/transforms/for-to-while.ts)
- [packages/webcrack/src/unminify/transforms/index.ts](packages/webcrack/src/unminify/transforms/index.ts)
- [packages/webcrack/src/unminify/transforms/invert-boolean-logic.ts](packages/webcrack/src/unminify/transforms/invert-boolean-logic.ts)
- [packages/webcrack/src/unminify/transforms/logical-to-if.ts](packages/webcrack/src/unminify/transforms/logical-to-if.ts)
- [packages/webcrack/src/unminify/transforms/merge-strings.ts](packages/webcrack/src/unminify/transforms/merge-strings.ts)
- [packages/webcrack/src/unminify/transforms/number-expressions.ts](packages/webcrack/src/unminify/transforms/number-expressions.ts)
- [packages/webcrack/src/unminify/transforms/sequence.ts](packages/webcrack/src/unminify/transforms/sequence.ts)
- [packages/webcrack/src/unminify/transforms/split-for-loop-vars.ts](packages/webcrack/src/unminify/transforms/split-for-loop-vars.ts)
- [packages/webcrack/src/unminify/transforms/string-literal-in-template.ts](packages/webcrack/src/unminify/transforms/string-literal-in-template.ts)
- [packages/webcrack/src/unminify/transforms/truncate-number-literal.ts](packages/webcrack/src/unminify/transforms/truncate-number-literal.ts)
- [packages/webcrack/src/unminify/transforms/yoda.ts](packages/webcrack/src/unminify/transforms/yoda.ts)
- [packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap](packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap)
- [packages/webcrack/test/combined.test.ts](packages/webcrack/test/combined.test.ts)

</details>



This page documents the unminification process in `webcrack`, which restores code readability by converting minified JavaScript syntax back into its original, more verbose form. Unlike deobfuscation (which reverses deliberate obfuscation patterns), unminification targets the compact syntax produced by bundlers and minifiers (e.g., esbuild, Terser, Webpack) to reduce file size.

## Overview and Pipeline Architecture

Unminification in `webcrack` goes beyond simple code formatting. It utilizes over 20 AST transformations to reconstruct control flow, simplify expressions, and restore readable syntax structures [apps/docs/src/concepts/unminify.md:1-6]().

The unminification process is orchestrated by applying a suite of transform modules exported from `packages/webcrack/src/unminify/transforms/index.ts` [packages/webcrack/src/unminify/transforms/index.ts:1-23]().

### Transform Orchestration Architecture

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Conceptual Processing Stages"]
        A["Sequence Expansion"]
        B["Boolean Inversion"]
        C["Literal & Yoda Normalization"]
        D["Control Flow Restoration"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        T1["sequence.ts"]
        T2["invert-boolean-logic.ts"]
        T3["yoda.ts"]
        T4["for-to-while.ts"]
    end

    A --> T1
    B --> T2
    C --> T3
    D --> T4
```
Sources: [packages/webcrack/src/unminify/transforms/index.ts:1-23](), [packages/webcrack/src/unminify/transforms/sequence.ts:5-8]()

## Core Transformations

### 1. Sequence Expression Expansion (`sequence`)

The `sequence` transform breaks down comma-separated sequence expressions into independent statements. It handles multiple contexts (such as `ReturnStatement`, `IfStatement`, `ForStatement`, and variable declarations) while maintaining proper evaluation order [packages/webcrack/src/unminify/transforms/sequence.ts:38-187]().

For expression statements and return statements, a performance-optimized fast path scans the block body to allocate new arrays once rather than splicing repeatedly [packages/webcrack/src/unminify/transforms/sequence.ts:38-75]().

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Sequence Concept"]
        SeqConcept["Break comma expressions into statements"]
    end

    subgraph CodeEntitySpace ["Implementation Entities"]
        File["packages/webcrack/src/unminify/transforms/sequence.ts"]
        Matcher["assignmentVariable"]
        Visitor["Block, AssignmentExpression, ReturnStatement"]
    end

    SeqConcept --> File
    File --> Matcher
    File --> Visitor
```
Sources: [packages/webcrack/src/unminify/transforms/sequence.ts:1-193](), [packages/webcrack/src/unminify/test/sequence.test.ts:7-192]()

### 2. Control Flow and Boolean Inversion

Minifiers frequently condense boolean logic and conditionals using short-circuit operators or double negations. `webcrack` provides dedicated transforms to restore readability:

*   **Invert Boolean Logic (`invert-boolean-logic.ts`)**: Applies De Morgan's laws to push negations inward and invert binary or logical operators (e.g., `!(a || b)` becomes `!a && !b`) [packages/webcrack/src/unminify/transforms/invert-boolean-logic.ts:8-65]().
*   **Yoda Conditions (`yoda.ts`)**: Flips literal-first comparisons to variable-first comparisons (e.g., `"red" === color` becomes `color === "red"`) [packages/webcrack/src/unminify/transforms/yoda.ts:7-60]().
*   **Remove Double Not (`remove-double-not.ts`)**: Eliminates redundant negations like `!!a` in truthy contexts [apps/docs/src/concepts/unminify.md:120-140]().

Sources: [packages/webcrack/src/unminify/transforms/invert-boolean-logic.ts:1-70](), [packages/webcrack/src/unminify/transforms/yoda.ts:1-64](), [apps/docs/src/concepts/unminify.md:42-57]()

### 3. Literal and Numeric Normalization

Minifiers often optimize numeric expressions and literal representations. The unminify package handles these via specialized transforms:

*   **Truncate Number Literal (`truncate-number-literal.ts`)**: Truncates float values used in bitwise operations to 32-bit integers (e.g., `a | 12.34` becomes `a | 12`) [packages/webcrack/src/unminify/transforms/truncate-number-literal.ts:4-35]().
*   **String Literal in Template Literal (`string-literal-in-template.ts`)**: Inlines string literals embedded inside template literal expressions (e.g., ``Hello ${'World'}!`` becomes ``Hello World!``) [packages/webcrack/src/unminify/transforms/string-literal-in-template.ts:17-43]().

Sources: [packages/webcrack/src/unminify/transforms/truncate-number-literal.ts:1-35](), [packages/webcrack/src/unminify/transforms/string-literal-in-template.ts:1-43]()

### 4. Variable Splitting in Loops (`split-for-loop-vars`)

The `split-for-loop-vars` transform analyzes scope bindings to extract variables declared in `for` loop initializers (`for (var i = 0, j = 0; ...)`) out of the loop header, provided they are not referenced within the test or update expressions [packages/webcrack/src/unminify/transforms/split-for-loop-vars.ts:12-52]().

Sources: [packages/webcrack/src/unminify/transforms/split-for-loop-vars.ts:1-52](), [apps/docs/src/concepts/unminify.md:200-210]()

## Complete Transform Registry

The table below lists all unminify transforms exported by the core package:

| Transform Name | File Path Reference | Description |
| :--- | :--- | :--- |
| `blockStatements` | `packages/webcrack/src/unminify/transforms/block-statements.ts` | Adds curly braces to control flow bodies (`if`, `for`, `while`). |
| `computedProperties` | `packages/webcrack/src/unminify/transforms/computed-properties.ts` | Normalizes bracket property access (`a['b']`) to dot notation (`a.b`). |
| `forToWhile` | `packages/webcrack/src/unminify/transforms/for-to-while.ts` | Converts infinite or conditional `for` loops into `while` loops. |
| `infinity` | `packages/webcrack/src/unminify/transforms/infinity.ts` | Converts `1 / 0` expressions into `Infinity`. |
| `invertBooleanLogic` | `packages/webcrack/src/unminify/transforms/invert-boolean-logic.ts` | Applies De Morgan's laws and flips relational operators. |
| `jsonParse` | `packages/webcrack/src/unminify/transforms/json-parse.ts` | Evaluates and inlines static `JSON.parse` calls. |
| `logicalToIf` | `packages/webcrack/src/unminify/transforms/logical-to-if.ts` | Converts short-circuit logical expressions to `if` statements. |
| `mergeElseIf` | `packages/webcrack/src/unminify/transforms/merge-else-if.ts` | Merges nested `else { if (...) }` blocks into `else if`. |
| `mergeStrings` | `packages/webcrack/src/unminify/transforms/merge-strings.ts` | Concatenates adjacent string literals. |
| `numberExpressions` | `packages/webcrack/src/unminify/transforms/number-expressions.ts` | Evaluates constant arithmetic and numeric expressions. |
| `rawLiterals` | `packages/webcrack/src/unminify/transforms/raw-literals.ts` | Normalizes hex and unicode literal representations. |
| `removeDoubleNot` | `packages/webcrack/src/unminify/transforms/remove-double-not.ts` | Removes redundant double negation (`!!a`). |
| `sequence` | `packages/webcrack/src/unminify/transforms/sequence.ts` | Expands sequence expressions into individual statements. |
| `splitForLoopVars` | `packages/webcrack/src/unminify/transforms/split-for-loop-vars.ts` | Moves loop-independent variable declarations outside `for` loops. |
| `splitVariableDeclarations` | `packages/webcrack/src/unminify/transforms/split-variable-declarations.ts` | Splits combined variable declarations into individual statements. |
| `stringLiteralInTemplate` | `packages/webcrack/src/unminify/transforms/string-literal-in-template.ts` | Inlines string literals within template literal quasis. |
| `ternaryToIf` | `packages/webcrack/src/unminify/transforms/ternary-to-if.ts` | Converts ternary conditional expressions into `if-else` blocks. |
| `truncateNumberLiteral` | `packages/webcrack/src/unminify/transforms/truncate-number-literal.ts` | Truncates float values in bitwise expressions. |
| `typeofUndefined` | `packages/webcrack/src/unminify/transforms/typeof-undefined.ts` | Restores `typeof` comparisons against `"undefined"`. |
| `unaryExpressions` | `packages/webcrack/src/unminify/transforms/unary-expressions.ts` | Normalizes unary expressions. |
| `unminifyBooleans` | `packages/webcrack/src/unminify/transforms/unminify-booleans.ts` | Converts `!0` and `!1` to `true` and `false`. |
| `voidToUndefined` | `packages/webcrack/src/unminify/transforms/void-to-undefined.ts` | Replaces `void 0` with `undefined`. |
| `yoda` | `packages/webcrack/src/unminify/transforms/yoda.ts` | Flips Yoda-style comparison expressions. |

Sources: [packages/webcrack/src/unminify/transforms/index.ts:1-23](), [packages/webcrack/src/unminify/transforms/sequence.ts:1-8]()

---

# Page: Transpilation

# Transpilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/concepts/transpile.md](apps/docs/src/concepts/transpile.md)
- [packages/webcrack/src/deobfuscate/test/__snapshots__/deobfuscate.test.ts.snap](packages/webcrack/src/deobfuscate/test/__snapshots__/deobfuscate.test.ts.snap)
- [packages/webcrack/src/deobfuscate/test/deobfuscate.test.ts](packages/webcrack/src/deobfuscate/test/deobfuscate.test.ts)
- [packages/webcrack/src/transpile/test/default-parameters.test.ts](packages/webcrack/src/transpile/test/default-parameters.test.ts)
- [packages/webcrack/src/transpile/test/nullish-coalescing.test.ts](packages/webcrack/src/transpile/test/nullish-coalescing.test.ts)
- [packages/webcrack/src/transpile/test/optional-chaining.test.ts](packages/webcrack/src/transpile/test/optional-chaining.test.ts)
- [packages/webcrack/src/transpile/test/template-literals.test.ts](packages/webcrack/src/transpile/test/template-literals.test.ts)
- [packages/webcrack/src/transpile/transforms/default-parameters.ts](packages/webcrack/src/transpile/transforms/default-parameters.ts)
- [packages/webcrack/src/transpile/transforms/index.ts](packages/webcrack/src/transpile/transforms/index.ts)
- [packages/webcrack/src/transpile/transforms/logical-assignments.ts](packages/webcrack/src/transpile/transforms/logical-assignments.ts)
- [packages/webcrack/src/transpile/transforms/nullish-coalescing-assignment.ts](packages/webcrack/src/transpile/transforms/nullish-coalescing-assignment.ts)
- [packages/webcrack/src/transpile/transforms/nullish-coalescing.ts](packages/webcrack/src/transpile/transforms/nullish-coalescing.ts)
- [packages/webcrack/src/transpile/transforms/optional-chaining.ts](packages/webcrack/src/transpile/transforms/optional-chaining.ts)
- [packages/webcrack/src/transpile/transforms/template-literals.ts](packages/webcrack/src/transpile/transforms/template-literals.ts)

</details>



The Transpilation stage converts transpiled modern JavaScript syntax back to its original form. When modern JavaScript code (ES2015+) is compiled by tools like Babel, TypeScript, or SWC to run in older environments, it produces verbose patterns that check for feature support or polyfill new operators. Webcrack's transpile transforms reverse these patterns, restoring the concise modern syntax.

This stage processes syntax features that were added in ES2015 and later. For general code readability improvements, see [Unminification](#3.2). For reversing obfuscation patterns, see [Deobfuscation](#3.1).

## Transform Catalog

Webcrack implements several transpilation transforms, each targeting a specific modern JavaScript feature:

| Transform | Target Feature | Babel Plugin / Tooling |
|-----------|---------------|--------------|
| `defaultParameters` | Default function parameters (ES2015) | `@babel/plugin-transform-parameters` [packages/webcrack/src/transpile/transforms/default-parameters.ts:1-178]() |
| `logicalAssignments` | Logical assignment operators (`||=`, `&&=`) | `@babel/plugin-transform-logical-assignment-operators` [apps/docs/src/concepts/transpile.md:18-20]() |
| `nullishCoalescing` | Nullish coalescing operator (`??`) | Babel, SWC, esbuild, TypeScript [packages/webcrack/src/transpile/transforms/nullish-coalescing.ts:1-111]() |
| `nullishCoalescingAssignment` | Nullish coalescing assignment (`??=`) | TypeScript/SWC [apps/docs/src/concepts/transpile.md:51-52]() |
| `optionalChaining` | Optional chaining operator (`?.`) | `@babel/plugin-transform-optional-chaining` [packages/webcrack/src/transpile/transforms/optional-chaining.ts:1-83]() |
| `templateLiterals` | Template literal strings | `@babel/plugin-transform-template-literals` [packages/webcrack/src/transpile/transforms/template-literals.ts:53-102]() |

Sources: [packages/webcrack/src/transpile/transforms/index.ts:1-6](), [apps/docs/src/concepts/transpile.md:1-84]()

## Transform Implementation Flow

```mermaid
graph TB
    subgraph "Transform Interface"
        TIF["Transform Interface<br/>(name, tags, scope, visitor)"]
    end
    
    subgraph "Transpile Transforms"
        DP["defaultParameters<br/>packages/webcrack/src/transpile/transforms/default-parameters.ts"]
        LA["logicalAssignments<br/>packages/webcrack/src/transpile/transforms/logical-assignments.ts"]
        NC["nullishCoalescing<br/>packages/webcrack/src/transpile/transforms/nullish-coalescing.ts"]
        NCA["nullishCoalescingAssignment<br/>packages/webcrack/src/transpile/transforms/nullish-coalescing-assignment.ts"]
        OC["optionalChaining<br/>packages/webcrack/src/transpile/transforms/optional-chaining.ts"]
        TL["templateLiterals<br/>packages/webcrack/src/transpile/transforms/template-literals.ts"]
    end
    
    subgraph "Pattern Matching"
        MATCHERS["@codemod/matchers<br/>m.conditionalExpression<br/>m.logicalExpression<br/>m.binaryExpression"]
        CAPTURES["Capture API<br/>m.capture()<br/>m.fromCapture()"]
    end
    
    subgraph "AST Visitors"
        VD["VariableDeclaration visitor"]
        IF["IfStatement visitor"]
        CE["ConditionalExpression visitor"]
        LE["LogicalExpression visitor"]
    end
    
    TIF -->|"implemented by"| DP
    TIF -->|"implemented by"| LA
    TIF -->|"implemented by"| NC
    TIF -->|"implemented by"| NCA
    TIF -->|"implemented by"| OC
    TIF -->|"implemented by"| TL
    
    DP -->|"uses"| MATCHERS
    NC -->|"uses"| MATCHERS
    NCA -->|"uses"| MATCHERS
    OC -->|"uses"| MATCHERS
    
    MATCHERS -->|"provides"| CAPTURES
    
    DP -->|"registers"| VD
    DP -->|"registers"| IF
    NC -->|"registers"| CE
    NCA -->|"registers"| LE
```

**Diagram: Transpile Transform Architecture**

Each transpile transform implements the `Transform` interface and uses the `@codemod/matchers` library to define complex AST patterns. The patterns are matched against the AST during traversal, and when matches occur, the transform replaces the transpiled code with modern syntax.

Sources: [packages/webcrack/src/transpile/transforms/default-parameters.ts:1-178](), [packages/webcrack/src/transpile/transforms/index.ts:1-6]()

## Default Parameters

The `defaultParameters` transform restores ES2015 default function parameters from transpiled patterns that check `arguments.length` and compare against `undefined`.

### Pattern Recognition

**Babel Standard Pattern:**
`var x = arguments.length > 0 && arguments[0] !== undefined ? arguments[0] : defaultValue` [packages/webcrack/src/transpile/transforms/default-parameters.ts:53-67]()

**Babel Loose Pattern:**
`if (x === undefined) { x = defaultValue; }` [packages/webcrack/src/transpile/transforms/default-parameters.ts:99-111]()

**Non-default Parameter:**
`var y = arguments.length > 1 ? arguments[1] : undefined` [packages/webcrack/src/transpile/transforms/default-parameters.ts:112-130]()

The transform handles multiple scenarios including:
- Multiple default parameters in sequence [packages/webcrack/src/transpile/test/default-parameters.test.ts:8-16]()
- Default parameters before the last parameter (requiring gap filling with placeholder params) [packages/webcrack/src/transpile/test/default-parameters.test.ts:38-46]()
- Destructuring patterns as default parameters (object and array) [packages/webcrack/src/transpile/test/default-parameters.test.ts:48-62]()
- Boolean default values (`true`/`false`) encoded as logical expressions [packages/webcrack/src/transpile/test/default-parameters.test.ts:28-36]()

Sources: [packages/webcrack/src/transpile/transforms/default-parameters.ts:1-178](), [apps/docs/src/concepts/transpile.md:5-16]()

### Implementation Details

The transform operates through two visitor methods:

**VariableDeclaration Visitor** [packages/webcrack/src/transpile/transforms/default-parameters.ts:133-156]():
- Matches variable declarations at the start of functions (position 0) [packages/webcrack/src/transpile/transforms/default-parameters.ts:135-136]()
- Uses `@codemod/matchers` to capture the parameter index and default value [packages/webcrack/src/transpile/transforms/default-parameters.ts:10-15]()
- Handles four distinct patterns: standard default, boolean false, boolean true, and non-default [packages/webcrack/src/transpile/transforms/default-parameters.ts:138-146]()
- Generates placeholder parameters (`_param`, `_param2`, etc.) for gaps in the parameter list [packages/webcrack/src/transpile/transforms/default-parameters.ts:149-151]()

**IfStatement Visitor** [packages/webcrack/src/transpile/transforms/default-parameters.ts:157-176]():
- Matches loose-mode patterns that use `if` statements [packages/webcrack/src/transpile/transforms/default-parameters.ts:161]()
- Verifies the variable is an existing function parameter via scope analysis [packages/webcrack/src/transpile/transforms/default-parameters.ts:163-167]()
- Replaces the parameter with an assignment pattern [packages/webcrack/src/transpile/transforms/default-parameters.ts:169-171]()

### Pattern Matchers

```mermaid
graph LR
    subgraph "Matcher Definitions"
        AM["argumentCheckAnd<br/>arguments.length > N &&<br/>arguments[N] !== undefined"]
        AO["argumentCheckOr<br/>arguments.length <= N ||<br/>arguments[N] === undefined"]
        DP["defaultParam<br/>Ternary with default value"]
        DFP["defaultFalseParam<br/>Logical AND chain"]
        DTP["defaultTrueParam<br/>Logical OR chain"]
        NP["normalParam<br/>No default value"]
        DPL["defaultParamLoose<br/>if (x === undefined)"]
    end
    
    subgraph "Captured Elements"
        IDX["index<br/>m.capture(m.numericLiteral())"]
        VAR["varId<br/>m.capture(identifier/pattern)"]
        DEF["defaultExpression<br/>m.capture(m.anyExpression())"]
    end
    
    AM -->|"captures"| IDX
    DP -->|"captures"| IDX
    DP -->|"captures"| VAR
    DP -->|"captures"| DEF
    DFP -->|"captures"| IDX
    DFP -->|"captures"| VAR
    DTP -->|"captures"| IDX
    DTP -->|"captures"| VAR
    NP -->|"captures"| IDX
    NP -->|"captures"| VAR
    DPL -->|"captures"| DEF
```

**Diagram: Default Parameters Pattern Matchers**

Sources: [packages/webcrack/src/transpile/transforms/default-parameters.ts:9-131]()

## Nullish Coalescing

The `nullishCoalescing` transform restores the `??` operator from transpiled patterns that check for `null` and `undefined`.

### Transpiler Variations

Different transpilers produce different patterns for the same nullish coalescing operation:

**Babel Standard:**
`var _a; (_a = a) !== null && _a !== undefined ? _a : b` [packages/webcrack/src/transpile/test/nullish-coalescing.test.ts:9-15]()

**Babel Loose Mode:**
`var _opts$foo; var foo = (_opts$foo = opts.foo) != null ? _opts$foo : "default";` [packages/webcrack/src/transpile/test/nullish-coalescing.test.ts:35-41]()

**TypeScript:**
`a !== null && a !== undefined ? a : b` [packages/webcrack/src/transpile/test/nullish-coalescing.test.ts:22-25]()

**SWC/esbuild:**
`a != null ? a : b` [packages/webcrack/src/transpile/test/nullish-coalescing.test.ts:17-20]()

### Implementation Logic

The transform identifies temporary variables used for the left-hand side assignment. It uses `isTemporaryVariable` to ensure the variable is only used for the nullish check before removing the declaration and replacing the conditional with `??` [packages/webcrack/src/transpile/transforms/nullish-coalescing.ts:75-91]().

Sources: [packages/webcrack/src/transpile/transforms/nullish-coalescing.ts:6-111](), [apps/docs/src/concepts/transpile.md:33-49]()

## Template Literals

The `templateLiterals` transform restores template literal syntax from `.concat()` method calls or binary `+` expressions produced by Babel.

### Implementation Functions

The transform uses helper functions to manage the construction of the `TemplateLiteral` AST node:
- `escape(str)`: Handles escaping of backticks, backslashes, and dollar signs to ensure valid template syntax [packages/webcrack/src/transpile/transforms/template-literals.ts:11-25]().
- `push(template, value)`: Appends a new expression or string literal to the end of a template [packages/webcrack/src/transpile/transforms/template-literals.ts:27-41]().
- `unshift(template, value)`: Prepends a value to the start of a template [packages/webcrack/src/transpile/transforms/template-literals.ts:43-51]().

### Visitor Logic

The transform visits:
1. **BinaryExpression**: Matches `+` operators where one side is already a template literal [packages/webcrack/src/transpile/transforms/template-literals.ts:64-80]().
2. **CallExpression**: Matches `.concat()` calls on string literals or existing templates [packages/webcrack/src/transpile/transforms/template-literals.ts:82-99]().

Sources: [packages/webcrack/src/transpile/transforms/template-literals.ts:1-102]()

## Integration with Pipeline

```mermaid
graph LR
    subgraph "Processing Pipeline"
        UNMINIFY["Unminify Stage"]
        TRANSPILE["Transpile Stage"]
        POSTPROCESS["Post-process Stage"]
    end
    
    subgraph "Transpile Stage Execution"
        LOAD["Load Transforms<br/>from transpile/transforms/index.ts"]
        APPLY["applyTransforms()<br/>Apply in sequence"]
        DEFAULT["defaultParameters"]
        LOGICAL["logicalAssignments"]
        NULLISH["nullishCoalescing"]
        NULLISH_ASSIGN["nullishCoalescingAssignment"]
        OPTIONAL["optionalChaining"]
        TEMPLATE["templateLiterals"]
    end
    
    UNMINIFY -->|"AST"| TRANSPILE
    TRANSPILE -->|"Modern syntax AST"| POSTPROCESS
    
    TRANSPILE --> LOAD
    LOAD --> APPLY
    APPLY --> DEFAULT
    DEFAULT --> LOGICAL
    LOGICAL --> NULLISH
    NULLISH --> NULLISH_ASSIGN
    NULLISH_ASSIGN --> OPTIONAL
    OPTIONAL --> TEMPLATE
```

**Diagram: Transpile Stage in Pipeline**

The transpile transforms are applied after unminification but before post-processing (JSX, mangle). The transforms are executed sequentially, allowing later transforms to benefit from the simplifications made by earlier ones. Each transform is marked with the `'safe'` tag (except for `template-literals` which is `'unsafe'`), indicating they generally produce semantically equivalent code [packages/webcrack/src/transpile/transforms/default-parameters.ts:7](), [packages/webcrack/src/transpile/transforms/template-literals.ts:55]().

Sources: [packages/webcrack/src/transpile/transforms/index.ts:1-6](), [packages/webcrack/src/transpile/index.ts:1-8]()

---

# Page: JSX Transformation

# JSX Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/concepts/jsx.md](apps/docs/src/concepts/jsx.md)
- [apps/docs/src/concepts/unpack.md](apps/docs/src/concepts/unpack.md)
- [apps/docs/src/guide/web.md](apps/docs/src/guide/web.md)
- [packages/webcrack/src/transforms/jsx-new.ts](packages/webcrack/src/transforms/jsx-new.ts)
- [packages/webcrack/src/transforms/jsx.ts](packages/webcrack/src/transforms/jsx.ts)
- [packages/webcrack/test/jsx-new.test.ts](packages/webcrack/test/jsx-new.test.ts)
- [packages/webcrack/test/jsx.test.ts](packages/webcrack/test/jsx.test.ts)

</details>



WebCrack converts React function calls back into JSX syntax through two separate transforms: `jsx` for the old `React.createElement()` API and `jsx-new` for the modern JSX runtime (`jsx`, `jsxs`, `_jsx`, `_jsxs`, etc.).

## Overview

The JSX transformation reverses React compilation by matching specific call expression patterns and converting them to JSX AST nodes using `@babel/types`. Both transforms are tagged as `unsafe` and require scope analysis.

**Transform Comparison**

| Transform | File | Target Pattern | React Version |
|-----------|------|----------------|---------------|
| `jsx` | [packages/webcrack/src/transforms/jsx.ts:7-101]() | `React.createElement(type, props, ...children)` | < 17 (old runtime) |
| `jsx-new` | [packages/webcrack/src/transforms/jsx-new.ts:20-119]() | `jsx(type, props, key?)` | >= 17 (new runtime) |

Sources: [packages/webcrack/src/transforms/jsx.ts:1-101](), [packages/webcrack/src/transforms/jsx-new.ts:1-119]()

## Old Runtime Transform (jsx.ts)

The `jsx` transform matches `React.createElement()` calls using `constMemberExpression` matchers from the AST utilities.

**Pattern Matchers**

```mermaid
graph TB
    elementMatcher["elementMatcher (packages/webcrack/src/transforms/jsx.ts:31-38)"]
    fragmentMatcher["fragmentMatcher (packages/webcrack/src/transforms/jsx.ts:41-48)"]
    
    elementMatcher -->|"matches"| createElement["React.createElement(type, props, ...children)"]
    fragmentMatcher -->|"matches"| createFragment["React.createElement(React.Fragment, null, ...children)"]
    
    createElement -->|"CallExpression visitor exit (packages/webcrack/src/transforms/jsx.ts:68-96)"| jsxElement["t.jsxElement"]
    createFragment -->|"CallExpression visitor exit (packages/webcrack/src/transforms/jsx.ts:52-66)"| jsxFragment["t.jsxFragment"]
```

**Matcher Implementation**

The transform uses `m.callExpression()` matchers with captured groups:
- `type`: Captured element type (Identifier, StringLiteral, or MemberExpression) [packages/webcrack/src/transforms/jsx.ts:21-27]().
- `props`: Captured props (ObjectExpression or NullLiteral) [packages/webcrack/src/transforms/jsx.ts:28]().
- `children`: Extracted from `path.node.arguments.slice(2)` [packages/webcrack/src/transforms/jsx.ts:86-88]().

Sources: [packages/webcrack/src/transforms/jsx.ts:21-48](), [packages/webcrack/src/transforms/jsx.ts:51-99]()

## New Runtime Transform (jsx-new.ts)

The `jsx-new` transform handles multiple invocation forms and pragma names defined in `DEFAULT_PRAGMA_CANDIDATES`.

**Supported Pragma Names**

```mermaid
graph LR
    DEFAULT_PRAGMA_CANDIDATES["DEFAULT_PRAGMA_CANDIDATES (packages/webcrack/src/transforms/jsx-new.ts:7-14)"]
    
    DEFAULT_PRAGMA_CANDIDATES --> jsx["jsx"]
    DEFAULT_PRAGMA_CANDIDATES --> jsxs["jsxs"]
    DEFAULT_PRAGMA_CANDIDATES --> _jsx["_jsx"]
    DEFAULT_PRAGMA_CANDIDATES --> _jsxs["_jsxs"]
    DEFAULT_PRAGMA_CANDIDATES --> jsxDEV["jsxDEV"]
    DEFAULT_PRAGMA_CANDIDATES --> jsxsDEV["jsxsDEV"]
```

**Call Expression Forms**

| Pattern | Code Example | Matcher Line |
|---------|-------------|--------------|
| Direct identifier | `jsx(type, props)` | [packages/webcrack/src/transforms/jsx-new.ts:47]() |
| Sequence expression | `(0, r.jsx)(type, props)` | [packages/webcrack/src/transforms/jsx-new.ts:48-51]() |
| Member expression | `r.jsx(type, props)` | [packages/webcrack/src/transforms/jsx-new.ts:52]() |

The `jsxMatcher` at [packages/webcrack/src/transforms/jsx-new.ts:45-55]() uses `m.or()` to match all three forms.

Sources: [packages/webcrack/src/transforms/jsx-new.ts:7-14](), [packages/webcrack/src/transforms/jsx-new.ts:43-55]()

## Transformation Pipeline

Both transforms follow the same visitor pattern, executing in the `CallExpression.exit()` phase.

**Visitor Execution Flow**

```mermaid
graph TD
    CallExpression["CallExpression:exit() visitor path"]
    
    CallExpression --> matchCheck{"Matcher.match()"}
    matchCheck -->|"no match"| return["return"]
    matchCheck -->|"match"| extractCaptures["Extract m.capture() values:<br/>type, props, children, key"]
    
    extractCaptures --> convertType["convertType(type)<br/>→ JSXIdentifier/JSXMemberExpression"]
    convertType --> renameCheck{"Lowercase component<br/>name conflict?"}
    renameCheck -->|"yes"| renameScope["path.scope.rename()"]
    renameCheck -->|"no"| convertAttrs["convertAttributes(props)"]
    renameScope --> convertAttrs
    
    convertAttrs --> convertChild["convertChildren(...)"]
    convertChild --> buildJSX["Build t.jsxElement or t.jsxFragment"]
    buildJSX --> replaceNode["path.replaceWith(jsxNode)"]
    replaceNode --> incrementChanges["this.changes++"]
```

Sources: [packages/webcrack/src/transforms/jsx.ts:51-99](), [packages/webcrack/src/transforms/jsx-new.ts:58-116]()

## Type Conversion

The `convertType()` function in both transforms maps AST expression types to JSX types.

**Type Mapping**

| Input Type | Input Example | Output Type | Output Example |
|------------|---------------|-------------|----------------|
| `t.StringLiteral` | `'div'` | `t.jsxIdentifier` | `div` |
| `t.Identifier` | `Component` | `t.jsxIdentifier` | `Component` |
| `t.MemberExpression` | `Component.Sub` | `t.jsxMemberExpression` | `Component.Sub` |

**Implementation**

```mermaid
graph TD
    convertTypeFn["convertType(type)"]
    
    convertTypeFn --> checkType{"type.type"}
    checkType -->|"Identifier"| returnJSXId["return t.jsxIdentifier(type.name)"]
    checkType -->|"StringLiteral"| returnJSXStr["return t.jsxIdentifier(type.value)"]
    checkType -->|"MemberExpression"| recurse["Recursively convert object<br/>and property"]
    recurse --> returnJSXMember["return t.jsxMemberExpression(object, property)"]
```

**Lowercase Component Renaming**

Components starting with lowercase letters are renamed to avoid HTML tag conflicts. The transform checks for a binding in scope and uses `path.scope.rename()` or `generateUid()`.

Sources: [packages/webcrack/src/transforms/jsx.ts:108-122](), [packages/webcrack/src/transforms/jsx-new.ts:126-140](), [packages/webcrack/src/transforms/jsx.ts:73-81](), [packages/webcrack/src/transforms/jsx-new.ts:76-84]()

## Attribute Conversion

The `convertAttributes()` function maps `ObjectExpression` properties to JSX attributes using pattern matching.

**convertAttributes() Logic**

```mermaid
graph TD
    convertAttrsFn["convertAttributes(object)"]
    
    convertAttrsFn --> flatMap["object.properties.flatMap()"]
    flatMap --> matchProp{"matcher.match(property)"}
    
    matchProp -->|"ObjectProperty"| checkChildren{"name === 'children'<br/>(jsx-new only)"}
    checkChildren -->|"yes"| skipProp["return []"]
    checkChildren -->|"no"| createAttr["t.jsxAttribute(name, value)"]
    
    matchProp -->|"SpreadElement"| createSpread["t.jsxSpreadAttribute(argument)"]
    matchProp -->|"other"| throwError["throw Error"]
    
    createAttr --> checkString{"value.type === 'StringLiteral'"}
    checkString -->|"yes"| checkSpecial{"Has special chars?<br/>/[\"\\\\]/"}
    checkSpecial -->|"yes"| wrapExpr["t.jsxExpressionContainer(value)"]
    checkSpecial -->|"no"| useString["use StringLiteral directly"]
    checkString -->|"no"| wrapExpr
```

**Property Matcher**

The matcher at [packages/webcrack/src/transforms/jsx.ts:134-137]() and [packages/webcrack/src/transforms/jsx-new.ts:152-155]() uses `m.objectProperty()` with captured name and value:
```javascript
m.objectProperty(
  m.or(m.identifier(name), m.stringLiteral(name)),
  value
)
```

Sources: [packages/webcrack/src/transforms/jsx.ts:129-159](), [packages/webcrack/src/transforms/jsx-new.ts:147-172]()

## Children Processing

Children handling differs between the two transforms based on call signature.

**Children Extraction**

| Transform | Children Source | Function |
|-----------|----------------|----------|
| `jsx` | `arguments.slice(2)` | `convertChildren(children)` at [packages/webcrack/src/transforms/jsx.ts:161-178]() |
| `jsx-new` | `props.children` property | `convertChildren(object, pragma)` at [packages/webcrack/src/transforms/jsx-new.ts:184-203]() |

**jsx-new Children Logic**

```mermaid
graph TD
    convertChildrenFn["convertChildren(object, pragma)"]
    
    convertChildrenFn --> findProp["Find 'children' property<br/>in ObjectExpression"]
    findProp --> notFound{"Property found?"}
    notFound -->|"no"| returnEmpty["return []"]
    notFound -->|"yes"| checkPragma{"pragma.includes('jsxs')"}
    
    checkPragma -->|"yes & ArrayExpression"| mapArray["children.elements.map(convertChild)"]
    checkPragma -->|"no"| singleChild["return [convertChild(children)]"]
```

**convertChild() Type Handling**

| Child Type | Output Type | Condition |
|-----------|-------------|-----------|
| `t.isJSXElement` | `t.JSXElement` | Already JSX |
| `t.isStringLiteral` | `t.jsxText` | No special chars: `/[{}<>\r\n]/` |
| `t.isStringLiteral` | `t.jsxExpressionContainer` | Has special chars |
| `t.isSpreadElement` | `t.jsxSpreadChild` | `jsx` only |
| Other expression | `t.jsxExpressionContainer` | Wrapped |

Sources: [packages/webcrack/src/transforms/jsx.ts:161-178](), [packages/webcrack/src/transforms/jsx-new.ts:184-218](), [packages/webcrack/src/transforms/jsx-new.ts:205-218]()

## Fragment Handling

Fragments are detected using `fragmentType` matcher (`constMemberExpression('React', 'Fragment')`).

**Fragment Conversion Logic**

```mermaid
graph TD
    detectFrag{"isFragment &&<br/>attributes.length === 0"}
    
    detectFrag -->|"yes"| shorthand["Build shorthand fragment:<br/>t.jsxOpeningFragment()<br/>t.jsxClosingFragment()<br/>t.jsxFragment()"]
    detectFrag -->|"no"| fullSyntax["Build full element:<br/>&lt;React.Fragment key={...}&gt;"]
    
    shorthand --> replace["path.replaceWith(fragment)"]
    fullSyntax --> replace
```

**Fragment Matchers**

| Transform | Matcher Location | Pattern |
|-----------|-----------------|---------|
| `jsx` | [packages/webcrack/src/transforms/jsx.ts:41-48]() | `React.createElement(React.Fragment, null, ...children)` |
| `jsx-new` | [packages/webcrack/src/transforms/jsx-new.ts:39]() | `constMemberExpression('React', 'Fragment')` |

The `jsx-new` transform checks `fragmentType.match(type.current)` at [packages/webcrack/src/transforms/jsx-new.ts:72]() before building the fragment.

Sources: [packages/webcrack/src/transforms/jsx.ts:53-66](), [packages/webcrack/src/transforms/jsx-new.ts:39](), [packages/webcrack/src/transforms/jsx-new.ts:72](), [packages/webcrack/src/transforms/jsx-new.ts:100-113]()

## Test Cases

The transforms are tested in [packages/webcrack/test/jsx.test.ts:1-91]() and [packages/webcrack/test/jsx-new.test.ts:1-101]().

**jsx Transform Test Coverage**

| Test Case | Input | Expected Output | Line |
|-----------|-------|-----------------|------|
| Tag name type | `React.createElement("div", null)` | `<div />` | [packages/webcrack/test/jsx.test.ts:7-10]() |
| Component type | `React.createElement(TodoList, null)` | `<TodoList />` | [packages/webcrack/test/jsx.test.ts:12-15]() |
| Nested member | `React.createElement(components.list.TodoList, null)` | `<components.list.TodoList />` | [packages/webcrack/test/jsx.test.ts:17-20]() |
| Rename lowercase | `function a(){} React.createElement(a, null)` | `function Component() {} <Component />` | [packages/webcrack/test/jsx.test.ts:22-27]() |
| Spread children | `React.createElement("div", null, ...children)` | `<div>{...children}</div>` | [packages/webcrack/test/jsx.test.ts:48-51]() |
| Fragment with key | `React.createElement(React.Fragment, { key: o })` | `<React.Fragment key={o} />` | [packages/webcrack/test/jsx.test.ts:63-66]() |

**jsx-new Transform Test Coverage**

| Test Case | Input | Expected Output | Line |
|-----------|-------|-----------------|------|
| Direct call | `jsx("div", {})` | `<div />` | [packages/webcrack/test/jsx-new.test.ts:7-8]() |
| Indirect call | `(0, r.jsx)("div", {})` | `<div />` | [packages/webcrack/test/jsx-new.test.ts:99-100]() |
| Member call | `r.jsxs(Foo, { bar: 1, children: [r.jsx(Child, {})] })` | `<Foo bar={1}><Child /></Foo>` | [packages/webcrack/test/jsx-new.test.ts:102-105]() |
| Component with key | `jsx("div", {}, "test")` | `<div key="test" />` | [packages/webcrack/test/jsx-new.test.ts:54-57]() |
| Escaped strings | `_jsx(Foo, { bar: 'a\\nbc' })` | `<Foo bar={'a\\\\nbc'} />` | [packages/webcrack/test/jsx-new.test.ts:84-97]() |

Sources: [packages/webcrack/test/jsx.test.ts:1-91](), [packages/webcrack/test/jsx-new.test.ts:1-105]()

## Integration with WebCrack Pipeline

The JSX transformation is part of WebCrack's transpilation stage, typically run after other transforms have simplified the code structure.

```mermaid
flowchart LR
    subgraph "WebCrack Pipeline"
        direction LR
        parsing["Parse to AST"] --> deobfuscate["Deobfuscate"]
        deobfuscate --> unminify["Unminify"]
        unminify --> transpilation["Transpilation"]
        transpilation --> jsxTransform["JSX Transformation"]
        jsxTransform --> generate["Generate Code"]
    end
```

The transformation is designed to be safe and robust, handling edge cases gracefully and preserving code semantics.

Sources: [packages/webcrack/src/transforms/jsx.ts:7-10](), [packages/webcrack/src/transforms/jsx-new.ts:20-23]()

## Technical Considerations

### Safety Tag

Both JSX transformers are tagged as `unsafe` [packages/webcrack/src/transforms/jsx.ts:9](), [packages/webcrack/src/transforms/jsx-new.ts:22](). This indicates they make assumptions about the code structure (like assuming certain global-looking variables like `jsx` actually refer to the React runtime).

### Scope Handling

The transformers require scope analysis (`scope: true`) to properly handle variable renaming for components with lowercase names or to avoid conflicts when generating new identifiers.

### Special Characters

Special handling is provided for string literals containing special characters (like quotes in attributes or braces in text) to ensure they are wrapped in `jsxExpressionContainer` where necessary to maintain valid JSX syntax [packages/webcrack/src/transforms/jsx-new.ts:174-182]().

Sources: [packages/webcrack/src/transforms/jsx.ts:9](), [packages/webcrack/src/transforms/jsx-new.ts:22](), [packages/webcrack/src/transforms/jsx-new.ts:174-182]()

---

# Page: Variable Mangling

# Variable Mangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/webcrack/src/deobfuscate/merge-object-assignments.ts](packages/webcrack/src/deobfuscate/merge-object-assignments.ts)
- [packages/webcrack/src/deobfuscate/test/merge-object-assignments.test.ts](packages/webcrack/src/deobfuscate/test/merge-object-assignments.test.ts)
- [packages/webcrack/src/transforms/mangle.ts](packages/webcrack/src/transforms/mangle.ts)
- [packages/webcrack/test/mangle.test.ts](packages/webcrack/test/mangle.test.ts)

</details>



## Purpose and Scope

Variable mangling in webcrack refers to the process of intelligently renaming identifiers in deobfuscated JavaScript code to improve readability. When dealing with obfuscated code, variables are often given meaningless names like `_0x12ab34` or single letters like `a`, `b`, `c`. The `mangle` transform converts these cryptic names into more descriptive identifiers based on their usage patterns, initial values, and context. Additionally, related transforms like `merge-object-assignments` optimize object structures by consolidating separate property assignments back into literal object initializations.

Sources: [packages/webcrack/src/transforms/mangle.ts:7-9](), [packages/webcrack/test/mangle.test.ts:7-57](), [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:7-18]()

## Integration in WebCrack Pipeline

Variable mangling and object assignment merging are applied during the deobfuscation and unminification phases of the webcrack processing pipeline.

### Deobfuscation Pipeline Flow

```mermaid
flowchart LR
    Input["ObfuscatedJS"] --> Parse["ParseToAST"]
    Parse --> Deobfuscate["Deobfuscate"]
    Deobfuscate --> MergeObjects["merge-object-assignments"]
    MergeObjects --> Unminify["Unminify"]
    Unminify --> Mangle["mangle"]
    Mangle --> Generate["GenerateCode"]
    Generate --> Output["ReadableJS"]
```

Sources: [packages/webcrack/src/transforms/mangle.ts:7-32](), [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:19-23]()

## How Variable Mangling Works

WebCrack's variable mangling is implemented as a transform that traverses the AST (Abstract Syntax Tree). It analyzes `BindingIdentifier` nodes and their associated scopes to determine appropriate new names using `inferName` [packages/webcrack/src/transforms/mangle.ts:11-31]().

### Core Implementation

The `mangle` transform uses a visitor targeting `BindingIdentifier`. It filters out identifiers that shouldn't be touched (like imports or object properties) and then uses `inferName` to calculate a new identifier via `renameFast` [packages/webcrack/src/transforms/mangle.ts:11-31](), [packages/webcrack/src/transforms/mangle.ts:39-67](), [packages/webcrack/src/ast-utils/index.ts:4-4]().

```mermaid
sequenceDiagram
    participant AST as "BabelAST"
    participant Mangle as "mangle.ts"
    participant Infer as "inferName()"
    participant Rename as "renameFast()"
    
    AST->>Mangle: "VisitBindingIdentifier"
    Mangle->>Mangle: "CheckNodeFilters"
    Mangle->>Infer: "inferName(path)"
    Infer->>Infer: "generateExpressionName(init)"
    Infer->>Mangle: "ReturnSuggestedName"
    Mangle->>Rename: "renameFast(binding, suggestedName)"
    Rename->>AST: "UpdateReferences"
```

Sources: [packages/webcrack/src/transforms/mangle.ts:11-31](), [packages/webcrack/src/transforms/mangle.ts:39-67](), [packages/webcrack/src/ast-utils/index.ts:4-4]()

## Naming Conventions and Name Inference

The system uses an intelligent prefix-based naming convention to create meaningful variable names based on the variable's context and initial value.

### Name Inference Logic (`inferName`)

The `inferName` function analyzes the parent node of the identifier to determine the best name [packages/webcrack/src/transforms/mangle.ts:39-67]().

```mermaid
flowchart TD
    Start["BindingIdentifier"] --> Context{"ParentType?"}
    
    Context -->|"ClassDeclaration"| Class["Name: C"]
    Context -->|"FunctionDeclaration"| Function["Name: f"]
    Context -->|"params"| Param["Name: p"]
    Context -->|"CatchClause"| Error["Name: e"]
    Context -->|"VariableDeclarator"| ValueType{"ValueInit?"}
    Context -->|"ArrayPattern"| ArrayPat["Name: v"]
    
    ValueType -->|"require('module')"| Module["Name: moduleName"]
    ValueType -->|"FunctionExpression"| VF["Name: vF"]
    ValueType -->|"ClassExpression"| VC["Name: vC"]
    ValueType -->|"NumericLiteral"| VLN["Name: vLN{value}"]
    ValueType -->|"StringLiteral"| VLS["Name: vLS{titleCase}"]
    ValueType -->|"ObjectExpression"| VO["Name: vO"]
    ValueType -->|"ArrayExpression"| VA["Name: vA"]
    ValueType -->|"Identifier: exports"| VExports["Name: vExports"]
```

Sources: [packages/webcrack/src/transforms/mangle.ts:39-67](), [packages/webcrack/src/transforms/mangle.ts:69-97]()

### Prefix System

webcrack uses a set of prefixes to indicate the type or context of a variable [packages/webcrack/src/transforms/mangle.ts:39-97](), [packages/webcrack/test/mangle.test.ts:7-57]().

| Prefix | Meaning | Example |
| :--- | :--- | :--- |
| `v` | Generic variable | `v`, `vExports` |
| `vLN` | Numeric literal value | `vLN100` (for `let x = 100`) |
| `vLS` | String literal value | `vLSHelloWorld` (for `"hello world"`) |
| `vA` | Array | `vA` (for `[]`) |
| `vO` | Object | `vO` (for `{}`) |
| `vF` | Function | `vF` (for function expressions) |
| `vC` | Class | `vC` (for class expressions) |
| `f` | Function declaration | `f` |
| `C` | Class declaration | `C` |
| `p` | Function parameter | `p`, `p2`, `p3` |
| `e` | Catch error variable | `e` |

Sources: [packages/webcrack/src/transforms/mangle.ts:39-97](), [packages/webcrack/test/mangle.test.ts:7-57]()

## Special Cases

### Module Imports
When a variable is assigned from a `require()` call, webcrack extracts the module name from the string literal [packages/webcrack/src/transforms/mangle.ts:34-37](), [packages/webcrack/test/mangle.test.ts:18-27]().
- `const x = require("fs")` becomes `const fs = require("fs")`.
- `const y = require("node:fs")` becomes `const nodeFs = require("node:fs")`.

Sources: [packages/webcrack/src/transforms/mangle.ts:34-37](), [packages/webcrack/test/mangle.test.ts:18-27]()

### String and Number Handling
For string literals, the string is converted to `TitleCase` and truncated to 20 characters, stripping non-alphanumeric characters [packages/webcrack/src/transforms/mangle.ts:88-89](), [packages/webcrack/src/transforms/mangle.ts:99-103](), [packages/webcrack/test/mangle.test.ts:43-49]().
- `let x = "foo-bar-🗿-ä"` becomes `let vLSFoobar = "foo-bar-🗿-ä"`.

Sources: [packages/webcrack/src/transforms/mangle.ts:88-89](), [packages/webcrack/src/transforms/mangle.ts:99-103](), [packages/webcrack/test/mangle.test.ts:43-49]()

### Export Preservation
Variables that are part of an `ExportNamedDeclaration` are ignored to prevent breaking the public API of the module [packages/webcrack/src/transforms/mangle.ts:22-25](), [packages/webcrack/test/mangle.test.ts:59-62]().
- `export const x = 1;` remains `export const x = 1;`.

Sources: [packages/webcrack/src/transforms/mangle.ts:22-25](), [packages/webcrack/test/mangle.test.ts:59-62]()

### Configuration & Matcher Modes
The `mangle` transform accepts a `match` predicate function in its visitor, enabling selective mangling [packages/webcrack/src/transforms/mangle.ts:11-18](), [packages/webcrack/test/mangle.test.ts:64-75]().
1. **Off**: The transform is not applied.
2. **All**: The default predicate `() => true` is used.
3. **Custom/Regex**: A user can provide a predicate, such as `(id) => id.startsWith('_0x')`, to only rename obfuscated identifiers while keeping human-written names intact.

Sources: [packages/webcrack/src/transforms/mangle.ts:11-18](), [packages/webcrack/test/mangle.test.ts:64-75]()

## Object Assignment Merging (`merge-object-assignments`)

Closely related to variable restructuring and cleanup is the `merge-object-assignments` transform [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:7-18](). Obfuscators and minifiers frequently separate object declarations from their property assignments:

```js
const obj = {};
obj.foo = 'bar';
```

The `merge-object-assignments` transform consolidates these patterns into a single object literal:

```js
const obj = { foo: 'bar' };
```

### Safety Checks and Inlining
To ensure code correctness, `merge-object-assignments` performs several verification checks:
- **Circular References**: Prevents merging when an assignment references the object itself (e.g., `obj.foo = obj`) or calls functions that could introduce scope hazards [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:98-105]().
- **Repeated References**: Avoids inlining objects into loops, functions, or methods where multiple evaluations would instantiate duplicate objects [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:123-127]().
- **Inlineability**: Ensures properties consist of safe literals, arrays, or objects [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:133-141]().

Sources: [packages/webcrack/src/deobfuscate/merge-object-assignments.ts:7-141](), [packages/webcrack/src/deobfuscate/test/merge-object-assignments.test.ts:1-203]()

---

# Page: AST Utilities

# AST Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [packages/webcrack/src/ast-utils/generator.ts](packages/webcrack/src/ast-utils/generator.ts)
- [packages/webcrack/src/ast-utils/inline.ts](packages/webcrack/src/ast-utils/inline.ts)
- [packages/webcrack/src/ast-utils/matcher.ts](packages/webcrack/src/ast-utils/matcher.ts)
- [packages/webcrack/src/ast-utils/matchers.d.ts](packages/webcrack/src/ast-utils/matchers.d.ts)
- [packages/webcrack/src/ast-utils/rename.ts](packages/webcrack/src/ast-utils/rename.ts)
- [packages/webcrack/src/ast-utils/scope.ts](packages/webcrack/src/ast-utils/scope.ts)
- [packages/webcrack/src/ast-utils/test/inline.test.ts](packages/webcrack/src/ast-utils/test/inline.test.ts)
- [packages/webcrack/src/ast-utils/test/rename.test.ts](packages/webcrack/src/ast-utils/test/rename.test.ts)
- [packages/webcrack/src/deobfuscate/debug-protection.ts](packages/webcrack/src/deobfuscate/debug-protection.ts)
- [packages/webcrack/src/deobfuscate/inline-decoder-wrappers.ts](packages/webcrack/src/deobfuscate/inline-decoder-wrappers.ts)

</details>



## Purpose and Scope

The AST Utilities module provides a collection of specialized functions and matchers for manipulating JavaScript Abstract Syntax Trees (ASTs). These utilities form the foundation of webcrack's deobfuscation and unminification capabilities, enabling pattern matching, code transformation, and scope management. This module abstracts complex Babel operations into reusable functions for inlining, renaming, and identifying specific code patterns.

Sources: [packages/webcrack/src/ast-utils/inline.ts:1-171](), [packages/webcrack/src/ast-utils/matcher.ts:1-221](), [packages/webcrack/src/ast-utils/rename.ts:1-81]()

## Architecture Overview

The AST Utilities module consists of several functional areas that work together to support webcrack's transformation pipeline:

```mermaid
flowchart TD
    subgraph "AST Utilities"
        direction LR
        
        subgraph "Matchers [matcher.ts]"
            constMemberExpression["constMemberExpression"]
            truthyMatcher["truthyMatcher"]
            safeLiteral["safeLiteral"]
            findParent["findParent"]
        end
        
        subgraph "Inlining [inline.ts]"
            inlineVariable["inlineVariable"]
            inlineArrayElements["inlineArrayElements"]
            inlineObjectProperties["inlineObjectProperties"]
            inlineFunctionCall["inlineFunctionCall"]
        end
        
        subgraph "Scope & Renaming [rename.ts, scope.ts]"
            renameFast["renameFast"]
            renameParameters["renameParameters"]
            generateUid["generateUid"]
        end
    end
    
    BabelTraverse["@babel/traverse"] --> Matchers
    BabelTypes["@babel/types"] --> Matchers
    CodemodMatchers["@codemod/matchers"] --> Matchers
    
    Matchers --> Inlining
    Scope_Renaming --> Inlining
    
    DeobfuscateModule["Deobfuscation"] --> Matchers
    DeobfuscateModule --> Inlining
    DeobfuscateModule --> Scope_Renaming
```

Sources: [packages/webcrack/src/ast-utils/inline.ts:1-7](), [packages/webcrack/src/ast-utils/matcher.ts:1-4](), [packages/webcrack/src/ast-utils/rename.ts:1-5](), [packages/webcrack/src/ast-utils/scope.ts:1-2]()

## Matchers

The matcher utilities provide an extensive set of pattern matchers built on top of `@codemod/matchers` to identify specific JavaScript syntax patterns.

### Key Matcher Functions

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `safeLiteral` | Matches literals without side effects | Excludes template literals with expressions [packages/webcrack/src/ast-utils/matcher.ts:8-12]() |
| `infiniteLoop` | Matches loop structures | Supports `for(;;)`, `for(;true;)`, and `while(true)` [packages/webcrack/src/ast-utils/matcher.ts:14-22]() |
| `constMemberExpression` | Matches property access | Handles both `obj.prop` and `obj["prop"]` [packages/webcrack/src/ast-utils/matcher.ts:71-80]() |
| `anonymousFunction` | Matches function expressions | Includes `function(){}` and `() => {}` [packages/webcrack/src/ast-utils/matcher.ts:39-53]() |
| `truthyMatcher` | Matches truthy values | Matches `true`, `!0`, or `[]` [packages/webcrack/src/ast-utils/matcher.ts:99-99]() |

### Utility Functions for AST Traversal

```mermaid
sequenceDiagram
    participant User as "Transformation Logic"
    participant NodePath as "Babel NodePath"
    participant Matcher as "Matcher Instance"
    
    User->>NodePath: findParent(path, matcher)
    loop Walk Up Tree
        NodePath->>Matcher: match(node)
        alt is Match
            Matcher-->>User: return NodePath<T>
        else no Match
            NodePath->>NodePath: parentPath
        end
    end
```

- `findParent`: Starting at the parent path, returns the first `NodePath` that matches the provided matcher [packages/webcrack/src/ast-utils/matcher.ts:106-113]().
- `findPath`: Similar to `findParent`, but includes the starting node in the search [packages/webcrack/src/ast-utils/matcher.ts:120-125]().
- `isReadonlyObject`: Validates if an object binding is only used for property reads, ensuring it's not mutated via assignments, updates, or deletions [packages/webcrack/src/ast-utils/matcher.ts:153-196]().

Sources: [packages/webcrack/src/ast-utils/matcher.ts:106-220]()

## Inlining Utilities

Inlining utilities replace variable or function references with their actual values/bodies to simplify code structure.

### Variable and Collection Inlining

- `inlineVariable`: Replaces references with the initializer. If `unsafeAssignments` is true, it tracks `constantViolations` and inlines the nearest preceding assignment for each reference [packages/webcrack/src/ast-utils/inline.ts:18-64]().
- `inlineArrayElements`: Maps numeric property access on an array variable to the specific element in the `ArrayExpression` [packages/webcrack/src/ast-utils/inline.ts:72-83]().
- `inlineObjectProperties`: Maps property access on an object variable to its `ObjectExpression` values, provided all references are valid property lookups [packages/webcrack/src/ast-utils/inline.ts:85-118]().

### Function Inlining

Function inlining is critical for reversing control flow flattening and alias wrappers:

- `inlineFunctionCall`: Replaces a `CallExpression` with the body of the function. It handles argument mapping and supports rest elements by slicing the arguments list [packages/webcrack/src/ast-utils/inline.ts:128-163]().
- `inlineFunctionAliases`: Detects "wrapper" functions that simply return a call to another function (like a string decoder) and inlines them recursively [packages/webcrack/src/ast-utils/inline.ts:171-212]().

Sources: [packages/webcrack/src/ast-utils/inline.ts:18-212](), [packages/webcrack/src/ast-utils/test/inline.test.ts:12-154]()

## Scope and Renaming

Webcrack provides high-performance alternatives to standard Babel scope methods for renaming and ID generation.

### Renaming Operations

- `renameFast`: Directly updates the `name` property of identifiers in `referencePaths` and `constantViolations`. It performs manual scope binding updates via `removeOwnBinding` and direct assignment to `scope.bindings` to avoid the overhead of full Babel re-crawls [packages/webcrack/src/ast-utils/rename.ts:7-70]().
- `renameParameters`: Iterates through function parameters and applies `renameFast` to each [packages/webcrack/src/ast-utils/rename.ts:72-81]().

### Scope Management

- `generateUid`: Generates a unique identifier within a scope. Unlike Babel's default `generateUid`, it allows custom base names without mandatory underscore prefixes and checks for conflicts against labels, bindings, globals, and existing references [packages/webcrack/src/ast-utils/scope.ts:7-24]().

Sources: [packages/webcrack/src/ast-utils/rename.ts:7-81](), [packages/webcrack/src/ast-utils/scope.ts:7-24](), [packages/webcrack/src/ast-utils/test/rename.test.ts:6-101]()

## Code Generation Utilities

The `generator.ts` file provides wrappers around `@babel/generator` for producing code strings from AST nodes.

- `generate`: A standard wrapper using default options (e.g., `minimal` jsesc options) [packages/webcrack/src/ast-utils/generator.ts:7-12]().
- `codePreview`: Produces a minified string representation of a node, truncated with ellipses if it exceeds 100 characters, used primarily for error messages and debugging [packages/webcrack/src/ast-utils/generator.ts:14-24]().

Sources: [packages/webcrack/src/ast-utils/generator.ts:1-24]()

---

# Page: Bundle Unpacking

# Bundle Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/docs/src/guide/introduction.md](apps/docs/src/guide/introduction.md)
- [apps/playground/vite.config.ts](apps/playground/vite.config.ts)
- [packages/webcrack/src/ast-utils/test/matcher.test.ts](packages/webcrack/src/ast-utils/test/matcher.test.ts)
- [packages/webcrack/src/deobfuscate/array-rotator.ts](packages/webcrack/src/deobfuscate/array-rotator.ts)
- [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts](packages/webcrack/src/deobfuscate/inline-decoded-strings.ts)
- [packages/webcrack/src/deobfuscate/self-defending.ts](packages/webcrack/src/deobfuscate/self-defending.ts)
- [packages/webcrack/src/unminify/transforms/computed-properties.ts](packages/webcrack/src/unminify/transforms/computed-properties.ts)
- [packages/webcrack/src/unpack/browserify/index.ts](packages/webcrack/src/unpack/browserify/index.ts)
- [packages/webcrack/src/unpack/bundle.ts](packages/webcrack/src/unpack/bundle.ts)
- [packages/webcrack/src/unpack/index.ts](packages/webcrack/src/unpack/index.ts)
- [packages/webcrack/src/unpack/module.ts](packages/webcrack/src/unpack/module.ts)
- [packages/webcrack/src/unpack/path.ts](packages/webcrack/src/unpack/path.ts)
- [packages/webcrack/src/unpack/test/samples/browserify-cocos2d.js](packages/webcrack/src/unpack/test/samples/browserify-cocos2d.js)
- [packages/webcrack/src/unpack/test/samples/browserify-cocos2d.js.snap](packages/webcrack/src/unpack/test/samples/browserify-cocos2d.js.snap)
- [packages/webcrack/src/unpack/test/samples/webpack-5-method.js](packages/webcrack/src/unpack/test/samples/webpack-5-method.js)
- [packages/webcrack/src/unpack/test/samples/webpack-5-method.js.snap](packages/webcrack/src/unpack/test/samples/webpack-5-method.js.snap)
- [packages/webcrack/src/unpack/test/samples/webpack-path-traversal.js.snap](packages/webcrack/src/unpack/test/samples/webpack-path-traversal.js.snap)
- [packages/webcrack/src/unpack/webpack/common-matchers.ts](packages/webcrack/src/unpack/webpack/common-matchers.ts)
- [packages/webcrack/src/unpack/webpack/esm.ts](packages/webcrack/src/unpack/webpack/esm.ts)
- [packages/webcrack/src/unpack/webpack/unpack-webpack-4.ts](packages/webcrack/src/unpack/webpack/unpack-webpack-4.ts)
- [packages/webcrack/src/unpack/webpack/unpack-webpack-5.ts](packages/webcrack/src/unpack/webpack/unpack-webpack-5.ts)

</details>



Bundle unpacking is the process of extracting individual JavaScript modules from bundled code produced by bundlers like webpack and Browserify. This system identifies module boundaries, extracts their source code, determines dependencies between modules, and writes each module to a separate file with appropriate paths.

## Purpose and Scope

The bundle unpacking system handles two primary bundler formats:

- **webpack**: Detects and extracts modules from webpack's IIFE-based, chunk-based, or method-based bundle structures [packages/webcrack/src/unpack/webpack/unpack-webpack-4.ts:18-24](), [packages/webcrack/src/unpack/webpack/unpack-webpack-5.ts:19-26](), [packages/webcrack/src/unpack/test/samples/webpack-5-method.js:3-34]().
- **Browserify**: Detects and extracts modules from Browserify's array/object-based bundle structure [packages/webcrack/src/unpack/browserify/index.ts:47-73]().

After extraction, each module is written as a separate file, enabling developers to navigate and modify individual modules rather than working with a single monolithic bundle.

Sources: [packages/webcrack/src/unpack/index.ts:13-34](), [packages/webcrack/src/unpack/bundle.ts:55-84]()

## Bundle Detection and Extraction Flow

The `unpackAST` function acts as the entry point for the unpacking logic, merging visitors from different bundler implementations.

```mermaid
graph TB
    AST["t.Node (AST)"]
    unpackAST["unpackAST(ast, mappings)<br/>packages/webcrack/src/unpack/index.ts:13"]
    
    subgraph Visitors ["Bundler Visitors"]
        webpack4["unpackWebpack4.visitor()"]
        webpack5["unpackWebpack5.visitor()"]
        webpackChunk["unpackWebpackChunk.visitor()"]
        browserify["unpackBrowserify.visitor()"]
    end
    
    traverse["traverse(ast, visitor, undefined, {changes: 0})<br/>packages/webcrack/src/unpack/index.ts:24"]
    
    applyMappings["Bundle.applyMappings(mappings)<br/>packages/webcrack/src/unpack/bundle.ts:21"]
    applyTransforms["Bundle.applyTransforms()<br/>packages/webcrack/src/unpack/bundle.ts:86"]
    
    bundleObj["Bundle<br/>packages/webcrack/src/unpack/bundle.ts:6"]
    
    AST --> unpackAST
    unpackAST --> traverse
    traverse --> Visitors
    Visitors --> applyMappings
    applyMappings --> applyTransforms
    applyTransforms --> bundleObj
```

**Flow Description**: The `unpackAST` function [packages/webcrack/src/unpack/index.ts:13-34]() merges visitors for Webpack 4, Webpack 5, Webpack Chunks, and Browserify. It traverses the AST to find a matching bundle pattern. If a bundle is found, it populates a `Bundle` object, applies user-provided path mappings, and executes bundler-specific transforms.

Sources: [packages/webcrack/src/unpack/index.ts:13-34](), [packages/webcrack/src/unpack/bundle.ts:21-49]()

## Core Entities and Implementation

The system uses a class-based hierarchy to represent the extracted code.

```mermaid
classDiagram
    class Bundle {
        +string type
        +string entryId
        +Map~string, Module~ modules
        +applyMappings(mappings: Record)
        +save(path: string)
        +applyTransforms()
    }
    class Module {
        +string id
        +boolean isEntry
        +string path
        +t.File ast
        +regenerateCode() string
        +get code() string
        +set code(code: string)
    }
    class WebpackBundle {
        +type: 'webpack'
    }
    class BrowserifyBundle {
        +type: 'browserify'
    }
    Bundle <|-- WebpackBundle
    Bundle <|-- BrowserifyBundle
    Bundle "1" *-- "many" Module : modules
```

### Bundle Class
The `Bundle` class [packages/webcrack/src/unpack/bundle.ts:6-87]() stores the detected modules and the entry point ID (`entryId`). It provides the `save` method which handles directory creation and file writing using `node:fs/promises` [packages/webcrack/src/unpack/bundle.ts:55-84]().

### Module Class
The `Module` class [packages/webcrack/src/unpack/module.ts:4-36]() wraps the Babel AST (`ast`) for a single module. It lazily generates code from the AST using the `regenerateCode` method [packages/webcrack/src/unpack/module.ts:24-27]() and caches it in a private `#code` field. By default, modules are assigned a path based on their ID (e.g., `./1.js`) or `./index.js` if they are the entry point [packages/webcrack/src/unpack/module.ts:18]().

Sources: [packages/webcrack/src/unpack/bundle.ts:6-19](), [packages/webcrack/src/unpack/module.ts:4-36]()

## Path Mapping System

Users can provide custom mappings to rename modules based on their content. The `applyMappings` method iterates through all extracted modules and checks if any user-provided `@codemod/matchers` match the module's AST [packages/webcrack/src/unpack/bundle.ts:21-49]().

```mermaid
graph LR
    module["Module.ast"]
    mappings["mappings: Record<string, m.Matcher>"]
    
    traverse["traverse(module.ast)<br/>packages/webcrack/src/unpack/bundle.ts:28"]
    match["Matcher.match(path.node)<br/>packages/webcrack/src/unpack/bundle.ts:31"]
    
    updatePath["module.path = resolvedPath<br/>packages/webcrack/src/unpack/bundle.ts:40"]
    
    module --> traverse
    mappings --> match
    traverse --> match
    match -- "Match Found" --> updatePath
```

**Path Resolution Rules**:
- If the mapping path starts with `./`, it is used as-is [packages/webcrack/src/unpack/bundle.ts:37-38]().
- Otherwise, it is prefixed with `node_modules/` [packages/webcrack/src/unpack/bundle.ts:39]().

Sources: [packages/webcrack/src/unpack/bundle.ts:21-49]()

## Bundler-Specific Detection

### Webpack Detection
Webpack detection relies on identifying the `__webpack_require__` function and the modules container (either an Array or Object) using utility functions defined in common matchers [packages/webcrack/src/unpack/webpack/common-matchers.ts:21-95]().
- **WebpackRequire Function Matcher**: `webpackRequireFunctionMatcher()` matches `function __webpack_require__(moduleId)` and extracts the container identifier [packages/webcrack/src/unpack/webpack/common-matchers.ts:22-59]().
- **Modules Container Matcher**: `modulesContainerMatcher()` matches module arrays `[,,function(module, exports, require){...}]` or module objects `{0: function(module, exports, require){...}}` [packages/webcrack/src/unpack/webpack/common-matchers.ts:66-95]().
- **Module Function Extraction**: `getModuleFunctions()` maps module IDs to their corresponding function AST node paths [packages/webcrack/src/unpack/webpack/common-matchers.ts:101-134]().

### Browserify Detection
Browserify is detected by looking for its signature IIFE structure: `(function(files, cache, entryIds) {...})({ ...modules... }, {}, [entryId])` [packages/webcrack/src/unpack/browserify/index.ts:47-73](). It parses the dependency tree via `resolveDependencyTree()` to correctly establish relative paths across nested modules [packages/webcrack/src/unpack/browserify/index.ts:126](), [packages/webcrack/src/unpack/path.ts:17-42]().

Sources: [packages/webcrack/src/unpack/webpack/common-matchers.ts:21-134](), [packages/webcrack/src/unpack/browserify/index.ts:47-73](), [packages/webcrack/src/unpack/path.ts:17-42]()

## Output Directory Structure

When `Bundle.save(path)` is called, it generates the following output layout on disk:

| File/Folder | Description |
| :--- | :--- |
| `bundle.json` | Metadata containing bundle type, entry ID, and module list [packages/webcrack/src/unpack/bundle.ts:56-72](). |
| `index.js` | The entry point module (default path for `isEntry`) [packages/webcrack/src/unpack/module.ts:18](). |
| `[id].js` | Individual modules named by their ID [packages/webcrack/src/unpack/module.ts:18](). |
| `node_modules/` | External dependencies identified via mappings [packages/webcrack/src/unpack/bundle.ts:39](). |

### Path Traversal Protection
The `save` method includes a security check to prevent path traversal attacks. It verifies that the normalized module path remains within the intended output directory by ensuring `relative(path, modulePath)` does not start with `..` [packages/webcrack/src/unpack/bundle.ts:76-79]().

Sources: [packages/webcrack/src/unpack/bundle.ts:55-84]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/guide/api.md](apps/docs/src/guide/api.md)
- [apps/docs/src/guide/cli.md](apps/docs/src/guide/cli.md)
- [apps/docs/src/guide/common-errors.md](apps/docs/src/guide/common-errors.md)
- [packages/webcrack/src/plugin.ts](packages/webcrack/src/plugin.ts)
- [packages/webcrack/test/plugins.test.ts](packages/webcrack/test/plugins.test.ts)

</details>



This document describes the three primary ways users can interact with webcrack: the Command Line Interface (CLI), the Programmatic API, and the Web Playground. Each interface provides access to the same underlying deobfuscation engine but is optimized for different use cases and workflows.

For detailed information about the core processing pipeline that all interfaces utilize, see [Architecture](#2). For information about extending webcrack's functionality, see [Plugin System](#2.4).

## Interface Overview

webcrack provides three distinct user interfaces, each designed for specific use cases:

| Interface | Use Case | Entry Point | Output Format | Execution Environment |
|-----------|----------|-------------|---------------|----------------------|
| **CLI** | Batch processing, automation, CI/CD pipelines | [apps/docs/src/guide/cli.md:1-60]() | stdout or file system | Node.js |
| **API** | Programmatic integration, custom tooling | [apps/docs/src/guide/api.md:36-51]() | `WebcrackResult` object | Node.js or Browser |
| **Playground** | Interactive exploration, quick testing | [apps/docs/src/guide/api.md:95-130]() | Monaco editor, file downloads | Browser |

All three interfaces share the same core processing pipeline but differ in how they accept input and handle execution context (e.g., sandboxing).

**Sources:** [apps/docs/src/guide/cli.md:1-60](), [apps/docs/src/guide/api.md:36-130]()

## System Architecture

The following diagram shows how each interface connects to the `webcrack` core library and the flow of data through the system:

### Data Flow and Code Entity Mapping

```mermaid
graph TB
    subgraph "User Input Layer"
        CLI_INPUT["CLI Entry<br/>packages/webcrack/src/cli.ts<br/>readStdin() / readFile()"]
        API_INPUT["API Entry<br/>packages/webcrack/src/index.ts<br/>webcrack()"]
        PLAYGROUND_INPUT["Playground Entry<br/>apps/playground/src/webcrack.worker.ts<br/>Worker Thread"]
    end
    
    subgraph "Configuration"
        CLI_OPTS["CLI Options<br/>Commander flags<br/>-o, -f, -m, --no-jsx"]
        API_OPTS["Options Interface<br/>apps/docs/src/guide/api.md:71-81<br/>jsx, unpack, mangle, etc."]
    end
    
    subgraph "Core Processing"
        WEBCRACK_CORE["webcrack() function<br/>apps/docs/src/guide/api.md:36<br/>Pipeline stages loop"]
        SANDBOX["Sandbox Execution<br/>createNodeSandbox()<br/>createBrowserSandbox()"]
    end
    
    subgraph "Output Layer"
        CLI_OUTPUT["CLI Output<br/>stdout / result.save()"]
        API_OUTPUT["WebcrackResult<br/>apps/docs/src/guide/api.md:56-65<br/>{code, bundle, save()}"]
        PLAYGROUND_OUTPUT["Playground UI<br/>Monaco Editor<br/>FileTree.tsx"]
    end
    
    CLI_INPUT --> CLI_OPTS
    API_INPUT --> API_OPTS
    CLI_OPTS --> WEBCRACK_CORE
    API_OPTS --> WEBCRACK_CORE
    PLAYGROUND_INPUT --> WEBCRACK_CORE
    
    WEBCRACK_CORE <--> SANDBOX
    
    WEBCRACK_CORE --> CLI_OUTPUT
    WEBCRACK_CORE --> API_OUTPUT
    WEBCRACK_CORE --> PLAYGROUND_OUTPUT
```

**Sources:** [apps/docs/src/guide/api.md:36-81](), [apps/docs/src/guide/cli.md:21-68]()

## Command Line Interface

The CLI provides a command-line tool for batch processing and automation. It is implemented using the `commander` library to handle arguments [apps/docs/src/guide/cli.md:21-37]().

### Key Features
- **Input Flexibility**: Accepts code via file path or `stdin` [apps/docs/src/guide/cli.md:39-45]().
- **Output Management**: Can write the main deobfuscated code to `stdout` or use the `-o` flag to save an entire unpacked bundle to a directory [apps/docs/src/guide/cli.md:47-68]().
- **Safety**: Includes a `--force` flag to prevent accidental overwriting of output directories [apps/docs/src/guide/cli.md:29-30]().

For detailed CLI usage, options, input/output handling, and example commands, see [Command Line Interface](#4.1).

**Sources:** [apps/docs/src/guide/cli.md:21-37]()

## Programmatic API

The programmatic API allows developers to integrate webcrack into their own applications. The primary entry point is the `webcrack` function exported from the core package [apps/docs/src/guide/api.md:36-40]().

### Key Interfaces

```mermaid
classDiagram
    class Options {
        +boolean jsx
        +boolean unpack
        +boolean deobfuscate
        +boolean unminify
        +boolean|function mangle
        +Object plugins
        +function sandbox
    }
    class WebcrackResult {
        +string code
        +Bundle bundle
        +save(path) Promise
    }
    class webcrack {
        <<function>>
        webcrack(code, options) WebcrackResult
    }
    webcrack ..> Options : accepts
    webcrack ..> WebcrackResult : returns
```

### Usage Pattern
```javascript
import { webcrack } from 'webcrack';
const result = await webcrack('const a = 1+1;');
console.log(result.code); // 'const a = 2;'
```

The API supports advanced features like custom `mappings` for module renaming and `plugins` for hooking into specific pipeline stages [apps/docs/src/guide/api.md:142-190](). For complete API documentation including the `webcrack` function signature, `Options` interface, and `WebcrackResult` interface, see [Programmatic API](#4.2).

**Sources:** [apps/docs/src/guide/api.md:36-190]()

## Web Playground

The playground is a browser-based application built with Solid.js. It allows users to paste code and see deobfuscated results instantly.

### Architecture Components
- **Worker-based Processing**: To prevent UI freezing, `webcrack` runs in a web worker [apps/docs/src/guide/api.md:97-128]().
- **Monaco Editor**: Provides a high-performance code editing experience [apps/docs/src/guide/api.md:113-114]().
- **File Tree**: Visualizes the structure of unpacked bundles using file tree components [apps/docs/src/guide/api.md:113-114]().
- **Browser Sandbox**: Uses a specialized `sandbox` implementation to safely execute string array decoders in the browser environment [apps/docs/src/guide/api.md:97-129]().

For details on the playground application architecture, Monaco editor integration, `DeobfuscateContext`, workspace persistence (IndexedDB), settings/theme hooks, and file operations, see [Web Playground](#4.3).

**Sources:** [apps/docs/src/guide/api.md:97-130]()

## Troubleshooting Common Interface Issues

| Issue | Interface | Cause | Solution |
|-------|-----------|-------|----------|
| `isolated-vm` error | CLI / API (Node) | Incompatible Node.js version | Use Node 20+ or `--no-node-snapshot` [apps/docs/src/guide/common-errors.md:3-37]() |
| `Cannot Find Module` | CLI / API (pnpm) | pnpm 10 skips postinstall build | Re-run with `--allow-build=isolated-vm --force` [apps/docs/src/guide/common-errors.md:39-46]() |
| `__DECODE_0__` | All | Deobfuscator failed | String array decoding failed; check sandbox [apps/docs/src/guide/common-errors.md:71-76]() |
| Out of Memory | CLI / API | Large bundles | Increase `--max-old-space-size` [apps/docs/src/guide/common-errors.md:47-69]() |

**Sources:** [apps/docs/src/guide/common-errors.md:1-76]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/guide/api.md](apps/docs/src/guide/api.md)
- [apps/docs/src/guide/cli.md](apps/docs/src/guide/cli.md)
- [apps/docs/src/guide/common-errors.md](apps/docs/src/guide/common-errors.md)
- [apps/playground/src/components/FileTree.tsx](apps/playground/src/components/FileTree.tsx)
- [packages/webcrack/src/cli-wrapper.js](packages/webcrack/src/cli-wrapper.js)
- [packages/webcrack/src/cli.ts](packages/webcrack/src/cli.ts)
- [packages/webcrack/src/plugin.ts](packages/webcrack/src/plugin.ts)
- [packages/webcrack/test/plugins.test.ts](packages/webcrack/test/plugins.test.ts)

</details>



The webcrack Command Line Interface (CLI) provides a terminal-based interface for deobfuscating, unminifying, and unpacking JavaScript bundles. It is implemented in `packages/webcrack/src/cli.ts` using Commander.js and acts as a wrapper around the core `webcrack()` programmatic function [packages/webcrack/src/cli.ts:1-71](), [apps/docs/src/guide/cli.md:1-2]().

Sources: [packages/webcrack/src/cli.ts:1-71](), [apps/docs/src/guide/cli.md:1-2]()

## Installation

To use the CLI globally, install the package via your preferred package manager:

```bash
npm install -g webcrack
```

For pnpm users, because `isolated-vm` is a native dependency, you must supply the `--allow-build` flag:

```bash
pnpm add -g webcrack --allow-build=isolated-vm
```

Sources: [apps/docs/src/guide/cli.md:3-19]()

## CLI Implementation & Architecture

The CLI entry point uses the shebang `#!/usr/bin/env node` [packages/webcrack/src/cli.ts:1-1](). It reads the package version and description from `package.json` [packages/webcrack/src/cli.ts:11-15](), enables debugging via `debug.enable('webcrack:*')` [packages/webcrack/src/cli.ts:16](), and configures Commander [packages/webcrack/src/cli.ts:35-46]().

Diagram: CLI Execution and Data Flow (Natural Language to Code Entity Space)

```mermaid
flowchart TB
    CLI["packages/webcrack/src/cli.ts"]
    Program["program (Commander.js)"]
    Action["program.action()"]
    
    ReadFile["readFile(input, 'utf8')"]
    ReadStdin["readStdin()"]
    
    WebcrackFn["webcrack(code, options)"]
    Result["WebcrackResult"]
    
    ConsoleLog["console.log(result.code)"]
    ResultSave["result.save(output)"]
    
    CLI --> Program
    Program --> Action
    Action -->|"input file path"| ReadFile
    Action -->|"no input arg"| ReadStdin
    
    ReadFile -->|"code string"| WebcrackFn
    ReadStdin -->|"code string"| WebcrackFn
    
    WebcrackFn --> Result
    
    Result -->|"no output option"| ConsoleLog
    Result -->|"output option path"| ResultSave
```

Sources: [packages/webcrack/src/cli.ts:1-71]()

## Usage

Basic command syntax:

```bash
webcrack [options] [file]
```

Input can be provided as a file argument or piped via `stdin`:

```bash
# File input
webcrack input.js

# Stdin input
curl https://pastebin.com/raw/ye3usFvH | webcrack
```

Output defaults to `stdout`, but can also be redirected or written to a target directory via `-o` [apps/docs/src/guide/cli.md:47-60]().

Sources: [apps/docs/src/guide/cli.md:21-60](), [packages/webcrack/src/cli.ts:45-48]()

## Command-Line Options

The available options are mapped to the `Options` interface [packages/webcrack/src/cli.ts:18-26]() and parsed via Commander [packages/webcrack/src/cli.ts:35-46]():

| Option | Type | Description | Code Reference |
|--------|------|-------------|----------------|
| `-V, --version` | flag | Output the version number | [packages/webcrack/src/cli.ts:36]() |
| `-o, --output <path>` | string | Output directory for bundled files | [packages/webcrack/src/cli.ts:38]() |
| `-f, --force` | boolean | Overwrite output directory if it exists | [packages/webcrack/src/cli.ts:39]() |
| `-m, --mangle` | boolean | Mangle variable names | [packages/webcrack/src/cli.ts:40]() |
| `--no-jsx` | boolean | Do not decompile React JSX | [packages/webcrack/src/cli.ts:41]() |
| `--no-unpack` | boolean | Do not extract modules from bundles | [packages/webcrack/src/cli.ts:42]() |
| `--no-deobfuscate` | boolean | Do not run deobfuscation passes | [packages/webcrack/src/cli.ts:43]() |
| `--no-unminify` | boolean | Do not run unminification passes | [packages/webcrack/src/cli.ts:44]() |
| `-h, --help` | flag | Display help message | [packages/webcrack/src/cli.ts:36]() |

Sources: [packages/webcrack/src/cli.ts:18-46](), [apps/docs/src/guide/cli.md:27-37]()

## Input Handling

Diagram: Input Resolution Flow (Natural Language to Code Entity Space)

```mermaid
flowchart LR
    Action["program.action(input)"]
    
    CheckInput{"input argument present?"}
    
    ReadFileCall["readFile(input, 'utf8')"]
    ReadStdinCall["readStdin()"]
    
    WebcrackCall["webcrack(code, options)"]
    
    Action --> CheckInput
    CheckInput -->|"file path"| ReadFileCall
    CheckInput -->|"undefined"| ReadStdinCall
    
    ReadFileCall --> WebcrackCall
    ReadStdinCall --> WebcrackCall
```

The input source resolution is implemented in `packages/webcrack/src/cli.ts`:
- If an input `[file]` argument is provided, `readFile(input, 'utf8')` loads the script [packages/webcrack/src/cli.ts:48]().
- If omitted, the CLI invokes `readStdin()`, which iterates over chunks from `process.stdin` set to `utf8` encoding [packages/webcrack/src/cli.ts:28-33]().

Sources: [packages/webcrack/src/cli.ts:28-48]()

## Output Handling and Bundle Unpacking

Diagram: Output Mode Routing and Validation

```mermaid
flowchart TB
    Result["result = webcrack(code, options)"]
    
    CheckOutput{"output option present?"}
    
    CheckForce{"existsSync(output)?"}
    CheckForceFlag{"force flag set?"}
    
    RmDir["rm(output, recursive: true, force: true)"]
    ErrorExit["program.error('output directory already exists')"]
    
    SaveCall["result.save(output)"]
    
    CheckBundle{"result.bundle present?"}
    DebugLog["debug('webcrack:unpack')"]
    ConsoleLog["console.log(result.code)"]
    
    Result --> CheckOutput
    
    CheckOutput -->|"path string"| CheckForce
    CheckOutput -->|"undefined"| ConsoleLog
    
    CheckForce -->|"true"| CheckForceFlag
    CheckForce -->|"false"| SaveCall
    
    CheckForceFlag -->|"true"| RmDir
    CheckForceFlag -->|"false"| ErrorExit
    
    RmDir --> SaveCall
    
    ConsoleLog --> CheckBundle
    CheckBundle -->|"truthy"| DebugLog
    CheckBundle -->|"falsy"| End["End"]
    DebugLog --> End
```

Output behavior depends on whether the `-o` flag is supplied [packages/webcrack/src/cli.ts:50-69]():

### Console Output
When no output directory is specified, `result.code` is printed directly to `stdout` [packages/webcrack/src/cli.ts:63](). If `result.bundle` is detected, a debug message prints to `stderr` indicating that modules are not rendered to the terminal and prompting the user to use `--output` [packages/webcrack/src/cli.ts:64-68]().

### Directory Output (`-o`)
When an output directory path is provided:
1. The CLI checks if the directory exists using `existsSync(output)` [packages/webcrack/src/cli.ts:51]().
2. If it exists and `--force` (`-f`) is false, it terminates with an error [packages/webcrack/src/cli.ts:51-55]().
3. If `--force` is true, the directory is cleared using `rm(output, { recursive: true, force: true })` [packages/webcrack/src/cli.ts:52]().
4. Finally, `result.save(output)` writes the unbundled files [packages/webcrack/src/cli.ts:61]().

### Output Structure
When unpacking bundles into an output directory, the generated structure includes:

| File | Description |
|------|-------------|
| `deobfuscated.js` | The complete deobfuscated and unminified source code |
| `bundle.json` | Metadata containing bundle type, module IDs, and paths |
| `index.js` | The entry-point module |
| `[id].js` | Extracted individual modules (e.g., `1.js`, `2.js`) |

Sources: [packages/webcrack/src/cli.ts:50-69](), [apps/docs/src/guide/cli.md:54-68]()

## Cross-Language Integration

Because the CLI communicates via `stdin`, `stdout`, and `stderr`, it can be embedded easily within external languages such as Python [apps/docs/src/guide/cli.md:69-86]():

```python
import subprocess

code = "1+1"
result = subprocess.run(
    ["webcrack"], input=code, capture_output=True, text=True
)
print(result.stdout)
```

- **`stdout`**: Receives the output code (unless `-o` is used) [packages/webcrack/src/cli.ts:63]().
- **`stderr`**: Receives debug logs because `webcrack:*` debug namespaces are enabled [packages/webcrack/src/cli.ts:16]().

Sources: [packages/webcrack/src/cli.ts:16](), [packages/webcrack/src/cli.ts:63](), [apps/docs/src/guide/cli.md:69-86]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/guide/api.md](apps/docs/src/guide/api.md)
- [apps/docs/src/guide/cli.md](apps/docs/src/guide/cli.md)
- [apps/docs/src/guide/common-errors.md](apps/docs/src/guide/common-errors.md)
- [packages/webcrack/src/ast-utils/transform.ts](packages/webcrack/src/ast-utils/transform.ts)
- [packages/webcrack/src/index.ts](packages/webcrack/src/index.ts)
- [packages/webcrack/src/plugin.ts](packages/webcrack/src/plugin.ts)
- [packages/webcrack/test/api.test.ts](packages/webcrack/test/api.test.ts)
- [packages/webcrack/test/plugins.test.ts](packages/webcrack/test/plugins.test.ts)
- [packages/webcrack/test/transforms.test.ts](packages/webcrack/test/transforms.test.ts)
- [packages/webcrack/tsconfig.json](packages/webcrack/tsconfig.json)

</details>



This page documents the programmatic API for `webcrack`, allowing you to integrate JavaScript deobfuscation, unminification, and bundle unpacking capabilities into your own Node.js or browser-based tools.

## Installation

`webcrack` is available as an npm package. Note that `isolated-vm` (used for safe deobfuscation in Node.js) requires a build step.

```bash
# npm
npm install webcrack@latest

# yarn
yarn add webcrack@latest

# pnpm
pnpm add webcrack@latest --allow-build=isolated-vm
```

Sources: [apps/docs/src/guide/api.md:3-17]()

## Core API & Interfaces

The main entry point is the `webcrack` function defined in `packages/webcrack/src/index.ts`. It processes an input string and returns a promise resolving to a `WebcrackResult` object containing the transformed code and bundle metadata.

```javascript
import { webcrack } from 'webcrack';

// Basic deobfuscation and unminification
const result = await webcrack('const a = 1+1;');
console.log(result.code); // 'const a = 2;'
```

Sources: [apps/docs/src/guide/api.md:35-40](), [packages/webcrack/src/index.ts:127-130]()

### API Signature and Interfaces Diagram

The following diagram bridges the conceptual programmatic API interfaces to their concrete code entities in `packages/webcrack/src/index.ts`.

```mermaid
classDiagram
    class webcrack {
        <<function>>
        +code: string
        +options: Options
        +returns: Promise~WebcrackResult~
    }
    
    class Options {
        +jsx: boolean
        +unpack: boolean
        +deobfuscate: boolean
        +unminify: boolean
        +mangle: boolean | function
        +plugins: Partial~Record~Stage, Plugin[]~~
        +mappings: function
        +sandbox: Sandbox
        +onProgress: function
    }
    
    class WebcrackResult {
        +code: string
        +bundle: Bundle | undefined
        +save(path: string): Promise~void~
    }

    class Bundle {
        +type: "webpack" | "browserify"
        +entryId: string
        +modules: Map~string, Module~
        +save(path: string): Promise~void~
    }
    
    webcrack ..> Options : "configures"
    webcrack --> WebcrackResult : "produces"
    WebcrackResult o-- Bundle : "contains"
```

Sources: [packages/webcrack/src/index.ts:49-109](), [packages/webcrack/src/index.ts:127-130]()

## Configuration Options

The `webcrack` function accepts an `Options` object [packages/webcrack/src/index.ts:59-109]() which is normalized internally by `mergeOptions` [packages/webcrack/src/index.ts:111-125]().

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `jsx` | `boolean` | `true` | Converts `React.createElement` or `_jsx` calls back to JSX syntax [packages/webcrack/src/index.ts:60-64](). |
| `unpack` | `boolean` | `true` | Detects and extracts modules from Webpack or Browserify bundles [packages/webcrack/src/index.ts:66-70](). |
| `deobfuscate` | `boolean` | `true` | Reverses obfuscator.io patterns (string arrays, control flow) [packages/webcrack/src/index.ts:71-75](). |
| `unminify` | `boolean` | `true` | Applies unminification transforms like sequence expansion [packages/webcrack/src/index.ts:76-80](). |
| `mangle` | `boolean \| function` | `false` | Renames variables. Pass a function `(id) => boolean` to filter [packages/webcrack/src/index.ts:81-85](). |
| `plugins` | `Partial<Record<Stage, Plugin[]>>` | `{}` | Custom AST transformations to run after specific stages [packages/webcrack/src/index.ts:86-89](). |
| `mappings` | `(m: Matchers) => Record` | `() => ({})` | Assigns custom file paths to modules based on AST matchers [packages/webcrack/src/index.ts:90-100](). |
| `sandbox` | `Sandbox` | Platform Default | Function to execute obfuscated code snippets safely [packages/webcrack/src/index.ts:101-105](). |
| `onProgress` | `(val: number) => void` | `() => {}` | Callback receiving progress from 0 to 100 [packages/webcrack/src/index.ts:106-109](). |

Sources: [packages/webcrack/src/index.ts:59-109](), [packages/webcrack/src/index.ts:111-125]()

## Execution Pipeline

Inside `webcrack` [packages/webcrack/src/index.ts:127-237](), an ordered array of execution stages handles parsing, preparation, deobfuscation, unminification, plugin hooks, code generation, and bundle unpacking.

### Pipeline and Code Entities Diagram

```mermaid
flowchart TD
    Start["webcrack(code)"] --> Parse["parse() @babel/parser"]
    Parse --> Hook1["runPlugins() afterParse"]
    Hook1 --> Prepare["applyTransforms() blockStatements, sequence"]
    Prepare --> Hook2["runPlugins() afterPrepare"]
    Hook2 --> Deob["applyTransformAsync() deobfuscate"]
    Deob --> Hook3["runPlugins() afterDeobfuscate"]
    Hook3 --> Unmin["applyTransforms() transpile, unminify"]
    Unmin --> Hook4["runPlugins() afterUnminify"]
    Hook4 --> ManglePost["applyTransform() mangle & jsx / selfDefending"]
    ManglePost --> Gen["generate() ast"]
    Gen --> Unpack["unpackAST() bundle"]
    Unpack --> Hook5["runPlugins() afterUnpack"]
    Hook5 --> End["Return WebcrackResult"]

    subgraph "Internal Processing Functions"
        Prepare -- "packages/webcrack/src/ast-utils" --> Prepare
        Deob -- "packages/webcrack/src/deobfuscate" --> Deob
        Unmin -- "packages/webcrack/src/unminify" --> Unmin
    end
```

Sources: [packages/webcrack/src/index.ts:154-221](), [packages/webcrack/src/ast-utils/transform.ts:7-68]()

## Result Handling

The `WebcrackResult` interface [packages/webcrack/src/index.ts:49-57]() provides the resulting source code string and utility methods for saving unpacked bundles or inspecting modules.

### Saving Output
The `save(path)` method creates the specified directory and writes out deobfuscated files and modules [apps/docs/src/guide/api.md:42-51]().

```javascript
import fs from 'fs';
import { webcrack } from 'webcrack';

const code = fs.readFileSync('bundle.js', 'utf8');
const result = await webcrack(code);
await result.save('output-dir');
```

Sources: [apps/docs/src/guide/api.md:42-51](), [packages/webcrack/src/index.ts:49-57]()

### Bundle Inspection
If `unpack` is enabled and a bundle is detected, `result.bundle` exposes module maps [packages/webcrack/src/index.ts:49-51]().

```javascript
const { bundle } = await webcrack(code);
bundle.type; // 'webpack' or 'browserify'
bundle.entryId; // '0'
const entry = bundle.modules.get(bundle.entryId);
entry.path; // './index.js'
```

Sources: [apps/docs/src/guide/api.md:53-65](), [packages/webcrack/src/index.ts:49-51]()

## Plugin System

Webcrack provides an extension mechanism via `plugins` configured through `Stage` hooks (`afterParse`, `afterPrepare`, `afterDeobfuscate`, `afterUnminify`, `afterUnpack`) defined in `packages/webcrack/src/plugin.ts`.

```javascript
import { webcrack } from 'webcrack';

function myPlugin({ types: t }) {
  return {
    visitor: {
      NumericLiteral(path) {
        path.replaceWith(t.stringLiteral('x'));
      },
    },
  };
}

const result = await webcrack('1 + 1;', {
  plugins: { afterParse: [myPlugin] },
});
```

Sources: [apps/docs/src/guide/api.md:183-220](), [packages/webcrack/src/plugin.ts:7-32](), [packages/webcrack/test/plugins.test.ts:5-26]()

## Sandbox and Platform Support

Deobfuscators frequently evaluate string array decoders. Webcrack uses `sandbox` functions to run code safely:
- **Node.js**: Uses `isolated-vm` via `createNodeSandbox` [packages/webcrack/src/index.ts:18-19](), [packages/webcrack/src/index.ts:121]().
- **Browser**: Uses `createBrowserSandbox` [packages/webcrack/src/index.ts:17](), [packages/webcrack/src/index.ts:121]().

Custom sandboxes can be passed in `Options` [packages/webcrack/src/index.ts:101-104]() for custom environments or security policies [apps/docs/src/guide/api.md:95-129]().

Sources: [apps/docs/src/guide/api.md:95-129](), [packages/webcrack/src/index.ts:15-21](), [packages/webcrack/src/index.ts:101-104](), [packages/webcrack/src/index.ts:121]()

## Module Path Mapping

The `mappings` option receives an instance of `@codemod/matchers` to assign custom file paths and rewrite `require()` calls within unpacked modules [packages/webcrack/src/index.ts:90-100]().

```javascript
const result = await webcrack(code, {
  mappings: (m) => ({
    './utils/color.js': m.regExpLiteral('^#([0-9a-f]{3}){1,2}$'),
  }),
});
await result.save('output-dir');
```

Sources: [apps/docs/src/guide/api.md:142-153](), [packages/webcrack/src/index.ts:90-100]()

---

# Page: Web Playground

# Web Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/playground/postcss.config.js](apps/playground/postcss.config.js)
- [apps/playground/src/App.tsx](apps/playground/src/App.tsx)
- [apps/playground/src/components/Breadcrumbs.tsx](apps/playground/src/components/Breadcrumbs.tsx)
- [apps/playground/src/components/DirectoryNode.tsx](apps/playground/src/components/DirectoryNode.tsx)
- [apps/playground/src/components/FileDropZone.tsx](apps/playground/src/components/FileDropZone.tsx)
- [apps/playground/src/components/FileNode.tsx](apps/playground/src/components/FileNode.tsx)
- [apps/playground/src/components/MonacoEditor.tsx](apps/playground/src/components/MonacoEditor.tsx)
- [apps/playground/src/components/ProgressBar.tsx](apps/playground/src/components/ProgressBar.tsx)
- [apps/playground/src/components/Sidebar.tsx](apps/playground/src/components/Sidebar.tsx)
- [apps/playground/src/components/Tab.tsx](apps/playground/src/components/Tab.tsx)
- [apps/playground/src/components/menu/Menu.tsx](apps/playground/src/components/menu/Menu.tsx)
- [apps/playground/src/components/menu/MenuButton.tsx](apps/playground/src/components/menu/MenuButton.tsx)
- [apps/playground/src/components/menu/MenuDropdown.tsx](apps/playground/src/components/menu/MenuDropdown.tsx)
- [apps/playground/src/components/menu/MenuHeader.tsx](apps/playground/src/components/menu/MenuHeader.tsx)
- [apps/playground/src/components/menu/MenuSetting.tsx](apps/playground/src/components/menu/MenuSetting.tsx)
- [apps/playground/src/context/DeobfuscateContext.tsx](apps/playground/src/context/DeobfuscateContext.tsx)
- [apps/playground/src/hooks/useSettings.ts](apps/playground/src/hooks/useSettings.ts)
- [apps/playground/src/hooks/useTheme.ts](apps/playground/src/hooks/useTheme.ts)
- [apps/playground/src/index.css](apps/playground/src/index.css)
- [apps/playground/src/indexeddb.ts](apps/playground/src/indexeddb.ts)
- [apps/playground/src/monaco/eval-selection.ts](apps/playground/src/monaco/eval-selection.ts)
- [apps/playground/src/sandbox.ts](apps/playground/src/sandbox.ts)
- [apps/playground/src/utils/debounce.ts](apps/playground/src/utils/debounce.ts)
- [apps/playground/src/utils/files.ts](apps/playground/src/utils/files.ts)
- [apps/playground/src/utils/zip.ts](apps/playground/src/utils/zip.ts)
- [apps/playground/src/webcrack.worker.ts](apps/playground/src/webcrack.worker.ts)
- [packages/webcrack/src/unminify/transforms/json-parse.ts](packages/webcrack/src/unminify/transforms/json-parse.ts)

</details>



The Web Playground (`apps/playground`) is a browser-based application that provides an interactive interface for the `webcrack` deobfuscation engine. It is built with SolidJS and uses Monaco Editor for code editing, executing `webcrack` inside a Web Worker to maintain UI responsiveness during heavy AST transformation tasks.

## Component Structure

The playground interface is composed of several SolidJS components coordinated by the root `App` component (`apps/playground/src/App.tsx`) [apps/playground/src/App.tsx:35-316]().

**Component Hierarchy (Natural Language to Code Entity Space)**

```mermaid
graph TB
    App["App.tsx"]
    DeobfuscateContextProvider["DeobfuscateContextProvider"]
    ProgressBar["ProgressBar"]
    Menu["Menu.tsx"]
    Sidebar["Sidebar.tsx"]
    MonacoEditor["MonacoEditor.tsx"]
    Alert["Alert.tsx"]
    FileDropZone["FileDropZone.tsx"]
    Tab["Tab.tsx"]
    Breadcrumbs["Breadcrumbs.tsx"]
    FileTree["FileTree.tsx"]
    
    App --> DeobfuscateContextProvider
    DeobfuscateContextProvider --> ProgressBar
    DeobfuscateContextProvider --> Menu
    DeobfuscateContextProvider --> Sidebar
    DeobfuscateContextProvider --> MonacoEditor
    DeobfuscateContextProvider --> Alert
    DeobfuscateContextProvider --> FileDropZone
    
    App --> Tab
    App --> Breadcrumbs
    Sidebar --> FileTree
```

Sources: [apps/playground/src/App.tsx:35-316]()

### App Component

The `App` component (`apps/playground/src/App.tsx`) serves as the root container and manages:

- **Monaco Models**: An array of `monaco.editor.ITextModel` instances representing open files [apps/playground/src/App.tsx:38-44]().
- **Tabs**: An array of currently displayed tabs [apps/playground/src/App.tsx:45-48]().
- **Active Tab**: The currently focused `ITextModel` [apps/playground/src/App.tsx:46-48]().
- **Workspace Management**: Saving and restoring workspace states via `useWorkspaces()` [apps/playground/src/App.tsx:73-93]().
- **File Operations**: Opening, closing, and creating files [apps/playground/src/App.tsx:99-140]().

It maintains two model schemes:
- **Untitled models** (`scheme: 'untitled'`): User-created or pasted text models [apps/playground/src/App.tsx:53-55]().
- **File models** (`scheme: 'file'`): Modules extracted via bundle unpacking [apps/playground/src/App.tsx:50-52]().

Sources: [apps/playground/src/App.tsx:35-97]()

### Menu Component

The `Menu` component (`apps/playground/src/components/menu/Menu.tsx`) provides:

- **File Operations**: Open file dialog, loading from URL, saving active files, and exporting all files as a ZIP archive [apps/playground/src/components/menu/Menu.tsx:48-82]().
- **Settings Controls**: Theme switching (`dark`, `light`, `system`), leave confirmation, workspace history tracking, and Monaco formatting preferences [apps/playground/src/components/menu/Menu.tsx:84-145]().
- **Recent Workspaces**: Dropdown listing historical workspaces persisted in IndexedDB [apps/playground/src/components/menu/Menu.tsx:64-78]().

Sources: [apps/playground/src/components/menu/Menu.tsx:19-161]()

### Sidebar Component

The `Sidebar` component (`apps/playground/src/components/Sidebar.tsx`) provides:

- **Start/Cancel Execution**: Buttons to trigger deobfuscation or terminate the worker [apps/playground/src/components/Sidebar.tsx:43-71]().
- **Configuration Toggles**: Checkboxes for `config.deobfuscate`, `config.unminify`, `config.unpack`, and `config.jsx` [apps/playground/src/components/Sidebar.tsx:74-210]().
- **Identifier Mangling Settings**: Dropdown options for mangle modes (`off`, `hex`, `short`, `all`, `custom`) backed by regular expressions [apps/playground/src/components/Sidebar.tsx:21-38]().
- **File Tree Navigation**: Directory tree view for unpacked bundle modules [apps/playground/src/components/Sidebar.tsx:274-281]().

Sources: [apps/playground/src/components/Sidebar.tsx:13-282]()

### MonacoEditor Component

The `MonacoEditor` component (`apps/playground/src/components/MonacoEditor.tsx`) wraps the Monaco instance and provides:

- **Editor Keybindings & Actions**: Deobfuscate (`Alt+Enter`), File Open (`Ctrl/Cmd+O`), and Save (`Ctrl/Cmd+S`) [apps/playground/src/components/MonacoEditor.tsx:109-137]().
- **Multi-File IntelliSense & Navigation**: Go-to-definition support across files via `monaco.editor.registerEditorOpener` [apps/playground/src/components/MonacoEditor.tsx:78-99]().
- **View State Persistence**: Cursors and scroll positions are retained across tab switches using a `WeakMap<monaco.editor.ITextModel, monaco.editor.ICodeEditorViewState>` [apps/playground/src/components/MonacoEditor.tsx:28-31]().

Sources: [apps/playground/src/components/MonacoEditor.tsx:26-158]()

## Architecture & State Management

**System Architecture (Code Entity Space)**

```mermaid
graph TB
    App["App.tsx"]
    configStore["config (createStore)"]
    settingsStore["settings (useSettings.ts)"]
    
    DeobfuscateContextProvider["DeobfuscateContextProvider (DeobfuscateContext.tsx)"]
    useDeobfuscateContext["useDeobfuscateContext()"]
    
    workerInstance["WebcrackWorker (webcrack.worker.ts)"]
    webcrackLib["webcrack() from 'webcrack'"]
    
    evalCodeFn["evalCode() from sandbox.ts"]
    sandboxIframe["sandybox iframe"]
    
    useWorkspaces["useWorkspaces() from indexeddb.ts"]
    indexedDBStore["IndexedDB 'workspaces'"]
    localStorageStore["localStorage 'settings'"]
    
    App --> configStore
    App --> DeobfuscateContextProvider
    DeobfuscateContextProvider --> useDeobfuscateContext
    useDeobfuscateContext --> workerInstance
    workerInstance --> webcrackLib
    workerInstance --> evalCodeFn
    evalCodeFn --> sandboxIframe
    
    App --> useWorkspaces
    useWorkspaces --> indexedDBStore
    settingsStore --> localStorageStore
```

Sources: [apps/playground/src/App.tsx:27-33](), [apps/playground/src/context/DeobfuscateContext.tsx:12-92](), [apps/playground/src/webcrack.worker.ts:1-68](), [apps/playground/src/hooks/useSettings.ts:18-29]()

### State Management Stores

- **`config` Store**: Created using SolidJS `createStore` (`apps/playground/src/App.tsx`), storing core compilation options:
  ```typescript
  {
    deobfuscate: boolean,
    unminify: boolean,
    unpack: boolean,
    jsx: boolean,
    mangleRegex: RegExp | null
  }
  ```
- **`settings` Store**: Managed in `apps/playground/src/hooks/useSettings.ts` using `createStore` and persisted to `localStorage`:
  ```typescript
  {
    theme: 'dark' | 'light' | 'system',
    confirmOnLeave: boolean,
    workspaceHistory: boolean,
    stickyScroll: boolean,
    wordWrap: boolean
  }
  ```

Sources: [apps/playground/src/App.tsx:27-33](), [apps/playground/src/hooks/useSettings.ts:4-29]()

### DeobfuscateContext & Web Worker

The `DeobfuscateContext` (`apps/playground/src/context/DeobfuscateContext.tsx`) controls the lifecycle of the background Web Worker (`apps/playground/src/webcrack.worker.ts`).

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `deobfuscate` | UI → Worker | Initiates code parsing and transformations with specified options [apps/playground/src/context/DeobfuscateContext.tsx:41-45]() |
| `sandbox` | Worker → UI | Requests evaluation of snippet fragments within the main thread context [apps/playground/src/context/DeobfuscateContext.tsx:48-49]() |
| `sandbox` | UI → Worker | Returns evaluation results back to the worker [apps/playground/src/context/DeobfuscateContext.tsx:50]() |
| `progress` | Worker → UI | Reports step-by-step progress metrics [apps/playground/src/context/DeobfuscateContext.tsx:56-57]() |
| `result` | Worker → UI | Returns the final deobfuscated string and unpacked module files [apps/playground/src/context/DeobfuscateContext.tsx:58-61]() |
| `error` | Worker → UI | Reports syntax errors or processing failures [apps/playground/src/context/DeobfuscateContext.tsx:62-65]() |

Sources: [apps/playground/src/context/DeobfuscateContext.tsx:22-77](), [apps/playground/src/webcrack.worker.ts:4-21]()

## Processing Flow

**Deobfuscation Execution Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Sidebar as "Sidebar.tsx"
    participant Context as "DeobfuscateContext.tsx"
    participant Worker as "webcrack.worker.ts"
    participant WebcrackFn as "webcrack()"
    participant EvalCode as "sandbox.ts"
    
    User->>Sidebar: Click Start button
    Sidebar->>Context: deobfuscate()
    Context->>Worker: postMessage({type:'deobfuscate', code, options})
    
    Worker->>WebcrackFn: webcrack(code, {sandbox, onProgress, ...options})
    
    loop Transform Pipeline
        WebcrackFn->>Worker: sandbox(code)
        Worker->>Context: postMessage({type:'sandbox', code})
        Context->>EvalCode: evalCode(code)
        EvalCode-->>Context: evaluation result
        Context->>Worker: postMessage({type:'sandbox', result})
        Worker->>WebcrackFn: resume execution
        
        WebcrackFn->>Worker: onProgress(value)
        Worker->>Context: postMessage({type:'progress', value})
    end
    
    WebcrackFn-->>Worker: DeobfuscateResult
    Worker->>Context: postMessage({type:'result', code, files})
    Context->>Sidebar: onDeobfuscateResult()
    Sidebar->>Sidebar: Update Monaco models & open tabs
```

Sources: [apps/playground/src/context/DeobfuscateContext.tsx:35-67](), [apps/playground/src/webcrack.worker.ts:25-68](), [apps/playground/src/App.tsx:142-186]()

### Result Handling

When `webcrack.worker.ts` emits a `result` message, `App.onDeobfuscateResult()` handles output models [apps/playground/src/App.tsx:142-186]():
1. If no bundle files are extracted, the active model is updated with `result.code` [apps/playground/src/App.tsx:145-157]().
2. If unpacked files are present, file models are cleared and regenerated from `result.files` using `monaco.Uri.file(...)` [apps/playground/src/App.tsx:166-185]().

Sources: [apps/playground/src/App.tsx:142-186]()

## File Operations & Storage

- **Input Handling**: Supports file disk selection via `openFile()` (`apps/playground/src/utils/files.ts`), URL fetch with CORS proxy fallback, drag-and-drop zones, and query parameter initializers (`?code=` or `?url=`) [apps/playground/src/App.tsx:188-212](), [apps/playground/src/utils/files.ts:25-35]().
- **Output Handling**: Single-file downloads via `downloadFile()` (`apps/playground/src/utils/files.ts`) and bulk workspace export via `JSZip` [apps/playground/src/App.tsx:228-235](), [apps/playground/src/utils/files.ts:4-9]().
- **Persistence**: Workspaces are saved to IndexedDB (`apps/playground/src/indexeddb.ts`), and user configurations are synchronized with `localStorage` [apps/playground/src/hooks/useSettings.ts:23-27]().

Sources: [apps/playground/src/App.tsx:188-235](), [apps/playground/src/hooks/useSettings.ts:23-27](), [apps/playground/src/utils/files.ts:4-35]()

Sources: [apps/playground/src/App.tsx:35-316](), [apps/playground/src/components/MonacoEditor.tsx:26-158](), [apps/playground/src/components/menu/Menu.tsx:19-161](), [apps/playground/src/components/Sidebar.tsx:13-282](), [apps/playground/src/context/DeobfuscateContext.tsx:22-77](), [apps/playground/src/webcrack.worker.ts:1-68]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [.vscode/transform.code-snippets](.vscode/transform.code-snippets)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page provides high-level guidance for developers who want to contribute to or modify `webcrack`. It outlines the development environment setup, contribution workflows, build and deployment pipelines, and troubleshooting steps. 

As a parent page, this document provides an overview of the development process. For deep technical details, refer to the child pages:
- [Getting Started](#5.1) — Environment setup, `pnpm install`, and monorepo layout.
- [Contributing Guidelines](#5.2) — Creating transforms, writing tests, debugging configs, snippets, and performance optimizations.
- [Build and Deployment](#5.3) — Turborepo, esbuild, TypeScript compiler, GitHub Actions, and publishing.
- [Troubleshooting](#5.4) — isolated-vm issues, module resolution failures, and memory limits.

---

## Getting Started

The project is structured as a pnpm workspace monorepo [CONTRIBUTING.md:5-7](). Developers clone the repository, install workspace dependencies using `pnpm install` [CONTRIBUTING.md:11](), and verify their setup by launching the local development environment (`pnpm dev`) [CONTRIBUTING.md:12](). 

The repository layout comprises the core library ([packages/webcrack]()), the interactive web playground ([apps/playground]()), and documentation ([apps/docs]()).

```mermaid
graph TB
    subgraph "WorkspacePackages"
        WEBCRACK["packages/webcrack"]
        PLAYGROUND["apps/playground"]
        DOCS["apps/docs"]
    end
    
    subgraph "ConfigurationAndTools"
        PNPM["pnpm-workspace.yaml"]
        TURBO["turbo.json"]
    end
    
    TURBO -->|orchestrates| WEBCRACK
    TURBO -->|orchestrates| PLAYGROUND
    TURBO -->|orchestrates| DOCS
    PNPM -->|manages| WEBCRACK
    PNPM -->|manages| PLAYGROUND
    PNPM -->|manages| DOCS
    PLAYGROUND -->|dependsOn| WEBCRACK
```
*Diagram 1: Monorepo Package Structure Overview*

For complete environment setup instructions and workspace details, see [Getting Started](#5.1).

Sources: [CONTRIBUTING.md:5-13](), [pnpm-workspace.yaml:1-8]()

---

## Contributing Guidelines

Contributing to `webcrack` involves creating or modifying AST transforms, writing robust tests with Vitest, and ensuring code quality via linters and formatters [CONTRIBUTING.md:14-43](). Developers can use VSCode debugging configurations ([.vscode/launch.json:1-35]()) and code snippets ([.vscode/transform.code-snippets:1-64]()) to accelerate transform development.

```mermaid
graph LR
    subgraph "DevelopmentWorkflow"
        BRANCH["git checkout -b some-feature"]
        EDIT["Edit AST Transforms"]
        TEST["pnpm test"]
        LINT["pnpm lint:fix format typecheck"]
    end
    
    BRANCH --> EDIT
    EDIT --> TEST
    TEST --> LINT
```
*Diagram 2: Contribution Workflow Sequence*

For detailed guidance on authoring transforms, performance tips (such as `renameFast` and visitor merging), and test snapshot workflows, see [Contributing Guidelines](#5.2).

Sources: [CONTRIBUTING.md:14-105](), [.vscode/launch.json:1-35](), [.vscode/transform.code-snippets:1-64]()

---

## Build and Deployment

The build system relies on Turborepo and `esbuild`/`tsc` to orchestrate builds across packages. Continuous Integration workflows (GitHub Actions) automate linting, typechecking, testing, and deployment of the web playground to Netlify alongside npm publishing.

For details on the build pipeline, CI/CD setup, and release procedures, see [Build and Deployment](#5.3).

Sources: [.github/workflows/ci.yml:1-57](), [packages/webcrack/esbuild.config.js:1-74]()

---

## Troubleshooting

Common development hurdles include native dependency compilation issues with `isolated-vm`, pnpm module resolution discrepancies in monorepo sub-packages, and Node.js heap exhaustion during large AST traversals.

For solutions to these common issues, see [Troubleshooting](#5.4).

Sources: [CONTRIBUTING.md:1-113]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [apps/docs/.prettierignore](apps/docs/.prettierignore)
- [apps/docs/src/.vitepress/theme/index.ts](apps/docs/src/.vitepress/theme/index.ts)
- [apps/docs/tsconfig.json](apps/docs/tsconfig.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page explains how to set up the webcrack development environment, from installing prerequisites to running the development servers. It covers the monorepo structure, essential commands, and IDE configuration. For information about the contribution workflow and creating transforms, see [Contributing Guidelines](#5.2). For production builds and deployment, see [Build and Deployment](#5.3).

## Prerequisites

Before starting, ensure you have the following installed:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| **Node.js** | 18.x or higher | JavaScript runtime |
| **pnpm** | 11.7.0 | Package manager |

The specific pnpm version is enforced by the `packageManager` field in [package.json:25](). Install pnpm globally:

```bash
npm install -g pnpm@11.7.0
```

Sources: [package.json:25]()

## Initial Setup

Follow these steps to set up the development environment:

```mermaid
graph LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Verify Installation"]
    C --> D["Start Development"]
    
    B --> B1["pnpm install"]
    C --> C1["pnpm typecheck"]
    C --> C2["pnpm lint"]
    D --> D1["pnpm dev"]
    D --> D2["pnpm test"]
```

**Diagram: Initial Setup Flow**

### 1. Clone the Repository

```bash
git clone https://github.com/j4k0xb/webcrack.git
cd webcrack
```

### 2. Install Dependencies

```bash
pnpm install
```

This command installs all dependencies across the entire monorepo using pnpm workspaces. The project uses `patchedDependencies` for `vite-plugin-monaco-editor` as specified in [package.json:1]() and [pnpm-lock.yaml:7-11]().

### 3. Verify Installation

```bash
pnpm typecheck
pnpm lint
```

Sources: [package.json:1-26](), [pnpm-lock.yaml:1-11]()

## Monorepo Structure

The repository uses pnpm workspaces and Turborepo for monorepo management. Understanding this structure is essential for development.

```mermaid
graph TB
    ROOT["webcrack/<br/>(root)"]
    
    subgraph "Packages"
        WEBCRACK["packages/webcrack/<br/>Core library"]
        ESLINT["packages/config-eslint/<br/>Shared ESLint config"]
        TS["packages/config-typescript/<br/>Shared TypeScript config"]
    end
    
    subgraph "Applications"
        PLAYGROUND["apps/playground/<br/>Web UI application"]
        DOCS["apps/docs/<br/>Documentation site"]
        WEB["apps/web/<br/>Aggregated site"]
    end
    
    ROOT --> WEBCRACK
    ROOT --> ESLINT
    ROOT --> TS
    ROOT --> PLAYGROUND
    ROOT --> DOCS
    ROOT --> WEB
    
    PLAYGROUND -.->|depends on| WEBCRACK
    WEB -.->|aggregates| PLAYGROUND
    WEB -.->|aggregates| DOCS
    
    WEBCRACK -.->|uses| ESLINT
    WEBCRACK -.->|uses| TS
    PLAYGROUND -.->|uses| ESLINT
    PLAYGROUND -.->|uses| TS
```

**Diagram: Monorepo Package Structure**

| Package | Path | Purpose |
|---------|------|---------|
| **webcrack** | `packages/webcrack/` | Core deobfuscation library and CLI [pnpm-lock.yaml:146-209]() |
| **playground** | `apps/playground/` | Interactive web interface [pnpm-lock.yaml:53-119]() |
| **docs** | `apps/docs/` | Documentation site [pnpm-lock.yaml:38-52]() |
| **web** | `apps/web/` | Main aggregated website [pnpm-lock.yaml:120-128]() |
| **config-eslint** | `packages/config-eslint/` | Shared linting configuration [pnpm-lock.yaml:129-143]() |
| **config-typescript** | `packages/config-typescript/` | Shared TypeScript configuration [pnpm-lock.yaml:144]() |

Sources: [package.json:2-4](), [pnpm-lock.yaml:12-209]()

## Development Commands

The root [package.json:5-15]() defines scripts that use Turborepo to orchestrate tasks across all packages:

```mermaid
graph LR
    subgraph "Development"
        DEV["pnpm dev"]
        TEST["pnpm test"]
    end
    
    subgraph "Code Quality"
        LINT["pnpm lint"]
        LINTFIX["pnpm lint:fix"]
        TYPE["pnpm typecheck"]
        FORMAT["pnpm format"]
        FORMATCHECK["pnpm format:check"]
    end
    
    subgraph "Build"
        BUILD["pnpm build"]
    end
    
    DEV --> TURBO["Turborepo<br/>Task Orchestration"]
    TEST --> VITEST["Vitest<br/>Test Runner"]
    LINT --> TURBO
    LINTFIX --> TURBO
    TYPE --> TURBO
    FORMAT --> TURBO
    FORMATCHECK --> TURBO
    BUILD --> TURBO
```

**Diagram: Available Development Commands**

| Command | Description | Usage |
|---------|-------------|-------|
| `pnpm dev` | Start development servers in parallel [package.json:7]() | Interactive development |
| `pnpm build` | Build all packages [package.json:6]() | Prepare for production |
| `pnpm test` | Run all tests using Vitest [package.json:13]() | Verify functionality |
| `pnpm test:coverage` | Run tests with coverage report [package.json:14]() | Check test coverage |
| `pnpm lint` | Check code style [package.json:8]() | Pre-commit validation |
| `pnpm lint:fix` | Fix code style issues automatically [package.json:9]() | Code cleanup |
| `pnpm typecheck` | Verify TypeScript types [package.json:10]() | Type safety check |
| `pnpm format` | Format code with Prettier [package.json:12]() | Code formatting |
| `pnpm format:check` | Check if code is formatted [package.json:11]() | CI validation |

Sources: [package.json:5-15]()

## Starting Development Servers

The `pnpm dev` command starts development servers for all applications in parallel:

```bash
pnpm dev
```

This executes [package.json:7]() which runs `turbo run dev --parallel`, starting the monorepo dev tasks.

To start only the playground (most common during development):

```bash
cd apps/playground
pnpm dev
```

The playground will automatically reload when you make changes to either the playground code or the core webcrack package.

Sources: [package.json:7](), [pnpm-lock.yaml:49-51]()

## IDE Setup (VSCode)

The repository includes VSCode configurations for development workflow optimization.

### Extensions

The [.vscode/extensions.json:1-7]() file recommends essential extensions:
- `dbaeumer.vscode-eslint` for linting support.
- `esbenp.prettier-vscode` for formatting.
- `vitest.explorer` for running and debugging unit tests.

Sources: [.vscode/extensions.json:1-7]()

## Running Tests

Webcrack uses Vitest for testing. Tests run in a non-isolate mode for better performance:

```bash
pnpm test                 # Watch mode
pnpm test:coverage        # Generate coverage report
```

The [package.json:13-14]() configuration uses the `--no-isolate` flag for faster test execution.

Sources: [package.json:13-14](), [.vscode/extensions.json:1-7]()

## Verification Checklist

After setup, verify your environment:

```mermaid
graph TB
    START["Development Environment"]
    
    START --> CHECK1{"pnpm install<br/>succeeded?"}
    CHECK1 -->|No| FIX1["Check Node.js and<br/>pnpm versions"]
    CHECK1 -->|Yes| CHECK2{"pnpm typecheck<br/>passes?"}
    
    CHECK2 -->|No| FIX2["Check TypeScript<br/>configuration"]
    CHECK2 -->|Yes| CHECK3{"pnpm lint<br/>passes?"}
    
    CHECK3 -->|No| FIX3["Run pnpm lint:fix"]
    CHECK3 -->|Yes| CHECK4{"pnpm dev<br/>starts servers?"}
    
    CHECK4 -->|No| FIX4["Check port availability"]
    CHECK4 -->|Yes| CHECK5{"pnpm test<br/>passes?"}
    
    CHECK5 -->|No| FIX5["Review test output"]
    CHECK5 -->|Yes| READY["Environment Ready"]
    
    FIX1 --> START
    FIX2 --> START
    FIX3 --> CHECK3
    FIX4 --> CHECK4
    FIX5 --> CHECK5
```

**Diagram: Environment Verification Flow**

| Check | Command | Expected Result |
|-------|---------|-----------------|
| Dependencies | `pnpm install` | No errors, patches applied [pnpm-lock.yaml:7-11]() |
| Type Safety | `pnpm typecheck` | No TypeScript errors [package.json:10]() |
| Code Style | `pnpm lint` | No linting errors [package.json:8]() |
| Development Servers | `pnpm dev` | Servers start successfully |
| Tests | `pnpm test` | All tests pass [package.json:13]() |

Sources: [package.json:5-15](), [pnpm-lock.yaml:7-11]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [.vscode/transform.code-snippets](.vscode/transform.code-snippets)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/webcrack/src/unpack/test/__snapshots__/unpack.test.ts.snap](packages/webcrack/src/unpack/test/__snapshots__/unpack.test.ts.snap)
- [packages/webcrack/src/unpack/test/samples.test.ts](packages/webcrack/src/unpack/test/samples.test.ts)
- [packages/webcrack/src/unpack/test/samples/browserify-2.js.snap](packages/webcrack/src/unpack/test/samples/browserify-2.js.snap)
- [packages/webcrack/src/unpack/test/samples/browserify-webpack-nested.js.snap](packages/webcrack/src/unpack/test/samples/browserify-webpack-nested.js.snap)
- [packages/webcrack/src/unpack/test/samples/browserify.js.snap](packages/webcrack/src/unpack/test/samples/browserify.js.snap)
- [packages/webcrack/src/unpack/test/samples/webpack-4.js](packages/webcrack/src/unpack/test/samples/webpack-4.js)
- [packages/webcrack/src/unpack/test/samples/webpack-4.js.snap](packages/webcrack/src/unpack/test/samples/webpack-4.js.snap)
- [packages/webcrack/src/unpack/test/samples/webpack-5-json.js](packages/webcrack/src/unpack/test/samples/webpack-5-json.js)
- [packages/webcrack/src/unpack/test/samples/webpack-5-json.js.snap](packages/webcrack/src/unpack/test/samples/webpack-5-json.js.snap)
- [packages/webcrack/vitest.config.ts](packages/webcrack/vitest.config.ts)
- [vitest.config.js](vitest.config.js)

</details>



This page provides practical guidance for developers who want to contribute to webcrack. It covers the contribution workflow, creating transforms, testing, debugging (including VSCode configurations and snippets), performance optimization techniques, and code quality requirements.

For instructions on setting up your development environment and understanding the monorepo structure, see [5.1 Getting Started](). For information about the build system and deployment process, see [5.3 Build and Deployment]().

## Contribution Workflow

The webcrack project accepts contributions through GitHub pull requests. The decision on whether to open an issue first depends on the scope of your change:

- **Small changes**: Bug fixes, typos, documentation improvements, or minor refactorings can be submitted directly as a pull request [CONTRIBUTING.md:3-3]().
- **Larger changes**: New transforms, API changes, or architectural modifications should be discussed in an issue first to ensure alignment with project goals [CONTRIBUTING.md:3-3]().

### Fork and Branch Strategy

```mermaid
graph LR
    FORK["ForkRepository"]
    CLONE["CloneRepo"]
    BRANCH["CreateBranch"]
    DEVELOP["MakeChanges"]
    TEST["RunTests"]
    QUALITY["CodeQualityChecks"]
    COMMIT["CommitChanges"]
    PUSH["PushBranch"]
    PR["CreatePullRequest"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> QUALITY
    QUALITY --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
```

**Workflow: Contribution Process from Fork to Pull Request**

Sources: [CONTRIBUTING.md:1-16]()

### Pre-Submission Requirements

Before submitting a pull request, execute the following command to verify code quality [CONTRIBUTING.md:16-16]():

```bash
pnpm lint:fix format typecheck
```

This command performs three operations:
- `lint:fix`: Runs ESLint with auto-fixing enabled across all packages.
- `format`: Applies Prettier formatting to all source files.
- `typecheck`: Validates TypeScript type correctness in all packages.

The CI workflow enforces these checks, so running them locally prevents failed builds [CONTRIBUTING.md:14-16]().

Sources: [CONTRIBUTING.md:1-16]()

## Creating Transforms

Transforms are the core building blocks of webcrack's AST manipulation system. They implement the `Transform` interface and are applied during specific pipeline stages.

### Transform Structure

```mermaid
graph TB
    EXISTING["ChooseExistingTransform"]
    COPY["CopyTransformFile"]
    MODIFY["ModifyComponents"]
    
    subgraph "TransformComponents"
        NAME["name: string"]
        TAGS["tags: string[]"]
        VISITOR["visitor()"]
    end
    
    subgraph "VisitorImplementation"
        NODE_TYPE["NodeTypeKey"]
        EXIT["exit(path)"]
        LOGIC["TransformLogic"]
    end
    
    subgraph "Testing"
        TEST_FILE["createTestFile"]
        SNAPSHOTS["toMatchInlineSnapshot"]
    end
    
    EXISTING --> COPY
    COPY --> MODIFY
    MODIFY --> NAME
    MODIFY --> TAGS
    MODIFY --> VISITOR
    
    VISITOR --> NODE_TYPE
    NODE_TYPE --> EXIT
    EXIT --> LOGIC
    
    MODIFY --> TEST_FILE
    TEST_FILE --> SNAPSHOTS
```

**Workflow: Creating a New Transform**

The easiest approach is to copy an existing transform that performs a similar operation [CONTRIBUTING.md:43-45](). For example, to create a transform that simplifies expressions, you might start with a simple unminify transform as a template.

### Transform Code Snippet & VSCode Snippets

VSCode users can leverage predefined snippets in [.vscode/transform.code-snippets:1-64]() to bootstrap code modifications quickly:
- **`Transform`**: Generates a skeleton implementing the `Transform` type, including kebab-case name derivation from the filename [.vscode/transform.code-snippets:19-44]().
- **`Comment`**: Inserts `.addComment('leading', '${0:text}');` [.vscode/transform.code-snippets:45-50]().
- **`Save`**: Writes generated node code to an external file for debugging purposes [.vscode/transform.code-snippets:51-63]().

Sources: [CONTRIBUTING.md:43-45](), [.vscode/transform.code-snippets:1-64]()

## Testing and Snapshot Testing

Webcrack uses Vitest for testing. Test projects and setups are configured via root and package-level configurations [vitest.config.js:1-11](), [packages/webcrack/vitest.config.ts:1-8]().

### Running Tests

```bash
# Run all tests
pnpm test

# Run tests in watch mode
pnpm test --watch
```

### Snapshot Testing

Vitest's `.toMatchInlineSnapshot()` assertion automatically generates expected output when you save the test file [CONTRIBUTING.md:31-38](). This eliminates manual snapshot writing. When snapshots are outdated, review the diff to ensure correctness and update them [CONTRIBUTING.md:37-38]().

Sources: [CONTRIBUTING.md:31-38](), [vitest.config.js:1-11](), [packages/webcrack/vitest.config.ts:1-8]()

### Test Debugging

The tests can be debugged by installing the [Vitest extension](https://marketplace.visualstudio.com/items?itemName=vitest.explorer) and right-clicking on the play icon in the VSCode gutter [CONTRIBUTING.md:40-41]().

Sources: [CONTRIBUTING.md:40-41]()

## Debugging Configurations

VSCode launch configurations provide two primary debugging workflows, defined in [.vscode/launch.json:1-35]().

### Deobfuscate tmp File Configuration

This configuration enables debugging the CLI locally against a temporary file [CONTRIBUTING.md:27-29]():

1. Create the file `packages/webcrack/tmp/test.js` and paste your code [CONTRIBUTING.md:28-28]().
2. Press `F5` and select **"Deobfuscate tmp file"** [CONTRIBUTING.md:20-21]().
3. The output will be saved in `tmp/webcrack-out` [CONTRIBUTING.md:29-29]().

This configuration executes `pnpm run tmp` with the current working directory set to `packages/webcrack` [.vscode/launch.json:11-16]().

Sources: [CONTRIBUTING.md:20-29](), [.vscode/launch.json:7-21]()

### Launch Playground Configuration

This configuration runs a development server and opens the playground in Chrome with debugging enabled [CONTRIBUTING.md:23-25]():

1. Press `F5` and select **"Launch playground"** [CONTRIBUTING.md:20-21]().
2. This triggers the pre-launch task **"Run playground dev server"** [.vscode/launch.json:32-32](), which runs `pnpm dev` in `apps/playground` [.vscode/tasks.json:7-12]().
3. Chrome opens `http://localhost:5173` [.vscode/launch.json:26-26]().

Sources: [CONTRIBUTING.md:23-25](), [.vscode/launch.json:22-33](), [.vscode/tasks.json:1-16]()

## Performance Optimization

Transform performance is critical because webcrack processes potentially large ASTs. The following techniques significantly reduce execution time.

### Named Visitor Keys

Instead of checking node types inside a generic `exit(path)` or `enter(path)` handler, specify the exact node type as a visitor key. This avoids executing the logic for every single node in the AST [CONTRIBUTING.md:49-56]().

```typescript
// Faster: only visits Identifier nodes
{
  Identifier: { 
    exit(path) { 
      // ... 
    } 
  }
}
```

### `noScope` Visitors

Babel normally tracks scope information by crawling the AST. If your transform doesn't use `path.scope`, add `noScope: true` to skip this expensive operation [CONTRIBUTING.md:58-67]().

```typescript
{
  Identifier(path) { ... },
  noScope: true,
}
```

### Merging Visitors

To only traverse the AST once and avoid missing nodes based on the order of visitors, use `applyTransforms` instead of multiple `applyTransform` calls [CONTRIBUTING.md:69-77]().

```typescript
// Faster: single traversal for both transforms
applyTransforms(ast, [transformA, transformB]);
```

### Renaming Bindings Fast

Babel's built-in `path.scope.rename()` can be slow. Use the `renameFast` utility to bypass conflict checks when they are not needed or handled elsewhere [CONTRIBUTING.md:79-87]().

```typescript
const binding = path.scope.getBinding('a')!;
renameFast(binding, 'b');
```

### Following References

When looking for specific nodes (like calls to a function), it is often faster to follow a binding's `referencePaths` rather than traversing the entire AST [CONTRIBUTING.md:89-104]().

```typescript
const binding = fooPath.scope.getBinding('foo')!;
for (const reference of binding.referencePaths) {
  if (matcher.match(reference.parent)) { ... }
}
```

Sources: [CONTRIBUTING.md:47-104]()

## Development Resources

The following external resources provide background knowledge for working with webcrack's AST-based architecture:

| Resource | Purpose |
|----------|---------|
| [Babel Handbook](https://github.com/jamiebuilds/babel-handbook/blob/master/translations/en/plugin-handbook.md) | Overview of AST and code transformations [CONTRIBUTING.md:108-108]() |
| [AST Explorer](https://astexplorer.net/) | Visualize the AST and test transforms [CONTRIBUTING.md:109-109]() |
| [@codemod/matchers](https://github.com/codemod-js/codemod/blob/main/packages/matchers/README.md) | Cleaner way of finding AST structures [CONTRIBUTING.md:110-110]() |
| [ReverseJS](https://steakenthusiast.github.io/) | Blog posts about creating deobfuscators with Babel [CONTRIBUTING.md:111-111]() |
| [Bubbl.es](https://jsbubbl.es) | Scope visualizer [CONTRIBUTING.md:112-112]() |
| [Vitest](https://vitest.dev/guide) | Documentation for the test runner [CONTRIBUTING.md:113-113]() |

Sources: [CONTRIBUTING.md:106-113]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [apps/docs/src/.vitepress/config.ts](apps/docs/src/.vitepress/config.ts)
- [apps/docs/src/index.md](apps/docs/src/index.md)
- [apps/web/netlify.toml](apps/web/netlify.toml)
- [packages/webcrack/esbuild.config.js](packages/webcrack/esbuild.config.js)
- [packages/webcrack/src/cjs-wrapper.ts](packages/webcrack/src/cjs-wrapper.ts)
- [packages/webcrack/src/transpile/index.ts](packages/webcrack/src/transpile/index.ts)
- [packages/webcrack/src/transpile/test/logical-assignments.test.ts](packages/webcrack/src/transpile/test/logical-assignments.test.ts)
- [packages/webcrack/src/transpile/test/nullish-coalescing-assignment.test.ts](packages/webcrack/src/transpile/test/nullish-coalescing-assignment.test.ts)
- [packages/webcrack/src/types/isolated-vm.d.ts](packages/webcrack/src/types/isolated-vm.d.ts)
- [packages/webcrack/src/unminify/index.ts](packages/webcrack/src/unminify/index.ts)
- [packages/webcrack/test/index.ts](packages/webcrack/test/index.ts)
- [packages/webcrack/tsconfig.build.json](packages/webcrack/tsconfig.build.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page documents the build system, CI/CD workflows, and publishing processes for the webcrack project. The system leverages **Turborepo** for task orchestration, **esbuild** for high-performance bundling, and **GitHub Actions** for automated testing and distribution.

## Build System Architecture

Webcrack uses a monorepo structure managed by `pnpm` workspaces [pnpm-workspace.yaml:1-4](). The build pipeline coordinates tasks across packages and applications.

### Task Orchestration & Workspace Configuration

Workspace settings and dependency execution are defined via workspace manifests and package scripts. The root workspace allows specific builds for native modules like `esbuild` and `isolated-vm` [pnpm-workspace.yaml:5-8]().

```mermaid
graph TD
    subgraph "Workspace & Task Configuration"
        pnpm_workspace["pnpm-workspace.yaml"]
        workflow_ci[".github/workflows/ci.yml"]
        workflow_pub[".github/workflows/publish.yml"]
    end

    subgraph "Code Entities & Execution"
        esbuild_config["packages/webcrack/esbuild.config.js"]
        tsconfig_build["packages/webcrack/tsconfig.build.json"]
        netlify_config["apps/web/netlify.toml"]
    end

    pnpm_workspace -->|"allows builds"| esbuild_config
    workflow_ci -->|"runs lint & typecheck"| tsconfig_build
    workflow_pub -->|"filters webcrack"| esbuild_config
    netlify_config -->|"builds web app"| esbuild_config
```
Sources: [pnpm-workspace.yaml:1-12](), [.github/workflows/ci.yml:12-57](), [.github/workflows/publish.yml:26-32]()

### Core Library Compilation (esbuild)

The `packages/webcrack` package uses a custom `esbuild.config.js` script to handle multi-format output (ESM and CJS).

1.  **Babel Import Plugin**: A custom `esbuild` plugin (`babelImportPlugin`) resolves compatibility issues with `@babel/traverse` and `@babel/generator` by intercepting imports and redirecting them to their respective `/lib/index.js` paths [packages/webcrack/esbuild.config.js:10-29]().
2.  **Entry Points**:
    *   `src/index.ts`: The main ESM entry point [packages/webcrack/esbuild.config.js:36]().
    *   `src/cjs-wrapper.ts`: A CommonJS wrapper that dynamically imports the ESM core to provide CJS compatibility [packages/webcrack/esbuild.config.js:41-43](), [packages/webcrack/src/cjs-wrapper.ts:1-6]().
    *   `src/cli.ts`: The command-line interface entry point [packages/webcrack/esbuild.config.js:50]().
3.  **Output**: Bundles are generated in the `dist/` directory with sourcemaps enabled and external package resolution [packages/webcrack/esbuild.config.js:57-62](). TypeScript type declarations are emitted separately via `tsconfig.build.json` [packages/webcrack/tsconfig.build.json:1-19]().

Sources: [packages/webcrack/esbuild.config.js:1-74](), [packages/webcrack/src/cjs-wrapper.ts:1-6](), [packages/webcrack/tsconfig.build.json:1-19]()

## CI/CD Workflows

Webcrack utilizes GitHub Actions for continuous integration and automated deployment.

### Continuous Integration (CI)

The `ci.yml` workflow runs on every push to `master` and on all pull requests [.github/workflows/ci.yml:3-7]().

*   **Lint Job**: Executes typechecking, ESLint, and code formatting verification on `ubuntu-latest` [.github/workflows/ci.yml:12-37]().
*   **Test Job**: Runs the test suite using `vitest` across a matrix of operating systems (`ubuntu-latest`, `windows-latest`) and Node.js versions (`22`, `24`, `26`) [.github/workflows/ci.yml:38-57]().

### Deployment and Publishing

#### npm Registry
The `publish.yml` workflow automates the release of the `webcrack` package to the npm registry upon GitHub release publication [.github/workflows/publish.yml:1-5]().

1.  **Build**: Installs dependencies via `pnpm ci` and runs `pnpm build --filter webcrack` [.github/workflows/publish.yml:23-28]().
2.  **Asset Preparation**: Copies the root `README.md` into the `packages/webcrack` build directory before release [.github/workflows/publish.yml:29]().
3.  **Publishing**: Executes `pnpm publish` with the `--provenance` flag for supply chain verification [.github/workflows/publish.yml:32]().

#### Web Playground
The web application (playground) is deployed on Netlify as defined in `apps/web/netlify.toml`, executing a Turborepo build filtered for the web application [apps/web/netlify.toml:1-3]().

| Platform | Trigger | Command / Action |
| :--- | :--- | :--- |
| **npm** | GitHub Release | `pnpm publish --filter webcrack --provenance` [.github/workflows/publish.yml:32]() |
| **Netlify** | Push to Master | `turbo run build --filter web` [apps/web/netlify.toml:3]() |

Sources: [.github/workflows/ci.yml:1-57](), [.github/workflows/publish.yml:1-32](), [apps/web/netlify.toml:1-3]()

## Data Flow: Source to Distribution

The following diagram illustrates how source TypeScript files are compiled via `esbuild.config.js` and distributed through publishing channels and CI verifications.

```mermaid
flowchart TD
    subgraph "Source Files"
        src_ts["packages/webcrack/src/index.ts"]
        cjs_wrap["packages/webcrack/src/cjs-wrapper.ts"]
        cli_ts["packages/webcrack/src/cli.ts"]
    end

    subgraph "Compilation Engine"
        esbuild_script["packages/webcrack/esbuild.config.js"]
    end

    subgraph "Distribution Outputs"
        esm_out["dist/index.js"]
        cjs_out["dist/index.cjs"]
        cli_out["dist/cli.js"]
        npm_reg["npm Registry"]
    end

    subgraph "Verification"
        ci_workflow[".github/workflows/ci.yml"]
        pub_workflow[".github/workflows/publish.yml"]
    end

    src_ts --> esbuild_script
    cjs_wrap --> esbuild_script
    cli_ts --> esbuild_script

    esbuild_script --> esm_out
    esbuild_script --> cjs_out
    esbuild_script --> cli_out

    esm_out --> pub_workflow
    cjs_out --> pub_workflow
    cli_out --> pub_workflow
    pub_workflow --> npm_reg

    ci_workflow -->|"runs vitest & linter"| src_ts
```

Sources: [packages/webcrack/esbuild.config.js:34-53](), [.github/workflows/publish.yml:1-32](), [.github/workflows/ci.yml:1-57]()

## Configuration Management

*   **TypeScript**: Declaration emission and build configurations are handled via `packages/webcrack/tsconfig.build.json` [packages/webcrack/tsconfig.build.json:1-19]().
*   **Workspace Build Permissions**: Native packages like `esbuild` and `isolated-vm` are explicitly permitted in `pnpm-workspace.yaml` [pnpm-workspace.yaml:5-8]().
*   **Testing Utilities**: Transformation tests use `testTransform` from `packages/webcrack/test/index.ts` to validate AST outputs via Babel parsers and visitors [packages/webcrack/test/index.ts:9-20]().

Sources: [packages/webcrack/tsconfig.build.json:1-19](), [pnpm-workspace.yaml:5-8](), [packages/webcrack/test/index.ts:9-20]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [apps/docs/src/guide/api.md](apps/docs/src/guide/api.md)
- [apps/docs/src/guide/cli.md](apps/docs/src/guide/cli.md)
- [apps/docs/src/guide/common-errors.md](apps/docs/src/guide/common-errors.md)
- [packages/webcrack/src/plugin.ts](packages/webcrack/src/plugin.ts)
- [packages/webcrack/test/plugins.test.ts](packages/webcrack/test/plugins.test.ts)

</details>



This document provides solutions to common issues encountered when installing, configuring, or running webcrack. It covers development environment problems, runtime errors, and deobfuscation failures.

For general setup instructions, see **5.1 Getting Started**. For build system issues, see **5.3 Build and Deployment**.

---

## Common Error Categories

Webcrack issues typically fall into one of these categories:

| Category | Symptoms | Primary Cause |
|----------|----------|---------------|
| Native Module Compatibility | Symbol errors, `DLOPEN_FAILED`, segmentation faults | Node.js version mismatch with `isolated-vm` |
| Package Manager Issues | Cannot find module errors | pnpm 10+ build script restrictions |
| Resource Exhaustion | Heap out of memory errors | Large bundles exceeding default memory limits |
| Deobfuscation Failures | `__DECODE_0__` placeholders in output | Unsupported obfuscator variants or Dead Code Injection |

---

## Native Module Compatibility Issues

### isolated-vm Symbol Errors

The `isolated-vm` package is a critical dependency used for safe code execution during string array deobfuscation. It requires native modules that must match your Node.js version exactly.

**Symptoms:**
- `isolated_vm.node: undefined symbol: _ZNK2v815ValueSerializer8Delegate20SupportsSharedValuesEv` [apps/docs/src/guide/common-errors.md:7]()
- `ERR_DLOPEN_FAILED` [apps/docs/src/guide/common-errors.md:8]()
- `Segmentation fault` [apps/docs/src/guide/common-errors.md:9]()

**Implementation Mapping: Sandbox Environment**
The following diagram bridges the high-level error to the specific code entities responsible for sandboxing.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Error["Symbol/Segmentation Fault"]
        Req["Node.js Requirements"]
    end

    subgraph "Code Entity Space"
        direction TB
        IVM["isolated-vm (npm package)"]
        CommonErrors["apps/docs/src/guide/common-errors.md"]
        Intro["apps/docs/src/guide/introduction.md"]
        CLI["webcrack CLI"]
    end

    Error -.->|documented in| CommonErrors
    Req -.->|specified in| Intro
    CLI -->|initializes| IVM
    IVM ---|fails on ABI mismatch| Error
```
Sources: [apps/docs/src/guide/common-errors.md:3-12](), [apps/docs/src/guide/introduction.md:15-17]()

**Root Cause:**
`isolated-vm` includes native C++ code compiled for specific Node.js ABI versions. Upgrading Node.js without rebuilding the package causes ABI mismatches [apps/docs/src/guide/common-errors.md:11]().

**Solutions:**
1.  **Verify Node.js version**: Ensure you are using a supported Node.js version.
2.  **Rebuild isolated-vm**: Run `npm rebuild isolated-vm` in your project directory or delete `node_modules/isolated-vm` and run `npm install` again [apps/docs/src/guide/common-errors.md:14]().
3.  **Disable snapshots (Node 20+)**: For some environments, snapshots must be disabled via `NODE_OPTIONS=--no-node-snapshot` [apps/docs/src/guide/common-errors.md:16-35]().

---

## Package Manager Issues

### Cannot Find Module Error

**Symptom:**
`Error: Cannot find module './out/isolated_vm'` [apps/docs/src/guide/common-errors.md:41]()

**Root Cause:**
pnpm 10 or later does not run `postinstall` scripts by default. Since `isolated-vm` relies on a post-install step to build or download its native binaries, the module remains incomplete [apps/docs/src/guide/common-errors.md:43]().

**Solution:**
Re-run the installation with explicit build permissions [apps/docs/src/guide/common-errors.md:45]():
```bash
pnpm install --allow-build=isolated-vm --force
```
Sources: [apps/docs/src/guide/common-errors.md:39-46]()

---

## Runtime Resource Issues

### Heap Out Of Memory

**Symptom:**
`FATAL ERROR: Ineffective mark-compacts near heap limit Allocation failed - JavaScript heap out of memory` [apps/docs/src/guide/common-errors.md:49]()

**Root Cause:**
Deobfuscating large bundles involves generating massive Abstract Syntax Trees (ASTs). Transformation passes and string array extraction can consume significant memory beyond Node's default limit [apps/docs/src/guide/common-errors.md:47-51]().

**Solution:**
Increase the heap size using the `--max-old-space-size` flag [apps/docs/src/guide/common-errors.md:51]().

**Memory Configuration Examples:**
- **Windows CLI**: `set NODE_OPTIONS=--max-old-space-size=8192 && webcrack bundle.js` [apps/docs/src/guide/common-errors.md:56]()
- **Linux/Mac CLI**: `NODE_OPTIONS="--max-old-space-size=8192" webcrack bundle.js` [apps/docs/src/guide/common-errors.md:60]()
- **Programmatic**: `node --max-old-space-size=8192 your-script.js` [apps/docs/src/guide/common-errors.md:68]()

Sources: [apps/docs/src/guide/common-errors.md:47-70]()

---

## Deobfuscation Failures

### `__DECODE_0__` Placeholders

**Symptom:**
Instead of actual strings, the output contains placeholders like `__DECODE_0__` [apps/docs/src/guide/common-errors.md:71]().

**Technical Flow: String Decoding Failure**
This diagram maps the deobfuscation logic to the failure state.

```mermaid
graph TD
    subgraph "Deobfuscation Pipeline"
        Input["Obfuscated JS"]
        Detect["String Array Detection"]
        Sandbox["isolated-vm Sandbox"]
        Decode["Decoder Function Execution"]
    end

    subgraph "Failure States"
        Placeholders["__DECODE_N__ Placeholders"]
        DeadCode["Dead Code Injection"]
        Forked["Forked obfuscator.io"]
    end

    Input --> Detect
    Detect --> Sandbox
    Sandbox --> Decode
    Decode -->|Failure| Placeholders
    DeadCode -.->|Causes| Failure
    Forked -.->|Causes| Failure
```
Sources: [apps/docs/src/guide/common-errors.md:71-75]()

**Root Cause:**
The deobfuscator failed to decode a string from the detected string array [apps/docs/src/guide/common-errors.md:71-73](). This typically occurs in:
1.  **Forked obfuscator versions**: Changes in the decoder logic that webcrack doesn't recognize [apps/docs/src/guide/common-errors.md:74]().
2.  **Dead Code Injection**: The presence of decoy decoders or injected code that breaks the extraction logic [apps/docs/src/guide/common-errors.md:74]().

**Solution:**
If you encounter these placeholders, it is considered a bug in the detection patterns. You should [open an issue](https://github.com/j4k0xb/webcrack/issues/new?assignees=&labels=bug&projects=&template=bug_report.yml) on GitHub with the obfuscated code sample [apps/docs/src/guide/common-errors.md:76]().

Sources: [apps/docs/src/guide/common-errors.md:71-76]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/docs/src/concepts/unminify.md](apps/docs/src/concepts/unminify.md)
- [apps/docs/src/guide/introduction.md](apps/docs/src/guide/introduction.md)
- [apps/playground/vite.config.ts](apps/playground/vite.config.ts)
- [packages/webcrack/src/ast-utils/transform.ts](packages/webcrack/src/ast-utils/transform.ts)
- [packages/webcrack/src/deobfuscate/index.ts](packages/webcrack/src/deobfuscate/index.ts)
- [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts](packages/webcrack/src/deobfuscate/inline-decoded-strings.ts)
- [packages/webcrack/src/deobfuscate/string-array.ts](packages/webcrack/src/deobfuscate/string-array.ts)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap)
- [packages/webcrack/src/index.ts](packages/webcrack/src/index.ts)
- [packages/webcrack/src/unminify/test/sequence.test.ts](packages/webcrack/src/unminify/test/sequence.test.ts)
- [packages/webcrack/src/unminify/transforms/sequence.ts](packages/webcrack/src/unminify/transforms/sequence.ts)
- [packages/webcrack/src/unpack/path.ts](packages/webcrack/src/unpack/path.ts)
- [packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap](packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap)
- [packages/webcrack/test/transforms.test.ts](packages/webcrack/test/transforms.test.ts)
- [packages/webcrack/tsconfig.json](packages/webcrack/tsconfig.json)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the `webcrack` codebase. It serves as a reference for engineers to bridge the gap between high-level reverse engineering concepts and their specific implementations.

## Abstract Syntax Tree (AST) Concepts

The fundamental data structure used by `webcrack` to represent and transform JavaScript code.

### AST Node
A structural element of the source code (e.g., a `VariableDeclaration`, `FunctionDeclaration`, or `Literal`). `webcrack` uses the Babel parser and types for these nodes.
- **Code Pointer**: [packages/webcrack/src/index.ts:1-3]()

### Path / NodePath
A wrapper around an AST node that provides metadata about its position in the tree, its parent, and its scope. It is the primary object manipulated within transforms.
- **Code Pointer**: [packages/webcrack/src/deobfuscate/string-array.ts:1-2]()

### Matcher
A declarative pattern-matching utility from `@codemod/matchers` used to identify specific code structures without manual, nested `if` checks.
- **Code Pointer**: [packages/webcrack/src/index.ts:4-5]()

Sources: [packages/webcrack/src/index.ts:1-5](), [packages/webcrack/src/deobfuscate/string-array.ts:1-2]()

---

## Deobfuscation Terminology

Terms related to reversing patterns generated by tools like [obfuscator.io](https://github.com/javascript-obfuscator/javascript-obfuscator).

### String Array
A large array containing all the strings used in an obfuscated script. These strings are often encrypted or encoded and accessed via decoders.
- **Code Pointer**: [packages/webcrack/src/deobfuscate/string-array.ts:13-19]()
- **Code Pointer**: [packages/webcrack/src/deobfuscate/index.ts:33-38]()

### Decoder
A function responsible for retrieving and decrypting strings from the string array.
- **Code Pointer**: [packages/webcrack/src/deobfuscate/decoder.ts:1-10]()
- **Code Pointer**: [packages/webcrack/src/deobfuscate/index.ts:44-49]()

### Array Rotator
A self-executing function that shifts the elements of the string array by a certain offset to prevent simple index-based recovery.
- **Code Pointer**: [packages/webcrack/src/deobfuscate/array-rotator.ts:1-10]()
- **Code Pointer**: [packages/webcrack/src/deobfuscate/index.ts:41]()

### Sandbox
An isolated execution environment (using `isolated-vm` in Node or an `iframe` in browsers) used to safely execute deobfuscation logic (like decoders) to recover original values.
- **Code Pointer**: [packages/webcrack/src/index.ts:101-104]()

### `__DECODE_0__`
A placeholder string inserted by `webcrack` when the sandbox fails to execute a decoder function or when a string cannot be recovered.
- **Code Pointer**: [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts:28-30]()

Sources: [packages/webcrack/src/deobfuscate/string-array.ts:13-19](), [packages/webcrack/src/deobfuscate/index.ts:33-49](), [packages/webcrack/src/index.ts:101-104](), [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts:28-30]()

---

## Bundler & Unpacking Concepts

Terms related to identifying and extracting original modules from a bundled file.

### Bundle
A single JavaScript file containing multiple modules, typically generated by Webpack or Browserify.
- **Code Pointer**: [packages/webcrack/src/index.ts:49-51]()

### Unpack
The process of identifying the bundler's "bootstrap" code and extracting the individual modules into separate files.
- **Code Pointer**: [packages/webcrack/src/index.ts:217]()

### Mapping
A user-provided configuration that associates specific code patterns (via matchers) with desired file paths during the unpack stage.
- **Code Pointer**: [packages/webcrack/src/index.ts:89-100]()

Sources: [packages/webcrack/src/index.ts:49-51](), [packages/webcrack/src/index.ts:89-100](), [packages/webcrack/src/index.ts:217]()

---

## Webcrack Internal System

### Transform
An object implementing specific logic to modify the AST. Transforms can be synchronous (`Transform`) or asynchronous (`AsyncTransform`).
- **Code Pointer**: [packages/webcrack/src/ast-utils/transform.ts:91-104]()

### Stage
A specific phase in the `webcrack` pipeline where plugins can be executed.
- **Code Pointer**: [packages/webcrack/src/index.ts:154-220]()

### Plugin
A user-defined extension that hooks into a stage to perform custom AST manipulations.
- **Code Pointer**: [packages/webcrack/src/index.ts:24-29]()

### Mangle / InferName
The process of renaming obfuscated or minified variables to something more descriptive based on their usage.
- **Code Pointer**: [packages/webcrack/src/index.ts:81-84]()

Sources: [packages/webcrack/src/ast-utils/transform.ts:91-104](), [packages/webcrack/src/index.ts:24-29](), [packages/webcrack/src/index.ts:81-84](), [packages/webcrack/src/index.ts:154-220]()

---

## Data Flow & System Mapping

### Deobfuscation Logic Flow
This diagram bridges natural language reverse engineering concepts to the concrete functions and classes in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["StringRecovery"]
        B["CodeCleaning"]
        C["FlowNormalization"]
    end

    subgraph "CodeEntitySpace"
        D["VMDecoder"]
        E["findStringArray"]
        F["findDecoders"]
        G["deadCode"]
        H["controlFlowSwitch"]
        I["mergeStrings"]
    end

    A --> E
    A --> F
    A --> D
    B --> G
    B --> I
    C --> H
```
Sources: [packages/webcrack/src/deobfuscate/index.ts:33-78](), [packages/webcrack/src/deobfuscate/string-array.ts:21-113]()

### Pipeline Execution & Transform Application
This diagram illustrates how the `webcrack` orchestrator executes sequential transformation steps using `applyTransform` and `applyTransforms`.

```mermaid
graph LR
    subgraph "PipelineOrchestrator"
        P["parse"] --> Prep["applyTransforms"]
        Prep --> Deob["applyTransformAsync"]
        Deob --> Unmin["applyTransforms"]
        Unmin --> Gen["generate"]
        Gen --> Unpack["unpackAST"]
    end

    subgraph "TransformInterface"
        T1["Transform"]
        T2["AsyncTransform"]
        T3["TransformState"]
    end

    Prep -.-> T1
    Deob -.-> T2
    Unmin -.-> T3
```
Sources: [packages/webcrack/src/index.ts:127-222](), [packages/webcrack/src/ast-utils/transform.ts:7-42]()

---

## Summary Table of Key Utilities

| Utility | File Path | Purpose |
| :--- | :--- | :--- |
| `applyTransforms` | [packages/webcrack/src/ast-utils/transform.ts]() | Orchestrates multiple AST transforms in a single pass. |
| `applyTransform` | [packages/webcrack/src/ast-utils/transform.ts]() | Executes a single transform with options. |
| `findStringArray` | [packages/webcrack/src/deobfuscate/string-array.ts]() | Locates the obfuscator string array pattern in the AST. |
| `inlineDecodedStrings` | [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts]() | Replaces decoder calls with decoded string literals. |
| `sequence` | [packages/webcrack/src/unminify/transforms/sequence.ts]() | Expands comma-separated sequence expressions into statements. |

Sources: [packages/webcrack/src/ast-utils/transform.ts:44-68](), [packages/webcrack/src/deobfuscate/string-array.ts:21-113](), [packages/webcrack/src/deobfuscate/inline-decoded-strings.ts:9-34](), [packages/webcrack/src/unminify/transforms/sequence.ts:5-75]()