<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 4 Command-line Tools · fetched 2026-11-17 -->

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



This page documents the command-line tools provided by QuickJS for interpreting, compiling, and running JavaScript code. These tools represent the user-facing interfaces to the QuickJS JavaScript engine and allow developers to execute JavaScript code and compile it to standalone executables.

For information about the runtime library and core engine internals, see [Core Architecture](#2).

## Overview of Available Tools

QuickJS provides three main command-line tools:

1. `qjs` - A JavaScript interpreter with REPL (Read-Eval-Print Loop) capabilities
2. `qjsc` - A JavaScript-to-C/executable compiler 
3. `qjscalc` - A calculator application with mathematical extensions

Additionally, variants with the "bn" suffix (`qjsbn`, `qjscbn`) include the bignum mathematical extensions for arbitrary precision arithmetic.

Sources: [README.md:100-128]()

## Command-line Tools Architecture

```mermaid
flowchart TD
    classDef toolNode stroke-width:2px,stroke:#333

    subgraph "QuickJS Command-line Tools"
        qjs["qjs Interpreter"]
        qjsc["qjsc Compiler"]
        qjscalc["qjscalc Calculator"]
        qjsbn["qjsbn\n(with bignum extensions)"]
        qjscbn["qjscbn\n(with bignum extensions)"]
    end
    
    JSRuntime --> qjs
    JSRuntime --> qjsbn
    JSRuntime --> qjscalc
    
    JSCompiler["JS Compiler/Bytecode Generator"] --> qjsc
    JSCompiler --> qjscbn
    
    qjs --> REPL["Interactive Shell"]
    qjs --> ScriptExec["Script Execution"]
    qjs --> ModuleExec["Module Execution"]
    
    qjsc --> COutput["C Source Output"]
    qjsc --> ExeOutput["Executable Output"]
    
    StdLib["Standard Library\n(std & os modules)"] --> qjs
    StdLib --> qjsbn
    MathExt["Mathematical Extensions\n(BigInt, BigFloat, BigDecimal)"] --> qjsbn
    MathExt --> qjscalc
    MathExt --> qjscbn
```

Sources: [README.md:100-144]()

## The `qjs` Interpreter

The `qjs` interpreter is the main tool for executing JavaScript code in QuickJS. It can run JavaScript files, evaluate expressions, and provide an interactive REPL environment.

### Command-line Options

```
usage: qjs [options] [file [args]]
```

Basic options:
| Option | Description |
|--------|-------------|
| `-h`, `--help` | Display help message with available options |
| `-e EXPR`, `--eval EXPR` | Evaluate JavaScript expression |
| `-i`, `--interactive` | Enter interactive mode (not default when files are provided) |
| `-m`, `--module` | Load as ES6 module (default=autodetect) |
| `--script` | Load as ES6 script (default=autodetect) |
| `--bignum` | Enable bignum extensions (BigDecimal, BigFloat, etc.) |
| `-I file`, `--include file` | Include an additional file |

Advanced options:
| Option | Description |
|--------|-------------|
| `--std` | Make `std` and `os` modules available to non-module scripts |
| `-d`, `--dump` | Dump memory usage statistics |
| `-q`, `--quit` | Just instantiate the interpreter and quit |

Sources: [README.md:146-168]()

### Usage Examples

```bash
# Run a JavaScript file
./qjs examples/hello.js

# Evaluate an expression
./qjs -e "console.log('Hello world')"

# Start interactive REPL
./qjs -i

# Run file as module
./qjs -m my-module.js

# Include bignum extensions
./qjs --bignum math-example.js
```

The `qjs` interpreter creates a JavaScript execution environment, evaluates the provided code, and cleans up when execution is complete. When running in interactive mode, it provides a REPL interface with completion and syntax highlighting.

Sources: [README.md:114-128]()

## The `qjsc` Compiler

The `qjsc` compiler transforms JavaScript code into either C source code or standalone executables. This allows JavaScript programs to be distributed without requiring the QuickJS runtime to be installed on the target system.

### Command-line Options

```
usage: qjsc [options] [files]
```

| Option | Description |
|--------|-------------|
| `-c` | Output bytecode in a C file (no executable) |
| `-e` | Output `main()` and bytecode in a C file |
| `-o output` | Set output filename (default is out.c or a.out) |
| `-N cname` | Set C name of the generated data |
| `-m` | Compile as JavaScript module (default=autodetect) |
| `-D module_name` | Compile a dynamically loaded module and its dependencies |
| `-M module_name[,cname]` | Add initialization code for an external C module |
| `-x` | Byte swapped output (for cross-compilation) |
| `-flto` | Use link time optimization (slower compilation but faster executable) |
| `-fno-[feature]` | Disable language features to produce smaller executables |
| `-fbignum` | Enable bignum extensions |

Sources: [README.md:191-227]()

### Compilation Pipeline

```mermaid
flowchart LR
    JS["JavaScript Source"] --> Parser
    Parser --> AST["Abstract Syntax Tree"]
    AST --> BytecodeGen["Bytecode Generator"]
    BytecodeGen --> Bytecode
    
    subgraph "Execution Options"
        Bytecode --> DirectExec["Direct Execution\nby qjs"]
        Bytecode --> qjsc
        qjsc --> CSource["C Source Code"]
        CSource --> Compiler["System C Compiler\n(gcc/clang)"]
        Compiler --> Executable["Standalone Executable"]
    end
    
    DirectExec --> Result
    Executable --> Result
```

Sources: [README.md:221-227](), [README.md:654-679]()

### Usage Examples

```bash
# Compile JavaScript to executable
./qjsc -o hello examples/hello.js
./hello

# Compile JavaScript to C source
./qjsc -c -o hello.c examples/hello.js

# Compile with bignum extensions
./qjscbn -o calculator examples/calculator.js

# Optimize executable size by disabling unused features
./qjsc -o small_hello -fno-eval -fno-regexp examples/hello.js
```

When compiling to a standalone executable, the QuickJS runtime is included in the output, allowing the program to run without external dependencies. The `-fno-X` options allow disabling specific language features to reduce the executable size.

Sources: [README.md:124-127](), [README.md:670-679]()

## Feature Disabling Options

The `-fno-` options allow disabling specific JavaScript features to reduce the size of the output executable. This is useful for applications that don't need the full JavaScript language.

| Option | Description | Impact |
|--------|-------------|--------|
| `-fno-eval` | Disable `eval()` and `new Function()` | Removes the parser and code generator |
| `-fno-string-normalize` | Disable `String.prototype.normalize()` | Removes Unicode normalization tables |
| `-fno-regexp` | Disable RegExp support | Removes the RegExp engine |
| `-fno-json` | Disable `JSON` object | Removes JSON parsing/stringifying |
| `-fno-proxy` | Disable `Proxy` object | Removes Proxy support |
| `-fno-map` | Disable `Map` and `Set` objects | Removes related code |
| `-fno-typedarray` | Disable `TypedArray` objects | Removes binary data support |
| `-fno-promise` | Disable `Promise` object | Removes Promise and async/await |
| `-fno-bigint` | Disable `BigInt` object | Removes BigInt support |

These options leverage link time optimization to remove unused code from the executable. The `-flto` option is automatically set when using these options.

Sources: [README.md:317-327]()

## The `qjscalc` Application

The `qjscalc` application is a JavaScript calculator built on top of the QuickJS engine, showcasing the mathematical extensions available in QuickJS.

### Features

- Support for arbitrarily large integers and floating point numbers
- Fraction support with exact representation
- Complex number operations
- Polynomial and matrix calculations
- Interactive REPL with specialized calculator functions

`qjscalc` is essentially a customized version of the `qjs` interpreter with additional mathematical libraries loaded. The source code is in `qjscalc.js`.

Sources: [README.md:233-238]()

## Testing Tools

QuickJS includes several tools for testing the implementation against the ECMAScript specification.

### Built-in Tests

The QuickJS archive contains a set of built-in tests that can be run with:

```bash
make test
```

These tests verify basic functionality of the QuickJS engine and its tools.

Sources: [README.md:240-244]()

### Test262 Runner

QuickJS includes a runner for the Test262 ECMAScript Test Suite, which tests compliance with the ECMAScript specification:

```bash
# Install test262
git clone https://github.com/tc39/test262.git test262
cd test262
patch -p1 < ../tests/test262.patch
cd ..

# Run the tests
make test2
```

The Test262 runner supports various options for running and filtering tests:

```bash
# Run a single test
./run-test262 -c test262.conf -f filename.js

# Start testing at test number N
./run-test262 -c test262.conf N

# Update error list
./run-test262 -u
```

Configuration files (`test262.conf` and `test262bn.conf`) contain options for running different test sets.

Sources: [README.md:246-389]()

## Command-line Tools Integration

```mermaid
flowchart TD
    subgraph "QuickJS Engine"
        JSRuntime["JSRuntime"]
        JSContext["JSContext"]
        Bytecode["Bytecode System"]
        Compiler["JavaScript Compiler"]
    end
    
    subgraph "Command Tools"
        qjs["qjs\nInterpreter"]
        qjsc["qjsc\nCompiler"]
        qjscalc["qjscalc\nCalculator"]
    end
    
    subgraph "External"
        SystemC["System C Compiler\n(gcc/clang)"]
        UserInput["User JavaScript Files/Expressions"]
        Output["Program Output\n(console/files)"]
    end
    
    UserInput --> qjs
    UserInput --> qjsc
    UserInput --> qjscalc
    
    qjs --> JSRuntime
    qjscalc --> JSRuntime
    
    JSRuntime --> JSContext
    JSContext --> Bytecode
    Compiler --> Bytecode
    
    qjsc --> Compiler
    qjsc --> CSource["C Source Files"]
    CSource --> SystemC
    SystemC --> Executable["Standalone Executable"]
    
    JSRuntime --> Output
    Executable --> Output
```

The command-line tools serve as interfaces to the core QuickJS engine. They handle input/output, command-line arguments, and file operations, while delegating the actual JavaScript execution to the runtime.

Sources: [README.md:595-607](), [README.md:670-679]()

---

