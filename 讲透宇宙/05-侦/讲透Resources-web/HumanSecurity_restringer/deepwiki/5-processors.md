<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 5 Processors · fetched 2026-11-16 -->

# Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/rearrangeSwitches.js](src/modules/safe/rearrangeSwitches.js)
- [src/modules/safe/resolveMemberExpressionsWithDirectAssignment.js](src/modules/safe/resolveMemberExpressionsWithDirectAssignment.js)
- [src/modules/safe/resolveProxyReferences.js](src/modules/safe/resolveProxyReferences.js)
- [src/modules/unsafe/resolveAugmentedFunctionWrappedArrayReplacements.js](src/modules/unsafe/resolveAugmentedFunctionWrappedArrayReplacements.js)
- [src/modules/utils/createOrderedSrc.js](src/modules/utils/createOrderedSrc.js)
- [src/processors/augmentedArray.js](src/processors/augmentedArray.js)

</details>



## Purpose and Scope

Processors are obfuscation-type-specific components that orchestrate multiple modules to handle particular obfuscation techniques. Unlike individual modules (covered in [Module System](#4)) which perform atomic transformations, processors coordinate sequences of related operations to completely resolve specific obfuscation patterns. For detailed information about individual module implementations, see [Module System](#4). For a deep dive into the augmented array processor specifically, see [Augmented Array Processing](#5.1).

## Architecture Overview

Processors serve as high-level orchestrators that combine multiple deobfuscation modules into cohesive workflows targeting specific obfuscation techniques. Each processor exports `preprocessors` and `postprocessors` arrays that integrate into REstringer's main deobfuscation pipeline.

```mermaid
graph TD
    subgraph "REstringer Pipeline"
        DETECT["Obfuscation Detection"]
        PREPROC["Preprocessor Phase"]
        MAIN["Main Module Loop"]
        POSTPROC["Postprocessor Phase"]
    end
    
    subgraph "Processor Types"
        AUGARRAY["augmentedArray"]
        CAESAR["caesarp"]
        OBFIO["obfuscatorIo"]
        FUNCARR["functionToArray"]
    end
    
    subgraph "Processor Structure"
        PREP_ARR["preprocessors[]"]
        POST_ARR["postprocessors[]"]
    end
    
    DETECT --> PREPROC
    PREPROC --> MAIN
    MAIN --> POSTPROC
    
    AUGARRAY --> PREP_ARR
    CAESAR --> PREP_ARR
    OBFIO --> PREP_ARR
    FUNCARR --> PREP_ARR
    
    AUGARRAY --> POST_ARR
    CAESAR --> POST_ARR
    OBFIO --> POST_ARR
    FUNCARR --> POST_ARR
    
    PREP_ARR --> PREPROC
    POST_ARR --> POSTPROC
```

Sources: [src/processors/augmentedArray.js:68-69]()

## Processor Structure

Each processor follows a standardized export pattern with two main components:

| Component | Purpose | Execution Phase |
|-----------|---------|-----------------|
| `preprocessors` | Handle initial setup and pattern-specific preparation | Before main module loop |
| `postprocessors` | Perform cleanup and finalization | After main module loop |

The processors export these as arrays, allowing multiple functions to be executed in sequence:

```mermaid
graph LR
    subgraph "Processor Export Pattern"
        PREP_EXPORT["export const preprocessors = [func1, func2]"]
        POST_EXPORT["export const postprocessors = []"]
    end
    
    subgraph "Integration Points"
        PIPELINE_PREP["Pipeline Preprocessor Phase"]
        PIPELINE_POST["Pipeline Postprocessor Phase"]
    end
    
    PREP_EXPORT --> PIPELINE_PREP
    POST_EXPORT --> PIPELINE_POST
```

Sources: [src/processors/augmentedArray.js:68-69]()

## Types of Processors

Based on the codebase structure, processors handle distinct obfuscation categories:

### Array-Based Obfuscation Processors

Handle obfuscated arrays and related patterns:

- **Augmented Array Processor**: Resolves shuffled arrays with IIFE re-ordering functions
- **Function Array Processors**: Handle function-to-array transformation patterns

### Control Flow Processors

Manage obfuscated control flow patterns:

- **Switch Statement Processors**: Rearrange obfuscated switch statements into linear flow
- **Proxy Reference Processors**: Resolve indirection through proxy variables

### Cipher-Based Processors

Target specific encoding/encryption schemes:

- **Caesar Cipher Processor**: Handles Caesar cipher obfuscation
- **Obfuscator.io Processor**: Specifically targets patterns from obfuscator.io tool

```mermaid
graph TB
    subgraph "Processor Categories"
        ARRAY_CAT["Array-Based"]
        CONTROL_CAT["Control Flow"]
        CIPHER_CAT["Cipher-Based"]
    end
    
    subgraph "Array Processors"
        AUG_ARRAY["augmentedArray"]
        FUNC_ARRAY["functionToArray"]
    end
    
    subgraph "Control Flow Processors"
        SWITCH_PROC["rearrangeSwitches"]
        PROXY_PROC["resolveProxyReferences"]
    end
    
    subgraph "Cipher Processors"
        CAESAR_PROC["caesarp"]
        OBFIO_PROC["obfuscatorIo"]
    end
    
    ARRAY_CAT --> AUG_ARRAY
    ARRAY_CAT --> FUNC_ARRAY
    CONTROL_CAT --> SWITCH_PROC
    CONTROL_CAT --> PROXY_PROC
    CIPHER_CAT --> CAESAR_PROC
    CIPHER_CAT --> OBFIO_PROC
```

Sources: [src/processors/augmentedArray.js:1-16](), [src/modules/safe/rearrangeSwitches.js:1-11](), [src/modules/safe/resolveProxyReferences.js:1-14]()

## Integration with Module System

Processors bridge the gap between high-level obfuscation patterns and low-level module operations. They import and orchestrate existing modules while adding pattern-specific logic:

```mermaid
graph TD
    subgraph "Module Imports"
        CONFIG_MOD["config"]
        UNSAFE_MOD["unsafe"]
        UTILS_MOD["utils"]
        SAFE_MOD["safe"]
    end
    
    subgraph "Processor Logic"
        PATTERN_DETECT["Pattern Detection"]
        MODULE_COORD["Module Coordination"]
        CONTEXT_BUILD["Context Building"]
    end
    
    subgraph "Processor Functions"
        REPLACE_FUNC["replaceArrayWithStaticAugmentedVersion"]
        RESOLVE_FUNC["resolveFunctionToArray"]
    end
    
    CONFIG_MOD --> PATTERN_DETECT
    UNSAFE_MOD --> MODULE_COORD
    UTILS_MOD --> CONTEXT_BUILD
    SAFE_MOD --> MODULE_COORD
    
    PATTERN_DETECT --> REPLACE_FUNC
    MODULE_COORD --> REPLACE_FUNC
    CONTEXT_BUILD --> REPLACE_FUNC
    
    RESOLVE_FUNC --> MODULE_COORD
```

Sources: [src/processors/augmentedArray.js:17-20](), [src/processors/augmentedArray.js:68]()

## Example: Augmented Array Processor

The augmented array processor demonstrates the typical processor pattern by handling a specific obfuscation technique where arrays are shuffled and require IIFE execution to restore correct order.

### Pattern Recognition

The processor identifies:
- Array declarations with shuffled values
- IIFE functions that re-order the array
- Member expressions accessing the array elements

### Processing Workflow

```mermaid
graph TD
    DETECT["Detect CallExpression with FunctionExpression callee"]
    EXTRACT["Extract array identifier and IIFE parameters"]
    CONTEXT["Build execution context with getDeclarationWithContext"]
    EVAL["Execute IIFE with evalInVm to get unshuffled array"]
    REPLACE["Replace array declaration with unshuffled version"]
    CLEANUP["Mark IIFE for removal"]
    
    DETECT --> EXTRACT
    EXTRACT --> CONTEXT
    CONTEXT --> EVAL
    EVAL --> REPLACE
    REPLACE --> CLEANUP
```

### Implementation Details

The processor combines multiple utility functions to achieve its goal:

| Function | Module | Purpose |
|----------|--------|---------|
| `getDeclarationWithContext` | utils | Extract relevant variable declarations |
| `createOrderedSrc` | utils | Generate executable code context |
| `evalInVm` | utils | Safely execute IIFE to get unshuffled array |
| `resolveFunctionToArray` | unsafe | Handle function-based array patterns |

Sources: [src/processors/augmentedArray.js:29-66](), [src/processors/augmentedArray.js:68](), [src/modules/utils/createOrderedSrc.js:25-69]()

---

