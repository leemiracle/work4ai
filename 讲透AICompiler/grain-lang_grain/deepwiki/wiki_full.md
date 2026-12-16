# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [docs/contributor/README.md](docs/contributor/README.md)
- [docs/contributor/data_representations.md](docs/contributor/data_representations.md)
- [grain_shorthand_color.png](grain_shorthand_color.png)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This page provides a high-level introduction to the Grain programming language, its architecture, and core components. Grain is a modern, type-safe language that compiles to WebAssembly (Wasm), enabling it to run anywhere WebAssembly is supported.

## What is Grain?

Grain is a programming language that compiles to WebAssembly through Binaryen. The language aims to bring high-level language features and type safety to the WebAssembly ecosystem while maintaining performance and portability.

Key features include:
- Static typing with type inference
- Functional programming capabilities
- Comprehensive standard library
- First-class WebAssembly support
- Module system
- Memory safety through reference counting

Sources: [README.md:21-23](), [package.json:3-4]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Layer"
        User["User Grain Code (.gr files)"]
    end
    
    subgraph "Toolchain"
        CLI["CLI (grain.js)"]
        Compiler["Grain Compiler (grainc)"]
        Format["Formatter (grainformat)"]
        Doc["Documentation Generator (graindoc)"]
        LSP["Language Server (grainlsp)"]
    end
    
    subgraph "Runtime"
        Wasm["WebAssembly (.wasm)"]
        WasmRuntime["WebAssembly Runtime (Node/Browser)"]
    end
    
    subgraph "Dependencies"
        StdLib["Standard Library"]
        Binaryen["Binaryen"]
    end
    
    User --> CLI
    CLI --> Compiler
    CLI --> Format
    CLI --> Doc
    CLI --> LSP
    
    Compiler --> Wasm
    Compiler --> |uses| StdLib
    Compiler --> |uses| Binaryen
    
    Wasm --> WasmRuntime
```

Grain consists of several core components:

1. **CLI**: Command-line interface for compiling and running Grain programs
2. **Compiler**: Transforms Grain code into WebAssembly
3. **Standard Library**: Provides common functionality and data structures
4. **Tools**: Formatter, documentation generator, and LSP server

The workflow generally involves writing Grain code, compiling it to WebAssembly, and then running it in a WebAssembly runtime such as Node.js or a browser.

Sources: [cli/package.json:1-46](), [compiler/package.json:1-46](), [compiler/esy.json:1-74]()

## Compiler Pipeline

```mermaid
flowchart LR
    Source["Source Code (.gr)"] --> Parser["Parsing"]
    Parser --> AST["AST/Parsetree"]
    AST --> TypeCheck["Type Checking"]
    TypeCheck --> TypedAST["Typed AST"]
    TypedAST --> ANF["Linearization (ANF)"]
    ANF --> CodeGen["Code Generation"]
    CodeGen --> MashTree["Mashtree IR"]
    MashTree --> WasmModule["WebAssembly Module"]
    
    ModuleSystem["Module Resolution"] -.-> Parser
    ModuleSystem -.-> TypeCheck
```

The compiler transforms Grain source code through several intermediate representations:

1. **Parsing**: Converts source code into an Abstract Syntax Tree (AST)
2. **Type Checking**: Validates types and produces a typed AST
3. **ANF Conversion**: Transforms the AST into Administrative Normal Form (ANF), a simpler representation
4. **Code Generation**: Converts ANF to WebAssembly code via Mashtree IR
5. **WebAssembly Output**: Produces a final WebAssembly module

The module system handles dependencies between Grain files throughout the pipeline.

Sources: [compiler/dune-project:1-76]()

## Memory Model

Grain uses a unique memory model that combines stack and heap allocation with a tagging system to determine types at runtime.

```mermaid
flowchart TD
    subgraph "Memory Layout"
        Stack["Stack Values"]
        Heap["Heap Values"]
    end
    
    subgraph "Stack Tags"
        SimpleNumbers["Simple Numbers (0bxx1)"]
        ShortValues["Short Values (0b010)"]
        Pointers["Heap Pointers (0b000)"]
    end
    
    subgraph "Heap Structures"
        Tuples["Tuples"]
        Arrays["Arrays"]
        Records["Records"]
        ADTs["Algebraic Data Types"]
        Strings["Strings"]
        Bytes["Bytes"]
        BoxedNumbers["Boxed Numbers"]
    end
    
    Stack --> SimpleNumbers
    Stack --> ShortValues
    Stack --> Pointers
    
    Pointers --> Tuples
    Pointers --> Arrays
    Pointers --> Records
    Pointers --> ADTs
    Pointers --> Strings
    Pointers --> Bytes
    Pointers --> BoxedNumbers
```

Values in Grain can exist either on the stack or the heap:

- **Stack values** (32 bits) are either tagged primitive values or pointers to heap objects
- **Tagged values** reserve a few bits to indicate their type, allowing runtime type detection
- **Heap values** are more complex data structures laid out in memory with type information

This model enables efficient runtime operations while maintaining type safety.

Sources: [docs/contributor/data_representations.md:1-309]()

## Standard Library

```mermaid
flowchart TD
    subgraph "Pervasives"
        Core["Core Functionality"]
    end
    
    subgraph "Base Types"
        Number["Number"]
        String["String"]
        Char["Char"]
        Bool["Boolean"]
        Int32["Int32"]
        Int64["Int64"]
        Float32["Float32"]
        Float64["Float64"]
        Uint32["Uint32"]
        Uint64["Uint64"]
        Rational["Rational"]
        BigInt["BigInt"]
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
        Option["Option"]
        Result["Result"]
    end
    
    subgraph "System Interfaces"
        WASI["WASI"]
        File["File"]
        Process["Process"]
        Random["Random"]
        RegExp["RegExp"]
        Uri["Uri"]
    end
    
    Pervasives --> Core
    
    Core --> |uses| Number
    Core --> |uses| String
    Core --> |uses| Bool
    
    WASI --> File
    WASI --> Process
```

Grain's standard library provides a rich set of modules:

- **Core types**: Primitive types and operations
- **Collections**: Data structures like Array, List, Map, etc.
- **System interfaces**: File I/O, processes, and other system functionality
- **WASI modules**: WebAssembly System Interface compatibility

The standard library is organized as a collection of modules that can be imported into Grain programs. Recent versions have moved system modules under the WASI namespace for better organization.

Sources: [stdlib/package.json:1-50](), [stdlib/CHANGELOG.md:52-77]()

## CLI Tools

Grain provides several command-line tools for working with Grain programs:

| Command | Description |
|---------|-------------|
| `grain compile` | Compiles Grain code to WebAssembly |
| `grain run` | Compiles and executes a Grain program |
| `grain doc` | Generates documentation from doc comments |
| `grain format` | Formats Grain source code |
| `grain lsp` | Starts the Language Server Protocol server |

These tools facilitate the development workflow from writing code to documentation and deployment.

Sources: [cli/CHANGELOG.md:1-378]()

## Project Structure

The Grain project is organized as a monorepo with several key components:

| Component | Purpose |
|-----------|---------|
| `/cli` | Command-line interface |
| `/compiler` | Core language compiler |
| `/stdlib` | Standard library |
| `/docs` | Documentation |

The project uses npm for package management and builds native executables using OCaml/Reason through esy.

Sources: [package.json:1-23]()

## Contributing to Grain

Grain is an open-source project that welcomes contributions. The development workflow typically involves:

1. Setting up the development environment
2. Making changes to the relevant component
3. Running tests
4. Submitting a pull request

For more details on contributing, see the [Development Guide](#5).

Sources: [CONTRIBUTING.md:1-54]()

## Conclusion

Grain is a modern language designed for WebAssembly with a focus on type safety, expressiveness, and performance. Its architecture combines a robust compiler, comprehensive standard library, and tooling to provide a complete development experience.

For more detailed information about specific components, see the following wiki pages:
- [Architecture](#2) - Deeper dive into Grain's architecture
- [Compiler Pipeline](#2.1) - Details of the compilation process
- [Memory Model and Type System](#2.2) - How memory and types work in Grain
- [Standard Library](#3) - Overview of the standard library modules

---

# Page: Architecture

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

# Page: Compiler Pipeline

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [compiler/src/codegen/compcore.re](compiler/src/codegen/compcore.re)
- [compiler/src/codegen/emitmod.re](compiler/src/codegen/emitmod.re)
- [compiler/src/codegen/mashtree.re](compiler/src/codegen/mashtree.re)
- [compiler/src/codegen/transl_anf.re](compiler/src/codegen/transl_anf.re)
- [compiler/src/compile.re](compiler/src/compile.re)
- [compiler/src/compile.rei](compiler/src/compile.rei)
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
- [compiler/src/parsing/driver.re](compiler/src/parsing/driver.re)
- [compiler/src/parsing/driver.rei](compiler/src/parsing/driver.rei)
- [compiler/src/parsing/lexer.re](compiler/src/parsing/lexer.re)
- [compiler/src/parsing/parser.messages](compiler/src/parsing/parser.messages)
- [compiler/src/parsing/parser.mly](compiler/src/parsing/parser.mly)
- [compiler/src/parsing/parsetree.re](compiler/src/parsing/parsetree.re)
- [compiler/src/parsing/well_formedness.re](compiler/src/parsing/well_formedness.re)
- [compiler/src/parsing/wrapped_lexer.re](compiler/src/parsing/wrapped_lexer.re)
- [compiler/src/typed/dependency_graph.re](compiler/src/typed/dependency_graph.re)
- [compiler/src/typed/dependency_graph.rei](compiler/src/typed/dependency_graph.rei)
- [compiler/src/typed/module_resolution.re](compiler/src/typed/module_resolution.re)
- [compiler/src/typed/module_resolution.rei](compiler/src/typed/module_resolution.rei)
- [compiler/src/typed/translprim.re](compiler/src/typed/translprim.re)
- [compiler/src/typed/typecore.re](compiler/src/typed/typecore.re)
- [compiler/src/typed/typedtree.re](compiler/src/typed/typedtree.re)
- [compiler/src/typed/typedtree.rei](compiler/src/typed/typedtree.rei)
- [compiler/src/typed/typedtreeIter.re](compiler/src/typed/typedtreeIter.re)
- [compiler/src/typed/typedtreeMap.re](compiler/src/typed/typedtreeMap.re)
- [compiler/src/utils/filepath.re](compiler/src/utils/filepath.re)
- [compiler/src/utils/hacks.js](compiler/src/utils/hacks.js)
- [compiler/test/TestFramework.re](compiler/test/TestFramework.re)
- [compiler/test/__snapshots__/pattern_matching.e17bcd61.0.snapshot](compiler/test/__snapshots__/pattern_matching.e17bcd61.0.snapshot)
- [compiler/test/grainfmt/comments.expected.gr](compiler/test/grainfmt/comments.expected.gr)
- [compiler/test/grainfmt/comments.input.gr](compiler/test/grainfmt/comments.input.gr)
- [compiler/test/grainfmt/for_loops.expected.gr](compiler/test/grainfmt/for_loops.expected.gr)
- [compiler/test/grainfmt/for_loops.input.gr](compiler/test/grainfmt/for_loops.input.gr)
- [compiler/test/grainfmt/while_loops.expected.gr](compiler/test/grainfmt/while_loops.expected.gr)
- [compiler/test/grainfmt/while_loops.input.gr](compiler/test/grainfmt/while_loops.input.gr)
- [compiler/test/runner.re](compiler/test/runner.re)
- [compiler/test/runtime/numbers.test.gr](compiler/test/runtime/numbers.test.gr)
- [compiler/test/suites/chars.re](compiler/test/suites/chars.re)
- [compiler/test/suites/parsing.re](compiler/test/suites/parsing.re)
- [compiler/test/suites/runtime.re](compiler/test/suites/runtime.re)

</details>



This document describes the Grain compiler pipeline, which is the series of transformations that Grain source code undergoes from parsing to WebAssembly code generation. Understanding this pipeline is essential for contributors who want to modify the compiler or implement new language features.

For information about the memory model and type system, see [Memory Model and Type System](#2.2).

## Overview

The Grain compiler transforms Grain source code (`.gr` files) into WebAssembly binaries (`.wasm` files) through a series of well-defined stages. Each stage transforms the program representation into a more specific form, gradually moving from a high-level syntax tree to low-level WebAssembly instructions.

```mermaid
flowchart TD
    Source["Source Code (.gr)"] --> Parser["Parsing"]
    Parser --> AST["Parsetree"]
    AST --> WellForm["Well-formedness Checking"]
    WellForm --> TypeCheck["Type Checking"]
    TypeCheck --> TypedAST["Typedtree"]
    TypedAST --> Linearize["Linearization (ANF)"]
    Linearize --> ANF["Anftree (ANF IR)"]
    ANF --> Optimize["Optimization"]
    Optimize --> Mash["Code Generation"]
    Mash --> Mashtree["Mashtree IR"]
    Mashtree --> Emit["WebAssembly Emission"]
    Emit --> Wasm["WebAssembly Module"]
    
    ModuleRes["Module Resolution"] -.-> Parser
    ModuleRes -.-> TypeCheck
```

Sources: [compiler/src/compile.re:1-59](). [compiler/src/compile.re:60-179]().

## Compilation States

The Grain compiler defines distinct compilation states that track the progression of a program through the pipeline:

```mermaid
classDiagram
    class compilation_state_desc {
        Initial(input_source)
        Parsed(Parsetree.parsed_program)
        WellFormed(Parsetree.parsed_program)
        TypeChecked(Typedtree.typed_program)
        TypedWellFormed(Typedtree.typed_program)
        Linearized(Anftree.anf_program)
        Optimized(Anftree.anf_program)
        Mashed(Mashtree.mash_program)
        ObjectEmitted
    }
    
    class compilation_state {
        cstate_desc: compilation_state_desc
        cstate_filename: option(string)
        cstate_object_outfile: option(string)
        cstate_wasm_outfile: option(string)
    }
```

Sources: [compiler/src/compile.re:8-28]().

## Parsing

The parsing phase converts Grain source code into a structured representation called the Parsetree.

### Lexing

The lexer (implemented in `lexer.re`) converts source text into a stream of tokens, recognizing keywords, identifiers, literals, and operators.

### Parsing

The parser (implemented in `parser.mly`) consumes tokens from the lexer and builds a parse tree according to Grain's grammar rules. The parser is generated using Menhir, an OCaml parser generator.

```mermaid
flowchart TD
    Source["Source Text"] --> Lexer["Lexer (lexer.re)"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Parser (parser.mly)"]
    Parser --> Parsetree["Parsetree"]
    
    subgraph "Parsetree Structure"
        Module["Module Declaration"]
        Toplevel["Toplevel Statements"]
        Exprs["Expressions"]
        Patterns["Patterns"]
        Types["Type Declarations"]
    end
    
    Parsetree --> Module
    Parsetree --> Toplevel
    Toplevel --> Exprs
    Toplevel --> Patterns
    Toplevel --> Types
```

Sources: [compiler/src/parsing/parser.mly:1-112](). [compiler/src/parsing/lexer.re:1-20](). [compiler/src/parsing/parsetree.re:1-50]().

### Well-formedness Checking

The well-formedness checker (in `well_formedness.re`) validates the parsed program for syntax-level errors that aren't captured by the grammar alone:

- Malformed string literals
- Empty record patterns
- Valid let-rec bindings (only functions can be recursive)
- No mutable recursive bindings
- Valid rational numbers (no zero denominators)
- Attribute usage validation
- Loop control statements in appropriate contexts
- Return statements in function bodies only

This phase doesn't transform the tree; it either succeeds or raises an error.

Sources: [compiler/src/parsing/well_formedness.re:1-100](). [compiler/src/parsing/well_formedness.re:101-200]().

## Type Checking

The type checking phase transforms the Parsetree into a Typedtree, where every node is annotated with its type.

### Overview

Type checking performs several tasks:
1. Name resolution: Linking identifiers to their definitions
2. Type inference: Determining types where not explicitly specified
3. Type checking: Ensuring operations are valid for their operand types
4. Exhaustiveness checking: Verifying pattern matches cover all cases

```mermaid
flowchart TD
    Parsetree["Parsetree"] --> EnvSetup["Environment Setup"]
    EnvSetup --> TypeCore["Type Checker (typecore.re)"]
    TypeCore --> Typedtree["Typedtree"]
    
    subgraph "Type Checking Components"
        Unifier["Type Unification"]
        Inference["Type Inference"]
        PatternCheck["Pattern Type Checking"]
        ExhaustCheck["Exhaustiveness Checking"]
    end
    
    TypeCore --> Unifier
    TypeCore --> Inference
    TypeCore --> PatternCheck
    TypeCore --> ExhaustCheck
    
    Env["Environment (Env)"] -.-> TypeCore
    RecordTypes["Concrete Record Types"] -.-> TypeCore
    VariantTypes["Variant Definitions"] -.-> TypeCore
```

Sources: [compiler/src/typed/typecore.re:1-100](). [compiler/src/typed/typedtree.re:1-50](). [compiler/src/typed/typedtree.rei:1-50]().

### Key Type Checking Functions

The main type checking functions in `typecore.re` are:
- `type_expr`: Type checks an expression in the given environment
- `type_expect`: Type checks an expression against an expected type
- `type_pat`: Type checks a pattern, building a pattern-matching environment

These functions recursively traverse the parse tree, type checking each construct and building the typed tree.

### Type Errors

Type errors occur when operations are applied to incompatible types. Common errors include:
- Applying a non-function
- Type mismatch in function arguments
- Incompatible types in binary operations
- Missing or extra record fields

Sources: [compiler/src/typed/typecore.re:700-800](). [compiler/src/typed/typecore.re:450-550]().

## Linearization (ANF Transformation)

Linearization transforms the Typedtree into Administrative Normal Form (ANF), a representation where:
- Each computation performs exactly one operation
- Arguments to functions are simple (variables or constants)
- Control flow is made explicit
- Complex expressions are broken down into sequences of simpler ones

```mermaid
flowchart TD
    Typedtree["Typedtree"] --> Linearize["Linearize (linearize.re)"]
    Linearize --> ANF["Anftree (ANF)"]
    
    subgraph "ANF Structure"
        Comp["Computations (comp)"]
        Imm["Immediates (imm)"]
        Binds["Bindings"]
        AExp["ANF Expressions (anf_expression)"]
    end
    
    ANF --> Comp
    ANF --> Imm
    ANF --> Binds
    ANF --> AExp
    
    Comp --> CompImm["Immediate"]
    Comp --> CompPrim["Primitives"]
    Comp --> CompApply["Function Application"]
    Comp --> CompIf["Conditionals"]
    
    Imm --> ImmId["Identifiers"]
    Imm --> ImmConst["Constants"]
```

Sources: [compiler/src/middle_end/linearize.re:1-100](). [compiler/src/middle_end/anftree.re:1-50](). [compiler/src/middle_end/anftree.rei:1-50]().

### ANF Transformation Process

The linearization process transforms each Typedtree expression into ANF by:
1. Breaking complex expressions into sequences of bindings
2. Naming intermediate results
3. Flattening nested expressions
4. Converting pattern matching into simpler control flow

Example transformation:
```
// Original expression (pseudo-Grain)
let result = f(g(x) + 1, h(y))

// After ANF transformation (pseudo-ANF)
let tmp1 = g(x)
let tmp2 = tmp1 + 1
let tmp3 = h(y)
let result = f(tmp2, tmp3)
```

Sources: [compiler/src/middle_end/linearize.re:388-500](). [compiler/src/middle_end/linearize.re:600-700]().

## Optimization

The optimization phase transforms the ANF representation to improve runtime performance. Optimizations include:

- Dead code elimination
- Constant folding and propagation
- Inlining small functions
- Loop optimizations
- Tail call optimization

Analysis passes, such as purity analysis (`analyze_purity.re`), support these optimizations by identifying functions without side effects.

Sources: [compiler/src/middle_end/analyze_purity.re:1-20]().

## Code Generation

The code generation phase transforms the optimized ANF into WebAssembly code.

### ANF to Mashtree

First, ANF is translated to Mashtree, a lower-level IR closer to WebAssembly:

```mermaid
flowchart TD
    ANF["Anftree (ANF)"] --> TranslANF["Transl_anf (transl_anf.re)"]
    TranslANF --> Mashtree["Mashtree IR"]
    
    subgraph "Mashtree Components"
        MInstr["Instructions"]
        MBlock["Blocks"]
        MBinding["Bindings"]
        MFunction["Function Definitions"]
        MGlobal["Global Definitions"]
    end
    
    Mashtree --> MInstr
    Mashtree --> MBlock
    Mashtree --> MBinding
    Mashtree --> MFunction
    Mashtree --> MGlobal
    
    MInstr --> MILoad["Memory Load"]
    MInstr --> MIStore["Memory Store"]
    MInstr --> MICall["Function Call"]
    MInstr --> MIReturn["Return"]
    MInstr --> MIConditional["Conditional Branching"]
```

Sources: [compiler/src/codegen/transl_anf.re:1-100](). [compiler/src/codegen/mashtree.re:1-100]().

### Mashtree to WebAssembly

The final step translates Mashtree to WebAssembly instructions using the Binaryen library, which handles:
- Generating WebAssembly instructions
- Memory management operations
- Function definitions and calls
- Module structure

```mermaid
flowchart TD
    Mashtree["Mashtree IR"] --> CompCore["CompCore (compcore.re)"]
    CompCore --> Binaryen["Binaryen API"]
    Binaryen --> Wasm["WebAssembly Module"]
    
    subgraph "WebAssembly Generation"
        Memory["Memory Management"]
        Functions["Function Definitions"]
        Imports["Imports"]
        Exports["Exports"]
        Instructions["WebAssembly Instructions"]
    end
    
    CompCore --> Memory
    CompCore --> Functions
    CompCore --> Imports
    CompCore --> Exports
    CompCore --> Instructions
```

Sources: [compiler/src/codegen/compcore.re:1-100](). [compiler/src/codegen/compcore.re:101-200]().

### Memory Management

The code generator handles Grain's memory model, including:
- Heap object allocation
- Reference counting for managed values
- Value tagging for differentiating types at runtime
- Garbage collection integration

Sources: [compiler/src/codegen/compcore.re:600-700](). [compiler/src/codegen/compcore.re:700-800]().

## The Complete Pipeline

The compilation process is orchestrated by the functions in `compile.re`, which:
1. Apply each transformation in sequence
2. Handle module resolution and dependencies
3. Manage compilation errors
4. Output object files or final WebAssembly modules

```mermaid
flowchart TD
    Source["Source Code (.gr)"] --> Module["Module Resolution"]
    Module --> Parser["Parsing"]
    Parser --> WellForm["Well-formedness Check"]
    WellForm --> TypeCheck["Type Checking"]
    TypeCheck --> TypedWellForm["Typed Well-formedness Check"]
    TypedWellForm --> Linearize["Linearization (ANF)"]
    Linearize --> Optimize["Optimization"]
    Optimize --> CodeGen["Code Generation"]
    CodeGen --> ObjectFile["Object File (.gro)"]
    
    Dependencies["Module Dependencies"] -.-> Module
    ObjectFile --> Linker["Linker"]
    Dependencies -.-> Linker
    Linker --> WasmFile["WebAssembly Module (.wasm)"]
```

Sources: [compiler/src/compile.re:180-280](). [compiler/test/runner.re:1-100]().

## Running the Compiler

The `runner.re` file in the test directory shows how the compiler is invoked programmatically:

```ocaml
let compile = (~config_fn=?, ~hook=?, ~link=false, name, prog) => {
  // Reset compiler state
  reset_compiler_state();
  
  // Process the code through the pipeline
  let cstate = compile_string(~hook?, ~name, ~outfile=main_object, prog);
  
  // Link if requested
  if (link) {
    let dependencies = Module_resolution.get_dependencies();
    Grain.Link.link(~main_object, ~outfile, dependencies);
  };
  
  cstate;
};
```

Sources: [compiler/test/runner.re:50-110]().

## Pipeline Hooks

The compiler allows inserting hooks to stop compilation at specific stages:

- `stop_after_parsing`: Stop after parsing
- `stop_after_well_formed`: Stop after well-formedness check
- `stop_after_typed`: Stop after type checking
- `stop_after_typed_well_formed`: Stop after typed well-formedness check
- `stop_after_linearized`: Stop after ANF transformation
- `stop_after_optimization`: Stop after optimization
- `stop_after_object_emitted`: Stop after object file generation

These hooks are useful for examining intermediate representations and for testing specific compiler stages.

Sources: [compiler/test/runner.re:175-185]().

---

# Page: Memory Model and Type System

# Memory Model and Type System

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
- [compiler/src/typed/translprim.re](compiler/src/typed/translprim.re)
- [docs/contributor/README.md](docs/contributor/README.md)
- [docs/contributor/data_representations.md](docs/contributor/data_representations.md)
- [grain_shorthand_color.png](grain_shorthand_color.png)
- [stdlib/pervasives.gr](stdlib/pervasives.gr)

</details>



This document explains how Grain represents values in memory and how its type system works. These fundamental systems underpin Grain's ability to provide memory safety, performance, and runtime type information.

## Memory Model Overview

Grain uses a hybrid memory model where values can be stored either on the stack or on the heap. Values are tagged to allow runtime type detection while maintaining efficiency.

```mermaid
flowchart LR
    subgraph "Memory Representation"
        Stack["Stack Values"]
        Heap["Heap Values"]
        
        Stack --> SimpleNumbers["Simple Numbers (0bxx1)"]
        Stack --> ShortValues["Short Values (0b010)"]
        Stack --> PointerValues["Heap Pointers (0b000)"]
        Stack --> Constants["Constants (0b110)"]
        
        Heap --> Tuples["Tuples"]
        Heap --> Arrays["Arrays"]
        Heap --> Records["Records"]
        Heap --> ADTs["ADTs/Variants"]
        Heap --> Strings["Strings"]
        Heap --> BoxedNumbers["Boxed Numbers"]
        Heap --> Closures["Closures"]
    end
```

Sources: [docs/contributor/data_representations.md](), [compiler/src/codegen/value_tags.re]()

### Value Tagging

Grain uses the last bits of 32-bit values to determine their type. This tag mechanism allows the runtime to distinguish between different types of values, which enables generic operations like printing and equality comparisons.

```mermaid
flowchart TD
    subgraph "Value Tagging System"
        Value["32-bit Value"]
        Value --> Tag["Last 3 bits (Tag)"]
        Value --> Data["Remaining bits (Data)"]
        
        Tag --> SimpleNumber["0bxx1: Simple Number"]
        Tag --> Pointer["0b000: Pointer to Heap"]
        Tag --> ShortValue["0b010: Short Value"]
        Tag --> Reserved["0b100: Reserved"]
        Tag --> Constant["0b110: Constants"]
        
        ShortValue --> ShortTypes["5-bit Subtype Tag"]
        ShortTypes --> Char["0b00000: Char"]
        ShortTypes --> Int8["0b00001: Int8"]
        ShortTypes --> Int16["0b00010: Int16"]
        ShortTypes --> Uint8["0b00011: Uint8"]
        ShortTypes --> Uint16["0b00100: Uint16"]
    end
```

Sources: [docs/contributor/data_representations.md](), [compiler/src/codegen/compcore.re:225-245]()

## Stack-Allocated Values

Stack-allocated values in Grain include simple numbers, short values (characters and small integers), and constants (like booleans and void).

### Simple Numbers

Simple numbers use a 31-bit signed integer representation, with the last bit set to 1 to indicate it's a simple number. This allows for integer values between -1,073,741,824 and 1,073,741,823.

```mermaid
flowchart LR
    subgraph "Simple Number Representation"
        Value["32-bit Stack Value"]
        Value --> NumberBits["31 bits (Number value)"]
        Value --> TagBit["1 bit (Tag=1)"]
    end
```

Sources: [docs/contributor/data_representations.md:29-33](), [compiler/src/codegen/compcore.re:223-244]()

### Short Values

Short values include characters, 8-bit integers, and 16-bit integers. They use the tag `0b010` with an additional 5-bit subtype tag to distinguish between different short value types.

```mermaid
flowchart LR
    subgraph "Short Value Representation"
        Value["32-bit Stack Value"]
        Value --> DataBits["24 bits (Data)"]
        Value --> SubtypeBits["5 bits (Subtype)"]
        Value --> TagBits["3 bits (Tag=010)"]
    end
```

Sources: [docs/contributor/data_representations.md:38-61]()

### Encoding/Decoding Operations

The compiler includes functions for tagging and untagging numbers and other values:

- `tag_number`: Shifts a number left by 1 bit and sets the last bit to 1
- `untag_number`: Shifts a number right by 1 bit to recover the original value
- `encode_bool`: Encodes a boolean value as a constant
- `decode_bool`: Decodes a boolean value from its constant representation

Sources: [compiler/src/codegen/compcore.re:223-266]()

## Heap-Allocated Values

Heap-allocated values in Grain include complex data structures such as tuples, arrays, records, ADTs (algebraic data types), strings, and boxed numbers.

### Common Heap Structure

Most heap-allocated values begin with a header that includes a value tag and type-specific metadata:

```mermaid
flowchart LR
    subgraph "Heap Value Header Structure"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        Metadata["Type-specific Metadata"]
        Data["Actual Data..."]
        
        ValueTag --> Metadata
        Metadata --> Data
    end
```

Sources: [docs/contributor/data_representations.md:65-78]()

### Tuples

Tuples store a sequence of values with a fixed length:

```mermaid
flowchart LR
    subgraph "Tuple Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        Length["Length (32 bits)"]
        Element0["Element 0 (32 bits)"]
        Element1["Element 1 (32 bits)"]
        ElementN["... (32 bits)"]
        
        ValueTag --> Length
        Length --> Element0
        Element0 --> Element1
        Element1 --> ElementN
    end
```

Sources: [docs/contributor/data_representations.md:65-78](), [compiler/src/codegen/compcore.re:834-845]()

### Arrays

Arrays are similar to tuples but are mutable:

```mermaid
flowchart LR
    subgraph "Array Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        Length["Length (32 bits)"]
        Element0["Element 0 (32 bits)"]
        Element1["Element 1 (32 bits)"]
        ElementN["... (32 bits)"]
        
        ValueTag --> Length
        Length --> Element0
        Element0 --> Element1
        Element1 --> ElementN
    end
```

Sources: [docs/contributor/data_representations.md:84-93](), [compiler/src/codegen/compcore.re:911-1101]()

### Records

Records include additional type information to enable field access and printing:

```mermaid
flowchart LR
    subgraph "Record Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        TypeHash["Type Hash (32 bits)"]
        TypeTag["Type Tag (32 bits)"]
        Length["Length (32 bits)"]
        Field0["Field 0 (32 bits)"]
        FieldN["... (32 bits)"]
        
        ValueTag --> TypeHash
        TypeHash --> TypeTag
        TypeTag --> Length
        Length --> Field0
        Field0 --> FieldN
    end
```

Sources: [docs/contributor/data_representations.md:98-107](), [compiler/src/codegen/compcore.re:1118-1158]()

### Algebraic Data Types (ADTs)

ADTs (including variants and enums) store variant information along with their contents:

```mermaid
flowchart LR
    subgraph "ADT Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        TypeHash["Type Hash (32 bits)"]
        TypeTag["Type Tag (32 bits)"]
        VariantTag["Variant Tag (32 bits)"]
        Arity["Arity (32 bits)"]
        Value0["Value 0 (32 bits)"]
        ValueN["... (32 bits)"]
        
        ValueTag --> TypeHash
        TypeHash --> TypeTag
        TypeTag --> VariantTag
        VariantTag --> Arity
        Arity --> Value0
        Value0 --> ValueN
    end
```

Sources: [docs/contributor/data_representations.md:114-124](), [compiler/src/codegen/compcore.re:745-796]()

### Strings and Bytes

Strings and Bytes are stored as 8-bit chunks rather than 32-bit values:

```mermaid
flowchart LR
    subgraph "String/Bytes Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        Size["Size (32 bits)"]
        Byte0["Byte 0 (8 bits)"]
        Byte1["Byte 1 (8 bits)"]
        ByteN["... (8 bits)"]
        
        ValueTag --> Size
        Size --> Byte0
        Byte0 --> Byte1
        Byte1 --> ByteN
    end
```

Sources: [docs/contributor/data_representations.md:152-187]()

### Closures (Lambdas)

Closures store the function pointer and any captured variables:

```mermaid
flowchart LR
    subgraph "Closure Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        Arity["Arity (32 bits)"]
        FuncPtr["WASM Function Ptr (32 bits)"]
        Size["Size (32 bits)"]
        Var0["Captured Var 0 (32 bits)"]
        VarN["... (32 bits)"]
        
        ValueTag --> Arity
        Arity --> FuncPtr
        FuncPtr --> Size
        Size --> Var0
        Var0 --> VarN
    end
```

Sources: [docs/contributor/data_representations.md:134-146](), [compiler/src/codegen/compcore.re:1162-1181](), [compiler/src/middle_end/transl_anf.re:235-268]()

### Boxed Numbers

Larger numbers that don't fit in 31 bits are boxed on the heap:

```mermaid
flowchart LR
    subgraph "Boxed Number Memory Layout"
        direction LR
        ValueTag["Value Tag (32 bits)"]
        BoxedType["Boxed Number Tag (32 bits)"]
        Payload["Type-specific Payload"]
        
        ValueTag --> BoxedType
        BoxedType --> Payload
    end
```

Sources: [docs/contributor/data_representations.md:196-255]()

## Memory Management

Grain uses reference counting for memory management, with functions to handle memory allocation and reference counting:

- `heap_allocate`: Allocates a specified number of words on the heap
- `call_malloc`: Calls the memory allocator function
- `call_incref`: Increments the reference count of a heap object
- `call_decref`: Decrements the reference count of a heap object

For managed types (heap-allocated values), the compiler automatically inserts reference counting operations when values are assigned, passed to functions, or stored in data structures.

Sources: [compiler/src/codegen/compcore.re:67-206](), [compiler/src/codegen/compcore.re:297-302](), [compiler/src/codegen/compcore.re:630-743]()

## Type System

Grain has a static type system that verifies type correctness at compile time, while also maintaining runtime type information to support features like generic printing, equality checking, and pattern matching.

```mermaid
flowchart TD
    subgraph "Type System Architecture"
        Static["Static Type Checking"]
        Runtime["Runtime Type Info"]
        
        Static --> Typed["Typed AST"]
        Static --> TypeErrors["Compile-time Type Errors"]
        
        Runtime --> Printing["toString/Print"]
        Runtime --> Equality["Equality (==)"]
        Runtime --> PatternMatch["Pattern Matching"]
        Runtime --> GC["Reference Counting"]
    end
```

Sources: [compiler/src/typed/translprim.re](), [compiler/src/middle_end/anftree.re](), [stdlib/pervasives.gr:43-44]()

### Static Type Checking

The type checker ensures type safety at compile time, preventing many runtime errors. The type system maps to the ANF (A-Normal Form) intermediate representation that tracks allocation types:

```mermaid
flowchart LR
    subgraph "Allocation Types"
        AllocType["allocation_type"]
        AllocType --> Managed["Managed (Heap allocated)"]
        AllocType --> Unmanaged["Unmanaged (Raw WebAssembly values)"]
        
        Unmanaged --> WasmI32["WasmI32"]
        Unmanaged --> WasmI64["WasmI64"]
        Unmanaged --> WasmF32["WasmF32"]
        Unmanaged --> WasmF64["WasmF64"]
    end
```

Sources: [compiler/src/middle_end/anftree.re:125-130](), [compiler/src/middle_end/anftree.re:311-386](), [compiler/src/middle_end/anf_helper.re]()

### Mapping Between Runtime and Static Types

The compiler assigns allocation types to expressions in the ANF intermediate representation, which determines:

1. Whether the value should be reference-counted (managed)
2. Which WebAssembly type should be used for unmanaged values
3. How to perform operations on the value (with or without tags)

Sources: [compiler/src/middle_end/anftree.re:286-387](), [compiler/src/codegen/compcore.re:290-302]()

### Runtime Type Operations

The runtime type system enables operations like:

- **Generic Equality**: Implemented via the `equal` function, which can compare any two values
- **Generic Printing**: Using the `toString` function to convert any value to a string
- **Pattern Matching**: Implemented with runtime type checks to match values against patterns

Sources: [compiler/src/codegen/compcore.re:73-78](), [compiler/src/codegen/compcore.re:207-221](), [stdlib/pervasives.gr:16-17]()

## Value Manipulation

The compiler generates code for various operations on values, including:

### Memory Operations

- Allocation of values on the heap
- Reading from and writing to memory
- Reference counting operations

Sources: [compiler/src/codegen/compcore.re:630-743]()

### Data Structure Operations

- Tuple creation and access
- Array operations (get, set, length)
- Record field access and update
- ADT variant construction and pattern matching

Sources: [compiler/src/codegen/compcore.re:745-1158]()

### Function Calls

- Direct function calls for known functions
- Indirect function calls through closures
- Tail-call optimizations for recursive functions

Sources: [compiler/src/codegen/compcore.re:1197-1271](), [compiler/src/middle_end/analyze_tail_calls.re]()

## Integration with WebAssembly

Grain compiles to WebAssembly, mapping its memory model and type system to WebAssembly's simpler type system:

- Managed values are represented as WebAssembly `i32` values
- Unmanaged numeric types map directly to WebAssembly's numeric types
- Heap memory is allocated in WebAssembly's linear memory

Sources: [compiler/src/middle_end/anftree.re:125-130](), [compiler/src/codegen/compcore.re:67-78]()

## Conclusion

Grain's memory model and type system provide a balance between performance and safety. The tagging scheme enables runtime type information while keeping simple values efficient, and the static type system prevents many errors at compile time. The combination of stack and heap allocation with reference counting allows for efficient memory usage while maintaining safety.

---

# Page: Pattern Matching

# Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/middle_end/matchcomp.re](compiler/src/middle_end/matchcomp.re)
- [compiler/src/parsing/asttypes.re](compiler/src/parsing/asttypes.re)
- [compiler/src/typed/parmatch.re](compiler/src/typed/parmatch.re)
- [compiler/src/typed/printpat.re](compiler/src/typed/printpat.re)
- [compiler/test/input/counter-box.gr](compiler/test/input/counter-box.gr)
- [compiler/test/input/counter-mut.gr](compiler/test/input/counter-mut.gr)
- [compiler/test/input/mixedPatternMatching.gr](compiler/test/input/mixedPatternMatching.gr)
- [compiler/test/stdlib/array.test.gr](compiler/test/stdlib/array.test.gr)
- [compiler/test/stdlib/list.test.gr](compiler/test/stdlib/list.test.gr)
- [compiler/test/suites/pattern_matching.re](compiler/test/suites/pattern_matching.re)
- [stdlib/array.gr](stdlib/array.gr)
- [stdlib/array.md](stdlib/array.md)
- [stdlib/list.gr](stdlib/list.gr)
- [stdlib/list.md](stdlib/list.md)

</details>



This document explains the pattern matching feature in the Grain programming language, covering both the syntax available to Grain programmers and the internal implementation details in the compiler. Pattern matching is a powerful control flow mechanism that enables expressing complex conditional logic based on the structure and values of data.

## Overview

Pattern matching in Grain serves as a primary mechanism for:
1. Destructuring data structures 
2. Controlling program flow based on data shapes
3. Extracting values from complex data types
4. Ensuring exhaustiveness in handling different cases

The Grain compiler implements pattern matching through a sophisticated compilation process that transforms high-level pattern matching expressions into efficient decision trees.

## Pattern Matching Syntax

Grain supports various pattern types to match against different kinds of data:

### Basic Patterns

- **Variable patterns**: Bind matched values to variables
- **Wildcard patterns**: Match any value with `_` 
- **Constant patterns**: Match literal values like numbers, strings, and booleans
- **Or patterns**: Match multiple patterns with `|`

### Structural Patterns

- **Tuple patterns**: Match tuple structures `(a, b, c)`
- **Record patterns**: Match record fields `{ foo, bar }`
- **Array patterns**: Match arrays `[> a, b, c]`
- **List patterns**: Match lists `[head, ...tail]`
- **ADT patterns**: Match enum variants

### Guarded Patterns

Patterns can be guarded with a `when` clause that contains an additional condition.

```
match (value) {
  pattern when condition => expression,
  _ => defaultExpression
}
```

Sources:
- [compiler/src/typed/parmatch.re:125-209]()
- [compiler/test/suites/pattern_matching.re:19-142]()
- [compiler/test/suites/pattern_matching.re:131-221]()

## Pattern Matching Compilation Pipeline

```mermaid
flowchart TD
    A["Match Expression"] --> B["Pattern Matrix Analysis"]
    B --> C["Exhaustiveness Checking"]
    C --> D["Decision Tree Generation"]
    D --> E["ANF Translation"]
    E --> F["Code Generation"]
    
    subgraph "parmatch.re"
    B
    C
    end
    
    subgraph "matchcomp.re"
    D
    end
```

The pattern matching process follows these steps:

1. The compiler analyzes the pattern matching expression and creates a pattern matrix
2. Exhaustiveness checking ensures all possible input values are covered
3. The pattern matrix is compiled into an optimized decision tree
4. The decision tree is translated to ANF (A-normal form)
5. Finally, the ANF is compiled to WebAssembly

Sources:
- [compiler/src/typed/parmatch.re]()
- [compiler/src/middle_end/matchcomp.re:1-95]()

## Decision Tree Structure

```mermaid
flowchart TD
    A["Decision Tree"] --> B["Leaf"]
    A --> C["Guard"]
    A --> D["Conditional"]
    A --> E["Fail"]
    A --> F["Switch"]
    A --> G["Swap"]
    A --> H["Explode"]
    
    B["Leaf: Successful match with action"]
    C["Guard: Pattern with condition"]
    D["Conditional: Equality check"]
    E["Fail: No match found"]
    F["Switch: Multi-way branch"]
    G["Swap: Reorder values"]
    H["Explode: Expand structure"]
```

The decision tree is a data structure that represents the runtime evaluation of pattern matching. Each node in the tree represents a decision or action:

- **Leaf**: Represents a successful match, indicating which branch to execute
- **Guard**: Represents a guarded pattern with a conditional expression
- **Conditional**: Performs equality checks on values
- **Fail**: Represents a failed match (should be unreachable if patterns are exhaustive)
- **Switch**: Multi-way branching based on constructors or tags
- **Swap**: Reorders values on the evaluation stack
- **Explode**: Expands composite values (tuples, records, arrays) into components

Sources:
- [compiler/src/middle_end/matchcomp.re:21-77]()

## Pattern Type Hierarchy

```mermaid
flowchart TD
    A["TPattern"] --> B["TPatAny: _"]
    A --> C["TPatVar: x"]
    A --> D["TPatConstant: 42, 'string', etc."]
    A --> E["TPatTuple: (a, b)"]
    A --> F["TPatRecord: {field: value}"]
    A --> G["TPatArray: [> a, b]"]
    A --> H["TPatConstruct: Constructor(args)"]
    A --> I["TPatAlias: pattern as name"]
    A --> J["TPatOr: pat1 | pat2"]
```

Grain's compiler represents patterns using these internal types that correspond to different syntactic forms of patterns.

Sources:
- [compiler/src/typed/printpat.re:60-85]()
- [compiler/src/typed/parmatch.re:122-209]()

## Exhaustiveness Checking

Grain's pattern matching includes exhaustiveness checking to ensure all possible input cases are handled. This is done by analyzing the pattern matrix and determining if it covers all possible values of the scrutinee.

The compiler warns about:
- Non-exhaustive patterns (some cases not covered)
- Redundant patterns (a pattern that will never match because previous patterns already cover its cases)

```
// This will generate a warning because the pattern is not exhaustive
match (myList) {
  [a, b] => a + b
  // Missing cases: [], [a], [a, b, c, ...]
}
```

Sources:
- [compiler/src/typed/parmatch.re:84-118]()
- [compiler/test/suites/pattern_matching.re:84-104]()

## Common Use Cases

### Destructuring

Pattern matching is frequently used for destructuring complex data:

```
match (point) {
  (x, y) => x + y
}
```

### Control Flow

Patterns provide expressive control flow based on data shape:

```
match (result) {
  Ok(value) => doSomethingWith(value),
  Err(error) => handleError(error)
}
```

### Guards for Complex Conditions

Guard patterns allow for additional conditions:

```
match (num) {
  n when n > 0 => "positive",
  n when n < 0 => "negative",
  0 => "zero"
}
```

### Deep Pattern Matching

Grain supports matching on nested structures:

```
match (data) {
  [{ user: { name, age: age when age > 18 } }, ...rest] => 
    // Match on list with record containing nested record
}
```

Sources:
- [compiler/test/suites/pattern_matching.re:34-57]()
- [compiler/test/input/mixedPatternMatching.gr:21-44]()

## Practical Examples

Pattern matching is used extensively in the Grain standard library:

### List Operations

```
// From list.gr
let rec map = (fn, list) => {
  match (list) {
    [] => [],
    [first, ...rest] => [fn(first), ...map(fn, rest)]
  }
}
```

### Array Operations

```
// From array.gr
let rec filter = (fn, array) => {
  // ...pattern matching on array elements
}
```

Sources:
- [stdlib/list.gr:194-199]()
- [stdlib/array.gr:863-875]()

## Implementation Details

### Pattern Matrix Analysis

The compiler analyzes patterns by arranging them into a matrix where:
- Rows represent individual match cases
- Columns represent parts of the scrutinee being matched

This matrix is used for both exhaustiveness checking and decision tree generation.

### Compilation Strategy

Grain uses the algorithm described in "Compiling Pattern Matching to Good Decision Trees" by Luc Maranget. This approach:

1. Analyzes patterns to find discriminating columns
2. Specializes the matrix based on constructors
3. Recursively builds a decision tree
4. Optimizes the resulting tree

### Pattern Coherence

Patterns in a column must be "coherent" (of compatible types). The compiler checks for coherence to ensure the pattern matching logic is sound.

Sources:
- [compiler/src/typed/parmatch.re:124-209]()
- [compiler/src/middle_end/matchcomp.re:1-5]()

## Best Practices

1. **Order patterns from specific to general**:
   Place more specific patterns before more general ones to avoid shadowing.

2. **Ensure exhaustiveness**:
   Use a catch-all pattern (`_`) as the last case or make sure all cases are covered.

3. **Use guard clauses judiciously**:
   Guard clauses can make pattern matching more expressive but may affect performance.

4. **Utilize pattern aliases**:
   The `as` keyword lets you bind a name to a sub-pattern.

5. **Leverage pattern matching for destructuring**:
   Use pattern matching instead of manually extracting components from data structures.

Sources:
- [compiler/test/suites/pattern_matching.re:147-221]()
- [compiler/test/input/mixedPatternMatching.gr:21-44]()

## Related Topics

For information about data constructors that can be used in pattern matching, see the pages on:
- Enums and Records
- Tuples and Lists
- Arrays and other data structures

## Conclusion

Pattern matching is a cornerstone feature of Grain, providing a powerful and expressive way to work with data. The compiler's sophisticated implementation ensures that pattern matching is both safe (through exhaustiveness checking) and efficient (through optimized decision trees).

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)
- [stdlib/pervasives.gr](stdlib/pervasives.gr)

</details>



The Grain Standard Library provides the core modules, types, and functions that form the foundation of Grain programming. It includes everything from basic data types and operations to advanced data structures and system interfaces. This document provides an overview of the standard library's organization and components.

For details on compiler architecture and how the standard library fits into the compilation process, see [Architecture](#2).

## Overview

The standard library is automatically included with every Grain installation. It consists of numerous modules organized by functionality, from primitive operations to comprehensive utilities for working with collections, files, and other resources.

```mermaid
flowchart TD
    subgraph "Standard Library Organization"
        Core["Core (Pervasives)"]
        BaseTypes["Base Types"]
        DataStructures["Data Structures"]
        SystemInterfaces["System Interfaces"]
        Utilities["Utilities"]
    end

    Core --> BaseTypes
    Core --> DataStructures
    DataStructures --> SystemInterfaces
    BaseTypes --> Utilities
    BaseTypes --> SystemInterfaces
```

Sources: [stdlib/package.json:1-50](), [package.json:1-22]()

## Pervasives Module

The Pervasives module serves as the global environment for Grain programs and is automatically imported into every file. It provides fundamental operators, equality functions, conversion utilities, and basic error handling.

```mermaid
flowchart TD
    subgraph "Pervasives Components"
        Logic["Logical Operators
        (!, &&, ||)"]
        Comparison["Comparison Operators
        (==, !=, is, isnt, <, >, <=, >=)"]
        Arithmetic["Arithmetic Operators
        (+, -, *, /, %, **)"]
        Bitwise["Bitwise Operators
        (lnot, &, |, ^, <<, >>>, >>)"]
        Conversion["Conversion Functions
        (toString, print)"]
        Control["Control Constructs
        (assert, throw, fail)"]
        Utility["Utility Functions
        (ignore, identity, box, unbox)"]
    end

    Pervasives --> Logic
    Pervasives --> Comparison
    Pervasives --> Arithmetic
    Pervasives --> Bitwise
    Pervasives --> Conversion
    Pervasives --> Control
    Pervasives --> Utility
```

Sources: [stdlib/pervasives.gr:1-254]()

Pervasives imports several runtime modules and exposes their functionality with convenient operator syntax:

```
from "runtime/equal" include Equal
use Equal.{ equal as (==) }
from "runtime/compare" include Compare
use Compare.{ compare }
```

Key functionality provided by Pervasives includes:

| Category | Examples |
|----------|----------|
| Logical Operators | `!`, `&&`, `\|\|` |
| Equality | `==`, `!=`, `is`, `isnt` |
| Comparison | `<`, `>`, `<=`, `>=` |
| Arithmetic | `+`, `-`, `*`, `/`, `%`, `**` |
| Bitwise Operations | `lnot`, `&`, `\|`, `^`, `<<`, `>>>`, `>>` |
| String Operations | `++` (concatenation) |
| Conversion | `toString`, `print` |
| Control | `assert`, `throw`, `fail`, `ignore`, `identity` |
| State | `box`, `unbox` |

Sources: [stdlib/pervasives.gr:11-211]()

## Base Types

The standard library provides comprehensive support for working with fundamental data types through specialized modules:

### Number Types

Grain supports multiple numeric types with dedicated modules:

```mermaid
flowchart LR
    subgraph "Number Types"
        Number["Number
        (General numeric operations)"]
        Int32["Int32
        (32-bit integers)"]
        Int64["Int64
        (64-bit integers)"]
        Float32["Float32
        (32-bit floating point)"]
        Float64["Float64
        (64-bit floating point)"]
        Uint32["Uint32
        (Unsigned 32-bit integers)"]
        Uint64["Uint64
        (Unsigned 64-bit integers)"]
        Rational["Rational
        (Rational numbers)"]
        BigInt["BigInt
        (Arbitrary precision integers)"]
    end

    Number --- Int32
    Number --- Int64
    Number --- Float32
    Number --- Float64
    Number --- Uint32
    Number --- Uint64
    Number --- Rational
    Number --- BigInt
```

Sources: [CHANGELOG.md:30-270](), [stdlib/CHANGELOG.md:130-208]()

### String & Character Handling

String and Char modules provide functions for working with text:

| Module | Key Functionality |
|--------|-------------------|
| String | Creation, manipulation, searching, comparison |
| Char | Character operations, code point handling, comparisons |
| Regex | Pattern matching, searching, replacing |

The String module includes functions for common operations like `length`, `slice`, `indexOf`, `concat`, `replace`, and conversion functions.

Sources: [stdlib/CHANGELOG.md:170-205]()

## Data Structures

Grain's standard library provides a rich set of data structures for various use cases:

```mermaid
flowchart TD
    subgraph "Data Structures"
        direction TB
        Collections["Collections"]
        MutableStructures["Mutable Structures"]
        ImmutableStructures["Immutable Structures"]
        BinaryData["Binary Data"]
    end

    Collections --> List["List"]
    Collections --> Array["Array"]
    Collections --> Map["Map"]
    Collections --> Set["Set"]

    MutableStructures --> Queue["Queue"]
    MutableStructures --> Stack["Stack"]
    MutableStructures --> PriorityQueue["PriorityQueue"]
    
    ImmutableStructures --> ImmutableQueue["ImmutableQueue"]
    ImmutableStructures --> ImmutableStack["ImmutableStack"]
    ImmutableStructures --> ImmutableMap["ImmutableMap"]
    ImmutableStructures --> ImmutableSet["ImmutableSet"]
    ImmutableStructures --> ImmutableArray["ImmutableArray"]
    ImmutableStructures --> ImmutablePriorityQueue["ImmutablePriorityQueue"]
    
    BinaryData --> Buffer["Buffer"]
    BinaryData --> Bytes["Bytes"]
```

Sources: [stdlib/CHANGELOG.md:92-124](), [stdlib/CHANGELOG.md:286-368]()

Recent updates to the standard library have organized data structures into mutable and immutable variants, providing similar APIs but with different behaviors regarding modification:

| Category | Modules | Description |
|----------|---------|-------------|
| Basic Collections | List, Array | Core sequential data structures |
| Mutable Collections | Queue, Stack, Map, Set, PriorityQueue | Can be modified in place |
| Immutable Collections | ImmutableQueue, ImmutableStack, ImmutableMap, ImmutableSet, ImmutableArray, ImmutablePriorityQueue | Create new instances on modification |
| Binary Data | Buffer, Bytes | For working with binary data |

Most collection modules provide standard operations like:
- Creation (empty, make, fromArray, etc.)
- Addition (add, push, insert)
- Removal (remove, pop, delete)
- Access (get, includes, contains)
- Iteration (forEach, map, reduce)
- Conversion (toArray, toList)

Sources: [stdlib/CHANGELOG.md:170-208]()

## System Interfaces

The standard library provides modules for interacting with the operating system and external environment:

```mermaid
flowchart TD
    subgraph "System Interfaces"
        File["File
        (File system operations)"]
        Path["Path
        (Path manipulation)"]
        Process["Process
        (Process information)"]
        Random["Random
        (Random number generation)"]
        Marshal["Marshal
        (Data serialization)"]
        Uri["Uri
        (URI parsing and manipulation)"]
        Json["Json
        (JSON parsing and generation)"]
    end

    File --> Path
    File --> Bytes
    Process --> File
    Marshal --> Json
```

Sources: [stdlib/CHANGELOG.md:130-200](), [stdlib/CHANGELOG.md:300-380]()

Key system modules include:

| Module | Description |
|--------|-------------|
| File | File I/O operations, directory management |
| Path | Cross-platform path manipulation |
| Process | Working with the current process and environment |
| Random | Pseudo-random number generation |
| Marshal | Data serialization and deserialization |
| Uri | URI parsing and manipulation utilities |
| Json | JSON data format support |

These modules have been reorganized in recent versions, with system modules moving from the `sys` namespace to `wasi` to better reflect their implementation using WebAssembly System Interface (WASI).

Sources: [stdlib/CHANGELOG.md:196]()

## Using the Standard Library

### Importing Modules

To use a module from the standard library, you need to import it. Grain provides a few ways to import modules:

```
// Import the entire module
import Array from "array"

// Import specific functions
from "array" include Array
use Array.{ length, map }

// Import and alias functions
from "list" include List
use List.{ map as listMap }
```

### Module Inclusion

The Pervasives module is automatically imported into every Grain program, so its functions and operators are available without explicit imports.

```
// These are available without imports
let sum = 1 + 2
let message = "Hello" ++ " World"
print(message)
```

Sources: [stdlib/pervasives.gr:1-10]()

## Recent Enhancements

The standard library continues to evolve with each release, adding new functionality and improving performance. Recent notable additions include:

1. Enhanced numeric operations with dedicated modules for different number types
2. Improved handling of strings and characters with additional utility functions
3. New data structures like ImmutableMap, ImmutableSet, PriorityQueue
4. Better system interfaces with Path and Uri modules
5. Performance optimizations for core data structures

The organization of the standard library has also been improved by:
- Separating mutable and immutable data structures
- Moving system interfaces to the WASI namespace
- Using operator syntax for common operations
- Adding default arguments to simplify function calls

Sources: [stdlib/CHANGELOG.md:52-200]()

## Version Compatibility

The standard library maintains a versioning scheme aligned with the Grain language itself. The current version of the standard library is 0.6.6 as indicated in the package information.

Significant breaking changes may occur between minor versions during the pre-1.0 development phase. Refer to the changelog for details when upgrading.

Sources: [stdlib/package.json:3](), [.release-please-manifest.json:1]()

---

# Page: Global Environment (Pervasives)

# Global Environment (Pervasives)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/typed/oprint.re](compiler/src/typed/oprint.re)
- [compiler/test/suites/print.re](compiler/test/suites/print.re)
- [compiler/test/suites/strings.re](compiler/test/suites/strings.re)
- [stdlib/pervasives.gr](stdlib/pervasives.gr)
- [stdlib/pervasives.md](stdlib/pervasives.md)
- [stdlib/runtime/compare.md](stdlib/runtime/compare.md)
- [stdlib/runtime/equal.md](stdlib/runtime/equal.md)
- [stdlib/runtime/malloc.md](stdlib/runtime/malloc.md)
- [stdlib/runtime/numbers.md](stdlib/runtime/numbers.md)
- [stdlib/runtime/string.gr](stdlib/runtime/string.gr)
- [stdlib/runtime/string.md](stdlib/runtime/string.md)
- [stdlib/runtime/wasi.gr](stdlib/runtime/wasi.gr)
- [stdlib/runtime/wasi.md](stdlib/runtime/wasi.md)

</details>



The Pervasives module forms the global environment in Grain and is automatically imported into every Grain program. It provides fundamental operations, types, and functions that are available without explicit imports. You can think of it as the foundation of the Grain standard library, providing core functionality accessible throughout your code.

Although Pervasives is automatically imported, you can still import it explicitly if needed:

```grain
from "pervasives" include Pervasives
```

## Module Organization and Dependencies

The Pervasives module aggregates essential functionality from other core modules, making them available globally.

```mermaid
flowchart TD
    subgraph "Standard Library"
        Pervasives["Pervasives Module"]
        Equal["Equal Module"]
        Compare["Compare Module"]
        Numbers["Numbers Module"]
        String["String Module"]
        Exception["Exception Module"]
        Memory["Memory Module"]
        WasmI32["WasmI32 Module"]
    end

    Pervasives --> |imports| Equal
    Pervasives --> |imports| Compare
    Pervasives --> |imports| Numbers
    Pervasives --> |imports| String
    Pervasives --> |imports| Exception
    Pervasives --> |imports| Memory
    Pervasives --> |imports| WasmI32

    UserCode["User Code"] --> |auto-imports| Pervasives
```

Sources: [stdlib/pervasives.gr:11-20](), [stdlib/pervasives.gr:41-44]()

## Core Functionality

The Pervasives module provides several fundamental categories of functionality:

```mermaid
flowchart LR
    Pervasives["Pervasives"]
    
    Pervasives --> Logical["Logical Operators\n!, &&, ||"]
    Pervasives --> Equality["Equality Operators\n==, !=, is, isnt"]
    Pervasives --> Comparison["Comparison Operators\n<, >, <=, >=, compare"]
    Pervasives --> Arithmetic["Arithmetic Operators\n+, -, *, /, %, **, incr, decr"]
    Pervasives --> Bitwise["Bitwise Operators\nlnot, &, |, ^, <<, >>>, >>"]
    Pervasives --> String["String Operations\ntoString, print, ++"]
    Pervasives --> Utilities["Utilities\nignore, assert, identity"]
    Pervasives --> Exceptions["Exceptions\nthrow, fail"]
    Pervasives --> BoxOps["Box Operations\nbox, unbox"]
```

Sources: [stdlib/pervasives.gr:46-193](), [stdlib/pervasives.gr:210-234]()

### Logical Operators

These operators handle Boolean logic:

| Operator | Description | Example |
|----------|-------------|---------|
| `!` | Logical NOT (inversion) | `!true` evaluates to `false` |
| `&&` | Logical AND (short-circuiting) | `true && false` evaluates to `false` |
| `\|\|` | Logical OR (short-circuiting) | `false \|\| true` evaluates to `true` |

Sources: [stdlib/pervasives.gr:46-85]()

### Equality Operators

These operators compare values for equality:

| Operator | Description | Example |
|----------|-------------|---------|
| `==` | Structural equality | `[1, 2] == [1, 2]` evaluates to `true` |
| `!=` | Structural inequality | `[1, 2] != [1, 3]` evaluates to `true` |
| `is` | Physical equality (identity) | `let x = [1]; x is x` evaluates to `true` |
| `isnt` | Physical inequality | `[1] isnt [1]` evaluates to `true` |

Sources: [stdlib/pervasives.gr:87-123]()

### Comparison Operators

These operators compare values:

| Operator | Description | Example |
|----------|-------------|---------|
| `<` | Less than | `1 < 2` evaluates to `true` |
| `>` | Greater than | `2 > 1` evaluates to `true` |
| `<=` | Less than or equal | `1 <= 1` evaluates to `true` |
| `>=` | Greater than or equal | `2 >= 1` evaluates to `true` |
| `compare` | General comparison | `compare(1, 2)` returns a negative number |

Sources: [stdlib/pervasives.gr:125-147]()

### Arithmetic Operators

These operators perform arithmetic calculations:

| Operator | Description | Example |
|----------|-------------|---------|
| `+` | Addition | `1 + 2` evaluates to `3` |
| `-` | Subtraction | `3 - 1` evaluates to `2` |
| `*` | Multiplication | `2 * 3` evaluates to `6` |
| `/` | Division | `6 / 3` evaluates to `2` |
| `%` | Remainder | `5 % 2` evaluates to `1` |
| `**` | Exponentiation | `2 ** 3` evaluates to `8` |
| `incr` | Increment by one | `incr(1)` evaluates to `2` |
| `decr` | Decrement by one | `decr(2)` evaluates to `1` |

Sources: [stdlib/pervasives.gr:126-147]()

### Bitwise Operators

These operators perform operations on the binary representation of numbers:

| Operator | Description | Example |
|----------|-------------|---------|
| `lnot` | Bitwise NOT | `lnot(0)` evaluates to `-1` |
| `&` | Bitwise AND | `3 & 1` evaluates to `1` |
| `\|` | Bitwise OR | `2 \| 1` evaluates to `3` |
| `^` | Bitwise XOR | `3 ^ 1` evaluates to `2` |
| `<<` | Left shift | `1 << 1` evaluates to `2` |
| `>>>` | Logical right shift | `2 >>> 1` evaluates to `1` |
| `>>` | Arithmetic right shift | `-2 >> 1` evaluates to `-1` |

Sources: [stdlib/pervasives.gr:133-147]()

### String Operations

These functions work with strings:

| Function | Description | Example |
|----------|-------------|---------|
| `toString` | Convert a value to a string | `toString(123)` evaluates to `"123"` |
| `print` | Print a value to console | `print("Hello")` outputs `Hello` |
| `++` | Concatenate strings | `"Hello" ++ " World"` evaluates to `"Hello World"` |

Sources: [stdlib/pervasives.gr:155](), [stdlib/runtime/string.gr:298-395](), [stdlib/runtime/string.gr:810-863]()

### Utilities

These are general utility functions:

| Function | Description | Example |
|----------|-------------|---------|
| `ignore` | Discard a value, returning `void` | `ignore(someValue)` |
| `assert` | Check a condition, crash if false | `assert(1 < 2)` |
| `identity` | Return the value unchanged | `identity(5)` evaluates to `5` |

Sources: [stdlib/pervasives.gr:157-211]()

### Exception Handling

Functions for working with exceptions:

| Function | Description | Example |
|----------|-------------|---------|
| `throw` | Throw an exception | `throw Failure("error")` |
| `fail` | Throw a Failure exception | `fail("error")` |

The Pervasives module also defines two fundamental exception types:
- `Failure(String)`: For general failures
- `InvalidArgument(String)`: For function arguments that are invalid

Sources: [stdlib/pervasives.gr:180-201]()

### Box Operations

Functions for working with mutable boxes:

| Function | Description | Example |
|----------|-------------|---------|
| `box` | Create a mutable box | `let b = box(5)` |
| `unbox` | Extract the value from a box | `unbox(b)` evaluates to `5` |

Sources: [stdlib/pervasives.gr:210-234]()

## Implementation Details

The Pervasives module is implemented with a focus on integrating core functionality from multiple runtime modules. It uses the `@noPervasives` annotation to prevent circular imports.

```mermaid
graph TD
    subgraph "Internal Runtime Implementation"
        String["runtime/string"]
        Equal["runtime/equal"]
        Compare["runtime/compare"] 
        Numbers["runtime/numbers"]
        Exception["runtime/exception"]
        Memory["runtime/unsafe/memory"]
        WasmI32["runtime/unsafe/wasmi32"]
    end

    subgraph "Pervasives Public API"
        LogicalOps["Logical Operators"]
        EqualityOps["Equality Operators"]
        ComparisonOps["Comparison Operators"]
        ArithmeticOps["Arithmetic Operators"]
        BitwiseOps["Bitwise Operators"]
        StringOps["String Operations"]
        ExceptionOps["Exception Handling"]
        BoxOps["Box Operations"]
        UtilityFuncs["Utility Functions"]
    end

    String --> StringOps
    Equal --> EqualityOps
    Compare --> ComparisonOps
    Numbers --> ArithmeticOps
    Numbers --> BitwiseOps
    Exception --> ExceptionOps
    
    StringOps --> |uses| "toString"
    StringOps --> |uses| "print"
    StringOps --> |uses| "++"
    
    EqualityOps --> |provides| "=="
    EqualityOps --> |provides| "!="
    
    ExceptionOps --> |registers printer| Exception
```

Sources: [stdlib/pervasives.gr:8-43](), [stdlib/pervasives.gr:236-254]()

### Exception Printing Setup

Pervasives initializes exception printing by registering printer functions with the Exception module. This enables proper string representation of exceptions when they're printed:

```grain
@unsafe
let setupExceptions = () => {
  Exception.registerPrinter(e => {
    match (e) {
      Failure(msg) => Some("Failure: " ++ msg),
      InvalidArgument(msg) => Some("Invalid argument: " ++ msg),
      _ => None,
    }
  })

  // If type information is elided, remove dependency on toString
  if (!elideTypeInfo) {
    Exception.registerBasePrinter(e => toString(e))
  }
}
```

This setup is automatically executed when the Pervasives module is loaded.

Sources: [stdlib/pervasives.gr:236-254]()

## String Representation and Printing

The `toString` and `print` functions, provided by Pervasives, are fundamental for debugging and displaying values. These functions are implemented in the String module, which Pervasives imports and re-exports.

The `toString` implementation handles various Grain data types, providing readable string representations for:
- Primitive values (numbers, booleans, strings, chars)
- Tuples
- Records
- Arrays
- Lists
- Variants (including Options and Results)
- Custom data types

The `print` function internally uses `toString` and then outputs the string to the console using the WASI `fd_write` system call.

Sources: [stdlib/runtime/string.gr:810-863](), [stdlib/runtime/string.gr:427-809]()

## Usage and Examples

### Basic Operators

```grain
// Arithmetic
let sum = 5 + 3 // 8
let product = 4 * 2 // 8

// Comparison
let isGreater = 5 > 3 // true
let areEqual = [1, 2] == [1, 2] // true

// Logical
let bothTrue = true && true // true
let notFalse = !false // true
```

### String Operations

```grain
// String concatenation
let greeting = "Hello" ++ " " ++ "World" // "Hello World"

// Printing
print("Value: " ++ toString(42)) // Outputs: Value: 42
```

### Exceptions

```grain
// Throwing an exception
if (someErrorCondition) {
  fail("Something went wrong")
}

// Using custom exceptions
exception CustomError(String)
throw CustomError("Something unexpected happened")
```

### Boxes

```grain
// Creating a mutable box
let counter = box(0)

// Updating and reading the value
counter := unbox(counter) + 1
let currentCount = unbox(counter) // 1
```

## Relationship to Other Modules

The Pervasives module integrates with several other core modules:

- **String Module**: Provides string operations including `toString` and `print`
- **Numbers Module**: Provides numerical operations and conversions
- **Equal Module**: Provides structural equality checking
- **Compare Module**: Provides comparison functionality
- **Exception Module**: Provides exception handling capabilities

For more detailed information about the number system and numeric operations, see [Number System](#3.2).

For more information about String and Character handling, see [String and Character Handling](#3.3).

Sources: [stdlib/pervasives.gr:10-43]()

---

# Page: Number System

# Number System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/test/stdlib/float32.test.gr](compiler/test/stdlib/float32.test.gr)
- [compiler/test/stdlib/float64.test.gr](compiler/test/stdlib/float64.test.gr)
- [compiler/test/stdlib/int32.test.gr](compiler/test/stdlib/int32.test.gr)
- [compiler/test/stdlib/int64.test.gr](compiler/test/stdlib/int64.test.gr)
- [compiler/test/stdlib/number.test.gr](compiler/test/stdlib/number.test.gr)
- [compiler/test/stdlib/pervasives.test.gr](compiler/test/stdlib/pervasives.test.gr)
- [stdlib/float32.gr](stdlib/float32.gr)
- [stdlib/float32.md](stdlib/float32.md)
- [stdlib/float64.gr](stdlib/float64.gr)
- [stdlib/float64.md](stdlib/float64.md)
- [stdlib/int32.gr](stdlib/int32.gr)
- [stdlib/int32.md](stdlib/int32.md)
- [stdlib/int64.gr](stdlib/int64.gr)
- [stdlib/int64.md](stdlib/int64.md)
- [stdlib/number.gr](stdlib/number.gr)
- [stdlib/number.md](stdlib/number.md)
- [stdlib/runtime/atof/common.gr](stdlib/runtime/atof/common.gr)
- [stdlib/runtime/atof/decimal.gr](stdlib/runtime/atof/decimal.gr)
- [stdlib/runtime/atof/lemire.gr](stdlib/runtime/atof/lemire.gr)
- [stdlib/runtime/atof/parse.gr](stdlib/runtime/atof/parse.gr)
- [stdlib/runtime/atof/slow.gr](stdlib/runtime/atof/slow.gr)
- [stdlib/runtime/atof/table.gr](stdlib/runtime/atof/table.gr)
- [stdlib/runtime/atoi/parse.gr](stdlib/runtime/atoi/parse.gr)
- [stdlib/runtime/bigint.gr](stdlib/runtime/bigint.gr)
- [stdlib/runtime/compare.gr](stdlib/runtime/compare.gr)
- [stdlib/runtime/equal.gr](stdlib/runtime/equal.gr)
- [stdlib/runtime/numberUtils.gr](stdlib/runtime/numberUtils.gr)
- [stdlib/runtime/numbers.gr](stdlib/runtime/numbers.gr)

</details>



This document describes the number system in the Grain programming language, detailing the various number types, their representation, operations, and implementation details. The number system in Grain is designed to be both intuitive for users and efficient in implementation, with automatic type conversions where appropriate.

## Number Types Overview

Grain provides a unified `Number` type that encompasses several internal representations:

```mermaid
graph TD
    Number["Number"] --> SimpleNumber["Simple Numbers\n(Unboxed Integers)"]
    Number --> BoxedNumber["Boxed Numbers"]
    
    BoxedNumber --> Int64["Int64\n(64-bit integer)"]
    BoxedNumber --> Float64["Float64\n(64-bit floating point)"]
    BoxedNumber --> Rational["Rational\n(numerator/denominator)"]
    BoxedNumber --> BigInt["BigInt\n(arbitrary precision)"]
    
    SimpleNumber --> |"tagged as 0bxx1"| SmallInt["31-bit integers"]
    
    subgraph "Specialized Numeric Types"
        Int32["Int32"]
        Int64
        Float32["Float32"]
        Float64
        Uint32["Uint32"]
        Uint64["Uint64"]
    end
```

Sources: [stdlib/number.gr:1-1204](), [stdlib/runtime/numbers.gr:1-824]()

### Number Type Characteristics

| Type | Description | Range | Literal Example |
|------|-------------|-------|----------------|
| Simple Number | 31-bit integers | -2³⁰ to 2³⁰-1 | `5`, `-10` |
| Int64 | 64-bit signed integers | -2⁶³ to 2⁶³-1 | `9223372036854775807L` |
| Float64 | 64-bit floating point | IEEE-754 double precision | `3.14159d`, `Infinityd` |
| Rational | Exact rational numbers | Fraction of integers | `1/2`, `22/7` |
| BigInt | Arbitrary precision integers | Unlimited | Large integers automatically convert |
| Int32 | 32-bit signed integers | -2³¹ to 2³¹-1 | `42l`, `-1l` |
| Float32 | 32-bit floating point | IEEE-754 single precision | `3.14f`, `Infinityf` |
| Uint32 | 32-bit unsigned integers | 0 to 2³²-1 | `42ul` |
| Uint64 | 64-bit unsigned integers | 0 to 2⁶⁴-1 | `9223372036854775808uL` |

Sources: [stdlib/number.gr:1-1204](), [stdlib/runtime/numbers.gr:87-148](), [stdlib/float64.gr:1-596](), [stdlib/float32.gr:1-575](), [stdlib/int64.gr:1-619](), [stdlib/int32.gr:1-620]()

## Memory Representation

Grain uses a tagging system to represent numbers efficiently. This allows small integers to be stored directly in a register (unboxed) while larger numbers or specialized types are allocated on the heap (boxed).

```mermaid
graph TD
    subgraph "Number Representation"
        Stack["Stack Values"] --> SimpleNumbers["Simple Numbers (0bxx1)"]
        Stack --> HeapPtrs["Heap Pointers (0b000)"]
        
        Heap["Heap Values"] --> Boxed["Boxed Numbers"]
        
        Boxed --> BoxedInt64["Int64\n[BOXED_NUM_HEAP_TAG, INT64_BOXED_NUM_TAG, value]"]
        Boxed --> BoxedFloat64["Float64\n[BOXED_NUM_HEAP_TAG, FLOAT64_BOXED_NUM_TAG, value]"]
        Boxed --> BoxedRational["Rational\n[BOXED_NUM_HEAP_TAG, RATIONAL_BOXED_NUM_TAG, numerator, denominator]"]
        Boxed --> BoxedBigInt["BigInt\n[BOXED_NUM_HEAP_TAG, BIGINT_BOXED_NUM_TAG, ...]"]
    end
```

Sources: [stdlib/runtime/numbers.gr:87-148](), [stdlib/runtime/numbers.gr:357-401]()

### Number Value Layout

The memory layout of numbers varies depending on whether they are simple (unboxed) or boxed:

1. **Simple Numbers**: 31-bit integers stored directly with a tag bit (`0bxx1`)
2. **Boxed Numbers**: Heap-allocated with the following structure:
   - Header: `GRAIN_BOXED_NUM_HEAP_TAG`
   - Type Tag: Indicates the specific number type (Int64, Float64, Rational, BigInt)
   - Payload: The actual numeric value(s)

Sources: [stdlib/runtime/numbers.gr:73-86](), [stdlib/runtime/numbers.gr:357-401]()

## Type Conversions

Grain handles automatic conversions between different number types based on operation context. The diagram below shows the conversion paths:

```mermaid
graph TD
    SimpleInt["Simple Integer"] -- "overflow" --> Int64
    SimpleInt -- "division" --> Rational
    SimpleInt -- "math ops" --> Float64
    
    Int64 -- "overflow" --> BigInt
    Int64 -- "division" --> Rational
    Int64 -- "math ops" --> Float64
    
    Rational -- "isInteger" --> Int64
    Rational -- "to float" --> Float64
    
    BigInt -- "can fit" --> Int64
    BigInt -- "division" --> Rational
    BigInt -- "to float" --> Float64
    
    Float64 -- "from Number" --> SimpleInt["Simple Integer (if integer value)"]
    
    subgraph "External Types"
        Int32 <--> Number
        Float32 <--> Number
        Uint32 <--> Number
        Uint64 <--> Number
    end
```

Sources: [stdlib/runtime/numbers.gr:242-470](), [stdlib/runtime/numbers.gr:471-591]()

## Arithmetic Operations

Grain provides standard arithmetic operations that work seamlessly across different number types:

| Operation | Symbol | Description | Examples |
|-----------|--------|-------------|----------|
| Addition | `+` | Adds two numbers | `1 + 2`, `1.5 + 2.5` |
| Subtraction | `-` | Subtracts second from first | `5 - 3`, `5.0 - 2.5` |
| Multiplication | `*` | Multiplies two numbers | `2 * 3`, `2.5 * 3.0` |
| Division | `/` | Divides first by second | `10 / 2`, `10 / 3` (produces rational) |
| Exponentiation | `**` | Raises first to power of second | `2 ** 3`, `2.0 ** 3.0` |

Sources: [stdlib/number.gr:91-156]()

### Number Type Promotion Rules

When performing operations on different number types, Grain follows these promotion rules:

1. If either operand is a Float64, the result is a Float64
2. If either operand is a Rational, the result is typically a Rational
3. If either operand is a BigInt, integers are promoted to BigInt
4. Integer operations that overflow their bit width are automatically promoted to larger types

Sources: [stdlib/runtime/numbers.gr:857-1017]()

## Special Values and Constants

Grain supports special numeric values and mathematical constants:

| Constant | Value | Description |
|----------|-------|-------------|
| `Number.pi` | 3.141592653589793 | The ratio of circumference to diameter |
| `Number.tau` | 6.283185307179586 | 2π, the ratio of circumference to radius |
| `Number.e` | 2.718281828459045 | Euler's number, base of natural logarithm |
| `Infinity` | ∞ | Positive infinity (Float64) |
| `-Infinity` | -∞ | Negative infinity (Float64) |
| `NaN` | Not a Number | Represents undefined mathematical operations |

Sources: [stdlib/number.gr:62-76]()

## Type Checking and Testing

Grain provides functions to check the type of numbers:

```
Number.isInteger(5)        // true
Number.isInteger(5.0)      // false
Number.isFloat(3.14)       // true
Number.isRational(1/2)     // true
Number.isFinite(Infinity)  // false
Number.isNaN(0/0)          // true
```

Sources: [stdlib/number.gr:386-456](), [stdlib/number.gr:447-492]()

## Number Parsing

The Number module provides utilities for parsing strings into numbers:

1. `Number.parseInt`: Parses strings into integers with support for different bases
2. `Number.parseFloat`: Parses strings into floating point numbers
3. `Number.parse`: General-purpose parsing that attempts to parse as integer, float, or rational

Sources: [stdlib/number.gr:583-662](), [stdlib/runtime/atoi/parse.gr:1-6638](), [stdlib/runtime/atof/parse.gr:1-21289]()

## Implementation Details

The number system is implemented across several modules:

1. `Number` module: High-level number operations and utilities
2. `runtime/numbers`: Core implementation of number representation and operations
3. Specialized modules: `Int32`, `Int64`, `Float32`, `Float64`, etc., for type-specific operations
4. Support modules: `bigint`, `atoi`, `atof` for parsing and arbitrary-precision arithmetic

```mermaid
flowchart LR
    NumberAPI["Number API\n(number.gr)"] --> NumberRuntime["Number Runtime\n(runtime/numbers.gr)"]
    NumberRuntime --> TaggingSystem["Tagging System\n(runtime/tags)"]
    NumberRuntime --> BigintImpl["BigInt Implementation\n(runtime/bigint.gr)"]
    NumberRuntime --> NumberEqual["Number Equality\n(runtime/equal.gr)"]
    NumberRuntime --> NumberComp["Number Comparison\n(runtime/compare.gr)"]
    
    NumberAPI --> Parsing["String Parsing\n(atoi, atof)"]
    NumberAPI --> SpecializedTypes["Specialized Number Types\n(Int32, Int64, Float32, Float64)"]
```

Sources: [stdlib/number.gr:1-1204](), [stdlib/runtime/numbers.gr:1-824](), [stdlib/runtime/bigint.gr:1-57871](), [stdlib/runtime/equal.gr:1-6030](), [stdlib/runtime/compare.gr:1-8544]()

### Number-Aware Equality

The equality checking system in Grain is number-aware, meaning it can correctly compare different number representations that have the same mathematical value:

- `1 == 1.0` evaluates to `true` (integer vs float)
- `1/2 == 0.5` evaluates to `true` (rational vs float)
- `1 == 1L` evaluates to `true` (simple integer vs Int64)

Sources: [stdlib/runtime/numbers.gr:649-823](), [stdlib/runtime/equal.gr:1-6030]()

## Mathematical Functions

The Number module provides various mathematical functions:

| Function Category | Examples |
|-------------------|----------|
| Rounding | `ceil`, `floor`, `round`, `trunc` |
| Trigonometric | `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `atan2` |
| Exponential | `exp`, `sqrt`, `pow` |
| Miscellaneous | `abs`, `sign`, `min`, `max`, `clamp` |

Sources: [stdlib/number.gr:168-1017]()

## Performance Considerations

The Grain number system is designed to balance usability with performance:

1. Simple integers (31-bit) are represented efficiently with no heap allocation
2. Operations are optimized to avoid unnecessary boxing/unboxing
3. Numbers automatically convert to the most appropriate representation
4. Arbitrary-precision operations (BigInt) are used only when necessary

Sources: [stdlib/runtime/numbers.gr:242-264](), [stdlib/runtime/numbers.gr:279-328]()

---

# Page: String and Character Handling

# String and Character Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/typed/oprint.re](compiler/src/typed/oprint.re)
- [compiler/test/stdlib/char.test.gr](compiler/test/stdlib/char.test.gr)
- [compiler/test/stdlib/string.test.gr](compiler/test/stdlib/string.test.gr)
- [compiler/test/stdlib/uri.test.gr](compiler/test/stdlib/uri.test.gr)
- [compiler/test/suites/print.re](compiler/test/suites/print.re)
- [compiler/test/suites/strings.re](compiler/test/suites/strings.re)
- [stdlib/char.gr](stdlib/char.gr)
- [stdlib/char.md](stdlib/char.md)
- [stdlib/pervasives.md](stdlib/pervasives.md)
- [stdlib/runtime/compare.md](stdlib/runtime/compare.md)
- [stdlib/runtime/equal.md](stdlib/runtime/equal.md)
- [stdlib/runtime/malloc.md](stdlib/runtime/malloc.md)
- [stdlib/runtime/numbers.md](stdlib/runtime/numbers.md)
- [stdlib/runtime/string.gr](stdlib/runtime/string.gr)
- [stdlib/runtime/string.md](stdlib/runtime/string.md)
- [stdlib/runtime/wasi.gr](stdlib/runtime/wasi.gr)
- [stdlib/runtime/wasi.md](stdlib/runtime/wasi.md)
- [stdlib/string.gr](stdlib/string.gr)
- [stdlib/string.md](stdlib/string.md)
- [stdlib/uri.gr](stdlib/uri.gr)
- [stdlib/uri.md](stdlib/uri.md)

</details>



In Grain, string and character handling is primarily provided through the `String` and `Char` modules. This document covers how strings and characters are represented, manipulated, and the core operations available in these modules. For information about byte handling and raw binary data, see [Byte Handling and Buffers](#3.5).

## String and Character Representation

Grain's string and character types are designed to fully support Unicode. Strings are immutable sequences of characters stored as UTF-8 encoded byte sequences, while characters represent single Unicode scalar values.

```mermaid
flowchart TD
    subgraph "Memory Representation"
        StringHeap["String (Heap Type)"]
        StringHeap --> StringHeader["Header Fields\n- tag (0x5)\n- byteLength"]
        StringHeap --> StringData["UTF-8 Encoded Data"]
        
        CharShort["Char (Short Value)"]
        CharShort --> CharTag["Char Tag (0x2)"]
        CharShort --> CodePoint["Unicode Scalar Value\n0x0000..0x10FFFF"]
    end
    
    subgraph "Module Operations"
        StringOps["String Module"]
        StringOps --> Concat["concat/++"]
        StringOps --> Length["length/byteLength"]
        StringOps --> Search["indexOf/contains"]
        StringOps --> Modify["slice/replace"]
        StringOps --> Convert["encode/decode"]
        
        CharOps["Char Module"] 
        CharOps --> Code["code/fromCode"]
        CharOps --> Valid["isValid"]
        CharOps --> SuccPred["succ/pred"]
        CharOps --> ToString["toString"]
        CharOps --> AsciiOps["Ascii submodule"]
    end
```

Sources: [stdlib/string.gr:26-34](), [stdlib/char.gr:18-20](), [stdlib/string.gr:94-114](), [stdlib/char.gr:62-70]()

### String Representation

Strings in Grain are UTF-8 encoded sequences of bytes. The memory layout includes:

- A header containing a heap tag (0x5) and the byte length
- The actual UTF-8 encoded data

When a string contains non-ASCII characters, their byte length may differ from their character length.

```mermaid
flowchart LR
    subgraph "String Memory Layout"
        Header["Header\nTag: 0x5\nByteLength: 4"]
        Data["UTF-8 Data\n(0xF0 0x9F 0x8C 0xBE)"]
    end
    
    String["String: \"🌾\""] --> Header
    Header --> Data
    
    subgraph "String API Examples"
        ByteLen["byteLength(\"🌾\") = 4"]
        CharLen["length(\"🌾\") = 1"]
    end
```

Sources: [stdlib/string.gr:94-114](), [stdlib/string.gr:126-132]()

### Character Representation

Characters in Grain are represented as Unicode scalar values (integers in the range 0x0000 to 0x10FFFF, excluding surrogate pairs 0xD800-0xDFFF). They are stored as short values with a tag that identifies them as characters.

```mermaid
flowchart TD
    subgraph "Char Range"
        ValidRange["Valid Unicode Scalar Values"]
        ValidRange --> Range1["0x0000 - 0xD7FF"]
        ValidRange --> Range2["0xE000 - 0x10FFFF"]
        InvalidRange["Invalid (Surrogate Pairs)"]
        InvalidRange --> Range3["0xD800 - 0xDFFF"]
    end
    
    subgraph "Char Operations"
        Code["Char.code('a') = 97"]
        FromCode["Char.fromCode(97) = 'a'"]
        IsValid1["Char.isValid(0x10FFFF) = true"]
        IsValid2["Char.isValid(0x110000) = false"]
    end
```

Sources: [stdlib/char.gr:26-33](), [stdlib/char.gr:46-50](), [stdlib/char.gr:63-70](), [stdlib/char.gr:85-104]()

## String Module Operations

The String module provides comprehensive functions for string manipulation. Here are the key categories of operations:

### Basic String Operations

| Operation | Function | Description | Example |
|-----------|----------|-------------|---------|
| Concatenation | `concat` or `++` | Joins two strings | `"Hello" ++ " World"` |
| Length | `length` | Count of characters | `String.length("🌾") == 1` |
| Byte Length | `byteLength` | Count of bytes | `String.byteLength("🌾") == 4` |
| Empty Check | `isEmpty` | Check if string is empty | `String.isEmpty("")` |

Sources: [stdlib/string.gr:82-83](), [stdlib/string.gr:94-114](), [stdlib/string.gr:126-132](), [stdlib/string.gr:142-149]()

### String Search and Comparison

| Operation | Function | Description | Example |
|-----------|----------|-------------|---------|
| Find First | `indexOf` | First position of substring | `String.indexOf("world", "Hello world")` |
| Find Last | `lastIndexOf` | Last position of substring | `String.lastIndexOf("o", "Hello world")` |
| Contains | `contains` | Check if contains substring | `String.contains("world", "Hello world")` |
| Starts With | `startsWith` | Check if starts with substring | `String.startsWith("Hello", "Hello world")` |
| Ends With | `endsWith` | Check if ends with substring | `String.endsWith("world", "Hello world")` |

Sources: [stdlib/string.gr:161-190](), [stdlib/string.gr:202-238](), [stdlib/string.gr:596-671](), [stdlib/string.gr:683-710](), [stdlib/string.gr:722-749]()

### Character Access

| Operation | Function | Description | Example |
|-----------|----------|-------------|---------|
| Get Character | `charAt` | Character at position | `String.charAt(0, "Hello")` |
| Get Code Point | `charCodeAt` | Unicode code point at position | `String.charCodeAt(0, "Hello")` |
| Explode | `explode` | Split string into characters | `String.explode("Hello")` |
| Implode | `implode` | Create string from characters | `String.implode([> 'H', 'e', 'l', 'l', 'o'])` |

Sources: [stdlib/string.gr:266-303](), [stdlib/string.gr:279-284](), [stdlib/string.gr:306-339](), [stdlib/string.gr:367-401]()

### String Manipulation

| Operation | Function | Description | Example |
|-----------|----------|-------------|---------|
| Slice | `slice` | Extract portion of string | `String.slice(0, end=5, "Hello world")` |
| Split | `split` | Split string by separator | `String.split(" ", "Hello world")` |
| Reverse | `reverse` | Reverse string | `String.reverse("Hello")` |
| Replace First | `replaceFirst` | Replace first occurrence | `String.replaceFirst("o", "a", "Hello")` |
| Replace Last | `replaceLast` | Replace last occurrence | `String.replaceLast("o", "a", "Hello")` |
| Replace All | `replaceAll` | Replace all occurrences | `String.replaceAll("o", "a", "Hello")` |

Sources: [stdlib/string.gr:522-584](), [stdlib/string.gr:440-501](), [stdlib/string.gr:415-428](), [stdlib/string.gr:762-813](), [stdlib/string.gr:826-879](), [stdlib/string.gr:892-970]()

### String Encoding and Decoding

The String module supports encoding and decoding between strings and bytes in different encodings:

```mermaid
flowchart LR
    subgraph "String.Encoding"
        UTF8["UTF8"]
        UTF16BE["UTF16_BE"]
        UTF16LE["UTF16_LE"]
        UTF32BE["UTF32_BE"]
        UTF32LE["UTF32_LE"]
    end
    
    String["Grain String\n(UTF-8 in memory)"]
    Bytes["Bytes"]
    
    String -- "encode()" --> Bytes
    Bytes -- "decode()" --> String
    
    subgraph "Encoding Options"
        BOM["includeBom: true/false"]
        Range["decodeRange(start, size)"]
    end
```

Sources: [stdlib/string.gr:61-68](), [stdlib/string.gr:1299-1302](), [stdlib/string.gr:1422-1425]()

## Character (Char) Module

The Char module provides operations for working with individual Unicode characters:

### Core Character Operations

| Operation | Function | Description | Example |
|-----------|----------|-------------|---------|
| Get Code | `code` | Get Unicode scalar value | `Char.code('a') == 97` |
| From Code | `fromCode` | Create char from code point | `Char.fromCode(97) == 'a'` |
| Successor | `succ` | Next character | `Char.succ('a') == 'b'` |
| Predecessor | `pred` | Previous character | `Char.pred('b') == 'a'` |
| To String | `toString` | Convert to string | `Char.toString('a') == "a"` |
| Valid Check | `isValid` | Check if valid code point | `Char.isValid(0x10FFFF)` |

Sources: [stdlib/char.gr:63-70](), [stdlib/char.gr:85-104](), [stdlib/char.gr:118-128](), [stdlib/char.gr:142-152](), [stdlib/char.gr:165-173](), [stdlib/char.gr:46-50]()

### Character Comparison

The Char module provides comparison operators for characters, which compare them by their Unicode scalar values:

```grain
use Char.{ (<), (<=), (>), (>=) }
assert 'a' < 'b'
assert 'a' <= 'a'
assert 'b' > 'a'
assert 'b' >= 'b'
```

Sources: [stdlib/char.gr:228-233](), [stdlib/char.gr:254-259](), [stdlib/char.gr:278-283](), [stdlib/char.gr:305-310]()

### ASCII Character Utilities

The `Char.Ascii` submodule provides utilities specifically for ASCII characters:

| Operation | Function | Description | Example |
|-----------|----------|-------------|---------|
| Is ASCII | `isValid` | Check if ASCII character | `Char.Ascii.isValid('a')` |
| Is Digit | `isDigit` | Check if ASCII digit | `Char.Ascii.isDigit('5')` |
| Is Alpha | `isAlpha` | Check if ASCII letter | `Char.Ascii.isAlpha('a')` |
| Is Control | `isControl` | Check if control character | `Char.Ascii.isControl('\n')` |
| Is Whitespace | `isWhitespace` | Check if whitespace | `Char.Ascii.isWhitespace(' ')` |
| To Lowercase | `toLowercase` | Convert to lowercase | `Char.Ascii.toLowercase('A')` |
| To Uppercase | `toUppercase` | Convert to uppercase | `Char.Ascii.toUppercase('a')` |

Sources: [stdlib/char.gr:319-480]()

## Unicode Support

Grain provides full Unicode support with proper handling of Unicode scalar values:

- Characters (Chars) represent single Unicode scalar values
- Strings are UTF-8 encoded sequences of characters
- String length is counted in characters, not bytes
- String operations correctly handle multi-byte characters

```mermaid
flowchart TD
    subgraph "Unicode Examples"
        ASCII["ASCII: 'a'\n1 byte (0x61)"]
        Latin["Latin: 'é'\n2 bytes (0xC3 0xA9)"]
        CJK["CJK: '中'\n3 bytes (0xE4 0xB8 0xAD)"]
        Emoji["Emoji: '🌾'\n4 bytes (0xF0 0x9F 0x8C 0xBE)"]
    end
    
    subgraph "String Length"
        ByteLen["byteLength()"]
        CharLen["length()"]
        
        ASCII1["\"a\" → 1 byte, 1 char"]
        Latin1["\"é\" → 2 bytes, 1 char"]
        CJK1["\"中\" → 3 bytes, 1 char"]
        Emoji1["\"🌾\" → 4 bytes, 1 char"]
    end
```

Sources: [stdlib/char.gr:26-33](), [stdlib/string.gr:94-114](), [stdlib/string.gr:126-132]()

## String Literals and Escape Sequences

Grain supports various string literal syntaxes and escape sequences:

| Syntax | Description | Example |
|--------|-------------|---------|
| Double quotes | String literal | `"Hello world"` |
| Unicode escapes | Unicode code point | `"\u{1F33E}"` (🌾) |
| Hex escapes | Hexadecimal byte | `"\x61"` (a) |
| Octal escapes | Octal byte | `"\141"` (a) |
| Common escapes | Newline, tab, etc. | `"\n"`, `"\t"` |

Unlike some languages, Grain does not automatically normalize Unicode strings:

```grain
// ñ as a single code point vs. combined character
let ene = "\u{00f1}"  // Single code point
let combining_tilde = "\u{0303}"
let combined_ene = String.concat("n", combining_tilde)

assert ene == "ñ"
assert combined_ene == "ñ" 
assert ene != combined_ene  // Different representations
assert String.length(ene) == 1
assert String.length(combined_ene) == 2  // Two code points
```

Sources: [compiler/test/stdlib/string.test.gr:10-46](), [compiler/test/suites/strings.re:22-211]()

## Common String Patterns

### String Concatenation

```grain
let greeting = "Hello, " ++ "world!"  // "Hello, world!"
```

### Finding and Extracting Substrings

```grain
let str = "Hello world"
let idx = String.indexOf("world", str)  // Some(6)
let world = String.slice(6, end=11, str)  // "world"
```

### String Transformation

```grain
let str = "Hello world"
let chars = String.explode(str)  // Array of characters
let reversed = String.reverse(str)  // "dlrow olleH"
let replaced = String.replaceAll("world", "Grain", str)  // "Hello Grain"
```

### String to Character Array and Back

```grain
let str = "Hello"
let chars = String.explode(str)  // [> 'H', 'e', 'l', 'l', 'o']
let newStr = String.implode(chars)  // "Hello"
```

Sources: [compiler/test/stdlib/string.test.gr:44-126]()

## Encoding and Decoding

The String module supports converting between strings and byte sequences in various encodings:

```grain
// Encode a string to UTF-16 bytes
let bytes = String.encode("Hello", String.UTF16_BE)

// Decode UTF-16 bytes back to a string
let str = String.decode(bytes, String.UTF16_BE)  // "Hello"

// Encode at a specific position in a byte array
let bytes = Bytes.make(10)
String.encodeAt("Hi", String.UTF8, bytes, 2)

// Decode a range of bytes
String.decodeRange(bytes, String.UTF8, 2, 2)  // "Hi"
```

The module supports encoding and decoding with or without byte order markers (BOM).

Sources: [stdlib/string.gr:1299-1302](), [stdlib/string.gr:1422-1425](), [stdlib/string.test.gr:256-446]()

## Conclusion

Grain provides extensive support for Unicode strings and characters through its `String` and `Char` modules. Strings are UTF-8 encoded internally, and the modules offer comprehensive functions for creating, manipulating, and transforming string data while correctly handling Unicode characters.

The standard library's string handling capabilities enable developers to work efficiently with text data while abstracting away the complexities of Unicode encoding and character representation.

---

# Page: Collections and Data Structures

# Collections and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/test/stdlib/array.test.gr](compiler/test/stdlib/array.test.gr)
- [compiler/test/stdlib/hash.test.gr](compiler/test/stdlib/hash.test.gr)
- [compiler/test/stdlib/list.test.gr](compiler/test/stdlib/list.test.gr)
- [compiler/test/stdlib/map.test.gr](compiler/test/stdlib/map.test.gr)
- [compiler/test/stdlib/queue.test.gr](compiler/test/stdlib/queue.test.gr)
- [compiler/test/stdlib/set.test.gr](compiler/test/stdlib/set.test.gr)
- [compiler/test/stdlib/stack.test.gr](compiler/test/stdlib/stack.test.gr)
- [stdlib/array.gr](stdlib/array.gr)
- [stdlib/array.md](stdlib/array.md)
- [stdlib/hash.gr](stdlib/hash.gr)
- [stdlib/hash.md](stdlib/hash.md)
- [stdlib/list.gr](stdlib/list.gr)
- [stdlib/list.md](stdlib/list.md)
- [stdlib/map.gr](stdlib/map.gr)
- [stdlib/map.md](stdlib/map.md)
- [stdlib/queue.gr](stdlib/queue.gr)
- [stdlib/queue.md](stdlib/queue.md)
- [stdlib/random.md](stdlib/random.md)
- [stdlib/set.gr](stdlib/set.gr)
- [stdlib/set.md](stdlib/set.md)
- [stdlib/stack.gr](stdlib/stack.gr)
- [stdlib/stack.md](stdlib/stack.md)

</details>



This document describes the collection data structures available in the Grain standard library. Grain provides a comprehensive set of data structures for storing and manipulating collections of values, each with different performance characteristics and use cases.

## Overview of Collections

Grain offers the following primary collection types:

- **Arrays**: Indexed, mutable sequences with O(1) random access
- **Lists**: Linked lists with efficient prepend operations
- **Maps**: Key-value collections with fast lookups
- **Sets**: Collections of unique values
- **Queues**: FIFO (First-In-First-Out) collections
- **Stacks**: LIFO (Last-In-First-Out) collections

Most collections offer both mutable and immutable implementations, with the immutable variants available in an `Immutable` submodule.

```mermaid
flowchart LR
    subgraph "Collection Types"
        Array["Array"]
        List["List"]
        Map["Map"]
        Set["Set"]
        Queue["Queue"]
        Stack["Stack"]
    end
    
    subgraph "Implementation Types"
        Mutable["Mutable (Default)"]
        Immutable["Immutable (Submodule)"]
    end
    
    Array --> Mutable
    Array --> Immutable
    Map --> Mutable
    Map --> Immutable
    Set --> Mutable
    Set --> Immutable
    Queue --> Mutable
    Queue --> Immutable
    Stack --> Mutable
    Stack --> Immutable
    List --> Immutable
```

Sources: [stdlib/array.gr:12-14](), [stdlib/list.gr:10-11](), [stdlib/map.gr:8-9](), [stdlib/set.gr:3-5](), [stdlib/queue.gr:5-7](), [stdlib/stack.gr:5-7]()

## Common Patterns

Grain collections follow consistent patterns:

```mermaid
flowchart TD
    subgraph "Common Operations"
        Creation["Creation:\nmake(), fromList(), fromArray()"]
        Query["Query:\nsize(), isEmpty(), contains()"]
        Access["Access:\nget(), pop(), peek()"]
        Modification["Modification:\npush(), set(), remove()"]
        Conversion["Conversion:\ntoList(), toArray()"]
    end
    
    Creation --> Collection["Collection Instance"]
    Collection --> Query
    Collection --> Access
    Collection --> Modification
    Collection --> Conversion
```

Sources: [stdlib/array.gr](), [stdlib/list.gr](), [stdlib/map.gr](), [stdlib/set.gr](), [stdlib/queue.gr](), [stdlib/stack.gr]()

### Mutable vs Immutable

Grain provides both mutable and immutable variants for most collections:

- **Mutable Collections**: Operations modify the collection in-place
- **Immutable Collections**: Operations return a new collection with the changes

Most collections have their immutable counterpart in an `Immutable` submodule, except for `List` which is inherently immutable.

| Collection | Mutable (Default) | Immutable Variant |
|------------|-------------------|-------------------|
| Array      | `Array`           | `Array.Immutable` |
| List       | N/A (immutable)   | Default           |
| Map        | `Map`             | `Map.Immutable`   |
| Set        | `Set`             | `Set.Immutable`   |
| Queue      | `Queue`           | `Queue.Immutable` |
| Stack      | `Stack`           | `Stack.Immutable` |

Sources: [stdlib/array.gr:13-14](), [stdlib/map.gr:8-9](), [stdlib/set.gr:3-5](), [stdlib/queue.gr:5-7](), [stdlib/stack.gr:5-7]()

## Array

Arrays are ordered, indexed, mutable collections with O(1) random access. Arrays in Grain are implemented as contiguous blocks of memory.

```mermaid
flowchart LR
    subgraph "Array"
        Element1["Element 0"]
        Element2["Element 1"]
        Element3["Element 2"]
        ElementN["Element n-1"]
    end
    Index0["Index 0"] --> Element1
    Index1["Index 1"] --> Element2
    Index2["Index 2"] --> Element3
    IndexN["Index n-1"] --> ElementN
    
    subgraph "Memory Layout"
        Memory["Contiguous Memory Block"]
    end
    
    Array --> Memory
```

Sources: [stdlib/array.gr]()

### Key Operations

```mermaid
flowchart TD
    subgraph "Array Operations"
        Creation["Creation:
        make(length, value)
        init(length, fn)
        fromList(list)"]
        
        Access["Access:
        get(index, array)
        length(array)"]
        
        Modification["Modification:
        set(index, value, array)
        push(value, array)
        fill(value, array)
        sort(array)"]
        
        Traversal["Traversal:
        forEach(fn, array)
        map(fn, array)
        reduce(fn, initial, array)
        filter(fn, array)"]
    end
```

Sources: [stdlib/array.gr:60-62](), [stdlib/array.gr:79-95](), [stdlib/array.gr:113-130](), [stdlib/array.gr:198-201](), [stdlib/array.gr:668-709]()

### Common Array Functions

| Function | Description | Time Complexity |
|----------|-------------|----------------|
| `length` | Get the number of elements | O(1) |
| `make` | Create a new array with specified length and value | O(n) |
| `init` | Create a new array using initializer function | O(n) |
| `get`/`array[index]` | Get element at index | O(1) |
| `set`/`array[index] = value` | Set element at index | O(1) |
| `append` | Combine two arrays | O(n) |
| `map` | Transform elements with a function | O(n) |
| `forEach` | Iterate over elements | O(n) |
| `filter` | Create a new array with elements that satisfy a condition | O(n) |
| `reduce` | Combine elements using a reducer function | O(n) |
| `slice` | Extract a section of an array | O(n) |
| `sort` | Sort the array in-place | O(n log n) |

Sources: [stdlib/array.gr:60-62](), [stdlib/array.gr:79-95](), [stdlib/array.gr:113-130](), [stdlib/array.gr:198-201](), [stdlib/array.gr:394-404](), [stdlib/array.gr:425-442](), [stdlib/array.gr:849-875](), [stdlib/array.gr:1097-1124]()

### Immutable Arrays

Immutable arrays provide all operations that don't mutate the array, plus immutable versions of mutating operations.

```grain
// Mutable array example
let arr = [> 1, 2, 3]
Array.set(0, 5, arr)  // Modifies arr in-place

// Immutable array example
from "array" include Array
let arr = Array.Immutable.fromList([1, 2, 3])
let newArr = Array.Immutable.set(0, 5, arr)  // Returns a new array
```

Sources: [stdlib/array.gr:453-550](), [compiler/test/stdlib/array.test.gr:454-849]()

## List

Lists in Grain are immutable, linked-list data structures. They are optimized for prepending elements and sequential access.

```mermaid
flowchart LR
    subgraph "List Structure"
        Head["Head"] --> Element1["Element 1"]
        Element1 --> Element2["Element 2"]
        Element2 --> Element3["Element 3"]
        Element3 --> ElementN["..."] 
        ElementN --> EmptyList["[]"]
    end
```

Sources: [stdlib/list.gr]()

### Key Operations

```mermaid
flowchart TD
    subgraph "List Operations"
        Creation["Creation:
        [] (empty list)
        [item, ...list] (cons)
        init(length, fn)"]
        
        Access["Access:
        head(list)
        tail(list)
        nth(index, list)
        length(list)"]
        
        Transformation["Transformation:
        append(list1, list2)
        reverse(list)
        map(fn, list)
        filter(fn, list)"]
        
        Traversal["Traversal:
        forEach(fn, list)
        reduce(fn, initial, list)
        every(fn, list)
        some(fn, list)"]
    end
```

Sources: [stdlib/list.gr:23-32](), [stdlib/list.gr:47-60](), [stdlib/list.gr:71-79](), [stdlib/list.gr:106-111](), [stdlib/list.gr:123-127](), [stdlib/list.gr:150-155]()

### Common List Functions

| Function | Description | Time Complexity |
|----------|-------------|----------------|
| `length` | Get the number of elements | O(n) |
| `init` | Create a new list using initializer function | O(n) |
| `head` | Get the first element | O(1) |
| `tail` | Get all elements except the first | O(1) |
| `nth` | Get element at index | O(n) |
| `append` | Combine two lists | O(n) |
| `map` | Transform elements with a function | O(n) |
| `forEach` | Iterate over elements | O(n) |
| `filter` | Create a new list with elements that satisfy a condition | O(n) |
| `reduce` | Combine elements using a reducer function | O(n) |
| `reverse` | Create a reversed copy of the list | O(n) |

Sources: [stdlib/list.gr:23-32](), [stdlib/list.gr:47-60](), [stdlib/list.gr:71-79](), [stdlib/list.gr:106-111](), [stdlib/list.gr:194-199](), [stdlib/list.gr:300-305](), [stdlib/list.gr:334-342](), [stdlib/list.gr:377-382](), [stdlib/list.gr:441-446](), [stdlib/list.gr:150-155]()

### Pattern Matching

Lists in Grain support pattern matching, which is a powerful way to work with lists:

```grain
match (myList) {
  [] => "Empty list",
  [head, ...tail] => "First element: " ++ toString(head),
}
```

Sources: [stdlib/list.gr:24-31](), [stdlib/list.gr:150-154](), [stdlib/list.gr:177-181](), [stdlib/list.gr:194-198]()

## Map

Maps are collections of key-value pairs that provide efficient lookup, insertion, and deletion. Grain's Map implementation uses a hash table under the hood.

```mermaid
flowchart TD
    subgraph "Map Structure"
        Map["Map"]
        Buckets["Hash Buckets"]
        
        Map --> Buckets
        
        subgraph "Bucket Array"
            Bucket1["Bucket 0"]
            Bucket2["Bucket 1"]
            Bucket3["Bucket 2"]
            BucketN["Bucket n-1"]
        end
        
        Buckets --> Bucket1
        Buckets --> Bucket2
        Buckets --> Bucket3
        Buckets --> BucketN
        
        Bucket2 --> Entry1["Entry: (key1, value1)"]
        Entry1 --> Entry2["Entry: (key2, value2)"]
    end
```

Sources: [stdlib/map.gr:20-31](), [stdlib/map.gr:55-59](), [stdlib/map.gr:61-65]()

### Key Operations

```mermaid
flowchart TD
    subgraph "Map Operations"
        Creation["Creation:
        make(size)"]
        
        Access["Access:
        get(key, map)
        contains(key, map)
        size(map)
        isEmpty(map)"]
        
        Modification["Modification:
        set(key, value, map)
        remove(key, map)
        update(key, fn, map)
        clear(map)"]
        
        Traversal["Traversal:
        forEach(fn, map)
        reduce(fn, initial, map)
        keys(map)
        values(map)
        toList(map)"]
    end
```

Sources: [stdlib/map.gr:55-59](), [stdlib/map.gr:182-191](), [stdlib/map.gr:213-222](), [stdlib/map.gr:137-160](), [stdlib/map.gr:246-266](), [stdlib/map.gr:342-347](), [stdlib/map.gr:367-373]()

### Common Map Functions

| Function | Description | Time Complexity |
|----------|-------------|----------------|
| `make` | Create a new map | O(1) |
| `size` | Get the number of entries | O(1) |
| `get` | Get the value for a key | O(1) average |
| `set` | Add or update a key-value pair | O(1) average |
| `remove` | Remove a key-value pair | O(1) average |
| `contains` | Check if a key exists | O(1) average |
| `forEach` | Iterate over key-value pairs | O(n) |
| `keys` | Get all keys | O(n) |
| `values` | Get all values | O(n) |
| `toList` | Convert to a list of key-value pairs | O(n) |

Sources: [stdlib/map.gr:55-59](), [stdlib/map.gr:182-191](), [stdlib/map.gr:137-160](), [stdlib/map.gr:246-266](), [stdlib/map.gr:213-222](), [stdlib/map.gr:342-347]()

### Immutable Maps

Immutable maps provide all operations that don't mutate the map, plus immutable versions of mutating operations.

```grain
// Mutable map example
let map = Map.make()
Map.set("key", "value", map)  // Modifies map in-place

// Immutable map example
from "map" include Map
let map = Map.Immutable.empty
let newMap = Map.Immutable.set("key", "value", map)  // Returns a new map
```

Sources: [stdlib/map.gr:397-633](), [compiler/test/stdlib/map.test.gr:278-455]()

## Set

Sets are collections of unique values with efficient lookup, insertion, and deletion. Grain's Set implementation uses a hash table similar to Map.

```mermaid
flowchart TD
    subgraph "Set Structure"
        Set["Set"]
        Buckets["Hash Buckets"]
        
        Set --> Buckets
        
        subgraph "Bucket Array"
            Bucket1["Bucket 0"]
            Bucket2["Bucket 1"]
            Bucket3["Bucket 2"]
            BucketN["Bucket n-1"]
        end
        
        Buckets --> Bucket1
        Buckets --> Bucket2
        Buckets --> Bucket3
        Buckets --> BucketN
        
        Bucket2 --> Value1["Value1"]
        Value1 --> Value2["Value2"]
    end
```

Sources: [stdlib/set.gr:15-24]()

### Key Operations

```mermaid
flowchart TD
    subgraph "Set Operations"
        Creation["Creation:
        make(size)
        fromList(list)
        fromArray(array)"]
        
        Access["Access:
        contains(value, set)
        size(set)
        isEmpty(set)"]
        
        Modification["Modification:
        add(value, set)
        remove(value, set)
        clear(set)"]
        
        SetOperations["Set Operations:
        union(set1, set2)
        diff(set1, set2)
        intersect(set1, set2)"]
        
        Traversal["Traversal:
        forEach(fn, set)
        reduce(fn, initial, set)
        toList(set)
        toArray(set)"]
    end
```

Sources: [stdlib/set.gr:35-53](), [stdlib/set.gr:95-104](), [stdlib/set.gr:121-136](), [stdlib/set.gr:156-176](), [stdlib/set.gr:212-234](), [stdlib/set.gr:254-261]()

### Common Set Functions

| Function | Description | Time Complexity |
|----------|-------------|----------------|
| `make` | Create a new set | O(1) |
| `size` | Get the number of values | O(1) |
| `add` | Add a value | O(1) average |
| `remove` | Remove a value | O(1) average |
| `contains` | Check if a value exists | O(1) average |
| `union` | Create a set with elements from either set | O(n+m) |
| `intersect` | Create a set with elements common to both sets | O(n+m) |
| `diff` | Create a set with elements in first set but not second | O(n+m) |
| `forEach` | Iterate over values | O(n) |
| `toList` | Convert to a list | O(n) |

Sources: [stdlib/set.gr:35-53](), [stdlib/set.gr:95-104](), [stdlib/set.gr:121-136](), [stdlib/set.gr:156-176](), [stdlib/set.gr:212-234]()

### Immutable Sets

Like maps, sets also offer an immutable variant:

```grain
// Mutable set example
let set = Set.make()
Set.add("value", set)  // Modifies set in-place

// Immutable set example
from "set" include Set
let set = Set.Immutable.empty
let newSet = Set.Immutable.add("value", set)  // Returns a new set
```

Sources: [stdlib/set.gr:343-578](), [compiler/test/stdlib/set.test.gr:162-307]()

## Queue

Queues are First-In-First-Out (FIFO) data structures where elements are added to the end and removed from the beginning.

```mermaid
flowchart LR
    subgraph "Queue Structure"
        Queue["Queue"]
        Head["Head Index"]
        Tail["Tail Index"]
        Array["Circular Array"]
        
        Queue --> Head
        Queue --> Tail
        Queue --> Array
        
        Head --> ArrayPos1["Position in Array"]
        Tail --> ArrayPos2["Position in Array"]
        
        subgraph "Elements"
            E1["Element 1"]
            E2["Element 2"]
            E3["Element 3"]
            E4["..."]
        end
        
        ArrayPos1 --> E1
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
```

Sources: [stdlib/queue.gr:27-32]()

### Key Operations

```mermaid
flowchart TD
    subgraph "Queue Operations"
        Creation["Creation:
        make(size)
        fromList(list)
        fromArray(array)"]
        
        Access["Access:
        peek(queue)
        size(queue)
        isEmpty(queue)"]
        
        Modification["Modification:
        push(value, queue)
        pop(queue)
        clear(queue)"]
        
        Conversion["Conversion:
        toList(queue)
        toArray(queue)
        copy(queue)"]
    end
```

Sources: [stdlib/queue.gr:48-50](), [stdlib/queue.gr:76-76](), [stdlib/queue.gr:92-94](), [stdlib/queue.gr:110-134](), [stdlib/queue.gr:150-159](), [stdlib/queue.gr:176-181](), [stdlib/queue.gr:218-228](), [stdlib/queue.gr:265-292]()

### Common Queue Functions

| Function | Description | Time Complexity |
|----------|-------------|----------------|
| `make` | Create a new queue | O(1) |
| `size` | Get the number of elements | O(1) |
| `isEmpty` | Check if queue is empty | O(1) |
| `peek` | View the first element without removing | O(1) |
| `push` | Add element to the end | O(1) amortized |
| `pop` | Remove and return first element | O(1) |
| `clear` | Remove all elements | O(n) |
| `toList` | Convert to a list | O(n) |
| `toArray` | Convert to an array | O(n) |

Sources: [stdlib/queue.gr:48-50](), [stdlib/queue.gr:76-76](), [stdlib/queue.gr:63-63](), [stdlib/queue.gr:92-94](), [stdlib/queue.gr:110-134](), [stdlib/queue.gr:150-159](), [stdlib/queue.gr:176-181](), [stdlib/queue.gr:218-228](), [stdlib/queue.gr:265-292]()

### Immutable Queues

Grain also provides an immutable queue implementation:

```grain
// Mutable queue example
let queue = Queue.make()
Queue.push("value", queue)  // Modifies queue in-place

// Immutable queue example
from "queue" include Queue
let queue = Queue.Immutable.empty
let newQueue = Queue.Immutable.push("value", queue)  // Returns a new queue
```

Sources: [stdlib/queue.gr:375-641](), [compiler/test/stdlib/queue.test.gr:207-347]()

## Stack

Stacks are Last-In-First-Out (LIFO) data structures where elements are both added and removed from the end.

```mermaid
flowchart TD
    subgraph "Stack Structure"
        Stack["Stack"]
        Size["Size"]
        Array["Array"]
        
        Stack --> Size
        Stack --> Array
        
        subgraph "Elements"
            E3["Element Top"]
            E2["Element Middle"]
            E1["Element Bottom"]
        end
        
        Array --> E1
        Array --> E2
        Array --> E3
        
        Push["push()"] --> E3
        E3 --> Pop["pop()"]
    end
```

Sources: [stdlib/stack.gr:20-23]()

### Key Operations

```mermaid
flowchart TD
    subgraph "Stack Operations"
        Creation["Creation:
        make(size)
        fromList(list)
        fromArray(array)"]
        
        Access["Access:
        peek(stack)
        size(stack)
        isEmpty(stack)"]
        
        Modification["Modification:
        push(value, stack)
        pop(stack)
        clear(stack)"]
        
        Conversion["Conversion:
        toList(stack)
        toArray(stack)
        copy(stack)"]
    end
```

Sources: [stdlib/stack.gr:36-38](), [stdlib/stack.gr:58-58](), [stdlib/stack.gr:68-70](), [stdlib/stack.gr:80-93](), [stdlib/stack.gr:103-110](), [stdlib/stack.gr:119-129](), [stdlib/stack.gr:163-173](), [stdlib/stack.gr:209-236]()

### Common Stack Functions

| Function | Description | Time Complexity |
|----------|-------------|----------------|
| `make` | Create a new stack | O(1) |
| `size` | Get the number of elements | O(1) |
| `isEmpty` | Check if stack is empty | O(1) |
| `peek` | View the top element without removing | O(1) |
| `push` | Add element to the top | O(1) amortized |
| `pop` | Remove and return top element | O(1) |
| `clear` | Remove all elements | O(n) |
| `toList` | Convert to a list | O(n) |
| `toArray` | Convert to an array | O(n) |

Sources: [stdlib/stack.gr:36-38](), [stdlib/stack.gr:58-58](), [stdlib/stack.gr:48-48](), [stdlib/stack.gr:68-70](), [stdlib/stack.gr:80-93](), [stdlib/stack.gr:103-110](), [stdlib/stack.gr:119-129](), [stdlib/stack.gr:163-173](), [stdlib/stack.gr:209-236]()

### Immutable Stacks

Grain also provides an immutable stack implementation:

```grain
// Mutable stack example
let stack = Stack.make()
Stack.push("value", stack)  // Modifies stack in-place

// Immutable stack example
from "stack" include Stack
let stack = Stack.Immutable.empty
let newStack = Stack.Immutable.push("value", stack)  // Returns a new stack
```

Sources: [stdlib/stack.gr:275-541](), [compiler/test/stdlib/stack.test.gr:149-279]()

## Collection Performance Comparison

The following table summarizes the performance characteristics of each collection type:

| Operation | Array | List | Map | Set | Queue | Stack |
|-----------|-------|------|-----|-----|-------|-------|
| Access by index | O(1) | O(n) | - | - | - | - |
| Access first/front | O(1) | O(1) | - | - | O(1) | - |
| Access last/top | O(1) | O(n) | - | - | - | O(1) |
| Insert at beginning | O(n) | O(1) | - | - | - | - |
| Insert at end | O(n)* | O(n) | - | - | O(1)* | O(1)* |
| Insert at index | O(n) | O(n) | - | - | - | - |
| Remove from beginning | O(n) | O(1) | - | - | O(1) | - |
| Remove from end | O(1)* | O(n) | - | - | - | O(1) |
| Add key-value/element | - | - | O(1)* | O(1)* | - | - |
| Lookup by key/element | - | - | O(1)* | O(1)* | - | - |
| Remove by key/element | - | - | O(1)* | O(1)* | - | - |

\* amortized

Sources: [stdlib/array.gr](), [stdlib/list.gr](), [stdlib/map.gr](), [stdlib/set.gr](), [stdlib/queue.gr](), [stdlib/stack.gr]()

## Choosing the Right Collection

The choice of collection depends on your specific use case:

| Collection | Best For | 
|------------|----------|
| **Array** | Random access, frequent reads, infrequent modifications |
| **List** | Sequential access, frequent prepends, recursive algorithms |
| **Map** | Key-value lookups, associative data |
| **Set** | Unique values, membership testing |
| **Queue** | Processing items in order (FIFO) |
| **Stack** | Processing items in reverse order (LIFO), undo operations |

### Mutable vs Immutable Considerations

- **Mutable Collections**: More efficient for frequent updates but require careful handling in concurrent or complex code
- **Immutable Collections**: Safer for concurrent code and easier reasoning about state but may be less efficient for frequent updates

Sources: [stdlib/array.gr](), [stdlib/list.gr](), [stdlib/map.gr](), [stdlib/set.gr](), [stdlib/queue.gr](), [stdlib/stack.gr]()

---

# Page: Byte Handling and Buffers

# Byte Handling and Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/test/stdlib/buffer.test.gr](compiler/test/stdlib/buffer.test.gr)
- [compiler/test/stdlib/bytes.test.gr](compiler/test/stdlib/bytes.test.gr)
- [stdlib/buffer.gr](stdlib/buffer.gr)
- [stdlib/buffer.md](stdlib/buffer.md)
- [stdlib/bytes.gr](stdlib/bytes.gr)
- [stdlib/bytes.md](stdlib/bytes.md)
- [stdlib/runtime/unsafe/offsets.gr](stdlib/runtime/unsafe/offsets.gr)
- [stdlib/runtime/unsafe/offsets.md](stdlib/runtime/unsafe/offsets.md)
- [stdlib/runtime/utf8.gr](stdlib/runtime/utf8.gr)
- [stdlib/runtime/utf8.md](stdlib/runtime/utf8.md)

</details>



This page documents Grain's facilities for handling binary data through the Bytes and Buffer modules. These modules provide essential functionality for working with low-level binary data, supporting both fixed-size immutable byte sequences and dynamically resizable buffers.

## Overview

Grain provides two main abstractions for working with binary data:

1. **Bytes**: Fixed-size, mutable sequences of bytes
2. **Buffers**: Dynamically resizable containers that automatically expand as data is added

Together, these modules form the foundation for binary data processing in Grain, enabling operations like:
- Reading and writing binary file formats
- Network protocol implementation
- Memory-efficient data storage
- UTF-8 text processing

```mermaid
flowchart TD
    subgraph "Binary Data Handling"
        Bytes["Bytes Module"]
        Buffer["Buffer Module"]
        Memory["Low-level Memory Access"]
        UTF8["UTF-8 Encoding/Decoding"]
    end

    Buffer -->|"Uses for storage"| Bytes
    Bytes -->|"Uses"| Memory
    Buffer -->|"Uses"| Memory
    Bytes -->|"Uses for text operations"| UTF8
    Buffer -->|"Uses for text operations"| UTF8
    
    User["User Code"] -->|"Fixed-size binary data"| Bytes
    User -->|"Growing binary data"| Buffer
```

Sources:
- [stdlib/bytes.gr:1-13]()
- [stdlib/buffer.gr:1-35]()

## Memory Model and Representation

Bytes and Buffers have distinct internal representations designed to support their different usage patterns.

### Bytes Representation

A Bytes value is represented as a heap-allocated structure containing:
- A length field: The number of bytes in the sequence
- A data section: The actual bytes in the sequence

```mermaid
flowchart LR
    subgraph "Bytes Heap Structure"
        direction TB
        Header["Header"]
        LenField["Length Field\n(4 bytes offset)"]
        DataSection["Data Section\n(8 bytes offset)"]
    end
    
    User["User Code"] -->|"Bytes.make(n)"| Bytes
    Bytes -->|"Memory Layout"| Header
    Header --> LenField
    LenField --> DataSection
```

Sources:
- [stdlib/runtime/unsafe/offsets.gr:17-18]()
- [stdlib/bytes.gr:89-96]()

### Buffer Representation

A Buffer is a record containing:
- Current length (`len`): Number of bytes currently in the buffer
- Initial size (`initialSize`): The starting size used during creation
- Data (`data`): A Bytes value that stores the actual content

When more space is needed, the buffer automatically grows its underlying Bytes storage.

```mermaid
flowchart TD
    subgraph "Buffer Structure"
        BufRecord["Buffer Record"]
        Len["mut len: Number"]
        InitSize["initialSize: Number"]
        Data["mut data: Bytes"]
    end
    
    BufRecord --> Len
    BufRecord --> InitSize
    BufRecord --> Data
    Data -->|"Stores content in"| BytesObj["Bytes Object"]
    
    User["User Code"] -->|"Buffer.make(size)"| BufRecord
    Grow["autogrow function"] -->|"Resizes when needed"| Data
```

Sources:
- [stdlib/buffer.gr:31-35]()
- [stdlib/buffer.gr:50-70]()

## Core Operations

### Bytes Module

The Bytes module provides fundamental operations for working with fixed-size byte sequences.

#### Creation and Basic Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| `make` | Creates a new byte sequence of specified size | `Bytes.make(10)` |
| `empty` | An empty byte sequence | `Bytes.empty` |
| `fromString` | Creates bytes from a string | `Bytes.fromString("Hello")` |
| `length` | Gets the length of the sequence | `Bytes.length(bytes)` |
| `copy` | Creates a copy of a byte sequence | `Bytes.copy(bytes)` |
| `slice` | Creates a subset of bytes | `Bytes.slice(0, 5, bytes)` |
| `concat` | Combines two byte sequences | `Bytes.concat(bytes1, bytes2)` |

Sources:
- [stdlib/bytes.gr:89-146]()
- [stdlib/bytes.gr:179-363]()

#### Data Access and Modification

Bytes provides methods to read and write various data types:

| Data Type | Get Method | Set Method |
|-----------|------------|------------|
| UTF-8 Character | `getChar` | `setChar` |
| 8-bit signed integer | `getInt8` | `setInt8` |
| 8-bit unsigned integer | `getUint8` | `setUint8` |
| 16-bit signed integer | `getInt16` | `setInt16` |
| 16-bit unsigned integer | `getUint16` | `setUint16` |
| 32-bit signed integer | `getInt32` | `setInt32` |
| 32-bit unsigned integer | `getUint32` | `setUint32` |
| 32-bit float | `getFloat32` | `setFloat32` |
| 64-bit signed integer | `getInt64` | `setInt64` |
| 64-bit unsigned integer | `getUint64` | `setUint64` |
| 64-bit float | `getFloat64` | `setFloat64` |

Sources:
- [stdlib/bytes.gr:427-1035]()

### Buffer Module

The Buffer module builds on Bytes to provide a dynamically resizable container.

#### Creation and Management

| Operation | Description | Example |
|-----------|-------------|---------|
| `make` | Creates a new buffer with initial size | `Buffer.make(64)` |
| `length` | Gets the current byte count | `Buffer.length(buffer)` |
| `clear` | Clears data (keeps size) | `Buffer.clear(buffer)` |
| `reset` | Empties and deallocates (returns to initial size) | `Buffer.reset(buffer)` |
| `truncate` | Shortens to specified length | `Buffer.truncate(10, buffer)` |

Sources:
- [stdlib/buffer.gr:150-244]()

#### Conversion Operations

| Operation | Description |
|-----------|-------------|
| `toBytes` | Converts entire buffer to Bytes |
| `toBytesSlice` | Converts portion of buffer to Bytes |
| `toString` | Converts buffer contents to String |
| `toStringSlice` | Converts portion of buffer to String |

Sources:
- [stdlib/buffer.gr:258-321]()

#### Adding Data

Buffer provides various methods to append data:

| Operation | Description |
|-----------|-------------|
| `addBytes` | Appends a byte sequence |
| `addString` | Appends a string |
| `addChar` | Appends a character |
| `addCharFromCodePoint` | Appends a character from code point |
| `addStringSlice` | Appends part of a string |
| `addBytesSlice` | Appends part of a byte sequence |
| `addBuffer` | Appends another buffer |
| `addBufferSlice` | Appends part of another buffer |

Sources:
- [stdlib/buffer.gr:335-551]()

Like Bytes, Buffer also provides type-specific append operations (`addInt8`, `addUint8`, etc.) for all the numeric types.

Sources:
- [stdlib/buffer.gr:615-1211]()

## Auto-growing Mechanism

One of the key features of Buffer is its ability to automatically resize when more space is needed:

```mermaid
flowchart TD
    Start["Add data to buffer"] --> CheckSize{"Is there enough space?"}
    CheckSize -->|"Yes"| AddData["Store data directly"]
    CheckSize -->|"No"| Resize["Calculate new size (double current size)"]
    Resize --> Grow["Grow underlying Bytes"]
    Grow --> AddData
```

The `autogrow` function implements this behavior:
1. Checks if current size is sufficient for the new data
2. If not, doubles the size until enough space is available
3. Resizes the underlying Bytes object

Sources:
- [stdlib/buffer.gr:50-70]()

## UTF-8 Handling

Both modules provide full support for UTF-8 encoded text, implementing proper Unicode scalar value handling:

1. **Variable-width characters**: UTF-8 characters can be 1-4 bytes, and both modules handle this properly
2. **Code point operations**: Methods like `getChar`/`setChar` in Bytes and `addChar` in Buffer work with Unicode code points

```mermaid
flowchart LR
    subgraph "UTF-8 Processing"
        Encode["Encode Unicode to UTF-8"]
        Decode["Decode UTF-8 to Unicode"]
        ByteCount["Calculate UTF-8 byte count"]
    end
    
    Bytes -->|"Uses for character operations"| Decode
    Bytes -->|"Uses for character operations"| Encode
    Buffer -->|"Uses for character operations"| Encode
    
    Encode -->|"Uses"| ByteCount
```

Sources:
- [stdlib/runtime/utf8.gr:25-189]()
- [stdlib/bytes.gr:427-473]()
- [stdlib/buffer.gr:391-417]()

## Usage Patterns

### When to Use Bytes vs Buffer

| Use Bytes when... | Use Buffer when... |
|-------------------|-------------------|
| The size is known in advance | The size might grow |
| Direct memory access is needed | Appending data incrementally |
| Performance is critical | Convenience is more important |
| Implementing low-level operations | Building up content dynamically |

### Common Buffer Patterns

The most common usage pattern for Buffer is to:
1. Create a buffer with `Buffer.make(initialSize)`
2. Add data with various `add*` methods
3. Convert to Bytes or String when the final result is needed

```mermaid
flowchart LR
    subgraph "Typical Buffer Usage"
        Create["Create Buffer\nBuffer.make(size)"]
        Add["Add Data\naddString, addInt32, etc."]
        Convert["Convert Result\ntoBytes() or toString()"]
    end
    
    Create --> Add
    Add -->|"Repeat as needed"| Add
    Add --> Convert
```

Sources:
- [compiler/test/stdlib/buffer.test.gr:235-261]()

## Performance Considerations

When working with binary data in Grain, consider these performance aspects:

1. **Buffer Growth**: Each time a buffer grows, it allocates a new Bytes object and copies data, which can be expensive if it happens frequently. Setting an appropriate initial size can reduce reallocations.

2. **Memory Layout**: Both Bytes and Buffer are heap-allocated, which means accessing their data requires memory indirection.

3. **Batch Operations**: When possible, batch operations together to minimize the number of bounds checks and memory accesses.

4. **UTF-8 Processing**: Character operations involve UTF-8 decoding/encoding, which is more expensive than raw byte operations.

Sources:
- [stdlib/buffer.gr:50-70]()
- [stdlib/bytes.gr:64-76]()

## Error Handling

Both modules use exceptions for error conditions:

| Exception | Meaning |
|-----------|---------|
| `IndexOutOfBounds` | Attempted to access beyond valid range |
| `InvalidArgument` | Invalid parameter (like negative size) |
| `MalformedUnicode` | Invalid UTF-8 sequence when processing characters |

Sources:
- [stdlib/bytes.gr:64-72]()
- [stdlib/buffer.gr:87-90]()
- [stdlib/runtime/utf8.gr:16]()

## Integration with System Interfaces

The Bytes and Buffer modules integrate with other system interfaces:

```mermaid
flowchart TD
    subgraph "Binary Data System Integration"
        Bytes["Bytes Module"]
        Buffer["Buffer Module"]
        File["File Operations"]
        Network["Network I/O"]
        Serialization["Data Serialization"]
    end
    
    File -->|"Read into"| Bytes
    File -->|"Write from"| Bytes
    Bytes -->|"Used by"| Serialization
    Buffer -->|"Used by"| Serialization
    Network -->|"Send/Receive"| Bytes
    Buffer -->|"Builds messages for"| Network
```

Sources:
- [stdlib/bytes.gr:1-13]()
- [stdlib/buffer.gr:1-13]()

## Summary

Grain's byte handling modules provide a comprehensive set of tools for working with binary data:

- **Bytes**: Fixed-size, direct byte sequences for low-level operations
- **Buffer**: Dynamically resizable byte containers for building content incrementally

These modules form the foundation for binary data processing in Grain, supporting everything from simple string manipulation to complex binary protocol implementation.

---

# Page: System Interfaces

# System Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/test/stdlib/random.test.gr](compiler/test/stdlib/random.test.gr)
- [compiler/test/suites/stdlib.re](compiler/test/suites/stdlib.re)
- [compiler/test/test-data/bar.txt](compiler/test/test-data/bar.txt)

</details>



This page documents the system interfaces available in the Grain programming language that allow interaction with the operating system and external environment. These interfaces provide functionality for working with files, processes, random number generation, and time. They serve as a bridge between Grain applications and the underlying system resources through WebAssembly System Interface (WASI).

For information about byte handling and buffer management that may be used alongside these system interfaces, see [Byte Handling and Buffers](#3.5).

## Overview of System Interfaces

Grain provides several system interfaces through its standard library, primarily implemented as WASI modules. These interfaces allow Grain programs to interact with the underlying system in a platform-independent way.

```mermaid
graph TD
    Application["Grain Application"] --> FileModule["File Module\n(wasi/file)"]
    Application --> ProcessModule["Process Module\n(wasi/process)"]
    Application --> RandomModule["Random Module\n(random & wasi/random)"]
    Application --> TimeModule["Time Module\n(wasi/time)"]
    
    FileModule --> WASI["WebAssembly System Interface (WASI)"]
    ProcessModule --> WASI
    RandomModule --> WASI
    TimeModule --> WASI
    
    WASI --> HostSystem["Host System Resources"]
```

Sources: [compiler/test/suites/stdlib.re:109-112]()

## File System Interface

The File module provides functionality for file system operations, including reading from and writing to files, and manipulating file descriptors.

### Core File Operations

```mermaid
flowchart LR
    subgraph "File Module"
        Open["open()"] --> FD["File Descriptor"]
        FD --> Read["fdRead()"]
        FD --> Write["fdWrite()"]
        FD --> Close["fdClose()"]
        FD --> Seek["fdSeek()"]
        
        PredefinedFD["Predefined File Descriptors"]
        PredefinedFD --> Stdin["stdin"]
        PredefinedFD --> Stdout["stdout"]
        PredefinedFD --> Stderr["stderr"]
    end
```

Sources: [compiler/test/suites/stdlib.re:65-74]()

### File Usage Example

The File module allows writing to standard output using `fdWrite`. This is demonstrated in the following example:

```
from "bytes" include Bytes
from "wasi/file" include File
ignore(File.fdWrite(File.stdout, Bytes.fromString("enterthe")))
print(void)
```

This prints "enterthevoid" to standard output (the text "enterthe" written using File.fdWrite followed by "void" from the print function).

Sources: [compiler/test/suites/stdlib.re:65-74]()

## Process Interface

The Process module provides functionality for process management and interaction with the OS process environment.

```mermaid
flowchart TD
    subgraph "Process Module"
        Args["args()"] --> |"Returns program arguments"| ArgsList["List of arguments"]
        Env["env()"] --> |"Returns environment variables"| EnvVars["Environment variables"]
        Exit["exit()"] --> |"Terminates process with code"| OS["Operating System"]
        ExecCommand["exec()"] --> |"Executes command"| NewProcess["New Process"]
    end
```

The Process module is tested in the Grain test suite, suggesting it provides essential functionality for process management.

Sources: [compiler/test/suites/stdlib.re:110]()

## Random Number Generation

Grain provides random number generation through two related modules:

1. The general `random` module
2. The WASI-specific `wasi/random` module

### Random Module API

```mermaid
flowchart LR
    subgraph "Random Module"
        Make["make()"] --> |"Create RNG with seed"| RNG["Random Number Generator"]
        RNG --> NextUint32["nextUint32()"]
        RNG --> NextUint64["nextUint64()"]
        RNG --> NextUint32Range["nextUint32InRange()"]
        RNG --> NextUint64Range["nextUint64InRange()"]
    end
```

The Random module allows creating a deterministic random number generator with a seed. This ensures reproducible random sequences when needed.

### Random Usage Example

```
let rng1 = Random.make(0xf00uL)
let value1 = Random.nextUint32(rng1)  // Returns 833494444ul
let value2 = Random.nextUint32(rng1)  // Returns 2548774292ul

// Generate random numbers within a range
let rangeValue = Random.nextUint32InRange(rng1, 5ul, 20ul)  // Returns a value between 5 and 20
```

The module supports generating 32-bit and 64-bit unsigned integers, both as raw values and within specified ranges.

Sources: [compiler/test/stdlib/random.test.gr:1-28](), [compiler/test/suites/stdlib.re:111]()

## Time Interface

The Time module provides functionality for working with dates, times, and durations.

```mermaid
flowchart TD
    subgraph "Time Module"
        Now["now()"] --> |"Returns current time"| CurrentTime["Current timestamp"]
        Sleep["sleep()"] --> |"Suspends execution"| Thread["Thread execution"]
        TimeOps["Time operations"] --> Format["format()"]
        TimeOps --> Parse["parse()"]
        TimeOps --> Compare["compare()"]
    end
```

The Time module provides functions for getting the current time, suspending execution for a specified duration, and performing various time-related operations.

Sources: [compiler/test/suites/stdlib.re:112]()

## Integration with WASI

Grain's system interfaces are built on top of the WebAssembly System Interface (WASI), which provides a standardized way for WebAssembly programs to interact with the host system.

```mermaid
flowchart TB
    subgraph "Grain System Interfaces"
        File["File Module"]
        Process["Process Module"]
        Random["Random Module"]
        Time["Time Module"]
    end
    
    subgraph "WASI API Layers"
        FileWASI["wasi_snapshot_preview1\nfd_* functions"]
        ProcWASI["wasi_snapshot_preview1\nproc_* functions"]
        RandomWASI["wasi_snapshot_preview1\nrandom_get"]
        TimeWASI["wasi_snapshot_preview1\nclock_* functions"]
    end
    
    File --> FileWASI
    Process --> ProcWASI
    Random --> RandomWASI
    Time --> TimeWASI
    
    FileWASI --> HostSystem["Host System"]
    ProcWASI --> HostSystem
    RandomWASI --> HostSystem
    TimeWASI --> HostSystem
```

This architecture allows Grain programs to be portable across different platforms while still having access to system-level functionality. The WASI layer abstracts the details of the underlying system, providing a consistent interface for Grain programs.

Sources: [compiler/test/suites/stdlib.re:109-112]()

## System Interface Dependencies

The system interfaces may depend on other modules in the Grain standard library, particularly for data handling.

| System Interface | Key Dependencies | Purpose |
|-----------------|------------------|---------|
| File            | Bytes           | For binary data handling when reading/writing files |
| Process         | String, List    | For handling command arguments and environment variables |
| Random          | (None)          | Self-contained with minimal dependencies |
| Time            | String          | For time formatting and parsing |

Sources: [compiler/test/suites/stdlib.re:65-74]()

## Testing System Interfaces

Grain includes comprehensive tests for system interfaces to ensure they work correctly across different platforms:

```mermaid
flowchart LR
    subgraph "System Interface Tests"
        FileTest["wasi.file.test"]
        ProcessTest["wasi.process.test"]
        RandomTest["wasi.random.test"]
        TimeTest["wasi.time.test"]
    end
    
    subgraph "Test Runner"
        Runner["TestFramework"]
    end
    
    FileTest --> Runner
    ProcessTest --> Runner
    RandomTest --> Runner
    TimeTest --> Runner
    
    Runner --> TestResults["Test Results"]
```

The test suite helps ensure the reliability and functionality of the system interfaces. Each module has its own dedicated test file that validates its behavior.

Sources: [compiler/test/suites/stdlib.re:109-112]()

## Summary

Grain's system interfaces provide a comprehensive set of tools for interacting with the underlying system through the WebAssembly System Interface (WASI). These interfaces cover file operations, process management, random number generation, and time-related functionality, enabling Grain programs to access system resources in a portable way.

When using these interfaces, it's important to remember that their capabilities may be limited by the WASI implementation of the host environment, particularly in more restrictive contexts like browsers.

---

# Page: CLI and Tools

# CLI and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/bin/exec.js](cli/bin/exec.js)
- [cli/bin/grain.js](cli/bin/grain.js)
- [cli/bin/grainc.js](cli/bin/grainc.js)
- [cli/bin/graindoc.js](cli/bin/graindoc.js)
- [cli/bin/grainformat.js](cli/bin/grainformat.js)
- [cli/bin/pkg.js](cli/bin/pkg.js)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This page documents the command-line interface (CLI) and associated tools for the Grain programming language. It covers the CLI commands, options, and how they interact with various tools such as the compiler, formatter, documentation generator, and language server.

## Overview

The Grain CLI provides a unified interface to the various tools in the Grain ecosystem. It's implemented in JavaScript and runs on Node.js, providing a consistent interface to the underlying Grain tools, which are implemented in OCaml and compiled to both native executables and JavaScript.

### CLI Architecture Diagram

```mermaid
flowchart TD
    grainCLI["grain CLI"] --> grainCompile["grain compile"]
    grainCLI --> grainRun["grain run"]
    grainCLI --> grainDoc["grain doc"]
    grainCLI --> grainFormat["grain format"]
    grainCLI --> grainLSP["grain lsp"]
    
    grainCompile --> graincExe["grainc executable"]
    grainRun --> graincExe
    grainRun --> wasmRuntime["WebAssembly Runtime"]
    grainDoc --> graindocExe["graindoc executable"]
    grainFormat --> grainformatExe["grainformat executable"]
    grainLSP --> grainlspExe["grainlsp executable"]
    
    graincExe --> wasmFile["WebAssembly (.wasm)"]
    wasmRuntime --> wasmFile
```

Sources: [cli/bin/grain.js](), [cli/package.json](), [compiler/esy.json:4-22]()

## The `grain` Command Structure

The main `grain` command serves as the entry point for all Grain operations. When invoked without a subcommand, it defaults to compiling and running a Grain program.

### Subcommands

| Command | Description |
| ------- | ----------- |
| `compile` | Compile a Grain program into WebAssembly |
| `run` | Run a compiled WebAssembly file |
| `lsp` | Start the Grain Language Server Protocol server |
| `doc` | Generate documentation for a Grain file or directory |
| `format` | Format a Grain file |

Sources: [cli/bin/grain.js:188-229]()

### Common Options

The `grain` command and its subcommands support various global options:

| Option | Description |
| ------ | ----------- |
| `-I, --include-dirs <dirs>` | Add additional dependency include directories |
| `-S, --stdlib <path>` | Override the standard library with your own |
| `--initial-memory-pages <size>` | Initial number of WebAssembly memory pages |
| `--maximum-memory-pages <size>` | Maximum number of WebAssembly memory pages |
| `--release` | Compile using the release profile (production mode) |
| `--debug` | Compile with debugging information |
| `--wat` | Additionally produce a WebAssembly Text (.wat) file |
| `--verbose` | Print information at various stages of compilation |
| `--no-color` | Disable colored output |
| `--no-wasm-tail-call` | Disables tail-call optimization |
| `--no-gc` | Turn off reference counting garbage collection |

Sources: [cli/bin/grain.js:86-153]()

## Compiling Grain Programs

The `grain compile` command compiles a Grain program into a WebAssembly module.

```
grain compile [options] <file>
```

### Compilation-Specific Options

| Option | Description |
| ------ | ----------- |
| `-o <filename>` | Output filename |
| `--single-file` | Compile a single file without compiling dependencies |
| `--use-start-section` | Replaces the _start export with a start section during linking |
| `--no-link` | Disable static linking |

Sources: [cli/bin/grain.js:192-201]()

### Compilation Process Diagram

```mermaid
flowchart LR
    grainFile[".gr File"] --> grainCompile["grain compile"]
    grainCompile --> execGrainc["execGrainc()"]
    execGrainc --> graincExe["grainc.exe/js"]
    graincExe --> wasmOutput["WebAssembly (.wasm)"]
```

Sources: [cli/bin/exec.js:40-49]()

## Running Grain Programs

The `grain run` command executes a compiled WebAssembly module.

```
grain run [options] <file>
```

### Runtime Options

| Option | Description |
| ------ | ----------- |
| `--dir <dir...>` | Directory to preopen for WASI access |
| `--env <env...>` | WASI environment variables |

Sources: [cli/bin/grain.js:204-208](), [cli/bin/exec.js:139-150]()

### Execution Flow Diagram

```mermaid
flowchart TD
    userCode["User Code (.gr)"] --> grainCommand["grain program.gr"]
    grainCommand --> execGrainc["execGrainc()"]
    execGrainc --> graincExe["grainc.exe/js"]
    graincExe --> wasmFile["program.wasm"]
    wasmFile --> execGrainrun["execGrainrun()"]
    execGrainrun --> grainrunJs["grainrun.js"]
    grainrunJs --> programOutput["Program Output"]
```

Sources: [cli/bin/grain.js:173-186](), [cli/bin/exec.js:132-166]()

## Documentation Generation

The `grain doc` command generates documentation from doc comments in Grain files.

```
grain doc [options] <file|dir>
```

### Documentation Options

| Option | Description |
| ------ | ----------- |
| `--current-version <version>` | Version used for `@since` and `@history` attributes |
| `-o <file\|dir>` | Output file or directory |

Sources: [cli/bin/grain.js:216-223](), [cli/bin/exec.js:66-75]()

## Code Formatting

The `grain format` command formats Grain code according to the language style guide.

```
grain format [options] <file|dir>
```

### Formatting Options

| Option | Description |
| ------ | ----------- |
| `-o <file\|dir>` | Output file or directory |

Sources: [cli/bin/grain.js:226-229](), [cli/bin/exec.js:92-101]()

## Language Server Protocol (LSP)

The `grain lsp` command starts a Language Server Protocol server that editors can connect to.

```
grain lsp
```

This provides language features like code completion, hover information, and jump-to-definition in editors that support the Language Server Protocol.

Sources: [cli/bin/grain.js:210-213](), [cli/bin/exec.js:118-122]()

## Implementation Details

The Grain CLI is implemented as a JavaScript wrapper around several core tools. Each command is mapped to a corresponding executable that performs the actual work.

### Tool Implementation Flow

```mermaid
flowchart TD
    grainJs["grain.js (Command Parsing)"] --> execJs["exec.js (Tool Execution)"]
    
    execJs --> execGrainc["execGrainc()"]
    execJs --> execGraindoc["execGraindoc()"]
    execJs --> execGrainformat["execGrainformat()"]
    execJs --> execGrainlsp["execGrainlsp()"]
    execJs --> execGrainrun["execGrainrun()"]
    
    execGrainc --> getGrainc["getGrainc()"]
    execGraindoc --> getGraindoc["getGraindoc()"]
    execGrainformat --> getGrainformat["getGrainformat()"]
    execGrainlsp --> getGrainlsp["getGrainlsp()"]
    execGrainrun --> getGrainrun["getGrainrun()"]
    
    getGrainc --> grainc["grainc.exe (native or js)"]
    getGraindoc --> graindoc["graindoc.exe (native or js)"]
    getGrainformat --> grainformat["grainformat.exe (native or js)"]
    getGrainlsp --> grainlsp["grainlsp.exe (native or js)"]
    getGrainrun --> grainrun["grainrun.js"]
```

Sources: [cli/bin/grain.js](), [cli/bin/exec.js:25-39](), [cli/bin/exec.js:51-65](), [cli/bin/exec.js:77-91](), [cli/bin/exec.js:103-116](), [cli/bin/exec.js:124-130]()

### Executable Resolution

The CLI is designed to work with either native executables or JavaScript versions of the tools:

1. First, it attempts to use the native executable (e.g., `grainc.exe`)
2. If the native executable isn't available, it falls back to the JavaScript version (e.g., `grainc.js`)

This flexibility allows the Grain tools to run in various environments, including those without native compilation support.

```javascript
function getGrainc() {
  const grainc = path.join(__dirname, "grainc.exe");

  if (process.pkg || !fs.existsSync(grainc)) {
    const node = process.execPath;
    const grainc_js = path.join(__dirname, "grainc.js");
    return `"${node}" ${grainc_js}`;
  }

  return `${grainc}`;
}
```

Sources: [cli/bin/exec.js:25-39]()

## Package Structure

The Grain CLI and tools are distributed as npm packages:

```mermaid
flowchart TD
    npmPackage["@grain/cli (npm package)"] --> grainJs["grain.js"]
    npmPackage --> execJs["exec.js"]
    npmPackage --> grainc["grainc.exe/js"]
    npmPackage --> graindoc["graindoc.exe/js"]
    npmPackage --> grainformat["grainformat.exe/js"]
    npmPackage --> grainlsp["grainlsp.exe/js"]
    npmPackage --> grainrun["grainrun.js"]
    npmPackage --> stdlib["@grain/stdlib dependency"]
```

Sources: [cli/package.json:19-21](), [cli/package.json:36-38](), [compiler/package.json:4-7]()

## Typical Workflow

A typical Grain development workflow using the CLI tools looks like:

1. Write Grain code in `.gr` files
2. Format code: `grain format myfile.gr -o myfile.gr`
3. Compile and run in one step: `grain myfile.gr`
4. Generate documentation: `grain doc myfile.gr -o docs/`
5. Use LSP for editor integration: `grain lsp`

This toolchain provides a complete development experience for working with the Grain language.

Sources: [cli/package.json](), [stdlib/package.json:31-32]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [docs/contributor/README.md](docs/contributor/README.md)
- [docs/contributor/data_representations.md](docs/contributor/data_representations.md)
- [grain_shorthand_color.png](grain_shorthand_color.png)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This guide provides an overview of the development process for the Grain programming language, helping you understand how to set up your development environment, build Grain from source, and contribute to the project. For more specific information on building from source code, see [Building from Source](#5.1).

## Project Overview

Grain is a new programming language that compiles to WebAssembly via Binaryen. It is organized as a monorepo containing multiple components:

```mermaid
flowchart TD
    subgraph "Grain Monorepo"
        CLI["CLI Package (@grain/cli)"]
        Compiler["Compiler (@grain/compiler)"]
        Stdlib["Standard Library (@grain/stdlib)"]
    end
    
    CLI --> Compiler
    CLI --> Stdlib
    Compiler --> Stdlib
```

The monorepo consists of three main packages:
- **CLI Package**: The command-line interface for Grain
- **Compiler Package**: The core Grain compiler
- **Standard Library**: Grain's standard library modules

Sources: [package.json:5-10](), [README.md:20-25]()

## Setting Up the Development Environment

### Prerequisites

To develop Grain, you'll need:

- **Node.js**: Version 18.15 or newer
- **npm**: For package management
- **esy**: For OCaml dependency management (when working on the compiler)

Sources: [package.json:11-13](), [compiler/package.json:8-10](), [CONTRIBUTING.md:23-25]()

### Repository Structure

```mermaid
flowchart TD
    subgraph "Repository"
        CLI["cli/"]
        Compiler["compiler/"]
        Stdlib["stdlib/"]
        Docs["docs/"]
    end
    
    CLI --> |"uses"| Stdlib
    Compiler --> |"builds"| Stdlib
    Docs --> |"documents"| CLI
    Docs --> |"documents"| Compiler
    Docs --> |"documents"| Stdlib
```

Sources: [package.json:5-10](), [README.md:20-25]()

## Building From Source

### Initial Setup

Clone the Grain repository and install dependencies:

```
git clone https://github.com/grain-lang/grain.git
cd grain
npm install
```

This will set up all workspace packages and prepare them for development.

### Building the Compiler

The compiler is built using esy, which manages OCaml dependencies:

```
npm run compiler build
```

This executes the build script defined in the compiler package, which runs esy to build the compiler.

Sources: [compiler/package.json:12-20](), [README.md:28-33]()

### Building the CLI

After building the compiler, you can link the CLI to make the `grain` command available:

```
npm run cli link
```

This makes the `grain` command available globally on your system.

Sources: [README.md:35-39](), [cli/package.json:9-14]()

## Development Workflow

The typical development workflow in Grain involves:

```mermaid
flowchart LR
    subgraph "Development Cycle"
        direction LR
        Make["Make Code Changes"] --> Build["Build the Project"]
        Build --> Test["Run Tests"]
        Test --> Debug["Debug Issues"]
        Debug --> Make
    end
```

### Compiler Development

When working on the compiler:

1. Make changes to the OCaml code in the `compiler/` directory
2. Build the compiler: `npm run compiler build`
3. Run tests: `npm run compiler test`

Sources: [CONTRIBUTING.md:27-33](), [compiler/package.json:24-27]()

### Standard Library Development

When working on the standard library:

1. Make changes to the `.gr` files in the `stdlib/` directory
2. Test by creating small Grain programs that import your library
3. Run specific stdlib tests: `grain compiler/test/stdlib/your_module.test.gr`

Sources: [CONTRIBUTING.md:37-51](), [stdlib/package.json:29-32]()

## Project Structure In Detail

The Grain project is structured as follows:

```mermaid
flowchart TD
    subgraph "Grain Project"
        CLI["CLI (grain.js)"]
        Grainc["Compiler (grainc)"]
        Graindoc["Documentation Generator (graindoc)"]
        Grainformat["Formatter (grainformat)"]
        Grainlsp["LSP Server (grainlsp)"]
        Stdlib["Standard Library (.gr files)"]
    end
    
    CLI --> Grainc
    CLI --> Graindoc
    CLI --> Grainformat
    CLI --> Grainlsp
    Grainc --> Stdlib
```

Sources: [compiler/esy.json:9-22](), [compiler/dune-project:17-71]()

### Compiler Components

The compiler consists of several OCaml modules:

```mermaid
flowchart TD
    subgraph "Compiler Pipeline"
        Parser["Parsing (grain_parsing)"]
        Typed["Type Checking (grain_typed)"]
        Middle["Middle End (grain_middle_end)"]
        Codegen["Code Generation (grain_codegen)"]
        Linking["Linking (grain_linking)"]
    end
    
    Parser --> Typed
    Typed --> Middle
    Middle --> Codegen
    Codegen --> Linking
```

Sources: [compiler/dune-project:46-67]()

### Package Versions and Dependencies

The Grain project follows a synchronized versioning strategy across all components. The current version can be found in the package.json files.

| Package | Current Version |
|---------|----------------|
| Grain (root) | 0.6.6 |
| @grain/cli | 0.6.6 |
| @grain/compiler | 0.6.6 |
| @grain/stdlib | 0.6.6 |

Sources: [package.json:4](), [cli/package.json:3](), [compiler/package.json:4](), [stdlib/package.json:3]()

## Contributing to Grain

### Getting Started with Contributions

1. Join the [Discord server](https://discord.com/invite/grain-lang) to connect with the community
2. Find an issue or feature to work on
3. Follow the development workflow for the relevant component
4. Submit a pull request with your changes

Sources: [CONTRIBUTING.md:3-11](), [README.md:25-31]()

### Common Development Commands

Here's a table of useful commands for development:

| Command | Description |
|---------|-------------|
| `npm run compiler build` | Build the compiler |
| `npm run compiler test` | Run compiler tests |
| `npm run stdlib clean` | Clean stdlib output files |
| `npm run cli link` | Link the CLI globally |
| `npm run compiler clean` | Reset compiler build |

Sources: [package.json:14-21](), [compiler/package.json:15-27](), [cli/package.json:9-14](), [stdlib/package.json:29-32]()

## Testing

Testing is an essential part of Grain development. The test suite includes:

- Compiler unit tests
- Standard library tests
- Integration tests

To run the test suite, use:

```
npm test
```

This will execute the full test suite for the entire project.

For more details on testing, see [Testing Framework](#5.3).

Sources: [package.json:16](), [compiler/package.json:24-27]()

## Configuration Options

Grain has various configuration options for development:

- Compiler flags for specific behavior
- Memory settings
- WASI options

For more details on configuration options, see [Configuration Options](#5.4).

Sources: [compiler/esy.json:8-21]()

## Continuous Integration

Grain uses GitHub Actions for CI/CD. The pipeline includes:

- Building on multiple platforms
- Running tests
- Release automation

For more information on CI/CD setup, see [Continuous Integration](#5.2).

Sources: [README.md:7-16]()

## Additional Resources

- **Contributor Documentation**: Find more technical information in the [docs/contributor](https://github.com/grain-lang/grain/tree/main/docs/contributor) directory
- **Data Representations**: Learn about in-memory data layout in Grain by reading the data representations guide
- **Discord Community**: Join the [Discord server](https://discord.com/invite/grain-lang) for real-time help and discussions

Sources: [CONTRIBUTING.md:17-20](), [docs/contributor/README.md:1-7]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-js.yml](.github/workflows/build-js.yml)
- [.github/workflows/build-native.yml](.github/workflows/build-native.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/dependencies.yml](.github/workflows/dependencies.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-pkg.yml](.github/workflows/test-pkg.yml)
- [.github/workflows/upload-binaries.yml](.github/workflows/upload-binaries.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Dockerfile-slim](Dockerfile-slim)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This document provides detailed instructions for building the Grain programming language from source code. It explains how to set up the development environment and build the compiler, standard library, and CLI tools. This guide is intended for developers who want to contribute to Grain or who need to build it from source for their specific needs.

## Prerequisites

Before building Grain from source, make sure your system meets the following requirements:

| Requirement | Version/Notes |
|-------------|---------------|
| Node.js     | >=18.15 <19   |
| npm         | Comes with Node.js |
| Git         | Latest stable version |
| Disk space  | At least 1GB of free space |

Sources: [package.json:10-12](), [compiler/package.json:8-10](), [cli/package.json:6-8](), [stdlib/package.json:20-22]()

## System Architecture Overview

Before diving into the build process, it's helpful to understand the high-level architecture of the Grain project.

```mermaid
graph TD
    subgraph "Grain Project Components"
        Compiler["Grain Compiler"]
        StdLib["Standard Library"]
        CLI["Command Line Interface"]
    end
    
    CLI --> Compiler
    Compiler --> StdLib
    CLI --> StdLib
```

The Grain project consists of three main components:
- **Compiler**: Written in OCaml, compiles Grain code to WebAssembly
- **Standard Library**: Written in Grain, provides core functionality
- **CLI**: JavaScript wrapper that provides the `grain` command

Sources: [package.json:3-10]()

## Repository Structure

The Grain repository is organized as a monorepo with multiple packages:

```mermaid
graph TD
    Root["grain (monorepo)"]
    Root --> Compiler["compiler/"]
    Root --> StdLib["stdlib/"]
    Root --> CLI["cli/"]
    
    Compiler --> CompilerSrc["OCaml source files"]
    Compiler --> CompilerDeps["esy.json (OCaml dependencies)"]
    
    StdLib --> GrainFiles["Grain source files (.gr)"]
    
    CLI --> CLISrc["JavaScript files"]
    CLI --> CLIBin["bin/ (compiled binaries)"]
```

Sources: [package.json:6-10]()

## Build Process Overview

The overall process for building Grain from source is as follows:

```mermaid
flowchart TD
    Clone["1. Clone Repository"] --> Install["2. Install Dependencies"]
    Install --> BuildCompiler["3. Build Compiler"]
    BuildCompiler --> LinkCLI["4. Link CLI Tools"]
    LinkCLI --> Test["5. Run Tests"]
    
    subgraph "Compiler Build Process"
        EsyInstall["esy install"] --> EsyBuild["esy build"]
        EsyBuild --> CopyExe["Copy executables to CLI"]
    end
    
    BuildCompiler --> EsyInstall
```

Sources: [package.json:14-21](), [compiler/package.json:15-29]()

## Step 1: Clone the Repository

First, clone the Grain repository from GitHub:

```bash
git clone https://github.com/grain-lang/grain.git
cd grain
```

## Step 2: Install Dependencies

Install all the required dependencies using npm:

```bash
npm ci
```

This command installs dependencies for all workspaces (compiler, stdlib, and cli).

Sources: [package.json:14-21]()

## Step 3: Build the Compiler

The Grain compiler is built using [esy](https://esy.sh/), a package manager for OCaml.

```mermaid
flowchart LR
    subgraph "Compiler Build Steps"
        direction TB
        Prepare["1. npm run compiler prepare"] --> Build["2. npm run compiler build"]
    end
    
    subgraph "What happens in 'prepare'"
        direction TB
        EsyInstall["esy install"] --> InstallDeps["Install OCaml dependencies"]
    end
    
    subgraph "What happens in 'build'"
        direction TB
        EsyBuild["esy build"] --> Dune["dune build"]
        Dune --> Copy["Copy executable to CLI"]
    end
    
    Prepare --> EsyInstall
    Build --> EsyBuild
```

To build the compiler, run:

```bash
npm run compiler build
```

This command:
1. Runs `esy` to install OCaml dependencies
2. Compiles the compiler with `dune`
3. Copies the compiled executables to the CLI's bin directory

The compiler's dependencies are defined in [compiler/esy.json:34-70]().

Sources: [compiler/package.json:15-29](), [compiler/esy.json:3-23]()

## Step 4: Link the CLI

After building the compiler, link the CLI tools to make the `grain` command available globally:

```bash
npm run cli link
```

This creates a symbolic link to the `grain` command in your global npm binary directory.

Sources: [cli/package.json:19-21](), [package.json:15]()

## Step 5: Run Tests

To verify that the build was successful, run the test suite:

```bash
npm test
```

This runs the compiler tests to ensure everything is working correctly.

Sources: [package.json:16](), [compiler/package.json:24-26]()

## Building the Standard Library

The standard library is built automatically as part of the compiler build process. If you want to build it separately:

```bash
npm run stdlib clean
npm run stdlib doc
```

The first command cleans any previous build artifacts, and the second generates documentation for the standard library.

Sources: [package.json:20](), [stdlib/package.json:29-32]()

## Building for Different Platforms

Grain can be built on Linux, macOS, and Windows. The build process is similar across platforms, with some platform-specific considerations.

### Building JavaScript Version

To build the JavaScript version of the compiler (useful for browser-based environments):

```bash
npm run compiler build:js
```

This builds the JavaScript version of the compiler using `js_of_ocaml`.

Sources: [compiler/package.json:23-24]()

### Building for Distribution

To build the compiler for distribution:

```bash
npm run cli build-pkg
```

This creates standalone executables for different platforms using [pkg](https://github.com/vercel/pkg).

Sources: [cli/package.json:14]()

## Docker Build

You can also build and use Grain using Docker:

```mermaid
flowchart TD
    DockerBuild["docker build -t grain ."] --> DockerRun["docker run -it grain"]
    
    subgraph "Dockerfile Steps"
        direction TB
        Base["FROM node:18"] --> Copy["COPY . /grain"]
        Copy --> Install["npm ci"]
        Install --> Build["npm run compiler build"]
    end
```

The repository includes two Dockerfiles:
- `Dockerfile`: Full development environment
- `Dockerfile-slim`: Minimal environment for running Grain

To build the Docker image:

```bash
docker build -t grain .
```

To use the slim version:

```bash
docker build -t grain:slim -f Dockerfile-slim .
```

Sources: [Dockerfile:1-34](), [Dockerfile-slim:1-45]()

## Advanced Build Options

### Compiler Build Options

The compiler build can be customized with various options:

| Option | Description |
|--------|-------------|
| `build:js` | Build JavaScript version of the compiler |
| `format` | Format OCaml code using dune |
| `check-format` | Check formatting of OCaml code |
| `test` | Run compiler tests |
| `test:js` | Run compiler tests using JavaScript build |

Sources: [compiler/package.json:15-43]()

### Export Dependencies

To export compiled OCaml dependencies for faster builds:

```bash
npm run compiler export-dependencies
```

Later, you can import these dependencies:

```bash
npm run compiler import-dependencies
```

This is useful for CI environments or when switching between branches.

Sources: [compiler/package.json:40-43]()

## Troubleshooting

### Common Issues and Solutions

1. **Node.js Version**:
   Ensure you're using Node.js 18.15 or higher. Earlier versions or versions >=19 may cause issues.

2. **Esy Cache Issues**:
   If you encounter problems with the OCaml dependencies, try:
   ```bash
   npm run compiler clean
   npm run compiler prepare
   npm run compiler build
   ```

3. **Permission Issues**:
   If you encounter permission issues when linking the CLI, try:
   ```bash
   sudo npm run cli link
   ```

Sources: [cli/package.json:6-8](), [compiler/package.json:15-29]()

## Continuous Integration

The Grain project uses GitHub Actions for continuous integration. The CI workflow builds and tests Grain on multiple platforms (Linux, macOS, and Windows).

```mermaid
flowchart TD
    CI["CI Workflow"] --> BuildNative["Build Native"]
    CI --> BuildJS["Build JS"]
    CI --> TestPkg["Test pkg Binaries"]
    
    BuildNative --> RunTests["Run Tests"]
    BuildJS --> JSTests["Run JS Tests"]
    BuildJS --> GenPkg["Generate pkg Binaries"]
    
    GenPkg --> TestPkg
```

Looking at the CI workflow files can provide additional insights into the build process, especially for platform-specific issues.

Sources: [.github/workflows/ci.yml:1-32](), [.github/workflows/build.yml:1-35](), [.github/workflows/build-native.yml:1-122](), [.github/workflows/build-js.yml:1-118]()

## Release Process

When building for a release, additional steps are performed:

1. Documentation is regenerated
2. Binaries are built for multiple platforms
3. These binaries are uploaded to GitHub as release assets

Sources: [.github/workflows/release.yml:1-178](), [.github/workflows/upload-binaries.yml:1-84]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-js.yml](.github/workflows/build-js.yml)
- [.github/workflows/build-native.yml](.github/workflows/build-native.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/dependencies.yml](.github/workflows/dependencies.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-pkg.yml](.github/workflows/test-pkg.yml)
- [.github/workflows/upload-binaries.yml](.github/workflows/upload-binaries.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile-slim](Dockerfile-slim)

</details>



This document describes the Continuous Integration (CI) and Continuous Deployment (CD) systems used in the Grain programming language codebase. It explains how automated builds, tests, and releases are configured and executed. For information on building the compiler from source manually, see [Building from Source](#5.1), and for details on running tests, see [Testing Framework](#5.3).

## Overview

The Grain project uses GitHub Actions to automate building, testing, and releasing of the compiler and related tools. The CI/CD system handles:

1. Testing code changes across multiple platforms
2. Building production binaries
3. Publishing Docker images
4. Generating documentation
5. Creating and publishing releases

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> CI["CI Workflow"]
    CI --> Build["Build & Test"]
    CI --> TestPkg["Test pkg binaries"]
    
    MainPush["Push to main"] --> Release["Release Workflow"]
    Release --> ReleasePR["Create Release PR"]
    Release --> BuildPreview["Build preview binaries"]
    Release --> GenDocs["Generate documentation"]
    Release --> BuildRelease["Build release binaries"]
    Release --> PublishDocker["Publish Docker images"]
    Release --> Publish["Publish to npm/homebrew"]
    
    Build --> |"if successful"| Merge["Merge to main"]
    Merge --> Release
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/release.yml]()

## CI Workflow

The main CI workflow is triggered on pull requests to any branch, pushes to the main branch, and when pull requests enter the merge queue.

```mermaid
flowchart TD
    Trigger["PR / Push to main / Merge queue"] --> CI["ci.yml"]
    
    CI --> |"matrix: ubuntu, macos, windows"| Build["build.yml"]
    Build --> Dependencies["dependencies.yml<br>Build dependency cache"]
    
    Dependencies --> BuildNative["build-native.yml<br>Native compiler build & test"]
    Dependencies --> BuildJS["build-js.yml<br>JavaScript build & test"]
    
    BuildJS --> |"generates artifacts"| TestPkg["test-pkg.yml<br>Test packaged binaries"]
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/build.yml](), [.github/workflows/build-native.yml](), [.github/workflows/build-js.yml](), [.github/workflows/test-pkg.yml]()

The CI workflow consists of several components:

1. **Dependency Caching** - Builds and caches dependencies to speed up subsequent runs
2. **Native Builds** - Compiles and tests native compiler executables 
3. **JavaScript Builds** - Compiles and tests JavaScript-based components
4. **Packaging Tests** - Tests the packaged binaries

### Build Process

The build process is split into native and JavaScript builds that run in parallel after dependencies are cached. This optimizes the CI pipeline for speed and reliability.

| Workflow | Purpose | Key Actions |
|----------|---------|-------------|
| `dependencies.yml` | Create cache of esy dependencies | Builds and exports dependencies for reuse |
| `build-native.yml` | Build native compiler binaries | Compiles native executables, runs tests, checks formatting and documentation |
| `build-js.yml` | Build JavaScript modules | Compiles JS code, creates packaged binaries for multiple platforms |
| `test-pkg.yml` | Test packaged binaries | Verifies functionality of packaged executables on each OS |

Sources: [.github/workflows/build.yml](), [.github/workflows/dependencies.yml]()

## Release Process

The release process is automated using the `release-please` action from Google, which handles version bumping, changelog generation, and release creation.

```mermaid
flowchart TD
    Push["Push to main"] --> ReleasePlease["release-please<br>Create/update release PR"]
    
    ReleasePlease --> |"If release PR exists"| Preview["Build preview binaries"]
    Preview --> GenDocs["Generate documentation"]
    Preview --> UploadPreview["Upload preview binaries<br>Tag: preview"]
    
    ReleasePlease --> |"If release created"| BuildRelease["Build release binaries"]
    BuildRelease --> UploadRelease["Upload release binaries<br>Tag: v1.x.y"]
    BuildRelease --> PublishNPM["Publish to npm registry"]
    
    UploadRelease --> DispatchTasks["Dispatch related tasks"]
    DispatchTasks --> Website["Update website"]
    DispatchTasks --> Homebrew["Update Homebrew formula"]
    DispatchTasks --> Docker["Build Docker images"]
```

Sources: [.github/workflows/release.yml]()

### Release Components

The release workflow is designed to:

1. **Create Release Pull Requests** - Automatically bumps versions and updates changelogs
2. **Build Preview Binaries** - Generates preview binaries for testing before a release
3. **Generate Documentation** - Updates markdown documentation for the standard library
4. **Build Release Binaries** - Creates official release binaries when a release is created
5. **Publish to Distribution Channels** - Pushes to npm registry, updates Homebrew, and publishes Docker images

| Job | Purpose | 
|-----|---------|
| `release-please` | Create/update release PR with version bumps and changelog updates |
| `build-preview` | Build binaries from the release PR branch for testing |
| `generate-docs` | Regenerate standard library documentation with new version |
| `upload-preview` | Upload preview binaries to GitHub release assets |
| `build-release` | Build official binaries when a release is created |
| `upload-release` | Upload official binaries to GitHub release |
| `upload-npm-artifacts` | Package and upload the standard library to npm |
| `dispatch-website`, `dispatch-homebrew`, `dispatch-docker` | Trigger workflows in other repositories |

Sources: [.github/workflows/release.yml:12-144]()

## Docker Image Publishing

The Grain CI system automatically builds and publishes Docker images for multiple architectures (amd64 and arm64) and multiple registries (Docker Hub and GitHub Container Registry).

```mermaid
flowchart TD
    Trigger["Release created / Push to main / Manual"] --> Docker["docker-publish.yml"]
    
    Docker --> Base["Push base Docker image"]
    Docker --> Slim["Push slim Docker image"]
    
    subgraph "Build Process"
        PrepareAWS["Configure AWS credentials"] --> StartEC2["Start AWS EC2 arm64 instance"]
        StartEC2 --> SetupBuildx["Set up Docker Buildx"]
        SetupBuildx --> SetupBuilder["Set up remote builder"]
        SetupBuilder --> BuildPush["Build and push image<br>Platforms: amd64, arm64"]
    end
    
    Base --> BuildProcess1["Build Process"]
    Slim --> BuildProcess2["Build Process"]
    
    subgraph "Registries"
        DockerHub["Docker Hub<br>grainlang/grain"]
        GHCR["GitHub Container Registry<br>ghcr.io/grain-lang/grain"]
    end
    
    BuildProcess1 --> |"Tags: branch name, version"| DockerHub
    BuildProcess1 --> |"Tags: branch name, version"| GHCR
    BuildProcess2 --> |"Tags: branch name, version, -slim suffix"| DockerHub
    BuildProcess2 --> |"Tags: branch name, version, -slim suffix"| GHCR
```

Sources: [.github/workflows/docker-publish.yml](), [Dockerfile](), [Dockerfile-slim]()

### Docker Image Variants

The Grain project provides two Docker image variants:

1. **Base Image** - Full development environment with all dependencies
2. **Slim Image** - Minimal runtime environment for running Grain programs

| Image | Dockerfile | Purpose | Size |
|-------|------------|---------|------|
| `grainlang/grain` | `Dockerfile` | Full development environment | Larger, includes all build tools |
| `grainlang/grain:slim` | `Dockerfile-slim` | Minimal runtime | Smaller, only includes what's needed to run |

Both images are built for AMD64 and ARM64 architectures and pushed to both Docker Hub and GitHub Container Registry.

Sources: [Dockerfile](), [Dockerfile-slim](), [.github/workflows/docker-publish.yml:18-96](), [.github/workflows/docker-publish.yml:98-178]()

## Documentation Generation

Documentation is automatically generated using the Grain CLI's doc command during the release process.

```mermaid
flowchart TD
    ReleasePR["Release PR created/updated"] --> GenDocs["generate-docs.yml"]
    
    GenDocs --> Checkout["Checkout project"]
    Checkout --> FetchBin["Fetch Linux binary"]
    FetchBin --> Untar["Untar download"]
    Untar --> RegenDocs["Regenerate documentation<br>'grain doc stdlib'"]
    RegenDocs --> Commit["Commit and push changes"]
```

Sources: [.github/workflows/generate-docs.yml]()

The documentation generation process:

1. Downloads the compiled Grain binary
2. Runs the doc command on the standard library
3. Commits and pushes the updated markdown documentation

This ensures documentation is always up-to-date with the latest release.

## Binary Distribution

The Grain CI system builds and distributes binaries for multiple platforms. These binaries are created during CI runs and uploaded as artifacts, then attached to releases.

```mermaid
flowchart TD
    BuildJS["build-js.yml"] --> |"Creates artifacts"| Windows["grain-win-x64"]
    BuildJS --> |"Creates artifacts"| MacOS["grain-mac-x64"]
    BuildJS --> |"Creates artifacts"| Linux["grain-linux-x64"]
    
    Windows --> Upload["upload-binaries.yml<br>Upload to GitHub release"]
    MacOS --> Upload
    Linux --> Upload
    
    Upload --> |"Attached to"| Release["GitHub Release"]
```

Sources: [.github/workflows/build-js.yml:79-118](), [.github/workflows/upload-binaries.yml]()

### Binary Build Process

The binary build process uses pkg to create standalone executables for each platform:

1. **Windows** - `grain.exe` packaged for Windows x64
2. **macOS** - `grain` packaged for macOS x64
3. **Linux** - `grain` packaged for Linux x64

These binaries are then tested using the `test-pkg.yml` workflow to ensure they function correctly on each platform before being released.

Sources: [.github/workflows/build-js.yml:79-118](), [.github/workflows/test-pkg.yml]()

## Workflow Optimizations

The Grain CI system includes several optimizations to improve performance and reliability:

1. **Concurrency Controls** - Cancels redundant workflow runs to avoid wasted resources
   ```yaml
   concurrency:
     group: ${{ github.workflow }}-${{ github.head_ref || github.ref || github.run_id }}
     cancel-in-progress: true
   ```

2. **Dependency Caching** - Caches build dependencies to speed up workflow runs
   ```yaml
   - name: Esy cache
     id: esy-cache
     uses: actions/cache/restore@v3
     with:
       path: compiler/_export
       key: ${{ runner.os }}-esy-${{ hashFiles('compiler/esy.lock/index.json') }}
   ```

3. **Parallel Jobs** - Splits builds across multiple parallel jobs for speed
   ```yaml
   strategy:
     fail-fast: false
     matrix:
       os: [ubuntu-latest, macos-latest, windows-latest]
   ```

Sources: [.github/workflows/ci.yml:12-15](), [.github/workflows/build-native.yml:55-60](), [.github/workflows/ci.yml:18-26]()

## Integration Points

The Grain CI system integrates with several external systems:

1. **NPM Registry** - Publishes packages to npm
2. **Docker Hub** - Publishes Docker images
3. **GitHub Container Registry** - Publishes Docker images
4. **Homebrew Tap** - Updates Homebrew formula
5. **Project Website** - Triggers website updates

```mermaid
flowchart TD
    Release["Grain Release"] --> NPM["NPM Registry<br>@grain/stdlib"]
    Release --> DockerHub["Docker Hub<br>grainlang/grain"]
    Release --> GHCR["GitHub Container Registry<br>ghcr.io/grain-lang/grain"]
    Release --> Homebrew["Homebrew Tap<br>grain-lang/homebrew-tap"]
    Release --> Website["Project Website<br>grain-lang/grain-lang.org"]
```

Sources: [.github/workflows/release.yml:118-178](), [.github/workflows/docker-publish.yml]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [compiler/src/codegen/emitmod.re](compiler/src/codegen/emitmod.re)
- [compiler/src/compile.re](compiler/src/compile.re)
- [compiler/src/compile.rei](compiler/src/compile.rei)
- [compiler/src/parsing/driver.re](compiler/src/parsing/driver.re)
- [compiler/src/parsing/driver.rei](compiler/src/parsing/driver.rei)
- [compiler/src/typed/dependency_graph.re](compiler/src/typed/dependency_graph.re)
- [compiler/src/typed/dependency_graph.rei](compiler/src/typed/dependency_graph.rei)
- [compiler/src/typed/module_resolution.re](compiler/src/typed/module_resolution.re)
- [compiler/src/typed/module_resolution.rei](compiler/src/typed/module_resolution.rei)
- [compiler/src/utils/filepath.re](compiler/src/utils/filepath.re)
- [compiler/src/utils/hacks.js](compiler/src/utils/hacks.js)
- [compiler/test/TestFramework.re](compiler/test/TestFramework.re)
- [compiler/test/runner.re](compiler/test/runner.re)
- [compiler/test/runtime/numbers.test.gr](compiler/test/runtime/numbers.test.gr)
- [compiler/test/stdlib/random.test.gr](compiler/test/stdlib/random.test.gr)
- [compiler/test/suites/runtime.re](compiler/test/suites/runtime.re)
- [compiler/test/suites/stdlib.re](compiler/test/suites/stdlib.re)
- [compiler/test/test-data/bar.txt](compiler/test/test-data/bar.txt)
- [compiler/test/test.re](compiler/test/test.re)

</details>



This document explains the testing framework used in the Grain programming language codebase. It covers how tests are organized, written, and executed, focusing on the various test runners and utilities provided to ensure the correctness of the Grain compiler and standard library.

## Overview of the Testing Architecture

Grain's testing framework is built on top of the Rely testing library and provides specialized runners and utilities for testing different aspects of the compiler and language. The framework enables a variety of testing approaches including output validation, snapshot testing, error checking, and standard library testing.

### Test Framework Architecture

```mermaid
graph TD
    TestSuite["Test Suites (.re files)"] --> TestFramework["TestFramework.re"]
    TestSuite --> Runner["Runner.re"]
    TestFramework --> RelyLib["Rely Library"]
    Runner --> CompileUtils["Compile.re Utils"]
    CompileUtils --> GrainCompiler["Grain Compiler"]
    GrainCompiler --> WASM["WebAssembly Output"]
    WASM --> ExecutionAssertion["Execution & Assertion"]
    
    subgraph "Test Framework Components"
        TestSuite
        TestFramework
        Runner
        ExecutionAssertion
    end
    
    subgraph "Compiler Pipeline"
        CompileUtils
        GrainCompiler
        WASM
    end
```

Sources: [compiler/test/TestFramework.re](), [compiler/test/runner.re](), [compiler/src/compile.re]()

## Test Environment Setup

The testing environment is initialized in `TestFramework.re`. This file sets up directory paths, configures the Grain compiler specifically for testing, and initializes the Rely testing library.

Key environment components include:

- Test directory paths (input, output, snapshots, etc.)
- Compiler configuration (debug mode, WAT output enabled)
- Error reporting configuration
- Rely test framework initialization

```mermaid
graph LR
    TestFramework["TestFramework.re"] --> TestDirs["Test Directory Setup"]
    TestFramework --> CompilerSetup["Compiler Configuration"]
    TestFramework --> RelyConfig["Rely Framework Configuration"]
    
    TestDirs --> InputDir["test/input/"]
    TestDirs --> OutputDir["test/output/"]
    TestDirs --> SnapshotDir["test/__snapshots__/"]
    TestDirs --> StdlibDir["test/stdlib/"]
    TestDirs --> RuntimeDir["test/runtime/"]
    
    CompilerSetup --> DebugMode["Debug Mode Enabled"]
    CompilerSetup --> WatOutput["WAT Output Enabled"]
    CompilerSetup --> Colors["Colors Disabled"]
    
    RelyConfig --> SnapshotConfig["Snapshot Directory"]
    RelyConfig --> ProjectConfig["Project Directory"]
```

Sources: [compiler/test/TestFramework.re:24-36](), [compiler/test/TestFramework.re:72-76]()

## Test Directory Structure

The Grain testing framework uses a specific directory structure for organizing tests:

| Directory | Purpose |
|-----------|---------|
| `test/input/` | Source files for tests |
| `test/output/` | Compiled output files |
| `test/__snapshots__/` | Snapshot files for comparison |
| `test/stdlib/` | Standard library tests |
| `test/runtime/` | Runtime system tests |
| `test/grainfmt/` | Formatter tests |
| `test/graindoc/` | Documentation generator tests |
| `test/test-libs/` | Test libraries |
| `test/test-data/` | Test data files |
| `test/suites/` | Test suite definition files |

Sources: [compiler/test/TestFramework.re:24-36]()

## Test Runner Categories

The testing framework provides various specialized test runners for different testing scenarios, organized in the `runner.re` file.

```mermaid
graph TD
    Runners["Runner.re"] --> StandardRunners["Standard Test Runners"]
    Runners --> CompilationRunners["Compilation Test Runners"]
    Runners --> StaticRunners["Static Analysis Runners"]
    Runners --> SpecialRunners["Special Purpose Runners"]
    
    StandardRunners --> makeRunner["makeRunner - Run and check output"]
    StandardRunners --> makeErrorRunner["makeErrorRunner - Run and check error output"]
    StandardRunners --> makeFileRunner["makeFileRunner - Run file and check output"]
    
    CompilationRunners --> makeCompileErrorRunner["makeCompileErrorRunner - Check compile errors"]
    CompilationRunners --> makeWarningRunner["makeWarningRunner - Check warnings"]
    CompilationRunners --> makeNoWarningRunner["makeNoWarningRunner - Ensure no warnings"]
    
    StaticRunners --> makeSnapshotRunner["makeSnapshotRunner - Snapshot testing"]
    StaticRunners --> makeSnapshotFileRunner["makeSnapshotFileRunner - File snapshot testing"]
    StaticRunners --> makeFilesizeRunner["makeFilesizeRunner - Check output size"]
    
    SpecialRunners --> makeStdlibRunner["makeStdlibRunner - Stdlib testing"]
    SpecialRunners --> makeRuntimeRunner["makeRuntimeRunner - Runtime testing"]
    SpecialRunners --> makeFormatterRunner["makeFormatterRunner - Formatter testing"]
    SpecialRunners --> makeGrainDocRunner["makeGrainDocRunner - Documentation testing"]
    SpecialRunners --> makeLspRunner["makeLspRunner - LSP testing"]
```

Sources: [compiler/test/runner.re:303-321](), [compiler/test/runner.re:328-353](), [compiler/test/runner.re:367-390](), [compiler/test/runner.re:394-420](), [compiler/test/runner.re:506-535]()

### Standard Test Runners

These runners compile and execute Grain code, asserting on the output or errors produced.

| Runner | Description |
|--------|-------------|
| `makeRunner` | Compiles Grain code, runs it, and validates the output |
| `makeErrorRunner` | Compiles and runs code, checking for specific runtime errors |
| `makeFileRunner` | Similar to `makeRunner` but works with source files |
| `makeFileErrorRunner` | Checks for runtime errors in source files |

Example usage:

```reason
makeRunner(test, "add_integers", "1 + 2", "3\n")
```

Sources: [compiler/test/runner.re:394-420](), [compiler/test/runner.re:422-453](), [compiler/test/runner.re:455-474](), [compiler/test/runner.re:494-505]()

### Compilation Test Runners

These runners focus on the compilation phase without necessarily executing the code.

| Runner | Description |
|--------|-------------|
| `makeCompileErrorRunner` | Checks for specific compiler errors |
| `makeFileCompileErrorRunner` | Checks for compiler errors in source files |
| `makeWarningRunner` | Validates that specific compiler warnings are generated |
| `makeNoWarningRunner` | Ensures no compiler warnings are generated |

Example usage:

```reason
makeCompileErrorRunner(test, "type_error", "true + 1", "This expression has type Bool but")
```

Sources: [compiler/test/runner.re:351-368](), [compiler/test/runner.re:476-492](), [compiler/test/runner.re:370-380](), [compiler/test/runner.re:382-391]()

### Static Analysis Runners

These runners examine the compiled output without executing the code.

| Runner | Description |
|--------|-------------|
| `makeSnapshotRunner` | Compiles to intermediate representation and compares to a snapshot |
| `makeSnapshotFileRunner` | Similar to above but for source files |
| `makeFilesizeRunner` | Checks the size of the compiled output |

Example usage:

```reason
makeSnapshotRunner(test, "factorial", "let rec fact = n => if (n == 0) { 1 } else { n * fact(n - 1) }")
```

Sources: [compiler/test/runner.re:303-318](), [compiler/test/runner.re:333-349](), [compiler/test/runner.re:320-331]()

### Special Purpose Runners

These runners are designed for specific testing scenarios.

| Runner | Description |
|--------|-------------|
| `makeStdlibRunner` | For testing standard library modules |
| `makeRuntimeRunner` | For testing runtime components |
| `makeFormatterRunner` | For testing the code formatter |
| `makeGrainDocRunner` | For testing the documentation generator |
| `makeLspRunner` | For testing the Language Server Protocol implementation |

Example usage:

```reason
makeStdlibRunner(test, "array.test")
```

Sources: [compiler/test/runner.re:507-520](), [compiler/test/runner.re:522-535](), [compiler/test/runner.re:609-621](), [compiler/test/runner.re:623-635](), [compiler/test/runner.re:758-781]()

## Compilation Process and Hooks

The testing framework uses compilation hooks to stop the compilation process at various stages, allowing tests to examine intermediate outputs.

```mermaid
flowchart TB
    GrainCode["Grain Code"] --> Parser["Parsing"]
    Parser --> |stop_after_parse| ParseTree["Parse Tree"]
    ParseTree --> WellFormed["Well-Formedness Check"]
    WellFormed --> |stop_after_well_formed| WellFormedTree["Well-Formed Tree"]
    WellFormedTree --> TypeChecker["Type Checking"]
    TypeChecker --> |stop_after_typed| TypedTree["Typed Tree"]
    TypedTree --> TypedWellFormed["Typed Well-Formedness Check"]
    TypedWellFormed --> |stop_after_typed_well_formed| TypedWellFormedTree["Typed Well-Formed Tree"]
    TypedWellFormedTree --> Linearization["Linearization (ANF)"]
    Linearization --> |stop_after_anf| ANFTree["ANF Tree"]
    ANFTree --> Optimization["Optimization"]
    Optimization --> |stop_after_optimization| OptimizedTree["Optimized Tree"]
    OptimizedTree --> Mashing["Mashing"]
    Mashing --> |stop_after_mashed| MashedTree["Mashed Tree"]
    MashedTree --> ObjectEmission["Object Emission"]
    ObjectEmission --> |stop_after_object_emitted| CompiledObject["Compiled Object"]
```

Available compilation hooks:

| Hook | Description |
|------|-------------|
| `stop_after_parse` | Stops after parsing the source code |
| `stop_after_well_formed` | Stops after checking well-formedness |
| `stop_after_typed` | Stops after type checking |
| `stop_after_typed_well_formed` | Stops after checking typed well-formedness |
| `stop_after_anf` | Stops after ANF transformation |
| `stop_after_optimization` | Stops after optimization |
| `stop_after_mashed` | Stops after mashing |
| `stop_after_object_emitted` | Stops after object file emission |

Sources: [compiler/src/compile.re:191-229]()

## Writing Tests

Tests are organized into suites, which are defined in ReasonML (.re) files in the `test/suites/` directory. Each suite contains multiple related tests using the test runners described above.

Example of a test suite:

```reason
open Grain_tests.TestFramework;
open Grain_tests.Runner;

describe("stdlib", ({test, testSkip}) => {
  let test_or_skip =
    Sys.backend_type == Other("js_of_ocaml") ? testSkip : test;

  let assertSnapshot = makeSnapshotRunner(test);
  let assertCompileError = makeCompileErrorRunner(test);
  let assertRun = makeRunner(test_or_skip);
  let assertFileRun = makeFileRunner(test_or_skip);
  let assertStdlib = makeStdlibRunner(test_or_skip);

  assertSnapshot("stdlib_cons", "[1, 2, 3]");
  assertCompileError(
    "stdlib_length_err",
    "from \"list\" include List; use List.*; length(true)",
    "This expression has type Bool but"
  );
  assertRun(
    "stdlib_file_stdout",
    "from \"bytes\" include Bytes; from \"wasi/file\" include File; ...",
    "enterthevoid\n"
  );
  assertStdlib("array.test");
  // More tests...
});
```

Sources: [compiler/test/suites/stdlib.re:1-13](), [compiler/test/suites/stdlib.re:14-59](), [compiler/test/suites/stdlib.re:75-117]()

### Dependency Management in Tests

The testing framework handles dependencies between modules during testing. When compiling a Grain module for testing, its dependencies are automatically resolved, compiled, and linked as needed.

```mermaid
graph TD
    TestModule["Test Module"] --> ModuleResolution["Module Resolution"]
    ModuleResolution --> DependencyGraph["Dependency Graph"]
    DependencyGraph --> Dependencies["Dependencies"]
    Dependencies --> CompileDeps["Compile Dependencies"]
    CompileDeps --> LinkModules["Link Modules"]
    LinkModules --> RunTest["Run Test"]
    
    subgraph "Dependency Handling"
        ModuleResolution
        DependencyGraph
        Dependencies
        CompileDeps
    end
```

The dependency resolution system:

1. Analyzes imports in the test module
2. Builds a dependency graph
3. Determines which dependencies need recompilation
4. Compiles out-of-date dependencies first
5. Compiles the test module
6. Links everything together if needed

Sources: [compiler/test/runner.re:45-49](), [compiler/test/runner.re:92-105](), [compiler/src/typed/module_resolution.re:482-490](), [compiler/src/typed/module_resolution.re:496-504](), [compiler/src/typed/dependency_graph.re:13-167]()

## Running Tests

Tests are run using OCaml's built-in test runner from the project's root directory:

```
dune runtest compiler
```

This executes all test suites defined in the `test/` directory. The test results are displayed in the console, with clear indications of passed and failed tests.

Sources: [compiler/test/test.re:1-3]()

## Creating Custom Tests

To create a new test suite:

1. Create a new file in `test/suites/` (e.g., `my_feature.re`)
2. Import the TestFramework and Runner modules
3. Define a `describe` block with your suite name
4. Set up the appropriate test runners
5. Write your tests using the runners

For example:

```reason
open Grain_tests.TestFramework;
open Grain_tests.Runner;

describe("my_feature", ({test}) => {
  let assertRun = makeRunner(test);
  let assertCompileError = makeCompileErrorRunner(test);

  assertRun("simple_addition", "1 + 2", "3\n");
  assertCompileError("type_error", "1 + true", "expected Number but got Bool");
});
```

Sources: [compiler/test/suites/stdlib.re:1-13](), [compiler/test/suites/runtime.re:1-10]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/grainc/grainc.re](compiler/grainc/grainc.re)
- [compiler/grainformat/grainformat.re](compiler/grainformat/grainformat.re)
- [compiler/package.json](compiler/package.json)
- [compiler/src/diagnostics/dune](compiler/src/diagnostics/dune)
- [compiler/src/parsing/location.re](compiler/src/parsing/location.re)
- [compiler/src/parsing/location.rei](compiler/src/parsing/location.rei)
- [compiler/src/utils/config.re](compiler/src/utils/config.re)
- [compiler/src/utils/config.rei](compiler/src/utils/config.rei)
- [compiler/test/suites/linking.re](compiler/test/suites/linking.re)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This document describes the configuration options available for the Grain compiler and runtime. These options control aspects of the compilation process, memory management, module resolution, WebAssembly features, and output customization.

For information about building Grain from source, see [Building from Source](#5.1).

## Configuration System Overview

The Grain compiler provides a flexible configuration system that allows customizing various aspects of the compilation process. Configurations can be specified through command-line arguments, module attributes, or programmatically through the compiler API.

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> ConfigSystem["Config Module"]
    ModuleAttrs["Module Attributes"] --> ConfigSystem
    CompilerAPI["Compiler API"] --> ConfigSystem
    ConfigSystem --> CompilerPipeline["Compiler Pipeline"]
    ConfigSystem --> RootConfig["root_config Reference"]
    RootConfig --> ConfigDigest["get_root_config_digest()"]
    ConfigDigest --> IncrementalCompilation["Incremental Compilation"]
```

Sources: [compiler/src/utils/config.re:1-317](), [compiler/src/utils/config.rei:1-208]()

Configurations are categorized as either "digestible" or "non-digestible":

| Type | Description | Impact |
|------|-------------|--------|
| `Digestible` | Affects the compiled output | Included in configuration digest; changes may trigger recompilation |
| `NotDigestible` | Doesn't affect the compiled output | Not included in digest; changes don't trigger recompilation |

Sources: [compiler/src/utils/config.re:2-6]()

## Configuration Options Reference

The following table summarizes the main compiler configuration options:

| Option | CLI Flag | Default | Digestible | Description |
|--------|----------|---------|------------|-------------|
| `profile` | `--profile release` | None | Yes | Sets compilation profile |
| `memory_base` | `--memory-base <addr>` | `0x400` | Yes | Start address for runtime heap |
| `include_dirs` | `-I <dir>` | `[]` | No | Additional module search directories |
| `stdlib_dir` | `--stdlib <dir>` | Environment | No | Path to standard library |
| `color_enabled` | `--no-color` | `true` | No | Controls colored output |
| `initial_memory_pages` | `--initial-memory-pages <count>` | `64` | No | Initial WebAssembly memory pages |
| `maximum_memory_pages` | `--maximum-memory-pages <count>` | None | No | Maximum WebAssembly memory pages |
| `import_memory` | `--import-memory` | `false` | No | Import memory from `env.memory` |
| `statically_link` | `--no-link` | `true` | No | Control static linking of modules |
| `no_tail_call` | `--no-wasm-tail-call` | `false` | Yes | Disable tail-call optimization |
| `strict_sequence` | `--strict-sequence` | `false` | No | Enable strict sequencing |
| `debug` | `--debug` | `false` | No | Includes debugging information |
| `wat` | `--wat` | `false` | No | Produce WebAssembly Text file |
| `verbose` | `--verbose` | `false` | No | Prints compilation information |
| `no_pervasives` | `--no-pervasives` | `false` | Yes | Disable automatic Pervasives import |
| `no_gc` | `--no-gc` | `false` | Yes | Disable garbage collection |
| `bulk_memory` | `--no-bulk-memory` | `true` | Yes | Use bulk memory operations |
| `wasi_polyfill` | `--wasi-polyfill <file>` | None | No | Custom WASI implementation |
| `use_start_section` | `--use-start-section` | `false` | No | Replace `_start` export with start section |
| `elide_type_info` | `--elide-type-info` | `false` | Yes | Exclude runtime type information |
| `source_map` | `--source-map` | `false` | No | Generates source maps |

Sources: [compiler/src/utils/config.re:330-531]()

## Memory Management Configuration

These options control WebAssembly memory allocation and management.

```mermaid
flowchart TD
    MemoryBase["memory_base: ref(option(int))"] --> HeapStart["Heap Start Address"]
    InitialPages["initial_memory_pages: ref(int)"] --> InitialSize["Initial Memory Size (64KB pages)"]
    MaxPages["maximum_memory_pages: ref(option(int))"] --> GrowthLimit["Memory Growth Limit"]
    ImportMem["import_memory: ref(bool)"] --> MemorySource["Memory Source (Module or Host)"]
    NoGC["no_gc: ref(bool)"] --> MemoryManagement["Memory Management Strategy"]
```

Sources: [compiler/src/utils/config.re:342-405](), [compiler/src/utils/config.re:484-490]()

### Memory Base

Sets the start address for the Grain runtime heap. This is the initial memory address where the Grain heap begins.

- **CLI Flag**: `--memory-base <addr>`
- **Default**: `0x400`
- **Digestible**: Yes

### Initial and Maximum Memory Pages

WebAssembly memory is allocated in 64KB "pages". These options control the initial and maximum memory allocation.

- **Initial Memory Pages**: `--initial-memory-pages <count>` (Default: 64)
- **Maximum Memory Pages**: `--maximum-memory-pages <count>` (Default: No maximum)

### Import Memory

When enabled, the compiled WebAssembly module will import memory from the host environment (`env.memory`) instead of defining its own memory.

- **CLI Flag**: `--import-memory`
- **Default**: `false`
- **Digestible**: No

Sources: [compiler/test/suites/linking.re:127-153]()

## Module System Configuration

These options control module resolution, importing, and linking.

The module search path is constructed from the include directories and the standard library directory:

```javascript
module_search_path = include_dirs + [stdlib_directory]  // stdlib goes last
```

Sources: [compiler/src/utils/config.re:353-370](), [compiler/src/utils/config.re:416-427](), [compiler/src/utils/config.re:476-482](), [compiler/src/utils/config.re:552-569]()

### Include Directories

Additional directories to search for modules. These directories are searched in the order they are specified, before the standard library directory.

- **CLI Flag**: `-I <dir>` or `--include-dirs <dir>`
- **Default**: `[]`
- **Digestible**: No

### Standard Library Directory

Path to the Grain standard library directory. This is where the compiler looks for standard library modules.

- **CLI Flag**: `--stdlib <dir>`
- **Environment Variable**: `GRAIN_STDLIB`
- **Default**: Derived from environment
- **Digestible**: No

### Static Linking

Controls whether modules are statically linked after compilation. When enabled, the compiler will link all dependencies into a single WebAssembly module.

- **CLI Flag**: `--no-link` (to disable)
- **Default**: `true` (linking enabled)
- **Digestible**: No

Sources: [compiler/grainc/grainc.re:90-97]()

## WebAssembly Feature Configuration

These options control specific WebAssembly features in the compilation output.

| Feature | Option | CLI Flag | Effect |
|---------|--------|----------|--------|
| Bulk Memory | `bulk_memory` | `--no-bulk-memory` | Controls use of bulk memory operations |
| WAT Output | `wat` | `--wat` | Generates WebAssembly Text format |
| Tail Call | `no_tail_call` | `--no-wasm-tail-call` | Controls tail call optimization |
| Start Section | `use_start_section` | `--use-start-section` | Uses start section instead of `_start` export |
| WASI | `wasi_polyfill` | `--wasi-polyfill <file>` | Provides custom WASI implementation |

Sources: [compiler/src/utils/config.re:423-516](), [compiler/test/suites/linking.re:87-125]()

### Bulk Memory

Controls whether bulk memory operations are used. Bulk memory operations provide efficient ways to manipulate memory in WebAssembly.

- **CLI Flag**: `--no-bulk-memory` (to disable)
- **Default**: `true` (bulk memory enabled)
- **Digestible**: Yes

### WebAssembly Text Format (WAT)

Produces a WebAssembly Text (.wat) file along with the binary. This file is a human-readable representation of the WebAssembly module.

- **CLI Flag**: `--wat`
- **Default**: `false`
- **Digestible**: No

### Tail Call Optimization

Controls WebAssembly tail-call optimization. Tail-call optimization allows efficient recursion by reusing the current stack frame for the next recursive call when possible.

- **CLI Flag**: `--no-wasm-tail-call`
- **Default**: `false` (tail-call optimization enabled)
- **Digestible**: Yes

### Start Section

When enabled, replaces the `_start` export with a WebAssembly start section during linking. This changes how the WebAssembly module initializes when loaded.

- **CLI Flag**: `--use-start-section`
- **Default**: `false`
- **Digestible**: No

Sources: [compiler/test/suites/linking.re:87-125]()

### WASI Polyfill

Specifies a custom WASI implementation. This allows providing a custom implementation of the WebAssembly System Interface functions.

- **CLI Flag**: `--wasi-polyfill <file>`
- **Default**: None
- **Digestible**: No

Sources: [compiler/test/suites/linking.re:38-49]()

## Compilation Modes

The Grain compiler supports two compilation modes:

```mermaid
flowchart TD
    CompilationMode["compilation_mode: ref(compilation_mode)"] --> Normal["Normal Mode"]
    CompilationMode --> Runtime["Runtime Mode"]
    Normal --> StandardFeatures["Standard Features"]
    Runtime --> RuntimeFeatures["Runtime-specific Features"]
```

| Mode | Description | Use Case |
|------|-------------|----------|
| `Normal` | Standard compilation with all features | Regular application code |
| `Runtime` | Compilation for runtime components | Runtime system implementation |

Sources: [compiler/src/utils/config.re:407-412]()

In `Runtime` mode:
- Garbage collection doesn't exist
- Allocations happen in runtime heap
- No implicit opens are performed

This mode is primarily used when compiling the runtime system itself.

## Output Customization Options

These options control aspects of the compiled output.

### Elide Type Info

Excludes runtime type information used by `toString`/`print`. This can reduce the size of the generated WebAssembly module but limits runtime type introspection capabilities.

- **CLI Flag**: `--elide-type-info`
- **Default**: `false`
- **Digestible**: Yes

### Source Maps

Generates source maps for the compiled WebAssembly, which can be used by debugging tools to map WebAssembly instructions back to the original Grain source code.

- **CLI Flag**: `--source-map`
- **Default**: `false`
- **Digestible**: No

### Debug Information

Includes debugging information in the compiled output, useful for debugging tools.

- **CLI Flag**: `--debug`
- **Default**: `false`
- **Digestible**: No

### Verbose Output

Prints critical information at various stages of compilation, helpful for troubleshooting.

- **CLI Flag**: `--verbose`
- **Default**: `false`
- **Digestible**: No

When `--verbose` is enabled, you can control whether locations are shown in s-expression-converted trees with the `--hide-locs` flag.

### Colored Output

Controls whether colored output is enabled in the compiler's messages.

- **CLI Flag**: `--no-color` (to disable)
- **Default**: `true`
- **Digestible**: No

Sources: [compiler/src/parsing/location.re:261-269]()

## Module Attributes

Since version 0.6.0, Grain supports setting compiler options through module attributes:

```grain
@runtimeMode
@noPervasives
@noExceptionModule
module MyModule
```

These attributes set the corresponding compiler options for the specific module:

| Attribute | Corresponding Option | Effect |
|-----------|---------------------|--------|
| `@runtimeMode` | `compilation_mode` | Sets runtime compilation mode |
| `@noPervasives` | `no_pervasives` | Disables Pervasives auto-import |
| `@noExceptionModule` | `no_exception_mod` | Disables Exception module auto-import |

Sources: [compiler/src/utils/config.re:572-593]()

## Configuration Management API

The `Config` module provides an API for managing configurations programmatically:

```mermaid
flowchart TD
    SaveConfig["save_config()"] --> ConfigState["Configuration State"]
    RestoreConfig["restore_config(config)"] --> ConfigState
    ResetConfig["reset_config()"] --> ConfigState
    WithConfig["with_config(config, thunk)"] --> ConfigState
    PreserveConfig["preserve_config(thunk)"] --> ConfigState
    WithRootConfig["with_root_config(config, thunk)"] --> RootConfigState["Root Configuration State"]
    PreserveRootConfig["preserve_root_config(thunk)"] --> RootConfigState
    PreserveAllConfigs["preserve_all_configs(thunk)"] --> ConfigState
    PreserveAllConfigs --> RootConfigState
    WithAttributeFlags["with_attribute_flags(flags, thunk)"] --> ConfigState
```

Sources: [compiler/src/utils/config.re:199-316]()

| Function | Description |
|----------|-------------|
| `save_config()` | Saves the current configuration |
| `restore_config(config)` | Restores a saved configuration |
| `reset_config()` | Resets all configuration options to defaults |
| `with_config(config, thunk)` | Runs a function with a specific configuration |
| `preserve_config(thunk)` | Runs a function preserving the current configuration |
| `with_root_config(config, thunk)` | Runs a function with a specific root configuration |
| `preserve_root_config(thunk)` | Runs a function preserving the current root configuration |
| `preserve_all_configs(thunk)` | Runs a function preserving all configurations |
| `apply_attribute_flags()` | Applies compiler flags from module attributes |
| `with_attribute_flags()` | Runs a function with specific module attribute flags |

## Implicit Opens

The Grain compiler automatically imports certain modules based on the configuration:

```mermaid
flowchart TD
    ImplicitOpens["get_implicit_opens()"] --> Pervasives["Pervasives Module (pervasives.gr)"]
    ImplicitOpens --> Gc["GC Module (runtime/gc.gr)"]
    ImplicitOpens --> Exception["Exception Module (runtime/exception.gr)"]
    ImplicitOpens --> Equal["Equal Module (runtime/equal.gr)"]
    NoPervasives["no_pervasives"] -.-> |disables| Pervasives
    RuntimeMode["Runtime Mode"] -.-> |disables all| ImplicitOpens
    NoExceptionMod["no_exception_mod"] -.-> |disables| Exception
```

Sources: [compiler/src/utils/config.re:595-630]()

The implicit opens are controlled by configuration options and determine which modules are automatically imported into every Grain program. The `get_implicit_opens()` function computes the list of modules to import based on the current configuration.