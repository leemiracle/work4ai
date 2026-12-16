<!-- source: DeepWiki mcp.deepwiki.com · repo kuizuo/js-deobfuscator · page 1 Overview · fetched 2026-11-16 -->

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

