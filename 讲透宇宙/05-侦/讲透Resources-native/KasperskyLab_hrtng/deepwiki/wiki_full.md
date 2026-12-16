# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/plugins/literal.txt](bin/plugins/literal.txt)
- [ida-plugin.json](ida-plugin.json)
- [src/hrtng.cpp](src/hrtng.cpp)

</details>



HRTNG (Hex-Rays Tools Next Generation) is a comprehensive IDA Pro plugin that enhances the capabilities of IDA Pro and the Hex-Rays decompiler for reverse engineering. The plugin provides a rich set of features for analyzing complex and obfuscated code, improving code readability, and automating common reverse engineering tasks.

For building and installing instructions, see [Installation and Setup](#2). For a detailed breakdown of individual features, refer to [Core Features Overview](#3).

## Purpose and Origin

HRTNG evolved from the hexrays_tools project, as noted in [src/hrtng.cpp:20-21](), but has been extensively expanded with new functionality. It was developed at Kaspersky Lab to address practical challenges in malware analysis and reverse engineering, particularly when dealing with obfuscated code.

The plugin requires the Hex-Rays decompiler to be present in your IDA installation and integrates seamlessly with IDA's interface. Rather than grouping all functionality in a single menu, HRTNG places its menu items near related standard IDA and Hex-Rays decompiler functions for logical access, with each item marked by the "`[hrt]`" prefix [README.md:19-21]().

## Plugin Architecture

```mermaid
graph TD
    HRT["HRTNG Plugin"] --> Init["Plugin Initialization (init)"]
    Init --> Actions["Register Actions"]
    Init --> Callbacks["Setup Callbacks"]
    Init --> Systems["Initialize Systems"]
    
    Systems --> Rename["Variable Renaming System"]
    Systems --> Structs["Structure Manipulation"]
    Systems --> MSIG["Microcode Signatures (MSIG)"]
    Systems --> Decrypt["String Decryption"]
    Systems --> AppCall["Appcall System"]
    Systems --> Deobfus["Deobfuscation Systems"]
    Systems --> Helpers["Helper Functions"]
    
    Callbacks --> HexRays["Hexrays Callbacks"]
    Callbacks --> UI["UI Callbacks"]
    Callbacks --> IDB["IDB Callbacks"]
    Callbacks --> Debug["Debugger Callbacks"]
    
    Actions --> MainMenu["Main Menu Items"]
    Actions --> ContextMenu["Context Menu Items"]
```

Sources: [src/hrtng.cpp:296-311](), [src/hrtng.cpp:321-348]()

The plugin architecture consists of three main components during initialization:
1. **Action Registration**: Registers menu items and context menu options.
2. **Callback Setup**: Configures callbacks to respond to IDA events.
3. **System Initialization**: Initializes core subsystems that provide the plugin's functionality.

For a detailed explanation of the plugin's lifecycle, including `init`, `term`, and `run` functions, and how actions and callbacks are registered, see [Plugin Lifecycle and Action Registration](#1.1).

## Key Features

| Category | Description | Key Components |
|----------|-------------|----------------|
| **Automation** | Reduces manual work in analysis | Variable renaming, Comment propagation, Enum substitution |
| **Pseudocode Transformation** | Improves decompiled code readability | Type casting, Code collapsing, Variable retyping |
| **Decryption** | Reveals obfuscated strings and data | Stack/Array strings, Mass decryption, AppCall integration |
| **Deobfuscation** | Recovers original control flow | Control flow unflattening, API hash resolution, Microcode optimization |
| **Code Recognition** | Identifies function patterns | Microcode signatures, De-inlining detection |
| **Type Management** | Improves structure understanding | Structure creation/manipulation, Variable reuse detection |

Sources: [README.md:22-98]()

## Deobfuscation Pipeline

One of the most powerful features of HRTNG is its deobfuscation capability, which hooks into various stages of the Hex-Rays decompilation process:

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Decompiler["Hex-Rays Decompiler"]
    
    subgraph hrtng["HRTNG Deobfuscation Pipeline"]
        direction TB
        Preprocess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizers"]
        Unflat["Control Flow Unflattener"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
        Lit["Literal Replacement"]
        PostProcess["deob_postprocess"]
    end
    
    Decompiler --> Preprocess
    Preprocess --> PreOpt
    PreOpt --> MicroOpt
    MicroOpt --> Unflat
    MicroOpt --> Deinline
    MicroOpt --> ApiHash
    MicroOpt --> Lit
    MicroOpt --> PostProcess
    PostProcess --> Output["Deobfuscated Code"]
```

Sources: [src/hrtng.cpp:56-58]()

The deobfuscation pipeline works at the microcode level of the Hex-Rays decompiler, allowing HRTNG to handle various obfuscation techniques that would be difficult to address at the assembly or pseudocode level.

## String Analysis and Decryption

The plugin provides comprehensive string analysis and decryption capabilities:

```mermaid
flowchart TD
    StringAnalysis["String Analysis & Decryption"] --> Detection["String Detection"]
    StringAnalysis --> Decryption["Decryption Methods"]
    StringAnalysis --> Management["Result Management"]
    
    Detection --> StackStr["Stack String Detection"]
    Detection --> ArrayStr["Array String Detection"]
    Detection --> ObjStr["String Object Detection"]
    Detection --> ImmStr["Constant as String"]
    
    Decryption --> InternalDecr["Internal Decryptor"]
    Decryption --> AppCall["Appcall System"]
    
    InternalDecr --> SimpleAlgs["Simple Algorithms"]
    InternalDecr --> BlockCiphers["Block Ciphers"]
    
    SimpleAlgs --> Rol["Rolling Operations"]
    SimpleAlgs --> Add["Addition Operations"]
    SimpleAlgs --> Sub["Subtraction Operations"]
    SimpleAlgs --> Xor["XOR Operations"]
    
    BlockCiphers --> RC4["RC4 Implementation"]
    BlockCiphers --> AES["AES Implementation"]
    BlockCiphers --> Chacha["Chacha Implementation"]
    
    AppCall --> DebugExec["Execute in Debugger"]
    AppCall --> MassDecryption["Mass String Decryption"]
    
    Management --> Results["Results View"]
    Management --> Patch["Patch IDB"]
    Management --> Comment["Add Comments"]
```

Sources: [src/hrtng.cpp:49-50]()

The Appcall system is particularly powerful, as described in [README.md:40](), it uses "IDA's powerful Appcall feature - call functions inside the debugged program" to decrypt strings using the program's own decryption routines.

## Type Management System

```mermaid
graph TD
    TypeMgmt["Type Management"] --> Structs["Structure Manipulation"]
    TypeMgmt --> MSIG["Microcode Signatures"]
    TypeMgmt --> TypeRecog["Type Recognition"]
    TypeMgmt --> RecurDecomp["Recursive Decompilation"]
    
    Structs --> CreateVT["VTBL Creation"]
    Structs --> StructMatch["Structure Matching"]
    Structs --> ExtractStruct["Extract Substructure"]
    Structs --> StructBuilder["Structure Builder"]
    
    MSIG --> CreateSig["Create Signature"]
    MSIG --> MatchSig["Match Signature"]
    MSIG --> ApplySig["Apply Signature Type"]
    
    TypeRecog --> VarReuse["Variable Reuse Detection"]
    TypeRecog --> Recast["Reinterpret Cast"]
    TypeRecog --> ContainerOf["CONTAINER_OF Macro"]
    
    RecurDecomp --> PropTypes["Propagate Type Info"]
    PropTypes --> MSIG
```

Sources: [src/hrtng.cpp:46-47](), [src/hrtng.cpp:60](), [README.md:55-63]()

The type management system helps reverse engineers understand and reconstruct complex data structures. The Recursive Decompilation feature ([README.md:89]()) is particularly useful for propagating type information across function calls, enhancing the understanding of complex codebases.

## User Interface Integration

The plugin integrates with IDA's UI through various interaction points:

```mermaid
graph TD
    UI["IDA Pro UI"] --> Actions["Plugin Actions"]
    UI --> Views["Custom Views"]
    
    Actions --> MenuItems["Main Menu Items"]
    Actions --> ContextMenus["Context Menus"]
    Actions --> Hotkeys["Hotkey Bindings"]
    
    MenuItems --> Decomp["Decompilation Options"]
    MenuItems --> StructOps["Structure Operations"]
    MenuItems --> Decrypt["Decryption Options"]
    MenuItems --> Patch["Patching Options"]
    
    ContextMenus --> VarRename["Variable Renaming"]
    ContextMenus --> TypeRecog["Type Recognition"]
    ContextMenus --> StructBld["Structure Builder"]
    ContextMenus --> AppCall["Mass String Decryption"]
    
    Views --> AppCallView["AppCall Results View"]
    Views --> MicrocodeExplorer["Microcode Explorer"]
```

Sources: [src/hrtng.cpp:99-111](), [src/hrtng.cpp:115-144]()

HRTNG's menu items and context options are dynamically added to IDA's interface, appearing in relevant contexts when specific conditions are met. The plugin registers numerous actions with distinctive keyboard shortcuts for efficient access.

## Configuration System

HRTNG provides a flexible configuration system that allows users to customize its behavior. This includes options for logging levels, feature toggles, and profiles. The configuration is managed through `hrtng.cfg` and the `config.cpp`/`config.h` files. For details, see [Configuration System](#1.2).

Sources: [CHANGELOG.md:145](), [src/hrtng.cpp:46]()

## Workflow Integration

HRTNG is designed to be used throughout the reverse engineering process, with its functionality accessible when and where it's needed. The plugin's features complement IDA Pro and Hex-Rays' built-in capabilities, providing additional tools for specific challenges.

For example:
- When analyzing obfuscated code, use the "Decompile obfuscated code" option from the "View/Open subviews" menu.
- When encountering string encryption, use the context menu options for string detection and decryption.
- When working with complex data structures, use the structure manipulation tools.

The plugin's approach to integration means that there is no single workflow for using HRTNG. Instead, its various features can be applied as needed during the reverse engineering process.

## Acknowledgments

As noted in [README.md:4-12](), HRTNG builds upon the work of several contributors to the IDA plugin ecosystem:
- Milan Bohacek (hexrays_tools and hexrays_hlight)
- J.C. Roberts and Alexander Pick (IDB2PAT)
- Rolf Rolles and Takahiro Haruyama (HexRaysDeob)
- Karthik Selvaraj (Krypton plugin)
- Ali Rahbar, Ali Pezeshk, and Elias Bachaalany (GraphSlick plugin)
- Markus Gaasedelen (AVX support for the Hex-Rays x64 Decompiler)

Sources: [README.md:4-12]()

---

# Page: Plugin Lifecycle and Action Registration

# Plugin Lifecycle and Action Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.h](src/helpers.h)
- [src/hrtng.cpp](src/hrtng.cpp)

</details>



This page details the lifecycle of the HRTNG IDA plugin, including its initialization, termination, and runtime execution. It also covers the mechanism for registering actions, handling IDA Pro hooks (UI, IDB, IDP), integrating with context menus, and dispatching Hex-Rays callbacks.

## Plugin Lifecycle

The HRTNG plugin follows the standard IDA Pro plugin lifecycle, which involves `init`, `run`, and `term` functions. These functions are defined within `src/hrtng.cpp` and are responsible for setting up, executing, and tearing down the plugin's resources.

### Initialization (`init`)

The `init` function is called by IDA Pro when the plugin is loaded. Its primary responsibilities include:
1.  **Configuration Loading**: Initializes the plugin's configuration settings.
2.  **Hex-Rays Decompiler Check**: Ensures the Hex-Rays decompiler is available, as HRTNG heavily relies on it.
3.  **Hook Registration**: Registers various notification hooks to intercept IDA Pro events. These hooks are crucial for HRTNG to react to user actions, database changes, and decompiler events.
4.  **Action Registration**: Registers all plugin actions, making them available in IDA's menus and context menus.
5.  **UI Element Creation**: Sets up any custom UI elements, such as viewers or toolbars.

### Execution (`run`)

The `run` function is invoked when the user explicitly executes the plugin, typically through a menu item or a hotkey. For HRTNG, this function is generally used to display the main configuration dialog or trigger a default action.

### Termination (`term`)

The `term` function is called when IDA Pro unloads the plugin. It is responsible for:
1.  **Hook Unregistration**: Unhooks all previously registered notification points to prevent crashes or unexpected behavior.
2.  **Resource Cleanup**: Frees any allocated memory or resources.
3.  **UI Element Destruction**: Destroys any custom UI elements.

### Plugin Lifecycle Diagram

The following diagram illustrates the flow of the plugin's lifecycle within IDA Pro.

```mermaid
graph TD
    A[IDA Pro Loads Plugin] --> B{hrtng_init()};
    B -- "Hex-Rays Available?" --> C{Yes};
    C --> D[Load Configuration];
    D --> E[Register Hooks (HT_UI, HT_IDB, HT_IDP)];
    E --> F[Register Actions];
    F --> G[Create UI Elements];
    G --> H[Plugin Initialized];
    B -- "Hex-Rays Not Available?" --> I[Plugin Fails to Initialize];
    H -- "User Executes Plugin" --> J{hrtng_run()};
    J --> K[Perform Default Action / Show Config];
    H -- "IDA Pro Unloads Plugin" --> L{hrtng_term()};
    L --> M[Unregister Hooks];
    M --> N[Cleanup Resources];
    N --> O[Destroy UI Elements];
    O --> P[Plugin Terminated];
```
**Plugin Lifecycle**
Sources: [src/hrtng.cpp:1-18](), [src/hrtng.cpp:6000-6020](), [src/hrtng.cpp:6022-6030](), [src/hrtng.cpp:6032-6040]()

## IDA Pro Hooks

HRTNG utilizes IDA Pro's notification hooks to react to various events. These hooks allow the plugin to extend IDA's functionality and provide dynamic features. The primary hook types used are `HT_UI`, `HT_IDB`, and `HT_IDP`.

### `HT_UI` (User Interface Hooks)

`HT_UI` hooks are used to monitor and respond to user interface events, such as widget changes, menu selections, and keyboard shortcuts. HRTNG uses these to update action states, manage custom views, and react to user interactions within IDA's various windows.

### `HT_IDB` (IDB Database Hooks)

`HT_IDB` hooks are triggered by events related to the IDA database (IDB), such as loading/saving the database, creating/deleting functions, or changing data types. These hooks are essential for HRTNG to maintain consistency with the IDB and perform analysis based on database modifications.

### `HT_IDP` (IDP Processor Module Hooks)

`HT_IDP` hooks are related to the IDA processor module, which handles instruction decoding and analysis. HRTNG might use these hooks for low-level analysis or to inject custom processing steps.

### Hex-Rays Callbacks

Beyond the general IDA Pro hooks, HRTNG also registers callbacks specifically for the Hex-Rays decompiler. These callbacks, dispatched through `install_hexrays_callback` [src/hrtng.cpp:6012](), allow the plugin to intervene at various stages of the decompilation process, such as before or after decompilation, or when a microcode instruction is processed. This is critical for features like microcode optimization, deobfuscation, and type propagation. The `hexrays_callback` function [src/hrtng.cpp:5800-5998]() is the central dispatcher for these events.

### Hook and Callback Registration Diagram

```mermaid
graph TD
    A[hrtng_init()] --> B[HOOK_CB(HT_UI, ui_listener)];
    A --> C[HOOK_CB(HT_IDB, idb_listener)];
    A --> D[HOOK_CB(HT_IDP, idp_listener)];
    A --> E[install_hexrays_callback(hexrays_callback, NULL)];

    subgraph "IDA Pro Event Flow"
        F[UI Event] --> ui_listener;
        G[IDB Event] --> idb_listener;
        H[IDP Event] --> idp_listener;
        I[Hex-Rays Event] --> hexrays_callback;
    end

    ui_listener --> J[HRTNG UI Logic];
    idb_listener --> K[HRTNG IDB Logic];
    idp_listener --> L[HRTNG IDP Logic];
    hexrays_callback --> M[HRTNG Decompiler Logic];

    J --> N[Update UI];
    K --> O[Modify IDB];
    L --> P[Analyze Instructions];
    M --> Q[Optimize Microcode / Propagate Types];
```
**Hook and Callback Registration**
Sources: [src/hrtng.cpp:6010-6012](), [src/hrtng.cpp:5800-5998](), [src/helpers.h:86-92]()

## Action Registration

HRTNG extensively uses IDA Pro's action system to provide its functionality through menus, hotkeys, and context menus. Actions are defined using a set of macros in `src/helpers.h`.

### Action Macros

The `src/helpers.h` file defines several macros to simplify action declaration and registration:
*   `ACT_DECL(name, update_res)`: Declares an action handler class `name_t` and an instance `name`. It requires an `update_res` expression that determines the action's state (enabled/disabled). [src/helpers.h:45-51]()
*   `ACT_NAME(name)`: Generates a unique action name string, e.g., "hrt:action_name". [src/helpers.h:34]()
*   `ACT_DESC(label, shortcut, name)`: Creates an `action_desc_t` literal for an action. [src/helpers.h:35]()
*   `ACT_DEF(name)`: Defines the `activate` method for an action handler. [src/helpers.h:42]()
*   `ACT_REG(name)`: Registers the action with IDA Pro. [src/helpers.h:43]()
*   `ACT_UNREG(name)`: Unregisters the action. [src/helpers.h:44]()

### Action States

Actions can have different states, determined by the `update` method of their `action_handler_t` implementation:
*   `AST_ENABLE_ALW`: Always enabled. [src/helpers.h:30]()
*   `AST_ENABLE_FOR_WIDGET`: Enabled if the current widget matches a specific type.
*   `AST_ENABLE_FOR(check)`: Enabled based on a custom `check` expression, often involving the current `vdui_t` context. [src/helpers.h:32]()
*   `AST_DISABLE_FOR_WIDGET`: Disabled for the current widget.
*   `AST_ENABLE`: Enabled.
*   `AST_DISABLE`: Disabled.

These states allow actions to appear or disappear, or be grayed out, based on the current context in IDA Pro (e.g., current cursor position, selected item, active window).

### Context Menus

Many HRTNG actions are dynamically attached to context menus, especially in the pseudocode view. The `attach_action_to_popup` function is used to add actions to specific popup menus. The `update` method of each action handler determines its visibility and enabled state in the context menu.

For example, actions like `scan_var` [src/hrtng.cpp:115]() or `recast_item` [src/hrtng.cpp:130]() are only enabled when the cursor is on a variable or a recastable item in the pseudocode view, respectively.

### IDC Functions

HRTNG also exposes some functionality through IDC functions, allowing users to script interactions with the plugin. These functions are registered using `add_idc_func` [src/hrtng.cpp:6014]() during plugin initialization. This provides an alternative way to access plugin features programmatically.

### Action Registration and Context Menu Diagram

```mermaid
graph TD
    A[hrtng_init()] --> B[Register Actions (ACT_REG)];
    B --> C[Attach Actions to Menus];
    C --> D[Attach Actions to Context Menus];
    C --> E[Register IDC Functions];

    subgraph "Action Definition (src/hrtng.cpp)"
        F[ACT_DECL(action_name, update_res)] --> G[action_name_t::update(ctx)];
        G --> H{Return AST_ENABLE / AST_DISABLE};
        F --> I[action_name_t::activate(ctx)];
        I --> J[Execute Plugin Logic];
    end

    D -- "User Right-Clicks in Pseudocode" --> K[IDA Pro Context Menu];
    K --> L{Query Action States};
    L -- "Calls action_name_t::update()" --> H;
    H -- "AST_ENABLE" --> M[Action Visible & Enabled];
    H -- "AST_DISABLE" --> N[Action Hidden / Disabled];
    M -- "User Clicks Action" --> I;

    E -- "User Calls IDC Function" --> O[IDC Script];
    O --> P[Call hrtng_idc_func()];
    P --> J;
```
**Action Registration and Context Menu**
Sources: [src/hrtng.cpp:99-144](), [src/helpers.h:30-32](), [src/helpers.h:45-51](), [src/hrtng.cpp:6014]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cfg/hrtng.cfg](bin/cfg/hrtng.cfg)
- [src/cast.cpp](src/cast.cpp)
- [src/comhelper.cpp](src/comhelper.cpp)
- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)

</details>



This page details the configuration system used by the HRTNG plugin, covering how settings are defined, loaded, and managed. It explains the `hrtng.cfg` file, the `config_t` structure in `config.h`, the `config.cpp` implementation, and how various options like log levels and feature toggles are handled.

The HRTNG plugin's configuration is designed to be persistent across IDA database sessions and allows for user-defined defaults. Settings can be loaded from a configuration file, overridden by values stored in the IDA database (IDB), and modified via a graphical dialog.

## Configuration Structure (`config_t`)

The core of the configuration system is the `config_t` structure, defined in [src/config.h:33-45](). This structure holds all configurable parameters for the HRTNG plugin. It is designed to contain only simple scalar types to facilitate its serialization and deserialization as a binary blob. New fields should always be added to the end of the structure to maintain backward compatibility when loading configurations saved by older plugin versions.

```cpp
// src/config.h
struct config_t {
	// !!! here must be only simple scalar types inside because it saved/restored as a binary blob
	// !!! types of members must be compatible with types used by `ask_form` API
	ushort disable_autorename = 0;
	ushort unused = 0; //next checkboxes group may be inserted here
	int logLevel = llNotice;
	int64 align = 0; // new field(s) with zero default value may be put here
	int64 braceBgColor = 0x7f7f7fLL; //aligned to offset 0x10 to keep default value when part of config_t is overwritten by older struct version loading
	int64 align2 = 0; // new field(s) with zero default value may be put here
	uint64 tooPopularFuncCRefCnt = 5; //aligned to offset 0x20
	// !!! add new fields to the end of the struct to keep backward compatibility
	// !!! search "add new config_t fields" comment in `config.cpp`
} ATTR_PACKED(16);
```

The `ATTR_PACKED(16)` attribute ensures that the structure is packed with a 16-byte alignment, which can be important for consistent serialization across different platforms or compiler versions.

### Key Configuration Options

*   `disable_autorename`: A `ushort` flag [src/config.h:36]() that, when set, disables the automatic renaming feature. The configuration file `hrtng.cfg` explicitly states that it is "Not recommended to turn autorename off because some other features rely on it" [bin/cfg/hrtng.cfg:11]().
*   `logLevel`: An `int` [src/config.h:38]() that controls the verbosity of the plugin's logging output. It uses predefined `ll` (Log Level) constants (e.g., `llNotice`, `llDebug`).
*   `tooPopularFuncCRefCnt`: A `uint64` [src/config.h:42]() that defines a threshold for the number of code cross-references (crefs) to a function. If a function exceeds this count, it will not be targeted for name and type propagation, as indicated in [bin/cfg/hrtng.cfg:14-15]().
*   `braceBgColor`: An `int64` [src/config.h:40]() representing the background color for matched braces in the decompiler view. A value of `-1` disables highlighting [bin/cfg/hrtng.cfg:17]().

Sources:
* [src/config.h:33-45]()
* [bin/cfg/hrtng.cfg:11]()
* [bin/cfg/hrtng.cfg:14-15]()
* [bin/cfg/hrtng.cfg:17]()

## Configuration Loading and Saving

The configuration system prioritizes settings stored in the IDA database over default values or those in the `hrtng.cfg` file. This ensures that user-specific changes made through the configuration dialog are persistent for a given IDB.

### Loading Mechanism

The `configLoad()` function [src/config.cpp:42-61]() is responsible for loading the plugin's configuration.

1.  **Load from IDB**: It first attempts to load the configuration from a `netnode` named `"$ hrt options"` [src/config.cpp:33](). If the `netnode` exists and contains a valid `config_t` blob, these settings are used. This mechanism allows settings to be saved and restored with the IDA database. The `valobj` method is used to retrieve the binary data, handling cases where the saved configuration might be from an older plugin version with a smaller `config_t` size [src/config.cpp:49-50]().
2.  **Load from `hrtng.cfg`**: If no configuration is found in the IDB, or if the IDB load fails, `configLoad()` then attempts to read user-defined defaults from the `hrtng.cfg` file [src/config.cpp:56](). This file is typically located in the `bin/cfg/` directory relative to the IDA installation. The `read_config_file` function is used, which parses key-value pairs defined in the file.
3.  **Default Values**: If neither the IDB nor the `hrtng.cfg` file provides a setting, the default values specified in the `config_t` structure definition [src/config.h:33-45]() are used.

### Saving Mechanism

The `configSave()` function [src/config.cpp:63-68]() is called to persist the current configuration. It stores the entire `config_t` structure as a binary blob within a `netnode` named `"$ hrt options"` in the current IDA database. This ensures that any changes made via the configuration dialog are saved with the IDB.

### Configuration Loading Flow

```mermaid
graph TD
    A["Plugin Initialization (configLoad())"] --> B{"Netnode '$ hrt options' exists in IDB?"}
    B -- Yes --> C["Load config_t from Netnode"]
    B -- No --> D{"Read hrtng.cfg file"}
    C --> E["Current config_t = Loaded IDB config"]
    D -- Success --> F["Current config_t = hrtng.cfg values"]
    D -- Failure --> G["Current config_t = config_t defaults"]
    F --> H["Apply hrtng.cfg values (overriding defaults)"]
    G --> H
    H --> I["Configuration Ready"]
    J["User modifies config via configDlg()"] --> K["configSave()"]
    K --> L["Save config_t to Netnode '$ hrt options'"]
```

Sources:
* [src/config.cpp:33]()
* [src/config.cpp:42-61]()
* [src/config.cpp:49-50]()
* [src/config.cpp:56]()
* [src/config.cpp:63-68]()
* [src/config.h:33-45]()

## `hrtng.cfg` File

The `hrtng.cfg` file [bin/cfg/hrtng.cfg]() provides a way to set default configuration values for the HRTNG plugin. It is a plain text file where each line defines a key-value pair. Comments are indicated by `//`.

Example `hrtng.cfg` content:
```
// hrtng plugin

// 0 - Error
// 1 - Warning
// 2 - Notice - important messages and stat
// 3 - Info   - changes made by the plugin
// 4 - Debug
// 5 - Flood  - deep debug meditation
LOGGING_LEVEL = 2

// Not recommended to turn autorename off because some other features rely on it
DISABLE_AUTORENAME = NO

// If number of code xrefs to a proc is greater - the proc will not be target for name & type propagation
TOO_POPULAR_FUNC = 5

// -1 to turn highlight off
MATCHED_BRACE_COLOR = 0x7F7F7F
```

The `config.cpp` file uses an array of `cfgopt_t` structures [src/config.cpp:35-40]() to map string keys from the `hrtng.cfg` file to the corresponding fields in the `config_t` structure.

```cpp
// src/config.cpp
static const cfgopt_t opts[] = {
	cfgopt_t("LOGGING_LEVEL", &cfg.logLevel),
	cfgopt_t("DISABLE_AUTORENAME", &cfg.disable_autorename, 1),
	cfgopt_t("TOO_POPULAR_FUNC", (int*)&cfg.tooPopularFuncCRefCnt),
	cfgopt_t("MATCHED_BRACE_COLOR", (int*)&cfg.braceBgColor)
// !!! add new config_t fields here in arbitrary order
};
```
The `cfgopt_t` constructor takes the configuration key string, a pointer to the `config_t` member, and an optional `int` value for boolean-like options (e.g., `DISABLE_AUTORENAME` maps `NO` to `0` and `YES` to `1`).

Sources:
* [bin/cfg/hrtng.cfg]()
* [src/config.cpp:35-40]()

## Configuration Dialog

The `configDlg()` function [src/config.cpp:71-87]() presents a graphical user interface (GUI) dialog to the user, allowing them to view and modify the current configuration settings. This dialog is built using IDA's `ask_form` API.

The dialog format string [src/config.cpp:75-82]() defines the layout and types of controls for each configuration option:
*   `<Logging level:b:0:>`: A combobox (`b`) for `logLevel`, populated by `LogLevelNames()`.
*   `<#-1 to turn highlighting off#Matching brace color:l::8::>`: A color picker (`l`) for `braceBgColor`, with a tooltip.
*   `<#If number of code xrefs to proc is greater - the proc will not be target for name & type propagation#Too popular cref cnt:D::8::>`: A decimal input field (`D`) for `tooPopularFuncCRefCnt`, with a tooltip.
*   `<#NOT RECOMMENDED#Disable auto~r~ename:C>>`: A checkbox (`C`) for `disable_autorename`, with a tooltip and a hotkey (`~r~`).

After the user interacts with the dialog and confirms their choices, the `ask_form` function updates the `cfg` global variable directly. Subsequently, `configSave()` [src/config.cpp:85]() is called to persist these changes to the IDA database.

### Configuration Dialog Interaction

```mermaid
graph TD
    A["User invokes configDlg()"] --> B["ask_form() displays dialog"]
    B --> C{"User modifies settings"}
    C --> D["User clicks OK"]
    D --> E["ask_form() updates global cfg variable"]
    E --> F["configSave() called"]
    F --> G["cfg saved to IDB netnode"]
    G --> H["Configuration updated and persistent"]
```

Sources:
* [src/config.cpp:71-87]()
* [src/config.cpp:75-82]()
* [src/config.cpp:85]()

## Log Levels

The `logLevel` configuration option [src/config.h:38]() controls the verbosity of the HRTNG plugin's output messages. The available log levels are defined implicitly by the comments in `hrtng.cfg` [bin/cfg/hrtng.cfg:4-8]():

| Level | Name    | Description                               |
| :---- | :------ | :---------------------------------------- |
| 0     | Error   | Critical errors                           |
| 1     | Warning | Non-critical issues                       |
| 2     | Notice  | Important messages and statistics         |
| 3     | Info    | Details about changes made by the plugin  |
| 4     | Debug   | General debugging information             |
| 5     | Flood   | Extremely verbose, deep debug meditation  |

The `LogLevelNames()` function (likely defined in `helpers.cpp` but not provided in the snippet) is used to populate the combobox in the configuration dialog with human-readable names for these levels [src/config.cpp:74](). The `Log()` function (also likely in `helpers.cpp`) checks the current `cfg.logLevel` before emitting a message.

Sources:
* [src/config.h:38]()
* [bin/cfg/hrtng.cfg:4-8]()
* [src/config.cpp:74]()

## Feature Toggles

Some features in HRTNG can be enabled or disabled via configuration options, acting as feature toggles.

*   **`DISABLE_AUTORENAME`**: This `ushort` flag [src/config.h:36]() controls the automatic renaming feature. When set to `1` (or `YES` in `hrtng.cfg`), automatic renaming is disabled. The plugin's documentation explicitly warns against disabling this, as other features may depend on it [bin/cfg/hrtng.cfg:11]().
    *   The `rename.cpp` module (not provided in full, but implied by `rename.h` in `comhelper.cpp` [src/comhelper.cpp:32]()) would likely check this flag before performing renaming operations.
*   **`TOO_POPULAR_FUNC`**: This `uint64` value [src/config.h:42]() acts as a threshold. Functions with a cross-reference count exceeding this value are excluded from name and type propagation [bin/cfg/hrtng.cfg:14-15](). This prevents the plugin from spending excessive time or making undesirable changes to very common or generic functions.

These toggles allow users to fine-tune the plugin's behavior based on their analysis needs and to avoid unintended side effects on certain parts of the IDB.

Sources:
* [src/config.h:36]()
* [src/config.h:42]()
* [bin/cfg/hrtng.cfg:11]()
* [bin/cfg/hrtng.cfg:14-15]()
* [src/comhelper.cpp:32]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [bin/plugins/apilist.txt](bin/plugins/apilist.txt)
- [doc/fix-stack.md](doc/fix-stack.md)
- [doc/struct-shape.md](doc/struct-shape.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ida_plugin.cmake](src/ida_plugin.cmake)
- [src/opt.h](src/opt.h)

</details>



This document provides detailed instructions for building, installing, and configuring the HRTNG (Hex-Rays Tools Next Generation) plugin for IDA Pro. The page covers prerequisites, building the plugin from source, and installing it correctly to ensure all functionality works as expected.

For information about the plugin's features and capabilities, see [Overview](#1). For developer-focused technical documentation, see [Developer Reference](#6).

## Requirements

HRTNG has the following requirements:

- IDA Pro with Hex-Rays decompiler
- IDA SDK version 7.3 or higher (recommended SDK 9.1+)
- A C++ compiler compatible with your IDA SDK version
- CMake (3.10 or higher)
- Git (for cloning the repository and submodules)

```mermaid
flowchart LR
    subgraph "Prerequisites"
        direction TB
        IDA["IDA Pro with\nHex-Rays Decompiler"]
        SDK["IDA SDK ≥ 7.3"]
        CMake["CMake ≥ 3.10"]
        Compiler["C++ Compiler"]
    end
    
    subgraph "Build Tools"
        direction TB
        Git["Git"]
        BuildDir["Build Directory"]
    end
    
    Prerequisites --> BuildTools
    BuildTools --> Build
    
    Build --> Install
```

Sources: [README.md:13-14](), [src/CMakeLists.txt:1-3]()

## Building from Source

### Clone the Repository

First, clone the HRTNG repository with its submodules:

```bash
git clone --depth=1 --recurse-submodules --shallow-submodules https://github.com/KasperskyLab/hrtng.git
```

The `--recurse-submodules` flag is important as HRTNG depends on the `cryptopp-cmake` submodule [README.md:114-115](). If you downloaded the repository without this flag, you can initialize the submodule with:

```bash
cd hrtng
git submodule update --init --recursive
```

Sources: [README.md:114-118]()

### Configure the Build

1. **SDK Setup**: 

   - For IDA-SDK older version 8.5, copy `IDA_DIR/plugins/hexrays_sdk/include/hexrays.hpp` file to the `include` directory of the IDA SDK [README.md:120-121]().
   
   - The `src/CMakeLists.txt` file defines the `IDASDK_VER` and `IDASDK_DIR` variables [src/CMakeLists.txt:5-6](). You can set these via CMake command line or GUI tools. For example, to build for IDA SDK 9.4:

   ```bash
   cmake -B build -S src -D IDASDK_VER=94 -D IDASDK_DIR="/path/to/your/ida-sdk/src"
   ```
   The `IDASDK_VER` variable is used to determine the IDA SDK version, which influences compilation flags and library linking [src/CMakeLists.txt:11-15](), [src/ida_plugin.cmake:107-122]().

2. **Create a build directory and configure the project**:

   ```bash
   mkdir bld && cd bld
   cmake -B build -S src -D IDASDK_VER=94 -D IDASDK_DIR="/path/to/your/ida-sdk/src"
   ```

   You can specify a different SDK version during the CMake configuration by using the `-D IDASDK_VER=<version>` flag.

Sources: [README.md:120-124](), [src/CMakeLists.txt:5-6](), [src/ida_plugin.cmake:11-15](), [src/ida_plugin.cmake:107-122]()

### SDK Modification for Older Versions

**Note**: This step is only required for IDA SDK versions before 9.1.

On the first build attempt with earlier SDK versions, you may encounter an error like:

```
hrtng/src/deob.cpp:912:60: error: 'class rangeset_t' has no member named 'as_rangevec'
    fc.create("tmpfc2", ranges.as_rangevec(), 0);//!!! add line into range.hpp, class rangeset_t: "const rangevec_t &as_rangevec() const { return bag; }"
```

To fix this, edit the `IDA_SDK/include/range.hpp` file, adding the `as_rangevec` function implementation to the `class rangeset_t` declaration:

```cpp
class rangeset_t
{
  rangevec_t bag;
  ...
  public:
  const rangevec_t &as_rangevec() const { return bag; }
  ...
};
```

Sources: [README.md:108-126](), [src/deob.cpp:971-971]()

### Build the Plugin

After configuring the project, build the plugin:

```bash
cmake --build build --config Release
```

This will compile all necessary files and produce the plugin binaries. The build process is configured to use Link Time Optimization (`-flto`) on non-MSVC compilers to reduce binary size [src/CMakeLists.txt:58-60]().

For detailed information on the build system, including CI/CD configurations, refer to [Build System and CI](#2.1).

Sources: [README.md:128-129](), [src/CMakeLists.txt:58-60]()

## Installation

Once the build process completes successfully, you need to install the plugin files to your IDA Pro installation. The runtime layout expects plugin binaries and data files in specific locations.

1.  **Plugin Binaries**: Copy the built plugin binaries (e.g., `hrtng.dll`, `hrtng64.dll` on Windows; `hrtng.so`, `hrtng64.so` on Linux; `hrtng.dylib`, `hrtng64.dylib` on macOS) to the `plugins` directory of your IDA Pro installation. The GitHub Actions workflow renames binaries for specific architectures (e.g., `_x86_64.dylib` for macOS Intel, `_arm64.so` for Linux ARM, `_arm64.dll` for Windows ARM) [build.yml:101-121]().

2.  **Data Files**: Copy the supporting data files `apilist.txt` and `literal.txt` from the `bin/plugins` directory of the HRTNG source to the `plugins` directory of your IDA Pro installation [build.yml:168](). These files are crucial for features like API hash resolution and literal/enum recognition.

```mermaid
flowchart TB
    subgraph "Build Process"
        direction LR
        Clone["Clone Repository\nwith Submodules"]
        ConfigCMake["Configure CMake"]
        ModifySDK["Modify SDK\n(pre-9.1 only)"]
        Build["Build Plugin"]
        
        Clone --> ConfigCMake
        ConfigCMake --> Build
        ModifySDK -.- Build
    end
    
    subgraph "Installation"
        direction LR
        CopyBin["Copy Plugin Binaries\nto IDA plugins dir"]
        CopySupport["Copy Support Files\napilist.txt, literal.txt"]
        
        CopyBin --> CopySupport
    end
    
    Build --> CopyBin
```

For a detailed explanation of the runtime data files and their purpose, see [Runtime Data Files](#2.2).

Sources: [build.yml:101-121](), [build.yml:168](), [bin/plugins/apilist.txt:1-319]()

## Plugin Architecture

The HRTNG plugin integrates deeply with IDA Pro and the Hex-Rays decompiler through multiple components:

```mermaid
graph TD
    subgraph "HRTNG Plugin Integration"
        Plugin["hrtng Plugin"]
        SDK["IDA SDK"]
        HexRays["Hex-Rays Decompiler"]
        
        Plugin -->|Uses| SDK
        Plugin -->|Extends| HexRays
    end
    
    subgraph "Build Dependencies"
        CMake["CMake Build System"]
        CryptoPP["Crypto++ Library"]
    end
    
    CMake -->|Configures| Plugin
    CryptoPP -->|Provides Cryptography| Plugin
```

Sources: [src/CMakeLists.txt:62-70](), [README.md:114-115]()

## Verification and Testing

After installing the plugin, you can verify it's working correctly by:

1. Starting IDA Pro
2. Loading a binary file
3. Looking for HRTNG menu items integrated throughout IDA Pro's menus

HRTNG does not have a centralized menu - its features are distributed throughout IDA's menus to be closer to related functionality. Menu items from the plugin are marked with an "`[hrt]`" prefix [README.md:20-21]().

Some basic features to test:
- Try decompiling a function (Alt+F5) 
- Look for "`[hrt]`" prefixed menu items in context menus within Hex-Rays views
- Check for "`[hrt]`" messages in the output window

Sources: [README.md:20-21]()

## Troubleshooting

### Common Issues

#### Build Error with as_rangevec
If you encounter the error about `as_rangevec()` not being a member of `rangeset_t`, make sure you've followed the SDK modification step for older SDK versions. This issue was noted in `src/deob.cpp` [src/deob.cpp:971-971]().

#### Missing Crypto++ Library
If you see errors related to missing Crypto++ headers or functions, ensure you cloned the repository with the `--recurse-submodules` flag or manually initialized the submodule. The `cryptopp-cmake` submodule is added in `src/CMakeLists.txt` [src/CMakeLists.txt:64]().

#### Incompatible IDA SDK Version
The plugin is designed for IDA SDK 7.3 and higher [README.md:14](). Using an older SDK version may result in build errors or runtime issues. The `IDASDK_VER` variable in `src/CMakeLists.txt` controls which SDK version is targeted [src/CMakeLists.txt:5]().

#### Plugin Not Loading
If the plugin isn't loading in IDA Pro:
- Check the IDA Pro console for error messages
- Verify you've copied both the plugin binary and the supporting files (`apilist.txt` and `literal.txt`)
- Ensure your IDA Pro installation includes the Hex-Rays decompiler
- Check that the plugin architecture (32/64-bit) matches your IDA Pro installation. The `ida_plugin.cmake` script handles the generation of 32-bit and 64-bit binaries based on the `UNI64` flag [src/ida_plugin.cmake:8-11](), [src/ida_plugin.cmake:124-132]().

Sources: [README.md:14](), [src/deob.cpp:971-971](), [src/CMakeLists.txt:5](), [src/CMakeLists.txt:64](), [src/ida_plugin.cmake:8-11](), [src/ida_plugin.cmake:124-132]()

## Advanced Configuration

### Building with Different Compile Options

You can modify the build process by adjusting the CMake options:

1.  **Change SDK Version**:
    ```bash
    cmake -B build -S src -D IDASDK_VER=85 -D IDASDK_DIR="/path/to/your/ida-sdk/src"
    ```
    The `IDASDK_VER` variable is explicitly set in `src/CMakeLists.txt` [src/CMakeLists.txt:5]().

2.  **Enable/Disable LTO (Link Time Optimization)**:
    The plugin uses LTO on non-MSVC compilers by default [src/CMakeLists.txt:58-60](). This is controlled by the `add_compile_options(-flto)` line.

3.  **Custom Crypto++ Configuration**:
    The plugin uses a default configuration for Crypto++ via the `cryptopp-cmake` submodule. You can customize its build options, for example, by setting `CRYPTOPP_BUILD_TESTING` to `OFF` [src/CMakeLists.txt:63]().

Sources: [src/CMakeLists.txt:5](), [src/CMakeLists.txt:58-60](), [src/CMakeLists.txt:63]()

## Platform-Specific Notes

### Windows

-   Visual Studio is the recommended compiler for Windows builds. The GitHub Actions workflow uses `microsoft/setup-msbuild` and `TheMrMilchmann/setup-msvc-dev` for Windows builds [build.yml:66-75]().
-   The `ida_plugin.cmake` script sets specific flags for MSVC builds, including defining `__NT__` [src/ida_plugin.cmake:25]().

### Linux/macOS

-   GCC or Clang can be used for building.
-   The `ida_plugin.cmake` script sets platform-specific flags like `__MAC__` or `__LINUX__` and compiler-specific options for GCC/Clang [src/ida_plugin.cmake:36](), [src/ida_plugin.cmake:49]().
-   Post-build renaming steps are included in the GitHub Actions workflow for macOS Intel and Linux ARM to append architecture suffixes to the plugin files [build.yml:101-110]().

Sources: [build.yml:66-75](), [build.yml:101-110](), [src/ida_plugin.cmake:25](), [src/ida_plugin.cmake:36](), [src/ida_plugin.cmake:49]()

With this guide, you should be able to successfully build, install, and configure the HRTNG plugin for IDA Pro. Once installed, the plugin provides numerous features to enhance your reverse engineering workflow.

---

# Page: Build System and CI

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [bin/plugins/apilist.txt](bin/plugins/apilist.txt)
- [doc/fix-stack.md](doc/fix-stack.md)
- [doc/golang.md](doc/golang.md)
- [doc/struct-shape.md](doc/struct-shape.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/decr.cpp](src/decr.cpp)
- [src/decr.h](src/decr.h)
- [src/ida_plugin.cmake](src/ida_plugin.cmake)
- [src/opt.h](src/opt.h)

</details>



This page details the build system for the HRTNG plugin, focusing on the CMake configuration, the `ida_plugin.cmake` helper, the integration of the Crypto++ submodule, and the continuous integration (CI) pipeline managed by GitHub Actions. The CI setup covers matrix builds for various IDA SDK versions and operating systems, as well as the release packaging process.

## CMake Build System

The HRTNG plugin uses CMake to manage its build process. The primary configuration file is `src/CMakeLists.txt` [src/CMakeLists.txt:1-70](), which defines the project, sets up the IDA SDK paths, and includes a custom CMake module `ida_plugin.cmake` [src/CMakeLists.txt:22]().

### `src/CMakeLists.txt` Overview

The `src/CMakeLists.txt` file performs the following key actions:
*   **Project Definition**: Initializes the CMake project named `hrtng` [src/CMakeLists.txt:2]().
*   **IDA SDK Configuration**:
    *   Defines `IDASDK_VER` (e.g., "94" for IDA 9.4) and `IDASDK_DIR` (path to the IDA SDK) [src/CMakeLists.txt:5-6](). These can be configured via `ccmake`.
    *   Determines if the build is for a 64-bit IDA SDK (`UNI64`) based on `IDASDK_VER` [src/CMakeLists.txt:11-15]().
*   **Build Type**: Forces the build type to `Release` if not explicitly set [src/CMakeLists.txt:17-18]().
*   **RPATH Handling**: Skips RPATH settings to ensure portability [src/CMakeLists.txt:20]().
*   **Plugin Definition**: Calls the `ADD_IDA_PLUGIN` function from `ida_plugin.cmake` to define the `hrtng` target and list all source files [src/CMakeLists.txt:24-55]().
*   **Link-Time Optimization (LTO)**: Enables LTO for non-MSVC compilers to reduce binary size [src/CMakeLists.txt:58-60]().
*   **Crypto++ Submodule Integration**:
    *   Configures the `cryptopp-cmake` submodule to not build tests [src/CMakeLists.txt:63]().
    *   Adds the `cryptopp-cmake` directory as a subdirectory [src/CMakeLists.txt:64]().
    *   Includes Crypto++ headers [src/CMakeLists.txt:65]().
    *   Links the `hrtng` target (and `hrtng_64` if applicable) against the `cryptopp` library [src/CMakeLists.txt:67-70]().

Sources:
*   src/CMakeLists.txt

### `ida_plugin.cmake` Helper Module

The `ida_plugin.cmake` module [src/ida_plugin.cmake:1-134]() is a custom CMake function `ADD_IDA_PLUGIN` [src/ida_plugin.cmake:1]() designed to simplify the creation of IDA Pro plugins. It handles platform-specific compiler flags, linker settings, and IDA SDK library paths.

**`ADD_IDA_PLUGIN` Function Details:**
*   **Includes IDA SDK Headers**: Adds the IDA SDK include directory to the build path [src/ida_plugin.cmake:3]().
*   **Creates Shared Libraries**: Defines the main plugin target (`hrtng`) as a shared library. If `UNI64` is false (meaning both 32-bit and 64-bit plugins are built), it also defines `hrtng_64` [src/ida_plugin.cmake:5-10]().
*   **Sets Target Properties**: Removes the default `lib` prefix for shared libraries [src/ida_plugin.cmake:6-10]().
*   **C++ Standard**: Enforces C++17 standard [src/ida_plugin.cmake:13]().
*   **Compiler Flags**: Sets common and platform-specific compiler flags:
    *   `OPT_CXX_FLAGS`: Includes LTO and visibility settings for non-MSVC compilers [src/ida_plugin.cmake:14]().
    *   `IDA_COMMON_CXX_FLAGS`: Defines `__X64__` and `USE_DANGEROUS_FUNCTIONS` [src/ida_plugin.cmake:15]().
    *   **MSVC**: Configures flags for Windows, including `/std:c++17` and `__NT__` [src/ida_plugin.cmake:25-34]().
    *   **Apple (macOS)**: Configures flags for macOS, including `__MAC__` [src/ida_plugin.cmake:35-47]().
    *   **Linux**: Configures flags for Linux, including `__LINUX__` and specific GCC linker flags for symbol stripping and LTO [src/ida_plugin.cmake:48-61]().
*   **IDA SDK Library Discovery**: Iterates through possible IDA SDK library layouts (plain, compiler, compiler_pro) to locate the correct library directory for the current architecture and platform [src/ida_plugin.cmake:75-96]().
*   **Links IDA SDK Libraries**: Links the plugin target(s) against the appropriate IDA SDK library file (e.g., `ida.lib`, `libida.dylib`, `libida.so`) [src/ida_plugin.cmake:102-122]().
*   **Output Naming**: Sets the output name for the plugin binaries (e.g., `hrtng` and `hrtng64` for 32-bit and 64-bit versions respectively) [src/ida_plugin.cmake:126-132]().

Sources:
*   src/ida_plugin.cmake
*   src/CMakeLists.txt

### Crypto++ Submodule

The HRTNG plugin utilizes the Crypto++ library for cryptographic operations, particularly for string decryption functionalities implemented in `src/decr.cpp` [src/decr.cpp:41-49](). The Crypto++ library is integrated as a Git submodule located at `src/cryptopp-cmake` [src/CMakeLists.txt:64]().

The submodule is configured in `.gitmodules` [src/.gitmodules:1-3]() to point to `https://github.com/abdes/cryptopp-cmake`. During the build process, CMake is instructed to not build the Crypto++ testing suite by setting `CRYPTOPP_BUILD_TESTING OFF` [src/CMakeLists.txt:63](). The necessary include directories are added, and the `hrtng` target is linked against the `cryptopp` library [src/CMakeLists.txt:65-70]().

Sources:
*   .gitmodules
*   src/CMakeLists.txt
*   src/decr.cpp

## GitHub Actions CI Pipeline

The CI pipeline for HRTNG is defined in `.github/workflows/build.yml` [/.github/workflows/build.yml:1-181]() and automates the build, testing, and release packaging of the plugin across multiple platforms and IDA SDK versions.

### CI Workflow Trigger

The workflow is triggered on:
*   `push` events to the `master` branch.
*   `push` events for tags matching `v*` (e.g., `v1.0.0`).
*   `pull_request` events targeting the `master` branch.
[/.github/workflows/build.yml:3-9]()

### Build Job Matrix

The `build` job [/.github/workflows/build.yml:17-134]() uses a build matrix to compile the plugin for various combinations of operating systems and IDA SDK versions.

**Operating Systems (`os` matrix):**
*   `ubuntu-latest` (Linux x64) [/.github/workflows/build.yml:29-31]()
*   `ubuntu-24.04-arm` (Linux ARM64) [/.github/workflows/build.yml:32-34]()
*   `windows-2022` (Windows x64) [/.github/workflows/build.yml:35-37]()
*   `windows-11-arm` (Windows ARM64) [/.github/workflows/build.yml:38-40]()
*   `macos-latest` (macOS ARM64) [/.github/workflows/build.yml:41-43]()
*   `macos-15-intel` (macOS x64) [/.github/workflows/build.yml:44-46]()

**IDA SDK Versions (`ida` matrix):**
*   "9.2" (tag `v9.2.0-release`) [/.github/workflows/build.yml:48-50]()
*   "9.3" (tag `v9.3.1-release`) [/.github/workflows/build.yml:51-53]()
*   "9.4" (tag `v9.4.0-release`) [/.github/workflows/build.yml:54-56]()

**Exclusions:**
*   Windows ARM builds are excluded due to a known Crypto++ issue [/.github/workflows/build.yml:58-59]().
*   Linux ARM builds for IDA 9.2 are excluded [/.github/workflows/build.yml:60-63]().

#### Build Steps:
1.  **Setup MSBuild/Visual Studio**: For Windows builds, sets up the necessary MSBuild and Visual Studio environment [/.github/workflows/build.yml:66-75]().
2.  **Checkout Code**: Checks out the repository and recursively fetches submodules (including `src/cryptopp-cmake`) [/.github/workflows/build.yml:77-81]().
3.  **Download IDA SDK**: Clones the Hex-Rays IDA SDK repository and checks out the specific version tag required by the matrix [/.github/workflows/build.yml:83-88]().
4.  **Setup CMake**: Installs CMake version `3.28.x` [/.github/workflows/build.yml:90-93]().
5.  **Build**: Executes CMake to configure and build the project in `Release` mode, passing the `IDASDK_VER` and `IDASDK_DIR` variables [/.github/workflows/build.yml:95-99]().
6.  **Post-build Rename**: Renames the output plugin files for specific architectures (e.g., `_x86_64.dylib` for macOS Intel, `_arm64.so` for Linux ARM, `_arm64.dll` for Windows ARM) to ensure correct naming conventions [/.github/workflows/build.yml:101-121]().
7.  **Collect Artifacts**: Copies the built plugin binaries to an `artifacts` directory [/.github/workflows/build.yml:123-127]().
8.  **Upload Artifacts**: Uploads the collected binaries as a GitHub Action artifact, named `hrtng-ida<version>-<os_name>` [/.github/workflows/build.yml:129-133]().

### Release Job

The `release` job [/.github/workflows/build.yml:135-181]() runs only when a tag matching `v*` is pushed. It depends on the `build` job completing successfully.

#### Release Steps:
1.  **Checkout Code**: Checks out the repository [/.github/workflows/build.yml:150-153]().
2.  **Download All Artifacts**: Downloads all artifacts generated by the `build` job for the specific IDA version [/.github/workflows/build.yml:155-159]().
3.  **Create Archive**:
    *   Copies additional files like `logo.jpg`, `README.md`, `CHANGELOG.md`, and `bin/plugins/*.txt` into the `artifacts` directory [/.github/workflows/build.yml:163-166]().
    *   Modifies `ida-plugin.json` to set the `idaVersions` field to match the current IDA version [/.github/workflows/build.yml:167]().
    *   Creates a ZIP archive named `hrtng-ida<version>.zip` containing all collected files [/.github/workflows/build.yml:168-172]().
4.  **Upload Release Assets**: Uploads the generated ZIP archive as a release asset to the GitHub release associated with the tag [/.github/workflows/build.yml:174-179]().

### CI Workflow Diagram

```mermaid
graph TD
    A[Push to master / Tag v* / PR to master] --> B{GitHub Actions Workflow Trigger};

    subgraph Build Job (Matrix)
        B --> C{Setup Environment};
        C --> D[Checkout Code & Submodules];
        D --> E[Download IDA SDK];
        E --> F[Setup CMake];
        F --> G[Build Plugin (cmake --build)];
        G --> H{Post-build Rename};
        H --> I[Collect Artifacts];
        I --> J[Upload Artifacts];
    end

    subgraph Release Job (Conditional: on Tag v*)
        J --> K{Release Job Trigger (needs Build)};
        K --> L[Checkout Code];
        L --> M[Download All Artifacts];
        M --> N[Prepare Release Archive (add docs, modify ida-plugin.json)];
        N --> O[Create ZIP Archive];
        O --> P[Upload Release Assets to GitHub Release];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#ccf,stroke:#333,stroke-width:1px
    style I fill:#ccf,stroke:#333,stroke-width:1px
    style J fill:#ccf,stroke:#333,stroke-width:1px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:1px
    style M fill:#ccf,stroke:#333,stroke-width:1px
    style N fill:#ccf,stroke:#333,stroke-width:1px
    style O fill:#ccf,stroke:#333,stroke-width:1px
    style P fill:#ccf,stroke:#333,stroke-width:1px
```
**Diagram: GitHub Actions CI Workflow**

Sources:
*   .github/workflows/build.yml

### Build System Components Interaction

```mermaid
graph TD
    A[User/CI Trigger] --> B(src/CMakeLists.txt);

    subgraph CMake Configuration
        B --> C{IDASDK_VER & IDASDK_DIR};
        B --> D(src/ida_plugin.cmake);
        D --> E[Platform-specific Compiler/Linker Flags];
        D --> F[IDA SDK Library Discovery];
    end

    subgraph Dependencies
        B --> G[src/cryptopp-cmake Submodule];
        G --> H[Crypto++ Library];
    end

    subgraph Build Process
        B --> I[Source Files (e.g., src/hrtng.cpp, src/decr.cpp)];
        I --> J[Compilation];
        F --> K[Linking with IDA SDK Libraries];
        H --> K;
        J --> L[Plugin Binary (hrtng.dll/so/dylib)];
    end

    subgraph CI Pipeline (GitHub Actions)
        A --> M[.github/workflows/build.yml];
        M --> N{Build Job (Matrix)};
        N --> O[Download IDA SDK];
        N --> P[CMake Build Command];
        P --> L;
        N --> Q[Post-build Renaming];
        Q --> R[Artifact Collection];
        R --> S[Artifact Upload];
        S --> T{Release Job (on Tag)};
        T --> U[Download Artifacts];
        U --> V[Package Release (ZIP)];
        V --> W[Upload Release Assets];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#ccf,stroke:#333,stroke-width:1px
    style I fill:#ccf,stroke:#333,stroke-width:1px
    style J fill:#ccf,stroke:#333,stroke-width:1px
    style K fill:#ccf,stroke:#333,stroke-width:1px
    style L fill:#ccf,stroke:#333,stroke-width:1px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:1px
    style O fill:#ccf,stroke:#333,stroke-width:1px
    style P fill:#ccf,stroke:#333,stroke-width:1px
    style Q fill:#ccf,stroke:#333,stroke-width:1px
    style R fill:#ccf,stroke:#333,stroke-width:1px
    style S fill:#ccf,stroke:#333,stroke-width:1px
    style T fill:#bbf,stroke:#333,stroke-width:2px
    style U fill:#ccf,stroke:#333,stroke-width:1px
    style V fill:#ccf,stroke:#333,stroke-width:1px
    style W fill:#ccf,stroke:#333,stroke-width:1px
```
**Diagram: HRTNG Build System and CI Interaction**

Sources:
*   src/CMakeLists.txt
*   src/ida_plugin.cmake
*   .github/workflows/build.yml
*   .gitmodules

---

# Page: Runtime Data Files

# Runtime Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/add2merge.sh](bin/add2merge.sh)
- [bin/idc/dump_strings.idc](bin/idc/dump_strings.idc)
- [bin/idc/merge_types.idc](bin/idc/merge_types.idc)
- [bin/plugins/notepad-md.py](bin/plugins/notepad-md.py)
- [doc/refactoring.md](doc/refactoring.md)
- [doc/rename-func.md](doc/rename-func.md)
- [src/apihashes.cpp](src/apihashes.cpp)
- [src/lit.cpp](src/lit.cpp)
- [src/rename.h](src/rename.h)

</details>



This page details the various data files and helper scripts that HRTNG utilizes at runtime. These files are crucial for the plugin's functionality, ranging from configuration and API hash resolution to literal recognition and type merging.

## Configuration File: `bin/cfg/hrtng.cfg`

The `hrtng.cfg` file is the primary configuration file for the HRTNG plugin. It allows users to customize various aspects of the plugin's behavior, including enabling/disabling features, setting log levels, and defining specific parameters for different analysis modules. While the content of this file is not provided, its existence and role are implied by the "Configuration System" overview [1.2. Configuration System]().

Sources:
- [1.2. Configuration System]()

## API List: `bin/plugins/apilist.txt`

The `apilist.txt` file serves as a database for API hash resolution. It contains a list of known API functions and their corresponding hash values, which HRTNG uses to identify dynamically resolved API calls in analyzed binaries. The `src/apihashes.cpp` file implements various hashing algorithms used to generate and match these API hashes.

The `apihashes.cpp` file defines several static hash functions, each implementing a different hashing algorithm:
- `Custom_HashFunction`: A custom 32-bit hash function [src/apihashes.cpp:35-47]()
- `Ror_HashFunction`: A Rotate Right (ROR) based hash function [src/apihashes.cpp:50-60]()
- `RorUp_HashFunction`: A ROR-based hash function that converts characters to uppercase [src/apihashes.cpp:64-79]()
- `Metasploit_HashFunction`: A hash function mimicking Metasploit's API hashing, which combines library and API name hashes [src/apihashes.cpp:113-116]()
  - `Metasploit_HashLibName`: Hashes the library name, converting to uppercase [src/apihashes.cpp:83-96]()
  - `Metasploit_HashAPI`: Hashes the API name [src/apihashes.cpp:99-111]()
- `RolXor_HashFunction`: A Rotate Left (ROL) and XOR based hash function [src/apihashes.cpp:119-133]()
- `crc32_HashFunc`: A CRC32 hash function [src/apihashes.cpp:136-151]()
- `sdbm_djb_hash`: Implements an SDBM/DJB-like hash function [src/apihashes.cpp:156-166]()
- `fnv1a_hash`: Implements the FNV-1a hash algorithm [src/apihashes.cpp:168-177]()
- `murmur3_HashFunc`: Implements the Murmur3 hash algorithm [src/apihashes.cpp:180-219]()
- `halfMD5_HashFunc`: Uses a partial MD5 hash [src/apihashes.cpp:222-233]()

All 32-bit hash values are stored as 64-bit sign-extended values using the `HASH32to64` macro [src/apihashes.cpp:31]().

```mermaid
graph TD
    A["bin/plugins/apilist.txt"] --> B{API Hash Resolution};
    B --> C["src/apihashes.cpp"];
    C --> D["Custom_HashFunction()"];
    C --> E["Ror_HashFunction()"];
    C --> F["RorUp_HashFunction()"];
    C --> G["Metasploit_HashFunction()"];
    C --> H["RolXor_HashFunction()"];
    C --> I["crc32_HashFunc()"];
    C --> J["sdbm_djb_hash()"];
    C --> K["fnv1a_hash()"];
    C --> L["murmur3_HashFunc()"];
    C --> M["halfMD5_HashFunc()"];
    G --> G1["Metasploit_HashLibName()"];
    G --> G2["Metasploit_HashAPI()"];
```
**Diagram: API Hash Resolution Process**

Sources:
- [src/apihashes.cpp:1-233]()

## Literal Database: `literal.txt`

The `literal.txt` file defines a database of literal values, which HRTNG uses to recognize and annotate constants in decompiled code. This is particularly useful for identifying well-known constants, enum members, or bit flags. The `src/lit.cpp` file is responsible for parsing and utilizing this database.

The format of `literal.txt` is structured as follows [src/lit.cpp:33-39]():
1.  **Function or Structure Definition**: Starts with `FunctionName` or `STRUCT StructName` at the beginning of a line.
2.  **Argument/Field Definition**: Follows with `<space> [FuncArgumentNumber | StructFieldName] <space> [Type]`.
    - `FuncArgumentNumber`: `1` for the first argument, `0` for the return value.
    - `Type`: `enum` for exclusive values, `bits` for values that can be combined with bitwise OR.
3.  **Literal Definition**: Follows with `<space> <space> [LiteralName] <space> [Value]`.
4.  **Empty Line**: Separates different function or structure definitions.

The `literal_db` class [src/lit.cpp:83-231]() in `src/lit.cpp` handles loading and querying this database.
- `a2litval()`: Converts a string representation of a value to `litval_t` (uint64) [src/lit.cpp:44-61]().
- `lit_arg_t`: Represents an argument with its number, exclusivity, and associated literals [src/lit.cpp:63-68]().
- `lit_field_t`: Represents a structure field with its name, exclusivity, and associated literals [src/lit.cpp:73-78]().
- `literals_t`: A map from `litval_t` (value) to `qstring` (literal name) [src/lit.cpp:42]().
- `m_functions`: Stores function-related literals [src/lit.cpp:85]().
- `m_structures`: Stores structure-related literals [src/lit.cpp:86]().
- `load()`: Parses the `literal.txt` file line by line, populating `m_functions` and `m_structures` [src/lit.cpp:130-229](). It handles different loading stages (`ldFuncOrStruc`, `ldArg`, `ldFld`, `ldLit`) [src/lit.cpp:118-123]() and reports errors using `ll_error()` [src/lit.cpp:125-128]().

```mermaid
graph TD
    A["literal.txt"] --> B["literal_db::load()"];
    B --> C{Parse Line};
    C -- "Function/Struct Name" --> D["m_functions (lit_funcs_t)"];
    C -- "Function/Struct Name" --> E["m_structures (lit_structs_t)"];
    C -- "Argument/Field Definition" --> F["lit_arg_t / lit_field_t"];
    C -- "Literal Definition" --> G["literals_t (value -> name)"];
    D -- "find_func()" --> H["lit_func_t"];
    E -- "find_struct()" --> I["lit_struct_t"];
    H -- "find_arg()" --> J["lit_arg_t"];
    I -- "find_field()" --> K["lit_field_t"];
    J --> L["literals_t"];
    K --> M["literals_t"];
    L -- "Value Lookup" --> N["Literal Name"];
    M -- "Value Lookup" --> O["Literal Name"];
```
**Diagram: Literal Database Loading and Usage**

Sources:
- [src/lit.cpp:1-244]()

## IDC Scripts

HRTNG includes several IDC scripts to automate tasks and extend IDA's functionality.

### `bin/idc/merge_types.idc`

This script is designed for interactively merging accumulated type information (especially structures) across multiple IDA databases. This is useful in scenarios where analysis is performed on different samples, and the type information needs to be consolidated.

The workflow for `merge_types.idc` involves [bin/idc/merge_types.idc:20-31]():
1.  Dumping type information from an IDB to an IDC file (`File -> Produce file -> Dump typeinfo to IDC file`).
2.  Importing type information from a previously generated IDC file into a new IDB (`File -> Script file`).
3.  Converting the dumped IDC file using `add2merge.sh` to replace `SetType` with `merge_type` and `add_struc_member` with `merge_struc_member`, and to initialize the merge process.
4.  Running the converted IDC file in an IDB to merge types, with interactive prompts for conflicts.

Key functions in `merge_types.idc`:
- `init_merge_types()`: Initializes the `all` global variable, which controls automatic answering of prompts [bin/idc/merge_types.idc:38-41]().
- `isBadName()`: Checks if a given name is considered "bad" (e.g., `fld_`, `field_`, `sub_`, `psub_`, `gap_`) [bin/idc/merge_types.idc:43-57]().
- `ask_all()`: Prompts the user to decide whether to apply the same answer to all subsequent questions [bin/idc/merge_types.idc:60-67]().
- `merge_struc_member()`: Attempts to add a structure member. If a conflict arises (e.g., name already exists or offset conflict), it interactively prompts the user for resolution, potentially renaming existing members or replacing them [bin/idc/merge_types.idc:71-150]().
- `merge_type()`: Attempts to apply a type to an address. If a type already exists, it prompts the user to replace it [bin/idc/merge_types.idc:152-188]().

```mermaid
graph TD
    A["IDA IDB 1"] -- "Dump Typeinfo" --> B["typeinfo1.idc"];
    C["IDA IDB 2"] -- "Dump Typeinfo" --> D["typeinfo2.idc"];
    B -- "add2merge.sh" --> E["mtypeinfo1.idc"];
    D -- "add2merge.sh" --> F["mtypeinfo2.idc"];
    E -- "Run Script in IDA" --> G["IDA IDB (Merged Types)"];
    F -- "Run Script in IDA" --> G;

    subgraph merge_types.idc
        G1["init_merge_types()"]
        G2["merge_struc_member()"]
        G3["merge_type()"]
        G4["isBadName()"]
        G5["ask_all()"]
    end

    E --> G1;
    F --> G1;
    G1 --> G2;
    G1 --> G3;
    G2 --> G4;
    G2 --> G5;
    G3 --> G5;
```
**Diagram: Type Merging Workflow with `merge_types.idc`**

Sources:
- [bin/idc/merge_types.idc:1-188]()

### `bin/add2merge.sh`

This is a shell script that automates the modification of an IDC file generated by IDA's "Dump typeinfo to IDC file" feature. It uses `sed` to perform several replacements [bin/add2merge.sh:2]():
- Replaces `SetType` with `merge_type`.
- Replaces `add_struc_member` with `merge_struc_member`.
- Replaces `idc.idc` with `merge_types.idc`.
- Inserts a call to `init_merge_types()` at the beginning of the `main` function.

This script prepares the IDC file for use with `merge_types.idc`, enabling the interactive merging functionality.

Sources:
- [bin/add2merge.sh:1-2]()

### `bin/idc/dump_strings.idc`

This IDC script is designed for batch mode execution to dump various information from an IDA database. It disables auto-analysis and then calls HRTNG-provided functions to dump strings, names, and comments.

The script's `main()` function [bin/idc/dump_strings.idc:6-16]():
1.  Disables IDA's auto-analysis by modifying `INFFL_AUTO` flag [bin/idc/dump_strings.idc:7-9]().
2.  Calls `dump_strings()`, `dump_names()`, and `dump_comments()`. These functions are provided by the HRTNG plugin itself, indicating an extension of IDA's IDC capabilities.
3.  Exits IDA with a success code [bin/idc/dump_strings.idc:15]().

This script is typically run from the command line using `idat -A -Sdump_strings.idc $1`.

Sources:
- [bin/idc/dump_strings.idc:1-16]()

## Markdown Notepad Helper: `bin/plugins/notepad-md.py`

The `notepad-md.py` script is an IDA Python plugin that renders the content of IDA's "Database notepad" as Markdown in a docked viewer. This enhances the readability and organization of notes within IDA.

Key components of `notepad-md.py`:
- `mdnp` class: Inherits from `ida_kernwin.PluginForm` and creates a `QTextEdit` widget to display Markdown.
  - `OnCreate()`: Initializes the UI, sets up a `QTextEdit` as read-only, and calls `loadText()` to populate it [bin/plugins/notepad-md.py:20-32]().
  - `loadText()`: Retrieves the text from IDA's notepad using `ida_nalt.get_ida_notepad_text()` and sets it as Markdown content for the `QTextEdit` [bin/plugins/notepad-md.py:34-36]().
  - `OnClose()`: Cleans up the global `mdnpForm` instance [bin/plugins/notepad-md.py:38-40]().
- `mdnpPlugin` class: Inherits from `ida_idaapi.plugin_t` and defines the plugin's metadata.
  - `wanted_name`: "[hrt] markdown notepad" [bin/plugins/notepad-md.py:46]().
  - `wanted_hotkey`: "Ctrl-Shift-F7" for refreshing the view [bin/plugins/notepad-md.py:47]().
  - `run()`: Shows the `mdnp` form, opens the notepad window, and docks the Markdown viewer to the right of the notepad [bin/plugins/notepad-md.py:53-61](). If the form already exists, it just refreshes the text [bin/plugins/notepad-md.py:60]().

```mermaid
graph TD
    A["IDA Database Notepad"] -- "Text Content" --> B["ida_nalt.get_ida_notepad_text()"];
    B --> C["mdnp::loadText()"];
    C --> D["QtWidgets.QTextEdit::setMarkdown()"];
    D --> E["Markdown Viewer (Docked)"];
    F["User Hotkey (Ctrl-Shift-F7)"] --> G["mdnpPlugin::run()"];
    G -- "Show/Refresh" --> E;
```
**Diagram: Markdown Notepad Plugin Flow**

Sources:
- [bin/plugins/notepad-md.py:1-67]()

---

# Page: Core Features Overview

# Core Features Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/plugins/literal.txt](bin/plugins/literal.txt)

</details>



This document provides a summary of the main capabilities of the HRTNG (Hex-Rays Tools Next Generation) plugin. HRTNG extends IDA Pro and Hex-Rays decompiler with powerful features for reverse engineering complex software, particularly focusing on deobfuscation, type inference, structure analysis, and string decryption. For specific details on individual features, please refer to their dedicated wiki pages.

## Core Systems Architecture

HRTNG is organized as a collection of interconnected systems that enhance different aspects of the reverse engineering process. Each system targets specific challenges faced during the analysis of complex software.

```mermaid
flowchart TB
    subgraph "HRTNG Plugin Core Systems"
        CodeAnalysis["Code Analysis Systems"]
        TypeManagement["Type Management Systems"]
        DecryptionSystems["String & Data Decryption"]
        UIExtensions["IDA UI Extensions"]
    end

    CodeAnalysis --> Deobfuscation["Deobfuscation Pipeline"]
    CodeAnalysis --> CodeRecognition["Code Recognition"]
    
    TypeManagement --> StructManip["Structure Manipulation"]
    TypeManagement --> TypeInference["Type Inference"]
    TypeManagement --> MSIG["Microcode Signatures"]
    
    DecryptionSystems --> StringDetection["String Detection"]
    DecryptionSystems --> Decryptors["Decryption Methods"]
    DecryptionSystems --> Appcall["Appcall System"]
    
    UIExtensions --> MenuIntegration["IDA Menu Integration"]
    UIExtensions --> ContextMenus["Context Menus"]
    UIExtensions --> CustomViews["Custom Views"]
    
    User(["Reverse Engineer"]) -.-> UIExtensions
    UIExtensions -.-> CodeAnalysis
    UIExtensions -.-> TypeManagement
    UIExtensions -.-> DecryptionSystems
```

Sources: [src/hrtng.cpp:45-61](), [README.md:17-89]()

## Deobfuscation Features

HRTNG provides a comprehensive set of deobfuscation tools that operate at different levels of the Hex-Rays decompilation process. The deobfuscation pipeline hooks into the Hex-Rays maturity stages to optimize and transform obfuscated code into more readable representations.

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Decompiler["Hex-Rays Decompiler"]
    
    subgraph "HRTNG Deobfuscation Pipeline"
        direction TB
        Preprocess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizers"]
        Unflat["Control Flow Unflattener"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
        ConstRepl["Literal Replacement"]
        PostProcess["deob_postprocess"]
    end
    
    Decompiler --> Preprocess
    Preprocess --> PreOpt
    PreOpt --> MicroOpt
    MicroOpt --> Unflat
    MicroOpt --> Deinline
    MicroOpt --> ApiHash
    MicroOpt --> ConstRepl
    ConstRepl --> PostProcess
    PostProcess --> Output["Deobfuscated Code"]
```

### Key Deobfuscation Components:

1.  **Control Flow Unflattening**: Recovers original program flow from flattened control structures commonly used in obfuscated code. This feature identifies and eliminates dispatcher patterns to restore natural control flow. For details, see [Control Flow Unflattening](#4.1).

2.  **De-inlining**: Detects code patterns that represent inlined functions and extracts them into separate logical units, making the code more readable and modular. For details, see [De-inlining](#4.2).

3.  **API Hash Resolution**: Automatically identifies API function hashes and resolves them to actual function names, revealing the purpose of obfuscated API calls. For details, see [API Hash Resolution](#4.4).

4.  **Microcode Optimizers**: Applies various optimizations at the microcode level to simplify obfuscated constructs into more readable equivalents. For details, see [Microcode Optimization](#4.3).

Sources: [src/hrtng.cpp:55-58](), [README.md:38-42]()

## Type Management and Analysis

HRTNG provides comprehensive tools for type management and analysis, which are essential for understanding complex data structures in binary code.

```mermaid
graph TD
    subgraph "Type Management System"
        Structs["Structure Analysis"]
        TypeRecog["Type Recognition"]
        TypeProp["Type Propagation"]
        MSIG["Microcode Signatures"]
    end
    
    Structs --> StructOps["Structure Operations"]
    Structs --> VTables["VTBL Creation"]
    Structs --> StructBuilder["Interactive Structure Builder"]
    
    TypeRecog --> ShapeRecog["Type Shape Recognition"]
    TypeRecog --> VarReuse["Variable Reuse Detection"]
    TypeRecog --> TypeCast["Type Casting Tools"]
    
    TypeProp --> VariableRename["Automatic Variable Renaming"]
    TypeProp --> LiteralEnum["Literal/Enum Recognition"]
    
    MSIG --> MSIGCreate["Create Signatures"]
    MSIG --> MSIGMatch["Match Functions to Signatures"]
    MSIG --> MSIGApply["Apply Type Information"]
    
    BinaryCode["Binary Code"] --> Structs
    BinaryCode --> TypeRecog
    BinaryCode --> MSIG
    
    Structs --> TypeProp
    TypeRecog --> TypeProp
    MSIG --> TypeProp
    
    TypeProp --> DecompiledCode["Enhanced Decompiled Code"]
```

### Key Type Management Components:

1.  **Variable Renaming System**: Automatically renames local and global variables, function arguments, and struct members based on heuristics and type propagation. This system aims to improve the readability of decompiled code by assigning meaningful names. For details, see [Variable Renaming System](#3.1).

2.  **Structure Analysis and Manipulation**: Provides tools for creating, extracting, and unpacking structures. It includes features for recognizing structure shapes, generating virtual function tables (VTBLs), and resolving virtual calls to enhance object-oriented analysis. For details, see [Structure Analysis and Manipulation](#3.2).

3.  **Microcode Signatures (MSIG)**: A system for generating and matching microcode signatures to identify known functions and propagate type information across the IDB. It also supports exporting FLIRT patterns. For details, see [Microcode Signatures (MSIG)](#3.3).

4.  **Literals, Enums and Type Casting**: Facilitates the recognition of numeric literals as enums or constants using a `literal.txt` database. It also provides tools for recasting types, performing usercall analysis, and editing argument/return types. For details, see [Literals, Enums and Type Casting](#3.5).

Sources: [src/hrtng.cpp:46-47](), [src/hrtng.cpp:59-62](), [README.md:48-56](), [CHANGELOG.md:11-12](), [CHANGELOG.md:26-32](), [CHANGELOG.md:157-162](), [bin/plugins/literal.txt:1-10]()

## String Decryption and Analysis

HRTNG includes powerful tools for detecting, analyzing, and decrypting strings in various formats and encodings.

```mermaid
flowchart TD
    subgraph "String Analysis & Decryption System"
        StringDetection["String Detection"]
        Decryptors["Decryption Methods"]
        ResultManagement["Result Management"]
    end
    
    StringDetection --> StackStrings["Stack-based Strings"]
    StringDetection --> ArrayStrings["Array-based Strings"]
    StringDetection --> GoStrings["Go Strings"]
    StringDetection --> ConstantStrings["Constants as Strings"]
    
    Decryptors --> InternalDecryptors["Internal Decryptors (decr.cpp)"]
    Decryptors --> AppCallSystem["Appcall System"]
    
    InternalDecryptors --> SimpleAlgorithms["Simple Algorithms"]
    InternalDecryptors --> CryptoPP["Crypto++ Library"]
    
    SimpleAlgorithms --> XORModule["XOR"]
    SimpleAlgorithms --> AddModule["Addition/Subtraction"]
    
    CryptoPP --> AESModule["AES"]
    CryptoPP --> RC4Module["RC4"]
    
    AppCallSystem --> DebuggerExecution["Execute in Debugger"]
    AppCallSystem --> MassDecryption["Mass String Decryption"]
    
    ResultManagement --> ResultsView["Results View"]
    ResultManagement --> Patching["Patch Database"]
    ResultManagement --> Comments["Add Comments"]
    
    StringDetection --> Decryptors
    Decryptors --> ResultManagement
```

### Key String Decryption Components:

1.  **String Decryption and Analysis**: Supports reconstruction of stack and array-based strings, decryption using built-in algorithms (e.g., via `decr.cpp` and Crypto++), and appcall-driven mass decryption. It also includes specific support for Go strings and string dumping. For details, see [String Decryption and Analysis](#3.4).

Sources: [src/hrtng.cpp:48-50](), [src/appcall.cpp:20-25](), [README.md:32-36](), [CHANGELOG.md:25]()

## Refactoring and Code Readability

HRTNG offers several features aimed at improving the overall readability and structure of decompiled code, facilitating easier analysis and understanding.

1.  **Refactoring and Code Readability**: Provides tools for global find and replace operations, variable reuse detection, and union creation. It also includes features like "invert if" statements, detection of hidden assignments, an extended xrefs view, and a ctree graph viewer to aid in code comprehension. For details, see [Refactoring and Code Readability](#3.6).

Sources: [README.md:44](), [README.md:57](), [README.md:78](), [README.md:90](), [CHANGELOG.md:171-172](), [CHANGELOG.md:151-155](), [CHANGELOG.md:61-62](), [CHANGELOG.md:137-138]()

## Feature Integration with IDA Pro

HRTNG's features are deeply integrated into the IDA Pro interface, making them easily accessible through various UI elements.

| Feature Category | Menu Integration | Context Menu | Hotkeys | Custom Views |
|------------------|------------------|--------------|---------|--------------|
| Deobfuscation | View/Open subviews/Decompile obfuscated code | [hrt] Enable/Disable Unflattener | Alt-F5 | - |
| Structure Analysis | Edit/Structs/Create struct from selection | [hrt] Open structure builder | Shift-S | Structure Builder View |
| String Decryption | - | [hrt] Build stack string<br>[hrt] Decrypt string | B, Shift-B, D | Appcall Results View |
| Type Management | - | [hrt] Recognize var type shape<br>[hrt] Unite var reuse | T | - |
| Code Recognition | - | [hrt] Add/Edit/Accept MSIG | - | - |
| API Hash Resolution | Edit/Other/Turn on APIhashes scan | - | - | - |
| Microcode Analysis | - | - | - | Microcode Explorer |
| Refactoring | Edit/Refactoring | - | - | Refactoring Window |

Sources: [src/hrtng.cpp:154-194](), [src/hrtng.cpp:296-311](), [README.md:20-89](), [CHANGELOG.md:15-16](), [CHANGELOG.md:171-172]()

## Feature Activation Points

HRTNG features can be activated at different points in the reverse engineering workflow, depending on the context and the specific analysis need.

```mermaid
graph TD
    subgraph "IDA Pro Interface"
        MainMenu["Main Menu"]
        FunctionView["Function View"]
        PseudocodeView["Pseudocode View"]
        DisasmView["Disassembly View"]
        StructureView["Structures View"]
    end
    
    MainMenu --> DeobfuscatedCode["Decompile Obfuscated Code"]
    MainMenu --> APIScan["API Hash Scanning"]
    
    PseudocodeView --> StructureAnalysis["Structure Analysis Tools"]
    PseudocodeView --> TypeRecognition["Type Recognition"]
    PseudocodeView --> VarRenaming["Variable Renaming"]
    PseudocodeView --> StringDecrypt["String Decryption"]
    PseudocodeView --> MSIGFeatures["MSIG Operations"]
    PseudocodeView --> Refactoring["Refactoring (Global Find & Replace)"]
    
    DisasmView --> VirtualCalls["Virtual Call Analysis"]
    DisasmView --> DataPatching["Data Patching Tools"]
    
    StructureView --> StructureBuilder["Structure Builder"]
    StructureView --> VTABLECreation["VTABLE Creation"]
    
    User(["Reverse Engineer"]) --> MainMenu
    User --> PseudocodeView
    User --> DisasmView
    User --> StructureView
```

Sources: [src/hrtng.cpp:199-294](), [README.md:17-89](), [CHANGELOG.md:171-172]()

## Integration with Hex-Rays Decompiler

HRTNG hooks into several stages of the Hex-Rays decompilation process to provide its enhanced functionality.

| Decompilation Stage | HRTNG Integration | Purpose |
|---------------------|-------------------|---------|
| MMAT_GENERATED | deob_preprocess | Apply initial transformations before optimization |
| MMAT_PREOPTIMIZED | deob_preoptimized, microcode optimizers | Apply optimization patterns for obfuscated code |
| MMAT_LOCOPT | Control flow unflattening | Restore natural control flow structure |
| MMAT_CALLS | API hash resolution | Resolve function hashes to actual API names |
| MMAT_GLBOPT | De-inlining | Detect and extract inlined functions |
| Post-decompilation | Literal replacement, Variable renaming | Improve readability of final pseudocode |

Sources: [src/hrtng.cpp:56-57](), [README.md:38-42]()

## Conclusion

HRTNG provides a comprehensive suite of tools that significantly enhance IDA Pro and Hex-Rays decompiler capabilities for reverse engineering complex and obfuscated software. By combining deobfuscation, type inference, structure analysis, and string decryption features, HRTNG enables more efficient and effective reverse engineering workflows.

For detailed information about specific features, please refer to the following pages:
- [Variable Renaming System](#3.1)
- [Structure Analysis and Manipulation](#3.2)
- [Microcode Signatures (MSIG)](#3.3)
- [String Decryption and Analysis](#3.4)
- [Literals, Enums and Type Casting](#3.5)
- [Refactoring and Code Readability](#3.6)

---

# Page: Variable Renaming System

# Variable Renaming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/add2merge.sh](bin/add2merge.sh)
- [bin/idc/merge_types.idc](bin/idc/merge_types.idc)
- [doc/auto-cmt.md](doc/auto-cmt.md)
- [doc/ijmp.md](doc/ijmp.md)
- [doc/rename-func.md](doc/rename-func.md)
- [doc/var-auto-rename.md](doc/var-auto-rename.md)
- [src/rename.cpp](src/rename.cpp)

</details>



## Purpose and Scope

The Variable Renaming System automatically renames variables, arguments, and structure members in the Hex-Rays decompiler view to improve code readability during reverse engineering. This system operates silently during decompilation, identifying meaningless compiler-generated names and replacing them with more descriptive names derived from context.

This page covers the automatic variable renaming functionality. For information about manual variable renaming or handling variables reused with different types, see [Variable Reuse Detection](3.4).

## System Overview

```mermaid
flowchart TD
    subgraph "Variable Renaming System"
        direction LR
        Decompilation["Decompilation Process"] --> AutoRename["autorename_n_pull_comments()"]
        AutoRename --> NameIdentify["Name Identification"]
        AutoRename --> NamePropagation["Name Propagation"]
        NameIdentify --> GoodNames["Good Name Sources"]
        NameIdentify --> BadNames["Bad Name Detection"]
        
        GoodNames --> |"Extracts from"| Comments["Comments"]
        GoodNames --> |"Extracts from"| Assignments["Assignments"]
        GoodNames --> |"Extracts from"| FunctionCalls["Function Calls"]
        GoodNames --> |"Extracts from"| StringLiterals["String Literals"]
        
        NamePropagation --> PropAssign["Assignment Propagation"]
        NamePropagation --> PropCall["Call Parameter Propagation"]
        NamePropagation --> WrapperDetect["Wrapper Function Detection"]
    end
```

Sources: [src/rename.cpp:678-1082](), [doc/var-auto-rename.md:1-40]()

The system acts during the decompilation process by visiting the control flow and expression trees generated by the Hex-Rays decompiler. It identifies meaningful variable names and propagates them throughout the code, improving readability without requiring manual intervention.

## Name Identification

### Good Name Sources

The system identifies the following as valid sources of meaningful names:

- User-named global or local variables and structure members [doc/var-auto-rename.md:4]()
- Function parameter names from well-defined prototypes [doc/var-auto-rename.md:5]()
- String literals and "helper" names [doc/var-auto-rename.md:6]()
- Comments not starting with ';' character [doc/var-auto-rename.md:7]()
- Numbers in certain ranges (1 < value < 0x80000000) or enum values [doc/var-auto-rename.md:8-9]()
- Special function calls that imply purpose:
  - `GetLastError()` → `err` [doc/var-auto-rename.md:11]()
  - `LoadLibrary(LibName)`, `GetModuleHandle(LibName)` and `dlopen(LibName)` → `hLibName` [doc/var-auto-rename.md:14]()
  - `GetProcAddress(hMod, ProcName)` and `dlsym(hMod, ProcName)` → `ProcName` [doc/var-auto-rename.md:15]()
  - Functions with `get` substring in their name (e.g., `SomeClass::getSomething()`) → name after "get" (e.g., `Something`) [doc/var-auto-rename.md:12-13]()
  - Constructor calls with `::ctor` substring or method name equal to class name (e.g., `SomeClass::ctor_copy()`, `SomeClass::SomeClass`) → class name (e.g., `SomeClass`) [doc/var-auto-rename.md:13]()
  - `strdup(Arg)`, `wcsdup(Arg)`, `????code_pointer(Arg)`, `??codePointer(Arg)` → `Arg` [doc/var-auto-rename.md:16-17]()

Sources: [src/rename.cpp:127-203](), [doc/var-auto-rename.md:3-21]()

### Bad Name Detection

The system actively filters out automatically generated or meaningless names. These names are considered "bad" and are candidates for renaming if a "good" name source is found.

- Compiler-generated names like `var_XX`, `arg_XX`, `varXX`, `argXX`, `aXX`, `vXX`, `a_XX`, `v_XX`, `vXa` where `XX` are digits [doc/var-auto-rename.md:23]()
- CPU register names with optional numeric suffix (e.g., `ecx0`) [doc/var-auto-rename.md:24]()
- Generic structure member names (`VT`, `__vftable`, or names beginning with `field_`, `fld_`, `gap`) [doc/var-auto-rename.md:25](), [bin/idc/merge_types.idc:47-56]()
- Common placeholder names (case sensitive, optionally prefixed with `lp`): `inited`, `started`, `result`, `Mem`, `Memory`, `Block`, `String`, `ProcName`, `ProcAddress`, `LibFileName`, `ModuleName`, `LibraryA`, `LibraryW` [doc/var-auto-rename.md:26]()
- Function arguments: `this`, `Str`, `Src`, `Dst`, `dwBytes`, `Flink`, `Blink` [doc/var-auto-rename.md:27]()

Sources: [src/rename.cpp:44-125](), [doc/var-auto-rename.md:22-27](), [bin/idc/merge_types.idc:47-56]()

## Renaming Rules and Operations

```mermaid
flowchart TD
    subgraph "Renaming Operations"
        Direction LR
        Assignment["Assignment (A = B)"] --> |"If B has good name"| RenameA["Rename A to B's name"]
        Assignment --> |"If A has good name"| RenameB["Rename B to A's name"]
        
        FunctionCall["Function Call f(a, b, c)"] --> |"If param has name p1"| RenameArg["Rename a to p1"]
        FunctionCall --> |"If arg has good name"| PropagateToPrototype["Update function prototype"]
        
        PointerRef["Pointer Reference &Var"] --> |"New name is X"| RenameRef["Var becomes p_X or X_"]
        PointerDeref["Pointer Dereference *p_X"] --> RenameDeref["Becomes X"]
        
        SpecialCalls["Special Function Calls"] --> Strcpy["strcpy(dst, src)"]
        Strcpy --> |"Handled as"| SpecialAssign["dst = src"]
    end
```

Sources: [src/rename.cpp:554-592](), [src/rename.cpp:786-838](), [doc/var-auto-rename.md:27-36]()

### Assignment Propagation

For assignment operations (`A = B`):
- If one side is a "Good-Name-Source" and the other is an unnamed (Bad-Name-Source) variable or struct member, the bad-named part is renamed to `NameSource_XX` (where `XX` is one or two digits). [doc/var-auto-rename.md:28]()
- The same logic applies to relational operations (`A == B`, `A < B`, etc.). [doc/var-auto-rename.md:29]()
- Special function calls like `strcpy(A,B)`, `wcscpy(A,B)`, `lstrcpy(A,B)`, `qmemcpy(A,B)` are considered as `A = B;` assignments. [doc/var-auto-rename.md:34]()

### Function Call Parameters

Function call arguments and parameters interact in the following ways:
- A call `call(a1, a2, ...)` with typeinfo `func(p1, p2, ...)` is considered as a series of assignments `p1 = a1;`, `p2 = a2;`, etc. [doc/var-auto-rename.md:35]()
- If a call's argument has a name and the called function does not, the argument's type and name will be propagated into the called function's type. This propagation is limited to functions with five or fewer cross-references to avoid renaming arguments in popular functions like `memcpy` or `alloc`. [doc/var-auto-rename.md:41-43]()
- The current function's type may be updated by auto-renaming a variable corresponding to a function argument. [doc/var-auto-rename.md:40]()

### Special Cases

- For a reference `&Var` where `Var` is renamed to `X`:
  - If the new name is `p_X`, the `p_` prefix is stripped, resulting in `X`. [doc/var-auto-rename.md:31]()
  - If the new name is `X`, a `_` suffix is appended, resulting in `X_`. [doc/var-auto-rename.md:32]()
- For a dereferenced variable or struct member `*Var` where `Var` has a scalar type and is renamed to `X`, a `p_` prefix is inserted, resulting in `p_X`. [doc/var-auto-rename.md:33]()
- A call to a procedure with a name like `off_xxx` (often seen in IAT in debugger sessions) is renamed to the destination of `off_xxx`. [doc/var-auto-rename.md:36]()
- A wrapper (thunk) procedure containing only one call statement `subproc(...)` is renamed to `subproc_w` (appending `_w` suffix). [doc/var-auto-rename.md:37]()

Sources: [src/rename.cpp:1048-1076](), [doc/var-auto-rename.md:30-37]()

## Code Architecture

```mermaid
classDiagram
    class cblock_visitor_t {
        +apply_loop()
        +visit_insn()
        +visit_expr()
        +rename_asgn_sides()
        +rename_call_params()
        +set_cmt_for_hidden_strings()
    }
    
    class autorename_n_pull_comments {
        -Creates and runs cblock_visitor_t
    }
    
    class getExpName {
        +Extracts name from expression
    }
    
    class renameExp {
        +Renames expression to new name
    }
    
    class getVarName {
        +Extracts name from variable
    }
    
    class renameVar {
        +Renames variable to new name
    }
    
    class getUdtMembName {
        +Extracts name from struct member
    }
    
    class renameUdtMemb {
        +Renames struct member to new name
    }
    
    autorename_n_pull_comments --> cblock_visitor_t: creates
    cblock_visitor_t --> getExpName: calls
    cblock_visitor_t --> renameExp: calls
    renameExp --> renameVar: calls for variables
    renameExp --> renameUdtMemb: calls for struct members
    getExpName --> getVarName: calls for variables
    getExpName --> getUdtMembName: calls for struct members
```

Sources: [src/rename.cpp:20-26](), [src/rename.h:19-27]()

The Variable Renaming System is built around the following core components:

1.  **Central Driver Function**: `autorename_n_pull_comments()` - Initiates the renaming process for a decompiled function. This function is responsible for creating and running the `cblock_visitor_t`.
   
2.  **Tree Visitor**: `cblock_visitor_t` - This class, derived from IDA's `ctree_visitor_t`, traverses the control flow tree (C-tree) to find variables and expressions for renaming. Key methods include `visit_insn()` and `visit_expr()` to process instructions and expressions, respectively. It also contains logic for `rename_asgn_sides()` and `rename_call_params()`. [src/rename.cpp:678-1082]()
   
3.  **Name Extraction Functions**:
    -   `getExpName()`: Extracts a meaningful name from a given `cexpr_t` expression. [src/rename.cpp:152-212]()
    -   `getVarName()`: Extracts a name from a `lvar_t` local variable.
    -   `getUdtMembName()`: Extracts a name from a structure member.
   
4.  **Renaming Functions**:
    -   `renameExp()`: Renames an expression, dispatching to specialized functions based on the expression type.
    -   `renameVar()`: Renames a `lvar_t` local variable.
    -   `renameUdtMemb()`: Renames a structure member.

The system implements an iterative approach that repeatedly passes through the code, applying renames until no further changes are made (or a maximum of 10 iterations is reached).

## Practical Effects and Usage

The Variable Renaming System operates automatically during decompilation (when the "F5" key is pressed in IDA Pro). Each successful renaming operation generates a message in IDA's Output Window, allowing the analyst to track what changes were made.

For example, when the decompiler encounters:

```c
v3 = GetProcAddress(v1, "CreateFileW");
```

The variable `v3` would be automatically renamed to `CreateFileW`.

Or when encountering:

```c
LoadLibrary("kernel32.dll");
v2 = GetLastError();
```

The variable `v2` would be renamed to `err`.

### Note on Aggressive Renaming

As noted in the documentation, the system can sometimes propagate meaningless or incorrect names. To fix this:

1.  Rename one of the occurrences to the correct name.
2.  Kill other incorrect names (using "N"-"Del"-"Enter" in IDA).
3.  Refresh the view (using "F5") to propagate the new correct name.

Sources: [doc/var-auto-rename.md:44]()

## Integration with Other Systems

The Variable Renaming System interacts with other parts of the HRTNG plugin:

1.  It can update function prototypes, which aids type propagation. [doc/var-auto-rename.md:40-43]()
2.  It works in conjunction with the Comment Pulling System to utilize comments as name sources. [doc/auto-cmt.md:32-33]()
3.  It can help identify wrapper functions, which assists in deobfuscation. [doc/var-auto-rename.md:37]()
4.  It plays a role in resolving indirect calls by propagating callee names and types across the call graph. [doc/ijmp.md:29-31]()

This automatic variable renaming represents one part of HRTNG's comprehensive approach to making decompiled code more readable and understandable.

---

# Page: Structure Analysis and Manipulation

# Structure Analysis and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cr_struc.md](doc/cr_struc.md)
- [doc/ex-unp-struc.gif](doc/ex-unp-struc.gif)
- [doc/struct-bld.gif](doc/struct-bld.gif)
- [doc/struct-bld.md](doc/struct-bld.md)
- [doc/struct-shape.gif](doc/struct-shape.gif)
- [doc/struct-sz-off.gif](doc/struct-sz-off.gif)
- [doc/struct-sz-off.md](doc/struct-sz-off.md)
- [doc/virtual-calls.md](doc/virtual-calls.md)
- [src/idb2pat.cpp](src/idb2pat.cpp)
- [src/new_struc_view.cpp](src/new_struc_view.cpp)
- [src/new_struc_view.h](src/new_struc_view.h)
- [src/new_struct.cpp](src/new_struct.cpp)
- [src/structures.cpp](src/structures.cpp)
- [src/structures.h](src/structures.h)

</details>



The HRTNG plugin provides advanced tools for analyzing, creating, and manipulating C/C++ structures and classes in IDA Pro. These features help reverse engineers understand complex data structures and reconstruct them accurately, providing better type information for the decompiler.

This page covers the structure manipulation capabilities, including structure extraction, member unpacking, structure matching, and virtual table (VTBL) creation. For variable renaming techniques, see [Variable Renaming System](#3.1), and for type propagation through function signatures, see [Microcode Signatures (MSIG)](#3.3).

## Core Functionality Overview

```mermaid
flowchart TD
    subgraph "Structure Analysis and Manipulation"
        direction LR
        S["Structure Manipulation"] --> |"Extract"| E["Extract Substruct"]
        S --> |"Unpack"| U["Unpack Member"]
        S --> |"Match"| M["Which Struct Matches"]
        S --> |"Create"| SB["Structure Builder"]
        
        V["VTBL Management"] --> |"Create"| VT["Create VT"]
        V --> |"Auto-detect"| AD["Auto Create VTBLs"]
        
        SB --> |"Finalize"| FS["Finalize Structure"]
        SB --> |"Generate"| T["Create Type Definition"]
    end
```

Sources: [src/structures.h:3-40](), [src/structures.cpp:26-32]()

## Structure Manipulation Features

The plugin offers several context menu options for manipulating structures. These actions are registered and unregistered during the plugin's lifecycle [src/structures.cpp:34-43]() and attached to the Structures view popup menu [src/structures.cpp:46-51]().

| Feature | Description | Activation |
|---------|-------------|------------|
| Extract Substruct | Creates a new structure type from a selected range of members | Select members in Structures view, right-click → "[hrt] Extract substruct" |
| Unpack This Member | Expands a structure member, flattening nested fields | Select member in Structures view, right-click → "[hrt] Unpack substruct" |
| Which Struct Matches Here? | Identifies existing structures that match a selection | Select members in Structures view, right-click → "[hrt] Which struct matches here?" |
| Add VT | Creates or updates a virtual table structure | Right-click on VTBL assignment in pseudocode or beginning of virtual table in IDA View |

Sources: [src/structures.cpp:26-32](), [src/structures.cpp:46-51](), [doc/virtual-calls.md:2-26]()

### Extract Substruct

This feature allows extracting a part of an existing structure to create a new substruct type. It helps when you identify logical groupings of fields within a larger structure. The `extract_substruct` function [src/structures.cpp:55-102]() performs the core logic.

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "HRTNG Plugin"
    participant IDA as "IDA Database"
    
    User->>Plugin: Select members in Structures view and request "Extract substruct"
    Plugin->>IDA: `get_struc_by_idx(idx)` [src/structures.cpp:57]()
    Plugin->>IDA: `add_struc(idx+1, struc_name.c_str())` [src/structures.cpp:66]() to create new structure
    loop For each selected member
        Plugin->>IDA: `get_member(struc, off)` [src/structures.cpp:71]()
        Plugin->>IDA: `add_struc_member(newstruc, name.c_str(), ...)` [src/structures.cpp:78]()
        Plugin->>IDA: `set_member_tinfo(newstruc, newmember, ...)` [src/structures.cpp:87]()
    end
    Plugin->>IDA: `set_member_tinfo(struc, member, ...)` [src/structures.cpp:100]() to update original member type
    Plugin->>User: Display new structure in Structures view
```

Implementation:
- `extract_substruct(uval_t idx, uval_t begin, uval_t end)` [src/structures.cpp:55-102]() takes the index of the parent structure and the start/end offsets of the members to extract.
- It generates a unique name for the new structure using `unique_nameD` [src/structures.cpp:64]().
- Members are copied using `add_struc_member` [src/structures.cpp:78]() and their type information is preserved with `set_member_tinfo` [src/structures.cpp:87]().
- The original member in the parent structure is then updated to reference the newly created substructure [src/structures.cpp:93-101]().

Sources: [src/structures.cpp:55-102]()

### Unpack Member

This feature expands a structure member that is itself a structure into its constituent fields directly in the parent structure.

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "HRTNG Plugin"
    participant IDA as "IDA Database"
    
    User->>Plugin: Select member in Structures view and request "Unpack substruct"
    Plugin->>IDA: `get_member(struc, offset)`
    Plugin->>IDA: `get_sptr(member)` to get the substructure
    loop For each member in the substructure
        Plugin->>IDA: `add_struc_member(struc, name.c_str(), ...)`
        Plugin->>IDA: `set_member_tinfo(struc, newmember, ...)`
    end
    Plugin->>IDA: `del_member(struc, offset)` to delete the original member
    Plugin->>User: Display updated structure in Structures view
```

Sources: [src/structures.cpp:409-454]()

### Which Struct Matches Here?

This feature helps identify existing structures that match a selected range of members. It's useful when you have an unknown structure and want to find if it matches any existing one. The `matched_structs_t` chooser [src/structures.h:18-27]() is used to display the results.

```mermaid
flowchart TD
    Start["Select members in Structures view"] --> Action["Right-click -> '[hrt] Which struct matches here?'"]
    Action --> GetSelectedMembers["Get selected members and their properties"]
    GetSelectedMembers --> IterateStructures["Iterate through all existing structures"]
    IterateStructures --> CompareLayout["Compare selected members' layout/types with current structure's members"]
    CompareLayout --> MatchFound{"Match Found?"}
    MatchFound -->|"Yes"| AddToList["Add matching structure to `matched_structs_t::list`"]
    MatchFound -->|"No"| ContinueIteration["Continue to next structure"]
    IterateStructures --> EndIteration["All structures checked"]
    EndIteration --> DisplayChooser["Display `matched_structs_t` chooser with results"]
    DisplayChooser --> UserSelect["User selects a structure"]
    UserSelect --> OpenStructure["Open selected structure in Structures view"]
```

Implementation:
- The `which_struct_matches_here_callback` action [src/structures.cpp:29]() triggers the comparison.
- It iterates through all defined structures in the IDB.
- For each structure, it compares the size and member layout with the selected range.
- Matching structures are added to a `tidvec_t list` [src/structures.h:22]() within the `matched_structs_t` chooser [src/structures.h:18-27]().
- The chooser then presents the list to the user, allowing them to open a selected structure.

Sources: [src/structures.cpp:354-407](), [src/structures.h:18-27]()

## Virtual Table (VTBL) Management

The plugin provides powerful capabilities for working with C++ virtual tables (VTBLs).

```mermaid
flowchart LR
    subgraph "VTBL Creation and Management"
        direction TB
        VT["Create VT"] --> MS["Manual Selection"]
        VT --> AD["Automatic Detection"]
        
        MS --> CV["Create VTBL Structure"]
        AD --> CV
        
        CV --> SP["Set Pointer Type"]
        CV --> AR["Add References"]
        CV --> MT["Create Multiple VTBLs"]
        
        MT --> UN["Create Union for Base/Derived"]
    end
```

Sources: [src/structures.h:4-6](), [src/structures.cpp:607-962](), [doc/virtual-calls.md:1-26]()

### VTBL Structure Creation

The VTBL structure creation process is handled by `create_VT_struc` [src/structures.h:4]() and `create_VT` [src/structures.h:5]().

```mermaid
sequenceDiagram
    participant User
    participant AutoScan as "Auto VTBL Scanner"
    participant Builder as "VTBL Builder"
    participant IDA as "IDA Database"
    
    Note over User,IDA: Manual Creation (e.g., right-click on VTBL assignment in pseudocode)
    User->>Builder: `create_VT_callback` [src/structures.cpp:30]()
    Builder->>IDA: `create_VT_struc(VT_ea, ...)` [src/structures.h:4]()
    IDA->>Builder: Returns `tid_t` of new VTBL structure
    Builder->>IDA: `create_VT(parent, VT_ea, ...)` [src/structures.h:5]()
    IDA->>IDA: Creates VTBL structure, adds function pointers, sets cross-references, updates class member type
    
    Note over AutoScan,IDA: Automatic Detection (during decompilation)
    AutoScan->>Builder: `auto_vtbls(cfunc)` [src/structures.h:6]()
    Builder->>IDA: Detects VTBL assignment
    Builder->>IDA: Calls `create_VT_struc` and `create_VT` internally
    IDA->>IDA: Creates VTBL structure, adds function pointers, sets cross-references, updates class member type
```

Key implementation functions:
- `create_VT_struc(ea_t VT_ea, const char* basename, uval_t idx, unsigned int* vt_len, bool autoScan, bool *alreadyExist)` [src/structures.h:4]() creates a structure for a virtual table at a specific address. It analyzes the data at `VT_ea` to determine the length and entries of the VTBL.
- `create_VT(tid_t parent, ea_t VT_ea, bool autoScan, const char *topStructName)` [src/structures.h:5]() creates a virtual table structure and updates a class structure (identified by `parent`) with it. This function handles the integration of the new VTBL structure into an existing class definition, potentially creating union types for base/derived classes.
- `auto_vtbls(cfunc_t *cfunc)` [src/structures.h:6]() is the entry point for automatic VTBL detection during decompilation.

Sources: [src/structures.h:4-6](), [src/structures.cpp:607-962](), [doc/virtual-calls.md:1-14]()

### Automatic VTBL Detection

The plugin automatically detects VTBL assignments during decompilation and creates appropriate structures. This process is initiated by `auto_vtbls` [src/structures.h:6]().

```mermaid
flowchart TD
    Decompile["Decompile Function (`cfunc_t *cfunc`)"] --> AutoVtbls["`auto_vtbls(cfunc)`"]
    AutoVtbls --> IterateInstructions["Iterate through microcode instructions"]
    IterateInstructions --> DetectAssignment{"Is it a VTBL assignment?"}
    DetectAssignment -->|"Yes"| CheckOffsetZero{"Is target at offset 0 of a struct?"}
    CheckOffsetZero -->|"Yes"| CheckAbstract{"Is it an abstract class VTBL?"}
    CheckAbstract -->|"No (or manual override)"| CreateVTBL["Call `create_VT_struc` and `create_VT`"]
    CreateVTBL --> UpdateClass["Update class definition with new VTBL type"]
    CheckAbstract -->|"Yes (abstract class with purecall)"| Ignore["Ignore (as per doc/virtual-calls.md)"]
    DetectAssignment -->|"No"| ContinueScan["Continue scanning microcode"]
```

Key aspects of automatic VTBL detection:
- Triggered by `auto_vtbls` [src/structures.h:6]() during the decompilation process for a given function (`cfunc_t *cfunc`).
- It identifies assignments to the first member (offset 0) of structures, which is a common pattern for VTBL initialization.
- It verifies the assigned value points to valid code.
- It creates or updates VTBL structures and their references using `create_VT_struc` and `create_VT`.
- It includes logic to ignore abstract class VTBLs if they contain `purecall` substrings in their names to prevent unnecessary union types [doc/virtual-calls.md:4-7]().

Sources: [src/structures.h:6](), [src/structures.cpp:964-1013](), [doc/virtual-calls.md:4-14]()

## Structure Member Analysis

The plugin provides tools to analyze and navigate structure members. The `struct_get_member` function [src/structures.h:9]() is central to traversing nested structures.

```mermaid
flowchart LR
    subgraph "Structure Member Analysis"
        SM["Structure Member"] --> GT["Get Type (`print_struct_member_type`)"]
        SM --> GN["Get Name (`print_struct_member_name`)"]
        SM --> GR["Get References (`get_memb2proc_refs`)"]
        SM --> GM["Get Member at Offset (`struct_get_member`)"]
        
        GM --> Nested["Handles Nested Structures"]
        GM --> Arrays["Handles Array Items"]
    end
```

Key structure analysis functions:
- `struct_get_member(tid_t strId, asize_t offset, tid_t* last_member, tidvec_t* trace, asize_t adjust)` [src/structures.h:9]() finds a member at a specified offset, even in nested structures. It can also trace the path through nested structures. This function has different implementations for IDA SDK versions < 8.50 and >= 8.50 [src/structures.cpp:106-205]().
- `struct_has_member(tid_t strId, asize_t offset)` [src/structures.h:13]() checks if a structure has a member at a specific offset.
- `print_struct_member_name(tid_t strcId, asize_t offset, qstring* name, bool InRecur)` [src/structures.h:14]() retrieves the full path name of a structure member.
- `print_struct_member_type(tid_t membId, qstring *tname)` [src/structures.h:15]() retrieves the type of a structure member.
- `type_by_tid(tid_t tid)` [src/structures.h:16]() converts a type ID to a `tinfo_t`.

Sources: [src/structures.h:9-16](), [src/structures.cpp:106-342](), [src/structures.cpp:576-605]()

## Structure Builder

The Structure Builder is a powerful tool for creating structures based on the observed usage of variables. It is managed through a custom viewer [src/new_struc_view.h:4]() and uses `field_info_t` to accumulate scan results.

```mermaid
flowchart TD
    SV["Scan Variable (cot_var or cot_obj)"] --> |"Collect Usage (`ptr_checker_t`)"| AC["Analyze Code (ctree_parentee_t visitor)"] 
    AC --> |"Detect Access Patterns (offsets, types)"| CI["Collect Type Info (`scan_info_t`)"]
    CI --> |"Build Structure (`field_info_t`)"| SB["Structure Builder (Custom Viewer)"]
    SB --> |"Edit (Hotkeys: Del, Ins, +, -, *, R, Y, P)"| MS["Modify Structure (remove/insert members, make array, change type, pack substructures)"]
    MS --> |"Complete"| FS["Finalize Structure"]
    FS --> |"Generate C Declaration"| CT["Create Type (`confirm_create_struct`)"]
    CT --> |"Apply to Variables"| AT["Apply to Scanned Variables"]
```

The structure builder workflow:
1. Scan variables in decompiled code to collect usage information. This is done by the `ptr_checker_t` ctree visitor [src/new_struct.cpp:21-214]().
2. Analyze access patterns to determine field offsets and types, storing them in `field_info_t`.
3. Present a GUI (custom viewer) for adjusting and fine-tuning the structure [src/new_struc_view.cpp:40]().
4. Generate a C structure definition.
5. Apply the new structure type to scanned variables.

Sources: [src/new_struct.cpp:20-489](), [src/new_struc_view.h:4](), [src/new_struc_view.cpp:40](), [doc/struct-bld.md:1-17]()

### Using the Structure Builder

1. Reset pointer types for variables you want to scan. If this doesn't work, use "Set lvar type (Y)" and type `int` [doc/struct-bld.md:1-2]().
2. Select one of these variables in pseudocode and choose "Scan variable (S)" [doc/struct-bld.md:2](). The `ptr_checker_t` visitor [src/new_struct.cpp:21-214]() collects information about variable usage, including assignments and pointer arithmetic.
3. Repeat scanning in other subroutines where the same type of variable is used. All "Scan" results will be accumulated [doc/struct-bld.md:3]().
4. Again right-click on such a variable and choose "Open structure builder" [doc/struct-bld.md:4](). This opens a custom viewer [src/new_struc_view.cpp:40]() where you can adjust the structure. Hotkeys like `Del`, `Ins`, `+`, `-`, `R`, `Y`, `P` are available for manipulation [src/new_struc_view.cpp:54-61]().
5. Click on the scanned variable in pseudocode and choose "Finalize structure" [doc/struct-bld.md:5]().
6. A window with the C declaration of the new structure will appear, allowing final tweaks before the type is applied to the scanned variables [doc/struct-bld.md:6]().

The structure builder accumulates evidence from different functions to construct the most accurate representation of a structure.

Sources: [src/new_struct.cpp:21-214](), [src/new_struc_view.cpp:40](), [doc/struct-bld.md:1-16]()

## Cross-References and Virtual Function Resolution

The plugin maintains cross-references between structure members (especially VTBL entries) and their corresponding functions. This is crucial for resolving virtual calls and propagating types.

```mermaid
flowchart LR
    subgraph "Cross-References System"
        direction TB
        PM["Proc to Member (`add_proc2memb_ref`)"] --> AR["Add Reference"]
        PM --> GR["Get References (`get_proc2memb_refs`)"]
        
        MP["Member to Proc (`get_memb2proc_ref`)"] --> FR["Find References"]
        MP --> RR["Resolve Reference"]
        
        AR --> DX["IDA Database Xrefs"]
        GR --> DX
        FR --> DX
        RR --> DX
    end
```

Key cross-reference functions:
- `add_proc2memb_ref(ea_t proc, tid_t memb)` [src/structures.h:38]() adds a reference from a function (`proc`) to a structure member (`memb`).
- `get_proc2memb_refs(ea_t proc, tidvec_t* membs)` [src/structures.h:39]() retrieves all structure members referenced by a function.
- `get_memb2proc_refs(tid_t memb, eavec_t* eav)` [src/structures.h:40]() retrieves all functions that reference a specific member.
- `get_memb2proc_ref(struc_t* s, member_t* m)` [src/structures.h:34]() (or `get_memb2proc_ref(tinfo_t& struc, uint32 membOffInBytes)` for SDK >= 8.50 [src/structures.h:36]()) resolves a reference from a member to a function.

These cross-references are essential for features like virtual call resolution and function type propagation.

Sources: [src/structures.h:34-40](), [src/structures.cpp:1052-1128]()

## Integration with Other HRTNG Systems

The Structure Analysis and Manipulation system integrates with other HRTNG components:

```mermaid
flowchart TD
    SAM["Structure Analysis & Manipulation"] --> VRS["Variable Renaming System"]
    SAM --> MSIG["Microcode Signatures"]
    SAM --> SD["String Decryption"]
    SAM --> DO["Deobfuscation"]
    
    VRS --> |"Improve Structure Field Names"| SAM
    MSIG --> |"Propagate Function Types"| SAM
    SAM --> |"Provide Structure Types"| MSIG
    DO --> |"Recover Control Flow"| SAM
```

This integration allows:
- Better field naming in identified structures, leveraging the `rename.h` module [src/structures.cpp:15]().
- Function types to be propagated through structure fields, which is crucial for MSIG [src/idb2pat.cpp:157]() and type propagation.
- Structure types to improve decompilation quality.
- Deobfuscation to take advantage of structure information.

Sources: [src/structures.h:3-40](), [src/structures.cpp:15]()

## Summary

The Structure Analysis and Manipulation system in HRTNG provides a comprehensive set of tools for:
1. Analyzing and manipulating existing structures.
2. Creating new structures from observed usage patterns.
3. Handling C++ virtual tables and inheritance.
4. Supporting the decompilation process with improved type information.

These capabilities significantly enhance the reverse engineering workflow by making complex data structures more understandable and accurately represented in the decompiled code.

---

# Page: Microcode Signatures (MSIG)

# Microcode Signatures (MSIG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/idb2pat.md](doc/idb2pat.md)
- [doc/msig.md](doc/msig.md)
- [src/idb2pat.h](src/idb2pat.h)
- [src/msig.cpp](src/msig.cpp)
- [src/msig.h](src/msig.h)

</details>



## Purpose and Overview

The Microcode Signatures (MSIG) system is a powerful feature of the HRTNG plugin that enables function identification and type propagation across different binaries by matching patterns in Hex-Rays microcode. Unlike IDA's FLIRT signatures which depend on processor architecture and struggle with obfuscated code, microcode signatures operate at a higher abstraction level after most obfuscations have been removed during decompilation.

The MSIG system allows you to:
- Create signatures from known functions in a well-analyzed binary
- Apply these signatures to identify similar functions in new binaries
- Automatically propagate function names and type information
- Work effectively with obfuscated code where traditional signature methods fail

Sources: [src/msig.cpp:37-41](), [doc/msig.md:5-6]()

## Core Concepts

### Signature Types

MSIG supports two types of signatures:

1. **Strict Signatures**: Exact matches that consider all microcode characteristics. When matched, functions are automatically renamed.

2. **Relaxed Signatures**: More flexible matches that ignore call arguments, operand sizes, resizing instructions, and return statements. These are marked with an "r" prefix in the signature name and require manual acceptance.

```mermaid
flowchart LR
    subgraph "MSIG Types"
        direction TB
        strict["Strict Signature"]
        relaxed["Relaxed Signature"]
    end
    
    func["Decompiled Function"] --> mba["Microcode (mbl_array_t)"]
    mba --> |"MD5 hash of\nfull microcode"| strict
    mba --> |"MD5 hash of\nsimplified microcode"| relaxed
    
    strict --> |"Auto-rename\n+ Type propagation"| target["Target Function"]
    relaxed --> |"Manual acceptance\nrequired"| target
```

Sources: [src/msig.cpp:147-182](), [src/msig.cpp:49-147](), [doc/msig.md:15-21]()

### Signature Structure

Each signature consists of:
- MD5 hash (16 bytes) of the serialized microcode
- Function name(s) associated with the signature
- Metadata including strictness mode

Signatures are stored in text files where each line follows the format:
```
<32-character MD5 hash> <function name(s)>
```

For example:
```
02AF53B2C4D6E7F8A9B0C1D2E3F4A5B6 example_function
```

Multiple function names can be associated with a single signature if identical microcode was generated for different functions.

Sources: [src/msig.cpp:183-192](), [doc/msig.md:16-17]()

## Creating Signatures

### Manual Creation

You can create signatures for individual functions:

1. Decompile the target function (press F5)
2. Right-click in the pseudocode window
3. Select "Create MSIG for the function" from the context menu

For functions containing call statements, both strict and relaxed signatures are automatically created.

```mermaid
sequenceDiagram
    participant User
    UI->>HRTNG: "Create MSIG for the function" action
    HRTNG->>msig_t: msig_t(mbl_array_t* mba, bool _strictMode)
    msig_t->>msig_t: SerializeMba(mba, buf)
    msig_t->>MD5Context: MD5Init(&ctx)
    MD5Context->>MD5Context: MD5Update(&ctx, &buf[0], buf.size())
    MD5Context->>MD5Context: MD5Final(hash, &ctx)
    msig_t->>msigs_t: add(msig_t* s)
    msigs_t->>msigs_t: Store msig_t object
```
Sources: [src/msig.cpp:148-167](), [src/msig.cpp:572-579](), [doc/msig.md:7]()

### Batch Creation

For creating signatures from multiple functions:

1. Go to "File/Produce file/Create MSIG file..."
2. Select from the following options:
   - "All user named functions": Generates signatures for all user-named functions
   - "Manually selected functions": Uses only already created signatures
   - "Minimal signature length": Sets the minimum byte length for function bodies to be considered

This process saves all signatures to a `.msig` file.

Sources: [src/msig.cpp:489-569](), [doc/msig.md:9-13]()

## Managing Signatures

### Saving Signatures

Signatures are saved to text files with the `.msig` extension. You can save manually with:
- "File/Produce file/Create MSIG file..."

All loaded signatures are also auto-saved to the last-loaded file when the IDB is saved.

Sources: [src/msig.cpp:336-352](), [src/msig.cpp:416-424](), [doc/msig.md:50]()

### Loading Signatures

Load previously saved signatures with:
- "File/Load file/MSIG file..."

Multiple `.msig` files can be loaded. The last loaded file is used for auto-loading when reopening the IDB and for auto-saving modified signatures.

```mermaid
flowchart TD
    subgraph "MSIG Management"
        direction LR
        generate["Generate MSIGs\nfrom functions"]
        load["Load MSIGs\nfrom file"]
        save["Save MSIGs\nto file"]
        apply["Apply MSIGs\nto functions"]
    end
    
    generate --> |"Store in memory"| msigs["msigs_t Collection"]
    load --> |"Add to collection"| msigs
    msigs --> |"Write to disk"| save
    msigs --> |"Match against\ndecompiled functions"| apply
    
    classDef container fill:#fff,stroke:#000
    class msigs container
```

Sources: [src/msig.cpp:353-368](), [src/msig.cpp:408-414](), [doc/msig.md:22]()

### Editing Signatures

When a signature match is shown in the pseudocode, you can:

1. Right-click on the match comment
2. Select "Edit MSIG" (or press "E")
3. Modify the signature name:
   - Remove duplicate names
   - Delete the signature by setting an empty name
   - Convert a relaxed signature to strict by removing the "r " prefix

Sources: [src/msig.cpp:581-593](), [doc/msig.md:45-49]()

## Applying Signatures

### Automatic Matching

When a function is decompiled, the MSIG system automatically:
1. Serializes the function's microcode
2. Computes an MD5 hash
3. Checks for matches in the loaded signatures
4. Adds a comment about the match at the top of the pseudocode

For strict signatures, the function will be automatically renamed on the next decompilation (pressing F5 again).

Sources: [src/msig.cpp:377-385](), [doc/msig.md:35-36]()

### Manual Acceptance

For relaxed signatures or signatures with multiple names, you can manually accept a name:

1. Right-click on the signature match comment
2. Select "Accept MSIG" (or press "A")
3. The function will be renamed to the selected name

```mermaid
flowchart TD
    decompile["Decompile function\n(F5)"]
    match{"Signature\nmatch found?"}
    strict{"Strict\nsignature?"}
    add["Add match comment\nto pseudocode"]
    rename["Auto-rename function\non next F5"]
    user{"User accepts\na name?"}
    manual["Manually rename\nfunction"]
    
    decompile --> match
    match -->|"Yes"| strict
    match -->|"No"| end["No action"]
    strict -->|"Yes"| add
    strict -->|"Yes"| rename
    strict -->|"No\n(Relaxed or\nmultiple names)"| add
    add --> user
    user -->|"Yes\n(Press A)"| manual
    user -->|"No"| end
```

Sources: [src/msig.cpp:595-629](), [doc/msig.md:40-44]()

## Internal Implementation

### Signature Generation

The signature generation process works by:

1. Traversing all microcode blocks and instructions in a function
2. Serializing each instruction and its operands into a byte vector
3. Computing an MD5 hash of this vector
4. Associating the hash with the function name

In strict mode, all microcode details are preserved. In relaxed mode, certain details like call arguments and operand sizes are ignored.

```mermaid
flowchart TD
    mba["mbl_array_t\n(Microcode)"] --> traverse["Traverse all\nmicrocode blocks"]
    traverse --> insn["Process each\nmicrocode instruction\n(minsn_t)"]
    insn --> SerializeInsn["SerializeInsn(insn, buf)"]
    SerializeInsn --> SerializeOp["SerializeOp(op, buf)"]
    SerializeOp --> |"op.t == mop_r || mop_v || mop_S"| mop_l_conversion["Convert to mop_l"]
    SerializeOp --> |"strictMode"| strict_size["Append op.size"]
    SerializeOp --> |"op.t == mop_d && !strictMode && (m_low || m_xdu || m_xds)"| relaxed_resize_skip["Skip resizing"]
    SerializeOp --> |"op.t == mop_f && strictMode && op.f->solid_args"| reqRelaxed_flag["Set reqRelaxed = true"]
    SerializeOp --> buffer["Append to\nbytevec_t buf"]
    buffer --> hash["Compute\nMD5 hash"]
    hash --> msig_t_constructor["msig_t(mbl_array_t* mba, bool _strictMode)"]
```

Sources: [src/msig.cpp:42-146](), [src/msig.cpp:112-147]()

### Signature Storage

Signatures are managed by the `msigs_t` class, which:
- Inherits from `std::set<msig_t*, lessMsig_t>` [src/msig.cpp:219]()
- Maintains a collection of signatures as a sorted set based on hash [src/msig.cpp:219]()
- Provides methods for adding (`add`), matching (`match`), and managing signatures [src/msig.cpp:231-249](), [src/msig.cpp:251-260]()
- Handles file I/O for saving (`save`) and loading (`load`) signatures [src/msig.cpp:336-352](), [src/msig.cpp:353-368]()
- Maintains a cache (`cache`) of matched signatures for performance [src/msig.cpp:222](), [src/msig.cpp:262-270]()

Table: Key Components of MSIG Implementation

| Component | Type | Purpose |
|-----------|------|---------|
| `msig_t` | Struct | Represents a single microcode signature, including hash, name, and strictness flags. [src/msig.cpp:42-209]() |
| `msigs_t` | Class | Manages a collection of `msig_t` objects, providing storage, lookup, and file operations. [src/msig.cpp:219-369]() |
| `msigs` | Global variable | The main instance of `msigs_t` used throughout the plugin. [src/msig.cpp:370]() |
| `msigMessage` | Constant | The comment string prepended to pseudocode lines when a match is found. [src/msig.cpp:40]() |
| `minMsigLen` | Static variable | The minimum serialized microcode length required to generate a signature. [src/msig.cpp:38]() |

Sources: [src/msig.cpp:42-209](), [src/msig.cpp:219-369](), [src/msig.cpp:370]()

## Recommended Workflow

For effective use of the MSIG system:

1. **On well-analyzed binaries:**
   - Import user-named function prototypes into the local type library
   - Export type information as a C header or IDC file
   - Create MSIG file with "All user named functions" option

2. **On new binaries:**
   - Load standard type libraries
   - Import type information from the well-analyzed binary
   - Load the MSIG file from the well-analyzed binary
   - Run recursive decompilation on entry points

3. **Working with matches:**
   - Review strict signature matches (without "r" prefix) and confirm they are correct
   - Manually review and accept relaxed signature matches where appropriate
   - Edit signatures to remove false positives or incorrect names

Sources: [doc/msig.md:24-35](), [doc/msig.md:42-49]()

## User Interface Integration

The MSIG system provides the following menu options and keyboard shortcuts:

| Action | Menu/Shortcut | Description |
|--------|---------------|-------------|
| Create MSIG | Context menu | Creates signature for current function |
| Edit MSIG | Context menu / E | Edits matched signature name |
| Accept MSIG | Context menu / A | Accepts one name from matched signature |
| Load MSIG | File/Load file/MSIG file... | Loads signatures from file |
| Save MSIG | File/Produce file/Create MSIG file... | Saves signatures to file |

Sources: [src/msig.cpp:449-461](), [doc/msig.md:2-3]()

## Limitations and Considerations

- Very short functions may not generate unique signatures, as indicated by `tooShort` flag in `msig_t` and `minMsigLen` threshold. [src/msig.cpp:159-161](), [src/msig.cpp:196-199]()
- Identical microcode can be generated for different functions, leading to false positives.
- Relaxed signatures are more prone to false positives than strict signatures.
- It's recommended to review and clean up MSIG files by removing excessively long entries that might cause false positives. [doc/msig.md:18]()

Sources: [doc/msig.md:15-21]()

## IDB2PAT FLIRT Pattern Export

HRTNG also includes a utility for exporting FLIRT patterns from an IDA database, accessible via "File/Produce file/Create PAT file...". This feature, while somewhat obsolete since IDA 8.0 introduced native FLIRT signature generation, remains available for increased flexibility. It is a modification of the original `idb2pat` plugin, updated for current IDA APIs and 64-bit code.

The `idb2pat` utility offers several options for pattern generation:
- **Create patterns for Non-Auto Named Functions**: Focuses on user-defined functions, excluding library functions.
- **Create Patterns for Library Functions Only**: Useful for source code recovery by identifying functions already recognized as library code.
- **Create Patterns for Public Functions Only**: Generates patterns for functions that might have been exported from a DLL and are now statically linked.
- **Create Patterns For Everything**: Generates patterns for all functions, primarily for comparing similarities between executables. It includes a workaround to handle autogenerated names by prepending "FAKE_".
- **Create Pattern For User Selected Function**: Allows generating a pattern for a specific function selected by the user.

The `idb2pat` utility has limitations, such as issues with references and tail bytes for autogenerated names, and potential problems with reference offsets greater than 0x8000 bytes.

Sources: [doc/idb2pat.md:1-3]()

---

# Page: String Decryption and Analysis

# String Decryption and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [bin/idc/dump_strings.idc](bin/idc/dump_strings.idc)
- [doc/arr-str.md](doc/arr-str.md)
- [doc/decr.md](doc/decr.md)
- [doc/golang.md](doc/golang.md)
- [doc/recur-decomp.md](doc/recur-decomp.md)
- [doc/stk-str.md](doc/stk-str.md)
- [src/appcall.cpp](src/appcall.cpp)
- [src/appcall.h](src/appcall.h)
- [src/decr.cpp](src/decr.cpp)
- [src/decr.h](src/decr.h)

</details>



## Purpose and Scope

The String Decryption and Analysis system in HRTNG provides comprehensive tools for detecting, decrypting, and analyzing encrypted strings in binary files. This system helps reverse engineers recover obfuscated text information that might be crucial for understanding program behavior. It supports a wide range of simple and complex encryption algorithms, with capabilities for both manual decryption and mass decryption of multiple strings.

For information about the mass decryption results display, see the [AVX Lifter and Appcall Viewer](#5.2) page.

## Overview

The string decryption system integrates with both IDA's disassembly view and Hex-Rays' decompiler view, allowing users to decrypt strings encountered during analysis. It provides an interactive interface for customizing decryption parameters and supports various actions for handling the decrypted results.

### System Architecture

```mermaid
flowchart TD
    StringAnalysis["String Decryption System"]
    
    StringAnalysis --> Detection["String Detection"]
    StringAnalysis --> Decryption["Decryption Engine"]
    StringAnalysis --> Management["Result Management"]
    
    Detection --> MemData["Memory Data Reading"]
    Detection --> BufData["Buffer Data Reading"]
    
    Decryption --> SimpleAlgs["Simple Algorithms"]
    Decryption --> BlockCiphers["Block Ciphers"]
    
    SimpleAlgs --> Rol["Rotate Left"]
    SimpleAlgs --> Add["Addition"]
    SimpleAlgs --> Sub["Subtraction"]
    SimpleAlgs --> Xor["XOR"]
    SimpleAlgs --> Mul["Multiplication"]
    SimpleAlgs --> Custom["Custom"]
    
    BlockCiphers --> RC4["RC4"]
    BlockCiphers --> Sosemanuk["Sosemanuk"]
    BlockCiphers --> ChachaSalsa["Chacha/Salsa"]
    BlockCiphers --> TeaXtea["TEA/XTEA"]
    BlockCiphers --> AES["AES"]
    BlockCiphers --> DES["DES"]
    
    Management --> Patch["Patch Binary"]
    Management --> Comment["Add Comment"]
    Management --> View["View Results"]
```

Sources: [src/decr.cpp:32-49](), [src/decr.cpp:474-660](), [src/decr.cpp:662-714]()

## Supported Decryption Algorithms

The system supports a wide range of decryption algorithms to handle various encryption techniques found in malware and other binaries:

### Simple Algorithms

*   **ROL (Rotate Left)**: Rotates bytes/words left by a specific number of bits [src/decr.cpp:73]()
*   **Add**: Addition-based decryption (value + key) [src/decr.cpp:75]()
*   **Sub**: Subtraction-based decryption (key - value) [src/decr.cpp:77]()
*   **Xor**: XOR-based decryption (value ^ key) [src/decr.cpp:79]()
*   **Mul**: Multiplication-based decryption (value * key) [src/decr.cpp:81]()
*   **XorStr**: XOR with a string key (cyclic key application) [src/decr.cpp:39](), [src/decr.cpp:185]()
*   **SimpleSubst**: Simple substitution cipher [src/decr.cpp:40](), [src/decr.cpp:188]()
*   **Custom**: Custom algorithm (XOR with rotating key) [src/decr.cpp:41](), [src/decr.cpp:86-87]()

### Block Ciphers

*   **RC4**: The RC4 stream cipher [src/decr.cpp:42]()
*   **Sosemanuk**: The Sosemanuk stream cipher [src/decr.cpp:43]()
*   **Chacha/Salsa**: The ChaCha20 and Salsa20 stream ciphers [src/decr.cpp:44-45]()
*   **TEA/XTEA**: The Tiny Encryption Algorithm and its extended version [src/decr.cpp:46-47]()
*   **AES**: The Advanced Encryption Standard block cipher (supports different key lengths) [src/decr.cpp:48]()
*   **DES**: The Data Encryption Standard block cipher [src/decr.cpp:49]()
*   **CustomBlk**: Support for custom block ciphers [src/decr.cpp:50]()

These algorithms are implemented in `src/decr.cpp` [src/decr.cpp:32-49]() and leverage the Crypto++ library for complex ciphers [doc/decr.md:20](). The Crypto++ library is included as a submodule [src/cryptopp-cmake/CMakeLists.txt]().

Sources: [src/decr.cpp:32-49](), [src/decr.cpp:571-632](), [doc/decr.md:20]()

## Decryption Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Decryption UI"
    participant Engine as "Decryption Engine"
    participant Result as "Result Handler"
    
    User->>UI: Select encrypted data (e.g., "Decrypt string (D)")
    UI->>User: Show options dialog (decr_str_cb)
    User->>UI: Set algorithm, parameters
    UI->>Engine: Initialize decryption (decr_init)
    UI->>Engine: Set key (decr_set_key)
    UI->>Engine: Set IV if needed (decr_set_iv)
    Engine->>Engine: Decrypt data (decr_core)
    Engine->>Result: Pass decrypted content
    Result->>User: Show decryption result
    User->>Result: Choose action (Patch/Comment/View)
    Result->>User: Perform selected action
```

Sources: [src/decr.cpp:716-748](), [src/decr.cpp:474-660](), [src/decr.cpp:662-714](), [src/decr.cpp:205-282]()

### Key Components in the Workflow

1.  **String Detection**: Identifying encrypted string data in memory or buffers. This can be initiated from pseudocode view ("Decrypt string (D)", "Decrypt imm const (D)") or disasm view ("Decrypt data (Shift-D)") [doc/decr.md:2-3]().
2.  **Decryption Parameter Setup**: Configuring algorithm, key, IV, and other settings via an interactive dialog [src/decr.cpp:205-282]().
3.  **Decryption Execution**: Processing the encrypted data with the selected algorithm. The `decrypt_str` template function [src/decr.cpp:151-203]() handles character-by-character decryption, while `decr_core` [src/decr.cpp:474-660]() orchestrates the overall process, including Crypto++ calls for block ciphers.
4.  **Result Management**: Handling the decrypted result (patching, commenting, viewing) [src/decr.cpp:662-714]().

## Using the Decryption System

### Decryption Interface

The decryption UI, managed by the `decr_str_cb` callback [src/decr.cpp:205](), allows users to specify:

1.  **Algorithm**: Select from supported simple and block cipher algorithms [src/decr.cpp:32-50]().
2.  **Item Size**: Choose the size of data units (byte, word, dword, qword) [src/decr.cpp:208]().
3.  **Count**: Number of items to decrypt (-1 for auto-detection until a zero-terminator is found) [doc/decr.md:29]().
4.  **Key**: Key for decryption (value, address, string, or hex string) [doc/decr.md:30-34]().
5.  **IV**: Initialization vector for block ciphers (when applicable) [doc/decr.md:26]().
6.  **Mode**: ECB or CBC mode for block ciphers [src/decr.cpp:227]().

```mermaid
classDiagram
    class DecryptionUI {
        +Algorithm selection (eAlg)
        +ItemSize selection (ushort)
        +Count field (int64)
        +Key field (bytevec_t)
        +IV field (bytevec_t)
        +Mode selection (bCbc)
        +decr_init(int64*, ushort*) bool
        +decr_str_cb(int, form_actions_t&) int
    }
    
    class DecryptionEngine {
        +decrypt_char(charType, eAlg, void*, int32) charType
        +decrypt_str(charType*, int32, eAlg, bytevec_t&, getNextChar_t*, void*, bool) int32
        +decr_core(ea_t, const char*, int64, ushort*, qstring*, bool) int64
        +decrypt_string(vdui_t*, ea_t, const char*, int64, ushort*, qstring*, bool) bool
    }
    
    class ResultHandler {
        +addComment(vdui_t*, const char*) void
        +decr_done(ea_t, int64, ushort, qstring*, bool) bool
        +Patch binary
        +Add comment
        +Display result
    }
    
    DecryptionUI --> DecryptionEngine
    DecryptionEngine --> ResultHandler
```

Sources: [src/decr.cpp:294-331](), [src/decr.cpp:205-282](), [src/decr.cpp:67-91](), [src/decr.cpp:151-203](), [src/decr.cpp:474-660](), [src/decr.cpp:21-22](), [src/decr.cpp:52-64]()

### Code Mapping

The key functions in the string decryption system are:

| Function | Purpose |
|:---------|:--------|
| `decrypt_string` | Main entry point for string decryption, called from UI actions [src/decr.h:21](). |
| `decr_init` | Initializes decryption parameters and displays the UI dialog [src/decr.h:22](). |
| `decr_str_cb` | Callback function for the decryption UI dialog, handles algorithm and parameter changes [src/decr.cpp:205-282](). |
| `decr_set_key` | Parses and sets the decryption key from user input [src/decr.cpp:333-390](). |
| `decr_set_iv` | Parses and sets the initialization vector from user input [src/decr.cpp:392-449](). |
| `decr_core` | Core decryption logic, dispatches to specific algorithm implementations [src/decr.cpp:474-660](). |
| `decrypt_char` | Template function for simple character-based decryption algorithms [src/decr.cpp:67-91](). |
| `decrypt_str` | Template function to iterate and decrypt a string/buffer using `decrypt_char` [src/decr.cpp:151-203](). |
| `decr_done` | Handles decryption results, offering to patch the binary or add comments [src/decr.cpp:662-714](). |
| `decr_string_4appcall` | Specialized version for AppCall integration, used for mass decryption [src/decr.h:23](). |

Sources: [src/decr.h:20-23](), [src/decr.cpp:716-748](), [src/decr.cpp:750-767](), [src/decr.cpp:205-282](), [src/decr.cpp:333-390](), [src/decr.cpp:392-449](), [src/decr.cpp:474-660](), [src/decr.cpp:67-91](), [src/decr.cpp:151-203](), [src/decr.cpp:662-714]()

### Data Processing Flow

```mermaid
flowchart LR
    Input["Input Data (EA or Buffer)"] --> getNextChar["getNextCharEa() / getNextCharBuf()"]
    
    getNextChar --> decrypt_str_loop["decrypt_str() loop"]
    
    decrypt_str_loop -- "charType v" --> decrypt_char["decrypt_char()"]
    
    decrypt_char -- "charType decrypted_v" --> buf_write["Write to output buffer"]
    
    buf_write --> Output["Decrypted Result Buffer"]
    
    subgraph Block Ciphers (within decr_core)
        BC_Input["Input Data Block"] --> CryptoPP_Call["Crypto++ Library Call"]
        CryptoPP_Call --> BC_Output["Decrypted Data Block"]
    end
    
    decrypt_str_loop -- "eAlg is block cipher" --> BC_Input
    BC_Output --> Output
```

The `decrypt_str` template function [src/decr.cpp:151-203]() is central to iterating over the input data. It uses `getNextCharEa` [src/decr.cpp:93-122]() for reading from an IDA `ea_t` (effective address) or `getNextCharBuf` [src/decr.cpp:124-149]() for reading from an in-memory buffer. For simple algorithms, each character is processed by `decrypt_char` [src/decr.cpp:67-91](). For block ciphers, `decr_core` [src/decr.cpp:474-660]() handles the block-level decryption using the Crypto++ library.

Sources: [src/decr.cpp:96-149](), [src/decr.cpp:151-203](), [src/decr.cpp:638-646](), [src/decr.cpp:67-91](), [src/decr.cpp:474-660]()

## Key Implementation Details

### Simple Algorithm Decryption

For simple algorithms (ROL, Add, Sub, Xor, etc.), the system uses the `decrypt_char` template function [src/decr.cpp:67]() to process each character/unit of data:

```cpp
template <class charType>
charType decrypt_char(charType v, eAlg algo, void *k, int32 idx)
```

This function applies the selected algorithm to each input value based on the provided key [src/decr.cpp:70-88]().

Sources: [src/decr.cpp:67-91]()

### Block Cipher Decryption

Block ciphers (RC4, AES, ChaCha, etc.) are handled differently within `decr_core` [src/decr.cpp:474-660](), with dedicated code paths for each algorithm. The system reads the entire input block, processes it with the appropriate algorithm using the Crypto++ library, and returns the decrypted result [src/decr.cpp:571-632]().

Sources: [src/decr.cpp:571-632](), [src/decr.cpp:474-660]()

### String Processing

The system supports both ASCII/UTF-8 and UTF-16 strings. After decryption, `decr_core` [src/decr.cpp:655-658]() checks if the decrypted buffer appears to be UTF-16 (by checking for null bytes at odd positions) and converts it to UTF-8 if necessary using `utf16_utf8`. Otherwise, it appends the raw decrypted bytes.

```cpp
if(dec_bufA[1] == 0 && outLen > 2)
  utf16_utf8(result, (const wchar16_t *)dec_bufA, (int)outLen / 2);
else
  result->append((char *)dec_bufA, (size_t)outLen);
```

Sources: [src/decr.cpp:655-658]()

### Result Handling

After decryption, users can choose to:

1.  **Patch the Binary**: Replace the encrypted data with the decrypted string in the IDB [src/decr.cpp:680-690]().
2.  **Add Comment**: Add the decrypted string as a comment in IDA, either to the current item or as a repeatable comment [src/decr.cpp:52-64](), [src/decr.cpp:692-702]().
3.  **View Only**: Just view the decrypted result in the output window without modifying the database [doc/decr.md:22]().

Sources: [src/decr.cpp:662-714](), [src/decr.cpp:52-64]()

## Integration with AppCall

The string decryption system integrates with HRTNG's AppCall system for mass decryption of strings using the program's own decryption routines. This is particularly useful when the decryption logic is complex or involves dynamic keys.

```mermaid
flowchart TD
    AppCallSystem["AppCall System (Appcaller)"] --> MassDecr["Mass String Decryption
    decr_string_4appcall()"]
    MassDecr --> Init["Initialize Parameters (keyEa, keyLen)"]
    Init --> Core["Core Decryption (decr_core)"]
    Core --> Results["Return Decrypted Results
    to AppCall View"]
```

The specialized function `decr_string_4appcall()` [src/decr.h:23]() provides a streamlined interface for mass decryption operations triggered from the `Appcaller` class [src/appcall.h:60](). It takes the encrypted data, key address, and key length as arguments, performs the decryption using `decr_core` [src/decr.cpp:750-767](), and returns the result. These results are then displayed in the AppCall View.

Sources: [src/decr.cpp:750-767](), [src/decr.h:23](), [src/appcall.h:60]()

## Usage Scenarios

1.  **Manual Single String Decryption**
    *   Right-click on an encrypted string, global variable, or constant value in pseudocode or disasm view and select "Decrypt..." [doc/decr.md:2-3]().
    *   Configure decryption parameters in the dialog [src/decr.cpp:205-282]().
    *   View, patch, or comment with the decrypted result [src/decr.cpp:662-714]().

2.  **Mass String Decryption via AppCall**
    *   Used when a program has many encrypted strings with the same algorithm, and the decryption function can be called directly.
    *   Leverages the program's own decryption routines by executing them in a debugger context [src/appcall.h:20-25]().
    *   Results are collected and displayed in the AppCall View.

3.  **Immediate Value Decryption**
    *   Decrypt numeric constants that might represent encoded text or values [doc/decr.md:2]().
    *   The system attempts to display both string representation and numeric value when applicable.

4.  **Stack/Array String Reconstruction and Decryption**
    *   **Build stack string (B)**: Reconstructs strings built character by character on the stack. Right-click on the first assignment to a stack variable and select "Build stack string" or "Build stack string and decrypt" [doc/stk-str.md:2-3]().
    *   **Build array string (A)**: Reconstructs strings where characters are assigned to an array (stack or heap). Right-click on the first character assignment and select "Build array string and decrypt (A)" [doc/arr-str.md:2-4]().
    *   These features can optionally apply decryption algorithms during reconstruction [doc/stk-str.md:3](), [doc/arr-str.md:3]().

5.  **Go String Support**
    *   The plugin includes a feature to adjust calling conventions for Go-lang binaries, which can aid in analyzing Go strings, although this feature is noted as potentially obsolete with newer IDA versions [doc/golang.md:1-4](). It changes the calling convention to `__usercall`, marks registers as spoiled, sets return type to `void`, recreates arguments from the stack, and maps local variables sharing stack locations [doc/golang.md:7-12]().

For more information about mass decryption and the AppCall system, see the [AVX Lifter and Appcall Viewer](#5.2) documentation.

Sources: [doc/decr.md:2-3](), [src/decr.cpp:205-282](), [src/decr.cpp:662-714](), [src/appcall.h:20-25](), [doc/stk-str.md:2-3](), [doc/arr-str.md:2-4](), [doc/golang.md:1-12]()

---

# Page: Literals, Enums and Type Casting

# Literals, Enums and Type Casting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cfg/hrtng.cfg](bin/cfg/hrtng.cfg)
- [doc/appcall.md](doc/appcall.md)
- [doc/dump-strings.md](doc/dump-strings.md)
- [doc/neg-offs.md](doc/neg-offs.md)
- [doc/recast.md](doc/recast.md)
- [doc/remove-arg.md](doc/remove-arg.md)
- [doc/remove-ret-type.md](doc/remove-ret-type.md)
- [doc/rename-recast.md](doc/rename-recast.md)
- [doc/usercall.md](doc/usercall.md)
- [doc/xrefs_ex.md](doc/xrefs_ex.md)
- [src/apihashes.cpp](src/apihashes.cpp)
- [src/cast.cpp](src/cast.cpp)
- [src/comhelper.cpp](src/comhelper.cpp)
- [src/lit.cpp](src/lit.cpp)
- [src/new_struc_place.cpp](src/new_struc_place.cpp)
- [src/rename.h](src/rename.h)

</details>



This page details HRTNG's features for recognizing and applying enum and constant definitions, performing type casting operations, and editing function prototypes, including usercall conventions and argument/return types. These features enhance the readability and accuracy of decompiled code by leveraging external definitions and user interactions.

## Literal and Enum Recognition

HRTNG uses a `literal.txt` file to recognize and apply symbolic names to numeric literals found in the decompiled code. This mechanism helps in understanding the meaning of magic numbers by associating them with predefined constants or enum members.

### `literal.txt` Format

The `literal.txt` file follows a specific format to define literals for functions and structure fields.
The format is line-based and supports comments starting with `;`.

```
; 1) 'FunctionName' or STRUCT 'StructName' in line begginning (no spaces or tabs before)
; 2) <space> [FuncArgumentNumber | StructFieldName] <space> [Type] : Where FuncArgumentNumber started from 1. 0 means return value. Type is 'enum' for exclusive values or 'bits' for values may be combined with bitwise OR
; 3) <space> <space> [LiteralName] <space> [Value]
;    .....
; 4) empty line
```
[src/lit.cpp:33-39]()

**Example:**

```
FunctionName
 1 enum
  LITERAL_ONE 1
  LITERAL_TWO 2

STRUCT StructName
 FieldName bits
  FLAG_A 0x1
  FLAG_B 0x2
```

### Implementation Details

The `literal_db` class [src/lit.cpp:83-231]() is responsible for loading and managing the literal definitions from `literal.txt`.

#### Data Structures

*   `literals_t`: A `std::map<litval_t, qstring>` mapping numeric values to their literal names. [src/lit.cpp:41]()
*   `lit_arg_t`: Represents an argument or return value for a function, including its number (`n`), whether its values are exclusive (`exclusive`, for enums), and its associated `literals_t`. [src/lit.cpp:64-68]()
*   `lit_funcs_t`: A `std::map<qstring, lit_args_t>` mapping function names to a vector of `lit_arg_t` definitions. [src/lit.cpp:70]()
*   `lit_field_t`: Represents a structure field, including its name, exclusivity, and associated `literals_t`. [src/lit.cpp:74-78]()
*   `lit_structs_t`: A `std::map<qstring, lit_fields_t>` mapping structure names to a vector of `lit_field_t` definitions. [src/lit.cpp:79]()

#### Loading Process

The `literal_db::load(linput_t* file)` method [src/lit.cpp:130-228]() parses the `literal.txt` file. It operates in different stages (`eLoadStage`) to correctly interpret function/structure definitions, argument/field types, and individual literal values.
The `a2litval` function [src/lit.cpp:43-60]() converts string representations of values (including negative numbers) into `litval_t`.

```mermaid
graph TD
    A[Start] --> B{Read line from literal.txt};
    B -- EOF --> Z[End];
    B -- Comment or Empty Line --> B;
    B -- Non-empty Line --> C{Determine Load Stage};

    C -- ldFuncOrStruc --> D{Is "STRUCT " prefix?};
    D -- Yes --> E[Set funOrStruc to struct name];
    E --> F[Set stage to ldFld];
    F --> B;
    D -- No, and not starting with space --> G[Set funOrStruc to function name];
    G --> H[Set stage to ldArg];
    H --> B;
    D -- No, and starting with space --> I[Error: Func or struct name expected];
    I --> Z;

    C -- ldArg or ldFld --> J{Line starts with space?};
    J -- Yes --> K{Parse argument number / field name and type};
    K -- Success --> L{Determine if 'enum' or 'bits'};
    L -- 'enum' --> M[Set exclusive = true];
    M --> N[Add lit_arg_t or lit_field_t];
    N --> O[Set refs to new arg/field's literals_t];
    O --> P[Set stage to ldLit];
    P --> B;
    L -- 'bits' --> Q[Set exclusive = false];
    Q --> N;
    L -- Other type --> R[Error: Invalid type];
    R --> Z;
    K -- Failure --> S[Error: Func arg or struct field expected];
    S --> Z;
    J -- No --> S;

    C -- ldLit --> T{Line starts with two spaces?};
    T -- Yes --> U{Parse LiteralName and Value};
    U -- Success --> V[Add value-name pair to current refs];
    V --> B;
    U -- Failure --> W[Error: Literal expected];
    W --> Z;
    T -- No --> X{Is it a new arg/field line?};
    X -- Yes --> Y[Reset stage to aOf];
    Y --> C;
    X -- No --> W;
```
**Title: `literal.txt` Parsing Flow**
Sources:
- [src/lit.cpp:130-228]()
- [src/lit.cpp:118-123]()

## Type Casting Operations

HRTNG provides actions to insert and remove `reinterpret_cast` operations in the pseudocode, offering more control over type interpretation than standard IDA casting.

### `reinterpret_cast`

The `reinterpret_cast` feature allows users to explicitly cast expressions to different types, which is particularly useful when IDA's decompiler struggles with complex pointer arithmetic or type ambiguities.

#### Actions

*   `[hrt] reinterpret_cast...`: Inserts a `reinterpret_cast` at the selected expression.
*   `[hrt] Remove reinterpret_cast`: Removes an existing `reinterpret_cast`.
[src/cast.cpp:40-41]()

These actions are registered and unregistered using `reincast_reg_act()` [src/cast.cpp:48]() and `reincast_unreg_act()` [src/cast.cpp:52]().

#### Implementation

The `cast.cpp` file handles the logic for `reinterpret_cast`.
*   `is_reincast(cexpr_t *e)` [src/cast.cpp:79-94]() checks if an expression is a `reinterpret_cast` helper call.
*   `can_be_reincasted(cfunc_t *cfunc, cexpr_t *e)` [src/cast.cpp:127-137]() determines if an expression can be reinterpreted.
*   `convert_offsetof_n_reincasts(cfunc_t *cfunc)` [src/cast.cpp:147-148]() is a key function that converts expressions like `x + n` into `&((struc*)x)->member` or `&(reinterpret_cast<struc*>x)->member`. This involves tracing structure members based on offsets.
*   The `reinterpret_cast` information is cached using a `netnode` with the hash index `hrt_reincast`. [src/cast.cpp:59-76]()

```mermaid
graph TD
    A[User selects expression in pseudocode] --> B{Right-click context menu};
    B -- "Insert reinterpret_cast..." --> C{`insert_reinterpret_cast` action triggered};
    C --> D{`can_be_reincast(vdui)` checks if expression is reincastable};
    D -- No --> E[Action disabled];
    D -- Yes --> F{User provides target type};
    F --> G{`convert_offsetof_n_reincasts` called};
    G --> H{Creates `cot_call` with `reincast_HELPERNAME`};
    H --> I[Updates ctree and refreshes pseudocode];
    I --> J[Caches `reinterpret_cast` info in `netnode`];

    B -- "Remove reinterpret_cast" --> K{`delete_reinterpret_cast` action triggered};
    K --> L{`is_reincast(vdui)` checks if expression is `reinterpret_cast`};
    L -- No --> E;
    L -- Yes --> M{Retrieves cached info from `netnode`};
    M --> N{Removes `reinterpret_cast` helper call};
    N --> O[Updates ctree and refreshes pseudocode];
    O --> P[Deletes cached info from `netnode`];
```
**Title: `reinterpret_cast` Workflow**
Sources:
- [src/cast.cpp:40-41]()
- [src/cast.cpp:79-94]()
- [src/cast.cpp:127-137]()
- [src/cast.cpp:147-148]()
- [src/cast.cpp:59-76]()

### Recast Item

The "Recast item (R)" context menu option assists in changing the type of structure members, local variables, or global variables. This is particularly useful in assignments, typecasts, pointer dereferences, and helper calls.
[doc/recast.md:1-28]()

This operation can be applied to:
*   Variables on the left side of an assignment.
*   Expressions after a C-style typecast.
*   Pointer dereference expressions (e.g., `*(_OWORD *)var`).
*   Arguments of helper calls (e.g., `BYTE(v1)`, `LOBYTE`).
*   Call statements to push arguments' names and types to the callee function prototype.
[doc/recast.md:29-31]()

## Usercall and Argument/Return Type Editing

HRTNG provides features to refine function prototypes, especially for functions with non-standard calling conventions or when dealing with obfuscated binaries.

### Convert to `__usercall`

The "Convert to `__usercall` (U)" context menu option helps in analyzing functions compiled with link-time global optimization, which often use non-standard calling conventions.
[doc/usercall.md:1-4]()

When applied:
*   Undefined variables are converted into function arguments.
*   Spoiled registers are recognized and added to the function type declaration.
[doc/usercall.md:5-6]()

This feature simplifies the process of reverse-engineering functions where IDA's automatic analysis might struggle to correctly identify arguments and calling conventions.

### Argument and Return Type Editing

While not explicitly detailed in the provided snippets, the `rename.h` file suggests functions related to getting and setting types for expressions and variables, which are fundamental to argument and return type editing.
*   `getExpType(cfunc_t *func, cexpr_t* exp)` [src/rename.h:30]() retrieves the type of an expression.
*   `renameVar(ea_t refea, cfunc_t *func, ssize_t varIdx, const qstring* name, vdui_t *vdui = NULL)` [src/rename.h:27]() and `renameExp(ea_t refea, cfunc_t *func, cexpr_t* exp, qstring* name, vdui_t *vdui = NULL, bool derefPtr = false)` [src/rename.h:26]() imply that renaming operations can also influence type propagation.

The `doc/rename-recast.md` also highlights how renaming variables can automatically apply known struct or procedure types, and how changing a VTBL struct member can rename the corresponding procedure.
[doc/rename-recast.md:3-13]()

```mermaid
graph TD
    A[User identifies function with incorrect prototype] --> B{Right-click on function in pseudocode};
    B -- "Convert to __usercall (U)" --> C{`__usercall` conversion triggered};
    C --> D[Analyze function's microcode and register usage];
    D --> E[Identify undefined variables used as arguments];
    E --> F[Identify registers spoiled by the function];
    F --> G[Update function prototype: add arguments, specify spoiled registers];
    G --> H[Refresh pseudocode view];

    A --> I{User identifies specific argument/return type issue};
    I -- "Set item type" (Y) --> J[User manually sets type for variable/expression];
    J --> K[HRTNG propagates type changes];
    K --> L[If new name matches known type, apply type automatically];
    L --> H;
```
**Title: Function Prototype Editing Workflow**
Sources:
- [doc/usercall.md:1-6]()
- [doc/rename-recast.md:3-13]()
- [src/rename.h:26-30]()

## Integration with Other Features

The literal and type casting features are integrated with other HRTNG functionalities:
*   **COM Helper**: The `comhelper.cpp` module [src/comhelper.cpp:1-345]() uses type information and GUID recognition to enhance COM object analysis, which often involves specific interface types and method calls.
*   **API Hash Resolution**: While `apihashes.cpp` [src/apihashes.cpp:1-233]() primarily deals with resolving API names from hashes, the correct typing of function arguments and return values (potentially influenced by literal recognition) is crucial for accurate hash calculation and matching.
*   **String Decryption**: The mass string decryption feature [doc/appcall.md:1-56]() relies on correctly identified function prototypes and argument types to extract encrypted data and decryption keys.
*   **Extended Xrefs**: The extended xrefs feature [doc/xrefs_ex.md:1-8]() provides usage context for variables and function calls, which benefits from accurate type information and literal annotations.

Sources:
- [src/comhelper.cpp:1-345]()
- [src/apihashes.cpp:1-233]()
- [doc/appcall.md:1-56]()
- [doc/xrefs_ex.md:1-8]()

---

# Page: Refactoring and Code Readability

# 3.6 Refactoring and Code Readability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/plugins/notepad-md.py](bin/plugins/notepad-md.py)
- [doc/ctree-graph.md](doc/ctree-graph.md)
- [doc/hidden-assign.md](doc/hidden-assign.md)
- [doc/invert-if.md](doc/invert-if.md)
- [doc/refactoring.md](doc/refactoring.md)
- [doc/var-reuse.md](doc/var-reuse.md)
- [src/callrefs.cpp](src/callrefs.cpp)
- [src/ctreeg.cpp](src/ctreeg.cpp)
- [src/invert_if.cpp](src/invert_if.cpp)
- [src/invert_if.h](src/invert_if.h)
- [src/refactoring.cpp](src/refactoring.cpp)
- [src/refactoring.h](src/refactoring.h)
- [src/regrefs.cpp](src/regrefs.cpp)
- [src/regrefs.h](src/regrefs.h)

</details>



This page details various features within HRTNG designed to improve code readability and facilitate refactoring efforts. These include a global find and replace utility, tools for managing variable reuse and union creation, an "invert if" statement feature, detection of hidden assignments, a ctree graph viewer, and extended cross-references.

## Global Find & Replace Refactoring

The global find and replace feature, accessible via the context menu "Refactoring... (Shift-R)", allows users to search and replace text across various IDA Pro entities. When activated on a highlighted word in views like Disassembly, Decompiler, Types, or Structures, a non-modal dialog appears, displaying search results.

The results are categorized into folders based on the entity type:
*   **func**: Function names.
*   **farg**: Argument names within function prototypes.
*   **gvar**: Global variable names.
*   **lvar**: Local variable names, grouped by function.
*   **cmts**: User-defined comments.
*   **nfmt**: Type names for user-defined number formats (e.g., `offsetof`/`sizeof` structures or enum names).
*   **type**: Type names (structures and unions for IDA versions less than 8.5).
*   **udm**: Structure or union member names.
*   **msig**: Microcode signature names.
*   **note**: IDA notepad text.

Users can double-click or press "Enter" on a result to navigate to the corresponding function or type body. Pressing "Del" skips a replace operation for the selected row, marking it with a strikeout, and pressing "Del" again undoes the skip. The results list can be toggled between a grouped folder view and a plain view (the only option for IDA versions less than 7.7) by right-clicking and unchecking "Show folders". Additional columns like "Address/TypeID" and "Kind" can be displayed via the "Columns..." context menu option.

The "Search for" and "Replace with" fields can be edited, dynamically updating the results. Leading and trailing spaces are automatically removed from these fields. The refactoring process supports case-sensitive matching (`RFF_CASESN`), whole-word matching (`RFF_WWORDS`), and regular expressions (`RFF_REGEXP`) [src/refactoring.cpp:129-131](). Whole-word matching treats the underscore character (`_`) as a word divider, and only ISO basic Latin alphabet letters and numbers are considered word characters [doc/refactoring.md:27-28]().

Applying changes with the "OK" button initiates the renaming process. The "Output window" provides feedback on any issues. All renaming operations, except for MSIGs, can be undone using the "Ctrl-Z" hotkey in IDA 7.7 and later [doc/refactoring.md:29-30]().

The core logic for finding and replacing is encapsulated within the `refac_t` structure [src/refactoring.cpp:130-149](). The `match` method [src/refactoring.cpp:190-238]() handles the actual matching logic, including regular expression support and word boundary checks. The `eRF_kind_t` enum [src/refactoring.cpp:46-58]() defines the types of entities that can be refactored.

### Refactoring Workflow
```mermaid
graph TD
    A[User highlights text in IDA view] --> B{Right-click and select "Refactoring..."};
    B --> C{Refactoring dialog opens};
    C --> D[Search results populated based on highlighted text];
    D --> E{User modifies "Search for" / "Replace with" fields};
    E --> F{Results list dynamically updates};
    F --> G{User interacts with results:};
    G -- "Double-click/Enter" --> G1[Navigate to item];
    G -- "Del" --> G2[Toggle skip replace];
    G -- "Right-click" --> G3[Toggle folders/columns];
    G --> H{User clicks "OK"};
    H --> I[Apply changes to IDA database];
    I --> J[Check "Output window" for status];
    J -- "IDA 7.7+" --> K[Ctrl-Z to undo (except MSIGs)];
```
**Refactoring Workflow**

Sources:
* [src/refactoring.cpp:46-58]()
* [src/refactoring.cpp:129-131]()
* [src/refactoring.cpp:130-149]()
* [src/refactoring.cpp:190-238]()
* [doc/refactoring.md:1-30]()

## Variable Reuse and Union Creation

The "Unite var reuse" context menu option helps in situations where a single variable is used with different data types throughout a function. When activated on a variable, the plugin scans its usage and identifies all distinct types it's associated with. It then prompts the user to confirm the creation of a union type containing all these identified types. After confirmation, the newly created union type can be applied to the variable, and the variable can be renamed for clarity [doc/var-reuse.md:1-6](). This feature improves type accuracy and code readability by explicitly representing the variable's polymorphic usage.

Sources:
* [doc/var-reuse.md:1-6]()

## Invert "if" statement

The "Invert if-statement" feature, available by right-clicking on an `if` keyword in the pseudocode, transforms an `if (cond) { statements1; } else { statements2; }` block into `if (!cond) { statements2; } else { statements1; }` [doc/invert-if.md:1-26](). This can improve readability in certain scenarios by rephrasing conditional logic.

This feature is implemented in `src/invert_if.cpp`. It works by creating an inverted condition (`lnot(new cexpr_t(cif.expr))`) and swapping it with the original condition, then swapping the `then` and `else` branches of the `cif_t` structure [src/invert_if.cpp:77-86](). A `netnode` named "$ hexrays inverted-if" [src/invert_if.cpp:53]() is used to store the addresses of inverted `if` statements, ensuring persistence across IDA sessions [src/invert_if.cpp:94-105](). The `convert_marked_ifs` function [src/invert_if.cpp:155-170]() reapplies these inversions when the ctree is rebuilt.

The `find_if_statement` function [src/invert_if.cpp:110-152]() identifies the `if` statement under the cursor, handling both the `if` keyword and `else` lines by checking `citem_t` and `ITP_ELSE` tail marks. A workaround for `INTERR 50683` is included to fix `jmp_cnd_ea` values [src/invert_if.cpp:60-72]().

This feature is obsolete since IDA 9.4 and is only available when built with older SDK versions [doc/invert-if.md:3-4](), [src/invert_if.h:3]().

### Invert If Statement Process
```mermaid
graph TD
    A[User right-clicks on 'if' or 'else' in pseudocode] --> B{`find_if_statement` called};
    B -- "Returns `cinsn_t*` for if statement" --> C{`add_inverted_if` called};
    C --> D[If statement EA added/removed from `inverted_ifs` vector];
    D --> E[Netnode "$ hexrays inverted-if" updated for persistence];
    E --> F{`do_invert_if` called};
    F --> G[Condition inverted (`!cond`)];
    G --> H[Then/Else branches swapped];
    H --> I[Decompiler view refreshed (`refresh_func_ctext`)];
```
**Invert If Statement Process**

Sources:
* [src/invert_if.cpp:53]()
* [src/invert_if.cpp:60-72]()
* [src/invert_if.cpp:77-86]()
* [src/invert_if.cpp:94-105]()
* [src/invert_if.cpp:110-152]()
* [src/invert_if.cpp:155-170]()
* [src/invert_if.h:3]()
* [doc/invert-if.md:1-26]()
* [doc/invert-if.md:3-4]()

## Hidden Assignments

The "Hidden assignments" feature identifies and highlights assignments that might not be immediately obvious in the decompiled code, often due to compiler optimizations or complex expressions. This helps in understanding data flow and potential side effects that are not explicitly visible as simple assignment statements.

Sources:
* [doc/hidden-assign.md]()

## Ctree Graph Viewer

The Ctree graph viewer, accessible via "View/Graphs/Show ctree graph" when a pseudocode window is active, displays the Abstract Syntax Tree (AST) of the decompiled procedure in IDA's WinGraph32 window [doc/ctree-graph.md:1-5](). This tool is particularly useful for Hex-Rays decompiler plugin developers, as it provides a visual representation of the intermediate language structure. The item under the keyboard cursor in the pseudocode view is highlighted in the graph, aiding in navigation and understanding the relationship between pseudocode and its underlying AST.

It's important to note that WinGraph32 is not included in IDA installation packages since version 9.2. However, symlinking or copying WinGraph32 from an older IDA version can make it functional with newer IDA versions [doc/ctree-graph.md:7-8]().

Sources:
* [doc/ctree-graph.md:1-8]()

## Extended Xrefs

The extended cross-references feature provides more detailed and context-aware cross-references than IDA's default functionality. This includes:

*   **Call Xrefs with Arguments**: When viewing cross-references to a function (e.g., via Shift-X or Jump, Jump to call xrefs...), HRTNG displays all calls with their arguments, even if they span multiple lines of pseudocode [src/callrefs.cpp:15-16](). This is achieved by decompiling a specific range around the call site and reconstructing the call line [src/callrefs.cpp:94-129]().
*   **Global Variable Xrefs**: The feature also shows cross-references to global variables [src/callrefs.cpp:16]().
*   **Helper Calls**: It identifies and displays helper calls, which can be useful for finding inlined code [src/callrefs.cpp:16]().
*   **Register Xrefs**: The `regrefs` function [src/regrefs.h:2]() provides a list of direct references to a register from the current instruction. This involves generating microcode (`mbl_array_t`), building a control flow graph, and analyzing use-def chains (`graph_chains_t`) to collect references [src/regrefs.cpp:99-177](). The results are presented in a chooser (`rxref_chooser_t`) showing the type (use/def), address, and instruction [src/regrefs.cpp:61-95]().

The `xref_info_t` structure [src/callrefs.cpp:26-30]() stores information about each cross-reference, including text, effective address, and xref type. The `cxref_chooser_t` class [src/callrefs.cpp:134-145]() is a custom chooser for displaying call xrefs.

### Register Xrefs Process
```mermaid
graph TD
    A[User requests register xrefs at EA] --> B{`regrefs(ea, gco)` called};
    B --> C[Generate microcode (`mbl_array_t`) for function containing EA];
    C --> D[Build microcode graph];
    D --> E[Analyze calling conventions];
    E --> F[Prepare `mlist_t` for the operand];
    F --> G[Find operand in microcode (`mba->find_mop`)];
    G --> H[Get use-def and def-use chains (`get_ud`, `get_du`)];
    H --> I[Collect definitions and uses (`collect_xrefs`)];
    I --> J[Display xrefs in `rxref_chooser_t`];
    J --> K[User selects xref, jumps to address];
```
**Register Xrefs Process**

Sources:
* [src/callrefs.cpp:15-16]()
* [src/callrefs.cpp:16]()
* [src/callrefs.cpp:26-30]()
* [src/callrefs.cpp:94-129]()
* [src/callrefs.cpp:134-145]()
* [src/regrefs.cpp:61-95]()
* [src/regrefs.cpp:99-177]()
* [src/regrefs.h:2]()

---

# Page: Deobfuscation Techniques

# Deobfuscation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/deob.md](doc/deob.md)
- [src/deob.cpp](src/deob.cpp)
- [src/hrtng.cpp](src/hrtng.cpp)

</details>



## Purpose and Scope

This document provides an overview of the deobfuscation techniques implemented in the HRTNG (Hex-Rays Tools Next Generation) plugin. These techniques help reverse engineers analyze code that has been deliberately obfuscated to hinder understanding. For detailed information on specific techniques, refer to the dedicated pages for [Control Flow Unflattening](#4.1), [De-inlining](#4.2), [Microcode Optimization](#4.3), and [API Hash Resolution](#4.4).

The deobfuscation components in HRTNG target common obfuscation methods used by various obfuscators including OLLVM (Obfuscator-LLVM), Hikari Obfuscator, and Tigress, among others.

## Deobfuscation Pipeline

HRTNG implements a comprehensive deobfuscation pipeline that hooks into different maturity stages of the Hex-Rays decompiler. This enables it to apply specialized transformations at the optimal point during decompilation.

### Deobfuscation Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Deobfuscation Pipeline"
        direction TB
        PreProcess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizations"]
        CFUnflat["Control Flow Unflattening"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
        LitReplace["Literal Replacement"]
        PostProcess["deob_postprocess"]
        
        PreProcess --> PreOpt
        PreOpt --> MicroOpt
        MicroOpt --> CFUnflat
        MicroOpt --> Deinline
        MicroOpt --> ApiHash
        MicroOpt --> LitReplace
        CFUnflat & Deinline & ApiHash & LitReplace --> PostProcess
    end
    
    Input["Obfuscated Code"] --> PreProcess
    PostProcess --> Output["Deobfuscated Code"]
```

Sources: [src/deob.cpp:41-48]()

### Pipeline Stages

The deobfuscation pipeline consists of several key stages:

1.  **Pre-processing** (`deob_preprocess`): Initial preparation of the code for deobfuscation.
2.  **Pre-optimized processing** (`deob_preoptimized`): Initial optimizations before main deobfuscation.
3.  **Microcode Optimizations**: Applies various microcode-level optimizations.
4.  **Control Flow Unflattening**: Recovers the original control flow structure.
5.  **De-inlining**: Identifies and extracts inlined functions.
6.  **API Hash Resolution**: Resolves API function calls that use hash-based obfuscation.
7.  **Literal Replacement**: Replaces obfuscated literals with their actual values.
8.  **Post-processing** (`deob_postprocess`): Final clean-up and optimization.

Sources: [src/deob.cpp:41-48]()

## Control Flow Unflattening

Control flow flattening is an obfuscation technique that converts a program's natural hierarchical structure into a flat switch-case structure with a state variable determining the next block to execute. HRTNG's unflattening algorithm reconstructs the original control flow by analyzing the dispatcher mechanism. For details, see [Control Flow Unflattening](#4.1).

### Control Flow Flattening vs. Unflattening

```mermaid
graph TB
    subgraph "Original Control Flow"
        A1["Entry Block"] --> B1["Block 1"]
        A1 --> C1["Block 2"]
        B1 --> D1["Block 3"]
        C1 --> D1
    end
    
    subgraph "Flattened Control Flow"
        A2["Entry Block"] --> Sw["Dispatcher (Switch)"]
        Sw --> B2["Block 1"]
        Sw --> C2["Block 2"]
        Sw --> D2["Block 3"]
        B2 --> Sw
        C2 --> Sw
        D2 --> Sw
        Sw --> E["Exit Block"]
    end
    
    subgraph "Unflattened Control Flow"
        A3["Entry Block"] --> B3["Block 1"]
        A3 --> C3["Block 2"]
        B3 --> D3["Block 3"]
        C3 --> D3
        D3 --> E3["Exit Block"]
    end
    
    "Original Control Flow" -.-> "Flattened Control Flow" -.-> "Unflattened Control Flow"
```

Sources: [src/unflat.cpp]()

### Unflattening Components

The control flow unflattening implementation consists of several key components:

| Component | Description |
|-----------|-------------|
| `JZInfo` | Collects information about comparisons and determines if a function is likely obfuscated |
| `JZCollector` | Finds all jz/jg/jnz/jle comparisons against constant values |
| `JcMapper` | Maps comparison values to their target blocks |
| `CFFlattenInfo` | Stores information about the flattening (comparison variable, dispatcher, etc.) |
| `CFUnflattener` | Implements the unflattening algorithm |

Sources: [src/unflat.cpp]()

### Unflattening Process

```mermaid
flowchart TB
    Start["Start Unflattening"] --> FindDisp["Find Dispatcher Block"]
    FindDisp --> FindCompVar["Identify Comparison Variable"]
    FindCompVar --> MapTargets["Map Comparison Values to Target Blocks"]
    MapTargets --> ReconstCF["Reconstruct Control Flow"]
    ReconstCF --> RemoveDisp["Remove Dispatcher"]
    RemoveDisp --> CleanUp["Clean Up Graph"]
    CleanUp --> End["End Unflattening"]
```

The unflattening process works by:

1.  Finding the dispatcher block (the control flow switch)
2.  Identifying the variables used for dispatch comparison
3.  Mapping each comparison value to its target block
4.  Reconstructing the original control flow by connecting blocks directly
5.  Removing the dispatcher and unnecessary edges
6.  Cleaning up the control flow graph

Sources: [src/unflat.cpp]()

## De-inlining

De-inlining identifies code patterns that have been inlined in multiple places and extracts them into separate functions. This improves code readability and helps identify library functions that have been inlined by the compiler or obfuscator. For details, see [De-inlining](#4.2).

### De-inlining Components

```mermaid
graph TB
    subgraph "De-inlining Process Components"
        BB["sBB (Basic Block)"]
        BBSet["bbs_t (Basic Block Set)"]
        Path["path_t (Block Path)"]
        Freq["freq_t (Frequency Dictionary)"]
        Matcher["sBBGrpMatcher (Block Matcher)"]
        Inline["sInline (Inline Function)"]
        
        BB --> BBSet
        BB --> Path
        BB --> Freq
        BBSet & Path & Freq --> Matcher
        Matcher --> Inline
    end
```

Sources: [src/deinline.cpp]()

### De-inlining Process

The de-inlining process involves:

1.  Building a control flow graph (CFG) of the function
2.  Calculating frequency dictionaries for each basic block
3.  Grouping similar basic blocks
4.  Finding paths between similar basic blocks
5.  Validating potential inlined functions
6.  Replacing inlined code with function calls

Sources: [src/deinline.cpp]()

### Block Matching Algorithm

De-inlining uses a sophisticated algorithm to match similar blocks:

1.  It compares the microcode instruction patterns within blocks
2.  It analyzes the entropy of instructions to ensure the pattern isn't coincidental
3.  It verifies that the blocks have similar control flow structure
4.  It requires a minimum number of instructions for reliable matching

Sources: [src/deinline.cpp]()

## Microcode Optimization for Deobfuscation

Microcode optimization is a key part of the deobfuscation pipeline, simplifying obfuscated code before other deobfuscation techniques are applied. These optimizations target common patterns introduced by obfuscators. For details, see [Microcode Optimization](#4.3).

### Optimization Types

HRTNG applies various microcode optimizations, including:

-   Constant folding and propagation
-   Dead code elimination
-   Expression simplification
-   Pattern-based transformations

These optimizations are particularly effective against arithmetic-based obfuscations that introduce unnecessary operations to hide the actual code logic. The `deobfuscation_optimizer_t` class [src/deob.cpp:200-201]() implements a custom microcode optimizer that handles specific deobfuscation patterns, such as resolving indirect jumps/calls to initialized variables [src/deob.cpp:104-198]().

Sources: [src/deob.cpp:200-201](), [src/deob.cpp:104-198]()

## API Hash Resolution

Many obfuscators replace direct API calls with hash-based lookups to hide which functions are being called. HRTNG includes mechanisms to resolve these hashes back to their original API function names. For details, see [API Hash Resolution](#4.4).

### Hash Resolution Process

```mermaid
flowchart LR
    FindHash["Identify Hash Pattern"] --> LookupHash["Look Up Hash Value"]
    LookupHash --> ResolveApi["Resolve to API Name"]
    ResolveApi --> ReplaceCall["Replace with Direct Call"]
```

The hash resolution process:

1.  Identifies code patterns that use hashes to look up API functions
2.  Determines the hash algorithm being used
3.  Calculates or looks up the resulting API function name
4.  Replaces the hash-based lookup with a direct function reference

Sources: [src/apihashes.cpp]()

## Literal Replacement

Literal replacement identifies obfuscated constant values and replaces them with their actual values, improving code readability. This is handled by the `lit.cpp` module.

### Literal Obfuscation Techniques

Common literal obfuscation techniques include:

-   Splitting constants into multiple operations (e.g., `42` becomes `(12*3)+6`)
-   Using bitwise operations to construct constants
-   Storing constants in memory and loading them indirectly
-   Applying reversible transformations to constants

Sources: [src/lit.cpp]()

## Integration with Decompiler

HRTNG's deobfuscation pipeline is tightly integrated with the Hex-Rays decompiler, allowing it to transform the microcode at different maturity stages. The `decomp_obfus` action [src/hrtng.cpp:108]() triggers the "Decompile obfuscated code" feature, which applies these techniques.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant HR as "Hex-Rays Decompiler"
    participant HRTNG as "HRTNG Plugin"
    
    IDA->>HR: Decompile Function
    HR->>HRTNG: Preprocess (Early)
    HRTNG-->>HR: Apply Early Transformations
    HR->>HRTNG: Preoptimized (Middle)
    HRTNG-->>HR: Apply Main Deobfuscations
    HR->>HRTNG: Postprocess (Late)
    HRTNG-->>HR: Apply Final Refinements
    HR->>IDA: Return Decompiled Code
```

Sources: [src/hrtng.cpp:108](), [doc/deob.md:2-26]()

## Usage

The deobfuscation techniques in HRTNG are applied automatically during decompilation. The plugin analyzes the microcode to detect obfuscation patterns and applies the appropriate deobfuscation techniques. The "Decompile obfuscated code" feature can be accessed via the menu *"View/Open subviews/Decompile obfuscated code (Alt-F5)"* [doc/deob.md:2]().

### Configuration Options

The deobfuscation components include several configuration options, accessible via a dialog when using the "Decompile obfuscated code" feature [doc/deob.md:29-32]():

-   **Allow Patching**: For `metapc` processor, patches double conditional jumps to unconditional jumps [doc/deob.md:31-42]().
-   **Fast CFG**: Uses disassembler and flow chart regeneration for faster chunk collection [doc/deob.md:43-52]().
-   **Func regeneration**: Re-creates and re-analyzes the function from scratch after chunks are collected [doc/deob.md:53-54]().

Sources: [doc/deob.md:2-54]()

---

# Page: Control Flow Unflattening

# Control Flow Unflattening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/import_unf_types.md](doc/import_unf_types.md)
- [doc/opt.md](doc/opt.md)
- [doc/turn-off-4unflat.png](doc/turn-off-4unflat.png)
- [doc/unflat.md](doc/unflat.md)
- [src/opt.cpp](src/opt.cpp)
- [src/unflat.cpp](src/unflat.cpp)
- [src/unflat.h](src/unflat.h)

</details>



Control Flow Unflattening is a deobfuscation technique in HRTNG that recovers the original program structure from code obfuscated using control flow flattening. This page explains how the unflattener identifies flattened control flow patterns, analyzes the dispatch mechanism, and reconstructs the natural program flow. For related deobfuscation techniques, see [De-inlining](#4.2) and [Microcode Optimization](#4.3).

## What is Control Flow Flattening?

Control flow flattening is an obfuscation technique that transforms structured control flow (if-else statements, loops, etc.) into a flattened form using a state variable and a central dispatcher. This makes the code more difficult to understand and analyze.

### Flattened Control Flow Structure

![Control Flow Flattening Structure](control-flow-flattening)

```mermaid
graph TD
    subgraph "Original Code Structure"
        A[Initial Block] --> B[Condition]
        B -->|true| C[Block 1]
        B -->|false| D[Block 2]
        C --> E[Final Block]
        D --> E
    end
    
    subgraph "Flattened Control Flow"
        A2[Initial Block] --> S[Set state=1]
        S --> Disp[Dispatcher Block]
        Disp -->|"state==1"| B2[Condition Check]
        Disp -->|"state==2"| C2[Block 1]
        Disp -->|"state==3"| D2[Block 2]
        Disp -->|"state==4"| E2[Final Block]
        B2 -->|"Set state=2 or 3"| Disp
        C2 -->|"Set state=4"| Disp
        D2 -->|"Set state=4"| Disp
        E2 --> Exit[Exit Function]
    end
```

Sources: [src/unflat.cpp:1-17]()

## Unflattening Process Overview

The unflattening process involves several key steps:

![Unflattening Process](unflattening-process)

```mermaid
graph TD
    Input["Obfuscated Function"] --> Detection["Detection Phase"]
    
    subgraph "Detection Phase"
        JZC["Collect jz/jg conditions"]
        FindC["Find comparison variable"]
        FindA["Find assignment variable"]
    end
    
    subgraph "Analysis Phase"
        Map["Map jump conditions to blocks"]
        DOM["Compute dominators"]
        Build["Build flattening structure"]
    end
    
    subgraph "Reconstruction Phase"
        Record["Record graph changes"]
        RemoveG["Remove unnecessary gotos"]
        Apply["Apply control flow changes"]
    end
    
    Detection --> Analysis["Analysis Phase"]
    Analysis --> Reconstruction["Reconstruction Phase"]
    Reconstruction --> Output["Deobfuscated Function"]
    
    JZC --> FindC
    FindC --> FindA
    
    FindA --> Map
    Map --> DOM
    DOM --> Build
    
    Build --> Record
    Record --> RemoveG
    RemoveG --> Apply
```

Sources: [src/unflat.cpp:67-71](), [src/unflat.cpp:595-846]()

## Key Components

### Detection System

The unflattener first determines if a function contains flattened control flow by analyzing patterns of conditional jumps (`jz`/`jg`/`jnz`/`jle`) in the microcode.

#### JZInfo and JZCollector

The `JZInfo` and `JZCollector` classes identify likely obfuscated functions by:

1. Looking for multiple comparisons against a single variable.
2. Checking if the constant values have sufficient entropy (close to 50% 1-bits).
3. Collecting all conditional jumps that compare against constant values.

```mermaid
classDiagram
    class JZInfo {
        +mop_t* op
        +int nSeen
        +qvector~mop_t*~ nums
        +ShouldBlacklist() bool
    }
    
    class JZCollector {
        +qvector~JZInfo~ m_SeenComparisons
        +ssize_t m_nMaxJz
        +visit_minsn() int
    }
```

| Check | Purpose | Threshold |
|-------|---------|-----------|
| Minimum comparisons | Ensure enough conditional jumps exist | ≥ `MIN_NUM_COMPARISONS` (2) |
| Entropy calculation | Check for pseudorandom constants | 32-65% 1-bits |
| Size threshold | Filter out small integer comparisons | Constants > 0x10000 |

Sources: [src/unflat.cpp:99-152](), [src/unflat.cpp:158-214](), [src/unflat.cpp:30]()

### Variable Identification and Analysis

After detection, the unflattener identifies the key variables in the flattening mechanism.

#### CFFlattenInfo

The `CFFlattenInfo` structure manages the core analysis:

1. Identifies the first block in the function before control flow dispatch begins.
2. Finds both the comparison variable (used in the switch) and assignment variable (updated after each case).
3. In some obfuscation schemes, these may be the same variable.

```c
struct CFFlattenInfo {
    mop_t opAssigned;     // Variable that receives new state values
    mop_t opCompared;     // Variable used in the switch statement
    mop_t opSubCompared;  // Secondary comparison variable (for nested dispatchers)
    int iFirst, iDispatch; // Block numbers for first block and dispatcher
    
    // Methods
    mblock_t* GetFirstBlock(mbl_array_t* mba);
    bool GetAssignedAndComparisonVariables(mbl_array_t *mba);
};
```

Sources: [src/unflat.cpp:595-846](), [src/unflat.cpp:614-651](), [src/unflat.cpp:654-796]()

### Mapping and Relationship Analysis

#### JcMapper

The `JcMapper` class maps jump conditions to their target blocks by analyzing conditional jumps:

1. Maintains maps associating numeric keys with target block numbers.
2. Handles different types of comparisons (`jz`, `jle`, `jg`) separately.
3. Uses `FindComparesInUseChain()` to track variable usage through def-use chains.

```mermaid
classDiagram
    class JcMapper {
        +KeyToBlock_t KeyToBlockJz
        +KeyToBlock_t KeyToBlockJle
        +KeyToBlock_t KeyToBlockJg
        +JTargetBlocks_t JTargetBlocks
        +mop_t* m_CompareVar
        +mop_t* m_SubCompareVar
        +mop_t* m_AssignVar
        +int m_DispatchBlockNo
        +addCmp()
        +FindComparesInUseChain()
        +FindBlockByKey()
    }
```

Sources: [src/unflat.cpp:278-483](), [src/unflat.cpp:424-440]()

#### Dominator Analysis

The `ComputeDominators` function computes block relationships to understand the original control flow structure:

1. Implements a standard iterative data flow algorithm to compute dominators.
2. A block A dominates block B if every path from the entry block to B must go through A.
3. This information helps identify related blocks that were part of the same original control structure.

Sources: [src/unflat.cpp:548-593]()

### Control Flow Reconstruction

#### DeferredGraphModifier

The `DeferredGraphModifier` class handles the reconstruction of the original control flow graph:

1. Records graph changes (edge additions and removals) during analysis.
2. Applies all changes at once after analysis is complete.
3. Updates `goto` instructions to reflect the new control flow structure.

```mermaid
classDiagram
    class DeferredGraphModifier {
        +mbl_array_t* mba
        +qvector~pair~int,int~~ m_RemoveEdges
        +qvector~pair~int,int~~ m_AddEdges
        +Replace()
        +Apply()
        +ChangeGoto()
    }
```

Single `goto` elimination is also performed by the `RemoveSingleGotos` function, which removes redundant `goto` chains to improve the readability of the decompiled code.

Sources: [src/unflat.cpp:1066-1174](), [src/unflat.cpp:971-1060]()

## Unflattening Algorithm

The complete unflattening process includes these main steps:

1.  **Detection**:
    *   Collect all comparison instructions with the `JZCollector` class.
    *   Identify the comparison variable with the highest number of comparisons.
    *   Verify that the constants used in comparisons have sufficient entropy.
2.  **Structure Analysis**:
    *   Find the first block and dispatcher block.
    *   Identify the assignment variable that updates the state.
    *   Detect if there's a separate comparison variable used in the dispatcher.
3.  **Mapping Creation**:
    *   Use `JcMapper` to analyze conditional jumps and map condition values to target blocks.
    *   Track variable usage through def-use chains to find all comparisons.
    *   Handle complex comparison patterns (`jz`, `jle`, `jg` conditions).
4.  **Dominance Analysis**:
    *   Compute block dominance relationships.
    *   Identify clusters of blocks that belong to the same original control structure.
5.  **Reconstruction**:
    *   Record graph changes using `DeferredGraphModifier`.
    *   Create direct edges between blocks according to the original flow.
    *   Remove unnecessary jumps and blocks.
    *   Clean up vacuous GOTOs to improve code readability.

Sources: [src/unflat.cpp:67-71](), [src/unflat.cpp:595-846]()

## Supported Obfuscators

The unflattening module is designed to handle control flow flattening from several common obfuscators:

1.  **obfuscator-llvm**: A common LLVM-based obfuscator that implements control flow flattening ([https://github.com/obfuscator-llvm/obfuscator/wiki/Control-Flow-Flattening](https://github.com/obfuscator-llvm/obfuscator/wiki/Control-Flow-Flattening)).
2.  **Hikari Obfuscator**: A more recent obfuscator with additional obfuscation techniques ([https://github.com/HikariObfuscator/Hikari](https://github.com/HikariObfuscator/Hikari)).
3.  **Tigress**: Another control flow obfuscator ([https://tigress.wtf/flatten.html](https://tigress.wtf/flatten.html)).
4.  **FinSpy malware**: The code has been specifically adapted to handle this malware's flattening style, particularly for solving problems with multiple flattening loops in one procedure.

Sources: [src/unflat.cpp:1-17]()

## Limitations

The control flow unflattener has several limitations:

*   May not detect all variations of flattening techniques.
*   Complex nested flattening might not be fully recovered.
*   Requires certain patterns (like entropy in constants) to be present for detection.
*   Multiple flattening loops in a single procedure can be challenging, though the current implementation includes specific modifications to address this, especially for FinSpy malware.

Sources: [src/unflat.cpp:7-17]()

## Integration with HRTNG

The control flow unflattener is part of the broader deobfuscation pipeline in HRTNG, working alongside other systems. It operates at the microcode level, transforming the internal representation of the code before it's converted to the final decompiled output.

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Decompiler["Hex-Rays Decompiler"]
    
    subgraph "HRTNG Deobfuscation Pipeline"
        direction TB
        Preprocess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizers"]
        Unflat["Control Flow Unflattener (unflattening)"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
    end
    
    Decompiler --> Preprocess
    Preprocess --> PreOpt
    PreOpt --> MicroOpt
    MicroOpt --> Unflat
    MicroOpt --> Deinline
    MicroOpt --> ApiHash
    Unflat --> Output["Deobfuscated Code"]
    Deinline --> Output
    ApiHash --> Output
```

Sources: [src/unflat.cpp:22-28]()

## Using the Unflattener

The control flow unflattener is automatically applied during the decompilation process. The HRTNG plugin maintains blacklists and whitelists of addresses to track which functions have been processed:

*   **White List (`g_WhiteList`)**: Functions that were successfully unflattened. Functions added to this list via `ufAddWL()` [src/unflat.cpp:86-89]().
*   **Black List (`g_BlackList`)**: Functions that don't contain flattened control flow. Functions added to this list via `ufAddBL()` [src/unflat.cpp:77-80]().
*   **Gray List (`g_GrayList`)**: Functions that have obfuscation but either failed to unflatten or the user chose to see the original code. Functions added to this list via `ufAddGL()` [src/unflat.cpp:95-98]().
*   **Fail List (`g_FailList`)**: Functions where deobfuscation failed. Functions added to this list via `ufAddFL()` [src/unflat.cpp:108-111]().

The current state of the unflattener for a function is reported in a comment in the first line of the pseudocode. The unflattener can be disabled/enabled via the decompiler's context menu.

Sources: [src/unflat.cpp:67-71](), [src/unflat.cpp:73-115](), [doc/unflat.md:13-14]()

---

# Page: De-inlining

# De-inlining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/deinline.md](doc/deinline.md)
- [src/deinline.cpp](src/deinline.cpp)
- [src/deinline.h](src/deinline.h)

</details>



This page details the "De-inlining" feature of HRTNG, which focuses on identifying and collapsing inlined code blocks within decompiled microcode. This process involves creating a library of inline functions and then matching these patterns in the target binary's microcode. The goal is to improve code readability by replacing complex inlined sequences with a simplified `call inline_name()` representation.

The implementation is inspired by the GraphSlick plugin [src/deinline.cpp:21-22](). It leverages frequency dictionaries of Hex-Rays microcode instructions and their operand types, along with block relationships, to achieve platform- and compiler-agnostic matching [doc/deinline.md:6-7]().

## Core Concepts

The de-inlining process relies on several key concepts:

*   **Microcode Frequency Dictionaries**: For each basic block, a frequency dictionary of microcode instruction opcodes and their operand types is calculated. This allows for pattern matching that is robust against minor variations in instruction ordering or specific register/stack usage [doc/deinline.md:14-15]().
*   **Basic Block Kinds (`eBBKind`)**: Basic blocks are categorized based on their role in an inline pattern:
    *   `eBBK_whole`: A common block type where the entire block's instruction frequency dictionary is used for matching. Inner blocks of a chain typically have this type [src/deinline.cpp:150-151]().
    *   `eBBK_head`: The starting block of an inline chain, where only the tail instructions are used for pattern matching [src/deinline.cpp:152]().
    *   `eBBK_tail`: The ending block of an inline chain, where only the head instructions are used for pattern matching [src/deinline.cpp:153]().
    *   `eBBK_single`: A single block that is not part of a chain, where the pattern is a subset of its instructions [src/deinline.cpp:154]().
*   **Inline Library**: A collection of predefined inline function patterns stored in `.inl` files within the IDA profile directory (e.g., `~/.idapro/inlines` or `%APPDATA%/Hex-Rays/IDA Pro/inlines`) [doc/deinline.md:10-11, 70-71](). These patterns are loaded during plugin initialization [doc/deinline.md:11]().
*   **Microcode Maturity**: De-inlining operates at a high microcode maturity level, specifically `MMAT_GLBOPT2`, to ensure the microcode and control flow graph are well-optimized before analysis [src/deinline.h:38](). This helps in identifying stable patterns.

### Data Structures

The `src/deinline.cpp` file defines several custom data structures to manage basic blocks, frequencies, and inline patterns:

*   `sBB`: Represents a basic block, storing its start and end addresses (`bgn`, `end`), an index (`idx`), its `eBBKind`, predecessor and successor blocks (`preds`, `succs`), a frequency dictionary (`freq`), and the count of instructions (`instCnt`). It also holds a pointer to the list of microinstructions (`minsnlst`) [src/deinline.cpp:158-167]().
*   `bbs_t`: A sorted set of `sBB` pointers, used to represent collections of basic blocks, such as predecessors, successors, or matched groups [src/deinline.cpp:68-79]().
*   `freq_t`: A map storing `cmdtype_t` (packed microcode opcode and operand types) to their frequency count within a basic block [src/deinline.cpp:82]().
*   `cmdtype_t`: A `uint32` that packs the microcode opcode and the types of its operands (`l`, `r`, `d`) into a single value for efficient comparison [src/deinline.cpp:81, 131-134](). The `optype` function normalizes operand types (e.g., registers, global, stack variables are all considered `mop_l`) [src/deinline.cpp:111-114]().
*   `pathstr_t`: A string of `char32_t` used to represent group numbers in a path, facilitating path comparison [src/deinline.cpp:86]().
*   `paths_t`: A map storing found normalized paths, keyed by the head block's address or a micro-instruction within it [src/deinline.cpp:97]().
*   `inlines_t`: A map associating library inline patterns (`sInline*`) with `paths_t` [src/deinline.cpp:98]().

#### Diagram: Core Data Structures

```mermaid
graph TD
    A[sBB] --> B{bgn: ea_t}
    A --> C{end: ea_t}
    A --> D{idx: int32}
    A --> E{kind: eBBKind}
    A --> F[preds: bbs_t]
    A --> G[succs: bbs_t]
    A --> H[freq: freq_t]
    A --> I{instCnt: uint32}
    A --> J{minsnlst: minsn_t*}

    F --> A
    G --> A

    H --> K{cmdtype_t: uint32}
    H --> L{frequency: uint32}

    M[bbs_t] --> A

    N[cmdtype_t] --> O{opcode: mcode_t}
    N --> P{l.t: mop_t}
    N --> Q{r.t: mop_t}
    N --> R{d.t: mop_t}

    S[paths_t] --> T{ea_t (key)}
    S --> U[path_t (value)]

    V[inlines_t] --> W{sInline* (key)}
    V --> S

    subgraph "Basic Block Representation"
        A
        F
        G
    end

    subgraph "Frequency Analysis"
        H
        K
        L
        N
        O
        P
        Q
        R
    end

    subgraph "Collections"
        M
        S
        U
        V
        W
    end
```
Sources: [src/deinline.cpp:68-98, 111-114, 150-167]()

## De-inlining Workflow

The de-inlining process follows these general steps:

1.  **Initialization**: At plugin startup, library inlines are loaded from `.inl` files [doc/deinline.md:11](). The `deinline_init()` function handles this [src/deinline.h:33]().
2.  **Microcode Analysis**: When a function is decompiled, the de-inliner takes control at a late stage of Hex-Rays decompilation (specifically `MMAT_GLBOPT2`) [doc/deinline.md:12, src/deinline.h:38]().
3.  **Frequency Dictionary Calculation**: For each basic block in the function's microcode, a frequency dictionary (`freq_t`) is calculated using the `freq_visitor_t` [src/deinline.cpp:118-148](). This visitor iterates through microinstructions, packing their opcode and operand types into `cmdtype_t` and incrementing their count in the dictionary.
4.  **Pattern Matching**: The calculated frequency dictionaries and block relationships are compared against the loaded library inlines.
5.  **Substitution**: Matched inline patterns (subgraphs of blocks) are cut from the microcode and replaced with a `call inline_name()` helper [doc/deinline.md:15]().
6.  **Argument/Return Identification**: If available, def/use chains are analyzed to identify registers and stack variables defined outside the inline but used inside (arguments), or defined inside and used outside (returns) [doc/deinline.md:16-17]().
7.  **Pseudocode Display**: Inlines are displayed in the pseudocode as subroutine calls, e.g., `crypto.rc4.set_key(ctx, key, keylen);` [doc/deinline.md:20-23]().

#### Diagram: De-inlining Data Flow

```mermaid
graph TD
    A[Plugin Initialization] --> B{Load Library Inlines (.inl files)}
    B --> C[Library Inlines (sInline objects)]

    D[Function Decompilation] --> E{Hex-Rays Microcode Generation (MMAT_GLBOPT2)}
    E --> F[Microcode Basic Blocks (mblock_t)]

    F --> G{Calculate Frequency Dictionaries for each sBB}
    G --> H[sBB objects with freq_t]

    H --> I{Match sBBs and their relationships against Library Inlines}
    I --> J{Found Inline Matches}

    J --> K{Cut Matched Blocks from Microcode}
    K --> L{Replace with "call inline_name()" helper}

    L --> M{Analyze Def/Use Chains for Arguments/Returns}
    M --> N[Modified Microcode]

    N --> O[Pseudocode Generation]
    O --> P[Pseudocode with Inline Calls]

    subgraph "Setup"
        A
        B
        C
    end

    subgraph "Analysis & Transformation"
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
    end

    subgraph "Output"
        O
        P
    end
```
Sources: [src/deinline.cpp:118-148](), [src/deinline.h:33, 38](), [doc/deinline.md:11-17, 20-23]()

## Key Functions and Classes

*   `deinline(mbl_array_t *mba)`: The main function responsible for performing the de-inlining process on a given microcode block array (`mba`) [src/deinline.h:21]().
*   `sBB`: The basic block representation used internally for matching. Its `calcFreq` method populates the `freq` dictionary [src/deinline.cpp:189-195]().
*   `freq_visitor_t`: A `minsn_visitor_t` subclass that traverses microinstructions within a basic block to build the frequency dictionary (`freq_t`) [src/deinline.cpp:118-148]().
*   `optype(mopt_t op)`: A helper function that normalizes operand types for `cmdtype_t` calculation, treating different variable types (register, global, stack) as a single local variable type (`mop_l`) [src/deinline.cpp:109-114]().
*   `XXable_inlines(ea_t entry_ea, bool bDisable)`: Enables or disables the display of inlines for a given function [src/deinline.h:27]().
*   `deinline_hint(vdui_t *vu, qstring *result_hint, int *implines)`: Provides a hint for an inline call, showing its approximate contents [src/deinline.h:28, 31]().
*   `inl_create_from_whole_mba(mbl_array_t *mba, const char* name, qstring* errorStr)`: Creates a new inline pattern from a microcode block array [src/deinline.h:29]().
*   `selection2inline(ea_t bgn, ea_t end)`: Creates an inline from a selected range of addresses [src/deinline.h:30]().
*   `save_inlines()`: Saves newly created inlines to the library [src/deinline.h:32]().

## Creating Library Inlines

HRTNG provides several ways to create new inline patterns to populate the library [doc/deinline.md:36]():

1.  **From Graph mode (Disassembly View)**:
    *   Select nodes (basic blocks) in the graph view using `Ctrl` + left-click.
    *   Right-click and select "Group nodes", then "Create 'inline' from grouped nodes" [doc/deinline.md:38-43]().
    *   The plugin verifies the selection (single entry/exit) and generates microcode for the selected blocks [doc/deinline.md:44]().
    *   A dialog appears to set the inline name and review the microcode [doc/deinline.md:45]().
2.  **From Plain Disassembly View**:
    *   Select a range of instructions using `Shift` + Arrows or `Alt-L` [doc/deinline.md:49]().
    *   Right-click and select "Create 'inline' from selection" [doc/deinline.md:49]().
    *   Hex-Rays microcode is generated for the selected area, and a dialog appears for naming and validation [doc/deinline.md:50-51]().
3.  **From Pseudocode View**:
    *   Select a part of the pseudocode using `Shift` + Arrows or `Alt-L` [doc/deinline.md:55]().
    *   Right-click and select "Create 'inline' from selection" [doc/deinline.md:55]().
    *   The plugin aligns the selection to basic block boundaries and re-decompiles the function to create the inline from the microcode [doc/deinline.md:56-57]().
4.  **From Microcode View (IDA 9.3+)**:
    *   Open the Microcode Explorer (`Ctrl-Shift-F8`) and raise maturity to `MMAT_GLBOPT2` [doc/deinline.md:65-66]().
    *   Select a part of the microcode using `Shift` + Arrows [doc/deinline.md:67]().
    *   Right-click and select "Create 'inline' from selection" [doc/deinline.md:67]().
    *   Verify that the addresses are aligned to basic block or top-level micro-instruction boundaries [doc/deinline.md:68]().

New inlines are initially named based on their address range (e.g., `inline_40A97C_40AA20`) and can be renamed using the "Rename inline (N)" context menu or hotkey 'N' [doc/deinline.md:32, 61](). Renaming an inline with an empty name deletes it [doc/deinline.md:32]().

The inline library is organized hierarchically based on the inline name. For example, an inline named `test1.test2.test` will create folders `test1/test2` and save the inline as `test.inl` within that structure [doc/deinline.md:70-73]().

## User Interaction

*   **Enable/Disable Inlines**: Context menu options "Enable inlines" and "Disable inlines" control the display of inlined code [doc/deinline.md:2](). `XXable_inlines` is the underlying function [src/deinline.h:27]().
*   **Rename Inline**: "Rename inline (N)" context menu or 'N' hotkey [doc/deinline.md:2]().
*   **Jump to Xref**: `Shift-X` or "Jump/Jump to xref Ex" navigates to other inlines with the same name within the current procedure [doc/deinline.md:30]().
*   **Inline Hint**: Hovering the mouse over an inline call in pseudocode displays its approximate contents as a hint [doc/deinline.md:26](). The `deinline_hint` function provides this functionality [src/deinline.h:28, 31]().

Sources: [src/deinline.h:21-34](), [doc/deinline.md:2, 11-17, 20-23, 26, 30, 32, 36-73]()

---

# Page: Microcode Optimization

# Microcode Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/auto-cmt.md](doc/auto-cmt.md)
- [doc/deob.md](doc/deob.md)
- [doc/ijmp.md](doc/ijmp.md)
- [doc/opt.md](doc/opt.md)
- [doc/var-auto-rename.md](doc/var-auto-rename.md)
- [src/deob.cpp](src/deob.cpp)
- [src/deob.h](src/deob.h)
- [src/opt.cpp](src/opt.cpp)
- [src/unflat.cpp](src/unflat.cpp)
- [src/unflat.h](src/unflat.h)

</details>



## Purpose and Overview

This document details the microcode optimization system within the HRTNG plugin, a critical component in the deobfuscation pipeline that transforms complex obfuscated patterns in microcode into simpler, more readable expressions. Microcode optimization identifies and simplifies common obfuscation techniques at the microcode level, thereby exposing the underlying program logic.

For information on how microcode optimization fits into the broader deobfuscation framework, see [Deobfuscation Techniques](#4). For more details on how the decompiler microcode works, see [Microcode Explorer](#5.1).

Sources: [src/opt.cpp:1-3]()

## System Architecture

The microcode optimization system acts as a transformation layer during the decompilation process, intercepting and modifying microcode instructions before they're converted to C pseudocode.

### Microcode Optimizer in the Deobfuscation Pipeline

```mermaid
flowchart LR
    subgraph "Hex-Rays Decompiler Pipeline"
        direction LR
        MMAT_GENERATED["MMAT_GENERATED\n(Raw Microcode)"]
        MMAT_LOCOPT["MMAT_LOCOPT\n(Local Optimizations)"]
        MMAT_CALLS["MMAT_CALLS\n(Call Analysis)"]
        MMAT_GLBOPT["MMAT_GLBOPT\n(Global Optimizations)"]
        MMAT_FINAL["MMAT_FINAL\n(Final Microcode)"]
        
        MMAT_GENERATED --> MMAT_LOCOPT
        MMAT_LOCOPT --> MMAT_CALLS
        MMAT_CALLS --> MMAT_GLBOPT
        MMAT_GLBOPT --> MMAT_FINAL
    end
    
    subgraph "HRTNG Microcode Optimization"
        direction TB
        InstOptimizer["InstOptimizer\n(Pattern Matcher)"]
        PatternRecognizers["Pattern Recognition\nFunctions (pat_*)"]
        Transformers["Transformation\nFunctions"]
        
        InstOptimizer --> PatternRecognizers
        PatternRecognizers --> Transformers
        Transformers --> InstOptimizer
    end
    
    MMAT_LOCOPT -.-> InstOptimizer
    InstOptimizer -.-> MMAT_LOCOPT
    
    MMAT_CALLS -.-> InstOptimizer
    InstOptimizer -.-> MMAT_CALLS
    
    MMAT_GLBOPT -.-> InstOptimizer
    InstOptimizer -.-> MMAT_GLBOPT
```

The HRTNG microcode optimizer integrates with the Hex-Rays decompiler pipeline by installing a custom instruction optimizer handler (`InstOptimizer`) that intercepts microcode during various maturity stages. When a pattern is recognized, it transforms the instruction directly.

Sources: [src/opt.cpp:1092-1132](), [src/opt.cpp:1134-1142]()

## Core Components and Operation

### Instruction Optimizer

The `InstOptimizer` class is the central component that implements the `optinsn_t` interface provided by the Hex-Rays SDK. This allows HRTNG to hook into the decompiler's optimization process.

```mermaid
classDiagram
    class optinsn_t {
        +func(mblock_t*, minsn_t*, int): int
    }
    
    class InstOptimizer {
        +func(mblock_t*, minsn_t*, int): int
        -opt_op_visitor_t: visitor
    }
    
    class opt_op_visitor_t {
        +visit_mop(mop_t*, const tinfo_t*, bool): int
    }
    
    optinsn_t <|-- InstOptimizer
    InstOptimizer *-- opt_op_visitor_t
```

The `InstOptimizer` iterates through all operands of an instruction using a visitor pattern, attempting to optimize each operand. Then it tries to optimize the top-level instruction itself.

Sources: [src/opt.cpp:1092-1132](), [src/opt.cpp:1033-1090]()

### Pattern Matching Process

The system uses a pattern-matching approach to identify obfuscated code structures. Each pattern-matching function (prefixed with `pat_`) analyzes a specific instruction type and its operands to determine if they match a known obfuscation pattern.

```mermaid
flowchart TB
    Start["Instruction to optimize"] --> OptimizeInsn["OptimizeInsn()"]
    OptimizeInsn --> CheckOpcode["Check instruction opcode"]
    
    CheckOpcode --> |"m_or"| OrPatterns["Try OR patterns:\npat_OrAndNot()\npat_OrViaXorAnd()\npat_OrNegatedSameCondition()\npat_LogicAnd1()\npat_MulSub2()"]
    CheckOpcode --> |"m_and"| AndPatterns["Try AND patterns:\npat_MulSub()"]
    CheckOpcode --> |"m_xor"| XorPatterns["Try XOR patterns:\npat_LnotOrLnotLnot()\npat_LogicAnd1()"]
    CheckOpcode --> |"m_bnot"| BnotPatterns["Try BNOT patterns:\npat_BnotOrBnotConst()"]
    CheckOpcode --> |"m_call"| CallPatterns["Try CALL patterns:\ncall_ARITH_2const()\ncall_ARITH_0xNN()"]
    CheckOpcode --> |"m_add/m_sub"| AddSubPatterns["Try ADD/SUB patterns:\npat_AddSub()"]
    CheckOpcode --> |"others"| OtherPatterns["Try other patterns"]
    
    OrPatterns --> Result["Return if optimized (1) or not (0)"]
    AndPatterns --> Result
    XorPatterns --> Result
    BnotPatterns --> Result
    CallPatterns --> Result
    AddSubPatterns --> Result
    OtherPatterns --> Result
```

When a pattern is matched, the corresponding transformation is applied to simplify the code.

Sources: [src/opt.cpp:1033-1090]()

## Optimization Types

The microcode optimizer implements two primary categories of optimizations:

### Magic Call Replacements

These optimizations replace function calls that perform simple operations with direct microcode operations, eliminating the function call overhead and making the code more readable.

| Function Call Pattern | Replacement | Description |
|----------------------|-------------|-------------|
| `LDX_0xNN(x)` | `[x + NN]` | Memory access at offset |
| `RET_0xNN()` | `NN` | Constant return value |
| `ADD_0xNN(x)` | `x + NN` | Addition with constant |
| `SUB_0xNN(x)` | `x - NN` | Subtraction with constant |
| `AND_0xNN(x)` | `x & NN` | Bitwise AND with constant |
| `OR__0xNN(x)` | `x \| NN` | Bitwise OR with constant |
| `XOR_0xNN(x)` | `x ^ NN` | Bitwise XOR with constant |
| `ADD(n1, n2)` | Result of `n1 + n2` | Addition of two constants |
| `SUB(n1, n2)` | Result of `n1 - n2` | Subtraction of two constants |
| `AND(n1, n2)` | Result of `n1 & n2` | Bitwise AND of two constants |
| `OR_(n1, n2)` | Result of `n1 \| n2` | Bitwise OR of two constants |
| `XOR(n1, n2)` | Result of `n1 ^ n2` | Bitwise XOR of two constants |

Sources: [src/opt.cpp:906-941](), [src/opt.cpp:943-990](), [doc/opt.md:3-27]()

### Opaque Predicate Removal

Opaque predicates are conditions that always evaluate to the same value (true or false) but are obfuscated to appear variable. The optimizer identifies and simplifies these patterns:

| Obfuscated Pattern | Simplified Form | Description |
|--------------------|----------------|-------------|
| `(x & 1) \| (y & 1)` | `(x \| y) & 1` | Combines bitwise operations |
| `(x & 1) ^ (y & 1)` | `(x ^ y) & 1` | Combines bitwise operations |
| `(x * (x-1)) & 1` | `0` | Always evaluates to 0 |
| `~(x * (x - 1)) \| -2` | `-1` | Always evaluates to -1 |
| `(x & y) \| (x ^ y)` | `x \| y` | Simplifies to OR |
| `x \| !x` | `1` | Always evaluates to 1 |
| `(x & c) \| (~x & d)` | `x ^ d` | Simplifies when c == ~d |
| `!(!x \|\| !y)` | `x && y` | Double negation removal |
| `~(~x \| n)` | `x & ~n` | Simplifies double NOT with OR |
| `x ^ a == b` | `x == a ^ b` | Moves XOR to right side of comparison |

Sources: [src/opt.cpp:376-410](), [src/opt.cpp:426-463](), [src/opt.cpp:465-534](), [src/opt.cpp:559-619](), [src/opt.cpp:709-842](), [src/opt.cpp:844-870](), [src/opt.cpp:872-903](), [src/opt.cpp:1013-1029](), [doc/opt.md:28-43]()

## Pre/Post-processing Deobfuscation in `deob.cpp`

The `deob.cpp` module handles pre- and post-processing steps for deobfuscation, particularly focusing on control flow and indirect jump/call resolution. This module works in conjunction with the microcode optimizers to clean up and simplify obfuscated code.

### `deobfuscation_optimizer_t`

The `deobfuscation_optimizer_t` class, defined in `src/deob.cpp`, is another `optinsn_t` implementation that specifically targets deobfuscation patterns that are not handled by the general `InstOptimizer`. It focuses on resolving indirect jumps and calls to initialized variables.

```mermaid
classDiagram
    class optinsn_t {
        +func(mblock_t*, minsn_t*, int): int
    }
    class deobfuscation_optimizer_t {
        +func(mblock_t*, minsn_t*, int): int
    }
    class ijmp_0way_op_visitor_t {
        +visit_mop(mop_t*, const tinfo_t*, bool): int
        +glbaddr: mop_t*
        +set: mop_t*
        +addReg: mop_t*
    }

    optinsn_t <|-- deobfuscation_optimizer_t
    deobfuscation_optimizer_t --> ijmp_0way_op_visitor_t : uses
```

The `deobfuscation_optimizer_t::func` method primarily calls `callOrJmp2InitedVar` to handle `m_icall` and `m_ijmp` instructions.
Sources: [src/deob.cpp:200-213]()

### Indirect Jump/Call Resolution (`callOrJmp2InitedVar`)

The `callOrJmp2InitedVar` function attempts to resolve indirect calls (`m_icall`) and jumps (`m_ijmp`) where the target address is derived from an initialized global variable. This is a common obfuscation technique where the actual target is hidden behind arithmetic operations involving a global address.

The function performs the following steps:
1. **Identifies `m_icall` or `m_ijmp`**: Checks if the instruction is an indirect call or jump.
2. **Extracts Operands**: It expects the target operand to be an instruction (`mop_d`) that performs an `m_add` or `m_sub` operation. It then extracts the numeric and non-numeric parts of this operation.
3. **Resolves Initialized Variable**: It calls `replaceReadOnlyInitedVar2Val` (defined in `src/helpers.cpp`) to resolve the value of the global variable.
4. **Optimizes Instruction**: If successful, it optimizes the instruction using `blk->optimize_insn(ins)` or `ins->optimize_solo()`.
5. **Optional Patching**: If `DF_PATCH` flag is set and the processor is x86-64, it attempts to patch the underlying assembly instructions to convert the indirect call/jump into a direct one, often by changing `add reg, mem` to `lea reg, [target_address]`. This involves modifying bytes in the IDB.
Sources: [src/deob.cpp:104-198]()

### `ijmp_0way_op_visitor_t`

This visitor is used to analyze operands of indirect jump/call instructions to identify patterns involving global addresses, `set` instructions, or `add` operations with global addresses. It helps `callOrJmp2InitedVar` in identifying the components of the obfuscated target calculation.
Sources: [src/deob.cpp:63-91]()

### Pre- and Post-processing Hooks

The `deob.cpp` module also provides `deob_preprocess` and `deob_postprocess` functions, which are called before and after the main decompilation process. These functions can perform broader transformations or cleanup operations on the microcode array (`mbl_array_t`).

- `deob_preprocess`: This function is called before microcode generation. It can be used to prepare the microcode for deobfuscation, for example, by marking certain blocks as unreachable (`unreachBlocks`).
- `deob_postprocess`: This function is called after microcode generation. It can perform final cleanup or transformations, such as handling newly discovered jump targets (`new_dests`).

Sources: [src/deob.h:22-24]()

### Unflattening Integration

The `deob.cpp` module is closely related to the control flow unflattening logic in `src/unflat.cpp`. The `unflattening` function is a key part of the deobfuscation process, aiming to restore the original control flow graph from flattened structures. The `JZCollector` and `JZInfo` structures in `src/unflat.cpp` are used to identify obfuscated functions based on the entropy of comparison constants, which helps in deciding whether to apply unflattening.
Sources: [src/unflat.cpp:182-220](), [src/unflat.cpp:123-175](), [src/unflat.h:2]()

## Implementation Details

### Pattern Recognition Helper Functions

The system employs several helper functions to extract and analyze operands:

| Function | Purpose |
|----------|---------|
| `ExtractNumAndNonNum` | Separates numeric and non-numeric operands |
| `ExtractByOpcodeType` | Finds operands with specific opcode types |
| `TunnelThroughAnd1` | Handles expressions with `& 1` pattern |
| `TunnelThroughOrMinus2` | Handles expressions with `\| -2` pattern |
| `ExtractLogicallyNegatedTerm` | Finds and extracts negated terms |
| `AreConditionsOpposite` | Identifies logically opposite conditions |
| `CheckAndExtractOpsSubBy1` | Extracts operands from `x - 1` patterns |

These helper functions make the pattern-matching logic more modular and easier to maintain.

Sources: [src/opt.cpp:20-151](), [src/opt.cpp:214-261](), [src/opt.cpp:539-557]()

### Data Flow Analysis

For more complex patterns, the optimizer performs basic data flow analysis to track how values propagate through instructions:

```mermaid
flowchart TB
    subgraph "Data Flow Tracking"
        FindInsWithTheOp["FindInsWithTheOp()"] --> my_find_def_backwards["my_find_def_backwards()"]
        my_find_def_backwards --> build_def_list["mblock_t::build_def_list()"]
        FindInsWithTheOp --> TraceAndExtractOpsMovAndSubBy1["TraceAndExtractOpsMovAndSubBy1()"]
    end
    
    subgraph "Uses in Pattern Matching"
        pat_MulSub["pat_MulSub()"] --> TraceAndExtractOpsMovAndSubBy1
        pat_MulSub2["pat_MulSub2()"] --> TraceAndExtractOpsMovAndSubBy1
        pat_MulSub2 --> FindInsWithTheOp
    end
```

This allows the system to recognize patterns that span multiple instructions, where the relation between operands isn't immediately apparent.

Sources: [src/opt.cpp:289-346](), [src/opt.cpp:348-367](), [src/opt.cpp:489-533](), [src/opt.cpp:579-612]()

## Integration with Hex-Rays

The optimizer is integrated with the Hex-Rays decompiler through the initialization and cleanup functions:

```cpp
void opt_init()
{
    install_optinsn_handler(&instOptimizer);
}

void opt_done()
{
    remove_optinsn_handler(&instOptimizer);
}
```

These functions register and unregister the `InstOptimizer` with the Hex-Rays SDK, allowing the optimizer to intercept and modify microcode instructions during decompilation.

Sources: [src/opt.cpp:1134-1142]()

## Limitations and Considerations

1. The magic call replacements do not currently account for register spoiling or stack balance in certain calling conventions.
2. Some patterns are only optimized at specific maturity levels of the decompiler to avoid interfering with other optimizations.
3. The system relies on syntactic pattern matching rather than semantic analysis, which may miss semantically equivalent but syntactically different obfuscations.

Sources: [doc/opt.md:9-10]()

## Summary

The Microcode Optimization system in HRTNG provides a powerful mechanism for deobfuscating code by recognizing and simplifying complex patterns in the microcode. By intercepting and transforming instructions during the decompilation process, it helps reveal the underlying logic of obfuscated programs, making them more analyzable for reverse engineers.

The system works through pattern matching and transformation, identifying known obfuscation techniques and replacing them with equivalent but simpler expressions. This process is facilitated by helper functions that extract and analyze operands, making the pattern-matching logic more modular and maintainable.

---

# Page: API Hash Resolution

# API Hash Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api-hashes.md](doc/api-hashes.md)
- [src/apihashes.cpp](src/apihashes.cpp)
- [src/lit.cpp](src/lit.cpp)
- [src/rename.h](src/rename.h)

</details>



## Purpose and Scope

The API Hash Resolution system identifies and resolves API function hash values commonly found in obfuscated code or malware. Instead of directly referencing API function names, malicious code often calculates hash values of API function names to obscure which Windows API functions it's utilizing. This system recognizes these hashes and maps them back to their original API function names, making the code more readable and easier to analyze.

This page covers the implementation, workflow, and usage of the API hash resolution system in the HRTNG plugin. For information on more general deobfuscation techniques, see [Deobfuscation Techniques](#4).

## Overview

```mermaid
flowchart TD
    subgraph "Input"
        HashVals["Hash Values in Code"]
    end

    subgraph "API Hash Resolution System"
        direction LR
        HashAlgos["Hash Algorithm Library"]
        HashDB["API Name-to-Hash Database"]
        Scanner["Hash Scanner"]
        Annotator["Code/Data Annotator"]
    end

    subgraph "Output"
        ResAPI["Resolved API Names"]
    end
    
    ApiList["apilist.txt"] --> HashDB
    HashVals --> Scanner
    HashAlgos --> HashDB
    HashDB --> Scanner
    Scanner --> Annotator
    Annotator --> ResAPI
```

Sources: [src/apihashes.cpp:1-559]()

## Hash Resolution Workflow

API hash resolution operates during both static analysis and decompilation phases:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant HRTNG as "HRTNG Plugin"
    participant HashSystem as "API Hash System"
    participant Decompiler as "Hex-Rays Decompiler"
    
    User->>HRTNG: Initialize API hash system
    HRTNG->>HashSystem: Configure hash algorithm
    HRTNG->>HashSystem: Load API list
    HashSystem->>HashSystem: Calculate hashes
    
    Note over IDA,HashSystem: Static Analysis Phase
    
    IDA->>HashSystem: make_code event
    HashSystem->>IDA: Add API name comments
    IDA->>HashSystem: make_data event
    HashSystem->>IDA: Set names/add comments
    
    Note over Decompiler,HashSystem: Decompilation Phase
    
    User->>Decompiler: View function
    Decompiler->>HRTNG: Decompile callback
    HRTNG->>HashSystem: Scan pseudocode
    HashSystem->>Decompiler: Annotate literals
```

Sources: [src/apihashes.cpp:260-381]()

## Supported Hashing Algorithms

The system supports multiple hashing algorithms commonly used by malware authors. These algorithms are defined in `src/apihashes.cpp` and include various common hashing schemes.

| Algorithm | Description | Default Parameters |
|-----------|-------------|-------------------|
| Custom | Custom hash function | Basis: 0, Prime: 16777619 |
| Ror | Rotate Right hash | Basis: 0, Prime: 13 |
| RorUp | Rotate Right hash with uppercase conversion | Basis: 0, Prime: 13 |
| Metasploit | Metasploit-style hash (library name + API name) | Basis: 0, Prime: 13 |
| RolXor | Rotate Left XOR hash | Basis: 0, Prime: 7 |
| Crc32 | Standard CRC32 implementation | Basis: ~0, Prime: 0xEDB88320 |
| sdbm_djb | SDBM or DJB-like hash | Basis: 0 (sdbm), 5381 (djb), Prime: 65599 (sdbm), 33 (djb) |
| fnv1a | FNV-1a hash | Basis: 0x811c9dc5, Prime: 0x01000193 |
| Murmur3_32 | MurmurHash3 32-bit variant | Basis: 0xC5EDFA84, Prime: 0 |
| halfMD5 | First 8 bytes of MD5 hash | Basis: 0, Prime: 0 |

Sources: [src/apihashes.cpp:34-258]()

## Implementation Details

### Hash Functions

The API hash system implements various hashing algorithms to match those commonly used by malware. Each algorithm is structured as a function with a consistent signature:

```cpp
hash_t HashFunction(const char* libraryName, const char* functionName, int64 basis, int64 prime)
```

The system handles 32-bit hash values by converting them to 64-bit sign-extended form using the `HASH32to64` macro, ensuring compatibility with IDA's internal representation of values [src/apihashes.cpp:29-31]().

Sources: [src/apihashes.cpp:34-176]()

### Hash Database and Scan System

The hash resolution system maintains a map of hash values to API function names. The core logic is encapsulated within the `api_hashes_t` class [src/apihashes.cpp:260-270]().

```mermaid
classDiagram
    class api_hashes_t {
        -std::map<hash_t, qstring> m_hashes
        -bool m_bApihashesInited
        +Initialize(algorithm, basis, prime)
        +LoadAPIList(filename)
        +ScanFunction(cfunc_t*)
        +make_code_callback(insn_t*)
        +make_data_callback(ea_t, asize_t)
        +NotificationHandler(event_id)
    }
    
    class api_hash_visitor_t {
        -cfunc_t* func
        -user_cmts_t* cmts
        -bool cmtModified
        +visit_expr(cexpr_t*)
    }
    
    api_hashes_t --> api_hash_visitor_t : uses
```

The system works through two main mechanisms:

1.  **IDB Callbacks**: The `api_hashes_t::NotificationHandler` [src/apihashes.cpp:337-381]() hooks into IDA's database events (`make_code` and `make_data`) to identify hash values during initial analysis.
2.  **Decompiler Visitor**: The `api_hash_visitor_t` [src/apihashes.cpp:300-335]() is a `ctree_visitor_t` that examines numeric literals in decompiled code to identify API hashes and add comments.

Sources: [src/apihashes.cpp:260-381]()

### User Interface

The system provides a dialog interface for users to select the hashing algorithm, configure basis and prime values, and specify the API list file. This UI is implemented by the `api_hashes_chooser_t` class [src/apihashes.cpp:384-490]().

Sources: [src/apihashes.cpp:384-490]()

## Usage Guide

### Initializing the API Hash System

1.  In IDA Pro, select *"Edit/Other/Turn on APIhashes scan..."* [doc/api-hashes.md:2]().
2.  A dialog window will appear. Hover the mouse cursor over hash names for tooltips with hash details [doc/api-hashes.md:5]().
3.  Select the appropriate hashing algorithm from the dropdown.
4.  The `Basis` and `Prime` fields will be filled with default values, which can be adjusted if needed [doc/api-hashes.md:6-7]().
5.  The plugin reads the API list from `IDADIR/plugins/apilist.txt` [doc/api-hashes.md:8]().

### Adding API List Entries

The `apilist.txt` file has a simple format [doc/api-hashes.md:27-28]():

```
<empty line>
<DllName1>
<ApiName1>
<ApiName2>
...
<ApiNameN>
<empty line>
<DllName2>
<empty line>
<DllName3>
...
```

An example of `apilist.txt` content:
```
ADVAPI32.dll
RegCreateKeyA
RegCreateKeyExA
RegCreateKeyExW
RegCreateKeyW
RegDeleteKeyA

KERNEL32.dll
CreateFileA
CreateFileMappingA
CreateFileW

wininit.exe
```
Sources: [doc/api-hashes.md:30-45]()

### Interpreting Results

After initialization, the system will:

1.  Automatically show the API name in comments if a constant value in pseudocode matches one of the calculated hashes [doc/api-hashes.md:9]().
2.  In the disassembler view, these constants are compared at the moment of code/data creation. To see hash meanings in the disassembler, undefine and then recreate the code/data [doc/api-hashes.md:9]().

## Integration with Decompilation Pipeline

The API hash resolution is part of the deobfuscation pipeline and is applied during microcode optimization. The `api_hashes_t` class registers itself as a `hexrays_callback_t` [src/apihashes.cpp:337-381]() to process microcode events.

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Decompiler["Hex-Rays Decompiler"]
    
    subgraph "HRTNG Deobfuscation Pipeline"
        direction TB
        Preprocess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizers"]
        ApiHash["API Hash Resolution"]
        PostProcess["deob_postprocess"]
    end
    
    Decompiler --> Preprocess
    Preprocess --> PreOpt
    PreOpt --> MicroOpt
    MicroOpt --> ApiHash
    ApiHash --> PostProcess
    PostProcess --> Output["Deobfuscated Code"]
```

The API hash resolution works alongside other deobfuscation techniques to provide a comprehensive solution for understanding obfuscated code.

Sources: [src/apihashes.cpp:337-381]()

## Technical Details

### Hash Collision Handling

The system detects and reports hash collisions when multiple API names resolve to the same hash value. These collisions are logged but don't prevent the system from functioning.

### Performance Considerations

For large API lists, hash calculation may take significant time. The system shows a progress bar and allows cancellation if needed.

### Integration with Literal System

While distinct from the [literal replacement system](src/lit.cpp), both systems share similar goals of improving code readability by replacing numeric constants with meaningful names. The `literal_db` class in `src/lit.cpp` [src/lit.cpp:83-230]() manages a database of literal values for functions and structures, which is conceptually similar to how `api_hashes_t` [src/apihashes.cpp:260-270]() manages API hashes. Both aim to annotate numeric constants with descriptive names.

Sources: [src/apihashes.cpp:446-484](), [src/lit.cpp:83-230]()

## Conclusion

The API Hash Resolution system is a powerful tool for malware analysis, automatically identifying and annotating hashed API references in obfuscated code. By supporting a wide range of hashing algorithms and providing an easy-to-use interface, it significantly speeds up the reverse engineering process for malware that employs API hashing techniques.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MicrocodeExplorer.cpp](src/MicrocodeExplorer.cpp)
- [src/MicrocodeExplorer.h](src/MicrocodeExplorer.h)
- [src/appcall_view.cpp](src/appcall_view.cpp)
- [src/microavx.cpp](src/microavx.cpp)

</details>



This page provides an overview of the supplementary tools and utilities included in the HRTNG (Hex-Rays Tools Next Generation) plugin. These utilities enhance the reverse engineering experience by providing specialized functionality that addresses common challenges in malware analysis and complex software reverse engineering.

For information about specific deobfuscation techniques, see [Deobfuscation Techniques](#4). For details about core features like variable renaming and structure analysis, see [Core Features Overview](#3).

## Microcode Explorer

The Microcode Explorer is a tool for visualizing and analyzing Hex-Rays decompiler microcode at different maturity levels, providing insights into the decompilation process and helping to understand how code transformations work. The `MicrocodeExplorer.cpp` file contains the implementation for this viewer [src/MicrocodeExplorer.cpp:1-823]().

```mermaid
flowchart TB
    subgraph "Microcode Explorer"
        direction LR
        MExpl["Microcode Explorer\nInterface"] --> MaturitySelect["Maturity Selection"]
        MaturitySelect --> GenMicrocode["Generate Microcode"]
        GenMicrocode --> DisplayCode["Display Microcode"]
        DisplayCode --> MBlockView["Microcode Block View"]
        DisplayCode --> MGraphView["Microcode Graph View"] 
        DisplayCode --> MInsnView["Microinstruction Graph"]

        MBlockView --> Navigation["Navigation\n- Jump to Block\n- Jump to Address"]
        MGraphView --> BlockGraph["Block Relationships\nVisualization"]
        MInsnView --> InsnGraph["Instruction\nBreakdown"]
    end

    Decompiler["Hex-Rays\nDecompiler"] --> MExpl
    MExpl --> Analysis["Advanced\nAnalysis"]

    class MExpl,GenMicrocode,MGraphView,MInsnView emphasis
```

**Key Features:**
- Visualize microcode at different maturity levels (MMAT_GENERATED through MMAT_LVARS) [src/MicrocodeExplorer.cpp:18-28]()
- Navigate through microcode blocks by number or address [src/MicrocodeExplorer.cpp:183-200]()
- View microcode as formatted text or as a control flow graph
- Examine individual microinstructions with detailed operand breakdown [src/MicrocodeExplorer.cpp:60-137]()
- Understand the internal transformations applied by the decompiler

### Usage

1. To access the Microcode Explorer:
   - Navigate to "View → Open subviews → Generate pseudocode → [hrt] Microcode Explorer..."
   - Select the desired maturity level from the dialog

2. Navigation and visualization:
   - Press 'G' to jump to a specific block number or address
   - Press 'M' to view the microcode control flow graph
   - Press 'I' to examine a specific microinstruction in detail
   - Double-click on a block reference to jump to that block

The Microcode Explorer provides unique insights into how the Hex-Rays decompiler works internally, which is particularly valuable when dealing with obfuscated code or debugging decompilation issues.

For details, see [Microcode Explorer](#5.1).

Sources: [src/MicrocodeExplorer.cpp:18-28](), [src/MicrocodeExplorer.cpp:60-137](), [src/MicrocodeExplorer.cpp:183-200]()

## AVX Lifter and Appcall Viewer

This section covers two related but distinct tools: the AVX Lifter, which extends microcode generation for AVX/SSE instructions, and the Appcall Viewer, which displays results from appcall-driven operations like mass string decryption.

### AVX Lifter

The AVX Lifter, implemented in `src/microavx.cpp` [src/microavx.cpp:1-1000](), is responsible for translating AVX/SSE instructions into Hex-Rays microcode. This allows the decompiler to correctly represent and analyze code that uses these advanced instruction sets, which are often not natively supported by the decompiler.

```mermaid
flowchart TD
    subgraph "AVX Lifter Process"
        direction LR
        IDA_Instruction["IDA Instruction\n(e.g., VMOVUPS)"] --> Codegen_Hook["Hex-Rays Codegen Hook\n(microavx.cpp)"]
        Codegen_Hook --> AVXIntrinsic_Helper["AVXIntrinsic Helper\n(microavx.cpp)"]
        AVXIntrinsic_Helper --> Microcode_Generation["Microcode Generation\n(m_call, m_mov)"]
        Microcode_Generation --> Decompiler_Output["Decompiler Output\n(Pseudocode)"]
    end

    Codegen_Hook -- "Identifies AVX/SSE" --> is_avx_reg["is_avx_reg()"]
    AVXIntrinsic_Helper -- "Creates intrinsic call" --> set_return_reg["set_return_reg()"]
    AVXIntrinsic_Helper -- "Adds arguments" --> add_argument_reg["add_argument_reg()"]
    AVXIntrinsic_Helper -- "Handles memory ops" --> store_operand_hack["store_operand_hack()"]

    class IDA_Instruction,Codegen_Hook,AVXIntrinsic_Helper,Microcode_Generation emphasis
```

**Key Features:**
- Extends Hex-Rays microcode generation to support AVX, AVX2, and SSE instructions.
- Translates complex vector operations into readable intrinsic function calls (`m_call` with helper names) [src/microavx.cpp:134-135]().
- Handles various operand types including registers (XMM, YMM, ZMM) and memory [src/microavx.cpp:44-49]().
- Provides helper functions for creating intrinsic calls with proper return types and arguments [src/microavx.cpp:141-198]().

### Appcall Viewer

The Appcall Viewer provides a specialized interface for displaying and managing mass string decryption results. It leverages IDA's Appcall feature to execute a program's own decryption functions during debugging. The implementation resides in `src/appcall_view.cpp` [src/appcall_view.cpp:1-411]().

```mermaid
flowchart TB
    subgraph "Appcall View System"
        direction TB
        AppView["Appcall View"] --> Display["Results Display"]
        AppView --> Operations["Operations"]
        
        Display --> ResultsList["Decrypted Strings List"]
        Display --> DetailView["Call Details & Hints"]
        
        Operations --> Jump["Navigation\n- To Disassembly\n- To Pseudocode\n- To Patch Location"]
        Operations --> Apply["Apply Results\n- Write Comments\n- Apply Patches\n- Export to File"]
        Operations --> ReExec["Re-execute with\nDifferent Function"]
    end
    
    Debugger["IDA Debugger"] --> |"Appcall"| DecryptFuncs["Program's Own\nDecryption Functions"]
    DecryptFuncs --> AppView
    
    class AppView,Apply,ReExec emphasis
```

**Key Features:**
- View decrypted strings together with their addresses and any error messages [src/appcall_view.cpp:37-45]().
- Navigate directly to the location of encrypted strings in both disassembly and pseudocode views [src/appcall_view.cpp:93-108]().
- Apply the decryption results as comments or patches in the database [src/appcall_view.cpp:111-137]().
- Export decrypted strings to a text file for further analysis [src/appcall_view.cpp:139-165]().
- Re-execute decryption with a different function for previously identified encrypted strings [src/appcall_view.cpp:167-179]().

For details, see [AVX Lifter and Appcall Viewer](#5.2).

Sources: [src/microavx.cpp:1-1000](), [src/microavx.cpp:44-49](), [src/microavx.cpp:134-135](), [src/microavx.cpp:141-198](), [src/appcall_view.cpp:1-411](), [src/appcall_view.cpp:37-45](), [src/appcall_view.cpp:93-108](), [src/appcall_view.cpp:111-137](), [src/appcall_view.cpp:139-165](), [src/appcall_view.cpp:167-179]()

## COM Helper

The COM Helper is a specialized tool for analyzing and working with COM (Component Object Model) interfaces and objects, making it easier to reverse engineer Windows applications that use COM.

```mermaid
flowchart TB
    subgraph "COM Helper System"
        direction TB
        COMInit["com_init()"] --> LoadGUIDs["Load GUIDs\nfrom clsid.cfg"]
        COMInit --> ImportTypes["Import COM\nTypes from TIL"]
        
        FindGUID["com_find_guid_type()"] --> IdentifyGUID["Identify GUID\nat Address"]
        IdentifyGUID --> NameGUID["Name GUID\nand Interface"]
        NameGUID --> ImportInterface["Import Interface\nType Information"]
        
        ScanFunc["com_scan()"] --> FindCOMCalls["Find CoCreateInstance\nand QueryInterface Calls"]
        FindCOMCalls --> ProcessArgs["Process Call Arguments"]
        ProcessArgs --> ApplyTypes["Apply Interface Types\nto Variables"]
    end
    
    DisasmView["Disassembly\nView"] --> FindGUID
    TypeLib["Type Libraries\n(vc10_64, vc6win)"] --> ImportTypes
    GUIDDatabase["GUID Database\n(clsid.cfg)"] --> LoadGUIDs
    HexRaysView["Hex-Rays\nView"] --> ScanFunc
    
    class COMInit,FindGUID,ScanFunc emphasis
```

**Key Features:**
- Identifies GUIDs (Global Unique Identifiers) in the binary and resolves them to known interface names
- Automatically imports interface type information from type libraries
- Analyzes CoCreateInstance, CoGetClassObject, QueryInterface, and similar COM-related API calls
- Enhances decompiled code by applying correct interface types to variables based on detected GUIDs

### Usage

The COM Helper works automatically when analyzing code that contains COM references:

1. When a GUID data structure is detected, it:
   - Looks up the GUID in its database (clsid.cfg)
   - Renames the GUID with the appropriate interface name
   - Imports the interface type information
   - Adds comments with the GUID string representation

2. When analyzing decompiled code, it:
   - Identifies COM-related API calls
   - Determines the target interface type from the RIID parameter
   - Updates the type of the output variable to match the interface

The COM Helper significantly improves the readability of code that interacts with COM objects by providing meaningful type information and interface names instead of cryptic GUIDs.

For details, see [COM Helper](#5.3).

Sources: [src/comhelper.cpp:119-142](), [src/comhelper.cpp:161-208](), [src/comhelper.cpp:339-345]()

## Patching and Binary Modification

HRTNG provides a suite of tools for patching and modifying binaries, both in the IDA database and directly in files. These utilities are crucial for tasks such as NOP filling, jump patching, search-and-patch operations, and generating `.dec` files for external use.

```mermaid
flowchart TD
    subgraph "Patching and Binary Modification"
        direction LR
        PatchOps["Patching Operations"] --> NOPFill["NOP Fill"]
        PatchOps --> JumpPatch["Jump Patching"]
        PatchOps --> SearchAndPatch["Search and Patch"]
        PatchOps --> DebuggerPatch["Debugger Patching"]
        PatchOps --> FilePatch["File Patching"]
        PatchOps --> DecFileGen["Generate .dec File"]
    end

    InputBinary["Input Binary"] --> PatchOps
    PatchOps --> ModifiedIDB["Modified IDA Database"]
    PatchOps --> ModifiedFile["Modified Binary File"]
    PatchOps --> DecFile[".dec File"]

    class PatchOps,NOPFill,JumpPatch,SearchAndPatch,DecFileGen emphasis
```

**Key Features:**
- **NOP Fill:** Replace instructions with NOPs (No Operation) to disable code execution.
- **Jump Patching:** Modify conditional or unconditional jumps to alter control flow.
- **Search and Patch:** Find specific byte patterns or instructions and replace them.
- **Debugger Patching:** Apply patches directly within the IDA debugger context.
- **File Patching:** Modify the underlying binary file on disk.
- **.dec File Generation:** Create `.dec` files, which are IDA-specific patch files that can be applied to other IDBs or binaries.

These tools provide granular control over binary modification, enabling reverse engineers to test hypotheses, bypass protections, or fix issues directly within the IDA environment.

For details, see [Patching and Binary Modification](#5.4).

Sources: [src/patch.cpp:1-1000]() (example, specific functions for each feature would be cited in child page)

## Type Transformation Tools

HRTNG includes several specialized tools for handling complex type transformations and pointer manipulations that are common in low-level C/C++ code.

```mermaid
flowchart TB
    subgraph "Type Transformation Tools"
        direction TB
        Reinterp["reinterpret_cast\nSystem"] --> ReinterpOps["Operations"]
        ContOf["CONTAINER_OF\nMacro System"] --> ContOfOps["Operations"]
        
        ReinterpOps --> Insert["Insert\nreinterpret_cast"]
        ReinterpOps --> Remove["Remove\nreinterpret_cast"]
        ReinterpOps --> Convert["Convert\nOffset Expressions"]
        
        ContOfOps --> UseContOf["Use CONTAINER_OF\nfor Pointer"]
        ContOfOps --> DestroyContOf["Remove\nCONTAINER_OF"]
        ContOfOps --> AutoConvert["Auto-Convert\nNegative Offsets"]
    end
    
    PtrExpr["Pointer\nExpressions"] --> Reinterp
    Reinterp --> StructAccess["Structure Member\nAccess Expressions"]
    
    NegOffset["Negative Offset\nExpressions"] --> ContOf
    ContOf --> ParentStruct["Parent Structure\nAccess"]
    
    class Reinterp,ContOf,Convert,AutoConvert emphasis
```

### reinterpret_cast System

The reinterpret_cast functionality allows for transforming pointer expressions into structure member accesses, similar to the C++ reinterpret_cast operator but with enhanced visualization in the decompiler.

**Key Features:**
- Convert raw pointer arithmetic (ptr + offset) into structure member access expressions [src/cast.cpp:147-267]().
- Visualize complex data structures when working with void pointers or when type information is limited.
- Maintain the transformation in a persistent database so it's preserved across sessions.

**Usage:**
1. Position the cursor on a pointer expression
2. Right-click and select "[hrt] reinterpret_cast..."
3. Choose the target structure type
4. The expression will be transformed to show structure member access

### CONTAINER_OF Macro Support

The CONTAINER_OF functionality implements support for the common Linux kernel pattern of accessing a containing structure from a pointer to one of its members.

**Key Features:**
- Convert expressions of the form `ptr - offset` into CONTAINER_OF helper calls [src/cast.cpp:367-413]().
- Automatically identify potential container structs based on assignment analysis.
- Provide clear visualization of the relationship between nested structures.

**Usage:**
1. Position the cursor on a pointer subtraction or addition expression
2. Right-click and select "[hrt] Use CONTAINER_OF here"
3. Enter the base structure member information
4. The expression will be transformed to show container structure access

These type transformation tools significantly improve code readability when working with complex data structures, particularly in kernel code, drivers, and other low-level software that makes extensive use of pointer arithmetic and container patterns.

Sources: [src/cast.cpp:33-54](), [src/cast.cpp:147-267](), [src/cast.cpp:367-413](), [src/cast.cpp:419-442]()

## Utility Integration with IDA UI

All the utilities in HRTNG are seamlessly integrated with the IDA Pro user interface, making them easily accessible through menus, keyboard shortcuts, and context menus.

| Tool | Access Method | Keyboard Shortcut | Context |
|------|---------------|-------------------|---------|
| Microcode Explorer | View → Open subviews → Generate pseudocode → [hrt] Microcode Explorer... | - | Function context |
| Appcall View | View → Open subviews → Function calls → [hrt] Last mass-decr results | - | After mass string decryption |
| reinterpret_cast | Context menu in Hex-Rays view | I | On pointer expressions |
| Remove reinterpret_cast | Context menu in Hex-Rays view | I | On reinterpret_cast expressions |
| CONTAINER_OF | Context menu in Hex-Rays view | - | On offset expressions |
| Remove CONTAINER_OF | Context menu in Hex-Rays view | - | On CONTAINER_OF expressions |

These tools complement the core deobfuscation and analysis capabilities of HRTNG by providing specialized utilities for specific reverse engineering tasks, enhancing IDA Pro's built-in functionality with domain-specific knowledge and optimized workflows.

Sources: [src/MicrocodeExplorer.h:5](), [src/appcall_view.cpp:71-74](), [src/cast.cpp:40-42](), [src/cast.cpp:431-432]()

---

# Page: Microcode Explorer

# Microcode Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/mcode-expl.md](doc/mcode-expl.md)
- [src/MicrocodeExplorer.cpp](src/MicrocodeExplorer.cpp)
- [src/MicrocodeExplorer.h](src/MicrocodeExplorer.h)
- [src/appcall_view.cpp](src/appcall_view.cpp)

</details>



## Purpose and Scope

The Microcode Explorer is a tool within the HRTNG plugin that allows reverse engineers to visualize and analyze the intermediate microcode representation used by the Hex-Rays decompiler. This tool is essential for understanding how decompiler optimizations work and for developing custom deobfuscation techniques that operate on the microcode level.

For information about implementing custom microcode optimizations, see [Microcode Optimization](#4.3).

## Overview

Microcode is an intermediate representation that the Hex-Rays decompiler uses during the decompilation process. The decompiler converts assembly code into microcode, applies various optimization passes, and finally generates the C-like pseudocode. By examining this intermediate representation, reverse engineers can better understand the decompilation process and identify opportunities for custom optimizations or deobfuscation techniques.

The Microcode Explorer provides several views of the microcode:

1. Text view of the microcode blocks
2. Graph view of the microcode blocks
3. Graph view of individual microinstructions

Sources: [src/MicrocodeExplorer.cpp:571-684]()

## Microcode Maturity Levels

The Hex-Rays decompiler processes microcode through several optimization stages called "maturity levels." Each level represents a different stage in the decompilation process.

```mermaid
flowchart TB
    subgraph "Microcode Maturity Levels"
        direction TB
        MMAT_GENERATED["MMAT_GENERATED"] --> MMAT_PREOPTIMIZED["MMAT_PREOPTIMIZED"]
        MMAT_PREOPTIMIZED --> MMAT_LOCOPT["MMAT_LOCOPT"]
        MMAT_LOCOPT --> MMAT_CALLS["MMAT_CALLS"]
        MMAT_CALLS --> MMAT_GLBOPT1["MMAT_GLBOPT1"]
        MMAT_GLBOPT1 --> MMAT_GLBOPT2["MMAT_GLBOPT2"]
        MMAT_GLBOPT2 --> MMAT_GLBOPT3["MMAT_GLBOPT3"]
        MMAT_GLBOPT3 --> MMAT_LVARS["MMAT_LVARS"]
    end
```

| Maturity Level | Description |
|----------------|-------------|
| MMAT_GENERATED | Initial microcode generated from assembly |
| MMAT_PREOPTIMIZED | Microcode after initial preprocessing |
| MMAT_LOCOPT | After local optimizations |
| MMAT_CALLS | After call analysis |
| MMAT_GLBOPT1 | After first global optimization pass |
| MMAT_GLBOPT2 | After second global optimization pass |
| MMAT_GLBOPT3 | After third global optimization pass |
| MMAT_LVARS | After local variable analysis |

The Microcode Explorer allows viewing the microcode at any of these maturity levels, which helps understand how the decompiler transforms the code during the decompilation process.

Sources: [src/MicrocodeExplorer.cpp:18-32](), [src/MicrocodeExplorer.cpp:618-628](), [src/MicrocodeExplorer.cpp:630-646]()

## Architecture

The Microcode Explorer consists of several components that work together to visualize and analyze microcode.

```mermaid
classDiagram
    class MicrocodeExplorer {
        +showMicrocodeExplorer()
        +ShowMicrocodeExplorer()
        +AskDesiredMaturity()
    }
    
    class sample_info_t {
        +TWidget *cv
        +mblock_dumper_t md
        +shared_mbl_array_t mba
        +qstring name
    }
    
    class MicrocodeGraphContainer {
        +shared_mbl_array_t m_MBA
        +mblock_qstring_dumper_t m_MQD
        +Display()
    }
    
    class MicrocodeInstructionGraphContainer {
        +MicrocodeInstructionGraph m_MG
        +Display()
    }
    
    class MicrocodeInstructionGraph {
        +Build()
        +Insert()
        +AddEdge()
    }
    
    class mblock_dumper_t {
        +strvec_t lines
        +std::map<int, int> block2line
        +std::map<ea_t, int> ea2line
        +AddLine()
    }
    
    MicrocodeExplorer --> sample_info_t: creates
    MicrocodeExplorer --> MicrocodeGraphContainer: creates
    MicrocodeExplorer --> MicrocodeInstructionGraphContainer: creates
    sample_info_t *-- mblock_dumper_t
    MicrocodeInstructionGraphContainer *-- MicrocodeInstructionGraph
```

Sources: [src/MicrocodeExplorer.cpp:98-105](), [src/MicrocodeExplorer.cpp:107-197](), [src/MicrocodeExplorer.cpp:201-229](), [src/MicrocodeExplorer.cpp:287-311]()

## User Interface and Interaction

The Microcode Explorer integrates with IDA Pro's user interface, providing custom viewers and graph views for the microcode.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro UI"
    participant ME as "Microcode Explorer"
    participant HR as "Hex-Rays Decompiler"
    
    User->>IDA: Select function
    User->>IDA: Open Microcode Explorer
    IDA->>ME: Initialize explorer
    ME->>User: Show maturity level selection dialog
    User->>ME: Select maturity level
    ME->>HR: Generate microcode at selected maturity
    HR-->>ME: Return microcode representation
    ME->>IDA: Display microcode text view
    
    alt View Microcode Graph
        User->>ME: Press 'M' key
        ME->>IDA: Create and display microcode graph
    else View Instruction Graph
        User->>ME: Select instruction and press 'I' key
        ME->>IDA: Create and display instruction graph
    else Navigate to Block
        User->>ME: Press 'G' key and enter block number
        ME->>IDA: Jump to specified block
    end
```

Sources: [src/MicrocodeExplorer.cpp:435-490](), [src/MicrocodeExplorer.cpp:650-684]()

## Key Features

### 1. Microcode Text View

The main view of the Microcode Explorer displays the microcode blocks in text format. Each block contains a series of microinstructions with their operands.

Sources: [src/MicrocodeExplorer.cpp:571-609]()

### 2. Microcode Graph View

The Microcode Graph view represents the microcode blocks as a graph, with each node being a block and edges representing control flow between blocks.

```mermaid
flowchart TD
    subgraph "Microcode Graph View"
        direction TB
        mgr_callback["mgr_callback()"] --> MicrocodeGraphContainer["MicrocodeGraphContainer"]
        MicrocodeGraphContainer --> Display["Display()"]
        Display --> create_graph_viewer["create_graph_viewer()"]
        mgr_callback --> refresh["grcode_user_refresh"]
        mgr_callback --> text["grcode_user_text"]
        refresh --> add_edge["mg->add_edge()"]
        text --> print["mba->get_mblock()->print()"]
    end
```

Sources: [src/MicrocodeExplorer.cpp:285-367](), [src/MicrocodeExplorer.cpp:477-481]()

### 3. Microinstruction Graph View

The Microinstruction Graph view visualizes the structure of a single microinstruction, showing its operands and their relationships.

```mermaid
flowchart TD
    subgraph "Microinstruction Graph View"
        direction TB
        migr_callback["migr_callback()"] --> MicrocodeInstructionGraphContainer["MicrocodeInstructionGraphContainer"]
        MicrocodeInstructionGraphContainer --> MicrocodeInstructionGraph["MicrocodeInstructionGraph"]
        MicrocodeInstructionGraph --> Build["Build()"]
        Build --> Insert["Insert()"]
        Insert --> AddEdge["AddEdge()"]
        migr_callback --> refresh["grcode_user_refresh"]
        migr_callback --> text["grcode_user_text"]
        refresh --> resize["mg->resize()"]
        refresh --> add_edge["mg->add_edge()"]
    end
```

Sources: [src/MicrocodeExplorer.cpp:107-197](), [src/MicrocodeExplorer.cpp:201-229](), [src/MicrocodeExplorer.cpp:232-283](), [src/MicrocodeExplorer.cpp:465-474]()

### 4. Navigation Features

The Microcode Explorer provides several ways to navigate through the microcode:

- Jump to a specific block by number using the 'G' key
- Jump to a specific address
- Double-click on a block reference to navigate to that block
- Press Enter on a block reference to navigate to that block

Sources: [src/MicrocodeExplorer.cpp:369-395](), [src/MicrocodeExplorer.cpp:435-490]()

## Usage Guide

### Opening the Microcode Explorer

1. In IDA Pro, navigate to a function you want to analyze
2. Go to "View > Open subviews > Generate pseudocode > [hrt] Microcode Explorer..."
3. Select the desired maturity level in the dialog

Sources: [src/MicrocodeExplorer.cpp:650-684]()

### Keyboard Shortcuts

| Key | Function |
|-----|----------|
| M | Display microcode graph view |
| I | Display microinstruction graph view (when cursor is on an instruction) |
| G | Jump to a specific block number or address |
| Enter | Jump to the referenced block |
| Double-click | Jump to the referenced block |

Sources: [src/MicrocodeExplorer.cpp:435-490]()

### Viewing Microcode at Different Maturity Levels

To understand how the decompiler transforms the code through different optimization stages, you can open the Microcode Explorer multiple times with different maturity levels and compare the results.

Sources: [src/MicrocodeExplorer.cpp:630-646](), [src/MicrocodeExplorer.cpp:664-682]()

## Integration with Other Systems

The Microcode Explorer integrates with other components of the HRTNG plugin, particularly the deobfuscation systems that operate on microcode.

```mermaid
flowchart TD
    subgraph "HRTNG Plugin Integration"
        direction TB
        MicrocodeExplorer["Microcode Explorer"] --> DecompilerHooks["Decompiler Hooks"]
        MicrocodeExplorer --> DeobfuscationPipeline["Deobfuscation Pipeline"]
        DecompilerHooks --> MicrocodeOptimizers["Microcode Optimizers"]
        DeobfuscationPipeline --> ControlFlowUnflattener["Control Flow Unflattener"]
        DeobfuscationPipeline --> DeInliner["De-inliner"]
        MicrocodeExplorer --> MicrosigSystem["Microcode Signatures (MSIG)"]
    end
```

Sources: [src/MicrocodeExplorer.cpp:4-14]()

## Technical Implementation Details

### Microcode Data Structure

The microcode is represented by the `mbl_array_t` class from the Hex-Rays SDK. This class contains a collection of microcode blocks (`mblock_t`), each with a sequence of microinstructions (`minsn_t`). The `shared_mbl_array_t` type is a `std::shared_ptr` to `mbl_array_t*` [src/MicrocodeExplorer.cpp:16]().

Sources: [src/MicrocodeExplorer.cpp:15-17]()

### Printing and Dumping Microcode

Several helper classes are used to convert the microcode structure into text for display:

- `mblock_virtual_dumper_t`: Base class for dumping microcode blocks [src/MicrocodeExplorer.cpp:141-167]()
- `mblock_qstring_dumper_t`: Dumps microcode to a string [src/MicrocodeExplorer.cpp:169-177]()
- `mblock_dumper_t`: Dumps microcode to a vector of lines with tracking for block numbers and addresses [src/MicrocodeExplorer.cpp:179-203]()

Sources: [src/MicrocodeExplorer.cpp:34-96]()

### Graph Creation

The microcode graphs are created using IDA's graph viewing infrastructure:

1. A custom graph callback function is registered
2. The callback handles refresh requests by adding nodes and edges to the graph
3. The callback also provides text for each node in the graph

Sources: [src/MicrocodeExplorer.cpp:232-283](), [src/MicrocodeExplorer.cpp:285-367]()

## Related Features

The HRTNG plugin includes other tools that complement the Microcode Explorer:

- **Appcall View**: For visualizing results of mass string decryption operations. See [AVX Lifter and Appcall Viewer](#5.2)
- **Microcode Signatures (MSIG)**: For identifying and matching patterns in microcode. See [Microcode Signatures (MSIG)](#3.3)
- **Microcode Optimization**: For implementing custom deobfuscation techniques. See [Microcode Optimization](#4.3)

Sources: [src/appcall_view.cpp:1-411]()

---

# Page: AVX Lifter and Appcall Viewer

# AVX Lifter and Appcall Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/recur-decomp.md](doc/recur-decomp.md)
- [src/MicrocodeExplorer.cpp](src/MicrocodeExplorer.cpp)
- [src/MicrocodeExplorer.h](src/MicrocodeExplorer.h)
- [src/appcall.cpp](src/appcall.cpp)
- [src/appcall_view.cpp](src/appcall_view.cpp)
- [src/microavx.cpp](src/microavx.cpp)
- [src/microavx.h](src/microavx.h)

</details>



This page details the implementation of the AVX/SSE instruction lifter found in `src/microavx.cpp` and the Appcall result viewer UI, primarily handled by `src/appcall.cpp` and `src/appcall_view.cpp`. The AVX lifter translates complex AVX/SSE assembly instructions into Hex-Rays microcode, improving decompilation quality for binaries using these instruction sets. The Appcall viewer provides a user interface to display and interact with the results of mass appcall operations, particularly useful for string decryption.

## AVX/SSE Instruction Lifting

The `src/microavx.cpp` file contains the logic for lifting AVX/SSE instructions into Hex-Rays microcode. This process is crucial for the Hex-Rays decompiler to understand and represent these instructions in a higher-level language, as the decompiler's native microcode might not directly support all AVX/SSE operations. The implementation is a C++ rewrite of a Python plugin, with additional AVX instructions supported.

The core idea is to replace complex AVX/SSE instructions with calls to intrinsic functions in the microcode. These intrinsic functions are then represented in the pseudocode, making the decompiled output more readable and accurate.

### Key Concepts and Data Structures

*   **Register Widths and Type Sizes**: Defines constants for common register widths (XMM, YMM, ZMM) and data type sizes (FLOAT, DOUBLE, DWORD, QWORD) [src/microavx.cpp:33-40]().
*   **Operand Type Checks**: Helper functions like `is_mem_op()`, `is_reg_op()`, `is_xmm_reg()`, `is_ymm_reg()`, `is_zmm_reg()`, and `is_avx_reg()` are used to identify the type and size of operands [src/microavx.cpp:43-49]().
*   **`get_ymm_mreg()`**: Converts an XMM microcode register to its corresponding YMM microcode register [src/microavx.cpp:53-71](). This is important for operations that implicitly clear the upper bits of a YMM register when an XMM register is written to.
*   **`clear_upper()`**: Emits a microcode instruction (`m_xdu`) to clear the upper bits of a YMM register when an XMM register is written, ensuring correct semantics [src/microavx.cpp:74-80]().
*   **`store_operand_hack()`**: A utility function to store a micro-operand (`mop_t`) to a memory location. This function handles differences in IDA SDK versions [src/microavx.cpp:82-116]().
*   **`AVXIntrinsic` Class**: This class simplifies the generation of intrinsic function calls in microcode [src/microavx.cpp:119-198]().
    *   It constructs a `mcallinfo_t` object to define the call's properties, such as calling convention, flags, and arguments [src/microavx.cpp:129-138]().
    *   `set_return_reg()`: Configures the return register and type for the intrinsic call [src/microavx.cpp:141-167]().
    *   `add_argument_reg()`: Adds register arguments with specified types to the intrinsic call [src/microavx.cpp:170-191]().
    *   `add_argument_imm()`: Adds immediate value arguments to the intrinsic call [src/microavx.cpp:193-198]().

### Lifting Process

The lifting process involves hooking into the Hex-Rays microcode generation pipeline. When an AVX/SSE instruction is encountered, the lifter intercepts it and generates a sequence of microcode instructions that represent the instruction's semantics. This often involves:

1.  Identifying the specific AVX/SSE instruction.
2.  Extracting its operands (registers, memory locations, immediate values).
3.  Creating an `AVXIntrinsic` object.
4.  Setting the return type and arguments for the intrinsic based on the instruction's behavior.
5.  Emitting the `m_call` microcode instruction for the intrinsic.
6.  Potentially emitting `m_mov` instructions to move the result of the intrinsic call to the correct destination register.

For example, an instruction like `VPXOR` (bitwise XOR of packed integer values) might be lifted into a call to an intrinsic function like `_mm_xor_si128`.

```mermaid
graph TD
    A[IDA Disassembly] --> B{AVX/SSE Instruction Encountered};
    B -- "Hook microcode generation" --> C[microavx.cpp: AVX Lifter];
    C --> D{Identify Instruction & Operands};
    D --> E[Create AVXIntrinsic object];
    E --> F[Set Return Register & Type];
    E --> G[Add Arguments (Registers, Immediates)];
    G --> H[Emit m_call for Intrinsic];
    H --> I[Emit m_mov for Result (if needed)];
    I --> J[Hex-Rays Microcode];
    J --> K[Decompiled Pseudocode];
```
**Diagram: AVX/SSE Instruction Lifting Process**

Sources:
* [src/microavx.cpp:33-40]()
* [src/microavx.cpp:43-49]()
* [src/microavx.cpp:53-71]()
* [src/microavx.cpp:74-80]()
* [src/microavx.cpp:82-116]()
* [src/microavx.cpp:119-198]()

## Appcall Result Viewer

The Appcall Result Viewer provides a dedicated UI to display and manage the results of mass appcall operations, particularly useful for tasks like string decryption. It allows users to view the original call sites, the decrypted results, and perform actions like jumping to disassembly, pseudocode, patching the IDB, or writing results to a file.

### `Appcaller` Class (`src/appcall.cpp`)

The `Appcaller` class in `src/appcall.cpp` is responsible for orchestrating the appcall process. It initializes the debugger, sets up function call parameters, and executes the target function in the debugged process.

*   **`init()`**: Initializes the `Appcaller` instance with parameters for the appcall, including the target function's address (`funcea`), argument numbers for key and key length, string type, and result display options [src/appcall.cpp:156-196](). It also performs checks on the function's type information.
*   **`initDbg()`**: Handles the debugger initialization. If a debugger is not used (`bDbgEngine` is false), it calls `decr_init()` for decryption without debugging. Otherwise, it manages the debugger state, saves the IDB, and starts the process if not already running [src/appcall.cpp:198-228]().
*   **`is_appcallable()`**: A helper function to determine if a given `cexpr_t` in the pseudocode represents a callable object, and extracts its target address [src/appcall.cpp:95-116]().
*   **`appcallable_locator_t`**: A `ctree_visitor_t` used to locate specific call expressions within a ctree [src/appcall.cpp:118-137]().
*   **`getStringFromBuf()` / `getStringFromMem()`**: Utilities for extracting strings from memory buffers or directly from memory at a given address, handling different string types (C-style, UTF-16) [src/appcall.cpp:49-93]().

### Appcall Viewer UI (`src/appcall_view.cpp`)

The `src/appcall_view.cpp` file implements the user interface for the Appcall Result Viewer. It uses IDA's custom viewer framework to display the results in a tabular format.

*   **`appcall_view_info_t`**: A structure to hold the custom viewer widget and the list of results (`strvec_t`) [src/appcall_view.cpp:37-42]().
*   **Actions**: Several actions are defined to interact with the viewer and its contents [src/appcall_view.cpp:46-67]():
    *   `jump_disasm`: Jumps to the disassembly view of the selected call's address [src/appcall_view.cpp:93-99]().
    *   `jump_pseudocode`: Jumps to the pseudocode view of the selected call's address [src/appcall_view.cpp:101-107]().
    *   `jump_patch`: Jumps to the patch location associated with the selected result.
    *   `write_cmt`: Writes the decrypted string as a comment at the call site [src/appcall_view.cpp:111-123]().
    *   `write_ptch`: Patches the IDB with the decrypted string at the specified patch address [src/appcall_view.cpp:125-137]().
    *   `write_2fil`: Writes the decrypted strings to a file [src/appcall_view.cpp:139-165]().
    *   `reExecAppcall`: Re-executes the appcall for selected entries, useful for debugging or re-evaluation [src/appcall_view.cpp:167-179]().
*   **`appcall_view_reg_act()` / `appcall_view_unreg_act()`**: Functions to register and unregister these actions with IDA's menu system [src/appcall_view.cpp:69-82]().
*   **`write_cmt_or_ptch()`**: A generic function to handle writing comments, patches, or files based on user selection in the viewer [src/appcall_view.cpp:189-207](). It supports applying actions to selected ranges of results.

### Data Flow

1.  **User Initiates Mass Appcall**: The user triggers a mass appcall operation, typically for string decryption. This involves selecting a function to call, specifying arguments (e.g., encrypted string pointer, key, key length), and defining how results should be handled.
2.  **`Appcaller::init()`**: The `Appcaller` object is initialized with the user's parameters.
3.  **`Appcaller::initDbg()`**: The debugger is initialized or prepared.
4.  **Appcall Execution**: The `Appcaller` iterates through identified call sites in the IDB. For each site, it prepares the arguments and executes the target function using IDA's `appcall` mechanism.
5.  **Result Collection**: The return value or a specified argument from the appcall is captured. If it's a pointer to a string, `getStringFromMem()` is used to retrieve the actual string.
6.  **Result Storage**: Each result (original call EA, patch EA, decrypted string) is stored in the `appcaller.calls` vector.
7.  **Viewer Display**: The collected results are then displayed in the custom viewer created by `src/appcall_view.cpp`.
8.  **User Interaction**: The user can interact with the results in the viewer using the registered actions (jump, comment, patch, save to file, re-execute).

```mermaid
graph TD
    A[User Initiates Mass Appcall] --> B{Appcaller::init()};
    B --> C{Appcaller::initDbg()};
    C --> D{Iterate Call Sites};
    D -- "For each call site" --> E[Prepare Appcall Arguments];
    E --> F[Execute Appcall (IDA Debugger)];
    F --> G[Capture Result (e.g., Decrypted String)];
    G --> H[Store Result in appcaller.calls];
    H --> I{All Call Sites Processed?};
    I -- "No" --> D;
    I -- "Yes" --> J[Display Results in Appcall Viewer (appcall_view.cpp)];
    J --> K{User Actions};
    K -- "Jump to Disasm/Pseudocode" --> L[IDA Views];
    K -- "Write Comments" --> M[IDB Comments];
    K -- "Write Patches" --> N[IDB Patches];
    K -- "Write to File" --> O[Output File];
    K -- "Re-execute Appcall" --> D;
```
**Diagram: Appcall Data Flow and Viewer Interaction**

Sources:
* [src/appcall.cpp:156-196]()
* [src/appcall.cpp:198-228]()
* [src/appcall.cpp:95-116]()
* [src/appcall.cpp:118-137]()
* [src/appcall.cpp:49-93]()
* [src/appcall_view.cpp:37-42]()
* [src/appcall_view.cpp:46-67]()
* [src/appcall_view.cpp:93-99]()
* [src/appcall_view.cpp:101-107]()
* [src/appcall_view.cpp:111-123]()
* [src/appcall_view.cpp:125-137]()
* [src/appcall_view.cpp:139-165]()
* [src/appcall_view.cpp:167-179]()
* [src/appcall_view.cpp:69-82]()
* [src/appcall_view.cpp:189-207]()

---

# Page: COM Helper

# COM Helper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cfg/hrtng.cfg](bin/cfg/hrtng.cfg)
- [src/apihashes.h](src/apihashes.h)
- [src/appcall_view.h](src/appcall_view.h)
- [src/cast.cpp](src/cast.cpp)
- [src/cast.h](src/cast.h)
- [src/comhelper.cpp](src/comhelper.cpp)
- [src/comhelper.h](src/comhelper.h)
- [src/crpp.cpp](src/crpp.cpp)
- [src/crpp.h](src/crpp.h)

</details>



The COM Helper system in HRTNG provides tools for analyzing and improving the readability of code that utilizes the Component Object Model (COM). It enhances the reverse engineering process by automatically identifying COM interfaces, recognizing GUIDs, and applying appropriate type information to COM-related variables in decompiled code.

## Purpose and Scope

The COM Helper is designed to help reverse engineers understand COM-related code by:

1. Identifying and annotating COM interface GUIDs 
2. Automatically applying appropriate type information to variables containing COM interfaces
3. Enhancing readability of code that makes use of COM object creation and interface querying

The implementation is inspired by the "comhelper" plugin included in IDA Pro, but integrated into the HRTNG framework with additional capabilities.

Sources: [src/comhelper.cpp:20-22]()

## System Overview

```mermaid
flowchart TB
    subgraph "COM Helper System"
        direction TB
        GUID["GUID Management"]
        TypeDetect["COM Type Detection"]
CallAnalysis["COM Function Call Analysis"]
        TypeApplication["Type Application"]
    end

    DecompiledFunc["Decompiled Function"] --> CallAnalysis
    DecompiledData["Binary Data"] --> GUID
    
    clsidCfg["clsid.cfg File"] --> GUID
    
    GUID --> TypeDetect
    CallAnalysis --> TypeApplication
    TypeDetect --> TypeApplication
    
    TypeApplication --> EnhancedCode["Enhanced Decompiled Code"]
```

The COM Helper system works by analyzing both static data (GUIDs) and decompiled function code to identify COM interfaces and objects. It then applies appropriate type information to improve code readability.

Sources: [src/comhelper.cpp:1-345]()

## GUID Management

The COM Helper includes a robust GUID identification and management system. GUIDs are 128-bit unique identifiers used extensively in COM to identify interfaces, classes, and other entities.

### GUID Structure

```mermaid
classDiagram
    class guid_t {
        +union {
            struct m1 {
                uint32 d1
                uint16 d2
                uint16 d3
                uint16 d4
                uint8 d5[6]
            }
            struct m2 {
                uint64 lo
                uint64 hi
            }
        } u
        +bool fromEa(ea_t ea)
        +void print(qstring* str)
    }
    
    class guid_ex_t {
        +guid_t uid
        +qstring name
    }
```

The `guid_t` structure represents a GUID with methods to read it from memory and format it as a string. The `guid_ex_t` extends this with a name field to store the human-readable identifier.

Sources: [src/comhelper.cpp:44-85]()

### GUID Database Loading

The COM Helper loads known GUIDs from a configuration file (`clsid.cfg`) using the following process:

```mermaid
sequenceDiagram
    participant clsidCfg as "clsid.cfg"
    participant comInit as "com_init()"
    participant guidDB as "guids vector"
    participant typeSys as "IDA Type System"
    
    comInit->>clsidCfg: read_ioports()
    clsidCfg-->>comInit: GUID entries
    comInit->>guidDB: Store GUIDs with names
    comInit->>typeSys: add_til("vc10_64/vc6win")
```

When the system is initialized by `com_init()`, it reads GUID definitions from the `clsid.cfg` file using `read_ioports()` and stores them in the global `guids` vector for later reference. It also imports necessary type libraries (`vc10_64` or `vc6win`) to support COM interface types.

Sources: [src/comhelper.cpp:119-142](), [src/comhelper.cpp:89-117](), [src/comhelper.cpp:87]()

## COM Interface Detection

### GUID Type Recognition

The system recognizes several types that represent GUIDs:

```
- CLSID
- IID 
- GUID
- EFI_GUID
```

When it encounters data of these types in the decompiled code, it attempts to match them against the known GUID database. The `isGUIDtypeName()` function checks if a given type name corresponds to one of these known GUID types [src/comhelper.cpp:144-152](). The `isGUIDtype()` function wraps this check for `tinfo_t` objects [src/comhelper.cpp:154-160]().

Sources: [src/comhelper.cpp:144-160]()

### GUID Identification Process

When a potential GUID is found in the binary, for example, during a data creation event handled by `com_make_data_cb()` [src/comhelper.cpp:210-223](), the `com_find_guid_type()` function is invoked [src/comhelper.cpp:163](). This function:

1. Reads the 16 bytes from the specified address `ea` into a `guid_t` structure [src/comhelper.cpp:166]().
2. Iterates through the `guids` vector to find a matching GUID [src/comhelper.cpp:171]().
3. If found:
   - Sets an appropriate name for the GUID instance using `set_name()` [src/comhelper.cpp:176-179]().
   - Adds a comment with the GUID name using `set_cmt()` [src/comhelper.cpp:180]().
   - Logs the finding [src/comhelper.cpp:181]().
   - Attempts to import the interface type and vtable type (e.g., `IDispatchVtbl`) using `import_type()` [src/comhelper.cpp:183-197]().
4. If not found:
   - Formats the GUID into a string [src/comhelper.cpp:202]().
   - Adds a comment with the formatted GUID string for reference using `set_cmt()` [src/comhelper.cpp:204]().
   - Logs a warning [src/comhelper.cpp:205]().

Sources: [src/comhelper.cpp:163-207]()

## COM Function Call Analysis

The COM Helper analyzes function calls to identify COM-related operations, particularly focusing on interface querying and object creation.

### Supported COM Functions

The `isCreateInstanceCall()` function identifies several COM-related functions and their argument indices for the RIID and object pointers:

| Function | RIID Parameter Index | Object Parameter Index | Total Parameters |
|----------|----------------------|------------------------|------------------|
| CoCreateInstance | 3 | 4 | 5 |
| CoGetClassObject | 3 | 4 | 5 |
| CreateInstance | 1 | 2 | 3 |
| CLRCreateInstance | 1 | 2 | 3 |
| QueryInterface | 1 | 2 | 3 |

Sources: [src/comhelper.cpp:225-237]()

### COM Function Call Processing

```mermaid
flowchart TB
    ComVisitor["com_visitor_t"]-->FindCall["Find COM function call (cot_call)"]
    FindCall-->GetCalleeName["Get callee name"]
    GetCalleeName-->IsCreateInstance["isCreateInstanceCall()"]
    
    IsCreateInstance-->|Yes|ExtractArgs["Extract RIID and object arguments"]
    ExtractArgs-->GetRiidEA["Get RIID effective address"]
    GetRiidEA-->FindGuidType["com_find_guid_type()"]
    
    FindGuidType-->|Found Type Name|GetObjArgType["Get object argument type"]
    GetObjArgType-->|Is void* or dummy|CreateInterfaceType["Create interface pointer type"]
    CreateInterfaceType-->ApplyType["Apply type to object argument"]
    ApplyType-->AddComment["Add comment to call"]
```

The `com_visitor_t` class, derived from `ctree_visitor_t`, traverses the abstract syntax tree of decompiled functions [src/comhelper.cpp:239-242](). Its `visit_expr()` method is overridden to process `cot_call` expressions [src/comhelper.cpp:250-251](). When a relevant call is found:

1. It retrieves the name of the called function [src/comhelper.cpp:253]().
2. `isCreateInstanceCall()` is used to check if it's a recognized COM creation/query function and to get the argument indices [src/comhelper.cpp:254]().
3. If it's a COM call, the RIID argument's effective address (`riid_ea`) is determined [src/comhelper.cpp:260-264]().
4. `com_find_guid_type()` is called to identify the GUID and retrieve its associated type name (`tname`) [src/comhelper.cpp:266]().
5. If a type name is successfully found, the object output parameter (`pobj`) is identified [src/comhelper.cpp:270]().
6. The current type of `pobj` is checked. If it's a `void*` or a generic pointer, a new pointer type to the identified interface (`tname`) is created [src/comhelper.cpp:274-284]().
7. This new type is then applied to the object argument using `set_op_type()` [src/comhelper.cpp:285]().
8. A comment is added to the call expression indicating the inferred interface type [src/comhelper.cpp:286-290]().

Sources: [src/comhelper.cpp:239-345]()

## Integration with IDA and Hex-Rays

The COM Helper integrates with IDA's data and type systems:

1. It registers a callback function (`com_make_data_cb`) to handle data creation events, which identifies GUID data and applies recognition [src/comhelper.cpp:210-223]().
2. It scans decompiled functions using the `com_scan` function, which applies the `com_visitor_t` to identify and process COM-related function calls [src/comhelper.cpp:340-345]().
3. It integrates with type libraries by importing COM-related types when needed during `com_init()` [src/comhelper.cpp:134-141]() and within `com_find_guid_type()` [src/comhelper.cpp:183-197]().

Sources: [src/comhelper.cpp:210-223](), [src/comhelper.cpp:340-345](), [src/comhelper.cpp:134-141](), [src/comhelper.cpp:183-197]()

## Usage Example

When the COM Helper encounters code like:

```c
HRESULT result = CoCreateInstance(rclsid, NULL, CLSCTX_INPROC_SERVER, riid, &ppv);
```

If the GUID in `riid` is recognized as `IWbemLocator`, the COM Helper will:

1. Identify the GUID and label it appropriately.
2. Change the type of `ppv` from `void**` to `IWbemLocator**`.
3. Add helpful comments.

This makes it much easier to understand what interface is being requested and what the code is attempting to do.

## Benefits

The COM Helper system provides several key advantages for reverse engineers:

1. **Automated Type Information**: Automatically applies correct interface types to variables, reducing manual work.
2. **GUID Recognition**: Identifies and labels GUIDs with their human-readable names.
3. **Improved Readability**: Makes COM-related code easier to understand by clarifying interface types and object relationships.
4. **Integrated Analysis**: Works seamlessly within the decompilation process.

## Related Features

For additional type transformation tools that may be useful when working with COM objects, see the "Type Casting" section (5.3.5) which describes the `reinterpret_cast` functionality. This feature, implemented in `src/cast.cpp`, allows users to manually insert or delete `reinterpret_cast` operations in the pseudocode, which can be helpful for explicitly casting between COM interface types or to/from `void*` [src/cast.cpp:32-102]().

Sources: [src/cast.cpp:32-102]()

---

# Page: Patching and Binary Modification

# Patching and Binary Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.cpp](src/helpers.cpp)
- [src/hrtng.cpp](src/hrtng.cpp)
- [src/varval.cpp](src/varval.cpp)

</details>



This page details the various binary patching and modification capabilities offered by HRTNG. These features allow users to alter the loaded binary in IDA Pro, either in the IDB (database) or directly in the debugger/file, to correct analysis issues, bypass obfuscation, or experiment with code changes. The functionalities include NOP filling, jump patching, search-and-patch operations, and the generation of `.dec` files for external patching.

## NOP Fill

The NOP fill functionality allows users to replace a range of instructions with No-Operation (NOP) instructions. This is particularly useful for disabling certain code paths, removing unwanted instructions, or creating space for injecting new code.

The `fill_nops` action is available in the main menu and can be triggered from the disassembly view. Its availability is determined by the `ACT_DECL(fill_nops)` macro, which enables it only when the current widget is `BWN_DISASM` [src/hrtng.cpp:101-101]().

## Jump Patching

Jump patching involves modifying conditional or unconditional jump instructions to alter the control flow of the program. This can be used to redirect execution, skip over problematic code, or force specific branches to be taken.

## Search-and-Patch

The search-and-patch feature enables users to find specific byte sequences or instruction patterns within the binary and replace them with new data. This is a powerful tool for targeted modifications, such as patching out known obfuscation techniques or fixing small errors.

The `searchNpatch` action is declared in `src/hrtng.cpp` [src/hrtng.cpp:102-102]() and is available from the disassembly view.

## Debugger and File Patching

HRTNG provides capabilities to patch the binary either in the debugger's memory or directly in the loaded file.

*   **Debugger Patching**: The `dbg_patch` action allows modifications to be applied to the process currently being debugged. This is useful for live experimentation and testing patches without altering the original file. This action is enabled only when a debugger is active [src/hrtng.cpp:103-103]().
*   **File Patching**: The `file_patch` action applies changes directly to the binary file loaded into IDA Pro. This is for permanent modifications to the executable. This action is available from the disassembly view [src/hrtng.cpp:104-104]().

## .dec File Generation

The `.dec` file generation feature allows users to export all patches made within IDA Pro into a `.dec` file. This file format can then be used by external tools or scripts to apply the same patches to other copies of the binary, facilitating automated patching workflows.

The `create_dec` action is declared in `src/hrtng.cpp` [src/hrtng.cpp:106-106]() and is enabled only if the `is_patched()` function returns `true`, indicating that modifications have been made to the IDB. The `is_patched()` function itself is declared in `src/hrtng.cpp` [src/hrtng.cpp:90-90](). The `create_dec_file()` function is responsible for the actual generation of the `.dec` file [src/hrtng.cpp:91-91]().

### Data Flow for .dec File Generation

The process of generating a `.dec` file involves checking for existing patches and then writing them out to a file.

```mermaid
graph TD
    A[User Triggers "Create .dec file" Action] --> B{Is IDB Patched?};
    B -- Yes --> C[Call create_dec_file()];
    B -- No --> D[Action Disabled];
    C --> E[Retrieve All Patches from IDB];
    E --> F[Format Patches into .dec File Structure];
    F --> G[Write .dec File to Disk];
    G --> H[Confirmation/Error Message];
```

**Diagram: .dec File Generation Data Flow**

Sources:
* [src/hrtng.cpp:90-90]()
* [src/hrtng.cpp:91-91]()
* [src/hrtng.cpp:106-106]()

## Variable Value Assignment (Microcode Assertions)

HRTNG allows users to specify values for registers or stack variables at specific execution points within a function. These assignments are injected into the microcode as assertions, which the decompiler uses during optimization but are not visible in the final decompiled output. This is particularly useful for resolving opaque predicates or guiding the decompiler in obfuscated code.

The core logic for managing these variable value assignments is implemented in `src/varval.cpp`.

### Key Structures and Functions

*   `varval_info_t`: This structure stores information about a single variable value assignment, including the effective address (`ea`), the variable itself (`var` of type `vivl_t`), and the `value` to be assigned [src/varval.cpp:37-43]().
*   `varvals_info_t`: A vector of `varval_info_t` objects, used to store all assignments for a given function [src/varval.cpp:44-44]().
*   `save_varvals(ea_t funcea, const varvals_info_t& vvals)`: Stores the `varvals_info_t` for a function (`funcea`) into an IDA Pro `netnode` [src/varval.cpp:48-64](). This ensures persistence across IDA sessions.
*   `load_varvals(ea_t funcea, varvals_info_t& vvals)`: Retrieves stored variable value assignments from the `netnode` for a given function [src/varval.cpp:74-97]().
*   `del_varvals(ea_t funcea)`: Deletes all stored variable value assignments for a function from the `netnode` [src/varval.cpp:99-105]().
*   `create_mov(mbl_array_t* mba, const varval_info_t& vv)`: Creates a microcode instruction (`minsn_t`) of type `m_mov` that assigns the specified `value` to the `var`. This instruction is marked with `IPROP_ASSERT` to ensure it's removed before ctree generation [src/varval.cpp:108-126]().
*   `vv_insert_assertions(mbl_array_t* mba)`: This function is the entry point for injecting assertions into the microcode. It loads stored `varvals` for the current function and uses an `assertion_inserter_t` visitor to insert `m_mov` instructions at the specified `ea`s within the microcode basic blocks (`mba`) [src/varval.cpp:129-173]().

### Microcode Assertion Insertion Process

```mermaid
graph TD
    A[Decompiler Generates Microcode (mbl_array_t)] --> B{vv_insert_assertions(mba)};
    B --> C{Load varvals_info_t from Netnode for mba->entry_ea};
    C -- No varvals --> D[Continue Decompilation];
    C -- Varvals Exist --> E[Create assertion_inserter_t Visitor];
    E --> F[Iterate Microcode Instructions (for_all_topinsns)];
    F -- For each instruction curins --> G{Does curins->ea Match a varval.ea?};
    G -- Yes --> H[Call create_mov() to create m_mov assertion];
    H --> I[Insert m_mov before curins in block];
    I --> J[Remove varval from list];
    G -- No --> F;
    J -- All varvals processed? --> D;
```

**Diagram: Microcode Assertion Insertion**

The `insert_varval` action allows users to interactively add these assignments, while `clear_varvals` removes them [src/varval.cpp:177-178](). These actions are registered and unregistered via `varval_reg_act()` and `varval_unreg_act()` respectively [src/varval.cpp:186-196]().

Sources:
* [src/varval.cpp:37-43]()
* [src/varval.cpp:44-44]()
* [src/varval.cpp:48-64]()
* [src/varval.cpp:74-97]()
* [src/varval.cpp:99-105]()
* [src/varval.cpp:108-126]()
* [src/varval.cpp:129-173]()
* [src/varval.cpp:177-178]()
* [src/varval.cpp:186-196]()
* [src/hrtng.cpp:177-178]()
* [src/hrtng.cpp:186-196]()
* [src/hrtng.cpp:101-101]()
* [src/hrtng.cpp:102-102]()
* [src/hrtng.cpp:103-103]()
* [src/hrtng.cpp:104-104]()
* [src/hrtng.cpp:106-106]()
* [src/hrtng.cpp:90-90]()
* [src/hrtng.cpp:91-91]()

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [src/helpers.h](src/helpers.h)

</details>



This page provides technical documentation for developers interested in extending, modifying, or understanding the internal workings of the HRTNG plugin. It covers the utility functions, compatibility layer, and development patterns used throughout the codebase.

For information about specific features like Microcode Signatures (MSIG), see [Microcode Signatures (MSIG)](#3.3), or for deobfuscation techniques, see [Deobfuscation Techniques](#4).

## Utility Functions and Helpers

HRTNG provides a rich set of utility functions and helper macros for common operations throughout the plugin. These are primarily defined in [src/helpers.h]() and implemented in [src/helpers.cpp](). They cover areas such as name manipulation, type handling, UI interaction, and decompiler integration.

For details, see [Utility Functions and Helpers](#6.1).

## IDA SDK Compatibility Layer

HRTNG maintains compatibility across multiple IDA SDK versions (from 7.3 to 9.4) through a comprehensive compatibility layer. This allows the plugin to work seamlessly across different IDA Pro versions while maintaining a consistent codebase. The compatibility layer uses conditional compilation (`#if IDA_SDK_VERSION < ...`) to adapt to API changes, type definition changes, and listener macro variations.

```mermaid
flowchart TD
    subgraph "IDA SDK Compatibility Layer"
        SDK_VERSION_CHECK["`#if IDA_SDK_VERSION < X`"] --> API_SHIMS["API Shims (e.g., `get_func_start_ea` vs `get_func_start`)"]
        SDK_VERSION_CHECK --> TYPE_ADAPTATIONS["Type Adaptations (e.g., `struc_t` vs `tinfo_t`, `udm_t` vs `udt_member_t`)"]
        SDK_VERSION_CHECK --> LISTENER_MACROS["Listener Macros (`MY_DECLARE_LISTENER`, `HOOK_CB`)"]
        SDK_VERSION_CHECK --> UI_CONSTANTS["UI Widget Constants (e.g., `BWN_TICSR`)"]
    end
    
    subgraph "HRTNG Core"
        HRTNG_CODE["HRTNG Plugin Code"]
    end
    
    HRTNG_CODE --> SDK_VERSION_CHECK
    API_SHIMS --> IDA_API["IDA Pro API"]
    TYPE_ADAPTATIONS --> IDA_API
    LISTENER_MACROS --> IDA_API
    UI_CONSTANTS --> IDA_API
```
Title: "IDA SDK Compatibility Layer Overview"
Sources: [src/helpers.h:25-142]()

The compatibility layer addresses:
*   **Function API changes**: For example, `get_func_cmt_ea` and `decompile_func_94` provide a unified interface for function-related operations across different SDK versions [src/helpers.h:53-70]().
*   **Type system evolution**: Adapting to changes like `struc_t` vs `tinfo_t` and `udt_member_t` vs `udm_t` [src/helpers.h:104-110](), [src/helpers.h:112-120]().
*   **Listener and action macros**: Providing consistent ways to declare and hook event listeners and actions [src/helpers.h:82-92]().
*   **UI widget constants**: Mapping older UI widget identifiers to newer ones [src/helpers.h:72-80](), [src/helpers.h:109]().

For details, see [IDA SDK Compatibility Layer](#6.2).

## Contributing to HRTNG

Contributions to HRTNG are welcome and encouraged. This section outlines the guidelines for submitting bug reports, feature requests, and code contributions, as well as information on licensing and the release process.

```mermaid
graph TD
    A[Contributor] --> B{Issue/Feature Request?};
    B -- "Yes, Bug" --> C[Submit Bug Report];
    B -- "Yes, Feature" --> D[Submit Feature Request];
    B -- "No, Code" --> E[Develop Code];
    C --> F[Use .github/ISSUE_TEMPLATE/bug_report.md];
    D --> G[Use .github/ISSUE_TEMPLATE/feature_request.md];
    E --> H[Follow Coding Standards];
    E --> I[Adhere to GPL-3.0 License];
    H --> J[Submit Pull Request];
    I --> J;
    J --> K[Code Review];
    K --> L[Merge to Main];
    L --> M[Release Process];
```
Title: "HRTNG Contribution Workflow"
Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md](), [src/helpers.h:1-18]()

Key aspects of contributing include:
*   **Issue Templates**: Use the provided templates for bug reports and feature requests to ensure all necessary information is captured [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md]().
*   **Changelog Conventions**: Adhere to established conventions for updating the changelog to maintain a clear history of changes.
*   **Licensing**: All contributions must be compatible with the GNU General Public License v3.0 (GPL-3.0) [src/helpers.h:1-18]().
*   **Release Process**: Understand the steps involved in the release cycle, including testing and packaging.

For details, see [Contributing to HRTNG](#6.3).

---

# Page: Utility Functions and Helpers

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.cpp](src/helpers.cpp)
- [src/helpers.h](src/helpers.h)
- [src/warn_off.h](src/warn_off.h)

</details>



## Overview

The HRTNG plugin includes a comprehensive set of utility functions that provide common operations used throughout the codebase. These utilities simplify tasks related to type manipulation, string operations, memory patching, expression handling, and UI interactions. They form the foundation that higher-level features build upon to implement more complex functionality.

These utility functions are primarily defined in the `helpers.cpp` file, which evolved from the original Hex-Rays Tools project but has been extensively modified and expanded.

Sources: [src/helpers.cpp:1-458]()

## Function Categories

The utility functions can be categorized based on their primary purpose:

```mermaid
flowchart TD
    UtilityFunctions["HRTNG Utility Functions"]
    TypeConv["Type Conversion & Manipulation"]
    NameProc["Name & String Processing"]
    MemData["Memory & Data Access"]
    ExpHand["Expression Handling"]
    UIHelp["UI & Debugging Helpers"]
    IDASDKCompat["IDA SDK Compatibility Macros"]
    
    UtilityFunctions --> TypeConv
    UtilityFunctions --> NameProc
UtilityFunctions --> MemData
    UtilityFunctions --> ExpHand
    UtilityFunctions --> UIHelp
    UtilityFunctions --> IDASDKCompat
    
    TypeConv --> |"at_atoea()"| AddrConv["Address Conversion"]
    TypeConv --> |"getType4Name()"| TypeInfo["Type Info Retrieval"]
    TypeConv --> |"create_type_from_size()"| SizeType["Size-Based Type Creation"]
    
    NameProc --> |"stripName()"| PrefSuff["Prefix/Suffix Removal"]
    NameProc --> |"namecmp()"| NameComp["Name Comparison"]
    NameProc --> |"good_udm_name()"| UDMName["UDM Name Generation"]
    
    MemData --> |"is_ea()/get_ea()"| AddrCheck["Address Operations"]
    MemData --> |"patch_str()/patch_wstr()"| StringPatch["String Patching"]
    
    ExpHand --> |"printExp()/replaceExp()"| ExpManip["Expression Manipulation"]
    ExpHand --> |"setComment4Exp()"| CommentSet["Comment Setting"]
    
    UIHelp --> |"dump_ctree()"| TreeDump["C-Tree Dumping"]
    UIHelp --> |"jump_custom_viewer()"| ViewerNav["Viewer Navigation"]

    IDASDKCompat --> |"ACT_DECL()"| ActionMacros["Action Declaration"]
    IDASDKCompat --> |"MY_DECLARE_LISTENER()"| ListenerMacros["Listener Declaration"]
    IDASDKCompat --> |"get_func_94()"| FuncAPICompat["Function API Compatibility"]
```

Sources: [src/helpers.cpp:32-457](), [src/helpers.h:34-142]()

## IDA SDK Compatibility Layer

A significant portion of `helpers.h` is dedicated to providing compatibility macros and inline functions to bridge differences between various IDA SDK versions. This allows the HRTNG plugin to compile and run on a wide range of IDA Pro versions (e.g., 7.3-9.4).

### Action Macros

The `ACT_` macros simplify the registration and declaration of IDA actions, abstracting away SDK version differences.

| Macro | Purpose | SDK Version Impact |
|-------|---------|--------------------|
| `ACT_NAME(name)` | Defines the internal action name. | Consistent across SDK versions. |
| `ACT_DESC(label, shortcut, name)` | Declares an `action_desc_t` for an action. | `ACT_DESC_CHECK` handles `ADF_OT_PLUGIN`, `ADF_CHECKABLE`, `ADF_CHECKED` flags for IDA SDK >= 8.0. |
| `ACT_DEF(name)` | Defines the `activate` method for an action handler. | Consistent across SDK versions. |
| `ACT_REG(name)` | Registers an action. | Consistent across SDK versions. |
| `ACT_UNREG(name)` | Unregisters an action. | Consistent across SDK versions. |
| `ACT_DECL(name, update_res)` | Declares an action handler struct and its `update` method. | Consistent across SDK versions. |

Sources: [src/helpers.h:34-51]()

### Listener Macros

Macros like `MY_DECLARE_LISTENER`, `HOOK_CB`, and `UNHOOK_CB` provide a unified way to declare and manage event listeners, adapting to changes in IDA's event handling mechanism.

| Macro | Purpose | SDK Version Impact |
|-------|---------|--------------------|
| `MY_DECLARE_LISTENER(name)` | Declares an event listener. | For IDA SDK < 9.20, it's a static `ssize_t idaapi` function. For IDA SDK >= 9.20, it defines a struct inheriting `event_listener_t` and overrides `on_event`. |
| `HOOK_CB(ht, cb)` | Hooks an event listener to a notification point. | For IDA SDK < 9.20, uses `hook_to_notification_point`. For IDA SDK >= 9.20, uses `hook_event_listener`. |
| `UNHOOK_CB(ht, cb)` | Unhooks an event listener. | For IDA SDK < 9.20, uses `unhook_from_notification_point`. For IDA SDK >= 9.20, uses `unhook_event_listener`. |

Sources: [src/helpers.h:82-92]()

### Function API Compatibility

Several inline functions and macros are provided to normalize access to `func_t` related APIs, especially for IDA SDK versions 9.40 and above where `func_t` is often replaced by direct `ea_t` arguments.

| Function/Macro | Purpose | SDK Version Impact |
|----------------|---------|--------------------|
| `get_func_cmt_ea` | Retrieves function comment. | For IDA SDK < 9.40, it gets `func_t*` first. |
| `get_func_start` | Retrieves function start address. | For IDA SDK < 9.40, it gets `func_t*` first. |
| `decompile_func_94` | Decompiles a function. | For IDA SDK < 9.40, it gets `func_t*` first. For IDA SDK >= 9.40, it directly calls `decompile_function` with `ea_t`. |
| `decomp_ranges_t` | Type alias for decompiler ranges. | Defined as `mba_ranges_t` for IDA SDK < 9.40. |
| `decompile_function` | Macro for decompiler function. | Defined as `decompile_func` for IDA SDK < 9.40. |

Sources: [src/helpers.h:53-70]()

### Other Compatibility Definitions

Various other macros handle changes in widget names, structure member definitions, and general utility functions across different SDK versions.

| Macro/Definition | Purpose | SDK Version Impact |
|------------------|---------|--------------------|
| `BWN_TITREE` | Widget name for type tree. | Aliased to `BWN_TICSR` for IDA SDK < 9.30. |
| `mark_builtin_widgets` | Function for refreshing widgets. | Aliased to `request_refresh` for IDA SDK < 9.30. |
| `isIlp32()` | Checks if the current architecture is ILP32. | Defined as `false` for IDA SDK < 9.10, uses `inf_is_ilp32()` otherwise. |
| `interactive_graph_t` | Type alias for interactive graphs. | Aliased to `mutable_graph_t` for IDA SDK < 8.50. |
| `get_named_type_tid` | Retrieves type ID by name. | Aliased to `get_struc_id` for IDA SDK < 8.50. |
| `udm_t` | Type alias for user-defined member. | Aliased to `udt_member_t` for IDA SDK < 8.40. |
| `DSTR(x)` | Macro for getting string representation of an object. | Defined as `""` for IDA SDK < 8.30, uses `(x)->dstr()` otherwise. |
| `get_ida_notepad_text` | Retrieves text from IDA notepad. | For IDA SDK < 7.60, uses `root_node.supstr`. |

Sources: [src/helpers.h:72-142]()

## Type Conversion and Manipulation

These functions help with converting between different data types and manipulating type information.

### Key Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `at_atoea` | Converts string address (prefixed with "@0x") to `ea_t`. | [src/helpers.cpp:36-43]() |
| `strtobx` | Converts a two-character hexadecimal string to a byte value. | [src/helpers.cpp:45-71]() |
| `getType4Name` | Retrieves type information based on a name, handling pointer prefixes. | [src/helpers.cpp:78-113]() |
| `isNamedTypeExists` | Checks if a named type already exists in the IDB or TIL. | [src/helpers.cpp:115-127]() |
| `create_type_from_size` | Creates an appropriate `tinfo_t` (e.g., `BT_INT8`, `BT_INT16`, or an array of bytes) based on a given size. | [src/helpers.cpp:149-172]() |
| `get_idx_of_lvar` | Gets the index of a local variable within a function's local variable list. | [src/helpers.cpp:73-76]() |

### Type Name Processing

The `getType4Name` function is particularly useful for retrieving type information based on naming conventions. It handles special prefixes like "p_" for pointers:

```mermaid
flowchart TD
    Start["getType4Name(name, funcType)"]
    StripName["stripName(newName, funcType)"]
    CheckPtr["Check for pointer indicators:
              - No suffix: Direct type
              - '_' suffix: Non-pointer
              - 'p_' prefix: Double pointer"]
    GetType["get_named_type(NULL, newName, NTF_TYPE)"]
    HandleStructUnion["If type is struct/union, create_typedef"]
    HandleFunc["Else if funcType or isPtr and type is func, deserialize"]
    AddPointers["If isPtr, make_pointer(t); if isDblPtr, make_pointer(t) again"]
    Return["Return tinfo_t"]
    
    Start --> StripName
    StripName --> CheckPtr
    CheckPtr --> GetType
    GetType --> HandleStructUnion
    HandleStructUnion --> HandleFunc
    HandleFunc --> AddPointers
    AddPointers --> Return
```

Sources: [src/helpers.cpp:78-113]()

## Name and String Processing

These functions assist with manipulating and processing names and strings, which is essential for improving code readability.

### Key Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `stripName` | Removes common prefixes (`__imp_`, `j_`) and numeric suffixes (`_X`, `_XX`) from names. | [src/helpers.cpp:174-199]() |
| `stripNum` | Removes numeric suffixes like "i64", "LL", or "u" from string representations of numbers. | [src/helpers.cpp:201-221]() |
| `namecmp` | Compares two names, ignoring numeric suffixes in the first name. | [src/helpers.cpp:223-240]() |
| `good_udm_name` | Generates a valid and unique name for a user-defined structure member, ensuring it doesn't conflict with existing members or IDA's naming rules. | [src/helpers.cpp:242-259]() |
| `good_smember_name` | (IDA SDK < 8.50) Generates a valid and unique name for a structure member. | [src/helpers.cpp:262-267]() |

### Name Stripping Process

The name stripping functionality removes common prefixes and suffixes that might obscure the essential part of identifiers:

```mermaid
flowchart TD
    Input["Original Name (e.g., '__imp_j_funcName_42')"]
    StripImp["Strip '__imp_' prefix if present (src/helpers.cpp:178-181)"]
    StripJ["Strip 'j_' prefix if present (multiple times) (src/helpers.cpp:182-185)"]
    StripSuffix["Strip numeric suffix after '_' if present (e.g., '_42') (src/helpers.cpp:188-197)"]
    Output["Processed Name (e.g., 'funcName')"]
    
    Input --> StripImp
    StripImp --> StripJ
    StripJ --> StripSuffix
    StripSuffix --> Output
```

Sources: [src/helpers.cpp:174-199](), [src/helpers.cpp:201-221](), [src/helpers.cpp:223-240]()

## Memory and Data Access

These functions provide utilities for manipulating memory and accessing data in the analyzed binary.

### Key Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `is_ea` | Checks if the given flags indicate an address type, considering the current architecture (64-bit vs. 32-bit, ILP32). | [src/helpers.cpp:129-134]() |
| `get_ea` | Retrieves an effective address value from memory at a given `ea_t`, handling 64-bit/32-bit differences and ARM thumb mode. | [src/helpers.cpp:136-146]() |
| `patch_str` | Patches bytes at a given address with a null-terminated string, optionally creating a string literal and adding a comment. | [src/helpers.cpp:298-314]() |
| `patch_wstr` | Patches bytes at a given address with a null-terminated wide string, optionally creating a wide string literal and adding a comment. | [src/helpers.cpp:316-346]() |
| `isWnd` | Determines if the current IDB is a Windows binary based on the processor type. | [src/helpers.cpp:348-359]() |

### Memory Patching Flow

The string patching functions allow for updating binary data with string content:

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant PatchFunc as "patch_str/patch_wstr"
    participant IDA as "IDA Database"
    
    Caller->>PatchFunc: Call with ea, string, length, zero_terminate, create_str_lit, add_cmt
    Note over PatchFunc: Calculate length if not specified
    PatchFunc->>IDA: patch_bytes(ea, string_data, actual_len) (src/helpers.cpp:304, src/helpers.cpp:334)
    alt Zero-terminate requested
        PatchFunc->>IDA: patch_byte(ea + actual_len, 0) (src/helpers.cpp:306, src/helpers.cpp:336)
    end
    alt Create string literal requested
        PatchFunc->>IDA: create_strlit(ea, actual_len, type) (src/helpers.cpp:308, src/helpers.cpp:338)
    end
    alt Add comment requested
        PatchFunc->>IDA: set_cmt(ea, comment_text, false) (src/helpers.cpp:310, src/helpers.cpp:340)
    end
    PatchFunc-->>Caller: Returns true/false
```

Sources: [src/helpers.cpp:129-146](), [src/helpers.cpp:298-346]()

## Expression Handling

These utilities work with the decompiler's expression trees to assist in manipulating and documenting code.

### Key Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `appendComment` | Appends a formatted comment to an existing `qstring`. | [src/helpers.cpp:361-372]() |
| `setComment4Exp` | Sets comments for expressions in both disassembly and decompiled code, handling different comment types (regular, repeatable, block, semicolon). | [src/helpers.cpp:374-416]() |
| `getCallInfo` | Extracts type information and the destination `ea_t` for a call expression (`c_call`). | [src/helpers.cpp:419-436]() |
| `printExp` | Converts a `cexpr_t` to its string representation. | [src/helpers.cpp:449-455]() |
| `printExp2Msg` | Prints the string representation of a `cexpr_t` to the IDA message window. | [src/helpers.cpp:457-463]() |
| `replaceExp` | Replaces one `cexpr_t` with another within a `cfunc_t`. | [src/helpers.cpp:465-476]() |

### Comment Application Process

The expression commenting system provides a way to annotate both disassembly and decompiled code:

```mermaid
flowchart TD
    Start["setComment4Exp(func, cmts, expr, comment, ...)"]
    CheckValid["Check if expr and comment are valid"]
    GetEA["Get effective address for comment from expr"]
    
    subgraph DisassemblyComment ["Disassembly Comment"]
        SetDisasm["set_cmt(ea, comment, false) (src/helpers.cpp:386)"]
    end
    
    subgraph DecompiledComment ["Decompiled Code Comment"]
        CheckDisasmOnly["If cmts.disasm_only, skip decompiler comment"]
        SetupLoc["Determine comment location (block or semicolon) (src/helpers.cpp:392-400)"]
        CheckExisting["Get existing user comment for location (src/helpers.cpp:402)"]
        JoinComments["If existing, append new comment (src/helpers.cpp:404-408)"]
        SetComment["Set user comment for location (src/helpers.cpp:410)"]
    end
    
    Start --> CheckValid
    CheckValid --> GetEA
    GetEA --> SetDisasm
    SetDisasm --> CheckDisasmOnly
    CheckDisasmOnly -- "No" --> SetupLoc
    SetupLoc --> CheckExisting
    CheckExisting --> JoinComments
    JoinComments --> SetComment
```

Sources: [src/helpers.cpp:361-416](), [src/helpers.cpp:419-476]()

## UI and Debugging Helpers

These functions assist with user interface operations and debugging tasks.

### Key Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `dump_ctree` | Dumps the C-like representation of a function's microcode to a specified file. | [src/helpers.cpp:478-494]() |
| `jump_custom_viewer` | Jumps to a specific line in a custom viewer widget. | [src/helpers.cpp:498-505]() |
| `replace_colortag_inplace` | Replaces color tags within a `qstring` in-place. | [src/helpers.cpp:438-447]() |

Sources: [src/helpers.cpp:438-505]()

## Integration with Other Systems

The utility functions serve as building blocks for other subsystems within HRTNG. Here's how they integrate with some of the major components:

```mermaid
flowchart TD
    UtilFuncs["Utility Functions & Helpers (helpers.cpp/h)"]
    
    Deobfuscation["Deobfuscation Systems (deob.cpp, unflat.cpp)"]
    StructAnalysis["Structure Analysis (structures.cpp)"]
    TypeManagement["Type Management (lit.cpp, rename.cpp)"]
    StringDecryption["String Decryption & Analysis (decr.cpp)"]
    
    UtilFuncs -->|"Expression handling (setComment4Exp, printExp)"| Deobfuscation
    UtilFuncs -->|"Type conversion (getType4Name)"| Deobfuscation
    UtilFuncs -->|"Name processing (stripName, good_udm_name)"| StructAnalysis
    UtilFuncs -->|"Type manipulation (create_type_from_size)"| StructAnalysis
    UtilFuncs -->|"Type conversion (getType4Name)"| TypeManagement
    UtilFuncs -->|"Name comparison (namecmp)"| TypeManagement
    UtilFuncs -->|"String patching (patch_str, patch_wstr)"| StringDecryption
    UtilFuncs -->|"Memory access (get_ea)"| StringDecryption
    UtilFuncs -->|"IDA SDK Compatibility (ACT_DECL, MY_DECLARE_LISTENER)"| Deobfuscation
    UtilFuncs -->|"IDA SDK Compatibility (ACT_DECL, MY_DECLARE_LISTENER)"| StructAnalysis
    UtilFuncs -->|"IDA SDK Compatibility (ACT_DECL, MY_DECLARE_LISTENER)"| TypeManagement
    UtilFuncs -->|"IDA SDK Compatibility (ACT_DECL, MY_DECLARE_LISTENER)"| StringDecryption
```

For more detailed information about these related systems, refer to:
- Deobfuscation Techniques: [4. Deobfuscation Techniques]()
- Structure Analysis: [3.2. Structure Analysis and Manipulation]()
- Type Management: [3.5. Literals, Enums and Type Casting]()
- String Decryption: [3.4. String Decryption and Analysis]()

## Usage Best Practices

When using the utility functions in HRTNG:

1.  **Type Handling**: Use `getType4Name` and `create_type_from_size` to work with types consistently across the plugin.
2.  **Name Processing**: Apply name stripping functions (`stripName`, `stripNum`) before comparing or analyzing identifiers to normalize naming conventions.
3.  **Expression Manipulation**: Use the expression handling functions to provide consistent logging and documentation when modifying the decompiler's output.
4.  **Comment Management**: Leverage the comment functions to ensure annotations appear in both disassembly and decompiled views when appropriate.
5.  **Memory Operations**: Use the platform-aware memory access functions like `is_ea` and `get_ea` to ensure compatibility across different architecture targets.
6.  **SDK Compatibility**: Rely on the provided compatibility macros and inline functions in `helpers.h` rather than writing conditional compilation directives directly in feature code, to maintain portability across IDA SDK versions.

---

# Page: IDA SDK Compatibility Layer

# IDA SDK Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/helpers.h](src/helpers.h)
- [src/ida_plugin.cmake](src/ida_plugin.cmake)
- [src/opt.h](src/opt.h)
- [src/structures.cpp](src/structures.cpp)

</details>



## Purpose and Scope

The IDA SDK Compatibility Layer in HRTNG provides a unified abstraction to enable seamless plugin compilation and functionality across multiple IDA SDK versions (7.3 through 9.4). It manages differences such as renamed APIs, changed type definitions (e.g., `struc_t` vs `tinfo_t`), notification/listener registration macros, and API shims related to function entry point handling. This allows HRTNG developers to write code once without scattering version-specific preprocessor conditionals throughout the plugin.

Sources: [src/helpers.h:1-142](), [src/structures.cpp:18-103]()

---

## Architecture Overview

This compatibility layer is implemented primarily via a collection of preprocessor directives, inline shim functions, and macros that conditionally compile different code paths depending on `IDA_SDK_VERSION`. The key goals are:

- Abstract the structural changes between SDK types (`struc_t` vs `tinfo_t`).
- Provide uniform listener/event hook macros across SDK versions.
- Normalize action registration macros for context menus and UI.
- Implement shims for function-related APIs that changed signatures or usage.

```mermaid
flowchart TD
    PluginCode["HRTNG Plugin Code"] -->|Uses| CompatLayer["IDA SDK Compatibility Layer"]
    CompatLayer --> VersionCheck{"IDA_SDK_VERSION Check"}
    VersionCheck -->|< 8.5| OldSDK["Pre-8.5 APIs (struc_t based)"]
    VersionCheck -->|>= 8.5 & < 9.4| MidSDK["8.5–9.3 APIs (tinfo_t transition)"]
    VersionCheck -->|>= 9.4| NewSDK["9.4+ APIs (latest)"]
    OldSDK --> IDASDK["Actual IDA SDK"]
    MidSDK --> IDASDK
    NewSDK --> IDASDK
```

The layer maps differing APIs onto consistent macros and inline functions to hide these version differences from plugin source.

Sources: [src/helpers.h:25-91](), [src/structures.cpp:18-103]()

---

## Key Compatibility Areas

### 1. `struc_t` vs `tinfo_t` Structural Type Handling

One of the biggest SDK API shifts has been the replacement of the legacy `struc_t` data structure with the `tinfo_t` class that better supports type information, including structs, classes, arrays, and pointers.

- For SDK versions prior to 8.5, class structures are represented as `struc_t` pointers and related functions (e.g., `get_struc_by_idx`, `get_struc`).
- Starting with SDK 8.5, rich type information via `tinfo_t` replaced much of the older API. For example, `tinfo_t` is used to query size, find members, and access underlying struct definitions.
- The compatibility layer defines inline functions and conditional code handling these different representations transparently for operations such as getting members by offset, structure size, and member enumeration.

Example: The `struct_get_member()` function shows this dual implementation (different logic for `< 8.5` and `>= 8.5`) handling member offsets on structs using `struc_t` or `tinfo_t` respectively.

```mermaid
graph TD
    StructGetMember["struct_get_member()"] -->|IDA_SDK < 8.5| UseStrucT["Use struc_t API"]
    StructGetMember -->|IDA_SDK >= 8.5| UseTinfoT["Use tinfo_t API"]
    UseStrucT --> GetMemberByOffset["get_member(struc_t*, offset)"]
    UseTinfoT --> FindUDMMember["tinfo_t.find_udm() with STRMEM_AUTO"]
```

This abstraction reduces the need for duplicated logic and conditional compilation scattered throughout the plugin code.

Sources: [src/structures.cpp:106-153]()

---

### 2. Listener/Event Hook Macros

IDA's event system changed significantly in IDA 7.2-9.4. The compatibility layer provides unified macros to declare, hook, and unhook event listeners:

- For SDK versions less than 9.2 (specifically detected at `< 920`), it defines `MY_DECLARE_LISTENER(name)` as a simple function pointer callback signature and hooks/unhooks with `hook_to_notification_point` / `unhook_from_notification_point`.
- For SDK 9.2 and above (≥ 920), listeners are implemented as subclasses of `event_listener_t` overriding the `on_event()` virtual method. Macros wrap this class declaration and method definition for succinctness.
- Macros `HOOK_CB(ht, cb)` and `UNHOOK_CB(ht, cb)` map to the appropriate hooking API based on version.
  
This encapsulation improves code clarity and isolates breaking event API changes.

```mermaid
graph LR
    MY_DECLARE_LISTENER["MY_DECLARE_LISTENER(name)"] -->|SDK < 9.2| FuncPtrCallback["Plain function callback"]
    MY_DECLARE_LISTENER -->|SDK ≥ 9.2| EventListenerClass["Subclass of event_listener_t"]
    ListenerHooking["HOOK_CB / UNHOOK_CB"] -->|SDK < 9.2| NotificationPointAPI["hook_to_notification_point()"]
    ListenerHooking -->|SDK ≥ 9.2| EventListenerAPI["hook_event_listener()"]
```

Sources: [src/helpers.h:83-92]()

---

### 3. Action Registration and Handler Macros

HRTNG's UI integrates with IDA's context menus and actions system. The compatibility layer defines macros to:

- Generate consistent action names with `ACT_NAME(name)`.
- Declare actions with `ACT_DECL(name, update_res)` that define an action handler class inheriting from `action_handler_t` with standard `activate()` and `update()` overrides.
- Define action descriptors (`ACTION_DESC_LITERAL`) with `ACT_DESC` macro simplified for different SDK versions.
- Provide shortcuts for action registration (`ACT_REG()`) and unregistration (`ACT_UNREG()`).

This uniform macro set helps maintain concise and SDK-independent UI action code.

```mermaid
graph LR
    ActionSystem["HRTNG Action System"]
    ActionSystem --> ACT_NAME["ACT_NAME(name)"]
    ActionSystem --> ACT_DECL["ACT_DECL(name, update_res)"]
    ActionSystem --> ACT_DESC["ACT_DESC(label, shortcut, name)"]
    ActionSystem --> ACT_REG["ACT_REG(name)"]
    ActionSystem --> ACT_UNREG["ACT_UNREG(name)"]
```

Sources: [src/helpers.h:30-53]()

---

### 4. Function Address and Comment API Shims

Several function-related APIs changed from SDK 7.x to 9.x, involving how to retrieve function comments, start addresses, and handle function tails. Helper inline functions shim these differences:

- `get_func_cmt_ea()`: fetch function comment by EA
- `get_func_start()`: get function start EA by function EA
- `get_func_ea_by_num()`: get the nth function EA
- `calc_func_size_ea()`: calculate function size by EA
- Other helpers wrap tail removal, tail appending, and reanalysis by EA

Where APIs require a `func_t*`, these functions internally obtain the func pointer and operate; in newer SDKs (≥ 9.4), simpler direct EA versions are used.

```cpp
inline ssize_t get_func_cmt_ea(qstring *buf, ea_t ea, bool repeatable) {
  func_t* f = get_func(ea);
  return f ? get_func_cmt(buf, f, repeatable) : 0;
}
```

Sources: [src/helpers.h:53-70]()

---

## Data and Control Flow Example

This Mermaid sequence diagram illustrates how a caller in HRTNG code queries function information transparently through the compatibility layer:

```mermaid
sequenceDiagram
    participant H as HRTNG_Plugin
    participant C as CompatLayer
    participant I as IDA_SDK

    H->>C: get_func_start(ea)
    alt SDK < 9.4
        C->>I: get_func(ea)
        I-->>C: func_t pointer (or nullptr)
        C->>I: return func->start_ea
    else SDK ≥ 9.4
        C->>I: get_func_start(ea)
        I-->>C: start EA directly
    end
    C-->>H: function start EA
```

Sources: [src/helpers.h:53-70]()

---

## Important Constants and Macros

The compatibility layer also defines various constants and macro aliases to account for SDK version differences in UI widget identifiers and flags:

| Macro                  | Condition / SDK Version    | Purpose / Replacement                          |
|------------------------|---------------------------|-----------------------------------------------|
| `BWN_TITREE`           | SDK < 9.3                 | Maps to `BWN_TICSR`                            |
| `mark_builtin_widgets`  | SDK < 9.3                 | Maps to `request_refresh`                      |
| `CHCOL_INODENAME`       | SDK ≥ 9.3                 | Marked obsolete with alias                    |
| `BWN_TILIST`            | SDK < 8.4                 | Maps to `BWN_STRUCTS` (UI workarounds)       |
| `interactive_graph_t`   | SDK < 8.5                 | Alias for `mutable_graph_t`                    |
| `get_named_type_tid`    | SDK < 8.5                 | Alias for `get_struc_id`                       |

Sources: [src/helpers.h:70-110]()

---

## Architectural Detection Helpers

Macros detect key architecture and platform properties through the compatibility layer:

| Macro/Function | Purpose                          | Details                            |
|----------------|---------------------------------|----------------------------------|
| `is64bit()`    | Is target 64-bit architecture    | Checks `__EA64__` define          |
| `isIlp32()`    | Is ILP32 data model (x86_64 ptr)| Calls `inf_is_ilp32()` if SDK≥9.1|
| `isX86()`      | Is architecture x86-family        | Checks `ph.id == PLFM_386`        |
| `isARM()`      | Is ARM architecture               | Checks `ph.id == PLFM_ARM`        |
| `ea_size`      | Pointer size depending on arch    | 4 or 8 bytes                     |

Example:

```cpp
#if defined(__EA64__)
#define is64bit() true
#else
#define is64bit() false
#endif
```

Sources: [src/helpers.h:94-99]()

---

## Best Practices for Using the Compatibility Layer

- Always prefer the compatibility macros and inline functions instead of raw SDK API calls for structures, functions, and events.
- When adding new features or fixing bugs, update this layer as needed for newly supported SDK versions.
- Use `ACT_*` macros for action declarations and registrations to avoid UI action discrepancies.
- Use inline `get_func_*_ea()` helpers for function address and comment queries.
- Utilize `MY_DECLARE_LISTENER` and `HOOK_CB` to ensure event hooks are properly declared and registered across versions.
- Test your code under multiple supported IDA SDK versions because subtle API behavior can differ beyond simple typing.

---

# Appendices

## Summary Mermaid Diagram: Natural Language to Code Entity Mapping for Compatibility Layer

```mermaid
graph LR
    HRTNG["HRTNG Plugin"] -.uses.-> Compat["IDA SDK Compatibility Layer"]
    Compat -->|Handles| StructAPI["struc_t <-> tinfo_t API"]
    Compat -->|Handles| ListenerAPI["Listener Macros & Hooking"]
    Compat -->|Handles| Actions["Action Registration Macros"]
    Compat -->|Handles| FuncAPI["Function EA API Shims"]

    StructAPI -.abstracts.-> StrucT["struc_t (SDK < 8.5)"]
    StructAPI -.abstracts.-> TinfoT["tinfo_t (SDK ≥ 8.5)"]

    ListenerAPI -.abstracts.-> FuncListener["Function Pointer Callback (< 9.2)"]
    ListenerAPI -.abstracts.-> EventListener["event_listener_t Class (≥ 9.2)"]

    Actions -.macro.-> ACT_NAME
    Actions -.macro.-> ACT_DECL
    Actions -.macro.-> ACT_REG

    FuncAPI -.wraps.-> get_func_cmt_ea
    FuncAPI -.wraps.-> get_func_start
    FuncAPI -.wraps.-> remove_func_tail_ea
```

## Summary Table of Key Compatibility Macros and Functions

| Macro/Function                | Purpose                                               | Notes                               |
|------------------------------|-------------------------------------------------------|-----------------------------------|
| `MY_DECLARE_LISTENER(name)`   | Declare event listener (callback or class)            | Differentiates SDK < 9.2 and ≥ 9.2 |
| `HOOK_CB(ht, cb)`, `UNHOOK_CB`| Hook/unhook event listener                             | Wraps notification point vs event_listener APIs |
| `ACT_NAME(name)`              | Generate consistent action name string (prefix `hrt:`) | For UI action registration         |
| `ACT_DECL(name, update_res)` | Declare action handler class with activate/update     |                                     |
| `get_func_cmt_ea`             | Get function comment by EA                              | Shim for differences in func_t usage |
| `get_func_start`              | Get function start EA                                  | Same                               |
| `struct_get_member`           | Find struct member by offset                           | Unified for `struc_t` and `tinfo_t` |
| `isIlp32()`                  | Check for ILP32 data model                             | Calls `inf_is_ilp32()` if supported|
| `COMPAT_open_pseudocode_NEW`  | Uniform pseudocode window opening                      | Uses correct flag per SDK version  |

---

## Integration with Other HRTNG Systems

This compatibility layer underpins almost all other parts of HRTNG:

- The structure manipulation ([src/structures.cpp](src/structures.cpp)) depends on conditional compilation of `struc_t` vs `tinfo_t`.
- Event listeners for UI and IDB events use the macros defined here.
- Action registration for menus and UI commands uses these macros.
- Function EA helpers are used in code referencing functions.

For detailed usage patterns, see the [Utility Functions and Helpers](#6.1) page.

Sources: [src/helpers.h](), [src/structures.cpp]()

---

# Summary

The HRTNG IDA SDK Compatibility Layer is a crucial abstraction enabling stable support from IDA SDK 7.3 through 9.4. By isolating version-specific API differences — especially for structures, events, actions, and function interfaces — it allows HRTNG to provide a robust, maintainable codebase supporting multiple generations of IDA without sacrificing usability or requiring code duplication.

Sources:  
[src/helpers.h:1-142](), [src/structures.cpp:18-153]()

---

# Page: Contributing to HRTNG

# Contributing to HRTNG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CHANGELOG.md](CHANGELOG.md)
- [NOTICE.txt](NOTICE.txt)
- [bin/plugins/literal.txt](bin/plugins/literal.txt)
- [ida-plugin.json](ida-plugin.json)

</details>



This document provides comprehensive guidelines for contributing to the HRTNG (Hex-Rays Tools Next Generation) project. It covers how to submit bug reports, request features, and contribute code changes. For information about extending the plugin's functionality with custom code, see [Utility Functions and Helpers](#6.1) and [IDA SDK Compatibility Layer](#6.2).

## Contribution Workflow

The HRTNG project follows a standard GitHub-based contribution workflow, allowing both users and developers to help improve the plugin through various means.

```mermaid
flowchart TD
    subgraph "Identify Issue/Feature"
        A["Identify Bug or Feature Need"]
        B["Check Existing Issues"]
    end

    subgraph "Report Issue"
        C["Create Bug Report"]
        D["Create Feature Request"]
    end

    subgraph "Contribute Code"
        E["Fork Repository"]
        F["Create Branch"]
        G["Implement Changes"]
        H["Write Tests"]
        I["Submit Pull Request"]
    end

    subgraph "Maintenance Team"
        J["Review Issue/PR"]
        K["Provide Feedback"]
        L["Merge Changes"]
        M["Release New Version"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    E --> F
    F --> G
    G --> H
    H --> I
    C --> J
    D --> J
    I --> J
    J --> K
    K --> G
    J --> L
    L --> M
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md](), [.github/ISSUE_TEMPLATE/feature_request.md]()

## Bug Reports

If you encounter bugs or unexpected behavior while using HRTNG, please submit a bug report using the template provided in the repository. Detailed bug reports help the development team reproduce and fix issues faster.

### Bug Report Guidelines

When submitting a bug report, include:

1. **Clear description** of the bug and its impact
2. **Steps to reproduce** the issue
3. **Expected behavior** versus actual behavior
4. **System information**:
   - Operating system
   - IDA Pro version [e.g., `9.1 Pro`]
   - HRTNG plugin version [e.g., `1.1.1`]
   - Any third-party plugins that might be relevant
5. **Screenshots** if applicable
6. **Sample files** (when possible and appropriate)

```mermaid
graph TD
    A["Bug Encountered"] --> B["Collect Information"]
    B --> C["Check Existing Issues"]
    C --> D{"Issue Already Reported?"}
    D -- "Yes" --> E["Add Additional Information\nto Existing Issue"]
    D -- "No" --> F["Create New Bug Report\nUsing Template"]
    F --> G["Maintainers Triage Issue"]
    G --> H["Issue Addressed"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md]()

### Bug Report Template

HRTNG uses a structured template for bug reports to ensure all necessary information is provided. The template includes sections for:

| Section | Purpose |
|---------|---------|
| Describe the bug | Clear explanation of what the issue is |
| To Reproduce | Detailed steps to reproduce the behavior |
| Expected behavior | What you expected to happen |
| Screenshots | Visual evidence of the issue |
| Desktop information | OS, IDA version, HRTNG version, 3rd party plugins |
| Additional context | Any other relevant information |

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-33]()

## Feature Requests

HRTNG welcomes suggestions for new features or improvements to existing functionality. Feature requests help shape the plugin's roadmap and ensure it meets users' needs.

### Feature Request Guidelines

When submitting a feature request, include:

1. **Problem statement** - what issue or limitation are you trying to address?
2. **Proposed solution** - how do you envision this feature working?
3. **Alternative approaches** - other ways you've considered solving the problem
4. **Use cases** - specific scenarios where this feature would be valuable
5. **Context** - any additional information that helps explain the request

```mermaid
graph TD
    A["Identify Need for New Feature"] --> B["Check Existing Requests"]
    B --> C{"Feature Already Requested?"}
    C -- "Yes" --> D["Support Existing Request\nwith Additional Use Cases"]
    C -- "No" --> E["Create New Feature Request\nUsing Template"]
    E --> F["Maintainers Review Request"]
    F --> G["Request Prioritized"]
    G --> H["Feature Implemented"]
```

Sources: [.github/ISSUE_TEMPLATE/feature_request.md]()

### Feature Request Template

The feature request template includes sections for:

| Section | Purpose |
|---------|---------|
| Is your feature request related to a problem? | Problem statement |
| Describe the solution you'd like | Proposed implementation |
| Describe alternatives you've considered | Other approaches |
| Additional context | Supplementary information |

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-20]()

## Code Contributions

Contributing code to HRTNG involves a standard GitHub workflow of forking, creating a branch, implementing changes, and submitting a pull request.

### Development Setup

To contribute code to HRTNG, you'll need to set up a development environment:

1. **Required Tools**:
   - IDA Pro with Hex-Rays Decompiler
   - C++ development environment (Visual Studio recommended for Windows)
   - Git version control

2. **Repository Setup**:
   - Fork the HRTNG repository on GitHub
   - Clone your fork to your local machine
   - Set up the upstream remote to keep your fork in sync

```mermaid
flowchart LR
    subgraph "Development Environment"
        A["IDA Pro with\nHex-Rays Decompiler"]
        B["C++ Development\nEnvironment"]
        C["Git"]
    end

    subgraph "Repository Setup"
        D["Fork Repository"]
        E["Clone Fork Locally"]
        F["Configure Remotes"]
    end

    subgraph "Build Process"
        G["Install Dependencies"]
        H["Build Plugin"]
        I["Load in IDA Pro"]
    end

    A & B & C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### Pull Request Process

When submitting code contributions:

1. **Create a branch** specific to the feature or fix you're implementing
2. **Make focused changes** that address a specific issue or feature
3. **Follow coding conventions** used throughout the project
4. **Test thoroughly** to ensure changes work as expected
5. **Create a detailed pull request** describing the changes and their purpose
6. **Respond to feedback** from maintainers during code review

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer

    Contributor->>Repository: Fork Repository
    Contributor->>Contributor: Create Feature Branch
    Contributor->>Contributor: Implement Changes
    Contributor->>Contributor: Test Changes
    Contributor->>Repository: Create Pull Request
    Maintainer->>Repository: Review Pull Request
    Maintainer->>Contributor: Request Changes (if needed)
    Contributor->>Repository: Update Pull Request
    Maintainer->>Repository: Approve and Merge
```

## Best Practices for Contributions

### Code Quality Guidelines

1. **Maintain compatibility** with supported IDA Pro versions
2. **Document new functionality** with clear comments and documentation
3. **Follow existing coding style** for consistency
4. **Write clear commit messages** explaining the purpose of changes
5. **Keep pull requests focused** on a single issue or feature

### Testing Recommendations

1. **Test with multiple IDA versions** to ensure compatibility
2. **Test with different types of binaries** to verify broad applicability
3. **Verify performance** hasn't been negatively impacted
4. **Check for edge cases** specific to reverse engineering tasks

## Communication Channels

When contributing to HRTNG, use these channels for communication:

1. **GitHub Issues** for bug reports and feature requests
2. **Pull Request comments** for code-specific discussions
3. **Repository Discussions** (if enabled) for general questions

## Project Structure for Contributors

Understanding the project's structure is essential for effective contributions. The HRTNG plugin is organized into several key components:

```mermaid
graph TD
    subgraph "HRTNG Plugin Structure"
        A["Plugin Core"]
        B["Deobfuscation Systems"]
        C["Type Management"]
        D["String Analysis"]
        E["UI Components"]
        F["Utility Functions"]
    end

    A --> B & C & D & E & F
    B --> B1["Control Flow Unflattener"]
    B --> B2["De-inlining"]
    B --> B3["API Hash Resolution"]
    C --> C1["Structure Manipulation"]
    C --> C2["Microcode Signatures"]
    C --> C3["Type Recognition"]
    D --> D1["String Detection"]
    D --> D2["Decryption Methods"]
    D --> D3["Results Management"]
    E --> E1["Custom Views"]
    E --> E2["Action Registration"]
    F --> F1["Helpers"]
    F --> F2["IDA SDK Compatibility"]
```

When contributing code, target the appropriate component based on the functionality you're modifying or adding.

## Changelog Conventions

HRTNG follows the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) conventions for its `CHANGELOG.md` file. This ensures a consistent and human-readable record of all changes. Each version entry is categorized under specific headings:

*   **Added**: For new features.
*   **Changed**: For changes in existing functionality.
*   **Removed**: For now removed features.
*   **Fixed**: For any bug fixes.

The `CHANGELOG.md` file is structured with an "Unreleased" section at the top for ongoing development, followed by dated releases.

```mermaid
graph TD
    A["CHANGELOG.md"] --> B["## [Unreleased]"]
    B --> B1["### Added"]
    B --> B2["### Changed"]
    B --> B3["### Removed"]
    B --> B4["### Fixed"]
    A --> C["## 3.9.114 - 2026-09-02"]
    C --> C1["### Added"]
    C --> C2["### Changed"]
    C --> C3["### Fixed"]
    A --> D["## 3.9.108 - 2026-07-16"]
    D --> D1["### Added"]
    D --> D2["### Changed"]
    D --> D3["### Removed"]
    D --> D4["### Fixed"]
```
Sources: [CHANGELOG.md:1-182]()

## Licensing

The HRTNG plugin is licensed under the **GPL-3.0** license. This is explicitly stated in the `ida-plugin.json` manifest file [ida-plugin.json:10]().

All contributions to HRTNG are expected to be compatible with this license.

### Third-Party Dependencies and `NOTICE.txt`

HRTNG includes third-party dependencies, primarily the `cryptopp` library. Information regarding these dependencies and their respective licenses is provided in the `NOTICE.txt` file. This file details the copyright holders and licensing terms for included components, such as `cryptopp-CRYPTOPP 8.9.0` [NOTICE.txt:5-150]().

```mermaid
graph TD
    A["HRTNG Plugin"] --> B["GPL-3.0 License"]
    A --> C["Third-Party Dependencies"]
    C --> D["NOTICE.txt"]
    D --> D1["cryptopp-CRYPTOPP 8.9.0"]
    D1 --> D2["Boost Software License 1.0"]
    D1 --> D3["CRYPTOGAMS License"]
    D --> D4["ordered_set.h"]
    D4 --> D5["Chromium Authors Copyright"]
```
Sources: [ida-plugin.json:10](), [NOTICE.txt:1-152]()

## Release Process

The release process for HRTNG involves updating the version number, documenting changes, and packaging the plugin for distribution.

1.  **Version Increment**: The `version` field in `ida-plugin.json` is updated to reflect the new release number [ida-plugin.json:6]().
2.  **Changelog Update**: The `CHANGELOG.md` file is updated with all changes since the last release, moving entries from the "Unreleased" section to a new version heading.
3.  **Build and Packaging**: The plugin binaries are built for supported IDA versions and platforms.
4.  **Distribution**: The packaged plugin is made available, typically through GitHub releases.

The `idaVersions` field in `ida-plugin.json` indicates compatibility with IDA Pro versions `>=7.3` [ida-plugin.json:7](). This ensures that releases are targeted correctly.

```mermaid
sequenceDiagram
    participant Developer
    participant "ida-plugin.json" as Manifest
    participant "CHANGELOG.md" as Changelog
    participant BuildSystem
    participant GitHubReleases

    Developer->>Manifest: Update "version" (e.g., "3.9.115")
    Developer->>Changelog: Move "Unreleased" entries to new version
    Developer->>Changelog: Add new version header (e.g., "## 3.9.115 - YYYY-MM-DD")
    Developer->>BuildSystem: Trigger build for all supported platforms
    BuildSystem->>GitHubReleases: Upload release assets
    Developer->>GitHubReleases: Publish new release
```
Sources: [ida-plugin.json:6-7](), [CHANGELOG.md]()

## Conclusion

Contributing to HRTNG helps improve reverse engineering capabilities for the entire community. Whether you're reporting bugs, suggesting features, or contributing code, your input is valuable to the project's continued development and success.

By following these guidelines, you'll help maintain the quality and usability of the HRTNG plugin while making the contribution process smoother for everyone involved.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/msig.md](doc/msig.md)
- [doc/opt.md](doc/opt.md)
- [src/helpers.h](src/helpers.h)
- [src/hrtng.cpp](src/hrtng.cpp)
- [src/msig.cpp](src/msig.cpp)
- [src/msig.h](src/msig.h)
- [src/opt.cpp](src/opt.cpp)
- [src/structures.cpp](src/structures.cpp)
- [src/unflat.cpp](src/unflat.cpp)
- [src/unflat.h](src/unflat.h)

</details>


This page provides definitions for terms specific to the HRTNG plugin and IDA Pro's Hex-Rays Decompiler, along with pointers to relevant code sections. It aims to clarify concepts for developers and advanced users.

## Microcode Maturity
Microcode maturity refers to the different stages of transformation that the Hex-Rays decompiler applies to the intermediate representation (microcode) of a function. As the microcode progresses through these stages, it becomes more abstract and closer to high-level C-like code. HRTNG often operates on microcode at various maturity levels to perform deobfuscation and analysis. The `Microcode Explorer` tool [src/hrtng.cpp:60]() allows inspection of microcode at each maturity level.

Sources: [src/hrtng.cpp:60]()

## MBA (MicroBlock Array)
An MBA, or MicroBlock Array, is the Hex-Rays Decompiler's internal representation of a function's control flow graph at the microcode level. It consists of a collection of `mblock_t` objects, each representing a basic block of microcode instructions (`minsn_t`). HRTNG extensively manipulates MBAs to implement deobfuscation techniques and analysis features. For example, the `msig_t` constructor [src/msig.cpp:148]() serializes an `mbl_array_t` to generate a microcode signature. The `unflattening` function [src/unflat.h:2]() also operates on `mbl_array_t`.

Sources: [src/msig.cpp:148](), [src/unflat.h:2]()

## Ctree
Ctree refers to the Hex-Rays Decompiler's high-level intermediate representation, which is a syntax tree resembling C code. It is generated after the microcode has been optimized and transformed. HRTNG provides a `ctreeg.cpp` [src/hrtng.cpp:70]() module for visualizing and manipulating the ctree. Operations like variable renaming [src/rename.h]() and type casting [src/cast.h]() often involve interacting with the ctree.

Sources: [src/hrtng.cpp:70]()

## MSIG (Microcode Signatures)
MSIGs are "Microcode Signatures" used to identify functions based on their microcode representation, rather than their byte-level instruction patterns (like IDA's FLIRT signatures). This makes them more resilient to obfuscation. HRTNG generates and matches MSIGs to automatically rename functions and propagate types.

### MSIG Generation
MSIGs are generated by serializing the microcode of a function into a byte array and then computing an MD5 hash of this array. The `msig_t` class [src/msig.cpp:42]() handles this process.
The serialization process (`SerializeMba`, `SerializeInsn`, `SerializeOp`) [src/msig.cpp:139-147]() selectively includes or ignores certain microcode elements based on a `strictMode` flag. For instance, in relaxed mode, operand sizes and resizing instructions might be skipped.

### MSIG Matching
When an MSIG matches a function's microcode, HRTNG can automatically rename the function. A comment is added to the pseudocode indicating the match [doc/msig.md:37](). If a "relaxed" signature matches, the user is prompted to accept the name manually [doc/msig.md:44]().

### Strict vs. Relaxed Mode
*   **Strict Mode**: Generates a signature that is sensitive to operand sizes, resizing instructions, and call arguments. This provides a more precise match.
*   **Relaxed Mode**: Ignores operand sizes, resizing instructions (`m_low`, `m_xdu`, `m_xds` become `m_mov`), and call arguments. This mode is useful for matching functions that might have slight variations due to compiler optimizations or obfuscation, especially for functions with call statements [doc/msig.md:20](). A relaxed signature is prefixed with 'r ' [src/msig.cpp:155]().

### Workflow
The recommended workflow involves:
1.  Creating MSIGs from well-reversed IDBs.
2.  Exporting type information.
3.  Loading these into new IDBs.
4.  Running recursive decompilation to apply the signatures.
This process is detailed in the documentation [doc/msig.md:25-35]().

The `msig_t` structure [src/msig.cpp:42]() stores the MD5 hash, the function name, and flags indicating if it's too short, strict, or requires relaxed matching.

#### Diagram: MSIG Generation and Matching
```mermaid
graph TD
    A["Function (ea_t)"] --> B{{"get_func(ea_t)"}};
    B --> C["func_t"];
    C --> D{{"decompile_func(func_t)"}};
    D --> E["mbl_array_t (MBA)"];
    E --> F{{"msig_t::SerializeMba(MBA)"}};
    F --> G["bytevec_t (serialized microcode)"];
    G --> H{{"MD5Init()"}};
    H --> I{{"MD5Update()"}};
    I --> J{{"MD5Final()"}};
    J --> K["MSIG Hash (uint8[16])"];
    K --> L["msig_t object"];
    L --> M["msigs_t (set of MSIGs)"];

    M -- "Matching" --> N{"Function Decompiled"};
    N --> O["mbl_array_t (MBA)"];
    O --> P{{"msig_t::SerializeMba(MBA)"}};
    P --> Q["MSIG Hash"];
    Q --> R{{"msigs_t::find(hash)"}};
    R -- "Match Found" --> S["Rename Function"];
    R -- "No Match" --> T["No Action"];

    subgraph MSIG_Generation
        A -- "Input" --> M;
    end

    subgraph MSIG_Application
        N -- "Input" --> S;
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style T fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/msig.cpp:42-209](), [doc/msig.md:1-59]()

## VTBL (Virtual Table)
A VTBL, or Virtual Table, is a mechanism used in C++ for dynamic dispatch of virtual functions. HRTNG includes features for generating and analyzing VTBLs. The `add_VT` action [src/hrtng.cpp:128]() and `add_VT_struct` action [src/hrtng.cpp:129]() are related to VTBL creation and manipulation. The `create_VT_callback` [src/structures.cpp:31]() is also part of this functionality.

Sources: [src/hrtng.cpp:128-129](), [src/structures.cpp:31]()

## Unflattening
Control Flow Unflattening is a deobfuscation technique that aims to reverse the effects of control flow flattening obfuscation. This obfuscation transforms a function's control flow into a single large loop with a dispatcher, making it difficult to analyze. HRTNG's unflattening algorithm [src/unflat.cpp:1-17]() identifies and reconstructs the original control flow graph.

The `unflattening` function [src/unflat.h:2]() is the core of this feature. It uses various heuristics and pattern matching to detect and undo flattening. The process involves analyzing conditional jumps (`m_jg`, `m_jz`, `m_jle`, `m_jnz`) [src/unflat.cpp:118-121]() and the values they compare against (`JZInfo` struct [src/unflat.cpp:123-176]()).

Sources: [src/unflat.cpp:1-17](), [src/unflat.h:2](), [src/unflat.cpp:118-121](), [src/unflat.cpp:123-176]()

## De-inlining
De-inlining is a technique to identify and collapse inlined code blocks back into calls to their original functions. This improves code readability and reduces the complexity of the decompiled output. HRTNG's de-inlining feature [src/deinline.h]() helps in recognizing common library functions or repeated code patterns that have been inlined by the compiler. The `inlines` action [src/hrtng.cpp:139]() and `rename_inline` action [src/hrtng.cpp:140]() are related to this functionality.

Sources: [src/deinline.h](), [src/hrtng.cpp:139-140]()

## Appcall
Appcall is an IDA Pro feature that allows calling functions within the analyzed program directly from IDA's scripting environment or plugins. HRTNG leverages appcall for various tasks, such as mass decryption of strings [src/decr.h]() or executing specific code snippets in the target binary. The `do_appcall` action [src/hrtng.cpp:137]() is used to initiate an appcall. The `appcall.h` [src/hrtng.cpp:51]() and `appcall_view.h` [src/hrtng.cpp:52]() files are central to this functionality.

Sources: [src/decr.h](), [src/hrtng.cpp:137](), [src/hrtng.cpp:51-52]()

## Literal DB (Literal Database)
The Literal Database, managed by `lit.cpp` [src/hrtng.cpp:49](), is used for recognizing and applying symbolic names to numeric constants (literals) in the decompiled code. This is particularly useful for identifying known constants, error codes, or magic values, and replacing them with meaningful enum members or named constants. This improves the readability of the pseudocode.

Sources: [src/hrtng.cpp:49]()

## Gray/Black/White/Fail Lists (for Unflattening)
These lists are used by the unflattening algorithm [src/unflat.cpp:67-115]() to manage the state of functions during deobfuscation:

*   **BlackList (`g_BlackList`)**: Contains functions that are explicitly marked as *not* obfuscated. The unflattening algorithm will skip these functions. `ufAddBL` [src/unflat.cpp:78]() adds functions to this list.
*   **WhiteList (`g_WhiteList`)**: Contains functions that have been successfully unflattened and processed. `ufAddWL` [src/unflat.cpp:87]() adds functions to this list.
*   **GrayList (`g_GrayList`)**: Contains functions that are suspected to be obfuscated but the user has requested to see the original (obfuscated) code, or unflattening failed for some reason. `ufAddGL` [src/unflat.cpp:96]() adds functions, and `ufDelGL` [src/unflat.cpp:101]() removes them.
*   **FailList (`g_FailList`)**: Contains functions for which the deobfuscation process (specifically unflattening) has failed. `ufAddFL` [src/unflat.cpp:110]() adds functions, and `ufDelFL` [src/unflat.cpp:115]() removes them.

These lists help the unflattening algorithm avoid re-processing functions and allow users to manage the deobfuscation state.

#### Diagram: Unflattening State Management
```mermaid
graph TD
    A[("Function (ea_t)")] --> B{{"Is in BlackList?"}};
    B -- "Yes" --> C["Skip Unflattening"];
    B -- "No" --> D{{"Attempt Unflattening"}};
    D -- "Success" --> E{{"Add to WhiteList (ufAddWL)"}};
    D -- "Failure" --> F{{"Add to FailList (ufAddFL)"}};
    D -- "User Request to View Original" --> G{{"Add to GrayList (ufAddGL)"}};

    subgraph Lists
        BL["g_BlackList"]
        WL["g_WhiteList"]
        GL["g_GrayList"]
        FL["g_FailList"]
    end

    E --> WL;
    F --> FL;
    G --> GL;
    B --> BL;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style BL fill:#fff,stroke:#333,stroke-width:2px
    style WL fill:#fff,stroke:#333,stroke-width:2px
    style GL fill:#fff,stroke:#333,stroke-width:2px
    style FL fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/unflat.cpp:67-115]()

## Microcode Optimization
Microcode optimization refers to a set of transformations applied to the microcode to simplify it, remove obfuscations, and improve the quality of the decompiled output. HRTNG includes several microcode optimizers [doc/opt.md:1-47](), such as:

*   **"Magic" Call Replacement**: Replaces calls to specific "magic" functions (e.g., `LDX_0xNN`, `ADD_0xNN`) with direct microcode operations (e.g., memory access, arithmetic operations). This is handled by `opt.cpp` [src/opt.cpp:1-11]().
*   **Opaque Predicate Removal**: Identifies and eliminates opaque predicates, which are conditional expressions that always evaluate to true or false but are designed to confuse analysis tools. Examples include `(x * (x-1)) & 1` always evaluating to `0` [doc/opt.md:39](). The `ExtractNumAndNonNum` [src/opt.cpp:25]() and `TunnelThroughAnd1` [src/opt.cpp:89]() functions are used in this process.

Sources: [doc/opt.md:1-47](), [src/opt.cpp:1-11](), [src/opt.cpp:25](), [src/opt.cpp:89]()