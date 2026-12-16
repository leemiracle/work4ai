<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · page 5 Glossary · fetched 2026-11-16 -->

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