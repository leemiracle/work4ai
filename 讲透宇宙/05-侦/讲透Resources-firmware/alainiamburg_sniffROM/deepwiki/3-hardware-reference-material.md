<!-- source: DeepWiki mcp.deepwiki.com · repo alainiamburg/sniffROM · page 3 Hardware Reference Material · fetched 2026-11-16 -->

# Hardware Reference Material

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPI/commands.xlsx](SPI/commands.xlsx)
- [SPI/datasheets/EN25Q32B.pdf](SPI/datasheets/EN25Q32B.pdf)

</details>



This parent page provides a high-level overview of the vendor datasheets, reference manuals, and opcode ledger spreadsheets bundled with `sniffROM`. These hardware references form the empirical foundation for the protocol decoders, command translation tables, and address-translation routines implemented in the codebase. 

For deep technical dives into specific protocols, instruction sets, and memory layouts, refer to the child pages:
- [SPI Flash Datasheets](#3.1)
- [SPI Command Spreadsheet](#3.2)
- [I2C EEPROM/FRAM Reference (FM24C32A)](#3.3)

---

## 3.1. SPI Flash Datasheets

The codebase bundles a reference collection of manufacturer datasheets under `SPI/datasheets/`, covering major SPI NOR flash families including Macronix (`MX25L3206E`, `MX25L6445E`, `MX25L25635F`), Eon (`EN25Q32B`), Spansion/Cypress (`S25FL064P`, `S25FL127S`, `S25FL128P`), and Winbond (`W25Q64CV`, `W25Q64FW`). 

These documents define the baseline hardware specifications utilized by `sniffROM` decoders:
- **Shared Pinout & Bus Topologies:** Standard SPI signals (`CS#`, `CLK`, `SI/IO0`, `SO/IO1`, `WP#/IO2`, `HOLD#/IO3`) mapped during Saleae Logic CSV export analysis.
- **Instruction Set Architecture:** Standard, Dual, and Quad I/O opcodes for read, write, erase, and identification commands.
- **Status Register Layouts:** Bit definitions for Write Enable Latch (`WEL`), Write In Progress / Busy (`WIP`/`BUSY`), Block Protection (`BP0-BP2`), and Top/Bottom protect bits.

For detailed register structures, timing parameters, and command state machines, see [SPI Flash Datasheets](#3.1).

Sources: `SPI/datasheets/EN25Q32B.pdf:1-44`

---

## 3.2. SPI Command Spreadsheet

The master opcode ledger is maintained in `SPI/commands.xlsx`. This spreadsheet serves as the canonical reference mapping raw hex opcodes to human-readable command names, address length requirements, dummy cycles, and vendor-specific extensions.

During initialization, tabular data from `SPI/commands.xlsx` informs the structure of runtime python dictionaries such as `spi_commands` and chip vendor identification tables (`chip_vendors`).

```mermaid
graph TD
    sub5["Code Entity Space"]
    ExcelFile["SPI/commands.xlsx"] --> PythonParser["sniffROM.py Parser"]
    PythonParser --> DictSpiCommands["spi_commands Dict"]
    PythonParser --> TableChipVendors["chip_vendors Table"]
    
    style ExcelFile fill:none,stroke:#000,stroke-width:1px
    style PythonParser fill:none,stroke:#000,stroke-width:1px
    style DictSpiCommands fill:none,stroke:#000,stroke-width:1px
    style TableChipVendors fill:none,stroke:#000,stroke-width:1px
```
*Figure 3.1: Mapping of the master spreadsheet to runtime decoder data structures.*

For a granular breakdown of opcode columns, JEDEC ID parsing rows, and python mapping logic, see [SPI Command Spreadsheet](#3.2).

Sources: `SPI/commands.xlsx:1-25`

---

## 3.3. I2C EEPROM/FRAM Reference (FM24C32A)

For non-SPI peripherals, `sniffROM` supports 2-wire serial interfaces exemplified by the Ramtron/Cypress `FM24C32A` 32-Kb FRAM. The hardware reference documentation establishes the protocol rules for I2C transaction decoding:
- **Slave Addressing:** 7-bit device addressing with explicit Read/Write bit differentiation.
- **Memory Addressing:** Two-byte (16-bit) high/low address pointer sequences preceding data payloads.
- **Transaction Types:** Distinction between Byte Write, Page Write, Current Address Read, Random Read, and Sequential Read operations.

```mermaid
graph TD
    sub6["Hardware to Decoder Space"]
    FM24C32Ref["FM24C32A Datasheet"] --> ProtocolRules["I2C Protocol Rules"]
    ProtocolRules --> DecoderLogic["I2C Transaction Decoder"]
    DecoderLogic --> MemoryBuffer["flash_image / mapping_image"]

    style FM24C32Ref fill:none,stroke:#000,stroke-width:1px
    style ProtocolRules fill:none,stroke:#000,stroke-width:1px
    style DecoderLogic fill:none,stroke:#000,stroke-width:1px
    style MemoryBuffer fill:none,stroke:#000,stroke-width:1px
```
*Figure 3.2: Translation flow from FM24C32A hardware specs to reconstruction buffers.*

For complete waveform diagrams, ACK/NAK handling nuances, and register mapping logic, see [I2C EEPROM/FRAM Reference (FM24C32A)](#3.3).

Sources: `SPI/commands.xlsx:1-1`

---

