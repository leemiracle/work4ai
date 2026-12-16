<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · extra page Data Diff View · fetched 2026-11-16 -->

# Data Diff View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-cli/src/views/function_diff.rs](objdiff-cli/src/views/function_diff.rs)
- [objdiff-gui/src/views/data_diff.rs](objdiff-gui/src/views/data_diff.rs)
- [objdiff-gui/src/views/diff.rs](objdiff-gui/src/views/diff.rs)
- [objdiff-gui/src/views/function_diff.rs](objdiff-gui/src/views/function_diff.rs)
- [objdiff-gui/src/views/symbol_diff.rs](objdiff-gui/src/views/symbol_diff.rs)

</details>



The Data Diff View component of objdiff provides a specialized interface for comparing binary data sections between target and base objects. Unlike the Function Diff View ([Function Diff View](#4.2.1)) which focuses on assembly code comparison, the Data Diff View presents a hexadecimal and ASCII representation of data, highlighting differences at the byte level to aid in reverse engineering efforts.

## Overview and Purpose

The Data Diff View serves several key purposes:

- Visualizing byte-level differences in data sections
- Displaying both hexadecimal and ASCII representations of binary data
- Highlighting relocations (references to symbols) within data sections
- Providing contextual information about data through hover tooltips and context menus

Sources: [objdiff-gui/src/views/data_diff.rs:1-20](), [objdiff-gui/src/views/diff.rs:492-517]()

## User Interface Layout

The Data Diff View is organized into a side-by-side comparison format, with the target object on the left and the base object on the right. Each side displays:

- Address column (showing the byte offset from the section start)
- Hexadecimal representation of data (with 16 bytes per row by default)
- ASCII representation of data (showing printable characters)

The view automatically highlights differences between the two sides using distinct visual styling, making it easy to spot changes, insertions, and deletions in the data.

```mermaid
graph TD
    subgraph "Data Diff View UI"
        LeftPanel["Target Object Panel"]
        RightPanel["Base Object Panel"]
        
        LeftPanel --> LeftAddr["Address column"]
        LeftPanel --> LeftHex["Hex representation"]
        LeftPanel --> LeftAscii["ASCII representation"]
        
        RightPanel --> RightAddr["Address column"]
        RightPanel --> RightHex["Hex representation"]
        RightPanel --> RightAscii["ASCII representation"]
    end
    
    Interactions["User Interactions"] --> |"Hover over byte"| ShowRelocation["Show relocation info"]
    Interactions --> |"Right-click"| ContextMenu["Context menu options"]
    Interactions --> |"Scrolling"| Navigation["Navigate through data"]
```

Sources: [objdiff-gui/src/views/data_diff.rs:115-209](), [objdiff-gui/src/views/diff.rs:492-550]()

## Data Representation and Processing

### Hexadecimal Display Format

Each row in the Data Diff View displays 16 bytes (defined by `BYTES_PER_ROW`). The line starts with the address offset shown in hexadecimal format, followed by hex values of each byte, and ending with an ASCII representation of those bytes.

For example:
```
00000000: 01 23 45 67 89 ab cd ef 01 23 45 67 89 ab cd ef  .#Eg.....#Eg....
```

When bytes are associated with a relocation but have a value of zero, they are displayed as `??` instead of `00` to indicate they're meaningful references rather than just zero values.

Sources: [objdiff-gui/src/views/data_diff.rs:16-16](), [objdiff-gui/src/views/data_diff.rs:150-165]()

### Difference Highlighting

The Data Diff View uses visual styling to highlight differences between the target and base objects:

- **None** - Unchanged bytes (displayed normally)
- **Replace** - Bytes that have been changed
- **Delete** - Bytes that exist in the base but not in the target
- **Insert** - Bytes that exist in the target but not in the base

Both the hexadecimal and ASCII representations use this highlighting to make differences easily visible.

Sources: [objdiff-gui/src/views/data_diff.rs:97-104](), [objdiff-gui/src/views/data_diff.rs:182-201]()

### Relocation Handling

Relocations (references to symbols) within the data are specially processed and displayed. When hovering over bytes that contain relocations:

1. The relocation information is displayed, including the symbol name and address
2. Special styling indicates the kind of difference in the relocation (if any)
3. Right-clicking provides context menu options related to the relocation

```mermaid
flowchart TD
    DataSection["Section Data"] --> ProcessData["Process Data Diff"]
    Relocations["Section Relocations"] --> ProcessRelocations["Process Relocation Diff"]
    
    ProcessData --> |"DataDiff objects"| SplitDiffs["split_diffs()"]
    ProcessRelocations --> |"DataRelocationDiff objects"| SplitDiffs
    
    SplitDiffs --> |"Rows of data"| RenderRows["Render Data Rows"]
    
    RenderRows --> |"For each row"| DisplayRow["data_row_ui()"]
    
    DisplayRow --> Address["Display Address"]
    DisplayRow --> HexBytes["Display Hex Bytes"]
    DisplayRow --> AsciiChars["Display ASCII Characters"]
    
    HexBytes --> |"Check for relocations"| ApplyRelocation["Apply relocation styling"]
    HexBytes --> |"Check diff type"| ApplyDiffStyle["Apply diff styling"]
```

Sources: [objdiff-gui/src/views/data_diff.rs:18-45](), [objdiff-gui/src/views/data_diff.rs:152-165]()

## Key Components

### Data Splitting and Processing

The `split_diffs()` function is a core component that:

1. Takes the data diffs and relocation diffs for a section
2. Splits them into rows, with `BYTES_PER_ROW` bytes per row
3. Associates relocations with the appropriate bytes in each row
4. Returns a structure that can be efficiently rendered row by row

This preprocessing step is essential for correctly displaying the data with proper alignment and ensuring relocations are correctly mapped to their corresponding bytes.

Sources: [objdiff-gui/src/views/data_diff.rs:211-271]()

### Interactive Elements

The Data Diff View provides several interactive features:

1. **Hover Information**: Displays details about relocations and symbols when hovering over data bytes
2. **Context Menus**: Provides options like copying data values or navigating to related symbols
3. **Scrolling**: Allows navigation through large data sections with both vertical and horizontal scrolling

```mermaid
sequenceDiagram
    participant User
    participant DataView as "Data Diff View"
    participant DataDiff as "Data Processing"
    participant UI as "UI Components"
    
    User->>DataView: "Select data section for comparison"
    DataView->>DataDiff: "Request section data processing"
    DataDiff->>DataDiff: "split_diffs()"
    DataDiff-->>DataView: "Return processed row data"
    DataView->>UI: "Render data rows"
    
    User->>DataView: "Hover over byte with relocation"
    DataView->>UI: "data_row_hover_ui()"
    UI-->>User: "Show relocation information"
    
    User->>DataView: "Right-click on byte"
    DataView->>UI: "data_row_context_menu()"
    UI-->>User: "Show context menu options"
    
    User->>DataView: "Scroll through data"
    DataView->>UI: "Update scroll position"
    UI-->>User: "Display new data rows"
```

Sources: [objdiff-gui/src/views/data_diff.rs:70-95](), [objdiff-gui/src/views/diff.rs:532-546]()

## Integration with the Objdiff Architecture

The Data Diff View is integrated into the broader objdiff GUI architecture:

1. It's activated when the current view in `DiffViewState` is set to `View::DataDiff`
2. It's rendered as part of the `diff_view_ui()` function in the diff view
3. It receives section data from the ObjectDiff structure generated during the diff process
4. It interacts with the user and updates the application state through the `DiffViewAction` system

```mermaid
graph TD
    subgraph "objdiff-core"
        ObjectDiff["ObjectDiff"]
        SectionDiff["SectionDiff"]
        DataDiff["DataDiff"]
        DataRelocationDiff["DataRelocationDiff"]
        
        ObjectDiff --> SectionDiff
        SectionDiff --> DataDiff
        SectionDiff --> DataRelocationDiff
    end
    
    subgraph "objdiff-gui"
        DiffViewState["DiffViewState"]
        AppState["AppState"]
        DiffUI["diff_view_ui()"]
        DataDiffView["Data Diff View"]
        
        DiffViewState --> |"current_view = View::DataDiff"| DiffUI
        AppState --> DiffViewState
        DiffUI --> |"Render data diff"| DataDiffView
        DataDiffView --> |"DiffViewAction"| DiffViewState
    end
    
    ObjectDiff --> DiffViewState
```

Sources: [objdiff-gui/src/views/symbol_diff.rs:46-52](), [objdiff-gui/src/views/diff.rs:493-549]()

## Technical Implementation Details

### Row Generation and Rendering

The Data Diff View uses a multi-step process to render data:

1. The `split_diffs()` function separates data into rows of 16 bytes
2. For each row, the data is processed to identify and handle:
   - Differences between target and base objects
   - Relocations within the data
   - Special formatting needs (like zero bytes in relocations)
3. The `data_row_ui()` function renders each row with:
   - Address column
   - Hexadecimal representation with appropriate highlighting
   - ASCII representation with appropriate highlighting
4. This is done for both the left (target) and right (base) panels

### Handling Data Relocations

Relocations in binary data often represent important references to other parts of the program. The Data Diff View provides special handling for these:

1. The `data_row_hover()` function generates detailed information about relocations
2. The `data_row_context()` function creates context menu options for relocations
3. The actual rendering handles relocations by:
   - Displaying `??` for zero bytes in relocations
   - Using different styling for relocated bytes
   - Providing rich hover information about the target of the relocation

Sources: [objdiff-gui/src/views/data_diff.rs:18-68](), [objdiff-gui/src/views/data_diff.rs:150-165]()

## Summary

The Data Diff View is a specialized component of the objdiff GUI that provides a byte-level comparison of data sections. It offers a highly visual representation of data differences with both hexadecimal and ASCII views, special handling for relocations, and interactive features like hover information and context menus. This makes it an essential tool for reverse engineers and decompilation projects working with binary data.

Sources: [objdiff-gui/src/views/data_diff.rs:1-271](), [objdiff-gui/src/views/diff.rs:492-550]()

---

