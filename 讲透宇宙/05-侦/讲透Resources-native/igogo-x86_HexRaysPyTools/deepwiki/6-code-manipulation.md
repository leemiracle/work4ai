<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 6 Code Manipulation · fetched 2026-11-16 -->

# Code Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/renames.py](HexRaysPyTools/callbacks/renames.py)
- [readme.md](readme.md)

</details>



HexRaysPyTools provides several powerful features for manipulating decompiled code to improve its readability and understandability. These features enable users to efficiently rename variables, restructure conditional statements, handle complex data structures with negative offsets, and modify function signatures. This page details these code manipulation capabilities and how they are implemented within the plugin.

For information about structure reconstruction, see [Structure Reconstruction](#3). For details on class reconstruction, see [Class Reconstruction](#4).

## Renaming Features

HexRaysPyTools provides sophisticated variable renaming capabilities that go beyond the basic functionality offered by IDA Pro.

### Renaming System Architecture

The following diagram shows the inheritance hierarchy of renaming actions and their relationships:

```mermaid
classDiagram
    class HexRaysPopupAction {
        +check(hx_view)
        +activate(ctx)
    }
    class RenameOther {
        +description: "Take other name"
        +hotkey: "Ctrl+N"
        +check(hx_view)
        +activate(ctx)
        -__extract_rename_info(cfunc, ctree_item)
    }
    class RenameInside {
        +description: "Rename inside argument"
        +hotkey: "Shift+N"
        +check(hx_view)
        +activate(ctx)
        -__extract_rename_info(cfunc, ctree_item)
    }
    class RenameOutside {
        +description: "Take argument name"
        +hotkey: "Ctrl+Shift+N"
        +check(hx_view)
        +activate(ctx)
        -__extract_rename_info(cfunc, ctree_item)
    }
    class RenameUsingAssert {
        +description: "Rename as assert argument"
        +check(hx_view)
        +activate(ctx)
        -__can_be_part_of_assert(cfunc, ctree_item)
    }
    class PropagateName {
        +description: "Propagate name"
        +hotkey: "P"
        +check(hx_view)
        +activate(ctx)
        -__extract_propagate_info(cfunc, ctree_item)
    }
    
    HexRaysPopupAction <|-- RenameOther
    HexRaysPopupAction <|-- RenameInside
    HexRaysPopupAction <|-- RenameOutside
    HexRaysPopupAction <|-- RenameUsingAssert
    HexRaysPopupAction <|-- PropagateName
```

Sources: [HexRaysPyTools/callbacks/renames.py:33-349]()

### Available Renaming Actions

The plugin offers five primary renaming operations:

| Action | Hotkey | Description |
|--------|--------|-------------|
| Take other name | Ctrl+N | Copies the name from another variable in an assignment |
| Rename inside argument | Shift+N | Updates function parameter name based on passed variable name |
| Take argument name | Ctrl+Shift+N | Applies function parameter name to the variable |
| Rename as assert argument | None | Mass-renames functions based on assert statement string arguments |
| Propagate name | P | Recursively propagates a variable's name through the codebase |

Sources: [HexRaysPyTools/callbacks/renames.py:33-143](), [HexRaysPyTools/callbacks/renames.py:206-343]()

### Name Propagation Process

The name propagation feature (triggered by pressing 'P') is particularly powerful as it follows variable usage across function boundaries:

```mermaid
flowchart TD
    A["User selects variable and presses 'P'"] --> B["PropagateName.activate called"]
    B --> C["_NamePropagator created"]
    C --> D["RecursiveObjectDownwardsVisitor.process"]
    D --> E{"Object type?"}
    E --> |"Global Object"| F1["Rename global variable"]
    E --> |"Local Variable"| F2["Rename local variable"]
    E --> |"Structure Member"| F3["Rename structure member"]
    F1 --> G["Refresh decompiler view"]
    F2 --> G
    F3 --> G
```

Sources: [HexRaysPyTools/callbacks/renames.py:266-313](), [HexRaysPyTools/callbacks/renames.py:316-342]()

## If Statement Untangling

The plugin can restructure complex conditional statements to make them more readable through both manual and automatic transformations.

### Manual Transformation

Users can right-click on an `if` statement to manually swap the `then` and `else` branches.

### Automatic Transformation

The plugin automatically transforms patterns like:

```c
if (condition) {
    statement_1;
    statement_2;
    ...
    return another_value;
}
return value;
```

Into the more readable form:

```c
if (opposite_condition) {
    return value;
}
statement_1;
statement_2;
...
return another_value;
```

This eliminates deeply nested code and improves readability by moving the exceptional case to the beginning of the code block.

Sources: [readme.md:192-218]()

## Containing Structures

When working with complex data structures, the plugin helps identify containing structures and improves code representation.

### Finding Containing Structures

When a variable accesses memory outside its structure boundaries (negative offsets), the plugin can help identify the parent structure:

1. Right-click on the variable
2. Select "Containing Structure"
3. Choose the appropriate structure and offset

### CONTAINING_RECORD Pattern Transformation

Before transformation:
```c
v1 = *((_DWORD *)a1 - 3);
```

After transformation:
```c
v1 = CONTAINING_RECORD(a1, struct_name, field_name)->field_outside;
```

This transformation replaces cryptic pointer arithmetic with the standard Windows `CONTAINING_RECORD` macro, making the code significantly more readable.

Sources: [readme.md:135-157]()

## Function Signature Manipulation

The plugin allows direct modification of function signatures from the decompiler view:

### Removing Return Types

Right-clicking on the first line of a function allows converting its return type to `void` or from `void` to `_DWORD`.

### Removing Arguments

Right-clicking on a function argument allows removing it from the signature.

### Converting Calling Conventions

Right-clicking on the calling convention allows switching to `__usercall` or `__userpurge` (same as `__usercall` but the callee cleans the stack).

Sources: [readme.md:158-163]()

## Recasting Variables

The plugin provides hotkeys for type conversions to quickly propagate types between expressions:

```mermaid
graph TD
    A["User selects expression and presses hotkey"] --> B{"Hotkey pressed"}
    B -->|"Shift+L"| C["Apply cast type to left-side variable"]
    B -->|"Shift+R"| D["Apply cast type to right-side variable"]
    C --> E["Refresh view"]
    D --> E
```

The following table shows the effect of recasting operations:

| Original Expression | Shift+L Effect | Shift+R Effect |
|---------------------|----------------|----------------|
| var = (TYPE) expr | var type → TYPE | |
| expr = (TYPE) var | | var type → TYPE |
| function(..., (TYPE) var, ...) | function's argument → TYPE | var type → TYPE |
| (TYPE) function(...) | | function's return type → TYPE |
| return (TYPE) var | function's return type → TYPE | var type → TYPE |
| struct.field = (TYPE) var | field type → TYPE | |
| pstruct->field = (TYPE) var | field type → TYPE | |

Sources: [readme.md:164-177]()

## General Code Manipulation Workflow

All code manipulation features follow a similar workflow pattern:

```mermaid
sequenceDiagram
    participant User
    participant HexRaysView as "Hex-Rays View"
    participant ActionManager as "Action Manager"
    participant RenameCallback as "Rename Callback"
    participant CodeManipulator as "Code Manipulator"
    
    User->>HexRaysView: Right-click on code element
    HexRaysView->>ActionManager: Check applicable actions
    ActionManager->>RenameCallback: Call check() method
    RenameCallback->>ActionManager: Return applicability
    ActionManager->>HexRaysView: Display applicable actions
    User->>HexRaysView: Select action
    HexRaysView->>RenameCallback: Call activate() method
    RenameCallback->>CodeManipulator: Extract required information
    CodeManipulator->>HexRaysView: Apply transformation
    HexRaysView->>User: Display transformed code
```

This sequence illustrates how user interactions are processed through the plugin's action system, with specialized callbacks handling each type of code manipulation action.

Sources: [HexRaysPyTools/callbacks/renames.py:33-49](), [HexRaysPyTools/callbacks/renames.py:345-349]()

## Configuration Options

Several configuration options affect code manipulation behavior:

| Setting | Description | Default |
|---------|-------------|---------|
| debug_message_level | Controls verbosity of debug messages | 0 |
| propagate_through_all_names | Whether to rename all variables or only default ones | False |
| store_xrefs | Whether to store cross-references for later use | True |
| scan_any_type | Whether scanning applies to any variable type | False |

These settings can be configured in `IDADIR\cfg\HexRaysPyTools.cfg`.

Sources: [readme.md:28-36]()

---

