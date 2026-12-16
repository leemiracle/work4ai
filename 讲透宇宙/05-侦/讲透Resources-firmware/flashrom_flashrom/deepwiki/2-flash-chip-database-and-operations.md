<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 2 Flash Chip Database and Operations · fetched 2026-11-16 -->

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

