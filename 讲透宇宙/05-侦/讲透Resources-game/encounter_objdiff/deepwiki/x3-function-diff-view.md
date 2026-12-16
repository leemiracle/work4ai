<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · extra page Function Diff View · fetched 2026-11-16 -->

# Function Diff View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)
- [objdiff-gui/src/views/function_diff.rs](objdiff-gui/src/views/function_diff.rs)
- [objdiff-gui/src/views/symbol_diff.rs](objdiff-gui/src/views/symbol_diff.rs)

</details>



The Function Diff View is a core component of objdiff's GUI interface that visualizes assembly-level differences between corresponding functions from two object files. This view provides a detailed side-by-side comparison of instructions, highlighting differences in opcodes, arguments, and control flow. For information about visualizing data differences, see [Data Diff View](#4.2.2).

## Overview and Key Components

The Function Diff View presents assembly instructions in a two-column format - target code on the left and base code on the right. It employs color-coding and specialized formatting to help users quickly identify various types of differences between function implementations.

```mermaid
graph TD
    subgraph "Function Diff View Components"
        InstrTable["Instruction Table"]
        LeftColumn["Left Column (Target)"]
        RightColumn["Right Column (Base)"]
        
        InstrTable --> LeftColumn
        InstrTable --> RightColumn
        
        LeftColumn --> LineNumbers1["Line Numbers"]
        LeftColumn --> Addresses1["Instruction Addresses"]
        LeftColumn --> Opcodes1["Opcodes"]
        LeftColumn --> Arguments1["Arguments"]
        LeftColumn --> Branches1["Branch Indicators"]

        RightColumn --> LineNumbers2["Line Numbers"]
        RightColumn --> Addresses2["Instruction Addresses"]
        RightColumn --> Opcodes2["Opcodes"]
        RightColumn --> Arguments2["Arguments"]
        RightColumn --> Branches2["Branch Indicators"]
    end

    subgraph "Interactive Features"
        Highlight["Cross-Column Highlighting"]
        Tooltips["Instruction Tooltips"]
        ContextMenus["Context Menus"]
        
        Highlight --> |"Links matching elements"| LeftColumn
        Highlight --> |"Links matching elements"| RightColumn
        Tooltips --> |"Shows details on hover"| InstrTable
        ContextMenus --> |"Provides actions"| InstrTable
    end
```

Sources: [objdiff-gui/src/views/function_diff.rs:22-134](). [objdiff-core/src/diff/display.rs:22-71]().

## Diff Visualization and Color Coding

The Function Diff View uses a sophisticated color-coding system to represent different types of changes between the target and base functions.

```mermaid
classDiagram
    class DiffTextColor {
        <<enum>>
        Normal
        Dim
        Bright
        Replace
        Delete
        Insert
        Rotating(u8)
    }
    
    class InstructionDiffKind {
        <<enum>>
        None
        Normal
        Replace
        Delete
        Insert
        OpMismatch
    }
    
    class DisplaySystem {
        Maps DiffTextColor to UI colors
        Renders instruction differences
        Visualizes branches and relocations
    }
    
    DiffTextColor <-- DisplaySystem
    InstructionDiffKind <-- DisplaySystem
    
    note for DisplaySystem "Instruction rows are color coded:\n- Green: Added instructions\n- Red: Deleted instructions\n- Blue: Modified instructions\n- Normal: Unchanged\n\nArguments use rotating colors to match pairs"
```

Sources: [objdiff-core/src/diff/display.rs:46-56](). [objdiff-gui/src/views/function_diff.rs:173-182]().

### Color Mapping

The system maps logical difference types to visual colors:

| Difference Type | Color | Purpose |
|----------------|-------|---------|
| Normal | Gray | Unchanged content |
| Dim | Dark gray | Secondary information (line numbers) |
| Bright | White | Emphasized content (symbols) |
| Replace | Blue | Modified instructions or arguments |
| Delete | Red | Instructions present only in target |
| Insert | Green | Instructions present only in base |
| Rotating | Various | Matching arguments across columns |

The GUI uses the `match` statement in [objdiff-gui/src/views/function_diff.rs:173-182]() to map these logical colors to actual display colors defined in the application's appearance settings.

## Highlighting System

The Function Diff View implements a sophisticated highlighting system that allows users to identify related elements across both columns.

```mermaid
flowchart TD
    Click["User clicks element"] --> Highlight["Element gets highlighted"]
    Highlight --> MatchFind["Find matching elements"]
    MatchFind --> CrossHighlight["Cross-highlight in other column"]
    
    subgraph "Highlight Types"
        OpcodeHL["Opcode Highlighting"]
        ArgumentHL["Argument Highlighting"]
        SymbolHL["Symbol Highlighting"]
        AddressHL["Address Highlighting"]
    end
    
    Highlight --> OpcodeHL
    Highlight --> ArgumentHL
    Highlight --> SymbolHL
    Highlight --> AddressHL
    
    FunctionViewState["FunctionViewState\nManages highlight state"] --> OpcodeHL
    FunctionViewState --> ArgumentHL
    FunctionViewState --> SymbolHL
    FunctionViewState --> AddressHL
```

Sources: [objdiff-gui/src/views/function_diff.rs:22-71](). [objdiff-core/src/diff/display.rs:80-89]().

The highlighting state is managed by `FunctionViewState`, which maintains separate highlight information for the left and right columns. When a user clicks on an element, the system identifies its type (opcode, argument, symbol, or address) and applies appropriate highlighting to matching elements in both columns.

## Interaction Features

### Hover Tooltips

When hovering over elements in the Function Diff View, detailed contextual information is displayed in tooltips.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Function Diff UI"
    participant Display as "Display System"
    participant Object as "Object Data"
    
    User->>UI: Hover over instruction
    UI->>Display: Request hover data
    Display->>Object: Resolve instruction reference
    Object-->>Display: Return resolved instruction
    Display->>Object: Get instruction info
    Object-->>Display: Return info (bytes, address, etc.)
    Display-->>UI: Format hover items
    UI-->>User: Show tooltip with instruction details
```

Sources: [objdiff-gui/src/views/function_diff.rs:74-102](). [objdiff-core/src/diff/display.rs:539-599]().

Tooltips provide information like:
- Raw instruction bytes
- Virtual addresses (if available)
- Numeric values of arguments
- Symbol information for references
- Additional architecture-specific details

### Context Menus

Right-clicking on elements provides context menus with relevant actions:

```mermaid
flowchart TD
    RightClick["Right click on element"] --> ContextMenu["Show context menu"]
    ContextMenu --> CopyAction["Copy instruction bytes/symbol name"]
    ContextMenu --> NavAction["Navigate to symbol/reference"]
    ContextMenu --> FindAction["Find uses of symbol"]
    
    InstructionContext["instruction_context()"] --> ContextMenu
    SymbolContext["symbol_context()"] --> ContextMenu
    RelocContext["relocation_context()"] --> ContextMenu
```

Sources: [objdiff-gui/src/views/function_diff.rs:104-133](). [objdiff-core/src/diff/display.rs:331-537]().

## Rendering Pipeline

The Function Diff View's rendering process transforms low-level diff information into visually meaningful UI elements:

```mermaid
flowchart LR
    subgraph "Core Library"
        InsDiffRows["InstructionDiffRow"]
        DiffText["DiffText/DiffTextSegment"]
        DisplayRow["display_row()"]
    end
    
    subgraph "GUI Implementation"
        AsmRowUI["asm_row_ui()"]
        AsmColUI["asm_col_ui()"]
        DiffTextUI["diff_text_ui()"]
    end
    
    InsDiffRows --> DisplayRow
    DisplayRow --> DiffText
    DiffText --> DiffTextUI
    DiffTextUI --> AsmRowUI
    AsmRowUI --> AsmColUI
    
    style InsDiffRows fill:#f9f9f9
    style DiffText fill:#f9f9f9
    style DisplayRow fill:#f9f9f9
    style AsmRowUI fill:#f9f9f9
    style AsmColUI fill:#f9f9f9
    style DiffTextUI fill:#f9f9f9
```

Sources: [objdiff-gui/src/views/function_diff.rs:135-273](). [objdiff-core/src/diff/display.rs:151-289]().

The rendering process flows as follows:

1. `InstructionDiffRow` objects contain the core difference information for each instruction
2. `display_row()` translates this into a sequence of `DiffTextSegment` objects
3. `diff_text_ui()` renders each segment as a UI element with appropriate formatting
4. `asm_row_ui()` composes these segments into complete instruction rows
5. `asm_col_ui()` organizes rows into columns and adds interactive features

## Integration with Symbol Navigation

The Function Diff View is tightly integrated with the Symbol List View for navigation. When a user selects a symbol in the Symbol List View, the Function Diff View displays the corresponding function. Conversely, when following references in the Function Diff View, the user is navigated to the appropriate symbol.

```mermaid
sequenceDiagram
    participant SymbolView as "Symbol List View"
    participant FunctionView as "Function Diff View"
    participant DiffViewState as "DiffViewState"
    participant Navigation as "DiffViewNavigation"
    
    SymbolView->>DiffViewState: Navigate to symbol
    DiffViewState->>Navigation: Create navigation request
    Navigation->>DiffViewState: Resolve symbol references
    DiffViewState->>FunctionView: Update view with symbols
    FunctionView->>DiffViewState: User clicks symbol reference 
    DiffViewState->>Navigation: Navigate to referenced symbol
    Navigation->>SymbolView: Update highlighted symbol
```

Sources: [objdiff-gui/src/views/symbol_diff.rs:32-105](). [objdiff-gui/src/views/function_diff.rs:232-280]().

This integration allows for seamless navigation between the high-level symbol overview and detailed function implementations.

## Implementation Details

### Core Data Types

The Function Diff View relies on several core data types to represent and display differences:

| Type | Purpose |
|------|---------|
| `DiffText` | Represents different elements of a diff (opcodes, addresses, symbols) |
| `DiffTextSegment` | Combines text content with color and padding information |
| `DiffTextColor` | Defines the logical color scheme for diff elements |
| `HighlightKind` | Identifies what type of element is highlighted |
| `InstructionDiffRow` | Represents a row in the diff view with change information |
| `FunctionViewState` | Maintains highlighting state for the view |

Sources: [objdiff-core/src/diff/display.rs:22-63](). [objdiff-gui/src/views/function_diff.rs:22-72]().

### Performance Considerations

The Function Diff View efficiently handles large functions through:

1. On-demand rendering using table rows
2. Efficient highlighting by matching only necessary elements
3. Caching of processed instruction information
4. Reuse of layout and formatting objects where possible

When a user selects a function to diff, the view requests only the necessary diff information and renders it incrementally as needed.

---

