<!-- source: DeepWiki mcp.deepwiki.com · repo hylang/hy · page 2 Language Architecture · fetched 2026-11-17 -->

# Language Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [docs/tutorial.rst](docs/tutorial.rst)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/compiler.py](hy/compiler.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [tests/compilers/test_ast.py](tests/compilers/test_ast.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/test_bin.py](tests/test_bin.py)

</details>



This document provides an overview of Hy's high-level architecture, explaining how the language is organized and how it integrates with Python. It focuses on the core components and their interrelationships that enable Hy to function as a Lisp dialect on top of Python. For specific details about the compilation process, see [Compilation Pipeline](#2.1), for information about Hy's internal representation of code see [Model System](#2.2), and for details on how identifiers are mapped between Hy and Python, see [Symbol Mangling](#2.3).

## Overview of Hy Architecture

Hy is designed as a Lisp-like language that transpiles to Python's Abstract Syntax Tree (AST), allowing it to leverage the full power of the Python ecosystem while providing the syntactic flexibility of Lisp. The architecture consists of several core components that work together to transform Hy source code into executable Python bytecode.

```mermaid
flowchart TB
    subgraph "Compilation Process"
        direction LR
        hySource["Hy Source Code"]
        hyModels["Hy Models"]
        expandedModels["Macro-Expanded Models"]
        pythonAST["Python AST"]
        pythonBytecode["Python Bytecode"]
        execution["Execution"]
        
        hySource -->|"HyReader"| hyModels
        hyModels -->|"macroexpand"| expandedModels
        expandedModels -->|"HyASTCompiler"| pythonAST
        pythonAST -->|"ast_compile"| pythonBytecode
        pythonBytecode -->|"Python VM"| execution
    end
```

Sources: [hy/compiler.py:43-54](), [hy/compiler.py:326-716](), [hy/compiler.py:828-925]()

## Core Components

Hy's architecture is built around several key components that implement different aspects of the language:

```mermaid
graph TD
    subgraph "Core Hy Components"
        models["Model System<br>Symbol, Expression, List, etc."]
        reader["Reader System<br>HyReader"]
        compiler["Compiler System<br>HyASTCompiler"]
        macros["Macro System<br>macroexpand"]
        importer["Importer System<br>HyLoader"]
        cmdline["Command-Line Tools<br>hy, hyc, hy2py"]
    end
    
    reader -->|"creates"| models
    models -->|"input to"| compiler
    macros -->|"transforms"| models
    compiler -->|"produces"| pythonAST["Python AST"]
    importer -->|"uses"| compiler
    cmdline -->|"invokes"| compiler
    cmdline -->|"invokes"| importer
```

Sources: [hy/compiler.py:13-39](), [hy/importer.py:11-163](), [hy/cmdline.py:23-52]()

### Model System

The Model System represents Hy code through a hierarchy of model objects. These models form the fundamental building blocks that the compiler operates on.

```mermaid
classDiagram
    class Object {
        +start_line
        +start_column
        +end_line
        +end_column
        +source
        +filename
    }
    class Symbol {
        +name: str
    }
    class Expression {
        +Collection of models
    }
    class List {
        +Collection of models
    }
    class Dict {
        +Key-value pairs
    }
    class Keyword {
        +name: str
    }
    Object <|-- Symbol
    Object <|-- Expression
    Object <|-- List
    Object <|-- Dict
    Object <|-- Keyword
```

The Model System provides the foundation for representing Hy code in memory. Each model type corresponds to a specific syntactic element in Hy, with `Symbol` representing identifiers, `Expression` representing function calls or macro invocations, `List` representing Hy lists, and so on.

Sources: [hy/compiler.py:17-36]()

### Reader System

The Reader System is responsible for parsing Hy source code into model objects. It tokenizes the input text and constructs the appropriate model objects based on the syntax.

```mermaid
flowchart LR
    source["Hy Source Code"] --> tokenizer["Tokenizer"]
    tokenizer --> parser["Parser"]
    parser --> models["Hy Models"]
```

The `HyReader` class handles the parsing of Hy source code and produces the model objects that represent the code structure. It supports features like reader macros, which allow for custom syntax extensions at the parsing level.

Sources: [hy/compiler.py:37](), [hy/reader/__init__.py]()

### Compiler System

The Compiler System is responsible for translating Hy models into Python AST nodes. This is a central component that bridges the gap between Hy's syntax and Python's execution model.

```mermaid
flowchart LR
    subgraph "HyASTCompiler"
        direction TB
        models["Hy Models"] --> macroexpansion["Macro Expansion"]
        macroexpansion --> compilation["Model Compilation"]
        compilation --> pythonAST["Python AST"]
    end
    
    subgraph "Key Classes"
        direction TB
        compiler["HyASTCompiler<br>Main compiler class"]
        result["Result<br>Compilation result representation"]
        asty["Asty<br>AST node creation helper"]
    end
```

The `HyASTCompiler` class is the heart of the compilation process. It takes Hy model objects and converts them into equivalent Python AST nodes. The compilation process involves several steps:

1. **Model Processing**: Handling different types of model objects appropriately
2. **Macro Expansion**: Expanding macros at compile-time
3. **AST Generation**: Creating Python AST nodes that represent the semantics of the original Hy code

The `Result` class plays a crucial role in maintaining the state during compilation, representing both statements and expressions in a way that reconciles Hy's expression-oriented nature with Python's statement-oriented syntax.

Sources: [hy/compiler.py:326-716](), [hy/compiler.py:144-220](), [hy/compiler.py:100-141]()

### Macro System

The Macro System enables compile-time code transformation, a defining feature of Lisp languages. Macros are functions that run during compilation and generate or modify code.

```mermaid
flowchart LR
    subgraph "Macro Expansion"
        direction TB
        macroCall["Macro Call<br>(Expression with macro as first element)"]
        macroFunc["Macro Function<br>Code transformation logic"]
        expandedCode["Expanded Code<br>Generated Hy models"]
    end
    
    macroCall -->|"macroexpand"| macroFunc
    macroFunc -->|"returns"| expandedCode
    expandedCode -->|"further processing"| compiler["Compiler"]
```

Macros in Hy allow for powerful metaprogramming capabilities. The `macroexpand` function is responsible for identifying and expanding macros within expressions. This enables users to extend the language with custom syntax and control structures.

Sources: [hy/compiler.py:15](), [hy/compiler.py:566]()

### Importer System

The Importer System integrates Hy with Python's import machinery, allowing Hy modules to be imported from Python and vice versa.

```mermaid
flowchart TB
    subgraph "Import Process"
        direction TB
        hySource["Hy Source File (.hy)"]
        hyModels["Hy Models"]
        pythonAST["Python AST"]
        pythonBytecode["Python Bytecode"]
        module["Python Module Object"]
    end
    
    hySource -->|"HyLoader"| hyModels
    hyModels -->|"hy_compile"| pythonAST
    pythonAST -->|"compile"| pythonBytecode
    pythonBytecode -->|"exec"| module
    
    subgraph "Import Hooks"
        direction TB
        hyLoader["HyLoader<br>Loads .hy files"]
        sourceFileLoader["SourceFileLoader<br>Python's loader"]
        zipImporter["Zip Importer<br>Handles imports from ZIP archives"]
    end
```

The `HyLoader` class extends Python's `SourceFileLoader` to handle Hy source files. The importer system hooks into Python's import machinery by registering `.hy` as a valid source file extension and providing the necessary loading and compilation functionality.

Sources: [hy/importer.py:162-163](), [hy/importer.py:105-126](), [hy/importer.py:131-150]()

## Compilation Pipeline

The compilation pipeline represents the end-to-end process from Hy source code to execution.

```mermaid
sequenceDiagram
    participant Source as "Hy Source Code"
    participant Reader as "HyReader"
    participant Models as "Hy Models"
    participant Macros as "Macro System"
    participant Compiler as "HyASTCompiler"
    participant PythonAST as "Python AST"
    participant PythonVM as "Python Virtual Machine"
    
    Source->>Reader: read_many()
    Reader->>Models: Parse into models
    Models->>Macros: macroexpand()
    Macros->>Models: Return expanded models
    Models->>Compiler: compile()
    Compiler->>PythonAST: Generate Python AST
    PythonAST->>PythonVM: compile() & execute
```

The compilation pipeline begins with Hy source code, which is read by the `HyReader` to create Hy model objects. These models may contain macros, which are expanded by the `macroexpand` function. The expanded models are then compiled by the `HyASTCompiler` to produce Python AST nodes. Finally, these AST nodes are compiled to Python bytecode and executed by the Python virtual machine.

The `hy_compile` function ties these steps together, serving as the primary entry point for the compilation process.

Sources: [hy/compiler.py:828-925](), [hy/importer.py:121-125]()

## Integration with Python

Hy seamlessly integrates with Python, allowing Hy code to use Python libraries and vice versa.

```mermaid
flowchart TB
    subgraph "Python Integration"
        direction TB
        pythonCode["Python Code"]
        hyCode["Hy Code"]
        pythonLibraries["Python Libraries"]
        hyModules["Hy Modules"]
    end
    
    pythonCode -->|"import hy; import hy_module"| hyModules
    hyCode -->|"(import python_module)"| pythonLibraries
    
    subgraph "Key Integration Points"
        direction TB
        importer["hy.importer<br>Enables .hy file imports"]
        interop["Python Interop<br>Dot notation, function calls"]
        macroAccess["Macro Access<br>require macro"]
    end
```

Hy achieves Python integration through several mechanisms:

1. **Import System**: Hy extends Python's import system to handle `.hy` files
2. **AST Compilation**: By compiling to Python AST, Hy code can directly interact with Python objects
3. **Python Interoperability Syntax**: Hy provides syntax for Python interoperability, such as dot notation for attribute access
4. **Module Integration**: Hy modules can be imported from Python and vice versa

Sources: [hy/importer.py:1-187](), [docs/tutorial.rst:278-288]()

## Command-Line Interface

Hy provides several command-line tools for working with Hy code.

```mermaid
flowchart LR
    subgraph "Command-Line Tools"
        direction TB
        hy["hy<br>Run Hy code or REPL"]
        hyc["hyc<br>Compile Hy code to bytecode"]
        hy2py["hy2py<br>Convert Hy to Python"]
    end
    
    hy -->|"executes"| hyCode["Hy Code"]
    hyc -->|"compiles"| bytecode["Python Bytecode"]
    hy2py -->|"translates"| pythonCode["Python Code"]
    
    subgraph "Implementation Classes"
        direction TB
        cmdline["cmdline_handler<br>Processes command-line arguments"]
        repl["REPL<br>Interactive environment"]
        hyCompiler["hy_compile<br>Compilation function"]
    end
```

The command-line interface provides different tools for working with Hy:

- **hy**: Runs Hy code or launches an interactive REPL
- **hyc**: Compiles Hy code to Python bytecode
- **hy2py**: Converts Hy code to equivalent Python code

These tools make use of the core Hy components for parsing, compiling, and executing Hy code.

Sources: [hy/cmdline.py:51-59](), [hy/cmdline.py:67-314](), [hy/cmdline.py:327-350](), [hy/cmdline.py:414-498]()

## Error Handling

Hy includes a comprehensive error handling system to provide meaningful error messages during parsing, compilation, and execution.

```mermaid
classDiagram
    class HyError {
        Base error class
    }
    class HyLanguageError {
        +msg: str
        +filename: str
        +text: str
        +lineno: int
        +offset: int
        +compute_lineinfo()
    }
    class HyInternalError {
        Unexpected internal errors
    }
    class HySyntaxError {
        Syntax errors
    }
    class HyCompileError {
        Compilation errors
    }
    class HyMacroExpansionError {
        Macro expansion errors
    }
    
    HyError <|-- HyLanguageError
    HyError <|-- HyInternalError
    HyLanguageError <|-- HySyntaxError
    HyInternalError <|-- HyCompileError
    HyLanguageError <|-- HyMacroExpansionError
```

The error handling system provides detailed error messages with source code context, making it easier to debug Hy code. The `filtered_hy_exceptions` context manager can be used to filter internal Hy frames from tracebacks, showing only user-relevant information.

Sources: [hy/errors.py:14-26](), [hy/errors.py:30-140](), [hy/errors.py:243-300]()

## Execution Flow

This section outlines the typical flow of execution when running a Hy program.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command-Line Interface"
    participant Importer as "Importer System"
    participant Reader as "Reader System"
    participant Compiler as "Compiler System"
    participant Python as "Python Runtime"
    
    User->>CLI: Run hy script.hy
    CLI->>Importer: Load script.hy
    Importer->>Reader: Parse script.hy
    Reader->>Compiler: Compile Hy models
    Compiler->>Python: Execute Python bytecode
    Python->>User: Program output
```

When a user runs a Hy program, the following steps occur:

1. The command-line interface processes arguments and determines how to run the code
2. The importer system loads the specified Hy file
3. The reader parses the Hy source code into model objects
4. The compiler transforms the model objects into Python AST
5. The Python AST is compiled to bytecode and executed by the Python runtime

This flow ensures seamless execution of Hy code within the Python ecosystem.

Sources: [hy/cmdline.py:67-314](), [hy/importer.py:62-77](), [hy/compiler.py:828-925]()

## Conclusion

Hy's architecture is designed to provide a Lisp-like language experience while leveraging the power and ecosystem of Python. The core components work together to transform Hy source code into executable Python bytecode, enabling seamless integration between Hy and Python.

The compilation pipeline, model system, reader, compiler, and macro system form the foundation of Hy, while the importer system and command-line interface provide the necessary tools for working with Hy code in practice.

This architecture allows Hy to offer the expressiveness and metaprogramming capabilities of Lisp with the practicality and extensive library support of Python.

---

