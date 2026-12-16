# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [hy/__init__.py](hy/__init__.py)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/completer.py](hy/completer.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [setup.py](setup.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/test_bin.py](tests/test_bin.py)
- [tests/test_completer.py](tests/test_completer.py)

</details>



This page guides you through installing Hy and setting up your environment for development. It covers prerequisites, installation methods, command-line tools, environment configuration, and basic verification steps. For information about using Hy after installation, see [Basic Usage](#1.2).

## Prerequisites

Before installing Hy, ensure you have the following:

- **Python**: Hy requires Python 3.9 or newer, with support for Python versions up to 3.13
- **pip**: The Python package installer (usually comes with Python)

Hy is a Lisp dialect that transforms its code into Python abstract syntax trees, so Python is the only hard dependency.

Sources: [setup.py:46-46](), [NEWS.rst:20-23]()

## Installation Methods

### Using pip (Recommended)

The simplest way to install Hy is through pip:

```bash
pip install hy
```

For a specific version:

```bash
pip install hy==1.0.0
```

### Installing from Source

For the latest development version, you can install from source:

```bash
git clone https://github.com/hylang/hy
cd hy
pip install -e .
```

## Installation Process

The diagram below illustrates the installation process and what happens during Hy installation:

```mermaid
flowchart TD
    A["pip install hy"] --> B["Download and Extract Package"]
    B --> C["Setup Process"]
    C --> D["Install Dependencies<br>funcparserlib ~= 1.0"]
    C --> E["Install Entry Point Scripts<br>hy, hyc, hy2py"]
    C --> F["Precompile Hy Files"]
    D --> G["Hy Ready to Use"]
    E --> G
    F --> G
    G --> H["REPL<br>Interactive Shell"]
    G --> I["Run Scripts<br>.hy files"]
    G --> J["Compile Hy Code<br>to Python bytecode"]
```

Sources: [setup.py:41-87](), [setup.py:7-9]()

## Verifying Installation

After installation, verify that Hy is correctly installed by running:

```bash
hy --version
```

This should display the version of Hy you've installed.

To test the REPL (Read-Eval-Print Loop), simply run:

```bash
hy
```

This will start the interactive Hy environment where you can type Hy expressions.

Sources: [hy/cmdline.py:52-52](), [hy/cmdline.py:318-324]()

## Command-Line Tools

Hy provides several command-line tools to work with Hy code:

```mermaid
flowchart LR
    subgraph "Hy CLI Tools"
        direction TB
        hy["hy<br>Run REPL or Hy scripts"]
        hyc["hyc<br>Compile Hy to bytecode"]
        hy2py["hy2py<br>Convert Hy to Python"]
    end
    
    hy -->|"Execute"| hyFile[".hy Files"]
    hy -->|"Interactive"| repl["REPL Environment"]
    hyc -->|"Compile"| hyFile
    hyc -->|"Produce"| pycFile[".pyc Files"]
    hy2py -->|"Convert"| hyFile
    hy2py -->|"Produce"| pyFile[".py Files"]
    
    classDef fileType stroke-dasharray: 5 5;
    class hyFile,pycFile,pyFile fileType;
```

### The `hy` Command

The `hy` command is the primary interface for running Hy code:

| Option | Description |
|--------|-------------|
| `-c CMD` | Run a command |
| `-m MODULE` | Run a module |
| `-i` | Launch REPL after running script |
| `--spy` | Print equivalent Python code before executing |
| `-B` | Don't write .py[co] files on import |
| `-E` | Ignore PYTHON* environment variables |
| `--repl-output-fn` | Specify a function for printing REPL output |
| `-u, --unbuffered` | Force stdout and stderr to be unbuffered |

Example usage:

```bash
# Run a Hy script
hy script.hy

# Run a Hy module
hy -m mymodule

# Run code and launch REPL
hy -i script.hy

# Run a command
hy -c '(print "Hello, World!")'
```

Sources: [hy/cmdline.py:51-216](), [hy/cmdline.py:318-324]()

### The `hyc` Command

The `hyc` command compiles Hy files to Python bytecode:

```bash
hyc file.hy
```

This creates a compiled `.pyc` file that can be imported by Python without recompilation.

Sources: [hy/cmdline.py:327-350](), [setup.py:47-52]()

### The `hy2py` Command

The `hy2py` command converts Hy code to Python code:

```bash
# Convert a single file
hy2py file.hy

# Convert a module
hy2py -m mymodule

# Convert from stdin
hy2py -
```

Options include:

| Option | Description |
|--------|-------------|
| `-m MODULE` | Convert Hy module |
| `-s, --with-source` | Show the parsed source structure |
| `-a, --with-ast` | Show the generated AST |
| `-np, --without-python` | Don't show the generated Python code |
| `-o, --output` | Specify output file/directory |

Sources: [hy/cmdline.py:353-498]()

## Environment Configuration

Hy supports various environment variables to customize your experience:

| Variable | Description | Default |
|----------|-------------|---------|
| `HYSTARTUP` | Path to a Hy script to run at REPL startup | None |
| `HY_HISTORY` | Path to the REPL history file | `~/.hy-history` |
| `HY_SHOW_INTERNAL_ERRORS` | Show internal errors in tracebacks | `False` |
| `PYTHONDONTWRITEBYTECODE` | Don't write .py[co] files | Respected by Hy |
| `PYTHONPATH` | Path for module searches | Respected by Hy |

Sources: [hy/completer.py:122-122](), [hy/errors.py:11-11](), [tests/test_bin.py:449-476]()

## REPL Configuration

The Hy REPL (Read-Eval-Print Loop) provides an interactive environment for Hy development:

```mermaid
sequenceDiagram
    participant User
    participant REPL as "Hy REPL"
    participant Reader as "HyReader"
    participant Compiler as "HyCompiler"
    participant Python as "Python Interpreter"
    
    User->>REPL: Start REPL (hy command)
    Note over REPL: Load HYSTARTUP if exists
    REPL->>User: Display prompt (sys.ps1)
    
    User->>REPL: Enter Hy code
    REPL->>Reader: Parse code
    Reader->>REPL: Return Hy model
    REPL->>Compiler: Compile model to Python AST
    Compiler->>Python: Execute compiled code
    Python->>REPL: Return result
    REPL->>User: Display result
    
    Note over REPL: Store history in HY_HISTORY
```

### REPL Options

The REPL can be customized with the following:

- `--spy` option to show Python equivalents of Hy code
- `--repl-output-fn` to customize output formatting
- Startup script via `HYSTARTUP` environment variable
- Custom prompt via `repl-ps1` and `repl-ps2` variables in your startup script

Sources: [hy/cmdline.py:241-248](), [hy/repl.py](), [tests/test_bin.py:449-476]()

## Import System Integration

Hy integrates with Python's import system, allowing you to import `.hy` files as Python modules:

```mermaid
flowchart TD
    A["import mymodule"] --> B{"Is it a .hy file?"}
    B -->|"Yes"| C["Parse with HyReader"]
    B -->|"No"| D["Standard Python import"]
    C --> E["Compile to Python AST"]
    E --> F["Execute as Python module"]
    D --> F
```

Key integration points:

- `.hy` files can be imported directly from Python
- Hy modules are compiled to bytecode for faster subsequent imports
- Relative imports work as expected
- ZIP imports are supported

Sources: [hy/importer.py:1-187](), [hy/__init__.py:15-17]()

## Debugging and Troubleshooting

### Common Issues

1. **Import Errors**: Ensure your `PYTHONPATH` includes directories with Hy modules.
2. **Syntax Errors**: Check for proper syntax in your Hy code.
3. **Version Mismatches**: Verify your Python version is compatible with your Hy version.

### Error Handling

Hy provides filtered tracebacks that hide internal Hy frames by default, making errors easier to understand. You can see more details by setting:

```bash
export HY_SHOW_INTERNAL_ERRORS=1
```

Sources: [hy/errors.py:11-11](), [hy/errors.py:242-300]()

## Next Steps

After installation, you can:

1. Explore the Hy REPL by running `hy`
2. Try writing simple Hy programs
3. Convert Python code to Hy using `hy2py` in reverse mode
4. Learn about Hy's syntax and features in [Basic Usage](#1.2)

Sources: [hy/cmdline.py:51-216]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [docs/cli.rst](docs/cli.rst)
- [docs/interop.rst](docs/interop.rst)
- [docs/repl.rst](docs/repl.rst)
- [docs/semantics.rst](docs/semantics.rst)
- [docs/syntax.rst](docs/syntax.rst)
- [docs/tutorial.rst](docs/tutorial.rst)
- [docs/whyhy.rst](docs/whyhy.rst)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [hy/pyops.hy](hy/pyops.hy)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/native_tests/keywords.hy](tests/native_tests/keywords.hy)
- [tests/test_bin.py](tests/test_bin.py)

</details>



This document provides an introduction to the basic usage of Hy, a Lisp dialect that runs on top of Python. It covers how to run Hy code via the command line, basic syntax patterns, and common operations. For installation instructions, see [Installation and Setup](#1.1). For detailed explanations of Hy's architecture, see [Language Architecture](#2).

## Running Hy Code

There are several ways to run Hy code using the command-line interface:

**Basic Hy Command Line Usage Patterns**

```mermaid
flowchart TD
    A["hy command"] --> B{"Command options"}
    B -->|"hy"| C["Interactive REPL\n(if TTY)"]
    B -->|"hy script.hy"| D["Execute Hy script"]
    B -->|"hy -c '(+ 1 2)'"| E["Execute code string"]
    B -->|"hy -m module.name"| F["Run module as script"]
    B -->|"hy -"| G["Execute from stdin"]
    B -->|"hy -i script.hy"| H["Run script then REPL"]
    B -->|"hy --spy"| I["REPL with Python output"]
    
    J["Additional tools"] --> K["hy2py\n(Convert Hy to Python)"]
    J --> L["hyc\n(Compile Hy to bytecode)"]
```

Sources: [hy/cmdline.py:51-64](), [hy/cmdline.py:318-324](), [docs/cli.rst:10-66]()

### Interactive REPL

The most basic way to use Hy is through its REPL (Read-Eval-Print Loop), which you can start by running the `hy` command without arguments:

```
$ hy
=> (+ 1 2)
3
=> 
```

The REPL provides an interactive environment where you can experiment with Hy code. Special REPL variables include:
- `*1`, `*2`, `*3`: Results of the last three expressions
- `*e`: The most recent uncaught exception

You can also customize the REPL's behavior:
- `--spy`: Show the Python equivalent of your Hy code before executing
- `--repl-output-fn`: Change how results are displayed (e.g., `--repl-output-fn=repr` for Python-style output)

Sources: [docs/repl.rst:1-91](), [hy/cmdline.py:241-314]()

### Running Scripts

To execute a Hy script file:

```
$ hy myscript.hy arg1 arg2
```

Command-line arguments are accessible in the script via `sys.argv` (where `sys.argv[0]` is the script name and `sys.argv[1:]` are the arguments).

Sources: [hy/cmdline.py:266-294]()

### Other Execution Methods

- Execute a single expression: `hy -c '(print "Hello")'`
- Run a module: `hy -m mymodule.mysubmodule`
- Run interactively after executing a script: `hy -i script.hy`
- Execute code from standard input: `echo '(print "Hi")' | hy`

Sources: [hy/cmdline.py:222-260]()

## Basic Syntax

Hy uses a Lisp-style syntax with expressions enclosed in parentheses. Understanding the basic syntax elements is essential for working with Hy effectively.

**Hy Code Structure and Elements**

```mermaid
graph TD
    A["Hy Code Elements"] --> B["Expressions\n(function arg1 arg2)"]
    A --> C["Literal Values"]
    A --> D["Symbols\n(identifiers)"]
    A --> E["Keywords\n(:keyword)"]
    
    C --> F["Numbers\n1, 1.2, 3j"]
    C --> G["Strings\n\"hello\""]
    C --> H["Collections"]
    H --> I["Lists [1 2 3]"]
    H --> J["Dictionaries {key val}"]
    H --> K["Sets #{1 2 3}"]
    H --> L["Tuples #(1 2 3)"]
    
    B --> M["Function Calls\n(+ 1 2)"]
    B --> N["Special Forms\n(if condition then else)"]
    B --> O["Macros\n(defmacro ...)"]
```

Sources: [docs/syntax.rst:1-76](), [docs/tutorial.rst:16-91]()

### Expressions

Expressions are enclosed in parentheses and typically represent function or macro calls:

```
(print "Hello, world!")  ; Calls the print function
(+ 1 2 3)                ; Adds numbers (equivalent to 1 + 2 + 3 in Python)
```

The first element in an expression determines what the expression does:
- If it's a function, the expression is a function call
- If it's a macro, the expression is expanded at compile-time
- If it's a special form, it has special handling by the compiler

Sources: [docs/tutorial.rst:42-80]()

### Literals

Hy supports literals for all Python's basic data types:

```
; Numbers
42       ; Integer
3.14     ; Float
2+3j     ; Complex

; Strings
"hello"  ; String
b"bytes" ; Bytes literal

; Collections
[1 2 3]        ; List
{"a" 1 "b" 2}  ; Dictionary
#{1 2 3}       ; Set
#(1 2 3)       ; Tuple
```

Sources: [docs/tutorial.rst:92-128](), [docs/syntax.rst:143-185]()

### Variables and Assignment

Variables are assigned using the `setv` special form:

```
(setv x 10)            ; Assign 10 to x
(setv y (+ x 5))       ; Assign x + 5 to y
(setv a 1 b 2 c 3)     ; Multiple assignments
```

Sources: [docs/tutorial.rst:133-143]()

## Common Operations

### Function Calls

Function calls follow the same pattern as other expressions, with the function name first, followed by arguments:

```
(print "Hello")                  ; Call print with one argument
(+ 1 2 3)                        ; Call + with three arguments
(str.upper "hello")              ; Call a method
(.upper "hello")                 ; Alternative method call syntax
```

Sources: [docs/tutorial.rst:132-149](), [docs/interop.rst:86-97]()

### Defining Functions

Define functions using `defn`:

```
(defn greet [name]
  (print "Hello," name))

(greet "World")  ; => Hello, World
```

Functions support optional arguments, rest arguments, and keyword arguments:

```
(defn test [a b [c None] [d "x"] #* e]
  [a b c d e])

(test 1 2)            ; => [1, 2, None, 'x', ()]
(test 1 2 3 4 5 6 7)  ; => [1, 2, 3, 4, (5, 6, 7)]
(test 1 2 :d "y")     ; => [1, 2, None, 'y', ()]
```

Sources: [docs/tutorial.rst:206-242]()

### Conditionals

The basic conditional form is `if`:

```
(if condition
  then-expression
  else-expression)
```

For more complex conditions, use `cond`:

```
(cond
  condition1 result1
  condition2 result2
  True default-result)
```

Sources: [docs/tutorial.rst:150-186]()

### Loops

Hy provides `while` and `for` loops:

```
; While loop
(setv x 3)
(while (> x 0)
  (print x)
  (setv x (- x 1)))

; For loop
(for [x [1 2 3]]
  (print x))
```

For list comprehensions and other sequence operations, use `lfor` and similar forms:

```
(print (lfor x [1 2 3] (* x 2)))  ; => [2, 4, 6]
```

Sources: [docs/tutorial.rst:187-202]()

## Python Interoperability

**Hy-Python Interoperation**

```mermaid
flowchart LR
    A["Hy Code"] --> B["hy.compiler.hy_compile"]
    B --> C["Python AST"]
    C --> D["Python Runtime"]
    
    E["Python Modules"] --> F["import in Hy\n(import module)"]
    F --> G["Python Objects\nAvailable in Hy"]
    
    H["Hy Modules"] --> I["Import in Python\n(import hy; import mymodule)"]
    I --> J["Hy Code\nAvailable in Python"]
```

Sources: [docs/interop.rst:1-126](), [hy/importer.py:1-187]()

### Importing Python Modules

Hy can directly import and use Python modules:

```
(import math)
(print (math.sqrt 2))  ; => 1.4142135623730951

; Alternative import syntax
(print (hy.I.math.sqrt 2))
```

Sources: [docs/tutorial.rst:276-288](), [docs/interop.rst:85-97]()

### Using Hy from Python

To use Hy modules from Python, first import Hy to set up the import hooks:

```python
import hy
import my_hy_module
```

You can also evaluate Hy code directly in Python:

```python
import hy
hy.eval(hy.read_many("(+ 1 2)"))  # Returns 3
```

Sources: [docs/interop.rst:98-126](), [tests/importer/test_importer.py:103-117]()

## Additional Tools

Hy provides additional command-line tools:

- **hy2py**: Converts Hy code to equivalent Python code
  ```
  hy2py script.hy        # Output to stdout
  hy2py -o output.py script.hy  # Output to file
  ```

- **hyc**: Compiles Hy files to Python bytecode
  ```
  hyc script.hy  # Compiles to .pyc file
  ```

Sources: [docs/cli.rst:48-66](), [hy/cmdline.py:327-498]()

These basic tools and syntax elements provide the foundation for using Hy effectively. As you become more familiar with Hy, you can explore more advanced features like macros, reader macros, and deeper Python integration.

---

# Page: Language Architecture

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

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/compiler.py](hy/compiler.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [hy/reader/__init__.py](hy/reader/__init__.py)
- [hy/reader/exceptions.py](hy/reader/exceptions.py)
- [hy/reader/hy_reader.py](hy/reader/hy_reader.py)
- [hy/reader/reader.py](hy/reader/reader.py)
- [tests/compilers/test_ast.py](tests/compilers/test_ast.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/test_bin.py](tests/test_bin.py)
- [tests/test_reader.py](tests/test_reader.py)

</details>



The Compilation Pipeline is the core process responsible for transforming Hy source code (a Lisp dialect) into executable Python bytecode. This document explains each stage of this transformation process, the key components involved, and how they interact to enable Hy code to run within the Python runtime environment.

For information about Hy's model system which represents code elements during compilation, see [Model System](#2.2).

## Overall Compilation Process

The diagram below shows the complete path from Hy source code to execution:

```mermaid
flowchart LR
    source["\"Hy Source Code\""] --> reader["\"HyReader (Parsing)\""]
    reader --> models["\"Hy Models\""]
    models --> macros["\"macroexpand()\""]
    macros --> expandedModels["\"Expanded Hy Models\""]
    expandedModels --> compiler["\"HyASTCompiler.compile()\""]
    compiler --> result["\"Result Object\""]
    result --> pythonAST["\"Python AST\""]
    pythonAST --> ast_compile["\"ast_compile()\""]
    ast_compile --> bytecode["\"Python Bytecode\""]
    bytecode --> execution["\"Python Runtime Execution\""]
```

Sources: [hy/compiler.py:736-772](), [hy/compiler.py:828-925]()

## Compilation Phases

### 1. Reading and Parsing Phase

In this phase, Hy source code is parsed into Hy model objects using the `HyReader` class.

```mermaid
flowchart TD
    source["\"Hy Source Text\""] --> read["\"read_many()\""]
    read --> reader["\"HyReader.parse()\""]
    reader --> try_parse["\"try_parse_one_form()\""]
    try_parse --> models["\"Hy Models (Symbol, Expression, etc.)\""]
```

The parsing process works as follows:
1. Source text is read character by character
2. `HyReader` identifies tokens based on Hy's syntax rules
3. Tokens are converted into appropriate Hy model objects (`Symbol`, `Expression`, `List`, etc.)
4. Models are annotated with position information for error reporting

For example, the Hy code `(+ 1 2)` is parsed into an `Expression` containing a `Symbol` (`+`) and two `Integer` objects (`1` and `2`).

Sources: [hy/reader/hy_reader.py:165-264](), [hy/reader/__init__.py:12-43]()

### 2. Macro Expansion Phase

After parsing, macros in the code are expanded using the `macroexpand` function.

```mermaid
flowchart TD
    unexpanded["\"Unexpanded Hy Model\""] --> macroexpand["\"macroexpand()\""]
    macroexpand --> check["\"Is first element a macro?\""]
    check -->|"Yes"| expand["\"Apply macro function\""]
    check -->|"No"| same["\"Return unchanged\""]
    expand --> recursive["\"Recursively expand result\""]
    recursive --> expanded["\"Expanded Hy Model\""]
    same --> expanded
```

Macro expansion occurs during the compilation process, specifically within the `compile_expression` method:

1. Each expression is checked to see if its first element is a macro
2. If it is a macro, the macro function is applied to transform the expression
3. The result is then recursively expanded if needed

Macro expansion is a crucial step that provides Hy's powerful metaprogramming capabilities.

Sources: [hy/compiler.py:564-572](), [hy/macros.py]()

### 3. Compilation to Python AST

The compilation phase converts Hy models into Python's Abstract Syntax Tree (AST) using the `HyASTCompiler` class.

```mermaid
flowchart TD
    model["\"Hy Model\""] --> compiler["\"HyASTCompiler.compile()\""]
    compiler --> dispatch["\"Dispatch based on model type\""]
    dispatch --> symbol["\"compile_symbol() for Symbol\""]
    dispatch --> expr["\"compile_expression() for Expression\""]
    dispatch --> list["\"compile_list() for List\""]
    dispatch --> other["\"Other model compilers...\""]
    symbol --> result["\"Result object\""]
    expr --> result
    list --> result
    other --> result
```

The compilation process:
1. The `compile` method dispatches based on the type of the Hy model
2. Specialized compilation methods handle different model types via the `_model_compilers` dictionary
3. Each compilation method returns a `Result` object containing Python AST nodes
4. Results from nested compilations are combined to build the complete AST

The `Result` class plays a key role by managing both statements and expressions in the compiled code.

Sources: [hy/compiler.py:326-406](), [hy/compiler.py:144-302](), [hy/compiler.py:479-496]()

### 4. AST to Bytecode Conversion

Once the Python AST is generated, it's compiled to Python bytecode using the `ast_compile` function.

```mermaid
flowchart TD
    pythonAST["\"Python AST\""] --> ast_compile["\"ast_compile()\""]
    ast_compile --> compile["\"Python's compile() function\""]
    compile --> bytecode["\"Python Bytecode\""]
```

The `ast_compile` function is a thin wrapper around Python's built-in `compile` function, configured with Hy-specific options:

```python
def ast_compile(a, filename, mode):
    return compile(a, filename, mode, hy_ast_compile_flags)
```

This leverages Python's existing compilation machinery to produce executable bytecode.

Sources: [hy/compiler.py:43-54]()

### 5. Execution Phase

Finally, the bytecode is executed by Python's runtime using the appropriate function:

```mermaid
flowchart TD
    bytecode["\"Python Bytecode\""] --> choose["\"Choose execution method\""]
    choose -->|"Module/Script"| exec["\"exec()\""]
    choose -->|"Expression"| eval["\"eval()\""]
    exec --> runtime["\"Python Runtime\""]
    eval --> runtime
    runtime --> result["\"Execution Result\""]
```

The execution phase is typically handled by functions like `hy_eval`, which orchestrates the entire compilation and execution process. For scripts and modules, the execution is performed using Python's `exec()`, while expressions are evaluated using `eval()`.

Sources: [hy/compiler.py:736-825]()

## Key Components

### HyReader

`HyReader` is responsible for reading Hy source code and converting it into Hy models.

```mermaid
classDiagram
    class HyReader {
        +reader_macros: dict
        +reader_table: dict
        +parse(stream, filename, skip_shebang)
        +parse_one_form()
        +try_parse_one_form()
        +parse_forms_until(closer)
    }
```

Key methods:
- `parse()`: Parses an entire stream of Hy code and yields models
- `parse_one_form()`: Parses a single Hy form (expression or value)
- `try_parse_one_form()`: Attempts to parse a form, returning None for comments
- `parse_forms_until(closer)`: Parses forms until a closing delimiter is encountered

The reader also handles reader macros, which are special syntax transformations applied during the reading phase.

Sources: [hy/reader/hy_reader.py:113-254](), [hy/reader/reader.py:46-232]()

### Result Class

The `Result` class is a smart representation of the result of compiling Hy code to AST.

```mermaid
classDiagram
    class Result {
        +stmts: list
        +expr: expression
        +temp_variables: list
        +is_expr()
        +force_expr
        +expr_as_stmt()
        +__add__(other)
    }
```

It reconciles Hy's expression-oriented nature with Python's distinction between statements and expressions by:
1. Maintaining a list of statements (`stmts`)
2. Storing an optional expression context (`expr`)
3. Tracking temporary variables

The `Result` class provides methods for combining results (`__add__`), ensuring the expression context isn't lost, and converting between statement and expression contexts.

Sources: [hy/compiler.py:144-302]()

### HyASTCompiler

`HyASTCompiler` is the core class that converts Hy models into Python AST.

```mermaid
classDiagram
    class HyASTCompiler {
        +module: ModuleType
        +filename: str
        +source: str
        +scope: Scope
        +compile(tree)
        +compile_atom(atom)
        +compile_expression(expr)
        +get_anon_var(base)
        +_compile_collect(exprs, with_kwargs, dict_display)
    }
```

Key methods:
- `compile(tree)`: Main entry point that handles compilation of any Hy model
- `compile_atom(atom)`: Compiles a single atom using type-based dispatch
- `compile_expression(expr)`: Compiles an expression, handling macros and function calls
- `_compile_collect(exprs, with_kwargs, dict_display)`: Helper for collecting compiled expressions

The compiler uses a dispatching mechanism to select the appropriate compilation method for each type of Hy model, registered using the `builds_model` decorator.

Sources: [hy/compiler.py:326-716]()

## High-Level Functions

The compilation pipeline is exposed through several high-level functions:

### hy_compile

`hy_compile` takes a Hy model tree and compiles it to Python AST:

```python
def hy_compile(tree, module, root=ast.Module, get_expr=False, 
               compiler=None, filename=None, source=None, 
               import_stdlib=True, extra_macros=None):
    # Compiles a Hy tree to Python AST
```

This function handles:
1. Creating or reusing a `HyASTCompiler` instance
2. Setting up the module context
3. Performing the compilation
4. Assembling the final AST

Sources: [hy/compiler.py:828-925]()

### hy_eval

`hy_eval` compiles and evaluates Hy code in a given context:

```python
def hy_eval(hytree, locals, module=None, compiler=None, 
            filename=None, source=None, import_stdlib=True, 
            globals=None, extra_macros=None):
    # Compiles and evaluates Hy code
```

This function:
1. Compiles the Hy tree to Python AST
2. Uses `eval()` and `exec()` to execute the compiled code
3. Returns the result of evaluation

Sources: [hy/compiler.py:736-772]()

## Command-Line Tools

The compilation pipeline is accessed through several command-line tools:

```mermaid
flowchart TD
    user["\"User\""] --> tools["\"Command-line Tools\""]
    tools --> hy["\"hy - Run Hy code\""]
    tools --> hyc["\"hyc - Compile to bytecode\""]
    tools --> hy2py["\"hy2py - Convert to Python\""]
    
    hy --> hy_main["\"hy_main()\""]
    hy_main --> cmdline_handler["\"cmdline_handler()\""]
    cmdline_handler --> run_command["\"run_command()\""]
    run_command --> hy_eval["\"hy_eval()\""]
    
    hyc --> hyc_main["\"hyc_main()\""]
    hyc_main --> py_compile["\"py_compile.compile()\""]
    
    hy2py --> hy2py_main["\"hy2py_main()\""]
    hy2py_main --> hy2py_worker["\"hy2py_worker()\""]
    hy2py_worker --> hy_compile["\"hy_compile()\""]
    hy2py_worker --> ast_unparse["\"ast.unparse()\""]
```

### hy command

The `hy` command is the main entry point for running Hy code:
- Runs Hy scripts from files
- Executes Hy code from command-line arguments
- Launches an interactive REPL

Sources: [hy/cmdline.py:318-324](), [hy/cmdline.py:67-315]()

### hyc command

The `hyc` command compiles Hy files to Python bytecode without executing them, producing `.pyc` files for faster imports.

Sources: [hy/cmdline.py:327-350]()

### hy2py command

The `hy2py` command converts Hy code to equivalent Python code, useful for interoperability with Python tools and for understanding what Hy code compiles to.

Sources: [hy/cmdline.py:353-498]()

## Integration with Python's Import System

Hy integrates with Python's import system to allow importing `.hy` files as Python modules:

```mermaid
flowchart TD
    import["\"Python import\""] --> findspec["\"Find module spec\""]
    findspec --> loader["\"HyLoader (SourceFileLoader)\""]
    loader --> source_to_code["\"source_to_code()\""]
    source_to_code --> reader["\"HyReader\""]
    reader --> hy_compile["\"hy_compile()\""]
    hy_compile --> bytecode["\"Python bytecode\""]
```

This integration is achieved by:
1. Registering `.hy` as a valid source extension
2. Patching `SourceFileLoader.source_to_code` to handle Hy source files
3. Creating a custom `HyLoader` class for loading Hy modules

This allows seamless importing of Hy modules in Python code and vice versa.

Sources: [hy/importer.py:1-187]()

## Error Handling

The compilation pipeline includes robust error handling:

```mermaid
flowchart TD
    error["\"Error during compilation\""] --> detect["\"Error detected\""]
    detect --> classify["\"Classify error type\""]
    classify -->|"Language errors"| language["\"HyLanguageError\""]
    classify -->|"Internal errors"| internal["\"HyInternalError\""]
    language --> filter["\"Filter traceback\""]
    filter --> report["\"User-friendly error report\""]
```

Error handling includes:
1. Different error types for language errors (user's fault) vs. internal errors (Hy's fault)
2. Position information for accurate error reporting
3. Traceback filtering to hide Hy's internal frames
4. User-friendly error messages with source context

This helps developers identify and fix issues in their Hy code more easily.

Sources: [hy/errors.py:1-301]()

## Comprehensive Compilation Example

To illustrate the entire pipeline, here's what happens when compiling a simple Hy expression `(+ 1 2)`:

1. **Reading**: Parsed into `Expression([Symbol("+"), Integer(1), Integer(2)])`
2. **Macro Expansion**: No macros, so unchanged
3. **Compilation**: Converted to `ast.BinOp(left=ast.Constant(value=1), op=ast.Add(), right=ast.Constant(value=2))`
4. **Bytecode**: Compiled to Python bytecode
5. **Execution**: Results in the value `3`

The compilation pipeline transforms Lisp-style expressions into equivalent Python operations, enabling the Hy language to run on the Python runtime.

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hy/models.py](hy/models.py)
- [hy/reader/__init__.py](hy/reader/__init__.py)
- [hy/reader/exceptions.py](hy/reader/exceptions.py)
- [hy/reader/hy_reader.py](hy/reader/hy_reader.py)
- [hy/reader/reader.py](hy/reader/reader.py)
- [tests/native_tests/mangling.hy](tests/native_tests/mangling.hy)
- [tests/native_tests/quote.hy](tests/native_tests/quote.hy)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_reader.py](tests/test_reader.py)

</details>



The Model System forms the foundation of Hy's language implementation by providing data structures that represent Hy code in memory. It serves as the bridge between the textual representation of code (processed by the [Reader System](#2.1)) and Python's abstract syntax tree (processed by the Compiler System). This page documents the model classes and utilities that enable Hy to represent and manipulate its code programmatically.

## Core Concepts

The Model System provides a set of Python classes that represent Hy code constructs. These models serve multiple purposes:

1. Provide an in-memory representation of parsed Hy code
2. Track source code positions for error reporting
3. Support programmatic code manipulation for macros
4. Enable conversion between Python objects and Hy forms

## Model Hierarchy

```mermaid
classDiagram
    class "Object" {
        +start_line
        +start_column
        +end_line
        +end_column
        +replace()
    }
    
    class "String" {
        +brackets
    }
    class "Bytes" {
    }
    class "Symbol" {
    }
    class "Keyword" {
        +name
        +__call__()
    }
    class "Integer" {
    }
    class "Float" {
    }
    class "Complex" {
    }
    class "Sequence" {
        +__add__()
        +__getitem__()
    }
    class "FComponent" {
        +conversion
    }
    class "FString" {
        +brackets
    }
    class "List" {
    }
    class "Dict" {
        +keys()
        +values()
        +items()
    }
    class "Expression" {
    }
    class "Set" {
    }
    class "Tuple" {
    }
    class "Lazy" {
        +__iter__()
        +__next__()
    }
    
    Object <|-- String
    Object <|-- Bytes
    Object <|-- Symbol
    Object <|-- Keyword
    Object <|-- Integer
    Object <|-- Float
    Object <|-- Complex
    Object <|-- Sequence
    Object <|-- Lazy
    
    Sequence <|-- List
    Sequence <|-- Dict
    Sequence <|-- Expression
    Sequence <|-- Set
    Sequence <|-- Tuple
    Sequence <|-- FComponent
    Sequence <|-- FString
```

Sources: [hy/models.py:27-102](), [hy/models.py:142-619]()

Every model class inherits from the abstract base class `Object`, which provides common functionality like position tracking and equality testing. The model hierarchy reflects the different types of syntactic constructs in Hy.

## The Object Base Class

The `Object` class serves as the foundation for all Hy models. It provides:

1. Position tracking properties (start_line, end_line, start_column, end_column)
2. Common methods like `replace()` for copying position data
3. Base equality and hash implementations

```python
class Object:
    "An abstract base class for Hy models, which represent forms."

    properties = ["_start_line", "_end_line", "_start_column", "_end_column"]
    
    # Position properties and methods...
```

Sources: [hy/models.py:27-102]()

## Model Types

### Atomic Types

These represent the basic building blocks of Hy code:

| Model Type | Python Base | Description | Example in Hy |
|------------|-------------|-------------|---------------|
| `Symbol` | `str` | Identifiers and names | `foo`, `+`, `defn` |
| `Keyword` | - | Keyword identifiers | `:foo`, `:bar` |
| `String` | `str` | String literals | `"hello"`, `#[brackets[content]]` |
| `Bytes` | `bytes` | Byte literals | `b"bytes"` |
| `Integer` | `int` | Integer literals | `42`, `0x2A` |
| `Float` | `float` | Floating-point literals | `3.14`, `1e10` |
| `Complex` | `complex` | Complex number literals | `1+2j` |

Sources: [hy/models.py:142-342]()

### Collection Types

These represent collections of other models:

| Model Type | Python Base | Description | Example in Hy |
|------------|-------------|-------------|---------------|
| `List` | `tuple` | List literals | `[1 2 3]` |
| `Dict` | `tuple` | Dictionary literals | `{:a 1 :b 2}` |
| `Expression` | `tuple` | Expressions/function calls | `(+ 1 2)` |
| `Set` | `tuple` | Set literals | `#{1 2 3}` |
| `Tuple` | `tuple` | Tuple literals | `#(1 2 3)` |

Sources: [hy/models.py:363-619]()

### Special Types

These handle specialized language features:

| Model Type | Description | Example in Hy |
|------------|-------------|---------------|
| `FString` | Formatted string | `f"value: {x}"` |
| `FComponent` | Component within an f-string | The `{x}` in `f"value: {x}"` |
| `Lazy` | Lazy sequence of models | Return value of `hy.read-many` |

Sources: [hy/models.py:423-638]()

## Model Conversion and Creation

Hy provides the `as_model` function to convert Python objects to Hy models:

```mermaid
flowchart LR
    subgraph "Python Objects"
        str["str"]
        int["int"]
        float["float"]
        complex["complex"]
        list["list"]
        dict["dict"]
        set["set"]
        tuple["tuple"]
        bool["bool"]
        none["None"]
    end
    
    subgraph "Hy Models"
        Symbol["Symbol"]
        Integer["Integer"]
        Float["Float"]
        Complex["Complex"]
        List["List"]
        Dict["Dict"]
        Set["Set"]
        Tuple["Tuple"]
        TrueSymbol["Symbol(\"True\")"]
        FalseSymbol["Symbol(\"False\")"]
        NoneSymbol["Symbol(\"None\")"]
    end
    
    str -->|"as_model()"|Symbol
    int -->|"as_model()"|Integer
    float -->|"as_model()"|Float
    complex -->|"as_model()"|Complex
    list -->|"as_model()"|List
    dict -->|"as_model()"|Dict
    set -->|"as_model()"|Set
    tuple -->|"as_model()"|Tuple
    bool -->|"true"|TrueSymbol
    bool -->|"false"|FalseSymbol
    none -->|"as_model()"|NoneSymbol
```

Sources: [hy/models.py:102-128](), [hy/models.py:169-208]()

The `as_model` function is used extensively throughout the Hy codebase to convert Python objects to their corresponding Hy model representations. This is especially important for macro expansion, where Python data structures need to be converted to Hy models before they can be inserted into the code.

```python
def as_model(x):
    """Convert ``x`` and any elements thereof into :ref:`models <models>`
    recursively. This function is called implicitly by Hy in many situations...
    """
    # Implementation...
```

The conversion process relies on a registry of wrapper functions that know how to convert specific Python types to Hy models.

Sources: [hy/models.py:106-127]()

## Position Tracking

Hy models track their position in the source code, which is crucial for providing meaningful error messages. Each model stores:

- `start_line`: Line where the model begins
- `start_column`: Column where the model begins
- `end_line`: Line where the model ends
- `end_column`: Column where the model ends

```mermaid
flowchart TD
    subgraph "Hy Source Code"
        direction LR
        source["(defn add [a b]\n  (+ a b))"]
    end
    
    subgraph "Model Tree with Positions"
        direction TB
        expr["Expression\nstart_line: 1, start_column: 1\nend_line: 2, end_column: 10"]
        defn["Symbol(\"defn\")\nstart_line: 1, start_column: 2\nend_line: 1, end_column: 5"]
        add["Symbol(\"add\")\nstart_line: 1, start_column: 7\nend_line: 1, end_column: 9"]
        params["List\nstart_line: 1, start_column: 11\nend_line: 1, end_column: 15"]
        body["Expression\nstart_line: 2, start_column: 3\nend_line: 2, end_column: 9"]
        
        expr --> defn
        expr --> add
        expr --> params
        expr --> body
        
        a["Symbol(\"a\")\nstart_line: 1, start_column: 12\nend_line: 1, end_column: 12"]
        b["Symbol(\"b\")\nstart_line: 1, start_column: 14\nend_line: 1, end_column: 14"]
        params --> a
        params --> b
        
        plus["Symbol(\"+\")\nstart_line: 2, start_column: 4\nend_line: 2, end_column: 4"]
        aref["Symbol(\"a\")\nstart_line: 2, start_column: 6\nend_line: 2, end_column: 6"]
        bref["Symbol(\"b\")\nstart_line: 2, start_column: 8\nend_line: 2, end_column: 8"]
        body --> plus
        body --> aref
        body --> bref
    end
    
    source --> expr
```

Sources: [hy/models.py:31-83](), [hy/reader/hy_reader.py:165-174]()

Position information is filled in by the reader during parsing. The `HyReader.fill_pos` method sets the position data for models based on the current cursor position in the source code:

```python
def fill_pos(self, model, start):
    """Set position information for `model`. `start` should be a (line
    number, column number) tuple for the start position, whereas the end
    position is set to the current cursor position."""
    
    model.start_line, model.start_column = start
    model.end_line, model.end_column = self.pos
    return model.replace(model)
```

Sources: [hy/reader/hy_reader.py:165-174]()

## Integration with Reader and Compiler

```mermaid
sequenceDiagram
    participant Source as "Hy Source Code"
    participant Reader as "HyReader"
    participant Models as "Model System"
    participant Macros as "Macro System"
    participant Compiler as "HyASTCompiler"
    participant Python as "Python Runtime"
    
    Source->>Reader: Parse
    Reader->>Models: Create models
    Note over Models: Symbol, Expression, List, etc.
    Models->>Macros: Process macros
    Macros->>Models: Expanded code as models
    Models->>Compiler: Compile to Python AST
    Compiler->>Python: Execute compiled code
```

Sources: [hy/reader/hy_reader.py:177-264](), [hy/reader/__init__.py:12-58]()

The Model System plays a central role in Hy's compilation pipeline:

1. The `HyReader` parses Hy source code and creates model objects
2. These models can be manipulated by macros
3. The `HyASTCompiler` converts the models to Python AST
4. Python's built-in mechanisms convert the AST to bytecode and execute it

## Model Equality and Identity

Models implement equality operations that compare both the type and value of the model:

```python
def __eq__(self, other):
    return type(self) is type(other) and super().__eq__(other)
```

This means that two models are equal if they have the same type and the same content, but they're not necessarily the same object.

Sources: [hy/models.py:90-96]()

## Special Features

### Keywords as Callable Objects

`Keyword` objects are callable and can be used as dictionary accessors:

```python
# Hy code
(:foo {:foo "bar"})  # Returns "bar"

# Equivalent Python
Keyword("foo")({"foo": "bar"})  # Also returns "bar"
```

Sources: [hy/models.py:268-285]()

### Symbol and Keyword Mangling

Symbol names in Hy can contain characters that aren't valid in Python identifiers (like `-`). The Hy reader and compiler handle this by "mangling" symbol names when they're converted to Python:

```python
# Hy symbol 'foo-bar' becomes Python identifier 'foo_bar'
```

This mangling is handled by the `mangle` and `unmangle` functions, which are separate from the Model System but closely related.

Sources: [tests/native_tests/mangling.hy:1-252]()

### Lazy Model Sequences

The `Lazy` class represents a sequence of models that are read lazily - each model is only parsed when needed. This is important for handling reader macros correctly, as they can affect how subsequent code is parsed.

```python
class Lazy(Object):
    """The output of :hy:func:`hy.read-many`. It represents a sequence of forms, and can be
    treated as an iterator..."""
    
    # Implementation...
```

Sources: [hy/models.py:622-637](), [hy/reader/__init__.py:12-58]()

## Summary

The Model System is a critical component of Hy's architecture that:

1. Provides a structured representation of Hy code
2. Enables code manipulation for macros and other metaprogramming features
3. Tracks source positions for error reporting
4. Bridges the gap between Hy's syntax and Python's execution model

Understanding the Model System is essential for anyone working with Hy macros or developing Hy itself, as it represents the fundamental data structures that make Hy's Lisp-like syntax possible in Python.

---

# Page: Symbol Mangling

# Symbol Mangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hy/core/hy_repr.hy](hy/core/hy_repr.hy)
- [hy/models.py](hy/models.py)
- [tests/native_tests/hy_repr.hy](tests/native_tests/hy_repr.hy)
- [tests/native_tests/mangling.hy](tests/native_tests/mangling.hy)
- [tests/native_tests/quote.hy](tests/native_tests/quote.hy)
- [tests/resources/hy_repr_str_tests.txt](tests/resources/hy_repr_str_tests.txt)
- [tests/test_models.py](tests/test_models.py)

</details>



Symbol mangling is a core process in Hy that transforms Hy symbols into valid Python identifiers. This system enables Hy to support a Lisp-like syntax with hyphens and special characters while ensuring compatibility with Python's more restrictive identifier rules.

## Purpose and Overview

Hy symbols can contain characters that aren't legal in Python identifiers, such as hyphens, question marks, Unicode symbols, and more. Symbol mangling provides a systematic way to convert these symbols into valid Python identifiers during compilation, preserving their meaning while ensuring Python compatibility.

The mangling system serves these key functions:
- Converts hyphens to underscores (allowing Lisp-like naming conventions)
- Handles special characters and Unicode symbols by encoding them in a readable format
- Preserves Python keywords and special naming patterns
- Provides round-trip conversion between Hy symbols and Python identifiers

```mermaid
flowchart TD
    subgraph "Symbol Mangling System"
        HySymbol["Hy Symbol"] --> ManglingProcess["Mangling Process"]
        ManglingProcess --> PythonIdentifier["Python Identifier"]
        PythonIdentifier --> UnmanglingProcess["Unmangling Process"]
        UnmanglingProcess --> HySymbol
    end
```

Sources: `tests/native_tests/mangling.hy`

## Mangling Rules

The mangling process follows several key rules:

### Basic Rules

1. **Simple Identifiers**: Valid Python identifiers remain unchanged
2. **Hyphens to Underscores**: Hyphens are converted to underscores
   - Example: `foo-bar` → `foo_bar`
3. **Special Prefix**: Non-Python-legal characters use the `hyx_` prefix
4. **Character Encoding**: Special characters encoded using `X...X` delimiters
   - Example: `$` → `hyx_Xdollar_signX`

```mermaid
flowchart LR
    HySymbol["Hy Symbol"] --> IsValidPython{"Is valid Python\nidentifier?"}
    IsValidPython -->|"Yes"| UsePlainSymbol["Use as-is"]
    IsValidPython -->|"No"| ApplyRules["Apply mangling rules"]
    ApplyRules --> HasHyphen{"Contains\nhyphen?"}
    HasHyphen -->|"Yes"| ReplaceHyphen["Replace - with _"]
    HasHyphen -->|"No"| CheckSpecial{"Has special\ncharacters?"}
    ReplaceHyphen --> CheckSpecial
    CheckSpecial -->|"Yes"| UseHyxPrefix["Use hyx_ prefix with\ncharacter name in X...X"]
    CheckSpecial -->|"No"| FinalIdentifier["Final Python identifier"]
    UseHyxPrefix --> FinalIdentifier
```

Sources: `tests/native_tests/mangling.hy:14-30`

### Examples

Here are examples of how various Hy symbols are mangled:

| Hy Symbol | Mangled Python Identifier | Description |
|-----------|---------------------------|-------------|
| `foo-bar` | `foo_bar` | Simple hyphen replacement |
| `-` | `hyx_XhyphenHminusX` | Standalone hyphen |
| `-a` | `hyx_XhyphenHminusXa` | Leading hyphen |
| `foo?` | `hyx_fooXquestion_markX` | Question mark encoded |
| `$` | `hyx_Xdollar_signX` | Dollar sign encoded |
| `♥` | `hyx_Xblack_heart_suitX` | Unicode character encoded |
| `😂` | `hyx_Xface_with_tears_of_joyX` | Emoji encoded |
| `__init__` | `__init__` | Dunder name preserved |

Sources: `tests/native_tests/mangling.hy:14-37, 49-53, 56-60, 63-76, 74-76, 20-22`

## Special Cases

### Hyphen and Underscore Patterns

Complex combinations of hyphens and underscores follow specific rules:

| Hy Symbol | Mangled Python Identifier |
|-----------|---------------------------|
| `--__` | `hyx_XhyphenHminusX___` |
| `__--` | `__hyx_XhyphenHminusX_` |
| `__--__` | `__hyx_XhyphenHminusX___` |

Sources: `tests/native_tests/mangling.hy:27-30`

### Dunder Names

Double-underscore names (dunder names) are preserved or follow special rules:

| Hy Symbol | Mangled Python Identifier |
|-----------|---------------------------|
| `__init__` | `__init__` |
| `--init--` | `hyx_XhyphenHminusX_init__` |
| `__dunder-name__` | `__dunder_name__` |

Sources: `tests/native_tests/mangling.hy:20-22`

### Unicode Characters

Unicode characters are mangled using their character names:

| Hy Symbol | Mangled Python Identifier |
|-----------|---------------------------|
| `♥` | `hyx_Xblack_heart_suitX` |
| `⚘ab` | `hyx_XflowerXab` |
| `⚘-⚘` | `hyx_XflowerX_XflowerX` |
| `😂` | `hyx_Xface_with_tears_of_joyX` |

For characters without standard names, the Unicode code point is used:
| Hy Symbol | Mangled Python Identifier |
|-----------|---------------------------|
| `[private use character]` | `hyx_XUe000X` |

Sources: `tests/native_tests/mangling.hy:63-82`

### Python Keywords

Python keywords are preserved as-is during mangling:

```python
(setv if 3)
(assert (= if 3))
(assert (= (hy.mangle "if") "if"))
```

This allows Hy to use Python keywords as variable names while still being able to use them as special forms.

Sources: `tests/native_tests/mangling.hy:128-141`

### Non-graphic Characters

Control characters and other non-graphic characters have special encoding:

| Hy Symbol | Mangled Python Identifier |
|-----------|---------------------------|
| Space | `hyx_XspaceX` |
| `\t` (tab) | `hyx_XU9X` |
| `\n` (newline) | `hyx_XUaX` |
| `\r` (carriage return) | `hyx_XUdX` |
| DEL (127) | `hyx_XU7fX` |

Sources: `tests/native_tests/mangling.hy:183-202`

## PEP 3131 Compatibility

Hy's mangling system includes support for PEP 3131, which allows non-ASCII characters in Python identifiers:

1. **Unicode Normalization**: Characters that normalize to ASCII letters under NFKC are treated as their normalized form
   - Example: `𝔥𝔢𝔩𝔩𝔬` (Mathematical Fraktur) normalizes to `hello`
   - Example: `oﬃce` normalizes to `office`

2. **Underscore Equivalents**: Characters that normalize to ASCII underscore are treated as underscores
   - Example: `_﹏a` mangles to `__a`

3. **Other Characters**: Characters that would normalize to other ASCII characters don't receive special treatment
   - Example: `foo﹖` (small question mark) mangles to `hyx_fooXsmall_question_markX`

Sources: `tests/native_tests/mangling.hy:220-251`

## Mangling in the Compilation Pipeline

Symbol mangling occurs during the compilation phase of Hy code processing, not at symbol creation time. This is a crucial distinction as it affects how symbols behave in quoted expressions, macros, and other contexts.

```mermaid
flowchart LR
    HyCode["Hy Source Code"] --> HyReader["HyReader"]
    HyReader --> ModelSystem["Model System"]
    ModelSystem --> Compiler["Compiler"]
    
    subgraph "Symbol Processing"
        direction TB
        ModelSymbol["hy.models.Symbol"] --> SymbolMangling["Symbol Mangling\n(hy.mangle)"]
        SymbolMangling --> PythonIdentifier["Python Identifier"]
    end
    
    ModelSystem --> ModelSymbol
    Compiler --> SymbolMangling
    PythonIdentifier --> PythonAST["Python AST"]
    PythonAST --> PythonBytecode["Python Bytecode"]
```

Sources: Overview diagram from provided system architecture

### When Mangling Occurs

Mangling happens specifically during compilation, which means:

1. Symbols in quoted expressions remain unmangled until evaluation
2. Macros can manipulate symbols before they're mangled
3. The same symbol can be accessed using both its original form and its mangled form

```python
; Symbols are distinct in quoted form
(assert (!= 'foo-bar 'foo_bar))

; But after evaluation, they refer to the same variable
(setv out (hy.eval `(do
                   (setv ~'foo-bar 10)
                   [foo-bar foo_bar])))
(assert (= out [10 10]))
```

Sources: `tests/native_tests/mangling.hy:165-174`

## Mangling and Unmangling Functions

Hy provides two key functions for working with symbol mangling:

1. `hy.mangle(symbol)`: Converts a Hy symbol string to its mangled Python identifier
2. `hy.unmangle(identifier)`: Converts a mangled Python identifier back to its original Hy symbol

These functions enable programmatic symbol conversion in both directions, making it possible to:
- Generate Python code that refers to Hy symbols
- Access symbols across the Hy-Python boundary
- Implement metaprogramming features that need to understand symbol conventions

Examples:
```python
(assert (= (hy.mangle "⚘-⚘") "hyx_XflowerX_XflowerX"))
(assert (= (hy.unmangle "hyx_XflowerX_XflowerX") "⚘-⚘"))
```

Sources: `tests/native_tests/mangling.hy:177-180`

## Integration with Hy's Model System

Symbol mangling integrates with Hy's model system, particularly through the `Symbol` class in `models.py`. This class represents Hy symbols and provides the foundation for their manipulation and compilation.

```mermaid
flowchart TB
    HyReader["HyReader<br>Parses Hy code"] --> Models["Model System"]
    Models --> Compiler["Compiler<br>Converts to Python AST"]
    Compiler --> PythonExecution["Python Execution"]
    
    subgraph "Models"
        direction LR
        Object["hy.models.Object<br>Base class"] --> Symbol["hy.models.Symbol<br>Represents Hy symbols"]
        Object --> Expression["hy.models.Expression"]
        Object --> List["hy.models.List"]
        Object --> Other["Other model types"]
    end
    
    subgraph "Symbol Processing"
        direction LR
        HySymbol["Hy Symbol<br>(foo-bar)"] --> Mangling["Symbol Mangling<br>(hy.mangle)"]
        Mangling --> PythonIdentifier["Python Identifier<br>(foo_bar)"]
    end
    
    Models ---> Symbol
    Symbol --> Mangling
```

Sources: `hy/models.py:183-204`, Overview diagram

The `Symbol` class in `models.py` has built-in validation to ensure that symbols are syntactically legal. It also interacts with the `hy.reader.hy_reader.as_identifier` function to properly handle symbol representation.

## Conclusion

Hy's symbol mangling system provides a robust mechanism for converting between Hy's flexible naming conventions and Python's more restrictive identifier rules. By understanding how mangling works, Hy developers can:

1. Write more idiomatic Lisp-style code with hyphens and special characters
2. Successfully interoperate with Python libraries
3. Create macros that manipulate symbols correctly
4. Debug issues that arise from identifier translation

The system's well-defined rules and comprehensive handling of edge cases ensure that Hy symbols can be reliably translated to and from Python identifiers, maintaining the expressiveness of Lisp while leveraging the full power of the Python ecosystem.

---

# Page: Core Language Features

# Core Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.rst](docs/cli.rst)
- [docs/interop.rst](docs/interop.rst)
- [docs/repl.rst](docs/repl.rst)
- [docs/semantics.rst](docs/semantics.rst)
- [docs/syntax.rst](docs/syntax.rst)
- [docs/tutorial.rst](docs/tutorial.rst)
- [docs/whyhy.rst](docs/whyhy.rst)
- [hy/pyops.hy](hy/pyops.hy)
- [hy/scoping.py](hy/scoping.py)
- [tests/native_tests/comprehensions.hy](tests/native_tests/comprehensions.hy)
- [tests/native_tests/decorators.hy](tests/native_tests/decorators.hy)
- [tests/native_tests/functions.hy](tests/native_tests/functions.hy)
- [tests/native_tests/keywords.hy](tests/native_tests/keywords.hy)
- [tests/native_tests/let.hy](tests/native_tests/let.hy)
- [tests/native_tests/nonlocal.hy](tests/native_tests/nonlocal.hy)
- [tests/native_tests/with.hy](tests/native_tests/with.hy)

</details>



This page provides an overview of Hy's fundamental language features and syntax. It covers the core constructs of the language including syntax elements, variables, control structures, functions, classes, and operators. For specialized language features like macros and metaprogramming, see [Macro System](#4).

## Syntax Fundamentals

Hy uses a Lisp-style syntax based on S-expressions where code is written as nested lists with parentheses. Unlike Python's indentation-based syntax, Hy uses parentheses to denote scope and structure.

```mermaid
graph TD
    subgraph "Hy Code Structure"
        Form["Form (Basic Unit)"]
        Form --> Expression["Expression (Parenthesized Form)<br>(f x y)"]
        Form --> Symbol["Symbol (Identifier)<br>x, counter, +"]
        Form --> Literal["Literal Value<br>42, \"text\", True"]
        Form --> Sequence["Sequence<br>[list], #{set}, {dict}"]
        
        Expression --> Head["Head (First Element)<br>Function or Macro"]
        Expression --> Args["Arguments (Remaining Elements)"]
    end
```

The basic unit of Hy syntax is the **form**. Forms include expressions (forms in parentheses), symbols (identifiers), literals (direct values), and sequences (lists, sets, dicts).

Sources: [docs/syntax.rst:9-41](docs/syntax.rst:9-41), [docs/tutorial.rst:68-81](docs/tutorial.rst:68-81)

### Literal Data Types

Hy provides literal syntax for all Python data types:

| Hy Syntax | Python Equivalent | Type |
|-----------|------------------|------|
| `1` | `1` | `int` |
| `1.2` | `1.2` | `float` |
| `4j` | `4j` | `complex` |
| `True` | `True` | `bool` |
| `None` | `None` | `NoneType` |
| `"hy"` | `'hy'` | `str` |
| `b"hy"` | `b'hy'` | `bytes` |
| `#(1 2 3)` | `(1, 2, 3)` | `tuple` |
| `[1 2 3]` | `[1, 2, 3]` | `list` |
| `#{1 2 3}` | `{1, 2, 3}` | `set` |
| `{1 2 3 4}` | `{1: 2, 3: 4}` | `dict` |

Sources: [docs/tutorial.rst:92-113](docs/tutorial.rst:92-113), [docs/syntax.rst:145-172](docs/syntax.rst:145-172)

### Code Execution Pipeline

The following diagram illustrates how Hy code is processed from source to execution:

```mermaid
flowchart LR
    HySource["Hy Source Code<br>(S-expressions)"] --> HyReader["HyReader<br>(Tokenize & Parse)"]
    HyReader --> Models["Hy Models<br>(Symbol, Expression, etc.)"]
    Models --> MacroSystem["Macro System<br>(Code Transformation)"]
    MacroSystem --> HyASTCompiler["HyASTCompiler<br>(Compilation)"]
    HyASTCompiler --> PythonAST["Python AST"]
    PythonAST --> PythonBytecode["Python Bytecode"]
    PythonBytecode --> Execution["Python Runtime"]
```

This pipeline shows how Hy transforms Lisp-like code into executable Python bytecode, enabling Lisp syntax with full Python compatibility.

Sources: [docs/tutorial.rst:58-66](docs/tutorial.rst:58-66)

## Variables and Bindings

### Assignment with `setv`

The primary way to assign values to variables is using `setv`:

```hy
(setv x 10)           ; Single assignment
(setv y "hello" 
      z [1 2 3])      ; Multiple assignments
```

Unlike Python's `=`, `setv` can assign multiple variables at once, and it returns `None`.

Sources: [docs/tutorial.rst:133-143](docs/tutorial.rst:133-143)

### Scoping Rules

Hy provides several scoping mechanisms that build on Python's scoping rules:

```mermaid
flowchart TD
    subgraph "Hy Scoping System"
        GlobalScope["ScopeGlobal<br>(Module Level)"]
        FunctionScope["ScopeFn<br>(Function/Class)"]
        LetScope["ScopeLet<br>(Lexical Binding)"]
        GeneratorScope["ScopeGen<br>(Comprehensions)"]
        
        GlobalScope --> FunctionScope
        FunctionScope --> LetScope
        FunctionScope --> GeneratorScope
        LetScope --> NestedLetScope["Nested Let Scope"]
    end
```

Variables in Hy follow Python's scoping rules with additional features like lexical scoping through `let`.

Sources: [hy/scoping.py:12-84](hy/scoping.py:12-84)

### Let Bindings

The `let` macro creates a lexically-scoped block with local variables:

```hy
(let [x 10 
      y 20]
  (print (+ x y)))  ; x and y only exist within this block
```

Let bindings are evaluated in sequence, so later bindings can refer to earlier ones:

```hy
(let [x 1
      y (+ x 1)]  ; y can use the value of x
  (print y))      ; Prints 2
```

Sources: [tests/native_tests/let.hy:4-24](tests/native_tests/let.hy:4-24), [tests/native_tests/let.hy:42-54](tests/native_tests/let.hy:42-54)

### Nonlocal and Global Variables

Like Python, Hy supports `nonlocal` and `global` declarations for accessing variables in outer scopes:

```hy
(defn outer []
  (setv x 10)
  (defn inner []
    (nonlocal x)    ; Access the outer scope's x
    (setv x 20))    ; Modify the outer x
  (inner)
  x)                ; Returns 20
```

Sources: [tests/native_tests/nonlocal.hy:4-33](tests/native_tests/nonlocal.hy:4-33), [hy/scoping.py:134-197](hy/scoping.py:134-197)

## Control Structures

### Conditionals

Hy provides several forms for conditional execution:

```hy
;; Basic if expression
(if condition
  then-form
  else-form)

;; Multi-branch conditional
(cond
  (> x 10) "x is greater than 10"
  (< x 0) "x is negative"
  True "x is between 0 and 10")

;; When (if without else)
(when condition
  form1
  form2
  ...)
```

Sources: [docs/tutorial.rst:150-185](docs/tutorial.rst:150-185)

### Loops

For iteration, Hy provides `while` and `for` loops:

```hy
;; While loop
(while condition
  form1
  form2
  ...)

;; For loop
(for [item collection]
  form1
  form2
  ...)

;; For with multiple iterators
(for [x [1 2 3]
      y "abc"]
  (print x y))
```

Both `for` and `while` can have an `else` clause that executes when the loop completes normally (not via `break`).

Sources: [docs/tutorial.rst:187-196](docs/tutorial.rst:187-196), [tests/native_tests/comprehensions.hy:373-389](tests/native_tests/comprehensions.hy:373-389)

### Comprehensions

Hy offers several comprehension forms for functional-style iteration:

| Form | Description | Python Equivalent |
|------|-------------|-------------------|
| `(lfor x coll expr)` | List comprehension | `[expr for x in coll]` |
| `(sfor x coll expr)` | Set comprehension | `{expr for x in coll}` |
| `(dfor x coll k v)` | Dict comprehension | `{k: v for x in coll}` |
| `(gfor x coll expr)` | Generator expression | `(expr for x in coll)` |

Comprehensions support filtering with `:if` and inline variable assignment with `:setv`:

```hy
(lfor x (range 10)
      :if (odd? x)
      :setv y (* x 2)
      [x y])
```

Sources: [tests/native_tests/comprehensions.hy:7-119](tests/native_tests/comprehensions.hy:7-119), [docs/tutorial.rst:197-202](docs/tutorial.rst:197-202)

## Functions and Classes

### Function Definition

Functions are defined using `defn` for named functions and `fn` for anonymous functions:

```hy
;; Named function
(defn add [a b]
  (+ a b))

;; Anonymous function
(setv subtract (fn [a b]
                 (- a b)))
```

Functions support various parameter types:

```hy
(defn complex-func [a b            ; Required positional
                   [c None]        ; Optional with default
                   [d 42]          ; Optional with default
                   #* args         ; Remainder as tuple
                   #** kwargs]     ; Keywords as dict
  [a b c d args kwargs])
```

Sources: [docs/tutorial.rst:207-215](docs/tutorial.rst:207-215), [tests/native_tests/functions.hy:9-74](tests/native_tests/functions.hy:9-74)

### Function Decorators

Functions can be decorated similar to Python:

```hy
(defn [decorator1 decorator2] function-name [args]
  body)
```

This is equivalent to `@decorator1 @decorator2` in Python.

Sources: [tests/native_tests/decorators.hy:5-62](tests/native_tests/decorators.hy:5-62)

### Return and Yield

Functions can return values explicitly with `return` or implicitly (the last form's value):

```hy
(defn explicit [x]
  (when (> x 10)
    (return "big"))  ; Early return
  "small")           ; Default return
```

Generator functions use `yield`:

```hy
(defn count-to [n]
  (for [i (range 1 (+ n 1))]
    (yield i)))
```

Sources: [tests/native_tests/functions.hy:213-270](tests/native_tests/functions.hy:213-270), [tests/native_tests/functions.hy:273-341](tests/native_tests/functions.hy:273-341)

### Classes

Classes are defined with `defclass`:

```hy
(defclass MyClass [ParentClass]
  (defn __init__ [self arg1 arg2]
    (setv self.attr1 arg1
          self.attr2 arg2))
  
  (defn method [self x]
    (+ self.attr1 self.attr2 x)))
```

Method and attribute access uses dot notation or the `.` macro:

```hy
(setv obj (MyClass 1 2))
(print obj.attr1)         ; 1
(print (.method obj 3))   ; 6
```

Sources: [docs/tutorial.rst:253-267](docs/tutorial.rst:253-267)

## Operators and Special Forms

### Python Operators

Hy includes all Python's operators, but with prefix notation:

| Hy | Python | Description |
|----|--------|-------------|
| `(+ a b c)` | `a + b + c` | Addition |
| `(- a b)` | `a - b` | Subtraction |
| `(* a b c)` | `a * b * c` | Multiplication |
| `(/ a b)` | `a / b` | Division |
| `(// a b)` | `a // b` | Floor division |
| `(% a b)` | `a % b` | Modulo |
| `(** a b)` | `a ** b` | Exponentiation |
| `(= a b c)` | `a == b == c` | Equality |
| `(!= a b)` | `a != b` | Inequality |
| `(< a b c)` | `a < b < c` | Less than |
| `(> a b c)` | `a > b > c` | Greater than |
| `(<= a b c)` | `a <= b <= c` | Less than or equal |
| `(>= a b c)` | `a >= b >= c` | Greater than or equal |
| `(and a b c)` | `a and b and c` | Logical AND |
| `(or a b c)` | `a or b or c` | Logical OR |
| `(not a)` | `not a` | Logical NOT |

Most operators support more than two arguments, going beyond Python's binary operations.

Sources: [hy/pyops.hy:1-38](hy/pyops.hy:1-38), [hy/pyops.hy:72-232](hy/pyops.hy:72-232)

### Collection Access

Hy provides `get` and `cut` for accessing elements in collections:

```hy
(setv my-list [10 20 30 40 50])
(get my-list 2)               ; 30
(cut my-list 1 4)             ; [20 30 40]
(cut my-list 1 None 2)        ; [20 40]
```

Sources: [hy/pyops.hy:233-288](hy/pyops.hy:233-288)

### Context Managers

The `with` form provides context management:

```hy
(with [f (open "file.txt" "r")]
  (print (.read f)))
```

Multiple context managers can be specified:

```hy
(with [f1 (open "file1.txt" "r")
       f2 (open "file2.txt" "w")]
  (setv content (.read f1))
  (.write f2 content))
```

Unlike Python, `with` returns the value of its last form, allowing it to be used in expressions:

```hy
(print (with [f (open "file.txt")]
         (.read f)))
```

Sources: [tests/native_tests/with.hy:7-123](tests/native_tests/with.hy:7-123), [docs/whyhy.rst:75-87](docs/whyhy.rst:75-87)

### Keywords

Keywords are symbols prefixed with a colon, like `:keyword`. They're primarily used for keyword arguments in function calls:

```hy
(defn greet [#** kwargs]
  kwargs)

(greet :name "Alice" :age 30)  ; Returns {"name" "Alice", "age" 30}
```

Keywords can also be used as functions to access dictionary items:

```hy
(setv person {:name "Bob" :age 25})
(:name person)  ; Returns "Bob"
(:age person)   ; Returns 25
```

Sources: [tests/native_tests/keywords.hy:10-85](tests/native_tests/keywords.hy:10-85), [docs/syntax.rst:283-319](docs/syntax.rst:283-319)

## Python Interoperability

One of Hy's strongest features is its seamless integration with Python.

### Importing Python Modules

You can import and use Python modules directly:

```hy
(import math)
(print (math.sqrt 16))  ; 4.0
```

The one-shot import syntax provides a shorthand:

```hy
(print (hy.I.math.sqrt 16))  ; 4.0
```

Sources: [docs/interop.rst:85-97](docs/interop.rst:85-97), [docs/tutorial.rst:277-285](docs/tutorial.rst:277-285)

### Using Hy from Python

Python can import Hy modules as well, as long as `hy` is imported first:

```python
import hy
import my_hy_module

result = my_hy_module.my_function(10)
```

Sources: [docs/interop.rst:98-126](docs/interop.rst:98-126)

## Semantics Notes

### Evaluation Order

Unlike Python, Hy doesn't guarantee a specific evaluation order for function arguments. For example, in `(f (g) (h))`, `(h)` might be evaluated before `(g)`.

Sources: [docs/semantics.rst:42-53](docs/semantics.rst:42-53)

### Implicit Names

Every Hy module implicitly imports the `hy` module, which provides necessary functions and macros for Hy's operation.

Sources: [docs/semantics.rst:12-37](docs/semantics.rst:12-37)

### REPL Environment

The Hy REPL provides special variables like `*1`, `*2`, and `*3` for accessing previous results, similar to Python's `_`.

Sources: [docs/repl.rst:40-46](docs/repl.rst:40-46)

---

# Page: Syntax and Operators

# Syntax and Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.rst](docs/cli.rst)
- [docs/interop.rst](docs/interop.rst)
- [docs/repl.rst](docs/repl.rst)
- [docs/semantics.rst](docs/semantics.rst)
- [docs/syntax.rst](docs/syntax.rst)
- [docs/whyhy.rst](docs/whyhy.rst)
- [hy/pyops.hy](hy/pyops.hy)
- [tests/native_tests/defclass.hy](tests/native_tests/defclass.hy)
- [tests/native_tests/keywords.hy](tests/native_tests/keywords.hy)
- [tests/native_tests/operators.hy](tests/native_tests/operators.hy)

</details>



This page documents Hy's syntax structure, operators, and expression evaluation semantics. Hy uses a Lisp-like syntax while compiling to Python's abstract syntax tree (AST). Understanding how Hy's syntax maps to Python concepts is essential for effective use of the language.

For information about defining and using functions and classes, see [Functions and Classes](#3.2). For details on variable scoping rules, see [Scoping and Binding](#3.3).

## Introduction to Syntax

Hy's syntax is based on S-expressions, like other Lisp family languages. Unlike Python's indentation-based syntax, Hy uses parentheses and other delimiters to structure code. The basic unit of syntax at the textual level is called a "form", and forms are represented internally by objects called "models".

### Code Processing Pipeline

```mermaid
flowchart LR
    HySource["Hy Source Code"] --> Reader["HyReader"]
    Reader --> Models["Hy Models"]
    Models --> MacroSystem["Macro System"]
    MacroSystem --> Compiler["HyASTCompiler"]
    Compiler --> PyAST["Python AST"]
    PyAST --> PyBytecode["Python Bytecode"]
    PyBytecode --> Execution["Python Runtime"]
```

Sources: [docs/syntax.rst:7-11](docs/syntax.rst:7-11), [docs/whyhy.rst:96-101](docs/whyhy.rst:96-101)

## Models

Models are the internal representation of Hy's syntax. All models inherit from `Object` and store source position information for error reporting. Models are somewhat similar to the values they represent but can have different properties.

```mermaid
graph TD
    Object["hy.models.Object"] --> Sequence["hy.models.Sequence"]
    Object --> Scalar["Scalar Types"]
    Scalar --> Symbol["hy.models.Symbol"]
    Scalar --> Keyword["hy.models.Keyword"]
    Scalar --> String["hy.models.String"]
    Scalar --> Numeric["Numeric Types"]
    Numeric --> Integer["hy.models.Integer"]
    Numeric --> Float["hy.models.Float"]
    Numeric --> Complex["hy.models.Complex"]
    Sequence --> Expression["hy.models.Expression"]
    Sequence --> Collection["Collection Types"]
    Collection --> List["hy.models.List"]
    Collection --> Tuple["hy.models.Tuple"]
    Collection --> Set["hy.models.Set"]
    Collection --> Dict["hy.models.Dict"]
```

A model doesn't count as equal to the value it represents. For example, `(= (hy.models.String "foo") "foo")` returns `False`. You can promote a value to its corresponding model with `hy.as-model`, or demote a model with Python constructors like `str` or `int`.

Sources: [docs/syntax.rst:22-59](docs/syntax.rst:22-59)

## Identifiers

Identifiers are a broad class of syntax in Hy, comprising variable names and any sequence of characters that aren't ASCII whitespace or certain special characters (`()[]{};"'~\``).

### Symbols

Symbols are the catch-all category of identifiers. In most contexts, symbols are compiled to Python variable names after being mangled. You can create symbol objects with the `quote` operator or by calling the `Symbol` constructor.

Example symbols: `hello`, `+++`, `$40`, `just✈wrong`

Since the rules for Hy symbols are more permissive than the rules for Python identifiers, Hy uses a mangling algorithm to convert names to Python-legal names.

### Keywords

A string of identifier characters starting with a colon (`:`), such as `:foo`, is a `Keyword`. Literal keywords are most often used for setting keyword arguments in function calls:

```hy
(f :foo 3)  ; Calls f with keyword argument foo=3
```

Unlike Python, Hy allows positional and keyword arguments to be mingled: `(f 1 :foo 2 3)` is valid and equivalent to `(f 1 3 :foo 2)`.

### Dotted Identifiers

Dotted identifiers use the dot character (`.`), like `foo.bar.baz`. They're syntactic sugar for expressions with the `.` operator, equivalent to `(. foo bar baz)`. This is commonly used for attribute access.

Sources: [docs/syntax.rst:129-272](docs/syntax.rst:129-272), [docs/interop.rst:14-38](docs/interop.rst:14-38), [tests/native_tests/keywords.hy:1-112](tests/native_tests/keywords.hy:1-112)

## Literals

### Numeric Literals

Hy supports all of Python's syntax for numeric literals, resulting in an `Integer`, `Float`, or `Complex`. Hy also provides extensions:

- Commas can be used like underscores to separate digits: `10,000,000,000`
- Integers can begin with leading zeroes without being treated as octal
- `NaN`, `Inf`, and `-Inf` are understood as literals
- Complex literals like `5+4j` are supported

### String Literals

Hy allows double-quoted strings (e.g., `"hello"`), but not single-quoted strings like Python. String literals can contain newlines and support a variety of backslash escapes. To create a "raw string" that interprets all backslashes literally, prefix the string with `r`, as in `r"slash\not"`.

Hy also supports "bracket strings" for multi-line content: `#[FOO[content]FOO]`, where `FOO` can be any string not containing `[` or `]`.

### Collection Literals

Hy provides syntax for various collection types:

| Type | Syntax | Example | Python Equivalent |
|------|--------|---------|-------------------|
| List | `[ ... ]` | `[1 2 3]` | `[1, 2, 3]` |
| Tuple | `#( ... )` | `#(1 2 3)` | `(1, 2, 3)` |
| Set | `#{ ... }` | `#{1 2 3}` | `{1, 2, 3}` |
| Dict | `{ ... }` | `{"a" 1 "b" 2}` | `{"a": 1, "b": 2}` |

Sources: [docs/syntax.rst:143-472](docs/syntax.rst:143-472)

## Expressions

Expressions are denoted by parentheses (`(...)`) and are the main way to invoke functions and macros in Hy. The first element of an expression is the "head", which determines how the expression is evaluated.

```mermaid
flowchart TB
    Expression["Expression\n(...)"] --> Head{"What is\nthe head?"}
    Head -- "Symbol (macro name)" --> MacroCall["Call Macro"]
    MacroCall --> MacroExpansion["Macro Expansion"]
    MacroExpansion --> Reevaluate["Re-evaluate"]
    Head -- "Method call (.method)" --> MethodCall["Method Call"]
    MethodCall --> EvalObject["Evaluate Object"]
    EvalObject --> InvokeMethod["Invoke Method"]
    Head -- "Other (function)" --> FunctionCall["Function Call"]
    FunctionCall --> EvalArgs["Evaluate Arguments"]
    EvalArgs --> ApplyFunction["Apply Function"]
```

The compiler evaluates expressions by checking the first element:
- If the head is a symbol, and the symbol is the name of a defined macro, the macro is called.
- If the head is itself an expression of the form `(. None ...)` (typically produced with a dotted identifier like `.add`), it's used to construct a method call.
- Otherwise, the expression is compiled into a Python-level call, with the head being the called object and the remaining forms as arguments.

Sources: [docs/syntax.rst:386-433](docs/syntax.rst:386-433), [docs/semantics.rst:42-54](docs/semantics.rst:42-54)

## Operators

Hy provides operators that correspond to Python's operators but with a prefix syntax. By importing from the module `hy.pyops`, you can also use these operators as functions.

### Operator Overview and Implementation

```mermaid
graph LR
    subgraph "Hy Operation Layers"
        Syntax["Hy Syntax\n(+ 1 2 3)"] --> MacroLayer["Core Macro\n(macro +)"]
        MacroLayer --> PyOps["hy.pyops Function\n(hy.pyops.+)"]
        PyOps --> Python["Python Operator\n(operator.add)"]
    end
```

Sources: [hy/pyops.hy:1-38](hy/pyops.hy:1-38)

### Arithmetic Operators

| Operator | Description | Example | Result |
|----------|-------------|---------|--------|
| `+` | Addition | `(+ 1 2 3)` | `6` |
| `-` | Subtraction | `(- 10 2 3)` | `5` |
| `*` | Multiplication | `(* 2 3 4)` | `24` |
| `/` | Division | `(/ 10 2)` | `5.0` |
| `//` | Floor Division | `(// 10 3)` | `3` |
| `%` | Modulo | `(% 10 3)` | `1` |
| `**` | Exponentiation | `(** 2 3)` | `8` |
| `@` | Matrix Multiplication | `(@ m1 m2)` | Matrix product |

### Comparison Operators

| Operator | Description | Example | Result |
|----------|-------------|---------|--------|
| `<` | Less than | `(< 1 2 3)` | `True` |
| `>` | Greater than | `(> 3 2 1)` | `True` |
| `=` | Equal to (Python's `==`) | `(= 2 2)` | `True` |
| `!=` | Not equal to | `(!= 2 3)` | `True` |
| `<=` | Less than or equal | `(<= 1 1 2)` | `True` |
| `>=` | Greater than or equal | `(>= 3 3 2)` | `True` |
| `is` | Identity test | `(is x y)` | Depends on `x` and `y` |
| `is-not` | Negated identity test | `(is-not x y)` | Depends on `x` and `y` |
| `in` | Membership test | `(in x coll)` | Depends on `x` and `coll` |
| `not-in` | Negated membership test | `(not-in x coll)` | Depends on `x` and `coll` |

### Logical Operators

| Operator | Description | Example | Result |
|----------|-------------|---------|--------|
| `and` | Logical AND | `(and True False)` | `False` |
| `or` | Logical OR | `(or False True)` | `True` |
| `not` | Logical NOT | `(not True)` | `False` |

### Bitwise Operators

| Operator | Description | Example | Result |
|----------|-------------|---------|--------|
| `&` | Bitwise AND | `(& 0b1100 0b1010)` | `0b1000` |
| `\|` | Bitwise OR | `(\| 0b1100 0b1010)` | `0b1110` |
| `^` | Bitwise XOR | `(^ 0b1100 0b1010)` | `0b0110` |
| `bnot` | Bitwise NOT (Python's `~`) | `(bnot 0b1100)` | `-0b1101` |
| `<<` | Left shift | `(<< 0b1 2)` | `0b100` |
| `>>` | Right shift | `(>> 0b100 2)` | `0b1` |

### Other Operators

| Operator | Description | Example | Result |
|----------|-------------|---------|--------|
| `get` | Subscription (indexing) | `(get lst 0)` | First item of `lst` |
| `cut` | Slicing | `(cut lst 1 3)` | Slice of `lst` from index 1 to 3 |

Sources: [hy/pyops.hy:41-279](hy/pyops.hy:41-279), [tests/native_tests/operators.hy:1-395](tests/native_tests/operators.hy:1-395)

### Augmented Assignment Operators

Hy provides augmented assignment operators like `+=`, `-=`, `*=`, etc., which can take multiple arguments:

```hy
(setv x 5)
(+= x 1 2 3)  ; x is now 11, equivalent to (+= x (+ 1 2 3))
```

If the parent operator supports more than two arguments, so does the augmented-assignment version, using an aggregation operator to combine all arguments past the first into a single value.

Sources: [hy/pyops.hy:24-38](hy/pyops.hy:24-38), [tests/native_tests/operators.hy:356-395](tests/native_tests/operators.hy:356-395)

## Special Syntax

### Quote and Unquote

Hy provides syntax for working with code as data:

| Syntax | Macro | Description |
|--------|-------|-------------|
| `'FORM` | `quote` | Prevents evaluation of FORM |
| `` `FORM`` | `quasiquote` | Like quote, but allows unquoting |
| `~FORM` | `unquote` | Evaluates FORM within a quasiquote |
| `~@FORM` | `unquote-splice` | Splices the result of FORM within a quasiquote |

### Unpacking Operations

Hy provides syntax for unpacking collections, similar to Python's `*` and `**`:

| Syntax | Macro | Description |
|--------|-------|-------------|
| `#* FORM` | `unpack-iterable` | Unpacks an iterable into arguments |
| `#** FORM` | `unpack-mapping` | Unpacks a mapping into keyword arguments |

### Reader Macros

A hash (`#`) followed by a symbol invokes the reader macro named by the symbol. Reader macros allow extending Hy's syntax at the reading stage. For example, `#[FOO[content]FOO]` invokes a reader macro for bracket strings.

Sources: [docs/syntax.rst:507-538](docs/syntax.rst:507-538)

## Operator Behavior Notes

Several operators in Hy have behavior worth noting specifically:

1. Many operators can take more than two arguments: `(+ 1 2 3 4)` evaluates to `10`.
2. Comparison operators can be chained naturally: `(< 1 2 3)` is equivalent to `1 < 2 < 3` in Python.
3. The `=` operator in Hy corresponds to `==` in Python.
4. The bitwise NOT operator is `bnot` in Hy, not `~`.
5. Operators have nullary and unary forms where it makes sense:
   - `(+)` is `0`
   - `(*)` is `1`
   - `(-)` is not valid (no identity element)
   - `(- x)` is the negation of `x`

Sources: [hy/pyops.hy:1-38](hy/pyops.hy:1-38), [docs/whyhy.rst:89-94](docs/whyhy.rst:89-94), [tests/native_tests/operators.hy:40-69](tests/native_tests/operators.hy:40-69)

---

# Page: Functions and Classes

# Functions and Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial.rst](docs/tutorial.rst)
- [hy/scoping.py](hy/scoping.py)
- [tests/native_tests/comprehensions.hy](tests/native_tests/comprehensions.hy)
- [tests/native_tests/decorators.hy](tests/native_tests/decorators.hy)
- [tests/native_tests/defclass.hy](tests/native_tests/defclass.hy)
- [tests/native_tests/functions.hy](tests/native_tests/functions.hy)
- [tests/native_tests/let.hy](tests/native_tests/let.hy)
- [tests/native_tests/nonlocal.hy](tests/native_tests/nonlocal.hy)
- [tests/native_tests/operators.hy](tests/native_tests/operators.hy)
- [tests/native_tests/with.hy](tests/native_tests/with.hy)

</details>



This page documents how to define and use functions and classes in Hy, focusing on their syntax, parameters, return values, and special features. For information about scoping rules and binding mechanisms, see [Scoping and Binding](#3.3).

## Function Definition

In Hy, functions are defined using `defn` (named functions) or `fn` (anonymous functions). These are fundamental building blocks that allow you to organize code into reusable units.

### Basic Function Syntax

```mermaid
flowchart LR
    subgraph "Function Definition"
        direction TB
        defn["defn"] --> name["function-name"]
        name --> param["[parameters]"]
        param --> body["function-body"]
    end

    subgraph "Anonymous Function"
        direction TB
        fn["fn"] --> anon_param["[parameters]"]
        anon_param --> anon_body["function-body"]
    end
```

Sources: [docs/tutorial.rst:207-214](), [tests/native_tests/functions.hy:9-13]()

### Function Parameters

Hy supports various parameter types, providing flexibility similar to Python functions:

| Parameter Type | Syntax | Description |
|----------------|--------|-------------|
| Required | `param` | Regular positional parameter |
| Optional | `[param default-value]` | Parameter with default value |
| Rest | `#* args` | Collects remaining positional arguments |
| Keyword-only | `* param` | Parameter that must be passed by keyword |
| Keyword args | `#** kwargs` | Collects remaining keyword arguments |

Example function with different parameter types:

```
(defn test [a b [c None] [d 42] #* e]
  [a b c d e])
```

You can call functions with positional arguments, keyword arguments, and unpack iterables or mappings:

```
(test 1 2)              ; => [1, 2, None, 'x', ()]
(test 1 2 3 4 5 6 7)    ; => [1, 2, 3, 4, (5, 6, 7)]
(test 1 :d "y" 2)       ; => [1, 2, None, 'y', ()]
```

Sources: [docs/tutorial.rst:220-242](), [tests/native_tests/functions.hy:148-176]()

### Returns and Expressions

Functions in Hy implicitly return the value of the last expression evaluated in their body. You can also use the `return` statement to explicitly return a value from any point in the function.

```mermaid
flowchart TD
    start["Function Call"] --> exec["Execute Body"]
    exec --> ret{"Has return?"}
    ret -->|"Yes"| explicit["Return explicit value"]
    ret -->|"No"| implicit["Return last expression value"]
    explicit --> done["Function Completes"]
    implicit --> done
```

Sources: [tests/native_tests/functions.hy:213-270]()

### Anonymous Functions

Anonymous functions (lambdas) are defined using `fn`:

```
(setv square (fn [x] (* x x)))
(square 4)  ; => 16

((fn [] (+ 1 1)))  ; => 2, immediately called
```

Sources: [docs/tutorial.rst:207-214](), [tests/native_tests/functions.hy:9-25]()

### Decorators

Functions can be decorated using a list of decorators before the function name:

```
(defn [decorator1 decorator2] function-name [params]
  body)
```

The decorators are applied in order from outermost to innermost (top to bottom):

```mermaid
flowchart TD
    func["Original Function"]
    dec1["Decorator 1"] -->|"applies to"| func
    dec2["Decorator 2"] -->|"applies to"| dec1
    result["Resulting Function"] -->|"is"| dec2
```

Sources: [tests/native_tests/decorators.hy:5-61]()

### Async Functions

Async functions are defined by adding the `:async` keyword after `defn` or `fn`:

```
(defn :async coro-test []
  (await (asyncio.sleep 0))
  [1 2 3])
```

You can await async functions using the `await` keyword and run them with `asyncio.run`.

Sources: [tests/native_tests/functions.hy:27-201]()

## Class Definition

Classes in Hy are defined using the `defclass` macro, which creates Python classes with all the same capabilities.

### Basic Class Syntax

```mermaid
flowchart LR
    subgraph "Class Definition"
        direction TB
        defclass["defclass"] --> name["class-name"]
        name --> inherit["[parent-classes]"]
        inherit --> body["class-body"]
    end
```

A simple class definition:

```
(defclass MyClass []
  (setv x 42)  ; class attribute
  
  (defn __init__ [self y]
    (setv self.y y))  ; instance attribute
    
  (defn method [self z]
    (+ self.x self.y z)))  ; method definition
```

Sources: [docs/tutorial.rst:251-267](), [tests/native_tests/defclass.hy:1-36]()

### Class Inheritance

Classes can inherit from one or more parent classes:

```
(defclass ChildClass [ParentClass1 ParentClass2]
  (defn method [self]
    (print "Child method")))
```

Inheritance follows Python's multiple inheritance rules with the Method Resolution Order (MRO).

Sources: [tests/native_tests/defclass.hy:6-18]()

### Class Attributes vs. Instance Attributes

```mermaid
flowchart TD
    subgraph "Class Attributes"
        direction LR
        ca1["Defined in class body"]
        ca2["Shared across all instances"]
        ca3["Accessed via Class.attr or self.attr"]
    end
    
    subgraph "Instance Attributes"
        direction LR
        ia1["Defined in __init__ or methods"]
        ia2["Specific to each instance"]
        ia3["Accessed via self.attr"]
    end
```

Sources: [tests/native_tests/defclass.hy:21-37]()

### Special Methods

You can define special methods for a class just like in Python:

| Method | Purpose |
|--------|---------|
| `__init__` | Constructor |
| `__str__` | String representation |
| `__repr__` | Debugging representation |
| `__enter__`, `__exit__` | Context manager protocol |
| `__lt__`, `__gt__`, etc. | Comparison operators |

Sources: [tests/native_tests/with.hy:17-25](), [tests/native_tests/operators.hy:176-187]()

### Using Class Instances

You can create instances and access their attributes or methods using several syntaxes:

```
(setv obj (MyClass 10))  ; Create instance
(print obj.x)            ; Access attribute
(print (.method obj 5))  ; Call method
(print (. obj method 5)) ; Alternative method call syntax
```

Sources: [docs/tutorial.rst:258-269]()

### Class Decorators

Classes can be decorated similar to functions:

```
(defn [decorator1 decorator2] ClassName [parent-classes]
  class-body)
```

Sources: [tests/native_tests/decorators.hy:22-29]()

### Metaclasses and Class Customization

Hy supports Python's metaclass system and class customization features:

```
(defclass MyClass [:metaclass MyMetaclass]
  ; class body
  )
```

You can also use `__init-subclass__` for customizing subclass creation:

```
(defclass Base []
  (defn __init-subclass__ [cls #** kwargs]
    ; customize subclass
    ))
```

Sources: [tests/native_tests/defclass.hy:116-138]()

## Function and Class Integration with Python

Functions and classes defined in Hy are regular Python functions and classes. You can import Python modules and use them in Hy code, and Python code can import Hy modules that define functions and classes.

```mermaid
flowchart LR
    subgraph "Hy Code"
        hy_func["Hy Functions"]
        hy_class["Hy Classes"]
    end
    
    subgraph "Python Runtime"
        py_func["Python Functions"]
        py_class["Python Classes"]
    end
    
    hy_func -->|"compiled to"| py_func
    hy_class -->|"compiled to"| py_class
    
    py_mod["Python Modules"] -->|"imported into"| hy_func
    py_mod -->|"imported into"| hy_class
```

Sources: [docs/tutorial.rst:277-289]()

## Advanced Function Patterns

### Function Composition

In Hy, functions can be composed and combined in various ways, leveraging the functional programming style that Lisp dialects are known for.

### Closures and Function Factories

You can create closures and function factories by defining functions within functions:

```
(defn make-adder [x]
  (fn [y] (+ x y)))

(setv add-five (make-adder 5))
(add-five 10)  ; => 15
```

Sources: [tests/native_tests/let.hy:423-434]()

### Generator Functions

Functions that use `yield` become generator functions:

```
(defn gen []
  (for [x [1 2 3 4]]
    (yield x)))
```

You can also use `yield :from` to delegate to another generator:

```
(defn yield-from-test []
  (yield :from [1 2 3]))
```

Sources: [tests/native_tests/functions.hy:273-363]()

## Common Pitfalls and Best Practices

### Variable Scoping

Be careful about variable scoping in functions and classes. Use `nonlocal` to modify variables from outer function scopes:

```
(defn outer []
  (setv x 10)
  (defn inner []
    (nonlocal x)
    (setv x 20))
  (inner)
  x)  ; => 20
```

Sources: [tests/native_tests/nonlocal.hy:4-33](), [hy/scoping.py:1-48]()

### Evaluation Order

Hy doesn't always evaluate function arguments in the order they appear in code. Use `do` or other macros that provide an implicit `do` to force evaluation order.

Sources: [docs/tutorial.rst:243-249]()

### Documentation Strings

Add documentation strings to functions and classes for better code readability:

```
(defn my-function [x]
  "This function does something important with x."
  (+ x 1))

(defclass MyClass []
  "A class that represents something important."
  (setv x 42))
```

Sources: [tests/native_tests/defclass.hy:58-78](), [tests/native_tests/functions.hy:75-83]()

## Type Annotations

Starting with Python 3.10 compatibility, Hy supports function and class type annotations:

```
(defn #^ int foo [#^ str x #^ float y]
  (int (+ (len x) y)))
```

For generic type parameters, use the `:tp` syntax:

```
(defn :tp [T] #^ T identity [#^ T x]
  x)
```

Sources: [tests/native_tests/functions.hy:86-144]()

---

# Page: Scoping and Binding

# Scoping and Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hy/scoping.py](hy/scoping.py)
- [tests/native_tests/comprehensions.hy](tests/native_tests/comprehensions.hy)
- [tests/native_tests/decorators.hy](tests/native_tests/decorators.hy)
- [tests/native_tests/functions.hy](tests/native_tests/functions.hy)
- [tests/native_tests/let.hy](tests/native_tests/let.hy)
- [tests/native_tests/nonlocal.hy](tests/native_tests/nonlocal.hy)
- [tests/native_tests/with.hy](tests/native_tests/with.hy)

</details>



This page documents how Hy handles variable scoping and binding - the rules that determine where variables are visible, how variable assignments affect different parts of your code, and how to control variable visibility across scopes. Understanding these concepts is crucial for writing effective Hy code, especially when dealing with nested functions, closures, and comprehensions.

For information about symbol mangling, see [Symbol Mangling](#2.3). For information about macro scoping, see [Regular Macros](#4.1).

## Scope Types

Hy's scoping rules generally follow Python's, with the addition of extra lexical scoping features through forms like `let`.

```mermaid
flowchart TD
    subgraph "Scope Hierarchy"
        direction TB
        global["Global Scope"] --> module["Module Scope"]
        module --> fnScope["Function Scope"]
        module --> classScope["Class Scope"] 
        fnScope --> letScope["Let Scope"]
        fnScope --> genScope["Generator Scope"]
        fnScope --> comprehScope["Comprehension Scope"]
    end
```

Sources: [hy/scoping.py:183-220](), [hy/scoping.py:224-290](), [hy/scoping.py:292-360](), [hy/scoping.py:361-429]()

### Global Scope

The global scope is the top-level scope of a module. Variables defined here are accessible throughout the module unless shadowed by local bindings:

```hy
(setv x 10)  ; Global variable

(defn my-function []
  (print x))  ; Accesses the global x

(my-function)  ; Prints 10
```

### Function Scope

Function-level scope is created when defining functions. Variables defined inside a function are only accessible within that function:

```hy
(defn my-function []
  (setv y 20)  ; Local to my-function
  (print y))

(my-function)  ; Prints 20
; y would not be accessible here
```

Function parameters are also scoped to the function:

```hy
(defn greet [name]
  (print f"Hello, {name}!"))
```

Sources: [hy/scoping.py:292-360](), [tests/native_tests/functions.hy:9-46]()

### Class Scope

Class bodies have their own scope. Variables defined in the class body become class attributes:

```hy
(defclass Person []
  (setv species "human")  ; Class attribute
  
  (defn __init__ [self name]
    (setv self.name name)))  ; Instance attribute
```

### Let Binding

Hy provides a powerful `let` form for lexical scoping. `let` creates a new scope where bindings are local to the `let` body:

```hy
(setv x "global")

(let [x "local"]
  (print x))  ; Prints "local"

(print x)  ; Prints "global"
```

The `let` form processes bindings in sequence, so later bindings can refer to earlier ones:

```hy
(let [x 1
      y (+ x 1)]
  (print y))  ; Prints 2
```

Sources: [tests/native_tests/let.hy:4-24](), [tests/native_tests/let.hy:42-67]()

## Variable Assignment and Resolution

```mermaid
flowchart TD
    subgraph "Variable Resolution Process"
        direction TB
        lookup["Look up variable"] --> current{"Found in\ncurrent scope?"}
        current -->|Yes| use["Use variable"]
        current -->|No| outer{"Search in\nparent scope"}
        outer -->|Found| use
        outer -->|Not found| check{"Special\nscoping rules?"}
        check -->|global/nonlocal| search["Search in declared scope"]
        check -->|None| error["NameError"]
        search --> found{"Found?"}
        found -->|Yes| use
        found -->|No| error
    end
```

### Variable Assignment

In Hy, variables are created using `setv`:

```hy
(setv x 10)  ; Creates a new variable x with value 10
```

Variables can be shadowed in nested scopes:

```hy
(setv x "outer")
(defn test-function []
  (setv x "inner")  ; Shadows the outer x
  (print x))        ; Prints "inner"
(print x)           ; Prints "outer"
```

Sources: [tests/native_tests/let.hy:4-24]()

### Modifying Variables in Outer Scopes

By default, assigning to a variable in a function creates or updates a local variable. To modify variables in outer scopes, use `nonlocal` or `global`:

```hy
(setv counter 0)

(defn increment []
  (global counter)  ; Declare counter as global
  (setv counter (+ counter 1)))

(increment)
(print counter)  ; Prints 1
```

For nested functions, `nonlocal` lets you access variables from the enclosing function:

```hy
(defn counter-factory []
  (setv count 0)
  (defn increment []
    (nonlocal count)  ; Access count from the outer function
    (setv count (+ count 1))
    count)
  increment)
```

Sources: [tests/native_tests/nonlocal.hy:4-32](), [hy/scoping.py:34-70]()

## Scoping in Special Forms

### Comprehensions and For Loops

Comprehension variables (in `lfor`, `sfor`, etc.) leak into the surrounding scope when compiled to loops, but not when compiled to real comprehensions:

```hy
; For loop - modifies outer x
(setv x 0)
(for [x [1 2 3]])
(print x)  ; Prints 3

; List comprehension with no side effects - doesn't modify outer x
(setv x 0)
(lfor x [1 2 3] (+ x 1))
(print x)  ; Prints 0

; List comprehension with side effects - compiled to a loop, modifies outer x
(setv x 0 l [])
(lfor x [4 5 6] :do (.append l 1) (+ x 1))
(print x)  ; Prints 0, because it uses a real comprehension
```

Sources: [tests/native_tests/comprehensions.hy:131-169](), [hy/scoping.py:361-429]()

### With Statement

The `with` statement creates a scope for its context managers. Variables assigned in the context clause are available within the body:

```hy
(with [file (open "example.txt" "r")]
  (print (.read file)))
```

Sources: [tests/native_tests/with.hy:7-9]()

## Let Binding in Depth

The `let` form provides true lexical scope that can make your code cleaner and safer.

```mermaid
flowchart TB
    subgraph "Let Binding Process"
        direction TB
        letExpr["let expression"] --> parseBind["Parse bindings"]
        parseBind --> rename["Rename variables\nin binding list"]
        rename --> evalExpr["Evaluate binding\nexpressions"]
        evalExpr --> bindVars["Bind variables to\ntheir values"]
        bindVars --> evalBody["Evaluate let body\nwith bindings in scope"]
        evalBody --> result["Return result"]
    end
```

### Let Binding Behavior

1. Bindings are sequential - later bindings can use earlier ones
2. Bindings are truly local - they don't affect same-named variables outside
3. Let bindings can shadow variables from outer scopes
4. Nested let forms create nested lexical scopes

```hy
(setv x 1
      y 2)

(let [x 10
      z (+ x y)]  ; z = 10 + 2 = 12
  (let [y 20]
    (print x y z))  ; Prints 10 20 12
  (print x y z))    ; Prints 10 2 12

(print x y)         ; Prints 1 2
```

Sources: [tests/native_tests/let.hy:42-68](), [tests/native_tests/let.hy:92-127](), [hy/scoping.py:224-290]()

### Binding Destructuring

`let` supports destructuring patterns for more concise variable assignment:

```hy
(let [[a b] [1 2]
      [head #* tail] [0 1 2 3]]
  (print a b)           ; Prints 1 2
  (print head tail))    ; Prints 0 [1 2 3]
```

Sources: [tests/native_tests/let.hy:470-483](), [tests/native_tests/let.hy:486-494]()

### Interaction with Special Forms

`let` bindings interact with other special forms in interesting ways:

1. **Quasiquote**: Let-bound variables are accessible inside quasiquotes
   ```hy
   (let [x "value"]
     `(a-form ~x))  ; Expands to (a-form "value")
   ```

2. **Exception Handling**: Let-bound variables are accessible in exception handlers
   ```hy
   (let [x 42]
     (try
       (/ 1 0)
       (except [e Exception]
         (print x))))  ; Prints 42
   ```

3. **Functions and Methods**: Let-bound variables can be captured in closures
   ```hy
   (let [factor 10]
     (defn multiplier [x]
       (* x factor)))
   ```

Sources: [tests/native_tests/let.hy:129-170](), [tests/native_tests/let.hy:219-236](), [tests/native_tests/let.hy:250-291]()

## Nonlocal and Global Declarations

The `nonlocal` and `global` declarations allow you to explicitly specify which scope a variable belongs to.

```mermaid
flowchart TD
    subgraph "Variable Declaration Rules"
        direction TB
        start["Variable reference"] --> declared{"Has global/nonlocal\ndeclaration?"}
        declared -->|No| local["Use or create local variable"]
        declared -->|global| global["Use or modify global variable"]
        declared -->|nonlocal| nonlocal["Use or modify variable\nfrom enclosing function"]
        nonlocal --> exists{"Variable exists in\nenclosing scope?"}
        exists -->|Yes| modify["Modify enclosing variable"]
        exists -->|No| error["SyntaxError:\nno binding for nonlocal"]
    end
```

### Global Declaration

The `global` declaration specifies that a variable should be defined in the global scope:

```hy
(setv x 1)

(defn modify-global []
  (global x)
  (setv x 2))  ; Modifies global x

(modify-global)
(print x)  ; Prints 2
```

### Nonlocal Declaration

The `nonlocal` declaration allows access to variables from enclosing function scopes:

```hy
(defn counter []
  (setv count 0)
  (defn increment []
    (nonlocal count)
    (setv count (+ count 1))
    count)
  increment)

(setv my-counter (counter))
(print (my-counter))  ; Prints 1
(print (my-counter))  ; Prints 2
```

A `nonlocal` declaration raises a `SyntaxError` if the variable doesn't exist in any enclosing scope:

```hy
(defn broken-function []
  (nonlocal undefined-var)  ; SyntaxError: no binding for nonlocal 'undefined-var'
  (setv undefined-var 1))
```

Sources: [tests/native_tests/nonlocal.hy:4-48](), [hy/scoping.py:34-70](), [hy/scoping.py:292-360]()

## Internal Implementation

Hy implements its scoping system through a hierarchy of scope classes:

- `ScopeBase`: Abstract base class for all scopes
- `ScopeGlobal`: Manages the global module scope
- `ScopeFn`: Handles function and class scopes
- `ScopeLet`: Provides true lexical scoping for `let` forms
- `ScopeGen`: Manages scoping for generators and comprehensions

The core of the scoping logic is in the `access` and `assign` methods, which track variable references and assignments across scopes.

Sources: [hy/scoping.py:135-181](), [hy/scoping.py:183-223](), [hy/scoping.py:224-290](), [hy/scoping.py:292-360](), [hy/scoping.py:361-429]()

## Best Practices

1. **Prefer Let Bindings**: Use `let` instead of nested `setv` expressions for cleaner code and more predictable scoping.

2. **Be Explicit with Outer Scope Access**: Always use `nonlocal` or `global` when you intend to modify variables from outer scopes.

3. **Understand Comprehension Scoping**: Be aware of which comprehensions leak their variables and which don't.

4. **Avoid Shadowing Variables**: While shadowing is supported, it can lead to confusing code.

5. **Use Minimal Scope**: Keep variables in the smallest necessary scope to prevent unintended interactions.

---

# Page: Macro System

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/macros.rst](docs/macros.rst)
- [hy/core/macros.hy](hy/core/macros.hy)
- [hy/core/result_macros.py](hy/core/result_macros.py)
- [hy/core/util.hy](hy/core/util.hy)
- [hy/macros.py](hy/macros.py)
- [tests/macros/test_macro_processor.py](tests/macros/test_macro_processor.py)
- [tests/native_tests/hy_eval.hy](tests/native_tests/hy_eval.hy)
- [tests/native_tests/hy_misc.hy](tests/native_tests/hy_misc.hy)
- [tests/native_tests/macros_first_class.hy](tests/native_tests/macros_first_class.hy)
- [tests/native_tests/macros_local.hy](tests/native_tests/macros_local.hy)
- [tests/resources/local_req_example.hy](tests/resources/local_req_example.hy)

</details>



The Macro System is one of Hy's most powerful features, enabling compile-time metaprogramming. Unlike functions that execute at runtime, macros run during compilation, transforming code before it's compiled to Python bytecode. The Macro System allows for extending Hy's syntax, creating domain-specific languages, and eliminating boilerplate code. For details on writing macros rather than the internal implementation, see the documentation on [macros](docs/macros.rst).

## Types of Macros

Hy provides multiple types of macros, each serving different metaprogramming needs:

### Regular Macros

Regular macros are defined with `defmacro` and transform code at compile time. They receive parsed Hy models as arguments and return transformed code.

```hy
(defmacro when [test #* body]
  `(if ~test (do ~@body) None))
```

Sources: [hy/core/macros.hy:43-51]()

### Reader Macros

Reader macros work at a lower level and operate at parse time. They're defined with `defreader` and called with the `#` prefix. Instead of receiving arguments, they have access to the parser state via the `&reader` parameter.

```hy
(defreader my-reader
  (setv form (.parse-one-form &reader))
  `(do ~form ~form))
```

Sources: [hy/core/macros.hy:53-81]()

### Pattern Macros

Pattern macros simplify argument handling using pattern matching. They're created using the `pattern_macro` decorator in `hy/macros.py`.

```python
@pattern_macro(["+" "*" "|"], [many(FORM)])
def compile_maths_expression(compiler, expr, root, args):
    # Implementation
```

Sources: [hy/macros.py:38-81](), [hy/core/result_macros.py:422-455]()

### Result Macros

Result macros return compiler `Result` objects or Python AST objects instead of Hy model trees. They function as special forms in the language.

Sources: [hy/core/result_macros.py:1-6]()

## Macro System Architecture

The following diagram shows how the Macro System integrates with Hy's compilation pipeline:

```mermaid
flowchart TD
    Source["Hy Source Code"] --> Reader["HyReader System\n(.parse-one-form, .slurp-space)"]
    Reader --> Models["Hy Models\n(Symbol, Expression, List)"]
    Models --> MacroExpand["macroexpand\n(hy/macros.py)"]
    
    subgraph "Macro Expansion Process"
        MacroExpand --> IsMacroCall{"Is a macro call?"}
        IsMacroCall -->|"Yes"| LookupMacro["Lookup macro\nin namespaces"]
        LookupMacro --> CallMacro["Call macro function"]
        CallMacro --> ReplaceForm["Replace with\nexpanded code"]
        ReplaceForm --> MacroExpand
    end
    
    IsMacroCall -->|"No"| HyCompiler["HyASTCompiler\n(Converts to Python AST)"]
    HyCompiler --> PyAST["Python AST"]
    PyAST --> PyBytecode["Python Bytecode"]
    PyBytecode --> Execution["Python Runtime"]
```

Sources: [hy/macros.py:344-417](), [hy/core/util.hy:52-73]()

## Macro Implementation Details

### Macro Definition and Registration

Macros are defined using the `defmacro` syntax in Hy or programmatically with the `macro` decorator in Python:

```python
def macro(name):
    """Decorator to define a macro called `name`."""
    return lambda fn: install_macro(name, fn, fn)

def install_macro(name, fn, module_of):
    name = mangle(name)
    fn = rename_function(fn, name)
    module_of.__globals__.setdefault("_hy_macros", {})[name] = fn
    return fn
```

Sources: [hy/macros.py:28-38]()

Reader macros are registered similarly:

```python
def reader_macro(name, fn):
    fn = rename_function(fn, name)
    fn.__globals__.setdefault("_hy_reader_macros", {})[name] = fn
```

Sources: [hy/macros.py:33-36]()

### Macro Expansion Process

The core function for macro expansion is `macroexpand`. It:

1. Checks if a form is an `Expression` that might be a macro call
2. Looks up the macro in the appropriate namespace hierarchy
3. Calls the macro with arguments
4. Replaces the original form with the expanded result
5. Repeats until no more expansions are possible (unless `once=True`)

```python
def macroexpand(tree, module, compiler=None, once=False, result_ok=True):
    # Implementation details
```

Sources: [hy/macros.py:344-417](), [hy/core/util.hy:62-73]()

## Macro Namespaces and Scope

In Hy, macros have their own namespaces separate from ordinary Python objects:

```mermaid
flowchart TD
    MacroCall["Macro Call Expression"] --> MacroLookup["Macro Resolution"]
    
    subgraph "Namespace Hierarchy"
        direction LR
        MacroLookup --> LocalMacros["1. Local Macros\n(local_state_stack)"]
        MacroLookup --> ModuleMacros["2. Module Macros\n(module._hy_macros)"]
        MacroLookup --> CoreMacros["3. Core Macros\n(builtins._hy_macros)"]
    end
    
    LocalMacros --> MacroFound{"Macro Found?"}
    ModuleMacros --> MacroFound
    CoreMacros --> MacroFound
    
    MacroFound -->|"Yes"| Expansion["Macro Expansion"]
    MacroFound -->|"No"| NoExpansion["Return Original Form"]
```

There are three kinds of macro scopes:

1. **Core Macros**: Built-in macros available in every Hy module, found in `builtins._hy_macros`
2. **Global Macros**: Module-level macros in `module._hy_macros`
3. **Local Macros**: Function-scoped macros in the compiler's local state

Sources: [hy/macros.py:371-394](), [docs/macros.rst:230-267]()

## Core Macro Utilities

The Macro System provides several utilities for working with macros:

### get-macro

Retrieves the function object implementing a macro:

```hy
(get-macro my-macro)          ; Get a regular macro
(get-macro :reader my-reader)  ; Get a reader macro
```

Sources: [hy/core/macros.hy:84-111]()

### local-macros

Returns a dictionary mapping mangled names of local macros to their implementation functions:

```hy
(defn f []
  (defmacro m [] "Doc string" 1)
  (help (get (local-macros) "m")))
```

Sources: [hy/core/macros.hy:114-136]()

### export

A convenience macro for defining `__all__` and `_hy_export_macros`, which control which Python objects and macros are collected by `*` imports:

```hy
(export
  :objects [my-fun MyClass]
  :macros [my-macro])
```

Sources: [hy/core/macros.hy:139-168]()

## Importing and Requiring Macros

The `require` function imports macros from other modules:

```python
def require(source_module, target, assignments, prefix="", target_module_name=None, compiler=None):
    """Load macros from a module."""
    # Implementation
```

It supports different assignment forms, including:
- "ALL": Import all macros
- "EXPORTS": Import macros designated for export
- List of specific macros to import

Sources: [hy/macros.py:187-269]()

## Common Pitfalls and Best Practices

### Pitfalls

1. **Name Capture**: Accidentally shadowing variables
   ```hy
   (defmacro upper-twice [arg]
     `(do
        (setv x (.upper ~arg))  ; Can shadow existing 'x'
        (+ x x)))
   ```

2. **Multiple Evaluation**: Evaluating arguments multiple times
   ```hy
   (defmacro upper-twice [arg]
     `(+ (.upper ~arg) (.upper ~arg)))  ; Evaluates arg twice
   ```

3. **Namespace Confusion**: Not understanding where macros are accessible

### Best Practices

1. Use `gensym` for unique symbols:
   ```hy
   (defmacro upper-twice [arg]
     (setv g (hy.gensym))
     `(do
        (setv ~g (.upper ~arg))
        (+ ~g ~g)))
   ```

2. Make macros hygienic to avoid name capture
3. Use `eval-and-compile` or `eval-when-compile` for macro helper functions
4. Use one-shot imports with `hy.I` or `hy.R`

Sources: [docs/macros.rst:85-163](), [hy/core/util.hy:9-42]()

## Usage Examples

### Basic Regular Macro

```hy
(defmacro unless [test body]
  `(if (not ~test) ~body None))

(unless (empty? collection)
  (process collection))
```

### Reader Macro

```hy
(defreader json
  (import json)
  (json.loads (.read-next-token &reader)))

#json {"name": "Hy", "type": "language"}
```

### Pattern Macro

```hy
; From the core implementation
@pattern_macro(["and", "or"], [many(FORM)], shadow=True)
def compile_logical_or_and_and_operator(compiler, expr, operator, args):
    # Implementation
```

Sources: [hy/core/macros.hy](), [hy/core/result_macros.py:286-357]()

The Macro System is one of Hy's most powerful features, enabling complex metaprogramming while maintaining full compatibility with Python's execution model.

---

# Page: Regular Macros

# Regular Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/macros.rst](docs/macros.rst)
- [hy/core/result_macros.py](hy/core/result_macros.py)
- [hy/core/util.hy](hy/core/util.hy)
- [hy/macros.py](hy/macros.py)
- [tests/macros/test_macro_processor.py](tests/macros/test_macro_processor.py)
- [tests/native_tests/hy_eval.hy](tests/native_tests/hy_eval.hy)
- [tests/native_tests/hy_misc.hy](tests/native_tests/hy_misc.hy)
- [tests/native_tests/macros_first_class.hy](tests/native_tests/macros_first_class.hy)
- [tests/native_tests/macros_local.hy](tests/native_tests/macros_local.hy)
- [tests/resources/local_req_example.hy](tests/resources/local_req_example.hy)

</details>



Regular macros are the foundational metaprogramming mechanism in Hy, allowing you to transform code at compile-time. They are the most common type of macro in Hy, analogous to traditional Lisp macros. For information about other kinds of macros, see [Reader Macros](#4.2) and Pattern Macros (in [Core Macros](#4.3)).

## Overview

Regular macros in Hy are functions that:
1. Execute at compile-time rather than run-time
2. Receive parsed Hy models as arguments
3. Return Hy models (or objects convertible to models) that replace the original code
4. Are invoked with familiar function-call syntax: `(macro-name arg1 arg2)`

Macros enable powerful metaprogramming techniques, allowing you to extend the language with new syntax, optimize code at compile-time, or provide domain-specific abstractions.

Sources: [docs/macros.rst:7-24](), [hy/macros.py:28-30]()

## Macro Expansion Process

```mermaid
flowchart LR
    HySource["Hy Source Code"] --> Parser["Parser"]
    Parser --> HyModels["Hy Models"]
    HyModels --> MacroExpander["Macro Expander<br>macroexpand()"]
    MacroExpander --> ExpandedModels["Expanded Models"]
    ExpandedModels --> Compiler["HyASTCompiler"]
    Compiler --> PyAST["Python AST"]
    
    subgraph "Compile Time"
        Parser
        HyModels
        MacroExpander
        ExpandedModels
        Compiler
    end
    
    MacroExpander -->|"Call"| MacroFunction["Macro Function"]
    MacroFunction -->|"Return"| MacroExpander
```

The `macroexpand` function is the core mechanism that expands macros in Hy code. When the compiler encounters an expression where the first element is a macro name, it calls the macro function with the remaining elements as arguments. The result replaces the original expression.

### Basic Structure of macroexpand

```mermaid
flowchart TD
    Start["macroexpand(tree, module, ...)"] --> CheckExpression{"Is tree an Expression?"}
    CheckExpression -->|No| ReturnUnchanged["Return tree unchanged"]
    CheckExpression -->|Yes| GetFirstElement["Get first element"]
    GetFirstElement --> CheckIfMacro{"Is it a macro?"}
    CheckIfMacro -->|No| ReturnUnchanged
    CheckIfMacro -->|Yes| CallMacro["Call macro function with arguments"]
    CallMacro --> CheckResult{"Is result a compiler Result?"}
    CheckResult -->|Yes| CheckResultOK{"Is result_ok true?"}
    CheckResultOK -->|Yes| ReturnResult["Return Result"]
    CheckResultOK -->|No| ReturnOriginal["Return original tree"]
    CheckResult -->|No| ReplaceTree["Replace tree with result"]
    ReplaceTree --> CheckOnce{"Once = True?"}
    CheckOnce -->|Yes| ReturnTree["Return tree"]
    CheckOnce -->|No| Start
```

Sources: [hy/macros.py:344-417](), [tests/macros/test_macro_processor.py:16-22]()

## Defining Regular Macros

Regular macros are defined using the `defmacro` special form or the `macro` decorator. Here's the basic pattern:

```
(defmacro macro-name [arguments]
  "Optional docstring"
  body-expressions)
```

The `macro` decorator in Python code:

```python
@macro("macro-name")
def macro_function(*args):
    # Process args and return a model
    return some_model
```

The decorator version is primarily used in Python code that defines macros for Hy, while `defmacro` is used within Hy code.

Sources: [hy/macros.py:28-30](), [docs/macros.rst:46-52]()

## Macro Namespaces

Regular macros exist in three different namespaces:

```mermaid
flowchart TD
    subgraph "Macro Namespaces"
        CoreMacros["Core Macros<br>builtins._hy_macros<br>(Built into Hy)"]
        GlobalMacros["Global Macros<br>module._hy_macros<br>(Module-level scope)"]
        LocalMacros["Local Macros<br>(Function/class scope)"]
    end
    
    MacroCall["Macro Call<br>(my-macro arg1 arg2)"] --> MacroResolver["Macro Resolution"]
    MacroResolver --> SearchLocal{"Check<br>Local Macros"}
    SearchLocal -->|Found| LocalMacros
    SearchLocal -->|Not Found| SearchGlobal{"Check<br>Global Macros"}
    SearchGlobal -->|Found| GlobalMacros
    SearchGlobal -->|Not Found| SearchCore{"Check<br>Core Macros"}
    SearchCore -->|Found| CoreMacros
    SearchCore -->|Not Found| NotAMacro["Not a macro:<br>treat as function call"]
```

1. **Core Macros** - Built into Hy and available everywhere (`builtins._hy_macros`)
2. **Global Macros** - Associated with modules like global variables (`module._hy_macros`)
3. **Local Macros** - Defined within function, class, or comprehension scopes

When resolving a macro call, Hy checks these namespaces in order: local, then global, then core.

Sources: [docs/macros.rst:224-266](), [hy/macros.py:385-394](), [tests/native_tests/macros_local.hy:8-30]()

## Expanding Macros

The `macroexpand` function expands macros in a given expression:

```python
macroexpand(tree, module, compiler=None, once=False, result_ok=True)
```

- `tree`: The expression to expand
- `module`: The module where macros are looked up
- `once`: If True, only expand once rather than repeatedly
- `result_ok`: If False, return the original expression if the result is a compiler Result object

There's also a user-facing version available as `hy.macroexpand` and a variant `hy.macroexpand-1` that only performs one level of expansion.

Sources: [hy/macros.py:344-417](), [hy/core/util.hy:62-88](), [tests/native_tests/hy_misc.hy:24-67]()

## Constructing Macro Results

Macros must return Hy model objects that will replace the macro call. There are several ways to construct models:

1. **Direct construction** using model classes like `hy.models.Expression`:
   ```python
   hy.models.Expression([hy.models.Symbol("+"), hy.models.Integer(1), hy.models.Integer(1)])
   ```

2. **Quoting** with `quote` or the `'` shorthand:
   ```
   '(+ 1 1)
   ```

3. **Quasiquoting** with backtick `` ` `` and unquote with `~`:
   ```
   `(+ ~x ~y)
   ```

The compiler calls `hy.as_model` on the result, so it can automatically convert some Python objects to Hy models.

Sources: [docs/macros.rst:55-76](), [tests/macros/test_macro_processor.py:10-13]()

## Importing Macros with require

To use macros defined in other modules, you need to explicitly import them with `require`:

```
(require module-name [macro1 macro2 ...])
(require module-name *)  ; Import all macros
(require module-name [macro1 :as alias1 ...])  ; With aliases
```

The `require` function loads macros from the source module into the current module's macro namespace:

```mermaid
flowchart LR
    SourceModule["Source Module<br>_hy_macros"] -->|"require"| TargetModule["Target Module<br>_hy_macros"]
    User["User Code"] -->|"Call macro"| TargetModule
```

There's also a special one-shot syntax `hy.R` that allows calling a macro without importing it:
```
(hy.R.module-name.macro-name arg1 arg2)
```

Sources: [hy/macros.py:187-268](), [docs/macros.rst:82](), [tests/native_tests/hy_misc.hy:158-168]()

## Common Pitfalls

### Variable Capture (Surprise Shadowing)

Macros can inadvertently capture variables, leading to unexpected behavior:

```
(defmacro upper-twice [arg]
  `(do
     (setv x (.upper ~arg))
     (+ x x)))
(setv x "Okay guys, ")
(setv salutation (upper-twice "bye"))
(print (+ x salutation))
  ; Intended result: "Okay guys, BYEBYE"
  ; Actual result: "BYEBYEBYE"
```

The macro modifies the existing `x` variable instead of creating a new one. This can be avoided using `gensym` to create unique variable names:

```
(defmacro upper-twice [arg]
  (setv g (hy.gensym))
  `(do
     (setv ~g (.upper ~arg))
     (+ ~g ~g)))
```

### Multiple Evaluation

Macros can inadvertently evaluate the same expression multiple times:

```
(defmacro upper-twice [arg]
  `(+ (.upper ~arg) (.upper ~arg)))
(setv items ["a" "b" "c"])
(print (upper-twice (.pop items)))
  ; Intended result: "CC"
  ; Actual result: "CB"
```

The expression `(.pop items)` gets evaluated twice, popping different values each time.

### Macro Subroutine Access

Code inside a macro doesn't automatically make related functions or modules available in the expansion:

```
(defmacro hypotenuse [a b]
  (import math)
  `(math.sqrt (+ (** ~a 2) (** ~b 2))))
(print (hypotenuse 3 4))
  ; NameError: name 'math' is not defined
```

This can be solved with the one-shot import syntax:

```
(defmacro hypotenuse [a b]
  `(hy.I.math.sqrt (+ (** ~a 2) (** ~b 2))))
```

Sources: [docs/macros.rst:85-162](), [hy/core/util.hy:9-42]()

## Implementation Details

### Internal Macro Implementation

The core of the macro system is implemented in `hy/macros.py`. Key components include:

1. **macro function**: A decorator to define macros
2. **install_macro function**: Registers macros in the module's `_hy_macros` dictionary
3. **macroexpand function**: Expands macros in code
4. **require function**: Imports macros from other modules

The actual expansion process works by:
1. Checking if the tree is an Expression and has a first element
2. Looking up the first element in the macro namespaces
3. If found, calling the macro with the remaining elements
4. Replacing the original expression with the result
5. Continuing recursively if needed

Sources: [hy/macros.py:28-30](), [hy/macros.py:84-88](), [hy/macros.py:344-417](), [hy/macros.py:187-268]()

### MacroExceptions Handler

Macros use a custom exception handler to provide better error messages when macros fail to expand:

```python
class MacroExceptions:
    """wrap non ``HyLanguageError``'s in ``HyMacroExpansionError`` preserving stack trace"""
    # ...
```

This ensures that errors in macro expansion are properly reported with meaningful context.

Sources: [hy/macros.py:306-341](), [tests/macros/test_macro_processor.py:39-43]()

## Position in the Compilation Pipeline

Regular macros are a key component in Hy's compilation pipeline, transforming code before it's converted to Python AST:

```mermaid
flowchart LR
    HySource["Hy Source Code<br>(Lisp syntax)"] --> Reader["HyReader<br>(Tokenizing & Parsing)"]
    Reader --> Models["Hy Models<br>(Symbol, Expression, etc.)"]
    Models --> MacroSystem["Macro System<br>(Transform code)"] 
    MacroSystem -->|"Regular Macros"| RegularMacros["Regular Macros<br>(defmacro)"]
    MacroSystem -->|"Pattern Macros"| PatternMacros["Pattern Macros<br>(pattern_macro)"]
    MacroSystem -->|"Result Macros"| ResultMacros["Result Macros<br>(Returns compiler Results)"]
    MacroSystem --> HyASTCompiler["HyASTCompiler<br>(Convert to Python AST)"]
    HyASTCompiler --> PyExecution["Python Execution"]
```

Regular macros operate on Hy models and return Hy models, which are then further processed by the compiler. This is in contrast to result macros, which can return compiler Result objects or Python AST nodes directly.

Sources: [hy/core/result_macros.py:1-6](), [hy/macros.py:344-417]()

## Manual Manipulation of Macros

You can manually interact with the macro namespaces to list, add, delete, or inspect macros:

- Global macros are stored in the module's `_hy_macros` dictionary
- Core macros are stored in `builtins._hy_macros`
- Local macros can be viewed with the `local-macros` macro

```
(defmacro m []
  "This is a docstring."
  `(print "Hello, world."))
(print (in "m" _hy_macros))   ; => True
(help (get-macro m))
(m)                           ; => "Hello, world."
(eval-and-compile
  (del (get _hy_macros "m")))
(m)                           ; => NameError
```

Note that when manipulating macros programmatically, you'll often need to use `eval-and-compile` or `eval-when-compile` to ensure the changes happen at compile-time.

Sources: [docs/macros.rst:229-247](), [tests/native_tests/macros_first_class.hy:30-69]()

## Related Constructs

Several other constructs in Hy provide compile-time code processing similar to macros:

- **do-mac**: Shorthand for defining and immediately calling a macro with no arguments
- **eval-when-compile**: Evaluates code at compile-time but contributes no code to the final program
- **eval-and-compile**: Evaluates code at compile-time and also leaves the same code to be re-evaluated at run-time

These can be useful in various macro-related scenarios, especially when you need to execute code at compile-time to support macro expansion.

Sources: [docs/macros.rst:29-35](), [hy/core/result_macros.py:113-144]()

---

# Page: Reader Macros

# Reader Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/macros.rst](docs/macros.rst)
- [hy/core/macros.hy](hy/core/macros.hy)
- [hy/core/util.hy](hy/core/util.hy)
- [hy/reader/__init__.py](hy/reader/__init__.py)
- [hy/reader/exceptions.py](hy/reader/exceptions.py)
- [hy/reader/hy_reader.py](hy/reader/hy_reader.py)
- [hy/reader/reader.py](hy/reader/reader.py)
- [tests/native_tests/hy_eval.hy](tests/native_tests/hy_eval.hy)
- [tests/native_tests/hy_misc.hy](tests/native_tests/hy_misc.hy)
- [tests/native_tests/macros_first_class.hy](tests/native_tests/macros_first_class.hy)
- [tests/test_reader.py](tests/test_reader.py)

</details>



## Purpose and Scope

This page documents reader macros in Hy, which are a powerful metaprogramming feature that hooks directly into Hy's parser to extend the language syntax. Reader macros operate at parse-time (before regular macros) and allow for more fundamental syntactic extensions than regular macros. For information about regular macros, see [Regular Macros](#4.1).

## Reader Macros in the Compilation Pipeline

Reader macros act at the earliest stage of code processing, giving them unique capabilities to transform source code before it reaches the regular macro system.

**Reader Macros in Hy's Compilation Pipeline**
```mermaid
flowchart LR
    HySource["Hy Source Code"] --> Reader["HyReader"]
    Reader --> Models["Hy Models"]
    Models --> MacroSystem["Macro System"]
    MacroSystem --> HyASTCompiler["HyASTCompiler"]
    HyASTCompiler --> PyAST["Python AST"]
    
    ReaderMacros["Reader Macros"] --> Reader
    
    subgraph "Parse Time"
        Reader
        ReaderMacros
    end
    
    subgraph "Compile Time"
        Models
        MacroSystem
        HyASTCompiler
    end
```

Sources: [hy/reader/hy_reader.py:113-143](), [docs/macros.rst:166-170]()

## Defining Reader Macros

Reader macros are defined using the `defreader` macro, which sets up a reader macro at both compile-time and run-time:

```
(defreader name
  "Optional docstring"
  ;; Body that processes source text and returns a model)
```

Unlike regular macros, reader macros don't have a parameter list. Instead, they automatically receive two implicit parameters:
- `&reader`: The reader object providing parsing methods
- `&key`: The identifier used to invoke the reader macro

Reader macros must be defined in global scope and can only be used after they're defined, not in the same top-level form where they're defined.

Sources: [hy/core/macros.hy:53-81](), [docs/macros.rst:166-222]()

## Using Reader Macros

Reader macros are invoked with the hash sign `#` followed by the macro name:

```
#matrix [1 2 3
         4 5 6]
```

This would invoke a reader macro named `matrix` that might parse the following text as a matrix structure.

**Reader Macro Invocation Flow**
```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant HyReader as "HyReader"
    participant Dispatcher as "tag_dispatch method"
    participant ReaderMacroFn as "Reader Macro Function"
    
    Source->>HyReader: "#matrix [...]"
    HyReader->>Dispatcher: Encounter "#"
    Dispatcher->>Dispatcher: Read identifier "matrix"
    Dispatcher->>Dispatcher: Look up in reader_macros
    Dispatcher->>ReaderMacroFn: Call with &reader
    ReaderMacroFn->>HyReader: Use parse methods
    ReaderMacroFn-->>Dispatcher: Return model
    Dispatcher-->>HyReader: Return transformed model
    HyReader-->>Source: Continue parsing after consumed input
```

Sources: [hy/reader/hy_reader.py:359-381](), [docs/macros.rst:173-177]()

## The Reader Interface

Reader macros have access to a powerful set of methods via the `&reader` parameter:

| Method | Purpose |
|--------|---------|
| `.parse-one-form` | Parses a single form from the input |
| `.parse-forms-until` | Yields models until a specific character is seen |
| `.slurp-space` | Consumes whitespace |
| `.getc` | Gets the next character |
| `.peekc` | Peeks at the next character without consuming it |
| `.peek-and-getc` | Conditionally consumes the next character if it matches |
| `.read-ident` | Reads characters until hitting a delimiter |

These methods allow precise control over how reader macros parse text, enabling custom syntax extensions.

Sources: [hy/reader/hy_reader.py:204-264](), [hy/reader/reader.py:105-223]()

## Reader Macro Dispatch

When the Hy parser encounters a `#` character, the following process occurs:

1. The `tag_dispatch` method in `HyReader` is called
2. It reads the identifier following the `#` (e.g., `matrix` in `#matrix`)
3. It looks up the identifier in the `reader_macros` dictionary
4. If found, it calls the reader macro function with the reader object
5. The result is converted to a model (or None if the result is None)
6. The parser continues from where the reader macro left off

Sources: [hy/reader/hy_reader.py:359-381]()

## Examples

### Simple Example: No Input Reading

```
(defreader hi
  `(print "Hello."))

#hi #hi #hi  ; Expands to three (print "Hello.") expressions
```

This reader macro doesn't read any input; it just inserts a fixed expression.

### Basic Example: Reading One Form

```
(defreader do-twice
  (setv x (.parse-one-form &reader))
  `(do ~x ~x))

#do-twice (print "This line prints twice.")
; Expands to (do (print "This line prints twice.") (print "This line prints twice."))
```

This reader macro reads one form and generates code that executes it twice.

### Advanced Example: Custom Matrix Syntax

```
(defreader matrix
  (.slurp-space &reader)
  (setv start (.getc &reader))
  (assert (= start "["))
  (.slurp-space &reader)
  (setv out [[]])
  (while (not (.peek-and-getc &reader "]"))
    (cond
      (any (gfor c " \t" (.peek-and-getc &reader c)))
        None
      (.peek-and-getc &reader "\n")
        (.append out [])
      True
        (.append (get out -1) (.parse-one-form &reader))))
  (lfor line out :if line line))

(print #matrix [
    1 2 3
    4 5 6
    7 8 9])
; Expands to (print [[1 2 3] [4 5 6] [7 8 9]])
```

This example demonstrates a custom syntax for matrices where each row is on a new line.

Sources: [docs/macros.rst:173-210]()

## Internal Implementation

Reader macros are stored in the `_hy_reader_macros` dictionary, similar to how regular macros are stored in `_hy_macros`. When the `defreader` macro is used, it adds the reader macro to this dictionary:

1. At compile-time through `eval-when-compile` to make it available immediately for parsing
2. At run-time through `eval-and-compile` for when the module is imported by other code

The `HyReader` class handles reader macro dispatch through its `tag_dispatch` method, which processes the `#` character and calls the appropriate handler.

```mermaid
classDiagram
    class HyReader {
        +dict reader_macros
        +tag_dispatch(key)
        +parse_one_form()
        +slurp_space()
        +getc()
        +peekc()
    }
    
    class defreader {
        +define_reader_macro(key, body)
    }
    
    class Module {
        +dict _hy_reader_macros
    }
    
    defreader --> Module : adds to
    Module --> HyReader : accessed by
    HyReader --> Module : calls macros from
```

Sources: [hy/core/macros.hy:53-81](), [hy/reader/hy_reader.py:113-143](), [docs/macros.rst:230-267]()

## Comparison with Regular Macros

| Feature | Reader Macros | Regular Macros |
|---------|--------------|----------------|
| Invocation | Called with `#name` | Called like functions `(name args)` |
| Execution time | Parse-time | Compile-time |
| Input | Direct access to parser | Receives parsed models as arguments |
| Scope | Global only | Global, core, or local |
| Definition | `(defreader name body)` | `(defmacro name [params] body)` |
| Docstring position | After name | After parameter list |
| Common use | Extending syntax | Code transformation |
| Namespace | `_hy_reader_macros` | `_hy_macros` |
| Varieties | Only module-level | Core, global, and local |

Reader macros are more powerful but also more complex than regular macros. For most metaprogramming needs, regular macros are sufficient and easier to work with.

Sources: [docs/macros.rst:20-37](), [docs/macros.rst:165-222](), [docs/macros.rst:230-267]()

## Working with Reader Macros

### Getting Reader Macro Objects

You can retrieve a reader macro as a first-class object using `get-macro` with the `:reader` keyword:

```
(get-macro :reader macro-name)
```

Notice that the hash sign `#` is not included in the name.

Sources: [hy/core/macros.hy:84-110]()

### Importing Reader Macros

Reader macros can be imported from other modules using `require`:

```
(require some-module [my-reader-macro])
```

After requiring, you can use `#my-reader-macro` in your code.

### Limitations and Considerations

- Reader macros can't be used in the same top-level form that defines them
- They must be defined in global scope
- They can make code harder to read for those unfamiliar with your extensions
- Most problems can be solved with regular macros, which are simpler
- Use reader macros only when you need to fundamentally extend the language's syntax

Sources: [docs/macros.rst:36-44](), [docs/macros.rst:212-222]()

## Built-in Reader Macros

Hy provides several built-in reader macros:

| Reader Macro | Description |
|--------------|-------------|
| `#*` | Unpacks an iterable (equivalent to `*` in Python) |
| `#**` | Unpacks a mapping (equivalent to `**` in Python) |
| `#^` | Annotates a symbol (usually with a type) |
| `#_` | Discards the next form (compilation elision) |
| `#[...]` | Bracketed strings (multi-line strings with custom delimiters) |

Sources: [hy/reader/hy_reader.py:382-403](), [hy/reader/hy_reader.py:410-450]()

---

# Page: Core Macros

# Core Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [hy/core/macros.hy](hy/core/macros.hy)
- [hy/core/result_macros.py](hy/core/result_macros.py)
- [hy/macros.py](hy/macros.py)
- [tests/macros/test_macro_processor.py](tests/macros/test_macro_processor.py)
- [tests/native_tests/macros_local.hy](tests/native_tests/macros_local.hy)
- [tests/resources/local_req_example.hy](tests/resources/local_req_example.hy)

</details>



Core macros form the fundamental building blocks of the Hy language. They provide essential functionality that all Hy programs rely on, and are automatically imported into every Hy module (except within `hy.core` itself). Unlike regular macros that need to be explicitly imported with `require`, core macros are always available by their base names.

This page focuses on the system of core macros and their organization. For information about defining custom macros, see [Regular Macros](#4.1), and for extending the reader's syntax, see [Reader Macros](#4.2).

## Architecture of Core Macros

Core macros in Hy are divided into two primary categories based on their implementation approach:

1. **Traditional Macros**: Defined in `hy.core.macros` - These manipulate Hy code expressions and return Hy model trees
2. **Result Macros**: Defined in `hy.core.result_macros` - These return compiler `Result` objects or Python AST objects directly

```mermaid
graph TD
    subgraph "Core Macro System"
        direction LR
        trad["Traditional Core Macros<br>(hy.core.macros)"]
        result["Result Core Macros<br>(hy.core.result_macros)"]
    end
    
    subgraph "Compilation Process"
        parse["Parsing"] --> hyast["Hy AST"]
        hyast --> macro_exp["Macro Expansion"] --> python_ast["Python AST"]
        python_ast --> bytecode["Python Bytecode"]
    end
    
    trad --> macro_exp
    result --> python_ast
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class trad,result,parse,hyast,macro_exp,python_ast,bytecode plain;
```

Sources: [hy/macros.py:25-26](), [hy/core/result_macros.py:1-5](), [hy/core/macros.hy:1-3]()

### Loading Mechanism

Core macros are automatically loaded into each Hy module during compilation through the `load_macros` function. This function populates the module's `_hy_macros` and `_hy_reader_macros` dictionaries with all the core macros.

```mermaid
flowchart LR
    subgraph "Module Loading Process"
        mod["New Hy Module"] --> load["load_macros()"]
        load --> populated["Module with Core Macros"]
    end
    
    subgraph "Core Macro Sources"
        direction TB
        trad["hy.core.macros"]
        result["hy.core.result_macros"]
    end
    
    trad --> load
    result --> load
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class mod,load,populated,trad,result plain;
```

Sources: [hy/macros.py:284-304]()

## Categories of Core Macros

Core macros are logically organized into several functional categories, providing different aspects of the language's functionality:

| Category | Purpose | Example Macros |
|----------|---------|----------------|
| Fundamentals | Basic code structuring | `do`, `do-mac`, `eval-and-compile` |
| Quoting | Code-as-data manipulation | `quote`, `quasiquote`, `unquote` |
| Assignment | Variable binding | `setv`, `setx`, `let` |
| Control Flow | Conditionals and loops | `if`, `when`, `cond`, `while` |
| Comprehensions | Data structure generation | `for`, `lfor`, `dfor`, `gfor` |
| Exception Handling | Error management | `try`, `raise` |
| Context Management | Resource handling | `with` |
| Function Definition | Creating callable objects | `defn`, `fn` |

Sources: [docs/api.rst:13-19](), [docs/api.rst:21-920]()

### Traditional vs. Result Macros

The difference between traditional and result macros is crucial to understand:

```mermaid
flowchart LR
    subgraph "Traditional Core Macros"
        trad_input["Hy Expression"] --> trad_process["Transform to<br>Hy Model Tree"] --> trad_output["New Hy Expression"]
    end
    
    subgraph "Result Core Macros"
        res_input["Hy Expression"] --> res_process["Direct AST<br>Generation"] --> res_output["Python AST or<br>Result Object"]
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class trad_input,trad_process,trad_output,res_input,res_process,res_output plain;
```

Sources: [hy/core/result_macros.py:1-5](), [hy/macros.py:344-417]()

Result macros serve a special role similar to "special forms" in other Lisp dialects. They are the final compilation step for macros, converting Hy expressions directly to Python AST nodes. All traditional macros eventually expand to expressions that are handled by result macros.

## Key Core Macros by Category

### Fundamental Macros

The most fundamental core macros provide basic code organization and evaluation:

| Macro | Purpose |
|-------|---------|
| `do` | Group multiple expressions, returning the value of the last one |
| `do-mac` | Evaluate expressions at compile time, leaving the last value as code |
| `eval-and-compile` | Evaluate expressions at both compile time and run time |
| `eval-when-compile` | Evaluate expressions only at compile time |

Sources: [docs/api.rst:24-65](), [hy/core/result_macros.py:112-144]()

### Quoting Macros

Quoting macros allow for treating code as data, a key feature of Lisp languages:

```mermaid
flowchart TD
    subgraph "Quoting System"
        quote["quote (')"] --> literal["Treat code as literal data"]
        quasiquote["`quasiquote (`)"] --> template["Create code template"]
        unquote["unquote (~)"] --> inject["Inject values into template"]
        unquote_splice["unquote-splice (~@)"] --> splice["Splice sequence into template"]
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class quote,quasiquote,unquote,unquote_splice,literal,template,inject,splice plain;
```

Sources: [docs/api.rst:190-247](), [hy/core/result_macros.py:201-272]()

### Control Flow Macros

Control flow macros are essential for decision-making and iteration:

| Macro | Purpose |
|-------|---------|
| `if` | Conditional execution |
| `when` | Execute body forms if condition is true |
| `cond` | Multi-clause conditional (like if-elif-else) |
| `while` | Execute body forms repeatedly while condition is true |

The `when` and `cond` macros are traditional macros that expand to uses of `if`, which is a result macro.

```mermaid
flowchart TD
    subgraph "Control Flow Macros"
        direction TB
        when["when"] --> if_do["if + do"]
        cond["cond"] --> nested_if["nested if expressions"]
        if_do --> if["if (result macro)"]
        nested_if --> if
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class when,cond,if_do,nested_if,if plain;
```

Sources: [docs/api.rst:514-582](), [hy/core/macros.hy:6-51](), [hy/core/result_macros.py:721-787]()

### Notable Core Macros

#### The `cond` Macro

One of the most distinctive core macros is `cond`, providing a concise way to express multi-branch conditions:

```mermaid
flowchart LR
    subgraph "cond Macro Expansion"
        direction TB
        cond_expr["(cond
          condition1 result1
          condition2 result2
          condition3 result3)"] 
        
        if_nest["(if condition1
          result1
          (if condition2
            result2
            (if condition3
              result3
              None)))"]
    end
    
    cond_expr --> if_nest
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class cond_expr,if_nest plain;
```

Sources: [hy/core/macros.hy:6-40]()

#### The `let` Macro

The `let` macro creates lexically scoped local variables, providing a way to limit the scope of variable bindings:

```mermaid
flowchart TD
    subgraph "let Macro"
        let_expr["(let [x 1 y 2]
          (+ x y))"] --> scope["Create new lexical scope"]
        scope --> bindings["Bind variables in scope"]
        bindings --> eval["Evaluate body in scope"]
        eval --> cleanup["Clean up scope"]
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class let_expr,scope,bindings,eval,cleanup plain;
```

Sources: [docs/api.rst:283-342](), [hy/core/result_macros.py:504-516]()

## Extending and Interacting with Core Macros

### Core Macro Shadowing

When defining custom macros, there's a risk of shadowing (overriding) core macros. Hy provides a warning system to prevent accidental shadowing:

```mermaid
flowchart TD
    subgraph "Core Macro Shadowing"
        defm["defmacro my-macro"] --> check["Check if name is a core macro"]
        check -->|"Name is a core macro"| warn["Issue warning"]
        check -->|"Name is not a core macro"| safe["Define macro normally"]
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class defm,check,warn,safe plain;
```

This shadowing protection can be disabled with the `:warn-on-core-shadow` pragma.

Sources: [docs/api.rst:181-188](), [hy/core/result_macros.py:166-194]()

### Local vs. Global Macros

Core macros can be shadowed by local macros defined within a function or class:

```mermaid
flowchart LR
    subgraph "Macro Resolution Order"
        direction TB
        lookup["Macro Name Lookup"] --> local["Check Local Macros"]
        local -->|"Not found"| global["Check Global Macros"]
        global -->|"Not found"| core["Check Core Macros"]
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class lookup,local,global,core plain;
```

Sources: [hy/macros.py:381-396](), [tests/native_tests/macros_local.hy:8-72]()

## Core Macros in the Compilation Pipeline

Core macros play a central role in Hy's compilation process, translating Hy's Lisp-like syntax into Python's execution model:

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        direction LR
        source["Hy Source Code"] --> reader["HyReader"]
        reader --> hymodels["Hy Models"]
        hymodels --> macroexpand["Macro Expansion"]
        macroexpand --> result_macros["Result Macros"]
        result_macros --> py_ast["Python AST"]
        py_ast --> bytecode["Python Bytecode"]
    end
    
    subgraph "Core Macros' Role"
        direction TB
        trad_macros["Traditional Core Macros"] --> macroexpand
        res_macros["Result Core Macros"] --> result_macros
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class source,reader,hymodels,macroexpand,result_macros,py_ast,bytecode,trad_macros,res_macros plain;
```

Sources: [hy/macros.py:344-417](), [hy/core/result_macros.py:1-5]()

## Summary

Core macros are the essential building blocks of the Hy language, providing the fundamental functionality that all Hy programs rely on. They are split between traditional macros that manipulate Hy expressions and result macros that generate Python AST directly. Together, they bridge the gap between Hy's Lisp-like syntax and Python's execution model, enabling the unique blend of Lisp and Python that characterizes Hy.

By understanding the core macro system, Hy programmers can better leverage the language's power and extend it in ways that integrate naturally with the existing language features.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [hy/__init__.py](hy/__init__.py)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/completer.py](hy/completer.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [setup.py](setup.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/resources/bin/__init__.hy](tests/resources/bin/__init__.hy)
- [tests/test_bin.py](tests/test_bin.py)
- [tests/test_completer.py](tests/test_completer.py)

</details>



The Command-Line Interface (CLI) in Hy provides several tools to interact with the Hy language, execute Hy code, and integrate Hy with the broader Python ecosystem. This page documents the primary command-line tools (`hy`, `hyc`, and `hy2py`), their options, and usage patterns. For information about the REPL environment specifically, see [REPL Environment](#5.1).

## Command-Line Tools Overview

Hy provides three primary command-line tools:

| Tool | Purpose |
|------|---------|
| `hy` | Run Hy code interactively (REPL) or from files, similar to the `python` command |
| `hyc` | Compile Hy source files to Python bytecode (`.pyc` files) |
| `hy2py` | Convert Hy code to equivalent Python code |

These tools correspond to the entry points defined in the project's setup:

Sources: [setup.py:46-53]()

## Command Architecture

The following diagram illustrates the high-level architecture of Hy's command-line interface system:

```mermaid
flowchart TD
    subgraph "Entry Points"
        hy_main["hy_main()"]
        hyc_main["hyc_main()"]
        hy2py_main["hy2py_main()"]
    end
    
    subgraph "Argument Processing"
        cmdline_handler["cmdline_handler()"]
        run_command["run_command()"]
    end
    
    subgraph "Execution Paths"
        eval_string["eval_string path"]
        run_module["run_module path"]
        run_script_stdin["run_script_stdin path"]
        run_script_file["run_script_file path"]
        just_repl["just_repl path"]
    end
    
    subgraph "Core Components"
        reader["hy.reader.read_many()"]
        compiler["hy.compiler.hy_compile()"]
        eval["hy.compiler.hy_eval()"]
        repl["hy.repl.REPL"]
        importer["hy.importer.runhy"]
    end
    
    hy_main --> cmdline_handler
    cmdline_handler --> eval_string
    cmdline_handler --> run_module
    cmdline_handler --> run_script_stdin
    cmdline_handler --> run_script_file
    cmdline_handler --> just_repl
    
    eval_string --> run_command
    run_script_stdin --> run_command
    
    run_command --> reader
    run_command --> eval
    
    run_module --> importer
    run_script_file --> importer
    
    just_repl --> repl
    
    reader --> compiler
    compiler --> eval
    
    hyc_main --> py_compile["py_compile.compile()"]
    hy2py_main --> hy2py_worker["hy2py_worker()"]
    hy2py_worker --> reader
    hy2py_worker --> compiler
    hy2py_worker --> ast.unparse["ast.unparse()"]
```

Sources: [hy/cmdline.py:67-314](), [hy/cmdline.py:318-324](), [hy/cmdline.py:327-350](), [hy/cmdline.py:414-498]()

## The `hy` Command

The `hy` command is the main interface for executing Hy code, providing functionality similar to the Python interpreter.

### Usage Patterns

```mermaid
flowchart LR
    subgraph "Command Options"
        direction TB
        script["hy script.hy [args...]"]
        stdin["hy - [args...]"]
        command["hy -c 'code' [args...]"]
        module["hy -m module [args...]"]
        repl["hy"]
        interactive["hy -i [script/stdin/command]"]
    end
    
    script --> Script["Execute Hy script"]
    stdin --> StdinScript["Execute code from stdin"]
    command --> CommandExec["Execute one-line command"]
    module --> ModuleExec["Execute module as script"]
    repl --> REPL["Start interactive REPL"]
    interactive --> IREPL["Start REPL after execution"]

    classDef optionBox stroke-dasharray: 5 5;
    class "Command Options" optionBox;
```

Sources: [hy/cmdline.py:51-60](), [hy/cmdline.py:222-246]()

### Command-Line Options

The `hy` command supports the following options:

| Option | Description |
|--------|-------------|
| `-B` | Don't write `.py[co]` files on import |
| `-c CMD` | Execute the given command string |
| `-E` | Ignore Python environment variables (e.g., `PYTHONPATH`) |
| `-h`, `--help` | Show help message and exit |
| `-i` | Launch REPL after executing script |
| `-m MODULE` | Run a module as a script |
| `--repl-output-fn FN` | Function for printing REPL output |
| `--spy` | Print equivalent Python code before executing |
| `-u`, `--unbuffered` | Force stdout and stderr to be unbuffered |
| `-v`, `--version` | Print Hy version and exit |

Sources: [hy/cmdline.py:71-123]()

### Execution Process

When the `hy` command is invoked, it follows these steps:

1. Process command-line arguments to determine the execution mode
2. Set up the Python environment based on options
3. Execute the code through one of several paths:
   - Evaluate a command string
   - Run a module as a script
   - Execute code from stdin
   - Run a script file
   - Start the REPL

The command executes Hy code by parsing the input source into Hy model objects, expanding macros, compiling to Python AST, and finally executing the resulting bytecode.

Sources: [hy/cmdline.py:222-246](), [hy/cmdline.py:249-314]()

## The `hyc` Command

The `hyc` command compiles Hy source files to Python bytecode (`.pyc` files).

### Usage

```
hyc FILE [FILE ...]
```

### Options

| Option | Description |
|--------|-------------|
| `-h`, `--help` | Show help message and exit |
| `-v` | Print version and exit |

### Compilation Process

```mermaid
flowchart LR
    hyc_main["hyc_main()"] --> ArgumentParsing["Parse arguments"]
    ArgumentParsing --> FileLoop["Process each file"]
    FileLoop --> set_path["Set sys.path"]
    set_path --> py_compile["py_compile.compile()"]
    py_compile --> BytecodeFile[".pyc file"]
```

The compilation process leverages Python's standard `py_compile` module to generate bytecode files from Hy source files. The resulting `.pyc` files can be imported directly by Python without requiring Hy's runtime.

Sources: [hy/cmdline.py:327-350]()

## The `hy2py` Command

The `hy2py` command converts Hy code to equivalent Python code, which can be useful for:
- Learning how Hy code translates to Python
- Generating Python code from Hy source for environments without Hy
- Debugging complex Hy constructs

### Usage

```
hy2py [options] [-m MODULE | FILE | -]
```

### Options

| Option | Description |
|--------|-------------|
| `-m MODULE` | Convert a Hy module (or all files in a module) |
| `FILE` | Convert a Hy source file |
| `-` | Read Hy from stdin |
| `--with-source`, `-s` | Show the parsed source structure |
| `--with-ast`, `-a` | Show the generated AST |
| `--without-python`, `-np` | Do not show the Python code |
| `--output`, `-o` | Specify output file/directory |

### Conversion Process

```mermaid
flowchart TD
    hy2py_main["hy2py_main()"] --> ArgumentParsing["Parse arguments"]
    ArgumentParsing --> InputSource{"Input source?"}
    
    InputSource -->|"Stdin"| ReadStdin["Read from stdin"]
    InputSource -->|"Module"| LoadModule["Load module"]
    InputSource -->|"File"| ReadFile["Read from file"]
    
    ReadStdin --> hy2py_worker["hy2py_worker()"]
    LoadModule --> CheckDirectory{"Is directory?"}
    CheckDirectory -->|"Yes"| RecursiveProcess["Process recursively"]
    CheckDirectory -->|"No"| hy2py_worker
    ReadFile --> hy2py_worker
    
    RecursiveProcess --> ProcessEachFile["Process each .hy file"]
    ProcessEachFile --> hy2py_worker
    
    hy2py_worker --> ReadSource["Read source"]
    ReadSource --> HyReader["hy.reader.read_many()"]
    HyReader --> HyTree["Hy syntax tree"]
    HyTree --> ShowSource{"Show source?"}
    
    ShowSource -->|"Yes"| PrintSource["Print source"]
    ShowSource -->|"No"| SkipSource["Skip"]
    
    PrintSource --> HyCompiler["hy.compiler.hy_compile()"]
    SkipSource --> HyCompiler
    
    HyCompiler --> PythonAST["Python AST"]
    PythonAST --> ShowAST{"Show AST?"}
    
    ShowAST -->|"Yes"| PrintAST["Print AST"]
    ShowAST -->|"No"| SkipAST["Skip"]
    
    PrintAST --> ShowPython{"Show Python?"}
    SkipAST --> ShowPython
    
    ShowPython -->|"Yes"| PrintPython["Print Python code"]
    ShowPython -->|"No"| End["End"]
    
    PrintPython --> End
```

The conversion process involves:
1. Reading Hy source code
2. Parsing it into Hy model objects
3. Compiling to Python AST
4. Converting the AST to Python source code

Sources: [hy/cmdline.py:353-498]()

## Error Handling and Output

Hy provides specialized error handling to make debugging easier for users, particularly by filtering out internal implementation details from error messages.

### Error Filtering System

```mermaid
flowchart TD
    subgraph "Error Processing"
        UserCode["User Hy Code"] --> Error["Runtime Error"]
        Error --> filtered_hy_exceptions["filtered_hy_exceptions context"]
        filtered_hy_exceptions --> hy_exc_handler["hy_exc_handler()"]
        hy_exc_handler --> hy_exc_filter["hy_exc_filter()"]
        
        hy_exc_filter --> FilteredFrames["Filter internal frames"]
        FilteredFrames --> FormattedOutput["Formatted user-friendly output"]
    end
    
    subgraph "Environment Controls"
        HY_SHOW_INTERNAL_ERRORS["HY_SHOW_INTERNAL_ERRORS"] --> ShowInternal{"Show internal frames?"}
        ShowInternal -->|"Yes"| FullTraceback["Full traceback"]
        ShowInternal -->|"No"| hy_exc_filter
    end
    
    FullTraceback --> UserOutput["User output"]
    FormattedOutput --> UserOutput
```

The error handling system in Hy removes internal implementation details from error messages to provide clearer feedback to users. This behavior can be controlled with the `HY_SHOW_INTERNAL_ERRORS` environment variable.

Sources: [hy/errors.py:243-300]()

## Environment Variables

Hy's command-line behavior can be customized through several environment variables:

| Variable | Purpose |
|----------|---------|
| `PYTHONDONTWRITEBYTECODE` | Prevent writing `.pyc` files (same as `-B`) |
| `PYTHONUNBUFFERED` | Force streams to be unbuffered (same as `-u`) |
| `HY_SHOW_INTERNAL_ERRORS` | Show internal frames in error tracebacks |
| `HY_HISTORY` | Specify the location of the REPL history file |
| `HYSTARTUP` | Specify a Hy script to run when starting the REPL |

Sources: [hy/errors.py:11](), [hy/completer.py:122](), [NEWS.rst:54-55]()

## Integration with Python's Import System

Hy integrates with Python's import system to enable seamless importing of Hy modules from both Hy and Python code.

```mermaid
flowchart TD
    subgraph "Import System Integration"
        ImportMechanism["Python Import Mechanism"] --> ExtendedSuffixes["Add .hy to SOURCE_SUFFIXES"]
        ExtendedSuffixes --> HySourceToCode["Override source_to_code"]
        HySourceToCode --> HyImport["Import .hy file"]
        
        HyImport --> CheckExtension{"Is .hy file?"}
        CheckExtension -->|"Yes"| ReadHySource["Read Hy source"]
        CheckExtension -->|"No"| PythonImport["Standard Python import"]
        
        ReadHySource --> CompileHy["Compile Hy to Python"]
        CompileHy --> ExecuteCode["Execute code"]
        PythonImport --> ExecuteCode
    end
    
    subgraph "CLI Integration"
        RunModule["hy -m module"] --> ImportSystem["Python Import System"]
        ImportSystem --> ExtendedSuffixes
    end
```

The import system modifications allow Hy files to be imported directly by Python code, which is essential for the `-m` option of the `hy` command to work properly with Hy modules.

Sources: [hy/importer.py:105-176]()

## Example Command Usage

Here are some common usage examples for each command:

### Using the `hy` Command

```
# Start the REPL
hy

# Execute a Hy file
hy script.hy

# Execute a Hy file with arguments
hy script.hy arg1 arg2

# Execute a Hy module
hy -m module.name

# Execute a one-liner
hy -c '(print "Hello, world!")'

# Run a script and then enter REPL
hy -i script.hy

# Run with Python code spy mode
hy --spy -c '(+ 1 2 3)'
```

### Using the `hyc` Command

```
# Compile a single Hy file
hyc script.hy

# Compile multiple Hy files
hyc script1.hy script2.hy
```

### Using the `hy2py` Command

```
# Convert a Hy file to Python
hy2py script.hy

# Convert a Hy module to Python
hy2py -m module.name

# Show AST along with Python code
hy2py -a script.hy

# Output to a specific file
hy2py script.hy -o output.py

# Convert an entire module recursively
hy2py -m module.name -o output_dir
```

Sources: [tests/test_bin.py:54-186](), [tests/test_bin.py:190-205](), [tests/test_bin.py:553-597]()

---

# Page: REPL Environment

# REPL Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [hy/__init__.py](hy/__init__.py)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/completer.py](hy/completer.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [hy/repl.py](hy/repl.py)
- [setup.py](setup.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/native_tests/macros.hy](tests/native_tests/macros.hy)
- [tests/native_tests/repl.hy](tests/native_tests/repl.hy)
- [tests/resources/macro_with_require.hy](tests/resources/macro_with_require.hy)
- [tests/resources/macros.hy](tests/resources/macros.hy)
- [tests/test_bin.py](tests/test_bin.py)
- [tests/test_completer.py](tests/test_completer.py)

</details>



This page describes the REPL (Read-Eval-Print Loop) environment in Hy, which provides an interactive shell for writing and evaluating Hy code. The REPL is a crucial component of the Hy language, allowing users to write, test, and experiment with Hy code interactively.

For information about other command-line tools like `hyc` and `hy2py`, see [Compiler Tools](#5.2). For details on how Hy interoperates with Python, see [Python Interoperability](#5.3).

## Architecture

The Hy REPL is implemented as a Python class that inherits from `code.InteractiveConsole` in Python's standard library. It reads input from the user, compiles it into Python bytecode, evaluates the bytecode, and prints the result.

### REPL Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"Inputs Hy code"| REPL["REPL class (hy.repl)"]
    REPL -->|"runsource() method"| HyCompile["HyCompile class"]
    HyCompile -->|"Uses"| HyReader["HyReader class"]
    HyReader -->|"read_many() function"| HyAST["Hy AST"]
    HyCompile -->|"hy_compile() function"| AST["Python AST"]
    AST -->|"eval() function"| Python["Python Interpreter"]
    Python -->|"Returns result"| REPL
    REPL -->|"output_fn() function"| User
```

Sources: [hy/repl.py:209-442](), [hy/repl.py:87-188]()

### Key Components

The REPL environment consists of several key components:

- **REPL class**: The main class that provides the interactive shell functionality. It inherits from `code.InteractiveConsole` and overrides methods like `runsource`, `runcode`, and `run` to handle Hy code.

- **HyCompile class**: A class that compiles Hy code into Python bytecode. It takes Hy source code, parses it into Hy AST using the `read_many` function, and then compiles it into Python AST using the `hy_compile` function.

- **HyCommandCompiler class**: A class that wraps `HyCompile` and handles command compilation in the REPL. It's responsible for processing input and handling incomplete expressions (like multi-line input).

- **Completer class**: A class that provides tab completion for Hy symbols and attributes, enhancing the interactive experience.

Here's a diagram showing the relationships between these components:

```mermaid
graph LR
    REPL["REPL class (hy.repl)"] -->|"Uses"| HyCompile["HyCompile class"]
    REPL -->|"Uses"| HyCommandCompiler["HyCommandCompiler class"]
    REPL -->|"Uses"| Completer["Completer class (hy.completer)"]
    HyCompile -->|"Uses"| HyReader["HyReader class"]
    HyCompile -->|"Uses"| HyASTCompiler["HyASTCompiler class"]
    HyCommandCompiler -->|"Uses"| HyCompile
    Completer -->|"complete() method"| TabCompletion["Tab Completion"]
```

Sources: [hy/repl.py:209-442](), [hy/repl.py:87-188](), [hy/repl.py:191-207](), [hy/completer.py:41-98]()

### REPL Process

The Read-Eval-Print Loop process in the Hy REPL follows these steps:

1. **Read**: The REPL reads input from the user using the `runsource` method, which passes it to the compiler.
2. **Eval**: The compiled code is evaluated using the `runcode` method.
3. **Print**: The result is stored in `last_value` and printed using the specified output function.
4. **Loop**: The REPL then goes back to step 1 and waits for more input.

Here's a sequence diagram showing the detailed process:

```mermaid
sequenceDiagram
    participant User as "User"
    participant REPL as "REPL.run()"
    participant RunSource as "REPL.runsource()"
    participant HyCompile as "HyCompile.__call__()"
    participant ReadMany as "read_many()"
    participant HyCompileFunc as "hy_compile()"
    participant RunCode as "REPL.runcode()"
    participant Eval as "eval()"

    User->>REPL: "Input Hy code"
    REPL->>RunSource: "Process input"
    RunSource->>HyCompile: "Compile code"
    HyCompile->>ReadMany: "Parse code"
    ReadMany-->>HyCompile: "Return Hy AST"
    HyCompile->>HyCompileFunc: "Compile to Python AST"
    HyCompileFunc-->>HyCompile: "Return Python AST"
    HyCompile-->>RunSource: "Return compiled code"
    RunSource->>RunCode: "Evaluate code"
    RunCode->>Eval: "Evaluate Python code"
    Eval-->>RunCode: "Return result"
    RunCode-->>RunSource: "Store result"
    RunSource->>REPL: "Output result"
    REPL->>User: "Display result"
```

Sources: [hy/repl.py:356-368](), [hy/repl.py:369-399](), [hy/repl.py:401-431]()

## Usage

### Basic Usage

The REPL is started when you run the `hy` command without specifying a file to execute, or with the `-i` option to enter interactive mode after executing a file or command:

```
$ hy
=> (+ 1 2)
3
=> 
```

You can also use the `-i` option to enter interactive mode after executing a file or command:

```
$ hy -i file.hy
=> 
```

The REPL provides a prompt (`=>`) where you can input Hy code. When you press Enter, the code is evaluated and the result is displayed.

Sources: [hy/cmdline.py:67-314]()

### Command-line Options

The REPL can be customized with several command-line options:

| Option | Description |
|--------|-------------|
| `-i` | Launch REPL after running script; forces a prompt even if stdin does not appear to be a terminal |
| `--repl-output-fn` | Function for printing REPL output (e.g., repr) |
| `--spy` | Print equivalent Python code before executing |

For example, you can use the `--spy` option to see the Python equivalent of your Hy code:

```
$ hy --spy
=> (+ 1 2)
1 + 2
------------------------------
3
=> 
```

Sources: [hy/cmdline.py:94-113]()

## Features

### Tab Completion

The REPL provides tab completion for Hy symbols and attributes. You can press Tab to complete a symbol or attribute:

```
$ hy
=> (import os)
=> os.pa<TAB>
=> os.path.
```

Tab completion is implemented using the `Completer` class from `hy/completer.py`, which handles both Hy symbols and Python attributes.

Sources: [hy/completer.py:41-98]()

### History

The REPL keeps track of command history, which you can access using the up and down arrow keys. History is persisted across REPL sessions in a file specified by the `HY_HISTORY` environment variable, or in `~/.hy-history` by default.

Sources: [hy/completer.py:101-151]()

### Special Variables

The REPL provides several special variables:

| Variable | Description |
|----------|-------------|
| `*1` | Result of the last expression |
| `*2` | Result of the second-to-last expression |
| `*3` | Result of the third-to-last expression |
| `*e` | Last exception |

These variables make it easier to work with previous results and debug errors:

```
$ hy
=> (+ 1 2)
3
=> (+ *1 4)
7
=> 
```

Sources: [hy/repl.py:302-303](), [hy/repl.py:344]()

### Error Handling

The REPL provides detailed error messages for syntax errors and exceptions, making it easier to understand what went wrong. When an error occurs, the REPL displays a traceback with the error location and message:

```
$ hy
=> (/ 1 0)
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
ZeroDivisionError: division by zero
=> *e
ZeroDivisionError('division by zero')
=> 
```

Sources: [hy/repl.py:346-354]()

### Spy Mode

The REPL can show the Python equivalent of Hy code before executing it, which can be helpful for understanding how Hy code is translated to Python. Spy mode is enabled with the `--spy` option or by setting `repl-spy` in the startup script:

```
$ hy --spy
=> (+ 1 2)
1 + 2
------------------------------
3
=> 
```

Sources: [hy/repl.py:315-329]()

## Customization

### Custom Output Function

The REPL allows you to specify a custom function to format the output of expressions. This can be done with the `--repl-output-fn` option or by setting `repl-output-fn` in the startup script:

```
$ hy --repl-output-fn repr
=> [1 2 3]
[1, 2, 3]
=> 
```

Sources: [hy/repl.py:290-299]()

### Startup Script

The REPL can load a startup script when it starts. The startup script is specified by the `HYSTARTUP` environment variable, and can define variables and functions that are available in the REPL:

```
$ export HYSTARTUP=~/.hystartup
$ cat ~/.hystartup
(setv repl-spy True)
(setv repl-output-fn repr)
$ hy
=> [1 2 3]
[1] + [2] + [3]
------------------------------
[1, 2, 3]
=> 
```

The startup script can define the following variables to customize the REPL:

| Variable | Description |
|----------|-------------|
| `repl-spy` | Whether to print the Python equivalent of Hy code before executing it |
| `repl-output-fn` | Function to format the output |
| `repl-ps1` | Primary prompt (default: "=> ") |
| `repl-ps2` | Secondary prompt (default: "... ") |

Here's a diagram showing the customization options:

```mermaid
graph TD
    User["User"] -->|"Sets"| HYSTARTUP["HYSTARTUP environment variable"]
    HYSTARTUP -->|"Defines"| replspy["repl-spy variable"]
    HYSTARTUP -->|"Defines"| reploutputfn["repl-output-fn variable"]
    HYSTARTUP -->|"Defines"| replps1["repl-ps1 variable"]
    HYSTARTUP -->|"Defines"| replps2["repl-ps2 variable"]
    CommandLine["Command Line"] -->|"--spy"| SpyMode["Spy Mode"]
    CommandLine -->|"--repl-output-fn"| OutputFormat["Output Format"]
    replspy -->|"Controls"| SpyMode
    reploutputfn -->|"Controls"| OutputFormat
    replps1 -->|"Controls"| Prompt1["Primary Prompt (=>)"]
    replps2 -->|"Controls"| Prompt2["Secondary Prompt (...)"]
```

Sources: [hy/repl.py:247-272](), [NEWS.rst:54-55]()

### Custom Prompt

The REPL allows you to customize the prompts used in the interactive shell. The primary prompt (default: `=> `) is used for new expressions, and the secondary prompt (default: `... `) is used for continuation lines:

```
$ export HYSTARTUP=~/.hystartup
$ cat ~/.hystartup
(setv repl-ps1 "hy> ")
(setv repl-ps2 "... ")
$ hy
hy> (+ 1
... 2)
3
hy> 
```

Sources: [hy/repl.py:261-262]()

## Integration with Python

The REPL integrates with Python by compiling Hy code into Python AST, which is then executed by the Python interpreter. This allows Hy code to interoperate with Python code and use Python libraries:

```
$ hy
=> (import math)
=> (math.sqrt 16)
4.0
=> 
```

The compilation process is handled by the `HyCompile` class, which uses the `read_many` function to parse Hy code into Hy AST, and the `hy_compile` function to compile the Hy AST into Python AST:

```mermaid
graph TD
    HyCode["Hy Code"] -->|"read_many()"| HyAST["Hy AST"]
    HyAST -->|"hy_compile()"| PythonAST["Python AST"]
    PythonAST -->|"eval()"| Result["Result"]
```

Sources: [hy/repl.py:129-188]()

The integration with Python's AST allows Hy code to seamlessly call Python libraries and be called from Python, making Hy a practical language for projects that need to interoperate with Python's ecosystem.

---

# Page: Compiler Tools

# Compiler Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/compat.py](hy/compat.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/native_tests/import.hy](tests/native_tests/import.hy)
- [tests/native_tests/other.hy](tests/native_tests/other.hy)
- [tests/native_tests/unpack.hy](tests/native_tests/unpack.hy)
- [tests/resources/__init__.py](tests/resources/__init__.py)
- [tests/resources/pydemo.hy](tests/resources/pydemo.hy)
- [tests/test_bin.py](tests/test_bin.py)
- [tests/test_hy2py.py](tests/test_hy2py.py)

</details>



Hy provides two main command-line tools for compilation and conversion: `hyc` and `hy2py`. These tools serve as essential bridges between Hy code and the Python ecosystem. While the [Compilation Pipeline](#2.1) page explains how Hy code is transformed internally, this page focuses specifically on the command-line utilities that enable bytecode compilation and Python source code conversion.

## Overview of Compiler Tools

Hy's compiler tools fulfill two primary functions:

- **hyc**: Compiles Hy source files directly to Python bytecode (`.pyc` files)
- **hy2py**: Converts Hy source code to equivalent Python source code (`.py` files)

Both tools leverage Hy's compilation pipeline but with different output targets.

```mermaid
graph TD
    hySource["Hy Source Code (.hy)"]
    pyBytecode["Python Bytecode (.pyc)"]
    pySource["Python Source Code (.py)"]
    
    hySource --> hyc["hyc"]
    hyc --> pyBytecode
    
    hySource --> hy2py["hy2py"]
    hy2py --> pySource
    
    pySource --> pythonCompiler["Python Compiler"]
    pythonCompiler --> pyBytecode
    
    pyBytecode --> pythonInterpreter["Python Interpreter"]
```

Sources: `hy/cmdline.py`, `tests/test_bin.py`

## The 'hyc' Command

The `hyc` command compiles Hy source files to Python bytecode. It utilizes Python's `py_compile.compile` function to generate bytecode files, which are stored in the `__pycache__` directory following Python's standard conventions.

### Usage

```
hyc [options] FILE [FILE ...]
```

### Options

- `-v, --version`: Show the Hy version number and exit

### Implementation

The `hyc_main` function [hy/cmdline.py:327-350]() is the entry point for the `hyc` command. For each input file, it:

1. Sets the Python path to include the file's directory
2. Calls `py_compile.compile` to compile the file to bytecode
3. Outputs the compilation path to stderr

### Example

```
hyc myfile.hy
```

This command compiles `myfile.hy` to bytecode and stores it in the `__pycache__` directory. The output shows:

```
Compiling 'myfile.hy' --> '/path/to/__pycache__/myfile.cpython-XX.pyc'
```

Sources: `hy/cmdline.py:327-350`, `tests/test_bin.py:191-204`

## The 'hy2py' Command

The `hy2py` command converts Hy source code to equivalent Python source code. It reads Hy code, compiles it to a Python Abstract Syntax Tree (AST), and then outputs the corresponding Python code using `ast.unparse`.

### Usage

```
hy2py [options] [-m MODULE | FILE | -]
```

### Options

- `-m MODULE`: Convert a Hy module (or all files in module)
- `-`: Read Hy code from stdin
- `--with-source, -s`: Show the parsed source structure
- `--with-ast, -a`: Show the generated AST
- `--without-python, -np`: Do not show the Python code generated from the AST
- `--output, -o`: Specify output file or directory

### Implementation

The main functionality is split between two functions:

- `hy2py_main` [hy/cmdline.py:414-498]() parses command-line arguments and dispatches to the worker function
- `hy2py_worker` [hy/cmdline.py:353-411]() performs the actual conversion:
  1. Reads Hy code from a file, module, or stdin
  2. Compiles the Hy code to a Python AST using `hy_compile`
  3. Optionally displays the source structure and AST
  4. Unparses the AST to Python code using `ast.unparse`
  5. Outputs the result to stdout or the specified file

### Key Features

#### Module Conversion

The `-m` option allows converting a specific Hy module, useful for converting individual modules with dependencies.

#### Recursive Mode

When used with both `-m` and `--output` options, `hy2py` can recursively convert all Hy files in a module directory, maintaining the original directory structure in the output. This is implemented in the `hy2py_main` function, which walks through the module directory to find all `.hy` files.

### Examples

**Convert a single file:**
```
hy2py myfile.hy > myfile.py
```

**Convert a module recursively:**
```
hy2py -m mymodule --output mymodule_py
```

**Convert Hy code from stdin:**
```
echo '(print "Hello, World!")' | hy2py
```

Sources: `hy/cmdline.py:353-498`, `tests/test_bin.py:553-597`, `tests/test_hy2py.py`

## Internal Processing Pipeline

Both `hyc` and `hy2py` operate within Hy's compilation pipeline. This diagram illustrates how they integrate with key internal components:

```mermaid
graph TD
    hycCmd["hyc command"]
    hy2pyCmd["hy2py command"]
    hyFileNode["Hy File (.hy)"]
    hyModuleNode["Hy Module"]
    hyStringNode["Hy String"]
    
    readManyFunc["read_many function"]
    hyCompileFunc["hy_compile function"]
    pythonASTNode["Python AST"]
    pyCompileFunc["py_compile.compile"]
    astUnparseFunc["ast.unparse"]
    
    hycCmd --> hycMain["hyc_main"]
    hycMain --> pyCompileFunc
    
    hy2pyCmd --> hy2pyMain["hy2py_main"]
    hy2pyMain --> hy2pyWorker["hy2py_worker"]
    
    hyFileNode --> readManyFunc
    hyModuleNode --> readManyFunc
    hyStringNode --> readManyFunc
    
    readManyFunc --> hyCompileFunc
    hyCompileFunc --> pythonASTNode
    
    pythonASTNode --> pyCompileFunc
    pythonASTNode --> astUnparseFunc
    
    pyCompileFunc --> pycFileNode["Python Bytecode (.pyc)"]
    astUnparseFunc --> pyFileNode["Python Source (.py)"]
```

Sources: `hy/cmdline.py`, `hy/compiler.py`, `hy/importer.py`

## Common Use Cases

### Precompiling Hy Modules

For applications where startup performance is critical, `hyc` can be used to precompile Hy modules to bytecode, eliminating parsing and compilation overhead during runtime. This is particularly valuable for:

- Deployed applications where fast startup is important
- Larger codebases with many Hy modules
- Server environments where cold start times should be minimized

### Converting Hy Code to Python

The `hy2py` tool enables several important workflows:

1. **Python Interoperability**: Convert Hy code for sharing with Python developers or for use with Python-specific tools
2. **Learning Tool**: Understand how specific Hy constructs translate to Python
3. **Documentation**: Generate human-readable Python equivalents for Hy code
4. **Integration with Python Tools**: Use Python-oriented tools like linters, code coverage analyzers, or documentation generators that don't directly support Hy

### Debugging and Analysis

Both tools can help debug or analyze Hy code:

- `hy2py --with-ast` shows the generated Python AST, useful for understanding how Hy code is compiled
- `hy2py --with-source` displays the parsed Hy source structure, helpful for troubleshooting macro expansions

Sources: `hy/cmdline.py`, `tests/test_bin.py`, `tests/test_hy2py.py`

---

# Page: Python Interoperability

# Python Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NEWS.rst](NEWS.rst)
- [hy/__init__.py](hy/__init__.py)
- [hy/cmdline.py](hy/cmdline.py)
- [hy/compat.py](hy/compat.py)
- [hy/completer.py](hy/completer.py)
- [hy/errors.py](hy/errors.py)
- [hy/importer.py](hy/importer.py)
- [setup.py](setup.py)
- [tests/importer/test_importer.py](tests/importer/test_importer.py)
- [tests/native_tests/import.hy](tests/native_tests/import.hy)
- [tests/native_tests/other.hy](tests/native_tests/other.hy)
- [tests/native_tests/unpack.hy](tests/native_tests/unpack.hy)
- [tests/resources/__init__.py](tests/resources/__init__.py)
- [tests/resources/pydemo.hy](tests/resources/pydemo.hy)
- [tests/test_bin.py](tests/test_bin.py)
- [tests/test_completer.py](tests/test_completer.py)
- [tests/test_hy2py.py](tests/test_hy2py.py)

</details>



This page documents how Hy interoperates with Python's ecosystem, including the import system, module integration, and tools for working with Python code from Hy. Since Hy compiles to Python's Abstract Syntax Tree (AST), it integrates smoothly with Python's module system and libraries. For information about how Hy symbols are converted to Python identifiers, see [Symbol Mangling](#2.3).

## Import System Architecture

Hy extends Python's import machinery to handle `.hy` files, allowing Python code to import Hy modules and vice versa. This is implemented by modifying Python's import hooks and providing custom loaders.

Hy Import System Overview

```mermaid
flowchart TD
    PyImportSystem["Python Import System"]
    HySourceHandler["Hy Source Handler"]
    HyLoader["HyLoader"]
    ZipImportHook["ZIP Import Hook"]
    
    PyImportSystem --> HySourceHandler
    PyImportSystem --> HyLoader
    PyImportSystem --> ZipImportHook
    
    HySourceHandler --> HyCompile["hy_compile"]
    HyLoader --> HyCompile
    ZipImportHook --> HyCompile
    
    HyCompile --> AST["Python AST"]
    AST --> PyBytecode["Python Bytecode"]
    PyBytecode --> Module["Python Module"]
```

Sources: [hy/importer.py:105-128](), [hy/importer.py:162-163]()

Hy modifies Python's import system by:

1. Adding `.hy` to Python's recognized source suffixes
2. Overriding Python's source file compilation mechanism to handle Hy source code
3. Extending ZIP import functionality to support Hy files in ZIP archives

## Importing Python from Hy

Hy provides multiple ways to import and use Python modules, supporting different styles of imports with Lisp-like syntax.

### Basic Import Syntax

Hy's import syntax is designed to mirror Python's while using Lisp-style expressions:

```
(import module-name)                    ; import module_name
(import module.submodule)               ; import module.submodule
(import module [name1 name2])           ; from module import name1, name2
(import module [name1 :as alias1])      ; from module import name1 as alias1
(import module :as alias)               ; import module as alias
(import module *)                       ; from module import *
```

Sources: [tests/native_tests/import.hy:39-45]()

### The `hy.I` Utility

For advanced import scenarios, especially in macros, Hy provides the `hy.I` utility that offers syntactic sugar for imports without bringing names into scope:

Import Pattern Flow with hy.I

```mermaid
flowchart LR
    HyCode["Hy Code"] -- "(hy.I.math.sqrt 2)" --> SyntacticSugar["Syntactic Sugar"]
    SyntacticSugar -- "Import Resolution" --> ImportModule["importlib.import_module"]
    ImportModule -- "Module Loaded" --> ModuleAccess["Access Module Attribute"]
    ModuleAccess -- "Function Called" --> Result["Result: sqrt(2)"]
```

Sources: [hy/__init__.py:21-31]()

`hy.I` can be used in several ways:

1. Attribute-style access: `(hy.I.math.sqrt 2)` imports `math` and calls `sqrt(2)`
2. Function-style access: `(hy.I "math")` imports the module named by the string
3. Path-style access: `(hy.I.os/path.basename "/file")` for modules with dots in names

The advantage of `hy.I` is that it doesn't bring any names into the current scope, avoiding namespace pollution. This is especially useful in macros.

## Importing Hy from Python

Python code can seamlessly import Hy modules using standard Python import syntax. Hy's import hooks intercept imports of `.hy` files, compile them to Python AST, and create Python modules.

Hy-to-Python Import Process

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant ImportLib as "Python ImportLib"
    participant HyImporter as "Hy Importer"
    participant HyReader as "Hy Reader"
    participant HyCompiler as "Hy Compiler"
    
    PyCode->>ImportLib: import hy_module
    ImportLib->>HyImporter: Find .hy file
    HyImporter->>HyReader: Read Hy source
    HyReader->>HyCompiler: Parse into Hy models
    HyCompiler->>ImportLib: Compile to Python AST
    ImportLib->>PyCode: Return Python module
```

Sources: [hy/importer.py:62-77](), [hy/importer.py:116-125]()

When Python code imports a Hy module:

1. Python's import machinery looks for the module
2. Hy's custom source handler detects `.hy` files
3. The Hy source is read and parsed into Hy models
4. Hy models are compiled to Python AST
5. A Python module is created and returned to the importer

This process is transparent to Python code - it simply imports the module as normal, with no special handling required.

## Module System Integration

Hy integrates with Python's module system to allow cross-language imports and functionality.

### Relative Imports

Hy supports relative imports using the same dot notation as Python:

```
(import ..resources [tlib])    ; from ..resources import tlib
(import . [sibling-module])    ; from . import sibling_module
```

Sources: [tests/native_tests/import.hy:48-53](), [tests/native_tests/import.hy:117-124]()

### Module Execution

When a Hy module is executed, it behaves like a Python module, with `__name__`, `__file__`, and other standard module attributes set appropriately. This allows Hy modules to be used as entry points with `python -m` or `hy -m`.

```python
# Python code can import Hy modules
import hy_module
hy_module.some_function()
```

Sources: [tests/importer/test_importer.py:17-25]()

## Command-line Integration

Hy's command-line tools provide ways to interact with Python modules and execute Hy code.

### Running Python Modules with Hy

The `hy -m` command runs a Python module similarly to `python -m`:

```
hy -m module_name [args...]
```

Sources: [hy/cmdline.py:256-261]()

This allows Python modules to be run in an environment where Hy's import hooks are active, enabling the Python code to import Hy modules.

### Converting Hy to Python

The `hy2py` command converts Hy code to equivalent Python code:

```
hy2py [options] [-m MODULE | FILE | -]
```

Sources: [hy/cmdline.py:413-498]()

This is useful for understanding how Hy code translates to Python or for interoperating with Python-only tools.

## ZIP Archive Support

Hy extends Python's zipimport mechanism to support importing `.hy` files from ZIP archives.

ZIP Import Process

```mermaid
flowchart TD
    ZipFile["ZIP Archive"] --> ZipImporter["Python zipimport"]
    ZipImporter --> HySourceHandler["Hy Source Handler"]
    ZipImporter --> PySourceHandler["Python Source Handler"]
    
    HySourceHandler --> HyCompile["Compile Hy Code"]
    PySourceHandler --> PyCompile["Compile Python Code"]
    
    HyCompile --> PyModule["Python Module"]
    PyCompile --> PyModule
```

Sources: [hy/importer.py:131-150](), [tests/importer/test_importer.py:277-290]()

This feature allows developers to package Hy code in ZIP archives (including egg and wheel files) and import it like any other Python module.

## Common Interoperability Issues and Solutions

### Symbol Mangling Awareness

Hy symbols can contain characters not valid in Python identifiers, requiring mangling. When accessing Hy symbols from Python code, you'll need to use the mangled names or use helper functions:

```python
# Python accessing Hy symbol 'my-variable'
import hy_module
value = hy_module.hyx_my_variable  # Mangled name

# Better: use hy.mangle/unmangle
from hy import mangle, unmangle
value = getattr(hy_module, mangle("my-variable"))
```

Sources: [hy/completer.py:26-38]()

Tab completion in the REPL automatically attempts to unmangle names for convenience.

### Module Reloading

While Python's `importlib.reload()` works with Hy modules, be aware that it re-executes the entire module, which may have side effects:

```python
import importlib
import hy_module
# ... make changes to hy_module.hy
importlib.reload(hy_module)  # Works, but executes all code in the module
```

Sources: [tests/importer/test_importer.py:120-206](), [tests/importer/test_importer.py:212-222]()

### Circular Imports

Hy handles circular imports between Hy modules and Python modules, similar to how Python handles circular imports between Python modules. Hy's import system is built on top of Python's, so the same patterns and limitations apply.

Sources: [tests/importer/test_importer.py:225-229]()

## Best Practices for Interoperability

When working with both Hy and Python code, consider these practices:

1. **Use `hy.I` in macros**: To avoid namespace pollution, use `hy.I` for imports in macros
2. **Be mindful of symbol mangling**: Remember that Hy's symbols are mangled when accessed from Python
3. **Test interoperability**: Verify that your code works correctly when imported from both Hy and Python
4. **Use explicit imports**: Prefer explicit imports over wildcard imports for clarity
5. **Understand bytecode compilation**: Be aware that Hy compiles to Python bytecode, which can affect debugging and error messages

Sources: [hy/importer.py:17-41](), [hy/__init__.py:21-31]()

## Python Version Compatibility

Hy's Python interoperability works across Python versions, but the specific mechanisms may vary. Hy's setup.py specifies compatible Python versions:

```python
python_requires=">= 3.9, < 3.14"
```

Sources: [setup.py:46]()

This ensures that Hy's interoperability features work correctly on supported Python versions.

## Conclusion

Hy's seamless integration with Python's import system allows for effective interoperability between Hy and Python code. This enables developers to use Hy alongside existing Python code and leverage Python's extensive ecosystem while enjoying Hy's Lisp-like syntax and features.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [conftest.py](conftest.py)
- [docs/.gitignore](docs/.gitignore)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [docs/env_var.rst](docs/env_var.rst)
- [docs/hacking.rst](docs/hacking.rst)
- [docs/model_patterns.rst](docs/model_patterns.rst)
- [hy/model_patterns.py](hy/model_patterns.py)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)

</details>



This guide provides essential information for developers who want to contribute to the Hy programming language. It covers the development environment setup, testing framework, documentation system, and contribution guidelines. For information about the language architecture and how Hy integrates with Python, see [Language Architecture](#2).

## Development Environment Setup

To begin developing Hy, you'll need to set up your development environment with the necessary dependencies.

### Requirements

The following packages are required for development:

```
pytest >= 7
Pygments >= 2.18.0
Sphinx == 5.0.2
standard-imghdr  # For old Sphinxes on new Pythons
git+https://github.com/hylang/sphinxcontrib-hydomain.git
```

Sources: [requirements-dev.txt:1-9]()

### Setting Up Your Environment

1. Clone the repository from GitHub
2. Install development dependencies:
   ```
   pip install -r requirements-dev.txt
   ```
3. Run tests to ensure everything is working correctly:
   ```
   pytest
   ```

### Environment Variables

Hy uses several environment variables that can help during development:

| Variable | Default | Purpose |
|----------|---------|---------|
| `HYSTARTUP` | none | Path to a Hy source file to execute when starting the REPL |
| `HY_SHOW_INTERNAL_ERRORS` | false | Whether to show internal Hy code in tracebacks |
| `HY_HISTORY` | ~/.hy-history | Path for REPL input history |
| `HY_MESSAGE_WHEN_COMPILING` | false | Whether to print compilation messages |

Sources: [docs/env_var.rst:1-28]()

## Development Workflow

Here's the overall development workflow for contributing to Hy:

```mermaid
flowchart TD
    subgraph "Setup"
        Clone["Clone Repository"] --> InstallDeps["Install Dependencies"]
        InstallDeps --> RunTests["Verify Setup with Tests"]
    end

    subgraph "Development Cycle"
        Issue["Identify Issue/Feature"] --> Branch["Create Branch"]
        Branch --> Changes["Make Changes"]
        Changes --> LocalTest["Run Tests"]
        LocalTest -- "Tests Fail" --> Changes
        LocalTest -- "Tests Pass" --> DocChanges["Update Documentation"]
        DocChanges --> AddAuthors["Add Self to AUTHORS"]
        AddAuthors --> UpdateNews["Update NEWS"]
    end

    subgraph "Contribution"
        UpdateNews --> PR["Create Pull Request"]
        PR --> Review["Code Review"]
        Review -- "Changes Requested" --> Changes
        Review -- "Approved" --> Merge["Merge to Master"]
    end

    RunTests --> Issue
```

Sources: [CONTRIBUTING.rst:36-115]()

## Testing Framework

Hy uses pytest for testing. Tests can be found in the `tests/` directory, including native Hy tests written in Hy itself.

### Test Organization

Tests are organized into Python test files and native Hy test files. The configuration in `conftest.py` allows pytest to collect and run Hy files as tests:

```mermaid
graph TD
    subgraph "Test Files"
        direction LR
        PythonTests["Python Test Files\n(.py)"]
        HyTests["Native Hy Test Files\n(.hy)"]
    end

    subgraph "Test Configuration"
        direction LR
        Conftest["conftest.py\nConfigures Collection"]
        SetupCfg["setup.cfg\nConfigures Test Naming"]
    end

    subgraph "Test Execution"
        direction LR
        Pytest["pytest\nTest Runner"]
        TestResults["Test Results"]
    end

    PythonTests --> Pytest
    HyTests --> Conftest
    Conftest --> Pytest
    SetupCfg --> Pytest
    Pytest --> TestResults
```

Sources: [conftest.py:1-18](), [setup.cfg:1-9]()

### Running Tests

You can run tests with various commands:

- Run all tests: `pytest`
- Skip slow tests: `pytest --ignore=tests/test_bin.py`
- Run specific tests: `pytest tests/test_specific.py`

Before running tests, you may want to clean up compiled files:
```
git clean -dfx tests/
```

### Writing Tests

Tests should follow these guidelines:

1. New features and bug fixes should be tested
2. If you fix a bug that was previously marked with `xfail`, remove the mark
3. If testing a bug with a GitHub issue, include a comment with the URL

Sources: [CONTRIBUTING.rst:72-84]()

## Documentation System

Hy's documentation is built using Sphinx with some custom extensions.

### Documentation Structure

```mermaid
graph TD
    subgraph "Documentation Source"
        direction LR
        ApiRst["docs/api.rst\nAPI Reference"]
        OtherRst["Other .rst Files"]
        ConfPy["docs/conf.py\nSphinx Configuration"]
    end

    subgraph "Build Process"
        direction LR
        SphinxBuild["sphinx-build\nHTML Generator"]
        HyDomain["sphinxcontrib-hydomain\nHy Language Support"]
    end

    subgraph "Output"
        direction LR
        HtmlDocs["HTML Documentation"]
    end

    ApiRst --> SphinxBuild
    OtherRst --> SphinxBuild
    ConfPy --> SphinxBuild
    HyDomain --> SphinxBuild
    SphinxBuild --> HtmlDocs
```

Sources: [docs/conf.py:1-52](), [requirements-dev.txt:3-9]()

### Building Documentation

To build the documentation:

1. Install documentation dependencies:
   ```
   pip install -r requirements-dev.txt
   ```
2. Build HTML documentation:
   ```
   cd docs
   sphinx-build . _build -b html
   ```

### Writing Documentation

When adding new features, you should:

1. Update docstrings that get included in the manual
2. Update relevant manual files directly
3. Include examples of usage

Sources: [CONTRIBUTING.rst:86-90](), [docs/api.rst:1-20]()

## Contributing Guidelines

### Pull Request Process

Pull requests should follow these guidelines:

1. Create a new branch for your changes
2. Ensure tests pass
3. Update documentation as needed
4. Add yourself to the AUTHORS file
5. Update the NEWS file for user-visible changes
6. Submit the PR to the `master` branch

Pull requests can be merged when:
- Approved by two core team members (one for documentation/trivial changes)
- OR when the PR is at least three days old with no disapproval from the core team

```mermaid
stateDiagram-v2
    [*] --> FeatureBranch: Create feature branch
    FeatureBranch --> Testing: Make changes
    Testing --> Documentation: Tests pass
    Documentation --> AuthorsUpdate: Update docs
    AuthorsUpdate --> NewsUpdate: Add self to AUTHORS
    NewsUpdate --> PRSubmitted: Create PR
    
    PRSubmitted --> TwoApprovals: Review process
    PRSubmitted --> ThreeDayWait: Review process
    
    TwoApprovals --> Merged: Two core team approvals
    ThreeDayWait --> Merged: Three days with no disapproval
    
    Merged --> [*]
```

Sources: [CONTRIBUTING.rst:36-140]()

### Code Formatting

Commit messages should:
- Describe the change in 50 characters or less
- Have a blank line after the first line if more information is needed
- Not contain "TODO", "FIXME", or "XXX" comments

PRs should:
- Be free of merge commits and commits that fix other commits in the same PR
- Not have spurious whitespace changes
- Each commit should represent a logical unit of change

Sources: [CONTRIBUTING.rst:54-70]()

### Code of Conduct

The Hy project follows a code of conduct that ensures a harassment-free experience for everyone. Key points:

- Respect all contributors
- No harassment or derogatory comments
- Unacceptable behavior may result in removal from the project
- Applies to project spaces and public spaces when representing the project

Sources: [CONTRIBUTING.rst:141-176]()

## Development Tools and Libraries

Hy provides several tools for developers, including model patterns for writing macros.

### Model Patterns

The `hy.model_patterns` module provides parser combinators for parsing complex Hy model trees, which are especially useful for macro development:

```mermaid
graph TD
    subgraph "Model Pattern Components"
        direction LR
        CorePatterns["Core Patterns\n(FORM, SYM, KEYWORD, etc.)"]
        Functions["Helper Functions\n(sym, brackets, pexpr, etc.)"]
        Combinators["Parser Combinators\n(whole, tag, times, etc.)"]
    end

    subgraph "Application"
        direction LR
        MacroWriting["Macro Development"]
        CompilerImplementation["Compiler Implementation"]
    end

    CorePatterns --> MacroWriting
    Functions --> MacroWriting
    Combinators --> MacroWriting
    
    CorePatterns --> CompilerImplementation
    Functions --> CompilerImplementation
    Combinators --> CompilerImplementation
```

Sources: [hy/model_patterns.py:1-183](), [docs/model_patterns.rst:1-115]()

## Core Team

Hy's development is guided by a core team that makes decisions about the language and reviews contributions.

The current list of core team members can be found in the AUTHORS file, which includes all contributors to the project. When contributing to Hy, you'll add yourself to this file.

Sources: [docs/hacking.rst:10-17](), [AUTHORS:1-113]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)
- [tests/__init__.py](tests/__init__.py)

</details>



This document explains the testing framework and infrastructure used in the Hy language project. It covers how tests are organized, discovered, and executed, with guidance on writing and running tests for contributors.

## Overview

Hy uses pytest as its primary testing framework. The project supports testing both through traditional Python test files and through native Hy test files, allowing the language to be tested using itself.

Sources: [requirements-dev.txt:1-1](), [conftest.py:4-4]()

## Test Configuration

### Core Configuration Files

Hy's testing framework relies on several configuration files that control test discovery, execution, and behavior:

1. **conftest.py**: Pytest configuration for test discovery and collection
2. **setup.cfg**: Test function patterns and warning configurations
3. **requirements-dev.txt**: Specifies pytest version requirements

#### pytest Configuration

The `setup.cfg` file contains pytest-specific settings:

```
[tool:pytest]
# Be sure to include Hy test functions with mangled names.
python_functions=test_* hyx_test_*
filterwarnings =
    once::DeprecationWarning
    once::PendingDeprecationWarning
    ignore::SyntaxWarning
    ignore::pytest.PytestReturnNotNoneWarning
```

Key configurations include:

- **Test function patterns**: Accepts both standard Python test functions (`test_*`) and Hy-specific test functions (`hyx_test_*`). The latter pattern accommodates Hy's name mangling.
- **Warning filters**: Controls which warnings appear during test execution, showing deprecation warnings only once and ignoring syntax warnings.

Sources: [setup.cfg:1-9]()

## Test Discovery

Hy implements custom test discovery to handle both Python and Hy test files. The `conftest.py` file contains a pytest hook that enables discovery of Hy test files:

```mermaid
flowchart TD
    A["pytest starts"] --> B["pytest_collect_file hook"]
    B --> C{"Is file a .hy file?"}
    C -->|"Yes"| D{"Is file in native_tests?"}
    C -->|"No"| E["Skip file"]
    D -->|"Yes"| F{"Is file __init__.hy?"}
    D -->|"No"| E
    F -->|"No"| G["Collect as pytest Module"]
    F -->|"Yes"| E
```

The `pytest_collect_file` hook checks:
1. If the file has a `.hy` extension
2. If the file is in the `tests/native_tests` directory
3. If the file is not `__init__.hy`

If all conditions are met, the file is collected as a test module.

Sources: [conftest.py:12-18]()

## Native Hy Tests

One of the unique aspects of Hy's testing framework is the ability to write tests in Hy itself. This is facilitated through:

1. Custom test discovery for `.hy` files
2. Special function naming conventions to handle Hy's name mangling

```mermaid
graph TD
    subgraph "Test Types"
        P["Python Tests<br>(.py files)"]
        H["Native Hy Tests<br>(.hy files in tests/native_tests)"]
    end
    
    subgraph "Test Functions"
        PT["test_* functions<br>(Python standard)"]
        HT["hyx_test_* functions<br>(Hy-specific)"]
    end
    
    subgraph "Execution"
        D["pytest Discovery"]
        E["Test Execution"]
    end
    
    P --> PT
    H --> HT
    PT --> D
    HT --> D
    D --> E
```

The `tests/native_tests` directory contains Hy files that are automatically collected and executed as tests, allowing the language to test itself using its own syntax.

Sources: [conftest.py:6-6](), [conftest.py:12-18](), [setup.cfg:2-3]()

## Environment Handling

The testing framework specifically removes the `HYSTARTUP` environment variable before running tests to avoid interference from user configuration:

```python
# https://github.com/hylang/hy/issues/2029
os.environ.pop("HYSTARTUP", None)
```

This ensures that tests run in a controlled environment without being affected by any user-specific Hy startup files.

Sources: [conftest.py:8-9]()

## Writing Tests for Hy

When writing tests for the Hy project, there are two main approaches:

### Python Tests

Standard Python tests follow pytest conventions with functions named `test_*`. These tests typically import Hy modules and test their functionality from Python.

### Native Hy Tests

Native Hy tests allow testing in Hy's own syntax. These should:

1. Be placed in the `tests/native_tests` directory
2. Have functions named with patterns that will match `test_*` or `hyx_test_*` after mangling
3. Use Hy's assertion mechanisms and pytest fixtures

```mermaid
flowchart LR
    subgraph "Test Implementation"
        direction TB
        P["Python Tests"]
        H["Hy Native Tests"]
    end

    subgraph "Test Function Naming"
        direction TB
        PN["test_* functions"]
        HN["Functions that mangle to<br>test_* or hyx_test_*"]
    end

    subgraph "Test Location"
        direction TB
        PL["Any tests/ subdirectory"]
        HL["tests/native_tests/ directory"]
    end

    P --> PN --> PL
    H --> HN --> HL
```

Sources: [conftest.py:6-6](), [conftest.py:12-18](), [setup.cfg:2-3]()

## Running Tests

To run the Hy test suite, you'll need to:

1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Run pytest:
   ```bash
   pytest
   ```

The test runner will automatically discover and execute both Python and Hy tests according to the configuration.

Sources: [requirements-dev.txt:1-1]()

## Testing Best Practices

When contributing to Hy, consider these testing best practices:

1. **Test both Python and Hy interfaces**: If you're adding new functionality, test it from both Python and Hy perspectives
2. **Use native Hy tests when testing language syntax**: Features like macros and reader syntax are best tested in Hy itself
3. **Follow naming conventions**: Ensure test functions follow standard patterns, accounting for name mangling in Hy
4. **Isolate tests**: Each test should be independent and not rely on state from other tests

## Summary

Hy's testing framework leverages pytest while extending it to support testing in both Python and Hy. This dual approach ensures thorough testing of the language implementation from both the host language (Python) and the language itself (Hy), providing robust verification of Hy's functionality and compatibility.

Sources: [requirements-dev.txt:1-1](), [conftest.py:1-18](), [setup.cfg:1-9](), [tests/__init__.py:1-1]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [docs/.gitignore](docs/.gitignore)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [docs/env_var.rst](docs/env_var.rst)
- [docs/hacking.rst](docs/hacking.rst)
- [docs/model_patterns.rst](docs/model_patterns.rst)
- [hy/model_patterns.py](hy/model_patterns.py)

</details>



## Purpose and Scope

This document describes the documentation system used by the Hy language project. It covers the tools, file organization, and processes for building and contributing to Hy's documentation. The documentation system is responsible for generating the comprehensive API reference, user manuals, and developer guides that accompany the Hy language.

This page focuses specifically on the documentation infrastructure and tools, not the content or style guidelines. For information on contributing to Hy, including documentation contributions, see [Contributing Guidelines](#6.3).

## Documentation Technology Stack

Hy uses Sphinx as its documentation generation system, with several extensions to support documenting a Lisp-like language that compiles to Python. The documentation is primarily written in reStructuredText (RST) format, with specialized directives for documenting Hy's unique language features.

### Documentation Generation Process

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        rstFiles["RST Files<br>*.rst"]
        docstrings["Code Docstrings<br>in Hy/Python files"]
        confPy["conf.py<br>Sphinx Configuration"]
    end

    subgraph "Build Process"
        sphinxBuild["sphinx-build<br>Documentation Generator"]
        extensions["Sphinx Extensions"]
    end

    subgraph "Output"
        htmlDocs["HTML Documentation<br>_build/html/"]
    end

    rstFiles --> sphinxBuild
    docstrings --> sphinxBuild
    confPy --> sphinxBuild
    extensions --> sphinxBuild
    sphinxBuild --> htmlDocs
```

Sources: [docs/conf.py:1-52](), [CONTRIBUTING.rst:86-90]()

### Sphinx Configuration and Extensions

```mermaid
flowchart TD
    subgraph "Sphinx Configuration<br>conf.py"
        extensions["Extensions<br>Configuration"]
        theme["HTML Theme<br>Configuration"]
        intersphinx["Intersphinx<br>Mapping"]
        misc["Miscellaneous<br>Settings"]
    end

    extensions --> napoleon["sphinx.ext.napoleon<br>Google-style docstrings"]
    extensions --> autodoc["sphinx.ext.autodoc<br>API documentation from docstrings"]
    extensions --> intersphinxExt["sphinx.ext.intersphinx<br>Cross-references between docs"]
    extensions --> hydomain["sphinxcontrib.hydomain<br>Hy language directives"]

    intersphinx --> pythonDocs["Python Documentation<br>python.org/3/"]
    intersphinx --> hyruleDocs["Hyrule Documentation<br>hylang.org/hyrule/doc/"]

    theme --> nature["Nature Theme<br>Customized with no sidebar"]
    theme --> customCSS["Custom CSS<br>_static/custom.css"]
```

Sources: [docs/conf.py:6-51]()

## Documentation File Structure

The documentation system is primarily organized in the `docs/` directory with configuration files and content organized as follows:

| File/Directory | Purpose |
|---------------|---------|
| `docs/*.rst` | reStructuredText source files for manual content |
| `docs/api.rst` | API reference documentation with detailed macro/function descriptions |
| `docs/conf.py` | Sphinx configuration file |
| `docs/_static/` | Static assets like CSS files |
| `docs/_build/` | Generated documentation (not tracked in version control) |

Sources: [docs/conf.py:1-52](), [docs/.gitignore:1-2]()

### Core Documentation Files

The main documentation entry point is `docs/index.rst`, with various specialized documentation files for different aspects of the Hy language:

```mermaid
flowchart LR
    index["index.rst<br>Documentation Root"]
    index --> api["api.rst<br>API Reference"]
    index --> language["Language Documentation<br>*.rst files"]
    index --> hacking["hacking.rst<br>Developer Guide"]
    
    language --> modelPatterns["model_patterns.rst<br>Model Pattern Documentation"]
    language --> envVar["env_var.rst<br>Environment Variables"]
    
    hacking --> contributing["../CONTRIBUTING.rst<br>Contribution Guidelines"]
```

Sources: [docs/api.rst:1-921](), [docs/model_patterns.rst:1-115](), [docs/env_var.rst:1-28](), [docs/hacking.rst:1-18](), [CONTRIBUTING.rst:1-185]()

## Special Sphinx Extensions

Hy's documentation relies on several specialized Sphinx extensions to properly document its unique Lisp-like syntax and integration with Python.

### HyDomain Extension

The `sphinxcontrib.hydomain` extension provides specialized directives for documenting Hy language constructs, similar to how Sphinx provides directives for Python constructs. This allows for proper syntax highlighting and specialized documentation formats for Hy's macros, functions, and other language elements.

Examples of HyDomain directives used in the documentation:

- `.. hy:macro::` - For documenting Hy macros
- `.. hy:automacro::` - For auto-documented macros
- `.. hy:data::` - For documenting data elements
- `.. hy:function::` - For documenting functions

Sources: [docs/conf.py:7-11](), [docs/api.rst:24-41]()

### Intersphinx Integration

The documentation system uses Intersphinx to create cross-references between Hy's documentation and both the Python standard library documentation and the Hyrule library documentation (Hyrule is a companion library for Hy).

Sources: [docs/conf.py:49-51]()

## Building Documentation

The documentation can be built locally using Sphinx. The process involves installing the necessary dependencies and then running the Sphinx build command.

### Prerequisites

Before building the documentation, the required dependencies must be installed:

```
pip install -r requirements-dev.txt
```

### Build Command

To build the HTML documentation:

```
cd docs
sphinx-build . _build -b html
```

This generates HTML documentation in the `docs/_build/html/` directory.

Sources: [CONTRIBUTING.rst:86-90]()

## Contributing to Documentation

Contributors are encouraged to improve the documentation alongside code changes. The contribution process is detailed in the contributing guidelines.

### Documentation Guidelines

1. **Coverage**: New features should be documented in the manual, either by editing manual files directly or by updating docstrings.
2. **Building**: Contributors should verify their documentation changes by building the documentation locally.
3. **Integration**: Documentation changes follow the same pull request process as code changes.

Sources: [CONTRIBUTING.rst:86-90](), [CONTRIBUTING.rst:1-185]()

## Model Patterns Documentation

Hy includes special documentation for "model patterns," which are parser combinators for parsing complex trees of Hy models. This documentation is particularly important for macro developers who need to understand how to pattern match and transform Hy code.

The model patterns documentation includes:
- A motivating example
- Usage guidelines
- A reference to the available pattern functions

Sources: [docs/model_patterns.rst:1-115](), [hy/model_patterns.py:1-183]()

## Environment Variables Documentation

The documentation system also includes documentation for environment variables that control Hy's behavior, such as startup configurations, error reporting, and REPL history.

Sources: [docs/env_var.rst:1-28]()

## Maintenance and Responsibility

The documentation system is maintained by the Hy core team, with contributions from the broader community. All contributors are listed in the AUTHORS file, and documentation improvements are tracked alongside code changes in the project's version control system.

Sources: [AUTHORS:1-113](), [CONTRIBUTING.rst:1-185]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [conftest.py](conftest.py)
- [docs/env_var.rst](docs/env_var.rst)
- [docs/hacking.rst](docs/hacking.rst)
- [docs/model_patterns.rst](docs/model_patterns.rst)
- [hy/model_patterns.py](hy/model_patterns.py)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)

</details>



This document outlines the guidelines for contributing to the Hy programming language. It provides detailed information on how to report issues, submit pull requests, write tests, and adhere to the project's code of conduct. For information on development setup, see [Developing Hy](#6).

## Overview of Contributing to Hy

Hy welcomes contributions from all members of the community. As outlined in the official contributing guidelines, there are many ways to contribute to the project.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        bugs["Bug Reports and Fixes"]
        features["Feature Requests and Additions"]
        tests["Test Writing"]
        docs["Documentation Improvements"]
        help["Community Support"]
        evangelism["Evangelism"]
    end
    
    subgraph "Contribution Pipeline"
        issue["Issue Creation"]
        discussion["Discussion"]
        implementation["Implementation"]
        pr["Pull Request"]
        review["Code Review"]
        merge["Merge"]
    end
    
    bugs --> issue
    features --> issue
    issue --> discussion
    discussion --> implementation
    implementation --> pr
    tests --> pr
    docs --> pr
    pr --> review
    review --> merge
```

Sources: [CONTRIBUTING.rst:4-19]()

## Issue Reporting Process

When reporting bugs or requesting features, follow these guidelines to ensure your issue is addressed effectively:

1. **Search for duplicates** in the GitHub issue tracker before creating a new issue
2. **Ensure reproducibility** with the latest version from the `master` branch
3. **Provide clear information** about the problem or feature request
4. Use the same issue tracker for documentation problems

```mermaid
sequenceDiagram
    participant Contributor
    participant IssueTracker as "GitHub Issue Tracker"
    participant CoreTeam as "Hy Core Team"
    
    Contributor->>+Contributor: Verify issue with latest master
    Contributor->>+IssueTracker: Search for duplicates
    IssueTracker-->>-Contributor: Results
    
    alt Duplicate exists
        Contributor->>IssueTracker: Comment on existing issue
    else No duplicate
        Contributor->>IssueTracker: Create new issue
        IssueTracker-->>CoreTeam: Notification
        CoreTeam->>IssueTracker: Triage and respond
    end
```

Sources: [CONTRIBUTING.rst:21-35]()

## Pull Request Guidelines

Pull requests (PRs) are the primary method for contributing code changes to Hy. The following sections detail how to submit effective PRs.

### Deciding What to Contribute

Before writing code for a major change:

1. **Create an issue first** to discuss the proposed change
2. **Get feedback** from the community and core team
3. For smaller changes, you can proceed directly to implementation

### Commit Formatting

Proper commit formatting helps maintain a clean project history:

1. Organize changes into **logical units** as separate commits
2. Keep PRs free of **merge commits** and self-fixing commits
3. Avoid committing **spurious whitespace changes**
4. Don't commit comments tagged with "FIXME", "TODO", or "XXX"
5. First line of commit message should be **50 characters or less**
6. Separate detailed information with a blank line after the first line

```mermaid
flowchart TD
    start["Start Change"]
    smallUnit["Develop Small Logical Unit"]
    commit["Commit with Clear Message"]
    more["More Changes Needed?"]
    pr["Submit Pull Request"]
    
    start --> smallUnit
    smallUnit --> commit
    commit --> more
    more -->|Yes| smallUnit
    more -->|No| pr
```

Sources: [CONTRIBUTING.rst:54-70]()

### Testing Requirements

All code changes must be properly tested:

1. Run tests with `pytest` in the repository root
2. Add tests for new features and bug fixes
3. Remove `xfail` mark from tests that now pass
4. Include GitHub issue URLs in comments for bug-related tests
5. No PR may be merged if it causes any tests to fail

```mermaid
flowchart LR
    code["Code Changes"]
    testWrite["Write/Update Tests"]
    testRun["Run Tests"]
    testPass{"All Tests Pass?"}
    prUpdate["Update PR"]
    prReady["PR Ready for Review"]
    
    code --> testWrite
    testWrite --> testRun
    testRun --> testPass
    testPass -->|No| prUpdate
    prUpdate --> code
    testPass -->|Yes| prReady
```

Sources: [CONTRIBUTING.rst:72-84](), [conftest.py:1-18](), [setup.cfg:1-8]()

### Documentation

Changes that add or modify features should be documented:

1. Update relevant manual pages or add new ones
2. Update or add docstrings for changed code
3. To build documentation locally:
   - Install dependencies: `pip install -r requirements-dev.txt`
   - Build docs: `cd docs; sphinx-build . _build -b html`

Sources: [CONTRIBUTING.rst:86-90](), [requirements-dev.txt:3-8]()

### NEWS and AUTHORS

When making user-visible changes:

1. Add an item describing the change to the NEWS file
2. Add yourself to the AUTHORS file (as a separate commit)

Sources: [CONTRIBUTING.rst:92-98](), [AUTHORS:1-113]()

### Pull Request Workflow

The PR workflow consists of several steps:

1. Create a new branch for your changes
2. Make your changes following the guidelines above
3. Submit a PR to merge your branch into `master`
4. Use "Fixes #123" or "Closes #123" in commit messages or PR description to link to issues
5. Wait for review from the core team

A PR can be merged when:
- It is approved by **two** core team members (or **one** for documentation/trivial changes)
- OR it is at least **three days** old with no disapproval from core team members

```mermaid
stateDiagram-v2
    [*] --> BranchCreated: Create branch
    BranchCreated --> ChangesImplemented: Implement changes
    ChangesImplemented --> TestsPassing: Write/update tests
    TestsPassing --> PRSubmitted: Submit PR
    PRSubmitted --> InReview: Awaiting review
    InReview --> ApprovalPath: 2+ approvals
    InReview --> TimePath: 3+ days with no disapproval
    ApprovalPath --> ReadyToMerge
    TimePath --> ReadyToMerge
    ReadyToMerge --> [*]: Merge to master
```

Sources: [CONTRIBUTING.rst:100-141]()

## Code of Conduct

The Hy project maintains a code of conduct to ensure a welcoming and harassment-free environment for all contributors:

1. **Respect** all contributors regardless of background or experience
2. **Professionalism** in all interactions
3. **Inclusivity** for everyone regardless of identity or characteristics
4. Project maintainers have the right to remove, edit, or reject contributions not aligned with the code of conduct
5. This applies in both project spaces and public spaces when representing the project

```mermaid
graph TD
    subgraph "Code of Conduct Principles"
        respect["Respect"]
        professional["Professionalism"]
        inclusive["Inclusivity"]
        constructive["Constructive Communication"]
    end
    
    subgraph "Project Spaces"
        issues["Issue Tracker"]
        prs["Pull Requests"]
        discussions["Discussions"]
        reviews["Code Reviews"]
    end
    
    respect --> issues
    respect --> prs
    respect --> discussions
    respect --> reviews
    
    professional --> issues
    professional --> prs
    professional --> discussions
    professional --> reviews
    
    inclusive --> issues
    inclusive --> prs
    inclusive --> discussions
    inclusive --> reviews
    
    constructive --> issues
    constructive --> prs
    constructive --> discussions
    constructive --> reviews
```

Sources: [CONTRIBUTING.rst:141-176]()

## Development Tools and Environment

To contribute effectively to Hy, you'll need to set up a proper development environment:

### Testing Framework

Hy uses pytest for running tests:

1. Run `pytest` to execute all tests
2. Skip slow tests with `pytest --ignore=tests/test_bin.py`
3. Test native Hy code files are located in `tests/native_tests`
4. Test functions can be named with either `test_*` or `hyx_test_*` prefixes

### Required Packages

Development requires additional Python packages:

- pytest (version 7 or higher) for testing
- Sphinx and Pygments for documentation
- sphinxcontrib-hydomain for Hy-specific documentation support

Sources: [conftest.py:1-18](), [setup.cfg:1-8](), [requirements-dev.txt:1-8]()

## Relationship to Core Systems

The following diagram illustrates how contributions relate to the core systems of the Hy language:

```mermaid
flowchart TD
    subgraph "Contribution Areas"
        bugFixes["Bug Fixes"]
        features["Feature Enhancements"]
        docImprovements["Documentation Improvements"]
        testAdditions["Test Additions"]
    end
    
    subgraph "Core Systems"
        compiler["Compiler System<br>(HyASTCompiler, hy_compile)"]
        macros["Macro System<br>(macroexpand, defmacro)"]
        models["Model System<br>(Symbol, Expression, List)"]
        reader["HyReader System<br>(Parsing, Token Processing)"]
        cmdline["Command-Line Interface<br>(hy_main, HyLoader)"]
    end
    
    bugFixes --> compiler
    bugFixes --> macros
    bugFixes --> models
    bugFixes --> reader
    bugFixes --> cmdline
    
    features --> compiler
    features --> macros
    features --> models
    features --> reader
    features --> cmdline
    
    docImprovements --> compiler
    docImprovements --> macros
    docImprovements --> models
    docImprovements --> reader
    docImprovements --> cmdline
    
    testAdditions --> compiler
    testAdditions --> macros
    testAdditions --> models
    testAdditions --> reader
    testAdditions --> cmdline
```

Sources: [docs/hacking.rst:1-18]()

## Core Team

The Hy project is maintained by a core team of developers who have final say on merging contributions. The full list of core team members can be found in the documentation.

Sources: [docs/hacking.rst:12-17]()