<!-- source: DeepWiki mcp.deepwiki.com · repo alainiamburg/sniffROM · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sniffROM.py](sniffROM.py)

</details>



`sniffROM` is a passive data capture and reconnaissance tool designed to process Saleae logic analyzer CSV exports for SPI and I2C flash memory chips [README.md:9-13]. It reconstructs physical flash memory contents from sniffed bus transactions, tracks memory addresses, and generates visual memory maps and timing plots [README.md:14-17]. 

The tool serves as a bridge between low-level logic analyzer captures and high-level file system or firmware reconstruction, supporting over a dozen SPI flash command variants across major semiconductor manufacturers such as Winbond, Macronix, Spansion, and GigaDevice [README.md:17-27].

## Architecture at a Glance

The codebase centers around `sniffROM.py`, which implements a sequential processing pipeline: streaming CSV rows, handling protocol state machines, decoding opcodes via `spi_commands`, reconstructing memory buffers, and outputting binary dumps or visualizations [sniffROM.py:1-102].

```mermaid
graph TD
    A["Saleae CSV Export"] -->|Stream Rows| B["sniffROM.py"]
    B -->|Parse Packets| C["Packet State Machine"]
    C -->|Lookup Opcodes| D["spi_commands"]
    D -->|Populate Buffers| E["flash_image / mapping_image"]
    E -->|Export & Plot| F["Binary Output & Matplotlib Visuals"]

    subgraph "Code Entities"
        B
        C
        D
        E
    end
```
*Sources: [README.md:9-33](), [sniffROM.py:1-102]()*

---

## Getting Started & CLI Usage

`sniffROM` is invoked via the command line, accepting a Saleae Logic SPI or I2C analyzer export file (`.csv`) as its primary argument [README.md:30-40]. Optional flags allow operators to configure address lengths (`--addrlen`), byte endianness (`--endian`), read/write filtering (`--filter`), output file naming (`-o`), summary metrics (`--summary`), visual data maps (`--data-map`), and timing plots (`--timing-plot`) [README.md:30-52]. Python dependencies include `matplotlib` and `numpy`.

For comprehensive installation instructions, environment setup, and a complete breakdown of every command-line flag, see [Getting Started & CLI Usage](#1.1).

*Sources: [README.md:30-52](), [sniffROM.py:1-6]()*

---

## Input CSV Formats

The tool expects specific column layouts depending on whether the captured protocol is SPI or I2C [sniffROM.py:8-19]. For SPI analyzer exports, the required headers are `Time [s],Packet ID,MOSI,MISO` [sniffROM.py:10-12]. For I2C analyzer exports, the expected headers are `Time [s],Packet ID,Address,Data,Read/Write,ACK/NAK` [sniffROM.py:14-18]. 

*Note:* Saleae Logic version 2 introduces limitations where packet IDs may fail to export correctly or drop transaction states [README.md:1-6]. Consequently, `sniffROM` is primarily tailored for data exported from Logic version 1.x [README.md:1].

For detailed specifications on packet ID transitions, protocol-specific CSV layouts, and known Logic 2 quirks, see [Input CSV Formats](#1.2).

*Sources: [README.md:1-7](), [sniffROM.py:8-19]()*

---

## License (GPLv3)

`sniffROM` is distributed under the terms of the GNU General Public License v3 (GPLv3). This license ensures that derivative works remain open source and that modifications to the codebase are shared under the same terms.

For a complete summary of the license text and conditions regarding software distribution and reuse, see [License (GPLv3)](#1.3).

*Sources: [README.md:9-28]()*

---

