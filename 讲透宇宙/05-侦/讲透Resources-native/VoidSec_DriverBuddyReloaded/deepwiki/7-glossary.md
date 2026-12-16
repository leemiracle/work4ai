<!-- source: DeepWiki mcp.deepwiki.com · repo VoidSec/DriverBuddyReloaded · page 7 Glossary · fetched 2026-11-16 -->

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