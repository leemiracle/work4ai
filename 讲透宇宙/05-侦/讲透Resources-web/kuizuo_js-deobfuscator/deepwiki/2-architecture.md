<!-- source: DeepWiki mcp.deepwiki.com · repo kuizuo/js-deobfuscator · page 2 Architecture · fetched 2026-11-16 -->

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

