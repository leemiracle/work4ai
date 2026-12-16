<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/LazyIDA · page 3 Feature Guide · fetched 2026-11-16 -->

# Feature Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LazyIDA.py](LazyIDA.py)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of LazyIDA's user-facing features and capabilities. LazyIDA is an IDA Pro plugin that extends the disassembler with productivity enhancements including data format conversion, address navigation shortcuts, Hex-Rays decompiler integration, and vulnerability scanning tools.

For installation and setup instructions, see [Getting Started](#2). For technical implementation details, see [Technical Documentation](#4).

## Feature Overview and Access Methods

LazyIDA provides features through three primary interaction methods: keyboard shortcuts, context menus, and automatic hooks. The plugin registers actions across different IDA Pro interface contexts including the disassembly view, hex view, and Hex-Rays decompiler window.

```mermaid
graph TB
    subgraph "User Input Methods"
        HOTKEYS["Keyboard Shortcuts<br/>w, c, v, Shift-W, Ctrl-G"]
        CONTEXT_MENUS["Right-Click Menus<br/>Disasm & Hex Views"]
        DOUBLE_CLICK["Double-Click Actions<br/>Hex-Rays Window"]
    end
    
    subgraph "Plugin Action Handlers"
        HOTKEY_HANDLER["hotkey_action_handler_t<br/>Navigation & Copy Actions"]
        MENU_HANDLER["menu_action_handler_t<br/>Data Conversion & Analysis"]
        HX_HANDLER["hexrays_action_handler_t<br/>Decompiler Features"]
    end
    
    subgraph "Feature Categories"
        DATA_CONVERT["Data Conversion<br/>ACTION_CONVERT[0-9]"]
        ADDR_NAV["Address Navigation<br/>ACTION_COPYEA/FO<br/>ACTION_GOTOCLIPEA/FO"]
        HX_FEATURES["Hex-Rays Integration<br/>ACTION_HX_REMOVERETTYPE<br/>ACTION_HX_COPYNAME"]
        VULN_SCAN["Vulnerability Analysis<br/>ACTION_SCANVUL"]
    end
    
    HOTKEYS --> HOTKEY_HANDLER
    CONTEXT_MENUS --> MENU_HANDLER
    DOUBLE_CLICK --> HX_HANDLER
    
    HOTKEY_HANDLER --> ADDR_NAV
    MENU_HANDLER --> DATA_CONVERT
    MENU_HANDLER --> VULN_SCAN
    HX_HANDLER --> HX_FEATURES
    HX_HANDLER --> ADDR_NAV
```

**Feature Access Summary**

| Feature Category | Access Method | Handler Class |
|-----------------|---------------|---------------|
| Data Conversion | Context Menu | `menu_action_handler_t` |
| Address Navigation | Keyboard Shortcuts | `hotkey_action_handler_t`, `hexrays_action_handler_t` |
| Hex-Rays Integration | Keyboard Shortcuts + Context Menu | `hexrays_action_handler_t` |
| Vulnerability Scanning | Context Menu | `menu_action_handler_t` |

Sources: [LazyIDA.py:82-350](), [LazyIDA.py:351-458](), [LazyIDA.py:516-613]()

## Core Feature Workflows

The following diagram illustrates how user actions flow through the plugin's processing pipeline to produce various outputs:

```mermaid
flowchart TD
    subgraph "Input Sources"
        USER_SELECTION["Selected Bytes/Instructions<br/>idaapi.read_selection()"]
        CURRENT_ITEM["Current Screen Location<br/>idc.get_screen_ea()"]
        CLIPBOARD_INPUT["Clipboard Content<br/>QApplication.clipboard().text()"]
        HX_HIGHLIGHT["Hex-Rays Highlight<br/>idaapi.get_highlight()"]
    end
    
    subgraph "Processing Functions"
        GET_SELECTION["get_selection_size()<br/>Extract byte range"]
        PARSE_LOCATION["parse_location()<br/>Parse address/symbol"]
        FORMAT_CONVERT["Data Format Conversion<br/>Multiple output formats"]
        VULN_CHECK["check_fmt_function()<br/>Static analysis"]
    end
    
    subgraph "Output Channels"
        CLIPBOARD_OUT["System Clipboard<br/>copy_to_clip()"]
        CONSOLE_OUT["IDA Console<br/>print() statements"]
        DIALOG_OUT["VulnChoose Dialog<br/>Results display"]
        NAVIGATION_OUT["Code Navigation<br/>idc.jumpto()"]
    end
    
    USER_SELECTION --> GET_SELECTION
    CURRENT_ITEM --> FORMAT_CONVERT
    CLIPBOARD_INPUT --> PARSE_LOCATION
    HX_HIGHLIGHT --> CLIPBOARD_OUT
    
    GET_SELECTION --> FORMAT_CONVERT
    PARSE_LOCATION --> NAVIGATION_OUT
    FORMAT_CONVERT --> CLIPBOARD_OUT
    VULN_CHECK --> DIALOG_OUT
    
    FORMAT_CONVERT --> CONSOLE_OUT
    PARSE_LOCATION --> CONSOLE_OUT
    VULN_CHECK --> CONSOLE_OUT
```

Sources: [LazyIDA.py:33-53](), [LazyIDA.py:148-276](), [LazyIDA.py:360-402]()

## Platform and Architecture Support

LazyIDA automatically detects the target architecture and adapts its functionality accordingly. The vulnerability scanner specifically supports x86 (32/64-bit) and ARM architectures.

```mermaid
graph LR
    subgraph "Architecture Detection"
        ARCH_VAR["ARCH = idaapi.ph_get_id()"]
        BITS_VAR["BITS = 16/32/64"]
    end
    
    subgraph "Supported Platforms"
        X86_32["x86 32-bit<br/>PLFM_386, 32"]
        X86_64["x86 64-bit<br/>PLFM_386, 64"]
        ARM_32["ARM 32-bit<br/>PLFM_ARM, 32"]
    end
    
    subgraph "Architecture-Specific Features"
        VULN_SCANNING["Format String Scanner<br/>register/stack argument analysis"]
        ADDR_FORMATS["Address Format Handling<br/>EA/FO conversion"]
    end
    
    ARCH_VAR --> X86_32
    ARCH_VAR --> X86_64
    ARCH_VAR --> ARM_32
    
    X86_32 --> VULN_SCANNING
    X86_64 --> VULN_SCANNING
    ARM_32 --> VULN_SCANNING
    
    BITS_VAR --> ADDR_FORMATS
```

Sources: [LazyIDA.py:528-549](), [LazyIDA.py:483-486](), [LazyIDA.py:299-317]()

---

