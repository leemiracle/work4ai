<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · page 2 CR3 File Format Specification · fetched 2026-11-16 -->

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

