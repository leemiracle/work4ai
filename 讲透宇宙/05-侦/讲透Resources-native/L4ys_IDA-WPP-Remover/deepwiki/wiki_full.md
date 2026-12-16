# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [preview.gif](preview.gif)
- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope

`IDA-WPP-Remover` is an IDA Pro plugin designed to remove Windows Performance Profiling (`WPP`) tracing calls from Hex-Rays decompiler output [README.md:1-6](). By eliminating these repetitive instrumentation calls, the plugin significantly improves the readability of pseudocode during binary analysis [README.md:1-6](). The plugin activates automatically upon detecting a Windows PE file and integrates a context-menu toggle directly into the Hex-Rays pseudocode view [README.md:10-11, 30-33].

For detailed instructions on setting up the plugin across platforms, see [Installation and Setup](#1.1). For details on utilizing the context menu action and viewing decompilation differences, see [Usage and UI](#1.2).

Sources: [README.md:1-6](), [wpp_remover.py:103-105]()

---

## The Problem: WPP Tracing Clutter

Windows binaries that utilize software tracing frequently invoke specialized logging functions (typically prefixed with `WPP_SF_`). These functions pass format strings, activity guids, and various arguments to tracing providers. When decompiled via Hex-Rays, every logging statement expands into bulky, repetitive function calls that obscure the actual control flow and business logic of the target function. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WindowsTracingCalls"] --> B["DecompilerClutter"]
    end
    subgraph "CodeEntitySpace"
        C["f_PE"] --> D["wpp_remover_optimizer_t"]
        D --> E["WPP_SF_*"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Bridging binary tracing concepts to `wpp_remover_optimizer_t` and `WPP_SF_*` targets.*

Sources: [README.md:37-39](), [wpp_remover.py:18-22]()

---

## The Solution: Microcode Optimization Pass

The plugin solves this clutter problem by implementing a custom Hex-Rays microcode optimization pass via `wpp_remover_optimizer_t` [README.md:37-39](), [wpp_remover.py:7-11](). During the microcode generation phase, the optimizer inspects instruction blocks (`optblock_t`) for call instructions (`m_call`) referencing global variables (`mop_v`) whose resolved names begin with `"WPP_SF_"` [wpp_remover.py:18-20](). 

When a match is found, the instruction is replaced with a NOP (`make_nop`), effectively scrubbing the telemetry boilerplate before the high-level C pseudocode is generated [README.md:37-39](), [wpp_remover.py:21]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        F["MicrocodePass"] --> G["InstructionReplacement"]
    end
    subgraph "CodeEntitySpace"
        H["optblock_t"] --> I["m_call"]
        I --> J["mop_v"]
        J --> K["make_nop"]
    end
    
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Microcode optimization pipeline mapping `optblock_t` traversal to `make_nop` substitution.*

Sources: [README.md:37-39](), [wpp_remover.py:7-25]()

---

## Child Pages

- [Installation and Setup](#1.1) — Covers installation procedures using `hcli` or manual file placement into IDA Pro plugin directories, alongside platform compatibility requirements [README.md:12-29]().
- [Usage and UI](#1.2) — Covers the 'Toggle WPP Remover' context menu integration within the pseudocode view widget and expected visual outcomes [README.md:30-35](), [wpp_remover.py:27-35]().

Sources: [README.md:12-35](), [wpp_remover.py:27-35]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



### Purpose and Scope

This page covers the technical requirements, platform compatibility, and installation procedures for deploying the `IDA-WPP-Remover` plugin. The plugin integrates directly into IDA Pro's plugin architecture to intercept and clean up Windows Performance Profiling (`WPP_SF_*`) function calls during Hex-Rays pseudocode generation [README.md:5-9](). 

---

## Platform Support and Requirements

The plugin relies on IDA Pro's Hex-Rays decompiler and targets multi-platform host environments analyzing Windows PE binaries [README.md:5-10](). 

### Target Environments and Host Platforms
According to the plugin's metadata descriptor [ida-plugin.json:1-33](), the following host architectures are officially supported for running IDA Pro with this plugin:

| Platform Identifier | Operating System | Architecture | Target Binary Format |
| :--- | :--- | :--- | :--- |
| `windows-x86_64` [ida-plugin.json:19-19]() | Windows | x86_64 | Windows PE [README.md:10-10]() |
| `linux-x86_64` [ida-plugin.json:20-20]() | Linux | x86_64 | Windows PE [README.md:10-10]() |
| `macos-x86_64` [ida-plugin.json:21-21]() | macOS | x86_64 | Windows PE [README.md:10-10]() |
| `macos-aarch64` [ida-plugin.json:22-22]() | macOS | Apple Silicon (AArch64) | Windows PE [README.md:10-10]() |

Sources: `README.md:5-10](), `ida-plugin.json:1-33]()

---

### System Integration Map

The following diagram bridges the natural language understanding of deployment requirements to the specific manifest metadata and runtime file entities (`ida-plugin.json` and `wpp_remover.py`) parsed by IDA Pro during initialization.

```mermaid
graph TD
    UserEnvironment["User IDA Pro Environment"] --> | "Requires" | HexRays["Hex-Rays Decompiler"]
    UserEnvironment --> | "Analyzes" | PEFiles["Windows PE Binaries"]
    
    Manifest["ida-plugin.json"] --> | "Defines entryPoint" | EntryScript["wpp_remover.py"]
    Manifest --> | "Defines platforms" | SupportedPlatforms["windows-x86_64 linux-x86_64 macos-x86_64 macos-aarch64"]
    
    UserEnvironment --> | "Loads Plugin" | EntryScript
```
Sources: `README.md:5-10](), `ida-plugin.json:1-33]()

---

## Installation Methods

Two primary methods are available for installing `IDA-WPP-Remover`: automated installation via `hcli` or manual file placement.

### Method 1: Using hcli (Recommended)

The recommended approach for package management in IDA Pro environments is utilizing `hcli` [README.md:14-14](). Execute the following command in your terminal:

```bash
hcli plugin install wpp-remover
```[README.md:16-18]()

Sources: `README.md:14-18]()

---

### Method 2: Manual Installation

For manual deployments, place the main entry script directly into your IDA Pro user plugins directory [README.md:20-23]().

1. Clone or download the repository containing `wpp_remover.py` [README.md:22-22]().
2. Copy `wpp_remover.py` to the appropriate plugins path based on your operating system [README.md:23-27]()::
   - **Windows:** `%APPDATA%\Hex-Rays\IDA Pro\plugins\` [README.md:24-25]()
   - **macOS / Linux:** `~/.idapro/plugins/` [README.md:26-27]()
3. Restart IDA Pro to initialize the plugin [README.md:28-28]().

Sources: `README.md:20-28]()

---

### Installation Workflow Architecture

The following diagram maps out the manual and CLI installation pathways to the physical file deployment structure utilized by IDA Pro.

```mermaid
graph TD
    Start["Installation Start"] --> Choice{{"Choose Method"}}
    
    Choice --> | "CLI" | HcliCmd["hcli plugin install wpp-remover"]
    Choice --> | "Manual" | ManualStep["Copy wpp_remover.py"]
    
    HcliCmd --> TargetDir["IDA Pro Plugins Directory"]
    ManualStep --> WinPath["%APPDATA%\Hex-Rays\IDA Pro\plugins\"]
    ManualStep --> UnixPath["~/.idapro/plugins/"]
    
    WinPath --> Restart["Restart IDA Pro"]
    UnixPath --> Restart
    TargetDir --> Restart
    
    Restart --> Active["Plugin Active on Windows PE Load"]
```
Sources: `README.md:12-29](), `ida-plugin.json:1-7]()

---

# Page: Usage and UI

# Usage and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [preview.gif](preview.gif)

</details>



## Purpose and Scope

This page documents the user interface and interaction model for `IDA-WPP-Remover`. It covers how users toggle the WPP remover plugin via the Hex-Rays pseudocode context menu, how the plugin automatically governs activation based on file headers, and the expected before-and-after decompilation output.

Sources: `README.md:1-40`

---

## User Interaction and UI Integration

The plugin exposes its control mechanism directly inside the Hex-Rays decompiler pseudocode view. By right-clicking anywhere within an open pseudocode window, users can access the context menu entry to enable or disable the WPP filtering logic dynamically [README.md:30-34].

### Context Menu Action

- **Action Name:** `"Toggle WPP Remover"` [README.md:33]
- **Target View:** Hex-Rays Pseudocode View (`BWN_PSEUDOCODE`)
- **Behavior:** Clicking the menu item flips the active status of the microcode optimization pass for the current session, triggering an immediate refresh of the decompiled pseudocode [README.md:30-34].

```mermaid
graph TD
    User([User]) -->|Right-clicks pseudocode view| Context[Hex-Rays Context Menu]
    Context -->|Selects "Toggle WPP Remover"| ActionHandler[wpp_remover:toggle action]
    ActionHandler -->|Flips state| OptimizerState[Optimizer Active/Inactive]
    OptimizerState -->|Refreshes| Decompiler[Hex-Rays Decompiler Refresh]
```
Sources: `README.md:30-34`

---

## Automatic File Validation

The plugin is designed to operate exclusively on Windows PE (Portable Executable) files because Windows Performance Profiling (WPP) tracing is specific to Windows binaries [README.md:9-11]. 

- Upon loading a database, the plugin checks file characteristics.
- If the target is a valid Windows PE file (`f_PE`), the microcode optimization pass is registered.
- If the file is non-Windows (e.g., ELF, Mach-O), the plugin remains dormant to avoid unnecessary overhead.

Sources: `README.md:9-11`

---

## Before and After Output

WPP tracing macros (such as `WPP_SF_D`, `WPP_SF_L`, and other `WPP_SF_*` functions) typically inject substantial clutter into the decompiled code, passing format strings, tracking handles, and argument lists into tracing provider functions. 

When the plugin is active, these calls are intercepted at the microcode level and converted to NOPs before pseudocode generation, transforming cluttered functions into clean logic paths [README.md:37-40].

```mermaid
graph LR
    subgraph "Before (Standard Hex-Rays Output)"
        A1["WPP_SF_D(WPP_GLOBAL_Control, 10, 0x12345678, arg1);"] --> A2["Actual Business Logic()"]
    end
    subgraph "After (With WPP Remover)"
        B1["/* WPP Call Removed */"] --> B2["Actual Business Logic()"]
    end
```

The visual impact of this transformation is illustrated below [README.md:35]:

```
+---------------------------------------------------------------+
|                      preview.gif Preview                      |
|                                                               |
|  [Before Activation]           [After Activation]             |
|  int sub_14001234()            int sub_14001234()             |
|  {                             {                              |
|    WPP_SF_D(...);                ActualBusinessLogic();       |
|    WPP_SF_D(...);              }                              |
|    ActualBusinessLogic();                                     |
|  }                                                            |
+---------------------------------------------------------------+
```

Sources: `README.md:35-40`, `preview.gif:1-3`

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wpp_remover.py](wpp_remover.py)

</details>



The architecture of `IDA-WPP-Remover` is organized around three modular components defined in `wpp_remover.py`: the plugin lifecycle manager (`wpp_remover_plugin_t`), the Hex-Rays microcode optimizer (`wpp_remover_optimizer_t`), and the user interface integration layer (`HexraysPopupHook` and associated action handlers). Together, these components hook into IDA Pro's plugin system and the Hex-Rays decompiler pipeline to identify and strip Windows Software Trace Preprocessor (`WPP_SF_*`) logging calls from decompiled pseudocode.

```mermaid
graph TD
    A["PLUGIN_ENTRY"] --> B["wpp_remover_plugin_t"]
    B --> C["wpp_remover_optimizer_t"]
    B --> D["HexraysPopupHook"]
    D --> E["ToggleActionHandler"]

    subgraph "Core Components"
        B
        C
        D
        E
    end
```
Sources: [wpp_remover.py:7-134]()

---

## 2.1. Plugin Lifecycle (`wpp_remover_plugin_t`)

The plugin lifecycle is managed by `wpp_remover_plugin_t`, which inherits from `ida_idaapi.plugin_t` [wpp_remover.py:38-39](). It acts as the entry point coordinator for the module, handling environment validation (ensuring target binaries are Windows PE files), initializing the Hex-Rays decompiler API, managing the installation state of the microcode optimizer, and registering UI hooks and context menu actions.

For complete technical details on initialization checks, platform validation, and teardown procedures, see [Plugin Lifecycle (wpp_remover_plugin_t)](#2.1).

Sources: [wpp_remover.py:38-134]()

---

## 2.2. Microcode Optimizer (`wpp_remover_optimizer_t`)

The microcode optimizer is implemented via `wpp_remover_optimizer_t`, which extends `ida_hexrays.optblock_t` [wpp_remover.py:7-11](). It hooks into the Hex-Rays optimization pipeline at the basic block level (`optblock_t.func`). During code traversal, it inspects block instructions for `m_call` opcodes with operand types matching `mop_v` that resolve to symbol names starting with `WPP_SF_` [wpp_remover.py:17-20](). When matched, these instructions are neutralized using `blk.make_nop(ins)` [wpp_remover.py:21]().

For detailed mechanics on block traversal, instruction opcode matching, and microcode return semantics, see [Microcode Optimizer (wpp_remover_optimizer_t)](#2.2).

Sources: [wpp_remover.py:7-25]()

---

## 2.3. UI Integration and Toggle Action

User interaction is handled through UI extension hooks and registered actions. `HexraysPopupHook` inherits from `ida_kernwin.UI_Hooks` [wpp_remover.py:27-29]() to intercept context menu population events specifically within the pseudocode view (`BWN_PSEUDOCODE`) [wpp_remover.py:32-33](). It dynamically attaches the `"wpp_remover:toggle"` action [wpp_remover.py:34](), which is backed by `ToggleActionHandler` [wpp_remover.py:67-89]() to enable or disable the optimizer at runtime and force an immediate refresh of the decompiler view [wpp_remover.py:72-83]().

For details on hook installation, action registration structures, and view refreshing, see [UI Integration and Toggle Action](#2.3).

Sources: [wpp_remover.py:27-90]()

---

# Page: Plugin Lifecycle (wpp_remover_plugin_t)

# Plugin Lifecycle (wpp_remover_plugin_t)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope
This page details the implementation of the IDA Pro plugin lifecycle governed by `wpp_remover_plugin_t` and `PLUGIN_ENTRY` within `wpp_remover.py`. It covers plugin entry point invocation, conditional PE file validation, Hex-Rays SDK initialization, UI and context menu registration, optimizer state switching (`enable_optimizer` / `disable_optimizer`), and graceful teardown (`term`).

---

## 1. Plugin Entry and Instantiation (`PLUGIN_ENTRY`)

IDA Pro discovers and loads plugins by locating the `PLUGIN_ENTRY` export symbol. In `wpp_remover.py`, `PLUGIN_ENTRY()` acts as the factory function that instantiates the main plugin management class, `wpp_remover_plugin_t`.

```python
def PLUGIN_ENTRY():
    return wpp_remover_plugin_t()
```
* `PLUGIN_ENTRY()` is called by IDA upon loading the plugin script [wpp_remover.py:133-134]().
* It returns a fresh instance of `wpp_remover_plugin_t` which inherits from `ida_idaapi.plugin_t` [wpp_remover.py:38-45]().

The following diagram illustrates the initialization bridge between IDA Pro's loader and the plugin's code entities:

```mermaid
graph TD
    A["IDA Pro Loader"] --> B["PLUGIN_ENTRY()"]
    B --> C["wpp_remover_plugin_t.__init__()"]
    C --> D["wpp_remover_plugin_t.init()"]

    sub: "Code Entity Space"
    click B "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L133" "PLUGIN_ENTRY"
    click C "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L38" "wpp_remover_plugin_t"
    click D "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L107" "init"
```
Sources: `[wpp_remover.py:38-49]`, `[wpp_remover.py:133-135]`

---

## 2. Initialization Phase (`init` and Validation)

The initialization phase executes inside the `init()` method of `wpp_remover_plugin_t` [wpp_remover.py:107-120](). This method enforces strict environment checks before allowing the plugin to remain resident in memory.

### File Type Validation
Before initializing Hex-Rays components, the plugin verifies whether the active database corresponds to a Windows Portable Executable (PE) file via `is_windows_file()` [wpp_remover.py:103-105]():
* `ida_ida.inf_get_filetype()` is queried against `ida_ida.f_PE` [wpp_remover.py:105-105]().
* If the file is not a Windows PE, `init()` immediately returns `ida_idaapi.PLUGIN_SKIP`, causing IDA to unload the plugin [wpp_remover.py:109-110]().

### Hex-Rays SDK Initialization
If the file validation succeeds, the plugin attempts to initialize the Hex-Rays decompiler using `ida_hexrays.init_hexrays_plugin()` [wpp_remover.py:112-112](). Upon success:
1. An instance of the microcode optimizer pass `wpp_remover_optimizer_t` is created [wpp_remover.py:113-113]().
2. Context menu items and UI hooks are registered [wpp_remover.py:114-114]().
3. The optimizer is automatically enabled (`enable_optimizer()`) [wpp_remover.py:117-117]().
4. The method returns `ida_idaapi.PLUGIN_KEEP` to keep the plugin active [wpp_remover.py:119-119]().

```mermaid
graph TD
    A["init()"] --> B["is_windows_file()"]
    B -->|"ida_ida.inf_get_filetype == f_PE"| C["ida_hexrays.init_hexrays_plugin()"]
    B -->|"Non-PE"| D["ida_idaapi.PLUGIN_SKIP"]
    C -->|"True"| E["wpp_remover_optimizer_t()"]
    C -->|"False"| D
    E --> F["register_context_menu()"]
    F --> G["enable_optimizer()"]
    G --> H["ida_idaapi.PLUGIN_KEEP"]

    click A "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L107" "init"
    click B "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L103" "is_windows_file"
    click C "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L112" "init_hexrays_plugin"
    click E "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L113" "wpp_remover_optimizer_t"
    click F "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L50" "register_context_menu"
    click G "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L91" "enable_optimizer"
```
Sources: `[wpp_remover.py:103-120]`

---

## 3. Runtime State Management (`enable_optimizer` / `disable_optimizer`)

The plugin maintains its operational state via `self.is_enabled` and toggles the microcode optimization pass dynamically [wpp_remover.py:47-47]().

| Method Name | Code Reference | Description |
| :--- | :--- | :--- |
| `enable_optimizer(self)` | `[wpp_remover.py:91-96]()` | Installs `wpp_remover_optimizer_t` into the Hex-Rays optimization pipeline if not already enabled. |
| `disable_optimizer(self)` | `[wpp_remover.py:97-101]()` | Removes `wpp_remover_optimizer_t` from the pipeline and marks `self.is_enabled = False`. |

When `enable_optimizer()` runs, it calls `.install()` on the optimizer instance [wpp_remover.py:93-93](). Conversely, `disable_optimizer()` invokes `.remove()` [wpp_remover.py:99-99]().

Sources: `[wpp_remover.py:91-102]`

---

## 4. Termination Phase (`term`)

When IDA unloads the plugin or closes the database, the `term(self)` method is invoked to clean up resources and undo all registered hooks and actions [wpp_remover.py:122-129]().

```mermaid
graph TD
    A["term()"] --> B["ui_hook.unhook()"]
    B --> C["ida_kernwin.unregister_action(wpp_remover:toggle)"]
    C --> D["optimizer.remove()"]
    D --> E["Unload Complete"]

    click A "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L122" "term"
    click B "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L124" "ui_hook.unhook"
    click C "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L126" "unregister_action"
    click D "https://github.com/L4ys/IDA-WPP-Remover/blob/master/wpp_remover.py#L127" "optimizer.remove"
```

### Cleanup Operations in `term()`
1. **UI Hook Unhooking**: Checks if `self.ui_hook` exists and calls `.unhook()` to detach from IDA window events [wpp_remover.py:124-125]().
2. **Action Unregistration**: Unregisters the context menu action `"wpp_remover:toggle"` from `ida_kernwin` [wpp_remover.py:126-126]().
3. **Optimizer Removal**: If `self.optimizer` is active and `self.is_enabled` is true, it removes the microcode optimization pass via `.remove()` [wpp_remover.py:127-128]().
4. The `run(self, arg)` method is provided as a stub to satisfy the `ida_idaapi.plugin_t` interface requirements [wpp_remover.py:130-131]().

Sources: `[wpp_remover.py:122-132]`

---

# Page: Microcode Optimizer (wpp_remover_optimizer_t)

# Microcode Optimizer (wpp_remover_optimizer_t)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope

The `wpp_remover_optimizer_t` class serves as the core microcode transformation engine of the plugin. Subclassing `ida_hexrays.optblock_t` [wpp_remover.py:7](), it interfaces directly with the Hex-Rays Decompiler optimization pipeline at the basic block level. Its primary responsibility is identifying and neutralizing Windows Software Trace Preprocessor (WPP) tracing functions—specifically those prefixed with `WPP_SF_`—by transforming matching microcode instructions into no-ops (`m_nop`).

---

## Class Structure and Lifecycle

The optimizer is instantiated when the plugin initializes [wpp_remover.py:113]() and is registered or unregistered from the Hex-Rays optimizer list via its `.install()` and `.remove()` methods invoked through `wpp_remover_plugin_t` [wpp_remover.py:93-99]().

```mermaid
graph TD
    A["wpp_remover_plugin_t"] -->|"instantiates"| B["wpp_remover_optimizer_t"]
    B -->|"inherits"| C["ida_hexrays.optblock_t"]
    B -->|"implements"| D["func(blk)"]
    D -->|"calls"| E["handle_wpp_call(blk)"]
    E -->|"modifies"| F["blk.make_nop(ins)"]

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    end
```

Sources: [wpp_remover.py:7-25](), [wpp_remover.py:91-102](), [wpp_remover.py:112-113]()

---

## Basic Block Traversal and Execution (`func`)

When the Hex-Rays optimizer runs an `optblock_t` pass, it invokes the `func(blk)` method for every microcode basic block (`mblock_t`) encountered in the function being decompiled.

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `func` | `blk` (`mblock_t`) | `int` | Entry point for the block optimizer pass. Returns `1` if modifications occurred, `0` otherwise [wpp_remover.py:8-11](). |
| `handle_wpp_call` | `blk` (`mblock_t`) | `bool` | Traverses instructions within the block to detect and neutralize WPP calls [wpp_remover.py:13-25](). |

The execution flow of `func` delegates instruction inspection to `handle_wpp_call`:

```python
class wpp_remover_optimizer_t(ida_hexrays.optblock_t):
    def func(self, blk):
        if self.handle_wpp_call(blk):
            return 1
        return 0
```
*(Cited from [wpp_remover.py:7-11]())*

Sources: [wpp_remover.py:7-11]()

---

## Instruction Inspection and WPP Detection (`handle_wpp_call`)

The `handle_wpp_call` method iterates through the instruction linked list of the given basic block (`blk`), starting from `blk.head` and traversing via `ins.next` [wpp_remover.py:16-23]().

```mermaid
graph TD
    Start["handle_wpp_call(blk)"] --> GetHead["ins = blk.head"]
    GetHead --> CheckIns{"ins is not None?"}
    CheckIns -- No --> ReturnChanged["return changed"]
    CheckIns -- Yes --> CheckOp{"ins.opcode == m_call\nand ins.l.t == mop_v"}
    CheckOp -- No --> NextIns["ins = ins.next"]
    NextIns --> CheckIns
    CheckOp -- Yes --> GetName["name = ida_name.get_name(ins.l.g)"]
    GetName --> CheckName{"name.startswith('WPP_SF_')"}
    CheckName -- No --> NextIns
    CheckName -- Yes --> MakeNop["blk.make_nop(ins)\nchanged = True"]
    MakeNop --> NextIns
```

Sources: [wpp_remover.py:13-25]()

### Detection Criteria

For an instruction to be identified as a target WPP tracing call, it must satisfy three strict conditions:
1. **Opcode Match**: The instruction opcode must be a function call (`ida_hexrays.m_call`) [wpp_remover.py:18]().
2. **Operand Type Match**: The left operand (`ins.l`) must be of type global variable reference (`ida_hexrays.mop_v`) [wpp_remover.py:18]().
3. **Symbol Prefix Match**: The name resolved from the global offset (`ins.l.g`) via `ida_name.get_name()` must begin with the string `"WPP_SF_"` [wpp_remover.py:19-20]().

---

## Replacement Semantics (`make_nop`)

Once a WPP tracing instruction is matched, it is neutralized using the basic block's `make_nop` method:

```python
if name.startswith("WPP_SF_"):
    blk.make_nop(ins)
    changed = True
```
*(Cited from [wpp_remover.py:20-22]())*

* **`blk.make_nop(ins)`**: Overwrites the target instruction (`minsn_t`) with a microcode no-op (`m_nop`), effectively removing its side-effects and data dependencies from the decompilation graph without disrupting the surrounding control flow layout.
* **`changed = True`**: Flags that a modification has occurred within the basic block [wpp_remover.py:22]().
* **Return Semantics**: `handle_wpp_call` returns the boolean `changed` status [wpp_remover.py:25](), which `func` converts to integer `1` (signaling the Hex-Rays optimizer that the block was altered and requires re-analysis) or `0` [wpp_remover.py:8-11]().

Sources: [wpp_remover.py:13-25]()

---

# Page: UI Integration and Toggle Action

# UI Integration and Toggle Action

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope

This page covers the user interface integration layer of the `IDA-WPP-Remover` plugin. It details how the plugin registers custom context menu entries within the Hex-Rays pseudocode view using `HexraysPopupHook`, manages action states via `ToggleActionHandler`, and triggers decompilation view refreshes when the WPP call removal optimization is toggled.

Sources: `[wpp_remover.py:27-90]()`

---

## UI Hooks and Context Menu Population

To integrate with IDA Pro's interface, the plugin defines the `HexraysPopupHook` class, which inherits from `ida_kernwin.UI_Hooks` [wpp_remover.py:27-29](). This hook intercepts UI events, specifically targeting context menu generation inside widget popups [wpp_reremvuer.py:32-35]().

When a user right-clicks within an IDA window, `finish_populating_widget_popup` is invoked [wpp_remover.py:32](). The hook checks if the active widget type matches `ida_kernwin.BWN_PSEUDOCODE` [wpp_remover.py:33](). If the user is inside the Hex-Rays pseudocode view, the action `"wpp_remover:toggle"` is attached to the widget popup under the label `"WPP Remover"` [wpp_remover.py:34]().

```mermaid
graph TD
    A["wpp_remover_plugin_t"] -->|"register_context_menu"| B["HexraysPopupHook"]
    B -->|"finish_populating_widget_popup"| C["ida_kernwin.get_widget_type"]
    C -->|"BWN_PSEUDOCODE"| D["ida_kernwin.attach_action_to_popup"]
    D -->|"wpp_remover:toggle"| E["WPP Remover Menu Entry"]
```
*Sources: [wpp_remover.py:27-35](), [wpp_remover.py:50-65]()*

Sources: `[wpp_remover.py:27-35]`, `[wpp_remover.py:50-65]()`

---

## Action Registration and `ToggleActionHandler`

Action registration occurs during plugin initialization within `wpp_remover_plugin_t.register_context_menu()` [wpp_remover.py:50-60](). An action descriptor (`ida_kernwin.action_desc_t`) binds the identifier `"wpp_remover:toggle"` to the display name `"Toggle WPP Remover"`, a helper handler, and tooltip metadata [wpp_remover.py:52-59]().

The handler itself is constructed dynamically by `toggle_handler()`, which returns an instance of `ToggleActionHandler` inheriting from `ida_kernwin.action_handler_t` [wpp_remover.py:66-89]().

- `update(ctx)`: Returns `ida_kernwin.AST_ENABLE_ALWAYS`, ensuring the toggle menu item is always enabled when viewing pseudocode [wpp_remover.py:85-87]().
- `activate(ctx)`: Flips the `self.plugin.is_enabled` state by invoking either `self.plugin.disable_optimizer()` or `self.plugin.enable_optimizer()` [wpp_remover.py:72-76]().

```mermaid
graph TD
    A["wpp_remover_plugin_t"] -->|"toggle_handler"| B["ToggleActionHandler"]
    B -->|"activate"| C["plugin.is_enabled"]
    C -->|"True"| D["plugin.disable_optimizer"]
    C -->|"False"| E["plugin.enable_optimizer"]
    B -->|"update"| F["ida_kernwin.AST_ENABLE_ALWAYS"]
```
*Sources: [wpp_remover.py:66-89]()*

Sources: `[wpp_remover.py:50-90]()`

---

## View Refresh and State Flow

Upon activating the toggle action, the plugin must immediately update the Hex-Rays pseudocode view to reflect the inclusion or exclusion of WPP trace calls [wpp_remover.py:72-83](). 

The `activate` method retrieves the current widget using `ida_kernwin.get_current_widget()` [wpp_remover.py:78](). If it is a pseudocode widget (`BWN_PSEUDOCODE`), it fetches the Hex-Rays view interface (`vdui`) via `ida_hexrays.get_widget_vdui()` and calls `vu.refresh_view(True)` to force a re-decompilation and redraw [wpp_remover.py:79-82]().

```mermaid
graph TD
    A["ToggleActionHandler.activate"] -->|"ida_kernwin.get_current_widget"| B["widget"]
    B -->|"ida_kernwin.get_widget_type"| C{"BWN_PSEUDOCODE?"}
    C -->|"Yes"| D["ida_hexrays.get_widget_vdui"]
    D -->|"vdui"| E["vu.refresh_view(True)"]
    C -->|"No"| F["Return 1"]
```
*Sources: [wpp_remover.py:72-83]()*

Sources: `[wpp_remover.py:72-83]()`

---

# Page: Packaging and Metadata

# Packaging and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [ida-plugin.json](ida-plugin.json)

</details>



The "Packaging and Metadata" section outlines the distribution mechanics, ecosystem integration standards, and licensing terms governing `IDA-WPP-Remover`. Proper packaging enables automated installation utilities (such as `hcli`) to parse plugin capabilities, target platforms, and entry points, while licensing ensures compliance with open-source distribution models. 

For detailed technical specifications, refer to the child pages:
- [ida-plugin.json Manifest](#3.1) — Fields of the IDA metadata descriptor: `entryPoint`, `platforms`, `categories`, `urls`, and `version`.
- [Licensing (GPL-3.0)](#3.2) — GPLv3 copyleft terms relevant to users and contributors of the plugin.

Sources: [ida-plugin.json:1-33](), [LICENSE:1-138]()

---

## Distribution Overview

The plugin is structured for seamless integration into the IDA Pro environment through standard directory layouts or package managers. Distribution relies on two primary root files: `ida-plugin.json`, which defines machine-readable metadata for package management [ida-plugin.json:1-33](), and `LICENSE`, which establishes legal permissions under the GNU General Public License [LICENSE:1-138]().

```mermaid
graph TD
    Root["IDA-WPP-Remover Repository"] --> Manifest["ida-plugin.json"]
    Root --> License["LICENSE"]
    Root --> Code["wpp_remover.py"]

    Manifest --> Meta["Defines version, entryPoint, platforms, and categories"]
    License --> Terms["Defines GPL-3.0 copyleft terms and user freedoms"]

    subgraph "Metadata & Distribution Space"
    Manifest
    License
    end

    subgraph "Code Entity Space"
    Code
    end
```
*Diagram 1: Mapping distribution components from the repository structure to ecosystem roles.*

Sources: [ida-plugin.json:1-33](), [LICENSE:1-138]()

---

## 3.1 ida-plugin.json Manifest

The `ida-plugin.json` file serves as the IDA metadata descriptor, allowing tools and plugin registries to identify the plugin's properties without parsing Python code directly. It specifies configuration properties such as the metadata format version (`IDAMetadataDescriptorVersion`), the primary script entry point (`entryPoint`), supported operating systems and architectures (`platforms`), and classification categories [ida-plugin.json:1-33]().

```mermaid
graph LR
    Json["ida-plugin.json"] --> Ver["IDAMetadataDescriptorVersion: 1"]
    Json --> Plugin["plugin object"]
    
    Plugin --> Name["name: wpp-remover"]
    Plugin --> Entry["entryPoint: wpp_remover.py"]
    Plugin --> Lic["license: GPL-3.0"]
    Plugin --> Plats["platforms: windows, linux, macos"]
    Plugin --> Cats["categories: decompilation, vulnerability-research"]

    subgraph "Manifest Configuration Space"
    Json
    Ver
    Plugin
    end
```
*Diagram 2: Overview of metadata fields defined within the manifest.*

For a comprehensive breakdown of each schema field, expected data types, and registry requirements, see [ida-plugin.json Manifest](#3.1).

Sources: [ida-plugin.json:1-33]()

---

## 3.2 Licensing (GPL-3.0)

`IDA-WPP-Remover` is licensed under the GNU General Public License Version 3.0 (GPLv3). This license grants users the legal freedom to copy, modify, and distribute the software, provided that derivative works retain the same freedoms and make source code available [LICENSE:1-138]().

For detailed legal terms, obligations regarding modified distributions, and developer protections, see [Licensing (GPL-3.0)](#3.2).

Sources: [LICENSE:1-138]()

---

# Page: ida-plugin.json Manifest

# ida-plugin.json Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)

</details>



## Purpose and Scope

This page provides full technical documentation for the `ida-plugin.json` metadata manifest file used by the IDA-WPP-Remover plugin. The manifest defines how IDA Pro's plugin manager (and package management tools like `hcli`) discover, validate, and load the plugin. It specifies critical deployment parameters such as the entry point script, supported platforms, metadata version, URLs, and categorical tags.

---

## Manifest Structure and Fields

The `ida-plugin.json` file is a structured JSON document located at the root of the repository [ida-plugin.json:1-33](). It adheres to the IDA Pro metadata descriptor specification version 1 (`IDAMetadataDescriptorVersion`) [ida-plugin.json:2-2]().

The following table details every field declared in the manifest, its purpose, and its exact mapping within `ida-plugin.json`:

| Field Path | Type | Value / Example | Description |
| :--- | :--- | :--- | :--- |
| `IDAMetadataDescriptorVersion` | Integer | `1` [ida-plugin.json:2-2]() | Specifies the schema version of the IDA metadata descriptor. |
| `plugin.name` | String | `"wpp-remover"` [ida-plugin.json:4-4]() | The unique identifier/name of the plugin. |
| `plugin.version` | String | `"1.0.0"` [ida-plugin.json:5-5]() | The semantic version of the plugin. |
| `plugin.description` | String | `"Remove Windows Performance Profiling..."` [ida-plugin.json:6-6]() | A brief description of the plugin's functionality for users. |
| `plugin.entryPoint` | String | `"wpp_remover.py"` [ida-plugin.json:7-7]() | The primary Python script loaded by IDA Pro when initializing the plugin. |
| `plugin.license` | String | `"GPL-3.0"` [ida-plugin.json:8-8]() | The software license governing the plugin code. |
| `plugin.urls.repository` | String | `"https://github.com/L4ys/IDA-WPP-Remover"` [ida-plugin.json:10-10]() | The public source code repository URL. |
| `plugin.authors` | Array | `[{ "name": "Lays", ... }]` [ida-plugin.json:12-17]() | List of authors credited for developing the plugin, including names and contact emails. |
| `plugin.platforms` | Array | `["windows-x86_64", "linux-x86_64", ...]` [ida-plugin.json:18-23]() | Supported host operating systems and architectures. |
| `plugin.categories` | Array | `["decompilation", ...]` [ida-plugin.json:24-27]() | Functional classifications used by IDA package registries and UI listings. |
| `plugin.keywords` | Array | `["windows", "wpp"]` [ida-plugin.json:28-31]() | Descriptive search keywords for plugin discovery. |

Sources: [ida-plugin.json:1-33]()

---

## Architectural Mapping: Discovery and Loading Flow

When IDA Pro or a package manager (such as `hcli`) scans plugin directories, it parses `ida-plugin.json` to determine compatibility and entry points before executing Python code.

```mermaid
graph TD
    A["IDA Pro Plugin Scanner"] -->|"Reads"| B["ida-plugin.json"]
    B -->|"Validates IDAMetadataDescriptorVersion: 1"| C{"Platform Supported?"}
    C -->|Yes| D["Locate entryPoint: wpp_remover.py"]
    C -->|No| E["Skip Plugin Registration"]
    D --> F["Initialize wpp_remover_plugin_t"]

    sub5["Code Entity Space"]
    F --> G["wpp_remover.py:PLUGIN_ENTRY"]
    style B fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```

Sources: [ida-plugin.json:1-33]()

---

## Platform and Category Breakdown

### Platforms
The `platforms` array restricts deployment to 64-bit environments where IDA Pro and Hex-Rays operate:
* `windows-x86_64` [ida-plugin.json:19-19]()
* `linux-x86_64` [ida-plugin.json:20-20]()
* `macos-x86_64` [ida-plugin.json:21-21]()
* `macos-aarch64` [ida-plugin.json:22-22]()

### Categories and Keywords
Categories (`decompilation` and `vulnerability-research-and-exploit-development`) [ida-plugin.json:24-27]() align the tool with Hex-Rays decompiler extensions. Keywords (`windows`, `wpp`) [ida-plugin.json:28-31]() target reverse engineers analyzing Windows kernel/user-mode binaries instrumented with Windows Performance Profiling traces.

Sources: [ida-plugin.json:18-31]()

---

# Page: Licensing (GPL-3.0)

# Licensing (GPL-3.0)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This page details the licensing terms governing the `IDA-WPP-Remover` project. The software is distributed under the terms of the GNU General Public License version 3 (GPLv3) as published by the Free Software Foundation. This section outlines the rights, permissions, and restrictions applicable to both end-users utilizing the IDA Pro plugin and developers contributing modifications or redistributing the source code [LICENSE:1-138]().

Sources: `[LICENSE:1-138]()`

---

## Core GPLv3 Principles for the Plugin
Under GPLv3, the project grants specific permissions while imposing strict copyleft obligations to ensure the software remains free and open source.

### Permissions and Rights
* **Copying and Distribution**: Anyone is permitted to copy and distribute verbatim or modified copies of the plugin [LICENSE:5-6](), provided the copyright notices and license terms remain intact.
* **Modification**: Developers may adapt, patch, or rewrite parts of the plugin to suit custom IDA Pro environments or handle specialized WPP tracing macros [LICENSE:84-87]().

### Copyleft and Distribution Obligations
* **Source Disclosure**: If you distribute a modified or compiled version of `IDA-WPP-Remover` (such as packaging it into a custom distribution or shipping it as part of an internal toolset), you must make the Corresponding Source available under GPLv3 terms [LICENSE:34-39]().
* **License Preservation**: All derivative works must also carry the GPLv3 license, prohibiting the relicensing of the plugin under proprietary terms [LICENSE:15-20]().

Sources: `[LICENSE:5-39](), [LICENSE:84-87]()`

---

## Warranty and Liability Disclaimer
As stipulated by the GPLv3 text, `IDA-WPP-Remover` is provided without warranty of any kind, either expressed or implied [LICENSE:44-48](). 

* **As-Is Delivery**: The program is provided "as is", without warranty of merchantability or fitness for a particular purpose.
* **Limitation of Liability**: The authors and copyright holders cannot be held liable for any direct, indirect, incidental, or consequential damages arising from the use, misuse, or inability to use the plugin (including incorrect pseudocode generation or database corruption within IDA Pro).

Sources: `[LICENSE:44-48]()`

---

## License Propagation and Code Entity Architecture
The following diagram illustrates how the GPLv3 legal framework governs the relationship between the project's source artifacts, user modifications, and distribution channels.

Title: GPLv3 Propagation and Artifact Flow

```mermaid
graph TD
    LicenseText["LICENSE (GPL-3.0)"] -->|DefinesTerms| CoveredWork["Covered Work (IDA-WPP-Remover)"]
    CoveredWork -->|Includes| SourceCode["Source Code (Python Scripts)"]
    CoveredWork -->|Includes| Metadata["Metadata (ida-plugin.json)"]
    SourceCode -->|Allows| Modification["User Modification / Patching"]
    Modification -->|Triggers| CopyleftRule["GPLv3 Copyleft Obligation"]
    CopyleftRule -->|Requires| SourceConveyance["Convey Corresponding Source"]
    
    subgraph "Legal Space"
        LicenseText
        CopyleftRule
    end
    
    subgraph "Code Entity Space"
        SourceCode
        Metadata
        Modification
    end
```

Sources: `[LICENSE:1-138]()`

---

## Legal vs Technical Scope Mapping
To ensure compliance when interacting with or embedding the plugin, developers must understand how legal definitions map to the repository structure and runtime components of IDA Pro.

Title: Legal Scope to Code Entity Mapping

```mermaid
graph LR
    LegalTerm0["The Program"] --> CodeEntity0["wpp_remover.py / plugin package"]
    LegalTerm1["Source Code"] --> CodeEntity1["Preferred form for modification (.py files)"]
    LegalTerm2["Object Code / Executable"] --> CodeEntity2["Compiled Python bytecode (.pyc) / IDA Pro plugin runtime"]
    LegalTerm3["Appropriate Legal Notices"] --> CodeEntity3["LICENSE file and plugin header comments"]

    subgraph "Legal Concepts"
        LegalTerm0
        LegalTerm1
        LegalTerm2
        LegalTerm3
    end

    subgraph "Repository Implementation"
        CodeEntity0
        CodeEntity1
        CodeEntity2
        CodeEntity3
    end
```

Sources: `[LICENSE:1-138]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for the terminology, IDA Pro SDK classes, Hex-Rays microcode components, and configuration keys used throughout the `IDA-WPP-Remover` codebase. Each entry details the conceptual role of the entity and links directly to its implementation or reference within the project files.

---

## Core Technical Terms and Code Entities

### WPP (Windows Software Trace Preprocessor)
A tracing mechanism built into the Windows Driver Framework (WDF) and user-mode applications that generates heavy binary logging calls. In decompiled pseudocode, these manifest as verbose function calls cluttering the analysis window.
- **Sources:** [README.md:1-5]()

### WPP_SF_*
A naming convention prefix used by WPP trace functions (e.g., `WPP_SF_d`, `WPP_SF_qdd`). The plugin inspects function names starting with this prefix to identify trace generation sites during microcode optimization.
- **Sources:** [wpp_remover.py:19-20]()

### microcode
The intermediate representation (IR) utilized by the Hex-Rays decompiler engine. Microcode breaks down complex assembly instructions into simpler operations (`mop_t`, `minsn_t`), allowing programmatic analysis and transformation before final pseudocode emission.
- **Sources:** [README.md:37-39](), [wpp_remover.py:7-11]()

### optblock_t
An IDA Hex-Rays SDK base class (`ida_hexrays.optblock_t`) subclassed by the plugin to implement custom microcode optimization passes at the basic block level. Its `func(self, blk)` method is invoked by the decompiler engine for every basic block.
- **Sources:** [wpp_remover.py:7-11]()

### m_call
A microcode instruction opcode (`ida_hexrays.m_call`) representing a function call operation within a basic block. The plugin filters for this opcode to locate invocation instructions.
- **Sources:** [wpp_remover.py:18-18]()

### mop_v
A microcode operand type (`ida_hexrays.mop_v`) indicating that an operand references an offset or global address (such as a target function address). Combined with `m_call`, it allows the plugin to resolve the callee symbol name via `ida_name.get_name()`.
- **Sources:** [wpp_remover.py:18-19]()

### m_nop / make_nop
A method on basic blocks (`blk.make_nop(ins)`) that replaces a given microcode instruction with a no-operation instruction (`m_nop`), effectively eradicating the WPP tracing call from the decompiler's pipeline.
- **Sources:** [README.md:37-39](), [wpp_remover.py:21-21]()

### mblock_t
The data structure representing a basic block of microcode instructions (`ida_hexrays.mblock_t`), containing the instruction list head (`blk.head`) and iterator pointers.
- **Sources:** [wpp_remover.py:8-23]()

### UI_Hooks
An IDA kernel window hook class (`ida_kernwin.UI_Hooks`) subclassed as `HexraysPopupHook` to intercept user interface events, specifically populating context menus inside pseudocode windows.
- **Sources:** [wpp_remover.py:27-35]()

### BWN_PSEUDOCODE
A widget type constant (`ida_kernwin.BWN_PSEUDOCODE`) used to verify that the active window is a Hex-Rays pseudocode view before attaching context menu actions or refreshing views.
- **Sources:** [wpp_remover.py:33-33](), [wpp_remover.py:79-80]()

### PLUGIN_ENTRY
The module-level function required by IDA Pro's plugin loading architecture. It instantiates and returns the main plugin controller class `wpp_remover_plugin_t`.
- **Sources:** [wpp_remover.py:133-134]()

### f_PE
An IDA file type constant (`ida_ida.f_PE`) representing Windows Portable Executable binaries. The plugin verifies this file type during initialization to ensure it only activates for Windows binaries.
- **Sources:** [wpp_remover.py:105-105]()

### hcli
Hex-Rays Command Line Interface tool recommended for managing and installing IDA plugins via package management commands (`hcli plugin install wpp-remover`).
- **Sources:** [README.md:14-18]()

### IDAMetadataDescriptorVersion
A required integer key in the `ida-plugin.json` manifest file specifying the version of the IDA plugin metadata descriptor schema.
- **Sources:** [ida-plugin.json:1-2]()

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space - Lifecycle & UI

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        EntryPoint["Plugin Entry Point"]
        PEValidation["Windows PE Validation"]
        UIHook["Context Menu Hook"]
        ToggleHandler["Toggle Action Handler"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PE["PLUGIN_ENTRY() -> wpp_remover_plugin_t"]
        WINF["wpp_remover_plugin_t.is_windows_file() -> ida_ida.f_PE"]
        HOOK["HexraysPopupHook -> finish_populating_widget_popup()"]
        ACT["wpp_remover_plugin_t.toggle_handler() -> ToggleActionHandler"]
    end

    EntryPoint --> PE
    PEValidation --> WINF
    UIHook --> HOOK
    ToggleHandler --> ACT
```
**Sources:** [wpp_remover.py:103-106](), [wpp_remover.py:32-35](), [wpp_remover.py:66-89](), [wpp_remover.py:133-134]()

### Diagram 2: Natural Language Space to Code Entity Space - Microcode Pass

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        OptimizerPass["Microcode Optimizer Pass"]
        BlockTraversal["Basic Block Traversal"]
        CallDetection["WPP Call Detection"]
        InstructionRemoval["NOP Replacement"]
    end

    subgraph CodeSpace["Code Entity Space"]
        OPT["wpp_remover_optimizer_t(ida_hexrays.optblock_t)"]
        BLK["wpp_remover_optimizer_t.func(blk)"]
        DET["ins.opcode == ida_hexrays.m_call AND ins.l.t == ida_hexrays.mop_v"]
        NAM["ida_name.get_name(ins.l.g).startswith('WPP_SF_')"]
        NOP["blk.make_nop(ins)"]
    end

    OptimizerPass --> OPT
    BlockTraversal --> BLK
    CallDetection --> DET
    CallDetection --> NAM
    InstructionRemoval --> NOP
```
**Sources:** [wpp_remover.py:7-25]()