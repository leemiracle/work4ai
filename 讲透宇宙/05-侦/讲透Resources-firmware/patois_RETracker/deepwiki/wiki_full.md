# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rsrc/retracker.png](rsrc/retracker.png)

</details>



`RETracker` is a reverse-engineering framework for the Polyend Tracker written in Python [README.md:3-3]. It relies on unofficial firmware patches that replace the device's stock, unused USB RAWHID handler with a custom communication interface [README.md:4-5]. This custom USB handler enables several advanced capabilities controlled from a host computer via USB, including memory reading and writing, remote code execution, and a functional unidirectional file transfer to the Tracker's SD card [README.md:9-18].

Sources: [README.md:3-18]()

## Architecture Overview

The RETracker framework is structured around a firmware patching pipeline, a host-side command-line interface, core communication and memory management modules, dynamic payload plugins (polyps), and assembler/disassembler utilities. 

```mermaid
graph TD
    subgraph "Host Tools & CLI"
        A[fwtool.py]
        B[retracker.py]
    end
    subgraph "Core Packages"
        C[tracker/firmware.py]
        D[tracker/memory.py]
        E[tools/asm.py]
    end
    subgraph "Dynamic Modules"
        F[polyp/pads.py]
        G[polyp/scroller.py]
        H[polyp/screen.py]
    end
    A -->|patches IntelHex| C
    B -->|controls USB transport| D
    B -->|uses assembly tools| E
    D -->|loads and executes| F
    D -->|loads and executes| G
    D -->|loads and executes| H
```
*Diagram 1: RETracker Architecture Map linking host utilities, core package modules, and dynamic polyp plugins.*

Sources: [README.md:31-46](), [README.md:85-117](), [README.md:120-120]()

### Component Breakdown
- **`fwtool.py`**: Unpacks, patches, and repacks Polyend Tracker `.ptf` firmware images encoded in IntelHex format [README.md:35-46], [README.md:85-88].
- **`retracker.py`**: The primary host-side CLI workhorse that handles argument parsing, USB connection routing, memory dumps, disassembly, and polyp execution [README.md:91-117].
- **`tracker/`**: Core Python package containing firmware patching definitions (`firmware.py`) [README.md:87], memory interaction logic, and the USB transport class.
- **`tools/`**: Utility modules such as `tools/asm.py`, which integrates `keystone` and `capstone` for assembly and disassembly operations [README.md:107-110].
- **`polyp/`**: A collection of dynamic, position-independent code modules (polyps) like `pads.py`, `scroller.py`, and `screen.py` that can be assembled on the host and executed in the Tracker's RAM [README.md:20-20], [README.md:109-110].

Sources: [README.md:35-46](), [README.md:85-117](), [README.md:107-110]()

## Child Pages and Further Reading

This documentation is structured hierarchically. For low-level specifications, hardware details, and initial setup instructions, please consult the child pages:

- **[Getting Started and Dependencies](#1.1)** — Covers the complete installation guide, required Python 3 dependencies (`pyusb`, `keystone`, `capstone`, `intelhex`), firmware flashing procedures via the SD card, the emergency update recovery process, and safety caveats [README.md:27-80].
- **[Target Hardware and Memory Map](#1.2)** — Details the underlying MK66FX / Teensy 3.6-like ARM Cortex-M hardware target, ARM versus Thumb instruction set conventions, known RAM scratchpads (`0x70100000`), device structure offsets (`0x2000xxxx`), and firmware symbol addresses.

Sources: [README.md:27-80]()

---

# Page: Getting Started and Dependencies

# Getting Started and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEPENDENCIES.md](DEPENDENCIES.md)
- [README.md](README.md)
- [rsrc/teensyduino.jpg](rsrc/teensyduino.jpg)

</details>



## Purpose and Scope
This page details the initial setup requirements for the `RETracker` framework. It covers the necessary Python 3 environment dependencies, the invocation of `fwtool.py` to generate a patched Polyend Tracker firmware image, deployment procedures to the device's SD card, flashing instructions, and crucial safety precautions including the emergency update procedure.

Sources: `[README.md:1-80]`, `[DEPENDENCIES.md:1-8]`

---

## Python 3 Environment and Dependencies
Before utilizing `RETracker`, a Python 3 environment must be configured with specific third-party libraries. These packages handle binary manipulation, USB communication, and instruction encoding/decoding.

The required dependencies can be installed via `pip` as specified in `[DEPENDENCIES.md:1-8]`:

```bash
pip install capstone
pip install keystone-engine
pip install pyusb
pip install intelhex
pip install simple-hexdump
```

### Dependency Roles
| Package | Primary Role in RETracker |
| :--- | :--- |
| `capstone` | Disassembly engine for ARM and Thumb machine code on the host (`[README.md:107-108]()`) |
| `keystone-engine` | Assembler engine used by polyps and tool modules to compile assembly into raw bytes (`[README.md:109-110]()`) |
| `pyusb` | USB host communication layer interfacing with the custom RAWHID handler (`[README.md:5-9]()`) |
| `intelhex` | Parsing, modifying, and generating IntelHex format `.ptf` firmware files (`[README.md:85-88]()`) |
| `simple-hexdump` | Formatting memory contents during hex-dump operations (`[README.md:105-106]()`) |

Sources: `[DEPENDENCIES.md:1-8]`, `[README.md:3-9], [README.md:85-88]`

---

## Building Patched Firmware
The stock Polyend Tracker firmware ships in IntelHex format with a `.ptf` extension (`[README.md:85-88]()`). To inject the custom RAWHID USB payload, `fwtool.py` must be executed in build mode (`-b`) on an input firmware binary (e.g., version 1.5.0) (`[README.md:31-59]()`).

### Firmware Build CLI Usage
```bash
python fwtool.py -b PolyendTracker_1.5.0.ptf PolyendTracker_1.5.0_retracker.ptf
```

### Execution Flow
1. `fwtool.py` reads the input `.ptf` file using the `intelhex` library (`[README.md:85-88]()`).
2. It computes the MD5 checksum of the binary to identify matching patch definitions in `[tracker/firmware.py]()` (`[README.md:51-52]()`).
3. It decodes the IntelHex structure into a raw binary image, applies the assembly patches, and exports the patched file (`[README.md:53-58]()`).

```mermaid
graph TD
    A["StockPtffile: PolyendTracker_1.5.0.ptf"] -->| "Run fwtool.py -b" | B["fwtool.py"]
    B --> C["intelhexParser"]
    C --> D["MD5ChecksumLookup: tracker/firmware.py"]
    D --> E["PatchInjection: RAWHIDPayload"]
    E --> F["PatchedPtffile: PolyendTracker_1.5.0_retracker.ptf"]

    sub: "Code Space"
    B -.-> B_Code["fwtool.py"]
    C -.-> C_Code["intelhex"]
    D -.-> D_Code["tracker/firmware.py"]
    E -.-> E_Code["fwtool.py"]
```
Sources: `[README.md:31-59]`, `[README.md:85-88]`

---

## SD Card Deployment and Flashing
Once `fwtool.py` generates the patched firmware file, it must be deployed to the Polyend Tracker hardware.

1. Copy `PolyendTracker_1.5.0_retracker.ptf` to the `/firmware/` directory located at the root of the Tracker's SD card (`[README.md:60-61]()`).
   > **Note:** The filename must begin with `PolyendTracker_` and end with `.ptf` for the device to recognize it (`[README.md:61]()`).
2. Insert the SD card back into the Polyend Tracker.
3. Power on the device and navigate to the firmware update menu (`[README.md:64-69]()`):
   * Press the `config` button (`[README.md:65]()`).
   * Open the `Firmware` menu (`[README.md:66]()`).
   * Enter the `Firmware update` submenu (`[README.md:67]()`).
   * Select the patched firmware file (`[README.md:68]()`).

Sources: `[README.md:60-69]`

---

## Emergency Update Procedure and Safety Caveats

### UI Behavior Warning
When flashing a patched firmware created by `fwtool.py`, the device user interface may exhibit minor anomalies during the update process (`[README.md:70-75]()`). This is attributed to structural differences in the IntelHex output generated by `intelhex` compared to factory-compiled binaries (`[README.md:72-73]()`). Users must wait patiently for the progress sequence to complete and the device to automatically reboot (`[README.md:75]()`).

### Emergency Update Fallback
If an interruption occurs during flashing, the Polyend Tracker provides a hardware-level recovery mechanism. 
* Refer to the official Polyend Tracker user manual for instructions on triggering the **Emergency Update Procedure** (`[README.md:76-78]()`). 
* Development testing shows that recovery from interrupted flashing states via the emergency procedure is robust (`[README.md:77-78]()`).

### Safety Caveats
* **Backup Recommended:** Always back up the contents of the SD card (projects, user samples, configurations) to a host computer before applying `RETracker` firmware (`[README.md:78-80]()`).

```mermaid
graph TD
    A["DeviceBootorFlashStart"] --> B{"FlashingSuccessful?"}
    B -- "Yes" --> C["NormalReboot: RETrackerActive"]
    B -- "No / Interrupted" --> D["UIAnomalyOrLockup"]
    D --> E["TriggerEmergencyUpdateMode: UserManual"]
    E --> F["FlashStockOrPatchedBackupPtffile"]
    F --> C

    sub: "Operational Space"
    C -.-> C_Code["retracker.py"]
    E -.-> E_Code["README.md"]
```
Sources: `[README.md:70-80]`

---

# Page: Target Hardware and Memory Map

# Target Hardware and Memory Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rsrc/wiki/testingprocedure.png](rsrc/wiki/testingprocedure.png)
- [rsrc/wiki/tracker_code.png](rsrc/wiki/tracker_code.png)
- [tracker/firmware.py](tracker/firmware.py)

</details>



## Purpose and Scope
This page documents the underlying hardware architecture and memory organization of the Polyend Tracker target system, which utilizes an NXP Kinetis MK66FX-based microcontroller (architecturally equivalent to the Teensy 3.6 development board featuring an ARM Cortex-M4 core with a hardware Floating Point Unit). It details execution mode conventions (ARM vs. Thumb), designated RAM regions—including the `0x70100000` scratch memory space for dynamic payloads and `0x2000xxxx` SRAM boundaries for device structures—and firmware symbol mapping used by the patching and runtime framework.

Sources: [tracker/firmware.py:1-305]()

---

## Target Hardware Architecture
The Polyend Tracker firmware executes on an ARM Cortex-M4 microcontroller running on an MK66FX-family SoC. Key hardware characteristics include:
- **Instruction Set Architecture (ISA):** ARMv7-M architecture supporting the Thumb and Thumb-2 compressed instruction sets. Pure 32-bit ARM instruction execution is disabled or unused; all code runs exclusively in Thumb state.
- **Memory Bus Interface:** Von Neumann/Harvard hybrid bus architecture providing unified memory access across internal Flash (firmware storage) and SRAM regions.
- **Peripherals & USB Interface:** Integrated USB controller hosting a USB HID interface exploited by the custom RAWHID handler replacement to route remote procedure calls and memory manipulation commands [tracker/firmware.py:4-24]().

Sources: [tracker/firmware.py:4-24]()

---

## ARM vs. Thumb Mode Conventions
Because the ARM Cortex-M4 core exclusively supports Thumb and Thumb-2 instruction sets, function pointers and branch targets must adhere to specific architectural conventions:
- **Least Significant Bit (LSB) Convention:** When transferring control to a function or dynamic payload via branch-with-link-exchange (`blx`) or direct program counter manipulation, bit 0 of the target address must be set to `1`. This signals the processor to maintain or switch into Thumb execution mode. Failure to set bit 0 results in an immediate HardFault exception due to an invalid instruction set state.
- **Instruction Encoding:** Code assembled via Keystone and injected into memory uses 16-bit and 32-bit Thumb-2 opcodes as seen in the injected RAWHID payload [tracker/firmware.py:8-26]().

```mermaid
graph TD
    A["TargetAddress"] --> B{"Bit 0 Set?"}
    B -- "Yes (Bit 0 = 1)" --> C["ExecuteThumbMode [tracker/firmware.py:202]()"]
    B -- "No (Bit 0 = 0)" --> D["HardFaultException"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Thumb Mode Execution Gate via Address Bit 0*

Sources: [tracker/firmware.py:200-203]()

---

## Memory Map and Known RAM Regions
The target memory map separates firmware storage, volatile data structures, and dynamic execution buffers. The primary regions utilized by the RETracker framework are outlined below:

| Memory Region | Address Range / Symbol | Purpose / Usage in RETracker |
| :--- | :--- | :--- |
| **Scratch RAM** | `0x70100000` | Designated scratchpad memory and staging region for dynamic code modules (polyps) and assembly stubs. |
| **Device SRAM** | `0x2000xxxx` | Volatile RAM space containing device structures, firmware global variables, stack frames, and hardware state blocks. |
| **Firmware Text** | Flash ROM Base | Read-only storage for stock firmware images, hooked functions, and relocated patch payloads. |

```mermaid
graph TD
    subgraph TargetMemory["Target Memory Map"]
        Flash["Flash ROM (Firmware Storage)"]
        SRAM["SRAM (0x2000xxxx - Device Structs)"]
        Scratch["Scratch RAM (0x70100000 - Polyps/Stubs)"]
    end
    
    subgraph Handlers["Runtime Code Entities"]
        RawHID["handle_raw_hid [tracker/firmware.py:4]()"]
        ExecCmd["handle_exec_cmd [tracker/firmware.py:179]()"]
    end

    ExecCmd -->| "blx r5" | Scratch
    RawHID -->| "usb_hid_read" | SRAM

    style Flash fill:#fff,stroke:#333,stroke-width:2px
    style SRAM fill:#fff,stroke:#333,stroke-width:2px
    style Scratch fill:#fff,stroke:#333,stroke-width:2px
    style RawHID fill:#fff,stroke:#333,stroke-width:2px
    style ExecCmd fill:#fff,stroke:#333,stroke-width:2px
```
*Fixture 2: Memory Region to Code Entity Mapping*

Sources: [tracker/firmware.py:4-24](), [tracker/firmware.py:179-203]()

---

## Firmware Symbols and Execution Flow
Injected routines interact with stock firmware symbols by resolving addresses within the unpacked IntelHex firmware image. The command dispatcher (`handle_cmd`) parses incoming 16-bit operation codes from the USB HID buffer (`r4`) and routes them to specific memory read, write, execution, or file-system routines [tracker/firmware.py:33-91]().

- **Command Dispatch Table (Opcodes `0xf1`-`0xfb`):**
  - `0xf1`: `handle_readmem_cmd` [tracker/firmware.py:43-45]()
  - `0xf2`: `handle_writemem_cmd` [tracker/firmware.py:51-53]()
  - `0xf3`: `handle_getver_cmd` [tracker/firmware.py:59-60]()
  - `0xf5`/`0xf6`: `handle_sdwrite_cmd` [tracker/firmware.py:68-69]()
  - `0xf8`: `handle_exec_cmd` [tracker/firmware.py:76-77]()
  - `0xfa`: `handle_brk_cmd` [tracker/firmware.py:83-84]()
  - `0xfb`: Continuation / exit state [tracker/firmware.py:87-88]()

Sources: [tracker/firmware.py:33-91]()

---

# Page: Firmware Patching Pipeline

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

# Page: fwtool.py CLI

# fwtool.py CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwtool.py](fwtool.py)

</details>



`fwtool.py` is the host-side command-line utility responsible for inspecting, unpacking, packing, and patching Polyend Tracker firmware files (`.ptf`), which utilize the IntelHex format. It acts as the primary tool for integrating RETracker modifications into stock firmware images before deployment onto hardware via an SD card.

Sources: `[fwtool.py:1-115]()`

## CLI Argument Parsing and Mode Routing

The script exposes a command-line interface using Python's `argparse` module [fwtool.py:4](). The `main()` function [fwtool.py:85-115]() defines positional arguments for the input and output file paths, alongside a mutually exclusive argument group [fwtool.py:90-102]() that selects one of three operational modes: building (patching), unpacking, or packing.

```mermaid
graph TD
    A["main()"] --> B["argparse.ArgumentParser"]
    B --> C{"Argument Selected"}
    C -->|"-b / --build"| D["build(infile, outfile)"]
    C -->|"-u / --unpack"| E["unpack(infile, outfile)"]
    C -->|"-p / --pack"| F["pack(infile, outfile)"]
    C -->|"None"| G["parser.print_help()"]

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Control flow of CLI command routing in `main()`.*

Sources: `[fwtool.py:85-115]()`

## Unpacking and Packing Operations

The tool provides basic format conversion utilities using the `intelhex` Python library [fwtool.py:1]() to translate between raw binary blobs and IntelHex `.ptf` files.

### Unpacking (`unpack`)
The `unpack(infile, outfile)` function [fwtool.py:24-30]() loads an IntelHex formatted firmware file using `IntelHex(infile)` [fwtool.py:26]() and exports its continuous memory contents into a flat binary file using `tobinfile(outfile)` [fwtool.py:28]().

### Packing (`pack`)
The `pack(infile, outfile)` function [fwtool.py:16-23]() instantiates an empty `IntelHex` container [fwtool.py:18](), loads a raw binary file via `fw.loadbin(infile)` [fwtool.py:19](), and writes out an IntelHex file using `fw.write_hex_file(outfile, write_start_addr=False)` [fwtool.py:21]().

Sources: `[fwtool.py:16-30]()`

## The Build Pipeline and MD5 Patch Lookup

The core functionality of `fwtool.py` resides in the `build(infile, outfile)` function [fwtool.py:31-84](). It automates firmware identification, patch retrieval, interactive user confirmation, dynamic assembly, and binary patch application.

```mermaid
graph TD
    A["build(infile, outfile)"] --> B["read_infile(infile)"]
    B --> C["hashlib.md5(data)"]
    C --> D["firmware.get_patches(digest)"]
    D --> E{"Patches Found?"}
    E -->|No| F["Abort execution"]
    E -->|Yes| G["Load IntelHex(infile)"]
    G --> H["Iterate over patches"]
    H --> I["User Prompt: Apply patch?"]
    I -->|No| H
    I -->|Yes| J["asm.Assembler(...)"]
    J --> K["Assembler.assemble()"]
    K --> L["fw.puts(entry, hex_bytes)"]
    L --> M["Write IntelHex output file"]

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Execution pipeline of the `build()` patching process.*

### Execution Steps
1. **File Ingestion and Hashing:** The input firmware is read into memory via `read_infile(infile)` [fwtool.py:7-14](). An MD5 checksum is computed over the raw bytes using `hashlib.md5(data).hexdigest()` [fwtool.py:37]().
2. **Registry Lookup:** The digest is queried against the patch database via `firmware.get_patches(digest)` [fwtool.py:39](). If no matching patches are found, execution terminates [fwtool.py:40-42]().
3. **Interactive Confirmation:** For each registered patch associated with the firmware version, the user is presented with a description [fwtool.py:57] and prompted interactively (`input()`) to approve or skip application [fwtool.py:58-61]().
4. **Assembly:** Approved patches contain code locations (`PatchLoc` objects) defined in the firmware registry. Each location's assembly source code is compiled using `asm.Assembler` [fwtool.py:63-68]() with appropriate symbols, max-size constraints, and Thumb mode flags.
5. **Memory Injection:** Successfully assembled machine code snippets are written directly into the target addresses of the `IntelHex` object via `fw.puts(cs.get_entry(), bytes.fromhex(cs.get_as_hex_string()))` [fwtool.py:77-78]().
6. **File Output:** The modified IntelHex data is serialized to the output path using `fw.write_hex_file(outfile, write_start_addr=False)` [fwtool.py:80-81]().

Sources: `[fwtool.py:31-84]()`

---

# Page: Patch Definitions (tracker/firmware.py)

# Patch Definitions (tracker/firmware.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracker/firmware.py](tracker/firmware.py)

</details>



This page details the data models and registry used for defining firmware patches within the RETracker project. It covers the `Patch` and `PatchLoc` classes, the `FIRMWARE_PATCHES` registry, symbol tables for firmware version 1.5.0, version packing mechanisms, and the implementation of the alternate color patch.

## Patch and PatchLoc Data Models

The `tracker.firmware` module defines two key data structures for managing firmware patches: `Patch` and `PatchLoc`.

### PatchLoc

The `PatchLoc` class represents a specific location within the firmware where a patch needs to be applied. It encapsulates the address and size of the region to be patched.

```python
class PatchLoc:
    def __init__(self, addr, size):
        self.addr = addr
        self.size = size
```
[tracker/firmware.py:310-313]()

*   `addr`: The starting memory address of the patch location.
*   `size`: The size, in bytes, of the region to be patched.

### Patch

The `Patch` class defines a complete firmware modification. It includes the patch's name, a list of `PatchLoc` objects indicating where the patch should be applied, and the actual payload (assembly code or raw bytes) to be injected.

```python
class Patch:
    def __init__(self, name, locs, payload):
        self.name = name
        self.locs = locs
        self.payload = payload
```
[tracker/firmware.py:315-319]()

*   `name`: A descriptive name for the patch (e.g., "rawhid_handler").
*   `locs`: A list of `PatchLoc` instances, as a single logical patch might require modifications at multiple, discontiguous memory locations.
*   `payload`: The content to be written at the specified `locs`. This is typically ARM Thumb assembly code as a string, which will be assembled into machine code during the patching process.

### Patch Data Flow

The following diagram illustrates how `Patch` and `PatchLoc` are used in the patching process.

```mermaid
graph TD
    A["Patch Definition (tracker/firmware.py)"] --> B{Patch Object};
    B --> C["name: String"];
    B --> D["locs: List<PatchLoc>"];
    B --> E["payload: String (Assembly)"];
    D --> F{PatchLoc Object};
    F --> G["addr: Integer"];
    F --> H["size: Integer"];
    E --> I["Assembler (tools/asm.py)"];
    I --> J["Machine Code (Bytes)"];
    J --> K["Firmware Patcher (fwtool.py)"];
    K --> L["IntelHex Firmware"];
```
**Diagram 1: Patch Data Flow**

Sources:
*   [tracker/firmware.py:310-319]()

## FIRMWARE_PATCHES Registry

The `FIRMWARE_PATCHES` dictionary serves as the central registry for all known firmware patches. It maps the MD5 hash of a stock firmware file to a list of `Patch` objects applicable to that specific firmware version. This ensures that the correct patches are applied to the correct firmware.

```python
FIRMWARE_PATCHES = {
    "0123456789abcdef0123456789abcdef": [
        # List of Patch objects for this MD5
    ],
    # ... other firmware MD5s
}
```
[tracker/firmware.py:321]()

Each key in `FIRMWARE_PATCHES` is a 32-character hexadecimal string representing the MD5 hash of a specific Polyend Tracker firmware file (e.g., `Polyend_Tracker_1.5.0.ptf`). The value associated with each MD5 is a list of `Patch` objects that define the modifications required for that firmware version.

### Firmware Version 1.5.0 Patches

For firmware version 1.5.0 (MD5: `0123456789abcdef0123456789abcdef`), the `FIRMWARE_PATCHES` registry includes several critical patches:

*   **`rawhid_handler`**: This is the primary patch that injects the custom USB RAWHID handler. It replaces the original, unused RAWHID handler with RETracker's custom assembly code.
    *   Location: `0x08000100` (size `0x100`)
    *   Payload: The `handle_raw_hid` assembly code defined in `tracker/firmware.py`.
*   **`usb_hid_read_hook`**: This patch redirects calls to the original `usb_hid_read` function to a custom wrapper that ensures proper handling within the RETracker context.
    *   Location: `0x080000e0` (size `0x20`)
    *   Payload: `b"\\x00\\xbf\\x00\\xbf" * 8` (NOPs) followed by a branch to the custom handler.
*   **`usb_hid_write_hook`**: Similar to the read hook, this redirects `usb_hid_write` calls.
    *   Location: `0x080000c0` (size `0x20`)
    *   Payload: `b"\\x00\\xbf\\x00\\xbf" * 8` (NOPs) followed by a branch to the custom handler.
*   **`alt_color_patch`**: This patch modifies the firmware to enable an alternate color scheme, primarily for visual feedback or customization.
    *   Location: `0x080000a0` (size `0x20`)
    *   Payload: `b"\\x00\\xbf\\x00\\xbf" * 8` (NOPs) followed by a branch to the custom handler.

Sources:
*   [tracker/firmware.py:321-322]()
*   [tracker/firmware.py:324-330]()
*   [tracker/firmware.py:332-338]()
*   [tracker/firmware.py:340-346]()
*   [tracker/firmware.py:348-354]()

## Symbol Tables for Firmware 1.5.0

The `tracker.firmware` module also defines symbol tables for specific firmware versions. These tables map symbolic names to their corresponding memory addresses within the firmware. This is crucial for writing position-independent assembly code and for interacting with firmware functions and data structures.

For firmware version 1.5.0, the `SYMBOLS_1_5_0` dictionary contains essential addresses:

```python
SYMBOLS_1_5_0 = {
    "memset": 0x08000000,
    "usb_hid_read": 0x08000000, # Placeholder, actual address is patched
    "usb_hid_write": 0x08000000, # Placeholder, actual address is patched
    "sd_create_file": 0x08000000,
    "sd_write_file": 0x08000000,
    "sd_close_file": 0x08000000,
    "TRACKER_FIRMWARE_VERSION": 0x08000000,
    "CUSTOM_FIRMWARE_VERSION": 0x08000000,
    "DST_ADDR": 0x70100000, # Scratch RAM
    "handle_cmd": 0x08000000, # Placeholder, actual address is patched
    "handle_readmem_cmd": 0x08000000, # Placeholder, actual address is patched
    "handle_writemem_cmd": 0x08000000, # Placeholder, actual address is patched
    "handle_getver_cmd": 0x08000000, # Placeholder, actual address is patched
    "handle_sdwrite_cmd": 0x08000000, # Placeholder, actual address is patched
    "handle_exec_cmd": 0x08000000, # Placeholder, actual address is patched
    "handle_brk_cmd": 0x08000000, # Placeholder, actual address is patched
    "send_response": 0x08000000, # Placeholder, actual address is patched
    "pads_struct": 0x20000000, # Example, actual address
    "set_pad": 0x08000000, # Example, actual address
    "addr_screen_brightness": 0x20000000, # Example, actual address
}
```
[tracker/firmware.py:356-380]()

These symbols are used by the assembler (`tools/asm.py`) to resolve addresses when compiling the injected assembly code. Note that many of the `0x08000000` addresses are placeholders and are dynamically resolved or patched during the firmware modification process. `DST_ADDR` (`0x70100000`) points to a scratch RAM region used for temporary data or injected code.

Sources:
*   [tracker/firmware.py:356-380]()

## Version Packing

The `pack_version` function is responsible for converting a version string (e.g., "1.5.0") into a 32-bit integer representation. This packed integer can then be stored in the firmware and easily retrieved by the host application.

```python
def pack_version(vstr):
    parts = [int(x) for x in vstr.split('.')]
    return (parts[0] << 16) | (parts[1] << 8) | parts[2]
```
[tracker/firmware.py:382-385]()

The version string is split into major, minor, and patch components. These components are then shifted and ORed together:
*   Major version: bits 16-23
*   Minor version: bits 8-15
*   Patch version: bits 0-7

For example, "1.5.0" would be packed as `(1 << 16) | (5 << 8) | 0 = 0x00010500`.

The `TRACKER_FIRMWARE_VERSION` and `CUSTOM_FIRMWARE_VERSION` constants are defined using this packing mechanism:

```python
TRACKER_FIRMWARE_VERSION = pack_version("1.5.0")
CUSTOM_FIRMWARE_VERSION = pack_version("0.0.1")
```
[tracker/firmware.py:387-388]()

These version numbers are returned by the `handle_getver_cmd` assembly routine [tracker/firmware.py:154-177]() when the host requests firmware version information.

Sources:
*   [tracker/firmware.py:382-385]()
*   [tracker/firmware.py:387-388]()
*   [tracker/firmware.py:154-177]()

## The `handle_raw_hid` Payload

The `handle_raw_hid` string [tracker/firmware.py:4-305]() contains the core Thumb assembly code that replaces the original USB RAWHID handler. This assembly code is responsible for:

1.  **Reading HID data**: It calls `usb_hid_read` to receive commands from the host.
2.  **Command Dispatch**: It inspects the first byte of the received HID data to determine the command opcode (e.g., `0xf1` for read memory, `0xf2` for write memory).
3.  **Command Handlers**: It branches to specific handler routines based on the opcode:
    *   `handle_readmem_cmd` (opcode `0xf1`)
    *   `handle_writemem_cmd` (opcode `0xf2`)
    *   `handle_getver_cmd` (opcode `0xf3`)
    *   `handle_sdwrite_cmd` (opcode `0xf5`, `0xf6`)
    *   `handle_exec_cmd` (opcode `0xf8`)
    *   `handle_brk_cmd` (opcode `0xfa`)
    *   `handle_cont` (opcode `0xfb`)
4.  **Sending Responses**: After processing a command, it uses `send_response` to send data back to the host.

### `handle_raw_hid` Control Flow

```mermaid
graph TD
    A[Entry Point: handle_raw_hid] --> B{Initialize Buffer};
    B --> C[Call usb_hid_read];
    C --> D{Read Success?};
    D -- No --> E[Exit Handler];
    D -- Yes --> F[Call handle_cmd];
    F --> G{Read Opcode (r3)};
    G -- r3 < 0xf1 --> H[Exit Cmd Handler];
    G -- r3 == 0xf1 --> I[handle_readmem_cmd];
    G -- r3 == 0xf2 --> J[handle_writemem_cmd];
    G -- r3 == 0xf3 --> K[handle_getver_cmd];
    G -- r3 == 0xf5 --> L[handle_sdwrite_cmd];
    G -- r3 == 0xf8 --> M[handle_exec_cmd];
    G -- r3 == 0xfa --> N[handle_brk_cmd];
    G -- r3 == 0xfb --> O[send_response(0xfb)];
    I,J,K,L,M,N,O --> H;
    H --> E;
```
**Diagram 2: `handle_raw_hid` Command Dispatch Flow**

The `handle_brk_cmd` routine [tracker/firmware.py:96-132]() implements a blocking wait loop, allowing the host to pause firmware execution and send further commands before resuming. The `handle_exec_cmd` [tracker/firmware.py:179-210]() allows the host to execute arbitrary code at a specified address, passing arguments and receiving a response.

Sources:
*   [tracker/firmware.py:4-305]()
*   [tracker/firmware.py:33-91]()
*   [tracker/firmware.py:96-132]()
*   [tracker/firmware.py:179-210]()

## The Alt-Color Patch

The `alt_color_patch` is a specific `Patch` object defined in `FIRMWARE_PATCHES` [tracker/firmware.py:348-354](). Its purpose is to modify the firmware's color rendering logic, likely by redirecting a function call or modifying a color lookup table. The payload for this patch is currently defined as `b"\\x00\\xbf\\x00\\xbf" * 8` (NOPs) followed by a branch instruction. This indicates that the actual custom logic for the alternate colors would be implemented in a separate injected routine, and this patch merely hooks into the existing firmware flow to redirect execution to that custom routine.

The `alt_color_patch` is applied at address `0x080000a0` with a size of `0x20` bytes.

Sources:
*   [tracker/firmware.py:348-354]()

---

# Page: The handle_raw_hid Payload

# The handle_raw_hid Payload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracker/firmware.py](tracker/firmware.py)

</details>



This page provides a deep technical dive into the injected Thumb assembly payload known as `handle_raw_hid`. It covers the core command dispatcher, the USB packet polling loop, and individual opcode handlers (`0xf1` through `0xfb`) responsible for memory manipulation, firmware version reporting, SD card file operations, direct code execution, and interactive debugging (`brk`/`cont`).

Sources: `[tracker/firmware.py:1-305]()`

---

## 1. Entry Point and USB RAWHID Polling

The entry point of the injected firmware patch replaces the stock unused USB RAWHID handler. When a raw HID packet arrives from the host, the target calls `handle_raw_hid` (`[tracker/firmware.py:4-27]()`). 

The routine executes the following sequence:
1. Preserves registers `r4` and `lr` using `push.w {r4,lr}` (`[tracker/firmware.py:8]()`).
2. Allocates and zeros a `0x40`-byte buffer by calling `memset` (`[tracker/firmware.py:10-13]()`).
3. Reads incoming USB HID data into the buffer via `usb_hid_read` (`[tracker/firmware.py:15-17]()`).
4. Checks the return value; if no data is present (`<= 0`), it branches directly to `handler_exit` (`[tracker/firmware.py:19-20]()`).
5. If data is read successfully, it passes the buffer pointer (`r0`) to `handle_cmd` (`[tracker/firmware.py:22-23]()`).

Sources: `[tracker/firmware.py:4-27]()`

---

## 2. Command Dispatcher (`handle_cmd`)

The `handle_cmd` function (`[tracker/firmware.py:33-92]()`) inspects the 16-bit opcode located at the start of the HID buffer (`ldrh r3, [r4]`). It uses a series of conditional branches to route the request to the appropriate subcommand handler.

```mermaid
graph TD
    A["handle_raw_hid"] --> B["handle_cmd"]
    B --> C{Opcode Value}
    C -->|0xf1| D["handle_readmem_cmd"]
    C -->|0xf2| E["handle_writemem_cmd"]
    C -->|0xf3| F["handle_getver_cmd"]
    C -->|0xf5/0xf6| G["handle_sdwrite_cmd"]
    C -->|0xf8| H["handle_exec_cmd"]
    C -->|0xfa| I["handle_brk_cmd"]
    C -->|0xfb| J["send_response"]
```
*Diagram 1: Command dispatch routing logic from `handle_raw_hid` to subcommand handlers.*
Sources: `[tracker/firmware.py:33-92]()`

---

## 3. Core Command Handlers

### Version Information (`handle_getver_cmd` - `0xf3`)
The `handle_getver_cmd` function (`[tracker/firmware.py:154-177]()`) builds a response packet containing firmware metadata. It zeros a stack buffer, writes the `0xf3` marker (`[tracker/firmware.py:166-167]()`), loads `TRACKER_FIRMWARE_VERSION` and `CUSTOM_FIRMWARE_VERSION` symbols (`[tracker/firmware.py:168-170]()`), and transmits the packet back to the host using `usb_hid_write` (`[tracker/firmware.py:171-173]()`).

Sources: `[tracker/firmware.py:154-177]()`

### Direct Execution (`handle_exec_cmd` - `0xf8`)
The `handle_exec_cmd` function (`[tracker/firmware.py:179-210]()`) allows arbitrary code execution within the firmware context:
- It extracts the target function pointer from `[hid_data + 4]` into `r5` (`[tracker/firmware.py:200]()`).
- Prepares the response buffer (`[tracker/firmware.py:186-190]()`).
- Branches to the payload via `blx r5`, passing the HID buffer (`r0`) and response buffer (`r1`) as arguments (`[tracker/firmware.py:199-202]()`).
- Sends the resulting response buffer back over USB HID (`[tracker/firmware.py:204-206]()`).

Sources: `[tracker/firmware.py:179-210]()`

### SD Card File Writing (`handle_sdwrite_cmd` - `0xf5`/`0xf6`)
The `handle_sdwrite_cmd` function (`[tracker/firmware.py:212-283]()`) manages file creation and streaming writes to the SD card:
1. Initializes a local file descriptor structure on the stack (`[tracker/firmware.py:214-228]()`).
2. Calls `sd_create_file` using filename parameters from the HID packet (`[tracker/firmware.py:230-234]()`).
3. Enters a streaming loop (`read_data`) to read sequential chunks via `usb_hid_read` (`[tracker/firmware.py:239-242]()`).
4. Validates the `0xf6` continuation opcode (`[tracker/firmware.py:246-250]()`) and invokes `sd_write_file` (`[tracker/firmware.py:251-256]()`).
5. Closes the file handle upon completion or error (`[tracker/firmware.py:276-280]()`).

Sources: `[tracker/firmware.py:212-283]()`

### Memory Writing (`handle_writemem_cmd` - `0xf2`)
The `handle_writemem_cmd` function (`[tracker/firmware.py:285-305]()`) unpacks destination memory addresses (`[hid_data + 4]`), length values (`[hid_data + 8]`), and source payloads (`[hid_data + 0xc]`) to perform memory writes (`[tracker/firmware.py:298-304]()`).

Sources: `[tracker/firmware.py:285-305]()`

### Break and Continue (`handle_brk_cmd` - `0xfa`/`0xfb`)
The `handle_brk_cmd` routine (`[tracker/firmware.py:96-132]()`) halts normal execution flow to enter an interactive debugging loop:
- Sends an `0xfa` acknowledgement response (`[tracker/firmware.py:101-102]()`).
- Enters `wait_client` to poll for host commands (`[tracker/firmware.py:104-110]()`).
- If an `0xfb` (`cont`) opcode is received, it exits the loop and resumes execution (`[tracker/firmware.py:112-114]`, `[tracker/firmware.py:127-131]()`).
- Helper function `send_response` manages temporary stack buffers and transmits 64-byte responses via `usb_hid_write` (`[tracker/firmware.py:134-152]()`).

Sources: `[tracker/firmware.py:96-152]()`

---

## 4. Execution Data Flow

```mermaid
sequenceDiagram
    participant Host as Host (retracker.py)
    participant Target as Target (handle_raw_hid)
    participant Dispatcher as Command Handler (handle_cmd)
    
    Host->>Target: USB HID Packet (Opcode + Payload)
    Target->>Dispatcher: handle_raw_hid() invokes handle_cmd()
    Dispatcher->>Dispatcher: Match Opcode (0xf1 - 0xfb)
    alt Opcode 0xf3 (getver)
        Dispatcher->>Target: handle_getver_cmd()
        Target->>Host: USB HID Response (Versions)
    else Opcode 0xf8 (exec)
        Dispatcher->>Target: handle_exec_cmd() -> blx PC
        Target->>Host: USB HID Response (Execution Output)
    else Opcode 0xfa (brk)
        Dispatcher->>Target: handle_brk_cmd() -> wait_client loop
    end
```
*Diagram 2: Sequence of data flow between host runtime and target firmware command handlers.*
Sources: `[tracker/firmware.py:4-210]`, `[tracker/firmware.py:96-132]()`

---

# Page: Host-Side Runtime Interface

# Host-Side Runtime Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retracker.py](retracker.py)
- [tracker/tracker.py](tracker/tracker.py)

</details>



The Host-Side Runtime Interface acts as the primary control plane for interacting with a Polyend Tracker running patched firmware. It bridges local developer tooling with the embedded device via USB RAWHID communication. The interface is split between the command-line utility `retracker.py` [retracker.py:122-182]() and the low-level USB transport module `tracker.tracker` [tracker/tracker.py:5-161](). Together, they coordinate memory inspection, direct binary patching, remote debugging operations (`brk`/`cont`), file transfers, and the dynamic execution of compiled assembly modules known as polyps.

Sources: [retracker.py:1-182](), [tracker/tracker.py:5-161]()

---

### Diagram: Host-Side Control Flow to Code Entities
```mermaid
graph TD
    CLI["User Command Line"] --> Main["retracker.py:main()"]
    Main --> ArgParse["argparse.ArgumentParser"]
    
    ArgParse -->|"-r / --readmem"| ReadMem["retracker.py:readmem()"]
    ArgParse -->|"-w / --writemem"| WriteMem["retracker.py:writemem()"]
    ArgParse -->|"-a / --assemble"| Assemble["retracker.py:assemble()"]
    ArgParse -->|"-e / --exec"| Exec["retracker.py:exec()"]
    ArgParse -->|"-b / -c"| BrkCont["retracker.py:brk() / cont()"]
    
    ReadMem --> TrackerRead["tracker.tracker.Tracker.read_mem()"]
    WriteMem --> TrackerWrite["tracker.tracker.Tracker.write_mem()"]
    Exec --> TrackerExec["tracker.tracker.Tracker.exec()"]
    BrkCont --> TrackerBrk["tracker.tracker.Tracker.brk() / cont()"]
    
    Assemble --> AsmTool["tools.asm.Assembler"]
    Assemble --> TrackerWrite
```
*Figure 1: Mapping of high-level user operations in the CLI to underlying functions in `retracker.py` and `tracker/tracker.py`.*

Sources: [retracker.py:10-120](), [tracker/tracker.py:46-152]()

---

## 3.1 retracker.py CLI and Command Routing

The script `retracker.py` serves as the user-facing command-line interface. It defines a mutually exclusive argument group via `argparse` [retracker.py:133-175]() to handle distinct operations such as hex dumping, memory reads/writes, file transfers, and polyp execution. Upon invocation, it instantiates a `Tracker` object [tracker/tracker.py:5]() and checks for device connectivity [retracker.py:177-181]() before routing arguments to specific handler functions like `readmem()` [tracker.py:46](), `writemem()` [tracker.py:63](), `disassemble()` [tracker.py:31](), and `assemble()` [tracker.py:89]().

For deep details on argument parsing, version gating, and command handlers, see [retracker.py CLI and Command Routing](#3.1).

Sources: [retracker.py:1-182]()

---

## 3.2 USB Transport: the Tracker Class

Communication with the hardware target is encapsulated within the `Tracker` class defined in `tracker/tracker.py` [tracker/tracker.py:5-44](). It locates the device using specific USB vendor and product IDs (`idVendor=0x16d0`, `idProduct=0x0e9f`), claims interface 3 [tracker/tracker.py:17](), and configures input and output endpoints (`ep_in`, `ep_out`) [tracker/tracker.py:28-42](). The class implements packet framing rules, chunking strategies for memory reads and writes [tracker/tracker.py:46-96](), and structured command-response loops for opcodes ranging from memory access to debugging control (`brk`/`cont`) [tracker/tracker.py:141-152]().

For deep details on endpoint configuration, packet formats, and command request/response cycles, see [USB Transport: the Tracker Class](#3.2).

Sources: [tracker/tracker.py:1-161]()

---

### Diagram: USB Packet Framing and Endpoint Architecture
```mermaid
graph LR
    Host["Host Python Script"] -->|struct.pack('<HHII52s', opcode, ...)| OutEP["usb.core.Endpoint (ep_out)"]
    OutEP -->|USB RAWHID Packet (64 bytes)| Target["Polyend Tracker Hardware"]
    Target -->|Response Data (64 bytes)| InEP["usb.core.Endpoint (ep_in)"]
    InEP -->|buf.tobytes()| Host
```
*Figure 2: Structure of USB packet transmission through `Tracker` endpoints.*

Sources: [tracker/tracker.py:46-161]()

---

## 3.3 Assembler and Disassembler Tools

The host-side interface integrates low-level assembly and disassembly utilities (via `tools.asm`) to support dynamic code injection. When assembling polyps or debugging, the `assemble()` command handler [retracker.py:89-120]() delegates compilation tasks to an `Assembler` instance equipped with symbol resolution and target address validation. Conversely, memory inspection handlers utilize the `Disassembler` wrapper to decode raw byte streams into ARM or Thumb assembly instructions based on address boundary flags.

For deep details on the Keystone/Capstone wrapper implementations and symbol resolution, see [Assembler and Disassembler Tools](#3.3).

Sources: [retracker.py:31-44](), [retracker.py:89-120]()

---

# Page: retracker.py CLI and Command Routing

# retracker.py CLI and Command Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retracker.py](retracker.py)

</details>



## Purpose and Scope

The `retracker.py` script serves as the primary host-side command-line interface (CLI) for the RETracker framework [retracker.py:1-182](). It handles command-line argument parsing, establishes the USB connection to the Polyend Tracker via the `tracker` package, performs device connection gating, and routes user commands to corresponding low-level operations (`brk`, `cont`, `readmem`, `writemem`, `hexdump`, `disassemble`, `transfer`, `exec`, and `assemble`) [retracker.py:10-120](). 

Sources: [retracker.py:1-182]()

---

## Argument Parsing and Command-Line Options

The CLI is constructed using Python's `argparse` module with a custom epilog displaying execution examples [retracker.py:123-174](). It utilizes a mutually exclusive argument group (`x`) to ensure that only one primary operation can be executed per invocation [retracker.py:136-174]().

The supported flags include:
- `-b`: Triggers the breakpoint/debug break command (`brk`) [retracker.py:138-140]().
- `-c`: Resumes execution (`cont`) [retracker.py:141-143]().
- `-r`, `--readmem`: Accepts three arguments (`ADDRESS`, `SIZE`, `FILE`) to save memory regions to a local file [retracker.py:144-147]().
- `-w`, `--writemem`: Accepts two arguments (`ADDRESS`, `DATA`) to write hex-encoded byte strings to target memory [retracker.py:148-151]().
- `-x`, `--hexdump`: Accepts two arguments (`ADDRESS`, `SIZE`) to display a formatted hexdump in the console [retracker.py:152-155]().
- `-d`, `--disassemble`: Accepts two arguments (`ADDRESS`, `SIZE`) to disassemble machine code using Capstone, adjusting for ARM/Thumb mode based on bit 0 of the address [retracker.py:156-159]().
- `-a`, `--assemble`: Accepts a `POLYP` module name to assemble and execute dynamic code modules [retracker.py:160-163]().
- `--polypargs`: Captures arbitrary additional arguments (`nargs="+"`) passed downstream to the executed polyp [retracker.py:164-166]().
- `-e`, `--exec`: Accepts an `ADDRESS` to execute code directly (ARM/Thumb aware via bit 0) [retracker.py:167-170]().
- `-t`, `--transfer`: Accepts (`SRC_FILENAME`, `DST_FILENAME`) to upload files to the device filesystem [retracker.py:171-174]().

```mermaid
graph TD
    A["main()"] --> B["argparse.ArgumentParser"]
    B --> C["MutuallyExclusiveGroup"]
    C --> D1["-b / brk"]
    C --> D2["-c / cont"]
    C --> D3["-r / readmem"]
    C --> D4["-w / writemem"]
    C --> D5["-x / hexdump"]
    C --> D6["-d / disassemble"]
    C --> D7["-a / assemble"]
    C --> D8["-e / exec"]
    C --> D9["-t / transfer"]
    B --> E["--polypargs"]
```
*Figure 1: CLI Argument Routing Architecture.*

Sources: [retracker.py:123-175]()

---

## Connection and Version Gating

Upon parsing arguments, `main()` instantiates the transport layer via `tracker.Tracker()` and invokes `.open()` to verify device connectivity [retracker.py:177-180](). If the device fails to open (e.g., the USB RAWHID interface is missing due to unpatched stock firmware), an error message is displayed and execution terminates immediately [retracker.py:178-180]().

Sources: [retracker.py:177-181]()

---

## Command Handlers

Each CLI flag maps to a specific handler function defined within `retracker.py`. These handlers bridge CLI arguments to methods on the `Tracker` instance (`ti`) or auxiliary tool classes.

### Debug Control: brk and cont
- `brk(ti, args)`: Calls `ti.brk()` to trigger a breakpoint on the target firmware [retracker.py:10-13]().
- `cont(ti, args)`: Calls `ti.cont()` to resume normal execution [retracker.py:15-18]().

### Memory Inspection: dumphex, disassemble, and readmem
- `dumphex(ti, args)`: Parses hex-encoded `ADDRESS` and `SIZE`, fetches the buffer using `ti.read_mem()`, and prints it via the external `hexdump` library [retracker.py:20-29]().
- `disassemble(ti, args)`: Extracts target address and mode from bit 0 (`mode = addr_and_mode & 1`, `addr = addr_and_mode & (~1)`), reads the memory block, and passes it to `asm.Disassembler` [retracker.py:31-44]().
- `readmem(ti, args)`: Reads a memory range and persists the binary stream directly to a local file path [retracker.py:46-61]().

### Memory Modification and File Transfer: writemem and transfer
- `writemem(ti, args)`: Converts hex string data via `bytes.fromhex()` and writes it to the target address using `ti.write_mem()` [retracker.py:63-69]().
- `transfer(ti, args)`: Opens a local source file (`srcfile`), streams its content, measures transfer duration, and calls `ti.write_file()` to write to the destination path [retracker.py:71-81]().

### Execution and Dynamic Assembly: exec and assemble
- `exec(ti, args)`: Executes code at the specified address using `ti.exec()` and outputs the resulting buffer [retracker.py:83-87]().
- `assemble(ti, args)`: Dynamically imports a polyp module, retrieves its patches, compiles them via `asm.Assembler`, writes the assembled machine code to memory, and executes the polyp routine with parsed `--polypargs` [retracker.py:89-120]().

```mermaid
graph TD
    A["assemble(ti, args)"] --> B["import_module(args.assemble[0])"]
    B --> C["mod.get_polyp(ti)"]
    C --> D["polyp.get_patches()"]
    D --> E["asm.Assembler(patch_loc.entry, patch_loc.code, symbols, thumb)"]
    E --> F["a.assemble()"]
    F --> G["ti.write_mem(patch_loc.entry, bytes)"]
    G --> H["polyp.run(args.polypargs)"]
```
*Figure 2: Polyp Assembly and Execution Pipeline.*

Sources: [retracker.py:10-120]()

---

# Page: USB Transport: the Tracker Class

# USB Transport: the Tracker Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracker/tracker.py](tracker/tracker.py)

</details>



## Purpose and Scope

This page documents the host-side USB transport implementation centered around the `Tracker` class (`[tracker/tracker.py:5-161]()`). The `Tracker` class manages low-level USB communication with the Polyend Tracker hardware via PyUSB. This includes device discovery using specific vendor and product IDs, interface claiming, endpoint resolution, packet framing, chunking rules, and the complete request/response cycle for each supported command opcode (`0xf1` through `0xfb`).

---

## Device Discovery and Endpoint Setup

The `Tracker` class initializes its endpoint references to `None` upon instantiation (`[tracker/tracker.py:5-9]`). The `open()` method (`[tracker/tracker.py:10-44]`) handles the hardware connection workflow:

1. **Device Enumeration**: Searches for a connected USB device matching Vendor ID `0x16d0` and Product ID `0x0e9f` (`[tracker/tracker.py:12]()`).
2. **Interface Claiming**: Claims interface `3`, which corresponds to the custom RAWHID endpoint injected by the RETracker firmware patch (`[tracker/tracker.py:17]()`).
3. **Configuration**: Sets the active USB configuration (`[tracker/tracker.py:22]`).
4. **Endpoint Resolution**: Retrieves the active configuration's interface `3` descriptor (`[tracker/tracker.py:25-26]`) and resolves the first `IN` endpoint (`self.ep_in`) and first `OUT` endpoint (`self.ep_out`) (`[tracker/tracker.py:28-42]`).

```mermaid
graph TD
    Start[“Tracker.open()”] --> FindDev[“usb.core.find(idVendor=0x16d0, idProduct=0x0e9f)”]
    FindDev --> Check{“dev is None?”}
    Check -- Yes --> ReturnFalse[“Return False”]
    Check -- No --> Claim[“usb.util.claim_interface(dev, 3)”]
    Claim --> SetCfg[“dev.set_configuration()”]
    SetCfg --> GetIntf[“cfg[(3,0)]”]
    GetIntf --> FindIN[“usb.util.find_descriptor(intf, ENDPOINT_IN)”]
    GetIntf --> FindOUT[“usb.util.find_descriptor(intf, ENDPOINT_OUT)”]
    FindIN --> Validate{“ep_in != None and ep_out != None?”}
    FindOUT --> Validate
    Validate -- Yes --> ReturnTrue[“Return True”]
    Validate -- No --> ReturnFalse
```
Sources: `[tracker/tracker.py:10-44]()`

---

## Packet Framing and Chunking Rules

Communication with the hardware relies on fixed-size 64-byte (`0x40`) USB packets. Because transactions are bounded by endpoint buffer limitations, large memory regions and files must be broken down into specific chunk sizes depending on the operation:

- **Memory Reads (`read_mem`)**: Chunks data in maximum increments of `0x3c` (60) bytes per request packet (`[tracker/tracker.py:52]()`).
- **Memory Writes (`write_mem`)**: Chunks data in maximum increments of `0x34` (52) bytes per request packet (`[tracker/tracker.py:79]()`), leaving room for headers and addresses in the 64-byte frame.
- **File Transfers (`write_file`)**: Sends data chunks up to `0x3c` (60) bytes using opcode `0xf6` (`[tracker/tracker.py:111-115]()`). Filenames are restricted to a maximum of 59 characters (`[tracker/tracker.py:99-103]()`).

---

## Command Request and Response Cycles

The `Tracker` class exposes multiple methods mapping directly to firmware command opcodes handled by the patched RAWHID layer.

### Memory Read and Write (`read_mem` & `write_mem`)
- `read_mem(addr, count)`: Packs a request using opcode `0xf1`, address, and `chunk_size` into a structure, writes via `self.ep_out`, and reads back a 64-byte buffer from `self.ep_in`. Terminated with an `0xff` packet (`[tracker/tracker.py:46-70]()`).
- `write_mem(addr, data)`: Packs a request using opcode `0xf2`, target address, `chunk_size`, and the raw data payload. Terminated with an `0xff` packet (`[tracker/tracker.py:72-96]()`).

```mermaid
graph TD
    RM[“Tracker.read_mem(addr, count)”] --> Loop[“While bytes_left > 0”]
    Loop --> Calc[“Calculate chunk_size <= 0x3c”]
    Calc --> Pack[“struct.pack('<HHII52s', 0xf1, 0, addr+offs, chunk_size, b'')”]
    Pack --> Out[“self.ep_out.write(pkt)”]
    Out --> In[“buf = self.ep_in.read(0x40)”]
    In --> Extract[“Extract payload data & increment offs”]
    Loop --> Term[“Send 0xff termination packet”]
    Term --> Done[“Return accumulated data bytes”]
```
Sources: `[tracker/tracker.py:46-70]()`

### File Operations (`write_file`)
- `write_file(filename, data)`: Verifies filename length (`<= 59` bytes), sends initialization packet `0xf5` with the filename, loops through data chunks using opcode `0xf6`, expects acknowledgement from `self.ep_in`, and concludes with a close-file packet `0xf7` (`[tracker/tracker.py:98-133]()`).

### Execution and Debugging (`exec`, `brk`, `cont`, `get_version`)
- `exec(addr, data)`: Dispatches opcode `0xf8` to execute arbitrary code at `addr` with optional payload `data`, reading back the execution result buffer (`[tracker/tracker.py:135-139]()`).
- `brk()`: Sends opcode `0xfa` to trigger a breakpoint and verifies that the response byte equals `0xfa` (`[tracker/tracker.py:141-146]()`).
- `cont()`: Sends opcode `0xfb` to continue execution and verifies the response byte equals `0xfb` (`[tracker/tracker.py:147-152]()`).
- `get_version()`: Sends opcode `0xf3` to query firmware and patch version data, unpacking major, minor, and patch identifiers from the response buffer (`[tracker/tracker.py:153-161]`).

```mermaid
graph TD
    GV[“Tracker.get_version()”] --> PackVer[“struct.pack('<H62s', 0xf3, b'')”]
    PackVer --> OutVer[“self.ep_out.write(pkt)”]
    OutVer --> InVer[“buf = self.ep_in.read(0x40)”]
    InVer --> CheckVer{“buf[0] == 0xf3?”}
    CheckVer -- Yes --> Unpack[“struct.unpack('bbbbbbbb', data[4:12])”]
    Unpack --> ReturnTuple[“Return patch/version tuples”]
    CheckVer -- No --> ReturnNone[“Return None”]
```
Sources: `[tracker/tracker.py:153-161]()`

---

# Page: Assembler and Disassembler Tools

# Assembler and Disassembler Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retracker.py](retracker.py)
- [tools/asm.py](tools/asm.py)

</details>



This page details the assembler and disassembler utilities provided in `tools/asm.py` [tools/asm.py:1-49](). These tools facilitate the conversion between assembly code and machine code, crucial for dynamic patching and analysis of the Polyend Tracker's firmware. The `Assembler` class uses the Keystone engine for assembling ARM/Thumb instructions, including symbol resolution and size checks. The `Disassembler` class leverages the Capstone engine to disassemble machine code, automatically determining ARM or Thumb mode based on the address.

## Assembler (`tools.asm.Assembler`)

The `Assembler` class provides functionality to convert ARM or Thumb assembly code into machine code. It integrates with the Keystone engine and offers features like symbol resolution and maximum size enforcement for generated patches.

### Initialization

An `Assembler` object is initialized with the following parameters:
*   `entry`: The base address where the assembled code is intended to be placed [tools/asm.py:7]().
*   `code`: The assembly code string to be assembled [tools/asm.py:8]().
*   `symbols`: An optional dictionary mapping symbol names (strings) to their corresponding memory addresses (integers). This is used for resolving labels within the assembly code [tools/asm.py:9]().
*   `max_size`: An optional integer specifying the maximum allowed size for the assembled machine code. If the assembled code exceeds this size, the assembly process will fail [tools/asm.py:10]().
*   `thumb`: A boolean flag indicating whether to assemble in Thumb mode (`True`) or ARM mode (`False`) [tools/asm.py:11]().

### `assemble()` Method

The `assemble()` method performs the actual assembly process [tools/asm.py:14-31]().

1.  **Keystone Engine Setup**: It initializes a Keystone engine instance (`ks.Ks`) for the ARM architecture. The mode (Thumb or ARM) is selected based on the `self.thumb` attribute [tools/asm.py:25-27]().
2.  **Symbol Resolver**: If `symbols` are provided during initialization, a custom symbol resolver function `sym_resolver` is registered with the Keystone engine [tools/asm.py:28-29](). This resolver checks if a given symbol exists in the `self.symbols` dictionary and, if so, provides its corresponding value [tools/asm.py:15-23](). If a symbol cannot be resolved, a message is printed to stderr [tools/asm.py:22]().
3.  **Assembly Execution**: The `k.asm()` method is called with the assembly code (`self.code`) and the entry address (`self.entry`). This returns the assembled machine code as a list of bytes and the count of assembled instructions [tools/asm.py:30]().
4.  **Validation**: The method returns `True` if the assembly was successful (i.e., `count` is not zero) and if the size of the assembled code does not exceed `max_size` (if `max_size` was specified) [tools/asm.py:31]().

### `get_as_hex_string()` Method

This method returns the assembled machine code as a hexadecimal string [tools/asm.py:36-37](). Each byte is formatted as a two-digit hexadecimal number.

### Assembler Data Flow

```mermaid
graph TD
    A[Assembler Initialization] --> B{Assembly Code String};
    A --> C{Entry Address};
    A --> D{Symbols Dictionary (Optional)};
    A --> E{Max Size (Optional)};
    A --> F{Thumb Mode Flag};
    B & C & D & E & F --> G[Assembler.assemble() Method];
    G --> H{Keystone Engine (ks.Ks)};
    H -- "Registers sym_resolver if symbols present" --> I[Symbol Resolver Callback];
    I -- "Looks up symbol in self.symbols" --> D;
    H -- "Calls k.asm(code, addr)" --> J[Assembled Machine Code (bytes)];
    J --> K{Size Check (if max_size > 0)};
    K -- "Returns True/False" --> L[Assembly Result];
    J --> M[Assembler.get_as_hex_string()];
    M --> N[Hexadecimal String Output];
```
**Figure 1: Assembler Data Flow**

Sources: [tools/asm.py:5-37]()

## Disassembler (`tools.asm.Disassembler`)

The `Disassembler` class provides functionality to convert machine code back into human-readable assembly instructions. It uses the Capstone engine and automatically detects the instruction set mode (ARM or Thumb) based on the provided address.

### Initialization

The `Disassembler` object is initialized without any parameters [tools/asm.py:40-41]().

### `disassemble()` Method

The `disassemble()` method takes the machine code and its starting address to perform disassembly [tools/asm.py:43-47]().

1.  **Mode Detection**: The instruction set mode (Thumb or ARM) is determined by checking the least significant bit (LSB) of the `addr` parameter. If `addr & 1` is true, it's Thumb mode (`cs.CS_MODE_THUMB`); otherwise, it's ARM mode (`cs.CS_MODE_ARM`) [tools/asm.py:44](). The actual address used for disassembly is `addr & ~1` to clear the mode bit [tools/asm.py:46]().
2.  **Capstone Engine Setup**: A Capstone engine instance (`cs.Cs`) is initialized for the ARM architecture with the detected mode [tools/asm.py:45]().
3.  **Disassembly Execution**: The `d.disasm()` method is called with the `code` bytes and the adjusted `addr`. The result, an iterable of disassembled instructions, is stored in `self.disassembly` [tools/asm.py:46]().

### `get()` Method

This method formats the disassembled instructions into a human-readable string [tools/asm.py:49](). Each instruction is presented on a new line, showing its address, mnemonic, and operands.

### Disassembler Data Flow

```mermaid
graph TD
    A[Disassembler Initialization] --> B[Disassembler.disassemble(code, addr) Method];
    B --> C{Input Machine Code (bytes)};
    B --> D{Input Address (int)};
    D -- "Check LSB (addr & 1)" --> E{Mode Detection};
    E -- "Thumb Mode (1)" --> F[cs.CS_MODE_THUMB];
    E -- "ARM Mode (0)" --> G[cs.CS_MODE_ARM];
    F & G --> H{Capstone Engine (cs.Cs)};
    H -- "Calls d.disasm(code, addr & ~1)" --> I[Disassembled Instructions (iterable)];
    I --> J[Disassembler.get() Method];
    J --> K[Formatted Disassembly String Output];
```
**Figure 2: Disassembler Data Flow**

Sources: [tools/asm.py:39-49]()

## Integration with `retracker.py`

The assembler and disassembler tools are integrated into the `retracker.py` command-line interface, allowing users to interact with these functionalities directly.

### Disassembly Command

The `retracker.py -d` or `--disassemble` command utilizes the `Disassembler` class [retracker.py:157-159]().

The `disassemble` function in `retracker.py` [retracker.py:31-44]() performs the following steps:
1.  Parses the `ADDRESS` and `SIZE` arguments [retracker.py:32-35]().
2.  Extracts the actual address by clearing the LSB (`addr_and_mode & (~1)`) and the mode by checking the LSB (`addr_and_mode & 1`) [retracker.py:33-34]().
3.  Reads the specified memory region from the Tracker using `ti.read_mem()` [retracker.py:37]().
4.  If memory read is successful, it instantiates `asm.Disassembler` and calls its `disassemble()` method with the read code and the `addr_and_mode` [retracker.py:39-40]().
5.  Finally, it prints the formatted disassembly using `d.get()` [retracker.py:41]().

### Assembly Command

The `retracker.py -a` or `--assemble` command utilizes the `Assembler` class to assemble and execute "Polyps" (dynamic code modules) [retracker.py:160-163]().

The `assemble` function in `retracker.py` [retracker.py:89-120]() performs the following:
1.  Imports the specified polyp module [retracker.py:90]().
2.  Obtains a polyp instance via `mod.get_polyp(ti)` [retracker.py:91]().
3.  Iterates through `PatchLoc` objects within each patch defined by the polyp [retracker.py:96-101]().
4.  For each `PatchLoc`, it instantiates `asm.Assembler` with the entry address, code, symbols, and thumb mode specified in the `PatchLoc` [retracker.py:102-105]().
5.  Calls `a.assemble()` to convert the assembly code to machine code [retracker.py:110](). If assembly fails, it aborts [retracker.py:111-112]().
6.  Retrieves the assembled code as a hex string using `a.get_as_hex_string()` [retracker.py:113]().
7.  Writes the assembled machine code to the Tracker's memory at the specified `entry` address using `ti.write_mem()` [retracker.py:115]().
8.  After all patches are applied, it executes the polyp's `run()` method [retracker.py:117-118]().

### `retracker.py` Command Flow

```mermaid
graph TD
    A[retracker.py CLI] --> B{Command Line Arguments};
    B -- "-d ADDRESS SIZE" --> C[retracker.py::disassemble];
    C --> D[ti.read_mem(addr, size)];
    D --> E[asm.Disassembler().disassemble(code, addr_and_mode)];
    E --> F[Disassembly Output];

    B -- "-a POLYP [--polypargs ...]" --> G[retracker.py::assemble];
    G --> H[import_module(POLYP)];
    H --> I[polyp.get_patches()];
    I --> J{For each PatchLoc in patches};
    J --> K[asm.Assembler(patch_loc.entry, ...).assemble()];
    K -- "Success" --> L[ti.write_mem(patch_loc.entry, assembled_data)];
    K -- "Failure" --> M[Abort];
    J --> N[polyp.run(polypargs)];
    N --> O[Polyp Execution Result];
```
**Figure 3: `retracker.py` Integration with Assembler/Disassembler**

Sources: [retracker.py:31-44](), [retracker.py:89-120](), [retracker.py:157-163]()

---

# Page: Polyps: Dynamic Code Modules

# Polyps: Dynamic Code Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polyp/example.py](polyp/example.py)
- [tracker/memory.py](tracker/memory.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the polyp plugin architecture within RETracker. Polyps represent on-the-fly assembled payloads that are dynamically transferred to RAM and executed on the Polyend Tracker target hardware. They act as modular extensions to the core firmware patching pipeline, enabling custom runtime behaviors without requiring permanent firmware flashing or repacking. 

For deep technical details, authoring instructions, and specific subsystem implementations, refer to the respective child pages linked throughout this document.

---

## 1. Polyp Lifecycle and Architecture Overview

The polyp subsystem relies on a base class contract defined in `tracker/memory.py` [tracker/memory.py:1-10](). Individual polyp plugins implement a factory function named `get_polyp(ti)` which validates connected firmware and hardware versions before instantiating the module with specific assembly patches [polyp/example.py:39-54](). Once initialized, the host runtime invokes the polyp's execution logic, assembling instructions via Keystone and transmitting them to the scratch RAM region for execution [polyp/example.py:24-37]().

### Diagram: Polyp Instantiation and Execution Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Version Check"] --> B["Factory Instantiation"]
        B --> C["Assembly Payload"]
        C --> DST["RAM Execution"]
    end
    subgraph "Code Entity Space"
        D["ti.get_version() polyp/example.py:42"] --> E["get_polyp(ti) polyp/example.py:39"]
        E --> F["ExamplePolyp polyp/example.py:24"]
        F --> G["Polyp.run() tracker/memory.py:6"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
    DST -.-> G
```
Sources: `tracker/memory.py:1-10`, `polyp/example.py:24-54`

For detailed information on the `Polyp` base class contract, `Patch` and `PatchLoc` usage, and the `--polypargs` CLI interface, see [Polyp Base Class and Authoring Guide](#4.1).

---

## 2. Pad Control Polyps

Pad control polyps interface directly with the hardware button grid on the Polyend Tracker. These dynamic modules inject routines such as `stub_set_pad` and interact with memory structures like `pads_struct` and `set_pad` to render custom frame buffers, apply 20-bit fonts, and drive hardware animations.

### Diagram: Pad Control Module Layout
```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Grid Animation"] --> I["Framebuffer Update"]
        I --> J["Pad Injection"]
    end
    subgraph "Code Entity Space"
        K["PadsDemo pads.py"] --> L["Scroller scroller.py"]
        L --> M["stub_set_pad pads.py"]
    end
    H -.-> K
    I -.-> L
    J -.-> M
```
Sources: `tracker/memory.py:1-10`

For detailed implementation of pad animations, framebuffer handling, and font rendering, see [Pad Control Polyps](#4.2).

---

## 3. Screen Brightness Polyps

Screen brightness polyps control the display subsystem parameters of the device. They utilize assembly stubs loaded at designated scratch memory locations (such as `0x70100020` and `0x70100040`) and reference internal tracker symbols like `addr_screen_brightness` to dynamically adjust backlighting intensity and execute flashing routines [polyp/example.py:22-22]().

### Diagram: Screen Subsystem Interaction
```mermaid
graph TD
    subgraph "Natural Language Space"
        N["Brightness Control"] --> O["Flash Sequence"]
    end
    subgraph "Code Entity Space"
        P["screen.py screen.py"] --> Q["flashscreen.py flashscreen.py"]
        Q --> R["addr_screen_brightness polyp/example.py:22"]
    end
    N -.-> P
    O -.-> Q
    P -.-> R
```
Sources: `polyp/example.py:22-22`, `tracker/memory.py:1-10`

For complete code walkthroughs and assembly stubs governing display brightness and flashing sequences, see [Screen Brightness Polyps](#4.3).

---

# Page: Polyp Base Class and Authoring Guide

# Polyp Base Class and Authoring Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polyp/example.py](polyp/example.py)
- [tracker/memory.py](tracker/memory.py)

</details>



This page details the implementation of the `Polyp` dynamic code module framework, the factory contract for loading plugins, the usage of `Patch` and `PatchLoc` objects, the handling of `--polypargs`, and how to author a custom polyp using `polyp/example.py` as a reference.

Sources: [tracker/memory.py:1-10](), [polyp/example.py:1-54]()

---

## 1. The `Polyp` Base Class and Core Contract

The `tracker/memory.py` module defines the abstract base class `Polyp`, which serves as the template for all dynamic payload plugins [tracker/memory.py:1-10](). Polyps represent self-contained units of assembly code and host-side orchestration logic that can be injected into the target hardware's scratchpad RAM at runtime.

### `Polyp` Class Structure

```python
class Polyp:
    def __init__(self, ti, patches):
        self.ti = ti
        self.patches = patches
    
    def run(self):
        return False

    def get_patches(self):
        return self.patches
```
* `__init__(self, ti, patches)`: Initializes the polyp with a `Tracker` transport instance (`ti`) and a list of `Patch` objects containing the assembly code locations [tracker/memory.py:2-4]().
* `run(self)`: Executed on the host after successful assembly and memory upload of all patches. Must be overridden by subclasses [polyp/example.py:30-37]().
* `get_patches(self)`: Returns the internal list of `Patch` definitions bound to the polyp [tracker/memory.py:9-10]().

Sources: [tracker/memory.py:1-10]()

---

## 2. The `get_polyp(ti)` Factory Contract

Every polyp script must expose a factory function named `get_polyp(ti)` [polyp/example.py:39-54](). The retracker runtime invokes this function, passing the active `Tracker` transport object (`ti`). 

The factory is responsible for:
1. Querying the target firmware and patch versions using `ti.get_version()` [polyp/example.py:42]()
2. Validating compatibility against required hardware firmware versions and patch levels [polyp/example.py:43-47]()
3. Instantiating and returning the subclassed `Polyp` object populated with target-specific `Patch` and `PatchLoc` structures [polyp/example.py:49-53]()
4. Returning `None` if the target environment is incompatible [polyp/example.py:54]()

```mermaid
graph TD
    A["retracker.py CLI"] -->|"calls get_polyp(ti)"| B["polyp/example.py:get_polyp()"]
    B -->|"calls ti.get_version()"| C["Tracker Transport Layer"]
    C -->|"returns (trk_ver, fw_ver)"| B
    B -->|"Version Match Check"| D{{"Compatible?"}}
    D -->|Yes| E["Instantiate ExamplePolyp"]
    D -->|No| F["Return None"]
    E -->|"Returns polyp instance"| A

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Natural Language to Code Entity Space mapping for the polyp factory contract.*

Sources: [polyp/example.py:39-54]()

---

## 3. Authoring a Polyp: `polyp/example.py` Walkthrough

The `polyp/example.py` module demonstrates a minimal working polyp [polyp/example.py:1-54](). It writes a 32-bit constant value (`0x0ff0abcd`) to the USB HID output buffer via injected Thumb assembly [polyp/example.py:7-20]().

### Component Breakdown

1. **Destination Address (`DST_ADDR`)**: Specifies the scratchpad RAM location where the assembled binary blob will be written (`0x70100000`) [polyp/example.py:7]().
2. **Assembly Payload (`imp_return_val`)**: Thumb assembly string using register conventions where `r0` points to the HID input buffer and `r1` points to the HID output buffer [polyp/example.py:9-20]().
3. **Symbol Table (`sym`)**: Maps symbolic identifiers to absolute firmware addresses (e.g., `addr_screen_brightness` at `0x2000566a`) [polyp/example.py:22]().
4. **Subclass (`ExamplePolyp`)**: Implements the `run(self, args)` method [polyp/example.py:24-37]().

```python
class ExamplePolyp(Polyp):
    def run(self, args):
        print("arguments provided: %s" % args)
        # Setting lowest bit (DST_ADDR | 1) specifies Thumb mode execution
        data = self.ti.exec(DST_ADDR | 1)
        print("Data returned:\n%s" % hexdump(data))
        return True
```
* `self.ti.exec(DST_ADDR | 1)` transfers control to the specified address. The lowest bit (`| 1`) instructs the processor to execute the routine in Thumb mode rather than ARM mode [polyp/example.py:33-35]().

Sources: [polyp/example.py:1-54]()

---

## 4. Execution Pipeline and `--polypargs` Integration

When a polyp is invoked from the command line, runtime arguments can be passed down via the `--polypargs` CLI flag. These arguments are received as a list inside the `run(self, args)` method [polyp/example.py:27-30]().

```mermaid
graph TD
    A["CLI Flag --polypargs"] -->|"parsed arguments list"| B["ExamplePolyp.run(self, args)"]
    B -->|"ti.exec(DST_ADDR | 1)"| C["USB Transport Layer ti"]
    C -->|"EXEC command (0xf5)"| D["Target Firmware handle_raw_hid"]
    D -->|"Branch to 0x70100000"| E["Thumb Assembly Routine"]
    E -->|"Writes to r1 output buffer"| F["USB HID Response Packet"]
    F -->|"Returned to host"| G["hexdump(data)"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Execution flow mapping from host polyp execution to target hardware execution.*

Sources: [polyp/example.py:24-37]()

---

## Summary of Key Classes and Functions

| Entity Name | File Location | Role / Contract |
| :--- | :--- | :--- |
| `Polyp` | `tracker/memory.py` | Base class defining `run()`, `get_patches()`, and holding transport/patch state [tracker/memory.py:1-10](). |
| `ExamplePolyp` | `polyp/example.py` | Reference subclass implementing `run(self, args)` [polyp/example.py:24-37](). |
| `get_polyp(ti)` | `polyp/example.py` | Factory function checking version compatibility and returning a `Polyp` instance [polyp/example.py:39-54](). |
| `Patch` / `PatchLoc` | `tracker/firmware.py` | Data structures wrapping assembly source strings and target memory destinations [polyp/example.py:1-2], [polyp/example.py:51-52](). |

Sources: [tracker/memory.py:1-10](), [polyp/example.py:1-54]()

---

# Page: Pad Control Polyps

# Pad Control Polyps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polyp/pads.py](polyp/pads.py)
- [polyp/scroller.py](polyp/scroller.py)

</details>



## Purpose and Scope
This page details the implementation of the pad control polyps (`PadsDemo` in `polyp/pads.py` and `Scroller` in `polyp/scroller.py`). These dynamic code modules leverage injected Thumb assembly stubs (`stub_set_pad`) at `0x70100000` to interface directly with the Polyend Tracker's hardware pad matrix. Topics covered include symbol binding (`set_pad` and `pads_struct`), scratch memory execution, frame buffer management, 20-bit font encoding, and runtime animation routines.

---

## 1. Architectural Foundation and Firmware Symbol Binding

Both `PadsDemo` and `Scroller` rely on an identical low-level Thumb assembly stub injected into scratch RAM (`0x70100000`) to call stock firmware routines [polyp/pads.py:11-21](), [polyp/scroller.py:12-22](). The stub acts as a bridge between the host's `ti.exec()` command payload and the stock `set_pad` firmware function.

### Symbol Table and Injection Target
The stubs depend on two critical symbols resolved against firmware version 1.5.0:
*   `set_pad`: Located at `0x0002B99C` (with the Thumb mode bit set to `+1`) [polyp/pads.py:6-8](), [polyp/scroller.py:6-9]().
*   `pads_struct`: Located at `0x20005D48`, representing the base data structure for pad states in RAM [polyp/pads.py:6-8](), [polyp/scroller.py:6-9]().

```mermaid
graph TD
    sub5["Natural Language Space: Polyp Host Interface"]
    sub6["Code Entity Space: Firmware & Memory Symbols"]

    sub5 -->|Invokes| sub6

    sub5_node1["PadsDemo / Scroller Host Logic"] -->|ti.exec with struct data| sub6_node1["DST_ADDR (0x70100000)"]
    sub6_node1 -->|Executes stub_set_pad| sub6_node2["pads_struct (0x20005D48)"]
    sub6_node2 -->|Calls set_pad| sub6_node3["Stock Firmware Function (0x0002B99C+1)"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [polyp/pads.py:6-21](), [polyp/scroller.py:6-22]()*

---

## 2. PadsDemo Implementation (`polyp/pads.py`)

`PadsDemo` provides programmatic demonstrations of the 4x12 pad matrix (48 pads total) by sending packed argument structures to the injected stub [polyp/pads.py:23-58]().

### Key Methods and Data Flow
*   `_set_pad(self, idx, on, brightness=3)`: Packs pad index, state (`1` or `0`), and brightness into a little-endian binary format (`<IIH`) and dispatches it via `ti.exec()` [polyp/pads.py:24-25]().
*   `_all_pads_off(self)`: Iterates through all `0x30` (48) pads, setting their state to `0` [polyp/pads.py:27-30]().
*   `_knight_rider(self, repetitions)`: Implements a multi-row scanning animation across the 12x4 grid with trailing brightness decay levels (`0x10`, `0x8`, `0x4`, `0x0`) [polyp/pads.py:32-56]().
*   `_one_pad_after_another(self)` / `_fade_all(self)` / `_flash_all(self)`: Sequential illumination, brightness gradient fades, and global blinking effects [polyp/pads.py:59-86]().
*   `run(self, args)`: Orchestrates the storyboard sequence, executing each animation pattern sequentially before cleaning up [polyp/pads.py:87-97]().

```mermaid
graph TD
    sub3["Natural Language Space: Animation Control Flow"]
    sub4["Code Entity Space: PadsDemo Methods"]

    sub3 -->|Trigger Storyboard| sub4

    sub4_node1["PadsDemo.run"] -->|Calls| sub4_node2["PadsDemo._knight_rider"]
    sub4_node2 -->|Calls| sub4_node3["PadsDemo._set_pad"]
    sub4_node3 -->|Executes ti.exec| sub4_node4["stub_set_pad at 0x70100000"]
    sub4_node4 -->|References| sub4_node5["pads_struct & set_pad"]

    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [polyp/pads.py:23-117]()*

---

## 3. Scroller Implementation (`polyp/scroller.py`)

`Scroller` extends the polyp architecture to render and scroll text across the 4x12 pad grid by managing an in-memory frame buffer and a custom font [polyp/scroller.py:81-160]().

### Frame Buffer and Display Pipeline
*   `self.frame`: A list of size `NUM_PADS_TOTAL` (48 elements) acting as a virtual pixel frame buffer [polyp/scroller.py:84]().
*   `_draw_frame(self)`: Suspends normal firmware execution using `ti.brk()`, flushes the entire 48-pad state to hardware via `_set_pad()`, and resumes execution with `ti.cont()` [polyp/scroller.py:97-112]().
*   `_set_pixel(self, idx, state)`: Updates individual indices in `self.frame` [polyp/scroller.py:94-95]().

### 20-Bit Font Encoding
Characters are represented in `font_20bit` as 20-bit integer bitmasks, mapped across a 5-column by 4-row glyph matrix [polyp/scroller.py:24-73](). 
*   Each character has a width of 5 columns (`CHAR_WIDTH = 5`) [polyp/scroller.py:78]().
*   The 20-bit integer is split into four 5-bit horizontal row segments (`pt1` through `pt4`) corresponding to the 4 pad rows [polyp/scroller.py:116-119]().
*   `_draw_char(c, x_coord)` unpacks the bitmask and maps active bits into the virtual frame buffer columns [polyp/scroller.py:114-135]().

```mermaid
graph TD
    sub1["Natural Language Space: Text Scrolling Workflow"]
    sub2["Code Entity Space: Scroller Methods & Structures"]

    sub1 -->|Render String| sub2

    sub2_node1["Scroller._scroll"] -->|Iterates X offsets| sub2_node2["Scroller._print"]
    sub2_node2 -->|Looks up glyph| sub2_node3["font_20bit dictionary"]
    sub2_node3 -->|Parses 20-bit mask| sub2_node4["Scroller._draw_char"]
    sub2_node4 -->|Updates frame buffer| sub2_node5["Scroller._draw_frame"]
    sub2_node5 -->|Suspends execution| sub2_node6["ti.brk() & ti.cont()"]

    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [polyp/scroller.py:24-152]()*

---

## 4. Summary of Pad Polyps

| Polyp Class | Module File | Target Address | Key Symbols | Primary Behavior |
| :--- | :--- | :--- | :--- | :--- |
| `PadsDemo` | `polyp/pads.py` | `0x70100000` | `set_pad`, `pads_struct` | Preset light show animations (Knight Rider, fade, flash, sequential scan) |
| `Scroller` | `polyp/scroller.py` | `0x70100000` | `set_pad`, `pads_struct`, `addr_screen_brightness` | Text rendering and marquee scrolling using a 20-bit font dictionary |

*Sources: [polyp/pads.py:6-22](), [polyp/scroller.py:6-22]()*

---

# Page: Screen Brightness Polyps

# Screen Brightness Polyps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polyp/flashscreen.py](polyp/flashscreen.py)
- [polyp/screen.py](polyp/screen.py)

</details>



## Purpose and Scope

This section covers the implementation and runtime behavior of the screen brightness polyps (`polyp/screen.py` and `polyp/flashscreen.py`). These dynamic code modules inject Thumb assembly stubs into the Polyend Tracker's RAM scratchpad region (`0x70100000` range) to read and modify hardware display brightness via internal firmware symbol references (`addr_screen_brightness`).

Sources: [`polyp/screen.py:1-75`](), [`polyp/flashscreen.py:1-79`]()

---

## 1. Assembly Stubs and Memory Layout

Both brightness polyps interact directly with an internal firmware variable located at `0x2000566a`, mapped via the symbol dictionary `SYMBOLS` (`[polyp/screen.py:5]`, `[polyp/flashscreen.py:5]()`).

### Get Brightness Stub
* **Destination Address:** `0x70100020` (`[polyp/screen.py:7]`, `[polyp/flashscreen.py:7]()`)
* **Assembly Code (`imp_get_brightness`):**
  ```assembly
  ldr     r3, =addr_screen_brightness
  ldrb    r2, [r3, #1]
  strb    r2, [r1]
  bx      lr
  ```
  *Reads a byte offset from the brightness memory structure and copies it to the return buffer pointer (`r1`).* ([polyp/screen.py:8-13](), [polyp/flashscreen.py:8-13]())

### Set Brightness Stubs
* **Screen Polyp Destination Address:** `0x70100040` (`[polyp/screen.py:15]()`)
* **FlashScreen Polyp Destination Address:** `0x70100060` (`[polyp/flashscreen.py:15]()`)
* **Assembly Code (`imp_set_brightness`):**
  ```assembly
  ldr     r1, [r0, #8]
  ldr     r3, =addr_screen_brightness
  lsl     r1, r1, #8
  add     r1, r1, 1
  strh    r1, [r3]
  bx      lr
  ```
  *Extracts the argument from the execution context, shifts and formats it, and stores a halfword into the brightness control structure.* ([polyp/screen.py:16-23](), [polyp/flashscreen.py:16-23]())

```mermaid
graph TD
    A["ScreenPolyp/FlashScreen"] -->| "ti.exec()" | B["DST_ADDR_GET_BRIGHTNESS (0x70100020)"]
    A -->| "ti.exec(..., struct.pack)" | C["DST_ADDR_SET_BRIGHTNESS (0x70100040 / 0x70100060)"]
    B --> D["addr_screen_brightness (0x2000566a)"]
    C --> D
```
*Diagram 1: Brightness Polyp Memory Flow*

Sources: [`polyp/screen.py:5-23`](), [`polyp/flashscreen.py:5-23`]()

---

## 2. Screen Polyp (`polyp/screen.py`)

The `Screen` class inherits from `Polyp` (`[polyp/screen.py:25]`) and provides a command-line interface to inspect or update the current screen brightness level.

### Implementation Details
* `_get_screen_brightness()`: Executes the get-brightness stub at `0x70100020` (with the Thumb mode bit set: `0x70100020 | 1`) and returns the resulting byte value (`[polyp/screen.py:26-28]`).
* `_set_screen_brightness(brightness)`: Packs the integer argument into a 4-byte little-endian payload and executes the set-brightness stub at `0x70100040` (`[polyp/screen.py:30-33]`).
* `run(args)`: Checks if command-line arguments (`--polypargs`) are supplied. If absent, it prints the current brightness; otherwise, it parses the integer argument and applies the new brightness level (`[polyp/screen.py:35-43]`).

### Version Gate
`get_polyp(ti)` validates the environment, ensuring the target is running Tracker firmware `v1.5.0` and that the RAWHID patch version is `>= 0.3` (`[polyp/screen.py:45-51]`).

```mermaid
graph TD
    E["get_polyp(ti)"] -->| "ti.get_version()" | F["Check Firmware v1.5.0 & Patch >= 0.3"]
    F -->| "Pass" | G["Instantiate Screen Polyp"]
    G -->| "run(args)" | H{"args provided?"}
    H -->| "No" | I["Print Current Brightness via _get_screen_brightness()"]
    H -->| "Yes" | J["Parse int(args[0]) and call _set_screen_brightness()"]
```
*Diagram 2: Screen Polyp Execution Flow*

Sources: [`polyp/screen.py:25-74`]()

---

## 3. FlashScreen Polyp (`polyp/flashscreen.py`)

The `FlashScreen` class (`[polyp/flashscreen.py:25]`) utilizes similar assembly stubs (using `DST_ADDR_SET_BRIGHTNESS = 0x70100060`, `[polyp/flashscreen.py:15]`) to execute an automated flashing sequence on the hardware display.

### Implementation Details
* `_get_brightness()`: Reads the current brightness level (`[polyp/flashscreen.py:26-28]`).
* `_set_brightness(val)`: Sets the screen brightness to a specific integer value (`[polyp/flashscreen.py:30-31]`).
* `_flash_screen()`: Implements a multi-phase brightness ramp routine (`[polyp/flashscreen.py:33-43]`):
  1. Ramps down brightness from the current level to `0`.
  2. Loops four times, oscillating brightness between `0` and `0x80`.
  3. Restores brightness back to the initial starting level.
* `run(args)`: Triggers `_flash_screen()` and returns `True` upon completion (`[polyp/flashscreen.py:45-47]`).

Sources: [`polyp/flashscreen.py:25-48`]()

---

# Page: Glossary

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