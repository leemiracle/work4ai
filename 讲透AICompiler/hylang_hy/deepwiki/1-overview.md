<!-- source: DeepWiki mcp.deepwiki.com · repo hylang/hy · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [README.md](README.md)
- [docs/env_var.rst](docs/env_var.rst)
- [docs/hacking.rst](docs/hacking.rst)
- [docs/index.rst](docs/index.rst)
- [docs/model_patterns.rst](docs/model_patterns.rst)
- [docs/versioning.rst](docs/versioning.rst)
- [hy/__main__.py](hy/__main__.py)
- [hy/core/__init__.py](hy/core/__init__.py)
- [hy/model_patterns.py](hy/model_patterns.py)

</details>



This document provides an introduction to the Hy language, explaining what Hy is, its philosophy, its architecture, and how it integrates with Python. For installation instructions, see [Installation and Setup](#1.1). For basic usage guidelines, see [Basic Usage](#1.2).

## What is Hy?

Hy is a Lisp dialect embedded in Python that transforms its Lisp code into Python abstract syntax tree (AST) objects. This integration allows you to harness the entire Python ecosystem while writing in Lisp syntax.

The core philosophy of Hy is expressed in the README: "Lisp and Python should love each other. Let's make it happen." This philosophy drives the design of a language that combines Lisp's expressiveness with Python's pragmatism and extensive library ecosystem.

Hy is semantically versioned (starting with version 1.0.0) and is tested on all maintained versions of CPython (Linux, Windows, and Mac OS) and recent versions of PyPy. Each version of Hy also has a nickname, accessible via the `hy.nickname` attribute.

Sources: [README.md:8-12](), [docs/index.rst:13-15](), [docs/versioning.rst:5-9]()

## Code Execution Pipeline

The following diagram illustrates how Hy code is processed and executed:

```mermaid
flowchart LR
    HySource["\"Hy Source Code\"\n\"(Lisp syntax)\""] --> HyReader["\"HyReader\"\n\"(Tokenizing & Parsing)\""]
    HyReader --> HyModels["\"Hy Models\"\n\"(Symbol, Expression, List)\""]
    HyModels --> MacroSystem["\"Macro System\"\n\"(macroexpand function)\""]
    MacroSystem --> HyASTCompiler["\"HyASTCompiler\"\n\"(hy_compile function)\""]
    HyASTCompiler --> PyAST["\"Python AST\""]
    PyAST --> PyBytecode["\"Python Bytecode\""]
    PyBytecode --> Execution["\"Python Runtime\""]
    
    subgraph "\"Hy-specific Processing\""
        HyReader
        HyModels
        MacroSystem
        HyASTCompiler
    end
    
    subgraph "\"Python Integration\""
        PyAST
        PyBytecode
        Execution
    end
```

This pipeline shows how Hy code progresses from Lisp syntax to execution:

1. **Hy Source Code**: Written in Lisp syntax
2. **`HyReader`**: Tokenizes and parses the source code
3. **Hy Models**: Represents code using `Symbol`, `Expression`, `List`, and other model classes
4. **Macro System**: Transforms code at compile time using the `macroexpand` function
5. **`HyASTCompiler`**: Converts Hy models to Python AST through the `hy_compile` function
6. **Python AST**: Standard Python abstract syntax tree representation
7. **Python Bytecode**: Compiled bytecode
8. **Python Runtime**: Execution of the bytecode

For a detailed explanation of this compilation process, see [Compilation Pipeline](#2.1).

Sources: Based on the systems architecture analysis in the prompt

## Core Architecture Components

The Hy language system consists of several interconnected components:

```mermaid
graph TD
    subgraph "\"Core Language Processing\""
        compiler["\"HyASTCompiler\"\n\"hy_compile function\""]
        models["\"Model System\"\n\"Symbol, Expression, List\""]
        reader["\"HyReader\"\n\"Parsing, Token Processing\""]
    end

    subgraph "\"Metaprogramming\""
        macros["\"Macro System\"\n\"macroexpand, macro decorator\""]
        coreMacros["\"Core Macros\"\n\"cond, when, defreader\""]
        resMacros["\"Result Macros\"\n\"compile_if, compile_for\""]
    end

    subgraph "\"User Interfaces\""
        cmdline["\"Command-Line Interface\"\n\"hy_main, HyLoader\""]
        repl["\"REPL Environment\"\n\"HyCompile, interactive tools\""]
        completer["\"Completion System\"\n\"tab completion\""]
    end

    models --> compiler
    reader --> models
    macros --> compiler
    coreMacros --> macros
    resMacros --> compiler
    compiler --> cmdline
    compiler --> repl
    completer --> repl
    cmdline --> repl
```

### Core Language Processing
- **`HyReader`**: Parses Hy source code into model objects
- **Model System**: Provides classes like `Symbol`, `Expression`, and `List` (defined in [hy/models.py]()) to represent Hy code
- **`HyASTCompiler`**: Converts Hy models into Python AST using the `hy_compile` function

### Metaprogramming
- **Macro System**: Enables compile-time code transformation through the `macroexpand` function
- **Core Macros**: Built-in macros like `cond`, `when`, and `defreader` that provide essential language functionality
- **Result Macros**: Special macros for compilation control including `compile_if` and `compile_for`

### User Interfaces
- **Command-Line Interface**: Provides entry points through `hy_main` and `HyLoader`
- **REPL Environment**: Interactive Read-Eval-Print Loop implemented using `HyCompile`
- **Completion System**: Tab completion for the REPL

For more comprehensive explanations of these systems, see [Language Architecture](#2).

Sources: Based on the systems architecture diagrams in the prompt, [hy/model_patterns.py:20-32]()

## Entry Points and System Relationships

The following diagram illustrates how the different components of Hy connect to user-facing entry points:

```mermaid
graph TD
    subgraph "\"Entry Points\""
        hy["\"hy command\"\n\"REPL/script execution\""]
        hyc["\"hyc command\"\n\"bytecode compilation\""]
        hy2py["\"hy2py command\"\n\"Hy to Python conversion\""]
    end
    
    subgraph "\"Core Compiler\""
        HyCompiler["\"HyASTCompiler\""]
        Result["\"Result class\"\n\"AST nodes + context\""]
        hy_compile["\"hy_compile function\""]
        macroexpand["\"macroexpand function\""]
    end
    
    subgraph "\"Models & Parsing\""
        HyModels["\"Hy Models\"\n\"Object, Symbol, Expression\""]
        HyReader["\"HyReader\""]
        as_model["\"as_model function\""]
        mangle["\"Symbol mangling\""]
    end
    
    subgraph "\"Language Extensions\""
        CoreMacros["\"Core Macros\"\n\"if, for, defn\""]
        PatternMacros["\"Pattern Macros\""]
        ReaderMacros["\"Reader Macros\"\n\"defreader\""]
    end
    
    HyModels --> HyCompiler
    HyReader --> HyModels
    CoreMacros --> macroexpand
    PatternMacros --> macroexpand
    ReaderMacros --> HyReader
    macroexpand --> hy_compile
    HyCompiler --> Result
    HyCompiler --> hy_compile
    hy_compile --> hy
    hy_compile --> hyc
    hy_compile --> hy2py
    mangle --> HyModels
    as_model --> HyModels
```

This diagram shows how the main command-line tools connect to Hy's internal components:
- The `hy` command (REPL/script execution) connects via the `hy_main` function ([hy/__main__.py:4-8]())
- The `hyc` command compiles Hy to bytecode
- The `hy2py` command converts Hy code to Python

These all rely on the `hy_compile` function, which depends on the `HyASTCompiler` and `macroexpand` functionality.

For more details on these command-line tools, see [Command-Line Interface](#5).

Sources: Based on the Component Relationships diagram in the prompt, [hy/__main__.py:1-9]()

## Model Patterns System

Hy includes a sophisticated model pattern system for parsing and manipulating Hy code structures. The `hy.model_patterns` module provides parser combinators designed specifically for working with Hy models.

Key components of this system include:

| Pattern Matcher | Description | Purpose |
|-----------------|-------------|---------|
| `FORM` | Matches any token | General form matching |
| `SYM` | Matches a `Symbol` instance | Symbol-specific patterns |
| `KEYWORD` | Matches a `Keyword` instance | Keyword patterns |
| `STR` | Matches a `String` instance | String literal patterns |
| `LITERAL` | Matches any literal model type | Literal value matching |
| `sym(wanted)` | Matches a specific symbol name | Named symbol patterns |
| `brackets(...)` | Matches contents in `List` structure | List structure matching |
| `pexpr(...)` | Matches contents in `Expression` structure | Expression matching |

This system is particularly useful for implementing macros and compiler transformations. It allows for detecting complex patterns in code trees, similar to how regular expressions match patterns in text.

For more details on model patterns, see [Model System](#2.2).

Sources: [hy/model_patterns.py:35-43](), [hy/model_patterns.py:47-96](), [docs/model_patterns.rst:5-106]()

## Metaprogramming Capabilities

Hy provides powerful metaprogramming facilities that allow you to extend and customize the language:

```mermaid
flowchart TD
    subgraph "\"Metaprogramming Capabilities\""
        Macros["\"Regular Macros\"\n\"defmacro\""]
        ReaderMacros["\"Reader Macros\"\n\"defreader\""]
        PatternMacros["\"Pattern Macros\"\n\"pattern_macro\""]
        
        CompileTime["\"Compile-time Execution\"\n\"eval-when-compile\""]
        QuoteSystem["\"Quoting System\"\n\"quote, quasiquote\""]
    end
    
    subgraph "\"Interoperability\""
        PyInterop["\"Python Integration\"\n\"hy.I import sugar\""]
        MacroImport["\"Macro Import\"\n\"require\""]
        Export["\"Symbol/Macro Export\"\n\"export\""]
    end
    
    Macros --> CompileTime
    ReaderMacros --> CompileTime
    PatternMacros --> CompileTime
    
    QuoteSystem --> Macros
    
    Macros --> MacroImport
    Macros --> Export
    ReaderMacros --> Export
```

This diagram shows how different types of macros (`defmacro`, `defreader`, `pattern_macro`) interact with compile-time execution and the quoting system, as well as how they connect to Hy's interoperability features.

For more detailed information on macros, see [Macro System](#4).

Sources: Based on the Metaprogramming diagram in the prompt

## Community and Development

Hy is developed by an active community of contributors listed in the `AUTHORS` file. The project is licensed under the MIT (Expat) license and is currently maintained by Kodi Arfer.

The project welcomes contributions of various kinds:
- Bug reports and fixes
- Feature requests and implementations
- Test improvements
- Documentation enhancements
- Community support

The Hy community adheres to a code of conduct that ensures a respectful and inclusive environment for all participants, as detailed in the `CONTRIBUTING.rst` file.

Sources: [README.md:21-31](), [CONTRIBUTING.rst:1-20](), [CONTRIBUTING.rst:140-176](), [AUTHORS:1-113]()

## Getting Started

To start using Hy, install it via pip:

```
pip3 install --user hy
```

After installation, you can:
- Start the interactive REPL: `hy`
- Run a Hy program: `hy myprogram.hy`
- Run Hy as a Python module: `python -m hy`

The REPL's behavior can be customized through environment variables:
- `HYSTARTUP`: Path to a file containing Hy code to execute when starting the REPL
- `HY_HISTORY`: Path to save REPL history (default: `~/.hy-history`)
- `HY_SHOW_INTERNAL_ERRORS`: Controls visibility of internal error details
- `HY_MESSAGE_WHEN_COMPILING`: Controls compilation messages

For more detailed installation instructions, see [Installation and Setup](#1.1).

Sources: [docs/index.rst:20-22](), [README.md:14-16](), [hy/__main__.py:1-9](), [docs/env_var.rst:9-27]()

---

