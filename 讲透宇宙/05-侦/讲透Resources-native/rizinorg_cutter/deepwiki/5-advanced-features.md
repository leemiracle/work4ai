<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/img/icons/home.svg](src/img/icons/home.svg)
- [src/menus/DecompilerContextMenu.cpp](src/menus/DecompilerContextMenu.cpp)
- [src/menus/DecompilerContextMenu.h](src/menus/DecompilerContextMenu.h)
- [src/widgets/DecompilerWidget.cpp](src/widgets/DecompilerWidget.cpp)
- [src/widgets/DecompilerWidget.h](src/widgets/DecompilerWidget.h)

</details>



This page covers the advanced capabilities of Cutter that extend beyond basic reverse engineering functionality. These features include decompilation, advanced context menus, debugging integrations, and other specialized tools. For information on basic functionality and user interface components, see [Core Architecture](#2) and [User Interface Components](#3).

## Decompilation Capabilities

Cutter integrates powerful decompilation functionality, allowing users to view high-level code representations of binary functions. This feature helps analysts understand program logic more quickly than through assembly code alone.

### Decompiler Integration

Cutter supports multiple decompilers with Ghidra (`rz-ghidra`) as the default. The decompiler system transforms assembly code into readable C-like pseudocode while preserving semantic annotations.

```mermaid
flowchart TD
    subgraph "Decompilation System"
        UserSelect["User Selects Function"]
        DecompWidget["DecompilerWidget"]
        DecompRequest["Decompilation Request"]
        RzCore["Rizin Core"]
        Decompiler["Decompiler\n(e.g. Ghidra)"]
        RzAnnotCode["RzAnnotatedCode"]
        Display["Display Decompiled Code"]
    end

    UserSelect --> DecompWidget
    DecompWidget --> DecompRequest
    DecompRequest --> RzCore
    RzCore --> Decompiler
    Decompiler --> RzAnnotCode
    RzAnnotCode --> Display
    Display --> DecompWidget
```

Sources: [src/widgets/DecompilerWidget.cpp:23-104](), [src/widgets/DecompilerWidget.cpp:250-293]()

### Annotated Code

Decompiled code is presented as "annotated code" (`RzAnnotatedCode`), which includes:

- **Offset annotations**: Links between decompiled code and original assembly
- **Syntax highlighting**: Makes code more readable
- **Variable annotations**: Shows function parameters and local variables
- **Reference annotations**: Points to functions and global variables
- **Comments**: User or analysis-generated annotations

The system maps these annotations to specific positions in the text, enabling features like cross-referencing and navigation.

Sources: [src/widgets/DecompilerWidget.cpp:614-643](), [src/widgets/DecompilerWidget.cpp:356-372]()

### Decompiler Widget UI

The DecompilerWidget provides a full-featured interface for interacting with decompiled code:

```mermaid
graph TD
    subgraph "DecompilerWidget Components"
        TextEdit["Text Edit Area"]
        DecompSelect["Decompiler Selection"]
        ProgressLabel["Progress Indicator"]
        ContextMenu["Context Menu"]
    end

    subgraph "Features"
        Highlighting["Code Highlighting"]
        PCHighlight["PC Highlighting"]
        BreakpointView["Breakpoint Visualization"]
        WordMatching["Word Matching"]
        CursorSync["Cursor Position Sync"]
    end

    TextEdit --> Highlighting
    TextEdit --> PCHighlight
    TextEdit --> BreakpointView
    TextEdit --> WordMatching
    TextEdit --> CursorSync
    TextEdit --> ContextMenu
```

Sources: [src/widgets/DecompilerWidget.cpp:34-39](), [src/widgets/DecompilerWidget.cpp:459-477]()

## Advanced Context Menu

Cutter's decompiler view provides a powerful context menu system that offers functionality specific to the item under the cursor. This enhances analysis productivity by providing quick access to relevant operations.

### Menu Structure and Features

| Category | Features | Key Actions |
|----------|----------|------------|
| Copy Operations | Copy text, addresses, and references | Copy instruction address, reference address |
| Navigation | Show in other views | Navigate to disassembly, hexdump, or other views |
| Comments | Add, edit, delete comments | Add context to specific instructions or variables |
| Naming | Rename functions, variables, and flags | Improve code readability with meaningful names |
| References | Show cross-references | Find all references to a function or variable |
| Variables | Edit function variables | Modify variable types and names |
| Debugging | Manage breakpoints, execution flow | Set breakpoints, continue until line, set PC |

Sources: [src/menus/DecompilerContextMenu.cpp:17-70](), [src/menus/DecompilerContextMenu.cpp:158-266]()

### Context-Sensitive Behavior

The context menu adapts based on what's under the cursor:

```mermaid
flowchart TD
    Cursor["Cursor Position"] --> Detection["Annotation Detection"]
    
    Detection --> DecisionPoint{"What type\nof item?"}
    
    DecisionPoint -->|"Function"| FunctionMenu["Function Options\n- Rename function\n- Show in Graph\n- Add/Edit comments\n- Show Xrefs"]
    
    DecisionPoint -->|"Variable"| VariableMenu["Variable Options\n- Rename variable\n- Edit variable\n- Show references"]
    
    DecisionPoint -->|"Global Reference"| ReferenceMenu["Reference Options\n- Show in disassembly\n- Copy reference address\n- Rename reference"]
    
    DecisionPoint -->|"Any Line"| GeneralMenu["General Options\n- Add comment\n- Set breakpoint\n- Continue until line"]
```

Sources: [src/menus/DecompilerContextMenu.cpp:202-225](), [src/menus/DecompilerContextMenu.cpp:398-465]()

### Breakpoint Management

The context menu includes sophisticated breakpoint handling:

- Toggle breakpoints at specific addresses
- Advanced breakpoint configuration
- Multi-breakpoint management within a single line
- Debug continuation to the selected line

Sources: [src/menus/DecompilerContextMenu.cpp:498-525](), [src/widgets/DecompilerWidget.cpp:556-574]()

## Synchronization with Other Views

The decompiler view is fully synchronized with other views in Cutter, providing a cohesive analysis experience.

### Address Synchronization

The decompiled code position is synchronized with the current seek address, showing the function containing that address. Navigation within the decompiler (clicking on references) will also update other views.

```mermaid
graph TD
    subgraph "Synchronization System"
        Seek["CutterSeekable Interface"]
        DecompilerWidget["DecompilerWidget"]
        DisassemblyView["Disassembly View"]
        GraphView["Graph View"]
        HexdumpView["Hexdump View"]
    end

    Seek --> |"update"| DecompilerWidget
    Seek --> |"update"| DisassemblyView
    Seek --> |"update"| GraphView
    Seek --> |"update"| HexdumpView
    
    DecompilerWidget --> |"seek change"| Seek
    DisassemblyView --> |"seek change"| Seek
    GraphView --> |"seek change"| Seek
    HexdumpView --> |"seek change"| Seek
```

Sources: [src/widgets/DecompilerWidget.cpp:412-456](), [src/widgets/DecompilerWidget.cpp:522-530]()

### Selection Highlighting

Clicking on a function or variable in the decompiler view highlights all instances of that item, making it easier to track usage throughout the code.

Sources: [src/widgets/DecompilerWidget.cpp:464-477]()

## Debugging Integration

The decompiler is integrated with Cutter's debugging capabilities, offering several advanced features:

### PC Highlighting

When debugging, the current program counter (PC) is highlighted in the decompiled code, making it easy to track execution.

Sources: [src/widgets/DecompilerWidget.cpp:542-553]()

### Breakpoint Visualization

Breakpoints are visually indicated in the decompiled code, with different states (enabled/disabled) clearly displayed.

Sources: [src/widgets/DecompilerWidget.cpp:556-574](), [src/widgets/DecompilerWidget.cpp:199-238]()

### Debug Control Actions

The decompiler context menu provides debug control actions specific to the current line:

- Continue execution until the selected line
- Set program counter to the selected address
- Add, remove, or edit breakpoints

Sources: [src/menus/DecompilerContextMenu.cpp:527-536](), [src/menus/DecompilerContextMenu.cpp:540-558]()

## Python and Jupyter Integration

Cutter provides integration with Python and Jupyter notebooks, allowing for advanced scripting and automation capabilities.

### Python Scripting

Python scripts can interact with Cutter's core functionality, enabling:
- Automated analysis tasks
- Custom visualization
- Batch processing of binaries
- Creation of specialized analysis tools

### Jupyter Notebook Interface

The Jupyter integration allows:
- Interactive analysis sessions
- Documentation of reverse engineering workflows
- Sharing of analysis results
- Combining code, visualization, and documentation

Note: While these Python integration capabilities are mentioned in the TOC, the specific implementation details aren't covered in the provided source files.

## Configuration Options

The decompiler and its advanced features can be configured through various settings:

### Decompiler Selection

Users can select from multiple decompilers if available, with preferences saved between sessions.

Sources: [src/widgets/DecompilerWidget.cpp:53-69](), [src/widgets/DecompilerWidget.cpp:374-378]()

### Syntax Highlighting Options

The decompiled code display supports two highlighting modes:
- Annotation-based highlighting (using code structure information)
- Standard syntax highlighting (based on language patterns)

Sources: [src/widgets/DecompilerWidget.cpp:658-667](), [src/widgets/DecompilerWidget.cpp:495-505]()

### Font and Color Settings

The appearance of the decompiled code can be customized with user-defined fonts and colors.

Sources: [src/widgets/DecompilerWidget.cpp:459-461](), [src/widgets/DecompilerWidget.cpp:495-505]()

---

