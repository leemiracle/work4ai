<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 4 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/idasymbol.hh](yagi/include/idasymbol.hh)
- [yagi/src/idasymbol.cc](yagi/src/idasymbol.cc)
- [yagi/src/plugin.cc](yagi/src/plugin.cc)

</details>



This document covers how Yagi integrates with IDA Pro's APIs, database, and user interface to provide seamless decompilation functionality. It details the plugin architecture, custom viewer implementation, symbol extraction mechanisms, and interactive features that bridge IDA Pro's reverse engineering environment with Ghidra's decompilation engine.

For information about the core decompilation process itself, see [Core Decompilation Engine](#3). For details about the action system that enhances decompilation, see [Action System](#6).

## Plugin Architecture and Entry Points

Yagi implements a standard IDA Pro plugin through the `Plugin` class, which serves as the main interface between IDA Pro and the Ghidra decompiler. The plugin follows IDA's plugin architecture with initialization and execution entry points.

```mermaid
graph TB
    subgraph "IDA Pro Plugin System"
        IDAENTRY["IDA Plugin Entry"]
        PLUGINLIST["get_plugins()"]
        RUNPLUGIN["run_plugin()"]
    end
    
    subgraph "Yagi Plugin Implementation"
        PLUGIN["Plugin class"]
        PLUGINRUN["Plugin::run()"]
        DECOMPILER["std::unique_ptr<Decompiler>"]
        VIEWER["view() method"]
    end
    
    subgraph "IDA APIs Used"
        SCREENEA["get_screen_ea()"]
        CUSTOMVIEWER["create_custom_viewer()"]
        CODEVIEWER["create_code_viewer()"]
        DISPLAYWIDGET["display_widget()"]
    end
    
    IDAENTRY --> PLUGINLIST
    PLUGINLIST --> RUNPLUGIN
    RUNPLUGIN --> PLUGIN
    PLUGIN --> PLUGINRUN
    PLUGINRUN --> DECOMPILER
    PLUGINRUN --> VIEWER
    VIEWER --> CUSTOMVIEWER
    VIEWER --> CODEVIEWER
    VIEWER --> DISPLAYWIDGET
    PLUGINRUN --> SCREENEA
```

The `Plugin` class constructor accepts a `std::unique_ptr<Decompiler>` and stores it as a member variable. The main execution occurs in `Plugin::run()`, which retrieves the current screen address using `get_screen_ea()` and initiates decompilation.

Sources: [yagi/src/plugin.cc:326-342]()

## User Interface Integration

Yagi creates custom viewers within IDA Pro to display decompiled C code with full interactivity. The integration uses IDA's custom viewer API to provide syntax highlighting, keyboard shortcuts, and mouse interaction.

```mermaid
graph TB
    subgraph "Custom Viewer Creation"
        STRVEC["strvec_t* sv"]
        SIMPLELINE["simpleline_t objects"]
        PLACE1["simpleline_place_t s1"]
        PLACE2["simpleline_place_t s2"]
    end
    
    subgraph "Viewer Setup"
        CREATEVIEWER["create_custom_viewer()"]
        CODECREATE["create_code_viewer()"]
        SETSOURCE["set_code_viewer_is_source()"]
        DISPLAYWIDGET["display_widget()"]
    end
    
    subgraph "Event Handlers"
        VIEWHANDLERS["_ViewHandlers"]
        KEYBOARDCB["_KeyboardCallback"]
        DOUBLECLICKCB["_DoubleClickCallback"]
        CLOSECB["_Close"]
    end
    
    subgraph "User Data"
        DECOMPRESULT["Decompiler::Result*"]
        SYMBOLADDR["symbolAddress map"]
    end
    
    STRVEC --> CREATEVIEWER
    SIMPLELINE --> STRVEC
    PLACE1 --> CREATEVIEWER
    PLACE2 --> CREATEVIEWER
    CREATEVIEWER --> CODECREATE
    CODECREATE --> SETSOURCE
    SETSOURCE --> DISPLAYWIDGET
    
    VIEWHANDLERS --> CREATEVIEWER
    KEYBOARDCB --> VIEWHANDLERS
    DOUBLECLICKCB --> VIEWHANDLERS
    CLOSECB --> VIEWHANDLERS
    
    DECOMPRESULT --> CREATEVIEWER
    SYMBOLADDR --> DECOMPRESULT
```

The viewer creation process involves parsing the decompiled C code into individual lines, creating `simpleline_t` objects, and configuring custom event handlers. The `_ViewHandlers` structure defines callback functions for keyboard input, double-click events, and cleanup.

Sources: [yagi/src/plugin.cc:345-367](), [yagi/src/plugin.cc:313-323]()

## Symbol and Data Extraction from IDA

The `IdaSymbolInfoFactory` and `IdaSymbolInfo` classes provide the interface for extracting symbol information from IDA Pro's database. This system converts IDA's internal symbol representation into Yagi's unified symbol model.

```mermaid
graph TB
    subgraph "IDA Symbol APIs"
        GETNAME["get_name()"]
        GETFUNC["get_func()"]
        GETSHORTNAME["get_short_name()"]
        GETSEG["getseg()"]
        ENUMIMPORT["enum_import_names()"]
    end
    
    subgraph "Yagi Symbol Classes"
        IDASYMBOL["IdaSymbolInfo"]
        IDAFUNCSYMBOL["IdaFunctionSymbolInfo"]
        IDASYMBOLFACTORY["IdaSymbolInfoFactory"]
    end
    
    subgraph "Symbol Properties"
        ISFUNCTION["isFunction()"]
        ISIMPORT["isImport()"]
        ISLABEL["isLabel()"]
        ISREADONLY["isReadOnly()"]
        GETFUNCSIZE["getFunctionSize()"]
    end
    
    subgraph "Stack Frame Integration"
        GETFRAME["get_frame()"]
        FRAMEMEMBERS["frame->members"]
        FINDSTACKVAR["findStackVar()"]
    end
    
    GETNAME --> IDASYMBOLFACTORY
    GETFUNC --> IDASYMBOLFACTORY
    GETSHORTNAME --> IDASYMBOLFACTORY
    IDASYMBOLFACTORY --> IDASYMBOL
    IDASYMBOLFACTORY --> IDAFUNCSYMBOL
    
    IDASYMBOL --> ISFUNCTION
    IDASYMBOL --> ISIMPORT
    IDASYMBOL --> ISLABEL
    IDASYMBOL --> ISREADONLY
    IDASYMBOL --> GETFUNCSIZE
    
    GETSEG --> ISREADONLY
    ENUMIMPORT --> ISIMPORT
    
    GETFRAME --> FINDSTACKVAR
    FRAMEMEMBERS --> FINDSTACKVAR
    IDAFUNCSYMBOL --> FINDSTACKVAR
```

The symbol extraction process involves querying IDA's APIs for names, function boundaries, import tables, and segment information. The `IdaSymbolInfo` class provides methods to determine symbol characteristics such as whether it's a function, import, label, or read-only data.

Sources: [yagi/src/idasymbol.cc:15-40](), [yagi/src/idasymbol.cc:48-128](), [yagi/include/idasymbol.hh:11-72]()

## Interactive Features and Callbacks

Yagi provides rich keyboard shortcuts and mouse interactions within the decompiled code viewer. These features allow users to navigate, rename symbols, change types, and perform cross-references directly from the decompiled output.

### Keyboard Shortcuts

| Key | Function | Target | Action |
|-----|----------|--------|---------|
| `X` | Cross-references | RAM symbols | Opens `open_xrefs_window()` |
| `N` | Rename | RAM/Local symbols | Prompts for new name via `ask_str()` |
| `Y` | Retype | RAM/Local symbols | Prompts for type declaration |
| `C` | Clear type | Local symbols | Removes custom type information |

```mermaid
graph TB
    subgraph "Keyword Detection"
        COMPUTEKEYWORD["_ComputeKeyword()"]
        GETCURSORPOS["get_custom_viewer_place()"]
        GETCURLINE["get_custom_viewer_curline()"]
        COLORPARSING["COLOR_ON/COLOR_OFF parsing"]
    end
    
    subgraph "Symbol Resolution"
        SYMBOLADDR["code->symbolAddress map"]
        MEMORYLOC["MemoryLocation struct"]
        SPACENAME["spaceName field"]
        OFFSET["offset field"]
    end
    
    subgraph "IDA API Calls"
        OPENXREFS["open_xrefs_window()"]
        ASKSTR["ask_str()"]
        SETNAME["set_name()"]
        PARSEDECL["parse_decl()"]
        SETTINFO["set_tinfo()"]
        OPENFRAME["open_frame_window()"]
    end
    
    subgraph "Data Persistence"
        SAVENAME["saveName()"]
        SAVETYPE["saveType()"]
        CLEARTYPE["clearType()"]
        RUNYAGI["_RunYagi()"]
    end
    
    COMPUTEKEYWORD --> GETCURSORPOS
    COMPUTEKEYWORD --> GETCURLINE
    COMPUTEKEYWORD --> COLORPARSING
    
    COMPUTEKEYWORD --> SYMBOLADDR
    SYMBOLADDR --> MEMORYLOC
    MEMORYLOC --> SPACENAME
    MEMORYLOC --> OFFSET
    
    SPACENAME --> OPENXREFS
    SPACENAME --> ASKSTR
    ASKSTR --> SETNAME
    ASKSTR --> PARSEDECL
    PARSEDECL --> SETTINFO
    SPACENAME --> OPENFRAME
    
    SETNAME --> SAVENAME
    SETTINFO --> SAVETYPE
    SAVENAME --> RUNYAGI
    SAVETYPE --> RUNYAGI
    CLEARTYPE --> RUNYAGI
```

The keyboard callback system parses the current cursor position to extract the symbol under the cursor, accounting for IDA's color coding markup. Based on the symbol's memory space (`ram`, `stack`, `const`), different actions are performed.

Sources: [yagi/src/plugin.cc:148-264](), [yagi/src/plugin.cc:94-145]()

### Double-Click Navigation

Double-clicking on symbols provides context-sensitive navigation:

- **RAM symbols**: Jump to address using `jumpto()`
- **Stack variables**: Open stack frame window with `open_frame_window()`
- **Const variables**: Navigate to frame offset

The double-click handler performs address size conversions for 32-bit addresses in 64-bit environments, handling sign extension for negative stack offsets.

Sources: [yagi/src/plugin.cc:274-310]()

## Data Persistence

Yagi uses IDA Pro's `netnode` system to persist custom symbol names and type information across analysis sessions. This allows users to maintain their custom annotations and type assignments.

```mermaid
graph TB
    subgraph "Netnode Key Format"
        FUNCADDR["Function address"]
        NODETYPE["Node type (yagireg/yagitype)"]
        SPACENAME["Memory space name"]
        PCADDR["PC address"]
        KEYFORMAT["$<func>.yagi<type>.<space>.<pc>"]
    end
    
    subgraph "Storage Operations"
        SAVENAME["saveName()"]
        SAVETYPE["saveType()"]
        FINDNAME["findName()"]
        FINDTYPE["findType()"]
        CLEARTYPE["clearType()"]
    end
    
    subgraph "Data Format"
        NAMEVALUE["name|offset"]
        TYPEVALUE["typename|offset"]
        NETNODE["netnode object"]
        VALSTR["valstr() retrieval"]
    end
    
    FUNCADDR --> KEYFORMAT
    NODETYPE --> KEYFORMAT
    SPACENAME --> KEYFORMAT
    PCADDR --> KEYFORMAT
    
    KEYFORMAT --> NETNODE
    NETNODE --> SAVENAME
    NETNODE --> SAVETYPE
    NETNODE --> FINDNAME
    NETNODE --> FINDTYPE
    NETNODE --> CLEARTYPE
    
    NAMEVALUE --> SAVENAME
    TYPEVALUE --> SAVETYPE
    VALSTR --> FINDNAME
    VALSTR --> FINDTYPE
```

The netnode keys follow a structured format that includes the function address, node type (`yagireg` for names, `yagitype` for types), memory space name, and program counter address. Values are stored as pipe-separated strings containing the name/type and offset information.

Sources: [yagi/src/idasymbol.cc:187-298](), [yagi/include/idasymbol.hh:110-159]()

## Integration with IDA Database

The integration extends beyond basic symbol extraction to include comprehensive database queries for imports, segments, cross-references, and frame analysis.

### Import Detection

```mermaid
graph TB
    subgraph "Import Analysis"
        GETIMPORTQTY["get_import_module_qty()"]
        ENUMIMPORTNAMES["enum_import_names()"]
        IMPORTPREFIX["IMPORT_PREFIX checking"]
        IMPORTCALLBACK["Import enumeration callback"]
    end
    
    subgraph "Symbol Classification"
        ISIMPORT["isImport() method"]
        SYMBOLNAME["Symbol name analysis"]
        NAMESTRIPPING["Prefix stripping"]
        MODULECHECK["Module enumeration"]
    end
    
    GETIMPORTQTY --> ENUMIMPORTNAMES
    ENUMIMPORTNAMES --> IMPORTCALLBACK
    IMPORTCALLBACK --> ISIMPORT
    SYMBOLNAME --> IMPORTPREFIX
    IMPORTPREFIX --> NAMESTRIPPING
    NAMESTRIPPING --> MODULECHECK
    MODULECHECK --> ISIMPORT
```

### Cross-Reference Integration

The system integrates with IDA's cross-reference engine to provide navigation capabilities directly from decompiled code. This includes both code and data references.

Sources: [yagi/src/idasymbol.cc:55-81](), [yagi/src/idasymbol.cc:84-98](), [yagi/src/plugin.cc:174-180]()

---

