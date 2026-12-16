<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 4 Firmware Injection and Patching · fetched 2026-11-16 -->

# Firmware Injection and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/main.c](src/main.c)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)

</details>



This page provides an overview of the mechanisms Fujihack uses to intercept execution and modify the behavior of the Fujifilm camera firmware at runtime. Because the firmware is stored in read-only memory or signed partitions, Fujihack operates by patching the running image in RAM, redirecting existing function calls to custom handlers, and injecting new tasks into the RTOS scheduler.

## Injection Architecture Overview

Fujihack employs a multi-stage injection strategy. The initial entry point is typically achieved through a firmware update exploit or an auto-executing script (e.g., `AUTO_ACT.SCR`), which loads the `hack.bin` payload into an unused region of RAM. Once resident, the payload must "hook" into the firmware's execution flow to remain active and provide user interactivity.

### Logic Flow and Entity Mapping

The following diagram illustrates how high-level injection concepts map to specific code entities and memory locations defined in the model-specific headers.

**Injection Entity Mapping**
```mermaid
graph TD
    subgraph "Firmware Context"
        F_DEV["MEM_RUN_DEV_MODE (Function)"]
        F_INSTAX["MEM_INSTAX_MENU (Function)"]
        F_PTP["show_photo_properties (PTP Handler)"]
        F_REC["MEM_GET_REC_LIMIT (Video Logic)"]
    end

    subgraph "Fujihack Code Space"
        M_ENTRY["entry() [src/main.c]"]
        M_HIJACK["hijack_menu() [src/main.c]"]
        M_PTP["_ptp_9805_hack [patch/ptp.S]"]
        M_VIDEO["fh_infinite_record_limit() [src/video.c]"]
    end

    M_ENTRY -- "Writes trampoline to" --> F_DEV
    M_ENTRY -- "Writes trampoline to" --> F_INSTAX
    F_DEV -- "Calls" --> M_HIJACK
    F_PTP -- "Redirects to" --> M_PTP
    F_REC -- "Patched by" --> M_VIDEO
```
Sources: [src/main.c:134-158](), [src/main.c:60-115](), [src/patch.h:7-13]()

---

## Entry Points and Menu Hijacking

The primary method for gaining persistent control is the hijacking of UI tasks. Fujihack targets specific menu-related functions to display its own interface.

*   **`entry()`**: The main initialization routine that overwrites `MEM_RUN_DEV_MODE` and `MEM_INSTAX_MENU` with ARM trampolines [src/main.c:134-158]().
*   **`hijack_menu()`**: The main execution loop for the Fujihack UI. It manages the `FujihackState` lifecycle, ensuring initialization occurs only once [src/main.c:60-79]().
*   **Deactivation**: The UI can be exited and the `MEM_RUN_DEV_MODE` patch reverted by pressing `KEY_DISPBACK`, allowing the camera to return to a stock-like state [src/main.c:82-100]().

For details, see [Entry Points and Menu Hijacking](#4.1).

---

## PTP Debugger Patch

For low-level research and remote memory access, Fujihack implements a custom PTP (Picture Transfer Protocol) handler. This allows a host computer connected via USB to read/write RAM and execute arbitrary code.

*   **PTP 0x9805**: A hijacked opcode used for Fujihack commands [src/ff_ptp.h:34-38]().
*   **Assembly Handler**: The `_ptp_9805_hack` routine in `patch/ptp.S` handles the protocol logic, supporting operations like `ZERO`, `WRITE`, `RUN`, and `GET` [src/patch.h:7-13]().
*   **Signature Searching**: Because PTP handler addresses vary between firmware versions, Fujihack uses `bruteForceSearch` and `findFuncHeader` to locate the target hook points dynamically [src/patch.h:10-11]().

For details, see [PTP Debugger Patch](#4.2).

---

## Runtime Patches: Video and Hardware

Beyond UI hijacking, Fujihack applies specific functional patches to bypass manufacturer-imposed limits or repurpose hardware buttons.

| Patch Type | Target Address / Mechanism | Description |
| :--- | :--- | :--- |
| **Video Limit** | `MEM_GET_REC_LIMIT` | Injects a trampoline via `fh_infinite_record_limit()` to return a much higher recording duration [src/main.c:70-70](). |
| **Shutter Remap** | GPIO Polling | `fh_start_remap_shutter()` starts a task to monitor hardware pins (e.g., 0xfff89000) for custom triggers [src/main.c:71-71](). |
| **RAM Dump** | `memory_dump()` | Utility to extract up to 256MB of RAM directly to the SD card for offline analysis [src/util.c:11-37](). |

For details, see [Runtime Patches: Video Limit and Shutter Remap](#4.3).

---

## Assembly Hijack Utilities

To perform these patches safely at runtime, Fujihack includes a suite of utilities for generating ARM machine code instructions on the fly.

**Instruction Generation Flow**
```mermaid
graph LR
    C_CALL["C Code"] -- "target addr" --> H_GEN["src/hijack.c"]
    H_GEN -- "generate_branch()" --> BIN["0xEAXXXXXX"]
    H_GEN -- "generate_call()" --> BIN2["0xEBXXXXXX"]
    H_GEN -- "generate_nop()" --> BIN3["0xE320F000"]
```

*   **`generate_branch/call`**: Calculates relative offsets for ARM B/BL instructions [src/hijack.c:4-12]().
*   **`PATCH32/16/8`**: Macros for direct memory modification [src/hijack.h:7-9]().
*   **`KILLFUNC`**: Quickly disables a firmware function by overwriting the first instruction with `bx lr` (return) [src/hijack.h:12-12]().

For details, see [Assembly Hijack Utilities](#4.4).

Sources: [src/hijack.c:1-27](), [src/hijack.h:1-25]()

---

