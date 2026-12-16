<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/LazyIDA · page 4 Technical Documentation · fetched 2026-11-16 -->

# Technical Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LazyIDA.py](LazyIDA.py)

</details>



This document provides a comprehensive technical reference for the LazyIDA plugin's internal architecture and implementation details. It covers the plugin's core components, initialization process, action handling system, and integration points with IDA Pro's API.

For user-facing feature documentation, see [Feature Guide](#3). For development setup and contribution guidelines, see [Development and Maintenance](#5).

## Plugin Architecture Overview

LazyIDA implements a single-file plugin architecture centered around the `LazyIDA_t` class, which serves as the main plugin entry point and manages all subsystems. The plugin integrates with IDA Pro through multiple API layers including the core Python API, UI hooks, and Hex-Rays decompiler callbacks.

### Plugin Initialization Flow

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "LazyIDA_t"
    participant Actions as "Action Handlers" 
    participant Hooks as "Hook System"
    participant HexRays as "Hex-Rays API"
    
    Note over IDA,HexRays: Plugin Loading Phase
    
    IDA->>Plugin: "PLUGIN_ENTRY()"
    Plugin->>Plugin: "init()"
    Plugin->>Plugin: "Architecture Detection (ARCH, BITS)"
    
    Note over Plugin,Actions: Action Registration
    Plugin->>Actions: "Register menu_action_handler_t"
    Plugin->>Actions: "Register hotkey_action_handler_t" 
    Plugin->>Actions: "Register hexrays_action_handler_t"
    
    Note over Plugin,Hooks: Hook Installation
    Plugin->>Hooks: "UI_Hook.hook()"
    Plugin->>HexRays: "init_hexrays_plugin()"
    Plugin->>HexRays: "install_hexrays_callback()"
    
    Plugin-->>IDA: "PLUGIN_KEEP"
    
    Note over IDA,HexRays: Runtime Phase
    
    IDA->>Actions: "User Action Trigger"
    Actions->>Plugin: "Process Action"
    Hooks->>Plugin: "UI Events"
    HexRays->>Plugin: "Decompiler Events"
```

The plugin initialization occurs in `LazyIDA_t.init()` and follows a strict sequence: architecture detection, action registration, and hook installation. The `PLUGIN_ENTRY()` function at [LazyIDA.py:634-635]() returns the plugin instance to IDA Pro.

**Sources: [LazyIDA.py:516-635]()**

### Core Plugin Class Structure

The `LazyIDA_t` class manages the complete plugin lifecycle through three main phases:

| Phase | Method | Responsibilities |
|-------|--------|------------------|
| Initialization | `init()` | Architecture detection, action registration, hook installation |
| Runtime | `run()` | Not used (actions handled via handlers) |
| Termination | `term()` | Action cleanup, hook removal, resource deallocation |

The plugin maintains state through instance variables:
- `hexrays_inited`: Boolean flag tracking Hex-Rays plugin status
- `registered_actions`: List of registered action identifiers  
- `registered_hx_actions`: List of Hex-Rays specific actions
- `ui_hook`: UI_Hook instance for popup menu integration
- `hx_hook`: HexRays_Hook instance for decompiler callbacks

**Sources: [LazyIDA.py:516-635]()**

### Architecture Detection System

```mermaid
graph TD
    Init["LazyIDA_t.init()"] --> ArchDetect["Architecture Detection"]
    ArchDetect --> GetPlatform["idaapi.ph_get_id()"]
    ArchDetect --> GetBits["SDK Version Check"]
    
    GetBits --> SDK900{"IDA_SDK_VERSION >= 900"}
    SDK900 -->|Yes| Modern["inf_is_64bit(), inf_is_32bit_exactly(), inf_is_16bit()"]
    SDK900 -->|No| Legacy["get_inf_structure().is_64bit(), is_32bit()"]
    
    Modern --> SetGlobals["Set ARCH, BITS globals"]
    Legacy --> SetGlobals
    
    SetGlobals --> RegisterActions["Action Registration"]
```

The plugin detects the target architecture and bitness during initialization, storing results in global variables `ARCH` and `BITS` at [LazyIDA.py:30-31](). This information determines feature availability, particularly for the vulnerability scanning functionality which supports x86/x64 and ARM architectures.

**Sources: [LazyIDA.py:528-549]()**

## Action Handler System

LazyIDA implements a three-tier action handler architecture, with each handler class specialized for different interaction contexts within IDA Pro.

### Action Handler Classes

```mermaid
graph TB
    subgraph "Action Constants"
        HotkeyActions["ACTION_COPYEA, ACTION_COPYFO<br/>ACTION_GOTOCLIPEA, ACTION_GOTOCLIPFO"]
        MenuActions["ACTION_CONVERT[0-9], ACTION_XORDATA<br/>ACTION_FILLNOP, ACTION_SCANVUL"] 
        HexRaysActions["ACTION_HX_REMOVERETTYPE, ACTION_HX_COPYEA<br/>ACTION_HX_COPYFO, ACTION_HX_COPYNAME<br/>ACTION_HX_GOTOCLIPEA, ACTION_HX_GOTOCLIPFO"]
    end
    
    subgraph "Handler Classes"
        HotkeyHandler["hotkey_action_handler_t"]
        MenuHandler["menu_action_handler_t"]
        HexRaysHandler["hexrays_action_handler_t"]
    end
    
    subgraph "Processing Functions"
        AddressOps["Address Operations<br/>copy_to_clip(), parse_location()"]
        DataConvert["Data Conversion<br/>Format-specific processing"]
        VulnScan["Vulnerability Analysis<br/>check_fmt_function()"]
        RetTypeRemoval["Return Type Management<br/>remove_rettype()"]
    end
    
    HotkeyActions --> HotkeyHandler
    MenuActions --> MenuHandler  
    HexRaysActions --> HexRaysHandler
    
    HotkeyHandler --> AddressOps
    MenuHandler --> DataConvert
    MenuHandler --> VulnScan
    HexRaysHandler --> AddressOps
    HexRaysHandler --> RetTypeRemoval
```

Each handler class extends `idaapi.action_handler_t` and implements two required methods:
- `activate(ctx)`: Processes the specific action when triggered
- `update(ctx)`: Determines action availability based on current context

**Sources: [LazyIDA.py:82-459]()**

### Hotkey Action Processing

The `hotkey_action_handler_t` class handles keyboard shortcuts for address operations:

| Action | Hotkey | Function |
|--------|--------|----------|
| `ACTION_COPYEA` | W | Copy current effective address |
| `ACTION_COPYFO` | Shift+W | Copy current file offset |
| `ACTION_GOTOCLIPEA` | Shift+G | Navigate to clipboard EA |
| `ACTION_GOTOCLIPFO` | Ctrl+Shift+G | Navigate to clipboard FO |

The handler uses `idc.get_screen_ea()` to obtain the current cursor position and `parse_location()` for clipboard address parsing. Context validation ensures actions are only enabled in disassembly and hex views through widget type checking.

**Sources: [LazyIDA.py:82-139]()**

### Menu Action Processing

The `menu_action_handler_t` class processes context menu operations, including data conversion and analysis features. The handler implements a comprehensive data conversion system supporting multiple output formats:

```mermaid
graph LR
    subgraph "Input Sources"
        Selection["idaapi.read_selection()"]
        CurrentItem["idc.get_screen_ea()"]
    end
    
    subgraph "Conversion Formats"
        String["ACTION_CONVERT[0]: Escaped String"]
        HexString["ACTION_CONVERT[1]: Hex String"] 
        CArray["ACTION_CONVERT[2-5]: C Arrays"]
        PyList["ACTION_CONVERT[6-9]: Python Lists"]
    end
    
    subgraph "Data Operations" 
        XOR["ACTION_XORDATA: XOR with user value"]
        FillNOP["ACTION_FILLNOP: Fill with 0x90"]
        VulnScan["ACTION_SCANVUL: Format string analysis"]
    end
    
    Selection --> String
    Selection --> HexString
    Selection --> CArray
    Selection --> PyList
    CurrentItem --> XOR
    CurrentItem --> FillNOP
    CurrentItem --> VulnScan
```

The vulnerability scanner (`ACTION_SCANVUL`) implements sophisticated static analysis targeting format string vulnerabilities across multiple architectures, with results displayed via the `VulnChoose` dialog class.

**Sources: [LazyIDA.py:140-350]()**

### Hex-Rays Action Processing

The `hexrays_action_handler_t` class provides decompiler-specific functionality, including return type manipulation and enhanced navigation. The `remove_rettype()` method implements stateful return type toggling by storing original type information in the `ret_type` dictionary.

**Sources: [LazyIDA.py:351-459]()**

## Hook Integration System

LazyIDA integrates with IDA Pro's event system through two specialized hook classes that provide dynamic menu population and event interception.

### UI Hook Architecture

```mermaid
graph TD
    UIHook["UI_Hook"] --> PopupEvent["finish_populating_widget_popup()"]
    PopupEvent --> WidgetCheck["Widget Type Detection"]
    
    WidgetCheck --> DisasmWidget{"BWN_DISASM"}
    WidgetCheck --> HexWidget{"BWN_HEXVIEW/BWN_DUMP"} 
    
    DisasmWidget -->|Selection Available| AttachConvert["Attach Conversion Actions"]
    HexWidget -->|Selection Available| AttachConvert
    
    AttachConvert --> ConvertActions["ACTION_CONVERT[0-9]<br/>ACTION_XORDATA, ACTION_FILLNOP"]
    
    DisasmWidget -->|Architecture Support| AttachVuln["Attach Vulnerability Scanner"]
    AttachVuln --> VulnAction["ACTION_SCANVUL"]
```

The `UI_Hook` class extends `idaapi.UI_Hooks` and implements `finish_populating_widget_popup()` to dynamically add context menu items based on current selection state and widget type. SDK version compatibility is handled through conditional attribute access for `widget_type` vs `form_type`.

**Sources: [LazyIDA.py:460-487]()**

### Hex-Rays Hook Architecture

The `HexRays_Hook` class provides decompiler event handling through a callback function that processes `hxe_populating_popup` and `hxe_double_click` events:

```mermaid
graph TD
    HexRaysHook["HexRays_Hook.callback()"] --> EventCheck{"Event Type"}
    
    EventCheck -->|hxe_populating_popup| PopupHandler["Popup Menu Handler"]
    EventCheck -->|hxe_double_click| ClickHandler["Double Click Handler"]
    
    PopupHandler --> ItemCheck{"Item Type Check"}
    ItemCheck -->|VDI_FUNC| AttachRemoveType["Attach ACTION_HX_REMOVERETTYPE"]
    ItemCheck -->|VDI_EXPR + funcptr| AttachRemoveType
    
    ClickHandler --> ExprCheck{"Expression Analysis"}
    ExprCheck -->|Contains '->'| VtableJump["Vtable Navigation"]
    VtableJump --> NameResolution["Symbol Resolution"]
    NameResolution --> JumpTo["idc.jumpto()"]
```

The double-click handler implements intelligent vtable navigation by parsing decompiled expressions and attempting symbol resolution for function pointer calls.

**Sources: [LazyIDA.py:489-515]()**

### Hook Lifecycle Management

Both hook classes are managed through the main plugin lifecycle:
- Installation occurs during `LazyIDA_t.init()`
- Removal occurs during `LazyIDA_t.term()`
- The UI hook uses `.hook()` and `.unhook()` methods
- The Hex-Rays hook uses `install_hexrays_callback()` and `remove_hexrays_callback()`

**Sources: [LazyIDA.py:584-585, 609-610, 619-632]()**

## Data Processing Pipeline

LazyIDA implements a comprehensive data processing pipeline that handles address conversion, format transformation, and vulnerability analysis through specialized utility functions.

### Address Processing Functions

```mermaid
graph LR
    subgraph "Address Input"
        ClipboardAddr["clip_text()"]
        ScreenAddr["idc.get_screen_ea()"]
    end
    
    subgraph "Address Parsing"
        ParseLoc["parse_location()"]
        HexParse["int(loc, 16)"]
        NameParse["idc.get_name_ea_simple()"]
    end
    
    subgraph "Address Conversion"
        EAtoFO["idaapi.get_fileregion_offset()"]
        FOtoEA["idaapi.get_fileregion_ea()"]
    end
    
    subgraph "Output"
        ClipboardOut["copy_to_clip()"]
        Navigation["idc.jumpto()"]
    end
    
    ClipboardAddr --> ParseLoc
    ScreenAddr --> EAtoFO
    
    ParseLoc --> HexParse
    ParseLoc --> NameParse
    
    HexParse --> FOtoEA
    EAtoFO --> ClipboardOut
    FOtoEA --> Navigation
```

The `parse_location()` function at [LazyIDA.py:39-53]() implements intelligent address parsing that handles hexadecimal values, named locations, and file offset conversion. It returns a tuple containing the resolved address, a boolean indicating named resolution, and the original text.

**Sources: [LazyIDA.py:33-53]()**

### Vulnerability Analysis Engine

The format string vulnerability scanner implements multi-architecture static analysis through the `check_fmt_function()` method:

| Architecture | Calling Convention | Format Argument Register/Stack |
|--------------|-------------------|--------------------------------|
| x86-32 | cdecl | Stack-based (`[esp+X]`) |
| x86-64 | System V AMD64 | `rdi`, `rsi`, `rdx`, `rcx`, `r8` |
| ARM-32 | AAPCS | `R0`, `R1`, `R2`, `R3` |

The scanner traces backwards from printf-family function calls to identify format string arguments and validates their memory segment permissions to detect potential vulnerabilities.

**Sources: [LazyIDA.py:281-350]()**

### Data Format Conversion

The conversion system supports multiple output formats through action-specific processing:

```mermaid
graph TD
    subgraph "Input Processing"
        GetBytes["idc.get_bytes()"]
        ByteArray["bytearray() conversion"]
    end
    
    subgraph "Format Conversion"
        EscapedStr["Escaped String: \\x%02X"]
        HexStr["Hex String: %02X"]
        CArrayByte["C Array BYTE: 0x%02X"]
        CArrayWord["C Array WORD: u16()"]
        CArrayDword["C Array DWORD: u32()"] 
        CArrayQword["C Array QWORD: u64()"]
        PyListByte["Python List BYTE: 0x%02X"]
        PyListWord["Python List WORD: u16()"]
        PyListDword["Python List DWORD: u32()"]
        PyListQword["Python List QWORD: u64()"]
    end
    
    subgraph "Output"
        CopyClip["copy_to_clip()"]
        PrintOutput["print()"]
    end
    
    GetBytes --> ByteArray
    ByteArray --> EscapedStr
    ByteArray --> HexStr
    ByteArray --> CArrayByte
    ByteArray --> CArrayWord
    ByteArray --> CArrayDword
    ByteArray --> CArrayQword
    ByteArray --> PyListByte
    ByteArray --> PyListWord
    ByteArray --> PyListDword
    ByteArray --> PyListQword
    
    EscapedStr --> CopyClip
    HexStr --> CopyClip
    CArrayByte --> CopyClip
    CArrayWord --> CopyClip
    CArrayDword --> CopyClip
    CArrayQword --> CopyClip
    PyListByte --> CopyClip
    PyListWord --> CopyClip
    PyListDword --> CopyClip
    PyListQword --> CopyClip
    
    CopyClip --> PrintOutput
```

The conversion functions use struct unpacking helpers (`u16`, `u32`, `u64`) defined at [LazyIDA.py:26-28]() for multi-byte data handling with proper endianness.

**Sources: [LazyIDA.py:148-276]()**

---

