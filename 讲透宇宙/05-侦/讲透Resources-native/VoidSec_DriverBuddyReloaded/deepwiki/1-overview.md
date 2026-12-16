<!-- source: DeepWiki mcp.deepwiki.com · repo VoidSec/DriverBuddyReloaded · page 1 Overview · fetched 2026-11-16 -->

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

