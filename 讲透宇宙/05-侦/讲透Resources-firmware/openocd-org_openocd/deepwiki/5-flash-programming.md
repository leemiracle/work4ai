<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 5 Flash Programming · fetched 2026-11-16 -->

# Flash Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flash/nand/core.c](src/flash/nand/core.c)
- [src/flash/nand/core.h](src/flash/nand/core.h)
- [src/flash/nand/fileio.c](src/flash/nand/fileio.c)
- [src/flash/nand/fileio.h](src/flash/nand/fileio.h)
- [src/flash/nand/imp.h](src/flash/nand/imp.h)
- [src/flash/nand/tcl.c](src/flash/nand/tcl.c)
- [src/flash/nor/Makefile.am](src/flash/nor/Makefile.am)
- [src/flash/nor/core.c](src/flash/nor/core.c)
- [src/flash/nor/core.h](src/flash/nor/core.h)
- [src/flash/nor/driver.h](src/flash/nor/driver.h)
- [src/flash/nor/drivers.c](src/flash/nor/drivers.c)
- [src/flash/nor/hpm_xpi.c](src/flash/nor/hpm_xpi.c)
- [src/flash/nor/imp.h](src/flash/nor/imp.h)
- [src/flash/nor/tcl.c](src/flash/nor/tcl.c)
- [src/flash/nor/virtual.c](src/flash/nor/virtual.c)
- [src/helper/fileio.c](src/helper/fileio.c)
- [src/helper/fileio.h](src/helper/fileio.h)
- [src/target/image.c](src/target/image.c)
- [src/target/image.h](src/target/image.h)

</details>



## Purpose and Scope

This document describes OpenOCD's flash programming subsystem, which provides the framework for programming and manipulating flash memory on target devices. The subsystem consists of a command interface, core orchestration logic, a polymorphic driver interface, and device-specific flash drivers.

For information about target control and memory access fundamentals, see [Target Management Framework](#4.1). For details about specific flash driver implementations, see [STM32 Flash Driver Family](#5.2) and [Flash Driver Implementation Guide](#5.3).

**Sources:** [doc/openocd.texi:161-166]()

---

## Architectural Overview

The flash programming subsystem is organized into four distinct layers:

```mermaid
graph TB
    subgraph "Command Layer"
        TCL_CMDS["Tcl Command Handlers<br/>src/flash/nor/tcl.c<br/>handle_flash_write_image_command()<br/>handle_flash_erase_command()<br/>handle_flash_protect_command()"]
    end
    
    subgraph "Core Layer"
        CORE["Flash Core<br/>src/flash/nor/core.c<br/>flash_write_unlock_verify()<br/>flash_erase_address_range()<br/>flash_iterate_address_range()"]
        BANKS["Bank Management<br/>flash_bank_list()<br/>get_flash_bank_by_addr()<br/>get_flash_bank_by_name()"]
        ALIGN["Alignment/Padding<br/>flash_write_align_start()<br/>flash_write_align_end()<br/>flash_write_check_gap()"]
    end
    
    subgraph "Driver Interface"
        DRIVER_IF["struct flash_driver<br/>src/flash/nor/driver.h<br/>erase, write, read, verify<br/>probe, protect, erase_check"]
        DISPATCH["Driver Dispatch<br/>flash_driver_erase()<br/>flash_driver_write()<br/>flash_driver_read()"]
    end
    
    subgraph "Flash Drivers"
        STM32["STM32 Drivers<br/>src/flash/nor/stm32l4x.c, src/flash/nor/stm32f1x.c<br/>src/flash/nor/stm32f2x.c, src/flash/nor/stm32h7x.c"]
        CFI["CFI Driver<br/>src/flash/nor/cfi.c"]
        OTHER["80+ Other Drivers<br/>src/flash/nor/at91sam.c, src/flash/nor/kinetis.c<br/>src/flash/nor/nrf5.c, src/flash/nor/bl602.c, etc"]
    end
    
    TCL_CMDS --> CORE
    CORE --> BANKS
    CORE --> ALIGN
    CORE --> DISPATCH
    DISPATCH --> DRIVER_IF
    DRIVER_IF --> STM32
    DRIVER_IF --> CFI
    DRIVER_IF --> OTHER
```

**Sources:** [src/flash/nor/tcl.c:1-245](), [src/flash/nor/core.c:1-253](), [src/flash/nor/driver.h:1-186](), [src/flash/nor/drivers.c:1-108]()

---

## Flash Bank Data Structure

### struct flash_bank

The `flash_bank` structure represents a single flash bank (chip) and contains all information needed to interact with that flash memory. For a comprehensive explanation of the `flash_bank` structure and its role in the NOR flash subsystem, see [Flash Subsystem Architecture](#5.1).

```mermaid
graph LR
    BANK["struct flash_bank"]
    BANK --> NAME["name: char*<br/>User-assigned identifier"]
    BANK --> TARGET["target: struct target*<br/>Owning target"]
    BANK --> DRIVER["driver: const struct flash_driver*<br/>Driver operations"]
    BANK --> PRIV["driver_priv: void*<br/>Driver-specific data"]
    BANK --> GEOM["Geometry<br/>base: target_addr_t<br/>size: uint32_t<br/>chip_width: unsigned int<br/>bus_width: unsigned int"]
    BANK --> ALIGN["Alignment<br/>write_start_alignment<br/>write_end_alignment<br/>minimal_write_gap"]
    BANK --> SECTORS["sectors: struct flash_sector*<br/>num_sectors: unsigned int<br/>Array of eraseable sectors"]
    BANK --> PROT["prot_blocks: struct flash_sector*<br/>num_prot_blocks: unsigned int<br/>Optional protection blocks"]
```

**Key Fields:**
- `base` - Physical base address where flash is mapped
- `size` - Total flash size in bytes
- `sectors` - Array of sector descriptors (offset, size, erase/protect status)
- `write_start_alignment` - Required alignment for write start address (0 = no requirement, or power of 2, or `FLASH_WRITE_ALIGN_SECTOR`)
- `write_end_alignment` - Required alignment for write end address
- `minimal_write_gap` - Minimum gap to discontinue writes (`FLASH_WRITE_CONTINUOUS` or `FLASH_WRITE_GAP_SECTOR`)

**Sources:** [src/flash/nor/core.h:65-129]()

### struct flash_sector

Each sector/block within a flash bank is described by:

| Field | Type | Purpose |
|-------|------|---------|
| `offset` | `uint32_t` | Offset from flash bank base (bytes) |
| `size` | `uint32_t` | Sector size (bytes) |
| `is_erased` | `int` | Erasure status: 0=not erased, 1=erased, other=unknown |
| `is_protected` | `int` | Protection status: 0=unprotected, 1=protected, other=unknown |

**Important Note:** The `is_erased` and `is_protected` fields represent instantaneous status that can become stale immediately. Drivers must not set `is_erased` in their `erase()` method or clear it in `write()`, as the target state may change between operations.

**Sources:** [src/flash/nor/core.h:23-56]()

---

## Flash Driver Interface

The polymorphic driver interface is defined by `struct flash_driver`. For a detailed guide on implementing flash drivers and the requirements of this interface, see [Flash Driver Implementation Guide](#5.3).

```mermaid
graph TB
    INTERFACE["struct flash_driver"]
    
    INTERFACE --> REQUIRED["Required Methods"]
    REQUIRED --> FLASH_BANK["flash_bank_command<br/>Initialize bank from config"]
    REQUIRED --> ERASE["erase<br/>Erase sector range"]
    REQUIRED --> WRITE["write<br/>Program data to flash"]
    
    INTERFACE --> OPTIONAL["Optional Methods"]
    OPTIONAL --> PROTECT["protect<br/>Enable/disable protection"]
    OPTIONAL --> READ["read<br/>Read flash data"]
    OPTIONAL --> VERIFY["verify<br/>Verify against buffer"]
    OPTIONAL --> PROBE["probe<br/>Detect flash properties"]
    OPTIONAL --> AUTOPROBE["auto_probe<br/>Probe if not already done"]
    OPTIONAL --> ERASE_CHK["erase_check<br/>Check erasure status"]
    OPTIONAL --> PROT_CHK["protect_check<br/>Check protection status"]
    OPTIONAL --> INFO["info<br/>Display device information"]
```

### Driver Method Signatures

**flash_bank_command** - Parse and validate `flash bank` command arguments:
```c
COMMAND_HELPER(flash_bank_command, struct flash_bank *bank)
```
- `CMD_ARGV[0]` = bank number
- `CMD_ARGV[1]` = driver name
- `CMD_ARGV[2]` = base address
- `CMD_ARGV[3]` = size in bytes
- `CMD_ARGV[4]` = chip width in bytes
- `CMD_ARGV[5]` = bus width in bytes
- `CMD_ARGV[6+]` = driver-specific parameters

**erase** - Erase a range of sectors:
```c
int (*erase)(struct flash_bank *bank, unsigned int first, unsigned int last);
```

**write** - Write data at offset (relative to bank base):
```c
int (*write)(struct flash_bank *bank, const uint8_t *buffer, 
             uint32_t offset, uint32_t count);
```

**read** - Read data from offset (defaults to `target_read_buffer`):
```c
int (*read)(struct flash_bank *bank, uint8_t *buffer,
            uint32_t offset, uint32_t count);
```

**probe** - Detect and configure flash properties (called by user command):
```c
int (*probe)(struct flash_bank *bank);
```

**auto_probe** - Probe if not already probed (called automatically):
```c
int (*auto_probe)(struct flash_bank *bank);
```

**Sources:** [src/flash/nor/driver.h:39-228]()

---

## Core Flash Operations

### flash_write_unlock_verify - The Orchestrator

The central orchestration function for flash programming is `flash_write_unlock_verify()`, which handles the complete write workflow. This function is explained in detail in [Flash Subsystem Architecture](#5.1).

```mermaid
sequenceDiagram
    participant User
    participant TCL as "src/flash/nor/tcl.c<br/>handle_flash_write_image_command"
    participant Core as "src/flash/nor/core.c<br/>flash_write_unlock_verify"
    participant Image as "Image Processing<br/>Section Sorting"
    participant Align as "Alignment<br/>flash_write_align_*"
    participant Driver as "Flash Driver"
    participant Target as "Target"
    
    User->>TCL: flash write_image [erase] [unlock]
    TCL->>Core: flash_write_unlock_verify(erase, unlock, write, verify)
    
    Core->>Image: Sort image sections by address
    
    loop For each section
        Core->>Align: Calculate aligned region
        Align-->>Core: aligned_start, aligned_end
        
        alt unlock == true
            Core->>Driver: flash_unlock_address_range()
        end
        
        alt erase == true
            Core->>Driver: flash_erase_address_range()
        end
        
        alt write == true
            Core->>Core: Add padding if needed
            Core->>Driver: flash_driver_write()
        end
        
        alt verify == true
            Core->>Driver: flash_driver_verify()
        end
    end
    
    Core-->>TCL: bytes written
    TCL-->>User: Result + timing
```

**Key Features:**
- Sorts image sections by base address
- Handles alignment requirements and padding
- Optionally erases affected sectors before writing
- Optionally unlocks protected sectors
- Can verify after writing
- Handles gaps between sections based on `minimal_write_gap` policy

**Sources:** [src/flash/nor/core.c:730-1017](), [src/flash/nor/imp.h:40-42]()

### Alignment and Padding

Flash devices often have alignment requirements for write operations. The `flash_write_align_start()` and `flash_write_align_end()` functions manage these requirements.

```mermaid
graph TB
    USER_DATA["User Data<br/>addr=0x1002<br/>length=100 bytes"]
    
    ALIGN_START["flash_write_align_start()<br/>Align to device requirement"]
    ALIGN_END["flash_write_align_end()<br/>Align to device requirement"]
    
    PAD_START["Padding at Start<br/>Fill with bank->default_padded_value"]
    PAD_END["Padding at End<br/>Fill with bank->default_padded_value"]
    
    ALIGNED["Aligned Write Region<br/>aligned_start=0x1000<br/>aligned_end=0x106F"]
    
    USER_DATA --> ALIGN_START
    USER_DATA --> ALIGN_END
    
    ALIGN_START --> PAD_START
    ALIGN_END --> PAD_END
    
    PAD_START --> ALIGNED
    USER_DATA --> ALIGNED
    PAD_END --> ALIGNED
    
    ALIGNED --> DRIVER["flash_driver_write()<br/>Writes entire aligned region"]
```

The alignment functions handle three scenarios:
- **No alignment** (`write_start_alignment == 0`) - Write at exact address
- **Power-of-2 alignment** (e.g., `write_start_alignment == 8`) - Align to nearest multiple
- **Sector alignment** (`FLASH_WRITE_ALIGN_SECTOR`) - Align to sector boundaries

**Sources:** [src/flash/nor/core.c:654-696](), [src/flash/nor/tcl.c:568-617]()

### Address Range Iteration

The `flash_iterate_address_range()` functions map address ranges to sectors and invoke callbacks.

```mermaid
graph TB
    START["flash_iterate_address_range()"]
    
    GET_BANK["get_flash_bank_by_addr()<br/>Find bank containing address"]
    
    INNER["flash_iterate_address_range_inner()<br/>Map address to sectors"]
    
    FIND_FIRST["Find first affected sector<br/>Optional padding if pad_reason != NULL"]
    FIND_LAST["Find last affected sector<br/>Optional padding if pad_reason != NULL"]
    
    CALLBACK["Invoke callback(bank, first, last)<br/>e.g., flash_driver_erase()"]
    
    START --> GET_BANK
    GET_BANK --> INNER
    INNER --> FIND_FIRST
    FIND_FIRST --> FIND_LAST
    FIND_LAST --> CALLBACK
```

This pattern is used by:
- `flash_erase_address_range()` - with optional padding to sector boundaries
- `flash_unlock_address_range()` - always pads to protection block boundaries

**Sources:** [src/flash/nor/core.c:448-634]()

---

## Command Interface

### flash bank Command

The `flash bank` command registers a flash bank instance:

```
flash bank <name> <driver> <base> <size> <chip_width> <bus_width> <target> [driver_options]
```

**Example:**
```tcl
flash bank $_FLASHNAME stm32l4x 0x08000000 0 0 0 $_TARGETNAME
```

**Processing Flow:**

```mermaid
sequenceDiagram
    participant User
    participant TCL as "Tcl Interpreter"
    participant Core as "src/flash/nor/core.c"
    participant Drivers as "src/flash/nor/drivers.c"
    participant Driver as "Flash Driver"
    
    User->>TCL: flash bank stm32l4x 0x08000000 ...
    TCL->>Core: Flash command dispatcher
    Core->>Drivers: flash_driver_find_by_name("stm32l4x")
    Drivers-->>Core: struct flash_driver*
    
    Core->>Core: Allocate struct flash_bank
    Core->>Core: Fill in base, size, target, driver
    
    Core->>Driver: driver->flash_bank_command(bank)
    Driver->>Driver: Parse driver-specific args
    Driver->>Driver: Allocate driver_priv
    Driver-->>Core: ERROR_OK
    
    Core->>Core: flash_bank_add(bank)
    Core-->>TCL: Success
```

**Sources:** [doc/openocd.texi:6690-6750](), [src/flash/nor/drivers.c:99-106]()

### Image Writing Commands

**flash write_image** - Write an image file to flash:
```
flash write_image [erase] [unlock] <filename> [offset] [type]
```

**flash write_bank** - Write binary file to specific bank:
```
flash write_bank <bank> <filename> [offset]
```

**flash verify_image** - Verify image without writing:
```
flash verify_image <filename> [offset] [type]
```

| Parameter | Purpose |
|-----------|---------|
| `erase` | Auto-erase sectors before writing |
| `unlock` | Auto-unlock protected sectors |
| `filename` | Image file path (ELF, binary, Intel hex, etc.) |
| `offset` | Optional address offset |
| `type` | Optional type override (bin, ihex, elf, s19) |

**Sources:** [src/flash/nor/tcl.c:392-461](), [src/flash/nor/tcl.c:463-513](), [src/flash/nor/tcl.c:850-963]()

### Erase Commands

**flash erase_sector** - Erase specific sectors:
```
flash erase_sector <bank> <first> <last>
```

**flash erase_address** - Erase address range:
```
flash erase_address [pad] [unlock] <address> <length>
```

**flash fillb/fillh/fillw/filld** - Fill with pattern:
```
flash fillw <address> <word> <count>
```

**Sources:** [src/flash/nor/tcl.c:226-285](), [src/flash/nor/tcl.c:287-333](), [src/flash/nor/tcl.c:515-668]()

### Information and Control Commands

**flash info** - Display bank information:
```
flash info <bank> [sectors]
```

**flash probe** - Explicitly probe a flash bank:
```
flash probe <bank>
```

**flash protect** - Set sector protection:
```
flash protect <bank> <first> <last> <on|off>
```

**flash erase_check** - Check if sectors are erased:
```
flash erase_check <bank>
```

**Sources:** [src/flash/nor/tcl.c:58-150](), [src/flash/nor/tcl.c:152-177](), [src/flash/nor/tcl.c:335-390](), [src/flash/nor/tcl.c:179-224]()

---

## Flash Driver Types

OpenOCD includes over 80 flash drivers for different flash types. For detailed coverage of specific driver families and implementation guidance, see [STM32 Flash Driver Family](#5.2) and [Flash Driver Implementation Guide](#5.3).

### CFI (Common Flash Interface) Driver

The CFI driver (`src/flash/nor/cfi.c`) implements the JEDEC CFI specification for parallel NOR flash devices. It auto-detects geometry by querying CFI registers.

**Supported command sets:**
- Intel/Sharp Extended Command Set
- AMD/Fujitsu Standard Command Set
- Intel Performance Code Command Set

**Sources:** [src/flash/nor/Makefile.am:29]()

### Internal Flash Drivers

Many microcontrollers have internal flash requiring specific programming algorithms:

| Driver Family | Chips | Features |
|--------------|-------|----------|
| `stm32f1x` | STM32 F0/F1/F3 | Option bytes, write protection |
| `stm32f2x` | STM32 F2/F4/F7 | Sector-based erase |
| `stm32l4x` | STM32 L4/L5/U5/G0/G4/WB/WL | Dual-bank, TrustZone, async loader |
| `stm32h7x` | STM32 H7 | Dual-bank support |
| `at91sam4` | SAM4 series | Enhanced Embedded Flash Controller (EEFC) |
| `nrf5` | nRF51/nRF52 | Nordic NVMC |
| `kinetis` | Kinetis K/L/V/M series | FTFE/FTFL flash memory module |

**Sources:** [src/flash/nor/Makefile.am:11-88](), [src/flash/nor/drivers.c:18-97]()

### SPI/External Flash Drivers

Drivers for external SPI flash or memory-mapped flash controllers:

- `bl602` - Bouffalo Labs BL602/BL702 using ROM API
- `hpm_xpi` - HPMicro XPI controller with flash algorithm
- `jtagspi` - Generic SPI flash via JTAG
- `stmqspi` - STM32 QUAD/OCTO-SPI controller

**Sources:** [src/flash/nor/bl602.c:1-760](), [src/flash/nor/hpm_xpi.c:1-523]()

---

## Example: BL602 Flash Driver

The BL602 driver demonstrates flash programming using target ROM API functions:

```mermaid
graph TB
    PROBE["bl602_probe()"]
    
    INIT_GPIO["bl602_flash_gpio_init()<br/>Configure SPI pins from eFuse"]
    INIT_FLASH["bl602_flash_init()<br/>Initialize SFlash controller"]
    READ_ID["bl602_flash_read_id()<br/>Read JEDEC ID"]
    MATCH["Match against flash_devices table"]
    SETUP["Setup bank sectors array"]
    
    PROBE --> INIT_GPIO
    INIT_GPIO --> INIT_FLASH
    INIT_FLASH --> READ_ID
    READ_ID --> MATCH
    MATCH --> SETUP
    
    WRITE["bl602_write()"]
    WRITE_ALLOC["Allocate bounce buffer<br/>and sflash_cfg working area"]
    WRITE_LOOP["For each chunk"]
    WRITE_CALL["bl602_call_romapi_func()<br/>romapi_sflash_program"]
    
    WRITE --> WRITE_ALLOC
    WRITE_ALLOC --> WRITE_LOOP
    WRITE_LOOP --> WRITE_CALL
```

**Key Implementation Details:**

1. **ROM API Access** via `bl602_call_romapi_func()`:
   - Reads function pointer from ROM API table
   - Sets up register parameters (a0-a5)
   - Uses trampoline with `ebreak` for return
   
2. **Working Areas**:
   - Bounce buffer for data transfer (size based on available RAM)
   - SFlash configuration structure (`sflash_cfg[84]`)

3. **SFlash Configuration**:
   - Built from flash device properties + defaults
   - Contains command codes, timing, status register definitions
   - Passed to ROM functions for all operations

**Sources:** [src/flash/nor/bl602.c:615-692](), [src/flash/nor/bl602.c:472-542](), [src/flash/nor/bl602.c:117-200]()

---

## Example: HPM XPI Flash Driver

The HPM XPI driver uses a flash algorithm loader approach:

```mermaid
graph TB
    ALGO["Flash Algorithm Binary<br/>hpm_xpi_flash.inc<br/>Compiled RISC-V code"]
    
    LOAD["Load algorithm to working area"]
    
    OPS["Algorithm Operations<br/>FLASH_INIT @ offset<br/>FLASH_GET_INFO @ offset<br/>FLASH_PROGRAM @ offset<br/>FLASH_ERASE @ offset<br/>FLASH_ERASE_CHIP @ offset"]
    
    ALGO --> LOAD
    LOAD --> OPS
    
    WRITE["hpm_xpi_write()"]
    SETUP["Load algorithm<br/>Run FLASH_INIT"]
    LOOP["For each chunk"]
    CALL["target_run_algorithm()<br/>FLASH_PROGRAM entry point"]
    
    WRITE --> SETUP
    SETUP --> LOOP
    LOOP --> CALL
```

**Algorithm Entry Points:**

| Offset | Function | Purpose |
|--------|----------|---------|
| `FLASH_INIT` | `hpm_xpi_init()` | Initialize XPI controller with config |
| `FLASH_GET_INFO` | `hpm_xpi_get_info()` | Return size and sector size |
| `FLASH_PROGRAM` | `hpm_xpi_program()` | Program data to flash |
| `FLASH_ERASE` | `hpm_xpi_erase()` | Erase sector range |
| `FLASH_ERASE_CHIP` | `hpm_xpi_erase_chip()` | Erase entire chip |

**Register Calling Convention:**
- `a0` - Base address / return status
- `a1` - Parameter 1 (e.g., offset, config header)
- `a2` - Parameter 2 (e.g., buffer address, opt0)
- `a3` - Parameter 3 (e.g., length, opt1)
- `a4` - Parameter 4 (e.g., io_base)
- `ra` - Return address

**Sources:** [src/flash/nor/hpm_xpi.c:41-80](), [src/flash/nor/hpm_xpi.c:197-297](), [contrib/loaders/flash/hpmicro/hpm_xpi_flash.h:1-17]()

---

## Image Processing and Gap Handling

### Image Format Support

OpenOCD's `image` subsystem supports multiple file formats through `image_open()`:
- ELF (`.elf`, `.axf`)
- Intel HEX (`.hex`)
- Motorola S-record (`.srec`, `.s19`)
- Binary (`.bin`)
- Builder (for constructing images)

Each format is parsed into sections with base addresses. For more details on image loading and the `image` structure, see [Flash Subsystem Architecture](#5.1).

**Sources:** [src/target/image.h:32-39](), [src/target/image.c:97-120]()

### Section Gap Detection

The `flash_write_check_gap()` function determines whether to create separate write operations:

```mermaid
graph TB
    CHECK["flash_write_check_gap(bank, addr1, addr2)"]
    
    POLICY["Check bank->minimal_write_gap"]
    
    CONTINUOUS["FLASH_WRITE_CONTINUOUS<br/>Never split writes"]
    GAP_SECTOR["FLASH_WRITE_GAP_SECTOR<br/>Split if different sectors"]
    GAP_BYTES["Gap size in bytes<br/>Compare aligned regions"]
    
    DECISION["Gap big enough?"]
    
    CHECK --> POLICY
    POLICY --> CONTINUOUS
    POLICY --> GAP_SECTOR
    POLICY --> GAP_BYTES
    
    DECISION -->|Yes| SPLIT["Split into separate writes"]
    DECISION -->|No| COMBINE["Combine into one write<br/>Fill gap with padding"]
```

**Gap Policy Examples:**

| Policy | Value | Behavior |
|--------|-------|----------|
| Continuous | `FLASH_WRITE_CONTINUOUS` | Never split, always fill gaps |
| Sector-based | `FLASH_WRITE_GAP_SECTOR` | Split if sections in different sectors |
| Byte threshold | e.g., `256` | Split if gap ≥ 256 bytes |

**Sources:** [src/flash/nor/core.c:701-727](), [src/flash/nor/core.c:730-1017]()

---

## Bank Management and Registration

### Bank Registry

Flash banks are maintained in a global linked list, managed by functions like `flash_bank_add()` and `flash_free_all_banks()`.

```mermaid
graph LR
    GLOBAL["flash_banks<br/>(global variable)"]
    
    BANK0["flash_bank #0<br/>name='stm32.flash'<br/>base=0x08000000"]
    
    BANK1["flash_bank #1<br/>name='external_nor'<br/>base=0x60000000"]
    
    BANK2["flash_bank #2<br/>name='...'"]
    
    GLOBAL --> BANK0
    BANK0 -->|next| BANK1
    BANK1 -->|next| BANK2
    BANK2 -->|next| NULL["NULL"]
```

**Sources:** [src/flash/nor/core.c:27-28](), [src/flash/nor/core.c:164-180](), [src/flash/nor/core.c:216-234]()

### Lookup Functions

| Function | Purpose |
|----------|---------|
| `get_flash_bank_by_num()` | Lookup by index, with auto-probe |
| `get_flash_bank_by_num_noprobe()` | Lookup by index, without probe |
| `get_flash_bank_by_name()` | Lookup by name or `driver.instance`, with auto-probe |
| `get_flash_bank_by_name_noprobe()` | Lookup by name, without probe |
| `get_flash_bank_by_addr()` | Find bank containing address, with auto-probe |
| `flash_bank_list()` | Return head of linked list |

**Name Matching Examples:**
- `"stm32.flash"` - Exact match on bank name
- `"stm32l4x"` - First bank with driver name `stm32l4x`
- `"stm32l4x.1"` - Second bank with driver name `stm32l4x`

**Sources:** [src/flash/nor/core.c:188-331](), [src/flash/nor/imp.h:22-27]()

---

## Protection and Erase Check

### Protection Blocks

Some flash devices have protection granularity different from erase sectors:

```mermaid
graph TB
    BANK["flash_bank"]
    
    SECTORS["Erase Sectors<br/>sectors array<br/>e.g., 256 x 4KB"]
    PROT["Protection Blocks<br/>prot_blocks array<br/>e.g., 8 x 128KB"]
    
    BANK --> SECTORS
    BANK --> PROT
    
    ERASE["flash erase_sector<br/>Operates on sectors"]
    PROTECT["flash protect<br/>Operates on prot_blocks"]
    
    SECTORS --> ERASE
    PROT --> PROTECT
```

If `bank->prot_blocks` is NULL, protection operations fall back to sectors.

### Blank Check Methods

The `erase_check` operation determines sector erasure status:

1. **Fast path** - `target_blank_check_memory()` with CRC/hash
2. **Slow fallback** - `default_flash_mem_blank_check()` reads entire sector

**Sources:** [src/flash/nor/core.c:333-431]()

---

## Working Area Usage

Flash drivers typically need working areas for:

1. **Algorithm code** - Flash programming algorithm binary
2. **Data buffers** - Bounce buffers for data transfer
3. **Configuration** - Device configuration structures
4. **Scratch space** - Status variables, return values

```mermaid
graph TB
    TARGET["Target RAM"]
    
    ALGO["Algorithm Working Area<br/>e.g., 2KB for flash loader code"]
    DATA["Data Working Area<br/>e.g., 4KB bounce buffer<br/>Size limited by available RAM"]
    CFG["Config Working Area<br/>e.g., 84 bytes SFlash config"]
    
    TARGET --> ALGO
    TARGET --> DATA
    TARGET --> CFG
    
    ALLOC["target_alloc_working_area()"]
    FREE["target_free_working_area()"]
    
    ALLOC --> ALGO
    ALLOC --> DATA
    ALLOC --> CFG
    
    ALGO --> FREE
    DATA --> FREE
    CFG --> FREE
```

**Best Practices:**
- Allocate working areas before operations
- Free immediately after use to maximize availability
- Handle allocation failures gracefully (fall back to slower methods)
- Use `target_get_working_area_avail()` to check available space

**Sources:** [src/flash/nor/bl602.c:202-226](), [src/flash/nor/hpm_xpi.c:234-249]()

---

## Driver State and Probing

### Probe Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unprobed: flash bank command
    Unprobed --> Probing: probe / auto_probe
    Probing --> Probed: Success
    Probing --> Unprobed: Failure
    Probed --> Unprobed: flash probe (force re-probe)
    
    note right of Probed
        bank->size set
        bank->sectors allocated
        bank->num_sectors set
        driver_priv populated
    end note
```

**probe vs. auto_probe:**
- `probe` - Called explicitly by `flash probe` command, always runs
- `auto_probe` - Called implicitly by operations, typically checks if already probed

**Typical auto_probe pattern:**
```c
static int example_auto_probe(struct flash_bank *bank)
{
    struct example_priv *priv = bank->driver_priv;
    if (priv->probed)
        return ERROR_OK;
    return example_probe(bank);
}
```

**Sources:** [src/flash/nor/bl602.c:694-702](), [src/flash/nor/hpm_xpi.c:189-195]()

---

## Error Handling and Status

### Return Codes

Flash operations return standard OpenOCD error codes:

| Code | Meaning |
|------|---------|
| `ERROR_OK` | Operation succeeded |
| `ERROR_FAIL` | Generic failure |
| `ERROR_TARGET_NOT_HALTED` | Target must be halted |
| `ERROR_FLASH_BANK_INVALID` | Invalid bank parameter |
| `ERROR_FLASH_OPERATION_FAILED` | Flash operation reported failure |
| `ERROR_FLASH_DST_BREAKS_ALIGNMENT` | Address/range violates alignment |
| `ERROR_FLASH_OPER_UNSUPPORTED` | Operation not supported by driver |
| `ERROR_TARGET_RESOURCE_NOT_AVAILABLE` | Working area unavailable |

### Dirty State Management

The `flash_set_dirty()` function invalidates cached erase status after operations that may change flash state (writes, erases, target resets):

```c
void flash_set_dirty(void)
{
    struct flash_bank *c;
    for (c = flash_bank_list(); c; c = c->next) {
        for (unsigned int i = 0; i < c->num_sectors; i++)
            c->sectors[i].is_erased = -1;  // Unknown
    }
}
```

**Called after:**
- Flash write operations
- Flash erase operations  
- Target reset or resume

**Sources:** [src/flash/nor/tcl.c:1166-1180](), [src/flash/nor/core.h:177-179]()

---

## NAND Flash Support

OpenOCD also provides support for NAND flash devices, distinct from the NOR flash subsystem. NAND flash typically uses a different command set and block management due to its architecture, including handling bad blocks and out-of-band (OOB) data.

### struct nand_device

The `nand_device` structure represents a NAND flash chip:

```mermaid
graph LR
    NAND_DEV["struct nand_device"]
    NAND_DEV --> NAME["name: const char*"]
    NAND_DEV --> TARGET["target: struct target*"]
    NAND_DEV --> CONTROLLER["controller: struct nand_flash_controller*"]
    NAND_DEV --> MANUFACTURER["manufacturer: struct nand_manufacturer*"]
    NAND_DEV --> DEVICE_INFO["device: struct nand_info*"]
    NAND_DEV --> GEOMETRY["Geometry<br/>bus_width: int<br/>address_cycles: int<br/>page_size: int<br/>erase_size: int<br/>num_blocks: int"]
    NAND_DEV --> BLOCKS["blocks: struct nand_block*<br/>Array of NAND blocks"]
    NAND_DEV --> NEXT["next: struct nand_device*"]
```

**Key Fields:**
- `page_size` - Size of a programmable page.
- `erase_size` - Size of an erasable block.
- `num_blocks` - Total number of blocks on the device.
- `blocks` - An array of `nand_block` structures, each describing a block's offset, size, and status (erased, bad).

**Sources:** [src/flash/nand/core.h:47-62]()

### NAND Commands

The Tcl interface for NAND flash includes commands for listing, probing, erasing, and writing.

**nand list** - Lists all configured NAND devices.
```
nand list
```

**nand info** - Displays detailed information about a specific NAND device or a range of its blocks.
```
nand info <device_num> [first_block] [last_block]
```

**nand probe** - Explicitly probes a NAND device to identify its properties.
```
nand probe <device_num>
```

**nand erase** - Erases a specified range of blocks or the entire device.
```
nand erase <device_num> [offset] [length]
```

**nand write** - Writes data from a file to a NAND device.
```
nand write <device_num> <filename> [offset] [length] [oob_format]
```

**Sources:** [src/flash/nand/tcl.c:20-43](), [src/flash/nand/tcl.c:45-123](), [src/flash/nand/tcl.c:125-142](), [src/flash/nand/tcl.c:144-186](), [src/flash/nand/tcl.c:230-257]()

### NAND Block Management

NAND flash devices require careful management of bad blocks. The `nand_block` structure tracks the `is_erased` and `is_bad` status for each block. The `nand_build_bbt()` function (called by `nand check_bad_blocks`) is responsible for building a Bad Block Table (BBT) by scanning the device.

**Sources:** [src/flash/nand/core.h:21-33](), [src/flash/nand/core.c:17-18](), [src/flash/nand/tcl.c:221-225]()

---

