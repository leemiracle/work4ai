<!-- source: DeepWiki mcp.deepwiki.com · repo VoidSec/DriverBuddyReloaded · page 4 IOCTL Decoding · fetched 2026-11-16 -->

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

