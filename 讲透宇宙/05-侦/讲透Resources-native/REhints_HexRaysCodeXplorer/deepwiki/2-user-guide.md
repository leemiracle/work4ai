<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/HexRaysCodeXplorer · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)

</details>



This document provides comprehensive guidance for using the HexRaysCodeXplorer plugin within IDA Pro for reverse engineering tasks. It covers the primary user workflows and interface interactions for C++ code analysis, type reconstruction, and advanced decompilation features.

For detailed installation and build instructions, see [Installation and Setup](#1.2). For in-depth coverage of specific analysis techniques, refer to the specialized guides: [Type Reconstruction](#2.1), [Object Explorer](#2.2), [Microcode Analysis](#2.3), [C-tree Analysis and Visualization](#2.4), and [Batch Processing](#2.5).

## Plugin Access and Interface Integration

The HexRaysCodeXplorer plugin integrates seamlessly with IDA Pro's Hex-Rays Decompiler through context menus and keyboard shortcuts. All plugin functionality is accessible through the right-click context menu in the Pseudocode window.

### Context Menu Actions

```mermaid
flowchart TD
    A["Pseudocode Window"] --> B["Right-click Context Menu"]
    B --> C["display_ctree_graph<br/>Ctrl-Alt-T"]
    B --> D["object_explorer<br/>O"]
    B --> E["reconstruct_type<br/>R"]
    B --> F["extract_types_to_file<br/>S"]
    B --> G["extract_ctrees_to_file<br/>C"]
    B --> H["ctree_item_view<br/>V"]
    B --> I["microcode_view<br/>Ctrl-Shift-M"]
    B --> J["jump_to_disasm<br/>J"]
    B --> K["show_copy_item_offset<br/>Q"]
    B --> L["rename_vars<br/>E"]
```

**Plugin Action Integration Workflow**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:602-620](), [README.md:36-41]()

### Keyboard Shortcuts

The plugin registers the following keyboard shortcuts for quick access:

| Action | Shortcut | Function |
|--------|----------|----------|
| Display Ctree Graph | `Ctrl-Alt-T` | `display_ctree_graph` |
| Object Explorer | `O` | `display_vtbl_objects` |
| REconstruct Type | `R` | `reconstruct_type_cb` |
| Jump to Disasm | `J` | `decompiled_line_to_disasm_cb` |
| Extract Types to File | `S` | `extract_all_types` |
| Extract Ctrees to File | `C` | `extract_all_ctrees` |
| Ctree Item View | `V` | `show_current_citem_in_custom_view` |
| Microcode View | `Ctrl-Shift-M` | `display_micvrocode_explorer` |
| Show/Copy Item Offset | `Q` | `show_offset_in_windbg_format` |
| Rename Variables | `E` | `rename_simple_expr` |

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:64-76](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716]()

## Primary Analysis Workflows

### Type Analysis and Reconstruction Workflow

```mermaid
flowchart TD
    A["Select Variable/Object in Pseudocode"] --> B["Right-click → REconstruct Type"]
    B --> C["TypeReconstructor.analyze()"]
    C --> D{"Compiler Format Detection"}
    D -->|MSVC| E["MSVCObjectFormatParser"]
    D -->|GCC| F["GCCObjectFormatParser"]
    E --> G["Parse RTTI Structures"]
    F --> G
    G --> H["Extract Type Information"]
    H --> I["Build ReconstructableType"]
    I --> J["Update IDA Local Types"]
    J --> K["Display Results in Output Window"]
```

**Automatic Type Reconstruction Process**

The type reconstruction feature analyzes selected variables to automatically infer C++ class structures, virtual function tables, and inheritance relationships. Users select a variable holding a pointer to an object instance and invoke the reconstruction process.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [README.md:42-49]()

### Object and VTBL Analysis Workflow

```mermaid
flowchart TD
    A["Right-click → Object Explorer"] --> B["search_objects()"]
    B --> C["object_explorer_form_init()"]
    C --> D["Scan Binary Segments"]
    D --> E["Identify VTBL Structures"]
    E --> F["Parse RTTI Information"]
    F --> G["Generate C-Structures"]
    G --> H["Display in Custom View Window"]
    H --> I["Navigate VTBL List"]
    I --> J["Show Cross-References"]
    I --> K["Jump to Assembly View"]
```

**Object Explorer Navigation Interface**

The Object Explorer provides a specialized interface for navigating virtual function tables and RTTI structures. It automatically generates corresponding C-structures for identified virtual tables and provides navigation capabilities.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:573-582](), [README.md:78-96]()

## Advanced Analysis Features

### C-tree Visualization and Navigation

The plugin provides sophisticated C-tree visualization capabilities through the `display_ctree_graph` function. This feature creates an interactive graph representing the decompiled routine in `citem_t` terms.

```mermaid
graph TD
    A["Current Function in Pseudocode"] --> B["display_ctree_graph()"]
    B --> C["graph_builder_t.apply_to()"]
    C --> D["Build Interactive Graph"]
    D --> E["Create Graph Viewer Widget"]
    E --> F["Highlight Current Cursor Position"]
    F --> G["Enable Node Navigation"]
    G --> H["Support Double-click Jump to Assembly"]
```

**C-tree Graph Generation and Display**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:326-359](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136]()

### Microcode Analysis Interface

The microcode analysis feature provides access to the internal microcode representation used by the Hex-Rays decompiler, accessible through `display_micvrocode_explorer`.

```mermaid
flowchart LR
    A["Pseudocode Window"] --> B["microcode_view Action"]
    B --> C["clear_cached_cfuncs()"]
    C --> D["show_microcode_explorer()"]
    D --> E["Microcode Viewer Window"]
    E --> F["Low-level IR Analysis"]
```

**Microcode Explorer Access Flow**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:587-593]()

### Variable Renaming and Code Navigation

The plugin includes utilities for automatic variable renaming and code navigation:

- **Variable Renaming**: The `rename_simple_expr` function automatically renames duplicating variables with `_2`, `_3` postfixes
- **Disassembly Navigation**: The `decompiled_line_to_disasm_cb` function jumps from pseudocode lines to corresponding assembly code
- **Offset Display**: The `show_offset_in_windbg_format` function displays addresses in WinDbg-compatible format

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:448-462](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:516-525](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:465-512]()

## Batch Processing and Automation

The plugin supports non-interactive batch processing through command-line parameters. This feature enables automated analysis of multiple binary files without user interaction.

### Batch Mode Command Structure

```bash
idaq.exe -OHexRaysCodeXplorer:dump_types:dump_ctrees:CRYPTOcrypto_path_to_idb
```

**Batch Processing Parameters**

```mermaid
flowchart TD
    A["Command Line Options"] --> B["parse_plugin_options()"]
    B --> C{"Parameter Type"}
    C -->|dump_types| D["extract_all_types()"]
    C -->|dump_ctrees| E["dump_funcs_ctree()"]
    C -->|CRYPTO prefix| F["Filter Functions by Prefix"]
    D --> G["Create codexplorer_types_done marker"]
    E --> H["Create codexplorer_ctrees_done marker"]
    F --> I["Process Matching Functions Only"]
```

**Batch Mode Parameter Processing**

The batch mode supports three primary parameters:
- `dump_types`: Extracts all type information to files
- `dump_ctrees`: Dumps C-tree representations to files  
- `CRYPTO<prefix>`: Processes only functions with specified name prefix

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813](), [README.md:97-104]()

## File Export and Analysis Output

The plugin provides comprehensive export capabilities for analysis results:

- **Type Export**: `extract_all_types` exports reconstructed type information and IDA local types
- **C-tree Export**: `extract_all_ctrees` dumps C-tree representations with SHA1 hashes
- **Custom Views**: Results are displayed in specialized IDA custom view windows

These export features enable integration with external analysis tools and support for large-scale malware analysis workflows.

Sources: [README.md:64-68](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:697-698]()

---

