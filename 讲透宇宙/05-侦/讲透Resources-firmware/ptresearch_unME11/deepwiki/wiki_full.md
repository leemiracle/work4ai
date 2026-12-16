# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [unME11.py](unME11.py)

</details>



The `unME11` repository is a specialized toolkit implemented in Python 2.7 designed for parsing, unpacking, and analyzing Intel Management Engine (ME) 11.x firmware images [`README.md:1-3`]. Intel ME firmware binaries contain complex nested structures including Flash Partition Tables (FPT), Code Partition Directories (CPD), cryptographic manifests, metadata extensions, and compressed executable modules. `unME11` automates the extraction and structural dissection of these components, enabling static security analysis and reverse engineering.

```mermaid
graph TD
    FirmwareImage["ME_Image_File_Name.bin"] -->|Parsed by| MainScript["unME11.py"]
    MainScript -->|Invokes external binary| LzmaTool["LZMA_decompress"]
    MainScript -->|Decodes huffman streams| HuffModule["HuffDecoder11"]
    MainScript -->|Generates text report| TextReport["ME_Image_File_Name.txt"]
    MainScript -->|Extracts components| OutputDir["ME_Image_File_Name/"]

    subgraph Codebase Entities
        MainScript
        LzmaTool
        HuffModule
    end
```
Sources: [`README.md:1-14`](), [`unME11.py:1-24`]()

---

## 1.1. Getting Started and Usage

`unME11` requires an execution environment with Python 2.7 and expects an external `lzma` command-line utility available on the system `PATH` to handle LZMA-compressed firmware modules [`README.md:3-13`]. The command-line interface processes a target firmware binary, generating a comprehensive text report alongside a dedicated directory containing all extracted partitions, metadata blocks, and raw or decompressed modules [`README.md:5-12`].

For a detailed breakdown of environment prerequisites, CLI invocation options, processing workflows, and the resulting directory tree structure, see [Getting Started and Usage](#1.1).

Sources: [`README.md:1-18`](), [`unME11.py:89-116`]()

---

## 1.2. License and Provenance

The software is provided under a custom permission terms block matching the MIT License format, featuring dual English and Russian text blocks [LICENSE:1-15]. Copyright belongs to Positive Technologies [LICENSE:1,8]. The codebase was authored by Dmitry Sklyarov with contributions from the broader research team including Mark Ermolov and Maxim Goryachy, and is closely associated with advanced public research regarding Intel ME internals and static analysis methodologies [`README.md:25-36`].

For the complete licensing text and related research references, see [License and Provenance](#1.2).

Sources: [`README.md:25-46`](), [`LICENSE:1-15`]()

---

# Page: Getting Started and Usage

# Getting Started and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section covers the operational prerequisites, environment setup, command-line interface (CLI) execution, and the resulting file structure produced by `unME11`. The codebase targets Intel Management Engine (ME) 11.x firmware images and relies on specific host environment features to perform decompression and analysis.

Sources: `[README.md:1-12]`, `[unME11.py:1-3]`

---

## Python Environment and Prerequisites
`unME11` requires **Python 2.7**. The interpreter requirement is explicitly defined by the script's shebang line `[unME11.py:1-1]()`. 

Additionally, the tool depends on an external command-line `lzma` utility for handling compressed modules within ME firmware images. 

### External LZMA Dependency
To decode LZMA-compressed firmware partitions and modules, the host system must have a compiled `lzma` binary available in the system `PATH` (such as XZ Utils or 7-Zip command-line tool) `[README.md:13-13]()`. 

The script inspects the host operating system using `platform.system()` and configures the appropriate execution arguments via the `args_lzma` dictionary `[unME11.py:89-93]()`:
- **Windows**: `["lzma", "d", "-si", "-so"]` `[unME11.py:90-90]()`
- **Linux**: `["lzma", "-d"]` `[unME11.py:91-91]()`
- **Darwin (macOS)**: `["lzma", "-d"]` (requiring `brew install xz` or equivalent) `[unME11.py:92-92]`, `[README.md:13-13]()`

When an LZMA-compressed stream is encountered, `LZMA_decompress(compdata)` spawns a subprocess via `subprocess.Popen` to perform the decompression `[unME11.py:95-100]`.

```mermaid
graph TD
  HostOS["platform.system()"] -->|Selects configuration| ArgsLZMA["args_lzma"]
  ArgsLZMA -->|Passed to Popen| Subprocess["subprocess.Popen()"]
  CompData["LZMA Compressed Stream"] -->|Stdin pipe| Subprocess
  Subprocess -->|Stdout pipe| DecodedData["Decompressed Output"]
  
  subclass1["LZMA_decompress(compdata)"] -.-> Subprocess
```
*Title: LZMA Decompression Subsystem Mapping*
Sources: `[README.md:13-13]`, `[unME11.py:89-100]`

---

## CLI Invocation
The tool is executed directly from the command line by passing the target Intel ME firmware binary as an argument `[README.md:7-7]()`:

```bash
python2 unME11.py <ME_Image_File_Name.bin>
```

During execution, the script parses the binary image sequentially. Note that the application provides no standard progress output during processing; execution finishes silently once complete `[README.md:17-17]()`.

Sources: `[README.md:7-8]`, `[README.md:17-17]`

---

## Output Report and Extraction Directory Layout
Upon successful parsing of a firmware image, `unME11` generates two primary output artifacts in the working directory:

1. **Text Report (`<ME_Image_File_Name.txt>`)**: A comprehensive analysis report detailing the Flash Partition Table (FPT), Code Partition Directory (CPD) entries, manifests, cryptographic verification states, and module attributes `[README.md:9-9]()`.
2. **Extraction Directory (`<ME_Image_File_Name>/`)**: A directory created using the base name of the input image file. It contains all extracted partitions, decompressed or raw modules, and associated metadata files (`.met`, `.man`) `[README.md:11-11]()`.

```mermaid
graph LR
  CLI["unME11.py ME_Image.bin"] -->|Executes parser| Script["unME11.py"]
  Script -->|Generates text summary| Report["ME_Image.txt"]
  Script -->|Dumps partitions and modules| ExtDir["ME_Image/ Directory"]
  
  ExtDir --> Partitions["Partition Dumps"]
  ExtDir --> Modules["Extracted Modules"]
  ExtDir --> Metadata["Metadata and Manifests"]
```
*Title: CLI Invocation and Output Generation Flow*
Sources: `[README.md:7-12]`, `[unME11.py:1-3]`

---

# Page: License and Provenance

# License and Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This section documents the legal licensing terms, copyright holders, author attributions, and foundational research references associated with the `unME11` codebase. The software is released under the permissive MIT License, featuring both English and Russian legal texts provided by Positive Technologies [LICENSE:1-14]().

Sources: [LICENSE:1-14](), [README.md:1-45]()

---

## Licensing Terms

The `unME11` repository is distributed under the terms of the **MIT License**. Copyright is held by **Positive Technologies** (2017) [LICENSE:1-8](). 

The license grants unconditional permission to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, subject to the inclusion of the original copyright notice and permission notice in all copies or substantial portions of the software [LICENSE:3-4](). The software is provided "AS IS" without warranty of any kind [LICENSE:5]().

To accommodate international users and legal compliance, the repository includes the full license text in both English and Russian languages [LICENSE:1-14]().

```
Title: "Intellectual Property and Licensing Structure"
mermaid
graph TD
    Repo["unME11 Repository"] --> Holder["Positive Technologies Copyright (c) 2017"]
    Holder --> LicenseFile["LICENSE File"]
    LicenseFile --> EnglishText["English MIT License text"]
    LicenseFile --> RussianText["Russian MIT License text (Лицензия MIT)"]
    EnglishText --> Permissions["Use, Modify, Distribute, Sublicense"]
    RussianText --> Permissions
    Permissions --> WarrantyDisclaimer["Provided AS IS without warranty"]
```

Sources: [LICENSE:1-14]()

---

## Authorship and Research Team

The codebase was developed by security researchers specializing in hardware and firmware security, affiliated with Positive Technologies [README.md:25-36]().

* **Dmitry Sklyarov** (`@_Dmit`) — Primary author and developer [README.md:27]()
* **Mark Ermolov** (`@_markel___`) — Research team member [README.md:31]()
* **Maxim Goryachy** (`@h0t_max`) — Research team member [README.md:33]()

```
Title: "Research Team and Code Authorship Mapping"
mermaid
graph LR
    Team["Research Team"] --> Sklyarov["Dmitry Sklyarov unME11.py author"]
    Team --> Ermolov["Mark Ermolov Researcher"]
    Team --> Goryachy["Maxim Goryachy Researcher"]
    Sklyarov --> Affiliation["Positive Technologies"]
    Ermolov --> Affiliation
    Goryachy --> Affiliation
```

Sources: [README.md:25-36]()

---

## Related Research and References

The development of `unME11` is closely tied to public security research concerning Intel Management Engine (ME) 11.x architectures, static analysis methodologies, and debugging interfaces [README.md:19-24]().

* **Intel ME: The Way of the Static Analysis**: Presented at TROOPERS17, covering structural breakdown and analysis techniques for Intel ME firmware [README.md:21(), README.md:41()]().
* **Intel DCI Secrets**: Presented at HITB SECCONF 2017 Amsterdam, detailing Direct Connect Interface access and debugging secrets [README.md:23(), README.md:42()]().

```
Title: "Research Papers to Firmware Parsing Ecosystem"
mermaid
graph TD
    Research["Security Research Foundation"] --> Troopers["Intel ME: The Way of the Static Analysis TROOPERS17"]
    Research --> Hitb["Intel DCI Secrets HITB SECCONF 2017"]
    Troopers --> UnME11["unME11 Firmware Unpacker"]
    Hitb --> UnME11
    UnME11 --> PythonScript["unME11.py Parser Logic"]
    UnME11 --> HuffDec["HuffDec11 Decompression Subsystem"]
```

Sources: [README.md:19-24]()

---

# Page: Firmware Parsing Architecture

# Firmware Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



The firmware parsing architecture of `unME11` is responsible for ingesting raw Intel ME 11.x firmware images, systematically decoding binary headers, traversing partition tables and directories, validating cryptographic structures, and building an in-memory object graph of partitions, modules, manifests, and metadata extensions. 

The parsing pipeline begins by wrapping the raw binary blob in a `StructReader` instance (`[unME11.py:34-39]()`), which tracks byte offsets and unpacks structured headers using Python's `struct` module. From there, the parser searches for partition markers, extracts code directories, and processes individual firmware components.

Sources: `[unME11.py:1-40]()`

## 2.1 Binary Structure Parsing (StructReader)

The foundation of all binary parsing in `unME11` is the `StructReader` class (`[unME11.py:34-73]()`). It maintains an internal byte array (`ab`), an absolute base offset (`base`), a current cursor offset (`o`), and an endianness specifier (`cE`, defaulting to little-endian `"<"`). `StructReader` provides methods for bounds-checked data slicing (`getData` at `[unME11.py:44-47]()`) and declarative structure unpacking (`read` at `[unME11.py:49-69]()`), which validates unpacked fields against expected constant values or allowed lists.

For comprehensive details on field unpacking conventions, offset tracking, bounds assertions (`sizeLeft` at `[unME11.py:41-42]()`, `done` at `[unME11.py:71-72]()`), and validation helpers like `BitFields` (`[unME11.py:27-29]()`), see [Binary Structure Parsing (StructReader)](#2.1).

Sources: `[unME11.py:27-73]()`

## 2.2 Flash Partition Table (FPT)

Intel ME 11 firmware images are organized around the Flash Partition Table, located by scanning the image for the `$FPT` magic marker. The FPT parser identifies the `FPT_HEADER` and iterates through the `FPT_Entry` array to locate distinct firmware regions and partitions (such as `FTPR`, `NFTP`, `RBEP`, etc.). 

Each entry defines a partition's name, offset, length, and attributes (e.g., `FPT_AREATYPE_CODE` at `[unME11.py:130]()`). The parsing logic extracts these physical regions for subsequent deep-dive analysis. For full details on marker discovery, header layouts, entry structures, and region dumping, see [Flash Partition Table (FPT)](#2.2).

Sources: `[unME11.py:128-133]()`

## 2.3 Code Partition Directory (CPD)

Code and data partitions within the firmware contain a Code Partition Directory (CPD), identified by the `$CPD` marker. The CPD structure consists of a `CPD_HEADER` followed by an array of `CPD_Entry` items that point to individual firmware modules, manifests (`.man`), and metadata (`.met`) blobs.

The CPD parser associates each module entry with its corresponding cryptographic manifest and metadata extensions. For details on CPD marker scanning, header definitions, entry parsing, and module extraction, see [Code Partition Directory (CPD)](#2.3).

Sources: `[unME11.py:17-23]()`

### 2.3.1 Manifests and Cryptographic Verification

Firmware modules in CPD partitions are bound to a `MANIFEST_HEADER` and a `CRYPTO_BLOCK`. These blocks contain RSA public keys, exponents, signatures, and SHA-256 hashes. `unME11` validates these signatures against a built-in array of trusted public key hashes, `aPubKeyHash` (`[unME11.py:74-83]()`).

For details on manifest parsing, cryptographic block layouts, RSA signature verification, and public key hash validation, see [Code Partition Directory (CPD)](#2.3).

Sources: `[unME11.py:74-83]()`

### 2.3.2 Metadata Extensions

Modules and partitions are accompanied by metadata extensions parsed via subclasses of the `Extension` base class (`[unME11.py:148-166]()`). The base class provides standard methods for banner generation (`Banner` at `[unME11.py:152-154]()`), item printing (`PrintItems` at `[unME11.py:156-157]()`), and item loading (`LoadItems` at `[unME11.py:159-166]()`). 

Concrete extension types—such as `System_Info_Ext` (`[unME11.py:176-190]()`)—define specific byte layouts for platform attributes, UMA sizes, and initialization scripts. For a complete list of extension handlers and concrete types, see [Code Partition Directory (CPD)](#2.3).

Sources: `[unME11.py:148-190]()`

## Parsing Architecture Object Graph

Title: "Firmware Parsing Architecture Object Graph"
```mermaid
graph TD
  Image[("FirmwareImageBytes")] -->|PassedTo| StructReader["StructReader"]
  StructReader -->|LocatesMarker| FPT["FlashPartitionTable"]
  FPT -->|Contains| FPTEntry["FPT_Entry"]
  FPTEntry -->|PointsTo| CPD["CodePartitionDirectory"]
  CPD -->|Contains| CPDEntry["CPD_Entry"]
  CPDEntry -->|LinksTo| Module["FirmwareModule"]
  CPDEntry -->|LinksTo| Manifest["MANIFEST_HEADER"]
  CPDEntry -->|LinksTo| Metadata["ExtensionSubclass"]
  Manifest -->|VerifiedAgainst| PubKeyHash["aPubKeyHash"]
  Metadata -->|InheritsFrom| BaseExt["Extension"]
```
Sources: `[unME11.py:34-190]()`

## Parsing Control Flow

Title: "Parsing Control Flow and Class Interactions"
```mermaid
graph LR
  Main["unME11Script"] -->|Init| Globals["Globals"]
  Main -->|WrapBytes| StructReader["StructReader"]
  StructReader -->|UnpackHeader| Header["FPT_CPD_Headers"]
  Header -->|Dispatch| ExtParse["Extension_LoadItems"]
  ExtParse -->|Instantiate| SysInfo["System_Info_Ext"]
  SysInfo -->|Validate| Check["StructReader_done"]
```
Sources: `[unME11.py:17-190]()`

---

# Page: Binary Structure Parsing (StructReader)

# Binary Structure Parsing (StructReader)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



## Purpose and Scope

This section documents the binary structure parsing subsystem implemented in `unME11.py`. The `StructReader` helper class provides a structured, declarative mechanism for unpacking packed binary structures, enforcing structural invariants, validating magic numbers or expected field values, and tracking absolute and relative offsets within Intel ME firmware binary blobs.

Sources: [unME11.py:34-73]()

---

## `StructReader` Architecture and Core API

The `StructReader` class encapsulates a binary byte array or string (`ab`), a base offset (`base`), a current traversal offset (`o`), and an endianness indicator (`isLE`).

```
+-------------------------------------------------------------+
|                     StructReader Class                      |
|  - ab: str / bytearray                                      |
|  - base: int (base offset)                                  |
|  - o: int (current offset)                                  |
|  - cE: str ("<" for Little Endian, ">" for Big Endian)      |
+-------------------------------------------------------------+
       |
       +---> __init__(ab, base=0, isLE=True) [unME11.py:35-40]()
       +---> sizeLeft() [unME11.py:41-42]()
       +---> getData(o, cb) [unME11.py:44-48]()
       +---> read(obj, stDef, o=None) [unME11.py:49-69]()
       +---> done() [unME11.py:71-73]()
```

### Key Methods

- **`__init__(self, ab, base=0, isLE=True)`**: Initializes the reader with a byte container `ab`, an optional `base` address offset, and an endianness flag (`isLE`, defaulting to Little Endian). Sets the current offset `self.o` to `self.base`.
- **`sizeLeft(self)`**: Returns the number of unread bytes remaining in the underlying byte buffer (`len(self.ab) - self.o`).
- **`getData(self, o, cb)`**: Retrieves a slice of length `cb` starting at absolute offset `o + self.base`, performing bounds checking against the length of `ab`.
- **`read(self, obj, stDef, o=None)`**: Unpacks a sequence of fields defined by `stDef` into target object `obj`. It updates `self.o` and validates any expected field values.
- **`done(self)`**: Asserts that the entire underlying buffer has been consumed (`len(self.ab) == self.o`), catching trailing unparsed bytes.

Sources: [unME11.py:34-73]()

---

## Field Unpacking Conventions and Validation

Structure definitions (`stDef`) passed to `StructReader.read()` are lists or tuples of field descriptors. Each descriptor typically takes the form `(name, format)` or `(name, format, expected_value)`.

### Unpacking Flow

```mermaid
graph TD
    A["StructReader.read(obj, stDef, o)"] --> B["Iterate fldDef in stDef"]
    B --> C["Construct format string: fmt = self.cE + fldDef[1]"]
    C --> D["val, = struct.unpack_from(fmt, self.ab, o)"]
    D --> E{"Length of fldDef == 3?"}
    E -- Yes --> F["Compare val against expected value(s)"]
    F -- Mismatch --> G["Log warning to sys.stderr / assert fail"]
    F -- Match --> H["setattr(obj, name, val)"]
    E -- No --> H
    H --> I["o += struct.calcsize(fmt)"]
    I --> J{"More fields?"}
    J -- Yes --> B
    J -- No --> K["Update self.o = o"]
```

Sources: [unME11.py:49-70]()

### Validation Rules

When a third element is present in a field definition (`fldDef`), `StructReader` validates the unpacked `val`:
- If `expected` is a `list` or `tuple`, it checks whether `val` is contained within the collection. If not, a warning is printed to `sys.stderr`.
- If `expected` is a scalar, it checks `val != expected`. String values are formatted as hex strings for error reporting; other types use `repr()`. In strict mode or matching checks, equality assertions are enforced [unME11.py:56-66]().

Sources: [unME11.py:49-70]()

---

## Helper Utilities (`BitFields` and `ListTrueBools`)

In addition to `StructReader`, `unME11.py` provides utility functions for parsing packed bitfields and boolean attributes from integer values:

- **`BitFields(obj, val, bitDef)`**: Iterates over a bitfield definition list (`(name, lo, hi)`) and uses an internal helper `bitf(val, lo, hi)` to extract bit ranges, setting attributes on `obj` via `setattr()` [unME11.py:27-30]().
- **`ListTrueBools(obj, bitDef)`**: Filters and returns a list of attribute names from `bitDef` whose values evaluate to true on `obj` [unME11.py:31-33]().

Sources: [unME11.py:27-33]()

---

## Integration with Firmware Extensions

`StructReader` is heavily utilized when parsing complex variable-length metadata extensions, such as `System_Info_Ext`. The base `Extension` class provides `LoadItems()` which instantiates concrete extension parsers using a `StructReader` instance [unME11.py:159-167]().

```mermaid
graph TD
    A["Extension.LoadItems(stR, cls, cnt)"] --> B["Create cls instance with stR"]
    B --> C["System_Info_Ext.__init__(ab)"]
    C --> D["stR = StructReader(ab)"]
    D --> E["stR.read(self, SYSTEM_INFO_EXTENSION)"]
    E --> F["stR.done()"]
```

Sources: [unME11.py:159-167](), [unME11.py:176-190]()

---

# Page: Flash Partition Table (FPT)

# Flash Partition Table (FPT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This page details the Flash Partition Table (FPT) subsystem within `unME11`. The FPT serves as the primary index table for Intel Management Engine (ME 11.x) firmware images, locating critical regions, partitions (such as code and data areas), and metadata blocks. The FPT subsystem relies on binary scanning for the `$FPT` magic signature, structural parsing via `StructReader` [unME11.py:34-73], and subsequent partition extraction.

Sources: [unME11.py:1-190]()

---

## FPT Marker Discovery and Header Parsing
Intel ME 11 firmware images embed a Flash Partition Table header prefixed by the ASCII marker `$FPT` (`0x5F505446`). The parsing routine scans the binary image data to locate this signature. Once discovered, the header fields—including partition counts, header lengths, and checksums—are unpacked using the `StructReader` helper class [unME11.py:34-73].

`StructReader` provides bounds checking via `sizeLeft()` [unME11.py:41-42], safe data slicing via `getData()` [unME11.py:44-48], and structured unpacking with validation rules via `read()` [unME11.py:49-69]. 

```mermaid
graph TD
    A["FirmwareBinary"] -->|Scan| B["FPT_Marker_Search"]
    B -->|Found_$FPT| C["StructReader_Init"]
    C -->|Unpack_Header| D["FPT_HEADER"]
    D -->|Read_Entries| E["FPT_Entry_Array"]
```
*Diagram 1: FPT Discovery and Parsing Flow*

Sources: [unME11.py:34-73]()

---

## FPT Entry Array and Partition Types
Following the `FPT_HEADER`, the image contains an array of `FPT_Entry` structures. Each entry defines a specific partition or region within the firmware image, specifying attributes such as partition name, offset, length, and partition type definitions (e.g., `FPT_AREATYPE_CODE`, `FPT_AREATYPE_ROM`, `FPT_AREATYPE_DATA`) [unME11.py:128-132].

The unpacker processes these entries to isolate firmware partitions (such as CPD partitions or raw data blocks) for subsequent parsing stages like Code Partition Directory (CPD) extraction.

```mermaid
graph TD
    subgraph "Code Entity Space"
    SR["StructReader"]
    FH["FPT_HEADER"]
    FE["FPT_Entry"]
    DT["FPT_AREATYPE_CODE"]
    end
    A["RawImageBuffer"] -->|pass to| SR
    SR -->|reads| FH
    FH -->|iterates| FE
    FE -->|classifies| DT
```
*Diagram 2: FPT Code Entity Architecture*

Sources: [unME11.py:34-73](), [unME11.py:128-132]()

---

## Region Dumping and Extraction
Once the FPT entries are parsed and validated against expected structures, the unME11 engine dumps the corresponding regions from the firmware image buffer. Depending on the global configuration flags (`Globals` [unME11.py:17-23]), raw partitions or parsed sub-components are written to the output directory layout.

Sources: [unME11.py:17-23]()

---

# Page: Code Partition Directory (CPD)

# Code Partition Directory (CPD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



The Code Partition Directory (CPD) subsystem is responsible for parsing, cataloging, and extracting structured contents from code partitions within Intel ME 11.x firmware images. A CPD container organizes various system modules, cryptographic manifests (`.man`), and metadata files (`.met`) under a unified directory structure prefixed by the `$CPD` marker.

As a parent page, this document provides a high-level architectural overview of CPD discovery, header parsing, entry extraction, and module association. For detailed technical implementations, refer to the child pages:
- Manifest parsing and cryptographic validation: [Manifests and Cryptographic Verification](#2.3.1)
- Metadata extension parsing and registry handlers: [Metadata Extensions](#2.3.2)

---

## 1. CPD Overview and Binary Layout

The CPD structure is located within code regions discovered via the Flash Partition Table (FPT). The parser scans binary image segments for the `$CPD` signature to locate directory headers (`CPD_HEADER`) which precede an array of directory entries (`CPD_Entry`). 

Base parsing operations—such as little-endian integer unpacking, offset tracking, and bounds validation—are handled by the `StructReader` utility class [unME11.py:34-73]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["StructReader"] --> B["CPD_HEADER"]
    B --> C["CPD_Entry_Array"]
    C --> D["Module_Blobs"]
    C --> E["Manifest_Files"]
    C --> F["Metadata_Files"]
    end
    
    subgraph "Natural Language Space"
    G["Binary Stream"] --> H["CPD Marker Scan"]
    H --> I["Directory Header"]
    I --> J["Catalog Entries"]
    J --> K["Extracted Artifacts"]
    end

    A -.-> G
    B -.-> I
    C -.-> J
    D -.-> K
```

**Sources:** `[unME11.py:34-73]()`

---

## 2. CPD Header and Entry Parsing

A CPD structure begins with a header defining the number of entries, header length, and flags, followed immediately by a sequence of fixed-size entry records (`CPD_Entry`). Each entry specifies the name of the component, its offset within the partition, its size, compression type, and type flags.

The parsing pipeline utilizes `StructReader` to sequentially unpack these fields while ensuring that buffer bounds are strictly respected [unME11.py:41-73]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    SR["StructReader"] -->|read| HD["CPD_HEADER"]
    HD -->|loop| ENT["CPD_Entry"]
    ENT -->|extract| MOD["Module_Data"]
    end

    subgraph "Natural Language Space"
    S1["Raw Image Buffer"] --> S2["Parse Header"]
    S2 --> S3["Iterate Entries"]
    S3 --> S4["Unpack Attributes"]
    end

    SR -.-> S1
    HD -.-> S2
    ENT -.-> S3
    MOD -.-> S4
```

**Sources:** `[unME11.py:34-73]()`

---

## 3. Module and Metadata Association

Once CPD entries are parsed, unME11 associates each executable module with its corresponding cryptographic manifest (`.man`) and optional metadata extension file (`.met`). 

- **Manifests**: Every code module is paired with a manifest file containing cryptographic signatures and security attributes.
- **Metadata**: Extensions provide auxiliary configuration data, such as partition info, module attributes, and initialization scripts, parsed via extension subclasses derived from the base `Extension` class [unME11.py:148-167]().

For details on how extensions are parsed and registered, see [Metadata Extensions](#2.3.2). For details on signature verification, see [Manifests and Cryptographic Verification](#2.3.1).

**Sources:** `[unME11.py:148-167]()`

---

# Page: Manifests and Cryptographic Verification

# Manifests and Cryptographic Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section covers the parsing of module manifests, cryptographic blocks, RSA public keys, exponents, signatures, and the SHA-256 public key hash verification mechanism against trusted root hashes (`aPubKeyHash`) within the Intel ME 11.x firmware unpacking pipeline.

Sources: [unME11.py:1-190]()

---

## Trusted Public Key Hash Registry (`aPubKeyHash`)
Intel ME firmware images secure their components using cryptographic signatures verified against known root public keys. The `unME11` script maintains a hardcoded global array of trusted public key hashes, `aPubKeyHash`, containing 256-bit (32-byte) SHA-256 digests encoded as hexadecimal strings [unME11.py:74-83](). 

Each entry in `aPubKeyHash` is decoded from hexadecimal into binary representation upon initialization:
- Array length: 8 entries [unME11.py:74-83]().
- Hash algorithm: SHA-256 (32 bytes per entry).
- Usage: Validates the public key embedded within the firmware manifest against trusted platform roots.

Sources: [unME11.py:74-83]()

### Public Key Hash Verification Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Trusted Root Hashes"]
        B["Firmware Manifest Block"]
        C["SHA-256 Hash Check"]
    end

    subgraph "Code Entity Space"
        D["aPubKeyHash[unME11.py:74-83]"]
        E["StructReader[unME11.py:34-73]"]
        F["hashlib.sha256[unME11.py:2]"]
    end

    A --> D
    B --> E
    C --> F
    D --> C
    E --> C
```
Sources: [unME11.py:2-83]()

---

## Binary Struct Parsing Support (`StructReader`)
Cryptographic headers, manifests, and metadata structures are parsed from binary firmware blobs using the `StructReader` class [unME11.py:34-73](). `StructReader` provides stateful offset tracking, endianness control, and strict field validation against expected magic values or constants.

Key methods and attributes of `StructReader`:
- `__init__(self, ab, base=0, isLE=True)`: Initializes the byte array view `ab`, base offset, and little-endian (`<`) or big-endian (`>`) byte order [unME11.py:35-39]().
- `read(self, obj, stDef, o=None)`: Unpacks binary fields according to struct definitions (`stDef`), performs assertions or warnings if expected values do not match, and updates internal offset `self.o` [unME11.py:49-69]().
- `sizeLeft(self)`: Returns the number of unread bytes remaining in the buffer [unME11.py:41-42]().
- `done(self)`: Asserts that all bytes in the buffer have been successfully consumed [unME11.py:71-72]().

Sources: [unME11.py:34-73]()

### Struct Unpacking and Verification Flow
```mermaid
graph TD
    subgraph "Parsing Flow"
        S1["Initialize StructReader[unME11.py:35-39]"] --> S2["Read Field Definitions[unME11.py:49-55]"]
        S2 --> S3{"Expected Value Provided?[unME11.py:56]"}
        S3 -- Yes --> S4{"Match Expected?[unME11.py:58-62]"}
        S4 -- No --> S5["Log Mismatch Warning[unME11.py:60-65]"]
        S4 -- Yes --> S6["Set Object Attribute[unME11.py:67]"]
        S3 -- No --> S6
        S6 --> S7["Advance Offset[unME11.py:68]"]
        S7 --> S8{"Buffer Complete?[unME11.py:71-72]"}
    end
```
Sources: [unME11.py:34-73]()

---

# Page: Metadata Extensions

# Metadata Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section details the metadata extension parsing subsystem in `unME11`. Intel ME firmware manifests and modules contain extensible metadata blocks (extensions) identified by type IDs. The codebase processes these extensions using an object-oriented design anchored by the `Extension` base class and specialized concrete subclasses like `System_Info_Ext` [unME11.py:148-190]().

---

## Extension Base Class

The `Extension` class [unME11.py:148-167]() serves as the abstract base for all firmware metadata extensions. It standardizes common operations such as formatting extension banners, iterating over structured items, and loading binary payloads using `StructReader`.

- `NAME`: String identifier for the extension type.
- `TYPE`: Numeric identifier corresponding to the extension type field.
- `LIST`: Attribute name storing parsed record lists.
- `Banner(noSize=False)`: Generates a formatted string summary including extension type, name, and item counts [unME11.py:152-154]().
- `PrintItems(flog)`: Iterates and prints loaded extension items to a log file descriptor [unME11.py:156-157]().
- `LoadItems(stR, cls, cnt=None)`: Consumes binary data from a `StructReader` instance (`stR`), instantiating a target class (`cls`) either for a specified count (`cnt`) or until the stream buffer is exhausted [unME11.py:159-166]().

```mermaid
classDiagram
    direction TB
    class Extension {
        +String NAME
        +Int TYPE
        +String LIST
        +Banner(noSize) String
        +PrintItems(flog)
        +LoadItems(stR, cls, cnt)
    }
    class System_Info_Ext {
        +String NAME
        +Int TYPE
        +String LIST
        +Tuple SYSTEM_INFO_EXTENSION
        +__init__(ab)
    }
    Extension <|-- System_Info_Ext : inherits
```
*Sources: [unME11.py:148-190]()*

---

## Concrete Extension Types

### System Info Extension (`System_Info_Ext`)
The `System_Info_Ext` class [unME11.py:176-190]() parses system-level configuration parameters from manifest metadata (Extension Type `0`). It defines the `SYSTEM_INFO_EXTENSION` field mapping structure, which includes:
- `uma_size`: Minimum UMA size required for the SKU in bytes (`L`) [unME11.py:181]().
- `chipset_version`: Chipset version identifier (`L`) [unME11.py:182]().
- `img_default_hash`: SHA-256 hash of the default configuration file (`32s`) [unME11.py:183]().
- `pageable_uma_size`: Size of pageable UMA space in bytes (`L`) [unME11.py:184]().
- Reserved fields for alignment and future expansion (`Q`, `L`) [unME11.py:185-186]().

```mermaid
sequenceDiagram
    participant Main as unME11
    participant Ext as System_Info_Ext
    participant SR as StructReader

    Main->>Ext: __init__(ab)
    Ext->>SR: StructReader(ab)
    SR-->>Ext: stR instance
    Note over Ext,SR: Unpacks SYSTEM_INFO_EXTENSION fields
    Ext->>SR: read(self, SYSTEM_INFO_EXTENSION)
    SR-->>Ext: Populates attributes (uma_size, chipset_version, etc.)
```
*Sources: [unME11.py:34-73](), [unME11.py:148-190]()*

---

## Sources
- [unME11.py:34-73]()
- [unME11.py:148-190]()

---

# Page: Decompression Subsystem

# Decompression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HuffDec11.py](HuffDec11.py)
- [unME11.py](unME11.py)

</details>



The decompression subsystem is responsible for restoring firmware modules to their original binary form during extraction. Depending on the compression type specified in the module's metadata, the subsystem routes raw payloads through uncompressed handlers, external LZMA utilities, or the built-in Huffman decoder (`HuffDec11`).

Sources: [unME11.py:102-115](), [HuffDec11.py:45-154]()

---

## Compression Type Dispatch

Firmware modules within Code Partition Directories (CPD) can be stored in different states: uncompressed, Huffman-encoded, or LZMA-compressed. The main orchestrator inspects the compression type identifier and dispatches the payload to the appropriate reconstruction routine via `decompress()`.

```
flowchart TD
    subcode["Natural Language Space"]
    code["Code Entity Space"]

    subcode["Compression Dispatch"] --> code["unME11.py:decompress(data, compType, length)"]
    
    code -->|COMP_TYPE_NOT_COMPRESSED| raw["Return Raw Data\nunME11.py:103-104"]
    code -->|COMP_TYPE_LZMA| lzma["LZMA Decompression\nunME11.py:LZMA_decompress()"]
    code -->|COMP_TYPE_HUFFMAN| huff["Huffman Decoder\nHuffDecoder.decompress()"]
```
*Figure 1: Compression type dispatch bridging natural language concepts to `unME11.py` routines.*

Sources: [unME11.py:102-115](), [unME11.py:135-142]()

---

## Supported Compression Formats

The subsystem supports three primary compression modes defined by `COMP_TYPE_*` constants:

| Compression Constant | Value | Description | Handler / Code Reference |
|----------------------|-------|-------------|--------------------------|
| `COMP_TYPE_NOT_COMPRESSED` | `0` | Raw payload requiring no transformation | `unME11.py:103-104` |
| `COMP_TYPE_HUFFMAN` | `1` | Custom Huffman encoded blocks using internal static/dynamic tables | `HuffDec11.py:HuffDecoder.decompress()` |
| `COMP_TYPE_LZMA` | `2` | Standard LZMA stream requiring an external system binary | `unME11.py:LZMA_decompress()` |

Sources: [unME11.py:102-115](), [unME11.py:135-142]()

---

## Child Pages & Detailed Architecture

For deeper technical implementation details, refer to the following child pages:

- **Huffman Decoder (HuffDec11) (#3.1)**: Covers the `HuffDecoder` lifecycle, table asset loading from `huff11.bin`, `prepareMap` lookup array generation, bitstream traversal via `enumCW`, and 4KB chunk decompression.
- **LZMA and Chunked Module Handling (#3.2)**: Covers external `lzma` tool invocation across platforms, handling of `HUFF_chunks`, and overall compression type dispatch workflows during module extraction.

Sources: [HuffDec11.py:45-154](), [unME11.py:89-115]()

---

# Page: Huffman Decoder (HuffDec11)

# Huffman Decoder (HuffDec11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HuffDec11.py](HuffDec11.py)

</details>



## Purpose and Scope

The **Huffman Decoder** subsystem provides custom decompression for Huffman-compressed Intel ME 11.x firmware modules. Implemented entirely in `HuffDec11.py`, the core component is the `HuffDecoder` class [HuffDec11.py:45-154](). It handles initialization, decompression table loading, fast bitstream lookups via precomputed map arrays, and chunk-by-chunk block reconstruction.

As a parent page, this document provides a high-level overview of the `HuffDecoder` lifecycle and decoding pipeline. For low-level details regarding the zlib-compressed table asset layout (`huff11.bin`) and record structures, refer to the child page:
- For details, see [Huffman Table Asset (huff11.bin)](#3.1.1).

---

## Huffman Decoder Lifecycle and Initialization

The `HuffDecoder` lifecycle begins upon instantiation, where it immediately loads and unpacks precomputed Huffman translation tables from disk and prepares the fast lookup mapping array [HuffDec11.py:54-57]().

```mermaid
graph TD
    A["__init__"] -->|Open & Read| B["huff11.bin"]
    B -->|zlib.decompress| C["unpackTables"]
    C -->|HuffTabReader_bin| D["loadTable"]
    C -->|Populate adTab / dLen| E["prepareMap"]
    E -->|Build aMap| F["Ready for Decompression"]

    sub:HuffDec11.py:45-57
```
*Figure 1: Huffman Decoder initialization and table unpacking workflow.*

During initialization, `HuffDecoder.__init__` performs the following steps:
1. Locates and opens `huff11.bin` relative to the script directory [HuffDec11.py:51, 55]().
2. Decompresses the file contents using `zlib.decompress(..., -15)` to handle the raw deflate stream [HuffDec11.py:55]().
3. Passes the raw binary blob to `unpackTables`, which reads the table count and extracts individual table records [HuffDec11.py:76-87]().
4. Invokes `prepareMap()` to generate the bit-prefix lookup array `self.aMap` [HuffDec11.py:56, 94-114]().

Sources: `[HuffDec11.py:45-87]()`

---

## Table Loading and Structure

The decoder manages multiple decompression tables through `loadTable` and `unpackTables` [HuffDec11.py:58-87](). Each table record is parsed using `HuffTabReader_bin`, a generator that yields codeword tuples `(cw, cb, v)` [HuffDec11.py:15-24]().

- **`loadTable(items)`**: Validates uniqueness of codewords, records bit sequence lengths in `self.dLen`, and appends populated translation dictionaries to `self.adTab` [HuffDec11.py:58-75]().
- **`unpackTables(ab)`**: Unpacks the integer count of tables and iterates through each embedded table chunk [HuffDec11.py:76-87]().

For a detailed breakdown of the binary record format (`fmtRec = struct.Struct("<HB")`) and how tables are indexed by `iTab`, see [Huffman Table Asset (huff11.bin)](#3.1.1).

Sources: `[HuffDec11.py:15-87]()`

---

## Lookup Array Construction (`prepareMap`)

To avoid tree traversal overhead during decoding, `HuffDecoder` builds a flat lookup array (`self.aMap`) of size $2^{\text{maxBits}}$ via `prepareMap()` [HuffDec11.py:94-114](). 

```mermaid
graph TD
    A["prepareMap"] -->|Sort codewords by length| B["Determine minBits and maxBits"]
    B -->|Initialize aMap size 2**maxBits| C["Iterate through sorted codewords"]
    C -->|propagateMap| D["Create HuffNode instances"]
    D -->|Populate bit-index slots| E["Validation assert v is not None"]

    sub:HuffDec11.py:94-114
```
*Figure 2: Lookup array preparation pipeline.*

- **`propagateMap(node)`**: Takes a `HuffNode` and populates all matching bitmask indices in `self.aMap` corresponding to the codeword prefix [HuffDec11.py:88-93]().
- **`HuffNode`**: Encapsulates string codewords (`cw`), numeric encoded values (`w`), bit lengths (`nBits`), sequence lengths (`cb`), and table-specific lookup values (`av`) [HuffDec11.py:30-40]().

Sources: `[HuffDec11.py:30-40, 88-114]()`

---

## Bitstream Traversal and Chunk Decompression

Once initialized, firmware chunks are decompressed by traversing the bitstream and matching prefixes against the lookup array.

```mermaid
graph TD
    A["decompress"] -->|Parse chunk offsets & options| B["decompressChunk"]
    B -->|enumCW bitstream traversal| C["Fetch node from aMap"]
    C -->|Lookup table value node.av[iTab]| D["Append decoded bytes"]
    D -->|Check BLOCK_SIZE 0x1000| E["Return unpacked chunk"]

    sub:HuffDec11.py:116-154
```
*Figure 3: Chunk decompression and bitstream traversal architecture.*

Key methods in this pipeline include:
- **`enumCW(ab)`**: Reverses the input byte stream bits and yields `HuffNode` instances by indexing `self.aMap` with a bitmask window (`v & 0x7FFF`) [HuffDec11.py:116-125]().
- **`decompressChunk(ab, iTab)`**: Consumes codewords from `enumCW`, looks up translated byte sequences using table index `iTab`, and accumulates data until `BLOCK_SIZE` (`0x1000` bytes) is reached [HuffDec11.py:52, 126-135]().
- **`decompress(ab, length)`**: Orchestrates multi-chunk extraction by parsing chunk offset headers (`aOfs`) and compression option flags (`aOpt`), ensuring each extracted chunk matches `BLOCK_SIZE` [HuffDec11.py:137-154]().

Sources: `[HuffDec11.py:52, 116-154]()`

---

# Page: Huffman Table Asset (huff11.bin)

# Huffman Table Asset (huff11.bin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HuffDec11.py](HuffDec11.py)
- [huff11.bin](huff11.bin)

</details>



## Purpose and Scope
This page details the internal format and parsing mechanics of `huff11.bin`, the Huffman table asset utilized by the Intel ME 11.x decompression subsystem in unME11. It covers the zlib-compressed container structure, the record layout parsed by `HuffTabReader_bin`, and how multiple Huffman tables are indexed using the `iTab` parameter during chunk decompression.

---

## 1. Asset Container and Decompression Flow

The asset file `huff11.bin` stores the serialized Huffman tables required by `HuffDecoder` [HuffDec11.py:45-56]. During initialization, `HuffDecoder.__init__` loads `huff11.bin` from disk and decompresses the raw bytes using `zlib.decompress` with a window bits parameter of `-15` (raw deflate stream without zlib header) [HuffDec11.py:54-55].

The decompressed binary blob is subsequently parsed by `HuffDecoder.unpackTables` [HuffDec11.py:76-87], which iterates over the embedded sub-tables, unpacking their length and byte contents before passing them to `HuffTabReader_bin` [HuffDec11.py:15-25].

### Diagram: Table Asset Loading and Parsing Pipeline

```mermaid
graph TD
    A["huff11.bin"] --> B["zlib.decompress(fi.read(), -15)"]
    B --> C["HuffDecoder.unpackTables(ab)"]
    C --> D["fmtInt.unpack_from(ab) [n tables]"]
    D --> E["HuffTabReader_bin(data)"]
    E --> F["HuffDecoder.loadTable(items)"]
    F --> G["HuffDecoder.prepareMap()"]

    sub: "Code Entity Space"
    class A,B,C,D,E,F,G codeNode;
```
*Sources: [HuffDec11.py:1-87]*

---

## 2. Record Layout and `HuffTabReader_bin`

The `HuffTabReader_bin` function processes individual sub-table byte arrays (`ab`) by reading fixed-size binary records [HuffDec11.py:15-25]. 

Each record consists of a 16-bit unsigned integer (`w`) and an 8-bit unsigned integer (`cb`) packed in little-endian format (`<HB`) [HuffDec11.py:16]:
- **`w`**: Encoded codeword representation. Passed to `cwDec(w)` [HuffDec11.py:5-6] to generate the binary string codeword.
- **`cb`**: Length of the corresponding literal value `v` in bytes.
- **`v`**: The variable-length value slice immediately following the header (`ab[o:o+cb]`) [HuffDec11.py:21].

### Diagram: HuffTabReader Record Structure

```mermaid
graph LR
    subgraph Record["Struct <HB + Value"]
        W["w (2 bytes: uint16)"] -->|cwDec(w)| CW["String Codeword"]
        CB["cb (1 byte: uint8)"] -->|Slices v| V["v (cb bytes)"]
    end
```
*Sources: [HuffDec11.py:5-25]*

---

## 3. Table Indexing via `iTab`

`HuffDecoder` supports multiple distinct Huffman symbol tables within a single asset by maintaining an array of dictionaries (`self.adTab`) [HuffDec11.py:74, 79]. 

When `loadTable` parses each item generator yielded by `HuffTabReader_bin`, it populates a dictionary mapping string codewords to decompressed byte values (`d[cw] = v`), which is then appended to `self.adTab` [HuffDec11.py:61-74].

During block decompression (`decompressChunk`), each `HuffNode` references the decoded symbol across all tables using its `.av` array [HuffDec11.py:37, 126-135]. The target table index `iTab` (extracted from the chunk header options) selects the specific symbol value:

```python
v = node.av[iTab]
```
If `v` is `None`, an `Error` exception is raised, indicating an unknown sequence for that codeword in the specified table [HuffDec11.py:130-131].

### Diagram: Symbol Resolution Flow with iTab

```mermaid
graph TD
    A["decompressChunk(ab, iTab)"] --> B["enumCW(ab)"]
    B --> C["aMap lookup -> HuffNode"]
    C --> D["node.av[iTab]"]
    D --> E{v is None?}
    E -- Yes --> F["Raise Error"]
    E -- No --> G["Append v to output buffer"]
```
*Sources: [HuffDec11.py:126-135]*

---

# Page: LZMA and Chunked Module Handling

# LZMA and Chunked Module Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section covers the decompression subsystem's handling of LZMA-compressed firmware modules within `unME11`. Specifically, it details the platform-specific external `lzma` tool invocation via Python's `subprocess` module, the verification and stripping of Intel ME specific LZMA headers, and the central compression type dispatch mechanism implemented in `unME11.py`.

---

## External LZMA Tool Invocation
Intel ME 11.x firmware images frequently store modules in compressed formats to optimize partition space. For LZMA-compressed modules, `unME11` does not implement a native Python LZMA decoding algorithm; instead, it relies on an external system binary named `lzma`. 

The command-line arguments passed to the external process vary by host operating system, configured via the `args_lzma` dictionary [unME11.py:89-93]():

- **Windows**: `["lzma", "d", "-si", "-so"]` (Decompress, stream input, stream output)
- **Linux**: `["lzma", "-d"]` (Decompress)
- **Darwin (macOS)**: `["lzma", "-d"]` (Decompress, typically provided via `brew install xz` or MacPorts)

The function `LZMA_decompress(compdata)` manages the execution of this external binary [unME11.py:95-100]():

```python
def LZMA_decompress(compdata):
  process = subprocess.Popen(args_lzma, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
  output, errout = process.communicate(compdata)
  retcode = process.poll()
  if retcode: raise Error(errout)
  return output
```

### Diagram: Subprocess Execution Flow

```mermaid
graph TD
  subgraph CodeEntitySpace
    A["decompress()"] -->|compType=='lzma'| B["LZMA_decompress(compdata)"]
    B --> C["subprocess.Popen(args_lzma)"]
    C --> D["process.communicate(compdata)"]
    D --> E["OS lzma binary"]
    E --> F["process.poll()"]
    F -->|retcode != 0| G["raise Error(errout)"]
    F -->|retcode == 0| H["return output"]
  end
```
Sources: [unME11.py:89-100]()

---

## LZMA Header Validation and Slicing
Intel ME LZMA streams prepend custom header bytes before passing the payload to the standard LZMA decoder. The `decompress(data, compType, length)` function validates and strips these headers before invoking `LZMA_decompress()` [unME11.py:102-116]():

1. **Magic Number Check**: Verifies that the compressed byte string begins with the magic bytes `36004000` (hex representation) [unME11.py:105-109]().
2. **Padding Check**: Asserts that bytes at offsets 14 through 16 are null (`'\0\0\0'`) [unME11.py:110]().
3. **Payload Reconstruction**: Slices out the proprietary header fields by combining `data[:14]` and `data[17:]` before passing the stream to `LZMA_decompress` [unME11.py:111]().

```python
  elif "lzma" == compType:
    if not data.startswith("36004000".decode("hex")):
      print >>sys.stderr, "- Bad LZMA[0x%X] header %s" % (len(data), data[:17].encode("hex"))
      return None
    assert data.startswith("36004000".decode("hex"))
    assert '\0\0\0' == data[14:17]
    return LZMA_decompress(data[:14] + data[17:])
```
Sources: [unME11.py:102-116]()

---

## Compression Type Dispatch
Module extraction routines delegate extraction formatting to the `decompress()` dispatcher [unME11.py:102-116](). Compression types are mapped via integer constants to string identifiers (`dCompType`) [unME11.py:134-142]():

| Constant Name | Integer Value | Mapped String Type | Handler / Action |
| :--- | :--- | :--- | :--- |
| `COMP_TYPE_NOT_COMPRESSED` | `0` | `None` | Returns raw `data` untouched [unME11.py:103-104]() |
| `COMP_TYPE_HUFFMAN` | `1` | `"huff"` | Dispatches to `g.HuffDecoder.decompress(data, length)` [unME11.py:112-113]() |
| `COMP_TYPE_LZMA` | `2` | `"lzma"` | Strips header and invokes `LZMA_decompress()` [unME11.py:105-111]() |

### Diagram: Compression Dispatch Logic

```mermaid
graph TD
  subgraph CodeEntitySpace
    A["decompress(data, compType, length)"] --> B{"compType"}
    B -->|None| C["Return Raw Data"]
    B -->|'lzma'| D["Verify Header 36004000"]
    D --> E["LZMA_decompress()"]
    B -->|'huff'| F["g.HuffDecoder.decompress()"]
    B -->|Other| G["raise Error(Invalid compType)"]
  end
```
Sources: [unME11.py:89-142]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HuffDec11.py](HuffDec11.py)
- [huff11.bin](huff11.bin)
- [unME11.py](unME11.py)

</details>



## Purpose and Scope
This section provides precise definitions of key terms, data structures, and architectural components specific to Intel Management Engine (ME) 11.x firmware images and the `unME11` codebase. Each entry details the technical definition, its role within the parsing and decompression pipelines, and direct code pointers to facilitate navigation through the repository.

Sources:
- `unME11.py:1-1440`
- `HuffDec11.py:1-156`

---

## Core Firmware Structures

### Flash Partition Table (FPT)
The primary directory table located near the beginning of an Intel ME firmware image. It is discovered by scanning for the `$FPT` ASCII signature. The FPT defines the boundaries, attributes, and locations of various flash partitions (such as FTPR, ROMB, etc.) within the ME region.
- **Code pointers:** `unME11.py`

### Code Partition Directory (CPD)
A subdirectory structure embedded within firmware partitions (such as the main firmware partition FTPR). Discovered via the `$CPD` marker, it organizes individual modules, manifests (`.man`), and metadata (`.met`) items.
- **Code pointers:** `unME11.py`

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Flash Partition Table"]
        B["Code Partition Directory"]
    end
    subgraph "Code Entity Space"
        C["StructReader unME11.py"]
        D["FPT Marker $FPT"]
        E["CPD Marker $CPD"]
    end
    A --> D
    B --> E
    D --> C
    E --> C
```
*Figure 1: Firmware structure mapping to parsing entities.*

Sources:
- `unME11.py:1-190`

---

## Cryptography and Manifests

### Manifest (`.man`)
A cryptographic binary header prepended to code partition modules. It contains RSA public keys, signatures, a cryptographic block, and an array of extension structures. Manifests are verified against trusted platform keys during firmware validation.
- **Code pointers:** `unME11.py`

### `aPubKeyHash`
A Python list containing 256-bit (32-byte) SHA-256 hashes of authorized Intel ME public keys encoded in hexadecimal format. These hashes are used to validate the authenticity of module manifests during image inspection.
- **Code pointers:** `unME11.py:74-83`

Sources:
- `unME11.py:34-83`

---

## Metadata and Extensions

### Metadata (`.met`)
A binary descriptor file associated with CPD modules that defines module attributes, memory requirements, execution parameters, and loading flags.
- **Code pointers:** `unME11.py`

### Extensions
Structured data appended to partition and module manifests, represented programmatically in the codebase as subclasses inheriting from the base `Extension` class (e.g., `System_Info_Ext`, `Init_Script_Ext`). They encapsulate modular configuration parameters like UMA size requirements and chipset versions.
- **Code pointers:** `unME11.py:148-190`

Sources:
- `unME11.py:148-190`

---

## Decompression and Huffman Subsystem

### `iTab`
An integer index specifying which Huffman decoding table to use among the multiple tables loaded from the Huffman table asset (`huff11.bin`). It is extracted from the chunk options header and dictates the active value dictionary `adTab[iTab]` during decompression.
- **Code pointers:** `HuffDec11.py:126-135`

### `BLOCK_SIZE`
A constant defining the standard uncompressed chunk size for Huffman-compressed modules, fixed at `0x1000` bytes (4 Kilobytes).
- **Code pointers:** `HuffDec11.py:52`

### `aMap`
A precomputed lookup array generated by `prepareMap()` (`[HuffDec11.py:94-114]()`) that maps variable-length bitstream prefixes to `HuffNode` objects, enabling $O(1)$-like bitstream translation during Huffman decoding.
- **Code pointers:** `HuffDec11.py:94-114`

### Codeword (`cw`)
A variable-length binary prefix code string used in Huffman-compressed module streams. Helper functions `cwDec` and `cwEnc` convert between 16-bit packed integer values and string-based bit representations.
- **Code pointers:** `HuffDec11.py:5-10`

### `HUFF_chunks`
The chunked data layout structure utilized by Huffman-compressed modules, where individual 4KB blocks are compressed independently, prefixed with offset and option tables, and decoded iteratively.
- **Code pointers:** `HuffDec11.py:137-154`

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Huffman Table Index iTab"]
        B["Lookup Array aMap"]
        C["Codeword cw"]
        D["Chunked Stream HUFF_chunks"]
    end
    subgraph "Code Entity Space"
        E["HuffDecoder.decompressChunk HuffDec11.py:126"]
        F["HuffDecoder.prepareMap HuffDec11.py:94"]
        G["cwDec HuffDec11.py:5"]
        H["HuffDecoder.decompress HuffDec11.py:137"]
    end
    A --> E
    B --> E
    C --> G
    D --> H
```
*Figure 2: Decompression terminology mapped to Huffman decoder functions.*

Sources:
- `HuffDec11.py:1-156`

---

## Parsing Utilities

### `StructReader`
A utility helper class responsible for sequential binary stream parsing. It manages offset tracking (`o`), base addresses (`base`), endianness (`isLE`), field unpacking definitions (`stDef`), and strict bounds assertions.
- **Code pointers:** `unME11.py:34-73`

Sources:
- `unME11.py:34-73`