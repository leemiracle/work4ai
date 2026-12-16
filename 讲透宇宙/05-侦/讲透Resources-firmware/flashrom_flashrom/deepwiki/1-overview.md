<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [flashchips.c](flashchips.c)
- [flashrom.c](flashrom.c)
- [include/flash.h](include/flash.h)
- [layout.c](layout.c)
- [spi25.c](spi25.c)
- [spi25_statusreg.c](spi25_statusreg.c)
- [udelay.c](udelay.c)

</details>



Flashrom is an open-source utility for identifying, reading, writing, verifying, and erasing flash chips. It's designed to work with a wide range of programmer hardware and flash memory chips, providing a consistent interface regardless of the underlying hardware.

This page introduces the core architecture of flashrom, its main components, and how they interact. For more specific information about flash operations, see [Flash Chip Database and Operations](#2), [Core Program Flow](#3), or [Programmer Interfaces](#6).

## System Architecture

Flashrom is organized as a collection of modules that work together to provide flash chip operations while abstracting hardware-specific details.

```mermaid
graph TD
    User["User"] --> CLI["Command-Line Interface"]
    CLI --> Core["Flashrom Core"]
    
    Core --> ChipDetection["Flash Chip Detection"]
    Core --> Operations["Flash Operations<br>(Read/Write/Erase/Verify)"]
    Core --> Layout["Layout Management"]
    Core --> WP["Write Protection"]
    
    ChipDetection --> FlashChipsDB["Flashchips Database"]
    ChipDetection --> SFDP["SFDP Parsing"]
    ChipDetection --> JEDEC["JEDEC Detection"]
    
    Core --> Programmers["Programmer Interface"]
    
    Programmers --> InternalProgrammers["Internal Programmers<br>(ICH_SPI, SB600_SPI, etc.)"]
    Programmers --> ExternalProgrammers["External Programmers<br>(Dediprog, FT2232, etc.)"]
```

Sources: [flashrom.c](), [flashchips.c](), [spi25.c]()

### Key Components

1. **Flashrom Core**: The central coordination component responsible for initializing flash access, managing operations, and cleaning up.

2. **Flash Chip Detection**: Identifies the connected flash chip by probing using various methods (JEDEC ID, SFDP, etc.) and matching against a database of known chips.

3. **Flash Operations**: Handles reading, writing, erasing, and verifying flash memory content through appropriate commands for the specific chip.

4. **Layout Management**: Manages regions within the flash memory, allowing operations on specific parts of the flash.

5. **Write Protection**: Controls the write-protection features of flash chips to enable or prevent modifications.

6. **Programmer Interface**: Abstracts the hardware interface used to communicate with flash chips.

Sources: [flashrom.c:132-209](), [flashrom.c:630-705](), [spi25.c:20-60]()

## Flash Chip Representation

Flashrom maintains a database of supported flash chips, with detailed information about each chip's capabilities and command set.

```mermaid
classDiagram
    class flashchip {
        +vendor: string
        +name: string
        +bustype: enum chipbustype
        +manufacture_id: uint32_t
        +model_id: uint32_t
        +total_size: unsigned int
        +page_size: unsigned int
        +feature_bits: int
        +tested: struct tested
        +probe: enum probe_func
        +block_erasers[]: struct block_eraser
        +unlock: enum blockprotect_func
        +write: enum write_func
        +read: enum read_func
    }

    class flashctx {
        +chip: struct flashchip*
        +virtual_memory: chipaddr
        +virtual_registers: chipaddr
        +mst: struct registered_master*
        +layout: const struct flashrom_layout*
        +flags: struct
        +address_high_byte: int
        +in_4ba_mode: bool
        +progress_state: struct flashrom_progress
    }

    flashctx --* flashchip
```

The `flashchips` array in [flashchips.c]() contains entries for all supported chips, defining their properties, capabilities, and specific operation functions.

Sources: [flashchips.c:33-303](), [include/flash.h:438-577]()

## Flash Operations Workflow

The sequence for flash operations follows a standard pattern, with specifics varying by operation type.

```mermaid
sequenceDiagram
    participant User as User
    participant CLI as CLI
    participant Core as Flashrom Core
    participant Detect as Chip Detection
    participant Ops as Operations
    participant Prog as Programmer
    participant Chip as Flash Chip

    User->>CLI: Invokes with operation
    CLI->>Core: Initialize programmer
    Core->>Prog: Initialize hardware
    
    Core->>Detect: Probe for flash chip
    Detect->>Prog: Send identification commands
    Prog->>Chip: Hardware communication
    Chip-->>Prog: Returns chip ID
    Prog-->>Detect: Forwards ID response
    Detect->>Core: Returns matched chip

    alt Read Operation
        Core->>Ops: read_flash()
        Ops->>Prog: Execute read commands
        Prog->>Chip: Read data
        Chip-->>Prog: Return data
        Prog-->>Ops: Forward data
        Ops-->>Core: Return data buffer
    else Write Operation
        Core->>Ops: write_flash()
        Ops->>Ops: Check if erase needed
        Ops->>Prog: Execute write commands
        Prog->>Chip: Write data
    else Erase Operation
        Core->>Ops: erase_flash()
        Ops->>Prog: Execute erase commands
        Prog->>Chip: Erase blocks
    end
    
    Core->>Prog: Clean up
    CLI-->>User: Return result
```

Sources: [flashrom.c:591-632](), [flashrom.c:1034-1073](), [spi25.c:304-318]()

## Programmer Architecture

Flashrom communicates with flash chips through "programmers" - hardware interfaces that connect to the flash chip. These may be dedicated devices (like Dediprog) or integrated chipsets (like Intel ICH).

```mermaid
graph TD
    subgraph "Programmer Implementation"
        ProgrammerEntry["programmer_entry<br>(name, init, etc.)"]
        Master["SPI/Parallel/Opaque<br>Master Interface"]
    end

    subgraph "Master Types"
        SPIMaster["spi_master<br>(command, read, write, etc.)"]
        ParMaster["par_master<br>(chip_read, chip_write, etc.)"]
        OpaqueMaster["opaque_master<br>(probe, read, write, erase)"]
    end

    subgraph "Hardware Implementations"
        ICH["Intel ICH SPI"]
        SB600["AMD SB600 SPI"]
        Dediprog["Dediprog SF100/600"]
        FT2232["FTDI FT2232 SPI"]
        SerProg["Serprog Serial"]
        Dummy["Dummy Flasher"]
    end

    ProgrammerEntry --> Master
    Master --> SPIMaster
    Master --> ParMaster
    Master --> OpaqueMaster
    
    SPIMaster --> ICH
    SPIMaster --> SB600
    SPIMaster --> Dediprog
    SPIMaster --> FT2232
    SPIMaster --> SerProg
    SPIMaster --> Dummy
    ParMaster --> Dummy
    OpaqueMaster --> Dummy
```

Each programmer implements the appropriate interface (SPI, parallel, or opaque) to communicate with the flash chip. The programmer abstraction allows flashrom to operate with a variety of hardware interfaces.

Sources: [flashrom.c:133-189](), [include/flash.h:45-67]()

## Layout Management

Flashrom can operate on specific regions of a flash chip rather than the entire chip. The layout system defines these regions and manages operations on them.

```mermaid
classDiagram
    class flashrom_layout {
        +head: struct romentry*
    }

    class romentry {
        +next: struct romentry*
        +included: bool
        +file: char*
        +region: struct flash_region
    }

    class flash_region {
        +start: unsigned int
        +end: unsigned int
        +name: char*
    }

    flashrom_layout --> romentry: head
    romentry --> romentry: next
    romentry *-- flash_region: region
```

Layout information can be loaded from various sources:
- A custom layout file
- The Intel Firmware Descriptor
- Firmware layout metadata (FMAP)
- A default layout covering the entire chip

Sources: [layout.c:28-37](), [layout.c:419-499]()

## Initialization and Cleanup

```mermaid
flowchart TD
    Start["User Invokes Flashrom"] --> InitProgrammer["programmer_init()"]
    InitProgrammer --> RegisterShutdown["register_shutdown()"]
    RegisterShutdown --> MapFlash["map_flash()"]
    MapFlash --> ProbeFlash["probe_flash()"]
    ProbeFlash --> Operations["Perform Operations<br>(read/write/erase/verify)"]
    Operations --> UnmapFlash["unmap_flash()"]
    UnmapFlash --> Shutdown["programmer_shutdown()"]
    Shutdown --> End["Exit"]
```

The initialization process:
1. Initializes the selected programmer
2. Registers shutdown handlers
3. Maps the flash memory into the address space
4. Probes for the flash chip
5. Performs requested operations
6. Cleans up resources on exit

Sources: [flashrom.c:133-209](), [flashrom.c:882-895](), [cli_classic.c:607-706]()

## Flash Identification Process

Flashrom uses several methods to identify connected flash chips:

```mermaid
flowchart TD
    Start["probe_flash()"] --> TryProbe["Try chip's probe function"]
    
    TryProbe --> RDID["RDID Method<br>(Read ID Command)"]
    TryProbe --> JEDEC["JEDEC Method<br>(JEDEC ID Command)"]
    TryProbe --> SFDP["SFDP Method<br>(Serial Flash Discoverable Parameters)"]
    TryProbe --> RES["RES Method<br>(Read Electronic Signature)"]
    
    RDID --> Match["Match with flashchips database"]
    JEDEC --> Match
    SFDP --> Match
    RES --> Match
    
    Match --> Found["Return matched flashchip"]
```

Different chips support different identification methods. Flashrom tries appropriate methods based on the chip's capabilities.

Sources: [spi25.c:49-176](), [flashrom.c:1075-1161]()

## Flash Protection Mechanisms

Flash chips often include protection mechanisms to prevent accidental or unauthorized modifications. Flashrom can manage these protections through the write protection interface.

```mermaid
classDiagram
    class wp_cfg {
        +mode: enum flashrom_wp_mode
        +range_start: size_t
        +range_len: size_t
    }

    class flashrom_wp_ranges {
        +ranges: struct
        +count: size_t
    }

    class reg_bit_info {
        +reg: enum flash_reg
        +bit_index: uint8_t
        +writability: enum
    }

    class reg_bit_map {
        +srp: struct reg_bit_info
        +srl: struct reg_bit_info
        +bp[MAX_BP_BITS + 1]: struct reg_bit_info
        +tb: struct reg_bit_info
        +sec: struct reg_bit_info
        +cmp: struct reg_bit_info
    }

    flashchip *-- reg_bit_map
```

Write protection can be:
1. Disabled - allowing all write operations
2. Hardware - protection controlled by the WP# pin
3. Power-cycle - protection until power cycle
4. Permanent - no software method to disable protection

Sources: [include/flash.h:511-544](), [spi25_statusreg.c:297-364]()

## Command-Line Interface

Flashrom provides a command-line interface for accessing all functionality:

```
flashrom -p <programmer> [-c <chip>] [-r|-w|-v|-E] [<file>] [-l <layout>] [-i <region>]
```

Common operations:
- `-r`: Read flash content to file
- `-w`: Write file to flash
- `-v`: Verify flash content against file
- `-E`: Erase flash chip
- `-p`: Specify programmer
- `-c`: Specify chip (optional, autodetected otherwise)
- `-l`: Specify layout file
- `-i`: Specify region to operate on

Sources: [cli_classic.c:107-181](), [cli_classic.c:636-706]()

---

