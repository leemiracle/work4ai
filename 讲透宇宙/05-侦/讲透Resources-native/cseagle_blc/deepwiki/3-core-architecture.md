<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [ast.cc](ast.cc)
- [blc_sleigh_files.tgz](blc_sleigh_files.tgz)
- [cast.cc](cast.cc)
- [plugin.cc](plugin.cc)
- [plugin.hh](plugin.hh)
- [run.cc](run.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This document describes the core architecture of the blc plugin, which integrates Ghidra's decompiler into IDA Pro. It covers the main system components, data flow, and how the plugin bridges IDA Pro's analysis capabilities with Ghidra's decompilation engine.

For information about installation and setup, see [Installation](#2.1). For details about building from source, see [Building from Source](#4.1).

## System Overview

The blc plugin operates as a bridge between two major reverse engineering frameworks: IDA Pro and Ghidra. The architecture consists of four primary subsystems that work together to provide seamless decompilation functionality within IDA Pro's interface.

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Core"]
        IDAUI["IDA User Interface"]
        IDAAPI["IDA SDK API"]
    end
    
    subgraph "Plugin Core System"
        PLUGMOD["blc_plugmod_t"]
        DECOMPILED["Decompiled Objects"]
        EVENTHANDLER["blc_hook"]
    end
    
    subgraph "Decompilation Engine"
        GHIDRAINIT["ghidra_init"]
        DODECOMP["do_decompile"]
        IDAARCH["ida_arch"]
    end
    
    subgraph "AST & Code Generation"
        XMLPARSE["XML Parsing"]
        ASTGEN["AST Generation"]
        CODEGEN["Code Generation"]
        FUNCTION["Function AST"]
    end
    
    subgraph "Ghidra Libraries"
        LIBDECOMP["libdecomp"]
        SLEIGH["SLEIGH Engine"]
        ACTIONLIB["Action System"]
    end
    
    IDA --> IDAAPI
    IDAAPI --> PLUGMOD
    PLUGMOD --> DECOMPILED
    PLUGMOD --> EVENTHANDLER
    
    PLUGMOD --> GHIDRAINIT
    GHIDRAINIT --> DODECOMP
    DODECOMP --> IDAARCH
    IDAARCH --> LIBDECOMP
    
    DODECOMP --> XMLPARSE
    XMLPARSE --> ASTGEN
    ASTGEN --> FUNCTION
    FUNCTION --> CODEGEN
    CODEGEN --> IDAUI
    
    LIBDECOMP --> SLEIGH
    LIBDECOMP --> ACTIONLIB
```

Sources: [plugin.cc:77-88](), [run.cc:189-244](), [ast.cc:892-916]()

## Plugin System Integration

The plugin system handles the integration with IDA Pro's plugin architecture and manages the lifecycle of decompiled functions.

```mermaid
graph TB
    subgraph "IDA Pro Plugin Framework"
        PLUGINIT["Plugin Initialization"]
        MENU["Edit/Plugins/Ghidra Decompiler"]
        WIDGET["TWidget Custom Viewer"]
    end
    
    subgraph "Core Plugin Classes"
        PLUGMOD["blc_plugmod_t"]
        DECOMPILED["Decompiled"]
        LOCALVAR["LocalVar"]
    end
    
    subgraph "State Management"
        FUNCTIONMAP["function_map<TWidget*, Decompiled*>"]
        HISTORIES["histories<TWidget*, qvector<ea_t>>"]
        VIEWS["views<TWidget*, string>"]
        TITLES["titles<string>"]
    end
    
    subgraph "Event Handling"
        BLCHOOK["blc_hook"]
        RENAMED["idb_event::renamed"]
        STRUCTRENAME["idb_event::struc_member_renamed"]
    end
    
    PLUGINIT --> PLUGMOD
    MENU --> PLUGMOD
    PLUGMOD --> DECOMPILED
    DECOMPILED --> LOCALVAR
    
    PLUGMOD --> FUNCTIONMAP
    PLUGMOD --> HISTORIES
    PLUGMOD --> VIEWS
    PLUGMOD --> TITLES
    
    PLUGMOD --> BLCHOOK
    BLCHOOK --> RENAMED
    BLCHOOK --> STRUCTRENAME
    
    WIDGET --> FUNCTIONMAP
```

The `blc_plugmod_t` class serves as the main plugin module, implementing IDA Pro's `plugmod_t` interface. Each decompiled function is represented by a `Decompiled` object that contains the AST, IDA function pointer, display text, and local variable mappings.

Sources: [plugin.cc:77-88](), [plugin.cc:101-125](), [plugin.cc:698-744]()

## Decompilation Pipeline

The decompilation pipeline orchestrates the transformation from machine code to high-level C code through several distinct phases.

```mermaid
flowchart TD
    START["User Request: decompile_at(ea_t)"]
    
    subgraph "Initialization Phase"
        GHIDRAINIT["ghidra_init()"]
        ARCHSETUP["Architecture Setup"]
        SLEIGHID["SLEIGH ID Resolution"]
    end
    
    subgraph "Decompilation Phase"
        DODECOMP["do_decompile(start_ea, end_ea)"]
        FINDFUNCTION["global->findFunction(addr)"]
        CLEARANALYSIS["arch->clearAnalysis(fd)"]
        PERFORM["arch->allacts.getCurrent()->perform(*fd)"]
    end
    
    subgraph "Code Generation Phase"
        PRINTMARKUP["arch->print->docFunction(fd)"]
        PACKEDXML["Packed XML Generation"]
        XMLPARSE["build_from_packed(packed)"]
        ASTBUILD["func_from_tree(root, start_ea)"]
    end
    
    subgraph "Display Phase"
        GENERATECODE["generate_code(dec)"]
        REFRESHVIEW["refresh_view(w, dec)"]
        CUSTOMVIEWER["Custom Viewer Display"]
    end
    
    START --> GHIDRAINIT
    GHIDRAINIT --> ARCHSETUP
    ARCHSETUP --> SLEIGHID
    SLEIGHID --> DODECOMP
    
    DODECOMP --> FINDFUNCTION
    FINDFUNCTION --> CLEARANALYSIS
    CLEARANALYSIS --> PERFORM
    
    PERFORM --> PRINTMARKUP
    PRINTMARKUP --> PACKEDXML
    PACKEDXML --> XMLPARSE
    XMLPARSE --> ASTBUILD
    
    ASTBUILD --> GENERATECODE
    GENERATECODE --> REFRESHVIEW
    REFRESHVIEW --> CUSTOMVIEWER
```

The pipeline begins with `ghidra_init()` which sets up the Ghidra decompilation environment, then `do_decompile()` performs the actual decompilation using Ghidra's action system, and finally the results are converted to an AST for display.

Sources: [run.cc:189-244](), [run.cc:284-387](), [plugin.cc:249-282]()

## AST Processing and Code Generation

The AST system transforms Ghidra's internal representation into a structured C-like syntax tree that can be manipulated and displayed.

```mermaid
graph TB
    subgraph "XML Input Processing"
        PACKEDXML["Packed XML from Ghidra"]
        XMLELEMENT["XmlElement Tree"]
        XMLATTRIBUTE["XmlAttribute"]
    end
    
    subgraph "AST Node Hierarchy"
        ASTITEM["AstItem (base)"]
        EXPRESSION["Expression"]
        STATEMENT["Statement"]
        FUNCTION["Function"]
        
        NAMEEXPR["NameExpr"]
        CALLEXPR["CallExpr"]
        BINARYEXPR["BinaryExpr"]
        
        VARDECL["VarDecl"]
        IFSTMT["If"]
        WHILESTMT["While"]
        RETURNSTMT["Return"]
        
        FUNCPROTO["Funcproto"]
        BLOCK["Block"]
    end
    
    subgraph "Code Generation"
        PRINT["print() methods"]
        COLOREDOUTPUT["Colored Text Output"]
        STRVEC["strvec_t"]
    end
    
    subgraph "Variable Management"
        RENAME["rename() methods"]
        LOCALVARMAP["LocalVar mapping"]
        SYMBOLUPDATE["Symbol Updates"]
    end
    
    PACKEDXML --> XMLELEMENT
    XMLELEMENT --> XMLATTRIBUTE
    
    XMLELEMENT --> ASTITEM
    ASTITEM --> EXPRESSION
    ASTITEM --> STATEMENT
    ASTITEM --> FUNCTION
    
    EXPRESSION --> NAMEEXPR
    EXPRESSION --> CALLEXPR
    EXPRESSION --> BINARYEXPR
    
    STATEMENT --> VARDECL
    STATEMENT --> IFSTMT
    STATEMENT --> WHILESTMT
    STATEMENT --> RETURNSTMT
    
    FUNCTION --> FUNCPROTO
    FUNCTION --> BLOCK
    
    ASTITEM --> PRINT
    PRINT --> COLOREDOUTPUT
    COLOREDOUTPUT --> STRVEC
    
    ASTITEM --> RENAME
    RENAME --> LOCALVARMAP
    LOCALVARMAP --> SYMBOLUPDATE
```

The AST system uses a visitor-like pattern where each node type implements `print()` and `rename()` methods. The `AstItem` base class manages line positioning and colored output generation.

Sources: [ast.cc:264-338](), [ast.cc:892-916](), [ast.cc:1007-1025]()

## Data Structures and State Management

The plugin maintains several key data structures to manage the relationship between IDA Pro's analysis and the decompiled representations.

| Structure | Type | Purpose |
|-----------|------|---------|
| `function_map` | `map<TWidget*, Decompiled*>` | Maps UI widgets to decompiled functions |
| `histories` | `map<TWidget*, qvector<ea_t>>` | Navigation history per widget |
| `views` | `map<TWidget*, string>` | Widget title mappings |
| `arch_map` | `map<int, arch_setup_t>` | Architecture-specific setup functions |
| `proc_map` | `map<int, string>` | IDA processor to Ghidra processor name mapping |

The `Decompiled` structure serves as the central data container:

```mermaid
graph LR
    subgraph "Decompiled Object"
        AST["Function* ast"]
        IDAFUNC["func_t* ida_func"]
        DISPLAYTEXT["strvec_t* sv"]
        LOCALS["map<string, LocalVar*> locals"]
    end
    
    subgraph "LocalVar Object"
        GHIDRANAME["string ghidra_name"]
        CURRENTNAME["string current_name"]
        OFFSET["ea_t offset"]
    end
    
    AST --> IDAFUNC
    DISPLAYTEXT --> AST
    LOCALS --> GHIDRANAME
    LOCALS --> CURRENTNAME
    LOCALS --> OFFSET
```

Sources: [plugin.cc:101-125](), [plugin.cc:131-136](), [plugin.cc:634-639]()

## Integration Points

The plugin integrates with both IDA Pro and Ghidra through well-defined interfaces:

### IDA Pro Integration
- **Plugin Interface**: `blc_plugmod_t` implements `plugmod_t`
- **Event Handling**: `blc_hook` receives IDA database events
- **UI Integration**: Custom viewers for decompiled code display
- **Symbol Management**: Bidirectional symbol name synchronization

### Ghidra Integration  
- **Library Interface**: `libdecomp.hh` provides decompilation APIs
- **Architecture Abstraction**: `ida_arch` adapts IDA's architecture model
- **SLEIGH Integration**: Processor specification loading and management
- **Action System**: Ghidra's transformation pipeline execution

Sources: [plugin.cc:698-744](), [run.cc:189-244](), [plugin.hh:40-43]()

---

