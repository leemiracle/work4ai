# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)
- [findcrypt3.rules](findcrypt3.rules)

</details>



This document provides a comprehensive technical reference for the findcrypt-yara system, an IDA Pro plugin designed to automatically detect cryptographic constants, algorithm implementations, and related patterns in binary executables using YARA pattern matching.

The plugin serves reverse engineers and malware analysts by identifying cryptographic primitives that might otherwise require manual analysis. For installation and setup procedures, see [Installation and Setup](#2). For detailed usage instructions, see [User Guide](#5).

## Purpose and Functionality

The findcrypt-yara plugin bridges IDA Pro's binary analysis capabilities with YARA's pattern matching engine to automatically identify cryptographic implementations in executable files. The system scans loaded binaries for known cryptographic constants, algorithm signatures, library function patterns, and API usage across multiple cryptographic libraries and frameworks.

**Core Detection Categories:**
- Mathematical primitives (big numbers, prime constants, CRC tables)
- Hash algorithm constants (MD5, SHA-1, SHA-256, SHA-512, RIPEMD-160, Whirlpool)
- Symmetric cipher implementations (AES/Rijndael, DES, Blowfish, TEA, Salsa20)
- Asymmetric cryptography patterns (RSA, DSA, ECC operations)
- Cryptographic library signatures (OpenSSL, Crypto++, Miracl, FGint, BigDig)
- Platform-specific crypto APIs (Windows CryptoAPI, Delphi DCP libraries)

Sources: [findcrypt3.rules:1-1574](), [README.md:1-16]()

## System Architecture

The plugin operates as a bridge between three primary domains: IDA Pro's disassembly environment, YARA's pattern matching capabilities, and the target binary's memory space.

### Core Component Interaction

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        A["idaapi"] --> B["Findcrypt_Plugin_t"]
        C["ida_bytes"] --> B
        D["idautils"] --> B
    end
    
    subgraph "Plugin Core"
        B --> E["search()"]
        E --> F["_get_memory()"]
        E --> G["get_rules_files()"]
        F --> H["yarasearch()"]
        G --> H
        H --> I["YaraSearchResultChooser"]
    end
    
    subgraph "YARA Engine"
        J["yara.compile()"] --> K["rules.match()"]
        G --> J
        K --> H
    end
    
    subgraph "Detection Rules"
        L["findcrypt3.rules"] --> G
        M["user-defined *.rules"] --> G
    end
    
    subgraph "Output"
        I --> N["idaapi.set_name()"]
        I --> O["idc.jumpto()"]
    end
```

Sources: [findcrypt3.py:113-232](), [findcrypt3.py:3-11]()

### Memory Processing Pipeline

The plugin implements a sophisticated memory extraction and analysis pipeline that translates between IDA Pro's segmented virtual address space and YARA's linear memory model.

```mermaid
graph LR
    A["ida_bytes.get_bytes()"] --> B["_get_memory()"]
    B --> C["Linear Memory Buffer"]
    B --> D["Offset Mapping"]
    
    C --> E["yara.compile()"]
    F["Rules Files"] --> E
    E --> G["rules.match()"]
    
    G --> H["yarasearch()"]
    D --> H
    H --> I["toVirtualAddress()"]
    I --> J["Virtual Addresses"]
    
    H --> K["idaapi.set_name()"]
    J --> L["YaraSearchResultChooser"]
```

Sources: [findcrypt3.py:214-224](), [findcrypt3.py:153-158](), [findcrypt3.py:185-212]()

## Core Plugin Components

### Main Plugin Class

The `Findcrypt_Plugin_t` class serves as the primary controller, implementing IDA Pro's plugin interface and orchestrating all cryptographic detection functionality.

**Key Attributes:**
- `wanted_name`: "Findcrypt" 
- `wanted_hotkey`: "Ctrl-Alt-F"
- `flags`: `idaapi.PLUGIN_KEEP`
- `user_directory`: Platform-specific path for custom rules

**Primary Methods:**
- `init()`: Plugin initialization and menu registration
- `search()`: Main search orchestration method
- `yarasearch()`: YARA pattern matching execution
- `_get_memory()`: Binary memory extraction
- `toVirtualAddress()`: Offset-to-virtual-address translation
- `get_rules_files()`: Rules file discovery and loading

Sources: [findcrypt3.py:113-148](), [findcrypt3.py:178-183]()

### Memory Management

The memory management subsystem handles the extraction of binary data from IDA Pro's segment-based addressing and creates a linear memory representation suitable for YARA processing.

```mermaid
graph TB
    A["idautils.Segments()"] --> B["Segment Enumeration"]
    B --> C["idc.get_segm_attr()"]
    C --> D["Segment Boundaries"]
    
    D --> E["ida_bytes.get_bytes()"]
    E --> F["Raw Segment Data"]
    F --> G["bytearray() Concatenation"]
    
    G --> H["Linear Memory Buffer"]
    B --> I["Offset Mapping Array"]
    I --> J["(va_start, linear_start, linear_end)"]
    
    H --> K["YARA Input"]
    J --> L["Address Translation"]
```

Sources: [findcrypt3.py:214-224](), [findcrypt3.py:153-158]()

### Result Processing

The `YaraSearchResultChooser` class extends IDA Pro's `Choose` interface to present detection results in a navigable table format.

**Column Structure:**
- Address (hex): Virtual address of detected pattern
- Rules file: Source rule file name  
- Name: Generated symbol name with address suffix
- String: YARA string identifier
- Value: Representation of matched data
- Hex: Hexadecimal representation of matched bytes

**Navigation Features:**
- `OnSelectLine()`: Automatic navigation to selected address via `idc.jumpto()`
- `OnGetLine()`: Data formatting and display
- Address-to-symbol automatic naming via `idaapi.set_name()`

Sources: [findcrypt3.py:70-108](), [findcrypt3.py:94-96](), [findcrypt3.py:206-210]()

## Detection Rule System

The detection capabilities are powered by an extensive YARA ruleset contained in `findcrypt3.rules`, supplemented by user-defined rule files.

### Rule Categories and Coverage

**Mathematical Primitives:**
- `Big_Numbers0` through `Big_Numbers5`: Hexadecimal patterns from 20 to 256 characters
- `Prime_Constants_char` and `Prime_Constants_long`: Arrays of prime numbers
- CRC polynomial constants: `CRC32_poly_Constant`, `CRC32c_poly_Constant`, `CRC32b_poly_Constant`

**Hash Algorithm Detection:**
- `MD5_Constants`: Initialization vectors and round constants
- `SHA1_Constants`, `SHA256_Constants`, `SHA512_Constants`: Algorithm-specific constants
- `RIPEMD160_Constants`, `WHIRLPOOL_Constants`: Additional hash algorithms

**Symmetric Cryptography:**
- `RijnDael_AES_CHAR`, `RijnDael_AES_LONG`: AES S-box and key schedule constants
- `BLOWFISH_Constants`: Blowfish P-array initialization values
- `DES_Long`, `DES_sbox`, `DES_pbox_long`: DES algorithm components
- `TEA_DELTA`, `TEAN`: TEA cipher constants

**Library-Specific Patterns:**
- Miracl library: `Miracl_powmod`, `Miracl_crt`, `Miracl_mirvar`
- Crypto++: `CryptoPP_a_exp_b_mod_c`, `CryptoPP_modulo`, `CryptoPP_RsaFunction`
- OpenSSL: `OpenSSL_BN_mod_exp_mont`, `OpenSSL_BN_mod_exp_recp`
- FGint library: Comprehensive RSA, DSA, and ECC implementations

Sources: [findcrypt3.rules:5-75](), [findcrypt3.rules:262-388](), [findcrypt3.rules:459-776](), [findcrypt3.rules:1048-1113]()

### Rule Loading and Compilation

The plugin implements a flexible rule loading system that combines global and user-defined rules:

```mermaid
graph LR
    A["get_rules_files()"] --> B["Global Rule Path"]
    A --> C["User Directory Scan"]
    
    B --> D["findcrypt3.rules"]
    C --> E["*.rules files"]
    
    D --> F["rules_filepaths dict"]
    E --> F
    F --> G["yara.compile(filepaths=...)"]
    
    G --> H["Compiled Rules Object"]
    H --> I["rules.match(data=memory)"]
```

**Path Resolution:**
- Global rules: `YARARULES_CFGFILE` pointing to bundled `findcrypt3.rules`
- User rules: Platform-specific directories discovered via `get_user_directory()`
- Windows: `%APPDATA%\Roaming\Hex-Rays\IDA Pro\plugins\findcrypt-yara\`
- Linux/macOS: `$HOME/.idapro/plugins/findcrypt-yara/`

Sources: [findcrypt3.py:170-175](), [findcrypt3.py:161-167](), [findcrypt3.py:14](), [README.md:13-16]()

This architecture provides a robust foundation for cryptographic pattern detection while maintaining extensibility through user-defined rules and seamless integration with IDA Pro's reverse engineering workflow.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)

</details>



This document covers the complete installation and configuration process for the findcrypt-yara plugin, including dependency management, file placement, and initial setup verification. The plugin requires proper integration with both IDA Pro's plugin system and the YARA pattern matching framework.

For information about using the plugin after installation, see [Basic Usage and Operations](#5.1). For details about the plugin's internal architecture, see [Core Plugin Architecture](#3).

## Prerequisites and Dependencies

The findcrypt-yara plugin requires specific dependencies to function correctly within the IDA Pro environment.

### Required Dependencies

| Component | Package Name | Installation Method | Notes |
|-----------|--------------|-------------------|-------|
| YARA Python Bindings | `yara-python` | `pip install yara-python` | **Critical**: Do not install the `yara` package |
| IDA Pro | N/A | Commercial license | Version 7.0+ recommended |
| Python Runtime | N/A | Bundled with IDA Pro | Uses IDA's embedded Python |

**Important**: The plugin specifically requires `yara-python`, not the `yara` pip package. The `yara` package is incompatible and will cause import failures.

Sources: [README.md:7-9](), [findcrypt3.py:9]()

## Installation Process Flow

The following diagram illustrates the complete installation and initialization sequence:

```mermaid
graph TD
    A["Install yara-python"] --> B["Copy findcrypt3.py to IDA plugins"]
    B --> C["Copy findcrypt3.rules to same directory"]
    C --> D["Start IDA Pro"]
    D --> E["Plugin auto-initializes"]
    E --> F["Findcrypt_Plugin_t.init() called"]
    F --> G["get_user_directory() creates directories"]
    G --> H["Menu integration completed"]
    H --> I["Plugin ready for use"]
    
    F --> J["Register hotkey Ctrl-Alt-F"]
    F --> K["Register menu item in Search menu"]
    J --> H
    K --> H
```

**Installation Process Components**

Sources: [findcrypt3.py:120-147](), [findcrypt3.py:161-167]()

## Directory Structure and File Placement

The plugin establishes a specific directory structure for both core files and user customizations.

### Core Plugin Files

```mermaid
graph TB
    subgraph "IDA_Pro_Installation"
        A["IDA Pro Installation Directory"]
        B["plugins/"]
        C["findcrypt3.py"]
        D["findcrypt3.rules"]
    end
    
    A --> B
    B --> C
    B --> D
    
    subgraph "Runtime_Constants"
        E["YARARULES_CFGFILE"]
        F["VERSION = '0.2'"]
    end
    
    C --> E
    C --> F
    D --> E
```

**Core Files Location**
- Main plugin: `<IDA_PLUGINS_DIR>/findcrypt3.py`
- Global rules: `<IDA_PLUGINS_DIR>/findcrypt3.rules`

The `YARARULES_CFGFILE` constant points to the global rules file location, calculated dynamically using `os.path.dirname(os.path.abspath(__file__))`.

Sources: [findcrypt3.py:14](), [findcrypt3.py:13]()

### User Directory Structure

The plugin automatically creates a user-specific directory structure for custom rules:

```mermaid
graph TB
    subgraph "Platform_Specific_Paths"
        A["Linux/macOS: ~/.idapro/"]
        B["Windows: %APPDATA%/Hex-Rays/IDA Pro/"]
    end
    
    subgraph "Common_Structure"
        C["plugins/"]
        D["findcrypt-yara/"]
        E["*.rules files"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    
    subgraph "Code_Implementation"
        F["ida_diskio.get_user_idadir()"]
        G["get_user_directory()"]
        H["os.makedirs(res_dir, 0o755)"]
    end
    
    F --> G
    G --> H
    H --> D
```

**Directory Creation Process**

The `get_user_directory()` method implements the following logic:
1. Calls `ida_diskio.get_user_idadir()` to get platform-specific user directory
2. Appends `plugins/findcrypt-yara/` to the path
3. Creates directory structure with permissions `0o755` if it doesn't exist
4. Returns the full path for rule file discovery

Sources: [findcrypt3.py:161-167](), [README.md:13-15]()

## Rule File Discovery System

The plugin uses a dual-source approach for YARA rules, combining global rules with user-defined customizations.

### Rule File Loading Mechanism

```mermaid
graph TD
    A["get_rules_files()"] --> B["Initialize rules_filepaths dict"]
    B --> C["Add global rules"]
    C --> D["Scan user directory"]
    D --> E["glob.glob(*.rules)"]
    E --> F["Update rules_filepaths"]
    F --> G["Return complete ruleset"]
    
    subgraph "File_Sources"
        H["YARARULES_CFGFILE (global)"]
        I["user_directory/*.rules"]
    end
    
    C --> H
    E --> I
    
    subgraph "Result_Structure"
        J["{'global': 'path/to/findcrypt3.rules'}"]
        K["{'filename.rules': 'full/path'}"]
    end
    
    H --> J
    I --> K
```

**Rule Discovery Implementation**

The `get_rules_files()` method returns a dictionary mapping rule file identifiers to their full file paths:
- Global rules use the key `"global"`
- User rules use their filename as the key
- All paths are resolved to absolute paths for YARA compilation

Sources: [findcrypt3.py:170-175]()

## Plugin Initialization and Integration

The plugin integrates with IDA Pro through a standardized plugin interface with specific initialization requirements.

### Initialization Sequence

| Phase | Method | Actions Performed |
|-------|--------|------------------|
| 1 | `PLUGIN_ENTRY()` | Returns `Findcrypt_Plugin_t` instance |
| 2 | `init()` | Registers menu handlers, creates directories |
| 3 | Menu Registration | Adds "Find crypto constants" to Search menu |
| 4 | Hotkey Registration | Binds `Ctrl-Alt-F` to search function |
| 5 | Status Output | Prints configuration information to console |

**Plugin Class Structure**

The `Findcrypt_Plugin_t` class inherits from `idaapi.plugin_t` and defines:
- `comment`: Plugin description
- `wanted_name`: Display name "Findcrypt"
- `wanted_hotkey`: "Ctrl-Alt-F"
- `flags`: `idaapi.PLUGIN_KEEP` for persistent loading

Sources: [findcrypt3.py:113-118](), [findcrypt3.py:231-232]()

## Installation Verification

After installation, the plugin provides immediate feedback about its configuration status.

### Verification Output

Upon successful initialization, the plugin outputs configuration information:

```
================================================================================
Findcrypt v0.2 by David BERARD, 2017
Findcrypt search shortcut key is Ctrl-Alt-F
Global rules in /path/to/findcrypt3.rules
User-defined rules in /path/to/user/directory/*.rules
================================================================================
```

This output confirms:
- Plugin version and author information
- Hotkey binding success
- Global rules file location
- User rules directory path

Sources: [findcrypt3.py:140-145]()

### Menu Integration Verification

The plugin should appear in two locations:
1. **Search Menu**: "Find crypto constants" menu item
2. **Hotkey**: `Ctrl-Alt-F` keyboard shortcut

Both trigger the `Searcher.activate()` method, which calls the main `search()` function.

Sources: [findcrypt3.py:132-139](), [findcrypt3.py:58-61]()

## Troubleshooting Common Installation Issues

### YARA Import Errors

**Symptom**: `ImportError: No module named 'yara'`
**Solution**: Install `yara-python` package, not `yara` package

**Symptom**: Plugin fails to load with YARA-related errors
**Solution**: Verify YARA installation compatibility with IDA Pro's Python environment

### Directory Permission Issues

**Symptom**: Plugin cannot create user directory
**Solution**: Ensure write permissions to IDA Pro user directory

The `get_user_directory()` method uses `os.makedirs(res_dir, 0o755)` which requires appropriate filesystem permissions.

### Rule File Loading Issues

**Symptom**: No rules found or compilation errors
**Solution**: Verify `findcrypt3.rules` is in the same directory as `findcrypt3.py`

The `YARARULES_CFGFILE` path calculation depends on the plugin file location.

Sources: [findcrypt3.py:161-167](), [findcrypt3.py:14]()

---

# Page: Core Plugin Architecture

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

# Page: Plugin Lifecycle and Integration

# Plugin Lifecycle and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.py](findcrypt3.py)

</details>



This document covers the complete lifecycle of the findcrypt-yara plugin within the IDA Pro environment, from initial registration through termination. It details how the plugin integrates with IDA Pro's plugin architecture, registers UI components, and manages its lifecycle state.

For information about the core search functionality, see [3.2](#3.2). For details about user interface components, see [3.4](#3.4).

## Plugin Registration and Entry Point

The plugin follows IDA Pro's standard plugin architecture by implementing the required entry point function and plugin class structure.

### Entry Point Function

The plugin registers itself with IDA Pro through the `PLUGIN_ENTRY()` function, which serves as the factory method for creating plugin instances.

```python
def PLUGIN_ENTRY():
    return Findcrypt_Plugin_t()
```

This function is called by IDA Pro during plugin discovery and returns an instance of the main plugin class.

**Plugin Class Definition**

The `Findcrypt_Plugin_t` class inherits from `idaapi.plugin_t` and defines the plugin's basic properties:

| Property | Value | Purpose |
|----------|--------|---------|
| `comment` | "Findcrypt plugin for IDA Pro (using yara framework)" | Plugin description shown in IDA |
| `wanted_name` | "Findcrypt" | Display name in plugin lists |
| `wanted_hotkey` | "Ctrl-Alt-F" | Default keyboard shortcut |
| `flags` | `idaapi.PLUGIN_KEEP` | Keeps plugin loaded in memory |

Sources: [findcrypt3.py:113-118](), [findcrypt3.py:231-232]()

## Initialization Process

The plugin initialization occurs through the `init()` method, which handles one-time setup tasks and UI integration.

### Initialization Flow

```mermaid
graph TD
    A["PLUGIN_ENTRY()"] --> B["Findcrypt_Plugin_t.__init__()"]
    B --> C["init() method called"]
    C --> D{"p_initialized == False?"}
    D -->|Yes| E["Register Searcher action handler"]
    E --> F["Set p_initialized = True"]
    F --> G["Initialize user_directory"]
    G --> H["Register main action 'Findcrypt'"]
    H --> I["Attach action to Search menu"]
    I --> J["Print initialization messages"]
    J --> K["Return PLUGIN_KEEP"]
    D -->|No| K
    K --> L["Plugin ready for use"]
    
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

### Global Initialization State

The plugin uses a global variable `p_initialized` to prevent duplicate initialization across multiple plugin instances:

```python
p_initialized = False
```

This ensures that menu registration and user directory setup occur only once, even if the plugin class is instantiated multiple times.

### User Directory Setup

During initialization, the plugin creates a user-specific directory for custom YARA rules:

```python
self.user_directory = self.get_user_directory()
```

The `get_user_directory()` method constructs the path using IDA Pro's user directory structure and creates the directory if it doesn't exist.

Sources: [findcrypt3.py:120-147](), [findcrypt3.py:67](), [findcrypt3.py:161-167]()

## Menu and Action Integration

The plugin integrates with IDA Pro's action system through a hierarchical structure of action handlers and menu registrations.

### Action Handler Architecture

```mermaid
graph TB
    A["idaapi.plugin_t"] --> B["Findcrypt_Plugin_t"]
    C["idaapi.action_handler_t"] --> D["Kp_Menu_Context"]
    D --> E["Searcher"]
    
    B --> F["init() registers actions"]
    E --> G["activate() triggers search"]
    F --> H["Action registered with IDA"]
    H --> I["Attached to Search menu"]
    
    J["User triggers action"] --> K["Searcher.activate()"]
    K --> L["self.plugin.search()"]
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
```

### Action Handler Base Class

The `Kp_Menu_Context` class provides the foundation for menu integration:

| Method | Purpose |
|--------|---------|
| `register()` | Registers action with IDA Pro's action system |
| `unregister()` | Removes action registration |
| `activate()` | Called when user triggers action |
| `update()` | Controls when action is enabled/disabled |

The `update()` method ensures the action is only enabled in disassembly windows:

```python
def update(self, ctx):
    if ctx.widget_type == idaapi.BWN_DISASM:
        return idaapi.AST_ENABLE_FOR_WIDGET
    return idaapi.AST_DISABLE_FOR_WIDGET
```

### Searcher Action Handler

The `Searcher` class extends `Kp_Menu_Context` and implements the specific behavior for the findcrypt search action:

```python
class Searcher(Kp_Menu_Context):
    def activate(self, ctx):
        self.plugin.search()
        return 1
```

This creates the connection between the UI action and the core search functionality.

Sources: [findcrypt3.py:17-64](), [findcrypt3.py:124-126](), [findcrypt3.py:58-61]()

## User Interface Registration

The plugin registers two primary integration points with IDA Pro's user interface: hotkey handling and menu integration.

### Action Registration Process

```mermaid
graph TD
    A["init() method"] --> B["Register Searcher class action"]
    B --> C["Create main action descriptor"]
    C --> D["idaapi.register_action()"]
    D --> E["idaapi.attach_action_to_menu()"]
    E --> F["Action available in Search menu"]
    
    G["User presses Ctrl-Alt-F"] --> H["IDA Pro hotkey system"]
    H --> I["Searcher.activate()"]
    
    J["User clicks Search > Findcrypt"] --> I
    I --> K["plugin.search() called"]
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

### Action Descriptor Configuration

The main action is registered with specific configuration:

```python
idaapi.register_action(idaapi.action_desc_t(
    "Findcrypt",              # Action ID
    "Find crypto constants",   # Menu label
    Searcher(),               # Handler instance
    None,                     # Icon
    None,                     # Tooltip
    0))                       # Shortcut key
```

### Menu Attachment

The action is attached to IDA Pro's Search menu:

```python
idaapi.attach_action_to_menu("Search", "Findcrypt", idaapi.SETMENU_APP)
```

This makes the functionality accessible through the standard IDA Pro menu system.

Sources: [findcrypt3.py:132-139](), [findcrypt3.py:117]()

## Lifecycle Management

The plugin implements the standard IDA Pro plugin lifecycle methods to manage its state throughout the application's lifetime.

### Plugin Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Discovered: IDA Pro loads plugin file
    Discovered --> Initialized: PLUGIN_ENTRY() called
    Initialized --> Active: init() returns PLUGIN_KEEP
    Active --> Active: User interactions
    Active --> Terminated: IDA Pro shutdown
    Terminated --> [*]: Plugin unloaded
    
    Active --> Running: search() called
    Running --> Active: Results displayed
```

### Initialization Return Values

The `init()` method returns `idaapi.PLUGIN_KEEP` to indicate the plugin should remain loaded:

```python
def init(self):
    # ... initialization code ...
    return idaapi.PLUGIN_KEEP
```

This flag tells IDA Pro to keep the plugin in memory for continued use, rather than unloading it after the first execution.

### Run Method Implementation

The plugin implements the `run()` method as required by the IDA Pro plugin interface:

```python
def run(self, arg):
    self.search()
```

This method is called when the plugin is executed directly, providing a fallback execution path that delegates to the main search functionality.

Sources: [findcrypt3.py:147](), [findcrypt3.py:226-227](), [findcrypt3.py:118]()

## Termination Process

The plugin provides a termination method that is called during IDA Pro shutdown or plugin unloading.

### Termination Implementation

```python
def term(self):
    pass
```

Currently, the termination method is empty, indicating that the plugin does not require explicit cleanup of resources or state. This is appropriate given that:

- YARA compilation objects are garbage collected automatically
- IDA Pro handles action unregistration during shutdown
- No persistent file handles or network connections are maintained

### Cleanup Considerations

While no explicit cleanup is currently implemented, the plugin's design ensures clean termination through:

1. **Stateless Operation**: The plugin doesn't maintain persistent state between search operations
2. **Automatic Resource Management**: Python's garbage collection handles memory cleanup
3. **IDA Pro Integration**: Actions and menu items are managed by IDA Pro's lifecycle

Sources: [findcrypt3.py:149-150]()

## Integration Summary

The plugin successfully integrates with IDA Pro through multiple integration points:

| Integration Point | Implementation | Purpose |
|------------------|----------------|---------|
| Plugin Registration | `PLUGIN_ENTRY()` function | Discovers and instantiates plugin |
| Lifecycle Management | `init()`, `term()`, `run()` methods | Manages plugin state |
| Action System | `Searcher` action handler | Provides user interaction |
| Menu Integration | Menu attachment in Search menu | Accessible through standard UI |
| Hotkey System | `Ctrl-Alt-F` registration | Quick access functionality |
| Directory Management | User-specific rule directory | Extensible rule storage |

This comprehensive integration ensures the plugin operates seamlessly within IDA Pro's environment while providing users with familiar interaction patterns.

Sources: [findcrypt3.py:113-147](), [findcrypt3.py:17-64](), [findcrypt3.py:161-167]()

---

# Page: Search Engine Implementation

# Search Engine Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.py](findcrypt3.py)

</details>



## Purpose and Scope

This section covers the technical implementation of the YARA-based cryptographic pattern search engine within the findcrypt-yara plugin. The search engine is responsible for extracting binary data from IDA Pro's memory representation, compiling YARA detection rules, executing pattern matching operations, and processing results for display.

For information about the plugin's lifecycle and IDA Pro integration, see [Plugin Lifecycle and Integration](#3.1). For details about memory management and address translation mechanics, see [Memory Management and Address Translation](#3.3). For comprehensive coverage of the detection rules themselves, see [Cryptographic Detection Rules](#4).

## Core Search Engine Architecture

The search engine implements a multi-stage pipeline that bridges IDA Pro's virtual memory model with YARA's linear memory scanning approach. The primary entry point is the `search()` method in the `Findcrypt_Plugin_t` class.

**Search Engine Workflow**
```mermaid
graph TD
    A["search()"] --> B["_get_memory()"]
    A --> C["get_rules_files()"]
    B --> D["Memory Buffer + Offset Mapping"]
    C --> E["yara.compile()"]
    D --> F["yarasearch()"]
    E --> F
    F --> G["rules.match()"]
    G --> H["Process Match Instances"]
    H --> I["toVirtualAddress()"]
    H --> J["idaapi.set_name()"]
    I --> K["YaraSearchResultChooser"]
    J --> L["IDA Database Updates"]
    K --> M["Display Results"]
```

Sources: [findcrypt3.py:178-183](), [findcrypt3.py:185-212]()

The search engine coordinates four primary subsystems:

| Subsystem | Primary Method | Responsibility |
|-----------|----------------|----------------|
| Memory Extraction | `_get_memory()` | Extract binary data from IDA segments |
| Rule Compilation | `get_rules_files()` | Load and compile YARA rulesets |
| Pattern Matching | `yarasearch()` | Execute YARA scanning and process matches |
| Address Translation | `toVirtualAddress()` | Convert linear offsets to virtual addresses |

## Memory Extraction Process

The `_get_memory()` method implements the critical task of extracting executable memory from IDA Pro's segment-based memory model and converting it into a linear buffer suitable for YARA pattern matching.

**Memory Extraction Implementation**
```mermaid
graph TD
    A["_get_memory()"] --> B["idautils.Segments()"]
    B --> C["Extract Segment Start Addresses"]
    C --> D["For Each Segment"]
    D --> E["idc.get_segm_attr(SEGATTR_END)"]
    E --> F["ida_bytes.get_bytes()"]
    F --> G["Append to Result Buffer"]
    G --> H["Record Offset Mapping"]
    H --> I["segment_start, buffer_start, buffer_end"]
    I --> J["Return bytes + offsets"]
    D --> D
```

Sources: [findcrypt3.py:214-224]()

The method maintains a crucial mapping structure that enables bidirectional address translation:

```python
offsets.append((start, start_len, len(result)))
```

This tuple structure stores:
- `start`: Virtual address where the segment begins in IDA
- `start_len`: Linear offset where the segment begins in the YARA buffer  
- `len(result)`: Linear offset where the segment ends in the YARA buffer

## YARA Rule Compilation and Loading

The rule loading subsystem manages both global and user-defined YARA rulesets through the `get_rules_files()` method, which returns a dictionary mapping rule namespaces to file paths.

**Rule Loading Architecture**
```mermaid
graph TD
    A["get_rules_files()"] --> B["Global Rules"]
    A --> C["User Rules"]
    B --> D["YARARULES_CFGFILE"]
    C --> E["glob.glob(user_directory/*.rules)"]
    D --> F["rules_filepaths dict"]
    E --> F
    F --> G["yara.compile(filepaths=rules_filepaths)"]
    G --> H["Compiled Rules Object"]
```

Sources: [findcrypt3.py:170-175](), [findcrypt3.py:180]()

The rule compilation process creates namespaced rulesets:

| Namespace | Source | Purpose |
|-----------|--------|---------|
| `global` | `findcrypt3.rules` | Core cryptographic detection patterns |
| `{filename}` | `{user_directory}/*.rules` | User-defined custom detection rules |

## Pattern Matching Engine

The `yarasearch()` method implements the core pattern matching logic that processes YARA scan results and integrates them with IDA Pro's analysis database.

**Pattern Matching Process**
```mermaid
graph TD
    A["yarasearch()"] --> B["rules.match(data=memory)"]
    B --> C["Iterate match.strings"]
    C --> D["Iterate string.instances"]
    D --> E["Extract Match Data"]
    E --> F["instance.offset"]
    E --> G["instance.matched_data"]
    E --> H["match.rule"]
    E --> I["match.namespace"]
    F --> J["toVirtualAddress()"]
    G --> K["Generate Hex Representation"]
    H --> L["Process API Rule Names"]
    I --> M["Build Result Tuple"]
    J --> N["idaapi.set_name()"]
    M --> O["Append to Results"]
```

Sources: [findcrypt3.py:185-212]()

### Match Processing Logic

The engine processes each YARA match through multiple transformation stages:

1. **Address Translation**: Linear buffer offsets are converted to IDA virtual addresses using `toVirtualAddress()`
2. **API Name Resolution**: Rules ending with `_API` have their names extended with string content from the matched location
3. **Symbol Naming**: Matched locations are automatically named in IDA's database using `idaapi.set_name()`
4. **Result Formatting**: Match data is formatted for display including hex representation and metadata

### Special Handling for API Rules

The engine implements special processing for cryptographic API detection:

```python
if name.endswith("_API"):
    try:
        name = name + "_" + idc.GetString(self.toVirtualAddress(instance.offset, offsets))
    except:
        pass
```

Sources: [findcrypt3.py:193-197]()

This logic attempts to extract the actual API function name from the binary and append it to the rule name for more descriptive results.

## Address Translation Mechanism

The `toVirtualAddress()` method implements the critical mapping between YARA's linear memory model and IDA Pro's virtual address space.

**Address Translation Algorithm**
```mermaid
graph TD
    A["toVirtualAddress(offset, segments)"] --> B["Iterate Segment Mappings"]
    B --> C["Check: seg[1] <= offset < seg[2]"]
    C --> D["Calculate: seg[0] + (offset - seg[1])"]
    C --> E["Continue to Next Segment"]
    D --> F["Return Virtual Address"]
    E --> B
```

Sources: [findcrypt3.py:153-158]()

The translation algorithm uses the segment mapping structure created during memory extraction:
- `seg[0]`: Virtual address start of segment in IDA
- `seg[1]`: Linear buffer start offset  
- `seg[2]`: Linear buffer end offset

## Result Processing and Integration

The search engine generates structured result tuples that integrate with both IDA Pro's analysis database and the plugin's UI components.

**Result Data Structure**
```mermaid
graph TD
    A["Match Instance"] --> B["Result Tuple Creation"]
    B --> C["value[0]: Virtual Address"]
    B --> D["value[1]: Rule Namespace"]
    B --> E["value[2]: Symbolic Name"]
    B --> F["value[3]: String Identifier"]
    B --> G["value[4]: Match Data Representation"]
    B --> H["value[5]: Hex Encoded Data"]
    C --> I["YaraSearchResultChooser Display"]
    C --> J["IDA Database Symbol Creation"]
    E --> J
```

Sources: [findcrypt3.py:198-210]()

### Database Integration

The search engine automatically creates named locations in IDA's analysis database for each detected cryptographic pattern:

```python
idaapi.set_name(value[0], name + "_" + hex(self.toVirtualAddress(instance.offset, offsets)).lstrip("0x").rstrip("L").upper(), 0)
```

This ensures that detected patterns are permanently integrated into the reverse engineering session, enabling analysts to reference cryptographic constants by meaningful names rather than raw addresses.

Sources: [findcrypt3.py:206-209]()

---

# Page: Memory Management and Address Translation

# Memory Management and Address Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.py](findcrypt3.py)

</details>



This document explains how the findcrypt-yara plugin manages memory extraction from IDA Pro's binary analysis database and translates between YARA's linear memory model and IDA Pro's virtual addressing system. This translation layer is critical for accurate pattern matching and result reporting.

For information about the YARA search implementation that uses this memory management, see [Search Engine Implementation](#3.2). For details about how results are processed and displayed, see [User Interface Components](#3.4).

## Memory Extraction Architecture

The plugin implements a two-stage memory management system that first extracts binary data from IDA Pro's segmented memory layout, then provides address translation services for mapping between linear offsets and virtual addresses.

### Memory Extraction Process

The `_get_memory()` method extracts executable segments from the loaded binary and creates a linear memory buffer for YARA processing:

```mermaid
graph TD
    A["idautils.Segments()"] --> B["segment_starts list"]
    B --> C["For each segment"]
    C --> D["idc.get_segm_attr(start, SEGATTR_END)"]
    D --> E["ida_bytes.get_bytes(start, end-start)"]
    E --> F["Append to result bytearray"]
    F --> G["Record offset mapping"]
    G --> H["(start_va, linear_start, linear_end)"]
    C --> I["Next segment"]
    I --> C
    F --> J["Return bytes(result), offsets"]
    
    style A fill:#e1f5fe
    style E fill:#fff3e0
    style J fill:#e8f5e8
```

**Memory Extraction Data Flow**
Sources: [findcrypt3.py:214-224]()

### Address Translation System

The address translation mechanism converts between YARA's linear memory offsets and IDA Pro's virtual address space using segment mapping data:

```mermaid
graph LR
    subgraph "Linear Memory Model"
        A["YARA Offset 0"]
        B["YARA Offset N"]
        C["YARA Offset M"]
    end
    
    subgraph "Segment Mapping"
        D["offsets[(va_start, linear_start, linear_end)]"]
        E["toVirtualAddress()"]
    end
    
    subgraph "Virtual Address Space"
        F["IDA Virtual Address 1"]
        G["IDA Virtual Address 2"] 
        H["IDA Virtual Address 3"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    
    style D fill:#fff3e0
    style E fill:#e1f5fe
```

**Address Translation Architecture**
Sources: [findcrypt3.py:153-158](), [findcrypt3.py:199](), [findcrypt3.py:208]()

## Memory Management Implementation

### Segment Processing

The memory extraction process handles IDA Pro's segmented memory architecture by iterating through all executable segments and creating a contiguous linear buffer:

| Operation | IDA Pro API | Purpose |
|-----------|-------------|---------|
| Get segments | `idautils.Segments()` | Enumerate all memory segments |
| Get segment end | `idc.get_segm_attr(start, idc.SEGATTR_END)` | Determine segment boundaries |
| Extract bytes | `ida_bytes.get_bytes(start, end - start)` | Read raw binary data |
| Build mapping | `offsets.append((start, start_len, len(result)))` | Track address translations |

Sources: [findcrypt3.py:216-223]()

### Offset Mapping Structure

The `offsets` list maintains segment mapping information with the following structure:

```mermaid
graph TB
    A["offsets list"] --> B["Tuple 1: (va_start, linear_start, linear_end)"]
    A --> C["Tuple 2: (va_start, linear_start, linear_end)"]
    A --> D["Tuple N: (va_start, linear_start, linear_end)"]
    
    B --> E["va_start: Virtual address of segment start"]
    B --> F["linear_start: Offset in linear buffer where segment begins"]
    B --> G["linear_end: Offset in linear buffer where segment ends"]
    
    style A fill:#e1f5fe
    style E fill:#fff3e0
    style F fill:#fff3e0
    style G fill:#fff3e0
```

**Offset Mapping Data Structure**
Sources: [findcrypt3.py:222]()

### Address Translation Algorithm

The `toVirtualAddress()` method implements the core translation logic:

```mermaid
graph TD
    A["Linear offset from YARA"] --> B["Iterate through segments"]
    B --> C["Check if seg[1] <= offset < seg[2]"]
    C --> D{"Offset in range?"}
    D -->|No| E["Try next segment"]
    E --> B
    D -->|Yes| F["Calculate: seg[0] + (offset - seg[1])"]
    F --> G["Return virtual address"]
    
    style A fill:#e1f5fe
    style F fill:#e8f5e8
    style G fill:#fff3e0
```

**Address Translation Logic Flow**
Sources: [findcrypt3.py:153-158]()

## Integration with YARA Pattern Matching

### Memory Buffer Consumption

The extracted memory buffer serves as input to YARA's pattern matching engine, providing a complete view of the binary's executable content:

```mermaid
graph LR
    A["_get_memory()"] --> B["memory bytearray"]
    A --> C["offsets mapping"]
    B --> D["yara.compile()"]
    C --> E["yarasearch()"]
    D --> F["rules.match(data=memory)"]
    E --> G["toVirtualAddress()"]
    F --> H["Match results with linear offsets"]
    G --> I["Virtual addresses for IDA Pro"]
    H --> G
    
    style A fill:#e1f5fe
    style F fill:#fff3e0
    style G fill:#e8f5e8
```

**Memory Integration with YARA Processing**
Sources: [findcrypt3.py:179-181](), [findcrypt3.py:188]()

### Result Address Translation

When YARA returns pattern matches, the plugin translates linear offsets back to virtual addresses for IDA Pro integration:

```mermaid
graph TD
    A["YARA match.strings"] --> B["instance.offset (linear)"]
    B --> C["toVirtualAddress(instance.offset, offsets)"]
    C --> D["Virtual address for IDA Pro"]
    D --> E["idaapi.set_name(va, symbol_name)"]
    D --> F["YaraSearchResultChooser display"]
    D --> G["idc.jumpto(va) navigation"]
    
    style B fill:#fff3e0
    style C fill:#e1f5fe
    style D fill:#e8f5e8
```

**Result Address Translation Flow**
Sources: [findcrypt3.py:191-210]()

## Memory Management Lifecycle

### Initialization and Cleanup

The memory management system operates within the search execution lifecycle:

| Phase | Operation | Memory State |
|-------|-----------|--------------|
| Search Start | Call `_get_memory()` | Extract and buffer all segments |
| Pattern Matching | Pass `memory` to YARA | Linear buffer in use |
| Result Processing | Use `offsets` for translation | Mapping data active |
| Search Complete | Return results | Memory automatically freed |

Sources: [findcrypt3.py:178-183]()

### Performance Considerations

The memory extraction approach loads entire executable segments into memory, which provides several benefits:

- **Complete Coverage**: All executable code is available for pattern matching
- **Efficient Access**: Single linear buffer optimizes YARA performance  
- **Accurate Translation**: Segment mapping ensures precise address conversion
- **Minimal IDA Pro Calls**: Reduces API overhead during pattern matching

Sources: [findcrypt3.py:214-224]()

## Error Handling and Edge Cases

The address translation system includes defensive programming for scenarios where linear offsets might not map to valid virtual addresses:

```mermaid
graph TD
    A["toVirtualAddress() called"] --> B["va_offset = 0 (default)"]
    B --> C["Iterate through segments"]
    C --> D{"Offset matches segment?"}
    D -->|Yes| E["Calculate virtual address"]
    D -->|No| F["Continue to next segment"]
    F --> G{"More segments?"}
    G -->|Yes| C
    G -->|No| H["Return va_offset (0 if no match)"]
    E --> I["Return calculated address"]
    
    style B fill:#fff3e0
    style H fill:#e8f5e8
    style I fill:#e1f5fe
```

**Address Translation Error Handling**
Sources: [findcrypt3.py:154-158]()

This robust memory management and address translation system ensures that cryptographic patterns detected by YARA are accurately mapped back to their locations in the original binary, enabling precise navigation and symbol assignment within IDA Pro's analysis environment.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.py](findcrypt3.py)
- [screen.png](screen.png)

</details>



This page documents the user interface components of the findcrypt-yara plugin, covering the menu system, hotkey handling, and results display functionality. These components provide the primary interaction points between users and the plugin's cryptographic detection capabilities.

For information about the underlying search engine functionality, see [Core Plugin Architecture](#3). For details about using these interfaces, see [Basic Usage and Operations](#5.1).

## Overview

The findcrypt-yara plugin implements a complete user interface system within IDA Pro, consisting of three main components:

1. **Action Handler System** - Manages menu items and hotkey bindings
2. **Menu Integration** - Provides access through IDA Pro's menu system
3. **Results Display** - Shows search results in an interactive table

## Action Handler Architecture

The plugin uses IDA Pro's action system to handle user interactions through a class hierarchy that manages menu items and hotkey bindings.

### Action Handler System

```mermaid
graph TB
    subgraph "IDA Pro Action System"
        A["idaapi.action_handler_t"]
        B["idaapi.action_desc_t"]
        C["idaapi.register_action"]
    end
    
    subgraph "Plugin Action Classes"
        D["Kp_Menu_Context"]
        E["Searcher"]
    end
    
    subgraph "Registration Process"
        F["register()"]
        G["unregister()"]
        H["activate()"]
        I["update()"]
    end
    
    A --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    
    F --> B
    F --> C
    E --> J["self.plugin.search()"]
    
    style D fill:#e1f5fe
    style E fill:#fff3e0
```

The `Kp_Menu_Context` class serves as the base action handler, providing common functionality for menu item registration and management. The `Searcher` class extends this to implement the specific search functionality.

**Sources:** [findcrypt3.py:17-64]()

### Action Handler Base Class

The `Kp_Menu_Context` class provides the foundation for all menu actions:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `register()` | Registers action with IDA Pro | Creates `action_desc_t` and calls `register_action` |
| `unregister()` | Removes action from IDA Pro | Calls `unregister_action` with action name |
| `activate()` | Handles action execution | Dummy implementation, overridden by subclasses |
| `update()` | Controls action availability | Enables only for disassembly windows |

The base class implements context-sensitive enabling, only allowing actions to be active when the user is in a disassembly window:

```python
def update(self, ctx):
    if ctx.widget_type == idaapi.BWN_DISASM:
        return idaapi.AST_ENABLE_FOR_WIDGET
    return idaapi.AST_DISABLE_FOR_WIDGET
```

**Sources:** [findcrypt3.py:17-56]()

### Search Action Handler

The `Searcher` class implements the specific functionality for triggering cryptographic searches:

```mermaid
graph LR
    A["User Action"] --> B["Searcher.activate()"]
    B --> C["self.plugin.search()"]
    C --> D["Findcrypt_Plugin_t.search()"]
    D --> E["YaraSearchResultChooser"]
    E --> F["Results Display"]
    
    style B fill:#e1f5fe
    style D fill:#fff3e0
```

**Sources:** [findcrypt3.py:58-61]()

## Menu Integration

The plugin integrates with IDA Pro's menu system through a two-stage registration process during plugin initialization.

### Menu Registration Process

```mermaid
graph TD
    A["Plugin.init()"] --> B["Searcher.register()"]
    A --> C["idaapi.register_action()"]
    A --> D["idaapi.attach_action_to_menu()"]
    
    B --> E["Create action_desc_t"]
    E --> F["Register with IDA Pro"]
    
    C --> G["Register 'Findcrypt' action"]
    D --> H["Attach to 'Search' menu"]
    
    G --> I["Menu Item Available"]
    H --> I
    
    style A fill:#e1f5fe
    style I fill:#e8f5e8
```

The registration process creates both a popup menu handler and a main menu item:

1. **Popup Menu Registration**: Registers the `Searcher` class for context menus
2. **Main Menu Registration**: Creates a "Find crypto constants" item in the Search menu
3. **Menu Attachment**: Attaches the action to IDA Pro's Search menu

**Sources:** [findcrypt3.py:124-139]()

### Menu Item Configuration

The plugin configures the following menu properties:

| Property | Value | Purpose |
|----------|-------|---------|
| Action Name | "Findcrypt" | Internal identifier for the action |
| Display Label | "Find crypto constants" | Text shown to users |
| Menu Location | "Search" | Parent menu in IDA Pro |
| Hotkey | "Ctrl-Alt-F" | Keyboard shortcut |

**Sources:** [findcrypt3.py:132-139]()

## Hotkey System

The plugin implements hotkey functionality through IDA Pro's action system, allowing users to trigger searches using keyboard shortcuts.

### Hotkey Configuration

```mermaid
graph LR
    A["wanted_hotkey"] --> B["'Ctrl-Alt-F'"]
    B --> C["Plugin Registration"]
    C --> D["IDA Pro Hotkey System"]
    D --> E["User Presses Hotkey"]
    E --> F["Searcher.activate()"]
    F --> G["Search Execution"]
    
    style A fill:#e1f5fe
    style F fill:#fff3e0
```

The hotkey is defined as a class attribute and automatically registered with IDA Pro during plugin initialization:

```python
wanted_hotkey = "Ctrl-Alt-F"
```

When the hotkey is pressed, IDA Pro routes the action through the same `Searcher.activate()` method used by menu items.

**Sources:** [findcrypt3.py:117]()

## Results Display System

The plugin implements a sophisticated results display system using IDA Pro's `Choose` dialog framework to present search results in an interactive table.

### Results Display Architecture

```mermaid
graph TB
    subgraph "Search Results Flow"
        A["search()"] --> B["yarasearch()"]
        B --> C["YARA matches"]
        C --> D["YaraSearchResultChooser"]
    end
    
    subgraph "YaraSearchResultChooser"
        E["__init__()"]
        F["OnGetLine()"]
        G["OnSelectLine()"]
        H["OnGetSize()"]
        I["show()"]
    end
    
    subgraph "User Interaction"
        J["Table Display"]
        K["Row Selection"]
        L["Address Navigation"]
    end
    
    D --> E
    E --> I
    I --> J
    J --> K
    K --> G
    G --> L
    L --> M["idc.jumpto()"]
    
    style D fill:#e1f5fe
    style G fill:#fff3e0
```

**Sources:** [findcrypt3.py:70-108](), [findcrypt3.py:182-183]()

### Results Table Structure

The `YaraSearchResultChooser` class defines a six-column table for displaying search results:

| Column | Type | Width | Content |
|--------|------|-------|---------|
| Address | HEX (10) | 10 chars | Virtual address of match |
| Rules file | PLAIN (12) | 12 chars | Source rules file namespace |
| Name | PLAIN (25) | 25 chars | Generated symbol name |
| String | PLAIN (25) | 25 chars | YARA string identifier |
| Value | PLAIN (40) | 40 chars | Matched data representation |
| Hex | PLAIN (45) | 45 chars | Hexadecimal dump of match |

The column definitions use IDA Pro's `Choose` framework flags:
- `idaapi.Choose.CHCOL_HEX` - Hexadecimal display format
- `idaapi.Choose.CHCOL_PLAIN` - Plain text display format

**Sources:** [findcrypt3.py:75-82]()

### Results Navigation

The chooser implements interactive navigation through the `OnSelectLine()` method:

```mermaid
graph LR
    A["User Clicks Row"] --> B["OnSelectLine(n)"]
    B --> C["Extract Address"]
    C --> D["idc.jumpto(address)"]
    D --> E["IDA Pro Navigation"]
    E --> F["Disassembly View"]
    
    style B fill:#e1f5fe
    style D fill:#fff3e0
```

When users select a row, the plugin automatically navigates to the corresponding address in the disassembly view, allowing immediate inspection of detected cryptographic patterns.

**Sources:** [findcrypt3.py:94-96]()

### Data Formatting

The chooser formats search results through the `OnGetLine()` method, which processes raw match data into display-ready format:

```python
def OnGetLine(self, n):
    res = self.items[n]
    res = [idc.atoa(res[0]), res[1], res[2], res[3], res[4], res[5]]
    return res
```

The method converts addresses to their string representation using `idc.atoa()` for proper display in the address column.

**Sources:** [findcrypt3.py:98-101]()

## Plugin Lifecycle Integration

The user interface components integrate with the plugin's lifecycle through initialization and termination phases.

### Initialization Sequence

```mermaid
graph TD
    A["PLUGIN_ENTRY()"] --> B["Findcrypt_Plugin_t.init()"]
    B --> C["Check p_initialized"]
    C --> D["Register Searcher"]
    C --> E["Register Action"]
    C --> F["Attach to Menu"]
    C --> G["Print Status"]
    
    D --> H["Popup Menu Available"]
    E --> I["Main Menu Item"]
    F --> I
    G --> J["User Notification"]
    
    H --> K["UI Components Ready"]
    I --> K
    J --> K
    
    style B fill:#e1f5fe
    style K fill:#e8f5e8
```

The initialization process ensures UI components are registered only once through the `p_initialized` global flag, preventing duplicate registrations during plugin reloads.

**Sources:** [findcrypt3.py:120-147]()

### Status Reporting

During initialization, the plugin prints status information to inform users about available functionality:

```
================================================================================
Findcrypt v0.2 by David BERARD, 2017
Findcrypt search shortcut key is Ctrl-Alt-F
Global rules in /path/to/findcrypt3.rules
User-defined rules in /path/to/user/directory/*.rules
================================================================================
```

This output provides users with essential information about hotkey bindings and rule file locations.

**Sources:** [findcrypt3.py:140-145]()

## Error Handling

The user interface components implement defensive error handling to maintain stability in the IDA Pro environment:

### Registration Error Handling

```python
try:
    Searcher.register(self, "Findcrypt")
except:
    pass
```

The plugin catches and ignores registration errors to prevent crashes during initialization, ensuring that partial functionality remains available even if some components fail to register.

**Sources:** [findcrypt3.py:124-127]()

### API Call Protection

The plugin includes error handling for API-related functionality:

```python
try:
    name = name + "_" + idc.GetString(self.toVirtualAddress(instance.offset, offsets))
except:
    pass
```

This protects against failures when attempting to read strings from memory addresses, particularly important when processing API-related matches.

**Sources:** [findcrypt3.py:194-197]()

---

# Page: Cryptographic Detection Rules

# Cryptographic Detection Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.rules](findcrypt3.rules)

</details>



This document provides a comprehensive technical reference for the YARA-based cryptographic detection rules that form the core intelligence of the findcrypt-yara plugin. These rules enable automated identification of cryptographic implementations, constants, and library usage patterns within binary executables during reverse engineering analysis.

The detection rules are organized into distinct categories covering mathematical primitives, algorithm constants, library-specific implementations, and platform APIs. For information about how these rules integrate with the IDA Pro plugin architecture, see [Core Plugin Architecture](#3). For guidance on creating custom detection rules, see [Custom Rule Development](#5.2).

## Rule Categories and Organization

The detection system categorizes cryptographic patterns into five primary domains, each targeting different aspects of cryptographic implementation discovery:

```mermaid
graph TB
    A["findcrypt3.rules"] --> B["Mathematical Primitives"]
    A --> C["Algorithm Constants"]
    A --> D["Library Implementations"]
    A --> E["Platform APIs"]
    A --> F["Advanced Patterns"]
    
    B --> B1["Big_Numbers0-5"]
    B --> B2["Prime_Constants_char/long"]
    B --> B3["CRC32/16_table"]
    
    C --> C1["MD5_Constants"]
    C --> C2["SHA1/256/512_Constants"]
    C --> C3["RijnDael_AES_*"]
    C --> C4["BLOWFISH_Constants"]
    C --> C5["TEA_DELTA/SUM"]
    
    D --> D1["Miracl_*"]
    D --> D2["CryptoPP_*"]
    D --> D3["FGint_*"]
    D --> D4["OpenSSL_*"]
    D --> D5["BigDig_*"]
    
    E --> E1["Advapi_Hash_API"]
    E --> E2["Crypt32_*"]
    E --> E3["Delphi_*"]
    E --> E4["VC6/8_Random"]
    
    F --> F1["Sosemanuk"]
    F --> F2["salsa20"]
    F --> F3["BASE64_table"]
```

Sources: [findcrypt3.rules:1-1574]()

## Detection Techniques and Patterns

The rule engine employs four distinct pattern matching techniques to identify cryptographic implementations across different abstraction levels:

```mermaid
graph LR
    A["Detection Techniques"] --> B["Byte Patterns"]
    A --> C["String Patterns"]
    A --> D["Assembly Patterns"]
    A --> E["Regex Patterns"]
    
    B --> B1["{ 67 45 23 01 }"]
    B --> B2["{ A5 63 63 C6 84 7C 7C F8 }"]
    
    C --> C1["advapi32.dll"]
    C --> C2["CryptCreateHash"]
    
    D --> D1["53 56 33 C9 8B DA 4B"]
    D --> D2["55 8B EC 83 C4 E8"]
    
    E --> E1["/[0-9a-fA-F]{32}/"]
    E --> E2["/[0-9a-fA-F]{64}/"]
```

| Technique | Target | Examples | Rule Count |
|-----------|--------|----------|------------|
| Byte Patterns | Binary Constants | MD5 init values, AES S-boxes | 89 |
| String Patterns | API Names | `CryptCreateHash`, `MD5Init` | 23 |
| Assembly Patterns | Function Implementations | Hash computations, modular exponentiation | 45 |
| Regex Patterns | Hex Strings | Large numbers, Base64 tables | 6 |

Sources: [findcrypt3.rules:5-75](), [findcrypt3.rules:100-124](), [findcrypt3.rules:459-951](), [findcrypt3.rules:1259-1284]()

## Mathematical Primitives Detection

The mathematical primitives detection layer identifies low-level cryptographic building blocks commonly used across multiple algorithms and implementations.

### Big Number Detection

The `Big_Numbers0` through `Big_Numbers5` rules detect hexadecimal strings of varying lengths that typically represent large integer constants:

```mermaid
graph TD
    A["Big Number Rules"] --> B["Big_Numbers0<br/>20 hex chars"]
    A --> C["Big_Numbers1<br/>32 hex chars"] 
    A --> D["Big_Numbers2<br/>48 hex chars"]
    A --> E["Big_Numbers3<br/>64 hex chars"]
    A --> F["Big_Numbers4<br/>128 hex chars"]
    A --> G["Big_Numbers5<br/>256 hex chars"]
    
    B --> H["/[0-9a-fA-F]{20}/ fullword ascii"]
    C --> I["/[0-9a-fA-F]{32}/ fullword wide ascii"]
    E --> J["/[0-9a-fA-F]{64}/ fullword wide ascii"]
```

### Prime Number Constants

Two complementary rules detect prime number sequences stored in different data formats:

- `Prime_Constants_char`: Detects byte-packed prime sequences [findcrypt3.rules:82-84]()
- `Prime_Constants_long`: Detects 32-bit little-endian prime arrays [findcrypt3.rules:94-95]()

### CRC Implementation Patterns

Multiple CRC variants are detected through their characteristic polynomials and lookup tables:

| Rule Name | Pattern | Purpose |
|-----------|---------|---------|
| `CRC32_poly_Constant` | `{ 2083B8ED }` | Standard CRC32 polynomial |
| `CRC32c_poly_Constant` | `{ 783BF682 }` | Castagnoli CRC32 variant |
| `CRC32_table` | `{ 00000000 77073096 EE0E612C ... }` | Precomputed lookup table |
| `CRC32_table_lookup` | Assembly pattern | Table-based CRC computation |

Sources: [findcrypt3.rules:77-196]()

## Algorithm Constant Patterns

This category encompasses the initialization vectors, round constants, and S-box values that uniquely identify specific cryptographic algorithms.

### Hash Algorithm Constants

Each major hash algorithm family is detected through its distinctive initialization constants:

```mermaid
graph TB
    A["Hash Constants"] --> B["MD5_Constants"]
    A --> C["SHA1_Constants"] 
    A --> D["SHA256_Constants"]
    A --> E["SHA512_Constants"]
    A --> F["RIPEMD160_Constants"]
    
    B --> B1["{ 67452301 }<br/>{ efcdab89 }<br/>{ 98badcfe }<br/>{ 10325476 }"]
    C --> C1["{ 67452301 }<br/>{ EFCDAB89 }<br/>{ C3D2E1F0 }"]
    D --> D1["{ 6A09E667 }<br/>{ BB67AE85 }<br/>Little/Big Endian"]
```

The `MD5_Constants` rule requires 5 of 10 possible constants for positive identification, reducing false positives while maintaining detection reliability [findcrypt3.rules:262-283]().

### Symmetric Cipher Detection

Symmetric encryption algorithms are identified through their characteristic S-boxes and round constants:

**AES/Rijndael Detection:**
- `RijnDael_AES`: Forward S-box detection [findcrypt3.rules:1054-1057]()
- `RijnDael_AES_CHAR`: Complete S-box byte sequence [findcrypt3.rules:1065-1068]()
- `RijnDael_AES_CHAR_inv`: Inverse S-box pattern [findcrypt3.rules:1077-1080]()
- `RijnDael_AES_RCON`: Round constants array [findcrypt3.rules:1110-1113]()

**Blowfish Constants:**
The `BLOWFISH_Constants` rule detects P-array initialization values, requiring 6 of 12 constants for identification [findcrypt3.rules:239-260]().

**TEA Variants:**
Multiple TEA (Tiny Encryption Algorithm) implementations are detected through their delta constants:
- `TEA_DELTA`: `{ B9 79 37 9E }` and `{ 47 86 C8 61 }` [findcrypt3.rules:1499-1509]()
- `TEAN`: `{ 2037EFC6 }` [findcrypt3.rules:411-420]()

Sources: [findcrypt3.rules:239-435](), [findcrypt3.rules:1048-1113](), [findcrypt3.rules:1487-1521]()

## Cryptographic Library Detection

Library detection rules target the implementation patterns and function signatures of major cryptographic libraries, enabling identification of specific library usage even in statically linked binaries.

### Miracl Library Detection

The Miracl library rules detect big integer arithmetic implementations through assembly patterns:

```mermaid
graph TD
    A["Miracl Functions"] --> B["mirvar<br/>Variable Creation"]
    A --> C["powmod<br/>Modular Exponentiation"]
    A --> D["crt<br/>Chinese Remainder Theorem"]
    A --> E["mirsys_init<br/>System Initialization"]
    
    B --> B1["{ 56 57 E8 ?? ?? ?? ?? 8B F0 8B 86 18 02 00 00 }"]
    C --> C1["{ 53 55 56 57 E8 ?? ?? ?? ?? 8B F0 8B 86 18 02 00 00 }"]
    D --> D1["{ 51 56 57 E8 ?? ?? ?? ?? 8B 74 24 10 8B F8 }"]
```

### Crypto++ Library Patterns

Crypto++ detection focuses on template-based integer arithmetic operations:

- `CryptoPP_a_exp_b_mod_c`: Modular exponentiation templates [findcrypt3.rules:479-489]()
- `CryptoPP_modulo`: Modular reduction implementations [findcrypt3.rules:491-502]()
- `CryptoPP_Integer_constructor`: Big integer initialization [findcrypt3.rules:1035-1046]()

### FGint Library Comprehensive Detection

The FGint library has extensive coverage with rules for RSA, DSA, and ECC operations:

| Function Category | Rules | Purpose |
|------------------|-------|---------|
| RSA Operations | `FGint_RSAEncrypt`, `FGint_RsaDecrypt`, `FGint_RSAVerify` | Public key cryptography |
| DSA Operations | `FGint_DSASign`, `FGint_DSAVerify`, `FGint_DSAPrimeSearch` | Digital signature algorithm |
| ECC Operations | `FGint_ECAddPoints`, `FGint_ECPointKMultiple` | Elliptic curve cryptography |
| Utility Functions | `FGint_Base10StringToGInt`, `FGint_ConvertHexStringToBase256String` | Number conversion |

### OpenSSL BN (Big Number) Operations

OpenSSL detection targets the BN (Big Number) library functions:

- `OpenSSL_BN_mod_exp_mont`: Montgomery modular exponentiation [findcrypt3.rules:821-829]()
- `OpenSSL_BN_mod_exp2_mont`: Dual-base modular exponentiation [findcrypt3.rules:811-819]()
- `OpenSSL_DSA`: DSA method structure detection [findcrypt3.rules:861-879]()

Sources: [findcrypt3.rules:459-951](), [findcrypt3.rules:1115-1235]()

## Platform and API Detection

Platform-specific detection rules identify the usage of operating system cryptographic APIs and compiler-specific implementations.

### Windows Cryptographic APIs

Windows crypto API detection combines DLL names with function imports:

```mermaid
graph LR
    A["Windows Crypto APIs"] --> B["advapi32.dll"]
    A --> C["crypt32.dll"]
    
    B --> B1["CryptCreateHash"]
    B --> B2["CryptHashData"] 
    B --> B3["CryptAcquireContext"]
    
    C --> C1["CryptBinaryToStringA"]
    
    D["Advapi_Hash_API"] --> E["$advapi32 and ($CryptCreateHash and $CryptHashData and $CryptAcquireContext)"]
```

### Delphi Runtime Library

Delphi-specific cryptographic functions are detected through their characteristic assembly patterns:

- `Delphi_Random`: Delphi random number generator [findcrypt3.rules:1271-1283]()
- `DCP_RIJNDAEL_Init`: DCP (Delphi Cryptography Package) AES initialization [findcrypt3.rules:1418-1427]()
- `DCP_BLOWFISH_Init`: DCP Blowfish setup [findcrypt3.rules:1440-1449]()

### Visual C++ Runtime Detection

Compiler-specific random number generators are identified:

- `VC6_Random`: Visual C++ 6.0 `rand()` implementation [findcrypt3.rules:1395-1404]()
- `VC8_Random`: Visual C++ 2005 `rand()` implementation [findcrypt3.rules:1406-1416]()

Sources: [findcrypt3.rules:100-124](), [findcrypt3.rules:1271-1485]()

## Advanced Detection Patterns

### Stream Cipher Detection

**Sosemanuk Stream Cipher:**
The `Sosemanuk` rule detects multiplication tables in both big-endian and little-endian formats, using large 1000+ byte patterns with wildcards [findcrypt3.rules:1534-1562]().

**Salsa20/ChaCha20:**
The `salsa20` rule identifies the characteristic constant string "expand 32-byte k" used in these stream ciphers [findcrypt3.rules:1564-1573]().

### Encoding and Utility Detection

**Base64 Implementation:**
The `BASE64_table` rule detects the standard Base64 alphabet as a consecutive byte sequence [findcrypt3.rules:1259-1269]().

**Well512 Random Number Generator:**
The `WellRNG512` rule identifies constants specific to the Well512 pseudorandom number generator [findcrypt3.rules:1522-1532]().

Sources: [findcrypt3.rules:1259-1574]()

---

# Page: Mathematical Primitives Detection

# Mathematical Primitives Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.rules](findcrypt3.rules)

</details>



This document covers the detection of low-level mathematical constructs and primitives commonly found in cryptographic implementations. These rules identify fundamental building blocks such as large numbers, prime constants, cyclic redundancy check (CRC) tables, hash functions, and random number generators. For higher-level algorithm-specific constants and library patterns, see [Algorithm Constant Patterns](#4.2) and [Cryptographic Library Detection](#4.3).

## Overview

Mathematical primitives form the foundation of cryptographic operations. The findcrypt-yara plugin detects these primitives through pattern matching in binary executables, identifying constants, lookup tables, and function implementations that suggest cryptographic activity.

```mermaid
graph TD
    A["Mathematical Primitives Detection"] --> B["Big Number Patterns"]
    A --> C["Prime Number Lists"]
    A --> D["CRC Constants & Tables"]
    A --> E["Hash Function Implementations"]
    A --> F["Base64 Encoding Tables"]
    A --> G["Random Number Generators"]
    
    B --> B1["Big_Numbers0<br/>20 hex chars"]
    B --> B2["Big_Numbers1<br/>32 hex chars"]
    B --> B3["Big_Numbers2<br/>48 hex chars"]
    B --> B4["Big_Numbers3<br/>64 hex chars"]
    B --> B5["Big_Numbers4<br/>128 hex chars"]
    B --> B6["Big_Numbers5<br/>256 hex chars"]
    
    C --> C1["Prime_Constants_char<br/>Byte array"]
    C --> C2["Prime_Constants_long<br/>32-bit array"]
    
    D --> D1["CRC32_poly_Constant"]
    D --> D2["CRC32c_poly_Constant"]
    D --> D3["CRC32b_poly_Constant"]
    D --> D4["CRC32_table"]
    D --> D5["CRC16_table"]
    
    E --> E1["Elf_Hash"]
    
    F --> F1["BASE64_table"]
    
    G --> G1["Delphi_Random"]
    G --> G2["VC6_Random"]
    G --> G3["VC8_Random"]
    G --> G4["WellRNG512"]
```

**Detection Flow for Mathematical Primitives**

Sources: [findcrypt3.rules:5-1532]()

## Big Number Detection

The plugin detects sequences of hexadecimal characters that may represent large cryptographic keys, moduli, or other significant mathematical values used in asymmetric cryptography.

### Pattern Recognition

Big number detection uses regular expressions to identify hexadecimal strings of specific lengths:

| Rule Name | Pattern | Size (chars) | Use Case |
|-----------|---------|--------------|----------|
| `Big_Numbers0` | `/[0-9a-fA-F]{20}/` | 20 | Small keys, hashes |
| `Big_Numbers1` | `/[0-9a-fA-F]{32}/` | 32 | MD5 hashes, small keys |
| `Big_Numbers2` | `/[0-9a-fA-F]{48}/` | 48 | Extended keys |
| `Big_Numbers3` | `/[0-9a-fA-F]{64}/` | 64 | SHA-256 hashes, larger keys |
| `Big_Numbers4` | `/[0-9a-fA-F]{128}/` | 128 | RSA-512 keys |
| `Big_Numbers5` | `/[0-9a-fA-F]{256}/` | 256 | RSA-1024 keys |

```mermaid
graph LR
    A["Binary Scan"] --> B["Hex Pattern Match"]
    B --> C{"Length Check"}
    C -->|"20 chars"| D["Big_Numbers0"]
    C -->|"32 chars"| E["Big_Numbers1"]
    C -->|"48 chars"| F["Big_Numbers2"]
    C -->|"64 chars"| G["Big_Numbers3"]
    C -->|"128 chars"| H["Big_Numbers4"]
    C -->|"256 chars"| I["Big_Numbers5"]
    
    D --> J["Report Match"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

**Big Number Detection Pattern Matching**

Sources: [findcrypt3.rules:5-75]()

## Prime Number Constant Detection

Prime numbers are fundamental to many cryptographic algorithms, particularly RSA and discrete logarithm-based systems. The plugin detects hardcoded lists of small primes used for primality testing and key generation.

### Prime Constant Patterns

The detection covers two storage formats for prime number lists:

- **Byte format**: `Prime_Constants_char` detects primes stored as single bytes
- **Long format**: `Prime_Constants_long` detects primes stored as 32-bit little-endian values

```mermaid
graph TD
    A["Prime Detection"] --> B["Prime_Constants_char"]
    A --> C["Prime_Constants_long"]
    
    B --> B1["Byte Array<br/>{03 05 07 0B 0D 11...}"]
    C --> C1["32-bit Array<br/>{03 00 00 00 05 00 00 00...}"]
    
    B1 --> D["Primality Testing"]
    C1 --> D
    D --> E["RSA Key Generation"]
    D --> F["Discrete Log Algorithms"]
```

**Prime Number Detection Patterns**

The byte format pattern matches a sequence of the first 52 prime numbers stored consecutively:
`03 05 07 0B 0D 11 13 17 1D 1F 25 29 2B 2F 35 3B 3D 43 47 49 4F 53 59 61 65 67 6B 6D 71 7F 83 89 8B 95 97 9D A3 A7 AD B3 B5 BF C1 C5 C7 D3 DF E3 E5 E9 EF F1 FB`

Sources: [findcrypt3.rules:77-97]()

## CRC Detection

Cyclic Redundancy Check (CRC) algorithms use polynomial constants and precomputed lookup tables. The plugin detects various CRC implementations commonly used for data integrity verification.

### CRC Polynomial Constants

| Rule Name | Polynomial | Hex Value | Description |
|-----------|------------|-----------|-------------|
| `CRC32_poly_Constant` | 0xEDB88320 | `2083B8ED` | Standard CRC-32, reversed |
| `CRC32c_poly_Constant` | 0x82F63B78 | `783BF682` | CRC-32C (Castagnoli) |
| `CRC32b_poly_Constant` | 0x04C11DB7 | `B71DC104` | CRC-32B, reversed |

### CRC Lookup Tables

CRC implementations often use precomputed lookup tables for performance:

- `CRC32_table`: Detects the standard CRC-32 lookup table starting with `00000000 77073096 EE0E612C 990951BA 076DC419`
- `CRC16_table`: Detects CRC-16 lookup table patterns
- `CRC32_table_lookup`: Identifies CRC-32 table lookup assembly code patterns

```mermaid
graph TD
    A["CRC Detection"] --> B["Polynomial Constants"]
    A --> C["Lookup Tables"]
    A --> D["Implementation Code"]
    
    B --> B1["CRC32_poly_Constant<br/>0xEDB88320"]
    B --> B2["CRC32c_poly_Constant<br/>0x82F63B78"]
    B --> B3["CRC32b_poly_Constant<br/>0x04C11DB7"]
    
    C --> C1["CRC32_table<br/>256 entries"]
    C --> C2["CRC16_table<br/>256 entries"]
    
    D --> D1["CRC32_table_lookup<br/>Assembly pattern"]
    
    B1 --> E["Data Integrity"]
    B2 --> E
    B3 --> E
    C1 --> E
    C2 --> E
    D1 --> E
```

**CRC Detection Architecture**

Sources: [findcrypt3.rules:126-196]()

## Hash Function Implementation Detection

The plugin detects implementations of common hash functions through their characteristic code patterns, particularly the ELF hash function used in Unix-style symbol tables.

### ELF Hash Detection

The `Elf_Hash` rule identifies multiple variants of the ELF hash function implementation by matching specific assembly code patterns. This hash function is commonly used in dynamic linking and symbol resolution.

```mermaid
graph LR
    A["Elf_Hash Detection"] --> B["Pattern Match"]
    B --> C["Assembly Variants"]
    C --> C1["Variant 1<br/>$c0 pattern"]
    C --> C2["Variant 2<br/>$c1 pattern"]
    C --> C3["Variant 3<br/>$c2 pattern"]
    C --> C4["Variant 4<br/>$c3 pattern"]
    C --> C5["Variant 5<br/>$c4 pattern"]
    C --> C6["Variant 6<br/>$c5 pattern"]
    C --> C7["Variant 7<br/>$c6 pattern"]
    
    C1 --> D["Symbol Table Hashing"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    C7 --> D
```

**ELF Hash Function Detection Variants**

Sources: [findcrypt3.rules:221-237]()

## Base64 Encoding Detection

Base64 encoding is frequently used in cryptographic protocols for data representation. The plugin detects the standard Base64 alphabet table.

The `BASE64_table` rule matches the complete Base64 alphabet:
`ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/`

This pattern indicates the presence of Base64 encoding/decoding functionality, which is commonly used in:
- Certificate encoding (PEM format)
- Cryptographic key storage
- Protocol message encoding
- Data obfuscation

Sources: [findcrypt3.rules:1259-1269]()

## Random Number Generator Detection

Random number generation is critical for cryptographic security. The plugin detects several common PRNG implementations used in different development environments.

### Detected PRNG Implementations

| Rule Name | Environment | Pattern Description |
|-----------|-------------|---------------------|
| `Delphi_Random` | Delphi/Pascal | Linear congruential generator with constants `05 84 08 08` |
| `Unknown_Random` | Generic | Similar LCG pattern with stack manipulation |
| `VC6_Random` | Visual C++ 6.0 | Microsoft C runtime PRNG with constants `FD 43 03 00` and `C3 9E 26 00` |
| `VC8_Random` | Visual C++ 8.0+ | Updated Microsoft C runtime PRNG |
| `WellRNG512` | Well512 | Well Equidistributed Long-period Linear PRNG constants |

```mermaid
graph TD
    A["PRNG Detection"] --> B["Compiler-Specific"]
    A --> C["Algorithm-Specific"]
    
    B --> B1["Delphi_Random<br/>Pascal LCG"]
    B --> B2["VC6_Random<br/>MSVC 6.0"]
    B --> B3["VC8_Random<br/>MSVC 8.0+"]
    
    C --> C1["WellRNG512<br/>Well512 constants"]
    C --> C2["Unknown_Random<br/>Generic LCG"]
    
    B1 --> D["Cryptographic Seeding"]
    B2 --> D
    B3 --> D
    C1 --> E["High-Quality Randomness"]
    C2 --> D
    
    D --> F["Key Generation"]
    E --> F
    F --> G["Nonce Creation"]
    F --> H["Salt Generation"]
```

**Random Number Generator Detection Categories**

The detection of PRNG implementations helps identify:
- Weak randomness sources that may compromise security
- Cryptographic key generation routines
- Session token creation mechanisms
- Nonce and salt generation functions

Sources: [findcrypt3.rules:1271-1532]()

Mathematical primitives detection provides the foundation for identifying cryptographic implementations in binary code. These low-level patterns often indicate the presence of more complex cryptographic algorithms and can guide further analysis of security-critical code sections.

---

# Page: Algorithm Constant Patterns

# Algorithm Constant Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.rules](findcrypt3.rules)

</details>



This document covers the YARA detection rules for well-known cryptographic algorithm constants including hash functions, symmetric ciphers, and stream ciphers. These rules identify specific byte patterns that represent mathematical constants, initialization vectors, S-boxes, and other fixed values used by cryptographic algorithms.

For detection of low-level mathematical constructs like big numbers and prime constants, see [Mathematical Primitives Detection](#4.1). For library-specific patterns, see [Cryptographic Library Detection](#4.3). For platform-specific API patterns, see [Platform and API Detection](#4.4).

## Hash Function Constants

Hash algorithms use well-defined initialization vectors and constants that serve as reliable signatures for identifying their implementations in binary code.

### MD5 Constants

The `MD5_Constants` rule detects the standard MD5 initialization constants and round constants used in MD5 implementations.

```mermaid
graph TD
    MD5["MD5_Constants Rule"] --> InitConsts["Initialization Constants"]
    MD5 --> RoundConsts["Round Constants"]
    
    InitConsts --> c0["67452301 (little endian)"]
    InitConsts --> c1["efcdab89"]
    InitConsts --> c2["98badcfe"] 
    InitConsts --> c3["10325476"]
    InitConsts --> c4["01234567 (big endian)"]
    InitConsts --> c5["89ABCDEF"]
    InitConsts --> c6["FEDCBA98"]
    InitConsts --> c7["76543210"]
    
    RoundConsts --> c8["F4D50d87 (Round 2)"]
    RoundConsts --> c9["78A46AD7"]
```

The rule requires 5 of these constants to match, providing reliable detection while allowing for partial implementations.

### SHA Family Constants

#### SHA1 Constants

The `SHA1_Constants` rule identifies SHA1 by its characteristic initialization values and includes an additional constant from the final round.

#### SHA256 Constants

The `SHA256_Constants` rule detects both little-endian and big-endian representations of SHA256 initialization constants:

```mermaid
graph LR
    SHA256["SHA256_Constants"] --> LE["Little Endian Constants"]
    SHA256 --> BE["Big Endian Constants"]
    
    LE --> le1["6A09E667"]
    LE --> le2["BB67AE85"]
    LE --> le_etc["... (6 more)"]
    
    BE --> be1["67E6096A"]
    BE --> be2["85AE67BB"] 
    BE --> be_etc["... (6 more)"]
```

#### SHA512 Constants

The `SHA512_Constants` rule covers both SHA384 and SHA512 implementations by detecting their shared round constants in both endian formats.

Sources: [findcrypt3.rules:262-409]()

## Symmetric Cipher Constants

Symmetric encryption algorithms contain distinctive constants including S-boxes, permutation tables, and key schedules that enable reliable identification.

### AES/Rijndael Constants

Multiple rules detect different representations of AES constants:

```mermaid
graph TD
    AES["AES Detection Rules"] --> RijnDael_AES["RijnDael_AES"]
    AES --> RijnDael_AES_CHAR["RijnDael_AES_CHAR"] 
    AES --> RijnDael_AES_LONG["RijnDael_AES_LONG"]
    AES --> RijnDael_AES_CHAR_inv["RijnDael_AES_CHAR_inv"]
    AES --> RijnDael_AES_LONG_inv["RijnDael_AES_LONG_inv"]
    AES --> RijnDael_AES_RCON["RijnDael_AES_RCON"]
    
    RijnDael_AES_CHAR --> SBox["S-box: 63 7C 77 7B F2 6B 6F C5..."]
    RijnDael_AES_CHAR_inv --> InvSBox["Inverse S-box patterns"]
    RijnDael_AES_RCON --> RoundConst["Round constants: 8D 01 02 04 08 10 20 40..."]
```

The rules target different data representations (char arrays, long arrays) and include both forward and inverse transformations used in AES encryption and decryption.

### Blowfish Constants

The `BLOWFISH_Constants` rule detects the P-array initialization constants used in Blowfish:

- Requires 6 of 12 possible constants for positive identification
- Covers both little-endian and big-endian representations
- Constants include values like `D1310BA6`, `A60B31D1`, `98DFB5AC`

### DES Constants

Multiple rules detect different DES components:

```mermaid
graph TD
    DES["DES Detection"] --> DES_Long["DES_Long"]
    DES --> DES_sbox["DES_sbox"] 
    DES --> DES_pbox_long["DES_pbox_long"]
    
    DES_Long --> LongConsts["Long format constants"]
    DES_sbox --> SBoxTable["S-box substitution table"]
    DES_pbox_long --> PBoxTable["P-box permutation table"]
```

### TEA Constants

TEA (Tiny Encryption Algorithm) uses distinctive constants:

- `TEAN` rule detects `2037EFC6`
- `TEA_DELTA` rules detect delta values `B9 79 37 9E` and `47 86 C8 61`
- `TEA_SUM` rule detects sum constant `90 9B 77 E3`

### RC6 Constants

The `RC6_Constants` rule identifies RC6 magic constants including `B7E15163` and `9E3779B9`.

Sources: [findcrypt3.rules:239-435](), [findcrypt3.rules:778-809](), [findcrypt3.rules:1048-1113](), [findcrypt3.rules:1487-1520]()

## Stream Cipher Constants

Stream ciphers use fixed constants for initialization and key schedule generation.

### Salsa20 Constants

The `salsa20` rule detects the fixed expansion string used in Salsa20 and ChaCha20:

```mermaid
graph LR
    Salsa20["salsa20 Rule"] --> ExpandString["'expand 32-byte k'"]
    ExpandString --> ChaCha20["Also detects ChaCha20"]
```

This ASCII string is a reliable signature for Salsa20/ChaCha20 implementations.

### Sosemanuk Constants

The `Sosemanuk` rule detects the large multiplication tables (`mul_a` and `mul_ia`) used in the Sosemanuk stream cipher:

- Detects both big-endian and little-endian representations
- Uses 1024-byte patterns for reliable identification
- Includes extensive commentary about performance considerations

Sources: [findcrypt3.rules:1534-1573]()

## Integrity Check Constants

### CRC Constants

Multiple CRC variants are detected through their characteristic polynomials and lookup tables:

```mermaid
graph TD
    CRC["CRC Detection"] --> CRC32["CRC32 Family"]
    CRC --> CRC16["CRC16"]
    
    CRC32 --> CRC32_poly["CRC32_poly_Constant: 2083B8ED"]
    CRC32 --> CRC32c_poly["CRC32c_poly_Constant: 783BF682"] 
    CRC32 --> CRC32b_poly["CRC32b_poly_Constant: B71DC104"]
    CRC32 --> CRC32_table["CRC32_table: Lookup table"]
    CRC32 --> CRC32_table_lookup["CRC32_table_lookup: Implementation code"]
    
    CRC16 --> CRC16_table["CRC16_table: 16-bit lookup table"]
```

The rules detect both polynomial constants and precomputed lookup tables used for efficient CRC calculation.

Sources: [findcrypt3.rules:126-196]()

## Encoding Constants

### Base64 Table

The `BASE64_table` rule detects the standard Base64 character encoding table:

```
41 42 43 44 45 46 47 48 49 4A 4B 4C 4D 4E 4F 50 
51 52 53 54 55 56 57 58 59 5A 61 62 63 64 65 66 
67 68 69 6A 6B 6C 6D 6E 6F 70 71 72 73 74 75 76 
77 78 79 7A 30 31 32 33 34 35 36 37 38 39 2B 2F
```

This represents the ASCII string "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/".

Sources: [findcrypt3.rules:1259-1269]()

## Algorithm Detection Process

The following diagram shows how algorithm constant detection integrates with the overall findcrypt-yara detection pipeline:

```mermaid
graph TB
    Memory["Binary Memory Segments"] --> YARAEngine["YARA Pattern Matching Engine"]
    
    YARAEngine --> HashRules["Hash Function Rules"]
    YARAEngine --> CipherRules["Symmetric Cipher Rules"] 
    YARAEngine --> StreamRules["Stream Cipher Rules"]
    YARAEngine --> IntegrityRules["Integrity Check Rules"]
    YARAEngine --> EncodingRules["Encoding Rules"]
    
    HashRules --> HashMatches["MD5_Constants, SHA1_Constants, SHA256_Constants, etc."]
    CipherRules --> CipherMatches["BLOWFISH_Constants, RijnDael_AES, DES_Long, etc."]
    StreamRules --> StreamMatches["salsa20, Sosemanuk"]
    IntegrityRules --> IntegrityMatches["CRC32_poly_Constant, CRC32_table, etc."]
    EncodingRules --> EncodingMatches["BASE64_table"]
    
    HashMatches --> Results["Algorithm Identification Results"]
    CipherMatches --> Results
    StreamMatches --> Results
    IntegrityMatches --> Results
    EncodingMatches --> Results
    
    Results --> UserInterface["IDA Pro Results Display"]
```

Each rule in the algorithm constants category serves as a fingerprint for identifying specific cryptographic implementations, enabling reverse engineers to quickly locate and analyze cryptographic code in binary files.

Sources: [findcrypt3.rules:1-1574]()

---

# Page: Cryptographic Library Detection

# Cryptographic Library Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.rules](findcrypt3.rules)

</details>



This page documents the library-specific detection rules within the findcrypt-yara plugin, focusing on identifying cryptographic implementations from well-known libraries and frameworks. These rules target compiled library code patterns, function signatures, and library-specific constants that indicate the presence of cryptographic libraries in analyzed binaries.

For mathematical primitives like big numbers and prime constants, see [Mathematical Primitives Detection](#4.1). For algorithm-specific constants like hash initialization vectors, see [Algorithm Constant Patterns](#4.2). For platform-specific APIs and compiler patterns, see [Platform and API Detection](#4.4).

## Library Detection Categories

The cryptographic library detection system targets several major categories of cryptographic libraries commonly found in compiled binaries:

```mermaid
graph TB
    A["findcrypt3.rules"] --> B["Mathematical Libraries"]
    A --> C["Cryptographic Frameworks"]
    A --> D["RSA Implementations"]
    A --> E["Legacy Libraries"]
    
    B --> B1["Miracl Library"]
    B --> B2["BigDig Library"]
    B --> B3["FGint Library"]
    
    C --> C1["Crypto++ Library"]
    C --> C2["OpenSSL Library"]
    C --> C3["LockBox Library"]
    
    D --> D1["RsaRef2 Library"]
    D --> D2["RsaEuro Library"]
    
    E --> E1["DCP Libraries"]
    E --> E2["Delphi Libraries"]
```

Sources: [findcrypt3.rules:459-1564]()

## Miracl Library Detection

### Detection Overview

The Miracl library detection focuses on identifying the MIRACL (Multiprecision Integer and Rational Arithmetic Cryptographic Library) which is commonly used for implementing public key cryptography algorithms.

```mermaid
graph LR
    A["Miracl Detection"] --> B["miracl_powmod"]
    A --> C["miracl_crt"]
    A --> D["Miracl_Big_constructor"]
    A --> E["Miracl_mirvar"]
    A --> F["Miracl_mirsys_init"]
    
    B --> B1["Power Modulo Operations"]
    C --> C1["Chinese Remainder Theorem"]
    D --> D1["Big Number Constructor"]
    E --> E1["Variable Initialization"]
    F --> F1["System Initialization"]
```

### Key Detection Rules

The Miracl detection system identifies several critical function patterns:

| Rule Name | Purpose | Detection Method |
|-----------|---------|------------------|
| `Miracl_powmod` | Power modulo operations | Binary pattern matching |
| `Miracl_crt` | Chinese remainder theorem | Function signature detection |
| `Miracl_Big_constructor` | Big number object creation | Constructor pattern |
| `Miracl_mirvar` | Variable initialization | Initialization sequence |
| `Miracl_mirsys_init` | System initialization | Setup function pattern |

Sources: [findcrypt3.rules:459-477](), [findcrypt3.rules:469-477](), [findcrypt3.rules:1205-1213](), [findcrypt3.rules:1215-1225](), [findcrypt3.rules:1227-1235]()

## Crypto++ Library Detection

### Framework Architecture

Crypto++ is a comprehensive C++ cryptographic library that provides template-based implementations of various cryptographic algorithms.

```mermaid
graph TB
    A["CryptoPP Detection"] --> B["CryptoPP_a_exp_b_mod_c"]
    A --> C["CryptoPP_modulo"]
    A --> D["CryptoPP_ApplyFunction"]
    A --> E["CryptoPP_RsaFunction"]
    A --> F["CryptoPP_Integer_constructor"]
    
    B --> B1["Modular Exponentiation"]
    C --> C1["Modulo Operations"]
    D --> D1["Function Application"]
    E --> E1["RSA Operations"]
    F --> F1["Integer Object Creation"]
```

### Template Pattern Detection

The Crypto++ library uses extensive template metaprogramming, which creates specific binary patterns when compiled. The detection rules target these compiled template instantiations.

Sources: [findcrypt3.rules:479-489](), [findcrypt3.rules:491-502](), [findcrypt3.rules:1012-1021](), [findcrypt3.rules:1023-1033](), [findcrypt3.rules:1035-1046]()

## OpenSSL Library Detection

### BN (Big Number) Operations

OpenSSL's big number library provides the foundation for most cryptographic operations. The detection system identifies key BN functions:

```mermaid
graph LR
    A["OpenSSL BN Detection"] --> B["BN_mod_exp2_mont"]
    A --> C["BN_mod_exp_mont"]
    A --> D["BN_mod_exp_recp"]
    A --> E["BN_mod_exp_simple"]
    A --> F["BN_mod_exp_inverse"]
    
    B --> B1["Montgomery Ladder"]
    C --> C1["Montgomery Reduction"]
    D --> D1["Reciprocal Method"]
    E --> E1["Simple Exponentiation"]
    F --> F1["Modular Inverse"]
```

### DSA Detection

The Digital Signature Algorithm implementation in OpenSSL is detected through specific string patterns and function signatures.

Sources: [findcrypt3.rules:811-819](), [findcrypt3.rules:821-829](), [findcrypt3.rules:831-839](), [findcrypt3.rules:841-849](), [findcrypt3.rules:851-859](), [findcrypt3.rules:861-879]()

## FGint Library Detection

### RSA and ECC Operations

FGint is a library specialized for RSA, DSA, and elliptic curve cryptography implementations.

```mermaid
graph TB
    A["FGint Detection"] --> B["RSA Operations"]
    A --> C["DSA Operations"]
    A --> D["ECC Operations"]
    A --> E["Utility Functions"]
    
    B --> B1["FGint_RSAEncrypt"]
    B --> B2["FGint_RsaDecrypt"]
    B --> B3["FGint_RSAVerify"]
    B --> B4["FGint_RsaSign"]
    
    C --> C1["FGint_DSAPrimeSearch"]
    C --> C2["FGint_DSASign"]
    C --> C3["FGint_DSAVerify"]
    
    D --> D1["FGint_ECElGamalEncrypt"]
    D --> D2["FGint_ECAddPoints"]
    D --> D3["FGint_ECPointKMultiple"]
    
    E --> E1["FGint_MontgomeryModExp"]
    E --> E2["FGint_FGIntModExp"]
    E --> E3["FGint_Base10StringToGInt"]
```

### Number System Conversions

FGint provides extensive support for different number base conversions, which are detected through specific function patterns.

Sources: [findcrypt3.rules:504-517](), [findcrypt3.rules:519-528](), [findcrypt3.rules:649-658](), [findcrypt3.rules:660-668](), [findcrypt3.rules:670-678](), [findcrypt3.rules:741-751](), [findcrypt3.rules:753-763](), [findcrypt3.rules:765-775](), [findcrypt3.rules:881-889]()

## BigDig Library Detection

### Modular Arithmetic Operations

BigDig is a library focused on big integer arithmetic operations, particularly modular arithmetic used in cryptographic algorithms.

| Function | Purpose | Detection Pattern |
|----------|---------|-------------------|
| `BigDig_bpInit` | Initialize big integer | Memory allocation pattern |
| `BigDig_mpModExp` | Modular exponentiation | Algorithm-specific loop |
| `BigDig_mpModInv` | Modular inverse | Extended Euclidean algorithm |
| `BigDig_mpModMult` | Modular multiplication | Montgomery multiplication |
| `BigDig_spModExpB` | Single precision mod exp | Optimized variant |

Sources: [findcrypt3.rules:932-940](), [findcrypt3.rules:942-950](), [findcrypt3.rules:952-960](), [findcrypt3.rules:962-970](), [findcrypt3.rules:982-990]()

## RsaRef2 and RsaEuro Detection

### RSA Reference Implementations

These libraries represent reference implementations of RSA cryptography, commonly used in legacy systems.

```mermaid
graph LR
    A["RSA Reference Libs"] --> B["RsaRef2"]
    A --> C["RsaEuro"]
    
    B --> B1["NN_modExp"]
    B --> B2["NN_modInv"]
    B --> B3["NN_modMult"]
    B --> B4["RsaPrivateDecrypt"]
    B --> B5["RsaPublicEncrypt"]
    
    C --> C1["NN_modInv"]
    C --> C2["NN_modMult"]
```

### Legacy Compatibility

These detection rules ensure compatibility with older RSA implementations that may still be present in legacy systems or backwards-compatible code.

Sources: [findcrypt3.rules:1115-1123](), [findcrypt3.rules:1125-1133](), [findcrypt3.rules:1135-1143](), [findcrypt3.rules:1185-1193](), [findcrypt3.rules:1195-1203]()

## LockBox Library Detection

### Delphi Cryptographic Framework

LockBox is a Delphi/Pascal cryptographic library that provides RSA encryption capabilities.

```mermaid
graph TB
    A["LockBox Detection"] --> B["LockBox_RsaEncryptFile"]
    A --> C["LockBox_DecryptRsaEx"]
    A --> D["LockBox_EncryptRsaEx"]
    A --> E["LockBox_TlbRsaKey"]
    
    B --> B1["File Encryption"]
    C --> C1["Extended Decryption"]
    D --> D1["Extended Encryption"]
    E --> E1["Key Management"]
```

### Pascal/Delphi Integration

The LockBox detection patterns account for Delphi's specific calling conventions and memory management patterns.

Sources: [findcrypt3.rules:892-900](), [findcrypt3.rules:902-910](), [findcrypt3.rules:912-920](), [findcrypt3.rules:922-930]()

## Detection Engine Integration

### Rule Processing Pipeline

The library detection rules integrate with the main YARA engine through the following processing pipeline:

```mermaid
graph TD
    A["Binary Analysis"] --> B["YARA Rule Matching"]
    B --> C["Library Pattern Detection"]
    C --> D["Function Signature Analysis"]
    D --> E["Symbol Resolution"]
    E --> F["Library Classification"]
    
    F --> G["Miracl Functions"]
    F --> H["Crypto++ Templates"]
    F --> I["OpenSSL BN Operations"]
    F --> J["Legacy RSA Implementations"]
```

### Match Prioritization

The detection system prioritizes matches based on library prevalence and confidence levels, with modern libraries like OpenSSL and Crypto++ receiving higher priority than legacy implementations.

Sources: [findcrypt3.rules:1-1564]()

---

# Page: Platform and API Detection

# Platform and API Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.rules](findcrypt3.rules)

</details>



This page documents the YARA rules that detect platform-specific cryptographic implementations and API usage patterns. These rules target operating system APIs, compiler-specific runtime libraries, and platform-dependent cryptographic frameworks rather than pure algorithmic constants.

For detection of cryptographic library functions, see [Cryptographic Library Detection](#4.3). For mathematical primitives and algorithm constants, see [Mathematical Primitives Detection](#4.1) and [Algorithm Constant Patterns](#4.2).

## Windows Cryptographic APIs

The plugin detects usage of Windows-specific cryptographic APIs through function name and DLL import patterns. These detections identify binaries that leverage the Windows Cryptographic API (CryptoAPI) rather than implementing cryptography from scratch.

```mermaid
graph TB
    subgraph "Windows Crypto API Detection"
        A["Advapi_Hash_API"] --> B["advapi32.dll"]
        A --> C["CryptCreateHash"]
        A --> D["CryptHashData"] 
        A --> E["CryptAcquireContext"]
        
        F["Crypt32_CryptBinaryToString_API"] --> G["crypt32.dll"]
        F --> H["CryptBinaryToStringA"]
        
        I["MD5_API"] --> J["advapi32.dll / cryptdll.dll"]
        I --> K["MD5Init"]
        I --> L["MD5Update"]
        I --> M["MD5Final"]
    end
    
    B --> N["Windows CryptoAPI Detection"]
    G --> N
    J --> N
```

**Sources:** [findcrypt3.rules:100-124](), [findcrypt3.rules:285-298]()

### API Function Patterns

| Rule Name | Target DLL | Required Functions | Detection Logic |
|-----------|------------|-------------------|-----------------|
| `Advapi_Hash_API` | advapi32.dll | CryptCreateHash, CryptHashData, CryptAcquireContext | All hash functions must be present |
| `Crypt32_CryptBinaryToString_API` | crypt32.dll | CryptBinaryToStringA | Base64/hex encoding detection |
| `MD5_API` | advapi32.dll or cryptdll.dll | MD5Init, MD5Update, MD5Final | Complete MD5 API usage |

The `Advapi_Hash_API` rule requires all three core hashing functions to be present, indicating a complete implementation rather than just isolated function calls.

**Sources:** [findcrypt3.rules:100-124](), [findcrypt3.rules:285-298]()

## Delphi Cryptographic Framework

Delphi applications utilize both runtime library functions and the DCP (Delphi Crypto Package) for cryptographic operations. The detection covers both general Delphi runtime patterns and specific cryptographic implementations.

```mermaid
graph TB
    subgraph "Delphi Runtime Functions"
        A["Delphi_Random"] --> AA["Random Number Generation"]
        B["Delphi_RandomRange"] --> AA
        C["Delphi_FormShow"] --> BB["UI Framework"]
        D["Delphi_CompareCall"] --> CC["String Operations"]
        E["Delphi_Copy"] --> CC
        F["Delphi_IntToStr"] --> DD["Type Conversion"]
        G["Delphi_StrToInt"] --> DD
        H["Delphi_DecodeDate"] --> EE["Date/Time Functions"]
    end
    
    subgraph "DCP Crypto Package"
        I["DCP_RIJNDAEL_Init"] --> FF["AES Implementation"]
        J["DCP_RIJNDAEL_EncryptECB"] --> FF
        K["DCP_BLOWFISH_Init"] --> GG["Blowfish Implementation"]
        L["DCP_BLOWFISH_EncryptCBC"] --> GG
        M["DCP_DES_Init"] --> HH["DES Implementation"]
        N["DCP_DES_EncryptECB"] --> HH
    end
```

**Sources:** [findcrypt3.rules:1271-1485]()

### DCP Implementation Detection

The Delphi Crypto Package (DCP) provides object-oriented wrappers around cryptographic algorithms. Each algorithm follows a consistent pattern of initialization and encryption/decryption methods:

| Algorithm | Initialization Rule | Encryption Rule | Key Features |
|-----------|-------------------|-----------------|--------------|
| AES/Rijndael | `DCP_RIJNDAEL_Init` | `DCP_RIJNDAEL_EncryptECB` | Key expansion and S-box usage |
| Blowfish | `DCP_BLOWFISH_Init` | `DCP_BLOWFISH_EncryptCBC` | P-array and S-box initialization |
| DES | `DCP_DES_Init` | `DCP_DES_EncryptECB` | Key schedule generation |

The initialization rules detect the setup of algorithm-specific data structures, while the encryption rules identify the core transformation loops.

**Sources:** [findcrypt3.rules:1418-1485]()

## Visual C++ Runtime Detection

Visual C++ applications use compiler-specific random number generators with distinct implementation patterns across different compiler versions.

```mermaid
graph LR
    A["VC Runtime Detection"] --> B["VC6_Random"]
    A --> C["VC8_Random"]
    A --> D["Unknown_Random"]
    
    B --> E["Visual C++ 6.0<br/>Linear Congruential Generator"]
    C --> F["Visual C++ 8.0+<br/>Thread-safe RNG"]
    D --> G["Generic Pattern<br/>Similar Algorithm"]
    
    E --> H["Constants: 0x000343FD, 0x00269EC3"]
    F --> I["Thread Local Storage Access"]
    G --> J["Standard LCG Pattern"]
```

**Sources:** [findcrypt3.rules:1384-1416]()

### Compiler Version Identification

The different Visual C++ versions use distinct random number generation implementations:

- **VC6_Random**: Uses a simple global variable with linear congruential generator constants
- **VC8_Random**: Employs thread-local storage for thread-safe random number generation
- **Unknown_Random**: Catches similar patterns that may be from other compilers or custom implementations

The detection of these patterns helps identify not only the presence of random number generation but also the development environment used.

**Sources:** [findcrypt3.rules:1395-1416]()

## OpenSSL DSA Method Detection

OpenSSL's DSA implementation is detected through a combination of method structure names and function pointers that form the DSA method table.

```mermaid
graph TB
    subgraph "OpenSSL DSA Detection"
        A["OpenSSL_DSA"] --> B["bignum_data"]
        A --> C["DSA_METHOD"]
        A --> D["PDSA"]
        A --> E["dsa_mod_exp"]
        A --> F["bn_mod_exp"]
        A --> G["dsa_do_verify"]
        A --> H["dsa_sign_setup"]
        A --> I["dsa_do_sign"]
        A --> J["dsa_paramgen"]
        A --> K["BN_MONT_CTX"]
    end
    
    L["Requires 7 of 10 strings"] --> A
    M["OpenSSL DSA Implementation"] --> A
```

The rule requires at least 7 out of 10 specific strings to be present, indicating a comprehensive DSA implementation rather than partial or custom implementations.

**Sources:** [findcrypt3.rules:861-879]()

## Detection Integration Workflow

The platform and API detection rules integrate into the overall findcrypt workflow by identifying the source and nature of cryptographic implementations:

```mermaid
flowchart TD
    A["Binary Analysis"] --> B["String Extraction"]
    B --> C["Platform API Detection"]
    
    C --> D["Windows CryptoAPI?"]
    C --> E["Delphi Runtime?"]
    C --> F["VC++ Runtime?"]
    C --> G["OpenSSL Methods?"]
    
    D --> H["Native Windows Crypto"]
    E --> I["Delphi Application"]
    F --> J["MSVC Compiled Binary"]
    G --> K["OpenSSL Linked Binary"]
    
    H --> L["CryptoAPI Function Analysis"]
    I --> M["DCP Algorithm Identification"]
    J --> N["Runtime Library Analysis"]
    K --> O["OpenSSL Structure Analysis"]
```

This detection hierarchy helps analysts understand not just what cryptographic algorithms are present, but how they are implemented and what development frameworks were used.

**Sources:** [findcrypt3.rules:100-879](), [findcrypt3.rules:1271-1485]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)
- [screen.png](screen.png)

</details>



This document provides comprehensive guidance for using the findcrypt-yara plugin in IDA Pro to detect cryptographic constants, algorithms, and library implementations in binary files. The guide covers basic operations, result interpretation, and customization options.

For installation and setup procedures, see [Installation and Setup](#2). For detailed information about the detection rules and patterns, see [Cryptographic Detection Rules](#4). For development and contribution guidelines, see [Development and Contribution](#6).

## Purpose and Scope

The findcrypt-yara plugin enables reverse engineers to automatically identify cryptographic implementations in binary files by scanning memory segments for known patterns, constants, and API signatures. The plugin integrates seamlessly with IDA Pro's workflow, providing both automated detection and manual navigation capabilities.

## Plugin Integration Overview

The plugin integrates with IDA Pro through multiple entry points and provides a streamlined user experience:

### User Interaction Flow

```mermaid
graph TD
    A["User loads binary in IDA Pro"] --> B["Plugin auto-initializes"]
    B --> C["Menu item added to Search menu"]
    B --> D["Hotkey Ctrl-Alt-F registered"]
    B --> E["User directory created"]
    
    C --> F["User clicks 'Find crypto constants'"]
    D --> F
    
    F --> G["Findcrypt_Plugin_t.search()"]
    G --> H["_get_memory() extracts segments"]
    G --> I["get_rules_files() loads YARA rules"]
    
    H --> J["yarasearch() performs matching"]
    I --> J
    
    J --> K["YaraSearchResultChooser displays results"]
    K --> L["User selects result row"]
    L --> M["idc.jumpto() navigates to address"]
    
    J --> N["idaapi.set_name() creates symbols"]
    N --> O["IDA Pro database updated"]
    
    style G fill:#e1f5fe
    style J fill:#fff3e0
    style K fill:#e8f5e8
```

Sources: [findcrypt3.py:113-232]()

### Core Plugin Components and User Interface

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["Search Menu Item<br/>('Find crypto constants')"]
        B["Keyboard Shortcut<br/>(Ctrl-Alt-F)"]
        C["YaraSearchResultChooser<br/>(Results Dialog)"]
    end
    
    subgraph "Plugin Controller"
        D["Findcrypt_Plugin_t"]
        E["Searcher.activate()"]
        F["search() method"]
    end
    
    subgraph "Core Processing"
        G["_get_memory()<br/>(Extract binary segments)"]
        H["get_rules_files()<br/>(Load YARA patterns)"]
        I["yarasearch()<br/>(Pattern matching)"]
        J["toVirtualAddress()<br/>(Address translation)"]
    end
    
    subgraph "Output Integration"
        K["idaapi.set_name()<br/>(Create symbol names)"]
        L["idc.jumpto()<br/>(Navigate to location)"]
        M["IDA Pro Database<br/>(Updated with findings)"]
    end
    
    A --> E
    B --> E
    E --> F
    F --> G
    F --> H
    G --> I
    H --> I
    I --> J
    I --> C
    J --> K
    C --> L
    K --> M
    L --> M
    
    style D fill:#e1f5fe
    style C fill:#fff3e0
    style I fill:#e8f5e8
```

Sources: [findcrypt3.py:58-61](), [findcrypt3.py:70-108](), [findcrypt3.py:178-184](), [findcrypt3.py:185-212]()

## Basic Operation Workflow

### Triggering a Search

The plugin provides two methods to initiate cryptographic pattern detection:

| Method | Access Path | Function Called |
|--------|-------------|-----------------|
| Keyboard Shortcut | `Ctrl-Alt-F` | [findcrypt3.py:117]() |
| Menu Item | `Search → Find crypto constants` | [findcrypt3.py:139]() |

Both methods invoke the same `search()` method in the `Findcrypt_Plugin_t` class.

### Search Process and Data Flow

```mermaid
graph TD
    A["search() initiated"] --> B["_get_memory()"]
    B --> C["Extract all IDA segments<br/>idautils.Segments()"]
    C --> D["Concatenate segment bytes<br/>ida_bytes.get_bytes()"]
    D --> E["Build offset mapping<br/>[(start, start_len, end_len)]"]
    
    A --> F["get_rules_files()"]
    F --> G["Load global rules<br/>findcrypt3.rules"]
    F --> H["Load user rules<br/>user_directory/*.rules"]
    
    E --> I["yara.compile(filepaths=rules)"]
    G --> I
    H --> I
    
    I --> J["rules.match(data=memory)"]
    J --> K["yarasearch() processes matches"]
    K --> L["toVirtualAddress() converts offsets"]
    K --> M["idaapi.set_name() creates symbols"]
    K --> N["YaraSearchResultChooser() displays results"]
    
    style B fill:#e1f5fe
    style I fill:#fff3e0
    style K fill:#e8f5e8
```

Sources: [findcrypt3.py:178-184](), [findcrypt3.py:214-224](), [findcrypt3.py:170-175](), [findcrypt3.py:185-212]()

## Rule File Management

The plugin operates with a two-tier rule system:

### Rule File Locations

| Rule Type | Location | Variable Reference |
|-----------|----------|-------------------|
| Global Rules | Plugin directory: `findcrypt3.rules` | `YARARULES_CFGFILE` [findcrypt3.py:14]() |
| User Rules | Platform-specific directory: `*.rules` | `self.user_directory` [findcrypt3.py:131]() |

### User Directory Structure

The plugin automatically creates a user directory for custom rules:

```mermaid
graph TB
    A["ida_diskio.get_user_idadir()"] --> B["User IDA directory"]
    B --> C["plugins/ subdirectory"]
    C --> D["findcrypt-yara/ subdirectory"]
    D --> E["*.rules files<br/>(User-defined patterns)"]
    
    F["get_user_directory()"] --> G["os.makedirs(res_dir, 0o755)"]
    G --> D
    
    style D fill:#e1f5fe
    style E fill:#fff3e0
```

**Platform-specific paths:**
- Linux/macOS: `$HOME/.idapro/plugins/findcrypt-yara/*.rules`
- Windows: `%APPDATA%\Roaming\Hex-Rays\IDA Pro\plugins\findcrypt-yara\*.rules`

Sources: [findcrypt3.py:161-167](), [README.md:13-15]()

## Results Interpretation

### Result Display Structure

The `YaraSearchResultChooser` presents detection results in a tabular format:

| Column | Data Type | Source | Purpose |
|--------|-----------|--------|---------|
| Address | `CHCOL_HEX` | `toVirtualAddress()` | Virtual address in IDA Pro |
| Rules file | `CHCOL_PLAIN` | `match.namespace` | Source rule file name |
| Name | `CHCOL_PLAIN` | `match.rule + address` | Generated symbol name |
| String | `CHCOL_PLAIN` | `string.identifier` | YARA rule string identifier |
| Value | `CHCOL_PLAIN` | `repr(matched_data)` | Human-readable matched bytes |
| Hex | `CHCOL_PLAIN` | `matched_data.hex()` | Hexadecimal representation |

Sources: [findcrypt3.py:70-86](), [findcrypt3.py:198-210]()

### Symbol Naming Convention

The plugin automatically creates symbol names using the pattern:
```
{rule_name}_{virtual_address_hex}
```

For API-related detections (rules ending with `_API`), additional string data is appended when available.

Sources: [findcrypt3.py:193-197](), [findcrypt3.py:206-209]()

## Navigation and Integration

### Result Navigation

Selecting any row in the results dialog triggers navigation to the corresponding address:

```mermaid
graph LR
    A["User clicks result row"] --> B["OnSelectLine(n)"]
    B --> C["idc.jumpto(items[n][0])"]
    C --> D["IDA Pro disassembly view<br/>navigates to address"]
    
    style B fill:#e1f5fe
    style C fill:#fff3e0
```

Sources: [findcrypt3.py:94-96]()

### Database Integration

The plugin modifies the IDA Pro database by:
1. Creating named locations for detected patterns
2. Enabling cross-references to cryptographic constants
3. Facilitating code analysis through improved symbol information

## Advanced Usage Topics

For detailed coverage of advanced topics, refer to the following specialized sections:

- **[Basic Usage and Operations](#5.1)** - Step-by-step operational procedures and common workflows
- **[Custom Rule Development](#5.2)** - Creating and managing custom YARA detection rules  
- **[Results Analysis and Navigation](#5.3)** - Advanced result interpretation and analysis techniques

Sources: [findcrypt3.py:1-233](), [README.md:1-16]()

---

# Page: Basic Usage and Operations

# Basic Usage and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)
- [screen.png](screen.png)

</details>



This document covers the essential day-to-day operations for using the findcrypt-yara plugin, from initiating searches to interpreting and navigating results. This focuses on the practical aspects of operating the plugin within IDA Pro's environment.

For information about setting up custom rules, see [Custom Rule Development](#5.2). For detailed analysis of detection results and their cryptographic significance, see [Results Analysis and Navigation](#5.3).

## Starting a Cryptographic Search

The plugin provides two primary methods for initiating a search within IDA Pro:

### Hotkey Activation
Press `Ctrl-Alt-F` from anywhere within IDA Pro's disassembly view to trigger an immediate search. This hotkey is registered during plugin initialization in [findcrypt3.py:117]().

### Menu Access
Navigate to **Search → Find crypto constants** in IDA Pro's main menu. This menu item is automatically added during plugin initialization via [findcrypt3.py:139]().

### Search Operation Flow

```mermaid
flowchart TD
    A["User Input"] --> B["Searcher.activate()"]
    B --> C["Findcrypt_Plugin_t.search()"]
    C --> D["_get_memory()"]
    C --> E["get_rules_files()"]
    D --> F["Extract Binary Segments"]
    E --> G["Load Global Rules"]
    E --> H["Load User Rules"]
    F --> I["memory + offsets"]
    G --> J["yara.compile()"]
    H --> J
    I --> K["yarasearch()"]
    J --> K
    K --> L["YaraSearchResultChooser"]
    L --> M["Display Results Dialog"]
```

**Sources:** [findcrypt3.py:58-61](), [findcrypt3.py:178-183]()

## Understanding the Search Process

The plugin executes a systematic process to scan the loaded binary for cryptographic patterns:

### Memory Extraction Process
The `_get_memory()` method extracts all loaded segments from IDA's database and creates a continuous memory buffer for YARA processing. This includes:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Segment Enumeration | `idautils.Segments()` | Identify all loaded segments |
| Memory Extraction | `ida_bytes.get_bytes()` | Extract raw bytes from each segment |
| Offset Mapping | Segment tracking | Maintain virtual address mappings |

### Rule Loading Mechanism
The `get_rules_files()` method loads YARA rules from two sources:

```mermaid
flowchart LR
    A["get_rules_files()"] --> B["Global Rules"]
    A --> C["User Rules"]
    B --> D["findcrypt3.rules"]
    C --> E["User Directory"]
    E --> F["*.rules files"]
    D --> G["yara.compile()"]
    F --> G
    G --> H["Compiled Ruleset"]
```

**Sources:** [findcrypt3.py:170-175](), [findcrypt3.py:214-224]()

## Search Results Interface

### YaraSearchResultChooser Dialog
Results are displayed in a structured table format through the `YaraSearchResultChooser` class, which extends IDA Pro's standard chooser interface:

| Column | Type | Content | Width |
|--------|------|---------|-------|
| Address | Hex | Virtual address of match | 10 |
| Rules file | Plain | Source rule file name | 12 |
| Name | Plain | Generated symbol name | 25 |
| String | Plain | YARA string identifier | 25 |
| Value | Plain | Matched data representation | 40 |
| Hex | Plain | Hexadecimal dump of matched bytes | 45 |

### Result Navigation
Clicking any row in the results table automatically navigates IDA Pro's disassembly view to the corresponding virtual address via `idc.jumpto()` in [findcrypt3.py:96]().

**Sources:** [findcrypt3.py:70-108]()

## Automatic Symbol Naming

During the search process, the plugin automatically creates meaningful symbol names for detected cryptographic constants using the `idaapi.set_name()` function:

### Symbol Name Format
- **Pattern**: `{rule_name}_{virtual_address_hex}`
- **Example**: `CRC32_Polynomial_401000`
- **API Functions**: Special handling appends extracted string data for API-related detections

### Name Generation Process

```mermaid
flowchart TD
    A["YARA Match"] --> B["Extract Rule Name"]
    B --> C{"Rule ends with '_API'?"}
    C -->|Yes| D["Append String Data"]
    C -->|No| E["Use Rule Name"]
    D --> F["Generate Hex Address"]
    E --> F
    F --> G["Combine: name_address"]
    G --> H["idaapi.set_name()"]
    H --> I["Symbol Created in IDA"]
```

**Sources:** [findcrypt3.py:193-209]()

## Address Translation System

The plugin maintains a mapping between YARA's linear memory model and IDA Pro's segmented virtual addressing through the `toVirtualAddress()` method:

### Translation Process
1. **Linear Offset**: YARA reports matches as offsets in the continuous memory buffer
2. **Segment Lookup**: Plugin determines which segment contains the offset
3. **Virtual Address**: Calculates the corresponding virtual address in IDA's address space

### Address Mapping Structure
```mermaid
flowchart LR
    A["Linear Memory"] --> B["Offset Calculation"]
    B --> C["Segment Boundaries"]
    C --> D["Virtual Address"]
    D --> E["IDA Navigation"]
    
    F["segments[0]"] --> G["start_va, start_offset, end_offset"]
    F --> H["segments[1]"]
    F --> I["segments[n]"]
```

**Sources:** [findcrypt3.py:153-158]()

## Plugin Lifecycle Operations

### Initialization Sequence
The plugin follows IDA Pro's standard plugin lifecycle with these key initialization steps:

1. **Registration**: Menu handlers and hotkeys are registered
2. **Directory Setup**: User rule directory is created if it doesn't exist
3. **Action Registration**: Search functionality is attached to IDA's menu system
4. **Status Output**: Configuration information is printed to IDA's output window

### Runtime State Management
The plugin maintains minimal runtime state, with the global `p_initialized` flag preventing duplicate initialization during IDA Pro's plugin loading process.

**Sources:** [findcrypt3.py:120-147](), [findcrypt3.py:161-167]()

## Error Handling and Compatibility

### YARA Integration
The plugin includes fallback mechanisms for environments where advanced menu integration may not be available, using try-catch blocks around menu registration code in [findcrypt3.py:63-64]().

### Memory Access Safety
All memory extraction operations use IDA Pro's official APIs (`ida_bytes.get_bytes()`) to ensure safe access to the loaded binary data without causing memory access violations.

**Sources:** [findcrypt3.py:124-127](), [findcrypt3.py:214-224]()

---

# Page: Custom Rule Development

# Custom Rule Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.rules](findcrypt3.rules)

</details>



This page provides comprehensive guidance for creating custom YARA rules to extend the findcrypt-yara plugin's cryptographic detection capabilities. It covers rule structure, development workflows, best practices, and integration with the plugin system.

For information about interpreting and navigating existing detection results, see [Results Analysis and Navigation](#5.3). For basic plugin usage, see [Basic Usage and Operations](#5.1).

## Rule Development Architecture

The custom rule development system follows a structured approach that integrates seamlessly with the plugin's core detection engine.

### Rule Processing Pipeline

```mermaid
graph TD
    A["User Creates Rule"] --> B["Rule Validation"]
    B --> C["Rule Compilation"]
    C --> D["Integration with Core Rules"]
    D --> E["Pattern Matching Engine"]
    E --> F["Detection Results"]
    
    G["findcrypt3.rules"] --> D
    H["User Rule Directory"] --> D
    
    I[".idapro/plugins/findcrypt-yara/*.rules"] --> H
    J["%APPDATA%/Hex-Rays/IDA Pro/plugin/findcrypt-yara/*.rules"] --> H
    
    style A fill:#e1f5fe
    style D fill:#fff3e0
    style E fill:#e8f5e8
```

Sources: [README.md:11-16](), [findcrypt3.rules:1-1574]()

### File System Organization

```mermaid
graph TB
    A["findcrypt-yara Plugin"] --> B["Core Rules"]
    A --> C["User Rules"]
    
    B --> D["findcrypt3.rules"]
    
    C --> E["Linux/MacOS Path"]
    C --> F["Windows Path"]
    
    E --> G["$HOME/.idapro/plugins/findcrypt-yara/*.rules"]
    F --> H["%APPDATA%/Roaming/Hex-Rays/IDA Pro/plugin/findcrypt-yara/*.rules"]
    
    I["Rule Categories"] --> J["Mathematical Primitives"]
    I --> K["Algorithm Constants"]
    I --> L["Library Functions"]
    I --> M["API Calls"]
    I --> N["Platform Specific"]
    
    style D fill:#fff3e0
    style G fill:#e8f5e8
    style H fill:#e8f5e8
```

Sources: [README.md:13-15]()

## YARA Rule Structure

### Standard Rule Template

All YARA rules follow a consistent structure with four main components:

```mermaid
graph LR
    A["YARA Rule"] --> B["Rule Declaration"]
    A --> C["Meta Section"]
    A --> D["Strings Section"]
    A --> E["Condition Section"]
    
    B --> B1["rule RuleName"]
    C --> C1["author"]
    C --> C2["description"]
    C --> C3["date"]
    C --> C4["version"]
    
    D --> D1["Hex Patterns"]
    D --> D2["ASCII Strings"]
    D --> D3["Regular Expressions"]
    
    E --> E1["Pattern Matching Logic"]
    E --> E2["Boolean Expressions"]
    
    style A fill:#e1f5fe
    style C fill:#fff3e0
    style D fill:#e8f5e8
```

Sources: [findcrypt3.rules:5-15](), [findcrypt3.rules:17-27]()

### Rule Components Analysis

The following table shows the essential components based on existing rules:

| Component | Purpose | Example | Required |
|-----------|---------|---------|----------|
| `rule` | Declares rule name | `rule Big_Numbers0` | Yes |
| `meta:` | Rule metadata | `author = "_pusher_"` | No |
| `strings:` | Pattern definitions | `$c0 = { 63 7C 77 7B }` | Yes |
| `condition:` | Match logic | `$c0` or `any of them` | Yes |

Sources: [findcrypt3.rules:5-15](), [findcrypt3.rules:239-260]()

## Rule Categories and Patterns

### Mathematical Primitives Detection

Mathematical primitive rules detect fundamental cryptographic building blocks:

```mermaid
graph TB
    A["Mathematical Primitives"] --> B["Big Numbers"]
    A --> C["Prime Constants"]
    A --> D["CRC Tables"]
    
    B --> B1["Big_Numbers0: 20-char hex"]
    B --> B2["Big_Numbers1: 32-char hex"]
    B --> B3["Big_Numbers5: 256-char hex"]
    
    C --> C1["Prime_Constants_char"]
    C --> C2["Prime_Constants_long"]
    
    D --> D1["CRC32_table"]
    D --> D2["CRC16_table"]
    D --> D3["CRC32_poly_Constant"]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#e8f5e8
```

Sources: [findcrypt3.rules:5-76](), [findcrypt3.rules:77-97](), [findcrypt3.rules:126-196]()

### Algorithm Constant Patterns

Algorithm-specific constants enable detection of cryptographic implementations:

```mermaid
graph LR
    A["Algorithm Constants"] --> B["Hash Functions"]
    A --> C["Symmetric Ciphers"]
    A --> D["Stream Ciphers"]
    
    B --> B1["MD5_Constants"]
    B --> B2["SHA1_Constants"]
    B --> B3["SHA256_Constants"]
    B --> B4["SHA512_Constants"]
    
    C --> C1["RijnDael_AES"]
    C --> C2["DES_Long"]
    C --> C3["BLOWFISH_Constants"]
    C --> C4["RC6_Constants"]
    
    D --> D1["TEA_DELTA"]
    D --> D2["salsa20"]
    D --> D3["Sosemanuk"]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#e8f5e8
```

Sources: [findcrypt3.rules:262-283](), [findcrypt3.rules:338-359](), [findcrypt3.rules:1048-1113]()

## Development Workflow

### Rule Creation Process

```mermaid
graph TD
    A["Identify Crypto Pattern"] --> B["Analyze Binary Structure"]
    B --> C["Extract Hex Patterns"]
    C --> D["Create Rule Template"]
    D --> E["Define String Patterns"]
    E --> F["Write Condition Logic"]
    F --> G["Add Metadata"]
    G --> H["Test Rule"]
    H --> I["Validate Detection"]
    I --> J["Deploy to User Directory"]
    
    K["Pattern Analysis Tools"] --> C
    L["Hex Editor/Disassembler"] --> C
    M["IDA Pro"] --> I
    
    style A fill:#e1f5fe
    style H fill:#fff3e0
    style I fill:#e8f5e8
```

Sources: [findcrypt3.rules:1-4](), [README.md:11-16]()

### Pattern Extraction Techniques

Different cryptographic implementations require specific pattern extraction approaches:

| Pattern Type | Extraction Method | Example Rule |
|--------------|-------------------|--------------|
| Constant Arrays | Direct hex dump | `$c0 = { 63 7C 77 7B F2 6B 6F C5 }` |
| Function Signatures | Assembly analysis | `$c0 = { 55 8B EC 83 C4 E8 53 56 57 }` |
| String Literals | ASCII extraction | `$advapi32 = "advapi32.dll" wide ascii nocase` |
| Mathematical Values | Little/Big endian | `$c0 = { B9 79 37 9E }` |

Sources: [findcrypt3.rules:1065-1067](), [findcrypt3.rules:504-517](), [findcrypt3.rules:106-112]()

## Rule Development Best Practices

### Naming Conventions

Rule names should follow descriptive patterns that indicate their purpose:

```mermaid
graph LR
    A["Rule Naming"] --> B["Algorithm_Type"]
    A --> C["Library_Function"]
    A --> D["API_Purpose"]
    
    B --> B1["MD5_Constants"]
    B --> B2["AES_CHAR"]
    B --> B3["RSA_Function"]
    
    C --> C1["OpenSSL_BN_mod_exp"]
    C --> C2["CryptoPP_Integer"]
    C --> C3["Miracl_powmod"]
    
    D --> D1["Advapi_Hash_API"]
    D --> D2["Crypt32_Binary"]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#e8f5e8
```

Sources: [findcrypt3.rules:262](), [findcrypt3.rules:811-829](), [findcrypt3.rules:100-112]()

### Metadata Standards

Consistent metadata improves rule management and attribution:

```mermaid
graph TB
    A["Rule Metadata"] --> B["Required Fields"]
    A --> C["Optional Fields"]
    
    B --> B1["author"]
    B --> B2["description"]
    B --> B3["date"]
    
    C --> C1["version"]
    C --> C2["reference"]
    C --> C3["hash"]
    
    D["Example Meta Block"] --> E["meta:"]
    E --> F["author = 'username'"]
    E --> G["description = 'Detect XYZ algorithm'"]
    E --> H["date = '2024-01'"]
    E --> I["version = '1.0'"]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style D fill:#e8f5e8
```

Sources: [findcrypt3.rules:7-10](), [findcrypt3.rules:301-307](), [findcrypt3.rules:437-452]()

### Pattern Specificity Guidelines

Rules should balance detection accuracy with false positive prevention:

| Specificity Level | Use Case | Pattern Length | Example |
|-------------------|----------|----------------|---------|
| High | Unique constants | 16+ bytes | AES S-box tables |
| Medium | Function signatures | 8-15 bytes | Library function prologs |
| Low | Common patterns | 4-7 bytes | Magic numbers |

Sources: [findcrypt3.rules:1065-1067](), [findcrypt3.rules:459-467](), [findcrypt3.rules:132-135]()

## Testing and Validation

### Rule Testing Workflow

```mermaid
graph TD
    A["Rule Development"] --> B["Syntax Validation"]
    B --> C["Pattern Testing"]
    C --> D["False Positive Check"]
    D --> E["Performance Analysis"]
    E --> F["Integration Testing"]
    F --> G["Production Deployment"]
    
    H["Test Binaries"] --> C
    I["Known Samples"] --> D
    J["Large Dataset"] --> E
    K["Plugin Integration"] --> F
    
    style A fill:#e1f5fe
    style C fill:#fff3e0
    style F fill:#e8f5e8
```

Sources: [findcrypt3.rules:1-4](), [README.md:6-10]()

### Validation Criteria

Effective rules must meet specific quality standards:

| Criterion | Requirement | Validation Method |
|-----------|-------------|-------------------|
| Accuracy | >95% true positives | Manual verification |
| Performance | <1s scan time | Benchmark testing |
| Specificity | Minimal false positives | Diverse sample testing |
| Completeness | Covers target variants | Variant analysis |

Sources: [findcrypt3.rules:258-260](), [findcrypt3.rules:387-388]()

## Advanced Rule Techniques

### Condition Logic Patterns

Complex detection scenarios require sophisticated condition logic:

```mermaid
graph LR
    A["Condition Types"] --> B["Simple Match"]
    A --> C["Multiple Patterns"]
    A --> D["Threshold Based"]
    A --> E["Context Dependent"]
    
    B --> B1["$c0"]
    C --> C1["any of them"]
    C --> C2["all of ($a*)"]
    D --> D1["5 of them"]
    D --> D2["6 of them"]
    E --> E1["$dll and $func"]
    
    style A fill:#e1f5fe
    style C fill:#fff3e0
    style D fill:#e8f5e8
```

Sources: [findcrypt3.rules:14](), [findcrypt3.rules:236](), [findcrypt3.rules:877-878]()

### Multi-Pattern Detection

Library detection often requires multiple related patterns:

| Pattern Combination | Logic | Example |
|---------------------|-------|---------|
| API + DLL | Both required | `$advapi32 and ($CryptCreateHash and $CryptHashData)` |
| Multiple variants | Any match | `any of ($c0, $c1, $c2)` |
| Threshold matching | Minimum count | `7 of ($a*)` |

Sources: [findcrypt3.rules:110-111](), [findcrypt3.rules:486-488](), [findcrypt3.rules:877-878]()

## Rule Distribution and Management

### File Organization

Custom rules should be organized by category and maintained systematically:

```mermaid
graph TB
    A["User Rules Directory"] --> B["Algorithm Rules"]
    A --> C["Library Rules"]
    A --> D["Custom Patterns"]
    
    B --> B1["hash_algorithms.rules"]
    B --> B2["symmetric_ciphers.rules"]
    B --> B3["asymmetric_crypto.rules"]
    
    C --> C1["openssl_detection.rules"]
    C --> C2["cryptopp_detection.rules"]
    C --> C3["custom_library.rules"]
    
    D --> D1["proprietary_constants.rules"]
    D --> D2["malware_specific.rules"]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#e8f5e8
```

Sources: [README.md:13-15](), [findcrypt3.rules:1-4]()

### Version Control

Rule management benefits from systematic version control:

| Aspect | Recommendation | Implementation |
|--------|----------------|----------------|
| File naming | Include version | `custom_crypto_v1.2.rules` |
| Change tracking | Document modifications | Git repository |
| Testing records | Maintain test logs | Automated testing |
| Distribution | Controlled releases | Staging environment |

Sources: [findcrypt3.rules:21-22](), [findcrypt3.rules:306-307]()

---

# Page: Results Analysis and Navigation

# Results Analysis and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [findcrypt3.py](findcrypt3.py)
- [screen.png](screen.png)

</details>



This section covers how to interpret and navigate the cryptographic detection results generated by the findcrypt-yara plugin. It explains the results display interface, column meanings, navigation features, and how detected patterns are integrated into your IDA Pro analysis session.

For information about running scans and basic plugin operations, see [Basic Usage and Operations](#5.1). For details about the underlying detection patterns, see [Cryptographic Detection Rules](#4).

## Results Display Interface

When a scan completes, results are presented through the `YaraSearchResultChooser` class, which creates a tabular display dialog within IDA Pro. This interface provides comprehensive information about each detected cryptographic pattern.

**Results Display Architecture**
```mermaid
graph TB
    A["yarasearch()"] --> B["YaraSearchResultChooser"]
    B --> C["OnGetLine()"]
    B --> D["OnSelectLine()"]
    B --> E["OnGetSize()"]
    
    C --> F["Display Formatting"]
    D --> G["idc.jumpto()"]
    E --> H["Row Count"]
    
    F --> I["Results Table"]
    G --> J["IDA Navigation"]
    H --> I
    
    K["YARA Match Data"] --> A
    L["Virtual Address Translation"] --> A
    M["Symbol Name Setting"] --> A
```

The results chooser implements several key methods for user interaction:
- `OnGetLine()` formats each result row for display [findcrypt3.py:98-101]()
- `OnSelectLine()` handles navigation when users click on results [findcrypt3.py:94-96]()
- `OnGetSize()` returns the total number of results [findcrypt3.py:103-105]()

Sources: [findcrypt3.py:70-108]()

## Understanding Result Columns

The results table contains six columns that provide different perspectives on each detected cryptographic pattern:

| Column | Purpose | Data Source | Example |
|--------|---------|-------------|---------|
| Address | Virtual address in IDA | `toVirtualAddress()` conversion | `0x401000` |
| Rules file | Source of detection rule | YARA match namespace | `global` or `custom.rules` |
| Name | Generated symbol name | Rule name + address suffix | `AES_SBOX_401000` |
| String | YARA string identifier | Match string identifier | `$c0` |
| Value | Human-readable data | `repr()` of matched bytes | `b'\x63\x7c\x77\x7b'` |
| Hex | Raw hexadecimal data | `.hex().upper()` conversion | `637C777B` |

**Result Data Processing Flow**
```mermaid
graph LR
    A["YARA Match Instance"] --> B["instance.offset"]
    A --> C["instance.matched_data"]
    A --> D["string.identifier"]
    
    B --> E["toVirtualAddress()"]
    C --> F["repr()"]
    C --> G[".hex().upper()"]
    
    E --> H["Column 0: Address"]
    I["match.namespace"] --> J["Column 1: Rules file"] 
    K["Generated Name"] --> L["Column 2: Name"]
    D --> M["Column 3: String"]
    F --> N["Column 4: Value"]
    G --> O["Column 5: Hex"]
    
    H --> P["Result List Entry"]
    J --> P
    L --> P
    M --> P
    N --> P
    O --> P
```

The address translation process converts YARA's linear memory offsets to IDA's virtual addressing scheme using segment mapping data [findcrypt3.py:153-158]().

Sources: [findcrypt3.py:185-212](), [findcrypt3.py:153-158]()

## Navigation Features

The results interface provides direct navigation to detected cryptographic patterns within your binary analysis session.

### Automatic Navigation
When you select any result row, the plugin automatically jumps to the corresponding address in IDA's disassembly view:

```python
def OnSelectLine(self, n):
    self.selcount += 1
    idc.jumpto(self.items[n][0])
```

This navigation uses `idc.jumpto()` with the virtual address from the first column [findcrypt3.py:94-96]().

### Symbol Name Integration
Each detected pattern automatically receives a descriptive symbol name in the IDA database. The naming convention follows this pattern:

`{RULE_NAME}_{VIRTUAL_ADDRESS_HEX}`

For example, an AES S-box detection at address `0x401000` becomes `AES_SBOX_401000`. This integration is performed by `idaapi.set_name()` during result processing [findcrypt3.py:206-209]().

**Navigation and Symbol Integration Process**
```mermaid
graph TD
    A["User Selects Result"] --> B["OnSelectLine()"]
    B --> C["idc.jumpto(address)"]
    C --> D["IDA Disassembly View"]
    
    E["yarasearch() Processing"] --> F["idaapi.set_name()"]
    F --> G["Symbol Added to IDA Database"]
    G --> D
    
    H["Generated Symbol Name"] --> F
    I["Virtual Address"] --> F
    
    J["RULE_NAME_ADDRESS"] --> H
```

Sources: [findcrypt3.py:94-96](), [findcrypt3.py:206-209]()

## Result Types and Significance

Different types of cryptographic detections provide varying levels of significance for reverse engineering analysis:

### Algorithm Constants
These represent well-known mathematical constants used by cryptographic algorithms:
- **Hash Constants**: MD5, SHA-1, SHA-256 initialization vectors and round constants
- **Cipher Constants**: AES S-boxes, DES permutation tables, RC4 key schedules
- **Stream Cipher Constants**: Salsa20/ChaCha constants, LFSR polynomials

### Library Function Signatures
Detection of cryptographic library implementations:
- **Crypto++ Templates**: C++ template instantiation patterns
- **OpenSSL Functions**: Big number operation signatures
- **Platform APIs**: Windows CryptoAPI function patterns

### API Call Patterns
Dynamic linking and API usage patterns:
- **Windows Crypto APIs**: `advapi32.dll` and `crypt32.dll` references
- **Generic Crypto Functions**: Common cryptographic function names
- **Library Imports**: Statically linked cryptographic libraries

**Special Handling for API Matches**
The plugin provides enhanced information for API-related detections by attempting to extract string content at the detected location:

```python
if name.endswith("_API"):
    try:
        name = name + "_" + idc.GetString(self.toVirtualAddress(instance.offset, offsets))
    except:
        pass
```

This creates more descriptive names like `CRYPTO_API_CryptCreateHash` instead of generic `CRYPTO_API` [findcrypt3.py:193-197]().

Sources: [findcrypt3.py:193-197]()

## Database Integration Effects

The plugin's results have permanent effects on your IDA Pro database through symbol name assignment. Understanding these effects helps with analysis workflow:

### Symbol Name Persistence
- Names are set using `idaapi.set_name()` with flag `0` (default naming)
- Names persist across IDA sessions when the database is saved
- Multiple runs may create additional symbols if new patterns are detected
- Existing names are not automatically removed or updated

### Analysis Impact
- Symbolic names improve disassembly readability
- Cross-references become more meaningful with descriptive names
- Search functionality can locate cryptographic patterns by name
- Documentation and commenting benefit from clear symbol identification

**Integration Effects Diagram**
```mermaid
graph TB
    A["YARA Detection Results"] --> B["idaapi.set_name()"]
    B --> C["IDA Database Symbols"]
    C --> D["Enhanced Disassembly"]
    C --> E["Cross-Reference Analysis"]
    C --> F["Search Functionality"]
    
    G["Symbol Names"] --> B
    H["Virtual Addresses"] --> B
    
    I["Persistent Storage"] --> C
    J["Session Continuity"] --> C
```

The symbol integration ensures that cryptographic analysis insights remain available throughout the reverse engineering process, making subsequent analysis more efficient and comprehensible.

Sources: [findcrypt3.py:206-209]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [findcrypt3.py](findcrypt3.py)
- [findcrypt3.rules](findcrypt3.rules)

</details>



This document provides technical guidance for developers who want to contribute to or extend the findcrypt-yara plugin. It covers the plugin's internal architecture, development workflows, and contribution guidelines.

For information about using the plugin as an end user, see [User Guide](#5). For details about the cryptographic detection rules themselves, see [Cryptographic Detection Rules](#4).

## Plugin Architecture Overview

The findcrypt-yara plugin follows a modular architecture that integrates tightly with IDA Pro's plugin framework while leveraging YARA's pattern matching capabilities.

### Core Components Architecture

```mermaid
graph TB
    subgraph "IDA Pro Integration Layer"
        A[Findcrypt_Plugin_t] --> B[Kp_Menu_Context]
        A --> C[Searcher]
        B --> C
    end
    
    subgraph "Search Engine"
        D[search] --> E[_get_memory]
        D --> F[get_rules_files]
        D --> G[yarasearch]
        E --> H["ida_bytes.get_bytes"]
        F --> I["yara.compile"]
        G --> J["rules.match"]
    end
    
    subgraph "Address Translation"
        K[toVirtualAddress] --> L["segment mapping"]
        G --> K
    end
    
    subgraph "Results Management"
        M[YaraSearchResultChooser] --> N["idaapi.Choose"]
        G --> M
        M --> O["idc.jumpto"]
        G --> P["idaapi.set_name"]
    end
    
    A --> D
    C --> D
```

Sources: [findcrypt3.py:113-147](), [findcrypt3.py:17-64](), [findcrypt3.py:70-108](), [findcrypt3.py:178-184]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        A["User Trigger"] --> B["Searcher.activate"]
        B --> C["Findcrypt_Plugin_t.search"]
    end
    
    subgraph "Memory Extraction"
        C --> D["_get_memory"]
        D --> E["idautils.Segments"]
        D --> F["ida_bytes.get_bytes"]
        E --> G["segment_offsets"]
        F --> H["memory_buffer"]
    end
    
    subgraph "Rule Processing"
        C --> I["get_rules_files"]
        I --> J["YARARULES_CFGFILE"]
        I --> K["user_directory/*.rules"]
        J --> L["yara.compile"]
        K --> L
    end
    
    subgraph "Pattern Matching"
        L --> M["compiled_rules"]
        H --> N["rules.match"]
        M --> N
        N --> O["match_results"]
    end
    
    subgraph "Result Processing"
        O --> P["yarasearch"]
        G --> Q["toVirtualAddress"]
        P --> Q
        P --> R["idaapi.set_name"]
        P --> S["YaraSearchResultChooser"]
    end
```

Sources: [findcrypt3.py:178-184](), [findcrypt3.py:214-224](), [findcrypt3.py:170-175](), [findcrypt3.py:185-212]()

## Core Plugin Components

### Plugin Registration and Lifecycle

The plugin entry point is managed through the `Findcrypt_Plugin_t` class which inherits from `idaapi.plugin_t`:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Findcrypt_Plugin_t` | Main plugin controller | `init()`, `term()`, `run()` |
| `Searcher` | Action handler for menu/hotkey | `activate()` |
| `Kp_Menu_Context` | Base class for menu integration | `register()`, `unregister()` |

The plugin initialization process at [findcrypt3.py:120-147]() handles:
- Menu registration via `idaapi.register_action()`
- Hotkey binding (`Ctrl-Alt-F`)
- User directory setup via `get_user_directory()`

Sources: [findcrypt3.py:113-151](), [findcrypt3.py:17-64]()

### Memory Extraction Engine

The `_get_memory()` method at [findcrypt3.py:214-224]() implements the critical functionality of extracting binary data from IDA's database:

```mermaid
graph TB
    A["_get_memory()"] --> B["idautils.Segments()"]
    B --> C["segment_starts list"]
    C --> D["For each segment"]
    D --> E["idc.get_segm_attr(SEGATTR_END)"]
    D --> F["ida_bytes.get_bytes(start, size)"]
    E --> G["segment boundaries"]
    F --> H["segment data"]
    G --> I["offset mapping (start, buffer_start, buffer_end)"]
    H --> I
    I --> J["consolidated memory buffer"]
    I --> K["segment offset table"]
```

This creates a linear memory representation that YARA can process while maintaining address translation capabilities.

Sources: [findcrypt3.py:214-224]()

### Address Translation System

The `toVirtualAddress()` method at [findcrypt3.py:153-158]() converts YARA's linear buffer offsets back to IDA virtual addresses:

```python
# Pseudocode representation
for seg in segments:
    if seg[buffer_start] <= offset < seg[buffer_end]:
        return seg[virtual_start] + (offset - seg[buffer_start])
```

This mapping is essential for:
- Setting symbol names via `idaapi.set_name()`
- Navigation via `idc.jumpto()`
- Displaying meaningful addresses in results

Sources: [findcrypt3.py:153-158](), [findcrypt3.py:206-209](), [findcrypt3.py:96]()

## Extension Points

### Adding Custom YARA Rules

The plugin supports rule extension through two mechanisms:

1. **Global Rules**: Modify [findcrypt3.rules]() directly
2. **User Rules**: Place `.rules` files in the user directory returned by `get_user_directory()`

The rule loading logic at [findcrypt3.py:170-175]() scans both locations:

```python
# Rule discovery pattern
rules_filepaths = {"global": YARARULES_CFGFILE}
for fpath in glob.glob(os.path.join(self.user_directory, "*.rules")):
    name = os.path.basename(fpath)
    rules_filepaths.update({name: fpath})
```

Sources: [findcrypt3.py:170-175](), [findcrypt3.py:161-167]()

### Custom Result Processing

The `yarasearch()` method at [findcrypt3.py:185-212]() processes YARA matches and can be extended to:
- Apply custom naming conventions
- Filter specific match types
- Add metadata extraction
- Implement custom result formatting

Key extension points include:
- API name extraction for `_API` suffixed rules at [findcrypt3.py:193-197]()
- Symbol naming logic at [findcrypt3.py:206-209]()
- Result data formatting at [findcrypt3.py:198-205]()

Sources: [findcrypt3.py:185-212]()

### UI Component Extensions

The `YaraSearchResultChooser` class at [findcrypt3.py:70-108]() extends `idaapi.Choose` and provides these customization points:

| Method | Purpose | Extension Use Case |
|--------|---------|-------------------|
| `OnGetLine()` | Format display columns | Custom data presentation |
| `OnSelectLine()` | Handle selection events | Additional navigation actions |
| `OnClose()` | Cleanup on dialog close | Resource management |

Sources: [findcrypt3.py:70-108]()

## Development Workflow

### Setting Up Development Environment

1. **Prerequisites**:
   - IDA Pro with Python support
   - `yara-python` package installed
   - Write access to IDA's plugins directory

2. **Plugin Installation**:
   - Copy `findcrypt3.py` to IDA's plugins directory
   - Copy `findcrypt3.rules` to the same location
   - Restart IDA Pro

3. **User Directory Structure**:
   ```
   %IDAUSER%/plugins/findcrypt-yara/
   ├── custom_crypto.rules
   ├── proprietary_libs.rules
   └── experimental.rules
   ```

Sources: [findcrypt3.py:161-167](), [findcrypt3.py:14]()

### Testing and Validation

#### Rule Testing

New YARA rules should be validated against known samples:

```mermaid
graph LR
    A["New YARA Rule"] --> B["Test Binaries"]
    B --> C["Expected Matches"]
    B --> D["False Positive Check"]
    C --> E["Validation Results"]
    D --> E
    E --> F["Rule Refinement"]
    F --> A
```

#### Integration Testing

Test the complete plugin workflow:
1. Memory extraction accuracy across different architectures
2. Address translation correctness
3. Symbol naming collision handling
4. Performance with large binaries

Sources: [findcrypt3.py:178-224]()

## Contribution Guidelines

### Code Style and Standards

The plugin follows these conventions:
- Python 3 compatibility
- IDA Pro API best practices
- Exception handling for robustness
- Minimal external dependencies

### Rule Contribution Process

1. **Rule Development**:
   - Use descriptive rule names following existing patterns
   - Include comprehensive metadata (author, date, description)
   - Test against multiple architectures if applicable

2. **Documentation**:
   - Document detection purpose and methodology
   - Include references for cryptographic constants
   - Provide sample binaries when possible

3. **Quality Assurance**:
   - Minimize false positives
   - Ensure rule specificity
   - Validate against diverse binary formats

Sources: [findcrypt3.rules:1-1574]()

### Core Plugin Modifications

For modifications to the core plugin functionality:

1. **Backward Compatibility**: Maintain existing API contracts
2. **Error Handling**: Implement robust exception handling
3. **Performance**: Consider impact on large binary analysis
4. **Documentation**: Update relevant wiki sections

### Licensing and Attribution

All contributions must comply with the BSD 3-Clause License terms outlined in [LICENSE:1-30](). Contributors should:
- Retain existing copyright notices
- Add appropriate attribution for new functionality
- Ensure contributed code is compatible with the existing license

Sources: [LICENSE:1-30]()

## Advanced Development Topics

### Performance Optimization

Critical performance considerations:
- Memory usage during `_get_memory()` operation
- YARA rule compilation overhead
- Large result set handling in `YaraSearchResultChooser`

### Cross-Platform Compatibility

The plugin supports multiple platforms through:
- Platform-specific user directory resolution
- Endianness-aware rule development
- Architecture-independent address handling

### Integration with Other Tools

Extension opportunities include:
- Export functionality for results
- Integration with external cryptographic databases
- API endpoints for programmatic access

Sources: [findcrypt3.py:161-167](), [findcrypt3.py:214-224](), [findcrypt3.py:70-108]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal terms, licensing information, and usage rights for the findcrypt-yara project. It explains the BSD 3-Clause License under which the software is distributed and outlines the rights and obligations for users, contributors, and distributors.

For information about contributing code or extending the plugin, see [Development and Contribution](#6).

## License Overview

The findcrypt-yara project is distributed under the BSD 3-Clause License, a permissive open-source license that allows broad usage rights while maintaining copyright attribution requirements. The complete license text is contained in [LICENSE:1-30]().

### License Structure

```mermaid
graph TB
    A["BSD 3-Clause License"] --> B["Copyright Notice"]
    A --> C["Permitted Uses"]
    A --> D["Conditions"]
    A --> E["Disclaimers"]
    
    B --> B1["Copyright (c) 2019, BERARD David"]
    
    C --> C1["Use in source form"]
    C --> C2["Use in binary form"]
    C --> C3["Modification"]
    C --> C4["Distribution"]
    C --> C5["Private use"]
    C --> C6["Commercial use"]
    
    D --> D1["Retain copyright notice"]
    D --> D2["Retain license text"]
    D --> D3["Retain disclaimer"]
    D --> D4["No endorsement using contributor names"]
    
    E --> E1["No warranty"]
    E --> E2["Limited liability"]
    E --> E3["AS IS provision"]
```

Sources: [LICENSE:1-30]()

## Copyright Information

The findcrypt-yara project is copyrighted by BERARD David as of 2019, as specified in [LICENSE:3](). All rights are reserved to the copyright holder, subject to the permissions granted under the BSD 3-Clause License terms.

### Copyright Holder Details

| Field | Value |
|-------|--------|
| Copyright Holder | BERARD David |
| Copyright Year | 2019 |
| License Type | BSD 3-Clause |
| All Rights Reserved | Yes (subject to license permissions) |

Sources: [LICENSE:3-4]()

## Permitted Uses

The BSD 3-Clause License grants broad permissions for both source and binary forms of the software, as outlined in [LICENSE:6-7]().

### Usage Rights Matrix

```mermaid
graph LR
    A["findcrypt-yara"] --> B["Source Code Use"]
    A --> C["Binary Distribution"]
    A --> D["Modification"]
    A --> E["Commercial Use"]
    
    B --> B1["✓ Permitted"]
    C --> C1["✓ Permitted"]  
    D --> D1["✓ Permitted"]
    E --> E1["✓ Permitted"]
    
    B1 --> F["With Conditions"]
    C1 --> F
    D1 --> F
    E1 --> F
    
    F --> G["Retain Copyright Notice"]
    F --> H["Include License Text"]
    F --> I["Include Disclaimer"]
    F --> J["No Endorsement Claims"]
```

Sources: [LICENSE:6-18]()

## Redistribution Requirements

### Source Code Redistribution

When redistributing the plugin in source code form, the following elements must be retained as specified in [LICENSE:9-10]():

- Copyright notice
- List of conditions
- Disclaimer text

### Binary Redistribution

For binary form distributions, the requirements from [LICENSE:12-14]() include:

- Reproduce copyright notice in documentation
- Include list of conditions in documentation  
- Include disclaimer in documentation or materials

### Attribution Requirements

The license explicitly prohibits using the copyright holder's name or contributor names to endorse or promote derivative products without written permission, as stated in [LICENSE:16-18]().

Sources: [LICENSE:9-18]()

## Warranty Disclaimers and Liability Limitations

### No Warranty Provision

The software is provided "AS IS" without any warranties, as explicitly stated in [LICENSE:20-23](). This includes but is not limited to:

- No implied warranties of merchantability
- No fitness for particular purpose guarantees
- No express warranties of any kind

### Liability Limitations

The license contains comprehensive liability limitations outlined in [LICENSE:24-29](), protecting copyright holders and contributors from:

| Damage Type | Coverage |
|-------------|----------|
| Direct damages | Limited |
| Indirect damages | Limited |
| Incidental damages | Limited |
| Special damages | Limited |
| Exemplary damages | Limited |
| Consequential damages | Limited |

This includes damages for:
- Procurement of substitute goods or services
- Loss of use, data, or profits
- Business interruption

### Theories of Liability

The limitation applies regardless of the legal theory, including:
- Contract claims
- Strict liability
- Tort (including negligence)

Sources: [LICENSE:20-29]()

## Usage Scenarios and Compliance

### End User Compliance

```mermaid
graph TD
    A["End User"] --> B["Download Plugin"]
    B --> C["Install in IDA Pro"]
    C --> D["Use for Analysis"]
    
    D --> E["Personal Use"]
    D --> F["Commercial Use"]
    
    E --> G["No Additional Requirements"]
    F --> G
    
    G --> H["Comply with IDA Pro License"]
    G --> I["Acknowledge findcrypt-yara License"]
```

### Distributor Compliance

For parties redistributing the plugin, compliance requirements vary by distribution method:

| Distribution Type | Requirements |
|------------------|--------------|
| Source code packages | Include [LICENSE:1-30]() file |
| Binary distributions | Include copyright and license in documentation |
| Modified versions | Retain original copyright, add modification notices |
| Commercial products | Include attribution, cannot claim endorsement |

### Integration Compliance

When integrating findcrypt-yara into larger systems:

1. Retain the complete license text from [LICENSE:1-30]()
2. Maintain copyright attribution to BERARD David
3. Include disclaimers in end-user documentation
4. Avoid claiming endorsement by original authors

Sources: [LICENSE:1-30]()

## Third-Party Dependencies

While the findcrypt-yara license covers the plugin code itself, users must also comply with licenses for:

- IDA Pro (commercial license required)
- YARA Python bindings (Apache License 2.0)
- Python runtime (Python Software Foundation License)

The BSD 3-Clause License of findcrypt-yara is compatible with these dependencies, allowing combined usage in most scenarios.

Sources: [LICENSE:1-30]()