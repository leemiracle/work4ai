# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [docs/cameras.txt](docs/cameras.txt)
- [heif.md](heif.md)
- [parse_cr3.py](parse_cr3.py)
- [readme.md](readme.md)

</details>



The `canon_cr3` repository provides comprehensive reverse-engineering documentation and Python tooling for inspecting, parsing, and extracting assets from Canon's modern image and video formats, including CR3 raw files, Cinema Raw Light (`.CRM`), and Canon HEIF (`.HIF`) containers [readme.md:1-96, heif.md:1-23]. Built on top of the ISO Base Media File Format (ISOBMFF) (ISO/IEC 14496-12), the tooling decodes proprietary structures such as Canon custom boxes (`CNCV`, `CTBO`, `CMP1`, `CTMD`) and interfaces directly with the `crx` codec internals [readme.md:80-92].

For details on installation, CLI usage, and test assets, see [Getting Started](#1.1). For an overview of the directory layout and repository contents, see [Repository Map](#1.2).

```mermaid
graph TD
    sub5["CLI Entrypoint"]
    sub5 --> parse_cr3["parse_cr3.py"]
    
    sub1["Core Parser Modules"]
    parse_cr3 --> tiff["CRaw3/TiffIfd.py"]
    parse_cr3 --> crx["CRaw3/Crx.py"]
    parse_cr3 --> ctmd["CRaw3/Ctmd.py"]
    parse_cr3 --> jpeg["CRaw3/Jpeg.py"]
    parse_cr3 --> cr2["CRaw3/Cr2.py"]

    sub2["File Formats Supported"]
    parse_cr3 --> cr3["CR3 Raw Container"]
    parse_cr3 --> crm["CRM Cinema Raw"]
    heif["heif.md"] --> hif["HEIF / HIF Container"]

    classDef default stroke:#000,fill:none;
```
*Sources: [readme.md:1-128](), [heif.md:1-25](), [parse_cr3.py:1-484]()*

The architecture integrates container navigation with specialized decoders for metadata (`CMT1`-`CMT4`), timed metadata (`CTMD`), and proprietary wavelet/lossless compression components (`CMP1`, `CRAW`) [readme.md:100-182, parse_cr3.py:30-66].

```mermaid
graph LR
    subgraph "Container Layer"
        F["ftyp box"] --> M["moov container"]
        M --> U["uuid / CTBO box"]
        U --> MDAT["mdat payload"]
    end

    subgraph "Code Entity Space"
        M -->|calls| MOOV_FN["moov() parse_cr3.py"]
        U -->|calls| CTBO_FN["ctbo() parse_cr3.py"]
        MDAT -->|routes| CTMD_CLASS["Ctmd CRaw3/Ctmd.py"]
        MDAT -->|routes| CRX_CLASS["Crx CRaw3/Crx.py"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: [readme.md:150-193](), [parse_cr3.py:68-152]()*, [CRaw3/Ctmd.py]()

## Getting Started

To install dependencies, execute scripts, and learn about licensing requirements under the GNU General Public License v3 (GPLv3), refer to the dedicated child page.

For details, see [Getting Started](#1.1).

*Sources: [LICENSE:1-138](), [parse_cr3.py:1-10]()*, [readme.md:1-10]

## Repository Map

The repository is structured into specific directories holding documentation, legacy tooling, output dumps from various camera models, and sample files. 

For details, see [Repository Map](#1.2).

*Sources: [readme.md:1-44](), [docs/cameras.txt:1-12]()*, [.gitignore:1-2]

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [parse_cr3.py](parse_cr3.py)
- [samples/IMG_0482_raw.CR3](samples/IMG_0482_raw.CR3)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This page provides comprehensive technical instructions for installing the `canon_cr3` package, executing the primary command-line tool `parse_cr3.py`, utilizing sample raw files located in `samples/`, and understanding the project's legal distribution under the GNU General Public License v3 (GPLv3).

---

## 1. Package Installation and Setup

The repository includes a standard setuptools configuration script `setup.py` that defines the `canon_cr3` package metadata, dependencies, and distribution parameters. 

### Installation Procedure
To install the package locally in editable or standard mode, invoke `setuptools` via Python:

```bash
python setup.py install
```

The setup script specifies the package name as `canon_cr3`, version `13mar2019`, and assigns the GPLv3 license [setup.py:23-32]().

Diagram: Setup and Packaging Flow
```mermaid
graph TD
    A["Developer Environment"] -->|Runs| B["setup.py"]
    B -->|Defines Metadata| C["Package: canon_cr3"]
    B -->|Registers Module| D["version: 13mar2019"]
    B -->|Assigns License| E["GPLv3"]
    C --> F["Python Site-Packages"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [setup.py:1-32]()*

---

## 2. Running `parse_cr3.py` and CLI Architecture

The core utility script for inspecting Canon CR3, CRM, and legacy CR2 files is `parse_cr3.py`. It provides command-line options via Python's `optparse` module [parse_cr3.py:10]() and dispatches parsing routines based on ISOBMFF (ISO Base Media File Format) box identifiers.

### Command-Line Execution and Options
The script parses command-line arguments using an `OptionParser` instance [parse_cr3.py:10]() to control verbosity, execution paths, and specific metadata extraction tasks. Key functions invoked during execution include:
- `ftyp()`: Parses major and compatible brands [parse_cr3.py:69-76]().
- `moov()`: Handles movie container elements [parse_cr3.py:78-80]().
- `uuid()`: Extracts Canon custom UUID boxes [parse_cr3.py:82-86]().
- `ctbo()`: Parses the Canon Track Box Offset table [parse_cr3.py:139-152]().
- `craw()` / `cmp1()`: Unpacks raw sensor geometry and compression parameters [parse_cr3.py:179-202]().

Diagram: CLI Execution and Box Dispatcher
```mermaid
graph TD
    A["CLI Input: parse_cr3.py"] -->|Configures via| B["OptionParser"]
    B -->|Reads File Stream| C["ISOBMFF Container"]
    C -->|Dispatches Box| D{"Box Type?"}
    D -->|ftyp| E["ftyp()"]
    D -->|moov| F["moov()"]
    D -->|uuid| G["uuid()"]
    D -->|CTBO| H["ctbo()"]
    D -->|CRAW| I["craw()"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [parse_cr3.py:10-202]*

---

## 3. Sample Files and Test Assets (`samples/`)

The repository includes curated raw image samples, such as `samples/IMG_0482_raw.CR3` captured from a Canon EOS M50 [samples/IMG_0482_raw.CR3:2](). 

### Asset Structure
When loaded by `parse_cr3.py`, sample files expose a hierarchical layout of ISOBMFF boxes and Canon proprietary tags:
- **Container Header**: `ftyp` (brand `crx `) followed by `moov` and `uuid` boxes [samples/IMG_0482_raw.CR3:1]().
- **Metadata Sub-boxes**: `CNCV` (version string), `CCTP`, `CCDT`, and `CTBO` offset indexes [samples/IMG_0482_raw.CR3:1]().
- **Image Metadata Blocks**: `CMT1`, `CMT2`, `CMT3`, and `CMT4` containing embedded TIFF/EXIF structures and camera identifiers (e.g., "Canon EOS M50", lens info, firmware version) [samples/IMG_0482_raw.CR3:2-6]().

| File Path | Description | Key Components |
| :--- | :--- | :--- |
| `samples/IMG_0482_raw.CR3` | Canon EOS M50 Raw File | `ftyp`, `moov`, `uuid`, `CNCV`, `CTBO`, `CMT1-4` |

*Sources: [samples/IMG_0482_raw.CR3:1-18]*

---

## 4. Licensing and Legal Terms (GPLv3)

The project is distributed under the terms of the GNU General Public License version 3 (GPLv3) [LICENSE:1-3](). 

### Key Provisions
- **Copyleft Enforcement**: Modified versions of `canon_cr3` must also be released under GPLv3, ensuring source availability for downstream users [LICENSE:31-38]().
- **Warranty Disclaimer**: The software is provided without warranty of any kind, explicit or implied [LICENSE:44-48]().

*Sources: [LICENSE:1-138](), [setup.py:5-16]*

---

# Page: Repository Map

# Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cameras.txt](docs/cameras.txt)
- [exiftool/readme.TXT](exiftool/readme.TXT)
- [heif.md](heif.md)
- [output/m50.txt](output/m50.txt)
- [readme.md](readme.md)
- [samples/canon_eos_m50_02.cr3](samples/canon_eos_m50_02.cr3)

</details>



The purpose of this page is to provide a comprehensive architectural tour of the `canon_cr3` repository structure [readme.md:1-100](). It details the contents and responsibilities of each primary directory (`docs/`, `exiftool/`, `output/`, `samples/`, `CRaw3/`, and `tests/`) and maps them to their corresponding code entities and data flows.

---

## 1. Directory Structure Overview

The repository is organized into core library packages, reference datasets, format documentation, and regression assets.

```mermaid
graph TD
    Root["Root Repository"] --> CRaw3["CRaw3/ (Python Library)"]
    Root --> Docs["docs/ (Format Docs & Camera Tables)"]
    Root --> ExifTool["exiftool/ (ExifTool Verbose Reference Dumps)"]
    Root --> Output["output/ (Recorded CLI Parsing Dumps)"]
    Root --> Samples["samples/ (Raw CR3, CRM, and HEIF Binaries)"]
    Root --> Tests["tests/ (Automated API & Unit Tests)"]

    CRaw3 --> TiffIfd["TiffIfd Module"]
    CRaw3 --> Crx["Crx Codec Module"]
    CRaw3 --> Ctmd["Ctmd Timed Metadata Module"]
    Docs --> Cameras["cameras.txt"]
    Output --> M50Dump["m50.txt"]
    Samples --> M50Sample["canon_eos_m50_02.cr3"]

    subgraph "Code Entities"
    TiffIfd
    Crx
    Ctmd
    end

    subgraph "Reference Data"
    Cameras
    M50Dump
    M50Sample
    end
```
Sources: [readme.md:1-120](), [docs/cameras.txt:1-12](), [output/m50.txt:1-113]()

---

## 2. Tour of Key Directories

### 2.1 The `CRaw3/` Directory
The `CRaw3/` directory houses the core Python library implementation responsible for parsing ISOBMFF containers, decoding CRX compression streams, interpreting TIFF/EXIF/MakerNotes structures, and extracting Canon Timed Metadata (CTMD). 
* **Implementation Role**: Provides modular parser classes consumed by top-level runner scripts like `parse_cr3.py`.
* **Sub-modules**: Includes parsing logic for TIFF Image File Directories (`TiffIfd`), CRX tile/plane subbands (`Crx`), and timed metadata records (`Ctmd`).

Sources: [readme.md:80-120]()

### 2.2 The `docs/` Directory
The `docs/` directory contains markdown specifications, format notes, and hardware compatibility tables.
* **`docs/cameras.txt`**: Maps Canon camera model IDs, market names, release dates, sensor sizes, sensor technology, and image processors (Digic 8 vs Digic X) [docs/cameras.txt:1-12](). For instance, it records model `0x00000412` as the EOS M50 (released 04/2018, APS-C CMOS, Digic 8) and `0x80000428` as the EOS 1DX Mark III (released 01/2020, FF CMOS, Digic X) [docs/cameras.txt:2-12]().
* **`heif.md`**: Documents the internal structure of Canon High Efficiency Image File Format (.HIF) containers, detailing `meta`, `iprp`, `ipco` (`hvcC`, `ispe`, `colr`, `pixi`, `irot`), and item data mapping (`iloc`) [heif.md:20-140]().

Sources: [docs/cameras.txt:1-12](), [heif.md:1-140]()

### 2.3 The `exiftool/` Directory
The `exiftool/` directory stores reference verbose diagnostic outputs generated using Phil Harvey's ExifTool [exiftool/readme.TXT:1-2]().
* **`exiftool/readme.TXT`**: Documents the exact command used to generate the reference dumps (`"exiftool(-k).exe" -v3 canon_eos_m50_*.cr3`) [exiftool/readme.TXT:1-2](). These dumps serve as ground-truth cross-references for custom UUID boxes, tag values, and maker notes structure.

Sources: [exiftool/readme.TXT:1-2]()

### 2.4 The `output/` Directory
The `output/` directory contains pre-recorded text output files from the `parse_cr3.py` CLI utility across various camera bodies (e.g., `output/m50.txt`) [output/m50.txt:1-113]().
* **`output/m50.txt`**: Records the exact box hierarchy, offset table (`CTBO`), track descriptions (`trak`, `stsd`, `CRAW`, `CMP1`, `CDI1`, `IAD1`), and box sizes parsed from Canon EOS M50 sample files [output/m50.txt:1-113](). It is used heavily for regression testing against parser updates.

Sources: [output/m50.txt:1-113]()

### 2.5 The `samples/` Directory
The `samples/` directory holds binary raw files (CR3, CRM, HEIF) contributed by users for reverse-engineering and parser validation [readme.md:27-43]().
* **`samples/canon_eos_m50_02.cr3`**: A sample Canon EOS M50 raw file [samples/canon_eos_m50_02.cr3:1-10](). It contains an ISOBMFF `moov` container, `CNCV` version boxes, `CCTP`/`CCDT` compression tables, `CTBO` track offset tables, `CMT1`-`CMT4` TIFF metadata blocks, `THMB` previews, and `mdat` payload data [samples/canon_eos_m50_02.cr3:1-10](), [readme.md:150-193]().

Sources: [readme.md:27-43](), [samples/canon_eos_m50_02.cr3:1-10]()

### 2.6 The `tests/` Directory
The `tests/` directory contains automated test scripts (such as `tests/test_api.py`) designed to validate API contracts, verify parsing correctness, and prevent regressions across code refactors.

Sources: [readme.md:1-50]()

---

## 3. Data Flow and Component Interaction

The following diagram illustrates how raw input files from `samples/` flow through parser logic in `CRaw3/`, referencing documentation in `docs/` and producing structured output comparable to `output/`.

```mermaid
sequenceDiagram
    participant User as "CLI / User"
    participant Script as "parse_cr3.py"
    participant Lib as "CRaw3 Library"
    participant Samples as "samples/ directory"
    participant OutputRef as "output/ directory"

    User->>Script: Run parse_cr3.py on sample file
    Script->>Samples: Read binary CR3 / CRM / HIF stream
    Samples-->>Script: Raw ISOBMFF / HEIF byte stream
    Script->>Lib: Invoke box walker & parser modules
    Note over Lib: Parses ftyp, moov, uuid (CNCV, CTBO), CMT1-4, CTMD
    Lib-->>Script: Structured Box & Tag Hierarchy
    Script->>OutputRef: Match against expected structure dumps (e.g. m50.txt)
    Script-->>User: Display parsed box tree & metadata
```
Sources: [readme.md:130-193](), [output/m50.txt:1-113](), [samples/canon_eos_m50_02.cr3:1-10]()

---

# Page: CR3 File Format Specification

# CR3 File Format Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cameras.txt](docs/cameras.txt)
- [heif.md](heif.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the reverse-engineered Canon CR3 raw file container format, its companion formats (CRM and HEIF/HIF), and its internal codec structures. The CR3 format builds upon the ISO Base Media File Format (ISOBMFF, ISO/IEC 14496-12) by embedding proprietary Canon atom boxes, custom UUIDs, timed metadata streams, and the specialized `crx` compression codec [readme.md:1-82](). 

Detailed technical breakdowns, byte-level layouts, and parsing rules are maintained in the dedicated child pages linked throughout this specification.

---

## 2.1 ISOBMFF Container Structure

The CR3 format strictly adheres to the ISO Base Media File Format specification, organizing metadata and binary payloads into hierarchical boxes (atoms). At the top level, a file contains an `ftyp` box designating the brand, followed by a `moov` container holding track definitions, movie headers (`mvhd`), and custom Canon UUID boxes [readme.md:100-113](). 

Sample tables (`stbl`), sample descriptions, and chunk offset boxes (`co64`) within the track structures map logical frame indexes to raw byte offsets inside the main data (`mdat`) container [readme.md:114-119](). For comprehensive box hierarchies, layout rules, and sample table configurations, see [ISOBMFF Container Structure](#2.1).

```mermaid
graph TD
    A["CR3File"] --> B["ftypBox"]
    A --> C["moovBox"]
    A --> D["mdatBox"]
    C --> E["uuidBox85c0b687"]
    C --> F["trakBox"]
    F --> G["stblBox"]
    G --> H["co64ChunkOffsets"]
    D --> I["RawDataPayloads"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level ISOBMFF container hierarchy for CR3 files [readme.md:100-113]().*

Sources: `readme.md:100-122`

---

## 2.2 Canon Custom Boxes and UUIDs

Canon extends standard ISOBMFF with proprietary UUID-identified containers and custom boxes [readme.md:82-84](). These include `CNCV` (compressor version), `CCTP` and `CCDT` (compressor table pointers), `CTBO` (track-byte offsets), and metadata container boxes `CMT1` through `CMT4` which encapsulate Exif IFDs and MakerNotes [readme.md:152-182](). 

Additionally, preview (`PRVW`), thumbnail (`THMB`), compact raw (`CRAW`), dual-pixel (`CMP1`, `IAD1`, `CDI1`), and optional metadata (`CNOP`) boxes store supplementary image streams and camera configuration states [readme.md:52-64](). For precise byte layouts and semantics of each custom box, see [Canon Custom Boxes and UUIDs](#2.2).

```mermaid
graph TD
    Root["CR3Parser"] --> Moov["MoovContainer"]
    Moov --> UUID["UuidBox85c0b687"]
    UUID --> CNCV["CncsBox_CNCV"]
    UUID --> CCTP["CctpBox_CCTP"]
    UUID --> CTBO["CtboBox_CTBO"]
    Moov --> CMT["TiffBoxes_CMT1to4"]
    Moov --> THMB["ThumbBox_THMB"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Canon custom box mapping inside the `moov` container [readme.md:152-182]().*

Sources: `readme.md:52-84`, `readme.md:150-193`

---

## 2.3 CRX Codec Internals

The proprietary `crx` codec handles both lossless (`raw`) and lossy (`craw`) image compression streams [readme.md:82-92](). The codec combines JPEG-LS style entropy coding (Rice-Golomb coding and run-length encoding) for lossless data with a JPEG-2000-derived LeGall 5/3 discrete wavelet transform (DWT) and quantization framework for lossy compact raw planes [readme.md:82-90](). 

Data streams are partitioned into tiles, planes, and subbands marked by specific bitstream markers (`ff01`, `ff02`, `ff03`) [readme.md:69-72](). For inner marker structures, bitstream parsing routines, and quantization algorithms, see [CRX Codec Internals](#2.3).

```mermaid
graph TD
    CRXStream["CrxBitstream"] --> Markers["MarkerParser_ff01_ff02_ff03"]
    Markers --> Lossless["LosslessJPEGLS_Raw"]
    Markers --> Lossy["LossyDWT_5_3_Crawl"]
    Lossy --> Subbands["SubbandQuantization"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: CRX codec architectural processing paths [readme.md:69-92]().*

Sources: `readme.md:69-92`

---

## 2.4 Canon Timed Metadata (CTMD)

Canon cameras record auxiliary telemetry, sensor data, and exposure parameters synchronously with image capture or during continuous shooting ("roll" mode and Cinema Raw Light) using the Canon Timed Metadata (`CTMD`) track [readme.md:92-94](). 

The `CTMD` structure consists of an index header followed by variable-length binary records containing timestamps, focal lengths, exposure settings, and embedded TIFF parameter payloads [readme.md:107-118](). For binary record layouts and field parsing schemas, see [Canon Timed Metadata (CTMD)](#2.4).

```mermaid
graph TD
    CTMDTrack["CtmdTrackContainer"] --> Index["CtmdIndexHeader"]
    Index --> Records["CtmdBinaryRecords"]
    Records --> Time["TimestampRecords"]
    Records --> Exposure["ExposureAndFocalRecords"]
    Records --> TIFF["EmbeddedTiffPayloads"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4: Canon Timed Metadata organization [readme.md:92-94]().*

Sources: `readme.md:92-122`

---

## 2.5 CRM and HEIF/HIF Variants

Cinema Raw Light (`.crm`) files and Canon High Efficiency Image Format (`.hif` / HEIF) containers share underlying architectural ties with the CR3 format [readme.md:96-134](). Cinema Raw files utilize the same `crx` codec with specialized compressor version headers (`CanonCRM0001`) [readme.md:130-140](). 

Conversely, Canon HEIF implementations employ an `heix` major brand container utilizing `grid` image tiling, item information boxes (`iinf`), property associations (`ipma`), and `hvcC` HEVC configuration records while embedding Exif metadata in the `mdat` section [heif.md:20-62](). Camera body identifiers and support tiers are cataloged in `docs/cameras.txt` [docs/cameras.txt:1-12](). For specific container profiles and HEIF structure breakdowns, see [CRM and HEIF/HIF Variants](#2.5).

```mermaid
graph TD
    VariantRoot["FileVariantSelector"] --> CRM["CinemaRaw_CRM"]
    VariantRoot --> HEIF["CanonHEIF_HIF"]
    HEIF --> Meta["MetaBox_iinf_iref"]
    HEIF --> Grid["GridImageTiling"]
    HEIF --> HEVC["HvcCConfigRecord"]
    CRM --> CRX["CrxCodecPipeline"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 5: Alternative container variants and their structural components [heif.md:20-62]().*

Sources: `heif.md:16-140`, `docs/cameras.txt:1-12`, `readme.md:128-140`

---

# Page: ISOBMFF Container Structure

# ISOBMFF Container Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cameras.txt](docs/cameras.txt)
- [exiftool/exiftool02.txt](exiftool/exiftool02.txt)
- [heif.md](heif.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This section details the underlying ISO Base Media File Format (ISOBMFF / ISO/IEC 14496-12) architecture utilized by Canon CR3, CRM, and HEIF raw files `[readme.md:82]`, `[heif.md:20]`. It examines how the standard ISOBMFF box hierarchy (`ftyp`, `moov`, `trak`, `stbl`, `mdat`) is adapted by Canon to store multiple image streams, high-definition raw payloads, embedded previews, and timed metadata through chunk offset tables (`co64`).

---

## 1. ISOBMFF Foundations in CR3
Unlike legacy raw formats (such as CR2, which rely strictly on TIFF IFD chains), Canon CR3 adopts the container architecture of ISOBMFF `[readme.md:82]`. The file begins with a File Type box (`ftyp`) declaring the `crx ` major brand, followed by a Movie box (`moov`) containing metadata, track configurations (`trak`), and custom Canon `uuid` boxes. The primary media payloads reside in a major Data box (`mdat`) `[readme.md:100-123]`.

Sources: `[readme.md:80-82]`, `[exiftool/exiftool02.txt:11-25]`

---

## 2. High-Level Box Hierarchy
The CR3 container organizes file components into hierarchical boxes. The parser script `parse_cr3.py` processes these boxes recursively to map out tracks and binary payloads.

```mermaid
cr3ContainerStructure [
  "CR3 File" --> ftyp ["ftyp (File Type: crx )"]
  "CR3 File" --> moov ["moov (Movie Container)"]
  "CR3 File" --> uuid_xpacket ["uuid (xpacket metadata)"]
  "CR3 File" --> uuid_preview ["uuid (Preview Data / PRVW)"]
  "CR3 File" --> mdat ["mdat (Main Payload Data)"]

  moov --> uuid_canon ["uuid (Canon Custom Boxes)"]
  moov --> mvhd ["mvhd (Movie Header)"]
  moov --> trak_jpeg ["trak (Track 1: Full Size JPEG)"]
  moov --> trak_small_raw ["trak (Track 2: Small Raw)"]
  moov --> trak_hd_raw ["trak (Track 3: High-Def Raw)"]
  moov --> trak_ctmd ["trak (Track 4: Canon Timed Metadata)"]
  moov --> trak_dp ["trak (Track 5: Dual Pixel Delta)"]

  uuid_canon --> CNCV ["CNCV (Compressor Version)"]
  uuid_canon --> CCTP ["CCTP (Table Pointers)"]
  uuid_canon --> CTBO ["CTBO (Track/Box Offsets)"]
  uuid_canon --> CMT_IFDS ["CMT1-4 (Exif/Makernotes TIFF IFDs)"]
  uuid_canon --> THMB ["THMB (JPEG Thumbnail)"]
]
```
Sources: `[readme.md:100-123]`, `[readme.md:150-193]`, `[exiftool/exiftool02.txt:11-82]`

---

## 3. Track Layout and Sample Tables (`trak` / `stbl` / `co64`)
Within the `moov` container, each media stream is encapsulated inside a `trak` box. Inside each track, standard ISOBMFF sub-boxes define the sample table structure (`stbl`):
- **`stsd` (Sample Description)**: Describes the codec parameters (using the `crx ` codec for raw image tracks).
- **`stts` (Time-to-Sample)**: Maps sample durations.
- **`stsc` (Sample-to-Chunk)**: Relates samples to chunks in the `mdat` storage area.
- **`stsz` (Sample Size)**: Defines the exact byte length of each individual sample/frame.
- **`co64` (64-bit Chunk Offset)**: Because raw image files frequently exceed 4 gigabytes, CR3 utilizes 64-bit chunk offset tables (`co64`) instead of 32-bit (`stco`) offsets to point directly to sample locations within the `mdat` box.

```mermaid
trackDataFlow [
  trakBox ["trak (Track Sub-box)"] --> mdia ["mdia (Media Box)"]
  mdia --> minf ["minf (Media Information)"]
  minf --> stbl ["stbl (Sample Table Box)"]
  
  stbl --> stsd ["stsd (Codec: crx )"]
  stbl --> stsz ["stsz (Sample Sizes)"]
  stbl --> co64 ["co64 (64-bit Chunk Offsets)"]
  
  co64 --> mdatPayload ["mdat (File Byte Offset)"]
]
```
Sources: `[readme.md:100-123]`, `[readme.md:189-193]`

---

## 4. Data Layout (`mdat`)
The `mdat` box contains raw binary payloads without ISOBMFF box wrappers. The sample tables (`stsz`, `co64`) in the respective tracks provide the precise byte offsets and lengths needed to slice individual frames, such as:
1. Full-size JPEG preview frames (Track 1) `[readme.md:104]`
2. Low-definition raw image streams (Track 2) `[readme.md:105]`
3. High-definition CRX raw tiles and planes (Track 3) `[readme.md:106]`
4. Canon Timed Metadata binary buffers (Track 4) `[readme.md:107]`
5. Dual-pixel differential sensor data (Track 5) `[readme.md:108]`

Sources: `[readme.md:100-123]`

---

## 5. Variant Containers (CRM and HEIF)
The ISOBMFF container structure scales across Canon's ecosystem with minor adjustments:
- **Cinema Raw Light (`.crm`)**: Uses an `ftyp` major brand of `crx ` with `CanonCRM0001` version strings in `CNCV`, sharing identical track and chunk offset patterns for video frame sequences `[readme.md:128-144]`.
- **Canon HEIF (`.hif`)**: Utilizes an `heix` major brand `[heif.md:28]`, an item-based meta box structure (`meta`, `iinf`, `iref`, `iprp`, `iloc`) rather than traditional `trak` sample tables, while embedding EXIF/MakerNotes and HEVC-encoded grid tiles inside `mdat` `[heif.md:22-61]`.

Sources: `[readme.md:128-144]`, `[heif.md:20-61]`

---

# Page: Canon Custom Boxes and UUIDs

# Canon Custom Boxes and UUIDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cameras.txt](docs/cameras.txt)
- [exiftool/exiftool06.txt](exiftool/exiftool06.txt)
- [heif.md](heif.md)
- [readme.md](readme.md)

</details>



This page specifies the binary semantics, layout structures, and container hierarchies of Canon-specific custom boxes and UUID extensions found within CR3, CRM, and HEIF/HIF files (`readme.md:1-123`, `heif.md:1-24`). 

---

## 1. Canon ISOBMFF UUID Architecture and Root Boxes

Canon extends the ISO Base Media File Format (ISOBMFF) by encapsulating critical metadata and proprietary tracks within registered UUID boxes (`readme.md:100-123`). The primary container structure nests boxes inside a top-level `moov` container [exiftool/exiftool06.txt:23-31] governed by the Canon system UUID:

* **Primary Canon UUID**: `85c0b687-820f-11e0-8111-f4ce462b6a48`
  * Contains compressor versions (`CNCV`), compressor table pointers (`CCTP`/`CCDT`), track offset tables (`CTBO`), TIFF metadata boxes (`CMT1`–`CMT4`), and embedded thumbnails (`THMB`) [`readme.md:150-186`, `exiftool/exiftool06.txt:32-73`].
* **Xpacket UUID**: `be7acfcb-97a9-42e8-9c71-999491e3afac`
  * Holds XMP metadata packets (`readme.md:109`).
* **Preview Data UUID**: `eaf42b5e-1c98-4b88-b9fb-b7dc406e4d16`
  * Contains preview container wrappers enclosing JPEG preview data (`PRVW`) (`readme.md:110`).
* **Roll Metadata UUID**: `5766b829-bb6a-47c5-bcfb-8b9f2260d06d`
  * Stores sequence/burst metadata (`CMTA`) for burst mode "roll" files (`readme.md:112`).
* **Optional Data UUID**: `210f1687-9149-11e4-8111-00242131fce4`
  * Encapsulates optional sequence blocks (`CNOP`) (`readme.md:120`).

Sources: `readme.md:100-123`, `heif.md:26-62`, `exiftool/exiftool06.txt:23-73`

---

## 2. Compressor Configuration: CNCV, CCTP, and CCDT

The core decompression pipeline parameters are established inside the primary UUID box via `CNCV`, `CCTP`, and `CCDT` structures (`readme.md:156-168`).

### CNCV (Canon Compressor Version)
The `CNCV` box contains a null-terminated ASCII string defining the codec architecture and revision [exiftool/exiftool06.txt:41-44]:
* **CR3 Files**: `CanonCR3_001/00.09.00/00.00.00` [`exiftool/exiftool06.txt:27-28`]
* **CRM (Cinema Raw Light)**: `CanonCRM0001/02.09.00/00.00.00` (`readme.md:133`)
* **HEIF Files**: `CanonHEIF001/10.00.00/00.00.00` (`heif.md:32`)

### CCTP and CCDT
`CCTP` (Canon Compressor Table Pointers) acts as a container for one or more 16-byte `CCDT` substructures (`readme.md:158-171`, `exiftool/exiftool06.txt:46-62`). Each `CCDT` binary block follows this layout:

| Offset (Bytes) | Type | Field Description |
|---|---|---|
| `0x00 - 0x03` | `uint32` | Flags (typically `0x00000000`) |
| `0x04 - 0x07` | `uint32` | Table Index / Record Identifier |
| `0x08 - 0x0b` | `uint32` | Reserved / Padding |
| `0x0c - 0x0f` | `uint32` | Sequence ID or Sub-table Reference |

Sources: `readme.md:156-171`, `heif.md:32`, `exiftool/exiftool06.txt:41-62`

---

## 3. Track Table Offsets: CTBO

The `CTBO` (Canon Track Box Offsets) box manages track allocation indices, mapping internal tracks to their respective absolute byte ranges within the file container (`readme.md:172`). 

Each entry within `CTBO` specifies:
* Track count identifier (`uint32`)
* Array of sub-entries containing track ID, offset values (`uint64`), and size metrics (`uint64`) pointing directly to track frames inside the `mdat` container (`readme.md:100-119`, `exiftool/exiftool06.txt:64-70`).

Sources: `readme.md:172-174`, `exiftool/exiftool06.txt:64-70`

---

## 4. Metadata Containers: CMT1 through CMT4 and CMTA

Exif and camera-specific MakerNote data are embedded inside standard TIFF sub-structures hosted within the `moov` UUID box (`readme.md:175-182`):

* **`CMT1` (EXIF IFD0)**: Root image file directory containing baseline properties like image width, height, camera make, model, orientation, and resolution (`exiftool/exiftool06.txt:74-124`).
* **`CMT2` (ExifIFD)**: Exposure time, ISO speed ratings, shutter configuration, and temporal capture metadata (`exiftool/exiftool06.txt:125-131`).
* **`CMT3` (Canon MakerNotes)**: Proprietary manufacturer tags, camera serial numbers, lens specifications, and internal processing flags.
* **`CMT4` (GPS IFD)**: Geographical positioning attributes.
* **`CMTA` (Canon Roll Metadata)**: Found within burst/roll sequences (`5766b829-bb6a-47c5-bcfb-8b9f2260d06d`), tracking per-frame exposure deltas.

Sources: `readme.md:175-182`, `exiftool/exiftool06.txt:74-131`

---

## 5. Image & Preview Boxes: THMB, PRVW, CRAW, and CNOP

Non-raw image representations and auxiliary descriptors provide fallback visualization and compression parameters (`readme.md:52-63`):

* **`THMB` (Thumbnail)**: Embedded baseline JPEG thumbnail, commonly stored at resolutions such as `160x120` (`readme.md:183-185`).
* **`PRVW` (Preview)**: Higher-resolution preview image container encapsulated within the preview UUID (`eaf42b5e-1c98-4b88-b9fb-b7dc406e4d16`), storing JPEGs up to `1620x1080` (`readme.md:110`).
* **`CRAW` (Compact Raw)**: Defines bit depth, slice counts, and compression factors for lossy `craw` tracks.
* **`CNOP` (Optional Roll Data)**: Additional per-frame delta parameters present in multi-shot burst sequences (`readme.md:120`).

Sources: `readme.md:52-63`, `readme.md:110-120`, `readme.md:183-185`

---

## 6. Codec-Specific Structures: CMP1, CDI1, and IAD1

Decoding the proprietary `crx` stream relies on configuration elements contributed during reverse-engineering efforts (`readme.md:19-25`):

* **`CMP1`**: CRX codec quantization and compression profile headers, detailing extended tile properties and quantization matrices.
* **`CDI1` & `IAD1`**: Image description and raw dimension descriptors mapping individual bitplanes to subband grids.

Sources: `readme.md:19-25`, `readme.md:82-90`

---

## 7. Code Entity Bridging Diagrams

The following diagrams bridge the natural language description of Canon custom boxes and UUIDs to the system architecture and internal parsing flow.

```mermaid
graph TD
    RootContainer["ISOBMFFContainer"] --> MoovBox["moovBox"]
    MoovBox --> CanonUUID["UUIDBox_85c0b687"]
    CanonUUID --> CNCVBox["CNCVBox"]
    CanonUUID --> CCTPBox["CCTPBox"]
    CCTPBox --> CCDTBlock["CCDTStruct"]
    CanonUUID --> CTBOBox["CTBOBox"]
    CanonUUID --> MetadataCMT["CMT1_CMT4_TIFF"]
    CanonUUID --> ThumbnailTHMB["THMB_JPEG"]
    MoovBox --> MdatContainer["mdatMainData"]

    subgraph "CodeSpace"
    RootContainer
    MoovBox
    CanonUUID
    CNCVBox
    CCTPBox
    CCDTBlock
    CTBOBox
    MetadataCMT
    ThumbnailTHMB
    MdatContainer
    end
```
Sources: `readme.md:100-186`, `exiftool/exiftool06.txt:23-73`

```mermaid
graph LR
    FileStream["BinaryFileStream"] --> BoxWalker["parse_cr3.py:parse()"]
    BoxWalker --> CheckUUID{"Is UUID Box?"}
    CheckUUID -- Yes --> MatchUUID{"Match UUID GUID"}
    MatchUUID -- "85c0b687..." --> ParseCanon["parse_canon_uuid()"]
    MatchUUID -- "be7acfcb..." --> ParseXMP["parse_xpacket()"]
    MatchUUID -- "eaf42b5e..." --> ParsePreview["parse_preview()"]
    CheckUUID -- No --> ParseStandard["parse_standard_box()"]
    
    ParseCanon --> ExtractCNCV["CNCV (Compressor Version)"]
    ParseCanon --> ExtractCCTP["CCTP / CCDT Tables"]
    ParseCanon --> ExtractCTBO["CTBO Track Offsets"]
    ParseCanon --> ExtractCMT["CMT1-4 (TIFF/EXIF)"]

    subgraph "ParserLogicSpace"
    BoxWalker
    CheckUUID
    MatchUUID
    ParseCanon
    ParseXMP
    ParsePreview
    ParseStandard
    ExtractCNCV
    ExtractCCTP
    ExtractCTBO
    ExtractCMT
    end
```
Sources: `readme.md:100-186`, `heif.md:26-62`

---

# Page: CRX Codec Internals

# CRX Codec Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Crx.py](CRaw3/Crx.py)
- [docs/cameras.txt](docs/cameras.txt)
- [heif.md](heif.md)
- [jpeg_ls_encoder.png](jpeg_ls_encoder.png)
- [readme.md](readme.md)
- [w8436_23002-2_draft.doc](w8436_23002-2_draft.doc)

</details>



## Purpose and Scope

This page documents the internal architecture and binary structures of the Canon `crx` codec, which powers both lossless raw (`raw`) and lossy compact raw (`craw`) formats in Canon CR3 and CRM containers [readme.md:82-88](). The codec combines elements of JPEG-LS (Rice-Golomb entropy coding and run-length encoding) for lossless compression and JPEG-2000 (LeGall 5/3 Discrete Wavelet Transform and quantization) for lossy compression [readme.md:82](). We examine the hierarchical marker system (`ff01`, `ff02`, `ff03`), bitfield layouts, and parser implementation inside `CRaw3/Crx.py`.

Sources: [readme.md:82-88](), [CRaw3/Crx.py:6-131]()

---

## 1. CRX Container Hierarchy and Markers

The CRX bitstream is organized as a strict tree hierarchy parsed by the `Crx` class [CRaw3/Crx.py:6-](). The structure consists of three nested container layers, each identified by a specific 16-bit marker:

1. **Tile Marker (`0xff01`)**: Top-level spatial divisions of the image. Parsed by `Crx.parse_tile()` [CRaw3/Crx.py:87-115]().
2. **Plane Marker (`0xff02`)**: Color or component planes within each tile. Parsed by `Crx.parse_plane()` [CRaw3/Crx.py:51-85]().
3. **Subband Marker (`0xff03`)**: Frequency subbands resulting from wavelet decomposition or spatial coding passes. Parsed by `Crx.parse_subband()` [CRaw3/Crx.py:16-49]().

```mermaid
graph TD
    A["CRX Stream Header"] -->|"0xff01 (TILE_MARKER)"| B["Crx.parse_tile()"]
    B --> C["NT_CRXTILE Structure"]
    C -->|"0xff02 (PLANE_MARKER)"| D["Crx.parse_plane()"]
    D --> E["NT_CRXPLANE Structure"]
    E -->|"0xff03 (SUBBAND_MARKER)"| F["Crx.parse_subband()"]
    F --> G["NT_CRXSUBBAND Structure"]
```
Sources: [CRaw3/Crx.py:16-115]()

---

## 2. Lossless vs Lossy Compression Architecture

The codec behaves differently depending on whether the file uses lossless raw encoding or lossy compact raw (`craw`) encoding. This mode is dictated by the waveform level (`wl`) field stored in the `CMP1` box [readme.md:88] [CRaw3/Crx.py:46-47]():

* **Lossless Compression (`wl == 0`)**: Each plane contains exactly **1 subband** (`n_subbands == 1`) [CRaw3/Crx.py:46](). The data stream uses JPEG-LS style predictive coding, Rice-Golomb entropy coding, and run-length encoding (RLE) [readme.md:82]().
* **Lossy Compression (`wl > 0`)**: Each plane contains **10 subbands** (`n_subbands == 10`) [CRaw3/Crx.py:46](). This corresponds to the multi-resolution decomposition of the LeGall 5/3 Discrete Wavelet Transform (DWT), followed by quantization [readme.md:82]().

| Compression Mode | Waveform Level (`cmp1.wl`) | Subbands per Plane (`n_subbands`) | Algorithmic Basis |
| :--- | :--- | :--- | :--- |
| **Lossless (`raw`)** | `0` | `1` | JPEG-LS (Rice-Golomb + RLE) [readme.md:82] [CRaw3/Crx.py:46]() |
| **Lossy (`craw`)** | `> 0` | `10` | LeGall 5/3 DWT + Quantization [readme.md:82] [CRaw3/Crx.py:46]() |

Sources: [readme.md:82-88](), [CRaw3/Crx.py:46-49]()

---

## 3. Data Structures and Parsing Logic in `Crx`

The parsing implementation in `CRaw3/Crx.py` relies on fixed-size binary unpacking via Python's `struct` module. Each container level unpacks a header containing marker identifiers, lengths, data sizes, and packed bitfields.

```mermaid
graph TD
    H["Crx.__init__()"] --> I["Crx.parse_tile()"]
    I --> J["Crx.parse_plane()"]
    J --> K["Crx.parse_subband()"]
    K --> L["Crx.display_subbands()"]
    K --> M["Crx.display_planes()"]
    I --> N["Crx.display_tiles()"]
```
Sources: [CRaw3/Crx.py:6-131]()

### Bitfield Layouts

The 32-bit integer `val` field in planes and subbands packs multiple configuration attributes using bitwise masks:

* **Plane Bitfield (`NT_CRXPLANE`)** [CRaw3/Crx.py:51-74]():
  * Bits `[31:28]`: `pindex` (Plane Index) extracted via `(val & 0xf0000000) >> 28` [CRaw3/Crx.py:66]()
  * Bit `[27]`: `supportsPartial` extracted via `(val & 0x08000000) >> 27` [CRaw3/Crx.py:67]()
  * Bits `[26:25]`: `roundedBits` extracted via `(val & 0x06000000) >> 25` [CRaw3/Crx.py:68]()
  * Bits `[24:0]`: `res` (Reserved/Residual) extracted via `(val & 0x01ffffff)` [CRaw3/Crx.py:69]()

* **Subband Bitfield (`NT_CRXSUBBAND`)** [CRaw3/Crx.py:16-40]():
  * Bits `[31:28]`: `sb_index` (Subband Index 0–9) extracted via `(val & 0xf0000000) >> 28` [CRaw3/Crx.py:31]()
  * Bit `[27]`: `supportsPartial` extracted via `(val & 0x08000000) >> 27` [CRaw3/Crx.py:32]()
  * Bits `[26:19]`: `quantValue` (Quantization parameter) extracted via `(val & 0x07f80000) >> 19` [CRaw3/Crx.py:33]()
  * Bits `[18:0]`: `_19bits` extracted via `(val & 0x0007ffff)` [CRaw3/Crx.py:34]()

Sources: [CRaw3/Crx.py:16-74]()

---

# Page: Canon Timed Metadata (CTMD)

# Canon Timed Metadata (CTMD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Ctmd.py](CRaw3/Ctmd.py)
- [docs/cameras.txt](docs/cameras.txt)
- [heif.md](heif.md)
- [readme.md](readme.md)

</details>



The Canon Timed Metadata (CTMD) structure stores per-frame metadata within CR3 raw sequences (such as Raw Burst "rolls") and Cinema Raw Light (`.crm`) files. It records dynamic parameters changing across frames, including high-precision timestamps, focal length values, exposure settings, and embedded TIFF-formatted metadata payloads. 

---

## 1. CTMD Index and Record Architecture

The CTMD container begins with a primary index header followed by an array of index entries specifying the types and sizes of individual metadata records. For multi-image burst sequences, multiple CTMD blocks are indexed across the `mdat` payload.

The index structure is unpacked using big-endian formats for the global index header and entries, while individual record contents use little-endian byte ordering.

- **Index Header**: Unpacked via `Ctmd.S_CTMD_INDEX_HEADER` `[CRaw3/Ctmd.py:8-8]()`.
- **Index Entry**: Unpacked via `Ctmd.S_CTMD_INDEX_ENTRY` `[CRaw3/Ctmd.py:9-9]()` yielding type and size pairs `[CRaw3/Ctmd.py:10-11]`.
- **Record Header**: Unpacked via `Ctmd.S_CTMD_RECORD_HEADER` `[CRaw3/Ctmd.py:22-22]()`.

### Diagram: CTMD Architecture to Code Mapping
```mermaid
graph TD
    A["CTMD Index Header (>LLL)"] --> B["Ctmd.__init__()"]
    B --> C["Index Entry List (>HHL)"]
    C --> D["Ctmd.parse()"]
    D --> E["Record Header (<LHBBHH)"]
    E --> F["Record Type Routing"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [CRaw3/Ctmd.py:8-23](), [CRaw3/Ctmd.py:37-74]()*

---

## 2. Record Types and Binary Structures

Within `Ctmd.parse()`, records are routed based on their `record_type` identifier. Non-TIFF scalar records are parsed into specific `namedtuple` definitions, whereas TIFF-based records contain nested IFD structures parsed by `TiffIfd` [CRaw3/Ctmd.py:49-58]().

### Scalar Record Definitions

1. **Timestamp Record (`CTMD_TYPE_TIMESTAMP = 1`)**
   - Struct: `Ctmd.S_CTMD_TIMESTAMP` (`<HHBBBBBB`) [CRaw3/Ctmd.py:27-28]()
   - Fields: `y`, `mo`, `d`, `h`, `m`, `s`, `ms` [CRaw3/Ctmd.py:29-29]()
   - Implementation: [CRaw3/Ctmd.py:60-62]()

2. **Focal Length Record (`CTMD_TYPE_FOCAL = 4`)**
   - Struct: `Ctmd.S_CTMD_FOCAL` (`<HH`) [CRaw3/Ctmd.py:30-31]()
   - Fields: `num`, `denum` [CRaw3/Ctmd.py:32-32]()
   - Implementation: [CRaw3/Ctmd.py:66-68]()

3. **Exposure Record (`CTMD_TYPE_EXPOSURE = 5`)**
   - Struct: `Ctmd.S_CTMD_EXPOSURE` (`<HHHHL`) [CRaw3/Ctmd.py:33-34]()
   - Fields: `f_num`, `f_denum`, `expo_num`, `expo_denum`, `iso` [CRaw3/Ctmd.py:35-35]()
   - Implementation: [CRaw3/Ctmd.py:63-65]()

### TIFF-Based Payloads (`CTMD_TIFF_TYPES = [7, 8, 9]`)
Records falling under types 7, 8, or 9 encapsulate embedded TIFF data blocks. Each payload features a local header (`Ctmd.S_CTMD_TIFF_HEADER`, `<LL`) containing the payload size and tag ID [CRaw3/Ctmd.py:24-25](). These bytes are passed directly to `TiffIfd` for recursive IFD and MakerNote extraction [CRaw3/Ctmd.py:52-57]().

### Diagram: CTMD Parsing Data Flow
```mermaid
graph TD
    subcode["Code Entity Space"]
        P["Ctmd.parse()"] --> T["Record Type Check"]
        T -->|Type 1| TS["Ctmd.S_CTMD_TIMESTAMP"]
        T -->|Type 4| FC["Ctmd.S_CTMD_FOCAL"]
        T -->|Type 5| EX["Ctmd.S_CTMD_EXPOSURE"]
        T -->|Type 7,8,9| TF["TiffIfd()"]
    end

    style P fill:#fff,stroke:#000,stroke-width:1px
    style T fill:#fff,stroke:#000,stroke-width:1px
    style TS fill:#fff,stroke:#000,stroke-width:1px
    style FC fill:#fff,stroke:#000,stroke-width:1px
    style EX fill:#fff,stroke:#000,stroke-width:1px
    style TF fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [CRaw3/Ctmd.py:24-35](), [CRaw3/Ctmd.py:37-74]()*

---

## 3. Implementation Details (`Ctmd` Class)

The `Ctmd` class manages initialization, binary parsing, and textual display of timed metadata records.

### Initialization and Index Parsing
The constructor `Ctmd.__init__()` reads the header to determine the number of index entries (`nb`), then iterates through the buffer to construct `self.index_list` containing `NT_CTMD_INDEX_ENTRY` tuples `[CRaw3/Ctmd.py:12-21]`.

### Record Processing Loop
The `Ctmd.parse()` method iterates over all picture offsets and sizes found within a roll or track, extracting record slices matching the index definitions [CRaw3/Ctmd.py:37-45](). It validates record headers and populates `self.ctmd_list` as an ordered dictionary mapping picture numbers to parsed record dictionaries `[CRaw3/Ctmd.py:46-74]`.

### Display and Output
The `Ctmd.display()` method iterates through `self.ctmd_list` to output human-readable representations of each record [CRaw3/Ctmd.py:76-79](). For TIFF payloads, it delegates rendering to `TiffIfd.display()` [CRaw3/Ctmd.py:81-86](); for recognized scalar types, it prints named tuples directly [CRaw3/Ctmd.py:88-89](); and for unrecognized binary blocks, it outputs hex-encoded payloads [CRaw3/Ctmd.py:90-92]().

Sources: [CRaw3/Ctmd.py:7-92]()

---

# Page: CRM and HEIF/HIF Variants

# CRM and HEIF/HIF Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cameras.txt](docs/cameras.txt)
- [heif.md](heif.md)
- [output/crm.txt](output/crm.txt)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This page details the structural differences and internal organization of Canon's video-oriented Cinema Raw Light format (`.crm`) and still-image High Efficiency Image File format (`.hif` / HEIF). It covers how these variants adapt the ISOBMFF container framework and the `crx` / HEVC codecs, mapping out specific container boxes (`meta`, `iinf`, `iref`, `grid`, `hvcC`, `CRAW`, `CMP1`) and synthesizing hardware coverage from camera documentation.

---

## 1. Cinema Raw Light (CRM) Format Architecture

Cinema Raw Light (`.crm`), introduced with cameras like the EOS C200, shares container lineages with CR3 but is optimized for video timelines and high-framerate raw acquisition. While standard CR3 encapsulates still photos and burst rolls, CRM encapsulates continuous raw video tracks using the `crx` codec.

Key container-level distinctions of CRM files include:
- The `ftyp` box declares major brand `crx ` with compatibility flags [output/crm.txt:2].
- The `moov` container houses a Canon-specific `uuid` box containing the compressor version `CNCV` set to `CanonCRM0001/02.09.00/00.00.00` [readme.md:133, output/crm.txt:4-5].
- Compressor table pointers (`CCTP`) and descriptor blocks (`CCDT`) manage multi-frame stream parameters [output/crm.txt:6-7].
- Metadata is embedded across `CMT1` (Exif IFD0), `CMT2` (ExifIFD), `CMT3` (Canon Makernotes), and `CMT4` (GPS IFD) [output/crm.txt:14, 23, 48, 61].
- Video tracks (`trak`) define video media headers (`vmhd`), sample tables (`stbl`), sample descriptions (`stsd`), containing `CRAW`, `CMP1`, `CDI1`, and `IAD1` sub-boxes [output/crm.txt:77-86].

```mermaid
graph TD
    A["CRMFileRoot"] --> B["ftyp [crx ]"]
    A --> C["moovContainer"]
    C --> D["uuid [CanonCRM]"]
    D --> E["CNCV [VersionString]"]
    D --> F["CCTP / CCDT"]
    C --> G["CMT1-4 [Exif/Makernotes]"]
    C --> H["trak [VideoTrack]"]
    H --> I["stsd [SampleDescription]"]
    I --> J["CRAW [DimensionConfig]"]
    I --> K["CMP1 [CodecParameters]"]
    I --> L["CDI1 / IAD1 [ImageMetrics]"]
    C --> M["stbl / co64 [ChunkOffsets]"]
    A --> N["mdat [MainDataPayload]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [readme.md:128-147](), [output/crm.txt:1-101]()*

---

## 2. Canon HEIF / HIF Structure and Parsing

Starting with the EOS-1DX Mark III and subsequent Digic X bodies, Canon introduced support for 10-bit HDR image capture stored in the High Efficiency Image File format (`.hif`) [heif.md:16-18]. 

Canon HEIF files adhere to ISO/IEC 23008-12 and ISO/IEC 14496-15 specifications using the `heix` major brand [heif.md:20, 28]. 

### Internal Box Hierarchy
1. **`ftyp`**: Major brand `heix`, compatible brands `mif1`, `heix` [heif.md:28].
2. **`meta`**: Primary metadata container encompassing:
   - `hdlr`: Handler box with type `pict` [heif.md:30].
   - `uuid`: Canon proprietary container holding `CNCV` set to `CanonHEIF001/10.00.00/00.00.00` [heif.md:31-32].
   - `pitm`: Primary item pointer designating the main image item ID (typically `0x0001`) [heif.md:33, 75].
   - `iinf`: Item Information Box containing `infe` records defining grid items, HEVC tile items (`hvc1`), and metadata entries (`Exif`, `mime`) [heif.md:34-37, 77-85].
   - `iref`: Item References Box specifying derived image relationships (`dimg`), thumbnails (`thmb`), and content descriptions (`cdsc`) [heif.md:38-43, 86-91].
   - `iprp`: Item Properties Box containing the Item Properties Container (`ipco`) and Item Property Association (`ipma`) [heif.md:44-53].
     - `ipco` houses `hvcC` (HEVC configuration records), `ispe` (image spatial extents), `colr` (color information `nclx`), `pixi` (pixel information), and `irot` (rotation) [heif.md:46-52].
     - `ipma` links individual item IDs to specific property indices defined in `ipco` [heif.md:53, 110-117].
3. **`mdat`**: Raw payload container storing HEVC-encoded main image tiles, thumbnails, previews, and raw Exif/XMP metadata blocks [heif.md:55-61].

```mermaid
graph TD
    Root["HIFContainer"] --> Ftyp["ftyp [heix/mif1]"]
    Root --> Meta["metaContainer"]
    Meta --> Hdlr["hdlr [pict]"]
    Meta --> Uuid["uuid [CanonHEIF]"]
    Uuid --> Cncv["CNCV [CanonHEIF001]"]
    Meta --> Pitm["pitm [PrimaryItemID]"]
    Meta --> Iinf["iinf [ItemInfoBox]"]
    Iinf --> InfeGrid["infe [grid]"]
    Iinf --> InfeTiles["infe [hvc1 Tiles]"]
    Iinf --> InfeExif["infe [Exif Meta]"]
    Meta --> Iref["iref [ItemReferences]"]
    Iref --> Dimg["dimg [DerivedImage]"]
    Iref --> Thmb["thmb [Thumbnail]"]
    Meta --> Iprp["iprp [ItemProperties]"]
    Iprp --> Ipco["ipco [Container]"]
    Ipco --> HvcC["hvcC [HEVCConfig]"]
    Ipco --> Ispe["ispe [SpatialExtents]"]
    Iprp --> Ipma["ipma [PropertyAssociation]"]
    Root --> Mdat["mdat [PayloadData]"]
    Mdat --> TilePay["HEVC Tile Payloads"]
    Mdat --> ExifPay["TIFF/Exif Metadata"]

    style Root fill:#fff,stroke:#000,stroke-width:1px
    style Meta fill:#fff,stroke:#000,stroke-width:1px
    style Iprp fill:#fff,stroke:#000,stroke-width:1px
    style Mdat fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [heif.md:26-61]()*

---

## 3. Camera Coverage and Format Capabilities

Format support varies across camera generations, sensor sizes, and image processing architectures. Cameras utilizing the Digic 8 processor implement standard CR3 and auxiliary tracking constructs, while Digic X processors introduce expanded HEIF (`.HIF`) and multi-image burst capabilities.

| Model | Release | Format Support | Processor | Sensor Size |
| :--- | :--- | :--- | :--- | :--- |
| **EOS M50 / Kiss M** | 04/2018 | CR3, CRAW, JPEG | Digic 8 [docs/cameras.txt:2] | APS-C [docs/cameras.txt:2] |
| **EOS R** | 09/2018 | CR3, CRAW, DPRAW, JPEG | Digic 8 [docs/cameras.txt:3] | Full Frame [docs/cameras.txt:3] |
| **PowerShot G7 X Mark III** | 07/2019 | CR3, CRAW, JPEG, Roll | Digic 8 [docs/cameras.txt:8] | 1" BSI-CMOS [docs/cameras.txt:8] |
| **EOS M6 Mark II** | 08/2019 | CR3, CRAW, Roll (70 images) | Digic 8 [docs/cameras.txt:9] | APS-C [docs/cameras.txt:9] |
| **EOS 1DX Mark III** | 01/2020 | CR3, CRAW, HEIF (`.HIF`) | Digic X [docs/cameras.txt:12] | Full Frame [docs/cameras.txt:12] |

Roll files (`.CR3`) generated in high-speed burst modes store multiple sequential image frames (up to 70 pictures) inside a single container by appending `CMTA` metadata and `CNOP` optional data markers [readme.md:92-94, 112-121].

Sources: [readme.md:80-123](), [heif.md:16-23](), [docs/cameras.txt:1-12]()

---

# Page: Python Tooling

# Python Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/__init__.py](CRaw3/__init__.py)
- [parse_cr3.py](parse_cr3.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Python tooling included in the `canon_cr3` repository, which consists of the `parse_cr3.py` command-line utility and the supporting `CRaw3` library package. These tools are designed to parse, inspect, and extract data from Canon CR3, CR2, CRM, and related file formats.

For detailed technical breakdowns, see the following child pages:
- [parse_cr3.py CLI and Box Walker](#3.1)
- [CRaw3 Library Modules](#3.2)

Sources: [parse_cr3.py:1-35](), [CRaw3/__init__.py:1]()

---

## Tooling Architecture and Flow

The Python environment processes files by launching `parse_cr3.py`, which interprets ISOBMFF box hierarchies, routes custom Canon boxes to appropriate handlers, and delegates specialized parsing tasks to modules within the `CRaw3` package.

```mermaid
graph TD
    User["CLI User"] -->|Runs options| ParseScript["parse.py"]
    ParseScript -->|Box Dispatch| BoxHandlers["Box Handlers ftyp, moov, stsz, co64, ctbo"]
    BoxHandlers -->|Delegates Metadata| CRawLib["CRaw3 Package"]
    CRawLib --> TiffModule["TiffIfd.py"]
    CRawLib --> CrxModule["Crx.py"]
    CRawLib --> CtmdModule["Ctmd.py"]
    CRawLib --> Cr2Jpeg["Cr2.py & Jpeg.py"]
```
*Figure 1: High-level mapping between the CLI entry point, box parsing logic, and the `CRaw3` modular backend.*

Sources: [parse_cr3.py:7-34](), [CRaw3/__init__.py:1]()

---

## Component Overview

### Command-Line Utility (`parse_cr3.py`)
The `parse_cr3.py` script acts as the main entry point for analyzing raw files. It provides command-line arguments to control verbosity, quiet output, and specific box traversal. It implements individual handler functions for standard MP4/ISOBMFF structures as well as Canon-specific extensions [parse_cr3.py:69-202]().

### The `CRaw3` Library Package
The `CRaw3` package encapsulates domain-specific parsing logic. As declared in its package initialization file, it exposes five primary sub-modules [CRaw3/__init__.py:1]():
- **`TiffIfd`**: Handles TIFF/EXIF structures and Canon MakerNotes.
- **`Crx`**: Parses CRX image tracks, tiles, planes, and subband markers.
- **`Ctmd`**: Decodes Canon Timed Metadata indexes and records.
- **`Cr2` & `Jpeg`**: Provide legacy CR2 support and JPEG segment utilities for embedded previews.

---

## Parser Routing Workflow

When `parse_cr3.py` encounters container boxes, it dispatches execution to specific handler functions based on the box four-character code (FourCC).

```mermaid
graph TD
    Start["File Input"] --> ReadBox["Read Box Header (Size & Type)"]
    ReadBox --> CheckType{"Box Type?"}
    CheckType -->|ftyp| FtypFunc["ftyp(b, d, l, depth)"]
    CheckType -->|stsz| StszFunc["stsz(b, d, l, depth)"]
    CheckType -->|co64| Co64Func["co64(b, d, l, depth)"]
    CheckType -->|ctbo| CtboFunc["ctbo(b, d, l, depth)"]
    CheckType -->|CTMD| CtmdFunc["ctmd(d, l, depth, base, name)"]
    CheckType -->|CMP1| Cmp1Func["cmp1(b, d, l, depth)"]
```
*Figure 2: Control flow showing box dispatcher routines in `parse_cr3.py` [parse_cr3.py:56-191]().*

Sources: [parse_cr3.py:56-191]()

---

# Page: parse_cr3.py CLI and Box Walker

# parse_cr3.py CLI and Box Walker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parse_cr3.py](parse_cr3.py)

</details>



The `parse_cr3.py` script serves as the primary command-line interface (CLI) and recursive container parser for the `canon_cr3` repository. Its principal responsibility is to traverse the ISOBMFF (ISO Base Media File Format) box hierarchy of Canon CR3, CRM, and legacy CR2 files, dispatching specialized box handlers to inspect structure, extract metadata, locate raw tracks, and decode embedded previews or thumbnails.

Sources: `[parse_cr3.py:1-13]()`

## CLI Architecture and Execution Options

The script uses Python's standard `optparse` library [parse_cr3.py:10]() to define command-line flags governing verbosity, extraction targets, and debugging output. Endianness helpers—`getShortBE`, `getShortLE`, `getLongBE`, `getLongLE`, and `getLongLongBE`—are implemented using `struct.unpack` to safely parse big-endian and little-endian binary streams across box headers and payloads [parse_cr3.py:14-28]().

```
+-----------------------------------------------------------------+
|                   parse_cr3.py CLI Entrypoint                   |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                  OptionParser Command Flags                     |
+-----------------------------------------------------------------+
                                 |
         +-----------------------+-----------------------+
         |                       |                       |
         v                       v                       v
+------------------+   +------------------+   +------------------+
| options.quiet    |   | options.verbose  |   | Track Extraction |
+------------------+   +------------------+   +------------------+
```

Sources: `[parse_cr3.py:7-28]()`

## Recursive Box Walker and Dispatch Logic

Canon CR3 files are structured as nested ISOBMFF boxes (atoms). The parser navigates this tree recursively. Each box handler function receives parameters such as the parent context pointer `b`, raw payload data `d`, payload length `l`, and tree nesting `depth`. 

Specialized handlers parse specific box four-character codes (FourCCs) and custom Canon UUIDs:
* **Container and Structural Boxes**: `moov` [parse_cr3.py:78-81](), `ftyp` [parse_cr3.py:69-76](), and `uuid` [parse_cr3.py:82-86]().
* **Table and Chunk Allocation**: `stsz` (sample sizes) [parse_cr3.py:88-105]() and `co64` (64-bit chunk offsets) [parse_cr3.py:107-118]().
* **Canon Offset Table**: `ctbo` [parse_cr3.py:139-152](), which maps internal file item indices to their respective byte offsets and sizes within the `mdat` container.
* **Preview and Thumbnail Extraction**: `prvw` [parse_cr3.py:120-127]() and `thmb` [parse_cr3.py:129-136]() parse fixed-layout structures (`Struct`) into namedtuples containing dimensions and JPEG payload sizes.

```mermaid
graph TD
    A["parse() Loop"] --> B["ftyp_handler"]
    A --> C["moov_handler"]
    C --> D["ctbo_handler"]
    C --> E["stsz_handler"]
    C --> F["co64_handler"]
    A --> G["Custom_UUID_Boxes"]
    G --> H["prvw_handler"]
    G --> I["thmb_handler"]
    G --> J["ctmd_handler"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

Title: Box Walker Dispatch Architecture

Sources: `[parse_cr3.py:56-152]()`

## Canon Custom Boxes and Codec Parameters

Canon embeds proprietary metadata and codec configuration data inside UUID-identified boxes or specific CR3 tracks. `parse_cr3.py` implements custom handlers for these binary layouts:

* **`cncv`**: Extracts version and container configuration text strings [parse_cr3.py:155-158]().
* **`cdi1` and `iad1`**: Unpack short integers representing image dimensions or internal codec parameters, printing them conditionally based on `options.verbose` [parse_cr3.py:160-176]().
* **`cmp1`**: Parses raw compression parameters using a big-endian `Struct` (`>HHHHLLLLBBBBL`), extracting image widths, tile widths (`tw`, `th`), bit depth, plane count, color filter array (CFA) type, and wavelet count into an `NT_CMP1` namedtuple [parse_cr3.py:179-191]().
* **`craw`**: Extracts raw image sensor dimensions and bit-depth configurations [parse_cr3.py:193-202]().

Sources: `[parse_cr3.py:155-202]()`

## Metadata Integration and Sub-Parser Routing

Metadata retrieval relies on helper functions that interface with external modules like `TiffIfd`, `Cr2`, `Crx`, `Jpeg`, and `Ctmd`. The `getIfd()` function demonstrates this modular integration by routing queries across Canon MakerNote tags (`CMT1` through `CMT4`, `CMTA`) or navigating `CTMD` (Canon Timed Metadata) structures [parse_cr3.py:36-53]().

```mermaid
graph TD
    A["getIfd(name, details)"] --> B{"Name Check"}
    B -->|CMT1-4/CMTA| C["cr3[name][1]"]
    B -->|CTMD| D["Ctmd.ctmd_list[pic_num]"]
    D --> E["Ctmd.CTMD_TIFF_TYPES"]
    E --> F["Extract TIFF Subdirectory Entries"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Title: Metadata Routing via getIfd

Sources: `[parse_cr3.py:36-53]`, `[parse_cr3.py:56-66]()`

---

# Page: CRaw3 Library Modules

# CRaw3 Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Crx.py](CRaw3/Crx.py)
- [CRaw3/__init__.py](CRaw3/__init__.py)

</details>



The `CRaw3` package is the core Python library responsible for parsing Canon raw format containers, bitstreams, metadata, and embedded images. It encapsulates modules for handling TIFF/EXIF directories, CRX raw image compression tiles, timed metadata streams, and legacy CR2/JPEG components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Package Exports"] --> B["TIFF & EXIF Parser"]
        A --> C["CRX Codec Parser"]
        A --> D["Timed Metadata Parser"]
        A --> E["Legacy CR2 & JPEG Helpers"]
    end
    subgraph "Code Entity Space"
        F["CRaw3/__init__.py"] --> G["TiffIfd"]
        F --> H["Crx.py:Crx"]
        F --> I["Ctmd"]
        F --> J["Crz & Jpeg"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: [CRaw3/__init__.py:1]()

---

## 3.2.1 TiffIfd — TIFF/EXIF/MakerNote Parsing

The `TiffIfd` module manages Image File Directory (IFD) parsing, decoding standard TIFF data types, EXIF tags, and manufacturer-specific Canon MakerNote structures. It provides display helpers to inspect camera settings, lens data, and shooting parameters embedded within raw files.

For details, see [TiffIfd — TIFF/EXIF/MakerNote Parsing](#3.2.1).

Sources: [CRaw3/__init__.py:1]()

---

## 3.2.2 Crx — CRX Structure Parser

The `Crx` class parses the proprietary CRX raw image container format [CRaw3/Crx.py:6-10](). It handles hierarchical structural elements including tiles, planes, and subbands via specialized marker parsing methods (`parse_tile`, `parse_plane`, and `parse_subband`) [CRaw3/Crx.py:20-91](). It enforces size consistency checks across structural boundaries and offers diagnostic output through `display_tiles`, `display_planes`, and `display_subbands` [CRaw3/Crx.py:79-131]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        T["Crx.parse_tile()"] -->| "Reads 0xff01" | P["Crx.parse_plane()"]
        P -->| "Reads 0xff02" | S["Crx.parse_subband()"]
        S -->| "Reads 0xff03" | SB["NT_CRXSUBBAND"]
    end
```
Sources: [CRaw3/Crx.py:20-131]()

For details, see [Crx — CRX Structure Parser](#3.2.2).

---

## 3.2.3 Ctmd — Timed Metadata Parser

The `Ctmd` module decodes Canon Timed Metadata streams embedded in cinema and high-speed shooting modes. It defines binary structures to unpack record indexes, timestamps, focal length changes, exposure adjustments, and embedded TIFF data payloads.

For details, see [Ctmd — Timed Metadata Parser](#3.2.3).

Sources: [CRaw3/__init__.py:1]()

---

## 3.2.4 Cr2 and Jpeg Helpers

The `Cr2` and `Jpeg` modules provide backward-compatible parsing logic. `Cr2` handles legacy TIFF-based raw layouts found in older Canon DSLRs, while the `Jpeg` helper utilities scan marker segments and extract embedded preview images and thumbnails from container boxes.

For details, see [Cr2 and Jpeg Helpers](#3.2.4).

Sources: [CRaw3/__init__.py:1]()

---

# Page: TiffIfd — TIFF/EXIF/MakerNote Parsing

# TiffIfd — TIFF/EXIF/MakerNote Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/TiffIfd.py](CRaw3/TiffIfd.py)

</details>



This page documents the `TiffIfd` class and helper functions in `CRaw3/TiffIfd.py`, which provide TIFF Image File Directory (IFD) parsing, EXIF metadata extraction, and MakerNote decoding capabilities used across Canon CR3 and legacy formats.

## Purpose and Scope

The `TiffIfd` module parses structured TIFF-based metadata blocks found inside CR3 containers (such as within CTMD timed metadata or embedded preview boxes) and legacy formats. It defines standard TIFF data types, Canon-specific tag constants, raw parsing routines using Python's `struct` module, and formatting helpers to inspect tags, offsets, and values.

Sources: [CRaw3/TiffIfd.py:1-146]()

---

## TIFF / MakerNote Architecture and Code Mapping

The following diagram bridges conceptual TIFF parsing steps to their specific implementation classes and functions within `CRaw3/TiffIfd.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["TIFF Header Verification"] --> B["IFD Entry Iteration"]
      B --> C["Type-Based Value Decoding"]
      C --> D["Console Display"]
    end

    subgraph "Code Entity Space"
      E["TiffIfd.__init__"] --> F["TiffIfd.S_IFD_ENTRY_REC"]
      F --> G["TiffIfd.print_entry"]
      G --> H["TiffIfd.display"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: [CRaw3/TiffIfd.py:56-146]()

---

## TIFF Types and Tag Constants

`TiffIfd` defines standard TIFF type identifiers along with their respective byte lengths and string representations, as well as critical Canon tag constants.

### Supported TIFF Types

The module maps TIFF type codes to lengths and descriptive names:
- `TIFF_TYPE_UCHAR` (1) / `TIFF_TYPE_CHAR` (6): 1 byte
- `TIFF_TYPE_STRING` (2): 1 byte per character
- `TIFF_TYPE_USHORT` (3) / `TIFF_TYPE_SHORT` (8): 2 bytes
- `TIFF_TYPE_ULONG` (4) / `TIFF_TYPE_LONG` (9) / `TIFF_TYPE_FLOAT4` (11): 4 bytes
- `TIFF_TYPE_URATIONAL` (5) / `TIFF_TYPE_RATIONAL` (10): 8 bytes (`4+4`)
- `TIFF_TYPE_BYTESEQ` (7): 1 byte sequence
- `TIFF_TYPE_FLOAT8` (12): 8 bytes

These are stored in class-level arrays `tiffTypeLen`, `tiffTypeStr`, and `tiffTypeNames` [CRaw3/TiffIfd.py:52-54].

### Key Tag Constants

Key EXIF and MakerNote tags handled or referenced in the parser include:
- EXIF Image Attributes: `TIFF_EXIF_Model` (`0x110`), `TIFF_EXIF_ImageWidth` (`0x100`), `TIFF_EXIF_ImageHeight` (`0x101`) [CRaw3/TiffIfd.py:16-20].
- Preview/Thumbnail Offsets: `TIFF_EXIF_PreviewImageStart` / `TIFF_EXIF_StripOffsets` (`0x111`), `TIFF_EXIF_PreviewImageLength` / `TIFF_EXIF_StripByteCounts` (`0x117`), `TIFF_EXIF_ThumbnailOffset` (`0x201`), `TIFF_EXIF_ThumbnailLength` (`0x202`) [CRaw3/TiffIfd.py:17-24].
- MakerNotes and Sub-blocks: `TIFF_MAKERNOTE` (`0x927c`), `TIFF_EXIF` (`0x8769`), `TIFF_GPS` (`0x8825`), `TIFF_MAKERNOTE_SENSORINFO` (`0xe0`), `TIFF_MAKERNOTE_CAMERASETTINGS` (`1`) [CRaw3/TiffIfd.py:26-36].

Sources: [CRaw3/TiffIfd.py:16-54]()

---

## IFD Parsing Implementation

The `TiffIfd.__init__` constructor initializes the parser state, validates the TIFF header when present, and extracts individual IFD entries into a structured dictionary.

```mermaid
graph TD
    I["TiffIfd.__init__"] --> J{"has_header?"}
    J -- Yes --> K["Check Byte Order 'II' & Marker 0x2a"]
    J -- No --> L["Set ptr = 0"]
    K --> M["Read Entry Count n"]
    L --> M
    M --> N["Loop n Entries"]
    N --> O["Unpack S_IFD_ENTRY_REC '<HHLL'"]
    O --> P["Store NT_IFD_ENTRY in self.ifd"]
    P --> Q{"get_next?"}
    Q -- Yes --> R["Read Next IFD Offset"]
```

### Key Functions
- `getShortLE(d, a)` [CRaw3/TiffIfd.py:6-7](): Unpacks a 16-bit little-endian unsigned short from byte array `d` at offset `a`.
- `getLongLE(d, a)` [CRaw3/TiffIfd.py:9-10](): Unpacks a 32-bit little-endian unsigned long from byte array `d` at offset `a`.
- `TiffIfd.__init__(self, data, length, base, name, display=True, has_header=True, get_next=False)` [CRaw3/TiffIfd.py:59-94](): Parses the byte stream. It expects little-endian byte order (`b'II'`) and TIFF magic marker `0x2a`. Each 12-byte IFD entry is unpacked using `S_IFD_ENTRY_REC` (`Struct('<HHLL')`) [CRaw3/TiffIfd.py:56] into named tuples `NT_IFD_ENTRY` (`offset`, `tag`, `type`, `length`, `value`) [CRaw3/TiffIfd.py:57].

Sources: [CRaw3/TiffIfd.py:6-94]()

---

## Entry Formatting and Display

The module includes utilities to format tag values according to their TIFF data types and print a hierarchical debug representation.

- `print_entry(self, type, length, val, max)` [CRaw3/TiffIfd.py:95-141](): Inspects the entry `type` and formats the value or referenced buffer data (handling `UCHAR`, `STRING`, `USHORT`, `ULONG`, `BYTESEQ`, and `URATIONAL` types). Limits output using the `max` parameter.
- `display(self, depth=0)` [CRaw3/TiffIfd.py:143-146](): Iterates through all entries in `self.ifd`, printing indentation based on `depth`, entry file offset, tag ID in decimal and hexadecimal, type name, length, and raw/value data.

Sources: [CRaw3/TiffIfd.py:95-146]()

---

# Page: Crx — CRX Structure Parser

# Crx — CRX Structure Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Crx.py](CRaw3/Crx.py)

</details>



### Purpose and Scope
The `Crx` class is responsible for parsing the proprietary Canon CRX raw image data stream stored within CR3 containers. Guided by parameters from the `cmp1` box, `Crx` deconstructs the byte stream into a rigid hierarchical structure consisting of **Tiles**, **Planes**, and **Subbands**. This page documents the class implementation, its binary struct definitions, parsing algorithms, validation checks, and introspection methods.

Sources: `[CRaw3/Crx.py:6-14]()`

---

### 1. Data Structures and Binary Markers

The CRX stream is organized around three distinct markers (`0xff01`, `0xff02`, and `0xff03`), each paired with big-endian `struct` layouts and `namedtuple` definitions for convenient field extraction.

*   **Tiles (`Crx.TILE_MARKER = 0xff01`)**: Defined by `S_CRXTILE` (`>HHLH2s`), mapping to `NT_CRXTILE`.
*   **Planes (`Crx.PLANE_MARKER = 0xff02`)**: Defined by `S_CRXPLANE` (`>HHLL`), mapping to `NT_CRXPLANE`.
*   **Subbands (`Crx.SUBBAND_MARKER = 0xff03`)**: Defined by `S_CRXSUBBAND` (`>HHLL`), mapping to `NT_CRXSUBBAND`.

| Entity | Marker Constant | Struct Format | NamedTuple | Key Fields |
| :--- | :--- | :--- | :--- | :--- |
| **Tile** | `0xff01` (`CRaw3/Crx.py:89`) | `>HHLH2s` (`CRaw3/Crx.py:87`) | `NT_CRXTILE` (`CRaw3/Crx.py:88`) | `index`, `offset`, `size` |
| **Plane** | `0xff02` (`CRaw3/Crx.py:53`) | `>HHLL` (`CRaw3/Crx.py:51`) | `NT_CRXPLANE` (`CRaw3/Crx.py:52`) | `index`, `offset`, `size`, `supportsPartial`, `roundedBits` |
| **Subband** | `0xff03` (`CRaw3/Crx.py:18`) | `>HHLL` (`CRaw3/Crx.py:16`) | `NT_CRXSUBBAND` (`CRaw3/Crx.py:17`) | `index`, `offset`, `size`, `supportsPartial`, `quantValue`, `val_19bits` |

Sources: `[CRaw3/Crx.py:16-19](), [CRaw3/Crx.py:51-53](), [CRaw3/Crx.py:87-89]()`

---

### 2. Hierarchical Parsing Engine

The parsing process follows a top-down traversal strategy implemented across three primary methods: `parse_tile()`, `parse_plane()`, and `parse_subband()`.

```mermaid
graph TD
    A["parse_tile()"] -->|"Iterates Ticks & 0xff01"| B["parse_plane()"]
    B -->|"Iterates Planes & 0xff02"| C["parse_subband()"]
    C -->|"Parses 0xff03 Markers"| D["Populates subbands dict"]
    
    subgraph "Code Entity Space"
        A
        B
        C
        D
    end
```
*Figure 1: Hierarchical parsing flow from tiles down to subbands.*

Sources: `[CRaw3/Crx.py:20-115]()`

#### Tile Parsing (`parse_tile`)
`parse_tile()` initializes the data offset using the base address and `cmp1.hsize`. It loops through the header, checking for `TILE_MARKER` (`0xff01`) and length `8`. It determines the expected subband count based on wavelet levels (`cmp1.wl`), then invokes `parse_plane()` for each tile.

Sources: `[CRaw3/Crx.py:91-115]()`

#### Plane Parsing (`parse_plane`)
`parse_plane()` processes chunks within a tile by matching `PLANE_MARKER` (`0xff02`). It extracts bitfields for `pindex`, `supportsPartial`, and `roundedBits`, then delegates inner parsing to `parse_subband()`.

Sources: `[CRaw3/Crx.py:55-85]()`

#### Subband Parsing (`parse_subband`)
`parse_subband()` unpacks `S_CRXSUBBAND` structures following `SUBBAND_MARKER` (`0xff03`). Bitwise operations extract individual properties:
*   `sb_index`: Bits 28–31 (`(val & 0xf0000000) >> 28`)
*   `supportsPartial`: Bit 27 (`(val & 0x08000000) >> 27`)
*   `quantValue`: Bits 19–26 (`(val & 0x07f80000) >> 19`)
*   `_19bits`: Bits 0–18 (`(val & 0x0007ffff)`)

Sources: `[CRaw3/Crx.py:20-49]()`

---

### 3. Size Consistency and Validation Checks

To guarantee bitstream integrity, `Crx` performs strict size assertions at every level of the hierarchy:

1.  **Subband Count Check**: Validates that if wavelet level `cmp1.wl > 0`, exactly 10 subbands are present; otherwise, exactly 1 subband is found.
    *   Code reference: `[CRaw3/Crx.py:46-49]()`
2.  **Plane Size Check**: Verifies that a plane's total size (`psize`) matches the sum of all inner subband sizes.
    *   Code reference: `[CRaw3/Crx.py:79-81]()`
3.  **Tile Size Check**: Verifies that a tile's total size (`tsize`) matches the sum of all inner plane sizes.
    *   Code reference: `[CRaw3/Crx.py:109-111]()`

Sources: `[CRaw3/Crx.py:46-49](), [CRaw3/Crx.py:79-81](), [CRaw3/Crx.py:109-111]()`

---

### 4. Display and Introspection Methods

For debugging and inspection, `Crx` provides formatted dump utilities that output hierarchical details to standard output:

*   `display_tiles()`: Iterates over `self.tiles` and prints tile index, offset, and size (`[CRaw3/Crx.py:117-119]()`).
*   `display_planes()`: Iterates over `self.planes` and prints plane attributes including index, offset, size, partial support, and rounded bits (`[CRaw3/Crx.py:121-124]()`).
*   `display_subbands()`: Iterates over `self.subbands`, printing subband parameters alongside a hex dump of the first 64 bytes of subband payload data (`[CRaw3/Crx.py:126-131]()`).

Sources: `[CRaw3/Crx.py:117-131]()`

---

### 5. Architecture and Class Entity Mapping

```mermaid
classDiagram
    class Crx {
        +int base
        +bytes data
        +Cmp1 cmp1
        +dict tiles
        +dict planes
        +dict subbands
        +parse_tile() int
        +parse_plane(d, ttotal, tindex) int
        +parse_subband(d, ptotal, tindex, pindex) int
        +display_tiles() void
        +display_planes() void
        +display_subbands() void
    }

    class NT_CRXTILE {
        +int index
        +int offset
        +int size
    }

    class NT_CRXPLANE {
        +int index
        +int offset
        +int size
        +int supportsPartial
        +int roundedBits
    }

    class NT_CRXSUBBAND {
        +int index
        +int offset
        +int size
        +int supportsPartial
        +int quantValue
        +int val_19bits
    }

    Crx --> NT_CRXTILE : "contains"
    Crx --> NT_CRXPLANE : "contains"
    Crx --> NT_CRXSUBBAND : "contains"
```
*Figure 2: Mapping of `Crx` class attributes and associated named tuples.*

Sources: `[CRaw3/Crx.py:6-131]()`

---

# Page: Ctmd — Timed Metadata Parser

# Ctmd — Timed Metadata Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Ctmd.py](CRaw3/Ctmd.py)

</details>



## Purpose and Scope

The `Ctmd` class is responsible for parsing Canon Timed Metadata (`CTMD`) records found within Canon CR3 and CRM raw files. Timed metadata tracks parameters such as high-frequency timestamps, focal length adjustments, exposure settings, and embedded TIFF metadata blocks across individual frames or "rolls" of pictures. This document details the binary structures, record routing logic, parsing pipeline, and display functions implemented in `CRaw3/Ctmd.py`.

Sources: [CRaw3/Ctmd.py:1-92]()

---

## Binary Structures and Header Layouts

The `Ctmd` parser relies heavily on Python's `struct` module to unpack big-endian index headers and little-endian record payloads. 

### Index Header and Entries
The CTMD container begins with an index structure that maps out the record types and their respective sizes:
* `S_CTMD_INDEX_HEADER`: Unpacks big-endian (`>`) three 4-byte integers (`LLL`), identifying the total number of index entries [CRaw3/Ctmd.py:8]().
* `S_CTMD_INDEX_ENTRY`: Unpacks two 2-byte integers and a 4-byte integer (`HHL`), producing a `ctmd_index_entry` namedtuple containing the `type` and `size` of each metadata record [CRaw3/Ctmd.py:9-10]().

### Record Headers and Primitive Formats
Individual records follow a standardized header layout (`S_CTMD_RECORD_HEADER`) defined as little-endian (`<`) with format `LHBBHH` (record size, record type, and auxiliary flag bytes) [CRaw3/Ctmd.py:22-23](). 

The parser handles several specific record types with dedicated binary formats:

| Record Type Constant | Value | Struct Format (`<`) | NamedTuple | Description |
| :--- | :--- | :--- | :--- | :--- |
| `CTMD_TYPE_TIMESTAMP` | `1` | `HHBBBBBB` | `ctmd_timestamp` | Year, month, day, hour, minute, second, millisecond [CRaw3/Ctmd.py:27-29]() |
| `CTMD_TYPE_FOCAL` | `4` | `HH` | `ctmd_focal` | Focal length numerator and denominator [CRaw3/Ctmd.py:30-32]() |
| `CTMD_TYPE_EXPOSURE` | `5` | `HHHHL` | `ctmd_exposure` | F-number, exposure time fractions, and ISO [CRaw3/Ctmd.py:33-35]() |
| `CTMD_TIFF_TYPES` | `7, 8, 9` | `LL` (Sub-header) | `TiffIfd` object | Embedded TIFF blocks and subtags [CRaw3/Ctmd.py:24-25]() |

Sources: [CRaw3/Ctmd.py:8-35]()

---

## Parsing Flow and Record Routing

The `Ctmd` initialization method `__init__()` parses the primary index list from the raw byte stream [CRaw3/Ctmd.py:12-21](). The core extraction logic is executed in the `parse()` method, which iterates over file offsets and routes records based on their `record_type` [CRaw3/Ctmd.py:37-74]().

```mermaid
graph TD
    A["Raw Data Stream"/.CR3.] --> B["Ctmd.__init__"]
    B --> C["Unpack S_CTMD_INDEX_HEADER & S_CTMD_INDEX_ENTRY"]
    C --> D["Ctmd.parse"]
    D --> E{"record_type in CTMD_TIFF_TYPES (7, 8, 9)?"}
    E -->|Yes| F["Unpack S_CTMD_TIFF_HEADER"]
    F --> G["Delegate to TiffIfd"]
    E -->|No| H{"record_type matches primitive?"}
    H -->|TIMESTAMP (1)| I["Unpack S_CTMD_TIMESTAMP"]
    H -->|FOCAL (4)| J["Unpack S_CTMD_FOCAL"]
    H -->|EXPOSURE (5)| K["Unpack S_CTMD_EXPOSURE"]
    H -->|Unknown| L["Store raw pointer / Skip unpacking"]
```

### Routing Logic Details
1. **TIFF Payloads (`CTMD_TIFF_TYPES` = `[7, 8, 9]`)**: When a record falls into these types, `parse()` loops through inner payloads using `S_CTMD_TIFF_HEADER` and delegates tag decoding to the `TiffIfd` class [CRaw3/Ctmd.py:49-57]().
2. **Primitive Metadata**: Timestamps, focal lengths, and exposures are unpacked directly into their respective namedtuples (`NT_CTMD_TIMESTAMP`, `NT_CTMD_FOCAL`, `NT_CTMD_EXPOSURE`) [CRaw3/Ctmd.py:60-68]().
3. **Unknown Records**: Any unrecognized record types are stored with a `None` content field and raw offset markers for later inspection [CRaw3/Ctmd.py:69-70]().

Sources: [CRaw3/Ctmd.py:12-74]()

---

## Display and Output Formatting

The `display()` method traverses the ordered dictionary `self.ctmd_list` and prints a structured summary of all parsed metadata records [CRaw3/Ctmd.py:76-92](). 

```mermaid
classDiagram
    class Ctmd {
        +list index_list
        +OrderedDict ctmd_list
        +bytes data
        +__init__(data, length, base, name)
        +parse(data) dict
        +display() void
    }
    class TiffIfd {
        +display(level) void
    }
    Ctmd --> TiffIfd : "Delegates TIFF tags to"
```

For TIFF-based records, `display()` iterates through internal subdirectories and invokes `TiffIfd.display()` [CRaw3/Ctmd.py:83-86](). For known primitive types (timestamp, exposure, focal length), it prints the namedtuple contents directly [CRaw3/Ctmd.py:88-89](). For unparsed or unknown binary chunks, it prints a hex-encoded representation via `hexlify()` [CRaw3/Ctmd.py:90-92]().

Sources: [CRaw3/Ctmd.py:76-92]()

---

## Sources
- [CRaw3/Ctmd.py]()

---

# Page: Cr2 and Jpeg Helpers

# Cr2 and Jpeg Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Cr2.py](CRaw3/Cr2.py)
- [CRaw3/Jpeg.py](CRaw3/Jpeg.py)

</details>



## Purpose and Scope
This section details the implementation of legacy CR2 TIFF-based parsing and JPEG marker/segment helpers within the `CRaw3` library. Specifically, this covers `CRaw3/Cr2.py` [CRaw3/Cr2.py:1-80] and `CRaw3/Jpeg.py` [CRaw3/Jpeg.py:1-40], which enable the inspection of legacy Canon CR2 raw files, the extraction of embedded JPEG previews and raw thumbnails, the decoding of 16-bit unscaled PPM images, and the parsing of ITU-T81 lossless JPEG compressed strips.

---

## 1. Legacy CR2 Parsing (`Cr2` Class)

The `Cr2` class [CRaw3/Cr2.py:8-80] manages the hierarchical traversal of Image File Directories (IFDs) found in TIFF-based Canon CR2 raw files. Upon initialization, it reads IFD 0, tracks standard pointers such as EXIF, MakerNote, and GPS sub-IFDs, and iteratively follows the chain of subsequent IFDs [CRaw3/Cr2.py:13-31].

### Key Methods and Data Structures
* `__init__(self, data, length, name)` [CRaw3/Cr2.py:9-31]: Instantiates the parser, sets up `self.ifd_list` as a dictionary mapping IFD identifiers to `TiffIfd` instances [CRaw3/Cr2.py:5], and resolves EXIF, MakerNote, and GPS offsets.
* `display(self)` [CRaw3/Cr2.py:32-35]: Iterates through `self.ifd_list` and invokes `display()` on each underlying `TiffIfd` object.
* `extract_pic0(self, filename)` [CRaw3/Cr2.py:37-42]: Extracts the full-size preview JPEG using offsets from `TIFF_EXIF_PreviewImageStart` and `TIFF_EXIF_PreviewImageLength`.
* `extract_pic1(self, filename)` [CRaw3/Cr2.py:44-49]: Extracts the thumbnail JPEG from IFD 1.
* `extract_pic2(self, filename)` [CRaw3/Cr2.py:51-67]: Unpacks a 16-bit little-endian RGB preview image from IFD 2 into a standard Netpbm (`.ppm`) file format without white balance or scaling adjustments.
* `get_lossless_info(self)` [CRaw3/Cr2.py:69-72]: Locates strip offsets and byte counts in IFD 3 and initializes a `Jpeg` object [CRaw3/Jpeg.py:12-40] to parse the lossless compressed raw data stream.
* `get_model_id(self)` & `get_model_name(self)` [CRaw3/Cr2.py:74-80]: Retrieves camera identification tags from the MakerNote and EXIF IFDs.

```mermaid
graph TD
    A["CR2 Binary Data"] --> B["Cr2.__init__"]
    B --> C["TiffIfd IFD 0"]
    C --> D["EXIF Sub-IFD"]
    D --> E["MakerNote Sub-IFD"]
    C --> F["Subsequent IFD Chain"]
    C --> G["extract_pic0 / extract_pic1 / extract_pic2"]
    C --> H["get_lossless_info"]
    H --> I["Jpeg.__init__"]

    sub5["CRaw3/Cr2.py:8-31"]
    sub6["CRaw3/Cr2.py:69-72"]
    sub7["CRaw3/Jpeg.py:12-40"]
```
*Sources: [CRaw3/Cr2.py:8-80], [CRaw3/Jpeg.py:12-40]*

---

## 2. Lossless JPEG Parsing (`Jpeg` Class)

The `Jpeg` class [CRaw3/Jpeg.py:12-40] parses ITU-T81 compliant lossless JPEG headers embedded within raw data strips. It relies on the big-endian short unpacking utility `getShortBE` [CRaw3/Jpeg.py:8-9] to navigate through marker segments.

### JPEG Markers and Segment Traversal
The parser scans through the byte stream searching for marker segments until it encounters the Start of Scan (`JPEG_SOS`) marker [CRaw3/Jpeg.py:27]:
* `JPEG_SOI` (`0xffd8`) [CRaw3/Jpeg.py:13]: Start of Image.
* `JPEG_DHT` (`0xffc4`) [CRaw3/Jpeg.py:15]: Define Huffman Tables.
* `JPEG_SOF0` (`0xffc0`) / `JPEG_SOF3` (`0xffc3`) [CRaw3/Jpeg.py:17-18]: Start of Frame (Baseline / Lossless). Extracts bit depth (`bits`), image height (`high`), image width (`wide`), and number of components (`n_comp`) [CRaw3/Jpeg.py:35-36].
* `JPEG_SOS` (`0xffda`) [CRaw3/Jpeg.py:19]: Start of Scan, terminating the header parsing loop.

```mermaid
graph TD
    J["Jpeg.__init__"] --> K["getShortBE"]
    K --> L{"Marker Type?"}
    L -- "JPEG_SOI" --> M["Pass"]
    L -- "JPEG_DHT" --> N["Read DHT Size"]
    L -- "JPEG_SOF0 / JPEG_SOF3" --> O["Extract bits, high, wide, n_comp"]
    L -- "JPEG_SOS" --> P["Terminate Loop"]
    N --> Q["Advance Pointer by Size + 2"]
    O --> Q
    M --> Q

    sub1["CRaw3/Jpeg.py:8-9"]
    sub2["CRaw3/Jpeg.py:12-40"]
```
*Sources: [CRaw3/Jpeg.py:8-40]*

---

## Sources
- [CRaw3/Cr2.py:1-80]()
- [CRaw3/Jpeg.py:1-40]()

---

# Page: Reference Data and Validation

# Reference Data and Reference Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exiftool/readme.TXT](exiftool/readme.TXT)
- [output/m50.txt](output/m50.txt)

</details>



## Purpose and Scope
This section covers the methodology and reference data used to validate format findings, parse structures, and parser outputs within `canon_cr3`. By comparing internal tool execution against external verbose dumps and known regression references, the project ensures correct interpretation of ISOBMFF structures, Canon custom UUID boxes, and CRX codec payloads.

For detailed breakdowns, see the child pages:
- [ExifTool Dumps](#4.1)
- [Recorded parse_cr3 Output](#4.2)
- [Sample Files and Test Suite](#4.3)

Sources: `[exiftool/readme.TXT:1-2](), [output/m50.txt:1-113]()`

---

## 4.1 ExifTool Dumps
The repository utilizes third-party verbose metadata dumps to verify tag values, maker notes, and container parsing logic. Specifically, `exiftool/` contains command output logs generated via ExifTool's verbose `-v3` flag against reference bodies like the Canon EOS M50 (`[exiftool/readme.TXT:1-2]()`). These dumps act as an independent specification reference for validating ISOBMFF atom hierarchies and custom tag offsets.

For details, see [ExifTool Dumps](#4.1).

Sources: `[exiftool/readme.TXT:1-2]()`

---

## 4.2 Recorded parse_cr3 Output
The `output/` directory stores historical or baseline text executions of `parse_cr3.py` across different camera models and formats (e.g., `output/m50.txt` for the EOS M50, CRAW variants, G7X Mark III, and CRM files). These files record hierarchical box structures, including major brands (`ftyp`), movie headers (`moov`), Canon metadata UUIDs (`CNCV`, `CCTP`, `CCDT`, `CTBO`), track descriptions (`trak`), and raw data offsets (`co64`) (`[output/m50.txt:1-113]()`). They serve as regression references to catch parser regressions during development.

For details, see [Recorded parse_cr3 Output](#4.2).

Sources: `[output/m50.txt:1-113]()`

### Validation Data Pipeline
```mermaid
graph TD
  "SampleCR3Files" -->|"parse_cr3.py"| "OutputDirectory"
  "OutputDirectory" -->|"m50.txt"| "RegressionReferences"
  "ExifToolBinary" -->|"exiftool/readme.TXT"| "VerboseDumps"
```
Sources: `[exiftool/readme.TXT:1-2](), [output/m50.txt:1-113]()`

---

## 4.3 Sample Files and Test Suite
To maintain stability, the test framework combines raw sample files (`samples/`) with automated test suites (`tests/test_api.py`). These tests validate the high-level Image API, ensuring that previews, thumbnails, and metadata properties are correctly extracted from both CR3 and legacy formats without crashing or producing corrupt binary streams.

For details, see [Sample Files and Test Suite](#4.3).

Sources: `[exiftool/readme.TXT:1-2](), [output/m50.txt:1-113]()`

### Code Entity Validation Mapping
```mermaid
graph LR
  "ExifToolDump" -->|"CrossCheck"| "CrxParser"
  "ParsedOutputTxt" -->|"RegressionBaseline"| "ParseCr3Script"
  "SamplePairs" -->|"APIExpectations"| "TestApiPy"
```
Sources: `[output/m50.txt:1-113]()`

---

# Page: ExifTool Dumps

# ExifTool Dumps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exiftool/exiftool02.txt](exiftool/exiftool02.txt)
- [exiftool/exiftool06.txt](exiftool/exiftool06.txt)
- [exiftool/exiftool10.txt](exiftool/exiftool10.txt)
- [exiftool/exiftool23.txt](exiftool/exiftool23.txt)
- [exiftool/readme.TXT](exiftool/readme.TXT)

</details>



## Purpose and Scope
The `exiftool/` directory contains verbose structural text dumps generated by Phil Harvey's ExifTool for Canon EOS M50 raw files (`canon_eos_m50_02.cr3`, `canon_eos_m50_06.cr3`, `canon_eos_m50_10.cr3`, and `canon_eos_m50_23.cr3`) [exiftool/exiftool02.txt:1-9](), [exiftool/readme.TXT:1-2](). These verbose text files act as ground-truth reference material for validating container parsing logic, ISOBMFF box hierarchies, custom Canon UUID payloads, and embedded TIFF metadata blocks (`CMT1`, `CMT2`) within the `canon_cr3` reverse-engineering suite.

Sources: `exiftool/readme.TXT:1-3](), [exiftool/exiftool02.txt:1-9`

---

## Regenerating Dumps
As recorded in `exiftool/readme.TXT`, the diagnostic text dumps are produced using the verbose `-v3` flag of ExifTool targeting raw CR3 files [exiftool/readme.TXT:1-2](). 

To regenerate or update these dumps for new sample captures, execute the following command:

```text
"exiftool(-k).exe" -v3 canon_eos_m50_*.cr3 > exiftool02.txt
```

This command instructs ExifTool to print the complete binary layout, file header analysis, ISOBMFF box paths, sub-directories, and raw tag offset values.

Sources: `exiftool/readme.TXT:1-3`

---

## Reading and Interpreting ExifTool Dumps
The dump files (`exiftool02.txt`, `exiftool06.txt`, `exiftool10.txt`, `exiftool23.txt`) follow a hierarchical indented layout reflecting the nesting of ISOBMFF atoms (boxes) and proprietary Canon subdirectories. 

### Container Hierarchy
1. **File Level Header (`ftyp`)**: Identifies the primary brand and compatible brands (`crx`, `isom`) [exiftool/exiftool02.txt:10-22]().
2. **Movie Box (`moov`)**: Encloses the primary metadata tracks and Canon-specific extension boxes [exiftool/exiftool02.txt:23-31]().
3. **Canon UUID Box (`uuid`)**: Houses proprietary compressor metadata (`CNCV`), camera configuration parameters (`CCTP`/`CCDT`), track offset tables (`CTBO`), and embedded metadata structures [exiftool/exiftool02.txt:32-73]().
4. **TIFF Metadata Subdirectories (`CMT1`, `CMT2`)**: Encapsulate standard IFD0 and ExifIFD tags containing image dimensions, sensor configuration, camera make/model strings (`Canon EOS M50`), and timestamps [exiftool/exiftool02.txt:74-131]().

```mermaid
graph TD
    A["CR3File"] --> B["ftypBox"]
    A --> C["moovBox"]
    C --> D["CanonUUIDBox"]
    D --> E["CNCVBox"]
    D --> F["CCTPBox"]
    F --> G["CCDTSubRecords"]
    D --> H["CTBOBox"]
    D --> I["CMT1_IFD0"]
    D --> J["CMT2_ExifIFD"]
    
    subgraph "ISOBMFF Container"
    B
    C
    D
    end

    subgraph "Canon Proprietary Payloads"
    E
    F
    G
    H
    I
    J
    end
```
Sources: `exiftool/exiftool02.txt:10-131](), [exiftool/exiftool06.txt:10-131`

---

## Structural Parsing Workflow
ExifTool traversal maps directly to how the `parse_cr3.py` script and the `CRaw3` library navigate the byte stream. The verbose dumps provide the exact hexadecimal offsets and tag lengths needed to verify parser logic.

```mermaid
graph LR
    EXIFTOOL["ExifTool -v3 Dump"] --> INSPECT["Inspect Offset & Length"]
    INSPECT --> PARSE["parse_cr3.py Box Walker"]
    PARSE --> CODE["CRaw3 / TiffIfd Modules"]
    
    subgraph "Validation Pipeline"
    EXIFTOOL
    INSPECT
    PARSE
    CODE
    end
```
Sources: `exiftool/readme.TXT:1-3](), [exiftool/exiftool02.txt:1-131`

---

# Page: Recorded parse_cr3 Output

# Recorded parse_cr3 Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [output/crm.txt](output/crm.txt)
- [output/g7x_m3_csi_v1_x.txt](output/g7x_m3_csi_v1_x.txt)
- [output/m50.txt](output/m50.txt)
- [output/m50_craw.txt](output/m50_craw.txt)
- [output/m50_craw_v1.txt](output/m50_craw_v1.txt)
- [output/m50_craw_v2.txt](output/m50_craw_v2.txt)
- [output/m50_q_m.txt](output/m50_q_m.txt)
- [output/m50_v1_x.txt](output/m50_v1_x.txt)

</details>



The `output/` directory contains recorded text dumps generated by executing `parse_cr3.py` against various Canon CR3, CRAW (compressed raw), and CRM (Cinema Raw Light) sample files [output/m50.txt:1-113](), [output/crm.txt:1-101](). These output files serve as authoritative regression references for the container parser, validating box layouts, track configurations, custom metadata metadata structures (`CTMD`), and offset mappings across different Canon camera bodies (such as the EOS M50, PowerShot G7X Mark III, and EOS C200).

---

## 1. Role of Regression Dumps in the Toolchain

When structural modifications or feature additions are made to the box-walking parser or metadata decoders, running validation scripts against the `output/` baseline ensures that box hierarchies, byte offsets, dimensions, and custom box payloads (`CNCV`, `CCTP`, `CTBO`, `CRAW`, `CMP1`, `CDI1`, `IAD1`) continue to parse deterministically.

The recorded text outputs capture:
- ISOBMFF container headers (`ftyp`, `moov`, `mvhd`, `trak`, `stbl`, `mdat`) [output/m50.txt:1-113]().
- Canon-specific UUID boxes and configuration tables (`CTBO`, `CNCV`, `CCTP`, `CCDT`) [output/g7x_m3_csi_v1_x.txt:2-15]().
- Track sample tables (`stsd`, `stts`, `stsc`, `stsz`, `co64`) detailing chunk offsets and sample sizes for raw image tracks and timed metadata tracks [output/g7x_m3_csi_v1_x.txt:29-40]().
- Embedded thumbnail (`THMB`), preview (`PRVW`), and timed metadata (`CTMD`) entities [output/g7x_m3_csi_v1_x.txt:17-120]().

Sources: [output/m50.txt:1-113](), [output/crm.txt:1-101](), [output/g7x_m3_csi_v1_x.txt:1-120]()

---

## 2. Camera Model Output Profiles

The repository tracks multiple variants and firmwares to account for variations in Canon's implementation across sensor resolutions and compression modes.

### EOS M50 (`m50.txt`, `m50_craw.txt`, and variants)
- **`m50.txt`**: Full-resolution uncompressed/standard CR3 dump from the EOS M50 [output/m50.txt:1-113](). Captures a 6000x4000 sensor track (`CRAW`) along with preview streams and `CTMD` timed metadata [output/m50.txt:30-106]().
- **`m50_craw.txt` / `m50_craw_v1.txt` / `m50_craw_v2.txt`**: Compressed RAW (CRAW) variants from the EOS M50 [output/m50_craw.txt:1-113](), [output/m50_craw_v1.txt:1-126](), [output/m50_craw_v2.txt:1-92](). These illustrate alternative sub-band or tile formatting flags, containing `CMP1`, `CDI1`, and `IAD1` configuration sub-boxes within the sample description (`stsd`) entries [output/m50_craw.txt:54-56]().
- **`m50_q_m.txt`**: Compact query metric dump recording extracted sensor dimensions, crop bounds, and preview scaling parameters [output/m50_q_m.txt:1]().
- **`m50_v1_x.txt`**: Verbose container trace confirming exact file size boundaries (`0x256fbe8`) and box parsing termination points [output/m50_v1_x.txt:1-126]().

### PowerShot G7X Mark III (`g7x_m3_csi_v1_x.txt`)
- Represents a compact camera profile featuring multi-track configurations (preview, multiple CRAW resolutions, and `CTMD` timed metadata) [output/g7x_m3_csi_v1_x.txt:31-103]().
- Highlights the `CTBO` (Canon Track Box Offset) index structure mapping internal file offsets for metadata and media chunks [output/g7x_m3_csi_v1_x.txt:10-15]().

### Cinema EOS C200 (`crm.txt`)
- Dumps output from Cinema Raw Light (`.crm`) containers [output/crm.txt:1-101]().
- Features specialized Canon Metadata boxes (`CMT1`, `CMT2`, `CMT3`, `CMT4`) containing extensive MakerNote/EXIF blocks characteristic of cinema firmware, alongside `CNOP` configuration data [output/crm.txt:14-65]().

Sources: [output/m50.txt:1-113](), [output/m50_craw.txt:1-113](), [output/m50_craw_v1.txt:1-126](), [output/m50_craw_v2.txt:1-92](), [output/m50_q_m.txt:1](), [output/m50_v1_x.txt:1-126](), [output/g7x_m3_csi_v1_x.txt:1-120](), [output/crm.txt:1-101]()

---

## 3. Data Flow and Output Mapping Architecture

The relationship between raw CR3 container byte streams, the box-walking parsing logic, and the resulting regression text output is structured as follows.

```mermaid
graph TD
    subgraph "Input Space"
        CR3File["CR3/CRM Binary File"]
    end

    subgraph "Code Entity Space"
        Parser["parse_cr3.py CLI"]
        Walker["Box Walker / parse() loop"]
        Handlers["Box Handlers (THMB, CRAW, CTMD, CMT1-4)"]
    end

    subgraph "Output Space"
        RefDump["Recorded Dumps output/*.txt"]
    end

    CR3File --> Parser
    Parser --> Walker
    Walker --> Handlers
    Handlers --> RefDump

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class CR3File,Parser,Walker,Handlers,RefDump default;
```
Sources: [output/m50.txt:1-113](), [output/crm.txt:1-101]()

---

## 4. Container Structure Representation in Dumps

The text dumps expose the hierarchical layout of ISOBMFF boxes paired with Canon proprietary extensions. Below is a structural mapping showing how box indices from `CTBO` and track entries translate into output representations.

```mermaid
graph LR
    subgraph "ISOBMFF Container"
        moov["moov Box"]
        uuid["uuid Box (Canon Metadata)"]
        trak["trak (Tracks: CRAW / CTMD)"]
        mdat["mdat (Raw Media Data)"]
    end

    subgraph "Recorded Output Representation"
        CTBO_Out["CTBO Index Table Output"]
        Stbl_Out["stbl / co64 Chunk Offsets"]
        Media_Out["CRAW / CMP1 / CDI1 Parameters"]
    end

    moov --> uuid
    moov --> trak
    uuid --> CTBO_Out
    trak --> Stbl_Out
    trak --> Media_Out
    mdat -.-> Stbl_Out

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class moov,uuid,trak,mdat,CTBO_Out,Stbl_Out,Media_Out default;
```
Sources: [output/g7x_m3_csi_v1_x.txt:2-120](), [output/m50.txt:1-113]()

---

# Page: Sample Files and Test Suite

# Sample Files and Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/IMG_0482_raw.CR3](samples/IMG_0482_raw.CR3)
- [samples/IMG_0482_raw.JPG](samples/IMG_0482_raw.JPG)
- [samples/IMG_0483_craw.CR3](samples/IMG_0483_craw.CR3)
- [samples/IMG_0483_craw.JPG](samples/IMG_0483_craw.JPG)
- [samples/canon_eos_m50_02.jpg](samples/canon_eos_m50_02.jpg)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_api.py](tests/test_api.py)

</details>



This page documents the reference sample dataset stored in the `samples/` directory and the automated regression and verification mechanisms implemented in `tests/test_api.py`. These components ensure correctness when parsing Canon CR3 containers, extracting embedded JPEG previews, and unpacking CRX image tracks [tests/test_api.py:1-78]().

---

## 1. Sample Dataset Overview

The repository includes a curated set of Canon raw image containers and corresponding camera-generated JPEG counterparts in the `samples/` directory. These files provide real-world byte patterns originating from hardware such as the Canon EOS M50, covering both standard lossless RAW (.CR3) and CRAW (compressed raw) variants [samples/IMG_0482_raw.CR3:1-129959](), [samples/IMG_0483_craw.CR3:1-86072]().

Key sample pairs used for testing and validation include:
* `samples/IMG_0482_raw.CR3` and `samples/IMG_0482_raw.JPG`: Standard uncompressed/lossless CR3 raw capture and its reference JPEG [samples/IMG_0482_raw.CR3:1-129959](), [samples/IMG_0482_raw.JPG:1-41639]().
* `samples/IMG_0483_craw.CR3` and `samples/IMG_0483_craw.JPG`: Canon CRAW (compressed) variant capture and reference JPEG [samples/IMG_0483_craw.CR3:1-86072](), [samples/IMG_0483_craw.JPG:1-41925]().
* `samples/canon_eos_m50_02.jpg`: Supplemental test payload for Exif and JPEG segment verification [samples/canon_eos_m50_02.jpg:1-25489]().

```mermaid
graph TD
    sub5[""samples/IMG_0482_raw.CR3""] -->|"Parsed by"| imgAPI[""Image class (canon_cr3)""]
    jpgSamp[""samples/IMG_0482_raw.JPG""] -->|"Visual / EXIF Reference"| testSuite[""TestImageAPI (tests/test_api.py)""]
    imgAPI -->|"Extracts"| tracks[""HD/SD CRX, Preview, Thumbnail""]
    tracks -->|"Validated by"| testSuite
```

Sources: `tests/test_api.py:22-28`, `samples/IMG_0482_raw.CR3:1-5`, `samples/IMG_0482_raw.JPG:1-5`

---

## 2. Image API Test Suite (`tests/test_api.py`)

The test suite relies on Python's built-in `unittest` framework. The core test class `TestImageAPI` loads `../samples/IMG_0482_raw.CR3` during `setUp()` and asserts byte structures, signatures, and payload lengths for all extracted tracks and previews [tests/test_api.py:19-29]().

### Test Case Specifications

Each test function validates a specific property or data stream exposed by the `Image` API:

* `test_returns_jpg_image_data`: Asserts that `self.img.jpeg_image` starts with standard JPEG SOI markers `b'\xff\xd8\xff\xdb\x00'` and terminates with `b'\xab\x85\xcf\xff\xd9'` [tests/test_api.py:30-36]().
* `test_returns_hd_crx_image`: Verifies the high-definition CRX image track (`self.img.hd_crx_image`), checking its `b'\xff\x01\x00\x08\x00'` header prefix, footer bytes `b'\x8e\xde\x8e@\x00'`, and exact byte length of `22914744` [tests/test_api.py:37-44]().
* `test_returns_sd_crx_image`: Verifies the standard-definition CRX image track (`self.img.sd_crx_image`), confirming the `b'\xff\x01\x00\x08\x00'` prefix, zero-padded footer, and exact byte length of `1290224` [tests/test_api.py:46-53]().
* `test_returns_dual_pixel_crx`: Asserts that dual-pixel raw data (`self.img.dual_pixel_crx_image`) returns `None` for this particular sample [tests/test_api.py:55-60]().
* `test_returns_thumbnail`: Validates the embedded thumbnail stream (`self.img.thumbnail_image`), checking JPEG magic bytes and expected size (`11958` bytes) [tests/test_api.py:62-69]().
* `test_returns_preview`: Validates the medium-sized preview image (`self.img.preview_image`), checking JPEG markers and expected size (`265125` bytes) [tests/test_api.py:71-78]().

```mermaid
graph TD
    TestCase[""TestCase (unittest)""] --> TestImageAPI[""TestImageAPI""]
    TestImageAPI -->|"setUp()"| ImageInst[""Image(test_file)""]
    ImageInst -->|"jpeg_image"| TestJpg[""test_returns_jpg_image_data""]
    ImageInst -->|"hd_crx_image"| TestHd[""test_returns_hd_crx_image""]
    ImageInst -->|"sd_crx_image"| TestSd[""test_returns_sd_crx_image""]
    ImageInst -->|"dual_pixel_crx_image"| TestDp[""test_returns_dual_pixel_crx""]
    ImageInst -->|"thumbnail_image"| TestThm[""test_returns_thumbnail""]
    ImageInst -->|"preview_image"| TestPrv[""test_returns_preview""]
```

Sources: `tests/test_api.py:19-79`

---

## 3. Test Execution Data Flow

When the test suite executes, the `Image` class opens the binary file `../samples/IMG_0482_raw.CR3`, parses the underlying ISOBMFF box hierarchy, locates media offsets (using `stbl`, `co64`, and custom UUID boxes), and exposes the requested data streams to the `TestImageAPI` assertion methods [tests/test_api.py:25-78]().

Sources: `tests/test_api.py:25-79`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Crx.py](CRaw3/Crx.py)
- [CRaw3/TiffIfd.py](CRaw3/TiffIfd.py)
- [docs/cameras.txt](docs/cameras.txt)
- [heif.md](heif.md)
- [parse_cr3.py](parse_cr3.py)
- [readme.md](readme.md)

</details>



This page provides comprehensive technical definitions for domain-specific terminology associated with Canon raw formats (`CR3`, `CRM`, `HEIF/HIF`), the `CRX` codec, `CTMD` (Canon Timed Metadata), and `ISOBMFF` container architecture. Each term is mapped directly to its data structures, handlers, and processing routines within the `canon_cr3` codebase.

Sources: [readme.md:1-193](), [parse_cr3.py:1-202]()

---

## 1. ISOBMFF & Container Jargon

The ISO Base Media File Format (ISO/IEC 14496-12) forms the foundational container architecture for Canon CR3 and CRM files. The codebase parses these hierarchical boxes using discrete handler functions inside `parse_cr3.py`.

* **Box / Atom**: The fundamental syntax unit in ISOBMFF, consisting of a 4-byte big-endian length, a 4-byte box type identifier (fourcc), and a payload.
* **`ftyp` (File Type Box)**: The mandatory initial box specifying the major brand (`crx`, `heix`, `isom`) and compatibility lists. Handled by `ftyp()` in `parse_cr3.py`.
* **`moov` (Movie Box)**: The top-level container box holding metadata for the presentation tracks, thumbnails, and custom Canon configuration boxes. Handled by `moov()`.
* **`mdat` (Media Data Box)**: The heavy data container holding raw image frame payloads, compressed tiles, and timed metadata streams.
* **`uuid` (Universal Unique Identifier Box)**: Custom metadata extension boxes identified by a 16-byte UUID GUID rather than a standard 4-character code. Handled by `uuid()`.
* **`stsz` (Sample Size Box)**: An ISOBMFF box defining the size of each sample in a media track, parsed to retrieve exact frame or tile byte lengths. Handled by `stsz()`.
* **`co64` (Chunk Offset 64-bit Box)**: Provides 64-bit absolute file offsets for media chunks within the `mdat` container, allowing direct random access to track data. Handled by `co64()`.

```mermaid
graph TD
    A["ISOBMFF File Stream"] --> B["ftyp Box parse_cr3.py:69-76"]
    A --> C["moov Box parse_cr3.py:78-81"]
    C --> D["uuid Box parse_cr3.py:82-86"]
    C --> E["stsz Box parse_cr3.py:88-105"]
    C --> F["co64 Box parse_cr3.py:107-118"]
    A --> G["mdat Main Data Storage"]
```
Sources: [parse_cr3.py:56-118]()

---

## 2. Canon Custom Boxes & Metadata Tags

Canon extends the ISOBMFF specification with proprietary UUID-wrapped boxes and custom 4-character boxes to store raw configuration, compression dictionaries, and previews.

* **`CNCV` (Canon Compressor Version)**: A string box identifying the encoder version and format flavor (e.g., `"CanonCR3_001/00.09.00/00.00.00"` or `"CanonCRM0001"`). Handled by `cncv()`.
* **`CTBO` (Canon Track Box Offsets)**: A proprietary index box mapping internal track and metadata identifiers to their absolute file offsets and sizes using `Struct('>LQQ')`. Handled by `ctbo()`.
* **`CCTP` & `CCDT`**: Compressor table pointer and configuration structures defining lookup matrices for the CRX codec.
* **`CMT1` through `CMT4` & `CMTA`**: Canon Metadata in TIFF format boxes. `CMT1` stores IFD0, `CMT2` stores ExifIFD, `CMT3` stores Canon MakerNotes, and `CMT4` stores GPS information. Retrieved via `getIfd()`.
* **`THMB` (Thumbnail)**: Embedded low-resolution JPEG thumbnail image box containing width, height, and payload size. Handled by `thmb()`.
* **`PRVW` (Preview)**: Embedded medium-to-high resolution preview JPEG image box. Handled by `prvw()`.
* **`CRAW` (Compact Raw Header)**: Configuration header for lossy compressed raw images, storing width, height, bit depth, and sensor geometry. Handled by `craw()`.
* **`CMP1` (Compression Parameters 1)**: Defines the primary architectural parameters of the CRX codec payload, including image width (`iw`), height (`ih`), tile dimensions (`tw`, `th`), bit depth, channels, CFA pattern, and wavelet configuration (`wl`). Handled by `cmp1()`.
* **`IAD1` & `CDI1`**: Internal calibration and dual-pixel data descriptor boxes containing short integer arrays. Handled by `iad1()` and `cdi1()`.
* **`CNOP` (Optional Data / Canon Optional)**: Supplemental metadata containers found in roll/burst sequences.

```mermaid
graph TD
    A["Canon Custom Box Parse"] --> B["cncv parse_cr3.py:155-159"]
    A --> C["ctbo parse_cr3.py:138-152"]
    A --> D["cmp1 parse_cr3.py:179-191"]
    A --> E["craw parse_cr3.py:193-202"]
    A --> F["thmb parse_cr3.py:129-136"]
    A --> G["prvw parse_cr3.py:120-127"]
```
Sources: [parse_cr3.py:120-202]()

---

## 3. CRX Codec & Wavelet Compression Jargon

The CRX codec is Canon's proprietary compression engine, combining elements of JPEG-LS (Rice-Golomb coding, run-length encoding) and JPEG-2000 (LeGall 5/3 Discrete Wavelet Transform and quantization).

* **`Crx`**: The main class responsible for parsing the hierarchical CRX bitstream (`CRaw3/Crx.py`).
* **Tile (`0xff01`)**: The top-level spatial partitioning marker in a CRX bitstream. Parsed via `Crx.parse_tile()`.
* **Plane (`0xff02`)**: Color or component sub-planes within a tile (e.g., separate CFA color channels or YCrCb components). Parsed via `Crx.parse_plane()`.
* **Subband (`0xff03`)**: Wavelet transform frequency subbands resulting from the LeGall 5/3 DWT (1 subband for lossless raw, 10 subbands for lossy `craw`). Parsed via `Crx.parse_subband()`.
* **Quantization Value (`quantValue`)**: Scale factor extracted from subband headers controlling lossy compression fidelity.
* **Rounded Bits**: Bit-shifting parameters stored in plane headers for precision recovery.

```mermaid
graph TD
    A["Crx Class init CRaw3/Crx.py:6-15"] --> B["parse_tile FF01 CRaw3/Crx.py:91-115"]
    B --> C["parse_plane FF02 CRaw3/Crx.py:55-85"]
    C --> D["parse_subband FF03 CRaw3/Crx.py:20-49"]
    D --> E["NT_CRXSUBBAND Records"]
```
Sources: [CRaw3/Crx.py:6-131]()

---

## 4. Canon Timed Metadata (CTMD) & TIFF/EXIF Jargon

Canon CR3 and CRM files embed time-varying sensor parameters (focus distance, shutter state, gyro data) alongside image tracks using CTMD indexes and standard TIFF IFD structures.

* **`Ctmd`**: Class responsible for parsing Canon Timed Metadata index records and routing payload blocks.
* **`TiffIfd`**: The core parser class for TIFF Image File Directories, EXIF blocks, and MakerNotes (`CRaw3/TiffIfd.py`).
* **IFD Entry (`NT_IFD_ENTRY`)**: A 12-byte structure containing tag ID, data type (`TIFF_TYPE_*`), length, and offset/value data, unpacked via `TiffIfd.S_IFD_ENTRY_REC`.
* **MakerNotes (`TIFF_MAKERNOTE = 0x927c`)**: Proprietary vendor-specific EXIF tags storing camera settings, serial numbers, lens data, and sensor info (`TIFF_MAKERNOTE_SENSORINFO`, `TIFF_MAKERNOTE_CAMERASETTINGS`).

```mermaid
graph TD
    A["TIFF/EXIF Data Stream"] --> B["TiffIfd __init__ CRaw3/TiffIfd.py:59-94"]
    B --> C["S_IFD_ENTRY_REC Unpack CRaw3/TiffIfd.py:86"]
    C --> D["NT_IFD_ENTRY Dictionary Creation"]
    D --> E["display_entry / print_entry CRaw3/TiffIfd.py:95-146"]
```
Sources: [CRaw3/TiffIfd.py:13-146](), [parse_cr3.py:36-66]()