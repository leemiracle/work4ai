<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 4 Specialized Decompilers · fetched 2026-11-16 -->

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

