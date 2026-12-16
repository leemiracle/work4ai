<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 2 Compiler Architecture · fetched 2026-11-17 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/ast.ts](src/ast.ts)
- [src/common.ts](src/common.ts)
- [src/compiler.ts](src/compiler.ts)
- [src/diagnosticMessages.json](src/diagnosticMessages.json)
- [src/diagnostics.ts](src/diagnostics.ts)
- [src/extra/ast.ts](src/extra/ast.ts)
- [src/glue/binaryen.d.ts](src/glue/binaryen.d.ts)
- [src/glue/binaryen.js](src/glue/binaryen.js)
- [src/module.ts](src/module.ts)
- [src/parser.ts](src/parser.ts)
- [src/program.ts](src/program.ts)
- [src/resolver.ts](src/resolver.ts)
- [src/tokenizer.ts](src/tokenizer.ts)
- [src/types.ts](src/types.ts)

</details>



The AssemblyScript compiler transforms TypeScript code into WebAssembly binary modules. This page documents the architecture of the compiler, its core components, and how they interact to transform source code into executable WebAssembly. For information about using the compiler API programmatically, see [Compiler API](#4.1).

## Core Components

The AssemblyScript compiler is composed of several key components that work together in a pipeline:

```mermaid
graph TD
    Source["Source Code"] --> Parser["Parser (src/parser.ts)"]
    Parser --> AST["Abstract Syntax Tree (src/ast.ts)"]
    AST --> Resolver["Resolver (src/resolver.ts)"]
    
    subgraph "Program (src/program.ts)"
        Resolver --> IR["Intermediate Representation (Element/Class/Function)"]
    end

    IR --> Compiler["Compiler (src/compiler.ts)"]
    Compiler --> BinaryenModule["Module (src/module.ts)"]
    BinaryenModule --> Outputs["WebAssembly & Bindings"]
```

- **Parser**: Transforms source code into an Abstract Syntax Tree (AST). [src/parser.ts:106-134]()
- **Resolver**: Resolves types, symbols, and references from the AST. [src/resolver.ts:121-140]()
- **Program**: Holds the intermediate representation (IR) of the code, consisting of `Element` structures. [src/program.ts:19-35]()
- **Compiler**: Transforms the IR into WebAssembly via Binaryen. [src/compiler.ts:429-478]()
- **Module**: Interface to Binaryen for WebAssembly generation. [src/module.ts:1-9]()

Sources: [src/parser.ts:106-134](), [src/resolver.ts:121-140](), [src/program.ts:19-35](), [src/compiler.ts:429-478](), [src/module.ts:1-9]()

## Compilation Pipeline

The compilation process involves multiple stages, from parsing to output generation:

```mermaid
flowchart TD
    ParseOptions["Options (src/compiler.ts)"] --> ParseSource["Parser.parseFile (src/parser.ts)"]
    ParseSource --> CreateProgram["Program (src/program.ts)"] 
    CreateProgram --> InitProgram["Program.initialize"]
    InitProgram --> CompileEntry["Compiler.compile"]
    CompileEntry --> CompileRuntime["compileRuntime (src/compiler.ts)"]
    CompileRuntime --> CompileLazy["compileFunction (lazy)"]
    CompileLazy --> SetupStubs["compileOverrideStubs"]
    SetupStubs --> CompileInstanceOf["compileInstanceOf"]
    CompileInstanceOf --> FinalizeRuntime["finalizeRuntime"]
    FinalizeRuntime --> FinalizeMemory["finalizeMemory"]
    FinalizeMemory --> SetupMemory["setupMemory"]
    SetupMemory --> CompileStart["compileStartFunction"]
    CompileStart --> RunCustomPasses["CompilerPass (src/compiler.ts)"]
    RunCustomPasses --> ReturnModule["Module.toBinary"]
```

The pipeline starts with parsing options and source files, creates a `Program` object, and then proceeds through various compilation stages before producing a WebAssembly module.

Sources: [src/compiler.ts:480-756](), [src/parser.ts:137-198]()

## Parser

The `Parser` transforms source code into an Abstract Syntax Tree (AST) composed of `Node` objects. [src/parser.ts:1-8]()

Key responsibilities:
- Tokenizing source code via the `Tokenizer`. [src/tokenizer.ts:4-12]()
- Building AST nodes like `Statement` and `Expression`. [src/ast.ts:46-126]()
- Handling imports and exports through `QueuedImport` and `QueuedExport`. [src/program.ts:161-188]()

The parser uses a `Tokenizer` to break source code into `Token` values, which are then combined into `Node` objects representing the syntactic structure. [src/parser.ts:187-197]()

Sources: [src/parser.ts:106-198](), [src/ast.ts:46-126](), [src/tokenizer.ts:41-177](), [src/program.ts:161-188]()

## Program and IR

The `Program` class serves as the container for AssemblyScript's high-level IR. Unlike the AST, the IR is composed of `Element` objects that represent resolved entities. [src/program.ts:1-17]()

```mermaid
classDiagram
    class Element {
        +kind: ElementKind
        +internalName: string
        +declaration: Node
    }
    class DeclaredElement {
        +flags: CommonFlags
    }
    class TypedElement {
        +type: Type
    }
    Element <|-- DeclaredElement
    DeclaredElement <|-- TypedElement
    TypedElement <|-- Function
    TypedElement <|-- Class
    TypedElement <|-- Global
    TypedElement <|-- Local
```

- **FunctionPrototype / ClassPrototype**: Templates for functions and classes, especially generic ones. [src/program.ts:32-34]()
- **Function / Class**: Concrete instances with specific type arguments. [src/program.ts:29-30]()

Sources: [src/program.ts:19-35](), [src/program.ts:429-481]()

## Resolver

The `Resolver` is responsible for resolving names and types from the AST, turning symbolic references into concrete `Type` or `Element` references. [src/resolver.ts:1-12]()

Key responsibilities:
- `resolveType`: Resolves a `TypeNode` to a concrete `Type`. [src/resolver.ts:145-183]()
- `resolveTypeName`: Looks up an element by its name in the current context. [src/resolver.ts:229-230]()
- `resolveExpression`: Determines the result type of an expression. [src/resolver.ts:128-129]()

Sources: [src/resolver.ts:1-12](), [src/resolver.ts:145-183]()

## Compiler

The `Compiler` transforms the IR into a WebAssembly module using Binaryen. It handles the low-level details of control flow, variable tracking, and instruction emission. [src/compiler.ts:1-4]()

Key responsibilities:
- `compileFunction`: Emits WebAssembly code for a function body. [src/compiler.ts:480-500]()
- `compileExpression`: Translates an AST `Expression` into a Binaryen `ExpressionRef`. [src/compiler.ts:1084-1100]()
- **Control Flow Analysis**: Managed via the `Flow` class to track local state and branching. For details, see [Control Flow Analysis](#2.1).

Sources: [src/compiler.ts:429-1084](), [src/flow.ts:1-20]()

## Type System

AssemblyScript's type system bridges TypeScript syntax with WebAssembly types. The `Type` class represents these resolved types. [src/types.ts:135-153]()

- **TypeKind**: Defines the underlying nature (e.g., `I32`, `F64`, `V128`, `Array`). [src/types.ts:28-99]()
- **TypeFlags**: Metadata about the type (e.g., `Signed`, `Reference`, `Nullable`). [src/types.ts:102-132]()
- **Reference Types**: Managed via `classReference` and `signatureReference`. [src/types.ts:143-146]()

Sources: [src/types.ts:28-153]()

## Module and Binaryen Integration

The `Module` class is a thin wrapper around Binaryen's C-API, providing methods to create WebAssembly instructions and manage module-level entities. [src/module.ts:1-7]()

- **ExpressionRef / TypeRef**: Opaque pointers to Binaryen objects. [src/module.ts:31-61]()
- **HeapTypeRef**: Represents GC and reference types in the WebAssembly GC proposal. [src/module.ts:87-114]()

For details on how the compiler interfaces with the backend, see [Module System and Binaryen Integration](#2.2).

Sources: [src/module.ts:1-114]()

## Built-ins and Intrinsics

The compiler recognizes certain names and decorators as built-ins, which are handled specially to emit direct WebAssembly opcodes or runtime calls. [src/builtins.ts:11-20]()

- **@builtin**: Decorator used to mark compiler-recognized functions. [src/ast.ts:121]()
- **BuiltinNames**: Constants for recognized names like `sizeof`, `select`, or `memory.copy`. [src/builtins.ts:151-154]()

For details, see [Builtin Functions and Intrinsics](#2.3).

Sources: [src/builtins.ts:11-154](), [src/ast.ts:121]()

## Post-IR Passes

After the initial WebAssembly code is generated, the compiler can run additional passes to transform the Binaryen IR. [src/compiler.ts:740-750]()

- **ShadowStackPass**: Instrumenting the code for GC stack scanning. [src/passes/shadowstack.ts:1-10]()
- **RtraceMemory**: Injecting memory tracking for debugging. [src/passes/rtrace.ts:1-10]()

For details, see [Compiler Passes and Transforms](#2.4).

Sources: [src/compiler.ts:740-750](), [src/passes/shadowstack.ts:218-220](), [src/passes/rtrace.ts:214-216]()

---

