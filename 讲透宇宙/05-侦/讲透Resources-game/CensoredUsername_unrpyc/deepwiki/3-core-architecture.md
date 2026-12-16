<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 3 Core Architecture · fetched 2026-11-16 -->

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

