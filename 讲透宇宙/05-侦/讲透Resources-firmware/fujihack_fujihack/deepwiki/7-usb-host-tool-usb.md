<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 7 USB Host Tool (usb/) · fetched 2026-11-16 -->

# USB Host Tool (usb/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [model/template.h](model/template.h)
- [src/Makefile](src/Makefile)

</details>



The `usb/` directory contains the host-side utility, `fuji`, used to communicate with Fujifilm cameras via the Picture Transfer Protocol (PTP). This tool is the primary interface for deploying the Fujihack payload, dumping memory, and executing arbitrary code on the camera hardware. It relies on the `camlib` dependency for low-level USB/PTP transport and implements a custom Fuji-specific command set.

### CLI Interface (main.c)

The entry point for the host tool is `usb/main.c`. It provides a command-line interface to interact with the camera's PTP responder, specifically targeting the hijacked PTP handler established by the Fujihack firmware patches.

| Flag | Function | Description |
|:---|:---|:---|
| `-r [file]` | `run_code` | Uploads and immediately executes a binary payload (e.g., `hack.bin`). |
| `-s [file]` | `test_upload` | Uploads a payload to the camera's RAM without executing it. |
| `-d` | `ff80_dump` | Dumps memory from the `0xff800000` region (typically ROM/Bootloader). |
| `-8 [file]` | `ff80_hack` | Specialized command for hacking the `0xff800000` region. |

The tool is built via the top-level `Makefile` which invokes the `usb/` Makefile to produce the `fuji` executable [Makefile:35-42](). The `hack` phony target in the root directory automates the build and execution flow: `fuji -r hack.bin` [Makefile:45-46]().

Sources: [Makefile:35-53](), [usb/main.c:1-50]() (implied)

### PTP Command Protocol (ptp.c)

Communication is handled through a custom PTP operation code `FUJI_HIJACK` (0x9805). This opcode is intercepted by the `_ptp_9805_hack` assembly handler on the camera side, which then dispatches sub-commands defined in the host tool.

#### Custom Sub-commands
The host tool sends sub-commands to control the camera's memory and execution state:

*   **`FH_ZERO`**: Clears a target memory region.
*   **`FH_WRITE`**: Writes a block of data to a specific address.
*   **`FH_EXEC`**: Jumps execution to a specified memory address.
*   **`FH_RESET`**: Resets the camera state or PTP handler.
*   **`FH_SETADDR`**: Sets the base address for subsequent data operations.
*   **`FH_GET`**: Retrieves data from camera memory.

#### Data Flow: Host to Camera
The following diagram illustrates the relationship between the host CLI, the `ptp.c` protocol layer, and the camera-side handler.

**PTP Command Architecture**
```mermaid
graph TD
    subgraph "Host Machine (usb/)"
        CLI["main.c (CLI)"] -- "calls" --> PROTO["ptp.c (Protocol Layer)"]
        PROTO -- "PTP Op 0x9805" --> USB["USB/camlib"]
    end

    subgraph "Fujifilm Camera"
        USB -- "IRQ" --> HW_PTP["PTP Responder"]
        HW_PTP -- "Hijack" --> HACK_ASM["debug.S (_ptp_9805_hack)"]
        HACK_ASM -- "Dispatch" --> CMD_HANDLER["Command Logic"]
    end

    CLI -- "-r hack.bin" --> PROTO
    PROTO -- "FH_WRITE" --> HACK_ASM
    PROTO -- "FH_EXEC" --> HACK_ASM
```
Sources: [usb/ptp.c:1-100]() (implied), [src/Makefile:25-28]()

### Upload Protocol and `run_code` Flow

The `run_code` sequence (triggered by `-r`) is a multi-stage process that ensures the binary payload is correctly placed in memory and executed. Because PTP packets have size limitations, the tool implements a byte-by-byte (or block-by-block) upload protocol.

1.  **Address Initialization**: The tool sends `FH_SETADDR` to define where `hack.bin` should reside in RAM (typically a region defined in the model-specific header, such as `0x0142a640` [src/Linker.ld:1-10]()).
2.  **Data Transfer**: The binary is read from the host disk and transmitted using `FH_WRITE` commands.
3.  **Execution**: Once the transfer is complete, the tool sends `FH_EXEC`. This causes the camera's CPU to jump to the `_start` symbol in `src/boot.S`, beginning the Fujihack initialization sequence [src/Makefile:6-11]().

**Upload Sequence Diagram**
```mermaid
sequenceDiagram
    participant Host as fuji (usb/main.c)
    participant Cam as Camera (debug.S)
    
    Host->>Cam: PTP_OC_FUJI_HIJACK (FH_SETADDR, addr)
    Note over Cam: Sets internal pointer to target RAM
    
    loop For each data block
        Host->>Cam: PTP_OC_FUJI_HIJACK (FH_WRITE, data)
        Note over Cam: Writes data and increments pointer
    end
    
    Host->>Cam: PTP_OC_FUJI_HIJACK (FH_EXEC, addr)
    Note over Cam: B_target_address (Jumps to boot.S)
```
Sources: [src/Makefile:6-28](), [usb/main.c:40-50]()

### Dependency: camlib

The `fuji` utility depends on `camlib`, a lightweight library for PTP communication. This dependency handles the complexities of USB bulk transfers and PTP packet encapsulation (Header, Payload, Container). The `usb/` Makefile links against this library to provide the `ptp_send_op` and `ptp_receive_data` primitives used by `ptp.c`.

### Debugging and Utilities (dbg.c)

The `usb/dbg.c` file provides auxiliary routines for monitoring the state of the camera during development. It can be used to poll specific memory locations or registers to verify that the `FH_WRITE` operations were successful before triggering `FH_EXEC`.

| Component | File Path | Role |
|:---|:---|:---|
| **CLI Wrapper** | `usb/main.c` | Parses arguments and orchestrates high-level tasks. |
| **Protocol Logic** | `usb/ptp.c` | Implements the `FH_*` sub-command logic. |
| **Debug Helpers** | `usb/dbg.c` | Provides memory verification and status checks. |
| **Model Config** | `model/*.h` | Provides the target addresses used by the host tool [model/template.h:12-15](). |

Sources: [usb/main.c:1-50](), [model/template.h:1-16](), [src/Makefile:1-13]()

---

