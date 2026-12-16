# Page: Overview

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

# Page: Flash Chip Database and Operations

# Flash Chip Database and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [82802ab.c](82802ab.c)
- [flashchips.c](flashchips.c)
- [flashchips/macronix.c](flashchips/macronix.c)
- [flashchips/spansion.c](flashchips/spansion.c)
- [flashchips/xmc.c](flashchips/xmc.c)
- [include/chipdrivers.h](include/chipdrivers.h)
- [include/flashchips.h](include/flashchips.h)
- [jedec.c](jedec.c)
- [s25f.c](s25f.c)
- [spi25.c](spi25.c)
- [spi25_statusreg.c](spi25_statusreg.c)
- [sst28sf040.c](sst28sf040.c)
- [sst49lfxxxc.c](sst49lfxxxc.c)
- [sst_fwhub.c](sst_fwhub.c)

</details>



This page documents the flash chip database and the operational systems used to interact with flash memory devices in the flashrom project. It covers how flash chips are defined, identified, and the common operations performed on them (read, write, erase).

For information about SPI implementation details, see [SPI Implementation](#5). For information about specific programmer interfaces that connect to flash chips, see [Programmer Interfaces](#6).

## Database Structure

The flashrom project maintains a comprehensive database of supported flash chips in its codebase. This database serves as the central reference for identifying and operating on various flash memory devices.

### Flashchip Definition Structure

Each flash chip is defined using the `struct flashchip` structure, which contains essential information about the chip's characteristics and capabilities:

```
struct flashchip {
    const char *vendor;          // Chip manufacturer name
    const char *name;            // Chip model name
    enum chipbustype bustype;    // Supported bus types
    uint32_t manufacture_id;     // Manufacturer ID
    uint32_t model_id;           // Model/device ID
    unsigned int total_size;     // Size in KiB
    unsigned int page_size;      // Page/write buffer size
    enum tested tested;          // Testing status
    probe_func *probe;           // Chip identification function
    int probe_timing;            // Timing for probe function
    struct block_eraser block_erasers[MAX_ERASEFUNCTIONS]; // Erase functions
    printlock_func *printlock;   // Print lock status
    blockprotect_func *unlock;   // Unlock function
    chiperaseblock_func *write;  // Write function
    flashread_func *read;        // Read function
    struct voltage_range voltage; // Voltage specifications
    feature_bits_t feature_bits; // Special chip features
    struct reg_bits reg_bits;    // Register bits definitions for WP ranges
    decode_range_func decode_range; // Decode protected range from bits
};
```

Sources: [include/flashchips.h:20-55](), [flashchips.c:33-56]()

### Database Organization

The flash chip database is stored in the `flashchips[]` array in `flashchips.c`. Chips are organized alphabetically by vendor name and then by chip model. The database includes entries for:

1. Specific flash chips with complete information
2. Generic entries for unknown chips of known manufacturers
3. Special entries for SFDP-capable chips (auto-detectable via SFDP standard)
4. Opaque flash chips accessed through programmer protocols

Sources: [flashchips.c:21-303]()

## Flash Chip Identification

Flashrom uses several methods to identify connected flash chips, with the primary method depending on the flash chip type and bus interface.

### Identification Process

```mermaid
flowchart TD
    Start["Start Identification"] --> ChipTypes{"Chip Type"}
    
    ChipTypes -->|"SPI Flash"| SPI_Methods
    ChipTypes -->|"Parallel Flash"| JEDEC_Method
    
    SPI_Methods --> RDID["RDID Method"]
    SPI_Methods --> REMS["REMS Method"]
    SPI_Methods --> RES["RES Method"]
    SPI_Methods --> SFDP["SFDP Method"]
    
    JEDEC_Method["JEDEC ID Method"]
    
    RDID --> ReadManufID["Read Manufacturer ID"]
    RDID --> ReadDeviceID["Read Device ID"]
    
    REMS --> ReadREMS["Read REMS Signature"]
    
    RES --> ReadRES["Read RES Signature"]
    
    SFDP --> ReadSFDP["Read SFDP Tables"]
    
    JEDEC_Method --> JEDECSequence["Send JEDEC ID Sequence"]
    JEDECSequence --> ReadJEDECID["Read JEDEC ID"]
    
    ReadManufID --> CompareDB["Compare with Database"]
    ReadDeviceID --> CompareDB
    ReadREMS --> CompareDB
    ReadRES --> CompareDB
    ReadSFDP --> ParseSFDP["Parse SFDP Parameters"]
    ReadJEDECID --> CompareDB
    
    ParseSFDP --> ConfigureSFDP["Configure Based on SFDP"]
    
    CompareDB --> Success{"Match Found?"}
    ConfigureSFDP --> Success
    
    Success -->|"Yes"| Found["Return Matched Chip"]
    Success -->|"No"| NotFound["Chip Not Supported"]
    
    Found --> End["End Identification"]
    NotFound --> End
```

Sources: [jedec.c:120-164](), [jedec.c:184-282](), [spi25.c:49-156]()

### SPI Flash Identification Methods

SPI flash chips can be identified using several commands:

1. **RDID (Read Identification)**: Most common method that reads manufacturer ID and device ID
   - Standard RDID: Returns 3 bytes (Manufacturer ID, Device ID MSB, Device ID LSB)
   - Extended RDID: Returns 4+ bytes (includes additional device information)

2. **REMS (Read Electronic Manufacturer & Device Signature)**: Returns 2 bytes (Manufacturer ID, Device ID)

3. **RES (Read Electronic Signature)**: Returns 1-3 bytes of signature, more limited but works with some older chips

4. **SFDP (Serial Flash Discoverable Parameters)**: Reads standardized parameter tables that describe chip capabilities

Sources: [spi25.c:49-280]()

### JEDEC Flash Identification

Parallel flash chips often use the JEDEC identification method, which involves:

1. Sending a specific sequence of writes to predefined addresses
2. Reading manufacturer ID and device ID from specific addresses
3. Exiting ID mode by sending a reset command

Sources: [jedec.c:120-164](), [jedec.c:184-282]()

## Flash Operations

Once a flash chip is successfully identified, flashrom can perform various operations on it. The implementation of these operations varies depending on the chip type and bus interface.

### Common Operations

```mermaid
graph TD
    subgraph "Flash Operations"
        Read["Read Operation"]
        Write["Write Operation"]
        Erase["Erase Operation"]
        ProtectionControl["Protection Control"]
    end
    
    subgraph "Chip Types"
        SPI["SPI Flash"]
        Parallel["Parallel Flash"]
        FWH["Firmware Hub"]
    end
    
    Read --> readImpl["Implementation"]
    Write --> writeImpl["Implementation"]
    Erase --> eraseImpl["Implementation"]
    ProtectionControl --> protectImpl["Implementation"]
    
    readImpl --> SPI_Read["SPI: spi_chip_read"]
    readImpl --> Parallel_Read["Parallel: chip_read"]
    
    writeImpl --> SPI_Write["SPI: spi_chip_write_256\nspi_chip_write_1\ndefault_spi_write_aai"]
    writeImpl --> Parallel_Write["Parallel: chip_write_jedec\nwrite_28sf040"]
    
    eraseImpl --> SPI_Erase["SPI: spi_block_erase_XX"]
    eraseImpl --> Parallel_Erase["Parallel: erase_chip_block_jedec\nerase_sector_jedec"]
    
    protectImpl --> SPI_Protect["SPI: spi_disable_blockprotect"]
    protectImpl --> Parallel_Protect["Parallel: chip-specific protection"]
    
    SPI_Read --> SPI
    SPI_Write --> SPI
    SPI_Erase --> SPI
    SPI_Protect --> SPI
    
    Parallel_Read --> Parallel
    Parallel_Write --> Parallel
    Parallel_Erase --> Parallel
    Parallel_Protect --> Parallel
```

Sources: [spi25.c:652-692](), [spi25.c:693-737](), [spi25.c:738-756](), [jedec.c:347-391](), [jedec.c:432-474](), [jedec.c:303-345]()

### SPI Flash Operations

SPI flash operations are implemented in the `spi25.c` file and include:

#### Reading Data

Reading is typically performed using the `spi_nbyte_read` function, which:
1. Prepares a read command with the appropriate address
2. Sends the command to the chip
3. Receives the requested data

For larger data chunks, reads are broken down into smaller chunks using `spi_read_chunked`.

Sources: [spi25.c:660-692]()

#### Writing Data

Writing to SPI flash can be done in several ways:
1. **Page Writing**: `spi_chip_write_256` writes up to a page (256 bytes) at once
2. **Byte Writing**: `spi_chip_write_1` writes one byte at a time
3. **AAI Writing**: `default_spi_write_aai` uses the Auto Address Increment mode

All write operations:
1. Enable writing via the Write Enable (WREN) command
2. Send a program command with address and data
3. Wait for the operation to complete by polling the status register

Sources: [spi25.c:693-756]()

#### Erasing Blocks

SPI flash memory must be erased before writing. Erase operations include:
1. **Sector Erase**: Erases 4KB sectors (command 0x20)
2. **Block Erase**: Erases larger blocks (32KB with 0x52, 64KB with 0xD8)
3. **Chip Erase**: Erases the entire chip (commands 0x60/0xC7)

Each erase operation:
1. Enables writing via the Write Enable command
2. Sends the appropriate erase command with address
3. Waits for completion by polling the status register

Sources: [spi25.c:476-618]()

### Block Protection Control

Flash chips typically have write protection features controlled through status registers. Flashrom provides functions to:
1. Read the status register using `spi_read_register`
2. Interpret the protection bits
3. Disable protection when needed using `spi_disable_blockprotect` variants
4. Restore protection settings after operations

Sources: [spi25_statusreg.c:60-203](), [spi25_statusreg.c:297-364]()

## Status Registers and Protection

Flash chips use status registers to control various aspects of chip operation, particularly write protection mechanisms.

### Status Register Structure

SPI flash chips typically have one to three status registers:
- **Status Register 1 (SR1)**: Contains Write-In-Progress (WIP), Write Enable Latch (WEL), and Block Protection (BP) bits
- **Status Register 2 (SR2)**: Contains additional configuration bits
- **Status Register 3 (SR3)**: Contains even more configuration bits for advanced chips

```mermaid
graph TD
    subgraph "Status Register 1"
        SRWD["SRWD/SRP: Status Register\nWrite Disable (Bit 7)"]
        BP["BP0-BP3: Block Protection Bits\n(Bits 2-5)"]
        WEL["WEL: Write Enable Latch\n(Bit 1)"]
        WIP["WIP: Write In Progress\n(Bit 0)"]
    end
    
    subgraph "Common Protection Patterns"
        BP0["BP0 (Bit 2)"]
        BP1["BP1 (Bit 3)"]
        BP2["BP2 (Bit 4)"]
        BP3["BP3 (Bit 5)"]
        SRWD2["SRWD (Bit 7)"]
    end
    
    BP0 --> Protected["Protected Memory Region"]
    BP1 --> Protected
    BP2 --> Protected
    BP3 --> Protected
    SRWD2 --> LockBits["Lock BP Bits"]
```

Sources: [spi25_statusreg.c:414-467]()

### Block Protection Mechanisms

Block protection bits (BP0-BP3) in the status register define which portions of the flash memory are write-protected. The interpretation of these bits varies by manufacturer, but typically:

- Higher BP bit values protect larger portions of the memory
- When the SRWD/SRP bit is set, the protection bits themselves are locked
- Some chips have additional protection mechanisms like One-Time Programmable (OTP) bits

Flashrom includes functions to:
1. Read and print the current protection state
2. Disable protection when needed for writing/erasing
3. Restore protection after operations

Sources: [spi25_statusreg.c:297-364]()

## Vendor-Specific Implementations

While the core operations follow similar patterns, many flash chip families have unique requirements or extensions.

### Chip-Specific Operations

Flashrom includes specialized implementations for various chip families:

1. **Intel 82802AB/AC (FWH)**: Uses specific sequences for identification and block operations
   - Sources: [82802ab.c:40-143]()

2. **SST Firmware Hub**: Has a unique block locking mechanism
   - Sources: [sst_fwhub.c:24-92]()

3. **SST49LFxxxC**: Uses specialized erase sector commands
   - Sources: [sst49lfxxxc.c:22-36]()

4. **SST28SF040**: Has unique protection mechanisms and write operations
   - Sources: [sst28sf040.c:29-124]()

5. **Spansion S25F Series**: Uses additional commands for configuration and has hybrid sector architecture
   - Sources: [s25f.c:69-353]()

## Database Extension

The flashrom project continuously expands its chip database. New chips are added to the appropriate vendor section in the `flashchips` directory, following the established structure:

1. Each vendor has a separate file in the `flashchips` directory (e.g., `macronix.c`, `xmc.c`)
2. Chip definitions follow the `struct flashchip` format
3. New chips are added to the database by including these files in `flashchips.c`

Sources: [flashchips.c:58-92](), [flashchips/xmc.c](), [flashchips/macronix.c]()

## Flash Chip Classification

The flash chip database classifies chips according to several key attributes:

| Classification | Description | Examples |
|---------------|-------------|----------|
| Bus Type | Interface used to communicate with the chip | SPI, Parallel, LPC, FWH |
| Size | Total capacity of the chip | 128KB to 16MB+ |
| Page Size | Minimum programmable unit | Typically 256 bytes for SPI |
| Block/Sector Size | Erasable units | 4KB, 32KB, 64KB |
| Features | Special capabilities | Write protection, OTP, SFDP, 4-byte addressing |
| Voltage | Operating voltage range | 1.8V, 3.3V, etc. |

Sources: [include/flashchips.h:20-55](), [flashchips.c:33-56]()

---

# Page: SPI Flash Operations

# SPI Flash Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flashchips.c](flashchips.c)
- [spi25.c](spi25.c)
- [spi25_statusreg.c](spi25_statusreg.c)

</details>



This document details the common SPI (Serial Peripheral Interface) flash operations implemented in the flashrom project. It explains how flashrom performs fundamental operations like reading, writing, and erasing SPI flash chips, as well as handling status registers and write protection.

For information about flash chip identification, see [Flash Chip Identification](#2.2). For details on specific SPI controller implementations, see [SPI Implementation](#5).

## SPI Command Structure

SPI flash operations in flashrom are performed by sending commands to the flash chip through the SPI bus. These commands follow a standard structure as defined by the JEDEC standard.

```mermaid
sequenceDiagram
    participant "Flashrom" as F
    participant "SPI Master" as M
    participant "Flash Chip" as C
    
    Note over F,C: Basic Command Structure
    F->>M: Command Byte
    M->>C: Command Byte
    
    Note over F,C: Command with Address
    F->>M: Command Byte + Address Bytes
    M->>C: Command Byte + Address Bytes
    
    Note over F,C: Command with Data Write
    F->>M: Command Byte + [Address] + Data
    M->>C: Command Byte + [Address] + Data
    
    Note over F,C: Command with Data Read
    F->>M: Command Byte + [Address]
    M->>C: Command Byte + [Address]
    C->>M: Data
    M->>F: Data
```

Sources: [spi25.c:49-91](), [spi25.c:93-113]()

### Common SPI Commands

The most frequently used SPI commands in flashrom are:

| Command Name | Hex Code | Description |
|--------------|----------|-------------|
| JEDEC_RDID   | 0x9F     | Read JEDEC ID |
| JEDEC_REMS   | 0x90     | Read Manufacturer and Device ID |
| JEDEC_RES    | 0xAB     | Read Electronic Signature |
| JEDEC_READ   | 0x03     | Read Data |
| JEDEC_READ_4BA | 0x13   | Read Data with 4-byte address |
| JEDEC_WREN   | 0x06     | Write Enable |
| JEDEC_WRDI   | 0x04     | Write Disable |
| JEDEC_SE     | 0x20     | Sector Erase |
| JEDEC_BE_D8  | 0xD8     | Block Erase (64/32KB) |
| JEDEC_CE_C7  | 0xC7     | Chip Erase |
| JEDEC_BYTE_PROGRAM | 0x02 | Byte Program |
| JEDEC_AAI_WORD_PROGRAM | 0xAD | Auto Address Increment Program |
| JEDEC_RDSR   | 0x05     | Read Status Register |
| JEDEC_WRSR   | 0x01     | Write Status Register |

Sources: [spi25.c:51-52](), [spi25.c:67-68](), [spi25.c:79-80](), [spi25.c:95-96](), [spi25.c:109-110](), [spi25.c:664]()

## Basic SPI Flash Operations

### Write Enable and Disable

Before performing write or erase operations, the flash chip must be write-enabled. This is done with the JEDEC_WREN command.

```mermaid
flowchart LR
    A["spi_write_enable()"] --> B["Create WREN command"]
    B --> C["Send command"]
    C --> D{"Success?"}
    D -->|"Yes"| E["Flash ready to write"]
    D -->|"No"| F["Report error"]
```

Sources: [spi25.c:93-105](), [spi25.c:107-113]()

### Reading Data

Reading data from the flash chip is performed using `spi_nbyte_read()` and chunked with `spi_read_chunked()` for larger operations.

```mermaid
flowchart TD
    A["spi_read_chunked()"] --> B["Determine chunk size"]
    B --> C["Call spi_nbyte_read()"]
    C --> D["Prepare command"]
    D --> E["Add address"]
    E --> F["Send command"]
    F --> G["Receive data"]
    G --> H{"More data?"}
    H -->|"Yes"| B
    H -->|"No"| I["Return data"]
```

Sources: [spi25.c:661-672](), [spi25.c:678-691]()

### Writing Data

Writing data is done through `spi_nbyte_program()` and chunked with `spi_write_chunked()` for larger operations. The chip is written page by page, with each page potentially broken down into smaller chunks.

```mermaid
flowchart TD
    A["spi_write_chunked()"] --> B["Calculate page boundaries"]
    B --> C["For each page"]
    C --> D["Calculate bytes to write in page"]
    D --> E["For each chunk in page"]
    E --> F["Calculate bytes to write in chunk"]
    F --> G["Call spi_nbyte_program()"]
    G --> H["Enable writing"]
    H --> I["Send PROGRAM command"]
    I --> J["Send address"]
    J --> K["Send data"]
    K --> L["Poll WIP until done"]
    L --> M{"More chunks?"}
    M -->|"Yes"| E
    M -->|"No"| N{"More pages?"}
    N -->|"Yes"| C
    N -->|"No"| O["Return"]
```

Sources: [spi25.c:653-658](), [spi25.c:698-737](), [spi25.c:746-756](), [spi25.c:434-474]()

#### AAI Word Programming

For some SST chips, Auto Address Increment (AAI) programming is used, which allows programming multiple bytes without repeatedly sending address bytes.

```mermaid
flowchart TD
    A["default_spi_write_aai()"] --> B["Check alignment"]
    B --> C["Write first chunk with address"]
    C --> D["Update position"]
    D --> E["Are there more bytes?"]
    E -->|"Yes"| F["Send AAI command with data"]
    F --> G["Poll WIP"]
    G --> H["Update position"]
    H --> E
    E -->|"No"| I["Disable writing"]
```

Sources: [spi25.c:758-829]()

### Erasing Data

Flashrom supports multiple erase operations with varying granularity:

1. **Chip Erase**: Erases the entire chip at once
2. **Block Erase**: Erases larger blocks (typically 32KB or 64KB)
3. **Sector Erase**: Erases smaller sectors (typically 4KB)

```mermaid
flowchart LR
    A["spi_block_erase functions"] --> B["Enable writing"]
    B --> C["Send erase command"]
    C --> D["Send address (if needed)"]
    D --> E["Poll WIP until done"]
```

Sources: [spi25.c:476-617]()

The following table shows the common erase commands and their typical block sizes:

| Function | Command | Block Size | Wait Time |
|----------|---------|------------|-----------|
| spi_chip_erase_60 | 0x60 | Entire chip | 1-85s |
| spi_chip_erase_62 | 0x62 | Entire chip | 2-5s |
| spi_chip_erase_c7 | 0xC7 | Entire chip | 1-85s |
| spi_block_erase_d8 | 0xD8 | 64KB typically | 100-4000ms |
| spi_block_erase_d7 | 0xD7 | 4KB typically | 100-4000ms |
| spi_block_erase_52 | 0x52 | Varies | 100-4000ms |
| spi_block_erase_20 | 0x20 | 4KB typically | 15-800ms |

Sources: [spi25.c:476-590]()

## Status Register Operations

Status registers in SPI flash chips contain important state information, including:
- Write Enable Latch (WEL)
- Write In Progress (WIP)
- Block Protection Bits (BP0-BP4)
- Status Register Write Disable (SRWD)

```mermaid
classDiagram
    class "Status Register 1" {
        +bit 7: SRWD/SRP
        +bit 6: BP4/TB/SEC
        +bit 5: BP3/TB
        +bit 4: BP2
        +bit 3: BP1
        +bit 2: BP0
        +bit 1: WEL
        +bit 0: WIP
    }
    
    class "Status Register Operations" {
        +spi_read_register()
        +spi_write_register()
        +spi_disable_blockprotect()
    }
    
    "Status Register Operations" --> "Status Register 1"
```

Sources: [spi25_statusreg.c:60-203](), [spi25_statusreg.c:205-266](), [spi25_statusreg.c:297-364]()

### Reading Status Registers

Flashrom reads status registers to determine the chip's state:

```mermaid
flowchart TD
    A["spi_read_register()"] --> B["Select command based on register"]
    B --> C["Send command"]
    C --> D["Receive status byte"]
    D --> E["Return status value"]
```

Sources: [spi25_statusreg.c:205-266]()

### Write Protection

SPI flash chips implement write protection via block protection bits in the status register. Flashrom provides functions to disable this protection:

```mermaid
flowchart TD
    A["spi_disable_blockprotect()"] --> B["Read status register"]
    B --> C{"Is protection enabled?"}
    C -->|"No"| D["Return success"]
    C -->|"Yes"| E["Save original status for restore"]
    E --> F{"Is register locked?"}
    F -->|"Yes"| G["Unlock register"]
    G --> H["Verify unlock success"]
    F -->|"No"| I["Clear protection bits"]
    H --> I
    I --> J["Verify protection disabled"]
```

Sources: [spi25_statusreg.c:297-364](), [spi25_statusreg.c:367-370]()

## 4-Byte Address Mode

For flash chips larger than 16MB (with addresses beyond 0xFFFFFF), flashrom supports 4-byte addressing:

```mermaid
flowchart TD
    A["spi_prepare_address()"] --> B{"Is 4BA mode active?"}
    B -->|"Yes"| C["Format 4-byte address"]
    B -->|"No"| D{"Chip supports EAR?"}
    D -->|"Yes"| E["Set Extended Address Register"]
    D -->|"No"| F{"Address > 0xFFFFFF?"}
    F -->|"Yes"| G["Error: Can't handle 4-byte address"]
    F -->|"No"| H["Format 3-byte address"]
    E --> H
    C --> I["Return address length"]
    H --> I
```

Sources: [spi25.c:351-388](), [spi25.c:391-418](), [spi25.c:831-856]()

## Integration with Flashrom Core

SPI flash operations integrate with the rest of flashrom through the following structure:

```mermaid
flowchart TD
    A["Flashrom Core"] --> B["Flash Chip Detection"]
    A --> C["SPI Flash Operations"]
    A --> D["Layout Management"]
    
    C --> E["Read Engine"]
    C --> F["Write Engine"]
    C --> G["Erase Engine"]
    C --> H["Status Register Handling"]
    
    E --> I["spi_nbyte_read()"]
    E --> J["spi_read_chunked()"]
    
    F --> K["spi_nbyte_program()"]
    F --> L["spi_write_chunked()"]
    F --> M["spi_chip_write_1()"]
    F --> N["default_spi_write_aai()"]
    
    G --> O["spi_block_erase functions"]
    G --> P["spi_chip_erase functions"]
    
    H --> Q["spi_read_register()"]
    H --> R["spi_write_register()"]
    H --> S["spi_disable_blockprotect()"]
```

Sources: [spi25.c:678-691](), [spi25.c:698-737](), [spi25.c:476-617](), [spi25_statusreg.c:60-203]()

## Conclusion

The SPI flash operations system in flashrom provides a comprehensive set of functions for interacting with SPI flash chips. It handles the complexities of SPI command transactions, address handling, write protection, and status monitoring. These operations are used by the higher-level components of flashrom to provide functionality like reading, writing, and erasing flash chips.

---

# Page: Flash Chip Identification

# Flash Chip Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [82802ab.c](82802ab.c)
- [flashchips.c](flashchips.c)
- [jedec.c](jedec.c)
- [spi25.c](spi25.c)
- [spi25_statusreg.c](spi25_statusreg.c)
- [sst28sf040.c](sst28sf040.c)
- [sst49lfxxxc.c](sst49lfxxxc.c)
- [sst_fwhub.c](sst_fwhub.c)

</details>



This page documents how flashrom identifies different flash chips during operation. Flash chip identification is a critical first step in flashrom's operation, as it determines which operations can be performed and what parameters to use for reading, writing, and erasing the flash memory.

For information about flash operations after a chip has been identified, see [SPI Flash Operations](#2.1).

## Overview of Flash Chip Identification

Flash chip identification involves sending specific commands to the flash chip and analyzing the response to determine the manufacturer and device model. This information is then matched against flashrom's internal database of supported chips.

The identification process uses several standard methods, with fallbacks if the primary methods fail. Most modern SPI flash chips support standard identification methods like RDID (Read Identification), but some older or proprietary chips may require different approaches.

Sources: [spi25.c:29-42](), [flashchips.c:33-56]()

```mermaid
flowchart TD
    subgraph "Identification Process"
        start["Start Flash Chip Identification"]
        probeFlash["probe_flash()"]
        getAllChips["Get list of supported chips from database"]
        
        subgraph "For each chip type"
            tryRDID["Try RDID method"]
            tryJEDEC["Try JEDEC method"]
            trySFDP["Try SFDP method"]
            tryRES["Try RES method"]
            tryREMS["Try REMS method"]
            compareIDs["Compare with database"]
            checkMatch["Chip Identified?"]
        end
        
        returnChip["Return identified chip"]
        errorResult["Return error"]
        
        start --> probeFlash
        probeFlash --> getAllChips
        getAllChips --> tryRDID
        
        tryRDID --> compareIDs
        tryJEDEC --> compareIDs
        trySFDP --> compareIDs
        tryRES --> compareIDs
        tryREMS --> compareIDs
        
        compareIDs --> checkMatch
        
        checkMatch -->|"Yes"| returnChip
        checkMatch -->|"No"| tryJEDEC
        tryJEDEC --> tryRDID
        tryRDID --> trySFDP
        trySFDP --> tryRES
        tryRES --> tryREMS
        tryREMS -->|"All methods failed"| errorResult
    end
```

Sources: [spi25.c:150-199](), [jedec.c:120-164](), [jedec.c:184-283]()

## Flash Chip Identification Methods

Flashrom uses multiple methods to identify flash chips, each designed for different types of chips and interface protocols.

### Common Identification Methods

| Method | Description | Command Byte | Response Size | Supported By |
|--------|-------------|--------------|---------------|--------------|
| RDID   | Read Identification | 0x9F | 3-4 bytes | Most SPI flash chips |
| REMS   | Read Electronic Manufacturer Signature | 0x90 | 2 bytes | Many SPI flash chips |
| JEDEC ID | JEDEC Standard identification | Multiple commands | Varies | Parallel flash, older SPI flash |
| RES    | Read Electronic Signature | 0xAB | 1-3 bytes | Some SPI flash when others fail |
| SFDP   | Serial Flash Discoverable Parameters | 0x5A | Variable | Newer SPI flash chips |

Sources: [spi25.c:49-90](), [jedec.c:120-164](), [jedec.c:184-283]()

### RDID Method (SPI Flash)

The RDID command (0x9F) is the most common identification method for SPI flash chips. It returns the manufacturer ID and device ID, which can be used to uniquely identify the chip.

```mermaid
sequenceDiagram
    participant Flashrom
    participant Flash as "Flash Chip"
    
    Flashrom->>Flash: Send RDID command (0x9F)
    Flash-->>Flashrom: Return 3-4 byte response
    Note over Flashrom,Flash: Response format: Manufacturer ID (1 byte), Device ID (1-2 bytes), Additional Info (optional)
    Flashrom->>Flashrom: Parse IDs and compare with database
```

Sources: [spi25.c:49-63](), [spi25.c:149-173]()

### JEDEC Method (Parallel Flash)

The JEDEC identification method is more complex and uses a sequence of commands to put the chip into identification mode, read the IDs, and then exit the mode.

```mermaid
sequenceDiagram
    participant Flashrom
    participant Flash as "Flash Chip"
    
    Flashrom->>Flash: Reset chip (0xF0)
    Flashrom->>Flash: Send ID Entry command sequence (0xAA to 0x5555, 0x55 to 0x2AAA, 0x90 to 0x5555)
    Flash-->>Flashrom: Read manufacturer ID from address 0x00
    Flash-->>Flashrom: Read device ID from address 0x01
    Flashrom->>Flash: Send ID Exit command (0xF0)
    Flashrom->>Flashrom: Compare IDs with database
```

Sources: [jedec.c:184-283]()

### SFDP Method (Serial Flash Discoverable Parameters)

The SFDP method is used for newer SPI flash chips that support the JEDEC SFDP standard. This method allows for advanced parameter discovery, including memory size, erase block size, and other capabilities.

When a chip is identified as "SFDP-capable", flashrom can read the SFDP tables to automatically configure itself for the chip's specific features, even if the exact chip model isn't in the database.

Sources: [flashchips.c:97-117]()

## Flash Chip Database

Flashrom maintains an extensive database of flash chips in the `flashchips[]` array. Each entry contains detailed information about a specific flash chip, including:

- Vendor name
- Chip name
- Supported bus types
- Manufacturer ID and model ID
- Total size and page size
- Test status
- Supported operations and programming functions
- Block erase layout and sizes

```c
struct flashchip {
    const char *vendor;
    const char *name;
    enum chipbustype bustype;
    uint32_t manufacture_id;
    uint32_t model_id;
    uint32_t total_size;
    uint32_t page_size;
    struct tested tested;
    int (*probe) (struct flashctx *flash);
    int probe_timing;
    struct block_eraser block_erasers[MAX_ERASEFUNCTIONS];
    int (*printlock) (struct flashctx *flash);
    int (*unlock) (struct flashctx *flash);
    int (*write) (struct flashctx *flash, const uint8_t *buf, unsigned int start, unsigned int len);
    int (*read) (struct flashctx *flash, uint8_t *buf, unsigned int start, unsigned int len);
    struct voltage voltage;
    uint16_t feature_bits;
};
```

Sources: [flashchips.c:33-56]()

### Generic Entries

The database includes special "generic" entries to handle chips that are not explicitly listed:

1. **SFDP-capable chip**: For chips that support SFDP, allowing automatic configuration
2. **Unknown vendor-specific SPI chips**: For chips with known manufacturer IDs but unknown model IDs
3. **Generic SPI chip (RDID/REMS)**: Last-resort fallbacks for unknown chips using common identification methods

Sources: [flashchips.c:97-117](), [flashchips.c:142-300]()

## Identification Process in Detail

```mermaid
flowchart TB
    subgraph "Flashrom Identification Flow"
        Start["flashrom initialization"] --> PrepareProbe["Prepare programmer"]
        PrepareProbe --> ProbeFlash["Call probe_flash()"]
        
        ProbeFlash --> GetChipList["Get list of supported chips"]
        
        GetChipList --> IterateChips["For each potential chip match"]
        
        subgraph "Chip Testing Loop"
            IterateChips --> CheckBusType["Check if chip bustype matches programmer"]
            CheckBusType -->|"Yes"| TryProbe["Try chip's probe function"]
            CheckBusType -->|"No"| NextChip["Try next chip"]
            
            TryProbe --> ProbeResult{"Probe result?"}
            ProbeResult -->|"Success"| ChipFound["Chip identified!"]
            ProbeResult -->|"Failure"| NextChip
            NextChip --> IterateChips
        end
        
        ChipFound --> SetupFlashContext["Setup flashctx with chip info"]
        SetupFlashContext --> End["Return identified chip"]
    end
```

Sources: [spi25.c:144-173](), [jedec.c:184-283]()

The identification process follows these steps:

1. **Initialize the programmer interface** (SPI, parallel, etc.)
2. **Get list of supported chips** from the flashchips database
3. **For each potential chip**:
   - Check if the chip's bus type matches the programmer
   - Try the chip's probe function (RDID, JEDEC, etc.)
   - If successful, the chip is identified
4. **If no chip is identified**, try generic fallback entries

### SPI Flash Identification Details

For SPI flash chips, the identification typically begins with the RDID command (0x9F), which returns a 3 or 4-byte response:

- Byte 0: Manufacturer ID
- Bytes 1-2/3: Device ID (can be 16-bit or 24-bit)

The manufacturer ID often follows the JEDEC standard for vendor IDs, and the device ID is vendor-specific. Flashrom compares these values with its database to find a match.

If RDID fails, flashrom can try alternative methods:

1. **REMS command (0x90)**: Returns a 2-byte manufacturer/device ID
2. **RES command (0xAB)**: Returns a 1-byte electronic signature
3. **RES with additional bytes**: Some chips return 2-3 bytes with RES
4. **AT25F RDID**: Special command for certain Atmel chips

Sources: [spi25.c:49-302]()

### JEDEC Flash Identification Details

For parallel flash chips using the JEDEC standard, the identification process is:

1. Reset the chip with command 0xF0
2. Send the JEDEC ID Entry command sequence:
   - Write 0xAA to address 0x5555
   - Write 0x55 to address 0x2AAA
   - Write 0x90 to address 0x5555
3. Read the manufacturer ID from address 0x00
4. Read the device ID from address 0x01
5. Send the JEDEC ID Exit command (0xF0)
6. Compare the IDs with the database

Some chips use shifted addressing or have different command sequences, which flashrom handles with the `FEATURE_ADDR_SHIFTED` and `FEATURE_ADDR_MASK` flags.

Sources: [jedec.c:89-107](), [jedec.c:184-283]()

## Special Cases in Chip Identification

### Continuation IDs

Some flash chips use "continuation codes" for their IDs. If the manufacturer ID byte is 0x7F, it means the ID continues in the next byte. This allows for extended manufacturer IDs beyond the standard 8-bit range.

```c
if (id1 == 0x7F) {
    largeid1 <<= 8;
    id1 = chip_readb(flash, bios + 0x100);
    largeid1 |= id1;
}
```

Sources: [spi25.c:117-136](), [jedec.c:228-241]()

### Parity Checking

Many JEDEC-compliant flash chips include odd parity in their manufacturer IDs for error detection. Flashrom checks this parity bit to validate the identification data:

```c
if (!oddparity(id1))
    msg_cdbg(", id1 parity violation");
```

Sources: [spi25.c:118-119](), [jedec.c:31-36](), [jedec.c:256-257]()

### Generic Matching

For chips that cannot be precisely identified, flashrom provides three levels of generic matching:

1. **Exact vendor and device match**: Both manufacturer_id and model_id match
2. **Vendor-only match**: Manufacturer ID matches and chip has `GENERIC_DEVICE_ID`
3. **Any-vendor match**: Chip has `GENERIC_MANUF_ID` and the detected ID isn't 0xFF or 0x00

```c
if (id1 == chip->manufacture_id && id2 == chip->model_id)
    return 1;
if (id1 == chip->manufacture_id && GENERIC_DEVICE_ID == chip->model_id)
    return 1;
if (GENERIC_MANUF_ID == chip->manufacture_id && id1 != 0xff && id1 != 0x00)
    return 1;
```

Sources: [spi25.c:139-155]()

## SFDP Support

The Serial Flash Discoverable Parameters (SFDP) standard allows newer flash chips to self-describe their capabilities. When a chip supports SFDP, flashrom can:

1. Read the SFDP parameter tables
2. Discover the chip's exact size, sector layout, and supported commands
3. Configure the appropriate read/write/erase operations

This allows flashrom to support new chips even if they're not explicitly in the database, as long as they conform to the SFDP standard.

Sources: [flashchips.c:97-117]()

## Handling Multiple Identification Methods

The probe functions for each chip are designed to try the most appropriate identification method first, but flashrom also has fallback mechanisms:

1. If a chip doesn't respond to RDID, try REMS
2. If REMS fails, try RES
3. If all standard methods fail, try chip-specific methods

The code includes logic to avoid using RES if RDID or REMS returned valid data, as RES is less reliable for unique identification.

Sources: [spi25.c:200-240]()

## ID Caching

To improve performance, flashrom caches the results of identification commands. This prevents the need to repeatedly send the same commands to the flash chip during the identification process.

```c
static struct {
    bool is_cached;
    unsigned char bytes[4];
} id_cache[NUM_ID_TYPES];
```

Sources: [spi25.c:38-41](), [spi25.c:43-47]()

## Conclusion

Flash chip identification is a complex process that involves multiple standardized and vendor-specific methods. Flashrom's implementation is robust and includes fallback mechanisms and special case handling to support a wide range of flash chips, even those not explicitly listed in its database.

Understanding this process is essential for debugging identification issues and adding support for new flash chips to the flashrom project.

---

# Page: Core Program Flow

# Core Program Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [flashrom.c](flashrom.c)
- [include/flash.h](include/flash.h)
- [layout.c](layout.c)
- [udelay.c](udelay.c)

</details>



This document explains the main execution flow and operation of the flashrom utility. It covers the initialization process, programmer setup, flash chip identification, and the execution of operations like reading, writing, and erasing. For information about specific operations like reading or writing, see [Read, Write, and Erase Operations](#3.1). For information about layout management, see [Layout Management](#3.2).

## Overview of Execution Flow

Flashrom follows a structured execution flow from program invocation to completion:

```mermaid
flowchart TD
    A["Program Start"] --> B["Command Line Parsing"]
    B --> C["Programmer Initialization"]
    C --> D["Flash Chip Probing"]
    D --> E["Operation Setup"]
    E --> F["Operation Execution\n(Read/Write/Erase/Verify)"]
    F --> G["Operation Finalization"]
    G --> H["Program Shutdown"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H defaultStyle;
```

Sources: [flashrom.c:133-188](), [cli_classic.c:1046-1568]()

## Command Line Processing

The command-line interface is the primary entry point for flashrom. It processes arguments to determine which operations to perform and how to configure them.

```mermaid
flowchart TD
    A["main()"] --> B["parse_options()"]
    B --> C["Check for Required Arguments"]
    C --> D["Initialize Logging"]
    D --> E["Open Layout File (if specified)"]
    E --> F["Process Include Arguments"]
    F --> G["Initialize Programmer"]
    G --> H["Execute Operations"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H defaultStyle;
```

The main function parses command-line options, determines the operations to perform (read, write, verify, erase), and sets up the necessary environment. Command-line options include:

- `-r/--read`: Read from flash to file
- `-w/--write`: Write to flash from file
- `-v/--verify`: Verify flash contents against file
- `-E/--erase`: Erase flash memory
- `-p/--programmer`: Specify which programmer to use
- `-c/--chip`: Specify the chip to probe for
- `-l/--layout`: Specify a layout file for operations
- `-i/--include`: Specify regions to operate on

Sources: [cli_classic.c:784-1035](), [cli_classic.c:107-181]()

## Programmer Initialization

The programmer is the interface between flashrom and the physical flash chip. It needs to be initialized before any operations can take place.

```mermaid
flowchart TD
    A["programmer_init()"] --> B["Set Default Values"]
    B --> C["Initialize max_rom_decode"]
    C --> D["Set flashbase"]
    D --> E["Allow registering shutdown functions"]
    E --> F["Call programmer's init function"]
    F --> G["Check for unhandled parameters"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G defaultStyle;
```

Key aspects of programmer initialization:

1. Sets up default values for global variables
2. Configures memory mapping parameters
3. Enables registration of functions to be called during shutdown
4. Calls the specific initialization function for the selected programmer
5. Validates that all programmer parameters have been handled

Sources: [flashrom.c:133-188]()

## Flash Chip Probing and Identification

After programmer initialization, flashrom needs to identify the flash chip to perform operations correctly. This is done through the `probe_flash()` function.

```mermaid
flowchart TD
    A["probe_flash()"] --> B["Iterate Through flashchips Array"]
    B --> C["Check Bus Compatibility"]
    C --> D{"Chip Matches Requested?"}
    D -->|"Yes"| E["Allocate flashctx"]
    D -->|"No"| B
    E --> F["map_flash()"]
    F --> G["Call Chip's probe Function"]
    G --> H{"Probe Successful?"}
    H -->|"Yes"| I["Setup Chip Configuration"]
    H -->|"No"| J["Unmap & Try Next Chip"]
    J --> B
    I --> K["Return Success"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K defaultStyle;
```

The probing process:

1. Iterates through a database of known flash chips
2. Checks that the chip's bus type is compatible with the programmer
3. Maps the chip's memory for access
4. Calls the appropriate probe function for the chip (JEDEC, SPI RDID, etc.)
5. If successful, initializes the chip's configuration
6. If unsuccessful, unmaps memory and tries the next chip

Sources: [flashrom.c:1107-1198]()

## Memory Mapping

Flash memory must be mapped into the program's address space before operations can be performed.

```mermaid
flowchart TD
    A["map_flash()"] --> B["Initialize Virtual Pointers"]
    B --> C{"Chip Size > 0?"}
    C -->|"No"| D["Return Success"]
    C -->|"Yes"| E["Calculate Base Address"]
    E --> F["Call master_map_flash_region()"]
    F --> G{"Mapping Failed?"}
    G -->|"Yes"| H["Return Error"]
    G -->|"No"| I["Set physical/virtual Memory"]
    I --> J{"Chip Has Registers?"}
    J -->|"Yes"| K["Map Register Space"]
    J -->|"No"| D
    K --> D

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K defaultStyle;
```

Key aspects of memory mapping:

1. Calculates the base address for the flash chip
2. Maps the flash memory into the program's address space
3. Optionally maps register space for chips that require it
4. Sets up physical and virtual memory pointers for later access

Sources: [flashrom.c:897-935]()

## Operation Execution

Once the flash chip is identified and mapped, flashrom can perform the requested operations.

### Reading

```mermaid
flowchart TD
    A["do_read()"] --> B["Allocate Buffer"]
    B --> C["Call flashrom_image_read()"]
    C --> D["Get Flash Regions"]
    D --> E{"Any Unreadable Regions?"}
    E -->|"Yes"| F["Skip or Fill with Erased Value"]
    E -->|"No"| G["Read Each Region"]
    F --> H["Write to Files"]
    G --> H
    H --> I["Free Buffer & Return"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I defaultStyle;
```

Sources: [cli_classic.c:637-669](), [flashrom.c:591-632]()

### Writing

```mermaid
flowchart TD
    A["do_write()"] --> B["Allocate Buffers"]
    B --> C["Read Content from Files"]
    C --> D["Read Reference Content if Needed"]
    D --> E["Call flashrom_image_write()"]
    E --> F["Check for Unwritable Regions"]
    F --> G["Get Write Range"]
    G --> H{"Need Erase?"}
    H -->|"Yes"| I["Erase Required Blocks"]
    H -->|"No"| J["Write Content"]
    I --> J
    J --> K["Verify if Requested"]
    K --> L["Free Buffers & Return"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K,L defaultStyle;
```

Sources: [cli_classic.c:670-736](), [flashrom.c:1035-1073]()

### Verification

```mermaid
flowchart TD
    A["do_verify()"] --> B["Allocate Buffer"]
    B --> C["Read Content from Files"]
    C --> D["Call flashrom_image_verify()"]
    D --> E["For Each Region"]
    E --> F{"Region Readable?"}
    F -->|"No"| G["Skip or Error"]
    F -->|"Yes"| H["Read Flash Content"]
    H --> I["Compare with Expected"]
    I --> J["Report Differences"]
    J --> K["Free Buffer & Return"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K defaultStyle;
```

Sources: [cli_classic.c:708-736](), [flashrom.c:641-705]()

### Erasing

```mermaid
flowchart TD
    A["erase_flash()"] --> B["Find Usable Erasers"]
    B --> C["Select Best Eraser"]
    C --> D["For Each Region"]
    D --> E{"Region Writable?"}
    E -->|"No"| F["Skip Region"]
    E -->|"Yes"| G["Calculate Blocks to Erase"]
    G --> H["Call Block Erase Function"]
    H --> I["Update Progress"]
    I --> J["Return Success/Failure"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J defaultStyle;
```

Sources: [erasure_layout.c]() (Not shown in provided files, but referenced)

## Layout Management

Flashrom allows operations on specific regions of the flash chip through layout management.

```mermaid
flowchart TD
    A["Layout System"] --> B["Default Layout\n(Entire Flash)"]
    A --> C["Custom Layout\n(User-defined Regions)"]
    
    B --> D["flashrom_layout_new()"]
    C --> E["layout_from_file()"]
    
    D --> F["flashrom_layout_add_region()"]
    E --> F
    
    F --> G["Include/Exclude\nRegions for Operations"]
    G --> H["flashrom_layout_include_region()"]
    G --> I["flashrom_layout_exclude_region()"]
    
    H --> J["Operations Target\nOnly Included Regions"]
    I --> J

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J defaultStyle;
```

The layout system allows:

1. Creating a default layout covering the entire flash
2. Loading custom layouts from files
3. Including or excluding specific regions for operations
4. Extracting specific regions to separate files

Sources: [layout.c:38-499](), [flashrom.c:979-988]()

## Program Shutdown and Cleanup

Flashrom has a structured shutdown process to ensure all resources are properly released.

```mermaid
flowchart TD
    A["finalize_flash_access()"] --> B["Restore Chip State"]
    A --> C["unmap_flash()"]
    
    C --> D["Unmap Flash Memory"]
    C --> E["Unmap Register Space"]
    
    F["programmer_shutdown()"] --> G["Disable Registration"]
    G --> H["For Each Registered Function"]
    H --> I["Call Shutdown Function"]
    I --> J["Clean Up Resources"]
    
    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J defaultStyle;
```

Key aspects of shutdown:

1. Restoring the chip to a known good state
2. Unmapping flash memory and register space
3. Calling all registered shutdown functions
4. Releasing allocated resources

Sources: [flashrom.c:196-209](), [flashrom.c:882-895]()

## Error Handling and Progress Reporting

Flashrom has robust error handling and progress reporting mechanisms throughout its operation.

```mermaid
flowchart LR
    A["Operation Functions"] --> B["Return Status Codes"]
    A --> C["Error Messages"]
    
    D["Progress Tracking"] --> E["init_progress()"]
    D --> F["update_progress()"]
    
    E --> G["Progress Callback"]
    F --> G
    
    G --> H["CLI Progress Display"]
    G --> I["Library API Progress"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I defaultStyle;
```

Error handling includes:

1. Consistent return codes across functions
2. Detailed error messages through logging functions
3. Proper cleanup on error paths

Progress reporting includes:

1. Initializing progress counters for operations
2. Updating progress during long-running operations
3. Callback mechanism for different interfaces

Sources: [flashrom.c:768-769](), [libflashrom.c]() (Not shown in provided files, but referenced)

## Interaction Between Components

The following diagram shows how the different components of flashrom interact during normal operation:

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface\n(cli_classic.c)"]
    CLI --> Core["Core Logic\n(flashrom.c)"]
    Core --> Probe["Chip Probing\n(probe_*)"]
    Core --> Map["Memory Mapping"]
    Core --> Operations["Operations\n(read, write, erase, verify)"]
    
    Probe --> FlashDB["Flashchips Database"]
    Operations --> Layout["Layout System\n(layout.c)"]
    
    Core --> Programmer["Programmer Interface"]
    Programmer --> Masters["Bus Masters\n(SPI, Parallel, etc)"]
    Masters --> Hardware["Flash Chip Hardware"]
    
    Operations --> Progress["Progress Reporting"]
    Operations --> ErrorHandling["Error Handling"]
    
    classDef defaultStyle stroke-width:1px,stroke:#333;
    class User,CLI,Core,Probe,Map,Operations,FlashDB,Layout,Programmer,Masters,Hardware,Progress,ErrorHandling defaultStyle;
```

Sources: [flashrom.c](), [cli_classic.c](), [layout.c](), [include/flash.h]()

## Timing and Delays

Flashrom uses a delay mechanism for operations that require precise timing:

```mermaid
flowchart TD
    A["programmer_delay()"] --> B{"Flash Context Available?"}
    B -->|"Yes"| C{"SPI Bus?"}
    B -->|"No"| D["default_delay()"]
    
    C -->|"Yes"| E{"Has SPI delay function?"}
    C -->|"No"| F{"Parallel Bus?"}
    
    E -->|"Yes"| G["Call SPI delay function"]
    E -->|"No"| D
    
    F -->|"Yes"| H{"Has Parallel delay function?"}
    F -->|"No"| I{"PROG Bus?"}
    
    H -->|"Yes"| J["Call Parallel delay function"]
    H -->|"No"| D
    
    I -->|"Yes"| K{"Has Opaque delay function?"}
    I -->|"No"| D
    
    K -->|"Yes"| L["Call Opaque delay function"]
    K -->|"No"| D
    
    D --> M{"Delay < min_sleep?"}
    M -->|"Yes"| N["Busy wait with clock"]
    M -->|"No"| O["Sleep function"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O defaultStyle;
```

The delay mechanism:

1. Uses the most appropriate delay function based on the programmer type
2. Falls back to a default implementation if no specific function is available
3. For short delays, uses a busy-wait approach for precision
4. For longer delays, uses the system's sleep function

Sources: [flashrom.c:263-295](), [udelay.c:85-114]()

## Function Call Hierarchy

The following table shows the hierarchy of key function calls in flashrom's core program flow:

| Level | Function | Description |
|-------|----------|-------------|
| 1 | `main()` | Program entry point |
| 2 | &nbsp;&nbsp;`parse_options()` | Parse command-line arguments |
| 2 | &nbsp;&nbsp;`print_version()` | Print program version |
| 2 | &nbsp;&nbsp;`programmer_init()` | Initialize selected programmer |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`prog->init()` | Call programmer-specific init |
| 2 | &nbsp;&nbsp;`probe_flash()` | Identify flash chip |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`map_flash()` | Map flash memory |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`lookup_probe_func_ptr()` | Get probe function |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`probe_func()` | Call chip-specific probe |
| 2 | &nbsp;&nbsp;`do_read()`, `do_write()`, etc. | Perform requested operation |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`read_flash()`, `write_flash()`, etc. | Low-level operations |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`lookup_read_func_ptr()`, etc. | Get operation function pointer |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`read_func()`, etc. | Call chip-specific function |
| 2 | &nbsp;&nbsp;`unmap_flash()` | Unmap flash memory |
| 2 | &nbsp;&nbsp;`programmer_shutdown()` | Shutdown programmer |

Sources: [flashrom.c](), [cli_classic.c:1046-1568]()

---

# Page: Read, Write, and Erase Operations

# Read, Write, and Erase Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [flashrom.c](flashrom.c)
- [include/flash.h](include/flash.h)
- [layout.c](layout.c)
- [udelay.c](udelay.c)

</details>



This page documents the core operations that flashrom performs on flash chips: reading, writing, and erasing. These operations form the foundation of flashrom's functionality, allowing users to interact with the content of flash memory chips. For information about how flashrom organizes flash memory into regions, see [Layout Management](#3.2).

## Overview of Core Operations

Flashrom implements three primary operations for interacting with flash memory:

1. **Reading** - Retrieving data from the flash chip
2. **Writing** - Programming new data to the flash chip
3. **Erasing** - Clearing content from the flash chip (generally setting to all 1s or all 0s)

These operations form a layered architecture where high-level functions provide policy decisions and error handling, while lower-level functions implement the hardware-specific operations.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        CLI["CLI Commands\n(read/write/erase)"]
        API["libflashrom API"]
    end

    subgraph "High-Level Operations Layer"
        read_flash["read_flash()"]
        write_flash["write_flash()"]
        erase_flash["erase_flash()"]
        verify_range["verify_range()"]
    end

    subgraph "Implementation Layer"
        read_func["Chip-specific read_func\n(SPI_CHIP_READ, READ_MEMMAPPED, etc.)"]
        write_func["Chip-specific write_func\n(WRITE_JEDEC, SPI_CHIP_WRITE256, etc.)"]
        erase_func["Chip-specific erase_func\n(SPI_BLOCK_ERASE_*, JEDEC_SECTOR_ERASE, etc.)"]
    end

    subgraph "Hardware Access Layer"
        programmer["Programmer Interface\n(SPI/parallel masters)"]
    end

    CLI --> API
    API --> read_flash
    API --> write_flash
    API --> erase_flash
    
    read_flash --> read_func
    write_flash --> write_func
    erase_flash --> erase_func
    
    read_func --> programmer
    write_func --> programmer
    erase_func --> programmer
    
    programmer --> Hardware["Flash Chip Hardware"]
```

Sources: [flashrom.c:591-632](), [flashrom.c:1034-1073](), [flashrom.c:407-461]()

## Common Aspects of Flash Operations

### Region Protection and Skipping

All operations (read, write, erase) must respect protected regions of flash memory. Flashrom handles this with the following approaches:

1. **Permission Checking**: Operations check if regions are readable/writable before proceeding
2. **Skipping Strategy**: The `skip_unreadable_regions` and `skip_unwritable_regions` flags determine whether to:
   - Skip protected regions (continuing with the rest of the operation)
   - Abort the entire operation when a protected region is encountered

```mermaid
flowchart TD
    start["Start Operation\n(read/write/erase)"]
    check_region["Check Region Protection"]
    is_protected{"Is Region\nProtected?"}
    should_skip{"Skip Protected\nRegions?"}
    perform["Perform Operation\non Region"]
    skip["Skip Region"]
    abort["Abort Operation"]
    next_region["Process Next Region"]
    
    start --> check_region
    check_region --> is_protected
    
    is_protected -- "Yes" --> should_skip
    is_protected -- "No" --> perform
    
    should_skip -- "Yes" --> skip
    should_skip -- "No" --> abort
    
    perform --> next_region
    skip --> next_region
```

Sources: [flashrom.c:591-632](), [flashrom.c:1034-1073](), [flashrom.c:386-401]()

### Flash Region Information

Flash regions are queried using the `get_flash_region` function, which provides information such as:

- Region name
- Start and end addresses
- Read and write protection status

Every operation uses this information to determine if it can proceed with a specific region of the flash.

Sources: [flashrom.c:371-384]()

## Read Operation

The read operation retrieves data from a flash chip and stores it in a buffer.

### Read Operation Flow

```mermaid
flowchart TD
    start["read_flash()"]
    get_region["Get Flash Region Information"]
    check_read_prot{"Region\nRead Protected?"}
    skip_check{"Skip Unreadable\nRegions?"}
    read_region["Read Region from Flash"]
    fill_erased["Fill with Erased Value"]
    error["Return Error"]
    next_region["Process Next Region"]
    done["Operation Complete"]
    
    start --> get_region
    get_region --> check_read_prot
    
    check_read_prot -- "Yes" --> skip_check
    check_read_prot -- "No" --> read_region
    
    skip_check -- "Yes" --> fill_erased
    skip_check -- "No" --> error
    
    read_region --> next_region
    fill_erased --> next_region
    
    next_region --> done
    error --> done
```

### Implementation Details

1. The read operation is implemented in `read_flash()`, which orchestrates the entire process.
2. For each region to be read:
   - Flash region information is retrieved with `get_flash_region()`
   - If the region is read-protected:
     - If `skip_unreadable_regions` is set, the region is filled with the erased value (typically 0xFF)
     - Otherwise, the operation aborts with an error
   - For readable regions, the appropriate read function is called
3. The chip-specific read function is determined using `lookup_read_func_ptr()`

The read function implementations are defined as enums in `flash.h` and include:
- `SPI_CHIP_READ` - Standard SPI flash read
- `READ_MEMMAPPED` - Reading from memory-mapped flash
- `READ_OPAQUE` - Reading via opaque interfaces
- `SPI_READ_AT45DB` - AT45DB-specific SPI read

Sources: [flashrom.c:591-632](), [flash.h:292-305]()

## Write Operation

The write operation programs data into the flash chip. For most flash chips, this requires the target area to be erased first, as flash memory can only transition from 1→0 (or 0→1 for chips with `FEATURE_ERASED_ZERO`).

### Write Operation Flow

```mermaid
flowchart TD
    start["write_flash()"]
    check_regions["Check for Unwritable Regions"]
    regions_check{"Any Unwritable\nRegions?"}
    get_region["Get Flash Region Information"]
    check_write_prot{"Region\nWrite Protected?"}
    skip_check{"Skip Unwritable\nRegions?"}
    write_region["Write Region to Flash"]
    skip_region["Skip Region"]
    error["Return Error"]
    next_region["Process Next Region"]
    done["Operation Complete"]
    
    start --> check_regions
    check_regions --> regions_check
    
    regions_check -- "Yes & !skip_unwritable_regions" --> error
    regions_check -- "No or (Yes & skip_unwritable_regions)" --> get_region
    
    get_region --> check_write_prot
    
    check_write_prot -- "Yes" --> skip_region
    check_write_prot -- "No" --> write_region
    
    write_region --> next_region
    skip_region --> next_region
    
    next_region -- "More Regions" --> get_region
    next_region -- "No More Regions" --> done
```

### Implementation Details

1. The write operation is implemented in `write_flash()`.
2. If `skip_unwritable_regions` is not set, the function first checks if any protected regions will be written to using `check_for_unwritable_regions()`.
3. For each region to be written:
   - Flash region information is retrieved with `get_flash_region()`
   - If the region is write-protected, it's skipped
   - For writable regions, the appropriate write function is called
4. The chip-specific write function is determined using `lookup_write_func_ptr()`

The write function implementations include:
- `WRITE_JEDEC` - Standard JEDEC write
- `SPI_CHIP_WRITE256` - SPI flash write with 256-byte pages
- `SPI_CHIP_WRITE1` - SPI flash byte-by-byte write
- `SPI_WRITE_AAI` - SPI Auto Address Increment write

Sources: [flashrom.c:1034-1073](), [flash.h:269-286]()

## Erase Operation

The erase operation clears regions of flash memory, typically setting all bits to 1 (or to 0 for chips with `FEATURE_ERASED_ZERO`).

### Erase Block Structure

Flash chips typically organize erasable areas into blocks of specific sizes. Each chip may support multiple erase functions and block sizes:

```mermaid
flowchart TD
    chip["Flash Chip"]
    
    subgraph "Erase Functions"
        ef1["Erase Function 1\n(e.g., Sector Erase)"]
        ef2["Erase Function 2\n(e.g., Block Erase)"]
        ef3["Erase Function 3\n(e.g., Chip Erase)"]
    end
    
    subgraph "Block Organization"
        eb1["4KB Sectors"]
        eb2["32KB/64KB Blocks"]
        eb3["Entire Chip"]
    end
    
    chip --- ef1
    chip --- ef2
    chip --- ef3
    
    ef1 --- eb1
    ef2 --- eb2
    ef3 --- eb3
```

### Erase Granularity

Different chips support different erase sizes. The `block_erasers` array in the `flashchip` structure defines up to 8 different erase functions with their respective block sizes.

```
struct flashchip {
    // ...
    struct block_eraser {
        struct eraseblock {
            unsigned int size;  // Eraseblock size in bytes
            unsigned int count; // Number of contiguous blocks with that size
        } eraseblocks[NUM_ERASEREGIONS];
        enum block_erase_func block_erase;
    } block_erasers[NUM_ERASEFUNCTIONS];
    // ...
}
```

Sources: [flash.h:487-499]()

### Erase Function Mapping

Erase functions are implemented as enumerated values that map to actual function pointers:

```mermaid
flowchart LR
    subgraph "Erase Function Enum"
        e1["SPI_BLOCK_ERASE_20"]
        e2["SPI_BLOCK_ERASE_52"]
        e3["SPI_BLOCK_ERASE_60"]
        e4["SPI_BLOCK_ERASE_C7"]
        e5["JEDEC_CHIP_BLOCK_ERASE"]
    end
    
    subgraph "Function Pointers"
        f1["spi_block_erase_20()"]
        f2["spi_block_erase_52()"]
        f3["spi_block_erase_60()"]
        f4["spi_block_erase_c7()"]
        f5["erase_chip_block_jedec()"]
    end
    
    e1 --> f1
    e2 --> f2
    e3 --> f3
    e4 --> f4
    e5 --> f5
    
    lookup["lookup_erase_func_ptr()"]
    
    lookup --> e1
    lookup --> e2
    lookup --> e3
    lookup --> e4
    lookup --> e5
```

The `lookup_erase_func_ptr()` function maps from the enum to the actual function implementation.

Sources: [flashrom.c:408-461]()

## Verification Process

After writing or erasing, flashrom typically performs verification to ensure the operation succeeded.

### Verification Flow

The `verify_range()` function compares the content of the flash against an expected buffer:

```mermaid
flowchart TD
    start["verify_range()"]
    get_region["Get Flash Region Information"]
    check_prot{"Region Protected\nand Skip Enabled?"}
    read_prot{"Region\nRead Protected?"}
    read_flash["Read Flash Region"]
    compare["Compare with Expected Data"]
    matches{"Data\nMatches?"}
    next_region["Process Next Region"]
    done["Return Success"]
    error["Return Error"]
    
    start --> get_region
    get_region --> check_prot
    
    check_prot -- "Yes" --> next_region
    check_prot -- "No" --> read_prot
    
    read_prot -- "Yes" --> error
    read_prot -- "No" --> read_flash
    
    read_flash --> compare
    compare --> matches
    
    matches -- "Yes" --> next_region
    matches -- "No" --> error
    
    next_region -- "More Regions" --> get_region
    next_region -- "No More Regions" --> done
```

The verification process:
1. Reads regions from the flash
2. Compares them with expected values
3. Reports differences if found

For erase verification, the comparison is against the erased value (typically 0xFF or 0x00 depending on the chip).

Sources: [flashrom.c:641-705](), [flashrom.c:534-549]()

## Need for Erase Before Write

Most flash chips require erasing before writing, as individual bits can only be programmed in one direction (from 1→0 or 0→1, depending on the chip).

The `need_erase()` function determines if an erase is needed before writing by comparing:
- Current content (`have`)
- Desired content (`want`)
- Write granularity of the chip

```mermaid
flowchart TD
    start["need_erase()"]
    check_gran{"What is the\nWrite Granularity?"}
    
    check_1bit["Check if bits can be\nset without erase"]
    check_1byte["Check if bytes can be\nwritten without erase"]
    check_Nbytes["Check if N-byte chunks\ncan be written without erase"]
    implicit["No erase needed\n(Implicit erase)"]
    
    result_yes["Erase needed"]
    result_no["No erase needed"]
    
    start --> check_gran
    
    check_gran -- "1-bit" --> check_1bit
    check_gran -- "1-byte" --> check_1byte
    check_gran -- "N-bytes" --> check_Nbytes
    check_gran -- "Implicit erase" --> implicit
    
    check_1bit -- "Can't set all bits" --> result_yes
    check_1bit -- "Can set all bits" --> result_no
    
    check_1byte -- "Some bytes not erased" --> result_yes
    check_1byte -- "All bytes erased or matching" --> result_no
    
    check_Nbytes -- "Some chunks not erased" --> result_yes
    check_Nbytes -- "All chunks erased or matching" --> result_no
    
    implicit --> result_no
```

Different write granularities require different erase checks:
- `WRITE_GRAN_1BIT`: Check if any bit that needs to be 1 in `want` is 0 in `have`
- `WRITE_GRAN_1BYTE`: Check if any byte that differs is not in erased state
- `WRITE_GRAN_*BYTES`: Check if any chunk that differs has any non-erased bytes

Sources: [flashrom.c:724-790]()

## Performance Optimization: Incremental Writes

To optimize write operations, flashrom only writes regions that differ from the current content:

1. `get_next_write()` finds the next contiguous range that needs to be written
2. This avoids unnecessary writes to regions that already contain the correct data

This optimization is important because:
- Flash memory has limited write cycles
- Writing takes significantly more time than reading
- It minimizes the risk of failure during programming

Sources: [flashrom.c:814-880]()

## Programmer-Specific Timing

Flash operations often require precise timing. The `programmer_delay()` function provides a standardized way to implement delays that may be programmer-specific:

```mermaid
flowchart TD
    start["programmer_delay()"]
    check_bus{"Which Bus Type?"}
    
    spi["Use SPI programmer delay"]
    parallel["Use parallel programmer delay"]
    opaque["Use opaque programmer delay"]
    default["Use default_delay()"]
    
    start --> check_bus
    
    check_bus -- "SPI with custom delay" --> spi
    check_bus -- "Parallel with custom delay" --> parallel
    check_bus -- "Opaque with custom delay" --> opaque
    check_bus -- "No custom delay" --> default
```

The default delay implementation varies by platform but generally uses:
- High-precision clock-based waiting for short delays
- Sleep functions for longer delays

This ensures that flash operations respect the timing requirements of the specific flash chip being used.

Sources: [flashrom.c:263-295](), [udelay.c:86-104]()

---

# Page: Layout Management

# Layout Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [include/flash.h](include/flash.h)
- [layout.c](layout.c)
- [udelay.c](udelay.c)

</details>



## Overview

Layout Management in flashrom provides mechanisms for dividing a flash chip into logical regions and selectively operating on those regions. This allows users to read, write, or verify only specific parts of the flash memory, which is essential for operations like BIOS updates where certain regions must be preserved.

The layout system supports defining regions through different methods including static layout files, Intel Firmware Descriptor (IFD), and Firmware Map (FMAP) formats. For flash chip organization and technical details, see [Flash Chip Database and Operations](#2).

Sources: [layout.c:1-36](), [include/flash.h:20-36]()

## Layout Data Model

The layout management system is built around three key data structures:

```mermaid
classDiagram
    class flashrom_layout {
        +romentry* head
    }
    class romentry {
        +romentry* next
        +bool included
        +char* file
        +flash_region region
    }
    class flash_region {
        +size_t start
        +size_t end
        +char* name
    }
    
    flashrom_layout "1" --> "many" romentry: contains
    romentry "1" --> "1" flash_region: has
```

- **flashrom_layout**: The root structure that contains a linked list of ROM entries
- **romentry**: Represents a region in the flash memory with inclusion status and associated file
- **flash_region**: Defines the boundaries and name of a region within the flash memory

Sources: [layout.c:28-36](), [layout.c:412-418]()

## Layout Sources

Flashrom supports multiple sources for layout information:

```mermaid
flowchart TD
    subgraph "Layout Sources"
        LayoutFile["Layout File\n(text file with regions)"]
        IFD["Intel Firmware Descriptor\n(IFD)"]
        FMAP["Firmware Map\n(FMAP)"]
        CLI["Command Line\n(-i arguments)"]
    end
    
    LayoutFile --> Parser["layout_from_file()"]
    IFD --> IFDParser["flashrom_layout_read_from_ifd()"]
    FMAP --> FMAPParser["fmap_decode()"]
    CLI --> CLIParser["process_include_args()"]
    
    Parser --> Layout["flashrom_layout\nstructure"]
    IFDParser --> Layout
    FMAPParser --> Layout
    CLIParser --> RegionSelection["Region Selection\n(include/exclude)"]
    
    RegionSelection --> Layout
```

### 1. Layout Files

Layout files are simple text files that define regions with their start and end addresses. Each line has the format:

```
START_ADDR:END_ADDR REGION_NAME
```

Example of a layout file:
```
00000000:00008fff BOOTLOADER
00009000:0003ffff FIRMWARE
00040000:0007ffff CONFIGURATION
```

Sources: [layout.c:71-114]()

### 2. Intel Firmware Descriptor (IFD)

The IFD is a data structure in Intel platforms that defines regions in the SPI flash. Flashrom can read this structure to automatically identify regions.

### 3. Firmware Map (FMAP)

FMAP is a format used primarily by Google's ChromeOS that embeds layout information within the flash image itself.

### 4. Command Line Includes

Users can specify regions directly on the command line using the `-i` option. This approach works in conjunction with one of the above layout sources.

Sources: [cli_classic.c:144-146](), [layout.c:117-160]()

## Region Operations

### Including and Excluding Regions

```mermaid
flowchart TD
    CLI["Command Line Interface\n-i/--include option"] --> IncludeArgs["struct layout_include_args\nname, file, next"]
    IncludeArgs --> ProcessArgs["process_include_args()\nProcess region selections"]
    
    ProcessArgs --> FindRegion["romentry_exists()\nFind named region"]
    FindRegion --> MarkIncluded["include_region()\nMark region for inclusion"]
    
    LayoutOps["Layout API Operations"] --> FindByName["_layout_entry_by_name()\nFind region by name"]
    FindByName --> Include["flashrom_layout_include_region()"]
    FindByName --> Exclude["flashrom_layout_exclude_region()"]
```

When a region is included in operations, it's marked with `included = true` and optionally associated with a file for read/write operations.

Sources: [layout.c:196-228](), [layout.c:249-289](), [layout.c:463-471]()

### Reading and Writing to Specific Regions

```mermaid
flowchart TD
    ReadOp["do_read()\nRead from flash"] --> ReadBuf["Allocate buffer for flash content"]
    ReadBuf --> ReadImage["flashrom_image_read()\nRead entire flash"]
    ReadImage --> WriteToArgs["write_buf_to_include_args()\nWrite included regions to files"]
    
    WriteOp["do_write()\nWrite to flash"] --> ReadFromArgs["read_buf_from_include_args()\nRead data for included regions"]
    ReadFromArgs --> WriteImage["flashrom_image_write()\nWrite to flash"]
    
    subgraph "Region Data Flow"
        ReadBufFromFile["read_buf_from_file()\nRead file to buffer"]
        WriteBufToFile["write_buf_to_file()\nWrite buffer to file"]
        OverlapCheck["included_regions_overlap()\nCheck for region overlaps"]
    end
```

The layout system allows reading from or writing to specific regions of the flash memory, either using a single file for the entire operation or different files for different regions.

Sources: [cli_classic.c:556-736](), [layout.c:305-334]()

## Layout Management API

### Creating and Manipulating Layouts

- **flashrom_layout_new()**: Creates a new empty layout
- **flashrom_layout_add_region()**: Adds a region to a layout
- **flashrom_layout_include_region()**: Includes a region in operations
- **flashrom_layout_exclude_region()**: Excludes a region from operations
- **flashrom_layout_release()**: Frees all resources associated with a layout

Sources: [layout.c:420-499]()

### Traversing Layouts

- **layout_next()**: Gets the next region in a layout
- **layout_next_included()**: Gets the next included region
- **layout_next_included_region()**: Finds the next included region after a specific address

Sources: [layout.c:387-418]()

### Layout Utilities

- **layout_sanity_checks()**: Verifies that all regions are within chip boundaries
- **prepare_layout_for_extraction()**: Prepares layout for extracting regions to files
- **included_regions_overlap()**: Checks if included regions overlap

Sources: [layout.c:349-385]()

## Command Line Usage

The main layout-related options in flashrom's command line interface are:

| Option | Description |
|--------|-------------|
| `-l, --layout <file>` | Read ROM layout from file |
| `-i, --include <region>[:<file>]` | Include region, optionally with data from/to file |
| `--ifd` | Read layout from Intel Firmware Descriptor |
| `--fmap` | Read layout from FMAP in ROM |
| `--fmap-file <file>` | Read layout from FMAP in file |
| `-x, --extract` | Extract regions to files (with `-l` or other layout source) |

### Working with Common Layout Operations

```mermaid
sequenceDiagram
    participant User
    participant CLI as Flashrom CLI
    participant Layout as Layout System
    participant Flash as Flash Chip
    
    User->>CLI: flashrom -p programmer -l layout.txt -i region:file.bin -w
    CLI->>Layout: layout_from_file("layout.txt")
    CLI->>Layout: register_include_arg("region", "file.bin")
    CLI->>Layout: process_include_args()
    Note over Layout: Layout loaded with region marked for inclusion
    
    CLI->>Flash: Initialize flash and programmer
    CLI->>Layout: read_buf_from_include_args()
    Layout->>CLI: Return buffer with region data from file.bin
    CLI->>Flash: flashrom_image_write()
    Note over Flash: Write only the included region
```

Sources: [cli_classic.c:107-180](), [cli_classic.c:607-618](), [cli_classic.c:669-706]()

## Error Handling and Region Validation

The layout system performs several checks to ensure operations are valid:

1. **Region Existence**: Checks if specified regions exist in the layout
2. **Region Overlap**: Verifies that included regions don't overlap for write operations
3. **Boundary Checking**: Ensures regions don't exceed chip boundaries
4. **Filename Validation**: Checks that filenames are provided for region-specific operations

For write operations, overlapping regions are disallowed because it would be ambiguous which data should be written to the overlapping area.

```mermaid
flowchart TD
    Start["Operation with layout"] --> LayoutLoaded{"Layout loaded?"}
    LayoutLoaded -- Yes --> RegionsExist{"Regions exist?"}
    LayoutLoaded -- No --> Error1["Error: No layout data"]
    
    RegionsExist -- Yes --> WriteOp{"Writing?"}
    RegionsExist -- No --> Error2["Error: Invalid region"]
    
    WriteOp -- Yes --> OverlapCheck{"Regions overlap?"}
    WriteOp -- No --> ReadOp["Proceed with read operation"]
    
    OverlapCheck -- No --> FilenameCheck{"Filenames provided?"}
    OverlapCheck -- Yes --> Error3["Error: Regions overlap"]
    
    FilenameCheck -- Yes --> Proceed["Proceed with write operation"]
    FilenameCheck -- No --> Error4["Error: No filename specified"]
```

Sources: [layout.c:305-334](), [layout.c:349-372](), [cli_classic.c:291-303](), [cli_classic.c:568-590]()

## Integration with Flash Operations

When read, write, or erase operations are performed, the layout system determines which parts of the flash should be affected. This integration happens through the `flashrom_layout` structure that is part of the `flashctx` (flash context) structure.

For operations on specific regions, flashrom:

1. Loads the layout from a specified source
2. Processes include/exclude arguments
3. Validates that regions exist and are valid
4. Performs the requested operation only on included regions

The layout management system also supports extracting multiple regions to separate files with a single command using the `-x` option.

Sources: [include/flash.h:588-602](), [cli_classic.c:664-668]()

---

# Page: Hardware Platform Support

# Hardware Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [board_enable.c](board_enable.c)
- [cbtable.c](cbtable.c)
- [chipset_enable.c](chipset_enable.c)
- [dmi.c](dmi.c)
- [ich_descriptors.c](ich_descriptors.c)
- [internal.c](internal.c)
- [platform/memaccess.c](platform/memaccess.c)
- [print.c](print.c)
- [util/ich_descriptors_tool/ich_descriptors_tool.c](util/ich_descriptors_tool/ich_descriptors_tool.c)

</details>



## Purpose and Scope

This document describes how Flashrom detects and provides support for different hardware platforms when using the internal programmer. Hardware Platform Support is responsible for enabling flash ROM access on various motherboards and chipsets, applying board-specific configurations, and implementing safety measures to prevent accidental hardware damage.

For information about specific programmer interfaces (external devices), see [Programmer Interfaces](#6).

## Hardware Detection Architecture

Flashrom uses multiple mechanisms to identify the system hardware:

```mermaid
graph TD
    subgraph "Hardware Detection"
        DMI["DMI Detection"]
        CBTABLE["Coreboot Table"]
        PCI["PCI Enumeration"]
    end
    
    subgraph "Platform Support"
        BOARD["Board-specific Support"]
        CHIPSET["Chipset-specific Support"]
        SAFETY["Safety Mechanisms"]
    end
    
    DMI --> BOARD
    DMI --> SAFETY
    CBTABLE --> BOARD
    PCI --> CHIPSET
    
    BOARD --> FLASH["Flash Access"]
    CHIPSET --> FLASH
    SAFETY --> FLASH
```

### DMI Detection

The Desktop Management Interface (DMI) provides system information such as manufacturer, model, and chassis type. This information is crucial for identifying specific motherboards and detecting laptops.

```mermaid
flowchart TD
    DMI["DMI Initialization"] --> ReadDMI["Read DMI Table"]
    ReadDMI --> ExtractInfo["Extract System Information"]
    ExtractInfo --> StoreData["Store Vendor/Model Data"]
    ExtractData["Extract Chassis Type"] --> IsLaptop{"Chassis Type\nIndicates Laptop?"}
    IsLaptop -->|"Yes"| MarkLaptop["Mark as Laptop"]
    IsLaptop -->|"No"| MarkDesktop["Mark as Desktop"]
    IsLaptop -->|"Uncertain"| MarkUnknown["Mark as Unknown"]
```

Flashrom extracts these key fields from DMI:
- System manufacturer
- System product name 
- System version
- Baseboard manufacturer
- Baseboard product name
- Baseboard version
- Chassis type

DMI chassis type is especially important for laptop detection. The system checks whether the chassis type indicates a laptop (e.g., "Notebook", "Laptop", "Portable").

Sources: [dmi.c:50-96](), [dmi.c:395-422]()

### Coreboot Table Parsing

On systems running Coreboot, Flashrom can parse the Coreboot table to identify the mainboard vendor and model. This information is more reliable than DMI on Coreboot-based systems.

```mermaid
flowchart TD
    Start["Coreboot Table Parsing"] --> ScanMemory["Scan Memory for Table Signature"]
    ScanMemory --> TableFound{"Table Found?"}
    TableFound -->|"Yes"| ValidateTable["Validate Table Checksums"]
    TableFound -->|"No"| Exit["Return Not Found"]
    ValidateTable --> ExtractVendor["Extract Board Vendor"]
    ExtractVendor --> ExtractModel["Extract Board Model"]
    ExtractModel --> StoreInfo["Store Board Info"]
    StoreInfo --> End["Return Success"]
```

The process involves searching for the Coreboot table signature ("LBIO") in memory, validating checksums, and extracting the mainboard vendor and model information.

Sources: [cbtable.c:311-363]()

### PCI Enumeration

Flashrom uses PCI enumeration to identify chipsets by their vendor and device IDs. This information is used to determine which chipset-specific enabling functions to call.

## Board-Specific Enabling

Once the hardware is identified, Flashrom applies board-specific configurations required for flash access.

```mermaid
flowchart TD
    BoardEnable["Board Enable"] --> MatchBoard{"Match Board\nto Database?"}
    MatchBoard -->|"Found"| SelectEnableFunc["Select Board Enable Function"]
    MatchBoard -->|"Not Found"| DefaultConfig["Use Default Configuration"]
    SelectEnableFunc --> ConfigIO["Configure I/O Ports"]
    ConfigIO --> SetGPIO["Set GPIO Pins"]
    SetGPIO --> ConfigSuperIO["Configure Super I/O Chips"]
    ConfigSuperIO --> FlashAccess["Enable Flash Access"]
```

### GPIO Manipulation

Many motherboards require specific GPIO pins to be set to enable flash write access. Flashrom includes handlers for various chipsets:

- **Winbond Super I/O GPIO**: For boards using Winbond/Nuvoton Super I/O chips
- **ITE Super I/O GPIO**: For boards using ITE Super I/O controllers
- **Intel chipset GPIO**: For Intel chipset-based motherboards
- **NVIDIA chipset GPIO**: For NVIDIA chipset-based motherboards
- **VIA chipset GPIO**: For VIA chipset-based motherboards
- **AMD chipset GPIO**: For AMD chipset-based motherboards

For example, here's how GPIO manipulation typically works for a Winbond Super I/O:

```mermaid
sequenceDiagram
    participant App as Flashrom
    participant SIO as Super I/O
    participant GPIO as GPIO Pin
    participant Flash as Flash Chip
    
    App->>SIO: Enter Configuration Mode
    App->>SIO: Select GPIO Logical Device
    App->>SIO: Enable GPIO Function
    App->>SIO: Set GPIO as Output
    App->>SIO: Set GPIO Level (High/Low)
    App->>SIO: Exit Configuration Mode
    SIO->>GPIO: Change Signal Level
    GPIO->>Flash: Enable Write Access
```

Sources: [board_enable.c:39-83](), [board_enable.c:153-450]()

### Super I/O Support

Super I/O chips often control flash write-protection and chip-select signals. Flashrom supports numerous Super I/O chips from vendors including:

- Winbond/Nuvoton (W83627, W83697, etc.)
- ITE (IT8705F, IT8712F, etc.)
- SMSC/Microchip
- Fintek

Flashrom includes functions to enter configuration mode, modify registers, and set up flash access for these Super I/O chips.

Sources: [board_enable.c:604-722]()

## Chipset-Specific Enabling

Different chipsets require specific configuration to enable flash access.

```mermaid
flowchart TD
    ChipsetEnable["Chipset Enable"] --> DetectChipset["Detect Chipset"]
    DetectChipset --> SelectHandler["Select Chipset Handler"]
    SelectHandler --> ConfigMemory["Configure Memory Mapping"]
    ConfigMemory --> DisableWP["Disable Write Protection"]
    DisableWP --> SetupSPI["Setup SPI/LPC/FWH Interface"]
    SetupSPI --> FlashAccess["Enable Flash Access"]
```

### Intel Chipset Support

Intel chipsets are extensively supported, with handlers for:

- Intel ICH series (ICH7-ICH10)
- Intel 5/6/7/8/9/100/300/400/500/600/700 series chipsets
- Intel Apollo Lake, Bay Trail, and other SoCs

For Intel chipsets with SPI flash, Flashrom configures:

1. BIOS Control Register (BIOS_CNTL) to enable write access
2. Flash Descriptor to determine flash regions
3. SPI Controller for communication with the flash chip

Sources: [chipset_enable.c:264-379](), [chipset_enable.c:779-838]()

### AMD, NVIDIA, and Other Chipsets

Flashrom also supports various non-Intel chipsets:

- AMD chipsets (SB600, etc.)
- NVIDIA chipsets (nForce series)
- VIA chipsets (VT823x, etc.)
- SiS chipsets
- ALi chipsets

Each chipset has specific registers and configuration sequences to enable flash access.

Sources: [chipset_enable.c:45-216]()

## ICH Descriptor Support

Intel platforms since ICH8 use a flash descriptor that defines flash regions and access permissions.

```mermaid
graph TD
    subgraph "Flash Descriptor Structure"
        FLVALSIG["Flash Valid Signature"]
        FLMAP["Flash Map Registers"]
        COMPONENT["Component Section"]
        REGION["Region Section"]
        MASTER["Master Section"]
    end
    
    FLVALSIG --> FLMAP
    FLMAP --> COMPONENT
    FLMAP --> REGION
    FLMAP --> MASTER
    
    REGION --> BIOS["BIOS Region"]
    REGION --> ME["Management Engine Region"]
    REGION --> GBE["GbE Region"]
    REGION --> PLATFORM["Platform Region"]
    
    MASTER --> HOST["Host CPU Access Rights"]
    MASTER --> ME_ACCESS["ME Access Rights"]
    MASTER --> GBE_ACCESS["GbE Access Rights"]
```

Flashrom parses this descriptor to determine:
- Flash regions (BIOS, ME, GbE, Platform, etc.)
- Region access permissions
- Flash component parameters
- Boot configuration

Sources: [ich_descriptors.c:40-75](), [ich_descriptors.c:138-173]()

## Laptop Detection and Safety Mechanisms

Laptops require special handling due to the risks of flash operations on these platforms.

```mermaid
flowchart TD
    LaptopDetect["Laptop Detection"] --> DMICheck["Check DMI Chassis Type"]
    DMICheck --> IsLaptop{"Laptop\nChassis Type?"}
    IsLaptop -->|"Yes"| DefiniteLaptop["Mark as Laptop"]
    IsLaptop -->|"No"| DefiniteDesktop["Mark as Desktop"]
    IsLaptop -->|"Unknown"| KnownModel{"Known Laptop\nModel?"}
    KnownModel -->|"Yes"| DefiniteLaptop
    KnownModel -->|"No"| UnsureLaptop["Mark as Uncertain"]
    
    DefiniteLaptop --> DisableBuses["Disable Internal Buses"]
    UnsureLaptop --> DisableBuses
    DisableBuses --> Override{"User Override?"}
    Override -->|"Yes"| ShowWarning["Show Warning Message"]
    Override -->|"No"| RestrictedMode["Restricted Operations"]
    ShowWarning --> AllowAccess["Allow Flash Access"]
```

### Laptop Detection Logic

Flashrom identifies laptops through:
1. **DMI chassis type** - Checks if the chassis is identified as "Laptop," "Notebook," "Portable," etc.
2. **Known laptop model database** - Compares against a database of known laptop models
3. **Uncertain cases** - When the chassis type is not specific enough, it defaults to caution

### Safety Measures

To prevent accidental damage to laptops:
1. Internal buses are disabled by default on detected laptops
2. Explicit override is required through command-line options
3. Clear warnings are displayed about the risks

Sources: [internal.c:108-140](), [internal.c:231-232](), [dmi.c:74-94]()

## Initialization Workflow

The overall hardware platform support workflow follows this sequence:

```mermaid
sequenceDiagram
    participant User as User
    participant Internal as Internal Programmer
    participant Detection as Hardware Detection
    participant Board as Board Enabler
    participant Chipset as Chipset Enabler
    participant Flash as Flash Access
    
    User->>Internal: Initialize
    Internal->>Detection: Detect Hardware Platform
    Detection->>Detection: Check DMI Data
    Detection->>Detection: Parse Coreboot Table
    Detection->>Detection: Enumerate PCI Devices
    Detection-->>Internal: Return Platform Info
    
    Internal->>Internal: Check for Laptop
    Internal->>Chipset: Enable Chipset Flash Access
    Chipset-->>Internal: Report Status
    
    Internal->>Board: Enable Board-specific Configuration
    Board-->>Internal: Report Status
    
    alt Is Laptop without Override
        Internal->>Flash: Restrict Access
    else Not Laptop or Override Set
        Internal->>Flash: Full Access
    end
    
    Internal->>User: Report Status and Warnings
```

This sequence ensures that Flashrom is properly configured for the specific hardware platform before performing any flash operations.

Sources: [internal.c:142-271]()

## Final Notes

The hardware platform support subsystem is crucial for Flashrom's operation with the internal programmer. It ensures flash operations are performed safely and correctly on the wide variety of supported hardware.

Users should be aware that:
1. Not all hardware platforms are fully supported
2. Laptop detection is not perfect - always verify your system type
3. Using force parameters can bypass safety measures but significantly increases risk

Sources: [internal.c:108-140]()

---

# Page: Board and Chipset Enabling

# Board and Chipset Enabling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [board_enable.c](board_enable.c)
- [chipset_enable.c](chipset_enable.c)
- [internal.c](internal.c)
- [print.c](print.c)

</details>



## Purpose and Scope

This document explains how flashrom configures hardware to enable access to flash memory chips on various motherboards and chipsets. Different hardware platforms require specific register settings and I/O operations to allow reading from and writing to the flash chip. The board and chipset enabling system is responsible for:

1. Detecting the specific board and chipset combination
2. Applying the necessary configuration to enable flash access
3. Implementing safety measures (especially critical for laptops)
4. Managing hardware-specific quirks

This page focuses on the enablement process itself. For information about specific flash chip operations, see [Flash Chip Database and Operations](#2). For programmer interfaces, see [Programmer Interfaces](#6).

## System Architecture

The board and chipset enabling system consists of several interconnected components that work together to provide proper access to the flash memory:

```mermaid
graph TD
    subgraph "User Interface"
        Users["User"] --> Flashrom["flashrom command"]
        Flashrom --> InternalProgrammer["Internal Programmer initialize"]
    end
    
    subgraph "Hardware Detection"
        InternalProgrammer --> PCI["PCI Initialization"]
        PCI --> ChipsetDetection["Chipset Detection"]
        PCI --> BoardDetection["Board Detection"]
        BoardDetection --> DMI["DMI Information"]
        BoardDetection --> Coreboot["Coreboot Table"]
        BoardDetection --> SuperIOProbe["Super I/O Probe"]
    end
    
    subgraph "Enablement Process"
        ChipsetDetection --> ChipsetEnable["Chipset-Specific Enabling"]
        BoardDetection --> BoardEnable["Board-Specific Enabling"]
        SuperIOProbe --> SuperIOConfig["Super I/O Configuration"]
        ChipsetEnable --> BusEnable["Bus Enabling (SPI/LPC/FWH)"]
        BoardEnable --> GPIOControl["GPIO Control"]
        SuperIOConfig --> MemoryWindow["Memory Window Decoding"]
    end
    
    subgraph "Flash Access"
        BusEnable --> FlashAccess["Flash Memory Access"]
        GPIOControl --> FlashAccess
        MemoryWindow --> FlashAccess
    end
```

Sources: [internal.c:142-266](internal.c:142-266), [chipset_enable.c:22-38](chipset_enable.c:22-38), [board_enable.c:19-38](board_enable.c:19-38)

## Initialization Flow

The enablement process follows a sequential flow managed by the `internal_init()` function:

```mermaid
flowchart TD
    Start["User starts flashrom"] --> InternalInit["internal_init()"]
    InternalInit --> GetParams["Get user parameters\nboard/mainboard/laptop"]
    GetParams --> TryMTD["Try MTD access first"]
    
    TryMTD --> PCIInit["PCI initialization"]
    PCIInit --> ProcessorDetect["Processor detection/init"]
    
    ProcessorDetect --> IOPerms["Get I/O permissions"]
    IOPerms --> CBParse["Parse coreboot table"]
    CBParse --> DMIInit["DMI initialization\n(laptop detection)"]
    
    DMIInit --> BoardBSIO["board_handle_before_superio()"]
    BoardBSIO --> ProbeSuperIO["probe_superio()"]
    
    ProbeSuperIO --> BoardBLaptop["board_handle_before_laptop()"]
    BoardBLaptop --> ChipsetEnable["chipset_flash_enable()"]
    
    ChipsetEnable --> InitSuperIO["init_superio_ite()"]
    InitSuperIO --> BoardEnable["board_flash_enable()"]
    
    BoardEnable --> ParInit["internal_par_init()"]
    ParInit --> LaptopWarning["Report laptop warnings if needed"]
    
    LaptopWarning --> End["Flash access enabled"]
```

Sources: [internal.c:142-272](internal.c:142-272)

## Chipset Enabling System

The chipset is one of the primary controllers mediating access to the flash chip. Each chipset family requires specific procedures to enable flash access.

### Chipset Detection and Matching

Chipsets are identified by their PCI vendor and device IDs. The system then matches these to specific enabling functions:

```mermaid
graph TD
    PCIScan["PCI Device Scan"] --> PCIMatch["Match against chipset_enables table"]
    PCIMatch --> Chipset["Identified Chipset"]
    
    Chipset --> Intel["Intel Chipsets"]
    Chipset --> AMD["AMD Chipsets"]
    Chipset --> NVIDIA["NVIDIA Chipsets"]
    Chipset --> VIA["VIA Chipsets"]
    Chipset --> Others["Other Chipsets"]
    
    Intel --> ICH["ICH Series\nenable_flash_ichX()"]
    Intel --> PCH["PCH Series\nenable_flash_pchX()"]
    AMD --> SB["SB Series\nenable_flash_sbX()"]
    NVIDIA --> MCP["MCP Series\nnvidia_mcp_gpio_set()"]
    VIA --> VX["VX Series\nenable_flash_vt_vx()"]
```

Sources: [chipset_enable.c:779-818](chipset_enable.c:779-818), [chipset_enable.c:869-1009](chipset_enable.c:869-1009)

### Common Chipset Operations

Chipset enabling functions typically perform the following actions:

1. **BIOS Control Register Configuration** - Enable write access to the flash
2. **Memory Window Configuration** - Set up memory ranges for flash access
3. **Bus Selection** - Enable appropriate buses (SPI, LPC, FWH, parallel)
4. **Hardware-specific Settings** - Configure chipset-specific features

#### Example: Intel ICH/PCH Chipsets

Intel chipsets require several registers to be configured:

1. **BIOS_CNTL Register** - Controls write protection and lock bits
2. **RCBA (Root Complex Base Address)** - Base address for memory-mapped registers
3. **SPIBAR** - Base address for SPI controller registers
4. **GCS (General Control and Status)** - Contains boot strap configuration

```mermaid
flowchart TD
    EnableICH["enable_flash_ich_spi()"] --> GetRCBA["Get RCBA from PCI config"]
    GetRCBA --> MapRCRB["Map RCRB to virtual memory"]
    MapRCRB --> ReportGCS["Report GCS register state"]
    
    ReportGCS --> EnableFWH["enable_flash_ich_fwh()\nEnable Firmware Hub interface"]
    EnableFWH --> ConfigBIOSCNTL["Configure BIOS_CNTL\nEnable write access"]
    
    ConfigBIOSCNTL --> GetSPIBAR["Get SPIBAR address"]
    GetSPIBAR --> InitSPI["Initialize SPI interface"]
    
    InitSPI --> SetBuses["Set internal_buses_supported"]
    SetBuses --> Return["Return success/failure"]
```

Sources: [chipset_enable.c:381-439](chipset_enable.c:381-439), [chipset_enable.c:780-837](chipset_enable.c:780-837)

## Board Enabling System

Board-specific enabling handles unique requirements of different motherboards.

### Board Identification Methods

Boards are identified through multiple mechanisms:

1. **DMI Information** - System vendor and product name
2. **Coreboot Table** - Present if system runs coreboot
3. **Manual Specification** - User-provided with `-p internal:mainboard=vendor:model`

### Board-Specific Operations

Board-specific enabling functions perform various operations:

1. **GPIO Configuration** - Set GPIO lines that control flash access
2. **Super I/O Configuration** - Configure Super I/O chips for flash access
3. **Special Hardware Handling** - Handle board-specific quirks

```mermaid
graph TD
    BoardEnable["board_flash_enable()"] --> DMIMatch["Match DMI information"]
    BoardEnable --> CBMatch["Match coreboot table"]
    BoardEnable --> UserSpec["User-specified board"]
    
    DMIMatch --> BoardTable["Match in boards_known table"]
    CBMatch --> BoardTable
    UserSpec --> BoardTable
    
    BoardTable --> EnableFunc["Board-specific enable function"]
    EnableFunc --> GPIOSet["Set GPIO lines"]
    EnableFunc --> SuperIOConf["Configure Super I/O"]
    EnableFunc --> SpecialHandling["Handle board-specific quirks"]
    
    GPIOSet --> FlashAccess["Enable Flash Access"]
    SuperIOConf --> FlashAccess
    SpecialHandling --> FlashAccess
```

Sources: [board_enable.c:117-485](board_enable.c:117-485), [internal.c:252-258](internal.c:252-258)

## Super I/O Configuration

Super I/O chips often control access to flash memory through their GPIO capabilities and memory window decoding.

### Super I/O Detection

Super I/O chips are detected through specific port access sequences:

```mermaid
flowchart TD
    ProbeSuperIO["probe_superio()"] --> TryPorts["Try I/O ports (0x2E/0x4E)"]
    TryPorts --> EnterConfig["Enter config mode"]
    EnterConfig --> ReadID["Read chip ID register"]
    
    ReadID --> Winbond["Winbond\nW836xx"]
    ReadID --> ITE["ITE\nIT87xx"]
    ReadID --> SMSC["SMSC\nFDC37xx"]
    ReadID --> Others["Other\nSuper I/O chips"]
    
    Winbond --> RegisterSuperIO["Register Super I/O info"]
    ITE --> RegisterSuperIO
    SMSC --> RegisterSuperIO
    Others --> RegisterSuperIO
    
    RegisterSuperIO --> ExitConfig["Exit config mode"]
```

Sources: [board_enable.c:295-376](board_enable.c:295-376)

### Memory Window Configuration

Many Super I/O chips need to be configured to enable the memory window for flash access:

```c
static void w836xx_memw_enable(uint16_t port)
{
    w836xx_ext_enter(port);
    if (!(sio_read(port, 0x24) & 0x02)) {    /* Flash ROM enabled? */
        /* Enable MEMW# and set ROM size select to max. (4M). */
        sio_mask(port, 0x24, 0x28, 0x28);
    }
    w836xx_ext_leave(port);
}
```

Sources: [board_enable.c:513-521](board_enable.c:513-521)

## GPIO Control

GPIO (General Purpose Input/Output) lines are crucial for controlling flash memory access on many boards.

### GPIO Functions in Flash Access

GPIO lines commonly control:

1. **Write Protection (WP#)** - Enables/disables write operations
2. **Chip Select (CS#)** - Selects which flash chip to access
3. **Table Latch (TBL#)** - Controls memory mapping
4. **Power Control** - Enables power to the flash chip

### GPIO Control Mechanisms

Different controllers use different methods for GPIO manipulation:

```mermaid
flowchart TD
    GPIOControl["GPIO Control"] --> SuperIOGPIO["Super I/O GPIO"]
    GPIOControl --> ChipsetGPIO["Chipset GPIO"]
    GPIOControl --> CPURegister["CPU Register (MSR)"]
    
    SuperIOGPIO --> WinbondGPIO["Winbond GPIO\nwinbond_gpio_set()"]
    SuperIOGPIO --> ITEGPIO["ITE GPIO\nit8705f_write_enable()"]
    
    ChipsetGPIO --> IntelGPIO["Intel GPIO\nintel_ich_gpio_set()"]
    ChipsetGPIO --> NVIDAGPIO["NVIDIA GPIO\nnvidia_mcp_gpio_set()"]
    ChipsetGPIO --> VIAGPIO["VIA GPIO\nvia_vt823x_gpio_set()"]
    
    WinbondGPIO --> GPIOFunction["GPIO Function\nw83627hf_gpio24_raise_2e()"]
    ITEGPIO --> GPIOFunction
    IntelGPIO --> GPIOFunction
    NVIDAGPIO --> GPIOFunction
    VIAGPIO --> GPIOFunction
    
    GPIOFunction --> FlashEnable["Enable Flash Access"]
```

Sources: [board_enable.c:399-486](board_enable.c:399-486), [board_enable.c:779-1255](board_enable.c:779-1255)

## Safety Mechanisms

Flashrom implements several safety mechanisms to prevent accidental damage.

### Laptop Detection and Handling

Laptops receive special treatment due to the risks involved:

1. **DMI Detection** - Uses DMI information to identify laptops
2. **Default Restrictions** - Disables potentially dangerous buses
3. **Explicit Warnings** - Provides clear warnings about risks
4. **Override Options** - Requires explicit confirmation to proceed

```mermaid
flowchart TD
    DMIInit["DMI initialization"] --> IsLaptop{"Is laptop?"}
    
    IsLaptop -->|Yes| CheckWhitelist{"On whitelist?"}
    IsLaptop -->|No| NormalOps["Normal operations"]
    
    CheckWhitelist -->|Yes| WhitelistedLaptop["Allow normal operations"]
    CheckWhitelist -->|No| DisableBuses["Disable internal_buses_supported"]
    
    DisableBuses --> UserOverride{"User override?"}
    UserOverride -->|"laptop=force_I_want_a_brick"| WarningAndContinue["Show warning\nContinue anyway"]
    UserOverride -->|"laptop=this_is_not_a_laptop"| NotLaptopOverride["Continue as non-laptop"]
    UserOverride -->|No override| RestrictedOps["Restricted operations"]
    
    WhitelistedLaptop --> SafeOps["Safe operations"]
    WarningAndContinue --> UnsafeOps["Potentially unsafe operations"]
    NotLaptopOverride --> UnsafeOps
```

Sources: [internal.c:108-140](internal.c:108-140), [internal.c:222-232](internal.c:222-232)

### Board Mismatch Prevention

When a user specifies a board model, flashrom verifies it matches the detected board:

```c
if (strcasecmp(board_vendor, cb_vendor) || strcasecmp(board_model, cb_model)) {
    msg_pwarn("Warning: The mainboard IDs set by -p internal:mainboard (%s:%s) do not\n"
              "         match the current coreboot IDs of the mainboard (%s:%s).\n",
              board_vendor, board_model, cb_vendor, cb_model);
    if (!force_boardmismatch) {
        ret = 1;
        goto internal_init_exit;
    }
    msg_pinfo("Continuing anyway.\n");
}
```

Sources: [internal.c:193-204](internal.c:193-204)

## Troubleshooting

Common issues with board and chipset enabling include:

### Unrecognized Hardware

If your board or chipset is not recognized:

1. Check `flashrom -p internal -V` output for detected hardware
2. Look for similar boards in the supported list (`flashrom --list-supported`)
3. Use `-p internal:mainboard=vendor:model` to specify a similar board

### Flash Access Failures

If flash access fails after enabling:

1. Verify chipset detection is correct
2. Check for write protection mechanisms
3. Add `boardenable=force` if you're certain about the hardware

### Debugging Board Enabling

Use the verbose output to understand what's happening:

```
$ flashrom -p internal -V
flashrom v1.2-648-g70f65fc on Linux 5.15.0-56-generic (x86_64)
flashrom is free software, get the source code at https://flashrom.org

Initializing internal programmer
Root Complex Register Block address = 0x00000000fed1c000
SPIBAR = 0x00000000 + 0x3800
SPI: No FLA but chipset is locked.
SPI: No FLA but chipset is locked.
laptop detected via DMI warning.
Laptops, notebooks and netbooks are difficult to support and we recommend to use
the vendor flashing utility. The embedded controller (EC) in these machines often
interacts badly with flashing. For more information and a list of laptops where
flashing is safe, see https://flashrom.org/Laptops

You seem to be running flashrom on an unknown laptop. Some internal buses have
been disabled for safety reasons.
```

## Key Tables and Data Structures

The board and chipset enabling system uses several key data structures:

### Chipset Enable Table

The `chipset_enables` table maps chipset IDs to enabling functions:

| Vendor ID | Device ID | Vendor Name | Device Name | Enable Function | Status |
|-----------|-----------|-------------|-------------|-----------------|--------|
| 0x8086    | 0x2410    | "Intel"     | "ICH"       | enable_flash_ich0 | OK    |
| 0x8086    | 0x2440    | "Intel"     | "ICH2"      | enable_flash_ich2345 | OK |
| 0x8086    | 0x27B8    | "Intel"     | "ICH7"      | enable_flash_ich7 | OK   |
| 0x8086    | 0xA143    | "Intel"     | "Meteor Lake PCH" | enable_flash_mtl | OK |
| 0x10DE    | 0x0360    | "NVIDIA"    | "MCP55"     | enable_flash_mcp55 | OK |
| 0x1106    | 0x3177    | "VIA"       | "VT8235"    | enable_flash_vt823x | OK |

Sources: [chipset_enable.c](chipset_enable.c), [print.c:345-383](print.c:345-383)

### Board Enable Table

The `boards_known` table contains information about supported motherboards:

| Vendor | Board Name | Working | Enable Function |
|--------|------------|---------|-----------------|
| "ASUS" | "P5LD2"    | OK      | intel_ich_gpio_raise |
| "MSI"  | "K8N Neo4" | OK      | nvidia_mcp_gpio2_raise |
| "ASUS" | "M2V-MX"   | OK      | via_vt823x_gpio5_raise |
| "GIGABYTE" | "GA-K8NS Pro-939" | OK | nvidia_mcp_gpio0a_raise |

Sources: [print.c:384-453](print.c:384-453)

## Conclusion

The board and chipset enabling system is a crucial component of flashrom that allows it to work on a wide variety of hardware. It provides:

1. A flexible framework for supporting different platforms
2. Robust safety mechanisms to prevent system damage
3. Detailed hardware-specific configuration routines

Understanding this system is essential when troubleshooting flash access issues or when adding support for new hardware to flashrom.

---

# Page: Hardware Detection

# Hardware Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cbtable.c](cbtable.c)
- [dmi.c](dmi.c)
- [ich_descriptors.c](ich_descriptors.c)
- [platform/memaccess.c](platform/memaccess.c)
- [util/ich_descriptors_tool/ich_descriptors_tool.c](util/ich_descriptors_tool/ich_descriptors_tool.c)

</details>



The Hardware Detection subsystem in flashrom is responsible for identifying the platform hardware characteristics required for flash memory operations. This includes detecting mainboard information, chipset types, and system capabilities that influence flash access methods.

This page documents how flashrom detects and identifies hardware platforms. For information about platform-specific chipset enabling, see [Board and Chipset Enabling](#4.1).

## Overview of Hardware Detection

Flashrom uses multiple detection mechanisms to gather information about the system hardware. This information is crucial for selecting the appropriate programmer interface, enabling specific chipsets, and avoiding operations that might be unsafe for particular hardware configurations.

```mermaid
flowchart TD
    subgraph "Hardware Detection"
      direction TB
      DMI["DMI Detection"]
      CB["Coreboot Table Detection"]
      ICHD["Chipset Detection"]
      
      DMI --> SystemInfo["System Information"]
      CB --> SystemInfo
      ICHD --> ChipsetInfo["Chipset Information"]
      
      SystemInfo --> HardwareProfile["Hardware Profile"]
      ChipsetInfo --> HardwareProfile
    end
    
    HardwareProfile --> BoardEnable["Board-specific Enabling"]
    HardwareProfile --> ProgrammerSelect["Programmer Selection"]
    HardwareProfile --> SafetyChecks["Safety Checks"]
```

Sources: [dmi.c:395-422](), [cbtable.c:311-362](), [ich_descriptors.c:119-136]()

## DMI-based Detection

Desktop Management Interface (DMI) provides access to system hardware information. Flashrom uses this information to identify the manufacturer, product model, and chassis type, which can help determine if the system is a laptop.

### DMI Structure and Access Methods

Flashrom can access DMI information in two ways:
1. Internal DMI decoder: directly reads DMI tables from memory
2. External DMI decoder: uses the `dmidecode` tool

```mermaid
flowchart TD
    subgraph "DMI Detection"
      direction TB
      Init["dmi_init()"]
      Init --> DMIDetect{"Internal or External?"}
      
      DMIDetect -->|Internal| ScanMemory["Scan memory for DMI tables\n(0xF0000-0xFFFFF)"]
      DMIDetect -->|External| RunDmidecode["Execute dmidecode tool"]
      
      ScanMemory --> ParseTables["Parse DMI tables"]
      RunDmidecode --> ParseOutput["Parse dmidecode output"]
      
      ParseTables --> ExtractInfo["Extract system information"]
      ParseOutput --> ExtractInfo
      
      ExtractInfo --> StoreInfo["Store manufacturer,\nproduct name, etc."]
    end
```

Sources: [dmi.c:395-422](), [dmi.c:46-62](), [dmi.c:98-153](), [dmi.c:294-352]()

### Key DMI Data Points

Flashrom extracts the following information from DMI:

| DMI String | Type | Offset | Description |
|------------|------|--------|-------------|
| system-manufacturer | 1 | 0x04 | System manufacturer (e.g., "Dell Inc.") |
| system-product-name | 1 | 0x05 | System product name (e.g., "Latitude E6420") |
| system-version | 1 | 0x06 | System version information |
| baseboard-manufacturer | 2 | 0x04 | Motherboard manufacturer |
| baseboard-product-name | 2 | 0x05 | Motherboard model name |
| baseboard-version | 2 | 0x06 | Motherboard version |

Sources: [dmi.c:56-63]()

### Laptop Detection

Flashrom can determine if a system is a laptop based on the chassis type reported in DMI. This is important because laptop configurations often require special handling for flash operations.

```mermaid
flowchart LR
    DMIInit["dmi_init()"] --> ChassisCheck["Check chassis type"]
    ChassisCheck --> IsLaptop{"Is laptop?"}
    IsLaptop -->|Yes| SetFlag["Set is_laptop=1"]
    IsLaptop -->|No| ClearFlag["Set is_laptop=0"]
    IsLaptop -->|Ambiguous| SetUnknown["Set is_laptop=2"]
```

Chassis types that identify as laptops include:
- Portable (0x08)
- Laptop (0x09)
- Notebook (0x0a)
- Hand Held (0x0b)
- Sub Notebook (0x0e)

Sources: [dmi.c:74-95](), [dmi.c:154-167](), [dmi.c:407-414]()

## Coreboot Table Detection

For systems running coreboot firmware, flashrom can extract hardware information from the coreboot table.

### Coreboot Table Structure

The coreboot table contains records with information about the system, including mainboard vendor and model information. Flashrom scans memory to locate and parse this table.

```mermaid
flowchart TD
    cb_parse["cb_parse_table()"] --> ScanMemory["Scan memory for coreboot tables\n(0x00000-0x1000 or 0xf0000-0xfffff)"]
    ScanMemory --> ValidateHeader["Validate table header checksum"]
    ValidateHeader --> ValidateTable["Validate table checksum"]
    ValidateTable --> SearchRecords["Search for mainboard record"]
    SearchRecords --> ExtractInfo["Extract vendor and model information"]
```

Sources: [cbtable.c:311-362](), [cbtable.c:270-308](), [cbtable.c:155-189](), [cbtable.c:295-307]()

### Coreboot Image Validation

Flashrom can validate whether a firmware image is compatible with the current mainboard by comparing the mainboard information in the image with the information from the coreboot table.

```mermaid
flowchart TD
    CheckImage["cb_check_image()"] --> FindID["Find mainboard IDs in image"]
    FindID --> GetCurrentID["Get current mainboard IDs"]
    GetCurrentID --> Compare{"IDs match?"}
    Compare -->|Yes| ReturnOK["Return success"]
    Compare -->|No| ReturnFail["Return error"]
```

Sources: [cbtable.c:38-99](), [cbtable.c:270-308]()

## Intel Chipset Detection

Intel chipsets use a flash descriptor to define the layout of the SPI flash. Flashrom can identify the chipset generation and extract information about the flash regions.

### Chipset Identification

```mermaid
flowchart TD
    Detect["Chipset Detection"] --> ReadSignature["Read flash descriptor signature"]
    ReadSignature --> ValidSignature{"Valid signature?"}
    ValidSignature -->|No| Legacy["Legacy chipset"]
    ValidSignature -->|Yes| ReadContent["Read descriptor content"]
    ReadContent --> AnalyzeContent["Analyze region count and features"]
    AnalyzeContent --> DetermineChipset["Determine chipset generation"]
    
    DetermineChipset --> ICH8["ICH8"]
    DetermineChipset --> ICH9["ICH9"]
    DetermineChipset --> ICH10["ICH10"]
    DetermineChipset --> Series5["5-series (Ibex Peak)"]
    DetermineChipset --> Series6["6-series (Cougar Point)"]
    DetermineChipset --> Series7["7-series (Panther Point)"]
    DetermineChipset --> Series8["8-series (Lynx Point)"]
    DetermineChipset --> Series9["9-series (Wildcat Point)"]
    DetermineChipset --> Series100["100-series (Sunrise Point)"]
    DetermineChipset --> Series300["300-series (Cannon Point)"]
    DetermineChipset --> Modern["Modern chipsets\n(400/500/600/700-series)"]
```

Sources: [ich_descriptors.c:1037-1055](), [ich_descriptors.c:119-136]()

### Flash Regions

Intel chipsets divide the flash into different regions for different purposes. The number and purpose of regions vary by chipset generation.

| Region Name | Purpose |
|-------------|---------|
| Descriptor | Flash descriptor information |
| BIOS | Main system BIOS/UEFI code |
| ME | Intel Management Engine firmware |
| GbE | Gigabit Ethernet configuration |
| Platform | Platform-specific data |
| DevExp | Device Expansion |
| EC/BMC | Embedded Controller/Baseboard Management Controller |
| PTT | Platform Trust Technology |

Sources: [ich_descriptors.c:451-454](), [ich_descriptors_tool.c:39-44]()

## Hardware Detection Workflow

When flashrom initializes, it performs hardware detection in a specific sequence:

```mermaid
sequenceDiagram
    participant Main as Flashrom Main
    participant DMI as DMI Detection
    participant CB as Coreboot Detection
    participant ICH as Chipset Detection
    participant Board as Board Enable
    
    Main->>DMI: Initialize DMI
    DMI-->>Main: Return system info
    
    Main->>CB: Parse coreboot table
    CB-->>Main: Return mainboard info
    
    Main->>ICH: Detect chipset
    ICH-->>Main: Return chipset type
    
    Main->>Main: Combine detection results
    
    Main->>Board: Enable board-specific settings
    Note over Main,Board: Board-enabling uses the hardware profile created from detection
```

Sources: [dmi.c:395-422](), [cbtable.c:311-362](), [ich_descriptors.c:119-136]()

## Hardware Detection in Programmer Selection

Hardware detection results influence the selection and configuration of the appropriate programmer interface.

```mermaid
flowchart TD
    HWDetect["Hardware Detection"] --> BoardDB["Board Database Lookup"]
    HWDetect --> ChipsetID["Chipset Identification"]
    
    BoardDB --> IsLaptop{"Is laptop?"}
    IsLaptop -->|Yes| SafetyWarnings["Issue safety warnings\nfor laptop flash operations"]
    
    ChipsetID --> ProgrammerSelect["Programmer Selection"]
    ProgrammerSelect --> ICHProgrammer["Internal chipset-specific programmer\n(e.g., ICH SPI, SB600)"]
    ProgrammerSelect --> ExternalProgrammer["External programmer\n(e.g., Dediprog, FT2232)"]
    
    BoardDB --> BoardSpecific["Apply board-specific configurations"]
```

Sources: [dmi.c:407-414](), [ich_descriptors.c:119-136]()

## Using Hardware Detection Results

The information collected by hardware detection is used in several ways:

1. **Safety checks**: Identifying laptops to warn about potential risks
2. **Board-specific configuration**: Applying workarounds for specific mainboards
3. **Programmer selection**: Choosing the appropriate programmer interface
4. **Image validation**: Verifying that a firmware image is compatible with the mainboard
5. **Flash layout understanding**: Determining flash regions and their properties

### DMI Matching for Board-Specific Behavior

Flashrom uses the `dmi_match()` function to match detected hardware against patterns to enable board-specific behavior.

```mermaid
flowchart TD
    dmi_match["dmi_match(pattern)"] --> isSupported{"DMI supported?"}
    isSupported -->|No| ReturnFalse["Return false"]
    isSupported -->|Yes| LoopStrings["Loop through DMI strings"]
    LoopStrings --> ComparePattern["Compare string with pattern"]
    ComparePattern --> MatchFound{"Match found?"}
    MatchFound -->|Yes| ReturnTrue["Return true"]
    MatchFound -->|No| ContinueLoop["Continue loop"]
    ContinueLoop --> LoopStrings
```

Sources: [dmi.c:435-470](), [dmi.c:472-488]()

## Hardware Detection and Debugging

For troubleshooting and debugging, flashrom can print detailed information about the detected hardware:

```
DMI string system-manufacturer: "Dell Inc."
DMI string system-product-name: "Latitude E6420"
DMI string system-version: "01"
DMI string baseboard-manufacturer: "Dell Inc."
DMI string baseboard-product-name: "0YKW9T"
DMI string baseboard-version: "A00"
```

Sources: [dmi.c:418-420]()

## Summary

The Hardware Detection subsystem in flashrom provides critical information about the system hardware that influences how flashrom interacts with the flash chip. By combining information from DMI, coreboot tables, and chipset-specific detection mechanisms, flashrom can safely and effectively operate across a wide range of hardware platforms.

---

# Page: SPI Implementation

# SPI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ichspi.c](ichspi.c)
- [it87spi.c](it87spi.c)
- [sb600spi.c](sb600spi.c)
- [spi.c](spi.c)
- [wbsio_spi.c](wbsio_spi.c)

</details>



This document describes the Serial Peripheral Interface (SPI) communication framework in flashrom and its various hardware-specific implementations. It covers the architecture of the SPI subsystem, the interface that SPI masters must implement, and how different chipset and Super I/O controllers interact with flash chips through SPI.

For information about specific chipset SPI controllers like Intel ICH and AMD SB600, see [Chipset SPI Controllers](#5.1). For information about software-based SPI implementations, see [Bitbanging SPI Implementation](#5.2).

## SPI Framework Architecture

The SPI framework provides a unified interface for communicating with SPI flash chips through various hardware controllers. It abstracts the hardware-specific details and provides a common set of functions for the rest of flashrom to use when accessing flash chips.

```mermaid
graph TD
    User["User"] --> Core["flashrom.c Core"]
    Core --> SPI_Framework["SPI Framework (spi.c)"]
    
    SPI_Framework --> SPI_Master["SPI Master Interface"]
    SPI_Framework --> SPI_Command["spi_send_command()"]
    SPI_Framework --> SPI_Read["spi_chip_read()"]
    SPI_Framework --> SPI_Write["spi_chip_write_256()"]
    
    SPI_Master --> ICH["Intel ICH SPI (ichspi.c)"]
    SPI_Master --> SB600["AMD SB600 SPI (sb600spi.c)"]
    SPI_Master --> IT87["ITE IT87 SPI (it87spi.c)"]
    SPI_Master --> WBSIO["Winbond WBSIO SPI (wbsio_spi.c)"]
    
    ICH --> Flash["Flash Chip"]
    SB600 --> Flash
    IT87 --> Flash
    WBSIO --> Flash
```

Sources: [spi.c:1-232](), [ichspi.c:1-1830](), [sb600spi.c:1-814](), [it87spi.c:1-470](), [wbsio_spi.c:1-219]()

## SPI Master Interface

The SPI master interface is the core abstraction of the SPI framework. Each hardware-specific SPI implementation must provide a set of functions that conform to this interface. These functions are collected in the `spi_master` structure.

```mermaid
classDiagram
    class spi_master {
        +unsigned int max_data_read
        +unsigned int max_data_write
        +command()
        +multicommand()
        +read()
        +write_256()
        +write_aai()
        +shutdown()
        +probe_opcode()
        +void* data
    }

    class flashctx {
        +struct flashchip* chip
        +uint8_t* virtual_memory
        +struct master* mst
    }

    flashctx --> spi_master : uses

    class ich_spi_master {
        +command()
        +read()
        +write_256()
        +shutdown()
    }

    class sb600_spi_master {
        +command()
        +read()
        +write_256()
        +shutdown()
    }

    class it87_spi_master {
        +command()
        +read()
        +write_256()
        +write_aai()
        +shutdown()
    }

    class wbsio_spi_master {
        +command()
        +read()
        +write_256()
        +write_aai()
        +shutdown()
    }

    spi_master <|-- ich_spi_master : implements
    spi_master <|-- sb600_spi_master : implements
    spi_master <|-- it87_spi_master : implements
    spi_master <|-- wbsio_spi_master : implements
```

The key functions in the SPI master interface are:

| Function | Purpose |
|----------|---------|
| `command` | Sends a command to the SPI chip |
| `multicommand` | Sends multiple commands to the SPI chip |
| `read` | Reads data from the SPI chip |
| `write_256` | Writes up to 256 bytes to the SPI chip |
| `write_aai` | Writes data using the AAI protocol |
| `shutdown` | Cleans up and releases resources |
| `probe_opcode` | Checks if an opcode is supported |

SPI masters are registered with the system using the `register_spi_master()` function, which ensures the required functions are implemented:

```c
int register_spi_master(const struct spi_master *mst, void *data);
```

Sources: [spi.c:146-170](), [spi.c:28-68]()

## SPI Command Flow

The following sequence diagram illustrates how SPI commands flow through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "Flashrom Core"
    participant SPI as "SPI Framework"
    participant Master as "SPI Master"
    participant HW as "Hardware"
    participant Flash as "Flash Chip"
    
    User->>Core: Issue flash operation
    Core->>SPI: spi_send_command(writecnt, readcnt, writearr, readarr)
    Note over SPI: Check which SPI master to use
    SPI->>Master: master->command(writecnt, readcnt, writearr, readarr)
    Note over Master: Process command
    Master->>HW: Hardware-specific command
    HW->>Flash: SPI protocol command
    Flash-->>HW: Response
    HW-->>Master: Data
    Master-->>SPI: Result
    SPI-->>Core: Status
    Core-->>User: Operation result
```

Sources: [spi.c:61-68](), [spi.c:29-48]()

## SPI Master Implementations

Flashrom includes several SPI master implementations for different hardware platforms:

### Intel ICH SPI

The Intel ICH (I/O Controller Hub) SPI implementation handles communication with flash chips through Intel chipsets. It supports various Intel chipset generations from ICH7 through to modern platforms.

Key features:
- Hardware sequencing (HWSeq) for automatic SPI operations
- Software sequencing (SWSeq) for manual SPI operations
- OPCODE programming - the ability to define which SPI commands are allowed
- Memory-mapped access to flash contents
- Protected regions and flash descriptor

The implementation is structured as follows:

```mermaid
graph TD
    subgraph ICH_SPI_Implementation
        ICH_Init["ich_init_opcodes()"]
        ICH_Send["ich_spi_send_command()"]
        ICH_Run["run_opcode()"]
        ICH_Run7["ich7_run_opcode()"]
        ICH_Run9["ich9_run_opcode()"]
        ICH_Set_BBAR["ich_set_bbar()"]
    end
    
    ICH_Init --> ICH_Send
    ICH_Send --> ICH_Run
    ICH_Run --> ICH_Run7
    ICH_Run --> ICH_Run9
    
    subgraph Hardware_Interaction
        ICH_Fill["ich_fill_data()"]
        ICH_Read["ich_read_data()"]
        Gen7_Exec["execute_command()"]
        Gen9_Exec["execute_command()"]
    end
    
    ICH_Run7 --> ICH_Fill
    ICH_Run7 --> ICH_Read
    ICH_Run7 --> Gen7_Exec
    
    ICH_Run9 --> ICH_Fill
    ICH_Run9 --> ICH_Read
    ICH_Run9 --> Gen9_Exec
```

Sources: [ichspi.c:113-1830](), [ichspi.c:267-448](), [ichspi.c:798-826](), [ichspi.c:833-872](), [ichspi.c:874-988](), [ichspi.c:990-1111]()

### AMD SB600 SPI

The AMD SB600 (Southbridge) SPI implementation handles communication with flash chips through AMD chipsets. It supports various AMD chipset generations from SB600 through to modern platforms.

Key features:
- FIFO-based command system with separate implementations for older and newer chipsets
- Memory-mapped access to flash contents
- Speed and read mode configuration
- IMC (Integrated Microcontroller) handling

The implementation is structured as follows:

```mermaid
graph TD
    subgraph SB600_SPI_Implementation
        SB600_Probe["sb600_probe_spi()"]
        SB600_Send["sb600_spi_send_command()"]
        SPI100_Send["spi100_spi_send_command()"]
        SB600_Reset["reset_internal_fifo_pointer()"]
        SB600_Execute["execute_command()"]
        SPI100_Execute["execute_spi100_command()"]
    end
    
    SB600_Probe --> SB600_Send
    SB600_Probe --> SPI100_Send
    SB600_Send --> SB600_Reset
    SB600_Send --> SB600_Execute
    SPI100_Send --> SPI100_Execute
    
    subgraph Hardware_Interaction
        SB600_Fill["Fill FIFO"]
        SB600_Read["Read FIFO"]
        SPI100_Fill["Fill Buffer"]
        SPI100_Read["Read Buffer"]
    end
    
    SB600_Send --> SB600_Fill
    SB600_Send --> SB600_Read
    SPI100_Send --> SPI100_Fill
    SPI100_Send --> SPI100_Read
```

Sources: [sb600spi.c:155-305](), [sb600spi.c:305-344](), [sb600spi.c:630-814]()

### ITE IT87 SPI

The ITE IT87 SPI implementation handles communication with flash chips through ITE Super I/O controllers. It supports various ITE Super I/O chips including IT8705, IT8716, and newer models.

Key features:
- Limited data read size (maximum 3 bytes at once)
- Memory-mapped access for smaller flash chips
- Support for page program operations
- Super I/O configuration handling

The implementation is structured as follows:

```mermaid
graph TD
    subgraph IT87_SPI_Implementation
        IT87_Probe["it87spi_probe()"]
        IT87_Send["it8716f_spi_send_command()"]
        IT87_Read["it8716f_spi_chip_read()"]
        IT87_Write["it8716f_spi_chip_write_256()"]
        IT87_Page["it8716f_spi_page_program()"]
    end
    
    IT87_Probe --> IT87_Send
    IT87_Probe --> IT87_Read
    IT87_Probe --> IT87_Write
    IT87_Write --> IT87_Page
    
    subgraph Hardware_Interaction
        IT87_IO["Super I/O Port Access"]
        IT87_MM["Memory-Mapped Access"]
    end
    
    IT87_Send --> IT87_IO
    IT87_Read --> IT87_MM
    IT87_Read --> IT87_IO
    IT87_Page --> IT87_MM
    IT87_Page --> IT87_IO
```

Sources: [it87spi.c:162-304](), [it87spi.c:237-258](), [it87spi.c:324-442]()

### Winbond WBSIO SPI

The Winbond WBSIO (Winbond Super I/O) SPI implementation handles communication with flash chips through Winbond Super I/O controllers. It supports various Winbond Super I/O chips including W83627DHG.

Key features:
- Limited address space (20-bit addresses only)
- 11 different command modes
- Memory-mapped access for reading
- Super I/O configuration handling

The implementation is structured as follows:

```mermaid
graph TD
    subgraph WBSIO_SPI_Implementation
        WBSIO_Check["wbsio_check_for_spi()"]
        WBSIO_Get["wbsio_get_spibase()"]
        WBSIO_Send["wbsio_spi_send_command()"]
        WBSIO_Read["wbsio_spi_read()"]
    end
    
    WBSIO_Check --> WBSIO_Get
    WBSIO_Check --> WBSIO_Send
    WBSIO_Check --> WBSIO_Read
    
    subgraph Hardware_Interaction
        WBSIO_IO["Super I/O Port Access"]
        WBSIO_MM["Memory-Mapped Access"]
    end
    
    WBSIO_Get --> WBSIO_IO
    WBSIO_Send --> WBSIO_IO
    WBSIO_Read --> WBSIO_MM
```

Sources: [wbsio_spi.c:32-169](), [wbsio_spi.c:171-177](), [wbsio_spi.c:196-218]()

## Common SPI Command Implementation

The SPI framework provides default implementations for common operations that can be used by SPI masters that don't need custom implementations:

| Function | Purpose |
|----------|---------|
| `default_spi_send_command` | Default implementation of the command function |
| `default_spi_send_multicommand` | Default implementation of the multicommand function |
| `default_spi_read` | Default implementation of the read function |
| `default_spi_write_256` | Default implementation of the write_256 function |
| `default_spi_write_aai` | Default implementation of the write_aai function |

These default implementations handle the common cases and provide a foundation for SPI master implementations to build upon.

Sources: [spi.c:29-100]()

## SPI Master Registration

SPI masters are registered with the system using the `register_spi_master()` function, which adds the SPI master to the list of available programming methods. This function ensures that the required functions are implemented and initializes the master data.

```c
int register_spi_master(const struct spi_master *mst, void *data);
```

Each SPI master implementation calls this function during initialization to make itself available to the flashrom core.

Sources: [spi.c:146-170](), [sb600spi.c:807-811](), [it87spi.c:440](), [wbsio_spi.c:217]()

---

# Page: Chipset SPI Controllers

# Chipset SPI Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ichspi.c](ichspi.c)
- [it87spi.c](it87spi.c)
- [sb600spi.c](sb600spi.c)
- [spi.c](spi.c)
- [wbsio_spi.c](wbsio_spi.c)

</details>



This page documents the various chipset SPI controllers supported by Flashrom. These controllers are integrated into motherboard chipsets and provide hardware interfaces for accessing SPI flash chips that typically store the system BIOS/firmware. For information about external SPI programmers, see [External USB Programmers](#6.2) or [Serial Port Programmers](#6.3).

## Overview of Chipset SPI Controllers

Chipset SPI controllers act as intermediaries between the CPU and SPI flash devices. They translate memory-mapped or I/O-mapped read/write operations into proper SPI protocol commands. Flashrom supports several chipset SPI controllers from different vendors, each with its own architecture, capabilities, and limitations.

```mermaid
flowchart TD
    subgraph "Flashrom"
        Core["Flashrom Core"]
        ProgrammerInterface["Programmer Interface"]
    end

    subgraph "Chipset SPI Controllers"
        IntelICH["Intel ICH/PCH SPI"]
        AMDSB["AMD SB/FCH SPI"]
        IT87["IT87xx SPI"]
        WBSIO["Winbond SPI"]
    end

    subgraph "SPI Flash Chips"
        FlashChip["SPI Flash Memory"]
    end

    Core --> ProgrammerInterface
    ProgrammerInterface --> IntelICH
    ProgrammerInterface --> AMDSB
    ProgrammerInterface --> IT87
    ProgrammerInterface --> WBSIO
    
    IntelICH --> FlashChip
    AMDSB --> FlashChip
    IT87 --> FlashChip
    WBSIO --> FlashChip
```

Sources: [ichspi.c](), [sb600spi.c](), [it87spi.c](), [wbsio_spi.c]()

## Common SPI Controller Architecture

Despite vendor differences, most chipset SPI controllers share common architectural elements:

```mermaid
flowchart TD
    subgraph "SPI Controller"
        CmdReg["Command Register"]
        AddrReg["Address Register"]
        DataFIFO["Data FIFO Buffer"]
        StatusReg["Status Register"]
        CtrlReg["Control Register"]
        OpcodeTable["Opcode Table"]
    end

    subgraph "Flash Access"
        SW["Software"]
        HW["Hardware"]
    end

    subgraph "SPI Bus"
        CS["Chip Select"]
        SCLK["Serial Clock"]
        MOSI["Master Out Slave In"]
        MISO["Master In Slave Out"]
    end

    SW --> CmdReg
    SW --> AddrReg
    SW --> DataFIFO
    SW <--> StatusReg
    SW --> CtrlReg
    
    CmdReg --> HW
    AddrReg --> HW
    DataFIFO <--> HW
    HW --> StatusReg
    
    HW --> CS
    HW --> SCLK
    HW --> MOSI
    MISO --> HW
    
    OpcodeTable <--> HW
```

Sources: [spi.c](), [ichspi.c:293-352](), [sb600spi.c:30-40]()

## Intel ICH/PCH SPI Controllers

Intel's I/O Controller Hub (ICH) and Platform Controller Hub (PCH) chipsets include integrated SPI controllers. These controllers have evolved over generations with different capabilities and register layouts.

### Intel SPI Controller Generations

| Generation | Chipset Examples | Key Features | Max Data Read/Write |
|------------|------------------|--------------|---------------------|
| ICH7       | ICH7, ICH7R      | Basic SPI support | 8 bytes |
| ICH8       | ICH8, ICH8R      | Similar to ICH7 | 8 bytes |
| ICH9       | ICH9, ICH9R, ICH10 | Enhanced buffer | 16 bytes |
| PCH        | 5/6/7/8/9/100-series | Advanced features | 64 bytes |

Sources: [ichspi.c:30-221]()

### Intel SPI Register Architecture

Intel SPI controllers use several key registers for operations:

```mermaid
classDiagram
    class HSFS {
        +Flash Cycle Done (FDONE)
        +Flash Cycle Error (FCERR)
        +SPI Cycle In Progress (SCIP)
        +Flash Descriptor Valid (FDV)
        +Flash Configuration Lock-Down (FLOCKDN)
    }
    
    class HSFC {
        +Flash Cycle Go (FGO)
        +Flash Cycle Type (FCYCLE)
        +Flash Data Byte Count (FDBC)
        +SPI SMI Enable (SME)
    }
    
    class FADDR {
        +Flash Linear Address
    }
    
    class FDATA {
        +Flash Data Buffer (64 bytes)
    }
    
    class OPCODES {
        +Prefix Opcodes
        +Opcode Types
        +Opcode Menu
    }
    
    HSFC --> FADDR: triggers
    FADDR --> FDATA: addresses
    HSFC --> OPCODES: uses
    HSFS --> HSFC: controls
```

Sources: [ichspi.c:108-223]()

### Intel SPI Operation Flow

```mermaid
sequenceDiagram
    participant Software as Software
    participant HSFC as HSFC Register
    participant FADDR as FADDR Register
    participant FDATA as FDATA Buffer
    participant HSFS as HSFS Register
    participant Flash as SPI Flash
    
    Software->>FADDR: Set flash address
    Software->>FDATA: Fill data (for write)
    Software->>HSFC: Set operation type and length
    Software->>HSFC: Set Flash Cycle Go (FGO)
    HSFC->>Flash: Initiate SPI transaction
    Note over Flash: Flash operation in progress
    Flash-->>HSFS: Set SCIP (operation in progress)
    Flash-->>FDATA: Return data (for read)
    Flash-->>HSFS: Clear SCIP, set FDONE when complete
    Software->>HSFS: Check FDONE/FCERR
    Software->>FDATA: Read data (for read)
```

Sources: [ichspi.c:990-1111]()

### Intel SPI Command Configuration

Intel SPI controllers require proper opcode configuration to communicate with flash chips. The controller maintains a table of allowed opcodes and their types.

```mermaid
flowchart TD
    OpTable["Opcode Table Registration"]
    OpFind["Find Opcode in Table"]
    OpReprogram["Reprogram Opcode On-the-fly"]
    OpExec["Execute SPI Command"]
    
    OpTable --> OpFind
    OpFind -->|"Opcode Found"| OpExec
    OpFind -->|"Opcode Not Found"| OpReprogram
    OpReprogram --> OpExec
```

Sources: [ichspi.c:323-396](), [ichspi.c:636-670]()

## AMD SPI Controllers

AMD chipsets have their own SPI controller implementations that have evolved across several generations, from the older SB600 series to newer FCH (Fusion Controller Hub) designs like Yangtze and Promontory.

### AMD SPI Controller Generations

| Generation | Chipset Examples | Key Features | Buffer Size |
|------------|------------------|--------------|-------------|
| SB6XX      | SB600, SB650     | Basic SPI support | 8 bytes |
| SB7XX      | SB700, SB750, SP5100 | Similar to SB6XX | 8 bytes |
| SB8XX/9XX  | SB850, Hudson-1  | Enhanced features | 8 bytes |
| Hudson 2-4 | Hudson-2/3/4, Bolton | Improved timing | 8 bytes |
| Yangtze    | FCH for Kabini/Temash | Larger buffer | 71 bytes |
| Promontory | FP4, Stoney Ridge, Zen | SPI100 with memory mapping | 71 bytes |

Sources: [sb600spi.c:42-51](), [sb600spi.c:53-55]()

### AMD SPI Register Architecture

```mermaid
classDiagram
    class SpiCntrl0 {
        +SPI ARB Enable
        +SPI Access MAC ROM Enable
        +SPI Host Access ROM Enable
        +ARB Wait Count
        +SPI Bridge Disable
        +SPI Busy
    }
    
    class FIFO {
        +Data Buffer
    }
    
    class SpeedConfig {
        +Normal Speed
        +Fast Speed
        +Alt Speed
        +TPM Speed
    }
    
    class SPI100 {
        +Enhanced Command Modes
        +Memory Mapping
        +Extended Registers
    }
    
    SpiCntrl0 --> FIFO: controls
    SpeedConfig --> SpiCntrl0: configures
    SPI100 --> FIFO: extends
```

Sources: [sb600spi.c:697-736]()

### AMD SPI Operation Flow

```mermaid
sequenceDiagram
    participant Software as Software
    participant SpiBus as SPI Bus Controller
    participant FIFO as SPI FIFO
    participant Flash as SPI Flash
    
    Software->>SpiBus: Reset internal FIFO pointer
    Software->>SpiBus: Set read/write count
    Software->>FIFO: Fill data for write
    Software->>SpiBus: Execute command
    SpiBus->>Flash: Send SPI command
    Note over Flash: Flash operation in progress
    Flash-->>FIFO: Return data to FIFO
    Software->>FIFO: Read data from FIFO
```

Sources: [sb600spi.c:197-205](), [sb600spi.c:244-294]()

## Super I/O SPI Controllers

Besides chipset-integrated SPI controllers, some motherboards route SPI flash access through Super I/O chips from manufacturers like ITE and Winbond. These controllers typically have more limited capabilities than dedicated chipset SPI controllers.

### IT87xx SPI Controllers

```mermaid
flowchart TD
    Detection["Super I/O Detection (0x2E/0x4E)"]
    Config["Configure Super I/O SPI"]
    SpiPort["SPI Port Selection"]
    SpiOp["SPI Operation Execution"]
    
    Detection --> Config
    Config --> SpiPort
    SpiPort --> SpiOp
```

The IT87xx Super I/O chips have SPI controllers with the following characteristics:
- Limited to reading 3 bytes at a time
- Special handling for page program operations
- Support for both high-speed (33MHz) and low-speed (16MHz) SPI modes
- Specific command formatting requirements

Sources: [it87spi.c:162-231]()

### Winbond SPI Controllers

```mermaid
flowchart TD
    Detection["Super I/O Detection (0x2E/0x4E)"]
    Config["Configure Winbond SPI"]
    CommandMode["11 Command Modes"]
    Execution["Command Execution"]
    
    Detection --> Config
    Config --> CommandMode
    CommandMode --> Execution
```

Winbond Super I/O SPI controllers have unique characteristics:
- 11 different command modes for various operations
- Limited address space (20-bit addresses, max 1MB flash size)
- Specialized command encoding for different operations
- Direct memory-mapped reads for faster access

Sources: [wbsio_spi.c:62-76](), [wbsio_spi.c:82-169]()

## SPI Controller Command Implementation

All chipset SPI controllers implement a common interface for sending commands to flash chips, though the implementation details vary by vendor.

```mermaid
classDiagram
    class spi_master {
        +max_data_read: int
        +max_data_write: int
        +command(): int
        +read(): int
        +write_256(): int
        +shutdown(): int
    }
    
    class ich_spi_master {
        +command(): implements ich9_run_opcode()
        +read(): implements default_spi_read()
        +write_256(): implements default_spi_write_256()
    }
    
    class sb600_spi_master {
        +command(): implements sb600_spi_send_command()
        +read(): implements default_spi_read()
        +write_256(): implements default_spi_write_256()
    }
    
    class it87_spi_master {
        +command(): implements it8716f_spi_send_command()
        +read(): implements it8716f_spi_chip_read()
        +write_256(): implements it8716f_spi_chip_write_256()
    }
    
    class wbsio_spi_master {
        +command(): implements wbsio_spi_send_command()
        +read(): implements wbsio_spi_read()
        +write_256(): implements spi_chip_write_1()
    }
    
    spi_master <|-- ich_spi_master
    spi_master <|-- sb600_spi_master
    spi_master <|-- it87_spi_master
    spi_master <|-- wbsio_spi_master
```

Sources: [spi.c:61-68](), [ichspi.c:1113-1166](), [sb600spi.c:217-303](), [it87spi.c:162-231](), [wbsio_spi.c:82-169]()

## Limitations and Considerations

When using chipset SPI controllers, be aware of these limitations:

| Controller Type | Max Read Size | Max Write Size | Address Limitations | Special Considerations |
|-----------------|---------------|----------------|---------------------|------------------------|
| Intel ICH7/8    | 8 bytes       | 8 bytes        | 24-bit              | Configuration lock-down |
| Intel ICH9+     | 16-64 bytes   | 16-64 bytes    | 24-bit              | Descriptor regions |
| AMD SB6xx-Hudson| 8 bytes       | 5 bytes        | 24-bit              | IMC conflicts |
| AMD Yangtze     | 68 bytes      | 68 bytes       | 24-bit              | SPI100 mode |
| AMD Promontory  | Unlimited*    | 68 bytes       | 24-bit              | Memory-mapped reads |
| IT87xx          | 3 bytes       | Variable       | 24-bit              | Limited command support |
| Winbond         | Variable      | Variable       | 20-bit (1MB max)    | Command mode restrictions |

\* Uses memory-mapped access for reads

Sources: [ichspi.c:1113-1166](), [sb600spi.c:597-617](), [it87spi.c:312-322](), [wbsio_spi.c:184-194]()

## Integration with Flashrom

Chipset SPI controllers are registered with Flashrom's SPI master infrastructure, which provides a common interface for all SPI operations.

```mermaid
sequenceDiagram
    participant flashrom as Flashrom Core
    participant spi_master as SPI Master Interface
    participant chipset_spi as Chipset SPI Controller
    participant flash_chip as SPI Flash Chip
    
    flashrom->>spi_master: spi_send_command()
    spi_master->>chipset_spi: controller-specific command()
    chipset_spi->>flash_chip: SPI transaction
    flash_chip-->>chipset_spi: Response data
    chipset_spi-->>spi_master: Return data
    spi_master-->>flashrom: Return status/data
```

Sources: [spi.c:61-68](), [ichspi.c:1113-1166]()

## Summary

Chipset SPI controllers provide hardware interfaces for accessing SPI flash chips without requiring external programmers. Each controller type has its own capabilities, limitations, and programming model. Flashrom abstracts these differences behind a common interface, allowing users to read, write, and erase SPI flash chips consistently across different platforms.

---

# Page: Bitbanging SPI Implementation

# Bitbanging SPI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitbang_spi.c](bitbang_spi.c)
- [buspirate_spi.c](buspirate_spi.c)
- [dummyflasher.c](dummyflasher.c)
- [ft2232_spi.c](ft2232_spi.c)
- [ichspi.c](ichspi.c)
- [it87spi.c](it87spi.c)
- [sb600spi.c](sb600spi.c)
- [serial.c](serial.c)
- [serprog.c](serprog.c)
- [spi.c](spi.c)
- [wbsio_spi.c](wbsio_spi.c)

</details>



This document describes the software bitbanging SPI implementation in flashrom, which provides a generic way to implement SPI communication through GPIO pin manipulation. For information about hardware-specific SPI controllers, please see [Chipset SPI Controllers](#5.1).

## Overview

Bitbanging is a technique where software directly manipulates GPIO pins to implement a communication protocol (in this case, SPI) without relying on dedicated hardware controllers. The flashrom bitbanging SPI implementation provides a reusable framework that allows programmer modules to support SPI flash chips by implementing a minimal set of GPIO control functions.

## Architecture

The bitbanging SPI implementation sits between the generic SPI interface and hardware-specific programmer implementations.

```mermaid
flowchart TD
    subgraph "SPI Interface Layer"
        spi_interface["SPI Interface (spi.c)"]
    end

    subgraph "Bitbanging Implementation"
        bitbang_spi["Bitbang SPI Implementation (bitbang_spi.c)"]
    end

    subgraph "Programmer Layer"
        programmer_a["Programmer A"]
        programmer_b["Programmer B"]
        programmer_c["Programmer C (uses direct SPI)"]
    end

    spi_interface --> bitbang_spi
    bitbang_spi --> programmer_a
    bitbang_spi --> programmer_b
    spi_interface --> programmer_c

    classDef interface fill:#f9f,stroke:#333,stroke-width:1px;
    classDef implementation fill:#ff9,stroke:#333,stroke-width:1px;
    classDef programmer fill:#9ff,stroke:#333,stroke-width:1px;

    class spi_interface interface;
    class bitbang_spi implementation;
    class programmer_a,programmer_b,programmer_c programmer;
```

Sources: [bitbang_spi.c:139-148](), [spi.c:62-75]()

## Bitbanging SPI Protocol Implementation

The bitbanging SPI implementation provides a complete implementation of the SPI protocol by toggling GPIO pins directly:

```mermaid
sequenceDiagram
    participant SW as Software
    participant CS as Chip Select (CS)
    participant CLK as Clock (SCK)
    participant MOSI as Master Out Slave In (MOSI)
    participant MISO as Master In Slave Out (MISO)
    
    Note over SW: Start SPI Transaction
    SW->>CS: Set Low (Active)
    
    Note over SW: For each byte to send/receive...
    
    Note over SW: For each bit (MSB first)...
    SW->>CLK: Set Low
    SW->>MOSI: Set Data Bit
    Note over CLK,MOSI: Half clock period delay
    SW->>CLK: Set High
    MISO->>SW: Sample Data Bit
    Note over CLK,MISO: Half clock period delay
    
    Note over SW: End of transaction
    SW->>CLK: Set Low
    Note over CLK: Half clock period delay
    SW->>CS: Set High (Inactive)
```

Sources: [bitbang_spi.c:68-96](), [bitbang_spi.c:103-131]()

## Core Components

### Master Structure

The central component of the bitbanging SPI implementation is the `bitbang_spi_master` structure, which contains function pointers that the hardware programmer must implement:

```mermaid
classDiagram
    class bitbang_spi_master {
        +set_cs(int val, void *data)
        +set_sck(int val, void *data)
        +set_mosi(int val, void *data)
        +get_miso(void *data) int
        +set_sck_set_mosi(int sck, int mosi, void *data)* 
        +set_sck_get_miso(int sck, void *data) int*
        +request_bus(void *data)*
        +release_bus(void *data)*
        +half_period int
    }
    
    note for bitbang_spi_master "*Optional functions"
```

Sources: [bitbang_spi.c:24-66]()

### SPI Master Interface

The bitbanging implementation registers itself as an SPI master with the following capabilities:

```mermaid
classDiagram
    class spi_master_bitbang {
        +features: SPI_MASTER_4BA
        +max_data_read: MAX_DATA_READ_UNLIMITED
        +max_data_write: MAX_DATA_WRITE_UNLIMITED
        +command(): bitbang_spi_send_command()
        +read(): default_spi_read()
        +write_256(): default_spi_write_256()
        +shutdown(): bitbang_spi_shutdown()
    }
```

Sources: [bitbang_spi.c:140-148](), [bitbang_spi.c:150-182]()

## Implementation Details

### Data Flow

When a programmer using bitbanging executes an SPI command, the following flow occurs:

1. The `bitbang_spi_send_command` function is called with write/read buffers
2. The function requests the SPI bus (if required)
3. CS is asserted (set low) to select the chip
4. Each byte in the write buffer is sent:
   - One bit at a time, MSB first
   - SCK is toggled low, then MOSI is set, then SCK is toggled high
5. Each byte is read from the chip:
   - SCK is toggled low, then high while reading MISO
   - Bits are assembled into bytes, MSB first
6. CS is de-asserted (set high) to deselect the chip
7. The SPI bus is released (if required)

Sources: [bitbang_spi.c:103-131](), [bitbang_spi.c:68-96]()

### Byte-Level Operations

The implementation includes specialized functions for reading and writing individual bytes:

| Function | Purpose |
|----------|---------|
| `bitbang_spi_read_byte` | Reads a byte by toggling SCK and sampling MISO |
| `bitbang_spi_write_byte` | Writes a byte by toggling SCK and setting MOSI |

Sources: [bitbang_spi.c:68-96]()

### Optimizations

The implementation includes optional optimized functions:

1. `set_sck_set_mosi` - Allows simultaneous setting of SCK and MOSI, which can be more efficient on some hardware
2. `set_sck_get_miso` - Allows setting SCK and getting MISO in a single operation

Sources: [bitbang_spi.c:45-66]()

## Using the Bitbanging SPI Implementation

To use the bitbanging SPI implementation, a programmer module needs to:

1. Define the required GPIO control functions:
   - `set_cs` - Controls the chip select signal
   - `set_sck` - Controls the clock signal
   - `set_mosi` - Sets the data output signal
   - `get_miso` - Reads the data input signal
   - (Optional) The optimized functions mentioned above

2. Create a `bitbang_spi_master` structure with function pointers to these implementations

3. Register the bitbanging SPI master using `register_spi_bitbang_master()`

Upon registration, the bitbanging implementation performs initialization:
- Requests the SPI bus (if implemented)
- Sets CS high (inactive)
- Sets SCK and MOSI low
- Releases the SPI bus (if implemented)

Sources: [bitbang_spi.c:150-182]()

## Error Handling

The implementation provides robust error checking:

- Verifies that all required functions are provided during registration
- Returns meaningful error codes for operation failures
- Properly cleans up resources during shutdown

Sources: [bitbang_spi.c:153-161](), [bitbang_spi.c:133-137]()

## Related Components

The bitbanging SPI implementation interacts with several other components in flashrom:

```mermaid
graph TD
    bitbang["Bitbanging SPI Implementation"]
    spi["SPI Interface"]
    prog["Programmer Interface"]
    chip["Flash Chip Operations"]
    
    bitbang -->|"implements"| spi
    prog -->|"uses"| bitbang
    bitbang -->|"enables"| chip
    
    subgraph "Example Programmers Using Bitbanging"
        bp["Bus Pirate*"]
        ft["FT2232*"]
    end
    
    bp -->|"could use"| bitbang
    ft -->|"could use"| bitbang
    
    style bitbang stroke-width:2px
    
    note["*Some programmers implement their own<br>bitbanging rather than using this module"]
    bp --- note
    ft --- note
```

Sources: [buspirate_spi.c:175-183](), [ft2232_spi.c:293-301]()

## Comparison with Hardware SPI Controllers

While the bitbanging implementation offers flexibility, it has different characteristics compared to hardware SPI controllers:

| Aspect | Bitbanging SPI | Hardware Controllers |
|--------|----------------|----------------------|
| Speed | Slower (software-limited) | Faster (hardware-accelerated) |
| Flexibility | Highly flexible, works on any GPIO | Limited to specific hardware |
| CPU Usage | Higher (active bit manipulation) | Lower (hardware handles details) |
| Implementation | Simple (just GPIO functions) | Complex (hardware registers) |

Sources: [ichspi.c:1112-1140](), [sb600spi.c:305-344](), [it87spi.c:162-231]()

## Conclusion

The bitbanging SPI implementation provides a flexible, reusable framework for implementing SPI communication through GPIO manipulation. It allows programmer modules to support SPI flash chips with minimal code by implementing just a few GPIO control functions.

---

# Page: Programmer Interfaces

# Programmer Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitbang_spi.c](bitbang_spi.c)
- [buspirate_spi.c](buspirate_spi.c)
- [dediprog.c](dediprog.c)
- [digilent_spi.c](digilent_spi.c)
- [dummyflasher.c](dummyflasher.c)
- [ft2232_spi.c](ft2232_spi.c)
- [jlink_spi.c](jlink_spi.c)
- [linux_spi.c](linux_spi.c)
- [mstarddc_spi.c](mstarddc_spi.c)
- [ni845x_spi.c](ni845x_spi.c)
- [pickit2_spi.c](pickit2_spi.c)
- [raiden_debug_spi.c](raiden_debug_spi.c)
- [realtek_mst_i2c_spi.c](realtek_mst_i2c_spi.c)
- [serial.c](serial.c)
- [serprog.c](serprog.c)
- [tests/dediprog.c](tests/dediprog.c)
- [tests/io_mock.c](tests/io_mock.c)
- [tests/linux_spi.c](tests/linux_spi.c)
- [tests/mediatek_i2c_spi.c](tests/mediatek_i2c_spi.c)
- [tests/nicrealtek.c](tests/nicrealtek.c)
- [tests/parade_lspcon.c](tests/parade_lspcon.c)
- [tests/realtek_mst_i2c_spi.c](tests/realtek_mst_i2c_spi.c)
- [usbblaster_spi.c](usbblaster_spi.c)

</details>



This page documents the programmer interfaces in the flashrom project. Programmer interfaces are the hardware-level abstraction layer that allows flashrom to communicate with SPI flash chips using various hardware devices and protocols. This document explains the architecture, implementation, and usage of these interfaces.

For information about specific flash chip operations, see [Flash Chip Database and Operations](#2). For details on how to use the command-line interface with different programmers, see [Command-Line Interface](#7).

## Architecture Overview

Programmer interfaces bridge the flashrom core functionality with the physical flash chips. Each programmer implements specific protocols to communicate with the flash hardware through different bus types.

```mermaid
classDiagram
    class "programmer_entry" {
        +name: string
        +type: enum
        +devs: struct
        +init(): int
    }
    
    class "spi_master" {
        +features: unsigned int
        +max_data_read: size_t
        +max_data_write: size_t
        +command(): int
        +read(): int
        +write_256(): int
        +shutdown(): int
    }
    
    class "opaque_master" {
        +probe(): int
        +read(): int
        +write(): int
        +erase(): int
    }
    
    class "Dummy_Flasher" {
        +implements all masters
    }
    
    class "Dediprog" {
        +USB-based programmer
    }
    
    class "FT2232_SPI" {
        +FTDI-based programmer
    }
    
    class "Serprog" {
        +Serial port protocol
    }
    
    class "BusPirate_SPI" {
        +Serial-based programmer
    }
    
    class "RaidenDebug_SPI" {
        +USB-based programmer
    }
    
    programmer_entry <|-- Dummy_Flasher: implements
    programmer_entry <|-- Dediprog: implements
    programmer_entry <|-- FT2232_SPI: implements
    programmer_entry <|-- Serprog: implements
    programmer_entry <|-- BusPirate_SPI: implements
    programmer_entry <|-- RaidenDebug_SPI: implements
    
    Dummy_Flasher --> spi_master: registers
    Dummy_Flasher --> opaque_master: registers
    Dediprog --> spi_master: registers
    FT2232_SPI --> spi_master: registers
    Serprog --> spi_master: registers
    BusPirate_SPI --> spi_master: registers
    RaidenDebug_SPI --> spi_master: registers
```

Sources: [dummyflasher.c:962-997](), [ft2232_spi.c:293-301](), [dediprog.c:1431-1453](), [serprog.c:460-469](), [buspirate_spi.c:175-183]()

## Common Interface Structure

All programmer interfaces follow a common structure, implementing one or more of these interfaces:

```mermaid
classDiagram
    class "programmer_entry" {
        +name: string
        +type: enum programmer_type
        +devs: struct dev_entry*
        +init(const struct programmer_cfg*): int
    }
    
    class "spi_master" {
        +features: unsigned int
        +max_data_read: size_t
        +max_data_write: size_t
        +command(const struct flashctx*, unsigned int, unsigned int, const unsigned char*, unsigned char*): int
        +read(struct flashctx*, uint8_t*, unsigned int, unsigned int): int
        +write_256(struct flashctx*, const uint8_t*, unsigned int, unsigned int): int
        +shutdown(void*): int
    }
    
    class "opaque_master" {
        +probe(struct flashctx*): int
        +read(struct flashctx*, uint8_t*, unsigned int, unsigned int): int
        +write(struct flashctx*, const uint8_t*, unsigned int, unsigned int): int
        +erase(struct flashctx*, unsigned int, unsigned int): int
        +shutdown(void*): int
    }
    
    programmer_entry --> spi_master: may register
    programmer_entry --> opaque_master: may register
```

### Programmer Entry

Each programmer provides a `programmer_entry` structure that contains:

| Field | Purpose |
|-------|---------|
| `name` | Identifier of the programmer (used with `-p` CLI option) |
| `type` | Interface type (USB, PCI, etc.) |
| `devs` | List of supported devices |
| `init` | Initialization function |

The initialization function typically:
1. Parses programmer-specific parameters
2. Opens/configures hardware devices
3. Registers one or more master interfaces (SPI, etc.)

Sources: [ft2232_spi.c:705-710](), [dediprog.c:1536-1541](), [serprog.c:864-869](), [buspirate_spi.c:799-804]()

### SPI Master Interface

The SPI master interface is the most common interface. It provides functions for:

| Function | Purpose |
|----------|---------|
| `command` | Sends SPI commands to the chip |
| `read` | Reads data from the flash chip |
| `write_256` | Writes data up to 256 bytes |
| `shutdown` | Cleans up resources |

Sources: [dummyflasher.c:961-974](), [ft2232_spi.c:293-301](), [dediprog.c:1431-1453](), [serprog.c:460-469]()

## Communication Flow

The following diagram shows how a typical SPI command flows through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "Flashrom Core"
    participant Prog as "Programmer Interface"
    participant Hardware as "Hardware Device"
    participant Chip as "Flash Chip"
    
    User->>Core: Invoke operation
    Core->>Prog: spi_send_command()
    Prog->>Hardware: Format command packet
    Hardware->>Chip: Send SPI signals
    Chip-->>Hardware: Response
    Hardware-->>Prog: Raw data
    Prog-->>Core: Formatted response
    Core-->>User: Operation result
```

Sources: [ft2232_spi.c:219-291](), [dediprog.c:734-763](), [serprog.c:394-422](), [buspirate_spi.c:207-259]()

## Programmer Types

Flashrom supports several types of programmer interfaces:

### External USB Programmers

These programmers connect through USB and implement vendor-specific protocols:

1. **Dediprog** - Commercial programmers (SF100, SF600, etc.)
   - USB-based programming
   - Supports high-speed transfers
   - Multiple protocols based on firmware version

2. **FT2232 SPI** - FTDI-based programmers
   - Uses MPSSE mode to implement SPI
   - Compatible with various devices (FT2232H, FT4232H, etc.)
   - Configurable SPI speed and pin assignments

3. **CH347 SPI** - Similar to FT2232 but with CH347 chip

4. **Raiden Debug SPI** - Google Chromium OS programmer
   - USB-based programmer with custom protocol
   - Used in Google Servo debug boards

Sources: [dediprog.c:149-199](), [ft2232_spi.c:62-82](), [raiden_debug_spi.c:37-127]()

### Serial Port Programmers

These programmers communicate over serial ports:

1. **Serprog** - Serial programmer protocol
   - Vendor-agnostic protocol
   - Can work over TCP/IP or real serial ports
   - Implemented by various hardware like Arduino-based programmers

2. **Bus Pirate SPI** - Multi-tool hardware interface
   - Serial port communication
   - Multiple SPI speed options
   - Configurable pin settings

Sources: [serprog.c:42-68](), [buspirate_spi.c:26-65]()

### Linux System Interfaces

1. **Linux SPI** - Linux kernel's SPI interface
   - Uses `/dev/spidevX.Y` devices
   - Provides direct hardware access on Linux systems
   - Works with SoCs like Raspberry Pi, BeagleBone, etc.

Sources: [linux_spi.c:39-49](), [linux_spi.c:113-121]()

### Testing and Development Interfaces

1. **Dummy Flasher** - Simulation interface for testing
   - Can emulate various flash chips
   - Useful for development and testing
   - Can save/restore flash contents to/from files

Sources: [dummyflasher.c:31-107]()

## SPI Command Implementation

SPI communication is the most common method for accessing flash chips. The implementation typically involves:

```mermaid
flowchart TD
    A["Prepare SPI Command"] --> B["Assert CS# (Chip Select)"]
    B --> C["Send Command Bytes"]
    C --> D["Send Address Bytes (if needed)"]
    D --> E["Send/Receive Data"]
    E --> F["Deassert CS#"]
    
    subgraph "USB Programmers"
        G["Format USB Control/Bulk Transfer"]
        H["Handle USB Protocol"]
    end
    
    subgraph "Serial Programmers"
        I["Format Serial Protocol Command"]
        J["Parse Response"]
    end
    
    C -.-> G
    D -.-> G
    E -.-> G
    G -.-> H
    
    C -.-> I
    D -.-> I
    E -.-> I
    I -.-> J
```

### Common Patterns

Most SPI implementations follow these patterns:

1. **Command Structure**:
   - First byte is the SPI opcode (READ, WRITE, etc.)
   - Next bytes are address (if needed)
   - Followed by data (for writes)

2. **Data Chunking**:
   - Large transfers are broken into chunks (typically 512 bytes or device-specific limits)
   - Each chunk is sent as a separate hardware transaction

3. **Error Handling**:
   - Status checking after each command
   - Timeouts for unresponsive devices
   - Validation of returned data

Sources: [dediprog.c:394-437](), [ft2232_spi.c:219-291](), [serprog.c:394-422]()

## Adding New Programmers

To add a new programmer interface to flashrom:

1. Create a new file for your programmer implementation
2. Define the `programmer_entry` structure with initialization function
3. Implement an appropriate master interface (typically `spi_master`)
4. Register the master interface in your initialization function
5. Add your programmer to the global programmer list

The typical structure for a new programmer implementation is:

```
my_programmer_init() {
    // Parse parameters
    // Open/configure hardware
    // Allocate resources
    
    // Register programmer interface
    return register_spi_master(&spi_master_my_programmer, my_data);
}

const struct programmer_entry programmer_my_programmer = {
    .name = "my_programmer",
    .type = MY_TYPE,
    .devs = my_devices,
    .init = my_programmer_init,
};
```

Sources: [dummyflasher.c:3192-3197](), [ft2232_spi.c:705-710](), [dediprog.c:1536-1541]()

## Feature Support Matrix

Different programmers support different features. Here's a summary of key features:

| Programmer | 4-Byte Address | DMA | High Speed | Write Protection |
|------------|----------------|-----|------------|------------------|
| Dediprog | Yes | Yes | Yes | Yes |
| FT2232 SPI | Yes | No | Yes | No |
| Serprog | Yes | No | Protocol-dependent | Limited |
| Bus Pirate | Yes | No | No | No |
| Linux SPI | Yes | Yes | Hardware-dependent | No |
| Dummy Flasher | Yes | No | N/A | Yes (simulated) |

Sources: [dummyflasher.c:962-964](), [ft2232_spi.c:294](), [dediprog.c:1432](), [serprog.c:462](), [buspirate_spi.c:176](), [linux_spi.c:114]()

## Troubleshooting

Common issues with programmer interfaces:

1. **USB Communication Failures**
   - Check device permissions
   - Verify USB cables and connections
   - Try different USB ports

2. **SPI Clock Speed Issues**
   - Reduce speed for problematic devices
   - Some chips cannot operate at maximum speeds

3. **Write Protection**
   - Ensure hardware write protection is disabled
   - Some programmers can control WP pins directly

4. **Device Detection**
   - Verify correct programmer parameters
   - Check physical connections
   - Some programmers need specific initialization sequences

Sources: [ft2232_spi.c:593-626](), [dediprog.c:300-330](), [serprog.c:150-209]()

---

# Page: Internal Programmers

# Internal Programmers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atahpt.c](atahpt.c)
- [board_enable.c](board_enable.c)
- [chipset_enable.c](chipset_enable.c)
- [drkaiser.c](drkaiser.c)
- [gfxnvidia.c](gfxnvidia.c)
- [internal.c](internal.c)
- [nic3com.c](nic3com.c)
- [nicintel.c](nicintel.c)
- [nicnatsemi.c](nicnatsemi.c)
- [nicrealtek.c](nicrealtek.c)
- [pcidev.c](pcidev.c)
- [print.c](print.c)
- [satamv.c](satamv.c)
- [satasii.c](satasii.c)

</details>



## Introduction

Internal programmers in flashrom access flash chips that are directly attached to the system's motherboard using the system's own resources, without requiring external hardware. This page covers the architecture and implementation of internal programmers in flashrom, including chipset-specific enablers and PCI-based programmers.

For information about external programmers that use dedicated hardware devices connected via USB or serial ports, see [External USB Programmers](#6.2) and [Serial Port Programmers](#6.3).

## Internal Programmer Architecture

Internal programmers interact directly with the system's hardware through various buses (LPC, FWH, Parallel, SPI) to access and program flash memory chips. The system detects and configures the appropriate chipset, enables flash access, and initializes the necessary bus interfaces.

```mermaid
graph TD
    classDef nodesClass stroke:#333,stroke-width:1px;

    User["User"] --> CLI["Command Line Interface"]
    CLI --> InternalProgrammer["internal programmer"]
    
    InternalProgrammer --> ChipsetDetection["Chipset Detection"]
    InternalProgrammer --> FlashEnable["Flash Access Enabling"]
    InternalProgrammer --> BusInit["Bus Initialization"]
    InternalProgrammer --> SafetyChecks["Laptop/Safety Checks"]
    
    ChipsetDetection --> PCI["PCI Enumeration"]
    FlashEnable --> ChipsetSpecific["Chipset-Specific Enabling"]
    FlashEnable --> BoardSpecific["Board-Specific Enabling"]
    
    BusInit --> ParallelBus["Parallel Bus"]
    BusInit --> LPC_FWH["LPC/FWH Bus"]
    BusInit --> SPIBus["SPI Bus"]
    
    ParallelBus --> FlashChip["Flash Chip"]
    LPC_FWH --> FlashChip
    SPIBus --> FlashChip
    
    class User,CLI,InternalProgrammer,ChipsetDetection,FlashEnable,BusInit,SafetyChecks,PCI,ChipsetSpecific,BoardSpecific,ParallelBus,LPC_FWH,SPIBus,FlashChip nodesClass;
```

Sources: [internal.c:142-271](internal.c:142-271), [chipset_enable.c:779-838](chipset_enable.c:779-838)

## Initialization Process

The initialization sequence for internal programmers involves several steps to safely access the flash chip.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Flashrom as "Flashrom Core"
    participant Internal as "Internal Programmer"
    participant PCI as "PCI Subsystem"
    participant Chipset as "Chipset Handler"
    participant Board as "Board Handler"
    participant Flash as "Flash Chip"
    
    User->>Flashrom: flashrom -p internal
    Flashrom->>Internal: Initialize
    
    Internal->>Internal: Process parameters
    
    Internal->>PCI: Initialize PCI
    PCI-->>Internal: PCI initialized
    
    Internal->>Internal: Check for MTD
    
    Internal->>PCI: Detect chipset
    PCI-->>Internal: Chipset information
    
    Internal->>Internal: DMI initialization (laptop detection)
    
    Internal->>Board: Board-specific pre-setup
    Board-->>Internal: Pre-setup complete
    
    Internal->>Internal: Probe for Super I/O
    
    Internal->>Chipset: chipset_flash_enable()
    Chipset-->>Internal: Flash access enabled
    
    Internal->>Board: board_flash_enable()
    Board-->>Internal: Board setup complete
    
    Internal->>Internal: Initialize bus interfaces
    
    Internal->>Flashrom: Initialization complete
    Flashrom->>Flash: Perform operations (read/write/erase)
```

Sources: [internal.c:142-271](internal.c:142-271)

## Supported Buses

The internal programmer can access flash chips through several different bus types depending on the chipset. The main buses are:

| Bus Type | Description | Variable |
|----------|-------------|----------|
| Parallel | Direct parallel memory access | `BUS_PARALLEL` |
| LPC | Low Pin Count bus | `BUS_LPC` |
| FWH | Firmware Hub interface | `BUS_FWH` |
| SPI | Serial Peripheral Interface | `BUS_SPI` |

These buses are tracked in the `internal_buses_supported` variable, which maintains a bitmask of available buses after chipset detection and configuration.

Sources: [internal.c:32](internal.c:32), [internal.c:167](internal.c:167)

## Chipset Detection and Access Enabling

### Chipset Detection

Flashrom identifies the system chipset through PCI enumeration, looking for known vendor and device IDs. The detected chipset determines which flash access methods are available.

```mermaid
graph TD
    classDef nodesClass stroke:#333,stroke-width:1px;

    PCI["PCI Initialization"] --> ChipsetDetect["Chipset Detection"]
    
    ChipsetDetect --> Intel["Intel Chipsets"]
    ChipsetDetect --> AMD["AMD Chipsets"]
    ChipsetDetect --> VIA["VIA Chipsets"]
    ChipsetDetect --> NVIDIA["NVIDIA Chipsets"]
    ChipsetDetect --> SiS["SiS Chipsets"]
    ChipsetDetect --> Others["Other Chipsets"]
    
    Intel --> ICH["ICH Series"]
    Intel --> PCH["PCH Series"]
    
    ICH --> ICH9["ICH9"]
    ICH --> ICH10["ICH10"]
    PCH --> IbexPeak["5 Series (Ibex Peak)"]
    PCH --> CougarPoint["6 Series (Cougar Point)"]
    PCH --> Modern["7/8/9/100+ Series"]
    
    class PCI,ChipsetDetect,Intel,AMD,VIA,NVIDIA,SiS,Others,ICH,PCH,ICH9,ICH10,IbexPeak,CougarPoint,Modern nodesClass;
```

Sources: [chipset_enable.c:118-134](chipset_enable.c:118-134), [chipset_enable.c:589-738](chipset_enable.c:589-738)

### Flash Access Enabling

Once the chipset is detected, flashrom enables flash access through chipset-specific registers. For example, on Intel chipsets:

1. It configures the BIOS_CNTL register to enable writes and disable locking
2. It sets up the FWH (Firmware Hub) decode registers for proper memory mapping
3. It handles specific requirements of different chipset generations

Sources: [chipset_enable.c:269-379](chipset_enable.c:269-379), [chipset_enable.c:381-554](chipset_enable.c:381-554)

## PCI-Based Internal Programmers

In addition to direct motherboard access, flashrom includes several PCI-based internal programmers that access flash chips through various PCI devices.

```mermaid
graph TD
    classDef nodesClass stroke:#333,stroke-width:1px;

    Internal["Internal Programmers"]
    
    Internal --> DirectMB["Direct Motherboard Access"]
    Internal --> PCI_Based["PCI-Based Programmers"]
    
    PCI_Based --> NIC["Network Card Programmers"]
    PCI_Based --> Graphics["Graphics Card Programmers"]
    PCI_Based --> Storage["Storage Controller Programmers"]
    PCI_Based --> Misc["Miscellaneous PCI Programmers"]
    
    NIC --> NIC3COM["nic3com (3COM)"]
    NIC --> NICRealtek["nicrealtek (Realtek)"]
    NIC --> NICNatsemi["nicnatsemi (National Semiconductor)"]
    NIC --> NICIntel["nicintel (Intel)"]
    
    Graphics --> GFXNvidia["gfxnvidia (NVIDIA)"]
    
    Storage --> SATASII["satasii (Silicon Image)"]
    Storage --> SATAMV["satamv (Marvell)"]
    
    Misc --> DrKaiser["drkaiser"]
    Misc --> ATAHPT["atahpt (Highpoint)"]
    
    DirectMB --> ChipsetEnable["Chipset-Specific Enable"]
    DirectMB --> BoardEnable["Board-Specific Enable"]
    
    class Internal,DirectMB,PCI_Based,NIC,Graphics,Storage,Misc,NIC3COM,NICRealtek,NICNatsemi,NICIntel,GFXNvidia,SATASII,SATAMV,DrKaiser,ATAHPT,ChipsetEnable,BoardEnable nodesClass;
```

Each PCI-based programmer implements:
1. Device detection through PCI enumeration
2. Memory or I/O mapping to the flash chip
3. Read/write functions for flash access

Sources: [nic3com.c:98-158](nic3com.c:98-158), [nicrealtek.c:94-136](nicrealtek.c:94-136), [nicnatsemi.c:85-116](nicnatsemi.c:85-116), [nicintel.c:74-123](nicintel.c:74-123), [gfxnvidia.c:103-140](gfxnvidia.c:103-140), [satasii.c:102-144](satasii.c:102-144), [satamv.c:111-201](satamv.c:111-201), [drkaiser.c:78-112](drkaiser.c:78-112), [atahpt.c:81-110](atahpt.c:81-110)

## Board-Specific Configuration

Some motherboards require special handling to enable flash access. The board-specific code:

1. Identifies specific motherboards (through DMI or coreboot tables)
2. Manipulates GPIO pins or Super I/O registers
3. Configures chipset-specific settings

For example, some boards require raising specific GPIO pins on Super I/O chips to enable flash write access:

```mermaid
graph TD
    classDef nodesClass stroke:#333,stroke-width:1px;

    BoardDetect["Board Detection"] --> BoardEnable["Board-Specific Enable"]
    
    BoardEnable --> GPIO["GPIO Configuration"]
    BoardEnable --> SuperIO["Super I/O Configuration"]
    BoardEnable --> ChipsetConfig["Chipset Configuration"]
    
    GPIO --> SetGPIO["Set GPIO pins"]
    SuperIO --> ConfigSIO["Configure Super I/O registers"]
    ChipsetConfig --> SpecialReg["Set special registers"]
    
    class BoardDetect,BoardEnable,GPIO,SuperIO,ChipsetConfig,SetGPIO,ConfigSIO,SpecialReg nodesClass;
```

Sources: [board_enable.c:39-507](board_enable.c:39-507), [internal.c:251-257](internal.c:251-257)

## Safety Features

The internal programmer includes several safety features to prevent accidental damage to systems:

### Laptop Detection

Laptops often have embedded controllers that share the flash with the BIOS. Flashrom tries to detect laptops using DMI information and takes precautions:

1. If an unknown laptop is detected, disables internal buses by default
2. Provides clear warnings about risks
3. Requires explicit command-line flags to override safety measures

Sources: [internal.c:108-140](internal.c:108-140), [internal.c:206-232](internal.c:206-232)

### Board and Flash Detection

Flashrom checks for:
1. Mainboard match with user-specified parameters
2. Proper chipset support
3. Correct flash chip detection

When a mismatch is detected, flashrom warns the user and may abort the operation unless explicitly overridden.

Sources: [internal.c:193-204](internal.c:193-204)

## Command Line Parameters

The internal programmer accepts several parameters to control its behavior:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `boardenable=force` | Force board-specific enabling | `-p internal:boardenable=force` |
| `boardmismatch=force` | Ignore board mismatch | `-p internal:boardmismatch=force` |
| `laptop=force_I_want_a_brick` | Override laptop safety checks | `-p internal:laptop=force_I_want_a_brick` |
| `laptop=this_is_not_a_laptop` | Indicate system is not a laptop | `-p internal:laptop=this_is_not_a_laptop` |
| `mainboard=vendor:model` | Specify mainboard vendor and model | `-p internal:mainboard=ASUS:P5A` |
| `fwh_idsel=value` | Set Firmware Hub ID selection | `-p internal:fwh_idsel=0x12345` |

Sources: [internal.c:35-106](internal.c:35-106), [chipset_enable.c:430-468](chipset_enable.c:430-468)

## Conclusion

The internal programmer provides a powerful way to access flash chips directly on the motherboard, but requires careful attention to system-specific details and safety considerations. It supports a wide range of chipsets and buses, and includes special handling for various motherboards and PCI devices.

---

# Page: External USB Programmers

# External USB Programmers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dediprog.c](dediprog.c)
- [digilent_spi.c](digilent_spi.c)
- [jlink_spi.c](jlink_spi.c)
- [linux_spi.c](linux_spi.c)
- [mstarddc_spi.c](mstarddc_spi.c)
- [ni845x_spi.c](ni845x_spi.c)
- [pickit2_spi.c](pickit2_spi.c)
- [raiden_debug_spi.c](raiden_debug_spi.c)
- [realtek_mst_i2c_spi.c](realtek_mst_i2c_spi.c)
- [tests/dediprog.c](tests/dediprog.c)
- [tests/io_mock.c](tests/io_mock.c)
- [tests/linux_spi.c](tests/linux_spi.c)
- [tests/mediatek_i2c_spi.c](tests/mediatek_i2c_spi.c)
- [tests/nicrealtek.c](tests/nicrealtek.c)
- [tests/parade_lspcon.c](tests/parade_lspcon.c)
- [tests/realtek_mst_i2c_spi.c](tests/realtek_mst_i2c_spi.c)
- [usbblaster_spi.c](usbblaster_spi.c)

</details>



This page documents the external USB-based programmer interfaces supported by flashrom. These programmers provide a way to read, write, and erase flash chips via USB connection without requiring direct access to a motherboard. For information about internal programmers that use motherboard chipsets directly, see [Internal Programmers](#6.1). For serial port-based programmers, see [Serial Port Programmers](#6.3).

## Architecture Overview

All USB programmers in flashrom follow a common architecture pattern based on the `programmer_entry` interface and the `spi_master` structure.

```mermaid
classDiagram
    class programmer_entry {
        +name: string
        +type: enum
        +devs: struct dev_entry
        +init(cfg): int
    }
    
    class spi_master {
        +features: int
        +max_data_read: unsigned int
        +max_data_write: unsigned int
        +command(flash, writecnt, readcnt, writearr, readarr): int
        +read(flash, buf, start, len): int
        +write_256(flash, buf, start, len): int
        +shutdown(data): int
    }
    
    class usb_programmer_data {
        +device_handle: pointer
        +configuration_data: struct
    }
    
    programmer_entry --> "1" spi_master: registers
    spi_master --> "1" usb_programmer_data: uses
```

Each USB programmer follows this implementation pattern:

1. Define a `programmer_entry` structure with an initialization function
2. Implement a `spi_master` structure with SPI operations
3. Create a programmer-specific data structure to track state
4. Use USB libraries (libusb, etc.) to communicate with the hardware

Sources: [dediprog.c:1032-1041](), [raiden_debug_spi.c:402-486](), [pickit2_spi.c:378-385]()

## Common USB Programmer Operations

All USB programmers implement these essential operations:

```mermaid
graph TD
    A["flashrom"] -->|calls| B["programmer_entry.init()"]
    B -->|opens| C["USB Device"]
    B -->|configures| D["Device Parameters"]
    B -->|registers| E["spi_master"]
    
    F["flashrom"] -->|calls| G["spi_master.command()"]
    G -->|sends through| C
    
    H["flashrom"] -->|calls| I["spi_master.read()/write_256()"]
    I -->|transfers data through| C
    
    J["flashrom"] -->|calls| K["spi_master.shutdown()"]
    K -->|closes| C
```

Sources: [dediprog.c:1077-1200](), [raiden_debug_spi.c:1175-1263](), [pickit2_spi.c:387-503]()

## Dedicated Flash Programmers

### DediProg (SF100, SF200, SF600)

DediProg programmers are professional SPI flash programmers supporting a wide range of chips.

```mermaid
classDiagram
    class programmer_dediprog {
        +name = "dediprog"
        +type = USB
        +devs = devs_dediprog
        +init = dediprog_init
    }
    
    class spi_master_dediprog {
        +command = dediprog_spi_send_command
        +read = dediprog_spi_read
        +write_256 = dediprog_spi_write_256
        +shutdown = dediprog_shutdown
    }
    
    class dediprog_data {
        +usb_ctx: libusb_context*
        +handle: libusb_device_handle*
        +firmwareversion: int
        +devicetype: enum
    }
    
    programmer_dediprog --> spi_master_dediprog: registers
    spi_master_dediprog --> dediprog_data: uses
```

Key features:
- Models: SF100, SF200, SF600
- Multiple firmware protocol versions
- Voltage control: 1.8V, 2.5V, 3.5V
- Configurable SPI speed up to 24MHz
- LED status indicators

Sources: [dediprog.c:131-146](), [dediprog.c:544-584](), [dediprog.c:729-728]()

### Raiden Debug SPI

Google's Raiden Debug SPI is a USB SPI interface designed for Chromium OS development.

```mermaid
classDiagram
    class programmer_raiden_debug_spi {
        +name = "raiden_debug_spi"
        +type = USB
        +devs = devs_raiden
        +init = raiden_debug_spi_init
    }
    
    class spi_master_raiden {
        +command = raiden_debug_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = raiden_debug_spi_shutdown
    }
    
    class raiden_debug_spi_data {
        +dev: struct usb_device*
        +in_ep: uint8_t
        +out_ep: uint8_t
        +protocol_version: uint8_t
        +max_spi_write_count: uint16_t
        +max_spi_read_count: uint16_t
    }
    
    programmer_raiden_debug_spi --> spi_master_raiden: registers
    spi_master_raiden --> raiden_debug_spi_data: uses
```

Key features:
- Two protocol versions (V1 and V2)
- Protocol V2 supports larger transfers
- Error recovery mechanisms
- USB Class filtering for device detection
- Specifically designed for Chromium OS hardware

Sources: [raiden_debug_spi.c:452-455](), [raiden_debug_spi.c:766-933](), [raiden_debug_spi.c:472-559]()

## Repurposed Development Tools

### PICkit2 SPI

Microchip's PICkit2 can be used for SPI flash programming through customized pin configuration.

```mermaid
classDiagram
    class programmer_pickit2_spi {
        +name = "pickit2_spi"
        +type = USB
        +devs = devs_pickit2_spi
        +init = pickit2_spi_init
    }
    
    class spi_master_pickit2 {
        +command = pickit2_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = pickit2_shutdown
    }
    
    class pickit2_spi_data {
        +pickit2_handle: libusb_device_handle*
    }
    
    programmer_pickit2_spi --> spi_master_pickit2: registers
    spi_master_pickit2 --> pickit2_spi_data: uses
```

Key features:
- Pin mapping: VPP/MCLR→/CS, PGD→MISO, PDC→SCLK, AUX→MOSI
- Voltage control from 1.8V to 3.5V
- SPI speeds from 375kHz to 1MHz
- Uses USB interrupt transfers

Sources: [pickit2_spi.c:201-290](), [pickit2_spi.c:176-198](), [pickit2_spi.c:17-32]()

### J-Link SPI

SEGGER's J-Link debug probe can be used for SPI flash programming with flexibly configurable pins.

```mermaid
classDiagram
    class programmer_jlink_spi {
        +name = "jlink_spi"
        +type = OTHER
        +init = jlink_spi_init
    }
    
    class spi_master_jlink_spi {
        +command = jlink_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = jlink_spi_shutdown
    }
    
    class jlink_spi_data {
        +ctx: struct jaylink_context*
        +devh: struct jaylink_device_handle*
        +cs: enum cs_wiring
        +enable_target_power: bool
    }
    
    programmer_jlink_spi --> spi_master_jlink_spi: registers
    spi_master_jlink_spi --> jlink_spi_data: uses
```

Key features:
- Chip select options: RESET(pin 15), TRST(pin 3), or TMS(pin 7)
- Uses JTAG interface for SPI operations
- Configurable SPI speed
- Optional target power control
- Uses libjaylink library

Sources: [jlink_spi.c:204-214](), [jlink_spi.c:126-180](), [jlink_spi.c:53-57]()

### USB-Blaster SPI

Altera's USB-Blaster FPGA programmer can be repurposed for SPI flash access.

```mermaid
classDiagram
    class programmer_usbblaster_spi {
        +name = "usbblaster_spi"
        +type = USB
        +devs = devs_usbblasterspi
        +init = usbblaster_spi_init
    }
    
    class spi_master_usbblaster {
        +command = usbblaster_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = usbblaster_shutdown
    }
    
    class usbblaster_spi_data {
        +ftdic: struct ftdi_context
    }
    
    programmer_usbblaster_spi --> spi_master_usbblaster: registers
    spi_master_usbblaster --> usbblaster_spi_data: uses
```

Key features:
- Uses "Active Serial" mode pin configuration
- Pin mapping: DCLK→SCLK, DATAOUT→MISO, nCS→/CS, ASDI→MOSI
- Requires bit-reversal for SPI data due to JTAG interface design
- Uses libftdi library

Sources: [usbblaster_spi.c:166-173](), [usbblaster_spi.c:132-158](), [usbblaster_spi.c:17-32]()

### NI USB-845x SPI

National Instruments USB-845x devices provide professional SPI/I2C interfaces.

```mermaid
classDiagram
    class programmer_ni845x_spi {
        +name = "ni845x_spi"
        +type = OTHER
        +init = ni845x_spi_init
    }
    
    class spi_master_ni845x {
        +command = ni845x_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = ni845x_spi_shutdown
    }
    
    class ni845x_spi_data {
        +device_handle: uInt32
        +configuration_handle: NiHandle
        +io_voltage_in_mV: uint16_t
        +ignore_io_voltage_limits: bool
    }
    
    programmer_ni845x_spi --> spi_master_ni845x: registers
    spi_master_ni845x --> ni845x_spi_data: uses
```

Key features:
- Supports USB-8451 and USB-8452 models
- USB-8452 supports configurable voltage levels (1.2V to 3.3V)
- Configurable SPI clock speed
- Uses vendor-provided NI driver library

Sources: [ni845x_spi.c:434-444](), [ni845x_spi.c:394-413](), [ni845x_spi.c:48-55]()

## Platform-Specific and I2C-to-SPI Programmers

### Realtek MST I2C SPI

Uses I2C to communicate with Realtek Multi-Stream Transport devices that have embedded SPI flash.

```mermaid
classDiagram
    class programmer_realtek_mst_i2c_spi {
        +name = "realtek_mst_i2c_spi"
        +type = OTHER
        +init = realtek_mst_i2c_spi_init
    }
    
    class spi_master_i2c_realtek_mst {
        +command = realtek_mst_i2c_spi_send_command
        +read = realtek_mst_i2c_spi_read
        +write_256 = realtek_mst_i2c_spi_write_256
        +shutdown = realtek_mst_i2c_spi_shutdown
    }
    
    class realtek_mst_i2c_spi_data {
        +fd: int
        +reset: bool
    }
    
    programmer_realtek_mst_i2c_spi --> spi_master_i2c_realtek_mst: registers
    spi_master_i2c_realtek_mst --> realtek_mst_i2c_spi_data: uses
```

Key features:
- Uses I2C to communicate with Realtek MST devices
- Requires ISP mode entry sequence
- Uses GPIO toggle for write protection
- Per-page write operations with 128-byte pages

Sources: [realtek_mst_i2c_spi.c:435-442](), [realtek_mst_i2c_spi.c:213-289](), [realtek_mst_i2c_spi.c:52-56]()

### MSTAR DDC SPI

Uses I2C/DDC to communicate with MSTAR display controller devices with embedded SPI flash.

```mermaid
classDiagram
    class programmer_mstarddc_spi {
        +name = "mstarddc_spi"
        +type = OTHER
        +init = mstarddc_spi_init
    }
    
    class spi_master_mstarddc {
        +command = mstarddc_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = mstarddc_spi_shutdown
    }
    
    class mstarddc_spi_data {
        +fd: int
        +addr: int
        +doreset: bool
    }
    
    programmer_mstarddc_spi --> spi_master_mstarddc: registers
    spi_master_mstarddc --> mstarddc_spi_data: uses
```

Key features:
- Uses DDC/I2C for communication
- Special command protocol for SPI access
- Optional device reset on shutdown
- Access via Linux I2C device

Sources: [mstarddc_spi.c:140-147](), [mstarddc_spi.c:72-138](), [mstarddc_spi.c:32-36]()

### Digilent SPI

Provides SPI access through Digilent's JTAG programmers.

```mermaid
classDiagram
    class programmer_digilent_spi {
        +name = "digilent_spi"
        +type = USB
        +devs = devs_digilent_spi
        +init = digilent_spi_init
    }
    
    class spi_master_digilent {
        +command = digilent_spi_send_command
        +read = default_spi_read
        +write_256 = default_spi_write_256
        +shutdown = digilent_spi_shutdown
    }
    
    class digilent_spi_data {
        +handle: struct libusb_device_handle*
        +reset_board: bool
    }
    
    programmer_digilent_spi --> spi_master_digilent: registers
    spi_master_digilent --> digilent_spi_data: uses
```

Key features:
- Uses Digilent JTAG programmers
- Implements SPI via command protocol
- Custom USB command protocol for different operations
- Optional board reset on shutdown

Sources: [digilent_spi.c:56-59](), [digilent_spi.c:704-734]()

## Command-Line Usage

To use an external USB programmer with flashrom, specify the programmer type with `-p` and any necessary options:

```
flashrom -p programmer_name[:option1=value1][,option2=value2]...
```

### Common Options

| Programmer | Options | Description |
|------------|---------|-------------|
| dediprog   | voltage=x | Set voltage (1.8, 2.5, 3.5) |
|            | spispeed=x | Set SPI clock speed (8M, 12M, 24M, etc.) |
|            | device=x | Select specific device by index |
|            | target=x | Select flash target (1 or 2) |
| raiden_debug_spi | spispeed=x | Set SPI clock speed in kHz |
| jlink_spi  | spispeed=x | Set SPI clock speed in kHz |
|            | serial=x | Select device by serial number |
|            | cs=x | Select chip select (reset, trst, tms) |
|            | power=on | Enable target power |
| pickit2_spi | voltage=x | Set voltage (e.g., 3.3V) |
|            | spispeed=x | Set SPI clock speed (1M, 500k, etc.) |
| ni845x_spi | voltage=x | Set voltage level |
|            | spispeed=x | Set SPI clock speed in kHz |
| realtek_mst_i2c_spi | bus=x | Specify I2C bus number |
|            | enter_isp=0/1 | Control ISP mode entry |
|            | reset_mcu=0/1 | Control MCU reset on exit |
|            | allow_brick=yes | Required safety override |
| mstarddc_spi | dev=device:addr | Specify I2C device and address |
|            | noreset=1 | Don't reset device on exit |

### Usage Examples

```bash
# DediProg with 3.3V and 8MHz SPI clock
flashrom -p dediprog:voltage=3.3V,spispeed=8M

# Raiden Debug SPI with 2MHz clock
flashrom -p raiden_debug_spi:spispeed=2000

# J-Link with specific serial number and RESET as chip select
flashrom -p jlink_spi:serial=123456,cs=reset

# PICkit2 with 3.3V
flashrom -p pickit2_spi:voltage=3.3V

# Realtek MST via I2C bus 3
flashrom -p realtek_mst_i2c_spi:bus=3,allow_brick=yes

# MSTAR DDC via I2C
flashrom -p mstarddc_spi:dev=/dev/i2c-3:0x4a
```

## Implementation Details

All USB programmers implement these key components:

1. **Initialization**: Open and configure the USB device
   - Set speed, voltage, and other parameters
   - Allocate programmer-specific data structure
   - Register SPI master interface

2. **SPI Command**: Transfer SPI commands via USB
   - Manage chip select signal
   - Handle data formatting requirements
   - Transfer data via appropriate USB endpoints

3. **Read/Write Operations**: Transfer data to/from the flash chip
   - Some implement custom operations
   - Others use default implementations

4. **Shutdown**: Clean up resources on exit
   - Close USB device
   - Free allocated memory
   - Optional chip reset or state restoration

This modular design allows flashrom to support many different USB programmers while providing a consistent interface for flash operations.

Sources: [dediprog.c:996-1030](), [raiden_debug_spi.c:1009-1032](), [pickit2_spi.c:339-372]()

---

# Page: Serial Port Programmers

# Serial Port Programmers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitbang_spi.c](bitbang_spi.c)
- [buspirate_spi.c](buspirate_spi.c)
- [dummyflasher.c](dummyflasher.c)
- [ft2232_spi.c](ft2232_spi.c)
- [raiden_debug_spi.c](raiden_debug_spi.c)
- [realtek_mst_i2c_spi.c](realtek_mst_i2c_spi.c)
- [serial.c](serial.c)
- [serprog.c](serprog.c)
- [tests/dediprog.c](tests/dediprog.c)
- [tests/io_mock.c](tests/io_mock.c)
- [tests/linux_spi.c](tests/linux_spi.c)
- [tests/mediatek_i2c_spi.c](tests/mediatek_i2c_spi.c)
- [tests/nicrealtek.c](tests/nicrealtek.c)
- [tests/parade_lspcon.c](tests/parade_lspcon.c)
- [tests/realtek_mst_i2c_spi.c](tests/realtek_mst_i2c_spi.c)

</details>



This document describes the serial port-based programmer interfaces in flashrom. These programmers connect to the computer via a serial port (often over USB) and provide a way to program flash chips without direct access to the system buses. The implementation includes both programmers that follow standardized protocols and specific hardware devices with serial interfaces.

For USB-based external programmers, see [External USB Programmers](#6.2).

## Overview of Serial Port Programmers

Flashrom supports two primary serial port programmer interfaces:

1. **serprog (Serial Programmer Protocol)** - A standardized protocol for serial-connected programming devices
2. **Bus Pirate SPI** - Support for the Bus Pirate multi-tool used for SPI flash programming

```mermaid
graph TD
    classDef standardClass fill:#ddd,stroke:#333,stroke-width:1px
    classDef hardwareClass fill:#eee,stroke:#333,stroke-width:1px

    User["User"] --> Command["flashrom Command Line"]
    Command --> SerialPort["Serial Port Interface"]
    
    SerialPort --> SerprogProtocol["Serprog Protocol"]
    SerialPort --> BusPirateProtocol["Bus Pirate Protocol"]
    
    SerprogProtocol --> SerprogDevice["Serprog-compatible Device"]
    BusPirateProtocol --> BusPirateDevice["Bus Pirate Hardware"]
    
    SerprogDevice --> FlashChip1["Flash Chip via SPI/Parallel"]
    BusPirateDevice --> FlashChip2["Flash Chip via SPI"]
    
    class SerprogProtocol,BusPirateProtocol standardClass
    class SerprogDevice,BusPirateDevice hardwareClass
```

Sources: [serprog.c](), [buspirate_spi.c]()

## Serial Port Communication Layer

All serial port programmers rely on a common set of serial port functions to establish and maintain communication with external devices.

```mermaid
classDiagram
    class "Serial Port Layer" {
        sp_openserport() 
        serialport_config()
        serialport_read()
        serialport_write()
        serialport_read_nonblock()
        serialport_shutdown()
    }
    
    class "Serial Programmer" {
        +init()
        +send_command()
        +read_data()
        +write_data()
        +shutdown()
    }
    
    "Serial Programmer" --> "Serial Port Layer" : uses
```

The core functions include:

| Function | Purpose |
|----------|---------|
| `sp_openserport` | Opens a serial port with specified parameters |
| `serialport_config` | Configures serial port parameters (baud rate, data bits, etc.) |
| `serialport_read` | Reads data from the serial port |
| `serialport_write` | Writes data to the serial port |
| `serialport_read_nonblock` | Non-blocking read with timeout |
| `serialport_shutdown` | Closes the serial port |

These functions handle platform-specific operations and provide a portable abstraction for both Windows and POSIX-compliant operating systems.

Sources: [serial.c:264-478]()

## Serprog Protocol

Serprog (Serial Programmer Protocol) is a standardized protocol for communicating with external programmer devices over a serial connection. It enables any device implementing this protocol to be used with flashrom.

### Protocol Basics

The protocol uses a command-response model where flashrom sends commands and the device responds with acknowledgments and data. Each command is a single byte followed by parameters (if any).

```mermaid
sequenceDiagram
    participant F as Flashrom
    participant S as Serprog Device
    
    Note over F,S: Synchronization
    F->>S: 0x00 (NOP commands)
    F->>S: 0x10 (SYNCNOP)
    S->>F: NAK+ACK
    
    Note over F,S: Device identification
    F->>S: 0x01 (Q_IFACE)
    S->>F: ACK + interface version
    F->>S: 0x03 (Q_PGMNAME)
    S->>F: ACK + programmer name
    
    Note over F,S: SPI operation
    F->>S: 0x13 (O_SPIOP) + parameters
    S->>F: ACK + read data
```

### Key Protocol Commands

| Command | Hex Value | Description |
|---------|-----------|-------------|
| S_CMD_NOP | 0x00 | No operation |
| S_CMD_Q_IFACE | 0x01 | Query interface version |
| S_CMD_Q_CMDMAP | 0x02 | Query supported commands bitmap |
| S_CMD_Q_PGMNAME | 0x03 | Query programmer name |
| S_CMD_Q_SERBUF | 0x04 | Query serial buffer size |
| S_CMD_O_SPIOP | 0x13 | Perform SPI operation |
| S_CMD_S_SPI_FREQ | 0x14 | Set SPI clock frequency |

### Implementation Details

The serprog implementation in flashrom handles both TCP/IP socket connections (on non-Windows platforms) and direct serial port connections, with the programming device determining which bus types (SPI, parallel, LPC, FWH) are supported.

Key implementation components:

1. **Synchronization Mechanism** - Ensures the device is in a known state
2. **Command Availability Check** - Verifies that the device supports requested commands
3. **Operation Buffer** - Allows batching multiple operations
4. **SPI Command Interface** - Provides SPI transaction capabilities

Sources: [serprog.c:42-603]()

## Bus Pirate SPI

The Bus Pirate is a popular multi-purpose hardware tool that can be used for SPI flash programming. Flashrom communicates with the Bus Pirate over a serial connection, sending specific commands to control its SPI interface.

### Communication Protocol

The Bus Pirate supports different protocol versions, with newer firmware versions providing more efficient SPI operations:

1. **SPI Command Set v1** (older firmware) - Limited to smaller transactions
2. **SPI Command Set v2** (firmware 5.5+) - Supports faster access with larger transfers

```mermaid
graph TD
    Init["Initialize Bus Pirate"] --> EnterBitbang["Enter Raw Bitbang Mode"]
    EnterBitbang --> EnterSPI["Enter SPI Mode"]
    EnterSPI --> Config["Configure SPI Parameters<br>(speed, CS polarity, etc)"]
    Config --> Operation["Perform SPI Operations"]
    Operation --> Shutdown["Exit SPI Mode and Reset"]
```

### Programmer Capabilities

The Bus Pirate SPI programmer supports:

1. Different SPI speeds (configurable)
2. Hardware write protection toggle
3. Full SPI protocol implementation with chip select control
4. Support for different Bus Pirate hardware versions

### Configuration Options

| Option | Description |
|--------|-------------|
| `dev` | Serial port device |
| `spispeed` | SPI clock speed (30k to 8M) |
| `serialspeed` | Serial port baud rate |
| `pullups` | Enable/disable built-in pullup resistors |
| `hiz` | High-impedance mode for level shifting |
| `aux` | Control the AUX pin (high/low) |

Sources: [buspirate_spi.c:31-860]()

## Underlying SPI Implementation

Both serprog and Bus Pirate implementations ultimately use the SPI master interface to communicate with flash chips. This interface defines standard functions for SPI operations.

```mermaid
graph TD
    subgraph "SPI Master Interface"
        command["command() - Send SPI command"]
        read["read() - Read data"]
        write["write_256() - Write data"]
        shutdown["shutdown() - Close the programmer"]
    end
    
    subgraph "Serial Programmer Implementations"
        serprog_spi["serprog_spi_send_command()"]
        buspirate_spi["buspirate_spi_send_command_v*()"]
    end
    
    serprog_spi --> command
    buspirate_spi --> command
```

The SPI master implementation for serial programmers:

1. **serprog** uses a direct SPI command to the device with `serprog_spi_send_command`
2. **Bus Pirate** uses either `buspirate_spi_send_command_v1` or `buspirate_spi_send_command_v2` depending on firmware version

Sources: [serprog.c:394-422](), [buspirate_spi.c:207-302]()

## Bitbanging SPI Support

For some serial programmers that don't have native SPI support, flashrom implements bitbanging SPI. This approach involves manually toggling GPIO pins to implement the SPI protocol in software.

```mermaid
classDiagram
    class "bitbang_spi_master" {
        +set_cs()
        +set_sck()
        +set_mosi()
        +get_miso()
        +request_bus()
        +release_bus()
        +half_period
    }
    
    class "spi_master_bitbang" {
        +command()
        +read()
        +write_256()
        +shutdown()
    }
    
    "spi_master_bitbang" --> "bitbang_spi_master" : uses
```

The bitbanging implementation:

1. Provides a generic approach to implement SPI on any programmer that can control individual pins
2. Handles byte-level SPI operations by toggling clock, data, and chip select lines
3. Supports all standard SPI operations (read, write, command)

Sources: [bitbang_spi.c:24-182]()

## Usage Examples

### Using Serprog

To use a Serprog-compatible device:

```
flashrom -p serprog:dev=/dev/ttyUSB0:115200
```

For a networked Serprog device:

```
flashrom -p serprog:ip=192.168.1.10:2000
```

### Using Bus Pirate

To use a Bus Pirate with default settings:

```
flashrom -p buspirate_spi:dev=/dev/ttyUSB0
```

With custom settings:

```
flashrom -p buspirate_spi:dev=/dev/ttyUSB0,spispeed=1M,pullups=on
```

## Troubleshooting

Common issues with serial port programmers include:

1. **Permission issues** - Ensure you have read/write access to the serial port device
2. **Baud rate mismatches** - Verify that flashrom and the programmer device are using the same baud rate
3. **Protocol incompatibilities** - For Serprog, ensure the device supports the protocol version expected by flashrom
4. **Bus Pirate firmware limitations** - Older firmware versions have slower performance and limitations
5. **Connection problems** - Check physical connections and cable integrity

For specific error messages and solutions, refer to the messages output by flashrom during operation, which typically provide guidance on resolving issues.

Sources: [serprog.c:149-209](), [buspirate_spi.c:118-173]()

---

# Page: Dummy Flasher

# Dummy Flasher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitbang_spi.c](bitbang_spi.c)
- [buspirate_spi.c](buspirate_spi.c)
- [dummyflasher.c](dummyflasher.c)
- [ft2232_spi.c](ft2232_spi.c)
- [serial.c](serial.c)
- [serprog.c](serprog.c)

</details>



## Purpose and Overview

The Dummy Flasher is a testing and development programmer interface for flashrom that simulates flash memory devices without requiring actual hardware. It provides virtual implementations of SPI, parallel, and opaque interfaces to emulate various flash chip behaviors. This allows developers to test flashrom functionality in a controlled environment, facilitating development, debugging, and automated testing.

Sources: [dummyflasher.c:1-14]()

## Architecture

The Dummy Flasher is implemented as a standard programmer entry in the flashrom project that registers three different master interfaces:

```mermaid
classDiagram
    class programmer_entry {
        +name: string
        +type: enum
        +devs: struct
        +init(): int
    }
    
    class emu_data {
        +emu_chip: enum
        +emu_persistent_image: char*
        +emu_chip_size: unsigned int
        +emu_status: uint8_t[3]
        +flashchip_contents: uint8_t*
        +wp_start: uint32_t
        +wp_end: uint32_t
    }
    
    class dummy_spi_master {
        +command(): dummy_spi_send_command
        +read(): default_spi_read
        +write_256(): dummy_spi_write_256
        +shutdown(): dummy_shutdown
    }
    
    class dummy_par_master {
        +chip_readb(): dummy_chip_readb
        +chip_readw(): dummy_chip_readw
        +chip_readl(): dummy_chip_readl
        +chip_readn(): dummy_chip_readn
        +chip_writeb(): dummy_chip_writeb
        +chip_writew(): dummy_chip_writew
        +chip_writel(): dummy_chip_writel
        +chip_writen(): dummy_chip_writen
        +shutdown(): dummy_shutdown
    }
    
    class dummy_opaque_master {
        +probe(): probe_variable_size
        +read(): dummy_opaque_read
        +write(): dummy_opaque_write
        +erase(): dummy_opaque_erase
        +shutdown(): dummy_shutdown
    }
    
    programmer_entry <|-- dummyflasher_programmer: implements
    dummyflasher_programmer --> dummy_spi_master: registers
    dummyflasher_programmer --> dummy_par_master: registers
    dummyflasher_programmer --> dummy_opaque_master: registers
    
    dummy_spi_master --> emu_data: uses
    dummy_par_master --> emu_data: uses
    dummy_opaque_master --> emu_data: uses
```

All three interfaces share a common state structure `emu_data` that contains the emulated chip's configuration, content, and status registers.

Sources: [dummyflasher.c:31-81](), [dummyflasher.c:961-1000]()

### Emulated Chip Types

The Dummy Flasher can emulate several predefined chip types or a variable-sized generic chip:

```mermaid
graph TD
    DummyFlasher["dummyflasher_programmer"] --> ChipTypes["enum emu_chip"]
    ChipTypes --> NONE["EMULATE_NONE"]
    ChipTypes --> ST["EMULATE_ST_M25P10_RES"]
    ChipTypes --> SST_VF040["EMULATE_SST_SST25VF040_REMS"]
    ChipTypes --> SST_VF032B["EMULATE_SST_SST25VF032B"]
    ChipTypes --> MX["EMULATE_MACRONIX_MX25L6436"]
    ChipTypes --> W25Q128["EMULATE_WINBOND_W25Q128FV"]
    ChipTypes --> S25FL128["EMULATE_SPANSION_S25FL128L"]
    ChipTypes --> VARIABLE["EMULATE_VARIABLE_SIZE"]
```

Each chip type implements specific behavior for chip identification, status registers, supported commands, and memory organization.

Sources: [dummyflasher.c:31-40]()

### Emulation State (`emu_data`)

The Dummy Flasher maintains its emulation state in the `emu_data` structure, which includes:

- `emu_chip`: The type of chip being emulated
- `emu_persistent_image`: Path to a file for persistent storage
- `emu_chip_size`: Size of the emulated flash memory
- `emu_status`: Status registers of the emulated chip
- `emu_wrsr_ext2/ext3`: Whether extended status registers are supported
- `emu_modified`: Whether the flash content has been modified
- `flashchip_contents`: The actual flash memory content array
- `wp_start/wp_end`: Write protection range boundaries
- `delay_ns`: Optional simulated command delay
- Various erase size parameters for different erase commands

Sources: [dummyflasher.c:42-81]()

## Configuration Parameters

The Dummy Flasher accepts various parameters to control its behavior:

| Parameter | Description |
|-----------|-------------|
| `bus` | Specifies which bus types to enable (`parallel`, `lpc`, `fwh`, `spi`, `prog`) |
| `spi_write_256_chunksize` | Sets the chunk size for SPI write operations |
| `spi_blacklist` | SPI commands to reject (hex string) |
| `spi_ignorelist` | SPI commands to silently ignore (hex string) |
| `freq` | Simulated SPI clock frequency (with optional Hz/KHz/MHz suffix) |
| `size` | Size of the emulated flash chip (for variable size chip) |
| `hwwp` | Enable hardware write protection (`yes`/`no`) |
| `emulate` | Chip type to emulate (e.g., `M25P10.RES`, `SST25VF040_REMS`, etc.) |

Sources: [dummyflasher.c:1002-1214]()

## Initialization Process

```mermaid
sequenceDiagram
    participant User as User
    participant Flashrom as Flashrom Core
    participant Init as init_data function
    participant EmuData as emu_data
    
    User->>Flashrom: flashrom -p dummy...
    Flashrom->>Init: Parse parameters
    Init->>Init: Parse bus parameter
    Init->>Init: Configure SPI settings
    alt SPI blacklist/ignorelist specified
        Init->>Init: Parse and set command lists
    end
    alt Frequency specified
        Init->>Init: Calculate simulated delay
    end
    alt Emulation type specified
        Init->>EmuData: Configure chip parameters
        Init->>EmuData: Allocate flash memory
        alt Persistent image specified
            Init->>EmuData: Load contents from file
        end
    end
    Init->>Flashrom: Register SPI/PAR/OPAQUE masters
    Flashrom-->>User: Programmer initialized
```

The initialization process begins by parsing user-provided parameters to set up the emulation environment, allocating memory for the flash contents, and registering the appropriate interfaces with the flashrom core.

Sources: [dummyflasher.c:1002-1429]()

## SPI Command Processing

The SPI interface processes commands through the `emulate_spi_chip_response` function, which handles various SPI flash operations:

```mermaid
flowchart TD
    CMD["dummy_spi_send_command()"] --> BLACKLIST{"Command in spi_blacklist?"}
    BLACKLIST -->|"Yes"| REJECT["Return SPI_INVALID_OPCODE"]
    BLACKLIST -->|"No"| IGNORELIST{"Command in spi_ignorelist?"}
    IGNORELIST -->|"Yes"| IGNORE["Return success"]
    IGNORELIST -->|"No"| PROCESS["emulate_spi_chip_response()"]
    
    PROCESS --> CMDTYPE{"Command type?"}
    
    CMDTYPE -->|"JEDEC_RES/REMS"| ID["Emulate chip ID response"]
    CMDTYPE -->|"JEDEC_RDID"| IDRD["Return chip ID"]
    CMDTYPE -->|"JEDEC_RDSR"| RDSR["Return status register"]
    CMDTYPE -->|"JEDEC_WRSR"| WRSR["Update status registers"]
    CMDTYPE -->|"JEDEC_READ"| READ["Read from flash memory"]
    CMDTYPE -->|"JEDEC_BYTE_PROGRAM"| WRITE["Write to flash memory"]
    CMDTYPE -->|"JEDEC_SE/BE/CE"| ERASE["Erase flash memory"]
    
    WRITE --> WP{"is_write_protected()?"}
    WP -->|"Protected"| WPERR["Return error"]
    WP -->|"Not Protected"| WPDONE["Update flash content"]
    
    ERASE --> EWP{"is_write_protected()?"}
    EWP -->|"Protected"| EPERR["Return error"]
    EWP -->|"Not Protected"| EPDONE["Erase flash sector/block/chip"]
    
    WRSR --> UPDATE_WP["update_write_protection()"]
```

The function supports all standard SPI flash commands including read, write, erase, and status register operations. It emulates chip-specific behavior based on the configured chip type.

Sources: [dummyflasher.c:386-859]()

## Write Protection

The Dummy Flasher implements a comprehensive write protection system:

```mermaid
flowchart TD
    WP["write protection system"] --> STATUS["status registers"]
    STATUS --> BP["BP0-BP2 bits"]
    STATUS --> TB["TB bit (top/bottom)"]
    STATUS --> SEC["SEC bit (sector/block)"]
    STATUS --> CMP["CMP bit (complement)"]
    
    WP --> HWPIN["hardware WP pin"]
    WP --> SRP["SRP0/SRP1 bits"]
    
    WRITE["write/erase operation"] --> CHECK["is_write_protected()"]
    CHECK --> RANGE["check address range"]
    RANGE --> PROTECTED{"within protected range?"}
    PROTECTED -->|"Yes"| REJECT["Reject operation"]
    PROTECTED -->|"No"| ALLOW["Allow operation"]
    
    WRSR["WRSR command"] --> UPDATE["update_write_protection()"]
    UPDATE --> DECODE["decode_range_spi25()"]
    DECODE --> SETRANGE["Set wp_start/wp_end"]
```

Write protection is enforced through:
1. Status register bits that control protected regions
2. Hardware WP pin simulation
3. Address range checking for write and erase operations

Sources: [dummyflasher.c:256-357]()

## Persistent Storage

When a persistent image file is specified, the Dummy Flasher can:
1. Load the initial flash contents from the file during initialization
2. Save the modified contents back to the file during shutdown if any changes were made

This enables test scenarios that span multiple flashrom invocations, allowing the emulated flash state to persist.

Sources: [dummyflasher.c:907-927]()

## Flash Operation Implementation

### SPI Operations

SPI operations are implemented through the `dummy_spi_send_command` function, which:
1. Processes the command using `emulate_spi_chip_response`
2. Simulates the communication delay if configured
3. Returns the appropriate response

Sources: [dummyflasher.c:861-905]()

### Parallel Operations

Parallel access is implemented through several functions:
- `dummy_chip_readb/w/l/n`: Read byte/word/long/block from flash
- `dummy_chip_writeb/w/l/n`: Write byte/word/long/block to flash

These functions provide a simulated parallel interface, though they currently return fixed values for reads (0xFF/0xFFFF/0xFFFFFFFF) and don't actually modify the flash content on writes.

Sources: [dummyflasher.c:205-254]()

### Opaque Operations

The opaque interface provides simplified access for variable-sized chips:
- `probe_variable_size`: Configures the chip parameters for a variable-sized chip
- `dummy_opaque_read`: Reads data from the emulated flash
- `dummy_opaque_write`: Writes data to the emulated flash
- `dummy_opaque_erase`: Erases a block of the emulated flash

Sources: [dummyflasher.c:139-203]()

## Special Features

### SFDP Table Emulation

The Dummy Flasher can emulate the SFDP (Serial Flash Discoverable Parameters) table for compatible chips, allowing flashrom to use auto-detection mechanisms:

```mermaid
flowchart LR
    CMD["JEDEC_SFDP command"] --> CHECK{"Chip supports SFDP?"}
    CHECK -->|"No"| IGNORE["Ignore command"]
    CHECK -->|"Yes"| ADDR["Calculate table offset"]
    ADDR --> READ["Return SFDP data from table"]
```

A complete SFDP table based on the MX25L6436E is included.

Sources: [dummyflasher.c:83-107](), [dummyflasher.c:817-851]()

### Delay Simulation

The Dummy Flasher can simulate timing delays based on the configured frequency, adding realism to testing scenarios:

```mermaid
flowchart TD
    FREQ["freq parameter"] --> CALC["Calculate delay_ns"]
    CALC --> CMD["Command execution"]
    CMD --> DELAY["Simulate delay based on command size"]
```

Sources: [dummyflasher.c:1127-1177]()

## Use Cases

The Dummy Flasher is particularly useful for:

1. **Automated Testing**: Running tests without physical hardware
2. **Regression Testing**: Ensuring changes don't break existing functionality
3. **Development**: Developing new features in a controlled environment
4. **Debugging**: Isolating and debugging issues
5. **Documentation**: Creating reproducible examples for documentation

## Example Usage

```
# Emulate a Winbond W25Q128FV chip with persistent storage
flashrom -p dummy:emulate=WINBOND_W25Q128FV,image=flash.bin

# Emulate a chip with custom size and bus configuration
flashrom -p dummy:emulate=VARIABLE_SIZE,size=4096,bus=spi

# Emulate with simulated delays and command blacklisting
flashrom -p dummy:emulate=SST25VF032B,freq=1MHz,spi_blacklist=c7
```

Sources: [dummyflasher.c:1214-1429]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [developerbox_spi.c](developerbox_spi.c)
- [include/flash.h](include/flash.h)
- [include/usbdev.h](include/usbdev.h)
- [layout.c](layout.c)
- [mcp6x_spi.c](mcp6x_spi.c)
- [pony_spi.c](pony_spi.c)
- [rayer_spi.c](rayer_spi.c)
- [stlinkv3_spi.c](stlinkv3_spi.c)
- [udelay.c](udelay.c)
- [usbdev.c](usbdev.c)

</details>



The flashrom Command-Line Interface (CLI) provides users with a comprehensive set of tools to interact with flash chips for reading, writing, verifying, erasing, and configuring write protection settings. This document explains the command-line options and their usage, illustrating how to perform various operations effectively.

For information about programmatic access to flashrom functionality, see the [Library API](#10) page.

## Command-Line Architecture

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"]
        Args["Command Line Arguments"]
    end

    subgraph "Parsing and Validation"
        Parser["Option Parser\nparse_options()"]
        Validator["Argument Validator\ncli_classic_validate_singleop()"]
        Options["Options Structure\nstruct cli_options"]
    end

    subgraph "Core Operations"
        ReadOp["Read\ndo_read()"]
        WriteOp["Write\ndo_write()"]
        VerifyOp["Verify\ndo_verify()"]
        ExtractOp["Extract\ndo_extract()"]
        EraseOp["Erase\nerase_flash()"]
        WPOp["Write Protection\nwp_cli()"]
    end

    subgraph "Flash Access"
        Flash["Flash Chip Access"]
        Layout["Layout System"]
    end

    User --> Args
    Args --> Parser
    Parser --> Validator
    Parser --> Options
    Options --> ReadOp
    Options --> WriteOp
    Options --> VerifyOp
    Options --> ExtractOp
    Options --> EraseOp
    Options --> WPOp

    ReadOp --> Flash
    WriteOp --> Flash
    VerifyOp --> Flash
    ExtractOp --> Flash
    EraseOp --> Flash
    WPOp --> Flash

    ReadOp --> Layout
    WriteOp --> Layout
    VerifyOp --> Layout
    ExtractOp --> Layout
```

Sources: [cli_classic.c:1047-1104](), [cli_classic.c:784-1032]()

## Command-Line Options

Flashrom's CLI provides numerous options that control its behavior:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-h` | `--help` | Display help message |
| `-R` | `--version` | Display flashrom version |
| `-r` | `--read [<file>]` | Read flash and save to a file |
| `-w` | `--write [<file>|-]` | Write a file to flash |
| `-v` | `--verify [<file>|-]` | Verify flash against a file |
| `-E` | `--erase` | Erase flash memory |
| `-V` | `--verbose` | Increase verbosity (can be stacked: -VVV) |
| `-c` | `--chip <chipname>` | Probe only for a specific flash chip |
| `-f` | `--force` | Force operations despite warnings |
| `-n` | `--noverify` | Don't auto-verify after write |
| `-N` | `--noverify-all` | Verify only included regions |
| `-x` | `--extract` | Extract regions to files |
| `-l` | `--layout <layoutfile>` | Read ROM layout from a file |
| `-i` | `--include <region>[:<file>]` | Only read/write image region from layout |
| `-p` | `--programmer <name>[:<params>]` | Specify the programmer device |
| `-o` | `--output <logfile>` | Log output to a file |
| | `--ifd` | Read layout from Intel Firmware Descriptor |
| | `--fmap` | Read ROM layout from fmap embedded in ROM |
| | `--fmap-file <file>` | Read ROM layout from fmap in specified file |
| | `--wp-status` | Show write protection status |
| | `--wp-list` | List supported write protection ranges |
| | `--wp-enable` | Enable write protection |
| | `--wp-disable` | Disable write protection |
| | `--wp-range=<start>,<len>` | Set write protection range |
| | `--wp-region <region>` | Set write protection region |
| | `--flash-name` | Display detected flash name |
| | `--flash-size` | Display detected flash size |
| | `--progress` | Show progress percentage |

Sources: [cli_classic.c:107-180](), [cli_classic.c:1059-1104]()

## Command-Line Parsing Flow

The command-line interface follows a specific flow for parsing and validating arguments:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant Parser as "parse_options()"
    participant Validator as "cli_classic_validate_singleop()"
    participant Operations as "Flash Operations"

    User->>Main: Execute with arguments
    Main->>Parser: Pass arguments
    loop For each argument
        Parser->>Validator: Check if operation already specified
        Validator-->>Parser: Valid/invalid operation combination
        Parser->>Parser: Store option in options structure
    end
    Parser-->>Main: Return parsed options
    Main->>Operations: Execute requested operation
    Operations-->>Main: Return operation result
    Main-->>User: Exit with status code
```

Sources: [cli_classic.c:784-1032](), [cli_classic.c:191-196]()

## Core Operations

### Read Operation

Reads flash memory content and saves it to a file.

Example usage:
```
flashrom -r backup.bin
flashrom -l layout.file -i bios -r bios.bin
```

The implementation:
1. Allocates buffer for flash content
2. Reads flash using `flashrom_image_read()`
3. Writes buffer to specified file(s)

Sources: [cli_classic.c:637-662]()

### Write Operation

Writes data from a file to the flash memory.

Example usage:
```
flashrom -w new_image.bin
flashrom -l layout.file -i bios -w new_bios.bin
```

The implementation:
1. Allocates buffers for content
2. Reads data from file(s)
3. Writes to flash using `flashrom_image_write()`

Sources: [cli_classic.c:670-706]()

### Verify Operation

Compares flash content with a file to ensure they match.

Example usage:
```
flashrom -v image.bin
flashrom -l layout.file -i bios -v bios.bin
```

The implementation:
1. Allocates buffer for expected content
2. Reads data from file(s)
3. Verifies using `flashrom_image_verify()`

Sources: [cli_classic.c:708-736]()

### Extract Operation

Extracts regions from flash to individual files.

Example usage:
```
flashrom -l layout.file -x
```

The implementation:
1. Prepares layout for extraction
2. Reads flash content
3. Writes regions to files

Sources: [cli_classic.c:664-668](), [layout.c:374-385]()

## Layout System

The layout system allows operating on specific regions of flash memory.

```mermaid
graph TD
    subgraph "Layout Sources"
        LayoutFile["Layout File (.layout)"]
        IFD["Intel Firmware Descriptor"]
        FMAP["Flash Map (FMAP)"]
    end

    subgraph "Layout Processing"
        Parser["Layout Parser\nlayout_from_file()"]
        IncludeArgs["Include Arguments\n-i region:file"]
        RegInclude["Register Include\nregister_include_arg()"]
        ProcessArgs["Process Arguments\nprocess_include_args()"]
    end

    subgraph "Layout Structure"
        Layout["Layout Structure\nstruct flashrom_layout"]
        Entries["ROM Entries\nstruct romentry"]
        Regions["Flash Regions\nstruct flash_region"]
    end

    subgraph "Operations"
        ReadRegion["Read Region"]
        WriteRegion["Write Region"]
        VerifyRegion["Verify Region"]
        ExtractRegion["Extract Region"]
    end

    LayoutFile --> Parser
    IFD --> Layout
    FMAP --> Layout
    Parser --> Layout
    IncludeArgs --> RegInclude
    RegInclude --> ProcessArgs
    ProcessArgs --> Layout
    
    Layout --> Entries
    Entries --> Regions
    
    Layout --> ReadRegion
    Layout --> WriteRegion
    Layout --> VerifyRegion
    Layout --> ExtractRegion
```

Sources: [layout.c:28-31](), [layout.c:71-114]()

### Layout File Format

A layout file defines regions in the flash with their start and end addresses:

```
<start_address>:<end_address> <region_name>
```

Example layout file:
```
0x00000000:0x00007fff bootloader
0x00008000:0x0000ffff nvram
0x00010000:0x001fffff kernel
```

Sources: [layout.c:71-114]()

### Include Arguments

Include arguments (`-i` or `--include`) specify which regions to operate on:

```
-i <region_name>[:<file_name>]
```

Examples:
```
flashrom -l layout.file -i bootloader -r bootloader.bin
flashrom -l layout.file -i bootloader:new_bootloader.bin -w dummy.bin
```

Sources: [cli_classic.c:556-590](), [layout.c:162-195]()

## Write Protection Interface

The write protection interface manages write protection features of flash chips.

```mermaid
graph TD
    subgraph "WP Commands"
        Status["--wp-status\nShow current WP status"]
        List["--wp-list\nList available WP ranges"]
        Enable["--wp-enable\nEnable write protection"]
        Disable["--wp-disable\nDisable write protection"]
        Range["--wp-range=<start>,<len>\nSet protection range"]
        Region["--wp-region <region>\nProtect a layout region"]
    end

    subgraph "WP Processing"
        WP_CLI["wp_cli()\nProcesses WP commands"]
        Parse["parse_wp_range()\nParses range parameters"]
        Print["print_wp_range()\nHuman-readable display"]
        GetRanges["flashrom_wp_get_available_ranges()"]
        ReadCfg["flashrom_wp_read_cfg()"]
        WriteCfg["flashrom_wp_write_cfg()"]
    end

    subgraph "Hardware Protection"
        Mode["Protection Mode\n- Disabled\n- Hardware\n- Power Cycle\n- Permanent"]
        Ranges["Protection Ranges\nStart address and length"]
    end

    Status --> WP_CLI
    List --> WP_CLI
    Enable --> WP_CLI
    Disable --> WP_CLI
    Range --> Parse
    Parse --> WP_CLI
    Region --> WP_CLI
    
    WP_CLI --> GetRanges
    WP_CLI --> ReadCfg
    WP_CLI --> WriteCfg
    WP_CLI --> Print
    
    GetRanges --> Ranges
    ReadCfg --> Mode
    ReadCfg --> Ranges
    WriteCfg --> Mode
    WriteCfg --> Ranges
```

Sources: [cli_classic.c:301-450](), [cli_classic.c:220-299]()

### Write Protection Commands

- `--wp-status`: Shows current write protection status
- `--wp-list`: Lists supported protection ranges
- `--wp-enable`: Enables hardware write protection
- `--wp-disable`: Disables write protection
- `--wp-range=<start>,<len>`: Sets protection range
- `--wp-region <region>`: Protects a specific region

Example:
```
flashrom --wp-status
flashrom --wp-enable
flashrom --wp-range=0x0,0x1000
```

Sources: [cli_classic.c:301-450]()

## Programmer Selection

Specify programmer devices using the `-p` option:

```
flashrom -p <programmer_name>[:<parameters>]
```

Examples:
```
flashrom -p internal
flashrom -p ch341a_spi
flashrom -p serprog:dev=/dev/ttyUSB0:115200
```

List supported programmers:
```
flashrom -L
```

Sources: [cli_classic.c:924-966](), [cli_classic.c:172-175]()

## USB Device Communication

For programmers that use USB, flashrom supports device selection:

```mermaid
graph TD
    subgraph "USB Device Selection"
        Option["Programmer Option\n-p programmer"]
        Serial["Serial Number Selection\nserial=xyz"]
        VidPid["VID/PID Detection"]
    end

    subgraph "USB Communication"
        Context["libusb Context"]
        DevList["USB Device List"]
        DevHandle["Device Handle"]
        BulkTransfer["Bulk Transfer\nCommand/Response"]
    end

    Option --> Serial
    Option --> VidPid
    Serial --> Context
    VidPid --> Context
    Context --> DevList
    DevList --> DevHandle
    DevHandle --> BulkTransfer
```

Many programmers support serial number selection:
```
flashrom -p stlinkv3_spi:serial=0123456789
```

Sources: [usbdev.c:93-117](), [stlinkv3_spi.c:492-520]()

## Examples of Common Operations

### Basic Read and Write

Reading the entire flash:
```
flashrom -r backup.bin
```

Writing a new image:
```
flashrom -w new_image.bin
```

Verify flash contents:
```
flashrom -v image.bin
```

### Working with Regions

Reading a specific region:
```
flashrom -l layout.file -i bootloader -r bootloader.bin
```

Writing to a specific region:
```
flashrom -l layout.file -i bootloader:new_bootloader.bin -w dummy.bin
```

Extracting all regions:
```
flashrom -l layout.file -x
```

### Advanced Operations

Force operations despite warnings:
```
flashrom -f -w new_image.bin
```

Erase the entire flash:
```
flashrom -E
```

Get flash information:
```
flashrom --flash-name
flashrom --flash-size
```

## Supported Programmer Types

Flashrom supports various types of programmer hardware:

| Type | Description | Examples |
|------|-------------|----------|
| Internal | Uses motherboard chipset | `internal`, `it87spi` |
| USB | External USB programmers | `ch341a_spi`, `stlinkv3_spi` |
| Serial | Serial port programmers | `serprog`, `buspirate_spi` |
| Parallel | Parallel port programmers | `rayer_spi`, `pony_spi` |
| Bitbang | Custom GPIO-controlled | `linux_spi`, `dediprog` |

Sources: [rayer_spi.c:230-237](), [pony_spi.c:202-226](), [stlinkv3_spi.c:117-121]()

## Error Handling

The CLI includes robust error handling:

1. Validation of command-line arguments
2. Checking file operations for errors
3. Detailed error messages with varying verbosity levels
4. Graceful handling of hardware limitations

Source: [cli_classic.c:183-196]()

## Conclusion

The flashrom command-line interface provides a powerful and flexible way to interact with flash chips. With support for various programmers, layout-based region operations, and comprehensive write protection management, it offers a complete solution for flash memory operations in different scenarios.

Sources: [cli_classic.c:1-1104](), [layout.c:1-499]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/programmer.h](include/programmer.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [programmer_table.c](programmer_table.c)
- [spidriver.c](spidriver.c)
- [subprojects/.gitignore](subprojects/.gitignore)
- [test_build.sh](test_build.sh)

</details>



The flashrom project uses Meson as its build system. This page documents how to build flashrom, the structure of the build system, and the available configuration options. The build system handles compiling the project, managing dependencies, selecting programmer support, and generating installable artifacts.

## Overview of the Build System

Flashrom employs the Meson build system with Ninja as the backend. The build configuration is primarily defined in the root `meson.build` file, with additional options specified in `meson_options.txt`. The build system offers extensive flexibility in terms of which programmers (hardware interfaces) to enable, library configuration, and platform-specific optimizations.

```mermaid
flowchart TD
    subgraph "Build Configuration Files"
        meson["meson.build"]
        options["meson_options.txt"]
        platform["platform/meson.build"]
    end

    subgraph "Build Process"
        configure["Configure\nDefine Options\nCheck Environment"]
        dependencies["Resolve Dependencies\nlibpci, libusb, etc."]
        programmers["Select Programmers\nand Features"]
        compile["Compile Sources\nLibrary and CLI"]
        install["Install\nBinaries, Libraries,\nHeaders, Documentation"]
    end

    meson --> configure
    options --> configure
    platform --> configure
    configure --> dependencies
    dependencies --> programmers
    programmers --> compile
    compile --> install
```

Sources: [meson.build:1-816](), [meson_options.txt:1-31](), [programmer_table.c:1-189]()

## Basic Usage

### Building flashrom

To build flashrom with default settings, use the following commands:

```bash
meson setup builddir
ninja -C builddir
```

This will create a build directory and compile flashrom with the auto-detected programmers and dependencies.

### Installing flashrom

To install flashrom after building:

```bash
ninja -C builddir install
```

By default, this installs:
- The `flashrom` binary to the system's `sbin` directory
- The `libflashrom` library
- Headers for development
- Man pages and documentation if enabled

## Build Configuration Options

Flashrom's build system provides many configuration options that can be specified during the setup phase.

```mermaid
flowchart TD
    subgraph "Core Options"
        cliOption["classic_cli\nEnable classic CLI interface"]
        libOption["default_library\nBuild static/shared/both"]
        defaultProg["default_programmer_name\nSet default programmer"]
        defaultArgs["default_programmer_args\nSet default programmer args"]
    end

    subgraph "Documentation Options"
        manPages["man-pages\nGenerate man pages"]
        htmlDocs["documentation\nGenerate HTML docs"]
        bashComp["bash_completion\nInstall bash completion"]
    end

    subgraph "Testing Options"
        tests["tests\nBuild and run unit tests"]
        llvmCov["llvm_cov\nGenerate code coverage"]
    end

    setup["meson setup builddir -Doption=value"]
    setup --> cliOption
    setup --> libOption
    setup --> defaultProg
    setup --> defaultArgs
    setup --> manPages
    setup --> htmlDocs
    setup --> bashComp
    setup --> tests
    setup --> llvmCov
```

Sources: [meson_options.txt:1-31](), [meson.build:15-22](), [meson.build:703-729](), [meson.build:735-768](), [meson.build:772-800]()

### Key Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `classic_cli` | feature | enabled | Build the classic flashrom CLI binary |
| `default_programmer_name` | string | "" | Set the default programmer to use |
| `default_programmer_args` | string | "" | Set default arguments for the default programmer |
| `programmer` | array | ["auto"] | Specify which programmers to build (see below) |
| `tests` | feature | auto | Build and run unit tests |
| `man-pages` | feature | auto | Build man pages |
| `documentation` | feature | auto | Build HTML documentation |
| `bash_completion` | feature | auto | Install bash completion script |
| `delay_minimum_sleep_us` | integer | 100 | Minimum microseconds to sleep when a delay is required |
| `llvm_cov` | feature | disabled | Enable LLVM code coverage support |

Sources: [meson_options.txt:1-31](), [meson.build:15-22](), [meson.build:64-107](), [meson.build:113-116]()

## Programmer Configuration

Flashrom supports numerous programmers (hardware interfaces to communicate with flash chips). The build system allows selecting which programmers to build support for.

### Programmer Selection

To build with specific programmers:

```bash
meson setup builddir -Dprogrammer=dediprog,ch341a_spi,internal
```

Special values include:
- `all`: Build all available programmers
- `auto`: Build programmers if dependencies are available (default)
- `group_internal`: Build all internal programmers
- `group_external`: Build all external programmers
- `group_ftdi`, `group_usb`, `group_pci`, etc.: Build specific groups

```mermaid
flowchart LR
    subgraph "Programmer Groups"
        direction TB
        internal["group_internal\nMotherboard-based"]
        external["group_external\nExternal devices"]
        usb["group_usb\nUSB-based"]
        pci["group_pci\nPCI-based"]
        ftdi["group_ftdi\nFTDI-based"]
        serial["group_serial\nSerial port"]
        i2c["group_i2c\nI2C-based"]
        jlink["group_jlink\nJ-Link based"]
    end

    subgraph "Example Internal Programmers"
        ich["Internal Intel ICH"]
        sb600["Internal AMD SB600"]
        it87["Internal ITE IT87xx"]
        rayer["Rayer SPI"]
    end

    subgraph "Example External Programmers"
        ch341["CH341A SPI"]
        ft2232["FT2232 SPI"]
        dediprog["Dediprog"]
        buspirate["Bus Pirate SPI"]
    end

    internal --> ich
    internal --> sb600
    internal --> it87
    internal --> rayer
    external --> ch341
    external --> ft2232
    external --> dediprog
    external --> buspirate
    usb --> ch341
    usb --> dediprog
    ftdi --> ft2232
    serial --> buspirate
```

Sources: [meson.build:153-159](), [meson.build:233-564](), [programmer_table.c:17-186]()

### Programmer Dependencies

Each programmer may require specific dependencies. The build system checks for these and only enables programmers if their dependencies are available.

| Programmer Group | Key Dependencies |
|-----------------|------------------|
| `group_pci` | libpci (>=2.2.0) |
| `group_usb` | libusb-1.0 |
| `group_ftdi` | libftdi1 |
| `group_jlink` | libjaylink (>=0.3.0) |
| `group_i2c` | Linux headers (i2c, spidev) |
| `group_serial` | Serial port support for host OS |

Sources: [meson.build:153-167](), [meson.build:217-221](), [meson.build:567-631]()

## Building the Library

Flashrom can be built as a library (libflashrom) that can be used by other applications.

```mermaid
flowchart TD
    subgraph "Library Configuration"
        libType["default_library\nstatic/shared/both"]
        soVersion["lt_current, lt_revision, lt_age\nLibrary versioning"]
        interface["libflashrom.h\nAPI interface"]
        mapfile["libflashrom.map\nSymbol versioning"]
    end

    libConfig["meson setup builddir --default-library=both"]
    libConfig --> libType
    libType --> buildLib["Build libflashrom"]
    soVersion --> buildLib
    interface --> buildLib
    mapfile --> buildLib
    buildLib --> buildCLI["Build flashrom CLI\n(if enabled)"]
    buildLib --> installLib["Install library,\nheaders, and pkg-config"]
```

Sources: [meson.build:15-22](), [meson.build:24-28](), [meson.build:662-701]()

The library is built with proper versioning:
- `lt_current`: API version
- `lt_revision`: Implementation revision
- `lt_age`: API backward compatibility

Key library build options:
- `--default-library=static`: Build only static library
- `--default-library=shared`: Build only shared library
- `--default-library=both`: Build both (default)

Note: Building the classic CLI with only a shared library is not supported because it needs internal symbols.

Sources: [meson.build:15-22](), [meson.build:24-28](), [meson.build:675-690]()

## Platform-Specific Considerations

The build system adapts to different platforms with platform-specific code and configuration.

```mermaid
flowchart TD
    subgraph "Platform Detection"
        osDetect["Detect Host OS"]
        cpuDetect["Detect CPU Architecture"]
    end

    osDetect --> platformCfg{"Configure Platform-Specific Code"}
    cpuDetect --> platformCfg

    platformCfg --> linuxCfg["Linux Configuration\nI2C, MTD, SPI devices"]
    platformCfg --> windowsCfg["Windows Configuration\nNI845x support"]
    platformCfg --> bsdCfg["BSD Configuration\nStatic libpci on OpenBSD"]
    platformCfg --> dosCfg["DOS Configuration\nCustom delay implementation"]

    subgraph "Hardware Access"
        hwAccess["Configure Hardware Access"]
    end

    linuxCfg --> hwAccess
    windowsCfg --> hwAccess
    bsdCfg --> hwAccess
    dosCfg --> hwAccess

    hwAccess --> x86IO["X86 I/O\n(Port I/O, MSR)"]
    hwAccess --> physMap["Physical Memory Mapping"]
```

Sources: [meson.build:108-146](), [meson.build:148-151](), [meson.build:209-214](), [meson.build:162-167](), [meson.build:183-205]()

### OS-Specific Features

| Operating System | Special Handling |
|-----------------|------------------|
| Linux | MTD, SPI device, I2C support, custom baud rate handling |
| Windows | NI845x support, custom baud rate handling |
| BSD variants | Static linking with libpci on OpenBSD |
| DOS | Custom delay implementation |

Sources: [meson.build:108-138](), [meson.build:139-146](), [meson.build:162-167](), [meson.build:183-205]()

## Testing Framework

Flashrom includes a testing framework using cmocka for unit tests.

```mermaid
flowchart TB
    subgraph "Test Configuration"
        testOption["tests option\nEnable/disable tests"]
        cmocka["cmocka\nUnit testing framework"]
    end

    testOption --> cmockaDep["Check for cmocka dependency"]
    cmockaDep --> buildTests["Build unit tests"]
    buildTests --> runTests["Run tests"]

    subgraph "Test Types"
        unitTests["Unit tests\nFor individual components"]
        programmerTests["Programmer-specific tests"]
    end

    buildTests --> unitTests
    buildTests --> programmerTests
```

Sources: [meson.build:772-800](), [meson_options.txt:6]()

To build and run tests:

```bash
meson setup builddir -Dtests=enabled
ninja -C builddir test
```

## Building with Custom Configurations

The build system supports a comprehensive test build script that can build flashrom with various programmer configurations:

```bash
./test_build.sh
```

This script builds flashrom with each programmer individually enabled to ensure all combinations work correctly.

Sources: [test_build.sh:1-54]()

## Debugging and Development

For development builds with debugging information:

```bash
meson setup builddir --buildtype=debug
```

For optimized release builds:

```bash
meson setup builddir --buildtype=release
```

To generate code coverage with LLVM:

```bash
meson setup builddir -Dllvm_cov=enabled
ninja -C builddir llvm-cov-cli
```

Sources: [meson.build:657-660](), [meson.build:727-729]()

## Conclusion

Flashrom's Meson-based build system provides a flexible and efficient way to build the project with customized programmer support, platform-specific optimizations, and various build options. By understanding the available options and configuration patterns, users can tailor the build to their specific needs.

The system effectively manages the complexity of supporting numerous programmers, each with different dependencies and platform requirements, while providing a consistent build interface across different operating systems.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/chip.c](tests/chip.c)
- [tests/io_mock.h](tests/io_mock.h)
- [tests/meson.build](tests/meson.build)
- [tests/tests.c](tests/tests.c)
- [tests/tests.h](tests/tests.h)
- [tests/wraps.h](tests/wraps.h)

</details>



## Purpose and Scope

This document describes the testing framework used by the flashrom project. It covers the overall architecture, how tests are organized, the mocking system used to isolate tests from actual hardware, and the different types of tests implemented. The testing framework is designed to verify correctness of flashrom's operations without requiring actual hardware for most tests.

## Test Architecture Overview

The flashrom testing framework uses CMocka as its unit testing library and implements an extensive mocking system to allow testing hardware operations without actual hardware. The framework is organized into test groups that target specific components of the codebase.

```mermaid
flowchart TD
    subgraph "Test Framework Architecture"
        A["CMocka Unit Test Framework"] --> B["Main Test Runner\n(tests.c)"]
        B --> C["Test Groups"]
        B --> D["Hardware Mocking System"]
        D --> E["System Call Wrappers"]
        D --> F["I/O Mocking"]
        C --> G["Helpers Tests"]
        C --> H["Flashrom Core Tests"]
        C --> I["libflashrom API Tests"]
        C --> J["SPI Protocol Tests"]
        C --> K["Lifecycle Tests"]
        C --> L["Layout Tests"]
        C --> M["Chip Operation Tests"]
        C --> N["Chip Write Protection Tests"]
        C --> O["Self-check Tests"]
    end
```

Sources: [tests/tests.c:456-595](), [tests/tests.h:22-128]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Runner as "Test Runner (main)"
    participant CMocka as "CMocka Framework"
    participant TestGroups as "Test Groups"
    participant Mocks as "Mocking System"
    
    User->>Runner: Execute test binary
    Runner->>Runner: Initialize test environment
    Runner->>CMocka: Configure test filter and output
    Runner->>Runner: Create background thread (for BSD fileno compatibility)
    
    Runner->>CMocka: Run helpers.c tests
    CMocka->>TestGroups: Execute helpers tests
    TestGroups->>Mocks: Use mocked functions when needed
    Mocks-->>TestGroups: Return mocked results
    TestGroups-->>CMocka: Report test results
    
    Runner->>CMocka: Run other test groups
    CMocka->>TestGroups: Execute tests
    TestGroups->>Mocks: Use mocked functions when needed
    Mocks-->>TestGroups: Return mocked results
    TestGroups-->>CMocka: Report test results
    
    CMocka-->>Runner: Return overall status
    Runner-->>User: Return exit code
```

Sources: [tests/tests.c:434-596]()

## Mocking System

The testing framework implements an extensive mocking system that intercepts system calls, file operations, and hardware I/O. This allows tests to run without actual hardware while still testing the code paths that would normally interact with hardware.

### I/O Mocking Interface

```mermaid
classDiagram
    class io_mock {
        +void* state
        +outb()
        +inb()
        +outw()
        +inw()
        +outl()
        +inl()
        +libusb_* functions
        +iom_open()
        +iom_fcntl()
        +iom_ioctl()
        +iom_read()
        +iom_write()
        +iom_fopen()
        +iom_fgets()
        +iom_fread()
        +iom_fwrite()
        +iom_fprintf()
        +iom_fclose()
        +fallback_open_state
    }
    
    class io_mock_fallback_open_state {
        +unsigned int noc
        +const char* paths[MAX_MOCK_OPEN]
        +int flags[MAX_MOCK_OPEN]
    }
    
    io_mock --> io_mock_fallback_open_state: contains

    class test_wrapper_functions {
        +__wrap_open()
        +__wrap_read()
        +__wrap_write()
        +__wrap_ioctl()
        +__wrap_fopen()
        +__wrap_fclose()
        +__wrap_OUTB()
        +__wrap_INB()
        +and many more...
    }
    
    test_wrapper_functions --> io_mock: uses
```

Sources: [tests/io_mock.h:31-135](), [tests/wraps.h:16-84](), [tests/tests.c:43-365]()

The mocking system is based on function wrapping using the linker's `--wrap` option. This allows the test framework to intercept calls to system functions and either redirect them to mock implementations or pass them through to the real functions when needed.

## Test Types

The testing framework supports multiple types of tests that target different levels of functionality:

### Unit Tests

These test individual functions in isolation, using mocks to simulate dependencies. For example, the helpers tests check utility functions like `address_to_bits`, `bitcount`, etc.

### Integration Tests

These test interactions between multiple components. For example, the lifecycle tests verify that a programmer can be properly initialized and shut down.

### Mock-based Chip Operation Tests

These simulate operations on a flash chip by maintaining a mock chip state in memory.

```mermaid
flowchart TD
    subgraph "Mock-based Chip Test Architecture"
        A["Test Function\n(e.g., erase_chip_test_success)"] --> B["setup_chip()"]
        B --> C["flashrom_flash_erase()"]
        C --> D["Mock Operations\n(read_chip, write_chip, block_erase_chip)"]
        D --> E["g_chip_state Buffer\n(simulates chip memory)"]
        A --> F["teardown()"]
    end
```

Sources: [tests/chip.c:54-82](), [tests/chip.c:100-141](), [tests/chip.c:206-233]()

### Dummyflasher Emulation Tests

These use the dummyflasher programmer to emulate real hardware. The dummyflasher can be configured to behave like specific flash chips.

```mermaid
flowchart TD
    subgraph "Dummyflasher Test Architecture"
        A["Test Function\n(e.g., erase_chip_with_dummyflasher_test_success)"] --> B["setup_chip()"]
        B --> C["flashrom_flash_erase()"]
        C --> D["Dummyflasher\n(emulates physical chip)"]
        B --> E["setup with: bus=spi,emulate=W25Q128FV"]
        A --> F["teardown()"]
    end
```

Sources: [tests/chip.c:267-295](), [tests/chip.c:100-141]()

## Test Groups

The flashrom test suite is organized into several test groups, each focusing on a specific component of the system:

| Test Group | Description | Source File |
|------------|-------------|-------------|
| helpers | Tests for utility functions | tests/helpers.c |
| selfcheck | Validation of internal data structures | tests/selfcheck.c |
| flashrom | Tests for core flashrom functionality | tests/flashrom.c |
| libflashrom | Tests for the libflashrom API | tests/libflashrom.c |
| spi25 | Tests for SPI flash protocol operations | tests/spi25.c |
| lifecycle | Tests for programmer initialization and shutdown | tests/lifecycle.c |
| layout | Tests for flash layout handling | tests/layout.c |
| chip | Tests for chip operations (read/write/erase) | tests/chip.c |
| chip_wp | Tests for write protection features | tests/chip_wp.c |
| erase_func_algo | Tests for erase algorithms | tests/erase_func_algo.c |
| udelay | Tests for delay functions | tests/udelay.c |

Sources: [tests/tests.c:456-595](), [tests/tests.h:22-128](), [tests/meson.build:14-30]()

## Build System Integration

The test framework is integrated into the flashrom build system using Meson. The `meson.build` file in the tests directory defines how to compile and link the test suite.

```mermaid
flowchart TD
    subgraph "Test Build System"
        A["tests/meson.build"] --> B["Collect Test Sources"]
        B --> C["Define Wrapped Functions\n(using -Wl,--wrap)"]
        C --> D["Build flashrom_unit_tests Executable"]
        D --> E["Run tests with 'meson test'"]
    end
```

Sources: [tests/meson.build:1-142]()

The build system uses the linker's `--wrap` option to replace system functions with test wrapper versions. This allows the tests to intercept calls to system functions like file operations and hardware I/O.

## Progress Callback System

The test framework includes functionality to test progress reporting for long-running operations. This allows verification that progress is reported correctly during operations like chip erase, read, and write.

```mermaid
flowchart TD
    subgraph "Progress Callback Testing"
        A["Test Function\n(e.g., erase_chip_with_progress)"] --> B["Create progress_user_data"]
        B --> C["flashrom_set_progress_callback_v2()"]
        C --> D["Operation (erase/read/write)"]
        D --> E["progress_callback()"]
        E --> F["Verify progress reporting is monotonic"]
    end
```

Sources: [tests/chip.c:49-98](), [tests/chip.c:235-265]()

## Test Execution

To run the tests, execute the `flashrom_unit_tests` binary. You can filter which tests to run by providing a regex pattern as the first argument:

```
./flashrom_unit_tests                  # Run all tests
./flashrom_unit_tests chip             # Run only chip tests
./flashrom_unit_tests 'spi.*success'   # Run successful SPI tests
```

The test runner creates a thread that does nothing, which is a workaround for BSD platforms to ensure that `fileno` can be mocked properly in a multi-threaded environment.

Sources: [tests/tests.c:430-455]()

## Contributing New Tests

When adding new functionality to flashrom, it's important to add corresponding tests. The testing framework is designed to be extensible, allowing new test groups to be added easily.

1. Create a new test function in an appropriate test file or create a new test file
2. Add the function declaration to tests.h
3. Add the test to the appropriate test group in tests.c
4. If needed, add mock functions to support the new test

---

# Page: Library API

# Library API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libflashrom.h](include/libflashrom.h)
- [libflashrom.c](libflashrom.c)
- [libflashrom.map](libflashrom.map)
- [tests/libflashrom.c](tests/libflashrom.c)
- [writeprotect.c](writeprotect.c)

</details>



## Introduction

The libflashrom API provides programmatic access to the flashrom functionality, allowing developers to integrate flash ROM operations into their own applications. This page documents the libflashrom interface, its main components, and usage patterns.

The API is organized into logical functional groups that handle different aspects of flash operations, from programmer setup to chip operations and write protection.

Sources: [include/libflashrom.h:19-655](), [libflashrom.c:1-666]()

## API Overview

```mermaid
classDiagram
    class "libflashrom API" {
        +Initialization
        +Logging
        +Querying
        +Programmer Management
        +Flash Operations
        +Layout Management
        +Write Protection
    }
    
    class "Initialization" {
        +flashrom_init()
        +flashrom_shutdown()
    }
    
    class "Logging" {
        +flashrom_set_log_level()
        +flashrom_set_log_callback()
        +flashrom_set_log_callback_v2()
    }
    
    class "Querying" {
        +flashrom_version_info()
        +flashrom_supported_programmers()
        +flashrom_supported_flash_chips()
        +flashrom_supported_boards()
        +flashrom_supported_chipsets()
    }
    
    class "Programmer Management" {
        +flashrom_programmer_init()
        +flashrom_programmer_shutdown()
    }
    
    class "Flash Operations" {
        +flashrom_flash_probe()
        +flashrom_flash_getsize()
        +flashrom_flash_erase()
        +flashrom_flash_release()
        +flashrom_flag_set()
        +flashrom_flag_get()
        +flashrom_image_read()
        +flashrom_image_write()
        +flashrom_image_verify()
    }
    
    class "Layout Management" {
        +flashrom_layout_new()
        +flashrom_layout_read_from_ifd()
        +flashrom_layout_read_fmap_from_rom()
        +flashrom_layout_read_fmap_from_buffer()
        +flashrom_layout_add_region()
        +flashrom_layout_include_region()
        +flashrom_layout_exclude_region()
        +flashrom_layout_get_region_range()
        +flashrom_layout_release()
        +flashrom_layout_set()
    }
    
    class "Write Protection" {
        +flashrom_wp_cfg_new()
        +flashrom_wp_cfg_release()
        +flashrom_wp_set_mode()
        +flashrom_wp_get_mode()
        +flashrom_wp_set_range()
        +flashrom_wp_get_range()
        +flashrom_wp_read_cfg()
        +flashrom_wp_write_cfg()
        +flashrom_wp_get_available_ranges()
        +flashrom_wp_ranges_get_count()
        +flashrom_wp_ranges_get_range()
        +flashrom_wp_ranges_release()
    }
    
    "libflashrom API" --> "Initialization"
    "libflashrom API" --> "Logging"
    "libflashrom API" --> "Querying"
    "libflashrom API" --> "Programmer Management"
    "libflashrom API" --> "Flash Operations"
    "libflashrom API" --> "Layout Management"
    "libflashrom API" --> "Write Protection"
```

Sources: [include/libflashrom.h:38-653](), [libflashrom.map:1-50]()

## Library Workflow

The typical workflow when using the libflashrom API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Lib as "libflashrom"
    participant Prog as "Programmer Hardware"
    participant Chip as "Flash Chip"
    
    App->>Lib: flashrom_init()
    App->>Lib: flashrom_set_log_callback()
    
    App->>Lib: flashrom_programmer_init()
    Lib->>Prog: Initialize hardware
    
    App->>Lib: flashrom_flash_probe()
    Lib->>Prog: Command operations
    Prog->>Chip: Probe signals
    Chip-->>Prog: Identification data
    Prog-->>Lib: Results
    Lib-->>App: flashctx
    
    Note over App,Lib: Optional Layout Setup
    App->>Lib: flashrom_layout_new()
    App->>Lib: flashrom_layout_add_region()
    App->>Lib: flashrom_layout_set()
    
    Note over App,Lib: Flash Operations
    App->>Lib: flashrom_image_read()/write()/verify()
    Lib->>Prog: Command operations
    Prog->>Chip: Read/Write/Verify
    Chip-->>Prog: Data/Status
    Prog-->>Lib: Results
    Lib-->>App: Operation results
    
    App->>Lib: flashrom_flash_release()
    App->>Lib: flashrom_programmer_shutdown()
    App->>Lib: flashrom_shutdown()
```

Sources: [libflashrom.c:39-666]()

## Initialization and Shutdown

Initialize and clean up the libflashrom library:

```c
/* Initialize the library */
int flashrom_init(int perform_selfcheck);

/* Shutdown the library */
int flashrom_shutdown(void);
```

- The `perform_selfcheck` parameter enables internal self-tests if non-zero
- Both functions return 0 on success

Sources: [libflashrom.c:39-49]()

## Logging System

The library provides a flexible logging system with callback support:

```c
/* Set log level */
void flashrom_set_log_level(enum flashrom_log_level level);

/* Set log callback (original version) */
void flashrom_set_log_callback(flashrom_log_callback *log_callback);

/* Set log callback (enhanced version with user data) */
void flashrom_set_log_callback_v2(flashrom_log_callback_v2 *log_callback, void* user_data);
```

Log levels from lowest to highest verbosity:
- `FLASHROM_MSG_ERROR` - Error messages
- `FLASHROM_MSG_WARN` - Warning messages
- `FLASHROM_MSG_INFO` - Informational messages (default)
- `FLASHROM_MSG_DEBUG` - Debug messages
- `FLASHROM_MSG_DEBUG2` - Verbose debug messages
- `FLASHROM_MSG_SPEW` - Extremely verbose debug messages

Sources: [libflashrom.c:51-115](), [include/libflashrom.h:51-102]()

## Progress Reporting

Functions for setting up progress reporting callbacks:

```c
/* Set progress callback (deprecated version) */
void flashrom_set_progress_callback(
    struct flashrom_flashctx *flashctx,
    flashrom_progress_callback *progress_callback,
    struct flashrom_progress *progress_state);

/* Set progress callback (enhanced version) */
void flashrom_set_progress_callback_v2(
    struct flashrom_flashctx *flashctx,
    flashrom_progress_callback_v2 *progress_callback,
    void *user_data);
```

The progress reporting system provides updates during long-running operations with the following stages:
- `FLASHROM_PROGRESS_READ` - Reading from flash
- `FLASHROM_PROGRESS_WRITE` - Writing to flash
- `FLASHROM_PROGRESS_ERASE` - Erasing flash

Sources: [libflashrom.c:117-190](), [include/libflashrom.h:104-147]()

## Querying Functions

Functions to retrieve information about supported components:

```c
/* Get flashrom version */
const char *flashrom_version_info(void);

/* Get list of supported programmers */
const char **flashrom_supported_programmers(void);

/* Get list of supported flash chips */
struct flashrom_flashchip_info *flashrom_supported_flash_chips(void);

/* Get list of supported mainboards */
struct flashrom_board_info *flashrom_supported_boards(void);

/* Get list of supported chipsets */
struct flashrom_chipset_info *flashrom_supported_chipsets(void);

/* Free memory allocated by libflashrom functions */
int flashrom_data_free(void *const p);
```

These functions return allocated memory that must be freed using `flashrom_data_free()` when no longer needed.

Sources: [libflashrom.c:192-307](), [include/libflashrom.h:154-224]()

## Programmer Management

Functions to initialize and shut down programmer hardware:

```c
/* Initialize a programmer */
int flashrom_programmer_init(
    struct flashrom_programmer **flashprog, 
    const char *prog_name, 
    const char *prog_params);

/* Shutdown a programmer */
int flashrom_programmer_shutdown(struct flashrom_programmer *flashprog);
```

The `prog_name` parameter specifies which programmer to use (e.g., "internal", "serprog", "ft2232_spi", etc.), and `prog_params` provides configuration parameters specific to that programmer.

Sources: [libflashrom.c:310-330](), [include/libflashrom.h:232-254]()

## Flash Chip Operations

```mermaid
flowchart TD
    subgraph "Flash Chip API Flow"
        Init["flashrom_programmer_init()"]
        Probe["flashrom_flash_probe()"]
        
        subgraph "Optional Layout Management"
            Layout["flashrom_layout_new()"]
            AddRegion["flashrom_layout_add_region()"]
            SetLayout["flashrom_layout_set()"]
        end
        
        subgraph "Operations"
            Read["flashrom_image_read()"]
            Write["flashrom_image_write()"]
            Verify["flashrom_image_verify()"]
            Erase["flashrom_flash_erase()"]
        end
        
        Release["flashrom_flash_release()"]
        Shutdown["flashrom_programmer_shutdown()"]
        
        Init --> Probe
        Probe --> Layout
        Layout --> AddRegion
        AddRegion --> SetLayout
        SetLayout --> Operations
        Probe --> Operations
        Operations --> Release
        Release --> Shutdown
    end
```

Core functions for working with flash chips:

```c
/* Probe for a flash chip */
int flashrom_flash_probe(
    struct flashrom_flashctx **flashctx, 
    const struct flashrom_programmer *flashprog, 
    const char *chip_name);

/* Get size of the flash chip in bytes */
size_t flashrom_flash_getsize(const struct flashrom_flashctx *flashctx);

/* Erase the flash chip */
int flashrom_flash_erase(struct flashrom_flashctx *flashctx);

/* Free flash context */
void flashrom_flash_release(struct flashrom_flashctx *flashctx);
```

Additional functions for operations on flash chips:

```c
/* Set flash operation flag */
void flashrom_flag_set(
    struct flashrom_flashctx *flashctx, 
    enum flashrom_flag flag, 
    bool value);

/* Get flash operation flag */
bool flashrom_flag_get(
    const struct flashrom_flashctx *flashctx, 
    enum flashrom_flag flag);

/* Read image from flash */
int flashrom_image_read(
    struct flashrom_flashctx *flashctx, 
    void *buffer, 
    size_t buffer_len);

/* Write image to flash */
int flashrom_image_write(
    struct flashrom_flashctx *flashctx, 
    void *buffer, 
    size_t buffer_len, 
    const void *refbuffer);

/* Verify image against flash */
int flashrom_image_verify(
    struct flashrom_flashctx *flashctx, 
    const void *buffer, 
    size_t buffer_len);
```

Available flags that can be set with `flashrom_flag_set()`:
- `FLASHROM_FLAG_FORCE` - Force operations that might be dangerous
- `FLASHROM_FLAG_FORCE_BOARDMISMATCH` - Force operations despite board mismatch
- `FLASHROM_FLAG_VERIFY_AFTER_WRITE` - Verify content after writing
- `FLASHROM_FLAG_VERIFY_WHOLE_CHIP` - Verify entire chip, not just written parts
- `FLASHROM_FLAG_SKIP_UNREADABLE_REGIONS` - Skip regions that can't be read
- `FLASHROM_FLAG_SKIP_UNWRITABLE_REGIONS` - Skip regions that can't be written

Sources: [libflashrom.c:332-405](), [include/libflashrom.h:262-385]()

## Layout Management

Functions for creating and managing flash layouts:

```c
/* Create a new layout */
int flashrom_layout_new(struct flashrom_layout **layout);

/* Read layout from Intel flash descriptor */
int flashrom_layout_read_from_ifd(
    struct flashrom_layout **layout, 
    struct flashrom_flashctx *flashctx, 
    const void *dump, 
    size_t len);

/* Read layout from fmap in ROM */
int flashrom_layout_read_fmap_from_rom(
    struct flashrom_layout **layout,
    struct flashrom_flashctx *flashctx, 
    size_t offset, 
    size_t length);

/* Read layout from fmap in buffer */
int flashrom_layout_read_fmap_from_buffer(
    struct flashrom_layout **layout,
    struct flashrom_flashctx *flashctx, 
    const uint8_t *buffer, 
    size_t len);

/* Add a region to a layout */
int flashrom_layout_add_region(
    struct flashrom_layout *layout, 
    size_t start, 
    size_t end, 
    const char *name);

/* Include a named region */
int flashrom_layout_include_region(
    struct flashrom_layout *layout, 
    const char *name);

/* Exclude a named region */
int flashrom_layout_exclude_region(
    struct flashrom_layout *layout,

    const char *name);

/* Get a region's range */
int flashrom_layout_get_region_range(
    struct flashrom_layout *layout, 
    const char *name,
    unsigned int *start, 
    unsigned int *len);

/* Free a layout */
void flashrom_layout_release(struct flashrom_layout *layout);

/* Set layout for a flash context */
void flashrom_layout_set(
    struct flashrom_flashctx *flashctx, 
    const struct flashrom_layout *layout);
```

Layouts define regions within a flash chip that can be operated on independently.

Sources: [libflashrom.c:407-574](), [include/libflashrom.h:392-518]()

## Write Protection

```mermaid
classDiagram
    class "Write Protection API" {
        +Configuration
        +Range Management
        +Chip Operations
    }
    
    class "Configuration" {
        +flashrom_wp_cfg_new()
        +flashrom_wp_cfg_release()
        +flashrom_wp_set_mode()
        +flashrom_wp_get_mode()
        +flashrom_wp_set_range()
        +flashrom_wp_get_range()
    }
    
    class "Range Management" {
        +flashrom_wp_get_available_ranges()
        +flashrom_wp_ranges_get_count()
        +flashrom_wp_ranges_get_range()
        +flashrom_wp_ranges_release()
    }
    
    class "Chip Operations" {
        +flashrom_wp_read_cfg()
        +flashrom_wp_write_cfg()
    }
    
    class "flashrom_wp_cfg" {
        -Range range
        -Mode mode
    }
    
    class "flashrom_wp_ranges" {
        -Count count
        -Ranges[] ranges
    }
    
    "Write Protection API" --> "Configuration"
    "Write Protection API" --> "Range Management"
    "Write Protection API" --> "Chip Operations"
    "Configuration" --> "flashrom_wp_cfg"
    "Range Management" --> "flashrom_wp_ranges"
```

The write protection API provides methods to configure and manage write protection features of flash chips:

```c
/* Create a new WP configuration */
enum flashrom_wp_result flashrom_wp_cfg_new(struct flashrom_wp_cfg **cfg);

/* Free a WP configuration */
void flashrom_wp_cfg_release(struct flashrom_wp_cfg *cfg);

/* Set protection mode */
void flashrom_wp_set_mode(struct flashrom_wp_cfg *cfg, enum flashrom_wp_mode mode);

/* Get protection mode */
enum flashrom_wp_mode flashrom_wp_get_mode(const struct flashrom_wp_cfg *cfg);

/* Set protection range */
void flashrom_wp_set_range(struct flashrom_wp_cfg *cfg, size_t start, size_t len);

/* Get protection range */
void flashrom_wp_get_range(size_t *start, size_t *len, const struct flashrom_wp_cfg *cfg);

/* Read WP configuration from chip */
enum flashrom_wp_result flashrom_wp_read_cfg(struct flashrom_wp_cfg *cfg, struct flashrom_flashctx *flash);

/* Write WP configuration to chip */
enum flashrom_wp_result flashrom_wp_write_cfg(struct flashrom_flashctx *flash, const struct flashrom_wp_cfg *cfg);

/* Get available WP ranges */
enum flashrom_wp_result flashrom_wp_get_available_ranges(struct flashrom_wp_ranges **ranges, struct flashrom_flashctx *flash);

/* Get number of available ranges */
size_t flashrom_wp_ranges_get_count(const struct flashrom_wp_ranges *ranges);

/* Get a specific range from range list */
enum flashrom_wp_result flashrom_wp_ranges_get_range(size_t *start, size_t *len, const struct flashrom_wp_ranges *ranges, unsigned int index);

/* Free range list */
void flashrom_wp_ranges_release(struct flashrom_wp_ranges *ranges);
```

Available write protection modes:
- `FLASHROM_WP_MODE_DISABLED` - Write protection disabled
- `FLASHROM_WP_MODE_HARDWARE` - Hardware write protection (via /WP pin)
- `FLASHROM_WP_MODE_POWER_CYCLE` - Protection until power cycle
- `FLASHROM_WP_MODE_PERMANENT` - Permanent write protection

Write protection result codes:
- `FLASHROM_WP_OK` - Operation successful
- `FLASHROM_WP_ERR_CHIP_UNSUPPORTED` - Chip doesn't support write protection
- `FLASHROM_WP_ERR_READ_FAILED` - Failed to read from chip
- `FLASHROM_WP_ERR_WRITE_FAILED` - Failed to write to chip
- `FLASHROM_WP_ERR_VERIFY_FAILED` - Failed to verify changes
- `FLASHROM_WP_ERR_RANGE_UNSUPPORTED` - Requested range not supported
- `FLASHROM_WP_ERR_MODE_UNSUPPORTED` - Requested mode not supported
- `FLASHROM_WP_ERR_RANGE_LIST_UNAVAILABLE` - Can't get available ranges
- `FLASHROM_WP_ERR_UNSUPPORTED_STATE` - Chip in unsupported state
- `FLASHROM_WP_ERR_OTHER` - Unspecified error

Sources: [libflashrom.c:576-665](), [writeprotect.c:1-626](), [include/libflashrom.h:527-651]()

## Example Usage

Here's a simplified example demonstrating basic usage of the libflashrom API:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "libflashrom.h"

/* Example log callback */
static int my_log_callback(enum flashrom_log_level level, const char *format, va_list args) {
    vfprintf(stderr, format, args);
    return 0;
}

int main(void) {
    struct flashrom_programmer *prog = NULL;
    struct flashrom_flashctx *flash = NULL;
    int ret = 0;
    
    /* Initialize library */
    if ((ret = flashrom_init(1))) {
        fprintf(stderr, "flashrom_init failed\n");
        return ret;
    }
    
    /* Set up logging */
    flashrom_set_log_callback(my_log_callback);
    flashrom_set_log_level(FLASHROM_MSG_INFO);
    
    /* Initialize programmer */
    if ((ret = flashrom_programmer_init(&prog, "internal", NULL))) {
        fprintf(stderr, "Failed to initialize programmer\n");
        goto cleanup_init;
    }
    
    /* Probe for flash chip (autodetect) */
    if ((ret = flashrom_flash_probe(&flash, prog, NULL))) {
        fprintf(stderr, "Failed to probe flash\n");
        goto cleanup_prog;
    }
    
    /* Enable verification */
    flashrom_flag_set(flash, FLASHROM_FLAG_VERIFY_AFTER_WRITE, true);
    
    /* Get flash size and allocate buffer */
    size_t flash_size = flashrom_flash_getsize(flash);
    void *buffer = malloc(flash_size);
    if (!buffer) {
        fprintf(stderr, "Failed to allocate memory\n");
        ret = 1;
        goto cleanup_flash;
    }
    
    /* Read flash to buffer */
    if ((ret = flashrom_image_read(flash, buffer, flash_size))) {
        fprintf(stderr, "Failed to read flash\n");
        goto cleanup_buffer;
    }
    
    printf("Successfully read %zu bytes from flash\n", flash_size);
    
    /* Cleanup */
cleanup_buffer:
    free(buffer);
cleanup_flash:
    flashrom_flash_release(flash);
cleanup_prog:
    flashrom_programmer_shutdown(prog);
cleanup_init:
    flashrom_shutdown();
    
    return ret;
}
```

This example demonstrates initializing the library, setting up logging, initializing a programmer, probing for a flash chip, reading its contents, and proper cleanup.

Sources: [tests/libflashrom.c:1-99]()

---

# Page: Write Protection

# Write Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MAINTAINERS](MAINTAINERS)
- [at45db.c](at45db.c)
- [ch347_spi.c](ch347_spi.c)
- [include/libflashrom.h](include/libflashrom.h)
- [include/rpmc.h](include/rpmc.h)
- [libflashrom.c](libflashrom.c)
- [libflashrom.map](libflashrom.map)
- [rpmc.c](rpmc.c)
- [sfdp.c](sfdp.c)
- [tests/libflashrom.c](tests/libflashrom.c)
- [writeprotect.c](writeprotect.c)

</details>



This document describes the write protection system in flashrom, which allows users to configure hardware-based protection mechanisms on flash memory chips to prevent accidental or malicious modification of their contents.

## Overview

Write protection is a security feature provided by many flash chips that enables users to lock specific regions of the flash memory against modifications. Flashrom provides a comprehensive API to control write protection settings through the libflashrom interface.

The write protection system in flashrom allows:

1. Reading the current write protection configuration from a flash chip
2. Modifying the protection mode (disabled, hardware-based, etc.)
3. Setting protected memory ranges
4. Writing the new configuration back to the chip
5. Querying available protection ranges supported by the chip

Sources: [include/libflashrom.h:523-652](), [writeprotect.c:1-16]()

## Architecture

The write protection system bridges between the high-level API exposed by libflashrom and the low-level hardware-specific mechanisms implemented in flash chips.

### Write Protection System Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        API["libflashrom API"]
    end

    subgraph "Write Protection System"
        WP_CFG["flashrom_wp_cfg\n(User Configuration)"]
        WP_OPS["WP Operations\n(wp_read_cfg/wp_write_cfg)"]
        WP_BITS["wp_bits\n(Internal Representation)"]
        RANGE_DECODER["Range Decoding\n(decode_range_*)"]
    end

    subgraph "Hardware Interface"
        REG_ACCESS["Register Access\n(wp_read/write_register)"]
        SPI["SPI Operations"]
        PROG["Programmer Interface"]
    end

    API --> WP_CFG
    WP_CFG --> WP_OPS
    WP_OPS --> WP_BITS
    WP_BITS --> RANGE_DECODER
    WP_BITS --> REG_ACCESS
    REG_ACCESS --> SPI
    REG_ACCESS --> PROG
```

The write protection system consists of several layers:

1. **User Interface Layer** - The libflashrom API that provides a clean interface for applications
2. **Write Protection System Layer** - Internal components that handle configuration translation and validation
3. **Hardware Interface Layer** - Low-level components that interact with the flash chip via SPI or other protocols

Sources: [writeprotect.c:30-65](), [libflashrom.c:576-665]()

### Write Protection Operation Flow

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant API as "libflashrom API"
    participant WP as "Write Protection System"
    participant Chip as "Flash Chip"
    
    User->>API: flashrom_wp_cfg_new()
    API-->>User: wp_cfg
    User->>API: flashrom_wp_set_mode(HARDWARE)
    User->>API: flashrom_wp_set_range(start, len)
    User->>API: flashrom_wp_write_cfg(flash, wp_cfg)
    API->>WP: wp_write_cfg(flash, wp_cfg)
    WP->>WP: read_wp_bits()
    WP->>Chip: Read status registers
    Chip-->>WP: Status registers
    WP->>WP: set_wp_range()
    WP->>WP: set_wp_mode()
    WP->>Chip: Write new status registers
    Chip-->>WP: Success/failure
    WP-->>API: Status
    API-->>User: Status

    User->>API: flashrom_wp_read_cfg(wp_cfg, flash)
    API->>WP: wp_read_cfg(wp_cfg, flash)
    WP->>Chip: Read status registers
    Chip-->>WP: Status registers
    WP->>WP: get_wp_range()
    WP->>WP: get_wp_mode()
    WP-->>API: Populated wp_cfg
    API-->>User: Status
```

This diagram shows the typical flow of operations for configuring write protection, including:
1. Creating a new write protection configuration
2. Setting protection mode and range
3. Writing the configuration to the flash chip
4. Reading back the current configuration

Sources: [writeprotect.c:517-562](), [libflashrom.c:576-618]()

## Write Protection Modes

Flashrom supports several write protection modes, each providing a different level of protection:

| Mode | Description | Use Case |
|------|-------------|----------|
| `FLASHROM_WP_MODE_DISABLED` | No write protection enabled | Normal flash operations |
| `FLASHROM_WP_MODE_HARDWARE` | Hardware-based protection using the WP# pin | Protection that can be easily disabled by hardware |
| `FLASHROM_WP_MODE_POWER_CYCLE` | Protection until power cycle | Temporary protection during system operation |
| `FLASHROM_WP_MODE_PERMANENT` | Permanent/OTP protection | Critical system areas that should never change |

The mode is controlled by the Status Register Lock (SRL) and Status Register Protect (SRP) bits in the flash chip's status registers:

```mermaid
graph TD
    subgraph "Write Protection Mode Selection"
        SRL[SRL Bit]
        SRP[SRP Bit]
        MODE[Protection Mode]
        
        SRL --"0"--> SRL0[SRL=0]
        SRL --"1"--> SRL1[SRL=1]
        
        SRL0 --"SRP=0"--> DISABLED["DISABLED"]
        SRL0 --"SRP=1"--> HARDWARE["HARDWARE"]
        
        SRL1 --"SRP=0"--> POWER_CYCLE["POWER_CYCLE"]
        SRL1 --"SRP=1"--> PERMANENT["PERMANENT"]
    end
```

Currently, flashrom only fully supports the DISABLED and HARDWARE modes, as the other modes often require special sequences or may have OTP (One-Time Programmable) characteristics that can permanently lock the chip.

Sources: [writeprotect.c:456-501](), [include/libflashrom.h:540-545]()

## Write Protection Ranges

Flash chips typically allow protecting specific regions of memory. The available ranges depend on the chip and are defined by different combinations of Block Protection (BP) bits and other special bits like Top/Bottom (TB), Complement (CMP), and Sector (SEC).

### Protection Range Determination

```mermaid
flowchart TD
    subgraph "Range Selection Process"
        WP_BITS["wp_bits\n(BP, TB, SEC, CMP bits)"]
        DECODE["decode_range_func\n(chip-specific)"]
        RANGE["wp_range\n(start, length)"]
        
        WP_BITS --> DECODE
        DECODE --> RANGE
    end
    
    subgraph "Available Range Selection"
        GET_RANGES["get_ranges_and_wp_bits()"]
        ENUMERATE["Enumerate all\nbit combinations"]
        CALC_RANGES["Calculate range\nfor each combination"]
        SORT["Sort and deduplicate\nranges"]
        
        GET_RANGES --> ENUMERATE
        ENUMERATE --> CALC_RANGES
        CALC_RANGES --> SORT
    end
```

Flashrom provides several methods to query and set protection ranges:

1. `flashrom_wp_get_available_ranges()` - Gets a list of all available protection ranges for the chip
2. `flashrom_wp_ranges_get_count()` - Returns the number of available ranges
3. `flashrom_wp_ranges_get_range()` - Gets a specific range from the list
4. `flashrom_wp_set_range()` - Sets a specific protection range

Different chips use different algorithms for mapping protection bits to actual memory ranges:

| Decoder Function | Description |
|------------------|-------------|
| `decode_range_spi25` | Standard SPI flash layout |
| `decode_range_spi25_64k_block` | SPI flash with 64K block size |
| `decode_range_spi25_bit_cmp` | SPI flash with complement bit support |
| `decode_range_spi25_2x_block` | SPI flash with dual block size support |

Sources: [writeprotect.c:253-261](), [writeprotect.c:324-419](), [writeprotect.c:430-453]()

## Internal Representation

Internally, flashrom uses two key structures to represent write protection:

1. `struct wp_bits` - Low-level representation of the protection-related bits in the flash chip's status registers
2. `struct flashrom_wp_cfg` - High-level user-facing configuration

### Write Protection Bits Structure

```mermaid
classDiagram
    class wp_bits {
        +uint8_t bp[8]
        +uint8_t bp_bit_count
        +uint8_t tb
        +uint8_t sec
        +uint8_t cmp
        +uint8_t srp
        +uint8_t srl
        +bool tb_bit_present
        +bool sec_bit_present
        +bool cmp_bit_present
        +bool srp_bit_present
        +bool srl_bit_present
    }
    
    class reg_bit_map {
        +struct reg_bit_info bp[8]
        +struct reg_bit_info tb
        +struct reg_bit_info sec
        +struct reg_bit_info cmp
        +struct reg_bit_info srp
        +struct reg_bit_info srl
        +struct reg_bit_info wps
    }
    
    class reg_bit_info {
        +enum flash_reg reg
        +uint8_t bit_index
        +enum bit_state writability
    }
    
    wp_bits "1" -- "1" reg_bit_map : "Corresponds to"
    reg_bit_map "1" -- "*" reg_bit_info : "Contains"
```

The `wp_bits` structure represents the current state of all protection-related bits, while `reg_bit_map` (part of the chip definition) defines where these bits are located in the chip's registers and whether they can be modified.

Sources: [writeprotect.c:67-146](), [writeprotect.c:148-182]()

## API Reference

The write protection API provides a comprehensive set of functions for managing write protection:

### Configuration Management

| Function | Description |
|----------|-------------|
| `flashrom_wp_cfg_new()` | Creates a new write protection configuration |
| `flashrom_wp_cfg_release()` | Releases a write protection configuration |
| `flashrom_wp_set_mode()` | Sets the protection mode |
| `flashrom_wp_get_mode()` | Gets the current protection mode |
| `flashrom_wp_set_range()` | Sets the protection range |
| `flashrom_wp_get_range()` | Gets the current protection range |

### Chip Operations

| Function | Description |
|----------|-------------|
| `flashrom_wp_write_cfg()` | Writes the configuration to the chip |
| `flashrom_wp_read_cfg()` | Reads the current configuration from the chip |

### Range Management

| Function | Description |
|----------|-------------|
| `flashrom_wp_get_available_ranges()` | Gets all available protection ranges |
| `flashrom_wp_ranges_get_count()` | Gets the number of available ranges |
| `flashrom_wp_ranges_get_range()` | Gets a specific range from the list |
| `flashrom_wp_ranges_release()` | Releases a range list |

Sources: [include/libflashrom.h:576-651](), [libflashrom.c:576-665]()

## Error Handling

The write protection system uses an enumeration of error codes to indicate success or specific failure modes:

| Error Code | Description |
|------------|-------------|
| `FLASHROM_WP_OK` | Operation successful |
| `FLASHROM_WP_ERR_CHIP_UNSUPPORTED` | Chip doesn't support write protection |
| `FLASHROM_WP_ERR_OTHER` | Generic error |
| `FLASHROM_WP_ERR_READ_FAILED` | Failed to read from chip |
| `FLASHROM_WP_ERR_WRITE_FAILED` | Failed to write to chip |
| `FLASHROM_WP_ERR_VERIFY_FAILED` | Configuration verification failed |
| `FLASHROM_WP_ERR_RANGE_UNSUPPORTED` | Requested range not supported |
| `FLASHROM_WP_ERR_MODE_UNSUPPORTED` | Requested mode not supported |
| `FLASHROM_WP_ERR_RANGE_LIST_UNAVAILABLE` | Available ranges can't be determined |
| `FLASHROM_WP_ERR_UNSUPPORTED_STATE` | Chip is in an unsupported state |

Sources: [include/libflashrom.h:527-538]()

## Usage Example

Here's a typical sequence for enabling write protection on a specific range:

```c
struct flashrom_wp_cfg *wp_cfg;
struct flashrom_wp_ranges *ranges;
size_t start, len;

// Create new config
flashrom_wp_cfg_new(&wp_cfg);

// Get available ranges
flashrom_wp_get_available_ranges(&ranges, flash);

// Get the first range
flashrom_wp_ranges_get_range(&start, &len, ranges, 0);

// Configure protection
flashrom_wp_set_mode(wp_cfg, FLASHROM_WP_MODE_HARDWARE);
flashrom_wp_set_range(wp_cfg, start, len);

// Apply the configuration
flashrom_wp_write_cfg(flash, wp_cfg);

// Clean up
flashrom_wp_ranges_release(ranges);
flashrom_wp_cfg_release(wp_cfg);
```

## Limitations

There are some limitations to be aware of when using the write protection system:

1. Not all protection modes are fully supported (especially POWER_CYCLE and PERMANENT)
2. Some chips have special protection bits or mechanisms not covered by the standard implementation
3. Some protection settings might be one-time programmable and can't be reverted
4. Write protection capabilities vary greatly between different flash chips

Sources: [writeprotect.c:472-501]()

## Integration with Hardware

For chips with special protection mechanisms, flashrom provides alternative paths for write protection through the programmer interface:

```mermaid
flowchart TD
    subgraph "Write Protection Operation"
        WP_OP["flashrom_wp_write_cfg()"]
        CHECK["Check for opaque support"]
        OPAQUE["opaque.wp_write_cfg()"]
        STANDARD["wp_write_cfg()"]
        
        WP_OP --> CHECK
        CHECK -->|"BUS_PROG supported"| OPAQUE
        CHECK -->|"Otherwise"| STANDARD
    end
```

This allows hardware-specific programmers to provide custom write protection implementations when needed, such as for Intel chipsets with hardware sequencing.

Sources: [libflashrom.c:609-628](), [writeprotect.c:30-65]()