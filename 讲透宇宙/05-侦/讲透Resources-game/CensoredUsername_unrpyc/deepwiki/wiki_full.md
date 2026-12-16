# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yaml](.github/workflows/python-app.yaml)
- [README.md](README.md)
- [decompiler/__init__.py](decompiler/__init__.py)
- [testcases/test_un_rpyc.py](testcases/test_un_rpyc.py)
- [unrpyc.py](unrpyc.py)

</details>



## Purpose and Scope

unrpyc is a decompiler for Ren'Py script files (.rpyc). It extracts human-readable script code (.rpy) from compiled Ren'Py game files. This document provides a high-level overview of the system architecture, core components, and usage modes.

For detailed installation and usage instructions, see [Installation and Usage](#2). For in-depth explanations of the decompiler implementation, see [Core Architecture](#3).

Sources: [README.md:1-34](), [decompiler/__init__.py:1-19](), [unrpyc.py:22-27]()

## System Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\nunrpyc.py"]
        GInjector["Game Injector\nun.rpyc"]
    end

    subgraph "Core Decompiler"
        CoreDecomp["Decompiler Class\ndecompiler/__init__.py"]
        SL2Decomp["Screen Language Decompiler\nsl2decompiler.py"]
        ATLDecomp["Animation & Transform Decompiler\natldecompiler.py"]
        TestDecomp["Testcase Decompiler\ntestcasedecompiler.py"]
    end
    
    subgraph "Support Systems"
        Deobfuscator["Deobfuscation\ndeobfuscate.py"]
        Translator["Translation\ntranslate.py"]
        ASTPrinter["AST Dumping\nastdump.py"]
        Utilities["Utilities\nutil.py"]
    end
    
    CLI --> |"calls"| CoreDecomp
    GInjector --> |"calls"| CoreDecomp
    CoreDecomp --> |"uses"| SL2Decomp
    CoreDecomp --> |"uses"| ATLDecomp
    CoreDecomp --> |"uses"| TestDecomp
    CoreDecomp --> |"uses"| Utilities
    
    CoreDecomp <--> |"optional"| Deobfuscator
    CoreDecomp <--> |"optional"| Translator
    CoreDecomp <--> |"optional"| ASTPrinter
```

Sources: [decompiler/__init__.py:21-33](), [unrpyc.py:38-169]()

## Decompilation Process

The unrpyc system follows a structured process to convert compiled Ren'Py scripts back to readable code:

```mermaid
flowchart TB
    A["Input .rpyc file"] --> B["Read file content"]
    B --> C{"Obfuscated?"}
    C -->|"Yes"| D["Apply deobfuscation\ndeobfuscate.py"]
    C -->|"No"| E["Extract AST"]
    D --> E
    E --> F["Determine AST node types"]
    
    F --> G{"Select appropriate decompiler"}
    G -->|"Screen nodes"| H["SL2Decompiler"]
    G -->|"Animation/Transform nodes"| I["ATLDecompiler"]
    G -->|"Testcase nodes"| J["TestcaseDecompiler"]
    G -->|"Standard nodes"| K["Main Decompiler"]
    
    H & I & J & K --> L["Generate code"]
    L --> M["Write to .rpy file"]
    
    subgraph "Optional Processing"
        N["Translation\n(if requested)"]
        O["AST Dump\n(if requested)"]
    end
    
    E --> N
    E --> O
```

Sources: [unrpyc.py:156-202](), [decompiler/__init__.py:101-115]()

## Core Components

### Main Decompiler

The `Decompiler` class in `decompiler/__init__.py` is the central component that processes most Ren'Py script elements. It uses a dispatcher system to handle different types of AST nodes.

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +print_node(ast)*
    }
    
    class Decompiler {
        +dispatch: Dispatcher
        +paired_with
        +in_init
        +dump(ast)
        +print_node(ast)
        +print_screen()
        +print_python()
        +print_menu()
        +print_if()
        +print_say()
    }
    
    class Dispatcher {
        +get(type, default)
    }
    
    class Options {
        +indentation
        +log
        +translator
        +init_offset
        +sl_custom_names
    }
    
    DecompilerBase <|-- Decompiler
    Decompiler --> Dispatcher : uses
    Decompiler --> Options : configured by
```

Sources: [decompiler/__init__.py:56-126](), [decompiler/__init__.py:39-50]()

### Specialized Decompilers

The system includes specialized decompilers for different Ren'Py language components:

1. **Screen Language Decompiler** (SL2Decompiler): Handles Ren'Py's Screen Language components used for creating user interfaces.

2. **Animation and Transform Language Decompiler** (ATLDecompiler): Processes Ren'Py's animation and transformation code.

3. **Testcase Decompiler** (TestcaseDecompiler): Handles Ren'Py's testing framework code.

Sources: [decompiler/__init__.py:29-31](), [decompiler/__init__.py:127-135](), [decompiler/__init__.py:851-882]()

## Usage Modes

unrpyc provides three distinct ways to use the decompiler:

| Mode | Description | Entry Point | Output |
|------|-------------|-------------|--------|
| Command Line | Run the tool from a terminal to decompile files | `unrpyc.py` | .rpy files written to disk |
| Game Injection | Place `un.rpyc` in a game directory to automatically decompile | `un.rpyc` | .rpy files written to game directory |
| Library | Import and use the decompiler programmatically | `decompile_rpyc()` function | Customizable output |

```mermaid
flowchart LR
    subgraph "User Entry Points"
        CLI["Command Line\nunrpyc.py"]
        GI["Game Injection\nun.rpyc"]
        API["Python Library\ndecompile_rpyc()"]
    end
    
    subgraph "RPYC File Processing"
        ReadRPYC["Read .rpyc file"]
        ExtractAST["Extract AST"]
        DecompileAST["Decompile AST"]
        WriteRPY["Write .rpy file"]
    end
    
    CLI --> ReadRPYC
    GI --> ReadRPYC
    API --> ReadRPYC
    
    ReadRPYC --> ExtractAST
    ExtractAST --> DecompileAST
    DecompileAST --> WriteRPY
```

Sources: [unrpyc.py:170-202](), [README.md:35-62](), [testcases/test_un_rpyc.py:133-189]()

## Advanced Features

### Deobfuscation Support

unrpyc includes functionality to handle obfuscated Ren'Py scripts, which are intentionally modified to prevent decompilation. When the `--try-harder` option is used, the decompiler attempts various techniques to work around common obfuscation methods.

### Translation Support

The decompiler can automatically translate dialogue in the decompiled scripts by using translation data included in the game. This makes it easier to read scripts in different languages.

### AST Dumping

For debugging purposes, unrpyc can output the raw Abstract Syntax Tree instead of decompiling it to code. This feature is useful for understanding the structure of compiled Ren'Py scripts and for diagnosing decompilation issues.

Sources: [unrpyc.py:204-231](), [unrpyc.py:418-431](), [README.md:129-147]()

## Dispatcher System

At the core of unrpyc's design is the dispatcher pattern, which maps AST node types to specific handler methods:

```mermaid
flowchart TD
    AST["AST Node"] --> Dispatcher["Dispatcher.get(type, default)"]
    
    Dispatcher --> |"renpy.ast.Python"| PythonHandler["print_python()"]
    Dispatcher --> |"renpy.ast.Say"| SayHandler["print_say()"]
    Dispatcher --> |"renpy.ast.Menu"| MenuHandler["print_menu()"]
    Dispatcher --> |"renpy.ast.If"| IfHandler["print_if()"]
    Dispatcher --> |"renpy.ast.Label"| LabelHandler["print_label()"]
    Dispatcher --> |"renpy.ast.Screen"| ScreenHandler["print_screen()"]
    Dispatcher --> |"renpy.ast.Image"| ImageHandler["print_image()"]
    Dispatcher --> |"Unknown Type"| DefaultHandler["print_unknown()"]
    
    PythonHandler & SayHandler & MenuHandler & IfHandler & LabelHandler & ScreenHandler & ImageHandler & DefaultHandler --> RPYCode["Generated .rpy Code"]
```

Sources: [decompiler/__init__.py:61-63](), [decompiler/__init__.py:116-126]()

## Multi-Processing Support

For improved performance, unrpyc can utilize multiple CPU cores to decompile files in parallel. The parallelism level is configurable and defaults to the number of available CPU cores minus one.

```mermaid
flowchart TD
    Input["Input Files"] --> Distributor["Process Distribution\nrun_workers()"]
    
    Distributor --> |"Process 1"| Worker1["Worker\nworker_common()"]
    Distributor --> |"Process 2"| Worker2["Worker\nworker_common()"]
    Distributor --> |"Process n"| WorkerN["Worker\nworker_common()"]
    
    Worker1 & Worker2 & WorkerN --> Results["Collect Results"]
    Results --> Output["Output .rpy Files"]
```

Sources: [unrpyc.py:260-290](), [unrpyc.py:365-372]()

## Versioning and Compatibility

unrpyc has two major versions to support different Ren'Py versions:
- **unrpyc v2.x** (master branch): For Ren'Py 8.x games (Python 3-based)
- **unrpyc v1.x** (legacy branch): For Ren'Py 6.x and 7.x games (Python 2-based)

This separation is necessary because Ren'Py 8 transitioned from Python 2 to Python 3, requiring significant changes to the decompiler.

Sources: [README.md:60-92](), [unrpyc.py:24-26]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yaml](.github/workflows/python-app.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [setup.py](setup.py)
- [testcases/test_un_rpyc.py](testcases/test_un_rpyc.py)
- [unrpyc.py](unrpyc.py)

</details>



This page explains how to install unrpyc and the different ways it can be used to decompile Ren'Py compiled script files (.rpyc). unrpyc provides three different usage modes: command-line tool, game injection, and Python library integration. For a general overview of what unrpyc is and what problem it solves, see [Overview](#1).

## System Requirements

unrpyc version 2.x requires:
- Python 3.9 or higher (checked in [unrpyc.py:333-336]())
- Compatible with Ren'Py 8.x down to 6.18.0 (with some limitations for older versions)

For Ren'Py 7.x or 6.x games, you should use unrpyc v1.x instead, which requires Python 2.7.

Sources: [unrpyc.py:333-336](), [README.md:76-90]()

## Installation Methods

### Method 1: Direct Repository Usage

The simplest way to use unrpyc is to clone or download the repository and run it directly:

```bash
git clone https://github.com/CensoredUsername/unrpyc.git
cd unrpyc
python unrpyc.py [options] file [file ...]
```

This method requires no formal installation but does require keeping the directory structure intact.

Sources: [README.md:35-40]()

### Method 2: Python Package Installation

You can install unrpyc as a Python package using pip:

```bash
# From repository
pip install git+https://github.com/CensoredUsername/unrpyc.git

# Or from a local clone
pip install .
```

The package setup is defined in [setup.py:7-17](), which installs the `unrpyc` module and makes the `unrpyc.py` script available in your path.

Sources: [setup.py:7-17]()

### Method 3: Game Injection Files

For game injection, download the pre-built files from the releases page:
- `un.rpyc` - The main injection file
- `bytecode.rpyb` - Alternative injection file

These files are placed directly in a Ren'Py game's `game` directory without requiring Python installation.

Sources: [README.md:177-181]()

## Usage Modes

**Title: unrpyc Usage Modes**
```mermaid
flowchart LR
    User["User"] --> A["Command Line\nUsage"]
    User --> B["Game Injection\nUsage"]
    User --> C["Library\nUsage"]
    
    A --> D["unrpyc.py"]
    B --> E1["un.rpyc"]
    B --> E2["bytecode.rpyb"]
    C --> F["decompile_rpyc()"]
    
    D & E1 & E2 & F --> G[".rpyc files"]
    G --> H["Decompilation\nProcess"]
    H --> I[".rpy files"]
```

Sources: [README.md:35-37](), [unrpyc.py:170-202](), [README.md:177-181]()

### 1. Command-line Usage

The command-line interface is implemented in [unrpyc.py:332-566]() and is the primary way to use unrpyc for batch decompilation. The basic syntax is:

```bash
python unrpyc.py [options] file [file ...]
```

Where `file` can be:
- Individual .rpyc files
- Directories containing .rpyc files (all .rpyc files in the directory and subdirectories will be processed)
- Wildcard patterns (e.g., `*.rpyc`)

Sources: [unrpyc.py:339-347](), [README.md:95-101]()

#### Command-line Options

The command-line arguments are defined in [unrpyc.py:340-426]() and include:

| Option | Description |
|--------|-------------|
| `-c, --clobber` | Overwrites output files if they already exist |
| `--try-harder` | Attempts workarounds against common obfuscation methods (slower) |
| `-p, --processes` | Number of processes to use for decompilation |
| `-t, --translate` | Changes dialogue language in decompiled scripts using translations in the game |
| `-d, --dump` | Instead of decompiling, pretty prints the AST to a file |
| `--no-init-offset` | Disables guessing of init offset statements |
| `--register-sl-displayable` | Registers custom Screen Language displayables |

For a complete list of options, run `python unrpyc.py --help`.

Sources: [unrpyc.py:340-426](), [README.md:104-162]()

**Title: Command-line Decompilation Process**
```mermaid
flowchart TD
    A[".rpyc file"] --> B["read_ast_from_file()\nRead file content"]
    B --> C{"Obfuscated?"}
    C -->|"Yes"| D["deobfuscate.read_ast()\nAttempt deobfuscation"]
    C -->|"No"| E["pickle_safe_loads()\nExtract AST"]
    D --> E
    E --> F["decompiler.pprint()\nGenerate code"]
    F --> G{"Output file exists?"}
    G -->|"Yes"| H{"--clobber option?"}
    H -->|"No"| J["Skip file"]
    H -->|"Yes"| K["Write to .rpy file"]
    G -->|"No"| K
```

Sources: [unrpyc.py:90-153](), [unrpyc.py:156-167](), [unrpyc.py:170-202]()

#### Examples

Decompile a single file:
```bash
python unrpyc.py script.rpyc
```

Decompile all .rpyc files in a directory and its subdirectories:
```bash
python unrpyc.py path/to/game/
```

Use translation to change the dialogue language:
```bash
python unrpyc.py -t french path/to/game/
```

Force overwrite of existing files:
```bash
python unrpyc.py -c script.rpyc
```

Use multiple processes for faster decompilation:
```bash
python unrpyc.py -p 4 path/to/game/
```

Sources: [README.md:164-167](), [unrpyc.py:483-489]()

### 2. Game Injection Usage

Game injection allows you to decompile scripts by placing a special file in a Ren'Py game's directory. When the game runs, it will automatically extract and decompile all script files.

**Title: Game Injection Process**
```mermaid
flowchart TD
    A["Download un.rpyc or\nbytecode.rpyb"] --> B["Place file in\ngame directory"]
    B --> C["Run the game"]
    C --> D["Automatic decompilation\nof all scripts"]
    D --> E["Check unrpyc.log.txt\nfor results"]
```

Sources: [README.md:177-181](), [testcases/test_un_rpyc.py:22-26]()

#### Steps for Game Injection

1. Download the appropriate version of `un.rpyc` or `bytecode.rpyb` from the releases page
   - Use version 2.x for Ren'Py 8 games
   - Use version 1.x for Ren'Py 6/7 games
2. Place the file in the `game` directory of the Ren'Py game
3. Run the game
4. The tool will automatically extract and decompile all game script files into the `game` directory
5. Check `unrpyc.log.txt` in the game directory for decompilation logs

This method is particularly useful when you don't have direct access to the command line or when dealing with games where the scripts are not easily accessible outside the game.

Sources: [README.md:177-181](), [testcases/test_un_rpyc.py:110-119]()

### 3. Library Usage

unrpyc can also be used as a Python library, allowing you to integrate it into your own tools or scripts.

The main function for decompiling is `decompile_rpyc` defined in [unrpyc.py:170-202]():

```python
decompile_rpyc(input_filename, context, overwrite=False, try_harder=False, dump=False,
              comparable=False, no_pyexpr=False, translator=None, init_offset=False,
              sl_custom_names=None)
```

The `Context` class defined in [unrpyc.py:51-81]() is used to store logs and results:

```python
context = unrpyc.Context()
context.log("Message")  # Add a log message
context.set_state("ok")  # Set the result state
context.set_error(exception)  # Set an error
```

Sources: [unrpyc.py:51-81](), [unrpyc.py:170-202](), [README.md:183-186]()

**Title: Library Usage Components**
```mermaid
classDiagram
    class Context {
        +log_contents[]
        +error
        +state
        +value
        +log(message)
        +set_error(error)
        +set_result(value)
        +set_state(state)
    }
    
    class DecompilationFunctions {
        +read_ast_from_file(in_file, context)
        +get_ast(in_file, try_harder, context)
        +decompile_rpyc(input_filename, context, ...)
    }
    
    class ParallelProcessing {
        +worker_tl(arg_tup)
        +worker_common(arg_tup)
        +run_workers(worker, common_args, private_args, parallelism)
    }
    
    DecompilationFunctions --> Context : uses
    ParallelProcessing --> DecompilationFunctions : uses
    ParallelProcessing --> Context : returns
```

Sources: [unrpyc.py:51-81](), [unrpyc.py:90-153](), [unrpyc.py:156-167](), [unrpyc.py:170-202](), [unrpyc.py:204-289]()

#### Example Library Usage

```python
import unrpyc
from pathlib import Path

# Create a context object to store logs and results
context = unrpyc.Context()

# Decompile a file
unrpyc.decompile_rpyc(Path("script.rpyc"), context, overwrite=True)

# Check if decompilation was successful
if context.state == "ok":
    print("Decompilation successful!")
else:
    print("Decompilation failed:", context.error)
    for line in context.log_contents:
        print(line)
```

Note: The README indicates that library usage "has changed with python 3 and might not work. This is under active development."

Sources: [unrpyc.py:170-202](), [README.md:183-186]()

## Troubleshooting

### Common Issues

- **File already exists**: By default, unrpyc will not overwrite existing files. Use the `-c/--clobber` option to force overwriting.
- **Decompilation errors**: Some files may fail to decompile due to obfuscation. Try using the `--try-harder` option.
- **Python version errors**: Make sure you're using Python 3.9+ for unrpyc v2.x.
- **Broken file header**: If you see a "bad header" error, try using the `--try-harder` option.

The decompilation results summary provides statistics about successful, failed, skipped, and broken files, with specific advice for addressing each type of issue.

Sources: [unrpyc.py:183-187](), [unrpyc.py:530-563](), [README.md:208-222]()

### Issue Reporting Guidelines

When reporting issues with unrpyc, include:
1. The version of unrpyc you're using
2. The version of Ren'Py that created the .rpyc files
3. Complete command line output or log files
4. The problematic .rpyc file if possible

For more information on reporting issues, see the README section on issue reports.

Sources: [README.md:207-225]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/__init__.py](decompiler/__init__.py)
- [decompiler/util.py](decompiler/util.py)
- [unrpyc.py](unrpyc.py)

</details>



This page provides a detailed explanation of the core architecture of the unrpyc decompiler system, focusing on how the primary components interact to transform compiled Ren'Py script files (`.rpyc`) back into human-readable Ren'Py script files (`.rpy`). For information about installation and usage, see [Installation and Usage](#2), and for specialized decompilers, see [Specialized Decompilers](#4).

## System Overview

The unrpyc system follows a modular architecture built around a core decompiler framework. It uses a visitor pattern for traversing the Abstract Syntax Tree (AST) extracted from compiled Ren'Py scripts, maintaining state during decompilation, and generating code that mirrors the original source.

### High-Level Architecture

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +print_node(ast)*
    }
    
    class Decompiler {
        +dispatch: Dispatcher
        +paired_with
        +in_init
        +dump(ast)
        +print_node(ast)
        +print_screen()
        +print_python()
        +print_menu()
        +print_if()
        +print_say()
    }
    
    class SL2Decompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_screen(ast)
        +print_displayable(ast)
    }
    
    class ATLDecompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_atl_rawmulti(ast)
        +print_atl_rawblock(ast)
    }
    
    class TestcaseDecompiler {
        +dispatch: Dispatcher
        +print_node(ast)
    }
    
    class Options {
        +indentation
        +log
        +translator
        +init_offset
        +sl_custom_names
    }
    
    class Dispatcher {
        +get(type, default)
        +__call__(name)
    }
    
    DecompilerBase <|-- Decompiler
    DecompilerBase <|-- SL2Decompiler
    DecompilerBase <|-- ATLDecompiler
    DecompilerBase <|-- TestcaseDecompiler
    
    Decompiler --> Dispatcher : uses
    SL2Decompiler --> Dispatcher : uses
    ATLDecompiler --> Dispatcher : uses
    TestcaseDecompiler --> Dispatcher : uses
    
    Decompiler --> Options : configured by
```

Sources: [decompiler/\_\_init\_\_.py:56-883](), [decompiler/util.py:34-204]()

### Decompilation Process Flow

```mermaid
flowchart TD
    A["Input .rpyc File"] --> B["read_ast_from_file()"]
    B --> C{"Is File Obfuscated?"}
    C -->|Yes| D["deobfuscate.read_ast()"]
    C -->|No| E["Extract AST"]
    D --> E
    E --> F["Create Decompiler Instance"]
    F --> G["decompiler.dump()"]
    G --> H["Process AST Nodes"]
    H --> I["Generate .rpy Output"]
    
    subgraph "Node Processing"
        J["print_node()"] --> K["Dispatcher.get()"]
        K --> L{"Node Type?"}
        L -->|"renpy.ast.Python"| M["print_python()"]
        L -->|"renpy.ast.Say"| N["print_say()"]
        L -->|"renpy.ast.Menu"| O["print_menu()"]
        L -->|"renpy.ast.If"| P["print_if()"]
        L -->|"renpy.ast.Screen"| Q["sl2decompiler.pprint()"]
        L -->|"renpy.ast.Testcase"| R["testcasedecompiler.pprint()"]
        L -->|"ATL node"| S["atldecompiler.pprint()"]
        L -->|"Other"| T["Specialized Handlers"]
    end
    
    H --> J
```

Sources: [unrpyc.py:90-153](), [unrpyc.py:156-167](), [unrpyc.py:170-202](), [decompiler/\_\_init\_\_.py:101-115](), [decompiler/\_\_init\_\_.py:116-126]()

## Core Components

### DecompilerBase

The `DecompilerBase` class serves as the foundation for all decompilers in the system. It provides the basic functionality for handling indentation, line numbers, and writing output.

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indentation
        +linenumber
        +indent_level
        +skip_indent_until_write
        +block_stack
        +index_stack
        +blank_line_queue
        +dump(ast, indent_level, linenumber, skip_indent_until_write)
        +increase_indent(amount)
        +write(string)
        +write_lines(lines)
        +save_state()
        +commit_state(state)
        +rollback_state(state)
        +advance_to_line(linenumber)
        +do_when_blank_line(m)
        +indent()
        +print_nodes(ast, extra_indent)
        +print_node(ast)*
        +print_unknown(ast)
    }
```

Sources: [decompiler/util.py:34-204]()

Key features of `DecompilerBase`:

1. **State Management**: Tracks decompilation state including indentation level, line numbers, and block contexts
2. **Output Control**: Methods for writing code with proper formatting
3. **Block Handling**: Support for processing nested blocks of code
4. **State Saving**: Can save and restore state for complex decompilation scenarios

### Decompiler

The `Decompiler` class extends `DecompilerBase` to implement the primary decompilation logic for Ren'Py scripts. It uses a dispatcher to handle different AST node types.

```mermaid
classDiagram
    class Decompiler {
        +dispatch: Dispatcher
        +paired_with
        +say_inside_menu
        +label_inside_menu
        +in_init
        +missing_init
        +init_offset
        +most_lines_behind
        +last_lines_behind
        +dump(ast)
        +print_node(ast)
        +print_atl(ast)
        +print_imspec(imspec)
        +print_image(ast)
        +print_transform(ast)
        +print_show(ast)
        +print_showlayer(ast)
        +print_scene(ast)
        +print_hide(ast)
        +print_with(ast)
        +print_camera(ast)
        +print_label(ast)
        +print_jump(ast)
        +print_call(ast)
        +print_return(ast)
        +print_if(ast)
        +print_while(ast)
        +print_pass(ast)
        +print_init(ast)
        +print_menu(ast)
        +print_python(ast)
        +print_earlypython(ast)
        +print_define(ast)
        +print_default(ast)
        +say_belongs_to_menu(say, menu)
        +print_say(ast, inmenu)
        +print_userstatement(ast)
        +print_lex(lex)
        +print_style(ast)
        +print_translate(ast)
        +print_endtranslate(ast)
        +print_translatestring(ast)
        +print_translateblock(ast)
        +print_screen(ast)
        +print_testcase(ast)
        +print_unknown(ast)
    }
```

Sources: [decompiler/\_\_init\_\_.py:56-883]()

The `Decompiler` class handles:

1. **AST Node Processing**: Methods for each type of Ren'Py script element (dialogs, menus, if statements, etc.)
2. **Context Management**: Tracking initialization blocks, paired statements, and other context-sensitive features
3. **Code Generation**: Converting AST nodes into properly formatted Ren'Py code
4. **Integration with specialized decompilers**: Delegating to specialized decompilers for complex language features

### Dispatcher System

The `Dispatcher` class implements a visitor pattern by mapping AST node types to handler methods.

```mermaid
flowchart LR
    A["AST Node"] --> B["Decompiler.print_node()"]
    B --> C["Dispatcher.get(node_type)"]
    C --> D{"Handler Found?"}
    D -->|Yes| E["Call Specialized Handler"]
    D -->|No| F["Call print_unknown()"]
    
    subgraph "Handler Registration"
        G["@dispatch(renpy.ast.NodeType)"] --> H["def print_nodetype(self, ast):"]
        H --> I["Handler Implementation"]
    end
```

Sources: [decompiler/\_\_init\_\_.py:116-126](), [decompiler/util.py:616-621]()

The dispatcher system works by:

1. Registering handler methods using the `@dispatch` decorator
2. Looking up the appropriate handler for each node type during traversal
3. Falling back to `print_unknown` for unrecognized node types

### Configuration System

The `Options` class provides a centralized way to configure the decompilation process.

```mermaid
classDiagram
    class OptionBase {
        +indentation
        +log
    }
    
    class Options {
        +translator
        +init_offset
        +sl_custom_names
    }
    
    OptionBase <|-- Options
```

Sources: [decompiler/\_\_init\_\_.py:40-49](), [decompiler/util.py:28-32]()

Configuration options include:

1. **Indentation**: Controls code formatting (default is 4 spaces)
2. **Logging**: Captures messages during decompilation
3. **Translation**: Enables language translation in decompiled scripts
4. **Init Offset**: Controls initialization priority handling
5. **Custom Screen Language Names**: Supports custom displayables in Screen Language

## Decompilation Process

The decompilation process consists of several key phases:

### 1. AST Extraction

```mermaid
flowchart TD
    A["Input .rpyc File"] --> B["read_ast_from_file()"]
    B --> C{"RENPY RPC2 Header?"}
    C -->|Yes| D["Parse Archive Structure"]
    C -->|No| E["Treat as RPYC v1"]
    D --> F["Extract Contents from Slot 1"]
    E --> G["Use Raw Contents"]
    F & G --> H["Decompress with zlib"]
    H --> I["Load with pickle_safe_loads()"]
    I --> J["Return AST"]
```

Sources: [unrpyc.py:90-153](), [unrpyc.py:156-167]()

This phase:
1. Reads the RPYC file and determines its format (v1 or v2)
2. Extracts the compressed pickle blob containing the AST
3. Safely unpickles the content to obtain the AST
4. Handles potential obfuscation if requested

### 2. AST Traversal and Code Generation

```mermaid
flowchart TD
    A["AST Root"] --> B["Decompiler.dump()"]
    B --> C["Apply Translation if Requested"]
    C --> D["Set init_offset if Requested"]
    D --> E["print_nodes() on Root"]
    E --> F["Process Each Node"]
    F --> G["Advance to Line Number"]
    G --> H["print_node() with Dispatcher"]
    H --> I["Write to Output File"]
    I --> J["Add Attribution Comment"]
```

Sources: [decompiler/\_\_init\_\_.py:101-115](), [decompiler/\_\_init\_\_.py:162-883]()

This phase:
1. Configures the decompiler with options
2. Applies translation if requested
3. Sets initialization offsets if requested
4. Traverses the AST in depth-first order
5. Generates code for each node type
6. Handles line numbers and indentation
7. Adds the attribution comment

## Implementation Highlights

### Visitor Pattern via Dispatcher

The system uses a visitor pattern implementation through the `Dispatcher` class:

```mermaid
classDiagram
    class Dispatcher {
        +get(type, default)
        +__call__(name)
    }
    
    class Decompiler {
        +dispatch: Dispatcher
        +print_node(ast)
    }
    
    Decompiler --> Dispatcher : uses
    
    note for Dispatcher "Maps AST node types\nto handler methods"
```

Sources: [decompiler/util.py:616-621](), [decompiler/\_\_init\_\_.py:63]()

Usage example:
- The `@dispatch(renpy.ast.Python)` decorator registers `print_python` as the handler for Python nodes
- When `print_node` encounters a Python node, it calls `dispatch.get(type(ast), type(self).print_unknown)(self, ast)`
- This dynamically selects the appropriate handler method

### State Management

The decompiler maintains state during traversal to handle complex decompilation scenarios:

```mermaid
flowchart TD
    A["save_state()"] --> B["Store Current State"]
    B --> C["Create Temporary Output Buffer"]
    
    D["commit_state()"] --> E["Copy Buffer to Original Output"]
    
    F["rollback_state()"] --> G["Restore Original State"]
    
    H["Decompilation Process"] --> I{"Complex Case?"}
    I -->|Yes| J["Save State"]
    J --> K["Try Decompilation Approach"]
    K --> L{"Successful?"}
    L -->|Yes| M["Commit State"]
    L -->|No| N["Rollback State"]
    N --> O["Try Alternative Approach"]
```

Sources: [decompiler/\_\_init\_\_.py:83-99](), [decompiler/util.py:101-134]()

This state management allows the decompiler to:
1. Try multiple approaches for complex cases (like menu statements with embedded say statements)
2. Roll back to a previous state if a decompilation approach doesn't work
3. Maintain proper context across nested blocks and statements

## Usage in the System

The core architecture components are used in the following sequence for decompilation:

1. `unrpyc.py` reads the AST from RPYC files
2. Creates an instance of `Decompiler` with configured options
3. Calls `decompiler.pprint()` to decompile the AST
4. The decompiler traverses the AST and generates code
5. The output is written to the target RPY file

Sources: [unrpyc.py:170-202](), [decompiler/\_\_init\_\_.py:51-52]()

## Integration with Specialized Decompilers

The main `Decompiler` delegates to specialized decompilers for complex language features:

```mermaid
flowchart LR
    A["Decompiler.print_node()"] --> B{"Node Type?"}
    B -->|"Screen"| C["Decompiler.print_screen()"]
    B -->|"ATL"| D["Decompiler.print_atl()"]
    B -->|"Testcase"| E["Decompiler.print_testcase()"]
    
    C --> F["sl2decompiler.pprint()"]
    D --> G["atldecompiler.pprint()"]
    E --> H["testcasedecompiler.pprint()"]
```

Sources: [decompiler/\_\_init\_\_.py:127-135](), [decompiler/\_\_init\_\_.py:851-883]()

This modular approach allows specialized decompilers to handle complex language features while maintaining a clean architecture.

---

# Page: DecompilerBase and Utilities

# DecompilerBase and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/util.py](decompiler/util.py)

</details>



## Purpose and Scope

This page documents the foundation classes and utility functions that form the core of the unrpyc decompilation system. The `DecompilerBase` class serves as the abstract base class for all specialized decompilers, while various utility functions and classes provide essential support for text processing, parsing, and code generation. For information about the specific decompiler implementations that extend this base class, see [Decompiler Implementation](#3.2) and [Specialized Decompilers](#4).

## DecompilerBase Class

The `DecompilerBase` class provides the foundation for all decompilers in the system. It handles core functionality such as output management, indentation, state tracking, and node traversal.

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options: OptionBase
        +indentation
        +linenumber
        +indent_level
        +skip_indent_until_write
        +block_stack
        +index_stack
        +blank_line_queue
        +dump(ast, indent_level, linenumber, skip_indent_until_write)
        +increase_indent(amount)
        +write(string)
        +write_lines(lines)
        +save_state()
        +commit_state(state)
        +rollback_state(state)
        +advance_to_line(linenumber)
        +do_when_blank_line(m)
        +indent()
        +print_nodes(ast, extra_indent)
        +print_debug(message)
        +write_failure(message)
        +print_unknown(ast)
        +print_node(ast)*
    }
    
    class OptionBase {
        +indentation
        +log
    }
    
    DecompilerBase --> OptionBase : uses
```

Sources: [decompiler/util.py:34-203]()

### Constructor and Configuration

The `DecompilerBase` constructor initializes the decompiler with an output file and configuration options. By default, it uses `stdout` if no output file is specified.

```python
def __init__(self, out_file=None, options=OptionBase()):
    self.out_file = out_file or sys.stdout
    self.options = options
    self.indentation = options.indentation
    # ...tracking state properties...
```

Key instance variables include:
- `out_file`: The file object where decompiled code is written
- `options`: Configuration options from an `OptionBase` instance
- `indentation`: String used for indentation (default: four spaces)
- `linenumber`: Tracks the current line being written
- `indent_level`: Current indentation level
- `skip_indent_until_write`: Flag to control indentation behavior
- `block_stack` and `index_stack`: Track node hierarchy during traversal

Sources: [decompiler/util.py:35-59]()

### State Management and Output Handling

`DecompilerBase` provides several methods for managing the decompiler's state and controlling output:

```mermaid
flowchart TB
    subgraph "State Management"
        A["save_state()"] --> B["StringIO Buffer"]
        B --> C{"Continue or Rollback?"}
        C -->|"Continue"| D["commit_state()"]
        C -->|"Rollback"| E["rollback_state()"]
        D --> F["Original Output"]
        E --> F
    end
    
    subgraph "Output Control"
        G["write(string)"] --> H["Write to output file"]
        I["indent()"] --> J["Add newline + indentation"]
        K["write_lines(lines)"] --> L["Add indented lines"]
        M["advance_to_line(n)"] --> N["Add blank lines"]
    end
```

Key methods include:

- `write(string)`: Writes a string to the output file
- `indent()`: Adds a newline and proper indentation to the output
- `write_lines(lines)`: Writes multiple lines with proper indentation
- `save_state()`: Saves the current decompiler state
- `commit_state(state)`: Commits changes made since a saved state
- `rollback_state(state)`: Rolls back to a previously saved state
- `advance_to_line(linenumber)`: Advances output to a specific line number

The state management methods enable speculative decompilation, allowing the decompiler to try different approaches and commit only the successful ones.

Sources: [decompiler/util.py:85-146](), [decompiler/util.py:101-133]()

### Node Traversal and Processing

The `DecompilerBase` includes methods for traversing and processing AST nodes:

- `dump(ast, indent_level, linenumber, skip_indent_until_write)`: Entry point for decompiling an AST
- `print_nodes(ast, extra_indent)`: Processes a list of AST nodes
- `print_node(ast)`: Abstract method that must be implemented by subclasses to process a specific AST node
- `print_unknown(ast)`: Fallback for handling unknown AST nodes

The class also provides context tracking through properties:
- `block`: Current block being processed
- `parent`: Parent node of the current node
- `index`: Index of the current node within its parent block

Sources: [decompiler/util.py:61-74](), [decompiler/util.py:162-202]()

## Utility Classes

The decompiler system includes several utility classes that support the decompilation process.

### OptionBase

A simple class for storing decompiler configuration options:

```python
class OptionBase:
    def __init__(self, indentation="    ", log=None):
        self.indentation = indentation
        self.log = [] if log is None else log
```

Sources: [decompiler/util.py:28-32]()

### First Class

The `First` class provides an elegant way to handle situations where the first item in a loop needs special treatment. It returns a specified value on first access and a different value on subsequent accesses.

```python
class First:
    def __init__(self, yes_value=True, no_value=False):
        self.yes_value = yes_value
        self.no_value = no_value
        self.first = True

    def __call__(self):
        if self.first:
            self.first = False
            return self.yes_value
        else:
            return self.no_value
```

This is commonly used for handling separators in string concatenation, where the first item shouldn't have a separator.

Sources: [decompiler/util.py:205-220]()

### WordConcatenator

The `WordConcatenator` class handles whitespace preservation in expression concatenation, which is important for maintaining compatibility with older Ren'Py versions that included trailing whitespace in expressions.

```python
class WordConcatenator(object):
    def __init__(self, needs_space, reorderable=False):
        self.words = []
        self.needs_space = needs_space
        self.reorderable = reorderable
```

Sources: [decompiler/util.py:591-613]()

### Dispatcher

The `Dispatcher` class is a dictionary subclass that facilitates method dispatching using decorators. It's used to map AST node types to their corresponding handler methods in decompilers.

```python
class Dispatcher(dict):
    def __call__(self, name):
        def closure(func):
            self[name] = func
            return func
        return closure
```

This allows for a clean separation of node handling logic in decompiler implementations:

```python
dispatch = Dispatcher()

@dispatch('say')
def print_say(self, ast):
    # Say statement handling
    ...
```

Sources: [decompiler/util.py:616-621]()

### Lexer

The `Lexer` class provides parsing functionality for Ren'Py expressions. It handles the complexities of Ren'Py's syntax, including:

- Parsing Python strings and containers
- Identifying keywords and names
- Validating simple expressions
- Splitting text into logical lines

This is essential for ensuring that decompiled code can be correctly re-parsed by Ren'Py.

```mermaid
flowchart TB
    A["Lexer(string)"] --> B{"Type?"}
    B -->|"String"| C["python_string()"]
    B -->|"Container"| D["container()"]
    B -->|"Number"| E["number()"]
    B -->|"Word"| F["word()"]
    B -->|"Simple Expression"| G["simple_expression()"]
    H["split_logical_lines()"] --> I["Split into logical lines"]
    
    C & D & E & F --> J["Advance position"]
    G --> K["Validate expression"]
```

Sources: [decompiler/util.py:427-586]()

## Utility Functions

The `decompiler/util.py` file provides several important utility functions that support the decompilation process.

### Parameter and Argument Reconstruction

Two key functions help reconstruct function parameter and argument information:

- `reconstruct_paraminfo(paraminfo)`: Reconstructs function parameter declarations
- `reconstruct_arginfo(arginfo)`: Reconstructs function call arguments

These functions handle different Ren'Py versions and Python parameter styles, including:
- Python 2-style parameters (Ren'Py 7.4 and below)
- PEP 448 compliant parameters (Ren'Py 7.5 and above)
- Positional-only parameters using the `/` syntax
- Keyword-only parameters using the `*` syntax

Sources: [decompiler/util.py:222-393]()

### String Processing

Several functions handle string processing and encoding:

- `string_escape(s)`: Basic string escaping
- `encode_say_string(s)`: Encodes strings for Ren'Py say statements
- `say_get_code(ast, inmenu)`: Extracts code from say statement AST nodes

Sources: [decompiler/util.py:395-399](), [decompiler/util.py:624-674]()

### Expression Validation

The `simple_expression_guard(s)` function ensures that an expression can be properly parsed by Ren'Py's simple expression parser. If not, it wraps the expression in parentheses.

```python
def simple_expression_guard(s):
    s = s.strip()
    if Lexer(s).simple_expression():
        return s
    else:
        return f'({s})'
```

Sources: [decompiler/util.py:410-422]()

## Integration with the Decompiler System

The `DecompilerBase` class and utilities form the foundation upon which specialized decompilers are built. The inheritance relationship is illustrated below:

```mermaid
classDiagram
    class DecompilerBase {
        +dump(ast)*
        +print_node(ast)*
    }
    
    class Decompiler {
        +print_node(ast)
        +print_say()
        +print_python()
        +print_menu()
        +print_if()
        +other_methods...
    }
    
    class SL2Decompiler {
        +print_node(ast)
        +print_screen()
        +print_displayable()
    }
    
    class ATLDecompiler {
        +print_node(ast)
        +print_atl_rawmulti()
        +print_atl_rawblock()
    }
    
    class TestcaseDecompiler {
        +print_node(ast)
        +print_testcase()
    }
    
    DecompilerBase <|-- Decompiler
    DecompilerBase <|-- SL2Decompiler
    DecompilerBase <|-- ATLDecompiler
    DecompilerBase <|-- TestcaseDecompiler
```

The `DecompilerBase` provides the core functionality, while specialized subclasses implement the `print_node` method and additional methods for handling specific types of Ren'Py script elements.

During the decompilation process:

1. The main decompiler parses the AST of a `.rpyc` file
2. For each AST node, it determines which specialized decompiler should handle it
3. The appropriate decompiler's `print_node` method processes the node
4. Utility functions assist with parameter reconstruction, string encoding, and expression validation
5. The decompiled code is written to the output file

Sources: [decompiler/util.py:34-203]()

## Summary

The `DecompilerBase` class and associated utilities form the foundation of the unrpyc decompilation system. They provide:

1. A consistent interface for all decompilers through an abstract base class
2. State management mechanisms for output generation and traversal
3. Utility functions to handle the intricacies of Ren'Py syntax
4. Specialized classes for common tasks like expression parsing and method dispatching

This infrastructure enables the specialized decompilers to focus on their specific domains (regular script, screen language, ATL, etc.) while sharing common functionality through inheritance and utility functions.

---

# Page: Decompiler Implementation

# Decompiler Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/__init__.py](decompiler/__init__.py)

</details>



This document details the core implementation of the unrpyc decompiler that handles the conversion of Ren'Py abstract syntax tree (AST) nodes back into human-readable script. For information about the base decompiler functionality, see [DecompilerBase and Utilities](#3.1).

## Overview

The main decompiler implementation, defined in `decompiler/__init__.py`, contains the logic to transform Ren'Py's internal AST representation back into readable script code. It uses a dispatcher pattern to map different AST node types to their corresponding handler methods.

```mermaid
classDiagram
    DecompilerBase <|-- Decompiler
    Decompiler o-- Dispatcher
    Decompiler o-- Options
    
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +print_node(ast)*
    }
    
    class Decompiler {
        +dispatch: Dispatcher
        +paired_with
        +in_init
        +missing_init
        +init_offset
        +dump(ast)
        +print_node(ast)
        +print_* methods for AST nodes
    }
    
    class Dispatcher {
        +get(type, default)
    }
    
    class Options {
        +indentation
        +log
        +translator
        +init_offset
        +sl_custom_names
    }
```

Sources: [decompiler/__init__.py:56-126]()

## Core Functionality

### The `Decompiler` Class

The `Decompiler` class extends `DecompilerBase` to provide specialized handling for Ren'Py script elements. It maintains state information during decompilation to handle context-dependent constructs like paired statements, init blocks, and menus with embedded dialogue.

Key state attributes include:
- `paired_with`: Tracks "with" statements that are part of another statement
- `say_inside_menu`: Stores a say statement that belongs in a menu
- `label_inside_menu`: Tracks a label that belongs to a menu
- `in_init`: Indicates whether we're inside an init block
- `missing_init`: Flags when a required init block is missing
- `init_offset`: Tracks the current init offset value

Sources: [decompiler/__init__.py:56-75]()

### State Management

The decompiler implements state management methods to handle complex constructs where backtracking might be necessary:

```mermaid
flowchart TD
    A["Decompiler.save_state()"] --> B["Captures current state"]
    B --> C["Returns tuple with all state variables"]
    
    D["Decompiler.commit_state()"] --> E["Accepts previously saved state"]
    E --> F["Keeps changes but confirms state"]
    
    G["Decompiler.rollback_state()"] --> H["Accepts previously saved state"]
    H --> I["Reverts all changes since save_state()"]
```

This state management is critical for handling complex constructs like menus with embedded dialogue, where the decompiler may need to try inserting a say statement and then roll back if it causes line number inconsistencies.

Sources: [decompiler/__init__.py:77-99]()

### Decompilation Process

The main decompilation process is handled by the `dump` method, which coordinates the traversal of the AST:

```mermaid
flowchart TD
    A["dump(ast)"] --> B{"Has translator?"}
    B -->|"Yes"| C["Translate dialogue"]
    B -->|"No"| D["Skip translation"]
    C --> E{"init_offset enabled?"}
    D --> E
    E -->|"Yes"| F["Calculate best init offset"]
    E -->|"No"| G["Skip offset calculation"]
    F --> H["Process AST nodes"]
    G --> H
    H --> I["Process blank line queue"]
    I --> J["Write attribution comment"]
```

Sources: [decompiler/__init__.py:101-114]()

## AST Node Dispatching

The central mechanism of the decompiler is the dispatch system, which routes AST nodes to their specific handlers:

```mermaid
flowchart TD
    A["AST Node"] --> B["Decompiler.print_node()"]
    B --> C["Advance to correct line number"]
    C --> D{"Node type lookup"}
    D -->|"renpy.ast.Say"| E["print_say()"]
    D -->|"renpy.ast.If"| F["print_if()"]
    D -->|"renpy.ast.Menu"| G["print_menu()"]
    D -->|"renpy.ast.Python"| H["print_python()"]
    D -->|"renpy.ast.Screen"| I["SL2Decompiler"]
    D -->|"Other types"| J["Other handlers"]
    D -->|"Unknown"| K["print_unknown()"]
```

The `dispatch` class attribute is a `Dispatcher` instance that maps AST node types to their corresponding handler methods, allowing for easy extension with new node types.

Sources: [decompiler/__init__.py:116-125](), [decompiler/__init__.py:63-63]()

## Node Handler Categories

The decompiler implements handlers for various categories of Ren'Py script elements:

### Displayable Handlers

Methods for handling Ren'Py displayables, including:
- `print_imspec`: Formats image specifications
- `print_image`: Handles image declarations
- `print_transform`: Processes transform declarations

Sources: [decompiler/__init__.py:138-197]()

### Director Handlers

Handlers for directing-related statements:
- `print_show`: Handles show statements
- `print_showlayer`: Processes showlayer statements
- `print_scene`: Handles scene statements
- `print_hide`: Processes hide statements
- `print_with`: Handles with statements
- `print_camera`: Processes camera statements

Sources: [decompiler/__init__.py:200-303]()

### Flow Control Handlers

Methods for handling flow control constructs:
- `print_label`: Processes label declarations
- `print_jump`: Handles jump statements
- `print_call`: Processes call statements
- `print_return`: Handles return statements
- `print_if`: Processes if/elif/else blocks
- `print_while`: Handles while loops
- `print_pass`: Processes pass statements

Sources: [decompiler/__init__.py:305-441]()

### Programming Handlers

Handlers for programming-related statements:
- `print_python`: Processes Python code blocks
- `print_earlypython`: Handles early Python blocks
- `print_define`: Processes variable definitions
- `print_default`: Handles default variable assignments

Sources: [decompiler/__init__.py:630-708]()

### Special Handlers

Specialized handlers for particular Ren'Py constructs:
- `print_say`: Processes dialogue statements
- `print_userstatement`: Handles custom statements
- `print_style`: Processes style declarations

Sources: [decompiler/__init__.py:710-794]()

### Translation Handlers

Methods for handling translation-related constructs:
- `print_translate`: Processes translate blocks
- `print_translatestring`: Handles string translations
- `print_translateblock`: Processes translate Python/style blocks

Sources: [decompiler/__init__.py:797-848]()

### Specialized Language Handlers

Handlers that delegate to specialized decompilers:
- `print_screen`: Delegates to the SL2Decompiler for screen language
- `print_atl`: Delegates to the ATLDecompiler for animation and transform language
- `print_testcase`: Delegates to the TestcaseDecompiler for testcase blocks

Sources: [decompiler/__init__.py:127-135](), [decompiler/__init__.py:852-890]()

## Menu and Dialogue Handling

One of the most complex aspects of the decompiler is handling dialogue within menus, which requires careful state management:

```mermaid
flowchart TD
    A["print_say() called"] --> B{"Is this say\ninside a menu?"}
    B -->|"Yes"| C["Already being\nprocessed as menu item"]
    B -->|"No"| D{"Does this say\nbelong to the next menu?"}
    D -->|"Yes"| E["Store in say_inside_menu\nfor later processing"]
    D -->|"No"| F["Print say statement normally"]
    
    G["print_menu() called"] --> H["Print menu statement"]
    H --> I{"Is there a label\nfor this menu?"}
    I -->|"Yes"| J["Include label name\nin menu statement"]
    I -->|"No"| K["Continue with menu items"]
    J --> K
    K --> L{"For each menu item"}
    L --> M{"Is there a stored\nsay statement?"}
    M -->|"Yes"| N["Try to print say\nbefore this item"]
    M -->|"No"| O["Continue with item"]
    N --> P{"Did say fit\nwithout disrupting\nline numbers?"}
    P -->|"Yes"| Q["Keep say here"]
    P -->|"No"| R["Roll back state\nand try next item"]
    Q --> S["Print menu item"]
    R --> S
    O --> S
    S --> L
    L -->|"All items processed"| T{"Say still not placed?"}
    T -->|"Yes"| U["Print say after all items"]
    T -->|"No"| V["Menu complete"]
```

This complex logic allows the decompiler to correctly position dialogue statements that appear within menu contexts, maintaining proper line numbering and code structure.

Sources: [decompiler/__init__.py:533-626](), [decompiler/__init__.py:715-735]()

## Init Block Handling

The decompiler includes specialized logic for handling Ren'Py's init blocks, which are used for initialization code:

```mermaid
flowchart TD
    A["AST node requires init"] --> B["require_init() called"]
    B --> C{"Currently inside\nan init block?"}
    C -->|"Yes"| D["Continue normally"]
    C -->|"No"| E["Set missing_init flag"]
    
    F["print_init() called"] --> G["Set in_init to true"]
    G --> H{"Is this a simple init\nwith single statement?"}
    H -->|"Yes"| I["Print contained\nstatement directly"]
    H -->|"No"| J["Print init statement\nwith priority"]
    J --> K["Process child nodes"]
    I --> L["Restore previous in_init state"]
    K --> L
```

The decompiler can detect when statements should be inside init blocks and handle various forms of init declarations, including implicit init blocks for certain statement types.

Sources: [decompiler/__init__.py:442-531]()

## Additional Utilities

The decompiler implements several utility methods to support its operation:

- `advance_to_line`: Tracks line numbering to maintain correct source positions
- `should_come_before`: Determines ordering of statements based on line numbers
- `set_best_init_offset`: Calculates the optimal init offset value
- `set_init_offset`: Sets the init offset value when needed

Sources: [decompiler/__init__.py:77-81](), [decompiler/__init__.py:440-481]()

## Main API

The decompiler provides a simple API interface through the following elements:

- `Options` class: Configures decompilation options
- `pprint` function: Main entry point for decompilation

```python
# Example usage
options = Options(indentation="    ", translator=my_translator)
pprint(output_file, ast_tree, options)
```

Sources: [decompiler/__init__.py:39-52]()

## Integration with Specialized Decompilers

The main decompiler integrates with specialized decompilers for specific language constructs:

```mermaid
flowchart TD
    A["Decompiler"] --> B{"Node type?"}
    B -->|"Screen Language"| C["SL2Decompiler"]
    B -->|"ATL"| D["ATLDecompiler"]
    B -->|"Testcase"| E["TestcaseDecompiler"]
    
    C --> F["Decompiled Screen Code"]
    D --> G["Decompiled Animation Code"]
    E --> H["Decompiled Testcase Code"]
    
    I["Combined Output"] <-- F
    I <-- G
    I <-- H
    A --> I
```

This modular approach allows each specialized language component to be handled by a dedicated decompiler while maintaining a unified interface.

Sources: [decompiler/__init__.py:127-135](), [decompiler/__init__.py:852-882]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unrpyc.py](unrpyc.py)

</details>



This document describes the command-line interface (CLI) of unrpyc, which provides a way to decompile Ren'Py compiled script files (`.rpyc` and `.rpymc`) from the command line. For information about using unrpyc as a library or via game injection, see [Installation and Usage](#2).

## Overview

The command-line interface is implemented in the `unrpyc.py` file, which serves as the main entry point for command-line decompilation tasks. The CLI supports various options that allow users to control the decompilation process, including handling multiple files, enabling parallel processing, and controlling output behavior.

```mermaid
flowchart TD
    subgraph "Command-Line Interface Components"
        A["main()"] --> B["Argument Parsing"]
        B --> C["File Discovery"]
        C --> D["Multiprocessing"]
        D --> D1["worker_tl()"]
        D --> D2["worker_common()"]
        D1 & D2 --> E["Results Summary"]
    end
```

Sources: [unrpyc.py:332-566]()

## Command Line Usage

### Basic Usage

The basic syntax for using unrpyc from the command line is:

```
python unrpyc.py [options] file [file ...]
```

Where `file` can be one or more `.rpyc` or `.rpymc` files, or directories containing such files. The tool will automatically discover all compatible files in specified directories and process them.

### Command Line Options

unrpyc provides several command-line options to customize the decompilation process:

| Option | Description |
|--------|-------------|
| `-c, --clobber` | Overwrites output files if they already exist |
| `--try-harder` | Tries workarounds against common obfuscation methods (slower) |
| `-p, --processes N` | Specifies the number of parallel processes to use |
| `-d, --dump` | Outputs an AST dump instead of decompiled code |
| `--comparable` | For AST dumps only: removes elements that change between identical code runs |
| `--no-pyexpr` | For AST dumps only: disables special handling of PyExpr objects |
| `--no-init-offset` | Disables insertion of init offset statements in output |
| `--register-sl-displayable` | Registers custom Screen Language displayables |
| `-t, --translate LANG` | Translates dialogue to specified language |
| `--version` | Displays version information |

Sources: [unrpyc.py:338-429]()

## Processing Architecture

The CLI uses a worker-based architecture to process files, with support for multiprocessing to improve performance.

```mermaid
flowchart TB
    subgraph "CLI Processing Flow"
        A["User Input"] --> B["ArgParser"]
        B --> C["File Discovery"]
        
        subgraph "Processing Pipeline" 
            C --> D{{"Translation Requested?"}}
            D -->|"Yes"| E["Translation Analysis\n(worker_tl)"]
            E --> F["Compile Translations"]
            F --> G["Decompilation\n(worker_common)"]
            D -->|"No"| G
        end
        
        G --> H["Results Summary"]
        H --> I["Output Files"]
    end
```

Sources: [unrpyc.py:332-566](), [unrpyc.py:204-229](), [unrpyc.py:233-257]()

### Context Management

The CLI uses a `Context` class to track the state and output of each worker process. This allows for organized logging, error handling, and result tracking.

```mermaid
classDiagram
    class Context {
        +log_contents: list
        +error: Exception
        +state: str
        +value: Any
        +log(message)
        +set_error(error)
        +set_result(value)
        +set_state(state)
    }
```

Sources: [unrpyc.py:51-81]()

### Multiprocessing Implementation

The CLI implements multiprocessing to handle decompilation of multiple files concurrently:

```mermaid
flowchart LR
    subgraph "Multiprocessing Architecture"
        A["run_workers()"] --> B["Create Process Pool"]
        B --> W1["Worker Process 1"]
        B --> W2["Worker Process 2"]
        B --> WN["Worker Process N"]
        
        W1 & W2 & WN --> C["Collect Results"]
        C --> D["Print Logs"]
        D --> E["Return Results"]
    end
```

Sources: [unrpyc.py:260-289]()

## File Processing Flow

The CLI processes files in the following sequence:

1. **Input Validation**: Checks that the provided arguments are valid
2. **File Discovery**: Finds all `.rpyc` and `.rpymc` files in the provided paths 
3. **File Sorting**: Sorts files by size (largest first) for efficient processing
4. **Translation Pass** (if requested): Gathers translation data from all files
5. **Decompilation Pass**: Decompiles each file in parallel
6. **Results Summary**: Summarizes the results of the decompilation process

```mermaid
flowchart TD
    A["Start"] --> B["Parse Arguments"]
    B --> C["Discover Files"]
    C --> D["Sort Files by Size"]
    D --> E{{"Translation Requested?"}}
    
    E -->|"Yes"| F["Run Translation Analysis"]
    F --> G["Compile Translation Data"]
    G --> H["Run Decompilation"]
    
    E -->|"No"| H
    
    H --> I["Generate Results Summary"]
    I --> J["End"]
```

Sources: [unrpyc.py:448-565]()

## Input File Processing

The CLI supports several methods for specifying input files:

```mermaid
flowchart TD
    A["CLI Arguments"] --> B["Direct File Paths"]
    A --> C["Directory Paths"]
    A --> D["Wildcard Patterns"]
    
    B & C & D --> E["glob_or_complain()"]
    E --> F["traverse()"]
    F --> G["List of .rpyc/.rpymc Files"]
```

Sources: [unrpyc.py:448-465]()

### File Processing Functions

The file processing is handled by two main worker functions:

1. `worker_tl`: Extracts translation data from `.rpyc` files
2. `worker_common`: Performs the actual decompilation

Both workers use the `Context` class to track their state and output.

Sources: [unrpyc.py:204-229](), [unrpyc.py:233-257]()

## Error Handling and Results Reporting

The CLI provides detailed error handling and results reporting:

1. Files are categorized as:
   - Successfully decompiled
   - Skipped (output file already exists)
   - Failed (errors during decompilation)
   - Broken (incorrect file header)

2. Appropriate messages are displayed for each scenario, including suggestions for resolving issues (e.g., using `--clobber` or `--try-harder`).

Sources: [unrpyc.py:530-563]()

## Command Line Arguments to Decompiler Options

The following diagram shows how command line arguments are translated into options for the decompiler:

```mermaid
flowchart LR
    subgraph "CLI Arguments"
        A1["--clobber"]
        A2["--try-harder"]
        A3["--dump"]
        A4["--no-pyexpr"]
        A5["--comparable"]
        A6["--no-init-offset"]
        A7["--register-sl-displayable"]
        A8["--translate"]
    end
    
    subgraph "Decompiler Function Parameters"
        B1["overwrite"]
        B2["try_harder"]
        B3["dump"]
        B4["no_pyexpr"]
        B5["comparable"]
        B6["init_offset"]
        B7["sl_custom_names"]
        B8["translator"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 -->|"inverted"| B6
    A7 -->|"parsed"| B7
    A8 -->|"processed"| B8
```

Sources: [unrpyc.py:170-202](), [unrpyc.py:246-250]()

## Examples

### Basic Usage Examples

1. Decompile a single file:
   ```
   python unrpyc.py game/script.rpyc
   ```

2. Decompile all RPY files in a directory:
   ```
   python unrpyc.py game/
   ```

3. Decompile with obfuscation workarounds:
   ```
   python unrpyc.py --try-harder game/script.rpyc
   ```

4. Overwrite existing files:
   ```
   python unrpyc.py --clobber game/
   ```

5. Use a specific number of processes:
   ```
   python unrpyc.py -p 4 game/
   ```

6. Dump AST instead of decompiling:
   ```
   python unrpyc.py -d game/script.rpyc
   ```

7. Translate while decompiling:
   ```
   python unrpyc.py -t chinese game/
   ```

8. Register a custom Screen Language displayable:
   ```
   python unrpyc.py --register-sl-displayable MyDisplayable=custom-1 game/
   ```

Sources: [unrpyc.py:338-429]()

## Troubleshooting

The CLI provides clear error messages for common issues:

1. For skipped files (output already exists), use `--clobber` to overwrite.
2. For files with modified headers, use `--try-harder` to attempt recovery.
3. For decompilation errors, check the log for detailed information.
4. For incorrect Python version, ensure you're using Python 3.9 or later.

Sources: [unrpyc.py:530-563](), [unrpyc.py:333-336]()

---

# Page: Specialized Decompilers

# Specialized Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/atldecompiler.py](decompiler/atldecompiler.py)
- [decompiler/sl2decompiler.py](decompiler/sl2decompiler.py)
- [decompiler/testcasedecompiler.py](decompiler/testcasedecompiler.py)
- [decompiler/translate.py](decompiler/translate.py)

</details>



The unrpyc repository includes several specialized decompilers designed to handle specific language components within Ren'Py. Each specialized decompiler is responsible for correctly transforming a particular type of Ren'Py language construct from its compiled form back into readable source code. This page describes the three specialized decompilers included in the unrpyc system and their architectural design.

For information about the overall decompilation process and main decompiler, see [Core Architecture](#3).

## Specialized Decompiler Architecture

Each specialized decompiler in the unrpyc system shares a common architectural foundation. All specialized decompilers inherit from the `DecompilerBase` class and follow the visitor pattern using a `Dispatcher` mechanism to match AST node types to appropriate handler methods.

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +print_node(ast)*
    }
    
    class SL2Decompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_screen(ast)
        +print_if(ast)
        +print_showif(ast)
        +print_for(ast)
        +print_displayable(ast)
        +displayable_names
    }
    
    class ATLDecompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_block(ast)
        +print_atl_rawmulti(ast)
        +print_atl_rawblock(ast)
        +print_atl_rawchoice(ast)
    }
    
    class TestcaseDecompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_python(ast)
        +print_if(ast)
        +print_assert(ast)
        +print_click(ast)
    }
    
    class Dispatcher {
        +get(type, default)
    }
    
    DecompilerBase <|-- SL2Decompiler
    DecompilerBase <|-- ATLDecompiler
    DecompilerBase <|-- TestcaseDecompiler
    
    SL2Decompiler --> Dispatcher : uses
    ATLDecompiler --> Dispatcher : uses
    TestcaseDecompiler --> Dispatcher : uses
```

Sources: [decompiler/sl2decompiler.py:41-52](), [decompiler/atldecompiler.py:30-36](), [decompiler/testcasedecompiler.py:33-40]()

## Decompilation Process Flow

The specialized decompilers are integrated into the main decompilation process. When the main decompiler encounters an AST node that requires specialized handling, it delegates to the appropriate specialized decompiler.

```mermaid
flowchart TD
    A["Parse .rpyc file"] --> B["Extract AST"]
    B --> C{"Determine node type"}
    
    C -->|"Screen Language"| D["SL2Decompiler"]
    C -->|"ATL code"| E["ATLDecompiler"]
    C -->|"Testcase"| F["TestcaseDecompiler"]
    C -->|"Standard Ren'Py"| G["Main Decompiler"]
    
    D --> H["print_screen()"]
    D --> I["print_if()"]
    D --> J["print_for()"]
    D --> K["print_displayable()"]
    
    E --> L["print_atl_rawmulti()"]
    E --> M["print_atl_rawblock()"]
    E --> N["print_atl_rawchoice()"]
    
    F --> O["print_python()"]
    F --> P["print_if()"]
    F --> Q["print_assert()"]
    
    H & I & J & K & L & M & N & O & P & Q --> R["Generate readable code"]
    G --> R
    R --> S["Write to .rpy file"]
```

Sources: [decompiler/sl2decompiler.py:34-37](), [decompiler/atldecompiler.py:25-28](), [decompiler/testcasedecompiler.py:26-29]()

## Common Design Pattern

All specialized decompilers use the `Dispatcher` pattern to map AST node types to handler methods. This design provides a clean, maintainable way to handle the complex AST structures in Ren'Py scripts.

```mermaid
sequenceDiagram
    participant Main as "Main Decompiler"
    participant SD as "Specialized Decompiler"
    participant Disp as "Dispatcher"
    participant Handler as "Node Handler Method"
    
    Main->>SD: dump(ast)
    SD->>SD: print_node(ast)
    SD->>Disp: get(type(ast), print_unknown)
    Disp-->>SD: handler_method
    SD->>Handler: handler_method(ast)
    Handler-->>SD: formatted code
    SD-->>Main: return linenumber
```

Sources: [decompiler/sl2decompiler.py:54-56](), [decompiler/atldecompiler.py:51-60](), [decompiler/testcasedecompiler.py:42-45]()

## Screen Language (SL2) Decompiler

The Screen Language decompiler handles Ren'Py's screen language components, which are used to define user interfaces in Ren'Py games.

### Key Features

- Decompiles screen declarations with their parameters
- Handles various screen language constructs (`if`, `for`, `showif`, etc.)
- Manages displayable objects with their properties and children
- Preserves the hierarchical structure of UI elements

### Node Types Handled

The SL2Decompiler implements handlers for these primary node types:

| AST Node Type | Handler Method | Purpose |
|---------------|---------------|---------|
| `sl2.slast.SLScreen` | `print_screen` | Decompiles screen declarations |
| `sl2.slast.SLIf`, `sl2.slast.SLShowIf` | `print_if`, `print_showif` | Handles conditional UI elements |
| `sl2.slast.SLFor` | `print_for` | Decompiles loops that generate UI elements |
| `sl2.slast.SLPython` | `print_python` | Handles Python code in screens |
| `sl2.slast.SLDisplayable` | `print_displayable` | Processes UI widgets and elements |
| `sl2.slast.SLUse` | `print_use` | Handles screen inclusion statements |

The SL2 decompiler also maintains a dictionary mapping displayable types to their corresponding screen language names, which is critical for correctly identifying UI elements.

Sources: [decompiler/sl2decompiler.py:58-89](), [decompiler/sl2decompiler.py:130-177](), [decompiler/sl2decompiler.py:214-333]()

## Animation and Transformation Language (ATL) Decompiler

The ATL decompiler handles Ren'Py's Animation and Transformation Language, which is used to create animations and visual effects in Ren'Py games.

### Key Features

- Decompiles ATL blocks and statements
- Handles complex animation warpers, properties, and splines
- Manages parallel animations and choices
- Preserves timing information and other ATL-specific constructs

### Node Types Handled

The ATLDecompiler implements handlers for these primary node types:

| AST Node Type | Handler Method | Purpose |
|---------------|---------------|---------|
| `renpy.atl.RawMultipurpose` | `print_atl_rawmulti` | Handles various ATL statement types |
| `renpy.atl.RawBlock` | `print_atl_rawblock` | Processes ATL code blocks |
| `renpy.atl.RawChoice` | `print_atl_rawchoice` | Handles random animation choices |
| `renpy.atl.RawParallel` | `print_atl_rawparallel` | Manages parallel animations |
| `renpy.atl.RawOn` | `print_atl_rawon` | Handles event-triggered animations |
| `renpy.atl.RawRepeat` | `print_atl_rawrepeat` | Processes animation repetition |

The ATL decompiler uses helper classes like `WordConcatenator` to cleanly format complex ATL statements with proper spacing and syntax.

Sources: [decompiler/atldecompiler.py:85-101](), [decompiler/atldecompiler.py:149-153](), [decompiler/atldecompiler.py:163-176]()

## Testcase Decompiler

The Testcase decompiler handles Ren'Py's testcase language, which is used for automated testing of Ren'Py games.

### Key Features

- Decompiles testcase scripts and statements
- Handles test actions like clicks, drags, and assertions
- Manages test flow control with if statements and jumps
- Preserves test-specific constructs and parameters

### Node Types Handled

The TestcaseDecompiler implements handlers for these primary node types:

| AST Node Type | Handler Method | Purpose |
|---------------|---------------|---------|
| `testast.Python` | `print_python` | Handles Python code in tests |
| `testast.If` | `print_if` | Processes conditional test logic |
| `testast.Assert` | `print_assert` | Decompiles test assertions |
| `testast.Click` | `print_click` | Handles simulated clicks |
| `testast.Drag` | `print_drag` | Processes drag operations |
| `testast.Type` | `print_type` | Handles keyboard input simulation |
| `testast.Until` | `print_until` | Manages wait conditions |

Sources: [decompiler/testcasedecompiler.py:47-55](), [decompiler/testcasedecompiler.py:58-87](), [decompiler/testcasedecompiler.py:94-153]()

## Integration with Main Decompiler

The specialized decompilers are integrated with the main decompiler through their API entry points, which follow a common pattern:

```mermaid
flowchart LR
    A["Main Decompiler"] -->|"screen AST node"| B["pprint()\nSL2Decompiler"]
    A -->|"ATL AST node"| C["pprint()\nATLDecompiler"]
    A -->|"testcase AST node"| D["pprint()\nTestcaseDecompiler"]
    
    B --> E["SL2Decompiler.dump()"]
    C --> F["ATLDecompiler.dump()"]
    D --> G["TestcaseDecompiler.dump()"]
    
    E --> H["SL2Decompiler.print_node()"]
    F --> I["ATLDecompiler.print_node()"]
    G --> J["TestcaseDecompiler.print_node()"]
    
    H --> K["Dispatcher.get()"]
    I --> K
    J --> K
    
    K --> L["Handler method"]
    L --> M["Generated code"]
    
    M --> N["Returned to Main Decompiler"]
```

Sources: [decompiler/sl2decompiler.py:34-37](), [decompiler/atldecompiler.py:25-28](), [decompiler/testcasedecompiler.py:26-29]()

## Translation Support

While not a specialized decompiler itself, the translation module provides support for handling translations in decompiled code. It works alongside the specialized decompilers to properly reconstruct translated content in the decompiled output.

The `Translator` class:
- Identifies translatable content
- Matches translations with their original strings
- Creates unique identifiers for translated blocks
- Substitutes translated content during decompilation

Sources: [decompiler/translate.py:27-35](), [decompiler/translate.py:112-160]()

## Summary

The specialized decompilers in unrpyc are essential components that handle the decompilation of specific Ren'Py language constructs. By delegating specialized language handling to dedicated decompilers, the system maintains a clean architecture while effectively handling the complexity of Ren'Py's multiple domain-specific languages.

Each specialized decompiler follows a consistent pattern, inheriting from `DecompilerBase` and using the `Dispatcher` pattern to map AST node types to handler methods. This design allows for a maintainable and extensible codebase that can adapt to changes in Ren'Py's language features.

For more detailed information about each specialized decompiler, see:
- [Screen Language (SL2) Decompiler](#4.1)
- [Animation and Transformation Language (ATL) Decompiler](#4.2)
- [Testcase Decompiler](#4.3)

---

# Page: Screen Language (SL2) Decompiler

# Screen Language (SL2) Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/sl2decompiler.py](decompiler/sl2decompiler.py)

</details>



The Screen Language (SL2) Decompiler is a specialized component within the unrpyc system that reconstructs compiled Ren'Py Screen Language (SL2) structures back into human-readable screen language code. It works with screen definitions, conditional statements, loops, and various UI elements to faithfully recreate the original screen code from compiled `.rpyc` files.

For information about other specialized decompilers, see [Specialized Decompilers](#4). For ATL-specific decompilation, see [Animation and Transformation Language (ATL) Decompiler](#4.2).

## 1. Overview and Architecture

The SL2 decompiler is implemented as a visitor-pattern based system that traverses Screen Language AST nodes and converts them to source code representation.

### SL2 Decompiler in System Context

```mermaid
flowchart TD
    A["Compiled .rpyc file"] --> B["Core Decompiler"]
    B --> C{"Node Type"}
    
    C -->|"Screen Language Node"| D["SL2Decompiler"]
    C -->|"ATL Node"| E["ATLDecompiler"]
    C -->|"TestCase Node"| F["TestcaseDecompiler"]
    C -->|"Standard Node"| G["Main Decompiler"]
    
    D --> H["Decompiled Screen Code"]
    E & F & G --> I["Other Decompiled Code"]
    
    H & I --> J["Final .rpy file"]
    
    subgraph "SL2 Decompiler System"
        D --> D1["print_screen()"]
        D --> D2["print_if()"]
        D --> D3["print_for()"]
        D --> D4["print_displayable()"]
        D --> D5["Other node handlers"]
    end
```

Sources: [decompiler/sl2decompiler.py:41-56]()

### SL2 Decompiler Class Structure

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +print_node(ast)*
    }
    
    class SL2Decompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_screen(ast)
        +print_if(ast)
        +print_showif(ast)
        +print_block(ast)
        +print_for(ast)
        +print_python(ast)
        +print_use(ast)
        +print_displayable(ast)
        +sort_keywords_and_children()
        +print_keyword_or_child()
        +displayable_names
    }
    
    DecompilerBase <|-- SL2Decompiler
```

Sources: [decompiler/sl2decompiler.py:41-57]()

## 2. API and Entry Point

The main entry point for the SL2 decompiler is the `pprint` function:

```mermaid
flowchart LR
    A["External caller"] --> B["pprint(out_file, ast, options,\nindent_level, linenumber,\nskip_indent_until_write)"]
    B --> C["Create SL2Decompiler\ninstance"]
    C --> D["Call dump() method"]
    D --> E["Return updated\nlinenumber"]
```

Sources: [decompiler/sl2decompiler.py:34-37]()

The `pprint` function is designed to be called from the main decompiler when it encounters a Screen Language node. It creates an instance of `SL2Decompiler` and delegates the actual work to its `dump` method (inherited from `DecompilerBase`).

## 3. Node Handling Mechanism

The SL2 decompiler uses a dispatcher pattern to route different types of AST nodes to appropriate handler methods.

```mermaid
flowchart TD
    A["AST Node"] --> B["print_node()"]
    B --> C["dispatch.get(node_type, print_unknown)"]
    
    C --> D{"Node Type"}
    
    D -->|"SLScreen"| E["print_screen()"]
    D -->|"SLIf"| F["print_if()"]
    D -->|"SLShowIf"| G["print_showif()"]
    D -->|"SLFor"| H["print_for()"]
    D -->|"SLPython"| I["print_python()"]
    D -->|"SLUse"| J["print_use()"]
    D -->|"SLDisplayable"| K["print_displayable()"]
    D -->|"Other types"| L["Other handlers"]
    D -->|"Unknown"| M["print_unknown()"]
```

Sources: [decompiler/sl2decompiler.py:54-56](), [decompiler/sl2decompiler.py:58-332]()

The `dispatch` dictionary maps SL2 AST node class types to the corresponding handler methods using the `@dispatch` decorator. When a node is processed, the appropriate method is called based on its type.

## 4. Screen Structure Reconstruction

The decompilation of SL2 screens involves reconstructing not just the content but also the original structure, including proper indentation, line numbers, and block placement.

```mermaid
flowchart TD
    A["SLScreen Node"] --> B["print_screen()"]
    B --> C["Output 'screen name' + parameters"]
    C --> D["sort_keywords_and_children()"]
    D --> E["First line content"]
    D --> F["Other lines content"]
    E --> G["print_keyword_or_child(first_line)"]
    F --> H["Loop through other lines"]
    H --> I["print_keyword_or_child(line)"]
```

Sources: [decompiler/sl2decompiler.py:58-76](), [decompiler/sl2decompiler.py:336-558]()

The `sort_keywords_and_children` method is particularly important as it handles the complex task of reconstructing the original structure of the screen, including proper placement of keywords and child elements.

## 5. Displayable Handling

A key part of SL2 decompilation is handling the various UI displayables (widgets) that make up Ren'Py screens:

### Displayable Recognition and Mapping

The decompiler includes a comprehensive dictionary (`displayable_names`) that maps Ren'Py internal displayable classes to their corresponding screen language statements:

| Displayable Class | Style | SL2 Statement |
|-------------------|-------|---------------|
| behavior.Button | "button" | button |
| behavior.Input | "input" | input |
| dragdrop.Drag | "drag" | drag |
| layout.Grid | "grid" | grid |
| layout.MultiBox | "fixed" | fixed |
| layout.MultiBox | "hbox" | hbox |
| layout.MultiBox | "vbox" | vbox |
| layout.Window | "frame" | frame |
| text.Text | "text" | text |
| ... | ... | ... |

Sources: [decompiler/sl2decompiler.py:294-334]()

```mermaid
flowchart TD
    A["SLDisplayable Node"] --> B["print_displayable()"]
    B --> C{"Look up in displayable_names"}
    C -->|"Found"| D["Use known name"]
    C -->|"Not found"| E{"Check sl_custom_names option"}
    E -->|"Found"| F["Use custom name"]
    E -->|"Not found"| G["Fallback to style name"]
    
    D & F & G --> H["Output displayable name"]
    H --> I["Handle positional arguments"]
    I --> J["Process keywords and children"]
    J --> K{"Use 'has' block?"}
    K -->|"Yes"| L["Output using has syntax"]
    K -->|"No"| M["Output normal block"]
```

Sources: [decompiler/sl2decompiler.py:214-292]()

## 6. Handling Special Constructs

### 6.1. "has" Blocks

The SL2 decompiler implements special logic for outputting "has" blocks, which provide a cleaner way to represent certain nested displayable structures:

```mermaid
flowchart TD
    A["Check conditions for 'has' block"] --> B{"Can use 'has' block?"}
    B -->|"Yes"| C["Output keywords before 'has'"]
    C --> D["Output 'has' statement"]
    D --> E["Print child displayable"]
    
    B -->|"No"| F["Output standard block format"]
```

Sources: [decompiler/sl2decompiler.py:246-264]()

### 6.2. Conditional Statements

The decompiler handles both `if` and `showif` statements, which have similar structure but different semantics in Ren'Py:

```mermaid
flowchart TD
    A["SLIf/SLShowIf Node"] --> B["_print_if() with appropriate keyword"]
    B --> C["Loop through conditions"]
    C --> D{"Is condition None?"}
    D -->|"Yes"| E["Output 'else'"]
    D -->|"No"| F["Output 'if/elif condition'"]
    E & F --> G["Print block content"]
```

Sources: [decompiler/sl2decompiler.py:78-101]()

### 6.3. Python Code

The decompiler supports both inline Python statements and multi-line Python blocks:

```mermaid
flowchart TD
    A["SLPython Node"] --> B["Extract code.source"]
    B --> C{"Starts with newline?"}
    C -->|"Yes"| D["Output as python block"]
    C -->|"No"| E["Output as $ statement"]
```

Sources: [decompiler/sl2decompiler.py:162-175]()

## 7. Keyword and Child Organization

One of the most complex parts of the SL2 decompiler is organizing keywords and child elements to match their original structure:

```mermaid
flowchart TD
    A["sort_keywords_and_children()"] --> B["Collect keywords, children, and transforms"]
    B --> C["Merge into ordered contents"]
    C --> D["Group by line with proper types"]
    D --> E["Handle 'tag' and 'as' keywords"]
    E --> F["Return first line and other lines"]
```

Sources: [decompiler/sl2decompiler.py:336-558]()

This process involves several steps:
1. Collecting all keywords, children, and ATL transforms
2. Sorting them based on line numbers
3. Grouping keywords that appear on the same line
4. Special handling for keywords without line number information
5. Organizing everything into a structure that preserves the original formatting

## 8. Integration with ATL Decompiler

When screen elements contain ATL (Animation and Transform Language) blocks, the SL2 decompiler delegates to the ATL decompiler:

```mermaid
flowchart LR
    A["Keywords with ATL transform"] --> B["Output 'at transform:'"]
    B --> C["Call atldecompiler.pprint()"]
    C --> D["Continue with SL2 decompilation"]
```

Sources: [decompiler/sl2decompiler.py:578-588]()

## 9. Usage Example

To illustrate how the SL2 decompiler works in practice, here's a simplified flow of decompiling a screen definition:

```mermaid
flowchart TD
    A["RPYC File with Screen"] --> B["Main Decompiler"]
    B --> C["Identify Screen Node"]
    C --> D["Call SL2Decompiler.pprint()"]
    
    D --> E["Print 'screen name'"]
    E --> F["Process parameters"]
    F --> G["Sort keywords and children"]
    G --> H["Output first line"]
    H --> I["Increase indentation"]
    I --> J["Process remaining lines"]
    J --> K["Decompiled Screen Code"]
    
    subgraph "Example Result"
        L["screen inventory(items):
    tag inventory
    modal True
    
    frame:
        has vbox
        
        text \"Inventory\" size 30
        
        grid 4 5:
            for item in items:
                button:
                    action Return(item)
                    has hbox
                    
                    image item.icon
                    text item.name"]
    end
```

Sources: [decompiler/sl2decompiler.py:58-76](), [decompiler/sl2decompiler.py:214-292]()

## 10. Summary

The Screen Language (SL2) Decompiler is a sophisticated component that uses pattern matching and specialized handlers to reconstruct human-readable screen definitions from compiled Ren'Py bytecode. It handles the complexities of screen structure, nested displayables, special syntax like "has" blocks, and proper indentation to produce clean, readable output.

The system is designed to be flexible, with fallback mechanisms for handling unknown displayables and custom screen elements. It integrates with other decompiler components like the ATL decompiler to provide complete coverage of Ren'Py's screen language features.

---

# Page: Animation and Transformation Language (ATL) Decompiler

# Animation and Transformation Language (ATL) Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/atldecompiler.py](decompiler/atldecompiler.py)
- [decompiler/translate.py](decompiler/translate.py)

</details>



## Purpose and Scope

The Animation and Transformation Language (ATL) Decompiler is a specialized component within the unrpyc system that handles the decompilation of ATL blocks found in Ren'Py script files. ATL is Ren'Py's domain-specific language for creating animations and transforms, which are used to control how displayables move, change, and behave over time. This document focuses specifically on how the ATL decompiler reconstructs human-readable ATL code from compiled bytecode representations.

For information about the overall decompiler architecture, see [Core Architecture](#3), and for details about other specialized decompilers like the Screen Language decompiler, see [Specialized Decompilers](#4).

## Architecture Overview

The ATL Decompiler is implemented as a specialized extension of the `DecompilerBase` class, using the dispatcher pattern to handle different types of ATL nodes.

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +print_node(ast)*
    }
    
    class ATLDecompiler {
        +dispatch: Dispatcher
        +dump(ast, indent_level, linenumber, skip_indent_until_write)
        +print_node(ast)
        +print_block(block)
        +advance_to_block(block)
        +print_atl_rawmulti(ast)
        +print_atl_rawblock(ast)
        +print_atl_rawchild(ast)
        +print_atl_rawchoice(ast)
        +print_atl_rawcontainsexpr(ast)
        +print_atl_rawevent(ast)
        +print_atl_rawfunction(ast)
        +print_atl_rawon(ast)
        +print_atl_rawparallel(ast)
        +print_atl_rawrepeat(ast)
        +print_atl_rawtime(ast)
    }
    
    class Dispatcher {
        +get(type, default)
    }
    
    DecompilerBase <|-- ATLDecompiler
    ATLDecompiler --> Dispatcher : uses
```

Sources: [decompiler/atldecompiler.py:30-36](), [decompiler/atldecompiler.py:21]()

## Entry Point and Initialization

The ATL decompiler can be used directly through the `pprint` function which creates an instance of `ATLDecompiler` and invokes its `dump` method. This function signature mirrors that of other specialized decompilers in the project:

```mermaid
flowchart LR
    A["pprint()"] --> B["ATLDecompiler instance"]
    B --> C["ATLDecompiler.dump()"]
    C --> D["print_block()"]
    D --> E["print_node() for each statement"]
    E --> F["dispatch to appropriate handler"]
```

Sources: [decompiler/atldecompiler.py:25-28](), [decompiler/atldecompiler.py:37-49]()

## Decompilation Process

The decompilation of ATL blocks follows a specific process:

1. The `dump` method is called with an AST node representing an ATL block
2. Line advancement is managed to match source file line numbers
3. The `print_block` method handles indentation and printing of statements
4. Each statement is processed by the appropriate handler based on its type

### ATL Node Types and Handlers

The ATL decompiler deals with the following types of ATL nodes, each with its own specialized handler:

```mermaid
classDiagram
    class "renpy.atl.RawBlock" {
        +statements
        +loc
    }
    
    class "renpy.atl.RawMultipurpose" {
        +warp_function
        +warper
        +duration
        +properties
        +expressions
        +splines
        +revolution
        +circles
    }
    
    class "renpy.atl.RawChild" {
        +children
    }
    
    class "renpy.atl.RawChoice" {
        +choices
    }
    
    class "renpy.atl.RawParallel" {
        +blocks
    }
    
    class "renpy.atl.RawOn" {
        +handlers
    }
    
    class "OtherATLNodes" {
        +RawContainsExpr
        +RawEvent
        +RawFunction
        +RawRepeat
        +RawTime
    }
```

Sources: [decompiler/atldecompiler.py:85-224]()

## Key Components

### Dispatcher Mechanism

The ATL decompiler uses the `Dispatcher` utility to map ATL node types to their appropriate handler methods. This provides a clean separation between node identification and the handling logic:

```mermaid
flowchart TD
    A["print_node()"] --> B["dispatch.get(type(ast), default)"]
    B --> C{"Node Type?"}
    C -->|"RawMultipurpose"| D["print_atl_rawmulti()"]
    C -->|"RawBlock"| E["print_atl_rawblock()"]
    C -->|"RawChild"| F["print_atl_rawchild()"]
    C -->|"RawChoice"| G["print_atl_rawchoice()"]
    C -->|"RawOn"| H["print_atl_rawon()"]
    C -->|"RawParallel"| I["print_atl_rawparallel()"]
    C -->|"Other Types"| J["Other handlers"]
```

Sources: [decompiler/atldecompiler.py:35](), [decompiler/atldecompiler.py:51-60]()

### Block Processing

The `print_block` method is responsible for properly indenting and handling ATL block statements. If a block has no statements, it adds a `pass` statement to maintain valid syntax:

```mermaid
flowchart TD
    A["print_block(block)"] --> B{"Has statements?"}
    B -->|Yes| C["Increase indent"]
    B -->|No| D{"loc != ('', 0)?"}
    C --> E["print_nodes(block.statements)"]
    D -->|Yes| F["Write 'pass'"]
    D -->|No| G["Do nothing (valid empty block)"]
```

Sources: [decompiler/atldecompiler.py:62-77]()

## Handler Implementation Details

The ATL decompiler implements specialized handlers for each type of ATL node, each with unique processing requirements:

### RawMultipurpose

The `print_atl_rawmulti` method handles the most complex ATL node type, which can represent warpers, properties, expressions, splines, and other ATL elements. It uses `WordConcatenator` to build proper Ren'Py syntax:

1. Processes warpers and durations
2. Handles revolution and circles attributes 
3. Processes splines with their knots
4. Outputs properties as key-value pairs
5. Handles expressions with their "with" clauses

Sources: [decompiler/atldecompiler.py:85-148]()

### Block-based ATL Nodes

Several ATL constructs create nested blocks:

- `RawBlock`: Basic block of ATL statements
- `RawChild`: Contains block for child displayables 
- `RawChoice`: Random choice between multiple blocks
- `RawParallel`: Parallel execution of blocks
- `RawOn`: Event handlers with block actions

Each of these has a handler that formats the appropriate keyword, followed by a colon, and then processes the contained block with proper indentation.

Sources: [decompiler/atldecompiler.py:149-212]()

### Simple ATL Statements

The decompiler also handles simple ATL statements:

- `RawContainsExpr`: Expression-based contains statement
- `RawEvent`: Event definition
- `RawFunction`: Function call
- `RawRepeat`: Repeat control
- `RawTime`: Time control

These handlers generally follow a similar pattern of indenting and writing the appropriate keyword followed by its arguments.

Sources: [decompiler/atldecompiler.py:178-224]()

## Integration with Main Decompiler

The ATL decompiler is called by the main decompiler when it encounters ATL blocks in the AST. The interface for this is the `pprint` function, which creates the decompiler instance and returns the updated line number after processing.

```mermaid
flowchart LR
    A["Main Decompiler"] -->|"encounters ATL block"| B["pprint()"]
    B --> C["ATLDecompiler instance"]
    C -->|"process block"| D["Formatted ATL code"]
    D --> E["Return to Main Decompiler"]
```

Sources: [decompiler/atldecompiler.py:25-28]()

## Example ATL Decompilation

To illustrate the decompilation process, consider how an ATL animation gets decompiled:

1. The main decompiler encounters an ATL block
2. It calls the ATL decompiler's `pprint` function
3. The `ATLDecompiler` instance processes each ATL statement:
   - Properties like position and alpha are formatted as key-value pairs
   - Time-based transitions use warpers like "linear" with durations
   - Blocks are properly indented
   - Empty blocks are filled with "pass" statements
4. The resulting human-readable ATL code is included in the output file

The complexity of the ATL decompiler stems from the variety of ATL constructs and ensuring they're properly reconstructed with correct indentation and syntax.

---

# Page: Testcase Decompiler

# Testcase Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/testcasedecompiler.py](decompiler/testcasedecompiler.py)

</details>



## Overview

The Testcase Decompiler is a specialized component of the unrpyc system responsible for decompiling Ren'Py test script code. Ren'Py includes a testing framework that allows developers to write automated tests for their games, and this decompiler handles converting the compiled test code back into readable test script syntax.

This document focuses specifically on the decompilation of testcase code. For information about other specialized decompilers, see [Screen Language Decompiler](#4.1) and [Animation and Transformation Language Decompiler](#4.2).

Sources: [decompiler/testcasedecompiler.py:1-154]()

## Architecture

The Testcase Decompiler is integrated into the unrpyc framework as a specialized decompiler that handles Ren'Py test script abstract syntax tree (AST) nodes. When the main decompiler encounters a testcase node during AST traversal, it delegates the decompilation process to the Testcase Decompiler.

```mermaid
flowchart TD
    A["Main Decompilation Process"] --> B{"AST Node Type?"}
    B -->|"TestCase"| C["TestcaseDecompiler"]
    B -->|"Screen"| D["SL2Decompiler"]
    B -->|"ATL"| E["ATLDecompiler"]
    B -->|"Regular Code"| F["Main Decompiler"]
    
    C --> G["Decompiled Test Script"]
    D & E & F --> H["Other Decompiled Code"]
```

**Diagram: TestcaseDecompiler in the Decompilation Process**

Sources: [decompiler/testcasedecompiler.py:25-29]()

### Core Components

The Testcase Decompiler is built upon the following key components:

1. **TestcaseDecompiler Class**: Extends `DecompilerBase` and implements the logic for converting test AST nodes to readable script.
2. **Dispatcher**: Maps different test AST node types to their corresponding handler methods.
3. **Node Handlers**: Specialized methods for each type of test statement.

```mermaid
classDiagram
    class DecompilerBase {
        +out_file
        +options
        +indent_level
        +linenumber
        +dump(ast)
        +write(text)
        +indent()
        +advance_to_line(linenumber)
    }
    
    class TestcaseDecompiler {
        +dispatch: Dispatcher
        +print_node(ast)
        +print_python(ast)
        +print_if(ast)
        +print_assert(ast)
        +print_jump(ast)
        +print_call(ast)
        +print_action(ast)
        +print_pause(ast)
        +print_label(ast)
        +print_type(ast)
        +print_drag(ast)
        +print_move(ast)
        +print_click(ast)
        +print_scroll(ast)
        +print_until(ast)
    }
    
    DecompilerBase <|-- TestcaseDecompiler
```

**Diagram: TestcaseDecompiler Class Structure**

Sources: [decompiler/testcasedecompiler.py:33-40]()

## Implementation Details

### Main API

The Testcase Decompiler exposes a simple API function `pprint()` that serves as the entry point for decompiling testcase AST nodes:

```
pprint(out_file, ast, options, indent_level=0, linenumber=1, skip_indent_until_write=False)
```

This function creates a `TestcaseDecompiler` instance and calls its `dump()` method to perform the actual decompilation.

Sources: [decompiler/testcasedecompiler.py:25-29]()

### TestcaseDecompiler Class

The `TestcaseDecompiler` class inherits from `DecompilerBase` and uses a dispatcher pattern to route AST nodes to their appropriate handler methods:

```mermaid
flowchart TD
    A["TestcaseDecompiler.print_node(ast)"] --> B{"Check node type"}
    B --> C["Find handler in dispatch dictionary"]
    C --> D{"Handler found?"}
    D -->|"Yes"| E["Call specialized handler\n(e.g., print_python, print_click)"]
    D -->|"No"| F["Call print_unknown"]
    E & F --> G["Formatted output"]
```

**Diagram: Node Dispatch Process**

Sources: [decompiler/testcasedecompiler.py:42-45]()

### Dispatch Mechanism

The Testcase Decompiler uses a `Dispatcher` (imported from `util.py`) to create a mapping between AST node types and their handler methods. Methods are registered with the dispatcher using the `@dispatch` decorator:

```python
@dispatch(testast.Python)
def print_python(self, ast):
    # Method implementation
```

This approach allows for a clean separation between node types and their handling logic, making the code more maintainable.

Sources: [decompiler/testcasedecompiler.py:40](), [decompiler/testcasedecompiler.py:47-154]()

## Supported Testcase Elements

The Testcase Decompiler supports a wide range of Ren'Py test script elements, organized into the following categories:

### Code Execution

| Node Type | Description | Handler Method |
|-----------|-------------|---------------|
| Python | Python code execution | `print_python` |
| Action | Run Ren'Py actions | `print_action` |

Sources: [decompiler/testcasedecompiler.py:47-56](), [decompiler/testcasedecompiler.py:79-82]()

### Control Flow

| Node Type | Description | Handler Method |
|-----------|-------------|---------------|
| If | Conditional execution | `print_if` |
| Jump | Jump to another label | `print_jump` |
| Call | Call another test | `print_call` |
| Label | Define a label | `print_label` |
| Assert | Test assertion | `print_assert` |

Sources: [decompiler/testcasedecompiler.py:58-92]()

### UI Interaction

| Node Type | Description | Handler Method |
|-----------|-------------|---------------|
| Click | Simulate mouse click | `print_click` |
| Type | Simulate keyboard input | `print_type` |
| Drag | Simulate mouse drag | `print_drag` |
| Move | Move mouse to position | `print_move` |
| Scroll | Scroll UI element | `print_scroll` |

Sources: [decompiler/testcasedecompiler.py:94-142]()

### Timing and Synchronization

| Node Type | Description | Handler Method |
|-----------|-------------|---------------|
| Pause | Wait for specified time | `print_pause` |
| Until | Execute until condition | `print_until` |

Sources: [decompiler/testcasedecompiler.py:84-87](), [decompiler/testcasedecompiler.py:143-153]()

## Decompilation Process Flow

The following diagram illustrates the process flow for decompiling a testcase AST node:

```mermaid
sequenceDiagram
    participant M as "Main Decompiler"
    participant P as "pprint() function"
    participant T as "TestcaseDecompiler"
    participant H as "Node Handlers"
    
    M->>P: Pass testcase AST node
    P->>T: Create TestcaseDecompiler instance
    P->>T: Call dump()
    T->>T: Process AST
    loop For each node in AST
        T->>T: Call print_node()
        T->>T: Check node line number
        T->>T: Advance to correct line
        T->>H: Dispatch to appropriate handler
        H->>T: Return formatted output
        T->>T: Write to output file
    end
    T->>P: Return updated line number
    P->>M: Return to main decompiler
```

**Diagram: Testcase Decompilation Process Flow**

Sources: [decompiler/testcasedecompiler.py:25-45]()

## Example Node Handling

Let's examine how some specific test node types are handled:

### Click Nodes

The `print_click` method handles the decompilation of click events in test scripts:

```python
@dispatch(testast.Click)
def print_click(self, ast):
    self.indent()
    if ast.pattern is not None:
        self.write(f'"{string_escape(ast.pattern)}"')
    else:
        self.write("click")
    if hasattr(ast, 'button') and ast.button != 1:
        self.write(f' button {ast.button}')
    if hasattr(ast, 'position') and ast.position is not None:
        self.write(f' pos {ast.position}')
    if hasattr(ast, 'always') and ast.always:
        self.write(" always")
```

This method reconstructs click instructions with proper formatting, supporting pattern-based clicks, different mouse buttons, position specifications, and the "always" flag.

Sources: [decompiler/testcasedecompiler.py:124-136]()

### Python Nodes

The `print_python` method handles Python code execution in test scripts:

```python
@dispatch(testast.Python)
def print_python(self, ast):
    self.indent()
    code = ast.code.source
    if code[0] == '\n':
        self.write("python:")
        with self.increase_indent():
            self.write_lines(split_logical_lines(code[1:]))
    else:
        self.write(f'$ {code}')
```

This method handles both inline Python statements (with `$`) and multi-line Python blocks (with `python:`).

Sources: [decompiler/testcasedecompiler.py:47-56]()

## Summary

The Testcase Decompiler is a specialized component of the unrpyc system that handles the decompilation of Ren'Py test script code. It uses a dispatcher pattern to route different types of test AST nodes to their appropriate handler methods, producing readable test script syntax from compiled code.

The decompiler supports a wide range of test script elements, including Python code execution, control flow statements, UI interactions, and timing controls. This enables users to recover their test scripts from compiled Ren'Py games, facilitating modification and debugging of test automation.

Sources: [decompiler/testcasedecompiler.py:1-154]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/astdump.py](decompiler/astdump.py)
- [decompiler/magic.py](decompiler/magic.py)
- [decompiler/renpycompat.py](decompiler/renpycompat.py)
- [deobfuscate.py](deobfuscate.py)

</details>



This document outlines the advanced features of the unrpyc decompiler that extend its capabilities beyond basic script decompilation. These features enhance the tool's robustness, security, and diagnostic capabilities when working with complex or protected Ren'Py script files.

## Overview of Advanced Features

The unrpyc decompiler includes several sophisticated features designed to handle special scenarios and provide additional functionality:

```mermaid
flowchart TD
    A["RPYC File"] --> B["Core Decompilation Process"]
    
    subgraph "Advanced Features"
        C["AST Dumping\n(Debug & Inspection)"]
        D["Deobfuscation\n(Protected Scripts)"]
        E["Safe Unpickling\n(Security)"]
    end
    
    B <--> C
    B <--> D
    B <--> E
    
    B --> F["Human-readable .rpy Files"]
```

Sources:
- [decompiler/astdump.py:1-310]()
- [deobfuscate.py:1-346]()
- [decompiler/magic.py:1-725]()
- [decompiler/renpycompat.py:1-218]()

## AST Dumping

AST (Abstract Syntax Tree) dumping provides a way to visualize and inspect the internal structure of compiled Ren'Py scripts, which is particularly useful for debugging and understanding complex scripts.

### Implementation and Functionality

The AST dumping functionality is implemented in the `AstDumper` class, which traverses the AST and creates a human-readable representation of its structure:

```mermaid
flowchart LR
    A["AST Object"] --> B["AstDumper.dump()"]
    
    subgraph "AstDumper Methods"
        C["print_ast()"]
        D["print_list()"]
        E["print_dict()"]
        F["print_object()"]
        G["print_pyexpr()"]
        H["print_string()"]
    end
    
    B --> C
    C --> D & E & F & G & H
    
    D & E & F & G & H --> I["Formatted Output"]
```

Sources:
- [decompiler/astdump.py:25-29]()
- [decompiler/astdump.py:30-49]()
- [decompiler/astdump.py:55-85]()

### Usage and Configuration

The AST dumping system can be accessed through the `pprint` function, which accepts several configuration options:

- `out_file`: The file where the output will be written
- `comparable`: Normalizes volatile attributes like line numbers for comparison
- `no_pyexpr`: Controls display of Python expressions

The dumper intelligently handles various Python data types, including lists, dictionaries, strings, and custom Ren'Py objects, properly detecting and avoiding circular references.

```python
# Example usage within the decompiler
from decompiler.astdump import pprint
pprint(output_file, ast_tree, comparable=True)
```

Sources:
- [decompiler/astdump.py:25-29]()
- [decompiler/astdump.py:128-207]()

## Deobfuscation

The deobfuscation system allows unrpyc to process Ren'Py script files that have been intentionally protected against decompilation using various obfuscation techniques.

### Extraction Strategies

The deobfuscator implements several strategies to extract data from obfuscated RPYC files:

```mermaid
flowchart TD
    A["Obfuscated RPYC File"] --> B{"Apply Extractors"}
    
    B --> C["extract_slot_rpyc\n(Standard Format)"]
    B --> D["extract_slot_legacy\n(Legacy Format)"]
    B --> E["extract_slot_headerscan\n(Modified Headers)"]
    B --> F["extract_slot_zlibscan\n(Hidden Chunks)"]
    
    C & D & E & F --> G{"Successful?"}
    
    G -->|"Yes"| H["Raw Data"]
    G -->|"No"| I["Try Next Extractor"]
    
    H --> J["Decryption Process"]
```

Sources:
- [deobfuscate.py:43-47]()
- [deobfuscate.py:62-92]()
- [deobfuscate.py:94-111]()
- [deobfuscate.py:113-148]()
- [deobfuscate.py:150-181]()

### Decryption Techniques

After extracting raw data, the system applies multiple decryption methods to decode obfuscated content:

```mermaid
flowchart TD
    A["Raw Data"] --> B{"Apply Decryptors"}
    
    B --> C["decrypt_zlib\n(Compression)"]
    B --> D["decrypt_hex\n(Hex Encoding)"]
    B --> E["decrypt_base64\n(Base64 Encoding)"]
    B --> F["decrypt_string_escape\n(Escape Sequences)"]
    
    C & D & E & F --> G{"Decodable?"}
    
    G -->|"Yes"| H["Decoded Layer"]
    G -->|"No"| I["Try Next Decryptor"]
    
    H --> J{"Is Pickle?"}
    J -->|"Yes"| K["Load AST"]
    J -->|"No"| L["Apply More Decryptors"]
```

The system can handle multiple layers of obfuscation, applying decryptors recursively until it can successfully extract the AST.

Sources:
- [deobfuscate.py:50-54]()
- [deobfuscate.py:184-220]()
- [deobfuscate.py:317-345]()

### Integration with Decompilation Process

The deobfuscation system is integrated with the main decompilation workflow:

```python
# Overview of deobfuscation flow
def read_ast(f, context):
    # Try various extraction strategies
    for extractor in EXTRACTORS:
        try:
            data = extractor(f, 1)
            # If successful, proceed to decryption
            data, stmts, diagnosis = try_decrypt_section(raw_data)
            return stmts
        except ValueError:
            # Log failure and try next strategy
            continue
```

Sources:
- [deobfuscate.py:279-314]()

## Safe Unpickling

The safe unpickling system addresses security concerns with Python's pickle format, which Ren'Py uses to store compiled scripts. It enables unpickling of data without the risk of executing arbitrary code.

### Architecture

The safe unpickling system uses a hierarchical approach to handle serialized data securely:

```mermaid
classDiagram
    class SafeUnpickler {
        +file
        +class_factory
        +safe_modules
        +find_class()
        +load()
    }
    
    class FakeClassFactory {
        +special_cases
        +default_class
        +__call__(name, module)
    }
    
    class FakeClass {
        +__module__
        +__name__
    }
    
    class FakeModule {
        +__name__
        +__getattr__()
        +_remove()
    }
    
    FakeClass <|-- FakeStrict
    FakeClass <|-- FakeWarning
    FakeClass <|-- FakeIgnore
    
    SafeUnpickler --> FakeClassFactory : uses
    FakeClassFactory --> FakeClass : creates
    SafeUnpickler --> FakeModule : creates when needed
```

Sources:
- [decompiler/magic.py:55-126]()
- [decompiler/magic.py:212-268]()
- [decompiler/magic.py:450-554]()

### Fake Classes and Modules

The system creates safe substitutes for potentially dangerous classes:

1. **FakeClassType**: Metaclass for creating synthetic class definitions
2. **Fake class variants**:
   - `FakeStrict`: Raises errors on unexpected data
   - `FakeWarning`: Issues warnings but continues
   - `FakeIgnore`: Silently accepts any data
3. **FakeModule/FakePackage**: Safe module substitutes

This approach allows the decompiler to handle references to classes that may not exist in the current environment.

Sources:
- [decompiler/magic.py:129-211]()
- [decompiler/magic.py:272-373]()

### Ren'Py Compatibility

Special handling is provided for Ren'Py-specific classes and constructs:

```python
# Examples of Ren'Py-specific classes handled
SPECIAL_CLASSES = [set, frozenset]

class PyExpr(magic.FakeStrict, str):
    __module__ = "renpy.ast"
    # Implementation that safely handles PyExpr objects

class PyCode(magic.FakeStrict):
    __module__ = "renpy.ast"
    # Implementation that safely handles PyCode objects
```

The system also includes compatibility functions to handle differences between Python 2 and Python 3 pickle formats.

Sources:
- [decompiler/renpycompat.py:34-66]()
- [decompiler/renpycompat.py:67-76]()
- [decompiler/renpycompat.py:171-186]()

### Usage API

The safe unpickling system provides a simple API for handling pickled data:

```python
# Load pickled data safely
def pickle_safe_loads(buffer: bytes):
    return magic.safe_loads(
        buffer, CLASS_FACTORY, {"collections"}, encoding="ASCII", errors="strict")

# Detect pickle format version
def pickle_detect_python2(buffer: bytes):
    # Analyze pickle opcodes to determine format
    # ...
```

Sources:
- [decompiler/renpycompat.py:171-174]()
- [decompiler/renpycompat.py:189-217]()

## Integration with Core Decompilation

These advanced features integrate seamlessly with the main decompilation process, enhancing its capabilities:

```mermaid
flowchart TD
    A["RPYC File"] --> B{"Obfuscated?"}
    
    B -->|"Yes"| C["Deobfuscation\n(deobfuscate.py)"]
    B -->|"No"| D["Standard Extraction"]
    
    C & D --> E["Safe Unpickling\n(magic.py/renpycompat.py)"]
    
    E --> F["AST Processing"]
    
    F --> G{"Debug Mode?"}
    
    G -->|"Yes"| H["AST Dumping\n(astdump.py)"]
    G -->|"No"| I["Generate Code"]
    
    H --> I
    
    I --> J["Human-readable .rpy Files"]
```

When used together, these advanced features allow unrpyc to handle a wide range of scenarios, from obfuscated scripts to complex debugging tasks, providing a robust and flexible decompilation solution.

Sources:
- [deobfuscate.py:279-314]()
- [decompiler/renpycompat.py:171-174]()
- [decompiler/astdump.py:25-29]()

---

# Page: AST Dumping

# AST Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/astdump.py](decompiler/astdump.py)

</details>



This document explains the Abstract Syntax Tree (AST) dumping functionality in unrpyc, which provides a way to create human-readable representations of Ren'Py's internal AST structures for debugging and inspection purposes.

## Overview

The AST dumping system is a specialized component of unrpyc that allows developers to visualize the internal structure of Ren'Py's Abstract Syntax Trees (ASTs). While the main decompiler focuses on converting these ASTs back into readable Ren'Py script files, the AST dumper instead produces a detailed textual representation of the AST nodes and their attributes, which is particularly useful for:

- Debugging issues with the decompilation process
- Understanding the internal structure of Ren'Py scripts
- Comparing ASTs between different versions of Ren'Py
- Developing new features for the decompiler

Sources: [decompiler/astdump.py:25-28]()

## System Architecture

The AST dumping functionality is implemented in the `astdump.py` module, which primarily consists of a single class called `AstDumper` and a wrapper function for convenience. The system is designed to walk through any tree-like Python object structure and generate a formatted, human-readable representation.

```mermaid
classDiagram
    class AstDumper {
        +__init__(out_file, no_pyexpr, comparable, indentation)
        +dump(ast)
        +print_ast(ast)
        +print_list(ast)
        +print_dict(ast)
        +print_object(ast)
        +print_pyexpr(ast)
        +print_string(ast)
        +print_bytes(ast)
        +print_class(ast)
        +print_other(ast)
        +should_print_key(ast, key)
        +escape_string(string)
        +ind(diff_indent, ast)
        +p(string)
    }
    
    AstDumper --> "pprint()"
    
    note for AstDumper "Handles traversal and formatting\nof Ren'Py AST structures"
```

Sources: [decompiler/astdump.py:30-35](), [decompiler/astdump.py:25-28]()

## Core Components

### Entry Point: pprint Function

The `pprint` function serves as the main entry point for the AST dumping functionality:

```mermaid
flowchart LR
    A["pprint(out_file, ast, comparable, no_pyexpr)"] --> B["Create AstDumper\ninstance"]
    B --> C["Call dump(ast)\nmethod"]
    C --> D["Generate formatted\nAST output"]
    D --> E["Write to out_file"]
```

Sources: [decompiler/astdump.py:25-28]()

### AstDumper Class

The `AstDumper` class is responsible for walking through an AST structure and generating a formatted representation. It maintains state about the traversal (like indentation level and line numbers) and handles various types of AST nodes differently.

Key configuration options include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `out_file` | `sys.stdout` | Output stream for writing the formatted AST |
| `no_pyexpr` | `False` | If True, simplifies the representation of Python expressions |
| `comparable` | `False` | If True, normalizes certain attributes to make ASTs comparable across Ren'Py versions |
| `indentation` | `"    "` | String used for each level of indentation |

Sources: [decompiler/astdump.py:39-44]()

## AST Traversal Process

The AST dumping process follows a recursive traversal pattern to explore the entire structure of the AST:

```mermaid
flowchart TD
    A["dump(ast)"] --> B["Initialize traversal state"]
    B --> C["Call print_ast(ast)"]
    
    C --> D{"Determine node type"}
    D -->|"list, tuple,\nset, frozenset"| E["print_list(ast)"]
    D -->|"PyExpr"| F["print_pyexpr(ast)"]
    D -->|"dict"| G["print_dict(ast)"]
    D -->|"string"| H["print_string(ast)"]
    D -->|"bytes,\nbytearray"| I["print_bytes(ast)"]
    D -->|"int, bool,\nNone"| J["print_other(ast)"]
    D -->|"class"| K["print_class(ast)"]
    D -->|"other object"| L["print_object(ast)"]
    
    E & F & G & H & I & J & K & L --> M["Recursively process\nchild nodes"]
    
    C --> N["Check for circular\nreferences"]
```

Sources: [decompiler/astdump.py:46-85]()

## Type-Specific Formatting

The AstDumper uses different formatting methods depending on the type of AST node:

### Container Types

For lists, tuples, sets, and frozensets, the dumper preserves the container syntax and recursively processes each element:

```
[
    element1,
    element2,
    ...
]
```

Sources: [decompiler/astdump.py:87-108]()

### Dictionary Types

Dictionaries are formatted with curly braces, with each key-value pair on a separate line:

```
{
    key1: value1,
    key2: value2,
    ...
}
```

Sources: [decompiler/astdump.py:110-126]()

### Object Types

For custom objects (like specific AST node classes), the dumper displays the class name and its significant attributes:

```
<ClassNameHere 
    .attribute1 = value1,
    .attribute2 = value2,
    ...
>
```

Sources: [decompiler/astdump.py:209-229]()

### String Handling

Strings receive special treatment to make them more readable, especially for multi-line strings which are formatted as Python docstrings:

```
"""This is
a multi-line
string"""
```

Sources: [decompiler/astdump.py:243-257]()

## Attribute Filtering

The `should_print_key` method determines which attributes of an object should be included in the output:

```mermaid
flowchart TD
    A["should_print_key(ast, key)"] --> B{"Starts with '_' or\nis a method?"}
    B -->|"Yes"| C["Return False"]
    B -->|"No"| D{"comparable\nmode enabled?"}
    
    D -->|"No"| E["Return True"]
    D -->|"Yes"| F{"Is a special\ncase attribute?"}
    
    F -->|"Yes"| G["Normalize attribute\nfor comparison"]
    F -->|"No"| H["Return True"]
    
    G --> H
```

Some attributes are normalized in comparable mode to make ASTs from different Ren'Py versions comparable:
- Paths are simplified to just filenames
- Position information is normalized
- Optional attributes that might be set differently in different versions are handled consistently

Sources: [decompiler/astdump.py:128-207]()

## Circular Reference Handling

To prevent infinite recursion, the AST dumper tracks objects it has already processed:

```mermaid
flowchart LR
    A["print_ast(ast)"] --> B{"Already seen\nthis object?"}
    B -->|"Yes"| C["Print reference\nto previously\nprinted location"]
    B -->|"No"| D["Add to seen objects\nand process normally"]
```

Sources: [decompiler/astdump.py:55-65]()

## Usage Examples

The AST dumper is typically used in one of these ways:

1. Directly within the decompiler for debugging purposes:
   ```python
   from decompiler.astdump import pprint
   
   # Dump AST to stdout
   pprint(sys.stdout, ast_node)
   
   # Dump to a file
   with open('ast_dump.txt', 'w') as f:
       pprint(f, ast_node)
   ```

2. Through the unrpyc command-line interface with the `--dump-ast` option:
   ```
   python unrpyc.py --dump-ast script.rpyc
   ```

## AST Dumping in the Decompilation Process

The AST dumping functionality integrates with the main decompilation process as follows:

```mermaid
flowchart TD
    A["Ren'Py Script\n(.rpyc file)"] --> B["Extract AST"]
    B --> C["Parse AST"]
    
    C --> D["Normal\nDecompilation Path"]
    C --> E["AST Dumping Path\n(if requested)"]
    
    D --> F["Generate .rpy code"]
    E --> G["Generate AST\ndump output"]
    
    F --> H[".rpy file"]
    G --> I["AST dump file"]
```

Sources: [decompiler/astdump.py:25-28]()

## Conclusion

The AST dumping functionality provides a valuable tool for developers working with the unrpyc decompiler. By offering a detailed view of Ren'Py's internal AST structures, it helps with debugging decompilation issues and understanding the underlying representation of Ren'Py scripts.

For information about other advanced features of unrpyc, such as handling obfuscated scripts, see [Deobfuscation](#5.2) or [Safe Unpickling](#5.3).

---

# Page: Deobfuscation

# Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/renpycompat.py](decompiler/renpycompat.py)
- [deobfuscate.py](deobfuscate.py)

</details>



This document details the deobfuscation capabilities of the unrpyc decompiler, explaining how it handles obfuscated Ren'Py script files. Obfuscation refers to techniques used to make compiled `.rpyc` files harder to decompile by altering their format or encoding their contents. The unrpyc tool includes specialized components to detect and overcome common obfuscation methods.

For information about the secure unpickling mechanism that protects against code execution vulnerabilities, see [Safe Unpickling](#5.3).

## Deobfuscation Architecture

The deobfuscation system in unrpyc is designed to handle multiple types of obfuscated Ren'Py script files through a flexible, layered approach. The architecture consists of two primary components:

1. **Extractors**: Functions that extract the slot data from an RPYC file, handling various format modifications.
2. **Decryptors**: Functions that decrypt or decode the extracted data through layers of encoding/compression.

This design allows the system to adapt to different obfuscation techniques by trying multiple extraction and decryption strategies until successful decompilation is achieved.

```mermaid
flowchart TD
    A["Obfuscated .rpyc file"] --> B["read_ast()"]
    
    subgraph "Extraction Phase"
        B --> C1["extract_slot_rpyc()"]
        B --> C2["extract_slot_legacy()"]
        B --> C3["extract_slot_headerscan()"]
        B --> C4["extract_slot_zlibscan()"]
    end
    
    subgraph "Decryption Phase"
        D["try_decrypt_section()"] --> E1["decrypt_zlib()"]
        D --> E2["decrypt_hex()"]
        D --> E3["decrypt_base64()"]
        D --> E4["decrypt_string_escape()"]
    end
    
    C1 & C2 & C3 & C4 --> F["Extracted Raw Data"]
    F --> D
    E1 & E2 & E3 & E4 --> G["Decrypted Data"]
    G --> H["pickle_safe_loads()"]
    H --> I["AST Data"]
```

Sources: [deobfuscate.py:23-34](), [deobfuscate.py:279-345]()

## Extraction Strategies

The unrpyc decompiler implements several different extraction strategies to handle various types of obfuscation at the file structure level.

### Standard RPYC Format

This extractor handles files in the standard RPYC2 format with unmodified headers.

```mermaid
sequenceDiagram
    participant "extract_slot_rpyc()" as extractor
    participant "RPYC file" as file
    
    extractor->>file: Read data
    extractor->>extractor: Check header "RENPY RPC2"
    extractor->>extractor: Parse slot table
    extractor->>extractor: Extract data for requested slot
    extractor-->>file: Return slot data
```

Sources: [deobfuscate.py:62-92]()

### Legacy Format

Handles older Ren'Py files that use a simpler format with direct zlib compression.

```mermaid
sequenceDiagram
    participant "extract_slot_legacy()" as extractor
    participant "Legacy RPYC file" as file
    
    extractor->>file: Read entire file
    extractor->>extractor: Attempt zlib decompression
    extractor-->>file: Return decompressed data
```

Sources: [deobfuscate.py:94-110]()

### Header Scanning

For files where the header has been modified but the internal structure remains similar.

```mermaid
sequenceDiagram
    participant "extract_slot_headerscan()" as extractor
    participant "Modified RPYC file" as file
    
    extractor->>file: Read entire file
    extractor->>extractor: Scan for slot table pattern
    extractor->>extractor: Parse slot table once found
    extractor->>extractor: Extract data for requested slot
    extractor-->>file: Return slot data
```

Sources: [deobfuscate.py:112-148]()

### Zlib Scanning

For heavily obfuscated files where the header structure is completely broken.

```mermaid
sequenceDiagram
    participant "extract_slot_zlibscan()" as extractor
    participant "Heavily obfuscated file" as file
    
    extractor->>file: Read entire file
    extractor->>extractor: Scan for zlib headers (0x78...)
    extractor->>extractor: Try decompressing each potential zlib chunk
    extractor->>extractor: Collect all valid decompressed chunks
    extractor->>extractor: Select chunk based on slot number
    extractor-->>file: Return selected chunk
```

Sources: [deobfuscate.py:150-181]()

## Decryption Techniques

After extracting the raw data from a slot, unrpyc applies various decryption techniques to handle layered encoding schemes. These are applied iteratively until either successful decoding is achieved or all options are exhausted.

### Decryption Process

```mermaid
flowchart TD
    A["Extracted Raw Data"] --> B["try_decrypt_section()"]
    B --> C{"Try pickle_safe_loads()"}
    C -->|"Success"| D["Return AST"]
    C -->|"Fail"| E["Apply decryptors"]
    
    E --> F1["decrypt_zlib()"]
    E --> F2["decrypt_hex()"] 
    E --> F3["decrypt_base64()"]
    E --> F4["decrypt_string_escape()"]
    
    F1 & F2 & F3 & F4 --> G{"Any successful?"}
    G -->|"Yes"| H["Update raw data"]
    G -->|"No"| I["Raise error"]
    
    H --> J{"Max layers\nreached?"}
    J -->|"No"| C
    J -->|"Yes"| I
```

Sources: [deobfuscate.py:317-345]()

### Supported Decryption Methods

The decompiler includes four built-in decryption methods:

| Decryptor | Description | Detection Method |
|-----------|-------------|------------------|
| `decrypt_zlib` | Handles zlib-compressed data | Attempts zlib decompression |
| `decrypt_hex` | Decodes hex-encoded strings | Checks if all characters are hex digits |
| `decrypt_base64` | Decodes base64-encoded data | Checks if all characters are valid base64 characters |
| `decrypt_string_escape` | Handles string-escaped data | Checks if all characters are printable ASCII |

Each decryptor includes validation to determine if it's likely to be applicable before attempting decryption, which improves efficiency and reduces the chance of incorrect decoding.

Sources: [deobfuscate.py:184-220]()

## Main Deobfuscation API

The deobfuscation system provides two primary entry points for use within the decompiler:

### read_ast Function

The `read_ast` function serves as the main entry point for the deobfuscation process.

```mermaid
flowchart LR
    A["read_ast()"] --> B["Try all extractors"]
    B --> C{"Any successful?"}
    C -->|"No"| D["Raise error"]
    C -->|"Yes"| E["Try decryption on each extract"]
    E --> F{"Any successful?"}
    F -->|"No"| D
    F -->|"Yes"| G["Return AST"]
```

Sources: [deobfuscate.py:279-314]()

### assert_is_normal_rpyc Function

The `assert_is_normal_rpyc` function analyzes an RPYC file to determine if it has standard structure or needs deobfuscation.

```mermaid
flowchart TD
    A["assert_is_normal_rpyc()"] --> B{"Has RENPY RPC2 header?"}
    
    B -->|"No"| C["Try legacy format"]
    B -->|"Yes"| D["Check header structure"]
    
    C -->|"Success"| E["Return uncompressed data"]
    C -->|"Failure"| F["Raise ValueError"]
    
    D -->|"Normal"| G["Extract and decompress slot 1"]
    D -->|"Abnormal"| F
    
    G -->|"Success"| H["Check for pickle end marker"]
    G -->|"Failure"| F
    
    H -->|"Found"| E
    H -->|"Not found"| F
```

Sources: [deobfuscate.py:223-276]()

## Integration with Decompiler

The deobfuscation system integrates with the main decompiler through the `read_ast` function, which is called when standard decompilation fails due to potential obfuscation.

```mermaid
flowchart TD
    A["unrpyc.py / decompile_rpyc()"] --> B{"Is file standard RPYC?"}
    B -->|"Yes"| C["Standard decompilation"]
    B -->|"No"| D["read_ast() deobfuscation"]
    
    C & D --> E["AST nodes"]
    E --> F["Decompiler.dump()"]
    F --> G[".rpy output"]
    
    D <--> H["pickle_safe_loads()"]
```

The deobfuscation process relies on the `pickle_safe_loads` function from `renpycompat.py` to safely load the AST data after successful decryption, ensuring that only authorized class types are instantiated.

Sources: [deobfuscate.py:279-314](), [decompiler/renpycompat.py:171-173]()

## Custom Deobfuscation

The system is designed to be extensible for game-specific obfuscation techniques. The `deobfuscate.py` file includes a section for adding custom extraction and decryption logic:

```python
# Add game-specific custom extraction / decryption logic here

# End of custom extraction/decryption logic
```

This allows for the implementation of additional extractors and decryptors tailored to specific games that may use unique obfuscation methods.

Sources: [deobfuscate.py:57-59]()

## Diagnostics and Logging

The deobfuscation system includes comprehensive diagnostics and logging to track the deobfuscation process:

1. Each extraction and decryption attempt is logged
2. When strategies fail, detailed error messages are included
3. The complete deobfuscation process is reported to the context log

This diagnostic information is valuable for debugging new obfuscation techniques and understanding which strategies were applied to successfully deobfuscate a file.

Sources: [deobfuscate.py:280-314](), [deobfuscate.py:318-345]()

---

# Page: Safe Unpickling

# Safe Unpickling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/magic.py](decompiler/magic.py)
- [decompiler/renpycompat.py](decompiler/renpycompat.py)
- [deobfuscate.py](deobfuscate.py)

</details>



This document describes the safe unpickling mechanism implemented in unrpyc, which is essential for preventing code execution vulnerabilities when deserializing Python pickle data from Ren'Py compiled scripts. Pickle is a powerful but potentially dangerous serialization protocol that could execute arbitrary code during deserialization if not properly secured.

## Purpose and Security Concerns

Ren'Py stores compiled scripts (`.rpyc` files) using Python's pickle serialization format. Unpickling arbitrary data is inherently dangerous, as it can lead to remote code execution vulnerabilities. The unrpyc system implements a secure unpickling approach that allows examining the serialized data without executing potentially malicious code.

Sources: [decompiler/magic.py:21-22](), [decompiler/magic.py:498-529]()

## Safe Unpickling Architecture

The safe unpickling system replaces potentially harmful classes with safe fake versions during the deserialization process. It uses a custom unpickler that intercepts requests to load classes and ensures they cannot execute arbitrary code.

```mermaid
classDiagram
    class FakeUnpickler {
        +class_factory
        +find_class(module, name)
        +load()
    }
    
    class SafeUnpickler {
        +safe_modules
        +use_copyreg
        +find_class(module, name)
        +get_extension(code)
        +load()
    }
    
    class FakeClassType {
        +__eq__(other)
        +__hash__()
        +__subclasscheck__(subclass)
    }
    
    class FakeModule {
        +__name__
        +__eq__(other)
        +_remove()
    }
    
    class FakePackage {
        +__path__
        +__getattr__(name)
    }
    
    class FakeClassFactory {
        +special_cases
        +default
        +__call__(name, module)
    }
    
    class pickle.Unpickler {
        +load()
        +find_class()
    }
    
    pickle.Unpickler <|-- FakeUnpickler
    FakeUnpickler <|-- SafeUnpickler
    
    FakeClassFactory ..> FakeClassType : creates
    SafeUnpickler ..> FakeModule : creates as needed
    SafeUnpickler ..> FakeClassFactory : uses
    FakeModule <|-- FakePackage
```

Sources: [decompiler/magic.py:450-553](), [decompiler/magic.py:55-126](), [decompiler/magic.py:212-268]()

## Integration in the Decompiler System

The safe unpickling mechanism is integrated into the main decompilation workflow through the `pickle_safe_loads` function in `renpycompat.py`, which serves as the primary entry point for unpickling `.rpyc` file contents.

```mermaid
flowchart TD
    A["RPYC File"] --> B["Extraction (deobfuscate.py)"]
    B --> C["Raw Pickle Data"]
    C --> D["pickle_safe_loads (renpycompat.py)"]
    D --> E["SafeUnpickler with CLASS_FACTORY"]
    E --> F["FakeClassFactory"]
    F --> G["SPECIAL_CLASSES from renpycompat"]
    F --> H["Default FakeStrict classes"]
    E --> I["Safe Modules (collections)"]
    
    D --> J["Unpickled Data"]
    J --> K["AST Nodes"]
    K --> L["Decompiler Processing"]
```

Sources: [decompiler/renpycompat.py:171-173](), [deobfuscate.py:316-345]()

## Fake Class Implementations

The system provides different fake class strategies to handle unpickled objects with varying levels of strictness:

| Class | Purpose | Behavior on Unknown Args |
|-------|---------|--------------------------|
| `FakeStrict` | Default strict implementation | Raises `FakeUnpicklingError` |
| `FakeWarning` | Warns but continues | Prints warning and continues |
| `FakeIgnore` | Silently accepts anything | Stores arguments but continues |

These classes handle both `__new__` constructor arguments and `__setstate__` pickle state data, ensuring that any attempt to execute code during object creation or restoration is intercepted.

Sources: [decompiler/magic.py:133-210]()

## Unpickling Process Detail

The unpickling process involves several steps to safely reconstruct the original data structure:

1. **Extraction**: The system first extracts the raw pickle data from the RPYC file format
2. **Safe Deserialization**: The extracted data is passed to the `pickle_safe_loads` function
3. **Class Factory Resolution**: When classes are referenced in the pickle stream, the `CLASS_FACTORY` determines the appropriate fake implementation
4. **Module Creation**: For imported modules, fake module instances are created dynamically
5. **Object Construction**: Objects are constructed using safe fake classes that prevent code execution
6. **State Restoration**: Object state is safely unpickled using controlled `__setstate__` methods

The core of this process is the `SafeUnpickler.find_class` method, which intercepts requests to load classes and either returns safe versions from whitelisted modules or generates fake classes:

```mermaid
flowchart TD
    A["SafeUnpickler.find_class(module, name)"] --> B{"Is module in safe_modules?"}
    B -->|Yes| C["Try to import the module"]
    B -->|No| D["Create fake class via class_factory"]
    C --> E{"Is name in module.__all__?"}
    E -->|Yes| F["Return actual class"]
    E -->|No| D
    D --> G["Return fake class"]
```

Sources: [decompiler/magic.py:539-553](), [decompiler/renpycompat.py:171-186]()

## Special Case Handling

Ren'Py's AST classes require special handling during unpickling. The system defines special case classes in `renpycompat.py` to ensure proper reconstruction:

| Class | Module | Purpose |
|-------|--------|---------|
| `PyExpr` | renpy.ast | Represents Python expressions in Ren'Py scripts |
| `PyCode` | renpy.ast | Represents Python code blocks |
| `Sentinel` | renpy.object | Marker objects used by Ren'Py |
| `RevertableList/Dict/Set` | renpy.revertable/python | Revertable collections used by Ren'Py |

These special classes are registered with the `CLASS_FACTORY` to ensure they're properly handled during unpickling.

Sources: [decompiler/renpycompat.py:34-168]()

## Isolation Mechanism

To prevent unintended import side effects, the system uses fake packages that provide isolation from the actual Python environment:

```mermaid
flowchart TD
    A["fake_package('renpy')"] --> B["FakePackageLoader added to sys.meta_path"]
    B --> C["FakePackage instance created"]
    C --> D["__import__('renpy') returns FakePackage"]
    D --> E["renpy.ast.PyExpr is FakeClass"]
    
    F["import renpy.ast"] --> G["__getattr__ creates submodules"]
    G --> H["sys.modules populated with FakePackage instances"]
```

Sources: [decompiler/magic.py:374-438](), [decompiler/magic.py:665-721](), [decompiler/renpycompat.py:26-27]()

## Usage in the Decompilation Process

The safe unpickling system is used in multiple parts of the decompilation workflow:

1. In the normal decompilation path, `pickle_safe_loads` is used to deserialize the AST from a standard `.rpyc` file
2. In the deobfuscation process, `try_decrypt_section` attempts to decrypt obfuscated data and then safely unpickle it
3. When processing game-injected decompilation requests, the same safe unpickling mechanisms protect against potential security issues

Successful unpickling returns both the raw data and the statements contained in the pickle, which are then processed by the appropriate decompiler components.

Sources: [deobfuscate.py:279-345]()

## Security Guarantees

The safe unpickling system provides the following security guarantees:

1. **No Code Execution**: By default, no actual code from pickle data is executed
2. **Controlled Imports**: Only explicitly whitelisted modules can be imported (only "collections" by default)
3. **Extension Blocking**: Pickle extensions (via copyreg) are blocked
4. **Safe Object Construction**: Object instantiation is controlled through safe fake classes
5. **Memory Safety**: All operations maintain memory safety to prevent crashes or exploits

These guarantees make it safe to process potentially malicious `.rpyc` files without risk of arbitrary code execution.

Sources: [decompiler/magic.py:498-553](), [decompiler/renpycompat.py:171-173]()

## Limitations

While the safe unpickling system provides strong security guarantees, it has some limitations:

1. It cannot fully reconstruct the original class hierarchy with all methods and behaviors
2. Some pickle data may not be perfectly reconstructed due to safety constraints
3. The fake classes have limited functionality compared to their original counterparts

These limitations are intentional trade-offs made to ensure security during the decompilation process.

Sources: [decompiler/magic.py:129-132]()

---

# Page: Game Injection

# Game Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yaml](.github/workflows/python-app.yaml)
- [README.md](README.md)
- [testcases/test_un_rpyc.py](testcases/test_un_rpyc.py)
- [un.rpyc/compile.py](un.rpyc/compile.py)
- [un.rpyc/unrpyc-compile.py](un.rpyc/unrpyc-compile.py)

</details>



## Purpose and Scope

Game Injection is a method for automatically decompiling Ren'Py script files by placing a specially packaged version of the unrpyc decompiler directly into a game's directory. This approach allows users to decompile a game's script files without using the command-line interface, making it more accessible to users unfamiliar with command-line tools. This page documents how the Game Injection system works, how to use it, and its implementation details.

For information about using unrpyc as a command-line tool, see [Command Line Interface](#3.3).

Sources: [README.md:177-181]()

## Overview

Game Injection works by deploying one of three special files into a game's `game` directory:

1. `un.rpyc` - The primary method for injection
2. `bytecode.rpyb` - An alternative injection method
3. `un.rpy` - A human-readable version that functions the same way

When the game is launched, these files are automatically loaded by the Ren'Py engine. The injected decompiler then scans for all compiled script files (`.rpyc` files) in the game directory, decompiles them, and writes the decompiled source (`.rpy` files) back to the same location.

```mermaid
flowchart TD
    A["User places un.rpyc in game directory"] --> B["Game is launched"]
    B --> C["Ren'Py engine loads un.rpyc"]
    C --> D["Decompiler scans for .rpyc files"]
    D --> E["Decompiles files to .rpy format"]
    E --> F["Writes log to unrpyc.log.txt"]
```

Sources: [README.md:177-181](), [un.rpyc/unrpyc-compile.py:49-70]()

## Compatibility

Game Injection requires different versions based on the Ren'Py version used by the target game:

| Ren'Py Version | Required unrpyc Version | File to Use |
|----------------|-------------------------|-------------|
| Ren'Py 8.x     | unrpyc v2 (2.x.x)       | un.rpyc from v2 release |
| Ren'Py 6.x/7.x | unrpyc v1 (1.x.x)       | un.rpyc from v1 release |

This distinction is necessary because Ren'Py 8 uses Python 3, while earlier versions use Python 2. The environment in which the injected code runs is the Python environment provided by the game's Ren'Py engine.

Sources: [README.md:72-90]()

## How It Works

### Game Injection Architecture

```mermaid
graph TD
    subgraph "Game Directory"
        game["Ren'Py Game"]
        rpyc_files[".rpyc Files"]
        un_rpyc["un.rpyc"]
        rpy_files[".rpy Files"]
        log["unrpyc.log.txt"]
    end

    subgraph "Injection Process"
        direction LR
        load["Load un.rpyc"] --> scan["Scan for .rpyc files"]
        scan --> extract["Extract AST from files"]
        extract --> decompile["Decompile AST"]
        decompile --> write["Write .rpy files"]
        decompile --> log_result["Log results"]
    end

    game --> load
    rpyc_files --> scan
    write --> rpy_files
    log_result --> log
```

Sources: [un.rpyc/unrpyc-compile.py:49-70](), [README.md:177-181]()

### Decompilation Process

When the injected decompiler runs, it follows these steps:

1. Creates a log file at `game/unrpyc.log.txt`
2. Scans the game directory for all `.rpyc` files (excluding `un.rpyc` itself and files in the `common` directory)
3. For each file:
   - Reads the file's data
   - Extracts the Abstract Syntax Tree (AST)
   - Decompiles the AST to human-readable Ren'Py script
   - Writes the decompiled script to a `.rpy` file with the same name
   - Logs the result (success or failure)

```mermaid
sequenceDiagram
    participant Game as "Ren'Py Game"
    participant Loader as "un.rpyc"
    participant Decompiler as "decompiler Module"
    participant FS as "File System"
    
    Game->>Loader: Load at startup
    Loader->>FS: Create log file
    Loader->>Game: Get list of .rpyc files
    Game-->>Loader: File list
    
    loop For each .rpyc file
        Loader->>Game: Read file data
        Game-->>Loader: Binary data
        Loader->>Decompiler: Decompile data
        Decompiler-->>Loader: Decompiled code
        Loader->>FS: Write .rpy file
        Loader->>FS: Update log file
    end
```

Sources: [un.rpyc/unrpyc-compile.py:49-70](), [un.rpyc/unrpyc-compile.py:37-47]()

## Implementation Details

### Packaging for Injection

The unrpyc tool is packaged for game injection using a specialized compiler script that creates several output formats:

1. `un.rpyc` - A compressed pickle file that can be loaded by Ren'Py
2. `bytecode.rpyb` - An alternative format for bytecode injection
3. `un.rpy` - A human-readable version that can be used for debugging

The packaging process:
1. Combines the core decompiler modules into a single package
2. Adds bootstrap code to handle execution within the Ren'Py environment
3. Compresses and serializes the result using Python's pickle mechanism
4. Optionally minimizes the code for smaller file size

```mermaid
graph TD
    subgraph "Packaging Process"
        direction LR
        
        modules["Decompiler Modules"] --> combine["Combine Modules"]
        bootstrap["Bootstrap Code"] --> combine
        
        combine --> serialize["Serialize with Pickle"]
        serialize --> compress["Compress Data"]
        
        compress --> rpyc["un.rpyc"]
        compress --> rpyb["bytecode.rpyb"]
        serialize --> rpy["un.rpy"]
    end
    
    subgraph "Input Modules"
        util["decompiler/util.py"]
        magic["decompiler/magic.py"]
        renpycompat["decompiler/renpycompat.py"]
        testcase["decompiler/testcasedecompiler.py"]
        atl["decompiler/atldecompiler.py"]
        sl2["decompiler/sl2decompiler.py"]
        init["decompiler/__init__.py"]
        unrpyc["un.rpyc/unrpyc-compile.py"]
    end
    
    util --> modules
    magic --> modules
    renpycompat --> modules
    testcase --> modules
    atl --> modules
    sl2 --> modules
    init --> modules
    unrpyc --> modules
```

Sources: [un.rpyc/compile.py:27-285]()

### Key Components

The Game Injection system consists of several key components:

1. **Bootstrap Code**: Sets up the environment and handles the integration with Ren'Py
   - Located in [un.rpyc/compile.py:93-162]()
   - Configures the Python environment
   - Collects the list of files to decompile
   - Manages module imports and cleanup

2. **Decompiler Core**: The actual decompilation functionality
   - Packaged from the main decompiler module
   - Structured as a module sequence that can be imported at runtime

3. **Main Decompilation Function**: Handles the decompilation process
   - Defined in [un.rpyc/unrpyc-compile.py:49-70]()
   - Controls the overall decompilation workflow
   - Manages error handling and logging

Sources: [un.rpyc/compile.py:93-162](), [un.rpyc/compile.py:164-176](), [un.rpyc/unrpyc-compile.py:49-70]()

### File Processing

The decompilation process for each file follows these steps:

1. **Read AST**: Extract the Abstract Syntax Tree from the compiled file
   - Implemented in [un.rpyc/unrpyc-compile.py:28-30]()
   - Uses `pickle_safe_loads` to safely unpickle the data

2. **Directory Creation**: Ensure the output directory exists
   - Implemented in [un.rpyc/unrpyc-compile.py:32-35]()
   - Creates parent directories as needed

3. **Decompilation**: Convert the AST to human-readable code
   - Implemented in [un.rpyc/unrpyc-compile.py:37-47]()
   - Uses the main decompiler functionality

4. **Output**: Write the decompiled code to a .rpy file
   - Outputs to a file with the same name but .rpy extension
   - Records log information for diagnostic purposes

Sources: [un.rpyc/unrpyc-compile.py:28-47]()

## Using Game Injection

To use the Game Injection method:

1. Download the appropriate version of `un.rpyc` from the releases page:
   - Use v2.x versions for Ren'Py 8 games
   - Use v1.x versions for Ren'Py 6 and 7 games

2. Place the `un.rpyc` file in the `game` directory of the target Ren'Py game

3. Run the game - the decompiler will automatically run during startup

4. Check the `game` directory for the decompiled `.rpy` files

5. Review `unrpyc.log.txt` for information about the decompilation process

Sources: [README.md:177-181]()

## Testing and Development

The Game Injection system includes tests to verify its functionality:

```mermaid
graph TD
    subgraph "Testing Process"
        direction TB
        
        test_script["testcases/test_un_rpyc.py"] --> mock["Mock Ren'Py Environment"]
        mock --> load_unrpyc["Load un.rpyc"]
        mock --> load_unrpyb["Load bytecode.rpyb"]
        mock --> load_unrpy["Load un.rpy"]
        
        load_unrpyc --> validate["Validate Decompilation"]
        load_unrpyb --> validate
        load_unrpy --> validate
        
        validate --> check_output["Check Output Files"]
        validate --> check_log["Check Log File"]
        validate --> check_env["Check Environment Cleanup"]
    end
```

The test script creates a minimal Ren'Py environment to load the injection files without needing a full Ren'Py installation. It verifies that:

1. The injected decompiler correctly processes .rpyc files
2. It generates proper .rpy output files
3. It creates appropriate log entries
4. It cleans up the environment after execution

Sources: [testcases/test_un_rpyc.py:23-315](), [.github/workflows/python-app.yaml:28-43]()

## Conclusion

Game Injection provides a convenient way to decompile Ren'Py script files without requiring command-line knowledge or additional software. By placing a single file in the game directory, users can quickly access the decompiled source code of a Ren'Py game. The system is designed to be compatible with different Ren'Py versions and includes safeguards to prevent interference with the normal game operation.

For more detailed information about the implementation of the injection decompiler, see [Injection Decompiler Implementation](#6.1). For information about the packaging process, see [Packaging for Game Injection](#6.2).

---

# Page: Injection Decompiler Implementation

# Injection Decompiler Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [un.rpyc/unrpyc-compile.py](un.rpyc/unrpyc-compile.py)

</details>



## Purpose and Scope

This document details the implementation of the decompiler designed for game injection in the unrpyc system. The game injection method allows users to decompile Ren'Py compiled scripts (.rpyc files) by placing the decompiler directly inside a Ren'Py game, causing automatic decompilation during game startup. This page focuses specifically on the implementation details of this injection method.

For information on how to package the decompiler for game injection, see [Packaging for Game Injection](#6.2).
For general usage instructions, see [Installation and Usage](#2).

## Overview of the Injection Decompiler

The injection decompiler is a specialized implementation that runs within a Ren'Py game environment. It taps into Ren'Py's file loading mechanism to intercept .rpyc files as they are loaded by the game, decompiling them on-the-fly, and writing their decompiled .rpy versions to the game directory.

```mermaid
flowchart TB
    subgraph "Ren'Py Game Environment"
        game["Game Startup"]
        files["Ren'Py File Loading"]
        
        game --> files
    end
    
    subgraph "Injection Decompiler"
        init["Initialization"]
        scan["File Scanning"]
        process["File Processing"]
        decompile["Decompilation"]
        write["Write Output"]
        log["Generate Logs"]
        
        init --> scan
        scan --> process
        process --> decompile
        decompile --> write
        process --> log
    end
    
    files --> init
    write --> game
```

Sources: [un.rpyc/unrpyc-compile.py:49-70]()

## Core Components and Functions

The injection decompiler is primarily implemented in `unrpyc-compile.py`, which contains several key functions:

1. `read_ast_from_file()` - Extracts the Abstract Syntax Tree (AST) from compiled script data
2. `ensure_dir()` - Creates directories if they don't exist
3. `decompile_rpyc()` - Decompiles a single .rpyc file to its corresponding .rpy file
4. `decompile_game()` - Main orchestration function that processes all game files

```mermaid
classDiagram
    class decompile_game {
        +Process all game files
        +Generate log file
        +Handle exceptions
    }
    
    class decompile_rpyc {
        +data: bytes
        +fullpath: Path
        +Generate output filename
        +Extract AST
        +Create output file
        +Call decompiler
        +Return logs
    }
    
    class read_ast_from_file {
        +raw_contents: bytes
        +Extract and return statements
    }
    
    class ensure_dir {
        +filename: Path
        +Create directories if needed
    }
    
    decompile_game --> decompile_rpyc: calls
    decompile_rpyc --> read_ast_from_file: calls to extract AST
    decompile_rpyc --> ensure_dir: calls to create directories
    
    class decompiler.pprint {
        +Pretty print AST to file
    }
    
    class decompiler.Options {
        +Configure decompilation options
    }
    
    decompile_rpyc --> decompiler.pprint: calls
    decompile_rpyc --> decompiler.Options: creates
```

Sources: [un.rpyc/unrpyc-compile.py:28-48]()

## Decompilation Process

### File Processing Flow

The injection decompiler follows a specific process flow for decompiling game files:

```mermaid
sequenceDiagram
    participant RenPy as "Ren'Py Engine"
    participant DG as "decompile_game()"
    participant DR as "decompile_rpyc()"
    participant AST as "read_ast_from_file()"
    participant DIR as "ensure_dir()"
    participant DC as "decompiler.pprint()"
    
    RenPy->>DG: Start decompilation
    DG->>DG: Create log file
    
    loop For each file in sys.files
        DG->>DR: Call with file data and path
        DR->>DIR: Ensure output directory exists
        DR->>AST: Extract AST from file data
        AST-->>DR: Return AST
        DR->>DC: Pretty print AST to output file
        DC-->>DR: Return log information
        DR-->>DG: Return logs
        DG->>DG: Write logs to file
    end
    
    DG-->>RenPy: Decompilation complete
```

Sources: [un.rpyc/unrpyc-compile.py:49-70]()

### File Reading and AST Extraction

The process begins with reading compiled script data and extracting the Abstract Syntax Tree using `pickle_safe_loads` from the `decompiler.renpycompat` module:

```mermaid
flowchart LR
    A["Raw .rpyc Data"] --> B["pickle_safe_loads()"]
    B --> C["Extract Statements"]
    C --> D["AST"]
```

Sources: [un.rpyc/unrpyc-compile.py:28-30]()

### Single File Decompilation

The `decompile_rpyc` function handles the decompilation of individual files:

1. Determine output filename (changing extension from .rpyc to .rpy or .rpym)
2. Extract AST from file data
3. Ensure output directory exists
4. Open output file for writing
5. Configure decompilation options
6. Decompile AST to human-readable code
7. Return logs from the operation

Sources: [un.rpyc/unrpyc-compile.py:37-47]()

### Game-wide Decompilation

The `decompile_game` function orchestrates the decompilation of all game files:

1. Create a log file in the game directory
2. Iterate through all files in `sys.files`
3. Attempt to decompile each file
4. Catch and log any exceptions
5. Write success logs for each decompiled file
6. Finalize the log file when complete

Sources: [un.rpyc/unrpyc-compile.py:49-70]()

## Integration with Ren'Py

The injection decompiler integrates with Ren'Py through a mechanism that inserts itself into the game's startup process. While the exact integration mechanism is not visible in the provided file, it appears to depend on:

1. Access to `sys.files`, which contains tuples of file paths and their raw data
2. The ability to write files to the game directory
3. Exception handling capabilities to prevent game crashes

```mermaid
flowchart TB
    subgraph "Ren'Py Game"
        loader["File Loader"]
        startup["Game Startup"]
        files["sys.files\n(File Path & Data)"]
    end
    
    subgraph "Injection Decompiler"
        decompile_game
        decompile_rpyc
        logging["Log Generation"]
    end
    
    loader --> files
    files --> decompile_game
    decompile_game --> decompile_rpyc
    decompile_rpyc --> output["Decompiled .rpy Files"]
    decompile_game --> logging
    
    startup --> loader
```

Sources: [un.rpyc/unrpyc-compile.py:49-70]()

## Logging and Error Handling

The injection decompiler implements robust logging and error handling to ensure that failures in decompiling individual files don't crash the entire game:

1. A dedicated log file (`unrpyc.log.txt`) is created in the game directory
2. The log records information about:
   - Start and completion of the decompilation process
   - Success messages for each decompiled file
   - Detailed exception information for failed decompilations
3. Exception handling prevents game crashes when a file cannot be decompiled

This approach ensures that even if some files fail to decompile, the game will continue to run and the user can review the log to identify problematic files.

Sources: [un.rpyc/unrpyc-compile.py:51-69]()

## Output File Naming and Directory Management

The decompiler determines output filenames using the following logic:

1. For `.rpyc` files, the extension is changed to `.rpy`
2. For other extensions (likely `.rpymc`), the extension is changed to `.rpym`
3. The `ensure_dir` function creates necessary directories before writing files, handling:
   - Non-existent directories
   - Nested directory structures (using `parents=True`)
   - Pre-existing directories (using `exist_ok=True`)

Sources: [un.rpyc/unrpyc-compile.py:32-39]()

## Technical Considerations

### Decompilation Options

The injection decompiler configures decompilation with the following options:

- `init_offset=True`: This setting ensures proper handling of init blocks in Ren'Py scripts

### Performance Considerations

The injection decompiler operates during game startup, which may affect loading times, especially for games with many script files. The implementation focuses on reliable operation rather than optimization, ensuring that:

1. Each file is processed individually
2. Exceptions are caught and logged rather than halting the process
3. Detailed logs are generated for debugging purposes

### Security Considerations

The use of `pickle_safe_loads` from `decompiler.renpycompat` instead of Python's built-in pickle functions indicates a focus on security, preventing code execution vulnerabilities during the unpickling process.

Sources: [un.rpyc/unrpyc-compile.py:25-26](), [un.rpyc/unrpyc-compile.py:28-30]()

---

# Page: Packaging for Game Injection

# Packaging for Game Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [un.rpyc/.gitignore](un.rpyc/.gitignore)
- [un.rpyc/README.md](un.rpyc/README.md)
- [un.rpyc/compile.py](un.rpyc/compile.py)
- [un.rpyc/makefile](un.rpyc/makefile)

</details>



This page documents the tools and processes used to package the unrpyc decompiler into a format that can be injected directly into Ren'Py games. The game injection method allows users to decompile a Ren'Py game by simply placing the packaged decompiler file (`un.rpyc`) into the game's directory. For information about how the injection decompiler works internally, see [Injection Decompiler Implementation](#6.1).

## Overview of the Packaging System

The packaging system transforms the unrpyc decompiler code into a compressed pickle file that executes automatically when loaded by Ren'Py's script loading mechanism. This approach allows the decompiler to run before any normal game scripts execute.

```mermaid
flowchart TD
    subgraph "Source Components"
        decompilerCode["Decompiler Source\nCode Files"]
        unrpycCompile["unrpyc-compile.py"]
    end

    subgraph "Packaging Process"
        compile["compile.py"]
        pickleAST["Create Pickle\nAST Structure"]
        minimize["Minimize\nCode"]
        compress["Compress\nPickle Data"]
    end

    subgraph "Output Files"
        unrpyc["un.rpyc\nMain Injector File"]
        bytecode["bytecode-39.rpyb\nAlternative Format"]
        unrpy["un.rpy\nRen'Py Source Version"]
        debug["Debug Files\n(optional)"]
    end

    decompilerCode --> pickleAST
    unrpycCompile --> pickleAST
    pickleAST --> minimize
    minimize --> compress
    compress --> unrpyc
    compress --> bytecode
    compress --> unrpy
    compress --> debug
    compile -->|controls| pickleAST
    compile -->|controls| minimize
    compile -->|controls| compress
```

Sources: [un.rpyc/compile.py](), [un.rpyc/README.md]()

## Packaging Process

The packaging process converts the unrpyc decompiler's Python modules into a specially crafted pickle file that Ren'Py can load and execute automatically. This process involves several key steps:

```mermaid
sequenceDiagram
    participant User
    participant compile.py as "compile.py"
    participant PickleAST as "pickleast Module"
    participant Minimizer as "Code Minimizer"
    participant OutputFiles as "Output Files"

    User->>compile.py: Run with arguments
    Note over compile.py: Parse command line arguments
    
    compile.py->>PickleAST: Create module structures
    Note over PickleAST: Build AST representation of decompiler
    
    compile.py->>Minimizer: Minimize code if enabled
    Note over Minimizer: Reduce code size by removing whitespace,<br>renaming variables, etc.
    
    compile.py->>PickleAST: Create pickle executable
    Note over PickleAST: Generate pickle that executes<br>decompiler when loaded by Ren'Py
    
    compile.py->>OutputFiles: Write un.rpyc
    compile.py->>OutputFiles: Write bytecode-39.rpyb
    compile.py->>OutputFiles: Write un.rpy
    
    alt Debug mode enabled
        compile.py->>OutputFiles: Generate debug disassembly files
    end
    
    OutputFiles->>User: Return packaged files
```

Sources: [un.rpyc/compile.py:64-285]()

### Key Components of the Packaging Process

The `compile.py` script performs several essential functions:

1. **Module Assembly**: Creates a hierarchical structure of the decompiler modules
2. **Code Minimization**: Reduces the code size through various optimization techniques
3. **Pickle Construction**: Builds a pickle that will execute the decompiler when loaded
4. **Compression**: Applies zlib compression to reduce the final file size

#### Module Structure

The packaging process assembles all necessary modules from the decompiler into a pickle-compatible structure:

```mermaid
classDiagram
    class DecompilerPackage {
        decompiler
        decompiler.util
        decompiler.magic
        decompiler.renpycompat
        decompiler.testcasedecompiler
        decompiler.atldecompiler
        decompiler.sl2decompiler
        decompiler.__init__
        unrpyc
    }
    
    class ModuleFunction {
        name
        code
        package
        munge_globals
        retval
    }
    
    class Pickle {
        protocol
        optimize()
        dumps()
    }
    
    DecompilerPackage --> ModuleFunction: assembled using
    ModuleFunction --> Pickle: serialized via
```

Sources: [un.rpyc/compile.py:164-176]()

## Output Files

The packaging process produces three main files:

| File | Description | Purpose |
|------|-------------|---------|
| `un.rpyc` | Compressed pickle file | Main file for game injection; automatically runs when placed in a Ren'Py game directory |
| `bytecode-39.rpyb` | Alternative format | Secondary injection method for certain Ren'Py versions |
| `un.rpy` | Ren'Py script file | Human-readable version that can be modified if needed |

Additionally, when debug mode is enabled, the following files are generated:

| Debug File | Content |
|------------|---------|
| `un.dis` | Pickle disassembly of the main pickle |
| `un.dis2` | Pickle disassembly of the inner gzipped string |
| `un.dis3` | AST representation of the pickle |

Sources: [un.rpyc/compile.py:246-281](), [un.rpyc/README.md:1-16]()

## Injection Bootstrap Process

The packaged decompiler uses a bootstrap mechanism to execute when loaded by Ren'Py:

```mermaid
flowchart TD
    subgraph "Ren'Py Game Loading"
        load["Ren'Py Loads .rpyc Files"]
        loadUnrpyc["un.rpyc Loaded"]
        unpickle["Unpickle and Execute"]
    end
    
    subgraph "Decompiler Execution"
        setupEnv["Set Up Environment"]
        collectFiles["Collect .rpyc Files"]
        teardownRenpy["Tear Down Ren'Py Environment"]
        decompile["Execute Decompiler"]
        restore["Restore Original Environment"]
    end
    
    load --> loadUnrpyc
    loadUnrpyc --> unpickle
    unpickle --> setupEnv
    setupEnv --> collectFiles
    collectFiles --> teardownRenpy
    teardownRenpy --> decompile
    decompile --> restore
```

The bootstrap process works by:

1. Setting up the environment and collecting all `.rpyc` files in the game directory
2. Temporarily tearing down the Ren'Py environment to prevent interference
3. Executing the decompiler on the collected files
4. Restoring the original Ren'Py environment after decompilation

Sources: [un.rpyc/compile.py:93-162]()

## Command Line Options

The `compile.py` script accepts several command-line arguments to control the packaging process:

| Option | Description |
|--------|-------------|
| `-d`, `--debug` | Generate debug files showing pickle disassembly |
| `-p PROTOCOL`, `--protocol PROTOCOL` | Specify pickle protocol (0, 1, or 2; default is 1) |
| `-r`, `--raw` | Disable code minimization |
| `-o`, `--obfuscate` | Enable extra minification measures to make source less readable |

Typical usage:
```
python compile.py -p 1 -d
```

Sources: [un.rpyc/compile.py:29-62](), [un.rpyc/makefile:1-4](), [un.rpyc/README.md:17-34]()

## Technical Implementation Details

### Code Minimization

The packaging system uses a code minimization process to reduce the size of the packaged decompiler. This is performed by the `minimize` function from the `corrupy.minimize` module:

```mermaid
flowchart TD
    code["Source Code"]
    optimize["minimize() Function"]
    local["Optimize Locals"]
    globals["Munge Globals"]
    litshrink["Shrink Literals"]
    space["Remove Whitespace"]
    minCode["Minimized Code"]
    
    code --> optimize
    optimize --> local
    optimize --> globals
    optimize --> litshrink
    optimize --> space
    local & globals & litshrink & space --> minCode
```

The minimization process can be controlled through command-line options, allowing for different levels of optimization and obfuscation.

Sources: [un.rpyc/compile.py:70-74](), [un.rpyc/compile.py:84-86]()

### Pickle Construction

The decompiler is packaged using a specialized pickle construction approach through the `pickleast` module from the `corrupy` submodule:

```mermaid
classDiagram
    class PickleAST {
        Module()
        Sequence()
        DeclareModule()
        DefineModule()
        SetItem()
        GetItem()
        Imports()
        Exec()
        ExecTranspile()
    }
    
    class PickleData {
        dumps()
        optimize()
    }
    
    class ZlibCompression {
        compress()
    }
    
    PickleAST --> PickleData: generates
    PickleData --> ZlibCompression: passed to
    ZlibCompression --> OutputFile: written to
```

The pickle is constructed to execute the decompiler code when the pickle is loaded by Ren'Py's script loading mechanism.

Sources: [un.rpyc/compile.py:67-81](), [un.rpyc/compile.py:164-184]()

## Dependencies

The packaging system relies on the following dependencies:

1. **corrupy**: A submodule containing specialized pickling tools
   - **pickleast**: Module for constructing pickles with embedded code
   - **minimize**: Code minimization utilities

These dependencies are included as a Git submodule at `un.rpyc/corrupy`.

Sources: [.gitmodules:1-4]()

## File Sizes and Optimization

One of the remarkable aspects of the packaging system is its ability to compress the entire decompiler into a file less than 16 KB in size. This is achieved through:

1. Aggressive code minimization
2. Efficient pickle construction
3. zlib compression of the final pickle

The optimal configuration for minimizing file size appears to be using pickle protocol 1 with obfuscation enabled:

```
python compile.py -o -p 1
```

Sources: [un.rpyc/README.md:14-34]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [bintray-template.json](bintray-template.json)
- [make-bintray-json.sh](make-bintray-json.sh)
- [setup.py](setup.py)

</details>



This document provides information for developers who want to contribute to or modify the unrpyc Ren'Py script decompiler. It covers development environment setup, repository structure, testing processes, and packaging information. For details about using unrpyc as an end-user, see [Installation and Usage](#2). For specific information about the testing framework implementation, see [Testing Framework](#7.1).

## Development Environment Setup

Setting up a development environment for unrpyc is straightforward:

1. **Clone the repository**
   ```bash
   git clone https://github.com/CensoredUsername/unrpyc.git
   cd unrpyc
   ```

2. **Install in development mode**
   For development work, install the package in editable mode:
   ```bash
   pip install -e .
   ```

This development mode installation allows you to modify the source code while having the package available for execution anywhere in your Python environment.

Sources: [setup.py:1-17]()

## Repository Structure

### Development Directory Layout

```mermaid
graph TD
    subgraph "Source Code Modules"
        decompiler_pkg["decompiler/"]
        decompiler_init["decompiler/__init__.py<br>Main decompiler logic"]
        util["decompiler/util.py<br>DecompilerBase class"]
        sl2["decompiler/sl2decompiler.py<br>SL2Decompiler class"]
        atl["decompiler/atldecompiler.py<br>ATLDecompiler class"]
        testcasedec["decompiler/testcasedecompiler.py<br>TestcaseDecompiler class"]
        magic["decompiler/magic.py<br>Safe unpickling"]
        astdump["decompiler/astdump.py<br>AST pretty printing"]
        
        decompiler_pkg --> decompiler_init
        decompiler_pkg --> util
        decompiler_pkg --> sl2
        decompiler_pkg --> atl
        decompiler_pkg --> testcasedec
        decompiler_pkg --> magic
        decompiler_pkg --> astdump
    end
    
    subgraph "Entry Points"
        cli["unrpyc.py<br>Command-line interface"]
        deob["deobfuscate.py<br>Deobfuscation module"]
    end
    
    subgraph "Test Framework"
        testdir["testcases/"]
        originals["testcases/originals/<br>Source .rpy files"]
        compiled["testcases/compiled/<br>Compiled .rpyc files"]
        expected["testcases/expected/<br>Expected output .rpy files"]
        
        testdir --> originals
        testdir --> compiled
        testdir --> expected
    end
    
    subgraph "Packaging Assets"
        setup["setup.py<br>Python package configuration"]
        manifest["MANIFEST.in<br>Package file manifest"]
        unrpyc_dir["un.rpyc/<br>Game injection files"]
    end
    
    decompiler_pkg --> cli
    decompiler_pkg --> unrpyc_dir
```

Sources: [.gitignore:1-23](), [setup.py:1-17]()

### Test Directory Organization

The repository includes a structured testing framework with dedicated directories:

- `testcases/originals/` - Original Ren'Py script (`.rpy`) files used as test inputs
- `testcases/compiled/` - Compiled script (`.rpyc`) files that will be decompiled during tests
- `testcases/expected/` - Expected output files after decompilation for comparison

These directories are specifically preserved in the `.gitignore` file with negated rules, ensuring test cases are tracked in version control while other generated files are ignored.

Sources: [.gitignore:10-22]()

## Development Workflow

### Core Development Process

```mermaid
flowchart TD
    issue["Identify Issue or Feature"] --> branch["Create Git Branch"]
    branch --> implement["Modify Decompiler Classes"]
    implement --> testcase["Add/Update Test Cases"]
    testcase --> test["Run Decompiler on Test .rpyc Files"]
    test --> compare["Compare with Expected Output"]
    compare -->|"Match"| pr["Create Pull Request"]
    compare -->|"Differences"| implement
    
    subgraph "Key Files Modified"
        dm["decompiler/__init__.py"]
        du["decompiler/util.py"]
        dsl["decompiler/sl2decompiler.py"]
        datl["decompiler/atldecompiler.py"]
    end
    
    implement --- dm
    implement --- du
    implement --- dsl
    implement --- datl
```

The typical development workflow involves:

1. Identifying an issue or new feature to implement
2. Creating a branch for development
3. Modifying the relevant decompiler classes and methods
4. Adding or updating test cases to verify the changes
5. Running the decompiler against test cases and comparing outputs
6. Submitting a pull request when tests pass

Sources: [.gitignore:10-22](), [setup.py:1-17]()

## Testing Methodology

### Test Execution Flow

```mermaid
flowchart LR
    input["testcases/originals/*.rpy"] --> compile["Compile with Ren'Py"]
    compile --> compiled["testcases/compiled/*.rpyc"]
    compiled --> decompile["Run unrpyc.py Decompiler"]
    decompile --> output["Generated .rpy Files"]
    output --> compare{"Compare with Expected"}
    expected["testcases/expected/*.rpy"] --> compare
    compare -->|"Match"| pass["Test Passes"]
    compare -->|"Difference"| fail["Test Fails<br>Debug Decompiler Code"]
```

The testing process verifies that the decompiler can correctly reconstruct Ren'Py scripts from compiled files. Test cases cover various Ren'Py language features and edge cases to ensure broad compatibility.

### Test Case Development

When creating new test cases:

1. Create original `.rpy` files in `testcases/originals/` with specific language features or syntax
2. Compile them using Ren'Py to create `.rpyc` files in `testcases/compiled/`
3. For new features, manually create expected output in `testcases/expected/` or use a verified working version to generate the reference files
4. Run tests to verify that decompilation produces the expected output

The test suite should cover various Ren'Py features:
- Basic script statements (say, menu, labels)
- Screen language (SL2) constructs
- Animation and transformation language (ATL) features
- Python functions and classes
- Edge cases and complex expressions

Sources: [.gitignore:20-22]()

## Building and Packaging

### Python Package Structure

The `setup.py` file defines unrpyc as a Python package with the following components:

| Component | Value |
|-----------|-------|
| Name | `unrpyc` |
| Version | `0.1` |
| Description | "Tool to decompile Ren'Py compiled .rpyc script files." |
| Modules | `unrpyc`, `.deobfuscate` |
| Packages | `decompiler` |
| Scripts | `unrpyc.py` |

To build the Python package:
```bash
python setup.py sdist bdist_wheel
```

Sources: [setup.py:7-17]()

### Game Injection Package

For the game injection method (placing `un.rpyc` in a game's directory):

1. The `un.rpyc` directory contains the necessary files for creating the injection package
2. Bintray was previously used as a distribution platform, with templates in `bintray-template.json`
3. The `make-bintray-json.sh` script generates the Bintray configuration file

The deployment process uses Git branch names and tags for versioning:
```bash
sed -e s/BRANCHNAME/${TRAVIS_BRANCH}/ -e s/VERSION/$(git describe --tags)/ bintray-template.json > bintray.json
```

Sources: [bintray-template.json:1-18](), [make-bintray-json.sh:1-2]()

## Continuous Integration

The repository uses Travis CI for automated testing and deployments. The build process:

1. Tests the codebase against test cases
2. Creates packages for distribution
3. Deploys packages to distribution platforms on successful builds

The `make-bintray-json.sh` script and `bintray-template.json` files suggest that Bintray was used for distributing the compiled `un.rpyc` file.

Sources: [make-bintray-json.sh:1-2](), [bintray-template.json:1-18]()

## Contributing Guidelines

When contributing to unrpyc:

1. Follow the existing code style patterns
2. Add appropriate tests for new functionality or bug fixes
3. Ensure compatibility with different Ren'Py versions where possible
4. Update documentation as needed
5. Use clear commit messages explaining the purpose of changes

The most commonly modified files for feature development are:
- `decompiler/__init__.py` - Core decompiler functionality
- `decompiler/util.py` - Base classes and utilities
- Specialized decompilers for specific language features:
  - `decompiler/sl2decompiler.py` - Screen Language
  - `decompiler/atldecompiler.py` - Animation/Transformation Language

Sources: [setup.py:1-17](), [.gitignore:10-22]()

## Handling Version Compatibility

unrpyc aims to support multiple versions of Ren'Py, which introduces some development challenges:

1. Ren'Py's bytecode and AST structure can change between versions
2. Decompiler code may need version-specific handling for different Ren'Py versions
3. Test cases should ideally cover multiple Ren'Py versions to ensure broad compatibility

When adding support for new Ren'Py versions:
- Update relevant decompiler classes to handle new or changed AST nodes
- Add test cases that demonstrate the new syntax or features
- Maintain backward compatibility with older Ren'Py versions where possible

Sources: [.gitignore:10-22]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yaml](.github/workflows/python-app.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [testcases/test_un_rpyc.py](testcases/test_un_rpyc.py)

</details>



This document describes the testing framework used to validate the unrpyc decompiler functionality. The testing system ensures that the decompiler works correctly across different usage modes (command-line, game injection, and library usage) and produces accurate results for various Ren'Py script constructs.

## Test Case Organization

The testing system uses a structured approach with reference test cases and automated validation through continuous integration.

```mermaid
graph TD
    testcases["testcases/"]
    compiled["compiled/**/*.rpyc"]
    expected["expected/**/*.rpy"]
    originals["originals/**/*.rpy"]
    test_script["test_un_rpyc.py"]
    
    testcases --> compiled
    testcases --> expected
    testcases --> originals
    testcases --> test_script
    
    subgraph "Input Files"
        compiled["Compiled .rpyc files\nDecompiler inputs"]
    end
    
    subgraph "Reference Files"
        expected["Expected .rpy files\nCorrect decompiler outputs"]
        originals["Original .rpy files\nSource files before compilation"]
    end
    
    subgraph "Test Tools"
        test_script["test_un_rpyc.py\nTest script for game injection"]
    end
```

The directory structure consists of:
- `compiled/`: Contains test `.rpyc` files that serve as inputs for the decompiler
- `expected/`: Contains reference `.rpy` files with expected decompilation results
- `originals/`: Contains original source `.rpy` files (before compilation)
- `test_un_rpyc.py`: Script that tests the game injection decompiler variants

Sources: [.gitignore:20-22](), [testcases/test_un_rpyc.py:64-69]()

## Testing Methods

The framework employs three complementary testing approaches to ensure comprehensive validation:

```mermaid
flowchart LR
    A["Command Line Testing"]
    B["Game Injection Testing"]
    C["CI Integration"]
    
    A --> D["unrpyc.py"]
    B --> E1["un.rpyc injection"]
    B --> E2["bytecode.rpyb injection"]
    B --> E3["un.rpy injection"]
    C --> F["GitHub Actions"]
    
    D --> G["Test RPYC Files"]
    E1 --> G
    E2 --> G
    E3 --> G
    
    G --> H["Compare with Expected"]
    H --> I["Validation"]
```

### Command Line Interface Testing

This approach tests the primary `unrpyc.py` script by:
1. Running it directly against test files
2. Comparing the output with expected results using `diff`

Sources: [.github/workflows/python-app.yaml:30-32]()

### Game Injection Testing

The `test_un_rpyc.py` script tests the three variants of in-game injection:
1. `un.rpyc`: The compiled Python module for direct game injection
2. `bytecode.rpyb`: The bytecode version for injection
3. `un.rpy`: The raw Python script version

This approach uses a specialized mock Ren'Py environment to simulate the game context without requiring a full Ren'Py installation.

Sources: [testcases/test_un_rpyc.py:38-43](), [testcases/test_un_rpyc.py:134-190]()

### Continuous Integration

The GitHub Actions workflow automates testing on multiple Python versions:
- Python 3.9 (minimum supported version)
- Python 3.12 (latest supported version)

This ensures compatibility across Python versions and maintains compatibility as the codebase evolves.

Sources: [.github/workflows/python-app.yaml:13-19]()

## Mock Ren'Py Environment

Since testing the game injection method requires a Ren'Py environment, but shipping a full Ren'Py installation would be impractical, the testing framework includes a minimalistic mock of the Ren'Py engine:

```mermaid
classDiagram
    class "RenpyEnvironment" {
        +script
        +loader
        +script_version
    }
    
    class "Script" {
        +key
        +read_rpyc_data(f, slot)
    }
    
    class "Loader" {
        +load(name, directory, tl)
        +listdirfiles(common)
    }
    
    class "RenpyLoader" {
        +find_spec(fullname, path, target)
        +invalidate_caches()
    }
    
    "RenpyEnvironment" --> "Script" : contains
    "RenpyEnvironment" --> "Loader" : contains
    "Loader" --> "RenpyLoader" : uses
```

The mock environment includes:
- A simulated module structure that mimics Ren'Py's architecture
- File loading capabilities to access test files
- RPYC file parsing functionality to extract compiled script data
- Meta path hooks to simulate Ren'Py's module loading system

Key components are constructed using the `build_renpy_environment()` and `build_module()` functions.

Sources: [testcases/test_un_rpyc.py:203-315]()

## Test Execution Flow

The testing process follows this sequence:

```mermaid
sequenceDiagram
    participant "CI" as "GitHub Actions"
    participant "TestScript" as "test_un_rpyc.py"
    participant "MockEnv" as "Mock Ren'Py Environment"
    participant "Decompiler" as "Decompiler (un.rpyc/un.rpy/bytecode.rpyb)"
    
    "CI"->"TestScript": Run injection tests
    "TestScript"->"TestScript": Parse arguments
    "TestScript"->"TestScript": Resolve file paths
    "TestScript"->"MockEnv": Set up mock environment
    "TestScript"->"TestScript": Store initial environment state
    
    alt Test un.rpyc
        "TestScript"->"Decompiler": Load un.rpyc
        "Decompiler"->"MockEnv": Read and process RPYC data
    else Test un.rpy
        "TestScript"->"Decompiler": Compile and execute un.rpy
    else Test bytecode.rpyb
        "TestScript"->"Decompiler": Load bytecode.rpyb
        "Decompiler"->"MockEnv": Decompress bytecode
    end
    
    "Decompiler"->"MockEnv": Request file list via loader.listdirfiles
    "MockEnv"->"Decompiler": Return file paths
    "Decompiler"->"MockEnv": Process and decompile files
    "Decompiler"->"TestScript": Write results to log file
    
    "TestScript"->"TestScript": Verify environment integrity
    "TestScript"->"TestScript": Validate log file format
    "TestScript"->"TestScript": Check decompilation success/failure counts
    "TestScript"->"CI": Return success/failure status
```

The test script verifies that:
1. The environment is unchanged after execution (no module pollution)
2. The log file has the correct format (beginning/end markers)
3. All files are successfully decompiled without errors
4. The expected number of files was processed

Sources: [testcases/test_un_rpyc.py:45-131]()

## Validation Criteria

The testing framework employs several validation checks to ensure correct functioning:

| Validation | Method | Success Criteria |
|------------|--------|------------------|
| Decompilation Success | Log parsing | All files successfully decompiled |
| Output Correctness | `diff` comparison | Output matches reference files |
| Log Format | Structure verification | Contains proper beginning/end markers |
| File Count | Log analysis | Processed file count matches input count |
| Environment Integrity | State comparison | Python environment unchanged after execution |

The file count verification ensures that the decompiler processed all provided files:

```python
assert len(success) == len(filelist), "Not all files were decompiled"
```

The environment integrity check verifies that the decompiler doesn't modify Python's global state:

```python
assert meta_path == sys.meta_path, "sys.meta_path was changed"
assert modules == sys.modules, "sys.modules was changed"
```

Sources: [testcases/test_un_rpyc.py:101-128]()

## Adding New Test Cases

To extend the test suite with new cases:

1. Add original `.rpy` files to `testcases/originals/`
2. Compile to `.rpyc` using Ren'Py and place in `testcases/compiled/`
3. Create expected output in `testcases/expected/`

The testing framework will automatically include these new files in testing cycles. This process allows for testing specific Ren'Py script constructs or verifying fixes for reported bugs.

Sources: [.gitignore:20-22]()

## Integration with GitHub Actions

The CI workflow is configured to run tests automatically on every pull request and push to the main branches:

```mermaid
flowchart TD
    A["GitHub Push/PR"]
    B["GitHub Actions Workflow"]
    C["Python 3.9 Tests"]
    D["Python 3.12 Tests"]
    E["Command-line Test"]
    F["un.rpyc Test"]
    G["bytecode.rpyb Test"]
    H["un.rpy Test"]
    I["Test Results"]
    
    A --> B
    B --> C
    B --> D
    
    C --> E
    C --> F
    C --> G
    C --> H
    
    D --> E
    D --> F
    D --> G
    D --> H
    
    E & F & G & H --> I
```

The workflow runs all test methods on each Python version and reports success or failure based on the combined results. This ensures that changes to the codebase maintain compatibility with all supported environments and usage modes.

Sources: [.github/workflows/python-app.yaml:6-43]()

## Summary

The testing framework provides comprehensive validation of the unrpyc decompiler across its different usage modes. By using reference test cases, a mock Ren'Py environment, and automated CI testing, the framework ensures that:

1. The command-line decompiler produces correct output
2. The game injection methods function properly
3. The system works across supported Python versions
4. New changes don't break existing functionality

This approach allows for confident development and maintenance of the unrpyc tool while ensuring backward compatibility with existing Ren'Py scripts.