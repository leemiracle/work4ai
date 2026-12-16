<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [bin/asc.js](bin/asc.js)
- [media/architecture.png](media/architecture.png)
- [media/architecture.svg](media/architecture.svg)
- [media/architecture.xml](media/architecture.xml)
- [src/README.md](src/README.md)
- [src/index.ts](src/index.ts)
- [std/README.md](std/README.md)

</details>



AssemblyScript is a TypeScript-like language that compiles to WebAssembly. This document provides a high-level overview of the AssemblyScript repository architecture and its key components, serving as an entry point to understand the codebase.

For detailed information about specific components, refer to their respective wiki pages:
- For compiler architecture details, see [Compiler Architecture](#2)
- For standard library information, see [Standard Library](#3) 
- For CLI usage, see [Command Line Interface (CLI)](#4)
- For JavaScript integration, see [JavaScript Integration](#5)
- For memory management, see [Memory Management](#6)

## What is AssemblyScript?

AssemblyScript compiles a strict variant of TypeScript (essentially TypeScript with precise numeric types) to WebAssembly. It leverages the [Binaryen](https://github.com/WebAssembly/binaryen) compiler infrastructure to generate optimized WebAssembly modules while providing a familiar developer experience through TypeScript-like syntax [README.md:13-14]().

```mermaid
flowchart LR
    subgraph "Development Environment"
        TS["TypeScript-like\nSource Code"]
    end
    
    subgraph "AssemblyScript Compiler"
        ASC["asc CLI (bin/asc.js)"]
        Compiler["Compiler Pipeline (src/index.ts)"]
        Binaryen["Binaryen Backend"]
    end
    
    subgraph "Output"
        WASM["WebAssembly Module\n(.wasm)"]
        JS["JavaScript Bindings\n(.js)"]
        TSD["TypeScript Definitions\n(.d.ts)"]
    end
    
    TS --> ASC
    ASC --> Compiler
    Compiler --> Binaryen
    Binaryen --> WASM
    Compiler --> JS
    Compiler --> TSD
```

Sources: [README.md:13-14](), [src/index.ts:19-21](), [bin/asc.js:29-35]()

## Repository Architecture

The AssemblyScript codebase is organized into several major components that work together to compile TypeScript-like code to WebAssembly. The compiler is "portable," meaning it is written in AssemblyScript/TypeScript and can compile itself to WebAssembly [src/README.md:1-4]().

### Core Compiler Pipeline
The compiler pipeline transitions from source text to WebAssembly through several internal stages.

```mermaid
graph TD
    subgraph "Frontend (JS/TS Space)"
        ASC_JS["bin/asc.js"]
        Main["main() in dist/asc.js"]
    end

    subgraph "Compiler Core (src/)"
        Parser["Parser (src/parser.ts)"]
        Program["Program (src/program.ts)"]
        Compiler["Compiler (src/compiler.ts)"]
        Module["Module (src/module.ts)"]
    end

    subgraph "External/Glue"
        Binaryen["Binaryen (C++ via Wasm/JS Glue)"]
    end

    ASC_JS -- "calls" --> Main
    Main -- "initializes" --> Parser
    Parser -- "populates" --> Program
    Program -- "processed by" --> Compiler
    Compiler -- "emits via" --> Module
    Module -- "interfaces with" --> Binaryen
```

Sources: [bin/asc.js:29-33](), [src/README.md:6-9](), [media/architecture.svg:1-10]()

## Standard Library and Runtime

AssemblyScript includes a comprehensive standard library and a modular runtime system. The standard library provides essential data structures (like `Array` and `String`) and utilities (like `Math`) [std/README.md:1-4]().

The runtime handles critical low-level tasks:
- **Memory Management:** Includes the `TLSF` (Two-Level Segregated Fit) allocator [README.md:51]().
- **Garbage Collection:** Implements strategies like `ITCMS` (Incremental Tri-Color Marking and Sweep) [README.md:51]().
- **Integration:** The standard library components are designed to be portable between `tsc` (TypeScript) and `asc` (AssemblyScript) [std/README.md:4]().

Sources: [std/README.md:1-7](), [README.md:51]()

## Bootstrapping the Compiler

A unique feature of the AssemblyScript repository is its ability to bootstrap. The compiler is written in AssemblyScript and can compile itself to WebAssembly [src/README.md:36-44]().

1.  **Stage 1:** The TypeScript source files are compiled to JavaScript using the standard TypeScript compiler (`tsc`).
2.  **Stage 2:** This JavaScript-based version of the AssemblyScript compiler is used to compile the compiler's own source code into a WebAssembly binary (`build/assemblyscript.release-bootstrap.js`) [src/README.md:41-44]().
3.  **Verification:** The resulting WebAssembly compiler is then used to compile itself again, and a `git diff` is performed to ensure the artifacts are identical, verifying compiler correctness [src/README.md:44]().

Sources: [src/README.md:22-44]()

## Development and Testing

The repository includes a robust testing infrastructure to ensure compiler stability and standard library correctness.

| Command | Description |
|---------|-------------|
| `npm run build` | Builds the compiler to JavaScript [src/README.md:27](). |
| `npm run bootstrap` | Compiles the compiler to WebAssembly using itself [src/README.md:41](). |
| `npm run test` | Runs the full test suite [CONTRIBUTING.md:48](). |
| `npm run check` | Runs linters and style checks [CONTRIBUTING.md:47](). |

### Testing Workflow
The compiler tests can be run using either the JavaScript version of the compiler or the WebAssembly-bootstrapped version to ensure parity [src/README.md:52-56]().

Sources: [src/README.md:22-56](), [CONTRIBUTING.md:45-51]()

## Summary

The AssemblyScript project provides a complete toolchain for WebAssembly development. It bridges the gap between high-level TypeScript syntax and the efficient execution of WebAssembly by combining a custom compiler pipeline, a dedicated standard library, and a sophisticated runtime. Its ability to bootstrap demonstrates the maturity of the language, allowing the compiler to run as a high-performance WebAssembly module itself.

---

