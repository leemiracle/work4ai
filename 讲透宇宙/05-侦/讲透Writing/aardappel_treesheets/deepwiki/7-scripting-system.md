<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 7 Scripting System · fetched 2026-11-12 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/script_reference.html
- src/lobster_impl.cpp
- src/script_interface.h
- src/treesheets_impl.h

</details>



The scripting system provides automation capabilities for TreeSheets through the Lobster programming language. It enables users to create scripts that can manipulate documents, navigate cell hierarchies, modify content, and perform complex data processing tasks.

For information about the data model that scripts operate on, see [Grid and Cell Architecture](#3.1). For details about the application's core document management, see [Document Management](#2.2).

## Architecture Overview

The scripting system consists of three main layers: the Lobster runtime, a bridge interface, and the TreeSheets implementation. Scripts written in Lobster call native functions that are implemented by TreeSheets to manipulate documents.

**Scripting System Architecture**
```mermaid
graph TB
    subgraph "Lobster Runtime"
        [LobsterVM]
        [LobsterCompiler]
        [NativeRegistry]
    end
    
    subgraph "Bridge Layer"
        ["ScriptInterface (Abstract)"]
        ["AddTreeSheets() Registry"]
        ["script::si (Global Pointer)"]
    end
    
    subgraph "TreeSheets Implementation"
        ["TreeSheetsScriptImpl"]
        ["Document"]
        ["Cell"]
        ["Grid"]
    end
    
    subgraph "Script Files"
        ["User Scripts (.lobster)"]
        ["std.lobster"]
    end
    
    "User Scripts (.lobster)" --> [LobsterCompiler]
    "std.lobster" --> [LobsterCompiler]
    [LobsterCompiler] --> [LobsterVM]
    [LobsterVM] --> [NativeRegistry]
    [NativeRegistry] --> "AddTreeSheets() Registry"
    "AddTreeSheets() Registry" --> "script::si (Global Pointer)"
    "script::si (Global Pointer)" --> ["ScriptInterface (Abstract)"]
    ["ScriptInterface (Abstract)"] --> ["TreeSheetsScriptImpl"]
    ["TreeSheetsScriptImpl"] --> ["Document"]
    ["TreeSheetsScriptImpl"] --> ["Cell"]
    ["TreeSheetsScriptImpl"] --> ["Grid"]
```

Sources: [src/treesheets_impl.h:1-53](), [src/lobster_impl.cpp:1-13](), [src/script_interface.h:1-48]()

**Script Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant MyFrame["MyFrame"]
    participant TSImpl["TreeSheetsScriptImpl"]
    participant LobsterVM["Lobster VM"]
    participant Doc["Document"]
    
    User->>MyFrame: "Execute Script"
    MyFrame->>TSImpl: "ScriptRun(filename)"
    TSImpl->>TSImpl: "SwitchToCurrentDocument()"
    TSImpl->>LobsterVM: "RunLobster(filename)"
    LobsterVM->>TSImpl: "si->SetText(string_view)"
    TSImpl->>TSImpl: "AddUndoIfNecessary()"
    TSImpl->>Doc: "AddUndo(lowestcommonancestor)"
    TSImpl->>Doc: "Modify Cell::text"
    LobsterVM->>TSImpl: "Return"
    TSImpl->>Doc: "UpdateLayout() & Refresh()"
    TSImpl->>MyFrame: "Return Error String"
```

Sources: [src/treesheets_impl.h:14-53](), [src/lobster_impl.cpp:13-184]()

## 7.1 Lobster Integration

The Lobster integration layer handles script compilation, execution, and native function registration. The integration utilizes a `NativeRegistry` [src/lobster_impl.cpp:13-13]() to bind C++ methods to Lobster functions under the `ts` namespace.

For details, see [Lobster Integration](#7.1).

### Native Function Registration

TreeSheets functions are exposed to Lobster scripts through the native function registry `nfr` inside `AddTreeSheets` [src/lobster_impl.cpp:13-13](). Each function is registered with type signatures and documentation:

```cpp
nfr("goto_root", "", "", "",
    "makes the root of the document the current cell. this is the default at the start "
    "of any script, so this function is only needed to return there.",
    [](StackPtr &, VM &) {
        si->GoToRoot();
        return NilVal();
    });
```

The registration pattern includes:
- **Function name**: Prefixed with `ts.` in scripts.
- **Signatures**: Parameter names and types (e.g., "I" for Int, "S" for String, "F}:4" for float4/color, "B" for Boolean) [src/lobster_impl.cpp:128-134]().
- **Implementation**: Lambda implementation calling the `si` (`ScriptInterface`) pointer [src/lobster_impl.cpp:11-11]().

Sources: [src/lobster_impl.cpp:13-184](), [src/script_interface.h:50-53]()

## 7.2 Script Interface

The `ScriptInterface` abstract class [src/script_interface.h:6-48]() defines the contract between the Lobster runtime and TreeSheets. The `TreeSheetsScriptImpl` class [src/treesheets_impl.h:1-1]() provides the concrete implementation that manipulates TreeSheets documents and manages the undo stack during script execution.

For details, see [Script Interface](#7.2).

### Navigation and Mutation

Scripts can navigate through the document hierarchy and modify content using a cursor-based approach maintained in `TreeSheetsScriptImpl` via the `current` cell pointer [src/treesheets_impl.h:3-3]():

| Category | Key Methods | Implementation |
|----------|-------------|----------------|
| **Navigation** | `GoToRoot`, `GoToParent`, `GoToChild`, `GoToColumnRow` | [src/treesheets_impl.h:64-105]() |
| **Content** | `GetText`, `SetText`, `GetNote`, `SetNote` | [src/treesheets_impl.h:107-123]() |
| **Structure** | `CreateGrid`, `InsertColumn`, `InsertRow`, `Delete` | [src/treesheets_impl.h:125-155]() |
| **Visuals** | `SetBackgroundColor`, `SetTextColor`, `SetRelativeSize`, `SetStyle` | [src/treesheets_impl.h:157-193]() |

### Undo Management

The scripting system automatically handles undo state via `AddUndoIfNecessary` [src/treesheets_impl.h:14-28](). It tracks a `lowestcommonancestor` [src/treesheets_impl.h:4-4]() to ensure that multiple changes within the same sub-tree only trigger a single undo generation where appropriate, preventing redundant undo states [src/treesheets_impl.h:17-27](). When a modification occurs, it calls `document->AddUndo(lowestcommonancestor, ...)` [src/treesheets_impl.h:33-33]().

Sources: [src/treesheets_impl.h:14-34](), [src/script_interface.h:6-48]()

## 7.3 Script API Reference

The scripting API provides a comprehensive set of functions for interacting with every aspect of a TreeSheets document. This includes cell text, grid structure, styling, and even user interaction via file dialogs.

For details, see [Script API Reference](#7.3).

### Example API Usage

The following table highlights common functions available to scripts as documented in the auto-generated reference:

| Function | Lobster Signature | Description |
|----------|-------------------|-------------|
| `ts.get_text` | `() -> string` | Gets the text of the current cell [src/lobster_impl.cpp:76-77]() |
| `ts.set_text` | `(text: string)` | Sets the text of the current cell [src/lobster_impl.cpp:82-86]() |
| `ts.num_children` | `() -> int` | Returns total children (rows * columns) [src/lobster_impl.cpp:47-50]() |
| `ts.selection` | `() -> int2, int2` | Returns (size) and (position) of selection [src/lobster_impl.cpp:56-62]() |
| `ts.set_style_bits` | `(stylebits: int)` | Sets bold(1), italic(2), fixed(4), etc. [src/lobster_impl.cpp:159-165]() |
| `ts.load_document` | `(filename: string) -> int` | Loads a document and makes it active [src/lobster_impl.cpp:185-189]() |

Sources: [TS/docs/script_reference.html:10-109](), [src/lobster_impl.cpp:14-184]()

---

