<!-- source: DeepWiki mcp.deepwiki.com · repo alainiamburg/sniffROM · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [I2C/datasheets/FM24C32A_ds_eng.pdf](I2C/datasheets/FM24C32A_ds_eng.pdf)
- [README.md](README.md)
- [SPI/datasheets/MX25L3206E.pdf](SPI/datasheets/MX25L3206E.pdf)
- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This wiki page provides a comprehensive technical glossary of protocol signals, command opcodes, status register flags, architectural parameters, and visualization features utilized across the `sniffROM` codebase. Each entry details its theoretical definition, role in serial flash or I²C communication, and exact code pointers (`[path/to/file:startLine-endLine]()`) where it is parsed, configured, or processed.

---

## 1. Bus Signals & Transaction Identifiers

### MOSI / MISO
* **Definition**: Master Out Slave In (MOSI) and Master In Slave Out (MISO) are the foundational serial data lines in SPI communication. In `sniffROM`, they form the primary columns parsed from Saleae Logic SPI analyzer exports.
* **Code Pointer**: `[sniffROM.py:11-12]()`

### Packet ID (`packet_id`)
* **Definition**: An integer identifier assigned by Saleae protocol analyzers to group related bus transitions into discrete logical transactions. `sniffROM` tracks `packet_id` shifts to reset internal command parsing state machines and segment streams.
* **Code Pointer**: `[sniffROM.py:11-18]()`

### ACK / NAK
* **Definition**: Acknowledge (ACK) and No-Acknowledge (NAK) bits present in I²C protocol analyzer exports, denoting whether a slave device successfully received a byte on the bus.
* **Code Pointer**: `[sniffROM.py:15-18]()`

### Dual I/O & Quad I/O
* **Definition**: Advanced SPI transfer modes where data is transmitted or received using 2 or 4 data pins simultaneously (multiplexing command, address, and data bits). `sniffROM` includes dedicated opcode mappings for Dual I/O read operations (`0x3B`, `0x3C`) and Quad I/O page programming (`0x32`, `0x34`, `0x38`, `0x3E`).
* **Code Pointer**: `[sniffROM.py:74-85]()`

---

## 2. SPI Flash Commands & Opcode Definitions

### WREN (Write Enable - `0x06`)
* **Definition**: A mandatory SPI command sent prior to any write, program, or erase operation to set the Write Enable Latch (WEL) bit in the status register.
* **Code Pointer**: `[sniffROM.py:50-50]()`

### Page Program (`0x02`, `0x12`, etc.)
* **Definition**: A write command that programs up to 256 bytes of data into a memory page starting at a specified address. `sniffROM` decodes page program instructions to reconstruct binary flash images from write streams.
* **Code Pointer**: `[sniffROM.py:46-46]()`, `[sniffROM.py:55-55]()`

### Sector, Block, and Chip Erase (`0x20`, `0x52`, `0x60`, etc.)
* **Definition**: Erase instructions that clear memory arrays to `0xFF`. Sector Erase typically targets 4KB blocks (`0x20`), Block Erase targets 32KB/64KB blocks (`0x52`), and Chip Erase (`0x60`) wipes the entire memory array.
* **Code Pointer**: `[sniffROM.py:63-63]`, `[sniffROM.py:96-96]`, `[sniffROM.py:99-99]()`

---

## 3. Status Registers & Flag Bits

### WIP / BUSY Bit
* **Definition**: The Write In Progress (or BUSY) bit is bit 0 of Status Register 1 (`SR1`). When set to `1`, it indicates that the flash chip is currently executing an internal erase or program cycle.
* **Code Pointer**: `[sniffROM.py:49-49]()`

### WEL (Write Enable Latch)
* **Definition**: Bit 1 of Status Register 1 (`SR1`). It indicates whether the device is currently receptive to program and erase operations.
* **Code Pointer**: `[sniffROM.py:49-49]()`

### BP0-2, SEC, TB, SRP0
* **Definition**: Configuration bits inside Status Register 1 (`SR1`) controlling block protection ranges (BP0-2), sector protection granularity (SEC), top/bottom memory protection architecture (TB), and status register hardware protection (SRP0).
* **Code Pointer**: `[sniffROM.py:45-49]()`

### JEDEC ID
* **Definition**: A standard 3-byte manufacturer and device identification code retrieved using command `0x9F`, used to identify chip vendors and memory capacities.
* **Code Pointer**: `[sniffROM.py:28-39]()`

---

## 4. Storage Technologies & Configuration Parameters

### FRAM (Ferroelectric RAM)
* **Definition**: Non-volatile memory technology accessed via the I²C protocol (such as the FM24C32A reference IC). Unlike flash memory, FRAM permits byte-level writes without prior block erasure.
* **Code Pointer**: `[I2C/datasheets/FM24C32A_ds_eng.pdf:1-47]()`

### `addrlen`
* **Definition**: Configuration parameter defining the length of SPI memory addresses in bytes (typically 3 bytes for standard chips, or 4 bytes for chips exceeding 16MB). Controlled via the CLI flag.
* **Code Pointer**: `[README.md:44-44]`, `[sniffROM.py:1-52]()`

### Endianness (`--endian`)
* **Definition**: Specifies whether multi-byte SPI addresses and data fields are interpreted as Most Significant Byte first (`msb`) or Least Significant Byte first (`lsb`).
* **Code Pointer**: `[README.md:45-45]`, `[sniffROM.py:45-45]()`

### `FLASH_FILL_BYTE`
* **Definition**: The default filler byte value (`0x23`) written into unaccessed regions of the reconstructed virtual flash memory buffer before binary image generation or data map rendering.
* **Code Pointer**: `[sniffROM.py:22-22]()`

---

## 5. Visualization & Analysis Metrics

### Data Map (`--data-map`)
* **Definition**: A matplotlib-based visual grid colormap that plots the access state (unaccessed, read, write, or read-write) across the entire reconstructed address space.
* **Code Pointer**: `[README.md:49-49]`, `[sniffROM.py:2-6]()`

### Timing Plot (`--timing-plot`)
* **Definition**: A scatter/line timing analysis plot generated via matplotlib that correlates memory addresses against capture timestamps to illustrate chronological device read/write behavior.
* **Code Pointer**: `[README.md:50-50]`, `[sniffROM.py:2-6]()`

---

## Architecture & Data Flow Diagrams

### Diagram: Packet Processing and Command Dispatch

```mermaid
graph TD
    A["Saleae Logic Export (.csv)"] -->|Stream Rows| B["CSV Parser"]
    B -->|Check packet_id| C{"Packet Transition?"}
    C -->|Yes| D["Reset State Machine"]
    C -->|No| E["Extract MOSI / MISO / ACK"]
    E -->|Lookup Opcode| F["spi_commands Dict"]
    F -->|Decode Address & Data| G["Flash Reconstruction Buffer"]
    G -->|Output Options| H["--data-map / --timing-plot / output.bin"]

    subcode1["Sources: sniffROM.py:11-18, sniffROM.py:42-102"]
```
Sources: `[sniffROM.py:11-18]`, `[sniffROM.py:42-102]()`

### Diagram: CLI Configuration Mapping to Decoder State

```mermaid
graph LR
    CLI["CLI Arguments"] -->|"--addrlen"| AL["Address Length Parser"]
    CLI -->|"--endian"| EN["Endianness Handler"]
    CLI -->|"--filter"| FL["Read/Write Filter"]
    CLI -->|"-o"| OUT["Output Binary File"]
    
    AL --> DEC["Decoder Engine"]
    EN --> DEC
    FL --> DEC
    DEC --> FB["FLASH_FILL_BYTE / FLASH_PADDED_SIZE"]
    FB --> IMG["Reconstructed Image Buffer"]
    IMG --> OUT

    subcode2["Sources: README.md:44-47, sniffROM.py:21-26"]
```
Sources: `[README.md:44-47]`, `[sniffROM.py:21-26]()`