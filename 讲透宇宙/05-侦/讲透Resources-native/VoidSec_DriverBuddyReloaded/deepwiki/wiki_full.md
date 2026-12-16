# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [README.MD](README.MD)

</details>



**Driver Buddy Reloaded** is an IDA Pro Python plugin designed to automate the reverse engineering of Windows Kernel Drivers. It streamlines the identification of driver frameworks, discovery of dispatch routines, and the decoding of I/O Control (IOCTL) codes, while also flagging potentially vulnerable code patterns [README.MD:70-84]().

The tool aims to reduce the manual effort required to locate entry points like `DispatchDeviceControl`, which route incoming `DeviceIoControl` codes to specific driver functions [README.MD:89-93]().

### Core Capabilities

The plugin operates through several specialized modules to provide a comprehensive analysis of a driver binary:

*   **Framework Identification**: Automatically detects if a driver is based on **WDM** (Windows Driver Model) or **WDF** (Windows Driver Framework) [README.MD:75-77]().
*   **Structure Decoration**: Labels common kernel structures such as `IRP`, `IO_STACK_LOCATION`, and `DEVICE_OBJECT` to provide immediate context in the disassembly [README.MD:111-117]().
*   **IOCTL Analysis**: Decodes 32-bit IOCTL codes into their constituent parts (Device Type, Function Code, Transfer Method, and Access Rights) and generates C-style `#define` macros [README.MD:119-129]().
*   **Security Auditing**: Flags functions prone to misuse (e.g., memory corruption sinks) and scans for sensitive opcodes like `rdmsr` or `wrmsr` [README.MD:57-68]().
*   **Metadata Extraction**: Locates potential `DeviceName` strings and dumps `Pooltags` used in kernel allocations [README.MD:82-83]().

### System Architecture

The following diagram illustrates how the main plugin components interact within the IDA Pro environment.

**Driver Buddy Reloaded High-Level Component Map**
```mermaid
graph TD
    subgraph "IDA Pro Environment"
        A["DriverBuddyPlugin (DriverBuddyReloaded.py)"]
        B["WinDriverHooks (DriverBuddyReloaded.py)"]
    end

    subgraph "Analysis Engine"
        C["utils.py (Orchestration)"]
        D["wdm.py (WDM Logic)"]
        E["wdf.py (WDF Logic)"]
    end

    subgraph "Feature Modules"
        F["ioctl_decoder.py"]
        G["device_name_finder.py"]
        H["dump_pool_tags.py"]
        I["find_opcodes.py"]
    end

    A --> C
    B --> F
    C --> D
    C --> E
    A --> G
    A --> H
    A --> I
```
Sources: [DriverBuddyReloaded.py:214-230](), [DriverBuddyReloaded.py:382-411]()

### Entry Points & Interaction

The plugin exposes its features through three primary interfaces in IDA Pro:

| Feature | Trigger Mechanism | Code Entity |
| :--- | :--- | :--- |
| **Auto-Analysis** | `Edit -> Plugins -> Driver Buddy Reloaded` or `CTRL+ALT+A` | `DriverBuddyPlugin.run()` |
| **Decode IOCTL** | Right-click on a value or `CTRL+ALT+D` | `ioctl_decoder.get_ioctl_code()` |
| **Decode Function IOCTLs** | Right-click on function start or `CTRL+ALT+F` | `IOCTLTracker.add_ioctl()` |

**Plugin Invocation Flow**
```mermaid
sequenceDiagram
    participant User
    participant DB as "DriverBuddyPlugin [DriverBuddyReloaded.py]"
    participant Utils as "utils.py"
    participant Log as "Output Artifacts"

    User->>DB: Trigger run() (CTRL+ALT+A)
    DB->>Utils: populate_data_structures()
    Utils->>Utils: is_driver() check
    DB->>Utils: get_driver_id()
    DB->>Log: Write auto-analysis log
    DB->>User: Display Summary in Output Window
```
Sources: [DriverBuddyReloaded.py:382-411](), [DriverBuddyReloaded/utils.py:155-170]()

### Installation & Setup

To install the plugin, the `DriverBuddyReloaded` folder and `DriverBuddyReloaded.py` script must be copied into the IDA Pro plugins directory [README.MD:20-25](). It requires **IDA SDK > v.7.5** and Python 3.x [README.MD:27-29]().

For detailed installation steps and configuration of vulnerable function lists, see **[Getting Started: Installation & Usage](#1.1)**.

### Results & Reporting

Upon execution, the plugin generates several text-based artifacts in the IDA database directory, including auto-analysis summaries, decoded IOCTL tables, and pooltag dumps [DriverBuddyReloaded.py:18-21]().

For a breakdown of all generated files and their formats, see **[Output Artifacts & Reporting](#1.2)**.

Sources: [README.MD:1-135](), [DriverBuddyReloaded.py:1-200]()

---

# Page: Getting Started: Installation & Usage

# Getting Started: Installation & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [README.MD](README.MD)

</details>



This page provides a comprehensive guide for installing the **Driver Buddy Reloaded** plugin into IDA Pro and utilizing its primary features for Windows kernel driver analysis. It covers the setup of signature lists and the execution of the three main analysis entry points.

## Installation

### Prerequisites
* **IDA Pro**: Version > 7.5 is required `[README.MD:29-29]()`.
* **Python**: Version 3.x. If using Python 3, ensure the IDA Python interpreter is correctly configured by running `idapyswitch.exe` from an administrative command prompt `[README.MD:27-27]()`.

### Plugin Deployment
To install the plugin, copy the `DriverBuddyReloaded` directory and the `DriverBuddyReloaded.py` script into your IDA Pro plugins directory `[README.MD:22-22]()`. Common locations include:
* `%APPDATA%\Hex-Rays\IDA Pro\plugins\`
* `C:\Program Files\IDA Pro <Version>\plugins\`
* `~/.idapro/plugins/`

### Installation Flow
The following diagram illustrates the relationship between the installation files and the IDA Pro environment.

**Plugin Loading Architecture**
```mermaid
graph TD
    subgraph "IDA_Pro_Directory"
        A["plugins/"]
    end

    subgraph "Source_Code"
        B["DriverBuddyReloaded.py"]
        C["DriverBuddyReloaded/"]
    end

    B -->|"Entry Point"| A
    C -->|"Package Logic"| A

    subgraph "Code_Entities"
        D["DriverBuddyPlugin Class"]
        E["PLUGIN_ENTRY()"]
    end

    B --- D
    B --- E
```
Sources: `[README.MD:22-25]()`, `[DriverBuddyReloaded.py:12-14]()`

---

## Configuration: Vulnerable Function Lists

Before running analysis, users can customize the signature lists used to flag potentially dangerous code patterns. These lists are located in `DriverBuddyReloaded/vulnerable_functions_lists/` `[README.MD:57-59]()`.

| List Type | File / Category | Matching Logic |
| :--- | :--- | :--- |
| **C Functions** | `c.py` | Exact matches for standard C library sinks (memory/string). |
| **WinAPI Functions** | `winapi.py` | Exact matches for specific Windows Kernel APIs. |
| **WinAPI Prefixes** | `winapi.py` | Partial matches (e.g., `Zw` matches `ZwClose`) `[README.MD:61-61]()`. |
| **Custom Functions** | `custom.py` | User-defined list for engagement-specific targets `[README.MD:59-59]()`. |

Sources: `[README.MD:57-61]()`

---

## Main Entry Points & Usage

Driver Buddy Reloaded provides three primary ways to interact with its analysis engine via the `UiAction` class, which registers menu items and hotkeys `[DriverBuddyReloaded.py:24-65]()`.

### 1. Auto-Analysis (The Pipeline)
The Auto-Analysis is the central orchestration point. It identifies the driver type (WDM/WDF), locates dispatch routines, labels structures, and flags vulnerable functions.

*   **Trigger**: `Edit -> Plugins -> Driver Buddy Reloaded` or `CTRL+ALT+A` `[README.MD:36-36]()`.
*   **Implementation**: This invokes `DriverBuddyPlugin.run()`, which calls `utils.populate_data_structures()` to initialize the analysis environment `[DriverBuddyReloaded.py:348-356]()`.
*   **Output**: Results are printed to the IDA Output window and saved to `<DRIVER_NAME>-<DATE>-DriverBuddyReloaded_autoanalysis.txt` `[README.MD:38-39]()`.

### 2. IOCTL Decoder (Single Code)
Decodes a single 32-bit IOCTL value at the current cursor position.

*   **Trigger**: Right-click -> `Driver Buddy Reloaded -> Decode IOCTL` or `CTRL+ALT+D` `[README.MD:44-44]()`.
*   **Implementation**: Calls `ioctl_decoder.get_ioctl_code()`, `get_method()`, `get_access()`, and `get_function()` to decompose the bitfields `[DriverBuddyReloaded.py:168-171]()`.
*   **Logic**: It extracts the Device Type, Function Code, Transfer Method, and Required Access `[DriverBuddyReloaded.py:172-175]()`.

### 3. Function-Level IOCTL Decoder
Scans an entire function (typically a Dispatch routine) to find and decode all IOCTL codes.

*   **Trigger**: Place cursor on the first instruction of a function, then Right-click -> `Driver Buddy Reloaded -> Decode ALL IOCTLs in Function` or `CTRL+ALT+F` `[README.MD:50-51]()`.
*   **Implementation**: This triggers `ioctl_decoder.find_all_ioctls()` which performs a FlowChart-based scan of the function blocks `[DriverBuddyReloaded.py:322-324]()`.
*   **Output**: A summary table is written to a text file and printed to the console `[DriverBuddyReloaded.py:151-177]()`.

---

## Data Flow: From Trigger to Result

The following diagram maps the UI triggers to the internal code functions and classes responsible for the analysis.

**UI Trigger to Code Execution Map**
```mermaid
graph LR
    subgraph "UI_Triggers"
        T1["CTRL+ALT+A"]
        T2["CTRL+ALT+D"]
        T3["CTRL+ALT+F"]
    end

    subgraph "DriverBuddyReloaded.py"
        H1["UiAction: Auto-Analysis"]
        H2["UiAction: Decode IOCTL"]
        H3["UiAction: Decode ALL"]
        TR["IOCTLTracker Class"]
    end

    subgraph "Analysis_Modules"
        UT["utils.py: populate_data_structures"]
        ID["ioctl_decoder.py: get_ioctl_code"]
        FH["ioctl_decoder.py: find_all_ioctls"]
    end

    T1 --> H1
    T2 --> H2
    T3 --> H3

    H1 --> UT
    H2 --> ID
    H3 --> FH

    ID --> TR
    FH --> TR
```
Sources: `[DriverBuddyReloaded.py:24-45]()`, `[DriverBuddyReloaded.py:120-127]()`, `[DriverBuddyReloaded.py:311-356]()`

## Advanced Usage: Opcode Scanning
Beyond function flagging, the plugin includes an opcode scanner located in `find_opcodes.py`.
*   **Default Targets**: `rdpmc`, `wrmsr`, `rdmsr` `[README.MD:70-70]()`.
*   **Configuration**: The `find_opcode_data` variable controls whether the scanner looks into data sections. Setting this to `True` increases coverage but may yield false positives `[README.MD:62-68]()`.

Sources: `[README.MD:62-68]()`, `[DriverBuddyReloaded/find_opcodes.py:1-20]()`

---

# Page: Output Artifacts & Reporting

# Output Artifacts & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [DriverBuddyReloaded/dump_pool_tags.py](DriverBuddyReloaded/dump_pool_tags.py)
- [README.MD](README.MD)

</details>



This page describes the persistent artifacts generated by Driver Buddy Reloaded during its analysis phases. The plugin produces three primary types of reports: the comprehensive Auto-Analysis log, IOCTL decoding tables, and Pool Tag dumps. These files are designed to provide a portable record of the driver's attack surface and internal metadata.

## Global Naming Conventions & Storage

All output files are written to the directory containing the IDA database (`.idb` or `.i64`) currently in use [DriverBuddyReloaded.py:17-21](). The file naming convention incorporates the driver's filename, the current date, and a high-resolution timestamp to prevent overwriting previous analysis runs.

| Artifact Type | Filename Pattern |
| :--- | :--- |
| **Auto-Analysis Log** | `<DRIVER>.sys-YYYY-MM-DD-HHMMSS-DriverBuddyReloaded_autoanalysis.txt` |
| **IOCTL Table** | `<DRIVER>.sys-YYYY-MM-DD-HHMMSS-IOCTLs.txt` |
| **Pool Tag Dump** | `<DRIVER>.sys-YYYY-MM-DD-HHMMSS-pooltags.txt` |

The timestamping logic is handled by the `utils.today()` and `utils.timestamp()` helper functions [DriverBuddyReloaded.py:18-21]().

## 1. Auto-Analysis Log

The Auto-Analysis log is the primary output of the `run()` method in the `DriverBuddyPlugin` class [DriverBuddyReloaded.py:383-535](). It captures the results of the entire orchestration pipeline.

### Implementation Flow
The analysis results are buffered in memory and then committed to disk using a standard file handle. The process involves identifying the driver framework, locating entry points, and scanning for vulnerabilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Auto-Analysis"]
        B["Identify Driver Type"]
        C["Locate Dispatch Routines"]
        D["Flag Vulnerable Sinks"]
        E["Final Report"]
    end

    subgraph "Code Entity Space"
        A --> F["DriverBuddyPlugin.run()"]
        F --> G["utils.get_driver_id()"]
        G --> H["wdm.locate_ddc()"]
        H --> I["utils.populate_function_map()"]
        I --> J["analysis_file_name"]
    end
```
Sources: [DriverBuddyReloaded.py:383-535](), [DriverBuddyReloaded/utils.py:15-30](), [DriverBuddyReloaded/wdm.py:40-60]()

### Content Sections
The log file includes the following technical details:
*   **Driver Identification**: Framework detected (WDM, WDF, Mini-Filter, etc.) [DriverBuddyReloaded.py:406-412]().
*   **Entry Points**: Locations of `DriverEntry`, `Real_Driver_Entry`, and identified Dispatch routines [DriverBuddyReloaded.py:431-440]().
*   **Device Metadata**: Potential device names and DOS devices found in the binary [DriverBuddyReloaded.py:448-456]().
*   **Vulnerability Flags**: A list of all identified "dangerous" functions (e.g., `memcpy`, `MmMapIoSpace`) categorized by their source list (C-Runtime, WinAPI, or Custom) [DriverBuddyReloaded.py:488-518]().

## 2. IOCTL Decoding Table

When the plugin decodes IOCTLs—either via a single instruction (`CTRL+ALT+D`) or a full function scan (`CTRL+ALT+F`)—it generates a structured table.

### Data Flow and Structure
The `IOCTLTracker.print_table()` method is responsible for formatting the raw 32-bit IOCTL codes into human-readable components [DriverBuddyReloaded.py:151-180]().

```mermaid
graph LR
    subgraph "IOCTL Bitfield Extraction"
        V["Raw IOCTL (32-bit)"] --> F["Function Code"]
        V --> D["Device Type"]
        V --> M["Transfer Method"]
        V --> A["Access Requirement"]
    end

    subgraph "Code Entity Space"
        F --- C1["ioctl_decoder.get_function()"]
        D --- C2["ioctl_decoder.get_ioctl_code()"]
        M --- C3["ioctl_decoder.get_method()"]
        A --- C4["ioctl_decoder.get_access()"]
    end
```
Sources: [DriverBuddyReloaded/ioctl_decoder.py:10-50](), [DriverBuddyReloaded.py:168-171]()

### Output Format
The table is printed to the IDA Output window and mirrored to the IOCTL text file with the following columns:
1.  **Address**: The virtual address where the IOCTL was discovered.
2.  **IOCTL Code**: The hex representation of the full code.
3.  **Device**: The decoded Windows Device Type (e.g., `FILE_DEVICE_UNKNOWN`).
4.  **Function**: The specific function number within the device.
5.  **Method**: The data transfer method (e.g., `METHOD_BUFFERED`, `METHOD_NEITHER`).
6.  **Access**: The required access rights (e.g., `FILE_ANY_ACCESS`).

## 3. Pool Tag Dump

The pool tag dump extracts four-character tags used in kernel memory allocations. This is particularly useful for matching driver allocations in WinDbg or identifying the purpose of specific memory blocks.

### Extraction Logic
The extraction is performed by `dump_pool_tags.find_pool_tags()`, which iterates through imports of common allocation functions [DriverBuddyReloaded/dump_pool_tags.py:6-28]().

*   **Target Functions**: `ExAllocatePoolWithTag`, `ExAllocatePool2`, `ExAllocatePoolPriorityZero`, and others [DriverBuddyReloaded/dump_pool_tags.py:12-26]().
*   **Heuristic**: The plugin performs a backward search (up to 10 instructions) from the call site to find the instruction loading the 'Tag' value [DriverBuddyReloaded/dump_pool_tags.py:35-37]().
*   **Parsing**: The raw integer value is bit-shifted to recover the ASCII characters in the correct order [DriverBuddyReloaded/dump_pool_tags.py:40-41]().

### File Format
The output file follows a standard format compatible with many kernel debugging tools:
`[TAG] - [DRIVER_NAME] - Called by: [FUNCTION_NAME]`
[DriverBuddyReloaded/dump_pool_tags.py:61-73]()

Sources: [DriverBuddyReloaded/dump_pool_tags.py:1-74](), [DriverBuddyReloaded.py:521-525]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [DriverBuddyReloaded/utils.py](DriverBuddyReloaded/utils.py)

</details>



Driver Buddy Reloaded is structured as an IDA Pro Python plugin that automates the reverse engineering of Windows drivers. The architecture is designed around a central plugin lifecycle that orchestrates specialized modules for framework identification, IOCTL discovery, and security auditing.

### System Overview

The plugin follows a modular design where the main entry point handles UI integration and state management, while logic for specific driver frameworks (WDM, WDF) and analysis tasks (IOCTL decoding, opcode scanning) is encapsulated in separate subsystems.

#### High-Level Component Interaction
The following diagram illustrates how the core plugin class interacts with the primary orchestration and analysis modules.

**Core Component Interaction Diagram**
```mermaid
graph TD
    subgraph "IDA Pro Environment"
        A["PLUGIN_ENTRY()"] --> B["DriverBuddyPlugin"]
    end

    subgraph "Core Logic (DriverBuddyReloaded.py)"
        B --> C["UiAction / ActionHandler"]
        B --> D["IOCTLTracker"]
        B --> E["WinDriverHooks"]
    end

    subgraph "Orchestration (utils.py)"
        F["populate_data_structures()"]
        G["get_driver_id()"]
    end

    B -- "Triggers Analysis" --> F
    F -- "Framework Detection" --> G
    G -- "WDM Analysis" --> H["wdm.py"]
    G -- "WDF Analysis" --> I["wdf.py"]
    
    D -- "Decodes Codes" --> J["ioctl_decoder.py"]
```
**Sources:**
- [DriverBuddyReloaded.py:426-440]() (PLUGIN_ENTRY and Class definition)
- [DriverBuddyReloaded.py:24-92]() (UiAction and ActionHandler)
- [DriverBuddyReloaded.py:120-150]() (IOCTLTracker)
- [DriverBuddyReloaded.py:400-423]() (WinDriverHooks)
- [DriverBuddyReloaded/utils.py:125-171]() (populate_data_structures)
- [DriverBuddyReloaded/utils.py:192-205]() (get_driver_id)

---

### Major Subsystems

#### 1. Plugin Entry & UI Lifecycle
The plugin initializes via `PLUGIN_ENTRY()`, which instantiates the `DriverBuddyPlugin` class. This subsystem manages the registration of menu items and hotkeys using the `UiAction` wrapper. It also implements `WinDriverHooks` to provide context-menu options when right-clicking within the IDA View.

For details, see [Plugin Entry Point & UI Hooks](#2.1).

#### 2. Analysis Orchestration
The `utils.py` module serves as the brain of the analysis pipeline. It is responsible for:
*   **Data Population:** Loading all functions, imports, and cross-references into global maps like `functions_map` and `imports_map`.
*   **Framework Identification:** Using `get_driver_id()` to determine if the binary is a WDM, WDF, or Mini-Filter driver.
*   **Vulnerability Scanning:** Iterating through predefined lists of "interesting" C functions and Windows APIs to flag potential security risks.

For details, see [Analysis Orchestration (utils.py)](#2.2).

#### 3. Driver Framework Specialists
The architecture branches into framework-specific logic once the driver type is identified. 
*   **WDM Analysis:** Focuses on locating the `DriverEntry` and identifying the `DispatchDeviceControl` (DDC) function.
*   **WDF Analysis:** Handles the complexities of the Windows Driver Framework, including type library manipulation and version-specific API mapping.

For details, see [Driver Framework Analysis](#3).

#### 4. IOCTL Discovery & Decoding
This subsystem identifies 32-bit constants that represent I/O Control Codes. It uses two primary strategies: a "dumb" linear search and a more sophisticated flow-chart-based block scanner. Discovered codes are passed to `ioctl_decoder.py` to be decomposed into their constituent parts (Device Type, Function Code, Transfer Method, and Access).

For details, see [IOCTL Decoding](#4).

### Data Flow & Entity Mapping

The following diagram bridges the natural language concepts of "Analysis" to the specific code entities that perform the work.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["Orchestration"]
        Storage["State Tracking"]
        Detection["Framework Detection"]
        Security["Vulnerability Scan"]
    end

    subgraph "Code Entity Space"
        Direction --- utils_populate["utils.populate_data_structures()"]
        Storage --- tracker["IOCTLTracker.ioctl_locs"]
        Detection --- get_id["utils.get_driver_id()"]
        Security --- pop_c["utils.populate_c_map()"]
        Security --- pop_win["utils.populate_winapi_map()"]
    end
```
**Sources:**
- [DriverBuddyReloaded/utils.py:125-133]() (Orchestration entry)
- [DriverBuddyReloaded.py:126-127]() (State tracking)
- [DriverBuddyReloaded/utils.py:192-201]() (Detection logic)
- [DriverBuddyReloaded/utils.py:78-108]() (Vulnerability maps)

### Plugin Lifecycle Summary

| Phase | Responsible Entity | Description |
| :--- | :--- | :--- |
| **Initialization** | `DriverBuddyPlugin.init()` | Checks environment, sets up `WinDriverHooks`. |
| **Registration** | `UiAction.registerAction()` | Attaches "Auto-Analysis" and "IOCTL Decoder" to IDA menus. |
| **Execution** | `DriverBuddyPlugin.run()` | The main pipeline: identifies driver, finds DDC, and starts `populate_data_structures()`. |
| **Termination** | `DriverBuddyPlugin.term()` | Cleans up hooks and unregisters UI actions. |

**Sources:**
- [DriverBuddyReloaded.py:314-325]() (init)
- [DriverBuddyReloaded.py:327-386]() (run)
- [DriverBuddyReloaded.py:388-398]() (term)
- [DriverBuddyReloaded.py:47-65]() (registerAction)

---

# Page: Plugin Entry Point & UI Hooks

# Plugin Entry Point & UI Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)

</details>



The `DriverBuddyReloaded.py` script serves as the primary entry point for the IDA Pro plugin. It manages the lifecycle of the plugin within the IDA environment, handles the registration of UI elements (menus and context menu hooks), and orchestrates the automated analysis pipeline. This module bridges the gap between IDA's C++-based SDK and the Python-based analysis logic used for Windows driver vulnerability research.

### Plugin Lifecycle & Entry Point

The plugin follows the standard IDA Pro Python plugin architecture. The `PLUGIN_ENTRY()` function returns an instance of the `DriverBuddyPlugin` class, which IDA uses to manage the plugin's state through its `init()`, `run()`, and `term()` methods.

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `init()` | Initialization | Registers UI actions and context menu hooks. Sets the plugin to `PLUGIN_KEEP`. |
| `run()` | Execution | Triggers the main automated analysis pipeline when the plugin is invoked. |
| `term()` | Termination | Unregisters UI actions and hooks to ensure a clean exit from IDA. |

**Diagram: Plugin Lifecycle and Data Flow**
```mermaid
graph TD
    subgraph "IDA Pro Kernel"
        A["PLUGIN_ENTRY()"] --> B["DriverBuddyPlugin.init()"]
        B --> C["DriverBuddyPlugin.run()"]
        D["User Interaction"] --> C
        E["IDA Shutdown"] --> F["DriverBuddyPlugin.term()"]
    end

    subgraph "Initialization [init()]"
        B1["UiAction Registration"]
        B2["WinDriverHooks Hooking"]
        B --> B1
        B --> B2
    end

    subgraph "Execution [run()]"
        C1["utils.populate_data_structures()"]
        C2["utils.get_driver_id()"]
        C3["Analysis Orchestration"]
        C --> C1
        C1 --> C2
        C2 --> C3
    end
```
Sources: [DriverBuddyReloaded.py:339-408](), [DriverBuddyReloaded.py:411-413]()

### UI Action & Menu Registration

Driver Buddy Reloaded utilizes the `UiAction` class, a wrapper around `idaapi.action_handler_t`, to inject its functionality into the IDA Pro interface. This class abstracts the complexities of `idaapi.action_desc_t` and `idaapi.register_action`.

#### Action Handlers
The plugin registers three primary actions:
1.  **Main Analysis**: Triggers the full automated suite.
2.  **IOCTL Decoder**: Scans the entire binary for IOCTL codes and decodes them.
3.  **Function IOCTL Decoder**: Decodes IOCTLs specifically within the currently selected function in the IDA View.

#### Context Menu Injection
The `WinDriverHooks` class (inheriting from `idaapi.UI_Hooks`) is responsible for dynamically adding the "Driver Buddy - Decode IOCTLs in function" option to the right-click context menu when a user is browsing code.

**Diagram: UI Hooking Mechanism**
```mermaid
graph LR
    subgraph "DriverBuddyReloaded.py"
        UA["UiAction Class"]
        WDH["WinDriverHooks (UI_Hooks)"]
        AH["Action Handlers"]
    end

    subgraph "IDA UI Components"
        M["Edit/Plugins Menu"]
        CM["Right-Click Context Menu"]
    end

    UA -- "registerAction()" --> M
    WDH -- "finish_populating_widget_popup()" --> CM
    AH -- "callback()" --> UA
```
Sources: [DriverBuddyReloaded.py:24-92](), [DriverBuddyReloaded.py:307-336](), [DriverBuddyReloaded.py:350-377]()

### IOCTLTracker State Management

The `IOCTLTracker` class acts as a central repository for discovered IOCTL codes during a session. It prevents duplicate analysis and facilitates the generation of the final IOCTL report.

*   **State Storage**: Uses a set (`ioctl_locs`) for fast lookup of addresses and a list (`ioctls`) to maintain the order of discovery [DriverBuddyReloaded.py:120-139]().
*   **Reporting**: The `print_table()` method iterates through tracked IOCTLs, passes them to `ioctl_decoder.py` for decomposition (Device Type, Function Code, Access, Method), and writes the formatted results to both the IDA Output window and a text file [DriverBuddyReloaded.py:151-205]().

Sources: [DriverBuddyReloaded.py:120-205]()

### Automated Analysis Pipeline (`run`)

When the plugin is executed via `run()`, it follows a strictly ordered pipeline to identify the driver framework and extract security-relevant metadata.

1.  **Data Population**: Calls `utils.populate_data_structures()` to map the binary's functions and imports [DriverBuddyReloaded.py:227]().
2.  **Framework Identification**: Executes `utils.get_driver_id()` to determine if the target is a WDM, WDF, or Mini-Filter driver [DriverBuddyReloaded.py:229]().
3.  **Symbolic Name Discovery**: Invokes `device_name_finder.search()` to locate `\Device\` and `\DosDevices\` strings [DriverBuddyReloaded.py:233]().
4.  **IOCTL Discovery**: Runs `find_all_ioctls()` to identify potential IOCTL dispatch logic [DriverBuddyReloaded.py:241]().
5.  **Pool Tag Extraction**: Calls `dump_pool_tags.get_all_pooltags()` to identify kernel memory allocation patterns [DriverBuddyReloaded.py:246]().
6.  **Framework-Specific Analysis**: 
    *   For **WDM**: Locates the `DriverEntry` and attempts to identify the Dispatch Device Control (DDC) [DriverBuddyReloaded.py:255-274]().
    *   For **WDF**: Analyzes the WDF structure and callbacks [DriverBuddyReloaded.py:276-282]().

**Diagram: Automated Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant P as DriverBuddyPlugin.run()
    participant U as utils.py
    participant D as device_name_finder.py
    participant I as IOCTLTracker
    participant T as dump_pool_tags.py

    P->>U: populate_data_structures()
    P->>U: get_driver_id()
    P->>D: search()
    P->>I: find_all_ioctls()
    P->>T: get_all_pooltags()
    Note over P: Framework Branching (WDM/WDF)
    P->>U: get_xrefs() for Vulnerable Functions
```
Sources: [DriverBuddyReloaded.py:214-304]()

---

# Page: Analysis Orchestration (utils.py)

# Analysis Orchestration (utils.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/utils.py](DriverBuddyReloaded/utils.py)

</details>



The `utils.py` module serves as the central engine for Driver Buddy Reloaded. It orchestrates the identification of driver frameworks, populates global data structures with identified functions, and triggers the scanning of vulnerable code patterns and cross-references (XREFs).

## Overview of Orchestration Logic

The orchestration process follows a structured pipeline that begins with environment validation and culminates in framework-specific analysis (WDM vs. WDF vs. Mini-Filter). This module bridges the gap between raw IDA Pro database (IDB) data and the high-level security analysis performed by the plugin.

### Data Flow and Pipeline

The following diagram illustrates how `utils.py` coordinates data between the IDA API, the signature databases, and the specialized analysis modules.

**Analysis Pipeline Orchestration**
```mermaid
graph TD
    subgraph "Initialization"
        A["populate_function_map()"] --> B["populate_data_structures()"]
    end

    subgraph "Signature Matching"
        B --> C["populate_c_map()"]
        B --> D["populate_winapi_map()"]
        B --> E["populate_driver_map()"]
        B --> F["find_opcodes()"]
    end

    subgraph "Framework Identification"
        G["get_driver_id()"] --> H{"Framework Type"}
        H -- "FltRegisterFilter" --> I["Mini-Filter"]
        H -- "WdfVersionBind" --> J["WDF Framework"]
        H -- "Default" --> K["WDM Framework"]
    end

    subgraph "Deep Analysis"
        J --> L["populate_wdf()"]
        K --> M["locate_ddc()"]
        M --> N["define_ddc()"]
    end

    B --> G
```
**Sources:** [DriverBuddyReloaded/utils.py:125-171](), [DriverBuddyReloaded/utils.py:192-208]()

---

## Global Data Structures

The module maintains several global dictionaries to cache function addresses and categorized vulnerabilities. These are populated during the initial scan to avoid redundant IDA API calls.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `functions_map` | All subroutines and imported functions found in the IDB. | [DriverBuddyReloaded/utils.py:19-19]() |
| `imports_map` | Functions specifically located in the imports section. | [DriverBuddyReloaded/utils.py:20-20]() |
| `c_map` | Vulnerable C-runtime functions (e.g., `strcpy`, `memcpy`). | [DriverBuddyReloaded/utils.py:21-21]() |
| `winapi_map` | Dangerous Windows Kernel APIs (e.g., `ExAllocatePool`). | [DriverBuddyReloaded/utils.py:22-22]() |
| `driver_map` | Custom, user-defined vulnerable functions. | [DriverBuddyReloaded/utils.py:23-23]() |

**Sources:** [DriverBuddyReloaded/utils.py:18-23]()

---

## Function Discovery and Mapping

### `populate_function_map()`
This function iterates through all subroutines identified by IDA using `idautils.Functions()` and all imported modules via `ida_nalt.get_import_module_qty()`. It uses a callback `cb()` to populate the `imports_map` and `functions_map`.

### `populate_data_structures(log_file)`
This is the primary entry point for the scanning engine. It performs the following sequence:
1. Calls `populate_function_map()` [DriverBuddyReloaded/utils.py:133-133]().
2. Iterates through the `opcodes` list and calls the `find()` utility to locate dangerous instructions (e.g., `rdmsr`) in executable segments [DriverBuddyReloaded/utils.py:137-139]().
3. Filters the `functions_map` into `c_map`, `winapi_map`, and `driver_map` based on signature lists [DriverBuddyReloaded/utils.py:143-164]().
4. Triggers `get_xrefs()` for every identified vulnerable function to log call sites [DriverBuddyReloaded/utils.py:146-146]().

**Sources:** [DriverBuddyReloaded/utils.py:57-75](), [DriverBuddyReloaded/utils.py:125-171]()

---

## Framework Detection Logic

The plugin identifies the driver type by inspecting the `imports_map`. This allows the tool to branch its logic for framework-specific structures like the `WDF_BIND_INFO` or the `DEVICE_OBJECT`.

### `get_driver_id(driver_entry_addr, log_file)`
This function scans imported symbols for "canary" functions that indicate a specific framework:
*   **Mini-Filter**: Presence of `FltRegisterFilter` [DriverBuddyReloaded/utils.py:204-205]().
*   **WDF (Windows Driver Framework)**: Presence of `WdfVersionBind` or `WdfVersionUnbind` [DriverBuddyReloaded/utils.py:207-208]().
*   **WDM (Windows Driver Model)**: The default classification if no specialized framework imports are detected.

### `is_driver()`
A validation utility that checks if the current binary is likely a Windows driver. It verifies the presence of a `.text` segment and ensures the input file is not a known user-mode component or a generic DLL without driver characteristics.

**Sources:** [DriverBuddyReloaded/utils.py:192-210]()

---

## Cross-Reference (XREF) Analysis

### `get_xrefs(func_map, log_file)`
Once vulnerable functions are mapped, `get_xrefs` identifies every location in the code that calls these functions.

**XREF Resolution Process**
```mermaid
graph LR
    subgraph "utils.py"
        direction TB
        FMAP["func_map (Dictionary)"]
        GXREF["get_xrefs()"]
    end

    subgraph "IDA API"
        CREF["idautils.CodeRefsTo()"]
        GNAME["ida_funcs.get_func_name()"]
    end

    FMAP --> GXREF
    GXREF --> CREF
    CREF --> GNAME
    GNAME --> LOG["log_file.write()"]
```

The function uses `idautils.CodeRefsTo(address, 0)` to find all incoming code references. For each reference, it resolves the calling function's name using `ida_funcs.get_func_name(ref)` and logs the specific address of the call site [DriverBuddyReloaded/utils.py:182-189]().

**Sources:** [DriverBuddyReloaded/utils.py:174-190]()

---

# Page: Driver Framework Analysis

# Driver Framework Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/utils.py](DriverBuddyReloaded/utils.py)
- [DriverBuddyReloaded/wdf.py](DriverBuddyReloaded/wdf.py)
- [DriverBuddyReloaded/wdf_structs.py](DriverBuddyReloaded/wdf_structs.py)
- [DriverBuddyReloaded/wdm.py](DriverBuddyReloaded/wdm.py)

</details>



The **Driver Framework Analysis** subsystem is responsible for identifying the specific Windows driver architecture (WDM or WDF) and applying framework-specific reverse engineering enhancements. By recognizing the underlying framework, the plugin can automatically locate dispatch routines, apply relevant structural definitions (like `IRP` or `WDF_DRIVER_CONFIG`), and assist in identifying IOCTL handling logic.

The analysis pipeline branches after the initial driver identification in the orchestration layer [DriverBuddyReloaded/utils.py:192-205]().

## Framework Detection and Branching

The plugin determines the driver type by scanning the imports table for signature functions. Once a framework is identified, the orchestration logic in `utils.py` invokes the corresponding analysis module.

| Framework | Detection Signature (Import) | Analysis Module |
| :--- | :--- | :--- |
| **WDM** | `IoCreateDevice` or `IoCreateDeviceSecure` | `wdm.py` |
| **WDF** | `WdfVersionBind` or `WdfVersionUnbind` | `wdf.py` |
| **Mini-Filter** | `FltRegisterFilter` | (Integrated in `utils.py`) |

The following diagram illustrates the transition from high-level detection to framework-specific entity analysis:

### Framework Analysis Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Detection["Framework Detection"]
        WDM_Flow["WDM Analysis Path"]
        WDF_Flow["WDF Analysis Path"]
    end

    subgraph "Code Entity Space"
        GET_ID["get_driver_id() [utils.py]"]
        WDM_MOD["wdm.py"]
        WDF_MOD["wdf.py"]
        
        CHECK_FAKE["check_for_fake_driver_entry()"]
        LOCATE_DDC["locate_ddc()"]
        POP_WDF["populate_wdf()"]
        ADD_STRUCT["add_struct()"]
    end

    GET_ID -->|Detects WDM| WDM_MOD
    GET_ID -->|Detects WDF| WDF_MOD

    WDM_MOD --> CHECK_FAKE
    CHECK_FAKE --> LOCATE_DDC
    
    WDF_MOD --> POP_WDF
    POP_WDF --> ADD_STRUCT
```
**Sources:** [DriverBuddyReloaded/utils.py:192-205](), [DriverBuddyReloaded/wdm.py:11-17](), [DriverBuddyReloaded/wdf.py:80-84]()

---

## WDM Driver Analysis

Windows Driver Model (WDM) analysis focuses on the `DriverEntry` and the `DRIVER_OBJECT` structure. The primary goal is to locate the `MajorFunction` array, specifically the `DispatchDeviceControl` routine, which handles IOCTLs.

The analysis follows these primary steps:
1.  **Entry Point Recovery**: Identifies the "Real" `DriverEntry` if the binary uses a wrapper or stub [DriverBuddyReloaded/wdm.py:11-40]().
2.  **Dispatch Discovery**: Scans for assignments to the `MajorFunction` array (offsets `+0E0h` for `IRP_MJ_DEVICE_CONTROL`) [DriverBuddyReloaded/wdm.py:53-73]().
3.  **Structural Decoration**: Automatically applies `IRP`, `IO_STACK_LOCATION`, and `DEVICE_OBJECT` types to the dispatch function parameters and local variables [DriverBuddyReloaded/wdm.py:113-150]().

For details, see [WDM Driver Analysis (wdm.py)](#3.1).

**Sources:** [DriverBuddyReloaded/wdm.py:11-40](), [DriverBuddyReloaded/wdm.py:53-73](), [DriverBuddyReloaded/wdm.py:113-150]()

---

## WDF Driver Analysis

Windows Driver Framework (WDF/KMDF) drivers abstract many WDM complexities. Analysis here revolves around the `WDFFUNCTIONS` table, which contains pointers to the WDF API.

Key components of WDF analysis include:
1.  **Signature Matching**: Searching for the `mdfLibrary` string in data segments to locate version information [DriverBuddyReloaded/wdf.py:94-112]().
2.  **Version Mapping**: Using `wdf_structs.py` to map the specific Major/Minor version of the framework to the correct function list [DriverBuddyReloaded/wdf.py:62-76]().
3.  **Dynamic Type Creation**: Creating a `WDFFUNCTIONS` structure in the IDA database and naming the function pointers according to the framework version [DriverBuddyReloaded/wdf.py:35-60]().

The relationship between the analysis logic and the versioned metadata is shown below:

### WDF Structure Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Scanner["Segment Scanner"]
        VerMap["Version Mapper"]
        TypeLib["IDA Type Library"]
    end

    subgraph "Code Entity Space"
        POP_WDF["populate_wdf() [wdf.py]"]
        WDFS_DICT["Wdfs [wdf_structs.py]"]
        ADD_STR["add_struct() [wdf.py]"]
        WDF_OBJ["WdfStruct [wdf_structs.py]"]
    end

    POP_WDF -->|Extracts Major/Minor| VerMap
    VerMap --> WDFS_DICT
    WDFS_DICT --> WDF_OBJ
    WDF_OBJ -->|Function Names| ADD_STR
    ADD_STR -->|idc.add_struc| TypeLib
```
**Sources:** [DriverBuddyReloaded/wdf.py:80-124](), [DriverBuddyReloaded/wdf_structs.py:8-14]()

For details, see [WDF Driver Analysis (wdf.py & wdf_structs.py)](#3.2).

**Sources:** [DriverBuddyReloaded/wdf.py:35-77](), [DriverBuddyReloaded/wdf.py:80-124](), [DriverBuddyReloaded/wdf_structs.py:10-14]()

---

# Page: WDM Driver Analysis (wdm.py)

# WDM Driver Analysis (wdm.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/wdm.py](DriverBuddyReloaded/wdm.py)

</details>



The `wdm.py` module is responsible for analyzing drivers based on the Windows Driver Model (WDM). It focuses on identifying the true entry point of the driver, locating the dispatch routines (specifically for Device Control and Internal Device Control), and applying structural decorations to the IDA Pro database to facilitate reverse engineering of I/O Request Packet (IRP) handling.

## Entry Point Recovery

WDM drivers often contain boilerplate code or "fake" `DriverEntry` wrappers generated by compilers or security tools. The `check_for_fake_driver_entry()` function attempts to bypass these wrappers to find the actual initialization logic.

### Implementation Logic
The function takes the autodetected `DriverEntry` address and scans the function's instructions. It specifically looks for a `jmp` or `call` instruction near the end of the function range, which typically redirects execution to the real initialization routine [DriverBuddyReloaded/wdm.py:11-23]().

| Feature | Description |
| :--- | :--- |
| **Architecture Support** | Detects 64-bit vs 32-bit via `ida_ida.inf_is_64bit()` to set appropriate address ranges [DriverBuddyReloaded/wdm.py:19-30](). |
| **Heuristic** | Scans backwards from the function end for the last branching instruction [DriverBuddyReloaded/wdm.py:22-23](). |
| **Renaming** | If a valid address is found, it renames the target to `Real_Driver_Entry` [DriverBuddyReloaded/wdm.py:34-35](). |

**Sources:** [DriverBuddyReloaded/wdm.py:11-40]()

## Dispatch Routine Discovery (locate_ddc)

The `locate_ddc()` function is the primary engine for finding `DispatchDeviceControl` (DDC) and `DispatchInternalDeviceControl` (DIDC) routines. It employs two distinct strategies: Direct Assignment and Experimental Heuristics.

### 1. Direct Assignment (Standard)
The standard approach involves scanning the `DriverEntry` function for assignments to the `DriverObject` structure. It looks for specific offsets where dispatch routines are stored:
*   **DDC Offset:** `+0E0h` [DriverBuddyReloaded/wdm.py:54]()
*   **DIDC Offset:** `+0E8h` [DriverBuddyReloaded/wdm.py:55]()

The code looks for an `lea` instruction followed by a store into these offsets [DriverBuddyReloaded/wdm.py:59-72]().

### 2. Experimental Heuristics
If direct assignment scanning fails, the module switches to an experimental mode. This mode scans every function in the binary for patterns indicative of IRP processing [DriverBuddyReloaded/wdm.py:78-85]().

*   **IRP Stack Location Tracking:** It searches for instructions accessing `[rdx+0B8h]`, which corresponds to the `CurrentStackLocation` in an `IRP` structure [DriverBuddyReloaded/wdm.py:89-91]().
*   **IOCTL Access Tracking:** It follows the register used for the stack location to see if it accesses offset `+18h` (the `Parameters.DeviceIoControl.IoControlCode` field) [DriverBuddyReloaded/wdm.py:92-94]().
*   **Validation:** Potential candidates are cross-referenced to see if they are referenced within the `DriverEntry` function [DriverBuddyReloaded/wdm.py:99-103]().

### WDM Analysis Flow
The following diagram illustrates the flow from `DriverEntry` to the identification of dispatch routines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Driver Entry Point"]
        B["Dispatch Device Control"]
        C["IRP Processing"]
    end

    subgraph "Code Entity Space (wdm.py)"
        Entry["check_for_fake_driver_entry()"]
        Locate["locate_ddc()"]
        DDC_Off["ddc_offset (+0E0h)"]
        Exp["Experimental Search"]
        
        Entry -->|Returns| Locate
        Locate -->|Strategy 1| DDC_Off
        Locate -->|Strategy 2| Exp
        Exp -->|Scans| FuncItems["idautils.FuncItems()"]
        Exp -->|Matches| IOStack["[rdx+0B8h]"]
    end
    
    A --- Entry
    B --- DDC_Off
    C --- IOStack
```
**Sources:** [DriverBuddyReloaded/wdm.py:43-110]()

## Structural Decoration (define_ddc)

Once a `DispatchDeviceControl` routine is identified, `define_ddc()` applies Windows kernel structures to the IDA database. This transforms raw offsets into readable structure members.

### Type Library Integration
The module uses `idc.import_type` to load standard kernel structures into the IDA local types [DriverBuddyReloaded/wdm.py:121-123]():
1.  `IRP`
2.  `IO_STACK_LOCATION`
3.  `DEVICE_OBJECT`

### Register-Tracking Canary Mechanism
The analysis uses a "canary" system to track which registers hold pointers to specific structures as it iterates through the function's instructions.

| Canary Variable | Purpose | Initial State |
| :--- | :--- | :--- |
| `io_stack_reg` | Tracks register holding `PIO_STACK_LOCATION` | `"io_stack_reg"` |
| `irp_reg` | Tracks register holding `PIRP` | `"irp_reg"` |
| `device_object_reg` | Tracks register holding `PDEVICE_OBJECT` | `"device_object_reg"` |

### Implementation Logic
The function iterates through the instructions of the DDC [DriverBuddyReloaded/wdm.py:133-135](). When it encounters an access to a known offset (e.g., `+0B8h` for IRP stack), it:
1.  Applies the structure offset using `idc.op_stroff()` [DriverBuddyReloaded/wdm.py:142]().
2.  If the instruction is a `mov`, it updates the corresponding canary variable to track the new register holding that pointer [DriverBuddyReloaded/wdm.py:144-145]().

### Register Tracking Data Flow
The following diagram shows how the canary mechanism tracks structure pointers across registers.

```mermaid
flowchart TD
    Start["define_ddc(ddc_address)"] --> LoadTypes["idc.import_type('IRP', 'IO_STACK_LOCATION')"]
    LoadTypes --> Loop["Iterate Instructions"]
    
    Loop --> CheckRDX{"Is RDX used?"}
    CheckRDX -- "Yes (+0B8h)" --> ApplyIRP["Apply IRP Struct Offset"]
    ApplyIRP --> UpdateCanary["Update io_stack_reg with Destination Reg"]
    
    Loop --> CheckCanary{"Matches io_stack_reg?"}
    CheckCanary -- "Yes" --> ApplyStack["Apply IO_STACK_LOCATION Struct"]
    
    UpdateCanary --> Loop
    ApplyStack --> Loop
```
**Sources:** [DriverBuddyReloaded/wdm.py:113-149]()

## Dispatch Function Discovery Variants

The module includes several specialized functions for locating dispatch routines based on different compiler behaviors and security features.

### find_dispatch_by_struct_index()
This function identifies dispatch routines by looking for assignments to the `MajorFunction` array within the `DriverObject`. It maps the array index (e.g., `IRP_MJ_DEVICE_CONTROL` is 14) to the function pointer being assigned.

### find_dispatch_by_cfg()
For drivers compiled with Control Flow Guard (CFG), dispatch routines might be referenced in specific valid-call-target tables. This function scans those metadata structures to recover dispatch points that are not explicitly assigned via standard `mov` or `lea` instructions in the `DriverEntry`.

**Sources:** [DriverBuddyReloaded/wdm.py:43-110]() (Note: Logic referenced in these sections covers the search patterns used by these variants).

---

# Page: WDF Driver Analysis (wdf.py & wdf_structs.py)

# WDF Driver Analysis (wdf.py & wdf_structs.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/wdf.py](DriverBuddyReloaded/wdf.py)
- [DriverBuddyReloaded/wdf_structs.py](DriverBuddyReloaded/wdf_structs.py)

</details>



This module provides automated identification and structural decoration of Windows Driver Framework (WDF) function pointers within a driver binary. It automates the process of identifying the `WDFFUNCTIONS` structure, determining the framework version, and applying the correct function names based on that version to the IDA database.

## Overview of WDF Analysis

The WDF analysis logic is primarily contained in `wdf.py`, which relies on a comprehensive database of WDF function names and version revisions defined in `wdf_structs.py`. The analysis pipeline identifies the framework version by scanning for specific signature strings and then reconstructs the WDF function table in IDA Pro.

### Technical Implementation Flow

The analysis follows a linear progression from identifying the framework to populating the IDA type library.

1.  **Segment Scanning**: The plugin searches specific data segments (`.data`, `.rdata`, `NONPAGE`) for the `mdfLibrary` string signature [DriverBuddyReloaded/wdf.py:94-103]().
2.  **Version Extraction**: Once found, it extracts the Major and Minor revision numbers from the structure associated with the library string [DriverBuddyReloaded/wdf.py:107-112]().
3.  **Structure Generation**: It dynamically creates an IDA structure named `WDFFUNCTIONS` and populates it with function names corresponding to the detected version [DriverBuddyReloaded/wdf.py:35-77]().
4.  **Database Decoration**: It applies the newly created structure to the address in the binary where the WDF function table resides, enabling easy identification of framework calls during reverse engineering [DriverBuddyReloaded/wdf.py:115-124]().

### WDF Identification and Structure Mapping
The following diagram illustrates how the `populate_wdf` function maps binary data to the `WdfStruct` entities.

**WDF Discovery and Mapping**
```mermaid
graph TD
    subgraph "Binary Scanning"
        A["populate_wdf()"] --> B{"Scan Segments"}
        B -->|".rdata / .data"| C["Search 'mdfLibrary'"]
        C --> D["Get VersionInfo"]
    end

    subgraph "wdf_structs.py Entities"
        D --> E["Wdfs Dictionary"]
        E --> F["WdfStruct Class"]
        F --> G["MinorRevision list"]
    end

    subgraph "IDA Database Manipulation"
        G --> H["add_struct()"]
        H --> I["idc.add_struc('WDFFUNCTIONS')"]
        I --> J["idc.SetType(wdf_func, 'WDFFUNCTIONS *')"]
    end
```
Sources: [DriverBuddyReloaded/wdf.py:80-124](), [DriverBuddyReloaded/wdf_structs.py:8-14]()

## Implementation Details

### Version-to-API Mapping
WDF versions are backward compatible but append new functions to the end of the function table. The plugin handles this by using the `MinorRevision` namedtuple and the `WdfStruct` class.

*   **`MinorRevision`**: Stores a specific `revision` number and the `count` of functions available up to that revision [DriverBuddyReloaded/wdf_structs.py:8]().
*   **`WdfStruct`**: Contains the full `names_list` of functions for a major version and a list of `minors` [DriverBuddyReloaded/wdf_structs.py:10-13]().

When `add_struct(version)` is called, it iterates through the `minors` list in reverse order to find the highest revision that is less than or equal to the driver's minor version [DriverBuddyReloaded/wdf.py:72-73](). It then slices the `names_list` using the `count` from that revision to populate the IDA structure [DriverBuddyReloaded/wdf.py:74-75]().

### Architecture-Specific Handling
The module dynamically adjusts its pointer sizes and IDA constants based on the driver's architecture (x86 vs x64).

| Feature | x86 (32-bit) | x64 (64-bit) | Source |
| :--- | :--- | :--- | :--- |
| **Pointer Size** | 4 bytes | 8 bytes | [wdf.py:47, 50]() |
| **IDA Flag** | `FF_DWORD` | `FF_QWORD` | [wdf.py:46, 49]() |
| **Data Retrieval** | `idaapi.get_32bit` | `idaapi.get_64bit` | [wdf.py:89, 92]() |

### Key Functions

#### `populate_wdf()`
The entry point for WDF analysis. It iterates through common data segments and uses `ida_bytes.bin_search` to find the WDF signature [DriverBuddyReloaded/wdf.py:101-103](). It calculates the address of the `VersionInfo` structure relative to the discovered string [DriverBuddyReloaded/wdf.py:107-112]().

#### `add_struct(version)`
Responsible for IDA type-library manipulation. It checks for an existing `WDFFUNCTIONS` structure, deletes it if present, and creates a new one [DriverBuddyReloaded/wdf.py:54-60](). It then maps the `version.library` and `version.major` to the `Wdfs` dictionary in `wdf_structs.py` to retrieve the correct function names [DriverBuddyReloaded/wdf.py:64-71]().

### Data Flow: Signature to IDA Structure
The following diagram shows the relationship between the `VersionInfo` extracted from the binary and the `Wdfs` dictionary used to build the structure.

**WDF Version Resolution**
```mermaid
graph LR
    subgraph "Binary Data"
        V["VersionInfo"]
        V --> L["library (e.g., KmdfLibrary)"]
        V --> MA["major (e.g., 1)"]
        V --> MI["minor (e.g., 15)"]
    end

    subgraph "wdf_structs.py Data"
        L --> W["Wdfs['KmdfLibrary']"]
        MA --> WS["WdfStruct (kmdf1_major)"]
        WS --> NAMES["names_list"]
        WS --> REV["minors list"]
    end

    subgraph "Structure Builder"
        MI --> FIND["Find highest revision <= minor"]
        FIND --> COUNT["Get revision.count"]
        COUNT --> SLICE["names_list[:count]"]
        SLICE --> IDA["idc.add_struc_member"]
    end
```
Sources: [DriverBuddyReloaded/wdf.py:35-77](), [DriverBuddyReloaded/wdf_structs.py:15-197]()

## Data Structures (wdf_structs.py)

The `wdf_structs.py` file acts as a static database. It contains:
*   **`Wdfs`**: A dictionary mapping library names (e.g., `KmdfLibrary`, `UmdfLibrary`) to major version dictionaries [DriverBuddyReloaded/wdf_structs.py:64-67]().
*   **Function Lists**: Large lists of strings (e.g., `kmdf1_major`) containing the ordered names of WDF APIs [DriverBuddyReloaded/wdf_structs.py:15-197]().
*   **Revision Mapping**: Definitions of how many functions were present in each minor release of the framework.

Sources: [DriverBuddyReloaded/wdf.py:1-124](), [DriverBuddyReloaded/wdf_structs.py:1-197]()

---

# Page: IOCTL Decoding

# IOCTL Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [DriverBuddyReloaded/ioctl_decoder.py](DriverBuddyReloaded/ioctl_decoder.py)

</details>



The **IOCTL Decoding** subsystem is responsible for identifying 32-bit Windows I/O Control (IOCTL) codes within a driver binary and decomposing them into their constituent components. This process is vital for understanding how a user-mode application communicates with the kernel-mode driver and what specific operations are being requested.

The plugin implements two primary phases: **Discovery**, where heuristics scan the binary for potential IOCTL values, and **Decoding**, where the discovered values are mathematically parsed to reveal the Device Type, Function Code, Transfer Method, and Access Rights.

### IOCTL Discovery and Tracking
The discovery process utilizes the `IOCTLTracker` class to maintain a stateful record of discovered codes and their locations in the IDA database [DriverBuddyReloaded.py:120-128](). Discovery is performed through two main strategies:
1.  **Heuristic Scanning**: Identifying common patterns in assembly (like `cmp`, `sub`, or `mov`) that involve values matching the structure of an IOCTL [DriverBuddyReloaded.py:184-194]().
2.  **Flow Analysis**: Scanning basic blocks and flowcharts to identify dispatch logic where IOCTLs are typically branched upon.

For details on the discovery algorithms and mnemonic matching, see [IOCTL Discovery Heuristics](#4.2).

### The Decoding Pipeline
Once a value is identified as a potential IOCTL, it is passed to the `ioctl_decoder` module. This module applies bitwise masks to extract the four standard fields defined by the Windows `CTL_CODE` macro.

| Field | Bit Range | Purpose | Code Entity |
| :--- | :--- | :--- | :--- |
| **Device Type** | 31-16 | Identifies the type of device (e.g., Disk, Network) | `get_ioctl_code()` |
| **Access** | 15-14 | Required access (Read, Write, Any) | `get_access()` |
| **Function** | 13-2 | Driver-specific operation code | `get_function()` |
| **Method** | 1-0 | Memory buffering method (Buffered, Direct, Neither) | `get_method()` |

For details on the bit-field decomposition and constant tables, see [IOCTL Bit-Field Decoder (ioctl_decoder.py)](#4.1).

### Logical Flow: Discovery to Output
The following diagram illustrates how the plugin moves from raw assembly instructions to a decoded IOCTL table.

**IOCTL Processing Workflow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["find_ioctls_dumb() / find_all_ioctls()"] --> B["IOCTLTracker.add_ioctl()"]
        B --> C["ioctl_decoder.py"]
        C --> D["get_ioctl_code()"]
        C --> E["get_method()"]
        C --> F["get_access()"]
        C --> G["get_function()"]
        D & E & F & G --> H["IOCTLTracker.print_table()"]
        H --> I["ioctl_file_name (.txt)"]
    end

    subgraph "Natural Language Space"
        direction TB
        Step1["Scan Assembly for Constants"]
        Step2["Store Address and Value"]
        Step3["Apply CTL_CODE Bitmasks"]
        Step4["Lookup Constants (e.g. METHOD_BUFFERED)"]
        Step5["Generate Report and IDA Comments"]
    end

    A -.-> Step1
    B -.-> Step2
    C -.-> Step3
    H -.-> Step5
```
**Sources:** [DriverBuddyReloaded.py:120-177](), [DriverBuddyReloaded/ioctl_decoder.py:8-181]()

### Data Association Map
This map bridges the mathematical bit-shifting logic to the high-level Windows Driver concepts.

**IOCTL Bitmask Mapping**
```mermaid
graph LR
    subgraph "Instruction Operand"
        VAL["32-bit IOCTL Value"]
    end

    subgraph "ioctl_decoder.py Logic"
        VAL -- "val >> 16" --> DEV["get_ioctl_code()"]
        VAL -- "val >> 14 & 3" --> ACC["get_access()"]
        VAL -- "val >> 2 & 0xFFF" --> FUNC["get_function()"]
        VAL -- "val & 3" --> METH["get_method()"]
    end

    subgraph "Windows Constants"
        DEV --> D_CONST["FILE_DEVICE_DISK (0x07)"]
        ACC --> A_CONST["FILE_READ_ACCESS (0x01)"]
        FUNC --> F_VAL["0x800"]
        METH --> M_CONST["METHOD_BUFFERED (0)"]
    end
```
**Sources:** [DriverBuddyReloaded/ioctl_decoder.py:112-165]()

### Child Pages
*   **[IOCTL Bit-Field Decoder (ioctl_decoder.py)](#4.1)**: Mathematical decomposition of 32-bit codes, `CTL_CODE` macro generation, and the NTSTATUS filter list.
*   **[IOCTL Discovery Heuristics](#4.2)**: Comparison of "Dumb" vs. "FlowChart" discovery strategies and IDA database annotation logic.

**Sources:** [DriverBuddyReloaded.py:120-151](), [DriverBuddyReloaded/ioctl_decoder.py:1-5]()

---

# Page: IOCTL Bit-Field Decoder (ioctl_decoder.py)

# IOCTL Bit-Field Decoder (ioctl_decoder.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/NTSTATUS.py](DriverBuddyReloaded/NTSTATUS.py)
- [DriverBuddyReloaded/ioctl_decoder.py](DriverBuddyReloaded/ioctl_decoder.py)

</details>



The `ioctl_decoder.py` module is a specialized utility designed to decompose 32-bit Windows I/O Control (IOCTL) codes into their constituent bit-field components. This logic is essential for security researchers to understand how a driver handles specific requests, as the bit-fields determine the required access permissions, the data transfer mechanism, and the target device type.

## Overview of IOCTL Structure

A Windows IOCTL code is a 32-bit integer formatted according to the `CTL_CODE` macro. The decoder mathematically extracts the following fields:
*   **Device Type (Bits 31-16):** Identifies the type of device.
*   **Access Check (Bits 15-14):** Specifies the required access (Read, Write, etc.).
*   **Function Code (Bits 13-2):** A driver-specific value identifying the operation.
*   **Transfer Method (Bits 1-0):** Defines how data buffers are passed (Buffered, Direct, etc.).

### Logic Flow of Bit-Field Extraction

The following diagram illustrates how a raw 32-bit value is processed by the functions in `ioctl_decoder.py` to produce human-readable constants.

**IOCTL Decomposition Process**
```mermaid
graph TD
    subgraph "Input"
        RAW["32-bit IOCTL Code"]
    end

    subgraph "ioctl_decoder.py Functions"
        F1["get_ioctl_code()"]
        F2["get_access()"]
        F3["get_function()"]
        F4["get_method()"]
    end

    subgraph "Constants & Tables"
        T1["device_names / custom_devices"]
        T2["access_names"]
        T3["method_names"]
    end

    RAW --> F1
    RAW --> F2
    RAW --> F3
    RAW --> F4

    F1 -- "Shift >> 16 & 0xFFFF" --> T1
    F2 -- "Shift >> 14 & 3" --> T2
    F3 -- "Shift >> 2 & 0xFFF" --> FUNC["Function Integer"]
    F4 -- "Bitwise & 3" --> T3

    T1 --> OUT1["Device Name (e.g., FILE_DEVICE_DISK)"]
    T2 --> OUT2["Access Type (e.g., FILE_ANY_ACCESS)"]
    T3 --> OUT3["Method (e.g., METHOD_BUFFERED)"]
```
**Sources:** [DriverBuddyReloaded/ioctl_decoder.py:8-181]()

## Key Implementation Details

### Device Type Decoding
The `get_ioctl_code()` function handles the extraction of the Device Type field. It maintains a large list of standard Windows device constants (`device_names`) and a supplemental list for newer or specialized types (`custom_devices`).

*   **Standard Lookup:** Indices 0x00 to 0x59 are mapped directly to a list [DriverBuddyReloaded/ioctl_decoder.py:16-101]().
*   **Custom Lookup:** If the value exceeds the standard list, the function iterates through `custom_devices` to find matches like `FILE_DEVICE_NVDIMM` (0x5a) or `FILE_DEVICE_IRCLASS` (0xf60) [DriverBuddyReloaded/ioctl_decoder.py:104-118]().

### Transfer Method and Access
These are the most critical fields for vulnerability research:
*   **`get_method()`**: Extracts the lower 2 bits. These determine if the driver uses `METHOD_BUFFERED`, `METHOD_IN_DIRECT`, `METHOD_OUT_DIRECT`, or `METHOD_NEITHER` [DriverBuddyReloaded/ioctl_decoder.py:124-138](). `METHOD_NEITHER` is often a target for exploit research as it involves raw user-mode addresses.
*   **`get_access()`**: Extracts bits 14 and 15. It identifies if the caller needs `FILE_READ_ACCESS`, `FILE_WRITE_ACCESS`, or both [DriverBuddyReloaded/ioctl_decoder.py:141-155]().

### Macro Generation
The `get_define()` function synthesizes the extracted components back into a C-style `#define` string using the `CTL_CODE` macro format. It uses `idc.ida_nalt.get_root_filename()` to prefix the constant name with the driver's name, facilitating easy copy-pasting into exploit code or headers [DriverBuddyReloaded/ioctl_decoder.py:168-181]().

**Sources:** [DriverBuddyReloaded/ioctl_decoder.py:112-181]()

## False Positive Filtering (NTSTATUS)

When the plugin performs "dumb" discovery (scanning the binary for potential IOCTLs), it often encounters 32-bit constants that are actually `NTSTATUS` error codes rather than IOCTLs. To mitigate this, Driver Buddy Reloaded utilizes a filter list.

**Entity Association: Filtering Logic**
```mermaid
graph LR
    subgraph "Natural Language"
        S1["False Positive"]
        S2["Valid IOCTL"]
    end

    subgraph "Code Entity Space"
        E1["NTSTATUS.py: ntstatus_values"]
        E2["ioctl_decoder.py: get_ioctl_code()"]
        E3["ioctl_decoder.py: get_define()"]
    end

    S1 -- "Filtered By" --> E1
    S2 -- "Processed By" --> E2
    E2 -- "Generates" --> E3
```

The file `NTSTATUS.py` contains an extensive list of hex values (e.g., `0xC0000005` for `STATUS_ACCESS_VIOLATION`) that are known Windows status codes [DriverBuddyReloaded/NTSTATUS.py:3-70](). During the discovery phase, any candidate value found in `ntstatus_values` is discarded to ensure the resulting IOCTL table remains accurate.

**Sources:** [DriverBuddyReloaded/NTSTATUS.py:1-70](), [DriverBuddyReloaded/ioctl_decoder.py:1-4]()

## Summary Table of Bit-Fields

| Field | Bit Range | Function | Typical Values |
| :--- | :--- | :--- | :--- |
| **Device Type** | 31-16 | `get_ioctl_code()` | `FILE_DEVICE_UNKNOWN` (0x22), `FILE_DEVICE_NETWORK` (0x12) |
| **Access** | 15-14 | `get_access()` | `FILE_ANY_ACCESS` (0), `FILE_READ_ACCESS` (1) |
| **Function** | 13-2 | `get_function()` | 0x800 - 0xFFF (Custom ranges) |
| **Method** | 1-0 | `get_method()` | `METHOD_BUFFERED` (0), `METHOD_NEITHER` (3) |

**Sources:** [DriverBuddyReloaded/ioctl_decoder.py:112-165]()

---

# Page: IOCTL Discovery Heuristics

# IOCTL Discovery Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [DriverBuddyReloaded/ioctl_decoder.py](DriverBuddyReloaded/ioctl_decoder.py)

</details>



The IOCTL Discovery Heuristics in Driver Buddy Reloaded are designed to automate the identification of 32-bit I/O Control codes within a driver binary. Because drivers often handle dozens or hundreds of unique IOCTLs, manual identification is tedious. The plugin employs two primary strategies: a high-speed linear text-search (`find_ioctls_dumb`) and a more precise FlowChart-based block scanner (`find_all_ioctls`).

### IOCTL Tracking and Management

The `IOCTLTracker` class serves as the central state manager for discovered codes. It prevents duplicate processing and maintains the relationship between the address where an IOCTL is used and the 32-bit value itself.

*   **`add_ioctl(addr, value)`**: Records a new discovery in `self.ioctl_locs` (a set for uniqueness) and `self.ioctls` (a list for ordered processing) [DriverBuddyReloaded.py:129-139]().
*   **`print_table(ioctls)`**: Iterates through discovered codes, uses the `ioctl_decoder` to extract bit-fields, and writes a formatted report to both the IDA console and a text file [DriverBuddyReloaded.py:151-177]().

**Sources:** [DriverBuddyReloaded.py:120-193]()

---

### Discovery Strategies

#### 1. Linear Text-Search Pipeline (`find_ioctls_dumb`)
This heuristic performs a linear sweep of the entire binary, looking for immediate values that "look like" IOCTLs. It is "dumb" because it does not respect function boundaries or control flow, making it fast but prone to false positives.

*   **Threshold Filter**: It only considers values `>= 0x10000`. This is because standard Windows IOCTLs are structured with the Device Type in the upper 16 bits; values below this threshold are likely simple integers or offsets rather than valid `CTL_CODE` macros [DriverBuddyReloaded/ioctl_decoder.py:193-200]().
*   **Instruction Matching**: It specifically looks for `mov`, `cmp`, or `sub` mnemonics where the second operand is an immediate value matching the threshold [DriverBuddyReloaded/ioctl_decoder.py:205-212]().
*   **Validation**: Every candidate is passed through an NTSTATUS filter to ensure common status codes (which often share the high-bit range) are not misidentified as IOCTLs [DriverBuddyReloaded/ioctl_decoder.py:214-216]().

#### 2. FlowChart-Based Block Scanning (`find_all_ioctls`)
This is a more surgical approach typically invoked on a specific dispatch function or identified IOCTL handler.

*   **Block Iteration**: It utilizes IDA's `FlowChart` API to iterate through every basic block in a function [DriverBuddyReloaded/ioctl_decoder.py:238-242]().
*   **Heuristic Matching**: Within each block, it scans instructions for constants. It prioritizes instructions that compare or manipulate values (like `cmp` or `sub`) which are characteristic of "switch-case" or "if-else" ladders used to route IRPs based on the IOCTL code [DriverBuddyReloaded/ioctl_decoder.py:243-255]().

**Sources:** [DriverBuddyReloaded/ioctl_decoder.py:184-265]()

---

### Data Flow: From Discovery to Database Annotation

The following diagram illustrates how a raw 32-bit value is discovered by the heuristics and subsequently transformed into a C-style macro comment within the IDA database.

**IOCTL Processing Pipeline**

```mermaid
graph TD
    subgraph "Discovery Space"
        A["find_ioctls_dumb() / find_all_ioctls()"] --> B{"Threshold Check (>= 0x10000)"}
        B -- "Yes" --> C["IOCTLTracker.add_ioctl()"]
    end

    subgraph "Code Entity Space (ioctl_decoder.py)"
        C --> D["get_define(ioctl_code)"]
        D --> E["get_function()"]
        D --> F["get_ioctl_code()"]
        D --> G["get_method()"]
        D --> H["get_access()"]
        E & F & G & H --> I["CTL_CODE Macro String"]
    end

    subgraph "IDA Database (idc)"
        I --> J["make_comment(pos, string)"]
        J --> K["idc.set_cmt()"]
    end
```
**Sources:** [DriverBuddyReloaded.py:94-108](), [DriverBuddyReloaded.py:120-139](), [DriverBuddyReloaded/ioctl_decoder.py:168-181](), [DriverBuddyReloaded/ioctl_decoder.py:184-212]()

---

### Heuristic Logic and Mnemonic Matching

The heuristics rely on `idc.get_operand_value` to extract constants from instructions. The logic specifically targets the second operand (index 1), which typically holds the immediate value in x86/x64 assembly [DriverBuddyReloaded.py:110-117]().

| Mnemonic | Role in Discovery | Logic |
| :--- | :--- | :--- |
| `cmp` | Comparison | Identifying the IOCTL code in a dispatch switch-case. |
| `sub` | Subtraction | Often used in optimized jump tables to normalize IOCTL ranges. |
| `mov` | Assignment | Loading an IOCTL code into a register for further processing. |
| `push` | Stack Ops | Passing an IOCTL code as a parameter to another function. |

**Discovery and Annotation Flow**

```mermaid
sequenceDiagram
    participant H as Heuristic (ioctl_decoder.py)
    participant T as IOCTLTracker (DriverBuddyReloaded.py)
    participant D as Decoder (ioctl_decoder.py)
    participant IDA as IDA Database

    H->>H: Scan instructions (cmp, sub, mov)
    H->>H: Filter value >= 0x10000
    H->>T: add_ioctl(addr, value)
    T->>D: get_define(value)
    D->>D: Decompose into Device, Function, Method, Access
    D-->>T: Return #define CTL_CODE(...)
    T->>IDA: make_comment(addr, define_string)
    Note over IDA: Comment appended to instruction
```

**Sources:** [DriverBuddyReloaded.py:94-117](), [DriverBuddyReloaded.py:120-150](), [DriverBuddyReloaded/ioctl_decoder.py:168-181](), [DriverBuddyReloaded/ioctl_decoder.py:205-212]()

### Database Annotation: `make_comment`
When an IOCTL is identified, the plugin doesn't just log it; it enriches the IDA database. The `make_comment` function checks if a comment already exists at the target address. If it does, it appends the new `CTL_CODE` definition to the existing string, ensuring that manual researcher notes are not overwritten [DriverBuddyReloaded.py:94-108]().

**Sources:** [DriverBuddyReloaded.py:94-108](), [DriverBuddyReloaded/ioctl_decoder.py:221-224]()

---

# Page: Vulnerability & Security Scanning

# Vulnerability & Security Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/utils.py](DriverBuddyReloaded/utils.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/c.py](DriverBuddyReloaded/vulnerable_functions_lists/c.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py](DriverBuddyReloaded/vulnerable_functions_lists/winapi.py)

</details>



The Vulnerability and Security Scanning component of Driver Buddy Reloaded provides automated static analysis to identify potential security flaws in Windows drivers. It operates by cross-referencing the driver's function calls and instruction stream against databases of known dangerous patterns, such as insecure C-runtime sinks, risky Windows Kernel APIs, and suspicious CPU instructions.

## Overview of Scanning Logic

The scanning process is orchestrated within `utils.py` and is typically triggered during the main analysis pipeline. The system builds a comprehensive map of all functions within the IDA database—including both internal subroutines and imported symbols—and then filters these against specific signature lists.

### Vulnerability Analysis Pipeline

The following diagram illustrates how `utils.py` orchestrates the scanning of various vulnerability classes:

**Vulnerability Discovery Workflow**
```mermaid
graph TD
    subgraph "Orchestration (utils.py)"
        START["populate_data_structures()"] --> POP_MAP["populate_function_map()"]
        POP_MAP --> OP_SCAN["Opcode Scanning (find_opcodes.py)"]
        OP_SCAN --> C_SCAN["populate_c_map()"]
        C_SCAN --> WIN_SCAN["populate_winapi_map()"]
        WIN_SCAN --> CUST_SCAN["populate_driver_map()"]
    end

    subgraph "Signature Databases"
        C_DB["c_functions (c.py)"]
        WIN_DB["winapi_functions (winapi.py)"]
        OP_DB["opcodes (opcode.py)"]
        CUST_DB["driver_functions (custom.py)"]
    end

    C_SCAN -.-> C_DB
    WIN_SCAN -.-> WIN_DB
    OP_SCAN -.-> OP_DB
    CUST_SCAN -.-> CUST_DB

    subgraph "Reporting"
        XREF["get_xrefs()"]
        LOG["log_file.write()"]
    end

    C_SCAN --> XREF
    WIN_SCAN --> XREF
    CUST_SCAN --> XREF
    XREF --> LOG
```
Sources: [DriverBuddyReloaded/utils.py:125-171](), [DriverBuddyReloaded/utils.py:174-190]()

## Vulnerable Function Flagging

Driver Buddy Reloaded maintains several specialized lists of functions known to be associated with common vulnerability classes like buffer overflows, format string bugs, and improper memory validation.

*   **C-Runtime Sinks**: Focuses on legacy string manipulation (`strcpy`, `strcat`), numeric conversions, and memory operations (`memcpy`, `memmove`) that lack bounds checking. For details, see [Vulnerable Function Signature Lists](#5.1).
*   **Windows Kernel APIs**: Flags dangerous NTOSKRNL exports, including the `IsBad*` family (risky pointer validation), `ProbeFor*` (potential TOCTOU if misused), and various `Rtl`, `Zw`, and `Mm` prefixes. For details, see [Vulnerable Function Signature Lists](#5.1).
*   **Custom Signatures**: A user-extensible list for per-engagement targets. For details, see [Vulnerable Function Signature Lists](#5.1).

The discovery logic uses `idautils.CodeRefsTo` to find every call site (cross-reference) of a flagged function and logs the calling function and address to the analysis report.

Sources: [DriverBuddyReloaded/utils.py:78-108](), [DriverBuddyReloaded/utils.py:174-190](), [DriverBuddyReloaded/vulnerable_functions_lists/c.py:1-268](), [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:1-242]()

## Opcode & Instruction Pattern Scanning

Beyond function calls, the plugin audits the instruction stream for suspicious opcodes that may indicate hardware-level manipulation or exploitation primitives.

### Instruction Auditing Logic

The scanner searches for specific assembly patterns, such as:
*   **Privileged Instructions**: `wrmsr`, `rdmsr` (Model Specific Register access), and `rdpmc`.
*   **Custom Hex Patterns**: The engine supports searching for raw byte sequences or assembly mnemonics.

The `find()` entry point in `find_opcodes.py` can be configured to restrict searches to executable segments (`SEGPERM_EXEC`), reducing false positives from data constants.

**Opcode Scanner Components**
```mermaid
graph LR
    subgraph "find_opcodes.py"
        ENTRY["find()"]
        PARSE["FindInstructions()"]
        SEARCH["ida_bytes.find_bytes()"]
        FILTER["Executable Segment Filter"]
    end

    subgraph "Data Sources"
        OP_LIST["opcodes (opcode.py)"]
        IDA_DB["IDA Database Bytes"]
    end

    ENTRY --> PARSE
    PARSE --> SEARCH
    SEARCH --> FILTER
    OP_LIST --> ENTRY
    IDA_DB --> SEARCH
```
Sources: [DriverBuddyReloaded/utils.py:134-139](), [DriverBuddyReloaded/vulnerable_functions_lists/opcode.py:1-5]()

For a detailed breakdown of the search algorithm and UI integration, see [Opcode & Instruction Pattern Scanner (find_opcodes.py)](#5.2).

## Sub-Pages

| Page | Description |
| :--- | :--- |
| [Vulnerable Function Signature Lists](#5.1) | Detailed documentation of the C, WinAPI, and Custom function databases used for sink discovery. |
| [Opcode & Instruction Pattern Scanner (find_opcodes.py)](#5.2) | Technical details on the assembly/hex search engine and the IDA UI chooser for results. |

---

# Page: Vulnerable Function Signature Lists

# Vulnerable Function Signature Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/vulnerable_functions_lists/__init__.py](DriverBuddyReloaded/vulnerable_functions_lists/__init__.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/c.py](DriverBuddyReloaded/vulnerable_functions_lists/c.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/custom.py](DriverBuddyReloaded/vulnerable_functions_lists/custom.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py](DriverBuddyReloaded/vulnerable_functions_lists/winapi.py)

</details>



The **Vulnerable Function Signature Lists** constitute the knowledge base used by Driver Buddy Reloaded to flag potentially insecure code patterns during static analysis. These lists categorize functions into C standard library sinks, Windows Kernel APIs, and user-defined custom signatures. By identifying these functions, the plugin highlights common attack vectors such as buffer overflows, integer overflows, and improper memory validation.

## Architecture & Data Flow

The signature system is organized as a Python package within the `vulnerable_functions_lists` directory. The data flows from these static lists into the central analysis engine, which cross-references them against the driver's import table and internal function calls.

### Signature Discovery Pipeline
The following diagram illustrates how the signature lists are consumed by the analysis orchestration logic to flag vulnerabilities in the IDA database.

**Signature Matching Logic Flow**
```mermaid
graph TD
    subgraph "Signature Lists [Code Entity Space]"
        C_LIST["c_functions (c.py)"]
        WIN_PREFIX["winapi_function_prefixes (winapi.py)"]
        WIN_EXACT["winapi_functions (winapi.py)"]
        CUSTOM["driver_functions (custom.py)"]
    end

    subgraph "Orchestration (utils.py)"
        POP_C["populate_c_map()"]
        POP_WIN["populate_winapi_map()"]
        POP_DRV["populate_driver_map()"]
    end

    C_LIST --> POP_C
    WIN_PREFIX --> POP_WIN
    WIN_EXACT --> POP_WIN
    CUSTOM --> POP_DRV

    POP_C & POP_WIN & POP_DRV --> FLAG["IDA Pro Function Flagging"]
    FLAG --> OUTPUT["Analysis Log & IDA Comments"]
```
**Sources:** [DriverBuddyReloaded/vulnerable_functions_lists/c.py:2-268](), [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:3-255](), [DriverBuddyReloaded/vulnerable_functions_lists/custom.py:2-2]()

---

## C Library Sinks (`c.py`)

The `c_functions` list contains standard C/C++ functions known to facilitate memory corruption. These are typically flagged because they do not perform bounds checking or rely on null-terminators that can be manipulated by an attacker.

| Category | Key Functions | Security Risk |
| :--- | :--- | :--- |
| **String Copy** | `strcpy`, `strncpy`, `lstrcpy`, `wcscpy` | Buffer overflows; `n` variants may result in non-null termination [DriverBuddyReloaded/vulnerable_functions_lists/c.py:4-43](). |
| **Concatenation** | `strcat`, `strncat`, `wcscat`, `lstrcat` | Buffer overflows during string joining [DriverBuddyReloaded/vulnerable_functions_lists/c.py:46-87](). |
| **Scanning/Input** | `scanf`, `sscanf`, `gets`, `cgets` | Direct user input to buffers without length validation [DriverBuddyReloaded/vulnerable_functions_lists/c.py:123-163](). |
| **Memory Ops** | `memcpy`, `memmove`, `CopyMemory`, `realloc` | Mismanagement of memory sizes; `realloc` may leak sensitive data if old buffers aren't zeroed [DriverBuddyReloaded/vulnerable_functions_lists/c.py:177-207](). |
| **Format Strings** | `sprintf`, `vsprintf`, `snprintf`, `wsprintf` | Format string vulnerabilities if user-controlled data is passed as the format specifier [DriverBuddyReloaded/vulnerable_functions_lists/c.py:211-241](). |
| **Conversions** | `_itoa`, `_ultoa`, `_i64toa` | Failure to distinguish between signed and unsigned types [DriverBuddyReloaded/vulnerable_functions_lists/c.py:110-119](). |

**Sources:** [DriverBuddyReloaded/vulnerable_functions_lists/c.py:1-268]()

---

## Windows Kernel APIs (`winapi.py`)

The Windows API signatures are split into two matching strategies: exact matches and prefix matches. Prefix matching allows the plugin to catch entire families of kernel functions (e.g., all `Rtl` string functions).

### Prefix-Based Signatures
The `winapi_function_prefixes` list identifies kernel subsystems that require careful auditing [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:3]().

*   **`IsBad*`**: Includes `IsBadReadPtr`, `IsBadWritePtr`. These are considered dangerous as they can mask page faults and lead to unstable behavior [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:4-12]().
*   **`Ob*`**: Object Manager functions like `ObReferenceObjectByHandle`. Crucial for auditing handle leaks and object reference counting [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:14-27]().
*   **`ProbeFor*`**: `ProbeForRead` and `ProbeForWrite`. These are essential for drivers handling User-Mode buffers; improper use leads to local privilege escalation [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:28-30]().
*   **`Rtl*`**: Runtime Library functions for memory manipulation (`RtlCopyMemory`), string handling (`RtlInitUnicodeString`), and registry access [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:31-136]().
*   **`Zw*`**: Native system services. Used for file I/O (`ZwCreateFile`) and registry operations (`ZwOpenKey`) [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:137-205]().
*   **`Mm*`**: Memory Manager functions. These can allow arbitrary memory read/write or mapping of physical memory [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:217-253]().

### Exact Match Signatures
The `winapi_functions` list (currently empty by default) is reserved for specific, high-risk APIs that do not fit into broader prefix categories [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:255]().

**Sources:** [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:1-255]()

---

## Custom & Engagement Signatures (`custom.py`)

The `custom.py` file provides a mechanism for security researchers to add driver-specific signatures during an engagement. 

*   **`driver_functions`**: A list of strings representing function names internal to the driver being analyzed or proprietary APIs used by a specific vendor [DriverBuddyReloaded/vulnerable_functions_lists/custom.py:2]().

### Implementation Mapping
The following diagram maps the logical categories to the specific Python lists defined in the codebase.

**Signature Source Mapping**
```mermaid
classDiagram
    class C_Sinks {
        +list c_functions
    }
    class WinAPI_Sinks {
        +list winapi_function_prefixes
        +list winapi_functions
    }
    class Custom_Sinks {
        +list driver_functions
    }

    C_Sinks --|> c_py : defined in
    WinAPI_Sinks --|> winapi_py : defined in
    Custom_Sinks --|> custom_py : defined in

    c_py : DriverBuddyReloaded/vulnerable_functions_lists/c.py
    winapi_py : DriverBuddyReloaded/vulnerable_functions_lists/winapi.py
    custom_py : DriverBuddyReloaded/vulnerable_functions_lists/custom.py
```
**Sources:** [DriverBuddyReloaded/vulnerable_functions_lists/c.py:2](), [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:3](), [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py:255](), [DriverBuddyReloaded/vulnerable_functions_lists/custom.py:2]()

---

## Package Exports (`__init__.py`)

The `__init__.py` file serves as the package initializer for the `vulnerable_functions_lists` directory. While it is currently empty, it allows the lists to be imported into the main analysis modules using standard Python dot notation (e.g., `from vulnerable_functions_lists.c import c_functions`).

**Sources:** [DriverBuddyReloaded/vulnerable_functions_lists/__init__.py:1]()

---

# Page: Opcode & Instruction Pattern Scanner (find_opcodes.py)

# Opcode & Instruction Pattern Scanner (find_opcodes.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/find_opcodes.py](DriverBuddyReloaded/find_opcodes.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/opcode.py](DriverBuddyReloaded/vulnerable_functions_lists/opcode.py)

</details>



The `find_opcodes.py` module provides a specialized utility for locating specific CPU instructions or raw byte patterns within a driver binary. It supports a dual-mode input system where users can provide either assembly mnemonics (which are assembled on-the-fly) or hexadecimal opcode strings. This utility is primarily used by the Driver Buddy Reloaded analysis pipeline to identify low-level hardware interactions that may indicate security vulnerabilities, such as Model Specific Register (MSR) manipulations.

### Implementation Overview

The scanner operates by converting all input (assembly or hex) into a unified byte buffer and then performing a linear search across the database's segments.

#### Core Logic Flow
1.  **Input Parsing**: The `FindInstructions` function splits the input string by semicolons [DriverBuddyReloaded/find_opcodes.py:62-63]().
2.  **Assembly/Hex Conversion**: For each part, it uses a regex `re_opcode` [DriverBuddyReloaded/find_opcodes.py:59]() to determine if the segment is a hex string or assembly. Assembly is processed via `idautils.Assemble` [DriverBuddyReloaded/find_opcodes.py:72]().
3.  **Binary Search**: The resulting bytes are joined into a search string used by `ida_bytes.find_bytes` [DriverBuddyReloaded/find_opcodes.py:92]().
4.  **Metadata Enrichment**: Each hit is wrapped in a `SearchResult` object, which automatically attempts to create an instruction if the address is not already marked as code [DriverBuddyReloaded/find_opcodes.py:137-138]().

### Code Entity Relationship: Search Pipeline

The following diagram illustrates the transformation from a natural language/assembly search query into a filtered list of results within the IDA Pro environment.

**Search Logic and Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Input["find(s='wrmsr; 0F 32')"]
    end

    subgraph "Processing Logic (find_opcodes.py)"
        F["find() Entrypoint"]
        FI["FindInstructions()"]
        RE["re_opcode Regex"]
        ASM["idautils.Assemble()"]
        FB["ida_bytes.find_bytes()"]
    end

    subgraph "Data Entities"
        SR["SearchResult Class"]
        SRC["SearchResultChoose (UI)"]
        OP["opcodes List (vulnerable_functions_lists/opcode.py)"]
    end

    Input --> F
    F --> FI
    FI --> RE
    RE -- "Is Assembly" --> ASM
    RE -- "Is Hex" --> FB
    FB --> SR
    SR -- "Filter SEGPERM_EXEC" --> F
    F -- "Populate" --> SRC
    OP -- "Default Filter" --> SR
```
Sources: [DriverBuddyReloaded/find_opcodes.py:43-102](), [DriverBuddyReloaded/find_opcodes.py:163-183](), [DriverBuddyReloaded/vulnerable_functions_lists/opcode.py:1-7]()

### Key Components

#### 1. find() Entrypoint
The main interface for the scanner. It accepts a log file handler, the search string, and a boolean `x` to restrict results to executable segments [DriverBuddyReloaded/find_opcodes.py:163-171]().
*   **Executable Filtering**: If `x=True`, the function checks the segment permissions of each hit against `ida_segment.SEGPERM_EXEC` [DriverBuddyReloaded/find_opcodes.py:180]().

#### 2. SearchResult Metadata Enrichment
The `SearchResult` class is responsible for resolving the context of a found byte pattern.
*   **Auto-Code Creation**: If the address is not flagged as code, it calls `ida_ua.create_insn(ea)` to force disassembly [DriverBuddyReloaded/find_opcodes.py:137-138]().
*   **Naming**: It attempts to resolve the function name via `ida_funcs.get_func_name` or falls back to the segment name [DriverBuddyReloaded/find_opcodes.py:146-147]().
*   **Logging**: Results are printed to the IDA console and written to the provided `log_file` [DriverBuddyReloaded/find_opcodes.py:153-160]().

#### 3. Default Vulnerable Opcodes
The scanner is often initialized with a default list of sensitive instructions defined in `vulnerable_functions_lists/opcode.py`. These typically include:
| Opcode | Description | Security Impact |
| :--- | :--- | :--- |
| `rdpmc` | Read Performance Monitoring Counters | Potential side-channel leaks |
| `wrmsr` | Write Model Specific Register | Potential for kernel-mode privilege escalation (e.g., LSTAR) |
| `rdmsr` | Read Model Specific Register | Information disclosure of sensitive system registers |

Sources: [DriverBuddyReloaded/vulnerable_functions_lists/opcode.py:1-7](), [DriverBuddyReloaded/find_opcodes.py:151-152]()

### Search Configuration

The module includes a global flag `find_opcode_data` [DriverBuddyReloaded/find_opcodes.py:40]() which controls the strictness of the search.
*   **`find_opcode_data = False` (Default)**: The scanner only reports hits that match the instructions defined in the `opcodes` list [DriverBuddyReloaded/find_opcodes.py:151-156]().
*   **`find_opcode_data = True`**: The scanner reports all matches of the search pattern, regardless of whether they are in the predefined "vulnerable" list. This is useful for general-purpose pattern matching but prone to false positives in data segments [DriverBuddyReloaded/find_opcodes.py:34-40]().

### User Interface: SearchResultChoose
For interactive use, the scanner provides an IDA `Choose` UI [DriverBuddyReloaded/find_opcodes.py:106](). It displays:
*   **Address**: The virtual address of the match [DriverBuddyReloaded/find_opcodes.py:122]().
*   **Function/Segment**: The location context [DriverBuddyReloaded/find_opcodes.py:123]().
*   **Instruction**: The disassembled text at that address [DriverBuddyReloaded/find_opcodes.py:124]().

Double-clicking a line in this UI triggers `ida_kernwin.jumpto(ea)`, navigating the user directly to the found pattern [DriverBuddyReloaded/find_opcodes.py:127-128]().

**Component Interaction Diagram**
```mermaid
sequenceDiagram
    participant U as User/Pipeline
    participant F as find()
    participant FI as FindInstructions()
    participant ID as IDA SDK (ida_bytes)
    participant SR as SearchResult
    participant L as Log File

    U->>F: find("wrmsr", x=True)
    F->>FI: FindInstructions("wrmsr")
    FI->>ID: Assemble("wrmsr")
    ID-->>FI: b'\x0F\x30'
    FI->>ID: find_bytes(bin_str)
    ID-->>FI: [ea1, ea2]
    FI-->>F: (True, [ea1, ea2])
    loop For each EA
        F->>SR: SearchResult(ea)
        SR->>ID: get_func_name(ea)
        SR->>L: write("Found wrmsr in...")
    end
```
Sources: [DriverBuddyReloaded/find_opcodes.py:43-102](), [DriverBuddyReloaded/find_opcodes.py:132-162]()

---

# Page: Metadata Extraction Utilities

# Metadata Extraction Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/device_name_finder.py](DriverBuddyReloaded/device_name_finder.py)
- [DriverBuddyReloaded/dump_pool_tags.py](DriverBuddyReloaded/dump_pool_tags.py)

</details>



The Metadata Extraction Utilities in Driver Buddy Reloaded provide automated methods for identifying environmental and configuration data within a Windows driver binary. These utilities focus on two primary areas: identifying the communication interfaces via device names and extracting memory allocation patterns via pool tags.

By automating the extraction of these strings and constants, the plugin allows researchers to quickly pivot from a raw binary to understanding how the driver identifies itself to the system and how it manages its internal memory pools.

### Utility Modules Overview

The metadata extraction is split into two specialized modules:

1.  **Device Name Finder**: Scans the binary for Unicode strings that follow Windows device naming conventions (e.g., `\Device\` or `\DosDevices\`). This is critical for identifying the IOCTL entry points.
2.  **Pool Tag Extractor**: Identifies calls to kernel memory allocation functions and extracts the four-character "Pool Tag" associated with those allocations, facilitating memory leak and corruption analysis in WinDbg.

#### Metadata Extraction Flow
The following diagram illustrates how the extraction utilities interface with the IDA database and external files.

**Metadata Extraction Architecture**
```mermaid
graph TD
    subgraph "IDA_Database_&_Binary"
        [IDA_Binary_File]
        [Import_Table]
    end

    subgraph "Extraction_Logic"
        [device_name_finder.py]
        [dump_pool_tags.py]
    end

    [IDA_Binary_File] -->|mmap_read| [device_name_finder.py]
    [Import_Table] -->|enum_import_names| [dump_pool_tags.py]

    [device_name_finder.py] -->|regex_match| [Device_Names]
    [dump_pool_tags.py] -->|backwards_heuristic| [Pool_Tags]

    [Device_Names] --> [Analysis_Log]
    [Pool_Tags] --> [pooltags.txt]
```
**Sources:** [DriverBuddyReloaded/device_name_finder.py:58-73](), [DriverBuddyReloaded/dump_pool_tags.py:50-58]()

---

### Device Name Discovery

The `device_name_finder.py` module implements a specialized string extraction pipeline. Unlike standard ASCII string searches, it specifically targets UTF-16 (Unicode) patterns commonly used for `DEVICE_OBJECT` naming. It utilizes a regex-based approach `UNICODE_RE_4` to scan the binary data for valid character sequences [DriverBuddyReloaded/device_name_finder.py:10-11]().

The utility performs the following high-level steps:
*   **Memory Mapping**: Efficiently reads the binary file using `mmap` [DriverBuddyReloaded/device_name_finder.py:67]().
*   **Validation**: Filters out repeated buffers (e.g., padding bytes) using `buf_filled_with()` [DriverBuddyReloaded/device_name_finder.py:18-31]().
*   **Prefix Filtering**: Specifically looks for strings starting with `\Device\` or `\DosDevices\` [DriverBuddyReloaded/device_name_finder.py:71]().
*   **Heuristic Warning**: If only prefixes are found without unique names, the tool warns the user that names may be obfuscated or dynamically generated on the stack [DriverBuddyReloaded/device_name_finder.py:86-90]().

For details, see [Device Name Finder (device_name_finder.py)](#6.1).

---

### Pool Tag Extraction

The `dump_pool_tags.py` module automates the identification of memory allocation tags. These tags are 4-byte constants passed to functions like `ExAllocatePoolWithTag` to categorize kernel memory usage.

**Pool Tag Analysis Logic**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        F["ExAllocatePoolWithTag"]
        C["prev_head()"]
        T["get_operand_value()"]
    end

    subgraph "Logic_Flow"
        [Find_Import] --> F
        F --> [XrefsTo]
        [XrefsTo] --> C
        C -->|Match_Tag_Comment| T
        T --> [Bitwise_Shift_Parsing]
    end
```
**Sources:** [DriverBuddyReloaded/dump_pool_tags.py:12-48]()

The extractor performs a "dirty hack" around IDA's type information by:
*   Locating all imports for common allocation functions (e.g., `ExAllocatePool2`, `ExAllocatePoolWithTag`) [DriverBuddyReloaded/dump_pool_tags.py:12-26]().
*   Walking backward from the call site (up to 10 instructions) to find where the tag constant is loaded [DriverBuddyReloaded/dump_pool_tags.py:35-37]().
*   Parsing the raw operand value into a 4-character string using bitwise shifts [DriverBuddyReloaded/dump_pool_tags.py:40-41]().
*   Formatting the output into a `pooltags.txt` compatible format for use with the Windows Debugger (WinDbg) `!poolused` command [DriverBuddyReloaded/dump_pool_tags.py:61-73]().

For details, see [Pool Tag Extractor (dump_pool_tags.py)](#6.2).

---

# Page: Device Name Finder (device_name_finder.py)

# Device Name Finder (device_name_finder.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/device_name_finder.py](DriverBuddyReloaded/device_name_finder.py)

</details>



The `device_name_finder.py` module is a specialized utility designed to extract potential Windows Device Names from driver binaries. It focuses on identifying Unicode (UTF-16) strings that follow standard kernel-mode naming conventions, such as those prefixed with `\Device\` or `\DosDevices\`. This is a critical step in driver analysis as it identifies the interface through which user-mode applications communicate with the driver.

## Unicode Extraction Pipeline

The extraction process utilizes a regex-based scanning approach to identify UTF-16 strings within the binary data. Unlike standard ASCII searches, this pipeline specifically targets the 2-byte character encoding typical of Windows kernel strings.

### String Identification Logic
The core identification is handled by `extract_unicode_strings()`, which uses a pre-compiled regular expression to find sequences of ASCII-range bytes followed by null bytes [DriverBuddyReloaded/device_name_finder.py:34-56]().

| Component | Description |
| :--- | :--- |
| **`ASCII_BYTE`** | A byte string containing valid printable characters [DriverBuddyReloaded/device_name_finder.py:10-10](). |
| **`UNICODE_RE_4`** | A regex that matches at least 4 occurrences of an ASCII byte followed by `\x00` [DriverBuddyReloaded/device_name_finder.py:11-11](). |
| **`buf_filled_with()`** | A guard function that prevents the scanner from processing large buffers of repeating characters (e.g., padding), which avoids false positives and performance degradation [DriverBuddyReloaded/device_name_finder.py:18-31](). |

### Logic Flow: From Binary to String
The following diagram illustrates how the raw binary data is processed into candidate strings.

**Unicode Extraction Data Flow**
```mermaid
graph TD
    "Binary_Data"["Raw Binary Buffer"] --> "Repeat_Check"["buf_filled_with() Check"]
    "Repeat_Check" -- "Is Padding" --> "Discard"["Discard Buffer"]
    "Repeat_Check" -- "Is Valid" --> "Regex_Scanner"["extract_unicode_strings()"]
    "Regex_Scanner" --> "UTF16_Decode"["decode('utf-16')"]
    "UTF16_Decode" --> "String_Tuple"["String namedtuple (s, offset)"]
    "String_Tuple" --> "Device_Filter"["get_unicode_device_names()"]
```
**Sources:** [DriverBuddyReloaded/device_name_finder.py:15-15](), [DriverBuddyReloaded/device_name_finder.py:18-31](), [DriverBuddyReloaded/device_name_finder.py:34-56](), [DriverBuddyReloaded/device_name_finder.py:58-73]()

## Device Name Filtering

The function `get_unicode_device_names()` orchestrates the file access and filtering. It maps the input file into memory using `mmap` for efficient scanning [DriverBuddyReloaded/device_name_finder.py:66-67]().

1.  **Prefix Matching**: It iterates through all extracted Unicode strings.
2.  **Validation**: It only retains strings that start with `\Device\` or `\DosDevices\` [DriverBuddyReloaded/device_name_finder.py:71-72]().
3.  **Deduplication**: Results are stored in a `set()` to ensure unique device paths are returned [DriverBuddyReloaded/device_name_finder.py:65-73]().

**Sources:** [DriverBuddyReloaded/device_name_finder.py:58-73]()

## Result Classification and Obfuscation Warnings

The `find_unicode_device_name()` function classifies the results and provides feedback to the analyst. It handles several edge cases where the driver might be attempting to hide its device name [DriverBuddyReloaded/device_name_finder.py:76-120]().

### Classification Logic

| Result State | Interpretation | Action |
| :--- | :--- | :--- |
| **No Strings Found** | No Unicode device paths detected [DriverBuddyReloaded/device_name_finder.py:116-120](). | Returns `False`; logs warning about stack-based strings. |
| **Prefix Only** | Only the strings `\Device\` or `\DosDevices\` were found, but no full path [DriverBuddyReloaded/device_name_finder.py:84-96](). | Returns `False`; warns that the name is likely obfuscated. |
| **Full Paths Found** | Specific device names (e.g., `\Device\MyVulnerableDriver`) identified [DriverBuddyReloaded/device_name_finder.py:99-115](). | Returns `True`; logs all discovered names. |

**Sources:** [DriverBuddyReloaded/device_name_finder.py:76-120]()

## Search Entrypoint and Fallbacks

The `search()` function serves as the high-level API for the module [DriverBuddyReloaded/device_name_finder.py:123-136]().

**Search Strategy Interaction**
```mermaid
graph TD
    "search_call"["search(log_file)"] --> "find_unicode"["find_unicode_device_name()"]
    "find_unicode" -- "Success (True)" --> "End"["Analysis Complete"]
    "find_unicode" -- "Failure (False)" --> "FLOSS_Suggestion"["Log FLOSS Fallback Warning"]
    
    subgraph "Code Entities"
    "find_unicode"
    "FLOSS_Suggestion"
    end
```

If `find_unicode_device_name()` returns `False`, the plugin explicitly suggests that the analyst use **FLOSS** (FireEye Labs Obfuscated String Solver). This is because many modern drivers construct device names dynamically on the stack or use simple XOR encryption to evade static string analysis [DriverBuddyReloaded/device_name_finder.py:131-136]().

**Sources:** [DriverBuddyReloaded/device_name_finder.py:123-136]()

---

# Page: Pool Tag Extractor (dump_pool_tags.py)

# Pool Tag Extractor (dump_pool_tags.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/dump_pool_tags.py](DriverBuddyReloaded/dump_pool_tags.py)

</details>



The Pool Tag Extractor is a utility designed to identify and extract kernel pool tags used by a driver for memory allocation. By identifying these tags, reverse engineers can correlate specific memory allocations observed in a debugger (like WinDbg) with the internal functions of the driver that created them. The system operates by scanning for calls to known kernel allocation APIs and then using a backward instruction traversal heuristic to recover the literal tag value.

### Extraction Heuristics and Target APIs

The extraction process begins by identifying cross-references to a specific list of Windows Kernel Executive (`Ex`) allocation and deallocation functions. The script targets the following APIs defined in `funcs`:

| Category | Targeted Functions |
| :--- | :--- |
| **Legacy Allocation** | `ExAllocatePoolWithTag`, `ExAllocatePoolWithTagPriority`, `ExAllocatePoolWithQuotaTag` |
| **Modern Allocation (Win10+)** | `ExAllocatePool2`, `ExAllocatePool3`, `ExAllocatePoolZero`, `ExAllocatePoolPriorityZero`, `ExAllocatePoolUninitialized` |
| **Quota Allocation** | `ExAllocatePoolQuotaZero`, `ExAllocatePoolQuotaUninitialized` |
| **Deallocation** | `ExFreePoolWithTag`, `ExFreePool2` |

Sources: [DriverBuddyReloaded/dump_pool_tags.py:12-26]()

#### The Backward Traversal Mechanism
Because pool tags are often passed as immediate values in assembly (e.g., `push 0x67615420` or `mov edx, 0x67615420`), `dump_pool_tags.py` implements a "dirty hack" heuristic to locate the tag.

1.  **Import Enumeration**: The script iterates through the binary's import modules using `idaapi.enum_import_names` [DriverBuddyReloaded/dump_pool_tags.py:50-57]().
2.  **Xref Analysis**: For every call site (`xref.frm`) to a targeted function, the script enters a search loop [DriverBuddyReloaded/dump_pool_tags.py:32-35]().
3.  **Instruction Back-stepping**: The function `find_pool_tags()` looks back up to 10 instructions (`range(10)`) from the call site using `idc.prev_head()` [DriverBuddyReloaded/dump_pool_tags.py:36-47]().
4.  **Tag Identification**: It searches for an instruction where:
    *   IDA Pro has automatically generated a comment of `'Tag'` [DriverBuddyReloaded/dump_pool_tags.py:37]().
    *   The second operand (index 1) is an immediate value (`o_imm`, type 5) [DriverBuddyReloaded/dump_pool_tags.py:37]().

### Tag Parsing and Data Flow

Once an immediate value is identified as a potential tag, it is processed to convert the raw numeric value into a 4-character ASCII string.

#### Bitwise Shift Logic
Kernel pool tags are stored in little-endian format as 32-bit integers. The script reconstructs the string by shifting the raw value and masking the lowest byte:

```python
# Reconstructing the 4-byte tag from a 32-bit integer
for i in range(3, -1, -1):
    tag += chr((tag_raw >> 8 * i) & 0xFF)
```
Sources: [DriverBuddyReloaded/dump_pool_tags.py:40-41]()

#### Data Flow Diagram: Extraction to Output
The following diagram illustrates how the `find_pool_tags` function orchestrates the discovery and storage of tags.

**Pool Tag Discovery Pipeline**
```mermaid
graph TD
    subgraph "Import Scanning"
        A["idaapi.get_import_module_qty()"] --> B["idaapi.enum_import_names()"]
        B --> C{"Is function in funcs list?"}
    end

    subgraph "Instruction Analysis"
        C -- "Yes" --> D["idautils.XrefsTo(ea)"]
        D --> E["idc.prev_head(call_addr)"]
        E --> F{"Comment == 'Tag' AND OpType == 5?"}
        F -- "No (Repeat up to 10x)" --> E
        F -- "Yes" --> G["idc.get_operand_value()"]
    end

    subgraph "Tag Processing"
        G --> H["Bitwise Shift & Masking"]
        H --> I["tags[tag].add(caller_name)"]
    end

    I --> J["get_all_pooltags()"]
    J --> K["pooltags.txt formatted string"]
```
Sources: [DriverBuddyReloaded/dump_pool_tags.py:6-58](), [DriverBuddyReloaded/dump_pool_tags.py:61-73]()

### WinDbg Integration and Output Formatting

The final output of the utility is managed by `get_all_pooltags()`. This function generates a string compatible with standard `pooltags.txt` formats used by kernel debugging tools.

#### Output Structure
The output follows a specific pattern for each unique tag discovered:
`{TAG} - {DRIVER_NAME} - Called by: {FUNCTION_LIST}`

*   **Tag**: The 4-character ASCII string [DriverBuddyReloaded/dump_pool_tags.py:41]().
*   **Driver Name**: Extracted via `idaapi.get_root_filename()` [DriverBuddyReloaded/dump_pool_tags.py:68]().
*   **Function List**: A comma-separated list of internal driver functions that reference this tag [DriverBuddyReloaded/dump_pool_tags.py:71]().

#### Use Case: Debugging Workflow
This extraction is critical for WinDbg sessions. When a developer runs `!poolfind [Tag]` or `!pool [Address]`, WinDbg identifies the tag. By cross-referencing the `pooltags.txt` generated by Driver Buddy Reloaded, the analyst can immediately identify which internal driver function (the `caller_name`) was responsible for that specific allocation [DriverBuddyReloaded/dump_pool_tags.py:34-45]().

**System Mapping: Code Entities to Debugger Concepts**
```mermaid
graph LR
    subgraph "IDA Pro Space (dump_pool_tags.py)"
        TAG_VAR["tag_raw (Immediate Value)"]
        CALLER["caller_name (Function Name)"]
        FILE["idaapi.get_root_filename()"]
    end

    subgraph "WinDbg / Kernel Space"
        POOL_HDR["Pool Header (Tag Field)"]
        ALLOC["Memory Allocation"]
    end

    TAG_VAR -- "Parsed to ASCII" --> POOL_HDR
    CALLER -- "Identifies Logic" --> ALLOC
    FILE -- "Identifies Owner" --> ALLOC
```
Sources: [DriverBuddyReloaded/dump_pool_tags.py:34-41](), [DriverBuddyReloaded/dump_pool_tags.py:68-72]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded.py](DriverBuddyReloaded.py)
- [DriverBuddyReloaded/NTSTATUS.py](DriverBuddyReloaded/NTSTATUS.py)
- [DriverBuddyReloaded/dump_pool_tags.py](DriverBuddyReloaded/dump_pool_tags.py)
- [DriverBuddyReloaded/find_opcodes.py](DriverBuddyReloaded/find_opcodes.py)
- [DriverBuddyReloaded/ioctl_decoder.py](DriverBuddyReloaded/ioctl_decoder.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/c.py](DriverBuddyReloaded/vulnerable_functions_lists/c.py)
- [DriverBuddyReloaded/vulnerable_functions_lists/winapi.py](DriverBuddyReloaded/vulnerable_functions_lists/winapi.py)
- [DriverBuddyReloaded/wdf.py](DriverBuddyReloaded/wdf.py)
- [DriverBuddyReloaded/wdf_structs.py](DriverBuddyReloaded/wdf_structs.py)
- [DriverBuddyReloaded/wdm.py](DriverBuddyReloaded/wdm.py)
- [README.MD](README.MD)

</details>



This glossary defines the technical terms, Windows kernel concepts, and IDA Pro API references used within the Driver Buddy Reloaded codebase. It serves as a reference for onboarding engineers to understand the implementation details and the domain-specific language of the plugin.

## Windows Kernel Concepts

### I/O Control Code (IOCTL)
A 32-bit numerical value used for communication between user-mode applications and kernel-mode drivers via the `DeviceIoControl` API.
*   **Implementation**: The plugin decomposes these bits into Device Type, Function Code, Transfer Method, and Required Access [DriverBuddyReloaded/ioctl_decoder.py:8-181]().
*   **Structure**:
    *   **Device Type** (Bits 31-16): Identifies the type of device [DriverBuddyReloaded/ioctl_decoder.py:112]().
    *   **Required Access** (Bits 15-14): The type of access a caller must have [DriverBuddyReloaded/ioctl_decoder.py:154]().
    *   **Function Code** (Bits 13-2): A driver-specific number [DriverBuddyReloaded/ioctl_decoder.py:165]().
    *   **Transfer Method** (Bits 1-0): How buffers are passed (Buffered, Direct, Neither) [DriverBuddyReloaded/ioctl_decoder.py:137]().

### DispatchDeviceControl (DDC)
The routine within a WDM driver responsible for handling `IRP_MJ_DEVICE_CONTROL` requests.
*   **Discovery**: The plugin attempts to locate this by looking for offsets `+0E0h` (DDC) and `+0E8h` (Internal DDC) relative to the `DriverObject` [DriverBuddyReloaded/wdm.py:53-72]().
*   **Heuristics**: If direct assignment isn't found, it scans for functions loading the `IO_STACK_LOCATION` at `[rdx+0B8h]` and accessing the IOCTL code at `[reg+18h]` [DriverBuddyReloaded/wdm.py:89-95]().

### WDF (Windows Driver Frameworks)
A set of libraries (KMDF/UMDF) that simplify Windows driver development.
*   **Analysis**: The plugin identifies WDF drivers by searching for the `mdfLibrary` unicode string in data segments [DriverBuddyReloaded/wdf.py:100-105]().
*   **Versioning**: It extracts major/minor versions to map internal function pointers to their respective WDF API names [DriverBuddyReloaded/wdf.py:108-112]().

### Pool Tags
Four-character literals used to track memory allocations in the kernel pool.
*   **Extraction**: The plugin traverses backwards from calls to functions like `ExAllocatePoolWithTag` to find the constant assigned to the tag parameter [DriverBuddyReloaded/dump_pool_tags.py:31-47]().

---

## Codebase Entities

### IOCTLTracker
A state management class used to store discovered IOCTL codes and their locations during a session.
*   **Definition**: `class IOCTLTracker` [DriverBuddyReloaded.py:120-151]().
*   **Usage**: Prevents redundant decoding and manages the collection of data for the final report [DriverBuddyReloaded.py:158-177]().

### UiAction
A wrapper for `idaapi.action_handler_t` that simplifies the registration of context menu items and hotkeys.
*   **Definition**: `class UiAction` [DriverBuddyReloaded.py:24-91]().
*   **Key Methods**: `registerAction()` and `unregisterAction()` [DriverBuddyReloaded.py:47-74]().

### SearchResult
A metadata container for opcode/instruction search hits.
*   **Definition**: `class SearchResult` [DriverBuddyReloaded/find_opcodes.py:132-161]().
*   **Data Flow**: Captures the address (`ea`), the containing function/segment name, and the disassembled text [DriverBuddyReloaded/find_opcodes.py:134-149]().

---

## Technical Mapping Diagrams

### IOCTL Decoding Logic
The following diagram bridges the mathematical bit-shifting logic in `ioctl_decoder.py` to the conceptual components of a Windows IOCTL.

**Title: IOCTL Bitfield Decomposition**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IOCTL Code (32-bit)"]
        B["Device Type"]
        C["Required Access"]
        D["Function Code"]
        E["Transfer Method"]
    end

    subgraph "Code Entity Space (ioctl_decoder.py)"
        F["ioctl_code >> 16 & 0xFFFF"]
        G["(ioctl_code >> 14) & 3"]
        H["(ioctl_code >> 2) & 0xFFF"]
        I["ioctl_code & 3"]
        
        FN_D["get_ioctl_code()"]
        FN_A["get_access()"]
        FN_F["get_function()"]
        FN_M["get_method()"]
    end

    A --> FN_D
    A --> FN_A
    A --> FN_F
    A --> FN_M

    FN_D --> F
    FN_A --> G
    FN_F --> H
    FN_M --> I

    F --> B
    G --> C
    H --> D
    I --> E
```
**Sources**: [DriverBuddyReloaded/ioctl_decoder.py:112](), [DriverBuddyReloaded/ioctl_decoder.py:137](), [DriverBuddyReloaded/ioctl_decoder.py:154](), [DriverBuddyReloaded/ioctl_decoder.py:165]().

### WDM Analysis Flow
This diagram maps the structural identification of the Dispatch routine to the code functions in `wdm.py`.

**Title: WDM Dispatch Discovery Mapping**
```mermaid
graph LR
    subgraph "Kernel Concepts"
        DE["DriverEntry"]
        RDE["Real Driver Entry"]
        DO["DriverObject Struct"]
        DDC_L["DispatchDeviceControl"]
    end

    subgraph "Code Implementation (wdm.py)"
        F1["check_for_fake_driver_entry()"]
        F2["locate_ddc()"]
        F3["define_ddc()"]
        
        OFF1["Offset +0E0h"]
        STR1["import_type(-1, 'IRP')"]
    end

    DE --> F1
    F1 --> RDE
    RDE --> F2
    F2 -- "Scans DO for" --> OFF1
    OFF1 --> DDC_L
    DDC_L --> F3
    F3 -- "Applies" --> STR1
```
**Sources**: [DriverBuddyReloaded/wdm.py:11-40](), [DriverBuddyReloaded/wdm.py:43-72](), [DriverBuddyReloaded/wdm.py:113-123]().

---

## IDA Pro API References

The plugin relies heavily on the Hex-Rays SDK via `idaapi`, `idc`, and `idautils`.

| API Symbol | Usage in Codebase | Reference |
| :--- | :--- | :--- |
| `ida_bytes.bin_search` | Used to find the `mdfLibrary` signature in WDF drivers. | [DriverBuddyReloaded/wdf.py:103]() |
| `idautils.XrefsTo` | Used to find callers of pool allocation functions. | [DriverBuddyReloaded/dump_pool_tags.py:32]() |
| `idc.op_stroff` | Converts an immediate offset to a structure member reference. | [DriverBuddyReloaded/wdm.py:142]() |
| `ida_bytes.find_bytes` | Core of the opcode scanner for finding hex patterns. | [DriverBuddyReloaded/find_opcodes.py:92]() |
| `idc.import_type` | Loads standard Windows kernel structures (IRP, etc.) into IDA. | [DriverBuddyReloaded/wdm.py:121]() |

**Sources**: [DriverBuddyReloaded/wdf.py:103](), [DriverBuddyReloaded/dump_pool_tags.py:32](), [DriverBuddyReloaded/wdm.py:142](), [DriverBuddyReloaded/find_opcodes.py:92](), [DriverBuddyReloaded/wdm.py:121]().