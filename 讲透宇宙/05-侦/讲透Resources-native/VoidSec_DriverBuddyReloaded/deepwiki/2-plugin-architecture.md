<!-- source: DeepWiki mcp.deepwiki.com · repo VoidSec/DriverBuddyReloaded · page 2 Plugin Architecture · fetched 2026-11-16 -->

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

