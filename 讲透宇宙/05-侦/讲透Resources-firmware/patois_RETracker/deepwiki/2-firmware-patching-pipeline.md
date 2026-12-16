<!-- source: DeepWiki mcp.deepwiki.com · repo patois/RETracker · page 2 Firmware Patching Pipeline · fetched 2026-11-16 -->

# Firmware Patching Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwtool.py](fwtool.py)
- [tracker/firmware.py](tracker/firmware.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how stock Polyend Tracker firmware files (`.ptf`, which are formatted as IntelHex files) are processed, unpacked, patched, and repacked by RETracker [fwtool.py:1-115](). The firmware patching pipeline is responsible for injecting custom ARM/Thumb assembly payloads—specifically replacing the unused USB RAWHID handler—to enable live debugging, memory read/write, and dynamic polyp execution [tracker/firmware.py:1-305]().

As a parent page, this section introduces the core components of the pipeline. Detailed technical walkthroughs are delegated to the child pages:
- For CLI operations, modes, and IntelHex manipulation, see [fwtool.py CLI](#2.1).
- For data structures, MD5 registry lookups, and version symbols, see [Patch Definitions (tracker/firmware.py)](#2.2).
- For the injected Thumb assembly command dispatcher and opcodes (`0xf1`-`0xfb`), see [The handle_raw_hid Payload](#2.3).

---

## Overview of Firmware Transformation

The RETracker firmware pipeline transforms stock Polyend Tracker firmware binaries into feature-rich, debuggable custom firmware. The process relies on identifying the specific firmware version via an MD5 checksum [fwtool.py:37-38](), matching it against a registry of known patches [tracker/firmware.py](), assembling custom Thumb code snippets using `tools.asm` [fwtool.py:63-68](), and writing the modified IntelHex file [fwtool.py:81]().

```mermaid
graph TD
    A["StockFirmwarePTF"] -->|"--unpack / IntelHex"| B["BinaryBlob"]
    C["fwtool.py CLI"] -->|"--build"| D["MD5Checksum"]
    D --> E["firmware.py FIRMWARE_PATCHES"]
    E --> F["Patch DataModel"]
    F --> G["tools.asm Assembler"]
    G --> H["IntelHex.puts"]
    H --> I["PatchedFirmwarePTF"]

    sub:Pipeline["Firmware Patching Pipeline"]
    style sub:Pipeline fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `fwtool.py:1-115()`, `tracker/firmware.py:1-305()`

---

## 1. fwtool.py CLI

The `fwtool.py` script serves as the command-line interface for managing firmware transformations [fwtool.py:85-112](). It supports three primary modes: unpacking `.ptf` files to raw binary blobs (`--unpack`), packing raw binaries back into IntelHex format (`--pack`), and building custom patched firmware (`--build`) [fwtool.py:91-102](). 

During the build phase, `fwtool.py` computes an MD5 hash of the input file, queries the patch registry, interactively prompts the user to confirm each patch, assembles the code using `tools.asm`, and patches the IntelHex structure in memory before writing out the final output file [fwtool.py:31-83]().

For details, see [fwtool.py CLI](#2.1).

*Sources:* `fwtool.py:1-115()`

---

## 2. Patch Definitions (`tracker/firmware.py`)

Firmware patches are managed centrally inside `tracker/firmware.py` through structured data classes (`Patch` and `PatchLoc`) and keyed by the MD5 hash of the stock firmware binary [tracker/firmware.py]() [fwtool.py:37-39](). Each `Patch` definition contains metadata (such as a description) and a list of `PatchLoc` objects that specify target memory addresses, symbol resolution tables, and Thumb-mode assembly source strings [fwtool.py:62-68]().

This registry also defines version-packing conventions and custom modifications such as alternative color schemes and the core `handle_raw_hid` replacement routine [tracker/firmware.py]().

For details, see [Patch Definitions (tracker/firmware.py)](#2.2).

*Sources:* `tracker/firmware.py:1-305()`, `fwtool.py:62-68()`

---

## 3. The `handle_raw_hid` Payload

The central payload injected by the firmware patching pipeline is `handle_raw_hid`, an ARM Thumb assembly routine designed to replace the stock device's unused USB RAWHID input handler [tracker/firmware.py:4-27]() [fwtool.py](). Once injected and executed by the device runtime, it initializes a USB HID read buffer and routes incoming control packets through an opcode command dispatcher [tracker/firmware.py:10-92]().

The dispatcher supports a robust set of operational opcodes ranging from `0xf1` to `0xfb`—enabling memory inspection (`handle_readmem_cmd`), memory modification (`handle_writemem_cmd`), version querying (`handle_getver_cmd`), SD card file creation and writing (`handle_sdwrite_cmd`), arbitrary code execution (`handle_exec_cmd`), and interactive debugging breakpoints (`handle_brk_cmd`) [tracker/firmware.py:33-282]().

For details, see [The handle_raw_hid Payload](#2.3).

*Sources:* `tracker/firmware.py:1-305()`

---

