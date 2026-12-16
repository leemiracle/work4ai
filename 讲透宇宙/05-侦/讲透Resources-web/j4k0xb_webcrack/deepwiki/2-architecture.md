<!-- source: DeepWiki mcp.deepwiki.com · repo j4k0xb/webcrack · page 2 Architecture · fetched 2026-11-16 -->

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

