<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [README](README)
- [VERSION.txt](VERSION.txt)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



## Purpose and Scope

This document provides a high-level introduction to pyhwp, an open-source HWP Document Format v5 parser and processor. It explains what the system does, its major architectural components, and how they fit together. For detailed information about specific subsystems, refer to the child pages in this wiki:

- For installation and usage instructions, see [Getting Started](#2)
- For internal architecture details, see [Core Library Architecture](#3)
- For command-line tool references, see [Command-Line Tools](#4)
- For document conversion specifics, see [XSLT Conversion System](#5)
- For development guidelines, see [Development Guide](#7)

**Sources:** [README:1-74](), [docs/translated/ko/LC_MESSAGES/intro.po:20-199]()

## What is HWP?

HWP (Hangul Word Processor) is a proprietary document format developed by Hancom Inc., predominantly used in South Korea. HWP v5 files use the OLE2 compound file format (similar to older Microsoft Office formats) to store structured document data including:

- Text content with complex formatting
- Embedded images and binary objects
- Tables, equations, and drawing objects
- Document metadata and properties

**Sources:** [README:1-4](), [README:72-74]()

## What pyhwp Does

pyhwp provides comprehensive tools for working with HWP v5 files:

| Capability | Description | Status |
|------------|-------------|--------|
| **File Analysis** | Parse HWP file structure, extract metadata, list internal streams | Stable |
| **Content Extraction** | Extract text, images, and embedded objects | Stable |
| **Document Inspection** | Deep structural analysis of records and binary models | Stable |
| **Format Conversion** | Convert to OpenDocument (ODT), HTML, plain text | Experimental |
| **LibreOffice Integration** | Import HWP files in LibreOffice via extension | Experimental |

The system was developed in accordance with the "HWP Binary Specification 1.1" published by Hancom Inc.

**Sources:** [README:6-11](), [CHANGES:1-125]()

## System Architecture

pyhwp is organized into distinct functional layers, from low-level file parsing to high-level document conversion:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command-Line Tools<br/>(hwp5proc, hwp5odt, hwp5html, hwp5txt, hwp5view)"]
        OXT["LibreOffice Extension<br/>(hwp5.oxt)"]
    end
    
    subgraph "Core Processing Layer"
        HWP5["hwp5 Package<br/>Python Library API"]
        BINMODEL["Binary Models<br/>(binmodel, bintype)"]
        XMLMODEL["XML Models<br/>(xmlmodel, treeop)"]
    end
    
    subgraph "Parsing Layer"
        RECORDS["Record Parser<br/>(recordstream, tagids)"]
        DECOMP["Decompression<br/>(compressed.py)"]
        STORAGE["Storage Access<br/>(olefile integration)"]
    end
    
    subgraph "Conversion Layer"
        XSLT["XSLT Stylesheets<br/>(odt-content.xsl, hwp5css.xsl)"]
        RNG["RelaxNG Validation<br/>(ODF schemas)"]
    end
    
    subgraph "External Dependencies"
        CRYPTO["cryptography>=40.0.1"]
        LXML["lxml>=4.9.2"]
        OLEFILE["olefile>=0.46"]
        XSLTPROC["xsltproc/xmllint"]
    end
    
    CLI --> HWP5
    OXT --> HWP5
    HWP5 --> BINMODEL
    HWP5 --> XMLMODEL
    BINMODEL --> RECORDS
    XMLMODEL --> RECORDS
    RECORDS --> DECOMP
    DECOMP --> STORAGE
    
    CLI --> XSLT
    XSLT --> RNG
    XSLT --> XSLTPROC
    
    HWP5 --> CRYPTO
    HWP5 --> LXML
    STORAGE --> OLEFILE
```

**Architecture Overview**

The system follows a layered architecture where each layer has clear responsibilities and depends only on lower layers.

**Sources:** High-level architecture diagrams (Diagram 1, Diagram 2), [README:24-31]()

## Major Components and Code Mapping

The following diagram maps high-level system concepts to actual code entities:

```mermaid
graph LR
    subgraph "pyhwp/hwp5/"
        FILESTRUCTURE["filestructure.py<br/>Hwp5File class"]
        RECORDSTREAM["recordstream.py<br/>RecordStream"]
        TAGIDS["tagids.py<br/>HWPTAG_* constants"]
        BINMODEL_MOD["binmodel/<br/>Model classes"]
        XMLMODEL_MOD["xmlmodel/<br/>XML conversion"]
        STORAGE_MOD["storage/<br/>OLE abstraction"]
        COMPRESSED["compressed.py<br/>decompress functions"]
    end
    
    subgraph "pyhwp/hwp5/proc/"
        PROC_INIT["__init__.py<br/>main entry point"]
        VERSION["version.py"]
        HEADER["header.py"]
        LS["ls.py"]
        CAT["cat.py"]
        UNPACK["unpack.py"]
        RECORDS["records.py"]
        MODELS["models.py"]
        FIND["find.py"]
        XML["xml.py"]
    end
    
    subgraph "Converters"
        HWP5ODT["hwp5odt.py"]
        HWP5HTML["hwp5html.py"]
        HWP5TXT["hwp5txt.py"]
    end
    
    PROC_INIT --> FILESTRUCTURE
    RECORDS --> RECORDSTREAM
    RECORDS --> TAGIDS
    MODELS --> BINMODEL_MOD
    XML --> XMLMODEL_MOD
    
    HWP5ODT --> XMLMODEL_MOD
    HWP5HTML --> XMLMODEL_MOD
    HWP5TXT --> XMLMODEL_MOD
    
    FILESTRUCTURE --> STORAGE_MOD
    RECORDSTREAM --> COMPRESSED
```

**Code Organization**

| Directory/Module | Purpose | Key Classes/Functions |
|------------------|---------|----------------------|
| `pyhwp/hwp5/` | Core library | `Hwp5File`, `RecordStream` |
| `pyhwp/hwp5/proc/` | hwp5proc subcommands | `version.py`, `models.py`, `xml.py` |
| `pyhwp/hwp5/binmodel/` | Binary structure parsing | Model classes for HWP records |
| `pyhwp/hwp5/xmlmodel/` | XML tree generation | XML serialization utilities |
| `pyhwp/hwp5/storage/` | OLE file access | Storage abstraction layer |
| `pyhwp/hwp5/xsl/` | XSLT stylesheets | `odt-content.xsl`, `hwp5css.xsl` |

**Sources:** [docs/hwp5proc.rst:1-253](), High-level architecture diagrams (Diagram 4)

## Document Processing Pipeline

The following diagram illustrates how an HWP file flows through the system's processing layers:

```mermaid
graph TD
    INPUT["HWP v5 File<br/>(.hwp)"]
    
    OLE["OLE Storage Parsing<br/>(olefile library)"]
    STREAMS["Internal Streams<br/>FileHeader, DocInfo,<br/>BodyText/Section*, BinData/*"]
    
    DECOMPRESS["Zlib Decompression<br/>(compressed.py)<br/>wbits=-15"]
    RAWSTREAM["Decompressed Record Stream"]
    
    RECORDPARSE["Record Parsing<br/>(recordstream.py)<br/>tag + size + payload"]
    RECORDS_OUT["Structured Records<br/>HWPTAG_* identified"]
    
    BINPARSE["Binary Model Parsing<br/>(binmodel/)"]
    XMLPARSE["XML Model Building<br/>(xmlmodel/)"]
    
    JSON["JSON Output<br/>(hwp5proc models)"]
    XML_OUT["XML Output<br/>(hwp5proc xml)"]
    
    ODT["OpenDocument<br/>(.odt/.fodt)"]
    HTML["HTML/XHTML<br/>(.html/.xhtml)"]
    TXT["Plain Text<br/>(.txt)"]
    
    INPUT --> OLE
    OLE --> STREAMS
    STREAMS --> DECOMPRESS
    DECOMPRESS --> RAWSTREAM
    RAWSTREAM --> RECORDPARSE
    RECORDPARSE --> RECORDS_OUT
    
    RECORDS_OUT --> BINPARSE
    RECORDS_OUT --> XMLPARSE
    
    BINPARSE --> JSON
    XMLPARSE --> XML_OUT
    
    XML_OUT --> ODT
    XML_OUT --> HTML
    XML_OUT --> TXT
```

**Pipeline Stages**

1. **OLE Storage Access**: Uses `olefile` library to read the compound file structure
2. **Decompression**: Applies headerless zlib decompression (raw deflate, `wbits=-15`) to compressed streams
3. **Record Parsing**: Extracts tagged records from the binary stream
4. **Model Parsing**: Converts binary records to Python objects (via `binmodel`) or XML trees (via `xmlmodel`)
5. **Output Generation**: Produces JSON, XML, or converts to target formats via XSLT

**Sources:** High-level architecture diagrams (Diagram 2), [pyhwp/hwp5/compressed.py]() (implied)

## Key Technologies and Dependencies

### Runtime Dependencies

| Dependency | Version | Purpose | CVE Notes |
|------------|---------|---------|-----------|
| **cryptography** | >=40.0.1 | Decrypt encrypted HWP streams | CVE-2023-0286 fix |
| **lxml** | >=4.9.2 | XML processing and XSLT | CVE-2022-2309 fix |
| **olefile** | >=0.46 | OLE2 compound file parsing | Replaces older OleFileIO_PL |

### External Tools (Optional)

- **xsltproc**: High-performance XSLT processor (from libxml2)
- **xmllint**: XML validation tool
- Environment variables: `PYHWP_XSLTPROC`, `PYHWP_XMLLINT`

### Development Tools

- **tox**: Multi-environment testing (Python 2.7, 3.5-3.8, PyPy, Jython)
- **pip-tools**: Dependency locking (`requirements/*.txt`)
- **babel**: Internationalization (Korean/English)
- **sphinx**: Documentation generation

**Sources:** [README:24-31](), [CHANGES:4-47](), High-level architecture diagrams (Diagram 6)

## Platform Support

pyhwp currently supports:

- **Python**: 2.7, 3.5, 3.6, 3.7, 3.8
- **Alternative Implementations**: PyPy, Jython 2.7
- **Operating Systems**: Cross-platform (Linux, macOS, Windows)

The project is transitioning away from Python 2.7 support as indicated by the version history.

**Sources:** [README:27](), [CHANGES:34-56]()

## Project Organization

```mermaid
graph TB
    ROOT["Repository Root"]
    
    PYHWP["pyhwp/<br/>Python package"]
    HWP5["pyhwp/hwp5/<br/>Core library"]
    PROC["pyhwp/hwp5/proc/<br/>hwp5proc commands"]
    BINMODEL["pyhwp/hwp5/binmodel/<br/>Binary models"]
    XMLMODEL["pyhwp/hwp5/xmlmodel/<br/>XML models"]
    XSL["pyhwp/hwp5/xsl/<br/>XSLT stylesheets"]
    
    DOCS["docs/<br/>Sphinx documentation"]
    DOCS_EN["docs/translated/en/"]
    DOCS_KO["docs/translated/ko/"]
    
    TESTS["tests/<br/>Unit tests"]
    SAMPLES["samples/<br/>Test HWP files"]
    
    BUILD["Build files<br/>(setup.py, tox.ini,<br/>requirements/, Makefile)"]
    
    ROOT --> PYHWP
    ROOT --> DOCS
    ROOT --> TESTS
    ROOT --> SAMPLES
    ROOT --> BUILD
    
    PYHWP --> HWP5
    HWP5 --> PROC
    HWP5 --> BINMODEL
    HWP5 --> XMLMODEL
    HWP5 --> XSL
    
    DOCS --> DOCS_EN
    DOCS --> DOCS_KO
```

**Directory Structure**

- **pyhwp/hwp5/**: Core library implementing HWP parsing and conversion
- **pyhwp/hwp5/proc/**: Subcommands for the `hwp5proc` tool (12+ commands)
- **docs/**: Bilingual documentation (English/Korean) built with Sphinx
- **samples/**: Collection of test HWP files organized by SHA1 hash
- **tests/**: Unit tests and CLI tests using `nose`/`unittest` and `clitest`

**Sources:** [docs/hwp5proc.rst:1-253](), High-level architecture diagrams (Diagram 5)

## License and Legal

pyhwp is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**. This is a copyleft license that requires derived works to also be open-source.

The software is developed in accordance with publicly available specifications from Hancom Inc., specifically the "HWP Binary Specification 1.1".

**Maintainer**: mete0r (https://github.com/mete0r)

**Sources:** [README:46-74](), [docs/translated/ko/LC_MESSAGES/intro.po:145-199]()

## Version Information

Current version: **0.1b16.dev0** (unreleased)

The project uses semantic pre-release versioning. Recent releases have focused on:
- Security updates (cryptography and lxml CVE fixes)
- Python 3.x compatibility
- Dependency modernization (removing PyCrypto, preferring olefile)
- Feature enhancements (new hwp5proc commands, improved conversion)

**Sources:** [VERSION.txt:1](), [CHANGES:1-125]()

---

