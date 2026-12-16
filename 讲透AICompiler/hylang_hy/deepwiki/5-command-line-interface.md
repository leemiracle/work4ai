<!-- source: DeepWiki mcp.deepwiki.com · repo hylang/hy · page 5 Command-Line Interface · fetched 2026-11-17 -->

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

