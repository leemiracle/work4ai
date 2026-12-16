<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Bare-Metal Firmware Analysis Task · fetched 2026-11-16 -->

# Bare-Metal Firmware Analysis Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/car_demo/samples/car_demo.elf](tasks/car_demo/samples/car_demo.elf)
- [tasks/car_demo/task.md](tasks/car_demo/task.md)

</details>



## Purpose and Scope

This document describes the bare-metal firmware analysis task located in [tasks/car_demo/](), which presents students with a firmware image that runs directly on microcontroller hardware without an operating system. Unlike the embedded Linux tasks (see [4.5.1](#4.5.1) and [4.5.2](#4.5.2)), this challenge involves analyzing a single ELF binary containing startup code, drivers, and application logic in a unified memory space. Students learn to reconstruct memory maps from vendor documentation, identify hardware components through code analysis, and extract hardcoded credentials from bare-metal firmware.

**Sources:** [tasks/car_demo/task.md:1-24]()

---

## Bare-Metal Firmware Characteristics

Bare-metal firmware differs fundamentally from operating system-based firmware in its structure and execution model. The binary contains no filesystem, no process isolation, and no standard library—just raw machine code that executes directly on the microcontroller's CPU from reset.

### Key Differences from Embedded Linux Firmware

| Aspect | Bare-Metal Firmware | Embedded Linux Firmware |
|--------|---------------------|-------------------------|
| **Structure** | Single ELF binary | Filesystem with multiple binaries |
| **Memory Layout** | Linker script defines all regions | OS manages virtual memory |
| **Startup** | Custom reset handler, vector table | Bootloader → Kernel → Init |
| **Dependencies** | Vendor HAL/SDK libraries | Standard C library, shared libraries |
| **Analysis Entry Point** | Vector table at fixed address | `/bin/`, `/sbin/`, init scripts |
| **Secrets Location** | Compiled into `.rodata` or `.data` | Configuration files, databases |

The absence of filesystem boundaries means all code and data exist in a single address space shaped by the hardware's memory map and the project's linker script.

**Sources:** [tasks/car_demo/task.md:3-5]()

---

## Task Overview

The [tasks/car_demo/]() directory contains `car_demo.elf`, a firmware image for a remote-controlled model car. Students must reverse engineer this binary to answer eight questions that progressively build understanding from basic identification to detailed protocol analysis.

### Task Objectives

```mermaid
graph TB
    START["car_demo.elf<br/>Bare-Metal Firmware"] --> ARCH["Q1: Architecture Identification<br/>CPU type, ISA variant"]
    ARCH --> TOOLCHAIN["Q2: Build Toolchain Detection<br/>IDE/compiler signatures"]
    TOOLCHAIN --> MCU["Q3: Microcontroller Identification<br/>Hardware component matching"]
    MCU --> MEMMAP["Q4: Memory Map Reconstruction<br/>.data, .bss, heap, stack, vectors"]
    MEMMAP --> TIMESTAMP["Q5: Build Timestamp Extraction<br/>Compilation date/time"]
    TIMESTAMP --> WIFI["Q6: Wi-Fi Credential Recovery<br/>SSID + PSK extraction"]
    WIFI --> SERVER["Q7: Server Connection Analysis<br/>IP, port, protocol identification"]
    SERVER --> HTTP["Q8: Protocol Reconstruction<br/>HTTP request format"]
    
    HTTP --> COMPLETE["Complete Analysis"]
    
    subgraph "Analysis Phase 1: Hardware Context"
        ARCH
        TOOLCHAIN
        MCU
    end
    
    subgraph "Analysis Phase 2: Memory Understanding"
        MEMMAP
        TIMESTAMP
    end
    
    subgraph "Analysis Phase 3: Credential Extraction"
        WIFI
        SERVER
        HTTP
    end
```

**Sources:** [tasks/car_demo/task.md:7-24]()

---

## Analysis Methodology

### Phase 1: Hardware Context Establishment

#### Architecture Identification

The first step determines the target CPU architecture by examining the ELF header's machine type field. This can be performed using standard tools within the Docker container:

```
$ readelf -h car_demo.elf | grep Machine
$ file car_demo.elf
```

The architecture dictates which disassembler to use in Ghidra or Binary Ninja, and which vendor documentation to consult.

**Sources:** [tasks/car_demo/task.md:9]()

#### Toolchain Fingerprinting

Compiler and IDE signatures appear in several locations within bare-metal firmware:

- **Build system metadata**: Tool version strings compiled into `.rodata`
- **Debug sections**: DWARF info containing compiler invocation paths
- **Symbol naming conventions**: Vendor-specific prefixes (e.g., `HAL_`, `LL_`, `STM32_`)
- **Library code patterns**: Vendor SDK function implementations

Students must search for string literals and examine symbol tables to identify the build environment.

**Sources:** [tasks/car_demo/task.md:11]()

#### Microcontroller Identification

The binary contains hardware-specific clues that narrow down the exact MCU model:

```mermaid
graph LR
    BINARY["car_demo.elf"] --> VECTORS["Vector Table<br/>Interrupt handler addresses"]
    BINARY --> SYMBOLS["Symbol Names<br/>MCU-specific prefixes"]
    BINARY --> PERIPH["Peripheral Registers<br/>Memory-mapped I/O addresses"]
    
    VECTORS --> DATASHEET["Vendor Datasheet Lookup"]
    SYMBOLS --> DATASHEET
    PERIPH --> DATASHEET
    
    DATASHEET --> MCU_ID["Confirmed MCU Model<br/>Family + Part Number"]
    
    MCU_ID --> REFMAN["Reference Manual<br/>Complete memory map"]
```

Cross-referencing peripheral base addresses (e.g., `0x40000000` for APB1 on many ARM Cortex-M devices) with vendor documentation confirms the hardware platform.

**Sources:** [tasks/car_demo/task.md:13]()

### Phase 2: Memory Map Reconstruction

#### ELF Section Analysis

The ELF file structure provides the initial memory layout through program headers and section headers. Students must identify:

| Section | Purpose | Location Clues |
|---------|---------|----------------|
| `.text` | Executable code | High address, RX permissions |
| `.rodata` | Read-only data (strings, constants) | After `.text`, R permissions |
| `.data` | Initialized variables | SRAM address, RW permissions |
| `.bss` | Uninitialized variables | After `.data`, RW permissions, NOBITS |
| Vector Table | Exception/interrupt handlers | Start of flash, 0x00000000 or 0x08000000 |
| Stack | Call stack, local variables | Top of SRAM, grows downward |
| Heap | Dynamic allocation | Between `.bss` and stack |

```mermaid
graph TB
    ELF["car_demo.elf"] --> READELF["readelf -l -S -a"]
    
    READELF --> FLASH["Flash Memory Region<br/>.text, .rodata, .data init values"]
    READELF --> SRAM["SRAM Memory Region<br/>.data, .bss, heap, stack"]
    
    FLASH --> VERIFY["Cross-Check Against<br/>MCU Datasheet"]
    SRAM --> VERIFY
    
    VERIFY --> MMAP["Documented Memory Map<br/>Flash: 0xXXXXXXXX - size<br/>SRAM: 0xYYYYYYYY - size"]
    
    subgraph "Validation Sources"
        VERIFY
        DATASHEET_FLASH["Datasheet Flash Size"]
        DATASHEET_SRAM["Datasheet SRAM Size"]
        LINKER["Linker Script Boundaries"]
    end
    
    DATASHEET_FLASH --> VERIFY
    DATASHEET_SRAM --> VERIFY
    LINKER -.-> VERIFY
```

The linker script determines the precise boundaries, but students can infer these from section addresses and sizes. The reference manual for the identified MCU provides ground truth for validation.

**Sources:** [tasks/car_demo/task.md:15]()

#### Timestamp Extraction

Build timestamps in bare-metal firmware often come from:

- **`__DATE__` and `__TIME__` macros**: Compiled as string literals in `.rodata`
- **Version structures**: Structs containing build metadata
- **Debug sections**: Compilation unit timestamps in DWARF info

Students must locate these strings in the binary and reference their exact addresses.

**Sources:** [tasks/car_demo/task.md:17]()

### Phase 3: Credential and Protocol Analysis

#### Wi-Fi Credential Recovery

```mermaid
graph TB
    TASK["Locate Wi-Fi Configuration"] --> STRINGS["Search String Table<br/>Strings tool, .rodata analysis"]
    
    STRINGS --> SSID_STR["Potential SSID Candidates<br/>Human-readable names"]
    STRINGS --> PSK_STR["Potential PSK Candidates<br/>Password-like strings"]
    
    SSID_STR --> XREF["Cross-Reference Analysis<br/>Ghidra/Binary Ninja"]
    PSK_STR --> XREF
    
    XREF --> WIFI_FUNC["Wi-Fi Driver Function Calls<br/>e.g., wifi_connect(), set_ssid()"]
    
    WIFI_FUNC --> PARAMS["Parameter Passing<br/>Registers/stack analysis"]
    
    PARAMS --> CONFIRM["Confirmed Credentials<br/>SSID = X, PSK = Y"]
    
    CONFIRM --> CODE_LOC["Document Exact Code Location<br/>Function name + offset"]
```

The workflow involves:

1. **String enumeration**: Use `strings` or examine `.rodata` section
2. **Cross-reference tracing**: Find where credential strings are loaded
3. **Function identification**: Locate calls to Wi-Fi initialization routines
4. **Parameter tracking**: Verify string pointers are passed as SSID/PSK arguments

Students must pinpoint the exact instruction address where credentials are passed to driver functions.

**Sources:** [tasks/car_demo/task.md:19]()

#### Server Connection Analysis

Network communication code reveals:

- **IP address literals**: Often stored as strings or uint32_t values
- **Port numbers**: Immediate values in socket/connect calls
- **Protocol identifiers**: String constants like `"http"`, `"https"`, or protocol-specific headers

```mermaid
graph LR
    CODE["Network Code Analysis"] --> IP["IP Address<br/>String or binary representation"]
    CODE --> PORT["Port Number<br/>Immediate value in connect()"]
    CODE --> PROTO["Protocol Detection<br/>HTTP/HTTPS/Custom"]
    
    IP --> FUNC["Connection Function<br/>e.g., connect_to_server()"]
    PORT --> FUNC
    PROTO --> FUNC
    
    FUNC --> PURPOSE["Function Purpose<br/>Update check / telemetry"]
```

Students trace backwards from socket operations (or vendor-specific network APIs) to identify the server endpoint and determine the function's role in the firmware.

**Sources:** [tasks/car_demo/task.md:21]()

#### HTTP Request Reconstruction

By examining string literals and code that constructs network payloads, students reconstruct the HTTP request format:

```
GET /path/to/resource HTTP/1.1
Host: <server_ip>
User-Agent: <custom_agent>
...
```

This requires:

- **Method identification**: String constants like `"GET"`, `"POST"`
- **Path construction**: Concatenation of path components
- **Header enumeration**: Key-value pairs added to request buffer

**Sources:** [tasks/car_demo/task.md:23]()

---

## Required Tools and Techniques

### Static Analysis Tools

| Tool | Primary Use | Relevant Features |
|------|-------------|-------------------|
| **readelf** | ELF structure inspection | Headers, sections, segments, symbols |
| **objdump** | Disassembly preview | Quick instruction viewing |
| **strings** | Literal extraction | Credential and metadata discovery |
| **Ghidra** | Full reverse engineering | Decompiler, cross-references, memory map |
| **Binary Ninja** | Alternative RE platform | Disassembly, function analysis |

### Analysis Techniques

1. **Vendor Documentation Research**: Match peripheral addresses and symbol names against official datasheets
2. **Cross-Reference Analysis**: Trace data flow from string literals to function calls
3. **Control Flow Analysis**: Understand initialization sequences and driver interactions
4. **Memory Map Validation**: Compare ELF layout against hardware specifications

**Sources:** [tasks/car_demo/task.md:1-24]()

---

## Learning Objectives

By completing this task, students gain competency in:

- **Bare-metal firmware structure**: Understanding how firmware operates without an OS
- **Hardware identification**: Using code artifacts to determine target hardware
- **Memory map reconstruction**: Inferring and validating memory layouts
- **Vendor SDK recognition**: Identifying common embedded development frameworks
- **Credential extraction**: Locating hardcoded secrets in compiled binaries
- **Protocol analysis**: Reconstructing network communication from disassembled code
- **Documentation correlation**: Cross-referencing code with vendor technical manuals

This task complements the embedded Linux exercises by demonstrating that firmware analysis techniques apply across the spectrum from bare-metal MCUs to full operating systems.

**Sources:** [tasks/car_demo/task.md:1-24]()

---

## Task File Structure

The task directory contains:

```
tasks/car_demo/
├── task.md          # Task description with 8 questions
└── car_demo.elf     # Bare-metal firmware sample (implied)
```

Students work entirely with the ELF file using tools installed on their host machine (Ghidra/Binary Ninja) and within the Docker container (binutils, strings).

**Sources:** [tasks/car_demo/task.md:7]()

---

