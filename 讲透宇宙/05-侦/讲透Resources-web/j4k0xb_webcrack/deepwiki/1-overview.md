<!-- source: DeepWiki mcp.deepwiki.com · repo j4k0xb/webcrack · page 1 Overview · fetched 2026-11-16 -->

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

