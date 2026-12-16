# Page: Overview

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

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This page covers the foundational steps required to set up, configure, and execute `sniffROM`. It details the environment prerequisites, Python dependencies (`matplotlib`), the Saleae Logic 1.x export workflow (along with known limitations regarding Logic 2), and a comprehensive breakdown of every command-line interface (CLI) flag supported by the script (`--addrlen`, `--endian`, `--filter`, `-o`, `--summary`, `--data-map`, `--timing-plot`, and `-v`).

Sources: `README.md:1-53`, `sniffROM.py:1-7`

---

## Installation & Dependencies

`sniffROM` is implemented as a single-script Python utility designed to parse exported CSV captures from digital logic analyzers. It relies on standard library modules (`argparse`, `csv`, `sys`) [README.md:30-33, sniffROM.py:1] alongside third-party plotting libraries for visualization (`matplotlib`) [sniffROM.py:2-6].

### Prerequisites
* Python 3.x
* `matplotlib` package for generating visual data maps and timing plots (`sniffROM.py:5`).

To install the required plotting library via pip:
```bash
pip install matplotlib
```

Sources: `README.md:9-52`, `sniffROM.py:1-6`

---

## Saleae Logic Export Workflow

`sniffROM` requires a comma-separated values (`.csv`) export file generated by a low-level SPI or I²C analyzer in Saleae Logic. 

```
+-----------------------------------+     +-----------------------------------+
| Saleae Logic 1.x Analyzer Export  | --> | sniffROM.py CLI Input (.csv)      |
+-----------------------------------+     +-----------------------------------+
```

Sources: `README.md:1-6`, `sniffROM.py:8-19`

### Critical Version Constraint: Logic 1.x vs. Logic 2
> **NOTE:** Saleae Logic version 2 breaks the built-in SPI analyzer export feature (`README.md:1-6`). Packet IDs consistently resolve to `0` or drop transaction data entirely (`README.md:5-6`). Consequently, `sniffROM` natively expects exports generated from **Saleae Logic version 1.x** (`README.md:1`).

### Expected CSV Layouts
The script inspects the header row or stream structure to process captures:
* **SPI Format:** `Time [s],Packet ID,MOSI,MISO` [sniffROM.py:10-12]
* **I²C Format:** `Time [s],Packet ID,Address,Data,Read/Write,ACK/NAK` [sniffROM.py:14-18]

Sources: `README.md:1-7`, `sniffROM.py:8-19`

---

## CLI Flag Reference

The script is invoked from the command line, taking a mandatory `.csv` capture file and an array of optional flags that govern address decoding, filtering, and visualization [README.md:30-52].

```
+--------------------------------------------------------------------------------------------------+
| CLI Execution: python sniffROM.py [flags] input_file                                            |
+--------------------------------------------------------------------------------------------------+
        |                                       |                                       |
        v                                       v                                       v
[Parsing & Configuration]               [Filtering & Output]                    [Visualization]
- --addrlen [sniffROM.py:44]            - --filter [sniffROM.py:46]             - --data-map [sniffROM.py:49]
- --endian [sniffROM.py:45]             - -o [sniffROM.py:47]                   - --timing-plot [sniffROM.py:50]
                                        - --summary [sniffROM.py:48]            - -v [sniffROM.py:51]
```

Sources: `README.md:30-52`, `sniffROM.py:1-7`

### Comprehensive Flag Table

| Flag | Argument | Default | Description |
| :--- | :--- | :--- | :--- |
| `input_file` | *Path* | (Mandatory) | The Saleae Logic SPI or I²C Analyzer Export File (`.csv`) [README.md:40]. |
| `-h`, `--help` | None | None | Displays the help message containing usage information and exits [README.md:43]. |
| `--addrlen` | `{2,3,4}` | `3` | Sets the length of the SPI memory address in bytes [README.md:44]. |
| `--endian` | `{msb,lsb}` | `msb` | Sets the endianness of the SPI memory bytes [README.md:45]. |
| `--filter` | `{r,w}` | Both | Analyzes only Read (`r`) or Write (`w`) commands [README.md:46]. |
| `-o` | *Filename* | `output.bin` | Specifies the target output filename for the reconstructed flash image binary [README.md:47]. |
| `--summary` | None | False | Prints a summary report of sniffed commands and capture metadata [README.md:48]. |
| `--data-map` | None | False | Launches a `matplotlib` window displaying a visual coverage map of the flash memory [README.md:49]. |
| `--timing-plot` | None | False | Launches a `matplotlib` window showing timing analysis of memory operations [README.md:50]. |
| `-v` | None (Stackable) | Level 0 | Increases logging verbosity up to `-vvv` [README.md:51]. |

Sources: `README.md:30-52`, `sniffROM.py:1-7`

---

## Architectural Command Mapping

The following diagram illustrates how command-line arguments map directly to internal parser configuration parameters inside `sniffROM.py`.

```mermaid
graph TD
    A["CLI Command Input"] --> B["argparse Parser Execution"]
    B --> C["input_file Argument"]
    B --> D["--addrlen Option"]
    B --> E["--endian Option"]
    B --> F["--filter Option"]
    B --> G["-o Output Option"]
    B --> H["Visual Flags --data-map & --timing-plot"]
    
    C --> I["csv.reader Stream Processing"]
    D --> J["bytes_to_addr Address Calculation"]
    E --> K["Endianness Byte Ordering Routine"]
    F --> L["Command Read/Write Segregation"]
    G --> M["Binary Image File Writer"]
    H --> N["matplotlib.pyplot Visualization Window"]

    subcode1["sniffROM.py CLI Processing Pipeline"]
```

Sources: `README.md:30-52`, `sniffROM.py:1-7`

---

# Page: Input CSV Formats

# Input CSV Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope
This page details the expected input data formats consumed by `sniffROM`. Specifically, it outlines the column layouts, data representations, packet identifier semantics, and protocol header structures for both SPI and I2C exports generated by Saleae Logic analyzers. Additionally, it documents known constraints regarding Saleae Logic 2 export limitations that impact compatibility [README.md:1-6](), [sniffROM.py:8-19]().

Sources: `README.md:1-6](), `sniffROM.py:8-19`()

---

## SPI CSV Export Layout
The SPI analyzer export format expected by the parser comprises a four-column CSV structure [sniffROM.py:10-13]():
1. `Time [s]` — Timestamp of the sample relative to the start of the capture.
2. `Packet ID` — Numeric identifier grouping associated clock and data transactions into discrete logical packets.
3. `MOSI` — Master-Out-Slave-In data byte represented in hexadecimal format (e.g., `0x05`).
4. `MISO` — Master-In-Slave-Out data byte represented in hexadecimal format (e.g., `0xFF`).

### SPI Sample Row Example
```csv
Time [s],Packet ID,MOSI,MISO
0.21347662,0,0x05,0xFF
```

Title: SPI CSV Parsing Architecture
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["SPIAnalyzerExport"] --> B["MOSIByteBuffer"]
        A --> C["MISOByteBuffer"]
    end
    subgraph CodeSpace["Code Entity Space"]
        D["sniffROM.py:10-13"] --> E["csv.reader"]
        E --> F["packet_id"]
    end
    A --- D
```
Sources: `sniffROM.py:8-13`()

---

## I2C CSV Export Layout
The I2C analyzer export format utilizes a six-column CSV structure to capture address frames, data payloads, read/write directions, and acknowledgement states [sniffROM.py:14-19]():
1. `Time [s]` — Timestamp of the transaction frame.
2. `Packet ID` — Logical grouping identifier for the transaction.
3. `Address` — Target slave address in hexadecimal format (e.g., `0xA0`).
4. `Data` — Transferred data byte in hexadecimal format (e.g., `0x00`, `0x7A`).
5. `Read/Write` — Direction indicator string (`Read` or `Write`).
6. `ACK/NAK` — Bus acknowledgement status (`ACK` or `NAK`).

### I2C Sample Row Example
```csv
Time [s],Packet ID,Address,Data,Read/Write,ACK/NAK
46.089097500000001,0,0xA0,0x00,Write,ACK
46.089121259999999,0,0xA0,0x7A,Write,ACK
46.089176700000003,1,0xA1,0xA5,Read,ACK
```

Title: I2C Transaction Data Flow
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        G["I2CFrameExport"] --> H["SlaveAddressMapping"]
        G --> I["AcknowledgeTracking"]
    end
    subgraph CodeSpace["Code Entity Space"]
        J["sniffROM.py:14-19"] --> K["csv.reader"]
        J --> L["Read/Write"]
    end
    G --- J
```
Sources: `sniffROM.py:14-19`()

---

## Packet IDs and State Transitions
The `Packet ID` column functions as the primary delimiter for grouping sequential byte operations into atomic instruction chains. When processing streams from `input_file`, parser loops monitor changes in the `Packet ID` field to handle transaction boundaries, reset internal state machines, and flush collected byte arrays into address decoders [sniffROM.py:8-19]().

Sources: `sniffROM.py:8-19`()

---

## Saleae Logic 2 Export Limitations
Current releases of Saleae Logic version 2 introduce regressions that break the built-in SPI and I2C analyzer export features required by `sniffROM` [README.md:1-6](). 

Known limitations in Logic 2 exports include:
* Low-level analyzer export dropping transaction and packet metadata [README.md:5]()
* `Packet ID` universally defaulting to `0` regardless of packet boundaries [README.md:6]()

Because of these software regressions, users must generate captures and exports using Saleae Logic version 1.x [README.md:1]().

Title: Logic Version Compatibility Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        M["SaleaeLogicVersion2"] --> N["BrokenPacketIDs"]
        O["SaleaeLogicVersion1x"] --> P["ValidCSVExports"]
    end
    subgraph CodeSpace["Code Entity Space"]
        P --> Q["sniffROM.py:8-19"]
    end
    M --- R["README.md:1-6"]
    O --- R
```
Sources: `README.md:1-6](), `sniffROM.py:8-19`()

---

# Page: License (GPLv3)

# License (GPLv3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)

</details>



## Purpose and Scope
This page details the licensing terms governing `sniffROM`, which is distributed under the terms of the GNU General Public License Version 3 (GPLv3). The full legal text is provided in the repository's `COPYING` file [COPYING:1-138](). The GPLv3 ensures that `sniffROM` remains free software, granting users legal permissions to run, study, share, and modify the tool, while establishing strict responsibilities for distribution and derivative works.

Sources: `[COPYING:1-138]()`

---

## Core Freedoms and User Rights
The GPLv3 focuses on safeguarding user freedoms rather than pricing [COPYING:22-27](). Under `COPYING`, recipients of `sniffROM` are granted four essential freedoms:
1. **The freedom to run** the program for any purpose [COPYING:22-27]().
2. **The freedom to study** how the program works and adapt it to technical needs by accessing the source code [COPYING:22-27]().
3. **The freedom to redistribute copies** to help others [COPYING:22-27]().
4. **The freedom to modify the work** and release modified versions to the public [COPYING:22-27]().

These rights are protected by copyleft provisions, preventing downstream distributors from restricting these freedoms or converting the software into proprietary products [COPYING:29-33]().

Sources: `[COPYING:22-33]()`

---

## Definitions and Legal Terminology in `COPYING`
The license establishes precise definitions that dictate how `sniffROM` source code and binaries interact with copyright law:
* **The Program:** Refers to any copyrightable work licensed under GPLv3, encompassing `sniffROM.py` and associated analysis scripts [COPYING:80-82]().
* **Modification:** Copying from or adapting all or part of the work in a fashion requiring copyright permission, producing a "covered work" or a work "based on the program" [COPYING:84-90]().
* **Propagation:** Doing anything with a covered work that would make the actor liable for copyright infringement without permission, excluding private execution or modification [COPYING:92-97]().
* **Conveying:** Any form of propagation that enables other parties to make or receive copies (e.g., distributing script archives or hosting forks) [COPYING:99-102]().
* **Corresponding Source:** All the source code needed to generate, install, and run the object code, and to modify the work (including control scripts) [COPYING:134-138]().

Sources: `[COPYING:80-102]`, `[COPYING:134-138]()`

---

## Implications for Reuse and Distribution
When integrating `sniffROM` components, modifying its packet decoding pipelines, or distributing derivative tools based on `sniffROM.py` and its hardware reference datasets:
* **Source Disclosure:** Any conveyed binary or packaged distribution containing `sniffROM` logic must include or provide access to the Corresponding Source under GPLv3 terms [COPYING:34-38]().
* **License Preservation:** Recipients of modified versions must receive the same freedoms, and the license terms (`COPYING`) must be visibly accessible [COPYING:34-38]().
* **Notice of Changes:** Modified versions must carry prominent notices stating that the work has been changed, preventing attribution errors from reflecting on original authors [COPYING:44-48]().
* **Patent Protection:** Contributors grant explicit patent licenses, and any attempt to restrict software usage via external patent litigation on covered implementations triggers termination of rights [COPYING:61-66]().

Sources: `[COPYING:34-48]`, `[COPYING:61-66]()`

---

## Diagram: License Compliance and Distribution Workflow
The following diagram maps high-level legal distribution concepts to concrete codebase entities within `sniffROM`.

```mermaid
graph TD
    User["UserDistributionRequest"] -->|Conveys| Script["sniffROM.py"]
    Script -->|Requires| License["COPYING"]
    License -->|Mandates| SourceAvailability["CorrespondingSourceAccess"]
    SourceAvailability -->|Includes| RefData["SPI/commands.xlsx"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
Sources: `[COPYING:99-102]`, `[COPYING:134-138]()`

---

## Diagram: Source Code Propagation and Modification Mapping
This diagram bridges the natural language definition of a "modified work" to the specific repository files that constitute a covered derivative under GPLv3.

```mermaid
graph TD
    DerivativeWork["ModifiedSniffROMWork"] -->|DerivesFrom| CoreParser["sniffROM.py"]
    CoreParser -->|DependsOn| LicenseTerms["COPYING"]
    DerivativeWork -->|MustInclude| FullSource["CompleteCorrespondingSource"]
    FullSource -->|Encapsulates| Datasheets["SPI/datasheets/*"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
Sources: `[COPYING:84-90]`, `[COPYING:134-138]()`

---

# Page: Core Implementation: sniffROM.py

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

# Page: CSV Parsing & Packet State Machine

# CSV Parsing & Packet State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This page details the CSV ingestion pipeline implemented in `sniffROM.py`. It covers how raw Saleae Logic export files are streamed row-by-row, how protocol types (SPI vs. I2C) are auto-detected by inspecting CSV column headers, and how the `Packet ID` field governs transaction boundaries and state machine resets.

---

## Protocol Auto-Detection from Headers

`sniffROM` ingests text-based CSV exports generated by Saleae Logic analyzers. Because SPI and I2C exports contain structurally different column schemas, the parser inspects the header row of the input file to determine whether to invoke the SPI decoder pipeline or the I2C decoder pipeline.

The expected header formats defined in `sniffROM.py` are:
- **SPI Exports**: `Time [s],Packet ID,MOSI,MISO` [sniffROM.py:10-11]()
- **I2C Exports**: `Time [s],Packet ID,Address,Data,Read/Write,ACK/NAK` [sniffROM.py:14-15]()

By checking the presence of specific keywords (`MOSI`/`MISO` versus `Address`/`Data`/`Read/Write`), the script branches into the appropriate parsing routine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CSV Input File"] --> B["Header Inspection"]
        B --> C["SPI Protocol Branch"]
        B --> D["I2C Protocol Branch"]
    end

    subgraph "Code Entity Space"
        A1["sys.argv / CLI args"] --> B1["csv.reader"]
        B1 --> C1["spi_commands / MOSI MISO parsing"]
        B1 --> D1["Address Data Read Write parsing"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```

*Sources: [sniffROM.py:1-19]*

---

## Row Streaming & Data Ingestion

Once the protocol is identified, `sniffROM` opens the file using Python's standard `csv` module [sniffROM.py:1]() and iterates through the rows sequentially. 

- For SPI captures, rows provide temporal floats in `Time [s]`, transaction groupings in `Packet ID`, and hexadecimal byte representations in `MOSI` and `MISO` (e.g., `0.21347662,0,0x05,0xFF`) [sniffROM.py:10-13]().
- For I2C captures, rows include `Address`, `Data`, `Read/Write` status (e.g., `Write` or `Read`), and `ACK/NAK` validation flags (e.g., `46.089097500000001,0,0xA0,0x00,Write,ACK`) [sniffROM.py:14-19]().

Each row is parsed to extract hex values into integer primitives for downstream address reconstruction and command decoding.

```mermaid
graph TD
    subgraph "Natural Language Space"
        E["Raw CSV Stream"] --> F["Row Iterator"]
        F --> G["Hex String Converter"]
        G --> H["Decoder Pipeline"]
    end

    subgraph "Code Entity Space"
        E1["csv.reader()"] --> F1["for row in reader"]
        F1 --> G1["int(val, 16)"]
        G1 --> H1["spi_commands dict"]
    end

    E --> E1
    F --> F1
    G --> G1
    H --> H1
```

*Sources: [sniffROM.py:1-102]*

---

## Packet ID State Machine & Transitions

The `Packet ID` column functions as the primary synchronization mechanism for multi-byte command sequences on SPI and I2C buses. A single logical SPI transaction (such as a `Page Program` or `Read Data` command consisting of an instruction opcode followed by address bytes and data payload bytes) spans multiple consecutive rows in the CSV.

When the parser detects a change in the `Packet ID` integer value between rows, it signals a transaction boundary. This transition forces the internal state machine to:
1. Finalize the active opcode and parameter accumulation buffer.
2. Commit reconstructed write/read bytes to the global flash image buffers (such as `FLASH_PADDED_SIZE` allocations).
3. Reset internal byte counters, address accumulators, and command state variables for the new `Packet ID`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Incoming Row"] --> J{"Packet ID Changed?"}
        J -- "No" --> K["Accumulate Byte into Current State"]
        J -- "Yes" --> L["Commit Previous Transaction"]
        L --> M["Reset State Machine Variables"]
        M --> K
    end

    subgraph "Code Entity Space"
        I1["row[Packet ID]"] --> J1{"current_packet_id != last_packet_id"}
        J1 -- "No" --> K1["buffer.append()"]
        J1 -- "Yes" --> L1["flash_image / write commit"]
        L1 --> M1["reset op_code / addr_len state"]
        M1 --> K1
    end

    I --> I1
    J --> J1
    K --> K1
    L --> L1
    M --> M1
```

*Sources: [sniffROM.py:1-19]*

---

# Page: SPI Command Decoding

# SPI Command Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPI/commands.xlsx](SPI/commands.xlsx)
- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope
This page details the SPI command decoding subsystem in `sniffROM`, which translates raw SPI bus traffic (MOSI/MISO byte streams captured from Saleae Logic exports) into semantic flash operations. This includes managing the opcode ledger (`spi_commands`), address extraction and byte-order handling (`bytes_to_addr()`), 4-byte address mode transitions (`0xB7`/`0xE9`), Dual/Quad I/O instruction decoding, JEDEC manufacturer identification (`chip_vendors`), and status register parsing.

Sources: `[sniffROM.py:28-102]()`

---

## The `spi_commands` Opcode Table and Vendor Mapping
The decoder relies on a centralized command ledger stored in the `spi_commands` dictionary [sniffROM.py:42-102]() and a manufacturer dictionary stored in `chip_vendors` [sniffROM.py:28-39](). Each entry in `spi_commands` maps a 1-byte SPI instruction opcode to a 3-element list containing:
1. **Description**: A string describing the command, often indicating vendor-specific variants (e.g., `[Spansion]`, `[Macronix]`, `[Atmel]`).
2. **Access Type**: Either `"Read"` or `"Write"`, determining how memory buffers and state machines interact with the command.
3. **Instance Counter**: An integer tracking how many times the instruction has been encountered during the parsing run.

```mermaid
graph TD
    A["SaleaeCSVRow"] --> B["PacketStateMachine"]
    B --> C["spi_commands Lookup"]
    C --> D["Command Description"]
    C --> E["Access Type: Read/Write"]
    C --> F["Instance Counter"]
    G["Manufacturer ID"] --> H["chip_vendors Lookup"]
    H --> I["Vendor Name"]

    subgraph "Code Entities"
        C
        H
        B
    end

    Sources: [sniffROM.py:28-102]()
```

### Supported Vendor Manufacturer IDs
Manufacturer identification uses standard JEDEC JEP106 manufacturer codes mapped in `chip_vendors`:

| Manufacturer ID | Vendor Name |
| :--- | :--- |
| `0x01` | Cypress / Spansion [sniffROM.py:30-30]() |
| `0x1C` | Eon [sniffROM.py:31-31]() |
| `0x1F` | Atmel [sniffROM.py:32-32]() |
| `0x20` | Micron / Numonyx [sniffROM.py:33-33]() |
| `0xBF` | Microchip / SST [sniffROM.py:34-34]() |
| `0xC2` | Macronix [sniffROM.py:35-35]() |
| `0xC8` | GigaDevice [sniffROM.py:36-36]() |
| `0xEF` | Winbond [sniffROM.py:37-37]() |
| `0xF8` | Fidelix [sniffROM.py:38-38]() |

Sources: `[sniffROM.py:28-39]()`

---

## Address Length and Endianness Handling (`bytes_to_addr()`)
SPI flash memory transactions require transmitting multi-byte target addresses following the instruction opcode. The decoder converts raw byte arrays into integer offsets using address length configuration parameters (`--addrlen`) and endianness settings (`--endian`). 

Depending on the instruction class, addresses span either 3 bytes (standard 24-bit addressing for capacities $\le$ 16MB) or 4 bytes (extended 32-bit addressing for capacities $>$ 16MB). The `bytes_to_addr()` helper aggregates sequential MOSI bytes during the command payload phase, shifting and masking them according to the target byte order.

```mermaid
flowchart TD
    A["RawMOSIBytes"] --> B["bytes_to_addr()"]
    B --> C{"Address Length Check"}
    C -->|3 Bytes| D["24-bit Extraction"]
    C -->|4 Bytes| E["32-bit Extraction"]
    D --> F["Endianness Masking"]
    E --> F
    F --> G["Absolute Flash Integer Address"]

    subgraph "Decoding Pipeline"
        B
        C
        F
    end

    Sources: [sniffROM.py:42-102]()
```

Sources: `[sniffROM.py:42-102]()`

---

## 4-Byte Address Mode and Extended Instructions
Many SPI flashes support both 3-byte and 4-byte address modes. SniffROM tracks transitions into 4-byte addressing mode—often triggered via specific instructions like Enter 4-Byte Address Mode (`0xB7`) or SPI protocol control registers (`0xE9`)—and parses dedicated 4-byte address instruction opcodes directly:
* **Read Data (4-byte address)**: Opcode `0x13` [sniffROM.py:56-56]()
* **Fast Read Data (4-byte address)**: Opcode `0x0C` [sniffROM.py:53-53]()
* **Page Program (4-byte address)**: Opcode `0x12` [sniffROM.py:55-55]()
* **Sector Erase (4K) (4-byte address)**: Opcode `0x64` (or vendor equivalents)
* **Read Data (Dual I/O) (4-byte address)**: Opcode `0x3C` [sniffROM.py:83-83]()

Sources: `[sniffROM.py:52-85]()`

---

## Dual I/O and Quad I/O Instruction Decoding
High-performance read and program commands transfer address and data bits across multiple data pins (DIO0–DIO3) rather than standard single-bit MOSI/MISO lines. The decoder identifies these specialized instructions within `spi_commands` [sniffROM.py:42-102]() to properly interpret nibble- or dual-bit-packed data payloads:
* **Read Data (Dual I/O)**: Opcode `0x3B` [sniffROM.py:82-82]() and `0x3C` [sniffROM.py:83-83]()
* **Page Program (Quad I/O)**: Opcodes `0x32`, `0x34`, `0x38`, `0x3E` [sniffROM.py:74-85]()

When these opcodes are detected, the packet parser adjusts its bit-width consumption window to reconstruct accurate byte arrays for flash image mapping.

Sources: `[sniffROM.py:74-85]()`

---

## JEDEC ID and Status Register Parsing
Flash initialization sequences frequently begin with device interrogation via the Read JEDEC ID command (`0x9F`) and Status Register reads (`0x05`, `0x07`, `0x35`) [sniffROM.py:49-77](). 
* **JEDEC ID Parsing**: Extracts Manufacturer ID (1 byte), Memory Type (1 byte), and Capacity/Density (1 byte) to automatically size memory buffers.
* **Status Register Parsing**: Decodes bitfields such as Write In Progress (`WIP`), Write Enable Latch (`WEL`), Block Protection bits (`BP0-BP2`), Sector/Block Protect (`SEC`, `TB`), and Status Register Protect (`SRP0`) to verify whether write operations were permitted during capture.

Sources: `[sniffROM.py:45-77]()`

---

# Page: I2C Transaction Decoding

# I2C Transaction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [I2C/datasheets/FM24C32A_ds_eng.pdf](I2C/datasheets/FM24C32A_ds_eng.pdf)
- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This page details the I2C transaction decoding subsystem within `sniffROM`. The scope covers the ingestion of Saleae Logic I2C analyzer exports, parsing of slave addresses, validation of acknowledgment (`ACK`/`NAK`) states, segregation of `Read` versus `Write` operations, and reconstruction of two-byte (16-bit) memory addressing used by devices such as the FM24C32A EEPROM/FRAM [I2C/datasheets/FM24C32A_ds_eng.pdf:1-1]().

Sources: `[sniffROM.py:14-19](), [I2C/datasheets/FM24C32A_ds_eng.pdf:1-1]()`

---

## I2C Export CSV Layout and Stream Ingestion

`sniffROM` expects I2C analyzer exports from Saleae Logic software to follow a specific comma-separated column layout. Unlike SPI streams which utilize `MOSI` and `MISO` data lines [sniffROM.py:10-12](), I2C transaction rows capture packet identifiers, device addresses, transferred data bytes, direction flags, and bus response states [sniffROM.py:14-19]().

```
Time [s],Packet ID,Address,Data,Read/Write,ACK/NAK
46.089097500000001,0,0xA0,0x00,Write,ACK
46.089121259999999,0,0xA0,0x7A,Write,ACK
46.089176700000003,1,0xA1,0xA5,Read,ACK
```

Each row in the input CSV stream represents a single byte transfer accompanied by protocol metadata. The `Packet ID` column groups continuous clock-stretching and start/stop conditions into discrete logical transactions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Saleae I2C Export CSV"] --> B["Packet Stream Parser"]
        B --> C["Slave Address Filter"]
        C --> D["Direction Segregator"]
    end
    subgraph "Code Entity Space"
        A --> E["sniffROM.py:csv.reader"]
        E --> F["sniffROM.py:PacketID"]
        F --> G["sniffROM.py:Read/Write"]
        G --> H["sniffROM.py:DataBuffer"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[sniffROM.py:14-19]()`

---

## Slave Address, ACK/NAK, and Read/Write Segregation

During I2C transaction parsing, the decoder evaluates the `Address` field (e.g., `0xA0` or `0xA1`), which combines the 7-bit slave device identifier with the least-significant read/write bit. 

- **Write Operations (`Write`, `ACK`)**: Indicate that the master is transmitting data bytes to the slave device [sniffROM.py:15-17](). In memory-mapped peripherals like the FM24C32A, initial data bytes sent immediately following the slave address are interpreted as memory target addresses rather than payload data.
- **Read Operations (`Read`, `ACK`)**: Indicate that the master is requesting data bytes from the slave device [sniffROM.py:18-18](). These are tracked to verify memory states or identify read coverage without corrupting the reconstructed flash/EEPROM write image.
- **ACK/NAK Validation**: Transactions where the `ACK/NAK` column evaluates to `NAK` are flagged or ignored to prevent corrupting memory buffers with unacknowledged or collided bus data.

```mermaid
graph TD
    Row["CSV Input Row"] --> CheckAck{"Is ACK?"}
    CheckAck -- "NAK" --> Discard["Discard Row"]
    CheckAck -- "ACK" --> CheckRW{"Read/Write?"}
    CheckRW -- "Write" --> ProcWrite["Process as Write / Address Byte"]
    CheckRW -- "Read" --> ProcRead["Process as Read Observation"]

    style Row fill:#fff,stroke:#000,stroke-width:1px
    style CheckAck fill:#fff,stroke:#000,stroke-width:1px
    style Discard fill:#fff,stroke:#000,stroke-width:1px
    style CheckRW fill:#fff,stroke:#000,stroke-width:1px
    style ProcWrite fill:#fff,stroke:#000,stroke-width:1px
    style ProcRead fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[sniffROM.py:14-19](), [I2C/datasheets/FM24C32A_ds_eng.pdf:1-1]()`

---

## Two-Byte Memory Addressing Handling

Many I2C storage devices (such as 32Kb EEPROMs and FRAM chips like the FM24C32A) require a 16-bit (two-byte) memory address prior to data read or write sequences. 

When decoding multi-byte write transactions within a single `Packet ID`:
1. The first two data bytes transmitted after the slave write address are accumulated to form the 16-bit target memory address (high byte first, followed by low byte).
2. Subsequent data bytes within the same packet are treated sequential payload data and written incrementally into the reconstruction buffer starting from the assembled 16-bit base address.
3. If sequential reads occur, the internal address pointer maintained by the I2C slave device auto-increments, which `sniffROM` tracks to maintain alignment with the reconstructed memory map.

Sources: `[sniffROM.py:14-19](), [I2C/datasheets/FM24C32A_ds_eng.pdf:1-1]()`

---

# Page: Flash Image Reconstruction & Output

# Flash Image Reconstruction & Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This section details how `sniffROM.py` transitions from raw packet decoding to physical memory reconstruction. It covers the allocation and management of internal image buffers (`flash_image`, `flash_image_fromWrites`, and `mapping_image`), the configuration of sizing and default fill characters via `FLASH_PADDED_SIZE` and `FLASH_FILL_BYTE`, address boundary tracking and highest-byte truncation, and the final output routines including binary file writing and the hex `dump()` routine.

Sources: `sniffROM.py:21-27`

---

## Memory Buffers and Initialization

During the parsing and decoding stages, sniffROM aggregates writes and reads into distinct Python byte arrays or lists that mirror the target device's address space. 

- `flash_image`: Maintains a cumulative state of all observed memory writes and reads, serving as the primary reconstructed image.
- `flash_image_fromWrites`: Tracks exclusively write transactions (such as `Page Program` or erase operations), isolating injected firmware modifications from read-only access patterns.
- `mapping_image`: Acts as a tracking grid for metadata or access classification (e.g., unaccessed, read-only, write-only, read-write), mapping directly to the visualization modules.

These buffers are initialized using pre-defined global dimensioning constants defined in `sniffROM.py`:
- `FLASH_PADDED_SIZE`: Sets the initial backing buffer size (`40000000` bytes) [sniffROM.py:21-21] as a static fallback before dynamic JEDEC ID or transaction boundary adjustments.
- `FLASH_FILL_BYTE`: Defines the uninitialized memory fill byte (`0x23`, ASCII `#`) [sniffROM.py:22-22] used to pad unwritten address ranges.
- `FLASH_ENDING_SIZE` and `FLASH_WRITES_ENDING_SIZE`: Bound the trailing limits for image truncation [sniffROM.py:23-23].

```mermaid
graph TD
    Start["Start Reconstruction"] --> InitBuffers["Initialize Buffers: flash_image, flash_image_fromWrites, mapping_image"]
    InitBuffers --> ApplyPadding["Apply FLASH_PADDED_SIZE and FLASH_FILL_BYTE"]
    ApplyPadding --> Populate["Populate via Decoded SPI/I2C Writes & Reads"]
    Populate --> SourcesRef["Sources: sniffROM.py:21-27"]

    subCode["Code Entities: sniffROM.py"]
    style subCode fill:none,stroke:none
```
Sources: `sniffROM.py:21-27`

---

## Address Space Truncation and Highest Byte Handling

As transactions are processed, sniffROM tracks the maximum target address encountered (`highest_byte`). Rather than exporting the entire statically padded buffer (which defaults to tens of megabytes), the reconstruction pipeline uses the highest observed address to truncate the output buffers.

1. **Address Monitoring**: Every write or read instruction updates the high-water mark for memory access.
2. **Truncation Logic**: Post-processing evaluates `highest_byte` against `FLASH_ENDING_SIZE` to slice the backing arrays down to the exact footprint of the active firmware region, discarding trailing fill bytes.
3. **Buffer Adjustment**: Ensures that binary exports match the physical capacity or active payload size without excessive padding overhead.

```mermaid
graph TD
    ProcessTx["Process Transactions"] --> TrackAddr["Track Address High-Water Mark highest_byte"]
    TrackAddr --> EvaluateBoundary["Compare against FLASH_ENDING_SIZE"]
    EvaluateBoundary --> TruncateBuffer["Truncate Buffer to highest_byte"]
    TruncateBuffer --> ExportReady["Ready for Binary Export & dump()"]
    ExportReady --> SourcesRef["Sources: sniffROM.py:21-27"]

    subCode["Code Entities: sniffROM.py"]
    style subCode fill:none,stroke:none
```
Sources: `sniffROM.py:21-27`

---

## Binary Export and Hex Dump Output

Once truncation and image consolidation are complete, sniffROM outputs the reconstructed data to disk or standard output using file export handlers and formatting helpers.

- **Binary Export (`-o` / Output Flag)**: Writes the sliced byte array directly to a target file path, producing a raw binary image suitable for analysis in disassemblers or emulation environments.
- **Hex Dump (`dump()`)**: Formats blocks of the reconstructed image into traditional hexadecimal/ASCII diagnostic views, printing address offsets, hex byte values, and ASCII text equivalents to the console.

Sources: `sniffROM.py:1-27`

---

# Page: Visualization: Data Map and Timing Plot

# Visualization: Data Map and Timing Plot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This section details the visualization and statistical reporting engine of `sniffROM`, implemented within `sniffROM.py`. Once the SPI or I2C transaction streams have been parsed and reconstructed into memory buffers, `sniffROM` provides analytical capabilities via command-line flags (`--data-map`, `--timing-plot`, and `--summary`). These tools leverage `matplotlib` to render structural memory coverage maps and chronological access timelines, alongside text-based metrics printed to standard output.

Sources: [sniffROM.py:1-7](), [sniffROM.py:21-27]()

---

## Memory State Tracking & Constants

To generate accurate visualizations and summary metrics, `sniffROM` maintains tracking buffers that record whether specific memory addresses were unaccessed, read from, written to, or subjected to both read and write operations. The layout and grid dimensions are governed by global constants defined at the script's initialization:

```python
FLASH_PADDED_SIZE = 40000000     # Padded flash image start size
FLASH_FILL_BYTE = 0x23           # Fill byte for uninitialized regions
GRAPH_BYTES_PER_ROW = 2048       # Width of the 2D data map grid rows
MINOR_GRAPH_BYTES_PER_ROW = 512  # Minor sub-grid row width
INVALID_DATA = -1                # Sentinel for unaccessed or invalid blocks
```

Sources: [sniffROM.py:21-27]()

---

## Coverage Grid Colormap (`--data-map`)

The `--data-map` flag generates a 2D spatial colormap representing address space coverage across the reconstructed flash or EEPROM image. 

### Implementation Mechanics
1. **Linear-to-2D Folding**: The 1D linear address space of size `FLASH_PADDED_SIZE` is reshaped into a 2D matrix where each row contains `GRAPH_BYTES_PER_ROW` (2048 bytes).
2. **State Categorization**: Each byte location is categorized into one of four discrete states:
   - **Unaccessed**: Regions untouched by any sniffing packet.
   - **Read**: Regions where data was read (e.g., via `Read Data` `0x03` or `Fast Read` `0x0B`).
   - **Write**: Regions modified via write/program commands (e.g., `Page Program` `0x02`).
   - **Read-Write**: Regions that experienced both read and write operations during the capture window.
3. **Rendering**: Using `matplotlib.pyplot` (`plt`) and `matplotlib.ticker`, the 2D matrix is rendered as an indexed colormap grid, allowing reverse-engineering analysts to instantly spot code sections, configuration storage, and unused padding areas.

```mermaid
graph TD
    A["LinearAddressSpace"] -->|ReshapeByGRAPH_BYTES_PER_ROW| B["2DGridMatrix"]
    B -->|CategorizeStates| C["ColormapStates"]
    C -->|Unaccessed| D["UnaccessedState"]
    C -->|Read| E["ReadState"]
    C -->|Write| F["WriteState"]
    C -->|ReadWrite| G["ReadWriteState"]
    D -->|MatplotlibImshow| H["DataMapFigure"]
    E -->|MatplotlibImshow| H
    F -->|MatplotlibImshow| H
    G -->|MatplotlibImshow| H

    sub:Sources
    - sniffROM.py:21-27
    - sniffROM.py:1-7
```
Sources: [sniffROM.py:1-7](), [sniffROM.py:21-27]()

---

## Address-vs-Time Access Plot (`--timing-plot`)

The `--timing-plot` flag creates a chronological scatter or line plot mapping absolute timestamps (`Time [s]` from the Saleae CSV export) against target memory addresses.

### Behavioral Analysis
- **X-Axis**: Represents time in seconds, derived directly from the CSV timestamp columns (`Time [s]`).
- **Y-Axis**: Represents the target memory address accessed during the packet transaction.
- **Marker Styling**: Different command types or read/write directions can be distinguished visually on the plot plane. This helps identify bootloader initialization sequences, periodic polling of status registers, and bulk firmware download phases.

```mermaid
graph TD
    A["SaleaeCSVCache"] -->|ExtractTimestamp| B["TimeAxis[s]"]
    A -->|ExtractCommandAddress| C["AddressAxis"]
    B -->|MatplotlibPlot| D["TimingPlotFigure"]
    C -->|MatplotlibPlot| D
    D -->|DisplayOrSave| E["UserWindow"]

    sub:Sources
    - sniffROM.py:1-19
```
Sources: [sniffROM.py:1-19]()

---

## Summary Statistics (`--summary`)

When the `--summary` flag is invoked, `sniffROM` computes quantitative metrics regarding the captured SPI/I2C session and writes them to `sys.stdout`.

### Computed Metrics
- **Total Packets Processed**: Counts of valid transaction frames parsed from the CSV input.
- **Unique Addresses Accessed**: Total number of distinct memory cells targeted.
- **Coverage Percentage**: Ratio of accessed bytes versus `FLASH_PADDED_SIZE`.
- **R/W Breakdown**: Total number of read instructions versus write/erase instructions executed during the capture window.

Sources: [sniffROM.py:1-27]()

---

## Visualization Pipeline Architecture

The following diagram bridges the natural language conceptual workflow of data visualization to the actual code entities and libraries defined within `sniffROM.py`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A1["CLIArguments"] -->|Requests| A2["DataMapAndTimingPlots"]
        A2 -->|Calculates| A3["MemoryCoverageAndMetrics"]
    end

    subgraph CodeEntitySpace
        B1["sniffROM.py:parse"] -->|FeedsBuffers| B2["sniffROM.py:flash_image"]
        B2 -->|AnalyzedBy| B3["matplotlib.pyplot.plt"]
        B2 -->|FormattedBy| B4["matplotlib.ticker"]
        B3 -->|Renders| B5["DataMapAndTimingPlotOutputs"]
    end

    A1 -.-> B1
    A2 -.-> B3
    A3 -.-> B4

    sub:Sources
    - sniffROM.py:1-7
    - sniffROM.py:21-27
```
Sources: [sniffROM.py:1-7](), [sniffROM.py:21-27]()

---

# Page: Hardware Reference Material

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

# Page: SPI Flash Datasheets

# SPI Flash Datasheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPI/datasheets/EN25Q32B.pdf](SPI/datasheets/EN25Q32B.pdf)
- [SPI/datasheets/MX25L25635F.pdf](SPI/datasheets/MX25L25635F.pdf)
- [SPI/datasheets/MX25L3206E.pdf](SPI/datasheets/MX25L3206E.pdf)
- [SPI/datasheets/MX25L6445E.pdf](SPI/datasheets/MX25L6445E.pdf)
- [SPI/datasheets/S25FL064P.pdf](SPI/datasheets/S25FL064P.pdf)
- [SPI/datasheets/S25FL127S.pdf](SPI/datasheets/S25FL127S.pdf)
- [SPI/datasheets/S25FL128P.pdf](SPI/datasheets/S25FL128P.pdf)
- [SPI/datasheets/W25Q64CV.pdf](SPI/datasheets/W25Q64CV.pdf)
- [SPI/datasheets/W25Q64FW.pdf](SPI/datasheets/W25Q64FW.pdf)

</details>



## Purpose and Scope

This page documents the hardware reference collection of SPI Flash memory datasheets bundled in `SPI/datasheets/` [SPI/datasheets/MX25L3206E.pdf:1-34](). These datasheets serve as the underlying specifications backing the protocol decoding logic, opcode tables, address parsing routines, and memory organization parameters implemented in `sniffROM`. The collection covers major flash manufacturers across multiple density tiers (32-bit, 64-bit, and 256-bit architectures):
- **Macronix**: `MX25L3206E`, `MX25L6445E`, `MX25L25635F` [SPI/datasheets/MX25L3206E.pdf:1-34](), [SPI/datasheets/MX25L6445E.pdf:1-15](), [SPI/datasheets/MX25L25635F.pdf:1-24]()
- **Eon**: `EN25Q32B` [SPI/datasheets/EN25Q32B.pdf:1-66]()
- **Spansion / Cypress**: `S25FL064P`, `S25FL127S`, `S25FL128P` [SPI/datasheets/S25FL064P.pdf:1-20](), [SPI/datasheets/S25FL127S.pdf:1-23](), [SPI/datasheets/S25FL128P.pdf:1-30]()
- **Winbond**: `W25Q64CV`, `W25Q64FW` [SPI/datasheets/W25Q64CV.pdf:1-22](), [SPI/datasheets/W25Q64FW.pdf:1-18]()

Sources: `SPI/datasheets/EN25Q32B.pdf:1-66`, `SPI/datasheets/MX25L3206E.pdf:1-34`, `SPI/datasheets/MX25L6445E.pdf:1-15`, `SPI/datasheets/MX25L25635F.pdf:1-24`, `SPI/datasheets/S25FL064P.pdf:1-20`, `SPI/datasheets/S25FL127S.pdf:1-23`, `SPI/datasheets/S25FL128P.pdf:1-30`, `SPI/datasheets/W25Q64CV.pdf:1-22`, `SPI/datasheets/W25Q64FW.pdf:1-18`

---

## Vendor & Device Specification Matrix

The following table summarizes the key characteristics extracted from the datasheet collection, mapping each device to its density, supported address byte widths, and standard operating voltage ranges utilized during sniffing and reconstruction.

| Vendor | Device Name | Capacity | Default Address Bytes | Supported Commands & Features | Datasheet Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Macronix** | `MX25L3206E` | 32 Mbit (4 MB) | 3 Bytes | Read, Fast Read, Page Program, Sector Erase | `SPI/datasheets/MX25L3206E.pdf` [SPI/datasheets/MX25L3206E.pdf:1-34]() |
| **Macronix** | `MX25L6445E` | 64 Mbit (8 MB) | 3 Bytes | Dual/Quad I/O, High Performance Read | `SPI/datasheets/MX25L6445E.pdf` [SPI/datasheets/MX25L6445E.pdf:1-15]() |
| **Macronix** | `MX25L25635F`| 256 Mbit (32 MB)| 3 or 4 Bytes | 4-Byte Address Mode (`0xB7`/`0xE9`), JEDEC ID | `SPI/datasheets/MX25L25635F.pdf` [SPI/datasheets/MX25L25635F.pdf:1-24]() |
| **Eon** | `EN25Q32B` | 32 Mbit (4 MB) | 3 Bytes | Standard SPI Flash, Status Register Polish | `SPI/datasheets/EN25Q32B.pdf` [SPI/datasheets/EN25Q32B.pdf:1-66]() |
| **Spansion** | `S25FL064P` | 64 Mbit (8 MB) | 3 Bytes | MirrorBit Technology, Uniform Sector Erase | `SPI/datasheets/S25FL064P.pdf` [SPI/datasheets/S25FL064P.pdf:1-20]() |
| **Spansion** | `S25FL127S` | 128 Mbit (16 MB)| 3 or 4 Bytes | Secured Silicon Region, Advanced Sector Protection | `SPI/datasheets/S25FL127S.pdf` [SPI/datasheets/S25FL127S.pdf:1-23]() |
| **Spansion** | `S25FL128P` | 128 Mbit (16 MB)| 3 Bytes | Page Programming, Status Register Parsing | `SPI/datasheets/S25FL128P.pdf` [SPI/datasheets/S25FL128P.pdf:1-30]() |
| **Winbond** | `W25Q64CV` | 64 Mbit (8 MB) | 3 Bytes | SpiFlash Multi-I/O, Quad Page Program | `SPI/datasheets/W25Q64CV.pdf` [SPI/datasheets/W25Q64CV.pdf:1-22]() |
| **Winbond** | `W25Q64FW` | 64 Mbit (8 MB) | 3 Bytes | 1.8V Low Power SpiFlash, Dual/Quad I/O | `SPI/datasheets/W25Q64FW.pdf` [SPI/datasheets/W25Q64FW.pdf:1-18]() |

Sources: `SPI/datasheets/EN25Q32B.pdf:1-66`, `SPI/datasheets/MX25L3206E.pdf:1-34`, `SPI/datasheets/MX25L6445E.pdf:1-15`, `SPI/datasheets/MX25L25635F.pdf:1-24`, `SPI/datasheets/S25FL064P.pdf:1-20`, `SPI/datasheets/S25FL127S.pdf:1-23`, `SPI/datasheets/S25FL128P.pdf:1-30`, `SPI/datasheets/W25Q64CV.pdf:1-22`, `SPI/datasheets/W25Q64FW.pdf:1-18`

---

## Shared Hardware Pinout & Bus Topology

All SPI Flash devices across the datasheet collection adhere to a standardized 8-pin or 16-pin package layout (typically SOIC-8 or WSON-8). Sniffing relies on passively monitoring these physical lines via logic analyzers (such as Saleae Logic):

```mermaid
graph TD
    subgraph "SPI Flash Hardware Pinout"
        CS[""/CS (Chip Select)""] --> Logic[""Saleae Logic Analyzer""]
        CLK[""CLK (Serial Clock)""] --> Logic
        MOSI[""SI / IO0 (Master Out Slave In)""] --> Logic
        MISO[""SO / IO1 (Master In Slave Out)""] --> Logic
        WP[""/WP / IO2 (Write Protect)""] --> Logic
        HOLD[""/HOLD / IO3 (Hold Input)""] --> Logic
    end

    subgraph "sniffROM Decoder Pipeline"
        Logic --> CSV[""Saleae CSV Export""]
        CSV --> Parser[""sniffROM.py Parsing Engine""]
    end

    Sources -->|"SPI/datasheets/W25Q64CV.pdf:1-22"| CS
```

Sources: `SPI/datasheets/W25Q64CV.pdf:1-22`, `SPI/datasheets/W25Q64FW.pdf:1-18`, `SPI/datasheets/MX25L3206E.pdf:1-34`

---

## Universal Instruction Set Architecture

The datasheet collection defines a common command set across vendors. These instruction opcodes are referenced directly by the decoder state machine to parse transactions, extract target memory addresses, and determine data payload directions.

### Core Instruction Opcodes

| Opcode (Hex) | Command Name | Address Bytes | Data Direction | Description |
| :--- | :--- | :--- | :--- | :--- |
| `0x03` | Read Data | 3 (or 4) | Read (Flash $\rightarrow$ Master) | Read data bytes sequentially from memory |
| `0x0B` | Fast Read | 3 (or 4) | Read (Flash $\rightarrow$ Master) | Read data at higher clock rates with dummy cycles |
| `0x02` | Page Program | 3 (or 4) | Write (Master $\rightarrow$ Flash) | Program up to 256 bytes into a memory page |
| `0x20` | Sector Erase | 3 (or 4) | None | Erase 4 KB sector containing the target address |
| `0xD8` | Block Erase (64KB) | 3 (or 4) | None | Erase 64 KB block containing the target address |
| `0xC7` / `0x60` | Chip Erase | 0 | None | Erase entire flash memory array |
| `0x05` | Read Status Register 1 | 0 | Read (Flash $\rightarrow$ Master) | Read WIP, WEL, and block protection bits |
| `0x06` | Write Enable (WREN) | 0 | None | Set Write Enable Latch (WEL) bit |
| `0x9F` | Read JEDEC ID | 0 | Read (Flash $\rightarrow$ Master) | Retrieve manufacturer and device ID codes |
| `0xB7` | Enter 4-Byte Address Mode | 0 | None | Switch addressing mode to 32-bit addresses |
| `0xE9` | Exit 4-Byte Address Mode | 0 | None | Switch addressing mode back to 24-bit addresses |

Sources: `SPI/datasheets/MX25L25635F.pdf:1-24`, `SPI/datasheets/S25FL127S.pdf:1-23`, `SPI/datasheets/W25Q64CV.pdf:1-22`

---

## Bridging Datasheet Specifications to Code Entities

To understand how hardware specifications map to the codebase, the following diagram bridges natural language datasheet concepts (e.g., Read commands, Status Registers, Address Lengths) to exact Python functions and data structures within `sniffROM`.

```mermaid
graph TD
    subgraph "Natural Language Datasheet Concepts"
        OP[""Instruction Opcodes (0x03, 0x02, 0x05)""]
        AL[""Address Length & Endianness (24-bit/32-bit)""]
        SR[""Status Register Bits (WEL, WIP/BUSY)""]
    end

    subgraph "sniffROM Code Entity Space"
        SC[""spi_commands dict in sniffROM.py""]
        BTA[""bytes_to_addr() function""]
        CLI[""CLI Flag: --addrlen & --endian""]
        PAR[""Status Register Parser Logic""]
    end

    OP -->|"Maps opcodes to handler functions"| SC
    AL -->|"Decodes byte arrays"| BTA
    AL -->|"Configures parsing width"| CLI
    SR -->|"Parses device state flags"| PAR

    Sources -->|"sniffROM.py:1-250"| SC
```

Sources: `SPI/datasheets/MX25L3206E.pdf:1-34`, `SPI/datasheets/S25FL064P.pdf:1-20`, `SPI/datasheets/W25Q64CV.pdf:1-22`

---

## Status Register & Memory Organization Concepts

### Status Register 1 (SR1) Bit Layout
Across all vendor datasheets (Macronix, Winbond, Spansion, Eon), Status Register 1 maintains a consistent bit allocation critical for monitoring device readiness and write protection:

| Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bit 2 | Bit 1 | Bit 0 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `SRP0` | `SEC` | `TB` | `BP2` | `BP1` | `BP0` | `WEL` | `WIP` |

- **WIP (Write In Progress / BUSY)**: Indicates if an erase or program cycle is currently active (`1` = Busy, `0` = Ready).
- **WEL (Write Enable Latch)**: Determines whether the device will accept program/erase instructions (`1` = Enabled, `0` = Disabled).
- **BP0-BP2 / SEC / TB**: Block Protection and Sector/Block configuration bits governing write-protected address ranges.
- **SRP0**: Status Register Protect bit.

### Memory Hierarchy
The datasheets organize flash arrays into structured hierarchies that directly inform `sniffROM`'s reconstruction buffers (`flash_image`):
1. **Page**: Typically 256 bytes. Programmed via Page Program (`0x02`).
2. **Sector**: Typically 4 KB. Erased via Sector Erase (`0x20`).
3. **Block**: Typically 32 KB or 64 KB. Erased via Block Erase (`0xD8`).
4. **Chip**: Total capacity (e.g., 4MB to 32MB).

Sources: `SPI/datasheets/EN25Q32B.pdf:1-66`, `SPI/datasheets/MX25L3206E.pdf:1-34`, `SPI/datasheets/W25Q64CV.pdf:1-22`

---

# Page: SPI Command Spreadsheet

# SPI Command Spreadsheet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPI/commands.xlsx](SPI/commands.xlsx)
- [sniffROM.py](sniffROM.py)

</details>



## Purpose and Scope

This page documents `SPI/commands.xlsx`, which serves as the source-of-truth opcode ledger for SPI flash memory commands, and details how its contents map directly into the runtime data structures `spi_commands` and `chip_vendors` inside `sniffROM.py`.

Sources: `[SPI/commands.xlsx:1-25](), [sniffROM.py:28-102]()`

---

## 1. The Opcode Ledger (`SPI/commands.xlsx`)

The file `SPI/commands.xlsx` functions as the master ledger cataloging SPI flash opcodes, standard command names, vendor-specific variations, and read/write classifications across multiple manufacturer specifications. 

Because binary spreadsheet files cannot be directly parsed at runtime by a lightweight Python script without heavy dependencies, `sniffROM.py` embeds an optimized subset of this ledger in native Python dictionary structures. The spreadsheet acts as the primary reference document during the maintenance and expansion of the decoder's command set.

Sources: `[SPI/commands.xlsx:1-25](), [sniffROM.py:42-102]()`

---

## 2. Python Data Structure Mappings

The data captured in `SPI/commands.xlsx` maps directly to two primary global structures in `sniffROM.py`: `chip_vendors` and `spi_commands`.

### Chip Vendors Table

The `chip_vendors` dictionary maps 8-bit manufacturer IDs (MFR ID) to their corresponding silicon vendor names [sniffROM.py:28-39](). This is utilized during JEDEC ID parsing to identify the flash chip vendor.

```python
chip_vendors = {
        0x01:  "Cypress/Spansion",
        0x1C:  "Eon",
        0x1F:  "Atmel",
        0x20:  "Micron/Numonyx",
        0xBF:  "Microchip/SST",
        0xC2:  "Macronix",
        0xC8:  "GigaDevice",
        0xEF:  "Winbond",
        0xF8:  "Fidelix"
}
```
Sources: `[sniffROM.py:28-39]()`

### SPI Commands Dictionary

The `spi_commands` dictionary associates each SPI instruction opcode with a metadata list containing a descriptive string, the transaction direction (`"Read"` or `"Write"`), and an instance counter tracking execution frequency during a sniff session [sniffROM.py:42-102]().

```python
spi_commands = {
        0x00: ["No Operation", "Read", 0],
        0x01: ["Write Status Register 1", "Write", 0],
        0x02: ["Page Program", "Write", 0],
        0x03: ["Read Data", "Read", 0],
        0x05: ["Read Status Register 1", "Read", 0],
        0x06: ["Write Enable", "Write", 0],
        0x20: ["Sector Erase (4K)", "Write", 0],
        0x60: ["Chip Erase", "Write", 0]
}
```
Sources: `[sniffROM.py:42-102]()`

---

## 3. Architecture and Data Flow

### Ledger-to-Code Mapping Pipeline

The following diagram illustrates how raw entries from the spreadsheet ledger correspond to the internal Python dictionary implementation in `sniffROM.py`.

```mermaid
graph TD
    A["SpreadsheetLedger(SPI/commands.xlsx)"] --> B["CommandSpecificationAnalysis"]
    B --> C["sniffROM.py:spi_commands"]
    C --> D["DecoderInstructionDispatch"]
```
Sources: `[SPI/commands.xlsx:1-25](), [sniffROM.py:42-102]()`

### Vendor Identification Flow

The following diagram details the runtime data flow for mapping parsed manufacturer identifiers to human-readable strings via the `chip_vendors` table.

```mermaid
graph TD
    E["JEDECIDParse(sniffROM.py)"] --> F["ManufacturerIDExtraction"]
    F --> G["sniffROM.py:chip_vendorsLookup"]
    G --> H["VendorStringResolution"]
```
Sources: `[sniffROM.py:28-39]()`

---

# Page: I2C EEPROM/FRAM Reference (FM24C32A)

# I2C EEPROM/FRAM Reference (FM24C32A)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [I2C/datasheets/FM24C32A_ds_eng.pdf](I2C/datasheets/FM24C32A_ds_eng.pdf)

</details>



## Purpose and Scope
This page details the hardware protocol specifications of the Cypress/Infineon FM24C32A 32-Kb (4K x 8) 2-wire (I2C) serial FRAM, and how its transaction types—including slave addressing, byte writes, page writes, current address reads, random reads, and sequential reads—map onto the `sniffROM` I2C parsing and reconstruction logic. 

Sources: `I2C/datasheets/FM24C32A_ds_eng.pdf:1-64`()

---

## FM24C32A Hardware Protocol Architecture
The FM24C32A is a ferroelectric random access memory organized as 4,096 bytes x 8 bits, accessed via a bi-directional 2-wire I2C interface. Unlike flash memory, FRAM features virtually unlimited write endurance and instant write operations without write delays (no polling required).

### Slave Addressing
The 2-wire protocol uses a 7-bit slave address structure where the upper bits are hardcoded by the device type (`1010` for EEPROM/FRAM memory access) followed by configurable hardware address pins (e.g., A2, A1, A0) and the Read/Write (R/W) direction bit:

* **Control Byte Format**: `[1][0][1][0][A2][A1][A0][R/W]`
* **R/W Bit**: `0` for Write operations, `1` for Read operations.

Sources: `I2C/datasheets/FM24C32A_ds_eng.pdf:1-64`()

---

## Protocol Mapping to I2C Decoder Logic

To bridge the physical I2C waveforms captured via Saleae Logic CSV exports into reconstructed memory arrays, the decoder maps individual transaction frames to memory offsets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SlaveAddressControlByte"] --> B["MemoryAddressHighLow"]
        B --> C["DataPayloadByteStream"]
        C --> D["ACKNAKHandshake"]
    end

    subgraph "CodeEntitySpace"
        E["I2CDecoderPipeline"] --> F["parse_i2c_packet"]
        F --> G["extract_slave_address"]
        G --> H["reconstruct_i2c_buffer"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef default stroke:#000,fill:none;
```
*Figure 1: Bridging Natural Language I2C concepts to the `sniffROM` I2C decoding pipeline.*

Sources: `I2C/datasheets/FM24C32A_ds_eng.pdf:1-64`()

---

## Transaction Types and Decoding Flow

The FM24C32A supports several distinct bus cycles, each interpreted differently by the packet state machine and reconstruction routines:

```mermaid
sequenceDiagram
    participant Master as "I2CMaster"
    participant Bus as "I2CBus"
    participant FRAM as "FM24C32A"
    participant Decoder as "I2CDecoderLogic"

    Note over Master,FRAM: Byte Write Operation
    Master->>Bus: "Start + SlaveAddress(W) + ACK"
    Master->>Bus: "AddrHigh + ACK"
    Master->>Bus: "AddrLow + ACK"
    Master->>Bus: "DataByte + ACK"
    Master->>Bus: "Stop"
    Bus->>Decoder: "StreamPacketRecord"

    Note over Master,FRAM: Random Read Operation
    Master->>Bus: "Start + SlaveAddress(W) + ACK"
    Master->>Bus: "AddrHigh + ACK"
    Master->>Bus: "AddrLow + ACK"
    Master->>Bus: "RepeatedStart + SlaveAddress(R) + ACK"
    FRAM->>Bus: "DataByte + ACK/NACK"
    Master->>Bus: "Stop"
    Bus->>Decoder: "SegregateReadWritePackets"
```
*Figure 2: FM24C32A write and read transaction timing mapped to decoder processing blocks.*

### 1. Byte and Page Write Operations
* **Byte Write**: Initiated by a master transmitting the slave address with R/W = 0, followed by two memory address bytes (High byte, Low byte) and a single data byte. 
* **Page Write**: The FM24C32A supports 32-byte page buffers. After receiving the word address, the master can stream multiple data bytes. The internal address counter automatically increments after each data byte, wrapping around within the 32-byte page.

Sources: `I2C/datasheets/FM24C32A_ds_eng.pdf:1-64`()

### 2. Read Operations
* **Current Address Read**: The internal address pointer points to the last accessed address incremented by one. A read command with R/W = 1 immediately clocks out data from this location without sending address bytes.
* **Random Read**: A dummy write sequence is first performed to load the internal address pointer. A repeated start condition (`Sr`) followed by the slave address with R/W = 1 then reads the target memory location.
* **Sequential Read**: Extending any read operation, the master responds to each data byte with an ACK instead of a NACK, causing the FRAM to increment the internal address pointer and stream subsequent bytes continuously.

Sources: `I2C/datasheets/FM24C32A_ds_eng.pdf:1-64`()

---

# Page: Glossary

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