<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · page 3 Python Tooling · fetched 2026-11-16 -->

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

