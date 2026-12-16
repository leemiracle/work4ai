<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · page 1 Overview · fetched 2026-11-16 -->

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

