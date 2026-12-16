<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 1 Overview · fetched 2026-11-16 -->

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

