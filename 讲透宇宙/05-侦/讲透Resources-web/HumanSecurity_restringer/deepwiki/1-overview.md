<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of REstringer, a JavaScript deobfuscation tool designed to reverse obfuscated JavaScript code and reconstruct strings. REstringer employs both static analysis and dynamic evaluation techniques to simplify cumbersome logic while respecting scope limitations and maintaining code safety through sandboxing.

For detailed installation and usage instructions, see [Installation and Usage](#2). For information about the internal module system, see [Module System](#4). For specific obfuscation handling techniques, see [Processors](#5).

Sources: [package.json:1-55](), [README.md:1-220]()

## System Architecture

REstringer follows a modular architecture centered around the `REstringer` class, which orchestrates deobfuscation through iterative application of specialized modules.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["bin/deobfuscate.js"]
        API["index.js (REstringer class)"]
        CUSTOM["Custom Deobfuscators (applyIteratively)"]
    end
    
    subgraph "Core Engine"
        RESTRINGER["src/restringer.js (REstringer class)"]
        CONFIG["Configuration Management"]
    end
    
    subgraph "Deobfuscation Modules"
        SAFE["src/modules/safe/* (29 modules)"]
        UNSAFE["src/modules/unsafe/* (10 modules)"]
    end
    
    subgraph "Specialized Processors"
        PROCESSORS["src/processors/*"]
        AUGMENTED["src/processors/augmentedArray.js"]
        OBFIO["src/processors/obfuscatorIo.js"]
    end
    
    subgraph "External Dependencies"
        FLAST["flast (AST manipulation)"]
        ISOLATED["isolated-vm (safe execution)"]
        OBFDET["obfuscation-detector (pattern detection)"]
    end
    
    subgraph "Utilities"
        UTILS["src/utils/*"]
        SANDBOX["src/utils/sandbox.js"]
        EVALVM["src/utils/evalInVm.js"]
    end
    
    CLI --> RESTRINGER
    API --> RESTRINGER
    CUSTOM --> FLAST
    
    RESTRINGER --> CONFIG
    RESTRINGER --> SAFE
    RESTRINGER --> UNSAFE
    RESTRINGER --> PROCESSORS
    RESTRINGER --> FLAST
    RESTRINGER --> ISOLATED
    RESTRINGER --> OBFDET
    
    UNSAFE --> SANDBOX
    SANDBOX --> EVALVM
    EVALVM --> ISOLATED
    
    PROCESSORS --> UTILS
    SAFE --> UTILS
    UNSAFE --> UTILS
```

**Core Engine Integration**

The `REstringer` class in `src/restringer.js` serves as the central orchestrator, managing the deobfuscation workflow through iterative application of modules. It integrates with external libraries to provide both static AST transformations and dynamic code evaluation capabilities.

Sources: [package.json:21-24](), [README.md:84-94](), [README.md:102-119]()

## Deobfuscation Pipeline

REstringer processes obfuscated JavaScript through a multi-stage pipeline that combines detection, preprocessing, iterative deobfuscation, and post-processing.

### Processing Workflow

```mermaid
flowchart TD
    INPUT["Obfuscated JavaScript Input"] --> DETECT["obfuscation-detector Pattern Analysis"]
    
    DETECT --> PREPROC["Preprocessors (Type-specific preparation)"]
    PREPROC --> MAINLOOP["Main Deobfuscation Loop"]
    
    subgraph MAINLOOP["Iterative Deobfuscation Loop"]
        SAFE_ITER["Safe Module Pass (src/modules/safe/*)"]
        UNSAFE_ITER["Unsafe Module Pass (src/modules/unsafe/*)"]
        SAFE_ITER --> UNSAFE_ITER
        UNSAFE_ITER --> CHECK["Changes Detected?"]
        CHECK -->|"Yes"| SAFE_ITER
        CHECK -->|"No"| COMPLETE["Loop Complete"]
    end
    
    MAINLOOP --> POSTPROC["Postprocessors (Type-specific cleanup)"]
    POSTPROC --> NORMALIZE["Code Normalization"]
    NORMALIZE --> DEADNODES["Dead Node Removal (optional)"]
    DEADNODES --> OUTPUT["Deobfuscated JavaScript Output"]
    
    subgraph "Safe Module Examples"
        UNWRAP["unwrapSimpleOperations"]
        PROXY["resolveProxyCalls"]
        IIFE["unwrapIIFEs"]
    end
    
    subgraph "Unsafe Module Examples"
        BUILTIN["resolveBuiltinCalls"]
        LOCAL["resolveLocalCalls"]
        EVAL["resolveEvalCalls"]
    end
    
    SAFE_ITER -.-> UNWRAP
    SAFE_ITER -.-> PROXY
    SAFE_ITER -.-> IIFE
    
    UNSAFE_ITER -.-> BUILTIN
    UNSAFE_ITER -.-> LOCAL
    UNSAFE_ITER -.-> EVAL
```

**Pipeline Characteristics**

The pipeline employs an iterative approach where each pass through safe and unsafe modules may enable further transformations in subsequent iterations. This cascading effect allows complex obfuscation patterns to be gradually unwound through multiple passes.

Sources: [README.md:41-44](), [README.md:102-105]()

## Core Components

### Module Classification

REstringer organizes deobfuscation logic into two primary categories:

| Module Type | Location | Evaluation Method | Safety Level | Count |
|-------------|----------|-------------------|--------------|-------|
| Safe Modules | `src/modules/safe/` | Static AST analysis only | High | 29 modules |
| Unsafe Modules | `src/modules/unsafe/` | Dynamic evaluation with `isolated-vm` | Sandboxed | 10 modules |

**Safe Modules** perform transformations using only static AST analysis, ensuring no code execution occurs during deobfuscation. Examples include string concatenation resolution and function call simplification.

**Unsafe Modules** employ dynamic evaluation through `isolated-vm` to resolve complex expressions that require runtime evaluation. These modules operate within a sandboxed environment to prevent security risks.

Sources: [README.md:104-105]()

### Key Dependencies

REstringer integrates three critical external libraries:

- **`flast`** - Provides AST manipulation utilities and the `applyIteratively` function for module orchestration
- **`isolated-vm`** - Enables safe code execution in a sandboxed V8 context for unsafe modules  
- **`obfuscation-detector`** - Identifies specific obfuscation patterns to apply targeted deobfuscation strategies

Sources: [package.json:21-24](), [README.md:42-43]()

## Usage Interfaces

### Command Line Interface

The CLI tool is accessible via `bin/deobfuscate.js` and provides options for iteration limits, output control, and verbose logging. The `restringer` command supports both file input/output and stdout operations.

### Programmatic API

The main `REstringer` class exported from `index.js` allows integration into Node.js applications. The class exposes `deobfuscate()` method and configuration options for custom deobfuscation workflows.

### Custom Deobfuscators

Advanced users can create targeted deobfuscators using `flast`'s `applyIteratively` function with selected modules from REstringer's module collections (`safe` and `unsafe` exports).

Sources: [package.json:7-8](), [README.md:84-94](), [README.md:107-119](), [README.md:136-158]()

## Architecture Benefits

The modular design enables:

- **Incremental Processing** - Complex obfuscation patterns are resolved through multiple iteration passes
- **Safety Isolation** - Risky evaluations are contained within `isolated-vm` sandboxes
- **Extensibility** - New modules can be added without modifying core logic
- **Customization** - Users can select specific modules for targeted deobfuscation scenarios
- **Performance** - Safe modules avoid evaluation overhead when possible

Sources: [README.md:98-105]()

---

