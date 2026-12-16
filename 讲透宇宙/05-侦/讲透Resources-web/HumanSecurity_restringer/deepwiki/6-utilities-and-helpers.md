<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 6 Utilities and Helpers · fetched 2026-11-16 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js](src/modules/safe/resolveMemberExpressionReferencesToArrayIndex.js)
- [src/modules/utils/areReferencesModified.js](src/modules/utils/areReferencesModified.js)
- [src/modules/utils/createNewNode.js](src/modules/utils/createNewNode.js)
- [src/modules/utils/getDeclarationWithContext.js](src/modules/utils/getDeclarationWithContext.js)
- [src/modules/utils/normalizeScript.js](src/modules/utils/normalizeScript.js)
- [tests/modules.unsafe.test.js](tests/modules.unsafe.test.js)
- [tests/modules.utils.test.js](tests/modules.utils.test.js)
- [tests/resources/obfuscatorIo.js-deob.js](tests/resources/obfuscatorIo.js-deob.js)

</details>



This document covers REstringer's utility functions and helper modules that provide shared functionality across the deobfuscation system. These utilities handle AST manipulation, context analysis, code evaluation, and various helper operations that support both safe and unsafe deobfuscation modules.

For information about the main deobfuscation modules that use these utilities, see [Module System](#4). For details about AST-specific utilities, see [AST Utilities](#6.1). For context analysis tools, see [Context Analysis](#6.2). For safe code execution utilities, see [Code Evaluation and Sandboxing](#6.3).

## Utility Categories Overview

REstringer's utilities are organized into several key categories that serve different aspects of the deobfuscation process:

```mermaid
graph TB
    subgraph "AST Manipulation"
        createNewNode["createNewNode<br/>Value to AST conversion"]
        createOrderedSrc["createOrderedSrc<br/>Code generation"]
        getDescendants["getDescendants<br/>Tree traversal"]
        normalizeScript["normalizeScript<br/>Code normalization"]
    end
    
    subgraph "Context Analysis"
        getDeclarationWithContext["getDeclarationWithContext<br/>Variable context"]
        areReferencesModified["areReferencesModified<br/>Modification detection"]
        getMainDeclaredObject["getMainDeclaredObjectOfMemberExpression<br/>Object resolution"]
        getCalleeName["getCalleeName<br/>Function name extraction"]
    end
    
    subgraph "Reference Resolution"
        resolveMemberExpression["resolveMemberExpressionReferencesToArrayIndex<br/>Array index resolution"]
        doesBinaryContainLiterals["doesBinaryExpressionContainOnlyLiterals<br/>Literal detection"]
    end
    
    subgraph "Evaluation & Safety"
        evalInVm["evalInVm<br/>Sandboxed execution"]
        Sandbox["Sandbox Class<br/>Isolation management"]
        isNodeInRanges["isNodeInRanges<br/>Range validation"]
    end
    
    subgraph "Caching & Performance"
        getCache["getCache<br/>Performance optimization"]
        generateHash["generateHash<br/>Content hashing"]
    end
    
    subgraph "Type & Object Utilities"
        getObjType["getObjType<br/>Type detection"]
        badValue["badValue<br/>Error signaling"]
    end
```

**Utility Category Architecture**
Sources: [src/modules/utils/createNewNode.js:1-115](), [src/modules/utils/getDeclarationWithContext.js:1-206](), [src/modules/utils/areReferencesModified.js:1-46](), [src/modules/utils/normalizeScript.js:1-17]()

## Core AST Manipulation Utilities

The AST manipulation utilities provide fundamental operations for creating, modifying, and analyzing Abstract Syntax Tree nodes:

| Utility | Purpose | Key Use Cases |
|---------|---------|---------------|
| `createNewNode` | Convert JavaScript values to AST nodes | Dynamic node creation during deobfuscation |
| `createOrderedSrc` | Generate ordered source code from AST nodes | Code reconstruction and formatting |
| `getDescendants` | Retrieve child nodes in tree traversal | AST analysis and pattern matching |
| `normalizeScript` | Apply basic normalization transforms | Code cleanup and readability |

### Node Creation and Value Conversion

The `createNewNode` function [src/modules/utils/createNewNode.js:10-113]() handles conversion from JavaScript values to proper AST nodes, supporting:

- **Primitive Types**: Strings, numbers, booleans with proper literal node creation
- **Complex Types**: Arrays, objects with recursive element processing  
- **Special Cases**: `undefined`, `null`, `Infinity`, `NaN` with appropriate node types
- **Unary Expressions**: Negative numbers and logical operators as proper AST structures
- **Regular Expressions**: Pattern and flags preservation in literal nodes

The function returns `badValue` [src/modules/config.js]() when conversion fails, providing consistent error handling across the system.

Sources: [src/modules/utils/createNewNode.js:10-113](), [tests/modules.utils.test.js:62-180]()

## Context Analysis System

Context analysis utilities help understand variable relationships, scoping, and code dependencies essential for accurate deobfuscation:

```mermaid
graph TB
    subgraph "Context Collection Process"
        originNode["Origin Node<br/>Starting point"]
        stack["Processing Stack<br/>Nodes to analyze"]
        seenNodes["Seen Nodes<br/>Visited tracking"]
        collected["Collected Context<br/>Relevant declarations"]
    end
    
    subgraph "Context Types"
        CallExpression["CallExpression<br/>Function calls"]
        FunctionDeclaration["FunctionDeclaration<br/>Function definitions"]
        VariableDeclarator["VariableDeclarator<br/>Variable declarations"]
        AssignmentExpression["AssignmentExpression<br/>Value assignments"]
        ArrowFunctionExpression["ArrowFunctionExpression<br/>Arrow functions"]
    end
    
    subgraph "Reference Analysis"
        directRefs["Direct References<br/>Variable usage"]
        propertyAssignments["Property Assignments<br/>Object modifications"]
        functionCalls["Function Calls<br/>Invocation context"]
        scopeAnalysis["Scope Analysis<br/>Variable visibility"]
    end
    
    originNode --> stack
    stack --> seenNodes
    seenNodes --> collected
    
    collected --> CallExpression
    collected --> FunctionDeclaration
    collected --> VariableDeclarator
    collected --> AssignmentExpression
    collected --> ArrowFunctionExpression
    
    stack --> directRefs
    stack --> propertyAssignments
    stack --> functionCalls
    stack --> scopeAnalysis
```

**Context Analysis Flow**
Sources: [src/modules/utils/getDeclarationWithContext.js:87-206]()

### Declaration Context Collection

The `getDeclarationWithContext` function [src/modules/utils/getDeclarationWithContext.js:87-206]() implements sophisticated context collection:

- **Stack-based Traversal**: Uses working stack to systematically explore related nodes
- **Reference Following**: Traces variable references to find declarations and assignments
- **Scope Awareness**: Handles out-of-scope variables and through-references
- **Caching**: Implements content-based caching for performance optimization
- **Anti-debugging Protection**: Filters out function reassignments used in obfuscation

The function collects relevant node types [src/modules/utils/getDeclarationWithContext.js:15-22]() including call expressions, function declarations, variable declarators, and assignment expressions.

Sources: [src/modules/utils/getDeclarationWithContext.js:87-206](), [tests/modules.utils.test.js:381-437]()

### Reference Modification Detection

The `areReferencesModified` function [src/modules/utils/areReferencesModified.js:23-45]() determines if variable references are modified, checking for:

- **Direct Assignments**: Left-side assignment expressions and loop variable assignments
- **Update Expressions**: Increment and decrement operations
- **Property Modifications**: Calls to content-modifying methods like `push`, `splice`
- **Member Expression Assignments**: Property assignments that change object state

This analysis is crucial for determining when variables can be safely resolved to their values during deobfuscation.

Sources: [src/modules/utils/areReferencesModified.js:23-45](), [tests/modules.utils.test.js:28-61]()

## Code Generation and Ordering

The code generation utilities handle reconstruction of readable JavaScript from processed AST nodes:

```mermaid
flowchart TD
    inputNodes["Input AST Nodes"] --> categorize["Categorize Nodes"]
    
    categorize --> iifeNodes["IIFE Nodes<br/>Immediately Invoked Functions"]
    categorize --> regularNodes["Regular Nodes<br/>Standard expressions"]
    
    regularNodes --> processRegular["Process Regular Nodes<br/>Maintain order or sort"]
    iifeNodes --> processIIFE["Process IIFE Nodes<br/>Add dynamic names"]
    
    processRegular --> combineResults["Combine Results"]
    processIIFE --> combineResults
    
    combineResults --> wrapExpressions["Wrap Call Expressions<br/>Add semicolons"]
    wrapExpressions --> generateSrc["Generate Source Code<br/>Formatted output"]
    
    subgraph "IIFE Processing"
        extractName["Extract Variable Name<br/>From parent context"]
        generateName["Generate Dynamic Name<br/>func + nodeId"]
        addFunctionName["Add Function Name<br/>For readability"]
    end
    
    processIIFE --> extractName
    extractName --> generateName
    generateName --> addFunctionName
```

**Code Generation Pipeline**
Sources: [src/modules/utils/createOrderedSrc.js](), [tests/modules.utils.test.js:181-260]()

The `createOrderedSrc` utility handles complex scenarios including IIFE reordering, dynamic name generation for anonymous functions, and proper expression statement wrapping.

## Integration with Deobfuscation Modules

These utilities integrate throughout the deobfuscation system to provide essential supporting functionality:

```mermaid
graph TB
    subgraph "Safe Modules"
        unwrapSimpleOperations["unwrapSimpleOperations"]
        resolveProxyCalls["resolveProxyCalls"]
        simplifyIfStatements["simplifyIfStatements"]
    end
    
    subgraph "Unsafe Modules"  
        resolveBuiltinCalls["resolveBuiltinCalls"]
        resolveLocalCalls["resolveLocalCalls"]
        resolveEvalCalls["resolveEvalCalls"]
    end
    
    subgraph "Core Utilities"
        createNewNode2["createNewNode<br/>Node generation"]
        getDeclarationWithContext2["getDeclarationWithContext<br/>Context analysis"]
        areReferencesModified2["areReferencesModified<br/>Safety checks"]
        evalInVm2["evalInVm<br/>Safe evaluation"]
    end
    
    unwrapSimpleOperations --> createNewNode2
    unwrapSimpleOperations --> areReferencesModified2
    
    resolveProxyCalls --> getDeclarationWithContext2
    resolveProxyCalls --> areReferencesModified2
    
    simplifyIfStatements --> createNewNode2
    
    resolveBuiltinCalls --> evalInVm2
    resolveBuiltinCalls --> createNewNode2
    
    resolveLocalCalls --> getDeclarationWithContext2
    resolveLocalCalls --> evalInVm2
    
    resolveEvalCalls --> evalInVm2
    resolveEvalCalls --> createNewNode2
```

**Utility Integration in Deobfuscation Modules**
Sources: [src/modules/safe/](), [src/modules/unsafe/](), [src/modules/utils/]()

## Performance and Caching

The utility system includes performance optimizations through caching and efficient algorithms:

- **Content-based Caching**: The `getCache` function [src/modules/utils/getCache.js]() provides script-hash-based caching
- **Hash Generation**: Content hashing for cache key generation and duplicate detection
- **Selective Processing**: Range checking and modification detection to avoid unnecessary work
- **Memory Management**: Cache flushing capabilities for long-running processes

The caching system significantly improves performance when processing large obfuscated scripts with repeated patterns.

Sources: [src/modules/utils/getCache.js](), [src/modules/utils/generateHash.js](), [tests/modules.utils.test.js:316-342]()

---

