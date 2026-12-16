<!-- source: DeepWiki mcp.deepwiki.com · repo alainiamburg/sniffROM · page 2 Core Implementation: sniffROM.py · fetched 2026-11-16 -->

# Core Implementation: sniffROM.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This page provides a high-level overview of `sniffROM.py`, the core single-script pipeline responsible for parsing Saleae Logic CSV analyzer exports, decoding SPI and I2C protocol traffic, reconstructing memory contents into virtual flash/EEPROM images, and exporting binaries or visual analyses. 

For detailed technical breakdowns of individual pipeline stages, refer to the respective child pages linked throughout this document.

---

## Pipeline Architecture Overview

The `sniffROM.py` script executes a sequential, multi-stage processing pipeline that transforms raw logic analyzer CSV captures into structured memory maps and reconstructed binary files. 

```mermaid
graph TD
    A["Raw CSV Export"] --> B["Parser & State Machine sniffROM.py"]
    B --> C{"Protocol Type"}
    C -->|SPI| D["SPI Command Decoder spi_commands"]
    C -->|I2C| E["I2C Transaction Decoder"]
    D --> F["Memory Reconstruction flash_image"]
    E --> F
    F --> G["Binary Export & Visualization"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
```
*Figure 1: High-level pipeline architecture mapping capture files to reconstruction buffers.*

Sources: `sniffROM.py:1-102`

---

## 2.1. CSV Parsing & Packet State Machine

The initial phase of the pipeline ingests Saleae Logic analyzer exports for SPI and I2C protocols [sniffROM.py:8-19](). The parser streams input rows sequentially, monitoring `Packet ID` transitions to track transaction boundaries and reset internal protocol states. It automatically identifies whether the input capture contains SPI columns (`Time [s],Packet ID,MOSI,MISO`) [sniffROM.py:10-12]() or I2C columns (`Time [s],Packet ID,Address,Data,Read/Write,ACK/NAK`) [sniffROM.py:14-18]().

For details, see [CSV Parsing & Packet State Machine](#2.1).

Sources: `sniffROM.py:8-19`

---

## 2.2. SPI Command Decoding

Once a packet stream is recognized as SPI, opcode processing relies on the global `spi_commands` dictionary [sniffROM.py:42-102]() which catalogs instructions (such as `0x03` Read Data, `0x02` Page Program, and status register reads/writes) along with their read/write directions. Helper utilities handle multi-byte address reconstruction (`bytes_to_addr()`), endianness configuration, 4-byte address mode switches (`0xB7`/`0xE9`), Dual/Quad I/O parsing, and manufacturer identification via `chip_vendors` lookup [sniffROM.py:28-39]().

For details, see [SPI Command Decoding](#2.2).

Sources: `sniffROM.py:21-102`

---

## 2.3. I2C Transaction Decoding

For I2C captures, the decoder monitors slave addresses, data bytes, and acknowledgment bits (`ACK`/`NAK`) [sniffROM.py:14-18](). Transactions are segregated into read and write operations, properly pairing write address setup phases with subsequent read or write data transfers, including support for two-byte memory addressing commonly found in larger EEPROMs and FRAM devices.

For details, see [I2C Transaction Decoding](#2.3).

Sources: `sniffROM.py:14-19`

---

## 2.4. Flash Image Reconstruction & Output

Decoded memory transactions populate internal memory buffers (`flash_image`, `flash_image_fromWrites`, and `mapping_image`). Constants such as `FLASH_PADDED_SIZE` (defaulting to 40MB) [sniffROM.py:21]() and `FLASH_FILL_BYTE` (`0x23`) [sniffROM.py:22]() govern buffer initialization before highest-byte truncation and binary export or `hex_dump()` generation.

```mermaid
graph LR
    A["Decoded Transactions"] --> B["flash_image Buffer"]
    B --> C["FLASH_PADDED_SIZE Allocation"]
    C --> D["Highest-Byte Truncation"]
    D --> E["Binary Export & hex_dump()"]

    sub6["Buffer Management"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Memory buffer reconstruction and sizing flow.*

For details, see [Flash Image Reconstruction & Output](#2.4).

Sources: `sniffROM.py:21-27`

---

## 2.5. Visualization: Data Map and Timing Plot

Using `matplotlib` [sniffROM.py:2-6](), `sniffROM.py` generates visual diagnostics. This includes a coverage grid colormap distinguishing unaccessed, read, written, and read-write memory regions, an address-vs-time access plot, and comprehensive `--summary` statistics reporting total bytes read, written, and coverage ratios.

For details, see [Visualization: Data Map and Timing Plot](#2.5).

Sources: `sniffROM.py:1-7`

---

