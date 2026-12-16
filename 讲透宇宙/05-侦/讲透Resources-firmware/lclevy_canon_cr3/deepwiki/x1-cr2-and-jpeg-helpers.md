<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · extra page Cr2 and Jpeg Helpers · fetched 2026-11-16 -->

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

