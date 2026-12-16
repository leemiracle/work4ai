<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/restringer.js](src/restringer.js)

</details>



This document provides an in-depth examination of REstringer's core architecture, focusing on the main deobfuscation engine, module system, and processing pipeline. It covers the primary `REstringer` class, the modular deobfuscation system, and how external dependencies integrate to provide JavaScript deobfuscation capabilities.

For information about specific deobfuscation modules, see [Module System](#4). For details about command-line and programmatic usage, see [Installation and Usage](#2).

## System Overview

REstringer's architecture centers around the `REstringer` class, which orchestrates the entire deobfuscation process. The system employs a modular approach with safe and unsafe deobfuscation methods, type-specific processors, and external libraries for AST manipulation and sandboxed execution.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Interface<br/>bin/deobfuscate.js"]
        API["Programmatic API<br/>index.js"]
    end
    
    subgraph "Core Engine"
        RESTRINGER["REstringer Class<br/>src/restringer.js"]
        CONFIG["config.defaultMaxIterations"]
        LOGGER["flastLogger"]
    end
    
    subgraph "External Dependencies"
        FLAST["flast.applyIteratively"]
        ISOLATED["isolated-vm"]
        OBFDET["obfuscation-detector<br/>detectObfuscation"]
    end
    
    subgraph "Module System"
        SAFE["safe modules<br/>29 methods"]
        UNSAFE["unsafe modules<br/>10 methods"] 
        PROCESSORS["processors<br/>type-specific"]
        UTILS["utils.normalizeScript"]
    end
    
    CLI --> RESTRINGER
    API --> RESTRINGER
    
    RESTRINGER --> CONFIG
    RESTRINGER --> LOGGER
    RESTRINGER --> FLAST
    RESTRINGER --> OBFDET
    RESTRINGER --> SAFE
    RESTRINGER --> UNSAFE
    RESTRINGER --> PROCESSORS
    RESTRINGER --> UTILS
    
    UNSAFE --> ISOLATED
    PROCESSORS --> FLAST
```

Sources: [src/restringer.js:1-149](), [package.json:11-14]()

## REstringer Class Architecture

The `REstringer` class serves as the main orchestrator, containing the deobfuscation workflow and method collections. It maintains state about the current script, obfuscation type, and processing configuration.

### Class Structure and Properties

| Property | Type | Purpose |
|----------|------|---------|
| `script` | string | Current JavaScript code being processed |
| `normalize` | boolean | Whether to run normalization after deobfuscation |
| `modified` | boolean | Tracks if script has been changed |
| `obfuscationName` | string | Detected obfuscation type name |
| `maxIterations` | number | Maximum iterations for deobfuscation loops |
| `safeMethods` | Array | Deobfuscation methods that don't use eval |
| `unsafeMethods` | Array | Deobfuscation methods that use eval |
| `_preprocessors` | Array | Type-specific preprocessing functions |
| `_postprocessors` | Array | Type-specific postprocessing functions |

```mermaid
graph LR
    subgraph "REstringer Instance"
        PROPS["Properties<br/>script, normalize, modified<br/>obfuscationName, maxIterations"]
        SAFE_METHODS["safeMethods[]<br/>rearrangeSequences<br/>unwrapSimpleOperations<br/>resolveProxyCalls<br/>..."]
        UNSAFE_METHODS["unsafeMethods[]<br/>resolveMinimalAlphabet<br/>resolveBuiltinCalls<br/>resolveLocalCalls<br/>..."]
        PROCESSORS_PROPS["_preprocessors[]<br/>_postprocessors[]"]
    end
    
    subgraph "Core Methods"
        DEOBFUSCATE["deobfuscate(clean)"]
        DETERMINE_TYPE["determineObfuscationType()"]
        LOOP_METHODS["_loopSafeAndUnsafeDeobfuscationMethods()"]
        RUN_PROCESSORS["_runProcessors(processors)"]
    end
    
    PROPS --> DEOBFUSCATE
    SAFE_METHODS --> LOOP_METHODS
    UNSAFE_METHODS --> LOOP_METHODS
    PROCESSORS_PROPS --> RUN_PROCESSORS
    
    DEOBFUSCATE --> DETERMINE_TYPE
    DEOBFUSCATE --> RUN_PROCESSORS  
    DEOBFUSCATE --> LOOP_METHODS
```

Sources: [src/restringer.js:21-83](), [src/restringer.js:40-82]()

## Deobfuscation Pipeline

The deobfuscation process follows a structured pipeline that determines obfuscation type, applies type-specific processors, runs iterative deobfuscation methods, and performs optional normalization.

### Pipeline Workflow

```mermaid
flowchart TD
    START["REstringer.deobfuscate(clean)"]
    
    DETECT["determineObfuscationType()<br/>detectObfuscation(script)"]
    
    PREPROC["_runProcessors(_preprocessors)<br/>applyIteratively(script, processor, 1)"]
    
    MAIN_LOOP["_loopSafeAndUnsafeDeobfuscationMethods()"]
    
    subgraph "Main Deobfuscation Loop"
        APPLY["applyIteratively(script,<br/>safeMethods + unsafeMethods,<br/>maxIterations)"]
        CHECK_MODIFIED{"script !== oldScript?"}
        UPDATE["this.script = script<br/>this.modified = true"]
    end
    
    POSTPROC["_runProcessors(_postprocessors)"]
    
    NORMALIZE{"normalize &&<br/>modified?"}
    NORM_SCRIPT["normalizeScript(script)"]
    
    CLEAN_CHECK{"clean param?"}
    REMOVE_DEAD["applyIteratively(script,<br/>[removeDeadNodes],<br/>maxIterations)"]
    
    RETURN["return this.modified"]
    
    START --> DETECT
    DETECT --> PREPROC
    PREPROC --> MAIN_LOOP
    MAIN_LOOP --> APPLY
    APPLY --> CHECK_MODIFIED
    CHECK_MODIFIED -->|Yes| UPDATE
    CHECK_MODIFIED -->|No| POSTPROC
    UPDATE --> APPLY
    POSTPROC --> NORMALIZE
    NORMALIZE -->|Yes| NORM_SCRIPT
    NORMALIZE -->|No| CLEAN_CHECK
    NORM_SCRIPT --> CLEAN_CHECK
    CLEAN_CHECK -->|Yes| REMOVE_DEAD
    CLEAN_CHECK -->|No| RETURN
    REMOVE_DEAD --> RETURN
```

Sources: [src/restringer.js:128-136](), [src/restringer.js:106-118](), [src/restringer.js:88-98]()

## Module System Integration

REstringer employs a two-tier module system that separates safe deobfuscation methods (no eval) from unsafe methods (using eval with sandboxing). The modules are dynamically imported and organized into method arrays.

### Safe vs Unsafe Module Architecture

```mermaid
graph TB
    subgraph "Module Import System"
        SAFE_IMPORT["import { safe as safeMod }"]
        UNSAFE_IMPORT["import { unsafe as unsafeMod }"]
        MODULE_PROCESSING["for (const funcName in mod)<br/>safe[funcName] = mod[funcName].default || mod[funcName]"]
    end
    
    subgraph "Safe Methods (No Eval)"
        SAFE_FUNCS["safe.rearrangeSequences<br/>safe.unwrapSimpleOperations<br/>safe.resolveProxyCalls<br/>safe.resolveMemberExpressions...<br/>safe.unwrapIIFEs<br/>safe.simplifyIfStatements"]
    end
    
    subgraph "Unsafe Methods (With Eval)"
        UNSAFE_FUNCS["unsafe.resolveMinimalAlphabet<br/>unsafe.resolveBuiltinCalls<br/>unsafe.resolveLocalCalls<br/>unsafe.resolveEvalCallsOnNonLiterals<br/>unsafe.resolveDefiniteBinaryExpressions"]
    end
    
    subgraph "Execution Context"
        FLAST_ITER["flast.applyIteratively"]
        ISOLATED_VM["isolated-vm sandbox"]
    end
    
    SAFE_IMPORT --> MODULE_PROCESSING
    UNSAFE_IMPORT --> MODULE_PROCESSING
    MODULE_PROCESSING --> SAFE_FUNCS
    MODULE_PROCESSING --> UNSAFE_FUNCS
    
    SAFE_FUNCS --> FLAST_ITER
    UNSAFE_FUNCS --> FLAST_ITER
    UNSAFE_FUNCS --> ISOLATED_VM
```

Sources: [src/restringer.js:5](), [src/restringer.js:9-16](), [src/restringer.js:40-82]()

## External Dependencies Integration

REstringer integrates three key external libraries that provide essential functionality for AST manipulation, obfuscation detection, and safe code execution.

### Dependency Integration Points

| Dependency | Version | Primary Usage | Integration Point |
|------------|---------|---------------|-------------------|
| `flast` | 2.2.1 | AST manipulation and iterative application | `applyIteratively()` function |
| `isolated-vm` | ^5.0.3 | Safe evaluation of JavaScript code | Unsafe modules for eval operations |
| `obfuscation-detector` | ^2.0.5 | Automatic obfuscation type detection | `detectObfuscation()` function |

```mermaid
graph LR
    subgraph "REstringer Core"
        DETERMINE["determineObfuscationType()"]
        LOOP_METHODS["_loopSafeAndUnsafeDeobfuscationMethods()"]
        NORM["normalizeScript()"]
    end
    
    subgraph "External Libraries"
        OBFDET_FUNC["obfuscation-detector<br/>detectObfuscation(script, false)"]
        FLAST_ITER["flast<br/>applyIteratively(script, methods, maxIter)"]
        FLAST_LOGGER["flast<br/>logger"]
        ISOLATED_VM["isolated-vm<br/>VM isolation for eval"]
        UTILS_NORM["utils<br/>normalizeScript(script)"]
    end
    
    DETERMINE --> OBFDET_FUNC
    LOOP_METHODS --> FLAST_ITER
    LOOP_METHODS --> ISOLATED_VM
    NORM --> UTILS_NORM
    
    FLAST_LOGGER --> DETERMINE
```

Sources: [src/restringer.js:2](), [src/restringer.js:4](), [src/restringer.js:89](), [src/restringer.js:110](), [package.json:11-14]()

## Configuration and State Management

The `REstringer` class maintains configuration state and processing parameters that control the deobfuscation behavior and iteration limits.

### Configuration Properties

```mermaid
graph TB
    subgraph "Configuration State"
        MAX_ITER["maxIterations<br/>config.defaultMaxIterations"]
        DETECT_TYPE["detectObfuscationType: boolean"]
        NORMALIZE_FLAG["normalize: boolean"]
        LOG_LEVEL["logger.setLogLevelLog()"]
    end
    
    subgraph "Processing State"
        SCRIPT_STATE["script: string"]
        MODIFIED_STATE["modified: boolean"]
        OBFUSC_NAME["obfuscationName: string"]
        PROCESSORS_STATE["_preprocessors: Array<br/>_postprocessors: Array"]
    end
    
    subgraph "Method Collections"
        SAFE_COLLECTION["safeMethods: Array<Function>"]
        UNSAFE_COLLECTION["unsafeMethods: Array<Function>"]
    end
    
    MAX_ITER --> SAFE_COLLECTION
    MAX_ITER --> UNSAFE_COLLECTION
    DETECT_TYPE --> OBFUSC_NAME
    OBFUSC_NAME --> PROCESSORS_STATE
    SCRIPT_STATE --> MODIFIED_STATE
```

Sources: [src/restringer.js:29-38](), [src/restringer.js:40-82]()

---

