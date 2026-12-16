<!-- source: DeepWiki mcp.deepwiki.com · repo patois/RETracker · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tracker/firmware.py](tracker/firmware.py)
- [tracker/tracker.py](tracker/tracker.py)

</details>



## Purpose and Scope
This section provides precise definitions of codebase-specific terms, architectural concepts, data structures, and protocol opcodes used throughout the `RETracker` framework. Each term includes code pointers to relevant implementation files and functions to bridge natural language descriptions with concrete code entities.

---

## Architectural Definitions & Core Concepts

### ptf
The `ptf` format refers to the Polyend Tracker Firmware file container (`.ptf`) used for firmware updates. Internally, these files package IntelHex-formatted data which is unpacked by `fwtool.py` for patching and repacked prior to flashing [README.md:44-45]().

### IntelHex
A file format representing machine code in hexadecimal ASCII text. `RETracker` parses IntelHex firmware images using external libraries during the unpacking and packing phases handled by `fwtool.py` [README.md:85-88]().

### RAWHID
The USB Raw HID interface on the Polyend Tracker. RETracker repurposes this previously unused endpoint interface (Interface 3, Endpoint IN/OUT) to establish a bidirectional communication channel between a host computer and the device [README.md:5](), [tracker/tracker.py:10-44]().

### Teensy 3.6
The underlying hardware architecture and microcontroller class (MK66FX / ARM Cortex-M4) that informs the memory layout, instruction set conventions, and execution environment of the Polyend Tracker target [README.md:1-82]().

### emergency update
A built-in hardware recovery procedure documented by Polyend and invoked when a firmware flash fails or corrupts. RETracker relies on this mechanism as a safety net during experimental patching [README.md:76-78]().

```mermaid
graph TD
    subg1["NaturalLanguageSpace"]
    PTF["ptf firmware container"] --> IntelHex["IntelHex ASCII format"]
    IntelHex --> RAWHID["RAWHID USB endpoint"]
    RAWHID --> HW["Teensy 3.6 / MK66FX"]
    HW --> Recovery["emergency update procedure"]

    subg2["CodeEntitySpace"]
    FwTool["fwtool.py"] --> TrackerPy["tracker/tracker.py"]
    TrackerPy --> USBClaim["usb.util.claim_interface(dev, 3)"]

    PTF -.-> FwTool
    RAWHID -.-> TrackerPy
    USBClaim -.-> HW
```
*Sources: [README.md:44-78](), [tracker/tracker.py:10-44]()*, Sources for diagram

---

## Firmware Patching & Protocol Opcodes

### patch
A data structure and modification definition applied to the stock firmware binary. Patches locate specific offsets in the firmware binary and inject custom ARM/Thumb assembly such as `handle_raw_hid` [README.md:5](), [tracker/firmware.py:4-27]().

### PatchLoc
A helper class or mapping structure used within `tracker/firmware.py` to define exact target addresses and byte replacements when modifying binary firmware images [tracker/firmware.py:1-459]().

### opcodes 0xf1-0xfb
The custom command opcodes processed by the injected USB HID command dispatcher (`handle_cmd`). They govern operations including memory reading (`0xf1`), memory writing (`0xf2`), version checking (`0xf3`), file transfer (`0xf5`/`0xf6`), code execution (`0xf8`), breaking execution (`0xfa`), and continuing (`0xfb`) [tracker/firmware.py:33-92]().

```mermaid
graph TD
    subg1["NaturalLanguageSpace"]
    Cmds["opcodes 0xf1-0xfb"] --> BreakCont["brk/cont execution control"]
    BreakCont --> PatchDesc["patch definitions"]
    PatchDesc --> LocMap["PatchLoc address mapping"]

    subg2["CodeEntitySpace"]
    HandleCmd["handle_cmd()"] --> HandleBrk["handle_brk_cmd()"]
    HandleBrk --> FirmwarePy["tracker/firmware.py"]
    FirmwarePy --> PatchRegistry["FIRMWARE_PATCHES"]

    Cmds -.-> HandleCmd
    BreakCont -.-> HandleBrk
    PatchDesc -.-> FirmwarePy
    LocMap -.-> PatchRegistry
```
*Sources: [tracker/firmware.py:33-132]()*, Sources for diagram

### brk / cont
Break (`0xfa`) and Continue (`0xfb`) control flow commands. When a break command is issued, the Tracker enters an interactive loop awaiting further host instructions or continuation commands, enabling primitive debugging [tracker/firmware.py:96-132](), [tracker/tracker.py:141-152]().

### hid_data
The pointer reference to the incoming USB HID buffer (`r0` or structure offset) passed into command handlers like `handle_exec_cmd`, containing command parameters and payload data [tracker/firmware.py:179-209]().

### DST_ADDR
The destination address variable or register reference (`r0`) used during memory write, patching, and file transfer routines to specify where payload bytes are written in the Tracker's RAM [tracker/firmware.py:285-305]().

---

## Host Runtime, Tools, and Dynamic Modules

### ti
Shorthand for Tracker Instance or target instance parameter passed to polyp factories (e.g., `get_polyp(ti)`), providing access to host-side communication methods [tracker/memory.py:1-10]().

### thumbmode
The execution state of ARM Cortex-M processors determined by bit 0 of target addresses. The disassembler and execution tools inspect this bit to correctly decode instructions as Thumb-2 code [tools/asm.py:1-49]().

### polyp
A dynamic code module (plugin) — position-independent assembly code assembled on the host, transferred to Tracker RAM via USB, and executed on the fly [README.md:20](), [tracker/memory.py:1-10]().

### polypargs
Optional command-line arguments passed from `retracker.py` (`--polypargs`) to configure or parameterize loaded polyp plugins during execution [README.md:111-112]().

### symbol resolver
A Keystone-based assembly utility in `tools/asm.py` that resolves symbolic labels to absolute memory addresses during the on-the-fly compilation of polyps [tools/asm.py:1-49]().

### chunking
The mechanism by which large memory reads, writes, and file transfers are segmented into fixed-size USB packet chunks (typically `0x34` to `0x3c` bytes per `0x40`-byte HID report) to conform to USB HID transfer limits [tracker/tracker.py:46-133]().

### pads_struct
A symbol referencing the memory structure managing the Polyend Tracker's hardware grid pads in display or control polyps [tracker/pads.py:1-100]().

### set_pad
A firmware function symbol injected or called by pad control polyps (`PadsDemo`, `Scroller`) to update individual pad LED states or colors [tracker/pads.py:1-100](), [tracker/scroller.py:1-100]().