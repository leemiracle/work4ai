<!-- source: DeepWiki mcp.deepwiki.com · repo grain-lang/grain · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compiler/src/codegen/compcore.re](compiler/src/codegen/compcore.re)
- [compiler/src/codegen/mashtree.re](compiler/src/codegen/mashtree.re)
- [compiler/src/codegen/transl_anf.re](compiler/src/codegen/transl_anf.re)
- [compiler/src/middle_end/analyze_purity.re](compiler/src/middle_end/analyze_purity.re)
- [compiler/src/middle_end/analyze_tail_calls.re](compiler/src/middle_end/analyze_tail_calls.re)
- [compiler/src/middle_end/anf_helper.re](compiler/src/middle_end/anf_helper.re)
- [compiler/src/middle_end/anf_helper.rei](compiler/src/middle_end/anf_helper.rei)
- [compiler/src/middle_end/anf_iterator.re](compiler/src/middle_end/anf_iterator.re)
- [compiler/src/middle_end/anf_mapper.re](compiler/src/middle_end/anf_mapper.re)
- [compiler/src/middle_end/anf_utils.re](compiler/src/middle_end/anf_utils.re)
- [compiler/src/middle_end/anftree.re](compiler/src/middle_end/anftree.re)
- [compiler/src/middle_end/anftree.rei](compiler/src/middle_end/anftree.rei)
- [compiler/src/middle_end/linearize.re](compiler/src/middle_end/linearize.re)
- [compiler/src/parsing/ast_helper.re](compiler/src/parsing/ast_helper.re)
- [compiler/src/parsing/ast_helper.rei](compiler/src/parsing/ast_helper.rei)
- [compiler/src/parsing/ast_mapper.re](compiler/src/parsing/ast_mapper.re)
- [compiler/src/parsing/parsetree.re](compiler/src/parsing/parsetree.re)
- [compiler/src/parsing/well_formedness.re](compiler/src/parsing/well_formedness.re)
- [compiler/src/typed/translprim.re](compiler/src/typed/translprim.re)
- [compiler/src/typed/typecore.re](compiler/src/typed/typecore.re)
- [compiler/src/typed/typedtree.re](compiler/src/typed/typedtree.re)
- [compiler/src/typed/typedtree.rei](compiler/src/typed/typedtree.rei)
- [compiler/src/typed/typedtreeIter.re](compiler/src/typed/typedtreeIter.re)
- [compiler/src/typed/typedtreeMap.re](compiler/src/typed/typedtreeMap.re)
- [compiler/test/suites/chars.re](compiler/test/suites/chars.re)
- [docs/contributor/README.md](docs/contributor/README.md)
- [docs/contributor/data_representations.md](docs/contributor/data_representations.md)
- [grain_shorthand_color.png](grain_shorthand_color.png)

</details>



This page provides a high-level overview of the Grain programming language architecture, examining how its different components fit together. It explains the compilation pipeline from source code to WebAssembly, the memory model and type system, and how standard library components interact. For detailed information about specific compiler phases, see [Compiler Pipeline](#2.1) and for memory representation details, see [Memory Model and Type System](#2.2).

## Overview

Grain is a new programming language that compiles to WebAssembly (Wasm) via the Binaryen compiler infrastructure. The architecture consists of several key components:

```mermaid
graph TD
    User["User Code (.gr files)"] --> CLI["CLI (grain.js)"]
    CLI --> Compiler["Grain Compiler (grainc)"]
    Compiler --> Wasm["WebAssembly (.wasm)"]
    Wasm --> Runtime["Grain Runtime"]
    Compiler --> |uses| StandardLib["Standard Library"]
    
    subgraph "Core Components"
        Compiler
        StandardLib
        Runtime
    end
```

Sources: [README.md:21-23]()

## Compiler Pipeline

The compilation process transforms Grain source code through several intermediate representations before generating WebAssembly:

```mermaid
flowchart TD
    Source["Source Code"] --> Parser["Parsing"]
    Parser --> AST["AST/Parsetree"]
    AST --> TypeCheck["Type Checking"]
    TypeCheck --> TypedAST["Typed AST/Typedtree"]
    TypedAST --> Linearize["Linearization/ANF"]
    Linearize --> ANF["ANF IR"]
    ANF --> CodeGen["Code Generation"]
    CodeGen --> Mash["Mashtree IR"]
    Mash --> Emit["Emit WebAssembly"]
    Emit --> Wasm["WebAssembly Module"]
    
    ModuleRes["Module Resolution"] -.-> Parser
    ModuleRes -.-> TypeCheck
```

### Parsing

The parser reads Grain source code and produces a Parse Tree (Parsetree), which represents the syntactic structure of the program. During this phase, the compiler also performs well-formedness checks to ensure the code follows Grain's syntax rules.

The Parsetree definition is in [compiler/src/parsing/parsetree.re](), and well-formedness checks are performed in [compiler/src/parsing/well_formedness.re]().

### Type Checking

The type checker analyzes the Parse Tree, infers types for expressions, and produces a Typed Tree (Typedtree). This phase ensures type safety before proceeding to code generation. The type checker resolves identifiers, validates function applications, and enforces type constraints.

The type checking logic is implemented in [compiler/src/typed/typecore.re](), and the Typedtree is defined in [compiler/src/typed/typedtree.re]().

### Linearization/ANF

This phase transforms the Typed Tree into A-Normal Form (ANF), which is a representation where complex nested expressions are broken down into simpler, atomic operations. In ANF, each computation is given a name, making the evaluation order explicit and simplifying later compilation phases.

The ANF transformation is implemented in [compiler/src/middle_end/linearize.re](), and the ANF tree is defined in [compiler/src/middle_end/anftree.re]().

### Code Generation

The code generator translates the ANF Tree into Mashtree IR, which is a low-level intermediate representation closely aligned with WebAssembly's execution model. This phase handles memory allocation, function table creation, and other WebAssembly-specific concerns.

The translation to Mashtree is implemented in [compiler/src/codegen/transl_anf.re](), and the Mashtree IR is defined in [compiler/src/codegen/mashtree.re]().

### WebAssembly Emission

The final phase emits WebAssembly code from the Mashtree IR. This uses Binaryen for WebAssembly code generation and optimization.

Core WebAssembly emission logic is in [compiler/src/codegen/compcore.re]().

Sources: [compiler/src/middle_end/linearize.re:1-66](), [compiler/src/codegen/transl_anf.re:1-47](), [compiler/src/typed/typecore.re:1-44]()

## Memory Model and Type System

Grain uses a sophisticated memory model and type system that combines static typing with runtime type information:

```mermaid
flowchart LR
    subgraph "Memory Representation"
        Stack["Stack Values"]
        Heap["Heap Values"]
        
        Stack --> SimpleNumbers["Simple Numbers (0bxx1)"]
        Stack --> ShortValues["Short Values (0b010)"]
        Stack --> HeapPtrs["Heap Pointers (0b000)"]
        
        Heap --> Tuples["Tuples"]
        Heap --> Arrays["Arrays"]
        Heap --> Records["Records"]
        Heap --> ADTs["ADTs"]
        Heap --> Strings["Strings"]
        Heap --> BoxedNumbers["Boxed Numbers"]
    end
    
    subgraph "Type System"
        Static["Static Type Checking"]
        Runtime["Runtime Type Info"]
        
        Static --> Typed["Typed AST"]
        Runtime --> ToString["toString/print"]
        Runtime --> RefCount["Reference Counting GC"]
    end
```

### Value Tagging

Grain values are tagged to indicate their type at runtime. This enables generic operations like printing and equality comparison despite the language being statically typed. Values can be stored on the stack or heap:

#### Stack Values
- **Simple numbers (0bxx1)**: The lowest bit is 1, allowing 31 bits for the number value
- **Heap pointers (0b000)**: Point to heap-allocated values
- **Short values (0b010)**: For special values like booleans, void, etc.
- **Constants (0b110)**: For constant values

#### Heap Values
Each heap value starts with a tag indicating its type (tuple, array, string, record, ADT, etc.), followed by type-specific data.

### Memory Management

Grain uses reference counting for garbage collection. Each heap-allocated value has a reference count, and when this count reaches zero, the memory is reclaimed. The compiler inserts appropriate calls to `incRef` and `decRef` functions to maintain these reference counts.

Reference counting operations are defined in [compiler/src/codegen/compcore.re:70-206]().

Sources: [docs/contributor/data_representations.md:1-26](), [compiler/src/codegen/compcore.re:224-244]()

## Standard Library Organization

The Grain standard library provides built-in functionality organized into several categories:

```mermaid
graph TD
    subgraph "Base Types"
        Number["Number"]
        String["String"]
        Char["Char"]
        Boolean["Boolean"]
    end
    
    subgraph "Data Structures"
        Array["Array"]
        List["List"]
        Map["Map"]
        Set["Set"]
        Queue["Queue"]
        Stack["Stack"]
        Buffer["Buffer"]
        Bytes["Bytes"]
    end

    subgraph "System Interfaces"
        File["File"]
        Process["Process"]
        Random["Random"]
        Uri["Uri"]
    end

    subgraph "Core"
        Pervasives["Pervasives"]
    end
    
    Pervasives --> |imports| Number
    Pervasives --> |imports| String
    Pervasives --> |imports| Boolean
    
    Array --> |may use| Buffer
    List --> |may use| Array
    Map --> |uses| Hash
    Set --> |uses| Hash
    Queue --> |uses| Array
    Stack --> |uses| Array
    Buffer --> |uses| Bytes
    
    File --> |uses| Bytes
    Uri --> |uses| String
```

The standard library includes:

- **Core/Pervasives**: Base functionality automatically available in all programs
- **Base Types**: Numbers, strings, characters, and booleans
- **Data Structures**: Collection types like arrays, lists, maps, etc.
- **System Interfaces**: File I/O, process management, random number generation, etc.

## CLI and Tooling

The Grain CLI provides a unified interface to the various tools in the Grain ecosystem:

```mermaid
flowchart TD
    CLI["grain CLI (grain.js)"] --> Compile["grain compile"]
    CLI --> Run["grain run"]
    CLI --> Doc["grain doc"]
    CLI --> Format["grain format"]
    CLI --> LSP["grain lsp"]
    
    Compile --> Grainc["grainc executable"]
    Run --> Grainc
    Run --> WasmRuntime["WebAssembly Runtime"]
    Doc --> Graindoc["graindoc executable"]
    Format --> Grainformat["grainformat executable"]
    LSP --> Grainlsp["grainlsp executable"]
```

The CLI provides commands for:

- **compile**: Compile Grain source code to WebAssembly
- **run**: Compile and execute Grain programs
- **doc**: Generate documentation from Grain code
- **format**: Automatically format Grain source code
- **lsp**: Language Server Protocol for editor integration

Sources: [README.md:33-45]()

## Implementation Languages

Grain is primarily implemented in ReasonML/OCaml, with some JavaScript for the CLI and runtime components. The compiler follows a traditional structure with clear separation between front-end (parsing, type checking) and back-end (code generation) phases.

The build system uses npm for dependency management and provides commands for building the compiler, linking the CLI, and resetting the build.

Sources: [README.md:29-45]()

---

