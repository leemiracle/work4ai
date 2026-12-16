<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 8 Examples · fetched 2026-11-16 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/greet1.j](examples/greet1.j)
- [examples/greet2.j](examples/greet2.j)
- [examples/hello.j](examples/hello.j)
- [examples/minimal.j](examples/minimal.j)

</details>



This document provides a collection of example `.j` assembly files that demonstrate various features and capabilities of the Krakatau assembly language. These examples serve as practical learning materials for understanding how to write bytecode assembly and showcase the progression from simple class definitions to more complex programs with control flow and method invocations.

For detailed information about the assembly language syntax used in these examples, see [Assembly Language Specification](#5). For a step-by-step tutorial on writing assembly code, see [Assembly Tutorial](#5.1).

## Example Overview

The examples directory contains four demonstration files that illustrate different aspects of Java bytecode assembly, arranged in order of increasing complexity:

| Example | Purpose | Key Features Demonstrated |
|---------|---------|--------------------------|
| `minimal.j` | Minimal class definition | Basic class structure, inheritance |
| `hello.j` | Hello World program | Method definitions, stack operations, method invocation |
| `greet1.j` | Command line greeting | Array access, string concatenation |
| `greet2.j` | Conditional greeting | Control flow, labels, conditional branching |

## Example Progression Flow

The examples are designed to introduce assembly language concepts progressively:

```mermaid
flowchart TD
    A["minimal.j"] --> B["hello.j"]
    B --> C["greet1.j"] 
    C --> D["greet2.j"]
    
    A --> A1["Class Declaration<br/>.class directive<br/>.super directive"]
    
    B --> B1["Method Definition<br/>.method directive<br/>Method signatures"]
    B --> B2["Code Blocks<br/>.code directive<br/>Stack/locals limits"]
    B --> B3["Basic Instructions<br/>getstatic<br/>ldc<br/>invokevirtual"]
    
    C --> C1["Array Operations<br/>aload_0<br/>iconst_0<br/>aaload"]
    C --> C2["String Operations<br/>String concatenation<br/>Method chaining"]
    
    D --> D1["Control Flow<br/>Conditional branching<br/>ifeq instruction"]
    D --> D2["Labels<br/>LELSE, LEND<br/>goto instruction"]
    D --> D3["Variable Storage<br/>astore_0<br/>Local variable reuse"]
```

Sources: [examples/minimal.j:1-5](), [examples/hello.j:1-21](), [examples/greet1.j:1-23](), [examples/greet2.j:1-35]()

## Minimal Class Example

The `minimal.j` file demonstrates the absolute minimum required to define a valid Java class:

**Purpose**: Shows basic class declaration syntax and required inheritance structure.

**Key Elements**:
- Class declaration with `public` access modifier
- Explicit inheritance from `java/lang/Object` 
- Comment syntax using semicolon prefix

```
; This is a comment. Comments start with ; and go until end of the line
.class public Foo 
.super java/lang/Object ; Java bytecode requires us to explicitly inherit from java.lang.Object
.end class
```

**Assembly Features Demonstrated**:
- `.class` directive for class declaration
- `.super` directive for inheritance specification  
- `.end class` directive to close class definition
- Comment syntax with `;` prefix

Sources: [examples/minimal.j:1-5]()

## Hello World Example

The `hello.j` file implements the classic "Hello World" program, introducing method definitions and basic bytecode instructions:

**Purpose**: Demonstrates method definition, stack management, and method invocation.

**Key Elements**:
- Static `main` method with proper signature
- Stack and local variable limit declarations
- Field access and method invocation instructions
- String literal loading

**Method Signature Analysis**:
- `([Ljava/lang/String;)V` indicates method takes `String[]` parameter and returns `void`
- `public static` modifiers allow JVM to invoke as entry point

**Bytecode Instruction Sequence**:
1. `getstatic` - Access `System.out` field
2. `ldc` - Load string constant onto stack  
3. `invokevirtual` - Call `PrintStream.println()` method
4. `return` - Exit method

**Stack Management**:
The `.code stack 13 locals 13` directive sets conservative upper bounds for the operand stack and local variable array, avoiding precise calculation during hand-coding.

Sources: [examples/hello.j:1-21]()

## Command Line Greeting Example

The `greet1.j` file demonstrates array access and string manipulation by creating a personalized greeting from command line arguments:

**Purpose**: Shows array operations, string concatenation, and method parameter access.

**Key Elements**:
- Command line argument access via `args[0]`
- Array indexing with `aaload` instruction
- String concatenation using `String.concat()` method

**Instruction Flow Analysis**:

```mermaid
flowchart TD
    A["getstatic System.out"] --> B["ldc \"Hello, \""]
    B --> C["aload_0<br/>(load args array)"]
    C --> D["iconst_0<br/>(index 0)"]
    D --> E["aaload<br/>(get args[0])"]
    E --> F["invokevirtual String.concat"]
    F --> G["invokevirtual PrintStream.println"]
    G --> H["return"]
```

**Array Access Pattern**:
- `aload_0` loads the method parameter (args array)
- `iconst_0` pushes integer constant 0 onto stack
- `aaload` retrieves reference at index 0 from array

Sources: [examples/greet1.j:9-12](), [examples/greet1.j:14-15]()

## Conditional Greeting Example  

The `greet2.j` file introduces control flow with conditional branching based on string content analysis:

**Purpose**: Demonstrates conditional execution, label usage, and local variable storage.

**Key Elements**:
- String content checking with `String.contains()` method
- Conditional branching with `ifeq` instruction
- Label definitions and `goto` statements
- Local variable storage and retrieval

**Control Flow Structure**:

```mermaid
flowchart TD
    A["Load args[0]"] --> B["Store in local variable 0"]
    B --> C["Load name again"]
    C --> D["Check if contains \"Bob\""]
    D --> E{"ifeq LELSE"}
    E -->|true| F["Load \"Fuck you, \""]
    E -->|false| G["LELSE: Load \"Hello, \""]
    F --> H["LEND: Continue"]
    G --> H
    H --> I["Concat with name"]
    I --> J["Print result"]
```

**Branching Instructions**:
- `ifeq LELSE` - Jump to `LELSE` label if top stack value equals zero
- `goto LEND` - Unconditional jump to `LEND` label  
- Labels defined with colon suffix: `LELSE:`, `LEND:`

**Variable Management**:
The example demonstrates local variable slot reuse by storing the extracted name in slot 0 (overwriting the original args array reference) with `astore_0`, then retrieving it later with `aload_0`.

Sources: [examples/greet2.j:13-14](), [examples/greet2.j:16-26](), [examples/greet2.j:27-29]()

## Assembly Language Features Summary

The examples collectively demonstrate these core assembly language constructs:

| Feature Category | Instructions/Directives | Examples Used |
|------------------|------------------------|---------------|
| **Class Structure** | `.class`, `.super`, `.end class` | All examples |
| **Method Definition** | `.method`, `.end method`, `.code`, `.end code` | hello.j, greet1.j, greet2.j |
| **Stack Management** | `stack N locals N` | hello.j, greet1.j, greet2.j |
| **Constant Loading** | `ldc`, `iconst_0` | hello.j, greet1.j, greet2.j |
| **Variable Operations** | `aload_0`, `astore_0` | greet1.j, greet2.j |
| **Array Operations** | `aaload` | greet1.j, greet2.j |
| **Method Invocation** | `getstatic`, `invokevirtual` | hello.j, greet1.j, greet2.j |
| **Control Flow** | `ifeq`, `goto`, labels | greet2.j |
| **Comments** | `;` prefix | All examples |

These examples provide practical reference material for understanding how Java bytecode operations translate to Krakatau assembly syntax, serving as templates for more complex assembly programming tasks.

Sources: [examples/minimal.j:1-5](), [examples/hello.j:4-21](), [examples/greet1.j:4-22](), [examples/greet2.j:4-34]()

---

