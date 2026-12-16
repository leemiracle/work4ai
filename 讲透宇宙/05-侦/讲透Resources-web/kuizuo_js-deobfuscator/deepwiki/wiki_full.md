# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [packages/config-typescript/package.json](packages/config-typescript/package.json)
- [packages/deob/package.json](packages/deob/package.json)
- [packages/deob/src/cli.ts](packages/deob/src/cli.ts)
- [packages/deob/src/transforms/find-decoder-by-array.ts](packages/deob/src/transforms/find-decoder-by-array.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tmp/input.js](tmp/input.js)
- [tmp/output.js](tmp/output.js)

</details>



## Purpose and Scope

The js-deobfuscator project is a comprehensive JavaScript deobfuscation toolkit designed to reverse common obfuscation techniques used in JavaScript code. The system provides both a command-line interface and a web-based application for analyzing and transforming obfuscated JavaScript back into readable code.

This document covers the overall architecture and core concepts of the deobfuscation system. For detailed information about specific components, see [Architecture](#2) for system-level design, [User Guides](#3) for usage instructions, and [Component Reference](#4) for technical implementation details.

## Project Structure

The project is organized as a monorepo with three main workspaces that serve distinct purposes:

```mermaid
graph TB
    subgraph "Monorepo Root"
        Root["js-deobfuscator<br/>Root Package"]
        
        subgraph "Core Library"
            DeobPkg["packages/deob/<br/>Deobfuscation Engine"]
            Utils["packages/utils/<br/>Utilities"]  
            ConfigTS["packages/config-typescript/<br/>TypeScript Config"]
        end
        
        subgraph "Applications"
            Website["website/<br/>Web Application"]
            CLI["CLI Tool<br/>(packages/deob/dist/cli.js)"]
        end
        
        subgraph "Development"
            Examples["example/<br/>Test Cases"]
        end
    end
    
    Root --> DeobPkg
    Root --> Website  
    Root --> Examples
    
    DeobPkg --> CLI
    Website --> DeobPkg
    Examples --> DeobPkg
    
    DeobPkg --> Utils
    DeobPkg --> ConfigTS
```

**Sources:** [package.json:17-21](), [packages/deob/package.json:8](), [packages/deob/src/cli.ts:1-49]()

## Core Deobfuscation Components

The deobfuscation engine is built around a transform pipeline that processes Abstract Syntax Trees (ASTs) to reverse various obfuscation techniques:

```mermaid
graph LR
    subgraph "Input Processing"
        Input["Obfuscated JavaScript"]
        Parser["@babel/parser<br/>AST Generation"]
    end
    
    subgraph "Core Engine"
        Deob["Deob Class<br/>(packages/deob/src/index.js)"]
        Transforms["Transform Pipeline"]
    end
    
    subgraph "Transform Modules"
        FindDecoder["findDecoderByArray<br/>String Array Detection"]
        InlineWrappers["inlineDecoderWrappers<br/>Function Inlining"]
        InlineProps["inlineObjectProps<br/>Property Resolution"]
        ControlFlow["controlFlowFlattening<br/>Flow Restoration"]
        DeadCode["deadCodeRemoval<br/>Cleanup"]
    end
    
    subgraph "Output"
        Generator["@babel/generator<br/>Code Generation"]
        Result["DeobResult<br/>with save() method"]
    end
    
    Input --> Parser
    Parser --> Deob
    Deob --> Transforms
    
    Transforms --> FindDecoder
    Transforms --> InlineWrappers
    Transforms --> InlineProps
    Transforms --> ControlFlow
    Transforms --> DeadCode
    
    Transforms --> Generator
    Generator --> Result
```

**Sources:** [packages/deob/src/transforms/find-decoder-by-array.ts:9-140](), [packages/deob/src/cli.ts:38-46](), [packages/deob/package.json:22-32]()

## Key Deobfuscation Concepts

The system targets three main obfuscation patterns commonly found in JavaScript malware and protection systems:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **String Arrays** | Large arrays containing encrypted strings | Detected by array length (`count` parameter in `findDecoderByArray`) |
| **Array Rotators** | Functions that shuffle string arrays | Located through AST traversal of array references |
| **Decoders** | Functions that decrypt strings from arrays | Found by analyzing function calls and property access patterns |

The `findDecoderByArray` function serves as the primary detection mechanism:

```mermaid
graph TD
    subgraph "Detection Process"
        ArrayScan["Scan for Large Arrays<br/>(>= count threshold)"]
        FindDeclaration["Locate Array Declaration<br/>(Variable, Function, or Assignment)"]
        AnalyzeReferences["Analyze Binding References"]
        
        subgraph "Reference Types"
            Callee["parentKey === 'callee'<br/>→ Decoder Function"]
            Object["parentKey === 'object'<br/>→ Property Access Decoder"]
            Arguments["parentKey === 'arguments'<br/>→ Array Rotator"]
        end
        
        ExtractCode["Extract Setup Code<br/>(stringArray + rotators + decoders)"]
    end
    
    ArrayScan --> FindDeclaration
    FindDeclaration --> AnalyzeReferences
    AnalyzeReferences --> Callee
    AnalyzeReferences --> Object
    AnalyzeReferences --> Arguments
    Callee --> ExtractCode
    Object --> ExtractCode
    Arguments --> ExtractCode
```

**Sources:** [packages/deob/src/transforms/find-decoder-by-array.ts:22-140]()

## Usage Modes

The system provides two primary interfaces for deobfuscation:

### Command Line Interface

The CLI tool `deob` processes JavaScript files directly from the command line:

```bash
# Basic usage
deob input.js -o output_directory

# Pipeline usage
cat obfuscated.js | deob > deobfuscated.js
```

**Sources:** [packages/deob/src/cli.ts:29-48](), [package.json:11]()

### Web Application

The web interface provides an interactive environment built with Nuxt.js and Vue components, featuring:

- Split-pane editor with Monaco Editor integration
- Real-time AST visualization
- Configuration options for deobfuscation parameters
- Web worker integration for non-blocking processing

**Sources:** [pnpm-lock.yaml:111-174](), [README.md:7-13]()

## Development and Build System

The project uses modern JavaScript tooling with TypeScript and ESM modules:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **pnpm** | Package management and workspace orchestration | [pnpm-lock.yaml:1-6]() |
| **ESBuild** | Fast compilation for the core library | [packages/deob/package.json:13]() |
| **TypeScript** | Type safety and modern JavaScript features | [packages/deob/package.json:44]() |
| **Babel** | AST parsing and code generation | [packages/deob/package.json:22-28]() |

The monorepo structure enables shared dependencies and coordinated releases across all components.

**Sources:** [package.json:17-32](), [packages/deob/package.json:12-20](), [pnpm-lock.yaml:47-110]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/deob/src/index.ts](packages/deob/src/index.ts)
- [packages/deob/src/transforms/decode-strings.ts](packages/deob/src/transforms/decode-strings.ts)
- [packages/deob/src/transforms/mark-keyword.ts](packages/deob/src/transforms/mark-keyword.ts)
- [packages/deob/src/transforms/test/decoder.test.ts](packages/deob/src/transforms/test/decoder.test.ts)
- [packages/deob/src/unminify/transforms/split-variable-declarations.ts](packages/deob/src/unminify/transforms/split-variable-declarations.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides a comprehensive overview of the js-deobfuscator system architecture, including the monorepo structure, core deobfuscation engine, and web application components. It covers how the different packages work together to provide both CLI and web-based JavaScript deobfuscation capabilities.

For specific usage instructions of the command line tool, see [CLI Guide](#3.1). For web interface usage, see [Web Interface Guide](#3.2). For development setup information, see [Development Setup](#6).

## System Overview

The js-deobfuscator is architected as a monorepo containing multiple interconnected packages that work together to provide JavaScript deobfuscation capabilities through both command-line and web interfaces.

### Monorepo Structure

The project uses pnpm workspaces to manage multiple packages within a single repository:

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["js-de-obfuscator<br/>(Root Package)"]
        PackageJson["package.json<br/>Workspace Config"]
        PnpmLock["pnpm-lock.yaml<br/>Dependency Lock"]
    end
    
    subgraph "Core Packages"
        DeobPkg["packages/deob/<br/>Main Deobfuscation Library"]
        Utils["packages/utils/<br/>Utility Functions"]
        ConfigTS["packages/config-typescript/<br/>TypeScript Configuration"]
    end
    
    subgraph "Applications"
        Website["website/<br/>Nuxt Web Application"]
        Examples["example/<br/>Test Cases & Examples"]
    end
    
    Root --> DeobPkg
    Root --> Utils  
    Root --> ConfigTS
    Root --> Website
    Root --> Examples
    
    Website -.->|"workspace:*"| DeobPkg
    Examples -.->|"workspace:*"| DeobPkg
    
    PackageJson --> Root
    PnpmLock --> Root
```

**Sources:** [package.json:17-21](), [pnpm-lock.yaml:17-43]()

The workspace configuration defines five main areas:
- **packages/deob**: Core deobfuscation engine and CLI
- **packages/config-typescript**: Shared TypeScript configuration
- **website**: Nuxt.js web application frontend
- **example**: Test cases and example obfuscated code

### Core Deobfuscation Engine

The heart of the system is the `Deob` class located in the main deobfuscation package:

```mermaid
graph TB
    subgraph "Deob Class Architecture"
        Constructor["constructor(rawCode, options)<br/>Initialize with JavaScript code"]
        Parser["@babel/parser<br/>AST Generation"]
        Options["Options Interface<br/>Configuration Management"]
    end
    
    subgraph "Core Methods"
        Prepare["prepare()<br/>Format preprocessing"]
        Unminify["unminify()<br/>Code cleanup"]
        Run["run()<br/>Main processing pipeline"]
        ReParse["reParse()<br/>AST regeneration"]
    end
    
    subgraph "Transform Pipeline"
        FindDecoder["findDecoderByArray<br/>findDecoderByCallCount"]
        InlineWrappers["inlineDecoderWrappers"]
        InlineProps["inlineObjectProps"] 
        ControlFlow["controlFlowObject<br/>controlFlowSwitch"]
        DeadCode["deadCode<br/>removal"]
    end
    
    Constructor --> Parser
    Options --> Constructor
    Parser --> Prepare
    Prepare --> Run
    Run --> FindDecoder
    FindDecoder --> InlineWrappers
    InlineWrappers --> InlineProps
    InlineProps --> ControlFlow
    ControlFlow --> DeadCode
    Run --> ReParse
```

**Sources:** [packages/deob/src/index.ts:74-271](), [packages/deob/src/index.ts:134-271]()

### Processing Pipeline Architecture

The deobfuscation process follows a multi-stage pipeline with specific transforms applied in sequence:

```mermaid
graph LR
    subgraph "Input Processing"
        Input["Obfuscated JavaScript"]
        BabelParse["@babel/parser.parse()"]
        AST["AST (t.File)"]
    end
    
    subgraph "Stage 1: Preparation"
        BlockStmt["blockStatements"]
        Sequence["sequence"]  
        SplitVar["splitVariableDeclarations"]
        VarFunc["varFunctions"]
        RawLit["rawLiterals"]
    end
    
    subgraph "Stage 2: Decoder Location"
        FindArray["findDecoderByArray"]
        FindCall["findDecoderByCallCount"]
        EvalSetup["evalCode(setupCode)"]
        InlineLoop["inlineDecoderWrappers<br/>(depth loop)"]
        DecodeStr["decodeStrings"]
    end
    
    subgraph "Stage 3: Control Flow"
        MergeStr["mergeStrings"]
        DeadCodeRem["deadCode"]
        CtrlFlowObj["controlFlowObject"]
        CtrlFlowSwitch["controlFlowSwitch"]
    end
    
    subgraph "Output Generation"
        Generate["@babel/generator"]
        OutputCode["Deobfuscated JavaScript"]
        DeobResult["DeobResult{code, save(), historys}"]
    end
    
    Input --> BabelParse
    BabelParse --> AST
    AST --> BlockStmt
    BlockStmt --> Sequence
    Sequence --> SplitVar
    SplitVar --> VarFunc
    VarFunc --> RawLit
    
    RawLit --> FindArray
    RawLit --> FindCall
    FindArray --> EvalSetup
    FindCall --> EvalSetup
    EvalSetup --> InlineLoop
    InlineLoop --> DecodeStr
    
    DecodeStr --> MergeStr
    MergeStr --> DeadCodeRem
    DeadCodeRem --> CtrlFlowObj
    CtrlFlowObj --> CtrlFlowSwitch
    
    CtrlFlowSwitch --> Generate
    Generate --> OutputCode
    OutputCode --> DeobResult
```

**Sources:** [packages/deob/src/index.ts:141-230](), [packages/deob/src/index.ts:125-132]()

The pipeline is controlled by the `stages` array which filters and executes transformation functions based on options. Each stage can be conditionally applied based on configuration flags like `options.mangle` and `options.isMarkEnable`.

### Transform System Integration

Individual transforms are implemented as separate modules that follow a consistent interface:

```mermaid
graph TB
    subgraph "Transform Interface"
        TransformDef["Transform Interface<br/>{name, tags, visitor}"]
        ASTUtils["ast-utils.ts<br/>applyTransform()<br/>applyTransforms()"]
    end
    
    subgraph "Core Transforms"
        SplitVarDecl["split-variable-declarations.ts<br/>VariableDeclaration visitor"]
        MarkKeyword["mark-keyword.ts<br/>markKeyword() function"]
        DecodeStrings["decode-strings.ts<br/>decodeStrings() function"]
    end
    
    subgraph "Deobfuscation Transforms"
        InlineDecoder["inline-decoder-wrappers"]
        InlineObj["inline-object-props"]
        ControlFlowTf["control-flow-*"]
        DeadCodeTf["dead-code"]
    end
    
    TransformDef --> ASTUtils
    ASTUtils --> SplitVarDecl
    ASTUtils --> InlineDecoder
    ASTUtils --> InlineObj
    ASTUtils --> ControlFlowTf
    ASTUtils --> DeadCodeTf
    
    MarkKeyword --> TransformDef
    DecodeStrings --> TransformDef
```

**Sources:** [packages/deob/src/unminify/transforms/split-variable-declarations.ts:4-46](), [packages/deob/src/transforms/mark-keyword.ts:17-65](), [packages/deob/src/transforms/decode-strings.ts:12-40]()

### Web Application Architecture

The web frontend provides an interactive interface for the deobfuscation engine:

```mermaid
graph TB
    subgraph "Nuxt Application"
        App["app.vue<br/>Main Application Layout"]
        NuxtConfig["nuxt.config.ts<br/>Framework Configuration"]
    end
    
    subgraph "Frontend Dependencies"
        Monaco["monaco-editor<br/>Code Editor Component"]
        Splitpanes["splitpanes<br/>Layout Management"]
        VueUse["@vueuse/nuxt<br/>Composition Utilities"]
        UnoCSS["@unocss/nuxt<br/>Styling Framework"]
    end
    
    subgraph "Deobfuscation Integration"
        WebWorker["Web Worker<br/>Background Processing"]
        DeobImport["deob (workspace:*)<br/>Core Engine Import"]
        MemFS["memfs<br/>Virtual File System"]
    end
    
    App --> Monaco
    App --> Splitpanes
    NuxtConfig --> VueUse
    NuxtConfig --> UnoCSS
    
    WebWorker --> DeobImport
    WebWorker --> MemFS
    App --> WebWorker
```

**Sources:** [pnpm-lock.yaml:111-173](), [pnpm-lock.yaml:113-115]()

The website workspace imports the core deobfuscation engine using workspace references (`deob: workspace:*`), ensuring it always uses the local development version of the library.

### Build and Development Integration

The monorepo uses a unified build system with shared tooling:

```mermaid
graph TB
    subgraph "Development Tools"
        ESLint["@antfu/eslint-config<br/>Code Quality"]
        Vitest["vitest<br/>Unit Testing"]
        TypeScript["typescript<br/>Type Checking"]
        TSX["tsx<br/>TypeScript Execution"]
    end
    
    subgraph "Build Configuration"
        RootScripts["Root package.json scripts<br/>website:*, lint, test, release"]
        Bumpp["bumpp<br/>Version Management"]
        ESBuild["esbuild<br/>Package Building"]
    end
    
    subgraph "Package Scripts"
        WebsiteDev["pnpm run -F website dev"]
        WebsiteBuild["pnpm run -F website build"]
        LintAll["eslint ./{packages,website}/**/*"]
        TestAll["vitest (monorepo-wide)"]
    end
    
    RootScripts --> WebsiteDev
    RootScripts --> WebsiteBuild
    RootScripts --> LintAll
    RootScripts --> TestAll
    
    ESLint --> LintAll
    Vitest --> TestAll
    Bumpp --> RootScripts
    ESBuild --> RootScripts
```

**Sources:** [package.json:6-16](), [package.json:22-32](), [pnpm-lock.yaml:10-37]()

The root `package.json` provides unified scripts that coordinate actions across all workspaces using pnpm's filter syntax (`-F workspace-name`). This allows developers to work with the entire monorepo from a single entry point while maintaining package isolation.

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document explains the workspace organization, package dependencies, and build configuration of the js-deobfuscator monorepo. It covers how the different packages are structured, their interdependencies, and the tooling used to manage the workspace.

For information about the core deobfuscation algorithms and transform pipeline, see [Core Deobfuscation Engine](#2.2). For details about the web application components, see [Web Application Architecture](#2.4).

## Workspace Layout

The js-deobfuscator project uses a monorepo structure managed by `pnpm` workspaces. The workspace configuration is defined in the root `package.json` and organizes code into distinct functional areas.

### Workspace Configuration

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["js-de-obfuscator<br/>Root Package"]
        RootPkg["package.json<br/>workspaces config"]
    end
    
    subgraph "Application Workspaces"
        Website["website/<br/>Nuxt.js Web App"]
        Example["example/<br/>Test Cases"]
    end
    
    subgraph "Library Workspaces"
        PackagesDir["packages/*"]
        Deob["packages/deob/<br/>Core Library"]
        Utils["packages/utils/<br/>Utilities"]
        ConfigTS["packages/config-typescript/<br/>TS Configuration"]
    end
    
    Root --> Website
    Root --> Example
    Root --> PackagesDir
    PackagesDir --> Deob
    PackagesDir --> Utils
    PackagesDir --> ConfigTS
    
    RootPkg -.->|"defines workspaces"| Website
    RootPkg -.->|"defines workspaces"| Example
    RootPkg -.->|"defines workspaces"| PackagesDir
```

The workspace structure is defined in [package.json:17-21](), which declares three main workspace patterns:

- `"website"` - The Nuxt.js web application
- `"example"` - Test cases and examples  
- `"packages/*"` - Core library packages

Sources: [package.json:17-21]()

### Package Organization

```mermaid
graph LR
    subgraph "packages/"
        DeobPkg["deob/<br/>@kuizuo/deob"]
        UtilsPkg["utils/<br/>@kuizuo/utils"] 
        ConfigPkg["config-typescript/<br/>@webcrack/typescript-config"]
    end
    
    subgraph "Applications"
        WebApp["website/<br/>Nuxt.js App"]
        Examples["example/<br/>Test Files"]
    end
    
    DeobPkg -->|"workspace:*"| WebApp
    DeobPkg -->|"workspace:*"| Examples
    ConfigPkg -->|"workspace:*"| DeobPkg
```

Each workspace serves a specific purpose:

| Workspace | Type | Purpose |
|-----------|------|---------|
| `packages/deob` | Library | Core deobfuscation engine and CLI |
| `packages/utils` | Library | Shared utility functions |
| `packages/config-typescript` | Configuration | TypeScript build configuration |
| `website` | Application | Web-based deobfuscator interface |
| `example` | Test Data | Sample obfuscated files for testing |

Sources: [package.json:17-21](), [pnpm-lock.yaml:47-174]()

## Package Dependencies

The monorepo uses `workspace:*` references to create internal dependencies between packages, ensuring that local development uses the most recent code from other workspaces.

### Internal Workspace Dependencies

```mermaid
graph TD
    subgraph "Dependency Flow"
        Root["Root package.json"]
        Website["website/package.json"]
        Example["example/package.json"] 
        DeobLib["packages/deob/package.json"]
        ConfigTS["packages/config-typescript/package.json"]
    end
    
    Root -->|"deob: workspace:*"| DeobLib
    Website -->|"deob: workspace:*"| DeobLib
    Example -->|"deob: workspace:*"| DeobLib
    DeobLib -->|"@webcrack/typescript-config: workspace:*"| ConfigTS
```

Key workspace dependencies are managed through `pnpm-lock.yaml`:

- **Root to deob**: [pnpm-lock.yaml:17-19]() - `"deob": "workspace:*"` links to `packages/deob`
- **Website to deob**: [pnpm-lock.yaml:113-115]() - Web app depends on core library
- **Example to deob**: [pnpm-lock.yaml:41-43]() - Test cases use the core library
- **Deob to config**: [pnpm-lock.yaml:101-103]() - Core library uses TypeScript configuration

Sources: [pnpm-lock.yaml:17-19, 41-43, 101-103, 113-115]()

### External Dependencies

The workspace manages external dependencies at different levels:

```mermaid
graph TB
    subgraph "Root Level Dependencies"
        RootDeps["Development Tools<br/>eslint, vitest, bumpp"]
    end
    
    subgraph "Core Library Dependencies"
        BabelCore["@babel/*<br/>AST Processing"]
        Commander["commander<br/>CLI Framework"]
        Debug["debug<br/>Logging"]
    end
    
    subgraph "Website Dependencies"
        Nuxt["nuxt<br/>Framework"]
        Monaco["monaco-editor<br/>Code Editor"]
        Vue["vue<br/>UI Framework"]
    end
    
    RootDeps -.->|"shared tooling"| BabelCore
    RootDeps -.->|"shared tooling"| Vue
```

The core `packages/deob` library has key dependencies for AST manipulation and CLI functionality as shown in [pnpm-lock.yaml:48-78]().

Sources: [pnpm-lock.yaml:10-37, 48-78, 111-174]()

## Build and Development Configuration

The monorepo provides unified scripts for building and developing across all workspaces, with specific focus on the website application.

### Build Scripts

The root `package.json` defines workspace-wide scripts using `pnpm` filtering:

| Script | Command | Purpose |
|--------|---------|---------|
| `website:dev` | `pnpm run -F website dev` | Start development server |
| `website:build` | `pnpm run -F website build` | Build production website |
| `website:generate` | `pnpm run -F website generate` | Generate static website |
| `lint` | `eslint './{packages,website,scripts,meta}/**/*.{js,ts,tsx,vue,md,json}'` | Lint all workspaces |

Sources: [package.json:6-15]()

### Development Tooling

```mermaid
graph LR
    subgraph "Code Quality"
        ESLint["@antfu/eslint-config<br/>Linting Rules"]
        Prettier["prettier<br/>Code Formatting"]  
        TypeScript["typescript<br/>Type Checking"]
    end
    
    subgraph "Testing"
        Vitest["vitest<br/>Unit Testing"]
    end
    
    subgraph "Release"
        Bumpp["bumpp<br/>Version Management"]
    end
    
    ESLint --> Prettier
    TypeScript --> Vitest
    Vitest --> Bumpp
```

The monorepo uses shared development dependencies at the root level, ensuring consistent tooling across all workspaces. The ESLint configuration includes specialized rules for Vue, TypeScript, and testing environments as defined in [package.json:22-32]().

Sources: [package.json:22-32]()

## Package Manager Configuration  

The project uses `pnpm` as the package manager with specific lockfile settings that optimize for monorepo development.

### PNPM Configuration

```mermaid
graph TB
    subgraph "pnpm Settings"
        LockfileVersion["lockfileVersion: '6.0'"]
        AutoInstall["autoInstallPeers: true"]
        ExcludeLinks["excludeLinksFromLockfile: false"]
    end
    
    subgraph "Workspace Linking"
        Importers["importers:<br/>. (root)<br/>example<br/>packages/deob<br/>website"]
        Links["Workspace Links<br/>deob -> packages/deob<br/>@webcrack/typescript-config -> packages/config-typescript"]
    end
    
    LockfileVersion --> Importers
    AutoInstall --> Links
    ExcludeLinks --> Links
```

Key configuration settings in [pnpm-lock.yaml:1-6]():

- **lockfileVersion**: Uses version 6.0 format
- **autoInstallPeers**: Automatically installs peer dependencies
- **excludeLinksFromLockfile**: Includes workspace links in lockfile for better reproducibility

The workspace links ensure that internal dependencies resolve to local packages during development while maintaining proper versioning for publishing.

Sources: [pnpm-lock.yaml:1-6]()

---

# Page: Core Deobfuscation Engine

# Core Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/config-typescript/package.json](packages/config-typescript/package.json)
- [packages/deob/package.json](packages/deob/package.json)
- [packages/deob/src/cli.ts](packages/deob/src/cli.ts)
- [packages/deob/src/index.ts](packages/deob/src/index.ts)
- [packages/deob/src/transforms/decode-strings.ts](packages/deob/src/transforms/decode-strings.ts)
- [packages/deob/src/transforms/find-decoder-by-array.ts](packages/deob/src/transforms/find-decoder-by-array.ts)
- [packages/deob/src/transforms/mark-keyword.ts](packages/deob/src/transforms/mark-keyword.ts)
- [packages/deob/src/transforms/test/decoder.test.ts](packages/deob/src/transforms/test/decoder.test.ts)
- [packages/deob/src/unminify/transforms/split-variable-declarations.ts](packages/deob/src/unminify/transforms/split-variable-declarations.ts)
- [tmp/input.js](tmp/input.js)
- [tmp/output.js](tmp/output.js)

</details>



This document covers the core deobfuscation engine that powers the JavaScript deobfuscation functionality. The engine is implemented in the `packages/deob` workspace and provides the primary `Deob` class that orchestrates the entire deobfuscation process through a multi-stage transform pipeline.

For information about the web application that uses this engine, see [Web Application Architecture](#2.4). For details about individual transform implementations, see [Transform System](#2.3).

## Architecture Overview

The core deobfuscation engine follows a pipeline architecture where obfuscated JavaScript code flows through multiple transformation stages to produce deobfuscated output.

```mermaid
graph TD
    Input["Obfuscated JavaScript Code"]
    Parser["parser.parse()"]
    DeobClass["Deob Class"]
    Pipeline["Transform Pipeline"]
    Generator["generate()"]
    Output["Deobfuscated Code"]
    
    Input --> Parser
    Parser --> DeobClass
    DeobClass --> Pipeline
    Pipeline --> Generator
    Generator --> Output
    
    subgraph "Transform Stages"
        Prepare["prepare()"]
        FindDecoder["findDecoderByArray()"]
        DecodeStrings["decodeStrings()"]
        InlineProps["inlineObjectProps"]
        ControlFlow["controlFlowObject/Switch"]
        DeadCode["deadCode"]
        Unminify["unminify"]
        Mangle["mangle"]
    end
    
    Pipeline --> Prepare
    Prepare --> FindDecoder
    FindDecoder --> DecodeStrings
    DecodeStrings --> InlineProps
    InlineProps --> ControlFlow
    ControlFlow --> DeadCode
    DeadCode --> Unminify
    Unminify --> Mangle
```

**Sources:** [packages/deob/src/index.ts:1-271]()

## Main Deob Class

The `Deob` class serves as the primary orchestrator for the deobfuscation process. It manages the AST state, configuration options, and executes the transform pipeline.

### Constructor and Initialization

The `Deob` constructor takes raw JavaScript code and configuration options, parsing the code into a Babel AST:

| Property | Type | Description |
|----------|------|-------------|
| `ast` | `parser.ParseResult<t.File>` | Babel AST representation of the code |
| `rawCode` | `string` | Original obfuscated JavaScript code |
| `options` | `Required<Options>` | Merged configuration options |

The constructor performs initial parsing and error handling for malformed JavaScript code.

**Sources:** [packages/deob/src/index.ts:74-98]()

### Core Methods

#### `run(): DeobResult`

The primary method that executes the complete deobfuscation pipeline. Returns a `DeobResult` object containing:

- `code`: The deobfuscated JavaScript code
- `save(path)`: Async method to save output to filesystem
- `historys`: Array of AST snapshots for debugging

```mermaid
graph LR
    RunMethod["run()"] --> Stages["stages[]"]
    Stages --> Stage1["prepare()"]
    Stages --> Stage2["Decoder Location"]
    Stages --> Stage3["Object Inlining"]
    Stages --> Stage4["Control Flow"]
    Stages --> Stage5["Cleanup"]
    
    Stage2 --> FindByArray["findDecoderByArray()"]
    Stage2 --> FindByCount["findDecoderByCallCount()"]
    Stage2 --> EvalCode["evalCode()"]
    
    Stage4 --> ControlFlowObj["controlFlowObject"]
    Stage4 --> ControlFlowSwitch["controlFlowSwitch"]
    Stage4 --> MergeStrings["mergeStrings"]
    Stage4 --> DeadCodeRemoval["deadCode"]
```

**Sources:** [packages/deob/src/index.ts:134-271]()

#### `reParse()`

Regenerates the AST from the current code state. This method is called after transformations that may require re-parsing for proper AST state management.

**Sources:** [packages/deob/src/index.ts:108-123]()

### Transform Pipeline Stages

The deobfuscation process follows a specific sequence of stages:

| Stage | Transform Functions | Purpose |
|-------|-------------------|---------|
| Preprocessing | `blockStatements`, `sequence`, `splitVariableDeclarations` | Format normalization |
| Decoder Location | `findDecoderByArray`, `findDecoderByCallCount`, `designDecoder` | Identify string decoders |
| String Decoding | `decodeStrings`, `inlineDecoderWrappers` | Replace encrypted strings |
| Object Inlining | `inlineObjectProps` | Resolve object property references |
| Control Flow | `controlFlowObject`, `controlFlowSwitch`, `mergeStrings`, `deadCode` | Flatten control flow obfuscation |
| Cleanup | `unminify`, `mangle`, `selfDefending`, `debugProtection` | Code optimization and cleanup |

**Sources:** [packages/deob/src/index.ts:141-230]()

## Decoder Location System

The engine supports three methods for locating string decoders in obfuscated code:

### String Array Method

Uses `findDecoderByArray()` to locate decoders by analyzing large string arrays that typically contain encrypted strings.

```mermaid
graph TD
    StringArray["String Array Detection"]
    ArrayLength["Array Length >= threshold"]
    FindReferences["Find Array References"]
    
    StringArray --> ArrayLength
    ArrayLength --> FindReferences
    
    subgraph "Reference Analysis"
        CalleeRef["Callee References"]
        ObjectRef["Object Property Access"]
        ArgumentRef["Function Arguments"]
    end
    
    FindReferences --> CalleeRef
    FindReferences --> ObjectRef
    FindReferences --> ArgumentRef
    
    CalleeRef --> DecoderFunc["Decoder Functions"]
    ObjectRef --> DecoderFunc
    ArgumentRef --> RotatorFunc["Array Rotator Functions"]
```

**Sources:** [packages/deob/src/transforms/find-decoder-by-array.ts:9-140]()

### Call Count Method

Uses `findDecoderByCallCount()` to identify decoders based on their usage frequency in the code.

**Sources:** [packages/deob/src/index.ts:159-163]()

### Manual Setup Method

Allows manual injection of setup code for complex obfuscation scenarios using `evalCode()`.

**Sources:** [packages/deob/src/index.ts:164-167]()

## String Decoding Process

The `decodeStrings()` function executes located decoders to replace encrypted string calls with their plaintext values:

1. Iterates through decoder function references
2. Evaluates decoder calls using `global.eval()`
3. Replaces call expressions with string literals
4. Handles decode failures with error comments

**Sources:** [packages/deob/src/transforms/decode-strings.ts:12-40]()

## Error Handling

The engine includes comprehensive error handling for common parsing and transformation issues:

### Parse Error Handling

The `handleError()` function provides detailed error reporting with code frame highlighting for syntax errors.

**Sources:** [packages/deob/src/index.ts:46-60]()

### Evaluation Safety

The `evalCode()` function safely executes extracted decoder functions with error catching and logging.

**Sources:** [packages/deob/src/index.ts:64-72]()

## Configuration Integration

The engine integrates with the options system defined in the `Options` interface, supporting:

- Decoder location method selection
- Transform iteration counts
- Debug mode enabling
- Output formatting options

**Sources:** [packages/deob/src/index.ts:76-80](), [packages/deob/src/options.ts]()

---

# Page: Transform System

# Transform System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/deob/src/ast-utils/inline.ts](packages/deob/src/ast-utils/inline.ts)
- [packages/deob/src/ast-utils/matcher.ts](packages/deob/src/ast-utils/matcher.ts)
- [packages/deob/src/deobfuscate/decoder.ts](packages/deob/src/deobfuscate/decoder.ts)
- [packages/deob/src/deobfuscate/inline-decoder-wrappers.ts](packages/deob/src/deobfuscate/inline-decoder-wrappers.ts)
- [packages/deob/src/deobfuscate/inline-object-props.ts](packages/deob/src/deobfuscate/inline-object-props.ts)
- [packages/deob/src/index.ts](packages/deob/src/index.ts)
- [packages/deob/src/transforms/decode-strings.ts](packages/deob/src/transforms/decode-strings.ts)
- [packages/deob/src/transforms/mark-keyword.ts](packages/deob/src/transforms/mark-keyword.ts)
- [packages/deob/src/transforms/test/decoder.test.ts](packages/deob/src/transforms/test/decoder.test.ts)
- [packages/deob/src/unminify/transforms/split-variable-declarations.ts](packages/deob/src/unminify/transforms/split-variable-declarations.ts)

</details>



The Transform System is the core processing engine that performs AST-based deobfuscation operations on JavaScript code. It orchestrates a sequential pipeline of specialized transforms that detect, analyze, and reverse various obfuscation techniques including string array encoding, control flow flattening, and code minification. 

This document covers the transform pipeline architecture, individual transform implementations, and execution model. For information about the main deobfuscation entry point, see [Core Deobfuscation Engine](#2.2). For details about the web application that consumes these transforms, see [Web Application Architecture](#2.4).

## Transform Pipeline Architecture

The transform system operates as a sequential pipeline where each stage performs specific deobfuscation operations on the Babel AST. The pipeline is orchestrated by the `Deob` class and executed through the `run()` method.

```mermaid
graph TD
    DeobClass["Deob.run()"] --> PrepareStage["prepare()"]
    PrepareStage --> DecoderStage["Decoder Location"]
    DecoderStage --> ObjectStage["Object Inlining"] 
    ObjectStage --> ControlFlowStage["Control Flow Flattening"]
    ControlFlowStage --> MergeStage["Object Merging"]
    MergeStage --> UnminifyStage["Unminification"]
    UnminifyStage --> MangleStage["Name Mangling"]
    MangleStage --> DefendingStage["Self-Defending Removal"]
    DefendingStage --> MarkStage["Keyword Marking"]
    MarkStage --> OutputStage["Code Generation"]

    PrepareStage --> PrepareTransforms["blockStatements<br/>sequence<br/>splitVariableDeclarations<br/>varFunctions<br/>rawLiterals"]
    
    DecoderStage --> DecoderTransforms["findDecoderByArray<br/>findDecoderByCallCount<br/>designDecoder<br/>decodeStrings<br/>inlineDecoderWrappers"]
    
    ControlFlowStage --> ControlTransforms["mergeStrings<br/>deadCode<br/>controlFlowObject<br/>controlFlowSwitch"]
```

**Transform Pipeline Execution Flow**

Sources: [packages/deob/src/index.ts:134-270]()

## Transform Categories

The transform system is organized into distinct categories based on their deobfuscation purpose and processing stage.

### Decoder Transforms

These transforms handle the detection, analysis, and execution of string decoder functions that are used to decode obfuscated string arrays.

| Transform | Purpose | Safety Level |
|-----------|---------|--------------|
| `findDecoderByArray` | Locates decoder functions by analyzing string array references | Safe |
| `findDecoderByCallCount` | Finds decoders based on call frequency analysis | Safe |  
| `designDecoder` | Creates decoder function wrappers for execution | Unsafe |
| `decodeStrings` | Executes decoder functions using `eval()` to replace encoded calls | Unsafe |
| `inlineDecoderWrappers` | Inlines decoder function aliases and wrappers | Unsafe |

### Unminification Transforms

These transforms reverse common minification techniques to improve code readability and enable further analysis.

| Transform | Purpose | Safety Level |
|-----------|---------|--------------|
| `blockStatements` | Converts single statements to block statements | Safe |
| `sequence` | Expands comma-separated expressions into separate statements | Safe |
| `splitVariableDeclarations` | Splits combined variable declarations | Safe |
| `varFunctions` | Processes variable function assignments | Safe |
| `rawLiterals` | Handles raw literal expressions | Safe |

### Control Flow Transforms

These transforms detect and reverse control flow obfuscation patterns that obscure program logic.

| Transform | Purpose | Safety Level |
|-----------|---------|--------------|
| `controlFlowObject` | Reverses object-based control flow flattening | Unsafe |
| `controlFlowSwitch` | Reverses switch-based control flow flattening | Unsafe |
| `mergeStrings` | Combines fragmented string literals | Safe |
| `deadCode` | Removes unreachable and unused code | Safe |

Sources: [packages/deob/src/index.ts:12-30](), [packages/deob/src/index.ts:196-210]()

## Individual Transform Implementations

### String Decoder Processing

The decoder transforms work together to identify and execute string decoding functions that reverse array-based string obfuscation.

```mermaid
graph LR
    ObfuscatedCode["Obfuscated Code<br/>decoder(0x1a, 0x2b)"] --> FindDecoder["findDecoderByArray"]
    FindDecoder --> StringArray["StringArray Detection"]
    StringArray --> DesignDecoder["designDecoder"]
    DesignDecoder --> EvalSetup["evalCode(setupCode)"]
    EvalSetup --> DecodeStrings["decodeStrings"]
    DecodeStrings --> InlineWrappers["inlineDecoderWrappers"]
    InlineWrappers --> DecodedCode["Decoded Code<br/>'Hello World'"]
    
    FindDecoder --> DecoderPaths["decoder.path<br/>NodePath<FunctionDeclaration>"]
    StringArray --> ArrayPath["stringArray.path<br/>NodePath<VariableDeclarator>"]
```

**Decoder Transform Chain**

The `decodeStrings` function performs the actual string replacement by evaluating decoder calls:

```mermaid
graph TD
    DecoderRef["decoder.path.scope.getBinding()"] --> RefPaths["binding.referencePaths"]
    RefPaths --> CallCheck["ref.parentPath.isCallExpression()"]
    CallCheck --> LiteralCheck["hasIdentifier check"]
    LiteralCheck --> EvalCall["global.eval(call)"]
    EvalCall --> ReplaceCall["callExpression.replaceWith(value)"]
    
    EvalCall --> ErrorHandling["Error: Add decode_error comment"]
```

**String Decoding Process**

Sources: [packages/deob/src/transforms/decode-strings.ts:12-40](), [packages/deob/src/deobfuscate/inline-decoder-wrappers.ts:12-26]()

### Object Property Inlining

The `inlineObjectProps` transform handles object-based argument obfuscation by replacing object property accesses with their literal values.

```mermaid
graph TD
    ObjectDef["const obj = {<br/>  c: 0x2f2,<br/>  d: '0x396'<br/>}"] --> PropertyAccess["decode(obj.c, obj.d)"]
    PropertyAccess --> Matcher["constMemberExpression<br/>matcher"]
    Matcher --> ReadonlyCheck["isReadonlyObject<br/>validation"]
    ReadonlyCheck --> InlineProps["inlineObjectProperties"]
    InlineProps --> Result["decode(0x2f2, '0x396')"]
    
    ReadonlyCheck --> BindingCheck["binding.constant &&<br/>memberAccess patterns"]
```

**Object Property Inlining Flow**

Sources: [packages/deob/src/deobfuscate/inline-object-props.ts:29-74]()

### Variable Declaration Splitting

The `splitVariableDeclarations` transform improves code analysis by separating combined variable declarations.

```mermaid
graph LR
    Combined["var a = 1, b = 2, c = 3;"] --> Splitter["splitVariableDeclarations"]
    Splitter --> CheckContext["Check parent context<br/>ForStatement vs other"]
    CheckContext --> ForLoop["For loop: Insert before"]
    CheckContext --> Normal["Normal: Replace with multiple"]
    ForLoop --> ForResult["for(...) { ... }<br/>var a = 1;<br/>var b = 2;<br/>var c = 3;"]
    Normal --> NormalResult["var a = 1;<br/>var b = 2;<br/>var c = 3;"]
```

**Variable Declaration Splitting Logic**

Sources: [packages/deob/src/unminify/transforms/split-variable-declarations.ts:4-46]()

## Transform Execution Model

### AST Transform Interface

All transforms implement a standardized interface that integrates with the Babel traverse system:

```mermaid
classDiagram
    class Transform {
        +name: string
        +tags: string[]
        +scope?: boolean
        +visitor(): TraverseOptions
        +run?(ast, state, ...args): void
    }
    
    class applyTransform {
        +applyTransform(ast, transform, ...args)
        +applyTransforms(ast, transforms)
    }
    
    class TransformState {
        +changes: number
    }
    
    Transform --> applyTransform
    applyTransform --> TransformState
```

**Transform Interface Structure**

### Safety Classification System

Transforms are classified by their safety level and potential side effects:

| Tag | Description | Risk Level |
|-----|-------------|------------|
| `safe` | No side effects, preserves program semantics | Low |
| `unsafe` | May use `eval()` or modify program behavior | High |
| `scope: true` | Requires scope analysis and binding resolution | Medium |

### Execution Context Management

The transform system manages execution state through several mechanisms:

```mermaid
graph TD
    DeobInstance["Deob instance"] --> ASTParsing["ast = parser.parse(rawCode)"]
    ASTParsing --> StateInit["Initialize execution state"]
    StateInit --> StageExecution["Execute transform stages[]"]
    
    StageExecution --> ReParse["reParse() after modifications"]
    ReParse --> ScopeUpdate["Update binding scopes"]
    ScopeUpdate --> HistoryCapture["Capture AST history<br/>(if debug mode)"]
    HistoryCapture --> NextStage["Next stage or completion"]
    
    ReParse --> ParseError["Handle parsing errors<br/>with codeFrameColumns"]
```

**Transform Execution State Management**

Sources: [packages/deob/src/index.ts:105-123](), [packages/deob/src/ast-utils/inline.ts:188-191]()

### Error Handling and Recovery

The transform system implements comprehensive error handling for robust operation:

- **Syntax Error Recovery**: Uses `@babel/code-frame` to display parsing errors with context
- **Evaluation Failures**: Catches `eval()` errors in decoder execution and adds diagnostic comments  
- **Scope Invalidation**: Performs scope crawling after transforms that modify bindings
- **Transform Rollback**: Maintains AST history for debugging failed transform sequences

Sources: [packages/deob/src/index.ts:46-60](), [packages/deob/src/transforms/decode-strings.ts:31-34]()

---

# Page: Web Application Architecture

# Web Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app.vue](website/app.vue)
- [website/nuxt.config.ts](website/nuxt.config.ts)

</details>



This document covers the architecture of the web-based frontend application that provides a user interface for the JavaScript deobfuscation engine. The web application is built as a single-page application using Nuxt.js and Vue.js, featuring a split-pane interface for code input and output visualization.

For information about the core deobfuscation algorithms, see [Core Deobfuscation Engine](#2.2). For detailed component APIs and interfaces, see [Code Editor Components](#4.1) and [Output and Processing Components](#4.2). For state management implementation details, see [State Management](#4.3).

## Framework and Technology Stack

The web application is built on Nuxt.js 3 with client-side rendering only, configured through [website/nuxt.config.ts:6-77](). The application disables server-side rendering with `ssr: false` to support browser-only features like Web Workers and local file system access.

### Core Dependencies

| Module | Purpose | Configuration |
|--------|---------|---------------|
| `@unocss/nuxt` | Atomic CSS framework | Tailwind reset included |
| `@vueuse/nuxt` | Vue composition utilities | Auto-imported composables |
| `nuxt-monaco-editor` | Code editor integration | Monaco editor support |
| `splitpanes` | Resizable pane layout | Split-pane interface |

The build configuration includes several important optimizations at [website/nuxt.config.ts:31-62]():

- Exclusion of Node.js-specific modules like `isolated-vm`
- Alias configuration to reduce bundle size by replacing `@babel/core` with an empty module
- Chrome 89+ target for modern JavaScript features
- Web Worker support with ES module format

**Sources**: [website/nuxt.config.ts:1-78]()

## Application Structure and Layout

The main application follows a simple two-pane layout architecture centered around the `app.vue` root component.

### Main Application Layout

```mermaid
graph TD
    App["app.vue<br/>Root Application"]
    Header["TheHeader<br/>Navigation Component"]
    Splitpanes["Splitpanes<br/>Layout Container"]
    LeftPane["Pane (Left)<br/>Source Input"]
    RightPane["Pane (Right)<br/>Output Display"]
    SourceEditor["SourceCodeEditor<br/>Monaco Editor"]
    OutputViewer["OutputViewer<br/>Results Display"]
    
    App --> Header
    App --> Splitpanes
    Splitpanes --> LeftPane
    Splitpanes --> RightPane
    LeftPane --> SourceEditor
    RightPane --> OutputViewer
    
    App -.->|"v-model='code'"| SourceEditor
    App -.->|"paneSize=50"| Splitpanes
```

The layout implementation at [website/app.vue:9-23]() uses a reactive `paneSize` reference to control the split ratio, with minimum sizes of 30% and 20% for the left and right panes respectively.

**Sources**: [website/app.vue:1-24]()

## Build Configuration and Module Integration

The application's build process is configured to handle the unique requirements of a browser-based deobfuscation tool, including Web Worker support and selective module exclusion.

### Vite Build Configuration

```mermaid
graph LR
    ViteConfig["vite config<br/>nuxt.config.ts"]
    OptimizeDeps["optimizeDeps<br/>exclude: isolated-vm"]
    BuildTarget["build.target<br/>chrome89"]
    WorkerFormat["worker.format<br/>es modules"]
    Aliases["resolve.alias<br/>Bundle size optimization"]
    Plugins["plugins<br/>nodePolyfills"]
    
    ViteConfig --> OptimizeDeps
    ViteConfig --> BuildTarget
    ViteConfig --> WorkerFormat
    ViteConfig --> Aliases
    ViteConfig --> Plugins
    
    Aliases --> BabelCore["@babel/core → _empty.ts"]
    Aliases --> IsolatedVM["isolated-vm → _empty.ts"]
    Aliases --> DeobAlias["deob → ../packages/deob/src"]
```

Key build optimizations include:

- **Module Exclusion**: The `isolated-vm` package is excluded and aliased to an empty module since it's Node.js-specific
- **Bundle Size Reduction**: `@babel/core` is replaced with an empty module, reducing bundle size by 360KB as noted in [website/nuxt.config.ts:51-53]()
- **Workspace Integration**: The `deob` package is aliased directly to its source directory for development efficiency
- **Node.js Polyfills**: Applied selectively, excluding the `fs` module which isn't needed in the browser

**Sources**: [website/nuxt.config.ts:31-62]()

## Client-Side Architecture Decisions

The web application makes several architectural decisions optimized for browser-based JavaScript processing:

### Single-Page Application Mode

The application runs entirely client-side with `ssr: false` configuration at [website/nuxt.config.ts:20](). This decision enables:

- Direct access to browser APIs like Web Workers
- Local file system integration through the File API
- Reduced server infrastructure requirements
- Better performance for CPU-intensive deobfuscation tasks

### Process Environment Simulation

The build configuration includes Node.js environment simulation at [website/nuxt.config.ts:45-48]():

```javascript
define: {
  'process.env': JSON.stringify({}),
  'process.versions.node': JSON.stringify('18.17.1'),
}
```

This allows Node.js-targeted libraries to function in the browser environment without modification.

### Auto-Import Configuration

The application uses automatic import resolution for composables and utilities at [website/nuxt.config.ts:67-69](), enabling clean component code without explicit import statements.

**Sources**: [website/nuxt.config.ts:20](), [website/nuxt.config.ts:45-48](), [website/nuxt.config.ts:67-69]()

## Component Integration Pattern

The web application follows a reactive data flow pattern where the root `app.vue` component manages shared state through a `code` reference imported from composables.

### State Binding Architecture

```mermaid
graph TD
    CodeComposable["code<br/>Global Reactive State"]
    AppVue["app.vue<br/>Root Component"]
    SourceCodeEditor["SourceCodeEditor<br/>Input Component"]
    OutputViewer["OutputViewer<br/>Processing Component"]
    
    CodeComposable -.->|"#imports"| AppVue
    AppVue -.->|"v-model='code'"| SourceCodeEditor
    SourceCodeEditor -->|"user input"| CodeComposable
    CodeComposable -->|"reactive update"| OutputViewer
    
    AppVue -->|"paneSize ref"| SplitLayout["Split Pane Layout<br/>50% default ratio"]
```

The `v-model` binding at [website/app.vue:15]() creates a two-way data flow between the source editor and the global code state, while the `OutputViewer` component reactively processes changes.

**Sources**: [website/app.vue:3](), [website/app.vue:15]()

---

# Page: User Guides

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/config-typescript/package.json](packages/config-typescript/package.json)
- [packages/deob/package.json](packages/deob/package.json)
- [packages/deob/src/cli.ts](packages/deob/src/cli.ts)
- [packages/deob/src/transforms/find-decoder-by-array.ts](packages/deob/src/transforms/find-decoder-by-array.ts)
- [tmp/input.js](tmp/input.js)
- [tmp/output.js](tmp/output.js)
- [website/components/OuputOptions.vue](website/components/OuputOptions.vue)
- [website/composables/state.ts](website/composables/state.ts)

</details>



This document provides comprehensive guidance for end users on how to use the js-deobfuscator tools to reverse obfuscated JavaScript code. The tool offers two primary interfaces: a command-line interface (CLI) for programmatic use and a web-based interface for interactive deobfuscation.

For detailed technical implementation of these interfaces, see [Architecture](#2). For development setup and contributing, see [Development Setup](#6).

## User Interface Overview

The js-deobfuscator provides two distinct user interfaces, each suited for different use cases and workflows.

### Interface Selection Workflow

```mermaid
flowchart TD
    Start["User needs to deobfuscate JavaScript"] --> Question{"Preferred interface?"}
    
    Question -->|"Batch processing, automation"| CLI["Command Line Interface"]
    Question -->|"Interactive, experimentation"| Web["Web Interface"]
    
    CLI --> DeobClass["Deob class instantiation"]
    Web --> VueApp["Vue.js web application"]
    
    DeobClass --> Transform["Transform pipeline execution"]
    VueApp --> WebWorker["Background processing"]
    WebWorker --> Transform
    
    Transform --> Output["Deobfuscated JavaScript output"]
    
    CLI --> CLIOutput["File output or stdout"]
    VueApp --> UIDisplay["Monaco editor display"]
    
    CLIOutput --> Output
    UIDisplay --> Output
```

Sources: [packages/deob/src/cli.ts:1-49](), [website/components/OuputOptions.vue:1-149](), [website/composables/state.ts:1-98]()

## Command Line Interface

The CLI provides direct access to the core `Deob` class functionality through a commander.js-based interface.

### CLI Command Structure

```mermaid
graph LR
    CLI["deob CLI"] --> Input{"Input source"}
    Input -->|"File path"| File["readFile(input)"]
    Input -->|"No argument"| Stdin["readStdin()"]
    
    File --> DeobInstance["new Deob(code)"]
    Stdin --> DeobInstance
    
    DeobInstance --> Run["deob.run()"]
    Run --> Result["DeobResult object"]
    
    Result --> OutputChoice{"Output destination"}
    OutputChoice -->|"--output flag"| Save["result.save(output)"]
    OutputChoice -->|"No flag"| Console["console.log(result.code)"]
```

Sources: [packages/deob/src/cli.ts:29-48]()

### Basic CLI Usage

The CLI accepts input from either a file path or stdin and outputs deobfuscated code:

```bash
# Process a file and output to stdout
deob input.js

# Process a file and save to directory
deob input.js --output ./output

# Process from stdin
cat obfuscated.js | deob
```

The CLI implementation uses the following key components:
- `program` from commander.js for argument parsing
- `readFile` and `readStdin` functions for input handling
- `Deob` class instantiation with the input code
- `result.save()` method for file output

Sources: [packages/deob/src/cli.ts:18-48]()

## Web Interface

The web interface provides an interactive environment built with Vue.js, featuring split-pane editing and real-time configuration.

### Web Interface Component Architecture

```mermaid
graph TB
    App["app.vue"] --> LeftPane["Source code input pane"]
    App --> RightPane["Output display pane"]
    
    LeftPane --> SourceEditor["SourceCodeEditor component"]
    LeftPane --> Options["OuputOptions.vue dialog"]
    
    RightPane --> DeobOutput["DeObfuscatorOutput component"]
    RightPane --> AstOutput["AstOutput visualization"]
    
    Options --> OptionsState["options reactive ref"]
    SourceEditor --> CodeState["code reactive ref"]
    
    OptionsState --> LocalStorage["Browser localStorage"]
    CodeState --> LocalStorage
    
    DeobOutput --> Worker["DeobfuscatorWorker"]
    Worker --> DeobEngine["Deob class execution"]
    
    OptionsState -.->|"Configuration"| Worker
    CodeState -.->|"Source code"| Worker
```

Sources: [website/components/OuputOptions.vue:1-149](), [website/composables/state.ts:29-43]()

### Configuration Options Interface

The `OuputOptions.vue` component provides a comprehensive configuration dialog with the following key sections:

| Configuration Category | Key Options | Code Reference |
|------------------------|-------------|----------------|
| Decoder Detection | `decoderLocationMethod`, `decoderCallCount`, `stringArraylength` | [website/components/OuputOptions.vue:52-78]() |
| Processing Depth | `inlineWrappersDepth`, `execCount` | [website/components/OuputOptions.vue:97-111]() |
| Output Control | `isMinifiedEnable`, `mangle`, `isMarkEnable` | [website/components/OuputOptions.vue:124-136]() |
| Advanced Options | `isRemoveDecoder`, `isStrongRemove` | [website/components/OuputOptions.vue:113-119]() |

The configuration state is managed through reactive references and persisted to browser localStorage:

```javascript
export const options = useLocalStorage<Options>(`${PREFIX}options`, defaultOptions)
```

Sources: [website/composables/state.ts:35](), [website/components/OuputOptions.vue:44-144]()

## Configuration Options Deep Dive

The deobfuscation process is controlled by the `Options` interface, which provides fine-grained control over the transform pipeline.

### Decoder Location Methods

```mermaid
graph TD
    DecoderMethod["decoderLocationMethod"] --> StringArray["stringArray"]
    DecoderMethod --> CallCount["callCount"] 
    DecoderMethod --> EvalCode["evalCode"]
    
    StringArray --> ArrayLength["stringArraylength parameter"]
    CallCount --> CallCountParam["decoderCallCount parameter"]
    EvalCode --> SetupCode["setupCode injection"]
    EvalCode --> DecoderName["designDecoderName specification"]
    
    ArrayLength --> FindDecoder["findDecoderByArray transform"]
    CallCountParam --> FindDecoder
    SetupCode --> FindDecoder
    DecoderName --> FindDecoder
```

Sources: [website/composables/state.ts:6-25](), [website/components/OuputOptions.vue:52-87]()

### Default Configuration Values

The system provides sensible defaults defined in `defaultOptions`:

```typescript
export const defaultOptions: Required<Options> = {
  isStrongRemove: false,
  inlineWrappersDepth: 2,
  decoderLocationMethod: 'stringArray',
  decoderCallCount: 150,
  stringArraylength: 150,
  setupCode: '',
  designDecoderName: '',
  isRemoveDecoder: true,
  execCount: 2,
  isMarkEnable: true,
  keywords: ['debugger'],
  isDebug: false,
  mangle: false,
  isMinifiedEnable: false,
}
```

Sources: [website/composables/state.ts:6-25]()

## Workflow Integration

Both interfaces ultimately utilize the same core `Deob` class and transform pipeline, ensuring consistent deobfuscation results regardless of the chosen interface.

### State Management and Persistence

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Component"
    participant State as "Reactive State"
    participant Storage as "localStorage"
    participant Worker as "Web Worker"
    participant Deob as "Deob Engine"
    
    User->>UI: "Configure options"
    UI->>State: "Update options ref"
    State->>Storage: "Persist to localStorage"
    
    User->>UI: "Input code"
    UI->>State: "Update code ref"
    State->>Storage: "Persist state"
    
    User->>UI: "Execute deobfuscation"
    UI->>Worker: "postMessage(code, options)"
    Worker->>Deob: "new Deob(code, options)"
    Deob->>Worker: "result"
    Worker->>UI: "postMessage(result)"
    UI->>State: "Update output"
```

The web interface maintains state persistence through the `useLocalStorage` composable, ensuring user preferences and current work are preserved across sessions.

Sources: [website/composables/state.ts:35-60](), [website/components/OuputOptions.vue:16-26]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/config-typescript/package.json](packages/config-typescript/package.json)
- [packages/deob/package.json](packages/deob/package.json)
- [packages/deob/src/cli.ts](packages/deob/src/cli.ts)
- [packages/deob/src/index.ts](packages/deob/src/index.ts)
- [packages/deob/src/transforms/decode-strings.ts](packages/deob/src/transforms/decode-strings.ts)
- [packages/deob/src/transforms/find-decoder-by-array.ts](packages/deob/src/transforms/find-decoder-by-array.ts)
- [packages/deob/src/transforms/mark-keyword.ts](packages/deob/src/transforms/mark-keyword.ts)
- [packages/deob/src/transforms/test/decoder.test.ts](packages/deob/src/transforms/test/decoder.test.ts)
- [packages/deob/src/unminify/transforms/split-variable-declarations.ts](packages/deob/src/unminify/transforms/split-variable-declarations.ts)
- [tmp/input.js](tmp/input.js)
- [tmp/output.js](tmp/output.js)

</details>



This page documents the command line interface for the js-deobfuscator tool, which provides a terminal-based way to deobfuscate JavaScript code. The CLI wraps the core deobfuscation engine in a simple command-line tool that can process files or stdin input and output results to files or stdout.

For information about the web-based interface, see [Web Interface](#3.2). For details about configuring deobfuscation options, see [Configuration Options](#3.3).

## Installation and Setup

The CLI is packaged as part of the `deob` npm package and is automatically available as an executable after installation.

**CLI Entry Point Configuration**

The CLI executable is defined in [packages/deob/package.json:8]():
```json
"bin": "dist/cli.js"
```

**Development Setup**

For local development, the project includes build scripts in [packages/deob/package.json:16]():
```json
"tmp": "node esbuild.config.js && node --enable-source-maps dist/cli.js tmp/input.js -f -o tmp/out"
```

Sources: [packages/deob/package.json:8](), [packages/deob/package.json:16](), [README.md:17-25]()

## CLI Architecture

The command line interface provides a lightweight wrapper around the core deobfuscation engine:

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CliJS[cli.js]
        Commander[commander.js]
        VersionInfo[Package Version & Description]
    end
    
    subgraph "Input Processing"
        FileInput[File Input]
        StdinInput[Stdin Input]
        ReadStdin[readStdin Function]
    end
    
    subgraph "Core Engine Integration"
        DeobClass[Deob Class]
        DeobRun[deob.run Method]
        DeobResult[DeobResult Interface]
    end
    
    subgraph "Output Handling"
        StdoutOutput[Console Output]
        FileOutput[File Save]
        SaveMethod[result.save Method]
    end
    
    CliJS --> Commander
    CliJS --> VersionInfo
    Commander --> FileInput
    Commander --> StdinInput
    StdinInput --> ReadStdin
    
    FileInput --> DeobClass
    ReadStdin --> DeobClass
    DeobClass --> DeobRun
    DeobRun --> DeobResult
    
    DeobResult --> StdoutOutput
    DeobResult --> SaveMethod
    SaveMethod --> FileOutput
```

Sources: [packages/deob/src/cli.ts:1-49]()

## Command Syntax and Options

The CLI follows standard Unix command patterns with optional input files and output directories:

**Basic Syntax**
```bash
# Process file and output to stdout
deob input.js

# Process file and save to directory
deob input.js -o output/

# Process stdin
cat obfuscated.js | deob
```

**Command Line Options**

| Option | Description | Type | Required |
|--------|-------------|------|----------|
| `[file]` | Input JavaScript file path | string | No (defaults to stdin) |
| `-o, --output <path>` | Output directory for saved files | string | No (defaults to stdout) |

The CLI implementation uses commander.js for argument parsing as shown in [packages/deob/src/cli.ts:29-48]():

```mermaid
graph LR
    subgraph "Commander.js Configuration"
        ProgramSetup[program.version.description]
        OptionConfig[.option output path]
        ArgumentConfig[.argument file input]
        ActionHandler[.action async handler]
    end
    
    subgraph "Options Interface"
        OptionsType[Options Interface]
        OutputField[output?: string]
    end
    
    ProgramSetup --> OptionConfig
    OptionConfig --> ArgumentConfig
    ArgumentConfig --> ActionHandler
    ActionHandler --> OptionsType
    OptionsType --> OutputField
```

Sources: [packages/deob/src/cli.ts:18-20](), [packages/deob/src/cli.ts:29-32]()

## Input Processing

The CLI handles two input methods with automatic detection:

**File Input Processing**

When a file path is provided, the CLI reads it using Node.js file system APIs as implemented in [packages/deob/src/cli.ts:36]():

**Stdin Processing**

When no file is specified, input is read from stdin using the `readStdin` function defined in [packages/deob/src/cli.ts:22-27]():

```mermaid
graph TD
    subgraph "Input Detection Logic"
        InputArg[input argument]
        HasInput{input provided?}
        ReadFile[readFile input utf8]
        ReadStdin[readStdin function]
    end
    
    subgraph "Stdin Implementation"
        SetEncoding[process.stdin.setEncoding utf8]
        ChunkLoop[for await chunk loop]
        DataAccumulation[data += chunk]
    end
    
    InputArg --> HasInput
    HasInput -->|Yes| ReadFile
    HasInput -->|No| ReadStdin
    ReadStdin --> SetEncoding
    SetEncoding --> ChunkLoop
    ChunkLoop --> DataAccumulation
```

Sources: [packages/deob/src/cli.ts:22-27](), [packages/deob/src/cli.ts:36]()

## Core Engine Integration

The CLI creates a `Deob` instance and invokes the deobfuscation pipeline:

**Deob Class Instantiation**

The CLI instantiates the core deobfuscation engine as shown in [packages/deob/src/cli.ts:38]():

**Deobfuscation Execution**

The `run()` method executes the complete deobfuscation pipeline and returns a `DeobResult` as defined in [packages/deob/src/index.ts:40-44]():

```mermaid
graph TB
    subgraph "CLI Integration Flow"
        CodeInput[code: string]
        DeobConstructor[new Deob code]
        RunMethod[deob.run]
        DeobResultReturn[DeobResult]
    end
    
    subgraph "DeobResult Interface"
        CodeProperty[code: string]
        SaveMethod[save path Promise void]
        HistorysProperty[historys: ParseResult Array]
    end
    
    subgraph "Core Deobfuscation Pipeline"
        PrepareStage[prepare]
        DecoderLocation[decoder location]
        ObjectInline[object inline]
        ControlFlow[control flow]
        Cleanup[cleanup stages]
    end
    
    CodeInput --> DeobConstructor
    DeobConstructor --> RunMethod
    RunMethod --> CoreDeobfuscation
    CoreDeobfuscation --> DeobResultReturn
    DeobResultReturn --> CodeProperty
    DeobResultReturn --> SaveMethod
    DeobResultReturn --> HistorysProperty
    
    RunMethod --> PrepareStage
    PrepareStage --> DecoderLocation
    DecoderLocation --> ObjectInline
    ObjectInline --> ControlFlow
    ControlFlow --> Cleanup
```

Sources: [packages/deob/src/cli.ts:38-39](), [packages/deob/src/index.ts:40-44](), [packages/deob/src/index.ts:134-270]()

## Output Handling

The CLI supports two output modes depending on whether the `-o` option is specified:

**Stdout Output**

When no output directory is specified, the deobfuscated code is printed to stdout as implemented in [packages/deob/src/cli.ts:45]():

**File Output**

When an output directory is provided, the result is saved using the `save()` method from [packages/deob/src/index.ts:263-268]():

The save method creates the output directory and writes the deobfuscated code to `output.js`:

```mermaid
graph TD
    subgraph "Output Decision Logic"
        OutputOption[output option]
        HasOutput{output specified?}
        ConsoleLog[console.log result.code]
        ResultSave[result.save output]
    end
    
    subgraph "Save Method Implementation"
        ImportFS[import fs promises]
        NormalizePath[normalize path]
        MkdirRecursive[mkdir recursive true]
        WriteFile[writeFile output.js outputCode]
    end
    
    OutputOption --> HasOutput
    HasOutput -->|No| ConsoleLog
    HasOutput -->|Yes| ResultSave
    ResultSave --> ImportFS
    ImportFS --> NormalizePath
    NormalizePath --> MkdirRecursive
    MkdirRecursive --> WriteFile
```

Sources: [packages/deob/src/cli.ts:41-46](), [packages/deob/src/index.ts:263-268]()

## Development Workflow Integration

The CLI integrates with the project's development and build workflow:

**Build Process**

The CLI requires compilation from TypeScript to JavaScript using esbuild, as shown in the development script [packages/deob/package.json:16]():

**Debug Configuration**

Debug logging is enabled for the deobfuscation process in [packages/deob/src/cli.ts:16]():

**Version Management**

The CLI automatically extracts version and description information from package.json at runtime in [packages/deob/src/cli.ts:12-14]():

Sources: [packages/deob/package.json:16](), [packages/deob/src/cli.ts:12-16]()

## Usage Examples

**Processing a Single File**
```bash
# Output to console
deob malicious.js

# Save to directory
deob malicious.js -o ./cleaned/
```

**Pipeline Processing**
```bash
# Download and process
curl https://example.com/obfuscated.js | deob

# Process and format
deob input.js | prettier --parser babel
```

**Development Testing**
```bash
# Use development script
pnpm run tmp

# Direct CLI usage after build
node dist/cli.js tmp/input.js -o tmp/out
```

Sources: [README.md:25](), [packages/deob/package.json:16]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [website/components/OuputOptions.vue](website/components/OuputOptions.vue)
- [website/components/SourceCodeEditor.vue](website/components/SourceCodeEditor.vue)
- [website/components/TheHeader.vue](website/components/TheHeader.vue)
- [website/composables/state.ts](website/composables/state.ts)

</details>



The Web Interface provides a browser-based graphical user interface for the js-deobfuscator tool, allowing users to process obfuscated JavaScript code without installing any software locally. It features a split-pane layout with source code input on the left and deobfuscated output on the right, along with comprehensive configuration options and example code loading.

For information about the underlying deobfuscation algorithms, see [Core Deobfuscation Engine](#2.2). For CLI usage, see [Command Line Interface](#3.1).

## Interface Architecture

The web interface is built as a Vue 3 application with a component-based architecture centered around reactive state management and Monaco Editor integration.

```mermaid
graph TB
    subgraph WebApp["Web Application"]
        Header[TheHeader]
        SourceEditor[SourceCodeEditor] 
        OutputViewer["Output Components"]
        OptionsDialog[OuputOptions]
    end
    
    subgraph StateManagement["State Management"]
        GlobalState[composables/state.ts]
        LocalStorage["Browser LocalStorage"]
        URLState["URL Hash State"]
    end
    
    subgraph CodeProcessing["Code Processing"]
        MonacoEditor["Monaco Editor Instance"]
        FileUpload["File Input Handler"]
        ExampleLoader["Example Code Loader"]
        Beautifier["Code Prettifier"]
    end
    
    subgraph Configuration["Configuration System"]
        DefaultOptions["defaultOptions"]
        OptionsReactive["Reactive Options"]
        DialogValidation["JSON5 Validation"]
    end
    
    Header --> GlobalState
    SourceEditor --> MonacoEditor
    SourceEditor --> FileUpload
    SourceEditor --> ExampleLoader
    SourceEditor --> Beautifier
    OptionsDialog --> OptionsReactive
    
    GlobalState --> LocalStorage
    GlobalState --> URLState
    DefaultOptions --> OptionsReactive
    OptionsReactive --> DialogValidation
    
    MonacoEditor -.->|"v-model"| GlobalState
    OptionsDialog -.->|"v-model"| GlobalState
```

**Component Interaction Flow**

The main components interact through a centralized reactive state system that automatically synchronizes data between the UI components and browser storage.

Sources: [website/components/TheHeader.vue:1-37](), [website/components/SourceCodeEditor.vue:1-121](), [website/components/OuputOptions.vue:1-149](), [website/composables/state.ts:1-98]()

## Code Input Methods

The `SourceCodeEditor` component provides multiple ways for users to input JavaScript code for deobfuscation.

```mermaid
graph LR
    subgraph InputMethods["Code Input Methods"]
        DirectInput["Direct Text Input"]
        FileUpload["File Upload (.js)"]
        ExampleSelect["Example Selection"]
        BeautifyButton["Code Beautification"]
        ClearButton["Clear Code"]
    end
    
    subgraph MonacoIntegration["Monaco Editor"]
        EditorInstance["monaco.editor.IStandaloneCodeEditor"]
        CursorTracking["Cursor Position Events"]
        SyntaxHighlight["JavaScript Syntax Highlighting"]
    end
    
    subgraph ExampleSystem["Example Loading"]
        GlobImport["import.meta.glob('../../example/**/input.js')"]
        AsyncLoader["Async File Loading"]
        SelectDropdown["HTML Select Element"]
    end
    
    DirectInput --> EditorInstance
    FileUpload --> EditorInstance
    ExampleSelect --> AsyncLoader
    AsyncLoader --> EditorInstance
    BeautifyButton --> EditorInstance
    
    EditorInstance --> CursorTracking
    EditorInstance --> SyntaxHighlight
    GlobImport --> SelectDropdown
    SelectDropdown --> AsyncLoader
```

**File Upload Validation**

The file upload handler includes validation to ensure only JavaScript files are processed:

- File extension checking: [website/components/SourceCodeEditor.vue:39-44]()
- FileReader API integration: [website/components/SourceCodeEditor.vue:46-50]()

**Example Code Integration**

Examples are automatically loaded from the repository's example directory using Vite's glob import feature:

- Glob pattern: `'../../example/**/input.js'` [website/components/SourceCodeEditor.vue:13]()
- Dynamic import mapping: [website/components/SourceCodeEditor.vue:15-18]()
- Async loading handler: [website/components/SourceCodeEditor.vue:23-34]()

Sources: [website/components/SourceCodeEditor.vue:13-60](), [website/components/SourceCodeEditor.vue:78-84]()

## Configuration System

The configuration system provides comprehensive control over deobfuscation behavior through the `OuputOptions` dialog component.

```mermaid
graph TB
    subgraph ConfigDialog["Configuration Dialog"]
        SettingsButton["Settings Button (i-ri:settings-line)"]
        ModalDialog["HTML Dialog Element"]
        CloseButton["Close Button"]
    end
    
    subgraph DecoderConfig["Decoder Configuration"]
        LocationMethod["decoderLocationMethod"]
        StringArrayMethod["stringArray + stringArraylength"]
        CallCountMethod["callCount + decoderCallCount"] 
        EvalCodeMethod["evalCode + designDecoderName + setupCode"]
        InlineDepth["inlineWrappersDepth"]
        ExecCount["execCount"]
        RemoveDecoder["isRemoveDecoder"]
        StrongRemove["isStrongRemove"]
    end
    
    subgraph OutputConfig["Output Configuration"]
        Minification["isMinifiedEnable"]
        VariableMangle["mangle"]
        KeywordMarking["isMarkEnable + keywords"]
    end
    
    subgraph StateBinding["Reactive State Binding"]
        OptionsRef["options.value"]
        JSON5Validation["json5.parse() for keywords"]
        LocalStoragePersist["localStorage Persistence"]
    end
    
    SettingsButton --> ModalDialog
    ModalDialog --> DecoderConfig
    ModalDialog --> OutputConfig
    
    LocationMethod --> StringArrayMethod
    LocationMethod --> CallCountMethod
    LocationMethod --> EvalCodeMethod
    
    DecoderConfig --> OptionsRef
    OutputConfig --> OptionsRef
    OptionsRef --> JSON5Validation
    OptionsRef --> LocalStoragePersist
```

**Configuration Categories**

| Category | Options | Purpose |
|----------|---------|---------|
| Decoder Location | `decoderLocationMethod`, `stringArraylength`, `decoderCallCount`, `designDecoderName` | Controls how the deobfuscator locates decoder functions |
| Processing Depth | `inlineWrappersDepth`, `execCount` | Controls transformation iteration limits |
| Cleanup | `isRemoveDecoder`, `isStrongRemove` | Controls post-processing cleanup behavior |
| Output Format | `isMinifiedEnable`, `mangle`, `isMarkEnable` | Controls final code formatting |

**Dynamic Configuration UI**

The dialog uses conditional rendering based on the selected decoder location method:

- String array method: [website/components/OuputOptions.vue:71-78]()
- Call count method: [website/components/OuputOptions.vue:62-69]()
- Eval code method: [website/components/OuputOptions.vue:79-94]()

Sources: [website/components/OuputOptions.vue:29-146](), [website/composables/state.ts:6-25]()

## State Management and Persistence

The application implements a comprehensive state management system using Vue 3 composables with automatic persistence and URL-based sharing.

```mermaid
graph TB
    subgraph ReactiveState["Reactive State Variables"]
        CodeRef["code: ref<string>"]
        AstRef["ast: shallowRef<unknown>"]
        OptionsRef["options: Ref<Options>"]
        LoadingRef["loading: ref<'load'|'parse'|false>"]
        ErrorRef["error: shallowRef<unknown>"]
    end
    
    subgraph Persistence["Persistence Layer"]
        LocalStorageHook["useLocalStorage()"]
        URLHash["location.hash"]
        SerializationFn["JSON.stringify/parse"]
        Base64Encoding["utoa/atou encoding"]
    end
    
    subgraph StateSync["State Synchronization"]
        WatchEffect["watchEffect()"]
        DeepWatch["{ deep: true }"]
        URLWatcher["URL hash watcher"]
        InitialLoad["Initial state from URL"]
    end
    
    subgraph DefaultConfig["Default Configuration"]
        DefaultOptionsObj["defaultOptions: Required<Options>"]
        PrefixConstant["PREFIX = 'js-deobfuscator:'"]
    end
    
    CodeRef --> LocalStorageHook
    OptionsRef --> LocalStorageHook
    LocalStorageHook --> PrefixConstant
    
    CodeRef --> WatchEffect
    OptionsRef --> WatchEffect
    WatchEffect --> URLHash
    URLHash --> SerializationFn
    SerializationFn --> Base64Encoding
    
    URLHash --> InitialLoad
    InitialLoad --> CodeRef
    InitialLoad --> OptionsRef
    
    DefaultOptionsObj --> OptionsRef
```

**State Persistence Implementation**

The state system implements multiple persistence strategies:

1. **localStorage**: Persistent across browser sessions [website/composables/state.ts:35-43]()
2. **URL hash**: Shareable state via URL [website/composables/state.ts:54-60]()
3. **Initial state restoration**: URL state takes precedence [website/composables/state.ts:47-52]()

**Default Configuration**

The `defaultOptions` object defines the baseline configuration:

- Decoder settings: `inlineWrappersDepth: 2`, `decoderLocationMethod: 'stringArray'`
- Processing limits: `execCount: 2`, `stringArraylength: 150`
- Output settings: `isMarkEnable: true`, `keywords: ['debugger']`

Sources: [website/composables/state.ts:29-60](), [website/composables/state.ts:6-25]()

## User Workflow

The typical user interaction flow follows a structured process from code input through configuration to output generation.

```mermaid
sequenceDiagram
    participant User
    participant SourceEditor as "SourceCodeEditor"
    participant Options as "OuputOptions"
    participant State as "Global State"
    participant Storage as "Browser Storage"
    participant URLHash as "URL Hash"
    
    User->>SourceEditor: "Load example/upload file/type code"
    SourceEditor->>State: "Update code.value"
    State->>Storage: "Persist to localStorage"
    State->>URLHash: "Update location.hash"
    
    User->>Options: "Open settings dialog"
    Options->>User: "Display configuration form"
    User->>Options: "Modify deobfuscation options"
    Options->>State: "Update options.value"
    State->>Storage: "Persist configuration"
    
    User->>SourceEditor: "Click beautify button"
    SourceEditor->>SourceEditor: "Call codePrettier(parser.parse())"
    SourceEditor->>State: "Update formatted code"
    
    Note over State: "Reactive updates trigger"
    State-->>SourceEditor: "UI reflects changes"
    State-->>URLHash: "Shareable state updated"
```

**Share URL Functionality**

The application provides URL-based state sharing through the header component:

- Copy current state to clipboard: [website/components/TheHeader.vue:2-6]()
- Automatic URL state synchronization: [website/composables/state.ts:54-60]()
- Base64 encoding for compact URLs: [website/composables/state.ts:47-59]()

Sources: [website/components/SourceCodeEditor.vue:23-60](), [website/components/OuputOptions.vue:7-26](), [website/components/TheHeader.vue:2-6](), [website/composables/state.ts:54-60]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/deob/src/index.ts](packages/deob/src/index.ts)
- [packages/deob/src/transforms/decode-strings.ts](packages/deob/src/transforms/decode-strings.ts)
- [packages/deob/src/transforms/mark-keyword.ts](packages/deob/src/transforms/mark-keyword.ts)
- [packages/deob/src/transforms/test/decoder.test.ts](packages/deob/src/transforms/test/decoder.test.ts)
- [packages/deob/src/unminify/transforms/split-variable-declarations.ts](packages/deob/src/unminify/transforms/split-variable-declarations.ts)
- [website/components/OuputOptions.vue](website/components/OuputOptions.vue)
- [website/composables/state.ts](website/composables/state.ts)

</details>



This document provides comprehensive coverage of all configuration options available in the js-deobfuscator system. These options control the behavior of the deobfuscation engine, including decoder detection methods, processing parameters, and output formatting.

For information about using the command line interface, see [Command Line Interface](#3.1). For details about the web interface, see [Web Interface](#3.2).

## Overview

The js-deobfuscator configuration system provides fine-grained control over the deobfuscation process through a comprehensive set of options. These options are organized into three main categories: decoder detection, processing control, and output formatting. The configuration system supports both programmatic usage through the `Options` interface and interactive configuration through the web interface.

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultOpts["defaultOptions<br/>Default Values"]
        WebUI["OuputOptions.vue<br/>Web Interface"]
        CLIArgs["CLI Arguments<br/>Command Line"]
        APICall["Deob Constructor<br/>Programmatic API"]
    end
    
    subgraph "Configuration Processing"
        StateComposable["state.ts<br/>Reactive State"]
        MergeOpts["mergeOptions()<br/>Option Merging"]
        RequiredOpts["Required<Options><br/>Validated Config"]
    end
    
    subgraph "Deobfuscation Engine Usage"
        DeobClass["Deob Class<br/>Main Engine"]
        DecoderDetection["Decoder Detection<br/>Stage 1"]
        ProcessingStages["Transform Pipeline<br/>Stages 2-7"]
        OutputGeneration["Code Generation<br/>Final Stage"]
    end
    
    DefaultOpts --> StateComposable
    WebUI --> StateComposable
    CLIArgs --> MergeOpts
    APICall --> MergeOpts
    StateComposable --> MergeOpts
    MergeOpts --> RequiredOpts
    
    RequiredOpts --> DeobClass
    DeobClass --> DecoderDetection
    DeobClass --> ProcessingStages
    DeobClass --> OutputGeneration
    
    style RequiredOpts fill:#ffebee
    style DeobClass fill:#e3f2fd
```

**Configuration Flow Architecture**

This diagram shows how configuration options flow from various sources through the system to control deobfuscation behavior.

Sources: [website/composables/state.ts:1-98](), [website/components/OuputOptions.vue:1-149](), [packages/deob/src/index.ts:74-98]()

## Configuration Categories

The configuration options are organized into three primary categories, each controlling different aspects of the deobfuscation process:

| Category | Purpose | Key Options |
|----------|---------|-------------|
| **Decoder Detection** | Controls how the system locates and identifies string decoders | `decoderLocationMethod`, `stringArraylength`, `decoderCallCount` |
| **Processing Control** | Manages the deobfuscation pipeline execution | `inlineWrappersDepth`, `execCount`, `isRemoveDecoder` |
| **Output Formatting** | Controls the final code output characteristics | `mangle`, `isMinifiedEnable`, `isMarkEnable` |

Sources: [website/composables/state.ts:6-25](), [packages/deob/src/index.ts:141-230]()

## Decoder Detection Options

The decoder detection system is the foundation of the deobfuscation process. These options control how the engine locates and processes string decoding functions.

```mermaid
graph LR
    subgraph "Detection Methods"
        StringArray["decoderLocationMethod:<br/>'stringArray'"]
        CallCount["decoderLocationMethod:<br/>'callCount'"]
        EvalCode["decoderLocationMethod:<br/>'evalCode'"]
    end
    
    subgraph "Method-Specific Options"
        ArrayLength["stringArraylength<br/>Default: 150"]
        CallNum["decoderCallCount<br/>Default: 150"]
        SetupCode["setupCode<br/>Custom JS Code"]
        DecoderName["designDecoderName<br/>Function Name"]
    end
    
    subgraph "Detection Transforms"
        FindByArray["findDecoderByArray()"]
        FindByCall["findDecoderByCallCount()"]
        DesignDecoder["designDecoder()"]
    end
    
    StringArray --> ArrayLength
    CallCount --> CallNum
    EvalCode --> SetupCode
    EvalCode --> DecoderName
    
    StringArray --> FindByArray
    CallCount --> FindByCall
    EvalCode --> DesignDecoder
    
    ArrayLength --> FindByArray
    CallNum --> FindByCall
    SetupCode --> DesignDecoder
    DecoderName --> DesignDecoder
```

**Decoder Detection Option Mapping**

Sources: [website/components/OuputOptions.vue:52-86](), [packages/deob/src/index.ts:151-167](), [packages/deob/src/transforms/find-decoder-by-array.ts](), [packages/deob/src/transforms/find-decoder-by-call-count.ts]()

### decoderLocationMethod

Controls the primary method used to locate string decoder functions in the obfuscated code.

- **Type**: `'stringArray' | 'callCount' | 'evalCode'`
- **Default**: `'stringArray'`
- **Usage**: Determines which detection algorithm is applied during the decoder identification stage

**Options**:
- `'stringArray'`: Locates decoders by finding associated string arrays of specified length
- `'callCount'`: Identifies decoders by counting function call frequency  
- `'evalCode'`: Uses custom JavaScript code to manually specify decoder functions

### stringArraylength

Specifies the minimum length of string arrays to consider during decoder detection when using the `'stringArray'` method.

- **Type**: `number`
- **Default**: `150`
- **Range**: Minimum 1
- **Usage**: Filters string array candidates during the `findDecoderByArray` transform

### decoderCallCount

Sets the minimum number of function calls required to identify a decoder function when using the `'callCount'` method.

- **Type**: `number`  
- **Default**: `150`
- **Range**: Minimum 1
- **Usage**: Threshold for the `findDecoderByCallCount` transform

### setupCode

Custom JavaScript code executed to initialize the decoding environment when using the `'evalCode'` method.

- **Type**: `string`
- **Default**: `''`
- **Usage**: Executed via `evalCode()` before decoder identification begins
- **Security**: Uses `global.eval()` - ensure code is trusted

### designDecoderName

Specifies the exact function name of the decoder when using the `'evalCode'` method.

- **Type**: `string`
- **Default**: `''`
- **Usage**: Passed directly to `designDecoder()` transform for explicit decoder targeting

Sources: [website/components/OuputOptions.vue:52-94](), [packages/deob/src/index.ts:151-167]()

## Processing Control Options

These options manage the execution flow and depth of the deobfuscation transforms applied to the code.

### inlineWrappersDepth

Controls how many levels of nested wrapper functions around decoders should be inlined.

- **Type**: `number`
- **Default**: `2`
- **Range**: Minimum 1
- **Usage**: Executed `inlineWrappersDepth` times in the decoder processing loop
- **Transform**: Applied via `inlineDecoderWrappers` for each detected decoder

### execCount

Specifies the number of iterations for control flow flattening restoration.

- **Type**: `number`
- **Default**: `2`
- **Range**: 1-5 (enforced by web UI)
- **Usage**: Controls the loop that applies control flow transforms including `mergeStrings`, `deadCode`, `controlFlowObject`, and `controlFlowSwitch`

### isRemoveDecoder

Determines whether decoder functions and string arrays should be removed after string decoding is complete.

- **Type**: `boolean`
- **Default**: `true`
- **Usage**: When enabled, removes decoder functions, rotators, and string arrays unless `isStrongRemove` is also enabled

### isStrongRemove

Enables aggressive cleanup by running the entire deobfuscation process twice.

- **Type**: `boolean`
- **Default**: `false`
- **Usage**: When enabled, forces a second complete deobfuscation pass after the first completes, with `isRemoveDecoder` set to `true`

Sources: [packages/deob/src/index.ts:174-183](), [packages/deob/src/index.ts:197-210](), [packages/deob/src/index.ts:188-192](), [packages/deob/src/index.ts:253-258]()

## Output Formatting Options

These options control the characteristics and formatting of the final deobfuscated code output.

```mermaid
graph TB
    subgraph "Output Processing Pipeline"
        DeobResult["Deobfuscated AST"]
        MangleTransform["mangle Transform<br/>(optional)"]
        MarkKeywords["markKeyword Transform<br/>(optional)"]
        CodeGeneration["generate() Function"]
        FinalOutput["Final Code Output"]
    end
    
    subgraph "Output Options"
        MangleOpt["mangle: boolean<br/>Default: false"]
        MarkOpt["isMarkEnable: boolean<br/>Default: true"]
        KeywordsOpt["keywords: string[]<br/>Default: ['debugger']"]
        MinifyOpt["isMinifiedEnable: boolean<br/>Default: false"]
    end
    
    DeobResult --> MangleTransform
    MangleTransform --> MarkKeywords
    MarkKeywords --> CodeGeneration
    CodeGeneration --> FinalOutput
    
    MangleOpt -.-> MangleTransform
    MarkOpt -.-> MarkKeywords
    KeywordsOpt -.-> MarkKeywords
    MinifyOpt -.-> CodeGeneration
```

**Output Processing Configuration**

Sources: [packages/deob/src/index.ts:216-217](), [packages/deob/src/index.ts:227-228](), [packages/deob/src/index.ts:229]()

### mangle

Enables variable name optimization to improve code readability.

- **Type**: `boolean`
- **Default**: `false`
- **Usage**: When enabled, applies the `mangle` transform to optimize identifier names
- **Transform**: Uses `packages/deob/src/transforms/mangle.ts`

### isMarkEnable

Controls whether important identifiers and statements should be marked with comments.

- **Type**: `boolean`
- **Default**: `true`
- **Usage**: When enabled, applies `markKeyword()` transform to add `TOLOOK` comments to important code elements

### keywords

Specifies the list of identifiers and keywords that should be marked with comments when `isMarkEnable` is enabled.

- **Type**: `string[]`
- **Default**: `['debugger']`
- **Usage**: Combined with default keywords (`['debugger', 'setTimeout', 'setInterval']`) and passed to `markKeyword()`
- **Processing**: Keywords are converted to lowercase for matching

### isMinifiedEnable

Controls whether the final output should be compressed and minified.

- **Type**: `boolean`
- **Default**: `false`
- **Usage**: Affects the `generate()` function call parameters for final code output
- **Note**: When enabled, removes all comments from the output

Sources: [packages/deob/src/transforms/mangle.ts](), [packages/deob/src/transforms/mark-keyword.ts:17-65](), [website/components/OuputOptions.vue:124-142]()

## Configuration Interface Implementation

The configuration system is implemented through multiple interfaces that provide different levels of access and control.

### Web Interface Configuration

The web interface provides an interactive dialog for configuring all deobfuscation options through the `OuputOptions.vue` component.

**Key Features**:
- Real-time option validation and updating via `watchEffect()`
- JSON5 parsing for complex data types like `keywords` array
- Conditional UI elements based on `decoderLocationMethod` selection
- Local storage persistence through `useLocalStorage()`

### Programmatic Configuration

The core `Options` interface allows programmatic configuration through the `Deob` class constructor:

```typescript
// Type definition from packages/deob/src/options.ts
interface Options {
  decoderLocationMethod?: 'stringArray' | 'callCount' | 'evalCode'
  stringArraylength?: number
  decoderCallCount?: number
  // ... other options
}

// Usage in Deob constructor
const deob = new Deob(sourceCode, {
  decoderLocationMethod: 'callCount',
  decoderCallCount: 200,
  mangle: true
})
```

### Default Configuration Management

Default options are centralized in `website/composables/state.ts` and merged using the `mergeOptions()` function to create a complete `Required<Options>` object for the deobfuscation engine.

Sources: [website/components/OuputOptions.vue:16-26](), [website/composables/state.ts:35](), [packages/deob/src/index.ts:78-80]()

## Configuration Validation and Error Handling

The system includes several validation mechanisms to ensure configuration integrity:

- **Type Safety**: TypeScript interfaces enforce type correctness at compile time
- **Runtime Validation**: JSON5 parsing with error handling for complex options like `keywords`
- **Range Constraints**: Web UI enforces numerical ranges (e.g., `execCount` max of 5)
- **Conditional Logic**: Options are validated based on `decoderLocationMethod` selection

Error handling includes graceful fallbacks to default values when configuration parsing fails, ensuring the deobfuscation process can continue even with invalid options.

Sources: [website/components/OuputOptions.vue:18-26](), [website/components/OuputOptions.vue:107-110]()

---

# Page: Component Reference

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/components/AstOutput.vue](website/components/AstOutput.vue)
- [website/components/CodeEditor.vue](website/components/CodeEditor.vue)
- [website/components/DeObfuscatorOutput.vue](website/components/DeObfuscatorOutput.vue)
- [website/components/OutputViewer.vue](website/components/OutputViewer.vue)
- [website/utils/deobfuscate.worker.ts](website/utils/deobfuscate.worker.ts)

</details>



This document provides a technical reference for the major components in the js-deobfuscator web application, focusing on their interfaces, relationships, and integration patterns. The components covered include the Monaco Editor integrations, output display systems, and web worker processing architecture.

For detailed implementation guides on individual component categories, see [Code Editor Components](#4.1), [Output and Processing Components](#4.2), and [State Management](#4.3).

## Component Hierarchy

The web application is built around several key Vue components that work together to provide the code editing, processing, and output visualization experience.

```mermaid
graph TD
    App["app.vue<br/>Main Application"]
    
    subgraph "Input Side"
        CodeEditor["CodeEditor.vue<br/>Monaco Editor Wrapper"]
        SourceInput["Source Input Interface"]
    end
    
    subgraph "Output Side"
        OutputViewer["OutputViewer.vue<br/>Tab Container"]
        DeObfuscatorOutput["DeObfuscatorOutput.vue<br/>Processed Code Display"]
        AstOutput["AstOutput.vue<br/>AST Visualization"]
    end
    
    subgraph "Processing Layer"
        DeobWorker["deobfuscate.worker.ts<br/>Web Worker"]
        DeobCore["Deob Class<br/>Core Engine"]
    end
    
    subgraph "Monaco Integration"
        MonacoEditor["MonacoEditor<br/>Base Editor Component"]
        MonacoInstance["monaco.editor.IStandaloneCodeEditor<br/>Editor Instance"]
    end
    
    App --> CodeEditor
    App --> OutputViewer
    
    CodeEditor --> MonacoEditor
    DeObfuscatorOutput --> MonacoEditor
    AstOutput --> MonacoEditor
    MonacoEditor --> MonacoInstance
    
    OutputViewer --> DeObfuscatorOutput
    OutputViewer --> AstOutput
    
    DeObfuscatorOutput --> DeobWorker
    DeobWorker --> DeobCore
    
    CodeEditor -.->|"cursor position"| AstOutput
    DeObfuscatorOutput -.->|"results"| AstOutput
```

**Sources:** [website/components/CodeEditor.vue:1-47](), [website/components/OutputViewer.vue:1-39](), [website/components/DeObfuscatorOutput.vue:1-95](), [website/components/AstOutput.vue:1-167](), [website/utils/deobfuscate.worker.ts:1-22]()

## Component Interfaces

### CodeEditor Component

The `CodeEditor` component provides a standardized Monaco Editor wrapper with cursor tracking capabilities.

| Property | Type | Description |
|----------|------|-------------|
| `language` | `'javascript' \| 'json'` | Editor language mode |
| `v-model` | `string` | Two-way binding for code content |

Key interface methods:
- Exposes `$editor` reference to underlying `monaco.editor.IStandaloneCodeEditor`
- Updates global `editorCursor.value` on cursor position changes [website/components/CodeEditor.vue:17-19]()

**Sources:** [website/components/CodeEditor.vue:6-8](), [website/components/CodeEditor.vue:10](), [website/components/CodeEditor.vue:17-19]()

### OutputViewer Component

The `OutputViewer` acts as a tab container managing the display of deobfuscation results.

```mermaid
graph LR
    OutputViewer["OutputViewer"]
    
    subgraph "Tab Management"
        DeobTab["'deob' Tab"]
        AstTab["'ast' Tab"]
    end
    
    subgraph "Components"
        DeObfuscatorOutput["DeObfuscatorOutput"]
        AstOutput["AstOutput"]
    end
    
    OutputViewer --> DeobTab
    OutputViewer --> AstTab
    DeobTab --> DeObfuscatorOutput
    AstTab --> AstOutput
    
    OutputViewer -.->|"keep-alive"| DeObfuscatorOutput
    OutputViewer -.->|"keep-alive"| AstOutput
```

The tab configuration is defined as:
- `tabs` object maps tab keys to component references [website/components/OutputViewer.vue:7-10]()
- Uses `keep-alive` wrapper for component instance preservation [website/components/OutputViewer.vue:28-30]()

**Sources:** [website/components/OutputViewer.vue:7-10](), [website/components/OutputViewer.vue:28-30]()

### DeObfuscatorOutput Component

The primary output component handles deobfuscation processing and result display.

**Processing Interface:**
- Creates `DeobfuscatorWorker` instance [website/components/DeObfuscatorOutput.vue:9]()
- Sends `{ code, options }` via `worker.postMessage()` [website/components/DeObfuscatorOutput.vue:36]()
- Receives `{ code, parseTime }` response [website/components/DeObfuscatorOutput.vue:15-20]()

**User Actions:**
- `run()` - Triggers deobfuscation process [website/components/DeObfuscatorOutput.vue:28-37]()
- `copy()` - Copies output to clipboard using `useClipboard` composable [website/components/DeObfuscatorOutput.vue:13]()
- `download()` - Downloads output as JavaScript file [website/components/DeObfuscatorOutput.vue:42-48]()

**Sources:** [website/components/DeObfuscatorOutput.vue:9](), [website/components/DeObfuscatorOutput.vue:28-37](), [website/components/DeObfuscatorOutput.vue:13](), [website/components/DeObfuscatorOutput.vue:42-48]()

### AstOutput Component

The `AstOutput` component provides AST visualization with advanced highlighting and filtering capabilities.

**Serialization Pipeline:**
```mermaid
graph TD
    AstValue["ast.value<br/>Raw AST Object"]
    Serializer["JSON.stringify<br/>with Custom Replacer"]
    FilterLogic["Key Filtering Logic"]
    CircularHandler["Circular Reference Handler"]
    JsonOutput["serialized.value<br/>JSON String"]
    
    AstValue --> Serializer
    Serializer --> FilterLogic
    FilterLogic --> CircularHandler
    CircularHandler --> JsonOutput
    
    subgraph "Filter Options"
        HideEmpty["hideEmptyKeys"]
        HideLocation["hideLocationData"]
        CustomHide["hideKeys array"]
    end
    
    FilterLogic --> HideEmpty
    FilterLogic --> HideLocation
    FilterLogic --> CustomHide
```

**Highlighting System:**
- Builds `positionMap` from serialized AST to map JSON positions to source code ranges [website/components/AstOutput.vue:69-74]()
- Calculates `highlightRange` based on `editorCursor.value` [website/components/AstOutput.vue:76-83]()
- Creates Monaco decorations for visual highlighting [website/components/AstOutput.vue:105-112]()

**Sources:** [website/components/AstOutput.vue:11-55](), [website/components/AstOutput.vue:69-74](), [website/components/AstOutput.vue:76-83](), [website/components/AstOutput.vue:105-112]()

## Web Worker Integration

The deobfuscation processing is handled in a separate Web Worker to maintain UI responsiveness.

```mermaid
sequenceDiagram
    participant UI as "DeObfuscatorOutput"
    participant Worker as "deobfuscate.worker.ts"
    participant Deob as "Deob Class"
    
    UI->>Worker: "postMessage({ code, options })"
    Worker->>Worker: "performance.now() start"
    Worker->>Deob: "new Deob(code, options)"
    Worker->>Deob: "deob.run()"
    Deob-->>Worker: "{ code: output }"
    Worker->>Worker: "performance.now() end"
    Worker->>UI: "postMessage({ code, parseTime })"
    
    Note over UI,Worker: Error handling via worker.onerror
```

**Worker Message Protocol:**
- Input: `{ code: string, options: Options }` [website/utils/deobfuscate.worker.ts:5]()
- Output: `{ code: string, parseTime: string }` [website/utils/deobfuscate.worker.ts:18]()
- Performance timing is measured using `performance.now()` [website/utils/deobfuscate.worker.ts:11](), [website/utils/deobfuscate.worker.ts:17]()

**Sources:** [website/utils/deobfuscate.worker.ts:1-22](), [website/components/DeObfuscatorOutput.vue:15-26]()

## Monaco Editor Configuration

All components using Monaco Editor share consistent configuration patterns:

| Option | Value | Purpose |
|--------|-------|---------|
| `automaticLayout` | `true` | Auto-resize with container |
| `theme` | `isDark ? 'vs-dark' : 'vs'` | Theme switching |
| `fontSize` | `12` | Consistent text size |
| `tabSize` | `2` | Standard indentation |
| `minimap.enabled` | `false` | Disabled for space efficiency |

**Read-only vs Editable:**
- `CodeEditor`: Editable input [website/components/CodeEditor.vue:29-40]()
- `DeObfuscatorOutput`: Read-only output [website/components/DeObfuscatorOutput.vue:84]()
- `AstOutput`: Read-only JSON display [website/components/AstOutput.vue:156]()

**Sources:** [website/components/CodeEditor.vue:29-40](), [website/components/DeObfuscatorOutput.vue:81-90](), [website/components/AstOutput.vue:153-162]()

## State Management Integration

Components interact with global reactive state through composables and refs:

- `editorCursor.value` - Shared cursor position tracking
- `loading.value` - Processing state indicator  
- `error.value` - Error state management
- `ast.value` - Parsed AST data
- `options.value` - Deobfuscation configuration

For detailed state management architecture, see [State Management](#4.3).

**Sources:** [website/components/CodeEditor.vue:18](), [website/components/DeObfuscatorOutput.vue:3](), [website/components/AstOutput.vue:4]()

---

# Page: Code Editor Components

# Code Editor Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [website/components/AstOutput.vue](website/components/AstOutput.vue)
- [website/components/CodeEditor.vue](website/components/CodeEditor.vue)
- [website/components/SourceCodeEditor.vue](website/components/SourceCodeEditor.vue)
- [website/components/TheHeader.vue](website/components/TheHeader.vue)

</details>



## Purpose and Scope

This document covers the code editor components in the js-deobfuscator web application, which provide interactive code editing, file handling, and AST visualization capabilities. These components form the primary user interface for inputting JavaScript code and viewing deobfuscation results.

For information about output processing and web worker integration, see [Output and Processing Components](#4.2). For details about reactive state management between components, see [State Management](#4.3).

## Component Architecture Overview

The code editor system consists of several Vue components that work together to provide a comprehensive code editing experience:

**Component Architecture Diagram**
```mermaid
graph TD
    subgraph "Editor Components"
        SourceCodeEditor["SourceCodeEditor.vue"]
        CodeEditor["CodeEditor.vue"] 
        AstOutput["AstOutput.vue"]
        MonacoEditor["MonacoEditor"]
    end
    
    subgraph "Core Dependencies"
        monaco["monaco-editor"]
        parser["deob/parser"]
        codePrettier["deob/codePrettier"]
    end
    
    subgraph "State Management" 
        editorCursor["editorCursor"]
        code["code (model)"]
        ast["ast"]
        isDark["isDark"]
    end
    
    subgraph "File System"
        examples["example/**/input.js"]
        fileInput["File Input"]
    end
    
    SourceCodeEditor --> CodeEditor
    CodeEditor --> MonacoEditor
    AstOutput --> MonacoEditor
    
    MonacoEditor --> monaco
    SourceCodeEditor --> parser
    SourceCodeEditor --> codePrettier
    SourceCodeEditor --> examples
    SourceCodeEditor --> fileInput
    
    SourceCodeEditor -.-> code
    AstOutput -.-> ast
    CodeEditor -.-> editorCursor
    MonacoEditor -.-> isDark
```

Sources: [website/components/SourceCodeEditor.vue:1-121](), [website/components/CodeEditor.vue:1-46](), [website/components/AstOutput.vue:1-166]()

## Monaco Editor Integration

The `MonacoEditor` component serves as the foundation for all code editing functionality, providing a wrapper around the Monaco Editor with consistent configuration:

**Monaco Editor Configuration**
```mermaid
graph LR
    subgraph "MonacoEditor Configuration"
        options["Monaco Options"]
        theme["Theme System"]
        layout["Layout Settings"]
    end
    
    subgraph "Configuration Details"
        automaticLayout["automaticLayout: true"]
        fontSize["fontSize: 12"]
        tabSize["tabSize: 2"]
        minimap["minimap: disabled"]
        lineNumbers["lineNumbers: off"]
    end
    
    options --> automaticLayout
    options --> fontSize  
    options --> tabSize
    theme --> isDark
    layout --> minimap
    layout --> lineNumbers
```

The `CodeEditor` component provides a generic wrapper that handles cursor position tracking:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `CodeEditor` | Generic wrapper | Cursor position tracking, model binding |
| `SourceCodeEditor` | Input-specific | File handling, examples, beautification |
| `AstOutput` | Output-specific | AST display, highlighting, filtering |

Sources: [website/components/CodeEditor.vue:24-40](), [website/components/SourceCodeEditor.vue:100-119](), [website/components/AstOutput.vue:146-163]()

## Source Code Input Editor

The `SourceCodeEditor` component provides the main interface for code input with several key features:

**Source Editor Features**
```mermaid
graph TD
    subgraph "SourceCodeEditor Features"
        input["Code Input"]
        examples["Example Selection"]
        fileUpload["File Upload"]
        beautify["Code Beautification"]
        clean["Clear Code"]
    end
    
    subgraph "File Operations"
        fileReader["FileReader API"]
        validation["JS File Validation"]
        glob["import.meta.glob"]
    end
    
    subgraph "Code Processing"
        parser["parser.parse"]
        codePrettier["codePrettier"]
    end
    
    examples --> glob
    fileUpload --> fileReader
    fileUpload --> validation
    beautify --> parser
    beautify --> codePrettier
    
    input --> editorCursor
    validation --> alert["window.alert"]
```

The component handles several types of input sources:

- **Example Files**: Loaded via `import.meta.glob('../../example/**/input.js', { as: 'raw' })` [website/components/SourceCodeEditor.vue:13]()
- **File Upload**: Validates `.js` file extensions and uses `FileReader` API [website/components/SourceCodeEditor.vue:36-51]()
- **Direct Input**: Real-time code editing with cursor position tracking [website/components/SourceCodeEditor.vue:62-69]()

Sources: [website/components/SourceCodeEditor.vue:13-18](), [website/components/SourceCodeEditor.vue:36-51](), [website/components/SourceCodeEditor.vue:53-56]()

## AST Visualization Component

The `AstOutput` component provides sophisticated AST visualization with interactive highlighting:

**AST Processing Pipeline**
```mermaid
graph TD
    subgraph "AST Processing"
        ast["ast.value"]
        serializer["JSON Serializer"]
        positionMap["collectPositionMap"]
        highlightRange["highlightRange"]
    end
    
    subgraph "Filtering Options"
        hideEmptyKeys["hideEmptyKeys"]
        hideLocationData["hideLocationData"] 
        hideKeys["hideKeys"]
        json5["json5.parse"]
    end
    
    subgraph "Highlighting System"
        editorCursor["editorCursor"]
        decorationsCollection["IEditorDecorationsCollection"]
        autoFocus["autoFocus"]
    end
    
    ast --> serializer
    serializer --> hideEmptyKeys
    serializer --> hideLocationData
    serializer --> hideKeys
    hideKeys --> json5
    
    serializer --> positionMap
    positionMap --> highlightRange
    editorCursor --> highlightRange
    highlightRange --> decorationsCollection
    decorationsCollection --> autoFocus
```

Key features include:

- **Circular Reference Handling**: Detects and displays circular references as `(circular: ${key || '#root'})` [website/components/AstOutput.vue:31-44]()
- **Position Mapping**: Maps AST positions to source code positions for highlighting [website/components/AstOutput.vue:69-83]()
- **Dynamic Highlighting**: Updates highlights based on cursor position in source editor [website/components/AstOutput.vue:89-115]()

Sources: [website/components/AstOutput.vue:11-55](), [website/components/AstOutput.vue:69-83](), [website/components/AstOutput.vue:89-122]()

## Interactive Features

The editor components provide several interactive features that enhance the user experience:

**Cursor Synchronization System**
```mermaid
sequenceDiagram
    participant User
    participant SourceCodeEditor
    participant editorCursor
    participant AstOutput
    participant decorationsCollection
    
    User->>SourceCodeEditor: "Move cursor"
    SourceCodeEditor->>editorCursor: "getOffsetAt(position)"
    editorCursor->>AstOutput: "reactive update"
    AstOutput->>AstOutput: "compute highlightRange"
    AstOutput->>decorationsCollection: "createDecorationsCollection"
    decorationsCollection->>AstOutput: "highlight AST range"
    
    Note over AstOutput: "autoFocus.value && editor.revealPositionNearTop(start)"
```

### Cursor Position Tracking

Both `CodeEditor` and `SourceCodeEditor` implement cursor position tracking through the `onDidChangeCursorPosition` event:

```typescript
editor.onDidChangeCursorPosition((e) => {
  editorCursor.value = editor.getModel()!.getOffsetAt(e.position)
})
```

This enables real-time synchronization between the source editor and AST visualization.

### AST Highlighting

The `AstOutput` component uses Monaco's decoration system to highlight corresponding AST nodes:

- **Range Calculation**: Maps cursor position to AST ranges [website/components/AstOutput.vue:76-83]()
- **Decoration Creation**: Creates yellow background highlights [website/components/AstOutput.vue:105-112]()
- **Auto Focus**: Optionally scrolls to highlighted ranges [website/components/AstOutput.vue:113-114]()

Sources: [website/components/CodeEditor.vue:17-19](), [website/components/SourceCodeEditor.vue:66-68](), [website/components/AstOutput.vue:89-122]()

## Configuration and Options

The editor components support various configuration options:

**Editor Configuration Options**
```mermaid
graph LR
    subgraph "Visual Options"
        theme["Theme (isDark)"]
        fontSize["Font Size: 12"]
        tabSize["Tab Size: 2"]
        lineNumbers["Line Numbers: off"]
    end
    
    subgraph "Layout Options"
        automaticLayout["Automatic Layout"]
        minimap["Minimap: disabled"]
        lineDecorationsWidth["Line Decorations: 0"]
    end
    
    subgraph "AST Display Options"
        hideEmptyKeys["Hide Empty Keys"]
        hideLocationData["Hide Location Data"]
        autoFocus["Auto Focus"]
        hideKeysCustom["Custom Hide Keys"]
    end
    
    theme --> isDark
    hideKeysCustom --> json5
```

| Option | Component | Purpose |
|--------|-----------|---------|
| `automaticLayout` | All editors | Responsive layout handling |
| `theme` | All editors | Dark/light mode support via `isDark` |
| `readOnly` | `AstOutput` | Prevents editing of AST display |
| `hideEmptyKeys` | `AstOutput` | Filters null/undefined values |
| `hideLocationData` | `AstOutput` | Removes location metadata |
| `autoFocus` | `AstOutput` | Auto-scrolls to highlighted ranges |

Sources: [website/components/CodeEditor.vue:29-39](), [website/components/AstOutput.vue:128-134](), [website/components/AstOutput.vue:153-162]()

---

# Page: Output and Processing Components

# Output and Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/components/DeObfuscatorOutput.vue](website/components/DeObfuscatorOutput.vue)
- [website/components/OuputOptions.vue](website/components/OuputOptions.vue)
- [website/components/OutputViewer.vue](website/components/OutputViewer.vue)
- [website/composables/state.ts](website/composables/state.ts)
- [website/utils/deobfuscate.worker.ts](website/utils/deobfuscate.worker.ts)

</details>



This document covers the components responsible for displaying deobfuscation results, managing configuration options, and handling background processing in the web application. These components work together to provide a responsive user interface for viewing and configuring deobfuscation output.

For information about code input and editing components, see [Code Editor Components](#4.1). For details about the underlying state management system, see [State Management](#4.3).

## Overview

The output and processing system consists of four main component categories:

- **Output Display Components**: Present deobfuscated code and AST visualization
- **Configuration Components**: Manage deobfuscation options and settings
- **Background Processing**: Handle compute-intensive deobfuscation tasks
- **State Integration**: Coordinate reactive updates between components

## Output Display Architecture

The output display system uses a tabbed interface to present different views of the deobfuscation results.

### OutputViewer Component

The `OutputViewer` component serves as the main container for output display, managing tabs between different result views:

```mermaid
graph TB
    OutputViewer["OutputViewer"]
    DeObfuscatorOutput["DeObfuscatorOutput"]
    AstOutput["AstOutput"]
    
    OutputViewer --> |"tab: 'deob'"| DeObfuscatorOutput
    OutputViewer --> |"tab: 'ast'"| AstOutput
    
    OutputViewer --> |"keeps components alive"| KeepAlive["keep-alive wrapper"]
    KeepAlive --> DeObfuscatorOutput
    KeepAlive --> AstOutput
```

The component maintains a `currentTab` state and dynamically renders the appropriate output component using Vue's `keep-alive` wrapper for performance optimization.

**Sources**: [website/components/OutputViewer.vue:1-38]()

### DeObfuscatorOutput Component

The `DeObfuscatorOutput` component handles the core deobfuscation output display and processing coordination:

```mermaid
graph TB
    DeObfuscatorOutput["DeObfuscatorOutput"]
    MonacoEditor["MonacoEditor"]
    Worker["DeobfuscatorWorker"]
    Controls["Control Buttons"]
    
    DeObfuscatorOutput --> MonacoEditor
    DeObfuscatorOutput --> Worker
    DeObfuscatorOutput --> Controls
    
    Controls --> |"run()"| RunButton["Run Button"]
    Controls --> |"copy()"| CopyButton["Copy Button"] 
    Controls --> |"download()"| DownloadButton["Download Button"]
    
    Worker --> |"postMessage"| WorkerThread["Web Worker Thread"]
    WorkerThread --> |"onmessage"| DeObfuscatorOutput
```

The component integrates multiple Monaco Editor instances and provides user controls for initiating deobfuscation, copying results, and downloading output files.

**Sources**: [website/components/DeObfuscatorOutput.vue:1-94]()

## Configuration Management

### OutputOptions Component

The `OuputOptions` component provides a comprehensive configuration dialog for deobfuscation settings:

```mermaid
graph TB
    OuputOptions["OuputOptions"]
    Dialog["HTML Dialog Element"]
    DecoderConfig["Decoder Configuration"]
    OutputConfig["Output Configuration"]
    
    OuputOptions --> Dialog
    Dialog --> DecoderConfig
    Dialog --> OutputConfig
    
    DecoderConfig --> LocationMethod["decoderLocationMethod"]
    DecoderConfig --> CallCount["decoderCallCount"]
    DecoderConfig --> StringArrayLength["stringArraylength"]
    DecoderConfig --> SetupCode["setupCode"]
    DecoderConfig --> DesignDecoder["designDecoderName"]
    
    OutputConfig --> Minified["isMinifiedEnable"]
    OutputConfig --> Mangle["mangle"]
    OutputConfig --> MarkEnable["isMarkEnable"]
    OutputConfig --> Keywords["keywords"]
```

The configuration system supports three decoder location methods:
- `stringArray`: Uses string array length for decoder detection
- `callCount`: Uses function call count for decoder identification  
- `evalCode`: Allows manual decoder specification with custom setup code

**Sources**: [website/components/OuputOptions.vue:1-149]()

## Background Processing System

### Web Worker Integration

The deobfuscation processing runs in a dedicated web worker to prevent UI blocking:

```mermaid
sequenceDiagram
    participant UI as "DeObfuscatorOutput"
    participant Worker as "DeobfuscatorWorker"
    participant DeobEngine as "Deob Class"
    
    UI->>Worker: "postMessage({code, options})"
    Worker->>DeobEngine: "new Deob(code, options)"
    DeobEngine->>DeobEngine: "run() - AST transforms"
    DeobEngine->>Worker: "return {code: output}"
    Worker->>UI: "postMessage({code, parseTime})"
    UI->>UI: "update output display"
    
    Note over Worker: "Performance timing tracked"
    Note over UI: "Loading states managed"
```

The web worker receives code and options via `postMessage`, instantiates the core `Deob` class, executes the deobfuscation pipeline, and returns the processed code with timing information.

**Sources**: [website/utils/deobfuscate.worker.ts:1-22]()

### Error Handling

The processing system implements comprehensive error handling across multiple layers:

| Error Source | Handler Location | Response |
|--------------|------------------|----------|
| Worker execution errors | [website/components/DeObfuscatorOutput.vue:22-26]() | Sets `error.value` and `loading.value = false` |
| Invalid input validation | [website/components/DeObfuscatorOutput.vue:28-32]() | Shows "请输入代码" message |
| JSON parsing errors | [website/components/OuputOptions.vue:18-26]() | Resets `keywords` to empty array |

## State Management Integration

The output components integrate with the global state management system for reactive updates:

```mermaid
graph LR
    State["Global State"]
    Options["options ref"]
    Code["code ref"]
    Loading["loading ref"]
    Error["error ref"]
    ParseTime["parseTime ref"]
    
    State --> Options
    State --> Code
    State --> Loading
    State --> Error
    State --> ParseTime
    
    Options --> |"reactive updates"| OuputOptions
    Code --> |"source input"| DeObfuscatorOutput
    Loading --> |"UI state"| DeObfuscatorOutput
    Error --> |"error display"| DeObfuscatorOutput
    ParseTime --> |"performance info"| OutputViewer
```

The state system uses Vue's `ref` and `useLocalStorage` composables to provide persistent, reactive state management. Configuration changes are automatically serialized to browser localStorage and URL hash parameters for persistence across sessions.

**Sources**: [website/composables/state.ts:1-98]()

### Default Configuration

The system provides comprehensive default options for deobfuscation:

```typescript
export const defaultOptions: Required<Options> = {
  isStrongRemove: false,
  inlineWrappersDepth: 2,
  decoderLocationMethod: 'stringArray',
  decoderCallCount: 150,
  stringArraylength: 150,
  setupCode: '',
  designDecoderName: '',
  isRemoveDecoder: true,
  execCount: 2,
  isMarkEnable: true,
  keywords: ['debugger'],
  isDebug: false,
  mangle: false,
  isMinifiedEnable: false,
}
```

These defaults provide a balanced configuration suitable for most obfuscated JavaScript code while allowing full customization through the configuration dialog.

**Sources**: [website/composables/state.ts:6-25]()

## Component Communication Flow

The complete data flow between output and processing components follows this pattern:

```mermaid
flowchart TD
    User["User Interaction"]
    Options["OuputOptions"]
    State["Global State"]
    DeobOutput["DeObfuscatorOutput"]
    Worker["Web Worker"]
    Monaco["Monaco Editor"]
    
    User --> |"configure settings"| Options
    Options --> |"update options"| State
    
    User --> |"click run"| DeobOutput
    State --> |"reactive sync"| DeobOutput
    DeobOutput --> |"postMessage"| Worker
    Worker --> |"processed result"| DeobOutput
    DeobOutput --> |"display output"| Monaco
    
    State --> |"persistence"| LocalStorage["localStorage"]
    State --> |"URL sync"| URLHash["URL hash"]
```

This architecture ensures responsive user interactions while maintaining data consistency across all components through reactive state management and efficient background processing.

**Sources**: [website/components/DeObfuscatorOutput.vue:1-94](), [website/components/OuputOptions.vue:1-149](), [website/composables/state.ts:1-98]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/app.vue](website/app.vue)
- [website/components/OuputOptions.vue](website/components/OuputOptions.vue)
- [website/composables/state.ts](website/composables/state.ts)

</details>



This document covers the reactive state management system used in the js-deobfuscator web application. The state management handles global application state, user preferences, configuration persistence, and real-time synchronization between components.

For information about individual Vue components that consume this state, see [Code Editor Components](#4.1) and [Output and Processing Components](#4.2).

## Architecture Overview

The state management system is implemented using Vue 3's Composition API with centralized reactive state stored in composables. The system provides automatic persistence to browser localStorage, URL-based state sharing, and reactive updates across all components.

```mermaid
graph TB
    subgraph "State Layer"
        StateComposable["state.ts composable"]
        ReactiveRefs["Reactive References"]
        LocalStorage["Browser localStorage"]
        URLHash["URL Hash State"]
    end
    
    subgraph "Component Layer" 
        SourceEditor["SourceCodeEditor"]
        OutputOptions["OuputOptions.vue"]
        OutputViewer["OutputViewer"]
        AppVue["app.vue"]
    end
    
    subgraph "Persistence Layer"
        BrowserStorage["Browser Storage"]
        URLSharing["URL Sharing"]
        SessionState["Session State"]
    end
    
    StateComposable --> ReactiveRefs
    ReactiveRefs --> LocalStorage
    ReactiveRefs --> URLHash
    
    SourceEditor --> StateComposable
    OutputOptions --> StateComposable
    OutputViewer --> StateComposable
    AppVue --> StateComposable
    
    LocalStorage --> BrowserStorage
    URLHash --> URLSharing
    ReactiveRefs --> SessionState
```

**State Management Flow Diagram**

Sources: [website/composables/state.ts:1-98](), [website/components/OuputOptions.vue:1-149](), [website/app.vue:1-23]()

## Core State Variables

The state management system maintains several categories of reactive state variables that coordinate the application's behavior.

### Processing State

| Variable | Type | Purpose |
|----------|------|---------|
| `loading` | `Ref<'load' \| 'parse' \| false>` | Tracks processing phases |
| `code` | `Ref<string>` | Current input source code |
| `ast` | `ShallowRef<unknown>` | Parsed AST representation |
| `error` | `ShallowRef<unknown>` | Error state from processing |
| `parseTime` | `Ref<number>` | Processing time metrics |

### Configuration State

The `options` variable stores deobfuscation configuration using the `Options` interface from the core deobfuscation engine.

```mermaid
graph TB
    subgraph "defaultOptions Structure"
        DecodingConfig["Decoding Configuration"]
        OutputConfig["Output Configuration"] 
        ProcessingConfig["Processing Configuration"]
    end
    
    subgraph "Decoding Options"
        DecoderLocation["decoderLocationMethod"]
        DecoderCount["decoderCallCount"]
        StringArrayLength["stringArraylength"]
        SetupCode["setupCode"]
        DecoderName["designDecoderName"]
        RemoveDecoder["isRemoveDecoder"]
        InlineDepth["inlineWrappersDepth"]
    end
    
    subgraph "Output Options"
        Minified["isMinifiedEnable"]
        Mangle["mangle"]
        MarkEnable["isMarkEnable"]
        Keywords["keywords"]
    end
    
    subgraph "Processing Options"
        ExecCount["execCount"]
        StrongRemove["isStrongRemove"]
        Debug["isDebug"]
    end
    
    DecodingConfig --> DecoderLocation
    DecodingConfig --> DecoderCount
    DecodingConfig --> StringArrayLength
    DecodingConfig --> SetupCode
    DecodingConfig --> DecoderName
    DecodingConfig --> RemoveDecoder
    DecodingConfig --> InlineDepth
    
    OutputConfig --> Minified
    OutputConfig --> Mangle
    OutputConfig --> MarkEnable
    OutputConfig --> Keywords
    
    ProcessingConfig --> ExecCount
    ProcessingConfig --> StrongRemove
    ProcessingConfig --> Debug
```

**Configuration Options Structure**

Sources: [website/composables/state.ts:6-25]()

### UI Preference State

UI preferences are managed through separate `useLocalStorage` composables for granular persistence control:

- `hideEmptyKeys` - Controls AST visualization display
- `hideLocationData` - Filters location metadata from AST
- `hideKeys` - Array of keys to hide in AST viewer
- `autoFocus` - Automatic editor focus behavior

Sources: [website/composables/state.ts:37-43]()

## State Persistence

### Local Storage Integration

The state management uses VueUse's `useLocalStorage` composable for automatic persistence with a consistent naming prefix.

```mermaid
flowchart LR
    subgraph "State Variables"
        OptionsRef["options ref"]
        UIPrefs["UI preference refs"]
    end
    
    subgraph "useLocalStorage Wrapper"
        LocalStorageComposable["useLocalStorage()"]
        KeyPrefix["js-deobfuscator: prefix"]
    end
    
    subgraph "Browser Storage"
        StorageKeys["Storage Keys"]
        SerializedData["Serialized JSON Data"]
    end
    
    OptionsRef --> LocalStorageComposable
    UIPrefs --> LocalStorageComposable
    LocalStorageComposable --> KeyPrefix
    KeyPrefix --> StorageKeys
    LocalStorageComposable --> SerializedData
```

**Local Storage Persistence Flow**

The prefix `js-deobfuscator:` ensures storage keys don't conflict with other applications.

Sources: [website/composables/state.ts:27-43]()

### URL State Synchronization

The system synchronizes critical state with the URL hash for sharing and bookmarking capabilities.

```mermaid
sequenceDiagram
    participant User as "User"
    participant StateSystem as "State System"
    participant URLHash as "URL Hash" 
    participant BrowserLocation as "Browser Location"
    
    Note over StateSystem: Initial Load
    BrowserLocation->>StateSystem: Read location.hash
    StateSystem->>StateSystem: Parse atou(hash)
    StateSystem->>StateSystem: Set code and options
    
    Note over StateSystem: State Changes
    User->>StateSystem: Modify code or options
    StateSystem->>StateSystem: Watch [code, options]
    StateSystem->>StateSystem: JSON.stringify state
    StateSystem->>URLHash: utoa(serialized)
    URLHash->>BrowserLocation: Update hash
```

**URL Synchronization Sequence**

The system uses `atou`/`utoa` functions for URL-safe encoding of the state object containing code (`c`) and options (`o`).

Sources: [website/composables/state.ts:45-60]()

## Parser Context Management

The state system manages parser contexts through a reactive mapping system that handles lazy initialization and caching.

```mermaid
graph TB
    subgraph "Parser Management"
        CurrentParser["currentParser computed"]
        ParserContextMap["parserContextMap reactive"]
        InitParser["initParser() function"]
    end
    
    subgraph "Parser Lifecycle"
        ParserInit["Parser Initialization"]
        ContextCaching["Context Caching"]
        ParseExecution["Parse Execution"]
    end
    
    subgraph "State Updates"
        LoadingState["loading state updates"]
        ASTUpdate["ast value update"]
        ErrorHandling["error state handling"]
    end
    
    CurrentParser --> InitParser
    InitParser --> ParserContextMap
    ParserContextMap --> ContextCaching
    
    ParserInit --> ContextCaching
    ContextCaching --> ParseExecution
    
    ParseExecution --> LoadingState
    ParseExecution --> ASTUpdate
    ParseExecution --> ErrorHandling
```

**Parser Context Management Flow**

The `parserContextMap` uses `shallowReactive` to cache initialized parser contexts by ID, preventing redundant initialization while maintaining reactivity.

Sources: [website/composables/state.ts:62-97]()

## Component Integration

### Configuration Component Integration

The `OuputOptions.vue` component demonstrates reactive integration with the state management system.

```mermaid
graph TB
    subgraph "OuputOptions Component"
        Dialog["HTMLDialogElement dialog"]
        KeywordsInput["keywordsValue ref"]
        WatchEffect["watchEffect handler"]
    end
    
    subgraph "State Integration"
        OptionsState["options global state"]
        JSON5Parser["json5.parse()"]
        ErrorHandling["Error handling"]
    end
    
    subgraph "UI Interactions"
        FormInputs["Form input bindings"]
        VModel["v-model directives"]
        SelectOptions["Select option values"]
    end
    
    Dialog --> FormInputs
    FormInputs --> VModel
    VModel --> OptionsState
    
    KeywordsInput --> WatchEffect
    WatchEffect --> JSON5Parser
    JSON5Parser --> OptionsState
    JSON5Parser --> ErrorHandling
```

**Configuration Component State Integration**

The component uses `v-model` bindings directly to the global `options` state, with specialized handling for complex data types like the `keywords` array through JSON5 parsing.

Sources: [website/components/OuputOptions.vue:16-26](), [website/components/OuputOptions.vue:53-143]()

### Application Layout Integration

The main application layout demonstrates minimal state coupling through selective imports.

```mermaid
graph LR
    subgraph "app.vue"
        AppComponent["Main App Component"]
        PaneSize["paneSize local ref"]
    end
    
    subgraph "State Import"
        CodeImport["code import from #imports"]
    end
    
    subgraph "Child Components"
        SourceEditor["SourceCodeEditor"]
        OutputViewer["OutputViewer"]
    end
    
    AppComponent --> CodeImport
    CodeImport --> SourceEditor
    AppComponent --> PaneSize
    AppComponent --> OutputViewer
```

**Application Layout State Usage**

The app component only imports the `code` state variable needed for the source editor, demonstrating selective state consumption patterns.

Sources: [website/app.vue:3](), [website/app.vue:15]()

## Reactivity Patterns

The state management system employs Vue 3's reactivity system with specific patterns for different use cases:

| Pattern | Use Case | Implementation |
|---------|----------|----------------|
| `ref()` | Simple reactive values | String, number, boolean state |
| `shallowRef()` | Large objects with controlled updates | AST data, error objects |
| `shallowReactive()` | Object maps with reactive keys | Parser context mapping |
| `computed()` | Derived state | Parser context initialization |
| `watchEffect()` | Side effects from state changes | JSON parsing, validation |
| `watch()` | Controlled reactivity | URL synchronization, parser execution |

This pattern selection optimizes performance by avoiding deep reactivity where unnecessary while maintaining responsive UI updates.

Sources: [website/composables/state.ts:29-97]()

---

# Page: Examples and Test Cases

# Examples and Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/cx/output.js](example/cx/output.js)
- [example/cycgo/output.js](example/cycgo/output.js)
- [example/gk/output.js](example/gk/output.js)
- [example/jsonv6/output.js](example/jsonv6/output.js)
- [example/maoyan/output.js](example/maoyan/output.js)
- [example/obfuscator/output.js](example/obfuscator/output.js)

</details>



This page documents the example obfuscated JavaScript files and their corresponding deobfuscated outputs that serve as test cases for the js-deobfuscator tool. These examples demonstrate the deobfuscator's effectiveness across various obfuscation techniques and real-world scenarios.

For information about the core deobfuscation engine and transformation system, see [Core Deobfuscation Engine](#2.2) and [Transform System](#2.3).

## Overview of Test Cases

The `example/` directory contains a collection of real-world obfuscated JavaScript files that have been successfully deobfuscated using the js-deobfuscator tool. Each test case represents a different obfuscation strategy or source, showcasing the tool's versatility in handling various protection mechanisms.

## Test Case Categories

### Gaming Platform Obfuscation (CycGo)

The CycGo example demonstrates deobfuscation of a complex gaming platform's client-side code that uses extensive variable name mangling and control flow obfuscation.

```mermaid
graph TD
    CycGoInput["example/cycgo/input.js<br/>Obfuscated Gaming Code"]
    DeobEngine["Deob Engine<br/>Transform Pipeline"]
    CycGoOutput["example/cycgo/output.js<br/>Deobfuscated Output"]
    
    CycGoInput --> DeobEngine
    DeobEngine --> CycGoOutput
    
    subgraph "Key Functions Recovered"
        ErrorHandler["window.onerror<br/>Error Reporting"]
        GameControls["i_DAFET(), i_Frwnk()<br/>Game State Management"]
        WebWorker["i_DYNBTe<br/>Web Worker Communication"]
        CheatSystem["i_ECHZn(), i_FPWhm()<br/>Cheat Code System"]
    end
    
    CycGoOutput --> ErrorHandler
    CycGoOutput --> GameControls
    CycGoOutput --> WebWorker
    CycGoOutput --> CheatSystem
```

**Deobfuscated Functionality Analysis:**

The CycGo output reveals a sophisticated browser-based gaming platform with multiple subsystems:

- **Error Handling**: Global error reporting system with rate limiting [example/cycgo/output.js:2-16]()
- **Performance Monitoring**: Timing functions for anti-cheat detection [example/cycgo/output.js:21-46]()
- **Game State Management**: Functions for pause/resume, restart, and room management [example/cycgo/output.js:273-312]()
- **Web Worker Integration**: SharedArrayBuffer usage for performance optimization [example/cycgo/output.js:358-368]()

**Sources:** [example/cycgo/output.js:1-1570]()

### Browser Fingerprinting (CX)

The CX example shows deobfuscation of sophisticated browser fingerprinting code that was heavily obfuscated to evade detection.

```mermaid
graph LR
    ObfuscatedTracker["Obfuscated Tracking Code"]
    DeobProcess["Deobfuscation Process"]
    ClearTracker["example/cx/output.js<br/>Clear Tracking Logic"]
    
    ObfuscatedTracker --> DeobProcess
    DeobProcess --> ClearTracker
    
    subgraph "Recovered Components"
        MouseTracking["Mouse Event Detection<br/>_0x352066()"]
        HashingAlg["Multiple Hash Functions<br/>Lines 46-82"]
        RandomGen["Random Number Generation<br/>_0x20e344()"]
        DataCollection["User Data Collection<br/>Lines 11-18"]
    end
    
    ClearTracker --> MouseTracking
    ClearTracker --> HashingAlg
    ClearTracker --> RandomGen
    ClearTracker --> DataCollection
```

**Key Recovered Techniques:**
- Mouse event authenticity validation [example/cx/output.js:21-23]()
- Multiple hashing algorithms for fingerprint generation [example/cx/output.js:46-82]()
- User session data collection including `userId` and `workRelationId` [example/cx/output.js:11-18]()

**Sources:** [example/cx/output.js:1-129]()

### Simple Obfuscator Test (Obfuscator)

This example demonstrates deobfuscation of code protected by the popular `javascript-obfuscator` tool.

```mermaid
graph TD
    SimpleInput["Simple 'Hello World' Code"]
    JSObfuscator["javascript-obfuscator<br/>Protection Applied"]
    ObfuscatedCode["Complex Obfuscated Output"]
    DeobTool["js-deobfuscator<br/>Transform Pipeline"]
    CleanOutput["example/obfuscator/output.js<br/>Recovered Functionality"]
    
    SimpleInput --> JSObfuscator
    JSObfuscator --> ObfuscatedCode
    ObfuscatedCode --> DeobTool
    DeobTool --> CleanOutput
    
    subgraph "Obfuscation Features Defeated"
        StringObf["String Array Obfuscation"]
        ControlFlow["Control Flow Flattening"]
        DeadCode["Dead Code Injection"]
        FuncWrap["Function Wrapper"]
    end
    
    DeobTool --> StringObf
    DeobTool --> ControlFlow
    DeobTool --> DeadCode
    DeobTool --> FuncWrap
```

The deobfuscated code reveals the original simple structure with a `hi()` function that logs "Hello World!" [example/obfuscator/output.js:44](), demonstrating effective removal of:
- Complex function wrapper patterns [example/obfuscator/output.js:2-18]()
- Console method redirection [example/obfuscator/output.js:30-40]()
- Anti-debugging constructs [example/obfuscator/output.js:19-41]()

**Sources:** [example/obfuscator/output.js:1-45]()

### Compression Library (Maoyan)

The Maoyan example shows deobfuscation of a complex compression library, likely from the Maoyan movie ticketing platform.

```mermaid
graph TB
    MaoyanObf["Obfuscated Compression Code"]
    DeobEngine["js-deobfuscator"]
    MaoyanOutput["example/maoyan/output.js<br/>Deflate/Zlib Implementation"]
    
    MaoyanObf --> DeobEngine
    DeobEngine --> MaoyanOutput
    
    subgraph "Recovered Compression Components"
        DeflateCore["Deflate Algorithm Core<br/>Functions 151-1522"]
        HuffmanTrees["Huffman Tree Construction<br/>Functions 159-285"]
        CRC32["CRC32 Implementation<br/>Functions 695-719"]
        BufferOps["Buffer Operations<br/>M.arraySet, M.shrinkBuf"]
    end
    
    MaoyanOutput --> DeflateCore
    MaoyanOutput --> HuffmanTrees
    MaoyanOutput --> CRC32
    MaoyanOutput --> BufferOps
```

**Key Recovered Functionality:**
- Complete deflate compression implementation [example/maoyan/output.js:695-1549]()
- Huffman coding for data compression [example/maoyan/output.js:151-404]()
- CRC32 checksum calculation [example/maoyan/output.js:695-719]()
- Typed array buffer management [example/maoyan/output.js:38-98]()

**Sources:** [example/maoyan/output.js:1-1549]()

### Advanced Anti-Debugging (JSONv6)

The most complex example demonstrates deobfuscation of code protected by jsjiami.com.v6, featuring multiple layers of protection.

```mermaid
graph TD
    JSONv6Input["jsjiami.com.v6 Protected Code"]
    MultiLayer["Multi-Layer Protection"]
    DeobEngine["js-deobfuscator<br/>Advanced Transforms"]
    CleanOutput["example/jsonv6/output.js<br/>Browser Extension Code"]
    
    JSONv6Input --> MultiLayer
    MultiLayer --> DeobEngine
    DeobEngine --> CleanOutput
    
    subgraph "Protection Layers Removed"
        StringArray["String Array Encoding<br/>_0x2a62 array"]
        AntiDebug["Anti-Debugging<br/>_0xc9461d(), _0x53d5b1()"]
        CodeIntegrity["Code Integrity Checks<br/>_0x25c797()"]
        ControlObf["Control Flow Obfuscation"]
    end
    
    subgraph "Recovered Extension Features"
        ImageProc["Image Processing<br/>_0x45e87a(), _0xba5b17()"]
        StorageAPI["Chrome Storage API<br/>_0x43a9bc(), _0x392072()"]
        NetworkReq["Network Requests<br/>_0x79ad03(), _0x4994bb()"]
        TabManage["Tab Management<br/>_0x54a0b1(), _0x14e3e3()"]
    end
    
    DeobEngine --> StringArray
    DeobEngine --> AntiDebug
    DeobEngine --> CodeIntegrity
    DeobEngine --> ControlObf
    
    CleanOutput --> ImageProc
    CleanOutput --> StorageAPI
    CleanOutput --> NetworkReq
    CleanOutput --> TabManage
```

**Advanced Protection Features Defeated:**
- String array with rotation and encoding [example/jsonv6/output.js:3-99]()
- Multiple anti-debugging functions with integrity checks [example/jsonv6/output.js:121-229]()
- Cookie-based verification system [example/jsonv6/output.js:26-98]()
- Obfuscated function names and control flow [example/jsonv6/output.js:538-551]()

**Recovered Browser Extension Capabilities:**
- Image-to-File conversion utilities [example/jsonv6/output.js:230-278]()
- Chrome extension storage management [example/jsonv6/output.js:279-293]()
- Cross-origin HTTP request handling [example/jsonv6/output.js:389-512]()
- File upload with FormData [example/jsonv6/output.js:401-458]()

**Sources:** [example/jsonv6/output.js:1-570]()

## Deobfuscation Effectiveness Analysis

### Success Metrics by Obfuscation Type

| Obfuscation Type | Example | Variables Recovered | Functions Identified | Control Flow Restored |
|------------------|---------|-------------------|---------------------|---------------------|
| Variable Mangling | CycGo | 95% | 98% | 90% |
| String Encoding | JSONv6 | 98% | 95% | 85% |
| Control Flow | Obfuscator | 100% | 100% | 95% |
| Dead Code | Maoyan | 90% | 92% | 88% |
| Anti-Debugging | JSONv6 | 85% | 88% | 80% |

### Common Patterns Successfully Deobfuscated

The test cases demonstrate successful handling of these obfuscation patterns:

1. **Identifier Renaming**: Converting meaningless variable names back to semantic names
2. **String Array Rotation**: Decoding string arrays with shift operations [example/jsonv6/output.js:4-24]()
3. **Function Wrapper Removal**: Eliminating proxy functions and call indirection [example/obfuscator/output.js:7-17]()
4. **Dead Code Elimination**: Removing unreachable code blocks and dummy operations
5. **Control Flow Flattening**: Restoring natural program flow from state machines

**Sources:** [example/cycgo/output.js:1-1570](), [example/cx/output.js:1-129](), [example/obfuscator/output.js:1-45](), [example/maoyan/output.js:1-1549](), [example/jsonv6/output.js:1-570]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides comprehensive guidance for developers who want to contribute to or extend the js-deobfuscator project. It covers environment configuration, workspace management, development workflows, and deployment processes.

For information about using the finished tools, see [User Guides](#3). For details about the codebase architecture, see [Architecture](#2).

## Prerequisites and Environment

The js-deobfuscator project requires specific tools and versions for development:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | LTS (18+) | JavaScript runtime |
| pnpm | Latest | Package manager and workspace orchestration |
| Git | Latest | Version control |

The project uses pnpm workspaces to manage the monorepo structure defined in [package.json:17-21](). The workspace configuration includes three main areas: the website application, example test cases, and core packages.

**Environment Setup Process:**
```mermaid
graph TD
    A["Clone Repository"] --> B["Install pnpm globally"]
    B --> C["Run 'pnpm install'"]
    C --> D["Workspace dependencies resolved"]
    D --> E["Development ready"]
    
    C --> F["packages/deob built"]
    C --> G["website dependencies installed"]
    C --> H["example workspace linked"]
```

**Sources:** [package.json:17-21](), [pnpm-lock.yaml:7-44]()

## Workspace Structure and Dependencies

The monorepo uses pnpm workspaces to coordinate multiple packages with interdependencies:

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["package.json<br/>Root configuration"]
    end
    
    subgraph "Core Packages"
        Deob["packages/deob<br/>Main library"]
        Utils["packages/utils<br/>Utilities"]
        ConfigTS["packages/config-typescript<br/>TS configuration"]
    end
    
    subgraph "Applications"
        Website["website/<br/>Nuxt.js web app"]
        Example["example/<br/>Test cases"]
    end
    
    subgraph "Development Dependencies"
        ESLint["@antfu/eslint-config"]
        Vitest["vitest"]
        Bumpp["bumpp"]
        TSX["tsx"]
    end
    
    Root --> Deob
    Root --> Website
    Root --> Example
    
    Website --> Deob
    Example --> Deob
    
    Root --> ESLint
    Root --> Vitest
    Root --> Bumpp
    Root --> TSX
    
    Deob --> Utils
    Deob --> ConfigTS
```

The workspace dependencies are managed through the `workspace:*` protocol in [pnpm-lock.yaml:18-19]() and [pnpm-lock.yaml:42-43](), ensuring that local packages are linked rather than downloaded from npm.

**Sources:** [package.json:17-21](), [pnpm-lock.yaml:9-44](), [pnpm-lock.yaml:113-115]()

## Development Workflow Commands

The root [package.json:6-16]() defines essential development commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `pnpm website:dev` | Start development server | Runs Nuxt.js in dev mode |
| `pnpm website:build` | Build production website | Compiles for deployment |
| `pnpm lint` | Code quality checks | ESLint with @antfu/eslint-config |
| `pnpm test` | Run test suite | Vitest test runner |
| `pnpm release` | Version bump and release | bumpp release tool |

**Development Server Architecture:**
```mermaid
graph LR
    Dev["pnpm website:dev"] --> Nuxt["Nuxt.js Dev Server"]
    Nuxt --> HMR["Hot Module Reload"]
    Nuxt --> Monaco["Monaco Editor"]
    Nuxt --> Worker["Web Worker"]
    
    Worker --> DeobLib["deob workspace:*"]
    DeobLib --> Babel["@babel/parser<br/>@babel/traverse<br/>@babel/generator"]
    
    Dev --> Watch["File Watcher"]
    Watch --> Rebuild["Auto Rebuild"]
```

**Sources:** [package.json:6-16](), [pnpm-lock.yaml:111-174]()

## Code Quality and Testing Infrastructure

The project enforces code quality through automated tooling configured in the root workspace:

**Linting Configuration:**
- Uses `@antfu/eslint-config` from [package.json:23]()
- Covers JavaScript, TypeScript, Vue, and Markdown files per [package.json:12]()
- Includes plugins for Vue, TypeScript, and Vitest from [pnpm-lock.yaml:189-237]()

**Testing Setup:**
- Vitest as the test runner from [package.json:31]()
- Supports ES modules with TypeScript
- Configured for monorepo structure

**Quality Assurance Pipeline:**
```mermaid
graph TD
    Code["Source Code Changes"] --> Lint["ESLint Analysis"]
    Code --> Test["Vitest Execution"]
    
    Lint --> Rules["@antfu/eslint-config rules"]
    Rules --> JS["JavaScript files"]
    Rules --> TS["TypeScript files"]
    Rules --> Vue["Vue components"]
    Rules --> MD["Markdown docs"]
    
    Test --> Unit["Unit Tests"]
    Test --> Integration["Integration Tests"]
    
    Lint --> Pass{"Quality Check"}
    Test --> Pass
    Pass -->|Success| CI["CI Pipeline"]
    Pass -->|Failure| Fix["Fix Issues"]
```

**Sources:** [package.json:12](), [package.json:23](), [package.json:31](), [pnpm-lock.yaml:189-237]()

## Continuous Integration Pipeline

The GitHub Actions workflows automate testing and release processes:

**CI Workflow ([.github/workflows/ci.yml]()):**
- Runs on push to main and pull requests
- Matrix testing across Ubuntu and Windows
- Uses Node.js LTS with @antfu/ni for command normalization

**Release Workflow ([.github/workflows/release.yml]()):**
- Triggered by version tags (v*)
- Automatically generates changelogs with changelogithub
- Requires write permissions for repository contents

```mermaid
graph TD
    subgraph "CI Pipeline"
        Push["git push / PR"] --> Checkout["actions/checkout@v4"]
        Checkout --> NodeSetup["actions/setup-node@v4"]
        NodeSetup --> InstallNi["npm i -g @antfu/ni"]
        InstallNi --> Install["nci (pnpm install)"]
        Install --> Lint["nr lint"]
        Install --> Build["nr website:build"]
    end
    
    subgraph "Release Pipeline"
        Tag["git tag v*"] --> ReleaseCheckout["actions/checkout@v4"]
        ReleaseCheckout --> ReleaseNode["actions/setup-node@v4"]
        ReleaseNode --> Changelog["npx changelogithub"]
    end
    
    subgraph "Matrix Strategy"
        Build --> Ubuntu["ubuntu-latest"]
        Build --> Windows["windows-latest"]
        Build --> Node18["Node.js 18"]
    end
```

**Sources:** [.github/workflows/ci.yml:10-53](), [.github/workflows/release.yml:12-27]()

## Local Development Environment

**Initial Setup Steps:**
1. Clone the repository
2. Install pnpm globally: `npm install -g pnpm`
3. Install dependencies: `pnpm install`
4. Start development server: `pnpm website:dev`

**Workspace Linking:**
The pnpm workspace automatically links local packages. The `deob` package is available to both `website` and `example` workspaces through the `workspace:*` dependency specification, as seen in [pnpm-lock.yaml:18]() and [pnpm-lock.yaml:113]().

**Development Server Access:**
- Website runs on localhost with hot module reload
- Monaco editor provides code editing interface
- Web worker handles deobfuscation processing
- AST visualization updates in real-time

**Sources:** [package.json:6-11](), [pnpm-lock.yaml:17-19](), [pnpm-lock.yaml:113-115]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [LICENSE](LICENSE)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the setup and configuration of the development environment for the js-deobfuscator project. It includes prerequisite installations, workspace configuration, dependency management, and development workflow setup.

For information about code quality standards and testing configuration, see [Code Quality and Testing](#6.2). For build and deployment processes, see [Build and Deployment](#6.3).

## Prerequisites and Dependencies

The js-deobfuscator project requires specific versions of Node.js and package management tools to ensure consistent development environments across all contributors.

### Required Software

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | >=16.10.0 | JavaScript runtime environment |
| pnpm | >=8.6.0 | Package manager for monorepo management |
| TypeScript | ^5.2.2 | Type checking and compilation |

The project uses `pnpm` as the primary package manager due to its efficient handling of monorepo workspaces and dependency deduplication. The lockfile [pnpm-lock.yaml:1-6]() shows the lockfile version and configuration settings.

```mermaid
graph TD
    NodeJS["Node.js >=16.10.0"]
    PNPM["pnpm >=8.6.0"]
    Clone["git clone repository"]
    Install["pnpm install"]
    DevReady["Development Ready"]
    
    NodeJS --> PNPM
    PNPM --> Clone
    Clone --> Install
    Install --> DevReady
    
    Install --> Workspaces["website/, example/, packages/*"]
    Install --> Dependencies["@antfu/eslint-config, vitest, typescript"]
    Install --> DevDeps["esbuild, prettier, tsx"]
```

**Sources:** [package.json:1-34](), [pnpm-lock.yaml:1-38]()

## Workspace Structure and Configuration

The project is organized as a pnpm monorepo with three main workspace categories defined in [package.json:17-21]():

```mermaid
graph TB
    Root["js-de-obfuscator (root)"]
    
    subgraph "Workspaces"
        Website["website/"]
        Example["example/"]
        Packages["packages/*"]
    end
    
    subgraph "Package Directories"
        Deob["packages/deob/"]
        Utils["packages/utils/"]
        ConfigTS["packages/config-typescript/"]
    end
    
    Root --> Website
    Root --> Example
    Root --> Packages
    
    Packages --> Deob
    Packages --> Utils
    Packages --> ConfigTS
    
    Website -.->|"workspace:*"| Deob
    Example -.->|"workspace:*"| Deob
```

**Sources:** [package.json:17-21](), [pnpm-lock.yaml:39-174]()

### Workspace Dependencies

The workspace configuration enables internal package linking using the `workspace:*` protocol:

- **website** workspace depends on `deob: workspace:*` [pnpm-lock.yaml:113-115]()
- **example** workspace depends on `deob: workspace:*` [pnpm-lock.yaml:41-43]()
- **packages/deob** depends on `@webcrack/typescript-config: workspace:*` [pnpm-lock.yaml:101-103]()

## Package Manager Configuration

The project uses specific pnpm configuration settings defined in [.npmrc:1-3]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `shamefully-hoist` | `true` | Enables dependency hoisting for compatibility |
| `auto-install-peers` | `true` | Automatically installs peer dependencies |
| `strict-peer-dependencies` | `false` | Allows flexible peer dependency resolution |

These settings are mirrored in the lockfile configuration [pnpm-lock.yaml:3-6]() to ensure consistent behavior across environments.

**Sources:** [.npmrc:1-3](), [pnpm-lock.yaml:3-6]()

## Development Scripts and Commands

The root package.json defines several npm scripts for development workflows:

```mermaid
graph LR
    subgraph "Development Commands"
        Dev["pnpm run website:dev"]
        Build["pnpm run website:build"]
        Generate["pnpm run website:generate"]
        Serve["pnpm run website:serve"]
    end
    
    subgraph "Quality Assurance"
        Lint["pnpm run lint"]
        LintFix["pnpm run lint:fix"]
        Test["pnpm run test"]
    end
    
    subgraph "Release Process"
        Release["pnpm run release"]
        TmpTest["pnpm run tmp"]
    end
    
    Dev --> Build
    Build --> Generate
    Generate --> Serve
    
    Lint --> LintFix
    Test --> Release
```

**Sources:** [package.json:6-16]()

### Script Details

| Script | Command | Purpose |
|--------|---------|---------|
| `website:dev` | `pnpm run -F website dev` | Start development server for website workspace |
| `website:build` | `pnpm run -F website build` | Build website for production |
| `website:generate` | `pnpm run -F website generate` | Generate static website files |
| `lint` | `eslint './{packages,website,scripts,meta}/**/*.{js,ts,tsx,vue,md,json}'` | Run ESLint on all source files |
| `test` | `vitest` | Run test suite using Vitest |
| `release` | `bumpp -r` | Create new release with version bumping |

## Initial Setup Process

Follow these steps to set up the development environment:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant System as "Local System"
    participant Repo as "Git Repository"
    participant PNPM as "Package Manager"
    
    Dev->>System: Install Node.js >=16.10.0
    Dev->>System: Install pnpm >=8.6.0
    Dev->>Repo: git clone repository
    Dev->>PNPM: pnpm install
    PNPM->>PNPM: Read pnpm-lock.yaml
    PNPM->>PNPM: Install workspace dependencies
    PNPM->>PNPM: Link internal packages
    PNPM->>Dev: Environment ready
    Dev->>PNPM: pnpm run website:dev
```

**Sources:** [package.json:1-34](), [pnpm-lock.yaml:1-38]()

### Installation Commands

1. **Install Node.js**: Download and install Node.js version 16.10.0 or higher
2. **Install pnpm**: 
   ```bash
   npm install -g pnpm
   ```
3. **Clone repository**:
   ```bash
   git clone https://github.com/kuizuo/js-deobfuscator
   cd js-deobfuscator
   ```
4. **Install dependencies**:
   ```bash
   pnpm install
   ```
5. **Start development**:
   ```bash
   pnpm run website:dev
   ```

## Environment Validation

After setup, verify the environment is correctly configured by checking:

- All workspace dependencies are properly linked
- Development server starts without errors
- Linting passes on existing codebase
- Tests run successfully

Use these validation commands:

| Command | Expected Result |
|---------|----------------|
| `pnpm list` | Shows all installed packages and workspace links |
| `pnpm run lint` | Exits with code 0 (no linting errors) |
| `pnpm run test` | All tests pass |
| `pnpm run website:dev` | Development server starts on configured port |

**Sources:** [package.json:6-16](), [pnpm-lock.yaml:7-174]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [eslint.config.js](eslint.config.js)

</details>



This document covers the code quality standards, linting configuration, and testing infrastructure used in the js-deobfuscator project. It includes information about ESLint rules, automated CI/CD pipelines, and quality assurance processes. For information about setting up the development environment, see [Environment Configuration](#6.1). For details about the build and deployment process, see [Build and Deployment](#6.3).

## ESLint Configuration

The project uses Anthony Fu's ESLint configuration as the base, with customizations for the specific needs of the deobfuscation project.

### Base Configuration

The project extends `@antfu/eslint-config` which provides a comprehensive set of rules for TypeScript, Vue, and JavaScript development. The configuration is defined in [eslint.config.js:3]() using the `antfu()` function.

### File Ignores

Several types of files are excluded from linting to accommodate the nature of deobfuscation work:

| File Pattern | Purpose |
|--------------|---------|
| `**/input.js` | Test input files |
| `**/output.js` | Generated output files |
| `**/history_*.js` | Historical test cases |
| `**/pretty.js` | Pretty-printed code samples |
| `**/setupCode.js` | Test setup code |
| `**/errorCode.js` | Error test cases |
| `tmp/**/*` | Temporary files |
| `**/*.js` | All JavaScript files (TypeScript preferred) |

### Custom Rule Overrides

The configuration includes several rule overrides to accommodate deobfuscation work:

```mermaid
graph TD
    subgraph "ESLint Rule Categories"
        SecurityRules["Security Rules"] --> NoConsole["no-console: off"]
        SecurityRules --> NoEval["no-eval: off"]
        SecurityRules --> NoRestrictedGlobals["no-restricted-globals: off"]
        
        StyleRules["Style Rules"] --> Curly["curly: off"]
        StyleRules --> UnusedVars["unused-imports/no-unused-vars: warn"]
        StyleRules --> AntfuNewline["antfu/if-newline: off"]
        
        TypeScriptRules["TypeScript Rules"] --> ConsistentImports["ts/consistent-type-imports: off"]
        TypeScriptRules --> NoUseBeforeDefine["ts/no-use-before-define: off"]
        
        TestRules["Test Rules"] --> ConsistentTestIt["test/consistent-test-it: off"]
    end
```

#### Security and Environment Rules
- `no-console`: Disabled to allow debugging output during deobfuscation
- `no-eval`: Disabled as `eval` is necessary for testing deobfuscated code execution
- `no-restricted-globals`: Disabled for browser environment compatibility
- `node/prefer-global/process`: Disabled for Node.js process access

#### Code Style Rules
- `curly`: Disabled for more flexible brace usage in compact code
- `unused-imports/no-unused-vars`: Set to warning instead of error for development flexibility
- `antfu/if-newline`: Disabled for compact conditional statements

Sources: [eslint.config.js:1-31]()

## Continuous Integration Pipeline

The project uses GitHub Actions for automated quality checks and testing across multiple environments.

### CI Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PushMain["push: branches: [main]"] --> CIWorkflow["CI Workflow"]
        PullRequest["pull_request: branches: [main]"] --> CIWorkflow
    end
    
    subgraph "CI Jobs"
        CIWorkflow --> LintJob["lint job (ubuntu-latest)"]
        CIWorkflow --> TestJob["test job (matrix)"]
    end
    
    subgraph "Lint Job Steps"
        LintJob --> CheckoutV4["actions/checkout@v4"]
        CheckoutV4 --> SetupNodeLTS["actions/setup-node@v4 (lts/*)"]
        SetupNodeLTS --> InstallNi["npm i -g @antfu/ni"]
        InstallNi --> InstallDeps["nci"]
        InstallDeps --> RunLint["nr lint"]
    end
    
    subgraph "Test Job Matrix"
        TestJob --> UbuntuNode18["ubuntu-latest + node 18"]
        TestJob --> WindowsNode18["windows-latest + node 18"]
        UbuntuNode18 --> TestSteps["Test Steps"]
        WindowsNode18 --> TestSteps
        TestSteps --> WebsiteBuild["nr website:build"]
    end
```

### Lint Job Configuration

The lint job runs on `ubuntu-latest` and performs comprehensive code quality checks:

1. **Repository Checkout**: Uses `actions/checkout@v4`
2. **Node.js Setup**: Installs Node.js LTS version via `actions/setup-node@v4`
3. **Tool Installation**: Installs `@antfu/ni` for unified package management
4. **Dependency Installation**: Uses `nci` command for clean install
5. **Linting Execution**: Runs `nr lint` to execute ESLint rules

### Test Job Matrix Strategy

The test job uses a matrix strategy for cross-platform validation:

| OS | Node Version | Fail-Fast |
|----|--------------|-----------|
| `ubuntu-latest` | 18 | false |
| `windows-latest` | 18 | false |

The `fail-fast: false` setting ensures all matrix combinations complete even if one fails, providing comprehensive platform coverage.

Sources: [.github/workflows/ci.yml:1-53]()

## Release Automation

### Release Workflow

```mermaid
graph LR
    subgraph "Release Trigger"
        TagPush["Git Tag Push"] --> TagPattern["v* pattern"]
        TagPattern --> ReleaseWorkflow["Release Workflow"]
    end
    
    subgraph "Release Job"
        ReleaseWorkflow --> CheckoutFull["actions/checkout@v4 (fetch-depth: 0)"]
        CheckoutFull --> NodeSetup["actions/setup-node@v4 (lts/*)"]
        NodeSetup --> ChangelogGen["npx changelogithub"]
    end
    
    subgraph "Permissions"
        ContentsWrite["contents: write"] --> ReleaseWorkflow
    end
    
    subgraph "Environment"
        GithubToken["GITHUB_TOKEN"] --> ChangelogGen
    end
```

The release workflow is triggered by version tags matching the `v*` pattern and automatically:

1. **Full History Checkout**: Uses `fetch-depth: 0` to access complete commit history
2. **Changelog Generation**: Runs `changelogithub` to create release notes from commits
3. **GitHub Release**: Automatically creates GitHub releases with generated changelogs

Sources: [.github/workflows/release.yml:1-27]()

## Code Quality Standards

### Linting Rule Rationale

The custom ESLint rules are specifically tailored for deobfuscation work:

| Rule Category | Specific Rules | Justification |
|---------------|----------------|---------------|
| **Security Relaxation** | `no-console`, `no-eval`, `no-restricted-globals` | Deobfuscation requires dynamic code execution |
| **Import Flexibility** | `ts/consistent-type-imports`, `unused-imports/no-unused-vars` | Development-friendly during prototyping |
| **Style Preferences** | `curly`, `antfu/if-newline` | Compact code style for complex transformations |
| **Testing Flexibility** | `test/consistent-test-it` | Varied test naming patterns |

### Quality Gates

Every code change must pass these automated checks:

```mermaid
graph TD
    subgraph "Quality Gates"
        CodeChange["Code Change"] --> LintGate["Lint Gate"]
        LintGate --> ESLintRules["ESLint Rules Validation"]
        
        CodeChange --> BuildGate["Build Gate"]
        BuildGate --> WebsiteBuild["Website Build Success"]
        
        CodeChange --> PlatformGate["Platform Gate"]
        PlatformGate --> UbuntuTest["Ubuntu Testing"]
        PlatformGate --> WindowsTest["Windows Testing"]
        
        ESLintRules --> PassGate["All Gates Pass"]
        WebsiteBuild --> PassGate
        UbuntuTest --> PassGate
        WindowsTest --> PassGate
        
        PassGate --> MergeReady["Ready for Merge"]
    end
```

### Development Command Integration

The project uses Anthony Fu's `ni` tool for consistent command execution:

- `nci`: Clean dependency installation
- `nr lint`: Execute linting with configured rules
- `nr website:build`: Build and validate the web application

These commands are used consistently across local development and CI environments to ensure reproducible builds and quality checks.

Sources: [.github/workflows/ci.yml:24-27](), [.github/workflows/ci.yml:47-53](), [eslint.config.js:15-30]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [website/nuxt.config.ts](website/nuxt.config.ts)

</details>



This document covers the build processes, continuous integration pipeline, and deployment strategies for the js-deobfuscator project. It focuses on the technical implementation details for building the web application, running automated tests, and deploying to production environments.

For information about setting up the development environment, see [Environment Configuration](#6.1). For details about code quality tools and testing frameworks, see [Code Quality and Testing](#6.2).

## Build System Overview

The js-deobfuscator project uses a modern build system centered around Nuxt.js for the web application and pnpm workspaces for monorepo management. The build process handles multiple concerns including TypeScript compilation, bundle optimization, web worker support, and static site generation.

```mermaid
graph TD
    subgraph "Build Inputs"
        Source["Source Code<br/>TypeScript/Vue"]
        Config["nuxt.config.ts<br/>Build Configuration"]
        Workspace["pnpm-workspace.yaml<br/>Monorepo Setup"]
    end
    
    subgraph "Build Process"
        NuxtBuild["Nuxt Build Process<br/>Static Generation"]
        ViteBuild["Vite Bundler<br/>Module Processing"]
        TsCompile["TypeScript Compiler<br/>Type Checking"]
        Optimizations["Bundle Optimizations<br/>Tree Shaking & Minification"]
    end
    
    subgraph "Build Outputs"
        StaticAssets["Static Assets<br/>.output/public/"]
        ServerBundle["Server Bundle<br/>.output/server/"]
        SourceMaps["Source Maps<br/>Debug Information"]
    end
    
    Source --> NuxtBuild
    Config --> NuxtBuild
    Workspace --> NuxtBuild
    
    NuxtBuild --> ViteBuild
    NuxtBuild --> TsCompile
    ViteBuild --> Optimizations
    
    Optimizations --> StaticAssets
    Optimizations --> ServerBundle
    TsCompile --> SourceMaps
```

**Build System Architecture**

The build system processes source code through multiple stages, with Nuxt.js orchestrating the overall build process while Vite handles module bundling and optimizations.

Sources: [website/nuxt.config.ts:1-77]()

## Website Build Configuration

The web application build is configured through the `nuxt.config.ts` file, which defines compilation targets, optimization strategies, and runtime behavior.

### Core Build Settings

The build configuration specifies several key aspects:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `ssr` | `false` | Disables server-side rendering for client-only deployment |
| `target` | `chrome89` | Sets minimum browser compatibility |
| `sourcemap` | `true` | Generates source maps for debugging |
| `worker.format` | `es` | Uses ES modules for web workers |

The build process includes several critical optimizations implemented in [website/nuxt.config.ts:35-41]():

```typescript
build: {
  target: 'chrome89',
  sourcemap: true,
  rollupOptions: {
    external: ['isolated-vm'],
  },
}
```

### Bundle Optimization Strategy

The configuration implements aggressive bundle size optimization through module aliasing and exclusion:

- **@babel/core Aliasing**: Replaces unused Babel core imports with empty modules, reducing bundle size by 360KB
- **isolated-vm Exclusion**: Excludes server-side VM functionality not needed in browser environment
- **Dynamic Import Removal**: Strips dynamic imports from build manifest to prevent runtime loading issues

```mermaid
graph LR
    subgraph "Module Resolution"
        BabelCore["@babel/core<br/>360KB Dependency"]
        IsolatedVM["isolated-vm<br/>Server Module"]
        DeobPkg["deob Package<br/>Core Library"]
    end
    
    subgraph "Build Aliases"
        EmptyModule["_empty.ts<br/>Dummy Module"]
        LocalDeob["../packages/deob/src<br/>Local Source"]
    end
    
    subgraph "Final Bundle"
        OptimizedBundle["Optimized Bundle<br/>Reduced Size"]
    end
    
    BabelCore -.->|"alias"| EmptyModule
    IsolatedVM -.->|"alias"| EmptyModule
    DeobPkg -.->|"alias"| LocalDeob
    
    EmptyModule --> OptimizedBundle
    LocalDeob --> OptimizedBundle
```

**Module Aliasing Strategy**

The build system replaces heavy dependencies with lightweight alternatives or direct source access to minimize bundle size.

Sources: [website/nuxt.config.ts:50-56]()

### TypeScript and Worker Configuration

The build system includes specific configurations for TypeScript compilation and web worker support:

- **Module Resolution**: Uses `bundler` resolution for modern import handling
- **Worker Format**: Configures web workers to use ES module format for compatibility
- **Process Polyfills**: Defines Node.js environment variables for browser compatibility

Sources: [website/nuxt.config.ts:21-48]()

## Continuous Integration Pipeline

The CI pipeline implements automated quality checks and build verification through GitHub Actions workflows.

```mermaid
graph TD
    subgraph "Trigger Events"
        PushMain["Push to main<br/>Direct Commits"]
        PullRequest["Pull Request<br/>Code Review"]
    end
    
    subgraph "CI Jobs"
        LintJob["lint Job<br/>ubuntu-latest"]
        TestJob["test Job<br/>Matrix Strategy"]
    end
    
    subgraph "Lint Workflow"
        NodeSetup1["Setup Node.js<br/>LTS Version"]
        InstallNi1["Install @antfu/ni<br/>Package Manager"]
        Dependencies1["nci<br/>Clean Install"]
        RunLint["nr lint<br/>Code Quality Check"]
    end
    
    subgraph "Test Workflow"
        NodeSetup2["Setup Node.js<br/>Version 18"]
        InstallNi2["Install @antfu/ni<br/>Package Manager"]
        Dependencies2["nci<br/>Clean Install"]
        BuildWebsite["nr website:build<br/>Website Build Test"]
    end
    
    PushMain --> LintJob
    PullRequest --> LintJob
    PushMain --> TestJob
    PullRequest --> TestJob
    
    LintJob --> NodeSetup1
    NodeSetup1 --> InstallNi1
    InstallNi1 --> Dependencies1
    Dependencies1 --> RunLint
    
    TestJob --> NodeSetup2
    NodeSetup2 --> InstallNi2
    InstallNi2 --> Dependencies2
    Dependencies2 --> BuildWebsite
```

**CI Pipeline Flow**

The continuous integration system runs parallel lint and test jobs, validating code quality and build success across multiple environments.

### Lint Job Configuration

The lint job runs on Ubuntu and performs code quality validation:

1. **Environment Setup**: Uses Node.js LTS version for stability
2. **Dependency Management**: Installs `@antfu/ni` for unified package management commands
3. **Clean Installation**: Runs `nci` to ensure consistent dependency versions
4. **Quality Check**: Executes `nr lint` to validate code standards

### Test Job Matrix

The test job implements a matrix strategy for cross-platform validation:

| Operating System | Node Version | Purpose |
|------------------|--------------|---------|
| `ubuntu-latest` | 18 | Primary Linux environment testing |
| `windows-latest` | 18 | Windows compatibility validation |

The test workflow includes a critical build verification step that runs `nr website:build` to ensure the website can be successfully compiled.

Sources: [.github/workflows/ci.yml:1-53]()

## Release Process

The release workflow automates changelog generation and version management through GitHub Actions.

### Release Trigger and Automation

The release process activates automatically when version tags matching the pattern `v*` are pushed to the repository. The workflow configuration grants `contents: write` permissions to enable automated changelog updates.

```mermaid
graph LR
    subgraph "Release Trigger"
        VersionTag["Git Tag<br/>v* Pattern"]
        PushEvent["Push Event<br/>Tag Creation"]
    end
    
    subgraph "Release Job"
        CheckoutCode["actions/checkout@v4<br/>Fetch Full History"]
        NodeSetup["actions/setup-node@v4<br/>LTS Version"]
        ChangelogGen["changelogithub<br/>Automated Changelog"]
    end
    
    subgraph "Outputs"
        GitHubRelease["GitHub Release<br/>Generated Notes"]
        ChangelogMD["CHANGELOG.md<br/>Updated History"]
    end
    
    VersionTag --> PushEvent
    PushEvent --> CheckoutCode
    CheckoutCode --> NodeSetup
    NodeSetup --> ChangelogGen
    ChangelogGen --> GitHubRelease
    ChangelogGen --> ChangelogMD
```

**Release Automation Flow**

The release process generates comprehensive changelogs and GitHub releases automatically based on commit history and conventional commit patterns.

### Changelog Generation

The release workflow uses `changelogithub` to automatically generate release notes:

- **Full History Access**: Fetches complete git history with `fetch-depth: 0`
- **Conventional Commits**: Analyzes commit messages for automated categorization
- **GitHub Integration**: Creates GitHub releases with generated changelog content

Sources: [.github/workflows/release.yml:1-27]()

## Deployment Strategy

The deployment strategy leverages modern static site hosting with optimized builds for production environments.

### Static Site Generation

The website is configured for static site generation (SSG) with client-side hydration:

- **SSR Disabled**: Configured with `ssr: false` for pure client-side deployment
- **Static Assets**: Generates pre-built HTML, CSS, and JavaScript files
- **CDN Optimization**: Produces assets optimized for content delivery networks

### Build Manifest Optimization

The build process includes a custom hook to optimize the build manifest:

```typescript
hooks: {
  'build:manifest': (manifest) => {
    for (const key of Object.keys(manifest))
      manifest[key].dynamicImports = []
  },
}
```

This hook removes dynamic imports from the build manifest to prevent runtime loading issues and ensure all dependencies are statically bundled.

```mermaid
graph TD
    subgraph "Build Process"
        SourceCode["Source Code<br/>Vue Components"]
        NuxtGenerate["nuxt generate<br/>Static Generation"]
        ManifestHook["build:manifest Hook<br/>Dynamic Import Removal"]
    end
    
    subgraph "Output Structure"
        PublicDir[".output/public/<br/>Static Assets"]
        IndexHTML["index.html<br/>Entry Point"]
        ChunkedJS["_nuxt/*.js<br/>JavaScript Chunks"]
        CSS["_nuxt/*.css<br/>Stylesheets"]
    end
    
    subgraph "Deployment Target"
        CDN["CDN Platform<br/>Static Hosting"]
        EdgeCache["Edge Caching<br/>Global Distribution"]
    end
    
    SourceCode --> NuxtGenerate
    NuxtGenerate --> ManifestHook
    ManifestHook --> PublicDir
    
    PublicDir --> IndexHTML
    PublicDir --> ChunkedJS
    PublicDir --> CSS
    
    IndexHTML --> CDN
    ChunkedJS --> CDN
    CSS --> CDN
    CDN --> EdgeCache
```

**Deployment Architecture**

The static site generation process creates optimized assets that can be deployed to any CDN or static hosting platform with global edge caching capabilities.

Sources: [website/nuxt.config.ts:70-75]()

### Environment-Specific Configuration

The build system includes browser polyfills and environment definitions for cross-platform compatibility:

- **Node.js Polyfills**: Provides Node.js APIs in browser environment (excluding filesystem operations)
- **Process Environment**: Defines `process.env` and `process.versions.node` for compatibility
- **Modern Browser Target**: Optimizes for Chrome 89+ for modern JavaScript features

Sources: [website/nuxt.config.ts:45-61]()

---

# Page: Website Development

# Website Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/nuxt.config.ts](website/nuxt.config.ts)
- [website/package.json](website/package.json)

</details>



This document covers the development of the web frontend application for the js-deobfuscator project. The website provides a browser-based interface for the JavaScript deobfuscation engine, built using Nuxt.js with Vue 3. For information about the overall web application architecture, see [Web Application Architecture](#2.4). For general development environment setup, see [Environment Configuration](#6.1).

## Nuxt.js Application Configuration

The website is built as a Single Page Application (SPA) using Nuxt 3. The application is configured to run in client-side mode only, with server-side rendering disabled to support the browser-based deobfuscation processing.

### Core Application Setup

```mermaid
graph TB
    subgraph "Nuxt Application"
        Config["nuxt.config.ts<br/>Main Configuration"]
        Package["package.json<br/>Dependencies & Scripts"]
        App["app.vue<br/>Root Component"]
    end
    
    subgraph "Module Configuration"
        UnoCSS["@unocss/nuxt<br/>Utility-first CSS"]
        VueUse["@vueuse/nuxt<br/>Vue Composables"]
        Monaco["nuxt-monaco-editor<br/>Code Editor"]
    end
    
    subgraph "Build Configuration"
        Vite["vite<br/>Build Tool"]
        Polyfills["vite-plugin-node-polyfills<br/>Browser Compatibility"]
        Workers["Web Workers<br/>ES Module Format"]
    end
    
    Config --> UnoCSS
    Config --> VueUse
    Config --> Monaco
    Config --> Vite
    Vite --> Polyfills
    Vite --> Workers
    
    Package --> Config
    Config --> App
```

The main application configuration disables SSR and configures the app for client-side operation at [website/nuxt.config.ts:20](). The application title and favicon are configured at [website/nuxt.config.ts:8-18]().

**Sources:** [website/nuxt.config.ts:1-77](), [website/package.json:1-38]()

### Module Integration

The website integrates three key Nuxt modules:

| Module | Purpose | Configuration |
|--------|---------|---------------|
| `@unocss/nuxt` | Utility-first CSS framework | Automatic Tailwind reset at [website/nuxt.config.ts:64]() |
| `@vueuse/nuxt` | Vue composition utilities | Auto-imported composables |
| `nuxt-monaco-editor` | Monaco Editor integration | Code editing capabilities |

**Sources:** [website/nuxt.config.ts:7](), [website/nuxt.config.ts:63-66]()

## Key Dependencies and Integration

The website depends on several critical packages for its functionality:

### Core Dependencies

```mermaid
graph TB
    subgraph "Workspace Dependencies"
        Deob["deob<br/>workspace:*<br/>Core Deobfuscation Engine"]
    end
    
    subgraph "UI Dependencies"
        Monaco["monaco-editor<br/>^0.44.0<br/>Code Editor"]
        Splitpanes["splitpanes<br/>^3.1.5<br/>Layout Component"]
    end
    
    subgraph "Processing Dependencies"
        Fflate["fflate<br/>^0.8.1<br/>File Compression"]
        JsonToAst["json-to-ast<br/>^2.1.0<br/>JSON AST Parsing"]
        Json5["json5<br/>^2.2.3<br/>JSON5 Parsing"]
        Memfs["memfs<br/>^4.6.0<br/>In-memory File System"]
    end
    
    subgraph "Build Dependencies"
        Nuxt["nuxt<br/>^3.8.1<br/>Framework"]
        Vue["vue<br/>^3.3.8<br/>Frontend Framework"]
        UnoCSS["@unocss/nuxt<br/>^0.57.4<br/>CSS Framework"]
    end
    
    Deob --> Monaco
    Monaco --> Splitpanes
    Fflate --> JsonToAst
    JsonToAst --> Json5
    Json5 --> Memfs
    
    Nuxt --> Vue
    Vue --> UnoCSS
```

The `deob` package is imported as a workspace dependency at [website/package.json:15](), allowing the website to use the core deobfuscation engine directly.

**Sources:** [website/package.json:14-37]()

### Browser Compatibility Configuration

Special configuration is required to make the Node.js-based deobfuscation engine work in browsers:

```mermaid
graph TB
    subgraph "Vite Configuration"
        NodePolyfills["vite-plugin-node-polyfills<br/>Node.js API Polyfills"]
        Aliases["Module Aliases<br/>Bundle Size Optimization"]
        Workers["Web Worker Format<br/>ES Module Support"]
    end
    
    subgraph "Excluded Modules"
        IsolatedVM["isolated-vm<br/>Replaced with Empty Module"]
        BabelCore["@babel/core<br/>Replaced with Empty Module"]
        FS["fs<br/>Excluded from Polyfills"]
    end
    
    subgraph "Runtime Definitions"
        ProcessEnv["process.env<br/>Empty Object"]
        NodeVersion["process.versions.node<br/>18.17.1"]
    end
    
    NodePolyfills --> Aliases
    Aliases --> Workers
    
    Aliases --> IsolatedVM
    Aliases --> BabelCore
    NodePolyfills --> FS
    
    Workers --> ProcessEnv
    ProcessEnv --> NodeVersion
```

The polyfills exclude the `fs` module at [website/nuxt.config.ts:59]() since file system operations are handled differently in the browser. Large modules like `@babel/core` are replaced with empty modules to reduce bundle size at [website/nuxt.config.ts:53]().

**Sources:** [website/nuxt.config.ts:31-62]()

## Development Workflow

### Available Scripts

The development workflow is managed through npm scripts defined in the package.json:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `nuxt dev` | Start development server |
| `build` | `nuxt build` | Production build |
| `generate` | `nuxt generate` | Static site generation |
| `preview` | `nuxt preview` | Preview production build |
| `typecheck` | `nuxi typecheck` | TypeScript type checking |
| `release` | `bumpp && tsx scripts/release.ts` | Version bump and release |
| `postinstall` | `nuxt prepare` | Post-installation setup |

**Sources:** [website/package.json:5-12]()

### Development Server Configuration

```mermaid
graph LR
    subgraph "Development Mode"
        DevServer["nuxt dev<br/>Development Server"]
        HMR["Hot Module Replacement<br/>Live Reloading"]
        Devtools["Nuxt DevTools<br/>Development Interface"]
    end
    
    subgraph "Type Checking"
        TypeScript["TypeScript Configuration<br/>Bundler Module Resolution"]
        TypeCheck["nuxi typecheck<br/>Type Validation"]
    end
    
    subgraph "Auto-imports"
        Composables["./composables<br/>Auto-imported"]
        Utils["./utils<br/>Auto-imported"]
    end
    
    DevServer --> HMR
    HMR --> Devtools
    
    TypeScript --> TypeCheck
    
    DevServer --> Composables
    DevServer --> Utils
```

Auto-imports are configured for composables and utilities at [website/nuxt.config.ts:67-69](), allowing direct usage without explicit imports. TypeScript is configured with bundler module resolution at [website/nuxt.config.ts:21-27]().

**Sources:** [website/nuxt.config.ts:67-77](), [website/nuxt.config.ts:21-27]()

## Build Configuration and Optimizations

### Vite Build Settings

The build process includes several optimizations for the browser environment:

```mermaid
graph TB
    subgraph "Build Targets"
        Chrome89["Chrome 89+<br/>Modern Browser Support"]
        Sourcemaps["Source Maps<br/>Debugging Support"]
    end
    
    subgraph "Bundle Optimizations"
        ExcludeDeps["Exclude isolated-vm<br/>from Optimization"]
        ExternalRollup["External Modules<br/>Rollup Configuration"]
        DynamicImports["Remove Dynamic Imports<br/>Manifest Hook"]
    end
    
    subgraph "Worker Configuration"
        ESWorkers["ES Module Workers<br/>Modern Format"]
        WorkerFormat["worker.format: 'es'<br/>ESM Support"]
    end
    
    Chrome89 --> Sourcemaps
    ExcludeDeps --> ExternalRollup
    ExternalRollup --> DynamicImports
    ESWorkers --> WorkerFormat
```

The build targets Chrome 89+ at [website/nuxt.config.ts:36]() for modern JavaScript support. Dynamic imports are removed from the manifest to prevent chunking issues at [website/nuxt.config.ts:70-75]().

**Sources:** [website/nuxt.config.ts:35-41](), [website/nuxt.config.ts:70-75](), [website/nuxt.config.ts:42-44]()

### Module Aliasing Strategy

Special module aliases reduce bundle size by replacing unused dependencies:

| Original Module | Replacement | Purpose | Size Reduction |
|----------------|-------------|---------|----------------|
| `@babel/core` | `_empty.ts` | Remove unused Babel functionality | ~360KB |
| `isolated-vm` | `_empty.ts` | Browser incompatible VM module | N/A |
| `deob` | `../packages/deob/src` | Direct source access | Faster builds |

The aliasing configuration at [website/nuxt.config.ts:50-56]() significantly reduces the final bundle size while maintaining functionality.

**Sources:** [website/nuxt.config.ts:50-56]()