<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 3 Core Plugin Architecture · fetched 2026-11-16 -->

# Core Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.py](findcrypt3.py)

</details>



This document provides a comprehensive technical overview of the findcrypt-yara plugin's internal architecture, focusing on its core classes, component relationships, and integration patterns with IDA Pro. It covers the plugin's structural design, lifecycle management, and the interaction between different architectural layers.

For information about the specific search algorithms and YARA integration details, see [Search Engine Implementation](#3.2). For user interface implementation specifics, see [User Interface Components](#3.4).

## Plugin Structure Overview

The findcrypt-yara plugin implements a modular architecture built around IDA Pro's plugin framework. The core design separates concerns between plugin lifecycle management, user interface handling, search engine functionality, and data management.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "IDA Pro Framework"
        idaapi["idaapi"]
        idautils["idautils"] 
        ida_bytes["ida_bytes"]
        idc["idc"]
    end
    
    subgraph "Plugin Core"
        Findcrypt_Plugin_t["Findcrypt_Plugin_t<br/>(idaapi.plugin_t)"]
        init_method["init()"]
        search_method["search()"]
        run_method["run()"]
    end
    
    subgraph "UI Layer"
        Kp_Menu_Context["Kp_Menu_Context<br/>(idaapi.action_handler_t)"]
        Searcher["Searcher<br/>(Kp_Menu_Context)"]
        YaraSearchResultChooser["YaraSearchResultChooser<br/>(idaapi.Choose)"]
    end
    
    subgraph "Search Engine"
        yarasearch_method["yarasearch()"]
        get_memory_method["_get_memory()"]
        toVirtualAddress_method["toVirtualAddress()"]
        yara_engine["yara"]
    end
    
    subgraph "Data Management"
        get_rules_files_method["get_rules_files()"]
        get_user_directory_method["get_user_directory()"]
        YARARULES_CFGFILE["YARARULES_CFGFILE"]
    end
    
    idaapi --> Findcrypt_Plugin_t
    idaapi --> Kp_Menu_Context
    idaapi --> YaraSearchResultChooser
    
    Findcrypt_Plugin_t --> init_method
    Findcrypt_Plugin_t --> search_method
    Findcrypt_Plugin_t --> run_method
    
    init_method --> Searcher
    search_method --> yarasearch_method
    search_method --> get_memory_method
    search_method --> YaraSearchResultChooser
    
    Searcher --> search_method
    yarasearch_method --> toVirtualAddress_method
    yarasearch_method --> yara_engine
    
    search_method --> get_rules_files_method
    init_method --> get_user_directory_method
    get_rules_files_method --> YARARULES_CFGFILE
```

Sources: [findcrypt3.py:113-232]()

## Class Hierarchy and Responsibilities

The plugin's object-oriented design centers around three main class hierarchies that inherit from IDA Pro's framework classes.

### Core Classes Diagram

```mermaid
classDiagram
    class idaapi_plugin_t {
        <<interface>>
        +init()
        +term()
        +run()
    }
    
    class idaapi_action_handler_t {
        <<interface>>
        +activate()
        +update()
    }
    
    class idaapi_Choose {
        <<interface>>
        +OnSelectLine()
        +OnGetLine()
        +OnGetSize()
        +Show()
    }
    
    class Findcrypt_Plugin_t {
        +comment: str
        +help: str
        +wanted_name: str
        +wanted_hotkey: str
        +flags: int
        +user_directory: str
        +init()
        +term()
        +run()
        +search()
        +yarasearch()
        +_get_memory()
        +toVirtualAddress()
        +get_user_directory()
        +get_rules_files()
    }
    
    class Kp_Menu_Context {
        +plugin: Findcrypt_Plugin_t
        +label: str
        +get_name()
        +get_label()
        +register()
        +unregister()
        +activate()
        +update()
    }
    
    class Searcher {
        +activate()
    }
    
    class YaraSearchResultChooser {
        +items: list
        +selcount: int
        +n: int
        +OnClose()
        +OnSelectLine()
        +OnGetLine()
        +OnGetSize()
        +show()
    }
    
    idaapi_plugin_t <|-- Findcrypt_Plugin_t
    idaapi_action_handler_t <|-- Kp_Menu_Context
    Kp_Menu_Context <|-- Searcher
    idaapi_Choose <|-- YaraSearchResultChooser
    
    Findcrypt_Plugin_t --> Searcher : creates
    Findcrypt_Plugin_t --> YaraSearchResultChooser : creates
    Searcher --> Findcrypt_Plugin_t : calls search()
```

Sources: [findcrypt3.py:17-64](), [findcrypt3.py:70-108](), [findcrypt3.py:113-118]()

### Component Responsibility Matrix

| Component | Primary Responsibility | Key Methods | IDA Pro Integration |
|-----------|----------------------|-------------|-------------------|
| `Findcrypt_Plugin_t` | Plugin lifecycle and coordination | `init()`, `search()`, `run()` | `idaapi.plugin_t` interface |
| `Kp_Menu_Context` | Base menu action handler | `register()`, `activate()`, `update()` | `idaapi.action_handler_t` interface |
| `Searcher` | Search action implementation | `activate()` | Menu system integration |
| `YaraSearchResultChooser` | Results display and navigation | `OnSelectLine()`, `OnGetLine()` | `idaapi.Choose` dialog framework |

Sources: [findcrypt3.py:17-64](), [findcrypt3.py:113-151]()

## Plugin Initialization Architecture

The plugin follows IDA Pro's standard initialization pattern with additional complexity for menu registration and user directory setup.

### Initialization Flow Diagram

```mermaid
flowchart TD
    PLUGIN_ENTRY["PLUGIN_ENTRY()"] --> create_instance["new Findcrypt_Plugin_t()"]
    create_instance --> ida_calls_init["IDA calls init()"]
    
    ida_calls_init --> check_initialized{"p_initialized?"}
    check_initialized -->|false| register_searcher["Searcher.register()"]
    check_initialized -->|true| skip_init["Skip initialization"]
    
    register_searcher --> set_initialized["p_initialized = True"]
    set_initialized --> get_user_dir["get_user_directory()"]
    get_user_dir --> register_action["idaapi.register_action()"]
    register_action --> attach_menu["idaapi.attach_action_to_menu()"]
    attach_menu --> print_banner["Print initialization banner"]
    
    skip_init --> return_keep["return PLUGIN_KEEP"]
    print_banner --> return_keep
    
    subgraph "Menu Registration Details"
        register_action --> action_desc["action_desc_t(<br/>'Findcrypt',<br/>'Find crypto constants',<br/>Searcher())"]
        attach_menu --> menu_attach["attach to 'Search' menu"]
    end
    
    subgraph "User Directory Setup"
        get_user_dir --> ida_diskio["ida_diskio.get_user_idadir()"]
        ida_diskio --> create_path["plugins/findcrypt-yara/"]
        create_path --> makedirs["os.makedirs() if needed"]
    end
```

Sources: [findcrypt3.py:120-147](), [findcrypt3.py:161-167](), [findcrypt3.py:231-232]()

## Search Engine Integration

The plugin integrates YARA pattern matching with IDA Pro's memory model through a sophisticated address translation and memory extraction system.

### Search Process Architecture

```mermaid
flowchart LR
    subgraph "Memory Extraction"
        get_memory["_get_memory()"]
        ida_segments["idautils.Segments()"]
        ida_bytes_get["ida_bytes.get_bytes()"]
        build_offsets["Build offset mapping"]
    end
    
    subgraph "Rule Compilation"
        get_rules_files["get_rules_files()"]
        global_rules["findcrypt3.rules"]
        user_rules["*.rules files"]
        yara_compile["yara.compile()"]
    end
    
    subgraph "Pattern Matching"
        yara_match["rules.match(data=memory)"]
        process_matches["Process match.strings"]
        convert_addresses["toVirtualAddress()"]
        set_names["idaapi.set_name()"]
    end
    
    subgraph "Results Display"
        create_chooser["YaraSearchResultChooser()"]
        format_results["Format result columns"]
        show_dialog["chooser.show()"]
    end
    
    get_memory --> ida_segments
    ida_segments --> ida_bytes_get
    ida_bytes_get --> build_offsets
    
    get_rules_files --> global_rules
    get_rules_files --> user_rules
    global_rules --> yara_compile
    user_rules --> yara_compile
    
    build_offsets --> yara_match
    yara_compile --> yara_match
    yara_match --> process_matches
    process_matches --> convert_addresses
    convert_addresses --> set_names
    
    set_names --> create_chooser
    create_chooser --> format_results
    format_results --> show_dialog
```

Sources: [findcrypt3.py:178-184](), [findcrypt3.py:185-212](), [findcrypt3.py:214-224]()

## Address Translation Mechanism

The plugin implements a critical address translation system to bridge YARA's linear memory model with IDA Pro's segmented virtual address space.

### Address Translation Process

```mermaid
graph TB
    subgraph "IDA Pro Memory Model"
        segments["Segments<br/>[start_va, end_va]"]
        virtual_addresses["Virtual Addresses<br/>(IDA addressing)"]
    end
    
    subgraph "Linear Memory Buffer"
        memory_buffer["Concatenated Memory<br/>(YARA input)"]
        linear_offsets["Linear Offsets<br/>(YARA results)"]
    end
    
    subgraph "Mapping Data Structure"
        offsets_list["offsets = [<br/>(start_va, buffer_start, buffer_end)<br/>...]"]
    end
    
    subgraph "Translation Algorithm"
        toVirtualAddress["toVirtualAddress(offset, segments)"]
        find_segment{"Find segment where<br/>seg[1] <= offset < seg[2]"}
        calculate_va["va = seg[0] + (offset - seg[1])"]
    end
    
    segments --> memory_buffer
    memory_buffer --> offsets_list
    linear_offsets --> toVirtualAddress
    offsets_list --> toVirtualAddress
    toVirtualAddress --> find_segment
    find_segment --> calculate_va
    calculate_va --> virtual_addresses
```

Sources: [findcrypt3.py:153-158](), [findcrypt3.py:214-224]()

The `toVirtualAddress()` method at [findcrypt3.py:153-158]() implements the core address translation logic. The `_get_memory()` method at [findcrypt3.py:214-224]() builds both the linear memory buffer for YARA and the offset mapping structure required for translation.

## Data Flow Architecture

The plugin processes data through several transformation stages, from IDA Pro's internal structures to user-visible results.

### Complete Data Flow

```mermaid
flowchart TD
    subgraph "Input Sources"
        ida_db[("IDA Database<br/>(Segments + Memory)")]
        rules_files[("Rule Files<br/>(Global + User)")]
        user_action[("User Action<br/>(Ctrl+Alt+F)")]
    end
    
    subgraph "Data Extraction"
        extract_segments["Extract Segments<br/>idautils.Segments()"]
        extract_memory["Extract Memory<br/>ida_bytes.get_bytes()"]
        load_rules["Load Rules<br/>glob.glob(*.rules)"]
    end
    
    subgraph "Data Transformation"
        build_linear["Build Linear Buffer<br/>bytearray concatenation"]
        build_mapping["Build Address Mapping<br/>[(va, start, end), ...]"]
        compile_rules["Compile Rules<br/>yara.compile()"]
    end
    
    subgraph "Pattern Matching"
        yara_scan["YARA Scan<br/>rules.match(data)"]
        extract_matches["Extract Matches<br/>match.strings.instances"]
    end
    
    subgraph "Result Processing"
        translate_addresses["Translate Addresses<br/>toVirtualAddress()"]
        format_data["Format Display Data<br/>[addr, namespace, name, ...]"]
        set_symbols["Set IDA Symbols<br/>idaapi.set_name()"]
    end
    
    subgraph "Output"
        results_dialog[("Results Dialog<br/>YaraSearchResultChooser")]
        ida_navigation[("IDA Navigation<br/>idc.jumpto()")]
    end
    
    user_action --> extract_segments
    ida_db --> extract_segments
    ida_db --> extract_memory
    rules_files --> load_rules
    
    extract_segments --> build_linear
    extract_memory --> build_linear
    extract_segments --> build_mapping
    load_rules --> compile_rules
    
    build_linear --> yara_scan
    compile_rules --> yara_scan
    yara_scan --> extract_matches
    
    extract_matches --> translate_addresses
    build_mapping --> translate_addresses
    translate_addresses --> format_data
    translate_addresses --> set_symbols
    
    format_data --> results_dialog
    results_dialog --> ida_navigation
    set_symbols --> ida_db
```

Sources: [findcrypt3.py:178-212](), [findcrypt3.py:214-224](), [findcrypt3.py:70-108]()

## Configuration and Extensibility

The plugin implements a flexible configuration system that supports both global and user-specific rule files.

### Configuration Architecture

| Configuration Element | Location | Purpose | Implementation |
|----------------------|----------|---------|----------------|
| Global Rules | `YARARULES_CFGFILE` | Core cryptographic patterns | [findcrypt3.py:14]() |
| User Rules Directory | `get_user_directory()` | Custom user patterns | [findcrypt3.py:161-167]() |
| Plugin Metadata | Class attributes | IDA Pro plugin interface | [findcrypt3.py:114-118]() |
| Menu Integration | `init()` method | User interface registration | [findcrypt3.py:132-139]() |

The `get_rules_files()` method at [findcrypt3.py:170-175]() dynamically discovers and loads rule files from both global and user-specific locations, enabling extensibility without modifying core plugin code.

Sources: [findcrypt3.py:14](), [findcrypt3.py:161-175]()

---

