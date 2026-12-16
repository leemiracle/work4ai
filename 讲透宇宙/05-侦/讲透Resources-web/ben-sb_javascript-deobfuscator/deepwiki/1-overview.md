<!-- source: DeepWiki mcp.deepwiki.com · repo ben-sb/javascript-deobfuscator · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/index.ts](src/index.ts)

</details>



This page provides an introduction to the JavaScript Deobfuscator system, a tool designed to reverse common JavaScript obfuscation techniques. This document covers the purpose, features, and overall architecture of the deobfuscator. For details on installation and usage, see [Installation & Usage](#1.1). For a deeper look at the system architecture, see [System Architecture](#1.2).

## Purpose and Features

The JavaScript Deobfuscator is a general-purpose tool that helps developers understand and work with obfuscated JavaScript code. It automatically removes or simplifies common obfuscation techniques to produce more readable code.

Key features include:

- **Array unpacking**: Identifies arrays containing literals (strings, numbers) and replaces all references to them
- **Proxy function removal**: Eliminates simple proxy functions that only call other functions
- **Expression simplification**: Simplifies arithmetic expressions and string concatenations
- **Variable renaming**: Converts unreadable hexadecimal identifiers to meaningful names
- **Property simplification**: Converts computed property access to static member expressions
- **Dead branch removal**: Eliminates unreachable code paths
- **String decoding**: Decodes obfuscated strings

Sources: [README.md:14-21](), [src/index.ts:38-99]()

## System Architecture

The JavaScript Deobfuscator follows a pipeline architecture, processing code through distinct phases to gradually transform obfuscated code into a more readable form.

```mermaid
graph TD
    User1["User: Developer"]-->|"uses programmatically"|Index["index.js"]
    User2["User: CLI User"]-->|"runs command"|CLI["cli.js"]
    User3["User: Web"]-->|"uses"|WebUI["deobfuscate.io"]
    
    CLI-->|"calls"|Index
    WebUI-->|"uses same core"|Index
    
    Index-->|"orchestrates"|DeobfuscationProcess["deobfuscate() function"]
    
    subgraph "Core Components"
        DeobfuscationProcess-->Parser["shift-parser"]
        Parser-->|"creates"|AST["Abstract Syntax Tree"]
        AST-->ModificationPipeline["Modification Pipeline"]
        ModificationPipeline-->CodeGen["shift-codegen"]
        CodeGen-->Output["Deobfuscated JavaScript"]
        Config["Configuration Interface"]-.->|"controls"|ModificationPipeline
    end
```

**High-Level Architecture Diagram**

Sources: [src/index.ts:44-99](), [package.json:4-22](), [README.md:5-6](), [README.md:217-234]()

## Deobfuscation Pipeline

The core of the system is a pipeline of modifications that are applied sequentially to the code's Abstract Syntax Tree (AST). Each modification targets a specific obfuscation technique.

```mermaid
flowchart TD
    Source["Obfuscated JavaScript"]-->Parse["Parse to AST"]
    Parse-->Pipeline["ModificationPipeline"]
    
    subgraph "Pipeline"
        direction TB
        ProxyRemover["ProxyRemover"]-->
        ExpressionSimplifier1["ExpressionSimplifier (1st pass)"]-->
        ArrayUnpacker["ArrayUnpacker"]-->
        ExpressionSimplifier2["ExpressionSimplifier (2nd pass)"]-->
        DeadBranchRemover["DeadBranchRemover"]-->
        PropertySimplifier["PropertySimplifier"]-->
        StringDecoder["StringDecoder"]-->
        VariableRenamer["VariableRenamer"]
    end
    
    Pipeline-->Cleanup["CleanupHelper.cleanup()"]
    Cleanup-->CodeGen["Generate Code"]
    CodeGen-->Result["Deobfuscated JavaScript"]
    
    Config["Configuration"]-.->|"controls which\nmodifications run"|Pipeline
```

**Deobfuscation Pipeline Diagram**

Sources: [src/index.ts:44-99]()

## Workflow

The deobfuscation process follows these main steps:

1. **Input**: The system accepts obfuscated JavaScript code as a string input
2. **Parsing**: The code is parsed into an Abstract Syntax Tree (AST) using the shift-parser library
3. **Modifications**: A series of modifications are applied to the AST based on the provided configuration
4. **Cleanup**: Empty statements and unnecessary nodes are removed from the AST
5. **Code Generation**: The modified AST is converted back to JavaScript code
6. **Output**: The deobfuscated code is returned as a string

This workflow is orchestrated by the main `deobfuscate()` function in the index.ts file.

Sources: [src/index.ts:44-99]()

## Configuration Options

The deobfuscator can be configured to enable or disable specific features according to your needs. The configuration is structured as follows:

| Category | Option | Description | Default |
|----------|--------|-------------|---------|
| **Arrays** | unpackArrays | Replaces array element references with their literal values | `true` |
| | removeArrays | Removes array declarations after unpacking | `true` |
| **Proxy Functions** | replaceProxyFunctions | Replaces proxy function calls with direct calls | `true` |
| | removeProxyFunctions | Removes proxy function declarations | `true` |
| **Expressions** | simplifyExpressions | Simplifies arithmetic and string expressions | `true` |
| | removeDeadBranches | Removes unreachable code paths | `true` |
| | undoStringOperations | Decodes obfuscated strings | `true` |
| **Miscellaneous** | beautify | Formats the output code | `true` |
| | simplifyProperties | Converts computed properties to static | `true` |
| | renameHexIdentifiers | Renames hexadecimal variable names | `false` |

Sources: [src/index.ts:15-36](), [README.md:191-214]()

## Core Classes

The deobfuscator is built around a set of modification classes that extend the abstract `Modification` class. Each one implements specific deobfuscation logic.

```mermaid
classDiagram
    class Modification {
        <<abstract>>
        +string name
        +Shift.Script ast
        +execute()* void
    }
    
    class ProxyRemover {
        -boolean removeProxyFunctions
        +execute() void
    }
    
    class ExpressionSimplifier {
        +execute() void
    }
    
    class ArrayUnpacker {
        -boolean removeArrays
        +execute() void
    }
    
    class DeadBranchRemover {
        +execute() void
    }
    
    class PropertySimplifier {
        +execute() void
    }
    
    class StringDecoder {
        +execute() void
    }
    
    class VariableRenamer {
        +execute() void
    }
    
    Modification <|-- ProxyRemover
    Modification <|-- ExpressionSimplifier
    Modification <|-- ArrayUnpacker
    Modification <|-- DeadBranchRemover
    Modification <|-- PropertySimplifier
    Modification <|-- StringDecoder
    Modification <|-- VariableRenamer
```

**Core Class Hierarchy Diagram**

Sources: [src/index.ts:4-13](), [src/index.ts:49-82]()

## Examples

The deobfuscator can handle various obfuscation techniques. Here are some examples of transformations it can perform:

### Array Unpacking
```javascript
// Before
const a = ['\x20', '\x57\x6f\x72\x6c\x64', '\x48\x65\x6c\x6c\x6f'];
console.log(a[2] + a[0] + a[1]);

// After
console.log('Hello' + ' ' + 'World');
```

### Proxy Function Removal
```javascript
// Before
function a(b, c) {
    return someFunction(b, c);
}
const result = a(5, 6);

// After
const result = someFunction(5, 6);
```

### Expression Simplification
```javascript
// Before
let total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234;
console.log('He' + 'll' + 'o' + ' Wo' + 'r' + 'ld');

// After
let total = 0;
console.log('Hello World');
```

For more detailed examples of each deobfuscation technique, refer to the respective technique pages in section [3](#3).

Sources: [README.md:25-189]()

## Related Projects

This general-purpose JavaScript deobfuscator is designed to handle common obfuscation techniques. For deobfuscation specific to Obfuscator.io/javascript-obfuscator, a specialized tool is available at https://github.com/ben-sb/deobfuscator-io.

There is also an online version of this deobfuscator available at https://deobfuscate.io.

Sources: [README.md:5-12]()

---

